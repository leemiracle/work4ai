<!-- source: DeepWiki mcp.deepwiki.com · repo gabrielecirulli/2048 · page 3 Game Logic · fetched 2026-11-12 -->

# Game Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/game_manager.js
- js/grid.js
- js/tile.js

</details>



The Game Logic component forms the core of the 2048 game, managing game state, processing player moves, handling tile merging, and detecting win/loss conditions. This document details the primary logic components that power the gameplay experience.

For information about user input processing, see [Input Handling](#3.3). For details about how game state is saved and loaded, see [State Management and Persistence](#3.4).

## Core Components and Relationships

The game logic is built around three primary classes that work together to create the gameplay experience:

### Component Architecture Diagram

```mermaid
graph TD
    GM["GameManager"] --> G["Grid"]
    GM --> T["Tile"]
    G --> T

    GM --> IM["InputManager"]
    GM --> A["Actuator"]
    GM --> SM["StorageManager"]
```

Sources: [js/game_manager.js:1-14](), [js/grid.js:1-4](), [js/tile.js:1-8]()

The `GameManager` class serves as the central controller, coordinating between the `Grid` (which represents the game board) and individual `Tile` objects (which represent the numbered tiles). It also communicates with auxiliary systems like the `InputManager`, `Actuator` (for visual rendering), and `StorageManager` (for persistence).

### Component Responsibilities

| Component | Primary Responsibilities |
|-----------|-------------------------|
| GameManager | Game state control, move processing, win/loss detection |
| Grid | Board representation, tile position management, cell availability tracking |
| Tile | Individual tile data, position tracking, merge state management |

## GameManager

The `GameManager` class is the orchestrator of the game logic, responsible for:

```mermaid
classDiagram
    class GameManager {
        +size number
        +inputManager InputManager
        +storageManager StorageManager
        +actuator Actuator
        +grid Grid
        +score number
        +over boolean
        +won boolean
        +keepPlaying boolean
        +startTiles number
        +setup()
        +restart()
        +keepPlaying()
        +isGameTerminated()
        +addStartTiles()
        +addRandomTile()
        +move(direction)
        +actuate()
    }
```

Sources: [js/game_manager.js:1-272]()

Key functionality includes:
- Game initialization and setup
- Processing player moves
- Calculating tile movements and merges
- Score tracking
- Win/loss detection
- Game state serialization for persistence

## Grid and Tile System

The grid system manages the game board, while tiles represent the numbered elements that players combine.

### Grid

```mermaid
classDiagram
    class Grid {
        +size number
        +cells array
        +empty()
        +randomAvailableCell()
        +availableCells()
        +cellContent(cell)
        +insertTile(tile)
        +removeTile(tile)
        +withinBounds(position)
        +serialize()
    }
```

Sources: [js/grid.js:1-117]()

The `Grid` class manages a 2D array representing the game board. It provides methods to find available cells, check if cells are occupied, and insert or remove tiles.

### Tile

```mermaid
classDiagram
    class Tile {
        +x number
        +y number
        +value number
        +previousPosition object
        +mergedFrom array
        +savePosition()
        +updatePosition(position)
        +serialize()
    }
```

Sources: [js/tile.js:1-27]()

The `Tile` class represents individual numbered tiles on the board. Each tile has coordinates, a value, and tracks its previous position for animation purposes. The `mergedFrom` property records which tiles created this tile when merged.

## Game Flow

### Game Lifecycle Diagram

```mermaid
flowchart TD
    A["GameManager.setup()"] --> B["Grid initialization"]
    B --> C["GameManager.addStartTiles()"]
    C --> D["Player Input Loop"]
    D --> E["GameManager.move(direction)"]
    E --> F["Tile movement & merging"]
    F --> G["GameManager.addRandomTile()"]
    G --> H["GameManager.isGameTerminated()?"]
    H -->|"Game Over"| I["End Game"]
    H -->|"Continue"| D
    H -->|"Win, Keep Playing"| D
```

Sources: [js/game_manager.js:34-59](), [js/game_manager.js:129-191]()

### Initialization Process

When the game starts, the `GameManager.setup()` method initializes the game:

1. Check for a previous game state
2. If found, restore the grid, score, and game flags
3. If not, create a new grid and add initial tiles
4. Update the visual display

```javascript
this.grid = new Grid(this.size);
this.score = 0;
this.over = false;
this.won = false;
this.keepPlaying = false;
this.addStartTiles();
```

Sources: [js/game_manager.js:34-59]()

### Move Processing

The move processing flow is the heart of the game logic:

```mermaid
flowchart TD
    A["GameManager.move(direction)"] --> B["Check if game terminated"]
    B -->|"No"| C["Calculate move vector"]
    C --> D["Build traversal order"]
    D --> E["GameManager.prepareTiles()"]
    E --> F["Process grid cell by cell"]
    F --> G["Find farthest position"]
    G --> H["Check for merges"]
    H --> I["Move or merge tiles"]
    I --> J["Any tiles moved?"]
    J -->|"Yes"| K["Add random tile"]
    K --> L["Check for game over"]
    L --> M["Update display"]
```

Sources: [js/game_manager.js:129-191](), [js/game_manager.js:112-128]()

The move processing involves several key steps:

1. Calculate the direction vector based on player input
2. Determine the traversal order (important to process tiles in the correct sequence)
3. Save tile positions and clear merge information
4. For each cell in the grid:
   - Find the farthest position the tile can move
   - Check if a merge is possible
   - Move or merge the tile accordingly
5. If any tiles moved, add a new random tile
6. Check for game over conditions
7. Update the display

### Tile Merging Logic

The merging logic determines when and how tiles combine:

```mermaid
flowchart TD
    A["Check adjacent cell"] --> B["Contains tile?"]
    B -->|"No"| C["Move tile to farthest position"]
    B -->|"Yes"| D["Values match?"]
    D -->|"No"| C
    D -->|"Yes"| E["Already merged this move?"]
    E -->|"Yes"| C
    E -->|"No"| F["Create merged tile"]
    F --> G["Remove original tiles"]
    G --> H["Update score += merged.value"]
    H --> I["merged.value === 2048?"]
    I -->|"Yes"| J["Set won = true"]
```

Sources: [js/game_manager.js:151-177]()

Key merging rules:
- Tiles only merge if they have the same value
- A tile can only merge once per move
- When tiles merge, their values are added together
- If a merged tile reaches 2048, the player wins

### Random Tile Generation

After each successful move, a new tile is added to the board:

```javascript
// 90% chance of a 2 tile, 10% chance of a 4 tile
var value = Math.random() < 0.9 ? 2 : 4;
var tile = new Tile(this.grid.randomAvailableCell(), value);
this.grid.insertTile(tile);
```

Sources: [js/game_manager.js:69-75]()

The new tile appears in a random empty cell with a value of either 2 (90% probability) or 4 (10% probability).

### Win/Loss Detection

```mermaid
flowchart TD
    A["Check game status"] --> B["Any tile value == 2048?"]
    B -->|"Yes"| C["Set won = true"]
    B -->|"No"| D["Continue"]
    C --> E["keepPlaying enabled?"]
    E -->|"Yes"| D
    E -->|"No"| F["Game over"]
    D --> G["Any cells available?"]
    G -->|"Yes"| H["Game continues"]
    G -->|"No"| I["Check for possible merges"]
    I -->|"Merges possible"| H
    I -->|"No merges possible"| J["Set over = true"]
```

Sources: [js/game_manager.js:29-32](), [js/game_manager.js:169-170](), [js/game_manager.js:185-187](), [js/game_manager.js:238-268]()

The game checks for two winning/losing conditions:
1. **Win condition**: A tile with value 2048 is created (players can choose to continue playing)
2. **Loss condition**: No empty cells remain AND no moves are possible (adjacent tiles can't be merged)

The `movesAvailable()` method performs a comprehensive check for potential merges by examining all neighboring tiles.

## State Management

The game logic includes mechanisms to serialize and persist the game state:

```mermaid
flowchart TD
    A["GameManager.serialize()"] --> B["Create state object"]
    B --> C["Include grid, score, game flags"]

    D["GameManager.actuate()"] --> E["Update UI"]
    E --> F["Save best score"]
    F --> G["Game over?"]
    G -->|"Yes"| H["Clear game state"]
    G -->|"No"| I["Save current state"]
```

Sources: [js/game_manager.js:79-98](), [js/game_manager.js:101-110]()

The serialization process converts the current game state into a plain object that can be stored and later reconstructed. This includes the grid configuration, score, and game flags (won, over, keepPlaying).

## Move Vector Calculation

Direction vectors determine how tiles move across the grid:

| Direction | Vector | Code Reference |
|-----------|--------|----------------|
| Up | {x: 0, y: -1} | Direction 0 |
| Right | {x: 1, y: 0} | Direction 1 |
| Down | {x: 0, y: 1} | Direction 2 |
| Left | {x: -1, y: 0} | Direction 3 |

Sources: [js/game_manager.js:193-204]()

These vectors are used to calculate tile movement and determine traversal order when processing moves.

## Traversal Order

The traversal order is crucial for correct move processing:

```mermaid
flowchart TD
    A["Build traversals"] --> B["Create arrays for x and y"]
    B --> C["Direction is right?"]
    C -->|"Yes"| D["Reverse x traversal"]
    C -->|"No"| E["Direction is down?"]
    E -->|"Yes"| F["Reverse y traversal"]
    E -->|"No"| G["Use standard traversal"]
```

Sources: [js/game_manager.js:206-220]()

When processing moves, the grid must be traversed in the correct order to ensure tiles move properly. For example, when moving right, we must process the rightmost tiles first; otherwise, chained movements won't work correctly.

Sources: [js/game_manager.js:145-180]()

## Summary

The game logic of 2048 is built around the core classes of `GameManager`, `Grid`, and `Tile`, which work together to create the gameplay experience. The `GameManager` orchestrates the game flow, processing player moves, managing tile merging, and detecting win/loss conditions. The `Grid` provides the board structure, while `Tile` objects represent the numbered elements that players combine.

The key game mechanics include:
- Sliding tiles in four directions
- Merging tiles with the same value
- Adding a new tile after each move
- Tracking score based on merged tile values
- Detecting win (2048 tile created) and loss (no moves available) conditions

This modular architecture creates a clean separation of concerns, making the codebase maintainable and extensible.

---

