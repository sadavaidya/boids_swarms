"""Boid state and engine-agnostic integration logic."""

from __future__ import annotations

from dataclasses import dataclass, field
from math import atan2

from .config import SimulationConfig
from .utils import Obstacle, Vector, limit_vector, point_inside_obstacle, random_position


@dataclass(slots=True)
class ControlCommand:
    """Hardware-friendly command representation."""

    velocity: Vector
    speed: float
    heading: float


@dataclass(slots=True)
class Boid:
    """A single swarm agent with state useful for simulation and robotics outputs."""

    config: SimulationConfig
    obstacles: list[Obstacle]
    radius: int = field(init=False)
    position: Vector = field(init=False)
    velocity: Vector = field(init=False)
    acceleration: Vector = field(init=False)
    target_position: Vector | None = None
    near_target: bool = False

    def __post_init__(self) -> None:
        self.radius = self.config.boid_radius
        self.position = self._random_safe_position()
        self.velocity = Vector.zeros(self.config.dimensions)
        self.acceleration = Vector.zeros(self.config.dimensions)

    def apply_force(self, force: Vector) -> None:
        self.acceleration += force

    def stop(self) -> None:
        self.velocity = Vector.zeros(self.config.dimensions)

    def integrate(self) -> None:
        total_acceleration = limit_vector(self.acceleration, self.config.max_force * 3.0)
        self.velocity += total_acceleration

        damping = self.config.near_target_damping if self.near_target else self.config.velocity_damping
        self.velocity *= damping
        if self.near_target and self.velocity.length() < self.config.stop_speed_threshold:
            self.velocity = Vector.zeros(self.config.dimensions)

        self.velocity = limit_vector(self.velocity, self.config.max_speed)
        self.position += self.velocity
        self._handle_wall_bounce()
        self.acceleration = Vector.zeros(self.config.dimensions)

    def compute_control_command(self) -> ControlCommand:
        heading = 0.0
        if self.config.dimensions >= 2 and self.velocity.length_squared() > 0:
            heading = atan2(self.velocity.y, self.velocity.x)

        return ControlCommand(
            velocity=self.velocity.copy(),
            speed=self.velocity.length(),
            heading=heading,
        )

    def _handle_wall_bounce(self) -> None:
        radius = self.radius

        if self.position.x <= radius:
            self.position.x = radius
            if self.velocity.x < 0:
                self.velocity.x = -self.velocity.x * self.config.wall_bounce_damping
        elif self.position.x >= self.config.bounds.width - radius:
            self.position.x = self.config.bounds.width - radius
            if self.velocity.x > 0:
                self.velocity.x = -self.velocity.x * self.config.wall_bounce_damping

        if self.position.y <= radius:
            self.position.y = radius
            if self.velocity.y < 0:
                self.velocity.y = -self.velocity.y * self.config.wall_bounce_damping
        elif self.position.y >= self.config.bounds.height - radius:
            self.position.y = self.config.bounds.height - radius
            if self.velocity.y > 0:
                self.velocity.y = -self.velocity.y * self.config.wall_bounce_damping

    def _random_safe_position(self) -> Vector:
        for _ in range(100):
            candidate = random_position(self.config.bounds, padding=self.config.boid_radius + 2)
            if not any(point_inside_obstacle(candidate, obstacle, padding=self.radius + 20) for obstacle in self.obstacles):
                return candidate

        return random_position(self.config.bounds, padding=self.config.boid_radius + 2)

