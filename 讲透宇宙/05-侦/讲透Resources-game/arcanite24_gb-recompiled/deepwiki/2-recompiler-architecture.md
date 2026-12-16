<!-- source: DeepWiki mcp.deepwiki.com · repo arcanite24/gb-recompiled · page 2 Recompiler Architecture · fetched 2026-11-16 -->

# Recompiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [recompiler/CMakeLists.txt](recompiler/CMakeLists.txt)
- [recompiler/include/recompiler/ir/ir_builder.h](recompiler/include/recompiler/ir/ir_builder.h)
- [recompiler/src/main.cpp](recompiler/src/main.cpp)

</details>



The `gbrecomp` recompiler transforms Game Boy machine code into portable C11 source code through a multi-stage pipeline. This process moves from raw binary ingestion to control-flow analysis, intermediate representation (IR) lowering, and finally C code emission. The architecture is designed to handle the complexities of the LR35902 CPU, including bank switching, RAM-resident code, and hardware-specific behaviors.

### Recompilation Pipeline

The recompiler follows a linear pipeline where each stage refines the understanding of the ROM's execution flow. This pipeline is orchestrated in `recompiler/src/main.cpp` [recompiler/src/main.cpp:187-193]().

```mermaid
graph TD
    ROM["ROM Binary (.gb/.gbc)"] --> Loader["ROM Loader & Header Parser"]
    Loader --> Analyzer["Static Analyzer (CFG Generation)"]
    Symbols[".sym Files"] -.-> Analyzer
    Analyzer --> IRBuilder["IR Builder (Translation to IR)"]
    IRBuilder --> Optimizer["IR Optimizer"]
    Optimizer --> CEmitter["C Emitter (Codegen)"]
    CEmitter --> Output["Generated C Project"]

    subgraph "Natural Language Space"
        direction LR
        n1["Load & Validate"]
        n2["Discover Code"]
        n3["Abstract Logic"]
        n4["Emit Source"]
    end

    subgraph "Code Entity Space"
        direction LR
        c1["gbrecomp::ROM"]
        c2["gbrecomp::Analyzer"]
        c3["gbrecomp::ir::Program"]
        c4["gbrecomp::codegen::CEmitter"]
    end

    Loader --- c1
    Analyzer --- c2
    IRBuilder --- c3
    CEmitter --- c4
```
**Sources:** [recompiler/src/main.cpp:187-193](), [recompiler/CMakeLists.txt:3-14]()

---

### ROM Loading & Header Parsing
The first stage involves the `gbrecomp::ROM` class, which loads the binary into memory and validates the Nintendo Logo and Header Checksum. It parses the cartridge header to determine the Memory Bank Controller (MBC) type, ROM size, and RAM size. This information is critical for the Analyzer to understand how many banks exist and how they are swapped.

For details, see [ROM Loading & Header Parsing](#2.1).

**Sources:** [recompiler/src/main.cpp:6-12](), [recompiler/src/rom.cpp:1-50]()

---

### Static Analyzer & Control Flow Graph
The `gbrecomp::Analyzer` performs a recursive descent traversal of the ROM to identify code vs. data. It starts from the entry point (0x0100) and interrupt vectors, following all jump and call targets. It uses constant propagation to resolve bank switches and identifies "RAM Overlays"—code snippets (like OAM DMA routines) that are copied to HRAM/WRAM and executed there.

The result of this stage is an `AnalysisResult`, which contains a mapping of every discovered instruction and its relationship to other blocks.

For details, see [Static Analyzer & Control Flow Graph](#2.2).

**Sources:** [recompiler/src/analyzer.cpp:1-100](), [recompiler/src/main.cpp:103-145]()

---

### Intermediate Representation (IR)
Before C code is generated, the recompiler lowers the analyzed instructions into an Intermediate Representation (IR). The `gbrecomp::ir::IRBuilder` translates SM83 opcodes into a sequence of `ir::IRInstruction` objects within an `ir::Program` structure. This abstraction allows for platform-independent optimizations and simplifies the logic for handling Game Boy flags (Z, N, H, C).

For details, see [Intermediate Representation (IR)](#2.3).

**Sources:** [recompiler/include/recompiler/ir/ir_builder.h:29-40](), [recompiler/src/ir/ir_builder.cpp:1-50]()

---

### Symbol Table & Name Sanitization
To make the generated C code readable and debuggable, `gbrecomp` can load `.sym` files (standard Game Boy symbol format). The `SymbolTable` class maps addresses to human-readable names. These names are passed through a sanitization process to ensure they are valid C identifiers (e.g., adding `sym_` prefixes and avoiding C keywords) before being used as function names in the output.

For details, see [Symbol Table & Name Sanitization](#2.4).

**Sources:** [recompiler/src/symbol_table.cpp:1-40](), [recompiler/src/main.cpp:62-62]()

---

### C Code Generation (CEmitter)
The final stage is the `CEmitter`. It takes the `ir::Program` and generates `.c` and `.h` files. The generated code uses a "Dispatcher" pattern (`gb_dispatch`) to handle jumps between different banks and memory regions. The emitter also handles "cycle batching," where it accumulates CPU cycles from several instructions and executes them as a single update to the runtime subsystems (PPU, APU, Timer).

For details, see [C Code Generation (CEmitter)](#2.5).

**Sources:** [recompiler/src/codegen/c_emitter.cpp:1-100](), [recompiler/src/main.cpp:185-185]()

---

### Multi-ROM Launcher & Batch Mode
When `gbrecomp` is pointed at a directory instead of a single file, it enters batch mode. It spawns parallel workers to recompile every ROM in the folder and generates a "Launcher" project. This launcher uses Dear ImGui to provide a graphical menu for selecting and booting different recompiled games from a single executable.

For details, see [Multi-ROM Launcher & Batch Mode](#2.6).

**Sources:** [recompiler/src/main.cpp:43-45](), [recompiler/src/main.cpp:101-112]()

---

### Architectural Entity Mapping

This diagram bridges the conceptual stages to the specific C++ classes and file structures found in the `recompiler/` directory.

```mermaid
classDiagram
    class ROM {
        +vector~uint8_t~ data
        +parse_header()
        +get_bank(n)
    }
    class Analyzer {
        +AnalysisResult result
        +analyze_recursive()
        +detect_ram_overlays()
    }
    class IRBuilder {
        +Program build()
        +lower_instruction()
    }
    class CEmitter {
        +generate_output()
        +emit_function()
        +emit_dispatch()
    }

    ROM "1" --> "1" Analyzer : Input
    Analyzer "1" --> "1" IRBuilder : AnalysisResult
    IRBuilder "1" --> "1" CEmitter : ir::Program
    CEmitter "1" --> "*" C_Files : Writes
```
**Sources:** [recompiler/src/main.cpp:6-12](), [recompiler/include/recompiler/ir/ir_builder.h:29-48](), [recompiler/CMakeLists.txt:3-14]()

---

