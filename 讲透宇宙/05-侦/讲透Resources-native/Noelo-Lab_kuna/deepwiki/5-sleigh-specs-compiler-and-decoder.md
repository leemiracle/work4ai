<!-- source: DeepWiki mcp.deepwiki.com · repo Noelo-Lab/kuna · page 5 SLEIGH: Specs, Compiler and Decoder · fetched 2026-11-16 -->

# SLEIGH: Specs, Compiler and Decoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-base/src/partmap.rs](decompiler/crates/kuna-base/src/partmap.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_armflowcontext.rs](decompiler/crates/kuna-decomp/src/p2_lift/kuna_armflowcontext.rs)
- [decompiler/crates/kuna-sleigh/src/globalcontext.rs](decompiler/crates/kuna-sleigh/src/globalcontext.rs)
- [decompiler/crates/kuna-sleigh/src/kuna_contextscope.rs](decompiler/crates/kuna-sleigh/src/kuna_contextscope.rs)
- [decompiler/crates/kuna-sleigh/src/sleigh.rs](decompiler/crates/kuna-sleigh/src/sleigh.rs)
- [decompiler/crates/kuna-sleigh/src/slghsymbol.rs](decompiler/crates/kuna-sleigh/src/slghsymbol.rs)
- [decompiler/crates/kuna-sleigh/src/translate.rs](decompiler/crates/kuna-sleigh/src/translate.rs)
- [decompiler/crates/kuna-sleigh/tests/arm_neon_vldm_regression.rs](decompiler/crates/kuna-sleigh/tests/arm_neon_vldm_regression.rs)
- [decompiler/crates/kuna-sleigh/tests/combined_decode.rs](decompiler/crates/kuna-sleigh/tests/combined_decode.rs)
- [decompiler/crates/kuna-sleigh/tests/golden_lift.rs](decompiler/crates/kuna-sleigh/tests/golden_lift.rs)
- [decompiler/crates/kuna-sleigh/tests/instruction_mask.rs](decompiler/crates/kuna-sleigh/tests/instruction_mask.rs)
- [notes/aif-gap-performance.md](notes/aif-gap-performance.md)

</details>



This page provides a high-level overview of how kuna handles processor specifications, from their definition to their use in runtime instruction decoding. It introduces the core components involved in translating machine code into an intermediate representation (p-code) and assembly. For detailed information on each component, refer to the linked child pages.

## SLEIGH Runtime and Translate Engine

The `kuna-sleigh` crate implements the SLEIGH runtime and translation engine, responsible for instruction decoding and p-code generation. This engine is a port of Ghidra's `decompiler/cpp/sleigh.{hh,cc}` and related context parsing components [decompiler/crates/kuna-sleigh/src/sleigh.rs:1-2]().

The core of the runtime is the `Sleigh` struct, which combines the processor specification state, a loader for instruction bytes, context values, and reusable arenas for parsing and p-code generation [decompiler/crates/kuna-sleigh/src/sleigh.rs:4-5](). It uses interior mutability for loaders, context state, and caches, allowing translation methods to operate on an immutable `&self` reference [decompiler/crates/kuna-sleigh/src/sleigh.rs:12-14]().

The `Translate` trait defines the interface for disassembly and p-code translation [decompiler/crates/kuna-sleigh/src/translate.rs:1-2](). Implementations of this trait, such as `Sleigh`, expose configuration through `TranslateBase` and manage address spaces via an `AddrSpaceManager` [decompiler/crates/kuna-sleigh/src/translate.rs:4-6]().

### Key Components:

-   **`Sleigh`**: The central structure for managing the SLEIGH specification, loading instruction bytes via the `LoadImage` trait, and performing instruction decoding and p-code generation. It maintains a `ParserContext` for each instruction being parsed [decompiler/crates/kuna-sleigh/src/sleigh.rs:143-172]().
-   **`LoadImage`**: An interface for the SLEIGH engine to read instruction bytes from memory [decompiler/crates/kuna-sleigh/src/loadimage.rs:1-2](). This allows the engine to be decoupled from the specific binary format.
-   **`ContextDatabase` and `ContextCache`**: These manage the address-based decoding context and tracked register values. `ContextInternal` is the concrete implementation storing context in address partitions [decompiler/crates/kuna-sleigh/src/globalcontext.rs:1-3]().
-   **`ParserContext`**: Holds the state maintained while parsing a single instruction, including instruction bytes, local context words, and the constructor tree [decompiler/crates/kuna-sleigh/src/sleigh.rs:143-172]().
-   **`PcodeEmit` and `AssemblyEmit`**: Traits that define how generated p-code operations and assembly text are returned to the application [decompiler/crates/kuna-sleigh/src/translate.rs:131-153]().
-   **Context Scopes**: `ContextScope` and `DecodeContextScope` provide transactional context management for speculative decoding, allowing changes to be rolled back or committed [decompiler/crates/kuna-sleigh/src/kuna_contextscope.rs:1-2](). This is crucial for handling conditional instruction flows and ensuring correct context propagation.

#### SLEIGH Runtime Data Flow

```mermaid
graph TD
    A[Instruction Bytes] --> B{Sleigh Engine};
    B -- "Reads bytes via LoadImage" --> C[LoadImage];
    B -- "Manages context via ContextDatabase" --> D[ContextDatabase];
    B -- "Parses instruction into ParserContext" --> E[ParserContext];
    E -- "Resolves symbols via SymbolTable" --> F[SymbolTable];
    E -- "Generates P-code" --> G[PcodeEmit];
    E -- "Generates Assembly" --> H[AssemblyEmit];
    D -- "Caches context via ContextCache" --> I[ContextCache];
    J[ContextScope/DecodeContextScope] -- "Manages transactional context" --> D;

    subgraph "kuna-sleigh crate"
        B
        C
        D
        E
        F
        G
        H
        I
        J
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
```
Sources: [decompiler/crates/kuna-sleigh/src/sleigh.rs:1-14](), [decompiler/crates/kuna-sleigh/src/translate.rs:1-6](), [decompiler/crates/kuna-sleigh/src/globalcontext.rs:1-3](), [decompiler/crates/kuna-sleigh/src/sleigh.rs:143-172](), [decompiler/crates/kuna-sleigh/src/translate.rs:131-153](), [decompiler/crates/kuna-sleigh/src/kuna_contextscope.rs:1-2]()

For details, see [SLEIGH Runtime and Translate Engine](#5.1).

## slacomp and Vendored Ghidra Specs

kuna leverages Ghidra's SLEIGH processor specifications, which are defined in `.slaspec`, `.sinc`, and `.cspec` files. These specifications are compiled into a binary `.sla` format using the `slacomp` tool. The compiled `.sla` files are then vendored into the `specs/Ghidra/Processors` directory within the kuna repository.

The `slacomp` tool is essential for converting human-readable SLEIGH specifications into the machine-readable format consumed by the `kuna-sleigh` runtime. This process involves parsing the specification files, building symbol tables, and generating the instruction patterns and p-code templates.

### Specification Files:

-   **`.slaspec`**: The main SLEIGH specification file, defining the instruction set, registers, and p-code semantics.
-   **`.sinc`**: Included files that provide common definitions or specific instruction patterns.
-   **`.cspec`**: Context specification files that define processor context variables and their behavior.

### Vendoring and Testing:

The vendored `.sla` files are critical for kuna's functionality. To ensure fidelity with Ghidra, golden `.sla` parity tests are performed. These tests compare the output of kuna's SLEIGH engine against known good outputs generated by Ghidra, ensuring that the translation process is accurate.

The `golden_lift` tests, for example, replay per-instruction raw p-code lift fixtures generated by a C++ oracle. The Rust SLEIGH runtime must reproduce these dumps byte-for-byte, including handling specific context and error conditions [decompiler/crates/kuna-sleigh/tests/golden_lift.rs:1-17]().

Architecture-specific fixes are often necessary to address discrepancies or improve performance for particular architectures like ARM, SPARC, and RISCV. For instance, a regression test exists to prevent panics related to `ParserContext::expandState` during ARM Thumb-2 instruction decoding [decompiler/crates/kuna-sleigh/tests/arm_neon_vldm_regression.rs:1-17]().

#### SLEIGH Specification Workflow

```mermaid
graph TD
    A["Natural Language Instruction Set Description"] --> B["SLEIGH Specification Files (.slaspec, .sinc, .cspec)"];
    B --> C["slacomp (SLEIGH Compiler)"];
    C --> D["Compiled .sla File"];
    D --> E["specs/Ghidra/Processors/ (Vendored)"];
    E --> F["kuna-sleigh Runtime"];
    F -- "Instruction Decoding & P-code Generation" --> G["Decompiler Pipeline (kuna-decomp)"];
    E -- "Golden .sla Parity Tests" --> H["Test Harness (e.g., golden_lift.rs)"];
    H -- "Ensures Fidelity" --> F;

    subgraph "Code Entity Space"
        C
        D
        E
        F
        G
        H
    end
```
Sources: [decompiler/crates/kuna-sleigh/tests/golden_lift.rs:1-17](), [decompiler/crates/kuna-sleigh/tests/arm_neon_vldm_regression.rs:1-17]()

For details, see [slacomp and Vendored Ghidra Specs](#5.2).

---

