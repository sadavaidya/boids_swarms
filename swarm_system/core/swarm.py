"""Swarm manager that coordinates boids, behaviors, and shared simulation state."""

from __future__ import annotations

import logging

from swarm_system.behaviors.arrival import compute_arrival
from swarm_system.behaviors.formation import FormationManager
from swarm_system.behaviors.obstacle_avoidance import compute_avoidance
from swarm_system.behaviors.target_follow import assign_global_target

from .boid import Boid
from .config import SimulationConfig
from .forces import NeighborSnapshot, compute_alignment_force, compute_cohesion_force, compute_separation_force, compute_wall_force
from .utils import Obstacle, SpatialHash, Vector


class Swarm:
    """Owns core swarm state and update logic independent of rendering or hardware."""

    def __init__(self, config: SimulationConfig) -> None:
        self.config = config
        self.logger = logging.getLogger("swarm_system")
        self.obstacles: list[Obstacle] = [Obstacle(center=obstacle.center.copy(), radius=obstacle.radius) for obstacle in config.obstacles]
        self.paused = False
        self.follow_cursor_mode = config.follow_mode_default
        self.show_target_lines = config.show_target_lines_default
        self.target: Vector | None = None
        self.formation = FormationManager(config)
        self.spatial_hash = SpatialHash(cell_size=config.perception_radius)
        self.boids = self._create_boids()

    @property
    def is_shape_mode(self) -> bool:
        return self.formation.active_shape.mode != FormationManager.MODE_NONE

    def _create_boids(self) -> list[Boid]:
        return [Boid(self.config, self.obstacles) for _ in range(self.config.num_boids)]

    def reset(self) -> None:
        self.target = None
        self.boids = self._create_boids()
        self.formation.clear(self.boids)
        self.logger.info("Swarm reset with %s boids", len(self.boids))

    def assign_target(self, target: Vector | None) -> None:
        self.target = target.copy() if target is not None else None
        if self.is_shape_mode:
            self.formation.set_shape(self.formation.active_shape.mode, self.target, self.boids)
        else:
            assign_global_target(self.boids, self.target)

    def activate_shape(self, mode: str) -> None:
        center = self.target if self.target is not None else self.formation.default_center
        self.formation.set_shape(mode, center, self.boids)

    def activate_drawn_shape(self) -> None:
        self.follow_cursor_mode = False
        self.formation.enter_drawn_mode(self.boids)

    def set_drawn_shape(self, points: list[Vector], preserve_assignments: bool = True) -> None:
        self.formation.set_drawn_shape(points, self.boids, preserve_assignments=preserve_assignments)

    def clear_shape(self) -> None:
        self.formation.clear(self.boids)
        if self.target is not None:
            assign_global_target(self.boids, self.target)

    def update_follow_target(self, target: Vector | None) -> None:
        self.target = target.copy() if target is not None else None
        if self.is_shape_mode:
            if self.formation.active_shape.mode != FormationManager.MODE_DRAWN and self.target is not None:
                self.formation.update_center(self.target, self.boids)
        else:
            assign_global_target(self.boids, self.target)

    def add_obstacle(self, position: Vector) -> None:
        self.obstacles.append(Obstacle(center=position.copy(), radius=self.config.custom_obstacle_radius))

    def erase_obstacle(self, position: Vector) -> None:
        obstacle_index = self.find_obstacle_at(position, self.config.obstacle_erase_radius)
        if obstacle_index is not None:
            self.obstacles.pop(obstacle_index)

    def find_obstacle_at(self, position: Vector, extra_radius: float) -> int | None:
        best_index: int | None = None
        best_distance = float("inf")

        for index, obstacle in enumerate(self.obstacles):
            distance = obstacle.center.distance_to(position)
            if distance <= obstacle.radius + extra_radius and distance < best_distance:
                best_distance = distance
                best_index = index

        return best_index

    def update(self) -> None:
        if self.paused:
            return

        self._rebuild_spatial_hash()

        for boid in self.boids:
            neighbours = self._find_neighbours(boid)
            target_result = compute_arrival(boid, boid.target_position, self.config)
            boid.near_target = target_result.inside_stop_radius

            alignment_weight = self.config.alignment_weight
            cohesion_weight = self.config.cohesion_weight
            if boid.near_target:
                boid.stop()
                alignment_weight *= self.config.near_target_alignment_scale
                cohesion_weight *= self.config.near_target_cohesion_scale

            boid.apply_force(compute_separation_force(boid, neighbours, self.config) * self.config.separation_weight)
            boid.apply_force(compute_alignment_force(boid, neighbours, self.config) * alignment_weight)
            boid.apply_force(compute_cohesion_force(boid, neighbours, self.config) * cohesion_weight)
            boid.apply_force(target_result.force * self.config.target_weight)
            boid.apply_force(compute_avoidance(boid, self.obstacles, self.config) * self.config.obstacle_weight)
            boid.apply_force(compute_wall_force(boid, self.config) * self.config.wall_weight)

        for boid in self.boids:
            boid.integrate()

    def compute_control_commands(self) -> list[dict[str, float | tuple[float, ...] | int]]:
        commands: list[dict[str, float | tuple[float, ...] | int]] = []
        for index, boid in enumerate(self.boids):
            command = boid.compute_control_command()
            commands.append(
                {
                    "boid_id": index,
                    "speed": command.speed,
                    "heading": command.heading,
                    "velocity": command.velocity.to_tuple(),
                }
            )
        return commands

    def _rebuild_spatial_hash(self) -> None:
        self.spatial_hash.clear()
        for boid in self.boids:
            self.spatial_hash.insert(boid, boid.position)

    def _find_neighbours(self, boid: Boid) -> NeighborSnapshot:
        perception: list[Boid] = []
        separation: list[Boid] = []

        for candidate in self.spatial_hash.query(boid.position):
            if candidate is boid:
                continue

            distance = boid.position.distance_to(candidate.position)
            if distance < self.config.perception_radius:
                perception.append(candidate)
            if distance < self.config.separation_radius:
                separation.append(candidate)

        return NeighborSnapshot(perception=perception, separation=separation)
