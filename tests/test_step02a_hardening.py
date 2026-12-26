"""Dated Stage 02A regressions for the confirmed Step 01 defects.

The archived audit is unchanged. Only the completed remediation IDs are gates;
open trust-dependent extensions must remain visible in the evaluation record.
"""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "validator"))
sys.path.insert(0, str(ROOT / "ros2_ws/src/si_continuity_guard"))
import continuity_validator as cv
from si_continuity_guard.validator_bridge import ContinuityGuardEngine
from si_continuity_guard.continuity_guard_node import process_checkpoint_json

def fixture(n, state):
    manifest = json.loads((ROOT / "tests/fixtures/manifest.json").read_text())
    return json.loads((ROOT / manifest[n-1]["state_" + state]).read_text())

class TestHardening(unittest.TestCase):
    def test_archived_probes_remediated_without_rewriting_baseline(self):
        probe = ROOT / "evaluations/step-01-baseline-2026-12-26/audit_probes.py"
        with tempfile.TemporaryDirectory() as td:
            output = Path(td) / "results.json"
            p = subprocess.run([sys.executable, str(probe), "--repo", str(ROOT),
                                "--out", str(output)], capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            cases = {r["id"]: r for r in json.loads(output.read_text())["results"]}
            required = ([f"C{i:02d}" for i in range(1,10)] +
                        [f"N{i:02d}" for i in range(1,9)] +
                        [f"S{i:02d}" for i in range(1,10)] +
                        ["A01","A02","A03","A04","A09","A10"])
            for pid in required:
                with self.subTest(probe=pid):
                    self.assertEqual(cases[pid]["result"], "MET", cases[pid])

    def test_schema_invalid_on_both_sides(self):
        a, b = fixture(4,"a"), fixture(4,"b")
        invalid = copy.deepcopy(a)
        invalid["mutable_trajectory"]["external_memory_hash"] = "invalid"
        for left,right in ((invalid,b),(a,invalid)):
            with self.assertRaises(cv.InputError):
                cv.evaluate(left,right)

    def test_invalid_direct_input_latches_and_does_not_advance(self):
        a,b = fixture(4,"a"),fixture(4,"b")
        eng = ContinuityGuardEngine()
        eng.evaluate_checkpoint(a)
        invalid = copy.deepcopy(b)
        invalid["non_merge"] = 1
        d = eng.evaluate_checkpoint(invalid)
        self.assertEqual(d["verdict"], cv.IDENTITY_DRIFT)
        self.assertTrue(d["drift_latched"])
        self.assertFalse(d["motion_enable"])
        self.assertEqual(eng.last_accepted_state, a)
        self.assertFalse(eng.evaluate_checkpoint(b)["motion_enable"])
        self.assertTrue(eng.reset_after_recovery(a)["motion_enable"])

    def test_strict_json_rejects_duplicate_keys_and_nonfinite(self):
        for text in ('{"x":1,"x":2}', '{"x":NaN}', '{"x":Infinity}', '{"x":-Infinity}'):
            with self.subTest(text=text):
                engine = ContinuityGuardEngine()
                raw, motion = process_checkpoint_json(engine, text)
                self.assertFalse(motion)
                self.assertTrue(json.loads(raw)["drift_latched"])
        a,b = fixture(4,"a"),fixture(4,"b")
        b["mutable_trajectory"]["mission_state"]["number"] = float("inf")
        with self.assertRaises(cv.InputError):
            cv.evaluate(a,b)

    def test_duplicate_never_overrides_halt_and_is_not_advancement(self):
        a,b = fixture(4,"a"),fixture(4,"b")
        engine = ContinuityGuardEngine()
        engine.evaluate_checkpoint(a)
        self.assertTrue(engine.evaluate_checkpoint(b)["motion_enable"])
        self.assertEqual(engine.evaluate_checkpoint(copy.deepcopy(b))["verdict"], "DUPLICATE_CHECKPOINT")
        self.assertEqual(engine.last_accepted_state,b)
        invalid = copy.deepcopy(b)
        invalid["schema_version"] = "invalid"
        engine.evaluate_checkpoint(invalid)
        self.assertFalse(engine.evaluate_checkpoint(b)["motion_enable"])
        self.assertTrue(engine.drift_latched)

    def test_duplicate_does_not_reenable_after_reactivation(self):
        a,b = fixture(4,"a"),fixture(4,"b")
        engine = ContinuityGuardEngine()
        engine.evaluate_checkpoint(a)
        engine.evaluate_checkpoint(b)
        unrelated = fixture(3,"b")
        self.assertFalse(engine.evaluate_checkpoint(unrelated)["motion_enable"])
        duplicate = engine.evaluate_checkpoint(b)
        self.assertEqual(duplicate["verdict"],"DUPLICATE_CHECKPOINT")
        self.assertFalse(duplicate["motion_enable"])

    def test_bad_recovery_preserves_accepted_state(self):
        a, b = fixture(4,"a"),fixture(8,"b")
        engine = ContinuityGuardEngine()
        engine.evaluate_checkpoint(a)
        engine.evaluate_checkpoint(b)
        invalid = copy.deepcopy(a)
        invalid["receipt"]["state_sha256"] = "f"*64
        decision = engine.reset_after_recovery(invalid)
        self.assertFalse(decision["motion_enable"])
        self.assertTrue(decision["drift_latched"])
        self.assertEqual(engine.last_accepted_state, a)

    def test_guard_digest_binds_policy_and_full_decision(self):
        a,b = fixture(3,"a"),fixture(3,"b")
        outputs=[]
        for policy in (False,True):
            e=ContinuityGuardEngine(policy)
            for d in (e.evaluate_checkpoint(a),e.evaluate_checkpoint(b)):
                digest=d["receipt_sha256"]
                body={k:v for k,v in d.items() if k!="receipt_sha256"}
                self.assertEqual(digest,cv.sha256_of(body))
                self.assertEqual(d["allow_motion_on_reactivation"],policy)
            outputs.append(d)
        self.assertNotEqual(outputs[0]["receipt_sha256"],outputs[1]["receipt_sha256"])
        self.assertEqual(outputs[0]["evaluation_receipt_sha256"],outputs[1]["evaluation_receipt_sha256"])

if __name__ == "__main__":
    unittest.main()
