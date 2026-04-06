"""Freehand/custom shape target generation."""

from __future__ import annotations

from swarm_system.core.utils import Vector


def compute_path_center(points: list[Vector]) -> Vector:
    total = Vector.zeros(points[0].dimensions)
    for point in points:
        total += point
    return total / len(points)


def resample_path_targets(points: list[Vector], boid_count: int) -> list[Vector]:
    if boid_count <= 0 or len(points) < 2:
        return []

    segment_lengths: list[float] = []
    total_length = 0.0
    for start, end in zip(points, points[1:]):
        length = start.distance_to(end)
        segment_lengths.append(length)
        total_length += length

    if total_length == 0:
        return [points[0].copy() for _ in range(boid_count)]

    if boid_count == 1:
        return [points[0].copy()]

    targets: list[Vector] = []
    distances = [total_length * index / (boid_count - 1) for index in range(boid_count)]
    segment_index = 0
    accumulated = 0.0

    for distance_along_path in distances:
        if distance_along_path >= total_length:
            targets.append(points[-1].copy())
            continue

        while (
            segment_index < len(segment_lengths) - 1
            and accumulated + segment_lengths[segment_index] < distance_along_path
        ):
            accumulated += segment_lengths[segment_index]
            segment_index += 1

        start = points[segment_index]
        end = points[segment_index + 1]
        segment_length = segment_lengths[segment_index]
        if segment_length == 0:
            targets.append(start.copy())
            continue

        local_distance = max(0.0, min(distance_along_path - accumulated, segment_length))
        interpolation = max(0.0, min(local_distance / segment_length, 1.0))
        targets.append(start.lerp(end, interpolation))

    return targets

