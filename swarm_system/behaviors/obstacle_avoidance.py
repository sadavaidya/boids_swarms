"""Obstacle avoidance behavior wrapper."""

from __future__ import annotations

from swarm_system.core.boid import Boid
from swarm_system.core.config import SimulationConfig
from swarm_system.core.forces import compute_obstacle_force
from swarm_system.core.utils import Obstacle, Vector


def compute_avoidance(boid: Boid, obstacles: list[Obstacle], config: SimulationConfig) -> Vector:
    return compute_obstacle_force(boid, obstacles, config)

