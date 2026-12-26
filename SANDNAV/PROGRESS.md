# SANDNAV development status

## Environment inspected

- Host: x86_64, Parrot Security 7.4, Python 3.13.5.
- ROS 2 and JetPack were not detected on this host. Jetson, JetPack version,
  Ubuntu version, and ARM64 package compatibility remain unverified.
- Camera hardware was not tested as part of this project. Earlier work
  identified a D435; requirements later specify a D435i. Confirm actual model.

## Implemented and tested on this host

- Standard-library Python synthetic grid simulator, reproducible by seed.
- Synthetic positive/negative height observations with sticky hazard evidence.
- Elevation mean, variance, extrema and count; conservative unknown and staleness.
- Four-connected A* using observed, fresh traversable cells and a circular
  grid-cell footprint. It is not a kinematic planner or swept-footprint proof.
- Pinhole deprojection and ray/plane depth comparison primitives.
- Approximate skid-steer velocity and guarded direction-aware slip calculation.
- Independent example software supervisor with a latched halt and braking
  distance calculation. It is not connected to any motor driver.
- Unit tests and a 100-seed synthetic scenario runner.

## Verification results

On the host above, `bash scripts/build_workspace.sh`: **8 tests passed**.
`bash scripts/run_offline_test.sh`: **100 synthetic grid scenarios**, 99 paths
found and 0 centerline collisions. One had no path. This is a software
regression result, not a robot success rate or a full-footprint safety result.
The synthetic sensor observes the entire map, obstacle ground truth generates
those observations, and the simulator does not model occlusion, vehicle
physics, localization, camera noise realistically, or the competition mission.
The test makes no internet calls but networking was not disabled.

## Not implemented / not verified

- ROS 2 packages, topics, TF, lifecycle, Nav2 and ROS installation.
- D435/D435i stream, IMU, calibrated extrinsics, timing and recovery.
- 3D terrain perception, real rock/crater detection, floor fitting, depth
  discontinuity and missing-depth hazard analysis, obstacle tracking.
- 2.5D map fusion with pose uncertainty, costmap layer, stale hazard policies,
  proper per-cell observation confidence and rolling map.
- RGB-D visual odometry, IMUs, encoders, adaptive EKF, AprilTag localization.
- Frontier exploration, curved planning, motor controller, mission state
  machine, excavation/dump integrations, safety system wiring, watchdog.
- Interactive visualization, physically realistic sensor simulation, fault
  injection and hardware commissioning.
- Offline ROS/Jetson package bundle and verified version locking.
- Network-isolated test, target Jetson performance, recorded camera data,
  field validation, and robot safety verification.

## Required hardware information

JetPack and Ubuntu versions; exact camera model and firmware; drivetrain and
wheel dimensions; encoder counts and gear ratio; IMU model/placement; camera
extrinsics; actuator protocol; validated stopping distance; and allowable
marker positions. Physical dimensions in `config/robot.yaml` remain null.

## Next work

1. Confirm D435 versus D435i and capture raw depth/IR/RGB data with calibrated
   intrinsics. Develop and test point-cloud terrain estimation on recordings.
2. Create observable-region simulation with raycasting and missing-depth faults;
   add frontier exploration and uncertainty-aware mapping.
3. Implement ROS interfaces after verifying target JetPack/Ubuntu and ROS
   compatibility; assign unambiguous TF ownership.
4. Add VO, encoder/IMU fusion, marker relocalization, safety-gated motor
   interface, and simulation integration before any physical tests.
5. Assemble a matching ARM64 offline bundle and verify with networking disabled.
6. Test with motors disconnected first, then supervised low-speed tests and
   measured physical E-stop and stopping performance.

No robot should be moved using the current software.
