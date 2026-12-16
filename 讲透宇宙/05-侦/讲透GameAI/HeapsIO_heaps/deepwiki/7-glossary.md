<!-- source: DeepWiki mcp.deepwiki.com · repo HeapsIO/heaps · page 7 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h2d/Flow.hx
- h2d/ScaleGrid.hx
- h2d/domkit/BaseComponents.hx
- h2d/domkit/InitComponents.hx
- h2d/domkit/Object.hx
- h2d/domkit/Style.hx
- h3d/Engine.hx
- h3d/GPUCounter.hx
- h3d/anim/BufferAnimation.hx
- h3d/anim/Skin.hx
- h3d/col/Cylinder.hx
- h3d/impl/DX12Driver.hx
- h3d/impl/DirectXDriver.hx
- h3d/impl/Driver.hx
- h3d/impl/GlDriver.hx
- h3d/impl/InstanceBuffer.hx
- h3d/impl/MemoryManager.hx
- h3d/impl/NullDriver.hx
- h3d/mat/Data.hx
- h3d/mat/PbrMaterialSetup.hx
- h3d/mat/Texture.hx
- h3d/prim/ColliderData.hx
- h3d/prim/HMDModel.hx
- h3d/prim/Instanced.hx
- h3d/prim/MeshPrimitive.hx
- h3d/prim/ModelDatabase.hx
- h3d/scene/GPUMeshBatch.hx
- h3d/scene/Mesh.hx
- h3d/scene/MeshBatch.hx
- h3d/scene/MultiMaterial.hx
- h3d/scene/Object.hx
- h3d/scene/RenderContext.hx
- h3d/scene/Scene.hx
- h3d/scene/Skin.hx
- h3d/scene/pbr/Environment.hx
- h3d/scene/pbr/Renderer.hx
- h3d/shader/Buffers.hx
- h3d/shader/InstanceIndirect.hx
- h3d/shader/pbr/AlphaMask.hx
- h3d/shader/pbr/CubeLod.hx
- h3d/shader/pbr/Lighting.hx
- hxd/BitmapData.hx
- hxd/PixelFormat.hx
- hxd/Pixels.hx
- hxd/Stage.hx
- hxd/System.hx
- hxd/fmt/fbx/BaseLibrary.hx
- hxd/fmt/fbx/HMDOut.hx
- hxd/fmt/hmd/Data.hx
- hxd/fmt/hmd/Dump.hx
- hxd/fmt/hmd/Library.hx
- hxd/fmt/hmd/Reader.hx
- hxd/fmt/hmd/Writer.hx
- hxd/fs/Convert.hx
- hxd/fs/FileConverter.hx
- hxd/impl/AsyncLoader.hx
- hxd/res/Image.hx
- hxsl/Ast.hx
- hxsl/Cache.hx
- hxsl/Checker.hx
- hxsl/Dce.hx
- hxsl/Eval.hx
- hxsl/Flatten.hx
- hxsl/GlslOut.hx
- hxsl/HlslOut.hx
- hxsl/Linker.hx
- hxsl/MacroParser.hx
- hxsl/Printer.hx
- hxsl/RuntimeShader.hx
- hxsl/Serializer.hx
- hxsl/Splitter.hx
- samples/Domkit.hx
- samples/ScaleMode2D.hx

</details>



This glossary defines technical terms, architectural patterns, and domain-specific jargon used within the Heaps engine. It serves as a reference for onboarding engineers to understand the mapping between abstract concepts and their concrete implementations.

## 1. Core Engine Terms

### h3d.Engine
The central orchestrator of the Heaps 3D pipeline. It manages the render loop, frame statistics (draw calls, triangle counts), and interacts directly with the `h3d.impl.Driver` to submit commands to the GPU [h3d/Engine.hx:27-45](). It maintains the `TargetStack` for managing render targets and viewports [h3d/Engine.hx:59-65]().

### Driver (Abstraction)
The hardware abstraction layer. Heaps supports multiple backends via the `h3d.impl.Driver` interface [h3d/impl/Driver.hx:35-150]().
*   **GlDriver**: WebGL/OpenGL implementation [h3d/impl/GlDriver.hx:82-239]().
*   **DirectXDriver**: DX11 implementation [h3d/impl/DirectXDriver.hx:57-187]().
*   **DX12Driver**: DX12 implementation with explicit command list and heap management [h3d/impl/DX12Driver.hx:268-300]().

### MemoryManager
Handles the allocation and lifecycle of GPU resources (Textures, Buffers, Indexes). It implements an "auto-dispose" mechanism where resources not used for a specific number of frames are evicted from GPU memory to prevent OOM [h3d/impl/MemoryManager.hx:1-50]().

### Source to Code Entity Map: Engine Core
```mermaid
graph TD
    subgraph "Engine Space"
        E["h3d.Engine"]
        MM["h3d.impl.MemoryManager"]
    end

    subgraph "Driver Space (h3d.impl)"
        D["Driver (Interface)"]
        GD["GlDriver"]
        DX11["DirectXDriver"]
        DX12["DX12Driver"]
    end

    subgraph "Resource Space"
        T["h3d.mat.Texture"]
        B["h3d.Buffer"]
        I["h3d.Indexes"]
    end

    E -->|owns| MM
    E -->|calls| D
    D <|-- GD
    D <|-- DX11
    D <|-- DX12
    MM -->|allocates| T
    MM -->|allocates| B
    MM -->|allocates| I
```
Sources: [h3d/Engine.hx:33-35](), [h3d/impl/MemoryManager.hx:1-20](), [h3d/impl/Driver.hx:35-40]()

---

## 2. Shader System (HXSL)

### HXSL (Heaps X Shader Language)
A Haxe-based DSL for writing shaders that are cross-compiled to GLSL, HLSL, or AGAL.

### RuntimeShader
The result of the HXSL linking process. It contains the compiled shader code and a set of `RuntimeShaderData` which describes the expected inputs (globals, params, textures) for both Vertex and Fragment stages [hxsl/RuntimeShader.hx:1-30]().

### BatchInstanceParams
A structure used during instanced rendering to map Haxe object properties to shader constants or storage buffer offsets [hxsl/Cache.hx:200-210]().

### Eval / Dce / Splitter
The optimization passes of the HXSL compiler:
*   **Eval**: Constant folding and expression evaluation [hxsl/Eval.hx:1-50]().
*   **DCE**: Dead Code Elimination to remove unused variables and functions [hxsl/Dce.hx:1-40]().
*   **Splitter**: Separates the unified HXSL code into distinct Vertex and Fragment shaders [hxsl/Splitter.hx:1-30]().

---

## 3. 2D Framework Concepts

### Flow
A flexbox-like UI container that handles automatic positioning of children based on rules like `Horizontal`, `Vertical`, or `Stack` [h2d/Flow.hx:40-63](). It supports `FlowOverflow` (Hidden, Scroll, Expand) [h2d/Flow.hx:68-89]() and uses a `needReflow` flag to lazily update layout [h2d/Flow.hx:233-234]().

### Tile
A rectangular region of a `Texture`. It defines UV coordinates and is the fundamental unit for 2D rendering in Heaps [h2d/Tile.hx:1-50](). Components like `Bitmap` and `TileGroup` use Tiles to draw.

### Domkit
A CSS-like styling system for `h2d.Flow` and other UI components. It uses a `CustomParser` to translate CSS values (colors, fonts, tiles) into Heaps entities [h2d/domkit/BaseComponents.hx:7-40]().

---

## 4. 3D Framework Concepts

### Object (Scene Graph)
The base class for all 3D scene elements. It manages a local transform (x, y, z, qRot, scale) and computes an `absPos` (absolute position) matrix by multiplying with its parent's transform [h3d/scene/Object.hx:66-207]().

### MeshBatch / GPUMeshBatch
Systems for drawing many instances of the same mesh in a single draw call.
*   **MeshBatch**: Uses a large vertex/index buffer and updates instance data from the CPU [h3d/scene/MeshBatch.hx:20-45]().
*   **GPUMeshBatch**: Optimized for thousands of instances, utilizing GPU storage buffers and potentially GPU-side culling [h3d/scene/GPUMeshBatch.hx:1-30]().

### Skin / Joint
The skeletal animation system. A `Skin` object contains a list of `Joints` [h3d/scene/Skin.hx:6-18](). `JointData` stores the current relative and absolute matrices for each bone, which are then uploaded to the GPU as a "palette" for vertex skinning [h3d/scene/Skin.hx:71-105]().

### PBR Renderer
A Physically Based Rendering pipeline. It manages multiple render passes (Albedo, Normal, PBR, Depth, Velocity) [h3d/scene/pbr/Renderer.hx:89-100]() and performs lighting calculations using environment maps and tonemapping (Reinhard, Filmic) [h3d/scene/pbr/Renderer.hx:37-41]().

### Data Flow: 3D Object Synchronization
```mermaid
graph LR
    subgraph "CPU Logic"
        O["h3d.scene.Object"]
        Anim["h3d.anim.Animation"]
        S["h3d.scene.Skin"]
    end

    subgraph "Transformation Pipeline"
        Sync["syncPos()"]
        Abs["absPos Matrix"]
        Palette["Joint Palette"]
    end

    subgraph "GPU submission"
        Engine["h3d.Engine.renderIndexed"]
        Driver["h3d.impl.Driver.draw"]
    end

    O -->|triggers| Sync
    Anim -->|updates| O
    Sync -->|computes| Abs
    S -->|generates| Palette
    Abs -->|uniform| Engine
    Palette -->|buffer| Engine
    Engine --> Driver
```
Sources: [h3d/scene/Object.hx:207-215](), [h3d/scene/Skin.hx:83-105](), [h3d/Engine.hx:193-200]()

---

## 5. Resource Pipeline

### HMD (Heaps Model Data)
The native binary format for 3D models and animations.
*   **HMDOut**: Converts FBX data to HMD, including mesh optimization and tangent generation [hxd/fmt/fbx/HMDOut.hx:31-42]().
*   **Library**: The runtime loader that parses HMD files and instantiates `h3d.prim.HMDModel` [hxd/fmt/hmd/Library.hx:1-20]().

### FileConverter
A framework for converting assets (e.g., FBX to HMD, WAV to MP3) during the build process or at runtime in the editor [hxd/fs/FileConverter.hx:1-30]().

### Pixels / BitmapData
*   **Pixels**: A CPU-side buffer of raw pixel data with a specific `PixelFormat` [hxd/Pixels.hx:1-20]().
*   **BitmapData**: A wrapper around Pixels or Textures for performing CPU/GPU image operations like `scroll` or `copyPixels` [hxd/BitmapData.hx:1-30]().

Sources: [h3d/Engine.hx:1-200](), [h3d/impl/GlDriver.hx:1-239](), [h3d/scene/Object.hx:1-207](), [h2d/Flow.hx:1-100](), [h3d/scene/Skin.hx:1-115](), [hxd/fmt/fbx/HMDOut.hx:1-100]()