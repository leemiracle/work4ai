<!-- source: DeepWiki mcp.deepwiki.com · repo decompals/ido-static-recomp · page 3 Static Recompiler (recomp) · fetched 2026-11-16 -->

# Static Recompiler (recomp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [elf.h](elf.h)
- [header.h](header.h)
- [recomp.cpp](recomp.cpp)

</details>



The core of the `ido-static-recomp` project is the `recomp.cpp` engine. It is responsible for translating MIPS IRIX ELF binaries into functionally equivalent C code. This process involves a multi-stage pipeline that transitions from raw binary data to a structured Control Flow Graph (CFG), and finally to a high-level C representation that utilizes an emulation layer for IRIX-specific system calls.

### System Overview

The recompiler operates by loading an ELF file, disassembling its instructions using the `rabbitizer` library, and performing several analysis passes to resolve branch targets, jump tables, and register liveness. The final output is a `.c` file that, when compiled with the project's headers, reproduces the logic of the original IDO toolchain components.

#### Recompilation Pipeline
The following diagram illustrates the flow of data through the `recomp.cpp` engine:

**Binary to C Translation Flow**
```mermaid
graph TD
    subgraph "Input Space"
        ELF["MIPS ELF Binary"]
    end

    subgraph "recomp.cpp Core"
        Parser["ELF Parser (main)"]
        Disasm["Disassembler (disassemble)"]
        Analysis["Analysis Passes (pass1 - pass6)"]
        CodeGen["C Generator (dump_c)"]
    end

    subgraph "External Libraries"
        RAB["rabbitizer::InstructionCpu"]
    end

    ELF --> Parser
    Parser --> Disasm
    Disasm <--> RAB
    Disasm --> Analysis
    Analysis --> CodeGen
    CodeGen --> Output["Generated .c File"]
```
**Sources:** [recomp.cpp:1-243](), [recomp.cpp:16641-16700]()

---

### ELF Parsing and Instruction Disassembly
The entry point of the recompiler parses the MIPS ELF header (`Elf32_Ehdr`) and section headers (`Elf32_Shdr`) to locate executable code and data. It specifically extracts `.text`, `.data`, `.rodata`, and `.bss` sections, along with MIPS-specific sections like `.reginfo`.

Each 32-bit word in the `.text` section is wrapped in an `Insn` object, which encapsulates a `rabbitizer::InstructionCpu` instance for decoding.

*   **Key Structures:** `Elf32_Ehdr`, `Elf32_Shdr`, `Elf32_Sym`.
*   **Key Function:** `disassemble()` iterates through the text section and populates the `insns` vector.

For details, see [ELF Parsing and Instruction Disassembly](#3.1).

**Sources:** [elf.h:39-67](), [recomp.cpp:80-136](), [recomp.cpp:243-245]()

---

### Analysis Passes and Control Flow Graph
Once disassembled, the instructions undergo six distinct analysis passes to reconstruct the program's logic. These passes transform a linear list of instructions into a graph of `Insn` nodes connected by `Edge` objects.

**Analysis Pass Architecture**
```mermaid
graph LR
    P1["Pass 1: Branch/LUI Linking"] --> P2["Pass 2: Func Returns/Patching"]
    P2 --> P3["Pass 3: CFG Construction"]
    P3 --> P4["Pass 4: Forward Liveness"]
    P4 --> P5["Pass 5: Backward Liveness"]
    P5 --> P6["Pass 6: Signature Finalization"]

    subgraph "recomp.cpp Entities"
        P1 -- "resolves" --> label_addresses
        P3 -- "populates" --> successors["Insn::successors"]
        P5 -- "calculates" --> b_livein["Insn::b_livein"]
    end
```

*   **Pass 1-2:** Resolve jump targets, link `LUI` and `ADDIU` pairs, and identify function boundaries.
*   **Pass 3:** Builds the CFG using `EdgeType` (e.g., `NORMAL`, `FUNCTION_CALL`, `FUNCTION_EXIT`).
*   **Pass 4-5:** Perform liveness analysis to determine which registers are active at any given point, which is critical for reducing C code verbosity.
*   **Pass 6:** Finalizes function signatures and arguments.

For details, see [Analysis Passes and Control Flow Graph](#3.2).

**Sources:** [recomp.cpp:66-79](), [recomp.cpp:109-114](), [recomp.cpp:244-250]()

---

### C Code Generation
The final stage, `dump_c()`, iterates through the analyzed functions and instructions to emit C code. Instead of emulating a CPU at runtime, `recomp.cpp` maps MIPS opcodes directly to C expressions (e.g., a MIPS `addu` becomes a C addition).

*   **Instruction Mapping:** `dump_instr()` converts individual `Insn` objects into C statements.
*   **Control Flow:** Conditional branches are converted to `if` statements and `goto` labels.
*   **Function Calls:** External calls are routed through an `extern_functions[]` table, while internal calls use direct C function calls.
*   **Memory Access:** Handled via the `MEM_U32`, `MEM_U16`, etc., macros defined in the runtime headers to manage guest-to-host address translation.

For details, see [C Code Generation](#3.3).

**Sources:** [recomp.cpp:179-202](), [header.h:8-10](), [recomp.cpp:16590-16640]()

---

