<!-- source: DeepWiki mcp.deepwiki.com · repo rosewang2008/gym-cooking · page 5 Graphics Assets · fetched 2026-12-07 -->

# Graphics Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion-ChoppedTomato.png](gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion-ChoppedTomato.png)
- [gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion.png](gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion.png)
- [gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedTomato.png](gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedTomato.png)
- [gym_cooking/misc/game/graphics/ChoppedLettuce.png](gym_cooking/misc/game/graphics/ChoppedLettuce.png)
- [gym_cooking/misc/game/graphics/ChoppedOnion-ChoppedTomato.png](gym_cooking/misc/game/graphics/ChoppedOnion-ChoppedTomato.png)
- [gym_cooking/misc/game/graphics/ChoppedOnion.png](gym_cooking/misc/game/graphics/ChoppedOnion.png)
- [gym_cooking/misc/game/graphics/ChoppedTomato.png](gym_cooking/misc/game/graphics/ChoppedTomato.png)

</details>



This page provides an overview of the graphical assets used in the Gym-Cooking environment. The graphics assets are essential for visualizing the environment, agents, and food items in various preparation states. For information about the overall visualization system, see [Game Visualization](#3.4).

## Overview

The Gym-Cooking environment uses a set of PNG images to represent different elements of the game, including:

- Food ingredients in various states (raw, chopped, combined)
- Cooking equipment (pots, pans, cutting boards)
- Agents
- Environmental elements (counters, delivery stations)

These assets are loaded and rendered by the Game visualization system using pygame.

## Asset Organization

The graphical assets are organized in a flat directory structure within the codebase:

```mermaid
graph TD
    A["gym_cooking/misc/game/graphics/"] --> B["Ingredient Images (.png)"]
    A --> C["Combined Ingredient Images (.png)"]
    A --> D["Chopped Ingredient Images (.png)"]
    A --> E["Equipment Images (.png)"]
    A --> F["Environment Images (.png)"]
    A --> G["Agent Images (.png)"]
```

Sources: gym_cooking/misc/game/graphics/ChoppedLettuce.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedTomato.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion-ChoppedTomato.png, gym_cooking/misc/game/graphics/ChoppedOnion-ChoppedTomato.png

### Naming Conventions

Graphics files follow specific naming conventions to facilitate automatic loading and association with game objects:

1. **Single Ingredients**: Named after the ingredient (e.g., `Lettuce.png`, `Tomato.png`)
2. **Chopped Ingredients**: Prefixed with "Chopped" (e.g., `ChoppedLettuce.png`)
3. **Combined Ingredients**: Multiple ingredient names joined with hyphens (e.g., `ChoppedLettuce-ChoppedTomato.png`)

This naming convention directly maps to the object states in the game, allowing the visualization system to select the appropriate image based on the current state of objects.

## Asset Integration with Game System

The following diagram illustrates how graphics assets are integrated into the game visualization system:

```mermaid
flowchart TD
    subgraph "Game Visualization System"
        G["Game Class"] --> GI["GameImage Class"]
        GI --> DO["draw_object()"]
        GI --> DA["draw_agent()"]
        GI --> DG["draw_gridsquare()"]
    end

    subgraph "Graphics Assets"
        GA["Asset Files (.png)"]
    end

    subgraph "World Objects"
        WO["Objects"]
        AG["Agents"]
        GS["GridSquares"]
    end

    GA --> DO
    GA --> DA
    GA --> DG
    
    WO --> DO
    AG --> DA
    GS --> DG
    
    DO --> R["Rendered Game State"]
    DA --> R
    DG --> R
```

Sources: gym_cooking/misc/game/graphics/ChoppedLettuce.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedTomato.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion-ChoppedTomato.png, gym_cooking/misc/game/graphics/ChoppedOnion-ChoppedTomato.png

## Asset Types and States

The graphics assets represent objects in various states, particularly for food items that can undergo transformations during gameplay:

```mermaid
graph TD
    subgraph "Raw Ingredients"
        R1["Lettuce"]
        R2["Tomato"]
        R3["Onion"]
    end

    subgraph "Chopped Ingredients"
        C1["ChoppedLettuce"]
        C2["ChoppedTomato"]
        C3["ChoppedOnion"]
    end

    subgraph "Combined Ingredients"
        CO1["ChoppedLettuce-ChoppedOnion"]
        CO2["ChoppedLettuce-ChoppedTomato"]
        CO3["ChoppedOnion-ChoppedTomato"]
        CO4["ChoppedLettuce-ChoppedOnion-ChoppedTomato"]
    end

    R1 --> |"Chop Action"| C1
    R2 --> |"Chop Action"| C2
    R3 --> |"Chop Action"| C3
    
    C1 --> |"Combine Action"| CO1
    C1 --> |"Combine Action"| CO2
    C1 --> |"Combine Action"| CO4
    C2 --> |"Combine Action"| CO2
    C2 --> |"Combine Action"| CO3
    C2 --> |"Combine Action"| CO4
    C3 --> |"Combine Action"| CO1
    C3 --> |"Combine Action"| CO3
    C3 --> |"Combine Action"| CO4
```

Sources: gym_cooking/misc/game/graphics/ChoppedLettuce.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedTomato.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion-ChoppedTomato.png, gym_cooking/misc/game/graphics/ChoppedOnion-ChoppedTomato.png

## Asset Loading Process

When the game initializes, it loads the necessary graphic assets into memory. The asset loading process follows this general flow:

```mermaid
sequenceDiagram
    participant E as "Environment"
    participant G as "Game"
    participant GI as "GameImage"
    participant FS as "File System"
    
    E->>G: Initialize game visualization
    G->>GI: Create GameImage instance
    GI->>FS: Load graphic assets
    FS-->>GI: Return loaded image assets
    GI->>GI: Store assets in memory
    GI-->>G: Ready for rendering
    G-->>E: Visualization initialized
    
    Note over GI,FS: Assets loaded based on object types<br>and potential states in the environment
```

Sources: gym_cooking/misc/game/graphics/ChoppedLettuce.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedTomato.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion-ChoppedTomato.png, gym_cooking/misc/game/graphics/ChoppedOnion-ChoppedTomato.png

## Asset Selection Logic

The game needs to determine which graphic asset to use based on the current state of objects. This table summarizes the mapping between object states and corresponding graphic assets:

| Object Type | Object State | Graphic Asset |
|-------------|--------------|---------------|
| Lettuce     | Raw          | Lettuce.png   |
| Lettuce     | Chopped      | ChoppedLettuce.png |
| Tomato      | Raw          | Tomato.png    |
| Tomato      | Chopped      | ChoppedTomato.png |
| Onion       | Raw          | Onion.png     |
| Onion       | Chopped      | ChoppedOnion.png |
| Salad       | Lettuce+Onion| ChoppedLettuce-ChoppedOnion.png |
| Salad       | Lettuce+Tomato| ChoppedLettuce-ChoppedTomato.png |
| Salad       | Onion+Tomato | ChoppedOnion-ChoppedTomato.png |
| Salad       | Lettuce+Onion+Tomato| ChoppedLettuce-ChoppedOnion-ChoppedTomato.png |

Sources: gym_cooking/misc/game/graphics/ChoppedLettuce.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedTomato.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion-ChoppedTomato.png, gym_cooking/misc/game/graphics/ChoppedOnion-ChoppedTomato.png

## Asset Resolution and Size

All graphic assets in the gym-cooking environment are designed with the following specifications:

- Format: PNG (with transparency)
- Size: 52x52 pixels (standard size for grid cells)
- Resolution: Fixed resolution for consistent display

This standardization ensures that all game elements render consistently within the grid-based environment.

## Adding New Graphics Assets

To add new graphics assets to the environment:

1. Create a PNG image following the size specifications (52x52 pixels)
2. Follow the naming conventions based on the object type and state
3. Place the file in the `gym_cooking/misc/game/graphics/` directory
4. Update the object mapping in the game code if necessary

For new food ingredient combinations, simply follow the hyphenated naming pattern to ensure the visualization system can automatically associate the correct graphic with the object state.

## Visualization Process

The following diagram shows the complete process from object state to rendered image:

```mermaid
flowchart TD
    subgraph "Game State"
        OBJ["Object (e.g., Lettuce)"]
        STATE["State (e.g., Chopped)"]
    end
    
    subgraph "Game Visualization"
        GAME["Game Class"]
        DRAW["draw_object() Method"]
        SELECT["Asset Selection Logic"]
    end
    
    subgraph "Graphics Assets"
        FILES["Asset Files (.png)"]
    end
    
    subgraph "Display"
        RENDER["Rendered Image"]
        SCREEN["Game Screen"]
    end
    
    OBJ --> GAME
    STATE --> GAME
    GAME --> DRAW
    DRAW --> SELECT
    SELECT --> FILES
    FILES --> RENDER
    RENDER --> SCREEN
```

Sources: gym_cooking/misc/game/graphics/ChoppedLettuce.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedTomato.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion-ChoppedTomato.png, gym_cooking/misc/game/graphics/ChoppedOnion-ChoppedTomato.png

## Limitations and Considerations

The current graphics system has a few limitations to be aware of:

1. **Fixed Asset Set**: The available graphics are limited to the predefined set of assets included in the repository
2. **Static Images**: All assets are static images without animation
3. **Fixed Size**: All assets must conform to the 52x52 pixel size requirement
4. **Transparency Requirements**: Any new assets should use transparency (alpha channel) for proper rendering

These limitations should be considered when extending the environment with new objects or visual elements.

---

