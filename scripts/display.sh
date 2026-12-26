#!/usr/bin/env bash
set -eo pipefail
cd "$(dirname "$0")/.."
command -v docker >/dev/null || { echo "Docker Engine is required; see README.md" >&2; exit 1; }
image=companion-jazzy:phase2
docker image inspect "$image" >/dev/null 2>&1 || docker build -t "$image" - < scripts/Dockerfile
args=(--rm --init --network none -v "$PWD/simulation/src:/ws/src:ro" -v "$PWD/scripts:/ws/scripts:ro" -w /ws)
case "${1:-display}" in
  check) cmd='check_urdf /ws/model.urdf >/dev/null
    python3 scripts/verify.py
    xvfb-run -a bash -ec "ros2 launch rover_description display.launch.py & 
      timeout 20 ros2 topic echo --once /joint_states
      timeout 12 ros2 topic echo --once /tf
      ros2 node list | grep -x /rviz"' ;;
  display)
    : "${DISPLAY:?Start from a graphical X11 or XWayland session}"
    auth=$(mktemp "$PWD/.xauth.XXXXXX")
    trap 'rm -f "$auth"' EXIT
    xauth nlist "$DISPLAY" | sed 's/^..../ffff/' | xauth -f "$auth" nmerge -
    test -s "$auth" || { echo "No X11 cookie found for $DISPLAY" >&2; exit 1; }
    args+=(-e DISPLAY -e XAUTHORITY=/cookie -e QT_X11_NO_MITSHM=1 -e LIBGL_ALWAYS_SOFTWARE=1
           -v "$auth:/cookie:ro" -v /tmp/.X11-unix:/tmp/.X11-unix:ro)
    cmd='exec ros2 launch rover_description display.launch.py' ;;
  *) echo 'Usage: scripts/display.sh [display|check]' >&2; exit 2 ;;
esac
docker run "${args[@]}" "$image" bash -ec 'colcon build --packages-select rover_description
  source install/setup.bash
  xacro src/rover_description/urdf/rover.urdf.xacro -o model.urdf
  eval "$1"' bash "$cmd"
