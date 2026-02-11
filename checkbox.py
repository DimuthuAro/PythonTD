import pygame as pg

class Checkbox:
    def __init__(self, label: str, rect: pg.Rect, checked: bool = False):
        self.label = label
        self.checked = checked
        self.rect = rect
        
    def render(self, surface: pg.Surface) -> None:
        pg.draw.rect(surface, (255, 255, 255), self.rect)
        pg.draw.rect(surface, (0, 0, 0), self.rect, 2)
        if self.checked:
            pg.draw.line(surface, (0, 0, 0), (self.rect.left + 4, self.rect.centery),
                         (self.rect.centerx, self.rect.bottom - 4), 3)
            pg.draw.line(surface, (0, 0, 0), (self.rect.centerx, self.rect.bottom - 4),
                         (self.rect.right - 4, self.rect.top + 4), 3)
        font = pg.font.SysFont(None, 24)
        text_surface = font.render(self.label, True, (0, 0, 0))
        surface.blit(text_surface, (self.rect.right + 5, self.rect.top))
        
    def is_checked(self) -> bool:
        return self.checked
    
    def handle_event(self, event: pg.event.Event) -> None:
        if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.checked = not self.checked