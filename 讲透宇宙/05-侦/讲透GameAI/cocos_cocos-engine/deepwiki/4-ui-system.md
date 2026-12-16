<!-- source: DeepWiki mcp.deepwiki.com · repo cocos/cocos-engine · page 4 UI System · fetched 2026-11-12 -->

# UI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/2d/assembler/graphics/webgl/graphics-assembler.ts
- cocos/2d/assembler/graphics/webgl/impl.ts
- cocos/2d/components/graphics.ts
- cocos/2d/components/label.ts
- cocos/2d/components/mask.ts
- cocos/2d/components/sprite.ts
- cocos/2d/components/ui-mesh-renderer.ts
- cocos/2d/framework/ui-renderer-manager.ts
- cocos/2d/framework/ui-renderer.ts
- cocos/2d/framework/ui-transform.ts
- cocos/2d/renderer/batcher-2d.ts
- cocos/2d/renderer/buffer-accessor.ts
- cocos/2d/renderer/draw-batch.ts
- cocos/2d/renderer/mesh-buffer.ts
- cocos/2d/renderer/stencil-manager.ts
- cocos/2d/renderer/vertex-format.ts
- cocos/core/platform/deprecated.ts
- cocos/core/platform/macro.ts
- cocos/ui/button.ts
- cocos/ui/editbox/edit-box-impl-base.ts
- cocos/ui/editbox/edit-box-impl.ts
- cocos/ui/editbox/edit-box.ts
- cocos/ui/layout.ts
- cocos/ui/page-view-indicator.ts
- cocos/ui/page-view.ts
- cocos/ui/progress-bar.ts
- cocos/ui/scroll-bar.ts
- cocos/ui/scroll-view.ts
- cocos/ui/slider.ts
- cocos/ui/toggle-container.ts
- cocos/ui/toggle.ts
- cocos/ui/widget-manager.ts
- cocos/ui/widget.ts
- native/cocos/2d/renderer/UIMeshBuffer.cpp
- native/cocos/2d/renderer/UIMeshBuffer.h
- native/cocos/2d/renderer/UIModelProxy.cpp
- native/cocos/2d/renderer/UIModelProxy.h
- tests/ui/mesh-buffer.test.ts

</details>



This page provides an overview of the 2D UI system in Cocos Engine: its component framework, how UI nodes are structured, and how the rendering pipeline drives them. It covers the TypeScript-side architecture and its native C++ bridge.

For the built-in UI component library (ScrollView, Button, Layout, EditBox, etc.) see [UI Components](#4.1). For a deep dive into the rendering pipeline internals (buffer management, batch merging, assemblers) see [UI Rendering](#4.2).

---

## Purpose and Scope

The 2D UI system handles all screen-space rendering. It is a distinct pipeline from the 3D scene: UI nodes live in a scene graph under a `Canvas` root (a `RenderRoot2D`), are laid out using `UITransform`, rendered via components that extend `UIRenderer`, and submitted to the GPU each frame by `Batcher2D`. The system must handle draw call batching, stencil-based masking, cascaded opacity, and—on native platforms—a C++ mirror of the entire rendering pipeline.

---

## High-Level Architecture

**UI System Module Map**

```mermaid
graph TD
    Canvas["RenderRoot2D (Canvas)"]
    Batcher["Batcher2D\n(batcher-2d.ts)"]
    UIRenderer["UIRenderer\n(ui-renderer.ts)"]
    UITransform["UITransform\n(ui-transform.ts)"]
    Sprite["Sprite\n(sprite.ts)"]
    Graphics["Graphics\n(graphics.ts)"]
    Mask["Mask\n(mask.ts)"]
    RenderData["RenderData\n(render-data.ts)"]
    DrawBatch["DrawBatch2D\n(draw-batch.ts)"]
    RenderEntity["RenderEntity\n(render-entity.ts)"]
    RenderDrawInfo["RenderDrawInfo\n(render-draw-info.ts)"]
    NativeBatcher["NativeBatcher2d\n(native-2d.ts)"]
    GFX["GFX Layer"]

    Canvas -->|"registered in"| Batcher
    Batcher -->|"walks scene, calls fillBuffers"| UIRenderer
    UIRenderer -->|"requires"| UITransform
    UIRenderer -->|"subclassed by"| Sprite
    UIRenderer -->|"subclassed by"| Graphics
    Mask -->|"owns"| Sprite
    Mask -->|"owns"| Graphics
    UIRenderer -->|"owns"| RenderEntity
    UIRenderer -->|"produces"| RenderData
    Batcher -->|"emits"| DrawBatch
    DrawBatch -->|"submitted to"| GFX
    RenderEntity -->|"holds"| RenderDrawInfo
    RenderEntity -->|"bridged to JSB"| NativeBatcher
    NativeBatcher -->|"mirrors TS batching on native"| GFX
```

Sources: [cocos/2d/renderer/batcher-2d.ts:88-165](), [cocos/2d/framework/ui-renderer.ts:116-119](), [cocos/2d/framework/ui-transform.ts:55-58](), [cocos/2d/renderer/draw-batch.ts:37-115](), [cocos/2d/renderer/render-entity.ts:43-53]()

---

## Core Framework Components

### UITransform

`UITransform` ([cocos/2d/framework/ui-transform.ts:55]()) is required on every UI node. It defines the 2D layout rectangle: `contentSize` (width × height) and `anchorPoint` (normalized 0–1). All `UIRenderer` subclasses declare `@requireComponent(UITransform)` ([cocos/2d/framework/ui-renderer.ts:117]()), making it an implicit dependency.

Key responsibilities:

| Method | Purpose |
|---|---|
| `contentSize` | Sets the bounding box size, fires `SIZE_CHANGED` [cocos/2d/framework/ui-transform.ts:69-87]() |
| `anchorPoint` | Sets the anchor, fires `ANCHOR_CHANGED` [cocos/2d/framework/ui-transform.ts:151-163]() |
| `priority` | Controls render sequence (deprecated since v3.1) [cocos/2d/framework/ui-transform.ts:216-234]() |
| `visibility` | Checks camera visibility bit-mask [cocos/2d/framework/ui-transform.ts:243-246]() |

### UIRenderer

`UIRenderer` ([cocos/2d/framework/ui-renderer.ts:119]()) is the abstract base class for every component that draws geometry. It extends `Renderer` and adds UI-specific behavior: blend state management, stencil stage tracking, cascaded color/opacity handling, and interaction with `Batcher2D`.

**Key properties and methods:**

| Member | Role |
|---|---|
| `color` | RGBA tint; changing it sets `colorDirty` [cocos/2d/framework/ui-renderer.ts:191-204]() |
| `customMaterial` | Overrides the default built-in material [cocos/2d/framework/ui-renderer.ts:177-184]() |
| `stencilStage` | Tracks this component's position in the stencil state machine [cocos/2d/framework/ui-renderer.ts:227]() |
| `renderData` | The `RenderData` object holding geometry [cocos/2d/framework/ui-renderer.ts:210]() |
| `_renderEntity` | The `RenderEntity` used as the JSB bridge to native [cocos/2d/framework/ui-renderer.ts:142]() |

Each `UIRenderer` registers and unregisters with `uiRendererManager` on enable/disable ([cocos/2d/framework/ui-renderer.ts:377-404]()).

---

## Built-in 2D Components

The engine ships several concrete `UIRenderer` subclasses and companion components. See [UI Components](#4.1) for full API detail.

**Component Inheritance**

```mermaid
classDiagram
    class UIRenderer {
        +color Color
        +customMaterial Material
        +stencilStage Stage
        +renderData RenderData
        +fillBuffers(render)
    }
    class Sprite {
        +spriteFrame SpriteFrame
        +type SpriteType
        +fillType FillType
    }
    class Graphics {
        +lineWidth number
        +strokeColor Color
        +fillColor Color
    }
    class Label {
        +string string
        +horizontalAlign HorizontalTextAlignment
        +cacheMode CacheMode
    }
    class Mask {
        +type MaskType
        +inverted bool
    }
    UIRenderer <|-- Sprite
    UIRenderer <|-- Graphics
    UIRenderer <|-- Label
    Mask ..> Sprite : uses
    Mask ..> Graphics : uses
```

Sources: [cocos/2d/components/sprite.ts:171-174](), [cocos/2d/components/graphics.ts:62-65](), [cocos/2d/components/mask.ts:116-127](), [cocos/2d/components/label.ts:180-185]()

### Sprite

`Sprite` ([cocos/2d/components/sprite.ts:171]()) renders a `SpriteFrame`. It supports four render types via `SpriteType`: `SIMPLE`, `SLICED`, `TILED`, and `FILLED` ([cocos/2d/components/sprite.ts:47-84]()). Material selection is driven by `InstanceMaterialType` ([cocos/2d/framework/ui-renderer.ts:62-107]()).

### Graphics

`Graphics` ([cocos/2d/components/graphics.ts:62]()) exposes a canvas-like vector drawing API. It holds an `Impl` object ([cocos/2d/components/graphics.ts:205]()) that accumulates path commands. On native platforms, it uses `NativeUIModelProxy` ([cocos/2d/components/graphics.ts:242]()) to bridge the model data.

### Mask

`Mask` ([cocos/2d/components/mask.ts:116]()) is a non-rendering wrapper component. It uses a child `Sprite` or `Graphics` component to act as the stencil shape ([cocos/2d/components/mask.ts:148-170]()). It manages the `stencilStage` to toggle between `ENTER_LEVEL` and `ENTER_LEVEL_INVERTED` ([cocos/2d/components/mask.ts:187]()).

---

## Rendering Pipeline Overview

Each frame, `Batcher2D.update()` is the top-level entry point for the TypeScript pipeline.

**Per-Frame Rendering Flow**

```mermaid
sequenceDiagram
    participant B as "Batcher2D"
    participant Node as "Node (walk)"
    participant UR as "UIRenderer"
    participant SM as "StencilManager"
    participant DB as "DrawBatch2D"

    B->>Node: walk(rootNode)
    loop "Traversal"
        Node->>UR: _handleUIRenderer()
        UR->>B: commitComp()
        B->>SM: getStencilStage()
        B->>B: autoMergeBatches()
        B->>DB: fillPasses()
    end
```

Sources: [cocos/2d/renderer/batcher-2d.ts:906-980](), [cocos/2d/renderer/batcher-2d.ts:678-743]()

### Scene Graph Walk

`Batcher2D.walk(node)` ([cocos/2d/renderer/batcher-2d.ts:906]()) performs a depth-first traversal. At each node it computes cascaded opacity and calls `_handleUIRenderer()` ([cocos/2d/renderer/batcher-2d.ts:939]()) if a renderer is present.

### Batch Merging

`autoMergeBatches()` ([cocos/2d/renderer/batcher-2d.ts:678]()) is called whenever a state change is detected. A new batch is started when the material, texture, or stencil stage changes ([cocos/2d/renderer/batcher-2d.ts:705-720]()).

---

## Native Bridge (JSB)

On native platforms, the TypeScript `Batcher2D` delegates its work to `NativeBatcher2d`. Shared memory buffers avoid per-frame serialization cost.

**TypeScript ↔ Native Bridge**

```mermaid
graph LR
    subgraph "TypeScript Space"
        TSEntity["RenderEntity\n(render-entity.ts)"]
        TSDrawInfo["RenderDrawInfo\n(render-draw-info.ts)"]
        TSMeshBuf["MeshBuffer\n(mesh-buffer.ts)"]
    end
    subgraph "Native Space"
        NativeEntity["NativeRenderEntity\n(RenderEntity.cpp)"]
        NativeDrawInfo["NativeRenderDrawInfo\n(RenderDrawInfo.cpp)"]
        NativeMeshBuf["NativeUIMeshBuffer\n(UIMeshBuffer.cpp)"]
    end

    TSEntity -->|"_nativeObj"| NativeEntity
    TSDrawInfo -->|"_attrSharedBuffer"| NativeDrawInfo
    TSMeshBuf -->|"_nativeObj"| NativeMeshBuf
```

Sources: [cocos/2d/renderer/render-entity.ts:73](), [cocos/2d/renderer/render-draw-info.ts:75](), [cocos/2d/renderer/mesh-buffer.ts:187-196](), [cocos/2d/renderer/native-2d.ts:29-47]()

### RenderEntity

`RenderEntity` ([cocos/2d/renderer/render-entity.ts:73]()) is created by every `UIRenderer` and acts as the shared-memory bridge. It uses `_uint8SharedBuffer` to sync attributes to native code ([cocos/2d/renderer/render-entity.ts:108]()).

### RenderDrawInfo

`RenderDrawInfo` ([cocos/2d/renderer/render-draw-info.ts:75]()) carries per-draw-call geometry pointers. It uses a shared `ArrayBuffer` (`_attrSharedBuffer`) to communicate vertex/index offsets and material data to the native renderer ([cocos/2d/renderer/render-draw-info.ts:110]()).

---

## Key Classes at a Glance

| Class | File | Role |
|---|---|---|
| `UITransform` | `cocos/2d/framework/ui-transform.ts` | Size, anchor, coordinate conversion |
| `UIRenderer` | `cocos/2d/framework/ui-renderer.ts` | Base for all rendering UI components |
| `Sprite` | `cocos/2d/components/sprite.ts` | Texture quad rendering |
| `Graphics` | `cocos/2d/components/graphics.ts` | Vector/path rendering |
| `Mask` | `cocos/2d/components/mask.ts` | Stencil-based clipping |
| `Batcher2D` | `cocos/2d/renderer/batcher-2d.ts` | Main 2D rendering flow driver |
| `MeshBuffer` | `cocos/2d/renderer/mesh-buffer.ts` | Manages vertex/index arrays for batching |
| `RenderEntity` | `cocos/2d/renderer/render-entity.ts` | JSB bridge entity for UI components |
| `StencilManager` | `cocos/2d/renderer/stencil-manager.ts` | Manages the UI stencil stack |

---

