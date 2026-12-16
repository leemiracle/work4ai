<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasmtime · extra page Test Oracles and Generators · fetched 2026-11-17 -->

# Test Oracles and Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benches/compile_time_builtins.rs](benches/compile_time_builtins.rs)
- [crates/c-api/include/wasmtime/component.h](crates/c-api/include/wasmtime/component.h)
- [crates/c-api/include/wasmtime/component.hh](crates/c-api/include/wasmtime/component.hh)
- [crates/c-api/include/wasmtime/component/component.h](crates/c-api/include/wasmtime/component/component.h)
- [crates/c-api/include/wasmtime/component/func.h](crates/c-api/include/wasmtime/component/func.h)
- [crates/c-api/include/wasmtime/component/instance.h](crates/c-api/include/wasmtime/component/instance.h)
- [crates/c-api/include/wasmtime/component/linker.h](crates/c-api/include/wasmtime/component/linker.h)
- [crates/c-api/include/wasmtime/component/linker.hh](crates/c-api/include/wasmtime/component/linker.hh)
- [crates/c-api/include/wasmtime/component/val.h](crates/c-api/include/wasmtime/component/val.h)
- [crates/c-api/include/wasmtime/component/val.hh](crates/c-api/include/wasmtime/component/val.hh)
- [crates/c-api/src/component/component.rs](crates/c-api/src/component/component.rs)
- [crates/c-api/src/component/func.rs](crates/c-api/src/component/func.rs)
- [crates/c-api/src/component/linker.rs](crates/c-api/src/component/linker.rs)
- [crates/c-api/src/component/mod.rs](crates/c-api/src/component/mod.rs)
- [crates/c-api/src/component/types/val.rs](crates/c-api/src/component/types/val.rs)
- [crates/c-api/src/component/val.rs](crates/c-api/src/component/val.rs)
- [crates/c-api/src/vec.rs](crates/c-api/src/vec.rs)
- [crates/c-api/tests/component/call_func.cc](crates/c-api/tests/component/call_func.cc)
- [crates/c-api/tests/component/define_module.cc](crates/c-api/tests/component/define_module.cc)
- [crates/c-api/tests/component/instantiate.cc](crates/c-api/tests/component/instantiate.cc)
- [crates/c-api/tests/component/linker.cc](crates/c-api/tests/component/linker.cc)
- [crates/c-api/tests/component/lookup_func.cc](crates/c-api/tests/component/lookup_func.cc)
- [crates/c-api/tests/component/utils.h](crates/c-api/tests/component/utils.h)
- [crates/c-api/tests/component/values.cc](crates/c-api/tests/component/values.cc)
- [crates/c-api/tests/wasip2.cc](crates/c-api/tests/wasip2.cc)
- [crates/fuzzing/Cargo.toml](crates/fuzzing/Cargo.toml)
- [crates/fuzzing/src/generators.rs](crates/fuzzing/src/generators.rs)
- [crates/fuzzing/src/generators/gc_ops/limits.rs](crates/fuzzing/src/generators/gc_ops/limits.rs)
- [crates/fuzzing/src/generators/gc_ops/mod.rs](crates/fuzzing/src/generators/gc_ops/mod.rs)
- [crates/fuzzing/src/generators/gc_ops/mutator.rs](crates/fuzzing/src/generators/gc_ops/mutator.rs)
- [crates/fuzzing/src/generators/gc_ops/ops.rs](crates/fuzzing/src/generators/gc_ops/ops.rs)
- [crates/fuzzing/src/generators/gc_ops/tests.rs](crates/fuzzing/src/generators/gc_ops/tests.rs)
- [crates/fuzzing/src/generators/gc_ops/types.rs](crates/fuzzing/src/generators/gc_ops/types.rs)
- [crates/fuzzing/src/lib.rs](crates/fuzzing/src/lib.rs)
- [crates/fuzzing/src/oracles.rs](crates/fuzzing/src/oracles.rs)
- [crates/fuzzing/src/oracles/component_api.rs](crates/fuzzing/src/oracles/component_api.rs)
- [crates/fuzzing/src/oracles/dummy.rs](crates/fuzzing/src/oracles/dummy.rs)
- [crates/wast/Cargo.toml](crates/wast/Cargo.toml)
- [crates/wast/src/spectest.rs](crates/wast/src/spectest.rs)
- [crates/wast/src/wast.rs](crates/wast/src/wast.rs)
- [fuzz/Cargo.toml](fuzz/Cargo.toml)
- [fuzz/fuzz_targets/compile.rs](fuzz/fuzz_targets/compile.rs)
- [fuzz/fuzz_targets/gc_ops.rs](fuzz/fuzz_targets/gc_ops.rs)
- [fuzz/fuzz_targets/instantiate-many.rs](fuzz/fuzz_targets/instantiate-many.rs)
- [fuzz/fuzz_targets/instantiate.rs](fuzz/fuzz_targets/instantiate.rs)
- [src/commands/compile.rs](src/commands/compile.rs)
- [src/commands/wast.rs](src/commands/wast.rs)
- [tests/wast.rs](tests/wast.rs)

</details>



## Purpose and Scope

This document describes the test oracles and generators used in Wasmtime's fuzzing infrastructure. Test oracles determine whether a given test case reveals a bug (e.g., by checking for crashes, incorrect behavior, or divergent execution). Generators produce structured test cases from raw fuzzer input using the `arbitrary` crate's `Arbitrary` trait. For information about how differential testing compares different engines, see [5.1.2 Differential Fuzzing](). For the overall fuzzing architecture and OSS-Fuzz integration, see [5.1 Fuzzing Infrastructure]().

## Architecture Overview

The fuzzing infrastructure separates test case generation from test execution through a two-layer architecture:

```mermaid
graph TB
    subgraph "Fuzzer Input"
        Raw["Raw Bytes<br/>(from libFuzzer)"]
    end
    
    subgraph "Generators Layer"
        Arb["Arbitrary Trait"]
        Config["Config Generator"]
        Module["ModuleConfig Generator"]
        Memory["MemoryConfig Generator"]
        GC["GcOps Generator"]
        Wasm["wasm-smith"]
    end
    
    subgraph "Test Case"
        ConfigObj["Config Object"]
        WasmBytes["Valid Wasm Bytes"]
        Commands["Command Sequences"]
    end
    
    subgraph "Oracles Layer"
        Compile["compile()"]
        Instantiate["instantiate()"]
        InstantiateMany["instantiate_many()"]
        Differential["diff_wasmtime"]
        DiffSpec["diff_spec"]
        DiffWasmi["diff_wasmi"]
    end
    
    subgraph "Verification"
        NoCrash["No Crash/Trap"]
        Deterministic["Deterministic Output"]
        Match["Engines Match"]
    end
    
    Raw --> Arb
    Arb --> Config
    Arb --> Module
    Arb --> Memory
    Arb --> GC
    Arb --> Wasm
    
    Config --> ConfigObj
    Module --> WasmBytes
    GC --> Commands
    
    ConfigObj --> Compile
    ConfigObj --> Instantiate
    WasmBytes --> Compile
    WasmBytes --> Instantiate
    WasmBytes --> InstantiateMany
    Commands --> InstantiateMany
    
    Compile --> Deterministic
    Instantiate --> NoCrash
    InstantiateMany --> NoCrash
    Differential --> Match
    DiffSpec --> Match
    DiffWasmi --> Match
```

**Sources:** [crates/fuzzing/src/oracles.rs:1-23](), [crates/fuzzing/src/generators.rs:1-39]()

## Test Oracles

### Oracle Categories

Wasmtime's fuzzing infrastructure provides several categories of oracles, each testing different aspects of the runtime:

| Oracle Type | Module | Purpose | Panics On |
|-------------|--------|---------|-----------|
| **Compilation** | `oracles::compile` | Validates compilation is deterministic | Non-deterministic compilation |
| **Instantiation** | `oracles::instantiate` | Validates module can be instantiated without crashes | Unexpected panics/segfaults |
| **Multi-Instance** | `oracles::instantiate_many` | Tests multiple instantiations and terminations | Instance management bugs |
| **Differential (Wasmtime)** | `oracles::diff_wasmtime` | Compares different Wasmtime configs | Divergent execution between configs |
| **Differential (Spec)** | `oracles::diff_spec` | Compares against spec interpreter | Spec non-compliance |
| **Differential (Wasmi)** | `oracles::diff_wasmi` | Compares against Wasmi interpreter | Execution divergence |
| **Component API** | `oracles::component_api` | Tests component model APIs | Component bugs |

**Sources:** [crates/fuzzing/src/oracles.rs:1-23]()

### Instantiation Oracles

```mermaid
graph LR
    subgraph "instantiate Oracle"
        Input["Wasm Bytes<br/>Config<br/>Timeout"]
        Compile["compile_module()"]
        TimeoutSetup["Setup Timeout"]
        Inst["instantiate_with_dummy()"]
        
        Input --> Compile
        Compile -->|Valid Module| TimeoutSetup
        Compile -->|Invalid| Return
        TimeoutSetup --> Inst
        Inst --> Return["Return"]
    end
    
    subgraph "Timeout Mechanisms"
        TimeoutEnum["Timeout Enum"]
        Fuel["Timeout::Fuel(u64)"]
        Epoch["Timeout::Epoch(Duration)"]
        None["Timeout::None"]
        
        TimeoutEnum --> Fuel
        TimeoutEnum --> Epoch
        TimeoutEnum --> None
    end
    
    TimeoutSetup --> TimeoutEnum
```

The `instantiate` oracle is the primary oracle for passive bug detection:

**Function:** `instantiate(wasm: &[u8], known_valid: KnownValid, config: &generators::Config, timeout: Timeout)` [crates/fuzzing/src/oracles.rs:198-203]()

**Timeout Variants:** [crates/fuzzing/src/oracles.rs:181-192]()
- `Timeout::None` - No timeout (requires external guarantee of termination)
- `Timeout::Fuel(u64)` - Fuel-based timeout limiting instruction execution
- `Timeout::Epoch(Duration)` - Epoch interruption using a helper thread bumping the epoch counter.

### Resource Limiting

Resource limits prevent fuzzing from consuming excessive resources and timing out:

```mermaid
graph TB
    subgraph "StoreLimits Structure"
        SL["StoreLimits"]
        Arc["Arc<LimitsState>"]
        SL --> Arc
    end
    
    subgraph "LimitsState"
        RM["remaining_memory: AtomicUsize"]
        RC["remaining_copy_allowance: AtomicUsize"]
        OOM["oom: AtomicBool"]
    end
    
    Arc --> RM
    Arc --> RC
    Arc --> OOM
    
    subgraph "ResourceLimiter Trait"
        MemGrow["memory_growing()"]
        TableGrow["table_growing()"]
    end
    
    SL -.implements.-> MemGrow
    SL -.implements.-> TableGrow
    
    subgraph "Limits"
        MaxMem["MAX_MEMORY = 1GB"]
        MaxMove["MAX_MEMORY_MOVED = 4GB"]
    end
    
    RM -.initialized to.-> MaxMem
    RC -.initialized to.-> MaxMove
```

**Resource Limit Constants:**
- `MAX_MEMORY = 1 << 30` (1 GiB) - Maximum total memory allocation [crates/fuzzing/src/oracles.rs:96-96]()
- `MAX_MEMORY_MOVED = 4 << 30` (4 GiB) - Maximum bytes allowed to be moved/copied during growths [crates/fuzzing/src/oracles.rs:100-100]()

**Allocation Strategy:**

The `alloc()` method implements a two-phase check: [crates/fuzzing/src/oracles.rs:112-151]()

1.  **Copy Allowance Check:** Assumes that on each allocation, all previous allocations are moved. This coarse approximation prevents test cases that time out just by moving bytes continuously. [crates/fuzzing/src/oracles.rs:115-125]()
2.  **Memory Limit Check:** Ensures total memory residence stays under `MAX_MEMORY`. [crates/fuzzing/src/oracles.rs:139-150]()

When either limit is exceeded, `oom` is set to `true` and the allocation is rejected. [crates/fuzzing/src/oracles.rs:132-147]()

**Sources:** [crates/fuzzing/src/oracles.rs:80-177]()

### Wasm Logging

The `log_wasm()` function aids debugging by persisting test cases to disk: [crates/fuzzing/src/oracles.rs:53-78]()

**Behavior:**
- Only logs when `log::Level::Debug` is enabled.
- Writes both `.wasm` (binary) and `.wat` (text) files.
- Uses an atomic counter `CNT` for unique filenames: `testcase{i}.wasm`. [crates/fuzzing/src/oracles.rs:50-50]()
- Removes the `.wat` file if `wasmprinter` fails to avoid confusion with preexisting files. [crates/fuzzing/src/oracles.rs:73-76]()

**Sources:** [crates/fuzzing/src/oracles.rs:49-78]()

## Test Case Generators

### Generator Organization

Generators take raw, unstructured input from a fuzzer and translate it into a structured test case (e.g., a valid Wasm binary or a Wasmtime configuration). [crates/fuzzing/src/generators.rs:1-9]()

```mermaid
graph TB
    subgraph "Configuration Generators"
        Config["Config<br/>generators/config.rs"]
        AsyncCfg["AsyncConfig<br/>generators/async_config.rs"]
        Pooling["PoolingAllocationConfig<br/>generators/pooling_config.rs"]
        Codegen["CodegenSettings<br/>generators/codegen_settings.rs"]
        Instance["InstanceAllocationStrategy<br/>generators/instance_allocation_strategy.rs"]
    end
    
    subgraph "Module Generators"
        ModuleCfg["ModuleConfig<br/>generators/module.rs"]
        Memory["MemoryConfig<br/>generators/memory.rs"]
        SingleInst["SingleInstModule<br/>generators/single_inst_module.rs"]
    end
    
    subgraph "Specialized Generators"
        GCOps["GcOps<br/>generators/gc_ops/ops.rs"]
        Values["DiffValue, DiffValueType<br/>generators/value.rs"]
        Stacks["Stacks<br/>generators/stacks.rs"]
        Wast["WastTest<br/>generators/wast_test.rs"]
        API["api module<br/>generators/api.rs"]
    end
    
    subgraph "External Tools"
        WasmSmith["wasm-smith<br/>(external crate)"]
    end
    
    Config --> ModuleCfg
    Config --> AsyncCfg
    Config --> Pooling
    Config --> Codegen
    Config --> Instance
    
    ModuleCfg --> Memory
    ModuleCfg --> WasmSmith
```

**Sources:** [crates/fuzzing/src/generators.rs:1-42](), [crates/fuzzing/src/generators/config.rs:12-24]()

### Key Generator Types

**Configuration Generators:**

| Generator | Purpose | Implementation Location |
|-----------|---------|-------------------------|
| `Config` | Guides module generation and Wasmtime settings | [crates/fuzzing/src/generators/config.rs:21-26]() |
| `WasmtimeConfig` | Configuration related specifically to `wasmtime::Config` | [crates/fuzzing/src/generators/config.rs:23-23]() |
| `CompilerStrategy` | Selection of the compilation backend | [crates/fuzzing/src/generators/config.rs:30-30]() |

**Differential Configuration:**
The `set_differential_config()` method on `Config` legalizes settings for cross-engine comparison. It ensures: [crates/fuzzing/src/generators/config.rs:36-106]()
- At least one function and type are generated. [crates/fuzzing/src/generators/config.rs:41-46]()
- Memory and table sizes are constrained to avoid engine-specific limits. [crates/fuzzing/src/generators/config.rs:51-63]()
- NaN canonicalization is enabled to paper over hardware/engine differences. [crates/fuzzing/src/generators/config.rs:73-73]()
- Relaxed SIMD is disabled as it is not expected to be identical across engines. [crates/fuzzing/src/generators/config.rs:103-103]()

**Sources:** [crates/fuzzing/src/generators/config.rs:1-122]()

### Wasm-Smith Integration

The `Config::generate()` method utilizes `wasm-smith` to create a valid Wasm module from the fuzzer's unstructured data. [crates/fuzzing/src/generators/config.rs:114-120]()

**Sources:** [crates/fuzzing/src/generators/config.rs:114-120](), [crates/fuzzing/Cargo.toml:34-34]()

### GcOps Generator

The `GcOps` generator [crates/fuzzing/src/generators/gc_ops/ops.rs:53-57]() is specifically designed to generate WebAssembly modules that extensively test the garbage collection (GC) features of Wasmtime. It creates modules with various GC-related operations, including struct and array manipulations, reference types, and interactions with host functions.

**Key Components:**
-   **`GcOpsLimits`**: Defines limits for the generated module, such as the number of parameters, locals, and types. [crates/fuzzing/src/generators/gc_ops/limits.rs:10-10]()
-   **`GcOp`**: Represents a single GC operation within the module, such as `struct.new`, `array.get`, `ref.cast`, etc. [crates/fuzzing/src/generators/gc_ops/ops.rs:53-57]()
-   **`Types`**: Manages the definition of composite types (structs and arrays) used within the generated module, including their fields and element types. [crates/fuzzing/src/generators/gc_ops/types.rs:10-10]()
-   **`to_wasm_binary()`**: Serializes the generated `GcOps` structure into a Wasm binary. This method also defines several host function imports (`gc`, `take_refs`, `make_refs`, `take_struct`, `take_eq`, `take_i31`, `take_array`) that the generated Wasm module will call. [crates/fuzzing/src/generators/gc_ops/ops.rs:61-160]()

**Example Host Function Imports:**
-   `gc`: A function that returns multiple `externref` values, exercising GC when return pointer space is allocated on the stack. [crates/fuzzing/src/generators/gc_ops/ops.rs:81-90]()
-   `take_i31`: Takes an `(ref null i31)` along with guest's `i31.get_s` and `i31.get_u` results for host verification. [crates/fuzzing/src/generators/gc_ops/ops.rs:149-152]()

**Type Encoding:**
The `GcOps` generator handles the complex encoding of GC types, including recursive groups and subtyping, into the Wasm `TypeSection`. It uses `TypeId` and `RecGroupId` to manage type references and ensures that all concrete reference targets are valid and get a Wasm index. [crates/fuzzing/src/generators/gc_ops/ops.rs:162-202]()

**Sources:** [crates/fuzzing/src/generators/gc_ops/ops.rs:1-800](), [crates/fuzzing/src/generators/gc_ops/types.rs:1-600]()

## Integration with Fuzzing Targets

Fuzzing targets (located in `fuzz/fuzz_targets/`) use these generators to construct the environment and then call oracles.

### Compile Fuzz Target

The `compile` fuzz target (`fuzz/fuzz_targets/compile.rs`) focuses on the determinism of the compilation process:

1.  **Create Engine:** Initializes a Wasmtime `Engine` with specific configurations, such as enabling `regalloc_checker` for Cranelift. [fuzz/fuzz_targets/compile.rs:11-16]()
2.  **Log Wasm:** Calls `wasmtime_fuzzing::oracles::log_wasm()` to save the input Wasm bytes for debugging. [fuzz/fuzz_targets/compile.rs:29-29]()
3.  **Compile and Serialize:** Compiles the input Wasm bytes into a `Module` and then serializes it. This process is repeated twice. [fuzz/fuzz_targets/compile.rs:21-24](), [fuzz/fuzz_targets/compile.rs:31-32]()
4.  **Assert Determinism:** Compares the two serialized outputs to ensure they are identical, panicking if they differ. [fuzz/fuzz_targets/compile.rs:36-38]()
5.  **Mutator:** Uses a custom mutator that alternates between libFuzzer's built-in mutators and `wasm-mutate` to generate diverse Wasm inputs. [fuzz/fuzz_targets/compile.rs:42-56]()

**Sources:** [fuzz/fuzz_targets/compile.rs:1-57]()

### Instantiate Fuzz Target

The `instantiate` fuzz target (`fuzz/fuzz_targets/instantiate.rs`) tests the instantiation of Wasm modules:

1.  **Generate Config:** An `arbitrary` `Config` is generated, which includes settings for the Wasmtime engine and module generation strategy. [fuzz/fuzz_targets/instantiate.rs:16-16]()
2.  **Generate Wasm:** Based on the `Config`, a Wasm module is generated using either `wasm-smith` or a `SingleInstModule` (for specific instruction testing). [fuzz/fuzz_targets/instantiate.rs:20-27]()
3.  **Instantiate Oracle:** The `wasmtime_fuzzing::oracles::instantiate()` function is called with the generated Wasm, config, and a `Timeout::Fuel` to prevent infinite loops. [fuzz/fuzz_targets/instantiate.rs:30-30]()

**Sources:** [fuzz/fuzz_targets/instantiate.rs:1-31]()

### Differential Fuzzing Target
The `differential` target (`fuzz/fuzz_targets/differential.rs`) illustrates the bridge between generation and execution:

1.  **Initialize:** Setup runtimes and allowed engine lists. [fuzz/fuzz_targets/differential.rs:32-50]()
2.  **Generate Config:** Create an `arbitrary` `Config`. [fuzz/fuzz_targets/differential.rs:67-67]()
3.  **Legalize:** Apply `set_differential_config()`. [fuzz/fuzz_targets/differential.rs:68-68]()
4.  **Generate Wasm:** Use `wasm-smith` or `single-inst` strategies. [fuzz/fuzz_targets/differential.rs:96-119]()
5.  **Instantiate:** Create instances in both Wasmtime and a comparison engine (e.g., `wasmi`, `v8`, or the spec interpreter). [fuzz/fuzz_targets/differential.rs:124-131]()
6.  **Invoke:** Call exported functions with `DiffValue` arguments and compare results. [fuzz/fuzz_targets/differential.rs:144-173]()

**Sources:** [fuzz/fuzz_targets/differential.rs:1-175]()

## Dummy Imports and Resource Limiting

To facilitate fuzzing of arbitrary modules that may require imports, the infrastructure provides `dummy` oracles and resource limiting traits.

-   **`dummy_linker`**: Creates a `Linker` with dummy functions, globals, tables, and memories for any imports a Wasm module might declare. This allows modules with imports to be instantiated without needing real host implementations. [crates/fuzzing/src/oracles/dummy.rs:6-20]()
    -   For example, `dummy_table_import()` demonstrates how a dummy table import is created with a default size and `externref` elements. [crates/fuzzing/src/oracles/dummy.rs:36-43]()
-   **`StoreLimits`**: Implements `ResourceLimiter` to track memory and table growth against fuzzer-defined bounds. [crates/fuzzing/src/oracles.rs:158-177]()
-   **`WastContext`**: Used in `wast_tests` fuzzing to manage stores, linkers, and execution of spec-test directives. [crates/wast/src/wast.rs:17-38]()

**Sources:** [crates/fuzzing/src/oracles.rs:80-177](), [crates/wast/src/wast.rs:17-38](), [crates/fuzzing/src/oracles/dummy.rs:1-75]()

---

