# SI Foundations Continuity Guard — ROS 2 Humble container
# Build from repository root:
#   docker build -f ros2_ws/Dockerfile -t si-continuity-guard:humble .
# Run guard node:
#   docker run --rm -it si-continuity-guard:humble
# Run guard node + live 5-stage simulator together:
#   docker run --rm -it si-continuity-guard:humble \
#     ros2 launch si_continuity_guard continuity_guard.launch.py run_simulator:=true

FROM ros:humble-ros-base

ENV DEBIAN_FRONTEND=noninteractive
ENV SI_FOUNDATIONS_REPO_ROOT=/ws/repo

WORKDIR /ws/repo
COPY . /ws/repo

WORKDIR /ws/repo/ros2_ws
RUN /bin/bash -c "source /opt/ros/humble/setup.bash && colcon build --packages-select si_continuity_guard"

RUN printf '#!/bin/bash\nset -e\nsource /opt/ros/humble/setup.bash\nsource /ws/repo/ros2_ws/install/setup.bash\nexec "$@"\n' > /ros_entrypoint_si.sh \
    && chmod +x /ros_entrypoint_si.sh

ENTRYPOINT ["/ros_entrypoint_si.sh"]
CMD ["ros2", "launch", "si_continuity_guard", "continuity_guard.launch.py"]
