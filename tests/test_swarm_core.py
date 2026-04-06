from swarm_system.core.config import SimulationConfig
from swarm_system.core.swarm import Swarm
from swarm_system.core.utils import Vector


def test_swarm_exposes_control_commands() -> None:
    config = SimulationConfig(num_boids=4)
    swarm = Swarm(config)
    swarm.assign_target(Vector(200.0, 200.0))
    swarm.update()

    commands = swarm.compute_control_commands()
    assert len(commands) == 4
    assert all("velocity" in command for command in commands)
