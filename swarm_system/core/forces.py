"""Engine-agnostic force computations."""

from __future__ import annotations

from dataclasses import dataclass

from .boid import Boid
from .config import SimulationConfig
from .utils import Obstacle, Vector, limit_vector


@dataclass(slots=True)
class NeighborSnapshot:
    """Neighbour lists split by behaviour radius for one boid."""

    perception: list[Boid]
    separation: list[Boid]


@dataclass(slots=True)
class TargetForceResult:
    """Result of target steering so the controller can handle arrival state."""

    force: Vector
    inside_stop_radius: bool


def compute_separation_force(boid: Boid, neighbours: NeighborSnapshot, config: SimulationConfig) -> Vector:
    steering = Vector.zeros(config.dimensions)
    for other in neighbours.separation:
        offset = boid.position - other.position
        distance = offset.length()
        if distance > 0:
            steering += offset / distance

    if neighbours.separation:
        steering /= len(neighbours.separation)

    return steer_towards(boid, steering, config.max_speed, config.max_force)


def compute_alignment_force(boid: Boid, neighbours: NeighborSnapshot, config: SimulationConfig) -> Vector:
    if not neighbours.perception:
        return Vector.zeros(config.dimensions)

    average_velocity = Vector.zeros(config.dimensions)
    for other in neighbours.perception:
        average_velocity += other.velocity

    average_velocity /= len(neighbours.perception)
    return steer_towards(boid, average_velocity, config.max_speed, config.max_force)


def compute_cohesion_force(boid: Boid, neighbours: NeighborSnapshot, config: SimulationConfig) -> Vector:
    if not neighbours.perception:
        return Vector.zeros(config.dimensions)

    centre = Vector.zeros(config.dimensions)
    for other in neighbours.perception:
        centre += other.position

    centre /= len(neighbours.perception)
    return steer_towards(boid, centre - boid.position, config.max_speed, config.max_force)


def compute_target_force_with_arrival(boid: Boid, target: Vector | None, config: SimulationConfig) -> TargetForceResult:
    if target is None:
        return TargetForceResult(force=Vector.zeros(config.dimensions), inside_stop_radius=False)

    offset = target - boid.position
    distance = offset.length()
    if distance <= config.stop_radius or distance == 0:
        return TargetForceResult(force=Vector.zeros(config.dimensions), inside_stop_radius=True)

    desired_speed = config.max_speed
    if distance < config.arrival_radius:
        desired_speed = config.max_speed * (distance / config.arrival_radius)

    desired_velocity = offset.normalized() * desired_speed
    target_force = desired_velocity - boid.velocity
    return TargetForceResult(force=limit_vector(target_force, config.max_force), inside_stop_radius=False)


def compute_obstacle_force(boid: Boid, obstacles: list[Obstacle], config: SimulationConfig) -> Vector:
    steering = Vector.zeros(config.dimensions)
    contributing_obstacles = 0

    for obstacle in obstacles:
        offset = boid.position - obstacle.center
        distance = offset.length()
        safe_distance = obstacle.radius + config.obstacle_avoid_radius

        if 0 < distance < safe_distance:
            strength = (safe_distance - distance) / safe_distance
            steering += (offset / distance) * strength
            contributing_obstacles += 1

    if contributing_obstacles > 0:
        steering /= contributing_obstacles

    return steer_towards(boid, steering, config.max_speed, config.max_force)


def compute_wall_force(boid: Boid, config: SimulationConfig) -> Vector:
    margin = config.wall_margin
    steering = Vector.zeros(config.dimensions)

    if boid.position.x < margin:
        steering.x += (margin - boid.position.x) / margin
    elif boid.position.x > config.bounds.width - margin:
        steering.x -= (boid.position.x - (config.bounds.width - margin)) / margin

    if boid.position.y < margin:
        steering.y += (margin - boid.position.y) / margin
    elif boid.position.y > config.bounds.height - margin:
        steering.y -= (boid.position.y - (config.bounds.height - margin)) / margin

    return steer_towards(boid, steering, config.max_speed, config.max_force)


def steer_towards(boid: Boid, desired: Vector, max_speed: float, max_force: float) -> Vector:
    if desired.length_squared() == 0:
        return Vector.zeros(boid.config.dimensions)

    desired_velocity = desired.normalized() * max_speed
    steering = desired_velocity - boid.velocity
    return limit_vector(steering, max_force)

