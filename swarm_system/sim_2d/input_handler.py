"""Pygame input adapter for the 2D swarm frontend."""

from __future__ import annotations

import pygame

from swarm_system.behaviors.formation import FormationManager
from swarm_system.core.swarm import Swarm
from swarm_system.core.utils import Vector


class InputHandler:
    EDIT_NONE = "none"
    EDIT_ADD_OBSTACLE = "add_obstacle"
    EDIT_ERASE_OBSTACLE = "erase_obstacle"

    def __init__(self, swarm: Swarm) -> None:
        self.swarm = swarm
        self.is_drawing_shape = False
        self.draw_input_points: list[Vector] = []
        self.edit_mode = self.EDIT_NONE

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.QUIT:
            return False

        if self._handle_obstacle_edit_event(event):
            return True

        if self.swarm.formation.active_shape.mode == FormationManager.MODE_DRAWN:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.is_drawing_shape = True
                self.draw_input_points = [Vector(*event.pos)]
                return True

            if event.type == pygame.MOUSEMOTION and self.is_drawing_shape:
                self._append_draw_point(event.pos)
                return True

            if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.is_drawing_shape:
                self.is_drawing_shape = False
                self._finalize_drawn_shape()
                return True

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.swarm.assign_target(Vector(*event.pos))
            return True

        if event.type != pygame.KEYDOWN:
            return True

        if event.key == pygame.K_ESCAPE:
            return False
        if event.key == pygame.K_SPACE:
            self.swarm.paused = not self.swarm.paused
        elif event.key == pygame.K_r:
            self.reset()
        elif event.key == pygame.K_m:
            self.swarm.follow_cursor_mode = not self.swarm.follow_cursor_mode
        elif event.key == pygame.K_d:
            self.swarm.show_target_lines = not self.swarm.show_target_lines
        elif event.key == pygame.K_o:
            self._set_edit_mode(self.EDIT_ADD_OBSTACLE)
        elif event.key == pygame.K_e:
            self._set_edit_mode(self.EDIT_ERASE_OBSTACLE)
        elif event.key == pygame.K_n:
            self._set_edit_mode(self.EDIT_NONE)
        elif event.key == pygame.K_0:
            self._exit_drawn_shape_mode()
            self.swarm.clear_shape()
        elif event.key == pygame.K_1:
            self._exit_drawn_shape_mode()
            self._activate_shape(FormationManager.MODE_CIRCLE)
        elif event.key == pygame.K_2:
            self._exit_drawn_shape_mode()
            self._activate_shape(FormationManager.MODE_LINE)
        elif event.key == pygame.K_3:
            self._activate_drawn_shape_mode()

        return True

    def reset(self) -> None:
        self.is_drawing_shape = False
        self.draw_input_points = []
        self.edit_mode = self.EDIT_NONE
        self.swarm.reset()

    def update_follow_target(self) -> None:
        if self.swarm.follow_cursor_mode and self.swarm.formation.active_shape.mode != FormationManager.MODE_DRAWN:
            self.swarm.update_follow_target(Vector(*pygame.mouse.get_pos()))
        elif not self.swarm.is_shape_mode:
            self.swarm.update_follow_target(self.swarm.target)

    def _handle_obstacle_edit_event(self, event: pygame.event.Event) -> bool:
        if self.edit_mode == self.EDIT_NONE:
            return False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            position = Vector(*event.pos)
            if self.edit_mode == self.EDIT_ADD_OBSTACLE:
                self.swarm.add_obstacle(position)
            elif self.edit_mode == self.EDIT_ERASE_OBSTACLE:
                self.swarm.erase_obstacle(position)
            return True

        return False

    def _set_edit_mode(self, mode: str) -> None:
        self.edit_mode = mode
        if mode != self.EDIT_NONE:
            self.swarm.follow_cursor_mode = False
            self.is_drawing_shape = False
            self.draw_input_points = []

    def _activate_shape(self, mode: str) -> None:
        self._set_edit_mode(self.EDIT_NONE)
        self.swarm.activate_shape(mode)

    def _activate_drawn_shape_mode(self) -> None:
        self._set_edit_mode(self.EDIT_NONE)
        self.swarm.activate_drawn_shape()
        self.is_drawing_shape = False
        self.draw_input_points = []

    def _exit_drawn_shape_mode(self) -> None:
        self.is_drawing_shape = False
        self.draw_input_points = []

    def _append_draw_point(self, position: tuple[int, int]) -> None:
        point = Vector(*position)
        if not self.draw_input_points:
            self.draw_input_points.append(point)
            return

        if point.distance_to(self.draw_input_points[-1]) < self.swarm.config.draw_input_min_spacing:
            return

        self.draw_input_points.append(point)
        if len(self.draw_input_points) >= 2:
            self.swarm.set_drawn_shape(self.draw_input_points, preserve_assignments=True)

    def _finalize_drawn_shape(self) -> None:
        if len(self.draw_input_points) >= 2:
            self.swarm.set_drawn_shape(self.draw_input_points, preserve_assignments=True)
        self.draw_input_points = []

