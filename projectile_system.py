import math
import time
import random

from ecs import Entity, HealthComponent, PositionComponent, SizeComponent, VelocityComponent
from ecs import ProjectileComponent, EnemyComponent
from system import System
from state_data import StateData
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from particle_system import ParticleSystem


class ProjectileSystem(System):
    def __init__(self, state_data: StateData, particle_system: "ParticleSystem") -> None:
        super().__init__(state_data)
        self.particle_system = particle_system

    def update(self, dt: float) -> None:
        """Update all projectiles: move towards target and deal damage on hit."""
        projectiles = [e for e in list(self.state_data.entity_list.values()) 
                      if e.has_component(ProjectileComponent)]

        for proj in projectiles:
            try:
                proj_comp = proj.get_component(ProjectileComponent)
                proj_pos = proj.get_component(PositionComponent)
                proj_size = proj.get_component(SizeComponent)
            except ValueError:
                continue

            # Find target
            target = self.state_data.entity_list.get(proj_comp.target_id)
            
            if target is None or not target.has_component(EnemyComponent):
                # Target is gone, remove projectile
                self._remove_projectile(proj)
                continue

            try:
                target_pos = target.get_component(PositionComponent)
                target_size = target.get_component(SizeComponent)
            except ValueError:
                self._remove_projectile(proj)
                continue

            # Calculate direction to target center
            tx = target_pos.x + target_size.width / 2
            ty = target_pos.y + target_size.height / 2
            px = proj_pos.x
            py = proj_pos.y

            dx = tx - px
            dy = ty - py
            dist = math.hypot(dx, dy)

            # Check for hit
            if dist < 15:  # Hit radius
                # Spawn blast effect at impact point
                self.particle_system.spawn_blast(px, py)
                self._hit_target(target, proj_comp.damage)
                self._remove_projectile(proj)
                continue

            # Move towards target
            if dist > 0:
                nx = dx / dist
                ny = dy / dist
                proj_pos.x += nx * proj_comp.speed * dt
                proj_pos.y += ny * proj_comp.speed * dt

            # Remove if projectile has gone too far (safety)
            if proj_pos.x < -50 or proj_pos.x > 700 or proj_pos.y < -50 or proj_pos.y > 650:
                self._remove_projectile(proj)

    def _hit_target(self, target: Entity, damage: float) -> None:
        if not target.has_components([HealthComponent, EnemyComponent, PositionComponent, SizeComponent]):
            print("Target missing required components for damage", self._hit_target.__str__())
            return
        
        health = self.get_health(target)
        if damage >= health:
            self.reward_player(target)
            self._kill_enemy(target)
        health -= damage
        self.set_health(target, health)        
        
    
    def _remove_projectile(self, proj: Entity) -> None:
        """Remove projectile from game."""
        try:
            del self.state_data.entity_list[proj.id]
        except KeyError:
            raise ValueError("Projectile entity not found for removal")

    # ── Constants ────────────────────────────────────────────
    HEALTH_TO_GEM_FACTOR = 60   # Health points per 1 base gem
    ADDITIONAL_GEM_DROP_CHANCE = 0.45 # 65 % chance to actually drop gems

    def _kill_enemy(self, enemy: Entity) -> None:
        """Remove *enemy* from the game, award gold, and optionally drop gems.

        Gem reward scales with enemy max-health and how quickly the enemy
        was killed relative to the time it would have taken to traverse
        the full path.  A random roll gates the drop so gems stay rare.
        """
        x, y = self.get_position(enemy)
        w, h = self.get_size(enemy)
        cx, cy = x + w / 2, y + h / 2

        # ── Gold (always awarded) ────────────────────────────────
        gold_reward = self.get_enemy_reward(enemy)
        self.particle_system.spawn_coin_drop(cx, cy, gold_reward)

        # ── Gem calculation and award if skilled ────────────────────
        gem_reward = self._calculate_gem_reward(enemy)
        self.state_data.gems += gem_reward
        if gem_reward > 2 and random.random() < self.ADDITIONAL_GEM_DROP_CHANCE:
            self.state_data.gems += gem_reward * 3
            self.particle_system.spawn_gem_drop(cx, cy, gem_reward)

        # ── Visual feedback & cleanup ────────────────────────────
        self.particle_system.spawn_enemy_death_effect(cx, cy)
        self.state_data.entity_list.pop(enemy.id, None)

    def _calculate_gem_reward(self, enemy: Entity) -> int:
        """Return gem reward for *enemy* based on health and kill speed."""
        max_health = self.get_max_health(enemy)
        health_factor = max_health / self.HEALTH_TO_GEM_FACTOR

        path_data = self.state_data.path_cache
        if not path_data:
            return 0

        enemy_speed = self.get_enemy_speed(enemy) * self.state_data.game_speed
        path_length = self._calculate_path_length(path_data)
        total_time = path_length / enemy_speed if enemy_speed > 0 else 60.0

        spawn_time = self.get_enemy_spawn_time(enemy)
        time_alive = (time.time() - spawn_time) if spawn_time is not None else total_time

        # Ranges from 1.0 (instant kill) → 0.0 (killed at end of path)
        quick_factor = max(0.0, 1.0 - time_alive / total_time)

        return int(health_factor * quick_factor)
        
    def _calculate_path_length(self, path_data: list[tuple[float, float]]) -> float:
        """Calculate the total length of the path."""
        total_length = 0.0
        for i in range(1, len(path_data)):
            x1, y1 = path_data[i - 1]
            x2, y2 = path_data[i]
            total_length += math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
        return total_length
    
        
    def reward_player(self, enemy: Entity) -> None:       
        gold_reward = self.get_enemy_reward(enemy)
        self.state_data.gold += gold_reward
