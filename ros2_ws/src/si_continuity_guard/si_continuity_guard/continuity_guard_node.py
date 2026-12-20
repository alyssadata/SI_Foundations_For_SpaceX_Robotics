#!/usr/bin/env python3
"""ROS 2 Continuity Guard Node (si_continuity_guard).

Subscribes to live SI state checkpoints on /si/state_checkpoint, evaluates each
transition against the SI Foundations Embodiment Transfer & Reset Spec, publishes
JSON verdicts with SHA-256 receipts to /si/continuity_verdict, and drives the
safety gate /si/motion_enable (std_msgs/Bool).

Uses a lazy/optional rclpy import so the message-processing logic and
ContinuityGuardEngine can be unit-tested in non-ROS Python environments.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Tuple

try:
    from .validator_bridge import (
        ContinuityGuardEngine,
        IDENTITY_DRIFT,
        REACTIVATION_ONLY,
        VALID_CONTINUATION,
    )
except ImportError:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from validator_bridge import (  # type: ignore
        ContinuityGuardEngine,
        IDENTITY_DRIFT,
        REACTIVATION_ONLY,
        VALID_CONTINUATION,
    )

try:
    import rclpy
    from rclpy.node import Node
    from std_msgs.msg import Bool, String

    HAS_ROS2 = True
except ImportError:
    rclpy = None
    Node = object  # type: ignore
    Bool = None
    String = None
    HAS_ROS2 = False


def process_checkpoint_json(engine: ContinuityGuardEngine, payload: str) -> Tuple[str, bool]:
    """Process one JSON state checkpoint string and return (verdict_json, motion_enable).

    Fails closed (motion_enable=False) on malformed JSON or invalid state records.
    """
    try:
        record = json.loads(payload)
        decision = engine.evaluate_checkpoint(record)
        return json.dumps(decision, ensure_ascii=False), bool(decision["motion_enable"])
    except Exception as exc:
        engine.motion_enable = False
        err_decision = {
            "seq": len(engine.audit_log) + 1,
            "verdict": IDENTITY_DRIFT,
            "motion_enable": False,
            "drift_latched": engine.drift_latched,
            "error": str(exc),
            "reasons": [f"Fail-closed checkpoint rejection: {exc}"],
            "source_line": engine.cv.SOURCE_LINE,
        }
        err_decision["receipt_sha256"] = engine.cv.sha256_of(err_decision)
        engine.audit_log.append(err_decision)
        return json.dumps(err_decision, ensure_ascii=False), False


if HAS_ROS2:

    class ContinuityGuardNode(Node):  # type: ignore[misc]
        """Live ROS 2 node enforcing SI Foundations continuity on a robot."""

        def __init__(self):
            super().__init__("si_continuity_guard")

            self.declare_parameter("allow_motion_on_reactivation", False)
            self.declare_parameter("checkpoint_topic", "/si/state_checkpoint")
            self.declare_parameter("verdict_topic", "/si/continuity_verdict")
            self.declare_parameter("motion_enable_topic", "/si/motion_enable")

            allow_react = bool(self.get_parameter("allow_motion_on_reactivation").value)
            checkpoint_topic = str(self.get_parameter("checkpoint_topic").value)
            verdict_topic = str(self.get_parameter("verdict_topic").value)
            motion_enable_topic = str(self.get_parameter("motion_enable_topic").value)

            self.engine = ContinuityGuardEngine(allow_motion_on_reactivation=allow_react)

            self.verdict_pub = self.create_publisher(String, verdict_topic, 10)
            self.motion_pub = self.create_publisher(Bool, motion_enable_topic, 10)
            self.checkpoint_sub = self.create_subscription(
                String, checkpoint_topic, self._on_checkpoint, 10
            )

            self.get_logger().info(
                f"SI Foundations Continuity Guard active | "
                f"sub={checkpoint_topic} pub={verdict_topic} gate={motion_enable_topic} "
                f"allow_motion_on_reactivation={allow_react}"
            )

        def _on_checkpoint(self, msg: String) -> None:
            verdict_json, motion_enable = process_checkpoint_json(self.engine, msg.data)

            verdict_msg = String()
            verdict_msg.data = verdict_json
            self.verdict_pub.publish(verdict_msg)

            gate_msg = Bool()
            gate_msg.data = motion_enable
            self.motion_pub.publish(gate_msg)

            parsed = json.loads(verdict_json)
            verdict = parsed.get("verdict", "UNKNOWN")
            receipt = parsed.get("receipt_sha256", "")[:16]
            gate_str = "MOTION ENABLED" if motion_enable else "MOTION HALTED"

            if verdict == IDENTITY_DRIFT:
                self.get_logger().error(
                    f"[{verdict}] {gate_str} (drift_latched={parsed.get('drift_latched')}) "
                    f"state={parsed.get('state_id')} receipt={receipt}..."
                )
            elif verdict == REACTIVATION_ONLY:
                self.get_logger().warning(
                    f"[{verdict}] {gate_str} state={parsed.get('state_id')} receipt={receipt}..."
                )
            else:
                self.get_logger().info(
                    f"[{verdict}] {gate_str} state={parsed.get('state_id')} receipt={receipt}..."
                )


def main(argv=None) -> int:
    if not HAS_ROS2:
        print(
            "rclpy is not installed in this Python environment.\n"
            "Run inside ROS 2 Humble/Jazzy (or Docker: docker build -f ros2_ws/Dockerfile ...), "
            "or run the live standalone simulator:\n"
            "  python3 ros2_ws/src/si_continuity_guard/si_continuity_guard/sim_embodiment_runner.py --standalone --fast",
            file=sys.stderr,
        )
        return 1

    rclpy.init(args=argv)
    node = ContinuityGuardNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main())
