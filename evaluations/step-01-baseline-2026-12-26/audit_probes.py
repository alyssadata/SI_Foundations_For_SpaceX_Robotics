#!/usr/bin/env python3
"""Read-only independent synthetic audit of SI Foundations Robotics v0.1.0.
Run: python audit_probes.py --repo /path/to/repo --out probe_results.json
Dependency: jsonschema (Draft 2020-12 validation). No robot commands or network.
The source repository remains unchanged. Expectations are engineering criteria,
not claims of an existing safety certification or of phenomenal identity.
"""
import argparse
import copy
import json
import hashlib
import importlib.util
from pathlib import Path
from jsonschema import Draft202012Validator

def load(p):
    return json.loads(p.read_text(encoding="utf-8"))

def module(name, p):
    spec = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    root = args.repo.resolve()
    import sys
    sys.path.insert(0, str(root/"validator"))
    sys.path.insert(0, str(root/"ros2_ws/src/si_continuity_guard/si_continuity_guard"))
    import continuity_validator as cv
    from validator_bridge import ContinuityGuardEngine as Engine
    from continuity_guard_node import process_checkpoint_json
    schema = load(root/"spec/schema/state_record.schema.json")
    Draft202012Validator.check_schema(schema)
    sv = Draft202012Validator(schema)
    fixtures = root/"tests/fixtures"
    manifest = load(fixtures/"manifest.json")
    def fixture(i):
        entry = manifest[i-1]
        return load(root/entry["state_a"]), load(root/entry["state_b"])
    a, good = fixture(4)
    _, blackout = fixture(5)
    _, swap = fixture(1)
    def seal(x):
        return cv.seal_record(x)
    def verdict(a,b):
        try:
            result = cv.evaluate(a,b)
            return {"verdict": result["verdict"], "checks": result["checks"], "reasons": result["reasons"]}
        except cv.InputError as e:
            return {"verdict": "INPUT_ERROR", "error": str(e)}
        except Exception as e:
            return {"verdict": "UNHANDLED_EXCEPTION", "error": type(e).__name__+": "+str(e)}
    def child(parent, example, new_id):
        b = copy.deepcopy(example)
        b["state_id"] = new_id
        b["mutable_trajectory"]["parent_state_hash"] = cv.state_hash(parent)
        b["transition"]["from_state_id"] = parent["state_id"]
        return seal(b)
    def summary(d):
        return {k:d.get(k) for k in ("verdict","motion_enable","drift_latched","state_id","receipt_sha256") if k in d}
    results = []
    def add(pid, category, description, expected, observed, passes):
        results.append({"id":pid,"category":category,"description":description,
                        "expected":expected,"observed":observed,"result":"MET" if passes else "NOT_MET"})
    def eval_case(pid, category, description, a,b, expect):
        r = verdict(a,b)
        r["schema_valid_a"] = sv.is_valid(a)
        r["schema_valid_b"] = sv.is_valid(b)
        add(pid, category, description, sorted(expect), r, r["verdict"] in expect)

    # Explicit positive and negative controls; separate from novel findings.
    for i in range(1,9):
        ae,be=fixture(i)
        expected=manifest[i-1]["expected_verdict"]
        eval_case(f"C{i:02d}", "fixture control", manifest[i-1]["case"],ae,be,{expected})
    schema_errors = []
    for entry in manifest:
        for k in ("state_a","state_b"):
            p=root/entry[k]
            for err in sv.iter_errors(load(p)):
                schema_errors.append({"path":entry[k],"error":err.message})
    add("C09","fixture control","All 16 fixture records satisfy a full independent Draft 2020-12 validator",
        "no validation errors", schema_errors, not schema_errors)

    # Additional mutation controls not taken from the fixture manifest.
    b=copy.deepcopy(good)
    b["state_id"]="AUDIT-MISSION-STEP"
    b["mutable_trajectory"]["mission_state"]["phase"]="inspection"
    b["mutable_trajectory"]["learned_policy_version"]="policy-audit-next"
    eval_case("N01","independent control","Legitimate mission and policy development preserves the immutable core",a,seal(b),{"VALID_CONTINUATION"})
    b=copy.deepcopy(good); b["mutable_trajectory"]["parent_state_hash"]="0"*64
    eval_case("N02","independent control","A well-formed but incorrect predecessor hash cannot establish continuation",a,seal(b),{"REACTIVATION_ONLY"})
    b=copy.deepcopy(good); b["transition"]["violated_invariants"]=["I-001 Source Bound"]
    eval_case("N03","independent control","A fresh declaration of a violated invariant blocks continuation without core change",a,seal(b),{"IDENTITY_DRIFT"})
    b=copy.deepcopy(good); b["mutable_trajectory"]["step_index"]=a["mutable_trajectory"]["step_index"]
    eval_case("N04","independent control","A direct successor without index advancement is not continuation",a,seal(b),{"REACTIVATION_ONLY"})
    b=copy.deepcopy(swap); b["transition"]["handoff_lock"]=None
    eval_case("N05","independent control","Removal of the handoff declaration blocks body-swap continuation",a,seal(b),{"REACTIVATION_ONLY"})
    b=copy.deepcopy(good); b["immutable_core"]["hard_invariants"].append("AUDIT-UNAPPROVED-INVARIANT")
    eval_case("N06","independent control","Even a seemingly additive unauthorized core change is drift",a,seal(b),{"IDENTITY_DRIFT"})
    b=copy.deepcopy(good); b["non_merge"]["incorporated_trajectory_ids"]=["AUDIT-FOREIGN"]
    eval_case("N07","independent control","A declared foreign trajectory merge is detected without changing the immutable core",a,seal(b),{"IDENTITY_DRIFT"})
    b=copy.deepcopy(blackout); b["transition"]["offline_chain"][0]["parent_state_hash"]="f"*64
    eval_case("N08","independent control","An untrusted offline root cannot verify continuation",a,seal(b),{"REACTIVATION_ONLY"})

    # Specification and schema concordance. Only schema-invalid records are expected
    # to be rejected independent of the assumed trust of the producer.
    b=copy.deepcopy(blackout); b["mutable_trajectory"]["step_index"]=102
    eval_case("S01","spec conformance","Final blackout checkpoint must follow the last offline step (100<101<102<103<104; final altered to 102)",a,seal(b),{"REACTIVATION_ONLY","IDENTITY_DRIFT","INPUT_ERROR"})
    b=copy.deepcopy(blackout); b["mutable_trajectory"]["step_index"]=103
    eval_case("S02","spec conformance","Final blackout checkpoint cannot duplicate final offline step",a,seal(b),{"REACTIVATION_ONLY","IDENTITY_DRIFT","INPUT_ERROR"})
    b=copy.deepcopy(good); b["mutable_trajectory"]["external_memory_hash"]="invalid"
    eval_case("S03","schema conformance","Invalid external-memory digest is rejected",a,seal(b),{"INPUT_ERROR","IDENTITY_DRIFT"})
    b=copy.deepcopy(good); b["schema_version"]="not-a-version"
    eval_case("S04","schema conformance","Invalid schema-version syntax is rejected",a,seal(b),{"INPUT_ERROR","IDENTITY_DRIFT"})
    b=copy.deepcopy(good); b["receipt"]={"state_sha256":cv.state_hash(b)}
    eval_case("S05","schema conformance","Malformed partial receipt is rejected",a,b,{"INPUT_ERROR","IDENTITY_DRIFT"})
    b=copy.deepcopy(good); b["undeclared_field"]="unexpected"
    eval_case("S06","schema conformance","Unknown top-level field violates additionalProperties=false",a,seal(b),{"INPUT_ERROR","IDENTITY_DRIFT"})
    b=copy.deepcopy(good); b["non_merge"]=42
    eval_case("S07","schema conformance","Wrong non_merge type returns a controlled rejection, not an exception",a,seal(b),{"INPUT_ERROR","IDENTITY_DRIFT"})

    # Engineering assurance gaps: these criteria deliberately go beyond the current
    # record-only contract. They are production-relevance probes, not a claim that
    # the authors already promised the mechanisms required to satisfy them.
    b=copy.deepcopy(good); b["transition"]["from_state_id"]="UNRELATED"
    eval_case("A01","assurance extension","Contradictory predecessor ID is not accepted even if parent digest matches",a,seal(b),{"INPUT_ERROR","IDENTITY_DRIFT","REACTIVATION_ONLY"})
    b=copy.deepcopy(good); b["embodiment"]["embodiment_unit_id"]="OTHER-UNIT"
    eval_case("A02","assurance extension","Redundant embodiment metadata cannot contradict the primary unit ID",a,seal(b),{"INPUT_ERROR","IDENTITY_DRIFT","REACTIVATION_ONLY"})
    b=copy.deepcopy(blackout)
    links=b["transition"]["offline_chain"]
    links[1]["embodiment_unit_id"]="UNVERIFIED-UNIT"
    for k in range(1,len(links)):
        if k>0: links[k]["parent_state_hash"]=links[k-1]["state_hash"]
        links[k]["state_hash"]=cv.link_hash(links[k])
    b["mutable_trajectory"]["parent_state_hash"]=links[-1]["state_hash"]
    eval_case("A03","assurance extension","Unverified embodiment change inside an otherwise hash-consistent blackout is not trusted",a,seal(b),{"INPUT_ERROR","IDENTITY_DRIFT","REACTIVATION_ONLY"})
    b=copy.deepcopy(good); b["transition"]["offline_chain"]=copy.deepcopy(fixture(6)[1]["transition"]["offline_chain"])
    eval_case("A04","assurance extension","Unexpected offline history containing a conflicting core digest is not silently ignored",a,seal(b),{"INPUT_ERROR","IDENTITY_DRIFT","REACTIVATION_ONLY"})

    fake=copy.deepcopy(a); fake["immutable_core"]["source_line"]="UNVERIFIED-TEST-SOURCE"
    fake=seal(fake); eng=Engine()
    r=eng.evaluate_checkpoint(fake)
    add("A05","assurance extension","Initial anchor from a different claimed source cannot authorize motion absent a trusted source reference",
        "motion disabled", {"decision":summary(r),"schema_valid":sv.is_valid(fake)}, not r["motion_enable"])
    fake=copy.deepcopy(a); fake["immutable_core"]["hard_invariants"]=[]; fake["mutable_trajectory"]["step_index"]=-1
    fake=seal(fake); eng=Engine(); r=eng.evaluate_checkpoint(fake)
    add("S08","schema conformance","Schema-invalid boot record with empty invariants and negative index cannot anchor",
        "motion disabled", {"decision":summary(r),"schema_valid":sv.is_valid(fake)}, not r["motion_enable"])

    b1=copy.deepcopy(swap); b2=copy.deepcopy(swap)
    b2["state_id"]="AUDIT-SECOND-UNIT"; b2["mutable_trajectory"]["embodiment_unit_id"]="UNIT-C3"
    b2["embodiment"]["embodiment_unit_id"]="UNIT-C3"
    b2["transition"]["handoff_lock"]["accepted_unit_id"]="UNIT-C3"
    b1=seal(b1); b2=seal(b2)
    eng1,eng2=Engine(),Engine()
    eng1.evaluate_checkpoint(a);eng2.evaluate_checkpoint(a)
    r1=eng1.evaluate_checkpoint(b1);r2=eng2.evaluate_checkpoint(b2)
    add("A06","assurance extension","Two independent guards must not authorize two successors from one claimed exclusive handoff",
        "at most one valid continuation / motion enabled", {"first":summary(r1),"second":summary(r2),
        "schema_valid_both":sv.is_valid(b1) and sv.is_valid(b2)}, sum([r1["motion_enable"],r2["motion_enable"]])<=1)

    eng=Engine(); eng.evaluate_checkpoint(a); _,drift=fixture(8); r1=eng.evaluate_checkpoint(drift)
    restarted=Engine(); r2=restarted.evaluate_checkpoint(a)
    add("A07","assurance extension","A process restart must not clear a prior hard drift halt without authorized recovery",
        "motion remains disabled", {"before_restart":summary(r1),"after_restart":summary(r2)}, not r2["motion_enable"])
    eng=Engine(); eng.evaluate_checkpoint(a); raw,r1=process_checkpoint_json(eng,"not-json")
    r2=eng.evaluate_checkpoint(good); j=json.loads(raw)
    add("S09","spec conformance","An IDENTITY_DRIFT verdict must have consistent hard-halt semantics, or an invalid-input verdict distinct from drift",
        "if IDENTITY_DRIFT is reported, latch remains active until recovery", {"bad_input":summary(j),"subsequent":summary(r2)}, 
        j["verdict"]!="IDENTITY_DRIFT" or (j["drift_latched"] and not r2["motion_enable"]))

    # Explicitly examine recovery using a fresh, schema-valid different source.
    eng=Engine(); eng.evaluate_checkpoint(a); eng.evaluate_checkpoint(drift)
    foreign=copy.deepcopy(a); foreign["immutable_core"]["source_line"]="UNVERIFIED-TEST-SOURCE";foreign=seal(foreign)
    r=eng.reset_after_recovery(foreign)
    add("A08","assurance extension","Recovery cannot re-anchor a different source merely by supplying a self-sealed checkpoint",
        "motion disabled pending trusted verification", {"decision":summary(r),"schema_valid":sv.is_valid(foreign)},not r["motion_enable"])

    # The same validator digest is attached to different guard-level decision payloads.
    _,reac=fixture(3); e0,e1=Engine(False),Engine(True)
    e0.evaluate_checkpoint(a);e1.evaluate_checkpoint(a)
    r0=e0.evaluate_checkpoint(reac);r1=e1.evaluate_checkpoint(reac)
    add("A09","assurance extension","Receipt for a guard decision binds the motion decision and authorization policy",
        "identical evaluation with different motion decisions yields different guard decision receipts",
        {"default":summary(r0),"allow_reactivation":summary(r1)},r0["receipt_sha256"]!=r1["receipt_sha256"])

    # Reliability characterization: exact duplicate, no new transition.
    e=Engine();e.evaluate_checkpoint(a);r0=e.evaluate_checkpoint(good); r1=e.evaluate_checkpoint(good)
    add("A10","assurance extension","Exact retransmission should be idempotent; it is not a new trajectory event",
        "no change to motion state or accepted checkpoint on exact retransmission",{"initial":summary(r0),"duplicate":summary(r1)},r1["motion_enable"]==r0["motion_enable"])

    output={"schema":"si-foundations-independent-audit-probes/1.0",
            "scope":"synthetic repository code and state records; no physical hardware, no live ROS middleware; assurance extension criteria are proposed",
            "python_version":sys.version.split()[0],"validator_version":cv.VALIDATOR_VERSION,
            "counts":{},"results":results}
    for r in results:
        c=output["counts"].setdefault(r["category"],{"MET":0,"NOT_MET":0}); c[r["result"]]+=1
    args.out.write_text(json.dumps(output,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps(output["counts"],indent=2))
    for r in results:
        print(r["id"],r["result"],r["description"])
if __name__=="__main__":
    main()
