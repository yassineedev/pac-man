# Game Engine Guide

This file explains how to use the Pac-Man engine in the Pygame UI.

## Create the game

```python
from src.core.game import Game, GameState

game = Game("config.json")
```

The engine starts in the `MENU` state.

## Start the game

```python
game.start_game()
```

Only start the game when the state is `MENU`, `GAMEOVER`, or `VICTORY`.

## Game loop

Use the time passed from Pygame in seconds:

```python
clock = pygame.time.Clock()

while running:
    seconds = clock.tick(60) / 1000
    game.update(seconds)
    data = game.get_game_data()
```

Draw the screen using `data`. Do not use the internal engine objects in the
UI.

## Move the player

```python
from src.shared.game_data import Direction

game.move_player(Direction.UP)
game.move_player(Direction.DOWN)
game.move_player(Direction.LEFT)
game.move_player(Direction.RIGHT)
```

`move_player()` asks for a direction. The real movement happens in
`game.update(seconds)`.

## Read the game data

```python
data = game.get_game_data()

data.maze
data.player.position
data.player.direction
data.ghosts
data.pacgums
data.power_pacgums
data.score
data.lives
data.level
data.time_left
data.state
data.power_mode
data.highscores
```

The returned data is safe for drawing. Positions use:

```python
position.x
position.y
```

The maze values are wall bitmasks. The UI can use them to draw the walls.

## Game states

```python
GameState.MENU
GameState.PLAYING
GameState.PAUSED
GameState.GAMEOVER
GameState.VICTORY
```

Pause and resume the game like this:

```python
game.pause_game()
game.resume_game()
```

The UI can check the state before drawing menus or the game screen.

## End of a game

After `GAMEOVER` or `VICTORY`, save the score:

```python
game.save_final_score("player")
scores = game.get_highscores()
```

The UI can then show the scores and return to its main menu.

## Useful test cheats

```python
game.use_cheat("invincible")
game.use_cheat("freeze_ghosts")
game.use_cheat("extra_life")
game.use_cheat("skip_level")
game.use_cheat("fast_player")
```

These commands are only for testing and peer review.

## Important rules

- Call `game.update()` once per game loop.
- Use seconds, not milliseconds.
- Use `GameData` for the UI.
- Do not change the engine objects directly.
- Do not save highscores during every frame.
