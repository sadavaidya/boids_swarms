"""Pygame renderer and basic renderer interface."""

from __future__ import annotations

from abc import ABC, abstractmethod

import pygame

from swarm_system.behaviors.formation import FormationManager
from swarm_system.core.config import SimulationConfig
from swarm_system.core.swarm import Swarm
from swarm_system.core.utils import Vector
from swarm_system.sim_2d.input_handler import InputHandler


class RendererBase(ABC):
    @abstractmethod
    def draw(self, swarm: Swarm, input_handler: InputHandler) -> None:
        """Render one frame."""


class PygameRenderer(RendererBase):
    def __init__(self, config: SimulationConfig, surface: pygame.Surface, font: pygame.font.Font) -> None:
        self.config = config
        self.surface = surface
        self.font = font

    def draw(self, swarm: Swarm, input_handler: InputHandler) -> None:
        self.surface.fill(self.config.background_color)
        self._draw_obstacles(swarm)
        self._draw_targets(swarm, input_handler)
        self._draw_edit_preview(input_handler)

        for boid in swarm.boids:
            pygame.draw.circle(self.surface, self.config.boid_color, boid.position.to_tuple()[:2], boid.radius)

        self._draw_info_panel(swarm, input_handler)

    def _draw_obstacles(self, swarm: Swarm) -> None:
        for obstacle in swarm.obstacles:
            center = (int(obstacle.center.x), int(obstacle.center.y))
            radius = int(obstacle.radius)
            pygame.draw.circle(self.surface, self.config.obstacle_color, center, radius)
            pygame.draw.circle(self.surface, self.config.obstacle_border_color, center, radius, 2)

    def _draw_targets(self, swarm: Swarm, input_handler: InputHandler) -> None:
        if swarm.formation.active_shape.mode == FormationManager.MODE_DRAWN:
            path = input_handler.draw_input_points or swarm.formation.drawn_path
            if len(path) >= 2:
                pygame.draw.lines(
                    self.surface,
                    self.config.drawn_shape_color,
                    False,
                    [point.to_tuple()[:2] for point in path],
                    self.config.drawn_shape_width,
                )
        elif swarm.is_shape_mode:
            for target in swarm.formation.current_targets:
                pygame.draw.circle(self.surface, self.config.shape_target_color, target.to_tuple()[:2], 4)
        elif swarm.target is not None:
            pygame.draw.circle(self.surface, self.config.target_color, swarm.target.to_tuple()[:2], 8)
            pygame.draw.circle(self.surface, self.config.target_color, swarm.target.to_tuple()[:2], 18, 1)

        if swarm.show_target_lines:
            for boid in swarm.boids:
                if boid.target_position is not None:
                    pygame.draw.line(
                        self.surface,
                        self.config.debug_line_color,
                        boid.position.to_tuple()[:2],
                        boid.target_position.to_tuple()[:2],
                        1,
                    )

    def _draw_edit_preview(self, input_handler: InputHandler) -> None:
        if input_handler.edit_mode == InputHandler.EDIT_NONE:
            return

        mouse_position = Vector(*pygame.mouse.get_pos())
        if input_handler.edit_mode == InputHandler.EDIT_ADD_OBSTACLE:
            pygame.draw.circle(
                self.surface,
                self.config.obstacle_add_color,
                mouse_position.to_tuple()[:2],
                int(self.config.custom_obstacle_radius),
                self.config.obstacle_preview_width,
            )
        elif input_handler.edit_mode == InputHandler.EDIT_ERASE_OBSTACLE:
            pygame.draw.circle(
                self.surface,
                self.config.obstacle_erase_color,
                mouse_position.to_tuple()[:2],
                int(self.config.obstacle_erase_radius),
                self.config.obstacle_preview_width,
            )

    def _draw_info_panel(self, swarm: Swarm, input_handler: InputHandler) -> None:
        lines = [
            f"Boids: {len(swarm.boids)}",
            f"Mode: {self._format_mode(swarm)}",
            f"Obstacle edit: {self._format_edit_mode(input_handler)}",
            f"Target: {self._format_target(swarm.target)}",
            f"Follow cursor (M): {'On' if swarm.follow_cursor_mode else 'Off'}",
            f"Debug target lines (D): {'On' if swarm.show_target_lines else 'Off'}",
            f"Paused (Space): {'Yes' if swarm.paused else 'No'}",
            "Left click: target, draw shape, or edit obstacle",
            "0: single | 1: circle | 2: line | 3: drawn",
            "O: add obstacle | E: erase obstacle | N: normal input",
            "R: reset swarm",
            "Esc: quit",
        ]

        x = 12
        y = 12
        for line in lines:
            text = self.font.render(line, True, self.config.info_text_color)
            self.surface.blit(text, (x, y))
            y += text.get_height() + 4

    def _format_mode(self, swarm: Swarm) -> str:
        if swarm.formation.active_shape.mode == FormationManager.MODE_CIRCLE:
            return "Circle formation"
        if swarm.formation.active_shape.mode == FormationManager.MODE_LINE:
            return "Line formation"
        if swarm.formation.active_shape.mode == FormationManager.MODE_DRAWN:
            return "Drawn formation"
        return "Single target"

    def _format_edit_mode(self, input_handler: InputHandler) -> str:
        if input_handler.edit_mode == InputHandler.EDIT_ADD_OBSTACLE:
            return "Add"
        if input_handler.edit_mode == InputHandler.EDIT_ERASE_OBSTACLE:
            return "Erase"
        return "Normal"

    def _format_target(self, target: Vector | None) -> str:
        if target is None:
            return "None"
        return f"({int(target.x)}, {int(target.y)})"

