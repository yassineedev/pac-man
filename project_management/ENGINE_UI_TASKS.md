# Pac-Man — Game Engine/UI

## Development Checklist

### 1. Maze System

- [x] Integrate the provided MazeGenerator
- [x] Generate mazes using fixed and random seeds
- [x] Handle walls, boundaries, and valid movements
- [x] Find valid player and ghost spawn positions
- [x] Test maze generation

### 2. Player System

- [x] Create the Player class
- [x] Manage position and direction
- [x] Handle movement and wall collisions
- [x] Reset player position
- [x] Test player movement

### 3. Pellets and Scoring

- [x] Generate regular pellets and power pellets
- [x] Handle pellet collection
- [x] Update the player score
- [x] Detect when all pellets are collected

### 4. Ghost System

- [x] Create the Ghost class
- [x] Handle ghost movement and respawning
- [x] Implement random movement
- [x] Implement BFS pathfinding
- [x] Implement different ghost behaviors

### 5. Collisions and Lives

- [x] Detect player and ghost collisions
- [x] Manage player lives
- [x] Reset positions after losing a life
- [x] Handle temporary protection
- [x] Handle game over

### 6. Power Mode

- [x] Activate power mode
- [x] Manage power-mode duration
- [x] Make ghosts flee from the player
- [x] Handle ghost elimination and respawning
- [x] Restore normal ghost behavior

### 7. Level Management

- [x] Generate a new maze for each level
- [x] Manage seeds and spawn positions
- [x] Manage level timers
- [x] Increase difficulty between levels
- [x] Handle level completion and victory

### 8. Game Controller

- [x] Manage game states
- [x] Handle the game loop
- [x] Handle player inputs
- [x] Implement pause, resume, and restart
- [x] Implement cheat functionality

### 9. Highscore System

- [x] Create the HighScoreService
- [x] Validate player names and scores
- [x] Save and load scores from a JSON file
- [x] Sort and display the top ten scores
- [x] Handle invalid data and file errors

### 10. UI Setup and Rendering

- [x] Set up Pygame and initialize the game window
- [x] Organize the UI into reusable classes
- [x] Load and manage game assets
- [x] Render the maze walls
- [x] Render the player and ghosts
- [x] Render regular pellets and power pellets
- [x] Update the display at a consistent frame rate

### 11. Menus and Screens

- [x] Create the main menu
- [x] Create the pause screen
- [x] Create the game over screen
- [x] Create the victory screen
- [x] Create the highscore screen
- [x] Create the help screen
- [x] Handle navigation between screens

### 12. HUD and Visual Feedback

- [x] Display the current score
- [x] Display remaining lives
- [x] Display the current level
- [x] Display game timers
- [x] Display power-mode status
- [x] Display frightened ghost states
- [x] Update visual elements according to game state

### 13. Input Handling

- [x] Create the InputHandler class
- [x] Handle keyboard events
- [x] Handle player movement keys
- [x] Handle menu navigation
- [x] Handle pause and resume controls
- [x] Handle cheat keys
- [x] Handle window close events

### 14. UI Integration

- [x] Define the GameData interface
- [x] Expose maze and entity information
- [x] Expose score, lives, levels, and timers
- [x] Connect the game engine to the Pygame UI
- [x] Synchronize the display with game state
- [x] Keep game logic separate from rendering

### 15. Testing and Validation

- [x] Test game mechanics
- [x] Test ghost behaviors
- [x] Test level transitions
- [x] Test game over and victory
- [x] Test menu navigation
- [x] Test keyboard controls
- [x] Test engine and UI communication
- [x] Validate error handling
- [x] Check code with Flake8 and Mypy
- [x] Test the complete game

## Progress

| Component                | Status    |
|--------------------------|-----------|
| Maze System              | Completed |
| Player System            | Completed |
| Pellets and Scoring      | Completed |
| Ghost System             | Completed |
| Collisions and Lives     | Completed |
| Power Mode               | Completed |
| Level Management         | Completed |
| Game Controller          | Completed |
| Highscore System         | Completed |
| UI Setup and Rendering   | Completed |
| Menus and Screens        | Completed |
| HUD and Visual Feedback  | Completed |
| Input Handling           | Completed |
| UI Integration           | Completed |
| Testing and Validation   | Completed |

**Overall progress: 100%.**