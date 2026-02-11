import math
from re import S
import pygame as pg
from ecs import DirectionComponent, Entity, PositionComponent, SizeComponent, SpriteBorderComponent, SpriteComponent, PlaneIndexComponent
from ecs import TowerComponent, ProjectileComponent, VelocityComponent, EnemyComponent
from sprite_loader import SpriteLoader
from system import System
from state_data import StateData
from config import TILE_SIZE

# Tower type configurations
TOWER_TYPES = {
    "basic": {
        "damage": 25.0,
        "range": 120.0,
        "fire_rate": 1.0,
        "cost": (50,0),
        "sprite": "tower_basic", # Sprite name to load
        "color": (50, 150, 200),  # Blue
        "name": "Basic Tower"
    },
    "sniper": {
        "damage": 80.0,
        "range": 200.0,
        "fire_rate": 0.5,
        "cost": (0,50),
        "sprite": "tower_sniper",
        "color": (100, 50, 150),  # Purple
        "name": "Sniper Tower"
    },
    "rapid": {
        "damage": 10.0,
        "range": 100.0,
        "fire_rate": 4.0,
        "cost": (75,0),
        "sprite": "tower_rapid",
        "color": (200, 150, 50),  # Orange
        "name": "Rapid Tower"
    },
    "splash": {
        "damage": 40.0,
        "range": 80.0,
        "fire_rate": 0.8,
        "cost": (125, 0),
        "sprite": "tower_splash",
        "color": (200, 50, 50),  # Red
        "name": "Splash Tower"
    }
}

class TowerSystem(System):
    def __init__(self, state_data: StateData) -> None:
        super().__init__(state_data)
        self.tower_count = 0
        self.sprite_loader = SpriteLoader()
        
    def update(self, dt: float) -> None:
        """Update all towers: find targets and fire projectiles."""
        towers = [e for e in self.state_data.entity_list.values() if e.has_component(TowerComponent)]
        enemies = [e for e in self.state_data.entity_list.values() if e.has_component(EnemyComponent)]

        for tower in towers:
            tower_comp = tower.get_component(TowerComponent)
            pos = tower.get_component(PositionComponent)
            size = tower.get_component(SizeComponent)
            
            tower_x = pos.x + size.width / 2
            tower_y = pos.y + size.height / 2

            # Update cooldown
            tower_comp.fire_cooldown = max(0, tower_comp.fire_cooldown - dt)

            # Find closest enemy in range
            target = self._find_target(tower_x, tower_y, tower_comp.range, enemies)
            
            if target and tower_comp.fire_cooldown <= 0:
                # Fire at target
                color = TOWER_TYPES.get(tower_comp.tower_type, TOWER_TYPES["basic"])["color"]
                self._fire_projectile(tower, target, tower_comp.damage, color)
                tower_comp.fire_cooldown = 1.0 / tower_comp.fire_rate

    def _sell_tower(self, mouse_pos: tuple[int, int]) -> None:
        """Sell the tower at the given position."""
        for entity in self.state_data.entity_list.values():
            if entity.has_component(TowerComponent):
                pos = entity.get_component(PositionComponent)
                size = entity.get_component(SizeComponent)
                tower_rect = pg.Rect(pos.x, pos.y, size.width, size.height)
                if tower_rect.collidepoint(mouse_pos):
                    tower_comp = entity.get_component(TowerComponent)
                    self.state_data.gold += tower_comp.cost // 2  # Refund half cost
                    self.state_data.entity_list.pop(entity.id)  # Remove tower
                    break

    def _find_target(self, tx: float, ty: float, range: float, enemies: list) -> Entity | None:
        """Find the closest enemy within range, prioritizing enemies furthest along path."""
        best_target = None
        best_progress = -1  # Track path progress

        for enemy in enemies:
            try:
                pos = enemy.get_component(PositionComponent)
                size = enemy.get_component(SizeComponent)
                ec = enemy.get_component(EnemyComponent)
            except ValueError:
                continue

            ex = pos.x + size.width / 2
            ey = pos.y + size.height / 2
            dist = math.hypot(ex - tx, ey - ty)

            if dist <= range:
                # Prefer enemy that is furthest along path
                progress = ec.target_index
                if progress > best_progress:
                    best_progress = progress
                    best_target = enemy

        return best_target

    def _fire_projectile(self, tower: Entity, target: Entity, damage: float, color: tuple[int, int, int]) -> None:
        """Create a projectile aimed at the target."""
        tx, ty = self.get_position(tower)   
        self.tower_count += 1
        proj = Entity(f"Projectile_{self.tower_count}")
        proj.add_component(PositionComponent(tx, ty))
        proj.add_component(VelocityComponent(0, 0))
        proj.add_component(SizeComponent(8, 8))
        sprite_component = SpriteComponent()
        sprite_component.shape = "circle"
        sprite_component.color = color
        proj.add_component(sprite_component)
        proj.add_component(PlaneIndexComponent(3))  # Above everything
        proj.add_component(ProjectileComponent(target.id, damage, speed=350.0))
        projectile_direction = math.degrees(math.atan2(
            self.get_position(target)[1] - ty,
            self.get_position(target)[0] - tx
        )) + 90
        self.set_enemy_direction(tower, projectile_direction)
        self.state_data.entity_list[proj.id] = proj
        
    def create_tower(self, grid_x: int, grid_y: int, tower_type: str = "basic") -> Entity | None:
        """Create a tower at the given grid position."""       
        
        # Check if valid placement (not on road or water)
        if not self._can_place_tower(grid_x, grid_y):
            return None

        # Check if tower already exists at this position
        for entity in self.state_data.entity_list.values():
            if entity.has_component(TowerComponent):
                pos = entity.get_component(PositionComponent)
                if int(pos.x // TILE_SIZE) == grid_x and int(pos.y // TILE_SIZE) == grid_y:
                    return None  # Already a tower here

        config = TOWER_TYPES.get(tower_type, TOWER_TYPES["basic"])
        
        tower_sprites = {
            "basic": self.sprite_loader.get_sprite("tower_basic"),
            "sniper": self.sprite_loader.get_sprite("tower_sniper"),
            "rapid": self.sprite_loader.get_sprite("tower_rapid"),
            "splash": self.sprite_loader.get_sprite("tower_splash")
        }
        
        self.tower_count += 1
        tower = Entity(f"Tower_{self.tower_count}")
        
        # Center tower on tile
        x = grid_x * TILE_SIZE + TILE_SIZE // 4
        y = grid_y * TILE_SIZE + TILE_SIZE // 4
        
        tower.add_component(PositionComponent(x, y))
        tower.add_component(SizeComponent(TILE_SIZE // 2, TILE_SIZE // 2))
        sprite_component = SpriteComponent()
        sprite = tower_sprites.get(tower_type, tower_sprites["basic"])
        sprite = pg.transform.rotate(sprite, -90)  # Rotate to face up
        sprite_component.sprite = sprite
        tower.add_component(sprite_component)
        tower.add_component(SpriteBorderComponent((0, 0, 0), 4))  # Add border for visibility
        tower.add_component(PlaneIndexComponent(1))  # Above tiles, below projectiles
        tower.add_component(TowerComponent(
            tower_type=tower_type,
            damage=config["damage"],
            range=config["range"],
            fire_rate=config["fire_rate"],
            cost=config["cost"]
        ))
        tower.add_component(DirectionComponent(0))  # Default direction
        
        self.state_data.entity_list[tower.id] = tower
        return tower

    def _can_place_tower(self, grid_x: int, grid_y: int) -> bool:
        """Check if a tower can be placed at this grid position."""
        from config import MAP_WIDTH, MAP_HEIGHT
        
        if grid_x < 0 or grid_x >= MAP_WIDTH or grid_y < 0 or grid_y >= MAP_HEIGHT:
            return False
            
        tile_type = self.state_data.get_map_tile_id(grid_x, grid_y)
        
        # Can't place on road (2) or water (1) or path (3)
        if tile_type in [1, 2, 3]:
            return False
            
        return True

    def get_tower_cost(self, tower_type: str) -> tuple[int, int]:
        """Get the cost of a tower type."""
        return TOWER_TYPES.get(tower_type, TOWER_TYPES["basic"])["cost"]

    def render_tower_ranges(self, surface: pg.Surface) -> None:
        """Render range circles for selected tower or hovered tower placement."""
        selected_type = getattr(self.state_data, 'selected_tower_type', None)
        hovered = self.state_data.hovered_tile
        
        if selected_type and hovered:
            config = TOWER_TYPES.get(selected_type, TOWER_TYPES["basic"])
            cx = hovered[0] * TILE_SIZE + TILE_SIZE // 2
            cy = hovered[1] * TILE_SIZE + TILE_SIZE // 2
            
            # Draw semi-transparent range circle
            range_surface = pg.Surface((int(config["range"] * 2), int(config["range"] * 2)), pg.SRCALPHA)
            pg.draw.circle(range_surface, (100, 100, 255, 50), 
                          (int(config["range"]), int(config["range"])), int(config["range"]))
            pg.draw.circle(range_surface, (100, 100, 255, 100), 
                          (int(config["range"]), int(config["range"])), int(config["range"]), 2)
            surface.blit(range_surface, (cx - config["range"], cy - config["range"]))
