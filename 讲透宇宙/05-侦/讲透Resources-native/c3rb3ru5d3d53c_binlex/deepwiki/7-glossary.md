<!-- source: DeepWiki mcp.deepwiki.com · repo c3rb3ru5d3d53c/binlex · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [assets/logo.svg](assets/logo.svg)
- [bindings/python/project/binlex/semantics/__init__.py](bindings/python/project/binlex/semantics/__init__.py)
- [bindings/python/project/binlex/semantics/__init__.pyi](bindings/python/project/binlex/semantics/__init__.pyi)
- [bindings/python/src/config/config.rs](bindings/python/src/config/config.rs)
- [bindings/python/src/lifters/llvm.rs](bindings/python/src/lifters/llvm.rs)
- [bindings/python/src/semantics/mod.rs](bindings/python/src/semantics/mod.rs)
- [crates/binlex_tools/binlex-web/src/assets/logo.svg](crates/binlex_tools/binlex-web/src/assets/logo.svg)
- [docs/processors.md](docs/processors.md)
- [src/controlflow/block.rs](src/controlflow/block.rs)
- [src/controlflow/function.rs](src/controlflow/function.rs)
- [src/controlflow/graph.rs](src/controlflow/graph.rs)
- [src/controlflow/instruction.rs](src/controlflow/instruction.rs)
- [src/controlflow/mod.rs](src/controlflow/mod.rs)
- [src/core/architecture.rs](src/core/architecture.rs)
- [src/genetics/allelepair.rs](src/genetics/allelepair.rs)
- [src/genetics/chromosome.rs](src/genetics/chromosome.rs)
- [src/genetics/gene.rs](src/genetics/gene.rs)
- [src/indexing/local/tests.rs](src/indexing/local/tests.rs)
- [src/lifters/backend.rs](src/lifters/backend.rs)
- [src/lifters/llvm/lifter.rs](src/lifters/llvm/lifter.rs)
- [src/lifters/llvm/lifter/encoding.rs](src/lifters/llvm/lifter/encoding.rs)
- [src/lifters/llvm/lifter/syscalls.rs](src/lifters/llvm/lifter/syscalls.rs)
- [src/processor/registry.rs](src/processor/registry.rs)
- [src/runtime/dispatch.rs](src/runtime/dispatch.rs)
- [src/runtime/transports/ipc/pool.rs](src/runtime/transports/ipc/pool.rs)
- [src/semantics/ir/instruction.rs](src/semantics/ir/instruction.rs)
- [src/semantics/ir/validate.rs](src/semantics/ir/validate.rs)
- [src/semantics/mod.rs](src/semantics/mod.rs)
- [src/symbolic/executor.rs](src/symbolic/executor.rs)
- [src/symbolic/state.rs](src/symbolic/state.rs)
- [tests/test_feature_accessors.rs](tests/test_feature_accessors.rs)
- [tests/test_imaging_hashes.rs](tests/test_imaging_hashes.rs)

</details>



This glossary defines technical terms, domain-specific jargon, and architectural concepts used throughout the `binlex` framework. It serves as a reference for engineers to understand the mapping between the genomics-inspired terminology and the underlying binary analysis implementation.

## Genetic Representation Terms

Binlex uses a genomics-inspired hierarchy to model binary structures, enabling systematic similarity analysis and pattern matching.

### Allele Pair
A pair of nibbles (a byte) represented in a YARA-compatible format. An allele pair can be concrete (e.g., `90`) or wildcarded (e.g., `??`, `?0`, `0?`).
*   **Code Pointer:** `AllelePair` struct in [src/genetics/allelepair.rs:1-10]().
*   **Data Flow:** Chromosomes are decomposed into `AllelePair` sequences for YARA rule generation.

### Chromosome
A sequence of `AllelePair` objects representing the byte pattern and wildcard mask of a binary entity (Instruction, Block, or Function).
*   **Code Pointer:** `Chromosome` struct in [src/genetics/chromosome.rs:69-74](); `ChromosomeJson` in [src/genetics/chromosome.rs:38-65]().
*   **Implementation:** Stores `raw_bytes` and a `wildcard_mask` of equal length [src/genetics/chromosome.rs:78-90]().

### Gene
The smallest unit of the genetic model, representing a single nibble (4 bits).
*   **Code Pointer:** `Gene` implementation in [src/genetics/gene.rs:1-10]().

### Genome
A collection of chromosomes that define a higher-level binary entity, such as a basic block or a function.
*   **Reference:** [README.md:27-27]().

---

## Control Flow & Analysis Terms

### Basic Block (Block)
A contiguous sequence of instructions with exactly one entry point and one exit point.
*   **Code Pointer:** `Block` struct in [src/controlflow/block.rs:55-121]().
*   **Key Property:** Includes `successor_references` and `predecessor_references` to build the Control Flow Graph (CFG) [src/controlflow/block.rs:81-86]().

### Function
A collection of basic blocks identified as a single logical unit of execution.
*   **Code Pointer:** `Function` struct in [src/controlflow/function.rs:53-119]().
*   **Attributes:** Tracks `cyclomatic_complexity`, `edges`, and whether the function is `contiguous` [src/controlflow/function.rs:83-106]().

### Graph (Control Flow Graph)
The central data structure managing the relationships between instructions, blocks, and functions.
*   **Code Pointer:** `Graph` struct in [src/controlflow/graph.rs:22-40]().
*   **Implementation:** Uses `GraphQueue` to manage addresses during the discovery and analysis stages [src/controlflow/graph.rs:70-81]().

### Markov Importance
A scoring system that uses Markov chains to determine the relative "importance" or "uniqueness" of blocks within a function's CFG.
*   **Code Pointer:** `markov` field in `FunctionJson` [src/controlflow/function.rs:102-104]().

---

## Semantic & Lifting Terms

### IR (Intermediate Representation)
The architecture-neutral representation of instruction semantics. Binlex uses a custom Semantic IR before lifting to LLVM or VEX.
*   **Code Pointer:** `Semantic` struct in [src/semantics/mod.rs:1-20]().

### Lifter
A component that translates binary instructions or semantic IR into a higher-level IR like LLVM Bitcode or VEX IRSB.
*   **Code Pointer:** `Lifter` trait and `LifterBackend` enum in [src/lifters/backend.rs:13-18]().
*   **Backends:** Supports `Llvm` [src/lifters/llvm/lifter.rs:47-57]() and `Vex` [src/lifters/backend.rs:17-17]().

### Symbolic Executor
An engine that executes instructions using symbolic values instead of concrete bytes, allowing for path exploration and constraint solving.
*   **Code Pointer:** `SymbolicExecutor` in [src/symbolic/executor.rs:7-10]().
*   **State Management:** Uses `SymbolicCpuState` to track register and memory values [src/symbolic/executor.rs:55-55]().

---

## System Architecture Mapping

The following diagrams bridge the gap between high-level system concepts and the specific Rust entities in the codebase.

### Analysis Pipeline Flow
This diagram maps the natural language "Analysis Pipeline" to the specific code entities involved in transforming a binary into traits.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Binary["Target Binary (PE/ELF/Mach-O)"]
        Disasm["Disassembly Stage"]
        Genetics["Genetic Extraction"]
        Lifting["IR Lifting"]
    end

    subgraph "Code Entity Space"
        Config["Configuration (src/config/config.rs)"]
        GraphObj["Graph (src/controlflow/graph.rs)"]
        InstObj["Instruction (src/controlflow/instruction.rs)"]
        ChromObj["Chromosome (src/genetics/chromosome.rs)"]
        LlvmLift["Lifter (src/lifters/llvm/lifter.rs)"]
    end

    Binary --> GraphObj
    GraphObj -- "Iterates" --> InstObj
    InstObj -- "Extract Pattern" --> ChromObj
    InstObj -- "Build Semantics" --> LlvmLift
    Config -- "Toggles Features" --> GraphObj
```
**Sources:** [src/controlflow/graph.rs:22-40](), [src/controlflow/instruction.rs:1-20](), [src/genetics/chromosome.rs:69-74](), [src/lifters/llvm/lifter.rs:47-57]().

### Symbolic Execution Architecture
This diagram maps the symbolic execution concepts to the internal execution state and solver interaction.

```mermaid
graph LR
    subgraph "Execution Model"
        Executor["SymbolicExecutor (src/symbolic/executor.rs)"]
        State["SymbolicCpuState (src/symbolic/state.rs)"]
    end

    subgraph "Semantics Layer"
        Semantics["Semantics (src/semantics/mod.rs)"]
        Terminator["SemanticTerminator (src/semantics/mod.rs)"]
    end

    Executor -- "evaluates" --> State
    Executor -- "interprets" --> Semantics
    Semantics -- "defines exit" --> Terminator
    State -- "check path" --> Solver["Z3 Solver (External)"]
```
**Sources:** [src/symbolic/executor.rs:7-10](), [src/semantics/mod.rs:1-20](), [src/symbolic/executor.rs:103-103]().

---

## Abbreviation Reference Table

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **CFG** | Control Flow Graph | Directed graph of basic blocks. | [src/controlflow/graph.rs:22-40]() |
| **IR** | Intermediate Representation | Platform-independent code. | [src/semantics/mod.rs:1-20]() |
| **JIT** | Just-In-Time | Dynamic compilation of lifted IR. | [src/lifters/llvm/lifter.rs:59-63]() |
| **MCP** | Model Context Protocol | Protocol for LLM tool integration. | [README.md:48-48]() |
| **TLSH** | Trend Micro Locality Sensitive Hash | Fuzzy hash for similarity. | [src/genetics/chromosome.rs:63-64]() |
| **ABI** | Application Binary Interface | Function calling conventions. | [src/lifters/backend.rs:4-4]() |

**Sources:** [src/controlflow/graph.rs:22-40](), [src/semantics/mod.rs:1-20](), [src/lifters/llvm/lifter.rs:59-63](), [README.md:48-48](), [src/genetics/chromosome.rs:63-64](), [src/lifters/backend.rs:4-4]().