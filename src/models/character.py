from abc import ABC, abstractmethod

from src.shared.game_data import Direction, PlayerData, Position
from src.models.maze import Maze
from src.shared.errors import BackendError


class Character(ABC):
    """Base class for all moving characters."""

    def __init__(self, start: Position, direction: Direction) -> None:
        self.position: Position = start
        self.previous_position: Position = start
        self.start_position: Position = start
        self.direction = direction

    @abstractmethod
    def choose_move(self, player: PlayerData) -> Direction:
        """Choose the next direction."""
        pass

    def move(self, direction: Direction, maze: Maze) -> None:
        """Move one cell if there is no wall."""
        if not isinstance(direction, Direction):
            raise BackendError("The character direction is not valid.")
        if not isinstance(maze, Maze):
            raise BackendError("The character has no valid maze.")
        x, y = self.position.x, self.position.y

        if not maze.can_move(x, y, direction.value):
            return

        offsets = {
            Direction.UP: (0, -1),
            Direction.DOWN: (0, 1),
            Direction.LEFT: (-1, 0),
            Direction.RIGHT: (1, 0),
        }

        dx, dy = offsets[direction]

        self.previous_position = self.position
        self.position = Position(x + dx, y + dy)
        self.direction = direction

    def return_to_start(self) -> None:
        """Reset character position."""
        self.position = self.start_position
        self.previous_position = self.start_position

    def visual_position(self, progress: float) -> tuple[float, float]:
        """Return where the character is between its last two cells."""
        start, end = self.previous_position, self.position
        return (
            start.x + (end.x - start.x) * progress,
            start.y + (end.y - start.y) * progress,
        )
