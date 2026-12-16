<!-- source: DeepWiki mcp.deepwiki.com · repo SymbioticSec/hermes-decomp · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.toml](Cargo.toml)
- [crates/hbc-decomp-cli/src/commands/decompile_cmd.rs](crates/hbc-decomp-cli/src/commands/decompile_cmd.rs)
- [crates/hbc-decomp-cli/src/commands/write_cmd.rs](crates/hbc-decomp-cli/src/commands/write_cmd.rs)
- [crates/hbc-decomp-cli/src/tui/app.rs](crates/hbc-decomp-cli/src/tui/app.rs)
- [crates/hbc-decomp-cli/src/tui/ui.rs](crates/hbc-decomp-cli/src/tui/ui.rs)
- [crates/hbc-decomp/build.rs](crates/hbc-decomp/build.rs)
- [crates/hbc-decomp/resources/bytecode/Bytecode98.json](crates/hbc-decomp/resources/bytecode/Bytecode98.json)
- [crates/hbc-decomp/src/analysis/closure/context.rs](crates/hbc-decomp/src/analysis/closure/context.rs)
- [crates/hbc-decomp/src/analysis/closure/info.rs](crates/hbc-decomp/src/analysis/closure/info.rs)
- [crates/hbc-decomp/src/analysis/ipa/mod.rs](crates/hbc-decomp/src/analysis/ipa/mod.rs)
- [crates/hbc-decomp/src/ir/builder/dispatch.rs](crates/hbc-decomp/src/ir/builder/dispatch.rs)
- [crates/hbc-decomp/src/ir/builder/ir_builder.rs](crates/hbc-decomp/src/ir/builder/ir_builder.rs)
- [crates/hbc-decomp/src/ir/builder/mod.rs](crates/hbc-decomp/src/ir/builder/mod.rs)
- [crates/hbc-decomp/src/ir/builder/opcodes_flow.rs](crates/hbc-decomp/src/ir/builder/opcodes_flow.rs)
- [crates/hbc-decomp/src/ir/builder/opcodes_prop.rs](crates/hbc-decomp/src/ir/builder/opcodes_prop.rs)
- [crates/hbc-decomp/src/ir/expr/display.rs](crates/hbc-decomp/src/ir/expr/display.rs)
- [crates/hbc-decomp/src/pipeline/batch.rs](crates/hbc-decomp/src/pipeline/batch.rs)
- [crates/hbc-decomp/src/pipeline/cache.rs](crates/hbc-decomp/src/pipeline/cache.rs)
- [crates/hbc-decomp/src/pipeline/context/mod.rs](crates/hbc-decomp/src/pipeline/context/mod.rs)
- [crates/hbc-decomp/src/pipeline/context/rendering.rs](crates/hbc-decomp/src/pipeline/context/rendering.rs)
- [crates/hbc-decomp/src/pipeline/mod.rs](crates/hbc-decomp/src/pipeline/mod.rs)
- [crates/hbc-decomp/src/secrets.rs](crates/hbc-decomp/src/secrets.rs)
- [crates/hbc-decomp/src/transforms/codegen/esm_gen.rs](crates/hbc-decomp/src/transforms/codegen/esm_gen.rs)
- [crates/hbc-decomp/src/transforms/codegen/expr_gen.rs](crates/hbc-decomp/src/transforms/codegen/expr_gen.rs)
- [crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs](crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs)
- [crates/hbc-decomp/src/transforms/objects.rs](crates/hbc-decomp/src/transforms/objects.rs)
- [crates/hbc-decomp/src/transforms/propagate.rs](crates/hbc-decomp/src/transforms/propagate.rs)

</details>



This page provides definitions for codebase-specific terms, domain concepts, and architectural components used throughout the `hermes-decomp` project.

## Core Architectural Concepts

### PipelineContext
The central data structure that orchestrates the whole-program analysis. It is constructed once per bytecode file and holds the results of all analysis phases (IR, Metro registry, Closure context, etc.). Building the `PipelineContext` is computationally expensive but allows for near-instantaneous code generation of individual functions thereafter [crates/hbc-decomp/src/pipeline/context/mod.rs:24-39]().

### .hdcache
An on-disk caching mechanism used to store the serialized `PipelineContext`. It uses a cryptographic hash of the input bytecode and a **Build Fingerprint** to ensure cache validity. If the decompiler binary is rebuilt, the cache is automatically invalidated to prevent stale analysis results [crates/hbc-decomp/src/pipeline/cache.rs:1-14]().

### Build Fingerprint
A 64-bit FNV-1a hash computed at compile-time by `build.rs`. It covers the crate version, every `.rs` source file, and all embedded JSON resources (opcodes and builtins). This ensures that any change to the decompiler's logic results in a new fingerprint, forcing a cache miss [crates/hbc-decomp/build.rs:121-140]().

### IR (Intermediate Representation)
The decompiler lifts raw Hermes bytecode into a high-level IR consisting of `Statement` and `Expression` nodes. Unlike the original bytecode, which is register-based and flat, the IR supports nested expressions and structured control flow [crates/hbc-decomp/src/pipeline/mod.rs:77-87]().

---

## Analysis & Transformation Terms

### Closure Context (`ClosureContext`)
A global map tracking parent-child relationships between functions and the state of environment slots. It is used to resolve variable names for captured variables (closures) across function boundaries [crates/hbc-decomp/src/analysis/closure/context.rs:42-51]().

### Metro Registry (`MetroRegistry`)
A specialized analysis subsystem that detects React Native / Metro bundler structures. It identifies the "Module Factory" functions and maps them to their original module IDs and file paths by analyzing the global initialization logic [crates/hbc-decomp/src/pipeline/context/mod.rs:138-155]().

### IPA (Inter-Procedural Analysis)
An analysis phase that operates across function boundaries. It is primarily used to recover parameter names by looking at call sites and to resolve property names that are passed through variables [crates/hbc-decomp/src/pipeline/context/mod.rs:82-87]().

### SSA (Static Single Assignment)
A transformation pass where every register is assigned exactly once. In `hermes-decomp`, this is used to disambiguate register reuse by the Hermes compiler, allowing the decompiler to give distinct names to the same register when it holds different logical variables [crates/hbc-decomp/src/transforms/propagate.rs:60-66]().

### Global Invariant Copies
Registers that are defined exactly once as a constant, parameter, or global object (like `globalThis`). The `propagate` pass substitutes these everywhere to simplify the IR [crates/hbc-decomp/src/transforms/propagate.rs:22-28]().

---

## Domain Concepts (Hermes/JS)

### Environment Slot
A memory location in a Hermes `Environment` object used to store variables captured by nested functions. Hermes reuses these slots aggressively, and the decompiler must track their lifecycle to avoid misnaming [crates/hbc-decomp/src/analysis/closure/info.rs:41-50]().

### Generator State Machine (v98)
In Hermes bytecode version 97 and later, dedicated generator opcodes were removed. Generators are now implemented as a state machine using a `switch` over environment slots. The `reconstruct_generator_v98` pass identifies this pattern to rebuild idiomatic `yield` statements [crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs:1-33]().

### Worklet
A specialized JavaScript function used in libraries like `react-native-reanimated`. The decompiler can sometimes recover the original source code for these if it was embedded in the bundle's string table as part of `__initData` [crates/hbc-decomp/src/pipeline/context/rendering.rs:81-92]().

---

## Data Flow: Natural Language to Code Entity

The following diagram maps high-level user actions to the internal code entities that handle them.

**System Entry Point Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCmd["'decompile --file bundle.hbc'"]
        UserTUI["'Open TUI and search function'"]
    end

    subgraph "Code Entity Space"
        CLI["hbc-decomp-cli::commands::decompile_cmd"]
        TUI["hbc-decomp-cli::tui::app::App"]
        PCtx["hbc-decomp::pipeline::context::PipelineContext"]
        Cache["hbc-decomp::pipeline::cache::PipelineContext::build_cached"]
        IRGen["hbc-decomp::pipeline::ir_gen::generate_ir"]
    end

    UserCmd --> CLI
    UserTUI --> TUI
    CLI --> Cache
    TUI --> Cache
    Cache --> PCtx
    PCtx --> IRGen
```
*Sources: [crates/hbc-decomp-cli/src/tui/app.rs:18-36](), [crates/hbc-decomp/src/pipeline/cache.rs:110-116](), [crates/hbc-decomp/src/pipeline/context/mod.rs:48-62]()*

**Decompilation Pipeline Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        P1["Phase 1: Structure Discovery"]
        P2["Phase 2: Dataflow Analysis"]
        P3["Phase 3: JS Reconstruction"]
    end

    subgraph "Code Entity Space"
        C1["ClosureContext::add_child"]
        C2["transforms::propagate::propagate"]
        C3["transforms::generator::state_machine_v98"]
        C4["transforms::Codegen::generate_statements"]
    end

    P1 --> C1
    P2 --> C2
    P3 --> C3
    P3 --> C4
```
*Sources: [crates/hbc-decomp/src/pipeline/context/mod.rs:64-94](), [crates/hbc-decomp/src/transforms/propagate.rs:15-28](), [crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs:37-39]()*

---

## Summary Table of Key Types

| Type | File | Description |
| :--- | :--- | :--- |
| `PipelineContext` | `crates/hbc-decomp/src/pipeline/context/mod.rs` | The master container for all program analysis results. |
| `BytecodeFile` | `crates/hbc-decomp/src/file/mod.rs` | The parsed representation of the raw `.hbc` file. |
| `ClosureInfo` | `crates/hbc-decomp/src/analysis/closure/info.rs` | Per-function tracking of environment slots and captures. |
| `Statement` | `crates/hbc-decomp/src/ir/mod.rs` | The fundamental unit of the lifted IR (e.g., `If`, `While`, `Assign`). |
| `Codegen` | `crates/hbc-decomp/src/transforms/codegen/mod.rs` | The engine that converts IR back into JavaScript text. |
| `App` | `crates/hbc-decomp-cli/src/tui/app.rs` | The state machine for the interactive Terminal UI. |

*Sources: [crates/hbc-decomp/src/pipeline/context/mod.rs:24-39](), [crates/hbc-decomp/src/analysis/closure/info.rs:24-26](), [crates/hbc-decomp-cli/src/tui/app.rs:82-200]()*