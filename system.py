

from state_data import StateData
from typing import cast
import pygame as pg
from ecs import *
class System:  
    def __init__(self, state_data: "StateData") -> None:
        self.state_data = state_data
    def handle_event(self, event: pg.event.Event) -> None: ...
    def update(self, dt: float) -> None: ...    
    def render(self, surface: pg.Surface) -> None: ...
    
    def set_tile_type(self, entity: Entity, tile_type: int) -> None:
        tile_component = cast(TileComponent, entity.get_component(TileComponent))
        self.check_for_none(tile_component)
        tile_component.tile_type = tile_type
    
    def set_tile_color(self, entity: Entity, color: tuple[int, int, int]) -> None:
        sprite = cast(SpriteComponent, entity.get_component(SpriteComponent))
        self.check_for_none(sprite)
        sprite.color = color
    
    def check_for_none(self, component: Component | None) -> None:
        if not component:
            raise ValueError("None")



    def get_sprite(self, entity: Entity) -> tuple[str,tuple[int,int,int]] | pg.Surface:
        sprite = cast(SpriteComponent, entity.get_component(SpriteComponent))
        self.check_for_none(sprite)
        if sprite and sprite.sprite:
            return sprite.sprite
        return sprite.shape, sprite.color
    
    def get_position(self, entity: Entity) -> tuple[float, float]:
        position = cast(PositionComponent, entity.get_component(PositionComponent))
        self.check_for_none(position)
        return position.x, position.y
    
    def get_velocity(self, entity: Entity) -> tuple[float, float]:
        velocity = cast(VelocityComponent, entity.get_component(VelocityComponent))
        self.check_for_none(velocity)
        return velocity.vx, velocity.vy
    
    def get_size(self, entity: Entity) -> tuple[float, float]:
        size = cast(SizeComponent, entity.get_component(SizeComponent))
        self.check_for_none(size)
        return size.width, size.height

    def get_plane_index(self, entity: Entity) -> int | None:
        try:
            plane_index = cast(PlaneIndexComponent, entity.get_component(PlaneIndexComponent))
            self.check_for_none(plane_index)
            return plane_index.index
        except ValueError:
            return None
        
    def get_tile_type(self, entity: Entity, safely: bool = False) -> int | None:
        try:
            tile_component = cast(TileComponent, entity.get_component(TileComponent))
            self.check_for_none(tile_component)
            return tile_component.tile_type
        except ValueError:
            if safely:
                return None
            raise ValueError("TileComponent not found in entity")
        
    def get_tile_id(self, entity: Entity, safely: bool = False) -> int | None:
        try:
            tile_component = cast(TileComponent, entity.get_component(TileComponent))
            self.check_for_none(tile_component)
            return tile_component.tile_id
        except ValueError:
            if safely:
                return None
            raise ValueError("TileComponent not found in entity")
        
    def get_sprite_border_width(self, entity: Entity, safely: bool = False) ->  int | None:
        try:
            border_component = cast(SpriteBorderComponent, entity.get_component(SpriteBorderComponent))
            self.check_for_none(border_component)
            return border_component.width
        except ValueError:
            if safely:
                return None
            raise ValueError("SpriteBorderComponent not found in entity")
        
    def get_sprite_border_color(self, entity: Entity, safely: bool = False) ->  tuple[int,int,int] | None:
        try:
            border_component = cast(SpriteBorderComponent, entity.get_component(SpriteBorderComponent))
            self.check_for_none(border_component)
            return border_component.color
        except ValueError:
            if safely:
                return None
            raise ValueError("SpriteBorderComponent not found in entity")    
        
    def get_max_health(self, entity: Entity) -> float:
        try:
            health_component = cast(HealthComponent, entity.get_component(HealthComponent))
            self.check_for_none(health_component)
            return health_component.max_health
        except ValueError:
            raise ValueError("HealthComponent not found in entity")
        
    def set_max_health(self, entity: Entity, new_max_health: float) -> None:
        try:
            health_component = cast(HealthComponent, entity.get_component(HealthComponent))
            self.check_for_none(health_component)
            health_component.max_health = new_max_health
        except ValueError:
            raise ValueError("HealthComponent not found in entity")
        
    def get_health(self, entity: Entity) -> float:
        try:
            health_component = cast(HealthComponent, entity.get_component(HealthComponent))
            self.check_for_none(health_component)
            return health_component.health
        except ValueError:
            raise ValueError("HealthComponent not found in entity")
        
    def set_health(self, entity: Entity, new_health: float) -> None:
        try:
            health_component = cast(HealthComponent, entity.get_component(HealthComponent))
            self.check_for_none(health_component)
            health_component.health = new_health
        except ValueError:
            raise ValueError("HealthComponent not found in entity")
        
    def set_position(self, entity: Entity, position: tuple[float, float]):
        try:
            position_component = cast(PositionComponent, entity.get_component(PositionComponent))
            self.check_for_none(position_component)
            position_component.x, position_component.y = position
        except ValueError:
            raise ValueError("PositionComponent not found in entity")
        
    def get_enemy_reward(self, entity: Entity) -> int:
        try:
            enemy_component = cast(EnemyComponent, entity.get_component(EnemyComponent))
            self.check_for_none(enemy_component)
            return enemy_component.reward
        except ValueError:
            raise ValueError("EnemyComponent not found in entity")
        
    def set_enemy_reward(self, entity: Entity, reward: int) -> None:
        try:
            enemy_component = cast(EnemyComponent, entity.get_component(EnemyComponent))
            self.check_for_none(enemy_component)
            enemy_component.reward = reward
        except ValueError:
            raise ValueError("EnemyComponent not found in entity")
        
    def get_enemy_direction(self, entity: Entity) -> float:
        try:
            direction_component = cast(DirectionComponent, entity.get_component(DirectionComponent))
            self.check_for_none(direction_component)
            return direction_component.angle
        except ValueError:
            raise ValueError("DirectionComponent not found in entity")
        
    def set_enemy_direction(self, entity: Entity, angle: float) -> None:
        try:
            direction_component = cast(DirectionComponent, entity.get_component(DirectionComponent))
            self.check_for_none(direction_component)
            direction_component.angle = angle % 360
        except ValueError:
            raise ValueError("DirectionComponent not found in entity")
        
    def get_enemy_speed(self, entity: Entity) -> float:
        try:
            enemy_component = cast(EnemyComponent, entity.get_component(EnemyComponent))
            self.check_for_none(enemy_component)
            return enemy_component.speed
        except ValueError:
            raise ValueError("EnemyComponent not found in entity")
        
    def set_enemy_speed(self, entity: Entity, speed: float) -> None:
        try:
            enemy_component = cast(EnemyComponent, entity.get_component(EnemyComponent))
            self.check_for_none(enemy_component)
            enemy_component.speed = speed
        except ValueError:
            raise ValueError("EnemyComponent not found in entity")
        
    def get_enemy_spawn_time(self, entity: Entity) -> float | None:
        try:
            enemy_component = cast(EnemyComponent, entity.get_component(EnemyComponent))
            self.check_for_none(enemy_component)
            return enemy_component.spawn_time
        except ValueError:
            raise ValueError("EnemyComponent not found in entity")
        
    def set_enemy_spawn_time(self, entity: Entity, spawn_time: float) -> None:
        try:
            enemy_component = cast(EnemyComponent, entity.get_component(EnemyComponent))
            self.check_for_none(enemy_component)
            enemy_component.spawn_time = spawn_time
        except ValueError:
            raise ValueError("EnemyComponent not found in entity")