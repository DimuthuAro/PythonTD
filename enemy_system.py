from ecs import *
from config import *
from state_data import StateData
from system import System
import math

class EnemySystem(System):
    def __init__(self, state_data: StateData) -> None:
        super().__init__(state_data)
        
    def update(self, dt: float) -> None:
        """Update existing enemies: move along their path and handle reaching the end."""
        for entity in list(self.state_data.entity_list.values()):
            if not entity.has_component(EnemyComponent):
                continue
            try:
                pos = entity.get_component(PositionComponent)
                vel = entity.get_component(VelocityComponent)
                ec = entity.get_component(EnemyComponent)
                size = entity.get_component(SizeComponent)
            except Exception:
                continue

            if not ec.path:
                continue

            # Get enemy center position
            enemy_cx = pos.x + size.width / 2
            enemy_cy = pos.y + size.height / 2

            # If target index is beyond path, enemy reached the end - lose life
            if ec.target_index >= len(ec.path):
                self._enemy_reached_end(entity)
                continue

            tx, ty = ec.path[ec.target_index]
            dx = tx - enemy_cx
            dy = ty - enemy_cy
            dist = math.hypot(dx, dy)

            # If we've reached the target, advance
            if dist < 8.0:
                ec.target_index += 1
                if ec.target_index >= len(ec.path):
                    self._enemy_reached_end(entity)
                    continue
                tx, ty = ec.path[ec.target_index]
                dx = tx - enemy_cx
                dy = ty - enemy_cy
                dist = math.hypot(dx, dy)

            if dist > 0:
                nx = dx / dist
                ny = dy / dist
                vel.vx = nx * ec.speed
                vel.vy = ny * ec.speed
                pos.x += vel.vx * dt
                pos.y += vel.vy * dt
            else:
                vel.vx = 0.0
                vel.vy = 0.0
            
            if not entity.has_component(DirectionComponent):
                raise ValueError("Enemy missing DirectionComponent")

            # Calculate angle for sprite rotation
            angle = math.degrees(math.atan2(dy, dx))
            self.set_enemy_direction(entity, angle)
            
                
    def _enemy_reached_end(self, entity: Entity) -> None:
        """Handle enemy reaching the end of the path."""
        # Reduce lives
        self.state_data.lives -= 1
        
        # Check for game over
        if self.state_data.lives <= 0:
            self.state_data.lives = 0
            self.state_data.game_over = True
            
        # Remove enemy
        try:
            del self.state_data.entity_list[entity.id]
        except KeyError:
            pass
        
    
    

    