"""Black-box audit tests for the Pac-Man engine.

These tests intentionally do not alter production objects or persistent data.
"""

import json

import pytest

from src.core.game import Game, GameState
from src.models.ghost import (
    FirstGhost,
    FourthGhost,
    Ghost,
    SecondGhost,
    ThirdGhost,
)
from src.models.maze import Maze
from src.services.pathfinding import BFS
from src.shared.errors import BackendError
from src.shared.game_data import Direction, GhostStatu, Position


def make_config(tmp_path, levels=None) -> str:
    """Create an isolated configuration whose score file is temporary."""
    if levels is None:
        levels = [
            {"width": 15, "height": 15, "seed": 1, "level_max_time": 90},
            {"width": 15, "height": 15, "seed": 2, "level_max_time": 90},
        ]
    path = tmp_path / "config.json"
    path.write_text(
        json.dumps(
            {
                "highscore_filename": str(tmp_path / "scores.json"),
                "lives": 3,
                "pacgum": 42,
                "points_per_pacgum": 10,
                "points_per_super_pacgum": 50,
                "points_per_ghost": 200,
                "levels": levels,
            }
        ),
        encoding="utf-8",
    )
    return str(path)


def test_maze_dimensions_and_seed_repeatability() -> None:
    first = Maze(15, 15)
    second = Maze(15, 15)
    first.generate(43)
    second.generate(43)

    assert len(first.grid) == 15
    assert all(len(row) == 15 for row in first.grid)
    assert first.grid == second.grid


def test_level_one_uses_fixed_seed_and_later_levels_use_config_seed(
    tmp_path,
) -> None:
    levels = [
        {"width": 15, "height": 15, "seed": 99, "level_max_time": 90},
        {"width": 15, "height": 15, "seed": 43, "level_max_time": 90},
    ]
    game = Game(make_config(tmp_path, levels))
    fixed = Maze(15, 15)
    fixed.generate(1)
    assert game.level_manager.maze is not None
    assert game.level_manager.maze.grid == fixed.grid

    game.level_manager.current_level = 1
    game.level_manager.start_level()
    configured = Maze(15, 15)
    configured.generate(43)
    assert game.level_manager.maze is not None
    assert game.level_manager.maze.grid == configured.grid


def test_maze_passages_are_reciprocal() -> None:
    maze = Maze(15, 15)
    maze.generate(1)
    opposites = {
        "UP": ("DOWN", 0, -1),
        "DOWN": ("UP", 0, 1),
        "LEFT": ("RIGHT", -1, 0),
        "RIGHT": ("LEFT", 1, 0),
    }
    for y in range(maze.height):
        for x in range(maze.width):
            for direction, (opposite, dx, dy) in opposites.items():
                if maze.can_move(x, y, direction):
                    assert maze.can_move(x + dx, y + dy, opposite)


def test_maze_rejects_boundary_and_invalid_movement() -> None:
    maze = Maze(15, 15)
    maze.generate(1)
    assert not maze.can_move(0, 0, "LEFT")
    assert not maze.can_move(0, 0, "UP")
    assert not maze.can_move(0, 0, "INVALID")
    with pytest.raises(ValueError):
        maze.has_wall(0, 0, "INVALID")


def test_bfs_returns_a_valid_shortest_path() -> None:
    maze = Maze(15, 15)
    maze.generate(1)
    start = Position(0, 0)
    target = Position(14, 14)
    path = BFS().find_path(start, target, maze)

    assert path is not None
    assert path[0] == start
    assert path[-1] == target
    for current, following in zip(path, path[1:]):
        assert following in maze.get_neighbors(current.x, current.y)


def test_bfs_start_equal_target_and_invalid_positions() -> None:
    maze = Maze(15, 15)
    maze.generate(1)
    position = Position(7, 7)
    assert BFS().find_path(position, position, maze) == [position]
    assert BFS().find_path(Position(-1, 0), position, maze) is None


def test_game_initializes_and_exposes_a_renderable_snapshot(tmp_path) -> None:
    game = Game(make_config(tmp_path))
    data = game.get_game_data()

    assert game.state == GameState.MENU
    assert len(data.maze) == 15
    assert len(data.ghosts) == 4
    assert data.player.position not in {
        ghost.position for ghost in data.ghosts
    }
    assert all(
        0 <= gum.x < 15 and 0 <= gum.y < 15 for gum in data.pacgums
    )
    assert all(
        0 <= gum.x < 15 and 0 <= gum.y < 15
        for gum in data.power_pacgums
    )


def test_game_update_requires_playing_state_and_valid_time(tmp_path) -> None:
    game = Game(make_config(tmp_path))
    before = game.get_game_data()
    game.update(100.0)
    assert game.get_game_data() == before

    game.start_game()
    for invalid in (-1, float("nan"), float("inf"), True, "1"):
        with pytest.raises(BackendError):
            game.update(invalid)


def test_player_moves_only_after_movement_interval(tmp_path) -> None:
    game = Game(make_config(tmp_path))
    game.start_game()
    player = game.level_manager.player
    assert player is not None
    start = player.position
    game.move_player(Direction.RIGHT)
    game.update(0.1)
    assert player.position == start
    game.update(0.1)
    assert player.position in {start, Position(start.x + 1, start.y)}


def test_ghost_hierarchy_and_state_transitions(tmp_path) -> None:
    game = Game(make_config(tmp_path))
    ghosts = game.level_manager.ghosts
    assert all(isinstance(ghost, Ghost) for ghost in ghosts)
    assert {type(ghost) for ghost in ghosts} == {
        FirstGhost,
        SecondGhost,
        ThirdGhost,
        FourthGhost,
    }
    with pytest.raises(TypeError):
        Ghost(
            ghosts[0].position,
            "x",
            game.level_manager.maze,  # type: ignore[arg-type]
        )

    ghost = ghosts[0]
    ghost.make_weak()
    assert ghost.state == GhostStatu.WEAK
    ghost.get_eaten()
    assert ghost.state == GhostStatu.EATEN
    assert ghost.position == ghost.start_position
    ghost.update_respawn(ghost.respawn_delay)
    assert ghost.state == GhostStatu.NORMAL


def test_pacgum_collection_changes_score_once(tmp_path) -> None:
    game = Game(make_config(tmp_path))
    game.start_game()
    manager = game.level_manager.pacgum
    player = game.level_manager.player
    assert manager is not None and player is not None
    position = next(iter(manager.pacgums))
    player.position = position
    game.update(0)
    assert position not in manager.pacgums
    assert game.score_manager.total_score == 10
    game.update(0)
    assert game.score_manager.total_score == 10


def test_power_pacgum_weakens_normal_ghosts(tmp_path) -> None:
    game = Game(make_config(tmp_path))
    game.start_game()
    manager = game.level_manager.pacgum
    player = game.level_manager.player
    assert manager is not None and player is not None
    player.position = next(iter(manager.power_pacgum))
    for ghost in game.level_manager.ghosts:
        ghost.position = Position(7, 7)
    game.update(0)
    assert game.power_mode is True
    assert all(
        ghost.state == GhostStatu.WEAK for ghost in game.level_manager.ghosts
    )
    assert game.score_manager.total_score == 50


def test_pause_resume_and_freeze_cheats(tmp_path) -> None:
    game = Game(make_config(tmp_path))
    game.start_game()
    game.pause_game()
    assert game.state == GameState.PAUSED
    game.resume_game()
    assert game.state == GameState.PLAYING
    positions = [ghost.position for ghost in game.level_manager.ghosts]
    game.use_cheat("freeze_ghosts")
    game.update(10)
    assert [ghost.position for ghost in game.level_manager.ghosts] == positions


def test_cheats_and_restart_reset_runtime_settings(tmp_path) -> None:
    game = Game(make_config(tmp_path))
    game.start_game()
    normal_interval = game.level_manager.player_move_interval
    game.use_cheat("extra_life")
    assert game.lives == 4
    game.use_cheat("fast_player")
    assert game.level_manager.player_move_interval < normal_interval
    game.state = GameState.GAMEOVER
    game.start_game()
    assert game.lives == 3
    assert game.level_manager.player_move_interval == normal_interval


def test_normal_collision_loses_one_life_and_protects_player(tmp_path) -> None:
    game = Game(make_config(tmp_path))
    game.start_game()
    player = game.level_manager.player
    assert player is not None
    ghost = game.level_manager.ghosts[0]
    ghost.position = player.position
    lives = game.lives
    game.update(0)
    assert game.lives == lives - 1
    assert game.protection_left > 0


def test_game_data_snapshot_does_not_expose_mutable_collections(
    tmp_path,
) -> None:
    game = Game(make_config(tmp_path))
    snapshot = game.get_game_data()
    with pytest.raises(AttributeError):
        snapshot.pacgums.append(Position(1, 1))  # type: ignore[attr-defined]
    original = game.level_manager.pacgum
    assert original is not None
    assert tuple(original.pacgums) == snapshot.pacgums


def test_level_skip_reaches_victory(tmp_path) -> None:
    game = Game(make_config(tmp_path))
    game.start_game()
    game.use_cheat("skip_level")
    assert game.level_manager.current_level == 1
    game.use_cheat("skip_level")
    assert game.state == GameState.VICTORY


def test_checked_in_configuration_has_required_level_count() -> None:
    config = json.loads(open("config.json", encoding="utf-8").read())
    assert len(config["levels"]) >= 10
