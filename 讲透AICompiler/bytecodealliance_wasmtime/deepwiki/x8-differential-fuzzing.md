<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasmtime · extra page Differential Fuzzing · fetched 2026-11-17 -->

# Differential Fuzzing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/codegen/meta/src/shared/instructions.rs](cranelift/codegen/meta/src/shared/instructions.rs)
- [cranelift/codegen/src/data_value.rs](cranelift/codegen/src/data_value.rs)
- [cranelift/codegen/src/ir/immediates.rs](cranelift/codegen/src/ir/immediates.rs)
- [cranelift/codegen/src/isa/s390x/lower.rs](cranelift/codegen/src/isa/s390x/lower.rs)
- [cranelift/filetests/filetests/runtests/alias.clif](cranelift/filetests/filetests/runtests/alias.clif)
- [cranelift/fuzzgen/Cargo.toml](cranelift/fuzzgen/Cargo.toml)
- [cranelift/fuzzgen/src/config.rs](cranelift/fuzzgen/src/config.rs)
- [cranelift/fuzzgen/src/function_generator.rs](cranelift/fuzzgen/src/function_generator.rs)
- [cranelift/fuzzgen/src/lib.rs](cranelift/fuzzgen/src/lib.rs)
- [cranelift/fuzzgen/src/print.rs](cranelift/fuzzgen/src/print.rs)
- [cranelift/interpreter/src/environment.rs](cranelift/interpreter/src/environment.rs)
- [cranelift/interpreter/src/frame.rs](cranelift/interpreter/src/frame.rs)
- [cranelift/interpreter/src/interpreter.rs](cranelift/interpreter/src/interpreter.rs)
- [cranelift/interpreter/src/lib.rs](cranelift/interpreter/src/lib.rs)
- [cranelift/interpreter/src/state.rs](cranelift/interpreter/src/state.rs)
- [cranelift/interpreter/src/step.rs](cranelift/interpreter/src/step.rs)
- [cranelift/interpreter/src/value.rs](cranelift/interpreter/src/value.rs)
- [crates/fuzzing/src/generators/module.rs](crates/fuzzing/src/generators/module.rs)
- [crates/fuzzing/src/generators/single_inst_module.rs](crates/fuzzing/src/generators/single_inst_module.rs)
- [crates/fuzzing/src/generators/value.rs](crates/fuzzing/src/generators/value.rs)
- [crates/fuzzing/src/oracles/diff_spec.rs](crates/fuzzing/src/oracles/diff_spec.rs)
- [crates/fuzzing/src/oracles/diff_v8.rs](crates/fuzzing/src/oracles/diff_v8.rs)
- [crates/fuzzing/src/oracles/diff_wasmi.rs](crates/fuzzing/src/oracles/diff_wasmi.rs)
- [crates/fuzzing/src/oracles/diff_wasmtime.rs](crates/fuzzing/src/oracles/diff_wasmtime.rs)
- [crates/fuzzing/src/oracles/engine.rs](crates/fuzzing/src/oracles/engine.rs)
- [crates/test-util/src/wasmtime_wast.rs](crates/test-util/src/wasmtime_wast.rs)
- [fuzz/build.rs](fuzz/build.rs)
- [fuzz/fuzz_targets/component_api.rs](fuzz/fuzz_targets/component_api.rs)
- [fuzz/fuzz_targets/cranelift-fuzzgen.rs](fuzz/fuzz_targets/cranelift-fuzzgen.rs)
- [fuzz/fuzz_targets/cranelift-icache.rs](fuzz/fuzz_targets/cranelift-icache.rs)
- [fuzz/fuzz_targets/differential.rs](fuzz/fuzz_targets/differential.rs)
- [tests/misc_testsuite/component-model/memory64.wast](tests/misc_testsuite/component-model/memory64.wast)

</details>



## Purpose and Scope

This document describes Wasmtime's differential fuzzing infrastructure, which validates correctness by executing WebAssembly modules across multiple engines and configurations and comparing their outputs. When engines disagree on the result of executing valid WebAssembly, this indicates a potential bug in one of the implementations.

For information about other fuzzing approaches (oracle-based fuzzing, compile fuzzing, etc.), see [5.1.1](). For general fuzzing infrastructure and integration with OSS-Fuzz, see [5.1]().

## Architecture Overview

Differential fuzzing in Wasmtime operates by executing the same WebAssembly module across multiple "differential engines" and comparing their outputs. Any disagreement indicates a bug in at least one of the engines. To ensure consistency, the configuration is often "legalized" to paper over known non-deterministic differences like NaN bit patterns or memory growth limits.

```mermaid
graph TB
    Input["Fuzzer Input<br/>(Arbitrary bytes)"]
    
    Input --> WasmGen["wasm-smith / single-inst<br/>Generate valid Wasm"]
    
    WasmGen --> Module["WebAssembly Module"]
    
    Module --> Engine1["Engine 1<br/>(e.g., Cranelift)"]
    Module --> Engine2["Engine 2<br/>(e.g., Winch)"]
    Module --> Engine3["Engine 3<br/>(e.g., Wasmi)"]
    Module --> Engine4["Engine 4<br/>(e.g., Spec Interpreter)"]
    
    Engine1 --> Exec1["Execute & Get Results"]
    Engine2 --> Exec2["Execute & Get Results"]
    Engine3 --> Exec3["Execute & Get Results"]
    Engine4 --> Exec4["Execute & Get Results"]
    
    Exec1 --> Compare["Compare All Results"]
    Exec2 --> Compare
    Exec3 --> Compare
    Exec4 --> Compare
    
    Compare --> Match{Results<br/>Match?}
    
    Match -->|Yes| Pass["Test Pass"]
    Match -->|No| Fail["Bug Found!<br/>Report Divergence"]
```

**Differential Fuzzing Pipeline**

Sources: [fuzz/fuzz_targets/differential.rs:57-121](), [cranelift/fuzzgen/src/config.rs:34-104]()

## Core Abstractions

The differential fuzzing system is built around two core traits that abstract over different WebAssembly engines: `DiffEngine` and `DiffInstance`.

```mermaid
classDiagram
    class DiffEngine {
        <<trait>>
        +name() str
        +instantiate(wasm: &[u8]) Result
        +assert_error_match(lhs: &Error, rhs: &Trap)
        +is_non_deterministic_error(err: &Error) bool
    }
    
    class DiffInstance {
        <<trait>>
        +name() str
        +evaluate(name: &str, args: &[DiffValue], results: &[DiffValueType]) Result
        +get_global(name: &str, ty: DiffValueType) Option
        +get_memory(name: &str, shared: bool) Option
    }
    
    class WasmtimeInstance {
        +store: Store~StoreLimits~
        +instance: Instance
    }
    
    class WasmiInstance {
        +store: wasmi::Store
        +instance: wasmi::Instance
    }
    
    DiffEngine <|.. WasmtimeEngine
    DiffEngine <|.. WasmiEngine
    DiffInstance <|.. WasmtimeInstance
    DiffInstance <|.. WasmiInstance
```

**Engine Abstraction Hierarchy**

Sources: [crates/fuzzing/src/oracles/engine.rs:1-50](), [crates/fuzzing/src/oracles/diff_wasmtime.rs:43-70](), [crates/fuzzing/src/oracles/diff_wasmi.rs:67-92]()

## Differential Testing Strategies

### Cross-Engine Testing

Cross-engine differential testing compares Wasmtime against entirely different WebAssembly engines. This catches implementation bugs specific to Wasmtime's runtime or compiler.

| Engine | Implementation | Purpose |
|--------|---------------|---------|
| `WasmtimeEngine` | Native Wasmtime (Cranelift) | Reference implementation |
| `WasmiEngine` | Wasmi interpreter | Pure Rust interpreter comparison |
| `V8Engine` | V8 JavaScript engine | Production engine comparison |
| `SpecEngine` | OCaml spec interpreter | Reference spec validation |

The fuzzer instantiates the same WebAssembly module in multiple engines and executes identical operations:

```mermaid
sequenceDiagram
    participant Fuzzer
    participant Engine_LHS
    participant Engine_RHS (Wasmtime)
    
    Fuzzer->>Engine_LHS: instantiate(wasm)
    Fuzzer->>Engine_RHS (Wasmtime): instantiate(wasm)
    
    loop For each Exported Function
        Fuzzer->>Engine_LHS: evaluate(func, args)
        Engine_LHS-->>Fuzzer: result_lhs
        
        Fuzzer->>Engine_RHS (Wasmtime): evaluate(func, args)
        Engine_RHS (Wasmtime)-->>Fuzzer: result_rhs
        
        Fuzzer->>Fuzzer: compare(result_lhs, result_rhs)
    end
```

**Cross-Engine Execution Flow**

Sources: [fuzz/fuzz_targets/differential.rs:123-141](), [fuzz/fuzz_targets/differential.rs:144-180](), [crates/fuzzing/src/oracles/diff_wasmi.rs:1-41]()

### Cross-Configuration Testing

Cross-configuration differential testing compares different Wasmtime configurations against each other. This is particularly useful for finding optimizer bugs where different optimization levels or backends produce different results.

The `WasmtimeEngine` supports multiple configurations controlled by `CompilerStrategy`:

| Strategy | Backend | Optimization | Use Case |
|----------|---------|-------------|----------|
| `CraneliftNative` | Cranelift | Standard | Default compiler |
| `Winch` | Winch | Baseline | Fast baseline compiler |
| `CraneliftPulley` | Pulley | Interpreter | Portable interpreter |

The fuzzer can compare any combination of these configurations by creating two `WasmtimeEngine` instances with different settings.

Sources: [crates/fuzzing/src/oracles/diff_wasmtime.rs:44-50](), [cranelift/fuzzgen/src/config.rs:74-97]()

## Engine Implementations

### WasmtimeInstance

`WasmtimeInstance` wraps Wasmtime's native execution environment and implements the `DiffInstance` trait. It is located at [crates/fuzzing/src/oracles/diff_wasmtime.rs]().

Key components:
- `store: Store<StoreLimits>`: The Wasmtime store with resource limits [crates/fuzzing/src/oracles/diff_wasmtime.rs:77]().
- `instance: Instance`: The instantiated WebAssembly module [crates/fuzzing/src/oracles/diff_wasmtime.rs:78]().

The implementation handles:
- Export invocation via `get_func()` and `call()` [crates/fuzzing/src/oracles/diff_wasmtime.rs:165-171]().
- Global variable access via `get_global()` [crates/fuzzing/src/oracles/diff_wasmtime.rs:177-185]().
- Linear memory inspection via `get_memory()` [crates/fuzzing/src/oracles/diff_wasmtime.rs:187-201]().

### WasmiInstance

`WasmiInstance` wraps the Wasmi WebAssembly interpreter. Located at [crates/fuzzing/src/oracles/diff_wasmi.rs]().

Wasmi is a pure Rust interpreter that prioritizes correctness and simplicity. The implementation translates between Wasmtime and Wasmi types using `From` and `Into` traits for `DiffValue` [crates/fuzzing/src/oracles/diff_wasmi.rs:168-187]().

### SpecInstance

`SpecInstance` wraps the official WebAssembly specification interpreter. This is the reference implementation written in OCaml, interfaced through the `wasm-spec-interpreter` crate.

The spec interpreter is the authoritative source of WebAssembly semantics. The OCaml runtime must be initialized before use, typically via `engine::setup_engine_runtimes()` [fuzz/fuzz_targets/differential.rs:32-35]().

Sources: [crates/fuzzing/src/oracles/diff_spec.rs]()

## Value Comparison System

Differential fuzzing requires comparing values returned from different engines. The `DiffValue` enum provides a normalized representation:

| Type | Representation |
|------|----------------|
| `I32` | `i32` |
| `I64` | `i64` |
| `F32` | `u32` (raw bits) |
| `F64` | `u64` (raw bits) |
| `V128` | `u128` |
| `FuncRef` | `bool` (is_null) |
| `ExternRef` | `bool` (is_null) |

Floating-point values require special handling because NaN values can have different bit representations. Wasmtime differential fuzzing typically enables `canonicalize_nans` to paper over these differences [cranelift/fuzzgen/src/config.rs:71]().

Sources: [crates/fuzzing/src/generators/value.rs](), [cranelift/fuzzgen/src/config.rs:69-71](), [crates/fuzzing/src/oracles/diff_wasmi.rs:168-187]()

## Fuzzing Targets

### differential Target

The primary differential fuzzing target is located at [fuzz/fuzz_targets/differential.rs](). It performs the following:

1.  **Setup**: Initializes engine runtimes and environment-specified allowed engines/modules [fuzz/fuzz_targets/differential.rs:32-50]().
2.  **Generation**: Generates a `Config` and uses it to create a Wasm module via `wasm-smith` or a `SingleInstModule` [fuzz/fuzz_targets/differential.rs:67-119]().
3.  **Execution**: Instantiates the module in a chosen "LHS" engine and a Wasmtime "RHS" engine [fuzz/fuzz_targets/differential.rs:124-131]().
4.  **Comparison**: Invokes each exported function with random arguments and compares results [fuzz/fuzz_targets/differential.rs:144-180]().

### cranelift-fuzzgen Target

This target validates the Cranelift compiler by comparing its output against the Cranelift IR interpreter. It is located at [fuzz/fuzz_targets/cranelift-fuzzgen.rs]().

```mermaid
graph LR
    Fgen["FuzzGen<br/>(cranelift-fuzzgen)"] --> IR["Cranelift IR Function"]
    IR --> Interp["Cranelift Interpreter"]
    IR --> Native["Native Backend<br/>(Compiled via Cranelift)"]
    
    Interp --> R1["Result A"]
    Native --> R2["Result B"]
    
    R1 --> Cmp["Compare"]
    R2 --> Cmp
```

**Cranelift Fuzzgen Differential Flow**

Sources: [fuzz/fuzz_targets/cranelift-fuzzgen.rs:150-164](), [cranelift/fuzzgen/src/lib.rs:150-171]()

## Cranelift IR Fuzzing (`FuzzGen`)

The `FuzzGen` struct in `cranelift-fuzzgen` generates random Cranelift IR functions.

```mermaid
graph TD
    A[FuzzGen::generate_func] --> B{Generate Signature}
    B --> C{FunctionGenerator::generate}
    C --> D[FunctionBuilder: Insert Opcodes]
    D --> E[Run Passes: NaN Canonicalization]
    E --> F[Run Passes: Int Div/Rem Trap Avoidance]
    E --> G[Run Passes: Fcvt Trap Avoidance]
    F --> H[Return Modified Function]
    G --> H

    subgraph FunctionGenerator
        CraneliftArbitrary[Arbitrary Trait for Cranelift Types]
        FunctionGenerator[FunctionGenerator::new]
        FunctionGenerator --> CraneliftArbitrary
        FunctionGenerator --> FunctionBuilder[cranelift_frontend::FunctionBuilder]
        FunctionBuilder --> insert_opcode[insert_opcode]
        FunctionBuilder --> insert_call[insert_call]
        FunctionBuilder --> insert_cmp[insert_cmp]
        FunctionBuilder --> insert_const[insert_const]
        FunctionBuilder --> insert_bitcast[insert_bitcast]
    end
```

**Cranelift IR Function Generation Flow**

-   **Signature Generation**: Randomly chooses parameter and return types using `FuzzGen::generate_signature` [cranelift/fuzzgen/src/lib.rs:59-68]().
-   **Function Generation**: Uses `FunctionGenerator::new` to create a `FunctionGenerator` instance, which then populates the function using `FunctionBuilder` to insert various opcodes like `insert_opcode`, `insert_call`, `insert_cmp`, `insert_const`, and `insert_bitcast` [cranelift/fuzzgen/src/lib.rs:159-168](), [cranelift/fuzzgen/src/function_generator.rs:30-72](), [cranelift/fuzzgen/src/function_generator.rs:75-112](), [cranelift/fuzzgen/src/function_generator.rs:126-179](), [cranelift/fuzzgen/src/function_generator.rs:181-192](), [cranelift/fuzzgen/src/function_generator.rs:194-201]().
-   **Trap Avoidance**: Runs passes like `do_int_divz_pass` and `do_fcvt_trap_pass` to prevent spurious traps that would hinder differential comparison [cranelift/fuzzgen/src/lib.rs:139-147]().
-   **NaN Canonicalization**: Manually runs a NaN canonicalization pass on the IR via `ctx.canonicalize_nans` [cranelift/fuzzgen/src/lib.rs:136-137]().

The Cranelift interpreter, defined in `cranelift-interpreter`, executes these generated IR functions. The core logic resides in `interpreter::step` [cranelift/interpreter/src/step.rs:62-66](), which processes individual Cranelift instructions. It uses `DataValueExt` for value manipulation [cranelift/interpreter/src/value.rs:1-10](), and manages execution flow through `ControlFlow` [cranelift/interpreter/src/interpreter.rs:104-149]().

Sources: [cranelift/fuzzgen/src/lib.rs:52-57](), [cranelift/fuzzgen/src/function_generator.rs:159-168](), [cranelift/interpreter/src/step.rs:62-66](), [cranelift/interpreter/src/value.rs:1-10](), [cranelift/interpreter/src/interpreter.rs:104-149]()

## Timeout and Resource Management

Differential fuzzing uses fuel and store limits to ensure termination and prevent resource exhaustion.

-   **Fuel**: Generated modules often include `ensure_termination(default_fuel)` which adds a global fuel counter to the Wasm [crates/fuzzing/src/generators/module.rs:133-135](). The Cranelift interpreter also supports a `fuel` mechanism to limit instruction execution [cranelift/interpreter/src/interpreter.rs:36-40](), which is consumed by `Interpreter::consume_fuel` [cranelift/interpreter/src/interpreter.rs:154-165]().
-   **Memory Limits**: `Config::set_differential_config` restricts memory and table sizes to ensure consistency across engines (e.g., max 10 pages) [cranelift/fuzzgen/src/config.rs:49-51]().

Sources: [cranelift/fuzzgen/src/config.rs:34-104](), [crates/fuzzing/src/oracles/diff_wasmtime.rs:83-88](), [crates/fuzzing/src/generators/module.rs:133-135](), [cranelift/interpreter/src/interpreter.rs:36-40](), [cranelift/interpreter/src/interpreter.rs:154-165]()

---

