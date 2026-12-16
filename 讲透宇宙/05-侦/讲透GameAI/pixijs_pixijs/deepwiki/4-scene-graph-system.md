<!-- source: DeepWiki mcp.deepwiki.com · repo pixijs/pixijs · page 4 Scene Graph System · fetched 2026-11-12 -->

# Scene Graph System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/scene/container/Container.ts
- src/scene/container/__tests__/Container.Events.test.ts
- src/scene/container/__tests__/Container.Visual.test.ts
- src/scene/container/__tests__/Container.test.ts
- src/scene/container/container-mixins/childrenHelperMixin.ts
- src/scene/graphics/shared/Graphics.ts
- src/scene/mesh/shared/Mesh.ts
- src/scene/particle-container/shared/ParticleContainer.ts
- src/scene/sprite-nine-slice/NineSliceSprite.ts
- src/scene/sprite-tiling/TilingSprite.ts
- src/scene/sprite/Sprite.ts
- src/scene/text-bitmap/BitmapText.ts
- src/scene/text-html/HTMLText.ts
- src/scene/text/AbstractText.ts
- src/scene/text/Text.ts
- src/scene/view/ViewContainer.ts

</details>



The Scene Graph System provides the hierarchical display object structure that forms the foundation of PixiJS rendering. It manages parent-child relationships, coordinate transformations, and the organization of visual elements into a tree structure that can be efficiently rendered.

For information about the rendering pipeline that processes scene graph objects, see [Rendering Pipeline](#3.1). For details about specific display object implementations, see [Display Objects](#4.2).

## Core Architecture

The scene graph is built on two fundamental base classes that establish the hierarchy and rendering capabilities:

```mermaid
graph TD
    Container["Container<br/>(Base Display Object)"] --> ViewContainer["ViewContainer<br/>(Renderable Base)"]
    Container --> |"extends"| ContainerImpl["Container Implementation<br/>• Transform Management<br/>• Child Hierarchy<br/>• Event System"]
    ViewContainer --> |"extends"| ViewImpl["ViewContainer Implementation<br/>• Bounds Calculation<br/>• Hit Testing<br/>• GPU Data Management"]
    
    ViewContainer --> Sprite["Sprite"]
    ViewContainer --> Text["Text"]
    ViewContainer --> Graphics["Graphics"]
    ViewContainer --> Mesh["Mesh"]
    ViewContainer --> TilingSprite["TilingSprite"]
    ViewContainer --> NineSliceSprite["NineSliceSprite"]
    ViewContainer --> BitmapText["BitmapText"]
    ViewContainer --> HTMLText["HTMLText"]
    
    Container --> |"can contain"| Container
    ViewContainer --> |"can contain"| Container
```

**Sources:** [src/scene/container/Container.ts:41-41](), [src/scene/view/ViewContainer.ts:5-30](), [src/scene/sprite/Sprite.ts:134-134](), [src/scene/graphics/shared/Graphics.ts:95-95]()

### Container: The Foundation

`Container` serves as the base class for all display objects, providing:

- **Hierarchy Management**: Parent-child relationships through the `children` array and `parent` reference.
- **Transform System**: Position, scale, rotation, skew, pivot, and origin properties.
- **Event System**: Comprehensive event emission via `EventEmitter` for lifecycle hooks like `added`, `childAdded`, and `destroyed`.
- **Render Groups**: Support for batching optimization through the `RenderGroup` system.

The `Container` class uses several mixins to provide modular functionality including culling, effects, bounds calculation, and child management. For details, see [Container](#4.1).

**Sources:** [src/scene/container/Container.ts:1-25](), [src/scene/container/Container.ts:88-178](), [src/scene/container/container-mixins/childrenHelperMixin.ts:12-166]()

### ViewContainer: The Renderable Layer

`ViewContainer` extends `Container` to add rendering capabilities for objects that have a visual representation (a "View"):

- **Bounds Calculation**: Abstract `updateBounds()` method implemented by subclasses to define the visual area.
- **Hit Testing**: Point-in-bounds checking via `containsPoint()`.
- **GPU Integration**: Management of GPU-specific data through `_gpuData` records.
- **Render Pipeline**: Integration with the rendering system via a unique `renderPipeId`.

For details, see [Display Objects](#4.2).

**Sources:** [src/scene/view/ViewContainer.ts:31-137]()

## Transform System

The scene graph implements a multi-level transform system that efficiently manages coordinate spaces:

```mermaid
graph TB
    subgraph "Transform Hierarchy"
        LocalTransform["localTransform<br/>(Matrix)"]
        GroupTransform["groupTransform<br/>(Relative to RenderGroup)"]
        WorldTransform["worldTransform<br/>(Global scene space)"]
        
        LocalTransform --> GroupTransform
        GroupTransform --> WorldTransform
    end
    
    subgraph "Transform Properties"
        Position["position (ObservablePoint)"]
        Scale["scale (ObservablePoint)"]
        Rotation["rotation (number)"]
        Skew["skew (ObservablePoint)"]
        Pivot["pivot (ObservablePoint)"]
    end
    
    Position --> LocalTransform
    Scale --> LocalTransform
    Rotation --> LocalTransform
    Skew --> LocalTransform
    Pivot --> LocalTransform
```

**Sources:** [src/scene/container/Container.ts:45-48](), [src/scene/container/Container.ts:5-7]()

### Transform Levels

1. **Local Transform**: Based on the container's direct properties (position, scale, rotation, etc.).
2. **Group Transform**: Transform relative to the container's `RenderGroup`.
3. **World Transform**: Final transform in global scene coordinates.

The system uses `ObservablePoint` objects for properties that trigger `onViewUpdate()` or matrix recalculations when modified, ensuring efficient change tracking.

**Sources:** [src/scene/container/Container.ts:202-209](), [src/scene/sprite/Sprite.ts:202-209]()

## Display Object Hierarchy

The scene graph supports a variety of display object types, each optimized for specific rendering scenarios:

| Class | Purpose | Source |
|---|---|---|
| `Sprite` | Basic image/texture rendering | [src/scene/sprite/Sprite.ts:134-134]() |
| `Graphics` | Procedural vector shapes | [src/scene/graphics/shared/Graphics.ts:95-95]() |
| `Mesh` | Custom geometry and shaders | [src/scene/mesh/shared/Mesh.ts:94-97]() |
| `TilingSprite` | Repeating patterns and parallax | [src/scene/sprite-tiling/TilingSprite.ts:164-164]() |
| `NineSliceSprite` | UI scaling with fixed borders | [src/scene/sprite-nine-slice/NineSliceSprite.ts:177-177]() |
| `Text` | Canvas-based rich text | [src/scene/text/Text.ts:162-162]() |
| `BitmapText` | High-performance texture-based text | [src/scene/text-bitmap/BitmapText.ts:123-128]() |
| `HTMLText` | HTML/CSS-based text via SVG | [src/scene/text-html/HTMLText.ts:164-169]()

### Specialized Display Objects

Each display object type serves specific rendering needs. For example, `Graphics` relies on a `GraphicsContext` to store drawing instructions, which can be shared across multiple instances to save memory. `Text` objects extend `AbstractText` to handle common properties like `anchor` and `resolution`.

**Sources:** [src/scene/graphics/shared/Graphics.ts:40-50](), [src/scene/text/AbstractText.ts:112-163]()

## Bounds and Hit Testing

The scene graph provides comprehensive bounds calculation and hit testing capabilities. `ViewContainer` subclasses implement `updateBounds()` to define their local boundaries.

- **Local Bounds**: The area occupied by the object in its own coordinate space.
- **Global Bounds**: The area occupied in world space, calculated by applying the `worldTransform` to local bounds.
- **Bounds Optimization**: Bounds are often cached and only marked as dirty when children or transforms change.

**Sources:** [src/scene/view/ViewContainer.ts:133-134](), [src/scene/text/Text.ts:209-215]()

## Render Groups and Performance

The scene graph integrates with the rendering system through `RenderGroup` objects. A `Container` can be promoted to a `RenderGroup`, which acts as a boundary for batching and transform caching.

For details on how `RenderGroup` optimizes draw calls and manages draw-order via `RenderLayer`, see [Render Groups and Performance Optimization](#4.3).

**Sources:** [src/scene/container/Container.ts:24-24](), [src/scene/container/Container.ts:12-12]()

## Event System Integration

The scene graph provides a comprehensive event system for lifecycle management and user interaction. Containers emit events when children are added or removed, or when the container itself is destroyed.

```mermaid
graph LR
    subgraph "Container Events"
        Added["added"]
        Removed["removed"]
        ChildAdded["childAdded"]
        ChildRemoved["childRemoved"]
        Destroyed["destroyed"]
        VisibleChanged["visibleChanged"]
    end
    
    subgraph "Interaction"
        PointerDown["pointerdown"]
        PointerUp["pointerup"]
        GlobalEvents["Federated Events"]
    end
```

**Sources:** [src/scene/container/Container.ts:88-178]()

---

