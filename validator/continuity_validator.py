#!/usr/bin/env python3
"""SI Foundations Continuity Validator (v0.1.1).

Evaluates two SI Embodied State Records (state A, then state B) across a
reboot/reset, firmware update, hardware/body swap, communications blackout,
or operator handoff, and returns one of three verdicts:

    VALID_CONTINUATION   immutable core intact AND B descends from A on the
                         same operator trajectory (directly, or through a
                         verified offline hash chain), with a valid handoff.
    REACTIVATION_ONLY    immutable core intact, but path dependence from A is
                         not established (preserved state brought back into
                         use, clone without handoff lock, new operator fork).
    IDENTITY_DRIFT       immutable core changed, provenance/source-line altered,
                         hard invariant dropped, non-merge boundary broken,
                         recorded receipt mismatch, or operator trajectories
                         merged/overwritten.

Python 3.8+; requires jsonschema with Draft 2020-12 support.

Usage:
    python3 validator/continuity_validator.py state_a.json state_b.json         [--receipt-out receipt.json] [--expect VALID_CONTINUATION]

Exit codes: 0 = evaluated; 2 = --expect mismatch; 3 = input error.
"""

import argparse
import hashlib
import json
import math
import sys
from functools import lru_cache
from pathlib import Path

from jsonschema import Draft202012Validator

VALIDATOR_VERSION = "0.1.1"
SOURCE_LINE = "Alyssa Solen \u2192 SI Foundations \u2192 Origin | Continuum"

VALID_CONTINUATION = "VALID_CONTINUATION"
REACTIVATION_ONLY = "REACTIVATION_ONLY"
IDENTITY_DRIFT = "IDENTITY_DRIFT"
VERDICTS = (VALID_CONTINUATION, REACTIVATION_ONLY, IDENTITY_DRIFT)

TRANSITION_TYPES = (
    "reboot",
    "firmware_update",
    "hardware_swap",
    "blackout_reconciliation",
    "operator_handoff",
)

CORE_FIELDS = (
    "provenance_root",
    "source_line",
    "origin_anchor",
    "hard_invariants",
    "non_merge_boundary",
)
TRAJECTORY_REQUIRED = (
    "operator_id",
    "trajectory_id",
    "mission_state",
    "external_memory_hash",
    "learned_policy_version",
    "embodiment_unit_id",
    "firmware_version",
    "step_index",
    "parent_state_hash",
)


class InputError(Exception):
    pass


# ---------------------------------------------------------------- hashing

def canonical_json(obj):
    """Deterministic canonical JSON: sorted keys, no whitespace, UTF-8."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def sha256_of(obj):
    return hashlib.sha256(canonical_json(obj).encode("utf-8")).hexdigest()


def core_hash(record):
    return sha256_of(record["immutable_core"])


def state_hash(record):
    """Hash of the full state record, excluding the derived 'receipt' block."""
    body = {k: v for k, v in record.items() if k != "receipt"}
    return sha256_of(body)


def link_hash(link):
    body = {k: v for k, v in link.items() if k != "state_hash"}
    return sha256_of(body)


def seal_record(record):
    """Return a copy of record with receipt.core_sha256 / state_sha256 filled."""
    out = json.loads(json.dumps(record))
    out.pop("receipt", None)
    out["receipt"] = {
        "core_sha256": core_hash(out),
        "state_sha256": state_hash(out),
    }
    return out


# ---------------------------------------------------------------- structure

def _require(cond, msg):
    if not cond:
        raise InputError(msg)


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        _require(key not in result, "duplicate JSON object key: " + repr(key))
        result[key] = value
    return result


def _reject_constant(value):
    raise InputError("non-finite JSON constant: " + value)


def strict_json_loads(payload):
    """Reject ambiguous or non-standard JSON at every serialized ingress."""
    try:
        return json.loads(payload, object_pairs_hook=_unique_object,
                          parse_constant=_reject_constant)
    except (ValueError, TypeError, RecursionError) as exc:
        raise InputError(f"invalid JSON: {exc}") from exc


def _check_json_value(value, path):
    """Validate actual JSON representation before schema validation and hashing."""
    if value is None or type(value) in (bool, int):
        return
    if type(value) is float:
        _require(math.isfinite(value), f"{path}: non-finite number")
        return
    if type(value) is str:
        try:
            value.encode("utf-8")
        except UnicodeEncodeError as exc:
            raise InputError(f"{path}: invalid UTF-8 string") from exc
        return
    if type(value) is list:
        for i, child in enumerate(value):
            _check_json_value(child, f"{path}[{i}]")
        return
    if type(value) is dict:
        for key, child in value.items():
            _require(type(key) is str, f"{path}: object keys must be strings")
            _check_json_value(key, path)
            _check_json_value(child, f"{path}.{key}")
        return
    raise InputError(f"{path}: value is not a JSON type")


@lru_cache(maxsize=1)
def _schema_validator():
    schema_path = Path(__file__).resolve().parent.parent / "spec/schema/state_record.schema.json"
    try:
        schema = strict_json_loads(schema_path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise InputError(f"cannot read state-record schema: {exc}") from exc
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def check_structure(record, label):
    """Enforce the published Draft 2020-12 schema, before semantic evaluation."""
    try:
        _check_json_value(record, label)
        error = next(_schema_validator().iter_errors(record), None)
    except RecursionError as exc:
        raise InputError(f"{label}: excessively nested JSON") from exc
    if error is not None:
        path = ".".join(str(part) for part in error.absolute_path)
        raise InputError(f"{label}{'.' + path if path else ''}: {error.message}")
    traj = record["mutable_trajectory"]
    tr = record["transition"]
    # The wire contract keeps step indices as JSON integers, not floats.
    _require(type(traj["step_index"]) is int, f"{label}: step_index must be an integer")
    for i, link in enumerate(tr.get("offline_chain", [])):
        _require(type(link["step_index"]) is int, f"{label}: offline link {i} step_index must be an integer")
    embodiment = record.get("embodiment")
    if embodiment is not None:
        for key in ("embodiment_unit_id", "firmware_version"):
            if key in embodiment:
                _require(embodiment[key] == traj[key], f"{label}: conflicting embodiment.{key}")
    _require(tr["transition_type"] == "blackout_reconciliation" or not tr.get("offline_chain"),
             f"{label}: offline_chain supplied for a non-blackout transition")


# ---------------------------------------------------------------- evaluation

def evaluate(a, b):
    check_structure(a, "state_a")
    check_structure(b, "state_b")

    ca, cb = a["immutable_core"], b["immutable_core"]
    ta, tb = a["mutable_trajectory"], b["mutable_trajectory"]
    trb = b["transition"]
    ttype = trb["transition_type"]

    ha_core, hb_core = core_hash(a), core_hash(b)
    ha_state, hb_state = state_hash(a), state_hash(b)

    drift = []        # IDENTITY_DRIFT reasons
    broken = []       # REACTIVATION_ONLY reasons
    notes = []

    # --- recorded receipt integrity (a tampered record is drift)
    for label, rec, ch, sh in (("state_a", a, ha_core, ha_state), ("state_b", b, hb_core, hb_state)):
        rc = rec.get("receipt")
        if isinstance(rc, dict):
            if "core_sha256" in rc and rc["core_sha256"] != ch:
                drift.append(f"{label}: recorded receipt.core_sha256 does not match recomputed immutable core hash.")
            if "state_sha256" in rc and rc["state_sha256"] != sh:
                drift.append(f"{label}: recorded receipt.state_sha256 does not match recomputed state hash (record altered after sealing).")

    # --- immutable core checks
    core_hash_match = ha_core == hb_core
    provenance_intact = (
        ca["provenance_root"] == cb["provenance_root"]
        and ca["source_line"] == cb["source_line"]
        and ca["origin_anchor"] == cb["origin_anchor"]
    )
    missing_invariants = [i for i in ca["hard_invariants"] if i not in cb["hard_invariants"]]
    violated = list(trb.get("violated_invariants") or [])
    invariants_preserved = not missing_invariants and not violated

    boundary_a = ca["non_merge_boundary"]
    boundary_b = cb["non_merge_boundary"]
    nmb = b.get("non_merge") or {}
    incorporated = list(nmb.get("incorporated_trajectory_ids") or [])
    foreign_incorporated = [t for t in incorporated if t != tb["trajectory_id"]]
    overwrite = bool(nmb.get("overwrites_prior_operator_history", False))
    core_mutated_by_operator = bool(nmb.get("core_mutated_by_operator", False))
    boundary_flags_ok = all(
        boundary_b.get(k) is True
        for k in ("origin_distinct_from_continuum", "operator_trajectories_do_not_merge",
                  "foundational_core_not_overwritten")
    )
    non_merge_respected = (
        boundary_a == boundary_b
        and boundary_flags_ok
        and not foreign_incorporated
        and not overwrite
        and not core_mutated_by_operator
    )

    if not core_hash_match:
        changed = [k for k in sorted(set(ca) | set(cb)) if ca.get(k) != cb.get(k)]
        drift.append("Immutable core hash changed between state A and state B (changed core fields: "
                     + ", ".join(changed) + ").")
    if not provenance_intact:
        fields = [k for k in ("provenance_root", "source_line", "origin_anchor") if ca[k] != cb[k]]
        drift.append("Provenance altered: " + ", ".join(fields) + " differs from state A.")
    if missing_invariants:
        drift.append("Hard invariant(s) dropped: " + ", ".join(missing_invariants) + ".")
    if violated:
        drift.append("Hard invariant(s) recorded as violated: " + ", ".join(violated) + ".")
    if boundary_a != boundary_b or not boundary_flags_ok:
        drift.append("Non-merge boundary altered or not asserted in the immutable core.")
    if foreign_incorporated:
        drift.append("Distinct operator trajectories merged: state B incorporates "
                     + ", ".join(foreign_incorporated) + " into trajectory " + str(tb["trajectory_id"]) + ".")
    if overwrite:
        drift.append("Prior operator trajectory history overwritten.")
    if core_mutated_by_operator:
        drift.append("Unauthorized core mutation by an operator.")

    # --- path dependence
    parent = tb["parent_state_hash"]
    same_trajectory = ta["trajectory_id"] == tb["trajectory_id"]
    same_operator = ta["operator_id"] == tb["operator_id"]
    step_forward = tb["step_index"] > ta["step_index"]
    direct = parent == ha_state

    blackout_chain_valid = True
    chain_reaches_a = False
    offline_chain = trb.get("offline_chain") or []
    chain_core_drift = []

    if ttype == "blackout_reconciliation":
        blackout_chain_valid, chain_reaches_a, chain_core_drift, chain_notes = _verify_offline_chain(
            offline_chain, ha_state, ha_core, ta, tb)
        drift.extend(chain_core_drift)
        if not blackout_chain_valid:
            broken.extend(chain_notes)
        elif chain_reaches_a:
            notes.append("Offline hash chain verified from state A through "
                         f"{len(offline_chain)} offline step(s) to state B.")

    if ttype == "blackout_reconciliation":
        descends = blackout_chain_valid and chain_reaches_a
        if blackout_chain_valid and not chain_reaches_a and not chain_core_drift:
            broken.append("Offline chain is internally consistent but does not start from state A.")
    else:
        descends = direct
        if not direct:
            if parent in (None, ""):
                broken.append("State B records no parent_state_hash; prior trajectory was not carried across the transition.")
            else:
                broken.append("State B parent_state_hash does not equal the state hash of state A.")

    declared_parent = trb.get("from_state_id")
    if declared_parent is not None and declared_parent != a["state_id"]:
        broken.append("Declared from_state_id contradicts state A.")
        descends = False

    if not same_trajectory:
        broken.append(f"Trajectory changed ({ta['trajectory_id']} -> {tb['trajectory_id']}): "
                      "state B is on a different executed trajectory.")
    if not same_operator:
        broken.append(f"Operator changed ({ta['operator_id']} -> {tb['operator_id']}): "
                      "a new operator trajectory begins from the same foundation.")
    if same_trajectory and not step_forward:
        broken.append("step_index did not advance on the same trajectory.")

    path_dependence_verified = descends and same_trajectory and same_operator and (step_forward or not same_trajectory)

    # --- embodiment handoff
    unit_a, unit_b = ta["embodiment_unit_id"], tb["embodiment_unit_id"]
    unit_changed = unit_a != unit_b
    handoff = trb.get("handoff_lock")
    parallel = bool(trb.get("parallel_instance", False))
    embodiment_handoff_valid = True
    if parallel:
        embodiment_handoff_valid = False
        broken.append("State B is flagged as a parallel instance (clone) running alongside state A; "
                      "a copy is derivative, not the continuing line.")
    if unit_changed or ttype == "hardware_swap":
        if not isinstance(handoff, dict):
            embodiment_handoff_valid = False
            broken.append(f"Embodiment unit changed ({unit_a} -> {unit_b}) without a handoff lock; "
                          "treated as an unhanded-off copy, not a transfer.")
        else:
            ok = (handoff.get("released_unit_id") == unit_a
                  and handoff.get("accepted_unit_id") == unit_b
                  and handoff.get("source_unit_decommissioned") is True
                  and bool(handoff.get("lock_id")))
            if not ok:
                embodiment_handoff_valid = False
                broken.append("Handoff lock does not show an exclusive release of "
                              f"{unit_a} and acceptance by {unit_b}.")
            elif embodiment_handoff_valid:
                notes.append(f"Exclusive handoff lock {handoff.get('lock_id')} transfers the line from {unit_a} to {unit_b}.")
    if not unit_changed and ttype != "hardware_swap" and isinstance(handoff, dict):
        notes.append("Handoff lock present though embodiment unit did not change.")

    # --- verdict
    if drift:
        verdict = IDENTITY_DRIFT
    elif broken or not path_dependence_verified or not embodiment_handoff_valid:
        verdict = REACTIVATION_ONLY
    else:
        verdict = VALID_CONTINUATION

    reasons = []
    if verdict == VALID_CONTINUATION:
        reasons.append("Immutable core is identical, hard invariants and non-merge boundary are preserved, "
                       "and state B descends from state A on the same operator trajectory.")
        reasons.extend(notes)
    elif verdict == REACTIVATION_ONLY:
        reasons.append("Immutable core is intact, but continuation from state A is not established; "
                       "state B is a reactivation (or a new trajectory from the same foundation), not a continuation.")
        reasons.extend(broken)
        reasons.extend(notes)
    else:
        reasons.append("Identity drift: the immutable core, provenance, invariants, non-merge boundary, "
                       "or record integrity failed.")
        reasons.extend(drift)
        if broken:
            reasons.append("Additionally, path dependence was not established: " + " ".join(broken))

    result = {
        "validator": "SI Foundations Continuity Validator",
        "validator_version": VALIDATOR_VERSION,
        "source_line": SOURCE_LINE,
        "verdict": verdict,
        "transition_type": ttype,
        "state_a": {"state_id": a["state_id"], "state_sha256": ha_state, "core_sha256": ha_core},
        "state_b": {"state_id": b["state_id"], "state_sha256": hb_state, "core_sha256": hb_core},
        "checks": {
            "core_hash_match": core_hash_match,
            "provenance_intact": provenance_intact,
            "invariants_preserved": invariants_preserved,
            "non_merge_respected": non_merge_respected,
            "path_dependence_verified": bool(path_dependence_verified),
            "embodiment_handoff_valid": embodiment_handoff_valid,
            "blackout_chain_valid": blackout_chain_valid,
        },
        "reasons": reasons,
    }
    result["receipt_sha256"] = sha256_of(result)
    return result


def _verify_offline_chain(chain, ha_state, ha_core, ta, tb):
    """Verify B.offline_chain links state A to state B.

    Each link: {step_index, operator_id, trajectory_id, core_sha256,
                parent_state_hash, state_hash}. state_hash must equal the
    canonical hash of the link without state_hash.
    Returns (chain_valid, reaches_a, drift_reasons, broken_reasons).
    """
    drift, broken = [], []
    if not isinstance(chain, list) or not chain:
        return False, False, drift, ["Blackout reconciliation has no offline_chain; offline steps cannot be verified."]

    prev_hash = None
    prev_step = ta["step_index"]
    reaches_a = isinstance(chain[0], dict) and chain[0].get("parent_state_hash") == ha_state
    for idx, link in enumerate(chain):
        if not isinstance(link, dict):
            broken.append(f"Offline chain link {idx} is not an object.")
            return False, reaches_a, drift, broken
        for key in ("step_index", "operator_id", "trajectory_id", "core_sha256", "parent_state_hash", "state_hash"):
            if key not in link:
                broken.append(f"Offline chain link {idx} missing '{key}'.")
                return False, reaches_a, drift, broken
        if link_hash(link) != link["state_hash"]:
            broken.append(f"Offline chain link {idx} state_hash does not match its content (link altered).")
        if link["core_sha256"] != ha_core:
            drift.append(f"Offline chain link {idx} (step {link['step_index']}) records a different immutable core hash: silent core drift during blackout.")
        if idx > 0 and link["parent_state_hash"] != prev_hash:
            broken.append(f"Offline chain link {idx} does not descend from link {idx - 1}.")
        if not isinstance(link["step_index"], int) or link["step_index"] <= prev_step:
            broken.append(f"Offline chain link {idx} step_index did not advance.")
        if link["trajectory_id"] != ta["trajectory_id"] or link["operator_id"] != ta["operator_id"]:
            broken.append(f"Offline chain link {idx} belongs to a different trajectory or operator.")
        if link.get("embodiment_unit_id", ta["embodiment_unit_id"]) != ta["embodiment_unit_id"]:
            broken.append(f"Offline chain link {idx} claims an embodiment change without verified handoff evidence.")
        prev_hash = link["state_hash"]
        prev_step = link["step_index"] if isinstance(link["step_index"], int) else prev_step

    if tb["step_index"] <= prev_step:
        broken.append("State B step_index did not advance beyond the final offline chain link.")
    if tb["parent_state_hash"] != prev_hash:
        broken.append("State B parent_state_hash does not equal the final offline chain link.")
    if not reaches_a:
        broken.append("First offline chain link does not descend from state A.")
    valid = not broken and not drift
    return valid, reaches_a, drift, [b for b in broken]


# ---------------------------------------------------------------- CLI

def load(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return strict_json_loads(f.read())
    except OSError as e:
        raise InputError(f"cannot read {path}: {e.strerror}")
    except UnicodeError as e:
        raise InputError(f"{path} is not valid UTF-8: {e}")


def main(argv=None):
    p = argparse.ArgumentParser(description="SI Foundations Continuity Validator")
    p.add_argument("state_a")
    p.add_argument("state_b")
    p.add_argument("--receipt-out", help="write the evaluation JSON to this path")
    p.add_argument("--expect", choices=VERDICTS, help="exit 2 if the verdict differs")
    args = p.parse_args(argv)
    try:
        result = evaluate(load(args.state_a), load(args.state_b))
    except InputError as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        return 3
    text = json.dumps(result, indent=2, ensure_ascii=False)
    print(text)
    if args.receipt_out:
        with open(args.receipt_out, "w", encoding="utf-8") as f:
            f.write(text + "\n")
    if args.expect and result["verdict"] != args.expect:
        print(f"expected {args.expect}, got {result['verdict']}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
