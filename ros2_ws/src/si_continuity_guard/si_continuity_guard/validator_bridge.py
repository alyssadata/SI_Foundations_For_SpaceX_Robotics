"""Bridge between SI Foundations Continuity Validator and live ROS 2 runtime.

Wraps validator/continuity_validator.py in a stateful ContinuityGuardEngine
that tracks the last accepted SI state record, evaluates live incoming state
checkpoints, maintains an ordered SHA-256 receipt audit log, and drives the
robot's live motion_enable safety gate.
"""

from __future__ import annotations

import copy
import importlib.util
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

ANCHORED = "ANCHORED"
VALID_CONTINUATION = "VALID_CONTINUATION"
REACTIVATION_ONLY = "REACTIVATION_ONLY"
IDENTITY_DRIFT = "IDENTITY_DRIFT"
DUPLICATE_CHECKPOINT = "DUPLICATE_CHECKPOINT"

_CACHED_VALIDATOR = None


def _discover_validator_path() -> Optional[Path]:
    env_file = os.environ.get("SI_FOUNDATIONS_VALIDATOR_PATH")
    if env_file:
        p = Path(env_file).expanduser().resolve()
        if p.is_file():
            return p

    env_root = os.environ.get("SI_FOUNDATIONS_REPO_ROOT")
    if env_root:
        p = Path(env_root).expanduser().resolve() / "validator" / "continuity_validator.py"
        if p.is_file():
            return p

    here = Path(__file__).resolve()
    for parent in here.parents:
        candidate = parent / "validator" / "continuity_validator.py"
        if candidate.is_file():
            return candidate

    cwd_candidate = Path.cwd() / "validator" / "continuity_validator.py"
    if cwd_candidate.is_file():
        return cwd_candidate

    return None


def load_validator_module():
    """Load validator/continuity_validator.py from the repo or sys.path."""
    global _CACHED_VALIDATOR
    if _CACHED_VALIDATOR is not None:
        return _CACHED_VALIDATOR

    path = _discover_validator_path()
    if path is not None:
        spec = importlib.util.spec_from_file_location("si_foundations_continuity_validator", str(path))
        if spec is None or spec.loader is None:
            raise ImportError(f"Unable to load continuity_validator from {path}")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _CACHED_VALIDATOR = mod
        return mod

    try:
        import continuity_validator as mod  # type: ignore
        _CACHED_VALIDATOR = mod
        return mod
    except ImportError as exc:
        raise ImportError(
            "Could not locate validator/continuity_validator.py. "
            "Set SI_FOUNDATIONS_REPO_ROOT or run inside the SI_Foundations_For_SpaceX_Robotics repository."
        ) from exc


class ContinuityGuardEngine:
    """Stateful live continuity guard for robotic SI embodiment.

    Safety gate policy:
      - Initial valid boot checkpoint -> ANCHORED, motion_enable=True
      - VALID_CONTINUATION            -> motion_enable=True, advances accepted state
      - REACTIVATION_ONLY             -> motion_enable=allow_motion_on_reactivation (False by default)
      - IDENTITY_DRIFT                -> motion_enable=False, drift_latched=True (hard halt)
      - DUPLICATE_CHECKPOINT          -> no change to current gate or accepted state

    This is a trusted-record prototype. Neither anchoring nor recovery
    authenticates the producer; the latch is not persisted across a restart.
    """

    def __init__(self, allow_motion_on_reactivation: bool = False):
        self.cv = load_validator_module()
        self.allow_motion_on_reactivation: bool = bool(allow_motion_on_reactivation)
        self.last_accepted_state: Optional[Dict[str, Any]] = None
        self.motion_enable: bool = False
        self.drift_latched: bool = False
        self.audit_log: List[Dict[str, Any]] = []

    def _next_seq(self) -> int:
        return len(self.audit_log) + 1

    def reject_checkpoint(self, reason: str) -> Dict[str, Any]:
        """Fail closed and latch any malformed-input rejection at the guard boundary."""
        self.motion_enable = False
        self.drift_latched = True
        decision = {
            "seq": self._next_seq(), "verdict": IDENTITY_DRIFT,
            "motion_enable": False, "drift_latched": True,
            "error": reason, "reasons": ["Fail-closed checkpoint rejection: " + reason],
            "source_line": self.cv.SOURCE_LINE,
        }
        decision["allow_motion_on_reactivation"] = self.allow_motion_on_reactivation
        decision["receipt_sha256"] = self.cv.sha256_of(decision)
        self.audit_log.append(decision)
        return decision

    def _check_anchor_integrity(self, record: Dict[str, Any]) -> List[str]:
        issues: List[str] = []
        ha_core = self.cv.core_hash(record)
        ha_state = self.cv.state_hash(record)
        rc = record.get("receipt")
        if isinstance(rc, dict):
            if "core_sha256" in rc and rc["core_sha256"] != ha_core:
                issues.append("Initial anchor receipt.core_sha256 does not match recomputed immutable core hash.")
            if "state_sha256" in rc and rc["state_sha256"] != ha_state:
                issues.append("Initial anchor receipt.state_sha256 does not match recomputed state hash.")

        boundary = record["immutable_core"].get("non_merge_boundary") or {}
        for k in (
            "origin_distinct_from_continuum",
            "operator_trajectories_do_not_merge",
            "foundational_core_not_overwritten",
        ):
            if boundary.get(k) is not True:
                issues.append(f"Initial anchor non_merge_boundary.{k} must be True.")

        nmb = record.get("non_merge") or {}
        if nmb.get("overwrites_prior_operator_history", False):
            issues.append("Initial anchor flags overwrites_prior_operator_history=True.")
        if nmb.get("core_mutated_by_operator", False):
            issues.append("Initial anchor flags core_mutated_by_operator=True.")
        if record["transition"].get("violated_invariants"):
            issues.append("Initial anchor declares violated invariants.")
        if record["transition"].get("parallel_instance"):
            issues.append("Initial anchor declares a parallel instance.")
        if any(t != record["mutable_trajectory"]["trajectory_id"]
               for t in nmb.get("incorporated_trajectory_ids", [])):
            issues.append("Initial anchor declares incorporation of a foreign trajectory.")
        return issues

    def evaluate_checkpoint(self, state_record: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate an incoming live state checkpoint and update the motion safety gate."""
        try:
            self.cv.check_structure(state_record, "checkpoint")
        except self.cv.InputError as exc:
            return self.reject_checkpoint(str(exc))
        seq = self._next_seq()
        unit_id = state_record["mutable_trajectory"]["embodiment_unit_id"]
        state_id = state_record["state_id"]
        ttype = state_record["transition"]["transition_type"]

        # 1. If drift is already latched, refuse motion until explicit operator recovery.
        if self.drift_latched:
            self.motion_enable = False
            payload = {
                "seq": seq,
                "verdict": IDENTITY_DRIFT,
                "motion_enable": False,
                "drift_latched": True,
                "latched_halt": True,
                "state_id": state_id,
                "embodiment_unit_id": unit_id,
                "transition_type": ttype,
                "reasons": [
                    "Drift latch is active from a prior IDENTITY_DRIFT event; "
                    "motion remains halted until explicit operator recovery."
                ],
                "source_line": self.cv.SOURCE_LINE,
            }
            payload["allow_motion_on_reactivation"] = self.allow_motion_on_reactivation
            payload["receipt_sha256"] = self.cv.sha256_of(payload)
            self.audit_log.append(payload)
            return payload

        # 2. First valid state anchors the Immutable Core and operator trajectory.
        if self.last_accepted_state is None:
            anchor_issues = self._check_anchor_integrity(state_record)
            ha_core = self.cv.core_hash(state_record)
            ha_state = self.cv.state_hash(state_record)
            if anchor_issues:
                self.motion_enable = False
                self.drift_latched = True
                payload = {
                    "seq": seq,
                    "verdict": IDENTITY_DRIFT,
                    "is_initial_anchor": True,
                    "motion_enable": False,
                    "drift_latched": True,
                    "state_id": state_id,
                    "embodiment_unit_id": unit_id,
                    "transition_type": ttype,
                    "core_sha256": ha_core,
                    "state_sha256": ha_state,
                    "reasons": anchor_issues,
                    "source_line": self.cv.SOURCE_LINE,
                }
                payload["allow_motion_on_reactivation"] = self.allow_motion_on_reactivation
                payload["receipt_sha256"] = self.cv.sha256_of(payload)
                self.audit_log.append(payload)
                return payload

            self.last_accepted_state = copy.deepcopy(state_record)
            self.motion_enable = True
            payload = {
                "seq": seq,
                "verdict": ANCHORED,
                "is_initial_anchor": True,
                "motion_enable": True,
                "drift_latched": False,
                "state_id": state_id,
                "embodiment_unit_id": unit_id,
                "transition_type": ttype,
                "core_sha256": ha_core,
                "state_sha256": ha_state,
                "reasons": [
                    f"Initial Immutable Core anchored on {unit_id} "
                    f"(trajectory {state_record['mutable_trajectory']['trajectory_id']})."
                ],
                "source_line": self.cv.SOURCE_LINE,
            }
            payload["allow_motion_on_reactivation"] = self.allow_motion_on_reactivation
            payload["receipt_sha256"] = self.cv.sha256_of(payload)
            self.audit_log.append(payload)
            return payload

        # An exact retry is not a new trajectory event. Never re-enable a stopped gate.
        if self.cv.canonical_json(state_record) == self.cv.canonical_json(self.last_accepted_state):
            decision = {
                "seq": seq, "verdict": DUPLICATE_CHECKPOINT,
                "motion_enable": self.motion_enable, "drift_latched": self.drift_latched,
                "state_id": state_id, "embodiment_unit_id": unit_id, "transition_type": ttype,
                "state_sha256": self.cv.state_hash(state_record),
                "allow_motion_on_reactivation": self.allow_motion_on_reactivation,
                "reasons": ["Exact repeat of last accepted checkpoint; no trajectory advancement."],
                "source_line": self.cv.SOURCE_LINE,
            }
            decision["receipt_sha256"] = self.cv.sha256_of(decision)
            self.audit_log.append(decision)
            return decision

        # 3. Evaluate transition from last_accepted_state -> incoming checkpoint.
        evaluation = self.cv.evaluate(self.last_accepted_state, state_record)
        verdict = evaluation["verdict"]

        if verdict == VALID_CONTINUATION:
            self.last_accepted_state = copy.deepcopy(state_record)
            self.motion_enable = True
        elif verdict == REACTIVATION_ONLY:
            self.motion_enable = bool(self.allow_motion_on_reactivation)
            if self.allow_motion_on_reactivation:
                self.last_accepted_state = copy.deepcopy(state_record)
        else:
            # IDENTITY_DRIFT -> immediate hard motion halt and latch
            self.motion_enable = False
            self.drift_latched = True

        decision = {
            "seq": seq,
            "verdict": verdict,
            "motion_enable": self.motion_enable,
            "drift_latched": self.drift_latched,
            "state_id": state_id,
            "embodiment_unit_id": unit_id,
            "transition_type": ttype,
            "evaluation_receipt_sha256": evaluation["receipt_sha256"],
            "checks": evaluation["checks"],
            "reasons": evaluation["reasons"],
            "evaluation": evaluation,
            "source_line": self.cv.SOURCE_LINE,
        }
        decision["allow_motion_on_reactivation"] = self.allow_motion_on_reactivation
        decision["receipt_sha256"] = self.cv.sha256_of(decision)
        self.audit_log.append(decision)
        return decision

    def reset_after_recovery(self, verified_anchor_state: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Explicit operator recovery clearing drift_latched and optionally re-anchoring."""
        if verified_anchor_state is not None:
            try:
                self.cv.check_structure(verified_anchor_state, "recovery checkpoint")
                issues = self._check_anchor_integrity(verified_anchor_state)
                if issues:
                    return self.reject_checkpoint("; ".join(issues))
            except self.cv.InputError as exc:
                return self.reject_checkpoint(str(exc))
        self.drift_latched = False
        self.last_accepted_state = None
        self.motion_enable = False
        if verified_anchor_state is not None:
            return self.evaluate_checkpoint(verified_anchor_state)

        seq = self._next_seq()
        payload = {
            "seq": seq,
            "verdict": "RECOVERED_STANDBY",
            "motion_enable": False,
            "drift_latched": False,
            "reasons": ["Drift latch cleared by explicit operator recovery; awaiting verified anchor checkpoint."],
            "source_line": self.cv.SOURCE_LINE,
        }
        payload["allow_motion_on_reactivation"] = self.allow_motion_on_reactivation
        payload["receipt_sha256"] = self.cv.sha256_of(payload)
        self.audit_log.append(payload)
        return payload
