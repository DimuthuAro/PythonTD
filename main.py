import pygame as pg
from config import *
from ecs import *
from state_data import StateData
from game_state import GameState
from state_manager import StateManager
from map_loading_system import MapLoadingSystem
from render_system import RenderSystem
from play_state import PlayState
from level_editor_state import LevelEditorState

# pygame already initialized in config.py

# Resizable windowed mode
screen: pg.Surface = pg.display.set_mode(
    (SCREEN_WIDTH, SCREEN_HEIGHT), pg.RESIZABLE | pg.HWSURFACE | pg.DOUBLEBUF, vsync=1
)
pg.display.set_caption("Tower Defense")

# Internal surface at design resolution – all game rendering targets this
internal_surface: pg.Surface = pg.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))

clock: pg.time.Clock = pg.time.Clock()
is_running: Bool = Bool(True)
state_manager: StateManager = StateManager()

play_state: GameState = PlayState()
level_editor_state: GameState = LevelEditorState()

state_data: StateData = StateData(state_manager)
state_manager.change_state_to(play_state, state_data)
state_manager.add_states([level_editor_state])

# --- Aspect-ratio-preserving coordinate mapping ---

_original_get_mouse_pos = pg.mouse.get_pos


def _get_letterbox() -> tuple[float, int, int]:
    """Return (uniform_scale, x_offset, y_offset) for the current window."""
    win_w, win_h = pg.display.get_surface().get_size()
    scale = min(win_w / SCREEN_WIDTH, win_h / SCREEN_HEIGHT)
    offset_x = int((win_w - SCREEN_WIDTH * scale) / 2)
    offset_y = int((win_h - SCREEN_HEIGHT * scale) / 2)
    return scale, offset_x, offset_y


def _scaled_mouse_pos() -> tuple[int, int]:
    pos = _original_get_mouse_pos()
    scale, ox, oy = _get_letterbox()
    return (int((pos[0] - ox) / scale), int((pos[1] - oy) / scale))


pg.mouse.get_pos = _scaled_mouse_pos


def _transform_event(event: pg.event.Event) -> pg.event.Event:
    """Transform mouse event coordinates from window space to design space."""
    if not hasattr(event, "pos"):
        return event
    scale, ox, oy = _get_letterbox()
    attrs = dict(event.__dict__)
    attrs["pos"] = (int((event.pos[0] - ox) / scale), int((event.pos[1] - oy) / scale))
    if hasattr(event, "rel"):
        attrs["rel"] = (int(event.rel[0] / scale), int(event.rel[1] / scale))
    return pg.event.Event(event.type, **attrs)


def handle_events() -> None:
    for event in pg.event.get():
        if event.type == pg.QUIT:
            is_running.value = False
        elif event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE:
            is_running.value = False
        else:
            state_manager.handle_event(_transform_event(event))


def update() -> None:
    dt: float = clock.tick(60) / 1000.0
    state_manager.update(dt)


def render() -> None:
    internal_surface.fill((255, 255, 255))
    state_manager.render(internal_surface)

    # Letterbox / pillarbox: uniform scale + black bars
    scale, ox, oy = _get_letterbox()
    scaled_w = int(SCREEN_WIDTH * scale)
    scaled_h = int(SCREEN_HEIGHT * scale)
    scaled = pg.transform.smoothscale(internal_surface, (scaled_w, scaled_h))

    screen.fill((0, 0, 0))
    screen.blit(scaled, (ox, oy))
    pg.display.flip()


while is_running:
    handle_events()
    update()
    render()

pg.quit()
