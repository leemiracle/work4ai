<!-- source: DeepWiki mcp.deepwiki.com · repo arcanite24/gb-recompiled · page 5 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [TODO.md](TODO.md)
- [recompiler/include/recompiler/ir/ir.h](recompiler/include/recompiler/ir/ir.h)
- [recompiler/include/recompiler/symbol_table.h](recompiler/include/recompiler/symbol_table.h)
- [recompiler/src/analyzer.cpp](recompiler/src/analyzer.cpp)
- [recompiler/src/codegen/c_emitter.cpp](recompiler/src/codegen/c_emitter.cpp)
- [recompiler/src/symbol_table.cpp](recompiler/src/symbol_table.cpp)
- [runtime/include/audio.h](runtime/include/audio.h)
- [runtime/include/ppu.h](runtime/include/ppu.h)
- [runtime/src/audio.c](runtime/src/audio.c)
- [runtime/src/differential.c](runtime/src/differential.c)
- [runtime/src/gbrt.c](runtime/src/gbrt.c)
- [runtime/src/ppu.c](runtime/src/ppu.c)

</details>



This glossary defines the technical terms, architectural components, and hardware concepts specific to the `gb-recompiled` project. It serves as a reference for understanding the relationship between Game Boy hardware emulation and static recompilation.

## Core Architectural Terms

### Static Recompiler (`gbrecomp`)
The offline tool that translates Game Boy LR35902 machine code into C source code. It performs control-flow analysis to identify function boundaries and bank-switching patterns before generating code.
*   **Key Files**: `recompiler/src/main.cpp`, `recompiler/src/analyzer.cpp` [recompiler/src/analyzer.cpp:1-6]()
*   **Primary Output**: A C project containing recompiled instructions and a `gb_dispatch` table.

### Runtime Library (`libgbrt`)
The shared support library that recompiled ROMs link against. It provides the implementation for the CPU state, memory bus, PPU, APU, and platform abstraction (SDL2).
*   **Key Files**: `runtime/src/gbrt.c`, `runtime/include/gbrt.h` [runtime/src/gbrt.c:1-5]()

### GBContext
The central data structure representing the entire state of a Game Boy instance. It includes CPU registers (`A`, `B`, `C`, `D`, `E`, `H`, `L`, `PC`, `SP`), flags, and pointers to all memory regions (WRAM, VRAM, HRAM, OAM).
*   **Implementation**: `struct GBContext` in `gbrt.h`.
*   **Usage**: Every recompiled function accepts a `GBContext* ctx` as its first argument [recompiler/src/codegen/c_emitter.cpp:101-107]().

---

## Recompiler & Analysis Terms

### Analyzer
The component responsible for recursive descent traversal of the ROM to build a Control Flow Graph (CFG). It identifies `BasicBlock` and `Function` entities.
*   **Key Function**: `Analyzer::analyze()` in `analyzer.cpp`.
*   **Logic**: It handles complex Game Boy patterns like `RST` jump tables and bank-switch propagation [recompiler/src/analyzer.cpp:145-219]().

### Symbol Table
A mapping of memory addresses to human-readable names, typically imported from `.sym` files. It is used to seed the analyzer with entry points and to generate sanitized C identifiers (e.g., `sym_MainLoop`).
*   **Sanitization**: Logic that converts assembly labels into C-safe names, prefixing with `sym_` and avoiding C keywords [recompiler/src/symbol_table.cpp:56-89]().
*   **Type Inference**: Differentiating between `FUNCTION`, `LABEL`, and `DATA` based on address and naming conventions [recompiler/src/symbol_table.cpp:109-115]().

### IR (Intermediate Representation)
The platform-independent representation of Game Boy instructions used between analysis and C emission.
*   **Structures**: `ir::Program`, `ir::Function`, `ir::BasicBlock`, and `ir::IRInstruction` [recompiler/include/recompiler/ir/ir.h]().

### CEmitter
The C code generator that translates the IR into valid C11 code. It manages indentation, function scoping, and the emission of hardware-wrapped macros (e.g., `gbrt_read8`).
*   **Key Class**: `CEmitter` in `c_emitter.cpp` [recompiler/src/codegen/c_emitter.cpp:44-45]().

### Analysis Entities to Code Mapping
The following diagram illustrates how architectural concepts in the recompiler map to specific C code structures.

**Recompiler Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Game Boy Function"]
        B["Jump Target"]
        C["Memory Access"]
        D["Bank Switch"]
    end

    subgraph "Code Entity Space (recompiler/src/codegen/c_emitter.cpp)"
        A --> E["CEmitter::begin_function"]
        B --> F["CEmitter::emit_label"]
        C --> G["CEmitter::emit_load8_addr"]
        D --> H["CEmitter::emit_bank_hint"]
    end

    subgraph "Generated C Output"
        E --> I["void sym_MyFunc(GBContext* ctx) { ... }"]
        F --> J["sym_Label_01_4000:"]
        G --> K["ctx->A = gbrt_read8(ctx, 0x1234);"]
    end
```
Sources: [recompiler/src/codegen/c_emitter.cpp:101-110](), [recompiler/src/codegen/c_emitter.cpp:118-121](), [recompiler/src/codegen/c_emitter.cpp:144-148]()

---

## Hardware & Runtime Terms

### PPU (Pixel Processing Unit)
The hardware subsystem responsible for generating the video signal. It operates in four modes: H-Blank, V-Blank, OAM Scan, and Drawing.
*   **Cycle Accuracy**: Driven by `ppu_tick` which advances the PPU state machine based on CPU cycles [runtime/src/ppu.c:1-8]().
*   **CGB Support**: Includes CGB-specific palettes and VRAM banking [runtime/src/ppu.c:114-120]().

### APU (Audio Processing Unit)
The subsystem providing four sound channels (Pulse 1, Pulse 2, Wave, Noise).
*   **Frame Sequencer**: A state machine clocked by the `DIV` register that controls envelopes and sweeps [runtime/src/audio.c:197-200]().
*   **Sampling**: Generates 44.1kHz audio using a fixed-point timer for accuracy [runtime/src/audio.c:205-209]().

### Interpreter Fallback
A traditional emulator loop (`gb_interpret`) used when the recompiled code reaches an address that was not analyzed or generated.
*   **Hotspot Analysis**: The runtime tracks which addresses trigger the interpreter most frequently to help engineers improve recompiler coverage [runtime/src/gbrt.c:81-96]().
*   **Key Function**: `gbrt_find_or_allocate_interpreter_hotspot` [runtime/src/gbrt.c:98-128]().

### Differential Execution
A debug mode where the recompiled code and the interpreter run in lock-step. After every instruction, the `GBContext` of both is compared to find divergence.
*   **Key File**: `runtime/src/differential.c` [AGENTS.md:63-66]().

### Hardware to Runtime Mapping
This diagram maps Game Boy hardware components to their respective implementations in the `libgbrt` runtime.

**Hardware Subsystem Mapping**
```mermaid
graph LR
    subgraph "Game Boy Hardware"
        HW_CPU["LR35902 CPU"]
        HW_MEM["Memory Bus"]
        HW_PPU["PPU (LCD)"]
        HW_APU["APU (Sound)"]
    end

    subgraph "Runtime Code (libgbrt)"
        HW_CPU --> RT_CTX["GBContext (gbrt.h)"]
        HW_MEM --> RT_BUS["gb_read8 / gb_write8 (gbrt.c)"]
        HW_PPU --> RT_PPU["ppu_tick (ppu.c)"]
        HW_APU --> RT_APU["gb_audio_step (audio.c)"]
    end

    RT_CTX --- RT_BUS
    RT_BUS --- RT_PPU
    RT_BUS --- RT_APU
```
Sources: [runtime/src/gbrt.c:16-21](), [runtime/src/ppu.c:1-8](), [runtime/src/audio.c:47-48]()

---

## Abbreviations & Jargon

| Term | Definition | Context |
| :--- | :--- | :--- |
| **MBC** | Memory Bank Controller | Hardware on the cartridge used to swap ROM/SRAM banks (e.g., MBC1, MBC5). |
| **CGB** | Color Game Boy | Handheld model with color support and double-speed mode. |
| **DMG** | Dot Matrix Game | The original monochrome Game Boy model. |
| **HRAM** | High RAM | 127 bytes of fast RAM located at `0xFF80-0xFFFE`. |
| **OAM** | Object Attribute Memory | Memory at `0xFE00-0xFE9F` storing sprite data. |
| **RST** | Restart | One-byte call instructions to fixed vectors (e.g., `RST 28h`). Often used for jump tables [recompiler/src/analyzer.cpp:145-219](). |
| **VRAM** | Video RAM | Memory used for tiles and maps. Banked in CGB mode. |
| **WRAM** | Work RAM | General purpose RAM. Banked in CGB mode. |

Sources: [README.md:67-68](), [runtime/src/gbrt.c:16-21](), [recompiler/src/analyzer.cpp:168-192]()