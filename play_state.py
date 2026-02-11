from button import Button
from game_state import GameState
from sprite_loader import SpriteLoader
from state_data import StateData
import pygame as pg
from ecs import *
from config import *
from map_loading_system import MapLoadingSystem
from render_system import RenderSystem
from enemy_system import EnemySystem
from tower_system import TowerSystem, TOWER_TYPES
from projectile_system import ProjectileSystem
from particle_system import ParticleSystem
from wave_system import WaveSystem

class PlayState(GameState):
    def enter(self, state_data: StateData) -> None:
        super().enter(state_data)
        print("Entering PlayState")
        
        self.sprite_loader = SpriteLoader()
        
        # Reset game state
        self.state_data.reset_game()
        
        # Initialize surfaces
        self.render_system = RenderSystem(self.state_data)
        self.render_system_surface: pg.Surface = self.state_data.main_surface
        self.render_system_surface.fill((250, 250, 250))
        
        # Initialize map
        self.map_loading_system = MapLoadingSystem(self.state_data)
        
        # Initialize game systems
        self.enemy_system = EnemySystem(self.state_data)
        self.tower_system = TowerSystem(self.state_data)
        self.particle_system = ParticleSystem(self.state_data)
        self.projectile_system = ProjectileSystem(self.state_data, self.particle_system)
        self.wave_system = WaveSystem(self.state_data)
        
        
        # UI buttons
        self.level_editor_button = Button(
            rect=pg.Rect(TOOLBAR_RECT.left + 10, TOOLBAR_RECT.top + 620, 140, 35),
            color=(70, 130, 180),
            text="Level Editor",
            font=pg.font.SysFont("Arial", 16, bold=True),
            hook=self.switch_to_level_editor
        )
        
        self.start_wave_button = Button(
            rect=pg.Rect(TOOLBAR_RECT.left + 10, TOOLBAR_RECT.top + 670, 140, 35),
            color=(50, 180, 50),
            text="Start Wave",
            font=pg.font.SysFont("Arial", 16, bold=True),
            hook=self.start_next_wave
        )
        
        self.restart_button = Button(
            rect=pg.Rect(TOOLBAR_RECT.left + 10, TOOLBAR_RECT.top + 720, 140, 35),
            color=(180, 50, 50),
            text="Restart",
            font=pg.font.SysFont("Arial", 14),
            hook=self.restart_game
        )
        
        self.speed_button = Button(
            rect=pg.Rect(TOOLBAR_RECT.left + 160, TOOLBAR_RECT.top + 670, 70, 35),
            color=(180, 180, 50),
            text="1x",
            font=pg.font.SysFont("Arial", 16, bold=True),
            hook=self.toggle_speed
        )
        
        # Tower selection buttons
        self.tower_buttons: list[Button] = []
        self.tower_buttons_end = self._create_tower_buttons()
        
        
        # Fonts for UI
        self.font_large = pg.font.SysFont("Arial", 24, bold=True)
        self.font_medium = pg.font.SysFont("Arial", 18)
        self.font_small = pg.font.SysFont("Arial", 14)
        
    def _create_tower_buttons(self) -> float:
        """Create tower selection buttons."""
        y_offset = 120
        tower_list = list(TOWER_TYPES.items())
        
        for i, (tower_type, config) in enumerate(tower_list):
            btn = Button(
                rect=pg.Rect(TOOLBAR_RECT.left + 10, TOOLBAR_RECT.top + y_offset + i * 45, 170, 40),
                color=config["color"],
                text=f"{config['name']} (${config['cost']})",
                font=pg.font.SysFont("Arial", 12),
                hook=lambda t=tower_type: self.select_tower(t)
            )
            sprite_name = config["sprite"]
            sprite = self.render_system.sprite_loader.get_sprite(sprite_name)
            if sprite:
                sprite = pg.transform.scale(sprite, (32, 32))
                btn.image = sprite
                btn.image_rect = sprite.get_rect(center=(btn.rect.left + 20, btn.rect.centery))
            else:
                print(f"Warning: Sprite '{sprite_name}' not found for tower '{tower_type}'")
            self.tower_buttons.append(btn)
            
        # Create Sell Tower button
        sell_btn = Button(
            rect=pg.Rect(TOOLBAR_RECT.left + 10, TOOLBAR_RECT.top + y_offset + len(tower_list) * 45, 170, 40),
            color=(150, 150, 150),
            text="Sell Tower",
            font=pg.font.SysFont("Arial", 12),
            hook=lambda: self.select_tower("sell")  # Special case for selling
        )
        self.tower_buttons.append(sell_btn)
        
        final_y = TOOLBAR_RECT.top + y_offset + len(tower_list) * 45 + 40 # Position for the next button after the last tower button
        return final_y
    
    
    def select_tower(self, tower_type: str) -> None:
        """Select a tower type for placement."""
        if self.state_data.selected_tower_type == tower_type:
            self.state_data.selected_tower_type = None  # Deselect
        else:
            self.state_data.selected_tower_type = tower_type
        
    def switch_to_level_editor(self) -> None:
        print("Switching to Level Editor")
        self.state_data.state_manager.change_state("LevelEditorState", self.state_data)
        
    def start_next_wave(self) -> None:
        """Start the next wave of enemies."""
        if not self.wave_system.wave_in_progress:
            self.wave_system.start_wave()
            
    def restart_game(self) -> None:
        """Restart the game."""
        self.state_data.reset_game()
        self.wave_system = WaveSystem(self.state_data)
        
    def toggle_speed(self) -> None:
        """Toggle game speed between 1x and 2x."""
        if self.state_data.game_speed == 1.0:
            self.state_data.game_speed = 2.0
            self.speed_button.text = "2x"
        elif self.state_data.game_speed == 2.0: 
            self.state_data.game_speed = 3.0
            self.speed_button.text = "3x"
        elif self.state_data.game_speed == 3.0:
            self.state_data.game_speed = 4.0
            self.speed_button.text = "4x"
        else:
            self.state_data.game_speed = 1.0
            self.speed_button.text = "1x"
        self.speed_button.text_surf = self.speed_button.font.render(self.speed_button.text, True, (0, 0, 0))
        self.speed_button.text_rect = self.speed_button.text_surf.get_rect(center=self.speed_button.rect.center)
    
    def handle_event(self, event: pg.event.Event) -> None:
        if self.state_data.game_over:
            self.restart_button.handle_event(event)
            return
            
        self.level_editor_button.handle_event(event)
        self.start_wave_button.handle_event(event)
        self.restart_button.handle_event(event)
        self.speed_button.handle_event(event)
        
        for btn in self.tower_buttons:
            btn.handle_event(event)
        
        # Handle mouse motion for hover effects
        if event.type == pg.MOUSEMOTION:
            self._handle_mouse_motion(event)
            
        # Handle tower placement
        if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            self._handle_tower_placement(event)
    
    def _handle_mouse_motion(self, event: pg.event.Event) -> None:
        """Track hovered tile in game area."""
        mouse_pos = event.pos
        game_boundary = pg.Rect(0, 0, GAME_WIDTH, GAME_HEIGHT)
        
        if game_boundary.collidepoint(mouse_pos):
            tile_x = int(mouse_pos[0] // TILE_SIZE)
            tile_y = int(mouse_pos[1] // TILE_SIZE)
            self.state_data.hovered_tile = (tile_x, tile_y)
        else:
            self.state_data.hovered_tile = None
    
    def _handle_tower_placement(self, event: pg.event.Event) -> None:
        """Handle clicking to place a tower."""
        mouse_pos = event.pos
        game_boundary = pg.Rect(0, 0, GAME_WIDTH, GAME_HEIGHT)
        
        if not game_boundary.collidepoint(mouse_pos):
            return
            
        if self.state_data.selected_tower_type is None:
            return
        
        if self.state_data.selected_tower_type == "sell":
            self.tower_system._sell_tower(mouse_pos)
            return
            
        grid_x = int(mouse_pos[0] // TILE_SIZE)
        grid_y = int(mouse_pos[1] // TILE_SIZE)
        
        tower_type = self.state_data.selected_tower_type
        cost_gold, cost_gem = self.tower_system.get_tower_cost(tower_type)
        
        if self.state_data.gold >= cost_gold and self.state_data.gems >= cost_gem:
            tower = self.tower_system.create_tower(grid_x, grid_y, tower_type)
            if tower:
                self.state_data.gold -= cost_gold
                self.state_data.gems -= cost_gem

    def update(self, dt: float) -> None:
        if self.state_data.game_over or self.state_data.game_paused:
            return
        
        dt *= self.state_data.game_speed
            
        # Update all game systems
        self.wave_system.update(dt)
        self.enemy_system.update(dt)
        self.tower_system.update(dt)
        self.projectile_system.update(dt)
        self.particle_system.update(dt)

    def render_entities(self, surface: pg.Surface, entities: list[Entity]) -> None:
        self.render_system.render(self.render_system_surface)
        
        # Render tower range preview
        self.tower_system.render_tower_ranges(self.render_system_surface)
        
        # Render particle effects
        self.particle_system.render(self.render_system_surface)
        
        surface.blit(self.render_system_surface, (0, 0))
        

    def _render_toolbar(self, surface: pg.Surface) -> None:
        # Render UI panel background
        pg.draw.rect(surface, (240, 240, 240), TOOLBAR_RECT)
        pg.draw.line(surface, (0, 0, 0), (TOOLBAR_RECT.left, TOOLBAR_RECT.top), (TOOLBAR_RECT.left, TOOLBAR_RECT.bottom), 2)
        
        # Render buttons
        self.level_editor_button.render(surface)
        self.start_wave_button.render(surface)
        self.restart_button.render(surface)
        self.speed_button.render(surface)
        
        # Render tower buttons
        for btn in self.tower_buttons:
            btn.render(surface)
            
        # Highlight selected tower type
        if self.state_data.selected_tower_type:
            for i, (tower_type, _) in enumerate(TOWER_TYPES.items()):
                if tower_type == self.state_data.selected_tower_type:
                    btn_rect = pg.Rect(TOOLBAR_RECT.left + 8, TOOLBAR_RECT.top + 118 + i * 45, 174, 44)
                    pg.draw.rect(surface, (255, 255, 0), btn_rect, 3)
        
        # Render game stats
        self._render_stats(surface)
        
        # Render wave info
        self._render_wave_info(surface)
        
        # Render game over overlay
        if self.state_data.game_over:
            self._render_game_over(surface)

    def render(self, surface: pg.Surface) -> None:
        self.render_entities(surface, list(self.state_data.entity_list.values()))
        self._render_toolbar(surface)
            
    def _render_stats(self, surface: pg.Surface) -> None:
        final_y = 10
        gold_text_pos = (TOOLBAR_RECT.left + 10, final_y)

        lives_text_pos = (TOOLBAR_RECT.left + 10, final_y + 70)
        
        """Render gold, gems and lives."""
        # Gold
        
        gold_sprite = self.sprite_loader.get_sprite("gold", 0.5)
        gold_text_color = (200, 150, 0) 
        gold_text = self.font_large.render(f"{self.state_data.gold}", True, gold_text_color)
        gold_text_rect = gold_text.get_rect(topleft=gold_text_pos)
        if gold_sprite:
            gold_sprite_height = gold_sprite.get_height()
            gold_sprite_position_x = gold_text_rect.left - 5 # 5 pixels padding
            gold_sprite_position_y = gold_text_rect.centery - gold_sprite_height // 2 + 1
            surface.blit(gold_sprite, (gold_sprite_position_x, gold_sprite_position_y))
            gold_text_pos = (gold_text_pos[0] + gold_sprite.get_width() + 5, gold_text_pos[1])
            gold_text_color = self.get_suitable_color_from_sprite(gold_sprite)
        gold_sprite_position_y = final_y


        surface.blit(gold_text, gold_text_pos)
        gold_end_x = gold_text_pos[0] + gold_text.get_width()
        gem_start_pos = (gold_end_x + 10, gold_sprite_position_y)
        print(f"Gold text position: {gold_text_pos}, Gold end x: {gold_end_x}, Gem start pos: {gem_start_pos}")
        
        # Gems
        gem_sprite = self.sprite_loader.get_sprite("gem", 0.5)
        gem_text_color = (150, 0, 200)
        if gem_sprite:
            gem_sprite_position = gem_start_pos
            surface.blit(gem_sprite, gem_sprite_position)
            gem_text_color = self.get_suitable_color_from_sprite(gem_sprite)
            
        gem_text = self.font_large.render(f"{self.state_data.gems}", True, gem_text_color)
        gem_text_pos = (gem_start_pos[0] + gem_sprite.get_width() + 5, gem_start_pos[1])
        surface.blit(gem_text, gem_text_pos)
        
        # Lives 
        lives_color = (50, 180, 50) if self.state_data.lives > 5 else (200, 50, 50)
        lives_text = self.font_large.render(f"Lives: {self.state_data.lives}", True, lives_color)
        surface.blit(lives_text, lives_text_pos)
        
    def _render_wave_info(self, surface: pg.Surface) -> None:
        """Render wave information."""
        wave_info = self.wave_system.get_wave_info()
        
        # Wave number
        wave_text = self.font_medium.render(f"Wave: {wave_info['wave']}", True, (0, 0, 0))
        surface.blit(wave_text, (TOOLBAR_RECT.left + 10, TOOLBAR_RECT.top + 320))
        
        # Enemies remaining
        if wave_info['in_progress']:
            enemies_text = self.font_small.render(
                f"Enemies: {wave_info['enemies_alive']}", True, (100, 100, 100))
            surface.blit(enemies_text, (TOOLBAR_RECT.left + 10, TOOLBAR_RECT.top + 345))            
            if wave_info['waiting_for_clear']:
                status = self.font_small.render("Clear the wave!", True, (180, 100, 0))
            else:
                status = self.font_small.render("Wave in progress...", True, (100, 100, 180))
            surface.blit(status, (TOOLBAR_RECT.left + 10, TOOLBAR_RECT.top + 365))
        else:
            ready_text = self.font_small.render("Ready for next wave", True, (50, 150, 50))
            surface.blit(ready_text, (TOOLBAR_RECT.left + 10, TOOLBAR_RECT.top + 345))
            
        # Tower placement hint
        if self.state_data.selected_tower_type == "sell":
            hint1 = self.font_small.render("Sell mode: Click on a tower to sell", True, (150, 50, 50))
            surface.blit(hint1, (TOOLBAR_RECT.left + 10, TOOLBAR_RECT.top + 400))
        elif self.state_data.selected_tower_type:
            config = TOWER_TYPES[self.state_data.selected_tower_type]
            hint1 = self.font_small.render(f"Placing: {config['name']}", True, (0, 0, 0))
            hint2 = self.font_small.render("Click on grass to build", True, (100, 100, 100))
            surface.blit(hint1, (TOOLBAR_RECT.left + 10, TOOLBAR_RECT.top + 400))
            surface.blit(hint2, (TOOLBAR_RECT.left + 10, TOOLBAR_RECT.top + 420))
            
    def _render_game_over(self, surface: pg.Surface) -> None:
        """Render game over overlay."""
        # Semi-transparent overlay
        overlay = pg.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pg.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surface.blit(overlay, (0, 0))
        
        # Game Over text
        font = pg.font.SysFont("Arial", 64, bold=True)
        text = font.render("GAME OVER", True, (255, 50, 50))
        text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        surface.blit(text, text_rect)
        
        # Wave reached
        wave_info = self.wave_system.get_wave_info()
        score_text = self.font_large.render(f"You reached Wave {wave_info['wave']}", True, (255, 255, 255))
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        surface.blit(score_text, score_rect)
        
        # Restart hint
        hint = self.font_medium.render("Click 'Restart' to play again", True, (200, 200, 200))
        hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60))
        surface.blit(hint, hint_rect)
        
    def get_suitable_color_from_sprite(self, sprite: pg.Surface) -> tuple[int, int, int]:
        """Analyze the sprite to find a suitable color for UI elements."""
        # Sample pixels from the sprite to find a dominant color
        color_count = {}
        for x in range(0, sprite.get_width(), 5):
            for y in range(0, sprite.get_height(), 5):
                color = sprite.get_at((x, y))[:3]  # Ignore alpha
                if color in color_count:
                    color_count[color] += 1
                else:
                    color_count[color] = 1
        
        # Find the most common color
        if not color_count:
            return (200, 200, 200)  # Default fallback color
        
        dominant_color = max(color_count, key=color_count.get)
        
        # Adjust brightness for better visibility
        r, g, b = dominant_color
        brightness = (r + g + b) / 3
        if brightness < 100:
            return (min(r + 50, 255), min(g + 50, 255), min(b + 50, 255))
        else:
            return (max(r - 50, 0), max(g - 50, 0), max(b - 50, 0))
        
    def exit(self) -> None:
        print("Exiting PlayState")
        return super().exit()
    
        