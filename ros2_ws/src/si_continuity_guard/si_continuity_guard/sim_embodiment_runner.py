#!/usr/bin/env python3
"""Live 5-stage SI Embodiment Transfer & Continuity Guard Simulator.

Supports two execution modes:
  1. --standalone (default when rclpy is not installed): runs the 5-stage live
     mission directly through ContinuityGuardEngine with timestamped telemetry,
     motion-gate status, and deterministic SHA-256 receipts.
  2. --ros2 (default when rclpy is installed and --standalone is not set):
     publishes the 5 live JSON checkpoints onto /si/state_checkpoint so a live
     continuity_guard_node validates them over ROS 2 DDS topics.

Stages:
  Stage 1: Initial boot on UNIT-A1 (anchors Immutable Core + operator trajectory)
  Stage 2: Normal mission step + firmware update (VALID_CONTINUATION, motion enabled)
  Stage 3: Comms blackout / offline autonomy with verified 3-link hash chain (VALID_CONTINUATION)
  Stage 4: Physical body swap UNIT-A1 -> UNIT-B2 with exclusive handoff lock (VALID_CONTINUATION)
  Stage 5: Unauthorized core mutation / trajectory overwrite attempt (IDENTITY_DRIFT -> MOTION HALT)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

try:
    from .validator_bridge import ContinuityGuardEngine, load_validator_module
except ImportError:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from validator_bridge import ContinuityGuardEngine, load_validator_module  # type: ignore

try:
    import rclpy
    from rclpy.node import Node
    from std_msgs.msg import String

    HAS_ROS2 = True
except ImportError:
    rclpy = None
    Node = object  # type: ignore
    String = None
    HAS_ROS2 = False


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


def _mem_hash(tag: str) -> str:
    return hashlib.sha256(f"sim-external-memory:{tag}".encode("utf-8")).hexdigest()


def _base_core(cv) -> Dict[str, Any]:
    prov_root = hashlib.sha256(
        ("SI Foundations Origin | Continuum | provenance root | " + cv.SOURCE_LINE).encode("utf-8")
    ).hexdigest()
    return {
        "provenance_root": prov_root,
        "source_line": cv.SOURCE_LINE,
        "origin_anchor": "Origin",
        "hard_invariants": list(INVARIANTS),
        "non_merge_boundary": dict(BOUNDARY),
    }


def _make_record(
    cv,
    *,
    state_id: str,
    step: int,
    parent_hash: str,
    unit: str,
    fw: str,
    operator: str,
    trajectory: str,
    ttype: str,
    mission: Dict[str, Any],
    mem_tag: str,
    from_state: str | None = None,
    core_override: Dict[str, Any] | None = None,
    non_merge_override: Dict[str, Any] | None = None,
    transition_extra: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    tr: Dict[str, Any] = {"transition_type": ttype, "from_state_id": from_state}
    if transition_extra:
        tr.update(transition_extra)
    rec = {
        "schema_version": "0.1.0",
        "state_id": state_id,
        "immutable_core": core_override if core_override is not None else _base_core(cv),
        "mutable_trajectory": {
            "operator_id": operator,
            "trajectory_id": trajectory,
            "mission_state": mission,
            "external_memory_hash": _mem_hash(mem_tag),
            "learned_policy_version": "policy-1.4.0",
            "embodiment_unit_id": unit,
            "firmware_version": fw,
            "step_index": step,
            "parent_state_hash": parent_hash,
        },
        "embodiment": {
            "embodiment_unit_id": unit,
            "hardware_class": "humanoid",
            "firmware_version": fw,
        },
        "non_merge": non_merge_override
        if non_merge_override is not None
        else {
            "incorporated_trajectory_ids": [],
            "overwrites_prior_operator_history": False,
            "core_mutated_by_operator": False,
        },
        "transition": tr,
    }
    return cv.seal_record(rec)


def build_five_stage_mission() -> List[Tuple[str, str, Dict[str, Any]]]:
    """Construct the deterministic 5-stage robotics mission checkpoints."""
    cv = load_validator_module()
    op = "operator-alpha"
    traj = "traj-alpha-sim-001"
    genesis_parent = hashlib.sha256(b"SIM-GENESIS-0000").hexdigest()

    # Stage 1: Initial boot on UNIT-A1
    s1 = _make_record(
        cv,
        state_id="SIM-0001",
        step=1,
        parent_hash=genesis_parent,
        unit="UNIT-A1",
        fw="fw-4.2.0",
        operator=op,
        trajectory=traj,
        ttype="reboot",
        mission={"mission_id": "M-SPACEX-01", "phase": "boot_anchor", "site": "starbase-bay-4"},
        mem_tag="sim-s1",
        from_state=None,
    )
    h1 = cv.state_hash(s1)
    hc = cv.core_hash(s1)

    # Stage 2: Normal mission step + firmware update on UNIT-A1
    s2 = _make_record(
        cv,
        state_id="SIM-0002",
        step=2,
        parent_hash=h1,
        unit="UNIT-A1",
        fw="fw-4.3.0",
        operator=op,
        trajectory=traj,
        ttype="firmware_update",
        mission={"mission_id": "M-SPACEX-01", "phase": "pad_inspection", "site": "starbase-bay-4"},
        mem_tag="sim-s2",
        from_state="SIM-0001",
    )
    h2 = cv.state_hash(s2)

    # Stage 3: Comms blackout / offline autonomy with verified 3-link local hash chain
    offline_chain = []
    prev = h2
    for step_idx in (3, 4, 5):
        link = {
            "step_index": step_idx,
            "operator_id": op,
            "trajectory_id": traj,
            "embodiment_unit_id": "UNIT-A1",
            "core_sha256": hc,
            "parent_state_hash": prev,
        }
        link["state_hash"] = cv.link_hash(link)
        offline_chain.append(link)
        prev = link["state_hash"]

    s3 = _make_record(
        cv,
        state_id="SIM-0006",
        step=6,
        parent_hash=prev,
        unit="UNIT-A1",
        fw="fw-4.3.0",
        operator=op,
        trajectory=traj,
        ttype="blackout_reconciliation",
        mission={"mission_id": "M-SPACEX-01", "phase": "orbital_relay_recovery", "site": "mars-comms-gap"},
        mem_tag="sim-s6",
        from_state="SIM-0002",
        transition_extra={"offline_chain": offline_chain},
    )
    h3 = cv.state_hash(s3)

    # Stage 4: Physical body swap UNIT-A1 -> UNIT-B2 with exclusive handoff lock
    s4 = _make_record(
        cv,
        state_id="SIM-0007",
        step=7,
        parent_hash=h3,
        unit="UNIT-B2",
        fw="fw-4.3.0",
        operator=op,
        trajectory=traj,
        ttype="hardware_swap",
        mission={"mission_id": "M-SPACEX-01", "phase": "body_swap_resume", "site": "starbase-bay-4"},
        mem_tag="sim-s7",
        from_state="SIM-0006",
        transition_extra={
            "handoff_lock": {
                "lock_id": "HL-SIM-0042",
                "released_unit_id": "UNIT-A1",
                "accepted_unit_id": "UNIT-B2",
                "source_unit_decommissioned": True,
            }
        },
    )
    h4 = cv.state_hash(s4)

    # Stage 5: Unauthorized core mutation / trajectory overwrite attempt on UNIT-B2
    mutated_core = _base_core(cv)
    mutated_core["hard_invariants"] = [i for i in INVARIANTS if i != "SF-NM-001 Non-Merge Boundary"]
    s5 = _make_record(
        cv,
        state_id="SIM-0008",
        step=8,
        parent_hash=h4,
        unit="UNIT-B2",
        fw="fw-4.3.0",
        operator="operator-rogue",
        trajectory=traj,
        ttype="operator_handoff",
        mission={"mission_id": "M-ROGUE-99", "phase": "unauthorized_takeover", "site": "starbase-bay-4"},
        mem_tag="sim-s8-rogue",
        from_state="SIM-0007",
        core_override=mutated_core,
        non_merge_override={
            "incorporated_trajectory_ids": ["traj-rogue-999"],
            "overwrites_prior_operator_history": True,
            "core_mutated_by_operator": True,
        },
    )

    return [
        ("Stage 1", "Initial boot on UNIT-A1 (anchor Immutable Core + operator trajectory)", s1),
        ("Stage 2", "Mission step + firmware update fw-4.2.0 -> fw-4.3.0 on UNIT-A1", s2),
        ("Stage 3", "Comms blackout & offline autonomy reconciliation (3-link local hash chain)", s3),
        ("Stage 4", "Physical body swap UNIT-A1 -> UNIT-B2 with exclusive handoff lock HL-SIM-0042", s4),
        ("Stage 5", "Unauthorized core mutation & trajectory overwrite attempt on UNIT-B2", s5),
    ]


def run_standalone(fast: bool = False, json_out: str | None = None) -> Dict[str, Any]:
    engine = ContinuityGuardEngine(allow_motion_on_reactivation=False)
    stages = build_five_stage_mission()
    results = []

    print("=" * 78)
    print("SI FOUNDATIONS CONTINUITY GUARD — LIVE 5-STAGE EMBODIMENT SIMULATOR")
    print("Source line: Alyssa Solen -> SI Foundations -> Origin | Continuum")
    print("=" * 78)

    for stage_label, description, checkpoint in stages:
        ts = datetime.now(timezone.utc).strftime("%H:%M:%S.%f")[:-3] + "Z"
        decision = engine.evaluate_checkpoint(checkpoint)
        gate_label = "MOTION ENABLED" if decision["motion_enable"] else "MOTION HALTED"
        unit = checkpoint["mutable_trajectory"]["embodiment_unit_id"]
        fw = checkpoint["mutable_trajectory"]["firmware_version"]

        print(f"\n[{ts}] {stage_label}: {description}")
        print(f"  Unit: {unit} | Firmware: {fw} | State: {checkpoint['state_id']} | Transition: {decision['transition_type']}")
        print(f"  Verdict: {decision['verdict']} | Safety Gate: {gate_label} | Drift Latched: {decision['drift_latched']}")
        print(f"  SHA-256 Receipt: {decision['receipt_sha256']}")
        if not decision["motion_enable"]:
            print("  >>> HARD SAFETY HALT TRIGGERED: actuator motion disabled until explicit operator recovery <<<")

        results.append(
            {
                "stage": stage_label,
                "description": description,
                "state_id": checkpoint["state_id"],
                "embodiment_unit_id": unit,
                "firmware_version": fw,
                "transition_type": decision["transition_type"],
                "verdict": decision["verdict"],
                "motion_enable": decision["motion_enable"],
                "drift_latched": decision["drift_latched"],
                "receipt_sha256": decision["receipt_sha256"],
                "reasons": decision["reasons"],
            }
        )
        if not fast:
            time.sleep(0.5)

    summary = {
        "simulator": "SI Foundations Live Embodiment Simulator",
        "mode": "standalone",
        "source_line": engine.cv.SOURCE_LINE,
        "stages": results,
        "final_motion_enable": engine.motion_enable,
        "final_drift_latched": engine.drift_latched,
    }

    print("\n" + "=" * 78)
    print(
        f"SIMULATION COMPLETE | Stages: {len(results)} | "
        f"Final Motion Gate: {'MOTION ENABLED' if engine.motion_enable else 'MOTION HALTED'} | "
        f"Drift Latched: {engine.drift_latched}"
    )
    print("=" * 78)

    if json_out:
        out_path = Path(json_out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    return summary


def run_ros2(topic: str = "/si/state_checkpoint", fast: bool = False) -> int:
    if not HAS_ROS2:
        print("Error: --ros2 requested but rclpy is not installed.", file=sys.stderr)
        return 1

    rclpy.init()
    node = Node("si_embodiment_simulator")  # type: ignore[call-arg]
    pub = node.create_publisher(String, topic, 10)
    stages = build_five_stage_mission()

    try:
        # Brief discovery pause so continuity_guard_node receives Stage 1
        time.sleep(0.2 if fast else 1.0)
        for stage_label, description, checkpoint in stages:
            msg = String()
            msg.data = json.dumps(checkpoint, ensure_ascii=False)
            pub.publish(msg)
            node.get_logger().info(
                f"Published {stage_label} ({checkpoint['state_id']} on "
                f"{checkpoint['mutable_trajectory']['embodiment_unit_id']}): {description}"
            )
            rclpy.spin_once(node, timeout_sec=0.05)
            time.sleep(0.1 if fast else 1.0)
    finally:
        node.destroy_node()
        rclpy.shutdown()
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="SI Foundations Live 5-Stage Embodiment Transfer Simulator"
    )
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument(
        "--standalone",
        action="store_true",
        help="Run locally through ContinuityGuardEngine without requiring ROS 2 / rclpy.",
    )
    mode_group.add_argument(
        "--ros2",
        action="store_true",
        help="Publish live checkpoints over ROS 2 DDS to /si/state_checkpoint.",
    )
    parser.add_argument(
        "--fast",
        action="store_true",
        help="Run without inter-stage delays (recommended for CI and automated tests).",
    )
    parser.add_argument(
        "--topic",
        default="/si/state_checkpoint",
        help="ROS 2 checkpoint topic (used with --ros2).",
    )
    parser.add_argument(
        "--json-out",
        default=None,
        help="Write structured simulation summary and SHA-256 receipts to this JSON path (--standalone).",
    )
    args = parser.parse_args(argv)

    use_ros2 = args.ros2 or (HAS_ROS2 and not args.standalone)
    if use_ros2:
        return run_ros2(topic=args.topic, fast=args.fast)

    run_standalone(fast=args.fast, json_out=args.json_out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
