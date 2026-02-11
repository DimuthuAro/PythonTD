from ecs import Entity, PlaneIndexComponent, SizeComponent, SpriteBorderComponent, SpriteComponent, TileComponent, PositionComponent
from sprite_loader import SpriteLoader
from system import System
import random
from config import *    

class MapLoadingSystem(System):
    def __init__(self, state_data) -> None:
        super().__init__(state_data)
        self.sprite_loader = SpriteLoader()
        self.map_data: list[list[dict[str, int]]] = self.state_data.map_data
        self.generate_map() if self.state_data.is_map_generated == False else None

        
    def generate_map(self) -> None:
        """Generate a map with a winding path for tower defense."""
        # Create a path that winds through the map
        path_tiles = self._generate_path()
        
        for i in range(MAP_HEIGHT):
            for j in range(MAP_WIDTH):
                if (j, i) in path_tiles:
                    tile_type: int = 2  # Road
                else:
                    # Variety of terrain for aesthetics
                    rand = random.random()
                    if rand < 0.7:
                        tile_type = 0  # Grass
                    elif rand < 0.85:
                        tile_type = 8  # Forest
                    else:
                        tile_type = 0  # More grass
                        
                tile_index = i * MAP_WIDTH + j
                self.state_data.set_map_tile(j, i, tile_type)
                tile_entity = Entity()
                tile_entity.add_component(PositionComponent(j * TILE_SIZE, i * TILE_SIZE))
                tile_entity.add_component(SizeComponent(TILE_SIZE, TILE_SIZE))
                sprite_component = SpriteComponent()
                sprite: pg.Surface = self.sprite_loader.get_sprite("grass")
                if tile_type == 0: # Grass
                    sprite =  self.sprite_loader.get_sprite("grass")
                    sprite = pg.transform.scale(sprite, (TILE_SIZE*2, TILE_SIZE*2))
                    sprite_component.sprite = sprite
                elif tile_type == 2: # Road
                    sprite = self.sprite_loader.get_sprite("road")
                    sprite = pg.transform.scale(sprite, (TILE_SIZE*2, TILE_SIZE*2))
                    sprite_component.sprite = sprite
                else:
                    color = MAP_TILE_COLORS[tile_type]
                    shape = "rectangle"
                    sprite_component.color = color
                    sprite_component.shape = shape
                tile_entity.add_component(sprite_component)
                tile_entity.add_component(TileComponent(tile_type, tile_index))
                tile_entity.add_component(PlaneIndexComponent(0))
                self.state_data.entity_list[tile_entity.id] = tile_entity
                
        self.state_data.is_map_generated = True
        
    def _generate_path(self) -> set[tuple[int, int]]:
        """Generate a winding path from left edge to right edge."""
        path = set()
        
        # Start from left edge, middle-ish
        x = 0
        y = MAP_HEIGHT // 2
        
        # Define the path points for a winding path
        waypoints = [
            (0, 4),      # Start left
            (2, 4),
            (2, 2),
            (4, 2),
            (4, 6),
            (6, 6),
            (6, 3),
            (8, 3),
            (8, 5),
            (9, 5),      # End right edge
        ]
        
        # Connect waypoints with straight lines
        for i in range(len(waypoints) - 1):
            x1, y1 = waypoints[i]
            x2, y2 = waypoints[i + 1]
            
            # Add horizontal segment
            if x1 != x2:
                step = 1 if x2 > x1 else -1
                for x in range(x1, x2 + step, step):
                    if 0 <= x < MAP_WIDTH and 0 <= y1 < MAP_HEIGHT:
                        path.add((x, y1))
                        
            # Add vertical segment  
            if y1 != y2:
                step = 1 if y2 > y1 else -1
                for y in range(y1, y2 + step, step):
                    if 0 <= x2 < MAP_WIDTH and 0 <= y < MAP_HEIGHT:
                        path.add((x2, y))
                        
        return path

                
    
                
