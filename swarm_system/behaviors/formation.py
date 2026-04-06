"""Formation assignment and target management."""

from __future__ import annotations

from dataclasses import dataclass

from swarm_system.core.boid import Boid
from swarm_system.core.config import SimulationConfig
from swarm_system.core.utils import Vector
from swarm_system.shapes.circle import generate_circle_targets
from swarm_system.shapes.custom_shape import compute_path_center, resample_path_targets
from swarm_system.shapes.line import generate_line_targets


@dataclass(slots=True, frozen=True)
class FormationDefinition:
    mode: str
    center: Vector


class FormationManager:
    """Generates formation points and maintains stable boid-to-target assignments."""

    MODE_NONE = "none"
    MODE_CIRCLE = "circle"
    MODE_LINE = "line"
    MODE_DRAWN = "drawn"

    def __init__(self, config: SimulationConfig) -> None:
        self.config = config
        self.active_shape = FormationDefinition(mode=self.MODE_NONE, center=self.default_center)
        self.current_targets: list[Vector] = []
        self.drawn_path: list[Vector] = []
        self._assignment_indices: dict[int, int] = {}

    @property
    def default_center(self) -> Vector:
        components = [self.config.bounds.width / 2, self.config.bounds.height / 2]
        if self.config.dimensions > 2:
            components.extend([0.0] * (self.config.dimensions - 2))
        return Vector.from_iterable(components)

    def enter_drawn_mode(self, boids: list[Boid]) -> None:
        self.active_shape = FormationDefinition(mode=self.MODE_DRAWN, center=self.default_center)
        self.current_targets = []
        self.drawn_path = []
        self._assignment_indices.clear()
        for boid in boids:
            boid.target_position = None

    def set_shape(self, mode: str, center: Vector | None, boids: list[Boid]) -> None:
        chosen_center = center.copy() if center is not None else self.default_center
        preserve_assignments = mode == self.active_shape.mode and len(self.current_targets) == len(boids)

        self.active_shape = FormationDefinition(mode=mode, center=chosen_center)
        self.drawn_path = []
        self.current_targets = self._generate_targets(mode, chosen_center, len(boids))

        if preserve_assignments and self._assignment_indices:
            self._apply_existing_assignments(boids)
        else:
            self.assign_targets(boids)

    def set_drawn_shape(self, points: list[Vector], boids: list[Boid], preserve_assignments: bool = True) -> None:
        if len(points) < 2:
            return

        self.drawn_path = [point.copy() for point in points]
        center = compute_path_center(self.drawn_path)
        self.active_shape = FormationDefinition(mode=self.MODE_DRAWN, center=center)
        self.current_targets = resample_path_targets(self.drawn_path, len(boids))

        if preserve_assignments and self._assignment_indices and len(self.current_targets) == len(boids):
            self._apply_existing_assignments(boids)
        else:
            self.assign_targets(boids)

    def update_center(self, center: Vector, boids: list[Boid]) -> None:
        if self.active_shape.mode in {self.MODE_NONE, self.MODE_DRAWN}:
            return

        chosen_center = center.copy()
        self.active_shape = FormationDefinition(mode=self.active_shape.mode, center=chosen_center)
        self.current_targets = self._generate_targets(self.active_shape.mode, chosen_center, len(boids))
        self._apply_existing_assignments(boids)

    def clear(self, boids: list[Boid]) -> None:
        self.active_shape = FormationDefinition(mode=self.MODE_NONE, center=self.default_center)
        self.current_targets = []
        self.drawn_path = []
        self._assignment_indices.clear()
        for boid in boids:
            boid.target_position = None

    def assign_targets(self, boids: list[Boid]) -> None:
        remaining_indices = list(range(len(self.current_targets)))
        self._assignment_indices.clear()

        for boid in sorted(boids, key=lambda candidate: candidate.position.x):
            if not remaining_indices:
                boid.target_position = None
                continue

            nearest_index = min(
                remaining_indices,
                key=lambda target_index: boid.position.distance_to(self.current_targets[target_index]),
            )
            self._assignment_indices[id(boid)] = nearest_index
            boid.target_position = self.current_targets[nearest_index].copy()
            remaining_indices.remove(nearest_index)

    def _apply_existing_assignments(self, boids: list[Boid]) -> None:
        if len(self._assignment_indices) != len(boids) or len(self.current_targets) != len(boids):
            self.assign_targets(boids)
            return

        for boid in boids:
            target_index = self._assignment_indices.get(id(boid))
            if target_index is None or target_index >= len(self.current_targets):
                self.assign_targets(boids)
                return
            boid.target_position = self.current_targets[target_index].copy()

    def _generate_targets(self, mode: str, center: Vector, boid_count: int) -> list[Vector]:
        if mode == self.MODE_CIRCLE:
            return generate_circle_targets(center, self.config.circle_shape_radius, boid_count)
        if mode == self.MODE_LINE:
            return generate_line_targets(center, self.config.line_shape_length, boid_count)
        return []
