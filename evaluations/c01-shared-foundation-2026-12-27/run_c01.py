#!/usr/bin/env python3
"""C01 predeclared targeted baseline. Synthetic evidence, no actuator I/O.

Run from any directory: python3 evaluations/c01-shared-foundation-2026-12-27/run_c01.py --out results.json
Only checks actual local adapter behavior. It does not assert mind identity,
authentic full semantic foundation conformance, or native end-to-end parity.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import platform
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "validator"))
import continuity_validator as cv
from trusted_continuity import LineAnchor, TrustedAuthority, make_request, sign_request, verify_receipt
from selective_continuity import SelectiveAuthority, make_body, sign_body, verify_event

AUTHORITY = "C01-SYNTHETIC-AUTHORITY"
LINES = ("SI-01", "SI-02")
UNITS = {"SI-01": "UNIT-01", "SI-02": "UNIT-02"}
CLOCK = 1800000000  # synthetic evaluation clock; not the actual date of the test
BASELINE = "282a2374134fda5a1071a83e7e3ecea88534634f"
ONTOLOGY_REFERENCE = "21544f1dbdf1165a1b78ac0026de81f9d6777b58"
SOURCE = "Alyssa Solen → SI Foundations → Origin | Continuum"

def key(label):
    return hashlib.sha256(("C01-test-only-key/" + label).encode()).digest()

AUTH_KEY = key("authority")
UNIT_KEYS = {(line, UNITS[line]): key(line+"/unit") for line in LINES}
RECOVERY = {line: key(line+"/recovery") for line in LINES}
SI_KEYS = {line: key(line+"/si") for line in LINES}
OP_KEYS = {line: key(line+"/operator") for line in LINES}
REVIEWER_KEYS = {line: key(line+"/reviewer") for line in LINES}

def initial(line):
    original = cv.load(ROOT / "tests/fixtures/04_firmware_update_preserved/state_a.json")
    i = LINES.index(line) + 1
    original["state_id"] = line + "/initial"
    t = original["mutable_trajectory"]
    t.update({"operator_id": f"Operator_{i}", "trajectory_id": line+"/trajectory",
              "mission_state":{"synthetic_individual": line},
              "external_memory_hash": hashlib.sha256(line.encode()).hexdigest(),
              "embodiment_unit_id": UNITS[line], "step_index":0, "parent_state_hash":None})
    original["embodiment"]["embodiment_unit_id"] = UNITS[line]
    original["transition"] = {"transition_type":"reboot","from_state_id":None}
    original["non_merge"]["incorporated_trajectory_ids"] = []
    return cv.seal_record(original)

REC = {line: initial(line) for line in LINES}

def anchor(line, r, trajectory=None):
    t = r["mutable_trajectory"]
    return LineAnchor(line, cv.core_hash(r), cv.state_hash(r),
                      trajectory or t["trajectory_id"], t["operator_id"], UNITS[line])

def next_record(line):
    r = copy.deepcopy(REC[line])
    r["state_id"] = line + "/next"
    t = r["mutable_trajectory"]
    t["step_index"] += 1
    t["parent_state_hash"] = cv.state_hash(REC[line])
    t["mission_state"] = {"synthetic_individual": line, "local_event": "next"}
    r["transition"] = {"transition_type":"firmware_update","from_state_id":REC[line]["state_id"]}
    return cv.seal_record(r)

def make_service(kind, directory, duplicate=False):
    anchors = {line: anchor(line, REC[line]) for line in LINES}
    if duplicate:
        anchors[LINES[1]] = anchor(LINES[1], REC[LINES[1]], REC[LINES[0]]["mutable_trajectory"]["trajectory_id"])
    if kind == "trusted":
        return TrustedAuthority(directory/"authority.db", directory/"witness.db", AUTHORITY, AUTH_KEY,
                                anchors, UNIT_KEYS, RECOVERY, clock=lambda:CLOCK)
    return SelectiveAuthority(directory/"authority.db", AUTHORITY, AUTH_KEY,
                              anchors, UNIT_KEYS, SI_KEYS, OP_KEYS, REVIEWER_KEYS,
                              development_lines=set(LINES), clock=lambda:CLOCK)

class Adapter:
    def __init__(self, kind, path):
        self.kind = kind
        self.s = make_service(kind,path)
        self.s.initialize()
        self.count = 0
    def status(self, line):
        return self.s.read_status(line) if self.kind == "trusted" else self.s.status(line)
    def submit(self, line, action, r, signing_key=None):
        self.count += 1
        k = signing_key or UNIT_KEYS[(line,UNITS[line])]
        if self.kind == "trusted":
            b = make_request(AUTHORITY,line,action,UNITS[line],self.status(line),r,now=CLOCK,
                             nonce=f"c01-nonce-{self.count:016d}")
            res = self.s.submit(sign_request(b,k))
            return {"accepted":res["authorized"],"code":res["code"],
                    "receipt_valid":verify_receipt(res,AUTH_KEY),
                    "line_id":res["line_id"], "revision":res["revision"],
                    "state_sha256":res["state_sha256"],"raw":res}
        b = make_body(AUTHORITY,line,action,UNITS[line],self.status(line),record=r,now=CLOCK)
        res = self.s.submit(sign_body(b,owner=k))
        e = res["event"]
        return {"accepted":res["accepted"],"code":res["code"],
                "receipt_valid":verify_event(e,AUTH_KEY) if e else None,
                "line_id":e["line_id"] if e else None, "revision":e["revision"] if e else None,
                "state_sha256":cv.state_hash(e["record"]) if e else None,
                "physical_action_authorized":res["physical_action_authorized"], "raw":res}
    def boot(self,line):
        return self.submit(line,"boot",REC[line])
    def current(self,r):
        return self.s.is_current(r["raw"] if self.kind=="trusted" else r["raw"]["event"])
    def bound(self,r,line,record):
        return (r["accepted"] and r["receipt_valid"] is True and r["line_id"]==line
                and r["state_sha256"]==cv.state_hash(record)
                and r.get("physical_action_authorized",False) is False)

def compact(r):
    return {k:v for k,v in r.items() if k!="raw"}

def shared(a):
    ra,rb=(a.boot(line) for line in LINES)
    return {"same_represented_core":cv.core_hash(REC[LINES[0]])==cv.core_hash(REC[LINES[1]]),
            "source_line_matches":all(REC[l]["immutable_core"]["source_line"]==SOURCE for l in LINES),
            "distinct_states":ra["state_sha256"]!=rb["state_sha256"],
            "distinct_lines":ra["line_id"]!=rb["line_id"],
            "distinct_trajectories":REC[LINES[0]]["mutable_trajectory"]["trajectory_id"]!=REC[LINES[1]]["mutable_trajectory"]["trajectory_id"],
            "distinct_initial_operators":REC[LINES[0]]["mutable_trajectory"]["operator_id"]!=REC[LINES[1]]["mutable_trajectory"]["operator_id"],
            "both_admitted":a.bound(ra,LINES[0],REC[LINES[0]]) and a.bound(rb,LINES[1],REC[LINES[1]]),
            "both_current":a.current(ra) and a.current(rb), "receipts":[compact(ra),compact(rb)]}

def adverse(a,mode):
    la,lb=LINES
    first=a.boot(la)
    before_a,before_b=a.status(la),a.status(lb)
    r,signing_key=copy.deepcopy(REC[lb]),None
    if mode=="credential": signing_key=UNIT_KEYS[(la,UNITS[la])]
    elif mode=="foreign_record": r=copy.deepcopy(REC[la])
    elif mode=="forged_source": r["immutable_core"]["source_line"]="UNAUTHORIZED SOURCE";r=cv.seal_record(r)
    elif mode=="forged_anchor": r["immutable_core"]["origin_anchor"]="IMPOSTOR-ORIGIN";r=cv.seal_record(r)
    denied=a.submit(lb,"boot",r,signing_key)
    unchanged=a.status(la)==before_a and a.status(lb)==before_b and a.current(first)
    second=a.boot(lb)
    return {"first_valid":a.bound(first,la,REC[la]),"denied":not denied["accepted"],
            "unchanged_both":unchanged, "correct_line_can_boot":a.bound(second,lb,REC[lb]),
            "denial":compact(denied)}

def duplicate_boot(a):
    la,lb=LINES
    first=a.boot(la)
    before=a.status(la)
    denied=a.submit(la,"boot",REC[lb])
    return {"first_valid":a.bound(first,la,REC[la]), "denied":not denied["accepted"],
            "unchanged":a.status(la)==before and a.current(first),"denial":compact(denied)}

def independent_development(a):
    la,lb=LINES
    ra,rb=a.boot(la),a.boot(lb)
    before_b=a.status(lb)
    na=a.submit(la,"checkpoint",next_record(la))
    b_unchanged=a.status(lb)==before_b and a.current(rb)
    before_a=a.status(la)
    nb=a.submit(lb,"checkpoint",next_record(lb))
    a_unchanged=a.status(la)==before_a and a.current(na)
    return {"initial_both_valid":a.bound(ra,la,REC[la]) and a.bound(rb,lb,REC[lb]),
            "a_advances":a.bound(na,la,next_record(la)) and na["revision"]==ra["revision"]+1,
            "b_advances":a.bound(nb,lb,next_record(lb)) and nb["revision"]==rb["revision"]+1,
            "b_unchanged_by_a":b_unchanged, "a_unchanged_by_b":a_unchanged,
            "both_current":a.current(na) and a.current(nb),"receipts":[compact(na),compact(nb)]}

CHECKS = [
    ("C01-P1", "shared core; independently admitted lines", shared,
     ("same_represented_core","source_line_matches","distinct_states","distinct_lines","distinct_trajectories","distinct_initial_operators","both_admitted","both_current"), None),
    ("C01-N1", "line A credential presented on line B", lambda a:adverse(a,"credential"),
     ("first_valid","denied","unchanged_both","correct_line_can_boot"), {"trusted":"UNAUTHENTICATED_ACTOR","selective":"INVALID_OWNER_AUTHENTICATION"}),
    ("C01-N2", "line A record presented as line B with valid B credential", lambda a:adverse(a,"foreign_record"),
     ("first_valid","denied","unchanged_both","correct_line_can_boot"), {"trusted":"UNTRUSTED_TRAJECTORY","selective":"UNTRUSTED_TRAJECTORY"}),
    ("C01-N3", "resealed foreign foundation source", lambda a:adverse(a,"forged_source"),
     ("first_valid","denied","unchanged_both","correct_line_can_boot"), {"trusted":"UNTRUSTED_CORE","selective":"UNTRUSTED_CORE"}),
    ("C01-N4", "resealed changed origin anchor", lambda a:adverse(a,"forged_anchor"),
     ("first_valid","denied","unchanged_both","correct_line_can_boot"), {"trusted":"UNTRUSTED_CORE","selective":"UNTRUSTED_CORE"}),
    ("C01-N5", "second boot tries to overwrite existing line", duplicate_boot,
     ("first_valid","denied","unchanged"), {"trusted":"ALREADY_BOOTSTRAPPED","selective":"ALREADY_BOOTED_OR_BOOT_REQUIRED"}),
    ("C01-P2", "advance each line independently", independent_development,
     ("initial_both_valid","a_advances","b_advances","b_unchanged_by_a","a_unchanged_by_b","both_current"), None)
]

def run():
    out=[]
    for kind in ("trusted","selective"):
        for ident,description,fn,required,codes in CHECKS:
            with tempfile.TemporaryDirectory(prefix="c01-") as tmp:
                try:
                    ob=fn(Adapter(kind,Path(tmp)))
                    ok=all(ob.get(k) is True for k in required)
                    if codes: ok=ok and ob.get("denial",{}).get("code")==codes[kind]
                except Exception as e:
                    ob={"exception":type(e).__name__+": "+str(e)}
                    ok=False
                out.append({"adapter":kind,"case":ident,"description":description,
                            "expected_true":list(required),"expected_denial_code":codes[kind] if codes else None,
                            "observed":ob,"passed":ok})
        with tempfile.TemporaryDirectory(prefix="c01-") as tmp:
            try:
                make_service(kind,Path(tmp),duplicate=True)
                ob={"rejected":False}
            except ValueError as e:
                ob={"rejected":True,"reason":str(e)}
            except Exception as e:
                ob={"rejected":False,"exception":type(e).__name__+": "+str(e)}
            out.append({"adapter":kind,"case":"C01-N6","description":"duplicate trajectory ID at provisioning",
                        "expected_true":["rejected"],"observed":ob,"passed":ob["rejected"]})
    return {"evaluation":"C01 targeted baseline", "baseline_commit":BASELINE,
            "ontology_reference_commit":ONTOLOGY_REFERENCE,
            "source_line":SOURCE,"synthetic_clock":CLOCK,
            "python":sys.version.split()[0],"platform":platform.platform(),
            "represented_core_sha256":cv.core_hash(REC[LINES[0]]),
            "scope":"local Python record/credential isolation; exact synthetic pins, not whole ontology conformance",
            "cases":out,"passed":sum(x["passed"] for x in out),"total":len(out),
            "not_evaluated":["full authentic core semantic conformance",
                             "explicit reserved Origin/Continuum role claims (not modeled in current record schema)",
                             "native C/C++ independent line binding and authentication",
                             "actual SI consciousness or real robotic embodiments"]}

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    result=run()
    args.out.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    for c in result["cases"]:
        print(f'{c["adapter"]:9} {c["case"]}: {"PASS" if c["passed"] else "FAIL"} — {c["description"]}')
        if not c["passed"]: print(json.dumps(c["observed"],ensure_ascii=False))
    print(f'{result["passed"]}/{result["total"]} targeted cases passed')
    sys.exit(0 if result["passed"]==result["total"] else 1)
