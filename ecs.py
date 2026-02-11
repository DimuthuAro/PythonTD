from typing import TypeVar
import pygame as pg
T = TypeVar('T', bound='Component')

class Component:
    COMPONENT_REGISTRY: dict[str, type["Component"]] = {}
    def __init_subclass__(cls) -> None:
        super().__init_subclass__()
        cls.COMPONENT_REGISTRY[cls.__name__] = cls
        
class PositionComponent(Component):
    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y
        
class VelocityComponent(Component):
    def __init__(self, vx: float, vy: float) -> None:
        self.vx = vx
        self.vy = vy
        
        
class SizeComponent(Component):
    def __init__(self, width: float, height: float) -> None:
        self.width = width
        self.height = height
        
class SpriteComponent(Component):
    shape: str
    color: tuple[int, int, int]
    sprite: pg.Surface | None = None
    def __init__(self) -> None:
        self.shape = "rectangle"
        self.color = (127, 127, 127)    
        
class SpriteBorderComponent(Component):
    color: tuple[int, int, int]
    width: int
    
    def __init__(self, color: tuple[int, int, int], width: int) -> None:
        self.color = color
        self.width = width
            
class PlaneIndexComponent(Component):
    def __init__(self, index: int) -> None:
        self.index = index
        
class TileComponent(Component):
    def __init__(self, tile_type: int, tile_id: int) -> None:
        self.tile_type = tile_type
        self.tile_id = tile_id
        
class EnemyComponent(Component):
    def __init__(self, path: list[tuple[float, float]] | None = None, speed: float = 60.0, health: float = 100.0, max_health: float = 100.0, reward: int = 10, spawn_time: float | None = None) -> None:
        self.path: list[tuple[float, float]] = path or []
        self.target_index: int = 0
        self.speed: float = speed
        self.reward: int = reward  # Gold earned when killed
        self.spawn_time: float | None = spawn_time  # Timestamp when enemy was spawned
        
class RewardComponent(Component):
    def __init__(self, amount: int) -> None:
        self.amount = amount

class HealthComponent(Component):
    def __init__(self, health: float, max_health: float) -> None:
        self.health = health
        self.max_health = max_health

class TowerComponent(Component):
    def __init__(self, tower_type: str = "basic", damage: float = 25.0, range: float = 150.0, 
                 fire_rate: float = 1.0, cost: int = 50) -> None:
        self.tower_type: str = tower_type
        self.damage: float = damage
        self.range: float = range
        self.fire_rate: float = fire_rate  # Shots per second
        self.fire_cooldown: float = 0.0
        self.target_id: int | None = None
        self.cost: int = cost

class ProjectileComponent(Component):
    def __init__(self, target_id: int, damage: float = 25.0, speed: float = 300.0) -> None:
        self.target_id: int = target_id
        self.damage: float = damage
        self.speed: float = speed

class HealthBarComponent(Component):
    def __init__(self, offset_y: float = -10.0, width: float = 30.0, height: float = 4.0) -> None:
        self.offset_y: float = offset_y
        self.width: float = width
        self.height: float = height
        
class DirectionComponent(Component):
    # North = 0, East = 90, South = 180, West = 270
    def __init__(self, angle: float = 0.0) -> None:
        self.angle: float = angle % 360 # Normalize angle to [0, 360)   
        
class Entity:
    ENTITY_REGISTRY: dict[int, "Entity"] = {}
    ENTITY_COUNT: int = 0
    def __init__(self, name: str | None = None) -> None:
        self.components: dict[str, Component] = {}
        Entity.ENTITY_COUNT += 1
        self.name: str = f"{name}_{Entity.ENTITY_COUNT}" if name else f"Entity_{Entity.ENTITY_COUNT}"
        self._id: int = Entity.ENTITY_COUNT
        Entity.ENTITY_REGISTRY[Entity.ENTITY_COUNT] = self  
    
    def add_component(self, component: Component) -> None:
        if self.components.get(component.__class__.__name__, None):
            raise ValueError("Component already exists in entity")
        self.components[component.__class__.__name__] = component

    def change_component(self, component: Component) -> None:
        if not self.components.get(component.__class__.__name__, None):
            raise ValueError("Component does not exist in entity")
        self.components[component.__class__.__name__] = component

    def get_component(self, component_type: type[T]) -> T:
        name = component_type.__name__
        if name in self.components:
            return self.components[name]  # type: ignore
        else:
            raise ValueError("Component not found")
    
    def has_component(self, component_type: type[Component]) -> bool:
        name = component_type.__name__
        return name in self.components
    
    def has_components(self, component_types: list[type[Component]]) -> bool:
        for component in component_types:
            if not self.has_component(component):
                return False
        return True
    
    def get_component_safe(self, component_type: type[T]) -> T | None:
        name = component_type.__name__
        return self.components.get(name, None)  # type: ignore
    
    @property
    def id(self) -> int:
        return self._id
        

    
