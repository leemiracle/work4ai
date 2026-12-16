<!-- source: DeepWiki mcp.deepwiki.com · repo RPCS3/rpcs3 · extra page RSX Thread and Command Processing · fetched 2026-11-12 -->

# RSX Thread and Command Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Utilities/BitField.h
- Utilities/address_range.h
- Utilities/bit_set.h
- Utilities/geometry.h
- rpcs3/Emu/Cell/Modules/cellGcmSys.cpp
- rpcs3/Emu/Cell/lv2/sys_rsx.cpp
- rpcs3/Emu/Cell/lv2/sys_rsx.h
- rpcs3/Emu/Memory/vm.h
- rpcs3/Emu/Memory/vm_ptr.h
- rpcs3/Emu/Memory/vm_var.h
- rpcs3/Emu/RSX/Capture/rsx_replay.cpp
- rpcs3/Emu/RSX/Capture/rsx_replay.h
- rpcs3/Emu/RSX/Common/texture_cache.cpp
- rpcs3/Emu/RSX/Core/RSXDrawCommands.cpp
- rpcs3/Emu/RSX/Core/RSXDrawCommands.h
- rpcs3/Emu/RSX/GCM.h
- rpcs3/Emu/RSX/GL/GLDraw.cpp
- rpcs3/Emu/RSX/GL/GLGSRender.cpp
- rpcs3/Emu/RSX/GL/GLGSRender.h
- rpcs3/Emu/RSX/GL/GLPresent.cpp
- rpcs3/Emu/RSX/NV47/FW/draw_call.cpp
- rpcs3/Emu/RSX/NV47/FW/draw_call.hpp
- rpcs3/Emu/RSX/NV47/FW/draw_call.inc.h
- rpcs3/Emu/RSX/NV47/FW/reg_context.cpp
- rpcs3/Emu/RSX/NV47/FW/reg_context.h
- rpcs3/Emu/RSX/NV47/HW/common.cpp
- rpcs3/Emu/RSX/NV47/HW/common.h
- rpcs3/Emu/RSX/NV47/HW/context.h
- rpcs3/Emu/RSX/NV47/HW/context_accessors.define.h
- rpcs3/Emu/RSX/NV47/HW/context_accessors.undef.h
- rpcs3/Emu/RSX/NV47/HW/nv4097.cpp
- rpcs3/Emu/RSX/NV47/HW/nv4097.h
- rpcs3/Emu/RSX/Program/GLSLSnippets/RSXProg/RSXDefines2.glsl
- rpcs3/Emu/RSX/Program/GLSLSnippets/RSXProg/RSXFragmentPrologue.glsl
- rpcs3/Emu/RSX/Program/GLSLSnippets/RSXProg/RSXROPEpilogue.glsl
- rpcs3/Emu/RSX/Program/GLSLSnippets/RSXProg/RSXVertexFetch.glsl
- rpcs3/Emu/RSX/RSXThread.cpp
- rpcs3/Emu/RSX/RSXThread.h
- rpcs3/Emu/RSX/RSXZCULL.cpp
- rpcs3/Emu/RSX/RSXZCULL.h
- rpcs3/Emu/RSX/VK/VKDraw.cpp
- rpcs3/Emu/RSX/VK/VKGSRender.cpp
- rpcs3/Emu/RSX/VK/VKGSRender.h
- rpcs3/Emu/RSX/VK/VKGSRenderTypes.hpp
- rpcs3/Emu/RSX/VK/VKPresent.cpp
- rpcs3/Emu/RSX/VK/VKQueryPool.cpp
- rpcs3/Emu/RSX/VK/VKQueryPool.h
- rpcs3/Emu/RSX/rsx_methods.cpp
- rpcs3/Emu/RSX/rsx_utils.cpp
- rpcs3/Emu/RSX/rsx_utils.h
- rpcs3/stdafx.cpp
- rpcs3/tests/test_address_range.cpp
- rpcs3/util/endian.hpp
- rpcs3/util/typeindices.hpp
- rpcs3/util/v128.hpp

</details>



This document details the RSX (Reality Synthesizer) graphics processor emulation thread and its command processing pipeline. It covers FIFO buffer management, command fetching, method dispatch, GPU state management, and synchronization mechanisms between the PPU/SPU threads and the RSX thread.

For information about rendering backend implementations (Vulkan, OpenGL), see Rendering Backends. For texture and surface cache management, see Texture and Surface Caching.

---

## Purpose and Scope

The RSX thread is the primary graphics emulation thread in RPCS3, responsible for:
- Reading graphics commands from the FIFO buffer in RSX memory.
- Parsing and dispatching commands to NV47 hardware method handlers.
- Managing GPU state through the `rsx::method_registers` structure.
- Coordinating with CPU threads for memory access and synchronization.
- Driving the backend rendering implementation (Vulkan or OpenGL).

This page focuses on the command processing pipeline from FIFO read to method execution, excluding backend-specific rendering details.

---

## RSX Thread Architecture

The RSX thread operates as an independent CPU thread that continuously processes graphics commands written by the PPU. The main components are organized as follows:

**RSX Thread Architecture**

```mermaid
graph TB
    [ppu_thread] -->|"vm::write()"| [vm_memory_FIFO]
    [ppu_thread] -->|"atomic store"| [RsxDmaControl]
    
    subgraph "rsx::thread"
        [cpu_task] --> [run_FIFO]
        [run_FIFO] --> [FIFO_control]
        
        subgraph "FIFO_control"
            [m_internal_get]
            [m_cache_512]
            [fetch_u32]
        end
        
        [fetch_u32] --> [flattening_helper]
        [flattening_helper] --> [Method_Dispatch]
    end
    
    [RsxDmaControl] -->|"atomic load"| [FIFO_control]
    [vm_memory_FIFO] -->|"iomap_table"| [FIFO_control]
    
    [Method_Dispatch] --> [rsx_methods_table]
    [rsx_methods_table] --> [nv4097_handlers]
    [rsx_methods_table] --> [flip_command]
    
    [nv4097_handlers] -->|"registers[offset]"| [rsx_method_registers]
    [nv4097_handlers] -->|"draw_arrays"| [GSRender_Backend]
```

Sources: [rpcs3/Emu/RSX/RSXThread.h:102-122](), [rpcs3/Emu/RSX/RSXFIFO.h:129-175](), [rpcs3/Emu/RSX/rsx_methods.cpp:14-18](), [rpcs3/Emu/RSX/RSXFIFO.cpp:26-31]()

---

## Thread Lifecycle

The RSX thread follows a specific initialization and execution pattern managed by the emulator core. The main execution occurs in the `cpu_task()` method, which sets up the environment and enters the command processing loop.

| Phase | Method | Description |
|-------|--------|-------------|
| Initialization | `thread::cpu_task()` | Initialize method registers, DMA manager, backend resources. [rpcs3/Emu/RSX/RSXThread.cpp:1111-1120]() |
| Startup Wait | Loop until `rsx_thread_running` | Wait for FIFO control address to be set. [rpcs3/Emu/RSX/RSXThread.h:124]() |
| FIFO Setup | `fifo_ctrl = std::make_unique<FIFO_control>()` | Create FIFO controller with GET pointer. [rpcs3/Emu/RSX/RSXFIFO.cpp:26-31]() |
| Main Loop | `run_FIFO()` | Process commands continuously. [rpcs3/Emu/RSX/RSXThread.cpp:1142]() |

Sources: [rpcs3/Emu/RSX/RSXThread.cpp:1111-1142](), [rpcs3/Emu/RSX/RSXThread.h:102-124]()

---

## FIFO Buffer Management

The FIFO (First-In-First-Out) buffer is the primary communication channel between the PPU and RSX. Commands are written to a circular buffer in RSX-accessible memory, and the RSX thread reads them using GET/PUT pointer management.

**FIFO Control Structure**

```mermaid
graph LR
    subgraph "Main Memory"
        [FIFOMEM]
    end
    
    subgraph "RsxDmaControl"
        [PUT_Pointer]
        [GET_Pointer]
    end
    
    subgraph "rsx::FIFO::FIFO_control"
        [m_internal_get]
        [m_cache]
        [m_iotable]
    end
    
    [ppu_thread] -->|"vm::write32"| [FIFOMEM]
    [ppu_thread] -->|"store"| [PUT_Pointer]
    [rsx::FIFO::FIFO_control] -->|"read_put"| [PUT_Pointer]
    [rsx::FIFO::FIFO_control] -->|"sync_get"| [GET_Pointer]
    [FIFOMEM] -->|"fetch_u32"| [m_cache]
```

### GET/PUT Pointer Protocol

The FIFO uses a producer-consumer model with atomic pointer updates:

| Pointer | Owner | Purpose | Behavior |
|---------|-------|---------|----------|
| `ctrl->put` | PPU (Producer) | Write position | `atomic_be_t<u32>`, incremented after writing. [rpcs3/Emu/RSX/RSXFIFO.cpp:72-87]() |
| `ctrl->get` | RSX (Consumer) | Read position | `atomic_be_t<u32>`, incremented after processing via `sync_get()`. [rpcs3/Emu/RSX/RSXFIFO.cpp:38-41]() |
| `m_internal_get` | `FIFO_control` | Working copy | Local `u32`, updated continuously; synced to `ctrl->get` periodically. [rpcs3/Emu/RSX/RSXFIFO.cpp:55-69]() |

Sources: [rpcs3/Emu/RSX/RSXFIFO.h:35-51](), [rpcs3/Emu/RSX/RSXFIFO.cpp:26-87]()

---

## Command Fetching and Caching

The FIFO controller implements a caching mechanism to reduce memory access overhead. It operates on 128-byte line granularity and uses IOMAP translation to convert RSX offsets to effective addresses.

**Command Fetch Pipeline**

```mermaid
graph TB
    [fetch_u32] --> [Cache_Check]
    [Cache_Check] -->|"Hit"| [Read_Cache]
    [Cache_Check] -->|"Miss"| [read_put]
    
    [read_put] --> [IOMAP_Lookup]
    [IOMAP_Lookup] --> [vm_reservation_acquire]
    [vm_reservation_acquire] --> [mov_rdata_to_cache]
    [mov_rdata_to_cache] --> [Read_Cache]
```

### Cache Implementation

The `fetch_u32()` method implements the prefetch logic:

| Step | Code Location | Operation |
|------|---------------|-----------|
| Cache Check | [rpcs3/Emu/RSX/RSXFIFO.cpp:91-92]() | Test if address is within current cached range. |
| PUT Read | [rpcs3/Emu/RSX/RSXFIFO.cpp:93]() | Read `put` to determine available data. |
| IOMAP Lookup | [rpcs3/Emu/RSX/RSXFIFO.cpp:102-108]() | Translate RSX address to host memory address via `m_iotable`. |
| Prefetch | [rpcs3/Emu/RSX/RSXFIFO.cpp:142-203]() | Use `vm::reservation_acquire()` and `mov_rdata()` for atomic fetches into `m_cache`. |

Sources: [rpcs3/Emu/RSX/RSXFIFO.cpp:89-203](), [rpcs3/Emu/RSX/RSXFIFO.h:129-175]()

---

## Method Dispatch System

Commands are dispatched to handler functions through a static method table. The system supports register writes and special control commands like flips.

### Method Table and Signals
The RSX uses a table of `rsx_method_t` functions to handle hardware register writes.

| Entity | Code Symbol | Description |
|--------|-------------|-------------|
| Method Table | `rsx::methods` | Array of function pointers indexed by register offset. [rpcs3/Emu/RSX/rsx_methods.cpp:17]() |
| State Signals | `rsx::state_signals` | Bitmask signals indicating register groups are dirty. [rpcs3/Emu/RSX/rsx_methods.cpp:18]() |
| Invalid Handler | `rsx::invalid_method` | Handles unknown or garbage RSX commands. [rpcs3/Emu/RSX/rsx_methods.cpp:20-32]() |

### Special Command Handlers
- **flip_command**: Handles display buffer flips and PPU notification. [rpcs3/Emu/RSX/rsx_methods.cpp:40-66]()
- **user_command**: Dispatches custom user commands to PPU handlers. [rpcs3/Emu/RSX/rsx_methods.cpp:68-88]()
- **draw_barrier**: Manages primitive barriers during disjoint drawing. [rpcs3/Emu/RSX/rsx_methods.cpp:118-129]()

Sources: [rpcs3/Emu/RSX/rsx_methods.cpp:14-129](), [rpcs3/Emu/RSX/rsx_methods.h:1-20]()

---

## GPU State Management

The `rsx::rsx_state` structure (accessed via `method_registers`) maintains the complete GPU state modified by method handlers.

### Register Organization
Registers are initialized to PS3-compatible defaults in `rsx_state::init()`.

| Register Group | Code Offset Example | Initial Value |
|----------------|---------------------|---------------|
| Shader Program | `NV4097_SET_SHADER_PROGRAM` | `(0 << 2) \| (CELL_GCM_LOCATION_LOCAL + 1)` [rpcs3/Emu/RSX/rsx_methods.cpp:142]() |
| Texture Format | `NV4097_SET_TEXTURE_FORMAT` | `R5G6B5` default [rpcs3/Emu/RSX/rsx_methods.cpp:146]() |
| Semaphores | `NV406E_SET_CONTEXT_DMA_SEMAPHORE` | `CELL_GCM_CONTEXT_DMA_SEMAPHORE_R` [rpcs3/Emu/RSX/rsx_methods.cpp:154]() |
| Surface Format | `NV4097_SET_SURFACE_FORMAT` | `0x121` [rpcs3/Emu/RSX/rsx_methods.cpp:181]() |

Sources: [rpcs3/Emu/RSX/rsx_methods.cpp:131-218](), [rpcs3/Emu/RSX/RSXThread.h:239-255]()

---

## Draw Call Processing and Z-Cull

When a draw command is encountered, the RSX thread coordinates with the backend to execute rendering. It also manages Z-Cull (occlusion) reports via `reports::ZCULL_control`.

### Backend Drawing Interaction
The backends (Vulkan and OpenGL) implement `update_draw_state` to synchronize the RSX `method_registers` with the host GPU API.

**Drawing State Synchronization**
- **Vulkan**: `VKGSRender::update_draw_state()` sets line width, blend constants, and stencil masks. [rpcs3/Emu/RSX/VKDraw.cpp:158-187]()
- **OpenGL**: `GLGSRender::update_draw_state()` configures `gl_state` for depth/stencil tests and color masks. [rpcs3/Emu/RSX/GLDraw.cpp:76-157]()

### Z-Cull and Occlusion
The `ZCULL_control` interface manages occlusion queries and Z-cull surface status.
- **Occlusion Queries**: Managed via `vk::query_pool_manager` in Vulkan. [rpcs3/Emu/RSX/VKGSRender.h:102]()
- **Surface Active**: `zcull_surface_active` flag in the RSX thread. [rpcs3/Emu/RSX/RSXThread.h:136]()

Sources: [rpcs3/Emu/RSX/RSXThread.h:135-137](), [rpcs3/Emu/RSX/VKDraw.cpp:158-187](), [rpcs3/Emu/RSX/GLDraw.cpp:76-157](), [rpcs3/Emu/RSX/VKGSRender.h:102]()

---

## Key Data Structures

### FIFO_control Class
Manages the fetching and translation of RSX commands from main memory.
- **Location**: [rpcs3/Emu/RSX/RSXFIFO.h:129-175]()
- **Key Members**: `m_cache`, `m_iotable`, `m_internal_get`.

### rsx_state (method_registers)
Holds the hardware register state and active draw clause.
- **Location**: [rpcs3/Emu/RSX/rsx_methods.h:15]()
- **Key Members**: `registers`, `transform_program`, `current_draw_clause`.

### thread Class
The main RSX emulation thread, inheriting from `cpu_thread`.
- **Location**: [rpcs3/Emu/RSX/RSXThread.h:103]()
- **Key Members**: `fifo_ctrl`, `m_draw_processor`, `zcull_ctrl`, `m_surface_info`.

Sources: [rpcs3/Emu/RSX/RSXFIFO.h:129-175](), [rpcs3/Emu/RSX/RSXThread.h:103-170](), [rpcs3/Emu/RSX/rsx_methods.h:1-20]()

---

