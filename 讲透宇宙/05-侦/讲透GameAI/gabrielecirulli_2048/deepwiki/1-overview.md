<!-- source: DeepWiki mcp.deepwiki.com · repo gabrielecirulli/2048 · page 1 Overview · fetched 2026-11-12 -->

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

