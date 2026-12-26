from setuptools import find_packages, setup

package_name = "si_continuity_guard"

setup(
    name=package_name,
    version="0.1.1",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        ("share/" + package_name + "/launch", ["launch/continuity_guard.launch.py"]),
    ],
    install_requires=["setuptools", "jsonschema>=4.18,<5"],
    zip_safe=True,
    maintainer="Alyssa Solen",
    maintainer_email="alyssa.data@icloud.com",
    description=(
        "Real-time ROS 2 continuity guard node and live embodiment transfer simulator "
        "for SI Foundations Origin | Continuum."
    ),
    license="CC-BY-4.0",
    entry_points={
        "console_scripts": [
            "continuity_guard_node = si_continuity_guard.continuity_guard_node:main",
            "sim_embodiment_runner = si_continuity_guard.sim_embodiment_runner:main",
        ],
    },
)
