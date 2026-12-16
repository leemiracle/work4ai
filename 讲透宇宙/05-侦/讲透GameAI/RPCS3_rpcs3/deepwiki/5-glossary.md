<!-- source: DeepWiki mcp.deepwiki.com · repo RPCS3/rpcs3 · page 5 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Utilities/File.cpp
- Utilities/File.h
- Utilities/Thread.cpp
- Utilities/Thread.h
- rpcs3/Emu/CPU/CPUThread.cpp
- rpcs3/Emu/CPU/CPUThread.h
- rpcs3/Emu/CPU/CPUTranslator.cpp
- rpcs3/Emu/CPU/CPUTranslator.h
- rpcs3/Emu/Cell/Common.h
- rpcs3/Emu/Cell/Modules/cellFs.cpp
- rpcs3/Emu/Cell/Modules/cellGame.cpp
- rpcs3/Emu/Cell/Modules/cellGame.h
- rpcs3/Emu/Cell/Modules/cellSaveData.cpp
- rpcs3/Emu/Cell/Modules/cellSysCache.cpp
- rpcs3/Emu/Cell/Modules/sceNp.cpp
- rpcs3/Emu/Cell/Modules/sceNp.h
- rpcs3/Emu/Cell/Modules/sceNp2.cpp
- rpcs3/Emu/Cell/Modules/sys_ppu_thread_.cpp
- rpcs3/Emu/Cell/Modules/sys_spu_.cpp
- rpcs3/Emu/Cell/PPUFunction.cpp
- rpcs3/Emu/Cell/PPUInterpreter.cpp
- rpcs3/Emu/Cell/PPUThread.cpp
- rpcs3/Emu/Cell/PPUThread.h
- rpcs3/Emu/Cell/PPUTranslator.cpp
- rpcs3/Emu/Cell/PPUTranslator.h
- rpcs3/Emu/Cell/RawSPUThread.cpp
- rpcs3/Emu/Cell/SPUASMJITRecompiler.cpp
- rpcs3/Emu/Cell/SPUCommonRecompiler.cpp
- rpcs3/Emu/Cell/SPUInterpreter.cpp
- rpcs3/Emu/Cell/SPULLVMRecompiler.cpp
- rpcs3/Emu/Cell/SPURecompiler.h
- rpcs3/Emu/Cell/SPUThread.cpp
- rpcs3/Emu/Cell/SPUThread.h
- rpcs3/Emu/Cell/lv2/lv2.cpp
- rpcs3/Emu/Cell/lv2/sys_fs.cpp
- rpcs3/Emu/Cell/lv2/sys_fs.h
- rpcs3/Emu/Cell/lv2/sys_interrupt.cpp
- rpcs3/Emu/Cell/lv2/sys_net.cpp
- rpcs3/Emu/Cell/lv2/sys_net.h
- rpcs3/Emu/Cell/lv2/sys_ppu_thread.cpp
- rpcs3/Emu/Cell/lv2/sys_ppu_thread.h
- rpcs3/Emu/Cell/lv2/sys_spu.cpp
- rpcs3/Emu/Cell/lv2/sys_spu.h
- rpcs3/Emu/Cell/lv2/sys_sync.h
- rpcs3/Emu/NP/np_cache.cpp
- rpcs3/Emu/NP/np_cache.h
- rpcs3/Emu/NP/np_handler.cpp
- rpcs3/Emu/NP/np_handler.h
- rpcs3/Emu/NP/np_notifications.cpp
- rpcs3/Emu/NP/np_requests.cpp
- rpcs3/Emu/NP/np_structs_extra.cpp
- rpcs3/Emu/NP/np_structs_extra.h
- rpcs3/Emu/NP/rpcn_client.cpp
- rpcs3/Emu/NP/rpcn_client.h
- rpcs3/Emu/NP/signaling_handler.cpp
- rpcs3/Emu/NP/signaling_handler.h
- rpcs3/Emu/RSX/Common/ranged_map.hpp
- rpcs3/Emu/RSX/Common/surface_store.h
- rpcs3/Emu/RSX/Common/surface_utils.h
- rpcs3/Emu/RSX/Common/texture_cache.h
- rpcs3/Emu/RSX/Common/texture_cache_helpers.h
- rpcs3/Emu/RSX/Common/texture_cache_utils.h
- rpcs3/Emu/RSX/GL/GLDraw.cpp
- rpcs3/Emu/RSX/GL/GLGSRender.cpp
- rpcs3/Emu/RSX/GL/GLGSRender.h
- rpcs3/Emu/RSX/GL/GLPresent.cpp
- rpcs3/Emu/RSX/GL/GLRenderTargets.cpp
- rpcs3/Emu/RSX/GL/GLRenderTargets.h
- rpcs3/Emu/RSX/GL/GLTextureCache.cpp
- rpcs3/Emu/RSX/GL/GLTextureCache.h
- rpcs3/Emu/RSX/RSXThread.cpp
- rpcs3/Emu/RSX/RSXThread.h
- rpcs3/Emu/RSX/VK/VKDraw.cpp
- rpcs3/Emu/RSX/VK/VKGSRender.cpp
- rpcs3/Emu/RSX/VK/VKGSRender.h
- rpcs3/Emu/RSX/VK/VKGSRenderTypes.hpp
- rpcs3/Emu/RSX/VK/VKPresent.cpp
- rpcs3/Emu/RSX/VK/VKRenderTargets.cpp
- rpcs3/Emu/RSX/VK/VKRenderTargets.h
- rpcs3/Emu/RSX/VK/VKTextureCache.cpp
- rpcs3/Emu/RSX/VK/VKTextureCache.h
- rpcs3/Emu/RSX/rsx_methods.cpp
- rpcs3/Emu/RSX/rsx_utils.cpp
- rpcs3/Emu/RSX/rsx_utils.h
- rpcs3/Emu/System.cpp
- rpcs3/Emu/System.h
- rpcs3/Emu/VFS.cpp
- rpcs3/Emu/VFS.h
- rpcs3/Emu/system_config.h
- rpcs3/Emu/system_config_types.cpp
- rpcs3/Emu/system_config_types.h
- rpcs3/Loader/TRP.cpp
- rpcs3/Loader/TRP.h
- rpcs3/headless_application.cpp
- rpcs3/headless_application.h
- rpcs3/main.cpp
- rpcs3/main_application.cpp
- rpcs3/rpcs3qt/emu_settings.cpp
- rpcs3/rpcs3qt/emu_settings.h
- rpcs3/rpcs3qt/emu_settings_type.cpp
- rpcs3/rpcs3qt/emu_settings_type.h
- rpcs3/rpcs3qt/game_list_frame.cpp
- rpcs3/rpcs3qt/game_list_frame.h
- rpcs3/rpcs3qt/gui_application.cpp
- rpcs3/rpcs3qt/gui_application.h
- rpcs3/rpcs3qt/gui_settings.cpp
- rpcs3/rpcs3qt/gui_settings.h
- rpcs3/rpcs3qt/kernel_explorer.cpp
- rpcs3/rpcs3qt/kernel_explorer.h
- rpcs3/rpcs3qt/main_window.cpp
- rpcs3/rpcs3qt/main_window.h
- rpcs3/rpcs3qt/main_window.ui
- rpcs3/rpcs3qt/rpcn_settings_dialog.cpp
- rpcs3/rpcs3qt/rpcn_settings_dialog.h
- rpcs3/rpcs3qt/settings_dialog.cpp
- rpcs3/rpcs3qt/settings_dialog.ui
- rpcs3/rpcs3qt/tooltips.h
- rpcs3/util/simd.hpp
- rpcs3/util/sysinfo.cpp
- rpcs3/util/sysinfo.hpp

</details>



This page defines codebase-specific terms, jargon, and domain concepts used within the RPCS3 project. It serves as a technical reference for onboarding engineers to understand the mapping between PlayStation 3 hardware concepts and their emulated software counterparts.

## Core System Terms

### PPU (PowerPC Processor Unit)
The primary processing unit of the Cell Broadband Engine. In RPCS3, PPU execution is managed by the `ppu_thread` class.
*   **Implementation**: PPU threads are represented by `ppu_thread` [rpcs3/Emu/Cell/PPUThread.h:18-18]().
*   **Execution**: Handled via interpreters [rpcs3/Emu/Cell/PPUInterpreter.cpp:1-1]() or JIT translators [rpcs3/Emu/Cell/PPUTranslator.cpp:1-1]().
*   **PPU Gateway**: A native assembly stub (`ppu_gateway`) that transitions execution from the emulator's C++ environment into the JIT-compiled code space, managing calling convention conversions and saving native stack pointers [rpcs3/Emu/Cell/PPUThread.cpp:184-221]().

### SPU (Synergistic Processor Unit)
Small, specialized co-processors intended for high-throughput data processing. The PS3 has 8 SPUs (typically 6 available to games).
*   **Implementation**: Managed by the `spu_thread` class [rpcs3/Emu/Cell/SPUThread.h:22-22]().
*   **Local Store (LS)**: Each SPU has 256KB of private memory. In code, this is managed via the `ls` member of `spu_thread` [rpcs3/Emu/Cell/SPUThread.h:22-22]().
*   **MFC (Memory Flow Controller)**: Handles DMA transfers between Main Memory and SPU Local Store. Implementation details involve `MFC_GET` and `MFC_PUT` commands [rpcs3/Emu/Cell/SPUThread.cpp:1-25]().

### RSX (Reality Synthesizer)
The NVIDIA-based GPU of the PS3.
*   **RSX Thread**: A dedicated thread that processes the GPU command FIFO [rpcs3/Emu/RSX/RSXThread.cpp:2-2]().
*   **FIFO Processing**: The core loop that reads and dispatches commands to the rendering backend, managed by `rsx::thread` [rpcs3/Emu/RSX/RSXThread.h:1-10]().
*   **GSRender**: The base abstraction class for rendering backends like Vulkan (`VKGSRender`) and OpenGL (`GLGSRender`) [rpcs3/Emu/RSX/GSRender.h:62-62]().

### LV2 (Level 2 Kernel)
The PS3 operating system kernel. RPCS3 implements this through High-Level Emulation (HLE).
*   **Syscalls**: System calls are dispatched through `ppu_execute_syscall` [rpcs3/Emu/Cell/PPUThread.cpp:179-179]().
*   **Modules (PRX)**: PS3 dynamic libraries. These are analyzed and loaded via `ppu_load_prx` [rpcs3/Emu/Cell/PPUThread.cpp:178-178]().

---

## Memory & Execution Mapping

The following diagram bridges the "Natural Language" PS3 hardware concepts to the specific "Code Entities" in RPCS3.

### Hardware to Code Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["PPU Thread"]
        B["SPU Thread"]
        C["GPU Command FIFO"]
        D["Main Memory"]
        E["VFS / Game Data"]
    end

    subgraph "CodeEntitySpace"
        A1["ppu_thread"]
        B1["spu_thread"]
        C1["rsx::thread"]
        D1["vm::g_sudo_addr"]
        E1["vfs::mount"]
        
        A2["PPUTranslator"]
        B2["spu_llvm_recompiler"]
        C2["VKGSRender"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1
    
    A1 --> A2
    B1 --> B2
    C1 --> C2
```
**Sources**: [rpcs3/Emu/Cell/PPUThread.h:18-18](), [rpcs3/Emu/Cell/SPUThread.h:22-22](), [rpcs3/Emu/RSX/RSXThread.cpp:1-10](), [rpcs3/Emu/Cell/SPULLVMRecompiler.cpp:77-78](), [rpcs3/Emu/VFS.h:2-2]().

---

## Codebase Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **HLE** | High-Level Emulation. Implementing OS functions in C++ instead of emulating the original binary. | `rpcs3/Emu/Cell/lv2/` |
| **LLE** | Low-Level Emulation. Running original system binaries (e.g., `liblv2.sprx`) on the emulated CPU. | [rpcs3/rpcs3qt/settings_dialog.cpp:164-183]() |
| **VFS** | Virtual File System. Maps PS3 paths (e.g., `/dev_hdd0`) to host OS paths. | [rpcs3/Emu/VFS.h:2-2]() |
| **TSX** | Transactional Synchronization Extensions. Used for optimizing atomic operations on supported CPUs. | [rpcs3/Emu/Cell/PPUThread.cpp:84-85]() |
| **GCM** | Graphics Control Management. The low-level graphics API used by PS3 games. | [rpcs3/Emu/RSX/NV47/HW/context.h:10-10]() |
| **IOMAP** | Input/Output Mapping. Used by the RSX to map main memory into GPU-accessible space. | [rpcs3/Emu/RSX/RSXThread.cpp:125-130]() |
| **TTY** | Teletypewriter. Used for logging guest output, often redirected to the emulator log. | [rpcs3/Emu/System.cpp:98-101]() |

---

## Threading & Synchronization

RPCS3 uses a specialized threading model to ensure high performance and accurate emulation.

### Thread Hierarchy and Control Flow
```mermaid
sequenceDiagram
    participant M as "main_window"
    participant E as "Emulator"
    participant P as "ppu_thread"
    participant S as "spu_thread"
    participant R as "rsx::thread"

    M->>E: "Emulator::Start()"
    E->>P: "ppu_thread::run()"
    E->>S: "spu_thread::run()"
    E->>R: "rsx_thread::run()"
    
    Note over P, R: Emulation Loop
    
    P->>E: "CallFromMainThread()"
    E->>M: "Q_EMIT RequestGlobalStylesheetChange()"
```
**Sources**: [rpcs3/Emu/System.cpp:188-204](), [rpcs3/rpcs3qt/main_window.cpp:214-214](), [rpcs3/Emu/Cell/PPUThread.cpp:184-184](), [rpcs3/Emu/RSX/RSXThread.cpp:1-10]().

### Key Threading Classes
*   **`thread_ctrl`**: Provides static methods for thread identification, naming, and basic synchronization [Utilities/Thread.h:1-10]().
*   **`named_thread`**: A wrapper around `std::thread` that sets OS-level thread names for easier debugging [Utilities/Thread.cpp:1-9]().
*   **`Emulator::CallFromMainThread`**: A mechanism for worker threads to queue functions for execution on the UI/Main thread, ensuring thread-safe interaction with Qt widgets [rpcs3/Emu/System.cpp:188-204]().

---

## Domain Concepts

### Game Boot Sequence
The process of initializing the system and starting an executable.
1.  **System Initialization**: `Emulator::Init` is called, setting up core state [rpcs3/Emu/System.cpp:123-138]().
2.  **Mounting**: VFS mounts directories like `/dev_hdd0` and `/dev_bdvd` based on the boot path [rpcs3/Emu/VFS.h:2-10]().
3.  **Loading**: The `ELF` or `SELF` loader parses the executable [rpcs3/Emu/System.cpp:35-39]().
4.  **PPU Initialization**: The primary PPU thread is created and begins execution at the entry point defined in the ELF [rpcs3/Emu/Cell/PPUThread.cpp:170-174]().

### Shader Compilation Pipeline
1.  **Decompilation**: RSX shaders (binary) are translated into an intermediate representation.
2.  **Backend Translation**: IR is converted to GLSL or SPIR-V [rpcs3/Emu/RSX/VK/VKGSRender.cpp:24-25]().
3.  **Caching**: Compiled pipelines are stored in a persistent cache to prevent "stutter" on subsequent runs. This is managed by the `shader_loading_dialog_native` during boot [rpcs3/Emu/RSX/VK/VKGSRender.cpp:3-4]().

### Configuration System
RPCS3 uses a hierarchical configuration system.
*   **`cfg_root`**: The top-level node for all emulator settings [rpcs3/Emu/system_config.h:11-12]().
*   **`node_core`**: Contains CPU-specific settings like PPU/SPU decoders [rpcs3/Emu/system_config.h:13-15]().
*   **`node_video`**: Contains GPU-specific settings like resolution and renderer choice [rpcs3/Emu/system_config.h:113-115]().

**Sources**: [rpcs3/Emu/System.cpp:123-138](), [rpcs3/Emu/RSX/VK/VKGSRender.cpp:1-25](), [rpcs3/Emu/system_config.h:1-115]().