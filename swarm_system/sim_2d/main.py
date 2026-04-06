"""Entry point for the 2D pygame swarm simulation."""

from __future__ import annotations

import logging

import pygame

from swarm_system.core.config import CONFIG
from swarm_system.core.swarm import Swarm
from swarm_system.sim_2d.input_handler import InputHandler
from swarm_system.sim_2d.renderer import PygameRenderer


def configure_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s | %(name)s | %(levelname)s | %(message)s",
    )


def main() -> None:
    configure_logging(CONFIG.log_level)
    pygame.init()
    pygame.display.set_caption(CONFIG.window_title)

    screen = pygame.display.set_mode((CONFIG.width, CONFIG.height))
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 18)

    swarm = Swarm(CONFIG)
    input_handler = InputHandler(swarm)
    renderer = PygameRenderer(CONFIG, screen, font)

    running = True
    while running:
        clock.tick(CONFIG.fps)

        for event in pygame.event.get():
            running = input_handler.handle_event(event)
            if not running:
                break

        input_handler.update_follow_target()
        swarm.update()
        renderer.draw(swarm, input_handler)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
