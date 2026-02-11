import pygame as pg
from typing import Callable

class Button:
    def __init__(self, rect: pg.Rect, color: tuple[int, int, int], text: str, font: pg.font.Font, hook: Callable) -> None:
            self.rect = rect
            self.color = color
            self.text = text
            self.font = font
            self.text_surf = self.font.render(self.text, True, (0, 0, 0))
            self.text_rect = self.text_surf.get_rect(center=self.rect.center)
            self.hook = hook
            self.hover_color = self.make_hover_color()
            self.normal_color = color
            self.image: pg.Surface | None = None
            self.image_rect: pg.Rect | None = None
            
    def make_hover_color(self) -> tuple[int, int, int]:
            r = max(self.color[0] - 60, 0)
            g = max(self.color[1] - 60, 0)
            b = max(self.color[2] - 60, 0)
            return (r, g, b)
            
    def render(self, surface: pg.Surface) -> None:
            pg.draw.rect(surface, self.color, self.rect)
            surface.blit(self.text_surf, self.text_rect)
            
            if self.image and self.image_rect:
                surface.blit(self.image, self.image_rect)
                
            
    def handle_event(self, event: pg.event.Event) -> None:
            mouse_pos = pg.mouse.get_pos()
            if not self.rect.collidepoint(mouse_pos):
                self.color = self.normal_color
                return

            if event.type == pg.MOUSEBUTTONDOWN:
                self.hook()
            elif event.type == pg.MOUSEMOTION:
                self.color = self.hover_color
                
