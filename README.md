# D435 frame analysis — experimental

This is a depth geometry prototype, not a trained model or navigation system.
It estimates a provisional ground plane in the bottom centre of each frame.
Red indicates points above the plane; orange indicates points below it;
purple indicates invalid or out-of-range depth. These are terrain deviations,
not confirmed rock or crater classifications. Other colours do not mean safe.
If plane estimation fails, the entire scene must be regarded as unknown.
The plane can be incorrect even if the display reports success. A second window
shows a camera-relative top-down depth projection: dark means unobserved,
grey means points near the estimated plane, orange means possible depression,
and red means possible raised terrain. Grey does not mean safe.
This is not a full 3D map: it uses one frame, is not registered over time,
and does not compensate for camera mounting angle or vehicle movement.

Run on this computer with a graphical desktop:

    python3 /media/aruneshwaran/ssd/d435-terrain/detect.py

Press q to quit. For a five-frame terminal-only test:

    python3 /media/aruneshwaran/ssd/d435-terrain/detect.py --headless --frames 5

The prototype assumes the camera is upright, looking towards visible ground.
Ground must fill much of the lower-central image. Tune `--threshold` in metres
only after measuring real test scenes. Occluded craters, textureless sand,
shadows, slopes, dust and stereo-depth errors can cause missed hazards or false
alarms. It does not calculate obstacle distances or control motors. Never use
this prototype as the sole basis for moving a robot.

Packages in `packages/` were installed for this computer's Python and CPU.
They cannot simply be copied to Jetson; install compatible Jetson dependencies
separately. No trained weights are included.
