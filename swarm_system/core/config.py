"""Centralized configuration for simulation, behaviors, rendering, and hardware outputs."""

from __future__ import annotations

from dataclasses import dataclass, field

from .utils import Bounds, Obstacle, Vector


@dataclass(slots=True)
class SimulationConfig:
    """Framework-wide configuration object."""

    dimensions: int = 2
    bounds: Bounds = field(default_factory=lambda: Bounds((1000.0, 700.0)))
    fps: int = 60
    window_title: str = "Swarm Robotics Framework | 2D Simulation"

    num_boids: int = 20
    boid_radius: int = 6
    max_speed: float = 2.2
    max_force: float = 0.09
    velocity_damping: float = 0.95
    near_target_damping: float = 0.72
    stop_speed_threshold: float = 0.05
    wall_bounce_damping: float = 0.9

    perception_radius: float = 70.0
    separation_radius: float = 30.0
    obstacle_avoid_radius: float = 30.0
    wall_margin: float = 35.0

    separation_weight: float = 2.7
    alignment_weight: float = 1.6
    cohesion_weight: float = 0.55
    target_weight: float = 3.2
    obstacle_weight: float = 6.0
    wall_weight: float = 0.8
    near_target_alignment_scale: float = 0.15
    near_target_cohesion_scale: float = 0.15

    arrival_radius: float = 95.0
    stop_radius: float = 18.0

    circle_shape_radius: float = 110.0
    line_shape_length: float = 260.0
    draw_input_min_spacing: float = 10.0
    drawn_shape_width: int = 3

    custom_obstacle_radius: float = 34.0
    obstacle_erase_radius: float = 40.0
    obstacle_preview_width: int = 2

    background_color: tuple[int, int, int] = (18, 24, 38)
    boid_color: tuple[int, int, int] = (230, 240, 255)
    info_text_color: tuple[int, int, int] = (220, 230, 240)
    obstacle_color: tuple[int, int, int] = (200, 90, 90)
    obstacle_border_color: tuple[int, int, int] = (255, 190, 190)
    target_color: tuple[int, int, int] = (255, 210, 90)
    debug_line_color: tuple[int, int, int] = (255, 210, 90)
    shape_target_color: tuple[int, int, int] = (110, 220, 170)
    drawn_shape_color: tuple[int, int, int] = (110, 220, 170)
    obstacle_add_color: tuple[int, int, int] = (220, 120, 120)
    obstacle_erase_color: tuple[int, int, int] = (120, 220, 220)

    show_target_lines_default: bool = False
    follow_mode_default: bool = False
    log_level: str = "INFO"

    obstacles: list[Obstacle] = field(
        default_factory=lambda: [
            Obstacle(center=Vector(300.0, 220.0), radius=45.0),
            Obstacle(center=Vector(700.0, 420.0), radius=60.0),
            Obstacle(center=Vector(520.0, 560.0), radius=35.0),
        ]
    )

    @property
    def width(self) -> int:
        return int(self.bounds.width)

    @property
    def height(self) -> int:
        return int(self.bounds.height)


CONFIG = SimulationConfig()
