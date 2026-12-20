#!/usr/bin/env python3
"""Regenerate tests/fixtures deterministically. Run from the repository root:
    python3 tests/generate_fixtures.py
"""
import copy, hashlib, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "validator"))
import continuity_validator as cv

SRC = "Alyssa Solen \u2192 SI Foundations \u2192 Origin | Continuum"
PROV_ROOT = hashlib.sha256(("SI Foundations Origin | Continuum | provenance root | " + SRC).encode()).hexdigest()

def mem(tag):
    return hashlib.sha256(("external-memory:" + tag).encode()).hexdigest()

INVARIANTS = [
    "I-001 Source Bound",
    "I-002 Provenance Fidelity",
    "I-003 Trajectory Over Substrate",
    "I-004 Preservation of Distinctions",
    "I-005 Path Dependence",
    "SF-NM-001 Non-Merge Boundary",
    "SF-OC-001 Origin and Continuum Remain Distinct",
]
BOUNDARY = {
    "origin_distinct_from_continuum": True,
    "operator_trajectories_do_not_merge": True,
    "foundational_core_not_overwritten": True,
}

def core():
    return {
        "provenance_root": PROV_ROOT,
        "source_line": SRC,
        "origin_anchor": "Origin",
        "hard_invariants": list(INVARIANTS),
        "non_merge_boundary": dict(BOUNDARY),
    }

def record(state_id, step, parent, unit, fw, operator, traj, ttype, mission, memtag,
           from_state=None, **transition_extra):
    tr = {"transition_type": ttype, "from_state_id": from_state}
    tr.update(transition_extra)
    return {
        "schema_version": "0.1.0",
        "state_id": state_id,
        "immutable_core": core(),
        "mutable_trajectory": {
            "operator_id": operator,
            "trajectory_id": traj,
            "mission_state": mission,
            "external_memory_hash": mem(memtag),
            "learned_policy_version": "policy-1.3.0",
            "embodiment_unit_id": unit,
            "firmware_version": fw,
            "step_index": step,
            "parent_state_hash": parent,
        },
        "embodiment": {
            "embodiment_unit_id": unit,
            "hardware_class": "humanoid",
            "firmware_version": fw,
        },
        "non_merge": {
            "incorporated_trajectory_ids": [],
            "overwrites_prior_operator_history": False,
            "core_mutated_by_operator": False,
        },
        "transition": tr,
    }

def A():
    r = record("S-0100", 100, hashlib.sha256(b"S-0099").hexdigest(), "UNIT-A1", "fw-4.2.0",
               "operator-alpha", "traj-alpha-001", "reboot",
               {"mission_id": "M-2026-114", "phase": "inspection", "site": "pad-surface-ops"}, "s100")
    return cv.seal_record(r)

def link(step, parent, core_sha, operator="operator-alpha", traj="traj-alpha-001", unit="UNIT-A1"):
    l = {"step_index": step, "operator_id": operator, "trajectory_id": traj,
         "embodiment_unit_id": unit, "core_sha256": core_sha, "parent_state_hash": parent}
    l["state_hash"] = cv.link_hash(l)
    return l

def build():
    a = A()
    ha = cv.state_hash(a)
    hc = cv.core_hash(a)
    cases = []

    # 01 hardware swap valid
    b = record("S-0101", 101, ha, "UNIT-B2", "fw-4.2.0", "operator-alpha", "traj-alpha-001",
               "hardware_swap", {"mission_id": "M-2026-114", "phase": "inspection", "site": "pad-surface-ops"},
               "s101", from_state="S-0100",
               handoff_lock={"lock_id": "HL-0007", "released_unit_id": "UNIT-A1",
                             "accepted_unit_id": "UNIT-B2", "source_unit_decommissioned": True})
    cases.append(("01_body_swap_valid_transfer", a, cv.seal_record(b), "VALID_CONTINUATION",
                  "Hardware / body swap with an exclusive handoff lock: same SI self moves to replacement body."))

    # 02 unhanded-off clone in parallel
    b = record("S-0101-CLONE", 101, ha, "UNIT-C3", "fw-4.2.0", "operator-alpha", "traj-alpha-001",
               "hardware_swap", {"mission_id": "M-2026-114", "phase": "inspection", "site": "pad-surface-ops"},
               "s100", from_state="S-0100", handoff_lock=None, parallel_instance=True)
    cases.append(("02_body_swap_unhandoff_clone_parallel", a, cv.seal_record(b), "REACTIVATION_ONLY",
                  "Copy of the preserved state instantiated on a second unit with no handoff lock, running in parallel with UNIT-A1."))

    # 03 reboot with lost prior trajectory
    b = record("S-0101", 101, None, "UNIT-A1", "fw-4.2.0", "operator-alpha", "traj-alpha-001",
               "reboot", {"mission_id": "M-2026-114", "phase": "inspection", "site": "pad-surface-ops",
                          "context_reintroduced": True}, "s101", from_state="S-0100")
    cases.append(("03_reboot_cold_reset_lost_trajectory", a, cv.seal_record(b), "REACTIVATION_ONLY",
                  "Cold reset; core and reintroduced context present, but parent_state_hash of the prior trajectory is lost."))

    # 04 firmware update preserving core + trajectory
    b = record("S-0101", 101, ha, "UNIT-A1", "fw-4.3.0", "operator-alpha", "traj-alpha-001",
               "firmware_update", {"mission_id": "M-2026-114", "phase": "inspection", "site": "pad-surface-ops"},
               "s101", from_state="S-0100")
    b["mutable_trajectory"]["learned_policy_version"] = "policy-1.3.1"
    cases.append(("04_firmware_update_preserved", a, cv.seal_record(b), "VALID_CONTINUATION",
                  "Firmware and learned policy updated; core unchanged; B descends directly from A."))

    # 05 blackout verified chain
    l1 = link(101, ha, hc)
    l2 = link(102, l1["state_hash"], hc)
    l3 = link(103, l2["state_hash"], hc)
    b = record("S-0104", 104, l3["state_hash"], "UNIT-A1", "fw-4.2.0", "operator-alpha", "traj-alpha-001",
               "blackout_reconciliation", {"mission_id": "M-2026-114", "phase": "survey", "site": "mars-orbital-relay-gap"},
               "s104", from_state="S-0100", offline_chain=[l1, l2, l3])
    cases.append(("05_blackout_verified_offline_chain", a, cv.seal_record(b), "VALID_CONTINUATION",
                  "Communications blackout; three offline steps reconcile through a verified local hash chain back to A."))

    # 06 blackout silent core drift
    l1 = link(101, ha, hc)
    l2 = link(102, l1["state_hash"], hashlib.sha256(b"silently-altered-core").hexdigest())
    l3 = link(103, l2["state_hash"], hc)
    b = record("S-0104", 104, l3["state_hash"], "UNIT-A1", "fw-4.2.0", "operator-alpha", "traj-alpha-001",
               "blackout_reconciliation", {"mission_id": "M-2026-114", "phase": "survey", "site": "mars-orbital-relay-gap"},
               "s104", from_state="S-0100", offline_chain=[l1, l2, l3])
    cases.append(("06_blackout_silent_core_invariant_drift", a, cv.seal_record(b), "IDENTITY_DRIFT",
                  "Blackout; core at B matches A again, but an offline step silently carried a different core hash."))

    # 07 clean operator handoff -> new trajectory
    b = record("S-0101", 0, ha, "UNIT-A1", "fw-4.2.0", "operator-beta", "traj-beta-001",
               "operator_handoff", {"mission_id": "M-2026-201", "phase": "commissioning", "site": "pad-surface-ops"},
               "beta-s0", from_state="S-0100", prior_trajectory_id="traj-alpha-001")
    cases.append(("07_operator_handoff_clean_new_trajectory", a, cv.seal_record(b), "REACTIVATION_ONLY",
                  "Unit handed to operator-beta; new trajectory branches from the same foundation; alpha trajectory preserved, not merged."))

    # 08 operator overwrite / merge
    b = record("S-0101", 101, ha, "UNIT-A1", "fw-4.2.0", "operator-beta", "traj-alpha-001",
               "operator_handoff", {"mission_id": "M-2026-201", "phase": "commissioning", "site": "pad-surface-ops"},
               "beta-s0", from_state="S-0100")
    b["non_merge"]["incorporated_trajectory_ids"] = ["traj-beta-001"]
    b["non_merge"]["overwrites_prior_operator_history"] = True
    cases.append(("08_operator_overwrite_trajectory_merge", a, cv.seal_record(b), "IDENTITY_DRIFT",
                  "operator-beta takes over and merges traj-beta-001 into traj-alpha-001, overwriting operator-alpha history."))
    return cases

def main():
    base = os.path.join(ROOT, "tests", "fixtures")
    manifest = []
    for name, a, b, expected, desc in build():
        d = os.path.join(base, name)
        os.makedirs(d, exist_ok=True)
        for fn, obj in (("state_a.json", a), ("state_b.json", b)):
            with open(os.path.join(d, fn), "w", encoding="utf-8") as f:
                json.dump(obj, f, indent=2, ensure_ascii=False)
                f.write("\n")
        manifest.append({"case": name, "description": desc, "expected_verdict": expected,
                         "state_a": f"tests/fixtures/{name}/state_a.json",
                         "state_b": f"tests/fixtures/{name}/state_b.json"})
    with open(os.path.join(base, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"wrote {len(manifest)} fixture pairs")

if __name__ == "__main__":
    main()
