# Mechanical model, revision 2

`simulation/src/rover_description/urdf/rover.urdf.xacro` assembles the body, two sides and payload. `parts.xacro` defines reusable solids and joints, `head.xacro` the servo stack and optical frames. Edit `config/mechanics.yaml` in SI units (angle limits in degrees), then relaunch. `published` is reference metadata, not a second fitted assembly. Changing placement, mass or contact proxies does not resize STL visuals. Refit the rigid components if changing axle distances significantly; the fixed 80 mm arm constrains half spacing to 40–120 mm. The validation script checks the default 30 mm radius.

## Source and level fixture

Open Cascade bounds of the unmodified STEP, mm, rounded:

|Dimension|Original assembly|Dagu reference supplied by owner|
|---|---:|---:|
|Length|296.219|245|
|Width|254|225|
|Height|101.416|74|
|Body length|170|170|
|Wheel diameter|60|60|
|Belt width|37|30|

The STEP is AP214, millimetres. ROS coordinates are (X,−Z,Y)/1000 with CAD +X chosen forward. The body is 170 × 100 × 42 mm. The belt bottoms are at CAD Y −44.796 and −51.199 mm. The original wheels have different axle heights. The display fixture levels both belt frames, centers the body and places four axles at ±117.15 mm longitudinally and ±106.5 mm laterally, 30 mm above the floor. Half spacing approximates the right axle spacing divided by two. The four arms rotate about symmetric pivots at ±40 mm to preserve the 80 mm pivot distance. Wheel visual phases reset at zero. `base_footprint` is a fixed nominal floor reference, not a dynamic projection on slopes.

The track collision envelope uses a long box and two round ends. Its 30 mm radius covers the wheel flanges (tread radius ~29.64 mm); the 37 mm width excludes the outer 2 mm flange per side. Wheel links carry rotating inertia; contact belongs solely to the belts to avoid duplicate traction. Overlapping proxy regions within each belt need contact testing in Phase 3. Fixed gearbox collisions approximate the arms. No load coupling or simulated encoders yet.

## Estimated payload

All masses, speed caps and damping are estimates except the owner-supplied 0.980665 Nm wheel stall limit. The 8.33 rad/s wheel cap corresponds to a provisional 0.25 m/s. The battery occupies the central bay; the Pi and IMU are envelope models. Reserved deck area and wiring require physical fit checks. Inertias use uniform boxes or solid wheel cylinders around local mass centers. The estimated assembly is 1.5798 kg, neutral COM approximately (10.1, −0.9, 84.8) mm above the footprint origin.

The reference two-servo bracket is widened to a yoke with an outboard tilt servo for the provisional 165 × 40 × 30 mm, 300 g Astra Pro envelope. Its center lies on the tilt axis. Each 10 mm of real camera COM offset could add 0.0294 Nm static load; verify loaded torque, cable loops and clearances with hardware. MG90S limits are provisional (pan ±85°, tilt −35° to +45°, 4/3 rad/s, 0.18 Nm). Optical centers at ±25 mm are placeholders. Optical Z points forward, X right, Y down; IMU axes match the body. No LiDAR.

`scripts/verify.py` checks mesh paths, positive diagonal inertias, nominal axle heights, optical orientation, IMU rigidity and camera box clearance above the Pi at 81 poses. This is not a continuous self-collision or cable sweep. GUI and TF smoke tests use ROS Jazzy on Xvfb.

## Optional mesh rebuild

The shipped meshes suffice for display. From project root with Ubuntu `python3-venv`:

```bash
python3 -m venv .cad
.cad/bin/python -m pip install cadquery-ocp-novtk==8.0.1.1.0 trimesh==5.2.6 numpy==2.5.5
.cad/bin/python tools/cad/export.py
```

The exporter depends on the original STEP occurrence order, writes seven shared binary STL files (0.08 mm linear and 0.18 rad angular meshing parameters) and prints part bounds. Original STEP SHA-256: `63b540f75746639f1cd77671c69271163e647b078bb60e9a78a8560c39274142`.
