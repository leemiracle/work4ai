<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/ps3recomp · page 5 HLE Library Modules · fetched 2026-11-16 -->

# HLE Library Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/CUSTOM_MODULES.md](docs/CUSTOM_MODULES.md)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/MODULES_REFERENCE.md](docs/MODULES_REFERENCE.md)
- [docs/MODULE_STATUS.md](docs/MODULE_STATUS.md)

</details>



The `libs/` directory contains the High-Level Emulation (HLE) implementations of PlayStation 3 system modules. Instead of executing original Sony binary code, **ps3recomp** replaces these libraries with native C implementations that map guest requests to host OS services (e.g., mapping `cellAudio` to WASAPI/SDL2 or `cellFs` to the local filesystem) [README.md:12-14]().

This architecture allows recompiled games to achieve native performance by eliminating the overhead of emulating complex system hardware and proprietary OS layers [README.md:29-32]().

### HLE Philosophy and Design

Every HLE module in `libs/` follows a consistent structural pattern to ensure compatibility with the recompiled PowerPC code [docs/MODULES_REFERENCE.md:28-36]():

1.  **Static Allocation**: Internal tables and state tracking use fixed-size arrays rather than dynamic allocation to match PS3 hardware constraints [docs/MODULES_REFERENCE.md:87-87]().
2.  **Big-Endian Awareness**: Since the PS3 is a big-endian system, HLE modules must manually swap bytes when reading from or writing to guest memory structures [docs/FAQ.md:140-142]().
3.  **Platform Abstraction**: Modules use `#ifdef` blocks to provide native backends for Windows (Win32/MSVC) and Linux/macOS (POSIX/SDL2) [docs/MODULES_REFERENCE.md:88-89]().
4.  **NID Registration**: Functions are registered using their **Name ID (NID)**, a 32-bit SHA-1 hash that the PS3 uses for dynamic linking [docs/FAQ.md:69-77]().

### Module Organization

The library is organized into functional categories, each residing in its own subdirectory within `libs/` [README.md:89-100]().

#### System and Process Modules
These modules provide the foundational "standard library" for the PS3 environment, including thread management, memory allocation, and system utility callbacks.
*   **Key Files**: `libs/system/sysPrxForUser.c`, `libs/system/cellSysutil.c`, `libs/system/cellSysmodule.c`.
*   For details, see [System and Process Modules](#5.1).

#### Graphics: RSX and cellGcm
Implements the GCM (Graphics Command Management) layer and the RSX command processor. This handles the interface between the game's command buffers and the host rendering backend.
*   **Key Files**: `libs/video/cellGcmSys.c`, `libs/video/rsx_commands.c`, `libs/video/rsx_d3d12_backend.c`.
*   For details, see [Graphics: RSX and cellGcm](#5.2).

#### Audio and Input Modules
Handles gamepad, keyboard, and mouse input mapping, along with the multi-port audio mixing system.
*   **Key Files**: `libs/audio/cellAudio.c`, `libs/input/cellPad.c`.
*   For details, see [Audio and Input Modules](#5.3).

#### Filesystem and Network Modules
Provides PS3-to-host path translation for file I/O and a socket-based networking stack for HTTP/HTTPS and BSD socket operations.
*   **Key Files**: `libs/filesystem/cellFs.c`, `libs/network/sysNet.c`, `libs/network/cellHttp.c`.
*   For details, see [Filesystem and Network Modules](#5.4).

#### SPURS and Synchronization Modules
Manages the **SPU Runtime System (SPURS)**, which coordinates workloads across the Cell's SPU cores, and provides synchronization primitives (mutexes, semaphores) mapped to host equivalents.
*   **Key Files**: `libs/spurs/cellSpurs.c`, `libs/sync/cellSync2.c`.
*   For details, see [SPURS and Synchronization Modules](#5.5).

#### Codec, Font, and Miscellaneous Modules
Includes image decoders (JPEG/PNG/GIF), media demuxers, font rendering via FreeType, and various peripheral stubs.
*   **Key Files**: `libs/codec/cellPngDec.c`, `libs/font/cellFontFT.c`, `libs/misc/cellImeJp.c`.
*   For details, see [Codec, Font, and Miscellaneous Modules](#5.6).

### HLE Bridge Architecture

The following diagram illustrates how a recompiled function call travels from the guest PowerPC context into a native HLE module implementation.

**Guest-to-Host Call Flow**
```mermaid
graph TD
    subgraph "Guest Space (PowerPC)"
        A["Recompiled Function"] -- "Branch to NID Stub" --> B["nid_dispatch()"]
    end

    subgraph "Module Registry"
        B -- "Lookup NID" --> C["ps3_module_registry"]
        C -- "Invoke Bridge" --> D["Bridge Function (bridge_cellFoo)"]
    end

    subgraph "HLE Library (libs/)"
        D -- "Extract GPRs" --> E["cellFooImplementation()"]
        E -- "vm_write" --> F["Guest Memory"]
        E -- "Return CELL_OK" --> D
    end

    D -- "Set GPR3 (Return Code)" --> A
```
Sources: [include/ps3emu/module.h:1-20](), [docs/CUSTOM_MODULES.md:170-182](), [docs/FAQ.md:47-54]()

### Library Categories to Code Entities

This table maps the conceptual HLE categories to their primary implementation files and the core data structures used to maintain state.

| Category | Primary File | Core State / Structs |
| :--- | :--- | :--- |
| **Core System** | `sysPrxForUser.c` | `sys_lwmutex_t`, `sys_lwcond_t` [docs/MODULES_REFERENCE.md:104-112]() |
| **Graphics** | `cellGcmSys.c` | `CellGcmConfig`, `CellGcmContextData` [docs/MODULE_STATUS.md:48-48]() |
| **Filesystem** | `cellFs.c` | `CellFsStat`, `CellFsDirent` [docs/MODULES_REFERENCE.md:184-191]() |
| **Audio** | `cellAudio.c` | `CellAudioPortConfig` [docs/MODULE_STATUS.md:57-57]() |
| **SPURS** | `cellSpurs.c` | `CellSpurs`, `CellSpursWorkArea` [README.md:96-96]() |

**Module Entity Mapping**
```mermaid
graph LR
    subgraph "libs/system/"
        SYS["sysPrxForUser.c"] --> LWM["lwmutex_pool"]
        SYS --> THR["sys_ppu_thread_manager"]
    end

    subgraph "libs/video/"
        GCM["cellGcmSys.c"] --> CMD["rsx_commands.c"]
        CMD --> BKD["rsx_d3d12_backend.c"]
    end

    subgraph "libs/filesystem/"
        FS["cellFs.c"] --> PTH["path_mapping_table"]
    end

    subgraph "libs/audio/"
        AUD["cellAudio.c"] --> MIX["audio_mixing_thread"]
    end
```
Sources: [docs/MODULE_STATUS.md:11-60](), [docs/MODULES_REFERENCE.md:95-200](), [README.md:89-100]()

---

