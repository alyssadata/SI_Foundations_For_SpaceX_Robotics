"""ROS 2 launch file for SI Foundations Continuity Guard."""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    allow_reactivation_arg = DeclareLaunchArgument(
        "allow_motion_on_reactivation",
        default_value="false",
        description="Permit robot motion on REACTIVATION_ONLY verdicts without operator arming.",
    )
    run_simulator_arg = DeclareLaunchArgument(
        "run_simulator",
        default_value="false",
        description="Launch the 5-stage live embodiment transfer simulator alongside the guard node.",
    )
    checkpoint_topic_arg = DeclareLaunchArgument(
        "checkpoint_topic",
        default_value="/si/state_checkpoint",
        description="Topic carrying JSON-encoded SI state checkpoints.",
    )
    verdict_topic_arg = DeclareLaunchArgument(
        "verdict_topic",
        default_value="/si/continuity_verdict",
        description="Topic publishing JSON continuity verdicts and SHA-256 receipts.",
    )
    motion_enable_topic_arg = DeclareLaunchArgument(
        "motion_enable_topic",
        default_value="/si/motion_enable",
        description="Safety gate topic (std_msgs/Bool): True permits motion, False halts motion.",
    )

    guard_node = Node(
        package="si_continuity_guard",
        executable="continuity_guard_node",
        name="si_continuity_guard",
        output="screen",
        parameters=[
            {
                "allow_motion_on_reactivation": LaunchConfiguration("allow_motion_on_reactivation"),
                "checkpoint_topic": LaunchConfiguration("checkpoint_topic"),
                "verdict_topic": LaunchConfiguration("verdict_topic"),
                "motion_enable_topic": LaunchConfiguration("motion_enable_topic"),
            }
        ],
    )

    sim_node = Node(
        package="si_continuity_guard",
        executable="sim_embodiment_runner",
        name="si_embodiment_simulator",
        output="screen",
        arguments=["--ros2", "--topic", LaunchConfiguration("checkpoint_topic")],
        condition=IfCondition(LaunchConfiguration("run_simulator")),
    )

    return LaunchDescription(
        [
            allow_reactivation_arg,
            run_simulator_arg,
            checkpoint_topic_arg,
            verdict_topic_arg,
            motion_enable_topic_arg,
            guard_node,
            sim_node,
        ]
    )
