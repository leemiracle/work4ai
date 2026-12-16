# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- index.html
- js/game_manager.js
- style/main.css

</details>



This document provides a comprehensive introduction to the 2048 game repository, a browser-based sliding tile puzzle game where players combine numbered tiles to reach the 2048 tile. The overview explains the purpose of the codebase, its high-level architecture, and summarizes its core components.

For detailed information about the game architecture, see [Architecture](#1.1). For specifics about game rules and mechanics, see [Game Rules and Mechanics](#1.2).

## Purpose and Scope

The 2048 game repository implements a complete browser-based version of the popular 2048 puzzle game. The codebase provides:

- A responsive user interface that works on desktop and mobile devices
- Core game logic for tile movement and merging
- Score tracking and persistence between sessions
- Win/lose state management

This overview covers the high-level architecture, core components, and their interactions, serving as an entry point for understanding the entire codebase.

Sources: [index.html:1-99](), [js/game_manager.js:1-272]()

## High-Level Architecture

The 2048 game is built using a component-based architecture with clear separation of concerns. 

```mermaid
graph TD
    subgraph "User Interface"
        A["index.html"] --> B["application.js"]
        I["CSS Styling<br/>(main.css)"]
    end
    
    subgraph "Core Game Logic"
        B --> C["GameManager"]
        C --> D["Grid"]
        D --> E["Tile"]
    end
    
    subgraph "Support Systems"
        C --> F["KeyboardInputManager"]
        C --> G["HTMLActuator"]
        C --> H["LocalStorageManager"]
    end
```

**Architecture Overview:**
- **User Interface**: HTML structure and CSS styling that defines the game's appearance
- **Core Game Logic**: GameManager orchestrates the game state using Grid and Tile models
- **Support Systems**: Input handling, UI rendering, and state persistence

Sources: [index.html:1-99](), [js/game_manager.js:1-14]()

## Core Components

The 2048 game is organized into several distinct components, each with specific responsibilities:

| Component | File | Purpose |
|-----------|------|---------|
| GameManager | js/game_manager.js | Central controller that manages game state, processes moves, and coordinates other components |
| Grid | js/grid.js | Represents the game board's data structure and handles tile positioning |
| Tile | js/tile.js | Represents individual numbered tiles with position and value |
| KeyboardInputManager | js/keyboard_input_manager.js | Captures keyboard/touch input and converts to game commands |
| HTMLActuator | js/html_actuator.js | Updates the DOM to reflect the current game state |
| LocalStorageManager | js/local_storage_manager.js | Saves/loads game state using browser localStorage |

Sources: [index.html:88-97](), [js/game_manager.js:1-14]()

### Component Class Structure

```mermaid
classDiagram
    class "GameManager" {
        +size: number
        +inputManager: InputManager
        +storageManager: StorageManager
        +actuator: Actuator
        +startTiles: number
        +setup()
        +move(direction)
        +restart()
        +keepPlaying()
        +isGameTerminated()
    }
    
    class "Grid" {
        +size: number
        +cells: array
        +eachCell(callback)
        +cellsAvailable()
        +cellAvailable(cell)
        +cellContent(cell)
        +insertTile(tile)
        +removeTile(tile)
    }
    
    class "Tile" {
        +x: number
        +y: number
        +value: number
        +mergedFrom: array
        +savePosition()
        +updatePosition(position)
    }
    
    class "HTMLActuator" {
        +actuate(grid, metadata)
        +continueGame()
        +updateScore(score)
        +updateBestScore(bestScore)
        +message(won)
    }
    
    class "LocalStorageManager" {
        +getGameState()
        +setGameState(gameState)
        +getBestScore()
        +setBestScore(score)
        +clearGameState()
    }
    
    GameManager --> Grid: "creates/manages"
    Grid --> Tile: "contains"
    GameManager --> HTMLActuator: "updates UI via"
    GameManager --> LocalStorageManager: "persists state via"
```

Sources: [js/game_manager.js:1-272]()

## Data Flow and Game Mechanics

The following diagram illustrates how data flows through the system during gameplay:

```mermaid
sequenceDiagram
    participant "User" as User
    participant "KeyboardInputManager" as Input
    participant "GameManager" as Game
    participant "Grid" as Grid
    participant "HTMLActuator" as Renderer
    participant "LocalStorageManager" as Storage
    
    User->>Input: Key press/swipe
    Input->>Game: move event(direction)
    Game->>Game: prepareTiles()
    Game->>Game: getVector(direction)
    Game->>Game: buildTraversals(vector)
    
    loop For each cell in traversal order
        Game->>Grid: cellContent(cell)
        Game->>Game: findFarthestPosition(cell, vector)
        Game->>Game: moveTile(tile, position)
        
        alt Tiles can merge
            Game->>Game: Create merged tile
            Game->>Game: Update score
            Game->>Game: Check for win (2048 tile)
        end
    end
    
    alt Tiles moved
        Game->>Game: addRandomTile()
        Game->>Game: Check for game over
        Game->>Storage: Save game state
        Game->>Renderer: Update UI
    end
    
    Renderer-->>User: Visual feedback
```

Key game mechanics:
1. User input triggers movement in one of four directions
2. Tiles slide as far as possible in the chosen direction
3. When two tiles with the same value collide, they merge into one tile with double the value
4. After each move, a new tile (2 or 4) appears in a random empty cell
5. Game is won when a 2048 tile is created
6. Game is lost when no moves are possible

Sources: [js/game_manager.js:129-191](), [js/game_manager.js:16-32]()

## UI Components and Structure

The game's UI is composed of several HTML elements structured as follows:

```mermaid
graph TD
    subgraph "Container"
        A["Heading"] --> A1["Title (2048)"]
        A --> A2["Scores Container"]
        A2 --> A21["Score Container"]
        A2 --> A22["Best Container"]
        
        B["Above Game"] --> B1["Game Intro"]
        B --> B2["Restart Button"]
        
        C["Game Container"] --> C1["Grid Container"]
        C --> C2["Tile Container"]
        C --> C3["Game Message"]
        
        D["Game Explanation"]
    end
    
    C1 --> C11["Grid Cells (4x4)"]
    C2 --> C21["Tile Elements"]
    C3 --> C31["Message Text"]
    C3 --> C32["Keep Playing Button"]
    C3 --> C33["Retry Button"]
```

The game board is a 4×4 grid where tiles appear, move, and merge. The UI provides:
- Current and best scores at the top
- Game controls for restarting or continuing
- Visual feedback for game state (won/lost)
- Responsive design that adapts to different screen sizes

Sources: [index.html:20-86](), [style/main.css:13-186](), [style/main.css:536-758]()

## State Management

Game state is managed by the `GameManager` and persisted using the `LocalStorageManager`:

```mermaid
graph LR
    subgraph "Game State" 
        A["GameManager"]
        B["State Object"] 
        B1["grid: Grid representation"]
        B2["score: Current score"]
        B3["over: Game over flag"]
        B4["won: Win state flag"]
        B5["keepPlaying: Continue after win flag"]
    end
    
    subgraph "Persistence"
        C["LocalStorageManager"]
        D["Browser localStorage"]
    end
    
    A --> B
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    B --> B5
    
    A -->|"serialize()"| C
    C -->|"save"| D
    D -->|"load"| C
    C -->|"getGameState()"| A
```

The state management system:
- Tracks the current grid state, score, and game status
- Automatically saves the game state after each move
- Restores the previous game state when the page is reloaded
- Maintains the best score across sessions

Sources: [js/game_manager.js:101-110](), [js/game_manager.js:78-99]()

## Conclusion

The 2048 game codebase demonstrates a well-structured, component-based architecture with clear separation of concerns. The core game logic is encapsulated in the `GameManager`, with supporting classes handling specific responsibilities such as input management, UI rendering, and state persistence.

This modular design makes the code maintainable and extensible. For more detailed information about specific aspects of the game, refer to the other sections of this wiki:

- For user interface details, see [User Interface](#2)
- For in-depth game logic, see [Game Logic](#3)
- For visual components and animations, see [Visual Components](#4)
- For development guidance, see [Development Guide](#5)

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- index.html
- js/application.js
- js/game_manager.js
- js/html_actuator.js
- js/keyboard_input_manager.js
- js/local_storage_manager.js

</details>



## Purpose and Scope

This document describes the high-level architecture of the 2048 game, outlining the core components, their responsibilities, and how they interact to create the game experience. It covers the main structural elements, initialization process, data flow during gameplay, and state management approach.

For detailed information about the game rules and mechanics, see [Game Rules and Mechanics](#1.2). For UI-specific implementation details, refer to [User Interface](#2).

## Component Architecture

The 2048 game follows a modular architecture with clear separation of concerns between components. Each component has a specific responsibility, making the codebase maintainable and extensible.

### Core Components

```mermaid
graph TD
    A["GameManager"] --> B["Grid"]
    A --> C["KeyboardInputManager"]
    A --> D["HTMLActuator"]
    A --> E["LocalStorageManager"]
    B --> F["Tile"]
    
    A["GameManager"]
    B["Grid"]
    C["KeyboardInputManager"]
    D["HTMLActuator"]
    E["LocalStorageManager"]
    F["Tile"]
```

**Component Responsibilities:**

| Component | Responsibility |
|-----------|----------------|
| GameManager | Orchestrates game flow, manages game state, and coordinates between other components |
| Grid | Represents the game board and handles tile placement and movement logic |
| Tile | Represents individual number tiles with their values and positions |
| KeyboardInputManager | Captures keyboard and touch inputs and converts them to game commands |
| HTMLActuator | Renders the game state to the DOM and handles animations |
| LocalStorageManager | Manages persistence of game state and high scores |

Sources: [js/game_manager.js:1-14](), [js/html_actuator.js:1-8](), [js/keyboard_input_manager.js:1-16](), [js/local_storage_manager.js:21-27](), [js/application.js:1-4]()

## Initialization Flow

The game initialization process starts with the application.js file, which instantiates the GameManager with required dependencies. The GameManager then sets up the initial game state.

```mermaid
sequenceDiagram
    participant App as "application.js"
    participant GM as "GameManager"
    participant Grid
    participant KIM as "KeyboardInputManager"
    participant LSM as "LocalStorageManager"
    participant HA as "HTMLActuator"
    
    App->>GM: "instantiate(4, KeyboardInputManager, HTMLActuator, LocalStorageManager)"
    GM->>KIM: "new KeyboardInputManager()"
    GM->>LSM: "new LocalStorageManager()"
    GM->>HA: "new HTMLActuator()"
    
    KIM->>KIM: "listen()"
    KIM-->>GM: "bind events (move, restart, keepPlaying)"
    
    GM->>LSM: "getGameState()"
    
    alt Previous state exists
        LSM-->>GM: "return saved state"
        GM->>Grid: "new Grid(savedState.grid.size, savedState.grid.cells)"
        GM->>GM: "restore score, game status"
    else No previous state
        GM->>Grid: "new Grid(4)"
        GM->>GM: "initialize score, game status"
        GM->>GM: "addStartTiles()"
    end
    
    GM->>HA: "actuate(grid, metadata)"
```

Sources: [js/application.js:1-4](), [js/game_manager.js:1-14](), [js/game_manager.js:35-59]()

## Data Flow During Gameplay

The following diagram illustrates how data flows through the system when a player makes a move:

```mermaid
sequenceDiagram
    participant User
    participant KIM as "KeyboardInputManager"
    participant GM as "GameManager"
    participant Grid
    participant Tile
    participant LSM as "LocalStorageManager"
    participant HA as "HTMLActuator"
    
    User->>KIM: "keypress/touch"
    KIM->>GM: "emit('move', direction)"
    
    GM->>GM: "prepareTiles()"
    
    loop for each cell (in correct traversal order)
        GM->>Grid: "cellContent(cell)"
        Grid-->>GM: "tile"
        
        alt Tile exists
            GM->>GM: "findFarthestPosition(cell, vector)"
            
            alt Can merge with next tile
                GM->>Tile: "new Tile(position, value*2)"
                GM->>Grid: "insertTile(merged)"
                GM->>Grid: "removeTile(tile)"
                GM->>GM: "update score"
            else Cannot merge
                GM->>GM: "moveTile(tile, position)"
            end
        end
    end
    
    alt Tiles moved
        GM->>GM: "addRandomTile()"
        GM->>GM: "check for game over"
        GM->>LSM: "setGameState(state)"
        GM->>HA: "actuate(grid, metadata)"
    end
```

Sources: [js/game_manager.js:129-191](), [js/keyboard_input_manager.js:34-127]()

## Game State Management

The game maintains and persists its state using the LocalStorageManager, which provides an abstraction over the browser's localStorage API.

```mermaid
graph TD
    A["GameManager"] -->|"serialize()"| B["GameState"]
    B -->|"JSON.stringify()"| C["LocalStorageManager"]
    C -->|"setItem()"| D["localStorage/fakeStorage"]
    
    E["GameManager"] -->|"setup()"| F["LocalStorageManager"]
    F -->|"getItem()"| G["localStorage/fakeStorage"]
    G -->|"JSON.parse()"| H["GameState"]
    H --> E
    
    subgraph "GameState Structure"
        B["GameState"]
        B1["grid: Grid.serialize()"]
        B2["score: number"]
        B3["over: boolean"]
        B4["won: boolean"]
        B5["keepPlaying: boolean"]
        
        B --> B1
        B --> B2
        B --> B3
        B --> B4
        B --> B5
    end
```

The game state includes:

1. Grid state (size and cell contents)
2. Current score
3. Game status flags (over, won, keepPlaying)

The GameManager serializes this state for storage and retrieves it during initialization.

Sources: [js/game_manager.js:35-59](), [js/game_manager.js:79-97](), [js/game_manager.js:102-110](), [js/local_storage_manager.js:42-63]()

## Rendering System

The HTMLActuator is responsible for rendering the game state to the DOM. It manages the tile container, score displays, and game messages.

```mermaid
graph TD
    A["GameManager"] -->|"actuate(grid, metadata)"| B["HTMLActuator"]
    
    B -->|"clearContainer()"| C["tileContainer"]
    B -->|"addTile()"| C
    B -->|"updateScore()"| D["scoreContainer"]
    B -->|"updateBestScore()"| E["bestContainer"]
    B -->|"message()"| F["messageContainer"]
    
    subgraph "Tile Rendering"
        G["addTile()"]
        G -->|"create elements"| H["wrapper div"]
        G -->|"apply classes"| H
        H -->|"appendChild"| I["inner div"]
        G -->|"requestAnimationFrame()"| J["position updates"]
    end
```

The rendering process includes:

1. Clearing the tile container
2. Creating and positioning tile elements based on the current grid state
3. Updating score displays
4. Showing game messages (win/lose) when appropriate

The HTMLActuator uses CSS classes and requestAnimationFrame for smooth animations.

Sources: [js/html_actuator.js:1-8](), [js/html_actuator.js:10-36](), [js/html_actuator.js:49-91]()

## Input Handling

The KeyboardInputManager captures keyboard and touch inputs, converting them to game commands that are sent to the GameManager.

```mermaid
graph TD
    A["KeyboardInputManager"] -->|"listen()"| B["Event Listeners"]
    
    B --> C["keydown event"]
    B --> D["touch events"]
    B --> E["button click events"]
    
    C -->|"map key to direction"| F["emit('move', direction)"]
    D -->|"calculate swipe direction"| F
    E -->|"emit event"| G["Game Events"]
    
    G --> H["move"]
    G --> I["restart"]
    G --> J["keepPlaying"]
    
    F --> K["GameManager.move()"]
    H --> K
    I --> L["GameManager.restart()"]
    J --> M["GameManager.keepPlaying()"]
```

The input manager supports:

1. Arrow keys (and WASD/Vim keys) for movement
2. Touch swipes for movement on mobile devices
3. Button clicks for game actions (restart, keep playing)

It uses an event emitter pattern to communicate with the GameManager.

Sources: [js/keyboard_input_manager.js:1-16](), [js/keyboard_input_manager.js:18-32](), [js/keyboard_input_manager.js:34-127]()

## Application Entry Point

The application.js file serves as the entry point for the game. It waits for the browser to be ready for rendering and then initializes the GameManager with all required dependencies.

```javascript
window.requestAnimationFrame(function () {
  new GameManager(4, KeyboardInputManager, HTMLActuator, LocalStorageManager);
});
```

This simple initialization setup showcases the clean dependency injection approach used throughout the codebase.

Sources: [js/application.js:1-4]()

## Cross-Component Interactions

The following diagram illustrates the key interactions between components during a complete game loop:

```mermaid
flowchart LR
    A["User Input"] --> B["KeyboardInputManager"]
    B -->|"emit('move', direction)"| C["GameManager"]
    C -->|"update"| D["Grid"]
    D -->|"update"| E["Tile"]
    C -->|"actuate()"| F["HTMLActuator"]
    F --> G["DOM Updates"]
    C -->|"serialize()"| H["LocalStorageManager"]
    H --> I["localStorage"]
    I -->|"load on startup"| C
```

Sources: [js/game_manager.js:1-14](), [js/game_manager.js:79-97](), [js/keyboard_input_manager.js:18-32]()

---

# Page: Game Rules and Mechanics

# Game Rules and Mechanics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/game_manager.js
- js/grid.js
- js/tile.js

</details>



This document explains the core rules and mechanics of the 2048 game, including how tiles move and merge, scoring system, and win/lose conditions. For information about the user interface implementation, see [User Interface](#2), and for details about the code implementation of game logic, see [Game Logic](#3).

## Overview of 2048

2048 is a sliding tile puzzle game played on a 4×4 grid. The objective is to combine tiles with the same number to create a tile with the value 2048.

Sources: [js/game_manager.js:1-14]()

## Game Grid and Tiles

The game is played on a 4×4 grid (defined by `size`), which can contain tiles with numerical values. Each tile has a position on the grid (x, y coordinates) and a value (2, 4, 8, 16, etc.).

```mermaid
graph TD
    subgraph "Grid Structure"
        A["Grid (4×4)"] --> B1["Row 0"]
        A --> B2["Row 1"]
        A --> B3["Row 2"]
        A --> B4["Row 3"]
        
        B1 --> C1["Cell (0,0)"]
        B1 --> C2["Cell (0,1)"]
        B1 --> C3["Cell (0,2)"]
        B1 --> C4["Cell (0,3)"]
        
        C1 --> D1["Tile (optional)"]
        
        D1 --> E1["Position (x,y)"]
        D1 --> E2["Value (2,4,8,...)"]
        D1 --> E3["mergedFrom (tracks merges)"]
        D1 --> E4["previousPosition (tracks movement)"]
    end
```

Sources: [js/grid.js:1-19](), [js/tile.js:1-8]()

## Game Initialization

When the game starts:

1. A 4×4 grid is created with all cells empty
2. Two random tiles are placed on the grid
3. Each new tile has a value of either 2 (90% probability) or 4 (10% probability)

```mermaid
sequenceDiagram
    participant "GameManager" as GM
    participant "Grid" as G
    participant "Tile" as T
    
    GM->>GM: "setup()"
    GM->>G: "new Grid(size)"
    GM->>GM: "addStartTiles()"
    loop for each start tile (2 tiles)
        GM->>GM: "addRandomTile()"
        GM->>G: "cellsAvailable()"
        G-->>GM: "available cells"
        GM->>GM: "Generate random value (2 or 4)"
        GM->>T: "new Tile(position, value)"
        GM->>G: "insertTile(tile)"
    end
```

Sources: [js/game_manager.js:34-75]()

## Movement Mechanics

The player can move tiles in four directions:
- Up (0)
- Right (1)
- Down (2)
- Left (3)

During a move, all tiles slide as far as possible in the selected direction until they reach either the edge of the grid or another tile. The movement process is as follows:

1. For each cell in the grid (traversed in the appropriate order):
   - If the cell contains a tile:
     - Find the farthest position it can move to
     - If the next position contains a tile with the same value, merge them
     - Otherwise, move to the farthest empty position

```mermaid
flowchart TD
    A["User Input (Direction)"] --> B["GameManager.move(direction)"]
    B --> C["Get movement vector"]
    C --> D["Build traversal order"]
    D --> E["For each cell in traversal order"]
    
    E --> F{"Cell contains\na tile?"}
    F -- "No" --> E
    F -- "Yes" --> G["Find farthest position\nand next position"]
    
    G --> H{"Next position has\nsame value tile?"}
    H -- "Yes" --> I["Merge tiles\n- Create new tile with double value\n- Remove original tiles\n- Add value to score\n- Check for 2048 win condition"]
    H -- "No" --> J["Move tile to\nfarthest position"]
    
    I --> K{"Any tile moved?"}
    J --> K
    
    K -- "Yes" --> L["Add a new random tile\nCheck if moves available\nUpdate display"]
    K -- "No" --> M["No change in grid\n(Invalid move)"]
```

Sources: [js/game_manager.js:129-191](), [js/game_manager.js:192-236]()

## Tile Merging

When two tiles with the same value collide during a move, they merge into a single tile with the sum of their values. Key rules for merging:

1. A tile can only merge once per move
2. When tiles merge, the score increases by the value of the resulting tile
3. Tiles slide as far as possible before merging

For example, a row with [2, 2, 2, 2] would become [4, 4, 0, 0] after a left move, not [8, 0, 0, 0], because each tile can only merge once per move.

```mermaid
graph LR
    subgraph "Before Move (Left)"
        A1["2"] --- A2["2"] --- A3["2"] --- A4["2"]
    end
    
    subgraph "After Move (Left)"
        B1["4"] --- B2["4"] --- B3["empty"] --- B4["empty"]
    end
    
    subgraph "Merge Mechanics in Code"
        C1["tile"] --> C2{"next.value === tile.value\n&& !next.mergedFrom"}
        C2 -- "true" --> C3["Create merged tile\nwith value*2"]
        C3 --> C4["Update score\n(+merged.value)"]
        C4 --> C5["Check for 2048\nwin condition"]
    end
```

Sources: [js/game_manager.js:155-171]()

## Scoring System

The scoring system in 2048 works as follows:

1. The player's score increases each time tiles merge
2. The increase equals the value of the newly created tile
3. The game keeps track of the player's best score across sessions

For example:
- Merging two "2" tiles creates a "4" tile and adds 4 points
- Merging two "4" tiles creates an "8" tile and adds 8 points
- And so on...

| Merged Tiles | New Tile | Points Added |
|--------------|----------|--------------|
| 2 + 2        | 4        | 4            |
| 4 + 4        | 8        | 8            |
| 8 + 8        | 16       | 16           |
| 16 + 16      | 32       | 32           |
| 32 + 32      | 64       | 64           |
| 64 + 64      | 128      | 128          |
| 128 + 128    | 256      | 256          |
| 256 + 256    | 512      | 512          |
| 512 + 512    | 1024     | 1024         |
| 1024 + 1024  | 2048     | 2048         |

Sources: [js/game_manager.js:166-167](), [js/game_manager.js:79-82]()

## Win and Lose Conditions

### Win Condition
The player wins when they create a tile with the value 2048. When this happens:
1. The `won` flag is set to `true`
2. A win message is displayed
3. The player can choose to continue playing ("Keep going" option)

If the player chooses to keep playing, they can continue to create tiles with values beyond 2048 (4096, 8192, etc.).

### Lose Condition
The player loses when no more moves are possible, which happens when:
1. All cells are filled with tiles, AND
2. No adjacent tiles have the same value (no merges possible)

```mermaid
flowchart TD
    A["Check game state"] --> B{"Is game already\nterminated?"}
    B -- "Yes" --> C["Exit (no action)"]
    B -- "No" --> D["Process move"]
    
    D --> E{"Any tiles moved?"}
    E -- "No" --> F["No change (invalid move)"]
    E -- "Yes" --> G["Add random tile"]
    
    G --> H{"Moves available?"}
    H -- "No" --> I["Game Over\n(this.over = true)"]
    H -- "Yes" --> J["Continue game"]
    
    subgraph "Win Condition Check"
        K["Tile merge"] --> L{"Merged.value === 2048?"}
        L -- "Yes" --> M["Win!\n(this.won = true)"]
        L -- "No" --> N["Continue"]
    end
    
    subgraph "Available Moves Check"
        O["this.movesAvailable()"] --> P{"Empty cells\navailable?"}
        P -- "Yes" --> Q["Moves available"]
        P -- "No" --> R{"Adjacent tiles\nwith same value?"}
        R -- "Yes" --> Q
        R -- "No" --> S["No moves available"]
    end
```

Sources: [js/game_manager.js:29-32](), [js/game_manager.js:169-170](), [js/game_manager.js:184-187](), [js/game_manager.js:237-268]()

## Game State Management

The game tracks several state variables:

- `grid`: Current arrangement of tiles
- `score`: Current score
- `over`: Whether the game is over (lost)
- `won`: Whether the player has reached 2048
- `keepPlaying`: Whether the player has chosen to continue after winning

Game state is persisted using the `LocalStorageManager` to allow resuming a game after refreshing the browser or returning later.

```mermaid
graph TD
    subgraph "GameManager State"
        A1["grid"] --> A2["Represents the 4×4 board\nand all tile positions"]
        B1["score"] --> B2["Current game score"]
        C1["over"] --> C2["Game over status (lose)"]
        D1["won"] --> D2["Win status (reached 2048)"]
        E1["keepPlaying"] --> E2["Continue after winning"]
    end
    
    subgraph "Game Status Determination"
        F["isGameTerminated()"] --> G{"this.over || (this.won && !this.keepPlaying)"}
        G -- "true" --> H["Game ended\n(block further moves)"]
        G -- "false" --> I["Game active\n(allow moves)"]
    end
```

Sources: [js/game_manager.js:29-32](), [js/game_manager.js:46-51](), [js/game_manager.js:101-109]()

## Game Cycle

The complete cycle of a move in 2048:

1. User makes an input (up, down, left, or right)
2. The game checks if the move is valid (game not terminated)
3. The game processes the move:
   - Tiles slide in the selected direction
   - Same-value tiles merge when they collide
   - Score increases with each merge
   - Check for the 2048 win condition
4. If any tiles moved:
   - Add a new tile (2 or 4) in a random empty cell
   - Check if any moves are still available
   - If no moves available, the game is over

The cycle repeats until the player either:
- Reaches 2048 and chooses not to continue
- Has no valid moves left (game over)
- Restarts the game

Sources: [js/game_manager.js:129-191]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- index.html
- style/main.css
- style/main.scss

</details>



## Purpose and Scope

This document provides a comprehensive overview of the 2048 game's user interface components, their organization, and how they interact to create the game experience. It covers the HTML structure, UI components, styling, animations, and responsive design aspects of the game interface. For details about the HTML markup specifically, see [HTML Structure](#2.1). For CSS styling details, see [CSS Styling](#2.2).

## UI Component Hierarchy

The 2048 game interface is organized in a structured hierarchy of components that handle different aspects of the game presentation.

```mermaid
graph TD
    A["Container"] --> B["Heading"]
    A --> C["Above-Game"]
    A --> D["Game-Container"]
    A --> E["Game-Explanation"]
    
    B --> B1["Title"]
    B --> B2["Scores-Container"]
    B2 --> B21["Score-Container"]
    B2 --> B22["Best-Container"]
    
    C --> C1["Game-Intro"]
    C --> C2["Restart-Button"]
    
    D --> D1["Grid-Container"]
    D --> D2["Tile-Container"]
    D --> D3["Game-Message"]
    
    D1 --> D11["Grid-Cells"]
    D2 --> D21["Tiles"]
    D3 --> D31["Message Text"]
    D3 --> D32["Keep-Playing-Button"]
    D3 --> D33["Retry-Button"]
```

Sources: [index.html:20-86](), [style/main.css:118-121]()

## Main UI Components

### 1. Game Header

The game header contains the title and score display components:

- **Title**: Displays "2048" as the game name
- **Scores Container**: Houses two score elements:
  - **Score Container**: Shows the current game score
  - **Best Container**: Shows the highest score achieved

These elements are styled to be prominent at the top of the game interface, with the title aligned left and scores aligned right.

```mermaid
flowchart LR
    A["Heading"] --> B["Title"]
    A --> C["Scores-Container"]
    C --> D["Score-Container"]
    C --> E["Best-Container"]
    D --> F["Score Value"]
    D --> G["'Score' Label"]
    E --> H["Best Value"]
    E --> I["'Best' Label"]
```

Sources: [index.html:21-27](), [style/main.css:13-96]()

### 2. Game Controls

The game controls appear in the "Above-Game" section and include:

- **Game Introduction**: A brief text explaining the game objective
- **Restart Button**: A button labeled "New Game" that resets the game state

The restart button is designed as a prominent call-to-action with contrasting colors to be easily identifiable.

Sources: [index.html:29-32](), [style/main.css:510-531]()

### 3. Game Board

The game board is the central element of the UI where the actual gameplay takes place:

- **Game Container**: The main container that houses the grid and tiles
- **Grid Container**: Defines the 4x4 grid structure with:
  - **Grid Rows**: Four horizontal rows
  - **Grid Cells**: Four cells in each row, forming 16 cells total
- **Tile Container**: Holds the dynamic tile elements that appear during gameplay

Tiles appear within the tile container and are absolutely positioned to align with the grid cells. Each tile displays a number (2, 4, 8, etc.) and is styled according to its value.

```mermaid
flowchart TD
    A["Game-Container"] --> B["Grid-Container"]
    A --> C["Tile-Container"]
    A --> D["Game-Message"]
    
    B --> E["Grid-Row (×4)"]
    E --> F["Grid-Cell (×4)"]
    
    C --> G["Tile"]
    G --> H["tile-inner"]
    G --> I["Position Classes\n(tile-position-x-y)"]
    G --> J["Value Classes\n(tile-2, tile-4, etc.)"]
    G --> K["State Classes\n(tile-new, tile-merged)"]
```

Sources: [index.html:34-73](), [style/main.css:140-314](), [style/main.css:316-395]()

### 4. Game Messages

The game message system overlays the game board to display important notifications:

- **Game Message Container**: An overlay that appears on win/loss conditions
- **Message Text**: Displays "Game Over" or "You Win" messages
- **Action Buttons**:
  - **Keep Playing Button**: Appears on win, allows the player to continue
  - **Retry Button**: Appears on both win and loss, restarts the game

The message overlay uses a semi-transparent background and animation effects to smoothly appear when triggered.

Sources: [index.html:35-41](), [style/main.css:159-202]()

## Tile System

The tile system is a key visual component that displays the numbered tiles with distinctive appearances based on their values.

```mermaid
flowchart LR
    A["Tile"] --> B["tile-position-x-y\n(Position Classes)"]
    A --> C["tile-2, tile-4, etc.\n(Value Classes)"]
    A --> D["tile-new/tile-merged\n(State Classes)"]
    
    B --> E["CSS Transform\n(Positions tiles on grid)"]
    C --> F["Color Scheme\n(Based on value)"]
    C --> G["Font Size\n(Adjusts for large numbers)"]
    D --> H["Animation\n(appear/pop effects)"]
```

The tile system uses CSS classes to:
1. Position tiles on the grid using transform properties
2. Style tiles with specific colors based on their values
3. Apply appropriate font sizes (smaller for larger numbers)
4. Add state-specific animations for new or merged tiles

Each tile value has a distinctive color scheme:
- Lower values (2, 4): Light beige tones
- Medium values (8, 16, 32, 64): Orange to red gradient
- Higher values (128, 256, 512, 1024, 2048): Gold tones with increasing intensity
- Super tiles (>2048): Dark gray

Sources: [style/main.css:231-395](), [style/main.scss:314-415]()

## Animation System

The game uses several CSS animations to enhance the user experience:

```mermaid
flowchart TD
    A["CSS Animations"] --> B["appear"]
    A --> C["pop"]
    A --> D["move-up"]
    A --> E["fade-in"]
    
    B --> B1["New Tile Animation\n(Scale from 0 to 1)"]
    C --> C1["Merged Tile Animation\n(Pop effect with scale)"]
    D --> D1["Score Addition Animation\n(Moves up and fades)"]
    E --> E1["Game Message Animation\n(Fades in when game ends)"]
```

The animation system includes:
1. **Appear Animation**: Applied to new tiles as they spawn (scale from 0 to 1)
2. **Pop Animation**: Applied to tiles when they merge (scale from 0 to 1.2 to 1)
3. **Move-up Animation**: Applied to score additions (moves up and fades out)
4. **Fade-in Animation**: Applied to game messages (fades in on game over/win)

These animations are implemented using CSS keyframes and transitions, with vendor prefixes to ensure cross-browser compatibility.

Sources: [style/main.css:25-48](), [style/main.css:122-139](), [style/main.css:397-508]()

## Responsive Design

The game adapts to different screen sizes, particularly focusing on mobile devices:

```mermaid
flowchart LR
    A["Responsive Design\n(Media Query: 520px)"] --> B["Desktop Layout"]
    A --> C["Mobile Layout"]
    
    B --> B1["Container: 500px"]
    B --> B2["Game Board: 500px × 500px"]
    B --> B3["Tile Size: 107px"]
    B --> B4["Font Size: 18px"]
    
    C --> C1["Container: 280px"]
    C --> C2["Game Board: 280px × 280px"]
    C --> C3["Tile Size: 58px"]
    C --> C4["Font Size: 15px"]
```

The responsive design adjusts:
1. Container and game board dimensions
2. Tile sizes and positions
3. Font sizes for all text elements
4. Spacing and margins between elements
5. Layout of game controls for better touchscreen usability

The breakpoint for these changes is 520px, targeting mobile devices specifically.

The game also implements touch optimization with meta tags to ensure proper display and interaction on mobile devices.

Sources: [style/main.css:536-758](), [style/main.scss:475-549](), [index.html:14-17]()

## UI State Management

The UI reflects different game states through visual changes:

| Game State | UI Changes |
|------------|------------|
| Normal gameplay | Grid with tiles displayed |
| New tile appears | Tile appears with "appear" animation |
| Tiles merge | Merged tile shows "pop" animation |
| Score increases | Score number updates with "move-up" animation |
| Game won | Overlay appears with yellow background, "You win!" message, and both "Keep playing" and "Try again" buttons |
| Game over | Overlay appears with white background, "Game over!" message, and "Try again" button |

The game message overlay system uses the same container but alters its appearance based on the game state, using the classes `game-won` and `game-over` to control visibility and styling.

Sources: [style/main.css:159-202](), [style/main.css:591-635]()

## Touch and Input Handling

The game container incorporates several properties to optimize touch interaction:

- `-webkit-touch-callout: none`
- `-ms-touch-callout: none`
- `-webkit-user-select: none`
- `-moz-user-select: none`
- `-ms-user-select: none`
- `-ms-touch-action: none`
- `touch-action: none`

These properties prevent text selection and default touch behaviors that might interfere with the game's swipe mechanics.

Sources: [style/main.css:144-151](), [style/main.css:577-584]()

The game's UI is designed to work seamlessly with both keyboard input (arrow keys) and touch gestures (swipes), with the input handling managed by the `KeyboardInputManager` component (covered in detail in [Input Handling](#3.3)).

---

# Page: HTML Structure

# HTML Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- index.html

</details>



This document details the HTML elements that make up the 2048 game and explains how they are organized in the DOM. For information about styling these elements with CSS, see [CSS Styling](#2.2). For details on how these elements are manipulated by the rendering system, see [Rendering System](#4.1).

## Overview

The 2048 game consists of a single HTML page that provides the structural framework for the game interface. The HTML structure is designed to be semantic, responsive, and organized into logical sections that represent different aspects of the game.

```mermaid
graph TD
    subgraph "HTML Document Structure"
        BODY["body"]
        CONTAINER["container"]
        BODY --> CONTAINER
        CONTAINER --> HEADING["heading"]
        CONTAINER --> ABOVE["above-game"]
        CONTAINER --> GAME["game-container"]
        CONTAINER --> EXPLANATION["game-explanation"]
        CONTAINER --> NOTES["notes & credits"]
    end

    subgraph "JavaScript Files"
        APP["application.js"]
        GM["game_manager.js"]
        HA["html_actuator.js"]
        KIM["keyboard_input_manager.js"]
        LSM["local_storage_manager.js"]
        GRID["grid.js"]
        TILE["tile.js"]
    end

    HA -.-> GAME
    HA -.-> HEADING
    KIM -.-> BODY
    GM -.-> HA
```

Sources: [index.html:19-86]()

## Main Container Structure

The entire game is wrapped in a `.container` div that organizes the content into five distinct sections:

| Section | Class | Purpose |
|---------|-------|---------|
| Heading | `.heading` | Contains the game title and score displays |
| Above Game | `.above-game` | Contains game introduction and restart button |
| Game Container | `.game-container` | Houses the game grid, tiles, and game state messages |
| Game Explanation | `.game-explanation` | Provides instructions on how to play |
| Notes & Credits | N/A | Contains additional notes and attribution information |

```mermaid
graph TD
    subgraph "Main Container Structure"
        CONTAINER["container"]
        CONTAINER --> HEADING["heading"]
        CONTAINER --> ABOVE["above-game"]
        CONTAINER --> GAME["game-container"]
        CONTAINER --> EXPLANATION["game-explanation"]
        CONTAINER --> NOTES["notes & attribution"]
    end
```

Sources: [index.html:20-86]()

## Heading Section

The heading section contains the game title and score displays:

```mermaid
graph TD
    subgraph "Heading Section"
        HEADING["heading"]
        TITLE["title: '2048'"]
        SCORES["scores-container"]
        SCORE["score-container"]
        BEST["best-container"]
        
        HEADING --> TITLE
        HEADING --> SCORES
        SCORES --> SCORE
        SCORES --> BEST
    end
```

The score containers are dynamically updated by the `HTMLActuator` class to display the current and best scores.

Sources: [index.html:21-27]()

## Above Game Section

This section appears above the main game grid and contains introductory text and the "New Game" button:

```mermaid
graph TD
    subgraph "Above Game Section"
        ABOVE["above-game"]
        INTRO["game-intro"]
        RESTART["restart-button"]
        
        ABOVE --> INTRO
        ABOVE --> RESTART
    end
```

The restart button triggers a new game when clicked, through event listeners set up in the `HTMLActuator`.

Sources: [index.html:29-32]()

## Game Container

The game container is the core interactive element of the game, housing three main components:

```mermaid
graph TD
    subgraph "Game Container Structure"
        GAME["game-container"]
        MESSAGE["game-message"]
        GRID["grid-container"]
        TILE["tile-container"]
        
        GAME --> MESSAGE
        GAME --> GRID
        GAME --> TILE
        
        MESSAGE --> MSG_TEXT["message text"]
        MESSAGE --> LOWER["lower"]
        LOWER --> KEEP["keep-playing-button"]
        LOWER --> RETRY["retry-button"]
        
        GRID --> GRID_ROWS["grid-row (×4)"]
        GRID_ROWS --> GRID_CELLS["grid-cell (×16)"]
        
        TILE --> DYNAMIC["dynamically created tiles"]
    end
```

### Game Message

The `.game-message` div displays win/lose messages and offers options to keep playing or restart:

- A paragraph element for the message text
- A `.lower` div containing action buttons:
  - `.keep-playing-button` to continue after winning
  - `.retry-button` to restart after winning or losing

The message container is hidden by default and shown with appropriate CSS classes when triggered by game events.

### Grid Container

The `.grid-container` represents the 4×4 grid of the game:

- Contains 4 `.grid-row` elements
- Each row contains 4 `.grid-cell` elements
- This creates a static 4×4 grid where tiles can be positioned

### Tile Container

The `.tile-container` starts empty and is dynamically populated with tile elements by the `HTMLActuator` class as the game progresses. Tiles are positioned absolutely within this container, overlaying the grid cells.

Sources: [index.html:34-73]()

## Game Explanation

A simple paragraph with instructions on how to play the game:

```html
<p class="game-explanation">
  <strong class="important">How to play:</strong> Use your <strong>arrow keys</strong> to move the tiles. When two tiles with the same number touch, they <strong>merge into one!</strong>
</p>
```

Sources: [index.html:75-77]()

## HTML and JavaScript Integration

The following diagram illustrates how the HTML structure integrates with the JavaScript components:

```mermaid
graph TD
    subgraph "HTML Elements"
        CONTAINER["container"]
        SCORES["scores-container"]
        GRID_CONTAINER["grid-container"]
        TILE_CONTAINER["tile-container"]
        MSG_CONTAINER["game-message"]
        RESTART["restart-button"]
    end
    
    subgraph "JavaScript Components"
        GAME_MANAGER["GameManager"]
        HTML_ACTUATOR["HTMLActuator"]
        INPUT_MANAGER["KeyboardInputManager"]
        STORAGE_MANAGER["LocalStorageManager"]
        GRID["Grid"]
        TILE["Tile"]
    end
    
    HTML_ACTUATOR -->|"Updates"| SCORES
    HTML_ACTUATOR -->|"Populates"| TILE_CONTAINER
    HTML_ACTUATOR -->|"Shows/Hides"| MSG_CONTAINER
    
    INPUT_MANAGER -->|"Listens for clicks on"| RESTART
    
    GAME_MANAGER -->|"Controls"| HTML_ACTUATOR
    GAME_MANAGER -->|"Uses"| GRID
    GRID -->|"Contains"| TILE
    
    STORAGE_MANAGER -->|"Persists game state"| GAME_MANAGER
```

Key interactions:

1. The `HTMLActuator` manipulates the DOM to:
   - Update score displays
   - Create, position, and remove tile elements
   - Show game messages

2. The `KeyboardInputManager` listens for:
   - Keyboard events on the document
   - Click events on buttons like the restart button

3. The `GameManager` orchestrates all game logic and uses the other components to update the UI accordingly

Sources: [index.html:88-97]()

## Script Loading

At the bottom of the HTML document, scripts are loaded in a specific order to ensure proper dependency resolution:

1. Polyfills for browser compatibility
2. Core game component scripts
3. Application initialization script

```mermaid
flowchart TD
    subgraph "Script Loading Order"
        POLYFILLS["Polyfills (bind, classlist, animframe)"]
        MODULES["Game Modules"]
        APP["application.js"]
        
        POLYFILLS --> MODULES
        MODULES --> APP
        
        subgraph "Game Modules"
            KIM["keyboard_input_manager.js"]
            HTML["html_actuator.js"]
            GRID["grid.js"]
            TILE["tile.js"]
            LSM["local_storage_manager.js"]
            GM["game_manager.js"]
        end
    end
```

The application script initializes the game by creating instances of the game components and connecting them together.

Sources: [index.html:88-97]()

## Mobile Optimization Meta Tags

The HTML includes several meta tags specifically for mobile optimization:

- `viewport` settings to control display on mobile devices
- `apple-mobile-web-app-capable` for iOS web app support
- Various `apple-touch-icon` and `apple-touch-startup-image` links for iOS home screen support

These tags enable the game to function well as a mobile web app and provide appropriate icons when added to a device's home screen.

Sources: [index.html:9-17]()

## Summary

The HTML structure of the 2048 game consists of a clean, semantically-organized document that provides the necessary containers and elements for the JavaScript code to create and manage the game. The structure is designed to be responsive and accessible, with clear separation between the game grid, tile elements, score displays, and message areas.

While the HTML itself is relatively simple, it provides the essential framework upon which the JavaScript code builds to create the interactive game experience. The DOM elements are manipulated by the `HTMLActuator` to reflect the current game state managed by the `GameManager`.

---

# Page: CSS Styling

# CSS Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- style/helpers.scss
- style/main.css
- style/main.scss

</details>



This document details the CSS styling system for the 2048 game, covering the color schemes, visual elements, animations, and responsive design implementations. For information about the HTML structure that these styles are applied to, see [HTML Structure](#2.1). For details on extending the styling system, see [Styling with SCSS](#5.1).

## Styling Architecture

The 2048 game uses SCSS (Sass) as a preprocessor for CSS styling, which is then compiled into standard CSS. The styling system is organized with a modular approach that separates concerns and enhances maintainability.

```mermaid
flowchart TD
    A["main.scss"] --> B["Compiled CSS"]
    C["helpers.scss"] --> A
    D["fonts/clear-sans.css"] --> A
    
    A --> E["Base Styling"]
    A --> F["Layout Components"]
    A --> G["Game Elements"]
    A --> H["Animations"]
    A --> I["Responsive Design"]
    
    F --> F1["Container"]
    F --> F2["Grid & Cells"]
    F --> F3["Score Display"]
    
    G --> G1["Tiles"]
    G --> G2["Buttons"]
    G --> G3["Game Messages"]
    
    H --> H1["appear"]
    H --> H2["pop"]
    H --> H3["move-up"]
    H --> H4["fade-in"]
    
    C --> C1["Mixins"]
    C --> C2["Functions"]
    C --> C3["Media Queries"]
```

Sources: [style/main.scss:1-3](), [style/helpers.scss:1-82]()

## Core Variables and Constants

The styling system is built around a set of core variables that define the game's visual identity. These variables control dimensions, colors, timing, and other visual aspects.

| Category | Variable | Value | Purpose |
|----------|----------|-------|---------|
| Dimensions | `$field-width` | 500px | Main game board width |
| Dimensions | `$grid-spacing` | 15px | Space between grid cells |
| Dimensions | `$grid-row-cells` | 4 | Number of cells per row |
| Dimensions | `$tile-size` | ~106.25px | Calculated tile size |
| Colors | `$text-color` | #776E65 | Main text color |
| Colors | `$bright-text-color` | #f9f6f2 | Light text for contrast |
| Colors | `$tile-color` | #eee4da | Base tile color |
| Colors | `$tile-gold-color` | #edc22e | Goal (2048) tile color |
| Colors | `$game-container-background` | #bbada0 | Game board background |
| Timing | `$transition-speed` | 100ms | Animation speed |
| Breakpoints | `$mobile-threshold` | 520px | Mobile layout trigger |

Sources: [style/main.scss:4-22]()

## Color Scheme

The game employs a carefully designed color progression for the tiles, where higher-value tiles have deeper golden hues. This creates a visual hierarchy that helps players quickly recognize tile values.

```mermaid
graph TD
    A["Tile Color Progression"]
    A --> B["Tile-2: #eee4da"]
    A --> C["Tile-4: #ede0c8"]
    A --> D["Tile-8: #f2b179"]
    A --> E["Tile-16: #f59563"]
    A --> F["Tile-32: #f67c5f"]
    A --> G["Tile-64: #f65e3b"]
    A --> H["Tile-128: #edcf72"]
    A --> I["Tile-256: #edcc61"]
    A --> J["Tile-512: #edc850"]
    A --> K["Tile-1024: #edc53f"]
    A --> L["Tile-2048: #edc22e"]
    A --> M["Tile-super: #3c3a32"]
    
    N["Text Color"]
    N --> O["2-4: #776E65 (Dark)"]
    N --> P["8+: #f9f6f2 (Light)"]
```

The color system uses:
- Lighter beige tones (#eee4da, #ede0c8) for low-value tiles (2, 4)
- Orange tones (#f2b179, #f59563, #f67c5f, #f65e3b) for medium-value tiles (8, 16, 32, 64)
- Gold tones with increasing brightness for high-value tiles (128, 256, 512, 1024, 2048)
- A special dark color (#3c3a32) for tiles beyond 2048

Text colors switch from dark to light at the 8-tile threshold to maintain readability as the background colors change.

Sources: [style/main.scss:331-395](), [style/main.css:331-395]()

## Layout Components

### Game Container

The game container defines the main playing area and establishes the dimensions and positioning of the game elements.

| Property | Value | Purpose |
|----------|-------|---------|
| Width/Height | 500px | Square game board |
| Padding | 15px | Inner spacing |
| Background | #bbada0 | Board background |
| Border-radius | 6px | Rounded corners |
| Margin-top | 40px | Space from header |

Sources: [style/main.scss:172-250](), [style/main.css:140-202]()

### Grid and Cells

The game grid provides the visual structure for the game board, with individual cells representing tile positions.

```mermaid
graph TD
    A["grid-container"] --> B["grid-row (×4)"]
    B --> C["grid-cell (×4)"]
    
    D["tile-container"] --> E["tile"]
    E --> F["tile-inner"]
    
    subgraph "Visual Z-Index Stacking"
        Z1["grid-container (z-index: 1)"]
        Z2["tile-container (z-index: 2)"]
    end
```

Grid cells are 106.25px squares with rounded corners and a semi-transparent background, providing a visual placeholder for the tiles.

Sources: [style/main.scss:252-284](), [style/main.css:204-225]()

## Tile Styling

Tiles are the core visual elements of the game, and their styling incorporates several key aspects:

1. **Positional classes**: Each tile has a class like `tile-position-X-Y` that controls its position on the grid
2. **Value classes**: Each tile has a class like `tile-2`, `tile-4`, etc. that controls its color
3. **State classes**: Tiles can have classes like `tile-new` or `tile-merged` that trigger animations

```mermaid
classDiagram
    class Tile {
        position: absolute
        width: 107px
        height: 107px
        transition: 100ms ease-in-out
    }
    
    class TileInner {
        border-radius: 3px
        background-color: varies
        text-align: center
        font-weight: bold
        font-size: 55px/45px/35px
    }
    
    class TilePosition {
        transform: translate(x, y)
    }
    
    class TileValue {
        background-color: varies
        color: varies
        box-shadow: varies
    }
    
    class TileState {
        animation: appear/pop
    }
    
    Tile --> TileInner
    Tile --> TilePosition
    Tile --> TileValue
    Tile --> TileState
```

The tile colors are generated programmatically in SCSS using a mix function that blends the base color with the goal color at different percentages based on the tile value.

Sources: [style/main.scss:314-415](), [style/main.css:231-395]()

### Tile Positioning

Tiles are positioned using CSS transforms, which provides better performance than changing the `top`/`left` properties. Each tile position is precisely calculated:

```
Tile Position Formula:
X position = ($tile-size + $grid-spacing) * (column - 1)
Y position = ($tile-size + $grid-spacing) * (row - 1)
```

This creates a total of 16 positional classes (4×4 grid) that control where each tile appears.

Sources: [style/main.scss:299-307](), [style/main.css:235-314]()

## Animations and Transitions

The game employs several animations to provide visual feedback to the player:

### Tile Movement Transitions

Tile movements use CSS transitions with a duration of 100ms, affecting only the transform property. This creates smooth animations when tiles move between grid positions.

Sources: [style/main.scss:317-332](), [style/main.css:316-323]()

### Key Animations

The game uses four main animations defined with `@keyframes`:

1. **appear**: Scales tiles from 0 to 1 with fade-in (for new tiles)
2. **pop**: Scales tiles from 0 to 1.2 and then back to 1 (for merged tiles)
3. **move-up**: Moves score additions upward and fades them out
4. **fade-in**: Simple fade-in animation (for game messages)

```mermaid
sequenceDiagram
    participant New as "New Tile"
    participant Merged as "Merged Tile"
    participant Score as "Score Addition"
    participant Message as "Game Message"
    
    Note over New: Appears with "appear" animation
    rect rgb(240, 240, 240)
        New->>New: Opacity: 0 → 1
        New->>New: Scale: 0 → 1
    end
    
    Note over Merged: Shows "pop" animation when tiles merge
    rect rgb(240, 240, 240)
        Merged->>Merged: Scale: 0 → 1.2 → 1
    end
    
    Note over Score: Shows "move-up" animation when score increases  
    rect rgb(240, 240, 240)
        Score->>Score: Position: +25px → -50px
        Score->>Score: Opacity: 1 → 0
    end
    
    Note over Message: Shows "fade-in" animation for win/lose message
    rect rgb(240, 240, 240)
        Message->>Message: Opacity: 0 → 1
    end
```

Each animation has vendor prefixes (-webkit, -moz) to ensure cross-browser compatibility.

Sources: [style/main.scss:25-60](), [style/main.scss:122-156](), [style/main.scss:417-446](), [style/main.css:25-48](), [style/main.css:122-139](), [style/main.css:397-500]()

## Responsive Design

The game adapts to different screen sizes using a mobile-first approach with media queries. A key breakpoint at 520px triggers the mobile layout.

```mermaid
graph TD
    A["Desktop View (>520px)"] --> C["Game Board: 500px × 500px"]
    A --> E["Tile Size: ~107px"]
    A --> G["Font Size: 18px/55px"]
    
    B["Mobile View (≤520px)"] --> D["Game Board: 280px × 280px"]
    B --> F["Tile Size: ~58px"]
    B --> H["Font Size: 15px/35px"]
    
    I["Responsive Adjustments"] --> J["Title Size: 80px → 27px"]
    I --> K["Container Width: 500px → 280px"]
    I --> L["Game Container Margin: 40px → 17px"]
    I --> M["Grid Spacing: 15px → 10px"]
```

For mobile devices, key adjustments include:
- Reduced dimensions for the game board and tiles
- Smaller font sizes
- Adjusted margins and padding
- Repositioned UI elements
- Special font size handling for large numbers (128+ tiles)

The responsive design implementation uses the `smaller` mixin from `helpers.scss` to encapsulate media queries.

Sources: [style/main.scss:475-548](), [style/main.css:536-758](), [style/helpers.scss:69-73]()

## SCSS Organization and Utilities

The styling system leverages SCSS features to create maintainable and efficient code:

### Mixins and Functions

The `helpers.scss` file contains utility mixins and functions:

| Helper | Type | Purpose |
|--------|------|---------|
| `exponent`/`pow` | Function | Calculates powers for tile values |
| `transition` | Mixin | Cross-browser transition properties |
| `animation` | Mixin | Cross-browser animation properties |
| `transform` | Mixin | Cross-browser transform properties |
| `keyframes` | Mixin | Generates vendor-prefixed keyframes |
| `smaller` | Mixin | Media query for smaller screens |
| `clearfix` | Mixin | Standard clearfix for floating elements |
| `button` | Mixin | Consistent button styling |
| `game-field` | Mixin | Encapsulates game field styling for reuse |

The modular approach allows for code reuse and consistent styling across the application.

Sources: [style/helpers.scss:1-82](), [style/main.scss:159-309]()

### Tile Color Generation

The SCSS uses a sophisticated algorithm to generate the tile colors programmatically:

1. Base colors are defined for key tiles (2, 4, 8, etc.)
2. The `mix` function blends colors based on the tile value
3. Higher-value tiles get increasing amounts of the gold color
4. Box shadows with increasing opacity create a "glow" effect for higher-value tiles
5. Font sizes are reduced for tiles with 3+ digits

This approach creates a coherent progression of colors that visually represents the exponential growth of tile values.

Sources: [style/main.scss:334-402]()

## Browser Compatibility

The styling system includes several features to ensure cross-browser compatibility:

1. Vendor prefixes (-webkit, -moz, -ms) for transitions, animations, and transforms
2. CSS property fallbacks where needed
3. Box-sizing declarations to ensure consistent layout calculations
4. Touch action properties for mobile devices
5. User-select properties to prevent text selection

For more detailed information about browser compatibility considerations, see [Browser Compatibility](#5.2).

Sources: [style/main.css:145-151](), [style/helpers.scss:24-66]()

---

# Page: Responsive Design

# Responsive Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- style/main.css
- style/main.scss

</details>



## Purpose

This document details how the 2048 game adapts to different screen sizes and devices through responsive design techniques. It covers the layout adjustments, media queries, and size calculations that ensure optimal gameplay experience across desktop and mobile devices. For information about general CSS styling principles, see [CSS Styling](#2.2).

## Overview

The 2048 game implements a two-tier responsive design approach with different layouts for desktop and mobile screens. Rather than using a fluid responsive design that gradually scales with viewport width, the game switches between two distinct layouts based on a specific breakpoint.

```mermaid
flowchart TD
    subgraph "Responsive Strategy"
        A["Screen Size Detection"]
        B["Layout Selection"]
        C["Component Adaptation"]
        
        A --> |"Width > 520px"| D["Desktop Layout"]
        A --> |"Width ≤ 520px"| E["Mobile Layout"]
        
        D --> F["500px Game Grid"]
        E --> G["280px Game Grid"]
        
        B --> C
    end
```

Sources: [style/main.scss:10-10](), [style/main.scss:476-476]()

## Breakpoint and Variables

The responsive design pivots around a key breakpoint of 520px, which is calculated based on the default game field width plus a small margin.

```mermaid
graph LR
    subgraph "SCSS Variables"
        A["$field-width: 500px"]
        B["$mobile-threshold: $field-width + 20px"]
        C["$grid-spacing: 15px"]
        D["$tile-size: calculated"]
        
        A --> B
        A --> D
        C --> D
    end
    
    subgraph "Mobile Redefinitions"
        E["$field-width: 280px"]
        F["$grid-spacing: 10px"]
        G["$tile-size: recalculated"]
        
        E --> G
        F --> G
    end
```

Sources: [style/main.scss:4-10](), [style/main.scss:477-482]()

The game uses several key SCSS variables to define its layout:

| Variable | Desktop Value | Mobile Value | Purpose |
|----------|---------------|--------------|---------|
| `$field-width` | 500px | 280px | Main game container width |
| `$grid-spacing` | 15px | 10px | Space between grid cells |
| `$tile-size` | ~106.25px | ~57.5px | Calculated size of each tile |
| `$game-container-margin-top` | 40px | 17px | Top margin for game container |

Sources: [style/main.scss:4-8](), [style/main.scss:477-482]()

## Desktop vs Mobile Layout

The game implements two distinct layouts that are applied based on the screen width. The desktop layout is the default, while mobile adaptations are applied when the screen width is below the mobile threshold.

### Desktop Layout (>520px)

- Container width: 500px
- Game grid: 500px × 500px
- Grid spacing: 15px
- Tile size: ~106.25px
- Font size: 18px base, 55px for tiles
- Top margin: 80px

### Mobile Layout (≤520px)

- Container width: 280px
- Game grid: 280px × 280px
- Grid spacing: 10px
- Tile size: ~57.5px
- Font size: 15px base, 35px for tiles
- Top margin: 20px

Sources: [style/main.scss:118-120](), [style/main.scss:140-158](), [style/main.scss:498-500](), [style/main.scss:573-591]()

## Implementation Technique

The 2048 game uses a mixin-based approach to avoid code duplication while maintaining two separate layouts.

```mermaid
flowchart TD
    subgraph "SCSS Structure"
        A["@mixin game-field"]
        B["Default Styling"]
        C["Mobile Media Query"]
        D["@include game-field"]
        
        A --> B
        A --> C
        B --> |"Applied by default"| D
        C --> |"Reapplies mixin with\nnew variable values"| D
    end
```

Sources: [style/main.scss:171-309](), [style/main.scss:312-312](), [style/main.scss:530-530]()

The `game-field` mixin encapsulates all the styles related to the game grid, tiles, and their positioning. This mixin is included twice:

1. First for the default desktop layout
2. Again within the mobile media query with redefined variables

This approach allows reusing complex grid calculations and positioning logic while changing only the base dimensions.

## Layout Adaptations

### Container and Header

When switching to mobile view, several key layout changes occur:

- The game title font size reduces from 80px to 27px
- Overall body margins decrease from 80px to 20px
- The heading components (title and score containers) are repositioned
- The game introduction text and restart button change from side-by-side to stacked layout

Sources: [style/main.scss:42-47](), [style/main.scss:493-496](), [style/main.scss:509-527]()

### Game Grid Scaling

The game grid scales proportionally, maintaining the 4×4 grid structure while reducing all dimensions:

```mermaid
graph TB
    subgraph "Desktop Layout"
        A1["Container (500px)"] --> B1["Game Container (500px)"]
        B1 --> C1["Grid Cells (106.25px)"]
        B1 --> D1["Grid Spacing (15px)"]
    end
    
    subgraph "Mobile Layout"
        A2["Container (280px)"] --> B2["Game Container (280px)"]
        B2 --> C2["Grid Cells (57.5px)"]
        B2 --> D2["Grid Spacing (10px)"]
    end
```

Sources: [style/main.scss:140-158](), [style/main.scss:204-224](), [style/main.scss:573-591](), [style/main.scss:637-658]()

## Tile Positioning System

The game uses a transform-based positioning system for tiles that must be recalculated for the mobile layout.

### Desktop Tile Positions

For desktop, each tile position is calculated using:
- Position 1-1: translate(0px, 0px)
- Position 2-1: translate(121px, 0px)
- Position 3-1: translate(242px, 0px)
- Position 4-1: translate(363px, 0px)

### Mobile Tile Positions

For mobile, the positions are recalculated:
- Position 1-1: translate(0px, 0px)
- Position 2-1: translate(67px, 0px)
- Position 3-1: translate(135px, 0px)
- Position 4-1: translate(202px, 0px)

These translations are dynamically generated using the SCSS loop and calculations:

```mermaid
flowchart LR
    subgraph "Tile Position Calculation"
        A["@for $x from 1 through 4"]
        B["@for $y from 1 through 4"]
        C["Calculate $xPos and $yPos"]
        D["Generate .tile-position-#{$x}-#{$y} class"]
        
        A --> B
        B --> C
        C --> D
    end
```

Sources: [style/main.scss:299-307](), [style/main.scss:235-314](), [style/main.scss:668-747]()

## Font Size Adaptations

Font sizes are adjusted for different tile values to accommodate larger numbers within the tile dimensions:

| Tile Value | Desktop Font Size | Mobile Font Size |
|------------|-------------------|------------------|
| 2-64       | 55px              | 35px             |
| 128-512    | 45px              | 25px             |
| 1024-2048  | 35px              | 15px             |
| Super (>2048) | 30px           | 10px             |

This ensures that numbers like "2048" fit properly within the smaller tile dimensions on mobile devices.

Sources: [style/main.scss:325-414](), [style/main.scss:354-357](), [style/main.scss:362-398](), [style/main.scss:409-413](), [style/main.scss:749-750]()

## Media Query Implementation

The responsive design is implemented through a media query that targets screens below the mobile threshold (520px). This is defined using the SCSS `smaller` mixin:

```scss
@include smaller($mobile-threshold) {
  // Mobile-specific styles
}
```

Inside this media query, the game:
1. Redefines the core layout variables
2. Applies the modified styles for container, headings, and game components
3. Re-includes the `game-field` mixin with updated dimensions
4. Adjusts font sizes and spacing

Sources: [style/main.scss:475-549]()

## Game Message Adaptations

The game message overlay (displayed on win/lose conditions) is also adapted for mobile screens:

- Font size reduced from 60px to 30px
- Vertical positioning adjusted (margin-top: 222px → 90px)
- The lower section spacing reduced (margin-top: 59px → 30px)

Sources: [style/main.scss:175-200](), [style/main.scss:537-547]()

## Technical Implementation Details

### Responsive Design Code Organization

```mermaid
flowchart TD
    subgraph "main.scss"
        A["Variables Definition"]
        B["Desktop Layout"]
        C["Game-field Mixin Definition"]
        D["Default Game-field Inclusion"]
        E["Tile Styling"]
        F["Mobile Media Query"]
        
        A --> B
        A --> C
        C --> D
        D --> E
        A --> F
        F --> |"Variable Redefinition"| G["Mobile Layout"]
        G --> |"Re-include game-field"| H["Mobile Game-field"]
    end
```

Sources: [style/main.scss:1-549]()

### SCSS Calculation Methods

The tile size is calculated based on the grid dimensions and spacing:

```scss
$tile-size: ($field-width - $grid-spacing * ($grid-row-cells + 1)) / $grid-row-cells;
```

This calculation ensures that tiles and spacing fit perfectly within the game container regardless of the screen size.

For tile positioning, the game uses a nested loop to generate position classes:

```scss
@for $x from 1 through $grid-row-cells {
  @for $y from 1 through $grid-row-cells {
    &.tile-position-#{$x}-#{$y} {
      $xPos: floor(($tile-size + $grid-spacing) * ($x - 1));
      $yPos: floor(($tile-size + $grid-spacing) * ($y - 1));
      @include transform(translate($xPos, $yPos));
    }
  }
}
```

Sources: [style/main.scss:7-7](), [style/main.scss:299-307](), [style/main.scss:480-480]()

## Testing Considerations

While not explicitly documented in the code, responsive design implementation should be tested on:

1. Various device widths (especially around the 520px breakpoint)
2. Both portrait and landscape orientations on mobile devices
3. Different browsers to ensure consistent rendering of transformations and animations
4. Touch interaction on mobile vs. keyboard controls on desktop

## Summary

The 2048 game implements responsive design through a straightforward two-layout approach that provides an optimal experience on both desktop and mobile devices. Rather than using a complex fluid responsive system, it efficiently switches between two carefully designed layouts based on screen width. This approach simplifies the codebase while ensuring the game remains playable and visually appealing across devices.

---

# Page: Game Logic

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

# Page: Game Manager

# Game Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/game_manager.js

</details>



The Game Manager is the central orchestration component of the 2048 game. It coordinates the game state, handles game logic, processes player moves, and interfaces with other core components to create a cohesive gameplay experience.

For information about the Grid and Tile components that the Game Manager manipulates, see [Grid and Tiles](#3.2). For details on input handling, see [Input Handling](#3.3).

## Purpose and Responsibilities

The Game Manager is responsible for:

1. Initializing and maintaining the game state
2. Processing player moves
3. Managing the game grid and tiles
4. Tracking score and win/lose conditions
5. Coordinating with other system components
6. Handling game persistence (save/load)

Sources: [js/game_manager.js:1-14]()

## Class Structure and Dependencies

```mermaid
classDiagram
    class GameManager {
        +size: Number
        +inputManager: InputManager
        +storageManager: StorageManager
        +actuator: Actuator
        +grid: Grid
        +score: Number
        +over: Boolean
        +won: Boolean
        +keepPlaying: Boolean
        +startTiles: Number
        +setup()
        +restart()
        +keepPlaying()
        +isGameTerminated()
        +move(direction)
        +addRandomTile()
        +actuate()
        +prepareTiles()
        +moveTile(tile, cell)
        +serialize()
    }
    
    GameManager --> InputManager : uses
    GameManager --> StorageManager : uses
    GameManager --> Actuator : uses
    GameManager --> Grid : manages
    GameManager --> Tile : creates and manipulates
```

The Game Manager depends on four main components:

1. **InputManager**: Handles keyboard and touch inputs
2. **StorageManager**: Manages game state persistence
3. **Actuator**: Updates the UI to reflect game state
4. **Grid**: Represents the game board and contains Tiles

Sources: [js/game_manager.js:1-14]()

## Component Interactions

```mermaid
sequenceDiagram
    participant Player
    participant "InputManager" as IM
    participant "GameManager" as GM
    participant "Grid" as G
    participant "Tile" as T
    participant "Actuator" as A
    participant "StorageManager" as SM
    
    Player->>IM: Press key/touch
    IM->>GM: move event
    GM->>GM: prepareTiles()
    GM->>GM: getVector()
    GM->>GM: buildTraversals()
    
    loop For each cell in traversal order
        GM->>G: cellContent(cell)
        G-->>GM: tile
        alt if tile exists
            GM->>GM: findFarthestPosition()
            GM->>G: cellContent(next position)
            G-->>GM: nextTile
            
            alt if can merge
                GM->>T: create merged tile
                GM->>G: insertTile(merged)
                GM->>G: removeTile(tile)
                GM->>GM: update score
                GM->>GM: check win condition
            else cannot merge
                GM->>GM: moveTile(tile, farthest)
            end
        end
    end
    
    alt if tiles moved
        GM->>GM: addRandomTile()
        GM->>GM: check for available moves
        GM->>A: actuate(grid, metadata)
        GM->>SM: setGameState(serialized)
    end
```

This diagram illustrates the sequence of actions when a player makes a move, showing how the Game Manager coordinates between different components.

Sources: [js/game_manager.js:129-191](), [js/game_manager.js:78-99]()

## Initialization and Game Setup

The Game Manager initializes the game either with a fresh state or by restoring a previous state from storage:

```mermaid
flowchart TD
    A["GameManager Constructor"] --> B["Register event listeners"]
    B --> C["Call setup()"]
    C --> D{"Previous state exists?"}
    D -->|"Yes"| E["Restore grid, score, and game state"]
    D -->|"No"| F["Create new grid"]
    F --> G["Set initial score and state flags"]
    F --> H["Add starting tiles"]
    E --> I["Call actuate()"]
    G --> I
    H --> I
```

Key initialization steps:
1. Create instances of InputManager, StorageManager, and Actuator
2. Set up event listeners for player input
3. Initialize or restore the game state
4. Add starting tiles for new games
5. Update the UI via Actuator

Sources: [js/game_manager.js:1-14](), [js/game_manager.js:34-59]()

## Core Game Properties

The GameManager maintains several important state properties:

| Property | Type | Description |
|----------|------|-------------|
| `grid` | Grid | The game board containing all tiles |
| `score` | Number | Current game score |
| `over` | Boolean | Indicates if the game is over (loss) |
| `won` | Boolean | Indicates if the player has won |
| `keepPlaying` | Boolean | Indicates if player continues after winning |
| `size` | Number | Size of the grid (typically 4x4) |
| `startTiles` | Number | Number of tiles to start with (typically 2) |

Sources: [js/game_manager.js:1-14](), [js/game_manager.js:34-59]()

## Game Move Processing

The move operation is the most complex function in the Game Manager, handling the core gameplay mechanics:

```mermaid
flowchart TD
    A["move(direction)"] --> B{"Is game terminated?"}
    B -->|"Yes"| C["Return (do nothing)"]
    B -->|"No"| D["Get vector for direction"]
    D --> E["Build traversals based on vector"]
    E --> F["Prepare tiles (save positions, clear merges)"]
    F --> G["Iterate through cells in traversal order"]
    G --> H{"Tile exists in cell?"}
    H -->|"No"| I["Continue to next cell"]
    H -->|"Yes"| J["Find farthest position"]
    J --> K{"Can merge with next tile?"}
    K -->|"Yes"| L["Create merged tile"]
    L --> M["Update score"]
    M --> N{"Value = 2048?"}
    N -->|"Yes"| O["Set won = true"]
    N -->|"No"| P["Continue"]
    K -->|"No"| Q["Move tile to farthest position"]
    O --> R["Check if position changed"]
    P --> R
    Q --> R
    R --> S["Continue iteration"]
    S --> T{"Any tiles moved?"}
    T -->|"Yes"| U["Add random tile"]
    U --> V["Check if moves available"]
    V --> W{"Moves available?"}
    W -->|"No"| X["Set over = true"]
    W -->|"Yes"| Y["Continue"]
    X --> Z["Actuate (update UI)"]
    Y --> Z
    T -->|"No"| AA["Do nothing (invalid move)"]
```

The move algorithm:
1. Determines movement direction vector
2. Creates traversal order to process tiles correctly
3. For each cell with a tile:
   - Finds the farthest position the tile can move
   - Checks if it can merge with another tile
   - Performs merging or movement
4. If any tiles moved, adds a new random tile
5. Checks if the game is over
6. Updates the UI

Sources: [js/game_manager.js:129-191](), [js/game_manager.js:192-236]()

## Helper Methods

The Game Manager includes several helper methods for game mechanics:

### Vector and Traversal Methods

- `getVector(direction)`: Converts a direction (0-3) to a movement vector
- `buildTraversals(vector)`: Creates ordered traversal arrays for processing tiles
- `findFarthestPosition(cell, vector)`: Finds the farthest cell a tile can move to

Sources: [js/game_manager.js:192-236]()

### Game State Methods

- `isGameTerminated()`: Checks if the game is over or won without continue
- `movesAvailable()`: Checks if any moves remain
- `tileMatchesAvailable()`: Checks if any tiles can be merged
- `positionsEqual(first, second)`: Compares two positions

Sources: [js/game_manager.js:29-32](), [js/game_manager.js:237-272]()

### State Management Methods

- `serialize()`: Converts game state to storable object
- `actuate()`: Updates UI and handles state storage
- `prepareTiles()`: Prepares tiles for movement
- `moveTile(tile, cell)`: Updates tile position in grid

Sources: [js/game_manager.js:78-127]()

## Tile Management

The Game Manager handles tile creation and placement:

- `addStartTiles()`: Adds initial tiles at game start
- `addRandomTile()`: Adds a new tile (2 or 4) at a random empty position
- A new tile has a 90% chance of being a 2 and a 10% chance of being a 4

Sources: [js/game_manager.js:61-76]()

## Win and Loss Conditions

- **Win Condition**: A tile with value 2048 is created (player can choose to continue)
- **Loss Condition**: No empty cells remain AND no tiles can be merged

The game checks for these conditions after each move and updates the game state accordingly.

Sources: [js/game_manager.js:129-191](), [js/game_manager.js:237-272]()

## Integration with User Actions

The Game Manager processes three main user actions:

1. **Move**: When player inputs a direction, processes the move
2. **Restart**: Clears game state and sets up a new game
3. **Keep Playing**: Allows continuing after reaching 2048

Sources: [js/game_manager.js:9-11](), [js/game_manager.js:16-27]()

## Summary

The Game Manager is the orchestrating component that ties together all aspects of the 2048 game. It manages the game state, processes moves, handles the game logic, and coordinates with the UI and storage systems to create a complete game experience.

---

# Page: Grid and Tiles

# Grid and Tiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/grid.js
- js/tile.js

</details>



This document describes the Grid and Tile classes which form the core data model of the 2048 game. These classes represent the game board and the numbered tiles that players slide and merge. For information about how these components are managed during gameplay, see [Game Manager](#3.1).

## Purpose and Responsibilities

The Grid and Tile system has the following responsibilities:
- Maintain the state of the 4×4 game board
- Track the position and value of each numbered tile
- Provide methods for tile insertion, removal, and querying
- Support serialization for game state persistence
- Track tile movements and merges for animation purposes

Sources: [js/grid.js:1-117](), [js/tile.js:1-27]()

## Class Structure

```mermaid
classDiagram
    direction LR
    
    class Grid {
        +size: Number
        +cells: Array[][]
        +empty()
        +fromState(state)
        +randomAvailableCell()
        +availableCells()
        +cellsAvailable()
        +insertTile(tile)
        +removeTile(tile)
        +serialize()
    }
    
    class Tile {
        +x: Number
        +y: Number
        +value: Number
        +previousPosition: Object
        +mergedFrom: Array
        +savePosition()
        +updatePosition(position)
        +serialize()
    }
    
    Grid "1" o-- "*" Tile : contains
```

Sources: [js/grid.js:1-4](), [js/tile.js:1-8]()

## Grid Class

The Grid class represents the game board as a 2D array of cells, where each cell is either empty (null) or contains a Tile object.

### Initialization

The Grid is initialized with a size parameter (typically 4 for the standard 2048 game) and an optional previous state:

```mermaid
flowchart TD
    A["Grid Constructor"] --> B{"previousState exists?"}
    B -->|"Yes"| C["fromState(previousState)"]
    B -->|"No"| D["empty()"]
    C --> E["Populated cells[][]"]
    D --> E
```

Sources: [js/grid.js:1-4](), [js/grid.js:7-19](), [js/grid.js:21-34]()

### Creating an Empty Grid

The `empty()` method creates a 2D array of size × size filled with null values:

```javascript
// Example of cells after empty() for a 4×4 grid
cells = [
  [null, null, null, null],
  [null, null, null, null],
  [null, null, null, null],
  [null, null, null, null]
];
```

Sources: [js/grid.js:7-19]()

### Key Methods

The Grid class provides several methods for managing the game state:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `eachCell(callback)` | Iterate through all cells, executing the callback for each | [js/grid.js:58-64]() |
| `availableCells()` | Return array of empty cell positions | [js/grid.js:45-55]() |
| `randomAvailableCell()` | Select a random empty cell (for spawning new tiles) | [js/grid.js:37-43]() |
| `cellsAvailable()` | Check if any empty cells exist | [js/grid.js:67-69]() |
| `cellAvailable(cell)` | Check if a specific cell is empty | [js/grid.js:72-74]() |
| `cellOccupied(cell)` | Check if a specific cell contains a tile | [js/grid.js:76-78]() |
| `cellContent(cell)` | Get the content (Tile or null) at a position | [js/grid.js:80-86]() |
| `insertTile(tile)` | Add a tile to the grid at its position | [js/grid.js:89-91]() |
| `removeTile(tile)` | Remove a tile from the grid | [js/grid.js:93-95]() |
| `withinBounds(position)` | Check if a position is within grid boundaries | [js/grid.js:97-100]() |

Sources: [js/grid.js:37-100]()

### Serialization

The Grid can be serialized to save its state for game persistence:

```mermaid
flowchart TD
    A["serialize()"] --> B["Create empty cellState array"]
    B --> C["For each cell in grid"]
    C --> D{"Is cell occupied?"}
    D -->|"Yes"| E["Store tile.serialize()"]
    D -->|"No"| F["Store null"]
    E --> G["Return {size, cells}"]
    F --> G
```

Sources: [js/grid.js:102-117]()

## Tile Class

The Tile class represents a numbered tile with a position and value.

### Properties

Each Tile object has the following properties:

| Property | Type | Purpose |
|----------|------|---------|
| `x`, `y` | Number | Current position on the grid |
| `value` | Number | Numerical value (2, 4, 8, 16, etc.) |
| `previousPosition` | Object | Last position (for animation) |
| `mergedFrom` | Array | Tiles that merged to form this tile |

Sources: [js/tile.js:1-8]()

### Position Management

Tiles keep track of their current and previous positions to support animations:

```mermaid
sequenceDiagram
    participant T as Tile
    
    Note over T: Before movement
    T->>T: savePosition()
    Note over T: previousPosition = {x: this.x, y: this.y}
    
    Note over T: During movement
    T->>T: updatePosition(newPosition)
    Note over T: this.x = newPosition.x
    Note over T: this.y = newPosition.y
```

Sources: [js/tile.js:10-17]()

### Serialization

The `serialize()` method creates a compact representation of the Tile:

```javascript
// Example serialized tile
{
  position: {
    x: 2,
    y: 3
  },
  value: 4
}
```

Sources: [js/tile.js:19-27]()

## Grid Representation and Coordinates

The grid uses a coordinate system where the origin (0,0) is at the top-left corner:

```mermaid
flowchart TD
    subgraph "Grid Coordinate System"
        direction TB
        A["(0,0)"] --- B["(0,1)"] --- C["(0,2)"] --- D["(0,3)"]
        E["(1,0)"] --- F["(1,1)"] --- G["(1,2)"] --- H["(1,3)"]
        I["(2,0)"] --- J["(2,1)"] --- K["(2,2)"] --- L["(2,3)"]
        M["(3,0)"] --- N["(3,1)"] --- O["(3,2)"] --- P["(3,3)"]
    end
```

Sources: [js/grid.js:10-16]()

## Tile Lifecycle

Tiles go through several states during the game:

1. **Creation**: A new tile is created with a value (usually 2 or 4) at a random empty position
2. **Movement**: When the player makes a move, tiles slide until they hit an obstacle
3. **Merging**: When two tiles with the same value collide, they merge into a single tile with double the value
4. **Removal**: Original tiles are removed after merging

```mermaid
stateDiagram-v2
    [*] --> Created: new Tile(position, value)
    Created --> Moving: savePosition()
    Moving --> Merged: mergedFrom set
    Moving --> Stationary: updatePosition()
    Merged --> [*]: removeTile()
    Stationary --> Moving: Next player move
```

Sources: [js/tile.js:1-27](), [js/grid.js:89-95]()

## Integration with Game Logic

The Grid and Tile classes form the data model layer of the game. The GameManager ([Game Manager](#3.1)) uses these classes to:

1. Initialize the game board
2. Process player moves
3. Handle tile movements and merges
4. Check for win/lose conditions
5. Persist the game state

When a player makes a move, the GameManager traverses the grid in the appropriate direction, moving tiles and performing merges. After each move, it adds a new tile to a random empty cell.

Sources: [js/grid.js:37-43](), [js/grid.js:89-91]()

## Key Implementation Details

### Grid Size

The Grid is designed to be flexible in size, though the standard 2048 game uses a 4×4 grid:

```javascript
// Standard grid initialization
var grid = new Grid(4);
```

Sources: [js/grid.js:1-4]()

### Tile Value Initialization

New tiles are initialized with a value of 2 (default) or a specified value:

```javascript
// Create a tile at position {x: 2, y: 3} with value 2
var tile = new Tile({x: 2, y: 3});

// Create a tile at position {x: 1, y: 2} with value 4
var tile = new Tile({x: 1, y: 2}, 4);
```

Sources: [js/tile.js:1-4]()

## Summary

The Grid and Tile classes provide a simple but effective model for the 2048 game. The Grid maintains the game board state, while Tiles represent the numbered elements that players interact with. Together, they form the foundation upon which the game's logic and visual representation are built.

---

# Page: Input Handling

# Input Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/game_manager.js
- js/keyboard_input_manager.js

</details>



This document describes the input handling system of the 2048 game, which captures and processes user interactions from keyboard, touch devices, and button clicks. The input system translates these user actions into game operations such as moving tiles, restarting the game, or continuing play after winning.

## Overview

The 2048 game supports multiple input methods to accommodate various devices and user preferences. All input handling is centralized in the `KeyboardInputManager` class, which captures raw input events and translates them into game-specific actions through an event system.

```mermaid
graph TD
    subgraph "User Input Sources"
        A["Keyboard Inputs"] 
        B["Touch/Swipe Gestures"]
        C["Button Clicks"]
    end
    
    subgraph "Input Processing"
        D["KeyboardInputManager"]
    end
    
    subgraph "Game Logic"
        E["GameManager"]
    end
    
    A --> D
    B --> D
    C --> D
    
    D -->|"emit('move', direction)"| E
    D -->|"emit('restart')"| E
    D -->|"emit('keepPlaying')"| E

    classDef default stroke:#333,stroke-width:1px;
```

Sources: [js/keyboard_input_manager.js:1-145](), [js/game_manager.js:1-14]()

## Input Manager Architecture

The `KeyboardInputManager` class serves as the central component for all input handling. It implements a simple publisher-subscriber pattern to communicate with other game components without tight coupling.

```mermaid
classDiagram
    class KeyboardInputManager {
        -events : Object
        -eventTouchstart : String
        -eventTouchmove : String
        -eventTouchend : String
        +constructor()
        +on(event, callback)
        +emit(event, data)
        +listen()
        +restart(event)
        +keepPlaying(event)
        +bindButtonPress(selector, fn)
    }
    
    class GameManager {
        -inputManager : KeyboardInputManager
        +move(direction)
        +restart()
        +keepPlaying()
    }
    
    KeyboardInputManager "1" --o "1" GameManager : emits events to
```

Sources: [js/keyboard_input_manager.js:1-16](), [js/keyboard_input_manager.js:18-32](), [js/game_manager.js:1-14]()

### Event System

The `KeyboardInputManager` implements a simple event system to decouple input detection from game logic:

- **Event Registration**: The `on()` method registers callbacks for specific events
- **Event Triggering**: The `emit()` method triggers all callbacks registered for a given event

```
Events emitted by KeyboardInputManager:
```

| Event | Data | Description |
|-------|------|-------------|
| `move` | Direction (0-3) | Emitted when a directional input is detected (0=Up, 1=Right, 2=Down, 3=Left) |
| `restart` | None | Emitted when restart action is triggered |
| `keepPlaying` | None | Emitted when user chooses to continue after winning |

Sources: [js/keyboard_input_manager.js:18-32](), [js/game_manager.js:9-11]()

## Keyboard Input Handling

The system captures keyboard events and maps various keys to game directions:

```mermaid
flowchart LR
    A["keydown Event"] --> B["Check Modifiers"]
    B --> C{"Modifier Keys?"}
    C -->|"Yes"| D["Ignore Input"]
    C -->|"No"| E{"Is Direction Key?"}
    E -->|"Yes"| F["Map to Direction (0-3)"]
    F --> G["Emit 'move' Event"]
    E -->|"No"| H{"Is 'R' Key?"}
    H -->|"Yes"| I["Emit 'restart' Event"]
    H -->|"No"| J["Ignore Input"]
```

Sources: [js/keyboard_input_manager.js:37-69]()

The keyboard mapping supports multiple key sets for movement:

| Direction | Arrow Keys | Vim Keys | WASD Keys |
|-----------|------------|----------|-----------|
| Up (0) | ↑ (38) | K (75) | W (87) |
| Right (1) | → (39) | L (76) | D (68) |
| Down (2) | ↓ (40) | J (74) | S (83) |
| Left (3) | ← (37) | H (72) | A (65) |

Additionally, the 'R' key (keyCode 82) is mapped to restart the game.

Sources: [js/keyboard_input_manager.js:37-50](), [js/keyboard_input_manager.js:65-68]()

## Touch Input Handling

For touch-enabled devices, the system detects swipe gestures and converts them to directional movements:

```mermaid
sequenceDiagram
    participant User
    participant GameContainer as "game-container"
    participant KIM as "KeyboardInputManager"
    participant GM as "GameManager"
    
    User->>GameContainer: touchstart
    GameContainer->>KIM: Process touchstart
    KIM->>KIM: Record start coordinates
    User->>GameContainer: touchend
    GameContainer->>KIM: Process touchend
    KIM->>KIM: Calculate swipe direction
    Note over KIM: Compare dx and dy to determine direction
    KIM->>GM: emit("move", direction)
```

The touch input system works as follows:

1. Captures touch start coordinates when user touches the screen
2. Captures touch end coordinates when user lifts their finger
3. Calculates the horizontal (dx) and vertical (dy) distance
4. Determines the direction based on which axis has the larger movement
5. Only registers the swipe if the movement exceeds a threshold (10 pixels)

The system also handles Microsoft Pointer Events for Internet Explorer compatibility.

Sources: [js/keyboard_input_manager.js:76-127]()

## Button Input Handling

The system binds event handlers to game control buttons:

- **Restart Button**: Resets the game to initial state
- **Retry Button**: Starts a new game after game over
- **Keep Playing Button**: Continues the game after reaching 2048

Each button responds to both click and touch events through the `bindButtonPress` method.

Sources: [js/keyboard_input_manager.js:72-74](), [js/keyboard_input_manager.js:130-144]()

## Integration with Game Logic

The `GameManager` constructor receives the `InputManager` and registers callbacks for the events it emits:

```javascript
this.inputManager.on("move", this.move.bind(this));
this.inputManager.on("restart", this.restart.bind(this));
this.inputManager.on("keepPlaying", this.keepPlaying.bind(this));
```

When these events are triggered by user input:

1. **move**: The `GameManager.move()` method is called with the direction (0-3)
2. **restart**: The `GameManager.restart()` method is called to reset the game
3. **keepPlaying**: The `GameManager.keepPlaying()` method is called to continue after winning

Sources: [js/game_manager.js:9-11](), [js/game_manager.js:17-27](), [js/game_manager.js:129-191]()

## Cross-Browser Compatibility

The input system detects browser capabilities and adjusts event handling accordingly:

```mermaid
flowchart TD
    A{"MS Pointer Enabled?"} -->|"Yes"| B["Use MS Pointer Events"]
    A -->|"No"| C["Use Standard Touch Events"]
    
    B --> D["MSPointerDown\nMSPointerMove\nMSPointerUp"]
    C --> E["touchstart\ntouchmove\ntouchend"]
    
    D --> F["Event Handlers"]
    E --> F
```

This ensures compatibility across different browsers and platforms:

- Modern browsers: Uses standard touch events
- Internet Explorer 10+: Uses Microsoft Pointer events
- All browsers: Standard keyboard and mouse events

The system also handles multi-touch scenarios by ignoring gestures with more than one touch point.

Sources: [js/keyboard_input_manager.js:4-13](), [js/keyboard_input_manager.js:80-95](), [js/keyboard_input_manager.js:102-116]()

## Complete Input Flow

The complete flow of input processing, from user action to game state change:

```mermaid
flowchart LR
    subgraph "User Input"
        A1["Key Press"]
        A2["Touch Gesture"]
        A3["Button Click"]
    end
    
    subgraph "KeyboardInputManager"
        B1["Event Capture"]
        B2["Input Mapping"]
        B3["Event Emission"]
    end
    
    subgraph "GameManager"
        C1["Event Handling"]
        C2["Game State Update"]
        C3["Grid Manipulation"]
        C4["UI Update"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B1
    B1 --> B2
    B2 --> B3
    B3 --> C1
    C1 --> C2
    C2 --> C3
    C3 --> C4
```

Sources: [js/keyboard_input_manager.js:1-145](), [js/game_manager.js:1-14](), [js/game_manager.js:129-191]()

## Summary

The input handling system in 2048 provides:

1. **Multiple Input Methods**: Keyboard, touch, and button inputs
2. **Cross-Browser Compatibility**: Support for different browsers and devices
3. **Decoupled Architecture**: Event-based communication between input and game logic
4. **Flexible Control Scheme**: Multiple key sets for directional control

This design allows the game to be played on various devices and accommodates different user preferences while maintaining a clean separation of concerns in the codebase.

---

# Page: State Management and Persistence

# State Management and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/application.js
- js/game_manager.js
- js/local_storage_manager.js

</details>



This document describes how the 2048 game manages, saves, and loads game state across browser sessions. It focuses on the persistence mechanisms used to maintain game progress and high scores even when the browser is closed and reopened.

For information about core game logic and the Grid implementation, see [Game Manager](#3.1) and [Grid and Tiles](#3.2).

## Overview

The 2048 game implements state persistence using the browser's localStorage API, with a fallback mechanism for browsers that don't support it. This system allows players to:

1. Continue games in progress after closing the browser
2. Maintain their best score across sessions
3. Reset the game state when needed

The state management system consists of two main components:
- **LocalStorageManager**: Handles the actual storage and retrieval operations
- **GameManager**: Uses the storage manager to save and load game states

```mermaid
graph TD
    A["GameManager"] --"Uses"--> B["LocalStorageManager"]
    B --"Uses when supported"--> C["window.localStorage API"]
    B --"Uses as fallback"--> D["fakeStorage"]
    
    A --"save state"--> E["serialize()"]
    A --"load state"--> F["setup()"]
    
    E --> G["JSON State"]
    G --> B
    B --> F
```

Sources: [js/game_manager.js:1-14](). [js/local_storage_manager.js:21-27]().

## LocalStorageManager Component

The `LocalStorageManager` provides a consistent interface for saving and loading game state, abstracting away the underlying storage mechanism. It detects whether the browser supports localStorage and uses a suitable implementation.

### Key Implementation Details

- Maintains two storage keys:
  - `bestScore`: Stores the highest score achieved
  - `gameState`: Stores the serialized game state

- Provides methods for:
  - Getting/setting the best score
  - Getting/setting the game state
  - Clearing the game state

- Features localStorage detection with graceful fallback

```mermaid
classDiagram
    class LocalStorageManager {
        +bestScoreKey: String
        +gameStateKey: String
        +storage: Object
        +localStorageSupported()
        +getBestScore()
        +setBestScore(score)
        +getGameState()
        +setGameState(gameState)
        +clearGameState()
    }
    
    class fakeStorage {
        +_data: Object
        +setItem(id, val)
        +getItem(id)
        +removeItem(id)
        +clear()
    }
    
    LocalStorageManager --> fakeStorage : uses when localStorage unavailable
```

Sources: [js/local_storage_manager.js:21-63]().

### Storage Detection

The `LocalStorageManager` performs feature detection to determine if localStorage is available by attempting to use it:

```javascript
LocalStorageManager.prototype.localStorageSupported = function () {
  var testKey = "test";
  try {
    var storage = window.localStorage;
    storage.setItem(testKey, "1");
    storage.removeItem(testKey);
    return true;
  } catch (error) {
    return false;
  }
};
```

If localStorage is not supported (due to browser restrictions, private browsing mode, etc.), it falls back to `fakeStorage`, an in-memory implementation that provides the same interface but only persists data for the current session.

Sources: [js/local_storage_manager.js:29-40]().

### Fallback Storage Implementation

The `fakeStorage` object mimics the localStorage API but stores data in a JavaScript object, making it a suitable in-memory fallback:

```javascript
window.fakeStorage = {
  _data: {},
  setItem: function (id, val) { /* ... */ },
  getItem: function (id) { /* ... */ },
  removeItem: function (id) { /* ... */ },
  clear: function () { /* ... */ }
};
```

This ensures that even without localStorage support, the game can still function properly within a single session.

Sources: [js/local_storage_manager.js:1-19]().

## Game State Management

The `GameManager` handles the lifecycle of the game state, including:
- Loading previous state on startup
- Saving state after each move
- Clearing state when appropriate

### State Initialization

When a new game starts, the `GameManager` attempts to load any existing state:

```mermaid
flowchart TD
    A["Game Start"] --> B["setup()"]
    B --> C{"Previous state exists?"}
    C -->|"Yes"| D["Load previous state\n- Grid\n- Score\n- Game status"]
    C -->|"No"| E["Initialize new game\n- Empty grid\n- Zero score\n- Add initial tiles"]
    D --> F["Update UI via actuator"]
    E --> F
```

Sources: [js/game_manager.js:34-59]().

### State Components

The complete game state includes:

| Component | Description | Source |
|-----------|-------------|--------|
| `grid` | The current grid with all tiles | [js/game_manager.js:104]() |
| `score` | Current score | [js/game_manager.js:105]() |
| `over` | Whether the game is over | [js/game_manager.js:106]() |
| `won` | Whether the player has won | [js/game_manager.js:107]() |
| `keepPlaying` | Whether player continued after winning | [js/game_manager.js:108]() |

Sources: [js/game_manager.js:102-110]().

### State Persistence Triggers

The game state is saved at specific points during gameplay:

1. **After each valid move**:
   ```javascript
   if (moved) {
     this.addRandomTile();
     if (!this.movesAvailable()) {
       this.over = true;
     }
     this.actuate(); // This triggers state saving
   }
   ```

2. **During actuate() method**:
   ```javascript
   GameManager.prototype.actuate = function () {
     if (this.storageManager.getBestScore() < this.score) {
       this.storageManager.setBestScore(this.score);
     }
     if (this.over) {
       this.storageManager.clearGameState();
     } else {
       this.storageManager.setGameState(this.serialize());
     }
     // ...
   };
   ```

3. **When restarting the game**:
   ```javascript
   GameManager.prototype.restart = function () {
     this.storageManager.clearGameState();
     this.actuator.continueGame();
     this.setup();
   };
   ```

Sources: [js/game_manager.js:79-99](), [js/game_manager.js:182-190](), [js/game_manager.js:17-21]().

## State Serialization Process

### Serializing Game State

The `GameManager.serialize()` method converts the game state into a JSON-compatible object:

```javascript
GameManager.prototype.serialize = function () {
  return {
    grid: this.grid.serialize(),
    score: this.score,
    over: this.over,
    won: this.won,
    keepPlaying: this.keepPlaying
  };
};
```

Note that the grid is also serialized using its own serialization method, creating a nested structure.

Sources: [js/game_manager.js:102-110]().

### Saving and Loading Process

```mermaid
sequenceDiagram
    participant GM as "GameManager"
    participant LSM as "LocalStorageManager"
    participant LS as "localStorage/fakeStorage"
    
    GM->>GM: serialize()
    GM->>LSM: setGameState(serializedState)
    LSM->>LSM: JSON.stringify(gameState)
    LSM->>LS: setItem(gameStateKey, jsonString)
    
    Note over GM,LS: Later, when loading...
    
    GM->>LSM: getGameState()
    LSM->>LS: getItem(gameStateKey)
    LS-->>LSM: jsonString
    LSM->>LSM: JSON.parse(jsonString)
    LSM-->>GM: parsedState
    GM->>GM: Reconstruct game from state
```

Sources: [js/local_storage_manager.js:52-59](), [js/game_manager.js:36-45]().

## State Lifecycle Management

### Best Score Tracking

The best score is tracked independently from the game state:

1. After each move, the current score is compared with the best score
2. If the current score is higher, it becomes the new best score
3. The best score persists even when clearing the game state

```javascript
// In GameManager.prototype.actuate
if (this.storageManager.getBestScore() < this.score) {
  this.storageManager.setBestScore(this.score);
}
```

Sources: [js/game_manager.js:80-82](), [js/local_storage_manager.js:43-49]().

### State Clearing

The game state is cleared in two scenarios:

1. **When the game is over**:
   ```javascript
   if (this.over) {
     this.storageManager.clearGameState();
   }
   ```

2. **When manually restarting the game**:
   ```javascript
   GameManager.prototype.restart = function () {
     this.storageManager.clearGameState();
     // ...
   };
   ```

This ensures that a new game starts fresh when appropriate, but the best score is preserved.

Sources: [js/game_manager.js:85-87](), [js/game_manager.js:17-21]().

## State Management Flow

The complete flow of state management in the 2048 game can be visualized as follows:

```mermaid
stateDiagram-v2
    [*] --> Initialize
    Initialize --> LoadPrevious: Previous state exists
    Initialize --> NewGame: No previous state
    
    LoadPrevious --> GameInProgress
    NewGame --> GameInProgress
    
    GameInProgress --> SaveState: After each move
    SaveState --> GameInProgress: Continue playing
    
    GameInProgress --> UpdateBestScore: If score > best
    UpdateBestScore --> GameInProgress
    
    GameInProgress --> GameOver: No moves available
    GameInProgress --> GameWon: Reached 2048
    
    GameWon --> KeepPlaying: User chooses to continue
    KeepPlaying --> GameInProgress
    
    GameOver --> ClearState
    
    GameInProgress --> UserRestart: User clicks restart
    UserRestart --> ClearState
    
    ClearState --> NewGame
    
    GameOver --> [*]
```

Sources: [js/game_manager.js:34-59](), [js/game_manager.js:79-99](), [js/game_manager.js:17-21](), [js/game_manager.js:129-191]().

## System Integration

The state management components are initialized when the application starts:

```javascript
window.requestAnimationFrame(function () {
  new GameManager(4, KeyboardInputManager, HTMLActuator, LocalStorageManager);
});
```

This creates a new `GameManager` instance that receives a `LocalStorageManager` constructor which it instantiates internally:

```javascript
function GameManager(size, InputManager, Actuator, StorageManager) {
  // ...
  this.storageManager = new StorageManager;
  // ...
}
```

Sources: [js/application.js:1-4](), [js/game_manager.js:1-14]().

## Summary

The state management and persistence system in the 2048 game provides:

1. **Session Persistence**: Players can close the browser and continue their game later
2. **Best Score Tracking**: High scores are maintained across sessions
3. **Graceful Degradation**: A fallback storage mechanism ensures functionality even without localStorage
4. **Clean State Management**: Game state is automatically cleared when appropriate

This implementation balances user experience with technical constraints to create a seamless gameplay experience that respects user progress.

---

# Page: Visual Components

# Visual Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/html_actuator.js
- style/main.css

</details>



## Purpose and Scope

This document provides an overview of the visual rendering system and animations in the 2048 game. It covers how the game state is visually represented in the DOM, the rendering process, tile animations, and styling elements that create the game's distinctive look and feel.

For information about the HTML structure, see [HTML Structure](#2.1). For details about CSS styling approach, see [CSS Styling](#2.2).

## Rendering System Overview

The visual components in 2048 are managed through a combination of JavaScript DOM manipulation and CSS styling. The core visual rendering is handled by the `HTMLActuator` class, which transforms the logical game state into visual elements on the screen.

```mermaid
flowchart TD
    A["GameManager"] --> B["HTMLActuator"]
    B -->|"Updates"| C["DOM Elements"]
    C -->|"Styled by"| D["CSS"]
    
    B --> E["tileContainer"]
    B --> F["scoreContainer"]
    B --> G["bestContainer"]
    B --> H["messageContainer"]
    
    E --> I["Tile Elements"]
    F --> J["Score Display"]
    G --> K["Best Score Display"]
    H --> L["Game Messages"]
    
    I -->|"Animations"| M["appear/pop/move"]
```

Sources: [js/html_actuator.js:1-9](), [js/html_actuator.js:10-36]()

## HTMLActuator Class

The `HTMLActuator` class serves as the bridge between the game logic and visual presentation. It is responsible for:

1. Creating and positioning tile elements
2. Updating score displays
3. Showing game messages (win/lose)
4. Managing animations

### Key Properties and Methods

| Property/Method | Purpose |
|-----------------|---------|
| `tileContainer` | DOM element that holds all tile elements |
| `scoreContainer` | DOM element for displaying current score |
| `bestContainer` | DOM element for displaying best score |
| `messageContainer` | DOM element for game-over/win messages |
| `actuate()` | Main method that updates the visual display based on game state |
| `addTile()` | Creates and positions a single tile element |
| `updateScore()` | Updates the score display and shows score additions |
| `message()` | Displays game-over or win message |

Sources: [js/html_actuator.js:1-9](), [js/html_actuator.js:10-36](), [js/html_actuator.js:38-139]()

## Rendering Process

```mermaid
sequenceDiagram
    participant GM as "GameManager"
    participant HA as "HTMLActuator"
    participant DOM as "DOM Elements"
    
    GM->>HA: "actuate(grid, metadata)"
    Note over HA: Use requestAnimationFrame for smooth rendering
    HA->>HA: "clearContainer(tileContainer)"
    loop for each cell in grid
        HA->>HA: "addTile(cell)" if cell exists
    end
    HA->>DOM: "Update DOM with new tiles"
    HA->>HA: "updateScore(metadata.score)"
    HA->>HA: "updateBestScore(metadata.bestScore)"
    
    alt if game terminated
        alt if metadata.over
            HA->>DOM: "Display 'Game over!' message"
        else if metadata.won
            HA->>DOM: "Display 'You win!' message"
        end
    end
```

The rendering process begins when `GameManager` calls the `actuate()` method of `HTMLActuator` with the current grid state and metadata. The actuator then:

1. Uses `requestAnimationFrame` to schedule UI updates efficiently
2. Clears any existing tiles from the container
3. Adds new tile elements based on the grid state
4. Updates the score displays
5. Shows game messages if the game has been won or lost

Sources: [js/html_actuator.js:10-36]()

## Tile Rendering

Tiles are the central visual elements of the game. Each tile has:

1. A position on the grid
2. A value (2, 4, 8, etc.)
3. Visual state (new, merged)

### Tile Creation Process

```mermaid
flowchart TD
    A["addTile(tile)"] --> B["Create wrapper & inner elements"]
    B --> C["Determine position class"]
    C --> D["Add appropriate CSS classes"]
    
    D --> E{{"Has previousPosition?"}}
    E -->|"Yes"| F["Render at previousPosition first"]
    F --> G["Schedule update to new position"]
    
    E -->|"No"| H{{"Was merged?"}}
    H -->|"Yes"| I["Add 'tile-merged' class"]
    I --> J["Render merged source tiles"]
    
    H -->|"No"| K["Add 'tile-new' class"]
    
    G --> L["Append to tileContainer"]
    J --> L
    K --> L
```

When adding a tile, the `addTile()` method:

1. Creates DOM elements for the tile
2. Determines the correct position class
3. Adds special classes based on the tile's state:
   - `tile-new` for newly created tiles
   - `tile-merged` for tiles that resulted from a merge
   - Position classes (e.g., `tile-position-2-3`)
4. Handles animations for tile movements and merges

Sources: [js/html_actuator.js:49-91](), [js/html_actuator.js:93-104]()

## Animation System

The game uses CSS animations and transitions to create smooth visual effects:

### Key Animations

| Animation | Purpose | Implementation |
|-----------|---------|----------------|
| `appear` | Shows new tiles appearing on the board | CSS animation with scale from 0 to 1 |
| `pop` | Shows tiles merging | CSS animation with scale from 0 to 1.2 to 1 |
| `move-up` | Shows score additions | CSS animation moving text upward and fading out |

### Tile Animations Implementation

```mermaid
flowchart LR
    A["Tile State"] --> B["CSS Class"]
    B --> C["CSS Animation"]
    
    A1["New Tile"] --> B1["tile-new"]
    B1 --> C1["appear animation"]
    
    A2["Merged Tile"] --> B2["tile-merged"]
    B2 --> C2["pop animation"]
    
    A3["Moving Tile"] --> B3["position class change"]
    B3 --> C3["transition animation"]
    
    A4["Score Addition"] --> B4["score-addition"]
    B4 --> C4["move-up animation"]
```

The animation system relies on CSS classes being added to elements at the right time:

1. For new tiles, the `tile-new` class triggers the `appear` animation
2. For merged tiles, the `tile-merged` class triggers the `pop` animation
3. For score additions, the `score-addition` class triggers the `move-up` animation
4. For moving tiles, changing the position class triggers CSS transitions

Sources: [style/main.css:25-48](), [style/main.css:397-500](), [style/main.css:76-90]()

## Tile Styling System

Tiles have different colors and text sizes based on their values:

```mermaid
flowchart TD
    A["Tile Element"] --> B["Base Tile Style"]
    A --> C["Value-specific Style"]
    A --> D["Position Class"]
    A --> E["State Class"]
    
    C --> C1["tile-2"]
    C --> C2["tile-4"]
    C --> C3["tile-8"]
    C --> C4["tile-16...2048"]
    C --> C5["tile-super"]
    
    D --> D1["tile-position-x-y"]
    
    E --> E1["tile-new"]
    E --> E2["tile-merged"]
```

### Tile Value Styling

| Tile Value | Text Color | Background Color | Special Effects |
|------------|------------|------------------|-----------------|
| 2, 4 | Dark (#776e65) | Light (#eee4da, #ede0c8) | None |
| 8, 16, 32, 64 | Light (#f9f6f2) | Orange shades | None |
| 128, 256, 512 | Light (#f9f6f2) | Yellow shades | Box shadow |
| 1024, 2048 | Light (#f9f6f2) | Yellow/gold | Box shadow, smaller font |
| >2048 | Light (#f9f6f2) | Dark (#3c3a32) | Smallest font |

Sources: [style/main.css:231-395](), [js/html_actuator.js:56-60]()

## Game Message Rendering

The game displays messages for game over and winning conditions:

```mermaid
flowchart LR
    A["Game State"] --> B["HTMLActuator.message()"]
    B -->|"won=true"| C["game-won class"]
    B -->|"won=false"| D["game-over class"]
    
    C --> E["'You win!' text"]
    D --> F["'Game over!' text"]
    
    C --> G["Keep Playing button"]
    C --> H["Retry button"]
    D --> H
```

The message display:
1. Is triggered by the `message()` method with a boolean parameter
2. Adds the appropriate class to the message container
3. Updates the message text
4. Shows or hides the "Keep Playing" button based on the game state

Sources: [js/html_actuator.js:127-139](), [style/main.css:159-202]()

## Score Display System

The score display has two key components:

1. Current score with animated score additions
2. Best score (high score)

```mermaid
flowchart TD
    A["updateScore()"] --> B["Update score text"]
    A --> C{{"Score increased?"}}
    C -->|"Yes"| D["Create score-addition element"]
    D --> E["Set +N text"]
    E --> F["Append to scoreContainer"]
    F --> G["move-up animation"]
    
    H["updateBestScore()"] --> I["Update bestContainer text"]
```

When the score changes:
1. The scoreContainer text is updated
2. If the score increased, a floating "+N" element is added
3. The floating element animates upward and fades out

Sources: [js/html_actuator.js:106-125](), [style/main.css:76-90]()

## Responsive Design

The game's visual components adapt to different screen sizes:

```mermaid
flowchart TD
    A["Screen Size"] --> B{"< 520px wide?"}
    B -->|"Yes"| C["Mobile Layout"]
    B -->|"No"| D["Desktop Layout"]
    
    C --> E["Smaller container (280px)"]
    C --> F["Smaller grid cells (57.5px)"]
    C --> G["Smaller fonts"]
    C --> H["Adjusted positioning"]
    
    D --> I["Standard container (500px)"]
    D --> J["Standard grid cells (106.25px)"]
    D --> K["Standard fonts"]
```

For smaller screens:
1. Game container shrinks from 500px to 280px
2. Grid cells and tiles reduce in size
3. Font sizes decrease
4. Position calculations adjust for the smaller grid

Sources: [style/main.css:536-758]()

The visual components system effectively bridges the gap between the game's logical state and its visual representation, creating an engaging user experience through smooth animations and clear visual feedback.

---

# Page: Rendering System

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- index.html
- js/html_actuator.js

</details>



## Purpose and Scope

The Rendering System in the 2048 game is responsible for translating the logical game state into visual DOM elements that the player sees in the browser. This system handles the creation and updating of tile elements, score displays, and game status messages.

This document covers the HTML Actuator component, which serves as the bridge between the game logic and the DOM. For information about animations and transitions, see [Animations and Transitions](#4.2).

Sources: [js/html_actuator.js:1-139](), [index.html:92-92]()

## Overview

The rendering system receives game state updates from the Game Manager and manipulates the DOM to reflect these changes. Its primary responsibilities include:

1. Rendering tiles in the grid with appropriate positions and values
2. Updating score displays
3. Showing game status messages (win/loss)
4. Managing visual transitions and animations

```mermaid
graph TD
    A["GameManager"] -->|"Sends grid state\nand metadata"| B["HTMLActuator"]
    B -->|"Updates"| C["DOM Elements"]
    
    subgraph "DOM Elements"
        C1["tileContainer"]
        C2["scoreContainer"]
        C3["bestContainer"]
        C4["messageContainer"]
    end
    
    B --> C1
    B --> C2
    B --> C3
    B --> C4
    
    style A fill:#f5f5f5
    style B fill:#f5f5f5
    style C fill:#f5f5f5
    style C1 fill:#f5f5f5
    style C2 fill:#f5f5f5
    style C3 fill:#f5f5f5
    style C4 fill:#f5f5f5
```

Sources: [js/html_actuator.js:1-8](), [js/html_actuator.js:10-36]()

## HTMLActuator Class

The `HTMLActuator` class is the core of the rendering system. It maintains references to DOM elements and provides methods to update these elements based on the game state.

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `tileContainer` | DOM Element | Container for all tile elements |
| `scoreContainer` | DOM Element | Shows the current score |
| `bestContainer` | DOM Element | Shows the best score |
| `messageContainer` | DOM Element | Displays game-over or win messages |
| `score` | Number | Tracks the current score |

Sources: [js/html_actuator.js:1-8]()

### Key Methods

```mermaid
classDiagram
    class HTMLActuator {
        +tileContainer
        +scoreContainer
        +bestContainer
        +messageContainer
        +score
        +actuate(grid, metadata)
        +clearContainer(container)
        +addTile(tile)
        +applyClasses(element, classes)
        +normalizePosition(position)
        +positionClass(position)
        +updateScore(score)
        +updateBestScore(bestScore)
        +message(won)
        +clearMessage()
        +continueGame()
    }
```

Sources: [js/html_actuator.js:1-139]()

## Rendering Process

The rendering process is triggered by the `actuate` method, which is called by the Game Manager whenever the game state changes.

```mermaid
sequenceDiagram
    participant GM as "GameManager"
    participant HA as "HTMLActuator"
    participant DOM as "DOM Elements"
    
    GM->>HA: actuate(grid, metadata)
    activate HA
    HA->>DOM: requestAnimationFrame
    activate DOM
    HA->>DOM: clearContainer(tileContainer)
    
    loop For each cell in grid
        alt Cell contains tile
            HA->>DOM: addTile(cell)
        end
    end
    
    HA->>DOM: updateScore(metadata.score)
    HA->>DOM: updateBestScore(metadata.bestScore)
    
    alt metadata.terminated
        alt metadata.over
            HA->>DOM: message(false) // Game over
        else metadata.won
            HA->>DOM: message(true) // Win
        end
    end
    
    deactivate DOM
    deactivate HA
```

The `actuate` method performs the following steps:

1. Schedules a DOM update using `requestAnimationFrame` for optimal performance
2. Clears the tile container to remove old tile elements
3. Iterates through the grid cells, creating a visual tile for each occupied cell
4. Updates the score and best score displays
5. Shows game-over or win messages if the game is terminated

Sources: [js/html_actuator.js:10-36]()

## Tile Rendering

Tiles are the core visual elements of the game. The `addTile` method handles the creation and positioning of tile elements based on the logical tile objects.

### Tile Creation Process

1. Create a wrapper div element for the tile
2. Create an inner div element to display the tile value
3. Determine the tile's position and appearance classes
4. Apply special classes for new tiles, merged tiles, or super tiles (>2048)
5. Handle animations for tile movement and merging
6. Append the tile to the container

```mermaid
graph TD
    A["addTile(tile)"] --> B["Create wrapper element"]
    B --> C["Create inner element"]
    C --> D["Determine position class"]
    D --> E["Apply CSS classes"]
    
    E --> F{"Is it a moved tile?"}
    F -->|"Yes"| G["Schedule position update"]
    F -->|"No"| H{"Is it a merged tile?"}
    
    H -->|"Yes"| I["Add 'tile-merged' class\nRender merged tiles"]
    H -->|"No"| J["Add 'tile-new' class"]
    
    G --> K["Append to tileContainer"]
    I --> K
    J --> K
    
    style A fill:#f5f5f5
    style B fill:#f5f5f5
    style C fill:#f5f5f5
    style D fill:#f5f5f5
    style E fill:#f5f5f5
    style F fill:#f5f5f5
    style G fill:#f5f5f5
    style H fill:#f5f5f5
    style I fill:#f5f5f5
    style J fill:#f5f5f5
    style K fill:#f5f5f5
```

Sources: [js/html_actuator.js:49-91]()

### Tile Positioning

Tiles are positioned using CSS classes based on their coordinates in the grid. The `positionClass` method generates these classes:

1. Normalize the position (convert 0-indexed to 1-indexed)
2. Generate a class name in the format `tile-position-X-Y`

These position classes are used by CSS to place tiles in the correct grid cell using transforms.

Sources: [js/html_actuator.js:97-104]()

## Score and Message Rendering

The rendering system is also responsible for updating score displays and showing game status messages.

### Score Updates

The `updateScore` method:
1. Clears the score container
2. Updates the displayed score
3. Shows a floating "+X" animation when the score increases

The `updateBestScore` method simply updates the text content of the best score container.

Sources: [js/html_actuator.js:106-125]()

### Game Messages

The `message` method displays either a "You win!" or "Game over!" message depending on the game state. The message is shown by adding appropriate CSS classes to the message container.

The `clearMessage` method removes these classes to hide the message, which is called by `continueGame` when the player chooses to continue playing or restart.

```mermaid
graph TD
    A["message(won)"] --> B{"won?"}
    B -->|"Yes"| C["Add 'game-won' class\nSet message to 'You win!'"]
    B -->|"No"| D["Add 'game-over' class\nSet message to 'Game over!'"]
    
    E["clearMessage()"] --> F["Remove 'game-won' class\nRemove 'game-over' class"]
    
    G["continueGame()"] --> E
    
    style A fill:#f5f5f5
    style B fill:#f5f5f5
    style C fill:#f5f5f5
    style D fill:#f5f5f5
    style E fill:#f5f5f5
    style F fill:#f5f5f5
    style G fill:#f5f5f5
```

Sources: [js/html_actuator.js:127-139](), [js/html_actuator.js:39-41]()

## DOM Structure and Integration

The HTMLActuator integrates with specific elements in the DOM structure defined in `index.html`:

```mermaid
graph TD
    A["container (div)"] --> B["game-container (div)"]
    B --> C["tile-container (div)"]
    B --> D["grid-container (div)"]
    B --> E["game-message (div)"]
    A --> F["heading (div)"]
    F --> G["score-container (div)"]
    F --> H["best-container (div)"]
    
    I["HTMLActuator"] -.->|"References"| C
    I -.->|"References"| G
    I -.->|"References"| H
    I -.->|"References"| E
    
    style A fill:#f5f5f5
    style B fill:#f5f5f5
    style C fill:#f5f5f5
    style D fill:#f5f5f5
    style E fill:#f5f5f5
    style F fill:#f5f5f5
    style G fill:#f5f5f5
    style H fill:#f5f5f5
    style I fill:#f5f5f5
```

Sources: [index.html:20-86](), [js/html_actuator.js:1-8]()

## Performance Considerations

The rendering system employs several techniques to ensure smooth performance:

1. **RequestAnimationFrame**: Used to schedule DOM updates at the optimal time for rendering performance
2. **Batched Updates**: All DOM operations are batched together in a single animation frame
3. **Minimal DOM Manipulation**: Elements are cleared and recreated only when necessary
4. **CSS Transitions**: Visual animations are primarily handled via CSS rather than JavaScript

Sources: [js/html_actuator.js:13-13](), [js/html_actuator.js:43-47]()

## Browser Compatibility

The HTMLActuator includes several considerations for browser compatibility:

1. When updating CSS classes, it uses `setAttribute` instead of `classList` to avoid glitches in some browsers
2. When clearing messages, it removes each class individually for IE compatibility

For more information on browser compatibility features, see [Browser Compatibility](#5.2).

Sources: [js/html_actuator.js:57-58](), [js/html_actuator.js:93-95](), [js/html_actuator.js:136-138]()

---

# Page: Animations and Transitions

# Animations and Transitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/html_actuator.js
- style/main.css
- style/main.scss

</details>



This document details the animation and transition system in the 2048 game, covering tile movements, merges, appearances, score updates, and game messages. These visual elements enhance the user experience and provide feedback about game state changes. For information about the rendering system that manages DOM updates, see [Rendering System](#4.1).

## Overview

The 2048 game employs CSS3 animations and transitions to create a smooth, responsive interface. Animations occur during several key moments:

1. When tiles move across the grid
2. When new tiles appear
3. When tiles merge together
4. When the score updates
5. When game-ending messages appear

The animation system is primarily implemented through CSS with JavaScript triggers via the HTMLActuator class.

```mermaid
flowchart TD
    A["Game Event"] --> B["GameManager"]
    B --> C["HTMLActuator"]
    C --> D["DOM Updates"]
    D --> E["CSS Transitions/Animations"]
    
    A --> |"Tile Movement"| F["Tile Position Change"]
    A --> |"Tile Merging"| G["Tile Value Change"]
    A --> |"New Tile"| H["Tile Creation"]
    A --> |"Score Change"| I["Score Update"]
    
    F --> J["transition: transform"]
    G --> K["animation: pop"]
    H --> L["animation: appear"]
    I --> M["animation: move-up"]
```

Sources: [js/html_actuator.js:1-139](), [style/main.css:25-48](), [style/main.css:122-139](), [style/main.css:397-445](), [style/main.css:447-500]()

## Tile Movement Transitions

Tile movements use CSS transitions to smoothly animate position changes. When a tile moves, its position class is updated which triggers a CSS transform transition.

### Implementation

1. Each tile has a position class (`tile-position-X-Y`) that determines its placement on the grid
2. When a move occurs, the HTMLActuator updates this class
3. CSS transitions handle the smooth movement animation

```mermaid
sequenceDiagram
    participant GameManager
    participant HTMLActuator as "HTMLActuator.addTile()"
    participant CSS as "CSS Transition"
    
    GameManager->>HTMLActuator: Update tile position
    Note over HTMLActuator: Stores previous position
    HTMLActuator->>HTMLActuator: First render at previous position
    HTMLActuator->>CSS: Update position class in next frame
    CSS->>CSS: Transition transform property (100ms)
```

The key aspects of the transition implementation:

| Property | Value | Purpose |
|----------|-------|---------|
| Transition Duration | 100ms | Controls animation speed |
| Transition Timing | ease-in-out | Creates natural movement |
| Transition Property | transform | Only animates position changes |

Sources: [style/main.scss:309-332](), [style/main.css:316-323](), [js/html_actuator.js:49-91](), [js/html_actuator.js:97-104]()

## Tile Appearance and Merging Animations

### New Tile Animation

When a new tile appears on the board, it scales from 0 to its full size with a fade-in effect.

### Merged Tile Animation

When tiles merge, they play a "pop" animation that slightly expands and then contracts the tile, creating a satisfying visual feedback.

```mermaid
flowchart LR
    A["Tile Creation/Merging"] --> B["HTMLActuator.addTile()"]
    B --> C{"New or Merged?"}
    C -->|"New"| D["Add 'tile-new' class"]
    C -->|"Merged"| E["Add 'tile-merged' class"]
    D --> F["appear animation"]
    E --> G["pop animation"]
    
    subgraph "appear animation"
        H["opacity: 0, scale: 0"] --> I["opacity: 1, scale: 1"]
    end
    
    subgraph "pop animation"
        J["scale: 0"] --> K["scale: 1.2"] --> L["scale: 1"]
    end
```

### Animation Keyframes

The game defines several keyframe animations:

| Animation | Duration | Timing | Purpose |
|-----------|----------|--------|---------|
| appear | 200ms | ease | Scales new tiles from 0 to full size |
| pop | 200ms | ease | Expands then contracts merged tiles |

Sources: [style/main.scss:417-452](), [style/main.css:397-500](), [js/html_actuator.js:73-84]()

## Score Animation

When the player's score increases, a floating score addition element briefly appears and animates upward before fading out.

```mermaid
sequenceDiagram
    participant GM as "GameManager"
    participant HA as "HTMLActuator"
    participant DOM as "Score Container"
    participant CSS as "CSS Animation"
    
    GM->>HA: updateScore(newScore)
    HA->>HA: Calculate difference
    alt difference > 0
        HA->>DOM: Create score addition element
        HA->>DOM: Add to score container
        DOM->>CSS: Apply move-up animation
        CSS->>CSS: Animate up and fade out
    end
```

The score animation keyframes:

| Keyframe | Properties | 
|----------|------------|
| 0% | top: 25px, opacity: 1 |
| 100% | top: -50px, opacity: 0 |

Sources: [style/main.scss:50-60](), [style/main.css:25-48](), [style/main.css:76-90](), [js/html_actuator.js:106-121]()

## Game Message Animations

When the game ends (either win or lose), a message appears with a fade-in animation.

```mermaid
flowchart TD
    A["Game Over/Win"] --> B["HTMLActuator.message()"]
    B --> C["Add game-won/game-over class"]
    C --> D["CSS fade-in animation"]
    
    E["Continue Game"] --> F["HTMLActuator.clearMessage()"]
    F --> G["Remove message classes"]
```

The fade-in animation is delayed by 1200ms to allow the final move to complete before showing the game result message.

Sources: [style/main.scss:148-156](), [style/main.css:122-139](), [style/main.css:159-202](), [js/html_actuator.js:127-139]()

## Animation Implementation Details

### CSS Classes and Their Animation Effects

The animation system relies on specific CSS classes to trigger the appropriate animations:

| CSS Class | Applied To | Animation Effect | Implementation Location |
|-----------|------------|------------------|-------------------------|
| tile-new | New tiles | appear animation | [style/main.css:439-445]() |
| tile-merged | Merged tiles | pop animation | [style/main.css:501-508]() |
| score-addition | Score difference | move-up animation | [style/main.css:76-90]() |
| game-message | Game over/win overlay | fade-in animation | [style/main.css:159-174]() |

### Browser Compatibility

The animation system uses vendor prefixes to ensure compatibility across different browsers:

```mermaid
flowchart TD
    A["CSS Animation/Transition"] --> B["Standard Property"]
    A --> C["-webkit- Prefix"]
    A --> D["-moz- Prefix"]
    A --> E["-ms- Prefix (where needed)"]
    
    subgraph "Animation Properties"
        F["animation"]
        G["transform"]
        H["transition"]
        I["animation-fill-mode"]
    end
```

Each animation and transition property includes vendor-prefixed versions for maximum compatibility.

Sources: [style/main.css:235-314](), [style/main.css:316-323](), [style/main.css:440-445](), [style/main.css:502-508]()

## Tile Rendering and Animation Process

The `HTMLActuator.addTile()` method is central to the animation system, as it determines which animations to apply based on the tile's state:

```mermaid
flowchart TD
    A["HTMLActuator.addTile()"] --> B{"Has previousPosition?"}
    B -->|"Yes"| C["Render at previous position"]
    C --> D["requestAnimationFrame"]
    D --> E["Update to new position"]
    E --> F["CSS transition animates movement"]
    
    B -->|"No"| G{"Has mergedFrom?"}
    G -->|"Yes"| H["Add tile-merged class"]
    H --> I["Render merged tiles recursively"]
    I --> J["pop animation plays"]
    
    G -->|"No"| K["Add tile-new class"]
    K --> L["appear animation plays"]
```

This process ensures that:
1. Moving tiles animate smoothly from their previous position
2. Merged tiles show a satisfying pop animation
3. New tiles fade in with a scale effect

Sources: [js/html_actuator.js:49-91](), [js/html_actuator.js:93-95]()

## Responsive Animations

The animation system adapts to different screen sizes. On smaller screens:

1. Tile sizes are reduced
2. Animation principles remain the same
3. Font sizes adjust to fit within smaller tiles

This ensures consistent animation behavior across devices while maintaining readability and usability.

Sources: [style/main.scss:475-549](), [style/main.css:536-758]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/game_manager.js
- style/helpers.scss
- style/main.scss

</details>



## Purpose and Scope

This documentation provides technical guidance for developers who want to understand, modify, or extend the 2048 game codebase. It covers the styling architecture, development workflow, browser compatibility features, and code extension points.

For information about the general architecture and component relationships, see [Architecture](#1.1). For details about game mechanics implementation, see [Game Logic](#3).

## Development Environment Setup

The 2048 game is a client-side web application with a straightforward development setup:

1. Clone the repository
2. Serve the files locally using any static web server
3. Access the game through a web browser

### SCSS Compilation

The project uses SCSS for styling, which requires compilation to CSS before changes take effect:

```
sass --watch style/main.scss:style/main.css
```

Sources: [style/main.scss:1-550](), [style/helpers.scss:1-82]()

## Styling Architecture

### SCSS Structure Overview

The styling system uses SCSS to provide a modular, maintainable approach with variables, mixins, and functions.

```mermaid
graph TD
    A["main.scss"] --> B["Compiled CSS"]
    C["helpers.scss"] --> A
    D["fonts/clear-sans.css"] --> A
    
    A --> E["Core Variables"]
    A --> F["Game Layout"]
    A --> G["Tile Styles"]
    A --> H["Animations"]
    A --> I["Responsive Design"]
    
    C --> J["Mixins"]
    C --> K["Functions"]
    
    J --> J1["transition()"]
    J --> J2["transform()"]
    J --> J3["keyframes()"]
    J --> J4["smaller()"]
    J --> J5["clearfix()"]
    
    K --> K1["exponent()/pow()"]
    
    E --> E1["$field-width"]
    E --> E2["$grid-spacing"]
    E --> E3["$text-color"]
    E --> E4["$transition-speed"]
```

Sources: [style/main.scss:1-23](), [style/helpers.scss:1-82]()

### Key Style Variables

The styling system is controlled by a set of variables that can be modified to customize the game's appearance:

| Variable | Default Value | Purpose |
|----------|---------------|---------|
| `$field-width` | 500px | Width of the game board |
| `$grid-spacing` | 15px | Spacing between tiles |
| `$grid-row-cells` | 4 | Number of cells per row/column |
| `$mobile-threshold` | 520px | Breakpoint for mobile design |
| `$text-color` | #776E65 | Primary text color |
| `$bright-text-color` | #f9f6f2 | Light text color (for dark backgrounds) |
| `$tile-color` | #eee4da | Base tile color |
| `$tile-gold-color` | #edc22e | Color for higher-value tiles |
| `$game-container-background` | #bbada0 | Game board background |
| `$transition-speed` | 100ms | Speed of animations |

Sources: [style/main.scss:4-22]()

### Tile Styling System

Tile appearances are dynamically generated using a loop and calculated color values:

```mermaid
flowchart TD
    A["Tile Value"] --> B["SCSS Loop"]
    B --> C["Color Calculation"]
    C --> D["Font Size Adjustment"]
    D --> E["Glow Effect Calculation"]
    E --> F["Final Tile Style"]
    
    subgraph "Color System"
    G["$tile-color (base)"] --> C
    H["$tile-gold-color (high values)"] --> C
    I["$special-colors (custom overrides)"] --> C
    end
    
    subgraph "Font Size Rules"
    J["Default: 55px"] --> D
    K["100-999: 45px"] --> D
    L["1000+: 35px"] --> D
    end
```

The tile styling logic uses a `$base` of 2 and iterates through powers (`2^n`) to define styles for each tile value from 2 to 2048:

Sources: [style/main.scss:334-402]()

### Helper Functions and Mixins

The `helpers.scss` file provides utility functions that simplify cross-browser compatibility and complex calculations:

1. Mathematical operations:
   - `exponent($base, $exponent)` and `pow($base, $exponent)`: Calculate powers

2. Cross-browser compatibility:
   - `transition($args...)`, `animation($args...)`, `transform($args...)`: Add vendor prefixes

3. Responsive design:
   - `smaller($width)`: Media query for smaller screens

4. Animation support:
   - `keyframes($animation-name)`: Cross-browser keyframe definitions

Sources: [style/helpers.scss:1-82]()

### Responsive Design Implementation

The game uses a single breakpoint approach. When the screen width is below `$mobile-threshold` (520px), the layout adjusts:

```scss
@include smaller($mobile-threshold) {
  // Redefine variables for smaller screens
  $field-width: 280px;
  $grid-spacing: 10px;
  $game-container-margin-top: 17px;
  
  // Render the game field at the right width
  @include game-field;
}
```

This re-applies the `game-field` mixin with updated dimensions and spacing for mobile devices.

Sources: [style/main.scss:475-549]()

## Animation System

The game uses CSS animations for visual feedback, defined through SCSS keyframes and applied with mixins:

| Animation | Purpose | Implementation |
|-----------|---------|----------------|
| `move-up` | Score addition animation | [style/main.scss:50-60]() |
| `fade-in` | Game message appearance | [style/main.scss:148-156]() |
| `appear` | New tile appearance | [style/main.scss:417-427]() |
| `pop` | Tile merge animation | [style/main.scss:434-446]() |

Animations are applied using the `animation` mixin with appropriate timing:

```scss
.tile-new .tile-inner {
  @include animation(appear 200ms ease $transition-speed);
  @include animation-fill-mode(backwards);
}
```

Sources: [style/main.scss:417-452]()

## Browser Compatibility Features

### Cross-Browser Support

The codebase includes several features to ensure compatibility across different browsers:

1. **Vendor Prefixes**: Applied automatically through mixins
   ```scss
   @mixin transform($args...) {
     -webkit-transform: $args;
     -moz-transform: $args;
     -ms-transform: $args;
     transform: $args;
   }
   ```

2. **Touch Support**: The game handles both keyboard and touch inputs

3. **CSS Fallbacks**: Progressive enhancement for older browsers

Sources: [style/helpers.scss:24-53]()

### Mobile Optimizations

Mobile-specific optimizations include:

1. Adjusted dimensions for the game board and tiles
2. Reduced font sizes for better readability
3. Modified layout for score display and controls
4. Touch input support

```scss
@include smaller($mobile-threshold) {
  html, body {
    font-size: 15px;
  }
  
  h1.title {
    font-size: 27px;
    margin-top: 15px;
  }
  
  .tile .tile-inner {
    font-size: 35px;
  }
}
```

Sources: [style/main.scss:475-549]()

## Extending the Game

### Game Extension Architecture

```mermaid
graph TD
    A["GameManager"] --> B["Core Game Parameters"]
    A --> C["Game Logic Methods"]
    A --> D["Component Interactions"]
    
    B --> B1["this.size (grid dimensions)"]
    B --> B2["this.startTiles (initial tiles)"]
    B --> B3["Win condition check (line 170)"]
    
    C --> C1["move()"]
    C --> C2["addRandomTile()"]
    C --> C3["setup()"]
    C --> C4["actuate()"]
    
    D --> D1["InputManager events"]
    D --> D2["HTMLActuator rendering"]
    D --> D3["LocalStorageManager persistence"]
    
    E["Common Extensions"] --> E1["Custom tile generation logic"]
    E --> E2["Alternative win conditions"]
    E --> E3["Different grid sizes"]
    E --> E4["Custom scoring systems"]
    E --> E5["New game modes"]
```

Sources: [js/game_manager.js:1-272]()

### Modifying Core Game Parameters

The simplest modifications involve changing parameters in the `GameManager` constructor or methods:

| Parameter | File | Description |
|-----------|------|-------------|
| `this.size` | [js/game_manager.js:2]() | Grid dimensions (default: 4) |
| `this.startTiles` | [js/game_manager.js:7]() | Number of initial tiles (default: 2) |
| Win condition | [js/game_manager.js:170]() | Value required to win (default: 2048) |
| Tile probability | [js/game_manager.js:71]() | 90% chance of 2, 10% chance of 4 |

Example modification for a 5×5 grid with 3 starting tiles:
```javascript
function GameManager(size, InputManager, Actuator, StorageManager) {
  this.size = 5; // Changed from 4 to 5
  this.inputManager = new InputManager;
  this.storageManager = new StorageManager;
  this.actuator = new Actuator;

  this.startTiles = 3; // Changed from 2 to 3
  
  // ...
}
```

Sources: [js/game_manager.js:1-14]()

### Game Logic Extension Points

Key methods that can be extended or modified:

1. **Tile Generation**:
   - `addRandomTile()` controls how new tiles are added to the board
   - Modify [js/game_manager.js:69-76]() to change tile value probabilities or placement logic

2. **Move Processing**:
   - `move()` handles tile movement and merging
   - Modify [js/game_manager.js:130-191]() to change how moves or merges work

3. **Win/Loss Conditions**:
   - Modify [js/game_manager.js:170]() to change the win condition 
   - Modify [js/game_manager.js:185-187]() to adjust game over conditions

4. **Scoring System**:
   - Modify [js/game_manager.js:167]() to change how scores are calculated

Sources: [js/game_manager.js:69-191]()

### Creating Custom Visual Themes

To implement a custom theme:

1. Create a copy of `main.scss` with modified color variables:
   ```scss
   $text-color: #custom-color;
   $bright-text-color: #custom-bright-color;
   $tile-color: #custom-tile-color;
   $tile-gold-color: #custom-highlight-color;
   $game-container-background: #custom-bg-color;
   ```

2. Modify the special color mappings for tiles:
   ```scss
   $special-colors: false false, // 2
                   #custom-8-color true, // 8
                   #custom-16-color true, // 16
                   ...
   ```

3. Add theme switching functionality in JavaScript

Sources: [style/main.scss:12-17](), [style/main.scss:339-349]()

## Development Best Practices

When extending or modifying the 2048 game, consider these guidelines:

1. **Maintain Separation of Concerns**:
   - Game logic remains in `GameManager`
   - UI updates handled by `HTMLActuator`
   - Input management in `KeyboardInputManager`
   - State persistence in `LocalStorageManager`

2. **Test on Multiple Devices**:
   - Verify that your changes work on both desktop and mobile
   - Test with touch and keyboard inputs

3. **Preserve Game Experience**:
   - Maintain appropriate difficulty balance
   - Ensure animations remain smooth
   - Keep visual feedback clear and consistent

4. **Performance Considerations**:
   - Larger grid sizes can impact performance
   - Complex animations may cause lag on mobile devices
   - Consider memory usage for state persistence

Sources: [js/game_manager.js:1-272]()

## Common Extension Examples

### Example 1: Changing Grid Size

To implement a 5×5 grid:

1. Modify the `GameManager` size parameter:
   ```javascript
   this.size = 5; // Default is 4
   ```

2. Update SCSS variables for proper rendering:
   ```scss
   $grid-row-cells: 5; // Default is 4
   $tile-size: ($field-width - $grid-spacing * ($grid-row-cells + 1)) / $grid-row-cells;
   ```

3. Add CSS selectors for new positions:
   ```scss
   // Add position classes for 5th row/column
   @for $x from 1 through 5 {
     @for $y from 1 through 5 {
       &.tile-position-#{$x}-#{$y} {
         // Position calculation
       }
     }
   }
   ```

### Example 2: Custom Win Condition

To create a "4096 Challenge" mode:

1. Modify the win condition check:
   ```javascript
   // In the move method of GameManager
   if (merged.value === 4096) self.won = true; // Changed from 2048
   ```

2. Update the UI text accordingly (in HTMLActuator)

Sources: [js/game_manager.js:170]()

---

# Page: Styling with SCSS

# Styling with SCSS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- style/helpers.scss
- style/main.scss

</details>



## Purpose and Scope

This document details the SCSS preprocessing system used in the 2048 game for styling. It explains the structure of style files, key SCSS features implemented, and how to modify the game's appearance. This guide is intended for developers who want to understand or customize the visual aspects of the 2048 game.

For information about the HTML structure these styles are applied to, see [HTML Structure](#2.1). For details on animations and transitions used in the game, see [Animations and Transitions](#4.2).

## SCSS File Organization

The styling system is built on two primary SCSS files:

```mermaid
graph TD
    A["main.scss"] --> B["helpers.scss"]
    A --> C["fonts/clear-sans.css"]
    B --> D["Mixins"]
    B --> E["Functions"]
    D --> D1["transition()"]
    D --> D2["animation()"]
    D --> D3["transform()"]
    D --> D4["keyframes()"]
    D --> D5["smaller()"]
    D --> D6["clearfix()"]
    E --> E1["exponent()"]
    E --> E2["pow()"]
    A --> F["Global Variables"]
    A --> G["Base Styles"]
    A --> H["Component Styles"]
    A --> I["Animations"]
    A --> J["Responsive Styles"]
```

The styling system consists of:

1. **main.scss** - The primary stylesheet that imports all dependencies and defines most styles
2. **helpers.scss** - Utility functions and mixins for cross-browser compatibility and calculations
3. **fonts/clear-sans.css** - Font definitions for the Clear Sans typeface used throughout the game

Sources: [style/main.scss:1-2]()

## Core Variables and Constants

The game's appearance is controlled by a set of core variables defined at the top of main.scss:

| Variable | Value | Purpose |
|----------|-------|---------|
| $field-width | 500px | Width of the game board |
| $grid-spacing | 15px | Space between grid cells |
| $grid-row-cells | 4 | Number of cells per row |
| $tile-size | calculated | Size of each tile (derived from other values) |
| $mobile-threshold | $field-width + 20px | Breakpoint for mobile layouts |
| $text-color | #776E65 | Main text color |
| $bright-text-color | #f9f6f2 | Bright text color for contrast |
| $game-container-background | #bbada0 | Game board background color |
| $transition-speed | 100ms | Base speed for animations |

These variables allow for consistent styling throughout the application and make global visual changes straightforward.

Sources: [style/main.scss:4-22]()

## SCSS Helper Functions and Mixins

The styling system uses several helper functions and mixins to maintain cross-browser compatibility and reduce code duplication:

```mermaid
graph LR
    A["helpers.scss"] --> B["Mathematical Functions"]
    A --> C["Cross-Browser Compatibility"]
    A --> D["Layout Helpers"]
    
    B --> B1["exponent()"]
    B --> B2["pow()"]
    
    C --> C1["transition() Mixin"]
    C --> C2["animation() Mixin"]
    C --> C3["transform() Mixin"]
    C --> C4["keyframes() Mixin"]
    
    D --> D1["smaller() Media Query"]
    D --> D2["clearfix() Mixin"]
```

### Mathematical Functions

- `exponent($base, $exponent)` - Calculates power operations for base/exponent values
- `pow($base, $exponent)` - Alias for exponent function used in tile color generation

Sources: [style/helpers.scss:4-21]()

### Cross-Browser Compatibility Mixins

- `transition()` - Adds vendor prefixes for CSS transitions
- `animation()` - Adds vendor prefixes for CSS animations 
- `transform()` - Adds vendor prefixes for CSS transforms
- `keyframes()` - Generates vendor-prefixed keyframe animation definitions

Sources: [style/helpers.scss:24-66]()

### Layout Helpers

- `smaller($width)` - Media query mixin for responsive design
- `clearfix` - Standard clearfix mixin for container elements

Sources: [style/helpers.scss:69-82]()

## Game Layout and Component Styling

The game's visual structure is defined using nested SCSS rules for components:

```mermaid
graph TD
    A["Container"] --> B["Heading"]
    A --> C["Above-Game"]
    A --> D["Game-Container"]
    A --> E["Game-Explanation"]
    
    B --> B1["Title"]
    B --> B2["Scores-Container"]
    B2 --> B21["Score-Container"]
    B2 --> B22["Best-Container"]
    
    C --> C1["Game-Intro"]
    C --> C2["Restart-Button"]
    
    D --> D1["Grid-Container"]
    D --> D2["Tile-Container"]
    D --> D3["Game-Message"]
    
    D1 --> D11["Grid-Cells"]
    D2 --> D21["Tiles"]
    D3 --> D31["Win/Lose Messages"]
```

Key component styles include:

1. **Container** - Sets width and centers game content
2. **Heading** - Contains game title and score displays
3. **Game Container** - Main game board with grid and tiles
4. **Grid Container** - Holds static grid cells
5. **Tile Container** - Contains dynamic game tiles

Sources: [style/main.scss:38-48](), [style/main.scss:62-115](), [style/main.scss:143-146](), [style/main.scss:172-195]()

## Game Field Mixin

The `game-field` mixin is a central styling component that defines the game board's appearance. It includes:

1. Game container dimensions and positioning
2. Grid and cell styling
3. Tile positioning and layout
4. Game message display for win/lose states

This mixin is used twice in the stylesheet - once for desktop layout and once for mobile layout with different dimensions.

Sources: [style/main.scss:171-309](), [style/main.scss:312](), [style/main.scss:530]()

## Tile Styling System

The tiles use a sophisticated styling system that generates colors based on the tile value:

```mermaid
flowchart LR
    A["Tile Value"] --> B["Color Calculation"]
    B --> C["Special Colors"]
    B --> D["Gold Percentage"]
    D --> E["Background Mix"]
    C --> E
    E --> F["Font Size Adjustment"]
    E --> G["Glow Effect"]
    B --> H["Text Color"]
```

Key aspects of the tile styling system:

1. **Position Generation** - SCSS loops generate classes for all possible tile positions (4x4 grid)
2. **Color Calculation** - Colors are calculated based on the tile's number value
3. **Mixed Backgrounds** - Background colors are generated by mixing base colors proportionally
4. **Text Contrast** - Text color changes to maintain readability on darker backgrounds
5. **Dynamic Font Sizing** - Font size decreases as the number of digits increases
6. **Glow Effects** - Higher value tiles receive increasing glow effects

Sources: [style/main.scss:291-307](), [style/main.scss:314-414]()

### Tile Color Generation

The game uses a mathematical approach to generate tile colors based on their values. Each power of 2 is assigned a color derived from:

1. A gold percentage calculated from the tile's exponent
2. Special color overrides for specific values (8, 16, 32, 64)
3. Glow effects that intensify with higher values

This is implemented using SCSS loops that iterate through powers of 2 from 2 to 2048.

Sources: [style/main.scss:334-402]()

## Animations and Transitions

The game uses several key animations defined as keyframes:

1. **move-up** - Used for score addition animation
2. **fade-in** - Used for game message animations
3. **appear** - Used for new tile appearance
4. **pop** - Used for tile merging effect

Each animation is defined using the `keyframes` mixin to ensure cross-browser compatibility.

Sources: [style/main.scss:50-60](), [style/main.scss:148-156](), [style/main.scss:417-427](), [style/main.scss:434-446]()

## Responsive Design Implementation

The responsive design system uses a mobile breakpoint (defined as `$mobile-threshold`) to apply different styles for smaller screens:

```mermaid
flowchart TD
    A["Screen Width Check"] -->|"> 520px"| B["Desktop Layout"]
    A -->|"≤ 520px"| C["Mobile Layout"]
    C --> D["Redefine Core Variables"]
    D --> E["Adjust Element Dimensions"]
    D --> F["Modify Typography"]
    D --> G["Recalculate Game Board"]
```

Key responsive adjustments include:

1. **Redefined Variables** - Core measurements are redefined for the smaller layout
2. **Reduced Dimensions** - Game container, grid and tiles are reduced in size
3. **Typography Changes** - Font sizes are decreased to maintain readability
4. **Layout Adjustments** - UI elements are reorganized for smaller screens
5. **Game Field Regeneration** - The game-field mixin is reapplied with new dimensions

The mobile layout triggers when the screen width is less than the field width plus 20px (520px by default).

Sources: [style/main.scss:475-549]()

## Modifying the Game's Appearance

To modify the game's appearance, you can:

1. **Adjust Core Variables** - Change dimensions, colors, and timings in the variable declarations
2. **Modify Component Styles** - Adjust styles for specific game components
3. **Update Animation Timings** - Change the speed and behavior of transitions and animations
4. **Customize Tile Colors** - Modify the tile color generation system in the tile styles section

For major visual changes, focus on the core variables at the top of main.scss, as they cascade throughout the stylesheet.

Sources: [style/main.scss:4-22]()

## Compilation Process

The SCSS files are compiled into a single CSS file for browser consumption. This process:

1. Resolves all variables and mixins
2. Processes all calculations and loops
3. Adds vendor prefixes for cross-browser compatibility
4. Outputs standard CSS that browsers can interpret

To modify the game's styling, you should edit the SCSS source files rather than the compiled CSS.

Sources: [style/main.scss:1-550](), [style/helpers.scss:1-83]()

---

# Page: Browser Compatibility

# Browser Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/bind_polyfill.js
- js/classlist_polyfill.js
- meta/apple-touch-startup-image-640x1096.png
- meta/apple-touch-startup-image-640x920.png
- style/fonts/clear-sans.css

</details>



This document details the browser compatibility features implemented in the 2048 game. It covers polyfills, font loading strategies, and device-specific optimizations that ensure the game functions correctly across different browsers and devices. For information about styling with SCSS, see [Styling with SCSS](#5.1).

## Polyfills Overview

The 2048 game includes several polyfills to maintain compatibility with older browsers that lack support for modern JavaScript features. These polyfills are designed to load only when needed, providing fallback functionality without affecting performance in modern browsers.

### Polyfill Architecture

```mermaid
flowchart TD
    A["index.html"] --> B["JavaScript Load"]
    B --> C["Feature Detection"]
    
    C -->|"Element exists and classList supported?"| D["Skip classList polyfill"]
    C -->|"Element undefined or classList unsupported"| E["Apply classList polyfill"]
    
    C -->|"Function.prototype.bind exists?"| F["Use native bind"]
    C -->|"Function.prototype.bind missing"| G["Apply bind polyfill"]
    
    E --> H["DOMTokenList Implementation"]
    H --> I["HTMLElement.prototype.classList getter"]
    
    G --> J["Custom bind implementation"]
    
    D --> K["GameManager"]
    F --> K
    I --> K
    J --> K
```

Sources: [js/classlist_polyfill.js](), [js/bind_polyfill.js]()

### ClassList Polyfill

The `classList` API provides methods to add, remove, and toggle CSS classes on DOM elements. For browsers without native support, the game implements a polyfill that:

1. Checks if the browser already supports `classList` before executing
2. Creates a `DOMTokenList` constructor to manage class names
3. Implements all standard methods (`add`, `remove`, `contains`, `toggle`, `item`)
4. Defines a getter for `classList` on `HTMLElement.prototype`

```mermaid
flowchart TD
    A["js/classlist_polyfill.js"] --> B{"Element defined and
    classList supported?"}
    B -->|"Yes"| C["Exit (line 4)"]
    B -->|"No"| D["DOMTokenList Constructor (line 12)"]
    D --> E["Implement prototype methods:
    - add
    - contains
    - item
    - remove
    - toString
    - toggle"]
    E --> F["Define Element.classList getter (line 68)"]
    F --> G["HTMLActuator can now
    manipulate tile classes"]
```

Sources: [js/classlist_polyfill.js]()

The implementation efficiently parses class names and provides methods that mirror the native API:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `add` | Adds a CSS class | Adds token to internal array and updates `className` |
| `contains` | Checks if a class exists | Uses `indexOf` on `className` string |
| `remove` | Removes a CSS class | Removes token from internal array and updates `className` |
| `toggle` | Toggles class on/off | Combines `contains`, `add`, and `remove` logic |
| `item` | Gets class at index | Returns class from internal array or null |

### Bind Polyfill

The `Function.prototype.bind` method enables binding a function to a specific context (`this` value). The polyfill:

1. Checks if `bind` is already available
2. If not, provides a compatible implementation
3. Handles both individual arguments and arrays of arguments

```javascript
Function.prototype.bind = Function.prototype.bind || function (target) {
  var self = this;
  return function (args) {
    if (!(args instanceof Array)) {
      args = [args];
    }
    self.apply(target, args);
  };
};
```

This polyfill is particularly important for the game's event handling system, which relies on properly bound methods in the `KeyboardInputManager` to maintain context when responding to user input.

Sources: [js/bind_polyfill.js]()

## Font Handling

The game uses the Clear Sans font family for consistent typography across browsers, with multiple format variations to ensure compatibility.

### Font Loading Strategy

```mermaid
flowchart TD
    A["style/fonts/clear-sans.css"] --> B["Font-Face Declarations"]
    
    B --> C["ClearSans-Light"]
    B --> D["ClearSans-Regular"]
    B --> E["ClearSans-Bold"]
    
    C --> F["Format Sources"]
    D --> F
    E --> F
    
    F --> G["EOT format
    (IE support)"]
    F --> H["SVG format
    (older iOS)"]
    F --> I["WOFF format
    (modern browsers)"]
    
    G --> J["Browser renders
    appropriate format"]
    H --> J
    I --> J
    
    J --> K["Consistent typography
    in game container"]
```

Sources: [style/fonts/clear-sans.css]()

The font loading implementation declares three weights of Clear Sans:

| Weight | CSS Definition | Use Case |
|--------|---------------|----------|
| 200 (Light) | `font-weight: 200` | Secondary text elements |
| Normal | `font-weight: normal` | General game text |
| 700 (Bold) | `font-weight: 700` | Score display, headings |

Each weight is provided in multiple formats to ensure the broadest browser compatibility:

- **EOT** (Embedded OpenType): For Internet Explorer
- **SVG**: For older iOS browsers
- **WOFF** (Web Open Font Format): For modern browsers

## Device-Specific Optimizations

The game includes several optimizations for specific devices and browsers to enhance the user experience.

### iOS Web App Support

For users who add the game to their iOS home screen, the code includes startup images that display while the app initializes:

- `apple-touch-startup-image-640x920.png`: For iPhone 4/4S
- `apple-touch-startup-image-640x1096.png`: For iPhone 5/5S

These images provide a more native app-like experience by displaying a splash screen during app startup.

Sources: [meta/apple-touch-startup-image-640x920.png](), [meta/apple-touch-startup-image-640x1096.png]()

## Browser Detection and Feature Adaptation

The game's compatibility system uses feature detection rather than browser detection, testing for the presence of specific features rather than identifying browser versions.

```mermaid
flowchart TD
    A["Browser Request"] --> B["index.html loads"]
    
    B --> C["Load JS files"]
    B --> D["Load CSS files"]
    
    C --> E["bind_polyfill.js"]
    C --> F["classlist_polyfill.js"]
    
    E --> G{"Function.prototype.bind
    exists?"}
    G -->|"Yes"| H["Skip bind polyfill"]
    G -->|"No"| I["Apply bind polyfill"]
    
    F --> J{"classList in
    document.documentElement?"}
    J -->|"Yes"| K["Skip classList polyfill"]
    J -->|"No"| L["Apply classList polyfill"]
    
    D --> M["clear-sans.css"]
    M --> N["Browser selects
    appropriate font format"]
    
    H --> O["Game Initialization"]
    I --> O
    K --> O
    L --> O
    N --> O
```

Sources: [js/bind_polyfill.js](), [js/classlist_polyfill.js](), [style/fonts/clear-sans.css]()

### Feature Detection Methods

The polyfills use two different approaches to feature detection:

1. **ClassList Detection**: Tests if the `classList` property exists on `document.documentElement` or if `Element` is undefined
   ```javascript
   if (typeof window.Element === "undefined" ||
       "classList" in document.documentElement) {
     return;
   }
   ```

2. **Bind Detection**: Uses logical OR to either keep the existing implementation or add the polyfill
   ```javascript
   Function.prototype.bind = Function.prototype.bind || function (target) {
     // Polyfill implementation
   };
   ```

## Supported Browsers

The combination of polyfills and font handling enables the 2048 game to work across a wide range of browsers:

| Browser | Support Level | Notes |
|---------|--------------|-------|
| Chrome | Full | All features supported |
| Firefox | Full | All features supported |
| Safari | Full | All features supported |
| Edge | Full | All features supported |
| Internet Explorer 9+ | Full | With polyfill assistance |
| Internet Explorer 8 | Partial | Some visual limitations |
| iOS Safari | Full | With device-specific optimizations |
| Android Browser | Full | With polyfill assistance |

## Implementation Details

The browser compatibility features are implemented in a way that minimizes impact on modern browsers while providing necessary fallbacks for older browsers:

1. Polyfills only execute when the feature isn't natively available
2. Font formats are specified in a cascade, allowing browsers to select the first supported format
3. Compatibility code is kept separate from core game logic

This separation of concerns makes the codebase more maintainable while ensuring the broadest possible browser support.

---

# Page: Extending the Game

# Extending the Game

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/game_manager.js
- js/grid.js
- js/html_actuator.js

</details>



This document provides guidance for developers who want to extend or modify the 2048 game's functionality. It outlines the key extension points in the codebase and demonstrates how to implement common customizations and new features.

## Extension Architecture Overview

The 2048 game follows a modular architecture that makes it highly extensible. The core components are designed with clear separation of concerns, making it possible to modify specific aspects of the game without affecting the entire codebase.

```mermaid
graph TD
    A["GameManager"] --> B["Grid"]
    A --> C["HTMLActuator"]
    A --> D["KeyboardInputManager"]
    A --> E["LocalStorageManager"]
    
    subgraph "Game Logic"
        B --> F["Tile"]
        A --- G["Game Rules"]
    end
    
    subgraph "User Interface"
        C --- H["DOM Updates"]
        C --- I["Animation"]
        D --- J["Input Handling"]
    end
    
    subgraph "Data Persistence"
        E --- K["State Management"]
    end
```

Sources: [js/game_manager.js:1-14](), [js/html_actuator.js:1-8](), [js/grid.js:1-4]()

## Modifying Game Rules

The 2048 game's rules are primarily defined in the `GameManager` class. Here are the key extension points for modifying game mechanics:

### Changing Grid Size

The grid size is initialized in the `GameManager` constructor and can be modified to create different game layouts.

```mermaid
flowchart TD
    A["Application.js"] -->|"Initializes with size parameter"| B["GameManager(size, InputManager, Actuator, StorageManager)"]
    B -->|"Creates grid with specified size"| C["Grid(size)"]
    C -->|"Builds empty grid"| D["Grid.prototype.empty()"]
    D -->|"Creates 2D array of cells"| E["cells[x][y]"]
```

To change the grid size from the default 4×4:
1. Modify the size parameter when initializing the `GameManager`
2. Update the CSS to accommodate the new grid dimensions

Sources: [js/game_manager.js:1-3](), [js/grid.js:1-19]()

### Modifying Win Condition

The win condition is checked in the `move` method of `GameManager`. Currently, reaching a tile with value 2048 triggers a win.

```javascript
// The mighty 2048 tile
if (merged.value === 2048) self.won = true;
```

To change the win condition:
1. Modify the value comparison in the `move` method
2. Update the game message in `HTMLActuator.prototype.message`

Sources: [js/game_manager.js:170](), [js/html_actuator.js:127-133]()

### Altering New Tile Values

When adding new tiles to the board, the game currently adds a tile with value 2 (90% probability) or 4 (10% probability).

```javascript
var value = Math.random() < 0.9 ? 2 : 4;
```

To change the distribution or introduce new tile values:
1. Modify the value assignment in the `addRandomTile` method

Sources: [js/game_manager.js:69-72]()

## Customizing the User Interface

The game's visual representation is handled by the `HTMLActuator` class, which offers several extension points.

### Custom Tile Appearance

Tile appearance is determined by CSS classes and DOM manipulation in the `HTMLActuator.addTile` method.

```mermaid
flowchart TD
    A["HTMLActuator.prototype.addTile"] -->|"Creates elements"| B["DOM Elements"]
    B -->|"Applies classes"| C["CSS Classes"]
    C -->|"Based on tile value"| D["tile-{value}"]
    C -->|"Based on position"| E["tile-position-{x}-{y}"]
    C -->|"Based on state"| F["tile-new/tile-merged"]
```

To customize tile appearance:
1. Modify the CSS for existing tile classes
2. Add conditional logic in `addTile` to apply new classes based on custom criteria
3. For tiles with values > 2048, the "tile-super" class is already applied

Sources: [js/html_actuator.js:49-91]()

### Adding Animation Effects

The game uses CSS transitions for animations, with classes like "tile-new" and "tile-merged" triggering different effects.

To add new animations:
1. Create new CSS classes with transition/animation properties
2. Modify the `addTile` method to apply these classes when appropriate
3. Consider using `window.requestAnimationFrame` for complex animations

Sources: [js/html_actuator.js:67-84]()

## Implementing New Features

### Adding Power-ups or Special Tiles

Power-ups or special tiles would require modifications to both game logic and visualization.

```mermaid
flowchart LR
    A["Define PowerUp class"] --> B["Modify GameManager"]
    B -->|"Handle power-up activation"| C["Add activation method"]
    B -->|"Handle special tile generation"| D["Modify addRandomTile()"]
    B -->|"Update serialization"| E["Update serialize() method"]
    F["Modify HTMLActuator"] -->|"Visualize special tiles"| G["Extend addTile() method"]
    F -->|"Add activation UI"| H["Add power-up UI elements"]
```

Implementation steps:
1. Define special tile types and their effects
2. Modify the `Tile` class to include properties for special abilities
3. Update the `GameManager.addRandomTile` method to occasionally create special tiles
4. Add logic to handle special tile effects when moved/merged
5. Extend the `HTMLActuator` to visualize special tiles differently

Sources: [js/game_manager.js:69-76](), [js/html_actuator.js:49-91]()

### Adding an Undo Feature

An undo feature would require tracking the game state history.

```mermaid
sequenceDiagram
    participant "GameManager" as GM
    participant "StateHistory" as SH
    participant "Grid" as G
    
    GM->>SH: "Save current state before move"
    Note over GM,SH: "Store grid, score, and game status"
    GM->>G: "Process move"
    GM->>SH: "Add new state to history"
    
    Note over GM: "When undo requested:"
    GM->>SH: "Get previous state"
    SH-->>GM: "Return previous state"
    GM->>G: "Restore grid to previous state"
    GM->>GM: "Restore score and game status"
```

Implementation steps:
1. Add a history array to track previous states
2. Modify the `move` method to save the current state before processing a move
3. Create an `undo` method that restores the previous state
4. Add an undo button to the UI and register an event listener

Sources: [js/game_manager.js:129-191](), [js/game_manager.js:101-110]()

## Creating Game Variations

### Implementing Time-based Mode

A time-based mode would add time pressure to the game, requiring players to make moves within a certain timeframe.

```mermaid
flowchart TD
    A["Create Timer class"] --> B["Add timer to GameManager"]
    B -->|"Start timer on setup()"| C["Modify setup() method"]
    B -->|"Update timer on each move"| D["Modify move() method"]
    B -->|"Check time on each actuate()"| E["Modify actuate() method"]
    F["Update HTMLActuator"] -->|"Display timer"| G["Add timer UI element"]
    F -->|"Show time-based messages"| H["Extend message() method"]
```

Implementation steps:
1. Create a timer module to track elapsed time
2. Extend the `GameManager` to initialize and update the timer
3. Modify the win/lose conditions to account for time
4. Update the `HTMLActuator` to display the timer
5. Add settings to configure time limits

Sources: [js/game_manager.js:35-59](), [js/game_manager.js:79-98](), [js/html_actuator.js:127-133]()

### Creating a Challenge Mode

A challenge mode could introduce specific goals or constraints to the gameplay.

Implementation steps:
1. Define challenge objectives (e.g., reach a certain score in limited moves)
2. Extend the `GameManager` to track challenge-specific metrics
3. Modify the win/lose conditions based on challenge rules
4. Update the UI to display challenge progress and objectives

Sources: [js/game_manager.js:29-32](), [js/game_manager.js:79-98]()

## Integration with External Systems

### Adding Analytics

To track gameplay metrics and user behavior, you can integrate analytics:

```mermaid
flowchart LR
    A["GameManager Events"] -->|"Track game start"| B["Analytics Module"]
    A -->|"Track moves"| B
    A -->|"Track win/lose"| B
    A -->|"Track score"| B
    B -->|"Send data"| C["External Analytics Service"]
```

Implementation steps:
1. Create an analytics module to track key events
2. Instrument the `GameManager` methods to call analytics functions
3. Track metrics like moves made, time played, win rate, and high scores

Sources: [js/game_manager.js:17-21](), [js/game_manager.js:129-191]()

### Implementing Online Leaderboards

Online leaderboards would allow players to compare scores with others:

Implementation steps:
1. Create a leaderboard service to store and retrieve scores
2. Extend the `GameManager` to submit scores when games end
3. Add a leaderboard UI component to display top scores
4. Implement user authentication to track individual players

Sources: [js/game_manager.js:79-98]()

## Best Practices for Extending the Game

When extending the 2048 game, follow these best practices to maintain code quality and ensure compatibility:

### Separation of Concerns

Maintain the existing separation of concerns:
- `GameManager`: Game logic and state management
- `Grid`: Board representation and operations
- `HTMLActuator`: Visual presentation and DOM manipulation
- `InputManager`: User input handling
- `StorageManager`: Data persistence

### Backward Compatibility

When modifying core functionality:
1. Consider backward compatibility with saved games
2. Update the serialization/deserialization methods if adding new properties
3. Add version checking to handle different game formats

Sources: [js/game_manager.js:101-110]()

### Progressive Enhancement

Follow a progressive enhancement approach:
1. Make core game mechanics work first
2. Add visual enhancements progressively
3. Make sure the game remains playable even if some features aren't supported

### Testing New Features

Test thoroughly across:
- Different browsers and devices
- Various screen sizes
- Different interaction methods (keyboard, touch)

## Conclusion

The 2048 game's modular architecture provides numerous opportunities for extension and customization. By understanding the key components and their interactions, developers can implement a wide range of modifications while maintaining the game's core functionality.

For information about styling the game with SCSS, see [Styling with SCSS](#5.1).
For details about ensuring browser compatibility, see [Browser Compatibility](#5.2).