from dataclasses import dataclass

from level import Level
import time
from sprite_loader import SpriteLoader
from state_data import StateData
from ecs import DirectionComponent, Entity, HealthComponent, PositionComponent, RewardComponent, VelocityComponent, SizeComponent, SpriteComponent, SpriteBorderComponent, PlaneIndexComponent, EnemyComponent

class EntityFactory:
    def __init__(self, state_data: StateData, level: Level) -> None:
        self.state_data = state_data
        self.level = level
        self.entity_counter = 0
        self.sprite_loader = SpriteLoader()
        
    def create_enemy(self, enemy_data: dict, position: tuple[float, float], path: list[tuple[float, float]]) -> Entity:
        """Create an enemy entity from enemy data dictionary."""
        self.entity_counter += 1
        
        # Extract data
        name = enemy_data["entity_name"]
        health = enemy_data["entity_health"]
        speed = enemy_data["entity_speed"]
        sprite_name = enemy_data["entity_sprite"]
        size = enemy_data["entity_size"]
        reward = enemy_data["entity_reward"]
        
        # Get Sprite
        print(f"Loading sprite for enemy: {sprite_name}")
        sprite = self.sprite_loader.get_sprite(sprite_name) 
        
        # Create entity
        enemy = Entity(f"{name}_{self.entity_counter}")
        
        # Add components
        x, y = position
        half_size = size / 2
        enemy.add_component(PositionComponent(x - half_size, y - half_size))
        enemy.add_component(VelocityComponent(0.0, 0.0))
        enemy.add_component(SizeComponent(size, size))
        sprite_component = SpriteComponent()
        sprite_component.sprite = sprite
        enemy.add_component(sprite_component)
        enemy.add_component(HealthComponent(health, health))
        enemy.add_component(PlaneIndexComponent(1))
        enemy.add_component(RewardComponent(reward))
        enemy.add_component(SpriteBorderComponent((0, 0, 0), 1))
        enemy.add_component(DirectionComponent(270))  # Initial direction, will be updated in EnemySystem
        enemy.add_component(EnemyComponent(
            path=path.copy(),
            speed=speed,
            health=health,
            max_health=health,
            reward=reward,
            spawn_time=time.time()
        ))
        return enemy
    
    def create_wave_enemies(self, wave_number: int, path: list[tuple[float, float]], spawn_position: tuple[float, float]) -> list[Entity]:
        """Create all enemies for a given wave number."""
        if wave_number not in self.level.WAVE_INFO:
            # If wave number exceeds defined waves, use the last wave with scaling
            last_wave = max(self.level.WAVE_INFO.keys())
            wave_data = self.level.WAVE_INFO[last_wave]
            scale = 1 + (wave_number - last_wave) * 0.2
        else:
            wave_data = self.level.WAVE_INFO[wave_number]
            scale = 1.0
        
        enemies = []
        for enemy_type, count in wave_data:
            for _ in range(int(count * scale)):
                # Scale health for higher waves
                scaled_enemy_data = enemy_type.copy()
                scaled_enemy_data["entity_health"] *= scale
                scaled_enemy_data["entity_reward"] = int(scaled_enemy_data["entity_reward"] * scale)
                
                enemy = self.create_enemy(scaled_enemy_data, spawn_position, path)
                enemies.append(enemy)
        
        return enemies
    
