"""Circle formation target generation."""

from __future__ import annotations

import math

from swarm_system.core.utils import Vector


def generate_circle_targets(center: Vector, radius: float, boid_count: int) -> list[Vector]:
    if boid_count <= 0:
        return []

    targets: list[Vector] = []
    for index in range(boid_count):
        angle = (2 * math.pi * index) / boid_count
        x = center.x + radius * math.cos(angle)
        y = center.y + radius * math.sin(angle)
        components = [x, y]
        if center.dimensions > 2:
            components.append(center.z)
        targets.append(Vector.from_iterable(components))
    return targets

