<!-- source: DeepWiki mcp.deepwiki.com · repo dolphin-emu/dolphin · extra page Shader Cache · fetched 2026-11-12 -->

# Shader Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/VideoBackends/OGL/ProgramShaderCache.cpp
- Source/Core/VideoBackends/OGL/ProgramShaderCache.h
- Source/Core/VideoCommon/AsyncShaderCompiler.cpp
- Source/Core/VideoCommon/AsyncShaderCompiler.h
- Source/Core/VideoCommon/ConstantManager.h
- Source/Core/VideoCommon/GXPipelineTypes.h
- Source/Core/VideoCommon/GeometryShaderGen.cpp
- Source/Core/VideoCommon/GeometryShaderGen.h
- Source/Core/VideoCommon/GraphicsModSystem/Runtime/CustomShaderCache.cpp
- Source/Core/VideoCommon/GraphicsModSystem/Runtime/CustomShaderCache.h
- Source/Core/VideoCommon/LightingShaderGen.cpp
- Source/Core/VideoCommon/LightingShaderGen.h
- Source/Core/VideoCommon/PixelShaderGen.cpp
- Source/Core/VideoCommon/PixelShaderGen.h
- Source/Core/VideoCommon/PixelShaderManager.cpp
- Source/Core/VideoCommon/PixelShaderManager.h
- Source/Core/VideoCommon/ShaderCache.cpp
- Source/Core/VideoCommon/ShaderCache.h
- Source/Core/VideoCommon/ShaderGenCommon.cpp
- Source/Core/VideoCommon/ShaderGenCommon.h
- Source/Core/VideoCommon/UberShaderCommon.cpp
- Source/Core/VideoCommon/UberShaderCommon.h
- Source/Core/VideoCommon/UberShaderPixel.cpp
- Source/Core/VideoCommon/UberShaderPixel.h
- Source/Core/VideoCommon/UberShaderVertex.cpp
- Source/Core/VideoCommon/UberShaderVertex.h
- Source/Core/VideoCommon/VertexShaderGen.cpp
- Source/Core/VideoCommon/VertexShaderGen.h
- Source/Core/VideoCommon/VertexShaderManager.cpp
- Source/Core/VideoCommon/VertexShaderManager.h

</details>



The Shader Cache system in Dolphin is responsible for managing the lifecycle of compiled GPU programs. It provides persistence across emulation sessions, handles asynchronous compilation to prevent "shader stutter," and maintains the mapping between emulated GameCube/Wii GPU states (represented by UIDs) and host graphics pipelines.

## System Architecture

The shader cache is a multi-layered system that sits between the high-level shader generation logic and the low-level graphics backends.

```mermaid
graph TD
    subgraph "Core Cache Layer"
        SC["ShaderCache Class"]
        GXPC["m_gx_pipeline_cache"]
        UBPC["m_gx_uber_pipeline_cache"]
    end

    subgraph "Persistence Layer"
        LDC["LinearDiskCache"]
        UIDC["Pipeline UID Cache (.uid)"]
    end

    subgraph "Execution Layer"
        ASC["AsyncShaderCompiler"]
        WT["Worker Threads"]
        AGFX["AbstractGfx / Backend"]
    end

    SC --> GXPC
    SC --> UBPC
    SC --> LDC
    SC --> ASC
    ASC --> WT
    WT --> AGFX
    LDC -.->|Load/Save| UIDC
```

Sources: [Source/Core/VideoCommon/ShaderCache.h:31-118](), [Source/Core/VideoCommon/ShaderCache.cpp:30-55]()

## Pipeline Caching Logic

Dolphin caches full graphics pipelines (represented by `AbstractPipeline`), which include vertex, geometry, and pixel shaders, as well as blending and depth state.

### Unique Identifier (UID) Mapping
Shaders are identified by UIDs that encapsulate all hardware state affecting the generated code.
- **PixelShaderUid**: Contains TEV configurations, alpha test, fog, and blending [Source/Core/VideoCommon/PixelShaderGen.h:24-156]().
- **VertexShaderUid**: Contains texture coordinate generation and lighting state [Source/Core/VideoCommon/VertexShaderGen.h:55-116]().
- **GXPipelineUid**: A composite structure containing the vertex format, vertex shader UID, pixel shader UID, and geometry shader UID [Source/Core/VideoCommon/GXPipelineTypes.h:23-45]().

### Cache Retrieval Flow
The `ShaderCache` class provides two primary methods for pipeline acquisition:

1.  **`GetPipelineForUid`**: A synchronous call that returns a compiled pipeline immediately. If the pipeline is missing, it triggers an on-demand compilation [Source/Core/VideoCommon/ShaderCache.cpp:123-137]().
2.  **`GetPipelineForUidAsync`**: Returns the pipeline if it exists and is compiled. If not, it queues the pipeline for background compilation and returns `std::nullopt`. This allows the renderer to use a fallback (like an UberShader) instead of stalling [Source/Core/VideoCommon/ShaderCache.cpp:139-154]().

Sources: [Source/Core/VideoCommon/ShaderCache.cpp:123-154](), [Source/Core/VideoCommon/GXPipelineTypes.h:23-45]()

## Asynchronous Compilation

To avoid frame drops caused by synchronous driver compilation, Dolphin utilizes the `AsyncShaderCompiler`.

### Worker Thread Management
- **Precompilation Phase**: During startup, Dolphin uses `GetShaderPrecompilerThreads()` to maximize CPU usage and finish the initial cache load quickly [Source/Core/VideoCommon/ShaderCache.cpp:59-79]().
- **Runtime Phase**: During gameplay, it switches to `GetShaderCompilerThreads()` to balance compilation speed with emulation performance [Source/Core/VideoCommon/ShaderCache.cpp:78-79]().

### Compilation Priorities
Work items are queued with different priorities:
- `COMPILE_PRIORITY_ONDEMAND_PIPELINE`: Highest priority for shaders needed immediately [Source/Core/VideoCommon/ShaderCache.cpp:152]().
- `COMPILE_PRIORITY_PRECOMPILER`: Lower priority for shaders being warmed up from the disk cache.

```mermaid
sequenceDiagram
    participant GPU as GPU Thread
    participant SC as ShaderCache
    participant ASC as AsyncShaderCompiler
    participant WT as Worker Thread
    participant Backend as Video Backend

    GPU->>SC: GetPipelineForUidAsync(uid)
    SC-->>GPU: std::nullopt (Not Ready)
    SC->>ASC: QueuePipelineCompile(uid, PRIORITY)
    ASC->>WT: Assign WorkItem
    WT->>Backend: CreatePipeline(config)
    Backend-->>WT: AbstractPipeline*
    WT->>ASC: Mark WorkItem Completed
    GPU->>SC: RetrieveAsyncShaders() (Frame End)
    SC->>ASC: RetrieveWorkItems()
    ASC-->>SC: Move compiled pipelines to m_gx_pipeline_cache
```

Sources: [Source/Core/VideoCommon/ShaderCache.cpp:105-108](), [Source/Core/VideoCommon/ShaderCache.cpp:139-154](), [Source/Core/VideoCommon/AsyncShaderCompiler.cpp:15-100]()

## Persistence and LinearDiskCache

Dolphin persists UIDs and compiled binaries to disk to avoid re-compilation in future sessions.

### Disk Cache Files
- **Pipeline UID Cache**: Stores the `GXPipelineUid` structures. This allows Dolphin to know which shaders a game uses before they are even triggered during gameplay [Source/Core/VideoCommon/ShaderCache.cpp:65-73]().
- **Binary Cache**: Some backends (like OpenGL) use `LinearDiskCache` to store the actual compiled driver binaries [Source/Core/VideoBackends/OGL/ProgramShaderCache.cpp:102-103]().

### Cache Invalidation
The cache is automatically invalidated if:
1.  The Dolphin version or Git revision changes [Source/Source/Core/VideoBackends/OGL/ProgramShaderCache.cpp:22]().
2.  The host's graphics configuration (`ShaderHostConfig`) changes (e.g., toggling MSAA or Per-Pixel Lighting), as these settings change the generated code [Source/Core/VideoCommon/ShaderGenCommon.h:187-188]().
3.  The backend API is changed [Source/Core/VideoCommon/ShaderCache.cpp:45-46]().

Sources: [Source/Core/VideoCommon/ShaderCache.cpp:61-79](), [Source/Core/VideoCommon/ShaderGenCommon.h:187-188](), [Source/Core/VideoBackends/OGL/ProgramShaderCache.cpp:102-103]()

## Backend-Specific Implementations

### OpenGL Program Cache
In the OpenGL backend, `ProgramShaderCache` manages `PipelineProgram` objects. Because OpenGL uses a single "Program" object for multiple shader stages, Dolphin must link them together.

Key functions in `OGL::ProgramShaderCache`:
- `GetPipelineProgram`: Retrieves or creates a linked GL program [Source/Core/VideoBackends/OGL/ProgramShaderCache.cpp:337-434]().
- `UploadConstants`: Handles the UBO (Uniform Buffer Object) updates for the currently bound program [Source/Core/VideoBackends/OGL/ProgramShaderCache.cpp:224-270]().

### Shared Contexts
For asynchronous compilation in OpenGL, Dolphin creates a `SharedContextAsyncShaderCompiler`. This uses a secondary GL context shared with the main one so that shaders compiled in background threads are visible to the main rendering thread [Source/Core/VideoBackends/OGL/ProgramShaderCache.h:124-131]().

Sources: [Source/Core/VideoBackends/OGL/ProgramShaderCache.cpp:337-434](), [Source/Core/VideoBackends/OGL/ProgramShaderCache.h:124-131]()

---

