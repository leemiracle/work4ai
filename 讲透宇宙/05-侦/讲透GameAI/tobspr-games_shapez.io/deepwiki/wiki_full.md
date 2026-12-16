# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gulp/babel.config.js
- gulp/buildutils.js
- gulp/css.js
- gulp/docs.js
- gulp/ftp.js
- gulp/gulpfile.js
- gulp/image-resources.js
- gulp/package.json
- gulp/sounds.js
- gulp/yarn.lock
- package.json
- res_raw/atlas.json
- src/css/animations.scss
- src/js/game/meta_building_registry.js
- src/js/platform/browser/sound.js
- src/js/platform/sound.js
- src/js/translations.js
- yarn.lock

</details>



This guide will help you set up the shapez.io development environment, build and run the game, and understand the basic project structure. It's intended for developers who want to contribute to the codebase or create mods.

For information about specific game systems like the rendering system or game mechanics, please refer to other wiki sections like [Core Systems](#2) or [Game Mechanics](#3).

## Prerequisites

Before you begin, ensure you have installed:

- Node.js (v12 or newer)
- Yarn package manager
- Git
- Java Runtime Environment (needed for texture atlas packing)

## Setting Up the Development Environment

### Cloning the Repository

First, clone the repository from GitHub:

```bash
git clone https://github.com/tobspr-games/shapez.io.git
cd shapez.io
```

### Installing Dependencies

Install the project dependencies:

```bash
yarn install
```

Then install the build system dependencies:

```bash
cd gulp
yarn install
cd ..
```

Sources: [package.json:1-106](), [gulp/package.json:1-124]()

## Building and Running the Game

### Development Workflow

To start local development with hot reloading:

```bash
yarn dev
```

This runs the default Gulp task which:
1. Cleans build folders
2. Builds resources (images, sounds, translations)
3. Compiles CSS and JavaScript
4. Starts a development server at http://localhost:3005

For testing the standalone (desktop) version:

```bash
yarn devStandalone
```

### Key Development Commands

From `package.json`, the primary commands are:

| Command | Description |
|---------|-------------|
| `yarn dev` | Run development server |
| `yarn devStandalone` | Run standalone development build |
| `yarn tslint` | Run TypeScript type checking |
| `yarn lint` | Run ESLint for code linting |
| `yarn prettier-all` | Format code with Prettier |
| `yarn syncTranslations` | Synchronize translation files |

Sources: [package.json:9-23](), [gulp/gulpfile.js:217-236]()

## Build System Architecture

### Build Process Overview

The game is built using Gulp, with the main configuration in `gulp/gulpfile.js`.

#### Build Process Diagram

```mermaid
graph TD
    A["yarn dev"] --> B["gulp default task"]
    B --> C["utils.cleanup"]
    C --> D["build.prepare.dev"]
    
    D --> E1["imgres.buildAtlas"]
    D --> E2["sounds.dev"]
    D --> E3["translations.fullBuild"]
    D --> E4["css.dev"]
    
    E1 --> F1["imgres.atlasToJson"]
    F1 --> G1["imgres.atlas"]
    
    E1 --> F2["imgres.copyImageResources"]
    E1 --> F3["imgres.copyNonImageResources"]
    
    E2 --> G2["sounds.sfx"]
    E2 --> G3["sounds.music"]
    G2 --> H1["sounds.copy"]
    G3 --> H1
    
    G1 --> I["html.<variant>.dev"]
    F2 --> I
    F3 --> I
    H1 --> I
    E3 --> I
    E4 --> I
    
    I --> J["serveHTML()"]
    J --> K["js.<variant>.dev.watch"]
    K --> L["Browser Sync"]
    
    subgraph "Watch for Changes"
        L --"SCSS files"--> E4
        L --"HTML files"--> I
        L --"Translations"--> E3
        L --"Resources"--> E1
    end
```

Sources: [gulp/gulpfile.js:74-206](), [gulp/gulpfile.js:217-236]()

### Build Variants

The project supports multiple build variants for different platforms:

| Variant | Description |
|---------|-------------|
| `web-localhost` | Development version for local testing |
| `web-shapezio` | Production web version |
| `standalone-steam` | Steam desktop version |
| `standalone-steam-demo` | Steam demo version |

Sources: [gulp/gulpfile.js:238-277]()

### Asset Processing

#### Image Resources

Images are processed through several steps:

1. Raw resources from `res_raw/` are packed into an atlas using LibGDX's texture packer
2. The atlas is converted to JSON format
3. Images are optimized (lossy or lossless compression)

```javascript
// From gulp/image-resources.js
gulp.task("imgres.buildAtlas", cb => {
    const config = JSON.stringify("../res_raw/atlas.json");
    const source = JSON.stringify("../res_raw");
    const dest = JSON.stringify("../res_built/atlas");
    
    execute(`java -jar runnable-texturepacker.jar ${source} ${dest} atlas0 ${config}`);
    // ...
});
```

Sources: [gulp/image-resources.js:23-183](), [res_raw/atlas.json:1-22]()

#### Sound Processing

Sound processing is handled in `gulp/sounds.js`:

1. Music files are encoded to MP3 with quality settings
2. Sound effects are combined into a sprite file
3. Processed sounds are copied to the build directory

```javascript
// From gulp/sounds.js
gulp.task("sounds.music", () => {
    return gulp
        .src([path.join(soundsDir, "music", "**", "*.wav"), 
              path.join(soundsDir, "music", "**", "*.mp3")])
        .pipe($.plumber())
        .pipe(
            $.cache(
                $.fluentFfmpeg("mp3", function (cmd) {
                    return cmd
                        .audioBitrate(48)
                        .audioChannels(1)
                        .audioFrequency(22050)
                        .audioCodec("libmp3lame")
                        .audioFilters(["volume=0.15"]);
                })
            )
        )
        .pipe(gulp.dest(path.join(builtSoundsDir, "music")));
});
```

Sources: [gulp/sounds.js:4-130](), [src/js/platform/sound.js:1-294](), [src/js/platform/browser/sound.js:1-209]()

## Project Structure

### Directory Layout

```
shapez.io/
├── gulp/                    # Build system
│   ├── gulpfile.js          # Main build file
│   ├── js.js                # JavaScript processing
│   ├── sounds.js            # Sound processing
│   ├── image-resources.js   # Image processing
│   └── ...
├── res/                     # Static resources
├── res_raw/                 # Raw resources (pre-build)
├── res_built/               # Processed resources
├── src/                     # Source code
│   ├── css/                 # Styling (SCSS)
│   └── js/                  # JavaScript code
│       ├── core/            # Core utilities
│       ├── game/            # Game logic
│       │   ├── buildings/   # Building definitions
│       │   ├── components/  # Entity components
│       │   ├── systems/     # Game systems
│       │   └── ...
│       ├── platform/        # Platform-specific code
│       └── application.js   # Main entry point
└── package.json             # Project metadata
```

### Code Architecture

#### Application Structure Diagram

```mermaid
graph TD
    A["Application"] -->|initializes| B["StateManager"]
    A -->|initializes| C["SavegameManager"]
    A -->|initializes| D["BackgroundResourcesLoader"]
    A -->|initializes| E["KeyActionMapper"]
    A -->|initializes| F["ApplicationSettings"]
    A -->|creates| G["GameRoot"]
    
    B -->|manages| H["PreloadState"]
    B -->|manages| I["MainMenuState"]
    B -->|manages| J["InGameState"]
    
    J -->|creates| G
    
    G -->|contains| K["EntityManager"]
    G -->|contains| L["Systems"]
    G -->|contains| M["Map"]
    G -->|contains| N["HUD"]
    G -->|contains| O["Camera"]
    
    K -->|manages| P["Entities"]
    
    L -->|includes| Q1["BeltSystem"]
    L -->|includes| Q2["ItemProcessorSystem"]
    L -->|includes| Q3["MinerSystem"]
    
    N -->|contains| R["BuildingPlacer"]
    
    R -->|uses| S["MetaBuildingRegistry"]
    S -->|contains| T["MetaBuildings"]
```

Sources: [src/js/game/meta_building_registry.js:1-135]()

### Key System Components

#### Building Registry

Buildings are defined in separate classes and registered in `src/js/game/meta_building_registry.js`:

```javascript
export function initMetaBuildingRegistry() {
    const buildings = [
        MetaBalancerBuilding,
        MetaMinerBuilding,
        MetaCutterBuilding,
        MetaRotaterBuilding,
        MetaStackerBuilding,
        // ... more buildings
    ];

    buildings.forEach(registerBuildingVariants);
    // ...
}
```

The `MetaBuildingRegistry` handles:
- Registration of building types
- Building variants and rotations
- Building sprites and placement logic

Sources: [src/js/game/meta_building_registry.js:42-133]()

#### Sound System

The sound system in shapez.io:
- Handles both UI and in-game sounds
- Manages background music
- Implements 3D positional audio for game sounds
- Adapts to different platforms (browser vs standalone)

```javascript
// From src/js/platform/sound.js
export class SoundInterface {
    constructor(app, soundClass, musicClass) {
        /** @type {Application} */
        this.app = app;

        this.soundClass = soundClass;
        this.musicClass = musicClass;

        /** @type {Object<string, SoundInstanceInterface>} */
        this.sounds = newEmptyMap();

        /** @type {Object<string, MusicInstanceInterface>} */
        this.music = newEmptyMap();
        // ...
    }
    
    // Methods for playing sounds, music, etc.
}
```

Sources: [src/js/platform/sound.js:13-294](), [src/js/platform/browser/sound.js:1-209]()

## Getting Started with Development

Now that you understand the build system and project structure, here are some good first steps:

1. Run the development server with `yarn dev` and explore the game
2. Look at the main game entry point in `src/js/application.js`
3. Explore the building system in `src/js/game/buildings/`
4. Check how game systems work in `src/js/game/systems/`

### Common Development Tasks

| Task | Command |
|------|---------|
| Modify a building | Edit files in `src/js/game/buildings/` |
| Add new sounds | Place files in `res_raw/sounds/` and modify `src/js/platform/sound.js` |
| Change UI styling | Edit files in `src/css/` |
| Add translations | Update files in `translations/` folder |

## Next Steps

For more detailed information about specific systems, check these wiki pages:

- [Game Structure](#1.2) for more on application architecture
- [Building System](#3.1) for details on buildings and placement
- [Shape Processing](#3.3) for understanding shape mechanics
- [Rendering System](#5) for graphics details

Sources: [package.json:1-106](), [gulp/gulpfile.js:1-317]()

# antml/max_thinking_length

---

# Page: Game Structure

# Game Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- res/ui/vignette-strong.lossless.png
- src/js/application.js
- src/js/core/game_state.js
- src/js/core/restriction_manager.js
- src/js/core/utils.js
- src/js/game/hud/parts/settings_menu.js
- src/js/platform/ad_provider.js
- src/js/platform/ad_providers/crazygames.js
- src/js/platform/ad_providers/gamedistribution.js
- src/js/platform/browser/wrapper.js
- src/js/savegame/savegame.js
- src/js/savegame/savegame_interface_registry.js
- src/js/savegame/savegame_manager.js
- src/js/savegame/savegame_serializer.js
- src/js/savegame/savegame_typedefs.js
- src/js/savegame/schemas/1001.js
- src/js/states/ingame.js
- src/js/states/preload.js

</details>



This page provides an overview of the core architecture of shapez.io, focusing on how the game application is structured, initialized, and how the game loop operates. It covers the main components that comprise the game's foundation, including the state system, application startup sequence, and core game flow.

For details on specific game mechanics like building placement or shape processing, see [Game Mechanics](#3). For information about the save/load system, see [Save/Load System](#2.2).

## Application Architecture

At the highest level, shapez.io is built around the `Application` class, which serves as the entry point and core orchestrator for the game. This class initializes all subsystems, manages the game states, and handles the main game loop.

```mermaid
flowchart TB
    subgraph "Application Structure"
        Application["Application"]
        StateManager["StateManager"]
        SavegameManager["SavegameManager"]
        BackgroundLoader["BackgroundResourcesLoader"]
        InputMgr["InputDistributor"]
        Settings["ApplicationSettings"]
        PlatformWrapper["PlatformWrapper"]
        Sound["Sound"]
        Analytics["Analytics"]
        Ticker["AnimationFrame (Ticker)"]
        Storage["Storage"]
        RestrictMgr["RestrictionManager"]

        Application --> StateManager
        Application --> SavegameManager
        Application --> BackgroundLoader
        Application --> InputMgr
        Application --> Settings
        Application --> PlatformWrapper
        Application --> Sound
        Application --> Analytics
        Application --> Ticker
        Application --> Storage
        Application --> RestrictMgr
    end
```

Sources: [src/js/application.js:69-175](), [src/js/application.js:180-195]()

### Application Initialization

When the game starts, the `Application.boot()` method is called, which initializes all core systems in the following sequence:

1. Set up platform-dependent instances (storage, sound, etc.)
2. Create core managers (state, savegame, input, etc.)
3. Register all game states
4. Register event listeners for user interaction
5. Enter the initial state (typically `PreloadState`)
6. Start the game loop with the ticker

```mermaid
sequenceDiagram
    participant Main as "Entry Point"
    participant App as "Application"
    participant Platform as "PlatformWrapper"
    participant States as "StateManager"
    participant Resources as "BackgroundResourcesLoader"
    
    Main->>App: boot()
    App->>App: initPlatformDependentInstances()
    App->>Platform: initialize()
    App->>App: registerStates()
    App->>App: registerEventListeners()
    App->>States: moveToState("PreloadState")
    App->>App: ticker.start()
```

Sources: [src/js/application.js:70-174]()

### Platform Abstraction

The game uses platform wrappers to abstract platform-specific functionality, allowing it to run on multiple platforms (standalone, browser, etc.). The `PlatformWrapperInterface` is implemented by platform-specific classes like `PlatformWrapperImplBrowser` and `PlatformWrapperImplElectron`.

```mermaid
classDiagram
    class PlatformWrapperInterface {
        +initialize()
        +getSupportsFullscreen()
        +getSupportsRestart()
        +openExternalLink(url)
        +getId()
    }
    
    PlatformWrapperInterface <|-- PlatformWrapperImplBrowser
    PlatformWrapperInterface <|-- PlatformWrapperImplElectron
    
    class PlatformWrapperImplBrowser {
        +detectStorageImplementation()
        +initializeAdProvider()
        +detectAdblock()
    }
    
    class PlatformWrapperImplElectron {
        +exitApp()
    }
```

Sources: [src/js/platform/browser/wrapper.js:17-211]()

## State System

shapez.io uses a state-based architecture to manage different screens and modes of the game. The `GameState` class serves as the base for all game states, and the `StateManager` handles transitions between states.

### State Architecture

```mermaid
classDiagram
    class GameState {
        +key: string
        +onEnter(payload)
        +onLeave()
        +onRender(dt)
        +onBackgroundTick(dt)
        +getInnerHTML()
        +getHasFadeIn()
        +getHasFadeOut()
    }
    
    GameState <|-- PreloadState
    GameState <|-- MainMenuState
    GameState <|-- InGameState
    GameState <|-- SettingsState
    
    class StateManager {
        +states: Map
        +currentState: GameState
        +register(stateClass)
        +moveToState(stateId, payload)
    }
    
    StateManager --> GameState: manages
```

Sources: [src/js/core/game_state.js:19-348](), [src/js/application.js:200-220]()

### State Lifecycle

Each state has a defined lifecycle with methods that are called at specific points:

1. `onEnter(payload)` - Called when entering the state
2. `onLeave()` - Called when leaving the state
3. `onRender(dt)` - Called on each frame when the state is active
4. `onBackgroundTick(dt)` - Called when the game is not actively rendering (e.g., when in background)
5. `onAppPause()` - Called when the application is paused
6. `onAppResume()` - Called when the application resumes from being paused

```mermaid
stateDiagram-v2
    [*] --> Inactive: StateManager.register()
    Inactive --> Entering: moveToState()
    Entering --> Active: onEnter()
    Active --> Leaving: moveToState() to another state
    Leaving --> Inactive: onLeave()
    Active --> Paused: onAppPause()
    Paused --> Active: onAppResume()
```

Sources: [src/js/core/game_state.js:122-166]()

### Main Game States

The main states in shapez.io include:

1. **PreloadState**: Loads resources and initializes the game
2. **MainMenuState**: The main menu screen
3. **InGameState**: The actual gameplay state
4. **SettingsState**: Configuration screen
5. Various other utility states

```mermaid
flowchart LR
    PreloadState --> MainMenuState
    MainMenuState --> InGameState
    MainMenuState --> SettingsState
    InGameState --> SettingsState
    SettingsState --> InGameState
    SettingsState --> MainMenuState
    InGameState --> MainMenuState
```

Sources: [src/js/application.js:201-215](), [src/js/states/preload.js:16-390]()

## Game Initialization Sequence

The game uses a multi-stage initialization process to load resources, initialize systems, and set up the game world.

### Preload State

The `PreloadState` is responsible for loading resources and initializing core systems before the main game starts:

```mermaid
sequenceDiagram
    participant PS as "PreloadState"
    participant App as "Application"
    participant Storage as "Storage"
    participant Settings as "ApplicationSettings"
    participant Resources as "BackgroundResourcesLoader"
    
    PS->>PS: onEnter()
    PS->>PS: startLoading()
    PS->>PS: setStatus("Booting")
    PS->>App: platformWrapper.initialize()
    PS->>Storage: initialize()
    PS->>PS: setStatus("Initializing libraries")
    PS->>App: analytics.initialize()
    PS->>PS: setStatus("Initializing settings")
    PS->>Settings: initialize()
    PS->>PS: setStatus("Initializing language")
    PS->>PS: setStatus("Initializing sounds")
    PS->>App: sound.initialize()
    PS->>PS: setStatus("Initializing savegames")
    PS->>App: savegameMgr.initialize()
    PS->>PS: setStatus("Downloading resources")
    PS->>Resources: getMainMenuPromise()
    PS->>PS: setStatus("Launching")
    PS->>App: moveToState("MainMenuState")
```

Sources: [src/js/states/preload.js:96-288]()

### In-Game State Initialization

When entering the game, the `InGameState` goes through several stages to set up the game environment:

```mermaid
flowchart TD
    s3["s3_createCore: Create Game Core"] --> s4A["s4_A_initEmptyGame: New Game"]
    s3 --> s4B["s4_B_resumeGame: Load Existing Game"]
    s4A --> s5["s5_firstUpdate: Initial Logic Update"]
    s4B --> s5
    s5 --> s6["s6_postLoadHook: System Initialization"]
    s6 --> s7["s7_warmup: Optimization Period"]
    s7 --> s10["s10_gameRunning: Active Gameplay"]
```

Sources: [src/js/states/ingame.js:18-32](), [src/js/states/ingame.js:232-362]()

## Game Loop

The game loop is managed by the `AnimationFrame` class (referred to as "ticker") and is responsible for updating and rendering the game at appropriate intervals.

### Game Loop Architecture

```mermaid
flowchart TB
    Ticker["AnimationFrame (Ticker)"]
    App["Application"]
    State["Current GameState"]
    GameRoot["GameRoot"]
    
    Ticker -- "frameEmitted signal" --> App
    App -- "onFrameEmitted(dt)" --> State
    State -- "onRender(dt)" --> GameRoot
    GameRoot -- "update(dt)" --> Systems
    GameRoot -- "draw()" --> Renderer
    
    Ticker -- "bgFrameEmitted signal" --> App
    App -- "onBackgroundFrame(dt)" --> State
    State -- "onBackgroundTick(dt)" --> GameRoot
```

Sources: [src/js/application.js:368-404](), [src/js/states/ingame.js:430-466]()

### Update Cycle

The game loop consists of the following steps:

1. **Ticker Emit Frame**: The `AnimationFrame` class emits a frame event with a delta time
2. **Application Process**: The `Application.onFrameEmitted()` method is called
3. **State Update**: The current state's `onRender()` method is called
4. **Game Logic Update**: If in-game, the game's logic is updated
5. **Rendering**: The game scene is rendered

When the application is not visible (in background, tab unfocused), the background tick cycle is used instead:

1. **Ticker Emit Background Frame**: The `AnimationFrame` class emits a background frame event
2. **Application Process**: The `Application.onBackgroundFrame()` method is called
3. **State Background Update**: The current state's `onBackgroundTick()` method is called

Sources: [src/js/application.js:371-404](), [src/js/application.js:291-317]()

## Restriction Manager

The `RestrictionManager` handles feature limitations based on the game version (full, demo, etc.). It controls which features are available to the player.

```mermaid
classDiagram
    class RestrictionManager {
        +isLimitedVersion()
        +getIsStandaloneMarketingActive()
        +getIsExportingScreenshotsPossible()
        +getMaximumWaypoints()
        +getHasUnlimitedSavegames()
        +getHasExtendedSettings()
        +getHasExtendedUpgrades()
        +getHasExtendedLevelsAndFreeplay()
    }
    
    Application --> RestrictionManager: uses
    GameRoot --> RestrictionManager: checks feature availability
```

Sources: [src/js/core/restriction_manager.js:8-134]()

## Saving and Loading

shapez.io uses a structured system for saving and loading games. The `SavegameManager` is responsible for managing savegames, while individual `Savegame` instances handle the data for specific saves.

```mermaid
classDiagram
    class SavegameManager {
        +getSavegamesMetaData()
        +getSavegameById(id)
        +createNewSavegame()
        +deleteSavegame(game)
        +importSavegame(data)
    }
    
    class Savegame {
        +getCurrentDump()
        +hasGameDump()
        +updateData(root)
        +writeSavegameAndMetadata()
    }
    
    class SavegameSerializer {
        +generateDumpFromGameRoot(root)
        +deserialize(savegame, root)
    }
    
    Application --> SavegameManager
    SavegameManager --> Savegame: creates/manages
    Savegame --> SavegameSerializer: uses
    SavegameSerializer --> GameRoot: serializes/deserializes
```

Sources: [src/js/savegame/savegame_manager.js:21-237](), [src/js/savegame/savegame.js:32-328](), [src/js/savegame/savegame_serializer.js:20-162]()

For more detailed information about the save/load system, including serialization formats and migration paths, see the [Save/Load System](#2.2) page.

## Game Settings

Game settings are managed by the `ApplicationSettings` class and stored in persistent storage. Settings affect various aspects of the game, from graphics quality to keybindings.

The settings system is also responsible for handling language selection and user preferences. When running in a limited version, some settings may be unavailable.

```mermaid
flowchart LR
    Application --> Settings["ApplicationSettings"]
    Settings -- "read/write" --> Storage["Storage Interface"]
    Settings --> PlatformWrapper["PlatformWrapper"]
    Settings --> Sound["Sound Interface"]
    HUD --> Settings
```

Sources: [src/js/states/preload.js:147-170](), [src/js/game/hud/parts/settings_menu.js:10-131]()

For a more comprehensive coverage of the settings system, see [Settings and Configuration](#2.3).

---

# Page: Core Systems

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/css/ingame_hud/keybindings_overlay.scss
- src/css/ingame_hud/pinned_shapes.scss
- src/css/ingame_hud/shop.scss
- src/js/core/restriction_manager.js
- src/js/core/utils.js
- src/js/game/camera.js
- src/js/game/hud/hud.js
- src/js/game/hud/parts/buildings_toolbar.js
- src/js/game/hud/parts/keybinding_overlay.js
- src/js/game/hud/parts/mass_selector.js
- src/js/game/hud/parts/pinned_shapes.js
- src/js/game/hud/parts/shop.js
- src/js/game/key_action_mapper.js
- src/js/savegame/savegame.js
- src/js/savegame/savegame_interface_registry.js
- src/js/savegame/savegame_manager.js
- src/js/savegame/savegame_serializer.js
- src/js/savegame/savegame_typedefs.js
- src/js/savegame/schemas/1001.js

</details>



The Core Systems in shapez.io provide the foundational infrastructure that powers the game's basic operations. This document explains the technical implementation of these essential systems for developers working with the codebase. Core Systems handle fundamental operations like camera movement, input processing, data persistence, and configuration management.

For information about gameplay mechanics, see [Game Mechanics](#3), and for user interface details, see [User Interface](#4).

## Camera System

The Camera System manages the player's view of the game world, handling panning, zooming, and transformations between screen and world coordinates.

### Camera Architecture

```mermaid
graph TD
    Camera["Camera Class"]
    GameRoot["GameRoot"]
    UserInput["Input Handling"]
    Viewport["Viewport Management"]
    Transform["Coordinate Transformation"]
    
    GameRoot -->|"contains"| Camera
    Camera -->|"manages"| UserInput
    Camera -->|"controls"| Viewport
    Camera -->|"provides"| Transform
    
    subgraph "Camera Methods"
        ScreenToWorld["screenToWorld()"]
        WorldToScreen["worldToScreen()"]
        TransformCtx["transform()"]
        Update["update()"]
    end
    
    subgraph "Input Handlers"
        MouseDown["onMouseDown()"]
        MouseMove["onMouseMove()"]
        TouchStart["onTouchStart()"]
        KeyboardNav["bindKeys()"]
    end
    
    Camera --- ScreenToWorld
    Camera --- WorldToScreen
    Camera --- TransformCtx
    Camera --- Update
    
    UserInput --- MouseDown
    UserInput --- MouseMove
    UserInput --- TouchStart
    UserInput --- KeyboardNav
```

Sources: [src/js/game/camera.js:33-1039](). [src/js/core/utils.js:348-350]().

### Camera Initialization

The Camera is initialized with a reference to the GameRoot and maintains several important properties:

- `zoomLevel`: Controls the current view scale
- `center`: Vector position of the camera's center in world coordinates
- `currentShake`: Controls screen shake effects
- `desiredCenter`/`desiredZoom`: Target positions for automated camera movement

The Camera's state includes tracking whether the user is currently interacting with it through the `currentlyMoving` and `currentlyPinching` flags.

```javascript
constructor(root) {
    // Initialize the camera with its parent game root
    this.root = root;
    
    // Set initial zoom level
    this.zoomLevel = this.findInitialZoom();
    
    // Set initial center position
    this.center = new Vector(0, 0);
    
    // Initialize event handlers
    this.internalInitEvents();
    
    // Bind keyboard controls
    this.bindKeys();
}
```

Sources: [src/js/game/camera.js:34-101]().

### Viewport and Coordinate Transformation

The Camera provides essential methods for calculating viewport dimensions and converting between screen and world coordinates:

- `getViewportWidth()`/`getViewportHeight()`: Size of the visible area
- `getVisibleRect()`: Rectangle representing the visible area
- `screenToWorld(vector)`: Converts screen coordinates to world coordinates
- `worldToScreen(vector)`: Converts world coordinates to screen coordinates
- `transform(context)`: Applies camera transformation to a canvas context for rendering

```javascript
// Converts from screen to world space
screenToWorld(screen) {
    const centerSpace = screen.subScalars(this.root.gameWidth / 2, this.root.gameHeight / 2);
    return centerSpace.divideScalar(this.zoomLevel).add(this.center);
}

// Converts from world to screen space
worldToScreen(world) {
    const screenSpace = world.sub(this.center).multiplyScalar(this.zoomLevel);
    return screenSpace.addScalars(this.root.gameWidth / 2, this.root.gameHeight / 2);
}
```

Sources: [src/js/game/camera.js:374-387](), [src/js/game/camera.js:245-296]().

### Camera Movement and Interaction

The Camera handles several types of user input for navigation:

1. **Mouse/Touch Interaction**: Drag to pan the view, mouse wheel or pinch to zoom
2. **Keyboard Control**: Arrow keys for movement, plus/minus for zoom
3. **Programmatic Control**: Methods like `setDesiredCenter()` and `setDesiredZoom()`

The camera uses inertia and smoothing for natural-feeling movement, implemented in the various `internalUpdate*` methods.

Sources: [src/js/game/camera.js:425-539](), [src/js/game/camera.js:784-1037]().

## Input and Key Mapping System

The Key Mapping System provides a framework to handle keyboard and mouse inputs, map them to game actions, and display appropriate UI hints.

### Key Action Mapper Architecture

```mermaid
graph TD
    KAM["KeyActionMapper"]
    IR["InputReceiver"]
    KB["Keybinding"]
    KM["KEYMAPPINGS"]
    UI["UI Elements"]
    
    KAM -->|"uses"| IR
    KAM -->|"creates"| KB
    KM -->|"defines"| KAM
    KB -->|"rendered in"| UI
    
    subgraph "Input Flow"
        KeyEvent["Key Event"]
        Mapping["Find Mapping"]
        Signal["Dispatch Signal"]
        Action["Execute Action"]
    end
    
    KeyEvent -->|"received by"| IR
    IR -->|"forwards to"| KAM
    KAM -->|"performs"| Mapping
    Mapping -->|"triggers"| Signal
    Signal -->|"causes"| Action
    
    subgraph "Key Categories"
        Navigation["navigation"]
        Buildings["buildings"]
        Placement["placement"]
        MassSelect["massSelect"]
    end
    
    KM --- Navigation
    KM --- Buildings
    KM --- Placement
    KM --- MassSelect
```

Sources: [src/js/game/key_action_mapper.js:411-567](), [src/js/game/key_action_mapper.js:51-157]().

### Keybinding Definition System

The key mapping system centers around the `KEYMAPPINGS` constant, which defines all available key bindings organized by category:

| Category | Purpose | Examples |
|----------|---------|----------|
| `general` | Common actions | `confirm`, `back` |
| `navigation` | Map movement | `mapMoveUp`, `mapZoomIn` |
| `buildings` | Building selection | `belt`, `cutter`, `painter` |
| `placement` | Building placement | `rotateWhilePlacing`, `cycleBuildingVariants` |
| `massSelect` | Selection tools | `massSelectCopy`, `pasteLastBlueprint` |

Each keybinding is defined with a keycode and optional properties like `repeated` for continuous activation or `builtin` for system bindings.

Sources: [src/js/game/key_action_mapper.js:51-157]().

### Keybinding Class

The `Keybinding` class represents a single key binding with:

- A keycode that triggers the binding
- A signal that's dispatched when activated
- Properties for handling repeated activation and modifier keys
- Methods to check if the binding is currently pressed
- UI helper methods like `appendLabelToElement()` and `getKeyCodeString()`

```javascript
class Keybinding {
    constructor(keyMapper, app, { keyCode, builtin = false, repeated = false, modifiers = {} }) {
        this.keyMapper = keyMapper;
        this.app = app;
        this.keyCode = keyCode;
        this.builtin = builtin;
        this.repeated = repeated;
        this.modifiers = modifiers;
        this.signal = new Signal();
    }
    
    // Check if binding is currently pressed
    get pressed() {
        if (this.app.inputMgr.keysDown.has(this.keyCode)) {
            const reciever = this.keyMapper.inputReceiver;
            return this.app.inputMgr.getTopReciever() === reciever;
        }
        return false;
    }
}
```

Sources: [src/js/game/key_action_mapper.js:324-409]().

### UI Integration

The keybinding system integrates with the UI through several components:

1. `HUDKeybindingOverlay`: Shows contextual keybindings based on current game state
2. `HUDShop` and other dialog components: Use keybindings for navigation and closing
3. Helper methods that display keybindings in tooltips and buttons

This system ensures that players always have access to appropriate key hints based on context.

Sources: [src/js/game/hud/parts/keybinding_overlay.js:31-339]().

## Savegame System

The Savegame System handles saving and loading game state, managing savegame files, and ensuring compatibility between versions.

### Savegame Architecture

```mermaid
graph TD
    SGM["SavegameManager"]
    SG["Savegame"]
    SGS["SavegameSerializer"]
    SGI["SavegameInterface"]
    Storage["File Storage"]
    
    SGM -->|"manages"| SG
    SG -->|"uses"| SGS
    SGS -->|"uses"| SGI
    SG <-->|"reads/writes"| Storage
    
    subgraph "SavegameData Structure"
        Metadata["Metadata"]
        GameDump["Game Dump"]
        Stats["Statistics"]
        Mods["Mods List"]
    end
    
    SG -->|"contains"| Metadata
    SG -->|"contains"| GameDump
    SG -->|"contains"| Stats
    SG -->|"contains"| Mods
    
    subgraph "Save Process"
        Serialize["updateData()"]
        Verify["verify()"]
        Write["writeAsync()"]
    end
    
    subgraph "Load Process"
        Read["readAsync()"]
        Migrate["migrate()"]
        Deserialize["deserialize()"]
    end
    
    SGS -->|"performs"| Serialize
    Serialize --> Verify
    Verify --> Write
    
    Storage -->|"provides data to"| Read
    Read --> Migrate
    Migrate --> Deserialize
```

Sources: [src/js/savegame/savegame_manager.js:21-237](), [src/js/savegame/savegame.js:31-328](), [src/js/savegame/savegame_serializer.js:20-162]().

### SavegameManager

The `SavegameManager` class is responsible for:

- Maintaining a list of available savegames
- Creating new savegames
- Deleting savegames
- Importing/exporting savegames
- Managing savegame metadata

It handles the high-level operations while delegating the actual saving/loading to individual `Savegame` instances.

```javascript
// Creating a new savegame
createNewSavegame() {
    const id = this.generateInternalId();
    
    const metaData = {
        lastUpdate: Date.now(),
        version: Savegame.getCurrentVersion(),
        internalId: id,
    };
    
    this.currentData.savegames.push(metaData);
    this.updateAfterSavegamesChanged();
    
    return new Savegame(this.app, {
        internalId: id,
        metaDataRef: metaData,
    });
}
```

Sources: [src/js/savegame/savegame_manager.js:139-158]().

### Savegame Class

The `Savegame` class represents a single savegame file and handles:

- Reading and writing the savegame file
- Storing and updating game state data
- Version management and migration
- Savegame validation

Each savegame contains:
- A unique internal ID
- Metadata about the save (last update time, version, level)
- The serialized game data (entities, belts, goals, etc.)
- Statistics and other game state information

Sources: [src/js/savegame/savegame.js:31-328]().

### Serialization Process

The `SavegameSerializer` handles the conversion between live game state and serialized data:

1. `generateDumpFromGameRoot()`: Captures the current game state
2. `deserialize()`: Applies saved data back to a game
3. `verifyLogicalErrors()`: Validates savegame data integrity

During serialization, all major game systems are asked to serialize their state:
- Entities and components
- Belt paths
- Hub goals and progression
- Camera position
- Map state
- Pinned shapes and waypoints

Sources: [src/js/savegame/savegame_serializer.js:20-162]().

### Version Management

The savegame system uses a versioning system to handle changes in the save format:

- Each savegame has a version number (e.g., 1010)
- When loading an older version, migration functions update it to the current format
- Migration functions handle specific changes between consecutive versions
- The appropriate `SavegameInterface` for each version handles the specifics of reading that version

```javascript
// Example migration function
static migrate1000to1001(data) {
    logger.log("Migrating 1000 to 1001");
    const dump = data.dump;
    
    // Add new fields
    dump.pinnedShapes = { shapes: [] };
    dump.waypoints = { /* ... */ };
    
    // Update entity components
    const entities = dump.entities;
    for (let i = 0; i < entities.length; ++i) {
        const entity = entities[i];
        // Migration logic for entities
    }
}
```

Sources: [src/js/savegame/savegame.js:112-171](), [src/js/savegame/schemas/1001.js:21-86](), [src/js/savegame/savegame_interface_registry.js:16-28]().

## HUD and User Interaction

The game's HUD (Heads-Up Display) system ties together the core systems to create the user experience.

### HUD Architecture

```mermaid
graph TD
    GameHUD["GameHUD"]
    Parts["HUD Parts"]
    Camera["Camera"]
    KeyMapper["KeyActionMapper"]
    InputSys["Input System"]
    
    GameHUD -->|"contains"| Parts
    GameHUD -->|"uses"| Camera
    GameHUD -->|"uses"| KeyMapper
    KeyMapper -->|"processes"| InputSys
    
    subgraph "Core HUD Parts"
        BuildingPlacer["BuildingPlacer"]
        BuildingsToolbar["BuildingsToolbar"]
        PinnedShapes["PinnedShapes"]
        Shop["Shop"]
        KeybindingOverlay["KeybindingOverlay"]
        MassSelector["MassSelector"]
    end
    
    Parts --> BuildingPlacer
    Parts --> BuildingsToolbar
    Parts --> PinnedShapes
    Parts --> Shop
    Parts --> KeybindingOverlay
    Parts --> MassSelector
```

Sources: [src/js/game/hud/hud.js:24-237]().

### HUD Components and Signals

The HUD system uses a component-based architecture with signals to communicate:

1. The `GameHUD` class contains multiple "HUD parts"
2. Each part handles a specific aspect of the UI (toolbar, building placer, etc.)
3. Parts communicate via signals defined in the HUD
4. Parts can pause the game when needed or block other interactions

```javascript
// HUD signals for communication between parts
this.signals = {
    buildingSelectedForPlacement: new Signal(),
    selectedPlacementBuildingChanged: new Signal(),
    shapePinRequested: new Signal(),
    shapeUnpinRequested: new Signal(),
    notification: new Signal(),
    buildingsSelectedForCopy: new Signal(),
    pasteBlueprintRequested: new Signal(),
    viewShapeDetailsRequested: new Signal(),
    unlockNotificationFinished: new Signal(),
};
```

Sources: [src/js/game/hud/hud.js:36-46]().

### HUD and Camera Interaction

The HUD interacts closely with the Camera:

- The camera provides screen-to-world and world-to-screen coordinate conversions for UI elements
- The HUD's building placer uses these conversions to place buildings in the world
- The mass selector uses the camera to define selection areas
- The HUD checks the camera state (e.g., `isMapOverlayActive()`) to determine what to display

Sources: [src/js/game/hud/parts/mass_selector.js:254-285]().

### HUD and Key Mapping Integration

The HUD integrates with the key mapping system to:

1. Display contextual keybindings in the `KeybindingOverlay`
2. Respond to key presses for actions like shop opening/closing
3. Allow building selection via keyboard shortcuts
4. Process complex interactions like mass selection and building rotation

Sources: [src/js/game/hud/parts/keybinding_overlay.js:31-339](), [src/js/game/hud/parts/shop.js:198-203]().

## Restriction Management

The `RestrictionManager` controls feature availability based on the game version:

```mermaid
graph TD
    RM["RestrictionManager"]
    GameMode["Game Mode"]
    Features["Game Features"]
    
    RM -->|"controls"| Features
    GameMode -->|"depends on"| RM
    
    subgraph "Restriction Checks"
        CheckVersion["isLimitedVersion()"]
        CheckUnlimited["getHasUnlimitedSavegames()"]
        CheckSettings["getHasExtendedSettings()"]
        CheckUpgrades["getHasExtendedUpgrades()"]
        CheckLevels["getHasExtendedLevelsAndFreeplay()"]
    end
    
    RM --- CheckVersion
    CheckVersion --> CheckUnlimited
    CheckVersion --> CheckSettings
    CheckVersion --> CheckUpgrades
    CheckVersion --> CheckLevels
```

The restriction manager:
- Determines if the game is running as a limited/demo version
- Controls access to extended features
- Manages limitations on features like maximum waypoints or savegames
- Enables or disables marketing of the full version

Sources: [src/js/core/restriction_manager.js:8-134]().

## Summary

The Core Systems of shapez.io provide the foundation for all other game functionality. They handle essential operations like camera control, input processing, data persistence, and user interface management. Understanding these systems is crucial for working with the codebase effectively, as they touch virtually every aspect of the game's operation.

The component-based architecture with signal-based communication allows for flexible, modular code that can be easily extended. The careful attention to versioning and migration in the savegame system ensures compatibility as the game evolves.

---

# Page: Camera & Input System

# Camera & Input System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- mod_examples/smooth_zooming.js
- src/css/ingame_hud/keybindings_overlay.scss
- src/js/core/buffer_maintainer.js
- src/js/core/buffer_utils.js
- src/js/core/dpi_manager.js
- src/js/game/camera.js
- src/js/game/hud/parts/buildings_toolbar.js
- src/js/game/hud/parts/keybinding_overlay.js
- src/js/game/hud/parts/mass_selector.js
- src/js/game/hud/parts/wires_overlay.js
- src/js/game/key_action_mapper.js
- src/js/game/map_chunk_view.js
- src/js/game/map_view.js
- src/js/game/themes/dark.json
- src/js/game/themes/light.json

</details>



This document details the camera and input handling system in shapez.io. It covers how the game manages the player's viewport, processes user input for navigation, and handles coordinate transformations between screen space and world space.

For information about the rendering system that uses the camera for drawing, see [Rendering System](#5).

## 1. Overview

The Camera & Input System provides the following core functionality:

- Viewport management and coordinate transformations
- Processing of mouse, touch, and keyboard inputs
- Camera movement including panning, zooming, and transitions
- Screen shake effects and animation
- Handling of input events with a signal-based system

This system bridges user interactions with the game world, determining what the player sees and how they navigate through the factory.

```mermaid
flowchart TB
    subgraph "Input Layer"
        Mouse["Mouse Events"]
        Touch["Touch Events"]
        Keyboard["Keyboard Events"]
    end
    
    subgraph "Camera System"
        Camera["Camera Class"]
        KeyMapper["KeyActionMapper"]
        InputHandlers["Input Handlers"]
        Transformations["Coordinate Transformations"]
    end
    
    subgraph "Game Systems"
        MapView["Map View"]
        BuildingPlacer["Building Placer"]
        MassSelector["Mass Selector"]
    end
    
    Mouse --> InputHandlers
    Touch --> InputHandlers
    Keyboard --> KeyMapper
    
    InputHandlers --> Camera
    KeyMapper --> Camera
    
    Camera --> Transformations
    Camera --> MapView
    Transformations <--> BuildingPlacer
    Transformations <--> MassSelector
```

Sources: [src/js/game/camera.js:33-1039](), [src/js/game/key_action_mapper.js:11-567]()

## 2. Camera Class

The `Camera` class is the central component that manages the viewport and handles user interaction.

### 2.1 Core Properties

- `center`: Vector representing the center point of the camera in world space
- `zoomLevel`: Current zoom level (higher value = more zoomed in)
- `currentShake`: Vector for screen shake effect
- `currentPan`: Current panning velocity
- `desiredCenter`: Target position for automatic camera movement
- `desiredZoom`: Target zoom level for automatic zooming

```mermaid
classDiagram
    class Camera {
        +Vector center
        +number zoomLevel
        +Vector currentShake
        +Vector currentPan
        +Vector desiredPan
        +Vector desiredCenter
        +number desiredZoom
        +Vector touchPostMoveVelocity
        +boolean currentlyMoving
        +boolean currentlyPinching
        +Signal userInteraction
        +screenToWorld()
        +worldToScreen()
        +getVisibleRect()
        +update()
    }
```

Sources: [src/js/game/camera.js:33-102]()

### 2.2 Coordinate Transformation

The camera provides methods to convert between screen and world coordinates:

- `screenToWorld(screen)`: Converts screen coordinates to world coordinates
- `worldToScreen(world)`: Converts world coordinates to screen coordinates
- `getVisibleRect()`: Returns a Rectangle object representing the visible area in world space

```mermaid
flowchart LR
    ScreenSpace["Screen Space\n(pixels)"]
    WorldSpace["World Space\n(game units)"]
    
    ScreenSpace -- "screenToWorld()" --> WorldSpace
    WorldSpace -- "worldToScreen()" --> ScreenSpace
    
    WorldSpace -- "getVisibleRect()" --> VisibleArea["Visible Rectangle"]
    VisibleArea -- "used by" --> Culling["Entity Culling"]
```

Sources: [src/js/game/camera.js:370-397]()

## 3. Input Handling

### 3.1 Mouse Input

Mouse events are captured through event listeners and processed by these methods:

- `onMouseDown`: Starts camera movement or delegates to other handlers
- `onMouseMove`: Updates camera position during dragging
- `onMouseUp`: Finalizes interactions and may apply momentum
- `onMouseWheel`: Controls zooming in and out

Sources: [src/js/game/camera.js:440-539]()

### 3.2 Touch Input

Touch events are handled similarly to mouse events, with additional support for multi-touch gestures:

- `onTouchStart`: Handles start of touch interaction
- `onTouchMove`: Updates camera during touch movement
- `onTouchEnd`: Finalizes touch interaction
- Pinch gesture support for zooming (using multiple touch points)

Sources: [src/js/game/camera.js:544-673]()

### 3.3 Keyboard Input

Keyboard navigation is handled through the `KeyActionMapper` which binds key codes to actions:

- WASD or arrow keys for camera movement
- Plus/Minus for zooming in/out
- Space for centering the map
- Shift for faster movement

```mermaid
flowchart TD
    KeyMapper["KeyActionMapper"]
    KeyBindings["KEYMAPPINGS"]
    Camera["Camera"]
    
    KeyBindings -- "defines" --> NavBindings["Navigation Bindings"]
    NavBindings -- "registered with" --> KeyMapper
    KeyMapper -- "bindKeys()" --> Camera
    
    subgraph "Navigation Bindings"
        direction["mapMoveUp/Down/Left/Right"]
        zoom["mapZoomIn/Out"]
        center["centerMap"]
        faster["mapMoveFaster"]
    end
```

Sources: [src/js/game/camera.js:348-367](), [src/js/game/key_action_mapper.js:74-84](), [src/js/game/key_action_mapper.js:411-567]()

## 4. Camera Movement and Animation

### 4.1 Movement Types

The camera supports several types of movement:

1. **Direct User Interaction**: Mouse/touch dragging
2. **Programmatic Movement**: Setting target positions with transitions
3. **Momentum-based Movement**: Continued movement after releasing
4. **Keyboard Navigation**: WASD/arrow key movement

Sources: [src/js/game/camera.js:135-167]()

### 4.2 Update Cycle

The camera's `update` method handles all movement types through specialized internal methods:

```mermaid
flowchart TD
    Update["camera.update()"]
    
    Update --> Panning["internalUpdatePanning()"]
    Update --> MousePan["internalUpdateMousePanning()"]
    Update --> Zooming["internalUpdateZooming()"]
    Update --> Centering["internalUpdateCentering()"]
    Update --> Shake["internalUpdateShake()"]
    Update --> Keyboard["internalUpdateKeyboardForce()"]
    
    Panning --> Velocity["Apply Momentum"]
    MousePan --> EdgePan["Edge-of-screen Panning"]
    Zooming --> SmoothZoom["Smooth Zoom Transitions"]
    Centering --> TargetPos["Move to Target Position"]
    Shake --> ScreenShake["Screen Shake Effect"]
    Keyboard --> WASDNav["WASD Navigation"]
```

Sources: [src/js/game/camera.js:780-1038]()

### 4.3 Special Effects

The camera implements special visual effects:

- **Screen Shake**: The `addScreenShake` method adds random offsets that decay over time
- **Smooth Transitions**: Gradual movement toward target positions and zoom levels
- **Velocity-based Movement**: Post-drag momentum that gradually slows down

Sources: [src/js/game/camera.js:128-133](), [src/js/game/camera.js:838-841]()

## 5. Signal-based Event System

The camera uses a signal system for handling input events:

- `downPreHandler`: Signal dispatched before processing mouse/touch down events
- `movePreHandler`: Signal dispatched before processing mouse/touch move events
- `upPostHandler`: Signal dispatched after processing mouse/touch up events

UI components can register handlers with these signals to intercept input events before the camera processes them. A handler can return `STOP_PROPAGATION` to prevent the camera from handling the event.

```mermaid
flowchart LR
    Input["Input Event"]
    PreHandler["Pre-Handler Signal"]
    Camera["Camera Processing"]
    UIComponents["UI Components"]
    
    Input --> PreHandler
    PreHandler -- "STOP_PROPAGATION" --> UIComponents
    PreHandler -- "continue" --> Camera
    
    subgraph "Example: Mass Selector"
        MassSelector["HUDMassSelector"]
        SelectionStart["Selection Start"]
        SelectionMove["Selection Move"]
        SelectionEnd["Selection End"]
    end
    
    MassSelector -- "registers with" --> PreHandler
    Camera -- "dispatches to" --> SelectionStart
    Camera -- "dispatches to" --> SelectionMove
    Camera -- "dispatches to" --> SelectionEnd
```

Sources: [src/js/game/camera.js:87-90](), [src/js/game/hud/parts/mass_selector.js:35-37]()

## 6. Integration with Other Systems

### 6.1 Map Rendering

The camera determines what parts of the map are visible and need rendering:

- `transform` method sets up the canvas context for rendering
- `getVisibleRect` provides culling information for the renderer
- `getIsMapOverlayActive` determines when to show the map overview

Sources: [src/js/game/camera.js:807-832](), [src/js/game/map_view.js:137-140]()

### 6.2 Building Placement and Selection

Building placement and entity selection rely on camera coordinate transformations:

- Screen positions are converted to world/tile positions
- Selection rectangles are transformed from screen to world space
- Visible entities are determined for interaction

Sources: [src/js/game/hud/parts/mass_selector.js:224-284]()

### 6.3 Keybinding Overlay

The HUD shows available keyboard shortcuts based on camera state:

- Different shortcuts are shown depending on camera state
- The overlay updates based on whether map overview is active

Sources: [src/js/game/hud/parts/keybinding_overlay.js:115-121]()

## 7. Configuration and Customization

### 7.1 Zoom Levels

Zoom levels are controlled by game mode settings:

- Minimum zoom: Set by `gameMode.getMinimumZoom()`
- Maximum zoom: Set by `gameMode.getMaximumZoom()`
- Map overview threshold: Defined by `globalConfig.mapChunkOverviewMinZoom`

Sources: [src/js/game/camera.js:399-421]()

### 7.2 Camera Bounds

Camera movement can be restricted to specific bounds:

- `clampToBounds` ensures the camera stays within valid map area
- Bounds are determined by the game mode via `getCameraBounds()`

Sources: [src/js/game/camera.js:766-778]()

### 7.3 Modding Example

The camera system can be extended through mods, as shown in the smooth zooming example:

- Custom zooming behaviors can be implemented
- New keyboard shortcuts can be added
- Default limits can be adjusted

Sources: [mod_examples/smooth_zooming.js:1-58]()

## 8. Performance Considerations

Several performance optimizations are implemented:

- Physics step simulation for smooth movement at variable frame rates
- Throttled updates using time buckets
- Efficient coordinate transformations
- Culling of off-screen entities
- Special handling for high entity counts (disabling animations)

Sources: [src/js/game/camera.js:784-804](), [src/js/core/buffer_maintainer.js:17-195](), [src/js/core/dpi_manager.js:1-118]()

---

# Page: Save/Load System

# Save/Load System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- res/ui/vignette-strong.lossless.png
- src/js/application.js
- src/js/core/game_state.js
- src/js/core/restriction_manager.js
- src/js/core/utils.js
- src/js/game/hud/parts/settings_menu.js
- src/js/platform/ad_provider.js
- src/js/platform/ad_providers/crazygames.js
- src/js/platform/ad_providers/gamedistribution.js
- src/js/platform/browser/wrapper.js
- src/js/savegame/savegame.js
- src/js/savegame/savegame_interface_registry.js
- src/js/savegame/savegame_manager.js
- src/js/savegame/savegame_serializer.js
- src/js/savegame/savegame_typedefs.js
- src/js/savegame/schemas/1001.js
- src/js/states/ingame.js
- src/js/states/preload.js

</details>



The Save/Load System in shapez.io handles the persistence of game state across game sessions. This system is responsible for serializing the game state, writing it to storage, loading it back when needed, and providing backward compatibility through a versioning system.

## Overview

```mermaid
graph TD
    A["Application"] -->|contains| B["SavegameManager"]
    B -->|manages| C["Savegame Instances"]
    C -->|uses| D["SavegameSerializer"]
    C -->|reads/writes via| E["Storage Interface"]
    D -->|serializes/deserializes| F["GameRoot"]
    G["ReadWriteProxy"] -->|extended by| B
    G -->|extended by| C
    H["Versioned Interfaces"] -->|used by| C
```

Sources: 
- [src/js/application.js:90-92]()
- [src/js/savegame/savegame_manager.js:21-28]()
- [src/js/savegame/savegame.js:31-51]()

The Save/Load System is built on a few key architectural components:

1. **SavegameManager**: Central manager that maintains a registry of all savegames and their metadata
2. **Savegame**: Individual savegame instance that handles serialization/deserialization
3. **SavegameSerializer**: Converts game state into a serializable format and back
4. **Storage Interface**: Platform-specific implementation for reading/writing data
5. **Savegame Interfaces**: Version-specific handlers for savegame formats

## Storage Implementation

The game uses different storage implementations based on the platform:

| Platform | Primary Storage | Fallback Storage |
|----------|----------------|------------------|
| Browser | IndexedDB | LocalStorage |
| Standalone | File System | N/A |

When running in a browser, the game attempts to use IndexedDB for storage, but will fall back to LocalStorage if IndexedDB is not available or cannot be accessed. This detection happens during application initialization:

```mermaid
flowchart TD
    A["Initialize Storage"] --> B{"IndexedDB Available?"}
    B -->|Yes| C["Try Opening Test DB"]
    B -->|No| D["Use LocalStorage"]
    C -->|Success| E["Use IndexedDB Storage"]
    C -->|Failure| D
```

Sources:
- [src/js/platform/browser/wrapper.js:80-113]()

## SavegameManager

The SavegameManager class is responsible for:

1. Tracking all savegames and their metadata
2. Creating new savegames
3. Loading existing savegames
4. Deleting savegames
5. Importing savegames

All savegame metadata is stored in a single file called `savegames.bin`. The manager limits the total number of savegames to 30, automatically removing the oldest ones when this limit is exceeded.

```mermaid
classDiagram
    class SavegameManager {
        -currentData: SavegamesData
        +initialize()
        +getSavegamesMetaData()
        +getSavegameById(internalId)
        +createNewSavegame()
        +deleteSavegame(game)
        +importSavegame(data)
        -updateAfterSavegamesChanged()
        -sortSavegames()
        -generateInternalId()
    }
    
    class SavegamesData {
        +version: number
        +savegames: SavegameMetadata[]
    }
    
    class SavegameMetadata {
        +lastUpdate: number
        +version: number
        +internalId: string
        +level: number
        +name: string|null
    }
    
    SavegameManager -- SavegamesData: manages
    SavegamesData *-- SavegameMetadata: contains
```

Sources:
- [src/js/savegame/savegame_manager.js:21-237]()
- [src/js/savegame/savegame_typedefs.js:38-46]()
- [src/js/savegame/savegame_typedefs.js:48-52]()

## Savegame Class

The Savegame class represents a single savegame file. Each savegame has a unique internal ID and is stored in a separate file named `savegame-{internalId}.bin`. The Savegame class inherits from `ReadWriteProxy` which provides base functionality for reading and writing data.

```mermaid
classDiagram
    class Savegame {
        -internalId: string
        -metaDataRef: SavegameMetadata
        -currentData: SavegameData
        +static getCurrentVersion()
        +static getReaderClass()
        +updateData(root)
        +writeSavegameAndMetadata()
        +saveMetadata()
        +getDumpReader()
        +hasGameDump()
        +getRealLastUpdate()
        +getStatistics()
    }
    
    class SavegameData {
        +version: number
        +dump: SerializedGame
        +stats: SavegameStats
        +lastUpdate: number
        +mods: SavegameStoredMods
    }
    
    class SerializedGame {
        +camera: object
        +time: object
        +map: object
        +entityMgr: object
        +gameMode: object
        +hubGoals: object
        +entities: Entity[]
        +beltPaths: Array
        +pinnedShapes: object
        +waypoints: object
        +modExtraData: object
    }
    
    Savegame -- SavegameData: contains
    SavegameData -- SerializedGame: references
```

Sources:
- [src/js/savegame/savegame.js:31-328]()
- [src/js/savegame/savegame_typedefs.js:12-38]()
- [src/js/savegame/savegame_typedefs.js:12-30]()

## Save Flow

When the game is saved, the following process occurs:

```mermaid
sequenceDiagram
    participant Game as GameState
    participant Manager as SavegameManager
    participant Savegame
    participant Serializer as SavegameSerializer
    participant Storage as StorageInterface
    
    Game->>Game: doSave()
    Game->>Savegame: updateData(root)
    Savegame->>Serializer: generateDumpFromGameRoot(root)
    Serializer-->>Savegame: serializedGameData
    Savegame->>Savegame: writeSavegameAndMetadata()
    Savegame->>Storage: writeAsync()
    Savegame->>Savegame: saveMetadata()
    Savegame->>Manager: writeAsync()
    Manager-->>Game: Promise Resolution
    Game->>Game: dispatch gameSaved signal
```

Sources:
- [src/js/states/ingame.js:472-517]()
- [src/js/savegame/savegame.js:266-300]()
- [src/js/savegame/savegame_serializer.js:31-61]()

## Load Flow

When loading a game, the process is as follows:

```mermaid
sequenceDiagram
    participant App as Application
    participant State as InGameState
    participant Manager as SavegameManager
    participant Savegame
    participant Core as GameCore
    participant Serializer as SavegameSerializer
    
    App->>State: onEnter(payload)
    State->>State: stage3CreateCore()
    State->>Core: initializeRoot(savegame)
    
    alt hasGameDump
        State->>State: stage4bResumeGame()
        State->>Core: initExistingGame()
        Core->>Savegame: getDumpReader()
        Savegame-->>Core: reader
        Core->>Serializer: deserialize(savegame, root)
    else no game dump
        State->>State: stage4aInitEmptyGame()
        State->>Core: initNewGame()
    end
    
    State->>State: stage5FirstUpdate()
    State->>State: stage10GameRunning()
```

Sources:
- [src/js/states/ingame.js:232-360]()
- [src/js/savegame/savegame_serializer.js:127-161]()

## Versioning System

The save/load system includes a versioning mechanism to handle backward compatibility. The current version (as of the analyzed code) is 1010. When a new savegame format is introduced, migration functions are provided to update older formats.

```mermaid
flowchart TD
    A["Load Savegame"] --> B{"Check Version"}
    B -->|"Version < Current"| C["Migrate Data"]
    B -->|"Version = Current"| D["Load Directly"]
    C --> E["Migration 1000 → 1001"]
    E --> F["Migration 1001 → 1002"]
    F --> G["..."]
    G --> H["Migration 1009 → 1010"]
    H --> D
    D --> I["Apply Game State"]
```

The versioning system is managed through a registry of savegame interfaces:

```mermaid
classDiagram
    class BaseSavegameInterface {
        +validate()
    }
    
    class SavegameInterface_V1001 {
        +getVersion()
        +getSchemaUncached()
        +static migrate1000to1001(data)
    }
    
    class SavegameInterface_V1002 {
        +getVersion()
        +getSchemaUncached()
        +static migrate1001to1002(data)
    }
    
    class SavegameInterface_V1010 {
        +getVersion()
        +getSchemaUncached()
        +static migrate1009to1010(data)
    }
    
    BaseSavegameInterface <|-- SavegameInterface_V1001
    BaseSavegameInterface <|-- SavegameInterface_V1002
    BaseSavegameInterface <|-- SavegameInterface_V1010
```

Sources:
- [src/js/savegame/savegame.js:116-171]()
- [src/js/savegame/savegame_interface_registry.js:15-55]()
- [src/js/savegame/schemas/1001.js:10-87]()

## Automatic Saving

The game automatically saves in several situations:

1. When leaving the game state
2. When moving to settings or keybindings states
3. When returning to the main menu

The automatic saving is implemented through the `saveThenGoToState` method which first ensures the game is saved before transitioning to another state.

Sources:
- [src/js/states/ingame.js:184-199]()

## Initializing the Save/Load System

The save/load system is initialized during application startup. The sequence goes as follows:

```mermaid
sequenceDiagram
    participant App as Application
    participant PlatformWrapper
    participant Storage as StorageInterface
    participant SavegameMgr as SavegameManager
    
    App->>App: boot()
    App->>SavegameMgr: new SavegameManager(app)
    App->>PlatformWrapper: initialize()
    PlatformWrapper->>PlatformWrapper: detectStorageImplementation()
    PlatformWrapper-->>App: storage implementation
    App->>App: move to PreloadState
    App->>SavegameMgr: initialize()
    SavegameMgr->>Storage: readAsync()
    Storage-->>SavegameMgr: savegames metadata
    SavegameMgr->>SavegameMgr: updateAfterSavegamesChanged()
    SavegameMgr->>SavegameMgr: sortSavegames()
    SavegameMgr->>Storage: writeAsync()
```

Sources:
- [src/js/application.js:66-175]()
- [src/js/states/preload.js:190-198]()
- [src/js/savegame/savegame_manager.js:227-236]()

## Savegame Format

The savegame format has evolved over time, with each version building on the previous one. The format includes:

1. **Metadata**: Information about the savegame (version, level, last update time)
2. **Game State**: Serialized representation of the game state (entities, map, settings)
3. **Statistics**: Player statistics and achievements

Here's a simplified view of the saved data structure:

```mermaid
erDiagram
    SAVEGAME {
        number version
        object dump
        object stats
        number lastUpdate
        array mods
    }
    
    DUMP {
        object camera
        object time
        object map
        object entityMgr
        object gameMode
        object hubGoals
        array entities
        array beltPaths
        object pinnedShapes
        object waypoints
        object modExtraData
    }
    
    STATS {
        boolean failedMam
        number trashedCount
        boolean usedInverseRotater
    }
    
    SAVEGAME ||--|| DUMP : contains
    SAVEGAME ||--|| STATS : contains
```

Sources:
- [src/js/savegame/savegame_typedefs.js:12-38]()
- [src/js/savegame/savegame_typedefs.js:12-30]()

## Error Handling

The save/load system includes validation to ensure savegames are not corrupted:

1. Each savegame's structure is verified during loading
2. The system can detect and recover from certain errors
3. In case of unrecoverable errors, users are informed and given options

Sources:
- [src/js/savegame/savegame_serializer.js:68-116]()
- [src/js/states/preload.js:191-198]()

## Limitations

The save/load system has some built-in limitations:

1. In the limited (demo) version, there are restrictions on savegames
2. A maximum of 30 savegames can be stored
3. The system requires a working storage mechanism (localStorage, IndexedDB, or file system access)

Sources:
- [src/js/core/restriction_manager.js:104-108]()
- [src/js/savegame/savegame_manager.js:195-211]()

## Integration with Game State Management

The save/load system is tightly integrated with the game state management system:

1. Game states can have unload confirmations to prevent data loss
2. The system handles state transitions with proper saving of the current game
3. During startup, the system checks and loads the most recent savegame

Sources:
- [src/js/core/game_state.js:219-222]()
- [src/js/states/ingame.js:184-199]()

This architecture allows the game to seamlessly handle saving and loading across different platforms while maintaining backward compatibility with older savegame formats.

---

# Page: Settings and Configuration

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- res/ui/main_menu/patreon.svg
- res/ui/shapez2.png
- src/css/ingame_hud/standalone_advantages.scss
- src/css/main.scss
- src/css/states/main_menu.scss
- src/js/changelog.js
- src/js/core/config.js
- src/js/game/hud/parts/standalone_advantages.js
- src/js/game/hud/parts/watermark.js
- src/js/game/modes/levels.js
- src/js/game/modes/regular.js
- src/js/platform/browser/game_analytics.js
- src/js/profile/application_settings.js
- src/js/profile/setting_types.js
- src/js/states/main_menu.js
- src/js/states/settings.js
- translations/base-en.yaml
- version

</details>



This document outlines the settings and configuration system in shapez.io, explaining how player preferences are stored, loaded, and applied throughout the game. It covers both the user-configurable settings accessible through the in-game settings menu and the global configuration constants that define core game behavior.

## Architecture Overview

The settings system in shapez.io is built around several key components that work together to provide a flexible configuration framework.

```mermaid
graph TD
    A["ApplicationSettings"] -->|stores settings in| B["app_settings.bin"]
    A -->|contains| C["settingHandles"]
    C -->|array of| D["Settings"]
    D -->|types| E["EnumSetting"]
    D -->|types| F["BoolSetting"] 
    D -->|types| G["RangeSetting"]
    
    H["SettingsState"] -->|renders UI for| A
    H -->|organizes by| I["Categories"]
    I -->|types| J["general"]
    I -->|types| K["userInterface"]
    I -->|types| L["performance"]
    I -->|types| M["advanced"]
    
    N["globalConfig"] -->|static game constants| O["Game Engine"]
    
    A -->|applies settings to| O
```

Sources: [src/js/profile/application_settings.js:338-520](), [src/js/profile/setting_types.js:22-226](), [src/js/states/settings.js:7-219](), [src/js/core/config.js:50-155]()

## Settings System Components

### 1. ApplicationSettings

The `ApplicationSettings` class serves as the central manager for all user-configurable settings. It extends `ReadWriteProxy` to handle serialization, deserialization, and storage of settings.

```mermaid
classDiagram
    class ApplicationSettings {
        +settingHandles: BaseSetting[]
        +initialize()
        +getSetting(key)
        +getAllSettings()
        +updateSetting(key, value)
        +getInterfaceScaleId()
        +getInterfaceScaleValue()
        +getScrollWheelSensitivity()
        +getMovementSpeed()
        +getAutosaveIntervalSeconds()
        +getIsFullScreen()
        +getKeybindingOverrides()
        +getLanguage()
        +updateLanguage(id)
    }
    
    class SettingsStorage {
        +uiScale: string
        +fullscreen: boolean
        +soundVolume: number
        +musicVolume: number
        +theme: string
        +refreshRate: string
        +scrollWheelSensitivity: string
        +movementSpeed: string
        +language: string
        +autosaveInterval: string
        +keybindingOverrides: Object
        +various boolean flags
    }
    
    ApplicationSettings --* SettingsStorage : contains
```

Sources: [src/js/profile/application_settings.js:294-335](), [src/js/profile/application_settings.js:338-520]()

### 2. Setting Types

All settings in the game extend from the `BaseSetting` class, which provides common functionality for binding to UI elements, validation, and applying settings.

```mermaid
classDiagram
    class BaseSetting {
        +id: string
        +categoryId: string
        +changeCb: function
        +enabledCb: function
        +apply(app, value)
        +bind(app, element, dialogs)
        +getHtml(app)
        +getIsAvailable(app)
        +syncValueToElement()
        +modify()
        +showRestartRequiredDialog()
        +validate(value)
    }
    
    class EnumSetting {
        +options: any[]
        +valueGetter: function
        +textGetter: function
        +descGetter: function
        +restartRequired: boolean
        +iconPrefix: string
        +magicValue: any
        +getHtml(app)
        +validate(value)
        +syncValueToElement()
        +modify()
    }
    
    class BoolSetting {
        +getHtml(app)
        +syncValueToElement()
        +modify()
        +validate(value)
    }
    
    class RangeSetting {
        +getHtml(app)
        +syncValueToElement()
        +modify()
        +validate(value)
    }
    
    BaseSetting <|-- EnumSetting
    BaseSetting <|-- BoolSetting
    BaseSetting <|-- RangeSetting
```

Sources: [src/js/profile/setting_types.js:22-226](), [src/js/profile/setting_types.js:228-278](), [src/js/profile/setting_types.js:280-341]()

### 3. Setting Categories

Settings are organized into four main categories for easier navigation in the UI:

```mermaid
graph TD
    A["Settings Categories"] --> B["general"]
    A --> C["userInterface"]
    A --> D["performance"]
    A --> E["advanced"]
    
    B --> B1["language"]
    B --> B2["soundVolume"]
    B --> B3["musicVolume"]
    B --> B4["fullscreen"]
    B --> B5["enableColorBlindHelper"]
    
    C --> C1["uiScale"]
    C --> C2["theme"]
    C --> C3["vignette"]
    C --> C4["compactBuildingInfo"]
    
    D --> D1["refreshRate"]
    D --> D2["lowQualityMapResources"]
    D --> D3["lowQualityTextures"]
    D --> D4["simplifiedBelts"]
    
    E --> E1["autosaveInterval"]
    E --> E2["scrollWheelSensitivity"]
    E --> E3["movementSpeed"]
    E --> E4["alwaysMultiplace"]
    E --> E5["+many more options"]
```

Sources: [src/js/profile/application_settings.js:18-23](), [src/js/profile/application_settings.js:137-292]()

## Settings Data Flow

### Initialization Process

When the game starts, the settings system goes through the following initialization process:

```mermaid
sequenceDiagram
    participant App as Application
    participant AS as ApplicationSettings
    participant RW as ReadWriteProxy
    participant SH as SettingHandles
    
    App->>AS: new ApplicationSettings(app)
    AS->>SH: initializeSettings()
    App->>AS: initialize()
    AS->>RW: readAsync()
    Note over AS,RW: Load settings from app_settings.bin
    
    loop For each setting
        AS->>SH: handle.apply(app, settings[handle.id])
        Note over AS,SH: Apply each setting to the game
    end
    
    AS->>RW: writeAsync()
    Note over AS,RW: Write settings back to storage
```

Sources: [src/js/profile/application_settings.js:345-357]()

### Updating Settings Process

When a user changes a setting in the UI, the following process occurs:

```mermaid
sequenceDiagram
    participant U as User
    participant UI as SettingsState
    participant S as Setting
    participant AS as ApplicationSettings
    participant RW as ReadWriteProxy
    
    U->>UI: Click on setting
    UI->>S: modify()
    
    alt EnumSetting
        S->>UI: showOptionChooser()
        U->>UI: Select option
    else BoolSetting
        S->>S: Toggle value
    else RangeSetting
        S->>UI: Show slider
        U->>UI: Select value
    end
    
    S->>S: validate(newValue)
    S->>AS: updateSetting(id, value)
    AS->>S: changeCb(app, value)
    Note over AS,S: Apply setting change
    
    AS->>RW: writeAsync()
    Note over AS,RW: Save settings to storage
    
    alt Setting requires restart
        S->>UI: showRestartRequiredDialog()
    end
```

Sources: [src/js/profile/setting_types.js:91-118](), [src/js/profile/setting_types.js:202-226](), [src/js/profile/setting_types.js:262-277]()

## Available Settings

The following table outlines the key user-configurable settings available in the game:

| Category | Setting | Type | Description |
|----------|---------|------|-------------|
| General | language | Enum | Game interface language |
| General | soundVolume | Range | Volume of sound effects |
| General | musicVolume | Range | Volume of background music |
| General | fullscreen | Bool | Toggle fullscreen mode |
| General | enableColorBlindHelper | Bool | Show color information on hover |
| User Interface | uiScale | Enum | Size of UI elements |
| User Interface | theme | Enum | Light or dark theme |
| User Interface | vignette | Bool | Show vignette effect around edges |
| User Interface | compactBuildingInfo | Bool | Show compact building information |
| Performance | refreshRate | Enum | Target frame rate (Hz) |
| Performance | lowQualityMapResources | Bool | Use simplified resource rendering |
| Performance | lowQualityTextures | Bool | Use lower quality textures |
| Performance | simplifiedBelts | Bool | Use simplified belt rendering |
| Advanced | autosaveInterval | Enum | Time between automatic saves |
| Advanced | scrollWheelSensitivity | Enum | Mouse wheel zoom sensitivity |
| Advanced | movementSpeed | Enum | Camera movement speed |
| Advanced | alwaysMultiplace | Bool | Always place multiple buildings |
| Advanced | enableTunnelSmartplace | Bool | Enable smart tunnel placement |

Sources: [src/js/profile/application_settings.js:137-292]()

## Global Configuration

Apart from user settings, shapez.io also has a global configuration system defined in `globalConfig` that contains game constants and default values:

```mermaid
graph TD
    A["globalConfig"] -->|contains| B["Game Constants"]
    B --> B1["tileSize: 32"]
    B --> B2["halfTileSize: 16"]
    B --> B3["beltSpeedItemsPerSecond: 2"]
    
    A -->|contains| C["Building Speeds"]
    C --> C1["cutter: 1/4"]
    C --> C2["rotater: 1/1"]
    C --> C3["painter: 1/6"]
    C --> C4["mixer: 1/5"]
    
    A -->|contains| D["Camera Settings"]
    D --> D1["initialZoom: 1.9"]
    D --> D2["minZoomLevel: 0.1"]
    D --> D3["maxZoomLevel: 3"]
    
    A -->|contains| E["UI Settings"]
    E --> E1["smoothing"]
    E --> E2["rendering"]
    
    A -->|contains| F["Debug Settings"]
    F --> F1["Only active in dev mode"]
```

Unlike user settings, these global configuration values are not adjustable through the in-game settings menu and are primarily used to define core game mechanics and behavior.

Sources: [src/js/core/config.js:50-146]()

## Settings UI Implementation

The settings UI is implemented in the `SettingsState` class, which extends `TextualGameState`. It renders all settings organized by category, handles user interactions, and shows dialogs for settings that require a restart.

```mermaid
flowchart TD
    A["SettingsState"] -->|renders| B["HTML UI"]
    
    B -->|contains| C["Sidebar"]
    C -->|contains| D["Category Buttons"]
    C -->|contains| E["Other Buttons"]
    E -->|includes| E1["Keybindings Button"]
    E -->|includes| E2["Mods Button"]
    
    B -->|contains| F["Category Container"]
    F -->|contains| G["Setting Elements"]
    
    A -->|handles| H["User Interactions"]
    H -->|calls| I["Setting.modify()"]
    
    A -->|initializes| J["initSettings()"]
    J -->|for each setting| K["setting.bind()"]
    J -->|for each setting| L["setting.syncValueToElement()"]
    
    A -->|initializes| M["initCategoryButtons()"]
    M -->|tracks clicks| N["setActiveCategory()"]
```

Sources: [src/js/states/settings.js:7-219]()

## Integration with Game Systems

The settings system is tightly integrated with various game systems to provide immediate feedback when settings are changed.

```mermaid
graph TD
    A["ApplicationSettings"] -->|applies to| B["Game Systems"]
    
    A -->|language| C["Translation System"]
    A -->|theme| D["Theme System"]
    A -->|uiScale| E["UI Scaling"]
    A -->|soundVolume/musicVolume| F["Audio System"]
    A -->|refreshRate| G["Game Loop"]
    A -->|scrollWheelSensitivity| H["Input System"]
    A -->|movementSpeed| I["Camera System"]
```

When a setting is changed, its corresponding `changeCb` function is called to apply the change to the relevant game system. For example, changing the UI scale triggers a call to `app.updateAfterUiScaleChanged()`, while changing the theme applies the new theme via `applyGameTheme(id)`.

Sources: [src/js/profile/application_settings.js:137-292]()

## Conclusion

The shapez.io settings and configuration system provides a flexible framework for customizing the game experience. Through a combination of user-configurable settings and static global configuration, it allows players to tailor the game to their preferences while maintaining core gameplay mechanics.

The system's modular design, with clear separation between setting types, categories, and the UI layer, makes it easy to add new settings or modify existing ones. The use of callbacks for applying settings ensures that changes are immediately reflected in the game, providing a seamless user experience.

---

# Page: Game Mechanics

# Game Mechanics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- res/ui/icons/blueprint_marker_inverted.png
- res/ui/icons/current_goal_marker_inverted.png
- src/css/ingame_hud/unlock_notification.scss
- src/js/game/belt_path.js
- src/js/game/buildings/rotater.js
- src/js/game/components/belt.js
- src/js/game/components/item_ejector.js
- src/js/game/components/item_processor.js
- src/js/game/components/underground_belt.js
- src/js/game/hub_goals.js
- src/js/game/hud/parts/unlock_notification.js
- src/js/game/shape_definition.js
- src/js/game/shape_definition_manager.js
- src/js/game/systems/belt.js
- src/js/game/systems/item_acceptor.js
- src/js/game/systems/item_ejector.js
- src/js/game/systems/item_processor.js
- src/js/game/systems/item_processor_overlays.js
- src/js/game/systems/underground_belt.js
- src/js/game/tutorial_goals.js
- src/js/game/tutorial_goals_mappings.js

</details>



This document provides a detailed overview of the core gameplay mechanics in shapez.io, explaining how the different systems work together to create the factory automation gameplay. For information about the general codebase structure, see [Overview](#1). For specific details about individual buildings, see [Building System](#3.1).

## Core Game Systems Overview

The game mechanics are built around several interconnected systems that handle item movement, processing, and progression.

```mermaid
graph TD
    subgraph "Core Game Loop"
        GameRoot --> BeltSystem
        GameRoot --> ItemProcessorSystem
        GameRoot --> UndergroundBeltSystem
        GameRoot --> ItemEjectorSystem
        GameRoot --> ItemAcceptorSystem
        GameRoot --> HubGoals
    end
    
    BeltSystem -->|"moves items on"| BeltPath
    
    ItemEjectorSystem -->|"outputs to"| BeltSystem
    ItemProcessorSystem -->|"processes items for"| ItemEjectorSystem
    ItemAcceptorSystem -->|"accepts items for"| ItemProcessorSystem
    
    UndergroundBeltSystem -->|"tunnels items between"| BeltPath
    
    ShapeDefinitionManager -->|"defines"| ShapeDefinition
    ShapeDefinition -->|"transported as"| BeltPath
    
    HubGoals -->|"tracks delivery of"| ShapeDefinition
    HubGoals -->|"unlocks"| Buildings
    HubGoals -->|"manages"| Upgrades
```

Sources: [src/js/game/hub_goals.js:12-576](). [src/js/game/systems/belt.js:19-564](). [src/js/game/systems/item_processor.js:30-642]().

## Item Transport System

The item transport system is responsible for moving items around the factory. It consists of two main components: belts and belt paths.

### Belt System

Belts are the primary means of moving items in the game. They form connected paths that transport items from one building to another.

```mermaid
graph TD
    subgraph "Belt System Components"
        BeltSystem -->|"manages"| BeltPath
        BeltPath -->|"contains"| BeltComponent["Belt Components"]
        BeltSystem -->|"finds connections using"| FindFollowUpEntity["findFollowUpEntity()"]
        BeltSystem -->|"finds inputs using"| FindSupplyingEntity["findSupplyingEntity()"]
    end
    
    subgraph "Item Flow"
        BuildingA["Source Building"] -->|"ejects items"| ItemEjectorComponent
        ItemEjectorComponent -->|"places on"| BeltPath
        BeltPath -->|"transfers to"| ItemAcceptorComponent
        ItemAcceptorComponent -->|"inputs to"| BuildingB["Destination Building"]
    end
    
    BeltPath -->|"maintains"| SpacingToFirstItem["spacingToFirstItem"]
    BeltPath -->|"stores"| Items["items array [distance, item]"]
```

Sources: [src/js/game/systems/belt.js:19-564](). [src/js/game/belt_path.js:24-594]().

The `BeltSystem` handles the creation, management, and updating of belt paths. When belts are placed or removed, the system recalculates the paths to ensure items flow correctly. Each belt is represented by a `BeltComponent` which contains its direction and references to its assigned path.

Key aspects of the belt system:

- **Belt Paths**: A belt path is a sequence of connected belts that form a single logical unit for optimized item transport
- **Item Spacing**: Items maintain proper spacing on belts (controlled by `globalConfig.itemSpacingOnBelts`)
- **Automatic path merging/splitting**: When belts are added or removed, paths are automatically recalculated

Belt paths are represented by the `BeltPath` class, which handles the logic for adding, moving, and removing items on the path. Each path maintains its list of entities (the belts that make up the path) and a list of items on the path with their positions.

### Underground Belts

Underground belts extend the transport system by allowing items to pass beneath other buildings. They work in pairs - an entrance (sender) and an exit (receiver).

```mermaid
graph LR
    subgraph "Underground Belt Mechanics"
        EntranceBelt["Sender (Entrance)"] -->|"tunnelItems"| ExitBelt["Receiver (Exit)"]
        UndergroundBeltSystem -->|"manages"| UndergroundBeltComponent
        UndergroundBeltComponent -->|"stores"| PendingItems["pendingItems [item, time]"]
    end
    
    EntranceBelt -->|"tryAcceptExternalItem()"| ItemEnters["Item enters tunnel"]
    ItemEnters -->|"added to pendingItems"| ItemTravels["Item travels underground"]
    ItemTravels -->|"after travel duration"| ItemEmerges["Item emerges"]
    ItemEmerges -->|"through"| ExitBelt
    
    Tier["Belt Tier"] -->|"determines"| MaxDistance["Maximum Tunnel Distance"]
```

Sources: [src/js/game/systems/underground_belt.js:20-353](). [src/js/game/components/underground_belt.js:9-116]().

The `UndergroundBeltSystem` manages the movement of items through underground belts. Key features include:

- **Tiered distances**: Higher tier underground belts can span greater distances
- **Smart placement**: Can automatically remove regular belts and redundant tunnels when placing new tunnels
- **Limited capacity**: Tunnels have a maximum capacity based on their length

## Item Processing System

The item processing system handles the transformation of items through various processors like cutters, rotaters, stackers, and painters.

```mermaid
graph TD
    subgraph "Item Processor System"
        ItemProcessorSystem -->|"manages"| ItemProcessorComponent
        ItemProcessorComponent -->|"has"| ProcessorType["Processor Type (enumItemProcessorTypes)"]
        ItemProcessorComponent -->|"maintains"| InputSlots["Input Slots Map"]
        ItemProcessorComponent -->|"tracks"| OngoingCharges["ongoingCharges array"]
        ItemProcessorComponent -->|"queues"| QueuedEjects["queuedEjects array"]
    end
    
    subgraph "Processing Flow"
        ItemInput["Item Input"] -->|"stored in"| InputSlots
        InputSlots -->|"when sufficient inputs"| StartCharge["Start Processing (startNewCharge())"]
        StartCharge -->|"type-specific handler"| ItemProcessed["Item Processing"]
        ItemProcessed -->|"after remainingTime=0"| QueuedEjects
        QueuedEjects -->|"when ejector available"| ItemOutput["Item Output"]
    end
    
    ProcessorType -->|"determines"| ProcessingHandler["Processing Handler"]
    ProcessingSpeed["Processing Speed"] -->|"affects"| ProcessingTime["Time per Charge"]
```

Sources: [src/js/game/systems/item_processor.js:65-642](). [src/js/game/components/item_processor.js:5-144]().

The `ItemProcessorSystem` handles all item processing in the game. Each processor has a specific type that determines how it transforms items. The processing flow typically follows these steps:

1. Items enter the processor and are stored in input slots
2. When sufficient inputs are available, a processing charge begins
3. After the processing time completes, the charge produces output items
4. Output items are queued for ejection
5. Items are ejected when space is available

The system supports many processor types, including:

- **Cutters**: Split shapes in half or quarters
- **Rotaters**: Rotate shapes clockwise, counter-clockwise, or 180 degrees
- **Stackers**: Combine two shapes by stacking them
- **Painters**: Apply colors to shapes
- **Mixers**: Combine colors to create new ones
- **Balancers**: Distribute items across multiple outputs

## Item Ejection and Acceptance

Items move between buildings through the ejector and acceptor systems.

```mermaid
graph TD
    subgraph "Item Transfer Between Buildings"
        ItemEjectorSystem -->|"manages"| ItemEjectorComponent
        ItemAcceptorSystem -->|"manages"| ItemAcceptorComponent
        
        ItemEjectorComponent -->|"contains"| EjectorSlots["Ejector Slots [pos, direction, item]"]
        ItemAcceptorComponent -->|"contains"| AcceptorSlots["Acceptor Slots [pos, direction, filter]"]
        
        Building1["Source Building"] -->|"ejects through"| EjectorSlots
        EjectorSlots -->|"transfers to"| AcceptorSlots
        AcceptorSlots -->|"accepts into"| Building2["Destination Building"]
    end
    
    TryEject["tryEject()"] -->|"puts item in"| EjectorSlot["Ejector Slot"]
    EjectorSlot -->|"animates transfer"| Progress["item progress"]
    Progress -->|"when complete"| TryPassOver["tryPassOverItem()"]
    TryPassOver -->|"if compatible"| AcceptorSlot["Acceptor Slot"]
```

Sources: [src/js/game/systems/item_ejector.js:17-417](). [src/js/game/systems/item_acceptor.js:9-106](). [src/js/game/components/item_ejector.js:9-154]().

The item transfer system consists of two main components:

1. **Item Ejectors**: Handle outputting items from buildings
2. **Item Acceptors**: Handle receiving items into buildings

Each building can have multiple ejector and acceptor slots, each with specific positions and directions. The ejector system updates item progress as they move out of the building, and when an item reaches the end of its ejection animation, it attempts to hand it over to the next building or belt.

## Shape System

Shapes are the main items processed in the game. They consist of layers of colored quadrants that can be manipulated by various processors.

```mermaid
graph TD
    subgraph "Shape Definition Structure"
        ShapeDefinition -->|"contains"| Layers["Layers Array"]
        Layers -->|"contains"| ShapeLayer["Shape Layer [4 quadrants]"]
        ShapeLayer -->|"contains"| ShapeLayerItem["ShapeLayerItem [subShape, color]"]
        
        ShapeLayerItem -->|"has"| SubShape["SubShape (rect, circle, star, windmill)"]
        ShapeLayerItem -->|"has"| Color["Color (red, green, blue, etc.)"]
    end
    
    subgraph "Shape Operations"
        ShapeDefinitionManager -->|"provides"| ShapeOperations["Shape Operations"]
        ShapeOperations -->|"includes"| CutOperation["shapeActionCut*()"]
        ShapeOperations -->|"includes"| RotateOperation["shapeActionRotate*()"]
        ShapeOperations -->|"includes"| StackOperation["shapeActionStack()"]
        ShapeOperations -->|"includes"| PaintOperation["shapeActionPaint*()"]
    end
    
    ShapeDefinition -->|"serializes as"| ShapeHash["Shape Hash (short key)"]
    ShapeDefinition -->|"rendered as"| ShapeVisual["Visual Representation"]
```

Sources: [src/js/game/shape_definition.js:10-532](). [src/js/game/shape_definition_manager.js:11-256]().

The shape system is built around the `ShapeDefinition` class, which defines the structure and appearance of shapes. Each shape consists of:

- Up to 4 layers stacked vertically
- Each layer has 4 quadrants (top-right, bottom-right, bottom-left, top-left)
- Each quadrant can have a shape type (rectangle, circle, star, windmill) and a color

The `ShapeDefinitionManager` provides operations for manipulating shapes:

- **Cutting**: Split shapes horizontally, vertically, or into quadrants
- **Rotating**: Rotate shapes clockwise, counter-clockwise, or 180 degrees
- **Stacking**: Combine two shapes by placing one on top of the other
- **Painting**: Apply colors to shapes

Shapes are uniquely identified by a hash string (short key) which encodes their complete structure and can be used for serialization and comparison.

## Progression System

The progression system is centered around the Hub, which accepts shape deliveries and rewards the player with new buildings and upgrades.

```mermaid
graph TD
    subgraph "Hub Goals System"
        HubGoals -->|"manages"| Level["Current Level"]
        HubGoals -->|"tracks"| StoredShapes["Stored Shapes"]
        HubGoals -->|"manages"| UpgradeLevels["Upgrade Levels"]
        HubGoals -->|"stores"| GainedRewards["Gained Rewards"]
        
        Level -->|"determines"| CurrentGoal["Current Goal"]
        CurrentGoal -->|"defines"| RequiredShape["Required Shape"]
        CurrentGoal -->|"defines"| RequiredAmount["Required Amount"]
        CurrentGoal -->|"provides"| Reward["Unlock Reward"]
        
        DeliverShape["handleDefinitionDelivered()"] -->|"updates"| StoredShapes
        StoredShapes -->|"compared to"| RequiredAmount
        RequiredAmount -->|"when met"| LevelUp["onGoalCompleted()"]
        LevelUp -->|"increments"| Level
        LevelUp -->|"adds to"| GainedRewards
        LevelUp -->|"triggers"| UnlockNotification["Unlock Notification"]
    end
    
    HubGoals -->|"provides"| UpgradeImprovements["Upgrade Improvements"]
    UpgradeImprovements -->|"affects"| GameSpeeds["Belt/Miner/Processor Speeds"]
```

Sources: [src/js/game/hub_goals.js:14-576](). [src/js/game/hud/parts/unlock_notification.js:14-188](). [src/js/game/tutorial_goals.js:5-38]().

The progression system is managed by the `HubGoals` class, which tracks the player's current level, delivered shapes, and unlocked content. The progression works as follows:

1. Each level has a goal requiring delivery of a specific shape in a specific quantity
2. When the player delivers the required shapes, the level is completed
3. Completing a level unlocks a reward (new building or technology)
4. Higher levels introduce more complex shape requirements

The game also includes an upgrade system where players can spend shapes to improve various aspects of their factory:

- Belt speed
- Mining speed
- Processor speeds
- Underground belt distance

For later levels, the game transitions to "freeplay mode" where goals are procedurally generated with increasing complexity.

## System Interactions

The game's systems interact in complex ways to create the complete gameplay experience:

```mermaid
graph TD
    subgraph "System Interactions"
        Player["Player Actions"] -->|"places"| Buildings["Buildings"]
        Buildings -->|"connect via"| BeltSystem
        Buildings -->|"process items using"| ItemProcessorSystem
        
        ItemEjectorSystem -->|"outputs to"| BeltSystem
        BeltSystem -->|"delivers to"| ItemAcceptorSystem
        ItemAcceptorSystem -->|"inputs to"| ItemProcessorSystem
        ItemProcessorSystem -->|"creates outputs for"| ItemEjectorSystem
        
        UndergroundBeltSystem -->|"extends"| BeltSystem
        
        HubGoals -->|"accepts"| Shapes["Shapes"]
        HubGoals -->|"unlocks"| Buildings
        HubGoals -->|"improves"| GameSpeeds["Game Speeds (belts, miners, etc.)"]
        
        ShapeDefinitionManager -->|"defines"| Shapes
        ItemProcessorSystem -->|"transforms"| Shapes
    end
```

Sources: [src/js/game/hub_goals.js:14-576](). [src/js/game/systems/belt.js:19-564](). [src/js/game/systems/item_processor.js:65-642](). [src/js/game/systems/item_ejector.js:17-417]().

The integration between these systems creates the core gameplay loop:

1. Players build factories using buildings unlocked through progression
2. Buildings process shapes through cutting, rotating, painting, and stacking
3. Belts transport shapes between buildings
4. Completed shapes are delivered to the Hub to unlock new content
5. Upgrades improve the efficiency of the factory

Each system operates independently but in coordination with others, creating an interconnected factory automation experience.

## Performance Optimizations

The game implements several performance optimizations to handle large factories efficiently:

1. **Belt Paths**: Connected belts form single "path" entities for efficient updates
2. **Cached Connections**: Building connections are cached to avoid recalculations
3. **Stale Area Detection**: Only recalculate changed areas of the factory
4. **Shape Caching**: Shape definitions and their visual representations are cached
5. **Item Compression**: Items on belts can be compressed for performance

Sources: [src/js/game/belt_path.js:24-594](). [src/js/game/systems/belt.js:19-564](). [src/js/game/systems/item_ejector.js:17-417]().

---

# Page: Building System

# Building System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/js/game/buildings/underground_belt.js
- src/js/game/hud/parts/building_placer.js
- src/js/game/hud/parts/building_placer_logic.js
- src/js/game/logic.js
- src/js/game/meta_building.js
- src/js/game/meta_building_registry.js

</details>



This page documents the building placement and interaction mechanics in shapez.io. The building system handles how players select, preview, and place buildings in the game world, including building variants, rotation, and specialized placement methods like direction lock. For information about how buildings transport items once placed, see [Belt & Item Transportation](#3.2).

## Core Building Architecture

The building system follows a clear hierarchical architecture with several key components working together to define buildings and manage their placement.

```mermaid
classDiagram
    class "MetaBuilding" {
        +getId()
        +getLayer()
        +getDimensions()
        +getAvailableVariants()
        +getIsRotateable()
        +setupEntityComponents()
        +updateVariants()
        +computeOptimalDirectionAndRotationVariantAtTile()
    }
    
    class "Entity" {
        +components
        +layer
    }
    
    class "MetaBuildingRegistry" {
        +register()
        +registerVariant()
        +findByClass()
        +findById()
    }
    
    class "MetaUndergroundBeltBuilding" {
        +getFlipOrientationAfterPlacement()
        +getStayInPlacementMode()
        +getSpecialOverlayRenderMatrix()
    }
    
    class "HUDBuildingPlacerLogic" {
        +currentMetaBuilding
        +currentVariant
        +currentBaseRotation
        +tryPlaceCurrentBuildingAt()
        +tryRotate()
        +cycleVariants()
    }
    
    class "HUDBuildingPlacer" {
        +drawRegularPlacement()
        +drawDirectionLock()
        +drawMatchingAcceptorsAndEjectors()
    }
    
    class "GameLogic" {
        +checkCanPlaceEntity()
        +tryPlaceBuilding()
        +tryDeleteBuilding()
    }
    
    "MetaBuilding" <-- "MetaUndergroundBeltBuilding" : extends
    "HUDBuildingPlacerLogic" <-- "HUDBuildingPlacer" : extends
    "MetaBuildingRegistry" --> "MetaBuilding" : registers
    "MetaBuilding" --> "Entity" : creates
    "HUDBuildingPlacerLogic" --> "MetaBuilding" : selects
    "HUDBuildingPlacerLogic" --> "GameLogic" : uses
    "HUDBuildingPlacer" --> "Entity" : renders
```

Sources: [src/js/game/meta_building.js:12-289](), [src/js/game/meta_building_registry.js:38-53](), [src/js/game/hud/parts/building_placer_logic.js:23-839](), [src/js/game/hud/parts/building_placer.js:24-684](), [src/js/game/logic.js:44-482]()

### MetaBuilding Framework

The `MetaBuilding` class provides the core building definition framework. Each building type in the game extends this class, implementing specific behavior and properties.

```mermaid
flowchart TD
    A["MetaBuilding"] --> B["getAvailableVariants()"]
    A --> C["getDimensions()"]
    A --> D["getIsRotateable()"]
    A --> E["getSprite()"]
    A --> F["setupEntityComponents()"]
    A --> G["updateVariants()"]
    A --> H["computeOptimalDirectionAndRotationVariantAtTile()"]
    A --> I["createEntity()"]
    
    J["GameRoot"] --> K["buildings code/definition"]
    K --> A
    
    A --> L["MetaMinerBuilding"]
    A --> M["MetaBeltBuilding"]
    A --> N["MetaUndergroundBeltBuilding"]
    A --> O["Other Building Types..."]
```

The `MetaBuilding` class defines methods that all buildings must implement:

- `getId()`: Returns the unique identifier of the building
- `getLayer()`: Returns which layer the building belongs to (regular, wires)
- `getDimensions()`: Returns building dimensions in tiles
- `getAvailableVariants()`: Returns available building variants based on game progression
- `getSprite()`, `getPreviewSprite()`, `getBlueprintSprite()`: Returns visual representations
- `setupEntityComponents()`: Configures the entity with required components
- `updateVariants()`: Updates entity based on selected variant and rotation
- `computeOptimalDirectionAndRotationVariantAtTile()`: Determines best rotation/variant at a location

Sources: [src/js/game/meta_building.js:12-289]()

## Building Placement System

The building placement system handles how players select, preview, and place buildings in the game world.

```mermaid
flowchart TD
    A["Player Input"] --> B["HUDBuildingPlacerLogic"]
    B --> C["Select Building"]
    B --> D["Select Variant"]
    B --> E["Rotate Building"]
    B --> F["tryPlaceCurrentBuildingAt()"]
    
    F --> G["GameLogic.tryPlaceBuilding()"]
    G --> H["checkCanPlaceEntity()"]
    H --> I{"Can Place?"}
    
    I -->|"Yes"| J["freeEntityAreaBeforeBuild()"]
    J --> K["placeStaticEntity()"]
    K --> L["registerEntity()"]
    
    I -->|"No"| M["Return null"]
    
    B --> N["executeDirectionLockedPlacement()"]
    B --> O["abortPlacement()"]
    
    P["HUDBuildingPlacer"] --> Q["drawRegularPlacement()"]
    P --> R["drawDirectionLock()"]
    P --> S["drawMatchingAcceptorsAndEjectors()"]
```

Sources: [src/js/game/hud/parts/building_placer_logic.js:23-839](), [src/js/game/hud/parts/building_placer.js:24-684](), [src/js/game/logic.js:106-133]()

### Building Selection and Placement Flow

1. Player selects a building from the toolbar, triggering `startSelection(metaBuilding)` in `HUDBuildingPlacerLogic`
2. The system creates a fake entity for preview using `setupEntityComponents()`
3. As the player moves the mouse, `onMouseMove()` updates the preview position
4. When the player clicks:
   - Left click: `tryPlaceCurrentBuildingAt()` attempts to place the building
   - Right click: Cancels placement or deletes an existing building
5. `GameLogic.tryPlaceBuilding()` handles the actual placement:
   - Checks if placement is valid
   - Removes any replaceable buildings in the way
   - Places the building entity on the map
6. The building is ready to function

Sources: [src/js/game/hud/parts/building_placer_logic.js:437-489](), [src/js/game/logic.js:106-133]()

### Building Placement Validation

Before a building can be placed, the system checks if the placement is valid:

```mermaid
flowchart TD
    A["checkCanPlaceEntity()"] --> B["Get building bounds"]
    B --> C["Check every tile in bounds"]
    C --> D{"Tile occupied?"}
    
    D -->|"No"| E["Continue"]
    D -->|"Yes"| F{"Is replaceable?"}
    
    F -->|"Yes"| E
    F -->|"No"| G["Return false"]
    
    E --> H{"All tiles checked?"}
    H -->|"No"| C
    H -->|"Yes"| I["Additional checks"]
    
    I --> J{"Editor mode check"}
    J --> K{"Signal prePlacementCheck"}
    K --> L["Return true"]
```

Sources: [src/js/game/logic.js:60-104]()

## Building Interaction Features

The building system provides several interaction features to make building placement easier and more intuitive.

### Rotation System

Buildings can be rotated before and during placement, affecting how they connect with other buildings.

- Default rotation: Controlled by `currentBaseRotation` property
- Rotation methods:
  - Keybinding for 90° increments (`tryRotate()`)
  - Keybindings for specific directions (`trySetRotate()`)
  - Automatic rotation while dragging (`getRotateAutomaticallyWhilePlacing()`)
- Rotation preferences can be saved per building type

Sources: [src/js/game/hud/parts/building_placer_logic.js:158-184](), [src/js/game/hud/parts/building_placer_logic.js:286-318]()

### Variant Selection

Many buildings have multiple variants (tiers, modes, etc.) that can be selected:

```mermaid
flowchart TD
    A["cycleVariants()"] --> B["Get currentMetaBuilding"]
    B --> C{"Has building?"}
    
    C -->|"No"| D["Set default variant"]
    C -->|"Yes"| E["Get availableVariants"]
    
    E --> F["Find current variant index"]
    F --> G["Compute new index"]
    G --> H["setVariant(newVariant)"]
    
    H --> I["Update preferredVariants"]
    I --> J["Dispatch variantChanged signal"]
    
    K["setVariant()"] --> L["Store preference"]
    L --> M["Signal variant changed"]
```

Building variants are defined by each building type and can be:
- Different tiers (e.g., underground belt tier 1/2)
- Different modes (e.g., sender/receiver for underground belts)
- Different configurations (e.g., rotater variants)

Sources: [src/js/game/hud/parts/building_placer_logic.js:491-526](), [src/js/game/buildings/underground_belt.js:14-25]()

### Direction Lock Feature

Direction lock is a specialized placement feature for buildings like belts, allowing easy placement of straight lines:

```mermaid
flowchart TD
    A["Direction Lock Active"] --> B["Last Drag Tile Set"]
    B --> C["Current Direction Lock Corner"]
    C --> D["computeDirectionLockPath()"]
    
    D --> E["Get path from start to corner"]
    E --> F["Get path from corner to end"]
    F --> G["Return complete path"]
    
    H["executeDirectionLockedPlacement()"] --> I["Get path"]
    I --> J["Bulk operation"]
    J --> K["Place buildings along path"]
```

When direction lock is active:
1. The system defines a corner point where the path changes direction
2. Direction is locked to either horizontal or vertical based on initial movement
3. A path is computed from start to corner, then corner to end
4. Buildings are placed along this path

Sources: [src/js/game/hud/parts/building_placer_logic.js:530-624](), [src/js/game/hud/parts/building_placer.js:440-520]()

## Building Registry System

All buildings must be registered in the game's building registry system for them to be available.

```mermaid
flowchart TD
    A["initMetaBuildingRegistry()"] --> B["Define building classes array"]
    B --> C["Call registerBuildingVariants for each"]
    
    D["registerBuildingVariants()"] --> E["Register MetaBuilding in registry"]
    E --> F["Get all variant combinations"]
    F --> G["Register each variant"]
    
    H["initSpriteCache()"] --> I["Loop through all building variants"]
    I --> J["Cache sprites for each variant"]
    J --> K["Build building code cache"]
```

The registration process:
1. All building classes are registered via `registerBuildingVariants()`
2. Each building defines its variants through `getAllVariantCombinations()`
3. Variants are registered with unique internal IDs
4. Sprites for each variant are cached for performance
5. Buildings are accessible through the registry via their ID or class

Sources: [src/js/game/meta_building_registry.js:38-53](), [src/js/game/meta_building_registry.js:55-111](), [src/js/game/meta_building_registry.js:116-134]()

## Creating Custom Buildings

To create a new building type, you must extend the `MetaBuilding` class and implement all required methods. Here's a simplified implementation pattern:

```mermaid
flowchart TD
    A["Extend MetaBuilding"] --> B["Implement getId()"]
    B --> C["Implement getDimensions()"]
    C --> D["Implement setupEntityComponents()"]
    D --> E["Implement updateVariants()"]
    E --> F["Add custom methods"]
    F --> G["Define static getAllVariantCombinations()"]
    G --> H["Register in meta_building_registry.js"]
```

The `MetaUndergroundBeltBuilding` provides a good example of a complete implementation:
- Defines variants (tiers) and rotation variants (sender/receiver)
- Implements custom preview sprites for each variant
- Adds special behavior like orientation flipping after placement
- Implements custom entity component setup
- Provides optimal placement logic to connect matching tunnels

Sources: [src/js/game/buildings/underground_belt.js:38-300](), [src/js/game/meta_building_registry.js:38-53]()

## Building Component Integration

Buildings integrate with the game's component system to define their behavior:

| Component Type | Purpose |
|---------------|---------|
| StaticMapEntity | Core component for all buildings, defines position, rotation, size |
| ItemAcceptor | Defines input slots for items |
| ItemEjector | Defines output slots for items |
| Building-specific | Custom components like Belt, UndergroundBelt, etc. |

When a building is placed:
1. `createEntity()` creates a new entity with the required components
2. `setupEntityComponents()` adds building-specific components
3. `updateVariants()` configures components based on the selected variant and rotation
4. The entity is registered with the entity manager and map

Sources: [src/js/game/meta_building.js:215-230](), [src/js/game/buildings/underground_belt.js:186-299]()

## Visual Preview System

The building placement system provides visual feedback to guide the player:

1. Building preview: Shows how the building will look when placed
2. Placement validity: Green outline for valid placement, red for invalid
3. Connector visualization: Shows connections between buildings with directional arrows
4. Direction lock visualization: Shows the planned path for direction-locked placement
5. Building information: Displays building name, description, and additional statistics

These visual elements help players understand how buildings connect and function together before placement.

Sources: [src/js/game/hud/parts/building_placer.js:238-398](), [src/js/game/hud/parts/building_placer.js:526-683]()

## Summary

The building system forms the foundation of the gameplay experience in shapez.io, allowing players to construct factories by placing and connecting various buildings. The system is designed to be extensible, with a clean separation between building definitions (MetaBuilding), placement logic (HUDBuildingPlacerLogic), visual representation (HUDBuildingPlacer), and game integration (GameLogic).

---

# Page: Belt & Item Transportation

# Belt & Item Transportation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/js/game/belt_path.js
- src/js/game/components/belt.js
- src/js/game/components/item_ejector.js
- src/js/game/components/item_processor.js
- src/js/game/components/underground_belt.js
- src/js/game/shape_definition.js
- src/js/game/shape_definition_manager.js
- src/js/game/systems/belt.js
- src/js/game/systems/item_acceptor.js
- src/js/game/systems/item_ejector.js
- src/js/game/systems/item_processor.js
- src/js/game/systems/item_processor_overlays.js
- src/js/game/systems/underground_belt.js

</details>



This document explains the core transportation system in shapez.io, focusing on how belts transport items throughout the factory and how items move between buildings, belts, and other entities. For information about shape processing, see [Shape Processing](#3.3).

## Overview

The belt transportation system is one of the most critical components of the game, allowing items (shapes, colors, etc.) to move between buildings. It consists of several interconnected systems that handle everything from item movement physics to entity connections and performance optimizations.

```mermaid
graph TD
    subgraph "Core Systems"
        BeltSystem["BeltSystem"]
        EjectorSystem["ItemEjectorSystem"]
        AcceptorSystem["ItemAcceptorSystem"]
        UndergroundBeltSystem["UndergroundBeltSystem"]
        ProcessorSystem["ItemProcessorSystem"]
    end

    subgraph "Core Components"
        BeltComponent["BeltComponent"]
        ItemEjectorComponent["ItemEjectorComponent"]
        ItemAcceptorComponent["ItemAcceptorComponent"]
        UGBeltComponent["UndergroundBeltComponent"]
    end

    subgraph "Core Concepts"
        BeltPath["BeltPath"]
        Items["Items (Shapes, Colors)"]
    end

    BeltSystem --> BeltPath
    BeltSystem --> BeltComponent
    
    EjectorSystem --> ItemEjectorComponent
    EjectorSystem --> BeltPath
    
    AcceptorSystem --> ItemAcceptorComponent
    
    UndergroundBeltSystem --> UGBeltComponent
    UndergroundBeltSystem --> BeltSystem
    
    ProcessorSystem --> EjectorSystem
    
    BeltPath --> Items
```

Sources: [src/js/game/systems/belt.js:26-564](), [src/js/game/belt_path.js:24-788](), [src/js/game/systems/item_ejector.js:17-417](), [src/js/game/systems/item_acceptor.js:9-106](), [src/js/game/systems/underground_belt.js:20-353]()

## Belt Paths

The key optimization in the transportation system is the concept of a `BeltPath`. Instead of managing items on individual belt entities, the game tracks items along continuous paths of connected belts.

### What is a Belt Path?

A belt path is a sequence of connected belt entities that form a continuous transport route. It's implemented in the `BeltPath` class and has these key properties:

- Represents a sequence of connected belt entities
- Manages all items on the path
- Tracks item spacing and progression
- Handles item insertion and removal
- Optimizes performance by treating the entire path as a single entity

```mermaid
classDiagram
    class BeltPath {
        entityPath: Array~Entity~
        items: Array~[number, BaseItem]~
        spacingToFirstItem: number
        totalLength: number
        tryAcceptItem(item)
        update()
        onPathChanged()
        extendOnEnd(entity)
        extendOnBeginning(entity)
    }
    
    class BeltSystem {
        beltPaths: Array~BeltPath~
        addEntityToPaths(entity)
        onEntityAdded(entity)
        onEntityDestroyed(entity)
        findFollowUpEntity(entity)
        findSupplyingEntity(entity)
        recomputeAllBeltPaths()
    }
    
    BeltSystem "1" --> "*" BeltPath: manages
```

Sources: [src/js/game/belt_path.js:24-114](), [src/js/game/systems/belt.js:26-68]()

### How Belt Paths Form

Belt paths are created and managed by the `BeltSystem` through these key processes:

1. **Path Creation**: When a belt is placed, the system checks if it connects to existing belts
2. **Path Extension**: Connected belts extend existing paths rather than create new ones
3. **Path Splitting**: When a belt is removed from the middle of a path, the path splits into two
4. **Path Merging**: When belts connect separate paths, they merge into a single path

```mermaid
graph TD
    subgraph "Belt Path Formation"
        P1["Isolated Belt (Path 1)"]
        P2["Isolated Belt (Path 2)"]
        P3["Connected Belts (Single Path)"]
        P4["Split Path (Path 3 & Path 4)"]
    end

    P1 --"Connect"--> P3
    P2 --"Connect"--> P3
    P3 --"Remove Middle Belt"--> P4
```

Sources: [src/js/game/systems/belt.js:117-216](), [src/js/game/systems/belt.js:269-386](), [src/js/game/belt_path.js:534-607]()

## Item Movement

Once belt paths are established, items move along them according to specific rules.

### How Items Move on Belts

Items on belts are stored and managed by the `BeltPath` class with the following properties:

- Items are stored as pairs of `[distanceToNext, item]`
- The `spacingToFirstItem` tracks space before the first item
- Movement is based on the belt speed defined in hub goals
- Collision avoidance ensures items maintain proper spacing
- Items transfer from one belt to another seamlessly within a path

```mermaid
graph LR
    subgraph "Belt Path Item Movement"
        Start["Belt Path Start"]
        Item1["Item 1"]
        Item2["Item 2"]
        Item3["Item 3"]
        End["Belt Path End"]
    end

    Start --"spacingToFirstItem"--> Item1
    Item1 --"distanceToNext"--> Item2
    Item2 --"distanceToNext"--> Item3
    Item3 --"distanceToNext"--> End
```

Sources: [src/js/game/belt_path.js:124-166](), [src/js/game/belt_path.js:349-419]()

### Item Transfer Between Systems

Items don't just move on belts - they also transfer between buildings and belts:

1. **Building to Belt**: Buildings with `ItemEjectorComponent` eject items onto belts
2. **Belt to Building**: Belts deliver items to buildings with `ItemAcceptorComponent`
3. **Building to Building**: Buildings can directly transfer items if properly aligned

```mermaid
sequenceDiagram
    participant Processor as "ItemProcessor"
    participant Ejector as "ItemEjector"
    participant BeltP as "BeltPath"
    participant Acceptor as "ItemAcceptor"
    participant NextProcessor as "Next ItemProcessor"
    
    Processor->>Ejector: tryEject(item)
    Ejector->>BeltP: tryAcceptItem(item)
    BeltP->>BeltP: update()
    BeltP->>Acceptor: tryAcceptItem(item)
    Acceptor->>NextProcessor: tryTakeItem(item)
```

Sources: [src/js/game/systems/item_ejector.js:138-214](), [src/js/game/belt_path.js:155-166](), [src/js/game/systems/item_processor.js:97-169]()

## Connection Mechanics

The transportation system relies on establishing proper connections between entities.

### Belt-to-Belt Connections

Belts connect to form paths based on their position and orientation:

- A belt can connect to another if its output direction points to the input of another belt
- The `BeltSystem` manages these connections through `findFollowUpEntity` and `findSupplyingEntity`
- When connections change, belt paths are automatically recalculated

```mermaid
graph LR
    subgraph "Belt Connection Logic"
        B1["Belt 1"] 
        B2["Belt 2"]
        B3["Belt 3"]
        B4["Belt 4"]
    end
    
    B1 --"findFollowUpEntity()"--> B2
    B3 --"findSupplyingEntity()"--> B4
```

Sources: [src/js/game/systems/belt.js:362-418](), [src/js/game/systems/belt.js:117-215]()

### Belt-to-Building Connections

Belts connect to buildings through a system of slots:

- Buildings have input slots (`ItemAcceptorComponent`) and output slots (`ItemEjectorComponent`)
- The `ItemEjectorSystem` determines where items can be ejected
- The `ItemAcceptorSystem` determines where items can be accepted
- Connection caches improve performance by storing valid connections

```mermaid
graph TD
    subgraph "Building-Belt Interface"
        Belt1["Belt (input)"]
        Building["Building"]
        Belt2["Belt (output)"]
        AccSlot["ItemAcceptorComponent Slots"]
        EjSlot["ItemEjectorComponent Slots"]
    end
    
    Belt1 --> AccSlot
    AccSlot --> Building
    Building --> EjSlot
    EjSlot --> Belt2
```

Sources: [src/js/game/components/item_acceptor.js](), [src/js/game/components/item_ejector.js:22-154](), [src/js/game/belt_path.js:202-312]()

## Special Transportation Types

### Underground Belts

Underground belts provide a way to cross existing belt paths by tunneling items:

- Underground belts come in pairs: senders and receivers
- The `UndergroundBeltSystem` manages connections between them
- Items "travel" for a certain time based on distance between sender and receiver
- Maximum tunnel distance depends on the belt tier

```mermaid
graph LR
    subgraph "Underground Belt System"
        Sender["Sender Belt"]
        Tunnel["Underground Tunnel"]
        Receiver["Receiver Belt"]
        
        BeltPathA["Belt Path A"]
        BeltPathB["Belt Path B"]
    end
    
    BeltPathA --> Sender
    Sender --> Tunnel
    Tunnel --> Receiver
    Receiver --> BeltPathB
```

Sources: [src/js/game/systems/underground_belt.js:245-328](), [src/js/game/components/underground_belt.js:21-116]()

## Processing Items

Buildings with the `ItemProcessorComponent` process items and then output them:

1. Items are accepted through the `ItemAcceptorComponent`
2. The `ItemProcessorSystem` processes items based on building type
3. Processed items are ejected through the `ItemEjectorComponent`

```mermaid
graph TD
    subgraph "Item Processing Flow"
        BeltIn["Input Belt"]
        Accept["ItemAcceptorComponent"]
        Process["ItemProcessorComponent"]
        Eject["ItemEjectorComponent"]
        BeltOut["Output Belt"]
    end
    
    BeltIn --> Accept
    Accept --> Process
    Process --"Process Items"--> Eject
    Eject --> BeltOut
```

Sources: [src/js/game/systems/item_processor.js:65-642](), [src/js/game/components/item_processor.js:41-144]()

## Technical Implementation Details

### Belt Animation

Belts are visually animated with a multi-frame sprite sequence:

- Different sprites for straight and curved belts
- Animation speed synced with item movement speed
- Simplified rendering mode for low-performance devices

Sources: [src/js/game/systems/belt.js:499-553]()

### Performance Optimizations

The belt system incorporates several optimizations:

1. **Belt Paths**: Treating connected belts as single entities reduces update overhead
2. **Connection Caching**: Cached connections reduce lookups during item transfers
3. **Chunked Updates**: Only visible portions of belts are rendered
4. **Simplified Rendering**: Option to reduce visual effects for performance

Sources: [src/js/game/systems/belt.js:480-492](), [src/js/game/belt_path.js:65-111]()

### Item Representation

Items on belts are represented by:

- Position on the belt path (distance from start)
- Distance to the next item
- Reference to the actual item (shape, color, etc.)

This structure allows for efficient updates and collision avoidance.

Sources: [src/js/game/belt_path.js:74-77](), [src/js/game/belt_path.js:135-166]()

## System Coordination

The belt transportation systems work together through a coordinated update cycle:

1. `BeltSystem` updates all belt paths
2. `BeltPath` moves items along its entity path
3. `ItemEjectorSystem` handles ejecting items from buildings
4. `ItemAcceptorSystem` handles accepting items into buildings
5. `UndergroundBeltSystem` manages tunnels between belts

Each system maintains its own state and communicates with others through well-defined interfaces.

```mermaid
flowchart TD
    subgraph "System Update Cycle"
        A["GameRoot Update"]
        B["BeltSystem Update"]
        C["ItemEjectorSystem Update"]
        D["ItemAcceptorSystem Update"]
        E["UndergroundBeltSystem Update"]
        F["ItemProcessorSystem Update"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    
    B <-.-> C
    C <-.-> D
    D <-.-> F
    E <-.-> B
```

Sources: [src/js/game/systems/belt.js:480-492](), [src/js/game/systems/item_ejector.js:138-214](), [src/js/game/systems/item_acceptor.js:17-56](), [src/js/game/systems/underground_belt.js:224-238](), [src/js/game/systems/item_processor.js:97-169]()

## Conclusion

The belt and item transportation system forms the backbone of shapez.io's gameplay, allowing items to flow through the factory. Its modular design, with separate systems for different aspects of transportation, enables complex factory layouts while maintaining good performance. Understanding how belts connect and transport items is crucial for both players and developers working with the codebase.

---

# Page: Shape Processing

# Shape Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- res/ui/icons/blueprint_marker_inverted.png
- res/ui/icons/current_goal_marker_inverted.png
- src/css/ingame_hud/unlock_notification.scss
- src/js/game/belt_path.js
- src/js/game/buildings/rotater.js
- src/js/game/components/belt.js
- src/js/game/components/item_ejector.js
- src/js/game/components/item_processor.js
- src/js/game/components/underground_belt.js
- src/js/game/hub_goals.js
- src/js/game/hud/parts/unlock_notification.js
- src/js/game/shape_definition.js
- src/js/game/shape_definition_manager.js
- src/js/game/systems/belt.js
- src/js/game/systems/item_acceptor.js
- src/js/game/systems/item_ejector.js
- src/js/game/systems/item_processor.js
- src/js/game/systems/item_processor_overlays.js
- src/js/game/systems/underground_belt.js
- src/js/game/tutorial_goals.js
- src/js/game/tutorial_goals_mappings.js

</details>



This page documents the shape processing system in shapez.io, which encompasses how shapes are defined, represented, and transformed through various operations. For information about how shapes are transported around the factory, see [Belt & Item Transportation](#3.2).

## Shape Definition System

Shapes in shapez.io are represented by the `ShapeDefinition` class. A shape consists of layers stacked on top of each other, with each layer divided into four quadrants.

### Shape Structure

```mermaid
graph TD
    subgraph "Shape Definition"
        SD["ShapeDefinition"] --> L1["Layer 1 (Bottom)"]
        SD --> L2["Layer 2"]
        SD --> L3["Layer 3"]
        SD --> L4["Layer 4 (Top)"]
        
        subgraph "Layer Structure"
            L1 --> Q1["Quadrant TR (0)"]
            L1 --> Q2["Quadrant BR (1)"]
            L1 --> Q3["Quadrant BL (2)"]
            L1 --> Q4["Quadrant TL (3)"]
            
            Q1 --> SS1["SubShape"]
            Q1 --> C1["Color"]
            
            SS1 --> SST["Types:
                rect
                circle
                star
                windmill"]
                
            C1 --> CT["Colors:
                red, green, blue
                yellow, purple, cyan
                white, uncolored"]
        end
    end
```

Sources: [src/js/game/shape_definition.js:32-67](). [src/js/game/shape_definition.js:371-469]().

Each shape can have up to 4 layers, and each layer contains 4 quadrants (TR, BR, BL, TL). Each quadrant can contain:
- A sub-shape (rect, circle, star, or windmill)
- A color (red, green, blue, yellow, purple, cyan, white, or uncolored)

Quadrants may also be empty, and layers with all empty quadrants are removed automatically.

### Shape Encoding

Shapes are encoded as short keys for efficient storage and serialization:

```
<Layer1>:<Layer2>:...<LayerN>
```

Each layer is represented by 8 characters, 2 for each quadrant. The first character defines the shape type, and the second the color.

Example: `CrCrCrCr` represents a single layer with a red circle in each quadrant.

```
C = Circle, r = red
R = Rectangle, g = green
S = Star, b = blue
W = Windmill, y = yellow
- = Empty, u = uncolored
```

Sources: [src/js/game/shape_definition.js:137-169](). [src/js/game/shape_definition.js:265-290]().

### Shape Hash Generation

Shapes are uniquely identified by their hash, which is the serialized short key. This hash is used for caching and quickly determining if two shapes are identical.

```mermaid
flowchart LR
    A["Shape Definition"] -->|"getHash()"| B["Generate Layer Representation"]
    B --> C["Combine Layer Strings with ':' Separator"]
    C --> D["Cache Hash Value"]
    D --> E["Return Hash"]
```

Sources: [src/js/game/shape_definition.js:265-290]().

## Shape Operations

The `ShapeDefinitionManager` handles all operations on shapes, including cutting, rotating, stacking, and painting. These operations correspond to the buildings in the game.

### Core Shape Operations

```mermaid
graph TD
    ShapeDefinitionManager --> Cut["Cut Operations"]
    ShapeDefinitionManager --> Rotate["Rotate Operations"]
    ShapeDefinitionManager --> Stack["Stack Operation"]
    ShapeDefinitionManager --> Paint["Paint Operations"]
    
    Cut --> CutHalf["shapeActionCutHalf()"]
    Cut --> CutQuad["shapeActionCutQuad()"]
    
    Rotate --> RotateCW["shapeActionRotateCW()"]
    Rotate --> RotateCCW["shapeActionRotateCCW()"]
    Rotate --> Rotate180["shapeActionRotate180()"]
    
    Stack --> StackAction["shapeActionStack()"]
    
    Paint --> PaintColor["shapeActionPaintWith()"]
    Paint --> PaintQuad["shapeActionPaintWith4Colors()"]
    
    subgraph "Operation Caching System"
        OPS["operationCache"] --> CacheKey["Generate Operation Key"]
        CacheKey --> CheckCache["Check If Operation Exists"]
        CheckCache -->|"Yes"| ReturnCached["Return Cached Result"]
        CheckCache -->|"No"| PerformOperation["Perform Operation"]
        PerformOperation --> CacheResult["Cache Result"]
        CacheResult --> RegisterDefinition["Register/Return Definition"]
    end
```

Sources: [src/js/game/shape_definition_manager.js:91-255]().

The manager caches operations to avoid redundant calculations. When an operation is requested, it:
1. Checks if the same operation was performed before
2. If yes, returns the cached result
3. If no, performs the operation, caches the result, and returns it

### Cutting Operations

- **Half Cut**: Splits a shape into left and right halves
- **Quad Cut**: Splits a shape into its four individual quadrants

Sources: [src/js/game/shape_definition_manager.js:91-128](). [src/js/game/shape_definition.js:470-491]().

### Rotation Operations

- **Rotate CW**: Rotates a shape 90 degrees clockwise
- **Rotate CCW**: Rotates a shape 90 degrees counter-clockwise
- **Rotate 180**: Rotates a shape 180 degrees

Sources: [src/js/game/shape_definition_manager.js:129-184](). [src/js/game/shape_definition.js:492-532]().

### Stacking Operation

Combines two shapes by placing one on top of the other, producing a shape with more layers.

Sources: [src/js/game/shape_definition_manager.js:185-204](). [src/js/game/shape_definition.js:533-567]().

### Painting Operations

- **Paint with Color**: Applies a single color to an entire shape
- **Paint with 4 Colors**: Applies different colors to each quadrant

Sources: [src/js/game/shape_definition_manager.js:205-241](). [src/js/game/shape_definition.js:568-631]().

## Item Processing System 

The shape processing buildings (cutters, rotaters, etc.) all use the `ItemProcessorSystem` to transform shapes.

```mermaid
graph TD
    IPS["ItemProcessorSystem"] --> Update["update()"]
    Update --> CheckProcessing["canProcess()"]
    CheckProcessing -->|"Can Process"| StartCharge["startNewCharge()"]
    StartCharge --> CallHandler["Call Handler Function"]
    
    subgraph "Processing Handlers"
        Handlers["handlers Dictionary"] --> PCutter["process_CUTTER()"]
        Handlers --> PCutterQuad["process_CUTTER_QUAD()"]
        Handlers --> PRotater["process_ROTATER()"]
        Handlers --> PRotaterCCW["process_ROTATER_CCW()"]
        Handlers --> PRotater180["process_ROTATER_180()"]
        Handlers --> PStacker["process_STACKER()"]
        Handlers --> PPainter["process_PAINTER()"]
        Handlers --> PPainterDouble["process_PAINTER_DOUBLE()"]
        Handlers --> PPainterQuad["process_PAINTER_QUAD()"]
    end
    
    CallHandler --> ShapeDefManager["Use ShapeDefinitionManager"]
    ShapeDefManager --> ProduceItems["Produce Output Items"]
    ProduceItems --> QueueForEjection["Queue for Ejection"]
```

Sources: [src/js/game/systems/item_processor.js:65-95](). [src/js/game/systems/item_processor.js:98-169]().

### Processing Components

Each shape processing building has these key components:

- **ItemProcessor**: Handles the processing logic
- **ItemAcceptor**: Accepts input items
- **ItemEjector**: Ejects processed items

When an entity processes a shape, it:
1. Collects input items until it has enough
2. Performs the specific operation (cut, rotate, etc.)
3. Queues output items for ejection
4. Ejects the items when possible

Sources: [src/js/game/components/item_processor.js:41-143](). [src/js/game/systems/item_processor.js:98-169]().

## Specific Shape Processors

### Cutters

```mermaid
flowchart TD
    A["Input Shape"] --> B["Cutter Processor"]
    B --> C["Call ShapeDefMgr.shapeActionCutHalf()"]
    C --> D1["Left Half Output"]
    C --> D2["Right Half Output"]
    
    E["Input Shape"] --> F["Quad Cutter Processor"]
    F --> G["Call ShapeDefMgr.shapeActionCutQuad()"]
    G --> H1["Quadrant 1 Output"]
    G --> H2["Quadrant 2 Output"]
    G --> H3["Quadrant 3 Output"]
    G --> H4["Quadrant 4 Output"]
```

Sources: [src/js/game/systems/item_processor.js:364-414]().

### Rotaters

```mermaid
flowchart TD
    A["Input Shape"] --> B["Rotater CW"]
    B --> C["Call ShapeDefMgr.shapeActionRotateCW()"]
    C --> D["Rotated Output"]
    
    E["Input Shape"] --> F["Rotater CCW"]
    F --> G["Call ShapeDefMgr.shapeActionRotateCCW()"]
    G --> H["Rotated Output"]
    
    I["Input Shape"] --> J["Rotater 180°"]
    J --> K["Call ShapeDefMgr.shapeActionRotate180()"]
    K --> L["Rotated Output"]
```

Sources: [src/js/game/systems/item_processor.js:416-456](). [src/js/game/buildings/rotater.js:144-162]().

### Stacker

```mermaid
flowchart TD
    A1["Upper Input Shape"] --> B["Stacker Processor"]
    A2["Lower Input Shape"] --> B
    B --> C["Call ShapeDefMgr.shapeActionStack()"]
    C --> D["Stacked Output Shape"]
```

Sources: [src/js/game/systems/item_processor.js:458-476]().

### Painters

```mermaid
flowchart TD
    subgraph "Regular Painter"
        A1["Shape Input"] --> B["Painter Processor"]
        A2["Color Input"] --> B
        B --> C["Call ShapeDefMgr.shapeActionPaintWith()"]
        C --> D["Painted Output"]
    end
    
    subgraph "Double Painter"
        E1["Shape Input 1"] --> F["Double Painter"]
        E2["Shape Input 2"] --> F
        E3["Color Input"] --> F
        F --> G1["Call ShapeDefMgr.shapeActionPaintWith() for Shape 1"]
        F --> G2["Call ShapeDefMgr.shapeActionPaintWith() for Shape 2"]
        G1 --> H1["Painted Output 1"]
        G2 --> H2["Painted Output 2"]
    end
    
    subgraph "Quad Painter"
        I1["Shape Input"] --> J["Quad Painter"]
        I2["Color Input 1"] --> J
        I3["Color Input 2"] --> J
        I4["Color Input 3"] --> J
        I5["Color Input 4"] --> J
        J --> K["Call ShapeDefMgr.shapeActionPaintWith4Colors()"]
        K --> L["Quad-Painted Output"]
    end
```

Sources: [src/js/game/systems/item_processor.js:508-579]().

## Hub Delivery System

The final destination for processed shapes is the hub, which accepts shapes to complete goals and unlock new buildings.

```mermaid
flowchart TD
    A["Process Shapes"] --> B["Transport to Hub"]
    B --> C["Hub Processor Component"]
    C --> D["handleDefinitionDelivered()"]
    D --> E["Check if Shape Matches Goal"]
    E -->|"Yes"| F["Increment Progress Toward Goal"]
    F -->|"Goal Complete"| G["Unlock Next Level/Reward"]
    G --> H["Show Unlock Notification"]
```

The hub's process_HUB function calls `handleDefinitionDelivered()` on the `HubGoals` class, which tracks goal completion and unlocks rewards.

Sources: [src/js/game/systems/item_processor.js:598-613](). [src/js/game/hub_goals.js:217-235](). [src/js/game/hud/parts/unlock_notification.js:58-70]().

## Shape Visualization & Rendering

Shapes are rendered in the game using canvas operations. The `ShapeDefinition` class contains methods to draw shapes at various sizes and contexts.

```mermaid
flowchart TD
    A["ShapeDefinition"] --> B["drawCentered()"]
    B --> C["Get/Create Buffer"]
    C --> D["internalGenerateShapeBuffer()"]
    
    A --> E["drawFullSizeOnCanvas()"]
    E --> D
    
    A --> F["generateAsCanvas()"]
    F --> D
    
    D --> G["Transform & Scale Context"]
    G --> H["Draw Background Circle"]
    H --> I["For Each Layer"]
    I --> J["For Each Quadrant"]
    J --> K["If Quadrant Not Empty"]
    K --> L["Draw SubShape with Color"]
```

Sources: [src/js/game/shape_definition.js:292-464]().

## Conclusion

The shape processing system is a core mechanic in shapez.io, allowing players to transform shapes through cutting, rotating, stacking, and painting operations. These operations are implemented at a low level in the `ShapeDefinitionManager` and utilized by buildings through the `ItemProcessorSystem`. Understanding this system is crucial for effective factory design and progression through the game's goals.

---

# Page: Hub Goals & Progression

# Hub Goals & Progression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- res/ui/icons/blueprint_marker_inverted.png
- res/ui/icons/current_goal_marker_inverted.png
- src/css/ingame_hud/standalone_advantages.scss
- src/css/ingame_hud/unlock_notification.scss
- src/css/main.scss
- src/css/states/main_menu.scss
- src/js/core/config.js
- src/js/game/buildings/rotater.js
- src/js/game/hub_goals.js
- src/js/game/hud/parts/standalone_advantages.js
- src/js/game/hud/parts/unlock_notification.js
- src/js/game/hud/parts/watermark.js
- src/js/game/modes/levels.js
- src/js/game/modes/regular.js
- src/js/game/tutorial_goals.js
- src/js/game/tutorial_goals_mappings.js
- src/js/platform/browser/game_analytics.js
- src/js/states/main_menu.js
- translations/base-en.yaml

</details>



This document explains the hub goals system in shapez.io, which drives player progression through the game by challenging players to deliver specific shapes to the hub. For information about how shapes are processed and defined, see [Shape Processing](#3.3).

## Purpose of the Hub Goals System

The Hub Goals system serves as the primary progression mechanic in shapez.io. It:

1. Tracks which level the player is currently on
2. Defines which shape must be delivered to advance
3. Records how many shapes of each type have been stored
4. Manages unlocking new buildings and features as rewards
5. Handles the upgrade system for improving building performance
6. Determines when the player enters freeplay mode

```mermaid
graph TD
    subgraph "Hub Goals System"
        HubGoals["HubGoals Class"] -->|tracks| CurrentLevel["Current Level"]
        HubGoals -->|defines| CurrentGoal["Current Goal Shape"]
        HubGoals -->|stores| ShapeInventory["Shape Inventory"]
        HubGoals -->|manages| Upgrades["Upgrade Levels"]
        HubGoals -->|unlocks| Rewards["Building Rewards"]
        HubGoals -->|checks| FreeplayMode["Freeplay Status"]
    end

    Player -->|"delivers shapes to"| Hub["Hub Building"]
    Hub -->|"sends to"| HubGoals
    
    GameMode["Game Mode"] -->|"provides"| LevelDefinitions["Level Definitions"]
    LevelDefinitions -->|"used by"| HubGoals
    
    HubGoals -->|"signals"| RewardUnlock["Unlock Notifications"]
    
    HubGoals -->|"references"| ShapeDefinitionManager["Shape Definition Manager"]
```

Sources: [src/js/game/hub_goals.js:1-50](). [src/js/game/modes/regular.js:1-40]().

## Core Components

### HubGoals Class

The `HubGoals` class is the central manager for the game's progression system. It's responsible for tracking the player's current level, storing delivered shapes, managing upgrades, and determining what needs to be delivered next.

Key properties of the `HubGoals` class:

| Property | Type | Purpose |
|----------|------|---------|
| `level` | number | Current level the player is on |
| `storedShapes` | Object | Maps shape hashes to quantities stored |
| `upgradeLevels` | Object | Maps upgrade IDs to their current levels |
| `upgradeImprovements` | Object | Maps upgrade IDs to their improvement multipliers |
| `gainedRewards` | Object | Maps reward IDs to how many times unlocked |
| `currentGoal` | Object | Current shape, required amount and reward |

Sources: [src/js/game/hub_goals.js:14-125](). 

### Level Structure

Each level in shapez.io is defined by:

1. A **goal shape** that must be delivered
2. A **required amount** of that shape
3. A **reward** that unlocks when completed
4. Optional flag for **throughput only** goals (measuring production rate)

```mermaid
classDiagram
    class LevelDefinition {
        shape: String
        required: Number
        reward: enumHubGoalRewards
        throughputOnly?: Boolean
    }
    
    class HubGoal {
        definition: ShapeDefinition
        required: Number
        reward: String
        throughputOnly: Boolean
    }
    
    GameMode --> "n" LevelDefinition: defines
    LevelDefinition --> HubGoals: used by
    HubGoals --> HubGoal: creates
    ShapeDefinition --> HubGoal: references
```

Sources: [src/js/game/modes/regular.js:42-61](). [src/js/game/hub_goals.js:234-261]().

## Level Progression Flow

The progression flow in shapez.io follows this sequence:

```mermaid
sequenceDiagram
    participant Player
    participant Hub as "Hub Building"
    participant HubGoals
    participant GameMode
    participant UnlockNotification
    
    HubGoals->>GameMode: getLevelDefinitions()
    GameMode-->>HubGoals: return level definitions
    HubGoals->>HubGoals: computeNextGoal()
    
    loop Until Goal Completed
        Player->>Hub: Deliver shape
        Hub->>HubGoals: handleDefinitionDelivered(shape)
        HubGoals->>HubGoals: storedShapes[hash]++
        HubGoals->>HubGoals: Check if goal completed
    end
    
    HubGoals->>HubGoals: onGoalCompleted()
    HubGoals->>HubGoals: level++
    HubGoals->>HubGoals: Update gainedRewards
    HubGoals->>HubGoals: computeNextGoal()
    HubGoals->>UnlockNotification: showForLevel(level, reward)
    UnlockNotification->>Player: Display reward notification
```

Sources: [src/js/game/hub_goals.js:219-276](). [src/js/game/hud/parts/unlock_notification.js:54-70]().

### Goal Completion Process

When a player delivers shapes to the hub:

1. The shape is added to the player's inventory via `handleDefinitionDelivered()`
2. The system checks if enough shapes have been delivered to complete the goal
3. If completed, `onGoalCompleted()` is called which:
   - Records the reward as gained
   - Increments the level
   - Computes the next goal
   - Dispatches the `storyGoalCompleted` signal
4. The HUD displays an unlock notification showing the reward

Sources: [src/js/game/hub_goals.js:219-276](). [src/js/game/hud/parts/unlock_notification.js:54-188]().

## Reward System

Rewards are unlocked when completing levels and typically provide new buildings or building variants.

### Reward Types

The game defines various rewards through the `enumHubGoalRewards` enum:

| Reward Category | Examples |
|-----------------|----------|
| Buildings | `reward_cutter_and_trash`, `reward_painter`, `reward_stacker` |
| Building Variants | `reward_rotater_ccw`, `reward_painter_double` |
| Game Features | `reward_blueprints`, `reward_freeplay` |
| Special Rewards | `reward_wires_painter_and_levers` |

Rewards are mapped to actual game content through the `enumHubGoalRewardsToContentUnlocked` mapping, which associates each reward with the building classes and variants it unlocks.

Sources: [src/js/game/tutorial_goals.js:1-39](). [src/js/game/tutorial_goals_mappings.js:20-68]().

### Building Unlocking

Buildings check if they're unlocked through the `isRewardUnlocked()` method:

```javascript
// Example from MetaRotaterBuilding
getIsUnlocked(root) {
    return root.hubGoals.isRewardUnlocked(enumHubGoalRewards.reward_rotater);
}
```

Building variants are unlocked similarly:

```javascript
// Example from MetaRotaterBuilding
getAvailableVariants(root) {
    let variants = [defaultBuildingVariant];
    if (root.hubGoals.isRewardUnlocked(enumHubGoalRewards.reward_rotater_ccw)) {
        variants.push(enumRotaterVariants.ccw);
    }
    // ...other variants
    return variants;
}
```

Sources: [src/js/game/buildings/rotater.js:90-107](). [src/js/game/hub_goals.js:192-212]().

## Upgrade System

The upgrade system allows players to improve various aspects of their buildings by spending shapes.

### Upgrade Categories

The game has several upgrade categories:

1. **Belt** - Improves belt, distributor, and tunnel speeds
2. **Miner** - Improves extraction speed
3. **Processors** - Improves cutting, rotating, and stacking speed
4. **Painting** - Improves mixing and painting speed

Each category has multiple tiers with increasingly expensive requirements.

```mermaid
graph TD
    subgraph "Upgrade System"
        UpgradeShop["Upgrade Shop UI"] -->|attempts| TryUnlock["tryUnlockUpgrade()"]
        TryUnlock -->|checks| CanUnlock["canUnlockUpgrade()"]
        
        CanUnlock -->|verifies| Requirements["Shape Requirements"]
        Requirements -->|checks against| StoredShapes["storedShapes Inventory"]
        
        TryUnlock -->|if successful| IncreaseTier["Increase upgradeLevels"]
        IncreaseTier -->|updates| ImprovementMultiplier["upgradeImprovements"]
        
        ImprovementMultiplier -->|affects| GameSpeeds["Building Performance"]
    end
    
    GameSpeeds -->|improves| BeltSpeed["Belt Speed"]
    GameSpeeds -->|improves| MinerSpeed["Miner Speed"]
    GameSpeeds -->|improves| ProcessorSpeed["Processor Speed"]
```

Sources: [src/js/game/hub_goals.js:285-365](). [src/js/game/modes/regular.js:75-294]().

### Upgrade Structure

Upgrades are defined in tiers with increasing requirements:

```javascript
// Example belt upgrade structure (simplified)
belt: [
    {
        required: [{ shape: "CuCuCuCu", amount: 30 }],
    },
    {
        required: [{ shape: "--CuCu--", amount: 500 }],
    },
    // Additional tiers...
]
```

Each upgrade tier:
- Has one or more required shapes and amounts
- Provides an improvement multiplier
- May require previous tier shapes (unless excludePrevious is true)

Sources: [src/js/game/modes/regular.js:107-239]().

### Upgrade Effects

Upgrades improve the performance of various building types:

```javascript
// Example of how the belt speed is calculated
getBeltBaseSpeed() {
    if (this.root.gameMode.throughputDoesNotMatter()) {
        return globalConfig.beltSpeedItemsPerSecond * globalConfig.puzzleModeSpeed;
    }
    return globalConfig.beltSpeedItemsPerSecond * this.upgradeImprovements.belt;
}
```

Sources: [src/js/game/hub_goals.js:482-513]().

## Game Modes and Progression Differences

The game has different progression paths depending on the version:

### Demo Version

- Limited to approximately 8-9 levels
- Lower shape requirements
- Ends with a prompting to purchase the full game

### Full Version

- Contains 26+ levels with increasingly complex shapes
- Includes all building types and variants
- Provides access to wires and blueprint features
- Continues into freeplay mode after completing all levels

Sources: [src/js/game/modes/levels.js:18-86](). [src/js/game/modes/levels.js:164-567]().

## Freeplay Mode

After completing all predefined levels, the game enters "freeplay mode" where:

1. The system procedurally generates increasingly complex shapes as goals
2. The goals focus on throughput rather than quantity
3. Requirements gradually increase with each level

```javascript
// Example of freeplay goal generation
this.currentGoal = {
    definition: this.computeFreeplayShape(this.level),
    required: Math.min(200, Math.floor(4 + (this.level - 27) * 0.25)),
    reward: enumHubGoalRewards.no_reward_freeplay,
    throughputOnly: true,
};
```

The `computeFreeplayShape()` method generates random shapes with:
- Increasing complexity based on level
- 2-4 layers depending on level
- Random colors from a cohesive set
- Various symmetry patterns

Sources: [src/js/game/hub_goals.js:366-479]().

## UI Integration

The hub goals system integrates with several UI components:

1. **Unlock Notification** - Shows when new content is unlocked
2. **Shop** - Displays available upgrades and their costs
3. **Standalone Advantages** - For demo versions, shows benefits of full version
4. **Watermark** - In demo, shows the demo status

Sources: [src/js/game/hud/parts/unlock_notification.js:14-189](). [src/js/game/hud/parts/standalone_advantages.js:9-160](). [src/js/game/hud/parts/watermark.js:6-49]().

## Technical Implementation

The `HubGoals` class extends `BasicSerializableObject` to allow saving and loading state. The key methods include:

- `handleDefinitionDelivered()` - Processes shapes delivered to the hub
- `computeNextGoal()` - Sets up the next goal based on current level
- `onGoalCompleted()` - Handles level completion logic
- `tryUnlockUpgrade()` - Handles upgrade purchases
- `computeFreeplayShape()` - Generates procedural shapes for freeplay

The system dispatches several signals for UI components to listen to:
- `storyGoalCompleted` - When a level is completed
- `upgradePurchased` - When an upgrade is bought
- `shapeDelivered` - When a shape is delivered to the hub

Sources: [src/js/game/hub_goals.js:14-568]().

---

# Page: User Interface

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

# Page: HUD Components

# HUD Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/css/common.scss
- src/css/ingame_hud/building_placer.scss
- src/css/ingame_hud/buildings_toolbar.scss
- src/css/ingame_hud/dialogs.scss
- src/css/ingame_hud/interactive_tutorial.scss
- src/css/ingame_hud/pinned_shapes.scss
- src/css/ingame_hud/shop.scss
- src/css/ingame_hud/waypoints.scss
- src/css/states/ingame.scss
- src/css/states/settings.scss
- src/css/textual_game_state.scss
- src/css/variables.scss
- src/js/game/game_loading_overlay.js
- src/js/game/hud/hud.js
- src/js/game/hud/parts/interactive_tutorial.js
- src/js/game/hud/parts/pinned_shapes.js
- src/js/game/hud/parts/shop.js
- src/js/game/hud/parts/waypoints.js

</details>



This page documents the HUD (Heads-Up Display) components system in shapez.io, which manages all user interface elements displayed during gameplay. For information about the specific building placement UI, see [Building Placement UI](#4.2).

## Overview

The HUD system in shapez.io provides all in-game interface elements that allow players to interact with the game. It consists of multiple specialized components that handle various aspects of the user interface, from building selection to shape management and upgrades.

```mermaid
graph TD
    GameRoot --> GameHUD["GameHUD"]
    GameHUD --> |"contains"| HUDParts["HUD Parts"]
    
    HUDParts --> BuildingsToolbar["Buildings Toolbar"]
    HUDParts --> BuildingPlacer["Building Placer"]
    HUDParts --> BlueprintPlacer["Blueprint Placer"]
    HUDParts --> ShapeTooltip["Shape Tooltip"]
    HUDParts --> SettingsMenu["Settings Menu"]
    HUDParts --> PinnedShapes["Pinned Shapes"]
    HUDParts --> ModalDialogs["Modal Dialogs"]
    HUDParts --> Shop["Shop"]
    HUDParts --> Waypoints["Waypoints"]
    
    GameHUD --> |"manages"| Signals
    Signals --> BuildingSelectedSignal["Building Selected Signal"]
    Signals --> ShapePinSignal["Shape Pin Signal"]
    Signals --> NotificationSignal["Notification Signal"]
    Signals --> BlueprintSignal["Blueprint Signal"]
```

Sources: [src/js/game/hud/hud.js:24-237]()

## Main HUD Structure

The `GameHUD` class serves as the central manager for all HUD components. It initializes, updates, and manages the lifecycle of individual HUD parts.

### Initialization and Lifecycle

When a game is started, the HUD system:

1. Creates signal channels for communication between components
2. Initializes all HUD components (called "parts")
3. Attaches component elements to the DOM
4. Sets up key bindings for HUD interaction

During gameplay, the HUD:
- Updates all components on each frame
- Renders components in a specific order
- Handles user interactions via signals

```mermaid
sequenceDiagram
    participant GameRoot
    participant GameHUD
    participant HUDParts
    participant DOM
    
    GameRoot->>GameHUD: initialize()
    GameHUD->>GameHUD: Create signals
    GameHUD->>HUDParts: Create elements (createElements)
    HUDParts->>DOM: Append to document fragment
    GameHUD->>DOM: Append fragment to document.body
    GameHUD->>HUDParts: Initialize components
    
    loop Game Loop
        GameRoot->>GameHUD: update()
        GameHUD->>HUDParts: update()
        GameRoot->>GameHUD: draw(parameters)
        GameHUD->>HUDParts: draw(parameters)
    end
    
    GameRoot->>GameHUD: cleanup()
    GameHUD->>HUDParts: cleanup()
    GameHUD->>GameHUD: Remove signal handlers
```

Sources: [src/js/game/hud/hud.js:32-115](), [src/js/game/hud/hud.js:172-235]()

### HUD Parts Structure

Each HUD component (part) follows a common structure:

1. Extends `BaseHUDPart`
2. Implements methods for element creation, initialization, updating, and cleanup
3. Communicates with other parts through signals
4. Can modify game state through the `root` reference

| Method | Purpose |
|--------|---------|
| `createElements(parent)` | Creates DOM elements for the component |
| `initialize()` | Sets up event handlers and initializes state |
| `update()` | Called each frame to update the component state |
| `draw(parameters)` | Renders canvas elements if needed |
| `cleanup()` | Removes event handlers and cleans up resources |

Sources: [src/js/game/hud/hud.js:24-237]()

## Key HUD Components

### Buildings Toolbar

The buildings toolbar displays building options at the bottom of the screen, allowing players to select buildings for placement.

Key features:
- Displays primary and secondary building rows
- Highlights available/unlocked buildings
- Shows keybindings for quick selection
- Visually indicates the currently selected building

Sources: [src/css/ingame_hud/buildings_toolbar.scss:1-185]()

### Building Placer

Handles the visual feedback and placement logic when placing buildings.

Key features:
- Shows building preview at cursor position
- Displays information about the selected building
- Indicates valid/invalid placement positions
- Shows available building variants and rotations

Sources: [src/css/ingame_hud/building_placer.scss:1-194]()

### Pinned Shapes

Displays shapes that have been pinned to the screen for easier tracking.

```mermaid
graph TD
    PinnedShapes["HUDPinnedShapes"]
    PinnedShapes --> |"manages"| PinnedShapesList["Pinned Shapes List"]
    PinnedShapes --> |"tracks"| Handles["Shape Handles"]
    
    Handles --> |"contains"| ShapeKey["Shape Key"]
    Handles --> |"contains"| Definition["Shape Definition"]
    Handles --> |"contains"| AmountLabel["Amount Label"]
    Handles --> |"contains"| Element["DOM Element"]
    
    PinnedShapes --> |"responds to"| ShapePinSignal["Shape Pin Signal"]
    PinnedShapes --> |"responds to"| ShapeUnpinSignal["Shape Unpin Signal"]
    
    PinnedShapes --> |"pins"| GoalShape["Current Goal Shape"]
    PinnedShapes --> |"pins"| BlueprintShape["Blueprint Shape"]
    PinnedShapes --> |"pins"| CustomShapes["User-Pinned Shapes"]
```

Key features:
- Shows current goal shape prominently
- Displays blueprint shape when unlocked
- Allows pinning/unpinning custom shapes
- Shows current quantity of each shape
- Highlights completed shapes

Sources: [src/js/game/hud/parts/pinned_shapes.js:10-334](), [src/css/ingame_hud/pinned_shapes.scss:1-156]()

### Shop

Displays available upgrades that can be purchased with shapes.

Key features:
- Lists all available upgrades with their current tier
- Shows shape requirements for each upgrade
- Indicates progress toward each requirement
- Allows purchasing upgrades when requirements are met
- Displays upgraded stats for each improvement

Sources: [src/js/game/hud/parts/shop.js:10-255](), [src/css/ingame_hud/shop.scss:1-335]()

### Waypoints

Allows players to mark and navigate to important locations on the map.

```mermaid
graph TD
    WaypointsHUD["HUDWaypoints"]
    WaypointsHUD --> |"manages"| WaypointsList["Waypoints List"]
    WaypointsHUD --> |"displays"| WaypointElements["Waypoint DOM Elements"]
    
    WaypointsList --> |"contains"| Waypoint["Waypoint"]
    
    Waypoint --> |"has"| Label["Label/Name"]
    Waypoint --> |"has"| Center["Map Position"]
    Waypoint --> |"has"| ZoomLevel["Zoom Level"]
    Waypoint --> |"has"| Layer["Game Layer"]
    
    WaypointsHUD --> |"adds"| HubWaypoint["Hub Waypoint"]
    WaypointsHUD --> |"adds"| CustomWaypoints["Custom Waypoints"]
    
    WaypointsHUD --> |"provides"| CreateMarker["Create Marker"]
    WaypointsHUD --> |"provides"| DeleteMarker["Delete Marker"]
    WaypointsHUD --> |"provides"| NavigateTo["Navigate To Waypoint"]
```

Key features:
- Automatically adds a waypoint for the hub
- Allows creating custom waypoints at any location
- Supports using shape codes as waypoint labels
- Displays waypoints on the map overview
- Provides quick navigation to marked locations

Sources: [src/js/game/hud/parts/waypoints.js:1-650](), [src/css/ingame_hud/waypoints.scss:1-122]()

### Modal Dialogs

Handles popup dialogs for interactions that require player input or confirmation.

Key features:
- Displays confirmation dialogs
- Shows forms for user input
- Manages modal state (blocking other interactions)
- Supports different button types (OK, Cancel, etc.)
- Handles dialog animations and transitions

Sources: [src/css/ingame_hud/dialogs.scss:1-307]()

### Interactive Tutorial

Provides in-game guidance for new players through step-by-step instructions.

Key features:
- Shows contextual hints based on player progress
- Highlights relevant UI elements
- Displays animated GIFs to demonstrate mechanics
- Automatically detects completion of tutorial steps
- Progresses through multiple levels of tutorial content

Sources: [src/js/game/hud/parts/interactive_tutorial.js:1-445](), [src/css/ingame_hud/interactive_tutorial.scss:1-59]()

## Communication Between Components

HUD components communicate with each other and with the game using a signal system. The main signals include:

| Signal | Purpose |
|--------|---------|
| `buildingSelectedForPlacement` | Notifies when a building is selected for placement |
| `shapePinRequested` | Requests to pin a shape to the sidebar |
| `shapeUnpinRequested` | Requests to unpin a shape from the sidebar |
| `notification` | Displays a notification message |
| `buildingsSelectedForCopy` | Notifies when buildings are selected for copying |
| `pasteBlueprintRequested` | Requests to paste a copied blueprint |
| `viewShapeDetailsRequested` | Requests to show detailed information about a shape |

Sources: [src/js/game/hud/hud.js:35-46]()

## HUD Component Registration and Loading

The HUD system automatically loads components based on game settings and mode:

```mermaid
flowchart TD
    Initialize["Initialize HUD"]
    Initialize --> CreateSignals["Create Signal Channels"]
    Initialize --> CreateParts["Create Core HUD Parts"]
    
    CreateParts --> MandatoryParts["Add Mandatory Parts:
    - Buildings Toolbar
    - Building Placer
    - Blueprint Placer
    - Shape Tooltip
    - Settings Menu
    - Modal Dialogs"]
    
    CreateParts --> CheckDev{"Is Dev Mode?"}
    CheckDev -->|"Yes"| AddDebugParts["Add Debug Parts:
    - Entity Debugger
    - Changes Debugger"]
    
    CreateParts --> CheckSettings{"Check Game Settings"}
    CheckSettings -->|"Vignette Enabled"| AddVignette["Add Vignette Overlay"]
    CheckSettings -->|"Color Blind Enabled"| AddColorBlind["Add Color Blind Helper"]
    
    CreateParts --> CheckGameMode["Check Game Mode"]
    CheckGameMode --> AddModeParts["Add Game Mode Specific Parts"]
    
    Initialize --> ModSignals["Dispatch hudInitializer Signal"]
    Initialize --> CreateElements["Create DOM Elements"]
    CreateElements --> AppendDOM["Append to Document"]
    AppendDOM --> InitializeParts["Initialize All Parts"]
    InitializeParts --> SetupKeyBindings["Setup Key Bindings"]
```

Sources: [src/js/game/hud/hud.js:35-114]()

## Visual Styling and Theming

The HUD components use SCSS for styling with:
- Responsive design that adapts to screen size
- Support for dark/light theme modes
- Consistent visual language across components
- Animations for transitions and feedback

Key style variables:
- `$ingameHudBg`: Background color for HUD elements
- `$globalBorderRadius`: Consistent border radius across components
- Text size hierarchies (from `SuperSmallText` to `Heading`)

Sources: [src/css/variables.scss:1-180](), [src/css/common.scss:1-776]()

## Handling Game States

The HUD system responds to different game states:

| Game State | HUD Behavior |
|------------|--------------|
| Normal gameplay | All relevant HUD components visible |
| Paused | Modal dialogs visible, game elements paused |
| Loading | Shows loading overlay with progress indicators |
| Map overview | Shows waypoints and map navigation controls |
| Settings open | Shows settings dialog while game continues |
| UI hidden (toggle) | Hides all UI elements temporarily |

Sources: [src/js/game/hud/hud.js:117-167](), [src/js/game/game_loading_overlay.js:1-81](), [src/css/states/ingame.scss:1-52]()

## Extending the HUD

Game modes can add custom HUD components through the `additionalHudParts` property. Mods can also extend the HUD system using the MOD_SIGNALS interface:

```javascript
// Example of how a game mode adds custom HUD parts
const additionalHudParts = {
    customHudPart: CustomHudPartClass
};

// How mods can hook into HUD initialization
MOD_SIGNALS.hudInitializer.add(root => {
    // Add custom HUD functionality
});

MOD_SIGNALS.hudElementInitialized.add(hudElement => {
    // Modify HUD element after creation
});
```

Sources: [src/js/game/hud/hud.js:88-93](), [src/js/game/hud/hud.js:93-106]()

---

# Page: Building Placement UI

# Building Placement UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/css/common.scss
- src/css/ingame_hud/building_placer.scss
- src/css/ingame_hud/buildings_toolbar.scss
- src/css/ingame_hud/dialogs.scss
- src/css/ingame_hud/interactive_tutorial.scss
- src/css/ingame_hud/waypoints.scss
- src/css/states/ingame.scss
- src/css/states/settings.scss
- src/css/textual_game_state.scss
- src/css/variables.scss
- src/js/game/buildings/underground_belt.js
- src/js/game/game_loading_overlay.js
- src/js/game/hud/parts/building_placer.js
- src/js/game/hud/parts/building_placer_logic.js
- src/js/game/hud/parts/interactive_tutorial.js
- src/js/game/hud/parts/waypoints.js
- src/js/game/logic.js
- src/js/game/meta_building.js

</details>



The Building Placement UI system handles all aspects of building selection, preview, and placement in the game. This includes displaying building information, showing available variants, providing visual feedback during placement, and handling user interactions for building manipulation. This page focuses on the UI elements and interaction logic; for information about the actual buildings, see [Building System](#3.1).

## Core Components

The Building Placement UI consists of two main components that work together:

```mermaid
classDiagram
    class BaseHUDPart {
        +initialize()
        +update()
        +draw()
    }
    class HUDBuildingPlacerLogic {
        -currentMetaBuilding: TrackedState
        -currentVariant: TrackedState
        -currentBaseRotation: number
        -fakeEntity: Entity
        -signals
        +startSelection(metaBuilding)
        +tryRotate()
        +cycleVariants()
        +abortPlacement()
        +tryPlaceCurrentBuildingAt(tile)
        +deleteBelowCursor()
        +onMouseDown()
        +onMouseMove()
        +onMouseUp()
    }
    class HUDBuildingPlacer {
        -buildingInfoElements
        -variantsElement
        +createElements(parent)
        +rerenderInfoDialog()
        +rerenderVariants()
        +draw(parameters)
        +drawRegularPlacement(parameters)
        +drawDirectionLock(parameters)
        +drawMatchingAcceptorsAndEjectors(parameters)
    }
    
    BaseHUDPart <|-- HUDBuildingPlacerLogic
    HUDBuildingPlacerLogic <|-- HUDBuildingPlacer
```

### Building Placer Logic (Logic Layer)

The `HUDBuildingPlacerLogic` class handles all the logic for building placement without any rendering. Key responsibilities include:

- Tracking the currently selected building and variant
- Managing building rotation
- Handling user input (mouse and keyboard)
- Validating placement positions
- Creating a "fake entity" for placement preview
- Supporting drag placement for multiple buildings
- Implementing the direction lock system for straight line placement

Sources: [src/js/game/hud/parts/building_placer_logic.js:23-839]()

### Building Placer (Rendering Layer)

The `HUDBuildingPlacer` class extends the logic class and adds all visualization components:

- Creates and renders UI elements (building info, variants panel)
- Provides visual feedback during placement
- Highlights valid/invalid placement positions
- Shows connectability between buildings (belts, ejectors, acceptors)
- Renders direction lock indicators
- Visualizes rotation and variant information

Sources: [src/js/game/hud/parts/building_placer.js:24-684]()

## User Interface Elements

The Building Placement UI consists of several screen elements:

```mermaid
graph TD
    subgraph "Building Placement UI"
        A["Building Info Panel"] --> A1["Building Name"]
        A --> A2["Description"]
        A --> A3["Additional Info"]
        A --> A4["Keybinding"]
        A --> A5["Tutorial Image"]
        
        B["Variants Panel"] --> B1["Available Variants"]
        B --> B2["Cycling Instructions"]
        
        C["Placement Preview"] --> C1["Building Outline"]
        C --> C2["Validity Indicator"]
        C --> C3["Connection Indicators"]
        
        D["Direction Lock"] --> D1["Path Indicators"]
        D --> D2["Lock Direction Arrows"]
    end
```

### Building Info Panel

When a building is selected for placement, a panel appears in the upper right corner of the screen showing:

- Building name
- Description
- Statistical information (speed, range, etc.)
- Keyboard shortcut
- Tutorial image for the building

This panel helps players understand the building's purpose and characteristics.

Sources: [src/js/game/hud/parts/building_placer.js:28-42](), [src/js/game/hud/parts/building_placer.js:106-156]()

### Variants Panel

If a building has multiple variants (like different tiers or modes), a panel displays these variants below the info panel. Players can click on variants or use keyboard shortcuts to cycle between them.

Sources: [src/js/game/hud/parts/building_placer.js:44-44](), [src/js/game/hud/parts/building_placer.js:174-232]()

### Placement Preview

During placement, a preview of the building appears under the cursor, with:

- Building sprite in semi-transparent form
- Outline indicating placement validity (green for valid, red for invalid)
- Indicators showing connections with nearby buildings (for belts, ejectors, etc.)

Sources: [src/js/game/hud/parts/building_placer.js:293-397](), [src/js/game/hud/parts/building_placer.js:526-683]()

## Building Selection and Placement Workflow

The placement workflow follows this sequence:

```mermaid
sequenceDiagram
    participant Player
    participant BuildingsToolbar
    participant BuildingPlacer
    participant GameLogic
    participant Map

    Player->>BuildingsToolbar: Click building
    BuildingsToolbar->>BuildingPlacer: startSelection(metaBuilding)
    BuildingPlacer->>BuildingPlacer: currentMetaBuilding.set(metaBuilding)
    BuildingPlacer->>BuildingPlacer: Create fakeEntity
    Player->>BuildingPlacer: Move mouse
    BuildingPlacer->>BuildingPlacer: Update preview position
    BuildingPlacer->>GameLogic: checkCanPlaceEntity(fakeEntity)
    GameLogic-->>BuildingPlacer: Return placement validity
    BuildingPlacer->>BuildingPlacer: Update visual feedback
    
    alt Valid Placement
        Player->>BuildingPlacer: Click to place
        BuildingPlacer->>BuildingPlacer: tryPlaceCurrentBuildingAt(tile)
        BuildingPlacer->>GameLogic: tryPlaceBuilding(data)
        GameLogic->>GameLogic: freeEntityAreaBeforeBuild(entity)
        GameLogic->>Map: placeStaticEntity(entity)
        GameLogic-->>BuildingPlacer: Return placed entity
    else Invalid Placement
        Player->>BuildingPlacer: Click to place
        BuildingPlacer->>BuildingPlacer: tryPlaceCurrentBuildingAt(tile)
        BuildingPlacer->>GameLogic: tryPlaceBuilding(data)
        GameLogic-->>BuildingPlacer: Return null (placement failed)
    end
```

1. **Building Selection**: Player selects a building from the toolbar
2. **Preview Phase**: As player moves mouse, a preview shows where building will be placed
3. **Validation**: System validates if placement is possible (checks for obstacles, etc.)
4. **Visual Feedback**: Preview shows green for valid placement, red for invalid
5. **Placement**: On click, if position is valid, the building is placed
6. **Post-Placement**: Some buildings may change rotation or require additional placement steps

Sources: [src/js/game/hud/parts/building_placer_logic.js:631-634](), [src/js/game/hud/parts/building_placer_logic.js:438-489](), [src/js/game/logic.js:117-133]()

## Special Placement Features

### Direction Lock System

The direction lock system allows placing buildings in a straight line, particularly useful for belts and underground belts:

```mermaid
graph TD
    A["Activate Direction Lock<br>(Hold Shift)"] --> B["Initial Placement Point"]
    B --> C["Determine Lock Direction<br>(Horizontal or Vertical)"]
    C --> D["Show Path Preview"]
    D --> E["Compute Path on Release"]
    E --> F["Place Buildings Along Path"]
    
    subgraph "Internal Path Calculation"
        G["Compute Path to Corner"]
        H["Compute Path from Corner to End"]
        I["Generate Building Rotations"]
    end
    
    E --> G
    G --> H
    H --> I
    I --> F
```

When holding the direction lock key (Shift):
1. The first click sets the starting point
2. Moving the mouse determines direction (horizontal or vertical)
3. The system shows a preview of the path
4. On mouse release, buildings are placed along the path

Sources: [src/js/game/hud/parts/building_placer_logic.js:190-237](), [src/js/game/hud/parts/building_placer_logic.js:531-624](), [src/js/game/hud/parts/building_placer.js:442-521]()

### Automatic Rotation

Some buildings, like belts, can automatically rotate to match the dragging direction:

1. When dragging to place multiple buildings
2. System calculates angle between placement points
3. Buildings rotate to follow the placement direction
4. Can be disabled by holding a modifier key

Sources: [src/js/game/hud/parts/building_placer_logic.js:751-766]()

### Connection Visualization

The UI helps players understand how buildings will connect:

1. Shows arrows indicating item inputs and outputs
2. Green arrows for valid connections
3. Red arrows for blocked connections
4. Dimmed arrows for no connection

This helps players build efficient production lines by visualizing how buildings will interact.

Sources: [src/js/game/hud/parts/building_placer.js:526-683]()

## User Interactions

### Mouse Controls

| Mouse Action | Behavior |
|--------------|----------|
| Left Click | Place building at cursor position |
| Left Click + Drag | Place multiple buildings in a line |
| Right Click | Cancel building selection or delete existing building |
| Mouse Movement | Update preview position |

Sources: [src/js/game/hud/parts/building_placer_logic.js:681-721](), [src/js/game/hud/parts/building_placer_logic.js:727-822]()

### Keyboard Controls

| Key | Action |
|-----|--------|
| R | Rotate building clockwise |
| Shift+R | Rotate building counter-clockwise |
| Tab | Cycle through building variants |
| Shift (hold) | Activate direction lock mode |
| Q | Pipette tool (select building under cursor) |
| Escape | Cancel building selection |
| 1-9 | Quick select buildings (depends on configuration) |

Sources: [src/js/game/hud/parts/building_placer_logic.js:109-134]()

## Building Variants System

Many buildings have multiple variants (e.g., different tiers or modes). The variant system manages these:

```mermaid
graph TD
    subgraph "Variants System"
        A["MetaBuilding"] --> B["getAvailableVariants()"]
        B --> C["Available Variants<br>(Based on Game Progress)"]
        
        D["Building Placer"] --> E["Track Selected Variant"]
        E --> F["Store Preferred Variants<br>per Building"]
        
        G["User Interface"] --> H["Show Available Variants"]
        H --> I["Allow Selection/Cycling"]
        
        C --> H
        F --> E
        I --> E
    end
```

Key aspects:
1. Each building type (MetaBuilding) defines its variants
2. Available variants may depend on game progress (e.g., unlocked upgrades)
3. UI displays available variants and allows selection
4. System remembers preferred variant per building type
5. Variants can affect building appearance, behavior, and stats

Sources: [src/js/game/hud/parts/building_placer_logic.js:494-525](), [src/js/game/meta_building.js:142-144](), [src/js/game/hud/parts/building_placer.js:176-232]()

## Integration with Game Systems

The Building Placement UI integrates with several other game systems:

```mermaid
graph TD
    A["Building Placement UI"] --> B["GameLogic"]
    A --> C["MetaBuilding Classes"]
    A --> D["Camera System"]
    A --> E["Key Action Mapper"]
    A --> F["HUD System"]
    
    B --> G["Map"]
    B --> H["Entity Manager"]
    
    C --> I["Building Definitions"]
    C --> J["Variant Definitions"]
    
    F --> K["Building Toolbar"]
    F --> L["Notifications"]
    
    A --> M["Hub Goals<br>(Unlocks)"]
```

- **GameLogic**: Validates and executes actual building placement
- **MetaBuilding Classes**: Define building properties, variants, and visuals
- **Camera System**: Converts screen to world coordinates and handles zoom
- **Key Action Mapper**: Processes keyboard inputs for building manipulation
- **HUD System**: Coordinates with other UI elements like the toolbar
- **Hub Goals**: Determines which buildings and variants are available

Sources: [src/js/game/hud/parts/building_placer_logic.js:132-132](), [src/js/game/hud/parts/building_placer_logic.js:453-453](), [src/js/game/hud/parts/building_placer_logic.js:640-642]()

## Technical Implementation Details

### Fake Entity for Preview

The system creates a "fake entity" for previewing placement:

1. When a building is selected, a non-placed entity is created
2. This entity is used to validate placement and render the preview
3. Position and rotation update as the mouse moves
4. Used to check for placement validity without actually placing

Sources: [src/js/game/hud/parts/building_placer_logic.js:656-668]()

### Signal System

The Building Placer uses a signal system to communicate state changes:

- `variantChanged`: Triggered when the selected variant changes
- `draggingStarted`: Triggered when building drag-placement begins
- `selectedPlacementBuildingChanged`: Dispatched when selected building changes

This allows other components to react to changes in the building placement state.

Sources: [src/js/game/hud/parts/building_placer_logic.js:37-40](), [src/js/game/hud/parts/building_placer_logic.js:641-641]()

### Optimal Placement Direction

For some buildings, the system computes optimal placement direction and rotation:

1. Underground belts check for existing belts to connect with
2. Belts can auto-rotate to connect with existing belts
3. Other buildings may have special placement rules

This intelligent placement helps players build more efficiently.

Sources: [src/js/game/meta_building.js:256-268](), [src/js/game/buildings/underground_belt.js:202-267]()

## CSS Styling

The Building Placement UI has dedicated styling for its components:

- Building info panel with compact/expanded modes
- Variants selector with visual thumbnails
- Color-coded placement indicators
- Building preview visuals

The UI adapts based on screen size and game settings.

Sources: [src/css/ingame_hud/building_placer.scss:1-195]()

---

# Page: Tutorials & Hints

# Tutorials & Hints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/css/common.scss
- src/css/ingame_hud/building_placer.scss
- src/css/ingame_hud/buildings_toolbar.scss
- src/css/ingame_hud/dialogs.scss
- src/css/ingame_hud/interactive_tutorial.scss
- src/css/ingame_hud/standalone_advantages.scss
- src/css/ingame_hud/waypoints.scss
- src/css/main.scss
- src/css/states/ingame.scss
- src/css/states/main_menu.scss
- src/css/states/settings.scss
- src/css/textual_game_state.scss
- src/css/variables.scss
- src/js/core/config.js
- src/js/game/game_loading_overlay.js
- src/js/game/hud/parts/interactive_tutorial.js
- src/js/game/hud/parts/standalone_advantages.js
- src/js/game/hud/parts/watermark.js
- src/js/game/hud/parts/waypoints.js
- src/js/game/modes/levels.js
- src/js/game/modes/regular.js
- src/js/platform/browser/game_analytics.js
- src/js/states/main_menu.js
- translations/base-en.yaml

</details>



This page documents the tutorial and hint systems in shapez.io that guide players through game mechanics and provide assistance during gameplay. The systems include interactive tutorials, hint boxes, tutorial videos, keybinding information, and the waypoint system. For information about the HUD Components in general, see [HUD Components](#4.1).

## Overview

shapez.io features several systems designed to help players learn the game mechanics:

```mermaid
flowchart TD
    subgraph "Tutorial & Hints Systems"
        IT["Interactive Tutorial"] --> |"Step-by-step\nguidance"| Player
        TH["Tutorial Hints"] --> |"Context-sensitive\nhints"| Player
        TV["Tutorial Videos"] --> |"Video explanations\nfor complex levels"| Player
        KO["Keybinding Overlay"] --> |"Shows keyboard\nshortcuts"| Player
        WP["Waypoints System"] --> |"Location\nmarkers"| Player
    end
    
    Player --> |"Settings control"| DISPLAY["Display Control"]
    DISPLAY --> |"offerHints setting"| IT
    DISPLAY --> |"offerHints setting"| TH

    subgraph "Level Progression"
        L1["Level 1: Basic Extraction"]
        L2["Level 2: Cutting"]
        LN["...Advanced Levels..."]
    end

    L1 --> IT
    L2 --> IT
    LN --> TV
```

Sources: [src/js/game/modes/regular.js:364-369](), [src/js/game/hud/parts/interactive_tutorial.js:23-34]()

## Interactive Tutorial

The interactive tutorial provides step-by-step guidance for new players. It highlights relevant UI elements and gives instructions for each action the player needs to take.

```mermaid
flowchart TD
    subgraph "Interactive Tutorial System"
        TutorialState["Current Tutorial State"] --> |"Controls"| TutorialDisplay["Tutorial Display UI"]
        TutorialsByLevel["Tutorials By Level"] --> |"Defines"| TutorialSequence["Tutorial Sequence"]
        TutorialSequence --> |"Updates"| TutorialState
        ConditionCheck["Condition Checker"] --> |"Determines if\ncompleted"| TutorialState
        GameRoot["Game State"] --> |"Provides context"| ConditionCheck
    end

    subgraph "Examples of Tutorial Steps"
        TE1["1_1_extractor: Place an extractor"]
        TE2["1_2_conveyor: Connect with belt"]
        TE3["1_3_expand: Build more extractors"]
        TE4["2_1_place_cutter: Place a cutter"]
    end

    TE1 --> TutorialsByLevel
    TE2 --> TutorialsByLevel
    TE3 --> TutorialsByLevel
    TE4 --> TutorialsByLevel
```

The tutorial system highlights buildings in the toolbar and displays specific instructions for each step. Each tutorial step has:

1. A unique identifier (e.g., `1_1_extractor`)
2. A condition function that determines when the step is completed
3. Text content retrieved from translations

Sources: [src/js/game/hud/parts/interactive_tutorial.js:23-161](), [src/css/ingame_hud/interactive_tutorial.scss:1-59]()

### Tutorial Implementation

Tutorials are defined in a multi-level array structure, where each sub-array represents tutorials for a specific game level:

```javascript
const tutorialsByLevel = [
    // Level 1 tutorials
    [
        { id: "1_1_extractor", condition: /* check if completed */ },
        { id: "1_2_conveyor", condition: /* check if completed */ },
        // more steps...
    ],
    // Level 2 tutorials
    [
        // more tutorials...
    ],
    // more levels...
];
```

When a tutorial step is active, it displays a box in the bottom left of the screen with:
- A tutorial title
- A description of what to do
- Sometimes a helper GIF showing the action

The tutorial's condition function continuously checks if the player has completed the required action, then automatically advances to the next step when completed.

Sources: [src/js/game/hud/parts/interactive_tutorial.js:23-34](), [src/js/game/hud/parts/interactive_tutorial.js:164-179]()

## Tutorial Hints

Tutorial hints provide context-sensitive guidance during gameplay. Unlike the interactive tutorial, these aren't step-by-step instructions but rather helpful tips based on the current game state.

Hint boxes appear in the bottom left of the screen with a title "Need help?" and show/hide buttons.

```mermaid
flowchart TD
    subgraph "Tutorial Hints System"
        HS["HUDPartTutorialHints"] --> |"Creates"| HintBox["Hint Box UI"]
        Settings["User Settings"] --> |"offerHints\nsetting"| HS
        HintBox --> |"Shows"| HelpButton["Show hint button"]
        HelpButton --> |"Click"| HintContent["Hint Content"]
        HintContent --> |"Shows"| CloseButton["Close button"]
    end

    GameState["Game State"] --> |"Determines\nappropriate hints"| HS
    Translations["Translation System"] --> |"Localizes\nhint text"| HintContent
```

The hint system is only activated if the user has enabled hints in the game settings (`offerHints: true`).

Sources: [src/js/game/modes/regular.js:364-369](), [translations/base-en.yaml:602-607]()

## Tutorial Videos

For more complex mechanics, the game offers tutorial videos at specific levels. These video offers appear when reaching certain levels with complex mechanics.

Tutorial videos are defined in the configuration:

| Level | Video URL |
|-------|-----------|
| 21    | https://www.youtube.com/watch?v=0nUfRLMCcgo& |
| 25    | https://www.youtube.com/watch?v=7OCV1g40Iew& |
| 26    | https://www.youtube.com/watch?v=gfm6dS1dCoY |

When a player reaches one of these levels, they receive a dialog asking if they would like to watch the tutorial video.

Sources: [src/js/core/config.js:29-33](), [translations/base-en.yaml:363-370]()

## Keybinding Overlay

The keybinding overlay shows useful keyboard shortcuts during gameplay. It appears in the top left corner and displays contextually relevant shortcuts based on what the player is doing.

```mermaid
flowchart TD
    subgraph "Keybinding System"
        KM["KeyActionMapper"] --> |"Maps keys to"| KA["Key Actions"]
        KO["HUDKeybindingOverlay"] --> |"Displays"| KeyInfo["Keybinding Information"]
        KeyInfo --> |"Shows"| CurrentBindings["Current Context Bindings"]
    end

    GameContext["Current Game Context"] --> |"Determines\nrelevant keys"| KO
    UserActivity["User Activity"] --> |"Updates"| GameContext
```

The overlay shows different keybindings based on the current context:
- Map movement controls
- Building placement controls
- Selection controls
- etc.

Sources: [translations/base-en.yaml:496-517](), [src/js/game/modes/regular.js:355-357]()

## Waypoints System

The waypoints system allows players to create markers on the map for easier navigation in larger factories.

```mermaid
flowchart TD
    subgraph "Waypoints System"
        WP["HUDWaypoints"] --> |"Manages"| WPList["Waypoint List UI"]
        WP --> |"Shows"| WPHint["Waypoint Hint Box"]
        WPManager["Waypoints Manager"] --> |"Stores"| WPData["Waypoint Data"]
        WPData --> |"Contains"| WayPoint["Waypoint\n- Label\n- Position\n- Layer\n- Zoom Level"]
    end

    KeyMapper["Key Mapper"] --> |"KEYMAPPINGS.navigation.createMarker"| CreateWP["Create Waypoint"]
    CreateWP --> |"Adds"| WPData
    MouseClick["Mouse Click on Waypoint"] --> |"Jump to location"| MapView["Map View"]
    
    UserSettings["User Settings"] --> |"offerHints\nsetting"| WPHint
```

### Waypoint Features

Waypoints include several features:
- Hub is a default waypoint (non-deletable)
- Custom waypoints can be created with text labels
- Waypoints can be created at the current view or at a specific location
- Players can click a waypoint to jump to that location
- Waypoints can be edited or deleted
- Waypoints store the layer, position, and zoom level

The waypoint system includes a tutorial hint box that explains how to use waypoints. This hint is shown when zooming out to view the map overview.

Sources: [src/js/game/hud/parts/waypoints.js:41-783](), [src/css/ingame_hud/waypoints.scss:1-122](), [translations/base-en.yaml:613-619]()

### Waypoint Creation

Players can create waypoints in two ways:
1. By pressing the waypoint keybinding (defaults to "T") at the current view
2. By right-clicking on a location on the map

When creating a waypoint, a dialog appears where the player can enter a label. The label can be text or a shape key (which will display the shape icon instead).

In the demo version, players are limited to 2 custom waypoints, while the full version allows unlimited waypoints.

Sources: [src/js/game/hud/parts/waypoints.js:282-356](), [translations/base-en.yaml:352-353]()

## Integration with Building System

The tutorial systems interact closely with the building system to provide relevant guidance:

```mermaid
flowchart TD
    subgraph "Tutorial - Building Integration"
        BS["Buildings Toolbar"] --> |"Highlights"| TutorialBuilding["Building for current tutorial"]
        IT["Interactive Tutorial"] --> |"Indicates"| BS
        MB["MetaBuilding Classes"] --> |"Used by"| BS
        KO["Keybinding Overlay"] --> |"Shows shortcuts for"| BuildingPlacement["Building Placement"]
    end

    subgraph "Example Tutorial Step"
        TS1["1_1_extractor tutorial"]
        TS1 --> |"Highlights"| MinerBuilding["Miner Building"]
        TS1 --> |"Checks for"| MinerComponent["MinerComponent"]
    end
```

During tutorial steps like placing an extractor, the system:
1. Highlights the relevant building in the toolbar
2. Shows tutorial arrows pointing to the building
3. Displays instructions on how to place and use the building
4. Checks for completion by looking for specific components in the game world

Sources: [src/css/ingame_hud/buildings_toolbar.scss:58-85](), [src/js/game/hud/parts/interactive_tutorial.js:30-32]()

## Translation System Integration

All tutorial and hint content is managed through the translation system, allowing for localization:

| Translation Key | Description |
|-----------------|-------------|
| `ingame.tutorialHints.title` | "Need help?" |
| `ingame.tutorialHints.showHint` | "Show hint" |
| `ingame.tutorialHints.hideHint` | "Close" |
| `ingame.interactiveTutorial.title` | "Tutorial" |
| `ingame.interactiveTutorial.hints.*` | Various tutorial step texts |

Each tutorial step's content is defined in the translation files, making it easy to localize the tutorial system.

Sources: [translations/base-en.yaml:602-607](), [translations/base-en.yaml:627-669]()

## Demo Limitations and Full Version Features

The tutorial system works slightly differently between the demo and full versions:

| Feature | Demo Version | Full Version |
|---------|-------------|--------------|
| Tutorial Hints | Available | Available |
| Interactive Tutorial | Available | Available |
| Tutorial Videos | Limited | All available |
| Waypoints | Limited to 2 custom | Unlimited |
| Standalone Advantages | Shows promotional content | Not shown |

In the demo version, reaching waypoint limits will show promotional content for the full version.

Sources: [src/js/game/hud/parts/waypoints.js:317-328](), [src/js/game/hud/parts/standalone_advantages.js:1-160]()

## Implementation Details

### Adding New Tutorials

New tutorials can be added by:
1. Extending the `tutorialsByLevel` array in `interactive_tutorial.js`
2. Adding translation keys for the new tutorial steps
3. Implementing condition functions to check for completion

### Customizing Tutorial Appearance

The appearance of tutorial elements can be customized through CSS:
- `interactive_tutorial.scss` for the interactive tutorial
- `tutorial_hints.scss` for the hint boxes
- `waypoints.scss` for the waypoint system

### Disabling Tutorials

Players can disable tutorials through the game settings (`offerHints` setting). When disabled, neither the tutorial hints nor the interactive tutorial will be shown.

Sources: [src/js/game/modes/regular.js:364-369]()

---

# Page: Rendering System

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gulp/docs.js
- gulp/ftp.js
- gulp/gulpfile.js
- gulp/image-resources.js
- gulp/sounds.js
- mod_examples/smooth_zooming.js
- res_raw/atlas.json
- src/js/core/buffer_maintainer.js
- src/js/core/buffer_utils.js
- src/js/core/dpi_manager.js
- src/js/game/hud/parts/wires_overlay.js
- src/js/game/map_chunk_view.js
- src/js/game/map_view.js
- src/js/game/themes/dark.json
- src/js/game/themes/light.json
- src/js/platform/browser/sound.js
- src/js/platform/sound.js
- src/js/translations.js

</details>



The rendering system in shapez.io is responsible for efficiently drawing all game elements to the screen, from the map grid and buildings to items and UI elements. This system manages visual representation of the game world while optimizing performance for large factories.

For more detailed information about specific aspects of the rendering system, see:
- [Map & Chunk Rendering](#5.1) - In-depth explanation of the chunk-based map rendering
- [Themes & Visual Styling](#5.2) - Details about visual themes and styling

## Core Architecture

The rendering pipeline in shapez.io consists of several key components that work together:

```mermaid
graph TD
    GameRoot["GameRoot"] --> MapView["MapView"]
    GameRoot --> HUD["HUD"]
    GameRoot --> DrawParameters["DrawParameters"]
    
    MapView --> MapChunkViews["MapChunkViews"]
    MapView --> MapChunkAggregates["MapChunkAggregates"]
    
    BufferMaintainer["BufferMaintainer"] --> MapView
    BufferMaintainer --> HUD
    
    Theme["THEME"] --> MapView
    Theme --> HUD
    
    DrawParameters --> Context["Canvas Context"]
    DrawParameters --> VisibleRect["Visible Rectangle"]
```

Sources:
- [src/js/game/map_view.js]()
- [src/js/game/map_chunk_view.js]() 
- [src/js/core/buffer_maintainer.js]()

## Rendering Process

The rendering process follows a specific sequence every frame:

```mermaid
sequenceDiagram
    participant GameRoot
    participant MapView
    participant ChunkView as MapChunkView
    participant Systems as GameSystems
    
    GameRoot->>MapView: draw(parameters)
    
    MapView->>MapView: drawBackground(parameters)
    MapView->>ChunkView: drawBackgroundLayer(parameters)
    ChunkView->>Systems: drawChunk(parameters, chunk)
    
    MapView->>MapView: drawForeground(parameters)
    MapView->>ChunkView: drawForegroundDynamicLayer(parameters)
    MapView->>ChunkView: drawForegroundStaticLayer(parameters)
    ChunkView->>Systems: drawChunk(parameters, chunk)
    
    MapView->>MapView: drawWiresForegroundLayer(parameters)
    MapView->>ChunkView: drawWiresForegroundLayer(parameters)
    
    MapView->>MapView: drawOverlay(parameters)
    
    GameRoot->>HUD: draw(parameters)
```

Sources:
- [src/js/game/map_view.js:137-140]()
- [src/js/game/map_view.js:228-263]()

## Map Rendering

### MapView

The `MapView` class extends `BaseMap` and provides rendering capabilities:

- `drawBackground` - Renders the map's background grid pattern
- `drawForeground` - Coordinates rendering of all foreground elements
- `drawWiresForegroundLayer` - Renders the wires layer when active
- `drawVisibleChunks` - Renders only chunks that are currently visible
- `drawVisibleAggregates` - Renders aggregated chunks for zoomed-out view

The MapView maintains cached background canvases for efficient grid rendering:

```javascript
internalInitializeCachedBackgroundCanvases() {
    // Create cached grid pattern for performance
    const dims = globalConfig.tileSize;
    const dpi = this.backgroundCacheDPI;
    const [canvas, context] = makeOffscreenBuffer(dims * dpi, dims * dpi, {
        smooth: false,
        label: "map-cached-bg",
    });
    // Set up grid styles and pattern
}
```

### MapChunkView

The `MapChunkView` handles rendering of individual map chunks through several key methods:

- `drawBackgroundLayer` - Renders resources, belt underlays and other background elements
- `drawForegroundDynamicLayer` - Renders moving items and dynamic elements
- `drawForegroundStaticLayer` - Renders buildings and other static elements
- `drawWiresForegroundLayer` - Renders wire connections when the wires layer is active

Each method delegates rendering to appropriate game systems:

```javascript
drawForegroundStaticLayer(parameters) {
    const systems = this.root.systemMgr.systems;
    
    MOD_CHUNK_DRAW_HOOKS.staticBefore.forEach(systemId => 
        systems[systemId].drawChunk(parameters, this)
    );
    
    systems.staticMapEntities.drawChunk(parameters, this);
    systems.lever.drawChunk(parameters, this);
    systems.display.drawChunk(parameters, this);
    systems.storage.drawChunk(parameters, this);
    // ... and other static systems
}
```

Sources:
- [src/js/game/map_view.js:107-131]()
- [src/js/game/map_chunk_view.js:53-73]()
- [src/js/game/map_chunk_view.js:80-94]()
- [src/js/game/map_chunk_view.js:100-114]()

## Buffer Management

Shapez.io uses a sophisticated buffer management system to optimize rendering performance by reusing canvas elements:

```mermaid
graph TD
    GameRoot -->|initializes| BufferMaintainer["BufferMaintainer"]
    
    BufferMaintainer -->|manages| CanvasCache["Canvas Cache"]
    BufferMaintainer -->|schedules| GC["Garbage Collection"]
    
    Renderer -->|requests| BufferMaintainer
    BufferMaintainer -->|checks| CacheHit{"Cache Hit?"}
    
    CacheHit -->|Yes| ReturnCached["Return Cached Canvas"]
    CacheHit -->|No| CreateNew["Create New Canvas"]
    CreateNew --> StoreInCache["Store in Cache"]
    StoreInCache --> ReturnNew["Return New Canvas"]
    
    GameFrameStart -->|triggers| CheckGC{"Time for GC?"}
    CheckGC -->|Yes| PerformGC["Perform Garbage Collection"]
    PerformGC --> RemoveUnused["Remove Unused Buffers"]
```

### BufferMaintainer

The `BufferMaintainer` class provides a caching layer for canvas buffers:

- `getForKey` - Retrieves a buffer for a specific key, creating a new one if needed
- `garbargeCollect` - Cleans up buffers that haven't been used recently
- `getStats` - Returns statistics about current buffer usage

Buffer maintenance occurs during the game loop to periodically clean up unused buffers:

```javascript
update() {
    const now = this.root.time.realtimeNow();
    if (now - this.lastIteration > bufferGcDurationSeconds) {
        this.lastIteration = now;
        this.garbargeCollect();
    }
}
```

### Buffer Utilities

The `buffer_utils.js` file provides utility functions:

- `makeOffscreenBuffer` - Creates an offscreen canvas with specified dimensions
- `freeCanvas` - Returns a canvas to the pool for reuse
- `clearBufferBacklog` - Cleans up excess unused buffers

Sources:
- [src/js/core/buffer_maintainer.js:60-118]()
- [src/js/core/buffer_maintainer.js:140-173]()
- [src/js/core/buffer_utils.js:105-193]()
- [src/js/core/buffer_utils.js:210-244]()

## Theme System

The game supports different visual themes, defined in JSON files:

| Theme | File |
|-------|------|
| Light | [src/js/game/themes/light.json]() |
| Dark | [src/js/game/themes/dark.json]() |

Themes define colors and styling for various game elements:

```json
{
    "map": {
        "background": "#eceef2",
        "gridRegular": "#e3e7ea",
        "gridPlacing": "#dadff0",
        "gridLineWidth": 0.5,
        "selectionOverlay": "rgba(74, 163, 223, 0.7)"
    },
    "items": {
        "outline": "#55575a",
        "outlineWidth": 0.75,
        "circleBackground": "rgba(40, 50, 65, 0.1)"
    }
}
```

Theme values are accessed through the `THEME` constant throughout the rendering code.

Sources:
- [src/js/game/themes/light.json]()
- [src/js/game/themes/dark.json]()

## DPI Management

The game adjusts rendering for different display pixel densities using functions from `dpi_manager.js`:

- `getDeviceDPI` - Returns the current device pixel ratio
- `prepareHighDPIContext` - Scales a context for the current DPI
- `resizeHighDPICanvas` - Adjusts canvas size for high-DPI displays

```javascript
prepareHighDPIContext(context, smooth = true) {
    const dpi = getDeviceDPI();
    context.scale(dpi, dpi);

    if (smooth) {
        context.imageSmoothingEnabled = true;
        context.webkitImageSmoothingEnabled = true;
        context.imageSmoothingQuality = globalConfig.smoothing.quality;
    } else {
        context.imageSmoothingEnabled = false;
        context.webkitImageSmoothingEnabled = false;
    }
}
```

Sources:
- [src/js/core/dpi_manager.js:8-10]()
- [src/js/core/dpi_manager.js:38-52]()
- [src/js/core/dpi_manager.js:60-77]()

## Special Rendering Features

### Wires Overlay

The game includes a special overlay for the wires layer. When the wires layer is active, a distinctive pattern and color is drawn:

```javascript
draw(parameters) {
    if (this.currentAlpha < 0.02) {
        return;
    }
    
    parameters.context.globalAlpha = this.currentAlpha;
    parameters.context.globalCompositeOperation = "overlay";
    parameters.context.fillStyle = "rgba(50, 200, 150, 1)";
    parameters.context.fillRect(bounds.x, bounds.y, bounds.w, bounds.h);
    
    // Draw pattern background
    parameters.context.scale(scaleFactor, scaleFactor);
    parameters.context.fillStyle = hasTileGrid
        ? this.cachedPatternBackground
        : "rgba(78, 137, 125, 0.75)";
    // ...
}
```

Sources:
- [src/js/game/hud/parts/wires_overlay.js:114-151]()

## Asset Pipeline

Graphics assets in shapez.io are processed through a build pipeline defined in the gulp build system:

```mermaid
graph TD
    RawImages["Raw Images"] --> Atlas["Atlas Generation"]
    Atlas --> Optimization["Image Optimization"]
    Optimization --> Final["Final Assets"]
    
    AtlasConfig["Atlas Configuration"] --> Atlas
    
    RawSounds["Raw Sounds"] --> SoundProcessing["Sound Processing"]
    SoundProcessing --> AudioSprites["Audio Sprites"]
    AudioSprites --> Final
```

### Atlas Generation

The game uses a texture atlas system to combine multiple sprites into larger images for efficient rendering:

1. Atlas configuration is defined in [res_raw/atlas.json]()
2. The build process uses LibGDX's TexturePacker to generate the atlas
3. Multiple resolution variants are generated for different quality settings:
   ```json
   {
       "scale": [0.25, 0.5, 0.75],
       "scaleSuffix": ["_lq", "_mq", "_hq"]
   }
   ```

### Image Optimization

Images are optimized during the build process:
- Lossless optimization for important assets
- Lossy compression for regular assets
- Multiple resolution variants for performance scaling

Sources:
- [gulp/image-resources.js:25-60]()
- [gulp/image-resources.js:132-170]()
- [res_raw/atlas.json]()

## Optimization Techniques

The rendering system employs several techniques to maintain performance:

1. **Chunk-based rendering** - Only visible chunks are rendered
   ```javascript
   drawVisibleChunks(parameters, method) {
       const cullRange = parameters.visibleRect.allScaled(1 / globalConfig.tileSize);
       // Calculate visible chunk range
       for (let chunkX = chunkStartX; chunkX <= chunkEndX; ++chunkX) {
           for (let chunkY = chunkStartY; chunkY <= chunkEndY; ++chunkY) {
               const chunk = this.root.map.getChunk(chunkX, chunkY, true);
               method.call(chunk, parameters);
           }
       }
   }
   ```

2. **Buffer reuse** - Canvas elements are pooled and reused
3. **Dirty marking** - Only chunks that have changed are re-rendered
   ```javascript
   markDirty() {
       ++this.renderIteration;
       this.renderKey = this.x + "/" + this.y + "@" + this.renderIteration;
       this.root.map.getAggregateForChunk(this.x, this.y, true).markDirty(this.x, this.y);
   }
   ```

4. **Layer-based drawing** - Elements are organized into specific layers
5. **Cached backgrounds** - Grid patterns are cached for reuse

Sources:
- [src/js/game/map_view.js:147-173]()
- [src/js/game/map_chunk_view.js:42-47]()

## Conclusion

The shapez.io rendering system is designed for efficient rendering of the game world while maintaining performance even with large factories. It uses chunk-based rendering, buffer pooling, and layer separation to optimize performance. Understanding these components is essential when extending or modifying the game's visual elements.

---

# Page: Map & Chunk Rendering

# Map & Chunk Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- mod_examples/smooth_zooming.js
- src/js/core/buffer_maintainer.js
- src/js/core/buffer_utils.js
- src/js/core/dpi_manager.js
- src/js/game/hud/parts/wires_overlay.js
- src/js/game/map_chunk_view.js
- src/js/game/map_view.js
- src/js/game/themes/dark.json
- src/js/game/themes/light.json

</details>



The Map & Chunk Rendering system is responsible for efficiently drawing the game world in shapez.io. It employs a chunk-based approach to render only the visible portion of the potentially infinite game map, ensuring optimal performance even with large factories. This document explains the architecture of the rendering system, how map chunks are managed, and the optimization techniques used.

## Map Structure and Chunking

The game world in shapez.io is divided into chunks to efficiently manage rendering and game logic. Instead of processing the entire map, which could be virtually infinite, the game only processes and renders chunks that are within the player's view.

```mermaid
graph TD
    subgraph "World Map Structure"
        Map["BaseMap"] --> MapView["MapView"]
        MapView --> Chunks["Map Chunks"]
        Chunks --> ChunkView["MapChunkView (Rendering)"]
        Chunks --> ChunkData["MapChunk (Data)"]
        ChunkView --> BackgroundLayer["Background Layer"]
        ChunkView --> ForegroundDynamicLayer["Foreground Dynamic Layer"]
        ChunkView --> ForegroundStaticLayer["Foreground Static Layer"]
        ChunkView --> WiresLayer["Wires Layer (Optional)"]
        MapView --> Aggregates["MapChunkAggregate"]
        Aggregates --> OverviewLayer["Zoomed-out Overview"]
    end
```

Sources: [src/js/game/map_view.js:14-264](), [src/js/game/map_chunk_view.js:22-307]()

### Chunk Configuration

Each chunk is a square grid of tiles defined by the following properties:

- Each chunk has dimensions of `globalConfig.mapChunkSize` × `globalConfig.mapChunkSize` tiles
- Chunks are identified by their X and Y coordinates in chunk-space
- Each chunk contains separate layers for different types of content (regular buildings, wires, etc.)
- Chunks have a dirty flag system to track when they need to be re-rendered

When zoomed out past a certain threshold, chunks are aggregated into larger units called `MapChunkAggregate` for more efficient rendering of the overview.

## Rendering Components

The rendering system is comprised of several key components working together:

```mermaid
classDiagram
    class BaseMap {
        Contains raw map data
    }
    class MapView {
        drawBackground()
        drawForeground()
        drawWiresForegroundLayer()
        drawOverlay()
        drawVisibleChunks()
        drawVisibleAggregates()
    }
    class MapChunk {
        Contains chunk data
    }
    class MapChunkView {
        renderIteration: number
        markDirty()
        drawBackgroundLayer()
        drawForegroundDynamicLayer()
        drawForegroundStaticLayer()
        drawWiresForegroundLayer()
        generateOverlayBuffer()
    }
    class MapChunkAggregate {
        drawOverlay()
    }
    class BufferMaintainer {
        cache: Map
        getForKey()
        garbageCollect()
    }
    
    BaseMap <|-- MapView
    MapChunk <|-- MapChunkView
    MapView --> MapChunkView : uses
    MapView --> MapChunkAggregate : uses
    MapChunkView ..> BufferMaintainer : utilizes
    MapChunkAggregate ..> BufferMaintainer : utilizes
```

Sources: [src/js/game/map_view.js:14-264](), [src/js/game/map_chunk_view.js:22-307](), [src/js/core/buffer_maintainer.js:18-195]()

### MapView

The `MapView` class extends `BaseMap` and is responsible for coordinating the rendering of the entire visible map. It maintains cached background canvases and orchestrates the rendering of visible chunks.

Key functions:
- `drawBackground()`: Renders the map's background grid and tiles
- `drawForeground()`: Renders the foreground elements in two layers (dynamic and static)
- `drawWiresForegroundLayer()`: Renders the wires layer when that mode is active
- `drawVisibleChunks()`: Helper method that determines which chunks are visible and calls a specific render method on each
- `drawVisibleAggregates()`: Similar to `drawVisibleChunks()` but for aggregated chunks when zoomed out

### MapChunkView

The `MapChunkView` class extends `MapChunk` and handles the rendering of a single map chunk. It implements methods for drawing different layers of the chunk and manages its own dirty state.

Key functions:
- `markDirty()`: Marks the chunk for re-rendering and increments the render iteration
- `drawBackgroundLayer()`: Renders the background elements (resource nodes, belt underlays)
- `drawForegroundDynamicLayer()`: Renders dynamic elements (items on belts, ejectors, acceptors)
- `drawForegroundStaticLayer()`: Renders static elements (buildings, displays, storage)
- `drawWiresForegroundLayer()`: Renders wire-related elements when in wire mode
- `generateOverlayBuffer()`: Creates the zoomed-out overview representation of the chunk

## Rendering Process

The rendering process follows a specific pipeline to efficiently render only what's needed:

```mermaid
flowchart TD
    Start["Game Update"] --> Determine["Determine Visible Chunks"]
    Determine --> CacheCheck["Check Cached Buffers"]
    CacheCheck --> RenderBG["Render Background Layer"]
    RenderBG --> RenderFGDyn["Render Foreground Dynamic Layer"]
    RenderFGDyn --> RenderFGStat["Render Foreground Static Layer"]
    RenderFGStat --> WireCheck{"Is Wires Layer Active?"}
    WireCheck -- Yes --> RenderWires["Render Wires Layer"]
    WireCheck -- No --> Finish["Complete Frame"]
    RenderWires --> Finish
    Finish --> Start
    
    MarkDirty["Entity Changes"] --> EntityChanged["Mark Affected Chunks Dirty"]
    EntityChanged --> CacheCheck
```

Sources: [src/js/game/map_view.js:133-262](), [src/js/game/map_chunk_view.js:52-114](), [src/js/game/map_view.js:49-63]()

The rendering process begins by determining which chunks are visible in the current camera view. Then:

1. The background layer is rendered first (grid, resources, belt underlays)
2. The foreground dynamic layer is rendered next (moving items, ejectors, acceptors)
3. The foreground static layer follows (buildings, displays, storage units)
4. If the wires layer is active, it's rendered as an overlay

When an entity changes (is placed, modified, or removed), the chunks containing that entity are marked as dirty, triggering a re-render of those chunks in the next frame.

### Layer Drawing Order

Each layer in a chunk is drawn in a specific order to ensure proper visual hierarchy:

1. **Background Layer**:
   - Zone system
   - Map resources (if game mode has resources)
   - Belt underlays
   - Belt system

2. **Foreground Dynamic Layer**:
   - Item ejector system
   - Item acceptor system
   - Miner system

3. **Foreground Static Layer**:
   - Static map entities
   - Lever system
   - Display system
   - Storage system
   - Constant producer system
   - Goal acceptor system
   - Item processor overlays

4. **Wires Layer** (when active):
   - Wire system
   - Static map entities (wire mode)
   - Wired pins system

Sources: [src/js/game/map_chunk_view.js:52-114](), [src/js/game/map_chunk_view.js:297-306]()

## Optimization Techniques

The rendering system employs several optimization techniques to maintain performance:

### 1. Visibility Culling

Only chunks that are visible within the camera view are rendered, which is handled by `drawVisibleChunks()` and `drawVisibleAggregates()` methods in `MapView`. The culling algorithm calculates which chunks are within the view rectangle and only processes those:

```javascript
// Simplified culling logic from MapView.drawVisibleChunks
const cullRange = parameters.visibleRect.allScaled(1 / globalConfig.tileSize);
const chunkStartX = Math.floor(minX / globalConfig.mapChunkSize);
const chunkStartY = Math.floor(minY / globalConfig.mapChunkSize);
const chunkEndX = Math.floor(maxX / globalConfig.mapChunkSize);
const chunkEndY = Math.floor(maxY / globalConfig.mapChunkSize);

// Only render chunks in this range
for (let chunkX = chunkStartX; chunkX <= chunkEndX; ++chunkX) {
    for (let chunkY = chunkStartY; chunkY <= chunkEndY; ++chunkY) {
        const chunk = this.root.map.getChunk(chunkX, chunkY, true);
        method.call(chunk, parameters);
    }
}
```

Sources: [src/js/game/map_view.js:147-172](), [src/js/game/map_view.js:180-206]()

### 2. Canvas Buffer Management

The game uses a sophisticated buffer management system to reuse canvas elements rather than constantly creating and destroying them:

```mermaid
flowchart TD
    RequestBuffer["Request Buffer"] --> ExistingBuffer{"Buffer Exists in Cache?"}
    ExistingBuffer -- Yes --> RetrieveBuffer["Retrieve from Cache"]
    ExistingBuffer -- No --> CreateBuffer["Create New Buffer"]
    CreateBuffer --> AddToCache["Add to Cache"]
    RetrieveBuffer --> UpdateLastUse["Update Last Used Timestamp"]
    AddToCache --> UpdateLastUse
    UpdateLastUse --> ReturnBuffer["Return Buffer"]
    
    GameFrame["Game Frame Started"] --> ShouldGC{"Time for GC?"}
    ShouldGC -- Yes --> GarbageCollect["Garbage Collect"]
    GarbageCollect --> RemoveOld["Remove Old Buffers"]
    RemoveOld --> ClearBacklog["Clear Backlog if Too Large"]
```

Sources: [src/js/core/buffer_maintainer.js:18-195](), [src/js/core/buffer_utils.js:105-194](), [src/js/core/buffer_utils.js:210-244]()

The `BufferMaintainer` class tracks canvas usage and periodically performs garbage collection to free up unused canvases. Buffers that haven't been used recently are moved to a backlog, which is cleaned up if it grows too large.

### 3. Dirty Flag System

The rendering system uses a dirty flag mechanism to only re-render chunks that have changed:

```javascript
// When an entity changes, mark the affected chunks as dirty
onEntityChanged(entity) {
    const staticComp = entity.components.StaticMapEntity;
    if (staticComp) {
        const rect = staticComp.getTileSpaceBounds();
        for (let x = rect.x; x <= rect.right(); ++x) {
            for (let y = rect.y; y <= rect.bottom(); ++y) {
                this.root.map.getOrCreateChunkAtTile(x, y).markDirty();
            }
        }
    }
}

// In MapChunkView
markDirty() {
    ++this.renderIteration;
    this.renderKey = this.x + "/" + this.y + "@" + this.renderIteration;
    this.root.map.getAggregateForChunk(this.x, this.y, true).markDirty(this.x, this.y);
}
```

Sources: [src/js/game/map_view.js:49-63](), [src/js/game/map_chunk_view.js:42-47]()

When an entity is added, removed, or modified, all chunks containing that entity are marked as dirty. The next time the chunk is rendered, it will generate a new render key and update its buffers.

### 4. DPI Handling

The system handles different device pixel ratios to ensure crisp rendering on all devices:

```javascript
// From DPI manager
export function prepareHighDPIContext(context, smooth = true) {
    const dpi = getDeviceDPI();
    context.scale(dpi, dpi);

    if (smooth) {
        context.imageSmoothingEnabled = true;
        // ... other smoothing settings
    } else {
        context.imageSmoothingEnabled = false;
        // ... disable smoothing
    }
}
```

Sources: [src/js/core/dpi_manager.js:38-52](), [src/js/game/map_view.js:21-27]()

## Theming System Integration

The rendering system integrates with the game's theming system to apply different visual styles based on the selected theme (light or dark):

```javascript
// Creating background canvas with theme colors
context.fillStyle = THEME.map.background;
context.fillRect(0, 0, dims, dims);

const borderWidth = THEME.map.gridLineWidth;
context.fillStyle = THEME.map["grid" + key[0].toUpperCase() + key.substring(1)] || "red";
context.fillRect(0, 0, dims, borderWidth);
// ... more drawing with theme colors
```

Sources: [src/js/game/map_view.js:107-129](), [src/js/game/themes/light.json:1-77](), [src/js/game/themes/dark.json:1-75]()

The theme system defines colors and styles for various map elements:
- Background color
- Grid line styles and colors
- Resource colors
- Selection overlay styling
- Wire colors
- And many other visual aspects

## Wires Layer Rendering

When the player switches to the wires layer, the rendering system applies a special overlay effect:

```mermaid
flowchart TD
    SwitchLayers["Switch Layers (Key Press)"] --> InWireMode{"Current Layer = 'wires'?"}
    InWireMode -- Yes --> SwitchToRegular["Switch to Regular Layer"]
    InWireMode -- No --> CheckUnlocked{"Wires Unlocked?"}
    CheckUnlocked -- Yes --> SwitchToWires["Switch to Wires Layer"]
    CheckUnlocked -- No --> DoNothing["Do Nothing"]
    
    SwitchToWires --> UpdateAlpha["Update Overlay Alpha"]
    SwitchToRegular --> UpdateAlpha
    UpdateAlpha --> DrawWireOverlay["Draw Wire Overlay"]
    DrawWireOverlay --> RenderWireEntities["Render Wire Entities"]
```

Sources: [src/js/game/hud/parts/wires_overlay.js:29-46](), [src/js/game/hud/parts/wires_overlay.js:118-151](), [src/js/game/map_chunk_view.js:297-306]()

The wires layer overlay applies a color tint to the entire map and shows wire-specific entities and connections. The transition between layers is animated with a fade effect for a smoother user experience.

## Extending the Rendering System

The rendering system includes hooks for mods to extend the rendering functionality:

```javascript
// Mod hook system in MapChunkView
export const MOD_CHUNK_DRAW_HOOKS = {
    backgroundLayerBefore: [],
    backgroundLayerAfter: [],
    foregroundDynamicBefore: [],
    foregroundDynamicAfter: [],
    staticBefore: [],
    staticAfter: [],
};

// Example usage in drawBackgroundLayer
MOD_CHUNK_DRAW_HOOKS.backgroundLayerBefore.forEach(systemId =>
    systems[systemId].drawChunk(parameters, this)
);
```

Sources: [src/js/game/map_chunk_view.js:11-20](), [src/js/game/map_chunk_view.js:56-58](), [src/js/game/map_chunk_view.js:71-73]()

This hook system allows mods to inject rendering code before or after the built-in rendering steps, enabling custom visual effects and rendering modifications without changing the core code.

## Example: Smooth Zooming Mod

The rendering system's flexibility is demonstrated by mods like the Smooth Zooming mod, which extends the camera system to provide smoother zoom transitions:

```javascript
// From smooth_zooming.js mod
this.modInterface.extendClass(shapez.Camera, ({ $old }) => ({
    internalUpdateZooming(now, dt) {
        if (!this.currentlyPinching && this.desiredZoom !== null) {
            const diff = this.zoomLevel - this.desiredZoom;
            if (Math.abs(diff) > 0.0001) {
                // Smooth interpolation logic
                const speed = 0.0005;
                let step = Math.sign(diff) * Math.min(speed, Math.abs(diff));
                const pow = 1 / 2;
                this.zoomLevel = Math.pow(Math.pow(this.zoomLevel, pow) - step, 1 / pow);
            } else {
                this.zoomLevel = this.desiredZoom;
                this.desiredZoom = null;
            }
        }
    }
}));
```

Sources: [mod_examples/smooth_zooming.js:39-54]()

The mod extends the camera system to provide smoother zoom transitions, which directly affects how the map rendering system behaves when the player zooms in or out.

## Conclusion

The Map & Chunk Rendering system in shapez.io employs a sophisticated chunking approach combined with various optimization techniques to efficiently render the game world. By dividing the map into chunks, managing canvas buffers efficiently, and only rendering what's visible, the game can handle large factories while maintaining good performance.

The system's layered rendering approach, dirty flag mechanism, and integration with the theme system create a visually consistent and responsive experience. Additionally, the modding hooks enable developers to extend and customize the rendering system without modifying core code.

---

# Page: Themes & Visual Styling

# Themes & Visual Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- mod_examples/smooth_zooming.js
- res/ui/main_menu/patreon.svg
- res/ui/shapez2.png
- src/js/changelog.js
- src/js/core/buffer_maintainer.js
- src/js/core/buffer_utils.js
- src/js/core/dpi_manager.js
- src/js/game/hud/parts/wires_overlay.js
- src/js/game/map_chunk_view.js
- src/js/game/map_view.js
- src/js/game/themes/dark.json
- src/js/game/themes/light.json
- src/js/profile/application_settings.js
- src/js/profile/setting_types.js
- src/js/states/settings.js
- version

</details>



This document describes the theming system in shapez.io, which allows for different visual styles throughout the game. The theming system affects both the game UI and the in-game map rendering, providing consistent visual styling across the application.

## Overview

Shapez.io implements a theming system that supports multiple visual styles, with light and dark themes built in by default. The theming system allows for customizing colors and visual properties of various game elements including:

- Map background and grid
- Item outlines and backgrounds
- Selection overlays and highlights
- Resource colors
- UI elements and tooltips

## Theme System Architecture

The theme system is organized around JSON theme definitions, a theme settings system, and application mechanisms that apply these themes to various parts of the game.

```mermaid
graph TD
    A["Theme JSON Files"] -->|loaded into| B["THEMES Object"]
    B -->|referenced by| C["THEME Current Theme"]
    D["ApplicationSettings"] -->|controls| E["Theme Selection"]
    E -->|updates| C
    C -->|applied to| F["Map Rendering"]
    C -->|applied to| G["UI Elements"]
    C -->|applied to| H["Item Rendering"]
    I["User"] -->|changes via| J["Settings UI"]
    J -->|updates| D
```

Sources: [src/js/profile/application_settings.js:8-9](), [src/js/game/map_view.js:6](), [src/js/game/map_chunk_view.js:7]()

## Theme Configuration

### Available Themes

The game includes two built-in themes:

1. **Light Theme** - The default theme with a light appearance
2. **Dark Theme** - An alternative dark appearance

```mermaid
graph LR
    A["THEMES Object"] --> B["light.json"]
    A --> C["dark.json"]
    B --> D["Light Theme Properties"]
    C --> E["Dark Theme Properties"]
    
    D --> F["Light Map Background: #eceef2"]
    D --> G["Light Grid: #e3e7ea"]
    D --> H["Light Item Outline: #55575a"]
    
    E --> I["Dark Map Background: #3e3f47"]
    E --> J["Dark Grid: rgba(255, 255, 255, 0.02)"]
    E --> K["Dark Item Outline: #111418"]
```

Sources: [src/js/game/themes/light.json](), [src/js/game/themes/dark.json]()

### Theme Structure

Each theme is defined in a JSON file with a consistent structure. The main sections include:

| Section | Purpose |
|---------|---------|
| `map` | Defines colors and styles for the game map |
| `items` | Defines appearance of in-game items |
| `shapeTooltip` | Defines styling for shape tooltips |

The `map` section contains numerous sub-properties including:

- `background` - Map background color
- `gridRegular` - Regular grid line color
- `gridPlacing` - Grid color when placing buildings
- `selectionOverlay` - Color for selection highlights
- `resources` - Colors for different resource types
- `wires` - Colors for wire layer elements

Sources: [src/js/game/themes/light.json:1-77](), [src/js/game/themes/dark.json:1-75]()

## Theme Application

### Applying Themes

When a theme is selected, the following process occurs:

1. The `applyGameTheme()` function is called with the theme ID
2. The HTML document root gets a `data-theme` attribute set to the theme ID
3. The current theme becomes active for all rendering systems

```mermaid
sequenceDiagram
    participant User
    participant Settings as Settings UI
    participant AppSettings as Application Settings
    participant DOM as Document Element
    participant Renderer as Game Renderers

    User->>Settings: Select theme
    Settings->>AppSettings: updateSetting("theme", id)
    AppSettings->>DOM: Set data-theme attribute
    AppSettings->>Renderer: Apply new theme colors
    Renderer->>Renderer: Reinitialize cached canvases
```

Sources: [src/js/profile/application_settings.js:212-219]()

### Map Background Rendering

The map background is one of the main visual elements affected by theming. The background is rendered using cached canvases that are initialized with the current theme colors:

```mermaid
graph TD
    A["Initialize Background"] -->|create| B["Offscreen Buffer"]
    B -->|set| C["Background Color"]
    B -->|set| D["Grid Color"]
    B -->|draw| E["Grid Lines"]
    E -->|cache as| F["Background Canvas"]
    F -->|used for| G["Map Rendering"]
```

The map uses theme values for:
- Background color
- Grid line color and width
- Selection overlay appearance
- Resource and building colors

Sources: [src/js/game/map_view.js:107-131](), [src/js/game/map_chunk_view.js:142-146]()

### Wire Layer Styling

The wire layer has its own theme properties controlling its appearance:

```mermaid
graph TD
    A["Wire Layer Render"] --> B{"Is Wire Layer Active?"}
    B -->|Yes| C["Apply Wire Theme"]
    B -->|No| D["Skip Wire Styling"]
    C --> E["Apply Overlay Color"]
    C --> F["Apply Pattern"]
    C --> G["Render Wires"]
```

Sources: [src/js/game/hud/parts/wires_overlay.js:119-151]()

## Theme Settings Interface

Users can change themes through the settings UI, which is only available in the full version of the game:

```mermaid
graph TD
    A["Settings UI"] --> B["Theme Setting"]
    B -->|defined as| C["EnumSetting"]
    C -->|options from| D["THEMES Object"]
    C -->|on change| E["applyGameTheme()"]
    E --> F["Update Visual Appearance"]
```

The theme setting is categorized under "userInterface" in the settings menu and requires the extended settings feature to be enabled.

Sources: [src/js/profile/application_settings.js:206-223](), [src/js/states/settings.js:60-101]()

## Theme Integration with Canvas Rendering

The game extensively uses canvas buffers for rendering, which need to be refreshed when the theme changes:

```mermaid
graph TD
    A["Theme Change"] --> B["Mark Canvas Dirty"]
    B --> C["Garbage Collect Old Buffers"]
    C --> D["Reinitialize Canvases"]
    D --> E["Apply New Theme Colors"]
    E --> F["Render with New Theme"]
```

Various rendering systems maintain cached versions of backgrounds and other themed elements, which must be regenerated when the theme changes.

Sources: [src/js/core/buffer_maintainer.js:18-195](), [src/js/core/buffer_utils.js:104-195]()

## Theme DPI Considerations

The game supports different device pixel ratios (DPI), which affects how themes are rendered:

```mermaid
graph TD
    A["Initialize Themed Canvas"] --> B["Get Device DPI"]
    B --> C["Create Canvas with DPI Scaling"]
    C --> D["Apply Theme Colors"]
    D --> E["Scale Drawing Operations"]
```

For themed elements that need to look crisp on high-DPI displays, the background cache DPI is set higher than 1 (typically 2 or 4).

Sources: [src/js/game/map_view.js:21-22](), [src/js/core/dpi_manager.js:8-60]()

## Creating Custom Themes

While not directly supported through the UI, the theme system's architecture would allow for custom themes by:

1. Creating a new JSON file following the existing theme structure
2. Adding the theme to the `THEMES` object
3. Making it available in the theme setting options

This would require modifying the source code or creating a mod.

## Conclusion

The theming system in shapez.io provides a flexible way to change the game's visual appearance. The system is well-integrated with the game's rendering pipeline and settings UI, making it easy for players to switch between different visual styles according to their preferences.

---

# Page: Build Pipeline

# Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gulp/babel.config.js
- gulp/buildutils.js
- gulp/css.js
- gulp/docs.js
- gulp/ftp.js
- gulp/gulpfile.js
- gulp/image-resources.js
- gulp/package.json
- gulp/sounds.js
- gulp/yarn.lock
- package.json
- res_raw/atlas.json
- src/css/animations.scss
- src/js/platform/browser/sound.js
- src/js/platform/sound.js
- src/js/translations.js
- yarn.lock

</details>



## Purpose and Overview

The build pipeline in shapez.io is responsible for transforming the source code, assets, and other resources into deployable formats for different platforms. This includes processing JavaScript code, bundling assets, optimizing images, compiling SCSS to CSS, processing sounds, and generating deployable packages for web browsers and standalone applications.

This document focuses on the build system architecture and process. For information about the asset pipeline specifically, see [Asset Pipeline](#6.1).

Sources: [gulp/gulpfile.js:1-318](), [package.json:1-106]()

## Architecture Overview

The build pipeline is built on [Gulp](https://gulpjs.com/), a task runner that automates various development workflows. The system is organized into modular task sets for different aspects of the build process.

```mermaid
flowchart TD
    subgraph "Build Pipeline Architecture"
        gulpfile["gulpfile.js"] --> imgres["Image Resources"]
        gulpfile --> css["CSS Processing"]
        gulpfile --> sounds["Sounds Processing"]
        gulpfile --> js["JavaScript Bundling"]
        gulpfile --> html["HTML Generation"]
        gulpfile --> ftp["FTP Deployment"]
        gulpfile --> standalone["Standalone Builds"]
        gulpfile --> translations["Translations"]
        
        imgres --> atlas["Atlas Generation"]
        imgres --> imageOpt["Image Optimization"]
        
        sounds --> sfx["SFX Processing"]
        sounds --> music["Music Processing"]
        
        js --> webpack["Webpack Bundling"]
        js --> babel["Babel Transpilation"]
        
        standalone --> steam["Steam Packaging"]
        standalone --> electron["Electron Packaging"]
    end
```

Sources: [gulp/gulpfile.js:43-55](), [gulp/package.json:1-124]()

## Build Configuration

The build system is configured through several files:

- **package.json**: Defines dependencies and scripts for running various build tasks
- **gulp/package.json**: Dependencies specific to the build system
- **gulp/babel.config.js**: Configuration for JavaScript transpilation
- **gulp/build_variants.js**: Defines different build targets

### Build Variants

The build pipeline supports multiple build variants for different platforms and distribution channels:

```mermaid
flowchart TD
    subgraph "Build Variants"
        root["Build Variants"] --> web["Web Variants"]
        root --> standalone["Standalone Variants"]
        
        web --> webDev["web-dev\n(Development)"]
        web --> webLocalhost["web-localhost\n(Local Testing)"]
        web --> webShapezio["web-shapezio\n(Production)"]
        web --> webShapezioBeta["web-shapezio-beta\n(Beta)"]
        
        standalone --> steam["standalone-steam\n(Steam Release)"]
        standalone --> steamDemo["standalone-steam-demo\n(Steam Demo)"]
        standalone --> steamChina["standalone-steam-china\n(China)"]
        standalone --> steamChinaDemo["standalone-steam-china-demo\n(China Demo)"]
    end
```

For each variant, the build system generates appropriate task chains to build, bundle, and serve the application.

Sources: [gulp/gulpfile.js:238-278]()

## Build Process

The build process consists of several stages that run in sequence for a complete build:

```mermaid
flowchart LR
    subgraph "Build Process Flow"
        start["Start Build"] --> cleanup["Clean Up"]
        cleanup --> prepare["Prepare Resources"]
        prepare --> buildResources["Build Resources"]
        buildResources --> buildCode["Build Code"]
        buildCode --> postBuild["Post-Build Tasks"]
        postBuild --> bundle["Bundle (If Standalone)"]
    end
```

### 1. Cleanup

The first stage cleans up previous build artifacts to ensure a fresh build.

```javascript
// Clean up tasks
gulp.task("utils.cleanup", 
    gulp.series("utils.cleanBuildFolder", "utils.cleanImageBuildFolder", "utils.cleanBuildTempFolder")
);
```

Sources: [gulp/gulpfile.js:94-97]()

### 2. Preparation

This stage sets up the build environment:

```javascript
// Preparation tasks
gulp.task("build.prepare.dev",
    gulp.series(
        "utils.cleanup",
        "utils.copyAdditionalBuildFiles",
        "localConfig.findOrCreate",
        "imgres.buildAtlas",
        "imgres.atlasToJson",
        "imgres.atlas",
        "sounds.dev",
        "imgres.copyImageResources",
        "imgres.copyNonImageResources",
        "translations.fullBuild",
        "css.dev"
    )
);
```

Sources: [gulp/gulpfile.js:220-235]()

### 3. Resource Building

The system builds and processes various resources:

- **Texture Atlas**: Images are packed into atlases for efficient rendering
- **Sounds**: Processed and optimized
- **Translations**: Converted from YAML to JSON
- **CSS**: Compiled from SCSS and optimized

Sources: [gulp/gulpfile.js:209-209](), [gulp/image-resources.js:1-206](), [gulp/sounds.js:1-135]()

### 4. Code Building

JavaScript code is transpiled using Babel and bundled with Webpack:

```javascript
// Code building tasks
gulp.task(buildName + ".code",
    gulp.series(
        data.standalone ? "sounds.fullbuildHQ" : "sounds.fullbuild",
        "translations.fullBuild",
        "js." + variant + ".prod"
    )
);
```

Sources: [gulp/gulpfile.js:243-251]()

### 5. Post-Build

Post-build tasks include final optimizations and cleanup:

```javascript
gulp.task("step.postbuild", gulp.series("imgres.cleanupUnusedCssInlineImages", "step.deleteEmpty"));
```

Sources: [gulp/gulpfile.js:215-215]()

### 6. Bundling (for Standalone)

For standalone variants, the system packages the application:

```javascript
gulp.task("bundle." + variant + ".from-windows", 
    gulp.series(buildName, "standalone." + variant + ".build-from-windows")
);
```

Sources: [gulp/gulpfile.js:263-270]()

## Asset Processing Pipeline

The build system includes specialized pipelines for different types of assets:

```mermaid
flowchart TD
    subgraph "Asset Processing Pipeline"
        assets["Source Assets"] --> images["Image Assets"]
        assets --> soundFiles["Sound Files"]
        assets --> cssFiles["CSS/SCSS Files"]
        assets --> jsFiles["JavaScript"]
        
        images --> buildAtlas["Build Atlas"]
        images --> atlasToJson["Convert Atlas to JSON"]
        images --> optimizeImages["Optimize Images"]
        
        buildAtlas --> atlasTexture["Atlas Textures"]
        
        soundFiles --> sfxSprites["Generate SFX Sprites"]
        soundFiles --> musicProcess["Process Music"]
        
        sfxSprites --> optimizeSfx["Optimize SFX"]
        
        cssFiles --> sassCompile["Compile SCSS"]
        sassCompile --> postCssProcess["PostCSS Processing"]
        postCssProcess --> minifyCss["Minify CSS"]
        
        jsFiles --> babelTranspile["Babel Transpilation"]
        babelTranspile --> webpackBundle["Webpack Bundle"]
    end
```

### Image Processing

Images are processed using a LibGDX texture packer to create optimized sprite atlases:

```javascript
gulp.task("imgres.buildAtlas", cb => {
    const config = JSON.stringify("../res_raw/atlas.json");
    const source = JSON.stringify("../res_raw");
    const dest = JSON.stringify("../res_built/atlas");
    
    // Execute texture packer
    execute(`java -jar runnable-texturepacker.jar ${source} ${dest} atlas0 ${config}`);
    // ...
});
```

Sources: [gulp/image-resources.js:75-115](), [res_raw/atlas.json:1-22]()

### Sound Processing

Sounds are processed into sprites for efficient loading and playback:

```javascript
gulp.task("sounds.sfxGenerateSprites", () => {
    return gulp
        .src([path.join(soundsDir, "sfx", "**", "*.wav"), path.join(soundsDir, "sfx", "**", "*.mp3")])
        .pipe($.plumber())
        .pipe(
            audiosprite({
                format: "howler",
                output: "sfx",
                gap: 0.1,
                export: "mp3",
            })
        )
        .pipe(gulp.dest(path.join(builtSoundsDir)));
});
```

Sources: [gulp/sounds.js:76-89](), [src/js/platform/sound.js:1-294](), [src/js/platform/browser/sound.js:1-209]()

### CSS Processing

CSS files are processed using SASS and PostCSS for optimizations:

```javascript
function mainTask({ cachebust, isProd }) {
    return gulp
        .src("../src/css/main.scss", { cwd: __dirname })
        .pipe($.plumber())
        .pipe($.dartSass.sync().on("error", $.dartSass.logError))
        .pipe(
            $.postcss([
                $.postcssCriticalSplit({
                    blockTag: "@load-async",
                    output: "rest",
                }),
            ])
        )
        .pipe($.postcss(postcssPlugins(isProd, { cachebust })))
        .pipe(gulp.dest(buildFolder))
        .pipe(browserSync.stream());
}
```

Sources: [gulp/css.js:93-109](), [src/css/animations.scss:1-19]()

## Deployment Process

The build pipeline supports deployment to various environments:

```mermaid
flowchart TD
    subgraph "Deployment Workflows"
        build["Build Complete"] --> webDeploy["Web Deployment"]
        build --> standaloneDeploy["Standalone Deployment"]
        
        webDeploy --> ftpUpload["FTP Upload"]
        ftpUpload --> env["Environment"]
        
        env --> staging["Staging"]
        env --> production["Production"]
        
        standaloneDeploy --> steamBuild["Steam Build"]
        standaloneDeploy --> steam["Steam Platform"]
    end
```

### Web Deployment

Web deployment is handled through FTP:

```javascript
gulp.task("ftp.upload.${deployEnv}", 
    gulp.series(
        "ftp.writeVersion",
        `ftp.upload.${deployEnv}.game`,
        `ftp.upload.${deployEnv}.indexHtml`,
        `ftp.upload.${deployEnv}.additionalFiles`
    )
);
```

Sources: [gulp/ftp.js:87-95](), [gulp/buildutils.js:1-48]()

### Standalone Deployment

Standalone builds are bundled for distribution platforms like Steam:

```javascript
gulp.task("bundle.steam.from-windows",
    gulp.series(
        "utils.cleanBuildOutputFolder",
        "bundle.standalone-steam.from-windows",
        "bundle.standalone-steam-china.from-windows"
    )
);
```

Sources: [gulp/gulpfile.js:296-302]()

## Development Workflow

The development workflow is streamlined for efficient iteration:

```mermaid
flowchart LR
    subgraph "Development Workflow"
        start["Start Development"] --> serveTask["gulp (default)"]
        serveTask --> watchFiles["Watch Files"]
        watchFiles --> buildAuto["Automatic Rebuild"]
        buildAuto --> browserSync["Browser Refresh"]
        browserSync --> develop["Continue Development"]
        develop --> watchFiles
    end
```

The default gulp task sets up a development server with live reloading:

```javascript
gulp.task("default", gulp.series("serve.web-localhost"));
```

Sources: [gulp/gulpfile.js:317-317]()

File watching is configured to monitor changes and trigger appropriate rebuilds:

```javascript
function serveHTML({ version = "web-dev" }) {
    browserSync.init({
        server: [buildFolder, path.join(baseDir, "mod_examples")],
        port: 3005,
        // ...
    });

    // Watch for file changes
    gulp.watch(["../src/**/*.scss"], gulp.series("css.dev"));
    gulp.watch("../src/**/*.html", gulp.series("html." + version + ".dev"));
    // ...
}
```

Sources: [gulp/gulpfile.js:147-205]()

## Translation Pipeline

Translations are processed from YAML files to JSON for use in the game:

```javascript
gulp.task("translations.convertToJson", () => {
    // Process YAML to JSON
    // ...
});
```

The game loads translations through a central system:

```javascript
export function updateApplicationLanguage(id) {
    logger.log("Setting application language:", id);

    const data = LANGUAGES[id];

    if (!data) {
        logger.error("Unknown language:", id);
        return;
    }

    if (data.data) {
        logger.log("Applying translations ...");
        matchDataRecursive(T, data.data);
    }
}
```

Sources: [src/js/translations.js:1-138]()

## Build Scripts

The package.json file defines several useful scripts for the build process:

| Script | Purpose |
|--------|---------|
| `dev` | Start local development server |
| `devStandalone` | Start standalone development server |
| `tslint` | Run TypeScript linting |
| `lint` | Run ESLint |
| `publishOnItch` | Publish to Itch.io platform |
| `publishOnSteam` | Publish to Steam platform |
| `publishWeb` | Deploy web version |
| `syncTranslations` | Sync translation files |

Sources: [package.json:9-23]()

## Conclusion

The shapez.io build pipeline is a comprehensive system for transforming source code and assets into deployable packages for different platforms. It efficiently handles various asset types, supports multiple build variants, and provides streamlined workflows for both development and deployment.

---

# Page: Asset Pipeline

# Asset Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gulp/docs.js
- gulp/ftp.js
- gulp/gulpfile.js
- gulp/image-resources.js
- gulp/sounds.js
- res_raw/atlas.json
- src/js/game/meta_building_registry.js
- src/js/platform/browser/sound.js
- src/js/platform/sound.js
- src/js/translations.js

</details>



## Purpose and Scope

This document details the asset pipeline in shapez.io, explaining how raw game assets (images, sounds, and other resources) are processed, optimized, and made available to the game during runtime. The asset pipeline handles transformation of raw resource files into optimized formats for different build targets, including web and standalone versions.

For information about creating standalone builds of the game, see [Standalone Builds](#6.2).

Sources: [gulp/gulpfile.js:1-318]()

## Overview of the Asset Pipeline

The shapez.io asset pipeline processes several types of assets through a series of transformation steps using gulp tasks. These tasks handle everything from texture atlas generation to sound compression.

```mermaid
flowchart TD
    subgraph "Raw Assets"
        A["res_raw/"] --> |"Images"| B["res_raw/*.png"]
        A --> |"Sound Effects"| C["res_raw/sounds/sfx/*.mp3, *.wav"]
        A --> |"Music"| D["res_raw/sounds/music/*.mp3, *.wav"]
        A --> |"Atlas Config"| E["res_raw/atlas.json"]
    end

    subgraph "Processing"
        F["Image Optimization"]
        G["Atlas Generation"]
        H["Sound Sprite Creation"]
        I["Music Encoding"]
    end

    subgraph "Built Assets"
        J["build/res/"]
        K["res_built/atlas/"]
        L["res_built/sounds/"]
        M["src/js/built-temp/"]
    end

    B --> F
    B --> G
    E --> G
    C --> H
    D --> I
    
    F --> J
    G --> K
    K --> J
    H --> L
    L --> J
    H -->|"JSON Sprite Data"| M
    I --> L
```

Sources: [gulp/gulpfile.js:73-107](), [gulp/image-resources.js:1-206](), [gulp/sounds.js:1-135]()

## Asset Types and Organization

The shapez.io codebase organizes assets into several directories:

| Directory | Purpose | Content Types |
|-----------|---------|--------------|
| `res_raw/` | Raw unprocessed assets | Original images, audio files, atlas configuration |
| `res_built/` | Intermediate processed assets | Compiled atlas files, processed audio |
| `build/res/` | Final assets for the game | Optimized assets ready for distribution |
| `src/js/built-temp/` | Generated asset metadata | JSON files for sprite data, translations |

### Raw Asset Structure

```mermaid
flowchart LR
    subgraph "res_raw/"
        A["atlas.json"] --> |"Atlas Configuration"|B["Atlas Settings"]
        C["sounds/"] --> D["sfx/"]
        C --> E["music/"]
        F["images/"] --> G["Game Graphics"]
    end
```

Sources: [res_raw/atlas.json:1-22](), [gulp/image-resources.js:12-18]()

## Image Processing Pipeline

The image pipeline focuses on generating and optimizing texture atlases and other images for the game.

### Texture Atlas Generation

The texture atlas system combines multiple small images into larger texture sheets, improving rendering performance and reducing draw calls.

```mermaid
flowchart TD
    A["res_raw/*.png"] --> B["Texture Packer"]
    C["res_raw/atlas.json"] --> B
    B --> D["res_built/atlas/*.atlas"]
    D --> E["Atlas To JSON Converter"]
    E --> F["res_built/atlas/*.json"]
    D --> G["res_built/atlas/*.png"]
    F --> H["atlas0.json (Game Use)"]
    G --> I["atlas0.png (Game Use)"]
    G --> J["Image Optimization"]
    J --> K["Optimized Images"]
    K --> L["build/res/"]
```

Sources: [gulp/image-resources.js:73-140](), [res_raw/atlas.json:1-22]()

### Atlas Configuration

The atlas generation is controlled by a configuration file that specifies parameters like padding, maximum dimensions, and scaling.

Key settings in `atlas.json`:
- Multiple scale factors (0.25, 0.5, 0.75) for different quality levels
- Maximum atlas dimensions of 2048×2048
- Padding and edge padding for sprite separation
- Whitespace stripping and duplicate padding options

Sources: [res_raw/atlas.json:1-22](), [gulp/image-resources.js:73-140]()

### Image Optimization

Images are processed with different optimization strategies:

| Type | Processing | Tool | Settings |
|------|------------|------|----------|
| Lossless | No quality loss | OptiPNG | Optimization level 3 |
| Lossy | Reduced file size | PNGQuant | Quality 65-90%, dithering disabled |
| JPEG | Compressed | MozJPEG | 80% quality, 8MB max memory |
| SVG | Optimized | SVGO | Default settings |
| GIF | Optimized | Gifsicle | Optimization level 3, 128 colors |

Sources: [gulp/image-resources.js:24-60]()

## Sound Processing Pipeline

The sound pipeline processes audio files for different build targets and quality levels.

```mermaid
flowchart TD
    subgraph "Raw Audio Files"
        A["res_raw/sounds/music/*.wav, *.mp3"]
        B["res_raw/sounds/sfx/*.wav, *.mp3"]
    end

    subgraph "Processing"
        C["Music Encoder (Low Quality)"]
        D["Music Encoder (High Quality)"]
        E["Sound Sprite Generator"]
        F["Sound Sprite Optimizer"]
    end

    subgraph "Output"
        G["res_built/sounds/music/*.mp3"]
        H["res_built/sounds/sfx.mp3"]
        I["res_built/sounds/sfx.json"]
        J["src/js/built-temp/sfx.json"]
    end

    A --> C
    A --> D
    B --> E
    E --> H
    E --> I
    H --> F
    F --> H
    I --> J

    subgraph "Build Folder"
        K["build/res/sounds/"]
    end

    G --> K
    H --> K
```

Sources: [gulp/sounds.js:1-135]()

### Music Processing

The music processing pipeline handles encoding music files with different quality settings for web and standalone versions:

| Build Type | Format | Bitrate | Channels | Sample Rate | Volume |
|------------|--------|---------|----------|-------------|--------|
| Web | MP3 | 48 kbps | Mono | 22,050 Hz | 0.15 |
| Standalone | MP3 | 256 kbps | Stereo | 44,100 Hz | 0.15 |

Sources: [gulp/sounds.js:25-73]()

### Sound Effects Processing

Sound effects are combined into a single sprite file using audiosprite:

1. All sound effects are combined into a single MP3 file
2. A JSON file is generated with timing information for each sound
3. The combined file is optimized (128 kbps, mono, 22,050 Hz)
4. The JSON sprite data is copied to the build-temp folder

Sources: [gulp/sounds.js:75-115]()

## Asset Loading in the Game

### Sound Loading System

The game uses a sound interface abstraction that supports different platform implementations:

```mermaid
classDiagram
    class SoundInterface {
        +sounds
        +music
        +currentMusic
        +initialize()
        +loadSound(key)
        +playUiSound(key)
        +play3DSound(key, position, root)
        +playThemeMusic(key)
    }

    class SoundInstanceInterface {
        +key
        +url
        +load()
        +play(volume)
        +deinitialize()
    }

    class MusicInstanceInterface {
        +key
        +url
        +load()
        +play(volume)
        +stop()
        +setVolume(volume)
        +isPlaying()
        +deinitialize()
    }

    class SoundImplBrowser {
        +initialize()
        +deinitialize()
    }

    class SoundSpritesContainer {
        +howl
        +loadingPromise
        +load()
        +play(volume, key)
        +deinitialize()
    }

    class WrappedSoundInstance {
        +spriteContainer
        +load()
        +play(volume)
        +deinitialize()
    }

    class MusicInstance {
        +howl
        +instance
        +playing
        +load()
        +play(volume)
        +stop()
        +setVolume(volume)
        +isPlaying()
        +deinitialize()
    }

    SoundInterface <|-- SoundImplBrowser
    SoundInstanceInterface <|-- WrappedSoundInstance
    MusicInstanceInterface <|-- MusicInstance
    SoundImplBrowser ..> WrappedSoundInstance
    SoundImplBrowser ..> MusicInstance
    WrappedSoundInstance ..> SoundSpritesContainer
```

Sources: [src/js/platform/sound.js:1-294](), [src/js/platform/browser/sound.js:1-209]()

### Sound Asset References

The game defines sound assets through constants:

```
SOUNDS = {
    uiClick, uiError, dialogError, dialogOk,
    swishHide, swishShow, badgeNotification,
    levelComplete, destroyBuilding, placeBuilding,
    placeBelt, copy, unlockUpgrade, tutorialStep
}

MUSIC = {
    theme: G_IS_STANDALONE ? "theme-full" : "theme-short"
}
```

Additional music tracks are available in the standalone version:
- `menu` - Menu background music
- `puzzle-full` - Full puzzle music track

Sources: [src/js/platform/sound.js:13-46]()

## Sprite Cache and Building Variants

### Building Sprite Cache

After textures are loaded, the game initializes a sprite cache for buildings:

```mermaid
flowchart LR
    A["initSpriteCache()"] --> B["For each building variant"]
    B --> C["Get sprite from meta instance"]
    B --> D["Get blueprint sprite"]
    B --> E["Get silhouette color"]
    C --> F["Store in variant.sprite"]
    D --> G["Store in variant.blueprintSprite"]
    E --> H["Store in variant.silhouetteColor"]
    B --> I["buildBuildingCodeCache()"]
```

Sources: [src/js/game/meta_building_registry.js:113-134]()

## Build Tasks and Variants

The asset pipeline includes numerous build tasks for different build variants, each with specific asset processing steps:

```mermaid
flowchart TD
    A["gulp build tasks"] --> B["build.prepare.dev"]
    A --> C["build.web-dev"]
    A --> D["build.web-shapezio"]
    A --> E["build.standalone-steam"]
    
    subgraph "Common Steps"
        F["utils.cleanup"]
        G["imgres.buildAtlas"]
        H["imgres.atlasToJson"]
        I["imgres.atlas"]
        J["translations.fullBuild"]
    end
    
    B --> F
    B --> G
    B --> H
    B --> I
    B --> K["sounds.dev"]
    B --> J
    
    C --> M["js.web-dev.prod"]
    D --> N["sounds.fullbuild"]
    D --> O["js.web-shapezio.prod"]
    E --> P["sounds.fullbuildHQ"]
    E --> Q["js.standalone-steam.prod"]
```

Sources: [gulp/gulpfile.js:220-302]()

### Build Variants

The game supports multiple build variants, each with different asset requirements:

| Variant | Description | Asset Quality |
|---------|-------------|---------------|
| web-localhost | Local development | Standard |
| web-dev | Development web build | Standard |
| web-shapezio | Production web build | Standard |
| web-shapezio-beta | Beta web build | Standard |
| standalone-steam | Steam standalone | High quality |
| standalone-steam-demo | Steam demo | High quality |
| standalone-steam-china | Chinese Steam version | High quality |

Sources: [gulp/gulpfile.js:238-278]()

## Deployment Process

The final stage of the asset pipeline is deployment to servers:

```mermaid
flowchart TD
    A["build.web-shapezio-beta"] --> B["ftp.upload.staging"]
    C["build.web-shapezio"] --> D["ftp.upload.prod"]
    
    subgraph "Upload Process"
        E["ftp.writeVersion"]
        F["ftp.upload.*.game"]
        G["ftp.upload.*.indexHtml"]
        H["ftp.upload.*.additionalFiles"]
    end
    
    B --> E
    B --> F
    B --> G
    B --> H
    
    D --> E
    D --> F
    D --> G
    D --> H
```

Version information is written to a `version.json` file containing:
- Commit hash
- App version
- Build timestamp

Sources: [gulp/ftp.js:1-102](), [gulp/gulpfile.js:280-288]()

## Asset Pipeline Summary

The shapez.io asset pipeline is a comprehensive system that:

1. Processes raw images into optimized texture atlases
2. Converts and optimizes audio for different build qualities
3. Manages sound sprites for efficient audio loading
4. Provides platform-specific implementations for asset loading
5. Handles different build variants with appropriate asset quality
6. Integrates with the deployment system

This system ensures assets are efficiently processed, optimized, and delivered to players while maintaining appropriate quality levels for different platforms.

Sources: [gulp/gulpfile.js:1-318](), [gulp/image-resources.js:1-206](), [gulp/sounds.js:1-135]()

---

# Page: Standalone Builds

# Standalone Builds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .eslintignore
- .eslintrc.yml
- .github/workflows/ci.yml
- .gitignore
- .prettierrc.yaml
- gulp/babel.config.js
- gulp/buildutils.js
- gulp/css.js
- gulp/package.json
- gulp/standalone.js
- gulp/yarn.lock
- package.json
- res/ui/building_tutorials/underground_belt-tier2.png
- src/css/animations.scss
- yarn.lock

</details>



This page documents the process of creating standalone desktop applications from the shapez.io web game. Standalone builds package the game as native applications for Windows, macOS, and Linux using Electron.

## Overview

The shapez.io standalone builds system allows developers to package the web-based game into distributables for desktop platforms. These standalone builds can be published to platforms like Steam and Itch.io.

Sources: [package.json:9-23](), [gulp/standalone.js:1-14]()

## Build Architecture

```mermaid
graph TD
    subgraph "Build Process"
        Prep["Preparation Phase"] --> Package["Packaging Phase"]
        Package --> Sign["Signing Phase (macOS only)"]
        Sign --> Publish["Publishing Phase"]
    end
    
    subgraph "Preparation Phase"
        Clean["cleanup"] --> CopyBase["copyPrefab"]
        CopyBase --> WriteConfig["writePackageJson"]
        WriteConfig --> MinCode["minifyCode"] 
        MinCode --> CopyGame["copyGamefiles"]
        CopyGame --> WriteID["writeAppId (if Steam)"]
    end
    
    subgraph "Packaging Phase"
        electron["electron-packager"] --> Windows["Windows Build"]
        electron --> Linux["Linux Build"]
        electron --> macOS["macOS Build"]
    end
    
    subgraph "Publishing Phase"
        Windows --> SteamPipe["Steam (steampipe)"]
        Linux --> SteamPipe
        macOS --> SteamPipe
        
        Windows --> Butler["Itch.io (butler)"]
        Linux --> Butler
        macOS --> Butler
    end
```

The standalone build process is implemented as a series of gulp tasks in the `gulp/standalone.js` file. It uses Electron to package the web application as a native desktop application.

Sources: [gulp/standalone.js:20-337]()

## Build Variants

The codebase supports different build variants, which are defined and configured for standalone builds. Each variant can have different configurations, such as different app IDs for Steam.

```mermaid
graph LR
    BuildVariants["BUILD_VARIANTS"] --> Steam["steam variant"]
    BuildVariants --> China["china variant"]
    BuildVariants --> WeGame["wegame variant"]
    
    Steam --> SteamBuild["Standalone Steam Build"]
    China --> ChinaBuild["Standalone China Build"]
    WeGame --> WeGameBuild["Standalone WeGame Build"]
    
    subgraph "Variant Properties"
        appId["steamAppId"]
        baseDir["electronBaseDir"]
        standalone["standalone: true"]
    end
```

The build variant system allows creating different versions of the game with specific configurations for different distribution channels.

Sources: [gulp/standalone.js:21-29](), [gulp/build_variants.js]()

## Directory Structure

```mermaid
graph TD
    root["Project Root"] --> buildOutput["build_output/"]
    buildOutput --> variant["variant/"]
    variant --> built["built/"]
    variant --> packagedApps["packaged apps/"]
    
    built --> nodeModules["node_modules/"]
    built --> packageJson["package.json"]
    built --> gameFiles["game files/"]
    built --> electronJs["*.js (electron files)"]
    built --> steamAppId["steam_appid.txt (if Steam)"]
    
    packagedApps --> win["shapez-win32-x64/"]
    packagedApps --> linux["shapez-linux-x64/"]
    packagedApps --> mac["shapez-darwin-x64/"]
```

The build process creates a structured output directory containing the prepared files and packaged applications.

Sources: [gulp/standalone.js:26-37](), [.gitignore:47-51]()

## Creating Standalone Builds

To create standalone builds, use the following commands:

| Command | Description |
|---------|-------------|
| `yarn devStandalone` | Run the standalone version in development mode |
| `yarn standalone.steam.build-from-windows` | Build Windows and Linux versions from a Windows environment |
| `yarn standalone.steam.build-from-darwin` | Build macOS version from a macOS environment |
| `yarn publishOnItchWindows` | Publish Windows build to Itch.io |
| `yarn publishOnItchLinux` | Publish Linux build to Itch.io |
| `yarn publishOnSteam` | Publish to Steam |
| `yarn publishStandalone` | Publish to both Steam and Itch.io |

Sources: [package.json:9-23]()

## Standalone Build Process In Detail

### Preparation Phase

The preparation phase consists of several steps that prepare the files for packaging:

1. **Cleanup**: Remove previous build artifacts
   ```javascript
   gulp.task(taskPrefix + ".prepare.cleanup", () => {
       return gulp.src(tempDestDir, { read: false, allowEmpty: true }).pipe($.clean({ force: true }));
   });
   ```

2. **Copy Prefab**: Copy base Electron files
   ```javascript
   gulp.task(taskPrefix + ".prepare.copyPrefab", () => {
       const requiredFiles = [
           path.join(electronBaseDir, "node_modules", "**", "*.*"),
           // ... other files
       ];
       return gulp.src(requiredFiles, { base: electronBaseDir }).pipe(gulp.dest(tempDestBuildDir));
   });
   ```

3. **Write App ID**: Add Steam App ID for Steam builds
   ```javascript
   gulp.task(taskPrefix + ".prepare.writeAppId", cb => {
       if (variantData.steamAppId) {
           fs.writeFileSync(
               path.join(tempDestBuildDir, "steam_appid.txt"),
               String(variantData.steamAppId)
           );
       }
       cb();
   });
   ```

4. **Write package.json**: Generate package.json for the standalone app
   ```javascript
   gulp.task(taskPrefix + ".prepare.writePackageJson", cb => {
       const packageJsonString = JSON.stringify({
           scripts: { start: pj.scripts.start },
           devDependencies: pj.devDependencies,
           dependencies: pj.dependencies,
           optionalDependencies: pj.optionalDependencies,
       }, null, 4);
       fs.writeFileSync(path.join(tempDestBuildDir, "package.json"), packageJsonString);
       cb();
   });
   ```

5. **Minify Code**: Optimize JavaScript code
   ```javascript
   gulp.task(taskPrefix + ".prepare.minifyCode", () => {
       return gulp.src(path.join(electronBaseDir, "*.js")).pipe(gulp.dest(tempDestBuildDir));
   });
   ```

6. **Copy Game Files**: Include the built game files
   ```javascript
   gulp.task(taskPrefix + ".prepare.copyGamefiles", () => {
       return gulp.src("../build/**/*.*", { base: "../build" }).pipe(gulp.dest(tempDestBuildDir));
   });
   ```

Sources: [gulp/standalone.js:31-103]()

### Packaging Phase

The packaging is done using `electron-packager`, which creates platform-specific builds:

```javascript
function packageStandalone(platform, arch, cb, isRelease = true) {
    // ... configuration setup
    packager({
        dir: tempDestBuildDir,
        appCopyright: "tobspr Games",
        appVersion: getVersion(),
        buildVersion: "1.0.0",
        arch,
        platform,
        asar: asar,
        executableName: "shapezio",
        icon: path.join(electronBaseDir, "favicon"),
        name: "shapez",
        out: tempDestDir,
        overwrite: true,
        appBundleId: "tobspr.shapezio." + variant,
        appCategoryType: "public.app-category.games",
        // ... additional options for macOS
    }).then(
        // ... handle success and failure callbacks
    );
}
```

Platform-specific tasks are defined for different platforms:
```javascript
gulp.task(taskPrefix + ".package.darwin64", cb => packageStandalone("darwin", "x64", cb, false));
gulp.task(taskPrefix + ".package.win64", cb => packageStandalone("win32", "x64", cb));
gulp.task(taskPrefix + ".package.linux64", cb => packageStandalone("linux", "x64", cb));
```

Sources: [gulp/standalone.js:105-285]()

### macOS Signing and Notarization

For macOS builds, additional steps are required for signing and notarization:

```javascript
// Manual signing with patched @electron/osx-sign
signAsync({
    app: appFileInner,
    hardenedRuntime: true,
    identity: process.env.SHAPEZ_CLI_APPLE_CERT_NAME,
    strictVerify: false,
    version: "16.0.7",
    type: "distribution",
    optionsForFile: f => {
        return {
            entitlements: path.join(__dirname, "entitlements.plist"),
            hardenedRuntime: true,
            signatureFlags: ["runtime"],
        };
    },
})
```

Notarization is done using the `electron-notarize` module:
```javascript
electronNotarize.notarize({
    appPath: path.join(appFile, "shapez.app"),
    tool: "legacy",
    appBundleId: "tobspr.shapezio.standalone",
    appleId: process.env.SHAPEZ_CLI_APPLE_ID,
    appleIdPassword: process.env.SHAPEZ_CLI_APPLE_APP_PW,
    teamId: process.env.SHAPEZ_CLI_APPLE_TEAM_ID,
})
```

Sources: [gulp/standalone.js:209-281](), [gulp/package.json:71-122]()

### Publishing to Platforms

The standalone builds can be published to Steam and Itch.io using the following scripts:

```javascript
// Publishing to Itch.io
"publishOnItchWindows": "butler push tmp_standalone_files/shapez.io-standalone-win32-x64 tobspr/shapezio:windows --userversion-file version",
"publishOnItchLinux": "butler push tmp_standalone_files/shapez.io-standalone-linux-x64 tobspr/shapezio:linux --userversion-file version",
"publishOnItch": "yarn publishOnItchWindows && yarn publishOnItchLinux",

// Publishing to Steam
"publishOnSteam": "cd gulp/steampipe && ./upload.bat",
"publishStandalone": "yarn publishOnItch && yarn publishOnSteam",
```

For Steam publishing, the system generates VDF files for Steam's pipeline:

```javascript
gulp.task("standalone.prepareVDF", cb => {
    const hash = buildutils.getRevision();
    const version = buildutils.getVersion();
    
    const templatesSource = path.join(__dirname, "steampipe", "templates");
    const templatesDest = path.join(__dirname, "steampipe", "built_vdfs");
    
    // ... VDF file generation code
});
```

Sources: [package.json:15-21](), [gulp/standalone.js:298-336]()

## Dependencies and Requirements

The standalone build system requires several dependencies:

| Dependency | Purpose |
|------------|---------|
| `electron-packager` | Packages the app for different platforms |
| `electron-notarize` | Notarizes macOS builds |
| `tobspr-osx-sign` | Signs macOS builds |
| `gulp` | Task runner for the build process |

For macOS builds, the following environment variables are required:
- `SHAPEZ_CLI_APPLE_CERT_NAME`: Apple Developer certificate name
- `SHAPEZ_CLI_APPLE_ID`: Apple ID for notarization
- `SHAPEZ_CLI_APPLE_APP_PW`: App-specific password for Apple ID
- `SHAPEZ_CLI_APPLE_TEAM_ID`: Apple Developer Team ID

Sources: [gulp/package.json:71-122](), [gulp/standalone.js:140-153]()

## Version Management

The build system uses Git commit hashes and version numbers for identifying builds:

```javascript
getRevision: function (useLast = false) {
    const commitHash = execSync("git rev-parse --short " + (useLast ? "HEAD^1" : "HEAD")).toString(
        "ascii"
    );
    return commitHash.replace(/^\s+|\s+$/g, "");
},

getVersion() {
    return trim(fs.readFileSync(path.join(__dirname, "..", "version")).toString());
}
```

Sources: [gulp/buildutils.js:8-38]()

## Troubleshooting

- **Build fails with code signing errors**: Ensure Apple Developer certificates are correctly installed and environment variables are set
- **Steam integration issues**: Verify the Steam App ID is correctly set
- **Packaging fails**: Check for errors in the preparation phase logs

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/css/ingame_hud/standalone_advantages.scss
- src/css/main.scss
- src/css/states/main_menu.scss
- src/js/core/config.js
- src/js/game/hud/parts/standalone_advantages.js
- src/js/game/hud/parts/watermark.js
- src/js/game/modes/levels.js
- src/js/game/modes/regular.js
- src/js/platform/browser/game_analytics.js
- src/js/states/main_menu.js
- translations/base-cz.yaml
- translations/base-de.yaml
- translations/base-en.yaml
- translations/base-es.yaml
- translations/base-fr.yaml
- translations/base-it.yaml
- translations/base-kor.yaml
- translations/base-nl.yaml
- translations/base-no.yaml
- translations/base-pl.yaml
- translations/base-pt-BR.yaml
- translations/base-pt-PT.yaml
- translations/base-ru.yaml
- translations/base-tr.yaml
- translations/base-zh-CN.yaml
- translations/base-zh-TW.yaml

</details>



This document provides an overview of the internationalization (i18n) system in shapez.io, which enables the game to support multiple languages. It covers the translation file structure, how translations are loaded and accessed by the code, and how to add new languages to the game.

## Overview

The internationalization system in shapez.io allows the game to be playable in multiple languages. The system uses YAML files to store translations, a central translation accessor to retrieve text in the current language, and a language selection UI that allows players to change their preferred language.

Currently, the game supports numerous languages including:
- English (en)
- German (de)
- French (fr)
- Dutch (nl)
- Russian (ru)
- Chinese (zh-CN and zh-TW)
- Spanish (es)
- Portuguese (pt-BR and pt-PT)
- Polish (pl)
- Korean (kor)
- Turkish (tr)
- Czech (cz)
- Norwegian (no)
- Italian (it)

Sources:
- [translations/base-en.yaml:1-1033]()
- [translations/base-de.yaml:1-100]()
- [translations/base-fr.yaml:1-100]()
- [translations/base-nl.yaml:1-100]()
- [translations/base-ru.yaml:1-100]()
- [translations/base-pt-BR.yaml:1-100]()
- [translations/base-es.yaml:1-100]()

## Translation Architecture

Translation Architecture in shapez.io:

```mermaid
graph TD
    subgraph "Translation Files"
        YAML["YAML Translation Files<br>(base-*.yaml)"] --> JSON["JSON Translations<br>(Compiled at build time)"]
    end

    subgraph "Game Code"
        JSON --> LANGUAGES["LANGUAGES Object"]
        LANGUAGES --> T["T Translation Accessor"]
        CODE["Game Code"] --> T
    end

    subgraph "User Interface"
        SETTINGS["App Settings"] --> LANG_SETTING["Language Setting"]
        LANG_SETTING --> LANG_SELECTOR["Language Selector UI"]
        LANG_SELECTOR --> SETTINGS
    end

    LANG_SETTING --> LANGUAGES
```

Sources:
- [translations/base-en.yaml:1-20]()
- [src/js/states/main_menu.js:630-664]()

## Translation File Structure

The translation files are stored in YAML format in the `translations` directory. Each supported language has its own file, named according to the pattern `base-{language-code}.yaml`. The English translation file (`base-en.yaml`) serves as the reference for all other translations.

### YAML Structure and Organization

The translation files are organized in a hierarchical structure, with sections for different parts of the game:

```mermaid
graph TD
    ROOT["Translation File<br>Root"] --> STEAMPAGE["steamPage<br>(Steam store text)"]
    ROOT --> GLOBAL["global<br>(Common UI elements)"]
    ROOT --> MAINMENU["mainMenu<br>(Main menu UI)"]
    ROOT --> DIALOGS["dialogs<br>(Dialog windows)"]
    ROOT --> INGAME["ingame<br>(In-game UI)"]
    ROOT --> SHOP["shopUpgrades<br>(Upgrade shop)"]
    ROOT --> BUILDINGS["buildings<br>(Building names/descriptions)"]
    ROOT --> STORY["storyRewards<br>(Level completion text)"]

    GLOBAL --> LOADING["loading: 'Loading'"]
    GLOBAL --> ERROR["error: 'Error'"]
    GLOBAL --> SUFFIX["suffix (k, M, B, T)"]
    GLOBAL --> TIME["time formats"]

    MAINMENU --> PLAY["play: 'Play'"]
    MAINMENU --> CONTINUE["continue: 'Continue'"]
    MAINMENU --> NEWGAME["newGame: 'New Game'"]
```

Sources:
- [translations/base-en.yaml:23-1033]()

### Translation Keys and Placeholders

The translation system supports several special syntaxes for dynamic content:

1. **Placeholders**: Text surrounded by angle brackets (e.g., `<x>`, `<key>`, `<percentage>`) will be replaced at runtime with dynamic values.

Example:
```yaml
playerCount: <playerCount> players like you are playing shapez on Steam right now
```

2. **HTML Content**: Some translation strings contain HTML markup for formatting or links.

Example:
```yaml
intro: >-
    Get the full game <strong>now</strong> to unlock:<ul>
        <li>All 26 levels + infinite Freeplay</li>
        <li>22 new buildings</li>
        <li>...</li>
    </ul>
```

3. **YAML Anchors and References**: The YAML files use anchors (`&name`) and references (`*name`) to avoid duplication of common strings.

Sources:
- [translations/base-en.yaml:9-19]()
- [translations/base-en.yaml:122-143]()

## Language Selection and Switching

The game allows players to change the language through the main menu. The language selection process works as follows:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Language Selection UI"
    participant Settings as "App Settings"
    participant Translator as "Translation System"
    participant Storage as "Storage"

    User->>UI: Click language button
    UI->>Settings: Get current language
    Settings->>Storage: Read language setting
    Storage-->>Settings: Return current language
    Settings-->>UI: Return current language
    UI->>UI: Show language options dialog
    User->>UI: Select new language
    UI->>Settings: updateLanguage(value)
    Settings->>Storage: Save new language
    Settings->>Translator: Load new language translations
    Translator-->>Settings: Language loaded
    
    alt Restart Required
        Settings->>UI: Show restart required dialog
        User->>UI: Confirm restart
        UI->>UI: Restart application
    end
    
    UI->>UI: Update language icon
```

The language selector is accessible from the top-right corner of the main menu. When a new language is selected:

1. The app's language setting is updated using `app.settings.updateLanguage(value)`
2. If a restart is required to apply the change, the user is prompted
3. The language icon in the UI is updated

Sources:
- [src/js/states/main_menu.js:630-664]()
- [src/js/states/main_menu.js:119-121]()

## Using Translations in Code

Translations are accessed in the code using the `T` object, which follows the hierarchical structure of the YAML files. The `T` object is imported from the translations module:

```javascript
import { T } from "../translations";
```

Then, translations are accessed using dot notation:

```javascript
// Access a simple translation
const playButtonText = T.mainMenu.play; // "Play"

// Access a nested translation
const dialogTitle = T.dialogs.confirmSavegameDelete.title; // "Confirm deletion"
```

Example with placeholders:
```javascript
// Translation key: savegameLevel: Level <x>
const levelText = T.mainMenu.savegameLevel.replace("<x>", levelNumber);
```

Sources:
- [src/js/states/main_menu.js:106-111]()
- [src/js/states/main_menu.js:384-438]()
- [src/js/game/hud/parts/standalone_advantages.js:1-9]()
- [src/js/game/hud/parts/watermark.js:1-5]()

## Adding New Languages

According to the comments in the translation files, adding a new language to the game requires assistance from the game developer:

```yaml
#  Adding a new language:
#
#    If you want to add a new language, ask me in the Discord and I will setup
#    the basic structure so the game also detects it.
```

This suggests that adding a new language involves more than just creating a new translation file – it also requires changes to the game code to detect and load the new language.

### Translation Guidelines

When translating the game to a new language, there are several important guidelines to follow:

1. **Do not replace placeholders**: Keep placeholders like `<key>` intact, as they will be replaced at runtime with dynamic values.
2. **Maintain YAML structure**: The hierarchical structure of the YAML file must be preserved.
3. **Test thoroughly**: After translation, test the game in the new language to ensure all text displays correctly.
4. **Preserve HTML markup**: Some translations contain HTML markup for formatting, which should be preserved.

Sources:
- [translations/base-en.yaml:9-19]()

## Internationalization in Analytics

The game's analytics system also takes language into account. When tracking events, the current language is included in the data sent to the analytics server. This helps the developers understand which languages are most used and where to focus translation efforts.

Sources:
- [src/js/platform/browser/game_analytics.js:26-65]()

## Language Formatting Considerations

Different languages have different formatting conventions for numbers, dates, and times. The translation system supports these differences through specific formatting keys:

```yaml
# How big numbers are rendered, e.g. "10,000"
thousandsDivider: ","

# What symbol to use to separate the integer part from the fractional part of a number, e.g. "0.4"
decimalSeparator: "."

# The suffix for large numbers, e.g. 1.3k, 400.2M, etc.
suffix:
    thousands: k
    millions: M
    billions: B
    trillions: T
```

These formatting options are used throughout the game to ensure numbers and other formatted values are displayed according to the conventions of the current language.

Sources:
- [translations/base-en.yaml:55-69]()
- [translations/base-de.yaml:25-35]()
- [translations/base-fr.yaml:25-35]()

## Technical Implementation Details

When the game starts, it loads the translations for the current language. The language selection is stored in the app settings and persists between game sessions. 

The main menu includes a language selection button (`languageChoose`) that displays an icon based on the current language:

```javascript
// Update language icon
this.htmlElement.querySelector("button.languageChoose").setAttribute("data-languageIcon", value);
```

The language selector button is styled with CSS to display an icon representing the current language:

```css
.languageChoose {
    background-color: #222428 !important;
    background-size: contain !important;
    background-position: center center !important;
}
```

Sources:
- [src/js/states/main_menu.js:651-664]()
- [src/css/states/main_menu.scss:44-52]()

## Conclusion

The internationalization system in shapez.io is robust and flexible, allowing the game to be played in numerous languages. The system uses YAML files for translations, a central translation accessor for code usage, and a user-friendly language selection UI.

Adding new languages requires coordination with the game developer, but the process is well-documented and supported by the community.

---

# Page: Translation System

# Translation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/js/languages.js
- translations/README.md
- translations/base-cz.yaml
- translations/base-de.yaml
- translations/base-es.yaml
- translations/base-fr.yaml
- translations/base-it.yaml
- translations/base-kor.yaml
- translations/base-nl.yaml
- translations/base-no.yaml
- translations/base-pl.yaml
- translations/base-pt-BR.yaml
- translations/base-pt-PT.yaml
- translations/base-ru.yaml
- translations/base-tr.yaml
- translations/base-zh-CN.yaml
- translations/base-zh-TW.yaml

</details>



This document details the translation system in shapez.io, explaining how the game supports multiple languages through a structured approach to storing, loading, and displaying localized content. For information about adding new languages to the game, see [Adding New Languages](#7.2).

## Overview

The shapez.io translation system allows the game to display text in multiple languages. It uses a YAML-based file structure for storing translations, which are then processed into JSON format during the build process. At runtime, the game loads these translations and displays text according to the player's selected language.

The translation system supports over 30 languages, including English (the base language), German, French, Chinese, Russian, and many others.

Sources: [translations/README.md:1-37](), [src/js/languages.js:1-44]()

## Architecture

```mermaid
graph TD
    YAML["Translation YAML Files"] -->|"Build Process"| JSON["JSON Translations"]
    JSON -->|"Loaded at Runtime"| LANGUAGES["LANGUAGES Object"]
    LANGUAGES -->|"Accessed by"| TFunctions["Translation Functions"]
    TFunctions -->|"Used by"| UI["UI Components"]
    
    subgraph "Supported Languages"
        EN["English (base)"]
        DE["German"]
        FR["French"]
        NL["Dutch"]
        RU["Russian"]
        ZH_CN["Chinese (Simplified)"] 
        ZH_TW["Chinese (Traditional)"]
        ES["Spanish"]
        PT["Portuguese"]
        Others["Other Languages..."]
    end
    
    LanguageSettings["User Language Settings"] -->|"Determines"| SelectedLanguage["Selected Language"]
    SelectedLanguage -->|"Selects"| LANGUAGES
    
    LANGUAGES --- EN
    LANGUAGES --- DE
    LANGUAGES --- FR
    LANGUAGES --- NL
    LANGUAGES --- RU
    LANGUAGES --- ZH_CN
    LANGUAGES --- ZH_TW
    LANGUAGES --- ES
    LANGUAGES --- PT
    LANGUAGES --- Others
```

The translation system follows a straightforward flow:

1. **Translation YAML Files**: Each language has its own YAML file (e.g., `base-en.yaml`, `base-de.yaml`) containing all translations.
2. **Build Process**: These YAML files are converted to JSON during the build process.
3. **Runtime Loading**: The game loads the appropriate translations based on the language setting.
4. **Display**: UI components display text using translation functions that retrieve the correct strings.

Sources: [src/js/languages.js:1-96](), [translations/README.md:1-37]()

## LANGUAGES Object

The central component of the translation system is the `LANGUAGES` object defined in the languages.js file. This object maps language codes to their metadata and translation data.

```mermaid
classDiagram
    class LANGUAGES {
        en: LanguageData
        de: LanguageData
        fr: LanguageData
        zh-CN: LanguageData
        zh-TW: LanguageData
        ...
    }
    
    class LanguageData {
        name: string
        data: object
        code: string
        region: string
    }
    
    LANGUAGES --> LanguageData
```

Each language entry contains:
- `name`: The display name of the language (in that language)
- `data`: The actual translation data loaded from JSON
- `code`: The language code (ISO 639-1)
- `region`: The region code if applicable (ISO 3166-1)

Sources: [src/js/languages.js:1-96]()

## Translation Structure

Translation files are structured hierarchically, organizing related strings under common categories. This makes the files more manageable and provides context for translators.

Here's an example of the structure from the German translation file:

```
mainMenu:
    play: Spielen
    continue: Fortsetzen
    newGame: Neues Spiel
    
dialogs:
    buttons:
        ok: OK
        delete: Löschen
        cancel: Abbrechen
```

This hierarchical structure allows for clear organization of translations by functional area or UI section.

Sources: [translations/base-de.yaml:76-109](), [translations/base-fr.yaml:76-107]()

## Placeholder System

The translation system supports dynamic content through a placeholder system. Translators can include placeholders in their translations, which are replaced with actual values when the text is displayed.

Common placeholders include:
- `<x>` for numbers or variables
- `<key>` for keyboard keys
- `<savegameName>` for save game names
- `<level>` for level numbers

For example, from the German translation:
```
time:
    oneSecondAgo: vor einer Sekunde
    xSecondsAgo: vor <x> Sekunden
    oneMinuteAgo: vor einer Minute
    xMinutesAgo: vor <x> Minuten
```

This allows the same translation key to be used with different values, making the system more flexible and reducing the number of required translations.

Sources: [translations/base-de.yaml:37-48](), [translations/base-fr.yaml:34-45]()

## Special Formatting

Some translations contain HTML-like formatting tags for emphasis or links:

```
upgradesIntroduction:
    desc: All shapes you produce can be used to unlock upgrades - <strong>Don't destroy your old factories!</strong>
```

These formatting tags are preserved and rendered appropriately in the game's UI.

Sources: [translations/base-de.yaml:167-171](), [translations/base-fr.yaml:167-171]()

## Technical Implementation

The implementation of the translation system can be summarized as follows:

1. **Storage**: Translations are stored in YAML files in the `translations/` directory.
2. **Processing**: During build, these YAML files are converted to JSON.
3. **Loading**: At runtime, the appropriate JSON file is loaded based on the selected language.
4. **Usage**: UI components use translation functions to retrieve and display the correct strings.

The `LANGUAGES` object in `languages.js` is the central registry that maps language codes to their data and metadata.

```mermaid
sequenceDiagram
    participant BuildSystem as "Build System"
    participant Game as "Game"
    participant UI as "UI Components"
    participant User as "User"
    
    BuildSystem->>BuildSystem: Convert YAML to JSON
    Game->>Game: Initialize LANGUAGES object
    User->>Game: Select language
    Game->>Game: Load language JSON
    UI->>Game: Request translation (key)
    Game->>UI: Return translated text
    UI->>User: Display translated text
```

Sources: [src/js/languages.js:1-96]()

## Adding or Editing Translations

Contributors can add new translations or edit existing ones:

1. For existing translations:
   - Edit the appropriate YAML file (e.g., `base-de.yaml` for German)
   - Be careful not to modify placeholders like `<x>` or HTML tags

2. For new languages:
   - Create a new YAML file named `base-XX.yaml` (where XX is the language code)
   - Start by copying the English file (`base-en.yaml`) and translating each string
   - Register the new language in `src/js/languages.js`

Sources: [translations/README.md:38-55]()

## Handling Special Cases

The translation system has some special handling for certain scenarios:

- Platform-specific translations (e.g., for WeGame version of the game)
- Region-specific language variants (e.g., Chinese Simplified vs. Traditional)
- Languages with different text direction (like Arabic)

These special cases are handled through conditionals in the code and metadata in the `LANGUAGES` object.

Sources: [src/js/languages.js:11-28]()

## Conclusion

The shapez.io translation system provides a flexible and maintainable way to support multiple languages. Its hierarchical structure, placeholder system, and clean separation of concerns make it both powerful for developers and accessible for translators who want to contribute new languages or improve existing translations.

---

# Page: Adding New Languages

# Adding New Languages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/js/languages.js
- translations/README.md
- translations/base-ar.yaml
- translations/base-el.yaml
- translations/base-hu.yaml
- translations/base-lt.yaml
- translations/base-ro.yaml
- translations/base-sv.yaml

</details>



This document explains the process of adding new language translations to shapez.io. It covers the translation system architecture, file structure, and the step-by-step procedure for creating and integrating a new language into the game.

## Translation System Overview

The translation system in shapez.io is based on YAML files that are compiled into JSON during the build process. These translations are then loaded into the game and accessed through the `LANGUAGES` object, which provides localized text throughout the user interface.

```mermaid
graph TD
    subgraph "Translation Files"
        A["YAML Translation Files"]
    end
    
    subgraph "Build Process"
        B["JSON Translations"]
    end
    
    subgraph "Game Code"
        C["LANGUAGES Object"]
        D["Translation Functions"]
    end
    
    subgraph "User Interface"
        E["UI Components"]
    end
    
    A -->|"built into"| B
    B -->|"loaded by"| C
    C -->|"accessed by"| D
    D -->|"used by"| E
```

Sources: [translations/README.md:1-84](), [src/js/languages.js:1-197]()

## Language File Structure

Each language has its own YAML file in the `translations` directory using the naming convention `base-{language_code}.yaml`. The base language is English (`base-en.yaml`), which serves as the template for all other translations.

Translation files contain sections for different parts of the game interface:

| Section | Description |
|---------|-------------|
| `steamPage` | Content for the Steam store page |
| `global` | Common strings used throughout the application |
| `mainMenu` | Main menu interface text |
| `dialogs` | Dialog box text |
| `ingame` | In-game UI elements |
| `buildings` | Building names and descriptions |
| `shopUpgrades` | Shop upgrade items |
| `storyRewards` | Story mode rewards text |

Sources: [translations/base-sv.yaml:1-100](), [translations/base-ro.yaml:1-100](), [translations/base-hu.yaml:1-100]()

## Translation System Architecture

The following diagram illustrates how the language system is organized in the codebase and how it interacts with the user interface:

```mermaid
graph TD
    subgraph "Translation Source Files"
        YAMLFiles["YAML Files 
        (base-en.yaml, base-de.yaml, etc.)"]
    end
    
    subgraph "Build Pipeline"
        BuildProcess["syncTranslations Script"]
        JSONFiles["JSON Translation Files 
        (built-temp directory)"]
    end
    
    subgraph "Runtime Language System"
        LANGUAGES["LANGUAGES Object
        (languages.js)"]
        TranslationAccess["Translation Access
        Functions"]
    end
    
    subgraph "Game Interface"
        UIComponents["UI Components"]
        UserSettings["Language Selection"]
    end
    
    YAMLFiles -->|"processed by"| BuildProcess
    BuildProcess -->|"generates"| JSONFiles
    JSONFiles -->|"imported by"| LANGUAGES
    LANGUAGES -->|"provides data to"| TranslationAccess
    TranslationAccess -->|"localizes"| UIComponents
    UserSettings -->|"selects"| LANGUAGES
```

Sources: [src/js/languages.js:1-197](), [translations/README.md:1-84]()

## How to Add a New Language

Adding a new language involves several steps:

### 1. Request a Language Template

As specified in the README, you need to contact the developer on Discord to request a new language template:

```
Hey, could you add a new translation?

Language: <Language name, e.g. 'German'>
Short code: <ISO language code, e.g. 'de'>
Local Name: <Native name, e.g. 'Deutsch'>
```

**Note**: The developer may temporarily suspend accepting new languages during major updates.

Sources: [translations/README.md:61-79]()

### 2. Create the Translation File

Once you receive the template, you'll need to translate all the text from English to your target language. Create a new YAML file named `base-{language_code}.yaml` in the `translations` directory.

Key guidelines for translation:
- Preserve all placeholders (e.g., `<x>`, `<amount>`) exactly as they appear
- Maintain the YAML structure and indentation
- Translate all values but keep the keys unchanged
- Preserve HTML tags where they appear

Sources: [translations/README.md:40-60](), [translations/base-sv.yaml:1-553]()

### 3. Code Integration

After your translation is complete, the developer will integrate it into the codebase by adding an entry to the `LANGUAGES` object in `src/js/languages.js`:

```javascript
"{language_code}": {
    name: "Native Language Name",
    data: require("./built-temp/base-{language_code}.json"),
    code: "{language_code}",
    region: "", // Optional, used for regional variants like pt-BR, pt-PT
},
```

For regional variants of the same language, the `code` represents the base language code, while the `region` specifies the variant.

Sources: [src/js/languages.js:12-42]()

### 4. Updating Translations

When the game is updated with new content, translations need to be synchronized to include new text keys. The project includes a script for this purpose:

```
yarn syncTranslations
```

This script synchronizes all translations with the base English file, adding missing keys and removing obsolete ones.

Sources: [translations/README.md:81-84]()

## Language Codes and Regional Variants

When specifying a language code, use the ISO 639-1 two-letter code (e.g., `de` for German, `fr` for French).

For languages with regional variants, the format is `{language_code}-{REGION}`, where:
- `{language_code}` is the two-letter language code (lowercase)
- `{REGION}` is the two-letter region code (uppercase)

Examples:
- `pt-BR` for Brazilian Portuguese
- `pt-PT` for European Portuguese
- `zh-CN` for Simplified Chinese
- `zh-TW` for Traditional Chinese

In the codebase, regional variants are handled by setting both the `code` and `region` properties in the `LANGUAGES` object.

```mermaid
graph TD
    subgraph "Language Identification"
        ISO["ISO 639-1 Language Code
        (e.g., 'pt')"]
        Region["ISO Region Code
        (e.g., 'BR', 'PT')"]
        FullCode["Full Language Code
        (e.g., 'pt-BR')"]
    end
    
    subgraph "LANGUAGES Object Structure"
        LangEntry["Language Entry"]
        NameField["name: 'Native Name'"]
        CodeField["code: 'language code'"]
        RegionField["region: 'region code'"]
        DataField["data: JSON translation data"]
    end
    
    ISO --> FullCode
    Region --> FullCode
    FullCode --> LangEntry
    
    LangEntry --> NameField
    LangEntry --> CodeField
    LangEntry --> RegionField
    LangEntry --> DataField
```

Sources: [src/js/languages.js:12-42](), [translations/README.md:76-77]()

## Testing Your Translation

After your translation is integrated:

1. Run the game and select your language from the settings menu
2. Navigate through all parts of the interface to verify translations
3. Check for text overflow or formatting issues, especially with longer text
4. Verify that placeholders like `<x>` are correctly preserved and not translated

## Common Translation Challenges

1. **Placeholders**: The game uses placeholders like `<amount>`, `<x>`, or `<shape>` that get replaced with values at runtime. These must not be translated.

2. **HTML Tags**: Some text contains HTML tags like `<strong>`. These must be preserved exactly.

3. **Text Length**: Some languages have longer words or phrases than English. Pay attention to UI elements where space might be limited.

4. **Special Characters**: Ensure your text encoding properly supports any special characters in your language.

## Example Translation Entry

Here's an example of a translation entry from the Swedish translation:

```yaml
notifications:
    newUpgrade: En ny uppgradering är tillgänglig!
    gameSaved: Ditt spel har sparats.
    freeplayLevelComplete: Nivå <level> har blivit avklarad!
```

The key `notifications` is a section, with sub-keys `newUpgrade`, `gameSaved`, and `freeplayLevelComplete`. Notice how the placeholder `<level>` remains untranslated.

Sources: [translations/base-sv.yaml:359-363]()

## Conclusion

Adding a new language to shapez.io requires coordination with the developer but follows a straightforward process of creating and filling a translation YAML file. By following the guidelines in this document, you can help make the game accessible to more players around the world.

If you encounter any issues or have questions about the translation process, the official Discord server is the best place to seek assistance.