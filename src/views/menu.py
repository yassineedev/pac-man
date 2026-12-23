"""Draw the main menu."""

from enum import Enum
import pygame

TITLE_COLOR = (255, 255, 0)
ITEM_COLOR = (255, 255, 255)
SELECTED_COLOR = (255, 255, 0)


class MenuAction(Enum):
    """The choices of the main menu."""
    START = "Start Game" 
    HIGHSCORES = "Highscores"
    INSTRUCTIONS = "Instructions"
    EXIT = "Exit"


class MainMenu:
    """Show choices before the game starts."""
    def __init__(self) -> None:
        """Starting with the first item selected."""
        self.items = list(MenuAction)
        self.selected = 0
        self.title_font = pygame.font.Font(None, 96)
        self.item_font =  pygame.font.Font(None, 48)

    def draw(self, screen: pygame.Surface) -> None:
        """Draw the menu."""
        screen.fill((0, 0, 0))
        width = screen.get_width()
        height = screen.get_height()
        center_x = width // 2
        title = self.title_font.render("PAC-MAN", True, TITLE_COLOR)
        screen.blit(title, title.get_rect(center=(center_x, height // 4)))
        for i, item in enumerate(self.items):
            if i == self.selected:
                color = SELECTED_COLOR
                label = "> " + item.value
            else:
                color = ITEM_COLOR
                label = item.value
            image = self.item_font.render(label, True, color)
            y = height // 2 + i * (height // 10)
            screen.blit(image, image.get_rect(
                center=(center_x, y)))

    def handle_input(self, key: str) -> MenuAction | None:
        """move the menu key, or return the chosen action."""
        if key == "up" or key == "w":
            self.selected = (self.selected - 1) % len(self.items)
        if key == "down" or key == "s":
            self.selected = (self.selected + 1) % len(self.items)
        if key == "return" or key == "space":
            return self.items[self.selected]
        return None
