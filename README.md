# Companion Rover • Phase 2

[RViz preview](docs/rviz.png) · [Dimensions and assumptions](docs/mechanics.md)

From this directory on Ubuntu 24.04 with Docker Engine running and accessible to your user:

```bash
./scripts/display.sh check
./scripts/display.sh
```

The first run needs internet for the Jazzy desktop image and apt dependencies.
The launcher builds the package afresh in an isolated disposable container.
Only the source and scripts are mounted read-only; GUI mode also shares the local X11 socket and a temporary authorization cookie. Use a trusted Docker image. Requires `xauth` and X11/XWayland for display. If the cookie is missing, use the local desktop terminal as the logged-in user. `check` uses a virtual screen. Docker caches images outside the project; no host ROS installation is required.

Drag the four wheel and two head sliders. Positive pan turns left, positive tilt looks up.
Center resets all six. Expand Rover in RViz to switch Visual Enabled / Collision Enabled; enable Frames to inspect TF. Ctrl+C stops the launch. The sliders publish kinematic `/joint_states` to `robot_state_publisher`, which combines these with `/robot_description` to publish `/tf` and `/tf_static`. They are not encoder data. No propulsion, belt animation, physics or sensor feeds yet.

Alternatively on a native Jazzy desktop with colcon, `ros-jazzy-xacro` and `ros-jazzy-joint-state-publisher-gui`, use a workspace path without spaces for colcon:

```bash
source /opt/ros/jazzy/setup.bash
cd simulation
colcon build --packages-select rover_description
source install/setup.bash
ros2 launch rover_description display.launch.py
```

The Docker route handles the existing directory name without renaming it. Do not copy `.cad`, build, log or install directories to a new host.
# Orion-Companion-Robot
