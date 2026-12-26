"""Fail-closed permission logic; not a replacement for a physical E-stop."""
from dataclasses import dataclass
import math


@dataclass
class SafetyInput:
    now: float
    depth_timestamp: float
    depth_valid: bool
    imu_valid: bool
    localization_valid: bool
    motor_link_valid: bool
    estop: bool
    verified_distance: float
    speed: float
    deceleration: float
    latency: float
    margin: float
    physical_mode: bool = False
    commissioned: bool = False


class Supervisor:
    def __init__(self, timeout=0.3):
        self.timeout = timeout
        self.latched = False

    def evaluate(self, state):
        numbers = (state.now, state.depth_timestamp, state.verified_distance, state.speed,
                   state.deceleration, state.latency, state.margin)
        if not all(math.isfinite(x) for x in numbers):
            return self._halt("non-finite safety input")
        if state.estop:
            return self._halt("emergency stop")
        if state.physical_mode and not state.commissioned:
            return self._halt("hardware not commissioned")
        if not (state.depth_valid and state.imu_valid and state.localization_valid and state.motor_link_valid):
            return self._halt("critical component invalid")
        age = state.now - state.depth_timestamp
        if not 0 <= age <= self.timeout:
            return self._halt("stale or future depth")
        if state.deceleration <= 0 or state.latency < 0 or state.margin < 0:
            return self._halt("invalid braking parameters")
        stopping = state.speed ** 2 / (2 * state.deceleration) + abs(state.speed) * state.latency + state.margin
        if state.verified_distance < stopping:
            return self._halt("insufficient verified stopping distance")
        if self.latched:
            return False, "latched: explicit reset required"
        return True, "permitted"

    def _halt(self, reason):
        self.latched = True
        return False, reason

    def reset(self):
        # Caller must ensure the robot is stopped and reset is deliberate.
        self.latched = False
