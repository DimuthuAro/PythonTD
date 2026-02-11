"""Wave system for spawning enemies in waves with increasing difficulty."""
from matplotlib import scale
import pygame as pg
import math
from collections import deque
from ecs import Entity, PositionComponent, SpriteBorderComponent, VelocityComponent, SizeComponent
from ecs import SpriteComponent, PlaneIndexComponent, EnemyComponent
import entity_factory
from level import Level
from system import System
from state_data import StateData
from config import MAP_WIDTH, MAP_HEIGHT, TILE_SIZE
from entity_factory import EntityFactory

class WaveSystem(System):
    def __init__(self, state_data: StateData) -> None:
        super().__init__(state_data)
        self.current_wave = 0 # Current wave number
        self.wave_in_progress = False # Flag to indicate if a wave is currently active
        self.spawn_queue: deque[Entity] = deque() # Queue of enemies to spawn for the current wave
        self.spawn_timer = 0.0 # Timer to track time between spawns
        self.spawn_interval = 0.8  # Seconds between enemy spawns
        self.wave_delay = 3.0  # Seconds between waves
        self.wave_delay_timer = 0.0 # Timer for delay between waves
        self.waiting_for_clear = False # Flag to indicate waiting for all enemies to be cleared before starting next wave
        self.enemy_count = 0 # Total enemies in the current wave
        self.auto_start = True  # Auto-start waves
        self.level = Level(state_data)  # Placeholder, should be set to actual level instance
        self.entity_factory = EntityFactory(state_data, self.level) # Factory to create enemy entities based on level data

    def start_wave(self) -> bool:
        """Start the next wave."""
        """Create a new wave of enemies = List of Enemy Entities from EntityFactory based on the current wave number."""
        if self.wave_in_progress:
            return False
        
        self.current_wave += 1
        
        if self.current_wave > self.level.get_wave_count():
            self._end_wave_list()
            return False
        
        self.state_data.path_cache = self._create_path()
        if not self.state_data.path_cache:
            print("No valid path found for enemies. Cannot start wave.")
            return False
        
        self.spawn_queue = deque(self.entity_factory.create_wave_enemies(self.current_wave, self.state_data.path_cache, self.state_data.path_cache[0]))
        self.waiting_for_clear = False
        for enemy in self.spawn_queue:
            self._scale_enemy_stats(enemy, 1)  # Scale stats for higher waves
        self.wave_in_progress = True
        self.spawn_timer = 0.0
        return True

    def _scale_enemy_stats(self, enemy: Entity, scale: float) -> None:
        """Scale enemy stats for higher waves."""
        if not enemy.has_component(EnemyComponent):
            return
        
        health = self.get_max_health(enemy)    
        new_max_health = int(health * scale)
        self.set_max_health(enemy, new_max_health)
             
    def _spawn_next_enemy(self, scale: float) -> None:
        """Spawn a single enemy of the given type and scale."""
        if not self.state_data.path_cache:
            return
        
        if self.spawn_queue.count == 0:
            self._end_wave()
            return
        
        spawn_position = self.state_data.path_cache[0]
        enemy = self.spawn_queue.popleft()
        self.set_position(enemy, spawn_position)
        self.state_data.entity_list[enemy.id] = enemy
        
    def _end_wave(self) -> None:
        """End the current wave and reset state."""
        self.wave_in_progress = False
        self.delay_timer = 0.0
        self.spawn_queue.clear()    
        
    def _end_wave_list(self) -> None:
        """End the current wave and reset state."""
        print("All waves completed! You win!") # Placeholder for end game logic

    
    def update(self, dt: float) -> None:
        """Update wave spawning logic."""
        # Check if we should auto-start next wave
        if not self.wave_in_progress and self.auto_start:
            self.wave_delay_timer += dt
            if self.wave_delay_timer >= 2.0:  # Initial delay before first wave
                self.start_wave()

        if not self.wave_in_progress:
            return

        # Spawn enemies from queue
        if self.spawn_queue:
            self.spawn_timer += dt
            if self.spawn_timer >= self.spawn_interval:
                self.spawn_timer = 0.0
                self._spawn_next_enemy(scale = 1.0)
        else:
            # Queue empty, wait for all enemies to be cleared
            self.waiting_for_clear = True
            enemies = [e for e in self.state_data.entity_list.values() 
                      if e.has_component(EnemyComponent)]
            if len(enemies) == 0:
                self.wave_in_progress = False
                self.delay_timer = 0.0
                # Start next wave after delay
                if self.auto_start:
                    # Delay before next wave starts
                    self.delay_timer += dt
                    if self.delay_timer >= self.wave_delay:
                        self.start_wave()
                        self.delay_timer = 0.0
                        
    def _create_path(self) -> list[tuple[float, float]]:
        """Find path through road tiles (type_id 2)."""
        tiles: set[tuple[int, int]] = set()
        centers: dict[tuple[int, int], tuple[float, float]] = {}

        for y in range(MAP_HEIGHT):
            for x in range(MAP_WIDTH):
                try:
                    tile = self.state_data.map_data[y][x]
                except Exception:
                    continue
                if tile.get('type_id') == 2:  # Road tiles
                    tiles.add((x, y))
                    centers[(x, y)] = (
                        x * TILE_SIZE + TILE_SIZE / 2,
                        y * TILE_SIZE + TILE_SIZE / 2
                    )

        if not tiles:
            return []

        # Find boundary tiles (edges of map)
        boundaries = {t for t in tiles 
                     if t[0] == 0 or t[0] == MAP_WIDTH - 1 
                     or t[1] == 0 or t[1] == MAP_HEIGHT - 1}

        # BFS to find shortest path between boundaries
        def bfs(start: tuple[int, int], goals: set[tuple[int, int]] | None = None):
            q = deque([start])
            prev: dict[tuple[int, int], tuple[int, int] | None] = {start: None}
            
            while q:
                cur = q.popleft()
                if goals is not None and cur in goals:
                    path_nodes = []
                    node = cur
                    while node is not None:
                        path_nodes.append(node)
                        node = prev[node]
                    path_nodes.reverse()
                    return path_nodes

                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nb = (cur[0] + dx, cur[1] + dy)
                    if nb in tiles and nb not in prev:
                        prev[nb] = cur
                        q.append(nb)

            if goals is None:
                return list(prev.keys())
            return None

        path_nodes = None

        if len(boundaries) >= 2:
            shortest = None
            for b in boundaries:
                result = bfs(b, boundaries - {b})
                if result:
                    if shortest is None or len(result) < len(shortest):
                        shortest = result
            path_nodes = shortest

        if path_nodes is None and tiles:
            start = next(iter(tiles))
            result = bfs(start, None)
            path_nodes = result if result else [start]

        if not path_nodes:
            return []

        return [centers[node] for node in path_nodes]
    
    def get_wave_info(self) -> dict[str, int]:
        """Get information about the current wave."""
        return {
            "wave": self.current_wave,
            "enemies_remaining": len(self.spawn_queue) + len(self.spawn_queue),
            "in_progress": self.wave_in_progress,
            "enemies_alive": len([e for e in self.state_data.entity_list.values() 
                              if e.has_component(EnemyComponent)]),
            "waiting_for_clear": self.waiting_for_clear
        }