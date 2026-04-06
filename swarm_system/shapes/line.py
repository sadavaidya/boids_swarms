"""Line formation target generation."""

from __future__ import annotations

from swarm_system.core.utils import Vector


def generate_line_targets(center: Vector, length: float, boid_count: int) -> list[Vector]:
    if boid_count <= 0:
        return []
    if boid_count == 1:
        return [center.copy()]

    start_x = center.x - (length / 2)
    step = length / (boid_count - 1)
    targets: list[Vector] = []
    for index in range(boid_count):
        components = [start_x + step * index, center.y]
        if center.dimensions > 2:
            components.append(center.z)
        targets.append(Vector.from_iterable(components))
    return targets

