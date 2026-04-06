"""Shared math primitives and utilities for engine-agnostic swarm logic."""

from __future__ import annotations

import math
import random
from collections import defaultdict
from dataclasses import dataclass
from typing import Iterable


@dataclass(slots=True)
class Vector:
    """Lightweight n-dimensional vector with 2D-friendly helpers."""

    values: list[float]

    def __init__(self, *components: float) -> None:
        self.values = [float(component) for component in components]

    @classmethod
    def zeros(cls, dimensions: int) -> "Vector":
        return cls(*([0.0] * dimensions))

    @classmethod
    def from_iterable(cls, components: Iterable[float]) -> "Vector":
        return cls(*components)

    @property
    def dimensions(self) -> int:
        return len(self.values)

    @property
    def x(self) -> float:
        return self.values[0] if self.values else 0.0

    @x.setter
    def x(self, value: float) -> None:
        self.values[0] = float(value)

    @property
    def y(self) -> float:
        return self.values[1] if self.dimensions >= 2 else 0.0

    @y.setter
    def y(self, value: float) -> None:
        self.values[1] = float(value)

    @property
    def z(self) -> float:
        return self.values[2] if self.dimensions >= 3 else 0.0

    @z.setter
    def z(self, value: float) -> None:
        self.values[2] = float(value)

    def copy(self) -> "Vector":
        return Vector.from_iterable(self.values)

    def update(self, *components: float) -> None:
        if len(components) != self.dimensions:
            raise ValueError("Component count does not match vector dimensionality")
        self.values = [float(component) for component in components]

    def to_tuple(self) -> tuple[float, ...]:
        return tuple(self.values)

    def __iter__(self):
        return iter(self.values)

    def __len__(self) -> int:
        return self.dimensions

    def _coerce(self, other: "Vector | Iterable[float]") -> "Vector":
        if isinstance(other, Vector):
            return other
        return Vector.from_iterable(other)

    def __add__(self, other: "Vector | Iterable[float]") -> "Vector":
        other_vector = self._coerce(other)
        return Vector.from_iterable(a + b for a, b in zip(self.values, other_vector.values))

    def __sub__(self, other: "Vector | Iterable[float]") -> "Vector":
        other_vector = self._coerce(other)
        return Vector.from_iterable(a - b for a, b in zip(self.values, other_vector.values))

    def __mul__(self, scalar: float) -> "Vector":
        return Vector.from_iterable(component * scalar for component in self.values)

    def __rmul__(self, scalar: float) -> "Vector":
        return self.__mul__(scalar)

    def __truediv__(self, scalar: float) -> "Vector":
        return Vector.from_iterable(component / scalar for component in self.values)

    def __iadd__(self, other: "Vector | Iterable[float]") -> "Vector":
        self.values = (self + other).values
        return self

    def __isub__(self, other: "Vector | Iterable[float]") -> "Vector":
        self.values = (self - other).values
        return self

    def __imul__(self, scalar: float) -> "Vector":
        self.values = (self * scalar).values
        return self

    def __itruediv__(self, scalar: float) -> "Vector":
        self.values = (self / scalar).values
        return self

    def length_squared(self) -> float:
        return sum(component * component for component in self.values)

    def length(self) -> float:
        return math.sqrt(self.length_squared())

    def normalized(self) -> "Vector":
        magnitude = self.length()
        if magnitude == 0:
            return Vector.zeros(self.dimensions)
        return self / magnitude

    def scale_to_length(self, new_length: float) -> "Vector":
        if self.length_squared() == 0:
            return self.copy()
        return self.normalized() * new_length

    def distance_to(self, other: "Vector | Iterable[float]") -> float:
        return (self - self._coerce(other)).length()

    def lerp(self, other: "Vector | Iterable[float]", factor: float) -> "Vector":
        other_vector = self._coerce(other)
        return self + ((other_vector - self) * factor)


@dataclass(slots=True, frozen=True)
class Bounds:
    """Axis-aligned simulation bounds."""

    extents: tuple[float, ...]

    def __post_init__(self) -> None:
        if len(self.extents) < 2:
            raise ValueError("Bounds require at least 2 dimensions")

    @property
    def width(self) -> float:
        return self.extents[0]

    @property
    def height(self) -> float:
        return self.extents[1]

    @property
    def dimensions(self) -> int:
        return len(self.extents)


@dataclass(slots=True, frozen=True)
class Obstacle:
    """Circular obstacle definition. In 3D this can map to a sphere."""

    center: Vector
    radius: float


def random_position(bounds: Bounds, padding: float = 0.0) -> Vector:
    return Vector.from_iterable(
        random.uniform(padding, max(padding, extent - padding)) for extent in bounds.extents
    )


def limit_vector(vector: Vector, max_value: float) -> Vector:
    limited = vector.copy()
    if limited.length_squared() > max_value * max_value:
        return limited.scale_to_length(max_value)
    return limited


def point_inside_obstacle(point: Vector, obstacle: Obstacle, padding: float = 0.0) -> bool:
    return point.distance_to(obstacle.center) < obstacle.radius + padding


class SpatialHash:
    """Simple spatial partitioning for local neighbour queries."""

    def __init__(self, cell_size: float) -> None:
        self.cell_size = max(1.0, cell_size)
        self._cells: dict[tuple[int, ...], list[object]] = defaultdict(list)

    def clear(self) -> None:
        self._cells.clear()

    def _cell_key(self, position: Vector) -> tuple[int, ...]:
        return tuple(int(component // self.cell_size) for component in position)

    def insert(self, item: object, position: Vector) -> None:
        self._cells[self._cell_key(position)].append(item)

    def query(self, position: Vector) -> list[object]:
        base_key = self._cell_key(position)
        if len(base_key) == 2:
            offsets = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
        else:
            offsets = [(dx, dy, dz) for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1)]

        neighbours: list[object] = []
        for offset in offsets:
            neighbours.extend(self._cells.get(tuple(base + delta for base, delta in zip(base_key, offset)), []))
        return neighbours

