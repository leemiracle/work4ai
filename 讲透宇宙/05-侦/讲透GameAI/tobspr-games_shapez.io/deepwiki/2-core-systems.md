<!-- source: DeepWiki mcp.deepwiki.com · repo tobspr-games/shapez.io · page 2 Core Systems · fetched 2026-11-12 -->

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

