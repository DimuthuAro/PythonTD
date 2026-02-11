import math

from numpy import tile
import pygame as pg
from config import *
from ecs import DirectionComponent, Entity, HealthComponent, EnemyComponent
from sprite_loader import SpriteLoader
from system import System
from tower_system import TOWER_TYPES

class RenderSystem(System):
    def __init__(self, state_data) -> None:
        super().__init__(state_data)
        self.sprite_loader = SpriteLoader()
        
    def render(self, surface: pg.Surface) -> None:
        """Render all entities onto the given surface."""
        self._render_entities(surface)
        self._render_selected_tower(surface)
        self._render_health_bars(surface)
        
    def _render_health_bars(self, surface: pg.Surface) -> None:
        """Render health bars above enemies."""
        for entity in self.state_data.entity_list.values():
            if entity.has_component(EnemyComponent) and entity.has_component(HealthComponent):
                x, y = self.get_position(entity)
                width, height = self.get_size(entity)
                health = self.get_health(entity)
                max_health = self.get_max_health(entity) + 1e-5  # Avoid division by zero
                health_ratio = health / max_health 
                bar_width = int(width * health_ratio)
                bar_height = 5
                pg.draw.rect(surface, (255, 0, 0), pg.Rect(x, y - bar_height - 2, width, bar_height))  # Background
                pg.draw.rect(surface, (0, 255, 0), pg.Rect(x, y - bar_height - 2, bar_width, bar_height))  # Health

        
    def _render_selected_tower(self, surface: pg.Surface) -> None:
        selected_type = self.state_data.selected_tower_type
        
        if selected_type is None:
            return

        """ Render tower near mouse"""
        mouse_pos = pg.mouse.get_pos()
        sprite_name: str = TOWER_TYPES.get(selected_type, TOWER_TYPES["basic"])["sprite"]
        sprite = self.sprite_loader.get_sprite(sprite_name)
        if sprite:
            sprite = pg.transform.scale(sprite, (TILE_SIZE//2, TILE_SIZE//2))
            surface.blit(sprite, (mouse_pos[0] + 15, mouse_pos[1] + 15, TILE_SIZE//2, TILE_SIZE//2))  # Offset to avoid cursor overlap
    
        
        """Render the tower being placed at the mouse position."""

        hovered = self.state_data.hovered_tile
        if selected_type is not None and hovered is not None:

            
            config = TOWER_TYPES.get(selected_type, TOWER_TYPES["basic"])
            grid_x, grid_y = hovered
            x = grid_x * TILE_SIZE + TILE_SIZE // 4
            y = grid_y * TILE_SIZE + TILE_SIZE // 4
            width = TILE_SIZE // 2
            height = TILE_SIZE // 2
            
            # Semi-transparent tower representation
            transparent_surface = pg.Surface((width, height), pg.SRCALPHA)
            color = config["color"] + (150,)  # Add alpha for transparency
            pg.draw.rect(transparent_surface, color, pg.Rect(0, 0, width, height))
            surface.blit(transparent_surface, (x, y))
        
    def _render_entities(self, surface: pg.Surface) -> None:
        # Sort entities by PlaneIndexComponent if exists
        planes: dict[int, list[Entity]] = {}
        no_plane_indexed: list[Entity] = []
        
        for entity in self.state_data.entity_list.values():
            plane_index: int | None = self.get_plane_index(entity)
            if plane_index is None:
                no_plane_indexed.append(entity)
            else:
                if plane_index not in planes:
                    planes[plane_index] = []    
                planes[plane_index].append(entity)
                
        # Add no_plane_indexed entities at the start of planes dict 
        if no_plane_indexed:
            planes[-1] = no_plane_indexed # in python 3.7+ dicts maintain insertion order
             
        for plane in sorted(planes.keys()):
            for entity in planes[plane]:
                sprite = self.get_sprite(entity)
                is_sprite_image = isinstance(sprite, pg.Surface)
                x, y = self.get_position(entity)
                width, height = self.get_size(entity)
                sprite_rect = pg.Rect(x, y, width, height)
                tile_type = self.get_tile_type(entity, safely=True)
                grid_x, gird_y = x // TILE_SIZE, y // TILE_SIZE
                highlight_color = (0, 0, 0)
                sprite_border_width = self.get_sprite_border_width(entity, safely=True)
                sprite_border_color = self.get_sprite_border_color(entity, safely=True)
                direction = self.get_enemy_direction(entity) if entity.has_component(DirectionComponent) else 0.0
                
                            
                if is_sprite_image:
                    self._render_sprite(surface, sprite, x, y, direction)
                else:
                    self._render_shape_and_color(surface, sprite, sprite_rect)
                    
                if not is_sprite_image and sprite_border_width is not None and sprite_border_color is not None:
                    self._render_border(surface, sprite, sprite_border_width, sprite_border_color, sprite_rect)
                    
                if self.state_data.hovered_tile == (grid_x, gird_y):
                    highlight_color = (255, 0, 0)
                                   
                if tile_type is not None and self.state_data.show_tile_ids:
                    self._render_tile_type_ids(surface, entity, sprite_rect)
                    
                if entity.has_component(DirectionComponent):
                    self._render_entity_direction(surface, entity, sprite_rect)
    
    def _render_tile_type_ids(self, surface: pg.Surface, entity: Entity, entity_rect: pg.Rect) -> None:
        tile_type = self.get_tile_type(entity, safely=True)
        if tile_type is not None and self.state_data.show_tile_ids:
            font = pg.font.SysFont(None, 24)
            text_surface = font.render(str(tile_type), True, (0, 0, 0))
            surface.blit(text_surface, (entity_rect.x + 5, entity_rect.y + 5))
 
    def _render_entity_direction(self, surface: pg.Surface, entity: Entity, entity_rect: pg.Rect) -> None:
        direction = self.get_enemy_direction(entity)
        if direction is None:
            direction = 0.0
        # Draw a Arrow indicating direction
        self.render_arrow(surface, entity_rect.x, entity_rect.y, entity_rect.width, entity_rect.height, direction)
    
    def _render_sprite(self, surface: pg.Surface, sprite: pg.Surface, x: float, y: float, direction: float) -> None:
        # Rotate sprite based on direction
        sprite = pg.transform.scale_by(sprite, 0.5)  # Scale up for better visibility
        sprite = pg.transform.rotate(sprite, -direction + 90)  # Adjust rotation to match direction
        surface.blit(sprite, (x, y))
        
        
    def _render_shape_and_color(self, surface: pg.Surface, sprite, sprite_rect: pg.Rect) -> None:
        if sprite[0] == "rectangle":
            pg.draw.rect(surface, sprite[1], sprite_rect)
        elif sprite[0] == "circle":
            center = (int(sprite_rect.x + sprite_rect.width / 2), int(sprite_rect.y + sprite_rect.height / 2))
            radius = int(min(sprite_rect.width, sprite_rect.height) / 2)
            pg.draw.circle(surface, sprite[1], center, radius)
        # Add more shapes as needed
        
    def _render_border(self, surface: pg.Surface, sprite: tuple[str, tuple[int, int, int]], 
                       sprite_border: int, sprite_color: tuple[int, int, int], sprite_rect: pg.Rect) -> None:
        sprite_shape = sprite[0]
        if sprite_shape == "rectangle":
            pg.draw.rect(surface, sprite_color, sprite_rect, sprite_border)
        elif sprite_shape == "circle":
            center = (int(sprite_rect.x + sprite_rect.width / 2), int(sprite_rect.y + sprite_rect.height / 2))
            radius = int(min(sprite_rect.width, sprite_rect.height) / 2)
            pg.draw.circle(surface, sprite_color, center, radius, sprite_border)
                    
    def render_arrow(self, surface: pg.Surface, x: float, y: float, width: float, height: float, angle: float) -> None:
        """Draw an arrow indicating direction."""
        arrow_length = min(width, height) / 2
        end_x = x + width / 2 + arrow_length * math.cos(math.radians(angle))
        end_y = y + height / 2 + arrow_length * math.sin(math.radians(angle))
        pg.draw.line(surface, (0, 0, 0), (x + width / 2, y + height / 2), (end_x, end_y), 2)