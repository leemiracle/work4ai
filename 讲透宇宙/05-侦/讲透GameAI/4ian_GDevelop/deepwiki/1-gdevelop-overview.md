<!-- source: DeepWiki mcp.deepwiki.com · repo 4ian/GDevelop · page 1 GDevelop Overview · fetched 2026-11-12 -->

# GDevelop Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/GDCore/Extensions/Builtin/WindowExtension.cpp
- Core/GDCore/IDE/Events/EventsPositionFinder.cpp
- Core/GDCore/IDE/Events/EventsPositionFinder.h
- Core/GDCore/IDE/Events/EventsRemover.cpp
- Core/GDCore/IDE/Events/EventsRemover.h
- Core/GDCore/IDE/WholeProjectRefactorer.cpp
- Core/GDCore/IDE/WholeProjectRefactorer.h
- Core/GDCore/Project/Project.cpp
- Core/GDCore/Project/Project.h
- Core/tests/WholeProjectRefactorer.cpp
- GDJS/GDJS/Extensions/Builtin/ExternalLayoutsExtension.cpp
- GDJS/GDJS/Extensions/Builtin/WindowExtension.cpp
- GDJS/Runtime/index.html
- GDJS/tests/tests-utils/assets/64x64.jpg
- GDJS/tests/tests/scenestack.js
- GDevelop.js/Bindings/Bindings.idl
- GDevelop.js/Bindings/Wrapper.cpp
- GDevelop.js/Bindings/postjs.js
- GDevelop.js/__tests__/Core.js
- GDevelop.js/scripts/generate-types.js
- GDevelop.js/types.d.ts
- GDevelop.js/types/gdeventspositionfinder.js
- GDevelop.js/types/gdproject.js
- GDevelop.js/types/gdvectorint.js
- GDevelop.js/types/gdwholeprojectrefactorer.js
- GDevelop.js/types/libgdevelop.js
- newIDE/app/src/Debugger/Profiler/MeasuresTable.js
- newIDE/app/src/EventsFunctionsExtensionEditor/index.js
- newIDE/app/src/EventsFunctionsList/index.js
- newIDE/app/src/EventsSheet/ClipboardKind.js
- newIDE/app/src/EventsSheet/EventsTree/index.js
- newIDE/app/src/EventsSheet/SelectionHandler.js
- newIDE/app/src/EventsSheet/SelectionHandler.spec.js
- newIDE/app/src/EventsSheet/Toolbar.js
- newIDE/app/src/EventsSheet/index.js
- newIDE/app/src/MainFrame/EditorContainers/HomePage/LearnSection/CoursePage.js
- newIDE/app/src/MainFrame/Preferences/PreferencesContext.js
- newIDE/app/src/MainFrame/Preferences/PreferencesDialog.js
- newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js
- newIDE/app/src/MainFrame/index.js
- newIDE/app/src/ObjectGroupsList/index.js
- newIDE/app/src/ObjectsList/EnumerateObjects.spec.js
- newIDE/app/src/ObjectsList/index.js
- newIDE/app/src/ProjectManager/ProjectPropertiesDialog.js
- newIDE/app/src/ProjectManager/index.js
- newIDE/app/src/ResourcesList/index.js
- newIDE/app/src/SceneEditor/index.js
- newIDE/app/src/UI/ListIcon.js
- newIDE/app/src/UI/SortableVirtualizedItemList/ItemRow.js
- newIDE/app/src/UI/SortableVirtualizedItemList/index.js
- newIDE/app/src/Utils/Clipboard.js
- newIDE/app/src/Utils/Serializer.js
- newIDE/app/src/fixtures/TestProject.js

</details>



This document provides a technical overview of the GDevelop game development platform architecture, explaining its core components and how they interact to create a cross-platform game engine. GDevelop enables users to create games without traditional programming through its visual event-based system.

For information about setting up a development environment for GDevelop, see [Development Setup](#1.1).

## Three-Tier Architecture

GDevelop follows a three-tier architecture that separates concerns and enables cross-platform development:

### Three-Tier Architecture Overview

```mermaid
graph TB
    subgraph "Tier 1: IDE Layer (newIDE/app/)"
        MainFrame["MainFrame Component<br/>(index.js)"]
        MainFrame --> EditorTabsHandler["EditorTabsHandler<br/>(multi-pane tabs)"]
        MainFrame --> SceneEditor["SceneEditor"]
        MainFrame --> EventsSheet["EventsSheet"]
        MainFrame --> ProjectManager["ProjectManager"]
        
        SceneEditor --> InstancesEditor["InstancesEditor<br/>(PIXI.js/Three.js)"]
        
        MainFrame --> Electron["Electron Desktop App<br/>(electron-app/)"]
        MainFrame --> WebBrowser["Web Browser App<br/>(app.gdevelop.io)"]
    end
    
    subgraph "Tier 2: Core Engine (Core/GDCore/)"
        GDCore["GDCore C++ Library"]
        GDCore --> ProjectModel["gd::Project<br/>gd::Layout<br/>gd::Object"]
        GDCore --> EventsModel["gd::BaseEvent<br/>gd::Instruction"]
        GDCore --> Platform["gd::Platform<br/>gd::PlatformExtension"]
        
        Bindings["Emscripten Bindings<br/>(GDevelop.js/)"]
        ProjectModel --> Bindings
        EventsModel --> Bindings
        Platform --> Bindings
        
        Bindings --> libGDjs["libGD.js + WASM<br/>(Compiled Output)"]
    end
    
    subgraph "Tier 3: Runtime System (GDJS/)"
        RuntimeGame["gdjs.RuntimeGame"]
        RuntimeGame --> SceneStack["gdjs.SceneStack"]
        RuntimeGame --> ResourceLoader["gdjs.ResourceLoader"]
        
        SceneStack --> RuntimeScene["gdjs.RuntimeScene"]
        RuntimeScene --> RuntimeObject["gdjs.RuntimeObject<br/>(Sprite, Text, etc.)"]
        RuntimeObject --> Behaviors["gdjs.RuntimeBehavior"]
        
        RuntimeScene --> PixiJS["PIXI.js / Three.js<br/>(Rendering)"]
    end
    
    MainFrame --> libGDjs
    EventsSheet --> libGDjs
    
    libGDjs -.exports to.-> RuntimeGame
```

### Key Components by Tier

**Tier 1 - IDE Layer** (React + Electron, located in `newIDE/app/`):
- **MainFrame**: Central orchestrator managing editor tabs and application state [newIDE/app/src/MainFrame/index.js:374]()
- **EditorTabsHandler**: Multi-pane tab management system supporting up to 3 panes [newIDE/app/src/MainFrame/EditorTabs/EditorTabsHandler.js]()
- **SceneEditor**: Visual scene layout editor with `InstancesEditor` for rendering [newIDE/app/src/SceneEditor/index.js:297]()
- **EventsSheet**: Visual event-based programming editor [newIDE/app/src/EventsSheet/index.js:238]()
- **ProjectManager**: Hierarchical project structure management [newIDE/app/src/ProjectManager/index.js:444]()

**Tier 2 - Core Engine** (C++ compiled to WebAssembly, located in `Core/GDCore/`):
- **gd::Project**: Root project data container [Core/GDCore/Project/Project.h:50]()
- **gd::Layout**: Scene/level definition [Core/GDCore/Project/Layout.h]()
- **gd::Object**: Game entity with behaviors and properties [Core/GDCore/Project/Object.h]()
- **gd::BaseEvent**: Abstract base for visual events [Core/GDCore/Events/Event.h]()
- **gd::Platform**: Platform abstraction and extension management [Core/GDCore/Extensions/Platform.h]()
- **Emscripten Bindings**: WebIDL-based bindings exposing C++ to JavaScript [GDevelop.js/Bindings/Bindings.idl:1-20]()

**Tier 3 - Runtime System** (TypeScript/JavaScript, located in `GDJS/`):
- **gdjs.RuntimeGame**: Main game loop and lifecycle manager [GDJS/Runtime/runtimegame.ts]()
- **gdjs.SceneStack**: Scene management and transitions [GDJS/Runtime/scenestack.ts]()
- **gdjs.RuntimeScene**: Active scene with objects and events execution [GDJS/Runtime/runtimescene.ts]()
- **gdjs.RuntimeObject**: Base class for all game objects [GDJS/Runtime/runtimeobject.ts]()
- **Renderers**: PIXI.js for 2D, Three.js for 3D rendering

This architecture enables GDevelop to combine C++ performance for data structures and logic with JavaScript/React for the UI and runtime flexibility.

Sources: [newIDE/app/src/MainFrame/index.js:374-391](), [GDevelop.js/Bindings/Bindings.idl:1-50](), [Core/GDCore/Project/Project.h:44-55](), [GDJS/Runtime/runtimegame.ts]()

## Project Data Model (gd::Project)

The `gd::Project` class is the root container for all game data. It is implemented in C++ and exposed to JavaScript via GDevelop.js bindings.

### Project Structure

```mermaid
graph TD
    gdProject["gd::Project<br/>(Root Container)"] --> ProjectMetadata["Project Metadata<br/>name, version, author<br/>packageName, orientation"]
    gdProject --> VariablesContainer["gd::VariablesContainer<br/>(Global Variables)"]
    gdProject --> ResourcesManager["gd::ResourcesManager<br/>(Images, Audio, Fonts)"]
    gdProject --> PlatformSpecificAssets["gd::PlatformSpecificAssets<br/>(Icons per platform)"]
    gdProject --> LoadingScreen["gd::LoadingScreen"]
    gdProject --> Watermark["gd::Watermark"]
    
    gdProject --> LayoutVector["std::vector<Layout><br/>(Scenes)"]
    gdProject --> ExternalEventsVector["std::vector<ExternalEvents>"]
    gdProject --> ExternalLayoutsVector["std::vector<ExternalLayout>"]
    gdProject --> EventsFunctionsExtensions["std::vector<EventsFunctionsExtension>"]
    
    gdProject --> ObjectsContainer["gd::ObjectsContainer<br/>(Global Objects)"]
    
    LayoutVector --> gdLayout["gd::Layout"]
    gdLayout --> LayoutVars["gd::VariablesContainer<br/>(Scene Variables)"]
    gdLayout --> LayersContainer["gd::LayersContainer"]
    gdLayout --> LayoutObjects["gd::ObjectsContainer<br/>(Scene Objects)"]
    gdLayout --> ObjectGroups["gd::ObjectGroupsContainer"]
    gdLayout --> InitialInstances["gd::InitialInstancesContainer"]
    gdLayout --> EventsList["gd::EventsList"]
    
    LayoutObjects --> gdObject["gd::Object"]
    gdObject --> ObjectConfig["gd::ObjectConfiguration<br/>(SpriteObject, TextObject, etc.)"]
    gdObject --> BehaviorsMap["std::map<Behavior>"]
    gdObject --> ObjectVars["gd::VariablesContainer<br/>(Object Variables)"]
    
    EventsList --> gdBaseEvent["gd::BaseEvent"]
    gdBaseEvent --> StandardEvent["gd::StandardEvent"]
    gdBaseEvent --> GroupEvent["gd::GroupEvent"]
    gdBaseEvent --> CommentEvent["gd::CommentEvent"]
    gdBaseEvent --> OtherEvents["ForEachEvent, WhileEvent, etc."]
    
    StandardEvent --> ConditionsList["gd::InstructionsList<br/>(Conditions)"]
    StandardEvent --> ActionsList["gd::InstructionsList<br/>(Actions)"]
    StandardEvent --> SubEventsList["gd::EventsList<br/>(SubEvents)"]
    
    ConditionsList --> gdInstruction["gd::Instruction"]
    gdInstruction --> Parameters["std::vector<Expression>"]
    
    EventsFunctionsExtensions --> EventsFunctionsExt["gd::EventsFunctionsExtension"]
    EventsFunctionsExt --> EventsFunctions["gd::EventsFunction"]
    EventsFunctionsExt --> EventsBasedBehaviors["gd::EventsBasedBehavior"]
    EventsFunctionsExt --> EventsBasedObjects["gd::EventsBasedObject"]
```

### Key Classes

**gd::Project** [Core/GDCore/Project/Project.h:50]():
- Container for all game data including layouts, objects, resources, and extensions
- Properties: name, version, author, packageName, orientation, window dimensions, FPS settings
- Methods: `InsertNewLayout()`, `GetLayout()`, `HasLayoutNamed()`, `InsertObject()`, etc.

**gd::Layout** (Scene) [Core/GDCore/Project/Layout.h]():
- Represents a game scene/level
- Contains: scene variables, layers, objects, object groups, initial instances, events
- Each layout has its own `gd::ObjectsContainer` for scene-specific objects

**gd::Object** [Core/GDCore/Project/Object.h]():
- Game entity with a type (defined by `gd::ObjectConfiguration`)
- Contains behaviors, variables, and properties
- Examples: SpriteObject, TextObject, TiledSpriteObject, ParticleEmitterObject

**gd::BaseEvent** [Core/GDCore/Events/Event.h]():
- Abstract base class for all event types
- Subclasses: StandardEvent, GroupEvent, CommentEvent, ForEachEvent, WhileEvent, RepeatEvent, LinkEvent
- StandardEvent contains conditions, actions, and sub-events

**gd::EventsFunctionsExtension** [Core/GDCore/Extensions/EventsFunctionsExtension.h]():
- User-created extensions with custom functions, behaviors, and objects
- Created in the IDE and stored in the project

**gd::VariablesContainer** [Core/GDCore/Project/VariablesContainer.h]():
- Container for variables at different scopes (global, scene, object, local)
- Supports primitive types (number, string, boolean) and structured types (structure, array)
- Each Variable can have children for nested data

The project data model is serialized to JSON for storage and loaded/manipulated through the GDevelop.js bindings in the IDE.

Sources: [Core/GDCore/Project/Project.h:44-160](), [Core/GDCore/Project/Project.cpp:48-84](), [GDevelop.js/Bindings/Bindings.idl:541-650](), [GDevelop.js/types/gdproject.js]()

## GDJS Runtime System

The GDJS runtime is a TypeScript/JavaScript engine that executes exported games in browsers and other JavaScript environments.

### Runtime Architecture

```mermaid
graph TB
    gdjs_RuntimeGame["gdjs.RuntimeGame<br/>(Game Instance)"] --> GameData["Project Data<br/>(data.js)"]
    gdjs_RuntimeGame --> ResourceLoader["gdjs.ResourceLoader<br/>(Asset Loading)"]
    gdjs_RuntimeGame --> InputManager["gdjs.InputManager<br/>(Keyboard, Mouse, Touch)"]
    gdjs_RuntimeGame --> SceneStack["gdjs.SceneStack<br/>(Scene Management)"]
    gdjs_RuntimeGame --> SoundManager["gdjs.SoundManager"]
    gdjs_RuntimeGame --> EffectsManager["gdjs.EffectsManager<br/>(PIXI Filters)"]
    
    SceneStack --> CurrentScene["Current Scene<br/>(Only one active)"]
    SceneStack --> PausedScenes["Paused Scenes<br/>(Stack)"]
    
    CurrentScene --> gdjs_RuntimeScene["gdjs.RuntimeScene"]
    
    gdjs_RuntimeScene --> Variables["Scene Variables<br/>(gdjs.VariablesContainer)"]
    gdjs_RuntimeScene --> Layers["Layers<br/>(gdjs.Layer[])"]
    gdjs_RuntimeScene --> Instances["Object Instances<br/>(gdjs.RuntimeObject[])"]
    gdjs_RuntimeScene --> TimeManager["Time Manager<br/>(Delta time, elapsed time)"]
    gdjs_RuntimeScene --> EventsFunction["Events Function<br/>(Generated JS code)"]
    
    Instances --> SpriteRuntimeObject["gdjs.SpriteRuntimeObject"]
    Instances --> TextRuntimeObject["gdjs.TextRuntimeObject"]
    Instances --> OtherObjects["Other RuntimeObjects"]
    
    SpriteRuntimeObject --> Behaviors["RuntimeBehaviors<br/>(Physics, Pathfinding, etc.)"]
    SpriteRuntimeObject --> Animations["Animations<br/>(Sprite frames)"]
    SpriteRuntimeObject --> Renderer["gdjs.SpriteRuntimeObjectRenderer<br/>(PIXI.Sprite)"]
    
    Layers --> LayerRenderer["Layer Renderer<br/>(PIXI.Container)"]
    LayerRenderer --> PixiRenderer["PIXI.Renderer"]
    LayerRenderer --> ThreeRenderer["THREE.WebGLRenderer<br/>(3D Layers)"]
    
    EventsFunction --> Conditions["Condition Functions"]
    EventsFunction --> Actions["Action Functions"]
    EventsFunction --> Subevents["Subevent Functions"]
```

### Key Runtime Classes

**gdjs.RuntimeGame** [GDJS/Runtime/runtimegame.ts]():
- Main game loop manager
- Initializes and coordinates all game systems
- Methods: `startGameLoop()`, `pause()`, `getSceneStack()`, `getVariables()`
- Loads project data from `data.js` and scene code from `codeX.js` files

**gdjs.SceneStack** [GDJS/Runtime/scenestack.ts]():
- Manages scene transitions and scene stack
- Only one scene is active at a time (rendered and updated)
- Other scenes can be paused on the stack
- Methods: `push()`, `pop()`, `replace()`, `step()`

**gdjs.RuntimeScene** [GDJS/Runtime/runtimescene.ts]():
- Represents an active game scene
- Manages objects, layers, variables, and time
- Executes event code generated by the exporter
- Methods: `renderAndStep()`, `createObject()`, `getObjects()`, `getVariables()`

**gdjs.RuntimeObject** [GDJS/Runtime/runtimeobject.ts]():
- Base class for all game objects (sprites, text, particles, etc.)
- Has position, angle, size, behaviors, variables, and forces
- Each object type (e.g., SpriteRuntimeObject) extends this base
- Methods: `setPosition()`, `getX()`, `getY()`, `addForce()`, `getBehavior()`

**gdjs.RuntimeBehavior** [GDJS/Runtime/runtimebehavior.ts]():
- Reusable components attached to objects
- Examples: Physics2Behavior, PathfindingBehavior, PlatformerObjectBehavior
- Methods: `doStepPreEvents()`, `doStepPostEvents()`, `onDeActivate()`

**gdjs.Layer** [GDJS/Runtime/layer.ts]():
- Rendering layer with camera position, zoom, rotation, effects
- Contains PIXI.Container or THREE.Scene for rendering
- Methods: `getCameraX()`, `setCameraX()`, `setZoom()`, `show()`, `hide()`

### Game Loop

The main game loop in `gdjs.RuntimeGame.startGameLoop()`:
1. Calculate delta time since last frame
2. Call `sceneStack.step()` to update the current scene
3. Current scene calls `renderAndStep()`:
   - Update objects and behaviors (pre-events)
   - Execute events code
   - Update objects and behaviors (post-events)
   - Render all layers using PIXI.js/Three.js
4. Process input events
5. Request next animation frame

Sources: [GDJS/Runtime/runtimegame.ts](), [GDJS/Runtime/scenestack.ts](), [GDJS/Runtime/runtimescene.ts](), [GDJS/Runtime/runtimeobject.ts](), [GDJS/Runtime/layer.ts]()

## Project Initialization Process

```mermaid
sequenceDiagram
    participant User
    participant index.js
    participant Bootstrapper
    participant GDevelopJS
    participant App

    User->>index.js: Open GDevelop
    index.js->>Bootstrapper: Initialize
    Bootstrapper->>GDevelopJS: Load libGD.js (WebAssembly)
    GDevelopJS-->>Bootstrapper: Initialize gd object
    
    alt Electron environment
        Bootstrapper->>App: Create LocalApp
    else Web environment
        Bootstrapper->>App: Create BrowserApp
    end
    
    App-->>User: Show interface
```

GDevelop's initialization process:

1. User opens GDevelop (web or desktop)
2. The entry point (`index.js`) creates the Bootstrapper component
3. Bootstrapper loads `libGD.js` (WebAssembly module) with cache busting
4. GDevelop.js initializes the `gd` object with C++ bindings
5. Based on the environment, either `LocalApp` (Electron) or `BrowserApp` (web) is created
6. The application interface is displayed to the user

This process allows GDevelop to run on both web and desktop with the same codebase.

Sources: [newIDE/app/src/index.js:70-133](), [newIDE/app/public/index.html]()

## Extensions System

```mermaid
graph TD
    Extension["PlatformExtension"] --> Objects["Object Types"]
    Extension --> Behaviors["Behavior Types"]
    Extension --> Actions["Actions"]
    Extension --> Conditions["Conditions"]
    Extension --> Expressions["Expressions"]
    
    Objects --> ObjectMetadata["ObjectMetadata"]
    Objects --> JSImplementation["JS Implementation"]
    
    Behaviors --> BehaviorMetadata["BehaviorMetadata"]
    Behaviors --> JSBehaviorImplementation["JS Implementation"]
    
    Actions --> ActionMetadata["InstructionMetadata"]
    Actions --> ActionCode["JS Action Code"]
    
    Conditions --> ConditionMetadata["InstructionMetadata"]
    Conditions --> ConditionCode["JS Condition Code"]
    
    Expressions --> ExpressionMetadata["ExpressionMetadata"]
    Expressions --> ExpressionCode["JS Expression Code"]
```

The extensions system provides the mechanism for extending GDevelop's functionality:

- **PlatformExtension**: Base class for all extensions
- **Object Types**: Custom game objects (sprites, text, particles, etc.)
- **Behavior Types**: Reusable components that can be attached to objects
- **Actions/Conditions/Expressions**: Building blocks for the events system

Extensions consist of two main parts:
1. **Declaration** (metadata for the IDE, typically in `JsExtension.js` files)
2. **Implementation** (runtime code for the game engine, typically in TypeScript)

This system allows both the GDevelop core team and the community to add new functionality to the platform.

Sources: [GDevelop.js/Wrapper.cpp](), [newIDE/README-extensions.md](), [Extensions/Spine/managers/pixi-spine-manager.ts]()

## Events System

```mermaid
graph TD
    BaseEvent["BaseEvent"] --> StandardEvent["StandardEvent"]
    BaseEvent --> GroupEvent["GroupEvent"]
    BaseEvent --> LinkEvent["LinkEvent"]
    BaseEvent --> RepeatEvent["RepeatEvent"]
    BaseEvent --> ForEachEvent["ForEachEvent"]
    BaseEvent --> CommentEvent["CommentEvent"]
    
    StandardEvent --> Conditions["Conditions List"]
    StandardEvent --> Actions["Actions List"]
    StandardEvent --> SubEvents["SubEvents List"]
    
    Conditions --> Instruction1["Instruction"]
    Actions --> Instruction2["Instruction"]
    
    Instruction1 --> Parameters1["Parameters"]
    Instruction2 --> Parameters2["Parameters"]
    
    Parameters1 --> Expression["Expression"]
    Parameters1 --> Object["Object"]
    Parameters1 --> Behavior["Behavior"]
    Parameters1 --> Variable["Variable"]
```

The events system is GDevelop's visual programming interface:

- **BaseEvent**: Abstract base class for all event types
- **StandardEvent**: Basic event containing conditions, actions, and sub-events
- **Specialized Events**: Various event types for different purposes (grouping, linking, looping)
- **Instructions**: Conditions and actions with typed parameters
- **Parameters**: Various types including expressions, objects, behaviors, and variables

This system allows developers to create complex game logic without traditional programming, making game development more accessible.

Sources: [Core/tests/WholeProjectRefactorer.cpp](), [Core/GDCore/IDE/WholeProjectRefactorer.h](), [Core/GDCore/IDE/WholeProjectRefactorer.cpp]()

## Project Properties and Configuration

The `Project` class contains numerous properties that define the game's configuration:

| Property | Description | Example Value |
|----------|-------------|--------------|
| Name | Game title | "My Game" |
| Author | Creator's name | "Developer Name" |
| Version | Game version | "1.0.0" |
| PackageName | Unique identifier | "com.example.mygame" |
| Orientation | Screen orientation | "landscape" or "portrait" |
| WindowWidth | Default window width | 800 |
| WindowHeight | Default window height | 600 |
| MaxFPS | Maximum frames per second | 60 |
| MinFPS | Minimum frames per second | 20 |
| AdaptGameResolutionAtRuntime | Adapt to screen size | true |
| ScaleMode | How game scales | "linear" |

These properties can be modified through the Project Properties dialog in the IDE, which is implemented in the `ProjectPropertiesDialog` React component.

Sources: [newIDE/app/src/ProjectManager/ProjectPropertiesDialog.js:85-121](), [Core/GDCore/Project/Project.h:50-100]()

## Build and Deployment

```mermaid
graph TB
    subgraph "Development"
        CoreCPP["Core C++ Code"]
        JSUI["JavaScript/React UI"]
        TSGDJS["TypeScript GDJS Runtime"]
    end
    
    subgraph "Build Process"
        CoreCPP --> Emscripten["Emscripten"]
        Emscripten --> GDevelopJS["GDevelop.js + WASM"]
        
        JSUI --> WebpackBuild["Webpack Build"]
        WebpackBuild --> ReactApp["React App"]
        
        TSGDJS --> TSCompiler["TypeScript Compiler"]
        TSCompiler --> GDJS["GDJS Runtime JS"]
    end
    
    subgraph "CI/CD"
        GDevelopJS --> TravisCI["Travis CI"]
        ReactApp --> CircleCI["CircleCI"]
        GDJS --> AppVeyor["AppVeyor"]
        
        TravisCI --> Testing["Testing"]
        CircleCI --> ElectronPackaging["Electron Packaging"]
        AppVeyor --> WindowsBuild["Windows Build"]
        
        ElectronPackaging --> Release["Release"]
        WindowsBuild --> Release
    end
    
    subgraph "Distribution"
        Release --> WebApp["Web App (gdevelop.io)"]
        Release --> DesktopApp["Desktop App"]
        Release --> S3Artifacts["S3 Artifacts"]
    end
```

GDevelop's build and deployment process:

1. The C++ core is compiled to WebAssembly using Emscripten
2. The React UI is built using Webpack
3. The TypeScript GDJS runtime is compiled to JavaScript
4. CI/CD pipelines test and package the application
5. Releases are distributed as web app, desktop app, and S3 artifacts

This process ensures that GDevelop can be developed and deployed across multiple platforms.

Sources: [newIDE/README.md:111-133](), [GDJS/package.json](), [GDJS/package-lock.json]()

## Repository Structure

The GDevelop repository is organized into distinct directories for each architectural layer:

```
GDevelop/
├── Core/                           # C++ Core Engine
│   └── GDCore/
│       ├── Project/                # Project data model (Project, Layout, Object, etc.)
│       ├── Events/                 # Event system (BaseEvent, Instruction, etc.)
│       ├── Extensions/             # Extension infrastructure (Platform, PlatformExtension)
│       ├── IDE/                    # IDE utilities (refactoring, analysis, validation)
│       └── Serialization/          # JSON serialization
│
├── GDevelop.js/                    # WebAssembly Bindings
│   ├── Bindings/
│   │   ├── Bindings.idl            # WebIDL interface definitions
│   │   └── Wrapper.cpp             # Emscripten binding implementations
│   └── scripts/
│       └── generate-types.js       # TypeScript/Flow type generation
│
├── GDJS/                           # JavaScript Runtime
│   ├── Runtime/
│   │   ├── runtimegame.ts          # gdjs.RuntimeGame
│   │   ├── runtimescene.ts         # gdjs.RuntimeScene
│   │   ├── runtimeobject.ts        # gdjs.RuntimeObject base class
│   │   ├── scenestack.ts           # gdjs.SceneStack
│   │   ├── layer.ts                # gdjs.Layer
│   │   └── ...
│   └── scripts/
│       └── generate-types.js       # Runtime type generation
│
├── newIDE/                         # React-based IDE
│   ├── app/
│   │   ├── src/
│   │   │   ├── MainFrame/          # MainFrame component and editor orchestration
│   │   │   ├── SceneEditor/        # SceneEditor and InstancesEditor
│   │   │   ├── EventsSheet/        # EventsSheet and EventsTree
│   │   │   ├── ProjectManager/     # ProjectManager with tree view
│   │   │   ├── ObjectsList/        # ObjectsList and object management
│   │   │   ├── ObjectEditor/       # Object property editors
│   │   │   ├── EventsFunctionsList/# Extension function management
│   │   │   ├── AssetStore/         # Asset and extension store integration
│   │   │   ├── ExportAndShare/     # Export and preview system
│   │   │   ├── GameDashboard/      # Game management and analytics
│   │   │   └── Profile/            # Authentication and user profiles
│   │   └── public/
│   │       └── libGD.js            # Compiled WASM (copied from GDevelop.js)
│   └── electron-app/               # Electron wrapper for desktop
│       └── app/
│           └── main.js             # Electron main process
│
└── Extensions/                     # Built-in Extensions
    ├── SpriteObject/               # Sprite object implementation
    ├── TextObject/                 # Text object implementation
    ├── ParticleSystem/             # Particle emitter implementation
    ├── PrimitiveDrawing/           # Shape painter implementation
    ├── TileMap/                    # Tilemap implementation
    ├── Scene3D/                    # 3D objects (Model3D, Cube3D)
    └── ...
```

### Key File Mappings

| Component | C++ Core | WebAssembly | IDE | Runtime |
|-----------|----------|-------------|-----|---------|
| **Project** | [Core/GDCore/Project/Project.h]() | [GDevelop.js/Bindings/Bindings.idl:541-650]() | MainFrame manages via libGD.js | Loaded from data.js |
| **Scene/Layout** | [Core/GDCore/Project/Layout.h]() | [GDevelop.js/Bindings/Bindings.idl:756-820]() | [newIDE/app/src/SceneEditor/]() | [GDJS/Runtime/runtimescene.ts]() |
| **Object** | [Core/GDCore/Project/Object.h]() | [GDevelop.js/Bindings/Bindings.idl:988-1050]() | [newIDE/app/src/ObjectsList/]() | [GDJS/Runtime/runtimeobject.ts]() |
| **Events** | [Core/GDCore/Events/Event.h]() | [GDevelop.js/Bindings/Bindings.idl:1466-1570]() | [newIDE/app/src/EventsSheet/]() | Generated JS in codeX.js |
| **Extensions** | [Core/GDCore/Extensions/PlatformExtension.h]() | [GDevelop.js/Bindings/Bindings.idl:215-260]() | [newIDE/app/src/AssetStore/ExtensionStore/]() | [GDJS/Runtime/Extensions/]() |

### Build Outputs

- **libGD.js + libGD.wasm**: Compiled from C++ core via Emscripten, located in `GDevelop.js/Binaries/Output/libGD.js/`
- **newIDE/app/build/**: Bundled React application ready for deployment
- **Desktop apps**: Built by electron-builder for Windows, macOS, Linux

Sources: [Core/GDCore/Project/Project.h](), [GDevelop.js/Bindings/Bindings.idl:1-50](), [newIDE/app/src/MainFrame/index.js:1-50](), [GDJS/Runtime/runtimegame.ts]()

## Version Information and Documentation

GDevelop provides a `VersionWrapper` class that can be used to obtain version information about the current build:

```
gd.VersionWrapper.major()    // Major version number
gd.VersionWrapper.minor()    // Minor version number  
gd.VersionWrapper.build()    // Build number
gd.VersionWrapper.revision() // Revision number
gd.VersionWrapper.fullString() // Full version string
```

This information is useful for compatibility checking and displaying version information to users.

The core also provides utilities for project validation, such as `Project.isNameSafe()` which checks if an object name follows the required naming rules.

Sources: [GDevelop.js/__tests__/Core.js:26-33](), [GDevelop.js/types/gdproject.js]()

## Conclusion

GDevelop is a sophisticated game development platform with a modular architecture that bridges C++ and JavaScript technologies. Its visual event-based programming system makes game development accessible to non-programmers while still providing the flexibility needed for complex games.

The separation of the project model from the runtime engine allows games to be exported to multiple platforms from a single codebase. The extensions system provides a path for both core and community developers to extend GDevelop's functionality.

This overview provides a foundation for understanding the GDevelop codebase. For more detailed information on specific components, refer to the other wiki pages in this documentation.

---

