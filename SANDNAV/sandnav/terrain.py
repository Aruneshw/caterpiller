"""Conservative 2.5D observation grid. Coordinates are grid cells."""
from dataclasses import dataclass
from enum import Enum
import math


class Terrain(Enum):
    UNOBSERVED = 0
    UNKNOWN = 1
    SAFE = 2
    POSITIVE = 3
    NEGATIVE = 4
    ROUGH = 5


@dataclass
class Cell:
    category: Terrain = Terrain.UNOBSERVED
    mean: float = 0.0
    m2: float = 0.0
    count: int = 0
    minimum: float = math.inf
    maximum: float = -math.inf
    last_seen: float = 0.0

    @property
    def variance(self):
        return self.m2 / (self.count - 1) if self.count > 1 else 0.0

    def observe(self, elevation, timestamp, ground=0.0, positive=0.08, negative=-0.06):
        if elevation is None or not math.isfinite(elevation):
            if self.category in (Terrain.UNOBSERVED, Terrain.SAFE):
                self.category = Terrain.UNKNOWN
            return
        self.count += 1
        delta = elevation - self.mean
        self.mean += delta / self.count
        self.m2 += delta * (elevation - self.mean)
        self.minimum = min(self.minimum, elevation)
        self.maximum = max(self.maximum, elevation)
        self.last_seen = timestamp
        # Hazard evidence is sticky: a single later ground measurement cannot clear it.
        if elevation - ground <= negative:
            self.category = Terrain.NEGATIVE
        elif elevation - ground >= positive:
            if self.category != Terrain.NEGATIVE:
                self.category = Terrain.POSITIVE
        elif self.category not in (Terrain.NEGATIVE, Terrain.POSITIVE):
            self.category = Terrain.ROUGH if self.variance > 0.0009 else Terrain.SAFE

    def traversable(self, now, max_age=5.0, min_count=2):
        return (self.category == Terrain.SAFE and self.count >= min_count
                and 0 <= now - self.last_seen <= max_age)


class Grid:
    def __init__(self, width, height, resolution=0.05):
        if width <= 0 or height <= 0 or resolution <= 0:
            raise ValueError("positive map dimensions and resolution required")
        self.width, self.height, self.resolution = width, height, resolution
        self.cells = [[Cell() for _ in range(width)] for _ in range(height)]

    def inside(self, x, y):
        return 0 <= x < self.width and 0 <= y < self.height

    def cell(self, x, y):
        if not self.inside(x, y):
            raise IndexError((x, y))
        return self.cells[y][x]
