import pygame as pg
from config import *
from typing import cast
from ecs import *

from button import Button
from checkbox import Checkbox
from state_data import StateData
from system import System

class ToolbarSystem(System):
    def __init__(self, state_data: StateData) -> None:
        super().__init__(state_data)
        self.tools = state_data.tools
        self.selected_tool = state_data.selected_tool
        self.tools_render_rect = TOOLBAR_RECT
        self.tools_render_pos: tuple[int, int] = (TOOLBAR_LEFT, TOOLBAR_TILES_START_Y)
        self.toolbar_tile_column_count = TOOLBAR_TILE_COLUMNS
        
        # Professional toolbar layout with organized sections
        btn_color_primary = (70, 130, 180)      # Steel blue
        btn_color_secondary = (100, 149, 237)  # Cornflower blue
        btn_color_success = (144, 238, 144)    # Light green
        
        # Control buttons section (top) - organized in rows
        self.play_state_button = Button(
            rect=pg.Rect(TOOLBAR_LEFT + TOOLBAR_PADDING, TOOLBAR_PLAY_BTN_Y, TOOLBAR_PLAY_BTN_W, TOOLBAR_BTN_HEIGHT),
            color=btn_color_primary,
            text="Play State",
            font=pg.font.SysFont("Arial", 18, bold=True),
            hook=self.switch_to_play_state
        )
        
        self.save_map_button = Button(
            rect=pg.Rect(TOOLBAR_LEFT + TOOLBAR_PADDING, TOOLBAR_SAVE_LOAD_Y, TOOLBAR_SAVE_BTN_W, TOOLBAR_SMALL_BTN_HEIGHT),
            color=btn_color_secondary,
            text="Save",
            font=pg.font.SysFont("Arial", 14),
            hook=self.open_save_dialog
        )
        
        self.load_map_button = Button(
            rect=pg.Rect(TOOLBAR_LOAD_BTN_X, TOOLBAR_SAVE_LOAD_Y, TOOLBAR_LOAD_BTN_W, TOOLBAR_SMALL_BTN_HEIGHT),
            color=btn_color_success,
            text="Load",
            font=pg.font.SysFont("Arial", 14),
            hook=self.open_load_list
        )
        
        # Options section (below buttons)
        self.toggle_tile_id_checkbox = Checkbox(
            label="Show Tile IDs",
            rect=pg.Rect(TOOLBAR_LEFT + TOOLBAR_PADDING, TOOLBAR_CHECKBOX_Y, 20, 20)
        )
        # Dialog / UI state
        self.save_dialog_active: bool = False
        self.save_input: str = ""
        self.overwrite_pending: str | None = None
        self.save_message: str = ""

        self.load_list_active: bool = False
        self.saved_maps: list[str] = []
        self.load_message: str = ""
        
    def save_map(self) -> None:
        # Backwards-compatible placeholder (use Open dialog)
        self.open_save_dialog()
                
    def load_map(self) -> None:
        # Backwards-compatible placeholder (use Load list)
        self.open_load_list()

    # --- Save / Load dialog UI and helpers ---
    def open_save_dialog(self) -> None:
        self.save_dialog_active = True
        self.save_input = "saved_map"
        self.overwrite_pending = None
        self.save_message = "Enter filename (no extension), press Enter to save."

    def perform_save_file(self, filename: str) -> None:
        import os
        if not filename:
            self.save_message = "Filename cannot be empty."
            return
        if not filename.endswith('.txt'):
            filename = f"{filename}.txt"
        path = os.path.join(os.getcwd(), filename)
        # If exists and not confirmed, set overwrite_pending
        if os.path.exists(path) and self.overwrite_pending != filename:
            self.overwrite_pending = filename
            self.save_message = f"File exists: {filename}. Click Confirm to overwrite."
            return

        try:
            all_entities = self.state_data.entity_list
            tile_entities: list = []
            for ent in all_entities.values():
                tile_comp = ent.get_component_safe(TileComponent) if hasattr(ent, 'get_component_safe') else None
                if tile_comp:
                    tile_entities.append(ent)

            tile_entities.sort(key=lambda e: cast(TileComponent, e.get_component(TileComponent)).tile_id)
            expected = MAP_WIDTH * MAP_HEIGHT

            with open(path, 'w', encoding='utf-8') as f:
                for entity in tile_entities:
                    tile_comp = cast(TileComponent, entity.get_component(TileComponent))
                    f.write(f"{int(tile_comp.tile_type)}\n")

            self.save_message = f"Saved: {filename} ({len(tile_entities)} tiles)"
            self.save_dialog_active = False
            self.overwrite_pending = None
        except Exception as e:
            self.save_message = f"Save failed: {e}"

    def open_load_list(self) -> None:
        import os
        cwd = os.getcwd()
        files = [f for f in os.listdir(cwd) if f.endswith('.txt')]
        files.sort()
        self.saved_maps = files
        self.load_list_active = True
        self.load_message = "Select a saved map to load."

    def perform_load_file(self, filename: str) -> None:
        import os
        path = os.path.join(os.getcwd(), filename)
        if not os.path.exists(path):
            self.load_message = f"File not found: {filename}"
            return

        try:
            with open(path, 'r', encoding='utf-8') as f:
                lines = [ln.strip() for ln in f.readlines() if ln.strip() != '']

            expected = MAP_WIDTH * MAP_HEIGHT
            if len(lines) < expected:
                self.load_message = f"Invalid map: expected {expected} lines, found {len(lines)}"
                return

            for y in range(MAP_HEIGHT):
                for x in range(MAP_WIDTH):
                    index = y * MAP_WIDTH + x
                    raw = lines[index]
                    try:
                        tile_type = int(raw)
                    except ValueError:
                        tile_type = 0
                    if tile_type not in MAP_TILE_COLORS:
                        tile_type = 0
                    self.state_data.set_map_tile(x, y, tile_type)
                    tile_entity = self.state_data.get_tile_entity_by_index(index)
                    if tile_entity:
                        try:
                            self.set_tile_type(tile_entity, tile_type)
                            self.set_tile_color(tile_entity, MAP_TILE_COLORS[tile_type])
                        except Exception:
                            pass

            self.load_message = f"Loaded: {filename}"
            self.load_list_active = False
        except Exception as e:
            self.load_message = f"Load failed: {e}"
        
    def switch_to_play_state(self) -> None:
        print("Switching to Play State")
        self.state_data.state_manager.change_state("PlayState", self.state_data)
        
    def add_tool(self, tool):
        self.tools.append(tool)

    def select_tool(self, tool_name, surface: pg.Surface) -> None:
        for tool in self.tools:
            if tool.name == tool_name:
                self.selected_tool = tool
                print(f"Selected tool: {tool_name}")
                return
        print(f"Tool {tool_name} not found")
    
            # Render tool preview when a tool is selected
        if (self.state_data.selected_tile and 
            self.state_data.selected_tile[0] == -1):
            
            tile_type = self.state_data.selected_tile[1]
            mouse_pos = pg.mouse.get_pos()
            tile_color = MAP_TILE_COLORS[tile_type]
            
            # Draw preview at mouse position
            pg.draw.rect(surface, tile_color, pg.Rect(mouse_pos[0], mouse_pos[1], TILE_SIZE, TILE_SIZE))
            
            # Draw outline for better visibility
            pg.draw.rect(surface, (0, 0, 0), pg.Rect(mouse_pos[0], mouse_pos[1], TILE_SIZE, TILE_SIZE), 1)
        
    def render_tool_preview(self, surface: pg.Surface) -> None:
        # Render tool preview when a tool is selected (half-size)
        if self.state_data.selected_tool is not None:
            half_size = TOOLBAR_TILE_SIZE
            tile_type = self.state_data.selected_tool
            mouse_pos = pg.mouse.get_pos()
            tile_color = MAP_TILE_COLORS[tile_type]

            # Draw preview at mouse position (centered)
            rect = pg.Rect(mouse_pos[0] - half_size // 2, mouse_pos[1] - half_size // 2, half_size, half_size)
            pg.draw.rect(surface, tile_color, rect)
            pg.draw.rect(surface, (0, 0, 0), rect, 1)
        
    def render_tools_panel(self, surface: pg.Surface) -> None:
        pg.draw.rect(surface, (220, 220, 220), self.tools_render_rect)
        # Render tiles arranged in dynamic columns
        half_size = TOOLBAR_TILE_SIZE
        spacing = TOOLBAR_TILE_SPACING
        cols = self.toolbar_tile_column_count
        for tile_type in range(len(MAP_TILE_COLORS)):
            col = tile_type % cols
            row = tile_type // cols
            x = self.tools_render_pos[0] + TOOLBAR_PADDING + col * spacing
            y = self.tools_render_pos[1] + TOOLBAR_PADDING + row * spacing
            tile_rect = pg.Rect(x, y, half_size, half_size)
            pg.draw.rect(surface, MAP_TILE_COLORS[tile_type], tile_rect)
            pg.draw.rect(surface, (0, 0, 0), tile_rect, 1)
            if self.state_data.show_tile_ids:
                font = pg.font.SysFont("Arial", 12)
                text_surf = font.render(str(tile_type), True, (0, 0, 0))
                surface.blit(text_surf, (tile_rect.x + half_size // 2 - text_surf.get_width() // 2,
                                         tile_rect.y + half_size // 2 - text_surf.get_height() // 2))
        
    def render(self, surface: pg.Surface) -> None:
        # Render professional toolbar UI
        self.play_state_button.render(surface)
        self.save_map_button.render(surface)
        self.load_map_button.render(surface)
        self.toggle_tile_id_checkbox.render(surface)
        self.render_tools_panel(surface)
        self.render_tool_preview(surface)

        # Draw save dialog overlay if active
        if self.save_dialog_active:
            self._render_save_dialog(surface)

        # Draw load list overlay if active
        if self.load_list_active:
            self._render_load_list(surface)

    def handle_mouse_motion(self, event: pg.event.Event) -> None:
        mouse_pos = pg.mouse.get_pos()
        game_boundary = pg.Rect(0, 0, GAME_WIDTH, GAME_HEIGHT)
        if not game_boundary.collidepoint(mouse_pos):
            self.state_data.hovered_tile = None
            self.hovered_entity = None
            return

        # Track hovered tile (grid coordinates)
        tile_x = int(mouse_pos[0] // TILE_SIZE)
        tile_y = int(mouse_pos[1] // TILE_SIZE)
        self.state_data.hovered_tile = (tile_x, tile_y)

        # Detect hovered entity separately
        self.hovered_entity = None
        for entity in self.state_data.entity_list.values():
            sprite_comp = cast(SpriteComponent, entity.get_component(SpriteComponent))
            position_comp = cast(PositionComponent, entity.get_component(PositionComponent))
            size_comp = cast(SizeComponent, entity.get_component(SizeComponent))
            if not position_comp or not size_comp:
                continue
            
            if not sprite_comp:
                shape, color = "rectangle", (20,20,180)
            else:
                shape, color = sprite_comp.shape, sprite_comp.color
                
            x, y = position_comp.x, position_comp.y
            width, height = size_comp.width, size_comp.height

            if shape != "rectangle":
                continue

            entity_rect = pg.Rect(x, y, width, height)
            if entity_rect.collidepoint(mouse_pos):
                self.hovered_entity = entity
                break

    def is_in_the_game_boundary(self, mouse_pos: tuple[int, int]) -> bool:
        game_boundary = pg.Rect(0, 0, GAME_WIDTH, GAME_HEIGHT)
        return game_boundary.collidepoint(mouse_pos)

    def is_in_tool_area(self, mouse_pos: tuple[int, int]) -> bool:
        tile_area = pg.Rect(TOOLBAR_LEFT, TOOLBAR_TILES_START_Y, TOOLBAR_WIDTH, TOOLBAR_HEIGHT - (TOOLBAR_TILES_START_Y - TOOLBAR_TOP))
        return tile_area.collidepoint(mouse_pos)

    def handle_mouse_left_click(self, event: pg.event.Event) -> None:
        mouse_pos = pg.mouse.get_pos()
        if self.is_in_the_game_boundary(mouse_pos):
            self.handle_mouse_left_click_game_area(event, mouse_pos)
        elif self.is_in_tool_area(mouse_pos):
            self.handle_mouse_left_click_tool_selection(event, mouse_pos)


    def handle_mouse_click(self, event: pg.event.Event) -> None:
        if event.button == 1:  # Left click
            self.handle_mouse_left_click(event)

    def handle_mouse_left_click_game_area(self, event: pg.event.Event, mouse_pos: tuple[int, int]) -> None:
            hovered_tile = self.state_data.hovered_tile 
            if hovered_tile:
                x, y = hovered_tile
                tile_type = self.state_data.selected_tool
                if tile_type is None:
                    return
                self.state_data.set_map_tile(x, y, tile_type)
                
                # Get Tile Entity
                tile_index = y * MAP_WIDTH + x
                tile_index_entity = self.state_data.get_tile_entity_by_index(tile_index)
                if tile_index_entity:
                    tile_component = cast(TileComponent, tile_index_entity.get_component(TileComponent))
                    if tile_component:
                        self.set_tile_type(tile_index_entity, tile_type)
                        self.set_tile_color(tile_index_entity, MAP_TILE_COLORS[tile_type])
                        print(f"Set tile at ({x}, {y}) to type {tile_type} on entity ID {tile_index_entity.id}")
                    

    def handle_mouse_left_click_tool_selection(self, event: pg.event.Event, mouse_pos: tuple[int, int]) -> None:
        tool_area = self.tools_render_rect
        
        if not tool_area.collidepoint(mouse_pos):
            return

        # Account for 10px padding from panel edge
        relative_x = mouse_pos[0] - self.tools_render_pos[0] - TOOLBAR_PADDING
        relative_y = mouse_pos[1] - self.tools_render_pos[1] - TOOLBAR_PADDING

        if relative_x < 0 or relative_y < 0:
            return

        half_size = TOOLBAR_TILE_SIZE
        spacing = TOOLBAR_TILE_SPACING
        cols = self.toolbar_tile_column_count

        col = int(relative_x // spacing)
        row = int(relative_y // spacing)

        pos_in_slot_x = int(relative_x % spacing)
        pos_in_slot_y = int(relative_y % spacing)

        # If click is in the gap area, ignore
        if pos_in_slot_x >= half_size or pos_in_slot_y >= half_size:
            return

        tile_type = row * cols + col
        print(f"Tool selected: {tile_type} at position {relative_x, {relative_y}}")

        if 0 <= tile_type < len(MAP_TILE_COLORS):
            self.state_data.selected_tool = tile_type

    # def update_selection_label(self) -> None:
    #     """Update the label text based on what's currently selected."""
    #     if self.state_data.selected_tile_entity is not None:
    #         # Entity selected - show entity info
    #         self.label.set_text(f"Selected Entity: ID {self.state_data.selected_tile_entity.id}")
    #     elif self.state_data.selected_tile is not None:
    #         # Tile selected - show tile coordinates
    #         x, y = self.state_data.selected_tile
    #         if x != -1:  # Not a tool selection
    #             # Get tile type from map data
    #             if (0 <= x < MAP_WIDTH and 0 <= y < MAP_HEIGHT):
    #                 tile_type = self.state_data.map_data[y][x]
    #                 self.label.set_text(f"Selected Tile: ({x}, {y}) Type: {tile_type}")
    #             else:
    #                 self.label.set_text(f"Selected Tile: ({x}, {y})")
    #         else:
    #             # Tool selected
    #             tool_type = self.state_data.selected_tile[1]
    #             self.label.set_text(f"Selected Tool: Type {tool_type}")
    #     else:
    #         # Nothing selected
    #         self.label.set_text("Level Editor")

    def handle_event(self, event: pg.event.Event) -> None:
        if event.type == pg.MOUSEMOTION:
            self.handle_mouse_motion(event)
        elif event.type == pg.MOUSEBUTTONDOWN:
            # Intercept clicks when dialogs are open
            if self.save_dialog_active:
                self._handle_save_click(event)
                return
            if self.load_list_active:
                self._handle_load_click(event)
                return
            self.handle_mouse_click(event)

        elif event.type == pg.KEYDOWN:
            if self.save_dialog_active:
                self._handle_save_key(event)
                return

        # Handle all buttons and controls
        self.play_state_button.handle_event(event)
        self.save_map_button.handle_event(event)
        self.load_map_button.handle_event(event)
        self.toggle_tile_id_checkbox.handle_event(event)
        self.state_data.show_tile_ids = self.toggle_tile_id_checkbox.is_checked()

    # --- Dialog event/render helpers ---
    def _render_save_dialog(self, surface: pg.Surface) -> None:
        # Simple centered dialog
        dialog_rect = pg.Rect(DIALOG_SAVE_RECT)
        pg.draw.rect(surface, (245, 245, 245), dialog_rect)
        pg.draw.rect(surface, (0, 0, 0), dialog_rect, 2)
        font = pg.font.SysFont("Arial", 14)
        title = font.render("Save Map", True, (0, 0, 0))
        surface.blit(title, (dialog_rect.x + 10, dialog_rect.y + 8))

        # Input box
        input_box = pg.Rect(dialog_rect.x + 10, dialog_rect.y + 36, dialog_rect.width - 20, 28)
        pg.draw.rect(surface, (255, 255, 255), input_box)
        pg.draw.rect(surface, (0, 0, 0), input_box, 1)
        input_text = font.render(self.save_input, True, (0, 0, 0))
        surface.blit(input_text, (input_box.x + 6, input_box.y + 4))

        # Instructions / message
        msg = font.render(self.save_message, True, (80, 80, 80))
        surface.blit(msg, (dialog_rect.x + 10, dialog_rect.y + 72))

        # Confirm / Cancel hints
        hint = font.render("Enter = Save    Esc = Cancel", True, (100, 100, 100))
        surface.blit(hint, (dialog_rect.x + 10, dialog_rect.y + 92))

    def _handle_save_key(self, event: pg.event.Event) -> None:
        if event.key == pg.K_ESCAPE:
            self.save_dialog_active = False
            self.save_message = "Save canceled."
            self.overwrite_pending = None
            return
        if event.key in (pg.K_RETURN, pg.K_KP_ENTER):
            # Attempt save
            if self.overwrite_pending:
                # confirmation click required - but Enter will confirm
                self.perform_save_file(self.overwrite_pending)
            else:
                self.perform_save_file(self.save_input)
            return
        if event.key == pg.K_BACKSPACE:
            self.save_input = self.save_input[:-1]
            return
        # Append printable characters
        if hasattr(event, 'unicode') and event.unicode:
            ch = event.unicode
            if ch.isprintable():
                self.save_input += ch

    def _handle_save_click(self, event: pg.event.Event) -> None:
        # Click outside dialog cancels
        mx, my = event.pos
        dialog_rect = pg.Rect(DIALOG_SAVE_RECT)
        if not dialog_rect.collidepoint((mx, my)):
            self.save_dialog_active = False
            self.save_message = "Save canceled."
            self.overwrite_pending = None

    def _render_load_list(self, surface: pg.Surface) -> None:
        dialog_rect = pg.Rect(DIALOG_LOAD_RECT)
        pg.draw.rect(surface, (245, 245, 245), dialog_rect)
        pg.draw.rect(surface, (0, 0, 0), dialog_rect, 2)
        font = pg.font.SysFont("Arial", 14)
        title = font.render("Load Map", True, (0, 0, 0))
        surface.blit(title, (dialog_rect.x + 10, dialog_rect.y + 8))

        # list area
        list_start_y = dialog_rect.y + 36
        item_h = 22
        for idx, fname in enumerate(self.saved_maps[:6]):
            item_rect = pg.Rect(dialog_rect.x + 10, list_start_y + idx * item_h, dialog_rect.width - 20, item_h - 4)
            pg.draw.rect(surface, (255, 255, 255), item_rect)
            pg.draw.rect(surface, (0, 0, 0), item_rect, 1)
            txt = font.render(fname, True, (0, 0, 0))
            surface.blit(txt, (item_rect.x + 4, item_rect.y + 3))

        msg = font.render(self.load_message, True, (80, 80, 80))
        surface.blit(msg, (dialog_rect.x + 10, dialog_rect.y + dialog_rect.height - 24))

    def _handle_load_click(self, event: pg.event.Event) -> None:
        mx, my = event.pos
        dialog_rect = pg.Rect(DIALOG_LOAD_RECT)
        if not dialog_rect.collidepoint((mx, my)):
            self.load_list_active = False
            self.load_message = "Load canceled."
            return
        list_start_y = dialog_rect.y + 36
        item_h = 22
        for idx, fname in enumerate(self.saved_maps[:6]):
            item_rect = pg.Rect(dialog_rect.x + 10, list_start_y + idx * item_h, dialog_rect.width - 20, item_h - 4)
            if item_rect.collidepoint((mx, my)):
                self.perform_load_file(fname)
                return

