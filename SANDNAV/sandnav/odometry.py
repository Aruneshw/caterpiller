"""Approximate skid-steer odometry and guarded slip diagnostics."""
import math


def skid_velocity(left, right, effective_track):
    values = list(left) + list(right)
    if not left or not right or effective_track <= 0 or not all(math.isfinite(v) for v in values):
        raise ValueError("valid wheel velocities and track width required")
    vl, vr = sum(left) / len(left), sum(right) / len(right)
    return (vr + vl) / 2, (vr - vl) / effective_track


def slip_ratio(encoder, visual, visual_valid, angular_velocity, epsilon=0.05):
    if (not visual_valid or not all(math.isfinite(v) for v in (encoder, visual, angular_velocity))
            or abs(encoder) < epsilon or abs(angular_velocity) > .15):
        return None
    # Direction-normalized so wheel spin is positive in either travel direction.
    return (abs(encoder) - visual * math.copysign(1, encoder)) / abs(encoder)
