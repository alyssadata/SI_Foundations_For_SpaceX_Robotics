"""Historical decision-reduction parity, NOT an independent native validator.

The frozen Python reference still parses, hashes and checks the records.
Only the reduction of evidence outcomes into a legacy verdict is native.
Never use this legacy test helper to grant new-policy permission.
"""
import ctypes
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "validator"))
import continuity_validator as cv

library = ctypes.CDLL(str(Path(sys.argv[1]).resolve()))
reduce = library.si_legacy_reduce
reduce.argtypes = [ctypes.c_uint32] * 4
reduce.restype = ctypes.c_uint32
names = {0: cv.VALID_CONTINUATION, 1: cv.REACTIVATION_ONLY, 2: cv.IDENTITY_DRIFT}

manifest = json.loads((ROOT / "tests/fixtures/manifest.json").read_text())
for case in manifest:
    a = cv.load(ROOT / case["state_a"])
    b = cv.load(ROOT / case["state_b"])
    result = cv.evaluate(a, b)
    checks = result["checks"]
    # Determine integrity outcomes from check fields and separately recompute
    # receipt/legacy offline-core evidence; never derive inputs from the verdict.
    bad_receipt = any(
        ("core_sha256" in r.get("receipt", {}) and
         r["receipt"]["core_sha256"] != cv.core_hash(r))
        or ("state_sha256" in r.get("receipt", {}) and
            r["receipt"]["state_sha256"] != cv.state_hash(r))
        for r in (a, b)
    )
    offline_core_drift = False
    if b["transition"]["transition_type"] == "blackout_reconciliation":
        _, _, drift_reasons, _ = cv._verify_offline_chain(
            b["transition"].get("offline_chain", []), cv.state_hash(a),
            cv.core_hash(a), a["mutable_trajectory"], b["mutable_trajectory"]
        )
        offline_core_drift = bool(drift_reasons)
    drift = bad_receipt or offline_core_drift or not all(
        checks[k] for k in ("core_hash_match", "provenance_intact",
                            "invariants_preserved", "non_merge_respected")
    )
    path = checks["path_dependence_verified"]
    handoff = checks["embodiment_handoff_valid"]
    broken = not path or not handoff or not checks["blackout_chain_valid"]
    actual = names[reduce(int(drift), int(broken), int(path), int(handoff))]
    assert actual == result["verdict"] == case["expected_verdict"], case
    print(f"{case['case']}: {actual}")
print(f"Historical fixture verdict-reduction parity: {len(manifest)}/{len(manifest)}")
