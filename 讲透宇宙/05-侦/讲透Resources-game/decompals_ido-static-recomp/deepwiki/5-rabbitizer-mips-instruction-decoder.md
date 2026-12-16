<!-- source: DeepWiki mcp.deepwiki.com · repo decompals/ido-static-recomp · page 5 rabbitizer: MIPS Instruction Decoder · fetched 2026-11-16 -->

# rabbitizer: MIPS Instruction Decoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.gitignore](.gitignore)
- [header.h](header.h)
- [recomp.cpp](recomp.cpp)

</details>



The `ido-static-recomp` project utilizes the **rabbitizer** library to handle the complexities of MIPS instruction decoding and analysis. Rabbitizer provides the foundational data structures used by `recomp.cpp` to transform raw 32-bit words from IDO ELF binaries into a rich, queryable instruction model.

## Overview

Rabbitizer is integrated into the toolchain as a submodule located in `tools/rabbitizer/`. It serves as the primary engine for:
1.  **Decoding**: Converting MIPS machine code into structured objects.
2.  **Disassembly**: Generating human-readable MIPS assembly strings.
3.  **Static Analysis**: Tracking register states and identifying instruction relationships (e.g., `LUI` and `ADDIU` pairing).

The recompiler interacts with rabbitizer primarily through its C++ bindings, wrapping decoded instructions in a local `Insn` struct to manage metadata specific to the recompilation process [recomp.cpp:80-115]().

### Component Architecture

The following diagram illustrates how rabbitizer sits between the raw ELF data and the recompiler's analysis passes.

**Rabbitizer Integration Flow**
```mermaid
graph TD
    subgraph "ELF Input"
        [Raw_Binary_Data]
    end

    subgraph "Rabbitizer Core (tools/rabbitizer)"
        C_Core["C Core (RabbitizerInstruction)"]
        CPP_Bindings["C++ Bindings (rabbitizer::InstructionCpu)"]
        Tracker["RabbitizerRegistersTracker"]
    end

    subgraph "Recompiler (recomp.cpp)"
        Insn_Struct["struct Insn"]
        Analysis["Analysis Passes (pass1-6)"]
    end

    [Raw_Binary_Data] -->|32-bit word| CPP_Bindings
    CPP_Bindings -->|Wraps| C_Core
    Insn_Struct -->|Contains| CPP_Bindings
    Analysis -->|Queries| Insn_Struct
    Analysis -->|Uses| Tracker
```
Sources: [recomp.cpp:15-16](), [recomp.cpp:80-83](), [recomp.cpp:116-136]()

## Core Instruction Model

At the heart of the decoder is the `RabbitizerInstruction` (C) and its C++ counterpart `rabbitizer::InstructionCpu`. These objects hold the decoded fields of an instruction, such as the opcode, registers, and immediates.

In `recomp.cpp`, every instruction found in the `.text` section is instantiated as an `Insn` object [recomp.cpp:116-136](). This object uses rabbitizer to determine instruction properties, such as whether it is a branch [recomp.cpp:159-161]() or if it has specific operand types like labels [recomp.cpp:155-157]().

For more details on the decoding API and supported MIPS variants, see **[Instruction Decoding API](#5.1)**.

## Analysis and Register Tracking

Beyond simple decoding, rabbitizer provides utilities for high-level analysis. The `RabbitizerRegistersTracker` is used to maintain the state of MIPS registers as the recompiler traverses a function. This is critical for:
*   **Symbolic Resolution**: Linking a `LUI` instruction with a subsequent `ADDIU` or `LW`/`SW` to resolve a full 32-bit address.
*   **Jump Table Discovery**: Identifying the base address and index register for `jr` instructions that implement switch statements.

The recompiler extends these capabilities by patching instructions. For instance, it can replace a generic MIPS instruction with a "User Defined" pseudo-instruction like `UniqueId_cpu_li` (Load Immediate) or `UniqueId_cpu_la` (Load Address) during the analysis phase to simplify C code generation [recomp.cpp:61-62](), [recomp.cpp:138-143]().

For more details on state tracking and pairing logic, see **[Register Tracking and Analysis Utilities](#5.2)**.

### Recompiler-Rabbitizer Interaction

The recompiler uses rabbitizer symbols to define its own internal logic for instruction manipulation.

**Code Entity Mapping**
| Recompiler Entity | Rabbitizer Entity | Role |
| :--- | :--- | :--- |
| `struct Insn` | `rabbitizer::InstructionCpu` | Primary container for decoded MIPS instructions [recomp.cpp:82](). |
| `Insn::patchInstruction` | `RabbitizerInstrDescriptor_Descriptors` | Updates the instruction metadata when changing its ID [recomp.cpp:138-143](). |
| `Insn::disassemble` | `RabbitizerRegister_getNameGpr` | Uses rabbitizer's naming logic to generate assembly strings [recomp.cpp:187-195](). |
| `Insn::getImmediate` | `getProcessedImmediate` | Extracts sign-extended or zero-extended values from the instruction [recomp.cpp:171-177](). |

Sources: [recomp.cpp:80-203]()

## Child Pages
- **[Instruction Decoding API](#5.1)**: Detailed look at `RabbitizerInstruction`, instruction IDs, descriptors, and C++ wrappers.
- **[Register Tracking and Analysis Utilities](#5.2)**: Exploration of `RabbitizerRegistersTracker` and its role in address linking and jump table resolution.

---

