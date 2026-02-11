import pygame as pg
from config import *
from typing import TYPE_CHECKING, cast
from ecs import *

if TYPE_CHECKING:
    from state_manager import StateManager
    from ecs import Entity
    
class StateData:
    def __init__(self, state_manager: "StateManager") -> None:
        self.state_manager = state_manager
        self.int_dict: dict[str, int] = {}
        self.float_dict: dict[str, float] = {}
        self.entity_list: dict[int, "Entity"] = {}
        self.map_data: list[list[dict[str, int]]] = [[{'type_id': 0} for _ in range(MAP_WIDTH)] for _ in range(MAP_HEIGHT)]
        self.main_surface: pg.Surface = pg.Surface((GAME_WIDTH, GAME_HEIGHT))
        self.is_map_generated: bool = False
        self.hovered_tile: tuple[int, int] | None = None
        self.selected_tile: tuple[int, int] | None = None
        self.show_tile_ids: bool = False
        self.selected_tile_entity: Entity | None = None
        
        #Toolbar System
        self.tools = []
        self.selected_tool: int | None = None

        
        # Tower Defense Game State
        self.gold: int = 200  # Starting gold
        self.gems: int = 0  # Starting gems
        self.lives: int = 20  # Starting lives
        self.selected_tower_type: str | None = None  # Currently selected tower type for placement
        self.game_over: bool = False
        self.game_won: bool = False
        self.game_paused: bool = False
        self.game_speed: float = 1.0  # 1.0 = normal, 2.0 = fast
        
        self.path_cache: list[tuple[float, float]] = [] # Cached path for enemies to follow
        
        
    def reset_game(self) -> None:
        """Reset game state for a new game."""
        self.gold = 200
        self.lives = 20
        self.game_over = False
        self.game_won = False
        self.game_paused = False
        self.game_speed = 1.0
        self.selected_tower_type = None
        
        # Remove all non-tile entities (towers, enemies, projectiles)
        tiles_to_keep = {}
        for eid, entity in self.entity_list.items():
            if entity.has_component(TileComponent):
                tiles_to_keep[eid] = entity
        self.entity_list = tiles_to_keep
        
    def set_map_tile(self, x: int, y: int, tile_data: int) -> None:
        self.map_data[y][x]['type_id'] = tile_data

    def get_map_tile_id(self, x: int, y: int) -> int:
        return self.map_data[y][x]['type_id']
    
        
    def print_entity_list(self) -> None:
        entity_ids = [entit.id for entit in self.entity_list.values()]
        entity_names = [entit.name for entit in self.entity_list.values()]  
        entity_objects = [entit for entit in self.entity_list.values()]
        
        for id, name, obj in zip(entity_ids, entity_names, entity_objects):
            print(f"Entity ID: {id}, Name: {name}, Object: {obj}")
            
    def get_tile_entity_by_index(self, tile_index: int) -> Entity | None:
        for entity in self.entity_list.values():
            try:
                tile_component = cast(TileComponent, entity.get_component(TileComponent))
                if not tile_component:
                    continue
                tile_id = tile_component.tile_id
                if tile_id is not None and tile_id == tile_index: 
                    return entity
            except Exception:
                continue
        return None