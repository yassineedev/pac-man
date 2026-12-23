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

### 9. UI Integration

- [x] Define the GameData interface
- [x] Expose maze and entity information
- [x] Expose score, lives, levels, and timers
- [x] Connect the game engine to the Pygame UI

### 10. Testing and Validation

- [x] Test game mechanics
- [x] Test level transitions
- [x] Test game over and victory
- [x] Validate error handling
- [x] Check code with Flake8 and Mypy
- [x] Test the complete game

## Progress

| Component             | Status    |
|-----------------------|-----------|
| Maze System           | Completed |
| Player System         | Completed |
| Pellets and Scoring   | Completed |
| Ghost System          | Completed |
| Collisions and Lives  | Completed |
| Power Mode            | Completed |
| Level Management      | Completed |
| Game Controller       | Completed |
| UI Integration        | Completed |
| Testing               | Completed |
