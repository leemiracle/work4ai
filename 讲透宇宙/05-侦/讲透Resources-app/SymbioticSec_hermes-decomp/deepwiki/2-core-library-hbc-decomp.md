<!-- source: DeepWiki mcp.deepwiki.com · repo SymbioticSec/hermes-decomp · page 2 Core Library: hbc-decomp · fetched 2026-11-16 -->

# Core Library: hbc-decomp

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hbc-decomp-mcp/Cargo.toml](crates/hbc-decomp-mcp/Cargo.toml)
- [crates/hbc-decomp/Cargo.toml](crates/hbc-decomp/Cargo.toml)
- [crates/hbc-decomp/src/file/parser/buffer.rs](crates/hbc-decomp/src/file/parser/buffer.rs)
- [crates/hbc-decomp/src/file/parser/function.rs](crates/hbc-decomp/src/file/parser/function.rs)
- [crates/hbc-decomp/src/io.rs](crates/hbc-decomp/src/io.rs)
- [crates/hbc-decomp/src/lib.rs](crates/hbc-decomp/src/lib.rs)
- [docs/LIBRARY.md](docs/LIBRARY.md)

</details>



The `hbc-decomp` crate is the foundational library of the `hermes-decomp` workspace. It provides the technical machinery required to parse Hermes bytecode (`.hbc`), lift it into a high-level Intermediate Representation (IR), perform complex data-flow and structural analysis, and ultimately generate idiomatic JavaScript.

The library is designed for high performance and safety, utilizing a multi-phase pipeline that supports parallel processing via `rayon` [crates/hbc-decomp/src/lib.rs:37-52]().

## Architecture Overview

The decompilation process is organized into five distinct phases, orchestrated by the `PipelineContext` [crates/hbc-decomp/src/lib.rs:104-110]().

### Decompilation Pipeline Flow

```mermaid
graph TD
    subgraph "Phase 1: Parsing"
        A["BytecodeFile::new()"] --> B["parse_function_headers"]
        B --> C["BytecodeFormat (Opcode Tables)"]
    end

    subgraph "Phase 2: IR Generation"
        C --> D["IRBuilder"]
        D --> E["CFGBuilder"]
    end

    subgraph "Phase 3: Analysis"
        E --> F["ClosureContext Analysis"]
        F --> G["IPA (Inter-Procedural)"]
        G --> H["Structure Recovery"]
    end

    subgraph "Phase 4: Transformation"
        H --> I["SSA & Propagation"]
        I --> J["Pattern Recovery (JSX, Async)"]
    end

    subgraph "Phase 5: Codegen"
        J --> K["Codegen Engine"]
        K --> L["JavaScript Output"]
    end

    style A fill:none,stroke-dasharray: 5 5
    style L fill:none,stroke-dasharray: 5 5
```
**Sources:** [crates/hbc-decomp/src/lib.rs:7-16](), [docs/LIBRARY.md:40-47]()

---

## Major Subsystems

### 1. Bytecode Parsing and File Structure
This subsystem handles the binary deserialization of the `.hbc` format. It uses a `ByteReader` [crates/hbc-decomp/src/io.rs:3-6]() to navigate the file sections, including the string table, function headers, and instruction streams. It supports multiple header layouts, including `Legacy16` (pre-v97) and `Modern12` (v97+) [crates/hbc-decomp/src/file/parser/function.rs:28-88]().

For details, see [Bytecode Parsing and File Structure](#2.1).

### 2. IR Generation
The library lifts raw `Instruction` [crates/hbc-decomp/src/file/structure.rs]() objects into a Control Flow Graph (CFG) composed of `Statement` and `Expression` nodes [crates/hbc-decomp/src/lib.rs:81-84](). This phase abstracts away register-based bytecode into a format suitable for high-level analysis.

For details, see [IR Generation: Bytecode to Intermediate Representation](#2.2).

### 3. Analysis Passes
Once the IR is generated, the library performs several analysis passes to recover semantics lost during compilation:
*   **Closure Analysis:** Tracks environment slots and variable captures [crates/hbc-decomp/src/lib.rs:86-90]().
*   **IPA:** Resolves names and property access across function boundaries.
*   **Metro Detection:** Identifies React Native Metro bundle structures and module boundaries.

For details, see [Analysis Passes](#2.3).

### 4. Transformation Passes
The transformation engine consists of a multi-stage pipeline (26+ stages) that simplifies the IR. This includes SSA conversion, constant propagation, and the recovery of complex patterns like `async/await` and `JSX` [crates/hbc-decomp/src/lib.rs:92-96]().

For details, see [Transformation Passes](#2.4).

### 5. Decompilation Pipeline and Caching
The `PipelineContext` manages the execution of all phases. It includes a caching layer (`.hdcache`) that stores analyzed IR to speed up subsequent decompilation of large bundles [crates/hbc-decomp/src/lib.rs:104-110]().

For details, see [Decompilation Pipeline and Caching](#2.5).

---

## Public API Example

The library's primary entry point is the `Decompiler` struct.

```rust
use hbc_decomp::{Decompiler, DecompileOptionsV2};

let bytes = std::fs::read("app.hbc").unwrap();
let decompiler = Decompiler::new(&bytes).unwrap();

// Standard optimized decompilation
let options = DecompileOptionsV2::optimized();
let output = decompiler.decompile_function(0, &options).unwrap();
println!("{}", output);
```
**Sources:** [crates/hbc-decomp/src/lib.rs:23-32](), [docs/LIBRARY.md:12-28]()

---

## Write Path (Bytecode Modification)

Separate from the decompilation pipeline, the library provides a "Write Path" for modifying existing Hermes bundles without full recompilation. This includes:
*   **HASM:** A textual assembly format for Hermes instructions [crates/hbc-decomp/src/lib.rs:113-119]().
*   **Patching:** Utilities for replacing function bodies or modifying the string table [crates/hbc-decomp/src/lib.rs:116-117]().

For details, see [Write Path: Bytecode Modification](#3).

---

## Code Entity Mapping

| Logic Space | Code Entity (Struct/Enum/Module) | File Path |
| :--- | :--- | :--- |
| **Binary Reader** | `ByteReader` | [crates/hbc-decomp/src/io.rs]() |
| **HBC File Model** | `BytecodeFile` | [crates/hbc-decomp/src/file/structure.rs]() |
| **IR Representation** | `CFG`, `BasicBlock`, `Statement` | [crates/hbc-decomp/src/ir/mod.rs]() |
| **Transformation** | `propagate`, `simplify_expr` | [crates/hbc-decomp/src/transforms/mod.rs]() |
| **JavaScript Output** | `Codegen` | [crates/hbc-decomp/src/transforms/codegen.rs]() |
| **Orchestration** | `PipelineContext` | [crates/hbc-decomp/src/pipeline/context.rs]() |

**Sources:** [crates/hbc-decomp/src/lib.rs:54-126]()

---

