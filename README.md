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

## Instructions

Python 3.12 or newer is required. Install the dependencies in a virtual
environment, then run the game:

```bash
python3 -m venv .venv
source .venv/bin/activate
make install
python3 pac-man.py config.json
```

| Command | Purpose |
| --- | --- |
| `make run` | Run the game with `config.json` |
| `make debug` | Run it under `pdb` |
| `make lint` | Run flake8 and mypy |
| `make package` | Build the itch.io package |
| `make clean` | Remove caches and builds |

## How to test the project

### Controls

| Screen | Keys |
| --- | --- |
| Menus | Up / Down or W / S, then Enter or Space |
| Game | Arrow keys or WASD to move, Esc to pause |
| Highscores, Instructions | Esc to go back |
| End of game | Type a name, Enter to save, Esc to skip |

### Cheat mode (during a game)

| Key | Effect | Useful to test |
| --- | --- | --- |
| `I` | Invincibility on / off | Exploring without losing lives |
| `F` | Freeze ghosts on / off | Movement, walls and pacgums |
| `E` | Extra life | Lives in the HUD |
| `P` | Fast player on / off | Clearing a level quickly |
| `L` | Skip level | Level changes and the victory screen |

### Configuration parsing

Run these from the project folder:

```bash
# No argument: prints the usage line
python3 pac-man.py

# Missing file: clear error, no traceback
python3 pac-man.py missing.json

# Broken JSON: clear error, no traceback
echo '{"lives": ' > /tmp/bad.json
python3 pac-man.py /tmp/bad.json

# Comments, bad values and an unknown key: warnings, then the game starts
printf '# comment\n{"lives": -5, "pacgum": "many", "color": "red"}\n' \
  > /tmp/faulty.json
python3 pac-man.py /tmp/faulty.json
```

With the last file the game gives 1 life and 10 levels of 15 x 15. Comments
must be on their own line.

### Game engine

| Test | Expected result |
| --- | --- |
| Move into a wall | Pac-Man does not pass through it |
| Press a direction before a turn | Pac-Man turns when the way opens |
| Eat a pacgum | Score goes up |
| Eat a corner super-pacgum | Ghosts turn blue and flee for 10 seconds |
| Eat a blue ghost | Score goes up, the ghost returns to its corner |
| Touch a normal ghost | 1 second freeze, one life lost, positions reset |
| Let the timer reach 0 | One life lost, the timer restarts |
| Lose the last life | Game over screen |
| Finish or skip all levels | Victory screen |

### User interface

1. Main menu: Start Game, Highscores, Instructions, Exit.
2. During a game, the bottom bar shows score, lives, level, time and cheats.
3. Esc opens the pause menu: Resume or Main Menu.
4. At the end, enter a name (10 letters, digits or spaces at most).
5. Open Highscores from the menu to see the saved score.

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
- `seed`: maze seed for levels 2 and up. The first level always uses seed 1.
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
- Save errors print a clear message and the game keeps running.
- Scores are loaded when `Game` starts.
- A final score can be saved after a win or game over with
  `Game.save_final_score(player_name)`.

The service keeps the loaded scores in memory while a game is running. If the
file is edited or deleted during the game, those external changes are not
loaded into the current session. The saved session data overwrites the file at
the end. This protects the running game from broken or unexpected file edits.

The end screen asks for the player name, and the main menu shows the top
scores. A JSON file was chosen because it is easy to read and needs no database
or server.

## Maze Generation

The project uses the assigned A-Maze-ing package through
`src/services/maze_generator.py`.

`Maze` creates a `MazeGeneratorPanel` with the configured width and height.
`LevelManager.start_level()` sends the configured level seed to the generator.
The generated wall grid is then used by `Maze.can_move()` and
`Maze.get_neighbors()`.

The first level always uses the fixed seed 1. Later levels use their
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
Ghost collisions use the same in-between positions that are drawn on screen. A
hit happens when the distance is under 0.75 cell.

## Backend limits and protections

The backend includes limits to avoid invalid or unsafe states:

- Maze dimensions are limited to `7` through `25`.
- Missing or invalid configuration values fall back to safe defaults.
- Invalid player directions and invalid update times are rejected.
- Invalid spawn positions raise an error instead of silently creating a bad
  level.
- A ghost with no valid movement direction is skipped instead of crashing.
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
- [Task list and progress](project_management/ENGINE_UI_TASKS.md)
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
find runtime errors, compare the implementation with the subject, review
configuration and highscore edge cases, and debug the engine.

Claude (Anthropic) also wrote code and documentation for these parts:

- Packaging: `pac-man.spec`, `package.py`, `HOW_TO_PLAY.txt` and
  `src/services/paths.py`.
- Configuration defaults and limits in `src/services/config.py`.
- Ghost collision fixes across the engine and view.
- The instructions and testing guide in this README.

The authors remain responsible for the project and its final review.

## Current limitations

- The `pacgum` value is validated but not used: pacgums fill a random half of
  the valid cells.
- The first level ignores its configured `seed`.
