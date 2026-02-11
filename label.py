import pygame as pg

class Label:
    def __init__(self, text: str, position: tuple[int, int], font: pg.font.Font, 
                 color: tuple[int, int, int], word_wrap: bool = False, 
                 multiline: bool = False) -> None:
        self.text = text
        self.position = position
        self.font = font
        self.color = color
        self.word_wrap = word_wrap
        self.multiline = multiline
        self.label_width = 200 if word_wrap else None
        self.multilined_text = ""
        self.lines = []  # Store lines for rendering
        self.line_height = 0  # For multiline spacing
        
        # Initialize based on settings
        if word_wrap:
            self.convert_word_wrap()
            self.prepare_multiline_surfaces()
        elif multiline:
            self.prepare_multiline_surfaces()
        else:
            self.text_surf = self.font.render(self.text, True, self.color)
            self.text_rect = self.text_surf.get_rect(topleft=self.position)
        
    def convert_word_wrap(self) -> None:
        """Convert text to word-wrapped format"""
        words = self.text.split(' ')
        lines = []
        current_line = ""
        
        for word in words:
            test_line = f"{current_line} {word}" if current_line else word
            test_surf = self.font.render(test_line, True, self.color)
            
            if test_surf.get_width() <= self.label_width:
                current_line = test_line
            else:
                if current_line:  # Only add if current_line has content
                    lines.append(current_line)
                current_line = word
        
        # Add the last line
        if current_line:
            lines.append(current_line)
            
        self.multilined_text = '\n'.join(lines)
        self.lines = lines
        
    def prepare_multiline_surfaces(self) -> None:
        """Prepare surfaces for multiline text"""
        if self.word_wrap and not self.multilined_text:
            self.convert_word_wrap()
        
        # Split text into lines
        if self.word_wrap:
            lines = self.lines
        else:
            lines = self.text.split('\n') if self.multiline else [self.text]
        
        self.lines_surf = []
        max_width = 0
        self.line_height = self.font.get_linesize()
        
        for line in lines:
            line_surf = self.font.render(line, True, self.color)
            self.lines_surf.append(line_surf)
            max_width = max(max_width, line_surf.get_width())
        
        # Calculate total height
        total_height = len(self.lines_surf) * self.line_height
        self.text_rect = pg.Rect(self.position, (max_width, total_height))
        
    def render(self, surface: pg.Surface) -> None:
        """Render the label on the given surface"""
        if self.multiline or self.word_wrap:
            if not hasattr(self, 'lines_surf'):
                self.prepare_multiline_surfaces()
                
            y_offset = 0
            for line_surf in self.lines_surf:
                line_rect = line_surf.get_rect(
                    topleft=(self.position[0], self.position[1] + y_offset)
                )
                surface.blit(line_surf, line_rect)
                y_offset += self.line_height
        else:
            surface.blit(self.text_surf, self.text_rect)
        
    def set_text(self, new_text: str) -> None:
        """Update the text content"""
        self.text = new_text
        
        if self.word_wrap:
            self.convert_word_wrap()
            self.prepare_multiline_surfaces()
        elif self.multiline:
            self.prepare_multiline_surfaces()
        else:
            self.text_surf = self.font.render(self.text, True, self.color)
            self.text_rect = self.text_surf.get_rect(topleft=self.position)
    
    def set_label_width(self, width: int) -> None:
        """Set the width for word wrapping"""
        self.label_width = width
        if self.word_wrap:
            self.convert_word_wrap()
            self.prepare_multiline_surfaces()
    
    def get_rect(self) -> pg.Rect:
        """Get the bounding rectangle of the label"""
        return self.text_rect
    
    def get_height(self) -> int:
        """Get the total height of the label"""
        if hasattr(self, 'text_rect'):
            return self.text_rect.height
        return 0