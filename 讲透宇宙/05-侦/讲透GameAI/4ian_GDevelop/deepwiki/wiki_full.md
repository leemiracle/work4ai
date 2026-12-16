# Page: GDevelop Overview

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

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .circleci/config.yml
- .clang_complete
- .gitpod.yml
- .travis.yml
- GDevelop.js/.gitignore
- GDevelop.js/.prettierrc
- GDevelop.js/CMakeLists.txt
- GDevelop.js/Gruntfile.js
- GDevelop.js/ninja/ninja.exe
- GDevelop.js/package-lock.json
- GDevelop.js/package.json
- GDevelop.js/scripts/copy-to-newIDE.js
- GDevelop.js/types/gdlayerscontainer.js
- appveyor.yml
- newIDE/app/.gitignore
- newIDE/app/package-lock.json
- newIDE/app/package.json
- newIDE/app/public/index.html
- newIDE/app/scripts/import-libGD.js
- newIDE/app/scripts/make-version-metadata.js
- newIDE/app/src/EditorFunctions/SimplifiedProject/ExtensionSummary.js
- newIDE/app/src/EditorFunctions/SimplifiedProject/SimplifiedProject.js
- newIDE/app/src/EditorFunctions/SimplifiedProject/SimplifiedProject.spec.js
- newIDE/app/src/Utils/Analytics/EventSender.js
- newIDE/app/src/Utils/Window.js
- newIDE/app/src/Version/index.js
- newIDE/app/src/fixtures/TestExtensions.js
- newIDE/app/src/index.js
- newIDE/docs/Nightly-Builds-and-continuous-deployment.md
- newIDE/electron-app/.env.dist
- newIDE/electron-app/app/LocalFileUploader.js
- newIDE/electron-app/app/Utils/UrlLoader.js
- newIDE/electron-app/app/main.js
- newIDE/electron-app/app/package-lock.json
- newIDE/electron-app/app/package.json
- newIDE/electron-app/build/entitlements.mac.inherit.plist
- newIDE/electron-app/electron-builder-config.js
- newIDE/electron-app/package-lock.json
- newIDE/electron-app/package.json
- newIDE/electron-app/scripts/app-build.js
- newIDE/electron-app/scripts/build.js
- newIDE/electron-app/scripts/electron-builder-after-sign.js

</details>



This document guides developers through setting up the GDevelop development environment. It covers prerequisites, repository structure, and the build process for both the IDE and the C++ core compiled to WebAssembly. For information about the overall architecture, see [Architecture Overview](#1.2).

## Prerequisites

### Required Software

GDevelop requires the following tools installed on your development machine:

| Tool | Version | Purpose |
|------|---------|---------|
| Node.js | 16.x or 20.x | JavaScript runtime for build tools and IDE |
| npm | 10.x+ | Package manager |
| Git | Any recent | Version control |
| CMake | 3.5+ | Build system for C++ core (only if building GDevelop.js) |
| Python | 3.x | Required by Emscripten (only if building GDevelop.js) |
| Emscripten | 3.1.21 | C++ to WebAssembly compiler (only if building GDevelop.js) |

**Platform-Specific Requirements:**

- **Windows**: Visual Studio 2019+ or MinGW (for building GDevelop.js only)
- **macOS**: Xcode Command Line Tools
- **Linux**: `build-essential`, `libstdc++`

Sources: [.travis.yml:26-33](), [.circleci/config.yml:31-32](), [appveyor.yml:15-16]()

### Optional Tools

- **Ninja** (Windows): Faster build system alternative to Make [GDevelop.js/Gruntfile.js:51]()
- **Python setuptools**: Required for Electron packaging on Windows [appveyor.yml:63]()

## Repository Structure

```mermaid
graph TB
    Root["GDevelop Repository Root"]
    
    Core["Core/GDCore/<br/>C++ game engine core"]
    GDJS["GDJS/<br/>JavaScript runtime"]
    GDjs["GDevelop.js/<br/>WebAssembly bindings"]
    NewIDE["newIDE/<br/>IDE application"]
    
    Root --> Core
    Root --> GDJS
    Root --> GDjs
    Root --> NewIDE
    
    GDjs --> Bindings["Bindings/<br/>WebIDL definitions"]
    GDjs --> Scripts["scripts/<br/>Build scripts"]
    GDjs --> CMake["CMakeLists.txt<br/>Build configuration"]
    
    NewIDE --> App["app/<br/>React application"]
    NewIDE --> ElectronApp["electron-app/<br/>Electron wrapper"]
    
    App --> Public["public/<br/>Static assets + libGD.js"]
    App --> Src["src/<br/>React components"]
    App --> AppScripts["scripts/<br/>Import scripts"]
    
    ElectronApp --> ElectronSrc["app/<br/>Main process code"]
    ElectronApp --> ElectronScripts["scripts/<br/>Build scripts"]
    
    Binaries["Binaries/embuild/<br/>Build outputs"]
    Root --> Binaries
    
    style Core fill:#ffe1e1
    style GDJS fill:#e1ffe1
    style GDjs fill:#ffe1e1
    style NewIDE fill:#e1f5ff
```

Sources: [newIDE/app/.gitignore:1-46](), [GDevelop.js/CMakeLists.txt:40-42]()

### Key Directories

- **`/Core/GDCore/`**: C++ core engine providing fundamental game logic and data structures
- **`/GDJS/`**: JavaScript game runtime that executes exported games
- **`/GDevelop.js/`**: Emscripten bindings and build configuration for compiling C++ to WebAssembly
- **`/newIDE/app/`**: React-based IDE application source code
- **`/newIDE/electron-app/`**: Electron wrapper for desktop distribution
- **`/Binaries/embuild/`**: Build output directory for compiled WebAssembly files

Sources: [.travis.yml:34-39](), [GDevelop.js/CMakeLists.txt:40-47]()

## Quick Start Setup

### Standard Development Setup (No C++ Compilation)

Most IDE development does not require building the C++ core. The setup automatically downloads pre-built `libGD.js` from S3.

```mermaid
graph LR
    Clone["git clone<br/>repository"]
    InstallApp["cd newIDE/app<br/>npm install"]
    Start["npm start"]
    
    Clone --> InstallApp
    InstallApp --> Download["Auto-download<br/>libGD.js from S3"]
    Download --> Start
    Start --> Editor["Editor runs at<br/>localhost:3000"]
    
    InstallApp --> ImportScripts["scripts/import-libGD.js<br/>scripts/import-GDJS-Runtime.js"]
    ImportScripts --> Download
```

Sources: [newIDE/app/package.json:118-122](), [newIDE/app/scripts/import-libGD.js:1-182]()

**Steps:**

1. Clone the repository:
   ```bash
   git clone https://github.com/4ian/GDevelop.git
   cd GDevelop
   ```

2. Install IDE dependencies:
   ```bash
   cd newIDE/app
   npm install
   ```
   
   The `postinstall` script automatically:
   - Downloads pre-built `libGD.js` and `libGD.wasm` from S3
   - Copies GDJS runtime files
   - Imports external editors (Piskel, JFXR, Yarn)
   - Generates version metadata

3. Start development server:
   ```bash
   npm start
   ```
   
   This runs two concurrent processes:
   - React development server (port 3000)
   - GDJS runtime file watcher

Sources: [newIDE/app/package.json:118-122](), [newIDE/app/scripts/import-libGD.js:33-180]()

### Electron Desktop App Setup

To run the desktop version:

```bash
cd newIDE/electron-app
npm install
npm start
```

This launches the Electron wrapper pointing to the React dev server or built files.

Sources: [newIDE/electron-app/package.json:17](), [newIDE/electron-app/app/main.js:86-152]()

## Building GDevelop.js (Core Development)

### When to Build Locally

Build `libGD.js` locally only when:
- Modifying C++ core code in `/Core/GDCore/`
- Changing WebIDL bindings in `/GDevelop.js/Bindings/`
- Debugging core engine issues
- Working in a branch where pre-built artifacts aren't available

### Build Process Overview

```mermaid
graph TB
    subgraph "Prerequisites"
        Emscripten["Emscripten SDK 3.1.21<br/>emsdk install && activate"]
        CMake["CMake 3.5+"]
        Python["Python 3.x"]
    end
    
    subgraph "Build Steps"
        NPMInstall["cd GDevelop.js<br/>npm install"]
        NPMBuild["npm run build"]
        CMakeGen["emcmake cmake<br/>Generate build files"]
        Compile["emmake make -j 8<br/>Compile C++ → Wasm"]
        CopyOutput["Copy to newIDE/app/public/<br/>libGD.js, libGD.wasm"]
    end
    
    subgraph "Outputs"
        LibGDJS["Binaries/embuild/<br/>GDevelop.js/libGD.js"]
        LibGDWasm["Binaries/embuild/<br/>GDevelop.js/libGD.wasm"]
    end
    
    Emscripten --> NPMBuild
    CMake --> NPMBuild
    Python --> Emscripten
    
    NPMInstall --> NPMBuild
    NPMBuild --> CMakeGen
    CMakeGen --> Compile
    Compile --> LibGDJS
    Compile --> LibGDWasm
    LibGDJS --> CopyOutput
    LibGDWasm --> CopyOutput
    
    style Emscripten fill:#ffe1e1
    style Compile fill:#ffe1e1
    style LibGDJS fill:#e1ffe1
```

Sources: [GDevelop.js/package.json:16](), [GDevelop.js/Gruntfile.js:28-123](), [.circleci/config.yml:44-61]()

### Installation Steps

1. **Install Emscripten:**
   ```bash
   git clone https://github.com/juj/emsdk.git
   cd emsdk
   ./emsdk install 3.1.21
   ./emsdk activate 3.1.21
   source ./emsdk_env.sh  # On Windows: emsdk_env.bat
   cd ..
   ```

2. **Build GDevelop.js:**
   ```bash
   cd GDevelop.js
   npm install
   npm run build
   ```
   
   This executes the Grunt build pipeline defined in `Gruntfile.js`:
   - Creates build directory `../Binaries/embuild/`
   - Runs `emcmake cmake` to configure the build
   - Runs `emmake make` to compile C++ to WebAssembly
   - Outputs `libGD.js` and `libGD.wasm`

3. **Copy to IDE:**
   ```bash
   node scripts/copy-to-newIDE.js
   ```
   
   Or the next `npm install` in `newIDE/app/` will detect and copy local builds automatically.

Sources: [.travis.yml:40-48](), [GDevelop.js/package.json:16-17](), [GDevelop.js/Gruntfile.js:3-123]()

### Build Variants

GDevelop.js supports multiple build variants via `--variant` flag:

| Variant | Optimization | Debug Info | Use Case |
|---------|-------------|------------|----------|
| `release` | `-O3 -flto` | None | Production builds |
| `dev` | `-O3` | None | Fast iteration, no LTO |
| `debug` | `-O3 -g` | Full | Debugging with profiling |
| `debug-assertions` | `-g` | Full | Assertion checking |
| `debug-sanitizers` | `-g -fsanitize` | Full + Sanitizers | Memory bug detection |

Usage:
```bash
npm run build -- --variant=dev
```

Sources: [GDevelop.js/Gruntfile.js:9-25](), [GDevelop.js/CMakeLists.txt:15-36]()

### Platform-Specific Notes

**Windows:**
- Uses Ninja by default (faster than Make)
- MinGW supported via `--use-MinGW` flag
- CMake auto-detected in standard Program Files locations

**Linux:**
- Requires `python-is-python3` and `python3-distutils`
- May need `libstdc++` from recent GCC

**macOS:**
- Requires Xcode Command Line Tools
- Rosetta may be needed on Apple Silicon for AWS CLI

Sources: [GDevelop.js/Gruntfile.js:6-74](), [.circleci/config.yml:25-27](), [appveyor.yml:60-63]()

## Automated Downloads and Caching

### LibGD.js Download Strategy

The `import-libGD.js` script implements a fallback strategy to obtain pre-built binaries:

```mermaid
graph TD
    Start["npm install in newIDE/app"]
    CheckLocal["Check local build<br/>Binaries/embuild/GDevelop.js/"]
    
    Start --> CheckLocal
    CheckLocal -->|Exists| CopyLocal["Copy local build"]
    CheckLocal -->|Missing| TryHead["Try download for<br/>current commit (HEAD)"]
    
    TryHead -->|Success| Done["libGD.js ready"]
    TryHead -->|404/403| TryHead1["Try HEAD~1"]
    TryHead1 -->|Success| Done
    TryHead1 -->|Fail| TryHead2["Try HEAD~2"]
    TryHead2 -->|Success| Done
    TryHead2 -->|Fail| TryHead3["Try HEAD~3"]
    TryHead3 -->|Success| Done
    TryHead3 -->|Fail| TryMaster["Try master/latest"]
    
    TryMaster -->|Success| Done
    TryMaster -->|Fail| CheckExisting["Check if libGD.js<br/>already exists"]
    CheckExisting -->|Yes| UseExisting["Use existing version<br/>(may be outdated)"]
    CheckExisting -->|No| Fail["Build fails"]
    
    CopyLocal --> Done
    
    style CheckLocal fill:#e1f5ff
    style TryHead fill:#fff4e1
    style Done fill:#e1ffe1
    style Fail fill:#ffe1e1
```

Sources: [newIDE/app/scripts/import-libGD.js:38-180]()

### Download URLs

Pre-built binaries are stored on S3:
- **Specific commit**: `https://s3.amazonaws.com/gdevelop-gdevelop.js/{branch}/commit/{hash}/libGD.js`
- **Latest for branch**: `https://s3.amazonaws.com/gdevelop-gdevelop.js/{branch}/latest/libGD.js`

The script uses git commands to determine branch and commit:
- `git rev-parse HEAD` - Current commit hash
- `git rev-parse --abbrev-ref HEAD` - Current branch name

On CI systems (AppVeyor, CircleCI), it reads from environment variables:
- `APPVEYOR_REPO_BRANCH` / `APPVEYOR_PULL_REQUEST_HEAD_REPO_BRANCH`
- `REQUIRES_EXACT_LIBGD_JS_VERSION` - Forces exact version match

Sources: [newIDE/app/scripts/import-libGD.js:38-84](), [newIDE/app/scripts/import-libGD.js:145-157]()

## Development Scripts Reference

### newIDE/app Scripts

| Script | Command | Description |
|--------|---------|-------------|
| `start` | `npm start` | Start dev server with hot reload |
| `build` | `npm run build` | Production build of IDE |
| `test` | `npm test` | Run Jest tests |
| `flow` | `npm run flow` | Run Flow type checker |
| `format` | `npm run format` | Format code with Prettier |
| `import-resources` | `npm run import-resources` | Download libGD.js and resources |
| `reload-extensions` | `npm run reload-extensions` | Re-import GDJS extensions |

Sources: [newIDE/app/package.json:117-140]()

### newIDE/electron-app Scripts

| Script | Command | Description |
|--------|---------|-------------|
| `start` | `npm start` | Launch Electron app in dev mode |
| `build` | `npm run build` | Build installers for current platform |
| `app-build` | `npm run app-build` | Build React app only |

The `build` script uses `electron-builder` with platform flags:
- `--mac` - macOS .dmg and .zip
- `--win` - Windows .exe (NSIS) and .appx
- `--linux` - Linux .AppImage and .deb

Sources: [newIDE/electron-app/package.json:11-20](), [newIDE/electron-app/scripts/build.js:1-35]()

### GDevelop.js Scripts

| Script | Command | Description |
|--------|---------|-------------|
| `build` | `npm run build` | Full build with Grunt |
| `build-with-MinGW` | `npm run build -- --use-MinGW` | Windows build using MinGW |
| `test` | `npm test` | Run Jest tests on bindings |
| `lint` | `npm run lint` | Run clang-tidy on C++ code |

The build process is orchestrated by Grunt tasks:
- `mkdir:embuild` - Create build directory
- `shell:cmake` - Configure with CMake
- `shell:make` - Compile with Emscripten
- `shell:updateGDBindings` - Generate WebIDL bindings

Sources: [GDevelop.js/package.json:15-21](), [GDevelop.js/Gruntfile.js:76-123]()

## CI/CD Pipeline Integration

### Continuous Build System

```mermaid
graph TB
    subgraph "Source Control"
        GitHub["GitHub Repository<br/>4ian/GDevelop"]
        PushMaster["Push to master"]
        PushPR["Pull Request"]
    end
    
    subgraph "Testing (All Commits)"
        Travis["Travis CI<br/>Tests only"]
        TravisTests["GDCore tests<br/>GDevelop.js tests<br/>newIDE tests<br/>GDJS tests"]
    end
    
    subgraph "Building (master only)"
        CircleCI["CircleCI"]
        BuildGDJS["Build libGD.js<br/>(Linux, 25min)"]
        BuildMac["Build macOS app<br/>(includes libGD.js build)"]
        BuildLinux["Build Linux app<br/>(uses pre-built libGD.js)"]
        AppVeyor["AppVeyor (deprecated)"]
        BuildWin["Build Windows app<br/>(uses pre-built libGD.js)"]
    end
    
    subgraph "Artifact Storage"
        S3LibGD["S3: gdevelop-gdevelop.js<br/>branch/commit/hash/<br/>branch/latest/"]
        S3Releases["S3: gdevelop-releases<br/>branch/commit/hash/<br/>branch/latest/"]
    end
    
    GitHub --> PushMaster
    GitHub --> PushPR
    PushMaster --> Travis
    PushPR --> Travis
    Travis --> TravisTests
    
    PushMaster --> CircleCI
    CircleCI --> BuildGDJS
    CircleCI --> BuildMac
    CircleCI --> BuildLinux
    BuildGDJS --> S3LibGD
    BuildMac --> S3Releases
    BuildLinux --> S3Releases
    
    PushMaster --> AppVeyor
    AppVeyor --> BuildWin
    BuildWin --> S3Releases
    
    style BuildGDJS fill:#ffe1e1
    style S3LibGD fill:#fff4e1
    style S3Releases fill:#e1ffe1
```

Sources: [.travis.yml:1-81](), [.circleci/config.yml:17-303](), [appveyor.yml:1-142]()

### Build Matrix

| Platform | CI System | libGD.js Build | App Build | Duration | Artifacts |
|----------|-----------|----------------|-----------|----------|-----------|
| macOS | CircleCI | Yes (local) | Yes | ~60 min | .dmg, .zip |
| Linux | CircleCI | No (downloads) | Yes | ~30 min | .AppImage, .deb |
| Windows | CircleCI | No (downloads) | Yes | ~40 min | .exe, .appx |
| WebAssembly | CircleCI | Yes (only) | No | ~25 min | libGD.js, libGD.wasm |

**Notes:**
- Only macOS and dedicated WebAssembly jobs build `libGD.js`
- Other platforms download from S3 to save ~20 minutes
- Travis CI runs tests but doesn't build artifacts
- Builds only trigger on `master` branch, not PRs from forks

Sources: [.circleci/config.yml:18-241](), [newIDE/docs/Nightly-Builds-and-continuous-deployment.md:1-62]()

### Environment Variables

Key environment variables used in builds:

**CircleCI/AppVeyor:**
- `CSC_LINK` / `CSC_KEY_PASSWORD` - Code signing certificate (macOS/Windows)
- `APPLEID` / `APPLEIDPASS` / `APPLETEAMID` - Apple notarization credentials
- `ESIGNER_USER_NAME` / `ESIGNER_USER_PASSWORD` - Windows EV signing (SSL.com)
- `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` - S3 upload credentials
- `REQUIRES_EXACT_LIBGD_JS_VERSION` - Force exact libGD.js version match

**Git information:**
- `APPVEYOR_REPO_BRANCH` - Branch name on AppVeyor
- `CIRCLE_BRANCH` - Branch name on CircleCI

Sources: [appveyor.yml:82-116](), [newIDE/electron-app/scripts/electron-builder-after-sign.js:12-15](), [newIDE/app/scripts/import-libGD.js:67-77]()

## Troubleshooting

### Common Issues

**libGD.js download fails:**
- Check internet connection
- Verify CircleCI built the commit: https://app.circleci.com/pipelines/github/4ian/GDevelop
- Wait for build to complete (~25 minutes after push)
- Try `npm run import-resources` to retry download

**Emscripten errors:**
- Ensure exact version 3.1.21: `./emsdk list`
- Activate before building: `source ./emsdk_env.sh`
- Clear build: `cd GDevelop.js && npm run clean && npm run build`

**Windows build errors:**
- Install Visual Studio 2019+ with C++ tools
- Or install MinGW and use `npm run build -- --use-MinGW`
- Ensure Python 3.x is in PATH

**Memory errors during npm install:**
- Increase Node.js memory: `export NODE_OPTIONS="--max-old-space-size=7168"`
- This is automatically set in CI builds

Sources: [newIDE/app/scripts/import-libGD.js:103-115](), [.circleci/config.yml:80-81](), [GDevelop.js/Gruntfile.js:37-74]()

### Cache Management

**npm caches:**
- `newIDE/app/node_modules` - IDE dependencies
- `newIDE/electron-app/node_modules` - Electron dependencies  
- `GDevelop.js/node_modules` - Build tool dependencies
- `GDJS/node_modules` - Runtime dependencies

**Build outputs:**
- `Binaries/embuild/` - CMake cache and compiled files
- `newIDE/app/public/libGD.js` - Downloaded or copied library
- `newIDE/app/build/` - Production IDE build
- `newIDE/electron-app/dist/` - Electron installers

Clear caches when experiencing build issues:
```bash
# Clear npm caches
rm -rf */node_modules

# Clear build outputs
rm -rf Binaries/embuild
rm -rf newIDE/app/build
rm -rf newIDE/electron-app/dist
```

Sources: [.circleci/config.yml:68-74](), [newIDE/app/.gitignore:1-46]()

---

# Page: Architecture Overview

# Architecture Overview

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
- GDJS/GDJS/IDE/Exporter.cpp
- GDJS/GDJS/IDE/Exporter.h
- GDJS/GDJS/IDE/ExporterHelper.cpp
- GDJS/GDJS/IDE/ExporterHelper.h
- GDJS/Runtime/index.html
- GDJS/Runtime/runtimegame.ts
- GDJS/tests/tests-utils/assets/64x64.jpg
- GDJS/tests/tests/scenestack.js
- GDevelop.js/Bindings/Bindings.idl
- GDevelop.js/Bindings/Wrapper.cpp
- GDevelop.js/Bindings/postjs.js
- GDevelop.js/__tests__/Core.js
- GDevelop.js/scripts/generate-types.js
- GDevelop.js/types.d.ts
- GDevelop.js/types/gdeventspositionfinder.js
- GDevelop.js/types/gdpreviewexportoptions.js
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



This page explains GDevelop's three-tier architecture and how data flows between the React-based IDE, C++ core engine compiled to WebAssembly, and the JavaScript runtime that executes exported games. This covers the fundamental system design that enables GDevelop to function as both a visual game editor and a cross-platform game engine.

For information about the development setup and building the project, see [Development Setup](#1.1). For detailed information about individual subsystems, see [Core Engine](#2), [IDE Components](#3), and [Runtime System](#2.2).

---

## System Layers

GDevelop is architected as three distinct layers that communicate through well-defined interfaces:

```mermaid
graph TB
    subgraph IDE["IDE Layer (JavaScript/React)"]
        MainFrame["MainFrame<br/>newIDE/app/src/MainFrame/index.js"]
        SceneEditor["SceneEditor<br/>newIDE/app/src/SceneEditor/index.js"]
        EventsSheet["EventsSheet<br/>newIDE/app/src/EventsSheet/index.js"]
        ProjectManager["ProjectManager<br/>newIDE/app/src/ProjectManager/index.js"]
    end
    
    subgraph Core["Core Engine (C++/WebAssembly)"]
        GDProject["gdProject<br/>Core/GDCore/Project/Project.h"]
        GDLayout["gdLayout<br/>Core/GDCore/Project/Layout.h"]
        GDObjectsContainer["gdObjectsContainer<br/>Core/GDCore/Project/ObjectsContainer.h"]
        GDEventsList["gdEventsList<br/>Core/GDCore/Events/EventsList.h"]
    end
    
    subgraph Bindings["WebAssembly Bindings"]
        LibGD["libGD.js + .wasm<br/>Compiled from Bindings.idl"]
        Wrapper["Wrapper.cpp<br/>GDevelop.js/Bindings/Wrapper.cpp"]
    end
    
    subgraph Runtime["Runtime System (JavaScript)"]
        RuntimeGame["gdjs.RuntimeGame<br/>GDJS/Runtime/runtimegame.ts"]
        Exporter["ExporterHelper<br/>GDJS/GDJS/IDE/ExporterHelper.cpp"]
        DataJS["data.js<br/>Serialized project"]
    end
    
    MainFrame --> LibGD
    SceneEditor --> LibGD
    EventsSheet --> LibGD
    ProjectManager --> LibGD
    
    LibGD --> GDProject
    LibGD --> GDLayout
    LibGD --> GDObjectsContainer
    LibGD --> GDEventsList
    
    Wrapper --> LibGD
    
    MainFrame --> Exporter
    Exporter --> DataJS
    DataJS --> RuntimeGame
```

**Architecture Layers**

The three layers operate with distinct responsibilities:

1. **IDE Layer**: React components render the visual interface and handle user interactions. All UI state lives in JavaScript.

2. **Core Engine**: C++ classes define the project data model (scenes, objects, events, variables). Compiled to WebAssembly for cross-platform execution.

3. **Runtime System**: JavaScript engine that loads serialized project data and executes games in browsers or native wrappers.

**Sources**: [newIDE/app/src/MainFrame/index.js:1-1191](), [Core/GDCore/Project/Project.h:1-450](), [GDJS/Runtime/runtimegame.ts:1-1000](), [GDevelop.js/Bindings/Bindings.idl:1-3500]()

---

## IDE Layer Components

The IDE layer is a React application that runs in Electron (desktop) or browsers (web). The `MainFrame` component orchestrates all editing functionality:

```mermaid
graph TB
    MainFrame["MainFrame<br/>Central orchestrator"]
    
    subgraph Tabs["EditorTabsHandler"]
        TabsState["EditorTabsState<br/>Multi-pane tab state"]
        OpenTab["openEditorTab()<br/>Create new editor"]
        CloseTab["closeEditorTab()<br/>Remove editor"]
    end
    
    subgraph Editors["Major Editors"]
        Scene["SceneEditor<br/>Visual layout editor"]
        Events["EventsSheet<br/>Event logic editor"]
        Project["ProjectManager<br/>Project tree"]
        Extension["EventsFunctionsExtensionEditor<br/>Custom extensions"]
    end
    
    subgraph State["State Management"]
        ProjectRef["currentProject: gdProject<br/>Reference to C++ object"]
        FileMetadata["currentFileMetadata<br/>Storage provider info"]
        UnsavedChanges["UnsavedChangesContext<br/>Dirty flag tracking"]
    end
    
    subgraph Services["Backend Services"]
        Auth["AuthenticatedUserContext<br/>Firebase auth"]
        Preferences["PreferencesContext<br/>User settings"]
        AssetStore["Asset Store API<br/>Content discovery"]
    end
    
    MainFrame --> TabsState
    MainFrame --> ProjectRef
    MainFrame --> FileMetadata
    
    TabsState --> OpenTab
    TabsState --> CloseTab
    
    OpenTab --> Scene
    OpenTab --> Events
    OpenTab --> Project
    OpenTab --> Extension
    
    Scene --> ProjectRef
    Events --> ProjectRef
    Project --> ProjectRef
    Extension --> ProjectRef
    
    MainFrame --> UnsavedChanges
    MainFrame --> Auth
    MainFrame --> Preferences
    MainFrame --> AssetStore
```

**Key IDE Components**

| Component | File Path | Responsibility |
|-----------|-----------|----------------|
| `MainFrame` | [newIDE/app/src/MainFrame/index.js:374-2300]() | Root component, manages project lifecycle, tabs, and global actions |
| `EditorTabsState` | [newIDE/app/src/MainFrame/EditorTabs/EditorTabsHandler.js:1-500]() | Multi-pane editor state (left/center/right panes) |
| `SceneEditor` | [newIDE/app/src/SceneEditor/index.js:297-2000]() | Visual scene layout with InstancesEditor |
| `EventsSheet` | [newIDE/app/src/EventsSheet/index.js:238-1500]() | Visual event-based programming |
| `ProjectManager` | [newIDE/app/src/ProjectManager/index.js:444-1500]() | TreeView of scenes, layouts, extensions |
| `PreferencesContext` | [newIDE/app/src/MainFrame/Preferences/PreferencesContext.js:1-700]() | User settings persisted in localStorage |

The IDE communicates with the C++ core exclusively through `libGD.js` bindings. All project data modifications call methods on `gdProject`, `gdLayout`, `gdObject`, and other C++ classes exposed to JavaScript.

**Sources**: [newIDE/app/src/MainFrame/index.js:302-556](), [newIDE/app/src/MainFrame/EditorTabs/EditorTabsHandler.js:1-500](), [newIDE/app/src/SceneEditor/index.js:185-250](), [newIDE/app/src/EventsSheet/index.js:133-320]()

---

## Core Engine Architecture

The core engine is written in C++ and defines all project data structures. It is compiled to WebAssembly using Emscripten, producing `libGD.js` and a `.wasm` module:

```mermaid
graph TB
    subgraph CPP["C++ Core (Core/GDCore/)"]
        Project["gd::Project<br/>Top-level project"]
        Layout["gd::Layout<br/>Scene definition"]
        ObjectsContainer["gd::ObjectsContainer<br/>Objects collection"]
        Object["gd::Object<br/>Game object"]
        EventsList["gd::EventsList<br/>Events tree"]
        VariablesContainer["gd::VariablesContainer<br/>Variables storage"]
    end
    
    subgraph IDL["WebIDL Bindings"]
        BindingsIDL["Bindings.idl<br/>Interface definitions"]
        WrapperCPP["Wrapper.cpp<br/>Glue code generator"]
    end
    
    subgraph WASM["WebAssembly Output"]
        LibGDJS["libGD.js<br/>JavaScript bindings"]
        WASMModule["libGD.wasm<br/>Compiled binary"]
        TypeDefs["types.d.ts<br/>TypeScript definitions"]
    end
    
    Project --> Layout
    Project --> ObjectsContainer
    Project --> EventsList
    Project --> VariablesContainer
    Layout --> ObjectsContainer
    Layout --> EventsList
    ObjectsContainer --> Object
    
    BindingsIDL --> WrapperCPP
    Project --> BindingsIDL
    Layout --> BindingsIDL
    Object --> BindingsIDL
    
    WrapperCPP --> LibGDJS
    WrapperCPP --> WASMModule
    BindingsIDL --> TypeDefs
```

**Core Data Model Classes**

The C++ core defines a tree structure for project data:

- **`gd::Project`** ([Core/GDCore/Project/Project.h:49-450]()): Root container for all project data. Contains layouts, external events, extensions, global objects, and global variables.

- **`gd::Layout`** ([Core/GDCore/Project/Layout.h]()): Represents a scene. Contains initial instances, scene-specific objects, layers, and event lists.

- **`gd::ObjectsContainer`** ([Core/GDCore/Project/ObjectsContainer.h]()): Manages a collection of objects, either global or scene-specific. Uses `ObjectFolderOrObject` for hierarchical organization.

- **`gd::Object`** ([Core/GDCore/Project/Object.h]()): Game object with a type, configuration, behaviors, and variables.

- **`gd::EventsList`** ([Core/GDCore/Events/EventsList.h]()): List of events, forming a tree structure for game logic.

- **`gd::VariablesContainer`** ([Core/GDCore/Project/VariablesContainer.h]()): Stores variables at different scopes (global, scene, object, local).

**WebIDL Bindings**

The [GDevelop.js/Bindings/Bindings.idl:1-3500]() file defines the interface between C++ and JavaScript:

```idl
interface Project {
    void Project();
    
    void SetName([Const] DOMString name);
    [Const, Ref] DOMString GetName();
    
    boolean HasLayoutNamed([Const] DOMString name);
    [Ref] Layout GetLayout([Const] DOMString name);
    [Ref] Layout InsertNewLayout([Const] DOMString name, unsigned long position);
    
    [Ref] ObjectsContainer GetObjects();
    [Ref] VariablesContainer GetVariables();
}
```

Emscripten processes this IDL and [GDevelop.js/Bindings/Wrapper.cpp:1-1500]() to generate JavaScript bindings. The result is `libGD.js`, which exposes C++ classes as JavaScript objects with the same method names.

**Sources**: [Core/GDCore/Project/Project.h:49-450](), [Core/GDCore/Project/Project.cpp:1-800](), [GDevelop.js/Bindings/Bindings.idl:542-700](), [GDevelop.js/Bindings/Wrapper.cpp:1-500]()

---

## Runtime System Architecture

The runtime system executes exported games. The export process transforms IDE project data into a runnable JavaScript application:

```mermaid
graph TB
    subgraph Export["Export Process"]
        ExporterHelper["ExporterHelper::ExportProjectForPixiPreview()<br/>GDJS/GDJS/IDE/ExporterHelper.cpp"]
        CodeGen["LayoutCodeGenerator<br/>Generate JavaScript from events"]
        Serializer["SerializeRuntimeGameOptions()<br/>Project to JSON"]
    end
    
    subgraph Output["Export Output"]
        DataJS["data.js<br/>Project JSON"]
        CodeJS["code0.js, code1.js, ...<br/>Scene event code"]
        IndexHTML["index.html<br/>Entry point"]
        LibrariesJS["GDJS runtime libraries<br/>runtimegame.js, etc."]
    end
    
    subgraph RuntimeInit["Runtime Initialization"]
        LoadHTML["Browser loads index.html"]
        CreateGame["new gdjs.RuntimeGame(data)"]
        LoadResources["gdjs.ResourceLoader<br/>Load assets"]
    end
    
    subgraph GameLoop["Game Loop"]
        SceneStack["gdjs.SceneStack<br/>Manage scenes"]
        RuntimeScene["gdjs.RuntimeScene<br/>Active scene execution"]
        RuntimeObjects["gdjs.RuntimeObject<br/>Sprite, Text, etc."]
        Renderer["PIXI.Application<br/>Rendering"]
    end
    
    ExporterHelper --> CodeGen
    ExporterHelper --> Serializer
    
    CodeGen --> CodeJS
    Serializer --> DataJS
    ExporterHelper --> IndexHTML
    ExporterHelper --> LibrariesJS
    
    LoadHTML --> CreateGame
    DataJS --> CreateGame
    LibrariesJS --> CreateGame
    CreateGame --> LoadResources
    
    CreateGame --> SceneStack
    SceneStack --> RuntimeScene
    RuntimeScene --> RuntimeObjects
    RuntimeScene --> Renderer
    CodeJS --> RuntimeScene
```

**Export Pipeline**

The export process ([GDJS/GDJS/IDE/ExporterHelper.cpp:109-315]()) performs these steps:

1. **Resource Export**: Copy images, sounds, fonts to export directory
2. **Code Generation**: Transform visual events into JavaScript using `LayoutCodeGenerator`
3. **Serialization**: Convert `gd::Project` to JSON via `gd::Serializer`
4. **Library Inclusion**: Copy GDJS runtime files (`runtimegame.js`, `runtimescene.js`, etc.)
5. **Index Generation**: Create `index.html` that loads everything

**Runtime Execution**

The [GDJS/Runtime/runtimegame.ts:1-1500]() file defines `gdjs.RuntimeGame`, which:

- Loads `data.js` containing serialized project data
- Creates `gdjs.SceneStack` to manage scene transitions
- Initializes `gdjs.ResourceLoader` for asset streaming
- Sets up PIXI.js renderer for 2D graphics (or Three.js for 3D)
- Runs game loop: `requestAnimationFrame()` → `sceneStack.step()` → `render()`

**Runtime Object Hierarchy**

| Class | Location | Purpose |
|-------|----------|---------|
| `gdjs.RuntimeGame` | [GDJS/Runtime/runtimegame.ts:100-1500]() | Game instance, manages scenes and resources |
| `gdjs.SceneStack` | [GDJS/Runtime/scenestack.ts]() | Stack of scenes for scene transitions |
| `gdjs.RuntimeScene` | [GDJS/Runtime/runtimescene.ts]() | Active scene, runs events and updates objects |
| `gdjs.RuntimeObject` | [GDJS/Runtime/runtimeobject.ts]() | Base class for all game objects |
| `gdjs.SpriteRuntimeObject` | [GDJS/Runtime/spriteruntimeobject.ts]() | Sprite implementation using PIXI.Sprite |

**Sources**: [GDJS/GDJS/IDE/ExporterHelper.cpp:109-315](), [GDJS/GDJS/IDE/Exporter.cpp:1-200](), [GDJS/Runtime/runtimegame.ts:1-1500]()

---

## Data Flow Between Layers

Data flows between the three layers through serialization and method calls:

```mermaid
sequenceDiagram
    participant User
    participant IDE as "IDE (React)"
    participant LibGD as "libGD.js"
    participant CPP as "C++ Core"
    participant File as "File System"
    
    User->>IDE: Edit scene in SceneEditor
    IDE->>LibGD: layout.insertNewObject(...)
    LibGD->>CPP: gd::Layout::InsertNewObject()
    CPP-->>LibGD: Returns gd::Object reference
    LibGD-->>IDE: Returns gdObject wrapper
    IDE->>IDE: Update UI to show new object
    
    User->>IDE: Save project
    IDE->>LibGD: serializerElement.Clear()
    IDE->>LibGD: project.SerializeTo(serializerElement)
    LibGD->>CPP: gd::Project::SerializeTo()
    CPP->>CPP: Serialize to gd::SerializerElement
    CPP-->>LibGD: Return SerializerElement
    IDE->>LibGD: serializerElement.GetValue().dump()
    LibGD-->>IDE: Return JSON string
    IDE->>File: Write JSON to disk
    
    User->>IDE: Preview game
    IDE->>LibGD: ExporterHelper.ExportProjectForPixiPreview()
    LibGD->>CPP: gdjs::ExporterHelper::ExportProjectForPixiPreview()
    CPP->>CPP: Generate code, serialize data
    CPP->>File: Write data.js, code0.js, ...
    IDE->>IDE: Launch preview window
    IDE->>Browser: Load index.html
    Browser->>Browser: new gdjs.RuntimeGame(data)
    Browser->>Browser: sceneStack.push(firstScene)
    Browser->>Browser: Game loop starts
```

**IDE to Core Communication**

The IDE manipulates C++ objects through `libGD.js` bindings. Example from [newIDE/app/src/MainFrame/index.js:1030-1100]():

```javascript
// JavaScript in IDE layer
const loadFromProject = async (project: gdProject, fileMetadata: ?FileMetadata) => {
  // 'project' is a C++ gd::Project wrapped by libGD.js
  const projectName = project.getName(); // Calls C++ method
  project.setName("New Name"); // Calls C++ method
  
  // Load layouts (scenes)
  const layoutsCount = project.getLayoutsCount();
  for (let i = 0; i < layoutsCount; i++) {
    const layout = project.getLayoutAt(i); // Returns gd::Layout reference
    const layoutName = layout.getName();
  }
};
```

All method calls on `project`, `layout`, etc. are synchronous calls into WebAssembly. The C++ objects live in WebAssembly memory, and JavaScript holds references via `ptr` (pointer) values.

**Serialization Format**

The [Core/GDCore/Serialization/Serializer.h]() defines how C++ objects serialize to JSON. Example project structure:

```json
{
  "name": "My Game",
  "layouts": [
    {
      "name": "Scene1",
      "instances": [...],
      "objects": [...],
      "events": [...]
    }
  ],
  "externalEvents": [...],
  "eventsFunctionsExtensions": [...]
}
```

The IDE loads this JSON using `gd::Serializer::FromJSON()`, which constructs C++ objects in WebAssembly memory. The IDE then holds references to these objects.

**Sources**: [newIDE/app/src/MainFrame/index.js:1030-1100](), [GDevelop.js/Bindings/Bindings.idl:542-700](), [Core/GDCore/Serialization/Serializer.h]()

---

## Build and Compilation Pipeline

GDevelop's build pipeline compiles C++ to WebAssembly and bundles the React application:

```mermaid
graph TB
    subgraph Source["Source Code"]
        CPPSource["C++ Core<br/>Core/GDCore/<br/>GDJS/"]
        ReactSource["React App<br/>newIDE/app/src/"]
        BindingsIDL["Bindings.idl<br/>Interface definitions"]
    end
    
    subgraph Compilation["Compilation"]
        Emscripten["Emscripten<br/>em++ compiler"]
        Webpack["react-app-rewired<br/>Webpack bundler"]
        TypeGen["generate-types.js<br/>TypeScript generation"]
    end
    
    subgraph Artifacts["Build Artifacts"]
        LibGDWasm["libGD.wasm<br/>WebAssembly binary"]
        LibGDJS["libGD.js<br/>JavaScript bindings"]
        TypesDTS["types.d.ts<br/>TypeScript types"]
        AppBundle["newIDE/app/build/<br/>Bundled React app"]
    end
    
    subgraph Distribution["Distribution"]
        S3["S3 Bucket<br/>gdevelop-resources"]
        ElectronBuilder["electron-builder<br/>Native packaging"]
        WebDeploy["Web Deployment<br/>editor.gdevelop.io"]
    end
    
    CPPSource --> Emscripten
    BindingsIDL --> Emscripten
    
    Emscripten --> LibGDWasm
    Emscripten --> LibGDJS
    
    BindingsIDL --> TypeGen
    TypeGen --> TypesDTS
    
    ReactSource --> Webpack
    LibGDJS --> Webpack
    Webpack --> AppBundle
    
    LibGDJS --> S3
    AppBundle --> S3
    
    S3 --> ElectronBuilder
    S3 --> WebDeploy
    
    AppBundle --> ElectronBuilder
    ElectronBuilder --> Desktop["Desktop .exe/.dmg/.AppImage"]
```

**Compilation Steps**

1. **C++ to WebAssembly** ([scripts/build.sh]()):
   - Emscripten compiles `Core/` and `GDJS/` directories
   - Processes [GDevelop.js/Bindings/Bindings.idl:1-3500]() and [GDevelop.js/Bindings/Wrapper.cpp:1-1500]()
   - Outputs `libGD.js` and `libGD.wasm` (~20 minute compilation)
   - Generates [GDevelop.js/types.d.ts:1-8000]() for TypeScript

2. **React Application Build**:
   - `react-app-rewired` bundles [newIDE/app/src/]() directory
   - Integrates pre-compiled `libGD.js` from S3 (in most builds)
   - Produces static files in `newIDE/app/build/`

3. **Electron Packaging**:
   - `electron-builder` wraps bundled app in native shell
   - Creates installers for Windows (.exe), macOS (.dmg), Linux (.AppImage)

4. **Artifact Storage**:
   - CI uploads `libGD.js` to S3 after successful compilation
   - Development builds download pre-built `libGD.js` to avoid 20+ minute compile
   - Web version deployed to `editor.gdevelop.io`

**Incremental Development**

During development, developers typically:

- Use pre-built `libGD.js` from S3 (downloaded by npm scripts)
- Run `npm start` in `newIDE/app/` for hot-reloading React development
- Only rebuild C++ when modifying core engine or bindings
- Use `scripts/build.sh` to compile C++ changes locally

**Sources**: [GDJS/GDJS/IDE/ExporterHelper.cpp:1-100](), [GDevelop.js/Bindings/Bindings.idl:1-100](), [GDevelop.js/Bindings/Wrapper.cpp:1-100]()

---

## State Persistence and User Preferences

The IDE persists user state across sessions using multiple storage mechanisms:

```mermaid
graph TB
    subgraph IDE["IDE State"]
        MainFrameState["MainFrame state<br/>currentProject, editorTabs"]
        PreferencesValues["PreferencesValues<br/>User settings"]
        EditorTabsState["EditorTabsPersistedState<br/>Open tabs per project"]
    end
    
    subgraph Storage["Storage Layer"]
        LocalStorage["localStorage<br/>Browser storage"]
        FileSystem["File System<br/>Project files"]
        CloudStorage["Cloud Storage<br/>GDevelop Cloud"]
    end
    
    subgraph PreferencesKeys["Preferences Keys (localStorage)"]
        ThemeName["themeName<br/>UI theme"]
        Language["language<br/>Locale"]
        RecentProjects["recentProjectFiles<br/>File history"]
        EditorState["editorStateByProject<br/>Tab state per project"]
        Shortcuts["userShortcutMap<br/>Custom shortcuts"]
    end
    
    PreferencesValues --> LocalStorage
    EditorTabsState --> LocalStorage
    
    LocalStorage --> ThemeName
    LocalStorage --> Language
    LocalStorage --> RecentProjects
    LocalStorage --> EditorState
    LocalStorage --> Shortcuts
    
    MainFrameState --> FileSystem
    MainFrameState --> CloudStorage
```

**Preferences System**

The [newIDE/app/src/MainFrame/Preferences/PreferencesContext.js:178-235]() defines `PreferencesValues` type with ~40 preferences:

- **UI Settings**: `themeName`, `language`, `eventsSheetZoomLevel`
- **Editor Behavior**: `backdropClickBehavior`, `autosaveOnPreview`, `use3DEditor`
- **Project History**: `recentProjectFiles`, `autoOpenMostRecentProject`
- **Per-Project State**: `editorStateByProject` stores open tabs for each project
- **Keyboard Shortcuts**: `userShortcutMap` overrides default shortcuts

**State Persistence**

The [newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js:44-300]() implements:

```javascript
const loadPreferencesFromLocalStorage = (): ?PreferencesValues => {
  const persistedState = localStorage.getItem('gd-preferences');
  if (!persistedState) return null;
  return JSON.parse(persistedState);
};

const persistPreferencesToLocalStorage = (values: PreferencesValues) => {
  localStorage.setItem('gd-preferences', JSON.stringify(values));
};
```

**Editor Tabs Persistence**

The [newIDE/app/src/MainFrame/EditorTabs/UseEditorTabsStateSaving.js]() saves which editors are open per project:

```javascript
type EditorTabsPersistedState = {
  editors: Array<{
    editorIdentifier: string,
    label: string,
    projectItemName: ?string,
    paneIdentifier: 'left' | 'center' | 'right'
  }>
};
```

When reopening a project, the IDE restores previously open scenes, event sheets, and extensions based on this state.

**Sources**: [newIDE/app/src/MainFrame/Preferences/PreferencesContext.js:178-235](), [newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js:44-300](), [newIDE/app/src/MainFrame/EditorTabs/UseEditorTabsStateSaving.js]()

---

## Memory Management and Object Lifecycle

WebAssembly objects require explicit memory management to prevent leaks:

**C++ Object Ownership**

- **`gd::Project`**: Owned by MainFrame state. Deleted when project closes ([newIDE/app/src/MainFrame/index.js:988-1008]()).
- **`gd::Layout`**: Owned by `gd::Project`. Automatically deleted with project.
- **`gd::Object`**: Owned by `gd::ObjectsContainer`. Deleted when container is destroyed.
- **Temporary Objects**: Created by IDE for operations, must be explicitly `.delete()`'d.

**Memory Leak Prevention**

The IDE follows these patterns:

1. **Never store C++ object references in React state** - only store `ptr` values or JavaScript data
2. **Use `currentProjectRef`** - stable reference to avoid stale closures ([newIDE/app/src/MainFrame/index.js:619]())
3. **Clean up temporary objects**: 
   ```javascript
   const tempContainer = new gd.ObjectsContainer();
   try {
     // Use tempContainer
   } finally {
     tempContainer.delete(); // Always clean up
   }
   ```
4. **Avoid keeping references to deleted objects** - clear selections when objects are removed

**Reference Invalidation**

When the project is closed or reloaded, all C++ object references become invalid. The IDE must:

- Clear `instancesSelection` in SceneEditor
- Clear `selection` in EventsSheet
- Clear `selectedObjectFolderOrObjectsWithContext` in ObjectsList
- Force remount of components holding C++ references

**Sources**: [newIDE/app/src/MainFrame/index.js:964-1028](), [newIDE/app/src/SceneEditor/index.js:627-639](), [GDevelop.js/types.d.ts:1-20]()

---

# Page: Core Engine

# Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/GDCore/Extensions/Builtin/WindowExtension.cpp
- Core/GDCore/IDE/Events/EventsPositionFinder.cpp
- Core/GDCore/IDE/Events/EventsPositionFinder.h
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
- newIDE/app/src/ProjectManager/ProjectPropertiesDialog.js
- newIDE/app/src/Utils/Serializer.js

</details>



The Core Engine is the foundational C++ library at the heart of GDevelop. It provides the essential data model and processing capabilities that power both the editor and the game runtime. This document explores the architecture, key components, and functionality of the Core Engine.

For information about the JavaScript game engine that runs the exported games, see [GDJS Runtime](#2.2).

## Architecture Overview

The Core Engine serves as the central component in GDevelop's architecture, providing the data structures and operations that both the editor and game engine rely upon.

```mermaid
graph TD
    subgraph "Core Architecture"
        CoreCPP["Core C++ Library"] --> GDevelopJS["GDevelop.js (WASM Bridge)"]
        CoreCPP --> GDJS["GDJS Runtime"]
        
        GDevelopJS --> IDE["IDE (React)"]
        
        subgraph "Project Structure"
            Project["Project"] --> Layouts["Layouts"]
            Project --> GlobalObjects["Global Objects"]
            Project --> Extensions["Extensions"]
            Project --> Resources["Resources Manager"]
            Project --> Variables["Global Variables"]
        end
    end
```

Sources: [newIDE/README.md:3-5](). [Core/GDevelop-Architecture-Overview.md:3-12](). [GDevelop.js/Bindings/Bindings.idl:37-757]().

The Core Engine is written in C++ and compiled to WebAssembly using Emscripten, which generates the JavaScript bindings that allow the web-based IDE to interact with it. This architecture enables GDevelop to maintain a powerful C++ core while providing a modern web-based interface.

## Project Data Model

At the center of the Core Engine is the `Project` class, which represents a complete GDevelop game project.

```mermaid
classDiagram
    class Project {
        +String name
        +String version
        +String packageName
        +String orientation
        +unsigned int windowWidth
        +unsigned int windowHeight
        +bool folderProject
        +VariablesContainer variables
        +ObjectsContainer objects
        +ResourcesManager resourcesManager
        +LoadingScreen loadingScreen
        +PlatformSpecificAssets platformSpecificAssets
        +AddPlatform(Platform)
        +GetLayout(String)
        +InsertNewLayout(String, size_t)
        +GetObjectsContainer()
        +GetVariables()
    }
    
    class Layout {
        +String name
        +ObjectsContainer objects
        +VariablesContainer variables
        +EventsList events
        +InitialInstancesContainer initialInstances
        +LayersContainer layers
    }
    
    class ObjectsContainer {
        +SourceType sourceType
        +InsertNewObject(Project, String, String, pos)
        +GetObject(String)
        +HasObjectNamed(String)
        +RemoveObject(String)
        +GetObjectsCount()
    }
    
    class Object {
        +String name
        +String type
        +ObjectConfiguration configuration
        +VariablesContainer variables
        +AddNewBehavior(Project, String, String)
        +GetBehavior(String)
        +HasBehaviorNamed(String)
    }
    
    class VariablesContainer {
        +SourceType sourceType
        +Has(String)
        +Get(String)
        +Insert(String, Variable, index)
        +Remove(String)
        +Rename(String, String)
        +Count()
    }
    
    Project "1" --> "many" Layout
    Project "1" --> "1" ObjectsContainer
    Project "1" --> "1" VariablesContainer
    Layout "1" --> "1" ObjectsContainer
    Layout "1" --> "1" VariablesContainer
    ObjectsContainer "1" --> "many" Object
```

Sources: [Core/GDCore/Project/Project.cpp:49-77](). [Core/GDCore/Project/Project.h:49-723](). [GDevelop.js/__tests__/Core.js:37-185]().

The Project class manages:
- Game metadata (name, version, author, etc.)
- Window and resolution settings
- Game orientation and scaling
- Layouts (scenes)
- Global objects and variables
- Resources
- Platform-specific assets
- Extensions

## Core Components

### Variable System

GDevelop's variable system is versatile, supporting multiple types and container structures:

```mermaid
graph TD
    subgraph "Variable Types and Containers"
        Variable["Variable"] --> Types["Types"]
        Types --> String["String"]
        Types --> Number["Number"]
        Types --> Boolean["Boolean"]
        Types --> Structure["Structure"]
        Types --> Array["Array"]
        
        Variable --> Containers["Variable Containers"]
        Containers --> Global["Global (Project)"]
        Containers --> Scene["Scene (Layout)"]
        Containers --> Object["Object"]
        Containers --> Behavior["Behavior"]
    end
```

Sources: [GDevelop.js/Bindings/Bindings.idl:234-317](). [GDevelop.js/types/gdvariable.js](). [GDevelop.js/__tests__/Core.js:260-320]().

Variables can be primitive (string, number, boolean) or structured (with child variables). They can exist at different scopes (global, scene, object) and support operations like getting/setting values, adding/removing children, and serialization.

### Objects and Behaviors

Objects are the core entities in a GDevelop game, and behaviors add reusable functionality to objects:

```mermaid
graph TD
    subgraph "Object System"
        Object["Object"] --> Config["ObjectConfiguration"]
        Object --> ObjVars["Variables"]
        Object --> Behaviors["Behaviors"]
        
        Behaviors --> BehaviorA["Behavior 1"]
        Behaviors --> BehaviorB["Behavior 2"]
        
        Config --> Properties["Properties"]
        Config --> Resources["Resources"]
        
        BehaviorA --> BProperties["Behavior Properties"]
    end
```

Sources: [Core/GDCore/Project/Project.cpp:147-165](). [GDevelop.js/Bindings/Bindings.idl:770-890](). [GDevelop.js/__tests__/Core.js:353-390]().

The Object class represents game objects with:
- Properties defined by their type
- Associated behaviors that add functionality
- Variables specific to the object
- Configuration that may vary by object type

## C++ to JavaScript Bindings

The Core Engine is made accessible to the JavaScript IDE through a binding process:

```mermaid
graph TD
    CoreCPP["C++ Core Classes"] --> Bindings["Bindings.idl"]
    Bindings --> Emscripten["Emscripten Compiler"]
    Emscripten --> WASM["WebAssembly Module"]
    Emscripten --> JSBindings["JavaScript Bindings"]
    WASM --> GDevelopJS["GDevelop.js"]
    JSBindings --> GDevelopJS
    GDevelopJS --> IDE["IDE"]
```

Sources: [GDevelop.js/Bindings/Bindings.idl:1-830](). [GDevelop.js/Wrapper.cpp:1-372](). [GDevelop.js/scripts/generate-types.js:1-79]().

The binding process:
1. Defines interfaces in `Bindings.idl` using Web IDL format
2. Uses Emscripten to compile the C++ code to WebAssembly
3. Generates JavaScript wrapper code for the C++ classes
4. Exposes the core functionality through the `GDevelop.js` module
5. Generates TypeScript definitions for IDE intellisense

## Project Operations

The Core Engine provides comprehensive operations for manipulating projects:

| Operation | Description | Methods |
|-----------|-------------|---------|
| Project Management | Create, load, and save projects | `new Project()`, `serializeTo()`, `unserializeFrom()` |
| Layout Management | Add, remove, and modify layouts | `insertNewLayout()`, `removeLayout()`, `getLayout()` |
| Object Management | Create, delete, and configure objects | `insertNewObject()`, `removeObject()`, `getObject()` |
| Behavior Management | Add and configure behaviors | `addNewBehavior()`, `removeBehavior()`, `getBehavior()` |
| Variable Management | Create and modify variables | `getVariables()`, `get()`, `set()`, `remove()` |
| Resource Management | Add and use resources | `getResourcesManager()`, `addResource()` |
| Extension Management | Use and configure extensions | `getExtensionProperties()`, `addPlatform()` |

Sources: [Core/GDCore/Project/Project.cpp:296-626](). [GDevelop.js/__tests__/Core.js:40-185](). [newIDE/app/src/ProjectManager/ProjectPropertiesDialog.js:124-198]().

## Refactoring System

The WholeProjectRefactorer provides utilities for safely updating projects after changes:

```mermaid
graph TD
    subgraph "Project Refactoring"
        Refactor["WholeProjectRefactorer"]
        
        Refactor --> Variables["Variable Changes"]
        Variables --> RenameVar["RenameVariable"]
        Variables --> DeleteVar["DeleteVariable"]
        Variables --> ChangeType["ChangeVariableType"]
        
        Refactor --> Objects["Object Changes"]
        Objects --> RenameObj["RenameObject"]
        Objects --> DeleteObj["DeleteObject"]
        
        Refactor --> Behaviors["Behavior Changes"]
        Behaviors --> RenameBehavior["RenameBehavior"]
        Behaviors --> UpdateBehavior["UpdateBehaviorProperties"]
        
        Refactor --> Functions["Function Changes"]
        Functions --> RenameFunction["RenameFunction"]
        Functions --> RenameParameter["RenameParameter"]
    end
```

Sources: [Core/GDCore/IDE/WholeProjectRefactorer.h:72-963](). [Core/GDCore/IDE/WholeProjectRefactorer.cpp:60-175](). [Core/tests/WholeProjectRefactorer.cpp:40-190]().

The refactoring system ensures that:
- References to renamed entities are updated throughout the project
- Deleted entities are safely removed with appropriate cleanup
- Type changes are properly propagated
- Renamings at different scopes (global, scene, object) are handled correctly

## Runtime Integration

The Core Engine is designed to work seamlessly with the GDJS runtime:

```mermaid
sequenceDiagram
    participant Project as Project
    participant Exporter as Exporter
    participant RuntimeGame as RuntimeGame
    participant SceneStack as SceneStack
    
    Project->>Exporter: Export project data
    Exporter->>RuntimeGame: Create game with project data
    RuntimeGame->>RuntimeGame: Load resources
    RuntimeGame->>SceneStack: Create and push first scene
    RuntimeGame->>RuntimeGame: Start game loop
    loop Game Loop
        RuntimeGame->>SceneStack: Step current scene
        SceneStack->>SceneStack: Update and render
    end
```

Sources: [GDJS/Runtime/index.html:37-52](). [GDJS/tests/tests/scenestack.js:45-63]().

The Core Engine:
1. Defines the project structure that the runtime will use
2. Provides an export mechanism to convert the project to a format the runtime can use
3. Maintains compatibility between the editor and runtime representations of the project
4. Ensures that changes made in the editor are properly reflected in the running game

## Platform and Extensions

The Core Engine supports multiple platforms through a flexible extension system:

```mermaid
graph TD
    subgraph "Platform and Extensions"
        Core["Core Engine"]
        Core --> Platform["Platform"]
        Platform --> Extensions["Extensions"]
        
        Extensions --> Objects["Object Types"]
        Extensions --> Behaviors["Behavior Types"]
        Extensions --> Actions["Actions"]
        Extensions --> Conditions["Conditions"]
        Extensions --> Expressions["Expressions"]
        
        Platform --> PlatformSpecific["Platform-Specific Features"]
    end
```

Sources: [GDevelop.js/Bindings/Bindings.idl:197-225](). [Core/GDCore/Extensions/Builtin/WindowExtension.cpp:12-29](). [GDJS/GDJS/Extensions/Builtin/WindowExtension.cpp:13-14]().

The platform system:
- Allows GDevelop to target different platforms (web, mobile, desktop)
- Provides extension points for adding new functionality
- Enables the creation of custom object types, behaviors, actions, conditions, and expressions
- Manages platform-specific assets and configurations

## Resource Management

The Core Engine manages all resources used in a GDevelop project:

| Resource Type | Description | Usage |
|---------------|-------------|-------|
| Images | Sprite textures, backgrounds, UI elements | Objects, backgrounds, UI |
| Audio | Sound effects and music | Game audio |
| Fonts | Text rendering | Text objects, UI |
| Videos | Video playback | Video objects |
| JSON | Data files | Custom data storage |
| Tiled Map | Tilemap layouts | Tilemap objects |
| Spine | Spine animations | Spine objects |
| 3D Models | 3D mesh data | 3D objects |

Sources: [Core/GDCore/Project/Project.h:592-603](). [newIDE/app/src/ProjectManager/ProjectPropertiesDialog.js:180-198]().

The resource management system:
- Tracks all resources used in the project
- Handles loading and unloading of resources
- Manages resource dependencies
- Supports different resource types for various object types

## Conclusion

The Core Engine is the foundation of GDevelop, providing the data model and operations needed by both the editor and runtime. Its C++ implementation compiled to WebAssembly offers a powerful and flexible framework for game development, enabling the creation of complex games through a user-friendly interface.

The combination of a robust project model, flexible variable system, comprehensive object and behavior framework, and seamless integration with the runtime makes the Core Engine a powerful tool for game development.

---

# Page: Project Data Model

# Project Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/GDCore/IDE/Events/EventsPositionFinder.cpp
- Core/GDCore/IDE/Events/EventsPositionFinder.h
- Core/GDCore/IDE/WholeProjectRefactorer.cpp
- Core/GDCore/IDE/WholeProjectRefactorer.h
- Core/GDCore/Project/Project.cpp
- Core/GDCore/Project/Project.h
- Core/tests/WholeProjectRefactorer.cpp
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
- newIDE/app/src/ProjectManager/ProjectPropertiesDialog.js
- newIDE/app/src/Utils/Serializer.js

</details>



The Project Data Model forms the foundation of every game created with GDevelop. It defines the structure of all the elements that make up a game project, including scenes, objects, events, resources, and configuration settings. This document describes the core data structures and their relationships that constitute a project in GDevelop.

## Overview

In GDevelop, a project is represented by the `Project` class, which serves as the container for all game elements. Understanding this data model is essential for developers working with the GDevelop codebase or creating tools that interact with GDevelop projects.

```mermaid
classDiagram
    class Project {
        -name: String
        -description: String
        -author: String
        -version: String
        -packageName: String
        -orientation: String
        -projectUuid: String
        -windowWidth: int
        -windowHeight: int
        -adaptGameResolutionAtRuntime: bool
        +GetName(): String
        +SetName(String): void
        +GetLayout(String): Layout
        +InsertNewLayout(String, int): Layout
        +GetObjects(): ObjectsContainer
        +GetVariables(): VariablesContainer
        +GetResourcesManager(): ResourcesManager
    }
    
    class Layout {
        -name: String
        -events: EventsList
        -objects: ObjectsContainer
        -variables: VariablesContainer
        -layers: LayersContainer
        -initialInstances: InitialInstancesContainer
    }
    
    class ObjectsContainer {
        -objects: List~Object~
        -rootFolder: ObjectFolderOrObject
        -objectsGroups: ObjectGroupsContainer
        +InsertNewObject(Project, String, String, int): Object
        +GetObject(String): Object
        +HasObjectNamed(String): bool
    }
    
    class VariablesContainer {
        -variables: Map~String, Variable~
        -sourceType: SourceType
        +Get(String): Variable
        +Has(String): bool
        +Count(): int
    }
    
    class ResourcesManager {
        -resources: Map~String, Resource~
        +AddResource(Resource): void
        +GetResource(String): Resource
    }
    
    Project "1" --> "*" Layout
    Project "1" --> "1" ResourcesManager
    Project "1" --> "1" VariablesContainer: "Global Variables"
    Project "1" --> "1" ObjectsContainer: "Global Objects"
    Layout "1" --> "1" EventsList
    Layout "1" --> "1" ObjectsContainer: "Scene Objects"
    Layout "1" --> "1" VariablesContainer: "Scene Variables" 
    Layout "1" --> "1" LayersContainer
    Layout "1" --> "1" InitialInstancesContainer
```

Sources:
- [Core/GDCore/Project/Project.h:50-758]()
- [Core/GDCore/Project/Project.cpp:49-77]()
- [GDevelop.js/Bindings/Bindings.idl:540-666]()

## Project Properties

The `Project` class contains numerous properties that define both metadata about the game and runtime configuration settings.

### Metadata Properties

These properties describe the project itself:

| Property | Description | Method |
|----------|-------------|--------|
| Name | The name of the project | `GetName()`, `SetName(String)` |
| Description | Project description | `GetDescription()`, `SetDescription(String)` |
| Author | Project creator | `GetAuthor()`, `SetAuthor(String)` |
| Version | Version number (often in X.Y.Z format) | `GetVersion()`, `SetVersion(String)` |
| Package Name | Used for mobile packaging (e.g., "com.example.gamename") | `GetPackageName()`, `SetPackageName(String)` |
| Orientation | Screen orientation ("landscape", "portrait") | `GetOrientation()`, `SetOrientation(String)` |
| Project UUID | Unique identifier for the project | `GetProjectUuid()`, `SetProjectUuid(String)` |

### Game Configuration Properties

These properties define how the game runs:

| Property | Description | Method |
|----------|-------------|--------|
| Game Resolution | Default width and height of game window | `GetGameResolutionWidth()`, `GetGameResolutionHeight()`, `SetGameResolutionSize(int, int)` |
| Adaptive Resolution | Whether to adapt the game resolution at runtime | `GetAdaptGameResolutionAtRuntime()`, `SetAdaptGameResolutionAtRuntime(bool)` |
| Scale Mode | How to scale the game ("linear", "nearest") | `GetScaleMode()`, `SetScaleMode(String)` |
| Pixels Rounding | Whether to round pixel positions | `GetPixelsRounding()`, `SetPixelsRounding(bool)` |
| FPS Limits | Min and max frames per second | `GetMinimumFPS()`, `SetMinimumFPS(int)`, `GetMaximumFPS()`, `SetMaximumFPS(int)` |

Sources:
- [Core/GDCore/Project/Project.h:60-457]()
- [newIDE/app/src/ProjectManager/ProjectPropertiesDialog.js:85-121]()

## Core Components

### Project Structure

The following diagram illustrates the main components and their hierarchy within a GDevelop project:

```mermaid
graph TD
    subgraph "Project"
        metadata["Project Metadata"]
        config["Game Configuration"]
        globalObj["Global Objects Container"]
        globalVar["Global Variables Container"]
        resourcesMgr["Resources Manager"]
        layouts["Layouts/Scenes"]
        extEvents["External Events"]
        extLayouts["External Layouts"]
        extFunctions["Events Functions Extensions"]
        platAssets["Platform Specific Assets"]
        loading["Loading Screen"]
    end
    
    layouts --> layout1["Layout 1"]
    layouts --> layout2["Layout 2"]
    
    layout1 --> l1Events["Events"]
    layout1 --> l1Objects["Objects Container"]
    layout1 --> l1Variables["Variables Container"]
    layout1 --> l1Layers["Layers"]
    layout1 --> l1Instances["Initial Instances"]
    
    l1Objects --> l1Obj1["Object 1"]
    l1Objects --> l1Obj2["Object 2"]
    
    l1Obj1 --> l1Obj1Config["Configuration"]
    l1Obj1 --> l1Obj1Vars["Variables"]
    l1Obj1 --> l1Obj1Behaviors["Behaviors"]
    
    globalObj --> gObj1["Global Object 1"]
    globalObj --> gObj2["Global Object 2"]
    
    globalVar --> gVar1["Global Variable 1"]
    globalVar --> gVar2["Global Variable 2"]
    
    resourcesMgr --> res1["Resource 1"]
    resourcesMgr --> res2["Resource 2"]
    
    extFunctions --> ext1["Extension 1"]
    ext1 --> ext1Behav["Behaviors"]
    ext1 --> ext1Obj["Objects"]
    ext1 --> ext1Func["Functions"]
```

Sources:
- [Core/GDCore/Project/Project.h:50-758]()
- [Core/GDCore/Project/Project.cpp:299-348]()

### Layouts (Scenes)

Layouts represent the scenes or levels in a game. The `Project` class maintains a collection of layouts that can be accessed, added, and removed.

```mermaid
classDiagram
    class Project {
        +GetLayout(String): Layout
        +GetLayoutAt(int): Layout
        +InsertNewLayout(String, int): Layout
        +RemoveLayout(String): void
        +GetLayoutsCount(): int
        +HasLayoutNamed(String): bool
    }
    
    class Layout {
        -name: String
        -events: EventsList
        -objects: ObjectsContainer
        -variables: VariablesContainer
        -layers: LayersContainer
        -initialInstances: InitialInstancesContainer
        +GetName(): String
        +SetName(String): void
        +GetEvents(): EventsList
        +GetObjects(): ObjectsContainer
        +GetVariables(): VariablesContainer
    }
    
    Project "1" --> "*" Layout
```

Key operations:
- Adding a layout: `Project::InsertNewLayout(name, position)`
- Removing a layout: `Project::RemoveLayout(name)`
- Getting a layout: `Project::GetLayout(name)` or `Project::GetLayoutAt(index)`
- Checking if a layout exists: `Project::HasLayoutNamed(name)`

Sources:
- [Core/GDCore/Project/Project.cpp:299-348]()
- [GDevelop.js/__tests__/Core.js:187-204]()

### Objects and Object Containers

Objects are the entities that exist within a game. They are organized in containers that can either be global (project level) or scene-specific (layout level).

```mermaid
classDiagram
    class ObjectsContainer {
        -objects: Map~String, Object~
        -rootFolder: ObjectFolderOrObject
        -sourceType: SourceType
        +InsertNewObject(Project, String, String, int): Object
        +GetObject(String): Object
        +HasObjectNamed(String): bool
        +GetObjectsCount(): int
        +GetRootFolder(): ObjectFolderOrObject
    }
    
    class Object {
        -name: String
        -type: String
        -configuration: ObjectConfiguration
        -variables: VariablesContainer
        -behaviors: Map~String, Behavior~
        -effects: EffectsContainer
        +GetName(): String
        +SetName(String): void
        +GetType(): String
        +GetConfiguration(): ObjectConfiguration
        +GetVariables(): VariablesContainer
        +AddNewBehavior(Project, String, String): Behavior
    }
    
    class ObjectFolderOrObject {
        -isFolder: bool
        -folderName: String
        -object: Object
        -children: List~ObjectFolderOrObject~
        +IsFolder(): bool
        +GetFolderName(): String
        +GetObject(): Object
        +GetChildrenCount(): int
        +GetChildAt(int): ObjectFolderOrObject
    }
    
    ObjectsContainer "1" --> "1" ObjectFolderOrObject: "Root Folder"
    ObjectFolderOrObject "1" --> "*" ObjectFolderOrObject: "Children"
    ObjectFolderOrObject --> "0..1" Object: "If not a folder"
```

Key operations:
- Adding an object: `ObjectsContainer::InsertNewObject(project, type, name, position)`
- Getting an object: `ObjectsContainer::GetObject(name)`
- Checking if an object exists: `ObjectsContainer::HasObjectNamed(name)`

Sources:
- [Core/GDCore/Project/Project.h:656]()
- [GDevelop.js/Bindings/Bindings.idl:483-538]()
- [GDevelop.js/__tests__/Core.js:218-232]()

### Variables and Variable Containers

Variables store data in a game. They can be global (project level), scene-specific (layout level), or object-specific.

```mermaid
classDiagram
    class VariablesContainer {
        -variables: Map~String, Variable~
        -sourceType: SourceType
        +Get(String): Variable
        +Has(String): bool
        +Count(): int
        +Insert(String, Variable, int): Variable
        +InsertNew(String, int): Variable
        +Remove(String): void
    }
    
    class Variable {
        -type: Variable_Type
        -stringValue: String
        -numberValue: float
        -booleanValue: bool
        -children: Map~String, Variable~
        -array: List~Variable~
        +GetType(): Variable_Type
        +SetString(String): void
        +GetString(): String
        +SetValue(float): void
        +GetValue(): float
        +SetBool(bool): void
        +GetBool(): bool
        +HasChild(String): bool
        +GetChild(String): Variable
    }
    
    enum Variable_Type {
        Unknown
        MixedTypes
        String
        Number
        Boolean
        Structure
        Array
    }
    
    VariablesContainer "1" --> "*" Variable
    Variable --> Variable_Type
```

Variables in GDevelop can be of different types:
- Primitive: String, Number, Boolean
- Structured: Structure (key-value pairs), Array (indexed list)

Key operations:
- Adding a variable: `VariablesContainer::InsertNew(name, position)`
- Getting a variable: `VariablesContainer::Get(name)`
- Checking if a variable exists: `VariablesContainer::Has(name)`
- Setting variable values: `Variable::SetString()`, `Variable::SetValue()`, `Variable::SetBool()`

Sources:
- [GDevelop.js/Bindings/Bindings.idl:234-338]()
- [GDevelop.js/Bindings/Bindings.idl:339-366]()

### Resources

Resources are the assets used in a game, such as images, audio files, fonts, etc. They are managed by the `ResourcesManager`.

```mermaid
classDiagram
    class ResourcesManager {
        -resources: Map~String, Resource~
        +AddResource(Resource): void
        +GetResource(String): Resource
        +HasResource(String): bool
        +RemoveResource(String): void
        +GetAllResourceNames(): VectorString
    }
    
    class Resource {
        -name: String
        -kind: String
        -metadata: Object
        +GetName(): String
        +SetName(String): void
        +GetKind(): String
    }
    
    class ImageResource {
        -file: String
        -smoothed: bool
        -alwaysLoaded: bool
        +GetFile(): String
        +SetFile(String): void
    }
    
    class AudioResource {
        -file: String
        +GetFile(): String
        +SetFile(String): void
    }
    
    ResourcesManager "1" --> "*" Resource
    Resource <|-- ImageResource
    Resource <|-- AudioResource
```

Resources in GDevelop include:
- Images
- Audio files
- Fonts
- Videos
- JSON data
- Specialized resources (3D models, spines, etc.)

Sources:
- [GDevelop.js/Bindings/Bindings.idl:114-127]()

### Events Functions Extensions

Events Functions Extensions allow for creating custom functionality using events. They can define custom behaviors, objects, and functions.

```mermaid
classDiagram
    class Project {
        +GetEventsFunctionsExtension(String): EventsFunctionsExtension
        +InsertNewEventsFunctionsExtension(String, int): EventsFunctionsExtension
        +RemoveEventsFunctionsExtension(String): void
    }
    
    class EventsFunctionsExtension {
        -name: String
        -eventsFunctions: List~EventsFunction~
        -eventsBasedBehaviors: List~EventsBasedBehavior~
        -eventsBasedObjects: List~EventsBasedObject~
        +GetName(): String
        +SetName(String): void
        +GetEventsFunctions(): EventsFunctionsContainer
        +GetEventsBasedBehaviors(): EventsBasedBehaviorsList
        +GetEventsBasedObjects(): EventsBasedObjectsList
    }
    
    class EventsFunction {
        -name: String
        -fullName: String
        -description: String
        -functionType: FunctionType
        -parameters: ParameterMetadataContainer
        -events: EventsList
        +GetName(): String
        +SetName(String): void
        +GetEvents(): EventsList
    }
    
    class EventsBasedBehavior {
        -name: String
        -description: String
        -objectType: String
        -eventsFunctions: EventsFunctionsContainer
        -propertyDescriptors: PropertiesContainer
        +GetName(): String
        +SetName(String): void
        +GetEventsFunctions(): EventsFunctionsContainer
    }
    
    class EventsBasedObject {
        -name: String
        -description: String
        -eventsFunctions: EventsFunctionsContainer
        -propertyDescriptors: PropertiesContainer
        +GetName(): String
        +SetName(String): void
        +GetEventsFunctions(): EventsFunctionsContainer
    }
    
    Project "1" --> "*" EventsFunctionsExtension
    EventsFunctionsExtension "1" --> "*" EventsFunction
    EventsFunctionsExtension "1" --> "*" EventsBasedBehavior
    EventsFunctionsExtension "1" --> "*" EventsBasedObject
```

Sources:
- [Core/GDCore/Project/Project.cpp:578-667]()
- [Core/GDCore/IDE/WholeProjectRefactorer.cpp:122-140]()

## Serialization

The Project Data Model uses a serialization system to save projects to disk and load them back. This is handled through the `SerializerElement` interface.

```mermaid
graph TD
    subgraph "Serialization Process"
        Project["Project"] --> Serialize["Project.serializeTo()"]
        Serialize --> Element["SerializerElement"]
        Element --> JSON["JSON Format"]
        JSON --> File["Project File"]
        
        File --> Load["Load Project"]
        Load --> DeserializeElement["SerializerElement"]
        DeserializeElement --> Deserialize["Project.unserializeFrom()"]
        Deserialize --> LoadedProject["Loaded Project"]
    end
```

The serialization/deserialization process involves:

1. Converting the Project object and all its components to a SerializerElement tree
2. Writing that tree to a file (usually JSON)
3. Reading the file back into a SerializerElement tree
4. Constructing a Project object from that tree

Key methods:
- `Project::SerializeTo(SerializerElement& element)`
- `Project::UnserializeFrom(const SerializerElement& element)`

Sources:
- [Core/GDCore/Project/Project.cpp:669-687]()
- [GDevelop.js/Bindings/Bindings.idl:659-660]()

## Project Management in the IDE

The GDevelop IDE interacts with the Project Data Model through JavaScript bindings. The IDE's Project Manager and other components like the Scene Editor and Events Editor use these bindings to modify the project.

```mermaid
graph TD
    subgraph "IDE Components"
        ProjectManager["Project Manager"] --> ProjectProperties["Project Properties Dialog"]
        ProjectManager --> SceneManager["Scene Manager"]
        ProjectManager --> ResourcesPanel["Resources Panel"]
        
        ProjectProperties --> EditMetadata["Edit Metadata"]
        ProjectProperties --> EditConfig["Edit Game Configuration"]
        
        SceneManager --> SceneEditor["Scene Editor"]
        SceneManager --> EventsEditor["Events Editor"]
        
        SceneEditor --> ManageObjects["Manage Objects"]
        SceneEditor --> ManageInstances["Manage Instances"]
        SceneEditor --> ManageLayers["Manage Layers"]
        
        EventsEditor --> EditEvents["Edit Events"]
        EventsEditor --> TestLogic["Test Logic"]
        
        ResourcesPanel --> ManageResources["Manage Resources"]
    end
    
    subgraph "Project Data Model"
        ProjectData["Project"]
        Layouts["Layouts"]
        Objects["Objects"]
        Variables["Variables"]
        Resources["Resources"]
        Events["Events"]
    end
    
    EditMetadata --> ProjectData
    EditConfig --> ProjectData
    SceneManager --> Layouts
    ManageObjects --> Objects
    ManageLayers --> Layouts
    EditEvents --> Events
    ManageResources --> Resources
```

Sources:
- [newIDE/app/src/ProjectManager/ProjectPropertiesDialog.js:206-356]()

## Conclusion

The Project Data Model forms the foundation of GDevelop's game creation capabilities. It provides a structured way to define and organize all the elements that make up a game, from scenes and objects to resources and events. Understanding this model is essential for developers working with GDevelop at a code level or creating tools that interact with GDevelop projects.

Key concepts to remember:
- The `Project` class is the root container for all game elements
- Layouts (scenes) contain objects, events, variables, and initial instances
- Objects can be global or scene-specific and can have behaviors
- Variables can be global, scene-specific, or object-specific
- Resources are managed by the ResourcesManager
- The entire model can be serialized to save/load projects

For more detailed information on specific components, see related pages such as [Core Engine](#2), [GDJS Runtime](#2.2), and [Events Sheet](#3.3).

---

# Page: GDJS Runtime

# GDJS Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/GDCore/Extensions/Builtin/WindowExtension.cpp
- GDJS/GDJS/Extensions/Builtin/ExternalLayoutsExtension.cpp
- GDJS/GDJS/Extensions/Builtin/WindowExtension.cpp
- GDJS/Runtime/index.html
- GDJS/tests/tests-utils/assets/64x64.jpg
- GDJS/tests/tests/scenestack.js
- newIDE/app/src/Debugger/Profiler/MeasuresTable.js

</details>



The GDJS (GDevelop JavaScript) Runtime is the engine that powers all games exported from GDevelop to HTML5/JavaScript platforms. It handles game initialization, asset loading, rendering, input management, physics, scene management, and execution of the game logic.

This document describes the architecture and core components of the GDJS Runtime. For information about how games are exported to the runtime, see [C++ to JavaScript Bindings](#2.3).

## Overview

The GDJS Runtime is a JavaScript-based game engine that executes games created with GDevelop. It uses PIXI.js as its primary renderer, with optional THREE.js integration for 3D functionality. The runtime loads the game's data (scenes, objects, behaviors, etc.) and executes the game logic that was originally defined in the GDevelop editor's events system.

```mermaid
graph TD
    subgraph "GDJS Runtime Core"
        RuntimeGame["RuntimeGame"] --> SceneStack["SceneStack"]
        RuntimeGame --> ResourceLoader["ResourceLoader"]
        RuntimeGame --> RuntimeGameRenderer["RuntimeGameRenderer"]
        RuntimeGame --> InputManager["InputManager"]
        RuntimeGame --> VariablesContainer["VariablesContainer"]
        RuntimeGame --> EffectsManager["EffectsManager"]
    end
    
    subgraph "Game Execution"
        SceneStack --> RuntimeScene["RuntimeScene"]
        RuntimeScene --> InstancesContainer["RuntimeInstanceContainer"]
        RuntimeScene --> BehaviorsManager["BehaviorsManager"]
        RuntimeScene --> TimerManager["TimerManager"]
        RuntimeScene --> Layer["RuntimeLayer"]
        RuntimeScene --> EventsExecutor["Events Executor"]
    end
    
    subgraph "Rendering"
        RuntimeGameRenderer --> Canvas["HTML Canvas"]
        RuntimeGameRenderer --> DOMContainer["DOM Elements Container"]
        RuntimeGameRenderer --> PixiRenderer["PIXI.js Renderer"]
        RuntimeGameRenderer --> ThreeRenderer["THREE.js Renderer (optional)"]
    end
    
    subgraph "Resource Management"
        ResourceLoader --> ImageManager["PixiImageManager"]
        ResourceLoader --> SoundManager["HowlerSoundManager"]
        ResourceLoader --> FontManager["FontFaceObserverFontManager"]
        ResourceLoader --> JsonManager["JsonManager"]
        ResourceLoader --> Model3DManager["Model3DManager"]
    end
```

Sources: [GDJS/Runtime/runtimegame.ts:128-297](), [GDJS/Runtime/pixi-renderers/runtimegame-pixi-renderer.ts:19-145]()

## Initialization Flow

When a GDevelop game starts in a browser, the following sequence occurs:

```mermaid
sequenceDiagram
    participant HTML as index.html
    participant Game as RuntimeGame
    participant Renderer as RuntimeGameRenderer
    participant Resources as ResourceLoader
    participant SceneStack as SceneStack
    
    HTML->>Game: new RuntimeGame(projectData)
    activate Game
    Game->>Renderer: new RuntimeGameRenderer(game)
    activate Renderer
    Game->>Resources: new ResourceLoader(...)
    activate Resources
    Game->>SceneStack: new SceneStack(game)
    activate SceneStack
    
    HTML->>Renderer: createStandardCanvas(document.body)
    Renderer->>Renderer: initializeRenderers(canvas)
    Renderer->>Renderer: initializeCanvas(canvas)
    
    HTML->>Renderer: bindStandardEvents(inputManager, window, document)
    
    HTML->>Game: loadAllAssets(callback)
    Game->>Resources: loadAllResources(callback)
    Resources-->>Game: onAllResourcesLoaded
    
    HTML->>Game: startGameLoop()
    Game->>SceneStack: push(firstSceneName)
    SceneStack->>SceneStack: _loadSceneAndResources(sceneName)
    
    loop Game Loop
        Game->>Game: _renderAndStep()
        Game->>SceneStack: step(elapsedTime)
        SceneStack->>SceneStack: _renderAndStep(elapsedTime)
    end
    
    deactivate SceneStack
    deactivate Resources
    deactivate Renderer
    deactivate Game
```

Sources: [GDJS/Runtime/index.html:35-52](), [GDJS/Runtime/runtimegame.ts:906-999]()

## Core Components

### RuntimeGame

The `RuntimeGame` class is the central component of the GDJS Runtime. It represents the game being played and manages all other components.

Key responsibilities:
- Initializing the game with project data
- Managing game resources via ResourceLoader
- Managing the stack of scenes via SceneStack
- Handling input via InputManager
- Managing global variables
- Controlling the game loop

```javascript
// Example: Creating a RuntimeGame instance
const game = new gdjs.RuntimeGame(gdjs.projectData, {
    forceFullscreen: false,
    isPreview: true
});
```

Sources: [GDJS/Runtime/runtimegame.ts:128-269]()

### RuntimeGameRenderer

The `RuntimeGameRenderer` manages the rendering of the game, creating and managing the canvas and setting up the renderers (PIXI.js and optionally THREE.js).

Key responsibilities:
- Creating/managing the game canvas
- Setting up PIXI.js and THREE.js renderers
- Handling window resize events
- Managing fullscreen mode
- Creating a container for DOM elements to overlay the game

```javascript
// Example: Creating and initializing the renderer
game.getRenderer().createStandardCanvas(document.body);
game.getRenderer().bindStandardEvents(game.getInputManager(), window, document);
```

Sources: [GDJS/Runtime/pixi-renderers/runtimegame-pixi-renderer.ts:19-145](), [GDJS/Runtime/pixi-renderers/runtimegame-pixi-renderer.ts:72-212]()

### SceneStack

The `SceneStack` manages the scenes of the game. It allows pushing, popping, and replacing scenes.

Key responsibilities:
- Loading scenes and their resources
- Managing the stack of scenes
- Executing scene steps
- Handling scene transitions

```javascript
// Example: Pushing a scene onto the stack
game.getSceneStack().push('MyScene');
```

Sources: [GDJS/tests/tests/scenestack.js:8-147]()

### ResourceLoader

The `ResourceLoader` is responsible for loading and managing all game resources.

Key responsibilities:
- Loading images, sounds, fonts, JSON files, and 3D models
- Managing resource caching
- Providing access to resource managers (ImageManager, SoundManager, etc.)

```javascript
// Example: Loading all game resources
game.loadAllAssets(function() {
    game.startGameLoop();
});
```

Sources: [GDJS/Runtime/runtimegame.ts:226-231]()

## Game Execution Model

### Game Loop

The game loop is the core of the runtime execution. It handles rendering and updating the game state.

```mermaid
graph TD
    StartLoop["startGameLoop()"] --> RequestAnimationFrame["requestAnimationFrame"]
    RequestAnimationFrame --> RenderAndStep["_renderAndStep()"]
    RenderAndStep --> CalculateElapsedTime["Calculate elapsed time"]
    CalculateElapsedTime --> LimitFPS["Limit FPS if needed"]
    LimitFPS --> StepScenes["SceneStack.step(elapsedTime)"]
    StepScenes --> UpdateDebugger["Update debugger if active"]
    UpdateDebugger --> RequestAnimationFrame
```

Sources: [GDJS/Runtime/runtimegame.ts:906-999]()

### Scene Execution

When a scene is executing, it:
1. Updates all objects and their behaviors
2. Executes the events for the scene
3. Renders the scene using the appropriate renderer

```mermaid
graph TD
    SceneStep["scene.renderAndStep()"] --> UpdateTime["Update scene time"]
    UpdateTime --> ProcessInput["Process input"]
    ProcessInput --> UpdateObjects["Update objects and behaviors"]
    UpdateObjects --> ExecuteEvents["Execute events code"]
    ExecuteEvents --> RenderScene["Render scene with PIXI/THREE"]
```

Sources: [GDJS/tests/tests/scenestack.js:45-147]()

## Runtime Objects and Behaviors System

Objects in GDevelop games are represented at runtime by instances of various RuntimeObject classes.

```mermaid
graph TD
    RuntimeObject["RuntimeObject"] --> SpriteRuntimeObject["SpriteRuntimeObject"]
    RuntimeObject --> TextRuntimeObject["TextRuntimeObject"]
    RuntimeObject --> CustomRuntimeObject["CustomRuntimeObject"]
    RuntimeObject --> Other["Other object types..."]
    
    RuntimeObject --> Behaviors["RuntimeBehavior"]
    Behaviors --> PhysicsBehavior["PhysicsBehavior"]
    Behaviors --> PlatformerBehavior["PlatformerBehavior"]
    Behaviors --> Other2["Other behaviors..."]
```

Sources: [GDJS/Runtime/runtimegame.ts:222-224]()

## Rendering System

The GDJS Runtime uses PIXI.js as its primary renderer, with optional THREE.js support for 3D functionality.

```mermaid
graph TD
    RuntimeGameRenderer["RuntimeGameRenderer"] --> Canvas["HTML Canvas"]
    RuntimeGameRenderer --> PixiRenderer["PIXI.js Renderer"]
    RuntimeGameRenderer --> ThreeRenderer["THREE.js Renderer (optional)"]
    
    RuntimeGameRenderer --> ObjectRenderers["Object Renderers"]
    ObjectRenderers --> SpriteRenderer["SpriteRuntimeObjectRenderer"]
    ObjectRenderers --> TextRenderer["TextRuntimeObjectRenderer"]
    ObjectRenderers --> Other["Other object renderers..."]
    
    RuntimeGameRenderer --> EffectsManager["Effects Manager"]
    EffectsManager --> PixiFilters["PIXI Filters"]
    EffectsManager --> CustomShaders["Custom Shaders"]
```

The renderer handles:
- Creating and managing the canvas
- Setting up PIXI.js and THREE.js renderers
- Handling window resizing
- Managing fullscreen mode
- Coordinating object renderers

Sources: [GDJS/Runtime/pixi-renderers/runtimegame-pixi-renderer.ts:19-212]()

## Input Management

The `InputManager` class handles all user input, including keyboard, mouse, and touch events.

```mermaid
graph TD
    InputManager["InputManager"] --> EventListeners["Event Listeners"]
    EventListeners --> KeyboardEvents["Keyboard Events"]
    EventListeners --> MouseEvents["Mouse Events"]
    EventListeners --> TouchEvents["Touch Events"]
    
    InputManager --> InputState["Input State Storage"]
    InputState --> KeysPressed["Keys Pressed"]
    InputState --> MousePosition["Mouse Position"]
    InputState --> TouchPositions["Touch Positions"]
```

Sources: [GDJS/Runtime/pixi-renderers/runtimegame-pixi-renderer.ts:566-842]()

## Resource Management

Resources in GDJS are managed by specialized managers for different types of resources.

| Resource Type | Manager Class | Description |
|---------------|--------------|-------------|
| Images | PixiImageManager | Loads and manages textures using PIXI.js |
| Sounds | HowlerSoundManager | Loads and plays sounds using Howler.js |
| Fonts | FontFaceObserverFontManager | Loads and manages fonts |
| JSON | JsonManager | Loads and parses JSON data |
| 3D Models | Model3DManager | Loads and manages 3D models |

Sources: [GDJS/Runtime/runtimegame.ts:226-231]()

## Deployment and Export

The GDJS Runtime is deployed as part of the game export process. When exporting a game:

1. The game project data is serialized to JavaScript
2. The events are compiled to JavaScript code
3. The GDJS Runtime files are copied to the export folder
4. Resources are copied to the export folder
5. An index.html file is created that loads the runtime and the game

```mermaid
graph TD
    Export["Export Process"] --> ProjectData["Serialize Project Data"]
    Export --> CompileEvents["Compile Events to JS"]
    Export --> CopyRuntime["Copy GDJS Runtime"]
    Export --> CopyResources["Copy Resources"]
    Export --> CreateHTML["Create index.html"]
    
    ProjectData --> data.js["data.js"]
    CompileEvents --> code.js["code files"]
    CopyRuntime --> RuntimeFiles["Runtime JS Files"]
    CopyResources --> ResourceFiles["Resource Files"]
    
    data.js --> index.html["index.html"]
    code.js --> index.html
    RuntimeFiles --> index.html
```

Sources: [GDJS/GDJS/IDE/ExporterHelper.cpp:100-358](), [GDJS/GDJS/IDE/Exporter.cpp:47-216]()

## Preview System

GDevelop provides a preview system that allows developers to test their games during development. The preview system:

1. Exports the game to a temporary directory
2. Opens a browser window pointing to the exported game
3. Optionally sets up a debugging connection

For development in the GDevelop IDE, the preview system also supports:
- Hot reloading of code changes
- Debugging via WebSocket connection
- Network preview for testing on other devices

Sources: [GDJS/GDJS/IDE/ExporterHelper.cpp:106-335](), [newIDE/app/src/ExportAndShare/BrowserExporters/BrowserS3PreviewLauncher/index.js:102-224]()

## RuntimeGame Options

When creating a `RuntimeGame` instance, various options can be provided to customize behavior:

| Option | Description |
|--------|-------------|
| forceFullscreen | Forces the game to be displayed in fullscreen |
| isPreview | Indicates the game is running in preview mode |
| websocketDebuggerServerAddress | Address for WebSocket debugger connection |
| electronRemoteRequirePath | Path for Electron remote module |
| gdevelopResourceToken | Token for accessing cloud resources |
| environment | "dev" for development environment |
| captureOptions | Options for capturing screenshots/videos |

Sources: [GDJS/Runtime/runtimegame.ts:44-122](), [GDJS/Runtime/index.html:35-52]()

## Conclusion

The GDJS Runtime is a robust HTML5 game engine that powers all games exported from GDevelop. It handles game initialization, rendering, input, physics, scene management, and execution of game logic. The runtime is structured around core components like `RuntimeGame`, `RuntimeGameRenderer`, `SceneStack`, and `ResourceLoader`, which work together to create a seamless gaming experience.

By understanding the GDJS Runtime architecture, developers can better leverage the capabilities of GDevelop for creating HTML5 games.

---

# Page: C++ to JavaScript Bindings

# C++ to JavaScript Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .circleci/config.yml
- .clang_complete
- .gitpod.yml
- .travis.yml
- Core/GDCore/IDE/Events/EventsPositionFinder.cpp
- Core/GDCore/IDE/Events/EventsPositionFinder.h
- Core/GDCore/IDE/WholeProjectRefactorer.cpp
- Core/GDCore/IDE/WholeProjectRefactorer.h
- Core/GDCore/Project/Project.cpp
- Core/GDCore/Project/Project.h
- Core/tests/WholeProjectRefactorer.cpp
- GDevelop.js/.gitignore
- GDevelop.js/.prettierrc
- GDevelop.js/Bindings/Bindings.idl
- GDevelop.js/Bindings/Wrapper.cpp
- GDevelop.js/Bindings/postjs.js
- GDevelop.js/CMakeLists.txt
- GDevelop.js/Gruntfile.js
- GDevelop.js/__tests__/Core.js
- GDevelop.js/ninja/ninja.exe
- GDevelop.js/package-lock.json
- GDevelop.js/package.json
- GDevelop.js/scripts/copy-to-newIDE.js
- GDevelop.js/scripts/generate-types.js
- GDevelop.js/types.d.ts
- GDevelop.js/types/gdeventspositionfinder.js
- GDevelop.js/types/gdlayerscontainer.js
- GDevelop.js/types/gdproject.js
- GDevelop.js/types/gdvectorint.js
- GDevelop.js/types/gdwholeprojectrefactorer.js
- GDevelop.js/types/libgdevelop.js
- appveyor.yml
- newIDE/app/scripts/import-libGD.js
- newIDE/app/src/EditorFunctions/SimplifiedProject/ExtensionSummary.js
- newIDE/app/src/EditorFunctions/SimplifiedProject/SimplifiedProject.js
- newIDE/app/src/EditorFunctions/SimplifiedProject/SimplifiedProject.spec.js
- newIDE/app/src/ProjectManager/ProjectPropertiesDialog.js
- newIDE/app/src/Utils/Serializer.js
- newIDE/app/src/fixtures/TestExtensions.js
- newIDE/docs/Nightly-Builds-and-continuous-deployment.md
- newIDE/electron-app/electron-builder-config.js

</details>



## Purpose and Scope

This document describes the system that exposes GDevelop's C++ core library (GDCore) to JavaScript through WebAssembly bindings. The bindings enable the React-based IDE to manipulate game projects, objects, events, and other core game engine data structures that are implemented in C++.

For information about the core C++ data structures being exposed, see [Project Data Model](#2.1). For details about the JavaScript runtime that executes exported games, see [GDJS Runtime](#2.2).

## Binding Architecture Overview

The binding system uses Emscripten to compile C++ code to WebAssembly and WebIDL to define the JavaScript interface:

```mermaid
graph TB
    subgraph "Source Definitions"
        IDL["Bindings.idl<br/>WebIDL interface definitions"]
        CPP["C++ Core Classes<br/>GDCore, GDJS, Extensions"]
        Wrapper["Wrapper.cpp<br/>Manual binding implementations"]
    end
    
    subgraph "Emscripten Compilation"
        EmscriptenIDL["Emscripten WebIDL Binder<br/>Parses Bindings.idl"]
        CMake["CMakeLists.txt<br/>Build configuration"]
        PostJS["postjs.js<br/>Post-processing script"]
    end
    
    subgraph "Generated Artifacts"
        WASM["libGD.wasm<br/>WebAssembly binary"]
        LibGDJS["libGD.js<br/>JavaScript glue code"]
        TypesDTS["types.d.ts<br/>TypeScript definitions"]
        TypesFlow["types/*.js.flow<br/>Flow type definitions"]
    end
    
    subgraph "IDE Usage"
        ReactIDE["newIDE/app<br/>React application"]
        GDAccess["gd.Project, gd.Layout<br/>gd.Object, etc."]
    end
    
    IDL --> EmscriptenIDL
    CPP --> CMake
    Wrapper --> CMake
    EmscriptenIDL --> LibGDJS
    CMake --> WASM
    PostJS --> LibGDJS
    
    LibGDJS --> TypesDTS
    LibGDJS --> TypesFlow
    
    WASM --> ReactIDE
    LibGDJS --> ReactIDE
    ReactIDE --> GDAccess
    
    TypesDTS -.type checking.-> ReactIDE
    TypesFlow -.type checking.-> ReactIDE
```

**Sources:** [GDevelop.js/Bindings/Bindings.idl:1-3500](), [GDevelop.js/CMakeLists.txt:1-150](), [GDevelop.js/Bindings/postjs.js:1-200]()

The complete compilation pipeline transforms C++ classes into WebAssembly with JavaScript bindings:

```mermaid
graph LR
    subgraph "Input Files"
        BindingsIDL["Bindings.idl<br/>3500+ lines"]
        GDCoreHeaders["GDCore/*.h<br/>C++ headers"]
    end
    
    subgraph "Compilation Steps"
        Emcmake["emcmake cmake<br/>Configure build"]
        Emmake["emmake make<br/>Compile C++ → WASM"]
        IDLBinder["WebIDL Binder<br/>Generate glue code"]
    end
    
    subgraph "Post-Processing"
        PostJS["postjs.js<br/>Rename methods"]
        TypeGen["generate-types.js<br/>Create TypeScript types"]
    end
    
    subgraph "Output"
        FinalWASM["libGD.wasm<br/>~8-15 MB"]
        FinalJS["libGD.js<br/>JavaScript interface"]
        FinalTypes["types.d.ts<br/>TypeScript definitions"]
    end
    
    BindingsIDL --> IDLBinder
    GDCoreHeaders --> Emmake
    Emcmake --> Emmake
    IDLBinder --> FinalJS
    Emmake --> FinalWASM
    FinalJS --> PostJS
    PostJS --> TypeGen
    TypeGen --> FinalTypes
```

**Sources:** [.circleci/config.yml:184-241](), [.travis.yml:40-48](), [GDevelop.js/Gruntfile.js:1-150]()

## WebIDL Interface Definitions

The [GDevelop.js/Bindings/Bindings.idl]() file defines the JavaScript interface for C++ classes using WebIDL syntax. It contains approximately 3500 lines of interface definitions.

### Standard Class Bindings

Basic C++ class bindings follow this pattern:

```
interface Project {
    void Project();
    
    void SetName([Const] DOMString name);
    [Const, Ref] DOMString GetName();
    
    [Ref] Layout InsertNewLayout([Const] DOMString name, unsigned long position);
    void RemoveLayout([Const] DOMString name);
    
    boolean STATIC_IsNameSafe([Const] DOMString name);
};
```

**Key attributes:**
- `[Const]` - Parameter is const
- `[Ref]` - Return by reference
- `[Value]` - Return by value
- `void ClassName()` - Constructor binding

**Sources:** [GDevelop.js/Bindings/Bindings.idl:542-675]()

### Container Type Bindings

Standard library containers are exposed with specialized interfaces:

```mermaid
graph TB
    subgraph "Vector Types"
        VectorString["VectorString<br/>std::vector&lt;gd::String&gt;"]
        VectorInt["VectorInt<br/>std::vector&lt;size_t&gt;"]
        VectorPlatformExtension["VectorPlatformExtension<br/>std::vector&lt;shared_ptr&lt;PlatformExtension&gt;&gt;"]
    end
    
    subgraph "Map Types"
        MapStringString["MapStringString<br/>std::map&lt;gd::String, gd::String&gt;"]
        MapStringVariable["MapStringVariable<br/>std::map&lt;gd::String, gd::Variable&gt;"]
    end
    
    subgraph "Set Types"
        SetString["SetString<br/>std::set&lt;gd::String&gt;"]
    end
    
    subgraph "Common Methods"
        VectorOps["size(), at(index)<br/>push_back(), clear()"]
        MapOps["MAP_get(key), MAP_set(key, value)<br/>MAP_has(key), MAP_keys()"]
        SetOps["toNewVectorString()"]
    end
    
    VectorString --> VectorOps
    VectorInt --> VectorOps
    MapStringString --> MapOps
    MapStringVariable --> MapOps
    SetString --> SetOps
```

**Sources:** [GDevelop.js/Bindings/Bindings.idl:21-133]()

Map containers use special naming conventions to avoid conflicts:

| WebIDL Method | JavaScript Method | Purpose |
|---------------|-------------------|---------|
| `MAP_get` | `get` | Retrieve value by key |
| `MAP_set` | `set` | Set value by key |
| `MAP_has` | `has` | Check key existence |
| `MAP_keys` | `keys` | Get all keys as VectorString |

**Sources:** [GDevelop.js/Bindings/Bindings.idl:68-98](), [GDevelop.js/Bindings/postjs.js:1-50]()

### Special Binding Patterns

The IDL uses prefixed method names that are transformed during post-processing:

```mermaid
graph LR
    subgraph "IDL Definition"
        WRAPPED["WRAPPED_set(index, value)"]
        STATIC["STATIC_CreateNewProject()"]
        FREE["FREE_GetTypeOfObject()"]
        MAP["MAP_get(key)"]
    end
    
    subgraph "JavaScript Interface"
        Set["set(index, value)"]
        CreateNew["createNewProject()"]
        GetType["getTypeOfObject()"]
        Get["get(key)"]
    end
    
    WRAPPED --> Set
    STATIC --> CreateNew
    FREE --> GetType
    MAP --> Get
```

| Prefix | Meaning | Transformation |
|--------|---------|----------------|
| `WRAPPED_` | Instance method wrapper | Remove prefix, convert to camelCase |
| `STATIC_` | Static class method | Remove prefix, convert to camelCase |
| `FREE_` | Free function in class scope | Remove prefix, convert to camelCase |
| `MAP_` | Map container method | Remove prefix, keep lowercase |

**Sources:** [GDevelop.js/Bindings/Bindings.idl:8-16](), [GDevelop.js/Bindings/postjs.js:1-200]()

### Enum Bindings

Enums are defined with WebIDL enum syntax and exposed as JavaScript objects:

```
enum Variable_Type {
    "Variable::Unknown",
    "Variable::MixedTypes",
    "Variable::String",
    "Variable::Number",
    "Variable::Boolean",
    "Variable::Structure",
    "Variable::Array"
};
```

In JavaScript, these become:

```javascript
gd.Variable.Unknown  // 0
gd.Variable.String   // 2
gd.Variable.Array    // 6
```

**Sources:** [GDevelop.js/Bindings/Bindings.idl:224-232](), [GDevelop.js/types.d.ts:22-30]()

## Manual Binding Implementations

Some C++ classes require custom binding code in [GDevelop.js/Bindings/Wrapper.cpp]() to handle special cases.

### JavaScript Implementation Pattern

Classes that can be extended in JavaScript use the `JSImplementation` pattern:

```cpp
class ArbitraryResourceWorkerJS : public ArbitraryResourceWorker {
public:
  ArbitraryResourceWorkerJS(gd::ResourcesContainer &resourcesManager)
     : ArbitraryResourceWorker(resourcesManager){};

  void ExposeImage(gd::String &arg0) {
    arg0 = (const char *)EM_ASM_INT(
        {
          var self =
              Module'getCache'[$0];
          if (!self.hasOwnProperty('exposeImage'))
            throw 'a JSImplementation must implement all functions...';
          return ensureString(self.exposeImage(UTF8ToString($1)));
        },
        (int)this,
        arg0.c_str());
  }
};
```

This pattern enables JavaScript code to inherit from C++ base classes by:
1. Creating a wrapper class that calls JavaScript via `EM_ASM_INT`
2. Looking up the JavaScript object in a cache
3. Calling the JavaScript method and converting return values

**Sources:** [GDevelop.js/Bindings/Wrapper.cpp:138-179](), [GDevelop.js/Bindings/Wrapper.cpp:185-370]()

Classes using this pattern:
- `ArbitraryResourceWorkerJS` - Resource file processing
- `AbstractFileSystemJS` - File system operations  
- `BehaviorJsImplementation` - Custom behavior implementations
- `ObjectJsImplementation` - Custom object implementations

**Sources:** [GDevelop.js/Bindings/Wrapper.cpp:138-370](), [GDevelop.js/Bindings/BehaviorJsImplementation.h:1-100](), [GDevelop.js/Bindings/ObjectJsImplementation.h:1-100]()

### Type Definitions

Helper typedefs simplify binding complex types:

```cpp
typedef std::vector<gd::String> VectorString;
typedef std::map<gd::String, gd::String> MapStringString;
typedef std::map<gd::String, gd::Variable> MapStringVariable;
typedef std::set<gd::String> SetString;
typedef std::vector<Polygon2d> VectorPolygon2d;
```

**Sources:** [GDevelop.js/Bindings/Wrapper.cpp:409-434]()

## Emscripten Build Configuration

The [GDevelop.js/CMakeLists.txt]() configures compilation with various optimization levels and debugging features.

### Build Variants

```mermaid
graph TB
    subgraph "Build Variants"
        Release["release<br/>Full optimization + LTO<br/>Production builds"]
        Dev["dev<br/>O3 without LTO<br/>Faster compilation"]
        Debug["debug<br/>O3 with -g<br/>Debugging + profiling"]
        DebugAssert["debug-assertions<br/>No optimization + assertions<br/>Development testing"]
        DebugSan["debug-sanitizers<br/>AddressSanitizer enabled<br/>Memory bug detection"]
    end
    
    subgraph "Optimization Flags"
        O3["-O3<br/>Maximum optimization"]
        LTO["-flto<br/>Link-time optimization"]
        Prof["-g --profiling<br/>Debug symbols"]
        San["-fsanitize=address<br/>Memory sanitizer"]
    end
    
    Release --> O3
    Release --> LTO
    Dev --> O3
    Debug --> O3
    Debug --> Prof
    DebugSan --> Prof
    DebugSan --> San
```

| Variant | Use Case | Compile Time | Binary Size | Features |
|---------|----------|--------------|-------------|----------|
| `release` | Production | ~20 min | ~8 MB | Full optimization, LTO |
| `dev` | Development | ~15 min | ~10 MB | Fast compile, O3 |
| `debug` | Debugging | ~20 min | ~15 MB | Debug symbols, profiling |
| `debug-assertions` | Testing | ~10 min | ~20 MB | Runtime checks |
| `debug-sanitizers` | Bug hunting | ~25 min | ~25 MB | Memory error detection |

**Sources:** [GDevelop.js/CMakeLists.txt:14-35](), [.circleci/config.yml:242-303]()

### Link Flags

Emscripten link flags configure memory, exports, and runtime behavior:

```cmake
SET(CMAKE_EXE_LINKER_FLAGS "${CMAKE_EXE_LINKER_FLAGS} \
  --bind \
  -s ALLOW_MEMORY_GROWTH=1 \
  -s EXPORT_ES6=1 \
  -s MODULARIZE=1 \
  -s EXPORT_NAME=initializeGDevelopJs \
  -s WASM=1 \
  -s MALLOC=emmalloc \
  --post-js ${GDevelop_SOURCE_DIR}/GDevelop.js/Bindings/postjs.js"
)
```

Key flags:
- `--bind` - Enable Embind/WebIDL bindings
- `-s ALLOW_MEMORY_GROWTH=1` - Enable dynamic memory growth
- `-s EXPORT_ES6=1` - Export as ES6 module
- `-s MODULARIZE=1` - Wrap in module pattern
- `--post-js` - Apply post-processing transformations

**Sources:** [GDevelop.js/CMakeLists.txt:90-140]()

## Type Generation Pipeline

TypeScript and Flow type definitions are automatically generated from the WebIDL definitions.

```mermaid
graph TB
    subgraph "Source"
        IDL["Bindings.idl<br/>WebIDL definitions"]
    end
    
    subgraph "Preprocessing"
        CleanIDL["Clean IDL<br/>Remove Emscripten attributes"]
        TempFolder["Temp folder<br/>gdevelopjs-cleaned-bindings-idl"]
    end
    
    subgraph "Type Generation"
        WebIDLTools["webidl-tools flow<br/>IDL → Flow types"]
        CustomScript["generate-types.js<br/>Post-process types"]
    end
    
    subgraph "Output Files"
        FlowTypes["types/*.js.flow<br/>~200 files"]
        TSTypes["types.d.ts<br/>TypeScript definitions"]
        LibGDTypes["types/libgdevelop.js<br/>Main module types"]
    end
    
    IDL --> CleanIDL
    CleanIDL --> TempFolder
    TempFolder --> WebIDLTools
    WebIDLTools --> FlowTypes
    WebIDLTools --> CustomScript
    CustomScript --> TSTypes
    CustomScript --> LibGDTypes
```

**Sources:** [GDevelop.js/scripts/generate-types.js:1-250]()

### Type File Structure

Generated TypeScript types follow this structure:

```typescript
// types.d.ts
declare class EmscriptenObject {
  ptr: number;
  delete(): void;
}

export class Project extends EmscriptenObject {
  constructor();
  setName(name: string): void;
  getName(): string;
  getLayout(name: string): Layout;
  insertNewLayout(name: string, position: number): Layout;
}

export class Layout extends EmscriptenObject {
  constructor();
  getName(): string;
  getObjects(): ObjectsContainer;
  getEvents(): EventsList;
}
```

**Key features:**
- All classes extend `EmscriptenObject` with `ptr` and `delete()`
- Methods converted from PascalCase to camelCase
- Native C++ types mapped to JavaScript types (DOMString → string, unsigned long → number)
- Reference parameters and return types handled transparently

**Sources:** [GDevelop.js/types.d.ts:1-5000](), [GDevelop.js/scripts/generate-types.js:14-100]()

### WebIDL Cleanup

Before type generation, certain WebIDL attributes unsupported by the parser are removed:

```javascript
shell.sed('-i', /\[Prefix="gdjs::"\]/, '//Removed gdjs prefix', idlFile);
shell.sed('-i', /\[Prefix="gd::InstructionMetadata::"\]/, 
          '//Removed gd::InstructionMetadata prefix', idlFile);
```

**Sources:** [GDevelop.js/scripts/generate-types.js:19-27]()

## Build and Distribution Pipeline

The compiled WebAssembly library is built on CI systems and distributed via S3.

### CI Build Flow

```mermaid
graph TB
    subgraph "Travis CI"
        TravisEmsdk["Install Emscripten 3.1.21"]
        TravisBuild["Build GDevelop.js<br/>npm run build"]
        TravisTest["Run tests<br/>npm test"]
    end
    
    subgraph "CircleCI"
        CircleBuild["Build libGD.wasm<br/>release variant"]
        CircleDebug["Build libGD.wasm<br/>debug-sanitizers variant"]
        CircleTest["Run tests with sanitizers"]
    end
    
    subgraph "S3 Storage"
        CommitPath["s3://gdevelop-gdevelop.js/<br/>branch/commit/hash/"]
        LatestPath["s3://gdevelop-gdevelop.js/<br/>branch/latest/"]
    end
    
    subgraph "IDE Consumption"
        ImportScript["import-libGD.js<br/>Download from S3"]
        PublicFolder["newIDE/app/public/<br/>libGD.js, libGD.wasm"]
        NodeModules["node_modules/libGD.js-for-tests-only/<br/>For Jest tests"]
    end
    
    TravisEmsdk --> TravisBuild
    TravisBuild --> TravisTest
    CircleBuild --> CommitPath
    CircleBuild --> LatestPath
    CircleDebug --> CircleTest
    
    CommitPath --> ImportScript
    LatestPath --> ImportScript
    ImportScript --> PublicFolder
    ImportScript --> NodeModules
```

**Sources:** [.travis.yml:26-81](), [.circleci/config.yml:184-303](), [newIDE/app/scripts/import-libGD.js:1-182]()

### Download Strategy

The IDE uses a fallback strategy to obtain libGD.js:

1. Check if locally built version exists at `../../../Binaries/embuild/GDevelop.js/libGD.js`
2. If not, download from S3 using this priority:
   - Current commit on current branch
   - HEAD~1 (previous commit)
   - HEAD~2, HEAD~3 (older commits)
   - Latest on master branch

This ensures developers can work without building WebAssembly locally (which takes 20+ minutes).

**Sources:** [newIDE/app/scripts/import-libGD.js:38-181]()

### Version Requirements

For production builds (AppVeyor, CircleCI), an exact version match is enforced:

```javascript
if (process.env.APPVEYOR || process.env.REQUIRES_EXACT_LIBGD_JS_VERSION) {
  shell.echo(
    `❌ Can't download the exact required version of libGD.js - ` +
    `check it was built by CircleCI before running this CI.`
  );
  shell.exit(1);
}
```

This prevents version mismatches between the C++ core and JavaScript IDE.

**Sources:** [newIDE/app/scripts/import-libGD.js:149-157]()

## Usage in the IDE

The IDE loads and initializes libGD.js as an ES6 module:

```javascript
const initializeGDevelopJs = require('libGD.js-for-tests-only');

let gd = null;
beforeAll(async () => {
  gd = await initializeGDevelopJs();
});

// Create a new project
const project = gd.ProjectHelper.createNewGDJSProject();

// Access project properties
project.setName('My Game');
const name = project.getName();

// Work with objects
const layout = project.insertNewLayout('Scene', 0);
const object = layout.getObjects()
  .insertNewObject(project, 'Sprite', 'MySprite', 0);

// Clean up WebAssembly memory
project.delete();
object.delete();
```

**Sources:** [GDevelop.js/__tests__/Core.js:1-50]()

### Memory Management

WebAssembly objects must be manually deleted to prevent memory leaks:

```typescript
interface EmscriptenObject {
  /** The object's index in the WASM memory */
  ptr: number;
  
  /** Free the object's underlying memory */
  delete(): void;
}
```

**Guidelines:**
- Call `.delete()` on objects when done using them
- Be careful with object ownership (don't delete objects owned by containers)
- Objects in vectors/maps are owned by their container

**Sources:** [GDevelop.js/types.d.ts:4-20](), [GDevelop.js/__tests__/Core.js:190-245]()

### Serialization

C++ objects can be serialized to/from JSON:

```javascript
// Serialize to JavaScript object
const serializedElement = new gd.SerializerElement();
project.serializeTo(serializedElement);
const json = gd.Serializer.toJSON(serializedElement);
const projectData = JSON.parse(json);
serializedElement.delete();

// Deserialize from JavaScript object
const newProject = new gd.Project();
const element = gd.Serializer.fromJSObject(projectData);
newProject.unserializeFrom(element);
element.delete();
```

Most `gd.*` classes have `serializeTo()` and `unserializeFrom()` methods.

**Sources:** [newIDE/app/src/Utils/Serializer.js:12-70]()

## Testing the Bindings

Tests verify the bindings work correctly across all C++ → JavaScript interactions:

```javascript
describe('libGD.js', function() {
  let gd = null;
  beforeAll(async () => {
    gd = await initializeGDevelopJs();
  });
  
  it('can return the version number', function() {
    expect(typeof gd.VersionWrapper.major()).toBe('number');
    expect(typeof gd.VersionWrapper.fullString()).toBe('string');
  });
  
  it('handles layouts', function() {
    const project = gd.ProjectHelper.createNewGDJSProject();
    project.insertNewLayout('Scene', 0);
    expect(project.hasLayoutNamed('Scene')).toBe(true);
    
    const layout = project.getLayout('Scene');
    expect(layout.getName()).toBe('Scene');
    
    project.delete();
  });
});
```

**Sources:** [GDevelop.js/__tests__/Core.js:20-245]()

The test suite covers:
- Basic property getters/setters
- Object creation and deletion
- Container operations (vectors, maps)
- Serialization/deserialization
- Complex object hierarchies
- Memory management

**Sources:** [GDevelop.js/__tests__/Core.js:1-3000]()

---

# Page: IDE Components

# IDE Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/GDCore/Extensions/Builtin/SpriteExtension/Sprite.h
- Core/GDCore/IDE/Events/EventsRemover.cpp
- Core/GDCore/IDE/Events/EventsRemover.h
- newIDE/app/src/AiGeneration/UseEnsureExtensionInstalled.js
- newIDE/app/src/AssetStore/ExtensionStore/ExtensionsSearchDialog.js
- newIDE/app/src/AssetStore/ExtensionStore/InstallExtension.js
- newIDE/app/src/AssetStore/ExtensionStore/UseExtensionUpdates.js
- newIDE/app/src/BehaviorsEditor/NewBehaviorDialog.js
- newIDE/app/src/BehaviorsEditor/index.js
- newIDE/app/src/EventsFunctionsExtensionEditor/index.js
- newIDE/app/src/EventsFunctionsList/index.js
- newIDE/app/src/EventsSheet/ClipboardKind.js
- newIDE/app/src/EventsSheet/EventsTree/index.js
- newIDE/app/src/EventsSheet/SelectionHandler.js
- newIDE/app/src/EventsSheet/SelectionHandler.spec.js
- newIDE/app/src/EventsSheet/Toolbar.js
- newIDE/app/src/EventsSheet/index.js
- newIDE/app/src/InstancesEditor/InstancesAdder.js
- newIDE/app/src/InstancesEditor/InstancesMover.js
- newIDE/app/src/InstancesEditor/InstancesRenderer/LayerRenderer.js
- newIDE/app/src/InstancesEditor/InstancesRenderer/index.js
- newIDE/app/src/InstancesEditor/InstancesResizer.js
- newIDE/app/src/InstancesEditor/InstancesRotator.js
- newIDE/app/src/InstancesEditor/InstancesSelection.js
- newIDE/app/src/InstancesEditor/InstancesSelection.spec.js
- newIDE/app/src/InstancesEditor/SelectedInstances.js
- newIDE/app/src/InstancesEditor/SelectionRectangle.js
- newIDE/app/src/InstancesEditor/ViewPosition.js
- newIDE/app/src/InstancesEditor/WindowBorder.js
- newIDE/app/src/InstancesEditor/WindowMask.js
- newIDE/app/src/InstancesEditor/index.js
- newIDE/app/src/MainFrame/EditorContainers/HomePage/LearnSection/CoursePage.js
- newIDE/app/src/MainFrame/Preferences/PreferencesContext.js
- newIDE/app/src/MainFrame/Preferences/PreferencesDialog.js
- newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js
- newIDE/app/src/MainFrame/index.js
- newIDE/app/src/ObjectEditor/Editors/Cube3DEditor.js
- newIDE/app/src/ObjectEditor/Editors/SpriteEditor/SpritesList.js
- newIDE/app/src/ObjectEditor/Editors/SpriteEditor/Utils/SpriteObjectHelper.js
- newIDE/app/src/ObjectEditor/Editors/SpriteEditor/Utils/SpriteObjectHelper.spec.js
- newIDE/app/src/ObjectEditor/Editors/SpriteEditor/index.js
- newIDE/app/src/ObjectEditor/ObjectEditorDialog.js
- newIDE/app/src/ObjectGroupsList/index.js
- newIDE/app/src/ObjectsList/EnumerateObjects.spec.js
- newIDE/app/src/ObjectsList/index.js
- newIDE/app/src/PlatformSpecificAssetsEditor/ImageResizer.js
- newIDE/app/src/ProjectManager/InstalledExtensionDetails.js
- newIDE/app/src/ProjectManager/index.js
- newIDE/app/src/ResourcesList/ResourceSelector.js
- newIDE/app/src/ResourcesList/ResourceSelectorWithThumbnail.js
- newIDE/app/src/ResourcesList/index.js
- newIDE/app/src/SceneEditor/index.js
- newIDE/app/src/UI/KeyboardShortcuts/index.js
- newIDE/app/src/UI/ListIcon.js
- newIDE/app/src/UI/SemiControlledAutoComplete.js
- newIDE/app/src/UI/SortableVirtualizedItemList/ItemRow.js
- newIDE/app/src/UI/SortableVirtualizedItemList/index.js
- newIDE/app/src/Utils/Clipboard.js
- newIDE/app/src/Utils/GridHelpers.js
- newIDE/app/src/Utils/Rectangle.js
- newIDE/app/src/fixtures/TestProject.js

</details>



## Purpose and Scope

This document provides an overview of the React-based IDE components that comprise GDevelop's editor interface. It describes the major UI components, their responsibilities, and how they integrate with the core engine. For detailed information about specific components, see:
- Main Frame orchestration and tab management: [Main Frame and Editor Tabs](#3.1)
- Visual scene layout editor: [Scene Editor](#3.2)
- Event programming interface: [Events Sheet](#3.3)
- Object configuration dialogs: [Object Editor](#3.4)
- Asset management: [Resource Management](#3.5)

The IDE runs in Electron (desktop) or web browsers, rendering a React application that communicates with the C++ core engine via WebAssembly bindings (see [C++ to JavaScript Bindings](#2.3)).

---

## IDE Architecture

The IDE follows a component hierarchy where `MainFrame` acts as the central orchestrator, managing multiple editor instances through a tab system. Each editor operates on the shared `gdProject` data structure accessed through `libGD.js` bindings.

**Architecture Diagram: IDE Component Hierarchy**

```mermaid
graph TB
    MainFrame["MainFrame<br/>(MainFrame/index.js)"]
    
    subgraph "Tab Management"
        EditorTabsHandler["EditorTabsHandler<br/>(EditorTabs/EditorTabsHandler.js)"]
        EditorTabsPane["EditorTabsPane<br/>3-pane layout"]
    end
    
    subgraph "Primary Editors"
        SceneEditor["SceneEditor<br/>(SceneEditor/index.js)"]
        EventsSheet["EventsSheet<br/>(EventsSheet/index.js)"]
        ProjectManager["ProjectManager<br/>(ProjectManager/index.js)"]
        ExtensionEditor["EventsFunctionsExtensionEditor<br/>(EventsFunctionsExtensionEditor/index.js)"]
    end
    
    subgraph "Scene Editor Components"
        InstancesEditor["InstancesEditor<br/>(InstancesEditor/index.js)"]
        ObjectsList["ObjectsList<br/>(ObjectsList/index.js)"]
        PropertiesPanel["Properties Panel"]
    end
    
    subgraph "Supporting Components"
        ResourcesList["ResourcesList<br/>(ResourcesList/index.js)"]
        ObjectGroupsList["ObjectGroupsList<br/>(ObjectGroupsList/index.js)"]
        ObjectEditorDialog["ObjectEditorDialog<br/>(ObjectEditor/ObjectEditorDialog.js)"]
    end
    
    subgraph "Core Data Access"
        LibGD["libGD.js<br/>WebAssembly bindings"]
        GDProject["gdProject<br/>C++ project data"]
    end
    
    MainFrame --> EditorTabsHandler
    EditorTabsHandler --> EditorTabsPane
    
    EditorTabsPane --> SceneEditor
    EditorTabsPane --> EventsSheet
    EditorTabsPane --> ProjectManager
    EditorTabsPane --> ExtensionEditor
    
    SceneEditor --> InstancesEditor
    SceneEditor --> ObjectsList
    SceneEditor --> PropertiesPanel
    
    MainFrame --> ResourcesList
    MainFrame --> ObjectGroupsList
    MainFrame --> ObjectEditorDialog
    
    SceneEditor --> LibGD
    EventsSheet --> LibGD
    ProjectManager --> LibGD
    ObjectsList --> LibGD
    
    LibGD --> GDProject
```

Sources: [newIDE/app/src/MainFrame/index.js:1-1200](), [newIDE/app/src/MainFrame/EditorTabs/EditorTabsHandler.js]()

---

## MainFrame Orchestrator

The `MainFrame` component serves as the application's central hub, responsible for project lifecycle, editor coordination, and state management.

**Key Responsibilities:**

| Responsibility | Implementation |
|---|---|
| Project lifecycle | `openFromFileMetadata()`, `closeProject()`, `saveProject()` |
| Editor tab management | `EditorTabsHandler` integration |
| Dialog coordination | Manages preferences, about, profile dialogs |
| Toolbar rendering | `setToolbar()` callback to editors |
| Unsaved changes tracking | `UnsavedChangesContext` provider |
| Storage provider integration | Multiple storage backends (cloud, local, etc.) |

**State Management:**

The MainFrame maintains the following critical state:

```javascript
type State = {|
  currentProject: ?gdProject,
  currentFileMetadata: ?FileMetadata,
  editorTabs: EditorTabsState,
  snackMessage: string,
  snackMessageOpen: boolean,
  updateStatus: ElectronUpdateStatus,
  // ... dialog open states
|};
```

The `currentProject` is a WebAssembly object (`gdProject` from `libGD.js`) that all editors share. State updates trigger React re-renders, but the underlying C++ project data persists across renders.

Sources: [newIDE/app/src/MainFrame/index.js:302-313](), [newIDE/app/src/MainFrame/index.js:374-391]()

---

## Editor Tab System

The IDE supports up to three concurrent editor panes (left, center, right), each containing multiple tabs. The `EditorTabsHandler` manages tab state and operations.

**Editor Tab Management Diagram**

```mermaid
graph LR
    subgraph "EditorTabsState"
        CenterPane["centerPane<br/>EditorTab[]"]
        LeftPane["leftPane?<br/>EditorTab[]"]
        RightPane["rightPane?<br/>EditorTab[]"]
        CurrentTab["currentTab<br/>per-pane tracking"]
    end
    
    subgraph "Tab Operations"
        OpenTab["openEditorTab()<br/>create or focus tab"]
        CloseTab["closeEditorTab()<br/>remove from pane"]
        ChangeTab["changeCurrentTab()<br/>switch active tab"]
        NotifyPreview["notifyPreviewOrExportWillStart()<br/>save editor states"]
    end
    
    subgraph "Editor Types"
        Layout["layout<br/>Scene editor"]
        LayoutEvents["layout events<br/>Scene events"]
        ExternalEvents["external events"]
        ExtensionEditor["events functions extension"]
        Debugger["debugger"]
        StartPage["start page<br/>Home screen"]
    end
    
    OpenTab --> CenterPane
    OpenTab --> LeftPane
    OpenTab --> RightPane
    
    CloseTab --> CenterPane
    
    Layout -.rendered by.-> SceneEditorContainer
    LayoutEvents -.rendered by.-> EventsEditorContainer
```

**Tab Persistence:**

Tab state is saved per-project in preferences:

```javascript
editorStateByProject: {
  [projectId: string]: {
    editorTabs: EditorTabsPersistedState
  }
}
```

When reopening a project, `useEditorTabsStateSaving` restores the previous tab layout.

Sources: [newIDE/app/src/MainFrame/EditorTabs/EditorTabsHandler.js](), [newIDE/app/src/MainFrame/EditorTabs/UseEditorTabsStateSaving.js](), [newIDE/app/src/MainFrame/index.js:186-187]()

---

## Primary Editor Components

### Scene Editor

The `SceneEditor` component provides visual layout editing for game scenes. It integrates multiple sub-components for instance placement, object management, and layer configuration.

**Scene Editor Component Structure:**

```mermaid
graph TB
    SceneEditor["SceneEditor<br/>Container & coordinator"]
    
    subgraph "Display Options"
        MosaicDisplay["MosaicEditorsDisplay<br/>Desktop: resizable panels"]
        DrawerDisplay["SwipeableDrawerEditorsDisplay<br/>Mobile: drawer navigation"]
    end
    
    subgraph "Core Editing"
        InstancesEditor["InstancesEditor<br/>PIXI.js/Three.js rendering"]
        InstancesSelection["InstancesSelection<br/>Selection state tracking"]
        InstancesMover["InstancesMover<br/>Transform operations"]
    end
    
    subgraph "Side Panels"
        ObjectsList["ObjectsList<br/>TreeView of objects"]
        PropertiesEditor["Properties Panel<br/>Instance/object properties"]
        LayersList["LayersList<br/>Layer visibility & order"]
        InstancesList["InstancesList<br/>All instances in scene"]
    end
    
    subgraph "Dialogs"
        ObjectEditorDialog["ObjectEditorDialog<br/>Edit object configuration"]
        LayerEditorDialog["LayerEditorDialog<br/>Layer effects & properties"]
        ScenePropertiesDialog["ScenePropertiesDialog<br/>Scene settings"]
    end
    
    SceneEditor --> MosaicDisplay
    SceneEditor --> DrawerDisplay
    
    SceneEditor --> InstancesEditor
    InstancesEditor --> InstancesSelection
    InstancesEditor --> InstancesMover
    
    MosaicDisplay --> ObjectsList
    MosaicDisplay --> PropertiesEditor
    MosaicDisplay --> LayersList
    MosaicDisplay --> InstancesList
    
    SceneEditor --> ObjectEditorDialog
    SceneEditor --> LayerEditorDialog
    SceneEditor --> ScenePropertiesDialog
```

The editor operates on three C++ containers:
- `gdLayout` - scene definition
- `gdObjectsContainer` - scene-local objects
- `gdInitialInstancesContainer` - placed instances

Sources: [newIDE/app/src/SceneEditor/index.js:185-249](), [newIDE/app/src/SceneEditor/index.js:297-353]()

### Events Sheet

The `EventsSheet` component provides the visual programming interface for game logic. It renders events as a tree structure using `react-sortable-tree`.

**Events Sheet Architecture:**

| Component | Purpose |
|---|---|
| `EventsTree` | Renders event tree using `react-sortable-tree` |
| `EventsRenderingService` | Maps event types to React components |
| `InstructionEditorDialog` | Modal for editing conditions/actions |
| `SelectionHandler` | Tracks selected events and instructions |
| `EventsSearcher` | Find/replace across event sheets |

**Selection State:**

```javascript
type SelectionState = {
  selectedEvents: Set<gdBaseEvent>,
  selectedInstructions: Array<{
    instruction: gdInstruction,
    isCondition: boolean,
    instrsList: gdInstructionsList
  }>
};
```

Sources: [newIDE/app/src/EventsSheet/index.js:133-161](), [newIDE/app/src/EventsSheet/index.js:238-289]()

### Project Manager

The `ProjectManager` provides a hierarchical view of project structure (scenes, extensions, external events) using a `TreeView` component.

**Project Manager Tree Structure:**

```mermaid
graph TB
    Root["Project Root"]
    
    GameSettings["Game Settings<br/>gameSettingsRootFolderId"]
    Properties["Properties"]
    Dashboard["Manage (Dashboard)"]
    Variables["Global Variables"]
    Resources["Resources"]
    
    Scenes["Scenes<br/>scenesRootFolderId"]
    Scene1["Scene1<br/>SceneTreeViewItemContent"]
    Scene2["Scene2"]
    
    Extensions["Extensions<br/>extensionsRootFolderId"]
    Ext1["Extension1<br/>ExtensionTreeViewItemContent"]
    
    ExternalEvents["External Events<br/>externalEventsRootFolderId"]
    ExternalLayouts["External Layouts<br/>externalLayoutsRootFolderId"]
    
    Root --> GameSettings
    Root --> Scenes
    Root --> Extensions
    Root --> ExternalEvents
    Root --> ExternalLayouts
    
    GameSettings --> Properties
    GameSettings --> Dashboard
    GameSettings --> Variables
    GameSettings --> Resources
    
    Scenes --> Scene1
    Scenes --> Scene2
    
    Extensions --> Ext1
```

Each tree item implements the `TreeViewItemContent` interface:

```javascript
interface TreeViewItemContent {
  getName(): string | React.Node;
  getId(): string;
  onClick(): void;
  buildMenuTemplate(i18n: I18nType, index: number): Array<MenuItemTemplate>;
  rename(newName: string): void;
  edit(): void;
  delete(): void;
}
```

Sources: [newIDE/app/src/ProjectManager/index.js:90-110](), [newIDE/app/src/ProjectManager/index.js:125-145]()

---

## Supporting UI Components

### Objects List

The `ObjectsList` displays scene and global objects in a two-section tree view. Objects can be organized into folders and support drag-and-drop operations.

**Object List Structure:**

```javascript
// Root folders
sceneObjectsRootFolderId = 'scene-objects'
globalObjectsRootFolderId = 'global-objects'

// Tree structure
ObjectFolderTreeViewItem {
  content: ObjectFolderTreeViewItemContent | ObjectTreeViewItemContent
  getChildren(): TreeViewItem[]
}
```

**Object Context:**

Objects are always wrapped with context information:

```javascript
type ObjectWithContext = {|
  object: gdObject,
  global: boolean  // true if in globalObjectsContainer
|};
```

Sources: [newIDE/app/src/ObjectsList/index.js:60-70](), [newIDE/app/src/ObjectsList/index.js:117-147]()

### Resources List

The `ResourcesList` manages project assets (images, audio, fonts, etc.) in a sortable virtualized list. Resources are stored in `gdResourcesManager` within the project.

**Resource Management Components:**

```mermaid
graph LR
    ResourcesList["ResourcesList<br/>Virtualized list UI"]
    ResourceSelector["ResourceSelector<br/>Autocomplete picker"]
    ResourceThumbnail["ResourceThumbnail<br/>Image/Audio preview"]
    
    ResourcesList --> SortableVirtualizedItemList
    ResourceSelector --> ResourceChooserDialog
    
    ResourcesList -.operations.-> ResourcesManager["gdResourcesManager<br/>(C++ via libGD.js)"]
    
    ResourceChooserDialog["ResourceChooserDialog<br/>Multi-source picker"]
    ResourceSources["ResourceSources<br/>Local, URL, Asset Store"]
    
    ResourceChooserDialog --> ResourceSources
```

Sources: [newIDE/app/src/ResourcesList/index.js:62-60](), [newIDE/app/src/ResourcesList/ResourceSelector.js:1-50]()

### Preferences System

The `PreferencesContext` provides global settings accessible throughout the IDE. Preferences are persisted to `localStorage` and include UI theme, language, keyboard shortcuts, and editor defaults.

**Preferences Architecture:**

```javascript
type PreferencesValues = {|
  language: string,
  themeName: string,
  codeEditorThemeName: string,
  hiddenAlertMessages: { [AlertMessageIdentifier]: boolean },
  eventsSheetShowObjectThumbnails: boolean,
  autosaveOnPreview: boolean,
  userShortcutMap: ShortcutMap,
  newObjectDialogDefaultTab: 'asset-store' | 'new-object',
  // ... 30+ preferences
|};

type Preferences = {|
  values: PreferencesValues,
  setLanguage: (language: string) => void,
  setThemeName: (themeName: string) => void,
  // ... setters for each preference
|};
```

The `PreferencesProvider` loads preferences from `localStorage` on mount and saves changes automatically.

Sources: [newIDE/app/src/MainFrame/Preferences/PreferencesContext.js:178-235](), [newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js:40-93]()

---

## Dialog System

The IDE uses Material-UI `Dialog` components for modal interactions. Major dialogs include:

| Dialog | Purpose | Key Props |
|---|---|---|
| `ObjectEditorDialog` | Edit object properties, behaviors, variables | `gdObject`, `onApply`, `onCancel` |
| `PreferencesDialog` | IDE settings | Tabbed interface for preferences/shortcuts |
| `NewObjectDialog` | Create objects from Asset Store or blank | Object type selection, asset browsing |
| `ScenePropertiesDialog` | Scene settings | Window size, stop conditions, behaviors data |
| `ProfileDialog` | User account management | Authentication, subscription, profile |

**Object Editor Dialog Structure:**

The `ObjectEditorDialog` uses tabs to organize object configuration:

```mermaid
graph TB
    ObjectEditorDialog["ObjectEditorDialog"]
    
    Tabs["Tabs Component"]
    PropertiesTab["Properties Tab<br/>ObjectEditor (type-specific)"]
    BehaviorsTab["Behaviors Tab<br/>BehaviorsEditor"]
    VariablesTab["Variables Tab<br/>VariablesList"]
    EffectsTab["Effects Tab<br/>EffectsList"]
    
    ObjectEditorDialog --> Tabs
    
    Tabs --> PropertiesTab
    Tabs --> BehaviorsTab
    Tabs --> VariablesTab
    Tabs --> EffectsTab
    
    PropertiesTab -.renders.-> SpriteEditor["SpriteEditor<br/>(for Sprite objects)"]
    PropertiesTab -.renders.-> TextEditor["TextEditor<br/>(for Text objects)"]
    PropertiesTab -.renders.-> GenericEditor["Other type-specific editors"]
    
    BehaviorsTab --> NewBehaviorDialog["NewBehaviorDialog<br/>Add behavior from store"]
```

The editor is type-specific - `ObjectsEditorService` maps object types to editor components:

```javascript
ObjectsEditorService.registerEditor(
  'Sprite',
  SpriteEditor  // Component for sprite objects
);
```

Sources: [newIDE/app/src/ObjectEditor/ObjectEditorDialog.js:86-93](), [newIDE/app/src/ObjectEditor/ObjectEditorDialog.js:200-280]()

---

## Keyboard Shortcuts and Commands

The IDE provides two systems for keyboard interaction:

**KeyboardShortcuts Class:**

Low-level keyboard event handling for specific components (EventsSheet, SceneEditor, InstancesEditor):

```javascript
class KeyboardShortcuts {
  constructor({
    shortcutCallbacks: {
      onDelete: () => void,
      onCopy: () => void,
      onPaste: () => void,
      onUndo: () => void,
      onRedo: () => void,
      onZoomIn: () => void,
      onZoomOut: () => void,
    }
  });
  
  onKeyDown(event: KeyboardEvent): void;
  onKeyUp(event: KeyboardEvent): void;
}
```

**Command Palette:**

High-level command system with searchable UI:

```javascript
CommandPaletteWithAlgoliaSearch {
  commands: Array<CommandOption>
  onCommandSelected: (command: CommandOption) => void
}
```

Shortcuts are customizable via `PreferencesContext.userShortcutMap`.

Sources: [newIDE/app/src/UI/KeyboardShortcuts/index.js:1-50](), [newIDE/app/src/MainFrame/MainFrameCommands.js](), [newIDE/app/src/KeyboardShortcuts/DefaultShortcuts.js]()

---

## Editor-to-Core Communication

All editors communicate with the C++ core through `libGD.js` bindings. Data flow follows this pattern:

**Data Flow Diagram:**

```mermaid
sequenceDiagram
    participant Editor as React Editor<br/>(e.g., SceneEditor)
    participant LibGD as libGD.js<br/>(WebAssembly)
    participant Core as GDCore<br/>(C++ classes)
    
    Editor->>LibGD: Access gdProject reference
    LibGD->>Core: Forward to C++ object
    Core-->>LibGD: Return data/object
    LibGD-->>Editor: JavaScript proxy object
    
    Editor->>LibGD: Mutate data (e.g., layout.setName())
    LibGD->>Core: Update C++ data
    Core-->>LibGD: Success
    LibGD-->>Editor: Void/updated reference
    
    Editor->>Editor: setState() to trigger re-render
    Editor->>LibGD: Re-read data for rendering
    LibGD->>Core: Fetch current state
    Core-->>LibGD: Current data
    LibGD-->>Editor: Render with updated data
```

**Critical Rules:**

1. **Never store C++ object references in React state** - they may be invalidated
2. **Always access via refs or props** - use `currentProjectRef.current`
3. **Force re-renders after mutations** - React doesn't detect C++ changes
4. **Delete C++ objects explicitly** - call `.delete()` to free memory

Example mutation pattern:

```javascript
// Get fresh reference
const project = currentProjectRef.current;
const layout = project.getLayout(layoutName);

// Mutate C++ object
layout.setName(newName);

// Trigger React update
forceUpdate();
onUnsavedChanges();
```

Sources: [newIDE/app/src/MainFrame/index.js:280-286](), [newIDE/app/src/MainFrame/index.js:612-625]()

---

## Responsive Design

The IDE adapts to different screen sizes using `ResponsiveWindowMeasurer`:

**Window Size Categories:**

```javascript
type WindowSizeType = 'small' | 'medium' | 'large' | 'xlarge';

useResponsiveWindowSize() => {
  windowSize: WindowSizeType,
  isMobile: boolean,
  isLandscape: boolean
}
```

**Responsive Patterns:**

| Screen Size | Scene Editor Display | Events Sheet | Project Manager |
|---|---|---|---|
| Desktop (xlarge/large) | `MosaicEditorsDisplay` | Full features | Always visible sidebar |
| Tablet (medium) | Simplified mosaic | Reduced toolbar | Drawer |
| Mobile (small) | `SwipeableDrawerEditorsDisplay` | Touch-optimized | Drawer only |

Components use `ScreenTypeMeasurer` for device detection:

```javascript
const screenType = useScreenType(); // 'desktop' | 'tablet' | 'touch'
```

Sources: [newIDE/app/src/UI/Responsive/ResponsiveWindowMeasurer.js](), [newIDE/app/src/UI/Responsive/ScreenTypeMeasurer.js](), [newIDE/app/src/SceneEditor/index.js:651-723]()

---

## Component Lifecycle and Performance

**Key Performance Optimizations:**

1. **Virtualized Lists:** `react-virtualized` for long lists (Objects, Events, Resources)
2. **Memoization:** `React.memo()` and `useMemo()` for expensive renders
3. **Lazy Loading:** Dynamic imports for heavy editors
4. **Debounced Updates:** Search bars, auto-save use `lodash/debounce`
5. **WebAssembly Efficiency:** Minimize JS↔C++ boundary crossings

**Rendering Optimization Example:**

```javascript
// EventsTree uses react-virtualized for 1000+ events
<AutoSizer>
  {({ height, width }) => (
    <SortableTreeWithoutDndContext
      treeData={eventsTreeData}
      rowHeight={eventHeightsCache.getEventHeight}
      // Only renders visible events
    />
  )}
</AutoSizer>
```

Sources: [newIDE/app/src/EventsSheet/EventsTree/index.js:200-250](), [newIDE/app/src/ObjectsList/index.js:550-600]()

---

# Page: Main Frame and Editor Tabs

# Main Frame and Editor Tabs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/GDCore/IDE/Events/EventsRemover.cpp
- Core/GDCore/IDE/Events/EventsRemover.h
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
- newIDE/app/src/ProjectManager/index.js
- newIDE/app/src/ResourcesList/index.js
- newIDE/app/src/SceneEditor/index.js
- newIDE/app/src/UI/ListIcon.js
- newIDE/app/src/UI/SortableVirtualizedItemList/ItemRow.js
- newIDE/app/src/UI/SortableVirtualizedItemList/index.js
- newIDE/app/src/Utils/Clipboard.js
- newIDE/app/src/fixtures/TestProject.js

</details>



The MainFrame is the central orchestrator component of the GDevelop IDE. It coordinates the top-level application state, manages multiple editor tabs across panes, handles project loading and saving, and integrates with storage providers, preferences, and authentication systems. This page covers the MainFrame component structure, the editor tabs system, and how different editor types are rendered and managed.

For information about specific editors (Scene Editor, Events Sheet, etc.), see [IDE Components](#3). For project storage and file operations, see [Build and Export System](#5).

## MainFrame Component Architecture

The MainFrame component serves as the application's central hub, managing the lifecycle of projects and coordinating all major subsystems.

**MainFrame Component Structure**

```mermaid
graph TB
    MainFrame["MainFrame Component<br/>(index.js)"]
    State["State Management<br/>currentProject<br/>currentFileMetadata<br/>editorTabs"]
    
    TabSystem["EditorTabsHandler<br/>openEditorTab()<br/>closeEditorTab()<br/>changeCurrentTab()"]
    
    PanesContainer["PanesContainer<br/>Left/Center/Right Panes"]
    
    EditorTabsPane1["EditorTabsPane<br/>(Left)"]
    EditorTabsPane2["EditorTabsPane<br/>(Center)"]
    EditorTabsPane3["EditorTabsPane<br/>(Right)"]
    
    ProjectTitlebar["ProjectTitlebar<br/>Project name & actions"]
    
    Dialogs["Dialogs<br/>PreferencesDialog<br/>ProfileDialog<br/>AboutDialog"]
    
    MainFrame --> State
    MainFrame --> TabSystem
    MainFrame --> PanesContainer
    MainFrame --> ProjectTitlebar
    MainFrame --> Dialogs
    
    PanesContainer --> EditorTabsPane1
    PanesContainer --> EditorTabsPane2
    PanesContainer --> EditorTabsPane3
    
    TabSystem -.manages.-> EditorTabsPane1
    TabSystem -.manages.-> EditorTabsPane2
    TabSystem -.manages.-> EditorTabsPane3
```

**Sources:** [newIDE/app/src/MainFrame/index.js:1-2400](), [newIDE/app/src/MainFrame/EditorTabs/EditorTabsHandler.js:1-500](), [newIDE/app/src/MainFrame/PanesContainer.js:1-200]()

## MainFrame State Structure

The MainFrame maintains a centralized state object that tracks the current project, file metadata, and editor tabs configuration.

| State Property | Type | Purpose |
|----------------|------|---------|
| `currentProject` | `?gdProject` | The currently loaded project instance from libGD.js |
| `currentFileMetadata` | `?FileMetadata` | Metadata about the project file (path, storage provider) |
| `editorTabs` | `EditorTabsState` | Configuration of all open editor tabs across panes |
| `snackMessage` | `string` | Temporary notification message |
| `snackMessageOpen` | `boolean` | Whether snackbar is visible |
| `updateStatus` | `ElectronUpdateStatus` | Application update status (Electron only) |
| `openFromStorageProviderDialogOpen` | `boolean` | Open dialog visibility |
| `saveToStorageProviderDialogOpen` | `boolean` | Save dialog visibility |
| `gdjsDevelopmentWatcherEnabled` | `boolean` | Development mode watcher state |

**Sources:** [newIDE/app/src/MainFrame/index.js:302-313]()

## Editor Tabs System

The editor tabs system allows users to have multiple editors open simultaneously, arranged in up to three panes. Each pane can contain multiple tabs, and users can drag tabs between panes.

**EditorTabsState Structure**

```mermaid
graph LR
    EditorTabsState["EditorTabsState"]
    
    LeftPane["Left Pane<br/>editors: Array&lt;EditorTab&gt;<br/>currentTab: number"]
    CenterPane["Center Pane<br/>editors: Array&lt;EditorTab&gt;<br/>currentTab: number"]
    RightPane["Right Pane<br/>editors: Array&lt;EditorTab&gt;<br/>currentTab: number"]
    
    EditorTab["EditorTab<br/>key: string<br/>editorRef: EditorInterface<br/>renderEditorContainer: function<br/>closable: boolean"]
    
    EditorTabsState --> LeftPane
    EditorTabsState --> CenterPane
    EditorTabsState --> RightPane
    
    LeftPane --> EditorTab
    CenterPane --> EditorTab
    RightPane --> EditorTab
```

**Sources:** [newIDE/app/src/MainFrame/EditorTabs/EditorTabsHandler.js:1-100]()

### Tab Management Operations

The `EditorTabsHandler` module provides functions for manipulating the tabs state:

| Function | Purpose |
|----------|---------|
| `getEditorTabsInitialState()` | Returns initial empty tabs state |
| `openEditorTab(state, options)` | Opens a new tab or focuses existing one |
| `closeEditorTab(state, tab)` | Closes a specific tab |
| `closeProjectTabs(state, project)` | Closes all tabs for a project |
| `changeCurrentTab(state, paneId, tabIndex)` | Switches active tab in a pane |
| `getAllEditorTabs(state)` | Returns all tabs across all panes |
| `hasEditorsInPane(state, paneId)` | Checks if pane has any tabs |
| `getCurrentTabForPane(state, paneId)` | Gets active tab in a pane |

**Sources:** [newIDE/app/src/MainFrame/EditorTabs/EditorTabsHandler.js:26-48]()

### Opening an Editor Tab

When opening an editor tab, MainFrame calls `getEditorOpeningOptions()` to construct the tab configuration:

```mermaid
sequenceDiagram
    participant User
    participant MainFrame
    participant EditorTabsHandler
    participant EditorTabsPane
    
    User->>MainFrame: Open Scene "Level1"
    MainFrame->>MainFrame: getEditorOpeningOptions({kind: 'layout', name: 'Level1'})
    MainFrame->>EditorTabsHandler: openEditorTab(editorTabs, options)
    EditorTabsHandler-->>MainFrame: Updated editorTabs state
    MainFrame->>MainFrame: setState({editorTabs: newEditorTabs})
    MainFrame->>EditorTabsPane: Render with new tabs
    EditorTabsPane->>EditorTabsPane: renderEditorContainer() for active tab
```

**Sources:** [newIDE/app/src/MainFrame/index.js:626-742](), [newIDE/app/src/MainFrame/EditorTabs/EditorTabsHandler.js:180-250]()

## Editor Types and Rendering

MainFrame supports multiple editor types, each rendered by a specialized container component. The `editorKindToRenderer` mapping connects editor kinds to their render functions.

**Editor Type to Renderer Mapping**

```mermaid
graph LR
    subgraph "Editor Kinds"
        debugger["'debugger'"]
        layoutEvents["'layout events'"]
        externalEvents["'external events'"]
        layout["'layout'"]
        externalLayout["'external layout'"]
        extension["'events functions extension'"]
        customObject["'custom object'"]
        startPage["'start page'"]
        resources["'resources'"]
        askAi["'ask-ai'"]
    end
    
    subgraph "Render Functions"
        renderDebugger["renderDebuggerEditorContainer"]
        renderEvents["renderEventsEditorContainer"]
        renderExternalEvents["renderExternalEventsEditorContainer"]
        renderScene["renderSceneEditorContainer"]
        renderExternalLayout["renderExternalLayoutEditorContainer"]
        renderExtension["renderEventsFunctionsExtensionEditorContainer"]
        renderCustomObject["renderCustomObjectEditorContainer"]
        renderHome["renderHomePageContainer"]
        renderResources["renderResourcesEditorContainer"]
        renderAskAi["renderAskAiEditorContainer"]
    end
    
    debugger --> renderDebugger
    layoutEvents --> renderEvents
    externalEvents --> renderExternalEvents
    layout --> renderScene
    externalLayout --> renderExternalLayout
    extension --> renderExtension
    customObject --> renderCustomObject
    startPage --> renderHome
    resources --> renderResources
    askAi --> renderAskAi
```

**Sources:** [newIDE/app/src/MainFrame/index.js:231-244]()

### Editor Opening Options

Each editor type has specific configuration options determined by `getEditorOpeningOptions()`:

| Editor Kind | Label Format | Icon | Special Properties |
|-------------|-------------|------|-------------------|
| `'debugger'` | "Debugger" | `<DebuggerIcon />` | Not closable |
| `'layout events'` | Scene name + " (Events)" | `<EventsIcon />` | Has tabOptions with scene data |
| `'layout'` | Scene name | `<SceneIcon />` | Has tabOptions with scene data |
| `'external events'` | External events name | `<ExternalEventsIcon />` | - |
| `'external layout'` | External layout name | `<ExternalLayoutIcon />` | - |
| `'events functions extension'` | Extension name | `<ExtensionIcon />` or custom icon | Custom icon from extension |
| `'custom object'` | Object name (short) | `<ExtensionIcon />` or custom icon | Custom icon from extension |
| `'start page'` | (no label) | `<HomeIcon />` | Not closable, has storageProviders prop |
| `'resources'` | "Resources" | `<ProjectResourcesIcon />` | - |
| `'ask-ai'` | "Ask AI" | `<RobotIcon />` | Has continueProcessing prop |

**Sources:** [newIDE/app/src/MainFrame/index.js:626-742]()

## Project Lifecycle Management

MainFrame orchestrates the complete project lifecycle from opening to closing.

**Project Loading Flow**

```mermaid
sequenceDiagram
    participant User
    participant MainFrame
    participant StorageProvider
    participant GDProject
    participant EditorTabs
    
    User->>MainFrame: openFromFileMetadata(fileMetadata)
    MainFrame->>StorageProvider: getFileMetadata()
    StorageProvider-->>MainFrame: FileMetadata
    MainFrame->>StorageProvider: loadSerializedProject(fileMetadata)
    StorageProvider-->>MainFrame: Serialized project data
    MainFrame->>GDProject: unserializeFromJSObject(project, data)
    GDProject-->>MainFrame: Loaded project
    MainFrame->>MainFrame: loadFromProject(project, fileMetadata)
    MainFrame->>MainFrame: setState({currentProject, currentFileMetadata})
    MainFrame->>EditorTabs: openEditorTabsFromPersistedState()
    EditorTabs-->>MainFrame: Restored tabs
    MainFrame->>User: Project ready
```

**Sources:** [newIDE/app/src/MainFrame/index.js:1030-1150](), [newIDE/app/src/MainFrame/EditorTabs/UseEditorTabsStateSaving.js:1-200]()

### Key Project Management Methods

| Method | Purpose | Key Actions |
|--------|---------|-------------|
| `openFromFileMetadata()` | Opens a project from storage | Loads serialized data, creates gdProject, updates state |
| `loadFromProject()` | Initializes a loaded project | Updates file metadata, restores editor tabs, checks extensions |
| `closeProject()` | Closes current project | Closes previews, closes editor tabs, deletes project from memory |
| `_saveProject()` | Saves current project | Serializes project, writes to storage provider |
| `_saveProjectAs()` | Saves project to new location | Prompts for location, moves resources if needed |

**Sources:** [newIDE/app/src/MainFrame/index.js:964-1028](), [newIDE/app/src/MainFrame/index.js:1401-1650]()

## Integration with Storage Providers

MainFrame abstracts storage operations through the `StorageProvider` interface, allowing projects to be stored locally, in the cloud, or elsewhere.

**Storage Provider Integration**

```mermaid
graph TB
    MainFrame["MainFrame"]
    
    getStorageProvider["getStorageProvider()"]
    getStorageProviderOperations["getStorageProviderOperations()"]
    
    CloudStorage["CloudStorageProvider"]
    LocalStorage["LocalFileStorageProvider"]
    DownloadStorage["DownloadFileStorageProvider"]
    
    Operations["StorageProviderOperations<br/>onSaveProject()<br/>onOpenWithPicker()"]
    
    MainFrame --> getStorageProvider
    MainFrame --> getStorageProviderOperations
    
    getStorageProvider --> CloudStorage
    getStorageProvider --> LocalStorage
    getStorageProvider --> DownloadStorage
    
    getStorageProviderOperations --> Operations
    
    Operations -.uses.-> CloudStorage
    Operations -.uses.-> LocalStorage
    Operations -.uses.-> DownloadStorage
```

**Sources:** [newIDE/app/src/MainFrame/index.js:341-372](), [newIDE/app/src/ProjectsStorage/index.js:1-200]()

## Editor Tab Persistence

Editor tabs state is persisted per-project to restore the user's workspace when reopening a project.

**Tab State Persistence**

```mermaid
graph LR
    EditorTabs["Current EditorTabsState"]
    
    saveUiSettings["saveUiSettings()"]
    
    PersistedState["EditorTabsPersistedState<br/>left/center/right tabs<br/>currentTab indices"]
    
    PreferencesContext["PreferencesContext<br/>editorStateByProject"]
    
    LocalStorage["localStorage<br/>'gd-preferences'"]
    
    EditorTabs --> saveUiSettings
    saveUiSettings --> PersistedState
    PersistedState --> PreferencesContext
    PreferencesContext --> LocalStorage
    
    LocalStorage -.restore.-> PreferencesContext
    PreferencesContext -.restore.-> PersistedState
    PersistedState -.restore.-> EditorTabs
```

**Sources:** [newIDE/app/src/MainFrame/EditorTabs/EditorTabsHandler.js:380-450](), [newIDE/app/src/MainFrame/EditorTabs/UseEditorTabsStateSaving.js:1-150](), [newIDE/app/src/MainFrame/Preferences/PreferencesContext.js:220-235]()

### Persisted Tab State Structure

When tabs are persisted, only essential information is saved:

```typescript
type EditorTabsPersistedState = {
  left: Array<{
    key: string,           // Unique tab identifier
    tabOptions: Object,    // Scene name, type, etc.
  }>,
  center: Array<{...}>,
  right: Array<{...}>,
  currentTab: {
    left: number,          // Index of active tab
    center: number,
    right: number,
  }
}
```

**Sources:** [newIDE/app/src/MainFrame/EditorTabs/EditorTabsHandler.js:380-400]()

## Snackbar Notifications

MainFrame provides a global snackbar system for displaying temporary notifications to the user.

| Method | Purpose | Parameters |
|--------|---------|------------|
| `_showSnackMessage(message, duration?)` | Displays a notification | message: string, duration: number or null |
| `_replaceSnackMessage(message, duration?)` | Replaces current notification | message: string, duration: number or null |
| `_closeSnackMessage()` | Dismisses notification | None |

The default duration is 3000ms. Setting duration to `null` makes the notification persist until manually dismissed.

**Sources:** [newIDE/app/src/MainFrame/index.js:766-798](), [newIDE/app/src/MainFrame/index.js:246]()

## MainFrame Props and Dependencies

The MainFrame component receives key dependencies through props:

| Prop | Type | Purpose |
|------|------|---------|
| `renderMainMenu` | Function | Renders platform-specific menu (Electron/Web) |
| `renderPreviewLauncher` | Function | Renders preview launcher component |
| `storageProviders` | Array | Available storage providers |
| `resourceMover` | ResourceMover | Handles moving resources between locations |
| `resourceFetcher` | ResourceFetcher | Fetches remote resources |
| `getStorageProviderOperations` | Function | Gets operations for a storage provider |
| `getStorageProvider` | Function | Gets current storage provider |
| `resourceSources` | Array | Available resource sources (asset store, etc.) |
| `resourceExternalEditors` | Array | External editors (Piskel, JFXR, etc.) |
| `renderShareDialog` | Function | Renders share/publish dialog |
| `extensionsLoader` | JsExtensionsLoader | Loads JavaScript extensions |
| `initialFileMetadataToOpen` | FileMetadata | Project to open on startup |

**Sources:** [newIDE/app/src/MainFrame/index.js:341-372]()

## Common MainFrame Operations

### Opening a Scene Editor

When a user clicks on a scene in the Project Manager:

1. `onOpenLayout(sceneName)` is called
2. MainFrame calls `setState()` with updated `editorTabs` state via `openEditorTab()`
3. The `editorTabs` state includes the new scene tab
4. `EditorTabsPane` re-renders with the new tab
5. `renderSceneEditorContainer()` is invoked with scene props
6. The SceneEditor component mounts and initializes

**Sources:** [newIDE/app/src/MainFrame/index.js:1850-1900](), [newIDE/app/src/MainFrame/EditorContainers/SceneEditorContainer.js:1-200]()

### Opening Events for a Scene

When a user opens events for a scene:

1. `onOpenEvents(sceneName)` is called
2. MainFrame determines if events should open in a new tab or reuse existing
3. `openEditorTab()` is called with `kind: 'layout events'`
4. The events editor tab is added to the appropriate pane
5. `renderEventsEditorContainer()` creates the EventsSheet component

**Sources:** [newIDE/app/src/MainFrame/index.js:1900-1950](), [newIDE/app/src/MainFrame/EditorContainers/EventsEditorContainer.js:1-150]()

### Saving the Current Project

When a user triggers save:

1. `_saveProject()` is called
2. If `currentFileMetadata` exists, save to that location
3. Otherwise, call `_saveProjectAs()` to prompt for location
4. Serialize project with `serializeToJSObject(currentProject)`
5. Call storage provider's save method
6. Update `currentFileMetadata` if needed
7. Show success snackbar message

**Sources:** [newIDE/app/src/MainFrame/index.js:1401-1550]()

## Code Entity Reference Table

This table maps conceptual components to their actual code entities:

| Concept | Code Entity | Location |
|---------|-------------|----------|
| Main Frame Component | `MainFrame` | [newIDE/app/src/MainFrame/index.js:374]() |
| Editor Tabs State | `EditorTabsState` | [newIDE/app/src/MainFrame/EditorTabs/EditorTabsHandler.js:37]() |
| Open Editor Tab | `openEditorTab(state, options)` | [newIDE/app/src/MainFrame/EditorTabs/EditorTabsHandler.js:180]() |
| Close Editor Tab | `closeEditorTab(state, tab)` | [newIDE/app/src/MainFrame/EditorTabs/EditorTabsHandler.js:250]() |
| Editor Tab Pane | `EditorTabsPane` | [newIDE/app/src/MainFrame/EditorTabsPane.js:1]() |
| Panes Container | `PanesContainer` | [newIDE/app/src/MainFrame/PanesContainer.js:1]() |
| Scene Editor Renderer | `renderSceneEditorContainer()` | [newIDE/app/src/MainFrame/EditorContainers/SceneEditorContainer.js:1]() |
| Events Editor Renderer | `renderEventsEditorContainer()` | [newIDE/app/src/MainFrame/EditorContainers/EventsEditorContainer.js:1]() |
| Home Page Renderer | `renderHomePageContainer()` | [newIDE/app/src/MainFrame/EditorContainers/HomePage.js:1]() |
| Project Titlebar | `ProjectTitlebar` | [newIDE/app/src/MainFrame/ProjectTitlebar.js:1]() |
| Load Project | `loadFromProject(project, fileMetadata)` | [newIDE/app/src/MainFrame/index.js:1030]() |
| Close Project | `closeProject()` | [newIDE/app/src/MainFrame/index.js:964]() |
| Save Project | `_saveProject()` | [newIDE/app/src/MainFrame/index.js:1401]() |
| Open From File | `openFromFileMetadata(fileMetadata)` | [newIDE/app/src/MainFrame/index.js:1150]() |
| Editor Options | `getEditorOpeningOptions()` | [newIDE/app/src/MainFrame/index.js:626]() |
| Tab Persistence | `saveUiSettings(editorTabs)` | [newIDE/app/src/MainFrame/EditorTabs/EditorTabsHandler.js:380]() |

**Sources:** [newIDE/app/src/MainFrame/index.js:1-2400](), [newIDE/app/src/MainFrame/EditorTabs/EditorTabsHandler.js:1-500]()

---

# Page: Scene Editor

# Scene Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/GDCore/IDE/Events/EventsRemover.cpp
- Core/GDCore/IDE/Events/EventsRemover.h
- newIDE/app/src/EventsFunctionsExtensionEditor/index.js
- newIDE/app/src/EventsFunctionsList/index.js
- newIDE/app/src/EventsSheet/ClipboardKind.js
- newIDE/app/src/EventsSheet/EventsTree/index.js
- newIDE/app/src/EventsSheet/SelectionHandler.js
- newIDE/app/src/EventsSheet/SelectionHandler.spec.js
- newIDE/app/src/EventsSheet/Toolbar.js
- newIDE/app/src/EventsSheet/index.js
- newIDE/app/src/InstancesEditor/InstancesAdder.js
- newIDE/app/src/InstancesEditor/InstancesMover.js
- newIDE/app/src/InstancesEditor/InstancesRenderer/LayerRenderer.js
- newIDE/app/src/InstancesEditor/InstancesRenderer/index.js
- newIDE/app/src/InstancesEditor/InstancesResizer.js
- newIDE/app/src/InstancesEditor/InstancesRotator.js
- newIDE/app/src/InstancesEditor/InstancesSelection.js
- newIDE/app/src/InstancesEditor/InstancesSelection.spec.js
- newIDE/app/src/InstancesEditor/SelectedInstances.js
- newIDE/app/src/InstancesEditor/SelectionRectangle.js
- newIDE/app/src/InstancesEditor/ViewPosition.js
- newIDE/app/src/InstancesEditor/WindowBorder.js
- newIDE/app/src/InstancesEditor/WindowMask.js
- newIDE/app/src/InstancesEditor/index.js
- newIDE/app/src/MainFrame/EditorContainers/HomePage/LearnSection/CoursePage.js
- newIDE/app/src/MainFrame/Preferences/PreferencesContext.js
- newIDE/app/src/MainFrame/Preferences/PreferencesDialog.js
- newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js
- newIDE/app/src/MainFrame/index.js
- newIDE/app/src/ObjectGroupsList/index.js
- newIDE/app/src/ObjectsList/EnumerateObjects.spec.js
- newIDE/app/src/ObjectsList/index.js
- newIDE/app/src/ProjectManager/index.js
- newIDE/app/src/ResourcesList/index.js
- newIDE/app/src/SceneEditor/index.js
- newIDE/app/src/UI/KeyboardShortcuts/index.js
- newIDE/app/src/UI/ListIcon.js
- newIDE/app/src/UI/SortableVirtualizedItemList/ItemRow.js
- newIDE/app/src/UI/SortableVirtualizedItemList/index.js
- newIDE/app/src/Utils/Clipboard.js
- newIDE/app/src/Utils/GridHelpers.js
- newIDE/app/src/Utils/Rectangle.js
- newIDE/app/src/fixtures/TestProject.js

</details>



The Scene Editor is the primary workspace for designing game levels and layouts. It provides a visual canvas for positioning objects (instances), managing layers, and editing scene properties. This document covers the scene editing interface, instance manipulation, and the integration between the visual editor and the underlying data model. For information about editing object properties and behaviors, see [Object Editor](#3.4). For event-driven logic, see [Events Sheet](#3.3).

## Architecture Overview

The Scene Editor is implemented as a React component (`SceneEditor` class) that orchestrates multiple subsystems: the instances editor (visual canvas), property panels, object lists, and layer management. It operates on three types of containers: regular scenes (`gdLayout`), external layouts (`gdExternalLayout`), and custom object scenes (`gdEventsBasedObject`).

**Component Structure: SceneEditor**

```mermaid
graph TB
    subgraph "SceneEditor Component"
        SceneEditor["SceneEditor<br/>class (React.Component)"]
        State["this.state<br/>setupGridOpen, scenePropertiesDialogOpen<br/>editedLayer, editedObjectWithContext<br/>history, instancesEditorSettings"]
        InstancesSelection["this.instancesSelection<br/>InstancesSelection instance"]
        EditorDisplay["this.editorDisplay<br/>SceneEditorsDisplayInterface"]
    end
    
    subgraph "Visual Canvas (InstancesEditor)"
        InstancesEditor["InstancesEditor<br/>class (Component)"]
        PixiRenderer["this.pixiRenderer<br/>PIXI.Renderer"]
        ThreeRenderer["this.threeRenderer<br/>THREE.WebGLRenderer"]
        InstancesRenderer["this.instancesRenderer<br/>InstancesRenderer"]
        ViewPosition["this.viewPosition<br/>ViewPosition"]
    end
    
    subgraph "Manipulation Tools"
        InstancesMover["this.instancesMover<br/>InstancesMover"]
        InstancesResizer["this.instancesResizer<br/>InstancesResizer"]
        InstancesRotator["this.instancesRotator<br/>InstancesRotator"]
        SelectionRectangle["this.selectionRectangle<br/>SelectionRectangle"]
    end
    
    subgraph "UI Panels"
        MosaicDisplay["MosaicEditorsDisplay or<br/>SwipeableDrawerEditorsDisplay"]
        ObjectsList["ObjectsList"]
        PropertiesPanel["InstancePropertiesEditor"]
        LayersList["LayersList"]
        InstancesList["InstancesList"]
    end
    
    subgraph "Data Model (C++ via libGD.js)"
        gdLayout["props.layout<br/>gdLayout"]
        gdInitialInstances["props.initialInstances<br/>gdInitialInstancesContainer"]
        gdLayersContainer["props.layersContainer<br/>gdLayersContainer"]
        gdObjectsContainer["props.objectsContainer<br/>gdObjectsContainer"]
    end
    
    SceneEditor --> State
    SceneEditor --> InstancesSelection
    SceneEditor --> EditorDisplay
    SceneEditor --> InstancesEditor
    
    InstancesEditor --> PixiRenderer
    InstancesEditor --> ThreeRenderer
    InstancesEditor --> InstancesRenderer
    InstancesEditor --> ViewPosition
    InstancesEditor --> InstancesMover
    InstancesEditor --> InstancesResizer
    InstancesEditor --> InstancesRotator
    InstancesEditor --> SelectionRectangle
    
    EditorDisplay --> ObjectsList
    EditorDisplay --> PropertiesPanel
    EditorDisplay --> LayersList
    EditorDisplay --> InstancesList
    
    SceneEditor --> gdLayout
    gdLayout --> gdInitialInstances
    gdLayout --> gdLayersContainer
    SceneEditor --> gdObjectsContainer
    
    InstancesEditor --> gdInitialInstances
    InstancesRenderer --> gdInitialInstances
```

**Sources:** [newIDE/app/src/SceneEditor/index.js:297-353](), [newIDE/app/src/InstancesEditor/index.js:149-191]()

## Game Editor Modes

The Scene Editor supports two distinct editing modes controlled by the `gameEditorMode` prop:

| Mode | Description | Usage |
|------|-------------|-------|
| `instances-editor` | Traditional editor with visual canvas using PIXI.js/Three.js | Default mode for positioning and editing instances |
| `embedded-game` | Live game preview with in-editor manipulation | Allows editing while the game is running for immediate feedback |

The mode switch is handled through the toolbar and affects how instance changes are communicated. In embedded-game mode, changes flow through the preview debugger server via WebSocket messages, while instances-editor mode directly manipulates the data model.

```mermaid
graph LR
    subgraph "instances-editor Mode"
        IE_UI["Visual Canvas<br/>InstancesEditor"]
        IE_Data["gdInitialInstancesContainer<br/>Direct Manipulation"]
        IE_UI -->|"direct updates"| IE_Data
    end
    
    subgraph "embedded-game Mode"
        EG_UI["Embedded Game Frame<br/>Running Game"]
        EG_Data["gdInitialInstancesContainer<br/>Synced Updates"]
        EG_Debugger["PreviewDebuggerServer<br/>WebSocket Communication"]
        EG_UI <-->|"updateInstances<br/>setCameraState"| EG_Debugger
        EG_Debugger <-->|"sync"| EG_Data
    end
    
    Toolbar["Toolbar Toggle<br/>setGameEditorMode"]
    Toolbar -->|"switch"| IE_UI
    Toolbar -->|"switch"| EG_UI
```

**Sources:** [newIDE/app/src/SceneEditor/index.js:185-188](), [newIDE/app/src/SceneEditor/index.js:366-420](), [newIDE/app/src/MainFrame/index.js:217-220]()

## Instances Editor Canvas

The `InstancesEditor` component manages the visual canvas where instances are displayed and manipulated. It initializes both PIXI.js for 2D rendering and optionally THREE.js for 3D objects, depending on the `showObjectInstancesIn3D` preference.

### Rendering Architecture

**InstancesEditor Canvas Initialization and Components**

```mermaid
graph TB
    subgraph "Canvas Initialization (_initializeCanvasAndRenderer)"
        InitCanvas["_initializeCanvasAndRenderer()<br/>Line 209"]
        PixiRenderer["this.pixiRenderer<br/>new PIXI.Renderer()<br/>Line 241 or 259"]
        ThreeRenderer["this.threeRenderer<br/>new THREE.WebGLRenderer()<br/>Line 231"]
        GameCanvas["gameCanvas<br/>HTMLCanvasElement<br/>Line 226 or 270"]
        
        InitCanvas --> PixiRenderer
        InitCanvas --> ThreeRenderer
        InitCanvas --> GameCanvas
    end
    
    subgraph "Container Hierarchy"
        UiContainer["this.uiPixiContainer<br/>new PIXI.Container()<br/>Line 336"]
        BackgroundContainer["this.backgroundPixiContainer<br/>new PIXI.Container()<br/>Line 337"]
        BackgroundArea["this.backgroundArea<br/>new PIXI.Container()<br/>Line 339"]
        
        UiContainer --> BackgroundArea
    end
    
    subgraph "Rendering Components"
        InstancesRenderer["this.instancesRenderer<br/>new InstancesRenderer()<br/>Line 425"]
        LayerRenderer["LayerRenderer instances<br/>One per gdLayer"]
        Grid["this.grid<br/>new Grid()<br/>Line 415"]
        WindowBorder["this.windowBorder<br/>new WindowBorder()<br/>Line 417"]
        WindowMask["this.windowMask<br/>new WindowMask()<br/>Line 418"]
        SelectedInstances["this.selectedInstances<br/>new SelectedInstances()<br/>Line 420"]
        
        InstancesRenderer --> LayerRenderer
        UiContainer --> Grid
        UiContainer --> WindowBorder
        UiContainer --> WindowMask
        UiContainer --> SelectedInstances
    end
    
    subgraph "Interaction Systems"
        PinchHandler["this.pinchHandler<br/>new PinchHandler()<br/>Line 159"]
        CanvasCursor["this.canvasCursor<br/>new CanvasCursor()"]
        KeyboardShortcuts["this.keyboardShortcuts<br/>new KeyboardShortcuts()<br/>Line 218"]
        LongTouchHandler["this.longTouchHandler<br/>new LongTouchHandler()<br/>Line 283"]
        
        BackgroundArea --> PinchHandler
        BackgroundArea --> CanvasCursor
        GameCanvas --> KeyboardShortcuts
        GameCanvas --> LongTouchHandler
    end
```

**Sources:** [newIDE/app/src/InstancesEditor/index.js:209-445](), [newIDE/app/src/InstancesEditor/InstancesRenderer/index.js:27-121]()

### Instance Manipulation Flow

Instance manipulation follows a consistent pattern across move, resize, and rotate operations:

1. **Start Phase**: Record initial state when user begins dragging
2. **Update Phase**: Calculate deltas and apply transformations with grid snapping
3. **End Phase**: Finalize changes and trigger callbacks for history/undo

```mermaid
sequenceDiagram
    participant User
    participant InstancesEditor
    participant Tool as "Mover/Resizer/Rotator"
    participant Selection as "InstancesSelection"
    participant Data as "gdInitialInstance"
    participant History as "History System"
    
    User->>InstancesEditor: Mouse Down on Instance
    InstancesEditor->>Selection: selectInstances()
    InstancesEditor->>Tool: startMove/Resize/Rotate()
    Tool->>Data: Record initial positions/sizes
    
    User->>InstancesEditor: Mouse Move (drag)
    InstancesEditor->>Tool: moveBy() / resizeBy() / rotateBy()
    Tool->>Tool: Apply grid snapping if enabled
    Tool->>Data: Update instance transforms
    InstancesEditor->>InstancesEditor: forceUpdate() to re-render
    
    User->>InstancesEditor: Mouse Up
    InstancesEditor->>Tool: endMove/Resize/Rotate()
    Tool->>InstancesEditor: onInstancesMoved/Resized/Rotated()
    InstancesEditor->>History: saveToHistory()
```

**Sources:** [newIDE/app/src/InstancesEditor/InstancesMover.js:1-152](), [newIDE/app/src/InstancesEditor/InstancesResizer.js:1-298](), [newIDE/app/src/InstancesEditor/InstancesRotator.js:1-104](), [newIDE/app/src/SceneEditor/index.js:1327-1423]()

## Scene Editor State Management

The Scene Editor maintains extensive state for managing dialogs, selections, and editor settings:

### Core State Structure

The `SceneEditor` component maintains state for UI dialogs, edited entities, and editor settings:

| State Property | Type | Purpose |
|----------------|------|---------|
| `setupGridOpen` | boolean | Grid setup dialog visibility (line 313) |
| `scenePropertiesDialogOpen` | boolean | Scene properties dialog (line 314) |
| `layersListOpen` | boolean | Layers list panel visibility (line 315) |
| `editedLayer` | `?gdLayer` | Currently edited layer in LayerEditorDialog (line 318) |
| `editedLayerInitialTab` | `'properties' \| 'effects'` | Initial tab for layer editor (line 319) |
| `editedObjectWithContext` | `?ObjectWithContext` | Object being edited in ObjectEditorDialog (line 321) |
| `variablesEditedInstance` | `?gdInitialInstance` | Instance for variable editing (line 323) |
| `newObjectInstanceSceneCoordinates` | `?[number, number]` | Position for newly created object instance (line 324) |
| `editedGroup` | `?gdObjectGroup` | Object group being edited (line 325) |
| `instancesEditorSettings` | `InstancesEditorSettings` | Grid, snap, zoom, layer settings (line 330) |
| `history` | `HistoryState` | Undo/redo state with max 50 snapshots (line 331) |
| `layoutVariablesDialogOpen` | boolean | Scene variables dialog visibility (line 335) |
| `selectedObjectFolderOrObjectsWithContext` | `Array<ObjectFolderOrObjectWithContext>` | Selected objects in objects list (line 345) |
| `chosenLayer` | string | Currently selected layer name (line 346) |
| `tileMapTileSelection` | `?TileMapTileSelection` | Tilemap painting state (line 343) |
| `lastSelectionType` | `'instance' \| 'object' \| 'layer'` | What was last selected (line 351) |

**Sources:** [newIDE/app/src/SceneEditor/index.js:251-288](), [newIDE/app/src/SceneEditor/index.js:312-353]()

### History System

The Scene Editor implements undo/redo using a snapshot-based history system. Each significant change (move, resize, delete, add) saves the current state of `gdInitialInstancesContainer` to the history stack.

```mermaid
graph LR
    subgraph "User Actions"
        Action["Instance Modified<br/>Move/Resize/Delete/Add"]
    end
    
    subgraph "History Management"
        SaveHistory["saveToHistory()<br/>Serialize Current State"]
        HistoryStack["HistoryState<br/>Array of Snapshots"]
        Undo["undo()<br/>Restore Previous State"]
        Redo["redo()<br/>Restore Next State"]
    end
    
    subgraph "Application"
        UnserializeData["unserializeFromJSObject()<br/>Restore Instances"]
        ForceUpdate["forceUpdate()<br/>Re-render Canvas"]
    end
    
    Action -->|"triggers"| SaveHistory
    SaveHistory -->|"push"| HistoryStack
    
    HistoryStack -->|"canUndo?"| Undo
    HistoryStack -->|"canRedo?"| Redo
    
    Undo --> UnserializeData
    Redo --> UnserializeData
    UnserializeData --> ForceUpdate
```

**Sources:** [newIDE/app/src/SceneEditor/index.js:38-45](), [newIDE/app/src/SceneEditor/index.js:1424-1476](), [newIDE/app/src/Utils/History.js]() (referenced)

## Editor Display Modes

The Scene Editor supports two layout systems selected via `ResponsiveWindowMeasurer` based on screen size:

### MosaicEditorsDisplay

Desktop-optimized layout using `EditorMosaic` with resizable panels. Users drag dividers to resize panels and rearrange the workspace. The toolbar renders `MosaicEditorsDisplayToolbar` with all editing controls.

### SwipeableDrawerEditorsDisplay

Mobile-optimized layout where panels slide in from screen edges. Only one panel visible at a time to maximize canvas space. The toolbar renders `SwipeableDrawerEditorsDisplayToolbar` with panel toggle buttons.

**Layout System Selection and Toolbar Rendering**

```mermaid
graph TB
    subgraph "Desktop - MosaicEditorsDisplay"
        M_Display["MosaicEditorsDisplay<br/>render() returns EditorMosaic"]
        M_EditorMosaic["EditorMosaic<br/>with editors: 'properties',<br/>'objects-list', 'instances-list'<br/>'object-groups-list', 'layers-list'"]
        M_Toolbar["MosaicEditorsDisplayToolbar<br/>Full control toolbar<br/>updateToolbar() line 656"]
        M_Objects["ObjectsList<br/>editorId: 'objects-list'"]
        M_Canvas["InstancesEditor<br/>Center canvas"]
        M_Props["InstancePropertiesEditor<br/>editorId: 'properties'"]
        
        M_Display --> M_EditorMosaic
        M_Display --> M_Toolbar
        M_EditorMosaic --> M_Objects
        M_EditorMosaic --> M_Canvas
        M_EditorMosaic --> M_Props
    end
    
    subgraph "Mobile - SwipeableDrawerEditorsDisplay"
        S_Display["SwipeableDrawerEditorsDisplay<br/>render() returns SwipeableDrawer"]
        S_Canvas["InstancesEditor<br/>Full screen canvas"]
        S_Drawer["SwipeableDrawer<br/>Slide-in panels"]
        S_Toolbar["SwipeableDrawerEditorsDisplayToolbar<br/>Toggle buttons<br/>updateToolbar() line 693"]
        
        S_Display --> S_Canvas
        S_Display --> S_Drawer
        S_Display --> S_Toolbar
    end
    
    ResponsiveWindowMeasurer["ResponsiveWindowMeasurer<br/>windowSize: 'small', 'medium', 'large'"]
    SceneEditor["SceneEditor.render()<br/>Selects display mode<br/>line 1675"]
    
    ResponsiveWindowMeasurer -->|"windowSize"| SceneEditor
    SceneEditor -->|"windowSize === 'small'"| S_Display
    SceneEditor -->|"windowSize !== 'small'"| M_Display
```

**Sources:** [newIDE/app/src/SceneEditor/index.js:651-723](), [newIDE/app/src/SceneEditor/MosaicEditorsDisplay/index.js:1-374](), [newIDE/app/src/SceneEditor/SwipeableDrawerEditorsDisplay/index.js:1-265](), [newIDE/app/src/SceneEditor/index.js:1675-1783]()

## Layer Management and Rendering

Scenes organize instances into layers (`gdLayer`), each with rendering properties and instance collections. The `LayerRenderer` class manages rendering for a single layer, creating a PIXI container or THREE scene depending on layer type (2D, 3D, or 2D+3D).

### Layer Rendering Pipeline

**LayerRenderer Architecture and Instance Rendering**

```mermaid
graph TB
    subgraph "Layer Configuration"
        gdLayer["this.layer: gdLayer<br/>Layer metadata (mutable reference)<br/>line 35"]
        LayerProps["layer.isVisible()<br/>layer.isLightingLayer()<br/>layer.getCameraType()<br/>Visible, Effects, Lighting, 3D"]
    end
    
    subgraph "LayerRenderer (Constructor line 94)"
        LayerRenderer["LayerRenderer instance<br/>Constructed per layer"]
        PixiContainer["this.pixiContainer<br/>new PIXI.Container()<br/>line 175"]
        ThreeGroup["this._threeGroup<br/>new THREE.Group()<br/>line 189"]
        ThreeScene["this._threeScene<br/>new THREE.Scene()<br/>line 190"]
        RenderTexture["this._renderTexture<br/>PIXI.RenderTexture<br/>line 197 (for lighting/2D+3D)"]
    end
    
    subgraph "Instance Rendering"
        Functor["this.instancesRenderer<br/>new gd.InitialInstanceJSFunctor()<br/>line 160"]
        RenderedInstance["RenderedInstance subclass<br/>PIXI DisplayObject"]
        Rendered3DInstance["Rendered3DInstance subclass<br/>THREE Object3D"]
        RenderedInstancesMap["this.renderedInstances<br/>{[ptr]: RenderedInstance}<br/>line 56"]
    end
    
    subgraph "Culling & Optimization"
        ViewBounds["this.viewTopLeft, this.viewBottomRight<br/>Visible rectangle bounds<br/>line 52"]
        IsVisible["_isInstanceVisible()<br/>Frustum culling<br/>line 410"]
        ProfilingCounters["this._basicProfilingCounters<br/>makeBasicProfilingCounters()<br/>line 92"]
    end
    
    gdLayer --> LayerRenderer
    LayerProps --> LayerRenderer
    
    LayerRenderer --> PixiContainer
    LayerRenderer --> ThreeGroup
    LayerRenderer --> ThreeScene
    LayerRenderer --> RenderTexture
    
    LayerRenderer --> Functor
    Functor -->|"invoke(instance)"| RenderedInstance
    Functor -->|"invoke(instance)"| Rendered3DInstance
    
    RenderedInstance --> RenderedInstancesMap
    Rendered3DInstance --> RenderedInstancesMap
    RenderedInstance --> PixiContainer
    Rendered3DInstance --> ThreeGroup
    
    ViewBounds --> IsVisible
    IsVisible --> Functor
    Functor --> ProfilingCounters
```

**Sources:** [newIDE/app/src/InstancesEditor/InstancesRenderer/LayerRenderer.js:27-236](), [newIDE/app/src/InstancesEditor/InstancesRenderer/LayerRenderer.js:410-437]()

### Layer Interaction Model

Each layer can be locked or unlocked. Locked layers prevent selection and modification of instances within that layer. The `LayersList` panel allows toggling layer visibility and lock state.

**Sources:** [newIDE/app/src/SceneEditor/index.js:813-819](), [newIDE/app/src/InstancesEditor/InstancesRenderer/LayerRenderer.js:189-196]()

## Instance Selection System

The `InstancesSelection` class maintains the set of currently selected instances and provides methods for querying and modifying the selection.

### Selection Operations

```mermaid
graph TB
    subgraph "Selection Management"
        InstancesSelection["InstancesSelection<br/>Tracks Selected Instances"]
        SelectionArray["selection: Array&lt;gdInitialInstance&gt;"]
    end
    
    subgraph "Selection Methods"
        SelectInstances["selectInstances()<br/>Replace Selection"]
        SelectInstance["selectInstance()<br/>Add to Selection"]
        UnselectInstance["unselectInstance()<br/>Remove from Selection"]
        ClearSelection["clearSelection()<br/>Empty Selection"]
        GetSelected["getSelectedInstances()<br/>Get Current Selection"]
    end
    
    subgraph "Selection Filters"
        LayerLocks["layersLocks<br/>Filter by Layer Lock"]
        IgnoreSeal["ignoreSeal<br/>Override Sealed State"]
        MultiSelect["multiSelect<br/>Preserve Existing"]
    end
    
    subgraph "Visual Feedback"
        SelectedInstances["SelectedInstances<br/>Draws Selection Handles"]
        SelectionRectangle["SelectionRectangle<br/>Marquee Selection Box"]
    end
    
    InstancesSelection --> SelectionArray
    
    SelectInstances --> LayerLocks
    SelectInstances --> IgnoreSeal
    SelectInstances --> MultiSelect
    
    SelectInstance --> SelectionArray
    UnselectInstance --> SelectionArray
    ClearSelection --> SelectionArray
    GetSelected --> SelectionArray
    
    SelectionArray --> SelectedInstances
    SelectionArray --> SelectionRectangle
```

**Sources:** [newIDE/app/src/InstancesEditor/InstancesSelection.js:1-123](), [newIDE/app/src/InstancesEditor/SelectedInstances.js:1-427](), [newIDE/app/src/InstancesEditor/SelectionRectangle.js:1-145]()

### Selection Constraints

The `selectInstances()` method respects several constraints:

- **Layer Locks**: Instances on locked layers filtered out unless `layersLocks` object indicates layer is unlocked (line 41-44)
- **Sealed Instances**: Instances with `isSealed()` or `isLocked()` are protected from selection unless `ignoreSeal` parameter is true (line 52-54)
- **Multi-select**: If `multiSelect` is true, new instances are added to selection; otherwise, selection is replaced (line 63-67)

**Sources:** [newIDE/app/src/InstancesEditor/InstancesSelection.js:29-85]()

## Integration with Hot Reload

The Scene Editor integrates with the Hot Reload system to push live updates to running game previews without restarting. Changes to instances, objects, and global variables are communicated via `PreviewDebuggerServer`.

### Hot Reload Communication Flow

**SceneEditor to Running Game Preview**

```mermaid
sequenceDiagram
    participant SE as "SceneEditor"
    participant Methods as "_sendHotReload Methods"
    participant HRP as "HotReloadPreviewButton"
    participant PDS as "PreviewDebuggerServer"
    participant Game as "Running Game Preview"
    participant RT as "gdjs.RuntimeScene"
    
    SE->>SE: User modifies instances
    SE->>Methods: _sendHotReloadAllInstances()<br/>line 1598
    Methods->>HRP: hotReloadInstancesFromInitialInstances()
    HRP->>PDS: sendMessage('hotReload.create/update/delete')
    
    PDS->>Game: WebSocket Message<br/>hotReload payload
    
    Game->>RT: processHotReloadMessage()
    RT->>RT: addObjectsToScene()<br/>removeObjectsFromScene()<br/>updateInstance()
    
    RT-->>Game: Instances updated in runtime
    Game-->>PDS: Acknowledgment (optional)
    
    Note over SE,Methods: Other hot reload methods:<br/>_sendHotReloadAllGlobalObjects() line 1626<br/>_sendHotReloadAllGlobalVariables() line 1651
```

**Sources:** [newIDE/app/src/SceneEditor/index.js:1598-1625](), [newIDE/app/src/SceneEditor/index.js:1626-1649](), [newIDE/app/src/SceneEditor/index.js:1651-1683](), [newIDE/app/src/HotReload/HotReloadPreviewButton.js:1-301]()

## Objects and Instances Relationship

The Scene Editor bridges the gap between objects (templates) and instances (placed occurrences):

### Object-Instance Data Flow

```mermaid
graph LR
    subgraph "Object Definition"
        gdObjectsContainer["gdObjectsContainer<br/>Scene or Global Objects"]
        gdObject["gdObject<br/>Template with Type & Properties"]
        ObjectEditor["ObjectEditor<br/>Edit Object Definition"]
    end
    
    subgraph "Instance Placement"
        ObjectsList["ObjectsList<br/>Drag Object to Canvas"]
        InstancesAdder["InstancesAdder<br/>Create Instance from Object"]
        gdInitialInstance["gdInitialInstance<br/>Position, Size, Angle, Layer"]
    end
    
    subgraph "Instance Rendering"
        RenderedInstance["RenderedInstance<br/>Visual Representation"]
        ObjectsRenderingService["ObjectsRenderingService<br/>Create Renderer for Type"]
    end
    
    gdObjectsContainer --> gdObject
    gdObject --> ObjectEditor
    
    ObjectsList -->|"drag & drop"| InstancesAdder
    gdObject -->|"template"| InstancesAdder
    InstancesAdder --> gdInitialInstance
    
    gdInitialInstance --> RenderedInstance
    gdObject --> ObjectsRenderingService
    ObjectsRenderingService -->|"creates"| RenderedInstance
```

**Sources:** [newIDE/app/src/SceneEditor/index.js:1687-1714](), [newIDE/app/src/InstancesEditor/InstancesAdder.js:1-197](), [newIDE/app/src/ObjectsList/index.js:604-674]()

## Viewport and Camera Controls

The `ViewPosition` class manages the camera position and zoom level for the scene canvas. It provides methods for scrolling, zooming, and converting between screen and scene coordinates.

### Coordinate Systems

| System | Description |
|--------|-------------|
| Scene Coordinates | World-space positions where instances are placed (e.g., x=100, y=200) |
| Canvas Coordinates | Pixel coordinates on the HTML canvas element |
| View Transform | Applies zoom and pan to convert scene → canvas coordinates |

```mermaid
graph TB
    subgraph "ViewPosition Class"
        ViewX["viewX, viewY<br/>Camera Center Position"]
        ZoomFactor["zoomFactor<br/>Zoom Level (0.1 to 10)"]
        Dimensions["width, height<br/>Canvas Size"]
    end
    
    subgraph "Coordinate Conversion"
        ToCanvas["toCanvasCoordinates()<br/>Scene → Canvas"]
        ToScene["toSceneCoordinates()<br/>Canvas → Scene"]
        GetRect["getViewBounds()<br/>Visible Rectangle"]
    end
    
    subgraph "Camera Operations"
        Scroll["scrollBy(dx, dy)<br/>Pan Camera"]
        Zoom["setZoomFactor(factor)<br/>Zoom In/Out"]
        FitInstances["scrollTo(x, y)<br/>Center on Point"]
    end
    
    ViewX --> ToCanvas
    ZoomFactor --> ToCanvas
    Dimensions --> ToCanvas
    
    ViewX --> ToScene
    ZoomFactor --> ToScene
    Dimensions --> ToScene
    
    ToCanvas --> GetRect
    ToScene --> GetRect
    
    Scroll --> ViewX
    Zoom --> ZoomFactor
    FitInstances --> ViewX
```

**Sources:** [newIDE/app/src/InstancesEditor/ViewPosition.js:1-173](), [newIDE/app/src/InstancesEditor/index.js:700-749]()

## Keyboard Shortcuts and Interactions

The Scene Editor implements comprehensive keyboard shortcuts via `UseSceneEditorCommands` hook and `KeyboardShortcuts` class:

### Shortcut Categories

| Category | Shortcuts | Implementation |
|----------|-----------|----------------|
| **Clipboard** | Ctrl/Cmd+C, Ctrl/Cmd+X, Ctrl/Cmd+V | `copySelection()`, `cutSelection()`, `paste()` (lines 1130-1157) |
| **History** | Ctrl/Cmd+Z, Ctrl/Cmd+Y/Shift+Z | `undo()`, `redo()` (lines 1424-1476) |
| **Selection** | Delete, Backspace | `deleteSelection()` (line 1158) |
| **Movement** | Arrow keys (Shift = 5x) | `moveSelection(dx, dy)` via `InstancesMover` (lines 1477-1513) |
| **Zoom** | Ctrl/Cmd + Scroll, +/- keys, Numpad +/- | `setZoomFactor()` (lines 1515-1558) |
| **Tools** | Space, Middle Mouse | Toggle pan mode in `InstancesEditor` |
| **Layers** | Shift+1/2/3 | `onShift1/2/3` callbacks (lines 1563-1590) |

**Shortcut Registration**

Commands are registered in `UseSceneEditorCommands` (lines 32-245) and dispatched by `instancesEditorShortcutsCallbacks` prop passed to `InstancesEditor`.

**Sources:** [newIDE/app/src/SceneEditor/index.js:1130-1247](), [newIDE/app/src/SceneEditor/UseSceneEditorCommands.js:32-245](), [newIDE/app/src/UI/KeyboardShortcuts/index.js:1-280]()

## Grid and Snapping System

The Scene Editor provides a visual grid and snapping functionality to assist with precise instance placement:

### Grid Configuration

```mermaid
graph TB
    subgraph "Grid Settings"
        GridEnabled["instancesEditorSettings.grid<br/>Show Grid"]
        SnapEnabled["instancesEditorSettings.snap<br/>Snap to Grid"]
        GridWidth["instancesEditorSettings.gridWidth<br/>Grid Cell Width"]
        GridHeight["instancesEditorSettings.gridHeight<br/>Grid Cell Height"]
    end
    
    subgraph "Grid Display"
        GridComponent["Grid Component<br/>PIXI Graphics"]
        DrawGrid["Draws Grid Lines<br/>Based on ViewPosition"]
    end
    
    subgraph "Snapping Logic"
        RoundPositions["roundPositionsToGrid()<br/>Snap Coordinates"]
        RoundForResize["roundPositionForResizing()<br/>Snap During Resize"]
        SnapOverride["KeyboardShortcuts.shouldNotSnapToGrid()<br/>Alt Key Disables"]
    end
    
    GridEnabled --> GridComponent
    GridWidth --> DrawGrid
    GridHeight --> DrawGrid
    
    SnapEnabled --> RoundPositions
    GridWidth --> RoundPositions
    GridHeight --> RoundPositions
    
    RoundPositions --> SnapOverride
    RoundForResize --> SnapOverride
```

**Sources:** [newIDE/app/src/SceneEditor/index.js:787-793](), [newIDE/app/src/Utils/GridHelpers.js:1-95](), [newIDE/app/src/InstancesEditor/index.js:415-418]()

## External Layout Support

The Scene Editor can edit external layouts, which are reusable scene fragments that can be instantiated in multiple scenes. The editing interface is identical, but the data source is a `gdExternalLayout` instead of `gdLayout`.

**Sources:** [newIDE/app/src/SceneEditor/index.js:193-194](), [newIDE/app/src/MainFrame/EditorContainers/ExternalLayoutEditorContainer.js]() (referenced)

## Tilemap Painting Integration

For tilemap objects, the Scene Editor provides a painting mode where clicking on the canvas paints tiles instead of selecting instances:

```mermaid
graph LR
    subgraph "Tilemap Painting"
        TileSelection["tileMapTileSelection<br/>Selected Tile Info"]
        PaintingPreview["TileMapPaintingPreview<br/>Preview Before Placement"]
        ClickInterceptor["ClickInterceptor<br/>Intercepts Canvas Clicks"]
    end
    
    subgraph "Painting Actions"
        LeftClick["Left Click<br/>Paint Tile"]
        RightClick["Right Click<br/>Erase Tile"]
        Drag["Drag<br/>Paint Multiple"]
    end
    
    TileSelection --> PaintingPreview
    PaintingPreview --> ClickInterceptor
    
    ClickInterceptor --> LeftClick
    ClickInterceptor --> RightClick
    ClickInterceptor --> Drag
    
    LeftClick --> UpdateTileMap["Update TileMap Instance<br/>Modify Tile Data"]
    RightClick --> UpdateTileMap
    Drag --> UpdateTileMap
```

**Sources:** [newIDE/app/src/SceneEditor/index.js:285](), [newIDE/app/src/InstancesEditor/TileMapPaintingPreview.js:1-231](), [newIDE/app/src/InstancesEditor/ClickInterceptor.js]() (referenced)

---

# Page: Instances Editor and Rendering

# Instances Editor and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- newIDE/app/src/InstancesEditor/InstancesAdder.js
- newIDE/app/src/InstancesEditor/InstancesMover.js
- newIDE/app/src/InstancesEditor/InstancesRenderer/LayerRenderer.js
- newIDE/app/src/InstancesEditor/InstancesRenderer/index.js
- newIDE/app/src/InstancesEditor/InstancesResizer.js
- newIDE/app/src/InstancesEditor/InstancesRotator.js
- newIDE/app/src/InstancesEditor/InstancesSelection.js
- newIDE/app/src/InstancesEditor/InstancesSelection.spec.js
- newIDE/app/src/InstancesEditor/SelectedInstances.js
- newIDE/app/src/InstancesEditor/SelectionRectangle.js
- newIDE/app/src/InstancesEditor/ViewPosition.js
- newIDE/app/src/InstancesEditor/WindowBorder.js
- newIDE/app/src/InstancesEditor/WindowMask.js
- newIDE/app/src/InstancesEditor/index.js
- newIDE/app/src/UI/KeyboardShortcuts/index.js
- newIDE/app/src/Utils/GridHelpers.js
- newIDE/app/src/Utils/Rectangle.js

</details>



The Instances Editor is the visual canvas component that displays and allows manipulation of object instances in a scene or layout. It provides the core interactive editing experience for positioning, resizing, rotating, and selecting instances on a 2D or 3D canvas. For event-based programming logic, see [Events Sheet](#3.3). For object configuration and behaviors, see [Object Editor](#3.4).

## Purpose and Scope

This system handles:
- Rendering object instances using PIXI.js (2D) and Three.js (3D)
- Coordinate transformations between canvas and scene space
- Interactive instance manipulation (move, resize, rotate)
- Selection visualization and management
- Grid snapping and alignment
- Layer-based rendering with Z-ordering
- 2D+3D hybrid rendering support

Sources: [newIDE/app/src/InstancesEditor/index.js:1-100]()

## Component Architecture

The InstancesEditor is structured as a React component that orchestrates multiple rendering and interaction subsystems.

```mermaid
graph TB
    InstancesEditor["InstancesEditor<br/>(index.js)"]
    
    subgraph "Rendering System"
        InstancesRenderer["InstancesRenderer<br/>(InstancesRenderer/index.js)"]
        LayerRenderer["LayerRenderer[]<br/>(LayerRenderer.js)"]
        RenderedInstance["RenderedInstance<br/>(from ObjectsRenderingService)"]
    end
    
    subgraph "Coordinate System"
        ViewPosition["ViewPosition<br/>(ViewPosition.js)"]
    end
    
    subgraph "Interaction Tools"
        SelectedInstances["SelectedInstances<br/>(SelectedInstances.js)"]
        InstancesMover["InstancesMover<br/>(InstancesMover.js)"]
        InstancesResizer["InstancesResizer<br/>(InstancesResizer.js)"]
        InstancesRotator["InstancesRotator<br/>(InstancesRotator.js)"]
        SelectionRectangle["SelectionRectangle<br/>(SelectionRectangle.js)"]
    end
    
    subgraph "Visual Elements"
        Grid["Grid<br/>(Grid.js)"]
        WindowBorder["WindowBorder<br/>(WindowBorder.js)"]
        WindowMask["WindowMask<br/>(WindowMask.js)"]
        Background["Background<br/>(Background.js)"]
    end
    
    subgraph "Input Handling"
        KeyboardShortcuts["KeyboardShortcuts<br/>(KeyboardShortcuts/index.js)"]
        PinchHandler["PinchHandler<br/>(PinchHandler.js)"]
        CanvasCursor["CanvasCursor<br/>(CanvasCursor.js)"]
    end
    
    InstancesEditor --> InstancesRenderer
    InstancesEditor --> ViewPosition
    InstancesEditor --> SelectedInstances
    InstancesEditor --> InstancesMover
    InstancesEditor --> InstancesResizer
    InstancesEditor --> InstancesRotator
    InstancesEditor --> SelectionRectangle
    InstancesEditor --> Grid
    InstancesEditor --> WindowBorder
    InstancesEditor --> KeyboardShortcuts
    
    InstancesRenderer --> LayerRenderer
    LayerRenderer --> RenderedInstance
    
    SelectedInstances --> InstancesResizer
    SelectedInstances --> InstancesRotator
    InstancesMover --> ViewPosition
    InstancesResizer --> ViewPosition
```

Sources: [newIDE/app/src/InstancesEditor/index.js:149-241](), [newIDE/app/src/InstancesEditor/InstancesRenderer/index.js:24-104]()

## Core Components

### InstancesEditor

The main React component managing the canvas and all editor subsystems.

**Key responsibilities:**
- Canvas initialization with PIXI.js and Three.js renderers
- Orchestration of all subsystems
- Event handling and delegation
- Animation frame loop management

**Initialization flow:**

```mermaid
graph TD
    ComponentMount["componentDidMount()"]
    InitCanvas["_initializeCanvasAndRenderer()"]
    CreateRenderers["Create PIXI/THREE renderers"]
    CreateContainers["Create PIXI containers:<br/>uiPixiContainer<br/>backgroundPixiContainer"]
    InitViewPosition["Initialize ViewPosition"]
    MountEditors["_mountEditorComponents()"]
    StartRender["_renderScene()"]
    
    ComponentMount --> InitCanvas
    InitCanvas --> CreateRenderers
    CreateRenderers --> CreateContainers
    CreateContainers --> InitViewPosition
    InitViewPosition --> MountEditors
    MountEditors --> StartRender
```

Sources: [newIDE/app/src/InstancesEditor/index.js:193-445]()

**Rendering modes:**

The editor supports two rendering configurations:

| Mode | Description | Renderers Used |
|------|-------------|----------------|
| 2D Only | Traditional 2D scene editing | PIXI.Renderer only |
| 2D+3D | Hybrid rendering for 3D objects | PIXI.Renderer + THREE.WebGLRenderer sharing GL context |

When `showObjectInstancesIn3D` is enabled, both renderers share the same WebGL context:

Sources: [newIDE/app/src/InstancesEditor/index.js:227-256]()

### InstancesRenderer

Manages rendering of all instances across multiple layers.

**Key responsibilities:**
- Layer-based rendering organization
- Coordination between PIXI.js and Three.js rendering
- Instance culling and visibility management
- Profiling counter aggregation

```mermaid
graph LR
    subgraph "InstancesRenderer"
        LayerRenderers["layersRenderers<br/>{string: LayerRenderer}"]
        PixiContainer["pixiContainer<br/>(interaction only)"]
        InstanceMeasurer["instanceMeasurer<br/>(interface)"]
    end
    
    subgraph "Per Layer"
        LayerRenderer1["LayerRenderer<br/>(layer 'Base')"]
        LayerRenderer2["LayerRenderer<br/>(layer 'UI')"]
    end
    
    LayerRenderers --> LayerRenderer1
    LayerRenderers --> LayerRenderer2
    
    InstanceMeasurer --> LayerRenderer1
    InstanceMeasurer --> LayerRenderer2
```

Sources: [newIDE/app/src/InstancesEditor/InstancesRenderer/index.js:24-180]()

### LayerRenderer

Renders all instances on a single layer, handling both 2D and 3D objects.

**Key properties:**

| Property | Type | Purpose |
|----------|------|---------|
| `renderedInstances` | `{[number]: RenderedInstance}` | Map of instance ptr to renderer |
| `pixiContainer` | `PIXI.Container` | Container for 2D rendering |
| `_threeScene` | `THREE.Scene` | Scene for 3D objects |
| `_threeGroup` | `THREE.Group` | Group for 3D instance objects |
| `_threeCamera` | `THREE.PerspectiveCamera` | Camera for 3D rendering |
| `_renderTexture` | `PIXI.RenderTexture` | Texture for 2D layer in 3D space |

Sources: [newIDE/app/src/InstancesEditor/InstancesRenderer/LayerRenderer.js:27-93]()

**3D Rendering Setup:**

For layers with 3D objects, LayerRenderer creates a complete Three.js scene:

```mermaid
graph TB
    Setup["_setup3dRendering()"]
    ThreeScene["Create THREE.Scene<br/>(Y-axis mirrored)"]
    ThreeGroup["Create THREE.Group<br/>(rotation order ZYX)"]
    Light["Add HemisphereLight"]
    Camera["Create PerspectiveCamera"]
    RenderTexture["Create PIXI.RenderTexture"]
    PlaneGeometry["Create THREE.PlaneGeometry"]
    PlaneMesh["Create THREE.Mesh<br/>(displays 2D layer)"]
    
    Setup --> ThreeScene
    ThreeScene --> ThreeGroup
    ThreeScene --> Light
    ThreeScene --> Camera
    ThreeScene --> RenderTexture
    RenderTexture --> PlaneGeometry
    PlaneGeometry --> PlaneMesh
    ThreeScene --> PlaneMesh
```

Sources: [newIDE/app/src/InstancesEditor/InstancesRenderer/LayerRenderer.js:604-712]()

## Coordinate Systems

The editor maintains two coordinate systems with transformations managed by `ViewPosition`.

### Coordinate Spaces

| Space | Description | Units | Origin |
|-------|-------------|-------|--------|
| Scene | Game world coordinates | Game units | Scene-defined |
| Canvas | Screen pixel coordinates | Pixels | Top-left of canvas |

### ViewPosition

Handles all coordinate transformations and camera positioning.

**Key methods:**

```mermaid
graph LR
    subgraph "Transformations"
        ToScene["toSceneCoordinates(x,y)<br/>[number,number]"]
        ToCanvas["toCanvasCoordinates(x,y)<br/>[number,number]"]
        ToSceneScale["toSceneScale(a)<br/>number"]
        ToCanvasScale["toCanvasScale(a)<br/>number"]
    end
    
    subgraph "State"
        ViewX["viewX<br/>(scene center X)"]
        ViewY["viewY<br/>(scene center Y)"]
        ZoomFactor["zoomFactor<br/>(from settings)"]
        Width["width"]
        Height["height"]
    end
    
    ViewX --> ToScene
    ViewY --> ToScene
    ZoomFactor --> ToScene
    Width --> ToScene
    Height --> ToScene
    
    ViewX --> ToCanvas
    ViewY --> ToCanvas
    ZoomFactor --> ToCanvas
    Width --> ToCanvas
    Height --> ToCanvas
```

Sources: [newIDE/app/src/InstancesEditor/ViewPosition.js:16-120]()

**Transformation formulas:**

Scene to Canvas:
```
canvasX = (sceneX - viewX) * zoomFactor + width/2
canvasY = (sceneY - viewY) * zoomFactor + height/2
```

Canvas to Scene:
```
sceneX = (canvasX - width/2) / zoomFactor + viewX
sceneY = (canvasY - height/2) / zoomFactor + viewY
```

Sources: [newIDE/app/src/InstancesEditor/ViewPosition.js:68-120]()

**PIXI and Three.js transformations:**

ViewPosition applies transformations differently for 2D and 3D rendering:

```mermaid
graph TB
    subgraph "PIXI Transformation"
        PixiContainer["PIXI.Container"]
        PixiPosition["position.x/y = -view * zoom + size/2"]
        PixiScale["scale.x/y = zoom"]
    end
    
    subgraph "THREE Transformation"
        ThreeCamera["THREE.Camera"]
        CameraPosition["position.x/y = view coordinates"]
        CameraZ["position.z = computed from FOV"]
        PlaneMesh["Plane Mesh"]
        PlaneScale["scale matches canvas size"]
    end
    
    PixiContainer --> PixiPosition
    PixiContainer --> PixiScale
    
    ThreeCamera --> CameraPosition
    ThreeCamera --> CameraZ
    PlaneMesh --> PlaneScale
```

Sources: [newIDE/app/src/InstancesEditor/ViewPosition.js:153-194]()

## Rendering Pipeline

The rendering pipeline executes on each animation frame, updating both 2D and 3D content.

### Render Loop

```mermaid
sequenceDiagram
    participant RAF as requestAnimationFrame
    participant IE as InstancesEditor
    participant IR as InstancesRenderer
    participant LR as LayerRenderer
    participant PIXI as PIXI.Renderer
    participant THREE as THREE.WebGLRenderer
    
    RAF->>IE: _renderScene()
    IE->>PIXI: Clear background
    IE->>IR: render()
    
    loop For each layer
        IR->>LR: render()
        LR->>LR: _computeViewBounds()
        LR->>LR: iterateOverInstancesWithZOrdering()
        
        alt 3D Mode
            LR->>PIXI: renderOnPixiRenderTexture()
            LR->>LR: updateThreePlaneTextureFromPixiRenderTexture()
            LR->>THREE: render(threeScene, threeCamera)
        else 2D Mode
            IR->>PIXI: render(layerContainer)
        end
    end
    
    IR->>PIXI: render(uiPixiContainer)
    IE->>RAF: Schedule next frame
```

Sources: [newIDE/app/src/InstancesEditor/index.js:1316-1425](), [newIDE/app/src/InstancesEditor/InstancesRenderer/index.js:194-354]()

### Instance Rendering

Each instance is rendered through a functor callback:

```mermaid
graph TD
    IterateInstances["iterateOverInstancesWithZOrdering()"]
    InvokeFunctor["instancesRenderer.invoke(instancePtr)"]
    GetOrCreate["getOrCreateRendererOfInstance()"]
    CheckVisibility["_isInstanceVisible()"]
    UpdateInstance["renderedInstance.update()"]
    UpdateZOrder["Update zOrder property"]
    AddToThree["Add to THREE.Group if 3D"]
    
    IterateInstances --> InvokeFunctor
    InvokeFunctor --> GetOrCreate
    GetOrCreate --> CheckVisibility
    CheckVisibility --> UpdateInstance
    UpdateInstance --> UpdateZOrder
    UpdateZOrder --> AddToThree
```

Sources: [newIDE/app/src/InstancesEditor/InstancesRenderer/LayerRenderer.js:163-235]()

### Culling

Instances outside the view are hidden to improve performance:

**View bounds calculation:**
- Compute visible area in scene coordinates
- Add 1000px margin to handle cursor movement and 3D object bounds
- Store as `viewTopLeft` and `viewBottomRight`

**Visibility check:**
- Get instance AABB (Axis-Aligned Bounding Box)
- Test if AABB intersects with view bounds
- Set `pixiObject.visible` and `threeObject.visible` accordingly

Sources: [newIDE/app/src/InstancesEditor/InstancesRenderer/LayerRenderer.js:547-596]()

## Instance Manipulation

The editor provides interactive tools for transforming instances.

### Selection System

**InstancesSelection** tracks selected instances:

```mermaid
graph TB
    Selection["InstancesSelection<br/>(array of gdInitialInstance)"]
    
    subgraph "Selection Operations"
        SelectSingle["selectInstance(instance, multiSelect)"]
        SelectMultiple["selectInstances(instances[])"]
        Unselect["unselectInstance(instance)"]
        Clear["clearSelection()"]
    end
    
    subgraph "Filters"
        LayerLocks["layersLocks: {string: boolean}"]
        SealedCheck["Check instance.isSealed()"]
    end
    
    Selection --> SelectSingle
    Selection --> SelectMultiple
    Selection --> Unselect
    Selection --> Clear
    
    SelectSingle --> LayerLocks
    SelectSingle --> SealedCheck
```

Sources: [newIDE/app/src/InstancesEditor/InstancesSelection.js:7-129]()

**SelectedInstances** renders selection visualization:

- Blue/red rectangles around selected instances
- Resize handles at 8 positions (corners and edges)
- Rotate handle above selection
- Hit areas for interaction

Sources: [newIDE/app/src/InstancesEditor/SelectedInstances.js:73-421]()

### InstancesMover

Handles translation of instances with grid snapping.

**Move operation:**

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Moving: startMove(startX, startY)
    Moving --> Moving: moveBy(deltaX, deltaY)
    Moving --> Idle: endMove()
    
    note right of Moving
        - Store initial positions
        - Accumulate deltas
        - Calculate magnet corner
        - Round to grid
        - Update instance positions
    end note
```

Sources: [newIDE/app/src/InstancesEditor/InstancesMover.js:7-171]()

**Grid snapping logic:**

The mover identifies the "magnet corner" based on the grabbing position:
1. Determine which corner is nearest to the initial grab point
2. Apply cumulative delta to that corner
3. Round the corner to grid
4. Offset all instances by the rounded delta

This keeps the corner under the cursor aligned to the grid while maintaining relative positions.

Sources: [newIDE/app/src/InstancesEditor/InstancesMover.js:73-149]()

### InstancesResizer

Handles scaling instances from 8 grab handles.

**Resize grabbing locations:**

| Location | X Movement | Y Movement | Shape |
|----------|-----------|-----------|-------|
| TopLeft | Yes | Yes | Square |
| TopRight | Yes | Yes | Square |
| BottomLeft | Yes | Yes | Square |
| BottomRight | Yes | Yes | Square |
| Top | No | Yes | Rectangle |
| Bottom | No | Yes | Rectangle |
| Left | Yes | No | Rectangle |
| Right | Yes | No | Rectangle |

Sources: [newIDE/app/src/InstancesEditor/InstancesResizer.js:7-43]()

**Resize algorithm:**

```mermaid
graph TD
    StartResize["resizeBy(deltaX, deltaY, location)"]
    GetSelection["Get selection AABB"]
    RoundGrabPos["Round grab position to grid"]
    CalcScale["Calculate scaleX, scaleY"]
    CheckProportional["Proportional resize?"]
    CheckRotated["Any rotated instances?"]
    MatchScales["Match scaleX = scaleY"]
    ClampScale["Clamp to minimum scale"]
    ApplyTransform["Transform each instance"]
    
    StartResize --> GetSelection
    GetSelection --> RoundGrabPos
    RoundGrabPos --> CalcScale
    CalcScale --> CheckProportional
    CheckProportional --> CheckRotated
    CheckRotated --> MatchScales
    MatchScales --> ClampScale
    ClampScale --> ApplyTransform
```

Sources: [newIDE/app/src/InstancesEditor/InstancesResizer.js:136-372]()

**Rotation handling:**

For instances rotated by 90° or 270°, the resizer swaps X and Y scale factors to account for the rotated coordinate system while maintaining the visual resize direction.

Sources: [newIDE/app/src/InstancesEditor/InstancesResizer.js:316-347]()

### InstancesRotator

Handles rotation of instances around a fixed point.

**Rotation state:**

```mermaid
graph LR
    subgraph "Initial State"
        InitialAngles["_instanceAngles<br/>{ptr: angle}"]
        InitialPositions["_instancePositions<br/>{ptr: {x,y}}"]
        InitialAABBs["_instanceAABBs<br/>{ptr: Rectangle}"]
        FixedPoint["_fixedPoint<br/>[x,y] (selection center)"]
    end
    
    subgraph "Rotation State"
        TotalDeltaX["totalDeltaX"]
        TotalDeltaY["totalDeltaY"]
    end
    
    subgraph "Computed"
        NewAngle["New angle from atan2"]
        NewPosition["Rotate position around fixed point"]
    end
    
    TotalDeltaX --> NewAngle
    TotalDeltaY --> NewAngle
    InitialAngles --> NewAngle
    
    FixedPoint --> NewPosition
    InitialPositions --> NewPosition
    InitialAABBs --> NewPosition
```

Sources: [newIDE/app/src/InstancesEditor/InstancesRotator.js:5-150]()

**Proportional rotation:**

When shift is pressed, angles snap to 15° increments:
```
proportionalAngle = round(angle / 15) * 15
```

Sources: [newIDE/app/src/InstancesEditor/InstancesRotator.js:32-43]()

## Event Handling

User interactions are processed through multiple event handlers.

### Mouse and Touch Events

```mermaid
graph TB
    subgraph "Background Events"
        MouseDown["_onDownBackground()"]
        MouseUp["_onUpBackground()"]
        MouseMove["_onMouseMove()"]
        PanMove["_onPanMove()"]
        PanEnd["_onPanEnd()"]
    end
    
    subgraph "Instance Events"
        InstanceClick["_onInstanceClicked()"]
        InstanceDown["_onDownInstance()"]
        InstanceUp["_onUpInstance()"]
        InstanceMove["_onMoveInstance()"]
        InstanceDouble["_onInstanceDoubleClicked()"]
    end
    
    subgraph "Actions"
        StartSelection["Start selection rectangle"]
        MoveInstances["Move selected instances"]
        SelectInstance["Select instance"]
        OpenProperties["Open instance properties"]
    end
    
    MouseDown --> StartSelection
    PanMove --> MoveInstances
    InstanceClick --> SelectInstance
    InstanceDouble --> OpenProperties
```

Sources: [newIDE/app/src/InstancesEditor/index.js:1490-1883]()

### Keyboard Shortcuts

**KeyboardShortcuts** manages modifier keys and shortcuts:

| Key | Action | Modifier Check |
|-----|--------|----------------|
| Arrow Keys | Move selection | `onMove` |
| Delete/Backspace | Delete selection | `onDelete` |
| Ctrl/Cmd+C | Copy | `onCopy` |
| Ctrl/Cmd+V | Paste | `onPaste` |
| Ctrl/Cmd+D | Duplicate | `onDuplicate` |
| Ctrl/Cmd+Z | Undo | `onUndo` |
| Ctrl/Cmd+Shift+Z | Redo | `onRedo` |
| Space | Pan view | `shouldMoveView()` |
| Shift | Multi-select / Proportional resize | `shouldMultiSelect()` |
| Alt | Disable grid snap | `shouldNotSnapToGrid()` |

Sources: [newIDE/app/src/UI/KeyboardShortcuts/index.js:35-378]()

### Interaction Modes

The editor switches between interaction modes based on modifier keys and mouse buttons:

```mermaid
stateDiagram-v2
    [*] --> Default
    Default --> SelectionRect: Shift+Drag on background
    Default --> PanView: Space held or middle mouse
    Default --> MoveInstances: Drag on instance
    Default --> ResizeInstances: Drag resize handle
    Default --> RotateInstances: Drag rotate handle
    
    SelectionRect --> Default: Release
    PanView --> Default: Release space/middle mouse
    MoveInstances --> Default: Release
    ResizeInstances --> Default: Release
    RotateInstances --> Default: Release
```

Sources: [newIDE/app/src/InstancesEditor/index.js:1490-1883]()

## Grid and Snapping

Grid snapping is controlled by `InstancesEditorSettings` and implemented in `GridHelpers`.

**Grid types:**

| Type | Description | Snap Behavior |
|------|-------------|---------------|
| `rectangular` | Standard orthogonal grid | Round to nearest grid intersection |
| `isometric` | Diamond-shaped grid | Round to diamond cell center (half-cells) |

Sources: [newIDE/app/src/Utils/GridHelpers.js:35-101]()

**Snap operations:**

```mermaid
graph TD
    CheckSettings["Check snap && grid enabled"]
    CheckAlt["Check Alt key (disable snap)"]
    GetPosition["Get position to snap"]
    RoundPos["roundPositionsToGrid()"]
    IsometricCheck{"Grid type?"}
    RectSnap["Round to grid cell"]
    IsoSnap["Round to half-cell<br/>(avoiding odd-sum cells)"]
    
    CheckSettings --> CheckAlt
    CheckAlt --> GetPosition
    GetPosition --> RoundPos
    RoundPos --> IsometricCheck
    IsometricCheck -->|rectangular| RectSnap
    IsometricCheck -->|isometric| IsoSnap
```

Sources: [newIDE/app/src/Utils/GridHelpers.js:5-131]()

## 2D+3D Hybrid Rendering

When `showObjectInstancesIn3D` is enabled, the editor uses a hybrid rendering approach.

### Shared WebGL Context

Both PIXI.js and Three.js share the same WebGL context:

```mermaid
graph TB
    Canvas["HTMLCanvasElement"]
    ThreeRenderer["THREE.WebGLRenderer"]
    PixiRenderer["PIXI.Renderer"]
    GLContext["Shared WebGLRenderingContext"]
    
    Canvas --> ThreeRenderer
    ThreeRenderer --> GLContext
    GLContext --> PixiRenderer
    PixiRenderer --> Canvas
```

Sources: [newIDE/app/src/InstancesEditor/index.js:231-254]()

### Layer Rendering Process

For layers with both 2D and 3D objects:

```mermaid
sequenceDiagram
    participant LR as LayerRenderer
    participant PIXI as PIXI.Renderer
    participant RT as RenderTexture
    participant THREE as THREE.WebGLRenderer
    participant Plane as Plane Mesh
    
    LR->>PIXI: Reset state
    LR->>PIXI: renderOnPixiRenderTexture()
    PIXI->>RT: Render 2D layer
    
    LR->>LR: updateThreePlaneTextureFromPixiRenderTexture()
    LR->>Plane: Set texture = RT WebGL texture
    
    LR->>PIXI: Reset state
    LR->>THREE: Reset state
    LR->>THREE: render(threeScene, threeCamera)
    THREE->>Plane: Render plane with 2D texture
    THREE->>THREE: Render 3D objects
```

Sources: [newIDE/app/src/InstancesRenderer/index.js:289-330](), [newIDE/app/src/InstancesEditor/InstancesRenderer/LayerRenderer.js:749-804]()

### Texture Sharing

The 2D rendering is made available to Three.js by sharing the internal WebGL texture:

```javascript
// Get PixiJS internal WebGL texture
const glTexture = renderTexture.baseTexture._glTextures[pixiRenderer.CONTEXT_UID];

// Share with Three.js by setting internal reference
const threeTexture = threeRenderer.properties.get(threePlaneTexture);
threeTexture.__webglTexture = glTexture.texture;
```

Sources: [newIDE/app/src/InstancesEditor/InstancesRenderer/LayerRenderer.js:786-804]()

## Performance Considerations

The rendering system includes several optimization strategies:

**Culling:**
- Instances outside view bounds are set to `visible = false`
- 1000px margin added to view bounds for edge cases
- Reduces PIXI/Three.js rendering load

**FPS Limiting:**
- Active editing: 60 FPS
- Idle: 10 FPS
- Interactions trigger fps limiter

**State Management:**
- WebGL state reset between PIXI/Three.js renders
- Prevents state bleed and rendering artifacts

**Profiling:**
- BasicProfilingCounters track rendering times per object type
- Visible in ProfilerBar when enabled

Sources: [newIDE/app/src/InstancesEditor/index.js:154](), [newIDE/app/src/InstancesEditor/InstancesRenderer/LayerRenderer.js:565-596](), [newIDE/app/src/InstancesEditor/InstancesRenderer/BasicProfilingCounters.js]()

---

# Page: Events Sheet

# Events Sheet

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/GDCore/IDE/Events/EventsRemover.cpp
- Core/GDCore/IDE/Events/EventsRemover.h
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
- newIDE/app/src/ProjectManager/index.js
- newIDE/app/src/ResourcesList/index.js
- newIDE/app/src/SceneEditor/index.js
- newIDE/app/src/UI/ListIcon.js
- newIDE/app/src/UI/SortableVirtualizedItemList/ItemRow.js
- newIDE/app/src/UI/SortableVirtualizedItemList/index.js
- newIDE/app/src/Utils/Clipboard.js
- newIDE/app/src/fixtures/TestProject.js

</details>



## Purpose and Scope

The Events Sheet is GDevelop's visual programming editor where users create game logic using a condition-action event system. It provides a graphical interface for building game behavior without writing code, allowing users to add events, conditions, and actions through a tree-based interface with inline editing, drag-and-drop, and comprehensive selection/clipboard operations.

For information about scene editing and object placement, see [Scene Editor](#3.2). For managing event-based functions and behaviors, see [Events Functions Extension Editor](#3.7).

## Architecture Overview

The Events Sheet is composed of several interconnected systems that manage rendering, editing, selection, and history.

```mermaid
graph TB
    subgraph "EventsSheet Component"
        EventsSheetMain["EventsSheetComponentWithoutHandle<br/>Main orchestrator"]
        State["State<br/>eventsHistory, selection, editedInstruction,<br/>searchResults, inlineEditing"]
        Toolbar["Toolbar<br/>Add event, undo/redo, search buttons"]
    end
    
    subgraph "Event Rendering"
        EventsTree["EventsTree<br/>Virtualized tree rendering"]
        EventContainer["EventContainer<br/>Per-event wrapper"]
        EventComponent["EventComponent<br/>Event-specific rendering<br/>(StandardEvent, CommentEvent, etc.)"]
        EventsRenderingService["EventsRenderingService<br/>Maps event types to components"]
    end
    
    subgraph "Editing System"
        InstructionEditorDialog["InstructionEditorDialog<br/>Modal for editing instructions"]
        InstructionEditorMenu["InstructionEditorMenu<br/>Inline instruction picker"]
        InlineParameterEditor["InlineParameterEditor<br/>Edit parameters in-place"]
        EventTextDialog["EventTextDialog<br/>Text-based event editing"]
    end
    
    subgraph "Selection & Clipboard"
        SelectionHandler["SelectionHandler<br/>getInitialSelection, selectEvent,<br/>selectInstruction"]
        ClipboardKind["ClipboardKind<br/>copySelectionToClipboard,<br/>pasteEventsFromClipboardInSelection"]
    end
    
    subgraph "History System"
        HistoryState["HistoryState<br/>undo, redo, canUndo, canRedo,<br/>saveToHistory"]
    end
    
    subgraph "Search System"
        SearchPanel["SearchPanel<br/>UI for search/replace"]
        EventsSearcher["EventsSearcher<br/>Search logic implementation"]
    end
    
    EventsSheetMain --> State
    EventsSheetMain --> Toolbar
    EventsSheetMain --> EventsTree
    EventsSheetMain --> InstructionEditorDialog
    EventsSheetMain --> SearchPanel
    
    EventsTree --> EventContainer
    EventContainer --> EventComponent
    EventsRenderingService --> EventComponent
    
    EventsSheetMain --> SelectionHandler
    EventsSheetMain --> ClipboardKind
    EventsSheetMain --> HistoryState
    
    SearchPanel --> EventsSearcher
    
    State --> SelectionHandler
    State --> HistoryState
```

**Sources:** [newIDE/app/src/EventsSheet/index.js:1-2000](), [newIDE/app/src/EventsSheet/EventsTree/index.js:1-300](), [newIDE/app/src/EventsSheet/SelectionHandler.js:1-100]()

## Component Structure

### Main EventsSheet Component

The `EventsSheetComponentWithoutHandle` class manages the overall state and orchestrates all sub-components:

```mermaid
graph LR
    Props["Props<br/>events: gdEventsList<br/>project, scope<br/>objectsContainer<br/>onOpenExternalEvents<br/>onOpenLayout"]
    
    State["State<br/>eventsHistory: HistoryState<br/>selection: SelectionState<br/>editedInstruction<br/>editedParameter<br/>showSearchPanel<br/>searchResults"]
    
    Refs["Refs<br/>_eventsTree: EventsTreeInterface<br/>_eventSearcher: EventsSearcher<br/>_searchPanel: SearchPanelInterface"]
    
    Methods["Key Methods<br/>addNewEvent()<br/>openInstructionEditor()<br/>deleteSelection()<br/>copySelection()<br/>pasteEventsOrInstructions()<br/>undo() / redo()"]
    
    Props --> EventsSheetComponent
    State --> EventsSheetComponent
    Refs --> EventsSheetComponent
    Methods --> EventsSheetComponent
    
    EventsSheetComponent["EventsSheetComponentWithoutHandle"]
```

**Sources:** [newIDE/app/src/EventsSheet/index.js:238-273](), [newIDE/app/src/EventsSheet/index.js:275-318]()

### EventsTree and Rendering

The `EventsTree` component handles the virtualized rendering of events using `react-sortable-tree`:

| Component | Purpose | Key Properties |
|-----------|---------|----------------|
| `EventsTree` | Main tree container with virtualization | `events: gdEventsList`, `selection: SelectionState`, drag-and-drop handlers |
| `EventContainer` | Wraps individual events, reports height | `event: gdBaseEvent`, `eventsHeightsCache`, event callbacks |
| `EventComponent` | Event-type-specific rendering | Varies by event type (StandardEvent, GroupEvent, etc.) |
| `EventHeightsCache` | Caches rendered heights for virtualization | `setEventHeight()`, `getEventHeight()` |

The `EventsRenderingService` maps event types to their rendering components:

```mermaid
graph LR
    EventType["Event Type String"]
    Service["EventsRenderingService<br/>getEventComponent()"]
    
    StandardEvent["StandardEvent<br/>Conditions + Actions"]
    CommentEvent["CommentEvent<br/>Text comment"]
    GroupEvent["GroupEvent<br/>Folder with sub-events"]
    ForEachEvent["ForEachEvent<br/>Loop over objects"]
    WhileEvent["WhileEvent<br/>Loop with condition"]
    LinkEvent["LinkEvent<br/>Link to external events"]
    
    EventType --> Service
    Service --> StandardEvent
    Service --> CommentEvent
    Service --> GroupEvent
    Service --> ForEachEvent
    Service --> WhileEvent
    Service --> LinkEvent
```

**Sources:** [newIDE/app/src/EventsSheet/EventsTree/index.js:279-400](), [newIDE/app/src/EventsSheet/EventsTree/EventsRenderingService.js:1-100]()

## Data Model

Events are represented using the C++ `gdEventsList` and `gdBaseEvent` classes exposed through WebAssembly bindings.

### Event Hierarchy

```mermaid
graph TB
    EventsList["gdEventsList<br/>Ordered list of events"]
    
    BaseEvent["gdBaseEvent<br/>Base class"]
    
    StandardEvent["BuiltinCommonInstructions::Standard<br/>conditions, actions, sub-events"]
    CommentEvent["BuiltinCommonInstructions::Comment<br/>text comment"]
    GroupEvent["BuiltinCommonInstructions::Group<br/>named folder with sub-events"]
    ForEachEvent["BuiltinCommonInstructions::ForEach<br/>object iteration"]
    WhileEvent["BuiltinCommonInstructions::While<br/>loop with conditions"]
    RepeatEvent["BuiltinCommonInstructions::Repeat<br/>fixed iteration count"]
    LinkEvent["BuiltinCommonInstructions::Link<br/>reference to external events"]
    
    EventsList --> BaseEvent
    BaseEvent --> StandardEvent
    BaseEvent --> CommentEvent
    BaseEvent --> GroupEvent
    BaseEvent --> ForEachEvent
    BaseEvent --> WhileEvent
    BaseEvent --> RepeatEvent
    BaseEvent --> LinkEvent
    
    StandardEvent --> Conditions["gdInstructionsList<br/>conditions"]
    StandardEvent --> Actions["gdInstructionsList<br/>actions"]
    StandardEvent --> SubEvents["gdEventsList<br/>sub-events"]
```

### Instruction Structure

Each instruction (condition or action) is represented by `gdInstruction`:

```mermaid
graph LR
    Instruction["gdInstruction"]
    
    Type["getType()<br/>e.g., 'Delete', 'SetX'"]
    Parameters["getParameter(index)<br/>Array of parameter values"]
    SubInstructions["getSubInstructions()<br/>Nested instructions list"]
    Inverted["isInverted()<br/>Negates condition"]
    
    Instruction --> Type
    Instruction --> Parameters
    Instruction --> SubInstructions
    Instruction --> Inverted
```

**Sources:** [newIDE/app/src/EventsSheet/index.js:1-50](), [Core/GDCore/Events/Event.h:1-100]()

## Selection System

The selection system tracks which events, instructions, and instruction lists are currently selected.

### SelectionState Structure

```typescript
type SelectionState = {
  selectedInstructions: Array<InstructionContextWithEventContext>,
  selectedInstructionsLists: Array<InstructionsListContext>,
  selectedEvents: Array<EventContext>
}
```

### Selection Contexts

```mermaid
graph TB
    EventContext["EventContext<br/>eventsList: gdEventsList<br/>event: gdBaseEvent<br/>indexInList: number<br/>projectScopedContainersAccessor"]
    
    InstructionContext["InstructionContext<br/>isCondition: boolean<br/>instrsList: gdInstructionsList<br/>instruction: gdInstruction<br/>indexInList: number"]
    
    InstructionsListContext["InstructionsListContext<br/>isCondition: boolean<br/>instrsList: gdInstructionsList"]
    
    ParameterContext["ParameterContext<br/>...InstructionContext<br/>parameterIndex: number<br/>domEvent"]
    
    InstructionContextWithEventContext["InstructionContextWithEventContext<br/>...InstructionContext<br/>eventContext: EventContext"]
```

### Selection Operations

| Function | Purpose | Parameters |
|----------|---------|------------|
| `selectEvent` | Add/replace event in selection | `selection: SelectionState`, `eventContext: EventContext`, `multiSelect: boolean` |
| `selectInstruction` | Add/replace instruction in selection | `selection: SelectionState`, `instructionContext: InstructionContextWithEventContext`, `multiSelect: boolean` |
| `clearSelection` | Remove all selections | `selection: SelectionState` |
| `isEventSelected` | Check if event is selected | `selection: SelectionState`, `event: gdBaseEvent` |
| `getSelectedEvents` | Get array of selected events | `selection: SelectionState` |
| `getSelectedInstructions` | Get array of selected instructions | `selection: SelectionState` |

**Sources:** [newIDE/app/src/EventsSheet/SelectionHandler.js:1-200](), [newIDE/app/src/EventsSheet/SelectionHandler.js:50-100]()

## History and Undo System

The Events Sheet maintains an undo/redo history using a snapshot-based approach.

```mermaid
graph LR
    HistoryState["HistoryState<br/>currentPosition: number<br/>history: Array<Snapshot>"]
    
    Snapshot["Snapshot<br/>Serialized gdEventsList<br/>+ selection positions"]
    
    saveToHistory["saveToHistory()<br/>Create new snapshot"]
    undo["undo()<br/>Restore previous snapshot"]
    redo["redo()<br/>Restore next snapshot"]
    canUndo["canUndo()<br/>Check if undo available"]
    canRedo["canRedo()<br/>Check if redo available"]
    
    HistoryState --> Snapshot
    HistoryState --> saveToHistory
    HistoryState --> undo
    HistoryState --> redo
    HistoryState --> canUndo
    HistoryState --> canRedo
```

### Saving to History

Changes are saved to history with an action type indicator:

```typescript
_saveChangesToHistory(
  actionType: RevertableActionType, // 'ADD' | 'DELETE' | 'EDIT' | 'MOVE'
  positions: {
    positionsBeforeAction: Array<EventContext>,
    positionAfterAction: Array<EventContext>
  }
)
```

The history uses `serializeToJSObject` to create snapshots of the `gdEventsList`, allowing efficient restoration on undo/redo.

**Sources:** [newIDE/app/src/Utils/History.js:1-200](), [newIDE/app/src/EventsSheet/index.js:800-900]()

## Event Creation and Editing

### Adding Events

The event creation flow follows this pattern:

```mermaid
sequenceDiagram
    participant User
    participant Toolbar
    participant EventsSheet
    participant EventsList as gdEventsList
    participant EventsTree
    
    User->>Toolbar: Click "Add Event"
    Toolbar->>EventsSheet: onAddEvent(type)
    EventsSheet->>EventsSheet: _addNewEvent(type, context)
    EventsSheet->>EventsList: insertNewEvent(project, type, index)
    EventsList-->>EventsSheet: newEvent
    EventsSheet->>EventsTree: forceEventsUpdate()
    EventsTree->>EventsTree: Re-render with new event
    EventsSheet->>EventsSheet: _saveChangesToHistory('ADD')
```

The `addNewEvent` method determines insertion position based on selection:

1. If an event is selected → insert after it
2. If an instruction is selected → insert after its parent event
3. If nothing selected → insert at end of list

**Sources:** [newIDE/app/src/EventsSheet/index.js:535-622](), [newIDE/app/src/EventsSheet/Toolbar.js:1-200]()

### Editing Instructions

Instructions are edited through the `InstructionEditorDialog` or inline `InstructionEditorMenu`:

```mermaid
graph TB
    Click["User clicks instruction<br/>or 'Add' button"]
    
    OpenEditor["openInstructionEditor()<br/>Set editedInstruction state"]
    
    Dialog["InstructionEditorDialog<br/>Full modal editor"]
    Menu["InstructionEditorMenu<br/>Inline dropdown picker"]
    
    Choose["User selects instruction type<br/>and fills parameters"]
    
    Save["closeInstructionEditor(true)<br/>Apply changes to gdInstruction"]
    
    History["_saveChangesToHistory('EDIT')"]
    
    Click --> OpenEditor
    OpenEditor --> Dialog
    OpenEditor --> Menu
    Dialog --> Choose
    Menu --> Choose
    Choose --> Save
    Save --> History
```

The editor maintains a cloned copy of the instruction being edited in state:

```typescript
editedInstruction: {
  isCondition: boolean,
  instruction: ?gdInstruction, // Cloned copy
  instrsList: ?gdInstructionsList,
  indexInList: ?number,
  eventContext: ?EventContext
}
```

**Sources:** [newIDE/app/src/EventsSheet/index.js:697-774](), [newIDE/app/src/EventsSheet/InstructionEditor/InstructionEditorDialog.js:1-300]()

## Clipboard Operations

The Events Sheet supports copying and pasting both events and instructions using a typed clipboard system.

### Clipboard Architecture

```mermaid
graph TB
    ClipboardModule["Clipboard module<br/>Set/get clipboard with kind"]
    
    EventsClipboard["EVENTS_CLIPBOARD_KIND<br/>Serialized events array"]
    ActionsClipboard["ACTIONS_CLIPBOARD_KIND<br/>Serialized actions array"]
    ConditionsClipboard["CONDITIONS_CLIPBOARD_KIND<br/>Serialized conditions array"]
    
    Copy["copySelectionToClipboard()<br/>Serialize selected items"]
    Paste["pasteEventsFromClipboardInSelection()<br/>Deserialize and insert"]
    
    ClipboardModule --> EventsClipboard
    ClipboardModule --> ActionsClipboard
    ClipboardModule --> ConditionsClipboard
    
    Copy --> ClipboardModule
    ClipboardModule --> Paste
```

### Copy/Paste Flow

| Operation | Selection Type | Clipboard Kind | Target |
|-----------|---------------|----------------|--------|
| Copy events | Events selected | `EVENTS_CLIPBOARD_KIND` | Inserts after selected event or at cursor |
| Copy instructions | Instructions selected (conditions) | `CONDITIONS_CLIPBOARD_KIND` | Inserts into condition list |
| Copy instructions | Instructions selected (actions) | `ACTIONS_CLIPBOARD_KIND` | Inserts into action list |

The paste operation handles three scenarios:

1. **Paste events**: Deserializes events and inserts after selection or at end
2. **Paste instructions into instruction**: Inserts at instruction's position
3. **Paste instructions into instruction list**: Appends to list

**Sources:** [newIDE/app/src/EventsSheet/ClipboardKind.js:1-200](), [newIDE/app/src/EventsSheet/index.js:1200-1400]()

## Search and Replace

The search system allows finding and replacing text across all events.

```mermaid
graph TB
    SearchPanel["SearchPanel<br/>UI controls for search/replace"]
    
    EventsSearcher["EventsSearcher<br/>Performs actual search"]
    
    searchInEvents["searchInEvents()<br/>Find matching events"]
    replaceInEvents["replaceInEvents()<br/>Replace text in events"]
    
    State["EventsSheet.state<br/>searchResults: Array<gdBaseEvent><br/>searchFocusOffset: number"]
    
    Highlight["EventsTree highlights<br/>matching events"]
    
    SearchPanel --> EventsSearcher
    EventsSearcher --> searchInEvents
    EventsSearcher --> replaceInEvents
    searchInEvents --> State
    State --> Highlight
```

### Search Inputs

```typescript
type SearchInEventsInputs = {
  searchInSelection: boolean,
  searchText: string,
  matchCase: boolean,
  searchInActions: boolean,
  searchInConditions: boolean,
  searchInEventStrings: boolean
}

type ReplaceInEventsInputs = {
  ...SearchInEventsInputs,
  replaceText: string,
  projectScopedContainersAccessor: ProjectScopedContainersAccessor
}
```

The `EventsSearcher` class traverses the event tree and matches against instruction types, parameter values, and event-specific strings (like comment text or group names).

**Sources:** [newIDE/app/src/EventsSheet/SearchPanel.js:1-300](), [newIDE/app/src/EventsSheet/EventsSearcher.js:1-400]()

## Inline Editing

The Events Sheet supports inline editing of parameters and event text.

```mermaid
graph LR
    ParameterClick["User clicks parameter"]
    
    InlineEditor["InlineParameterEditor<br/>Popover with input field"]
    
    State["EventsSheet.state<br/>inlineEditing: boolean<br/>editingParameter: ParameterContext"]
    
    Apply["onParameterClick()<br/>Update instruction parameter"]
    
    ParameterClick --> State
    State --> InlineEditor
    InlineEditor --> Apply
    Apply --> UpdateEvent["forceEventsUpdate()"]
```

Inline editing preferences control behavior:

| Preference | Values | Effect |
|------------|--------|--------|
| `eventsSheetCancelInlineParameter` | `'apply'` or `'cancel'` | What happens on Escape key |
| `backdropClickBehavior` | `'nothing'`, `'apply'`, `'cancel'` | What happens when clicking outside |

**Sources:** [newIDE/app/src/EventsSheet/InlineParameterEditor.js:1-400](), [newIDE/app/src/EventsSheet/index.js:1600-1800]()

## Toolbar Integration

The `Toolbar` component provides quick access to common operations:

```mermaid
graph LR
    ToolbarButtons["Toolbar Buttons"]
    
    AddStandard["Add Event<br/>onAddStandardEvent()"]
    AddSub["Add Sub-Event<br/>onAddSubEvent()"]
    AddComment["Add Comment<br/>onAddCommentEvent()"]
    AddVariable["Add Local Variable<br/>onAddLocalVariable()"]
    Delete["Delete<br/>onRemove()"]
    Undo["Undo<br/>undo()"]
    Redo["Redo<br/>redo()"]
    Search["Search<br/>onToggleSearchPanel()"]
    
    ToolbarButtons --> AddStandard
    ToolbarButtons --> AddSub
    ToolbarButtons --> AddComment
    ToolbarButtons --> AddVariable
    ToolbarButtons --> Delete
    ToolbarButtons --> Undo
    ToolbarButtons --> Redo
    ToolbarButtons --> Search
```

Toolbar buttons are enabled/disabled based on current selection state:

- `canAddSubEvent`: Requires event or instruction selection where sub-events are allowed
- `canAddLocalVariable`: Requires selection in an event that supports local variables (e.g., ForEach, While)
- `canToggleEventDisabled`: Requires executable event selection
- `canUndo/canRedo`: Based on history state

**Sources:** [newIDE/app/src/EventsSheet/Toolbar.js:1-200](), [newIDE/app/src/EventsSheet/index.js:384-422]()

## Keyboard Shortcuts

The Events Sheet implements comprehensive keyboard shortcut handling:

| Shortcut | Action | Method |
|----------|--------|--------|
| `Ctrl/Cmd+C` | Copy selection | `copySelection()` |
| `Ctrl/Cmd+X` | Cut selection | `cutSelection()` |
| `Ctrl/Cmd+V` | Paste | `pasteEventsOrInstructions()` |
| `Delete/Backspace` | Delete selection | `deleteSelection()` |
| `Ctrl/Cmd+F` | Toggle search panel | `_toggleSearchPanel()` |
| `Escape` | Close search panel | `_closeSearchPanel()` |
| `Ctrl/Cmd+Z` | Undo | `undo()` |
| `Ctrl/Cmd+Shift+Z` | Redo | `redo()` |
| `Ctrl/Cmd++` | Zoom in | `onZoomEvent('IN')` |
| `Ctrl/Cmd+-` | Zoom out | `onZoomEvent('OUT')` |

Shortcuts are only active when not in inline editing mode or editing dialogs.

**Sources:** [newIDE/app/src/EventsSheet/index.js:247-265](), [newIDE/app/src/UI/KeyboardShortcuts.js:1-200]()

## Integration with Project Structure

The Events Sheet integrates with other GDevelop systems:

```mermaid
graph TB
    EventsSheet["EventsSheet"]
    
    ProjectData["Project Data<br/>gdProject<br/>gdLayout/gdExternalEvents<br/>gdObjectsContainer"]
    
    Scope["EventsScope<br/>projectScopedContainersAccessor<br/>Provides context for expressions"]
    
    ExternalEvents["External Events<br/>onOpenExternalEvents(name)"]
    
    ExternalLayouts["External Layouts<br/>onOpenLayout(name)"]
    
    ResourceManager["Resource Management<br/>resourceManagementProps"]
    
    ExtensionsLoader["Events Functions Extensions<br/>Available actions/conditions"]
    
    EventsSheet --> ProjectData
    EventsSheet --> Scope
    EventsSheet --> ExternalEvents
    EventsSheet --> ExternalLayouts
    EventsSheet --> ResourceManager
    EventsSheet --> ExtensionsLoader
```

### Opening External Content

When a `Link` event references external events or an instruction references a layout, the Events Sheet callbacks to the parent:

- `onOpenExternalEvents(name: string)`: Opens external events in a new tab
- `onOpenLayout(name: string)`: Opens scene for layout-based instructions

**Sources:** [newIDE/app/src/EventsSheet/index.js:133-160](), [newIDE/app/src/InstructionOrExpression/EventsScope.js:1-200]()

## Preferences and Settings

The Events Sheet respects several user preferences:

| Preference | Type | Effect |
|------------|------|--------|
| `eventsSheetShowObjectThumbnails` | boolean | Show/hide object thumbnails in instructions |
| `eventsSheetUseAssignmentOperators` | boolean | Display `=`, `+=`, etc. for variable operations |
| `eventsSheetZoomLevel` | number | Font size for events (14-50px) |
| `eventsSheetIndentScale` | number | Indentation width multiplier |
| `showEffectParameterNames` | boolean | Show parameter names in effect instructions |
| `eventsSheetCancelInlineParameter` | string | Inline editing cancel behavior |

**Sources:** [newIDE/app/src/MainFrame/Preferences/PreferencesContext.js:178-236](), [newIDE/app/src/EventsSheet/index.js:1-100]()

## Event Function Extraction

Users can extract selected events into reusable event functions:

```mermaid
sequenceDiagram
    participant User
    participant EventsSheet
    participant Dialog as EventsFunctionExtractorDialog
    participant Extension as EventsFunctionsExtension
    
    User->>EventsSheet: Select events & click "Extract"
    EventsSheet->>EventsSheet: Serialize selected events
    EventsSheet->>Dialog: Open with serializedEventsToExtract
    Dialog->>User: Prompt for function name & parameters
    User->>Dialog: Configure function
    Dialog->>Extension: Create new EventsFunction
    Extension->>Extension: Deserialize events into function
    Dialog->>EventsSheet: onCreateEventsFunction(extension, function)
    EventsSheet->>EventsSheet: Replace events with function call
```

This allows code reuse and better organization of complex event logic.

**Sources:** [newIDE/app/src/EventsSheet/EventsFunctionExtractor/EventsFunctionExtractorDialog.js:1-300](), [newIDE/app/src/EventsSheet/index.js:1800-2000]()

---

# Page: Object Editor

# Object Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/GDCore/Extensions/Builtin/SpriteExtension/Sprite.h
- newIDE/app/src/AiGeneration/UseEnsureExtensionInstalled.js
- newIDE/app/src/AssetStore/ExtensionStore/ExtensionsSearchDialog.js
- newIDE/app/src/AssetStore/ExtensionStore/InstallExtension.js
- newIDE/app/src/AssetStore/ExtensionStore/UseExtensionUpdates.js
- newIDE/app/src/BehaviorsEditor/NewBehaviorDialog.js
- newIDE/app/src/BehaviorsEditor/index.js
- newIDE/app/src/ObjectEditor/Editors/Cube3DEditor.js
- newIDE/app/src/ObjectEditor/Editors/SpriteEditor/SpritesList.js
- newIDE/app/src/ObjectEditor/Editors/SpriteEditor/Utils/SpriteObjectHelper.js
- newIDE/app/src/ObjectEditor/Editors/SpriteEditor/Utils/SpriteObjectHelper.spec.js
- newIDE/app/src/ObjectEditor/Editors/SpriteEditor/index.js
- newIDE/app/src/ObjectEditor/ObjectEditorDialog.js
- newIDE/app/src/PlatformSpecificAssetsEditor/ImageResizer.js
- newIDE/app/src/ProjectManager/InstalledExtensionDetails.js
- newIDE/app/src/ResourcesList/ResourceSelector.js
- newIDE/app/src/ResourcesList/ResourceSelectorWithThumbnail.js
- newIDE/app/src/UI/SemiControlledAutoComplete.js

</details>



The Object Editor is the dialog-based subsystem responsible for configuring object properties, behaviors, variables, and effects. It provides a tabbed interface where users can modify object-specific settings (via specialized editors for each object type), attach and configure behaviors, define object variables, and apply visual effects.

For information about object *instances* in scenes, see [Instances Editor and Rendering](#3.2.1). For behavior discovery and installation, see [Asset and Extension Store](#6.3).

## Architecture Overview

The Object Editor follows a registry pattern where specialized property editors are registered for each object type. The main `ObjectEditorDialog` component orchestrates tabs and delegates property editing to type-specific editors.

### Component Structure

```mermaid
graph TB
    subgraph "Dialog Container"
        OED["ObjectEditorDialog<br/>(ObjectEditorDialog.js)"]
        InnerDialog["InnerDialog Component"]
    end
    
    subgraph "Tab System"
        Tabs["Tabs Component<br/>properties, behaviors, variables, effects"]
    end
    
    subgraph "Properties Tab"
        EditorService["ObjectsEditorService<br/>(registration)"]
        SpriteEditor["SpriteEditor<br/>(SpriteEditor/index.js)"]
        Cube3DEditor["Cube3DEditor"]
        Model3DEditor["Model3DEditor"]
        OtherEditors["Other Type-Specific Editors"]
    end
    
    subgraph "Behaviors Tab"
        BehaviorsEditor["BehaviorsEditor<br/>(BehaviorsEditor/index.js)"]
        BehaviorConfigEditor["BehaviorConfigurationEditor"]
        NewBehaviorDialog["NewBehaviorDialog"]
    end
    
    subgraph "Variables Tab"
        VariablesList["VariablesList"]
    end
    
    subgraph "Effects Tab"
        EffectsList["EffectsList"]
    end
    
    OED --> InnerDialog
    InnerDialog --> Tabs
    Tabs --> SpriteEditor
    Tabs --> Cube3DEditor
    Tabs --> Model3DEditor
    Tabs --> OtherEditors
    Tabs --> BehaviorsEditor
    Tabs --> VariablesList
    Tabs --> EffectsList
    
    EditorService -.registers.-> SpriteEditor
    EditorService -.registers.-> Cube3DEditor
    EditorService -.registers.-> Model3DEditor
    
    BehaviorsEditor --> BehaviorConfigEditor
    BehaviorsEditor --> NewBehaviorDialog
```

**Sources:** [newIDE/app/src/ObjectEditor/ObjectEditorDialog.js:1-521](), [newIDE/app/src/ObjectEditor/Editors/SpriteEditor/index.js:1-359](), [newIDE/app/src/BehaviorsEditor/index.js:1-881]()

### Data Flow and State Management

```mermaid
graph LR
    subgraph "Input"
        ParentEditor["Parent Editor<br/>(SceneEditor, ProjectManager)"]
        gdObject["gdObject<br/>(C++ object via WebAssembly)"]
    end
    
    subgraph "ObjectEditorDialog"
        Serializer["useSerializableObjectCancelableEditor<br/>Tracks changes"]
        State["Local State<br/>objectName, currentTab, flags"]
    end
    
    subgraph "Specialized Editors"
        TypeEditor["Type-Specific Editor<br/>(e.g., SpriteEditor)"]
        ObjectConfig["objectConfiguration<br/>(gdObjectConfiguration)"]
        Properties["Properties/Resources"]
    end
    
    subgraph "Output"
        onApply["onApply()<br/>Commits changes"]
        onRename["onRename()<br/>Renames object"]
        Refactorer["WholeProjectRefactorer<br/>Updates references"]
    end
    
    ParentEditor --> gdObject
    gdObject --> Serializer
    Serializer --> State
    State --> TypeEditor
    TypeEditor --> ObjectConfig
    ObjectConfig --> Properties
    
    TypeEditor --> onApply
    onApply --> Refactorer
    onApply --> onRename
```

**Sources:** [newIDE/app/src/ObjectEditor/ObjectEditorDialog.js:125-202](), [newIDE/app/src/Utils/SerializableObjectCancelableEditor.js]()

## ObjectEditorDialog Component

The main dialog uses the `useSerializableObjectCancelableEditor` hook to track changes and enable cancellation. It manages tabs and coordinates between different editing subsystems.

### Dialog Structure

| Tab | Component | Purpose |
|-----|-----------|---------|
| Properties | Type-specific editor (e.g., `SpriteEditor`) | Edit object-type-specific properties like animations, resources, dimensions |
| Behaviors | `BehaviorsEditor` | Attach and configure behaviors that add functionality to objects |
| Variables | `VariablesList` | Define object-scoped variables |
| Effects | `EffectsList` | Apply and configure visual effects (only for objects with EffectCapability) |

The dialog state includes:
- `currentTab`: Active tab selection
- `objectName`: Editable object name (validated on change)
- `hasResourceChanged`: Flag indicating resource modifications (triggers preview updates)
- `hasAnyEffectBeenAdded`: Flag for effect additions

**Sources:** [newIDE/app/src/ObjectEditor/ObjectEditorDialog.js:86-343]()

### Change Tracking and Application

The `onApply` method performs several operations:

1. **Variable Refactoring**: Computes changeset for variable container modifications and applies refactoring across the project/events-based object
2. **Variant Synchronization**: For events-based objects, applies variable changes to all variants
3. **Object Renaming**: Renames the object after applying changes (to prevent name override during unserialization)
4. **UUID Cleanup**: Clears persistent UUID to allow proper reloading

```mermaid
graph TB
    Apply["onApply() called"]
    
    GetOriginal["Get original serialized variables<br/>getOriginalContentSerializedElement()"]
    ComputeChangeset["WholeProjectRefactorer<br/>.computeChangesetForVariablesContainer()"]
    ApplyRefactoring["WholeProjectRefactorer<br/>.applyRefactoringForObjectVariablesContainer()"]
    ApplyVariants["ObjectVariableHelper<br/>.applyChangesToVariants()"]
    ClearUUID["object.clearPersistentUuid()"]
    RenameObject["onRename(objectName)"]
    
    Apply --> GetOriginal
    GetOriginal --> ComputeChangeset
    ComputeChangeset --> ApplyRefactoring
    ApplyRefactoring --> ApplyVariants
    ApplyVariants --> ClearUUID
    ClearUUID --> RenameObject
```

**Sources:** [newIDE/app/src/ObjectEditor/ObjectEditorDialog.js:162-202]()

## Sprite Editor

The `SpriteEditor` is the most complex property editor, handling animated sprites with multiple directions and frames. It manages collision masks, custom points, and advanced rendering options.

### Sprite Editor Architecture

```mermaid
graph TB
    subgraph "Main Components"
        SpriteEditor["SpriteEditor<br/>(index.js)"]
        AnimationList["AnimationList<br/>(AnimationList.js)"]
        SpritesList["SpritesList<br/>(SpritesList.js)"]
    end
    
    subgraph "Sub-Editors"
        PointsEditor["PointsEditor<br/>Edit custom points"]
        CollisionMasksEditor["CollisionMasksEditor<br/>Edit collision masks"]
        AdvancedOptions["Advanced Options Dialog<br/>updateIfNotVisible, preScale"]
    end
    
    subgraph "Data Structure"
        SpriteConfig["gd.asSpriteConfiguration<br/>(objectConfiguration)"]
        Animations["gdSpriteAnimationList<br/>animations"]
        Animation["gdAnimation"]
        Direction["gdDirection"]
        Sprite["gdSprite<br/>image, points, collision mask"]
    end
    
    SpriteEditor --> AnimationList
    AnimationList --> SpritesList
    SpritesList --> Sprite
    
    SpriteEditor --> PointsEditor
    SpriteEditor --> CollisionMasksEditor
    SpriteEditor --> AdvancedOptions
    
    SpriteEditor --> SpriteConfig
    SpriteConfig --> Animations
    Animations --> Animation
    Animation --> Direction
    Direction --> Sprite
```

**Sources:** [newIDE/app/src/ObjectEditor/Editors/SpriteEditor/index.js:1-359](), [newIDE/app/src/ObjectEditor/Editors/SpriteEditor/AnimationList.js](), [newIDE/app/src/ObjectEditor/Editors/SpriteEditor/SpritesList.js:1-666]()

### Animation Data Hierarchy

Each `SpriteObject` contains an `AnimationList`, where each `Animation` can have multiple `Direction`s (for directional animations), and each `Direction` contains multiple `Sprite` frames.

```mermaid
graph LR
    SpriteObject["SpriteObject"]
    AnimList["AnimationList"]
    Anim1["Animation 0"]
    Anim2["Animation 1"]
    Dir1["Direction 0"]
    Dir2["Direction 1"]
    Sprite1["Sprite 0<br/>image: 'walk_01.png'"]
    Sprite2["Sprite 1<br/>image: 'walk_02.png'"]
    Sprite3["Sprite 2<br/>image: 'walk_03.png'"]
    
    SpriteObject --> AnimList
    AnimList --> Anim1
    AnimList --> Anim2
    Anim1 --> Dir1
    Anim1 --> Dir2
    Dir1 --> Sprite1
    Dir1 --> Sprite2
    Dir1 --> Sprite3
```

**Sources:** [Core/GDCore/Extensions/Builtin/SpriteExtension/Sprite.h:1-181](), [newIDE/app/src/ObjectEditor/Editors/SpriteEditor/Utils/SpriteObjectHelper.js:1-459]()

### Collision Masks and Points

Each sprite contains:
- **Collision Mask**: Either full-image bounding box or custom polygons (`customCollisionMask`)
- **Origin Point**: Reference point for positioning (`origine`)
- **Center Point**: Auto-calculated or custom center (`centre`, `automaticCentre` flag)
- **Custom Points**: Named points for attachment locations (stored in `points` vector)

The `SpriteObjectHelper` module provides utilities for:
- Copying points/masks between sprites: `copySpritePoints()`, `copySpritePolygons()`
- Checking consistency: `allDirectionSpritesHaveSamePointsAs()`, `allObjectSpritesHaveSameCollisionMaskAs()`
- Bulk operations: `deleteSpritesFromAnimation()`, `duplicateSpritesInAnimation()`

**Sources:** [newIDE/app/src/ObjectEditor/Editors/SpriteEditor/Utils/SpriteObjectHelper.js:107-459](), [Core/GDCore/Extensions/Builtin/SpriteExtension/Sprite.h:45-176]()

### Automatic Collision Mask Generation

When creating matching sprite collision masks, the system:

1. Retrieves first sprite's image resource
2. Calls `getMatchingCollisionMask()` with the image URL
3. Applies generated mask to all sprites using `setCollisionMaskOnAllFrames()`

This allows automatic collision mask generation based on sprite transparency.

**Sources:** [newIDE/app/src/ObjectEditor/Editors/SpriteEditor/index.js:96-123](), [newIDE/app/src/ObjectEditor/Editors/SpriteEditor/CollisionMasksEditor/CollisionMaskHelper.js]()

## Behaviors Editor

The `BehaviorsEditor` allows attaching and configuring behaviors for objects. Behaviors add reusable functionality like physics, platformer controls, or pathfinding.

### Behaviors Editor Structure

```mermaid
graph TB
    subgraph "Main Component"
        BehaviorsEditor["BehaviorsEditor"]
        ManageBehaviors["useManageObjectBehaviors<br/>Hook for operations"]
    end
    
    subgraph "Behavior List"
        AccordionList["Scrollable Accordion List"]
        BehaviorConfigEditor["BehaviorConfigurationEditor<br/>Per-behavior accordion"]
        BehaviorComponent["Behavior-specific Component<br/>(from BehaviorsEditorService)"]
    end
    
    subgraph "Add Behavior"
        NewBehaviorDialog["NewBehaviorDialog"]
        BehaviorStore["BehaviorStore<br/>Browse behaviors"]
        InstallExtension["Extension Installation<br/>(if needed)"]
    end
    
    subgraph "Operations"
        AddBehavior["addBehaviorToObject()"]
        RemoveBehavior["removeBehavior()"]
        CopyPaste["Copy/Paste Behaviors<br/>Clipboard"]
    end
    
    BehaviorsEditor --> ManageBehaviors
    ManageBehaviors --> AccordionList
    AccordionList --> BehaviorConfigEditor
    BehaviorConfigEditor --> BehaviorComponent
    
    BehaviorsEditor --> NewBehaviorDialog
    NewBehaviorDialog --> BehaviorStore
    BehaviorStore --> InstallExtension
    
    ManageBehaviors --> AddBehavior
    ManageBehaviors --> RemoveBehavior
    ManageBehaviors --> CopyPaste
```

**Sources:** [newIDE/app/src/BehaviorsEditor/index.js:1-881](), [newIDE/app/src/BehaviorsEditor/NewBehaviorDialog.js:1-280]()

### Behavior Management Hook

The `useManageObjectBehaviors` hook provides:

| Operation | Function | Description |
|-----------|----------|-------------|
| Add | `addBehavior(type, defaultName)` | Adds behavior to object, triggers analytics, updates shared data |
| Change Name | `changeBehaviorName(behavior, newName)` | Renames behavior (currently disabled pending refactoring) |
| Remove | `removeBehavior(behaviorName)` | Removes behavior and dependent behaviors |
| Copy | `copyBehavior(behaviorName)` | Copies single behavior to clipboard |
| Copy All | `copyAllBehaviors()` | Copies all non-default behaviors to clipboard |
| Paste | `pasteBehaviors()` | Pastes behaviors from clipboard with compatibility checks |

The paste operation performs sophisticated validation:
- Checks object type compatibility via `gd.ObjectTools.isBehaviorCompatibleWithObject()`
- Verifies behavior metadata object type matches
- Handles existing behaviors (prompts user to override or skip)
- Automatically installs required behaviors via `WholeProjectRefactorer.addRequiredBehaviorsFor()`

**Sources:** [newIDE/app/src/BehaviorsEditor/index.js:319-626]()

### Behavior Configuration Editors

Each behavior type can register a custom configuration component via `BehaviorsEditorService`. The component receives:

```
{
  behavior: gdBehavior,
  project: gdProject,
  object: gdObject,
  resourceManagementProps: ResourceManagementProps,
  projectScopedContainersAccessor: ProjectScopedContainersAccessor,
  onBehaviorUpdated: () => void
}
```

The editor displays in an accordion with:
- Behavior icon and name
- Help button linking to documentation
- Three-dots menu for delete, copy, paste, and edit extension options
- Expandable/collapsible body with behavior-specific properties

**Sources:** [newIDE/app/src/BehaviorsEditor/index.js:91-298]()

## Resource Integration

Object editors integrate with the resource management system to select and create resources like images, sounds, and fonts.

### Resource Selector Components

```mermaid
graph TB
    subgraph "Selection Components"
        ResourceSelector["ResourceSelector<br/>(ResourceSelector.js)"]
        ResourceSelectorWithThumbnail["ResourceSelectorWithThumbnail"]
        SemiControlledAutoComplete["SemiControlledAutoComplete<br/>Dropdown with search"]
    end
    
    subgraph "Resource Sources"
        ResourceSources["ResourceManagementProps.resourceSources"]
        LocalFiles["Local Files"]
        AssetStore["Asset Store"]
        CloudStorage["Cloud Storage"]
        ExternalEditors["External Editors<br/>(Piskel, JFXR)"]
    end
    
    subgraph "Resource Management"
        ChooseResource["onChooseResource()<br/>Opens picker dialog"]
        AddResource["project.getResourcesManager()<br/>.addResource()"]
        ResourcesLoader["ResourcesLoader<br/>URL resolution"]
    end
    
    ResourceSelectorWithThumbnail --> ResourceSelector
    ResourceSelector --> SemiControlledAutoComplete
    ResourceSelector --> ResourceSources
    
    ResourceSources --> LocalFiles
    ResourceSources --> AssetStore
    ResourceSources --> CloudStorage
    
    ResourceSelector --> ChooseResource
    ChooseResource --> AddResource
    ResourceSelector --> ExternalEditors
    
    AddResource --> ResourcesLoader
```

**Sources:** [newIDE/app/src/ResourcesList/ResourceSelector.js:1-573](), [newIDE/app/src/ResourcesList/ResourceSelectorWithThumbnail.js:1-93]()

### Resource Selector Features

The `ResourceSelector` component:

1. **Autocomplete Interface**: Shows existing resources with search/filter capability
2. **Resource Sources**: Displays available sources (local files, asset store, etc.) as dropdown options
3. **External Editors**: Integration with Piskel (images) and JFXR (sounds) for in-place editing
4. **Change Tracking**: Calls `onResourceUsageChanged` callback to trigger preview updates

The selector uses `SemiControlledAutoComplete` which:
- Allows typing resource names directly
- Shows validation errors if resource doesn't exist
- Supports keyboard navigation and submission (Enter/Escape)
- Displays resource source actions with icons

**Sources:** [newIDE/app/src/ResourcesList/ResourceSelector.js:68-572](), [newIDE/app/src/UI/SemiControlledAutoComplete.js:1-405]()

### External Editor Integration

For resources with external editors (e.g., Piskel for images):

1. User clicks "Edit" or "Create" button
2. `editWith()` function calls `resourceExternalEditor.edit()`
3. `ExternalEditorOpenedDialog` displays while editor is open
4. On completion, resources are updated and `ResourcesLoader` cache is burst
5. UI refreshes with modified resource

The abort controller pattern allows cancelling in-progress external editor sessions.

**Sources:** [newIDE/app/src/ResourcesList/ResourceSelector.js:347-419]()

## Variable and Effect Tabs

### Variables Tab

The Variables tab uses `VariablesList` to edit object-scoped variables. It shows:
- Dismissable tutorial message for first-time users
- Empty placeholder prompting to add first variable
- Variable tree editor for nested structures
- Help link to object variables documentation

Variable changes trigger refactoring via `WholeProjectRefactorer` in the `onApply` method to update all references throughout the project.

**Sources:** [newIDE/app/src/ObjectEditor/ObjectEditorDialog.js:365-392]()

### Effects Tab

The Effects tab displays only for objects with `EffectCapability::EffectBehavior` (determined via `objectMetadata.hasDefaultBehavior()`). It uses `EffectsList` to:

- Add/remove/configure visual effects
- Handle effect renaming with automatic refactoring via `WholeProjectRefactorer.renameObjectEffectInScene()` or `renameObjectEffectInEventsBasedObject()`
- Track effect additions for triggering preview updates

**Sources:** [newIDE/app/src/ObjectEditor/ObjectEditorDialog.js:393-430]()

## Object Type Registration

Specialized editors are registered via `ObjectsEditorService.registerEditor()`. Each registration provides:

```javascript
{
  component: React.ComponentType<EditorProps>,
  castToObjectType: (objectConfiguration: gdObjectConfiguration) => gdObjectConfiguration,
  helpPagePath: string
}
```

The service maintains a map of object types to editor configurations. When `ObjectEditorDialog` loads, it:

1. Calls `ObjectsEditorService.getEditorConfiguration(project, object.getType())`
2. Extracts the specialized editor component
3. Renders the component in the Properties tab
4. Passes standardized `EditorProps` including object configuration, project, layout, and resource management props

This allows extensibility for custom object types while maintaining consistent dialog structure.

**Sources:** [newIDE/app/src/ObjectEditor/ObjectsEditorService.js](), [newIDE/app/src/ObjectEditor/ObjectEditorDialog.js:467-487]()

---

# Page: Resource Management

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/GDCore/Extensions/Builtin/SpriteExtension/Sprite.h
- GDJS/Runtime/ResourceLoader.ts
- GDJS/Runtime/pixi-renderers/loadingscreen-pixi-renderer.ts
- newIDE/app/src/AiGeneration/UseEnsureExtensionInstalled.js
- newIDE/app/src/AssetStore/AssetDetails.js
- newIDE/app/src/AssetStore/AssetPackInstallDialog.js
- newIDE/app/src/AssetStore/AssetStoreContext.js
- newIDE/app/src/AssetStore/AssetStoreNavigator.js
- newIDE/app/src/AssetStore/AssetStoreSearchFilter.js
- newIDE/app/src/AssetStore/AssetStoreUtils.js
- newIDE/app/src/AssetStore/AssetSwapper.js
- newIDE/app/src/AssetStore/AssetsHome.js
- newIDE/app/src/AssetStore/AssetsList.js
- newIDE/app/src/AssetStore/Bundles/BundleStoreContext.js
- newIDE/app/src/AssetStore/CreditsPackages/CreditsPackagePurchaseDialog.js
- newIDE/app/src/AssetStore/ExtensionStore/ExtensionsSearchDialog.js
- newIDE/app/src/AssetStore/ExtensionStore/InstallExtension.js
- newIDE/app/src/AssetStore/ExtensionStore/UseExtensionUpdates.js
- newIDE/app/src/AssetStore/InstallAsset.js
- newIDE/app/src/AssetStore/InstallAsset.spec.js
- newIDE/app/src/AssetStore/NewObjectDialog.js
- newIDE/app/src/AssetStore/PrivateAssets/PrivateAssetPackInformationPage.js
- newIDE/app/src/AssetStore/PrivateAssets/PrivateAssetPackPurchaseDialog.js
- newIDE/app/src/AssetStore/PrivateAssets/PrivateAssetsAuthorizationContext.js
- newIDE/app/src/AssetStore/PrivateAssets/PrivateAssetsAuthorizationProvider.js
- newIDE/app/src/AssetStore/PrivateGameTemplates/PrivateGameTemplateInformationPage.js
- newIDE/app/src/AssetStore/PrivateGameTemplates/PrivateGameTemplatePurchaseDialog.js
- newIDE/app/src/AssetStore/ProductLicense/ProductLicenseOptions.js
- newIDE/app/src/AssetStore/ResourceStore/ResourceStoreContext.js
- newIDE/app/src/AssetStore/ResourceStore/index.js
- newIDE/app/src/AssetStore/index.js
- newIDE/app/src/BehaviorsEditor/NewBehaviorDialog.js
- newIDE/app/src/BehaviorsEditor/index.js
- newIDE/app/src/ObjectEditor/Editors/Cube3DEditor.js
- newIDE/app/src/ObjectEditor/Editors/SpriteEditor/SpritesList.js
- newIDE/app/src/ObjectEditor/Editors/SpriteEditor/Utils/SpriteObjectHelper.js
- newIDE/app/src/ObjectEditor/Editors/SpriteEditor/Utils/SpriteObjectHelper.spec.js
- newIDE/app/src/ObjectEditor/Editors/SpriteEditor/index.js
- newIDE/app/src/ObjectEditor/ObjectEditorDialog.js
- newIDE/app/src/PlatformSpecificAssetsEditor/ImageResizer.js
- newIDE/app/src/Profile/EmailVerificationDialog.js
- newIDE/app/src/ProjectManager/InstalledExtensionDetails.js
- newIDE/app/src/ResourcesList/ResourceSelector.js
- newIDE/app/src/ResourcesList/ResourceSelectorWithThumbnail.js
- newIDE/app/src/UI/CustomSvgIcons/UserVerified.js
- newIDE/app/src/UI/ScrollView.js
- newIDE/app/src/UI/Search/BoxSearchResults.js
- newIDE/app/src/UI/Search/CategoryChooser.js
- newIDE/app/src/UI/Search/FiltersChooser.js
- newIDE/app/src/UI/Search/ListSearchResults.js
- newIDE/app/src/UI/Search/UseSearchItem.js
- newIDE/app/src/UI/Search/UseSearchItem.spec.js
- newIDE/app/src/UI/SemiControlledAutoComplete.js
- newIDE/app/src/Utils/GDevelopServices/Asset.js
- newIDE/app/src/Utils/GDevelopServices/Shop.js
- newIDE/app/src/stories/componentStories/AssetStore/AssetStore/AssetDetails.stories.js
- newIDE/app/src/stories/componentStories/AssetStore/AssetStore/AssetPackInstallDialog.stories.js
- newIDE/app/src/stories/componentStories/AssetStore/AssetStore/AssetStore.stories.js
- newIDE/app/src/stories/componentStories/AssetStore/AssetStore/PrivateAssetPackInformationPage.stories.js
- newIDE/app/src/stories/componentStories/AssetStore/AssetStore/PrivateAssetPackPurchaseDialog.stories.js
- newIDE/app/src/stories/componentStories/AssetStore/AssetStore/PrivateGameTemplateInformationPage.stories.js
- newIDE/app/src/stories/componentStories/Profile/EmailVerificationDialog.stories.js

</details>



The Resource Management system in GDevelop handles all project resources (images, audio files, fonts, etc.) that are used by game objects. This system provides a unified interface for selecting, adding, editing, and managing resources throughout the IDE.

For information about how resources are used in specific object types, see [Object Editor](#3.4).

## Overview

The resource management system consists of several interconnected components that handle different aspects of resource workflow:

**Resource Management System Architecture**

```mermaid
graph TD
    subgraph "UI Components"
        ResourceSelector["ResourceSelector<br/>newIDE/app/src/ResourcesList/ResourceSelector.js"]
        ResourceThumbnail["ResourceThumbnail<br/>ImageThumbnail, AudioThumbnail"]
        ExternalEditorDialog["ExternalEditorOpenedDialog"]
    end
    
    subgraph "Resource Sources"
        LocalFiles["Local File System"]
        ExternalEditors["External Editors<br/>Piskel, JFXR"]
        AssetStoreSource["Asset Store"]
        UrlSource["URL Import"]
    end
    
    subgraph "Core Resource System"
        ResourcesManager["gdResourcesManager<br/>(C++ via libGD.js)"]
        ResourcesLoader["ResourcesLoader<br/>newIDE/app/src/ResourcesLoader"]
        ResourceExternalEditor["ResourceExternalEditor<br/>Interface"]
    end
    
    ResourceSelector --> ResourcesManager
    ResourceSelector --> ResourceSources["Resource Sources"]
    ResourceSources --> LocalFiles
    ResourceSources --> ExternalEditors
    ResourceSources --> AssetStoreSource
    ResourceSources --> UrlSource
    
    ExternalEditors --> ResourceExternalEditor
    ResourcesLoader --> ResourcesManager
    ResourceThumbnail --> ResourcesLoader
    ExternalEditorDialog --> ResourceExternalEditor
```

Sources: [newIDE/app/src/ResourcesList/ResourceSelector.js:1-810](), [newIDE/app/src/ResourcesLoader/index.js:1-200]()

## Resource Types and Data Model

GDevelop supports multiple resource types, each with specific metadata and handling:

**Resource Types and Their Metadata**

```mermaid
classDiagram
    class gdResource {
        <<abstract>>
        +getName() string
        +setName(string)
        +getKind() string
        +getFile() string
        +setFile(string)
        +getMetadata() string
        +setMetadata(string)
        +getOrigin() ResourceOrigin
        +setOrigin(name, identifier)
    }
    
    class ImageResource {
        +isSmooth() boolean
        +setSmooth(boolean)
    }
    
    class AudioResource {
        +getDuration() float
    }
    
    class FontResource {
        +getFontFilename() string
    }
    
    class VideoResource {
        +getVideoFilename() string
    }
    
    class JsonResource {
        +getJsonFilename() string
    }
    
    class BitmapFontResource {
        +getTexture() string
        +getFontData() string
    }
    
    class ResourceKindMetadata {
        +kind string
        +displayName MessageDescriptor
        +fileExtensions string[]
        +createNewResource() gdResource
    }
    
    gdResource <|-- ImageResource
    gdResource <|-- AudioResource
    gdResource <|-- FontResource
    gdResource <|-- VideoResource
    gdResource <|-- JsonResource
    gdResource <|-- BitmapFontResource
    
    ResourceKindMetadata --> gdResource : creates
```

Sources: [newIDE/app/src/ResourcesList/ResourceSource.js:60-161](), [Core/GDCore/Project/ResourcesManager.h:1-100]()

The `allResourceKindsAndMetadata` array defines all supported resource types:

| Resource Kind | Display Name | Extensions | Use Case |
|---------------|--------------|------------|----------|
| `image` | Image | `.png`, `.jpg`, `.jpeg`, `.webp` | Sprites, textures, UI elements |
| `audio` | Audio | `.mp3`, `.ogg`, `.wav`, `.aac`, `.m4a` | Sound effects, music |
| `font` | Font | `.ttf`, `.otf`, `.woff` | Text objects |
| `video` | Video | `.mp4`, `.webm` | Video objects |
| `json` | JSON | `.json` | Data files, tilemaps |
| `bitmapFont` | Bitmap Font | `.fnt`, `.xml` | Bitmap font rendering |
| `model3D` | 3D Model | `.glb`, `.gltf` | 3D objects |
| `atlas` | Texture Atlas | `.atlas` | Optimized sprite sheets |

Sources: [newIDE/app/src/ResourcesList/ResourceSource.js:60-161]()

## ResourceSelector Component

The `ResourceSelector` is the primary UI component for selecting and managing resources. It provides a unified interface across the IDE wherever resources need to be chosen.

**ResourceSelector Component Architecture**

```mermaid
graph TD
    ResourceSelector["ResourceSelector<br/>SemiControlledAutoComplete"]
    
    subgraph "Input Handling"
        AutoCompleteInput["AutoComplete Input"]
        DataSource["DataSource<br/>(existing resources)"]
        ResourceSourceItems["Resource Source Items<br/>(add new options)"]
    end
    
    subgraph "Actions"
        SelectExisting["Select Existing Resource"]
        AddNew["Add New Resource"]
        EditExisting["Edit with External Editor"]
        ResetResource["Reset/Clear Resource"]
    end
    
    subgraph "State Management"
        ResourceName["Current Resource Name"]
        NotFoundError["Not Found Error State"]
        ExternalEditorOpened["External Editor Opened State"]
    end
    
    ResourceSelector --> AutoCompleteInput
    AutoCompleteInput --> DataSource
    AutoCompleteInput --> ResourceSourceItems
    
    ResourceSelector --> SelectExisting
    ResourceSelector --> AddNew
    ResourceSelector --> EditExisting
    ResourceSelector --> ResetResource
    
    SelectExisting --> ResourceName
    AddNew --> ResourceName
    EditExisting --> ExternalEditorOpened
    ResetResource --> ResourceName
```

Sources: [newIDE/app/src/ResourcesList/ResourceSelector.js:68-810]()

### Key Features

The `ResourceSelector` provides several key capabilities:

1. **Autocomplete Selection**: Shows existing resources in a searchable dropdown
2. **Multiple Add Sources**: Integrates with various resource sources to add new resources
3. **External Editor Integration**: Opens resources in appropriate external editors
4. **Validation**: Displays error state when a resource name is invalid or not found
5. **Resource Filtering**: Filters resources by kind and storage provider compatibility

**ResourceSelector Props Interface**

```typescript
type Props = {
  project: gdProject,
  projectScopedContainersAccessor: ProjectScopedContainersAccessor,
  resourceManagementProps: ResourceManagementProps,
  resourcesLoader: typeof ResourcesLoader,
  resourceKind: ResourceKind,
  fallbackResourceKind?: ?ResourceKind,
  initialResourceName: string,
  onChange: string => void,
  floatingLabelText?: React.Node,
  helperMarkdownText?: ?string,
  // ... additional props
}
```

Sources: [newIDE/app/src/ResourcesList/ResourceSelector.js:43-64]()

## Resource Sources

Resource sources define where resources can come from. Each source provides a way to add resources to the project:

**Resource Source Flow**

```mermaid
flowchart TD
    ChooseResource["resourceManagementProps.onChooseResource()"]
    
    subgraph "Resource Source Selection"
        FileSource["File Source<br/>Local file picker"]
        UrlSource["URL Source<br/>Direct URL input"]
        PiskelSource["Piskel Source<br/>Image editor"]
        JfxrSource["JFXR Source<br/>Sound generator"]
        AssetStoreSource["Asset Store Source<br/>Browse assets"]
    end
    
    subgraph "Resource Processing"
        CreateResource["Create gdResource"]
        ApplyDefaults["applyResourceDefaults()"]
        AddToManager["ResourcesManager.addResource()"]
    end
    
    subgraph "Post-Processing"
        FetchMetadata["onFetchNewlyAddedResources()"]
        NotifyAdded["onNewResourcesAdded()"]
        TriggerRefresh["triggerResourcesHaveChanged()"]
    end
    
    ChooseResource --> FileSource
    ChooseResource --> UrlSource
    ChooseResource --> PiskelSource
    ChooseResource --> JfxrSource
    ChooseResource --> AssetStoreSource
    
    FileSource --> CreateResource
    UrlSource --> CreateResource
    PiskelSource --> CreateResource
    JfxrSource --> CreateResource
    AssetStoreSource --> CreateResource
    
    CreateResource --> ApplyDefaults
    ApplyDefaults --> AddToManager
    AddToManager --> FetchMetadata
    FetchMetadata --> NotifyAdded
    NotifyAdded --> TriggerRefresh
```

Sources: [newIDE/app/src/ResourcesList/ResourceSelector.js:263-327](), [newIDE/app/src/ResourcesList/ResourceSource.js:163-279]()

### ResourceSource Interface

Each resource source implements the `ResourceSource` type:

```typescript
type ResourceSource = {
  name: string,
  displayName: MessageDescriptor,
  displayTab?: ResourceSourceTab,
  kind: ResourceKind,
  shouldCreateResource: boolean, // If true, creates a new gdResource
  shouldGuessAnimationsFromName?: boolean, // For images, group by animation
  onlyForStorageProvider?: string, // Limit to specific storage providers
  renderComponent?: () => React.Node, // Custom UI for the source
}
```

Sources: [newIDE/app/src/ResourcesList/ResourceSource.js:281-345]()

### Standard Resource Sources

| Source Name | Resource Kind | Description |
|-------------|---------------|-------------|
| `url` | all types | Import resource from a URL |
| `file` | all types | Choose local file(s) |
| `piskel` | `image` | Create/edit pixel art with Piskel |
| `jfxr` | `audio` | Generate sound effects with JFXR |
| `asset-store-image` | `image` | Browse Asset Store images |
| `asset-store-audio` | `audio` | Browse Asset Store audio |

Sources: [newIDE/app/src/ResourcesList/ResourceSource.js:347-500]()

## External Editor Integration

GDevelop integrates with external editors to allow users to create and modify resources without leaving the IDE. The integration is handled through the `ResourceExternalEditor` interface.

**External Editor Integration Flow**

```mermaid
sequenceDiagram
    participant User
    participant ResourceSelector
    participant ExternalEditor
    participant ResourceManager
    participant ResourcesLoader
    
    User->>ResourceSelector: Click "Edit with Piskel"
    ResourceSelector->>ExternalEditor: editWith(resourceExternalEditor)
    ExternalEditor->>ExternalEditor: Launch external editor
    Note over ExternalEditor: User edits resource
    ExternalEditor->>ResourceManager: Save modified resource
    ResourceManager->>ResourcesLoader: burstUrlsCacheForResources()
    ResourcesLoader->>ResourceSelector: Resource updated
    ResourceSelector->>User: Display updated resource
```

Sources: [newIDE/app/src/ResourcesList/ResourceSelector.js:347-408](), [newIDE/app/src/ResourcesList/ResourceExternalEditor.js:1-50]()

### ResourceExternalEditor Interface

External editors implement this interface:

```typescript
type ResourceExternalEditor = {
  name: string,
  displayName: MessageDescriptor,
  kind: ResourceKind,
  
  edit: (options: {
    project: gdProject,
    i18n: I18nType,
    getStorageProvider: () => StorageProvider,
    resourceManagementProps: ResourceManagementProps,
    resourceNames: Array<string>,
    extraOptions: {
      existingMetadata?: string,
      singleFrame?: boolean,
      fps?: number,
      name?: string,
      isLooping?: boolean,
    },
    signal?: AbortSignal,
  }) => Promise<?{
    resources: Array<{ name: string, ... }>,
  }>,
}
```

Sources: [newIDE/app/src/ResourcesList/ResourceExternalEditor.js:10-45]()

### Piskel Integration

Piskel is integrated for editing and creating pixel art sprites:

**Piskel Editor Features**
- Create new sprites from scratch
- Edit existing sprite resources
- Multi-frame animation support
- Integration with GDevelop's resource system
- Automatic resource name generation
- Metadata preservation (FPS, looping, etc.)

The Piskel integration is implemented in [newIDE/app/src/ResourcesList/ResourceExternalEditor.js:47-200]() and launches an external Piskel instance with the resource data.

Sources: [newIDE/app/src/ResourcesList/ResourceExternalEditor.js:47-200]()

### JFXR Integration

JFXR is integrated for generating sound effects:

**JFXR Editor Features**
- Generate procedural sound effects
- Edit existing audio resources
- Real-time preview
- Multiple sound presets
- Export as `.wav` files

The JFXR integration follows the same pattern as Piskel but is specialized for audio resources.

Sources: [newIDE/app/src/ResourcesList/ResourceExternalEditor.js:202-350]()

### ExternalEditorOpenedDialog

While an external editor is open, the IDE displays a modal dialog to inform the user:

```typescript
<ExternalEditorOpenedDialog
  onClose={() => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
    setExternalEditorOpened(false);
  }}
/>
```

This dialog:
- Prevents user from interacting with the IDE while editor is open
- Provides a cancel button to abort the editing process
- Uses an `AbortController` to signal cancellation

Sources: [newIDE/app/src/UI/ExternalEditorOpenedDialog.js:1-100](), [newIDE/app/src/ResourcesList/ResourceSelector.js:357-407]()

## Resource Management Props

The `ResourceManagementProps` type is passed throughout the IDE to provide consistent resource management capabilities:

```typescript
type ResourceManagementProps = {
  getStorageProvider: () => StorageProvider,
  onChooseResource: (options: {
    initialSourceName: string,
    multiSelection: boolean,
    resourceKind: ResourceKind,
  }) => Promise<{
    selectedResources: Array<gdResource>,
    selectedSourceName: string,
  }>,
  resourceSources: Array<ResourceSource>,
  resourceExternalEditors: Array<ResourceExternalEditor>,
  onFetchNewlyAddedResources?: () => Promise<void>,
  onNewResourcesAdded?: () => void,
  onResourceUsageChanged?: () => void,
  canInstallPrivateAsset: () => boolean,
}
```

Sources: [newIDE/app/src/ResourcesList/ResourceSource.js:502-545]()

### Storage Provider Integration

The storage provider determines where resources are physically stored:

| Storage Provider | Description | Use Case |
|------------------|-------------|----------|
| `LocalFileStorageProvider` | Local file system | Desktop application |
| `CloudStorageProvider` | Cloud storage (S3, etc.) | Cloud projects |
| `UrlStorageProvider` | Direct URLs | Web-hosted resources |

The storage provider affects:
- Which resource sources are available (e.g., local file picker only for local storage)
- How resource URLs are generated
- How resources are copied/moved within the project

Sources: [newIDE/app/src/ProjectsStorage/index.js:1-200]()

## ResourcesLoader

The `ResourcesLoader` module handles loading and caching resources for preview and display in the IDE:

**ResourcesLoader Functionality**

```mermaid
graph TD
    GetResourceURL["ResourcesLoader.getResourceFullUrl()"]
    
    subgraph "URL Generation"
        LocalPath["Local file path"]
        CloudURL["Cloud storage URL"]
        DirectURL["Direct URL"]
        BlobURL["Blob URL"]
    end
    
    subgraph "Caching"
        URLCache["URL Cache<br/>(by resource name)"]
        BurstCache["burstUrlsCacheForResources()"]
    end
    
    subgraph "Resource Loading"
        LoadImage["Load image"]
        LoadAudio["Load audio"]
        LoadFont["Load font"]
    end
    
    GetResourceURL --> LocalPath
    GetResourceURL --> CloudURL
    GetResourceURL --> DirectURL
    GetResourceURL --> BlobURL
    
    LocalPath --> URLCache
    CloudURL --> URLCache
    DirectURL --> URLCache
    BlobURL --> URLCache
    
    BurstCache --> URLCache
    
    URLCache --> LoadImage
    URLCache --> LoadAudio
    URLCache --> LoadFont
```

Sources: [newIDE/app/src/ResourcesLoader/index.js:1-200]()

### Key Functions

```typescript
// Get the full URL for a resource
getResourceFullUrl(
  project: gdProject,
  resourceName: string,
  options: { isResourceForPixi?: boolean }
): string

// Invalidate cached URLs for resources
burstUrlsCacheForResources(
  project: gdProject,
  resourceNames: Array<string>
): void

// Get project resources
getProjectResources(project: gdProject): Array<gdResource>
```

The `ResourcesLoader` is used extensively throughout the IDE for:
- Displaying resource thumbnails in the sprite editor
- Previewing resources in the resource selector
- Loading resources for the scene editor
- Loading resources for the animation preview

Sources: [newIDE/app/src/ResourcesLoader/index.js:1-200]()

## Resource Thumbnails

Resource thumbnails provide visual previews of resources in the IDE. Different thumbnail types handle different resource kinds:

**Resource Thumbnail Components**

```mermaid
graph TD
    ResourceThumbnail["Resource Thumbnail"]
    
    subgraph "Thumbnail Types"
        ImageThumbnail["ImageThumbnail<br/>ResourceThumbnail/ImageThumbnail.js"]
        AudioThumbnail["AudioThumbnail<br/>ResourceThumbnail/AudioThumbnail.js"]
        FontThumbnail["FontThumbnail<br/>ResourceThumbnail/FontThumbnail.js"]
    end
    
    subgraph "Features"
        Selection["Selectable<br/>Multi-select support"]
        ContextMenu["Context Menu<br/>Right-click actions"]
        Preview["Preview Display<br/>Image/waveform/font sample"]
        DragDrop["Drag & Drop<br/>Reordering"]
    end
    
    ResourceThumbnail --> ImageThumbnail
    ResourceThumbnail --> AudioThumbnail
    ResourceThumbnail --> FontThumbnail
    
    ImageThumbnail --> Selection
    ImageThumbnail --> ContextMenu
    ImageThumbnail --> Preview
    ImageThumbnail --> DragDrop
```

Sources: [newIDE/app/src/ResourcesList/ResourceThumbnail/ImageThumbnail.js:1-200](), [newIDE/app/src/ResourcesList/ResourceThumbnail/AudioThumbnail.js:1-150]()

### ImageThumbnail

The `ImageThumbnail` component displays image resources with the following features:

- **Preview**: Loads and displays the image using `ResourcesLoader`
- **Selection**: Supports single and multi-selection
- **Context Menu**: Right-click to edit, delete, or perform other actions
- **Error Handling**: Shows placeholder when image fails to load
- **Pixel Art Detection**: Uses nearest-neighbor scaling for pixel art

Example usage in SpritesList:

```javascript
<ImageThumbnail
  selectable
  selected={!!selectedSprites[sprite.ptr]}
  onSelect={selected => onSelectSprite(sprite, selected)}
  onContextMenu={(x, y) => onOpenSpriteContextMenu(x, y, sprite)}
  resourceName={sprite.getImageName()}
  resourcesLoader={resourcesLoader}
  project={project}
  size={SPRITE_SIZE}
/>
```

Sources: [newIDE/app/src/ObjectEditor/Editors/SpriteEditor/SpritesList.js:58-80](), [newIDE/app/src/ResourcesList/ResourceThumbnail/ImageThumbnail.js:1-200]()

## Resource Management in Object Editors

Object editors use the resource management system to handle their specific resource needs. The sprite editor is the most complex example.

**Sprite Editor Resource Management**

```mermaid
sequenceDiagram
    participant User
    participant SpriteEditor
    participant SpritesList
    participant ResourceSelector
    participant ResourceManager
    
    User->>SpriteEditor: Click "Add sprite"
    SpriteEditor->>SpritesList: onAddSprite()
    SpritesList->>ResourceSelector: onChooseResource({<br/>  resourceKind: 'image',<br/>  multiSelection: true<br/>})
    ResourceSelector->>User: Show resource picker
    User->>ResourceSelector: Select image files
    ResourceSelector->>ResourceManager: addResource()
    ResourceManager->>SpritesList: Return resource names
    SpritesList->>SpriteEditor: Create sprites with resources
    SpriteEditor->>User: Display new sprites
```

Sources: [newIDE/app/src/ObjectEditor/Editors/SpriteEditor/SpritesList.js:396-467]()

### Animation Import Helper

When multiple images are added to a sprite, the system can automatically group them into animations based on filename patterns:

```typescript
// Groups resources by animation name based on filename pattern
// Example: "player_walk_01.png", "player_walk_02.png" -> animation "player_walk"
groupResourcesByAnimations(
  resources: Array<gdResource>
): Map<string, Array<gdResource>>
```

This feature:
- Parses filename patterns to detect animation names
- Groups sprites into separate animations automatically
- Sorts frames by numeric suffix
- Creates multiple animations in one import operation

Sources: [newIDE/app/src/ObjectEditor/Editors/SpriteEditor/AnimationImportHelper.js:1-150]()

### Resource Application Helper

The `applyPointsAndMasksToSpriteIfNecessary` function ensures consistency when adding new sprites:

```javascript
// Apply collision masks and points from existing sprites if configured
applyPointsAndMasksToSpriteIfNecessary(
  animations: gdSpriteAnimationList,
  direction: gdDirection,
  sprite: gdSprite
)
```

This function:
- Checks if all sprites should share the same collision mask
- Checks if all sprites should share the same points
- Copies collision masks from the first sprite if configured
- Copies points from the first sprite if configured
- Applies full-image collision mask if that's the default

Sources: [newIDE/app/src/ObjectEditor/Editors/SpriteEditor/SpritesList.js:193-237]()

## API Services

The Asset Store interacts with several backend services:

### Asset API

Retrieves asset information, asset packs, etc.:

```javascript
// Key functions
export const listAllPublicAssets = async ({
  environment,
}: {|
  environment: Environment,
|}): Promise<AllPublicAssets> => { /* ... */ };

export const getPublicAsset = async (
  assetShortHeader: AssetShortHeader,
  { environment }: {| environment: Environment |}
): Promise<Asset> => { /* ... */ };

export const listReceivedAssetPacks = async (
  getAuthorizationHeader: () => Promise<string>,
  {
    userId,
  }: {|
    userId: string,
  |}
): Promise<Array<PrivateAssetPack>> => { /* ... */ };
```

Sources: `newIDE/app/src/Utils/GDevelopServices/Asset.js:333-379`, `newIDE/app/src/Utils/GDevelopServices/Asset.js:584-598`

### Shop API

Handles purchasing, redemption, and listing of private assets:

```javascript
// Key functions
export const listListedPrivateAssetPacks = async (): Promise<
  Array<PrivateAssetPackListingData>
> => { /* ... */ };

export const buyProductWithCredits = async (
  getAuthorizationHeader: () => Promise<string>,
  { userId, productId }: {| userId: string, productId: string |}
): Promise<void> => { /* ... */ };
```

Sources: `newIDE/app/src/Utils/GDevelopServices/Shop.js`

### Usage API

Manages user subscription status, limits, and credit balance:

```javascript
// Key functions
export const getUserLimits = async (
  getAuthorizationHeader: () => Promise<string>,
  userId: string
): Promise<Limits> => { /* ... */ };

export const getUserSubscription = async (
  getAuthorizationHeader: () => Promise<string>,
  userId: string
): Promise<Subscription> => { /* ... */ };
```

Sources: `newIDE/app/src/Utils/GDevelopServices/Usage.js:383-402`, `newIDE/app/src/Utils/GDevelopServices/Usage.js:404-419`

## Conclusion

The Asset Store is a comprehensive system within GDevelop that allows users to browse, purchase, and install game assets. It integrates with the user management system to provide access to assets based on subscription tiers and purchases, and includes functionality for installing assets into projects, with proper handling of dependencies and extensions.

The system is built with React components and contexts, with a separation between UI components and business logic services. It provides a seamless experience for users to enhance their games with both free and premium assets.

Sources: `newIDE/app/src/AssetStore/index.js`, `newIDE/app/src/Utils/GDevelopServices/Asset.js`, `newIDE/app/src/AssetStore/AssetStoreContext.js`

---

# Page: Preferences System

# Preferences System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/GDCore/IDE/Events/EventsRemover.cpp
- Core/GDCore/IDE/Events/EventsRemover.h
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
- newIDE/app/src/ProjectManager/index.js
- newIDE/app/src/ResourcesList/index.js
- newIDE/app/src/SceneEditor/index.js
- newIDE/app/src/UI/ListIcon.js
- newIDE/app/src/UI/SortableVirtualizedItemList/ItemRow.js
- newIDE/app/src/UI/SortableVirtualizedItemList/index.js
- newIDE/app/src/Utils/Clipboard.js
- newIDE/app/src/fixtures/TestProject.js

</details>



The Preferences System manages user settings and configuration options across the GDevelop IDE. It provides persistent storage of user preferences, a React context for accessing settings throughout the application, and UI components for editing preferences.

For information about keyboard shortcuts management, which is closely integrated with preferences, see the implementation in [newIDE/app/src/KeyboardShortcuts]().

## System Architecture

```mermaid
graph TB
    subgraph "Storage Layer"
        LocalStorage["localStorage<br/>(key: 'gd-preferences')"]
    end
    
    subgraph "Data Layer"
        PreferencesContext["PreferencesContext<br/>React.Context"]
        PreferencesProvider["PreferencesProvider<br/>Component"]
        PreferencesValues["PreferencesValues<br/>Type Definition"]
    end
    
    subgraph "UI Layer"
        PreferencesDialog["PreferencesDialog<br/>Main Settings UI"]
        LanguageDialog["LanguageDialog<br/>Language Selection"]
        LanguageSelector["LanguageSelector<br/>Component"]
    end
    
    subgraph "Consumer Components"
        MainFrame["MainFrame"]
        EventsSheet["EventsSheet"]
        SceneEditor["SceneEditor"]
        OtherEditors["Other Editors"]
    end
    
    LocalStorage -->|"load on init"| PreferencesProvider
    PreferencesProvider -->|"save on change"| LocalStorage
    PreferencesProvider -->|"provides"| PreferencesContext
    PreferencesValues -->|"defines structure"| PreferencesContext
    
    PreferencesDialog -->|"reads/updates"| PreferencesContext
    LanguageDialog -->|"reads/updates"| PreferencesContext
    LanguageSelector -->|"reads/updates"| PreferencesContext
    
    MainFrame -->|"useContext"| PreferencesContext
    EventsSheet -->|"useContext"| PreferencesContext
    SceneEditor -->|"useContext"| PreferencesContext
    OtherEditors -->|"useContext"| PreferencesContext
    
    style PreferencesContext fill:#e1f5ff
    style PreferencesProvider fill:#ffe1e1
    style PreferencesDialog fill:#e1ffe1
```

**Sources:** [newIDE/app/src/MainFrame/Preferences/PreferencesContext.js:1-348](), [newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js:1-573](), [newIDE/app/src/MainFrame/Preferences/PreferencesDialog.js:1-459]()

## Preferences Data Model

The preferences system is built around two core types:

### PreferencesValues Type

`PreferencesValues` defines all available preferences in the system:

| Category | Preference Key | Type | Description |
|----------|---------------|------|-------------|
| Language | `language` | `string` | UI language code |
| Appearance | `themeName` | `string` | UI theme name |
| Appearance | `codeEditorThemeName` | `string` | Code editor theme |
| Updates | `autoDownloadUpdates` | `boolean` | Auto-download updates |
| Updates | `autoDisplayChangelog` | `boolean` | Show changelog on version change |
| Events Sheet | `eventsSheetShowObjectThumbnails` | `boolean` | Show object thumbnails |
| Events Sheet | `eventsSheetUseAssignmentOperators` | `boolean` | Use assignment operators |
| Events Sheet | `eventsSheetZoomLevel` | `number` | Zoom level (14-50) |
| Events Sheet | `eventsSheetIndentScale` | `number` | Indentation scale |
| Editor Layouts | `defaultEditorMosaicNodes` | `Object` | Saved editor layouts |
| Projects | `recentProjectFiles` | `Array` | Recently opened projects |
| Projects | `autoOpenMostRecentProject` | `boolean` | Auto-open recent project |
| Projects | `hasProjectOpened` | `boolean` | Track if project was opened |
| Keyboard | `userShortcutMap` | `ShortcutMap` | Custom keyboard shortcuts |
| UI Behavior | `backdropClickBehavior` | `string` | Dialog backdrop click action |
| UI Behavior | `newObjectDialogDefaultTab` | `string` | Default tab in new object dialog |
| Preview | `isMenuBarHiddenInPreview` | `boolean` | Hide menu in preview |
| Preview | `isAlwaysOnTopInPreview` | `boolean` | Keep preview on top |
| Alerts | `hiddenAlertMessages` | `Object` | Hidden alert message IDs |
| Tutorials | `inAppTutorialsProgress` | `Object` | Tutorial progress data |
| Advanced | `use3DEditor` | `boolean` | Enable 3D editor |
| Advanced | `showExperimentalExtensions` | `boolean` | Show experimental features |

**Sources:** [newIDE/app/src/MainFrame/Preferences/PreferencesContext.js:178-235]()

### Preferences Type

The `Preferences` type extends `PreferencesValues` with setter methods:

```mermaid
graph LR
    subgraph "Preferences Interface"
        Values["values: PreferencesValues"]
        Setters["Setter Methods<br/>setLanguage()<br/>setThemeName()<br/>setAutoDownloadUpdates()<br/>etc."]
        Utilities["Utility Methods<br/>showAlertMessage()<br/>getLastUsedPath()<br/>insertRecentProjectFile()<br/>etc."]
    end
    
    Values -->|"read"| Components["Components"]
    Setters -->|"write"| Values
    Utilities -->|"read/write"| Values
    Components -->|"call"| Setters
    Components -->|"call"| Utilities
```

**Sources:** [newIDE/app/src/MainFrame/Preferences/PreferencesContext.js:240-348]()

## Storage and Persistence

### LocalStorage Implementation

Preferences are stored in the browser's `localStorage` under the key `'gd-preferences'`:

```mermaid
graph TB
    subgraph "Persistence Flow"
        Load["loadPreferencesFromLocalStorage()"]
        Save["_persistValuesToLocalStorage()"]
        Migrate["Migration Logic"]
    end
    
    subgraph "localStorage"
        StorageKey["key: 'gd-preferences'<br/>value: JSON string"]
    end
    
    subgraph "Memory"
        PrefsState["Preferences State<br/>(PreferencesValues)"]
    end
    
    Load -->|"JSON.parse"| StorageKey
    StorageKey -->|"on mount"| Migrate
    Migrate -->|"apply defaults"| PrefsState
    PrefsState -->|"on change"| Save
    Save -->|"JSON.stringify"| StorageKey
    
    style StorageKey fill:#ffe1e1
    style PrefsState fill:#e1f5ff
```

**Key Functions:**

- **`loadPreferencesFromLocalStorage()`** [newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js:43-73](): Loads preferences from localStorage, applies migrations for new properties
- **`_persistValuesToLocalStorage()`** [newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js:441-451](): Saves current preferences to localStorage
- **Theme Migration:** Handles renamed themes (e.g., "GDevelop default" → "GDevelop default Light") [newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js:63-67]()

### Default Values

Initial preferences are defined in `initialPreferences`:

```
initialPreferences.values = {
  language: 'en',
  autoDownloadUpdates: true,
  themeName: (prefers dark mode) ? 'GDevelop default Dark' : 'GDevelop default Dark',
  eventsSheetShowObjectThumbnails: true,
  autosaveOnPreview: true,
  eventsSheetZoomLevel: 14,
  recentProjectFiles: [],
  autoOpenMostRecentProject: true,
  // ... more defaults
}
```

**Sources:** [newIDE/app/src/MainFrame/Preferences/PreferencesContext.js:350-407](), [newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js:43-92]()

## PreferencesContext and Provider

### Context Structure

```mermaid
graph TB
    subgraph "PreferencesProvider State Management"
        State["Component State<br/>(Preferences)"]
        Methods["Bound Methods<br/>this._setLanguage<br/>this._setThemeName<br/>etc."]
    end
    
    subgraph "Context Value"
        ContextValue["PreferencesContext.Provider<br/>value prop"]
    end
    
    subgraph "Consumers"
        MainFrame["MainFrame"]
        Editors["Editors"]
        Dialogs["Dialogs"]
    end
    
    State --> Methods
    Methods --> ContextValue
    ContextValue -->|"useContext"| MainFrame
    ContextValue -->|"useContext"| Editors
    ContextValue -->|"useContext"| Dialogs
```

**PreferencesProvider Component:**
- Loads preferences on mount from localStorage
- Maintains preferences in component state
- Provides all setter methods as bound class methods
- Auto-persists changes to localStorage after state updates
- Handles version checks and changelog display

**Sources:** [newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js:94-573]()

### Common Setter Patterns

All preference setters follow a similar pattern:

1. Update state via `setState`
2. Persist to localStorage in the callback
3. Optionally trigger side effects (e.g., theme changes)

Example setter implementation:
```
_setThemeName(themeName: string) {
  this.setState(
    { values: { ...this.state.values, themeName } },
    () => this._persistValuesToLocalStorage()
  );
}
```

**Sources:** [newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js:204-217](), [newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js:441-451]()

## Preferences Dialog UI

### Dialog Structure

```mermaid
graph TB
    subgraph "PreferencesDialog Component"
        Tabs["Tab Navigation<br/>preferences | shortcuts | folders"]
    end
    
    subgraph "Preferences Tab"
        Language["Language Section<br/>LanguageSelector"]
        Appearance["Appearance Section<br/>UI Theme + Code Editor Theme"]
        Layouts["Layouts Section<br/>Reset buttons for editor layouts"]
        EventsSheet["Events Sheet Section<br/>Zoom, thumbnails, operators, etc."]
        Preview["Preview Section<br/>Menu bar, always on top"]
        Advanced["Advanced Section<br/>Experimental features, diagnostics"]
    end
    
    subgraph "Shortcuts Tab"
        ShortcutsList["ShortcutsList Component<br/>Keyboard shortcut editor"]
    end
    
    subgraph "Folders Tab"
        FolderPicker["LocalFolderPicker<br/>Default project folder"]
    end
    
    Tabs --> Preferences
    Tabs --> Shortcuts
    Tabs --> Folders
    
    Preferences --> Language
    Preferences --> Appearance
    Preferences --> Layouts
    Preferences --> EventsSheet
    Preferences --> Preview
    Preferences --> Advanced
    
    Shortcuts --> ShortcutsList
    Folders --> FolderPicker
```

**Sources:** [newIDE/app/src/MainFrame/Preferences/PreferencesDialog.js:38-459]()

### Key UI Sections

**Language Section** [newIDE/app/src/MainFrame/Preferences/PreferencesDialog.js:127-136]()
- Uses `LanguageSelector` component
- Sets `languageDidChange` flag when modified
- MainFrame reloads extensions when language changes

**Appearance Section** [newIDE/app/src/MainFrame/Preferences/PreferencesDialog.js:137-203]()
- UI theme selector from `themes` registry
- Code editor theme selector from Monaco themes
- Link to theme contribution documentation

**Layouts Section** [newIDE/app/src/MainFrame/Preferences/PreferencesDialog.js:204-240]()
- Reset buttons for each editor type:
  - Scene Editor (`'scene-editor'`)
  - Debugger (`'debugger'`)
  - Resources Editor (`'resources-editor'`)
  - Extension Editor (`'events-functions-extension-editor'`)
- Uses `setDefaultEditorMosaicNode(name, null)` to reset

**Events Sheet Section** [newIDE/app/src/MainFrame/Preferences/PreferencesDialog.js:241-308]()
- Show object thumbnails toggle
- Use assignment operators toggle
- Zoom level slider (14-50)
- Indentation scale slider
- Reset dismissed hints button

**Sources:** [newIDE/app/src/MainFrame/Preferences/PreferencesDialog.js:95-459]()

## Alert Messages and Hints

The preferences system manages visibility of alert messages and tutorial hints:

### Alert Message System

```mermaid
graph LR
    subgraph "Alert Message Types"
        Identifiers["AlertMessageIdentifier<br/>type definition"]
    end
    
    subgraph "Storage"
        Hidden["hiddenAlertMessages<br/>{[id]: boolean}"]
    end
    
    subgraph "Methods"
        Show["showAlertMessage(id, show)"]
        ShowAll["showAllAlertMessages()"]
    end
    
    Identifiers -->|"defines"| Hidden
    Hidden -->|"read"| Components["Components"]
    Show -->|"update"| Hidden
    ShowAll -->|"reset all"| Hidden
```

**Alert Message Identifiers** include:
- `'use-non-smoothed-textures'`
- `'function-extractor-explanation'`
- `'events-based-behavior-explanation'`
- `'command-palette-shortcut'`
- `'asset-installed-explanation'`
- And more... [newIDE/app/src/MainFrame/Preferences/PreferencesContext.js:22-47]()

**Usage Pattern:**
```
const preferences = React.useContext(PreferencesContext);
if (preferences.values.hiddenAlertMessages['alert-id']) {
  // Don't show alert
} else {
  // Show alert with option to hide
  preferences.showAlertMessage('alert-id', false); // Hide it
}
```

**Sources:** [newIDE/app/src/MainFrame/Preferences/PreferencesContext.js:22-171](), [newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js:237-248]()

## Recent Projects Management

The preferences system tracks recently opened projects:

### Recent Projects Data Structure

```mermaid
graph TB
    subgraph "FileMetadataAndStorageProviderName"
        FileMetadata["fileMetadata<br/>(name, version, etc.)"]
        Provider["storageProviderName<br/>(Cloud, LocalFile, etc.)"]
    end
    
    subgraph "Recent Projects Array"
        List["recentProjectFiles<br/>Array of file metadata"]
    end
    
    subgraph "Methods"
        Insert["insertRecentProjectFile()<br/>Add/move to front"]
        Remove["removeRecentProjectFile()<br/>Remove by matching"]
        Get["getRecentProjectFiles()<br/>Return with limit"]
    end
    
    FileMetadata --> List
    Provider --> List
    Insert -->|"prepend"| List
    Remove -->|"filter"| List
    Get -->|"slice"| List
```

**Key Operations:**

- **Insert Recent File** [newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js:330-362]():
  - Removes existing entry if present
  - Prepends new entry to array
  - Limits to 100 entries maximum

- **Remove Recent File** [newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js:364-382]():
  - Filters array by matching file metadata

- **Get Recent Files** [newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js:384-390]():
  - Returns full array or limited slice
  - Default limit: 10 files

**Sources:** [newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js:330-407]()

## Editor-Specific Preferences

### Editor Mosaic Nodes

The system stores custom layouts for different editor types:

```mermaid
graph TB
    subgraph "EditorMosaicName Types"
        SceneEditor["'scene-editor'"]
        Debugger["'debugger'"]
        ResourcesEditor["'resources-editor'"]
        ExtensionEditor["'events-functions-extension-editor'"]
    end
    
    subgraph "Storage"
        MosaicNodes["defaultEditorMosaicNodes<br/>{[name]: EditorMosaicNode | null}"]
    end
    
    subgraph "Methods"
        Get["getDefaultEditorMosaicNode(name)"]
        Set["setDefaultEditorMosaicNode(name, node)"]
    end
    
    SceneEditor --> MosaicNodes
    Debugger --> MosaicNodes
    ResourcesEditor --> MosaicNodes
    ExtensionEditor --> MosaicNodes
    
    Get -->|"retrieve"| MosaicNodes
    Set -->|"save/clear"| MosaicNodes
```

**EditorMosaicNode** represents the layout structure (panels, splits, ratios) for an editor. Setting it to `null` clears the custom layout, reverting to defaults.

**Sources:** [newIDE/app/src/MainFrame/Preferences/PreferencesContext.js:49-54](), [newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js:311-328]()

### Project-Specific Paths

The system tracks the last used path for each resource kind per project:

```mermaid
graph LR
    subgraph "Project Last Used Paths"
        Structure["projectLastUsedPaths<br/>{[projectId]: {[ResourceKind]: path}}"]
    end
    
    subgraph "Resource Kinds"
        Image["'image'"]
        Audio["'audio'"]
        Font["'font'"]
        Video["'video'"]
        Json["'json'"]
        More["etc."]
    end
    
    subgraph "Methods"
        GetPath["getLastUsedPath(project, kind)"]
        SetPath["setLastUsedPath(project, kind, path)"]
    end
    
    Image --> Structure
    Audio --> Structure
    Font --> Structure
    Video --> Structure
    Json --> Structure
    More --> Structure
    
    GetPath -->|"retrieve"| Structure
    SetPath -->|"save"| Structure
```

This allows file dialogs to open in the last location used for that resource type in that specific project.

**Sources:** [newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js:279-309]()

## In-App Tutorial Progress

The preferences system maintains progress for in-app tutorials:

### Tutorial Progress Structure

```
InAppTutorialProgressDatabase = {
  [tutorialId: string]: {
    [userId: string]: {
      step: number,
      progress: Array<number>,  // Percentages per step
      fileMetadataAndStorageProviderName?: FileMetadata,
      projectData: {[key: string]: string}
    }
  }
}
```

**Key Methods:**
- **`saveTutorialProgress()`** [newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js:454-480](): Saves progress for a tutorial/user combination
- **`getTutorialProgress()`** [newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js:482-492](): Retrieves progress for a tutorial/user combination

This allows tutorials to resume where users left off, even across sessions and devices (when synced via user accounts).

**Sources:** [newIDE/app/src/MainFrame/Preferences/PreferencesContext.js:55-67](), [newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js:454-492]()

## Keyboard Shortcuts Management

Keyboard shortcuts are stored in the preferences system as a `ShortcutMap`:

```mermaid
graph TB
    subgraph "Shortcuts System"
        UserMap["userShortcutMap<br/>(custom shortcuts)"]
        DefaultMap["defaultShortcuts<br/>(from DefaultShortcuts.js)"]
    end
    
    subgraph "Merged Shortcuts"
        FinalMap["Final ShortcutMap<br/>(defaults + user overrides)"]
    end
    
    subgraph "Methods"
        Reset["resetShortcutsToDefault()"]
        Set["setShortcutForCommand(name, shortcut)"]
    end
    
    DefaultMap -->|"base"| FinalMap
    UserMap -->|"override"| FinalMap
    Reset -->|"clear"| UserMap
    Set -->|"update"| UserMap
    
    FinalMap --> Components["Components use shortcuts"]
```

**Key Operations:**
- **Reset to Defaults** [newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js:409-419](): Clears all custom shortcuts
- **Set Custom Shortcut** [newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js:421-439](): Updates shortcut for a specific command

The keyboard shortcuts are edited via `ShortcutsList` component in the Preferences Dialog.

**Sources:** [newIDE/app/src/MainFrame/Preferences/PreferencesProvider.js:409-439](), [newIDE/app/src/MainFrame/Preferences/PreferencesDialog.js:372-385]()

## Integration Points

### MainFrame Integration

The `MainFrame` component responds to preference changes:

```mermaid
graph TB
    subgraph "MainFrame Preference Usage"
        LanguageChange["_languageDidChange()<br/>Reload extensions"]
        ThemeChange["Theme context updates<br/>UI re-renders"]
        LayoutReset["Editor layout reset<br/>Reverts to defaults"]
    end
    
    subgraph "PreferencesDialog"
        CloseDialog["onClose({languageDidChange})"]
    end
    
    CloseDialog -->|"if languageDidChange"| LanguageChange
    PreferencesContext -->|"themeName change"| ThemeChange
    PreferencesContext -->|"mosaic node = null"| LayoutReset
```

When the language changes, MainFrame reloads all extensions to update their translations [newIDE/app/src/MainFrame/index.js:832-846]().

**Sources:** [newIDE/app/src/MainFrame/index.js:832-846](), [newIDE/app/src/MainFrame/Preferences/PreferencesDialog.js:95-107]()

### Events Sheet Integration

The Events Sheet reads multiple preferences:

- `eventsSheetShowObjectThumbnails`: Show/hide object thumbnails in events
- `eventsSheetUseAssignmentOperators`: Use `=` instead of "Set to" 
- `eventsSheetZoomLevel`: Font size for events (14-50px)
- `eventsSheetIndentScale`: Indentation multiplier
- `showEffectParameterNames`: Display parameter names for effects

**Sources:** [newIDE/app/src/EventsSheet/index.js:78-80]()

### Scene Editor Integration

The Scene Editor uses preferences for:

- Editor layout (`defaultEditorMosaicNodes['scene-editor']`)
- Instance editor settings (grid, snap, zoom)
- 3D editor enablement (`use3DEditor`)

**Sources:** [newIDE/app/src/SceneEditor/index.js:305-353]()

---

# Page: Project Manager

# Project Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/GDCore/IDE/Events/EventsRemover.cpp
- Core/GDCore/IDE/Events/EventsRemover.h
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
- newIDE/app/src/ProjectManager/index.js
- newIDE/app/src/ResourcesList/index.js
- newIDE/app/src/SceneEditor/index.js
- newIDE/app/src/UI/ListIcon.js
- newIDE/app/src/UI/SortableVirtualizedItemList/ItemRow.js
- newIDE/app/src/UI/SortableVirtualizedItemList/index.js
- newIDE/app/src/Utils/Clipboard.js
- newIDE/app/src/fixtures/TestProject.js

</details>



The Project Manager provides a hierarchical navigation interface for organizing and managing all elements of a GDevelop project. It displays scenes, external events, external layouts, extensions, and global settings in a tree structure, allowing users to create, rename, delete, and reorder project elements.

For information about editing individual scenes, see [Scene Editor](#3.2). For details about the main application frame that hosts the Project Manager, see [Main Frame and Editor Tabs](#3.1).

## Component Architecture

The Project Manager is implemented as the `ProjectManager` React component located in [newIDE/app/src/ProjectManager/index.js](), which serves as the central hub for project structure management. The component is displayed as a drawer or panel and integrates with the MainFrame through callbacks and state management.

**Project Manager Component Hierarchy**

```mermaid
graph TB
    ProjectManager["ProjectManager Component<br/>(index.js)"]
    TreeView["TreeView<br/>Hierarchical list display"]
    SearchBar["SearchBar<br/>Filter items"]
    Dialogs["Dialogs"]
    
    ProjectManager --> TreeView
    ProjectManager --> SearchBar
    ProjectManager --> Dialogs
    
    TreeView --> GameSettings["Game Settings Folder"]
    TreeView --> Scenes["Scenes Folder"]
    TreeView --> Extensions["Extensions Folder"]
    TreeView --> ExternalEvents["External Events Folder"]
    TreeView --> ExternalLayouts["External Layouts Folder"]
    
    GameSettings --> ProjectProperties["Project Properties"]
    GameSettings --> GlobalVariables["Global Variables"]
    GameSettings --> Resources["Resources"]
    GameSettings --> Dashboard["Game Dashboard"]
    
    Scenes --> SceneItems["Scene Items"]
    Extensions --> ExtensionItems["Extension Items"]
    ExternalEvents --> ExternalEventsItems["External Events Items"]
    ExternalLayouts --> ExternalLayoutItems["External Layout Items"]
    
    Dialogs --> ProjectPropertiesDialog["ProjectPropertiesDialog"]
    Dialogs --> GlobalVariablesDialog["GlobalVariablesDialog"]
    Dialogs --> ScenePropertiesDialog["ScenePropertiesDialog"]
    Dialogs --> SceneVariablesDialog["SceneVariablesDialog"]
    Dialogs --> ExtensionsSearchDialog["ExtensionsSearchDialog"]
    
    style ProjectManager fill:#e1f5ff
    style TreeView fill:#ffe1e1
    style Dialogs fill:#e1ffe1
```

Sources: [newIDE/app/src/ProjectManager/index.js:1-1280]()

The component maintains state for currently selected items, open dialogs, and edited project elements. It uses `TreeViewInterface` to manage the tree display and provides imperative methods through `ProjectManagerInterface`:

| Method | Purpose |
|--------|---------|
| `forceUpdateList()` | Triggers re-render of the tree view |
| `focusSearchBar()` | Programmatically focuses the search input |

Sources: [newIDE/app/src/ProjectManager/index.js:406-410]()

## TreeView Item System

The Project Manager uses a polymorphic TreeView item system where each node implements the `TreeViewItemContent` interface. This abstraction allows different project elements to provide their own rendering, context menus, and interaction behaviors.

**TreeView Item Content Interface**

```mermaid
graph TB
    TreeViewItemContent["TreeViewItemContent Interface"]
    
    TreeViewItemContent --> Methods["Core Methods"]
    TreeViewItemContent --> Implementations["Implementations"]
    
    Methods --> getName["getName(): string | React.Node"]
    Methods --> getId["getId(): string"]
    Methods --> onClick["onClick(): void"]
    Methods --> buildMenuTemplate["buildMenuTemplate(i18n, index)"]
    Methods --> rename["rename(newName: string)"]
    Methods --> edit["edit(): void"]
    Methods --> delete["delete(): void"]
    Methods --> moveAt["moveAt(destinationIndex)"]
    
    Implementations --> SceneTreeViewItemContent["SceneTreeViewItemContent<br/>Scene items"]
    Implementations --> ExtensionTreeViewItemContent["ExtensionTreeViewItemContent<br/>Extension items"]
    Implementations --> ExternalEventsTreeViewItemContent["ExternalEventsTreeViewItemContent<br/>External events items"]
    Implementations --> ExternalLayoutTreeViewItemContent["ExternalLayoutTreeViewItemContent<br/>External layout items"]
    Implementations --> LabelTreeViewItemContent["LabelTreeViewItemContent<br/>Static labels"]
    Implementations --> ActionTreeViewItemContent["ActionTreeViewItemContent<br/>Clickable actions"]
```

Sources: [newIDE/app/src/ProjectManager/index.js:125-145]()

Each item type is implemented in dedicated files:
- `SceneTreeViewItemContent` in [newIDE/app/src/ProjectManager/SceneTreeViewItemContent.js]()
- `ExtensionTreeViewItemContent` in [newIDE/app/src/ProjectManager/ExtensionTreeViewItemContent.js]()
- `ExternalEventsTreeViewItemContent` in [newIDE/app/src/ProjectManager/ExternalEventsTreeViewItemContent.js]()
- `ExternalLayoutTreeViewItemContent` in [newIDE/app/src/ProjectManager/ExternalLayoutTreeViewItemContent.js]()

Sources: [newIDE/app/src/ProjectManager/SceneTreeViewItemContent.js:1-50](), [newIDE/app/src/ProjectManager/ExtensionTreeViewItemContent.js:1-50](), [newIDE/app/src/ProjectManager/ExternalEventsTreeViewItemContent.js:1-50](), [newIDE/app/src/ProjectManager/ExternalLayoutTreeViewItemContent.js:1-50]()

### TreeView Item Construction

The tree structure is built dynamically from the project data using helper classes. Root folders are defined with constant identifiers:

```
gameSettingsRootFolderId = 'project-manager-tab-game-settings'
scenesRootFolderId = 'project-manager-tab-scenes'
extensionsRootFolderId = 'project-manager-tab-extensions'
externalEventsRootFolderId = 'project-manager-tab-external-events'
externalLayoutsRootFolderId = 'project-manager-tab-external-layout'
```

Sources: [newIDE/app/src/ProjectManager/index.js:90-105]()

## Project Item Management

### Scene Management

Scenes represent the playable levels or screens in a game. The Project Manager provides operations for creating, renaming, deleting, and reordering scenes through the `SceneTreeViewItemContent` class.

**Scene Item Operations Flow**

```mermaid
sequenceDiagram
    participant User
    participant TreeView
    participant SceneTreeViewItemContent
    participant ProjectManager
    participant Project as "gdProject"
    
    User->>TreeView: Click "Add Scene"
    TreeView->>ProjectManager: addNewScene(index, i18n)
    ProjectManager->>Project: insertNewLayout(name, index)
    Project-->>ProjectManager: newScene
    ProjectManager->>ProjectManager: addDefaultLightToAllLayers(newScene)
    ProjectManager->>ProjectManager: onSceneAdded()
    ProjectManager->>ProjectManager: onProjectItemModified()
    ProjectManager->>TreeView: scrollToItem(sceneItemId)
    ProjectManager->>TreeView: editName(sceneItemId)
    TreeView-->>User: Focus name field
    
    User->>TreeView: Right-click scene
    TreeView->>SceneTreeViewItemContent: buildMenuTemplate()
    SceneTreeViewItemContent-->>TreeView: Menu options
    TreeView-->>User: Show context menu
    
    User->>TreeView: Select "Rename"
    TreeView->>ProjectManager: editName(sceneItemId)
    ProjectManager->>TreeView: renameItemFromId(sceneItemId)
    TreeView-->>User: Inline text field
    
    User->>TreeView: Enter new name
    TreeView->>SceneTreeViewItemContent: rename(newName)
    SceneTreeViewItemContent->>Project: layout.setName(newName)
    SceneTreeViewItemContent->>ProjectManager: onRenameLayout(oldName, newName)
```

Sources: [newIDE/app/src/ProjectManager/index.js:646-678](), [newIDE/app/src/ProjectManager/SceneTreeViewItemContent.js:100-250]()

Scene items expose additional properties through their dataset for testing and automation:

| Dataset Property | Description |
|-----------------|-------------|
| `scene-name` | The layout name |

Sources: [newIDE/app/src/ProjectManager/SceneTreeViewItemContent.js:70-75]()

Context menu options for scenes include:
- **Open Scene** - Opens the scene in the Scene Editor
- **Open Scene Events** - Opens the scene's events in the Events Sheet
- **Open Scene Properties** - Opens properties dialog
- **Open Scene Variables** - Opens variables editor
- **Rename Scene** - Enables inline renaming
- **Set as Start Scene** - Marks as the first scene to load
- **Delete Scene** - Removes the scene after confirmation

Sources: [newIDE/app/src/ProjectManager/SceneTreeViewItemContent.js:150-220]()

### Extension Management

Extensions contain custom behaviors, objects, and functions. The `ExtensionTreeViewItemContent` manages extension items in the tree.

**Extension Item Context Menu Structure**

```mermaid
graph LR
    ExtensionItem["Extension Item"]
    
    ExtensionItem --> OpenExtension["Open Extension"]
    ExtensionItem --> EditExtension["Edit Properties"]
    ExtensionItem --> ViewDetails["View Extension Details"]
    ExtensionItem --> DeleteExtension["Delete Extension"]
    ExtensionItem --> RenameExtension["Rename Extension"]
    ExtensionItem --> ExportExtension["Export as Package"]
    
    OpenExtension --> EventsFunctionsExtensionEditor["Opens in<br/>EventsFunctionsExtensionEditor"]
    EditExtension --> InstalledExtensionDetails["Opens InstalledExtensionDetails dialog"]
    DeleteExtension --> ConfirmationDialog["Shows confirmation<br/>if extension is used"]
```

Sources: [newIDE/app/src/ProjectManager/ExtensionTreeViewItemContent.js:120-250]()

Extensions can be searched and installed through the `ExtensionsSearchDialog`, which is opened when clicking the "Add Extension" button. The dialog allows browsing community extensions and creating new custom extensions.

Sources: [newIDE/app/src/ProjectManager/index.js:599-709]()

### External Events and External Layouts

External Events are reusable event sheets that can be included in multiple scenes, while External Layouts are reusable object arrangements.

**External Events Item Operations**

| Operation | Method | Description |
|-----------|--------|-------------|
| Open | `onClick()` | Opens in Events Sheet editor via `onOpenExternalEvents(name)` |
| Rename | `rename(newName)` | Updates name and triggers `onRenameExternalEvents()` |
| Delete | `delete()` | Removes after confirmation via `onDeleteExternalEvents()` |
| Properties | Via context menu | Opens properties if available |

Sources: [newIDE/app/src/ProjectManager/ExternalEventsTreeViewItemContent.js:80-180]()

**External Layout Item Operations**

| Operation | Method | Description |
|-----------|--------|-------------|
| Open | `onClick()` | Opens in External Layout editor via `onOpenExternalLayout(name)` |
| Rename | `rename(newName)` | Updates name and triggers `onRenameExternalLayout()` |
| Delete | `delete()` | Removes after confirmation via `onDeleteExternalLayout()` |

Sources: [newIDE/app/src/ProjectManager/ExternalLayoutTreeViewItemContent.js:80-180]()

## Dialogs and Property Editing

The Project Manager orchestrates several modal dialogs for editing project properties and settings. These dialogs are rendered conditionally based on component state.

**Dialog State Management**

```mermaid
graph TB
    State["Component State"]
    
    State --> projectPropertiesDialogOpen["projectPropertiesDialogOpen: boolean"]
    State --> projectVariablesEditorOpen["projectVariablesEditorOpen: boolean"]
    State --> editedPropertiesLayout["editedPropertiesLayout: gdLayout | null"]
    State --> editedVariablesLayout["editedVariablesLayout: gdLayout | null"]
    State --> extensionsSearchDialogOpen["extensionsSearchDialogOpen: boolean"]
    State --> openedExtensionShortHeader["openedExtensionShortHeader: object | null"]
    State --> openedExtensionName["openedExtensionName: string | null"]
    
    projectPropertiesDialogOpen --> ProjectPropertiesDialog["ProjectPropertiesDialog<br/>Edit game metadata"]
    projectVariablesEditorOpen --> GlobalVariablesDialog["GlobalVariablesDialog<br/>Edit global variables"]
    editedPropertiesLayout --> ScenePropertiesDialog["ScenePropertiesDialog<br/>Edit scene settings"]
    editedVariablesLayout --> SceneVariablesDialog["SceneVariablesDialog<br/>Edit scene variables"]
    extensionsSearchDialogOpen --> ExtensionsSearchDialog["ExtensionsSearchDialog<br/>Browse extensions"]
    openedExtensionName --> InstalledExtensionDetails["InstalledExtensionDetails<br/>View extension info"]
```

Sources: [newIDE/app/src/ProjectManager/index.js:515-610]()

### Project Properties Dialog

The `ProjectPropertiesDialog` allows editing game metadata such as name, description, version, package name, orientation, and platform-specific settings. It supports multiple tabs including properties, loading screen, icons, and watermark configuration.

When the user saves changes:

```mermaid
sequenceDiagram
    participant User
    participant ProjectPropertiesDialog
    participant ProjectManager
    participant MainFrame
    
    User->>ProjectPropertiesDialog: Click "Apply"
    ProjectPropertiesDialog->>ProjectPropertiesDialog: Validate inputs
    ProjectPropertiesDialog->>ProjectManager: onProjectPropertiesApplied({newName?})
    ProjectManager->>ProjectManager: triggerUnsavedChanges()
    alt Name changed
        ProjectManager->>MainFrame: onChangeProjectName(newName)
    end
    ProjectManager->>ProjectManager: setState({projectPropertiesDialogOpen: false})
```

Sources: [newIDE/app/src/ProjectManager/index.js:534-544]()

### Variables Dialogs

The Project Manager provides access to two variable scopes:

1. **Global Variables** - Accessible from all scenes via `GlobalVariablesDialog`
2. **Scene Variables** - Specific to individual scenes via `SceneVariablesDialog`

Both dialogs allow creating, editing, and deleting variables with support for different types (number, string, boolean, structure, array).

Sources: [newIDE/app/src/ProjectManager/index.js:577-596]()

## Project Structure and Navigation

The Project Manager renders the project hierarchy in a `TreeView` component with collapsible sections. The tree structure follows this organization:

**Project Tree Structure**

```mermaid
graph TB
    Root["Project Root"]
    
    Root --> GameSettings["Game Settings<br/>(Root Folder)"]
    Root --> Scenes["Scenes<br/>(Root Folder)"]
    Root --> Extensions["Extensions<br/>(Root Folder)"]
    Root --> ExternalEvents["External Events<br/>(Root Folder)"]
    Root --> ExternalLayouts["External Layouts<br/>(Root Folder)"]
    
    GameSettings --> ProjectProperties["Project Properties<br/>(Action Item)"]
    GameSettings --> GameDashboard["Manage<br/>(Action Item)"]
    GameSettings --> GlobalVars["Global Variables<br/>(Action Item)"]
    GameSettings --> GameResources["Resources<br/>(Action Item)"]
    
    Scenes --> Scene1["Scene 1<br/>(Scene Item)"]
    Scenes --> Scene2["Scene 2<br/>(Scene Item)"]
    Scenes --> SceneN["...<br/>(Scene Items)"]
    
    Extensions --> Extension1["Extension 1<br/>(Extension Item)"]
    Extensions --> Extension2["Extension 2<br/>(Extension Item)"]
    
    ExternalEvents --> ExtEvt1["External Events 1<br/>(External Events Item)"]
    ExternalEvents --> ExtEvt2["External Events 2<br/>(External Events Item)"]
    
    ExternalLayouts --> ExtLayout1["External Layout 1<br/>(External Layout Item)"]
    ExternalLayouts --> ExtLayout2["External Layout 2<br/>(External Layout Item)"]
```

Sources: [newIDE/app/src/ProjectManager/index.js:715-1000]()

### Search and Filtering

The Project Manager includes a `SearchBar` component that filters visible items based on the search text. The filtering is case-insensitive and searches across item names.

Sources: [newIDE/app/src/ProjectManager/index.js:506-507]()

### Item Reordering

Items within the same category can be reordered by dragging. The drag-and-drop system uses React DnD with a custom type `extensionItemReactDndType`. When an item is dropped, the `moveAt(destinationIndex)` method is called on the item content to update the project data structure.

Sources: [newIDE/app/src/ProjectManager/index.js:123](), [newIDE/app/src/ProjectManager/SceneTreeViewItemContent.js:240-260]()

## Integration with MainFrame

The Project Manager is integrated into the MainFrame as a togglable drawer or panel. The MainFrame provides callbacks and manages the overall application state.

**MainFrame Integration Points**

```mermaid
graph TB
    MainFrame["MainFrame Component"]
    ProjectManager["ProjectManager Component"]
    EditorTabs["EditorTabsHandler"]
    
    MainFrame -->|Props| ProjectManager
    ProjectManager -->|Callbacks| MainFrame
    
    MainFrame -->|"openProjectManager(boolean)"| ProjectManager
    ProjectManager -->|"toggleProjectManager()"| MainFrame
    
    ProjectManager -->|"onOpenLayout(name)"| MainFrame
    MainFrame -->|Opens tab| EditorTabs
    
    ProjectManager -->|"onOpenExternalEvents(name)"| MainFrame
    MainFrame -->|Opens tab| EditorTabs
    
    ProjectManager -->|"onOpenEventsFunctionsExtension(...)"| MainFrame
    MainFrame -->|Opens tab| EditorTabs
    
    ProjectManager -->|"onDeleteLayout(layout, callback)"| MainFrame
    MainFrame -->|Closes related tabs| EditorTabs
    MainFrame -->|Confirms deletion| ProjectManager
    
    ProjectManager -->|"onOpenHomePage()"| MainFrame
    MainFrame -->|Opens home tab| EditorTabs
    
    ProjectManager -->|"onOpenResources()"| MainFrame
    MainFrame -->|Opens resources tab| EditorTabs
```

Sources: [newIDE/app/src/MainFrame/index.js:17-20](), [newIDE/app/src/ProjectManager/index.js:411-442]()

### Callbacks Provided by MainFrame

The MainFrame passes numerous callbacks to the Project Manager:

| Callback | Purpose |
|----------|---------|
| `onChangeProjectName` | Updates project name in MainFrame state |
| `onSaveProjectProperties` | Saves project after properties change |
| `onOpenLayout` | Opens scene in Scene Editor tab |
| `onOpenExternalEvents` | Opens external events in Events Sheet tab |
| `onOpenExternalLayout` | Opens external layout in editor tab |
| `onOpenEventsFunctionsExtension` | Opens extension in Extension Editor tab |
| `onDeleteLayout` | Closes scene tabs and removes from project |
| `onDeleteExternalEvents` | Closes external events tabs and removes |
| `onDeleteExternalLayout` | Closes external layout tabs and removes |
| `onDeleteEventsFunctionsExtension` | Closes extension tabs and removes |
| `onRenameLayout` | Updates scene name in open tabs |
| `onRenameExternalEvents` | Updates external events name in open tabs |
| `onRenameExternalLayout` | Updates external layout name in open tabs |
| `onRenameEventsFunctionsExtension` | Updates extension name in open tabs |
| `onOpenResources` | Opens resources editor tab |
| `onReloadEventsFunctionsExtensions` | Reloads all extensions after changes |
| `onShareProject` | Opens share dialog |
| `onOpenHomePage` | Opens home page tab |

Sources: [newIDE/app/src/ProjectManager/index.js:411-442](), [newIDE/app/src/MainFrame/index.js:1560-1680]()

### Project Manager Drawer

The Project Manager is rendered as a drawer component on desktop and as a swipeable drawer on mobile. The drawer state is controlled by the `projectManagerOpen` state in MainFrame:

```
const [projectManagerOpen, openProjectManager] = React.useState<boolean>(false);
```

The drawer can be toggled via menu items, keyboard shortcuts, or programmatically through the `toggleProjectManager` callback.

Sources: [newIDE/app/src/MainFrame/index.js:419-421](), [newIDE/app/src/ProjectManager/ProjectManagerDrawer.js:1-100]()

## Command Palette Integration

The Project Manager integrates with the Command Palette system through `ProjectManagerCommands`, which registers commands for quickly accessing project management operations.

Sources: [newIDE/app/src/ProjectManager/ProjectManagerCommands.js:1-50]()

## Unsaved Changes Tracking

The Project Manager uses the `UnsavedChangesContext` to track modifications:

```javascript
const unsavedChanges = React.useContext(UnsavedChangesContext);
const { triggerUnsavedChanges } = unsavedChanges;
```

Operations that modify the project structure call `triggerUnsavedChanges()` to mark the project as having unsaved changes, prompting the user to save before closing.

Sources: [newIDE/app/src/ProjectManager/index.js:484-486](), [newIDE/app/src/ProjectManager/index.js:623-628]()

---

# Page: Electron Application

# Electron Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- newIDE/app/.gitignore
- newIDE/app/package-lock.json
- newIDE/app/package.json
- newIDE/app/public/index.html
- newIDE/app/scripts/make-version-metadata.js
- newIDE/app/src/Utils/Analytics/EventSender.js
- newIDE/app/src/Utils/Window.js
- newIDE/app/src/Version/index.js
- newIDE/app/src/index.js
- newIDE/electron-app/.env.dist
- newIDE/electron-app/app/LocalFileUploader.js
- newIDE/electron-app/app/Utils/UrlLoader.js
- newIDE/electron-app/app/main.js
- newIDE/electron-app/app/package-lock.json
- newIDE/electron-app/app/package.json
- newIDE/electron-app/build/entitlements.mac.inherit.plist
- newIDE/electron-app/package-lock.json
- newIDE/electron-app/package.json
- newIDE/electron-app/scripts/app-build.js
- newIDE/electron-app/scripts/build.js
- newIDE/electron-app/scripts/electron-builder-after-sign.js

</details>



This document covers the Electron wrapper for GDevelop's IDE, explaining how it enables the application to run as a desktop program with access to native system capabilities. It details the main process architecture, IPC communication mechanisms, and build system.

For information about the actual IDE components running within Electron, see [IDE Components](#3).

## Architecture Overview

The GDevelop Electron application wraps the React-based IDE in an Electron shell, providing native desktop capabilities while maintaining compatibility with the web version. The application uses Electron version 18.2.2.

**Electron Application Structure**

```mermaid
graph TB
    subgraph "newIDE/electron-app/"
        MainEntry["app/main.js<br/>(Main Process Entry)"]
        AppPkg["app/package.json<br/>v5.6.251"]
        
        subgraph "app/ - Main Process Modules"
            LocalUpload["LocalFileUploader.js<br/>uploadLocalFile()"]
            LocalDownload["LocalFileDownloader.js<br/>downloadLocalFile()"]
            ServeFolder["ServeFolder.js<br/>serveFolder()"]
            DebugServer["DebuggerServer.js<br/>startDebuggerServer()"]
            PreviewWin["PreviewWindow.js<br/>openPreviewWindow()"]
            MainMenu["MainMenu.js<br/>buildElectronMenuFromDeclarativeTemplate()"]
            FSWatch["LocalFilesystemWatcher.js<br/>setupWatcher()"]
            URLLoad["Utils/UrlLoader.js<br/>load(), registerGdideProtocol()"]
            ExtEditor["LocalExternalEditorWindow.js<br/>loadExternalEditorWindow()"]
            Discord["DiscordRichPresence.js<br/>setUpDiscordRichPresence()"]
        end
        
        BuildScripts["scripts/build.js<br/>scripts/app-build.js"]
        ElectronBuilderCfg["electron-builder-config.js"]
    end
    
    subgraph "newIDE/app/ - Renderer Process"
        IndexHTML["public/index.html<br/>&lt;div id='root'&gt;"]
        Bootstrap["src/index.js<br/>Bootstrapper component"]
        LocalApp["src/LocalApp.js<br/>Desktop-specific UI"]
        WindowUtil["src/Utils/Window.js<br/>setTitle(), setBounds()"]
        OptReq["src/Utils/OptionalRequire.js<br/>optionalRequire()"]
        EventSender["src/Utils/Analytics/EventSender.js<br/>recordEvent()"]
    end
    
    MainEntry --> LocalUpload
    MainEntry --> LocalDownload
    MainEntry --> ServeFolder
    MainEntry --> DebugServer
    MainEntry --> PreviewWin
    MainEntry --> MainMenu
    MainEntry --> FSWatch
    MainEntry --> URLLoad
    MainEntry --> ExtEditor
    MainEntry --> Discord
    
    MainEntry -.loads.-> IndexHTML
    IndexHTML --> Bootstrap
    Bootstrap --> LocalApp
    LocalApp --> WindowUtil
    LocalApp --> OptReq
    LocalApp --> EventSender
    
    IPC["ipcMain ↔ ipcRenderer"]
    Remote["@electron/remote v2.0.8"]
    
    MainEntry <--> IPC
    LocalApp <--> IPC
    MainEntry <--> Remote
    WindowUtil --> Remote
```

**Key Characteristics:**
- **Main Process**: Node.js environment running `app/main.js` with access to Electron APIs and Node modules
- **Renderer Process**: Chromium environment running the React application with limited Node.js access via `nodeIntegration: true`
- **IPC Mechanisms**: Uses both `ipcMain`/`ipcRenderer` for async communication and `@electron/remote` for synchronous remote calls
- **Build Output**: Packaged into platform-specific installers (.exe for Windows, .dmg for macOS, .AppImage for Linux)

Sources: [newIDE/electron-app/app/main.js:1-10](), [newIDE/electron-app/app/package.json:1-10](), [newIDE/app/src/index.js:1-25](), [newIDE/app/public/index.html:1-15]()

## Main Process

The main process (`main.js`) serves as the entry point for the Electron application. It handles initialization, window management, and provides native system capabilities through IPC handlers.

### Application Initialization

**Main Process Startup Sequence**

```mermaid
sequenceDiagram
    participant Electron as "electron.app"
    participant Main as "main.js"
    participant Protocol as "protocol.registerSchemesAsPrivileged()"
    participant BrowserWin as "new BrowserWindow()"
    participant Remote as "@electron/remote"
    participant URLLoader as "UrlLoader.load()"
    participant AutoUpd as "autoUpdater"
    
    Electron->>Main: "app.on('ready')"
    Main->>Main: "parseArgs(process.argv)"
    Note over Main: "args = { dev-tools, disable-update-check, mode, width, height }"
    Main->>Protocol: "registerGdideProtocol({ isDev })"
    Note over Protocol: "Register gdide:// for HTML modules"
    Main->>BrowserWin: "width: 800, height: 600<br/>webPreferences: { nodeIntegration: true }"
    BrowserWin-->>Main: "mainWindow"
    Main->>Remote: "initialize(); enable(mainWindow.webContents)"
    Main->>URLLoader: "load({ window, isDev, path: '/index.html' })"
    Note over URLLoader: "Dev: http://localhost:3000<br/>Prod: file://app/www/index.html"
    Main->>Main: "Menu.setApplicationMenu(buildPlaceholderMainMenu())"
    Main->>Main: "Setup IPC handlers (163+ lines)"
    Main->>AutoUpd: "autoUpdater.logger = log"
    Main->>Main: "setUpDiscordRichPresence(ipcMain)"
```

**Initialization Steps:**

1. **Argument Parsing** ([main.js:62-68]()): Parses command-line arguments using `minimist`, supporting `--dev-tools`, `--disable-update-check`, and window dimensions
2. **Protocol Registration** ([main.js:71]()): Registers `gdide://` scheme for loading JavaScript modules (required for HTML module support)
3. **Window Creation** ([main.js:86-131]()): Creates `BrowserWindow` with `nodeIntegration: true` and `contextIsolation: false` to allow Node.js access in renderer
4. **Remote Module** ([main.js:46, 135]()): Initializes `@electron/remote` to enable synchronous IPC calls from renderer
5. **Content Loading** ([main.js:146-151]()): Loads either development server (`http://localhost:3000`) or production build (`file://app/www/index.html`)
6. **IPC Handlers** ([main.js:163-390]()): Registers all IPC handlers for file operations, preview windows, external editors, debugging, etc.
7. **Auto-Updater** ([main.js:54-56, 392-460]()): Configures `electron-updater` with logging and sets up update event handlers
8. **Discord Integration** ([main.js:462]()): Enables Discord Rich Presence for showing game development activity

Sources: [newIDE/electron-app/app/main.js:1-80](), [newIDE/electron-app/app/main.js:86-164](), [newIDE/electron-app/app/Utils/UrlLoader.js:11-21]()

### Native Capabilities

The main process provides various native capabilities:

1. **File System Access**:
   - Local file uploading: `LocalFileUploader.js`
   - Local file downloading: `LocalFileDownloader.js`
   - File system watching: `LocalFilesystemWatcher.js`

2. **Networking**:
   - Local development server: `ServeFolder.js`
   - Network IP discovery
   - Debugger WebSocket server: `DebuggerServer.js`

3. **Window Management**:
   - Preview windows: `PreviewWindow.js`
   - External editor windows (Piskel, JFXR, Yarn)
   - Title bar customization

4. **System Integration**:
   - Auto-updates via `electron-updater`
   - Discord Rich Presence
   - URL handling

Sources: [newIDE/electron-app/app/main.js:176-424]()

## IPC Communication

The Electron application uses two IPC patterns:

1. **`ipcMain.handle()` / `ipcRenderer.invoke()`**: Async request-response pattern (returns Promise)
2. **`ipcMain.on()` / `ipcRenderer.send()`**: One-way or callback-based messaging

**IPC Communication Flow**

```mermaid
sequenceDiagram
    participant Renderer as "LocalApp.js<br/>(Renderer)"
    participant IPCRenderer as "ipcRenderer"
    participant IPCMain as "ipcMain"
    participant Handler as "main.js<br/>Handler"
    participant Module as "PreviewWindow.js"
    
    Note over Renderer: "User triggers preview"
    Renderer->>IPCRenderer: "ipcRenderer.invoke('preview-open', options)"
    IPCRenderer->>IPCMain: "IPC message"
    IPCMain->>Handler: "ipcMain.handle('preview-open')"
    Handler->>Module: "openPreviewWindow({ parentWindow, ... })"
    Module-->>Handler: "{ id: windowId }"
    Handler-->>IPCMain: "return { id }"
    IPCMain-->>IPCRenderer: "Promise resolves"
    IPCRenderer-->>Renderer: "{ id: windowId }"
    
    Note over Renderer: "Auto-updater check"
    Renderer->>IPCRenderer: "ipcRenderer.on('update-status', callback)"
    Note over Handler: "autoUpdater fires event"
    Handler->>IPCMain: "mainWindow.webContents.send('update-status', status)"
    IPCMain->>IPCRenderer: "Event message"
    IPCRenderer->>Renderer: "callback(status)"
```

**IPC Handlers Implemented in main.js**

| IPC Channel | Type | Handler Location | Implementation Module | Purpose |
|-------------|------|------------------|----------------------|---------|
| `preview-open` | `handle` | [main.js:185-196]() | `PreviewWindow.openPreviewWindow()` | Create game preview window with capture options |
| `preview-close` | `handle` | [main.js:197-199]() | `PreviewWindow.closePreviewWindow()` | Close specific preview by window ID |
| `preview-close-all` | `handle` | [main.js:201-203]() | `PreviewWindow.closeAllPreviewWindows()` | Close all open preview windows |
| `piskel-load` | `handle` | [main.js:206-213]() | `loadExternalEditorWindow()` | Load Piskel sprite editor |
| `jfxr-load` | `handle` | [main.js:216-223]() | `loadExternalEditorWindow()` | Load JFXR sound effect generator |
| `yarn-load` | `handle` | [main.js:226-233]() | `loadExternalEditorWindow()` | Load Yarn dialogue tree editor |
| `local-file-upload` | `on` | [main.js:236-258]() | `LocalFileUploader.uploadLocalFile()` | Upload local file to signed URL with progress |
| `titlebar-set-overlay-options` | `handle` | [main.js:261-272]() | `mainWindow.setTitleBarOverlay()` | Customize Windows titlebar colors |
| `window-maximize-toggle` | `handle` | [main.js:275-283]() | `mainWindow.isMaximized()` | Toggle window maximize/restore |
| `local-file-download` | `handle` | [main.js:286-289]() | `LocalFileDownloader.downloadLocalFile()` | Download file from URL to local path |
| `local-file-save-from-arraybuffer` | `handle` | [main.js:290-299]() | `saveLocalFileFromArrayBuffer()` | Save ArrayBuffer to local file |
| `local-filesystem-watcher-setup` | `handle` | [main.js:302-314]() | `setupWatcher()` | Watch folder for file changes |
| `local-filesystem-watcher-disable` | `handle` | [main.js:315-320]() | `disableWatcher()` | Stop file system watcher by ID |
| `serve-folder` | `on` | [main.js:323-332]() | `ServeFolder.serveFolder()` | Start local HTTP server for folder |
| `stop-server` | `on` | [main.js:334-340]() | `ServeFolder.stopServer()` | Stop local HTTP server |
| `get-local-network-ip` | `on` | [main.js:342-344]() | `findLocalIp()` | Get device's local network IP address |
| `setup-local-gdjs-development-watcher` | `on` | [main.js:347-349]() | `setupLocalGDJSDevelopmentWatcher()` | Watch GDJS runtime for hot-reload |
| `close-local-gdjs-development-watcher` | `on` | [main.js:351-353]() | `closeLocalGDJSDevelopmentWatcher()` | Stop GDJS runtime watcher |
| `debugger-start-server` | `on` | [main.js:364-380]() | `DebuggerServer.startDebuggerServer()` | Start WebSocket server for game debugging |
| `debugger-send-message` | `on` | [main.js:382-386]() | `DebuggerServer.sendMessage()` | Send message to debugger client |
| `debugger-close-all-connections` | `on` | [main.js:388-390]() | `DebuggerServer.closeAllConnections()` | Close all debugger WebSocket connections |
| `updates-check-and-download` | `on` | [main.js:392-398]() | `autoUpdater.checkForUpdatesAndNotify()` | Check and auto-download updates |
| `updates-check` | `on` | [main.js:400-404]() | `autoUpdater.checkForUpdates()` | Check for updates without downloading |
| `set-main-menu` | `on` | [main.js:163-167]() | `buildElectronMenuFromDeclarativeTemplate()` | Update application menu from template |

**Renderer to Main Communication**

The renderer process accesses these handlers through utility wrappers that provide a clean API:

```javascript
// Example: Window.js uses @electron/remote for synchronous calls
const browserWindow = remote.getCurrentWindow();
browserWindow.setTitle(title);

// Example: Direct IPC for async operations
ipcRenderer.invoke('preview-open', options);
```

Sources: [newIDE/electron-app/app/main.js:163-404](), [newIDE/app/src/Utils/Window.js:8-12]()

## Renderer Process Integration

The renderer process (React app) integrates with Electron through utility modules that provide an abstraction layer over Electron APIs, ensuring compatibility with both desktop and web environments.

### Renderer Process Utilities

The renderer process uses several utilities to abstract platform differences between Electron and web environments.

**Window.js - Platform-Agnostic Window Operations**

```mermaid
graph LR
    subgraph "Window.js Static Methods"
        SetTitle["setTitle(title)"]
        SetBounds["setBounds(x, y, w, h)"]
        SetBgColor["setWindowBackgroundColor(color)"]
        ShowMsg["showMessageBox(message, type)"]
        OpenURL["openExternalURL(url)"]
        GetArgs["getArguments()"]
        IsDev["isDev()"]
        ToggleMax["toggleMaximize()"]
    end
    
    subgraph "Electron Environment"
        Remote["@electron/remote"]
        RemoteWin["remote.getCurrentWindow()"]
        IPC["ipcRenderer"]
    end
    
    subgraph "Web Environment"
        DocTitle["document.title"]
        WinOpen["window.open()"]
        URLParams["URLSearchParams"]
    end
    
    SetTitle --> Remote
    SetTitle --> DocTitle
    SetBounds --> RemoteWin
    SetBgColor --> IPC
    SetBgColor --> DocTitle
    ShowMsg --> Remote
    ShowMsg --> DocTitle
    OpenURL --> Remote
    OpenURL --> WinOpen
    GetArgs --> Remote
    GetArgs --> URLParams
    ToggleMax --> IPC
```

**Key Window.js Methods:**

| Method | Electron Implementation | Web Fallback | Source |
|--------|------------------------|--------------|--------|
| `setTitle(title)` | `remote.getCurrentWindow().setTitle()` | `document.title = title` | [Window.js:79-95]() |
| `setWindowBackgroundColor(color)` | `ipcRenderer.invoke('titlebar-set-overlay-options')` | `document.body.style.backgroundColor` | [Window.js:97-130]() |
| `setBounds(x, y, w, h)` | `remote.getCurrentWindow().setBounds()` | Not available | [Window.js:132-156]() |
| `showMessageBox(message, type)` | `remote.dialog.showMessageBoxSync()` | `alert(message)` | [Window.js:251-266]() |
| `showConfirmDialog(message, type)` | `remote.dialog.showMessageBoxSync()` | `confirm(message)` | [Window.js:300-317]() |
| `openExternalURL(url)` | `electron.shell.openExternal(url)` | `window.open(url)` | [Window.js:354-370]() |
| `getArguments()` | `remote.getGlobal('args')` | Parse `URLSearchParams` | [Window.js:208-224]() |
| `isDev()` | `remote.require('electron-is-dev')` | `process.env.NODE_ENV` | [Window.js:385-401]() |
| `toggleMaximize()` | `ipcRenderer.invoke('window-maximize-toggle')` | Not available | [Window.js:410-414]() |

**OptionalRequire.js - Conditional Module Loading**

```javascript
// Implementation allows safe requiring of Electron modules
const optionalRequire = (module) => {
  try {
    return require(module);
  } catch (error) {
    return null;
  }
};

// Usage in Window.js
const electron = optionalRequire('electron');
const remote = optionalRequire('@electron/remote');

// Usage pattern allows cross-platform code
if (electron) {
  // Electron-specific code
} else {
  // Web-specific code
}
```

This pattern is used throughout the codebase to conditionally access Electron APIs, ensuring the same code runs in both desktop and web environments.

Sources: [newIDE/app/src/Utils/Window.js:1-415](), [newIDE/app/src/Utils/OptionalRequire.js]()

## Build and Distribution

The Electron application uses `electron-builder` for packaging and distribution across platforms.

**Build Pipeline**

```mermaid
graph TD
    subgraph "Build Scripts"
        BuildJS["scripts/build.js"]
        AppBuildJS["scripts/app-build.js"]
        AfterSignJS["scripts/electron-builder-after-sign.js"]
    end
    
    subgraph "app-build.js Process"
        CheckSize["checkLibGDjsSize()<br/>Verify libGD.js < 2 MiB"]
        ReactBuild["cd ../app && npm run build"]
        CopyWWW["cp -r ../app/build/* app/www/"]
    end
    
    subgraph "electron-builder"
        Config["electron-builder-config.js<br/>appId: com.gdevelop-app.ide"]
        Builder["electron-builder --config"]
        PlatformBuilds["Platform Packaging"]
    end
    
    subgraph "Platform Outputs"
        WinEXE["Windows: .exe installer<br/>NSIS with auto-updater"]
        MacDMG["macOS: .dmg<br/>+ notarization"]
        LinuxPkg["Linux: .AppImage, .deb, .rpm"]
    end
    
    BuildJS --> AppBuildJS
    AppBuildJS --> CheckSize
    CheckSize --> ReactBuild
    ReactBuild --> CopyWWW
    
    BuildJS --> Builder
    Builder --> Config
    Config --> PlatformBuilds
    
    PlatformBuilds --> WinEXE
    PlatformBuilds --> MacDMG
    PlatformBuilds --> LinuxPkg
    
    MacDMG --> AfterSignJS
    AfterSignJS --> Notarize["@electron/notarize<br/>Apple ID notarization"]
```

**Build Process Steps:**

1. **Pre-build Validation** ([app-build.js:13-45]()):
   - Checks `libGD.js` size is under 2 MiB (ensures production build, not debug)
   - Verifies `libGD.wasm` exists

2. **React App Build** ([app-build.js:48-54]()):
   - Runs `npm run build` in `newIDE/app/`
   - Generates optimized production bundle in `newIDE/app/build/`

3. **Copy to Electron** ([app-build.js:56-63]()):
   - Clears `electron-app/app/www/`
   - Copies React build to `app/www/` (loaded by main.js)

4. **Electron Packaging** ([build.js:18-34]()):
   - Invokes `electron-builder` with configuration
   - Supports platforms: `--mac`, `--win`, `--linux`
   - Uses configuration from `electron-builder-config.js`

5. **macOS Notarization** ([electron-builder-after-sign.js:6-58]()):
   - Triggered via `afterSign` hook in electron-builder
   - Uses `@electron/notarize` with Apple ID credentials from `.env`
   - Required for distribution outside Mac App Store

**Build Configuration**

The `electron-builder-config.js` specifies:
- **App ID**: `com.gdevelop-app.ide`
- **Product Name**: GDevelop 5
- **Windows**: NSIS installer with one-click installation
- **macOS**: DMG with code signing and notarization
- **Linux**: AppImage, deb, and rpm packages
- **Auto-updater**: Integrated via `electron-updater`

**Package.json Scripts**

| Script | Command | Purpose |
|--------|---------|---------|
| `app-build` | `node scripts/app-build.js` | Build React app and copy to Electron |
| `build` | `node scripts/build.js` | Full build including packaging |
| `start` | `electron app` | Run Electron app in development |

Sources: [newIDE/electron-app/scripts/build.js:1-35](), [newIDE/electron-app/scripts/app-build.js:1-65](), [newIDE/electron-app/scripts/electron-builder-after-sign.js:1-58](), [newIDE/electron-app/package.json:11-20]()

### Auto-Updates

The application uses `electron-updater` v4.2.0 for automatic updates.

**Auto-Update Flow**

```mermaid
sequenceDiagram
    participant User as "User/IDE"
    participant Renderer as "Renderer Process"
    participant IPC as "IPC"
    participant Main as "main.js"
    participant Updater as "autoUpdater"
    participant Server as "Update Server"
    
    User->>Renderer: "Check for updates"
    Renderer->>IPC: "ipcRenderer.send('updates-check')"
    IPC->>Main: "ipcMain.on('updates-check')"
    Main->>Updater: "autoUpdater.checkForUpdates()"
    Updater->>Server: "GET latest.yml"
    
    alt Update Available
        Server-->>Updater: "New version metadata"
        Updater-->>Main: "Event: 'update-available'"
        Main->>IPC: "send('update-status', { status: 'update-available' })"
        IPC-->>Renderer: "Update notification"
        
        opt Auto-download enabled
            Main->>Updater: "autoUpdater.autoDownload = true"
            Updater->>Server: "Download update"
            Updater-->>Main: "Event: 'download-progress'"
            Main->>IPC: "send('update-status', { percent, bytesPerSecond })"
            Updater-->>Main: "Event: 'update-downloaded'"
            Main->>IPC: "send('update-status', { status: 'update-downloaded' })"
            Note over Main: "Update installed on restart"
        end
    else No Update
        Server-->>Updater: "Already on latest"
        Updater-->>Main: "Event: 'update-not-available'"
        Main->>IPC: "send('update-status', { status: 'update-not-available' })"
    end
```

**Configuration** ([main.js:54-56]()):
```javascript
autoUpdater.logger = log; // electron-log
autoUpdater.logger.transports.file.level = 'info';
autoUpdater.autoDownload = false; // Manually controlled
```

**Update Modes:**

1. **Manual Check** (`updates-check`): Checks without auto-downloading
2. **Auto-download** (`updates-check-and-download`): Checks and downloads immediately

**Update Events** ([main.js:406-460]()):
- `checking-for-update`: Initial check started
- `update-available`: New version found
- `update-not-available`: Already on latest
- `download-progress`: Download progress with percentage
- `update-downloaded`: Ready to install on restart
- `error`: Update check/download failed

**Update Logs**: Stored in OS-specific locations via `electron-log`:
- Linux: `~/.config/GDevelop 5/log.log`
- macOS: `~/Library/Logs/GDevelop 5/log.log`
- Windows: `%USERPROFILE%\AppData\Roaming\GDevelop 5\log.log`

Sources: [newIDE/electron-app/app/main.js:50-56](), [newIDE/electron-app/app/main.js:392-460](), [newIDE/electron-app/app/package.json:21]()

## Platform-Specific Features

The Electron application includes platform-specific configurations and features for Windows, macOS, and Linux.

**Platform-Specific Window Configuration**

```mermaid
graph TB
    subgraph "Windows-Specific"
        WinTitle["titleBarStyle: 'hidden'<br/>titleBarOverlay: { color, symbolColor }"]
        WinBounds["setBounds() with scaleFactor<br/>display.scaleFactor adjustment"]
        WinAppId["app.setAppUserModelId('gdevelop.ide')"]
    end
    
    subgraph "macOS-Specific"
        MacTitle["titleBarStyle: 'hidden'<br/>trafficLightPosition: { x: 12, y: 12 }"]
        MacDock["app.dock.hide() in integrated mode"]
        MacNotarize["electron-builder-after-sign.js<br/>@electron/notarize"]
        MacEntitlements["entitlements.mac.inherit.plist<br/>JIT, unsigned memory"]
    end
    
    subgraph "Linux-Specific"
        LinuxPkg["electron-builder targets:<br/>AppImage, deb, rpm"]
        LinuxDesktop["Desktop integration via .desktop files"]
    end
    
    MainJS["main.js initialization"]
    WindowJS["Window.js utilities"]
    BuilderConfig["electron-builder-config.js"]
    
    MainJS --> WinTitle
    MainJS --> MacDock
    MainJS --> WinAppId
    WindowJS --> WinBounds
    BuilderConfig --> MacNotarize
    BuilderConfig --> MacEntitlements
    BuilderConfig --> LinuxPkg
```

### Windows

**Custom Title Bar** ([main.js:102-106]()):
```javascript
titleBarStyle: 'hidden',
titleBarOverlay: {
  color: '#000000',      // Background color
  symbolColor: '#ffffff', // Control buttons color
}
```

The title bar color is updated dynamically via IPC based on the current theme ([Window.js:103-111]()):
```javascript
ipcRenderer.invoke('titlebar-set-overlay-options', {
  color: newColor,
  symbolColor: isLightRgbColor(hexToRGBColor(newColor)) ? '#000000' : '#ffffff',
});
```

**Scale Factor Handling** ([Window.js:136-142]()): Windows requires DPI-aware bounds calculations:
```javascript
const rect = { x, y, width, height };
const display = remote.screen.getDisplayMatching(rect);
scaleFactor = display.scaleFactor;
browserWindow.setBounds({
  x: Math.round(x / scaleFactor),
  y: Math.round(y / scaleFactor),
  // ...
});
```

**App User Model ID** ([main.js:75-77]()): Required for proper notification display:
```javascript
if (process.platform === 'win32') {
  app.setAppUserModelId('gdevelop.ide');
}
```

### macOS

**Window Controls** ([main.js:102-107]()):
```javascript
titleBarStyle: 'hidden',
titleBarOverlay: { color: '#000000', symbolColor: '#ffffff' },
trafficLightPosition: { x: 12, y: 12 }, // Position of red/yellow/green buttons
```

**Dock Integration** ([main.js:90-92]()): Hides dock icon in integrated mode:
```javascript
if (isIntegrated && app.dock) {
  app.dock.hide();
}
```

**Notarization** ([electron-builder-after-sign.js:6-58]()): Required for distribution:
- Uses Apple ID credentials from `.env` file
- Submits app to Apple's notary service
- Staples notarization ticket to the app
- Environment variables: `APPLEID`, `APPLEIDPASS`, `APPLETEAMID`

**Entitlements** ([entitlements.mac.inherit.plist:1-15]()): Allows JIT compilation and unsigned executable memory for V8/WebAssembly:
```xml
<key>com.apple.security.cs.allow-jit</key>
<true/>
<key>com.apple.security.cs.allow-unsigned-executable-memory</key>
<true/>
```

### Linux

**Package Formats**: Configured in `electron-builder-config.js`:
- **AppImage**: Self-contained executable (no installation required)
- **deb**: Debian/Ubuntu package manager
- **rpm**: Red Hat/Fedora package manager

**Desktop Integration**: Includes `.desktop` files for application launcher integration, file associations, and MIME type handling.

Sources: [newIDE/electron-app/app/main.js:75-92](), [newIDE/electron-app/app/main.js:97-107](), [newIDE/app/src/Utils/Window.js:103-142](), [newIDE/electron-app/scripts/electron-builder-after-sign.js:6-58](), [newIDE/electron-app/build/entitlements.mac.inherit.plist:1-15]()

## Dependencies

The Electron application relies on several key dependencies:

| Dependency | Purpose |
|------------|---------|
| `@electron/remote` | Communication between main and renderer processes |
| `electron-updater` | Auto-update functionality |
| `electron-log` | Logging for desktop app |
| `electron-is-dev` | Environment detection |
| `chokidar` | File system watching |
| `discord-rich-presence` | Discord integration |
| `electron-builder` | Building and packaging |

Sources: [newIDE/electron-app/app/package.json:10-28](), [newIDE/electron-app/package.json:22-34]()

The Electron application serves as a robust native wrapper for the GDevelop IDE, providing access to system capabilities while maintaining compatibility with the web version through careful abstraction of platform-specific code.

---

# Page: Main Process and Application Lifecycle

# Main Process and Application Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- newIDE/app/.gitignore
- newIDE/app/package-lock.json
- newIDE/app/package.json
- newIDE/app/public/index.html
- newIDE/app/scripts/make-version-metadata.js
- newIDE/app/src/Utils/Analytics/EventSender.js
- newIDE/app/src/Utils/Window.js
- newIDE/app/src/Version/index.js
- newIDE/app/src/index.js
- newIDE/electron-app/.env.dist
- newIDE/electron-app/app/LocalFileUploader.js
- newIDE/electron-app/app/Utils/UrlLoader.js
- newIDE/electron-app/app/main.js
- newIDE/electron-app/app/package-lock.json
- newIDE/electron-app/app/package.json
- newIDE/electron-app/build/entitlements.mac.inherit.plist
- newIDE/electron-app/package-lock.json
- newIDE/electron-app/package.json
- newIDE/electron-app/scripts/app-build.js
- newIDE/electron-app/scripts/build.js
- newIDE/electron-app/scripts/electron-builder-after-sign.js

</details>



This document covers the Electron main process (`main.js`) and the application initialization sequence, including window creation, IPC handler registration, auto-updater configuration, and external editor loading. For information about IPC communication patterns and channels, see [IPC Communication](#4.2). For build and packaging processes, see [Build Automation](#5.3).

## Overview

The Electron main process is responsible for creating the application window, managing the application lifecycle, setting up IPC communication handlers, and initializing platform-specific features. The entry point is [newIDE/electron-app/app/main.js](), which orchestrates all main process responsibilities.

Key responsibilities:
- **Window Management**: Creating and configuring the main `BrowserWindow` instance
- **IPC Handlers**: Registering handlers for renderer process communication
- **Auto-Updates**: Configuring and managing application updates via `electron-updater`
- **External Editors**: Loading Piskel, JFXR, and Yarn editors in separate windows
- **Protocol Registration**: Setting up custom `gdide://` protocol for HTML module support
- **Application Lifecycle**: Handling `ready`, `window-all-closed`, and other app events

## Application Startup Sequence

```mermaid
sequenceDiagram
    participant OS as "Operating System"
    participant Main as "main.js<br/>(Main Process)"
    participant BW as "BrowserWindow"
    participant Renderer as "index.html + index.js<br/>(Renderer Process)"
    participant LibGD as "libGD.js (WASM)"
    participant App as "LocalApp/BrowserApp"

    OS->>Main: Launch Electron app
    Main->>Main: Parse CLI arguments (parseArgs)
    Main->>Main: app.on('ready')
    Main->>Main: registerGdideProtocol()
    Main->>BW: new BrowserWindow(options)
    Main->>Main: Register IPC handlers (ipcMain.on/handle)
    Main->>Main: Setup auto-updater
    Main->>BW: window.loadURL(index.html)
    BW->>Renderer: Load index.html
    Renderer->>Renderer: ReactDOM.render(<Bootstrapper />)
    Renderer->>Renderer: installAnalyticsEvents()
    Renderer->>LibGD: loadScript('libGD.js')
    LibGD->>LibGD: initializeGDevelopJs()
    LibGD-->>Renderer: global.gd instance
    Renderer->>Renderer: sendProgramOpening()
    alt Electron Environment
        Renderer->>App: import('./LocalApp')
    else Browser Environment
        Renderer->>App: import('./BrowserApp')
    end
    App-->>Renderer: module.create(authentication)
    Renderer->>Renderer: setState({ App })
```

**Sources**: [newIDE/electron-app/app/main.js:1-463](), [newIDE/app/src/index.js:1-172]()

### Initialization Timeline

The application tracks startup performance using `GD_STARTUP_TIMES` array:

| Milestone | Code Location | Description |
|-----------|---------------|-------------|
| `indexHtmlFirstScriptStarted` | [newIDE/app/public/index.html:65]() | First script tag execution |
| `bootstrapperComponentDidMount` | [newIDE/app/src/index.js:79]() | React Bootstrapper mounted |
| `libGDLoadedTime` | [newIDE/app/src/index.js:85]() | libGD.js script loaded |
| `libGD.js initialization done` | [newIDE/app/src/index.js:108]() | WASM module initialized |
| `reactDOMRenderCall` | [newIDE/app/src/index.js:167]() | React rendering started |

**Sources**: [newIDE/app/src/index.js:19-170](), [newIDE/app/public/index.html:64-66]()

## Main Process Architecture

```mermaid
graph TB
    subgraph "main.js Entry Point"
        Main["main.js"]
        Args["parseArgs<br/>(minimist)"]
        AppReady["app.on('ready')"]
    end
    
    subgraph "Core Components"
        BrowserWindow["BrowserWindow<br/>(mainWindow)"]
        IpcMain["ipcMain<br/>Event Handlers"]
        AutoUpdater["autoUpdater<br/>(electron-updater)"]
        Menu["Menu<br/>(buildElectronMenuFromDeclarativeTemplate)"]
    end
    
    subgraph "Service Modules"
        DebugServer["DebuggerServer<br/>(startDebuggerServer)"]
        ServeFolder["ServeFolder<br/>(serveFolder)"]
        FileUploader["LocalFileUploader<br/>(uploadLocalFile)"]
        FileDownloader["LocalFileDownloader<br/>(downloadLocalFile)"]
        PreviewWindow["PreviewWindow<br/>(openPreviewWindow)"]
        ExternalEditor["LocalExternalEditorWindow<br/>(loadExternalEditorWindow)"]
        Watcher["LocalFilesystemWatcher<br/>(setupWatcher)"]
    end
    
    Main --> Args
    Main --> AppReady
    AppReady --> BrowserWindow
    AppReady --> IpcMain
    AppReady --> AutoUpdater
    AppReady --> Menu
    
    IpcMain --> DebugServer
    IpcMain --> ServeFolder
    IpcMain --> FileUploader
    IpcMain --> FileDownloader
    IpcMain --> PreviewWindow
    IpcMain --> ExternalEditor
    IpcMain --> Watcher
```

**Sources**: [newIDE/electron-app/app/main.js:1-463]()

## Window Creation and Configuration

The main window is created in the `app.on('ready')` handler with specific configuration based on the launch mode:

### Window Options

```mermaid
graph LR
    subgraph "BrowserWindow Options"
        Size["width: 800<br/>height: 600"]
        TitleBar["titleBarStyle: 'hidden'<br/>titleBarOverlay"]
        WebPrefs["webPreferences<br/>nodeIntegration: true<br/>contextIsolation: false"]
        Background["backgroundColor: '#000'"]
    end
    
    subgraph "Integrated Mode"
        IntOpts["acceptFirstMouse: true<br/>skipTaskbar: true<br/>frame: false<br/>show: false"]
    end
    
    subgraph "Normal Mode"
        NormalOpts["maximize()<br/>show window"]
    end
    
    Args["args.mode === 'integrated'"]
    
    Args -->|Yes| IntOpts
    Args -->|No| NormalOpts
```

**Configuration code**: [newIDE/electron-app/app/main.js:97-132]()

### Key Window Configuration Details

| Option | Value | Purpose |
|--------|-------|---------|
| `titleBarStyle` | `'hidden'` | Custom titlebar with window controls overlay |
| `titleBarOverlay` | `{ color: '#000000', symbolColor: '#ffffff' }` | Initial overlay colors (updated dynamically) |
| `trafficLightPosition` | `{ x: 12, y: 12 }` | macOS traffic light button position |
| `webSecurity` | `false` | Allow access to local files |
| `nodeIntegration` | `true` | Enable Node.js API in renderer |
| `contextIsolation` | `false` | Disable context isolation (for `@electron/remote`) |
| `enableLargerThanScreen` | `true` | Allow window larger than screen |

**Sources**: [newIDE/electron-app/app/main.js:97-117]()

### Window Lifecycle Events

The main window has several lifecycle event handlers:

```mermaid
stateDiagram-v2
    [*] --> Created: new BrowserWindow()
    Created --> Loading: window.loadURL()
    Loading --> Loaded: index.html loaded
    Loaded --> Ready: DOM ready
    Ready --> Maximized: maximize() (if not integrated)
    Ready --> Hidden: (if integrated mode)
    Maximized --> Closed: window.close()
    Hidden --> Closed: window.close()
    Closed --> [*]: mainWindow = null
```

**Event handlers**:
- `mainWindow.on('closed')`: Dereference window object and stop server [newIDE/electron-app/app/main.js:155-161]()
- `mainWindow.webContents.on('will-navigate')`: Prevent navigation and open external URLs [newIDE/electron-app/app/main.js:170-176]()
- `mainWindow.webContents.setWindowOpenHandler()`: Handle new window requests [newIDE/electron-app/app/main.js:179-183]()

**Sources**: [newIDE/electron-app/app/main.js:155-183]()

## IPC Handler Registration

The main process registers numerous IPC handlers for communication with the renderer process:

### IPC Handlers Overview

```mermaid
graph TB
    subgraph "Renderer Process"
        R["ipcRenderer.invoke()<br/>ipcRenderer.send()"]
    end
    
    subgraph "Main Process IPC Handlers"
        Menu["ipcMain.on('set-main-menu')<br/>Update application menu"]
        Preview["ipcMain.handle('preview-open')<br/>ipcMain.handle('preview-close')"]
        ExtEditors["ipcMain.handle('piskel-load')<br/>ipcMain.handle('jfxr-load')<br/>ipcMain.handle('yarn-load')"]
        FileOps["ipcMain.on('local-file-upload')<br/>ipcMain.handle('local-file-download')"]
        Debugger["ipcMain.on('debugger-start-server')<br/>ipcMain.on('debugger-send-message')"]
        Server["ipcMain.on('serve-folder')<br/>ipcMain.on('stop-server')"]
        Watcher["ipcMain.handle('local-filesystem-watcher-setup')<br/>ipcMain.handle('local-filesystem-watcher-disable')"]
        Updates["ipcMain.on('updates-check')<br/>ipcMain.on('updates-check-and-download')"]
        Titlebar["ipcMain.handle('titlebar-set-overlay-options')<br/>ipcMain.handle('window-maximize-toggle')"]
    end
    
    R --> Menu
    R --> Preview
    R --> ExtEditors
    R --> FileOps
    R --> Debugger
    R --> Server
    R --> Watcher
    R --> Updates
    R --> Titlebar
```

**Sources**: [newIDE/electron-app/app/main.js:163-463]()

### IPC Handler Details

| Handler | Type | Purpose | Line Reference |
|---------|------|---------|----------------|
| `set-main-menu` | `on` | Update application menu from declarative template | [main.js:163-167]() |
| `preview-open` | `handle` | Open preview window with game | [main.js:185-196]() |
| `preview-close` | `handle` | Close specific preview window | [main.js:197-199]() |
| `preview-close-all` | `handle` | Close all preview windows | [main.js:201-203]() |
| `piskel-load` | `handle` | Load Piskel image editor | [main.js:206-213]() |
| `jfxr-load` | `handle` | Load JFXR sound effect generator | [main.js:216-223]() |
| `yarn-load` | `handle` | Load Yarn dialogue editor | [main.js:226-233]() |
| `local-file-upload` | `on` | Upload local file to cloud with progress | [main.js:236-258]() |
| `titlebar-set-overlay-options` | `handle` | Update titlebar overlay colors | [main.js:261-272]() |
| `window-maximize-toggle` | `handle` | Toggle window maximize state | [main.js:275-283]() |
| `local-file-download` | `handle` | Download file to local filesystem | [main.js:286-289]() |
| `local-file-save-from-arraybuffer` | `handle` | Save ArrayBuffer to local file | [main.js:290-299]() |
| `local-filesystem-watcher-setup` | `handle` | Watch folder for file changes | [main.js:302-314]() |
| `local-filesystem-watcher-disable` | `handle` | Stop watching folder | [main.js:315-320]() |
| `serve-folder` | `on` | Start local HTTP server for preview | [main.js:323-332]() |
| `stop-server` | `on` | Stop local HTTP server | [main.js:334-340]() |
| `get-local-network-ip` | `on` | Get local network IP address | [main.js:342-344]() |
| `setup-local-gdjs-development-watcher` | `on` | Watch GDJS runtime for changes | [main.js:347-349]() |
| `close-local-gdjs-development-watcher` | `on` | Stop watching GDJS runtime | [main.js:351-353]() |
| `debugger-start-server` | `on` | Start WebSocket debugger server | [main.js:364-380]() |
| `debugger-send-message` | `on` | Send message to debugger client | [main.js:382-386]() |
| `debugger-close-all-connections` | `on` | Close all debugger connections | [main.js:388-390]() |
| `updates-check-and-download` | `on` | Check and auto-download updates | [main.js:392-398]() |
| `updates-check` | `on` | Check for updates without auto-download | [main.js:400-404]() |

**Sources**: [newIDE/electron-app/app/main.js:163-404]()

## Auto-Updater Configuration

The application uses `electron-updater` for automatic updates:

### Auto-Updater Setup

```mermaid
graph TB
    subgraph "Configuration"
        Logger["autoUpdater.logger = log<br/>(electron-log)"]
        AutoDownload["autoUpdater.autoDownload = false<br/>(default)"]
        LogLevel["logger.transports.file.level = 'info'"]
    end
    
    subgraph "Event Handlers"
        CheckingForUpdate["autoUpdater.on('checking-for-update')"]
        UpdateAvailable["autoUpdater.on('update-available')"]
        UpdateNotAvailable["autoUpdater.on('update-not-available')"]
        Error["autoUpdater.on('error')"]
        DownloadProgress["autoUpdater.on('download-progress')"]
        UpdateDownloaded["autoUpdater.on('update-downloaded')"]
    end
    
    subgraph "Renderer Communication"
        SendStatus["sendUpdateStatus()<br/>mainWindow.webContents.send('update-status')"]
    end
    
    Logger --> CheckingForUpdate
    Logger --> UpdateAvailable
    Logger --> UpdateNotAvailable
    Logger --> Error
    Logger --> DownloadProgress
    Logger --> UpdateDownloaded
    
    CheckingForUpdate --> SendStatus
    UpdateAvailable --> SendStatus
    UpdateNotAvailable --> SendStatus
    Error --> SendStatus
    DownloadProgress --> SendStatus
    UpdateDownloaded --> SendStatus
```

**Sources**: [newIDE/electron-app/app/main.js:54-461]()

### Auto-Updater Event Flow

The auto-updater communicates status to the renderer process via the `update-status` IPC channel:

| Event | Status | Data Sent |
|-------|--------|-----------|
| `checking-for-update` | `'checking-for-update'` | `{ message, status }` |
| `update-available` | `'update-available'` | `{ message, status }` |
| `update-not-available` | `'update-not-available'` | `{ message, status }` |
| `error` | `'error'` | `{ message, status, err }` |
| `download-progress` | `'download-progress'` | `{ message, status, bytesPerSecond, percent, transferred, total }` |
| `update-downloaded` | `'update-downloaded'` | `{ message, status, info }` |

**Sources**: [newIDE/electron-app/app/main.js:406-461]()

### Log File Locations

Auto-updater logs are written to platform-specific locations:

- **Linux**: `~/.config/<app name>/log.log`
- **macOS**: `~/Library/Logs/<app name>/log.log`
- **Windows**: `%USERPROFILE%\AppData\Roaming\<app name>\log.log`

**Sources**: [newIDE/electron-app/app/main.js:50-53]()

## External Editor Loading

The application supports loading three external editors in separate windows:

### External Editor Architecture

```mermaid
graph TB
    subgraph "Renderer Request"
        R["ipcRenderer.invoke('piskel-load')<br/>ipcRenderer.invoke('jfxr-load')<br/>ipcRenderer.invoke('yarn-load')"]
    end
    
    subgraph "Main Process Handler"
        Handler["ipcMain.handle()"]
        LoadExt["loadExternalEditorWindow()"]
    end
    
    subgraph "External Editor Window"
        NewWindow["new BrowserWindow()"]
        LoadIndex["loadURL(indexSubPath)"]
        SetupIPC["Setup IPC for file save"]
    end
    
    R --> Handler
    Handler --> LoadExt
    LoadExt --> NewWindow
    NewWindow --> LoadIndex
    LoadIndex --> SetupIPC
```

**Sources**: [newIDE/electron-app/app/main.js:205-233](), [newIDE/electron-app/app/LocalExternalEditorWindow.js]()

### External Editor Configuration

| Editor | Handler Name | Index Path | Purpose |
|--------|-------------|------------|---------|
| Piskel | `piskel-load` | `piskel/piskel-electron-index.html` | Pixel art image editor |
| JFXR | `jfxr-load` | `jfxr/jfxr-electron-index.html` | Sound effect generator |
| Yarn | `yarn-load` | `yarn/yarn-electron-index.html` | Dialogue tree editor |

Each external editor is loaded via `loadExternalEditorWindow()` which:
1. Creates a new `BrowserWindow` instance
2. Loads the editor's HTML from the specified `indexSubPath`
3. Sets up IPC communication for saving edited files
4. Returns a promise that resolves when the editor completes

**Sources**: [newIDE/electron-app/app/main.js:206-233]()

## Protocol Registration

The application registers a custom `gdide://` protocol to support HTML modules:

### Protocol Registration Flow

```mermaid
graph LR
    subgraph "Before app.ready"
        Privileged["protocol.registerSchemesAsPrivileged()<br/>scheme: 'gdide'"]
    end
    
    subgraph "In app.ready"
        Register["registerGdideProtocol({ isDev })"]
    end
    
    subgraph "Development Mode"
        DevHandler["protocol.registerHttpProtocol()<br/>gdide:// -> http://localhost:3000/"]
    end
    
    subgraph "Production Mode"
        ProdHandler["protocol.registerBufferProtocol()<br/>gdide:// -> file://app/www/"]
    end
    
    Privileged --> Register
    Register -->|isDev=true| DevHandler
    Register -->|isDev=false| ProdHandler
```

**Sources**: [newIDE/electron-app/app/main.js:71](), [newIDE/electron-app/app/Utils/UrlLoader.js:23-53]()

### Protocol Use Cases

The `gdide://` protocol is used for:
- **HTML Modules**: Loading JavaScript modules in Electron (where `file://` protocol doesn't support modules)
- **Development**: Proxies requests to `http://localhost:3000` during development
- **Production**: Loads files from the bundled `app/www` folder

Example usage: `gdide://path/to/module.js`

**Sources**: [newIDE/electron-app/app/Utils/UrlLoader.js:24-49]()

## Application Lifecycle Events

The application handles two primary lifecycle events:

### Event: `window-all-closed`

```javascript
app.on('window-all-closed', function() {
  app.quit();
});
```

Quits the application when all windows are closed. This is the standard behavior for all platforms (including macOS, which typically keeps apps running without windows).

**Sources**: [newIDE/electron-app/app/main.js:80-82]()

### Event: `ready`

The `ready` event is the main initialization point where:
1. CLI arguments are parsed via `parseArgs`
2. `gdide://` protocol is registered
3. Main window is created and configured
4. IPC handlers are registered
5. Auto-updater is configured
6. Application menu is set
7. Discord Rich Presence is initialized

**Sources**: [newIDE/electron-app/app/main.js:86-463]()

## CLI Arguments Parsing

Arguments are parsed using `minimist` and stored in a global variable accessible to the renderer:

| Argument | Type | Purpose |
|----------|------|---------|
| `--dev-tools` | boolean | Open DevTools on window creation |
| `--disable-update-check` | boolean | Skip automatic update checks |
| `--mode=integrated` | string | Run in integrated mode (hidden, frameless) |
| `--width`, `--height` | number | Initial window dimensions |
| `--x`, `--y` | number | Initial window position |
| `_` (positional) | string[] | Files to open (e.g., project files) |

Arguments are exposed to the renderer process via `remote.getGlobal('args')`.

**Sources**: [newIDE/electron-app/app/main.js:64-68](), [newIDE/electron-app/app/main.js:143]()

## Dependencies and Package Configuration

The Electron app has the following key dependencies:

### Production Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `@electron/remote` | ^2.0.8 | Enable remote module for renderer-main communication |
| `archiver` | ^2.1.1 | Create zip archives |
| `axios` | ^0.19.1 | HTTP client for file uploads |
| `chokidar` | 4.0.3 | File system watcher |
| `electron-is-dev` | ^2.0.0 | Detect development mode |
| `electron-log` | ^4.1.1 | Logging for auto-updater |
| `electron-updater` | 4.2.0 | Automatic application updates |
| `live-server` | ^1.2.0 | Local HTTP server for previews |
| `ws` | ^5.1.1 | WebSocket server for debugger |

**Sources**: [newIDE/electron-app/app/package.json:10-29]()

### Application Metadata

```json
{
  "name": "gdevelop",
  "productName": "GDevelop 5",
  "description": "GDevelop 5 IDE - the open-source, cross-platform game engine designed for everyone",
  "version": "5.6.250",
  "main": "main.js"
}
```

**Sources**: [newIDE/electron-app/app/package.json:2-9]()

## Renderer Process Initialization

While this document focuses on the main process, the renderer initialization is closely related:

### Bootstrapper Component Flow

```mermaid
graph TB
    subgraph "index.html Loaded"
        HTML["<div id='root'></div>"]
        Script["Load index.js bundle"]
    end
    
    subgraph "Bootstrapper Component"
        Mount["componentDidMount()"]
        Analytics["installAnalyticsEvents()"]
        LoadLibGD["loadScript('libGD.js')"]
        InitGD["initializeGDevelopJs()"]
        CheckElectron["electron ? LocalApp : BrowserApp"]
        RenderApp["setState({ App })"]
    end
    
    HTML --> Script
    Script --> Mount
    Mount --> Analytics
    Analytics --> LoadLibGD
    LoadLibGD --> InitGD
    InitGD --> CheckElectron
    CheckElectron --> RenderApp
```

**Sources**: [newIDE/app/src/index.js:70-163]()

### WASM Loading Configuration

The libGD.js WASM module is loaded with cache-busting to ensure the latest version:

```javascript
initializeGDevelopJs({
  locateFile: (path: string, prefix: string) => {
    return path + `?cache-buster=${VersionMetadata.versionWithHash}`;
  },
})
```

This overrides Emscripten's default behavior to ensure the correct `.wasm` file is loaded, especially important on Electron where the `prefix` might point to the incorrect location inside the `app.asar` archive.

**Sources**: [newIDE/app/src/index.js:94-104]()

## Platform-Specific Configuration

### Windows

- Sets application user model ID: `gdevelop.ide` [newIDE/electron-app/app/main.js:75-77]()
- Uses scale factor for `setBounds()` calls
- Title bar overlay with custom colors

### macOS

- Hides dock icon in integrated mode [newIDE/electron-app/app/main.js:90-92]()
- Custom traffic light position: `{ x: 12, y: 12 }` [newIDE/electron-app/app/main.js:107]()
- Notarization required for distribution (see [electron-builder-after-sign.js]())

### Linux

- Standard window configuration
- No platform-specific adjustments in main process

**Sources**: [newIDE/electron-app/app/main.js:75-132]()

---

# Page: IPC Communication

# IPC Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- newIDE/app/.gitignore
- newIDE/app/package-lock.json
- newIDE/app/package.json
- newIDE/app/public/index.html
- newIDE/app/scripts/make-version-metadata.js
- newIDE/app/src/Utils/Analytics/EventSender.js
- newIDE/app/src/Utils/Window.js
- newIDE/app/src/Version/index.js
- newIDE/app/src/index.js
- newIDE/electron-app/.env.dist
- newIDE/electron-app/app/LocalFileUploader.js
- newIDE/electron-app/app/Utils/UrlLoader.js
- newIDE/electron-app/app/main.js
- newIDE/electron-app/app/package-lock.json
- newIDE/electron-app/app/package.json
- newIDE/electron-app/build/entitlements.mac.inherit.plist
- newIDE/electron-app/package-lock.json
- newIDE/electron-app/package.json
- newIDE/electron-app/scripts/app-build.js
- newIDE/electron-app/scripts/build.js
- newIDE/electron-app/scripts/electron-builder-after-sign.js

</details>



This document describes the Inter-Process Communication (IPC) system used in GDevelop's Electron application to enable communication between the main process and the renderer process. The main process runs Node.js code with full system access, while the renderer process runs the React-based IDE in a Chromium browser window. IPC bridges these two isolated processes to provide native OS functionality to the web-based editor.

For information about the overall Electron application structure and lifecycle, see [Main Process and Application Lifecycle](#4.1). For analytics event tracking that also uses some IPC patterns, see [Analytics System](#4.3).

---

## IPC Architecture Overview

The IPC system follows Electron's standard architecture where the main process acts as a server and the renderer process acts as a client. Communication flows bidirectionally using two distinct patterns:

1. **Request-Response Pattern** (`ipcMain.handle` / `ipcRenderer.invoke`) - Modern async/await pattern where renderer requests data or actions from main and awaits a response
2. **Event Pattern** (`ipcMain.on` / `ipcRenderer.send`) - One-way message passing where renderer sends events to main, and main sends events to renderer

```mermaid
graph TB
    subgraph "Renderer Process (React/Browser)"
        IPC_Renderer["ipcRenderer<br/>(electron.ipcRenderer)"]
        Window_Utils["Window.js<br/>Utility functions"]
        React_Components["React Components<br/>MainFrame, PreviewLauncher, etc."]
    end
    
    subgraph "Main Process (Node.js)"
        IPC_Main["ipcMain<br/>(electron.ipcMain)"]
        MainJS["main.js<br/>Application entry point"]
        Services["Services<br/>DebuggerServer, ServeFolder,<br/>LocalFileUploader, etc."]
    end
    
    React_Components -->|"invoke() / send()"| IPC_Renderer
    Window_Utils -->|"invoke()"| IPC_Renderer
    IPC_Renderer <-->|"IPC Bridge"| IPC_Main
    IPC_Main -->|"handle() / on()"| MainJS
    MainJS -->|"webContents.send()"| IPC_Main
    MainJS --> Services
    
    style IPC_Renderer fill:#e1f5ff
    style IPC_Main fill:#e1f5ff
```

**Sources**: [newIDE/electron-app/app/main.js:1-464](), [newIDE/app/src/Utils/Window.js:1-416]()

---

## Request-Response IPC Channels

These channels use the modern `ipcMain.handle` / `ipcRenderer.invoke` pattern, which returns promises and supports async/await. The renderer process invokes these handlers and waits for a response.

### Window Management Channels

| Channel Name | Parameters | Return Value | Purpose |
|--------------|-----------|--------------|---------|
| `titlebar-set-overlay-options` | `overlayOptions: { color, symbolColor }` | `void` | Updates titlebar color for Windows window controls |
| `window-maximize-toggle` | none | `void` | Toggles window between maximized and normal state |

The titlebar overlay is used on Windows to customize the color of the native window controls. The implementation checks if the window is maximized and toggles the state accordingly.

**Sources**: [newIDE/electron-app/app/main.js:261-283](), [newIDE/app/src/Utils/Window.js:103-111](), [newIDE/app/src/Utils/Window.js:410-414]()

### Preview Window Management

| Channel Name | Parameters | Return Value | Purpose |
|--------------|-----------|--------------|---------|
| `preview-open` | `{ previewBrowserWindowOptions, previewGameIndexHtmlPath, alwaysOnTop, hideMenuBar, numberOfWindows, captureOptions }` | `{ id, url }` | Opens a new preview window for game testing |
| `preview-close` | `{ windowId }` | `void` | Closes a specific preview window by ID |
| `preview-close-all` | none | `void` | Closes all open preview windows |

Preview windows are separate BrowserWindow instances that display the exported game for testing. They support features like always-on-top mode, custom window options, and screen capture.

**Sources**: [newIDE/electron-app/app/main.js:185-203](), [newIDE/electron-app/app/PreviewWindow.js:1-200]()

### External Editor Loading

| Channel Name | Parameters | Return Value | Purpose |
|--------------|-----------|--------------|---------|
| `piskel-load` | `externalEditorInput` | `Promise<output>` | Opens Piskel sprite editor in separate window |
| `jfxr-load` | `externalEditorInput` | `Promise<output>` | Opens JFXR sound effect generator in separate window |
| `yarn-load` | `externalEditorInput` | `Promise<output>` | Opens Yarn dialogue tree editor in separate window |

These channels open external editors in separate BrowserWindow instances. Each editor communicates back to the IDE through the window opener mechanism, passing edited resources back to the main IDE window.

**Sources**: [newIDE/electron-app/app/main.js:205-233](), [newIDE/electron-app/app/LocalExternalEditorWindow.js:1-100]()

### File System Operations

| Channel Name | Parameters | Return Value | Purpose |
|--------------|-----------|--------------|---------|
| `local-file-download` | `url: string, outputPath: string` | `Promise<void>` | Downloads a file from URL to local path |
| `local-file-save-from-arraybuffer` | `arrayBuffer: ArrayBuffer, outputPath: string` | `Promise<void>` | Saves an ArrayBuffer to local file system |
| `local-filesystem-watcher-setup` | `folderPath: string, options: object` | `subscriptionId: string` | Watches a folder for file changes |
| `local-filesystem-watcher-disable` | `subscriptionId: string` | `void` | Stops watching a folder |

The file system watcher uses `chokidar` library to detect changes to project files. When a file changes, the main process sends a `project-file-changed` event to the renderer.

**Sources**: [newIDE/electron-app/app/main.js:286-320](), [newIDE/electron-app/app/LocalFileDownloader.js:1-50](), [newIDE/electron-app/app/LocalFilesystemWatcher.js:1-80]()

---

## Event-Based IPC Channels

These channels use the older `ipcMain.on` / `ipcRenderer.send` pattern for one-way communication. Some of these send responses back through separate event channels.

### Main Menu Communication

```mermaid
sequenceDiagram
    participant R as Renderer Process
    participant M as Main Process
    participant Menu as Electron Menu
    
    R->>M: send('set-main-menu', menuTemplate)
    M->>M: buildElectronMenuFromDeclarativeTemplate()
    M->>Menu: Menu.setApplicationMenu()
    Note over M,Menu: Menu is now active with<br/>click handlers bound
```

The `set-main-menu` channel receives a declarative menu template from the renderer and converts it to an Electron Menu. Menu items can trigger actions in both the main and renderer processes.

**Sources**: [newIDE/electron-app/app/main.js:163-167](), [newIDE/electron-app/app/MainMenu.js:1-150]()

### File Upload with Progress

```mermaid
sequenceDiagram
    participant R as Renderer Process
    participant M as Main Process
    participant U as LocalFileUploader
    participant S as Remote Server
    
    R->>M: send('local-file-upload', localFilePath, uploadOptions)
    M->>U: uploadLocalFile()
    loop Upload Progress
        U->>M: onProgress(current, max)
        M->>R: send('local-file-upload-progress', current, max)
    end
    U->>S: PUT request with file data
    S-->>U: Success
    U-->>M: Promise resolved
    M->>R: send('local-file-upload-done', null)
```

File uploads use a streaming approach with progress callbacks. The main process reads the file as a stream and monitors upload progress, sending periodic updates to the renderer.

**Sources**: [newIDE/electron-app/app/main.js:236-258](), [newIDE/electron-app/app/LocalFileUploader.js:1-56]()

### Local Development Server

| Channel | Direction | Parameters | Response Channel | Purpose |
|---------|-----------|------------|------------------|---------|
| `serve-folder` | Renderer → Main | `{ path, port }` | `serve-folder-done` | Starts HTTP server for preview |
| `stop-server` | Renderer → Main | none | `stop-server-done` | Stops HTTP server |
| `get-local-network-ip` | Renderer → Main | none | `local-network-ip` | Gets local IP for WiFi preview |

The local server uses `live-server` to serve the game preview folder over HTTP. This allows testing games in browsers and on mobile devices connected to the same network.

**Sources**: [newIDE/electron-app/app/main.js:323-344](), [newIDE/electron-app/app/ServeFolder.js:1-80]()

### Debugger Server Communication

```mermaid
graph LR
    subgraph "Renderer Process"
        IDE["IDE UI"]
    end
    
    subgraph "Main Process"
        DebuggerServer["DebuggerServer<br/>(WebSocket)"]
    end
    
    subgraph "Game Preview"
        RuntimeDebugger["gdjs RuntimeDebugger"]
    end
    
    IDE -->|"send('debugger-start-server')"| DebuggerServer
    DebuggerServer -->|"send('debugger-start-server-done')"| IDE
    RuntimeDebugger <-->|"WebSocket Connection"| DebuggerServer
    DebuggerServer -->|"send('debugger-message-received')"| IDE
    DebuggerServer -->|"send('debugger-connection-opened')"| IDE
    DebuggerServer -->|"send('debugger-connection-closed')"| IDE
    IDE -->|"send('debugger-send-message')"| DebuggerServer
    DebuggerServer -->|"send('debugger-send-message-done')"| IDE
```

The debugger server creates a WebSocket server in the main process that allows the IDE to communicate with running game previews for debugging purposes. Multiple game instances can connect simultaneously.

| Channel | Direction | Purpose |
|---------|-----------|---------|
| `debugger-start-server` | Renderer → Main | Starts WebSocket server for debugging |
| `debugger-start-server-done` | Main → Renderer | Returns server address when started |
| `debugger-send-message` | Renderer → Main | Sends message to game preview |
| `debugger-send-message-done` | Main → Renderer | Confirms message sent |
| `debugger-message-received` | Main → Renderer | Receives message from game preview |
| `debugger-connection-opened` | Main → Renderer | Notifies when game connects |
| `debugger-connection-closed` | Main → Renderer | Notifies when game disconnects |
| `debugger-connection-errored` | Main → Renderer | Notifies of connection errors |
| `debugger-close-all-connections` | Renderer → Main | Closes all debugger connections |

**Sources**: [newIDE/electron-app/app/main.js:364-390](), [newIDE/electron-app/app/DebuggerServer.js:1-150]()

### GDJS Development Watcher

| Channel | Direction | Purpose |
|---------|-----------|---------|
| `setup-local-gdjs-development-watcher` | Renderer → Main | Starts watching GDJS runtime for changes |
| `close-local-gdjs-development-watcher` | Renderer → Main | Stops watching GDJS runtime |
| `local-gdjs-development-watcher-runtime-updated` | Main → Renderer | Notifies when GDJS runtime is rebuilt |

This watcher is used during development to automatically reload the game engine when the GDJS runtime is recompiled. It uses `chokidar` to watch for file changes in the GDJS build output.

**Sources**: [newIDE/electron-app/app/main.js:347-361](), [newIDE/electron-app/app/LocalGDJSDevelopmentWatcher.js:1-100]()

### Auto-Update System

| Channel | Direction | Purpose |
|---------|-----------|---------|
| `updates-check-and-download` | Renderer → Main | Checks for updates and downloads if available |
| `updates-check` | Renderer → Main | Checks for updates without auto-download |
| `update-status` | Main → Renderer | Sends update status notifications |

The auto-update system uses `electron-updater` to check for application updates. Status events are sent to the renderer to display update progress in the UI.

Update status messages include:
- `checking-for-update` - Starting update check
- `update-available` - New version found
- `update-not-available` - No new version
- `download-progress` - Download progress (percent, bytes)
- `update-downloaded` - Download complete
- `error` - Update error

**Sources**: [newIDE/electron-app/app/main.js:392-461]()

---

## IPC Communication Patterns

### Pattern 1: Request-Response (Modern)

Used for operations that need to return a value or confirm completion:

```javascript
// Renderer side (Window.js or component)
const result = await ipcRenderer.invoke('channel-name', arg1, arg2);

// Main side (main.js)
ipcMain.handle('channel-name', async (event, arg1, arg2) => {
  // Perform operation
  return result;
});
```

**Sources**: [newIDE/electron-app/app/main.js:185-299](), [newIDE/app/src/Utils/Window.js:103-414]()

### Pattern 2: Event with Callback (Legacy)

Used for operations that need progress updates or multiple responses:

```javascript
// Renderer side
ipcRenderer.send('operation-start', params);
ipcRenderer.on('operation-progress', (event, progress) => {
  // Update UI with progress
});
ipcRenderer.on('operation-done', (event, result) => {
  // Handle completion
});

// Main side
ipcMain.on('operation-start', (event, params) => {
  performOperation(params, (progress) => {
    event.sender.send('operation-progress', progress);
  }).then(() => {
    event.sender.send('operation-done', result);
  });
});
```

**Sources**: [newIDE/electron-app/app/main.js:236-258](), [newIDE/electron-app/app/main.js:323-344]()

### Pattern 3: Bidirectional Event Stream

Used for persistent connections like the debugger where messages flow in both directions:

```javascript
// Renderer initiates connection
ipcRenderer.send('debugger-start-server', options);

// Main confirms and begins sending events
ipcMain.on('debugger-start-server', (event, options) => {
  startDebuggerServer({
    onMessage: (msg) => event.sender.send('debugger-message-received', msg),
    onConnectionOpen: (id) => event.sender.send('debugger-connection-opened', id),
    // ... other callbacks
  });
});

// Renderer can send messages back
ipcRenderer.send('debugger-send-message', message);
```

**Sources**: [newIDE/electron-app/app/main.js:364-390]()

---

## Security Considerations

GDevelop's Electron application uses `nodeIntegration: true` and `contextIsolation: false`, which gives the renderer process full access to Node.js APIs and IPC channels. This is considered less secure than the modern isolated context approach, but is acceptable for a desktop application that doesn't load untrusted remote content.

```javascript
// Window configuration in main.js
webPreferences: {
  webSecurity: false, // Allow access to local files
  nodeIntegration: true,
  contextIsolation: false,
}
```

The application prevents navigation to external URLs and opens them in the default browser instead, limiting the attack surface:

```javascript
mainWindow.webContents.on('will-navigate', (e, url) => {
  if (url !== mainWindow.webContents.getURL()) {
    e.preventDefault();
    electron.shell.openExternal(url);
  }
});
```

**Sources**: [newIDE/electron-app/app/main.js:108-183]()

---

## IPC Channel Catalog

### Complete Channel Reference Table

| Channel Name | Pattern | Direction | Used For |
|--------------|---------|-----------|----------|
| `set-main-menu` | Event | R→M | Setting application menu |
| `preview-open` | Request-Response | R→M | Opening preview windows |
| `preview-close` | Request-Response | R→M | Closing preview windows |
| `preview-close-all` | Request-Response | R→M | Closing all previews |
| `piskel-load` | Request-Response | R→M | Loading Piskel editor |
| `jfxr-load` | Request-Response | R→M | Loading JFXR editor |
| `yarn-load` | Request-Response | R→M | Loading Yarn editor |
| `local-file-upload` | Event | R→M | Uploading files |
| `local-file-upload-progress` | Event | M→R | Upload progress updates |
| `local-file-upload-done` | Event | M→R | Upload completion |
| `titlebar-set-overlay-options` | Request-Response | R→M | Setting titlebar colors |
| `window-maximize-toggle` | Request-Response | R→M | Toggling window maximize |
| `local-file-download` | Request-Response | R→M | Downloading files |
| `local-file-save-from-arraybuffer` | Request-Response | R→M | Saving files from memory |
| `local-filesystem-watcher-setup` | Request-Response | R→M | Starting file watcher |
| `local-filesystem-watcher-disable` | Request-Response | R→M | Stopping file watcher |
| `project-file-changed` | Event | M→R | File change notifications |
| `serve-folder` | Event | R→M | Starting preview server |
| `serve-folder-done` | Event | M→R | Server started confirmation |
| `stop-server` | Event | R→M | Stopping preview server |
| `stop-server-done` | Event | M→R | Server stopped confirmation |
| `get-local-network-ip` | Event | R→M | Requesting local IP |
| `local-network-ip` | Event | M→R | Local IP response |
| `setup-local-gdjs-development-watcher` | Event | R→M | Starting GDJS watcher |
| `close-local-gdjs-development-watcher` | Event | R→M | Stopping GDJS watcher |
| `local-gdjs-development-watcher-runtime-updated` | Event | M→R | GDJS runtime updated |
| `debugger-start-server` | Event | R→M | Starting debugger server |
| `debugger-start-server-done` | Event | M→R | Debugger server started |
| `debugger-send-message` | Event | R→M | Sending debugger message |
| `debugger-send-message-done` | Event | M→R | Debugger message sent |
| `debugger-message-received` | Event | M→R | Debugger message from game |
| `debugger-connection-opened` | Event | M→R | Game connected to debugger |
| `debugger-connection-closed` | Event | M→R | Game disconnected from debugger |
| `debugger-connection-errored` | Event | M→R | Debugger connection error |
| `debugger-error-received` | Event | M→R | Debugger error |
| `debugger-close-all-connections` | Event | R→M | Closing debugger connections |
| `updates-check-and-download` | Event | R→M | Checking for updates (auto-download) |
| `updates-check` | Event | R→M | Checking for updates (manual) |
| `update-status` | Event | M→R | Update status notifications |

**Note**: R→M = Renderer to Main, M→R = Main to Renderer

**Sources**: [newIDE/electron-app/app/main.js:1-464]()

---

## Remote Module Usage

In addition to IPC, GDevelop uses the `@electron/remote` module to access main process modules directly from the renderer. This is being phased out in favor of IPC but is still used in several places:

```javascript
const remote = require('@electron/remote');
const browserWindow = remote.getCurrentWindow();
const dialog = remote.dialog;
const shell = electron.shell;
```

Common remote usage patterns:
- `remote.getCurrentWindow()` - Access current BrowserWindow instance
- `remote.dialog` - Show native dialogs
- `remote.getGlobal('args')` - Access command-line arguments
- `remote.require()` - Require main process modules

The `@electron/remote` module is initialized in the main process for each window:

```javascript
require('@electron/remote/main').initialize();
require('@electron/remote/main').enable(mainWindow.webContents);
```

**Sources**: [newIDE/electron-app/app/main.js:46](), [newIDE/electron-app/app/main.js:135](), [newIDE/app/src/Utils/Window.js:8-12]()

---

# Page: Analytics System

# Analytics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- newIDE/app/.gitignore
- newIDE/app/package-lock.json
- newIDE/app/package.json
- newIDE/app/public/index.html
- newIDE/app/scripts/make-version-metadata.js
- newIDE/app/src/Utils/Analytics/EventSender.js
- newIDE/app/src/Utils/Window.js
- newIDE/app/src/Version/index.js
- newIDE/app/src/index.js
- newIDE/electron-app/.env.dist
- newIDE/electron-app/app/LocalFileUploader.js
- newIDE/electron-app/app/Utils/UrlLoader.js
- newIDE/electron-app/app/main.js
- newIDE/electron-app/app/package-lock.json
- newIDE/electron-app/app/package.json
- newIDE/electron-app/build/entitlements.mac.inherit.plist
- newIDE/electron-app/package-lock.json
- newIDE/electron-app/package.json
- newIDE/electron-app/scripts/app-build.js
- newIDE/electron-app/scripts/build.js
- newIDE/electron-app/scripts/electron-builder-after-sign.js

</details>



## Purpose and Scope

This document describes the analytics event tracking system used in GDevelop to collect usage statistics and understand user behavior. The system integrates two analytics services (PostHog and a custom GDevelop Editor Analytics module) and provides functions for tracking specific user actions throughout the IDE.

For information about user authentication and profile management, see [Authentication and User Profiles](#6.1). For information about IPC communication in the Electron app, see [IPC Communication](#4.2).

---

## Architecture Overview

The analytics system consists of two parallel tracking services that receive the same events and user identification data. Both services are initialized during application startup and are disabled in development mode.

### Analytics Service Initialization Flow

```mermaid
sequenceDiagram
    participant B as Bootstrapper
    participant E as EventSender
    participant P as PostHog
    participant G as GDevelop Editor Analytics

    B->>E: installAnalyticsEvents()
    E->>P: posthog.init(apiKey, config)
    P-->>E: posthogLoaded = true
    E->>G: ensureGDevelopEditorAnalyticsReady()
    G->>G: Import from remote URL
    G->>G: initialize(config)
    G-->>E: gdevelopEditorAnalytics ready
    
    Note over B,G: After libGD.js loads
    B->>E: sendProgramOpening()
    E->>P: posthog.capture(event)
    E->>G: gdevelopEditorAnalytics.trackEvent(event)
```

**Sources:** [newIDE/app/src/index.js:78-111](), [newIDE/app/src/Utils/Analytics/EventSender.js:156-173](), [newIDE/app/src/Utils/Analytics/EventSender.js:43-84]()

---

## Core Components

### PostHog Client

PostHog is the primary analytics service used by GDevelop. It is initialized with autocapture disabled to ensure only explicitly tracked events are sent.

| Configuration | Value |
|--------------|-------|
| API Key | `phc_yjTVz4BMHUOhCLBhVImjk3Jn1AjMCg808bxENY228qu` |
| Host | `https://app.posthog.com` |
| Autocapture | `false` |
| Initialization | `installAnalyticsEvents()` at app startup |

The `posthogLoaded` flag tracks readiness state, preventing events from being sent before initialization completes.

**Sources:** [newIDE/app/src/Utils/Analytics/EventSender.js:166-172](), [newIDE/app/src/Utils/Analytics/EventSender.js:25-29]()

### GDevelop Editor Analytics Module

A custom analytics module loaded from a remote script that runs in parallel with PostHog. It is initialized asynchronously and retries on failure.

```mermaid
graph TB
    subgraph "GDevelop Editor Analytics Lifecycle"
        Start["ensureGDevelop<br/>EditorAnalyticsReady()"]
        Check{Already loaded?}
        Loading{Being loaded?}
        Load["Import from<br/>resources.gdevelop.io/a/gea.js"]
        Init["module.initialize()"]
        Ready["gdevelopEditorAnalytics<br/>ready"]
        Error["Log error,<br/>retry later"]
        
        Start --> Check
        Check -->|Yes| Ready
        Check -->|No| Loading
        Loading -->|Yes| Wait["Wait for promise"]
        Loading -->|No| Load
        Load -->|Success| Init
        Init --> Ready
        Load -->|Failure| Error
        Error --> Start
    end
```

**Sources:** [newIDE/app/src/Utils/Analytics/EventSender.js:33-84]()

### EventSender Module Functions

The `EventSender` module provides a comprehensive set of functions for tracking specific user actions:

| Category | Functions | Purpose |
|----------|-----------|---------|
| **Initialization** | `installAnalyticsEvents()` | Initialize analytics services |
| **User Identity** | `identifyUserForAnalytics()`<br/>`aliasUserForAnalyticsAfterSignUp()`<br/>`onUserLogoutForAnalytics()` | Manage user identification and aliasing |
| **App Events** | `sendProgramOpening()` | Track application launches |
| **Export** | `sendExportLaunched()` | Track game exports |
| **Project Creation** | `sendNewGameCreated()` | Track new project creation with template info |
| **Assets** | `sendAssetPackOpened()`<br/>`sendAssetPackBuyClicked()`<br/>`sendAssetAddedToProject()` | Track asset store interactions |
| **Extensions** | `sendExtensionDetailsOpened()`<br/>`sendExtensionAddedToProject()` | Track extension usage |
| **Tutorials** | `sendInAppTutorialStarted()`<br/>`sendInAppTutorialExited()` | Track in-app tutorial engagement |
| **Subscription** | `sendSubscriptionDialogShown()`<br/>`sendSubscriptionCheckDialogShown()` | Track subscription-related events |
| **Errors** | `sendErrorMessage()` | Track error occurrences |

**Sources:** [newIDE/app/src/Utils/Analytics/EventSender.js:292-665]()

---

## Event Recording Flow

Events flow through a retry mechanism to ensure delivery even if analytics services are not yet ready. Each event is enriched with metadata about the app context before being sent.

```mermaid
graph TD
    subgraph "Event Recording Process"
        Call["send*() function called"]
        DevCheck{isDev?}
        Record["recordEvent(name, metadata)"]
        ReadyCheck{PostHog ready<br/>AND user identified?}
        Enrich["Add metadata:<br/>- appVersion<br/>- appKind<br/>- isInAppTutorialRunning<br/>- serviceWorkerSupported"]
        PostHog["posthog.capture()"]
        GEA["gdevelopEditorAnalytics<br/>.trackEvent()"]
        Retry["setTimeout(2000ms)<br/>retry recordEvent()"]
        
        Call --> DevCheck
        DevCheck -->|Yes| LogOnly["Log only<br/>(no actual send)"]
        DevCheck -->|No| Record
        Record --> ReadyCheck
        ReadyCheck -->|No| Retry
        Retry --> Record
        ReadyCheck -->|Yes| Enrich
        Enrich --> PostHog
        Enrich --> GEA
    end
```

**Sources:** [newIDE/app/src/Utils/Analytics/EventSender.js:108-151]()

### Event Metadata Enrichment

All events are automatically enriched with contextual metadata:

```javascript
// Metadata added to every event
{
  isInAppTutorialRunning: currentlyRunningInAppTutorial,
  isInDesktopApp: isElectronApp,
  isInWebApp: !isElectronApp,
  appKind: 'desktop-app' | 'mobile-app' | 'web-app',
  appVersion: getIDEVersion(),
  appVersionWithHash: getIDEVersionWithHash(),
  serviceWorkerSupported: isServiceWorkerSupported(),
}
```

**Sources:** [newIDE/app/src/Utils/Analytics/EventSender.js:128-142]()

---

## User Identification

User identification links events to specific users while supporting both authenticated and anonymous sessions. The system uses a dual-identifier approach with aliasing support.

### Identification Strategy

```mermaid
graph LR
    subgraph "User Identity Management"
        Anonymous["Anonymous User"]
        UUID["getUserUUID()"]
        Identified["User Identified"]
        
        Login["User Logs In"]
        FirebaseUID["Firebase User ID"]
        Alias["posthog.alias()<br/>Link UUID to Firebase ID"]
        
        Logout["User Logs Out"]
        Reset["resetUserUUID()<br/>posthog.reset()"]
        
        Anonymous --> UUID
        UUID --> Identified
        Identified --> Login
        Login --> FirebaseUID
        FirebaseUID --> Alias
        
        Login --> Logout
        Logout --> Reset
        Reset --> Anonymous
    end
```

**Sources:** [newIDE/app/src/Utils/Analytics/EventSender.js:181-289]()

### identifyUserForAnalytics()

This function must be called whenever user data is fetched, including when the user is not logged in. It identifies the user and updates their properties, but only sends updates when properties change to avoid redundant API calls.

**User Properties Tracked:**

| Property | Source | Purpose |
|----------|--------|---------|
| `providerId` | Firebase auth | Authentication provider |
| `email` | Firebase auth | User email |
| `uuid` | Local storage | Anonymous identifier |
| `version`<br/>`versionWithHash` | Version metadata | App version tracking |
| `appLanguage` | User preferences | UI language |
| `browserLanguage` | Navigator API | System language |
| `programOpeningCount` | Local stats | Usage frequency |
| `themeName` | User preferences | UI theme |
| `usedDesktopApp`<br/>`usedWebApp` | Platform detection | Platform usage |
| `gdevelopUsage`<br/>`teamOrCompanySize`<br/>`companyName` | User profile | User demographics |

**Sources:** [newIDE/app/src/Utils/Analytics/EventSender.js:181-250]()

### Aliasing on Sign-Up

When a user signs up, their anonymous UUID must be linked to their new Firebase user ID. This is done only once per sign-up using PostHog's alias feature.

```javascript
// Called on signup to link identities
aliasUserForAnalyticsAfterSignUp(firebaseUser) {
  posthog.alias(firebaseUser.uid, getUserUUID());
}
```

This creates a mapping in PostHog so that all events sent before signup are associated with the user's account.

**Sources:** [newIDE/app/src/Utils/Analytics/EventSender.js:257-278]()

---

## Privacy and Development Mode

### Development Mode Behavior

In development mode (`isDev = true`), analytics is completely disabled to prevent development activity from polluting production data:

```javascript
if (isDev) {
  // Uncomment to inspect analytics in development.
  // console.log(`Should have sent analytics event "${name}"`, metadata);
  return;
}
```

**Sources:** [newIDE/app/src/Utils/Analytics/EventSender.js:109-113](), [newIDE/app/src/Utils/Analytics/EventSender.js:157-160]()

### Privacy Controls

| Feature | Setting | Purpose |
|---------|---------|---------|
| Autocapture | Disabled | Only manually tracked events are sent |
| Development tracking | Disabled | No events sent during development |
| Event specificity | High | Each event is explicitly defined and sent |
| PII collection | Minimal | Only email and profile data explicitly provided by user |

**Sources:** [newIDE/app/src/Utils/Analytics/EventSender.js:171]()

---

## Event Throttling

Some events are throttled to prevent excessive API calls. The `makeCanSendEvent()` function creates throttling logic based on a minimum time interval.

```mermaid
graph TD
    subgraph "Event Throttling Mechanism"
        Call["Event function called"]
        Check["canSend<br/>EventType(eventName)"]
        LastTime{Time since<br/>last event < minimum?}
        Update["Update last sent<br/>timestamp"]
        Send["Send event"]
        Skip["Skip event"]
        
        Call --> Check
        Check --> LastTime
        LastTime -->|Yes| Skip
        LastTime -->|No| Update
        Update --> Send
    end
```

**Example Usage:**

```javascript
// Only send external editor opened events once per hour
const canSendExternalEditorOpened = makeCanSendEvent({
  minimumTimeBetweenEvents: 1000 * 60 * 60, // 1 hour
});

export const sendExternalEditorOpened = (editorName: string) => {
  if (!canSendExternalEditorOpened(editorName)) {
    return;
  }
  recordEvent('open_external_editor', { editorName });
};
```

**Sources:** [newIDE/app/src/Utils/Analytics/EventSender.js:89-102](), [newIDE/app/src/Utils/Analytics/EventSender.js:619-629]()

---

## Integration Points

### Application Startup

```mermaid
sequenceDiagram
    participant Index as index.js
    participant Bootstrap as Bootstrapper
    participant ES as EventSender
    participant Storage as LocalStorage
    
    Index->>Bootstrap: Render component
    Bootstrap->>ES: installAnalyticsEvents()
    Note over ES: Initialize PostHog & GEA
    Bootstrap->>Bootstrap: Load libGD.js
    Bootstrap->>Storage: incrementProgramOpeningCount()
    Bootstrap->>ES: sendProgramOpening()
```

**Sources:** [newIDE/app/src/index.js:78](), [newIDE/app/src/index.js:111]()

### User Authentication Flow

When a user authenticates, the analytics system must be notified to update the user identification:

```javascript
// Called after user data is fetched
identifyUserForAnalytics(authenticatedUser);

// Called on signup
aliasUserForAnalyticsAfterSignUp(firebaseUser);

// Called on logout
onUserLogoutForAnalytics();
```

**Sources:** [newIDE/app/src/Utils/Analytics/EventSender.js:181-289]()

---

## Local Statistics

The analytics system also maintains local statistics that are sent as user properties:

| Statistic | Storage | Purpose |
|-----------|---------|---------|
| Program Opening Count | `LocalStats.js` | Track app launches |
| User UUID | `UserUUID.js` | Anonymous identifier |

These are managed through helper modules:
- `getProgramOpeningCount()` / `incrementProgramOpeningCount()`
- `getUserUUID()` / `resetUserUUID()`

**Sources:** [newIDE/app/src/Utils/Analytics/EventSender.js:3](), [newIDE/app/src/Utils/Analytics/EventSender.js:7-9]()

---

## Event Naming Conventions

Events follow consistent naming patterns:

| Pattern | Example | Use Case |
|---------|---------|----------|
| `{action}` | `program_opening`, `signup` | Simple actions |
| `{noun}_{action}` | `export_launched`, `tutorial_opened` | Object-specific actions |
| `{noun}-{action}` | `asset-opened`, `in-app-tutorial-started` | Kebab-case for compound names |
| `{noun}_{noun}_{action}` | `asset_pack_buy_clicked` | Complex interactions |

**Sources:** [newIDE/app/src/Utils/Analytics/EventSender.js:292-665]()

---

## Dependencies

The analytics system depends on the following external libraries:

| Library | Version | Purpose |
|---------|---------|---------|
| `posthog-js` | `1.275.2` | Primary analytics service |
| Remote module | Dynamic | GDevelop Editor Analytics |

**Sources:** [newIDE/app/package.json:71]()

---

# Page: Build and Export System

# Build and Export System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .circleci/config.yml
- .clang_complete
- .gitpod.yml
- .travis.yml
- GDJS/GDJS/IDE/Exporter.cpp
- GDJS/GDJS/IDE/Exporter.h
- GDJS/GDJS/IDE/ExporterHelper.cpp
- GDJS/GDJS/IDE/ExporterHelper.h
- GDJS/Runtime/runtimegame.ts
- GDevelop.js/.gitignore
- GDevelop.js/.prettierrc
- GDevelop.js/CMakeLists.txt
- GDevelop.js/Gruntfile.js
- GDevelop.js/ninja/ninja.exe
- GDevelop.js/package-lock.json
- GDevelop.js/package.json
- GDevelop.js/scripts/copy-to-newIDE.js
- GDevelop.js/types/gdlayerscontainer.js
- GDevelop.js/types/gdpreviewexportoptions.js
- appveyor.yml
- newIDE/app/scripts/import-libGD.js
- newIDE/app/src/EditorFunctions/SimplifiedProject/ExtensionSummary.js
- newIDE/app/src/EditorFunctions/SimplifiedProject/SimplifiedProject.js
- newIDE/app/src/EditorFunctions/SimplifiedProject/SimplifiedProject.spec.js
- newIDE/app/src/fixtures/TestExtensions.js
- newIDE/docs/Nightly-Builds-and-continuous-deployment.md
- newIDE/electron-app/electron-builder-config.js

</details>



The Build and Export System in GDevelop is a comprehensive framework that handles the packaging and delivery of games created with the platform. This system encompasses both the build process for GDevelop itself (transforming C++ code to WebAssembly) and the export process for user-created games (packaging them for various platforms like web, desktop, and mobile).

For information about game export options presented in the user interface, see [Game Export](#5.2). For details about the continuous integration pipeline, see [CI/CD Pipeline](#5.1).

## Architecture Overview

The build and export system consists of two main components:

1. **Export System**: Handles packaging user projects into playable games for different platforms
2. **Build System**: Compiles GDevelop's C++ core into WebAssembly for the web-based IDE

### Export System Architecture

```mermaid
flowchart TD
    subgraph "Export System"
        Project["Project Data"] --> ExportOptions["Export Options"]
        ExportOptions --> Exporter["gdjs.Exporter"]
        Exporter --> ExporterHelper["gdjs.ExporterHelper"]
        
        ExporterHelper --> ResourceExport["Export Resources"]
        ExporterHelper --> CodeGeneration["Generate Events Code"]
        ExporterHelper --> ProjectDataExport["Export Project Data"]
        
        ResourceExport --> PlatformExport["Platform-specific Export"]
        CodeGeneration --> PlatformExport
        ProjectDataExport --> PlatformExport
        
        PlatformExport --> HTML5["HTML5 Export"]
        PlatformExport --> Electron["Electron Export"]
        PlatformExport --> Cordova["Cordova Export"]
        PlatformExport --> FBInstant["Facebook Instant Games"]
    end
```

Sources: [GDJS/GDJS/IDE/Exporter.cpp:1-219](), [GDJS/GDJS/IDE/ExporterHelper.cpp:1-2000](), [GDJS/GDJS/IDE/ExporterHelper.h:1-623]()

### Build System Architecture

```mermaid
flowchart TD
    subgraph "Build System"
        CoreCPP["Core C++ Code"] --> Emscripten["Emscripten Compiler"]
        Emscripten --> WebAssembly["WebAssembly (.wasm)"]
        Emscripten --> JavaScript["JavaScript Bindings (.js)"]
        
        Grunt["Grunt Build Script"] --> CMake["CMake Configuration"]
        CMake --> Emscripten
        
        WebAssembly --> LibGD["libGD.js + libGD.wasm"]
        JavaScript --> LibGD
        
        LibGD --> NewIDE["GDevelop IDE"]
    end
```

Sources: [GDevelop.js/Gruntfile.js:1-188](), [GDevelop.js/CMakeLists.txt:1-149](), [newIDE/app/scripts/import-libGD.js:1-155]()

## Export Process

The export process transforms a GDevelop project into a playable game for various platforms. The process is driven by the `gdjs.Exporter` and `gdjs.ExporterHelper` classes.

### Export Options

GDevelop provides two main types of export options:

1. **Preview Export** (`PreviewExportOptions`): Used for quick testing during development
2. **Full Export** (`ExportOptions`): Used for creating final builds for distribution

```mermaid
classDiagram
    class PreviewExportOptions {
        +project: gdProject
        +exportPath: string
        +layoutName: string
        +externalLayoutName: string
        +useWebsocketDebuggerClient()
        +useWindowMessageDebuggerClient()
        +setFullLoadingScreen()
        +setProjectDataOnlyExport()
        +setNativeMobileApp()
        +addScreenshotCapture()
    }
    
    class ExportOptions {
        +project: gdProject
        +exportPath: string
        +target: string
        +setTarget()
        +setFallbackAuthor()
    }
```

Sources: [GDJS/GDJS/IDE/ExporterHelper.h:26-363](), [GDevelop.js/types/gdpreviewexportoptions.js:1-29]()

### Export Flow

The export process follows these steps:

1. **Initialize Export**: Set up export directories and options
2. **Export Resources**: Copy images, sounds, and other assets to the export folder
3. **Include Libraries**: Add required JavaScript runtime libraries
4. **Generate Code**: Convert events to JavaScript code
5. **Export Project Data**: Save project data as JavaScript
6. **Platform-specific Export**: Generate files specific to the target platform
7. **Package**: Finalize the export package

```mermaid
sequenceDiagram
    participant App as GDevelop App
    participant Exporter as gdjs.Exporter
    participant Helper as gdjs.ExporterHelper
    participant FS as AbstractFileSystem
    
    App->>Exporter: ExportWholePixiProject(options)
    Exporter->>Helper: Create ExporterHelper
    Helper->>FS: MkDir(exportPath)
    Helper->>Helper: ExportResources(project)
    Helper->>Helper: AddLibsInclude()
    Helper->>Helper: ExportEventsCode()
    Helper->>Helper: ExportProjectData()
    
    alt target === "cordova"
        Helper->>Helper: ExportCordovaFiles()
    else target === "electron"
        Helper->>Helper: ExportElectronFiles()
    else target === "facebookInstantGames"
        Helper->>Helper: ExportFacebookInstantGamesFiles()
    else
        Helper->>Helper: ExportHtml5Files()
    end
    
    Helper->>Exporter: Return success
    Exporter->>App: Return success
```

Sources: [GDJS/GDJS/IDE/Exporter.cpp:47-216](), [GDJS/GDJS/IDE/ExporterHelper.cpp:106-335]()

## Platform-Specific Export

GDevelop can export games to several platforms, each requiring specific files and configurations.

### Supported Platforms

| Platform | Export Method | Output | Key Files |
|----------|---------------|--------|-----------|
| HTML5 (Web) | `ExportHtml5Files` | HTML, JS, assets | index.html, manifest.webmanifest |
| Electron (Desktop) | `ExportElectronFiles` | Packaged app | package.json, main.js |
| Cordova (Mobile) | `ExportCordovaFiles` | App project | config.xml, www/ folder |
| Facebook Instant Games | `ExportFacebookInstantGamesFiles` | HTML5 game | fbapp-config.json |

Sources: [GDJS/GDJS/IDE/ExporterHelper.cpp:437-634]()

### Platform-Specific Configuration

#### HTML5 (Web)

The web export generates a standard HTML5 game with a manifest file for Progressive Web App support:

```mermaid
flowchart LR
    subgraph "HTML5 Export"
        HTML["index.html"] --> JS["JavaScript files"]
        HTML --> WebManifest["manifest.webmanifest"]
        JS --> RuntimeGame["gdjs.RuntimeGame"]
        JS --> RuntimeScene["gdjs.RuntimeScene"]
        WebManifest --> PWASupport["PWA Support"]
    end
```

Sources: [GDJS/GDJS/IDE/ExporterHelper.cpp:636-655]()

#### Electron (Desktop)

Desktop exports use Electron to package the HTML5 game as a standalone application:

```mermaid
flowchart LR
    subgraph "Electron Export"
        PackageJSON["package.json"] --> Dependencies["NPM Dependencies"]
        MainJS["main.js"] --> ElectronConfig["Window Configuration"]
        AppDir["app/ directory"] --> GameFiles["HTML5 Game Files"]
        BuildResources["buildResources/ directory"] --> Icons["Application Icons"]
    end
```

Sources: [GDJS/GDJS/IDE/ExporterHelper.cpp:657-746]()

#### Cordova (Mobile)

Mobile exports use Apache Cordova to create native mobile applications:

```mermaid
flowchart LR
    subgraph "Cordova Export"
        ConfigXML["config.xml"] --> AppConfig["App Configuration"]
        ConfigXML --> PluginConfig["Cordova Plugins"]
        WWWDir["www/ directory"] --> GameFiles["HTML5 Game Files"]
        PackageJSON["package.json"] --> ProjectMetadata["Project Metadata"]
    end
```

Sources: [GDJS/GDJS/IDE/ExporterHelper.cpp:437-613]()

## Preview System

The preview system allows developers to quickly test their games during development.

```mermaid
flowchart TD
    subgraph "Preview System"
        PreviewOptions["PreviewExportOptions"] --> ExportForPreview["ExportProjectForPixiPreview()"]
        ExportForPreview --> TempFolder["Temporary Export Folder"]
        
        TempFolder --> LaunchPreview["Launch Preview"]
        LaunchPreview --> Browser["Browser Preview"]
        
        PreviewOptions --> DebuggerConfig["Debugger Configuration"]
        DebuggerConfig --> DebuggerClient["Debugger Client"]
        Browser --> DebuggerClient
        DebuggerClient --> DebuggerServer["Debugger Server in IDE"]
    end
```

Sources: [GDJS/GDJS/IDE/ExporterHelper.cpp:106-335](), [newIDE/app/src/ExportAndShare/BrowserExporters/BrowserS3PreviewLauncher/index.js:1-138](), [newIDE/app/src/ExportAndShare/LocalExporters/LocalPreviewLauncher/index.js:1-100]()

### Preview Options

The preview system supports various options:

| Option | Description | Code Reference |
|--------|-------------|----------------|
| `layoutName` | Initial scene to show | `PreviewExportOptions::SetLayoutName` |
| `externalLayoutName` | External layout to inject | `PreviewExportOptions::SetExternalLayoutName` |
| `useWebsocketDebuggerClient` | Enable WebSocket debugging | `PreviewExportOptions::UseWebsocketDebuggerClientWithServerAddress` |
| `useWindowMessageDebuggerClient` | Enable window message debugging | `PreviewExportOptions::UseWindowMessageDebuggerClient` |
| `projectDataOnlyExport` | Skip events code generation | `PreviewExportOptions::SetProjectDataOnlyExport` |
| `fullLoadingScreen` | Show full loading screen | `PreviewExportOptions::SetFullLoadingScreen` |
| `captureOptions` | Configure screenshot captures | `PreviewExportOptions::AddScreenshotCapture` |

Sources: [GDJS/GDJS/IDE/ExporterHelper.h:39-286]()

## Build System

The GDevelop build system is responsible for compiling the C++ core into WebAssembly and JavaScript that can run in browsers.

### Build Process

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Grunt as Grunt Task Runner
    participant CMake as CMake
    participant Emscripten as Emscripten Compiler
    participant Output as Build Output
    
    Dev->>Grunt: npm run build
    Grunt->>CMake: Configure build
    Grunt->>Grunt: Generate bindings
    CMake->>Emscripten: Set up compilation
    Emscripten->>Output: Compile C++ to WebAssembly
    Emscripten->>Output: Generate JavaScript glue
    Grunt->>Output: Copy to newIDE
    Grunt->>Output: Generate type definitions
```

Sources: [GDevelop.js/Gruntfile.js:1-188](), [GDevelop.js/CMakeLists.txt:1-149]()

### Build Variants

GDevelop supports different build variants for different purposes:

| Variant | Description | Use Case |
|---------|-------------|----------|
| `release` | Full optimization | Production builds |
| `dev` | No link-time optimization | Faster development builds |
| `debug` | Debugging symbols | Debugging issues |
| `debug-assertions` | Runtime checks | Catching memory issues |
| `debug-sanitizers` | Memory sanitizers | Finding memory bugs |

Sources: [GDevelop.js/CMakeLists.txt:15-36](), [GDevelop.js/CMakeLists.txt:96-121]()

## CI/CD Pipeline

GDevelop uses multiple CI systems to build and publish releases for different platforms.

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        Source["Source Code Repository"] --> GithubTrigger["Git Push/PR"]
        
        GithubTrigger --> TravisCIBuild["Travis CI (Core Tests)"]
        GithubTrigger --> CircleCIBuild["CircleCI (macOS/Linux Build)"]
        GithubTrigger --> AppVeyorBuild["AppVeyor (Windows Build)"]
        
        TravisCIBuild --> CoreTests["GDCore Tests"]
        
        CircleCIBuild --> BuildGDevelopJS["Build GDevelop.js"]
        CircleCIBuild --> BuildMacOS["Build macOS App"]
        CircleCIBuild --> BuildLinux["Build Linux App"]
        
        AppVeyorBuild --> BuildWindows["Build Windows App"]
        
        BuildGDevelopJS --> S3GDevelopJS["S3 Bucket (GDevelop.js)"]
        BuildMacOS --> S3Releases["S3 Bucket (Releases)"]
        BuildLinux --> S3Releases
        BuildWindows --> S3Releases
    end
```

Sources: [.travis.yml:1-80](), [.circleci/config.yml:1-324](), [appveyor.yml:1-166](), [newIDE/docs/Nightly-Builds-and-continuous-deployment.md:1-33]()

### CI Systems

GDevelop uses three main CI systems, each with specific responsibilities:

| CI System | Platform | Main Tasks | Configuration File |
|-----------|----------|------------|-------------------|
| Travis CI | Linux | Core tests, GDCore tests | `.travis.yml` |
| CircleCI | macOS, Linux | Build GDevelop.js, macOS/Linux apps | `.circleci/config.yml` |
| AppVeyor | Windows | Build Windows app | `appveyor.yml` |

Sources: [.travis.yml:1-80](), [.circleci/config.yml:1-324](), [appveyor.yml:1-166]()

### Automated Builds

The CI/CD pipeline automatically builds GDevelop for every commit to the master branch:

1. GDevelop.js is built first (shared by all platforms)
2. Platform-specific builds are created
3. Builds are uploaded to S3 buckets
4. Releases are automatically available at predictable URLs

The URL pattern for builds is:
`https://gdevelop-releases.s3.amazonaws.com/{branch}/commit/{commit-hash}/{file}`

For the latest build:
`https://gdevelop-releases.s3.amazonaws.com/{branch}/latest/{file}`

Sources: [.circleci/config.yml:89-95](), [.circleci/config.yml:170-175](), [appveyor.yml:162-166](), [newIDE/docs/Nightly-Builds-and-continuous-deployment.md:1-33]()

## Resource Dependencies

The export system must handle various resource dependencies for games to function correctly.

```mermaid
flowchart TD
    subgraph "Resource Dependencies"
        Project["Game Project"] --> FindDependencies["UsedExtensionsFinder"]
        FindDependencies --> UsedExtensions["Used Extensions"]
        FindDependencies --> UsedIncludes["Required Include Files"]
        FindDependencies --> UsedRequiredFiles["Required Resource Files"]
        
        UsedExtensions --> ExportHelper["ExporterHelper"]
        UsedIncludes --> ExportHelper
        UsedRequiredFiles --> ExportHelper
        
        ExportHelper --> CopyIncludes["Copy Include Files"]
        ExportHelper --> CopyResources["Copy Resource Files"]
    end
```

Sources: [Core/GDCore/IDE/Events/UsedExtensionsFinder.cpp:1-160](), [GDJS/GDJS/IDE/ExporterHelper.cpp:797-922]()

The export system identifies all required files using the `UsedExtensionsFinder` class, which scans the project for:

1. Objects and their types
2. Behaviors used
3. Events and actions
4. Expressions
5. Resources referenced (images, sounds, etc.)

These dependencies are then included in the exported game package to ensure all necessary files are present.

---

# Page: Export Pipeline

# Export Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- GDJS/GDJS/IDE/Exporter.cpp
- GDJS/GDJS/IDE/Exporter.h
- GDJS/GDJS/IDE/ExporterHelper.cpp
- GDJS/GDJS/IDE/ExporterHelper.h
- GDJS/Runtime/runtimegame.ts
- GDevelop.js/types/gdpreviewexportoptions.js

</details>



## Purpose and Scope

The Export Pipeline is responsible for transforming a GDevelop project (scenes, objects, events, resources) into a playable JavaScript-based game. This system handles both full exports for distribution and optimized preview exports for rapid iteration during development. The pipeline generates all necessary game files, including JavaScript code from events, serialized project data, resource files, and platform-specific configuration files.

For information about the runtime execution of exported games, see [GDJS Runtime](#2.2). For hot-reloading of exported previews, see [Hot Reload and Preview System](#5.2).

## Architecture Overview

The export pipeline is implemented primarily in C++ (compiled to WebAssembly) and consists of two main classes that work together to transform project data into executable game files:

**System Architecture Diagram**

```mermaid
graph TB
    subgraph "IDE Layer (JavaScript/React)"
        IDE["IDE Components<br/>PreviewLauncher"]
    end
    
    subgraph "Export Layer (C++/WASM)"
        Exporter["gdjs::Exporter<br/>ExportProjectForPixiPreview()<br/>ExportWholePixiProject()"]
        ExporterHelper["gdjs::ExporterHelper<br/>ExportProjectForPixiPreview()<br/>ExportResources()<br/>ExportScenesEventsCode()"]
        PreviewOptions["PreviewExportOptions<br/>shouldClearExportFolder<br/>shouldReloadProjectData<br/>shouldReloadLibraries<br/>shouldGenerateScenesEventsCode"]
        ExportOptions["ExportOptions<br/>project<br/>exportPath<br/>target"]
    end
    
    subgraph "Code Generation"
        LayoutCodeGen["gdjs::LayoutCodeGenerator<br/>GenerateSceneEventsCompleteCode()"]
        EventsCodeGen["gdjs::EventsCodeGenerator<br/>GenerateEventsListCode()"]
    end
    
    subgraph "Core Data"
        Project["gd::Project<br/>GetLayoutsCount()<br/>GetResourcesManager()"]
        Layout["gd::Layout<br/>GetEvents()<br/>GetObjects()"]
        Resources["gd::ResourcesManager<br/>GetResource()<br/>GetAllResourceNames()"]
    end
    
    subgraph "Support Classes"
        UsedExtFinder["gd::UsedExtensionsFinder<br/>ScanProject()"]
        ProjectStripper["gd::ProjectStripper<br/>StripProjectForExport()"]
        ResourcesCopier["gd::ProjectResourcesCopier<br/>CopyAllResourcesTo()"]
    end
    
    subgraph "Output Files"
        DataJS["data.js<br/>gdjs.projectData<br/>gdjs.runtimeGameOptions"]
        CodeJS["code0.js, code1.js, ...<br/>Scene event functions"]
        IndexHTML["index.html<br/>Script includes"]
        LibFiles["GDJS Runtime Libraries<br/>gdjs.js, pixi.js, etc."]
        ResourceFiles["Resource Files<br/>images/, sounds/, etc."]
    end
    
    IDE -->|"ExportProjectForPixiPreview(options)"| Exporter
    Exporter -->|"delegates to"| ExporterHelper
    PreviewOptions -->|"configures"| ExporterHelper
    ExportOptions -->|"configures"| ExporterHelper
    
    ExporterHelper -->|"reads"| Project
    ExporterHelper -->|"reads"| Layout
    ExporterHelper -->|"reads"| Resources
    ExporterHelper -->|"uses"| UsedExtFinder
    ExporterHelper -->|"uses"| ProjectStripper
    ExporterHelper -->|"uses"| ResourcesCopier
    
    ExporterHelper -->|"uses"| LayoutCodeGen
    LayoutCodeGen -->|"uses"| EventsCodeGen
    
    ExporterHelper -->|"ExportProjectData()"| DataJS
    LayoutCodeGen -->|"generates"| CodeJS
    ExporterHelper -->|"ExportIndexFile()"| IndexHTML
    ExporterHelper -->|"ExportIncludesAndLibs()"| LibFiles
    ResourcesCopier -->|"copies"| ResourceFiles
```

**Sources:** [GDJS/GDJS/IDE/Exporter.h:32-106](), [GDJS/GDJS/IDE/ExporterHelper.h:470-720](), [GDJS/GDJS/IDE/ExporterHelper.cpp:104-107](), [GDJS/GDJS/IDE/Exporter.cpp:44-55]()

## Core Export Classes

### Exporter

The `Exporter` class serves as the primary interface for export operations. It manages the file system abstraction and code output directory, delegating the actual export work to `ExporterHelper`.

| Method | Purpose |
|--------|---------|
| `ExportProjectForPixiPreview(options)` | Exports project for preview with hot-reload support |
| `ExportWholePixiProject(options)` | Exports complete project for distribution |
| `SerializeProjectData(project, options, element)` | Serializes project data to JSON |
| `SerializeRuntimeGameOptions(options, element)` | Serializes runtime configuration to JSON |

**Sources:** [GDJS/GDJS/IDE/Exporter.h:28-106](), [GDJS/GDJS/IDE/Exporter.cpp:44-219]()

### ExporterHelper

`ExporterHelper` contains the core export logic and handles all file generation operations:

| Method | Purpose |
|--------|---------|
| `ExportProjectForPixiPreview(options, includesFiles)` | Main preview export orchestration |
| `ExportProjectData(fs, project, filename, options, isInGameEdition, inGameEditorResources)` | Exports project to `data.js` |
| `ExportResources(fs, project, exportDir)` | Copies project resources to export directory |
| `ExportScenesEventsCode(project, outputDir, includesFiles, diagnosticReport, exportForPreview)` | Generates JavaScript code from events |
| `ExportIndexFile(project, source, exportDir, includesFiles, sourceFiles, cacheBurst, additionalSpec)` | Generates HTML entry point |

**Sources:** [GDJS/GDJS/IDE/ExporterHelper.h:470-720](), [GDJS/GDJS/IDE/ExporterHelper.cpp:104-368]()

### Export Options

Two configuration structures control export behavior:

**PreviewExportOptions** - Used for development previews with extensive configuration for debugging, hot-reload, and partial exports:

```mermaid
graph LR
    PreviewOptions["PreviewExportOptions"]
    PreviewOptions --> ProjectRef["project: gd::Project"]
    PreviewOptions --> ExportPath["exportPath: gd::String"]
    PreviewOptions --> LayoutName["layoutName: gd::String"]
    PreviewOptions --> DebuggerSettings["Debugger Configuration"]
    PreviewOptions --> PartialExport["Partial Export Flags"]
    PreviewOptions --> InGameEditor["In-Game Editor Settings"]
    
    DebuggerSettings --> WSAddress["websocketDebuggerServerAddress"]
    DebuggerSettings --> WSPort["websocketDebuggerServerPort"]
    DebuggerSettings --> UseWindowMsg["useWindowMessageDebuggerClient"]
    
    PartialExport --> ShouldClear["shouldClearExportFolder"]
    PartialExport --> ReloadData["shouldReloadProjectData"]
    PartialExport --> ReloadLibs["shouldReloadLibraries"]
    PartialExport --> GenEvents["shouldGenerateScenesEventsCode"]
```

**ExportOptions** - Used for full project exports with target platform specification.

**Sources:** [GDJS/GDJS/IDE/ExporterHelper.h:32-464](), [GDevelop.js/types/gdpreviewexportoptions.js:1-38]()

## Export Process Flow

The export pipeline follows a multi-stage process that transforms project data into executable game files:

```mermaid
graph TB
    Start["Start Export"]
    CloneProject["Clone Project<br/>(if needed)"]
    ExportResources["Export Resources<br/>Copy files to export dir"]
    ScanExtensions["Scan Used Extensions<br/>UsedExtensionsFinder"]
    AddLibs["Add Library Includes<br/>Based on features used"]
    ExportEffects["Export Effect Includes<br/>Auto-register to engine"]
    GenEvents["Generate Events Code<br/>codeX.js per scene"]
    SerializeProject["Serialize Project Data<br/>data.js"]
    ExportIncludes["Export Includes/Libs<br/>Copy to export dir"]
    GenIndex["Generate index.html<br/>Include all scripts"]
    PlatformFiles["Generate Platform Files<br/>(optional)"]
    End["Export Complete"]
    
    Start --> CloneProject
    CloneProject --> ExportResources
    ExportResources --> ScanExtensions
    ScanExtensions --> AddLibs
    AddLibs --> ExportEffects
    ExportEffects --> GenEvents
    GenEvents --> SerializeProject
    SerializeProject --> ExportIncludes
    ExportIncludes --> GenIndex
    GenIndex --> PlatformFiles
    PlatformFiles --> End
    
    style Start fill:#e1f5ff
    style End fill:#e1ffe1
```

### Stage 1: Project Preparation

The pipeline begins by cloning the project to avoid side effects on the original data structure. This is particularly important for preview exports where the AST cache must be preserved.

**Sources:** [GDJS/GDJS/IDE/ExporterHelper.cpp:130-134]()

### Stage 2: Resource Export

Resources (images, sounds, fonts, etc.) are copied from the project directory to the export directory. The `ResourcesMergingHelper` resolves resource paths and updates filenames as needed.

```mermaid
graph LR
    ProjectDir["Project Directory"]
    ResourcesMgr["gd::ResourcesManager"]
    ResMergeHelper["gd::ResourcesMergingHelper"]
    ExportDir["Export Directory"]
    
    ProjectDir -->|"Resolve paths"| ResMergeHelper
    ResourcesMgr -->|"Resource metadata"| ResMergeHelper
    ResMergeHelper -->|"Copy files"| ExportDir
```

For in-game edition mode, resources use original absolute filenames instead of being copied.

**Sources:** [GDJS/GDJS/IDE/ExporterHelper.cpp:152-157](), [GDJS/GDJS/IDE/ExporterHelper.cpp:136-149]()

### Stage 3: Library Selection

The system scans the project to determine which extensions, objects, behaviors, and features are used, then selects the appropriate library files:

| Library Category | Examples |
|------------------|----------|
| Core Runtime | `gdjs.js`, `pixi.js`, `three.js` |
| Renderer | `pixi-renderers.js`, `three-renderer.js` |
| Extensions | `TextEntryRuntimeObject.js`, `PhysicsBehavior.js` |
| Debugger Clients | `websocket-debugger-client.js`, `hot-reloader.js` |
| Special Features | `capture-manager.js`, `in-game-editor.js` |

**Sources:** [GDJS/GDJS/IDE/ExporterHelper.cpp:173-262]()

### Stage 4: Events Code Generation

Each scene's events are compiled to JavaScript using the `LayoutCodeGenerator`. The generated code is saved to `codeX.js` where X is the scene index:

```mermaid
graph TB
    Layout["gd::Layout"]
    LayoutCodeGen["gdjs::LayoutCodeGenerator"]
    EventsCodeGen["gdjs::EventsCodeGenerator"]
    DiagnosticReport["gd::WholeProjectDiagnosticReport"]
    CodeFile["codeX.js"]
    
    Layout -->|"Scene data"| LayoutCodeGen
    LayoutCodeGen -->|"Generate code for events"| EventsCodeGen
    EventsCodeGen -->|"Report errors"| DiagnosticReport
    EventsCodeGen -->|"Write file"| CodeFile
```

**Sources:** [GDJS/GDJS/IDE/ExporterHelper.cpp:268-285]()

### Stage 5: Project Data Serialization

The project data is serialized to JSON and written to `data.js`. This includes:
- Project properties (resolution, window settings)
- Scene definitions (layouts)
- Object definitions
- Global variables
- Extensions configuration
- Resources list with used resources per scene

The serialization process strips unnecessary data for export using `ProjectStripper` and marks which resources are used by each scene.

**Sources:** [GDJS/GDJS/IDE/ExporterHelper.cpp:347-368](), [GDJS/GDJS/IDE/ExporterHelper.cpp:563-634]()

### Stage 6: Include Files Export

All JavaScript library files and resource files are copied to the export directory. For preview exports, source maps are also copied to enable debugging.

**Sources:** [GDJS/GDJS/IDE/ExporterHelper.cpp:323-342]()

### Stage 7: Index File Generation

The `index.html` file is generated from a template by replacing placeholders with script tags for all include files:

```html
<!-- Template markers replaced: -->
<!-- GDJS_CODE_FILES --> → <script src="code0.js"></script>...
<!-- GDJS_CUSTOM_STYLE --> → Custom CSS
<!-- GDJS_ADDITIONAL_SPEC --> → Additional runtime config
```

**Sources:** [GDJS/GDJS/IDE/ExporterHelper.cpp:702-747]()

## Preview Export vs Full Export

The export pipeline supports two distinct modes optimized for different use cases:

### Preview Export

Preview exports are optimized for fast iteration during development and support partial exports:

| Feature | Description |
|---------|-------------|
| **Partial Exports** | Can skip libraries, events, or resources if unchanged |
| **Hot Reload** | Includes `hot-reloader.js` and script file hashes for change detection |
| **Debugger Integration** | Includes debugger client for IDE communication |
| **Skip Loading Screen** | Disables GDevelop logo and minimum duration for faster preview start |
| **In-Game Edition** | Special mode where resources aren't copied, use absolute paths |

**Conditional Export Logic**

The preview export begins with an early-exit optimization: if all partial export flags are false and in-game edition mode is active, the export is skipped entirely. Otherwise, the export proceeds through conditional stages:

```mermaid
graph TB
    Start["ExportProjectForPixiPreview()"]
    CheckSkip["Check: isInGameEdition &&<br/>!shouldReloadProjectData &&<br/>!shouldReloadLibraries &&<br/>!shouldGenerateScenesEventsCode &&<br/>!shouldClearExportFolder"]
    
    CheckSkip -->|"true"| SkipAll["Log: 'Skip project export entirely'<br/>Return early"]
    CheckSkip -->|"false"| ProceedExport["Proceed with export"]
    
    ProceedExport --> CheckClear{"shouldClearExportFolder?"}
    CheckClear -->|"true"| ClearDir["fs.ClearDir(exportPath)"]
    CheckClear -->|"false"| CheckResources{"isInGameEdition?"}
    ClearDir --> CheckResources
    
    CheckResources -->|"false"| ExportRes["ExportResources()<br/>Copy files to export dir"]
    CheckResources -->|"true"| ResolveRes["ResourcesMergingHelper<br/>Resolve absolute paths<br/>(no copy)"]
    
    ExportRes --> CheckLibs{"shouldReloadLibraries?"}
    ResolveRes --> CheckLibs
    
    CheckLibs -->|"true"| ScanExt["UsedExtensionsFinder::ScanProject()<br/>AddLibsInclude()<br/>ExportEffectIncludes()"]
    CheckLibs -->|"false"| SkipLibs["Log: 'Include files export is skipped'"]
    
    ScanExt --> CheckEvents{"shouldGenerateScenesEventsCode?"}
    SkipLibs --> CheckEvents
    
    CheckEvents -->|"true"| GenEvents["ExportScenesEventsCode()<br/>Generate codeX.js files"]
    CheckEvents -->|"false"| SkipEvents["Log: 'Events code export is skipped'"]
    
    GenEvents --> CheckData{"shouldReloadProjectData?"}
    SkipEvents --> CheckData
    
    CheckData -->|"true"| SerializeData["SerializeRuntimeGameOptions()<br/>ExportProjectData()<br/>Write data.js"]
    CheckData -->|"false"| SkipData["Log: 'Project data export is skipped'"]
    
    SerializeData --> CheckLibsCopy{"shouldReloadLibraries?"}
    SkipData --> CheckLibsCopy
    
    CheckLibsCopy -->|"true"| CopyLibs["ExportIncludesAndLibs()<br/>ExportIndexFile()"]
    CheckLibsCopy -->|"false"| SkipLibsCopy["Log: 'Include and libs export is skipped'"]
    
    CopyLibs --> End["Export Complete"]
    SkipLibsCopy --> End
    SkipAll --> End
```

This conditional logic enables fast incremental updates by only regenerating changed components. For example, during hot-reload, only `shouldGenerateScenesEventsCode` may be true, regenerating only the modified scene's event code.

**Sources:** [GDJS/GDJS/IDE/ExporterHelper.cpp:109-345](), [GDJS/GDJS/IDE/ExporterHelper.h:180-218](), [GDJS/GDJS/IDE/ExporterHelper.cpp:113-118]()

### Full Export

Full exports generate complete, self-contained games for distribution:

| Feature | Description |
|---------|-------------|
| **Complete Files** | All libraries, resources, and code included |
| **No Debug Code** | Debugger clients excluded |
| **Platform-Specific** | Generates config files for target platform |
| **Loading Screen** | Full loading screen with GDevelop logo (if configured) |

**Sources:** [GDJS/GDJS/IDE/Exporter.cpp:57-203]()

## Platform-Specific Exports

The export pipeline can generate files for multiple target platforms:

### HTML5 Export

Standard web export with:
- `index.html` - Main entry point
- `manifest.webmanifest` - PWA support
- All game files in flat directory structure

**Sources:** [GDJS/GDJS/IDE/ExporterHelper.cpp:1475-1543]()

### Cordova Export

Mobile app export targeting iOS and Android:

```mermaid
graph TB
    CordovaExport["Cordova Export"]
    WWWDir["www/<br/>(HTML5 game files)"]
    ConfigXML["config.xml<br/>(App configuration)"]
    Icons["Platform Icons"]
    Plugins["Cordova Plugins"]
    
    CordovaExport --> WWWDir
    CordovaExport --> ConfigXML
    ConfigXML --> Icons
    ConfigXML --> Plugins
    
    Icons --> AndroidIcons["Android Icons<br/>(ldpi, mdpi, hdpi, etc)"]
    Icons --> IOSIcons["iOS Icons<br/>(Various sizes)"]
    
    Plugins --> ExtPlugins["Extension Plugins<br/>(From dependencies)"]
```

Key files generated:
- `config.xml` - Cordova configuration with app metadata, icons, and plugin definitions
- Platform-specific icons referenced from project's `PlatformSpecificAssets`
- Plugin variables from extension dependencies

**Sources:** [GDJS/GDJS/IDE/ExporterHelper.cpp:749-909]()

### Electron Export

Desktop application export:

```mermaid
graph TB
    ElectronExport["Electron Export"]
    AppDir["app/<br/>(HTML5 game files)"]
    PackageJSON["package.json<br/>(Node.js config)"]
    MainJS["main.js<br/>(Electron entry)"]
    BuildResources["build/<br/>(Icons for packaging)"]
    
    ElectronExport --> AppDir
    ElectronExport --> PackageJSON
    ElectronExport --> MainJS
    ElectronExport --> BuildResources
    
    PackageJSON --> Dependencies["Dependencies<br/>(Native modules)"]
    BuildResources --> WinIcon["icon.ico"]
    BuildResources --> MacIcon["icon.icns"]
    BuildResources --> LinuxIcon["icon.png"]
```

**Sources:** [GDJS/GDJS/IDE/ExporterHelper.cpp:911-1061](), [GDJS/GDJS/IDE/ExporterHelper.cpp:1063-1298]()

### Facebook Instant Games Export

Specialized export for Facebook's gaming platform with:
- `fbapp-config.json` - Facebook app configuration
- Optimized loading and resource management
- Platform-specific API integration

**Sources:** [GDJS/GDJS/IDE/ExporterHelper.cpp:1300-1473]()

## Runtime Game Options

The export pipeline generates `gdjs.runtimeGameOptions` which configures the runtime game behavior. This configuration is serialized by `ExporterHelper::SerializeRuntimeGameOptions()` and consumed by `gdjs.RuntimeGame` at startup.

**Runtime Options Structure**

```mermaid
graph TB
    RuntimeOpts["gdjs.runtimeGameOptions<br/>(SerializeRuntimeGameOptions)"]
    
    RuntimeOpts --> InitialState["initialRuntimeGameStatus"]
    RuntimeOpts --> ScriptFiles["scriptFiles[]<br/>{ path, hash }"]
    RuntimeOpts --> DebugSettings["Debugger Settings"]
    RuntimeOpts --> PreviewSettings["Preview Settings"]
    RuntimeOpts --> CaptureOpts["captureOptions"]
    RuntimeOpts --> AuthSettings["Authentication Settings"]
    
    InitialState --> SceneName["sceneName<br/>(layoutName)"]
    InitialState --> ExternalLayout["injectedExternalLayoutName"]
    InitialState --> EventsBasedObj["eventsBasedObjectType<br/>eventsBasedObjectVariantName"]
    InitialState --> InGameEdition["isInGameEdition<br/>editorId"]
    InitialState --> EditorCamera["editorCamera3D<br/>(position, rotation, distance)"]
    InitialState --> SkipInstances["skipCreatingInstancesFromScene<br/>(for in-game edition)"]
    
    DebugSettings --> WSAddress["websocketDebuggerServerAddress"]
    DebugSettings --> WSPort["websocketDebuggerServerPort"]
    DebugSettings --> ElectronRemote["electronRemoteRequirePath"]
    
    PreviewSettings --> IsPreview["isPreview"]
    PreviewSettings --> ReloadFlags["shouldReloadLibraries<br/>shouldGenerateScenesEventsCode"]
    PreviewSettings --> Environment["environment<br/>(dev for development APIs)"]
    PreviewSettings --> NativeMobile["nativeMobileApp"]
    
    AuthSettings --> PlayerAuth["playerUsername<br/>playerId<br/>playerToken"]
    AuthSettings --> AllowIframe["allowAuthenticationUsingIframeForPreview"]
    AuthSettings --> ResourceToken["gdevelopResourceToken"]
    
    CaptureOpts --> Screenshots["screenshots[]<br/>(delayTimeInSeconds, signedUrl, publicUrl)"]
```

The `scriptFiles` array is particularly important for hot-reload functionality. Each entry contains the script path and a content hash, allowing the hot-reloader to detect which files have changed without re-downloading them.

**Sources:** [GDJS/GDJS/IDE/ExporterHelper.cpp:370-512](), [GDJS/Runtime/runtimegame.ts:96-185](), [GDJS/GDJS/IDE/ExporterHelper.h:32-420]()

## Data Serialization Details

### Project Data Structure

The serialized project data (`gdjs.projectData`) is generated by `ExporterHelper::StripAndSerializeProjectData()` which performs several transformations:

1. **Resource Usage Scanning** - `gd::SceneResourcesFinder::FindProjectResources()` and `FindSceneResources()` identify which resources are used
2. **Project Stripping** - `gd::ProjectStripper::StripProjectForExport()` removes editor-only data
3. **Serialization** - `project.SerializeTo(rootElement)` converts to JSON format
4. **Usage Annotation** - `SerializeUsedResources()` adds resource usage information

| Section | Content | Function |
|---------|---------|----------|
| `properties` | Game resolution, FPS, scaling, watermark settings | From `project.SerializeTo()` |
| `layouts` | Scene definitions with objects, layers, variables | From `project.SerializeTo()` |
| `externalLayouts` | Reusable instance layouts | From `project.SerializeTo()` |
| `eventsFunctionsExtensions` | Custom extensions with behaviors and objects | From `project.SerializeTo()` |
| `objects` | Global object definitions | From `project.SerializeTo()` |
| `variables` | Global variables | From `project.SerializeTo()` |
| `resources` | Resource definitions with files | From `project.SerializeTo()` |
| `usedResources` | Project-wide used resources list | Added by `SerializeUsedResources()` |
| `activatedByDefaultInEditorBehaviors` | Behaviors auto-activated in editor (in-game edition only) | Added for in-game edition mode |

Each layout includes a `usedResources` array listing only the resources used by that scene, enabling the runtime to preload resources efficiently with `gdjs.ResourceLoader`.

**Sources:** [GDJS/GDJS/IDE/ExporterHelper.cpp:563-634](), [GDJS/GDJS/IDE/ExporterHelper.cpp:347-368]()

### Resource Usage Tracking

The system tracks resource usage at multiple levels:

```mermaid
graph TB
    ProjectResources["Project Used Resources<br/>(All resources used anywhere)"]
    SceneResources["Scene Used Resources<br/>(Per layout)"]
    VariantResources["Events-Based Object Variant Resources<br/>(Per variant)"]
    
    ProjectResources -->|"Serialized to"| ProjectData["gdjs.projectData.usedResources"]
    SceneResources -->|"Serialized to"| LayoutData["layout.usedResources"]
    VariantResources -->|"Serialized to"| VariantData["variant.usedResources"]
    
    ProjectData -->|"Used by"| GlobalLoad["Global Resource Preloading"]
    LayoutData -->|"Used by"| SceneLoad["Scene Resource Preloading"]
    VariantData -->|"Used by"| VariantLoad["Variant Resource Preloading"]
```

This optimization ensures that scenes only load the resources they need, improving load times.

**Sources:** [GDJS/GDJS/IDE/ExporterHelper.cpp:567-619](), [GDJS/GDJS/IDE/ExporterHelper.cpp:636-700]()

## Hot Reload Integration

The export pipeline integrates with the hot-reload system through two mechanisms:

### Script File Hash Tracking

The `SerializeRuntimeGameOptions()` function generates a `scriptFiles` array with content hashes for all included JavaScript files:

```javascript
// In gdjs.runtimeGameOptions:
scriptFiles: [
  { path: "gdjs.js", hash: 123456 },
  { path: "code0.js", hash: 789012 },
  // ...
]
```

The hashes come from `PreviewExportOptions.includeFileHashes`, which is populated by the IDE using `PreviewExportOptions.SetIncludeFileHash(includeFile, hash)`. The `HotReloader` class compares these hashes between exports to determine which files changed.

**Hash Calculation and Comparison Flow**

```mermaid
graph TB
    IDE["IDE (JavaScript)"]
    ExportOptions["PreviewExportOptions<br/>includeFileHashes map"]
    ExporterHelper["ExporterHelper<br/>SerializeRuntimeGameOptions()"]
    RuntimeOptions["gdjs.runtimeGameOptions<br/>scriptFiles array"]
    HotReloader["gdjs.HotReloader<br/>_scriptFiles map"]
    
    IDE -->|"SetIncludeFileHash(file, hash)"| ExportOptions
    ExportOptions -->|"Read includeFileHashes"| ExporterHelper
    ExporterHelper -->|"Generate scriptFiles[]"| RuntimeOptions
    RuntimeOptions -->|"Load at runtime"| HotReloader
    HotReloader -->|"Compare hashes<br/>on subsequent exports"| Reload["Reload changed files"]
```

### Conditional Export Flags

Preview exports use partial export flags to control regeneration granularity:

| Flag | Effect When `true` | Effect When `false` |
|------|-------------------|-------------------|
| `shouldReloadLibraries` | Copies GDJS runtime libraries and extension files | Skips library copying, assumes unchanged |
| `shouldGenerateScenesEventsCode` | Regenerates all scene event code (`codeX.js` files) | Skips event code generation, uses existing files |
| `shouldReloadProjectData` | Serializes and writes `data.js` | Skips project data export, uses existing file |
| `shouldClearExportFolder` | Clears export directory before export | Preserves existing files |

The IDE sets these flags based on what changed. For example, if only event code changed, it sets `shouldGenerateScenesEventsCode=true` and all others to `false`, minimizing export time.

**Sources:** [GDJS/GDJS/IDE/ExporterHelper.cpp:494-511](), [GDJS/GDJS/IDE/ExporterHelper.h:173-218](), [GDJS/Runtime/debugger-client/hot-reloader.ts:413-491]()

## Effects Export

Effects (visual filters) are handled specially in the export pipeline:

```mermaid
graph LR
    Project["gd::Project"]
    Extensions["Platform Extensions"]
    EffectMetadata["Effect Metadata"]
    EffectIncludes["Effect Include Files"]
    ExportedEffects["Exported Effect Code"]
    
    Project -->|"Scan for used effects"| EffectMetadata
    Extensions -->|"Provide metadata"| EffectMetadata
    EffectMetadata -->|"Get include files"| EffectIncludes
    EffectIncludes -->|"Copy to export"| ExportedEffects
    
    ExportedEffects -->|"Auto-register"| RuntimeEngine["Runtime Engine"]
```

Effect code files auto-register themselves with the engine when loaded, making effects available to layers and objects.

**Sources:** [GDJS/GDJS/IDE/ExporterHelper.cpp:1545-1584](), [newIDE/app/src/EffectsList/EnumerateEffects.js:23-186]()

---

# Page: Hot Reload and Preview System

# Hot Reload and Preview System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/GDCore/IDE/Events/EventsRemover.cpp
- Core/GDCore/IDE/Events/EventsRemover.h
- GDJS/GDJS/IDE/Exporter.cpp
- GDJS/GDJS/IDE/Exporter.h
- GDJS/GDJS/IDE/ExporterHelper.cpp
- GDJS/GDJS/IDE/ExporterHelper.h
- GDJS/Runtime/runtimegame.ts
- GDevelop.js/types/gdpreviewexportoptions.js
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
- newIDE/app/src/ProjectManager/index.js
- newIDE/app/src/ResourcesList/index.js
- newIDE/app/src/SceneEditor/index.js
- newIDE/app/src/UI/ListIcon.js
- newIDE/app/src/UI/SortableVirtualizedItemList/ItemRow.js
- newIDE/app/src/UI/SortableVirtualizedItemList/index.js
- newIDE/app/src/Utils/Clipboard.js
- newIDE/app/src/fixtures/TestProject.js

</details>



The Hot Reload and Preview System enables rapid iteration during game development by allowing changes made in the IDE to be reflected in a running preview without requiring a full restart. The system coordinates between the C++ export pipeline, the JavaScript runtime, and the IDE to selectively reload only the changed parts of a project (code, data, or resources).

**Scope:** This document covers the preview export pipeline, hot-reload mechanisms, and runtime update strategies. For the broader build and export system, see [Build and Export System](#5). For debugger communication protocols, see [Debugger](#3.7).

---

## System Architecture Overview

**Hot Reload and Preview System Architecture**

```mermaid
graph TB
    subgraph IDE["IDE (newIDE/app/src)"]
        MainFrame["MainFrame"]
        PreviewLauncher["PreviewLauncher"]
        EditorTabs["EditorTabsHandler"]
    end
    
    subgraph ExportPipeline["Export Pipeline (GDJS/GDJS/IDE)"]
        Exporter["gdjs::Exporter"]
        ExporterHelper["gdjs::ExporterHelper"]
        PreviewOptions["PreviewExportOptions"]
        CodeGenerator["EventsCodeGenerator"]
    end
    
    subgraph Runtime["Preview Runtime (GDJS/Runtime)"]
        RuntimeGame["gdjs.RuntimeGame"]
        HotReloader["gdjs.HotReloader"]
        ResourcesLoader["gdjs.ResourcesLoader"]
        BehaviorRegistry["gdjs.behaviorsTypes.Map"]
    end
    
    subgraph OutputFiles["Export Output Directory"]
        DataJS["data.js"]
        CodeJS["code0.js, code1.js, ..."]
        IndexHTML["index.html"]
        LibsJS["pixi-renderers/, extensions/"]
    end
    
    MainFrame -->|"launchPreview"| PreviewLauncher
    PreviewLauncher -->|"ExportProjectForPixiPreview"| Exporter
    Exporter --> ExporterHelper
    ExporterHelper --> PreviewOptions
    ExporterHelper --> CodeGenerator
    
    ExporterHelper --> DataJS
    CodeGenerator --> CodeJS
    ExporterHelper --> IndexHTML
    ExporterHelper --> LibsJS
    
    IndexHTML -->|"loads scripts"| RuntimeGame
    DataJS -->|"gdjs.projectData"| RuntimeGame
    CodeJS -->|"scene functions"| RuntimeGame
    LibsJS -->|"extensions"| RuntimeGame
    
    RuntimeGame --> HotReloader
    RuntimeGame --> ResourcesLoader
    RuntimeGame --> BehaviorRegistry
    
    PreviewLauncher -.->|"hot reload trigger"| HotReloader
    EditorTabs -.->|"notifyPreviewOrExportWillStart"| PreviewLauncher
```

**Sources:**
- [GDJS/GDJS/IDE/ExporterHelper.h:32-420]()
- [GDJS/GDJS/IDE/ExporterHelper.cpp:104-345]()
- [GDJS/GDJS/IDE/Exporter.cpp:44-55]()
- [GDJS/Runtime/debugger-client/hot-reloader.ts:43-891]()
- [GDJS/Runtime/runtimegame.ts:6-425]()
- [newIDE/app/src/MainFrame/index.js:69-74]()

---

## Preview Export Options

The `PreviewExportOptions` structure controls what gets exported during a preview and enables partial exports for faster iteration.

### Export Control Flags

The `PreviewExportOptions` class exposes flags that control incremental exports:

| Flag | Purpose | Performance Impact |
|------|---------|-------------------|
| `shouldClearExportFolder` | Clear export directory before exporting | High (deletes all files) |
| `shouldReloadProjectData` | Re-export project data (objects, scenes, variables) | Medium (serialization + write) |
| `shouldReloadLibraries` | Re-export GDJS runtime and extension libraries | High (many file copies) |
| `shouldGenerateScenesEventsCode` | Regenerate event code for scenes | High (code generation + AST) |
| `isInGameEdition` | Special mode for in-game editor (skips resource copying) | Low (only affects resource handling) |

These flags enable selective exports. For example, when only event code changes, the exporter can skip reloading project data and libraries, reducing export time from seconds to milliseconds.

### Key Configuration Methods

```mermaid
classDiagram
    class PreviewExportOptions {
        +gd::Project& project
        +gd::String exportPath
        +gd::String layoutName
        +gd::String externalLayoutName
        +bool shouldClearExportFolder
        +bool shouldReloadProjectData
        +bool shouldReloadLibraries
        +bool shouldGenerateScenesEventsCode
        +bool isInGameEdition
        +map~String,int~ includeFileHashes
        +SetLayoutName(layoutName)
        +SetShouldReloadProjectData(enable)
        +SetShouldReloadLibraries(enable)
        +SetShouldGenerateScenesEventsCode(enable)
        +SetIsInGameEdition(enable)
        +SetIncludeFileHash(file, hash)
    }
```

**Sources:**
- [GDJS/GDJS/IDE/ExporterHelper.h:32-420]()
- [GDevelop.js/types/gdpreviewexportoptions.js:1-38]()

---

## Export Pipeline Flow

The `ExporterHelper::ExportProjectForPixiPreview` method orchestrates the preview export with optimization for partial updates.

### Export Pipeline Diagram

```mermaid
sequenceDiagram
    participant IDE as IDE
    participant EH as ExporterHelper
    participant CG as Code Generator
    participant FS as File System
    participant Preview as Preview Runtime
    
    IDE->>EH: ExportProjectForPixiPreview(options)
    
    alt shouldClearExportFolder
        EH->>FS: ClearDir(exportPath)
    end
    
    alt isInGameEdition == false
        EH->>EH: ExportResources(project, exportPath)
        Note over EH: Copy images, sounds, fonts
    end
    
    alt shouldReloadLibraries
        EH->>EH: AddLibsInclude(...)
        Note over EH: Include runtime, PIXI, extensions
        EH->>FS: Copy library files
    end
    
    alt shouldGenerateScenesEventsCode
        EH->>CG: ExportScenesEventsCode(project)
        CG->>FS: Write code0.js, code1.js, ...
    end
    
    alt shouldReloadProjectData
        EH->>EH: SerializeProjectData(project)
        EH->>FS: Write data.js
    end
    
    EH->>EH: SerializeRuntimeGameOptions(options)
    Note over EH: Include scriptFiles list with hashes
    
    EH->>FS: ExportIndexFile(includesFiles)
    FS->>Preview: index.html with script tags
    
    EH-->>IDE: Return success
```

**Sources:**
- [GDJS/GDJS/IDE/ExporterHelper.cpp:109-345]()
- [GDJS/GDJS/IDE/Exporter.cpp:51-55]()

---

## Partial Export Optimization

The system can skip expensive operations when only specific parts of the project change.

### Skip Conditions Table

| Change Type | Reload Libraries | Reload Project Data | Generate Events Code |
|-------------|------------------|---------------------|---------------------|
| Resource added/modified | ❌ | ✅ | ❌ |
| Object property changed | ❌ | ✅ | ❌ |
| Events modified | ❌ | ❌ | ✅ |
| Extension installed | ✅ | ✅ | ✅ |
| Scene settings changed | ❌ | ✅ | ❌ |

### In-Game Edition Special Mode

When `isInGameEdition` is true, the export process is optimized for the in-game editor:

- Resources are **not copied** to the export directory
- Resource paths are converted to **absolute paths** pointing to the project directory
- Resources are loaded with **cache-bursting parameters** to ensure freshness
- Export can skip all steps if only the camera position changed

**Sources:**
- [GDJS/GDJS/IDE/ExporterHelper.cpp:113-118, 136-157]()

---

## Runtime Game Options Serialization

The `SerializeRuntimeGameOptions` method creates the `gdjs.runtimeGameOptions` object that tells the runtime what to reload.

### Runtime Game Options Structure

**gdjs.runtimeGameOptions Object Structure**

```mermaid
graph TB
    RuntimeGameOptions["gdjs.runtimeGameOptions"]
    
    RuntimeGameOptions --> IsPreview["isPreview: true"]
    RuntimeGameOptions --> InitialStatus["initialRuntimeGameStatus"]
    RuntimeGameOptions --> ScriptFiles["scriptFiles: Array"]
    RuntimeGameOptions --> ReloadFlags["reload flags"]
    RuntimeGameOptions --> DebuggerConfig["debugger config"]
    
    InitialStatus --> StatusFields["sceneName<br/>isInGameEdition<br/>isPaused<br/>editorId<br/>editorCamera3D"]
    
    ScriptFiles --> ScriptFile1["{ path: 'code0.js', hash: 123456 }"]
    ScriptFiles --> ScriptFile2["{ path: 'extensions/MyExt.js', hash: 789012 }"]
    ScriptFiles --> ScriptFileN["..."]
    
    ReloadFlags --> Flags["shouldReloadLibraries<br/>shouldGenerateScenesEventsCode"]
    
    DebuggerConfig --> DebugFields["websocketDebuggerServerAddress<br/>websocketDebuggerServerPort<br/>windowMessageDebuggerClient"]
```

The `scriptFiles` array enables file-level hot-reload change detection:
- `path`: The relative path to the script file (e.g., `"code0.js"`, `"extensions/Physics2.js"`)
- `hash`: Content hash computed from file contents (used to detect changes)

When the hot reloader receives new `runtimeGameOptions`, it compares the `scriptFiles` array to determine which scripts need reloading.

**Sources:**
- [GDJS/GDJS/IDE/ExporterHelper.cpp:370-512]()
- [GDJS/Runtime/runtimegame.ts:12-18, 92-178]()

---

## Hot Reloader Architecture

The `HotReloader` class manages the runtime side of hot-reloading, detecting changed scripts and applying updates.

### HotReloader Class Structure

```mermaid
classDiagram
    class HotReloader {
        -_runtimeGame: RuntimeGame
        -_reloadedScriptElement: Record~string,HTMLScriptElement~
        -_logs: HotReloaderLog[]
        -_alreadyLoadedScriptFiles: Record~string,boolean~
        -_existingScriptFiles: RuntimeGameOptionsScriptFile[]
        -_hotReloadsQueue: HotReloadQueueEntry[]
        
        +hotReload(options) Promise~HotReloaderLog[]~
        -_processHotReloadsQueue() Promise~void~
        -_reloadScript(srcFilename) Promise~void~
        -_canReloadScriptFile(srcFilename) boolean
        +reloadScriptFiles(newProjectData, oldScriptFiles, newScriptFiles) Promise~void~
        -_hotReloadRuntimeGame(oldProjectData, newProjectData, changedBehaviors) Promise~void~
        -_computeChangedRuntimeBehaviors(old, new) ChangedRuntimeBehavior[]
    }
    
    class RuntimeGame {
        +setProjectData(projectData)
        +getSceneStack()
        +getVariables()
    }
    
    HotReloader --> RuntimeGame
```

**Sources:**
- [GDJS/Runtime/debugger-client/hot-reloader.ts:43-67, 185-213]()

---

## Hot Reload Process

The hot reload process is queued and executed sequentially to avoid conflicts.

### Hot Reload Sequence Diagram

```mermaid
sequenceDiagram
    participant IDE as IDE/Debugger Client
    participant HR as HotReloader
    participant SL as Script Loader
    participant RG as RuntimeGame
    participant RS as RuntimeScene
    participant RO as RuntimeObjects
    
    IDE->>HR: hotReload({ projectData, runtimeGameOptions })
    HR->>HR: Queue hot-reload request
    
    Note over HR: Pause game during reload
    HR->>RG: pause(true)
    
    HR->>HR: Save old project data
    Note over HR: gdjs.projectData = newProjectData
    
    alt shouldReloadLibraries
        loop For each changed script
            HR->>SL: _reloadScript(scriptPath)
            SL->>SL: Remove old script tag
            SL->>SL: Add new script tag with timestamp
            Note over SL: script.src = path + "?timestamp=" + Date.now()
        end
    end
    
    HR->>HR: _computeChangedRuntimeBehaviors()
    Note over HR: Compare old vs new behavior constructors
    
    HR->>RG: setProjectData(newProjectData)
    HR->>RG: loadFirstAssetsAndStartBackgroundLoading()
    
    HR->>HR: _hotReloadRuntimeGame(oldData, newData)
    
    HR->>RG: _hotReloadVariablesContainer(oldVars, newVars)
    Note over RG: Update global variables
    
    HR->>RS: _hotReloadRuntimeScene(scene, oldData, newData)
    
    loop For each RuntimeObject
        HR->>RO: _hotReloadRuntimeObject(object, changedBehaviors)
        Note over RO: Replace behavior instances if type changed
    end
    
    HR->>RG: pause(false)
    HR-->>IDE: Return logs
```

**Sources:**
- [GDJS/Runtime/debugger-client/hot-reloader.ts:193-373, 493-891]()

---

## Script File Change Detection

The hot reloader compares script file hashes to detect which files need reloading.

### Script Reload Logic

**Script File Change Detection and Reload Algorithm**

```mermaid
flowchart TD
    Start["reloadScriptFiles called"] --> LoopNewScripts["For each script in newScriptFiles"]
    
    LoopNewScripts --> FindOld{"Find matching script<br/>in oldScriptFiles<br/>by path"}
    
    FindOld -->|"Not found"| MarkNew["Mark as NEW"]
    FindOld -->|"Found"| CompareHash{"Compare hash:<br/>newHash !== oldHash"}
    
    CompareHash -->|"Different"| MarkChanged["Mark as CHANGED"]
    CompareHash -->|"Same"| MarkUnchanged["Mark as UNCHANGED"]
    
    MarkNew --> AddReloadPromise["reloadPromises.push(...)"]
    MarkChanged --> AddReloadPromise
    MarkUnchanged --> NextScript
    
    AddReloadPromise --> CheckCanReload{"_canReloadScriptFile(path)"}
    
    CheckCanReload -->|"No (blocked)"| LogSkip["Log warning:<br/>'Cannot reload blocked file'"]
    CheckCanReload -->|"Yes"| DoReload["_reloadScript(path)"]
    
    DoReload --> RemoveOldTag["Remove existing<br/><script> tag if present"]
    RemoveOldTag --> CreateNewTag["Create new <script> tag"]
    CreateNewTag --> AddTimestamp["src = path + '?v=' + Date.now()"]
    AddTimestamp --> AppendToDOM["Append to document.body"]
    AppendToDOM --> WaitForLoad["Wait for 'load' event"]
    
    WaitForLoad --> NextScript["Next script"]
    LogSkip --> NextScript
    
    NextScript --> MoreScripts{"More scripts<br/>to process?"}
    MoreScripts -->|"Yes"| LoopNewScripts
    MoreScripts -->|"No"| AllLoaded["All scripts reloaded"]
```

### Script Files That Cannot Be Hot-Reloaded

The following files are blocked from hot-reloading to prevent crashes:

- `box2d.js` - Would confuse asm.js library
- `sha256.js` - Stateful library
- `shopify-buy.umd.polyfilled.min.js` - External vendor library
- `pixi-multistyle-text.umd.js` - PIXI plugin
- `pixi-tilemap.umd.js` - PIXI plugin
- `bondage.min.js` - Yarn dialogue library
- Files ending in `.h` - C++ header files leaked by mistake

**Sources:**
- [GDJS/Runtime/debugger-client/hot-reloader.ts:93-133, 413-491]()

---

## Runtime Behavior Hot-Reload

When behavior code changes, existing behavior instances must be replaced on runtime objects.

### Behavior Hot-Reload Process

**Behavior Instance Replacement Sequence**

```mermaid
sequenceDiagram
    participant HR as HotReloader
    participant Registry as gdjs.behaviorsTypes
    participant RO as RuntimeObject
    participant OldBehavior as Old Behavior Instance
    participant NewBehavior as New Behavior Instance
    
    Note over HR: Step 1: Detect changed behaviors
    HR->>Registry: Get old behavior constructors
    Note over HR: (before script reload)
    
    HR->>HR: Reload scripts
    Note over HR: gdjs.behaviorsTypes updated
    
    HR->>Registry: Get new behavior constructors
    Note over HR: (after script reload)
    
    HR->>HR: _computeChangedRuntimeBehaviors()
    Note over HR: Compare constructor references
    
    loop For each behavior type
        HR->>HR: oldConstructor !== newConstructor?
        alt Constructor changed
            HR->>HR: changedBehaviors.push({<br/>oldConstructor,<br/>newConstructor,<br/>name<br/>})
        end
    end
    
    Note over RO: Step 2: Replace instances on all objects
    
    loop For each RuntimeObject in scene
        loop For each behavior on object
            RO->>RO: Get behavior name
            RO->>HR: Is this behavior type changed?
            
            alt Behavior type changed
                RO->>OldBehavior: Read state (_nameId, etc.)
                RO->>NewBehavior: Construct with NewConstructor
                RO->>NewBehavior: Copy state from old instance
                RO->>RO: _behaviors.set(name, newInstance)
                Note over OldBehavior: Old instance garbage collected
                
                HR->>HR: Log: "Behavior re-instantiated"
            else Behavior type unchanged
                Note over RO: Keep existing instance
            end
        end
    end
```

### Behavior State Transfer

The hot reloader attempts to preserve behavior state by copying public properties:

```javascript
// Pseudo-code from hot-reloader.ts
const oldBehavior = object.getBehavior(behaviorName);
const NewBehaviorConstructor = changedBehavior.newBehaviorConstructor;
const newBehavior = new NewBehaviorConstructor();

// Copy state
newBehavior._nameId = oldBehavior._nameId;
// Copy other serializable properties...

object._behaviors.set(behaviorName, newBehavior);
```

**Sources:**
- [GDJS/Runtime/debugger-client/hot-reloader.ts:375-411, 723-780]()

---

## Variables Container Hot-Reload

Variables are hot-reloaded by preserving values when possible and adding/removing variables as needed.

### Variable Hot-Reload Algorithm

**Variables Container Synchronization**

```mermaid
flowchart TD
    Start["_hotReloadVariablesContainer called"] --> CreateIndices["Create indices:<br/>oldVarsByName = Map<br/>newVarsByName = Map"]
    
    CreateIndices --> IndexOld["Index old variables by name"]
    IndexOld --> IndexNew["Index new variables by name"]
    
    IndexNew --> PhaseAdd["Phase 1: Add/Update"]
    
    PhaseAdd --> LoopNew["For each var in newVars"]
    LoopNew --> ExistsInOld{"Variable exists<br/>in oldVarsByName?"}
    
    ExistsInOld -->|"No (new variable)"| AddNew["container.add(name, newValue)"]
    ExistsInOld -->|"Yes (existing)"| PreserveOld["Keep existing variable<br/>Preserve runtime value"]
    
    AddNew --> NextNew{"More new<br/>variables?"}
    PreserveOld --> NextNew
    NextNew -->|"Yes"| LoopNew
    NextNew -->|"No"| PhaseRemove["Phase 2: Remove"]
    
    PhaseRemove --> LoopOld["For each var in oldVars"]
    LoopOld --> ExistsInNew{"Variable exists<br/>in newVarsByName?"}
    
    ExistsInNew -->|"No (deleted)"| Remove["container.remove(name)"]
    ExistsInNew -->|"Yes"| Keep["Keep variable<br/>Already handled in Phase 1"]
    
    Remove --> NextOld{"More old<br/>variables?"}
    Keep --> NextOld
    NextOld -->|"Yes"| LoopOld
    NextOld -->|"No"| Done["Variables synchronized"]
```

**Preservation Strategy:**
- **New variables** → Added with default values from project data
- **Existing variables** → Values preserved (no reset to defaults)
- **Deleted variables** → Removed from runtime container

This ensures that temporary runtime state (e.g., player score, game flags) is not lost during hot reload.

This algorithm ensures:
- **Values are preserved** when a variable still exists
- **New variables** are added with default values
- **Removed variables** are deleted from the container

**Sources:**
- [GDJS/Runtime/debugger-client/hot-reloader.ts:607-653]()

---

## Runtime Scene Hot-Reload

Scenes are hot-reloaded by updating their metadata, variables, and layer effects without recreating instances.

### Scene Hot-Reload Operations

| Operation | Strategy |
|-----------|----------|
| Scene Variables | Use `_hotReloadVariablesContainer` to add/remove/preserve |
| Scene Layers | Update layer properties, hot-reload layer effects |
| Scene Objects | Hot-reload existing instances using `_hotReloadRuntimeObject` |
| Scene Behaviors | Hot-reload instances' behaviors |

### Layer Effects Hot-Reload

```mermaid
flowchart TD
    Start["_hotReloadRuntimeLayer(layer, oldData, newData)"] --> IndexOld["Index old effects by name"]
    IndexOld --> IndexNew["Index new effects by name"]
    
    IndexNew --> LoopNew["For each effect in newData"]
    LoopNew --> CheckOldEffect{"Effect exists<br/>in oldData?"}
    
    CheckOldEffect -->|No| AddEffect["layer.addEffect(newEffect)"]
    CheckOldEffect -->|Yes| CompareType{"Effect type<br/>changed?"}
    
    CompareType -->|Yes| ReplaceEffect["Remove old effect<br/>Add new effect"]
    CompareType -->|No| UpdateParams["Update effect parameters"]
    
    AddEffect --> NextNew{More new effects?}
    ReplaceEffect --> NextNew
    UpdateParams --> NextNew
    
    NextNew -->|Yes| LoopNew
    NextNew -->|No| LoopOld["For each effect in oldData"]
    
    LoopOld --> StillExists{"Effect exists<br/>in newData?"}
    StillExists -->|No| RemoveEffect["layer.removeEffect(name)"]
    StillExists -->|Yes| KeepEffect["Effect already updated"]
    
    RemoveEffect --> NextOld{More old effects?}
    KeepEffect --> NextOld
    NextOld -->|Yes| LoopOld
    NextOld -->|No| End["Done"]
```

**Sources:**
- [GDJS/Runtime/debugger-client/hot-reloader.ts:556-607, 655-722]()
- [GDJS/Runtime/RuntimeLayer.ts:117-124]()

---

## Resource Hot-Reload

Resources (images, sounds, fonts) can be reloaded without regenerating code.

### Resource Reload Strategy

When `shouldReloadResources` is true in hot-reload options:

1. **Unload all resources** - Forces fresh load with cache-busting
2. **Resource managers** reload assets automatically when requested
3. **Cache-busting** - Resources loaded with `?timestamp=...` parameter

```javascript
// In hot-reloader.ts
if (shouldReloadResources) {
  this._runtimeGame._resourcesLoader.unloadAllResources();
}
```

The resource managers (`ImageManager`, `SoundManager`, `FontManager`) will reload assets when next accessed, using cache-busting URLs to bypass browser cache.

**Sources:**
- [GDJS/Runtime/debugger-client/hot-reloader.ts:291-296]()

---

## Hot Reload Queue Management

Multiple hot-reload requests can be queued to handle rapid changes from the IDE.

### Queue Processing Flow

```mermaid
sequenceDiagram
    participant IDE as IDE
    participant HR as HotReloader
    participant Queue as _hotReloadsQueue
    
    IDE->>HR: hotReload(options1)
    HR->>Queue: push({ hotReloadId: 1, options1, onDone })
    HR->>HR: _processHotReloadsQueue()
    Note over HR: Start processing #1
    
    IDE->>HR: hotReload(options2)
    HR->>Queue: push({ hotReloadId: 2, options2, onDone })
    Note over HR: Already processing #1, queue #2
    
    IDE->>HR: hotReload(options3)
    HR->>Queue: push({ hotReloadId: 3, options3, onDone })
    Note over HR: Already processing #1, queue #3
    
    Note over HR: Complete #1
    HR->>HR: _isHotReloadingSince = null
    HR->>HR: _processHotReloadsQueue()
    Note over HR: Start processing #2
    
    Note over HR: Complete #2
    HR->>HR: _isHotReloadingSince = null
    HR->>HR: _processHotReloadsQueue()
    Note over HR: Start processing #3
```

The queue ensures:
- **Sequential processing** - Only one hot-reload runs at a time
- **No lost updates** - All requests are processed in order
- **Options cloning** - Each queued request gets a snapshot of options

**Sources:**
- [GDJS/Runtime/debugger-client/hot-reloader.ts:51-56, 193-213, 215-373]()

---

## Hot Reload Logging

The hot reloader produces logs to help debug reload issues.

### Log Types

```mermaid
graph LR
    HotReloaderLog --> Fatal["fatal<br/>Critical error, reload failed"]
    HotReloaderLog --> Error["error<br/>Non-critical error"]
    HotReloaderLog --> Warning["warning<br/>Unexpected but handled"]
    HotReloaderLog --> Info["info<br/>Informational message"]
```

### Example Log Messages

| Kind | Example Message |
|------|----------------|
| `info` | "Reloading code0.js because it was changed." |
| `info` | "Behavior with type MyBehavior was changed, and will be re-instantiated in gdjs.RuntimeObjects using it." |
| `warning` | "Behavior with type OldBehavior was removed from the registered behaviors in gdjs." |
| `warning` | "Script file extensions/extension.js was removed. Ignoring." |
| `fatal` | "Unable to reload script: https://preview.gdevelop-app.com/code0.js" |
| `error` | "Can't hot-reload as no scene is opened." |

**Sources:**
- [GDJS/Runtime/debugger-client/hot-reloader.ts:3-6, 143-149, 356-362, 386-407, 482-486]()

---

## Integration with Debugger System

The hot reloader receives commands from the IDE via the debugger client. The system supports multiple transport mechanisms.

### Communication Flow

**Hot Reload Message Propagation**

```mermaid
sequenceDiagram
    participant User as User in IDE
    participant MainFrame as MainFrame
    participant PL as PreviewLauncher
    participant PDS as PreviewDebuggerServer
    participant PDC as PreviewDebuggerClient
    participant HR as HotReloader
    
    Note over User: User modifies events
    User->>MainFrame: Save changes
    MainFrame->>MainFrame: triggerHotReloadInGameEditorIfNeeded()
    MainFrame->>PL: launchPreview with partial export
    
    PL->>PL: ExportProjectForPixiPreview({<br/>shouldGenerateScenesEventsCode: true,<br/>shouldReloadLibraries: false<br/>})
    
    PL->>PDS: Send hot-reload command
    Note over PDS: previewDebuggerServer in Electron
    
    PDS->>PDC: Forward via WebSocket/WindowMessage
    Note over PDC: In preview browser/iframe
    
    PDC->>PDC: Receive "hot-reload" command
    PDC->>HR: hotReload({<br/>projectData,<br/>runtimeGameOptions<br/>})
    
    HR->>HR: Queue and process reload
    HR->>HR: Update scripts, behaviors, scenes
    
    HR-->>PDC: Return logs array
    PDC->>PDS: Send "hot-reload-logs" message
    PDS->>PL: Notify IDE of completion
    PL->>MainFrame: Update UI (show success/errors)
```

### Debugger Client Types

The preview can use different debugger client implementations depending on the preview target:

| Client Type | Use Case | Transport | Implementation |
|------------|----------|-----------|----------------|
| **Websocket Debugger Client** | Electron desktop preview, native mobile builds | WebSocket over `ws://localhost:port` | Full-featured |
| **Window Message Debugger Client** | Web browser preview (iframe) | `window.postMessage()` | Browser compatibility |
| **Minimal Debugger Client** | Lightweight preview without debugging | None (stub implementation) | Hot reload only |

The client type is configured in `PreviewExportOptions` via:
- `useWebsocketDebuggerClient(address, port)` 
- `useWindowMessageDebuggerClient()`
- `useMinimalDebuggerClient()`

**Sources:**
- [GDJS/GDJS/IDE/ExporterHelper.cpp:183-194]()
- [GDJS/GDJS/IDE/ExporterHelper.h:61-145]()
- [newIDE/app/src/ExportAndShare/PreviewLauncher.flow.js:1-50]()

---

## Export File Structure

A typical preview export creates the following structure:

```
preview-export/
├── index.html              # Entry point with script tags
├── data.js                 # gdjs.projectData and gdjs.runtimeGameOptions
├── code0.js                # Events code for scene 0
├── code1.js                # Events code for scene 1
├── ...
├── pixi-renderers/         # PIXI.js runtime libraries
├── extensions/             # Extension JavaScript files
├── images/                 # Copied image resources
├── sounds/                 # Copied sound resources
└── fonts/                  # Copied font resources
```

The `index.html` includes all scripts with optional cache-busting:

```html
<script src="pixi-renderers/pixi.js"></script>
<script src="extensions/MyExtension.js?v=1234567890"></script>
<script src="code0.js?v=1234567890"></script>
<script src="data.js"></script>
```

**Sources:**
- [GDJS/GDJS/IDE/ExporterHelper.cpp:702-747]()

---

## Summary of Key Classes and Methods

### C++ Export Pipeline

| Class/Method | Purpose |
|--------------|---------|
| `gdjs::ExporterHelper` | Main export coordinator |
| `ExporterHelper::ExportProjectForPixiPreview` | Export project for preview with partial update support |
| `ExporterHelper::SerializeRuntimeGameOptions` | Create runtime configuration with script file list |
| `gdjs::PreviewExportOptions` | Configuration for what to export/reload |

### TypeScript Runtime

| Class/Method | Purpose |
|--------------|---------|
| `gdjs.HotReloader` | Manages hot-reload process at runtime |
| `HotReloader.hotReload` | Queue and execute a hot-reload request |
| `HotReloader._reloadScript` | Reload a single JavaScript file |
| `HotReloader._hotReloadRuntimeGame` | Update runtime game state |
| `HotReloader._hotReloadVariablesContainer` | Sync variables container |
| `gdjs.RuntimeGame.setProjectData` | Update project data in running game |

**Sources:**
- [GDJS/GDJS/IDE/ExporterHelper.h:470-717]()
- [GDJS/Runtime/debugger-client/hot-reloader.ts:43-891]()
- [GDJS/Runtime/runtimegame.ts:391-402]()

---

# Page: Build Automation

# Build Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .circleci/config.yml
- .clang_complete
- .gitpod.yml
- .travis.yml
- GDevelop.js/.gitignore
- GDevelop.js/.prettierrc
- GDevelop.js/CMakeLists.txt
- GDevelop.js/Gruntfile.js
- GDevelop.js/ninja/ninja.exe
- GDevelop.js/package-lock.json
- GDevelop.js/package.json
- GDevelop.js/scripts/copy-to-newIDE.js
- GDevelop.js/types/gdlayerscontainer.js
- appveyor.yml
- newIDE/app/.gitignore
- newIDE/app/package-lock.json
- newIDE/app/package.json
- newIDE/app/public/index.html
- newIDE/app/scripts/import-libGD.js
- newIDE/app/scripts/make-version-metadata.js
- newIDE/app/src/EditorFunctions/SimplifiedProject/ExtensionSummary.js
- newIDE/app/src/EditorFunctions/SimplifiedProject/SimplifiedProject.js
- newIDE/app/src/EditorFunctions/SimplifiedProject/SimplifiedProject.spec.js
- newIDE/app/src/Utils/Analytics/EventSender.js
- newIDE/app/src/Utils/Window.js
- newIDE/app/src/Version/index.js
- newIDE/app/src/fixtures/TestExtensions.js
- newIDE/app/src/index.js
- newIDE/docs/Nightly-Builds-and-continuous-deployment.md
- newIDE/electron-app/.env.dist
- newIDE/electron-app/app/LocalFileUploader.js
- newIDE/electron-app/app/Utils/UrlLoader.js
- newIDE/electron-app/app/main.js
- newIDE/electron-app/app/package-lock.json
- newIDE/electron-app/app/package.json
- newIDE/electron-app/build/entitlements.mac.inherit.plist
- newIDE/electron-app/electron-builder-config.js
- newIDE/electron-app/package-lock.json
- newIDE/electron-app/package.json
- newIDE/electron-app/scripts/app-build.js
- newIDE/electron-app/scripts/build.js
- newIDE/electron-app/scripts/electron-builder-after-sign.js

</details>



## Purpose and Scope

This document describes GDevelop's CI/CD infrastructure for automated testing, building, and deployment. It covers:
- Travis CI for testing all code changes
- CircleCI for building desktop applications and GDevelop.js
- AppVeyor for Windows builds (deprecated but kept for redundancy)
- S3-based artifact distribution system
- GDevelop.js compilation to WebAssembly

For information about exporting games created with GDevelop, see page 5.1. For preview and hot reload systems, see page 5.2.

## CI/CD Architecture Overview

GDevelop uses multiple continuous integration services to ensure code quality and automate distribution:

```mermaid
graph TB
    Commit["Git Commit to master"] --> Travis["Travis CI"]
    Commit --> CircleCI["CircleCI"]
    Commit --> AppVeyor["AppVeyor<br/>(Windows only)"]
    
    Travis --> TestCore["Test GDCore (C++)"]
    Travis --> TestGDJS["Test GDevelop.js"]
    Travis --> TestIDE["Test newIDE"]
    Travis --> Checks["Format & Type Checks"]
    
    CircleCI --> BuildGDJS["build-gdevelop_js-wasm-only<br/>Compile C++ to WebAssembly"]
    CircleCI --> BuildMac["build-macos<br/>Full build including GDevelop.js"]
    CircleCI --> BuildLinux["build-linux<br/>Uses pre-built GDevelop.js"]
    
    AppVeyor --> BuildWindows["Build Windows<br/>Uses pre-built GDevelop.js"]
    
    BuildGDJS --> S3GDJS["S3: gdevelop-gdevelop.js"]
    BuildMac --> S3Releases["S3: gdevelop-releases"]
    BuildLinux --> S3Releases
    BuildWindows --> S3Releases
    
    S3GDJS --> Download["Downloaded by IDE builds"]
    S3Releases --> Users["Nightly Builds for Users"]
```

**Diagram: Overall CI/CD Pipeline Architecture**

Sources: [.travis.yml:1-81](), [.circleci/config.yml:1-600](), [appveyor.yml:1-142]()

## Travis CI: Testing Pipeline

Travis CI runs comprehensive tests on all code changes to ensure quality before merging. It does **not** produce distributable builds.

### Travis CI Workflow

```mermaid
flowchart TD
    Start["Travis CI Triggered"] --> Checkout["Checkout Code"]
    Checkout --> UpdateLibStd["Install libstdc++6"]
    UpdateLibStd --> InstallNode["nvm install v16"]
    InstallNode --> CompileTests["mkdir .build-tests<br/>cmake -DBUILD_TESTS=TRUE"]
    CompileTests --> BuildTests["make -j 4"]
    
    BuildTests --> InstallEm["Install Emscripten 3.1.21"]
    InstallEm --> InstallGDJS["cd GDevelop.js && npm install"]
    InstallGDJS --> BuildGDJS["emscripten: npm run build"]
    BuildGDJS --> InstallIDE["cd newIDE/app && npm install"]
    InstallIDE --> InstallGDJSTests["cd GDJS && npm install"]
    
    InstallGDJSTests --> RunCoreTests["./Core/GDCore_tests"]
    RunCoreTests --> RunGDJSTests["cd GDevelop.js && npm test"]
    RunGDJSTests --> RunIDETests["cd newIDE/app && npm test"]
    RunIDETests --> RunFlow["npm run flow"]
    RunFlow --> CheckFormat["npm run check-format"]
    CheckFormat --> CheckTypes["npm run check-script-types"]
    CheckTypes --> Done["Tests Complete"]
```

**Diagram: Travis CI Test Execution Flow**

### Travis Configuration Details

| Step | Command | Purpose |
|------|---------|---------|
| Build GDCore Tests | `cmake -DBUILD_GDJS=FALSE -DBUILD_TESTS=TRUE` | Compile C++ test suite |
| Run GDCore Tests | `Core/GDCore_tests` | Execute C++ unit tests |
| Install Emscripten | `emsdk install 3.1.21 && emsdk activate 3.1.21` | Prepare WebAssembly toolchain |
| Build GDevelop.js | `cd GDevelop.js && npm run build` | Compile C++ to WebAssembly |
| Test GDevelop.js | `npm test` | Run JavaScript bindings tests |
| Test IDE | `cd newIDE/app && npm test` | Run React component tests |
| Check Formatting | `npm run check-format` | Verify Prettier formatting |
| Type Check | `npm run flow && npm run check-script-types` | Verify Flow and TypeScript types |

Sources: [.travis.yml:26-81]()

### Key Travis Features

- **Cached Dependencies**: `.npm` folder cached to speed up builds
- **Emscripten Isolation**: Runs GDevelop.js build in subshell to avoid version conflicts
- **Parallel Compilation**: Uses `make -j 4` for faster C++ compilation
- **No Distribution**: Travis focuses purely on testing, not building installers

Sources: [.travis.yml:13-15](), [.travis.yml:47-48]()

## CircleCI: Build Pipeline

CircleCI handles the production builds of GDevelop, creating distributable installers for all platforms. The pipeline consists of three main jobs.

### CircleCI Jobs Overview

```mermaid
graph TB
    subgraph "CircleCI Jobs"
        GDJS["build-gdevelop_js-wasm-only<br/>Docker: node:16.13<br/>Resource: medium+"]
        Mac["build-macos<br/>macOS: xcode 16.4.0<br/>Resource: m4pro.medium"]
        Linux["build-linux<br/>Docker: node:16.13<br/>Resource: xlarge"]
    end
    
    GDJS --> CompileCpp["Compile C++ to WebAssembly<br/>Emscripten 3.1.21"]
    CompileCpp --> UploadGDJS["Upload to S3<br/>gdevelop-gdevelop.js/"]
    
    Mac --> DownloadOrBuild["Download libGD.js from S3<br/>OR build locally"]
    DownloadOrBuild --> BuildMacIDE["npm run build in newIDE/app"]
    BuildMacIDE --> PackageMac["electron-builder --mac<br/>Universal binary"]
    PackageMac --> SignMac["Code sign + Notarize"]
    SignMac --> UploadMac["Upload to S3<br/>gdevelop-releases/"]
    
    Linux --> DownloadGDJS["Download libGD.js from S3<br/>(REQUIRES_EXACT_LIBGD_JS_VERSION)"]
    DownloadGDJS --> BuildLinuxIDE["npm run build in newIDE/app"]
    BuildLinuxIDE --> PackageLinux["electron-builder --linux"]
    PackageLinux --> UploadLinux["Upload to S3<br/>gdevelop-releases/"]
```

**Diagram: CircleCI Build Jobs**

Sources: [.circleci/config.yml:17-241]()

### Job 1: build-gdevelop_js-wasm-only

This job compiles GDevelop's C++ core to WebAssembly and uploads it to S3 for reuse by other builds.

**Workflow:**
```mermaid
flowchart TD
    Start["Job Start"] --> InstallCMake["apt install cmake"]
    InstallCMake --> InstallPython["apt install python-is-python3"]
    InstallPython --> CloneEm["git clone emsdk<br/>emsdk install 3.1.21"]
    CloneEm --> RestoreCache["Restore npm cache<br/>GDevelop.js/node_modules"]
    RestoreCache --> InstallDeps["cd GDevelop.js && npm install"]
    InstallDeps --> Build["source emsdk_env.sh<br/>npm run build"]
    Build --> Test["npm test --runInBand"]
    Test --> SaveCache["Save npm cache"]
    SaveCache --> UploadS3Commit["aws s3 sync to<br/>s3://.../commit/{hash}/"]
    UploadS3Commit --> UploadS3Latest["aws s3 sync to<br/>s3://.../latest/"]
```

**Diagram: GDevelop.js Compilation Job**

**Key Details:**
- **Build Time**: ~20 minutes for full C++ compilation
- **Resource Class**: `medium+` (more CPUs speed up compilation but not linking)
- **Output Files**: `libGD.js`, `libGD.wasm` in `Binaries/embuild/GDevelop.js/`
- **Test Suite**: Jest tests run with `--runInBand` to avoid CircleCI deadlocks
- **Caching**: Node modules cached to speed up subsequent builds

Sources: [.circleci/config.yml:184-240]()

### Job 2: build-macos

Builds the complete macOS application, including compiling GDevelop.js locally.

**Workflow:**
```mermaid
flowchart TD
    Start["Job Start"] --> InstallRosetta["Install Rosetta<br/>(for AWS CLI)"]
    InstallRosetta --> InstallNode["Install Node.js 20.14.0<br/>(npm v10.7.0 for notarization)"]
    InstallNode --> InstallDeps["brew install cmake<br/>Install AWS CLI"]
    InstallDeps --> CloneEm["Clone emsdk<br/>install 3.1.21"]
    CloneEm --> RestoreCache["Restore npm cache"]
    RestoreCache --> BuildGDJS["cd GDevelop.js<br/>source emsdk_env.sh<br/>npm run build && npm test"]
    BuildGDJS --> InstallIDE["cd newIDE/app && npm install<br/>cd ../electron-app && npm install"]
    InstallIDE --> SaveCache["Save npm cache"]
    SaveCache --> BuildIDE["export NODE_OPTIONS=--max-old-space-size=7168<br/>npm run build -- --mac --publish=never"]
    BuildIDE --> CodeSign["Code sign with CSC_LINK<br/>(electron-builder-after-sign.js)"]
    CodeSign --> CleanDist["rm -rf dist/mac-universal/GDevelop 5.app"]
    CleanDist --> UploadArtifacts["Store CircleCI artifacts<br/>Upload to S3"]
```

**Diagram: macOS Build Job**

**Key Details:**
- **Universal Binary**: Supports both Intel (x64) and Apple Silicon (arm64)
- **Memory Allocation**: Uses `NODE_OPTIONS=--max-old-space-size=7168` (7GB) for webpack
- **Code Signing**: Environment variable `CSC_LINK` contains base64-encoded certificate
- **Notarization**: `afterSign` hook uploads to Apple for notarization (see page 5.3)
- **Outputs**: `.dmg` and `.zip` files

Sources: [.circleci/config.yml:18-120](), [newIDE/electron-app/scripts/electron-builder-after-sign.js:1-59]()

### Job 3: build-linux

Builds Linux packages using a pre-compiled GDevelop.js from S3.

**Workflow:**
```mermaid
flowchart TD
    Start["Job Start"] --> UpdateApt["apt-get update"]
    UpdateApt --> InstallDeps["apt install:<br/>icnsutils, graphicsmagick, rsync"]
    InstallDeps --> RestoreCache["Restore npm cache"]
    RestoreCache --> DownloadGDJS["import-libGD.js<br/>Download from S3"]
    DownloadGDJS --> CheckExact{"REQUIRES_EXACT_LIBGD_JS_VERSION?"}
    CheckExact -->|Yes| MustMatch["Fail if exact version not found"]
    CheckExact -->|No| Fallback["Try HEAD, HEAD~1, HEAD~2, master"]
    MustMatch --> InstallIDE
    Fallback --> InstallIDE["cd newIDE/app && npm install<br/>cd ../electron-app && npm install"]
    InstallIDE --> SaveCache["Save npm cache"]
    SaveCache --> BuildIDE["export NODE_OPTIONS=--max-old-space-size=7168<br/>npm run build -- --linux --publish=never"]
    BuildIDE --> CleanDist["rm -rf dist/linux-unpacked<br/>rm -rf dist/linux-arm64-unpacked"]
    CleanDist --> UploadS3["Upload to S3"]
```

**Diagram: Linux Build Job**

**Key Details:**
- **Architectures**: x64 and arm64
- **Output Formats**: AppImage, .deb, .tar.gz
- **Pre-built GDevelop.js**: Downloads from S3 to avoid 20-minute compilation
- **Version Matching**: Uses `import-libGD.js` script to find compatible version
- **Resource Class**: `xlarge` needed for electron-builder (no swap on CircleCI)

Sources: [.circleci/config.yml:122-181](), [newIDE/app/scripts/import-libGD.js:1-182]()

## GDevelop.js Compilation

GDevelop.js is the WebAssembly port of GDevelop's C++ core. The compilation process uses Emscripten and CMake.

### Compilation Architecture

```mermaid
graph TB
    Source["C++ Source Code<br/>Core/GDCore/<br/>GDJS/"] --> CMake["CMakeLists.txt<br/>GDevelop.js/CMakeLists.txt"]
    WebIDL["Bindings.idl<br/>Interface definition"] --> BindGen["update-bindings.js<br/>webidl-tools"]
    
    CMake --> EmscriptenFlags["Compilation Flags<br/>-O3, -flto, etc."]
    BindGen --> GlueCode["Bindings/glue.cpp<br/>Bindings/glue.js"]
    
    EmscriptenFlags --> Emscripten["Emscripten 3.1.21<br/>emcmake cmake + emmake make"]
    GlueCode --> Emscripten
    
    Emscripten --> Output["Binaries/embuild/GDevelop.js/<br/>libGD.js<br/>libGD.wasm"]
```

**Diagram: GDevelop.js Compilation Pipeline**

### Build Variants

GDevelop.js can be compiled with different optimization levels:

| Variant | CMAKE Flag | Compiler Flags | Purpose |
|---------|-----------|----------------|---------|
| `release` | Default | `-O3 -flto` | Production (full optimization + LTO) |
| `dev` | `-DGDEVELOPJS_BUILD_VARIANT=dev` | `-O3` | Development (no LTO for faster builds) |
| `debug` | `-DGDEVELOPJS_BUILD_VARIANT=debug` | `-O3 -g --profiling` | Debugging with profiling support |
| `debug-assertions` | `-DGDEVELOPJS_BUILD_VARIANT=debug-assertions` | `-g --profiling` | Runtime assertion checks |
| `debug-sanitizers` | `-DGDEVELOPJS_BUILD_VARIANT=debug-sanitizers` | `-g -fsanitize=address,null,return` | Memory safety checks |

Sources: [GDevelop.js/CMakeLists.txt:15-36](), [GDevelop.js/Gruntfile.js:9-25]()

### Grunt Build Tasks

The `Gruntfile.js` orchestrates the build process:

```mermaid
flowchart TD
    Start["grunt build"] --> Mkdir["mkdir -p Binaries/embuild"]
    Mkdir --> CMakeCheck{"CMakeCache.txt<br/>exists?"}
    CMakeCheck -->|No| RunCMake["emcmake cmake ../..<br/>-DGDEVELOPJS_BUILD_VARIANT"]
    CMakeCheck -->|Yes| CheckBindings
    RunCMake --> CheckBindings{"Bindings.idl<br/>changed?"}
    CheckBindings -->|Yes| UpdateBindings["node update-bindings.js<br/>Generate glue.cpp/glue.js"]
    CheckBindings -->|No| Make
    UpdateBindings --> Make["emmake make -j 8"]
    Make --> CopyToIDE["node scripts/copy-to-newIDE.js"]
```

**Diagram: Grunt Build Process**

**Key Steps:**
1. **cmake**: Generates build files using Emscripten toolchain
2. **updateGDBindings**: Regenerates JavaScript bindings from `Bindings.idl`
3. **make**: Compiles C++ to WebAssembly
4. **copyToNewIDE**: Copies `libGD.js` and `libGD.wasm` to `newIDE/app/public/`

Sources: [GDevelop.js/Gruntfile.js:76-143]()

### Using Pre-built GDevelop.js

The `import-libGD.js` script allows IDE builds to skip the 20-minute compilation by downloading a pre-built version from S3:

```mermaid
flowchart TD
    Start["import-libGD.js"] --> LocalCheck{"Local libGD.js<br/>exists?"}
    LocalCheck -->|Yes| CopyLocal["Copy from<br/>Binaries/embuild/GDevelop.js/"]
    LocalCheck -->|No| TryHEAD["Try downloading<br/>git rev-parse HEAD"]
    
    TryHEAD --> DownloadCommit["Download from S3:<br/>{branch}/commit/{hash}/"]
    DownloadCommit --> Success{"Success?"}
    Success -->|Yes| Done["Copy to public/ and node_modules/"]
    Success -->|No| RequireExact{"REQUIRES_EXACT_LIBGD_JS_VERSION?"}
    
    RequireExact -->|Yes| Fail["Exit with error<br/>(used in CI)"]
    RequireExact -->|No| TryParents["Try HEAD~1, HEAD~2, HEAD~3"]
    TryParents --> ParentSuccess{"Success?"}
    ParentSuccess -->|Yes| Done
    ParentSuccess -->|No| TryMaster["Download from<br/>master/latest/"]
    TryMaster --> MasterSuccess{"Success?"}
    MasterSuccess -->|Yes| Done
    MasterSuccess -->|No| UseExisting{"Existing libGD.js?"}
    UseExisting -->|Yes| Warn["Warning: Using old version"]
    UseExisting -->|No| Error["Exit with error"]
```

**Diagram: libGD.js Download/Fallback Logic**

Sources: [newIDE/app/scripts/import-libGD.js:34-181]()

### Platform-Specific Settings

| Platform | Formats | Architectures | Code Signing |
|----------|---------|---------------|--------------|
| macOS | `.dmg`, `.zip` | Universal (x64 + arm64) | Required, with notarization |
| Windows | `.exe` (NSIS), `.appx` | x64 | Optional (via env vars) |
| Linux | `.AppImage`, `.deb`, `.tar.gz` | x64, arm64 | Not used |

### macOS Configuration

The macOS build includes:
- **Universal Binary**: Supports both Intel and Apple Silicon
- **Hardened Runtime**: Required for notarization (`hardenedRuntime: true`)
- **Entitlements**: Defined in `build/entitlements.mac.inherit.plist`
- **Code Signing**: Uses `APPLE_ID` and signing certificates
- **Notarization**: Handled by `afterSign` hook

Sources: [newIDE/electron-app/electron-builder-config.js:40-64](), [newIDE/electron-app/build/entitlements.mac.inherit.plist:1-15]()

### Windows Configuration

The Windows build creates two package types:

**NSIS Installer** (`.exe`):
- Configured in the `nsis` section
- Supports code signing via environment variables
- Options for one-click install and per-machine installation

**Microsoft Store Package** (`.appx`):
- Configured in the `appx` section
- Uses identity information for Store submission
- Automatic name generation based on version

Sources: [newIDE/electron-app/electron-builder-config.js:65-96]()

### Linux Configuration

The Linux build produces multiple formats:
- **AppImage**: Self-contained executable (x64 and arm64)
- **Debian Package**: `.deb` for apt-based systems (x64 and arm64)
- **Tarball**: `.tar.gz` for manual installation

Sources: [newIDE/electron-app/electron-builder-config.js:97-107]()

## macOS Code Signing and Notarization

macOS applications require code signing and notarization for distribution. The process is automated through the `electron-builder-after-sign.js` script.

### Notarization Workflow

```mermaid
flowchart TD
    Start["afterSign Hook<br/>electron-builder-after-sign.js"] --> CheckPlatform{"Platform === darwin?"}
    CheckPlatform -->|No| Skip["Skip notarization"]
    CheckPlatform -->|Yes| CheckCreds{"APPLEID<br/>defined?"}
    
    CheckCreds -->|No| SkipNoID["Skip: No credentials"]
    CheckCreds -->|Yes| CheckPass{"APPLEIDPASS<br/>defined?"}
    CheckPass -->|No| Error1["Error: Missing password"]
    CheckPass -->|Yes| CheckTeam{"APPLETEAMID<br/>defined?"}
    CheckTeam -->|No| Error2["Error: Missing team ID"]
    CheckTeam -->|Yes| FindApp["Locate .app in appOutDir"]
    
    FindApp --> AppExists{"App exists?"}
    AppExists -->|No| Error3["Error: App not found"]
    AppExists -->|Yes| StartNotarize["notarize()<br/>Upload to Apple"]
    
    StartNotarize --> WaitApple["Wait for Apple verification"]
    WaitApple --> Success{"Success?"}
    Success -->|No| ErrorNotarize["Error: Notarization failed"]
    Success -->|Yes| Complete["Stapled to app"]
```

Sources: [newIDE/electron-app/scripts/electron-builder-after-sign.js:1-59]()

### Required Environment Variables

The notarization process requires credentials to be set as environment variables (typically in a `.env` file):

| Variable | Purpose |
|----------|---------|
| `APPLEID` | Apple ID email address |
| `APPLEIDPASS` | App-specific password (generate at appleid.apple.com) |
| `APPLETEAMID` | Apple Developer Team ID |

Sources: [newIDE/electron-app/.env.dist:1-12](), [newIDE/electron-app/scripts/electron-builder-after-sign.js:12-35]()

### Entitlements

macOS entitlements define the app's permissions and capabilities. The `entitlements.mac.inherit.plist` file includes:

- `com.apple.security.cs.allow-jit`: Required for JavaScript execution
- `com.apple.security.cs.allow-unsigned-executable-memory`: Required for native modules
- `com.apple.security.cs.allow-dyld-environment-variables`: Development support
- `com.apple.security.cs.disable-library-validation`: Allow loading unsigned libraries

These entitlements are inherited by all child processes, including the Electron renderer processes.

Sources: [newIDE/electron-app/build/entitlements.mac.inherit.plist:1-15]()

### Notarization Process

The `@electron/notarize` package handles the notarization:

1. **Upload**: The signed `.app` is uploaded to Apple's notarization service
2. **Validation**: Apple scans for malware and validates the signature
3. **Stapling**: If successful, the notarization ticket is stapled to the app
4. **Distribution**: The notarized app can be distributed outside the Mac App Store

The process typically takes 1-5 minutes but can take longer during high-volume periods.

Sources: [newIDE/electron-app/scripts/electron-builder-after-sign.js:43-58]()

## CI/CD Integration

The build automation scripts integrate with continuous integration services to automate building and distribution.

### Build Triggers

Builds are triggered by:
- Commits to the `master` branch
- Commits to branches starting with `experimental-build`
- Manual triggers via CI web interface

### Platform-Specific CI

| Platform | Service | Builder | Build Script Invocation |
|----------|---------|---------|-------------------------|
| macOS | CircleCI | `build-macos` | `npm run build -- --mac` |
| Windows | AppVeyor | Windows VM | `npm run build -- --win` |
| Linux | CircleCI | `build-linux` | `npm run build -- --linux` |

Each CI service:
1. Checks out the code
2. Installs dependencies
3. Builds the IDE (via `app-build.js`)
4. Packages the application (via `build.js`)
5. Uploads artifacts to Amazon S3

### Artifact Distribution

Successful builds are uploaded to Amazon S3 at:
- `s3://gdevelop-releases/{branch}/commit/{hash}/`
- `s3://gdevelop-releases/{branch}/latest/`

Users can download nightly builds from:
- `https://gdevelop-releases.s3.amazonaws.com/master/latest/`

Sources: [newIDE/electron-app/package.json:11-15]()

## Build Configuration Details

### electron-builder Configuration

The desktop application is packaged using electron-builder with the configuration in `electron-builder-config.js`:

```mermaid
flowchart TD
    subgraph "electron-builder Configuration"
        Config["electron-builder-config.js"] --> MacOS["macOS (universal)"]
        Config --> Linux["Linux (AppImage, deb, zip)"]
        Config --> Windows["Windows (NSIS, Appx)"]
        
        Windows --> SignOptions["Signing Options"]
        MacOS --> Hardening["Hardened Runtime"]
        Linux --> MultiArch["Multi-architecture Support"]
    end
```

Sources: [newIDE/electron-app/electron-builder-config.js:1-107]()

The configuration includes:
- Platform-specific build targets
- Code signing options
- Application metadata
- Multi-architecture support

### GDevelop.js Build Variants

GDevelop.js can be built with different optimization levels and debugging features:

| Variant | Purpose | Flags |
|---------|---------|-------|
| release | Production | `-O3 -flto` |
| dev | Development | `-O3` (no LTO) |
| debug | Debugging | `-O3 -g --profiling` |
| debug-assertions | Runtime Checks | `ASSERTIONS=2 SAFE_HEAP=1` |
| debug-sanitizers | Memory Checks | `fsanitize=address,null,return` |

Sources: [GDevelop.js/CMakeLists.txt:15-121]()

## Conclusion

The GDevelop CI/CD pipeline is a comprehensive system that ensures continuous building, testing, and deployment across multiple platforms. By leveraging Travis CI, CircleCI, and AppVeyor, along with Amazon S3 for artifact storage, the pipeline provides:

1. Automated testing for all components
2. Cross-platform builds for macOS, Windows, and Linux
3. WebAssembly compilation of the C++ core
4. Nightly builds available for download
5. Commit-specific builds for testing new features

While the pipeline automatically generates nightly builds for every commit to the master branch, official releases are still published manually after thorough testing to ensure stability.

Sources: [.travis.yml](), [.circleci/config.yml](), [appveyor.yml](), [newIDE/docs/Nightly-Builds-and-continuous-deployment.md]()

---

# Page: User Services and Cloud Integration

# User Services and Cloud Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- GDJS/Runtime/ResourceLoader.ts
- GDJS/Runtime/pixi-renderers/loadingscreen-pixi-renderer.ts
- newIDE/app/src/AssetStore/AssetDetails.js
- newIDE/app/src/AssetStore/AssetPackInstallDialog.js
- newIDE/app/src/AssetStore/AssetStoreContext.js
- newIDE/app/src/AssetStore/AssetStoreNavigator.js
- newIDE/app/src/AssetStore/AssetStoreSearchFilter.js
- newIDE/app/src/AssetStore/AssetStoreUtils.js
- newIDE/app/src/AssetStore/AssetSwapper.js
- newIDE/app/src/AssetStore/AssetSwappingDialog.js
- newIDE/app/src/AssetStore/AssetsHome.js
- newIDE/app/src/AssetStore/AssetsList.js
- newIDE/app/src/AssetStore/Bundles/BundleStoreContext.js
- newIDE/app/src/AssetStore/CreditsPackages/CreditsPackagePurchaseDialog.js
- newIDE/app/src/AssetStore/InstallAsset.js
- newIDE/app/src/AssetStore/InstallAsset.spec.js
- newIDE/app/src/AssetStore/NewObjectDialog.js
- newIDE/app/src/AssetStore/PrivateAssets/PrivateAssetPackInformationPage.js
- newIDE/app/src/AssetStore/PrivateAssets/PrivateAssetPackPurchaseDialog.js
- newIDE/app/src/AssetStore/PrivateAssets/PrivateAssetsAuthorizationContext.js
- newIDE/app/src/AssetStore/PrivateAssets/PrivateAssetsAuthorizationProvider.js
- newIDE/app/src/AssetStore/PrivateGameTemplates/PrivateGameTemplateInformationPage.js
- newIDE/app/src/AssetStore/PrivateGameTemplates/PrivateGameTemplatePurchaseDialog.js
- newIDE/app/src/AssetStore/ProductLicense/ProductLicenseOptions.js
- newIDE/app/src/AssetStore/ResourceStore/ResourceStoreContext.js
- newIDE/app/src/AssetStore/ResourceStore/index.js
- newIDE/app/src/AssetStore/index.js
- newIDE/app/src/Profile/Achievement/UserAchievements.js
- newIDE/app/src/Profile/AuthenticatedUserContext.js
- newIDE/app/src/Profile/AuthenticatedUserProfileDetails.js
- newIDE/app/src/Profile/AuthenticatedUserProvider.js
- newIDE/app/src/Profile/ContributionsDetails.js
- newIDE/app/src/Profile/CreateAccountDialog.js
- newIDE/app/src/Profile/CreateAccountForm.js
- newIDE/app/src/Profile/EditProfileDialog.js
- newIDE/app/src/Profile/EmailVerificationDialog.js
- newIDE/app/src/Profile/LoginDialog.js
- newIDE/app/src/Profile/LoginForm.js
- newIDE/app/src/Profile/ProfileDetails.js
- newIDE/app/src/Profile/ProfileDialog.js
- newIDE/app/src/Profile/Subscription/PlanCard.js
- newIDE/app/src/Profile/Subscription/SubscriptionDetails.js
- newIDE/app/src/Profile/Subscription/SubscriptionDialog.js
- newIDE/app/src/Profile/UsernameField.js
- newIDE/app/src/UI/CustomSvgIcons/UserVerified.js
- newIDE/app/src/UI/LoaderModal.js
- newIDE/app/src/UI/ScrollView.js
- newIDE/app/src/UI/Search/BoxSearchResults.js
- newIDE/app/src/UI/Search/CategoryChooser.js
- newIDE/app/src/UI/Search/FiltersChooser.js
- newIDE/app/src/UI/Search/ListSearchResults.js
- newIDE/app/src/UI/Search/UseSearchItem.js
- newIDE/app/src/UI/Search/UseSearchItem.spec.js
- newIDE/app/src/Utils/GDevelopServices/Asset.js
- newIDE/app/src/Utils/GDevelopServices/Authentication.js
- newIDE/app/src/Utils/GDevelopServices/Shop.js
- newIDE/app/src/Utils/GDevelopServices/Usage.js
- newIDE/app/src/Utils/GDevelopServices/User.js
- newIDE/app/src/fixtures/GDevelopServicesTestData/index.js
- newIDE/app/src/stories/componentStories/AssetStore/AssetStore/AssetDetails.stories.js
- newIDE/app/src/stories/componentStories/AssetStore/AssetStore/AssetPackInstallDialog.stories.js
- newIDE/app/src/stories/componentStories/AssetStore/AssetStore/AssetStore.stories.js
- newIDE/app/src/stories/componentStories/AssetStore/AssetStore/PrivateAssetPackInformationPage.stories.js
- newIDE/app/src/stories/componentStories/AssetStore/AssetStore/PrivateAssetPackPurchaseDialog.stories.js
- newIDE/app/src/stories/componentStories/AssetStore/AssetStore/PrivateGameTemplateInformationPage.stories.js
- newIDE/app/src/stories/componentStories/LoaderModal.stories.js
- newIDE/app/src/stories/componentStories/Profile/EditProfileDialog.stories.js
- newIDE/app/src/stories/componentStories/Profile/EmailVerificationDialog.stories.js
- newIDE/app/src/stories/componentStories/Profile/Subscription/SubscriptionDetails.stories.js
- newIDE/app/src/stories/componentStories/Profile/Subscription/SubscriptionDialog.stories.js
- newIDE/app/src/stories/componentStories/ProfileDetails.stories.js
- newIDE/app/src/stories/componentStories/TextField.stories.js

</details>



GDevelop integrates various backend services to enhance the game development experience, including user authentication, subscription management, asset store, and cloud project storage. This overview explains the high-level architecture and how these services interconnect.

For detailed information:
- Authentication details: see [Authentication and User Profiles](#6.1)
- Subscription system: see [Subscriptions and Usage Limits](#6.2)
- Asset management: see [Extension and Asset Store](#6.3)
- Cloud project storage: see [Project Data Model](#2.1)

## System Architecture Overview

GDevelop's backend services are built around a central authentication system that controls access to various features. The `AuthenticatedUserProvider` component manages the authenticated user state and coordinates data fetching from multiple service APIs.

```mermaid
graph TD
    subgraph "Service Architecture"
        AuthenticatedUserProvider["AuthenticatedUserProvider"] --> Authentication["Authentication class"]
        Authentication --> Firebase["Firebase Auth"]
        
        AuthenticatedUserProvider --> UserAPI["GDevelopUserApi"]
        AuthenticatedUserProvider --> UsageAPI["GDevelopUsageApi"]
        AuthenticatedUserProvider --> AssetAPI["GDevelopAssetApi"]
        AuthenticatedUserProvider --> ProjectAPI["CloudStorageProvider"]
        
        UserAPI --> Profile["getUserProfile"]
        UserAPI --> Badges["getUserBadges"]
        
        UsageAPI --> Subscription["getUserSubscription"]
        UsageAPI --> Limits["getUserLimits"]
        UsageAPI --> Usages["getUserUsages"]
        
        AssetAPI --> ReceivedAssets["listReceivedAssetPacks"]
        
        ProjectAPI --> CloudProjects["listUserCloudProjects"]
        
        AuthenticatedUserProvider --> Context["AuthenticatedUserContext"]
        Context --> UIComponents["UI Components"]
    end
```

Sources:
- [newIDE/app/src/Profile/AuthenticatedUserProvider.js:113-278]()
- [newIDE/app/src/Utils/GDevelopServices/Authentication.js:124-159]()
- [newIDE/app/src/Profile/AuthenticatedUserContext.js:35-106]()

## Authentication and Authorization Flow

When a user logs in, the `AuthenticatedUserProvider._fetchUserProfile` method orchestrates fetching all user-related data from various service APIs. Firebase provides the authentication token, which is used to authorize requests to GDevelop's backend services.

```mermaid
sequenceDiagram
    participant User
    participant LoginDialog
    participant AuthProvider as "AuthenticatedUserProvider"
    participant Auth as "Authentication"
    participant Firebase as "Firebase Auth"
    participant APIs as "GDevelop Service APIs"
    
    User->>LoginDialog: "Enter credentials"
    LoginDialog->>AuthProvider: "onLogin(form)"
    AuthProvider->>Auth: "login(form)"
    Auth->>Firebase: "signInWithEmailAndPassword"
    Firebase-->>Auth: "Firebase user + token"
    Auth-->>AuthProvider: "Success"
    
    AuthProvider->>AuthProvider: "_fetchUserProfile"
    AuthProvider->>Auth: "getFirebaseUser"
    Auth->>Firebase: "currentUser.reload()"
    Firebase-->>Auth: "Updated Firebase user"
    Auth-->>AuthProvider: "firebaseUser"
    
    par "Fetch user data in parallel"
        AuthProvider->>APIs: "getUserProfile"
        APIs-->>AuthProvider: "Profile"
        
        AuthProvider->>APIs: "getUserSubscription"
        APIs-->>AuthProvider: "Subscription"
        
        AuthProvider->>APIs: "getUserLimits"
        APIs-->>AuthProvider: "Limits"
        
        AuthProvider->>APIs: "listUserCloudProjects"
        APIs-->>AuthProvider: "CloudProjects"
        
        AuthProvider->>APIs: "listReceivedAssetPacks"
        APIs-->>AuthProvider: "ReceivedAssets"
    end
    
    AuthProvider->>AuthProvider: "Update state"
    AuthProvider->>User: "Display authenticated UI"
```

Sources:
- [newIDE/app/src/Profile/AuthenticatedUserProvider.js:351-680]()
- [newIDE/app/src/Utils/GDevelopServices/Authentication.js:239-278]()
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:370-462]()

## User Profile System

User profiles are managed through the `Profile` type and accessed via the `getUserProfile` method. Firebase stores authentication credentials while GDevelop's User API stores extended profile data including community links and preferences.

**Profile Type Definition:**

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | Unique identifier (matches Firebase UID) |
| `email` | `string` | User's email address |
| `username` | `?string` | Public display name |
| `description` | `?string` | User bio |
| `isCreator` | `boolean` | Whether user creates games |
| `isPlayer` | `boolean` | Whether user plays games |
| `communityLinks` | `CommunityLinks` | Social media and website links |
| `donateLink` | `?string` | User's donation link |
| `discordUsername` | `?string` | Discord username |
| `githubUsername` | `?string` | GitHub username |
| `appLanguage` | `?string` | Preferred interface language |

Profile editing is handled through the `EditProfileDialog` component and the `editUser` function, which updates both Firebase authentication data (for email changes) and GDevelop's User API (for profile fields).

Sources:
- [newIDE/app/src/Utils/GDevelopServices/Authentication.js:22-49]()
- [newIDE/app/src/Profile/EditProfileDialog.js:247-350]()
- [newIDE/app/src/Utils/GDevelopServices/User.js:152-165]()

## Authorization System

All GDevelop service API calls require authorization via a Firebase authentication token. The `Authentication.getAuthorizationHeader` method retrieves the current user's token, which is then passed to service API functions.

**Service API Endpoints:**

```mermaid
graph LR
    subgraph "API Configuration"
        GDevelopUserApi["GDevelopUserApi.baseUrl"] --> UserEndpoints["/user<br/>/user/{id}/badge<br/>/team"]
        GDevelopUsageApi["GDevelopUsageApi.baseUrl"] --> UsageEndpoints["/subscription-v2<br/>/limits<br/>/usage<br/>/redemption-code"]
        GDevelopAssetApi["GDevelopAssetApi.baseUrl"] --> AssetEndpoints["/asset-pack<br/>/asset<br/>/private-asset-pack"]
        GDevelopShopApi["GDevelopShopApi.baseUrl"] --> ShopEndpoints["/product<br/>/purchase"]
    end
```

The authorization flow works as follows:

1. `Authentication.getAuthorizationHeader()` calls Firebase's `currentUser.getIdToken()`
2. Returns token as `"Bearer {token}"`
3. This header is included in all API requests to GDevelop services
4. Backend validates the token and returns user-specific data

Sources:
- [newIDE/app/src/Utils/GDevelopServices/Authentication.js:544-551]()
- [newIDE/app/src/Profile/AuthenticatedUserProvider.js:273-275]()
- [newIDE/app/src/Utils/GDevelopServices/ApiConfigs.js]()

## Subscription Management

GDevelop implements a tiered subscription system managed through the `Subscription` type and accessed via `getUserSubscription`. Subscriptions control feature access through the `Capabilities` and `Quotas` systems.

**Subscription Type Structure:**

```mermaid
graph TD
    Subscription["Subscription type"] --> planId["planId: string | null"]
    Subscription --> pricingSystemId["pricingSystemId: string | null"]
    Subscription --> createdAt["createdAt: number"]
    Subscription --> updatedAt["updatedAt: number"]
    
    pricingSystemId --> StripeId["Stripe subscription ID"]
    pricingSystemId --> PayPalId["PayPal subscription ID"]
    pricingSystemId --> PurchaselyPlan["Mobile app store plan"]
    pricingSystemId --> RedemptionCode["REDEMPTION_CODE"]
    pricingSystemId --> ManuallyAdded["MANUALLY_ADDED"]
    pricingSystemId --> TeamMember["TEAM_MEMBER"]
    
    Subscription --> cancelAtPeriodEnd["cancelAtPeriodEnd?: boolean"]
    Subscription --> redemptionCodeValidUntil["redemptionCodeValidUntil?: number"]
```

**Subscription Plans:**

| Plan ID | Target Audience | Key Features |
|---------|----------------|--------------|
| `null` (Free) | Hobbyists | Basic features, limited cloud projects |
| `gdevelop_silver` | Indie developers | More cloud projects, exports |
| `gdevelop_gold` | Professional developers | Premium features, analytics |
| `gdevelop_education` | Teachers/Schools | Education-specific features |
| `gdevelop_startup` | Teams/Studios | Team collaboration, high limits |

Subscription changes are managed through `changeUserSubscription` and `getRedirectToCheckoutUrl` for purchasing new subscriptions.

Sources:
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:31-61]()
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:464-515]()
- [newIDE/app/src/Profile/Subscription/SubscriptionDialog.js:238-350]()

## Capabilities and Usage Limits

The `Limits` type returned by `getUserLimits` defines what features a user can access and their usage quotas. This controls feature availability throughout the IDE.

**Limits Type Structure:**

```mermaid
graph TD
    Limits["Limits type"] --> capabilities["capabilities: Capabilities"]
    Limits --> quotas["quotas: Quotas"]
    Limits --> credits["credits"]
    
    capabilities --> analytics["analytics"]
    capabilities --> cloudProjects["cloudProjects"]
    capabilities --> leaderboards["leaderboards"]
    capabilities --> multiplayer["multiplayer"]
    capabilities --> versionHistory["versionHistory"]
    capabilities --> ai["ai"]
    capabilities --> classrooms["classrooms?"]
    
    cloudProjects --> maximumCount["maximumCount: number"]
    cloudProjects --> canMaximumCountBeIncreased["canMaximumCountBeIncreased: boolean"]
    cloudProjects --> maximumGuestCollaborators["maximumGuestCollaboratorsPerProject: number"]
    
    quotas --> cordovaBuild["'cordova-build': Quota"]
    quotas --> aiGeneration["'ai-project-generation': Quota"]
    quotas --> askQuestion["'ask-question': Quota"]
    
    credits --> userBalance["userBalance: UserBalance"]
    credits --> prices["prices: UsagePrices"]
    credits --> purchasableQuantities["purchasableQuantities"]
```

**Quota Type:**

| Field | Type | Description |
|-------|------|-------------|
| `limitReached` | `boolean` | Whether user has hit the quota limit |
| `current` | `number` | Current usage count |
| `max` | `number` | Maximum allowed (or -1 for unlimited) |
| `period` | `'1day' \| '30days' \| '7days'` | Quota reset period |
| `resetsAt` | `?number` | Timestamp when quota resets |

Functions like `canUseCloudProjectHistory` and `shouldHideClassroomTab` check capabilities to control UI feature visibility.

Sources:
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:76-171]()
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:439-462]()
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:677-690]()

## Credits System

GDevelop uses a credits system for pay-per-use features. Credits are tracked via `UserBalance` and feature prices are defined in `UsagePrices`. Users can earn credits through badges or purchase them.

**Credits in Usage Limits:**

| Usage Type | Price in Credits | Description |
|------------|------------------|-------------|
| `'cordova-build'` | 50 | Android app builds |
| `'cordova-ios-build'` | 100 | iOS app builds |
| `'electron-build'` | 50 | Desktop app builds |
| `'featuring-basic'` | 500 | Basic game featuring |
| `'featuring-pro'` | 1000 | Professional game featuring |
| `'featuring-premium'` | 3000 | Premium game featuring |

**User Earnings:**

The `getUserEarningsBalance` function returns earnings from contributions (extensions, assets, etc.), which can be cashed out as credits or money via `cashOutUserEarnings`.

```typescript
type UserEarningsBalance = {
  userId: string;
  amountInMilliUSDs: number;
  amountInCredits: number;
  minAmountToCashoutInMilliUSDs: number;
  updatedAt: number;
}
```

Sources:
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:117-141]()
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:228-234]()
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:390-437]()

## Cloud Project Management

Cloud projects are stored on GDevelop's servers and accessed through the `CloudStorageProvider`. The `listUserCloudProjects` function fetches the user's cloud projects, which are displayed in the project manager and homepage.

**Cloud Project Type:**

```typescript
type CloudProjectWithUserAccessInfo = {
  id: string;
  name: string;
  createdAt: string;
  updatedAt: string;
  lastModifiedAt: string;
}
```

Cloud projects have a maximum count limit based on the user's subscription (defined in `capabilities.cloudProjects.maximumCount`). The `AuthenticatedUserProvider` uses a `RequestDeduplicator` to avoid redundant requests when fetching cloud projects.

**Cloud Project Operations:**

- **List projects:** `listUserCloudProjects(getAuthorizationHeader, userId)`
- **Create project:** `saveProject(project, fileMetadata)` in `CloudStorageProvider`
- **Open project:** `openProject(fileMetadata)` in `CloudStorageProvider`
- **Save project:** Auto-saved periodically, uses `CloudProjectWriter`
- **Version history:** Available for certain subscription tiers (`capabilities.versionHistory.enabled`)

Sources:
- [newIDE/app/src/Utils/GDevelopServices/Project.js]()
- [newIDE/app/src/Profile/AuthenticatedUserProvider.js:146-152]()
- [newIDE/app/src/Profile/AuthenticatedUserProvider.js:453-480]()
- [newIDE/app/src/ProjectsStorage/CloudStorageProvider]()

## Asset Store Integration

The asset store provides access to public and private game assets. Private assets require either purchase or subscription access, managed through `receivedAssetPacks` and `assetPackPurchases` in the authenticated user state.

**Asset Access Control:**

```mermaid
graph TD
    User["User requests asset"] --> CheckType["Check asset type"]
    CheckType --> Public["Public asset"]
    CheckType --> Private["Private asset"]
    
    Public --> AllowInstall["Allow installation"]
    
    Private --> CheckAccess["Check access"]
    CheckAccess --> CheckReceived["Check receivedAssetPacks"]
    CheckAccess --> CheckPurchase["Check assetPackPurchases"]
    CheckAccess --> CheckSubscription["Check subscription benefits"]
    
    CheckReceived --> HasAccess["Has access?"]
    CheckPurchase --> HasAccess
    CheckSubscription --> HasAccess
    
    HasAccess -->|Yes| AllowInstall
    HasAccess -->|No| PromptPurchase["Prompt purchase"]
```

**Asset Functions:**

- `listReceivedAssetPacks` - Assets user has received (gifts, purchases, etc.)
- `listReceivedAssetShortHeaders` - Individual assets user has access to
- `listUserPurchases` - Purchase history for asset packs
- `installAsset` - Installs asset into project with dependency resolution

Sources:
- [newIDE/app/src/Profile/AuthenticatedUserProvider.js:481-562]()
- [newIDE/app/src/Utils/GDevelopServices/Asset.js]()
- [newIDE/app/src/AssetStore]()

## UI Integration via Context

The `AuthenticatedUserContext` provides authenticated user state and methods to all UI components. Key components that consume this context include:

**Profile Management:**
- `ProfileDialog` - Main user profile view
- `EditProfileDialog` - Profile editing with form validation
- `LoginDialog` / `CreateAccountDialog` - Authentication dialogs
- `ProfileDetails` - Displays user info and social links

**Subscription Management:**
- `SubscriptionDialog` - Browse and purchase subscription plans
- `SubscriptionDetails` - Show current subscription status
- `SubscriptionChecker` - Verifies subscription requirements for features

**Asset Access:**
- Asset store components check `receivedAssetPacks` to determine access
- Purchase flows update user state via `onPurchaseSuccessful`

**Context Methods:**

```typescript
type AuthenticatedUser = {
  // State
  authenticated: boolean;
  profile: ?Profile;
  subscription: ?Subscription;
  limits: ?Limits;
  cloudProjects: ?Array<CloudProjectWithUserAccessInfo>;
  
  // Authentication actions
  onLogin: (form: LoginForm) => Promise<void>;
  onLogout: () => Promise<void>;
  onCreateAccount: (form: RegisterForm) => Promise<void>;
  
  // Data refresh methods
  onRefreshUserProfile: () => Promise<void>;
  onRefreshSubscription: () => Promise<void>;
  onRefreshLimits: () => Promise<void>;
  onCloudProjectsChanged: () => Promise<void>;
  
  // Dialog openers
  onOpenLoginDialog: () => void;
  onOpenEditProfileDialog: () => void;
  
  // Authorization
  getAuthorizationHeader: () => Promise<string>;
}
```

Sources:
- [newIDE/app/src/Profile/AuthenticatedUserContext.js:35-106]()
- [newIDE/app/src/Profile/ProfileDialog.js:34-148]()
- [newIDE/app/src/Profile/Subscription/SubscriptionDialog.js:203-217]()

## API Client Architecture

GDevelop's backend services are accessed through axios HTTP clients configured with base URLs from `ApiConfigs`. Each service has its own API module.

**API Client Configuration:**

```typescript
// Usage API
export const apiClient = axios.create({
  baseURL: GDevelopUsageApi.baseUrl,
});

// User API  
export const client = axios.create({
  baseURL: GDevelopUserApi.baseUrl,
});
```

**Key Service Modules:**

| Module | Base URL | Key Functions |
|--------|----------|---------------|
| `Usage.js` | `GDevelopUsageApi.baseUrl` | `getUserSubscription`, `getUserLimits`, `listSubscriptionPlans`, `redeemCode` |
| `User.js` | `GDevelopUserApi.baseUrl` | `getUserPublicProfile`, `getUserBadges`, `editUser`, `listRecommendations` |
| `Authentication.js` | `GDevelopUserApi.baseUrl` | `getUserProfile`, `updateEmail`, badge update methods |
| `Asset.js` | `GDevelopAssetApi.baseUrl` | `listReceivedAssetPacks`, `listReceivedAssetShortHeaders` |
| `Project.js` | Cloud storage base URL | `listUserCloudProjects` |
| `Shop.js` | `GDevelopShopApi.baseUrl` | `listUserPurchases` |

All service functions take `getAuthorizationHeader: () => Promise<string>` as their first parameter to authenticate requests.

Sources:
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:263-265]()
- [newIDE/app/src/Utils/GDevelopServices/User.js:204-206]()
- [newIDE/app/src/Utils/GDevelopServices/Authentication.js:360-389]()
- [newIDE/app/src/Utils/GDevelopServices/ApiConfigs.js]()

## State Management and Error Handling

The `AuthenticatedUserProvider` manages all user-related state and coordinates fetching from multiple service APIs. It implements several state management patterns:

**Request Deduplication:**

```typescript
_cloudProjectListingDeduplicator = new RequestDeduplicator<
  Array<CloudProjectWithUserAccessInfo>
>(listUserCloudProjects);
```

The `RequestDeduplicator` ensures only one in-flight request exists for cloud projects, preventing redundant API calls when multiple components request the same data.

**Parallel Data Fetching:**

When `_fetchUserProfile` is called, it fetches multiple pieces of user data in parallel without blocking:

1. `getUserUsages` - Usage history
2. `getUserSubscription` - Subscription status
3. `getUserLimits` - Capabilities and quotas
4. `getUserEarningsBalance` - Credit earnings
5. `listUserCloudProjects` - Cloud projects (deduplicated)
6. `listReceivedAssetPacks` - Owned assets
7. `getUserBadges` - Achievement badges
8. `listNotifications` - User notifications

Each request updates the state independently, allowing the UI to render partial data as it arrives.

**Authentication State Synchronization:**

The `Authentication` class uses Firebase's `onAuthStateChanged` to detect login/logout events:

```typescript
onAuthStateChanged(this.auth, user => {
  if (user) {
    this._onUserUpdateCallbacks.forEach(cb => cb());
  } else {
    this._onUserLogoutCallbacks.forEach(cb => cb());
  }
});
```

This ensures the user state stays synchronized with Firebase authentication state.

Sources:
- [newIDE/app/src/Profile/AuthenticatedUserProvider.js:146-152]()
- [newIDE/app/src/Profile/AuthenticatedUserProvider.js:351-680]()
- [newIDE/app/src/Utils/GDevelopServices/Authentication.js:143-159]()
- [newIDE/app/src/Utils/RequestDeduplicator.js]()

## Summary

GDevelop's Services and Authentication system provides a comprehensive framework for managing user identity, subscriptions, and access to various assets and features. The system integrates Firebase Authentication with custom backend services to deliver a seamless user experience while maintaining robust security and access controls.

This architecture enables GDevelop to offer tiered subscription plans, a credits system, an asset store, and other online services that enhance the game development experience for users at different levels, from hobbyists to professional teams.

---

# Page: Authentication and User Profiles

# Authentication and User Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- newIDE/app/src/AssetStore/AssetSwappingDialog.js
- newIDE/app/src/Profile/Achievement/UserAchievements.js
- newIDE/app/src/Profile/AuthenticatedUserContext.js
- newIDE/app/src/Profile/AuthenticatedUserProfileDetails.js
- newIDE/app/src/Profile/AuthenticatedUserProvider.js
- newIDE/app/src/Profile/ContributionsDetails.js
- newIDE/app/src/Profile/CreateAccountDialog.js
- newIDE/app/src/Profile/CreateAccountForm.js
- newIDE/app/src/Profile/EditProfileDialog.js
- newIDE/app/src/Profile/LoginDialog.js
- newIDE/app/src/Profile/LoginForm.js
- newIDE/app/src/Profile/ProfileDetails.js
- newIDE/app/src/Profile/ProfileDialog.js
- newIDE/app/src/Profile/Subscription/PlanCard.js
- newIDE/app/src/Profile/Subscription/SubscriptionDetails.js
- newIDE/app/src/Profile/Subscription/SubscriptionDialog.js
- newIDE/app/src/Profile/UsernameField.js
- newIDE/app/src/UI/LoaderModal.js
- newIDE/app/src/Utils/GDevelopServices/Authentication.js
- newIDE/app/src/Utils/GDevelopServices/Usage.js
- newIDE/app/src/Utils/GDevelopServices/User.js
- newIDE/app/src/fixtures/GDevelopServicesTestData/index.js
- newIDE/app/src/stories/componentStories/LoaderModal.stories.js
- newIDE/app/src/stories/componentStories/Profile/EditProfileDialog.stories.js
- newIDE/app/src/stories/componentStories/Profile/Subscription/SubscriptionDetails.stories.js
- newIDE/app/src/stories/componentStories/Profile/Subscription/SubscriptionDialog.stories.js
- newIDE/app/src/stories/componentStories/ProfileDetails.stories.js
- newIDE/app/src/stories/componentStories/TextField.stories.js

</details>



This document explains how GDevelop authenticates users and manages their profiles, subscriptions, and entitlements. The system uses Firebase Authentication for identity management and GDevelop's own backend APIs for profile data, subscription details, and usage limits.

## Overview

The authentication system in GDevelop integrates Firebase Authentication with GDevelop's User API and Usage API to provide a complete user management solution. The `AuthenticatedUserProvider` component orchestrates all authentication operations and maintains the user state throughout the application via `AuthenticatedUserContext`.

### High-Level Architecture

```mermaid
graph TD
    LoginDialog["LoginDialog<br/>CreateAccountDialog"] --> |"onLogin()<br/>onCreateAccount()"| AuthProvider["AuthenticatedUserProvider<br/>(Profile/AuthenticatedUserProvider.js)"]
    
    AuthProvider --> |"createFirebaseAccount()<br/>login()"| AuthClass["Authentication class<br/>(Utils/GDevelopServices/Authentication.js)"]
    
    AuthClass --> |"createUserWithEmailAndPassword()<br/>signInWithEmailAndPassword()"| FirebaseAuth["Firebase Authentication"]
    
    AuthClass --> |"POST /user<br/>GET /user/:id"| UserAPI["GDevelop User API<br/>(GDevelopUserApi.baseUrl)"]
    
    AuthProvider --> |"getUserSubscription()<br/>getUserLimits()<br/>getUserUsages()"| UsageAPI["Usage API<br/>(Utils/GDevelopServices/Usage.js)"]
    
    AuthProvider --> |"setState()"| Context["AuthenticatedUserContext<br/>(Profile/AuthenticatedUserContext.js)"]
    
    Context --> |"useContext()"| UIComponents["ProfileDialog<br/>MainFrame<br/>AssetStore"]
    
    style AuthProvider fill:#f9f9f9
    style AuthClass fill:#f9f9f9
    style Context fill:#f9f9f9
```

The authentication flow consists of:
1. **Firebase Authentication** - Handles user credentials and identity verification
2. **Authentication class** - Wraps Firebase API and manages GDevelop user creation
3. **AuthenticatedUserProvider** - Fetches and maintains all user-related data
4. **AuthenticatedUserContext** - Provides user state to React components

Sources:
- [newIDE/app/src/Profile/AuthenticatedUserProvider.js:113-278]()
- [newIDE/app/src/Utils/GDevelopServices/Authentication.js:124-159]()
- [newIDE/app/src/Profile/AuthenticatedUserContext.js:1-106]()

## Authentication Flow

### Login and Account Creation

```mermaid
sequenceDiagram
    participant User
    participant LoginDialog
    participant AuthProvider as AuthenticatedUserProvider
    participant AuthClass as Authentication
    participant Firebase as firebase/auth
    participant UserAPI as GDevelop User API

    User->>LoginDialog: Enter credentials
    LoginDialog->>AuthProvider: onLogin(form)
    AuthProvider->>AuthClass: login({email, password})
    AuthClass->>Firebase: loginProvider.loginWithEmailAndPassword()
    Firebase-->>AuthClass: userCredentials
    
    AuthProvider->>AuthProvider: _fetchUserProfile({resetState: true})
    AuthProvider->>AuthClass: getFirebaseUser()
    AuthClass->>Firebase: currentUser.reload()
    Firebase-->>AuthProvider: FirebaseUser
    
    AuthProvider->>UserAPI: GET /user/:uid
    UserAPI-->>AuthProvider: Profile
    
    AuthProvider->>AuthProvider: setState({authenticated: true, profile, ...})
    AuthProvider-->>LoginDialog: Success
    LoginDialog-->>User: Close dialog
```

The sequence for account creation is similar but includes an additional step:

1. `createFirebaseAccount()` creates the Firebase user via `createUserWithEmailAndPassword()`
2. `createUser()` posts to `POST /user` endpoint with username and preferences
3. `sendEmailVerification()` sends verification email to the user's address
4. Profile fetching proceeds as with login

Sources:
- [newIDE/app/src/Profile/AuthenticatedUserProvider.js:245-340]()
- [newIDE/app/src/Utils/GDevelopServices/Authentication.js:182-237]()
- [newIDE/app/src/Profile/LoginDialog.js:42-135]()
- [newIDE/app/src/Profile/CreateAccountDialog.js:108-227]()

### OAuth Provider Login

GDevelop supports login via OAuth providers (Google, Apple, GitHub):

```javascript
loginWithProvider = ({provider, signal}) => {
  // Calls loginProvider.loginOrSignupWithProvider()
  // which handles the OAuth flow
}
```

The `loginProvider` is set during initialization and can be different for Electron (using native OAuth) vs web (using Firebase's built-in OAuth).

Sources:
- [newIDE/app/src/Utils/GDevelopServices/Authentication.js:255-278]()
- [newIDE/app/src/LoginProvider]()

### AuthenticatedUser Type Structure

The `AuthenticatedUser` type defined in `AuthenticatedUserContext.js` combines data from multiple sources:

```mermaid
classDiagram
    class AuthenticatedUser {
        +boolean authenticated
        +FirebaseUser? firebaseUser
        +Profile? profile
        +string loginState
        +Badge[]? badges
        +Subscription? subscription
        +Limits? limits
        +Usages? usages
        +CloudProjectWithUserAccessInfo[]? cloudProjects
        +PrivateAssetPack[]? receivedAssetPacks
        +Purchase[]? gameTemplatePurchases
        +UserEarningsBalance? userEarningsBalance
        +Recommendation[]? recommendations
        +Notification[]? notifications
        +onLogin(LoginForm)
        +onLogout()
        +onCreateAccount(RegisterForm)
        +onEditProfile(EditUserChanges)
        +onRefreshSubscription()
        +getAuthorizationHeader() Promise~string~
    }
    
    class Profile {
        +string id
        +string email
        +string? username
        +string? description
        +boolean getGameStatsEmail
        +boolean getNewsletterEmail
        +string? appLanguage
        +boolean isCreator
        +boolean isPlayer
        +boolean isEmailAutogenerated
        +string? donateLink
        +string? discordUsername
        +string? githubUsername
        +CommunityLinks? communityLinks
    }
    
    class Subscription {
        +string userId
        +string? planId
        +number createdAt
        +number updatedAt
        +string? pricingSystemId
        +string? stripeSubscriptionId
        +string? paypalSubscriptionId
        +boolean? cancelAtPeriodEnd
        +string? redemptionCode
        +number? redemptionCodeValidUntil
        +boolean? benefitsFromEducationPlan
    }
    
    class Limits {
        +Quotas quotas
        +Capabilities capabilities
        +Credits credits
    }
    
    class Capabilities {
        +analytics object
        +cloudProjects object
        +leaderboards object
        +multiplayer object
        +versionHistory object
        +ai object
    }
    
    class Quotas {
        +cordova-build Quota
        +ai-project-generation Quota
        +ask-question Quota
    }
    
    AuthenticatedUser *-- Profile
    AuthenticatedUser *-- Subscription
    AuthenticatedUser *-- Limits
    Limits *-- Capabilities
    Limits *-- Quotas
```

All nullable fields (`?`) are `null` when the user is not authenticated or data is loading. The `loginState` field tracks authentication progress: `null`, `'loggingIn'`, or `'done'`.

Sources:
- [newIDE/app/src/Profile/AuthenticatedUserContext.js:35-106]()
- [newIDE/app/src/Utils/GDevelopServices/Authentication.js:22-49]()
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:31-61]()
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:76-118]()

## User Profile Management

### Profile UI Components

```mermaid
graph TD
    MainFrame["MainFrame"] --> |"openProfileDialog()"| ProfileDialog["ProfileDialog<br/>(Profile/ProfileDialog.js)"]
    
    ProfileDialog --> AuthUserProfileDetails["AuthenticatedUserProfileDetails<br/>(shows email verification banner)"]
    ProfileDialog --> SubscriptionDetails["SubscriptionDetails<br/>(shows subscription plan)"]
    ProfileDialog --> ContributionsDetails["ContributionsDetails<br/>(user extensions/examples)"]
    ProfileDialog --> UserAchievements["UserAchievements<br/>(Achievement/UserAchievements.js)"]
    
    AuthUserProfileDetails --> ProfileDetails["ProfileDetails<br/>(Profile/ProfileDetails.js)"]
    
    ProfileDetails --> |"onOpenEditProfileDialog()"| EditProfileDialog["EditProfileDialog<br/>(Profile/EditProfileDialog.js)"]
    ProfileDetails --> |"onOpenChangeEmailDialog()"| ChangeEmailDialog["ChangeEmailDialog<br/>(Profile/ChangeEmailDialog.js)"]
    
    EditProfileDialog --> UsernameField["UsernameField<br/>(validates availability)"]
    EditProfileDialog --> CommunityLinkLine["CommunityLinkLine<br/>(social media links)"]
    EditProfileDialog --> CommunityLinkWithFollow["CommunityLinkWithFollow<br/>(claim rewards)"]
    
    style ProfileDialog fill:#f9f9f9
    style EditProfileDialog fill:#f9f9f9
```

**Key Components:**
- `ProfileDialog` - Main entry point, uses `AuthenticatedUserContext` to get user data
- `ProfileDetails` - Displays avatar (from Gravatar), username, bio, social links
- `EditProfileDialog` - Form for editing profile with validation and social reward claiming
- `SubscriptionDetails` - Shows current plan and manage subscription button

Sources:
- [newIDE/app/src/Profile/ProfileDialog.js:34-286]()
- [newIDE/app/src/Profile/ProfileDetails.js:57-416]()
- [newIDE/app/src/Profile/EditProfileDialog.js:247-800]()
- [newIDE/app/src/Profile/AuthenticatedUserProfileDetails.js:12-61]()

### Profile Fields and Validation

| Field | Type | Validation | API Endpoint |
|-------|------|------------|--------------|
| `username` | string? | Alphanumeric, hyphens, underscores (3-20 chars), must be unique | `GET /username-availability` |
| `description` | string? | Plain text (max 150 chars) | - |
| `email` | string | Firebase manages validation, must be verified | Firebase Auth |
| `discordUsername` | string? | Optional, used for Discord role sync | `POST /user/:id/action/sync-discord-username` |
| `githubUsername` | string? | Optional, used for GitHub star badge | `POST /user/:id/action/update-github-star` |
| `donateLink` | string? | Must be valid URL format | - |
| `communityLinks.*` | string? | Platform-specific format validation | - |
| `getGameStatsEmail` | boolean | Opt-in for game analytics emails | - |
| `getNewsletterEmail` | boolean | Opt-in for newsletter | - |

**Username Validation:**
The `UsernameField` component validates username availability in real-time using debounced API calls to `getUsernameAvailability()`.

**Community Links:**
Each community link type has its own validation rules defined in `communityLinksConfig`:
- Twitter/TikTok usernames must match `^[a-zA-Z0-9_]+$`
- Website links must be valid URLs
- Discord server links must be valid Discord invite URLs

Sources:
- [newIDE/app/src/Profile/UsernameField.js:19-112]()
- [newIDE/app/src/Utils/GDevelopServices/User.js:48-59]()
- [newIDE/app/src/Utils/GDevelopServices/User.js:602-687]()
- [newIDE/app/src/Profile/EditProfileDialog.js:322-348]()

### Profile Edit Flow

```mermaid
sequenceDiagram
    participant User
    participant EditProfileDialog
    participant AuthProvider as AuthenticatedUserProvider
    participant UserAPI as GDevelop User API
    
    User->>EditProfileDialog: Update profile fields
    EditProfileDialog->>EditProfileDialog: Validate username availability
    EditProfileDialog->>UserAPI: GET /username-availability?username=...
    UserAPI-->>EditProfileDialog: {isAvailable: true}
    
    User->>EditProfileDialog: Click "Apply"
    EditProfileDialog->>AuthProvider: onEditProfile(changes)
    AuthProvider->>AuthProvider: _doEdit(changes)
    
    Note over AuthProvider: Disable auto profile refresh
    AuthProvider->>UserAPI: editUser(authHeader, userId, changes)
    UserAPI->>UserAPI: PATCH /user/:userId
    UserAPI-->>AuthProvider: Success
    
    AuthProvider->>AuthProvider: _fetchUserProfile()
    Note over AuthProvider: Re-enable auto profile refresh
    
    AuthProvider-->>EditProfileDialog: Success
    EditProfileDialog->>EditProfileDialog: Close dialog
```

The `_doEdit()` method temporarily disables automatic profile updates during the edit operation to prevent race conditions:

```javascript
this._automaticallyUpdateUserProfile = false;
await editUser(...);
await this._fetchUserProfile();
this._automaticallyUpdateUserProfile = true;
```

Sources:
- [newIDE/app/src/Profile/EditProfileDialog.js:398-468]()
- [newIDE/app/src/Profile/AuthenticatedUserProvider.js:391-443]()
- [newIDE/app/src/Utils/GDevelopServices/User.js:475-550]()

## Subscription System

### Subscription Plans

GDevelop uses a `Subscription` object that tracks the user's current plan:

| Plan ID | Target Audience | Pricing Systems |
|---------|----------------|-----------------|
| `null` | No subscription | N/A |
| `gdevelop_silver` | Individual creators | Monthly/Yearly |
| `gdevelop_gold` | Individual creators | Monthly/Yearly |
| `gdevelop_startup` | Teams/Studios | Monthly/Yearly |
| `gdevelop_education` | Teachers | Per-seat (5-300 seats) |

Each subscription has a `pricingSystemId` that identifies how it was purchased:
- Regular pricing system IDs (e.g., `'silver_1month_499EUR'`)
- `'REDEMPTION_CODE'` - Subscription via redemption code
- `'MANUALLY_ADDED'` - Manually granted by GDevelop team
- `'TEAM_MEMBER'` - Inherited from education plan membership
- `'PURCHASELY_*'` - Mobile app store subscriptions

**Subscription API Endpoints:**
- `GET /subscription-v2?userId=...` - Get user's subscription
- `POST /subscription-v2` - Change/cancel subscription
- `GET /subscription-plan` - List available plans
- `GET /subscription-plan-pricing-system/:id` - Get pricing details

Sources:
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:31-61]()
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:202-229]()
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:467-518]()
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:270-282]()

### Limits, Capabilities, and Quotas

The `Limits` object returned by `GET /limits?userId=...` defines what a user can do:

```mermaid
graph TD
    Limits["Limits<br/>(from GET /limits)"] --> Capabilities["capabilities"]
    Limits --> Quotas["quotas"]
    Limits --> Credits["credits"]
    
    Capabilities --> Analytics["analytics<br/>{sessions, players, retention}"]
    Capabilities --> CloudProjects["cloudProjects<br/>{maximumCount}"]
    Capabilities --> Leaderboards["leaderboards<br/>{maximumCountPerGame}"]
    Capabilities --> Multiplayer["multiplayer<br/>{lobbiesCount, maxPlayersPerLobby}"]
    Capabilities --> VersionHistory["versionHistory<br/>{enabled, retentionDays}"]
    Capabilities --> AI["ai<br/>{availablePresets}"]
    Capabilities --> Classrooms["classrooms?<br/>(education plan specific)"]
    
    Quotas --> CordovaBuild["cordova-build<br/>{current, max, period}"]
    Quotas --> AIGen["ai-project-generation<br/>{current, max, limitReached}"]
    Quotas --> AskQuestion["ask-question<br/>{current, max}"]
    
    Credits --> UserBalance["userBalance<br/>{amount}"]
    Credits --> Prices["prices<br/>{cordova-build: 50 credits}"]
    Credits --> PurchasableQty["purchasableQuantities"]
    
    style Limits fill:#f9f9f9
    style Capabilities fill:#f9f9f9
    style Quotas fill:#f9f9f9
```

**Capabilities** are binary features (enabled/disabled) or numeric limits:
- `capabilities.analytics.sessions` - Can view session analytics
- `capabilities.cloudProjects.maximumCount` - Max number of cloud projects (e.g., 3 for free, 50 for Silver)
- `capabilities.classrooms?.showClassroomTab` - Education plan specific feature

**Quotas** are time-bound usage counters:
- `quotas['cordova-build']` - Android/iOS builds per period (e.g., 2/30days for free)
- Each quota has `current`, `max`, `limitReached`, `period`, and optional `resetsAt`

**Credits System:**
- Users earn credits through achievements and purchases
- Credits can be spent on one-time services (builds, AI generation, featuring)
- Prices defined per usage type (e.g., 50 credits for Android build)

Sources:
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:76-118]()
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:146-174]()
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:120-144]()
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:442-465]()

### Subscription Purchase and Cancellation

```mermaid
sequenceDiagram
    participant User
    participant SubscriptionDialog
    participant AuthProvider
    participant UsageAPI as Usage API
    participant StripeCheckout as Stripe Checkout
    
    User->>SubscriptionDialog: Click plan card
    SubscriptionDialog->>SubscriptionDialog: buyUpdateOrCancelPlan(pricingSystem)
    
    alt No existing subscription
        SubscriptionDialog->>StripeCheckout: Window.openExternalURL(getRedirectToCheckoutUrl())
        Note over StripeCheckout: User completes payment
        StripeCheckout->>UsageAPI: Webhook creates subscription
        User->>AuthProvider: Returns to app
        AuthProvider->>UsageAPI: GET /subscription-v2
        UsageAPI-->>AuthProvider: subscription with planId
    else Cancel subscription
        SubscriptionDialog->>User: showConfirmation()
        User->>SubscriptionDialog: Confirm
        SubscriptionDialog->>SubscriptionDialog: Open CancelReasonDialog
        User->>SubscriptionDialog: Provide reasons
        SubscriptionDialog->>UsageAPI: POST /subscription-v2 {planId: null}
        UsageAPI-->>SubscriptionDialog: Updated subscription
        SubscriptionDialog->>AuthProvider: onRefreshSubscription()
    else Change subscription
        SubscriptionDialog->>UsageAPI: changeUserSubscription(planId: null, cancelImmediately: true)
        UsageAPI-->>SubscriptionDialog: Cancelled
        SubscriptionDialog->>StripeCheckout: Redirect to new checkout
    end
```

**Key Functions:**
- `getRedirectToCheckoutUrl()` - Builds Stripe checkout URL with pricing system ID, user ID, and email
- `changeUserSubscription()` - Cancels subscription via `POST /subscription-v2` with `cancelImmediately` flag
- `hasValidSubscriptionPlan()` - Checks if subscription has a valid `planId` and hasn't expired

**Redemption Codes:**
Users can also activate subscriptions via redemption codes:
- `redeemCode()` calls `POST /redemption-code/action/redeem-code`
- Sets `pricingSystemId` to `'REDEMPTION_CODE'`
- Subscription expires when `redemptionCodeValidUntil` timestamp passes

Sources:
- [newIDE/app/src/Profile/Subscription/SubscriptionDialog.js:238-350]()
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:617-637]()
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:488-518]()
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:639-660]()
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:538-551]()

## Achievements and Badges

### Badge System Structure

```mermaid
graph LR
    Achievement["Achievement<br/>(stored in backend)"] --> |"user unlocks"| Badge["Badge<br/>(user-specific)"]
    
    Achievement --> |"properties"| AchievementProps["id: string<br/>type: string<br/>rewardValueInCredits?: number"]
    
    Badge --> |"properties"| BadgeProps["userId: string<br/>achievementId: string<br/>unlockedAt: string<br/>seen: boolean"]
    
    Badge --> |"triggers"| CreditReward["Credit Reward<br/>(added to userBalance)"]
    
    style Achievement fill:#f9f9f9
    style Badge fill:#f9f9f9
```

**Achievement Types:**
- Social media achievements (`'github-star'`, `'twitter-follow'`, `'youtube-subscription'`, `'tiktok-follow'`)
- Contribution achievements (for creating extensions or examples)
- Tutorial achievements (for completing guided lessons)

**API Endpoints:**
- `GET /achievement` - List all available achievements
- `GET /user/:id/badge` - Get user's unlocked badges
- `POST /badge/action/mark-as-seen` - Mark badges as seen (removes notification dot)

Sources:
- [newIDE/app/src/Utils/GDevelopServices/Badge.js:10-35]()
- [newIDE/app/src/Utils/GDevelopServices/User.js:226-232]()
- [newIDE/app/src/Utils/GDevelopServices/Badge.js:37-70]()

### Social Media Achievement Claiming

The `EditProfileDialog` includes `CommunityLinkWithFollow` components for claiming social media achievements:

```mermaid
sequenceDiagram
    participant User
    participant EditProfileDialog
    participant AuthClass as Authentication
    participant UserAPI as User API
    participant BadgeAPI as Badge API
    
    User->>EditProfileDialog: Enter githubUsername
    User->>EditProfileDialog: Click "Claim" button
    EditProfileDialog->>AuthClass: updateGitHubStar()
    AuthClass->>UserAPI: POST /user/:id/action/update-github-star
    UserAPI->>UserAPI: Verify user starred repo
    
    alt Repository starred
        UserAPI->>BadgeAPI: Create badge
        BadgeAPI->>BadgeAPI: Add credits to user balance
        UserAPI-->>EditProfileDialog: {code: 'github-star/badge-given'}
        EditProfileDialog->>User: Show success + credits added
    else Not starred
        UserAPI-->>EditProfileDialog: {code: 'github-star/repository-not-starred'}
        EditProfileDialog->>User: Show error message
    else Already claimed
        UserAPI-->>EditProfileDialog: {code: 'github-star/badge-already-given'}
        EditProfileDialog->>User: Button shows "Credits given"
    end
```

Each social media achievement follows the same pattern but with different verification methods:
- GitHub: Checks if user starred `4ian/GDevelop` repo
- Twitter: Checks if user follows `@GDevelopApp`
- YouTube: Checks if user subscribed to GDevelop channel
- TikTok: Checks if user follows `@gdevelop`

Sources:
- [newIDE/app/src/Profile/EditProfileDialog.js:90-207]()
- [newIDE/app/src/Utils/GDevelopServices/Authentication.js:391-495]()
- [newIDE/app/src/Utils/GDevelopServices/User.js:602-687]()

## AuthenticatedUserProvider Implementation

### Provider Lifecycle

The `AuthenticatedUserProvider` class component manages the entire authentication lifecycle:

```mermaid
graph TD
    ComponentDidMount["componentDidMount()"] --> WaitForFirebase["authentication.waitForInitialAuthCheck()"]
    WaitForFirebase --> InitUser["_initializeAuthenticatedUser()"]
    InitUser --> AddListeners["Add Firebase listeners<br/>(onUserLogoutListener, onUserUpdateListener)"]
    
    AddListeners --> CheckSync["Check auth state synchronously<br/>getFirebaseUserSync()"]
    
    CheckSync --> |"User exists"| FetchProfile["_fetchUserProfile({resetState: true})"]
    CheckSync --> |"No user"| MarkLoggedOut["_markAuthenticatedUserAsLoggedOut()"]
    
    FetchProfile --> ReloadFirebase["_reloadFirebaseProfile()"]
    ReloadFirebase --> ParallelFetch["Fetch data in parallel"]
    
    ParallelFetch --> FetchUserAPI["getUserProfile()"]
    ParallelFetch --> FetchSubscription["getUserSubscription()"]
    ParallelFetch --> FetchLimits["getUserLimits()"]
    ParallelFetch --> FetchUsages["getUserUsages()"]
    ParallelFetch --> FetchBadges["getUserBadges()"]
    ParallelFetch --> FetchCloudProjects["listUserCloudProjects()"]
    ParallelFetch --> FetchAssetPacks["listReceivedAssetPacks()"]
    ParallelFetch --> FetchPurchases["listUserPurchases()"]
    ParallelFetch --> FetchNotifications["listNotifications()"]
    
    ParallelFetch --> UpdateState["setState({authenticated: true, profile, ...})"]
    MarkLoggedOut --> LoadDefaults["listDefaultRecommendations()"]
    
    style ComponentDidMount fill:#f9f9f9
    style FetchProfile fill:#f9f9f9
    style UpdateState fill:#f9f9f9
```

**Key Methods:**
- `_initializeAuthenticatedUser()` - Sets up callbacks (onLogin, onLogout, etc.) in state
- `_fetchUserProfile()` - Orchestrates all profile data fetching
- `_markAuthenticatedUserAsLoggedOut()` - Resets state when user logs out
- `_doLogin()`, `_doCreateAccount()`, `_doEdit()` - Handle user actions

**Firebase Initialization:**
The provider waits for Firebase's initial auth check (`waitForInitialAuthCheck()`) before accessing `currentUser`. This prevents race conditions where the user state is checked before Firebase has finished initializing.

Sources:
- [newIDE/app/src/Profile/AuthenticatedUserProvider.js:154-212]()
- [newIDE/app/src/Profile/AuthenticatedUserProvider.js:214-278]()
- [newIDE/app/src/Profile/AuthenticatedUserProvider.js:351-680]()
- [newIDE/app/src/Utils/GDevelopServices/Authentication.js:129-159]()

### Parallel Data Fetching Strategy

The `_fetchUserProfile()` method fetches user data in parallel to minimize wait time:

```javascript
// All API calls start simultaneously (not awaited)
getUserUsages(...).then(usages => this.setState({...}));
getUserSubscription(...).then(subscription => this.setState({...}));
getUserLimits(...).then(limits => this.setState({...}));
// ... etc

// Only the profile itself is awaited
const userProfile = await authentication.getUserProfile(...);
this.setState({profile: userProfile, loginState: 'done'});
```

This pattern ensures:
1. UI shows profile data as soon as possible (before other data loads)
2. Individual fetch failures don't block the entire operation
3. State updates happen incrementally as data arrives

**Error Handling:**
Each fetch operation has its own try-catch block that logs errors but doesn't throw, allowing other fetches to complete successfully.

**Deduplication:**
Cloud project fetching uses `RequestDeduplicator` to prevent duplicate API calls when multiple components request the same data simultaneously.

Sources:
- [newIDE/app/src/Profile/AuthenticatedUserProvider.js:398-629]()
- [newIDE/app/src/Profile/AuthenticatedUserProvider.js:146-152]()
- [newIDE/app/src/Utils/RequestDeduplicator.js]()

### Refresh Methods

The provider exposes methods to refresh specific data types independently:

| Method | API Called | Use Case |
|--------|-----------|----------|
| `onRefreshUserProfile()` | `getUserProfile()`, then all parallel fetches | After profile edit |
| `onRefreshSubscription()` | `getUserSubscription()`, `getUserUsages()`, `getUserLimits()` | After subscription change |
| `onRefreshLimits()` | `getUserLimits()` | After quota usage (e.g., build completed) |
| `onRefreshFirebaseProfile()` | `currentUser.reload()` | After email verification |
| `onRefreshBadges()` | `getUserBadges()`, `getAchievements()` | After claiming social reward |
| `onRefreshNotifications()` | `listNotifications()` | Polled every 10 minutes |

These methods are exposed through `AuthenticatedUserContext` and can be called by any component.

Sources:
- [newIDE/app/src/Profile/AuthenticatedUserProvider.js:246-276]()
- [newIDE/app/src/Profile/AuthenticatedUserProvider.js:682-786]()
- [newIDE/app/src/Profile/AuthenticatedUserProvider.js:788-842]()

## Backend API Integration

### API Endpoints Reference

**User API** (`GDevelopUserApi.baseUrl`):
| Endpoint | Method | Purpose | Authorization |
|----------|--------|---------|---------------|
| `/user` | POST | Create new user profile | Bearer token |
| `/user/:id` | GET | Get user profile | Bearer token |
| `/user/:id` | PATCH | Update user profile | Bearer token |
| `/user-public-profile/:id` | GET | Get public profile (no auth) | None |
| `/user-public-profile/search` | GET | Search users by username | None |
| `/username-availability` | GET | Check if username is available | None |
| `/user/:id/badge` | GET | Get user's badges | None |
| `/user/:id/action/update-github-star` | POST | Claim GitHub star badge | Bearer token |
| `/user/:id/action/update-twitter-follow` | POST | Claim Twitter follow badge | Bearer token |
| `/recommendation` | GET | Get personalized recommendations | Bearer token |

**Usage API** (`GDevelopUsageApi.baseUrl`):
| Endpoint | Method | Purpose | Authorization |
|----------|--------|---------|---------------|
| `/subscription-v2` | GET | Get user subscription | Bearer token |
| `/subscription-v2` | POST | Change/cancel subscription | Bearer token |
| `/limits` | GET | Get user limits and capabilities | Bearer token |
| `/usage` | GET | Get user usages history | Bearer token |
| `/subscription-plan` | GET | List available subscription plans | None (or Bearer for personalized) |
| `/subscription-plan-pricing-system/:id` | GET | Get pricing system details | None |
| `/redemption-code/action/redeem-code` | POST | Redeem a code | Bearer token |
| `/user-earnings-balance` | GET | Get user's credit balance | Bearer token |
| `/upload-options/signed-url` | POST | Get S3 signed URL for uploads | None |

Sources:
- [newIDE/app/src/Utils/GDevelopServices/User.js:204-687]()
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:266-765]()
- [newIDE/app/src/Utils/GDevelopServices/ApiConfigs.js]()

### Authorization Header

All authenticated API calls use Firebase ID tokens:

```javascript
// In Authentication class
getAuthorizationHeader = async (): Promise<string> => {
  const { currentUser } = this.auth;
  if (!currentUser) throw new Error('User is not authenticated.');
  
  const token = await currentUser.getIdToken();
  return `Bearer ${token}`;
};
```

This method is exposed through `AuthenticatedUserContext.getAuthorizationHeader` and passed to all API functions:

```javascript
// Usage example
const profile = await getUserProfile(
  authenticatedUser.getAuthorizationHeader
);
```

The backend validates this token to identify the user and check permissions.

Sources:
- [newIDE/app/src/Utils/GDevelopServices/Authentication.js:601-611]()
- [newIDE/app/src/Profile/AuthenticatedUserContext.js:104]()
- [newIDE/app/src/Utils/GDevelopServices/User.js:475-550]()

## UI Components

The authentication and profile system provides various UI components for user interaction:

1. **UserChip** - Displays the current user's avatar and name in the app header
2. **LoginDialog** - For user login
3. **CreateAccountDialog** - For account creation
4. **ProfileDialog** - For viewing and managing the user profile
5. **EditProfileDialog** - For editing profile details
6. **SubscriptionDialog** - For managing subscriptions

These components use the `AuthenticatedUserContext` to access and update user data.

Sources:
- newIDE/app/src/UI/User/UserChip.js:49-112
- newIDE/app/src/Profile/ProfileDialog.js:31-154
- newIDE/app/src/Profile/EditProfileDialog.js:248-465

## Conclusion

The authentication and profile system in GDevelop provides a comprehensive solution for user management, authentication, and subscription handling. It integrates with Firebase Authentication for identity management and uses GDevelop's own APIs for user-specific data and features. The system is designed to be resilient, handling errors gracefully and providing a consistent user experience.

---

# Page: Subscriptions and Usage Limits

# Subscriptions and Usage Limits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- newIDE/app/src/AssetStore/AssetSwappingDialog.js
- newIDE/app/src/Profile/Achievement/UserAchievements.js
- newIDE/app/src/Profile/AuthenticatedUserContext.js
- newIDE/app/src/Profile/AuthenticatedUserProfileDetails.js
- newIDE/app/src/Profile/AuthenticatedUserProvider.js
- newIDE/app/src/Profile/ContributionsDetails.js
- newIDE/app/src/Profile/CreateAccountDialog.js
- newIDE/app/src/Profile/CreateAccountForm.js
- newIDE/app/src/Profile/EditProfileDialog.js
- newIDE/app/src/Profile/LoginDialog.js
- newIDE/app/src/Profile/LoginForm.js
- newIDE/app/src/Profile/ProfileDetails.js
- newIDE/app/src/Profile/ProfileDialog.js
- newIDE/app/src/Profile/Subscription/PlanCard.js
- newIDE/app/src/Profile/Subscription/SubscriptionDetails.js
- newIDE/app/src/Profile/Subscription/SubscriptionDialog.js
- newIDE/app/src/Profile/UsernameField.js
- newIDE/app/src/UI/LoaderModal.js
- newIDE/app/src/Utils/GDevelopServices/Authentication.js
- newIDE/app/src/Utils/GDevelopServices/Usage.js
- newIDE/app/src/Utils/GDevelopServices/User.js
- newIDE/app/src/fixtures/GDevelopServicesTestData/index.js
- newIDE/app/src/stories/componentStories/LoaderModal.stories.js
- newIDE/app/src/stories/componentStories/Profile/EditProfileDialog.stories.js
- newIDE/app/src/stories/componentStories/Profile/Subscription/SubscriptionDetails.stories.js
- newIDE/app/src/stories/componentStories/Profile/Subscription/SubscriptionDialog.stories.js
- newIDE/app/src/stories/componentStories/ProfileDetails.stories.js
- newIDE/app/src/stories/componentStories/TextField.stories.js

</details>



This document describes the subscription management system and usage limits in GDevelop. It covers how user subscription plans (free, silver, gold, startup, education) are represented, how they are managed through the backend APIs, and how usage limits and capabilities are enforced based on subscription tier.

For information about user authentication and profiles, see [Authentication and User Profiles](#6.1). For information about the Extension and Asset Store, see [Extension and Asset Store](#6.3).

---

## Overview

The subscription and usage limits system controls access to premium features in GDevelop. Users can subscribe to different plans (Silver, Gold, Startup, Education) through various payment systems (Stripe, PayPal, Purchasely), redeem promotional codes, or be granted subscriptions manually or as team members. Each subscription tier grants specific capabilities (e.g., number of cloud projects, analytics features, leaderboard customization) and quotas (e.g., number of builds per month).

The system consists of three main components:
1. **Subscription data**: Information about the user's active subscription plan and how it was acquired
2. **Limits and capabilities**: What features and resources the user can access based on their subscription
3. **Subscription management**: APIs and UI for purchasing, upgrading, canceling, and redeeming subscriptions

**Sources**: [newIDE/app/src/Utils/GDevelopServices/Usage.js:1-761]()

---

## Core Data Structures

### Subscription Type

The `Subscription` type represents a user's active subscription:

```mermaid
graph TB
    Subscription["Subscription"]
    Subscription --> planId["planId: string | null<br/>(e.g., 'gdevelop_silver', 'gdevelop_gold')"]
    Subscription --> pricingSystemId["pricingSystemId: string | null<br/>(e.g., 'silver_1month_499EUR'<br/>or 'REDEMPTION_CODE')"]
    Subscription --> timestamps["createdAt, updatedAt: number"]
    Subscription --> stripe["stripeSubscriptionId?<br/>stripeCustomerId?"]
    Subscription --> paypal["paypalSubscriptionId?<br/>paypalPayerId?"]
    Subscription --> purchasely["purchaselyPlan?: string"]
    Subscription --> redemption["redemptionCode?<br/>redemptionCodeValidUntil?"]
    Subscription --> cancel["cancelAtPeriodEnd?: boolean<br/>cancelReasons?: CancelReasons"]
    Subscription --> education["benefitsFromEducationPlan?: boolean<br/>isTeacher?: boolean"]
```

**Sources**: [newIDE/app/src/Utils/GDevelopServices/Usage.js:31-61]()

### Limits Structure

The `Limits` type defines what a user can do based on their subscription:

```mermaid
graph TB
    Limits["Limits"]
    Limits --> capabilities["capabilities: Capabilities"]
    Limits --> quotas["quotas: Quotas"]
    Limits --> credits["credits: {userBalance, prices, purchasableQuantities}"]
    
    capabilities --> analytics["analytics:<br/>sessions, players, retention,<br/>sessionsTimeStats, platforms"]
    capabilities --> cloudProjects["cloudProjects:<br/>maximumCount,<br/>canMaximumCountBeIncreased,<br/>maximumGuestCollaboratorsPerProject"]
    capabilities --> leaderboards["leaderboards:<br/>maximumCountPerGame,<br/>themeCustomizationCapabilities,<br/>canUseCustomCss"]
    capabilities --> multiplayer["multiplayer:<br/>lobbiesCount,<br/>maxPlayersPerLobby,<br/>themeCustomizationCapabilities"]
    capabilities --> other["versionHistory,<br/>ai,<br/>classrooms,<br/>privateTutorials"]
    
    quotas --> quotaEntry["Quota:<br/>limitReached, current, max,<br/>period ('1day' | '30days' | '7days'),<br/>resetsAt"]
```

**Key capabilities**:
- `analytics`: Access to analytics data (sessions, player counts, retention, etc.)
- `cloudProjects`: Number of cloud projects allowed and collaboration settings
- `leaderboards`: Number of leaderboards and customization options
- `multiplayer`: Lobby limits and player counts
- `versionHistory`: Access to version history features
- `ai`: Available AI presets
- `classrooms`: Education-specific UI customizations

**Key quotas** (indexed by usage type):
- `cordova-build`: Number of mobile builds per period
- `ai-project-generation`: Number of AI project generations
- `ask-question`: Number of AI questions

**Sources**: [newIDE/app/src/Utils/GDevelopServices/Usage.js:73-171](), [newIDE/app/src/fixtures/GDevelopServicesTestData/index.js:353-412]()

### Subscription Plans and Pricing

```mermaid
graph TB
    SubscriptionPlan["SubscriptionPlan"]
    SubscriptionPlan --> id["id: string<br/>(e.g., 'gdevelop_silver')"]
    SubscriptionPlan --> isLegacy["isLegacy: boolean"]
    SubscriptionPlan --> names["nameByLocale,<br/>descriptionByLocale,<br/>bulletPointsByLocale"]
    SubscriptionPlan --> features["fullFeatures:<br/>Array of feature definitions"]
    SubscriptionPlan --> targetAudiences["targetAudiences:<br/>['CASUAL' | 'PRO' | 'EDUCATION']"]
    
    PricingSystem["SubscriptionPlanPricingSystem"]
    PricingSystem --> pricingId["id: string<br/>(e.g., 'silver_1month_499EUR')"]
    PricingSystem --> pricingPlanId["planId: string"]
    PricingSystem --> period["period: 'week' | 'month' | 'year'"]
    PricingSystem --> pricing["amountInCents: number<br/>currency: 'EUR' | 'USD'<br/>periodCount: number"]
    PricingSystem --> perUser["isPerUser?: true"]
    
    SubscriptionPlan -.->|"has many"| PricingSystem
```

A `SubscriptionPlan` defines a subscription tier (Silver, Gold, etc.) with localized names and feature descriptions. Each plan has multiple `SubscriptionPlanPricingSystem` entries representing different payment options (monthly, yearly, different currencies).

**Sources**: [newIDE/app/src/Utils/GDevelopServices/Usage.js:173-226]()

---

## Subscription Types and Sources

GDevelop supports multiple ways to acquire a subscription, identified by the `pricingSystemId`:

| Pricing System Type | Description | Can Find Price in GDevelop? |
|---------------------|-------------|------------------------------|
| Regular (Stripe/PayPal) | Standard subscription purchased through GDevelop's checkout | ✓ Yes |
| `REDEMPTION_CODE` | Subscription activated via promotional code | ✗ No |
| `MANUALLY_ADDED` | Subscription granted manually by GDevelop staff | ✗ No |
| `TEAM_MEMBER` | Subscription inherited from team membership | ✗ No |
| `PURCHASELY_*` | Mobile app store subscription (iOS/Android) | ✗ No |

The function `canPriceBeFoundInGDevelopPrices` determines whether a subscription's pricing information should be fetched from the GDevelop pricing systems:

**Sources**: [newIDE/app/src/Utils/GDevelopServices/Usage.js:267-279](), [newIDE/app/src/Profile/Subscription/SubscriptionDetails.js:166-172]()

---

## Subscription Lifecycle

### Fetching Subscription Information

The subscription data flow from backend to UI:

```mermaid
sequenceDiagram
    participant UI as "React Components"
    participant AUP as "AuthenticatedUserProvider"
    participant API as "GDevelopUsageApi"
    participant State as "AuthenticatedUser State"
    
    UI->>AUP: User logs in
    AUP->>API: getUserSubscription(authHeader, userId)
    API-->>AUP: Subscription data
    AUP->>State: Update subscription
    
    AUP->>API: getUserLimits(authHeader, userId)
    API-->>AUP: Limits (capabilities + quotas + credits)
    AUP->>State: Update limits
    
    AUP->>API: getUserUsages(authHeader, userId)
    API-->>AUP: Usage history
    AUP->>State: Update usages
    
    State-->>UI: Render based on subscription tier
```

**Key functions**:
- `getUserSubscription(getAuthorizationHeader, userId)`: Fetches the user's current subscription from `/subscription-v2` endpoint
- `getUserLimits(getAuthorizationHeader, userId)`: Fetches limits and capabilities from `/limits` endpoint
- `getUserUsages(getAuthorizationHeader, userId)`: Fetches usage history from `/usage` endpoint

**Sources**: [newIDE/app/src/Utils/GDevelopServices/Usage.js:464-483](), [newIDE/app/src/Utils/GDevelopServices/Usage.js:439-462](), [newIDE/app/src/Profile/AuthenticatedUserProvider.js:399-452]()

### Purchasing or Upgrading a Subscription

```mermaid
graph TB
    Start["User clicks 'Get Premium'<br/>or 'Upgrade'"]
    Start --> Check{"Has existing<br/>subscription?"}
    
    Check -->|No| Direct["openSubscriptionDialog<br/>shows available plans"]
    Check -->|Yes| Flow["Must cancel existing<br/>subscription first"]
    
    Direct --> Select["User selects plan<br/>and period (monthly/yearly)"]
    Select --> Redirect["getRedirectToCheckoutUrl<br/>generates checkout URL"]
    Redirect --> External["Window.openExternalURL<br/>opens Stripe/PayPal"]
    External --> Wait["onOpenPendingDialog<br/>shows 'Processing...'"]
    
    Flow --> Confirm["showConfirmation<br/>'Cancel and upgrade?'"]
    Confirm -->|No| Cancel1["User cancels"]
    Confirm -->|Yes| CancelExisting["changeUserSubscription<br/>(planId: null,<br/>cancelImmediately: true)"]
    CancelExisting --> Refresh["onRefreshSubscription<br/>fetches updated subscription"]
    Refresh --> Redirect
    
    Wait --> Return["User completes payment<br/>and returns"]
    Return --> RefreshAll["onRefreshSubscription<br/>fetches new subscription"]
```

**Key flow details**:
1. If the user has no subscription, they can directly proceed to checkout
2. If the user has an existing subscription, it must be canceled first (with confirmation)
3. The checkout URL is generated via `getRedirectToCheckoutUrl` with the pricing system ID, user ID, and email
4. For education plans, a `quantity` parameter (number of seats) is included
5. After payment, the subscription is automatically activated by the backend

**Sources**: [newIDE/app/src/Profile/Subscription/SubscriptionDialog.js:238-350](), [newIDE/app/src/Utils/GDevelopServices/Usage.js:614-634]()

### Canceling a Subscription

```mermaid
graph LR
    Start["User clicks<br/>'Cancel subscription'"]
    Start --> Confirm["showConfirmation<br/>'Cancel your subscription?'"]
    Confirm -->|No| End1["Keep subscription"]
    Confirm -->|Yes| ReasonDialog["CancelReasonDialog<br/>collects cancelReasons"]
    ReasonDialog --> API["changeUserSubscription<br/>(planId: null,<br/>cancelReasons: {...})"]
    API --> Backend["Backend sets<br/>cancelAtPeriodEnd = true"]
    Backend --> Refresh["onRefreshSubscription"]
    Refresh --> UI["UI shows warning:<br/>'Will lose benefits at<br/>end of paid period'"]
```

When a subscription is canceled, `cancelAtPeriodEnd` is set to `true`, allowing the user to continue using premium features until the end of their billing period. The `cancelReasons` object captures why the user is canceling (used for analytics).

**Sources**: [newIDE/app/src/Profile/Subscription/SubscriptionDialog.js:268-276](), [newIDE/app/src/Utils/GDevelopServices/Usage.js:485-515]()

### Managing Subscriptions via Portal

For Stripe subscriptions, users can manage their payment details through the Stripe customer portal:

```mermaid
graph LR
    Start["User clicks<br/>'Manage subscription'"]
    Start --> API["getRedirectToSubscriptionPortalUrl<br/>(authHeader, userId)"]
    API --> Backend["Backend creates<br/>Stripe portal session"]
    Backend --> URL["Returns sessionPortalUrl"]
    URL --> Open["Window.openExternalURL<br/>opens Stripe portal"]
```

**Sources**: [newIDE/app/src/Utils/GDevelopServices/Usage.js:586-612](), [newIDE/app/src/Profile/ProfileDialog.js:89-117]()

---

## Usage Limits and Enforcement

### Quota System

Quotas are checked before allowing certain actions (like builds or AI queries):

```mermaid
graph TB
    Action["User attempts action<br/>(e.g., 'Build Android')"]
    Action --> GetLimits["Access limits from<br/>AuthenticatedUserContext"]
    GetLimits --> CheckQuota{"quotas['cordova-build']<br/>.limitReached?"}
    
    CheckQuota -->|true| Block["Show limit reached dialog<br/>with upgrade prompt"]
    CheckQuota -->|false| CheckCredits{"Has enough<br/>credits?"}
    
    CheckCredits -->|no| ShowPrice["Show price in credits<br/>and purchase option"]
    CheckCredits -->|yes| Allow["Allow action<br/>and deduct credits/quota"]
    
    Block --> UpgradeOption["User can click<br/>'Upgrade subscription'"]
    UpgradeOption --> OpenDialog["openSubscriptionDialog"]
```

**Key quota fields**:
- `limitReached`: Boolean indicating if the limit is reached
- `current`: Current usage count
- `max`: Maximum allowed usage
- `period`: Reset period (`'1day'`, `'7days'`, `'30days'`)
- `resetsAt`: Timestamp when the quota will reset

**Sources**: [newIDE/app/src/Utils/GDevelopServices/Usage.js:147-157](), [newIDE/app/src/fixtures/GDevelopServicesTestData/index.js:385-402]()

### Capability-Based Access Control

Features are enabled or disabled based on capabilities:

```javascript
// Example: Check if user can use classroom features
export const canUseClassroomFeature = (limits: ?Limits) =>
  limits &&
  limits.capabilities.classrooms &&
  limits.capabilities.classrooms.showClassroomTab;

// Example: Check if user can use version history
export const canUseCloudProjectHistory = (limits: ?Limits): boolean =>
  limits && limits.capabilities.versionHistory.enabled ? true : false;
```

**Common capability checks**:
- Number of cloud projects: `limits.capabilities.cloudProjects.maximumCount`
- Analytics access: `limits.capabilities.analytics.players`, `.retention`, etc.
- Leaderboard customization: `limits.capabilities.leaderboards.themeCustomizationCapabilities`
- AI features: `limits.capabilities.ai.availablePresets`

**Sources**: [newIDE/app/src/Utils/GDevelopServices/Usage.js:677-690]()

---

## Redemption Codes

### Redeeming a Code

Users can activate subscriptions using promotional redemption codes:

```mermaid
sequenceDiagram
    participant User
    participant Dialog as "RedeemCodeDialog"
    participant API as "GDevelopUsageApi"
    participant Auth as "AuthenticatedUserProvider"
    
    User->>Dialog: Enters redemption code
    Dialog->>API: redeemCode(authHeader, userId, code)
    
    alt Valid code
        API-->>Dialog: Success (204)
        Dialog->>Auth: onRefreshSubscription()
        Auth->>API: getUserSubscription()
        API-->>Auth: Updated subscription with:<br/>- redemptionCode<br/>- redemptionCodeValidUntil<br/>- pricingSystemId: 'REDEMPTION_CODE'
        Auth-->>User: Shows success message
    else Invalid/expired code
        API-->>Dialog: Error (400/404)
        Dialog-->>User: Shows error message
    end
```

**Redemption code behavior**:
- When redeemed, the subscription's `pricingSystemId` is set to `'REDEMPTION_CODE'`
- The `redemptionCodeValidUntil` timestamp determines when the subscription expires
- If a user with a valid redemption code tries to purchase a new subscription, they're warned that the code will be forfeited

**Sources**: [newIDE/app/src/Utils/GDevelopServices/Usage.js:636-657](), [newIDE/app/src/Profile/Subscription/SubscriptionDialog.js:279-291]()

### Checking Redemption Code Validity

```javascript
export const hasValidSubscriptionPlan = (subscription: ?Subscription) => {
  const hasValidSubscription =
    !!subscription &&
    !!subscription.planId &&
    (!subscription.redemptionCodeValidUntil || // No redemption code
      subscription.redemptionCodeValidUntil > Date.now()); // Redemption code is still valid

  if (hasValidSubscription) {
    // The user has a subscription registered in the backend (classic "Registered" user).
    return true;
  }

  return false;
};
```

This function is used throughout the codebase to determine if a user has an active subscription.

**Sources**: [newIDE/app/src/Utils/GDevelopServices/Usage.js:535-548]()

---

## Integration with Authenticated User

### State Management in AuthenticatedUserProvider

The `AuthenticatedUserProvider` component maintains subscription and limits state:

```mermaid
graph TB
    AUP["AuthenticatedUserProvider"]
    
    AUP --> State["authenticatedUser state"]
    State --> subscription["subscription: ?Subscription"]
    State --> limits["limits: ?Limits"]
    State --> usages["usages: ?Usages"]
    State --> userEarningsBalance["userEarningsBalance: ?UserEarningsBalance"]
    
    AUP --> Fetch["Fetch methods"]
    Fetch --> fetchUserProfile["_fetchUserProfile<br/>(calls getUserSubscription,<br/>getUserLimits, getUserUsages)"]
    Fetch --> fetchUserSubscription["_fetchUserSubscription<br/>(standalone refresh)"]
    Fetch --> fetchUserLimits["_fetchUserLimits<br/>(standalone refresh)"]
    Fetch --> fetchUserSubscriptionLimitsAndUsages["_fetchUserSubscriptionLimitsAndUsages<br/>(refreshes all 3)"]
    
    AUP --> Context["Exposed via context"]
    Context --> onRefreshSubscription["onRefreshSubscription()"]
    Context --> onRefreshLimits["onRefreshLimits()"]
    Context --> getAuthorizationHeader["getAuthorizationHeader()"]
```

**Refresh pattern**:
Components can trigger subscription/limits refresh by calling:
- `authenticatedUser.onRefreshSubscription()`: Refreshes subscription, usages, and limits
- `authenticatedUser.onRefreshLimits()`: Refreshes only limits
- `authenticatedUser.onRefreshUserProfile()`: Full refresh including profile, subscription, limits, etc.

**Sources**: [newIDE/app/src/Profile/AuthenticatedUserProvider.js:682-794](), [newIDE/app/src/Profile/AuthenticatedUserContext.js:35-106]()

### Consuming Subscription State in Components

Components access subscription state via the `AuthenticatedUserContext`:

```javascript
const authenticatedUser = React.useContext(AuthenticatedUserContext);
const { subscription, limits } = authenticatedUser;

// Check if user has a valid subscription
const hasValidPlan = hasValidSubscriptionPlan(subscription);

// Check specific capabilities
const canUseAnalytics = limits?.capabilities.analytics.players;
const cloudProjectLimit = limits?.capabilities.cloudProjects.maximumCount;

// Check quotas
const buildQuota = limits?.quotas['cordova-build'];
const canBuild = buildQuota && !buildQuota.limitReached;
```

**Sources**: [newIDE/app/src/Profile/AuthenticatedUserContext.js:1-179]()

---

## Subscription UI Components

### SubscriptionDialog

The main dialog for browsing and purchasing subscriptions:

```mermaid
graph TB
    SubscriptionDialog["SubscriptionDialog"]
    SubscriptionDialog --> Filter["filter prop:<br/>'individual' | 'team' | 'education'"]
    SubscriptionDialog --> Period["Period toggle:<br/>monthly vs yearly"]
    SubscriptionDialog --> Plans["PlanCard components<br/>(one per available plan)"]
    
    Plans --> PlanCard["PlanCard"]
    PlanCard --> Icon["Plan icon<br/>(Silver/Gold/Startup/etc.)"]
    PlanCard --> Features["Feature list with icons"]
    PlanCard --> Price["Price display<br/>(monthly or yearly)"]
    PlanCard --> CTA["'Subscribe' or<br/>'Current plan' button"]
    
    SubscriptionDialog --> CurrentPlan{"User has<br/>active plan?"}
    CurrentPlan -->|Yes| ShowCurrent["Display current plan<br/>with 'Cancel subscription' button"]
    CurrentPlan -->|No| ShowAll["Show all available plans"]
```

**Filter options**:
- `individual`: Shows Silver and Gold plans for hobbyists and indie developers
- `team`: Shows Startup and Enterprise plans for companies
- `education`: Shows Education plan for teachers and schools
- `null`: Shows all non-education plans

**Sources**: [newIDE/app/src/Profile/Subscription/SubscriptionDialog.js:211-605]()

### SubscriptionDetails

Displays the user's current subscription in their profile:

```mermaid
graph TB
    SubscriptionDetails["SubscriptionDetails"]
    SubscriptionDetails --> Loading{"subscription &&<br/>subscriptionPlansWithPricingSystems<br/>loaded?"}
    
    Loading -->|No| Loader["PlaceholderLoader"]
    Loading -->|Yes| HasPlan{"User has<br/>valid plan?"}
    
    HasPlan -->|No| GetSubscription["GetSubscriptionCard<br/>(prompts to subscribe)"]
    HasPlan -->|Yes| ShowDetails["Display plan details"]
    
    ShowDetails --> Mobile{"isNativeMobileApp?"}
    Mobile -->|Yes| MobileView["Show plan name<br/>(no management)"]
    Mobile -->|No| DesktopView["PlanSmallCard +<br/>Manage/Upgrade buttons"]
    
    DesktopView --> ManageButton["'Manage subscription'<br/>(opens Stripe portal)"]
    DesktopView --> UpgradeButton["'Upgrade'<br/>(opens SubscriptionDialog)"]
```

**Special cases**:
- Mobile app subscriptions (Purchasely): No management buttons shown
- Manually added subscriptions: No management buttons shown
- Team member subscriptions: No management buttons shown
- Redemption code subscriptions: Show expiration date

**Sources**: [newIDE/app/src/Profile/Subscription/SubscriptionDetails.js:111-373]()

### SubscriptionChecker

A background component that monitors subscription changes and shows notifications:

```mermaid
graph TB
    SubscriptionChecker["SubscriptionChecker<br/>(mounted in MainFrame)"]
    SubscriptionChecker --> Check["Periodically checks<br/>authenticatedUser.subscription"]
    
    Check --> Compare{"Subscription<br/>changed?"}
    Compare -->|Yes| Notify["Show notification:<br/>'Subscription updated!'"]
    Compare -->|No| Wait["Wait for next check"]
    
    Notify --> Actions["Notification actions"]
    Actions --> SeeProfile["'See my profile'<br/>(opens ProfileDialog)"]
    Actions --> Dismiss["Dismiss"]
```

This component is particularly useful for detecting when a subscription purchase or upgrade completes in an external window.

**Sources**: [newIDE/app/src/Profile/Subscription/SubscriptionChecker.js:1-199]()

---

## Helper Functions and Utilities

### Subscription Status Helpers

```javascript
// Check if subscription is from mobile app store
export const hasMobileAppStoreSubscriptionPlan = (
  subscription: ?Subscription
): boolean => {
  return !!subscription && !!subscription.purchaselyPlan;
};

// Check if subscription was manually added by staff
export const hasSubscriptionBeenManuallyAdded = (
  subscription: ?Subscription
): boolean => {
  return !!subscription && subscription.pricingSystemId === 'MANUALLY_ADDED';
};

// Check if subscription comes from team membership
export const isSubscriptionComingFromTeam = (
  subscription: ?Subscription
): boolean => {
  return !!subscription && subscription.pricingSystemId === 'TEAM_MEMBER';
};

// Check if user can upgrade their subscription
export const canUpgradeSubscription = (subscription: ?Subscription) => {
  return (
    !!subscription &&
    !['gdevelop_education', 'gdevelop_startup'].includes(subscription.planId) &&
    !subscription.benefitsFromEducationPlan
  );
};
```

**Sources**: [newIDE/app/src/Utils/GDevelopServices/Usage.js:517-675]()

### Plan Feature Extraction

```javascript
export function getSummarizedSubscriptionPlanFeatures(
  i18n: I18nType,
  plan: SubscriptionPlanWithPricingSystems
): SummarizedPlanFeature[] {
  const summarizedFeatures: SummarizedPlanFeature[] = [];

  plan.fullFeatures.forEach(feature => {
    // Extract localized feature name
    const featureNameByLocale = plan.featureNamesByLocale[feature.featureName];
    if (!featureNameByLocale || !feature.displayInSummary) {
      return;
    }

    // Create summarized feature with enabled/unlimited/upcoming flags
    summarizedFeatures.push({
      featureName: feature.featureName,
      displayedFeatureName: selectMessageByLocale(i18n, featureNameByLocale),
      enabled: feature.enabled,
      unlimited: feature.unlimited,
      upcoming: feature.upcoming,
      trialLike: feature.trialLike,
      description: feature.descriptionByLocale
        ? selectMessageByLocale(i18n, feature.descriptionByLocale)
        : undefined,
    });
  });

  return summarizedFeatures;
}
```

This function is used in the subscription UI to display feature lists for each plan.

**Sources**: [newIDE/app/src/Utils/GDevelopServices/Usage.js:692-739]()

---

## Test Data and Fixtures

The codebase includes comprehensive test data for different subscription scenarios:

| Fixture | Subscription Plan | Pricing System | Special Characteristics |
|---------|-------------------|----------------|-------------------------|
| `noSubscription` | null | null | No active subscription |
| `subscriptionForSilverUser` | `gdevelop_silver` | `silver_1month_499EUR` | Monthly Silver plan |
| `subscriptionForGoldUser` | `gdevelop_gold` | `gold_1month_999EUR` | Monthly Gold plan |
| `subscriptionForStartupUser` | `gdevelop_startup` | `startup_1month_3000EUR` | Startup plan for teams |
| `subscriptionForEducationPlan` | `gdevelop_education` | `education_1month_299EUR` | Education plan for teachers |
| `silverSubscriptionWithRedemptionCode` | `gdevelop_silver` | `REDEMPTION_CODE` | Redeemed promotional code |
| `silverSubscriptionButCancelAtPeriodEnd` | `gdevelop_silver` | `silver_1month_499EUR` | Canceled, active until period end |
| `purchaselyGoldSubscription` | `gdevelop_gold` | `PURCHASELY_*` | Mobile app store subscription |

Each fixture is paired with corresponding `Limits` fixtures that define the capabilities and quotas for that subscription tier.

**Sources**: [newIDE/app/src/fixtures/GDevelopServicesTestData/index.js:223-324](), [newIDE/app/src/fixtures/GDevelopServicesTestData/index.js:353-738]()

---

# Page: Asset and Extension Store

# Asset Store Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/GDCore/Extensions/Builtin/SpriteExtension/Sprite.h
- GDJS/Runtime/ResourceLoader.ts
- GDJS/Runtime/pixi-renderers/loadingscreen-pixi-renderer.ts
- newIDE/app/src/AiGeneration/UseEnsureExtensionInstalled.js
- newIDE/app/src/AssetStore/AssetDetails.js
- newIDE/app/src/AssetStore/AssetPackInstallDialog.js
- newIDE/app/src/AssetStore/AssetStoreContext.js
- newIDE/app/src/AssetStore/AssetStoreNavigator.js
- newIDE/app/src/AssetStore/AssetStoreSearchFilter.js
- newIDE/app/src/AssetStore/AssetStoreUtils.js
- newIDE/app/src/AssetStore/AssetSwapper.js
- newIDE/app/src/AssetStore/AssetsHome.js
- newIDE/app/src/AssetStore/AssetsList.js
- newIDE/app/src/AssetStore/Bundles/BundleStoreContext.js
- newIDE/app/src/AssetStore/CreditsPackages/CreditsPackagePurchaseDialog.js
- newIDE/app/src/AssetStore/ExtensionStore/ExtensionsSearchDialog.js
- newIDE/app/src/AssetStore/ExtensionStore/InstallExtension.js
- newIDE/app/src/AssetStore/ExtensionStore/UseExtensionUpdates.js
- newIDE/app/src/AssetStore/InstallAsset.js
- newIDE/app/src/AssetStore/InstallAsset.spec.js
- newIDE/app/src/AssetStore/NewObjectDialog.js
- newIDE/app/src/AssetStore/PrivateAssets/PrivateAssetPackInformationPage.js
- newIDE/app/src/AssetStore/PrivateAssets/PrivateAssetPackPurchaseDialog.js
- newIDE/app/src/AssetStore/PrivateAssets/PrivateAssetsAuthorizationContext.js
- newIDE/app/src/AssetStore/PrivateAssets/PrivateAssetsAuthorizationProvider.js
- newIDE/app/src/AssetStore/PrivateGameTemplates/PrivateGameTemplateInformationPage.js
- newIDE/app/src/AssetStore/PrivateGameTemplates/PrivateGameTemplatePurchaseDialog.js
- newIDE/app/src/AssetStore/ProductLicense/ProductLicenseOptions.js
- newIDE/app/src/AssetStore/ResourceStore/ResourceStoreContext.js
- newIDE/app/src/AssetStore/ResourceStore/index.js
- newIDE/app/src/AssetStore/index.js
- newIDE/app/src/BehaviorsEditor/NewBehaviorDialog.js
- newIDE/app/src/BehaviorsEditor/index.js
- newIDE/app/src/ObjectEditor/Editors/Cube3DEditor.js
- newIDE/app/src/ObjectEditor/Editors/SpriteEditor/SpritesList.js
- newIDE/app/src/ObjectEditor/Editors/SpriteEditor/Utils/SpriteObjectHelper.js
- newIDE/app/src/ObjectEditor/Editors/SpriteEditor/Utils/SpriteObjectHelper.spec.js
- newIDE/app/src/ObjectEditor/Editors/SpriteEditor/index.js
- newIDE/app/src/ObjectEditor/ObjectEditorDialog.js
- newIDE/app/src/PlatformSpecificAssetsEditor/ImageResizer.js
- newIDE/app/src/Profile/EmailVerificationDialog.js
- newIDE/app/src/ProjectManager/InstalledExtensionDetails.js
- newIDE/app/src/ResourcesList/ResourceSelector.js
- newIDE/app/src/ResourcesList/ResourceSelectorWithThumbnail.js
- newIDE/app/src/UI/CustomSvgIcons/UserVerified.js
- newIDE/app/src/UI/ScrollView.js
- newIDE/app/src/UI/Search/BoxSearchResults.js
- newIDE/app/src/UI/Search/CategoryChooser.js
- newIDE/app/src/UI/Search/FiltersChooser.js
- newIDE/app/src/UI/Search/ListSearchResults.js
- newIDE/app/src/UI/Search/UseSearchItem.js
- newIDE/app/src/UI/Search/UseSearchItem.spec.js
- newIDE/app/src/UI/SemiControlledAutoComplete.js
- newIDE/app/src/Utils/GDevelopServices/Asset.js
- newIDE/app/src/Utils/GDevelopServices/Shop.js
- newIDE/app/src/stories/componentStories/AssetStore/AssetStore/AssetDetails.stories.js
- newIDE/app/src/stories/componentStories/AssetStore/AssetStore/AssetPackInstallDialog.stories.js
- newIDE/app/src/stories/componentStories/AssetStore/AssetStore/AssetStore.stories.js
- newIDE/app/src/stories/componentStories/AssetStore/AssetStore/PrivateAssetPackInformationPage.stories.js
- newIDE/app/src/stories/componentStories/AssetStore/AssetStore/PrivateAssetPackPurchaseDialog.stories.js
- newIDE/app/src/stories/componentStories/AssetStore/AssetStore/PrivateGameTemplateInformationPage.stories.js
- newIDE/app/src/stories/componentStories/Profile/EmailVerificationDialog.stories.js

</details>



This page documents the backend services and client-side APIs that power the GDevelop Asset Store, allowing users to browse, purchase, and install assets into their projects. For information about the user interface components of the Asset Store, see [IDE Components](#3) and [Asset Store](#3.5).

## Service Architecture

The Asset Store services enable GDevelop's IDE to interact with various asset repositories, handle purchases, and install assets into projects. This system connects to multiple endpoints and integrates with authentication services to provide access to both public and private assets.

```mermaid
flowchart TD
    subgraph "Asset Store Services"
        AssetApi["GDevelopAssetApi"]
        ShopApi["GDevelopShopApi"]
        PublicStorage["Public Asset Storage"]
        PrivateStorage["Private Asset Storage"]
        TemplatesStorage["Game Templates Storage"]
    end

    subgraph "Authentication Services"
        Auth["Firebase Auth"]
        UserApi["GDevelopUserApi"]
        UsageApi["GDevelopUsageApi"]
    end

    subgraph "Client Components"
        AssetStoreContext["AssetStoreContext"]
        PrivateAssetsAuth["PrivateAssetsAuthorizationContext"]
        AssetInstaller["Asset Installation Tools"]
    end

    AssetStoreContext --> AssetApi
    AssetStoreContext --> ShopApi
    PrivateAssetsAuth --> Auth
    PrivateAssetsAuth --> ShopApi
    AssetApi --> PublicStorage
    AssetApi --> PrivateStorage
    AssetApi --> TemplatesStorage
    AssetInstaller --> AssetStoreContext
    ShopApi --> Purchases["Purchase Management"]
    Auth --> PrivateAssetsAuth
    UserApi --> PrivateAssetsAuth
    UsageApi --> Credits["Credits System"]
    Credits --> Purchases
```

Sources: newIDE/app/src/Utils/GDevelopServices/Asset.js:1-679, newIDE/app/src/Utils/GDevelopServices/Shop.js:1-100

## Asset Data Model

The Asset Store services manage multiple types of assets, from individual sprites to complete game templates. The data model consists of several key types that represent various aspects of assets.

### Core Asset Types

```mermaid
classDiagram
    class AssetShortHeader {
        id: string
        name: string
        shortDescription: string
        previewImageUrls: string[]
        tags: string[]
        license: string
        objectType: string
        animationsCount: number
        maxFramesCount: number
        width: number
        height: number
        dominantColors: number[]
        assetPackId?: string
    }
    
    class Asset {
        id: string
        name: string
        shortDescription: string
        previewImageUrls: string[]
        tags: string[]
        license: string
        objectType: string
        animationsCount: number
        maxFramesCount: number
        width: number
        height: number
        dominantColors: number[]
        assetPackId?: string
        gdevelopVersion: string
        version: string
        description: string
        authors: string[]
        authorIds?: string[]
        objectAssets: ObjectAsset[]
    }
    
    class ObjectAsset {
        object: Object
        resources: Resource[]
        requiredExtensions?: ExtensionDependency[]
    }
    
    class ExtensionDependency {
        extensionName: string
        extensionVersion: string
    }
    
    Asset --|> AssetShortHeader : extends
    Asset o-- ObjectAsset : contains
    ObjectAsset o-- ExtensionDependency : may require
```

### Asset Pack Types

```mermaid
classDiagram
    class PublicAssetPack {
        name: string
        tag: string
        thumbnailUrl: string
        assetsCount: number
        externalWebLink?: string
        userFriendlyPrice?: string
        categories: string[]
        authors: Author[]
        licenses: License[]
    }
    
    class PrivateAssetPack {
        id: string
        name: string
        previewImageUrls: string[]
        previewSoundUrls?: string[]
        updatedAt: string
        createdAt: string
        tag: string
        longDescription: string
        content: PrivateAssetPackContent
    }
    
    class PrivateAssetPackListingData {
        id: string
        sellerId: string
        isSellerGDevelop: boolean
        productType: string
        name: string
        description: string
        categories: string[]
        prices: Price[]
        creditPrices: CreditPrice[]
        thumbnailUrls: string[]
    }
    
    class PrivateGameTemplate {
        id: string
        name: string
        previewImageUrls: string[]
        updatedAt: string
        createdAt: string
        tag: string
        longDescription: string
        gamePreviewLink: string
    }
    
    PrivateAssetPackListingData -- PrivateAssetPack : associated with
```

Sources: newIDE/app/src/Utils/GDevelopServices/Asset.js:19-133, newIDE/app/src/Utils/GDevelopServices/Shop.js:16-88

## Asset API Client

The Asset Store services provide a client-side API to interact with the GDevelop Asset API, which manages both public and private assets.

```mermaid
flowchart LR
    subgraph "Client API Functions"
        listAllPublicAssets["listAllPublicAssets()"]
        getPublicAsset["getPublicAsset()"]
        getPrivateAsset["getPrivateAsset()"]
        listAllResources["listAllResources()"]
        listAllAuthors["listAllAuthors()"]
        listAllLicenses["listAllLicenses()"]
        getPrivateAssetPack["getPrivateAssetPack()"]
        getPrivateGameTemplate["getPrivateGameTemplate()"]
        listReceivedAssetPacks["listReceivedAssetPacks()"]
    end
    
    subgraph "API Client"
        client["axios client"]
    end
    
    subgraph "API Endpoints"
        assetEndpoint["/asset"]
        assetDetailEndpoint["/asset/{id}"]
        resourceEndpoint["/resource"]
        authorEndpoint["/author"]
        licenseEndpoint["/license"]
        assetPackEndpoint["/asset-pack"]
        gameTemplateEndpoint["/game-template"]
    end
    
    client --> assetEndpoint
    client --> assetDetailEndpoint
    client --> resourceEndpoint
    client --> authorEndpoint
    client --> licenseEndpoint
    client --> assetPackEndpoint
    client --> gameTemplateEndpoint
    
    listAllPublicAssets --> client
    getPublicAsset --> client
    getPrivateAsset --> client
    listAllResources --> client
    listAllAuthors --> client
    listAllLicenses --> client
    getPrivateAssetPack --> client
    getPrivateGameTemplate --> client
    listReceivedAssetPacks --> client
```

Example client initialization:

```javascript
// Client initialization
export const client = axios.create({
  baseURL: GDevelopAssetApi.baseUrl,
});
```

Sources: newIDE/app/src/Utils/GDevelopServices/Asset.js:308-311, newIDE/app/src/Utils/GDevelopServices/Asset.js:333-397

## Public Asset Services

The Asset Store provides services for retrieving public assets that are freely available to all GDevelop users.

### Fetching Public Assets

The system fetches public assets, their metadata, filters, and organizes them into packs:

```javascript
export const listAllPublicAssets = async ({
  environment,
}: {|
  environment: Environment,
|}): Promise<AllPublicAssets> => {
  const response = await client.get(`/asset`, {
    params: {
      environment,
    },
  });
  
  // Fetch URLs provided in the response
  const { assetShortHeadersUrl, filtersUrl, assetPacksUrl } = response.data;
  
  // Get detailed data from each URL
  const responses = await Promise.all([...]);
  
  // Return combined data
  return {
    publicAssetShortHeaders,
    publicFilters,
    publicAssetPacks,
  };
};
```

### Retrieving Full Asset Details

When a user selects an asset, the system retrieves complete details:

```javascript
export const getPublicAsset = async (
  assetShortHeader: AssetShortHeader,
  { environment }: {| environment: Environment |}
): Promise<Asset> => {
  const response = await client.get(`/asset/${assetShortHeader.id}`, {
    params: { environment },
  });
  
  const assetResponse = await client.get(response.data.assetUrl);
  return assetResponse.data;
};
```

Sources: newIDE/app/src/Utils/GDevelopServices/Asset.js:333-397, newIDE/app/src/Utils/GDevelopServices/Asset.js:382-397

## Private Asset Services

The Asset Store also manages private assets that users can purchase and add to their collections.

### Authorization Flow

Private assets require authentication and authorization:

```mermaid
sequenceDiagram
    participant User
    participant Client as AssetStoreClient
    participant Auth as AuthService
    participant Shop as ShopAPI
    participant Storage as PrivateAssetStorage
    
    User->>Client: Request private asset
    Client->>Auth: Get authorization header
    Auth-->>Client: Return auth header
    Client->>Shop: Request asset token
    Shop-->>Client: Return asset token
    Client->>Storage: Request asset with token
    Storage-->>Client: Return authorized asset data
    Client->>User: Display asset
```

### Accessing Private Assets

Private assets are accessed with authorization tokens:

```javascript
export const getPrivateAsset = async (
  assetShortHeader: AssetShortHeader,
  authorizationToken: string,
  { environment }: {| environment: Environment |}
): Promise<Asset> => {
  const privateAssetPackId = assetShortHeader.assetPackId;
  if (!privateAssetPackId) {
    throw new Error('The asset does not have a private asset pack id.');
  }
  const assetUrl = `${
    GDevelopPrivateAssetsStorage.baseUrl
  }/${privateAssetPackId}/${assetShortHeader.id}.json`;
  const authorizedUrl = createProductAuthorizedUrl(
    assetUrl,
    authorizationToken
  );
  const assetResponse = await client.get(authorizedUrl);
  return assetResponse.data;
};
```

### Purchase Flow

Private assets can be purchased through the Shop API:

```mermaid
flowchart TD
    subgraph "Purchase Process"
        openAssetPack["Open asset pack page"]
        selectLicense["Select license type"]
        checkoutOptions["Choose checkout option"]
        purchaseWithCredits["Purchase with credits"]
        purchaseWithStripe["Purchase with Stripe"]
        completeTransaction["Complete transaction"]
        receiveAsset["Receive asset in account"]
    end
    
    openAssetPack --> selectLicense
    selectLicense --> checkoutOptions
    checkoutOptions --> purchaseWithCredits
    checkoutOptions --> purchaseWithStripe
    purchaseWithCredits --> completeTransaction
    purchaseWithStripe --> completeTransaction
    completeTransaction --> receiveAsset
    
    subgraph "Shop API"
        getPurchaseUrl["getPurchaseCheckoutUrl()"]
        buyWithCredits["buyProductWithCredits()"]
        claimProduct["claimProduct()"]
    end
    
    purchaseWithCredits --> buyWithCredits
    purchaseWithStripe --> getPurchaseUrl
```

Sources: newIDE/app/src/Utils/GDevelopServices/Asset.js:399-417, newIDE/app/src/Utils/GDevelopServices/Shop.js:229-267, newIDE/app/src/AssetStore/PrivateAssets/PrivateAssetPackInformationPage.js:301-357

## Asset Installation Services

Once assets are retrieved, the Asset Store services provide functionality to install them into a user's project.

### Installation Process

```mermaid
flowchart TD
    subgraph "Asset Installation Flow"
        selectAsset["Select asset"]
        checkExtensions["Check required extensions"]
        updateExtensions["Update extensions if needed"]
        installResource["Install resources"]
        createObject["Create objects"]
        configureBehaviors["Configure behaviors"]
        refreshProject["Refresh project resources"]
    end
    
    selectAsset --> checkExtensions
    checkExtensions --> updateExtensions
    updateExtensions --> installResource
    installResource --> createObject
    createObject --> configureBehaviors
    configureBehaviors --> refreshProject
    
    subgraph "Installation Functions"
        addAssetToProject["addAssetToProject()"]
        installResource["installResource()"]
        installRequiredExtensions["installRequiredExtensions()"]
        checkRequiredExtensionsUpdate["checkRequiredExtensionsUpdate()"]
    end
    
    checkExtensions -.-> checkRequiredExtensionsUpdate
    updateExtensions -.-> installRequiredExtensions
    installResource -.-> installResource
    createObject -.-> addAssetToProject
```

### Resource Management

The installation process handles resources efficiently to avoid duplication:

```javascript
export const installResource = (
  project: gdProject,
  asset: Asset,
  serializedResource: any,
  resourceNewNames: { [string]: string }
) => {
  const originalResourceName: string = serializedResource.name;

  if (resourceNewNames[originalResourceName]) {
    // Resource already added, don't duplicate
    return;
  }

  const resourcesManager: gdResourcesManager = project.getResourcesManager();

  // Check if resource already exists
  const resourceFileUrl: string = serializedResource.file;
  const existingResourceName = resourcesManager.getResourceNameWithFile(resourceFileUrl);

  if (existingResourceName) {
    // Use existing resource
    resourceNewNames[originalResourceName] = existingResourceName;
    return;
  }

  // Add new resource
  const newResource = resourceKindMetadata.createNewResource();
  unserializeFromJSObject(newResource, serializedResource);
  // ... configure resource ...
  resourcesManager.addResource(newResource);
  
  resourceNewNames[originalResourceName] = newName;
};
```

### Extension Dependencies

Assets often require specific extensions to function correctly:

```javascript
export const checkRequiredExtensionsUpdateForAssets = async ({
  assets,
  project,
}: CheckRequiredExtensionsForAssetsArgs): Promise<RequiredExtensionInstallation> => {
  const requiredExtensions: Array<RequiredExtension> = [];
  assets.forEach(asset => {
    getRequiredExtensionsFromAsset(asset).forEach(requiredExtensionForAsset => {
      // Collect all required extensions
      if (!requiredExtensions.some(
        requiredExtension =>
          requiredExtension.extensionName === requiredExtensionForAsset.extensionName
      )) {
        requiredExtensions.push(requiredExtensionForAsset);
      }
    });
  });

  return checkRequiredExtensionsUpdate({ requiredExtensions, project });
};
```

Sources: newIDE/app/src/AssetStore/InstallAsset.js:61-145, newIDE/app/src/AssetStore/InstallAsset.js:158-236, newIDE/app/src/AssetStore/InstallAsset.js:466-486

## Asset Store Context

The GDevelop IDE uses the `AssetStoreContext` to manage Asset Store state and provide services to UI components.

```mermaid
flowchart TD
    subgraph "Asset Store Context"
        assetStoreState["AssetStoreState"]
        filters["Filters"]
        assets["Asset Cache"]
        search["Search Functionality"]
        navigation["Navigation State"]
    end
    
    subgraph "Filter States"
        assetFiltersState["AssetFiltersState"]
        assetPackFiltersState["AssetPackFiltersState"]
    end
    
    subgraph "Search Results"
        assetShortHeadersSearchResults["Asset Results"]
        publicAssetPacksSearchResults["Pack Results"]
        privateAssetPackListingDatasSearchResults["Private Pack Results"]
    end
    
    assetStoreState --> filters
    assetStoreState --> assets
    assetStoreState --> search
    assetStoreState --> navigation
    assetStoreState --> assetFiltersState
    assetStoreState --> assetPackFiltersState
    
    search --> assetShortHeadersSearchResults
    search --> publicAssetPacksSearchResults
    search --> privateAssetPackListingDatasSearchResults
    
    assetFiltersState --> search
    assetPackFiltersState --> search
```

The context provides functions for fetching assets, filtering results, and managing the state of the Asset Store:

```javascript
export const AssetStoreStateProvider = ({
  children,
}: AssetStoreStateProviderProps) => {
  // State management hooks
  const [publicAssetShortHeaders, setPublicAssetShortHeaders] = React.useState<?Array<AssetShortHeader>>(null);
  const [filters, setFilters] = React.useState<?Filters>(null);
  // ... more state ...

  // Fetch assets from API
  const fetchAssetsAndFilters = React.useCallback(
    () => {
      (async () => {
        try {
          const { publicAssetShortHeaders, publicFilters, publicAssetPacks } = 
            await listAllPublicAssets({ environment });
          const fetchedAuthors = await listAllAuthors({ environment });
          const fetchedLicenses = await listAllLicenses({ environment });
          const privateAssetPackListingDatas = await listListedPrivateAssetPacks();
          
          // Update state with fetched data
          setPublicAssetPacks(publicAssetPacks);
          setPublicAssetShortHeaders(publicAssetShortHeaders);
          // ... update more state ...
        } catch (error) {
          setError(error);
        }
      })();
    },
    [environment]
  );

  // ... more context implementation ...

  // Provide state to children
  return (
    <AssetStoreContext.Provider value={assetStoreState}>
      {children}
    </AssetStoreContext.Provider>
  );
};
```

Sources: newIDE/app/src/AssetStore/AssetStoreContext.js:1-627, newIDE/app/src/AssetStore/AssetStoreContext.js:159-626

## Asset Store Navigation

The Asset Store provides a navigation system to manage browsing between different views:

```mermaid
stateDiagram-v2
    [*] --> HomePage
    HomePage --> SearchPage: search/filter
    HomePage --> AssetPackPage: select pack
    HomePage --> PrivatePackInfoPage: select private pack
    HomePage --> PrivateTemplatePage: select game template
    
    SearchPage --> AssetDetailsPage: select asset
    AssetPackPage --> AssetDetailsPage: select asset
    
    AssetDetailsPage --> TagPage: select tag
    TagPage --> AssetDetailsPage: select asset
    
    PrivatePackInfoPage --> AssetPackPage: purchase pack
    PrivateTemplatePage --> GameTemplateEditor: purchase template
    
    AssetDetailsPage --> [*]: install asset
    AssetPackPage --> [*]: install assets
    
    state HomePage {
        [*] --> Categories
        [*] --> Promotions
        [*] --> Bundles
        [*] --> AllAssets
    }
    
    state AssetPackPage {
        [*] --> AssetGrid
        [*] --> Folders
        [*] --> InstallButton
    }
    
    state AssetDetailsPage {
        [*] --> Preview
        [*] --> Description
        [*] --> Tags
        [*] --> License
        [*] --> SimilarAssets
    }
```

The navigation state is managed by the `AssetStoreNavigatorContext`:

```javascript
export const AssetStoreNavigatorStateProvider = (
  props: AssetStoreNavigatorStateProviderProps
) => {
  const [searchText, setSearchText] = React.useState<string>('');
  const [history, setHistory] = React.useState<AssetStorePageHistory>({
    previousPages: [assetStoreHomePageState],
  });
  const previousPages = history.previousPages;

  const state = React.useMemo(
    () => ({
      searchText,
      setSearchText,
      getCurrentPage: () => previousPages[previousPages.length - 1],
      isRootPage: previousPages.length <= 1,
      backToPreviousPage: () => { /* ... */ },
      openHome: () => { /* ... */ },
      openSearchResultPage: () => { /* ... */ },
      openPackPage: () => { /* ... */ },
      // ... more navigation methods ...
    }),
    [/* ... dependencies ... */]
  );

  return (
    <AssetStoreNavigatorContext.Provider value={state}>
      {props.children}
    </AssetStoreNavigatorContext.Provider>
  );
};
```

Sources: newIDE/app/src/AssetStore/AssetStoreNavigator.js:1-413

## Summary

The Asset Store Services provide a comprehensive system for browsing, purchasing, and installing assets in GDevelop. Key components include:

1. **Asset API Client**: Provides methods to interact with the GDevelop Asset API
2. **Shop API Client**: Handles purchases and private asset authorization
3. **Asset Data Model**: Defines the structure of different asset types
4. **Installation Services**: Manages the process of adding assets to projects
5. **Context Providers**: Maintain state and provide services to UI components

Together, these services enable a seamless experience for GDevelop users to enhance their projects with a wide variety of assets, from sprites and sounds to complete game templates.

Sources: newIDE/app/src/AssetStore/index.js:1-879, newIDE/app/src/Utils/GDevelopServices/Asset.js:1-679, newIDE/app/src/Utils/GDevelopServices/Shop.js:1-368

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- newIDE/app/src/locales/LocalesMetadata.js
- newIDE/app/src/locales/af_ZA/messages.js
- newIDE/app/src/locales/ar_SA/messages.js
- newIDE/app/src/locales/az_AZ/messages.js
- newIDE/app/src/locales/bg_BG/messages.js
- newIDE/app/src/locales/bn_BD/messages.js
- newIDE/app/src/locales/ca_ES/messages.js
- newIDE/app/src/locales/cs_CZ/messages.js
- newIDE/app/src/locales/da_DK/messages.js
- newIDE/app/src/locales/de_DE/messages.js
- newIDE/app/src/locales/el_GR/messages.js
- newIDE/app/src/locales/es_ES/messages.js
- newIDE/app/src/locales/fa_IR/messages.js
- newIDE/app/src/locales/fi_FI/messages.js
- newIDE/app/src/locales/fil_PH/messages.js
- newIDE/app/src/locales/fr_FR/messages.js
- newIDE/app/src/locales/it_IT/messages.js
- newIDE/app/src/locales/ja_JP/messages.js
- newIDE/app/src/locales/pl_PL/messages.js
- newIDE/app/src/locales/pt_BR/messages.js
- newIDE/app/src/locales/ru_RU/messages.js
- newIDE/app/src/locales/uk_UA/messages.js
- newIDE/app/src/locales/zh_CN/messages.js

</details>



GDevelop supports 60+ languages through a message-based internationalization system. This page provides an overview of how translations are organized, managed, and delivered to the IDE interface.

For user language selection preferences, see [Preferences System](#3.6). For detailed technical implementation including message file formats and pluralization rules, see [Localization Architecture](#7.1). For information on translation coverage and adding new languages, see [Message Files and Translation Coverage](#7.2).

## System Overview

The internationalization system consists of four main components:

1. **LocalesMetadata.js** - Registry of 60+ supported languages with completion ratios
2. **Message files** - Per-language translation files at `newIDE/app/src/locales/{languageCode}/messages.js`
3. **compile-translations.js** - Build script that generates locale metadata and message files from Crowdin
4. **PreferencesContext** - Runtime component that provides selected language to UI

### Internationalization Pipeline

```mermaid
graph TB
    subgraph "Translation Source"
        SourceCode["React Components<br/>Trans/t() with English keys"]
        Crowdin["Crowdin Platform<br/>Collaborative translation"]
    end
    
    subgraph "Build Time"
        CompileScript["scripts/compile-translations.js"]
        LocalesMetadata["src/locales/LocalesMetadata.js<br/>[60+ language entries]"]
        MessageFiles["src/locales/{lang}/messages.js<br/>[translated strings]"]
    end
    
    subgraph "Runtime"
        PreferencesProvider["PreferencesProvider<br/>Language selection in localStorage"]
        I18nContext["i18n Context<br/>Message lookup + pluralization"]
        UIComponents["React Components<br/>Rendered translations"]
    end
    
    SourceCode -->|"Extracted for translation"| Crowdin
    Crowdin -->|"Downloads translations"| CompileScript
    CompileScript -->|"Generates"| LocalesMetadata
    CompileScript -->|"Generates"| MessageFiles
    
    PreferencesProvider -->|"Selected language"| I18nContext
    LocalesMetadata -->|"Available languages"| I18nContext
    MessageFiles -->|"Translation lookup"| I18nContext
    I18nContext -->|"Translated strings"| UIComponents
```

**Sources:**
- [newIDE/app/src/locales/LocalesMetadata.js:1-359]()
- [newIDE/app/src/locales/ar_SA/messages.js:1-50]()
- [newIDE/app/src/locales/de_DE/messages.js:1-50]()

## Supported Languages

GDevelop currently supports 60+ languages with varying levels of translation completeness tracked via `translationRatio` values in `LocalesMetadata.js`.

### Translation Completeness Tiers

| Tier | Ratio Range | Description | Example Languages |
|------|-------------|-------------|-------------------|
| Tier 1 | 95%+ | Production-ready | Arabic (99.4%), Russian (99.3%), Chinese Simplified (99.3%), Japanese (99.3%), Polish (99.0%) |
| Tier 2 | 90-95% | Substantially complete | Czech, German, Spanish, French, Hungarian, Italian, Korean, Lithuanian, Ukrainian |
| Tier 3 | 50-90% | Usable with gaps | Filipino (95.0%), Danish (96.5%), Finnish (97.6%) |
| Tier 4 | <50% | Early stage | Afrikaans (5.6%), Azerbaijani (4.9%), Bulgarian (10.1%) |

The `pseudo_LOCALE` language (99.7% complete) is used for development testing to identify untranslated strings and verify layout handling.

**Sources:**
- [newIDE/app/src/locales/LocalesMetadata.js:3-358]()

## File Structure

Localization files are organized as follows:

```
newIDE/app/src/locales/
├── LocalesMetadata.js          # Auto-generated language registry
├── ar_SA/
│   └── messages.js            # Arabic translations
├── de_DE/
│   └── messages.js            # German translations
├── fr_FR/
│   └── messages.js            # French translations
├── zh_CN/
│   └── messages.js            # Chinese Simplified translations
└── [60+ other language dirs]
```

Each `messages.js` file exports an object with:
- `languageData` - Pluralization rules for the language
- `messages` - Key-value pairs mapping English source strings to translated strings

Directory names follow BCP 47 format: `{language}_{REGION}` (e.g., `pt_BR` for Brazilian Portuguese, `zh_TW` for Traditional Chinese).

**Sources:**
- [newIDE/app/src/locales/LocalesMetadata.js:1]()
- [newIDE/app/src/locales/ar_SA/messages.js:1]()
- [newIDE/app/src/locales/de_DE/messages.js:1]()

## Translation Workflow

### Runtime Translation Lookup

```mermaid
graph TB
    Component["React Component<br/>uses Trans or t()"]
    MessageKey["Message Key<br/>(English string)"]
    PreferencesContext["PreferencesContext<br/>getLanguage()"]
    LocalesMetadata["LocalesMetadata.js<br/>languageCode list"]
    MessagesJS["messages.js<br/>in selected locale dir"]
    TranslatedText["Translated Text<br/>rendered in UI"]
    
    Component -->|"Extracts"| MessageKey
    Component -->|"Queries"| PreferencesContext
    PreferencesContext -->|"Returns selected"| LocalesMetadata
    LocalesMetadata -->|"Points to"| MessagesJS
    MessageKey -->|"Lookup in"| MessagesJS
    MessagesJS -->|"Returns"| TranslatedText
    TranslatedText -->|"Renders"| Component
```

Translation lookup flow:
1. Component uses `<Trans>Add a new object</Trans>` or `t('Add a new object')`
2. PreferencesContext provides selected language code (e.g., `fr_FR`)
3. System loads `newIDE/app/src/locales/fr_FR/messages.js`
4. Message key `"Add a new object"` is looked up
5. Translated value `"Ajouter un nouvel objet"` is returned
6. Translated text is rendered in the UI

**Sources:**
- [newIDE/app/src/locales/fr_FR/messages.js:1-100]()
- [newIDE/app/src/locales/LocalesMetadata.js:1-359]()

## Code-to-Translation Mapping

The system maps code entities to translations through a consistent pattern:

```mermaid
graph LR
    SourceCode["JSX Component<br/>Trans component or t() function"]
    MessageKey["Message Key<br/>(English string)"]
    MessagesFile["messages.js<br/>(per locale)"]
    RenderedText["Rendered Translation<br/>(in UI)"]
    
    SourceCode -->|"Extract key"| MessageKey
    MessageKey -->|"Lookup in"| MessagesFile
    MessagesFile -->|"Return translated"| RenderedText
    
    PreferencesContext["PreferencesContext<br/>Selected language"]
    PreferencesContext -.->|"Determines which"| MessagesFile
```

Example flow:
1. Component uses: `<Trans>Add a new object</Trans>`
2. Key extracted: `"Add a new object"`
3. Current language from PreferencesContext: `fr_FR`
4. Lookup in: `newIDE/app/src/locales/fr_FR/messages.js`
5. Find: `"Add a new object": "Ajouter un nouvel objet"`
6. Render: "Ajouter un nouvel objet"

**Sources:**
- [newIDE/app/src/locales/fr_FR/messages.js:1-100]()

## Integration Points

The i18n system integrates with several other systems:

```mermaid
graph TB
    I18nSystem["i18n System<br/>Message Files + Metadata"]
    
    PrefsSystem["PreferencesContext<br/>Language Selection"]
    CompileScript["compile-translations.js<br/>Build-time Script"]
    UIComponents["React Components<br/>Trans/t() usage"]
    CrowdinImport["Crowdin Platform<br/>Translation Management"]
    
    CrowdinImport -->|"Downloads translations"| CompileScript
    CompileScript -->|"Generates"| I18nSystem
    PrefsSystem -->|"Selects locale from"| I18nSystem
    I18nSystem -->|"Provides translations to"| UIComponents
    
    UIComponents -.->|"User changes language in"| PrefsSystem
```

Key integration points:
1. **Build time**: `compile-translations.js` generates LocalesMetadata.js and message files
2. **Runtime**: PreferencesContext stores and provides selected language
3. **UI layer**: React components consume translations via i18n provider
4. **Translation platform**: Crowdin manages collaborative translation efforts

**Sources:**
- [newIDE/app/src/locales/LocalesMetadata.js:1-2]()

---

# Page: Localization Architecture

# Localization Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- newIDE/app/src/locales/LocalesMetadata.js
- newIDE/app/src/locales/af_ZA/messages.js
- newIDE/app/src/locales/ar_SA/messages.js
- newIDE/app/src/locales/az_AZ/messages.js
- newIDE/app/src/locales/bg_BG/messages.js
- newIDE/app/src/locales/bn_BD/messages.js
- newIDE/app/src/locales/ca_ES/messages.js
- newIDE/app/src/locales/cs_CZ/messages.js
- newIDE/app/src/locales/da_DK/messages.js
- newIDE/app/src/locales/de_DE/messages.js
- newIDE/app/src/locales/el_GR/messages.js
- newIDE/app/src/locales/es_ES/messages.js
- newIDE/app/src/locales/fa_IR/messages.js
- newIDE/app/src/locales/fi_FI/messages.js
- newIDE/app/src/locales/fil_PH/messages.js
- newIDE/app/src/locales/fr_FR/messages.js
- newIDE/app/src/locales/it_IT/messages.js
- newIDE/app/src/locales/ja_JP/messages.js
- newIDE/app/src/locales/pl_PL/messages.js
- newIDE/app/src/locales/pt_BR/messages.js
- newIDE/app/src/locales/ru_RU/messages.js
- newIDE/app/src/locales/uk_UA/messages.js
- newIDE/app/src/locales/zh_CN/messages.js

</details>



The localization architecture in GDevelop provides internationalization (i18n) capabilities, allowing the application to be used in multiple languages. This page explains the structure of `LocalesMetadata.js`, the translation compilation process, pluralization rules, message interpolation, and how UI components consume translations through the i18n framework.

## LocalesMetadata Structure

`LocalesMetadata.js` is a generated file that exports an array of locale metadata objects. Each entry describes a supported language and its translation status.

**LocalesMetadata.js Structure**

```mermaid
graph TD
    CompileScript["compile-translations.js"]
    LocalesMetadata["LocalesMetadata.js<br/>(generated)"]
    
    CompileScript -->|"generates"| LocalesMetadata
    
    LocalesMetadata -->|"exports array of"| MetadataEntry["Locale Metadata Entry"]
    
    MetadataEntry -->|"contains"| LangCode["languageCode<br/>(e.g. 'en', 'fr_FR')"]
    MetadataEntry -->|"contains"| LangName["languageName<br/>(English name)"]
    MetadataEntry -->|"contains"| NativeName["languageNativeName<br/>(native script)"]
    MetadataEntry -->|"contains"| TransRatio["translationRatio<br/>(0.0 to 1.0)"]
```

Each locale entry contains:
- `languageCode`: ISO locale identifier (e.g., `"ar_SA"`, `"de_DE"`, `"zh_CN"`)
- `languageName`: English name (e.g., `"Arabic"`, `"German"`, `"Chinese Simplified"`)
- `languageNativeName`: Name in native script (e.g., `"اَلْعَرَبِيَّةُ"`, `"Deutsch"`, `"简化字"`)
- `translationRatio`: Decimal ratio indicating translation completeness (e.g., `0.9937789962041332` for 99.38%)

Sources: [newIDE/app/src/locales/LocalesMetadata.js:1-358]()

## Translation Compilation Process

Translation files are generated by the `compile-translations.js` script, which processes source translation data and outputs compiled `messages.js` files for each locale.

**Compilation Flow**

```mermaid
flowchart TD
    SourceFiles["Source Translation Files<br/>(e.g., PO, JSON)"]
    CompileScript["compile-translations.js"]
    
    SourceFiles -->|"processed by"| CompileScript
    
    CompileScript -->|"generates"| LocalesMetadata["LocalesMetadata.js"]
    CompileScript -->|"generates"| MessageFiles["messages.js<br/>per locale"]
    
    MessageFiles -->|"contains"| ModuleExport["module.exports"]
    
    ModuleExport -->|"exports"| LanguageData["languageData:<br/>pluralization functions"]
    ModuleExport -->|"exports"| Messages["messages:<br/>translation map"]
    
    Messages -->|"maps keys to"| SimpleStrings["Simple Strings"]
    Messages -->|"maps keys to"| ParamFunctions["Parametric Functions"]
```

Each compiled `messages.js` file exports a CommonJS module with:

1. **`languageData`**: Contains the `plurals` function that determines which plural form to use based on a number
2. **`messages`**: An object mapping English message keys to translated strings or translation functions

Sources: [newIDE/app/src/locales/LocalesMetadata.js:1-2](), [newIDE/app/src/locales/ar_SA/messages.js:1](), [newIDE/app/src/locales/de_DE/messages.js:1]()

## Locale Directory Structure

```mermaid
graph TD
    LocalesDir["newIDE/app/src/locales/"]
    
    LocalesDir --> LocalesMeta["LocalesMetadata.js"]
    LocalesDir --> EnDir["en/"]
    LocalesDir --> FrDir["fr_FR/"]
    LocalesDir --> DeDir["de_DE/"]
    LocalesDir --> ZhDir["zh_CN/"]
    LocalesDir --> ArDir["ar_SA/"]
    LocalesDir --> OtherDirs["50+ other locale dirs"]
    
    EnDir --> EnMsg["messages.js"]
    FrDir --> FrMsg["messages.js"]
    DeDir --> DeMsg["messages.js"]
    ZhDir --> ZhMsg["messages.js"]
    ArDir --> ArMsg["messages.js"]
```

Each locale directory contains a `messages.js` file with translations for that language. The directory name corresponds to the `languageCode` in `LocalesMetadata.js`.

Sources: [newIDE/app/src/locales/ar_SA/messages.js:1](), [newIDE/app/src/locales/de_DE/messages.js:1](), [newIDE/app/src/locales/zh_CN/messages.js:1](), [newIDE/app/src/locales/fr_FR/messages.js:1]()

## Message Interpolation

Messages in the translation files can take two forms: simple strings or parametric functions that support variable interpolation.

### Simple String Messages

Direct key-to-string mappings for static text:

```javascript
"About GDevelop": "關於 GDevelop",
"Accept": "接受",
"Action": "執行"
```

### Parametric Messages

Functions that accept parameters and return arrays of string segments to be concatenated:

```javascript
"\"{0}\" will be the new build of this game published on gd.games. Continue?": function(a) {
  return ["\"", a("0"), "\" будет новой сборкой этой игры, опубликованной на gd.games. Продолжить?"];
}
```

**Message Interpolation Flow**

```mermaid
flowchart LR
    MessageKey["Message Key<br/>(English text)"]
    Params["Parameters<br/>(e.g., game name)"]
    
    MessageKey -->|"lookup in"| MessagesObject["messages object"]
    MessagesObject -->|"returns"| TranslationFunc["Translation Function"]
    
    Params -->|"passed to"| TranslationFunc
    TranslationFunc -->|"invokes"| ParamAccessor["Parameter Accessor<br/>a(paramName)"]
    
    ParamAccessor -->|"returns"| ParamValue["Parameter Value"]
    TranslationFunc -->|"returns"| StringArray["Array of String Parts"]
    StringArray -->|"joined into"| FinalString["Final Translated String"]
```

The parameter accessor function `a` retrieves named parameters (like `a("0")` or `a("maxLength")`), which are then interspersed with translated text segments.

Sources: [newIDE/app/src/locales/zh_CN/messages.js:1-10](), [newIDE/app/src/locales/ru_RU/messages.js:1-10](), [newIDE/app/src/locales/ar_SA/messages.js:1-10]()

## Pluralization Rules

Each language defines pluralization logic in the `languageData.plurals` function. This function determines which plural category to use based on a numeric value and whether the context is ordinal (e.g., "1st", "2nd") or cardinal (e.g., "1 item", "2 items").

### Pluralization Function Signature

The `plurals` function takes two parameters:
- `n`: The numeric value to pluralize
- `ord`: Boolean indicating ordinal (true) vs cardinal (false) context

It returns one of several plural categories: `"zero"`, `"one"`, `"two"`, `"few"`, `"many"`, or `"other"`.

### Example: Arabic Pluralization

Arabic has complex pluralization rules with six categories:

```javascript
"plurals": function(n, ord) {
  var s = String(n).split("."),
      t0 = Number(s[0]) == n,
      n100 = t0 && s[0].slice(-2);
  if (ord) return "other";
  return n == 0 ? "zero"
       : n == 1 ? "one"
       : n == 2 ? "two"
       : n100 >= 3 && n100 <= 10 ? "few"
       : n100 >= 11 && n100 <= 99 ? "many"
       : "other";
}
```

### Example: German Pluralization

German has simpler rules with two categories:

```javascript
"plurals": function(n, ord) {
  var s = String(n).split("."),
      v0 = !s[1];
  if (ord) return "other";
  return n == 1 && v0 ? "one" : "other";
}
```

### Example: Chinese Pluralization

Chinese doesn't distinguish plural forms grammatically:

```javascript
"plurals": function(n, ord) {
  if (ord) return "other";
  return "other";
}
```

**Pluralization Decision Flow**

```mermaid
flowchart TD
    NumValue["Numeric Value (n)"]
    OrdFlag["Ordinal Flag (ord)"]
    
    NumValue -->|"input to"| PluralsFunc["languageData.plurals(n, ord)"]
    OrdFlag -->|"input to"| PluralsFunc
    
    PluralsFunc -->|"analyzes"| NumProperties["Numeric Properties<br/>(integer, decimal, last digits)"]
    
    NumProperties -->|"applies"| LangRules["Language-Specific Rules"]
    
    LangRules -->|"returns"| Category["Plural Category"]
    
    Category -->|"one of"| Zero["'zero'"]
    Category -->|"one of"| One["'one'"]
    Category -->|"one of"| Two["'two'"]
    Category -->|"one of"| Few["'few'"]
    Category -->|"one of"| Many["'many'"]
    Category -->|"one of"| Other["'other'"]
```

Sources: [newIDE/app/src/locales/ar_SA/messages.js:1](), [newIDE/app/src/locales/de_DE/messages.js:1](), [newIDE/app/src/locales/zh_CN/messages.js:1]()

## Translation Completeness

The `translationRatio` in `LocalesMetadata.js` indicates how complete a translation is. Some languages like English, Arabic, German, and Chinese are nearly complete, while others may be partially translated. This helps users understand the expected translation quality for their language.

| Language | Translation Ratio |
|----------|------------------|
| Arabic | 99.1% |
| German | 97.8% |
| Chinese (Simplified) | 99.2% |
| Spanish | 98.4% |
| English | 7.4% (English is the source language) |
| Portuguese (Brazilian) | 98.5% |
| Russian | 98.9% |
| Ukrainian | 98.9% |
| Japanese | 99.1% |
| French | 97.7% |

Sources: [newIDE/app/src/locales/LocalesMetadata.js:10-15](), [newIDE/app/src/locales/LocalesMetadata.js:59-64](), [newIDE/app/src/locales/LocalesMetadata.js:346-351]()

## UI Translation Consumption

UI components consume translations through an i18n framework (likely `@lingui/react` or similar based on the message format). The framework provides:

1. A provider component that makes the current locale and messages available
2. Translation functions or components for formatting messages
3. Automatic fallback to English for missing translations

**Translation Lookup and Rendering**

```mermaid
sequenceDiagram
    participant Comp as "React Component"
    participant I18n as "i18n Framework"
    participant Loader as "Message Loader"
    participant Messages as "messages.js"
    
    Comp->>I18n: "Request translation<br/>(e.g., t`About GDevelop`)"
    I18n->>I18n: "Get current locale from context"
    I18n->>Loader: "Load messages for locale"
    Loader->>Messages: "Import messages.js"
    Messages-->>Loader: "Return module.exports"
    Loader-->>I18n: "Return messages object"
    I18n->>Messages: "Lookup key in messages"
    
    alt Message is string
        Messages-->>I18n: "Return translated string"
    else Message is function
        I18n->>I18n: "Extract parameters from call"
        I18n->>Messages: "Call function with params"
        Messages-->>I18n: "Return string array"
        I18n->>I18n: "Join array into string"
    end
    
    I18n-->>Comp: "Return localized text"
    Comp->>Comp: "Render translated text"
```

### Translation Access Patterns

Components access translations through:

1. **Template literals with tagged functions** (common pattern for `@lingui`):
   ```javascript
   t`About GDevelop`
   ```

2. **Message components with interpolation**:
   ```jsx
   <Trans id="Accept" />
   <Trans id="Active until {0}" values={{ 0: expiryDate }} />
   ```

3. **Plural-aware formatting**:
   ```javascript
   plural(count, {
     one: "1 child",
     other: "# children"
   })
   ```

The framework handles:
- Loading the appropriate `messages.js` file based on current locale
- Looking up message keys
- Invoking parametric functions with provided arguments
- Applying pluralization rules from `languageData.plurals`
- Falling back to English when translations are missing

Sources: [newIDE/app/src/locales/LocalesMetadata.js:1-358](), [newIDE/app/src/locales/ar_SA/messages.js:1](), [newIDE/app/src/locales/de_DE/messages.js:1]()

## Rich Text and Component Interpolation

Translations can include markup-like tags (e.g., `<0>`, `<1>`) that represent React components or formatting elements to be interpolated into the translated text.

### Component Placeholders

Numeric tags like `<0>`, `<1>`, `<2>` act as placeholders for components:

```javascript
"<0>Share your game</0> and start collecting data from your players to better understand them.":
  "<0>Поділіться своєю грою</0> та почніть збирати дані про своїх гравців, щоб краще їх розуміти."
```

When rendered, `<0>` might map to a link component, bold text, or other UI element. This allows:
- Preserving text structure across languages
- Reordering components to match grammar
- Nesting interactive elements in translations

### Nested Component Interpolation

Complex messages can nest multiple components:

```javascript
"<0>For every child in<1><2/>{0}</1>, store the child in variable<3><4/>{1}</3>, the child name in<5><6/>{2}</5>and do:</0>":
  function(a) {
    return ["<0>Pour chaque enfant dans <1><2/>", a("0"), "</1>, stocker l'enfant dans la variable <3><4/>", a("1"), "</3>, le nom de l'enfant dans <5><6/>", a("2"), "</5> et faire :</0>"];
  }
```

This example shows:
- Outer component `<0>` wrapping the entire message
- Component `<1>` with self-closing `<2/>` and parameter `{0}`
- Component `<3>` with self-closing `<4/>` and parameter `{1}`
- Component `<5>` with self-closing `<6/>` and parameter `{2}`

**Component Interpolation Flow**

```mermaid
flowchart TD
    TranslatedString["Translated String<br/>(with component tags)"]
    
    TranslatedString -->|"parsed by"| I18nRenderer["i18n Renderer"]
    
    I18nRenderer -->|"extracts"| Tags["Component Tags<br/>(e.g., <0>, <1>)"]
    I18nRenderer -->|"extracts"| Params["Parameters<br/>(e.g., {0}, {1})"]
    
    Tags -->|"maps to"| Components["React Components"]
    Params -->|"retrieves from"| ParamValues["Parameter Values"]
    
    Components -->|"combined with"| TextSegments["Text Segments"]
    ParamValues -->|"combined with"| TextSegments
    
    TextSegments -->|"renders as"| FinalUI["Final UI with<br/>components and text"]
```

Sources: [newIDE/app/src/locales/uk_UA/messages.js:1-10](), [newIDE/app/src/locales/fr_FR/messages.js:1-10](), [newIDE/app/src/locales/ar_SA/messages.js:1-10]()

## Pseudo-localization for Testing

The `pseudo_LOCALE` language is a special locale used for testing the localization system without real translations.

```javascript
{
  "languageCode": "pseudo_LOCALE",
  "languageName": "for development only",
  "languageNativeName": "Pseudolocalization",
  "translationRatio": 0.9965480616038237
}
```

This test locale helps identify:

- **String expansion**: Ensures UI accommodates longer translations (some languages need 30-50% more space)
- **Character encoding**: Verifies proper UTF-8 handling
- **RTL (right-to-left) text**: Tests bidirectional text rendering
- **Component interpolation**: Validates that tags like `<0>` are processed correctly
- **Parameter injection**: Checks that `{0}`, `{1}` placeholders work properly

Pseudolocalization typically generates text by:
1. Prefixing/suffixing strings with special characters (e.g., `[!!! Original Text !!!]`)
2. Replacing Latin characters with accented or extended Unicode equivalents
3. Expanding strings to simulate longer translations

Sources: [newIDE/app/src/locales/LocalesMetadata.js:226-231]()

## Translation System Integration

The translation system integrates with the rest of the GDevelop application through a translation context provider that makes translations available throughout the application.

```mermaid
flowchart TD
    subgraph "Translation Integration"
        App["GDevelop Application"]
        TransProvider["Translation Provider"]
        TransHook["Translation Hook"]
        TransFunc["Translation Function"]
        
        LocaleFiles["Locale Files"]
        LocaleMetadata["Locale Metadata"]
        
        App --> TransProvider
        TransProvider --> TransHook
        TransProvider --> TransFunc
        
        LocaleFiles --> TransProvider
        LocaleMetadata --> TransProvider
        
        UI["UI Components"] --> TransHook
        Services["Services"] --> TransFunc
    end
```

This architecture allows:
1. Components to access translations through hooks or functions
2. Centralized language switching
3. Consistent translation throughout the application
4. Dynamic loading of translation files

Sources: [newIDE/app/src/locales/LocalesMetadata.js:1-358]()

## Conclusion

The translation system in GDevelop is comprehensive, supporting numerous languages with a flexible message format that handles parameters, pluralization, and formatting. It enables the application to be accessible to users worldwide with a consistent experience across languages.

---

# Page: Message Files and Translation Coverage

# Message Files and Translation Coverage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- newIDE/app/src/locales/LocalesMetadata.js
- newIDE/app/src/locales/af_ZA/messages.js
- newIDE/app/src/locales/ar_SA/messages.js
- newIDE/app/src/locales/az_AZ/messages.js
- newIDE/app/src/locales/bg_BG/messages.js
- newIDE/app/src/locales/bn_BD/messages.js
- newIDE/app/src/locales/ca_ES/messages.js
- newIDE/app/src/locales/cs_CZ/messages.js
- newIDE/app/src/locales/da_DK/messages.js
- newIDE/app/src/locales/de_DE/messages.js
- newIDE/app/src/locales/el_GR/messages.js
- newIDE/app/src/locales/es_ES/messages.js
- newIDE/app/src/locales/fa_IR/messages.js
- newIDE/app/src/locales/fi_FI/messages.js
- newIDE/app/src/locales/fil_PH/messages.js
- newIDE/app/src/locales/fr_FR/messages.js
- newIDE/app/src/locales/it_IT/messages.js
- newIDE/app/src/locales/ja_JP/messages.js
- newIDE/app/src/locales/pl_PL/messages.js
- newIDE/app/src/locales/pt_BR/messages.js
- newIDE/app/src/locales/ru_RU/messages.js
- newIDE/app/src/locales/sr_CS/messages.js
- newIDE/app/src/locales/sr_SP/messages.js
- newIDE/app/src/locales/sv_SE/messages.js
- newIDE/app/src/locales/uk_UA/messages.js
- newIDE/app/src/locales/yo_NG/messages.js
- newIDE/app/src/locales/zh_CN/messages.js
- newIDE/app/src/locales/zh_TW/messages.js

</details>



This document describes the structure of translation message files, how translation completeness is tracked, and the organization of GDevelop's 60+ language localizations. For information about the overall localization architecture and how translations are loaded and used at runtime, see [Localization Architecture](#7.1).

## Purpose and Scope

The message files are the source of truth for all user-facing text in GDevelop. Each supported language has a dedicated `messages.js` file containing translations of every string in the application. The `LocalesMetadata.js` file tracks metadata about each locale, including its translation completeness ratio. This system allows contributors to:

- Add new languages by creating a new message file
- Track translation progress per language
- Define language-specific pluralization rules
- Support both static strings and parameterized translations

## Message File Organization

```mermaid
graph TB
    CompileScript["compile-translations.js<br/>(Build Script)"]
    LocalesMeta["LocalesMetadata.js<br/>(Generated Metadata)"]
    
    subgraph "Individual Locale Files"
        ArSA["ar_SA/messages.js<br/>translationRatio: 0.9937"]
        DeDE["de_DE/messages.js<br/>translationRatio: 0.9799"]
        ZhCN["zh_CN/messages.js<br/>translationRatio: 0.9926"]
        FrFR["fr_FR/messages.js<br/>translationRatio: 0.9725"]
        EnBase["en/messages.js<br/>translationRatio: 0.0919"]
        Others["...58 other locales"]
    end
    
    CompileScript -->|"Generates"| LocalesMeta
    CompileScript -->|"Analyzes"| ArSA
    CompileScript -->|"Analyzes"| DeDE
    CompileScript -->|"Analyzes"| ZhCN
    CompileScript -->|"Analyzes"| FrFR
    CompileScript -->|"Analyzes"| EnBase
    CompileScript -->|"Analyzes"| Others
    
    LocalesMeta -->|"References"| ArSA
    LocalesMeta -->|"References"| DeDE
    LocalesMeta -->|"References"| ZhCN
    LocalesMeta -->|"References"| FrFR
    LocalesMeta -->|"References"| EnBase
```

Sources: [newIDE/app/src/locales/LocalesMetadata.js:1-359]()

Each locale follows the structure `newIDE/app/src/locales/{languageCode}/messages.js` where `languageCode` uses the format `{language}_{REGION}` (e.g., `ar_SA` for Arabic-Saudi Arabia, `zh_CN` for Chinese Simplified).

## LocalesMetadata Structure

The `LocalesMetadata.js` file is auto-generated and contains an array of locale metadata objects:

| Field | Type | Description |
|-------|------|-------------|
| `languageCode` | string | Locale identifier (e.g., "ar_SA", "de_DE") |
| `languageName` | string | English name of the language |
| `languageNativeName` | string | Language name in native script |
| `translationRatio` | number | Decimal representing completion (0.0 to 1.0) |

**Example entries:**

```javascript
{
  "languageCode": "ar_SA",
  "languageName": "Arabic",
  "languageNativeName": "اَلْعَرَبِيَّةُ",
  "translationRatio": 0.9936762225969646
},
{
  "languageCode": "en",
  "languageName": "English",
  "languageNativeName": "English",
  "translationRatio": 0.09189907038512612
}
```

Sources: [newIDE/app/src/locales/LocalesMetadata.js:1-10](), [newIDE/app/src/locales/LocalesMetadata.js:71-75]()

The low `translationRatio` for English (9.2%) indicates it is the source language - most strings default to English when no translation exists.

## Message File Structure

```mermaid
graph TB
    MessageFile["messages.js Module"]
    
    subgraph "Exported Object"
        LangData["languageData Object"]
        Messages["messages Object"]
    end
    
    subgraph "languageData Contents"
        PluralsFunc["plurals Function<br/>(Defines plural rules)"]
    end
    
    subgraph "messages Contents"
        StaticMsg["Static String Mappings<br/>key: 'translated text'"]
        DynamicMsg["Dynamic Function Mappings<br/>key: function(params) {...}"]
    end
    
    MessageFile --> LangData
    MessageFile --> Messages
    
    LangData --> PluralsFunc
    Messages --> StaticMsg
    Messages --> DynamicMsg
```

Sources: [newIDE/app/src/locales/ar_SA/messages.js:1](), [newIDE/app/src/locales/de_DE/messages.js:1]()

Each `messages.js` file exports a module with two main properties:

### languageData Object

Contains a `plurals` function that implements language-specific pluralization rules. The function signature is:

```javascript
function(n, ord) {
  // Returns: "zero", "one", "two", "few", "many", or "other"
}
```

**Example - Arabic (6 plural forms):**

```javascript
languageData: {
  "plurals": function(n,ord){
    var s=String(n).split("."),
        t0=Number(s[0])==n,
        n100=t0&&s[0].slice(-2);
    if(ord)return"other";
    return n==0?"zero":
           n==1?"one":
           n==2?"two":
           n100>=3&&n100<=10?"few":
           n100>=11&&n100<=99?"many":
           "other"
  }
}
```

**Example - Japanese (no pluralization):**

```javascript
languageData: {
  "plurals": function(n,ord){
    if(ord)return"other";
    return"other"
  }
}
```

Sources: [newIDE/app/src/locales/ar_SA/messages.js:1](), [newIDE/app/src/locales/ja_JP/messages.js:1]()

### messages Object

Contains mappings from English message keys to translated strings or functions. Two types of translations exist:

**Static Translations:**

```javascript
"Accept": "قبول",  // Arabic
"Accept": "Accepter",  // French
"Accept": "接受",  // Chinese
```

**Dynamic Translations (with parameters):**

```javascript
"Add {newInstancesCount} instance(s) of object {object_name}": function(a) {
  return [
    "أضف ", a("newInstancesCount"), 
    " كائن(ات) من ", a("object_name")
  ];
}
```

Sources: [newIDE/app/src/locales/ar_SA/messages.js:1-100](), [newIDE/app/src/locales/de_DE/messages.js:1-100]()

## Translation Coverage Tiers

```mermaid
graph LR
    subgraph "High Coverage (97%+)"
        T1["Arabic: 99.37%<br/>Russian: 99.30%<br/>Chinese (Simp): 99.26%<br/>Japanese: 99.24%<br/>Czech: 98.86%<br/>Portuguese (BR): 98.81%<br/>13 more languages..."]
    end
    
    subgraph "Medium Coverage (50-97%)"
        T2["Filipino: 95.04%<br/>Finnish: 97.58%<br/>Danish: 96.50%<br/>3 more languages..."]
    end
    
    subgraph "Low Coverage (<50%)"
        T3["Hebrew: 17.11%<br/>Georgian: 11.90%<br/>Romanian: 10.98%<br/>Bulgarian: 10.14%<br/>22 more languages..."]
    end
    
    subgraph "Source Language"
        SRC["English: 9.19%<br/>(Source language)"]
    end
```

Sources: [newIDE/app/src/locales/LocalesMetadata.js:1-359]()

### High Coverage Languages (97%+)

The following languages have near-complete translations:

| Language | Code | Ratio | Native Name |
|----------|------|-------|-------------|
| Arabic | ar_SA | 0.9937 | اَلْعَرَبِيَّةُ |
| Russian | ru_RU | 0.9930 | Русский |
| Chinese (Simplified) | zh_CN | 0.9926 | 简化字 |
| Japanese | ja_JP | 0.9924 | 日本語 |
| Polish | pl_PL | 0.9902 | Polski |
| Ukrainian | uk_UA | 0.9906 | Українська |
| Czech | cs_CZ | 0.9886 | čeština |
| Portuguese (BR) | pt_BR | 0.9881 | Português brasileiro |
| Hungarian | hu_HU | 0.9846 | magyar |
| Persian | fa_IR | 0.9815 | فارسی |
| Italian | it_IT | 0.9813 | Italiano |
| Hindi | hi_IN | 0.9811 | हिन्दी |

Sources: [newIDE/app/src/locales/LocalesMetadata.js:10-160]()

### Medium Coverage Languages (50-97%)

| Language | Code | Ratio |
|----------|------|-------|
| Pseudolocalization | pseudo_LOCALE | 0.9965 |
| Danish | da_DK | 0.9650 |
| Finnish | fi_FI | 0.9758 |
| Filipino | fil_PH | 0.9504 |

Sources: [newIDE/app/src/locales/LocalesMetadata.js:53-105]()

### Low Coverage Languages (<50%)

Many partially translated languages exist, including:

| Language | Code | Ratio |
|----------|------|-------|
| Hebrew | he_IL | 0.1711 |
| Georgian | ka_GE | 0.1190 |
| Romanian | ro_RO | 0.1098 |
| Bulgarian | bg_BG | 0.1014 |
| Marathi | mr_IN | 0.0473 |
| Afrikaans | af_ZA | 0.0561 |

Sources: [newIDE/app/src/locales/LocalesMetadata.js:119-250]()

## Translation Key Patterns

```mermaid
graph TB
    subgraph "Static String Keys"
        A1["'Accept'"]
        A2["'Add'"]
        A3["'Active'"]
        A4["'About GDevelop'"]
    end
    
    subgraph "Parameterized Keys"
        B1["'Add {0} instance(s)'<br/>→ function(a)"]
        B2["'API key: {0}'<br/>→ function(a)"]
        B3["'{0} will be the new build'<br/>→ function(a)"]
    end
    
    subgraph "JSX/React Keys"
        C1["'<0>Share your game</0>'<br/>(Contains JSX tags)"]
        C2["'<0>{0}</0> set to {1}'<br/>(Mixed JSX + params)"]
    end
    
    subgraph "Special Format Keys"
        D1["'0,date'<br/>(Format specifier)"]
        D2["'0,number,number0'<br/>(Number format)"]
        D3["'/* Click here... */'<br/>(Code comment)"]
    end
```

Sources: [newIDE/app/src/locales/ar_SA/messages.js:1-100](), [newIDE/app/src/locales/de_DE/messages.js:1-100]()

### Static String Translations

Most translations are simple key-value mappings:

```javascript
"Abort": "إفشال",  // Arabic
"About GDevelop": "حول GDevelop",
"Accept": "قبول",
"Action": "إجراء"
```

### Parameterized Translations

Dynamic strings use numbered placeholders (`{0}`, `{1}`, etc.) and return arrays:

```javascript
"Add {newInstancesCount} instance(s) of object {object_name}": function(a){
  return [
    "أضف ",
    a("newInstancesCount"),
    " كائن(ات) من ",
    a("object_name")
  ];
}
```

### JSX-Embedded Translations

Some strings contain React JSX tags for formatting:

```javascript
"<0>Share your game</0> and start collecting data": 
  "<0>مشاركة لعبتك</0> والبدء بجمع بيانات"
```

The `<0>`, `<1>` tags are preserved and rendered as React components.

Sources: [newIDE/app/src/locales/ar_SA/messages.js:1-200]()

## Special Locale: Pseudolocalization

The `pseudo_LOCALE` is a development-only locale with 99.65% coverage used for testing:

```javascript
{
  "languageCode": "pseudo_LOCALE",
  "languageName": "for development only",
  "languageNativeName": "Pseudolocalization",
  "translationRatio": 0.996547144754316
}
```

Sources: [newIDE/app/src/locales/LocalesMetadata.js:227-231]()

This locale wraps strings in special characters to identify:
- Strings that are not internationalized
- UI layout issues with longer translated text
- Hard-coded strings that bypass the translation system

## Adding a New Language

To add a new language to GDevelop:

1. **Create the locale directory structure:**
   ```
   newIDE/app/src/locales/{language}_{REGION}/messages.js
   ```

2. **Define the module exports:**
   ```javascript
   module.exports = {
     languageData: {
       plurals: function(n, ord) {
         // Implement pluralization rules
         return "other";
       }
     },
     messages: {
       // Add translations
     }
   };
   ```

3. **Implement pluralization rules:**
   Reference the [CLDR Plural Rules](http://cldr.unicode.org/index/cldr-spec/plural-rules) for the target language to implement the `plurals` function correctly.

4. **Add message translations:**
   Translate strings from an existing complete language file (e.g., `ar_SA/messages.js` or `de_DE/messages.js`).

5. **Run the build script:**
   The `compile-translations.js` script will automatically:
   - Detect the new locale
   - Calculate its `translationRatio`
   - Add an entry to `LocalesMetadata.js`

Sources: [newIDE/app/src/locales/LocalesMetadata.js:1-5]()

## Translation Ratio Calculation

The `translationRatio` in `LocalesMetadata.js` represents the percentage of strings that have been translated. The calculation works as follows:

1. Count total message keys in the locale's `messages` object
2. Compare against the total number of translatable strings
3. Compute ratio: `translated_count / total_count`

A ratio of `0.9937` means 99.37% of strings are translated. English has a low ratio (0.0919) because it serves as the fallback source language - untranslated keys automatically use the English key itself as the display text.

Sources: [newIDE/app/src/locales/LocalesMetadata.js:1-359]()

## Translation File Size and Structure

Translation files vary significantly in size based on language characteristics and completeness:

| Language | File Lines | Coverage | Notes |
|----------|-----------|----------|-------|
| Arabic | ~2,093,000 | 99.37% | Complex pluralization, RTL text |
| German | ~931,000 | 97.99% | Compound words increase length |
| Chinese (Simplified) | ~1,118,000 | 99.26% | Compact character-based |
| French | ~970,000 | 97.25% | Moderate verbosity |
| Japanese | ~1,596,000 | 99.24% | Character-based with honorifics |
| Portuguese (BR) | ~951,000 | 98.81% | Latin script |

Sources: [newIDE/app/src/locales/ar_SA/messages.js:1](), [newIDE/app/src/locales/de_DE/messages.js:1](), [newIDE/app/src/locales/zh_CN/messages.js:1]()

The line counts are approximate and include both translation data and the exported module structure. Languages with complex pluralization rules (like Arabic with 6 forms) generate more code in the `plurals` function.