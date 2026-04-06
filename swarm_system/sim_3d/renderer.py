"""Placeholder renderer interface for future 3D backends."""

from __future__ import annotations

from swarm_system.core.swarm import Swarm


class Renderer3D:
    """Future PyBullet/Webots renderer adapter."""

    def draw(self, swarm: Swarm) -> None:
        raise NotImplementedError("Implement a PyBullet or Webots renderer here.")

