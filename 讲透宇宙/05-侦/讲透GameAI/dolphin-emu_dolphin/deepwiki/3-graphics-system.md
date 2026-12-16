<!-- source: DeepWiki mcp.deepwiki.com · repo dolphin-emu/dolphin · page 3 Graphics System · fetched 2026-11-12 -->

# Graphics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/Common/BlockingLoop.h
- Source/Core/Core/Config/GraphicsSettings.cpp
- Source/Core/Core/Config/GraphicsSettings.h
- Source/Core/DolphinQt/Config/Graphics/AdvancedWidget.cpp
- Source/Core/DolphinQt/Config/Graphics/AdvancedWidget.h
- Source/Core/DolphinQt/Config/Graphics/EnhancementsWidget.cpp
- Source/Core/DolphinQt/Config/Graphics/EnhancementsWidget.h
- Source/Core/DolphinQt/Config/Graphics/GeneralWidget.cpp
- Source/Core/DolphinQt/Config/Graphics/GeneralWidget.h
- Source/Core/DolphinQt/Config/Graphics/HacksWidget.cpp
- Source/Core/DolphinQt/Config/Graphics/HacksWidget.h
- Source/Core/VideoBackends/D3D/D3DMain.cpp
- Source/Core/VideoBackends/D3D/VideoBackend.h
- Source/Core/VideoBackends/D3D12/VideoBackend.cpp
- Source/Core/VideoBackends/D3D12/VideoBackend.h
- Source/Core/VideoBackends/Metal/MTLMain.mm
- Source/Core/VideoBackends/Metal/VideoBackend.h
- Source/Core/VideoBackends/Null/NullBackend.cpp
- Source/Core/VideoBackends/Null/VideoBackend.h
- Source/Core/VideoBackends/OGL/OGLMain.cpp
- Source/Core/VideoBackends/OGL/VideoBackend.h
- Source/Core/VideoBackends/Software/SWmain.cpp
- Source/Core/VideoBackends/Software/VideoBackend.h
- Source/Core/VideoBackends/Vulkan/VideoBackend.h
- Source/Core/VideoCommon/AsyncRequests.cpp
- Source/Core/VideoCommon/AsyncRequests.h
- Source/Core/VideoCommon/BoundingBox.cpp
- Source/Core/VideoCommon/BoundingBox.h
- Source/Core/VideoCommon/CommandProcessor.cpp
- Source/Core/VideoCommon/CommandProcessor.h
- Source/Core/VideoCommon/Fifo.cpp
- Source/Core/VideoCommon/Fifo.h
- Source/Core/VideoCommon/OpcodeDecoding.cpp
- Source/Core/VideoCommon/OpcodeDecoding.h
- Source/Core/VideoCommon/PixelEngine.cpp
- Source/Core/VideoCommon/PixelEngine.h
- Source/Core/VideoCommon/VideoBackendBase.cpp
- Source/Core/VideoCommon/VideoBackendBase.h
- Source/Core/VideoCommon/VideoConfig.cpp
- Source/Core/VideoCommon/VideoConfig.h
- Source/Core/VideoCommon/VideoState.cpp

</details>



## Purpose and Scope

The Graphics System is responsible for emulating the GameCube and Wii GPU by translating the console's graphics commands into modern graphics API calls. This involves generating shaders on-the-fly based on GPU state, managing shader compilation and caching, and abstracting multiple graphics backends (OpenGL, Vulkan, Direct3D, Metal, Software).

For information about individual video backends, see [Video Backends](#3.1). For details on texture management and EFB/XFB operations, see [Texture System](#3.3). For shader-specific implementation details, see [Shader System](#3.2). For configuration and the presentation pipeline, see [Video Configuration](#3.4).

---

## Architecture Overview

The graphics system is structured in three main layers:

1.  **VideoCommon** - Platform-independent abstraction layer that manages the command processor, FIFO, and shared graphics logic.
2.  **Video Backends** - API-specific implementations (OpenGL, Vulkan, D3D11, D3D12, Metal, Software) that implement the `AbstractGfx` interface.
3.  **Shader Generation** - Dynamic shader creation based on emulated GPU state (BP, XF, and CP registers).

### Graphics System Component Map

The following diagram maps high-level graphics concepts to their primary implementing classes and structures.

```mermaid
graph TB
    subgraph "Command Processing"
        Fifo["FifoManager<br/>(Fifo.cpp)"]
        CP["CommandProcessorManager<br/>(CommandProcessor.cpp)"]
        Opcode["OpcodeDecoder<br/>(OpcodeDecoding.cpp)"]
    end
    
    subgraph "State Management"
        BPMem["BPMemory<br/>(BPMemory.h)"]
        XFMem["XFMemory<br/>(XFMemory.h)"]
        CPState["CPState<br/>(CPMemory.h)"]
        VideoConfig["VideoConfig<br/>(VideoConfig.h)"]
    end
    
    subgraph "Abstraction Layer"
        BackendBase["VideoBackendBase<br/>(VideoBackendBase.cpp)"]
        AbstractGfx["AbstractGfx Interface<br/>(AbstractGfx.h)"]
    end

    Fifo --> CP
    CP --> Opcode
    Opcode --> BPMem
    Opcode --> XFMem
    Opcode --> CPState
    
    BPMem --> BackendBase
    XFMem --> BackendBase
    VideoConfig --> BackendBase
    BackendBase --> AbstractGfx
```

**Sources:** [Source/Core/VideoCommon/Fifo.cpp:35-41](), [Source/Core/VideoCommon/CommandProcessor.cpp:103-107](), [Source/Core/VideoCommon/VideoBackendBase.cpp:72-127](), [Source/Core/VideoCommon/VideoConfig.h:189-195]()

---

## Command and FIFO Pipeline

The Graphics System receives data from the emulated CPU via the **FIFO (First-In-First-Out)** buffer. This system supports both single-core and dual-core (asynchronous GPU thread) modes.

*   **FifoManager**: Manages the video buffer, synchronization between CPU and GPU threads, and deterministic playback [Source/Core/VideoCommon/Fifo.cpp:35-100]().
*   **CommandProcessor (CP)**: Emulates the hardware Command Processor. It handles MMIO register access for FIFO pointers (Base, End, Write, Read) and triggers interrupts [Source/Core/VideoCommon/CommandProcessor.cpp:128-180]().
*   **OpcodeDecoder**: Parses the raw byte stream from the FIFO into actionable graphics commands, such as `OnXF` (transform loads), `OnBP` (pixel pipeline state), and `OnPrimitiveCommand` (geometry draw calls) [Source/Core/VideoCommon/OpcodeDecoding.cpp:41-140]().

**Sources:** [Source/Core/VideoCommon/Fifo.cpp:147-183](), [Source/Core/VideoCommon/CommandProcessor.cpp:35-57](), [Source/Core/VideoCommon/OpcodeDecoding.cpp:15-35]()

---

## Shader Generation System

The shader generation system dynamically creates GPU shaders based on the current state of the emulated GPU. Rather than pre-writing shaders for every possible configuration, Dolphin generates shader code at runtime.

### Shader UID Generation

Each unique combination of GPU state produces a unique shader UID (Unique Identifier). The UID is a compact binary representation of all state that affects shader generation.

```mermaid
graph LR
    subgraph "GPU State Sources"
        BP["bpmem<br/>(BP Memory)"]
        XF["xfmem<br/>(XF Memory)"]
        CP["g_main_cp_state<br/>(CP State)"]
        Config["g_ActiveConfig<br/>(Video Config)"]
    end
    
    subgraph "UID Generation"
        GetPixelShaderUid["GetPixelShaderUid()"]
        GetVertexShaderUid["GetVertexShaderUid()"]
        GetGeometryShaderUid["GetGeometryShaderUid()"]
    end
    
    BP --> GetPixelShaderUid
    XF --> GetVertexShaderUid
    CP --> GetVertexShaderUid
    Config --> GetPixelShaderUid
```

**Sources:** [Source/Core/VideoCommon/VideoConfig.h:43-49](), [Source/Core/VideoCommon/VideoConfig.cpp:50-54](), [Source/Core/VideoCommon/OpcodeDecoding.cpp:58-81]()

---

## Specialized vs Ubershaders

Dolphin supports different shader compilation modes to balance performance and stutter reduction.

| Mode | Enum Value | Description |
| :--- | :--- | :--- |
| **Synchronous** | `Synchronous` | Compiles specialized shaders on the main thread; causes "shader stutter" [Source/Core/VideoCommon/VideoConfig.h:45](). |
| **Synchronous Ubershaders** | `SynchronousUberShaders` | Uses ubershaders (large, complex shaders) to avoid compilation during gameplay [Source/Core/VideoCommon/VideoConfig.h:46](). |
| **Asynchronous Ubershaders** | `AsynchronousUberShaders` | Uses ubershaders as a fallback while specialized shaders compile in the background [Source/Core/VideoCommon/VideoConfig.h:47](). |
| **Asynchronous Skip Rendering** | `AsynchronousSkipRendering` | Skips drawing until specialized shaders are ready [Source/Core/VideoCommon/VideoConfig.h:48](). |

For more details on the generation and caching logic, see [Shader System](#3.2).

---

## Video Configuration and State

The system maintains two global configuration structures to prevent race conditions between the UI/Host thread and the Video thread.

*   **g_Config**: Modified by the UI and configuration system [Source/Core/VideoCommon/VideoConfig.cpp:36]().
*   **g_ActiveConfig**: A copy of `g_Config` taken at the start of a frame, used exclusively by the graphics subsystem for rendering [Source/Core/VideoCommon/VideoConfig.cpp:37]().

### Configuration Syncing
When settings change, the system uses a callback mechanism (`CPUThreadConfigCallback`) to pause the FIFO, apply the changes, and resume, ensuring the GPU thread never reads inconsistent state [Source/Core/VideoCommon/VideoConfig.cpp:65-81]().

**Sources:** [Source/Core/VideoCommon/VideoConfig.h:4-9](), [Source/Core/VideoCommon/VideoConfig.cpp:50-54]()

---

## Video Backends

The system supports multiple pluggable backends. Each backend must provide a `VideoBackend` class that inherits from `VideoBackendBase` and implements the `Initialize` and `Shutdown` methods.

| Backend | Implementation File | Key Features |
| :--- | :--- | :--- |
| **Vulkan** | `Vulkan/VideoBackend.h` | High performance, cross-platform [Source/Core/VideoCommon/VideoBackendBase.cpp:39](). |
| **OpenGL** | `OGL/VideoBackend.h` | Legacy support, widely available [Source/Core/VideoCommon/VideoBackendBase.cpp:35](). |
| **D3D11/12** | `D3D/VideoBackend.h` | Windows-specific optimizations [Source/Core/VideoCommon/VideoBackendBase.cpp:30-31](). |
| **Metal** | `Metal/VideoBackend.h` | Optimized for Apple platforms [Source/Core/VideoCommon/VideoBackendBase.cpp:42](). |
| **Software** | `Software/VideoBackend.h` | Pixel-accurate CPU rendering for debugging [Source/Core/VideoBackends/Software/SWmain.cpp:40-48](). |

For implementation details of the abstraction layer, see [Video Backends](#3.1).

---

## Texture and Framebuffer Management

The graphics system manages several types of memory buffers:
*   **EFB (Embedded Framebuffer)**: The GameCube/Wii's on-chip memory for rendering. Dolphin emulates this using host textures, often at higher resolutions (Internal Resolution/EFB Scale) [Source/Core/VideoCommon/VideoConfig.h:215]().
*   **XFB (External Framebuffer)**: Main memory buffers used for the final video output. The system handles "EFB to RAM" and "XFB to RAM" copies to support effects that read back the framebuffer [Source/Core/VideoCommon/VideoBackendBase.cpp:95-127]().

For more information on texture caching and custom texture support, see [Texture System](#3.3).

**Sources:** [Source/Core/VideoCommon/VideoBackendBase.cpp:95-112](), [Source/Core/VideoCommon/VideoConfig.h:215-225]()

---

