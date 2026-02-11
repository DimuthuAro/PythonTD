from re import S

from pygame import Rect as pgRect
import pygame as pg

pg.init()

SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 768
GAME_WIDTH = SCREEN_HEIGHT
GAME_HEIGHT = SCREEN_HEIGHT

TOOLBAR_WIDTH = SCREEN_WIDTH - SCREEN_HEIGHT
TOOLBAR_HEIGHT = SCREEN_HEIGHT
TOOLBAR_LEFT = SCREEN_HEIGHT
TOOLBAR_TOP = 0
TOOLBAR_RECT = pgRect(TOOLBAR_LEFT, TOOLBAR_TOP, TOOLBAR_WIDTH, TOOLBAR_HEIGHT)

MAP_WIDTH = 10
MAP_HEIGHT = 10
TILE_SIZE = SCREEN_HEIGHT // MAP_HEIGHT

# Toolbar layout (derived from screen dimensions)
TOOLBAR_PADDING = 10
TOOLBAR_BTN_AREA_WIDTH = TOOLBAR_WIDTH - 2 * TOOLBAR_PADDING

# Button sizes
TOOLBAR_BTN_HEIGHT = 35
TOOLBAR_SMALL_BTN_HEIGHT = 32
TOOLBAR_PLAY_BTN_W = TOOLBAR_BTN_AREA_WIDTH
TOOLBAR_SAVE_BTN_W = (TOOLBAR_BTN_AREA_WIDTH - TOOLBAR_PADDING) // 2
TOOLBAR_LOAD_BTN_W = TOOLBAR_BTN_AREA_WIDTH - TOOLBAR_SAVE_BTN_W - TOOLBAR_PADDING
TOOLBAR_LOAD_BTN_X = TOOLBAR_LEFT + TOOLBAR_PADDING + TOOLBAR_SAVE_BTN_W + TOOLBAR_PADDING

# Vertical positions
TOOLBAR_PLAY_BTN_Y = TOOLBAR_TOP + 20
TOOLBAR_SAVE_LOAD_Y = TOOLBAR_PLAY_BTN_Y + TOOLBAR_BTN_HEIGHT + 5
TOOLBAR_CHECKBOX_Y = TOOLBAR_SAVE_LOAD_Y + TOOLBAR_SMALL_BTN_HEIGHT + 8
TOOLBAR_TILES_START_Y = TOOLBAR_CHECKBOX_Y + 30

# Tile palette layout
TOOLBAR_TILE_SIZE = TILE_SIZE // 2
TOOLBAR_TILE_SPACING = TOOLBAR_TILE_SIZE + TOOLBAR_PADDING
TOOLBAR_TILE_COLUMNS = max(1, (TOOLBAR_WIDTH - 2 * TOOLBAR_PADDING) // TOOLBAR_TILE_SPACING)

# Dialog layout (centered on screen)
DIALOG_WIDTH = min(300, SCREEN_WIDTH // 3)
DIALOG_SAVE_HEIGHT = 120
DIALOG_LOAD_HEIGHT = 160
DIALOG_X = (SCREEN_WIDTH - DIALOG_WIDTH) // 2
DIALOG_SAVE_Y = (SCREEN_HEIGHT - DIALOG_SAVE_HEIGHT) // 2
DIALOG_LOAD_Y = (SCREEN_HEIGHT - DIALOG_LOAD_HEIGHT) // 2
DIALOG_SAVE_RECT = pgRect(DIALOG_X, DIALOG_SAVE_Y, DIALOG_WIDTH, DIALOG_SAVE_HEIGHT)
DIALOG_LOAD_RECT = pgRect(DIALOG_X, DIALOG_LOAD_Y, DIALOG_WIDTH, DIALOG_LOAD_HEIGHT)
MAP_TILE_TYPES = [
    {"GRASS": 0},
    {"WATER": 1},
    {"ROAD": 2},
    {"SAND": 3},
    {"DIRT": 4},
    {"STONE": 5},
    {"SNOW": 6},
    {"LAVA": 7},
    {"FOREST": 8},
    {"SWAMP": 9},
]

MAP_TILE_COLORS = {
    0: (34, 139, 34),    # Grass - Green
    1: (30, 144, 255),   # Water - Blue
    2: (139, 137, 137),  # Road - Gray
    3: (237, 201, 175),  # Sand - Light
    4: (139, 69, 19),    # Dirt - Brown
    5: (120, 120, 120),  # Stone - Dark Gray
    6: (240, 248, 255),  # Snow - Very Light
    7: (255, 69, 0),     # Lava - Orange/Red
    8: (34, 100, 34),    # Forest - Darker Green
    9: (47, 79, 47),     # Swamp - Muted Green
}

# Primary Wave Enemy Configuration
BasicEnemy = {
    "entity_name": "BasicEnemy",
    "entity_damage": 1.0,
    "entity_health": 100.0,
    "entity_speed": 50.0,
    "entity_sprite": "BasicEnemy",
    "entity_size": 24,
    "entity_reward": 10
}

FastEnemy = {
    "entity_name": "FastEnemy",
    "entity_damage": 1.0,
    "entity_health": 60.0,
    "entity_speed": 90.0,
    "entity_sprite": "FastEnemy",
    "entity_size": 20,
    "entity_reward": 15
}

TankEnemy = {
    "entity_name": "TankEnemy",
    "entity_damage": 2.0,
    "entity_health": 300.0,
    "entity_speed": 30.0,
    "entity_sprite": "TankEnemy",
    "entity_size": 32,
    "entity_reward": 30
}

BossEnemy = {
    "entity_name": "BossEnemy",
    "entity_damage": 5.0,
    "entity_health": 1000.0,
    "entity_speed": 25.0,
    "entity_sprite": "BossEnemy",
    "entity_size": 40,
    "entity_reward": 100
}

ENEMY_TYPES: dict[str, dict] = {
    "BasicEnemy": BasicEnemy,
    "FastEnemy": FastEnemy,
    "TankEnemy": TankEnemy,
    "BossEnemy": BossEnemy
}

class Bool:
    def __init__(self, value: bool) -> None:
        self.value = value
        
    def __bool__(self) -> bool:
        return self.value