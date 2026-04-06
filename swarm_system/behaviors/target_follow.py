"""Target-follow behavior helpers."""

from __future__ import annotations

from swarm_system.core.boid import Boid
from swarm_system.core.utils import Vector


def assign_global_target(boids: list[Boid], target: Vector | None) -> None:
    for boid in boids:
        boid.target_position = target.copy() if target is not None else None

