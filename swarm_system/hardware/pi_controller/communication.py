"""Placeholder communication layer for Raspberry Pi to robot links."""

from __future__ import annotations

from swarm_system.communication.protocol import SwarmCommandMessage


class PiCommunication:
    def send(self, message: SwarmCommandMessage) -> None:
        raise NotImplementedError("Implement serial, UDP, or radio transport here.")

