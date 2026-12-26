# SANDNAV

**Status: early, simulation-only development. Not safe for robot operation.**

SANDNAV is an initial offline software prototype for a sand-navigation robot.
It currently provides a small, standard-library-only Python simulation and
unit tests. It does **not** yet provide a complete autonomous system or ROS 2
packages. No hardware output exists in this project.

## Try it

Python 3 is required. From this directory:

```bash
bash scripts/check_environment.sh
bash scripts/build_workspace.sh
bash scripts/run_simulation.sh --seed 42
bash scripts/run_offline_test.sh
```

The simulation prints an ASCII map: `.` is simulated observed ground, `#` is
raised terrain, `O` is a depression, and `*` is a planned path. Its synthetic
sensor currently scans the *entire* arena from above. This is not a camera
model, and its results do not measure actual crater detection, navigation
success, or robot safety.

```bash
python3 sandnav.py --mode diagnostics
python3 sandnav.py --mode simulation --seed 12 --scenarios 100 --headless
```

`camera`, `perception`, `localization`, and `navigation` launcher modes
explicitly return an error because they are not implemented. Physical motors
cannot be enabled through this software. The YAML files document intended
configuration; the prototype does not yet load them.

## Safety and competition

Never drive a robot with this prototype. A software halt is not a physical
emergency stop. Missing depth must not be treated as clear ground. The supplied
rules prohibit GPS/compass, wall-based sensing for autonomy, ultrasonic
proximity, and touch-based obstacle sensing; starting-zone marker placement
requires organizer approval. Camera identification and placement must be
verified: earlier hardware identification said **D435**, whereas the later
requirements name **D435i**; only the latter has an integrated IMU.

See [PROGRESS.md](PROGRESS.md) for verified results, missing components,
hardware questions, and the next implementation steps.
