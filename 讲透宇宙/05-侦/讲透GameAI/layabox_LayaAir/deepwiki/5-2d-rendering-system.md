<!-- source: DeepWiki mcp.deepwiki.com · repo layabox/LayaAir · page 5 2D Rendering System · fetched 2026-11-12 -->

# 2D Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/RenderDriver/RenderModuleData/Design/2D/IRender2DDataHandle.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/Design/2D/IRenderStruct2D.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/2D/RTRenderStruct2D.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/Web2DGraphic2DBuffer.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/Web2DGraphic2DBufferDataView.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebGraphicsBatch.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRenderDataHandle.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRenderStruct2D.ts
- src/layaAir/laya/display/Graphics.ts
- src/layaAir/laya/display/Scene2DSpecial/GraphicsRunner.ts
- src/layaAir/laya/display/Sprite.ts
- src/layaAir/laya/display/Stage.ts
- src/layaAir/laya/webgl/submit/SubmitBase.ts

</details>



The 2D Rendering System handles all 2D graphics rendering in LayaAir, including sprites, textures, text, and vector graphics. The system is built on a hierarchical display list with `Stage` as the root, `Sprite` nodes for display objects, and `Graphics` objects for drawing commands. Rendering is orchestrated through `WebRender2DPass` instances that perform culling, sorting, and batching to optimize draw call submission.

The rendering pipeline consists of three main phases:
1. **Display List Management** - `Stage` and `Sprite` hierarchy with transform propagation. [src/layaAir/laya/display/Sprite.ts:51-175]()
2. **Command Recording** - `Graphics` API stores drawing operations as command objects. [src/layaAir/laya/display/Graphics.ts:48-88]()
3. **Render Pass Execution** - `WebRender2DPass` processes render structures and submits GPU draw calls. [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts:108-144]()

## Core Architecture

The 2D rendering system consists of three interconnected subsystems:

### Display List Hierarchy

The display list is a tree structure with `Stage` as the root and `Sprite` nodes as children. Each `Sprite` maintains transform properties (`_x`, `_y`, `_scaleX`, `_scaleY`, `_rotation`) and can contain a `Graphics` object for drawing operations.

Title: Display List to Code Entity Mapping
```mermaid
graph TD
    Stage["Stage (laya/display/Stage.ts)<br/>• passManager: Render2DProcessor<br/>• render(timestamp)"]
    Scene["Scene (laya/display/Scene.ts)<br/>• Container for sprites"]
    Sprite1["Sprite (laya/display/Sprite.ts)<br/>• _struct: IRenderStruct2D<br/>• _graphics: Graphics<br/>• _children: Sprite[]"]
    Sprite2["Sprite (laya/display/Sprite.ts)<br/>• _transform: Matrix<br/>• _globalTrans: SpriteGlobalTransform"]
    Graphics["Graphics (laya/display/Graphics.ts)<br/>• _cmds: IGraphicsCmd[]<br/>• _material: Material"]
    
    Stage --> Scene
    Scene --> Sprite1
    Scene --> Sprite2
    Sprite1 --> Graphics
    Sprite1 --> Sprite2
```
Sources: [src/layaAir/laya/display/Stage.ts:55-55](), [src/layaAir/laya/display/Sprite.ts:58-196](), [src/layaAir/laya/display/Graphics.ts:59-90]()

### Render Pass Pipeline

`Render2DProcessor` manages `WebRender2DPass` instances that orchestrate the rendering of 2D content. Each pass has a `root` struct and processes the display list to generate render elements.

Title: Render Pass Pipeline Entities
```mermaid
graph TB
    subgraph "Pass_Management"
        Render2DProcessor["Render2DProcessor (laya/display/Render2DProcessor.ts)"]
    end
    
    subgraph "Render_Pass"
        WebRender2DPass["WebRender2DPass (WebModuleData/2D/WebRender2DPass.ts)<br/>• root: WebRenderStruct2D<br/>• cullAndSort(context, struct)<br/>• batch()"]
        SortedStructs["SortedStructs (WebModuleData/2D/WebRender2DPass.ts)<br/>• lists: Map&lt;number, ReusableStructList&gt;"]
    end
    
    subgraph "Render_Structures"
        WebRenderStruct2D["WebRenderStruct2D (WebModuleData/2D/WebRenderStruct2D.ts)<br/>• renderMatrix: Matrix<br/>• children: WebRenderStruct2D[]<br/>• transSlot: number"]
        IRenderElement2D["IRenderElement2D (DriverDesign/2DRenderPass/IRenderElement2D.ts)<br/>• geometry: IRenderGeometryElement"]
    end
    
    Render2DProcessor --> WebRender2DPass
    WebRender2DPass --> SortedStructs
    SortedStructs --> WebRenderStruct2D
    WebRenderStruct2D --> IRenderElement2D
```
Sources: [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts:108-175](), [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRenderStruct2D.ts:70-114]()

## Graphics Command System

The `Graphics` class records drawing operations as command objects stored in `_cmds: IGraphicsCmd[]`. These commands are executed by `GraphicsRunner` during rendering to generate mesh data.

### Command Recording and Storage

Each drawing method creates a command object and adds it to the command array via `addCmd()`:

| Method | Command Class | Purpose |
|--------|--------------|---------|
| `drawImage` | `DrawImageCmd` | Single texture rendering |
| `drawTexture` | `DrawTextureCmd` | Advanced texture with transforms |
| `fillText` | `FillTextCmd` | Text rendering |
| `drawTriangles` | `DrawTrianglesCmd` | Custom geometry |
| `clipRect` | `ClipRectCmd` | Clipping region |

Sources: [src/layaAir/laya/display/Graphics.ts:4-26](), [src/layaAir/laya/display/Graphics.ts:88-88](), [src/layaAir/laya/display/Graphics.ts:151-165]()

### Command Execution Pipeline

`GraphicsRunner` interprets commands and generates `SubmitBase` objects, which are collected and converted to render elements via `GraphicsRenderer`.

Sources: [src/layaAir/laya/display/Scene2DSpecial/GraphicsRunner.ts:45-110](), [src/layaAir/laya/webgl/submit/SubmitBase.ts:17-46]()

## Sprite and Transform System

The `Sprite` class is the fundamental display object, maintaining transform properties, child hierarchy, and render state. Each sprite has an associated `IRenderStruct2D` that manages rendering data.

### Transform Properties and Matrix Calculation

`Sprite` stores transform components that are combined into a `Matrix` when needed. `SpriteGlobalTransform` handles the world-space matrix propagation by traversing the parent chain.

Sources: [src/layaAir/laya/display/Sprite.ts:62-128](), [src/layaAir/laya/display/Sprite.ts:178-183](), [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRenderStruct2D.ts:152-178]()

### Stage Rendering and Pass Management

`Stage` extends `Sprite` and serves as the root node. It coordinates frame rendering and handles resolution adaptation through various scale modes (e.g., `SCALE_SHOWALL`, `SCALE_FIXED_WIDTH`).

Sources: [src/layaAir/laya/display/Stage.ts:55-91](), [src/layaAir/laya/display/Stage.ts:16-34]()

## Render Pass and Culling System

`WebRender2DPass` orchestrates the rendering pipeline by culling invisible objects, sorting by Z-index, and submitting render elements for GPU execution.

### Culling and Sorting Flow

The pass processes `WebRenderStruct2D` objects by Z-index and applies culling rules based on alpha, render layer masks, and rectangle intersection tests.

1. **Alpha Check**: `globalAlpha < 0.01` objects are skipped. [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts:203-209]()
2. **Layer Mask**: `(struct.renderLayer & globalRenderData.renderLayerMask) === 0` objects are culled. [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts:211-215]()
3. **Rectangle Culling**: If `inheritedEnableCulling` is true, intersection with `globalRenderData.cullRect` is tested. [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts:217-220]()

Sources: [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts:203-230](), [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRenderStruct2D.ts:95-107]()

## Subsystems

For detailed information on specific 2D rendering subsystems, see the following child pages:

- **[Sprite, Stage, and Graphics Pipeline](#5.1)**: Details on display object hierarchy, graphics commands, `WebRenderStruct2D`, and the 2D shader system (`Sprite2DVertex.glsl`, `Sprite2DFrag.glsl`).
- **[Text Rendering](#5.2)**: Documenting the high-level `Text` object and low-level `TextRender` atlas management and font caching.
- **[UI Components](#5.3)**: Documentation for the `laya/ui` library and the newer `ui2` system (`GWidget`, `GButton`, `GList`).
- **[Filters, Post-Processing 2D, and Visual Effects](#5.4)**: Explaining `GlowFilter`, `BlurFilter`, `PostProcess2D`, and 2D lighting (`Light2DManager`).
- **[TileMap System](#5.5)**: Chunk-based rendering for large tile-based worlds using `TileMapLayer` and `TileSet`.

## Mesh2D and BaseRenderNode2D
The engine provides a `BaseRenderNode2D` component to allow custom 2D rendering logic. `Mesh2DRender` is a specialized implementation that renders `Mesh2D` geometry with materials, supporting features like `tilingOffset` and `normalTexture` for 2D lighting.

Sources: [src/layaAir/laya/NodeRender2D/BaseRenderNode2D.ts:26-112]()

---

