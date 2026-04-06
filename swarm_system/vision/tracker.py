"""Placeholder for camera-based robot localization."""

from __future__ import annotations


class Tracker:
    def estimate_robot_states(self) -> list[dict[str, float]]:
        raise NotImplementedError("Implement visual tracking here.")

