"""Simulation-only 4-connected A*: only observed, fresh cells are usable."""
import heapq
import math


def footprint_clear(grid, x, y, now, radius):
    # Circular footprint is a conservative bounding circle for a rectangle
    # only when the radius covers the rectangle's half-diagonal.
    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            if dx * dx + dy * dy > radius * radius:
                continue
            nx, ny = x + dx, y + dy
            if not grid.inside(nx, ny) or not grid.cell(nx, ny).traversable(now):
                return False
    return True


def astar(grid, start, goal, now, radius=0):
    if radius < 0:
        raise ValueError("radius must be nonnegative")
    if not all(footprint_clear(grid, *p, now, radius) for p in (start, goal)):
        return None
    frontier = [(0, 0, start)]
    parent = {start: None}
    cost = {start: 0}
    sequence = 0
    while frontier:
        _, _, current = heapq.heappop(frontier)
        if current == goal:
            path = []
            while current is not None:
                path.append(current)
                current = parent[current]
            return list(reversed(path))
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nxt = current[0] + dx, current[1] + dy
            new_cost = cost[current] + 1
            if (not grid.inside(*nxt) or new_cost >= cost.get(nxt, math.inf)
                    or not footprint_clear(grid, *nxt, now, radius)):
                continue
            cost[nxt] = new_cost
            parent[nxt] = current
            sequence += 1
            heuristic = abs(nxt[0] - goal[0]) + abs(nxt[1] - goal[1])
            heapq.heappush(frontier, (new_cost + heuristic, sequence, nxt))
    return None
