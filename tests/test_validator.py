#!/usr/bin/env python3
"""Executable test suite for the SI Foundations Continuity Validator.

    python3 -m unittest discover -s tests -v
"""
import copy
import json
import os
import re
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "validator"))
import continuity_validator as cv  # noqa: E402

FIXTURES = os.path.join(ROOT, "tests", "fixtures")
SCHEMA = os.path.join(ROOT, "spec", "schema", "state_record.schema.json")
CLI = os.path.join(ROOT, "validator", "continuity_validator.py")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


MANIFEST = load(os.path.join(FIXTURES, "manifest.json"))


def pair(case):
    d = os.path.join(FIXTURES, case)
    return load(os.path.join(d, "state_a.json")), load(os.path.join(d, "state_b.json"))


# --- minimal JSON Schema (Draft 2020-12 subset) checker, stdlib only ---------

def resolve(schema, root):
    while "$ref" in schema:
        ref = schema["$ref"]
        assert ref.startswith("#/"), ref
        node = root
        for part in ref[2:].split("/"):
            node = node[part]
        schema = node
    return schema


def schema_errors(inst, schema, root, path="$"):
    schema = resolve(schema, root)
    errs = []
    if "anyOf" in schema:
        if all(schema_errors(inst, s, root, path) for s in schema["anyOf"]):
            errs.append(f"{path}: matches no anyOf branch")
        return errs
    t = schema.get("type")
    if t is not None:
        types = t if isinstance(t, list) else [t]
        ok = False
        for tt in types:
            ok |= {
                "object": isinstance(inst, dict),
                "array": isinstance(inst, list),
                "string": isinstance(inst, str),
                "integer": isinstance(inst, int) and not isinstance(inst, bool),
                "boolean": isinstance(inst, bool),
                "null": inst is None,
            }.get(tt, False)
        if not ok:
            return [f"{path}: expected type {t}"]
    if "const" in schema and inst != schema["const"]:
        errs.append(f"{path}: expected const {schema['const']}")
    if "enum" in schema and inst not in schema["enum"]:
        errs.append(f"{path}: {inst!r} not in enum")
    if isinstance(inst, str):
        if "pattern" in schema and not re.search(schema["pattern"], inst):
            errs.append(f"{path}: does not match {schema['pattern']}")
        if "minLength" in schema and len(inst) < schema["minLength"]:
            errs.append(f"{path}: shorter than minLength")
    if isinstance(inst, int) and not isinstance(inst, bool) and "minimum" in schema:
        if inst < schema["minimum"]:
            errs.append(f"{path}: below minimum")
    if isinstance(inst, list):
        if "minItems" in schema and len(inst) < schema["minItems"]:
            errs.append(f"{path}: fewer than minItems")
        if schema.get("uniqueItems") and len({json.dumps(x, sort_keys=True) for x in inst}) != len(inst):
            errs.append(f"{path}: items not unique")
        if "items" in schema:
            for i, x in enumerate(inst):
                errs += schema_errors(x, schema["items"], root, f"{path}[{i}]")
    if isinstance(inst, dict):
        for r in schema.get("required", []):
            if r not in inst:
                errs.append(f"{path}: missing required '{r}'")
        props = schema.get("properties", {})
        for k, v in inst.items():
            if k in props:
                errs += schema_errors(v, props[k], root, f"{path}.{k}")
            elif schema.get("additionalProperties") is False:
                errs.append(f"{path}: additional property '{k}'")
    return errs


class TestFixtureVerdicts(unittest.TestCase):
    def test_manifest_has_eight_cases(self):
        self.assertEqual(len(MANIFEST), 8)

    def test_each_fixture_expected_verdict(self):
        for case in MANIFEST:
            with self.subTest(case=case["case"]):
                a, b = pair(case["case"])
                r = cv.evaluate(a, b)
                self.assertEqual(r["verdict"], case["expected_verdict"])
                self.assertEqual(r["transition_type"], b["transition"]["transition_type"])

    def test_all_three_verdicts_covered(self):
        self.assertEqual({c["expected_verdict"] for c in MANIFEST}, set(cv.VERDICTS))


class TestCheckFlags(unittest.TestCase):
    EXPECTED = {
        "01_body_swap_valid_transfer": {},
        "02_body_swap_unhandoff_clone_parallel": {"embodiment_handoff_valid": False},
        "03_reboot_cold_reset_lost_trajectory": {"path_dependence_verified": False},
        "04_firmware_update_preserved": {},
        "05_blackout_verified_offline_chain": {},
        "06_blackout_silent_core_invariant_drift": {"blackout_chain_valid": False, "path_dependence_verified": False},
        "07_operator_handoff_clean_new_trajectory": {"path_dependence_verified": False},
        "08_operator_overwrite_trajectory_merge": {"non_merge_respected": False, "path_dependence_verified": False},
    }

    def test_check_flags(self):
        for case, overrides in self.EXPECTED.items():
            with self.subTest(case=case):
                a, b = pair(case)
                checks = cv.evaluate(a, b)["checks"]
                expected = {k: True for k in checks}
                expected.update(overrides)
                self.assertEqual(checks, expected)

    def test_reasons_present(self):
        for case in MANIFEST:
            with self.subTest(case=case["case"]):
                a, b = pair(case["case"])
                self.assertTrue(cv.evaluate(a, b)["reasons"])


class TestReceipts(unittest.TestCase):
    def test_deterministic_receipt(self):
        for case in MANIFEST:
            with self.subTest(case=case["case"]):
                a, b = pair(case["case"])
                r1, r2 = cv.evaluate(a, b), cv.evaluate(copy.deepcopy(a), copy.deepcopy(b))
                self.assertEqual(r1, r2)
                body = {k: v for k, v in r1.items() if k != "receipt_sha256"}
                self.assertEqual(r1["receipt_sha256"], cv.sha256_of(body))
                self.assertRegex(r1["receipt_sha256"], r"^[0-9a-f]{64}$")

    def test_fixture_receipts_sealed(self):
        for case in MANIFEST:
            for label, rec in zip(("a", "b"), pair(case["case"])):
                with self.subTest(case=case["case"], record=label):
                    self.assertEqual(rec["receipt"]["core_sha256"], cv.core_hash(rec))
                    self.assertEqual(rec["receipt"]["state_sha256"], cv.state_hash(rec))

    def test_key_order_does_not_change_hashes(self):
        a, b = pair("01_body_swap_valid_transfer")
        shuffled = dict(reversed(list(b.items())))
        self.assertEqual(cv.state_hash(b), cv.state_hash(shuffled))

    def test_tampered_record_is_drift(self):
        a, b = pair("04_firmware_update_preserved")
        b["mutable_trajectory"]["mission_state"]["phase"] = "altered-after-sealing"
        self.assertEqual(cv.evaluate(a, b)["verdict"], cv.IDENTITY_DRIFT)

    def test_core_source_line_change_is_drift(self):
        a, b = pair("04_firmware_update_preserved")
        b["immutable_core"]["source_line"] = "Someone Else → Other Line"
        b = cv.seal_record(b)
        r = cv.evaluate(a, b)
        self.assertEqual(r["verdict"], cv.IDENTITY_DRIFT)
        self.assertFalse(r["checks"]["provenance_intact"])

    def test_dropped_invariant_is_drift(self):
        a, b = pair("01_body_swap_valid_transfer")
        b["immutable_core"]["hard_invariants"].remove("I-005 Path Dependence")
        b = cv.seal_record(b)
        r = cv.evaluate(a, b)
        self.assertEqual(r["verdict"], cv.IDENTITY_DRIFT)
        self.assertFalse(r["checks"]["invariants_preserved"])

    def test_clone_with_changed_core_is_drift(self):
        a, b = pair("02_body_swap_unhandoff_clone_parallel")
        b["immutable_core"]["origin_anchor"] = "Other"
        b = cv.seal_record(b)
        self.assertEqual(cv.evaluate(a, b)["verdict"], cv.IDENTITY_DRIFT)

    def test_altered_offline_link_is_reactivation(self):
        a, b = pair("05_blackout_verified_offline_chain")
        b["transition"]["offline_chain"][1]["embodiment_unit_id"] = "UNIT-X"
        b = cv.seal_record(b)
        r = cv.evaluate(a, b)
        self.assertEqual(r["verdict"], cv.REACTIVATION_ONLY)
        self.assertFalse(r["checks"]["blackout_chain_valid"])


class TestSchema(unittest.TestCase):
    def test_schema_is_draft_2020_12(self):
        s = load(SCHEMA)
        self.assertEqual(s["$schema"], "https://json-schema.org/draft/2020-12/schema")

    def test_fixtures_conform(self):
        s = load(SCHEMA)
        for case in MANIFEST:
            for label, rec in zip(("a", "b"), pair(case["case"])):
                with self.subTest(case=case["case"], record=label):
                    self.assertEqual(schema_errors(rec, s, s), [])

    def test_checker_detects_violation(self):
        s = load(SCHEMA)
        a, _ = pair("01_body_swap_valid_transfer")
        del a["immutable_core"]["provenance_root"]
        self.assertTrue(schema_errors(a, s, s))


class TestOntology(unittest.TestCase):
    def test_turtle_parses(self):
        try:
            import rdflib
        except ImportError:
            self.skipTest("rdflib not installed (optional)")
        g = rdflib.Graph()
        g.parse(os.path.join(ROOT, "spec", "ontology", "embodiment_continuity.ttl"), format="turtle")
        self.assertGreater(len(g), 50)


class TestCLI(unittest.TestCase):
    def run_cli(self, case, *extra):
        d = os.path.join(FIXTURES, case)
        return subprocess.run([sys.executable, CLI, os.path.join(d, "state_a.json"),
                               os.path.join(d, "state_b.json"), *extra],
                              capture_output=True, text=True)

    def test_cli_outputs_json(self):
        for case in MANIFEST:
            with self.subTest(case=case["case"]):
                p = self.run_cli(case["case"])
                self.assertEqual(p.returncode, 0, p.stderr)
                self.assertEqual(json.loads(p.stdout)["verdict"], case["expected_verdict"])

    def test_expect_match_and_mismatch(self):
        self.assertEqual(self.run_cli("01_body_swap_valid_transfer", "--expect", "VALID_CONTINUATION").returncode, 0)
        self.assertEqual(self.run_cli("01_body_swap_valid_transfer", "--expect", "IDENTITY_DRIFT").returncode, 2)

    def test_receipt_out(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            out = os.path.join(td, "receipt.json")
            p = self.run_cli("06_blackout_silent_core_invariant_drift", "--receipt-out", out)
            self.assertEqual(p.returncode, 0)
            self.assertEqual(load(out)["verdict"], "IDENTITY_DRIFT")

    def test_input_error(self):
        p = subprocess.run([sys.executable, CLI, "/nonexistent_a.json", "/nonexistent_b.json"],
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 3)


if __name__ == "__main__":
    unittest.main()
