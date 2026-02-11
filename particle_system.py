import math
import random
import pygame as pg
from system import System
from state_data import StateData
from sprite_loader import SpriteLoader
class Particle:
    """A single particle with position, velocity, color, lifetime."""
    def __init__(self, x: float, y: float, vx: float, vy: float,
                 color: tuple[int, int, int], size: float, lifetime: float,
                 shape: str = "circle", gravity: float = 0.0,
                 fade: bool = True, shrink: bool = True,
                 text: str | None = None, font: pg.font.Font | None = None) -> None:
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.size = size
        self.max_size = size
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.shape = shape
        self.gravity = gravity
        self.fade = fade
        self.shrink = shrink
        self.alive = True
        self.text = text
        self.font = font

    def update(self, dt: float) -> None:
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += self.gravity * dt
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.alive = False
            return
        t = self.lifetime / self.max_lifetime  # 1 -> 0
        if self.shrink:
            self.size = self.max_size * t
        if self.fade:
            self.alpha = max(0, int(255 * t))
        else:
            self.alpha = 255

    def render(self, surface: pg.Surface) -> None:
        if not self.alive:
            return
        alpha = getattr(self, "alpha", 255)

        if self.text and self.font:
            # Render floating text (e.g. "+10")
            text_surf = self.font.render(self.text, True, self.color)
            text_surf.set_alpha(alpha)
            surface.blit(text_surf, (int(self.x), int(self.y)))
            return

        s = max(1, int(self.size))
        if self.shape == "circle":
            particle_surf = pg.Surface((s * 2, s * 2), pg.SRCALPHA)
            pg.draw.circle(particle_surf, self.color + (alpha,), (s, s), s)
            surface.blit(particle_surf, (int(self.x - s), int(self.y - s)))
        elif self.shape == "rect":
            particle_surf = pg.Surface((s, s), pg.SRCALPHA)
            particle_surf.fill(self.color + (alpha,))
            surface.blit(particle_surf, (int(self.x - s // 2), int(self.y - s // 2)))


class SpriteParticle(Particle):
    """A particle that uses a sprite image instead of a simple shape."""
    def __init__(self, x: float, y: float, vx: float, vy: float,
                 sprite: pg.Surface, lifetime: float,
                 gravity: float = 0.0, fade: bool = True, shrink: bool = True) -> None:
        super().__init__(x, y, vx, vy, (255, 255, 255), sprite.get_width() / 2,
                         lifetime, shape="sprite", gravity=gravity,
                         fade=fade, shrink=shrink)
        self.sprite = sprite

    def render(self, surface: pg.Surface) -> None:
        if not self.alive:
            return
        alpha = getattr(self, "alpha", 255)
        sprite_surf = self.sprite.copy()
        sprite_surf.set_alpha(alpha)
        s = max(1, int(self.size))
        scaled_sprite = pg.transform.scale(sprite_surf, (s * 2, s * 2))
        surface.blit(scaled_sprite, (int(self.x - s), int(self.y - s)))

class ParticleSystem(System):
    """Manages all particle effects in the game."""
    def __init__(self, state_data: StateData) -> None:
        super().__init__(state_data)
        self.sprite_loader = SpriteLoader()
        self.particles: list[Particle] = []
        self._coin_font: pg.font.Font = pg.font.SysFont("Arial", 16, bold=True)
        self._gem_font: pg.font.Font = pg.font.SysFont("Arial", 16, bold=True)
        self._gold_sprite: pg.Surface = self.sprite_loader.get_sprite("gold", scale=0.25)
    def update(self, dt: float) -> None:
        for p in self.particles:
            p.update(dt)
        self.particles = [p for p in self.particles if p.alive]

    def render(self, surface: pg.Surface) -> None:
        for p in self.particles:
            p.render(surface)

    # ── Effect Spawners ──────────────────────────────────────────

    def spawn_blast(self, x: float, y: float, color: tuple[int, int, int] | None = None) -> None:
        """Spawn an explosion / blast effect at (x, y)."""
        base_colors = [
            (255, 100, 0),   # orange
            (255, 200, 50),  # yellow
            (255, 50, 0),    # red-orange
            (255, 255, 100), # bright yellow
            (200, 60, 0),    # dark orange
        ]

        # Core flash – a brief bright circle
        self.particles.append(Particle(
            x, y, 0, 0,
            color=(255, 255, 200),
            size=18, lifetime=0.15,
            shape="circle", fade=True, shrink=True
        ))

        # Burst sparks
        for _ in range(14):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(60, 200)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            c = random.choice(base_colors) if color is None else color
            size = random.uniform(2, 5)
            lifetime = random.uniform(0.2, 0.5)
            self.particles.append(Particle(
                x, y, vx, vy,
                color=c, size=size, lifetime=lifetime,
                shape="circle", gravity=120, fade=True, shrink=True
            ))

        # Smoke puffs
        for _ in range(5):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(15, 50)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            gray = random.randint(80, 160)
            self.particles.append(Particle(
                x, y, vx, vy,
                color=(gray, gray, gray),
                size=random.uniform(4, 8), lifetime=random.uniform(0.3, 0.6),
                shape="circle", gravity=-20, fade=True, shrink=True
            ))

    def spawn_coin_drop(self, x: float, y: float, amount: int) -> None:
        """Spawn a floating coin / gold reward effect at (x, y)."""
        # Floating "+10" text rising upward with coin sprite
        self.particles.append(Particle(
            x - 10, y - 10, 0, -40,
            color=(255, 210, 0),
            size=0, lifetime=0.9,
            fade=True, shrink=False,
            text=f"+{amount}",
            font=self._coin_font
        ))
        
        self.particles.append(SpriteParticle(
            x-25, y, 0, -40,
            sprite=self._gold_sprite,
            lifetime=0.9,
            fade=True,
            shrink=False
        ))
        
        # Small gold coin sparkles
        for _ in range(8):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(30, 90)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed - 30  # bias upward
            c = random.choice([
                (255, 215, 0),   # gold
                (255, 255, 100), # light gold
                (218, 165, 32),  # goldenrod
            ])
            self.particles.append(Particle(
                x, y, vx, vy,
                color=c,
                size=random.uniform(2, 4), lifetime=random.uniform(0.3, 0.6),
                shape="circle", gravity=150, fade=True, shrink=True
            ))
            
    def spawn_gem_drop(self, x: float, y: float, amount: int) -> None:  
        """Spawn a floating gem / gem reward effect at (x, y)."""
        # Floating "+10" text rising upward
        self.particles.append(Particle(
            x + 10, y - 10, 0, -40,
            color=(0, 255, 255),
            size=0, lifetime=0.9,
            fade=True, shrink=False,
            text=f"+{amount}",
            font=self._gem_font
        ))

        # Small gem sparkles
        for _ in range(8):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(30, 90)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed - 30  # bias upward
            c = random.choice([
                (0, 255, 255),   # cyan
                (0, 200, 255), # light cyan
                (0, 150, 255),  # light blue
            ])
            self.particles.append(Particle(
                x + 8, y, vx, vy,
                color=c,
                size=random.uniform(2, 4), lifetime=random.uniform(0.3, 0.6),
                shape="circle", gravity=150, fade=True, shrink=True
            ))


    def spawn_enemy_death_effect(self, x: float, y: float) -> None:     
        """Spawn a burst effect when an enemy dies."""
        self.spawn_blast(x, y)
        self.spawn_gold_sparkles(x, y)
        
    def spawn_gold_sparkles(self, x: float, y: float) -> None:
        """Spawn gold sparkles when an enemy dies."""
        for _ in range(12):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(40, 120)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            c = random.choice([
                (255, 215, 0),   # gold
                (255, 255, 100), # light gold
                (218, 165, 32),  # goldenrod
            ])
            self.particles.append(Particle(
                x, y, vx, vy,
                color=c,
                size=random.uniform(3, 6), lifetime=random.uniform(0.4, 0.8),
                shape="circle", gravity=200, fade=True, shrink=True
            ))
        