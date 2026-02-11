from game_state import GameState
from state_data import StateData
import pygame as pg
from ecs import *
from config import *
from map_loading_system import MapLoadingSystem
from render_system import RenderSystem
from input_system import InputSystem

from typing import cast

from toolbar_system import ToolbarSystem

class LevelEditorState(GameState):
    def enter(self, state_data: StateData) -> None:
        super().enter(state_data)
        print("Entering LevelEditorState")
        self.render_system = RenderSystem(self.state_data)
        self.render_system_surface: pg.Surface = self.state_data.main_surface
        self.render_system_surface.fill((250, 250, 250))
        self.input_system = InputSystem(self.state_data)
        self.test_entity = Entity()
        self.test_entity.add_component(PositionComponent(100, 100))
        self.test_entity.add_component(SizeComponent(50, 50))
        sprite_component = SpriteComponent()
        sprite_component.shape = "rectangle"
        sprite_component.color = (0, 128, 255)
        self.test_entity.add_component(sprite_component)
        self.state_data.entity_list[self.test_entity.id] = self.test_entity
        self.map_loading_system = MapLoadingSystem(self.state_data)
        self.input_system = InputSystem(self.state_data)
        self.toolbar_system = ToolbarSystem(self.state_data)
        
    def handle_event(self, event: pg.event.Event) -> None:
        self.input_system.handle_event(event)
        self.toolbar_system.handle_event(event)

    def update(self, dt: float) -> None:
        self.input_system.update(dt)
                
    def render_entities(self, surface: pg.Surface, entities: list[Entity]) -> None:
        self.render_system.render(self.render_system_surface)
        surface.blit(self.render_system_surface, (5, 5))
        self.toolbar_system.render(surface)

    def render(self, surface: pg.Surface) -> None:
        self.render_entities(surface, list(self.state_data.entity_list.values()))

    def exit(self) -> None:
        print("Exiting LevelEditorState")
        return super().exit()