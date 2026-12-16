<!-- source: DeepWiki mcp.deepwiki.com · repo tobspr-games/shapez.io · page 4 User Interface · fetched 2026-11-12 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/css/ingame_hud/pinned_shapes.scss
- src/css/ingame_hud/shop.scss
- src/css/ingame_hud/standalone_advantages.scss
- src/css/main.scss
- src/css/states/main_menu.scss
- src/js/core/config.js
- src/js/game/hud/hud.js
- src/js/game/hud/parts/pinned_shapes.js
- src/js/game/hud/parts/shop.js
- src/js/game/hud/parts/standalone_advantages.js
- src/js/game/hud/parts/watermark.js
- src/js/game/modes/levels.js
- src/js/game/modes/regular.js
- src/js/platform/browser/game_analytics.js
- src/js/states/main_menu.js
- translations/base-en.yaml

</details>



The User Interface system in shapez.io encompasses all player-facing visual elements that enable interaction with the game and display game information. This includes the main menu, in-game HUD (Heads-Up Display), dialogs, and other UI components.

This page documents the core UI architecture, component lifecycle, and major UI elements. For information specific to building placement UI, refer to [Building Placement UI](#4.2), and for information on tutorials and hints, see [Tutorials & Hints](#4.3).

## UI Architecture Overview

The shapez.io UI is organized hierarchically, with different components responsible for specific aspects of the interface. The system adapts based on whether the player is using the demo or full version of the game.

### UI Component Hierarchy

```mermaid
graph TD
    App["Application"] --> SM["StateManager"]
    SM --> MMS["MainMenuState"]
    SM --> IGS["InGameState"]
    SM --> OS["Other States"]
    
    MMS --> MMC["Main Menu Components"]
    MMC --> SGL["Savegame List"]
    MMC --> BTs["Button Toolbar"]
    MMC --> SB["Standalone Banner (Demo)"]
    
    IGS --> GR["GameRoot"]
    GR --> GHUD["GameHUD"]
    
    GHUD --> HPs["HUD Parts"]
    HPs --> BT["BuildingsToolbar"]
    HPs --> BP["BuildingPlacer"]
    HPs --> S["Shop"]
    HPs --> PS["PinnedShapes"]
    HPs --> N["Notifications"]
    HPs --> MD["ModalDialogs"]
    HPs --> SM["SettingsMenu"]
    HPs --> W["Watermark (Demo)"]
    HPs --> SA["StandaloneAdvantages (Demo)"]
    HPs --> OC["Other Components"]
```

Sources: 
- [src/js/game/hud/hud.js:24-237]()
- [src/js/states/main_menu.js:34-353]()

### HUD Component Class Structure

All HUD components inherit from the `BaseHUDPart` class and follow a common interface pattern:

```mermaid
classDiagram
    GameHUD "1" *-- "many" BaseHUDPart
    
    BaseHUDPart <|-- HUDBuildingsToolbar
    BaseHUDPart <|-- HUDBuildingPlacer
    BaseHUDPart <|-- HUDShop
    BaseHUDPart <|-- HUDPinnedShapes
    BaseHUDPart <|-- HUDNotifications
    BaseHUDPart <|-- HUDWatermark
    BaseHUDPart <|-- HUDStandaloneAdvantages
    BaseHUDPart <|-- HUDModalDialogs
    
    class GameHUD {
        +parts: Object~string, BaseHUDPart~
        +signals: Object
        +initialize()
        +update()
        +draw(parameters)
        +drawOverlays(parameters)
        +closeAllOverlays()
        +shouldPauseGame(): boolean
        +toggleUi()
    }
    
    class BaseHUDPart {
        +GameRoot root
        +createElements(parent)
        +initialize()
        +update()
        +draw(parameters)
        +cleanup()
        +shouldPauseGame(): boolean
        +shouldPauseRendering(): boolean
        +isBlockingOverlay(): boolean
    }
```

Sources:
- [src/js/game/hud/hud.js:24-237]()

## HUD Initialization and Lifecycle

When a game starts, the HUD components go through a defined lifecycle:

```mermaid
sequenceDiagram
    participant GR as GameRoot
    participant GHUD as GameHUD
    participant HUDPart as HUD Component
    participant DOM as Browser DOM
    
    GR->>GHUD: initialize()
    
    loop For each HUD part
        GHUD->>HUDPart: createElements(fragment)
        HUDPart->>DOM: Create DOM elements
    end
    
    GHUD->>DOM: document.body.appendChild(fragment)
    
    loop For each HUD part
        GHUD->>HUDPart: initialize()
        HUDPart->>HUDPart: Setup event handlers
    end
    
    loop Game Loop
        GR->>GHUD: update()
        GHUD->>HUDPart: update()
        GR->>GHUD: draw(parameters)
        GHUD->>HUDPart: draw(parameters)
    end
    
    GR->>GHUD: cleanup()
    GHUD->>HUDPart: cleanup()
```

Sources:
- [src/js/game/hud/hud.js:32-115]()
- [src/js/game/hud/hud.js:172-236]()

## Communication Between HUD Components

The UI system uses a signal-based communication pattern to allow different components to interact without direct dependencies:

```mermaid
graph TD
    GHUD["GameHUD"] -->|defines| Signals["signals Object"]
    Signals -->|contains| S1["buildingSelectedForPlacement"]
    Signals -->|contains| S2["shapePinRequested"]
    Signals -->|contains| S3["notification"]
    Signals -->|contains| S4["Other signals"]
    
    C1["Component A"] -->|emits| S1
    C2["Component B"] -->|listens to| S1
    
    C3["Component C"] -->|emits| S2
    C4["Component D"] -->|listens to| S2
```

Sources:
- [src/js/game/hud/hud.js:36-46]()

## Main Menu Interface

The main menu is the first screen players encounter and is implemented by the `MainMenuState` class. It features different layouts based on whether the player has saved games and which version of the game they're using.

### Main Menu Structure

The main menu includes:

- Game logo
- Play/Continue/New Game buttons
- Saved game list (if available)
- Settings and language buttons
- External links (Discord, GitHub, etc.)
- Demo advantages banner (in demo version)
- Puzzle DLC promotion (in full version)
- Mods overview (if mods are active)

### Main Menu Variations by Game Version

| Feature | Demo Version | Steam Demo | Full Version |
|---------|--------------|------------|--------------|
| Savegames limit | 1 | 1 | Unlimited |
| Standalone Banner | Yes | Yes | No |
| External Links | Yes | Yes | Yes |
| Puzzle DLC Button | No | Yes | Yes |
| Full Level Access | No | No | Yes |

Sources:
- [src/js/states/main_menu.js:41-353]()
- [src/css/states/main_menu.scss:1-350]()

## Key HUD Components

### Shop Interface (Upgrades)

The shop interface displays available upgrades and allows players to unlock them by delivering the required shapes.

```mermaid
graph TD
    Shop["HUDShop"] -->|displays| Upgrades["Upgrade Categories"]
    Upgrades -->|includes| Belt["Belt Upgrades"]
    Upgrades -->|includes| Miner["Extraction Upgrades"]
    Upgrades -->|includes| Processor["Processor Upgrades"]
    Upgrades -->|includes| Painter["Painting Upgrades"]
    
    Upgrade["Single Upgrade"] -->|has| Title["Title & Tier"]
    Upgrade -->|has| Desc["Description"]
    Upgrade -->|has| Reqs["Requirements"]
    Upgrade -->|has| Button["Buy Button"]
    
    Reqs -->|contains| Shape["Shape Canvas"]
    Reqs -->|contains| Progress["Progress Bar"]
    Reqs -->|contains| Count["Amount Counter"]
```

Sources:
- [src/js/game/hud/parts/shop.js:10-255]()
- [src/css/ingame_hud/shop.scss:1-336]()

### Pinned Shapes

The `HUDPinnedShapes` component displays important shapes on the left side of the screen for quick reference.

```mermaid
graph TD
    PS["HUDPinnedShapes"] -->|manages| SPL["Shape List"]
    SPL -->|includes| CG["Current Goal Shape"]
    SPL -->|includes| BS["Blueprint Shape"]
    SPL -->|includes| UPS["User-Pinned Shapes"]
    
    Shape["Individual Shape"] -->|has| Canvas["Shape Visualization"]
    Shape -->|has| AL["Amount Label"]
    Shape -->|has| GL["Goal Label (if applicable)"]
    Shape -->|has| UB["Unpin Button (user pins only)"]
    Shape -->|has| IB["Info Button"]
```

Sources:
- [src/js/game/hud/parts/pinned_shapes.js:13-334]()
- [src/css/ingame_hud/pinned_shapes.scss:1-157]()

### Standalone Advantages Dialog (Demo Version)

In the demo version, a periodic dialog appears highlighting the advantages of the full game:

```mermaid
graph TD
    SAD["HUDStandaloneAdvantages"] -->|shows| Dialog["Advantages Dialog"]
    Dialog -->|contains| Title["Title"]
    Dialog -->|contains| Points["Advantage Points"]
    Dialog -->|contains| Buttons["Action Buttons"]
    
    Points -->|includes| Levels["19 New Levels"]
    Points -->|includes| Wires["Wires"]
    Points -->|includes| DM["Dark Mode"]
    Points -->|includes| Buildings["22 New Buildings"]
    Points -->|includes| Other["Other Advantages"]
    
    Buttons -->|has| Buy["Buy on Steam"]
    Buttons -->|has| Close["No Thanks"]
    Buttons -->|has| Download["Download Savegame"]
```

Sources:
- [src/js/game/hud/parts/standalone_advantages.js:9-160]()
- [src/css/ingame_hud/standalone_advantages.scss:1-293]()

### Watermark (Demo Version)

The demo version displays a watermark in the gameplay area to indicate it's the demo version:

```javascript
parameters.context.fillText(
    T.demoBanners.title.toUpperCase(),
    w / 2,
    this.root.app.getEffectiveUiScale() * 50
);
```

Sources:
- [src/js/game/hud/parts/watermark.js:6-49]()

## UI for Different Game Versions

The UI adapts based on whether the player has the demo, Steam demo, or full version of the game:

```javascript
// In RegularGameMode constructor
if (this.root.app.restrictionMgr.getIsStandaloneMarketingActive()) {
    this.additionalHudParts.watermark = HUDWatermark;
    this.additionalHudParts.standaloneAdvantages = HUDStandaloneAdvantages;
}
```

Sources:
- [src/js/game/modes/regular.js:359-362]()

## Z-Index Management

The game uses a systematic approach to manage the z-index of UI elements:

```scss
$elements:
// Base elements
ingame_Canvas,
ingame_VignetteOverlay,
// Many other elements...
ingame_HUD_ModalDialogs;

$zindex: 100;

@each $elem in $elements {
    ##{$elem} {
        z-index: $zindex;
    }
    $zindex: $zindex + 10;
}
```

This ensures consistent layering of UI elements across the game.

Sources:
- [src/css/main.scss:70-129]()

## UI Visibility Control

The HUD can be toggled on/off using a keyboard shortcut, which adds a CSS class to hide most UI elements:

```javascript
toggleUi() {
    document.body.classList.toggle("uiHidden");
}
```

```scss
body.uiHidden {
    > div:not(.ingameDialog):not(#ingame_HUD_SettingsMenu):not(#ingame_HUD_ModalDialogs):not(#ingame_HUD_UnlockNotification):not(#ingame_HUD_PuzzleCompleteNotification) {
        display: none !important;
    }
}
```

Sources:
- [src/js/game/hud/hud.js:165-167]()
- [src/css/main.scss:131-135]()

## Internationalization Support

The UI supports multiple languages through a translation system. UI text is defined in translation files and accessed through the `T` object:

```javascript
this.title = makeDiv(this.dialogInner, null, ["title"], T.ingame.shop.title);
```

Sources:
- [src/translations/base-en.yaml:47-1001]()
- [src/js/game/hud/parts/shop.js:16]()

## Summary

The shapez.io User Interface system is modular and component-based, with different components handling specific aspects of the interface. The system uses a signal-based communication pattern to allow components to interact without direct dependencies. The UI adapts based on the game version, providing different features and marketing elements in the demo versions while offering the full experience in the purchased version.

The architecture facilitates easy extension and modification, supporting the game's modding capabilities in the full version. Each UI component follows a consistent lifecycle pattern and is responsible for creating, initializing, updating, and cleaning up its own DOM elements.

---

