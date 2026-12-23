"""Other game screens."""

from abc import ABC, abstractmethod
from enum import Enum
import pygame
import string


TITLE_COLOR = (255, 255, 0)
ITEM_COLOR = (255, 255, 255)
SELECTED_COLOR = (255, 255, 0)
ALLOWED_CHARS = string.ascii_letters + string.digits + " "
MAX_LEN = 10


class Screen(ABC):
    """A base class for game screens."""

    @abstractmethod
    def draw(self, screen: pygame.Surface) -> None:
        """Draw this screen."""
        pass


class PauseAction(Enum):
    """The choices of the pause menu."""
    RESUME = "Resume"
    MAIN_MENU = "Main Menu"


class PauseScreen(Screen):
    """Show the pause screen."""
    def __init__(self) -> None:
        self.items = list(PauseAction)
        self.selected = 0
        self.title_font = pygame.font.Font(None, 96)
        self.item_font = pygame.font.Font(None, 48)

    def handle_input(self, key: str) -> PauseAction | None:
        """handle the key movements"""
        if key == "up" or key == "w":
            self.selected = (self.selected - 1) % len(self.items)
        if key == "down" or key == "s":
            self.selected = (self.selected + 1) % len(self.items)
        if key == "return" or key == "space":
            return self.items[self.selected]
        return None

    def draw(self, screen: pygame.Surface) -> None:
        """Draw the pause screen."""
        overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        screen.blit(overlay, (0, 0))
        title = self.title_font.render("PAUSED", True, TITLE_COLOR)
        width = screen.get_width()
        center_x = width // 2
        height = screen.get_height()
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


class EndScreen(Screen):
    """Show the win or game-over screen."""
    def __init__(self) -> None:
        self.name = " "
        self.score = 0
        self.won = False
        self.title_font = pygame.font.Font(None, 96)
        self.item_font = pygame.font.Font(None, 48)
        self.hint_font = pygame.font.Font(None, 32)

    def set_up(self, score: int, won: bool) -> None:
        """Prepare the screen for a new end of game."""
        self.name = ""
        self.score = score
        self.won = won

    def handle_input(self, key: str, char: str) -> str | None:
        """Edit the name. Return it when the player confirms."""
        if key == "backspace":
            self.name = self.name[:-1]
        elif key == "return":
            if self.name.strip():
                return self.name.strip()
        elif len(char) == 1 and char in ALLOWED_CHARS:
            if len(self.name) < MAX_LEN:
                self.name += char
        return None

    def draw(self, screen: pygame.Surface) -> None:
        """Draw the victory or game-over screen."""
        screen.fill((0, 0, 0))
        width = screen.get_width()
        height = screen.get_height()
        center_x = width // 2
        title_text = "VICTORY" if self.won else "GAME OVER"
        title = self.title_font.render(
            title_text, True, TITLE_COLOR
        )
        screen.blit(
            title,
            title.get_rect(center=(center_x, height // 4)),
        )
        score_text = self.item_font.render(
            f"Your Score: {self.score}", True, ITEM_COLOR
        )
        screen.blit(
            score_text,
            score_text.get_rect(center=(center_x, height // 2 - 40)),
        )
        instruction = self.item_font.render(
            "Enter your name:", True, ITEM_COLOR
        )
        screen.blit(
            instruction,
            instruction.get_rect(center=(center_x, height // 2 + 30)),
        )
        name_text = self.item_font.render(
            self.name + "_", True, SELECTED_COLOR
        )
        screen.blit(
            name_text,
            name_text.get_rect(center=(center_x, height // 2 + 90)),
        )
        hint = self.hint_font.render(
            "Press ENTER to save your score",
            True,
            ITEM_COLOR,
        )
        screen.blit(
            hint,
            hint.get_rect(center=(center_x, height - 70)),
        )


class HelpScreen(Screen):
    """Show how to play."""

    def draw(self, screen: pygame.Surface) -> None:
        """Draw the instructions screen."""
        screen.fill((0, 0, 0))

        width = screen.get_width()
        height = screen.get_height()
        center_x = width // 2

        title_size = max(28, min(72, height // 8))
        item_size = max(16, min(36, height // 22, width // 22))
        hint_size = max(16, min(28, height // 28))

        title_font = pygame.font.Font(None, title_size)
        item_font = pygame.font.Font(None, item_size)
        hint_font = pygame.font.Font(None, hint_size)

        title = title_font.render(
            "HOW TO PLAY", True, TITLE_COLOR
        )
        screen.blit(
            title,
            title.get_rect(center=(center_x, height // 8)),
        )
        instructions = [
            "CONTROLS",
            "Move: Arrow Keys or WASD",
            "Pause / Resume: ESC",
            "Eat all pacgums to complete a level",
            "Power pacgums make ghosts edible",
            "Avoid normal ghosts or lose a life",
            "Finish all levels to win the game",
            "CHEAT MODE",
            "I - Invincibility",
            "F - Freeze / Unfreeze Ghosts",
            "E - Extra Life",
            "P - Fast Player",
            "L - Skip Level",
        ]
        start_y = height * 22 // 100
        spacing = height * 5 // 100
        for index, instruction in enumerate(instructions):
            image = item_font.render(
                instruction, True, ITEM_COLOR
            )
            y = start_y + index * spacing

            screen.blit(
                image,
                image.get_rect(center=(center_x, y)),
            )
        hint = hint_font.render(
            "Press ESC to return to menu",
            True,
            SELECTED_COLOR,
        )
        screen.blit(
            hint,
            hint.get_rect(center=(center_x, height * 92 // 100)),
        )


class HighScoreScreen(Screen):
    """Show the best scores."""
    def __init__(self) -> None:
        """initialize the scores data struct."""
        self.scores: list[tuple[str, int]] = []

    def set_up(self, scores: list[tuple[str, int]]) -> None:
        """Receive the top 10 highscores from the game engine."""
        self.scores = scores[:10]

    def draw(self, screen: pygame.Surface) -> None:
        """Draw the highscore screen."""
        screen.fill((0, 0, 0))
        width = screen.get_width()
        height = screen.get_height()
        center_x = width // 2
        title_size = max(28, min(72, height // 8))
        item_size = max(16, min(36, height // 21, width // 16))
        hint_size = max(16, min(28, height // 28))
        title_font = pygame.font.Font(None, title_size)
        item_font = pygame.font.Font(None, item_size)
        hint_font = pygame.font.Font(None, hint_size)
        title = title_font.render(
            "HIGH SCORES", True, TITLE_COLOR
        )
        screen.blit(
            title,
            title.get_rect(center=(center_x, height // 8))
        )
        # handling empty scores
        if not self.scores:
            message = item_font.render(
                "No highscores yet!", True, ITEM_COLOR
            )
            screen.blit(
                message,
                message.get_rect(center=(center_x, height // 2))
            )
        else:
            # the highscores will be in a table so we need cols positions
            rank_x = width // 5
            name_x = width // 3
            score_x = width * 4 // 5
            start_y = height // 4
            spacing = height * 57 // 1000
            for index, (name, score) in enumerate(self.scores):
                y = start_y + index * spacing
                rank_text = item_font.render(
                    f"{index + 1}.", True, SELECTED_COLOR
                )
                name_text = item_font.render(
                    name, True, ITEM_COLOR
                )
                score_text = item_font.render(
                    str(score), True, ITEM_COLOR
                )
                screen.blit(
                    rank_text,
                    rank_text.get_rect(midleft=(rank_x, y))
                )
                screen.blit(
                    name_text,
                    name_text.get_rect(midleft=(name_x, y))
                )
                screen.blit(
                    score_text,
                    score_text.get_rect(midright=(score_x, y))
                )
        hint = hint_font.render(
            "Press ESC to return to menu",
            True,
            ITEM_COLOR,
        )
        screen.blit(
            hint,
            hint.get_rect(center=(center_x, height * 9 // 10)),
        )
