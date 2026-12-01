"""Ghost classes for the Pac-Man game."""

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
        """Choose movement depending on the ghost state."""

        if self.state == GhostStatu.WEAK:
            return self.run_away(player.position)

        if self.state == GhostStatu.EATEN:
            return self.direction

        return self.chase(player)

    @abstractmethod
    def chase(self, player: PlayerData) -> Direction:
        """Define the unique chasing strategy."""
        pass

    def run_away(self, player_position: Position) -> Direction:
        """Choose the direction farthest from Pac-Man."""

        directions = self.get_valid_directions()

        if not directions:
            return self.direction

        best_direction = directions[0]
        max_distance = -1

        for direction in directions:
            next_position = self.get_next_position(direction)

            distance = self.get_distance(
                player_position,
                next_position,
            )

            if distance > max_distance:
                max_distance = distance
                best_direction = direction

        return best_direction

    def go_to_position(
        self,
        target: Position,
        fallback: Position | None = None,
    ) -> Direction:
        """Find the next direction using BFS."""

        path = self.pathfinder.find_path(
            self.position,
            target,
            self.maze,
        )

        if (not path or len(path) < 2) and fallback is not None:
            path = self.pathfinder.find_path(
                self.position,
                fallback,
                self.maze,
            )

        if not path or len(path) < 2:
            return self.direction

        return self.get_direction_from_position(path[1])

    def get_valid_directions(self) -> list[Direction]:
        """Return directions without walls."""

        moves = []

        for direction in Direction:
            if self.maze.can_move(
                self.position.x,
                self.position.y,
                direction.value,
            ):
                moves.append(direction)

        return moves

    def get_next_position(self, direction: Direction) -> Position:
        """Calculate the next position without moving."""

        x = self.position.x
        y = self.position.y

        if direction == Direction.RIGHT:
            x += 1
        elif direction == Direction.LEFT:
            x -= 1
        elif direction == Direction.UP:
            y -= 1
        elif direction == Direction.DOWN:
            y += 1

        return Position(x, y)

    def get_direction_from_position(
        self,
        position: Position,
    ) -> Direction:
        """Convert the next position into a direction."""

        dx = position.x - self.position.x
        dy = position.y - self.position.y

        if dx == 1 and dy == 0:
            return Direction.RIGHT
        if dx == -1 and dy == 0:
            return Direction.LEFT
        if dx == 0 and dy == 1:
            return Direction.DOWN
        if dx == 0 and dy == -1:
            return Direction.UP

        return self.direction

    def get_distance(
        self,
        position: Position,
        target: Position,
    ) -> int:
        """Calculate Manhattan distance."""

        return (
            abs(position.x - target.x)
            + abs(position.y - target.y)
        )

    def get_position_ahead(
        self,
        player: PlayerData,
        cells: int,
    ) -> Position:
        """Calculate a target ahead of Pac-Man."""

        x = player.position.x
        y = player.position.y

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
        """Make a normal ghost edible."""

        if self.state == GhostStatu.NORMAL:
            self.state = GhostStatu.WEAK

    def make_normal(self) -> None:
        """Restore a weak ghost to normal."""

        if self.state == GhostStatu.WEAK:
            self.state = GhostStatu.NORMAL

    def get_eaten(self) -> None:
        """Mark a weak ghost as eaten."""

        if self.state != GhostStatu.WEAK:
            return

        self.state = GhostStatu.EATEN
        self.respawn_time_left = self.respawn_delay
        self.return_to_start()

    def update_respawn(self, dt: float) -> None:
        """Update the eaten ghost's respawn timer."""

        if self.state != GhostStatu.EATEN or dt < 0:
            return

        self.respawn_time_left -= dt

        if self.respawn_time_left <= 0:
            self.respawn_time_left = 0.0
            self.state = GhostStatu.NORMAL

    def reset(self) -> None:
        """Reset the ghost completely."""

        self.return_to_start()
        self.state = GhostStatu.NORMAL
        self.respawn_time_left = 0.0


class FirstGhost(Ghost):
    """Chase Pac-Man directly."""

    def chase(self, player: PlayerData) -> Direction:
        return self.go_to_position(player.position)


class SecondGhost(Ghost):
    """Target 2 cells ahead of Pac-Man."""

    def chase(self, player: PlayerData) -> Direction:
        target = self.get_position_ahead(player, 2)

        return self.go_to_position(
            target,
            fallback=player.position,
        )


class ThirdGhost(Ghost):
    """Target 3 cells ahead of Pac-Man."""

    def chase(self, player: PlayerData) -> Direction:
        target = self.get_position_ahead(player, 3)

        return self.go_to_position(
            target,
            fallback=player.position,
        )


class FourthGhost(Ghost):
    """Move in a random valid direction."""

    def chase(self, player: PlayerData) -> Direction:
        directions = self.get_valid_directions()

        if not directions:
            return self.direction

        return random.choice(directions)
