<!-- source: DeepWiki mcp.deepwiki.com · repo playcanvas/engine · page 4 Component Systems · fetched 2026-11-12 -->

# Component Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/framework/application.js
- src/framework/components/camera/component.js
- src/framework/components/camera/data.js
- src/framework/components/camera/system.js
- src/framework/components/light/component.js
- src/framework/components/light/data.js
- src/framework/components/light/system.js
- src/framework/components/model/component.js
- src/framework/components/model/data.js
- src/framework/components/model/system.js
- src/scene/camera.js
- src/scene/light.js
- src/scene/mesh.js
- src/scene/model.js
- src/scene/scene.js
- src/scene/skin.js

</details>



## Purpose and Scope

This document describes the Component System architecture in the PlayCanvas Engine, which implements an Entity-Component-System (ECS) pattern for managing entity behavior and rendering. Component Systems provide a modular way to add functionality to entities through reusable components.

For information about the Entity and scene graph hierarchy, see [Scene Graph and Transforms](#2.2). For the application lifecycle that orchestrates component systems, see [Application Lifecycle](#2.1). For information about specific rendering components (Model, Render, Camera, Light), see [Model and Render Components](#4.1), [Camera Component](#4.2), and [Light Component](#4.3).

---

## Architecture Overview

The component system architecture consists of three primary layers:

**ComponentSystem Layer**
- Manages component lifecycle and registration
- Stores component data in a central registry
- Provides factory methods for component creation
- Integrates with the application update loop

**Component Layer**
- Represents individual component instances attached to entities
- Exposes properties and methods for component behavior
- Manages references to underlying engine objects (e.g., `Light`, `Camera`, `Model`)

**Data Layer**
- Stores component state separately from component instances
- Enables serialization and cloning
- Provides default values for component properties

```mermaid
graph TB
    subgraph "Application Layer"
        App["AppBase<br/>systems: Map&lt;string, ComponentSystem&gt;"]
    end
    
    subgraph "System Layer"
        CompSys["ComponentSystem<br/>store: Map&lt;guid, ComponentData&gt;"]
        ModelSys["ModelComponentSystem"]
        CameraSys["CameraComponentSystem"]
        LightSys["LightComponentSystem"]
        
        CompSys --> ModelSys
        CompSys --> CameraSys
        CompSys --> LightSys
    end
    
    subgraph "Component Layer"
        Comp["Component<br/>system: ComponentSystem<br/>entity: Entity"]
        ModelComp["ModelComponent<br/>_model: Model"]
        CameraComp["CameraComponent<br/>_camera: Camera"]
        LightComp["LightComponent<br/>light: Light"]
        
        Comp --> ModelComp
        Comp --> CameraComp
        Comp --> LightComp
    end
    
    subgraph "Data Layer"
        ModelData["ModelComponentData<br/>enabled: boolean"]
        CameraData["CameraComponentData<br/>enabled: boolean"]
        LightData["LightComponentData<br/>type, color, intensity, etc."]
    end
    
    subgraph "Entity Layer"
        Entity["Entity<br/>model: ModelComponent<br/>camera: CameraComponent<br/>light: LightComponent"]
    end
    
    App --> CompSys
    ModelSys -.manages.-> ModelComp
    CameraSys -.manages.-> CameraComp
    LightSys -.manages.-> LightComp
    
    ModelComp -.stores in.-> ModelData
    CameraComp -.stores in.-> CameraData
    LightComp -.stores in.-> LightData
    
    Entity --> ModelComp
    Entity --> CameraComp
    Entity --> LightComp
    
    ModelComp --> Comp
    CameraComp --> Comp
    LightComp --> Comp
```

**Diagram: Component System Architecture**

Sources: [src/framework/application.js:122-188](), [src/framework/components/model/component.js:53-193](), [src/framework/components/camera/component.js:66-142](), [src/framework/components/light/component.js:61-136]()

---

## ComponentSystem Base Class

`ComponentSystem` is the abstract base class that all component systems extend. Each system manages a specific component type and is registered with the application.

### System Registration

Component systems are registered during application initialization. The `Application` class automatically registers all built-in systems:

```mermaid
graph LR
    App["Application.constructor"]
    AddSys["addComponentSystems"]
    Systems["ComponentSystem array"]
    AppInit["AppBase.init"]
    
    App --> AddSys
    AddSys --> Systems
    Systems --> AppInit
    
    Systems -.contains.-> RigidBody["RigidBodyComponentSystem"]
    Systems -.contains.-> Model["ModelComponentSystem"]
    Systems -.contains.-> Camera["CameraComponentSystem"]
    Systems -.contains.-> Light["LightComponentSystem"]
    Systems -.contains.-> Script["ScriptComponentSystem"]
    Systems -.contains.-> Element["ElementComponentSystem"]
```

**Diagram: System Registration Flow**

The application registers component systems in a specific order to handle dependencies:

| System Type | Purpose |
|-------------|---------|
| `RigidBodyComponentSystem` | Physics simulation |
| `CollisionComponentSystem` | Physics collision shapes |
| `ModelComponentSystem` | 3D model rendering |
| `RenderComponentSystem` | Mesh instance rendering |
| `CameraComponentSystem` | Scene cameras |
| `LightComponentSystem` | Scene lighting |
| `ScriptComponentSystem` | Custom behavior scripts |
| `ElementComponentSystem` | UI elements |
| `ParticleSystemComponentSystem` | Particle effects |
| `SpriteComponentSystem` | 2D sprites |

Sources: [src/framework/application.js:162-188]()

### Key System Properties

Each `ComponentSystem` instance maintains:

- `id`: String identifier (e.g., `"model"`, `"camera"`, `"light"`)
- `ComponentType`: Constructor for the component class
- `DataType`: Constructor for the data class
- `store`: Map of entity GUID to component data records
- `schema`: Array of property names for serialization

Sources: [src/framework/components/model/system.js:30-42](), [src/framework/components/camera/system.js:35-46](), [src/framework/components/light/system.js:25-34]()

---

## Component Base Class

`Component` is the base class for all components. Each component instance is attached to an `Entity` and managed by a `ComponentSystem`.

### Component Lifecycle

```mermaid
sequenceDiagram
    participant Entity
    participant System as "ComponentSystem"
    participant Component
    participant Data as "ComponentData"
    
    Entity->>System: addComponent(type, data)
    activate System
    System->>Data: new ComponentData()
    System->>Component: new Component(system, entity)
    System->>System: initializeComponentData(component, data)
    System->>System: store[entity.guid] = {entity, component, data}
    System-->>Entity: component
    deactivate System
    
    Entity->>Component: enabled = true
    Component->>System: fire('enable', entity)
    System->>Component: onEnable()
    
    Note over Entity,Data: Component is active
    
    Entity->>System: removeComponent(type)
    activate System
    System->>System: fire('beforeremove', entity, component)
    System->>Component: onRemove()
    System->>System: delete store[entity.guid]
    deactivate System
```

**Diagram: Component Lifecycle Sequence**

### Component Properties

All components share these base properties:

| Property | Type | Description |
|----------|------|-------------|
| `system` | `ComponentSystem` | The system that manages this component |
| `entity` | `Entity` | The entity this component is attached to |
| `enabled` | `boolean` | Whether the component is active |
| `data` | `ComponentData` | Serializable state data |

Sources: [src/framework/components/model/component.js:183-193](), [src/framework/components/camera/component.js:135-142]()

---

## Component Data Management

Component data is stored separately from component instances to enable efficient serialization and cloning.

### Data Storage Pattern

Each `ComponentSystem` maintains a `store` map that associates entity GUIDs with component records:

```javascript
// ComponentSystem.store structure
store = {
    [entityGuid]: {
        entity: Entity,
        component: Component,
        data: ComponentData
    }
}
```

### Data Access

Components access their data through the system's store:

```mermaid
graph LR
    Comp["Component"]
    Getter["get data()"]
    System["this.system"]
    Store["system.store"]
    GUID["entity.getGuid()"]
    Record["store[guid]"]
    Data["record.data"]
    
    Comp --> Getter
    Getter --> System
    Getter --> GUID
    System --> Store
    Store --> Record
    Record --> Data
    Getter -.returns.-> Data
```

**Diagram: Component Data Access Pattern**

Sources: [src/framework/components/light/component.js:97-100]()

### Component Cloning

Systems implement `cloneComponent()` to duplicate components with their data:

```mermaid
sequenceDiagram
    participant Source as "Source Entity"
    participant Clone as "Clone Entity"
    participant System as "ComponentSystem"
    
    Clone->>System: cloneComponent(source, clone)
    activate System
    System->>Source: Read component properties
    System->>System: Create data object
    System->>Clone: addComponent(clone, data)
    System->>Clone: Copy additional state
    System-->>Clone: cloned component
    deactivate System
```

**Diagram: Component Cloning Sequence**

Sources: [src/framework/components/model/system.js:84-147](), [src/framework/components/camera/system.js:114-148]()

---

## Major Component Categories

The engine provides component systems across several functional categories:

### Rendering Components

| Component | System | Purpose |
|-----------|--------|---------|
| `ModelComponent` | `ModelComponentSystem` | Renders 3D models and primitive shapes |
| `RenderComponent` | `RenderComponentSystem` | Renders individual mesh instances |
| `CameraComponent` | `CameraComponentSystem` | Defines viewpoint and rendering parameters |
| `LightComponent` | `LightComponentSystem` | Provides scene lighting |
| `SpriteComponent` | `SpriteComponentSystem` | Renders 2D sprites |
| `GSplatComponent` | `GSplatComponentSystem` | Renders gaussian splat point clouds |

### UI Components

| Component | System | Purpose |
|-----------|--------|---------|
| `ScreenComponent` | `ScreenComponentSystem` | UI container and screen space management |
| `ElementComponent` | `ElementComponentSystem` | UI elements (text, images, groups) |
| `ButtonComponent` | `ButtonComponentSystem` | Interactive button elements |
| `ScrollViewComponent` | `ScrollViewComponentSystem` | Scrollable content areas |
| `ScrollbarComponent` | `ScrollbarComponentSystem` | Scrollbar controls |
| `LayoutGroupComponent` | `LayoutGroupComponentSystem` | Automatic layout arrangement |
| `LayoutChildComponent` | `LayoutChildComponentSystem` | Child layout properties |

### Physics Components

| Component | System | Purpose |
|-----------|--------|---------|
| `RigidBodyComponent` | `RigidBodyComponentSystem` | Physics body simulation |
| `CollisionComponent` | `CollisionComponentSystem` | Physics collision shapes |
| `JointComponent` | `JointComponentSystem` | Physics constraints |

### Animation and Effects

| Component | System | Purpose |
|-----------|--------|---------|
| `AnimationComponent` | `AnimationComponentSystem` | Legacy animation playback |
| `AnimComponent` | `AnimComponentSystem` | Modern animation system |
| `ParticleSystemComponent` | `ParticleSystemComponentSystem` | Particle effects |

### Audio Components

| Component | System | Purpose |
|-----------|--------|---------|
| `SoundComponent` | `SoundComponentSystem` | 3D positional audio |
| `AudioListenerComponent` | `AudioListenerComponentSystem` | Audio receiver |

### Scripting Components

| Component | System | Purpose |
|-----------|--------|---------|
| `ScriptComponent` | `ScriptComponentSystem` | Custom behavior scripts |
| `ZoneComponent` | `ZoneComponentSystem` | Spatial zones |

Sources: [src/framework/application.js:163-187]()

---

## Integration with Application Lifecycle

Component systems integrate with the application's frame loop through event handlers:

```mermaid
graph TB
    App["AppBase.tick()"]
    PreUpdate["fire('preupdate', dt)"]
    Update["fire('update', dt)"]
    PostUpdate["fire('postupdate', dt)"]
    PreRender["fire('prerender')"]
    Render["Renderer.render()"]
    PostRender["fire('postrender')"]
    
    App --> PreUpdate
    PreUpdate --> Update
    Update --> PostUpdate
    PostUpdate --> PreRender
    PreRender --> Render
    Render --> PostRender
    
    Update -.triggers.-> ScriptUpdate["ScriptComponent.update"]
    Update -.triggers.-> PhysicsUpdate["Physics simulation"]
    PreRender -.triggers.-> CameraPreRender["CameraComponent.onAppPrerender"]
```

**Diagram: Component System Frame Integration**

### System Event Handlers

Component systems listen to application events to perform per-frame updates:

| Event | Handler | Example Systems |
|-------|---------|-----------------|
| `preupdate` | System-specific | Physics systems |
| `update` | `update(dt)` | Script system |
| `postupdate` | System-specific | Physics sync |
| `prerender` | `onAppPrerender()` | Camera system |

Sources: [src/framework/components/camera/system.js:156-160]()

---

## ModelComponent Example

The `ModelComponent` demonstrates key patterns used across all component systems:

### Component Properties

```mermaid
graph TB
    ModelComp["ModelComponent"]
    
    ModelComp --> Type["type<br/>'asset'|'box'|'sphere'|etc."]
    ModelComp --> Asset["asset: Asset|number<br/>Model asset reference"]
    ModelComp --> Model["model: Model<br/>Runtime model instance"]
    ModelComp --> Layers["layers: number[]<br/>Render layer IDs"]
    ModelComp --> Material["material: Material<br/>Override material"]
    ModelComp --> Shadows["castShadows: boolean<br/>receiveShadows: boolean"]
    ModelComp --> Mapping["mapping: Object<br/>Material overrides per mesh"]
```

**Diagram: ModelComponent Property Structure**

### Asset-Based vs Primitive Models

The `ModelComponent` supports two modes:

**Asset Mode (`type = 'asset'`)**
- Loads model from an `Asset`
- Supports material mapping per mesh instance
- Handles asset loading/unloading lifecycle

**Primitive Mode (`type = 'box'|'sphere'|'cone'|etc.`)**
- Creates procedural geometry
- Uses single material for all geometry
- No asset dependencies

Sources: [src/framework/components/model/component.js:285-314]()

### Layer Management

`ModelComponent` integrates with the scene's layer composition:

```mermaid
sequenceDiagram
    participant Comp as "ModelComponent"
    participant Scene as "Scene"
    participant Layers as "LayerComposition"
    participant Layer as "Layer"
    
    Comp->>Comp: layers = [LAYERID_WORLD]
    
    Note over Comp,Layer: Entity enabled
    
    Comp->>Scene: scene.layers
    Scene-->>Comp: LayerComposition
    Comp->>Layers: getLayerById(id)
    Layers-->>Comp: Layer
    Comp->>Layer: addMeshInstances(meshInstances)
    
    Note over Comp,Layer: Model is rendered
    
    Note over Comp,Layer: Entity disabled
    
    Comp->>Layer: removeMeshInstances(meshInstances)
```

**Diagram: Model Component Layer Integration**

Sources: [src/framework/components/model/component.js:602-629](), [src/framework/components/model/component.js:810-827]()

---

## CameraComponent Example

The `CameraComponent` demonstrates system integration with rendering:

### Camera Properties

The `CameraComponent` wraps a `Camera` instance and exposes rendering parameters:

| Property Group | Properties |
|----------------|-----------|
| **Projection** | `fov`, `aspectRatio`, `aspectRatioMode`, `nearClip`, `farClip`, `orthoHeight`, `projection` |
| **Viewport** | `rect`, `scissorRect`, `renderTarget` |
| **Clearing** | `clearColor`, `clearColorBuffer`, `clearDepthBuffer`, `clearStencilBuffer` |
| **Post-Processing** | `toneMapping`, `gammaCorrection`, `disablePostEffectsLayer` |
| **Advanced** | `aperture`, `shutter`, `sensitivity`, `cullFaces`, `flipFaces` |

Sources: [src/framework/components/camera/component.js:145-555]()

### Camera System Management

The `CameraComponentSystem` maintains an active camera list:

```mermaid
graph LR
    System["CameraComponentSystem<br/>cameras: CameraComponent[]"]
    
    System --> Cam1["Camera 1<br/>priority: 0"]
    System --> Cam2["Camera 2<br/>priority: 1"]
    System --> Cam3["Camera 3<br/>priority: 2"]
    
    Render["Renderer"]
    
    Cam1 -.renders first.-> Render
    Cam2 -.renders second.-> Render
    Cam3 -.renders third.-> Render
```

**Diagram: Camera System Priority Ordering**

Cameras render in priority order (lower values render first). The system maintains sorted order when cameras are added, removed, or their priority changes.

Sources: [src/framework/components/camera/system.js:162-173]()

---

## LightComponent Example

The `LightComponent` demonstrates data-driven component design:

### Light Types and Properties

```mermaid
graph TB
    LightComp["LightComponent"]
    
    LightComp --> Type["type: 'directional'|'omni'|'spot'"]
    
    Type --> DirProps["Directional Properties<br/>cascades, cascadeBlend,<br/>cascadeDistribution"]
    Type --> OmniProps["Omni Properties<br/>range, falloffMode"]
    Type --> SpotProps["Spot Properties<br/>range, innerConeAngle,<br/>outerConeAngle"]
    
    LightComp --> Common["Common Properties"]
    Common --> Color["color, intensity, luminance"]
    Common --> Shadows["castShadows, shadowResolution,<br/>shadowBias, shadowIntensity"]
    Common --> Cookie["cookie, cookieChannel,<br/>cookieFalloff"]
```

**Diagram: Light Component Property Organization**

### Shadow Configuration

Shadow properties vary by light type:

| Property | Directional | Omni | Spot |
|----------|------------|------|------|
| `castShadows` | ✓ | ✓ | ✓ |
| `shadowResolution` | ✓ | ✓ | ✓ |
| `shadowBias` | ✓ | ✓ | ✓ |
| `numCascades` | ✓ | ✗ | ✗ |
| `cascadeBlend` | ✓ | ✗ | ✗ |
| `shadowDistance` | ✓ | ✗ | ✗ |

Sources: [src/framework/components/light/component.js:139-491]()

### Light System Integration

The `LightComponentSystem` manages light lifecycle:

```mermaid
sequenceDiagram
    participant System as "LightComponentSystem"
    participant Comp as "LightComponent"
    participant Light as "Light"
    participant Scene as "Scene"
    participant Layers as "Layers"
    
    System->>Light: new Light(device, clusteredEnabled)
    System->>Light: light._node = entity
    System->>Comp: component.data.light = light
    
    Comp->>Comp: enabled = true
    Comp->>Light: light.enabled = true
    Comp->>Scene: scene.updateShaders = true
    
    Comp->>Layers: Add to layers
    
    Note over System,Layers: Light affects rendering
```

**Diagram: Light Component Initialization**

Sources: [src/framework/components/light/system.js:36-76]()

---

## System Property Setters

Component properties use a common setter pattern that combines validation, change detection, and system notification:

```javascript
// Pattern used in components
set property(value) {
    this._setValue('property', value, function (newValue, oldValue) {
        // Apply to underlying engine object
        this.light.property = newValue;
        
        // Trigger system updates if needed
        this.refreshProperties();
    });
}
```

This pattern:
1. Validates the value
2. Stores it in component data
3. Calls an optional change handler
4. Triggers system-level updates

The change handler can:
- Update the underlying engine object (`Light`, `Camera`, `Model`)
- Mark shaders for recompilation
- Update layer composition
- Invalidate cached data

Sources: [src/framework/components/light/component.js:150-154](), [src/framework/components/light/component.js:285-289]()

---

## Summary

The Component System architecture provides:

1. **Modularity**: Each system manages one aspect of entity behavior
2. **Extensibility**: New component types can be added by extending base classes
3. **Data Separation**: Component data is separate from runtime instances
4. **Lifecycle Management**: Systems handle component creation, initialization, and cleanup
5. **Frame Integration**: Systems participate in the application update/render loop
6. **Layer Integration**: Rendering components integrate with the scene's layer composition

The system supports 23+ component types organized into categories: rendering, UI, physics, animation, audio, and scripting. Each system follows consistent patterns for registration, data management, and lifecycle events.

Sources: [src/framework/application.js:74-219](), [src/framework/components/model/system.js:1-157](), [src/framework/components/camera/system.js:1-185](), [src/framework/components/light/system.js:1-112]()

---

