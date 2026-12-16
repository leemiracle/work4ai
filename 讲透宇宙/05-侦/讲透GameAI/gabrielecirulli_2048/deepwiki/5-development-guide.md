<!-- source: DeepWiki mcp.deepwiki.com · repo gabrielecirulli/2048 · page 5 Development Guide · fetched 2026-11-12 -->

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

