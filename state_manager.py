
from game_state import GameState
from state_data import StateData
import pygame as pg

class StateManager:
    def __init__(self) -> None:
        self.current_state: GameState | None = None
        self.states: list[GameState] = []

    def change_state_to(self, state: GameState, state_data: StateData) -> None:
        if self.current_state is not None:
            self.current_state.exit()
        if state.__class__ in [s.__class__ for s in self.states]:
            raise ValueError("State already exists in the state manager")
        self.states.append(state)
        state.enter(state_data)
        self.current_state = state
        
    def change_state(self, class_name: str, state_data: StateData) -> None:
        if class_name not in [s.__class__.__name__ for s in self.states]:
            raise ValueError("State not found in the state manager")
        if self.current_state is not None:
            self.current_state.exit()
        for state in self.states:
            if state.__class__.__name__ == class_name:
                self.current_state = state
                break
        if self.current_state is not None:
            self.current_state.enter(state_data)
     
    def add_states(self, states: list[GameState]) -> None:
        skipped = []
        for state in states:
            if state.__class__ in [s.__class__ for s in self.states]:
                print("State already exists in the state manager, skipping addition")
                skipped.append(state.__class__.__name__)
            else:
                self.states.append(state)
        if skipped:
            print(f"Skipped adding states: {', '.join(skipped)}")
        
    def handle_event(self, event: pg.event.Event) -> None:
        if self.current_state is not None:
            self.current_state.handle_event(event)
            
    def update(self, dt: float) -> None:
        if self.current_state is not None:
            self.current_state.update(dt)
            
    def render(self, surface: pg.Surface) -> None:
        if self.current_state is not None:
            self.current_state.render(surface)
        