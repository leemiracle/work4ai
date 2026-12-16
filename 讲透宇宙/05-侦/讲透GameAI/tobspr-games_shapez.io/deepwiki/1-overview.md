<!-- source: DeepWiki mcp.deepwiki.com · repo tobspr-games/shapez.io · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- res/ui/main_menu/patreon.svg
- res/ui/shapez2.png
- res/ui/vignette-strong.lossless.png
- src/css/ingame_hud/standalone_advantages.scss
- src/css/main.scss
- src/css/states/main_menu.scss
- src/js/application.js
- src/js/changelog.js
- src/js/core/config.js
- src/js/core/game_state.js
- src/js/game/hud/parts/settings_menu.js
- src/js/game/hud/parts/standalone_advantages.js
- src/js/game/hud/parts/watermark.js
- src/js/game/modes/levels.js
- src/js/game/modes/regular.js
- src/js/platform/ad_provider.js
- src/js/platform/ad_providers/crazygames.js
- src/js/platform/ad_providers/gamedistribution.js
- src/js/platform/browser/game_analytics.js
- src/js/platform/browser/wrapper.js
- src/js/profile/application_settings.js
- src/js/profile/setting_types.js
- src/js/states/ingame.js
- src/js/states/main_menu.js
- src/js/states/preload.js
- src/js/states/settings.js
- translations/base-en.yaml
- version

</details>



Shapez is an open-source factory building game where players automate the creation and processing of increasingly complex geometric shapes across an infinitely expanding map. This document provides a high-level overview of the game's architecture, core systems, and how they interact to create the gameplay experience.

## Game Concept

In shapez, players extract basic shapes from the map, then transport and process them through various buildings like cutters, rotators, and painters. The processed shapes are delivered to a central hub to complete goals, unlock new buildings, and progress through the game. The core gameplay revolves around optimizing factory layouts to efficiently produce complex shape combinations.

Sources: [translations/base-en.yaml:30-37](), [README.md:20-23]()

## Application Architecture

The game's architecture centers around the `Application` class which initializes and manages all subsystems. The game uses a state-based design pattern to handle different screens and modes.

```mermaid
flowchart TD
    A["Application"] -->|initializes| B["StateManager"]
    A -->|initializes| C["SavegameManager"]
    A -->|initializes| D["BackgroundResourcesLoader"]
    A -->|initializes| E["InputMgr"]
    A -->|initializes| F["Settings"]
    A -->|initializes| G["Analytics"]
    A -->|initializes| H["PlatformWrapper"]
    A -->|initializes| I["RestrictionMgr"]
    
    B -->|manages| J["PreloadState"]
    B -->|manages| K["MainMenuState"]
    B -->|manages| L["InGameState"]
    B -->|manages| M["SettingsState"]
    
    L -->|creates| N["GameRoot"]
    
    N -->|contains| O["HUD"]
    N -->|contains| P["GameLogic"]
    N -->|contains| Q["EntityManager"]
    N -->|contains| R["Map"]
    N -->|contains| S["Camera"]
    N -->|contains| T["HubGoals"]
```

The `Application` serves as the entry point, initializing platform-dependent instances (browser vs standalone) and core systems like saving/loading, state management, and input handling. 

Sources: [src/js/application.js:66-204](), [src/js/core/game_state.js:19-47]()

## Game States

The game transitions between different states that represent distinct screens or modes:

```mermaid
flowchart LR
    A["PreloadState"] -->|resources loaded| B["MainMenuState"]
    B -->|new game| C["InGameState"]
    B -->|load game| C
    B -->|settings| D["SettingsState"]
    B -->|keybindings| E["KeybindingsState"]
    B -->|puzzle mode| F["PuzzleMenuState"]
    C -->|escape menu| G["HUDGameMenu"]
    C -->|back to menu| B
    D -->|return| B
    E -->|return| B
```

Key states include:
- **PreloadState**: Loads resources and initializes core systems
- **MainMenuState**: Main menu interface showing available games and options
- **InGameState**: The actual gameplay where factory building happens
- **SettingsState**: Configuration options for graphics, sound, and gameplay
- **PuzzleMenuState**: Entry to the puzzle DLC mode (if available)

Sources: [src/js/states/preload.js:16-92](), [src/js/states/main_menu.js:34-100](), [src/js/states/ingame.js:56-137]()

## Core Game Systems

The gameplay centers around the `GameRoot` class which manages all game-related systems:

```mermaid
flowchart TD
    GameRoot -->|contains| EntityManager
    GameRoot -->|contains| BeltSystem
    GameRoot -->|contains| ItemProcessorSystem
    GameRoot -->|contains| Map
    GameRoot -->|contains| Camera
    GameRoot -->|contains| HubGoals
    GameRoot -->|contains| HUD
    
    EntityManager -->|manages| Entities["Entities (buildings, belts)"]
    
    BeltSystem -->|transports| Items
    ItemProcessorSystem -->|transforms| Items
    
    HubGoals -->|tracks| ShapesDelivered
    HubGoals -->|unlocks| Buildings
    HubGoals -->|unlocks| Upgrades
    
    HUD -->|contains| BuildingPlacer
    HUD -->|contains| BuildingsToolbar
    HUD -->|contains| Shop["Shop (Upgrades)"]
    HUD -->|contains| Tutorial
```

The main systems include:
1. **EntityManager**: Tracks all buildings and entities in the game
2. **BeltSystem**: Manages conveyor belts and item movement
3. **ItemProcessorSystem**: Handles buildings that transform shapes (cutters, painters, etc.)
4. **HubGoals**: Tracks progression through the game's levels

Sources: [src/js/game/modes/regular.js:42-243]()

## Game Progression

Players advance through levels by delivering specific shapes to the hub:

```mermaid
flowchart TD
    Player -->|extracts| BasicShapes
    Player -->|builds| Factory["Factory (belts, processors)"]
    Factory -->|creates| ComplexShapes
    Player -->|delivers to| Hub
    Hub -->|completes| Goals
    Goals -->|unlocks| NewBuildings
    Goals -->|unlocks| NewLevels
    Goals -->|unlocks| Upgrades
```

The game includes 26 levels in the full version (with 7-8 in the demo), plus a freeplay mode after completion. Each level requires delivering increasingly complex shapes, with upgrades available by delivering specific shape combinations.

Sources: [src/js/game/modes/regular.js:307-452](), [src/js/game/modes/levels.js:18-88]()

## Platform Support and Deployment

Shapez is available in multiple forms:

| Platform | Description | Features |
|----------|-------------|----------|
| Web Demo | Free browser version | Limited levels, buildings |
| Steam/Standalone | Full paid version | All levels, wires mechanics, dark mode |
| Browser (Full) | Full version in browser | For Steam owners with SSO |
| Puzzle DLC | Additional content | Puzzle creation and playing |

The codebase has different initialization paths depending on the platform, managed by platform-specific wrappers.

Sources: [src/js/platform/browser/wrapper.js:17-68](), [translations/base-en.yaml:107-114]()

## Building Placement System

A core gameplay mechanic is placing and connecting buildings:

```mermaid
flowchart TD
    HUD -->|contains| BuildingPlacer
    HUD -->|contains| BuildingsToolbar
    
    BuildingsToolbar -->|selects| MetaBuilding
    BuildingPlacer -->|handles| BuildingPlacerLogic
    BuildingPlacerLogic -->|creates| BuildingPreview
    BuildingPlacerLogic -->|uses| MetaBuildingRegistry
    BuildingPlacerLogic -->|places using| GameLogic
    
    MetaBuildingRegistry -->|contains| Buildings["Different Buildings"]
    Buildings -->|include| Belts
    Buildings -->|include| Miners["Extractors"]
    Buildings -->|include| Cutters
    Buildings -->|include| Rotaters
    Buildings -->|include| Painters
    Buildings -->|include| Stackers
```

Players place buildings through the HUD interface, with a toolbar of available buildings. The placement system handles validation, rotation, and variant selection.

Sources: [translations/base-en.yaml:531-584](), [translations/base-en.yaml:780-1002]()

## User Interface Components

The game features a modular HUD system with various components:

| Component | Purpose |
|-----------|---------|
| BuildingsToolbar | Provides access to building selection |
| ShopDialog | Purchase upgrades using delivered shapes |
| Statistics | Shows production metrics for shapes |
| Notifications | Displays alerts for level completion, etc. |
| Settings | Controls for game settings and keybindings |
| Waypoints | Navigation markers on the map |

The UI adapts based on the game version (demo vs full) and unlocked features.

Sources: [src/css/main.scss:70-129](), [src/js/game/hud/parts/watermark.js:6-49](), [src/js/game/hud/parts/standalone_advantages.js:9-160]()

## Versioning and Updates

The game has evolved through multiple versions with new features added over time:

```mermaid
flowchart LR
    V1.0["v1.0 - Initial Release"] -->|Added| V1.1["v1.1 - Blueprints"]
    V1.1 -->|Added| V1.2["v1.2 - Wires Update"]
    V1.2 -->|Added| V1.3["v1.3 - Achievements"]
    V1.3 -->|Added| V1.4["v1.4 - Puzzle DLC"]
    V1.4 -->|Added| V1.5["v1.5 - Browser Full Version"]
```

The current version is 1.5.6, with the development team now working on shapez 2.

Sources: [src/js/changelog.js:1-16](), [version:1](), [src/js/changelog.js:100-153]()

## Monetization and Full Version

The game uses a "demo with full version" business model:

```mermaid
flowchart TD
    DemoVersion["Demo Version"] -->|Limited to| Limited["7-8 Levels"]
    DemoVersion -->|Shows| Promotions["Full Version Promotions"]
    DemoVersion -->|Lacks| Features["Advanced Features"]
    
    FullVersion["Full Version"] -->|Includes| AllLevels["All 26 Levels"]
    FullVersion -->|Includes| Wires["Wires Mechanics"]
    FullVersion -->|Includes| Mods["Mod Support"]
    FullVersion -->|Optional| PuzzleDLC["Puzzle DLC"]
```

The full version promotion appears in several places, including the main menu, watermarks during gameplay, and periodic popups highlighting the benefits of upgrading.

Sources: [src/js/game/hud/parts/standalone_advantages.js:9-38](), [src/js/game/hud/parts/watermark.js:6-42](), [translations/base-en.yaml:684-722]()

## Modding Support

The game includes modding support, with mods displayed in the main menu:

```mermaid
flowchart TD
    ModLoader["MODS System"] -->|loads| ModFiles["Mod JavaScript Files"]
    ModLoader -->|registers| ModSignals["MOD_SIGNALS"]
    ModSignals -->|hook into| GameSystems["Game Systems"]
    
    MainMenu -->|displays| ActiveMods["Active Mods List"]
    MainMenu -->|shows warning about| DLCCompatibility["DLC Compatibility"]
```

Mods can extend various aspects of the game and are loaded at startup, with their status displayed in the main menu.

Sources: [src/js/states/main_menu.js:222-246](), [src/js/changelog.js:45-53]()

## Conclusion

Shapez is a complex factory-building game with a modular architecture that separates concerns into distinct systems. The game uses a state-based design for its UI flow and has multiple deployment targets (web, standalone). Its progression system is based on delivering increasingly complex shapes, with a gradual unlock of new buildings and mechanics as players advance through levels.

The core game loop consists of extracting shapes, processing them through various buildings, and delivering them to the hub to unlock new content. The codebase supports different versions (demo vs full) with feature restrictions managed by the `RestrictionManager`.

---

