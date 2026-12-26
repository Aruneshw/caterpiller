"""Seeded, abstract grid simulation. Hidden terrain never enters the planner."""
import random
from .terrain import Grid, Terrain
from .planning import astar


def scenario(seed, width=60, height=40):
    rng = random.Random(seed)
    hidden = [[0.0 for _ in range(width)] for _ in range(height)]
    for value in (.18, .18, .18, -.14, -.14, -.14):
        cx, cy = rng.randrange(5, width - 5), rng.randrange(5, height - 5)
        radius = rng.randrange(2, 4)
        for y in range(height):
            for x in range(width):
                if (x-cx)**2 + (y-cy)**2 <= radius**2:
                    hidden[y][x] = value
    observed = Grid(width, height, .15)
    # Synthetic point observations are generated separately from the map.
    # This simulation currently scans the full arena, which is NOT realistic.
    for y in range(height):
        for x in range(width):
            for t in (1.0, 1.1):
                measurement = hidden[y][x] + rng.gauss(0, .002)
                observed.cell(x, y).observe(measurement, t)
    start, goal = (1, 1), (width-2, height-2)
    path = astar(observed, start, goal, 1.2, radius=1)
    collisions = sum(hidden[y][x] != 0 for x, y in (path or []))
    return {"seed": seed, "path_found": path is not None, "path_cells": len(path or []),
            "centerline_collisions": collisions, "map": observed, "path": path}


def ascii_map(grid, path):
    symbols = {Terrain.SAFE: ".", Terrain.POSITIVE: "#", Terrain.NEGATIVE: "O",
               Terrain.UNKNOWN: "?", Terrain.UNOBSERVED: " ", Terrain.ROUGH: "~"}
    route = set(path or [])
    return "\n".join("".join("*" if (x, y) in route else symbols[grid.cell(x, y).category]
                             for x in range(grid.width)) for y in range(grid.height))
