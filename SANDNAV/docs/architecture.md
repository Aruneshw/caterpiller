# Current and intended architecture

Current:

```
synthetic terrain -> simulated observations -> cell grid -> A*
                                                   |
                                           ASCII visualization
```

The planner sees observations, not the hidden synthetic array. However the
current observation model is an unrealistic full-arena scan. The simulation
does not exercise motion, sensing from the robot, or autonomous discovery.

Intended, not yet implemented:

```
D435 depth -> calibrated terrain perception -> uncertainty-aware local map
encoders + IMUs + visual odometry + approved starting-zone tags -> localization
local map + localization -> planner -> safety supervisor -> motor interface
                                              ^
                           independent physical E-stop cuts actuator power
```

Real IMU, camera and encoders must report their own timestamps and health.
Wheel slip and visual tracking loss must increase uncertainty, not produce
invented zero-motion data. Physical motor enable must default off.
