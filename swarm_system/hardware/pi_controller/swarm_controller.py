"""Placeholder Pi-side controller that would bridge vision, swarm core, and comms."""

from __future__ import annotations

from swarm_system.communication.protocol import SwarmCommandMessage
from swarm_system.core.config import CONFIG
from swarm_system.core.swarm import Swarm
from swarm_system.hardware.pi_controller.communication import PiCommunication


class PiSwarmController:
    def __init__(self) -> None:
        self.swarm = Swarm(CONFIG)
        self.communication = PiCommunication()

    def run(self) -> None:
        commands = self.swarm.compute_control_commands()
        self.communication.send(SwarmCommandMessage(commands=commands))

