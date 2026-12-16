<!-- source: DeepWiki mcp.deepwiki.com · repo 4ian/GDevelop · page 2 Core Engine · fetched 2026-11-12 -->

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

