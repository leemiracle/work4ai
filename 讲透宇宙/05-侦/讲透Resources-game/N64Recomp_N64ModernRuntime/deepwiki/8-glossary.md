<!-- source: DeepWiki mcp.deepwiki.com · repo N64Recomp/N64ModernRuntime · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librecomp/include/librecomp/addresses.hpp](librecomp/include/librecomp/addresses.hpp)
- [librecomp/include/librecomp/mods.hpp](librecomp/include/librecomp/mods.hpp)
- [librecomp/include/librecomp/overlays.hpp](librecomp/include/librecomp/overlays.hpp)
- [librecomp/include/librecomp/rsp.hpp](librecomp/include/librecomp/rsp.hpp)
- [librecomp/include/librecomp/sections.h](librecomp/include/librecomp/sections.h)
- [librecomp/src/eep.cpp](librecomp/src/eep.cpp)
- [librecomp/src/mods.cpp](librecomp/src/mods.cpp)
- [librecomp/src/overlays.cpp](librecomp/src/overlays.cpp)
- [librecomp/src/pi.cpp](librecomp/src/pi.cpp)
- [librecomp/src/recomp.cpp](librecomp/src/recomp.cpp)
- [librecomp/src/rsp.cpp](librecomp/src/rsp.cpp)
- [librecomp/src/ultra_translation.cpp](librecomp/src/ultra_translation.cpp)
- [librecomp/src/vi.cpp](librecomp/src/vi.cpp)
- [ultramodern/include/ultramodern/input.hpp](ultramodern/include/ultramodern/input.hpp)
- [ultramodern/include/ultramodern/ultra64.h](ultramodern/include/ultramodern/ultra64.h)
- [ultramodern/include/ultramodern/ultramodern.hpp](ultramodern/include/ultramodern/ultramodern.hpp)
- [ultramodern/src/audio.cpp](ultramodern/src/audio.cpp)
- [ultramodern/src/events.cpp](ultramodern/src/events.cpp)

</details>



This glossary provides definitions for codebase-specific terminology, N64 hardware abstractions, and recompilation concepts used within `N64ModernRuntime`. It serves as a technical reference for engineers to map high-level concepts to their specific implementations in `librecomp` and `ultramodern`.

## Core Runtime Concepts

### RDRAM Emulation
The N64's 4MB/8MB Main RAM is emulated as a contiguous block of memory. In this runtime, a larger virtual address space is allocated to accommodate the original RDRAM, extended memory for PI handles, and dedicated regions for mod code and data.

*   **`rdram` pointer**: A `uint8_t*` passed to nearly every recompiled function and libultra wrapper. It points to the base of the emulated memory region.
*   **Memory Layout**:
    *   **Main RDRAM**: `0x80000000` to `0x807FFFFF`.
    *   **PI Handles**: Fixed addresses starting at `cart_handle` (`0x80800000`) [librecomp/include/librecomp/addresses.hpp:14-17]().
    *   **Patch RDRAM**: Region for static patches starting at `patch_rdram_start` (`0x80801000`) [librecomp/include/librecomp/addresses.hpp:18]().
    *   **Mod RDRAM**: Region for dynamic mod allocations starting at `mod_rdram_start` (`0x81000000`) [librecomp/include/librecomp/addresses.hpp:20]().
*   **Pointer Macros**:
    *   `TO_PTR(type, var)`: Converts a 32-bit N64 virtual address into a host pointer by offsetting from the `rdram` base [ultramodern/include/ultramodern/ultra64.h:42]().
    *   `MEM_B/MEM_S/MEM_W`: Macros (used in `pi.cpp` and `eep.cpp`) to access RDRAM with proper N64 big-endian semantics.

### Recompilation Bridge
*   **`recomp_context`**: A structure containing the emulated MIPS register state (GPRs, floating point, etc.). It is passed to all recompiled functions to maintain execution state [librecomp/include/librecomp/sections.h:5]().
*   **`recomp_func_t`**: The standard function signature for recompiled N64 code: `void(uint8_t* rdram, recomp_context* ctx)` [librecomp/include/librecomp/sections.h:10]().
*   **`func_map`**: A global `std::unordered_map` that maps N64 RAM addresses to recompiled function pointers (`recomp_func_t*`). This is used to resolve dynamic calls and overlay functions [librecomp/src/overlays.cpp:39]().

### Overlays and Relocations
*   **Overlay**: A section of code or data loaded into RDRAM at runtime, often replacing existing content. `librecomp` tracks these via `SectionTableEntry` [librecomp/include/librecomp/sections.h:37-46]().
*   **Relocations**: Metadata used to patch recompiled code when it is loaded into a non-standard address. Supported types include `R_MIPS_32`, `R_MIPS_26`, `R_MIPS_HI16`, and `R_MIPS_LO16` [librecomp/include/librecomp/sections.h:15-24]().

### Logic Flow: Recompiled Function Resolution
The following diagram illustrates how the runtime resolves an N64 address to a recompiled host function.

**Function Resolution Logic**
```mermaid
graph TD
    A["N64 Virtual Address (e.g. 0x80054321)"] --> B{"Is in func_map?"}
    B -- "Yes" --> C["Execute recomp_func_t*"]
    B -- "No" --> D{"Is Overlay?"}
    D -- "Yes" --> E["load_overlays()"]
    E --> F["Update func_map"]
    F --> C
    D -- "No" --> G["Error: Unresolved Function"]
    
    subgraph "Code Entities"
    C --> C1["librecomp/src/overlays.cpp:149"]
    E --> E1["librecomp/src/overlays.cpp:188"]
    end
```
Sources: [librecomp/src/overlays.cpp:39-40](), [librecomp/src/overlays.cpp:149-163](), [librecomp/src/overlays.cpp:188-200]()

---

## Hardware and OS Terms (libultra)

### PI (Peripheral Interface)
The interface for ROM and Save Media (SRAM/Flash).
*   **`do_rom_read`**: Emulates PI DMA transfers from the ROM buffer to RDRAM [librecomp/src/pi.cpp:64]().
*   **PI Handles**: `OSPiHandle` structs are emulated in RDRAM to satisfy game code that expects to find hardware handles for the Cart, Drive, or Flash [librecomp/src/pi.cpp:42-58]().

### VI (Video Interface)
Controls screen timing and vertical retrace interrupts.
*   **`ViState`**: A double-buffered structure in `ultramodern` that tracks the current `OSViMode`, framebuffer pointer, and retrace message queue [ultramodern/src/events.cpp:44-52]().
*   **`vi_thread_func`**: A critical high-priority thread that emulates the 60Hz (or 50Hz) VI interrupt cycle [ultramodern/src/events.cpp:182-207]().

### SI (Serial Interface)
The interface for controllers and Paks (Rumble/Save).
*   **`osContStartReadData`**: Emulated by bridging to `ultramodern::input` callbacks.
*   **`EEPROM`**: Handled via `osEepromRead/Write` wrappers that redirect to the `librecomp` save system [librecomp/src/eep.cpp:26-88]().

### Threading and Scheduling
*   **`UltraThreadContext`**: Maps an N64 `OSThread` to a host `std::thread`. It uses `moodycamel::LightweightSemaphore` to emulate cooperative MIPS scheduling [ultramodern/include/ultramodern/ultramodern.hpp:24-28]().
*   **`running_queue`**: A linked list of `OSThread` structures in RDRAM, managed by `ultramodern` to determine which recompiled thread runs next [ultramodern/include/ultramodern/ultramodern.hpp:46]().

---

## Modding Jargon

### NRM (N64 Recomp Mod)
A mod package format (ZIP or loose folder) containing a `mod.json` manifest and associated assets/code.
*   **`ModContext`**: The central manager for mod discovery, manifest parsing, and dependency resolution [librecomp/src/recomp.cpp:57]().
*   **`ModFileHandle`**: An abstraction for reading files from either a `ZipModFileHandle` (using `miniz`) or a `LooseModFileHandle` [librecomp/include/librecomp/mods.hpp:175-203]().

### Hooks
Dynamic injection of code at the entry or return of a recompiled function.
*   **`HookDefinition`**: Identifies a hook target by its ROM address and VRAM address [librecomp/include/librecomp/mods.hpp:40-45]().
*   **`at_return`**: A boolean in the hook definition indicating if the mod code should run after the original function completes [librecomp/include/librecomp/mods.hpp:43]().

### Logic Flow: Mod Loading Pipeline
The following diagram bridges the natural language "Mod Loading" to the specific classes and files responsible.

**Mod Loading Pipeline**
```mermaid
graph LR
    Start["scan_mods()"] --> Discovery["ModContext::scan_mod_folder"]
    Discovery --> Manifest["parse_manifest()"]
    Manifest --> DepRes["Dependency Resolution"]
    DepRes --> CodeLoad["load_mods()"]
    
    subgraph "Implementation Entities"
    Start --- S1["librecomp/src/recomp.cpp:110"]
    Discovery --- D1["librecomp/src/mods.cpp:57"]
    Manifest --- M1["librecomp/src/mods.cpp:28"]
    CodeLoad --- C1["librecomp/src/mods.cpp:254"]
    end
```
Sources: [librecomp/src/recomp.cpp:110-122](), [librecomp/src/recomp.cpp:57](), [librecomp/src/mods.cpp:28-41](), [librecomp/include/librecomp/mods.hpp:67-89]()

---

## Technical Abbreviations Table

| Abbreviation | Full Term | Context | Code Pointer |
| :--- | :--- | :--- | :--- |
| **RDRAM** | Rambus DRAM | Main System Memory | [librecomp/include/librecomp/addresses.hpp:10]() |
| **GPR** | General Purpose Register | `recomp_context` registers | [librecomp/include/librecomp/sections.h:5]() |
| **VRAM** | Virtual RAM Address | N64 address (e.g., 0x80...) | [librecomp/include/librecomp/sections.h:51]() |
| **VROM** | Virtual ROM Address | Address within the .z64 file | [librecomp/include/librecomp/sections.h:38]() |
| **UCODE** | Microcode | RSP execution binary | [ultramodern/include/ultramodern/ultra64.h:131]() |
| **MQ** | Message Queue | `OSMesgQueue` for IPC | [ultramodern/include/ultramodern/ultra64.h:113]() |
| **DMA** | Direct Memory Access | PI/SP data transfers | [librecomp/src/pi.cpp:64]() |
| **NRM** | N64 Recomp Mod | Mod file extension/format | [librecomp/src/mods.cpp:253]() |

Sources: [librecomp/include/librecomp/addresses.hpp:8-20](), [librecomp/include/librecomp/sections.h:9-58](), [ultramodern/include/ultramodern/ultra64.h:56-240](), [librecomp/src/mods.cpp:252-255]()