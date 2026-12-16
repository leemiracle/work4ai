<!-- source: DeepWiki mcp.deepwiki.com · repo gabrielecirulli/2048 · page 2 User Interface · fetched 2026-11-12 -->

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

