*This project has been created as part of the 42 curriculum by yboussif, yelallam.*

# Pac-Man

## Description

This project is a Pac-Man game written in Python with Pygame. The goal is to
build a playable maze game with a player, four ghosts, pacgums, power pellets,
levels, scoring, lives, cheats, and persistent highscores.

The backend is organised around a `Game` controller and a `LevelManager`. The
level manager creates the maze and owns the player, ghosts, and pacgums. The
game controller owns global rules such as lives, score, collisions, power mode,
pause, game over, victory, and cheats.

The current `debug_ui.py` is the main test window for the engine. The official
menu and screen classes are still being completed by the UI part of the team.

## Instructions

Install the dependencies:

```bash
make install
```

Run the current engine test window:

```bash
./.venv/bin/python debug_ui.py
```

Run the tests:

```bash
./.venv/bin/python -m pytest -q
```

Run the style check:

```bash
./.venv/bin/python -m flake8 src tests debug_ui.py
```

The debug window supports:

- Arrow keys or WASD: move Pac-Man
- Space: pause or resume
- R: restart
- Enter: start the game from the menu
- I: invincibility cheat
- F: freeze ghosts cheat
- L: add one life
- N: skip the current level
- V: faster player movement
- Escape: quit

## Packaging and itch.io

The game is packaged with PyInstaller (`pac-man.spec`, driven by
`package.py`). PyInstaller only builds for the system it runs on, so build on
Linux for a Linux package and on Windows for a Windows package.

```bash
make install
make package
```

This creates the game folder `dist/pac-man/` and `dist/pac-man-<system>.zip`.
The folder contains the executable, `config.json`, `HOW_TO_PLAY.txt` and the
`.itch.toml` launch manifest. Players do not need Python.

To upload it:

1. Create a project on itch.io. Set the price to free and the visibility to
   draft or restricted.
2. Install [butler](https://itch.io/docs/butler/) and run `butler login`.
3. Run `make publish ITCH_TARGET=your-user/pac-man`.

The packaged game uses the `config.json` next to the executable when no
argument is given, and saves highscores in the user's data folder.

## Configuration

The game reads `config.json`. Full-line `#` and `//` comments are accepted.
The current configuration contains these values:

```json
{
  "highscore_filename": "data/highscores.json",
  "lives": 3,
  "pacgum": 42,
  "points_per_pacgum": 10,
  "points_per_super_pacgum": 50,
  "points_per_ghost": 200,
  "levels": [
    {"width": 15, "height": 15, "seed": 1, "level_max_time": 90},
    {"width": 15, "height": 15, "seed": 43, "level_max_time": 90},
    {"width": 15, "height": 15, "seed": 44, "level_max_time": 90}
  ]
}
```

Global settings:

- `highscore_filename`: JSON file used for highscores.
- `lives`: starting lives. The project configuration uses `3`.
- `pacgum`: requested normal-pacgum value. The current backend uses random
  selection of half of the valid corridor cells instead.
- `points_per_pacgum`: normal pacgum score.
- `points_per_super_pacgum`: power-pacgum score.
- `points_per_ghost`: edible-ghost score.

Each level contains:

- `width` and `height`: maze dimensions from `7` to `25`.
- `seed`: maze seed. The first level uses its fixed seed and later levels use
  their configured seeds.
- `level_max_time`: time limit in seconds.

A missing value or a value of the wrong type is replaced by its default. A
number outside its limits is clamped to the nearest limit. A warning is printed
for each problem and the game continues. Unknown keys are ignored. Only a file
that cannot be read or is not valid JSON stops the game, with a clear message.

| Key | Default | Limits |
| --- | --- | --- |
| `highscore_filename` | `data/highscores.json` | non-empty string |
| `lives` | 3 | 1 to 99 |
| `pacgum` | 42 | 0 to 10000 |
| `points_per_pacgum` | 10 | 0 to 1000000 |
| `points_per_super_pacgum` | 50 | 0 to 1000000 |
| `points_per_ghost` | 200 | 0 to 1000000 |
| `width`, `height` | 15 | 7 to 25 |
| `seed` | level number | 1 to 2147483647 |
| `level_max_time` | 90 | 1 to 3600 |

If fewer than 10 levels are listed, default levels are added up to 10.

## Highscore

Highscores are stored in `data/highscores.json`. The `HighScoreService` uses a
Pydantic model to validate each entry.

- Names are required, have a maximum of 10 characters, and may contain only
  letters, numbers, and spaces.
- Scores must be non-negative integers.
- Only the top 10 scores are stored.
- Missing highscore files are treated as an empty list.
- Invalid JSON or invalid rows are ignored when scores are loaded.
- Save errors return a clear backend error.
- Scores are loaded when `Game` starts.
- A final score can be saved after a win or game over with
  `Game.save_final_score(player_name)`.

The service keeps the loaded scores in memory while a game is running. If the
file is edited or deleted during the game, those external changes are not
loaded into the current session. The saved session data overwrites the file at
the end. This protects the running game from broken or unexpected file edits.

The debug UI asks for the player name after victory or game over and displays
the top scores in its menu panel. The official menu screen still needs to be
connected to this backend service.

## Maze Generation

The project uses the assigned A-Maze-ing package through
`src/services/maze_generator.py`.

`Maze` creates a `MazeGeneratorPanel` with the configured width and height.
`LevelManager.start_level()` sends the configured level seed to the generator.
The generated wall grid is then used by `Maze.can_move()` and
`Maze.get_neighbors()`.

The first level uses its configured fixed seed. Later levels use their own
configured seeds so they can have different reproducible mazes. The generator
also creates the central `42` pattern when the maze is large enough. A maze
smaller than `14 x 10` cannot contain that pattern and prints a warning.

## Implementation

The backend currently includes:

- `Game`: global state, lives, score, collisions, power mode, timers, cheats,
  pause, game over, victory, and highscore access.
- `LevelManager`: maze creation, level seeds, player and ghost movement timers,
  pacgum collection, level transitions, and character resets.
- `Player`: position, current direction, requested direction, and reset state.
- `Ghost`: common state and movement interface for four ghost subclasses.
- `FirstGhost`: follows Pac-Man with BFS.
- `SecondGhost`: targets two cells ahead of Pac-Man and falls back to direct
  chasing when the target cannot be reached.
- `ThirdGhost`: targets three cells ahead and has the same fallback.
- `FourthGhost`: chooses a random valid corridor direction.
- `PacgumManager`: creates and removes normal and power pacgums.
- `ScoreManager`: adds normal-pacgum, power-pacgum, and ghost points.
- `HighScoreService`: validates, loads, sorts, and saves the top 10 scores.
- `GameData`: immutable data passed to the UI.
- `BackendError`: clear errors for invalid backend operations.

Movement is checked against maze walls. Player input is buffered by the level
manager so a blocked requested turn does not stop the current valid direction.
Ghost collisions support same-cell and crossing movement checks.

## Backend limits and protections

The backend includes limits to avoid invalid or unsafe states:

- Maze dimensions are limited to `7` through `25`.
- Missing or invalid configuration values fall back to safe defaults.
- Invalid player directions and invalid update times are rejected.
- Invalid spawn positions raise an error instead of silently creating a bad
  level.
- A ghost with no valid movement direction is skipped instead of crashing the
  game while an unfinished ghost strategy is being developed.
- Highscore names and scores are validated with Pydantic.
- Highscore files are recovered safely when they are missing or malformed.
- A final score cannot be submitted twice for the same game.

These protections do not replace the required game rules. They only prevent
bad input and broken files from crashing the backend.

## General Software Architecture

The main relationship is:

```text
config.json
    |
ConfigService -> GameConfig
    |
Game -> LevelManager -> Maze, Player, Ghosts, PacgumManager
    |
Game -> ScoreManager
Game -> HighScoreService
Game -> GameData -> UI
```

The UI reads `GameData` and sends commands such as movement, pause, restart,
cheats, and score submission. It does not create mazes or change backend
objects directly.

The ghost classes use polymorphism through their `chase()` methods. Each ghost
has a different normal movement strategy, while common states such as normal,
weak, and eaten are kept in the base `Ghost` class.

## Project Management

The project is managed with small tasks, code reviews, tests, and separate
responsibilities between the engine and UI work.

- Developer 1: engine, maze, player, ghosts, levels, and configuration.
- Developer 2: UI, menus, screens, input, and highscore display.
- Both developers: tests, reviews, and documentation.

The project management documents are available in:

- [Team plan](project_management/team_plan.md)
- [Progress](project_management/progress.md)
- [Risks](project_management/risks.md)

## Resources and AI usage

Resources used:

- [Python documentation](https://docs.python.org/3/)
- [Pygame documentation](https://www.pygame.org/docs/)
- [Pydantic documentation](https://docs.pydantic.dev/)
- [Python `json` documentation](https://docs.python.org/3/library/json.html)
- Breadth-first search references for maze pathfinding.
- The assigned A-Maze-ing package and its project documentation.

AI was used as a mentoring and review tool. It helped explain architecture,
find runtime errors, compare the implementation with the subject, suggest
tests, review configuration and highscore edge cases, and improve the README.
AI was also used to help debug the engine and the test UI. The project code,
design decisions, testing, and final review remain the responsibility of the
project developer.

## Current limitations

- The official view classes and application entry point are not complete.
- The `pacgum` configuration value is parsed but normal pacgums currently use
  random 50% selection of valid corridor cells.
- Mypy still reports errors in optional level attributes, Pydantic constrained
  types, and unfinished ghost methods.
