import pygame as pg
from system import System
from ecs import *
from typing import cast

class MovementSystem(System):
    def __init__(self, state_data) -> None:
        super().__init__(state_data)
        
    def update(self, dt: float) -> None:
        for entity in self.state_data.entity_list.values():
            velocity = self.get_velocity(entity)
            position = self.get_position(entity)
            vx, vy = velocity
            x, y = position
            new_x = x + vx * dt
            new_y = y + vy * dt
            position_comp = PositionComponent(new_x, new_y)
            entity.change_component(position_comp)