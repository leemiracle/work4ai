<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/ps3recomp · page 6 Game Porting Guide · fetched 2026-11-16 -->

# Game Porting Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/CUSTOM_MODULES.md](docs/CUSTOM_MODULES.md)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/GAME_PORTING_GUIDE.md](docs/GAME_PORTING_GUIDE.md)
- [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md)
- [libs/audio/cellAudio.c](libs/audio/cellAudio.c)

</details>



Porting a PlayStation 3 game using `ps3recomp` is a **per-game project** [docs/GAME_PORTING_GUIDE.md:27-29](). Unlike traditional emulation, which uses a single binary to run many games via dynamic translation, static recompilation transforms a specific game's PowerPC assembly into native C code ahead of time [docs/FAQ.md:11-20](). This results in a native executable with high performance and full modding potential [docs/FAQ.md:17-19]().

The porting process is divided into a 12-phase pipeline that covers everything from initial binary decryption to final graphics and audio integration.

### The Porting Workflow

The following diagram illustrates the transformation from the original PS3 game files into a native PC executable.

**PS3 to Native PC Pipeline**
```mermaid
graph TD
    subgraph "Phase 1-3: Analysis"
        A["EBOOT.BIN (SELF)"] -->|"decrypt_self.py"| B["EBOOT.ELF"]
        B -->|"elf_parser.py"| C["imports.json"]
        B -->|"find_functions.py"| D["functions.json"]
        C -->|"nid_database.py"| E["Resolved NIDs"]
    end

    subgraph "Phase 4-5: Code Generation"
        B -->|"ppu_lifter.py"| F["ppu_recomp.c"]
        B -->|"spu_lifter.py"| G["spu_recomp.c"]
    end

    subgraph "Phase 6-12: Integration"
        F & G -->|"CMake"| H["Native Executable"]
        I["runtime/libps3recomp_runtime"] --> H
        J["libs/HLE Modules"] --> H
        K["templates/project/main.cpp"] --> H
    end
```
Sources: [docs/GAME_PORTING_GUIDE.md:9-21](), [docs/ARCHITECTURE.md:19-67](), [docs/GETTING_STARTED.md:57-135]()

---

## Phase 1: Game Selection and Assessment
Choosing a target requires evaluating its complexity. Ideal candidates are games that work well in RPCS3, use common engines (like PhyreEngine), and have high HLE module coverage [docs/GAME_PORTING_GUIDE.md:55-64](). 

Use `prx_analyzer.py` to check how many of the game's imported PS3 system functions are already implemented in the `ps3recomp` library [docs/GAME_PORTING_GUIDE.md:83-88]().
*   **Low Complexity:** Simple PSN titles (e.g., *flOw*) — Days to weeks [docs/GAME_PORTING_GUIDE.md:44]().
*   **High Complexity:** AAA retail titles (e.g., *The Last of Us*) — Months to years [docs/GAME_PORTING_GUIDE.md:47]().

## Phase 2: Binary Acquisition and Decryption
PS3 binaries are typically encrypted in the SELF (Signed ELF) format [docs/GAME_PORTING_GUIDE.md:96](). You must obtain a decrypted ELF using `tools/elf_parser.py` with the `--decrypt` flag or by dumping the executable from RPCS3 [docs/GAME_PORTING_GUIDE.md:102-111]().

For details, see [Binary Acquisition and Analysis Phase](#6.1).

## Phase 3: Analysis
Once you have an ELF, you must analyze its segments, imports, and exports [docs/ARCHITECTURE.md:23-29](). This phase identifies the "Table of Contents" (TOC) register (`r2`) value, the entry point, and the specific NIDs (Name IDs) the game requires [docs/GAME_PORTING_GUIDE.md:138-147]().

## Phase 4 & 5: Disassembly and Code Generation
The recompiler tools translate PowerPC (PPU) and SPU instructions into C code [docs/ARCHITECTURE.md:51-62]().
1.  **Function Detection:** `find_functions.py` identifies boundaries using prologues and branch targets [docs/GETTING_STARTED.md:88-92]().
2.  **Lifting:** `ppu_lifter.py` and `spu_lifter.py` emit C source where each PPU register maps to a local variable (e.g., `uint64_t r0`) and memory accesses are wrapped in `vm_read`/`vm_write` calls [docs/ARCHITECTURE.md:53-57]().

For details, see [Code Generation and Project Setup](#6.2).

## Phase 6: Project Setup
New ports start from the `templates/project/` directory [docs/GETTING_STARTED.md:95-98](). This provides a pre-configured `CMakeLists.txt` and a `main.cpp` that initializes the runtime [docs/GETTING_STARTED.md:146-163]().

### Configuration (`config.toml`)
The `config.toml` file controls the recompilation and runtime behavior, including:
*   **Paths:** Location of the source ELF and output directories [docs/GETTING_STARTED.md:100]().
*   **Backends:** Selection of graphics (D3D12/Null) and audio (WASAPI/SDL2) backends [docs/GETTING_STARTED.md:180-191]().
*   **HLE Settings:** Which modules to treat as "HLE" vs "Compiled" [docs/GETTING_STARTED.md:189]().

## Phase 7 - 12: Implementation and Testing
The final stages involve bridging the gap between the recompiled game code and the host OS.

**HLE Bridge Mapping**
| PS3 System | Code Entity | Role |
| :--- | :--- | :--- |
| **Memory** | `runtime/memory/vm.h` | Maps 4GB guest space to host [docs/ARCHITECTURE.md:73-77]() |
| **Syscalls** | `runtime/ppu/lv2_syscall_table.h` | Dispatches LV2 kernel calls [docs/GETTING_STARTED.md:139-141]() |
| **Graphics** | `libs/video/rsx_commands.c` | Parses NV47 FIFO commands [docs/ARCHITECTURE.md:157]() |
| **Audio** | `libs/audio/cellAudio.c` | Mixes guest buffers for host output [libs/audio/cellAudio.c:4-6]() |
| **Input** | `libs/input/cellPad.c` | Maps XInput/SDL2 to PS3 controller state |

Sources: [docs/ARCHITECTURE.md:144-158](), [docs/GETTING_STARTED.md:138-142](), [libs/audio/cellAudio.c:1-13]()

### SPU Handling
Games using SPUs require special care. You can either use the `spu_lifter.py` to generate C code for SPU programs or High-Level Emulate (HLE) specific SPU tasks like audio mixing or decompression [docs/ARCHITECTURE.md:106-121]().

### Testing
Testing is performed by comparing the recompiled game's logs and behavior against RPCS3 [docs/GAME_PORTING_GUIDE.md:65-77](). Missing system functions will appear as `[HLE] UNIMPLEMENTED` in the console, requiring new bridges in the game's `stubs.cpp` [docs/GETTING_STARTED.md:144]().

**Core Runtime Entities**
```mermaid
classDiagram
    class "ppu_context" {
        +uint64_t gpr[32]
        +uint64_t cia
        +uint64_t lr
        +vm_read32(addr)
    }
    class "spu_context" {
        +uint128_t gpr[128]
        +uint8_t local_store[262144]
        +spu_dma_get(dst, src, size)
    }
    class "VirtualMemory" {
        +uint8_t* vm_base
        +vm_init()
        +vm_translate(guest_addr)
    }
    "ppu_context" --> "VirtualMemory" : uses
    "spu_context" --> "VirtualMemory" : uses
```
Sources: [docs/ARCHITECTURE.md:54-57](), [docs/ARCHITECTURE.md:73-79](), [docs/FAQ.md:57-60]()

---

