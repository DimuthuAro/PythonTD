import dis

import pygame as pg
import os

from sklearn.preprocessing import scale

class SpriteLoader:
    def __init__(self) -> None:
        self.sprite_dir: str = "./assets/sprites/"
        self.sprites_path_list: list[str] = []
        self.sprites: dict[str, pg.Surface] = {}
        self._test_directory_exists(self.sprite_dir)
        self._test_sprites_exist()
        self._test_sprites_loding()
        self._load_sprites()
        self._scale_sprites(64)
    
    def _test_directory_exists(self, directory: str):
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"Created missing directory: {directory}")
        else:
            print(f"Directory exists: {directory}")
            
    def _test_sprites_exist(self):
        # Get a list of all files in the sprite directory
        sprite_files = os.listdir(self.sprite_dir)
        print(f"Found {(sprite_files)} files in the sprite directory.")
        
    def _test_sprites_loding(self):
        # Attempt to load each sprite file to ensure they are valid
        for filename in os.listdir(self.sprite_dir):
            if filename.endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif')):
                try:
                    sprite_path = os.path.join(self.sprite_dir, filename)
                    pg.image.load(sprite_path)
                    print(f"Successfully loaded sprite: {filename}")
                except Exception as e:
                    print(f"Error loading sprite {filename}: {e}")
                    
    def _load_sprites(self):
        # Load all sprites into a dictionary for easy access
        for filename in os.listdir(self.sprite_dir):
            if filename.endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif')):
                try:
                    sprite_path = os.path.join(self.sprite_dir, filename)
                    self.sprites_path_list.append(sprite_path)
                    self.sprites[filename] = pg.image.load(sprite_path)
                except Exception as e:
                    print(f"Error loading sprite {filename}: {e}")
                print(f"Loaded sprites paths): {self.sprites_path_list}")
        
            
    def _scale_sprites(self, tile_size: int):
        # Scale all loaded sprites to fit the tile size
        for name, sprite in self.sprites.items():
            self.sprites[name] = pg.transform.scale(sprite, (tile_size, tile_size))
        
        
    def get_sprites(self) -> dict[str, pg.Surface]:
        return self.sprites
    
    def get_sprite(self, sprite_name: str, scale: float = 1.0) -> pg.Surface:
        sprite_name = sprite_name + ".png"
        
        if sprite_name not in self.sprites:
            raise ValueError(f"Sprite {sprite_name} not found in loaded sprites.")
        
        if not self.sprites or self.sprites[sprite_name] is None:
            raise ValueError(f"Sprite {sprite_name} is not loaded properly.")
        
        sprite = self.sprites.get(sprite_name)
        
        
        if sprite is None:
            raise ValueError(f"Sprite {sprite_name} not found in loaded sprites.")

        sprite = pg.transform.scale(sprite, (int(sprite.get_width() * scale), int(sprite.get_height() * scale)))

        return sprite
            
            
if __name__ == "__main__":
    loader = SpriteLoader()
    loader._test_directory_exists(loader.sprite_dir)
    loader._test_sprites_exist()
    loader._test_sprites_loding()
    loader._load_sprites()
    loader._scale_sprites(64)
    pg.init()
    
    display = pg.display.set_mode((800, 600))
    pg.display.set_caption("Sprite Loader Test")
    clock = pg.time.Clock()
    running = True
    
    while running:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                running = False
        
        display.fill((255, 255, 255))
        
        # Display loaded sprites for testing
        x, y = 50, 50
        for sprite_name, sprite in loader.sprites.items():
            display.blit(sprite, (x, y))
            x += sprite.get_width() + 10  # Move to the right for the next sprite
        
        pg.display.flip()
        clock.tick(60)