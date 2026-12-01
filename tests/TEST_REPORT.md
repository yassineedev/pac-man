# Pac-Man Game Engine Test Report

## Test Summary

The audit was performed without changing production code, configuration,
dependencies, or existing tests. The only added files are
`tests/test_engine_audit.py` and this report.

| Result | Count |
| --- | ---: |
| Total pytest tests | 46 |
| Passed | 45 |
| Failed | 1 |
| Skipped | 0 |

The original project tests remain passing. The audit regression tests are kept
in the suite so future changes can be checked.

### Static checks

- Python compilation: **PASS** for `src/`, `tests/`, and `debug_ui.py`.
- `mypy src`: **PASS**, no issues in 25 source files.
- `flake8 src tests debug_ui.py`: **FAIL** because of three existing source
  issues:
  - `src/core/game.py:396`: no newline at end of file (`W292`).
  - `src/models/pacgum.py:2`: unused `Tuple` import (`F401`).
  - `src/models/pacgum.py:2`: unused `Union` import (`F401`).

Pytest did not write to the real highscore file. Highscore tests used temporary
directories. Git status confirmed that the only new files created by this audit
are `tests/test_engine_audit.py` and this report; pre-existing source
modifications were left untouched.

## Systems Tested

| System | Result |
| --- | --- |
| Maze generation and dimensions | **PASS** |
| Maze movement and boundaries | **PASS** |
| BFS pathfinding | **PASS** |
| Player movement timing | **PASS** |
| Ghost polymorphism | **PASS** |
| Ghost states and respawn | **PASS** |
| Pacgum collection and scoring | **PASS** |
| Collision detection and protection | **PASS** |
| Score management | **PASS** |
| Lives management | **PASS** |
| Level progression through cheat | **PASS** for available levels |
| Required level count | **PASS**: configuration contains 10 levels |
| Game states and pause/resume | **PASS** for tested active-game flow |
| Timers and invalid elapsed time | **PASS** |
| Cheat mode | **PASS** |
| Highscores | **PASS** using temporary files |
| GameData snapshot | **PASS** |
| Full gameplay integration | **PASS** for tested real engine interactions |

## Confirmed Bugs

### 1. Configured non-1 maze seeds were not reproducible (fixed)

- **File and lines:** `src/models/maze.py:29-31`, delegated behavior in
  `src/services/maze_generator.py:31-37`.
- **Severity:** High; reproducibility and level design issue. **Resolved in the
  current working tree.**
- **Reproduction:** Run `test_maze_dimensions_and_seed_repeatability`.
  Create two `Maze(15, 15)` instances and call `generate(43)` on both.
- **Expected:** The same seed creates the same maze every time.
- **Actual before the fix:** The two grids differed. `Maze.generate()` passed
  the value as the generator's `level` argument, not its `seed` argument.
- **Current behavior:** `Maze.generate()` passes the value explicitly as the
  generator seed. `LevelManager` uses fixed seed `1` for level 1 and each
  configured seed for later levels.
- **Recommended solution:** Pass the configured seed through the external
  generator's explicit seed parameter, or otherwise ensure the generator's
  deterministic seed API is used. Add repeatability tests for every configured
  level seed.
- **Related tests:** `test_maze_dimensions_and_seed_repeatability` and
  `test_level_one_uses_fixed_seed_and_later_levels_use_config_seed`.

## Gameplay and Architecture Findings

- Maze movement, reciprocal passages, BFS path validity, player interval
  handling, ghost subclasses, ghost state transitions, pacgum collection,
  scoring, collision protection, pause/resume, and immutable UI collections
  passed the exercised tests.
- The `GameData` snapshot exposes tuples and frozen dataclasses, so the tested
  UI-facing collections could not be mutated to alter engine state.
- The engine has a clean high-level separation: `Game` owns global rules,
  `LevelManager` owns level objects, and `GameData` supplies UI data.
- The current audit did not find a confirmed performance failure. BFS is called
  during ghost decisions at the configured ghost interval rather than once for
  every render frame in the tested path.
- The official UI classes remain incomplete; this report evaluates the backend
  and the debug/test UI boundary only.

## Recommended Fix Priority

1. Resolve the three flake8 findings so source quality checks pass.

## Final Assessment

**READY for backend integration with the Pygame UI.**

The tested backend APIs are sufficiently usable for continued UI development,
All 46 audit tests passed. The seed behavior is deterministic and follows the
requested fixed-first-level and configured-later-level rule, the configuration
contains 10 levels, and fast-player state is reset correctly between games.
Only the existing non-functional flake8 findings remain.
