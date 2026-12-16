<!-- source: DeepWiki mcp.deepwiki.com · repo Xeeynamo/psyz · page 3 Graphics Subsystem · fetched 2026-11-16 -->

# Graphics Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp/src/libgpu/sys.c](decomp/src/libgpu/sys.c)
- [psyz/include/libgpu.h](psyz/include/libgpu.h)
- [psyz/include/libpress.h](psyz/include/libpress.h)
- [psyz/src/draw.h](psyz/src/draw.h)
- [psyz/src/psyz/libgpu.c](psyz/src/psyz/libgpu.c)
- [psyz/src/psyz/libgs.c](psyz/src/psyz/libgs.c)
- [psyz/src/psyz/libpress.c](psyz/src/psyz/libpress.c)
- [psyz/tests/expected/load_move_image_priority.png](psyz/tests/expected/load_move_image_priority.png)

</details>



The Graphics Subsystem in PSY-Z provides a multi-layered emulation of the PlayStation GPU hardware and its associated software libraries. It bridges the gap between legacy PSY-Q C code and modern rendering APIs like SDL3 GPU and OpenGL 3.3. The stack is designed to be modular, allowing high-level 3D scene management via `libgs` to decompose into low-level primitives in `libgpu`, which are then dispatched to platform-specific backends.

## Architecture Overview

The graphics stack follows a four-tier execution model. At the top, game code uses high-level 3D functions. These translate into GPU primitive packets, which are queued and eventually flushed to a hardware-accelerated backend that simulates the PlayStation's VRAM and rasterization behavior.

### High-Level 3D: libgs
The High-Level Graphics Library (`libgs`) manages 3D objects, coordinate systems, and light sources. It utilizes the Geometry Transformation Engine (GTE) for math and sorts primitives into a `GsOT` (Ordering Table) for depth-correct rendering.
For details, see [High-Level Graphics Library (libgs)](#3.2).

### Low-Level Primitives: libgpu
The GPU Command Layer (`libgpu`) is the core abstraction for the PlayStation's 2D/3D primitive model. It handles the management of the Ordering Table (OT), primitive structures (like `POLY_GT4`, `SPRITE`, `LINE_F2`), and VRAM transfer commands (`LoadImage`, `StoreImage`).
For details, see [GPU Command Layer (libgpu)](#3.1).

### Rendering Backends
PSY-Z supports two primary backends for translating PS1 draw commands into modern GPU instructions:
*   **SDL3 GPU**: A modern backend using the SDL3 GPU API for high-performance, cross-platform rendering with native shader support. See [SDL3 GPU Rendering Backend (sdl3_gpu)](#3.3).
*   **OpenGL**: A legacy-compatible backend targeting OpenGL 3.3 or GLES 3.0, using FBOs to emulate the PS1 VRAM. See [OpenGL Rendering Backend (sdl3_gl)](#3.4).

## Data Flow & Command Dispatch

The graphics system operates as a FIFO. Primitives are "drawn" by adding them to an Ordering Table (OT). When the frame is ready, the OT is parsed, and commands are sent to the backend.

### Graphics Command Lifecycle Diagram
This diagram shows how high-level calls in `libgs.c` and `libgpu.c` eventually reach the `Draw_` abstraction layer in `draw.h`.

```mermaid
graph TD
    subgraph "High-Level (libgs)"
        GS_INIT["GsInitGraph()"]
        GS_SWAP["GsSwapDispBuff()"]
        GS_DRAW["GsDrawOt()"]
    end

    subgraph "Low-Level (libgpu)"
        GPU_OT["DrawOTag()"]
        GPU_PRIM["DrawPrim()"]
        GPU_ENQ["GPU_Enqueue()"]
        DISPATCH["DispatchPackets()"]
    end

    subgraph "Abstraction (draw.h)"
        D_PUSH["Draw_PushPrim()"]
        D_FLUSH["Draw_FlushBuffer()"]
        D_IMAGE["Draw_LoadImage() / Draw_MoveImage()"]
    end

    GS_DRAW --> GPU_OT
    GPU_OT --> GPU_ENQ
    GPU_PRIM --> GPU_ENQ
    GPU_ENQ --> DISPATCH
    DISPATCH --> D_PUSH
    DISPATCH --> D_IMAGE
    GS_SWAP --> D_FLUSH
```
**Sources:** [psyz/src/psyz/libgpu.c:125-187](), [psyz/src/psyz/libgs.c:129-157](), [psyz/src/draw.h:73-81]()

## Key Code Entities

| Entity | Role | File |
| :--- | :--- | :--- |
| `struct Gpu` | Jump table for GPU functions (addque, sync, reset, etc.) | [psyz/src/psyz/libgpu.c:23-42]() |
| `Psyz_GpuExeque` | Flushes the internal GPU command queue to the backend | [psyz/src/psyz/libgpu.c:125-132]() |
| `DispatchPackets` | Parses raw `u_long` buffers into specific `Draw_` commands | [psyz/src/psyz/libgpu.c:54-123]() |
| `DR_ENV` | Structure for direct GPU environment configuration | [psyz/include/libgpu.h:149-151]() |
| `GsOT` | High-level Ordering Table structure for `libgs` | [psyz/src/psyz/libgs.c:64-75]() |
| `Draw_` API | Backend-agnostic interface defined in `draw.h` | [psyz/src/draw.h:37-81]() |

## VRAM and Display Management

The PS1 VRAM is a 1024x512 (or 1024x1024) area of 16-bit pixels. PSY-Z emulates this using the `Draw_` API, which manages display environments (`DISPENV`) and drawing environments (`DRAWENV`).

### VRAM Command Mapping
The `DispatchPackets` function in `libgpu.c` maps hardware-style GP0 commands to backend calls:

| GP0 Command | Hardware Function | PSY-Z Internal Call |
| :--- | :--- | :--- |
| `0x02` | Frame Buffer Fill | `Draw_ClearImage` |
| `0x80` | VRAM-to-VRAM Move | `Draw_MoveImage` |
| `0xA0` | CPU-to-VRAM Load | `Draw_LoadImage` |
| `0xC0` | VRAM-to-CPU Store | `Draw_StoreImage` |
| `0xE1` | Texpage Setting | `Draw_SetTexpageMode` |
| `0x20-0x7F` | Rendering Primitives | `Draw_PushPrim` |

**Sources:** [psyz/src/psyz/libgpu.c:61-121](), [psyz/src/draw.h:66-76]()

### System Integration Diagram
Associating system-level structures with their code identifiers.

```mermaid
graph LR
    subgraph "Application Space"
        APP["Game Logic"]
    end

    subgraph "libgpu / libgs Entities"
        OT["OT_TYPE / GsOT"]
        PRIM["POLY_GT4 / SPRITE"]
        ENV["DRAWENV / DISPENV"]
    end

    subgraph "Internal Processing"
        Q_BUF["queue_buf [0x4000]"]
        EXE["Psyz_GpuExeque()"]
    end

    APP --> OT
    APP --> PRIM
    APP --> ENV
    OT --> EXE
    PRIM --> EXE
    EXE --> Q_BUF
```
**Sources:** [psyz/src/psyz/libgpu.c:53-54](), [psyz/src/psyz/libgs.c:21-22](), [psyz/include/libgpu.h:123-145]()

## Technical Considerations
*   **64-bit Compatibility**: The `GPU_Enqueue` function handles the alignment of `u_long` (which is 8 bytes on 64-bit systems) to ensure that PS1 primitive structures (which expect 4-byte fields) are correctly translated into the `queue_buf` [psyz/src/psyz/libgpu.c:160-185]().
*   **Synchronous Emulation**: Current GPU emulation is synchronous; `Psyz_GpuExeque` is called on demand, which may result in stale `GPU_STATUS` values if queried immediately after enqueuing [psyz/src/psyz/libgpu.c:7-14]().

---
**Child Pages:**
*   [GPU Command Layer (libgpu)](#3.1)
*   [High-Level Graphics Library (libgs)](#3.2)
*   [SDL3 GPU Rendering Backend (sdl3_gpu)](#3.3)
*   [OpenGL Rendering Backend (sdl3_gl)](#3.4)

---

