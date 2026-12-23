"""Draw the game with Pygame."""

from src.shared.game_data import GameData, GhostStatu, Direction
from src.views.layout import Layout, LayoutTool
from pygame.math import Vector2
import pygame
import math


WIDTH, HEIGHT = 1600, 1200
HUD_HEIGHT = 90
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
WALL_COLOR = (33, 33, 222)
WALL_WIDTH = 2
PACGUM_COLOR = (255, 184, 174)
POWER_COLOR = (255, 184, 82)
PLAYER_COLOR = (255, 255, 0)
GHOST_COLORS = {
    "ghost_1": (255, 0, 0),
    "ghost_2": (255, 184, 255),
    "ghost_3": (0, 255, 255),
    "ghost_4": (255, 184, 82),
}
DEFAULT_GHOST_COLOR = (200, 200, 200)
WEAK_COLOR = (33, 33, 255)


class GameView:
    """Draw the maze, player, ghosts, and score."""

    def __init__(self) -> None:
        """it handles the one time game setup..
        """
        pygame.init()
        # creating a window[+title] and a clock
        self.screen = pygame.display.set_mode(
            (WIDTH, HEIGHT),
            pygame.RESIZABLE
            )
        pygame.display.set_caption("Pac_Man")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 28)
        self.small_font = pygame.font.Font(None, 24)
        self._animations: dict[
            str, tuple[Vector2, Vector2, float]
        ] = {}
        self._last_layout: tuple[int, int, int, int, int] | None = None
        self._last_ghost_states: dict[str, str] = {}

    def _smooth_center(
        self,
        key: str,
        center: tuple[int, int],
        cell_size: int,
        interval: float,
        dt: float,
    ) -> tuple[int, int]:
        """Smoothly animate a character between cell centers."""
        target = Vector2(center)
        animation = self._animations.get(key)
        if not animation:
            start = target.copy()
            end = target.copy()
            progress = 1.0
        else:
            start, end, progress = animation
            if target != end:
                if end.distance_to(target) > cell_size * 1.25:
                    start = target.copy()
                    end = target.copy()
                    progress = 1.0
                else:
                    start = start.lerp(end, progress)
                    end = target.copy()
                    progress = 0.0
            duration = max(0.02, interval * 0.85)
            progress = min(
                1.0,
                progress + max(0.0, dt) / duration
            )
        self._animations[key] = (start, end, progress)
        position = start.lerp(end, progress)
        return round(position.x), round(position.y)

    def draw_game(self, game_data: GameData, dt: float = 0.0) -> None:
        """Draw the current game."""
        rows = len(game_data.maze)
        cols = len(game_data.maze[0])
        width, height = self.screen.get_size()
        layout = LayoutTool.compute_layout(
            rows, cols, width, height, HUD_HEIGHT)
        context = (
            width,
            height,
            layout.cell_size,
            game_data.level,
            game_data.lives,
        )
        if context != self._last_layout:
            self._animations.clear()
            self._last_layout = context
        self.screen.fill(BLACK)
        self.draw_maze(game_data, layout)
        self.draw_player(game_data, layout, dt)
        self.draw_ghosts(game_data, layout, dt)
        self.draw_score(game_data, layout)
        # pygame.display.flip()

    def draw_maze(self, game_data: GameData, layout: Layout) -> None:
        """Draw walls and pacgums."""
        size = layout.cell_size
        for row, line in enumerate(game_data.maze):
            for col, cell in enumerate(line):
                x, y = layout.cell_origin(col, row)
                # north wall check
                if cell & 1:
                    pygame.draw.line(
                        self.screen, WALL_COLOR,
                        (x, y), (x + size, y), WALL_WIDTH
                    )
                # east wall check
                if cell & 2:
                    pygame.draw.line(
                        self.screen, WALL_COLOR, (x + size, y),
                        (x + size, y + size), WALL_WIDTH
                    )
                # south wall check
                if cell & 4:
                    pygame.draw.line(
                        self.screen, WALL_COLOR, (x, y + size),
                        (x + size, y + size), WALL_WIDTH
                    )
                # west wall check
                if cell & 8:
                    pygame.draw.line(
                        self.screen, WALL_COLOR, (x, y),
                        (x, y + size), WALL_WIDTH
                    )
        for pos in game_data.pacgums:
            center = layout.cell_center(pos.x, pos.y)
            radius = max(1, size // 8)
            pygame.draw.circle(self.screen, PACGUM_COLOR, center, radius)
        for pos in game_data.power_pacgums:
            center = layout.cell_center(pos.x, pos.y)
            radius = max(2, size // 3)
            pygame.draw.circle(self.screen, POWER_COLOR, center, radius)

    def draw_player(
        self, game_data: GameData, layout: Layout,
        dt: float = 0.0
    ) -> None:
        """Draw Pac-Man."""
        player = game_data.player
        target_center = layout.cell_center(
            player.position.x,
            player.position.y,
        )
        center = self._smooth_center(
            "player",
            target_center,
            layout.cell_size,
            game_data.player_move_time,
            dt,
        )
        cx, cy = center
        radius = max(3, int(layout.cell_size * 0.4))
        # Determine which way Pac-Man is facing
        angles = {
            Direction.RIGHT: 0,
            Direction.DOWN: math.pi / 2,
            Direction.LEFT: math.pi,
            Direction.UP: -math.pi / 2,
        }
        angle = angles[player.direction]
        # Get the current movement animation
        animation = self._animations.get("player")
        if animation is not None:
            start, end, progress = animation
            if start != end:
                mouth_degrees = 2 + 43 * math.sin(math.pi * progress)
            else:
                mouth_degrees = 5
        else:
            mouth_degrees = 5
        mouth_angle = math.radians(mouth_degrees)
        # Build the body without the mouth section
        points = [center]
        steps = 48
        start_angle = angle + mouth_angle
        sweep = 2 * math.pi - 2 * mouth_angle
        for i in range(steps + 1):
            current_angle = start_angle + sweep * i / steps
            x = cx + radius * math.cos(current_angle)
            y = cy + radius * math.sin(current_angle)
            points.append((int(x), int(y)))
        pygame.draw.polygon(
            self.screen,
            PLAYER_COLOR,
            points,
        )
        eye_angle = (
            angle + math.pi / 2
            if player.direction == Direction.LEFT
            else angle - math.pi / 2
            )
        eye_x = int(cx + radius * 0.5 * math.cos(eye_angle))
        eye_y = int(cy + radius * 0.5 * math.sin(eye_angle))
        pygame.draw.circle(
            self.screen,
            BLACK,
            (eye_x, eye_y),
            max(1, radius // 8),
        )

    def _draw_ghost_shape(
        self,
        center: tuple[int, int],
        size: int,
        color: tuple[int, int, int],
        direction: Direction,
        weak: bool = False
    ) -> None:
        """Draw one ghost body with eyes."""
        cx, cy = center
        radius = max(4, int(size * 0.4))
        # 1. Create the rounded head
        points = []
        for i in range(17):
            angle = math.pi + i * math.pi / 16
            x = cx + radius * math.cos(angle)
            y = cy + radius * math.sin(angle)
            points.append((int(x), int(y)))
        # 2. Create the wavy bottom
        bottom_y = cy + radius
        wave_height = max(2, radius // 3)
        points.append((cx + radius, bottom_y))
        for i in range(1, 9):
            x = cx + radius - i * (2 * radius / 8)
            y = bottom_y - wave_height if i % 2 else bottom_y
            points.append((int(x), int(y)))
        # 3. Draw the complete body
        pygame.draw.polygon(self.screen, color, points)
        # 4. Draw eyes
        eye_offset = max(2, radius // 3)
        eye_y = cy - radius // 6
        eye_radius = max(2, radius // 4)
        # Direction of the pupils
        offsets = {
            Direction.RIGHT: (1, 0),
            Direction.LEFT: (-1, 0),
            Direction.UP: (0, -1),
            Direction.DOWN: (0, 1),
        }
        dx, dy = offsets[direction]
        pupil_offset = max(1, radius // 8)
        for eye_x in (cx - eye_offset, cx + eye_offset):
            pygame.draw.circle(
                self.screen,
                WHITE,
                (eye_x, eye_y),
                eye_radius,
            )
            if not weak:
                pygame.draw.circle(
                    self.screen,
                    (0, 0, 180),
                    (
                        eye_x + dx * pupil_offset,
                        eye_y + dy * pupil_offset,
                    ),
                    max(1, eye_radius // 2),
                )
        # 5. Frightened ghost's mouth
        if weak:
            mouth_y = cy + radius // 2
            mouth_points = [
                (cx - radius // 2, mouth_y),
                (cx - radius // 4, mouth_y - 3),
                (cx, mouth_y),
                (cx + radius // 4, mouth_y - 3),
                (cx + radius // 2, mouth_y),
            ]
            pygame.draw.lines(
                self.screen,
                WHITE,
                False,
                mouth_points,
                max(1, radius // 10),
            )

    def draw_ghosts(
        self,
        game_data: GameData,
        layout: Layout,
        dt: float = 0.0,
    ) -> None:
        """Draw ghosts, separating them when they share a cell."""
        # 1. Group ghosts by their grid position.
        groups: dict[tuple[int, int], list[str]] = {}
        for ghost in game_data.ghosts:
            if ghost.state == GhostStatu.EATEN.value:
                self._animations.pop(ghost.name, None)
                continue
            cell = (ghost.position.x, ghost.position.y)
            groups.setdefault(cell, []).append(ghost.name)
        # 2. Positions inside a shared cell.
        # Values are relative to cell_size.
        offsets = {
            2: [(-0.21, 0.0), (0.21, 0.0)],
            3: [(-0.21, -0.17), (0.21, -0.17), (0.0, 0.21)],
            4: [
                (-0.21, -0.21),
                (0.21, -0.21),
                (-0.21, 0.21),
                (0.21, 0.21),
            ],
        }
        # 3. Draw every visible ghost.
        for ghost in game_data.ghosts:
            if ghost.state == GhostStatu.EATEN.value:
                continue
            cell = (ghost.position.x, ghost.position.y)
            target_center = layout.cell_center(
                ghost.position.x,
                ghost.position.y,
            )
            center = self._smooth_center(
                ghost.name,
                target_center,
                layout.cell_size,
                game_data.ghost_move_time,
                dt,
            )
            # 4. Separate ghosts sharing the same cell.
            names = groups[cell]
            size = layout.cell_size
            if len(names) > 1:
                index = names.index(ghost.name)
                dx, dy = offsets[len(names)][index]
                center = (
                    center[0] + round(dx * layout.cell_size),
                    center[1] + round(dy * layout.cell_size),
                )
                # size = max(1, round(layout.cell_size * 0.45))
            # 5. Select the correct ghost color.
            weak = ghost.state == GhostStatu.WEAK.value
            if weak:
                color = WEAK_COLOR
            else:
                color = GHOST_COLORS.get(
                    ghost.name,
                    DEFAULT_GHOST_COLOR,
                )
            # 6. Draw the ghost.
            self._draw_ghost_shape(
                center,
                size,
                color,
                ghost.direction,
                weak=weak,
            )

    def draw_score(self, game_data: GameData, layout: Layout) -> None:
        """Draw HUD information and cheat indicators."""
        width = self.screen.get_width()
        texts = [
            f"Score: {game_data.score}",
            f"Lives: {game_data.lives}",
            f"Level: {game_data.level}",
            f"Time: {int(game_data.time_left)}s",
        ]
        # First row: game information
        for i, text in enumerate(texts):
            image = self.font.render(text, True, WHITE)
            x = 20 + i * (width // 4)
            y = layout.hud_top + 12
            self.screen.blit(image, (x, y))
        # Second row: cheat information
        active_cheats = []
        if game_data.invincible:
            active_cheats.append("INVINCIBLE")
        if game_data.ghosts_frozen:
            active_cheats.append("GHOSTS FROZEN")
        if game_data.fast_player:
            active_cheats.append("FAST PLAYER")
        if game_data.cheat_mode:
            cheat_text = "CHEAT MODE: USED"
            if active_cheats:
                cheat_text += " | " + " | ".join(active_cheats)
            color = (255, 255, 0)
        else:
            cheat_text = "CHEAT MODE: NOT USED"
            color = WHITE
        image = self.small_font.render(
            cheat_text, True, color
        )
        self.screen.blit(
            image,
            (20, layout.hud_top + 50),
            )

    def close(self) -> None:
        """quits pygame."""
        pygame.quit()
