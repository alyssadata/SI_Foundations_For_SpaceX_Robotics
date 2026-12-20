#!/usr/bin/env python3
"""Automated unit & integration tests for the ROS 2 si_continuity_guard package."""

import ast
import json
import os
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROS2_WS = ROOT / "ros2_ws"
PKG_DIR = ROS2_WS / "src" / "si_continuity_guard"
FIXTURES = ROOT / "tests" / "fixtures"

sys.path.insert(0, str(PKG_DIR))

from si_continuity_guard.validator_bridge import (  # noqa: E402
    ANCHORED,
    ContinuityGuardEngine,
    IDENTITY_DRIFT,
    REACTIVATION_ONLY,
    VALID_CONTINUATION,
)
from si_continuity_guard.continuity_guard_node import process_checkpoint_json  # noqa: E402


def _load_fixture(case_name: str, which: str) -> dict:
    with open(FIXTURES / case_name / f"{which}.json", "r", encoding="utf-8") as f:
        return json.load(f)


class TestContinuityGuardEngine(unittest.TestCase):
    def test_initial_anchor_and_valid_continuation(self):
        engine = ContinuityGuardEngine(allow_motion_on_reactivation=False)
        state_a = _load_fixture("01_body_swap_valid_transfer", "state_a")
        state_b = _load_fixture("01_body_swap_valid_transfer", "state_b")

        d1 = engine.evaluate_checkpoint(state_a)
        self.assertEqual(d1["verdict"], ANCHORED)
        self.assertTrue(d1["motion_enable"])
        self.assertFalse(d1["drift_latched"])
        self.assertEqual(len(d1["receipt_sha256"]), 64)

        d2 = engine.evaluate_checkpoint(state_b)
        self.assertEqual(d2["verdict"], VALID_CONTINUATION)
        self.assertTrue(d2["motion_enable"])
        self.assertFalse(d2["drift_latched"])
        self.assertEqual(engine.last_accepted_state["state_id"], state_b["state_id"])
        self.assertEqual(len(engine.audit_log), 2)

    def test_reactivation_gating_default_false_and_configurable_true(self):
        state_a = _load_fixture("03_reboot_cold_reset_lost_trajectory", "state_a")
        state_b = _load_fixture("03_reboot_cold_reset_lost_trajectory", "state_b")

        strict_engine = ContinuityGuardEngine(allow_motion_on_reactivation=False)
        strict_engine.evaluate_checkpoint(state_a)
        d_strict = strict_engine.evaluate_checkpoint(state_b)
        self.assertEqual(d_strict["verdict"], REACTIVATION_ONLY)
        self.assertFalse(d_strict["motion_enable"])
        self.assertFalse(d_strict["drift_latched"])
        self.assertEqual(strict_engine.last_accepted_state["state_id"], state_a["state_id"])

        permissive_engine = ContinuityGuardEngine(allow_motion_on_reactivation=True)
        permissive_engine.evaluate_checkpoint(state_a)
        d_perm = permissive_engine.evaluate_checkpoint(state_b)
        self.assertEqual(d_perm["verdict"], REACTIVATION_ONLY)
        self.assertTrue(d_perm["motion_enable"])
        self.assertFalse(d_perm["drift_latched"])
        self.assertEqual(permissive_engine.last_accepted_state["state_id"], state_b["state_id"])

    def test_identity_drift_latches_motion_halt_until_explicit_recovery(self):
        engine = ContinuityGuardEngine(allow_motion_on_reactivation=False)
        state_a = _load_fixture("08_operator_overwrite_trajectory_merge", "state_a")
        state_drift = _load_fixture("08_operator_overwrite_trajectory_merge", "state_b")
        state_valid = _load_fixture("01_body_swap_valid_transfer", "state_b")

        engine.evaluate_checkpoint(state_a)
        d_drift = engine.evaluate_checkpoint(state_drift)
        self.assertEqual(d_drift["verdict"], IDENTITY_DRIFT)
        self.assertFalse(d_drift["motion_enable"])
        self.assertTrue(d_drift["drift_latched"])
        # Drifted state must not overwrite last_accepted_state
        self.assertEqual(engine.last_accepted_state["state_id"], state_a["state_id"])

        # Even a valid follow-up checkpoint stays halted while drift_latched is True
        d_latched = engine.evaluate_checkpoint(state_valid)
        self.assertEqual(d_latched["verdict"], IDENTITY_DRIFT)
        self.assertFalse(d_latched["motion_enable"])
        self.assertTrue(d_latched["drift_latched"])
        self.assertTrue(d_latched.get("latched_halt"))

        # Explicit operator recovery clears the latch and re-anchors
        d_rec = engine.reset_after_recovery(state_a)
        self.assertEqual(d_rec["verdict"], ANCHORED)
        self.assertTrue(d_rec["motion_enable"])
        self.assertFalse(d_rec["drift_latched"])

    def test_process_checkpoint_json_fails_closed(self):
        engine = ContinuityGuardEngine()
        verdict_json, motion_enable = process_checkpoint_json(engine, "{not-valid-json")
        parsed = json.loads(verdict_json)
        self.assertFalse(motion_enable)
        self.assertEqual(parsed["verdict"], IDENTITY_DRIFT)
        self.assertEqual(len(parsed["receipt_sha256"]), 64)


class TestLiveEmbodimentSimulator(unittest.TestCase):
    def test_five_stage_standalone_simulation_and_deterministic_receipts(self):
        sim_script = PKG_DIR / "si_continuity_guard" / "sim_embodiment_runner.py"
        with tempfile.TemporaryDirectory() as tmpdir:
            out1 = Path(tmpdir) / "run1.json"
            out2 = Path(tmpdir) / "run2.json"

            p1 = subprocess.run(
                [sys.executable, str(sim_script), "--standalone", "--fast", "--json-out", str(out1)],
                capture_output=True,
                text=True,
                cwd=str(ROOT),
            )
            self.assertEqual(p1.returncode, 0, msg=p1.stderr)

            p2 = subprocess.run(
                [sys.executable, str(sim_script), "--standalone", "--fast", "--json-out", str(out2)],
                capture_output=True,
                text=True,
                cwd=str(ROOT),
            )
            self.assertEqual(p2.returncode, 0, msg=p2.stderr)

            r1 = json.loads(out1.read_text(encoding="utf-8"))
            r2 = json.loads(out2.read_text(encoding="utf-8"))

            self.assertEqual(len(r1["stages"]), 5)
            self.assertEqual(
                [s["verdict"] for s in r1["stages"]],
                [ANCHORED, VALID_CONTINUATION, VALID_CONTINUATION, VALID_CONTINUATION, IDENTITY_DRIFT],
            )
            self.assertEqual(
                [s["motion_enable"] for s in r1["stages"]],
                [True, True, True, True, False],
            )
            self.assertEqual(
                [s["drift_latched"] for s in r1["stages"]],
                [False, False, False, False, True],
            )
            self.assertFalse(r1["final_motion_enable"])
            self.assertTrue(r1["final_drift_latched"])

            # Deterministic SHA-256 receipts across independent runs
            receipts1 = [s["receipt_sha256"] for s in r1["stages"]]
            receipts2 = [s["receipt_sha256"] for s in r2["stages"]]
            for rc in receipts1:
                self.assertEqual(len(rc), 64)
            self.assertEqual(receipts1, receipts2)


class TestRos2PackageStructure(unittest.TestCase):
    def test_package_xml_and_required_files(self):
        pkg_xml = PKG_DIR / "package.xml"
        self.assertTrue(pkg_xml.is_file())
        tree = ET.parse(pkg_xml)
        root = tree.getroot()
        self.assertEqual(root.attrib.get("format"), "3")
        self.assertEqual(root.findtext("name"), "si_continuity_guard")
        self.assertEqual(root.findtext("export/build_type"), "ament_python")

        deps = {el.text for el in root.findall("exec_depend")}
        self.assertIn("rclpy", deps)
        self.assertIn("std_msgs", deps)

        required = [
            PKG_DIR / "setup.py",
            PKG_DIR / "setup.cfg",
            PKG_DIR / "resource" / "si_continuity_guard",
            PKG_DIR / "launch" / "continuity_guard.launch.py",
            ROS2_WS / "Dockerfile",
        ]
        for path in required:
            self.assertTrue(path.is_file(), msg=f"Missing required ROS 2 file: {path}")

    def test_all_package_python_files_parse_cleanly(self):
        py_files = list(PKG_DIR.rglob("*.py"))
        self.assertGreaterEqual(len(py_files), 6)
        for py_file in py_files:
            source = py_file.read_text(encoding="utf-8")
            ast.parse(source, filename=str(py_file))


if __name__ == "__main__":
    unittest.main()
