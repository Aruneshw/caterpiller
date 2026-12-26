"""Pure-Python camera geometry primitives, using optical x-right/y-down/z-forward."""
import math


def deproject(u, v, depth_z, fx, fy, cx, cy):
    if not all(math.isfinite(x) for x in (u, v, depth_z, fx, fy, cx, cy)) or depth_z <= 0 or fx <= 0 or fy <= 0:
        raise ValueError("invalid pinhole camera input")
    return ((u-cx)*depth_z/fx, (v-cy)*depth_z/fy, depth_z)


def expected_depth(u, v, intrinsics, plane):
    """Optical z-depth intersection with plane n dot p + d = 0; None if no forward hit."""
    fx, fy, cx, cy = intrinsics
    nx, ny, nz, offset = plane
    if fx <= 0 or fy <= 0 or not all(math.isfinite(x) for x in (u, v, *intrinsics, *plane)):
        return None
    denominator = nx*(u-cx)/fx + ny*(v-cy)/fy + nz
    if abs(denominator) < 1e-9:
        return None
    z = -offset / denominator
    return z if math.isfinite(z) and z > 0 else None


def depth_evidence(measured_z, expected_z, discontinuity=0.06):
    """Candidate only; not a safe-ground classifier."""
    if measured_z is None or expected_z is None or not all(math.isfinite(x) for x in (measured_z, expected_z)):
        return "unknown"
    if measured_z <= 0 or expected_z <= 0:
        return "unknown"
    if measured_z - expected_z > discontinuity:
        return "possible_drop"
    if expected_z - measured_z > discontinuity:
        return "possible_raised"
    return "consistent"
