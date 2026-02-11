from system import System
import pygame as pg
from ecs import Entity
from config import *


class InputSystem(System):
    """Handles user input events for the level editor."""

    def __init__(self, state_data) -> None:
        super().__init__(state_data)
        self.hovered_entity: Entity | None = None
        self.game_boundary = pg.Rect(0, 0, GAME_WIDTH, GAME_HEIGHT)

    def handle_event(self, event: pg.event.Event) -> None:
        """Process input events."""
        if event.type == pg.MOUSEMOTION:
            self._update_hover(event.pos)

    def _update_hover(self, mouse_pos: tuple[int, int]) -> None:
        """Update the hovered tile based on mouse position."""
        if not self.game_boundary.collidepoint(mouse_pos):
            self.state_data.hovered_tile = None
            self.hovered_entity = None
            return

        tile_x = int(mouse_pos[0] // TILE_SIZE)
        tile_y = int(mouse_pos[1] // TILE_SIZE)
        self.state_data.hovered_tile = (tile_x, tile_y)