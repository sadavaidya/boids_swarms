"""Shared message formats for simulation-to-hardware communication."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class SwarmCommandMessage:
    commands: list[dict[str, float | tuple[float, ...] | int]] = field(default_factory=list)

