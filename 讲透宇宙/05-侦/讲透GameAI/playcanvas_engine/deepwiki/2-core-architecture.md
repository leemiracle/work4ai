<!-- source: DeepWiki mcp.deepwiki.com · repo playcanvas/engine · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/core/constants.js
- src/core/tracing.js
- src/deprecated/deprecated.js
- src/framework/app-base.js
- src/framework/application.js
- src/framework/asset/asset-file.js
- src/framework/asset/asset-list-loader.js
- src/framework/asset/asset-reference.js
- src/framework/asset/asset-registry.js
- src/framework/asset/asset.js
- src/framework/asset/constants.js
- src/framework/components/camera/component.js
- src/framework/components/camera/data.js
- src/framework/components/camera/system.js
- src/framework/components/light/component.js
- src/framework/components/light/data.js
- src/framework/components/light/system.js
- src/framework/components/model/component.js
- src/framework/components/model/data.js
- src/framework/components/model/system.js
- src/index.js
- src/scene/camera.js
- src/scene/light.js
- src/scene/mesh.js
- src/scene/model.js
- src/scene/scene.js
- src/scene/skin.js

</details>



The PlayCanvas Engine is built on several core architectural patterns that work together to provide a flexible, component-based game engine. This document provides an overview of these fundamental systems and how they interact. For detailed information about specific subsystems, see:

- [Application Lifecycle](#2.1) - Application initialization and main update loop
- [Scene Graph and Transforms](#2.2) - Hierarchical scene organization
- [Entity-Component System](#2.3) - Game object composition pattern
- [Asset Management](#2.4) - Resource loading and management

## Architectural Overview

The engine's architecture is organized into four main layers that interact to form a complete game engine:

```mermaid
graph TB
    subgraph "Application Layer"
        AppBase["AppBase/Application"]
        Init["Initialization"]
        MainLoop["Main Update Loop"]
    end
    
    subgraph "Scene Layer"
        Scene["Scene"]
        LayerComp["LayerComposition"]
        GraphNode["GraphNode Hierarchy"]
    end
    
    subgraph "Entity-Component System"
        Entity["Entity"]
        CompSys["ComponentSystem Registry"]
        Component["Component Instances"]
    end
    
    subgraph "Asset Management"
        AssetReg["AssetRegistry"]
        ResLoader["ResourceLoader"]
        Handlers["ResourceHandler(s)"]
    end
    
    AppBase --> Scene
    AppBase --> CompSys
    AppBase --> AssetReg
    
    Scene --> LayerComp
    Scene --> GraphNode
    
    Entity -.inherits.-> GraphNode
    Entity --> Component
    CompSys -.manages.-> Component
    
    AssetReg --> ResLoader
    ResLoader --> Handlers
    
    Component -.uses.-> AssetReg
```

**Sources:** [src/framework/app-base.js:111-244](), [src/framework/application.js:74-147](), [src/scene/scene.js:32-368]()

## Application Layer

The application layer is the top-level coordinator for the entire engine. It manages the lifecycle of the application and provides access to all major subsystems.

### Core Classes

| Class | File | Purpose |
|-------|------|---------|
| `AppBase` | [src/framework/app-base.js]() | Base application functionality, manages core systems |
| `Application` | [src/framework/application.js]() | Convenience subclass that auto-registers all component systems and resource handlers |
| `AppOptions` | [src/framework/app-options.js]() | Configuration container for application initialization |

### Application Structure

```mermaid
graph TB
    App["AppBase"]
    
    subgraph "Core Systems"
        Device["graphicsDevice: GraphicsDevice"]
        SceneInst["scene: Scene"]
        Root["root: Entity"]
        Systems["systems: ComponentSystemRegistry"]
        Assets["assets: AssetRegistry"]
        Loader["loader: ResourceLoader"]
    end
    
    subgraph "Managers"
        Batcher["batcher: BatchManager"]
        SoundMgr["soundManager: SoundManager"]
        Lightmapper["lightmapper: Lightmapper"]
    end
    
    subgraph "Input"
        Keyboard["keyboard: Keyboard"]
        Mouse["mouse: Mouse"]
        Touch["touch: TouchDevice"]
        Gamepads["gamepads: GamePads"]
    end
    
    App --> Device
    App --> SceneInst
    App --> Root
    App --> Systems
    App --> Assets
    App --> Loader
    App --> Batcher
    App --> SoundMgr
    App --> Keyboard
    App --> Mouse
    App --> Touch
```

**Sources:** [src/framework/app-base.js:127-244](), [src/framework/application.js:122-147]()

### Initialization Sequence

When an application is created, it follows this initialization flow:

1. **Device Creation**: A `GraphicsDevice` is created or provided [src/framework/application.js:149-159]()
2. **Component Systems Registration**: All `ComponentSystem` instances are registered with `ComponentSystemRegistry` [src/framework/application.js:162-188]()
3. **Resource Handlers Registration**: All `ResourceHandler` instances are registered with `ResourceLoader` [src/framework/application.js:190-218]()
4. **Scene Setup**: A `Scene` instance is created and configured [src/framework/app-base.js:447-450]()
5. **Root Entity Creation**: The root `Entity` is created to serve as the scene hierarchy root [src/framework/app-base.js:453-458]()
6. **Layer Composition**: Default rendering layers are created [src/framework/app-base.js:460-556]()

**Sources:** [src/framework/app-base.js:447-556](), [src/framework/application.js:122-147]()

### Main Update Loop

The application runs a continuous update loop that processes frame updates and rendering:

```mermaid
graph TD
    Start["tick()"]
    UpdateTime["Calculate dt"]
    UpdateSystems["Update ComponentSystems"]
    UpdateEntities["Process Entity Events"]
    BeginFrame["Begin Frame"]
    Render["Render Frame"]
    EndFrame["End Frame"]
    RequestNext["Request Next Frame"]
    
    Start --> UpdateTime
    UpdateTime --> UpdateSystems
    UpdateSystems --> UpdateEntities
    UpdateEntities --> BeginFrame
    BeginFrame --> Render
    Render --> EndFrame
    EndFrame --> RequestNext
    RequestNext -.callback.-> Start
```

The tick cycle processes the following stages:

1. **Time Calculation**: Delta time is computed and clamped [src/framework/app-base.js:1217-1221]()
2. **Component System Updates**: All component systems execute their `update()` methods [src/framework/app-base.js:1228-1251]()
3. **Fixed Updates**: Systems with fixed timesteps execute their `fixedUpdate()` [src/framework/app-base.js:1253-1270]()
4. **Post-Update**: Systems execute `postUpdate()` for cleanup [src/framework/app-base.js:1272-1280]()
5. **Rendering**: The frame is rendered using `ForwardRenderer` [src/framework/app-base.js:1285-1291]()

**Sources:** [src/framework/app-base.js:1186-1305]()

## Scene Management

The `Scene` class represents the game world and manages scene-wide properties, the scene hierarchy, and rendering configuration.

### Scene Structure

```mermaid
graph TB
    Scene["Scene"]
    
    subgraph "Scene Properties"
        Ambient["ambientLight: Color"]
        Exposure["exposure: number"]
        Fog["fog: FogParams"]
        Skybox["skybox: Texture"]
        EnvAtlas["envAtlas: Texture"]
    end
    
    subgraph "Scene Hierarchy"
        Root["root: Entity"]
        Entities["Child Entities"]
    end
    
    subgraph "Rendering Organization"
        Layers["layers: LayerComposition"]
        Lighting["lighting: LightingParams"]
        Sky["sky: Sky"]
    end
    
    Scene --> Ambient
    Scene --> Exposure
    Scene --> Fog
    Scene --> Skybox
    Scene --> EnvAtlas
    Scene --> Root
    Scene --> Layers
    Scene --> Lighting
    Scene --> Sky
    
    Root --> Entities
```

**Sources:** [src/scene/scene.js:32-368]()

### Key Scene Properties

| Property | Type | Purpose |
|----------|------|---------|
| `root` | `Entity` | Root entity of the scene hierarchy |
| `layers` | `LayerComposition` | Defines rendering order and layer configuration |
| `ambientLight` | `Color` | Scene-wide ambient lighting |
| `fog` | `FogParams` | Fog configuration |
| `skybox` | `Texture` | Skybox cubemap texture |
| `envAtlas` | `Texture` | Environment lighting atlas for IBL |
| `lighting` | `LightingParams` | Clustered lighting configuration |

**Sources:** [src/scene/scene.js:145-543]()

### Layer Composition

The scene uses a `LayerComposition` to organize renderable objects into layers, which control rendering order and per-layer settings. Each layer can contain:

- Mesh instances
- Lights
- Cameras
- Custom render callbacks

Layers are rendered in the order defined by the composition, allowing fine-grained control over rendering order (e.g., world → skybox → UI).

**Sources:** [src/scene/scene.js:489-507](), [src/scene/composition/layer-composition.js:20-83]()

## Entity-Component System

The engine implements an Entity-Component-System (ECS) architecture that promotes composition over inheritance. Entities are containers for components, and component systems manage the lifecycle and logic of their respective components.

### ECS Architecture

```mermaid
graph TB
    subgraph "Entity Hierarchy"
        Entity["Entity"]
        GraphNode["GraphNode (Transform)"]
        Children["Child Entities"]
    end
    
    subgraph "Component Layer"
        ModelComp["ModelComponent"]
        CameraComp["CameraComponent"]
        LightComp["LightComponent"]
        ScriptComp["ScriptComponent"]
        OtherComps["Other Components..."]
    end
    
    subgraph "System Layer"
        ModelSys["ModelComponentSystem"]
        CameraSys["CameraComponentSystem"]
        LightSys["LightComponentSystem"]
        ScriptSys["ScriptComponentSystem"]
        OtherSys["Other Systems..."]
        Registry["ComponentSystemRegistry"]
    end
    
    Entity -.inherits.-> GraphNode
    Entity --> Children
    Entity --> ModelComp
    Entity --> CameraComp
    Entity --> LightComp
    Entity --> ScriptComp
    
    ModelSys -.manages.-> ModelComp
    CameraSys -.manages.-> CameraComp
    LightSys -.manages.-> LightComp
    ScriptSys -.manages.-> ScriptComp
    
    Registry --> ModelSys
    Registry --> CameraSys
    Registry --> LightSys
    Registry --> ScriptSys
    Registry --> OtherSys
```

**Sources:** [src/framework/entity.js](), [src/framework/components/component.js](), [src/framework/components/system.js]()

### Entity

An `Entity` represents a game object in the scene. It inherits from `GraphNode` to provide transform hierarchy capabilities and acts as a container for `Component` instances.

Key characteristics:
- Each entity has a unique GUID
- Entities form a parent-child hierarchy
- Entities can have multiple components attached
- Transform operations (position, rotation, scale) are inherited from `GraphNode`

**Sources:** [src/framework/entity.js]()

### Component

A `Component` adds specific functionality to an entity (e.g., rendering, physics, scripting). Components are data-focused and contain the state for their functionality.

Common components include:
- `ModelComponent` - Renders 3D models [src/framework/components/model/component.js]()
- `CameraComponent` - Defines a camera viewpoint [src/framework/components/camera/component.js]()
- `LightComponent` - Provides scene lighting [src/framework/components/light/component.js]()
- `ScriptComponent` - Executes custom game logic

**Sources:** [src/framework/components/component.js]()

### ComponentSystem

A `ComponentSystem` manages all instances of a specific component type. It handles:
- Component initialization and destruction
- Per-frame updates (`update()`, `fixedUpdate()`, `postUpdate()`)
- Component lifecycle events
- Communication between components and the engine

Example systems:
- `ModelComponentSystem` [src/framework/components/model/system.js]()
- `CameraComponentSystem` [src/framework/components/camera/system.js]()
- `LightComponentSystem` [src/framework/components/light/system.js]()

**Sources:** [src/framework/components/system.js](), [src/framework/components/registry.js]()

### Component Registration

The `Application` class automatically registers all built-in component systems during initialization:

```mermaid
graph LR
    App["Application"]
    Registry["ComponentSystemRegistry"]
    
    App -->|"addComponentSystems()"| Registry
    
    subgraph "Registered Systems"
        RigidBody["RigidBodyComponentSystem"]
        Model["ModelComponentSystem"]
        Camera["CameraComponentSystem"]
        Light["LightComponentSystem"]
        Script["ScriptComponentSystem"]
        Others["... 20+ more systems"]
    end
    
    Registry --> RigidBody
    Registry --> Model
    Registry --> Camera
    Registry --> Light
    Registry --> Script
    Registry --> Others
```

**Sources:** [src/framework/application.js:162-188]()

## Asset Management

The asset management system handles loading, caching, and lifetime management of all engine resources including models, textures, scripts, audio, and more.

### Asset Management Architecture

```mermaid
graph TB
    subgraph "Asset Definition"
        Asset["Asset"]
        AssetID["id: number"]
        AssetType["type: string"]
        AssetURL["file.url: string"]
        AssetData["data: object"]
        AssetResource["resource: Resource"]
    end
    
    subgraph "Registration & Loading"
        Registry["AssetRegistry"]
        Loader["ResourceLoader"]
        Handler["ResourceHandler"]
    end
    
    subgraph "Resource Handlers"
        ModelHandler["ModelHandler"]
        TextureHandler["TextureHandler"]
        ScriptHandler["ScriptHandler"]
        AudioHandler["AudioHandler"]
        OtherHandlers["... 15+ handlers"]
    end
    
    Registry -->|"load(asset)"| Loader
    Loader -->|"route by type"| Handler
    
    Handler -.implements.-> ModelHandler
    Handler -.implements.-> TextureHandler
    Handler -.implements.-> ScriptHandler
    Handler -.implements.-> AudioHandler
    Handler -.implements.-> OtherHandlers
    
    Asset --> AssetID
    Asset --> AssetType
    Asset --> AssetURL
    Asset --> AssetData
    Asset --> AssetResource
    
    Registry -->|"tracks"| Asset
```

**Sources:** [src/framework/asset/asset-registry.js](), [src/framework/handlers/loader.js]()

### Asset Registry

The `AssetRegistry` is the central repository for all assets in the application. It provides:

- **Asset Lookup**: Find assets by ID, URL, or tags
- **Loading Management**: Trigger asset loading and track progress
- **Event System**: Notify when assets are added, loaded, or removed
- **Lifecycle Management**: Handle asset creation and destruction

Key methods:
- `add(asset)` - Register a new asset
- `load(asset)` - Begin loading an asset
- `get(id)` - Retrieve an asset by ID
- `find(name, type)` - Search for assets

**Sources:** [src/framework/asset/asset-registry.js]()

### Resource Loader

The `ResourceLoader` manages the actual loading of asset data. It:

1. Routes load requests to the appropriate `ResourceHandler` based on asset type
2. Manages the download/parsing pipeline
3. Caches loaded resources
4. Handles load errors and retries

**Sources:** [src/framework/handlers/loader.js]()

### Resource Handlers

Each asset type has a dedicated `ResourceHandler` that knows how to load and parse that type. The `Application` class registers all handlers during initialization:

| Handler | Asset Type | Output Resource |
|---------|------------|-----------------|
| `ModelHandler` | `'model'`, `'render'` | `Model` with mesh instances |
| `TextureHandler` | `'texture'` | `Texture` |
| `MaterialHandler` | `'material'` | `Material` |
| `ScriptHandler` | `'script'` | JavaScript code |
| `AudioHandler` | `'audio'` | `Sound` |
| `ContainerHandler` | `'container'` | `ContainerResource` (GLB) |

**Sources:** [src/framework/application.js:190-218](), [src/framework/handlers/handler.js]()

### Asset Loading Flow

```mermaid
sequenceDiagram
    participant Component
    participant AssetRegistry
    participant ResourceLoader
    participant Handler
    participant Device
    
    Component->>AssetRegistry: load(asset)
    AssetRegistry->>ResourceLoader: load(url, type)
    ResourceLoader->>Handler: load(url, callback)
    Handler->>Device: fetch resource data
    Device-->>Handler: raw data
    Handler->>Handler: parse/process
    Handler-->>ResourceLoader: resource
    ResourceLoader-->>AssetRegistry: resource
    AssetRegistry->>Asset: asset.resource = resource
    AssetRegistry->>Component: 'load' event
```

**Sources:** [src/framework/asset/asset-registry.js](), [src/framework/handlers/loader.js]()

## Initialization and Runtime Flow

Understanding how these systems work together during initialization and runtime is crucial for working with the engine.

### Initialization Flow

```mermaid
graph TD
    Create["new Application(canvas, options)"]
    CreateDevice["Create GraphicsDevice"]
    RegisterSystems["Register ComponentSystems"]
    RegisterHandlers["Register ResourceHandlers"]
    InitScene["Initialize Scene"]
    CreateRoot["Create Root Entity"]
    SetupLayers["Setup LayerComposition"]
    Ready["Application Ready"]
    
    Create --> CreateDevice
    CreateDevice --> RegisterSystems
    RegisterSystems --> RegisterHandlers
    RegisterHandlers --> InitScene
    InitScene --> CreateRoot
    CreateRoot --> SetupLayers
    SetupLayers --> Ready
```

**Sources:** [src/framework/application.js:122-147](), [src/framework/app-base.js:447-556]()

### Runtime Flow (Per Frame)

During each frame, the engine executes the following sequence:

1. **Update Phase**
   - Calculate delta time
   - Execute `ComponentSystem.update()` for all systems
   - Process entity hierarchy changes
   - Update transforms

2. **Fixed Update Phase**
   - Execute `ComponentSystem.fixedUpdate()` at fixed timesteps
   - Physics simulation

3. **Post-Update Phase**
   - Execute `ComponentSystem.postUpdate()`
   - Finalize frame state

4. **Render Phase**
   - Cull visible objects per camera
   - Sort draw calls
   - Render shadow maps
   - Render scene layers
   - Apply post-processing

**Sources:** [src/framework/app-base.js:1186-1305]()

### Scene Rendering Integration

The scene is rendered by coordinating multiple systems:

```mermaid
graph TB
    Renderer["ForwardRenderer"]
    Scene["Scene"]
    Layers["LayerComposition"]
    Cameras["Active Cameras"]
    
    subgraph "Culling & Sorting"
        Cull["Frustum Culling"]
        Sort["Sort by Layer/Material"]
    end
    
    subgraph "Rendering"
        Shadows["Shadow Passes"]
        Forward["Forward Passes"]
        PostFX["Post-Processing"]
    end
    
    Renderer --> Scene
    Scene --> Layers
    Layers --> Cameras
    
    Cameras --> Cull
    Cull --> Sort
    Sort --> Shadows
    Shadows --> Forward
    Forward --> PostFX
```

**Sources:** [src/scene/renderer/forward-renderer.js:75-144](), [src/framework/app-base.js:1285-1291]()

## Key Architectural Patterns

### Separation of Concerns

The architecture maintains clear boundaries between:
- **Application management** (AppBase)
- **Scene representation** (Scene, Entity)
- **Rendering** (ForwardRenderer, GraphicsDevice)
- **Resource management** (AssetRegistry, ResourceLoader)

### Component Composition

Instead of deep inheritance hierarchies, entities gain functionality through component composition. This allows:
- Flexible object definitions
- Easy addition/removal of capabilities
- Reusable component types
- Decoupled systems

### Event-Driven Communication

Systems communicate through events rather than direct coupling:
- `EventHandler` base class for pub/sub
- Asset loading events
- Component lifecycle events
- Scene hierarchy events

**Sources:** [src/core/event-handler.js]()

### Registry Pattern

Multiple systems use registries to manage collections:
- `ComponentSystemRegistry` for component systems
- `AssetRegistry` for assets
- `SceneRegistry` for scenes
- `BundleRegistry` for asset bundles

This pattern provides centralized lookup and lifecycle management.

**Sources:** [src/framework/components/registry.js](), [src/framework/asset/asset-registry.js](), [src/framework/scene-registry.js](), [src/framework/bundle/bundle-registry.js]()

---

