<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasm-tools · page 4 Testing and Fuzzing Tools · fetched 2026-11-16 -->

# Testing and Fuzzing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/fuzz-stats/Cargo.toml](crates/fuzz-stats/Cargo.toml)
- [crates/fuzz-stats/src/dummy.rs](crates/fuzz-stats/src/dummy.rs)
- [crates/wasm-encoder/src/reencode.rs](crates/wasm-encoder/src/reencode.rs)
- [crates/wasm-mutate-stats/Cargo.toml](crates/wasm-mutate-stats/Cargo.toml)
- [crates/wasm-mutate/src/info.rs](crates/wasm-mutate/src/info.rs)
- [crates/wasm-mutate/src/lib.rs](crates/wasm-mutate/src/lib.rs)
- [crates/wasm-mutate/src/mutators.rs](crates/wasm-mutate/src/mutators.rs)
- [crates/wasm-mutate/src/mutators/add_function.rs](crates/wasm-mutate/src/mutators/add_function.rs)
- [crates/wasm-mutate/src/mutators/codemotion.rs](crates/wasm-mutate/src/mutators/codemotion.rs)
- [crates/wasm-mutate/src/mutators/custom.rs](crates/wasm-mutate/src/mutators/custom.rs)
- [crates/wasm-mutate/src/mutators/function_body_unreachable.rs](crates/wasm-mutate/src/mutators/function_body_unreachable.rs)
- [crates/wasm-mutate/src/mutators/modify_const_exprs.rs](crates/wasm-mutate/src/mutators/modify_const_exprs.rs)
- [crates/wasm-mutate/src/mutators/modify_data.rs](crates/wasm-mutate/src/mutators/modify_data.rs)
- [crates/wasm-mutate/src/mutators/remove_export.rs](crates/wasm-mutate/src/mutators/remove_export.rs)
- [crates/wasm-mutate/src/mutators/remove_item.rs](crates/wasm-mutate/src/mutators/remove_item.rs)
- [crates/wasm-mutate/src/mutators/remove_section.rs](crates/wasm-mutate/src/mutators/remove_section.rs)
- [crates/wasm-mutate/src/mutators/rename_export.rs](crates/wasm-mutate/src/mutators/rename_export.rs)
- [crates/wasm-mutate/src/mutators/snip_function.rs](crates/wasm-mutate/src/mutators/snip_function.rs)
- [crates/wasm-mutate/src/mutators/start.rs](crates/wasm-mutate/src/mutators/start.rs)
- [crates/wasm-mutate/tests/tests.rs](crates/wasm-mutate/tests/tests.rs)
- [crates/wasm-smith/src/config.rs](crates/wasm-smith/src/config.rs)
- [crates/wasm-smith/src/core.rs](crates/wasm-smith/src/core.rs)
- [crates/wasm-smith/src/core/code_builder.rs](crates/wasm-smith/src/core/code_builder.rs)
- [crates/wasm-smith/src/core/encode.rs](crates/wasm-smith/src/core/encode.rs)
- [crates/wasm-smith/src/core/terminate.rs](crates/wasm-smith/src/core/terminate.rs)
- [crates/wasm-smith/src/lib.rs](crates/wasm-smith/src/lib.rs)
- [crates/wasm-smith/tests/core.rs](crates/wasm-smith/tests/core.rs)
- [fuzz/Cargo.toml](fuzz/Cargo.toml)
- [fuzz/src/lib.rs](fuzz/src/lib.rs)

</details>



This document provides an overview of the testing ecosystem in wasm-tools, which includes tools for generating, mutating, and reducing WebAssembly test cases. These tools are designed to work together for comprehensive fuzzing and test case minimization workflows.

## Overview

The testing ecosystem consists of three complementary tools:

1. **wasm-smith**: Generates arbitrary valid WebAssembly modules and components from random input
2. **wasm-mutate**: Applies transformations to existing WebAssembly modules  
3. **wasm-shrink**: Reduces failing test cases to minimal reproductions

These tools integrate seamlessly with fuzzing frameworks like `cargo-fuzz` and `libFuzzer`, using the `arbitrary` crate for deterministic pseudo-random generation from byte streams.
</thinking>

## Tool Relationships

```mermaid
graph TB
    FuzzerInput["Fuzzer Input<br/>(random bytes)"]
    WasmSmith["wasm-smith<br/>Generate Module"]
    ValidModule["Valid WebAssembly<br/>Module"]
    TestTarget["Test Target<br/>(validator, runtime, etc)"]
    
    FailingCase["Failing Test Case"]
    WasmMutate["wasm-mutate<br/>Apply Mutations"]
    WasmShrink["wasm-shrink<br/>Minimize Test Case"]
    MinimalCase["Minimal Failing<br/>Test Case"]
    
    FuzzerInput --> WasmSmith
    WasmSmith --> ValidModule
    ValidModule --> TestTarget
    
    ValidModule --> WasmMutate
    WasmMutate --> ValidModule
    
    TestTarget --> FailingCase
    FailingCase --> WasmShrink
    WasmShrink --> WasmMutate
    WasmShrink --> MinimalCase
```

Sources: [crates/wasm-smith/src/lib.rs:1-203](), [crates/wasm-mutate/src/lib.rs:1-335]()

## wasm-smith: Module Generation

The `wasm-smith` crate generates arbitrary valid WebAssembly modules from unstructured byte input, making it ideal for fuzzing. It implements the `arbitrary::Arbitrary` trait, allowing fuzzers to provide random bytes that are transformed into valid modules.

**Key Components:**
- `Module`: Main generator struct implementing `Arbitrary`
- `Config`: Configures module shape, size limits, and enabled features
- `Component`: Generator for WebAssembly components

**Basic Usage:**

```rust
use wasm_smith::{Module, Config};
use arbitrary::Unstructured;

// Generate with default configuration
let module = Module::arbitrary(&mut unstructured)?;
let wasm_bytes = module.to_bytes();

// Generate with custom configuration
let mut config = Config::default();
config.max_functions = 10;
config.simd_enabled = false;
let module = Module::new(config, &mut unstructured)?;
```

The generator ensures all produced modules are valid according to the WebAssembly specification and the configured feature set. It maintains type correctness, control flow validity, and proper stack discipline during instruction generation.

For detailed information on generation algorithms, see [Module Generation (wasm-smith)](#4.1).

Sources: [crates/wasm-smith/src/lib.rs:1-203](), [crates/wasm-smith/src/core.rs:160-214](), [crates/wasm-smith/tests/core.rs:9-23]()

## wasm-mutate: Module Mutation

The `wasm-mutate` crate applies transformations to existing WebAssembly modules. Unlike generation from scratch, mutation preserves most of the module structure while making targeted changes.

**Key Components:**
- `WasmMutate`: Orchestrates mutation with seed, fuel, and configuration
- `Mutator` trait: Interface for individual mutation strategies
- `ModuleInfo`: Parsed module representation for analysis

**Mutation Strategies:**

| Mutator Type | Description | Example |
|--------------|-------------|---------|
| Structural | Add/remove module items | `RemoveItemMutator`, `AddFunctionMutator` |
| Code Motion | Semantics-preserving transformations | `CodemotionMutator`, `IfComplementMutator` |
| Peephole | Instruction-level optimizations | `PeepholeMutator` (uses e-graphs) |
| Data | Modify data segments | `ModifyDataMutator` |
| Custom | Mutate custom sections | `CustomSectionMutator` |

**Basic Usage:**

```rust
use wasm_mutate::WasmMutate;

let mut mutator = WasmMutate::default();
mutator.seed(42)
    .preserve_semantics(false)
    .fuel(1000);

for mutated in mutator.run(&input_wasm)? {
    let mutated_wasm = mutated?;
    // Test with mutated_wasm
}
```

For complete mutation details, see [Module Mutation (wasm-mutate)](#4.2).

Sources: [crates/wasm-mutate/src/lib.rs:1-335](), [crates/wasm-mutate/src/mutators.rs:1-182](), [crates/wasm-mutate/src/info.rs:1-418]()

## wasm-shrink: Test Case Reduction

`wasm-shrink` reduces failing test cases to minimal reproductions. It iteratively applies mutations while checking that a predicate (typically "does this still trigger the bug?") remains true.

**Operation:**
1. Start with a failing test case
2. Apply mutations via `wasm-mutate` (typically reductive)
3. Test if the mutated module still fails (predicate check)
4. If yes, keep the mutation and continue; if no, try another mutation
5. Repeat until no further reduction is possible

**Integration with wasm-mutate:**

```mermaid
graph LR
    Input["Failing Test Case<br/>(large module)"]
    WasmShrink["wasm-shrink"]
    Mutate["wasm-mutate<br/>(reduce=true)"]
    Predicate["Test Predicate<br/>(still fails?)"]
    Output["Minimal Test Case"]
    
    Input --> WasmShrink
    WasmShrink --> Mutate
    Mutate --> Predicate
    Predicate -- "Yes" --> WasmShrink
    Predicate -- "No" --> Mutate
    WasmShrink --> Output
```

This tool is invaluable for debugging, as it transforms complex failing cases into simple, understandable examples that isolate the root cause.

Sources: [crates/wasm-mutate/src/lib.rs:108-171](), [crates/wasm-mutate/src/mutators/remove_item.rs:1-56]()

## Configuration System

All tools share a common configuration approach through the `Config` struct, which controls:

**Feature Flags:**
```rust
config.gc_enabled = true;
config.simd_enabled = true;
config.memory64_enabled = true;
config.threads_enabled = true;
```

**Size Limits:**
```rust
config.max_functions = 100;
config.max_types = 100;
config.max_instructions = 100;
config.max_memories = 1;
```

**Generation Behavior:**
```rust
config.disallow_traps = true;        // No trapping instructions
config.canonicalize_nans = true;     // Deterministic NaN behavior
config.export_everything = true;     // Export all items
```

**Swarm Testing:**

The configuration supports "swarm testing" where parameters are randomly selected to explore diverse module shapes:

```rust
let config = Config::arbitrary(&mut unstructured)?;
let module = Module::new(config, &mut unstructured)?;
```

Sources: [crates/wasm-smith/src/config.rs:1-320](), [crates/wasm-smith/tests/core.rs:43-58]()

## Configuration System

The `Config` struct provides fine-grained control over generation behavior through feature flags, size limits, and probability distributions:

| Configuration Category | Key Parameters | Purpose |
|----------------------|----------------|---------|
| **WebAssembly Features** | `gc_enabled`, `simd_enabled`, `memory64_enabled` | Control proposal support |
| **Size Limits** | `max_functions`, `max_types`, `max_instructions` | Bound module complexity |
| **Generation Behavior** | `disallow_traps`, `canonicalize_nans` | Control semantic properties |
| **Instruction Control** | `allowed_instructions`, `memory_offset_choices` | Fine-tune instruction generation |

The configuration supports both default settings and "swarm testing" via `Config::arbitrary()`, which randomly selects configuration parameters to explore diverse module shapes.

Sources: [crates/wasm-smith/src/config.rs:243-656]()

## Fuzzing Integration

The testing infrastructure integrates seamlessly with fuzzing tools through standardized harnesses and helper functions:

### Fuzz Target Structure

```mermaid
graph TD
    subgraph "Fuzz Target Implementation"
        FuzzTarget["fuzz_target!()"]
        GenerateValid["generate_valid_module()"]
        ConfigArbitrary["Config::arbitrary()"]
        ModuleNew["Module::new()"]
        ToBytes["module.to_bytes()"]
        TestSystem["Test Target System"]
    end
    
    subgraph "Quality Assurance"
        Validator["wasmparser::Validator"]
        LogWasm["log_wasm()"]
        DebugOutput["Debug Files"]
    end
    
    FuzzTarget --> GenerateValid
    GenerateValid --> ConfigArbitrary
    ConfigArbitrary --> ModuleNew
    ModuleNew --> ToBytes
    ToBytes --> Validator
    ToBytes --> TestSystem
    ToBytes --> LogWasm
    LogWasm --> DebugOutput
```

**Standard Fuzz Helpers:**
- `generate_valid_module()`: Creates module with arbitrary configuration
- `generate_valid_component()`: Creates component with arbitrary configuration  
- `validator_for_config()`: Creates appropriate validator for configuration
- `log_wasm()`: Debug output for failing test cases

For complete CI and fuzzing infrastructure, see [CI and Fuzzing Infrastructure](#4.4).

Sources: [fuzz/src/lib.rs:18-107](), [crates/wasm-smith/tests/core.rs:9-23]()

## Testing Validation and Quality

The system ensures generated modules are valid through multiple validation layers:

1. **Generation-time Validation**: Generators maintain WebAssembly invariants during construction
2. **Post-generation Validation**: All generated modules pass `wasmparser::Validator`
3. **Roundtrip Testing**: Modules can be parsed, printed, and re-parsed without corruption
4. **Feature Compatibility**: Generated modules respect configured WebAssembly feature sets

The testing suite includes comprehensive smoke tests, feature-specific validation, and edge case coverage to ensure the generators produce valid, diverse WebAssembly modules suitable for testing downstream tools.

Sources: [crates/wasm-smith/tests/core.rs:60-207](), [crates/wasm-mutate/src/lib.rs:322-340]()

---

