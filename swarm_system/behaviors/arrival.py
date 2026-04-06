"""Arrival steering behavior."""

from __future__ import annotations

from swarm_system.core.boid import Boid
from swarm_system.core.config import SimulationConfig
from swarm_system.core.forces import TargetForceResult, compute_target_force_with_arrival
from swarm_system.core.utils import Vector


def compute_arrival(boid: Boid, target: Vector | None, config: SimulationConfig) -> TargetForceResult:
    return compute_target_force_with_arrival(boid, target, config)

