import random
from abc import ABC, abstractmethod

from src.models.character import Character
from src.models.maze import Maze
from src.services.pathfinding import BFS
from src.shared.game_data import (
    Direction,
    GhostStatu,
    Position,
    PlayerData,
)


class Ghost(Character, ABC):
    """Base class for all ghosts."""

    def __init__(
        self,
        start: Position,
        color: str,
        maze: Maze,
    ) -> None:
        super().__init__(start, Direction.LEFT)

        self.color = color
        self.maze = maze
        self.pathfinder = BFS()

        self.state = GhostStatu.NORMAL
        self.respawn_delay = 2.0
        self.respawn_time_left = 0.0

    def choose_move(self, player: PlayerData) -> Direction:
        """Choose movement based on ghost state."""
        if self.state == GhostStatu.WEAK:
            return self.run_away(player.position)
        if self.state == GhostStatu.EATEN:
            return self.direction
        return self.chase(player)

    @abstractmethod
    def chase(self, player: PlayerData) -> Direction:
        """Define the unique movement strategy."""
        pass

    def run_away(self, player_position: Position) -> Direction:
        """Run away from Pac-Man when weak."""
        #  here i get the possible position for the ghost
        possible_position = self.get_valid_directions()
        if not possible_position:
            return self.direction
        # here am going to implement manhatten algorithm
        distance = -1
        valid_direction = None
        for n in possible_position:
            n_direction = self.get_next_position(n)
            dist = self.get_distance(player_position, n_direction)
            if dist >= distance:
                valid_direction = n
                distance = dist
        return valid_direction

    def go_to_position(self, target: Position) -> Direction:
        """Find a direction using BFS."""
        pass

    def get_valid_directions(self) -> list[Direction]:
        """Return all valid movement directions."""
        moves = []
        for d in Direction:
            if self.maze.can_move(
                self.position.x, self.position.y,
                d.value
            ):
                moves.append(d)
        return moves

    def get_next_position(self, direction: Direction) -> Position:
        """Calculate the next position."""
        p = self.position
        if direction == Direction.RIGHT:
            p = Position(self.position.x + 1, self.position.y)
        elif direction == Direction.LEFT:
            p = Position(self.position.x - 1, self.position.y)
        elif direction == Direction.UP:
            p = Position(self.position.x, self.position.y - 1)
        elif direction == Direction.DOWN:
            p = Position(self.position.x, self.position.y + 1)
        return p

    def get_direction_from_position(self, position: Position) -> Direction:
        """Get the direction from the next path position."""
        difference_x = position.x - self.position.x
        difference_y = position.y - self.position.y
        if difference_x == 1:
            return Direction.RIGHT
        if difference_x == -1:
            return Direction.LEFT
        if difference_y == 1:
            return Direction.DOWN
        if difference_y == -1:
            return Direction.UP
        return self.direction

    def get_distance(
        self,
        position: Position,
        target: Position,
    ) -> int:
        """Calculate Manhattan distance."""
        return abs(position.x - target.x) + abs(position.y - target.y)

    def get_position_ahead(
        self,
        player: PlayerData,
        cells: int,
    ) -> Position:
        """Find a position ahead of Pac-Man."""
        x, y = player.position.x, player.position.y
        # here i should check for the direction of the player
        if player.direction == Direction.LEFT:
            x -= cells
        elif player.direction == Direction.RIGHT:
            x += cells
        elif player.direction == Direction.UP:
            y -= cells
        elif player.direction == Direction.DOWN:
            y += cells
        x = max(0, min(x, self.maze.width - 1))
        y = max(0, min(y, self.maze.height - 1))
        return Position(x, y)

    def make_weak(self) -> None:
        if self.state == GhostStatu.NORMAL:
            self.state = GhostStatu.WEAK

    def make_normal(self) -> None:
        self.state = GhostStatu.NORMAL

    def get_eaten(self) -> None:
        self.state = GhostStatu.EATEN
        self.respawn_time_left = self.respawn_delay

    def update_respawn(self, dt: float) -> None:
        if self.state != GhostStatu.EATEN:
            return
        self.position = self.start_position
        if dt < 0:
            return
        self.respawn_time_left -= dt
        if self.respawn_time_left <= 0:
            self.respawn_time_left = 0
            self.make_normal()

    def reset(self) -> None:
        self.return_to_start()
        self.make_normal()
        self.respawn_time_left = 0


class FirstGhost(Ghost):
    """Chase Pac-Man directly."""
    def __init__(
                self,
                start: Position,
                color: str,
                maze: Maze
    ):
        super().__init__(start, color, maze)

    def chase(self, player: PlayerData) -> Direction:
        """Chase the player directly"""
        p = player.position
        path = self.pathfinder.find_path(self.position, p, self.maze)
        if not path or len(path) < 2:
            return self.direction
        next_p = path[1]
        return self.get_direction_from_position(next_p)


class SecondGhost(Ghost):
    """Target 2 cells ahead of Pac-Man."""
    def __init__(
            self,
            start: Position,
            color: str,
            maze: Maze
    ):
        super().__init__(start, color, maze)

    def chase(self, player: PlayerData) -> Direction:
        """Find path to the player ahead of 2 cells"""
        p = self.get_position_ahead(player, 2)
        path = self.pathfinder.find_path(self.position, p, self.maze)
        if not path or len(path) < 2:
            path = self.pathfinder.find_path(
                self.position,
                player.position,
                self.maze,
            )
        if not path or len(path) < 2:
            return self.direction
        next_p = path[1]
        return self.get_direction_from_position(next_p)


class ThirdGhost(Ghost):
    """Target 3 cells ahead of Pac-Man."""
    def __init__(
                self,
                start: Position,
                color: str,
                maze: Maze
    ):
        super().__init__(start, color, maze)

    def chase(self, player: PlayerData) -> Direction:
        """ find path to the player ahead of 3 cells"""
        p = self.get_position_ahead(player, 3)
        path = self.pathfinder.find_path(self.position, p, self.maze)
        if not path or len(path) < 2:
            path = self.pathfinder.find_path(
                self.position,
                player.position,
                self.maze,
            )
        if not path or len(path) < 2:
            return self.direction
        next_p = path[1]
        return self.get_direction_from_position(next_p)


class FourthGhost(Ghost):
    """Move randomly."""
    def __init__(
            self,
            start: Position,
            color: str,
            maze: Maze
    ):
        super().__init__(start, color, maze)

    def chase(self, player: PlayerData) -> Direction:
        directions = self.get_valid_directions()
        if not directions:
            return self.direction
        return random.choice(directions)
