<!-- source: DeepWiki mcp.deepwiki.com · repo gabrielecirulli/2048 · page 4 Visual Components · fetched 2026-11-12 -->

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

