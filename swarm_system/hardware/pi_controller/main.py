"""Placeholder Raspberry Pi runtime for swarm execution."""

from __future__ import annotations

from swarm_system.hardware.pi_controller.swarm_controller import PiSwarmController


def main() -> None:
    controller = PiSwarmController()
    controller.run()


if __name__ == "__main__":
    main()

