<!-- source: DeepWiki mcp.deepwiki.com · repo wazero/wazero · page 8 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RATIONALE.md](RATIONALE.md)
- [api/wasm.go](api/wasm.go)
- [config.go](config.go)
- [config_test.go](config_test.go)
- [experimental/checkpoint.go](experimental/checkpoint.go)
- [experimental/close.go](experimental/close.go)
- [experimental/close_test.go](experimental/close_test.go)
- [experimental/memory.go](experimental/memory.go)
- [experimental/wazerotest/wazerotest.go](experimental/wazerotest/wazerotest.go)
- [imports/wasi_snapshot_preview1/fs.go](imports/wasi_snapshot_preview1/fs.go)
- [imports/wasi_snapshot_preview1/fs_test.go](imports/wasi_snapshot_preview1/fs_test.go)
- [imports/wasi_snapshot_preview1/fs_unit_test.go](imports/wasi_snapshot_preview1/fs_unit_test.go)
- [imports/wasi_snapshot_preview1/wasi_bench_test.go](imports/wasi_snapshot_preview1/wasi_bench_test.go)
- [internal/engine/interpreter/interpreter.go](internal/engine/interpreter/interpreter.go)
- [internal/engine/interpreter/interpreter_test.go](internal/engine/interpreter/interpreter_test.go)
- [internal/engine/wazevo/backend/isa/arm64/lower_constant_test.go](internal/engine/wazevo/backend/isa/arm64/lower_constant_test.go)
- [internal/engine/wazevo/backend/regalloc/api.go](internal/engine/wazevo/backend/regalloc/api.go)
- [internal/engine/wazevo/backend/regalloc/api_test.go](internal/engine/wazevo/backend/regalloc/api_test.go)
- [internal/engine/wazevo/backend/regalloc/reg.go](internal/engine/wazevo/backend/regalloc/reg.go)
- [internal/engine/wazevo/backend/regalloc/reg_test.go](internal/engine/wazevo/backend/regalloc/reg_test.go)
- [internal/engine/wazevo/backend/regalloc/regalloc.go](internal/engine/wazevo/backend/regalloc/regalloc.go)
- [internal/engine/wazevo/backend/regalloc/regalloc_test.go](internal/engine/wazevo/backend/regalloc/regalloc_test.go)
- [internal/engine/wazevo/backend/regalloc/regset.go](internal/engine/wazevo/backend/regalloc/regset.go)
- [internal/engine/wazevo/call_engine.go](internal/engine/wazevo/call_engine.go)
- [internal/engine/wazevo/engine.go](internal/engine/wazevo/engine.go)
- [internal/engine/wazevo/engine_test.go](internal/engine/wazevo/engine_test.go)
- [internal/engine/wazevo/frontend/frontend.go](internal/engine/wazevo/frontend/frontend.go)
- [internal/engine/wazevo/frontend/lower_test.go](internal/engine/wazevo/frontend/lower_test.go)
- [internal/engine/wazevo/module_engine.go](internal/engine/wazevo/module_engine.go)
- [internal/engine/wazevo/module_engine_test.go](internal/engine/wazevo/module_engine_test.go)
- [internal/engine/wazevo/ssa/basic_block.go](internal/engine/wazevo/ssa/basic_block.go)
- [internal/engine/wazevo/ssa/builder.go](internal/engine/wazevo/ssa/builder.go)
- [internal/engine/wazevo/ssa/builder_test.go](internal/engine/wazevo/ssa/builder_test.go)
- [internal/engine/wazevo/ssa/pass.go](internal/engine/wazevo/ssa/pass.go)
- [internal/engine/wazevo/ssa/pass_blk_layouts.go](internal/engine/wazevo/ssa/pass_blk_layouts.go)
- [internal/engine/wazevo/ssa/pass_blk_layouts_test.go](internal/engine/wazevo/ssa/pass_blk_layouts_test.go)
- [internal/engine/wazevo/ssa/pass_cfg.go](internal/engine/wazevo/ssa/pass_cfg.go)
- [internal/engine/wazevo/ssa/pass_cfg_test.go](internal/engine/wazevo/ssa/pass_cfg_test.go)
- [internal/engine/wazevo/ssa/pass_test.go](internal/engine/wazevo/ssa/pass_test.go)
- [internal/engine/wazevo/ssa/vs.go](internal/engine/wazevo/ssa/vs.go)
- [internal/engine/wazevo/ssa/vs_test.go](internal/engine/wazevo/ssa/vs_test.go)
- [internal/engine/wazevo/wazevo_test.go](internal/engine/wazevo/wazevo_test.go)
- [internal/engine/wazevo/wazevoapi/exitcode.go](internal/engine/wazevo/wazevoapi/exitcode.go)
- [internal/engine/wazevo/wazevoapi/offsetdata.go](internal/engine/wazevo/wazevoapi/offsetdata.go)
- [internal/engine/wazevo/wazevoapi/offsetdata_test.go](internal/engine/wazevo/wazevoapi/offsetdata_test.go)
- [internal/integration_test/bench/hostfunc_bench_test.go](internal/integration_test/bench/hostfunc_bench_test.go)
- [internal/integration_test/engine/adhoc_test.go](internal/integration_test/engine/adhoc_test.go)
- [internal/integration_test/fuzzcases/fuzzcases_test.go](internal/integration_test/fuzzcases/fuzzcases_test.go)
- [internal/platform/time.go](internal/platform/time.go)
- [internal/platform/time_test.go](internal/platform/time_test.go)
- [internal/sys/fs.go](internal/sys/fs.go)
- [internal/sys/fs_test.go](internal/sys/fs_test.go)
- [internal/sys/sys.go](internal/sys/sys.go)
- [internal/sys/sys_test.go](internal/sys/sys_test.go)
- [internal/wasm/engine.go](internal/wasm/engine.go)
- [internal/wasm/func_validation.go](internal/wasm/func_validation.go)
- [internal/wasm/func_validation_test.go](internal/wasm/func_validation_test.go)
- [internal/wasm/host.go](internal/wasm/host.go)
- [internal/wasm/instruction.go](internal/wasm/instruction.go)
- [internal/wasm/memory.go](internal/wasm/memory.go)
- [internal/wasm/memory_test.go](internal/wasm/memory_test.go)
- [internal/wasm/module.go](internal/wasm/module.go)
- [internal/wasm/module_instance.go](internal/wasm/module_instance.go)
- [internal/wasm/module_instance_test.go](internal/wasm/module_instance_test.go)
- [internal/wasm/module_test.go](internal/wasm/module_test.go)
- [internal/wasm/store.go](internal/wasm/store.go)
- [internal/wasm/store_test.go](internal/wasm/store_test.go)
- [runtime.go](runtime.go)
- [runtime_test.go](runtime_test.go)
- [sys/clock.go](sys/clock.go)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used throughout the **wazero** project. It serves as a technical reference for onboarding engineers to understand how WebAssembly (Wasm) concepts map to Go entities.

## Core Runtime Concepts

The runtime is the central component responsible for managing the state and execution of WebAssembly modules.

### Store
The `Store` is the runtime representation of all instantiated WebAssembly objects (functions, globals, memories, tables). It acts as a registry for modules and manages the type system to ensure safety during indirect calls.
*   **Implementation**: Defined as a struct in [internal/wasm/store.go:35-63]().
*   **Thread Safety**: It is not concurrency-safe; access must be guarded by its internal `sync.RWMutex` [internal/wasm/store.go:62]().
*   **Data Flow**: When a module is instantiated via `Instantiate`, it is added to the `nameToModule` map [internal/wasm/store.go:41]().

### Module vs. ModuleInstance
*   **Module**: A stateless, decoded representation of a WebAssembly binary. It contains sections like `TypeSection`, `FunctionSection`, and `CodeSection`.
    *   **Source**: [internal/wasm/module.go:26-167]()
*   **ModuleInstance**: A stateful, "instantiated" version of a `Module`. It holds actual memory buffers, global values, and a reference to the `Engine` used for execution.
    *   **Source**: [internal/wasm/store.go:72-129]()

### Engine
An abstraction that handles the compilation and execution of WebAssembly functions. wazero provides two implementations: the **Interpreter** and the **Compiler (Wazevo)**.
*   **Interface**: Defined in [internal/wasm/engine.go]().
*   **Lifecycle**: The `Engine` is initialized within a `Store` [internal/wasm/store.go:51]().

### Natural Language to Code Entity Mapping: Runtime
The following diagram maps high-level Wasm concepts to specific Go types and fields in the `internal/wasm` package.

**Diagram: Runtime Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Wasm Binary"]
        B["Runtime Environment"]
        C["Live Module State"]
    end

    subgraph "Code Entity Space"
        A -->|Decoded into| D["wasm.Module"]
        B -->|Represented by| E["wasm.Store"]
        C -->|Represented by| F["wasm.ModuleInstance"]

        E -->|Manages| F
        F -->|References| D
        F -->|Execution via| G["wasm.ModuleEngine"]
    end
```
**Sources**: [internal/wasm/store.go:35-129](), [internal/wasm/module.go:26-167]()

---

## Execution Engines

### Interpreter
A non-optimizing execution engine that parses Wasm opcodes and executes them in a loop. It is used on platforms where the AOT compiler is not supported.
*   **callEngine**: Holds the operand stack and call frames for a specific execution thread. [internal/engine/interpreter/interpreter.go:170-185]()
*   **Stack**: Uses a `[]uint64` to represent the WebAssembly operand stack [internal/engine/interpreter/interpreter.go:175]().

### Wazevo (Compiler)
wazero's high-performance AOT (Ahead-of-Time) compiler. It translates WebAssembly bytecode into machine code (ARM64 or AMD64).
*   **SSA (Static Single Assignment)**: The intermediate representation used during optimization. [internal/engine/wazevo/ssa/builder.go]()
*   **Backend**: The ISA-specific component (e.g., ARM64) that performs instruction selection and register allocation. [internal/engine/wazevo/backend/compiler.go]()

### Register Allocator (RegAlloc)
The component within Wazevo that maps virtual registers (VRegs) used in SSA to physical hardware registers (RealRegs).
*   **Algorithm**: Implements a variation of Chaitin's algorithm/Linear Scan. [internal/engine/wazevo/backend/regalloc/regalloc.go:5-10]()
*   **VReg**: A virtual register, identified by a `VRegID`. [internal/engine/wazevo/backend/regalloc/regalloc.go:75]()
*   **RealReg**: A physical CPU register. [internal/engine/wazevo/backend/regalloc/regalloc.go:39-49]()

**Diagram: Wazevo Compilation Pipeline**
```mermaid
graph LR
    subgraph "Frontend"
        W["Wasm Bytecode"] -->|"frontend.Lower"| S["SSA IR"]
    end

    subgraph "Middle-end"
        S -->|"ssa.Optimize"| SO["Optimized SSA"]
    end

    subgraph "Backend"
        SO -->|"regalloc.Allocator"| R["Register Allocation"]
        R -->|"machine.Compile"| M["Machine Code"]
    end
```
**Sources**: [internal/engine/wazevo/engine.go:130-143](), [internal/engine/wazevo/backend/regalloc/regalloc.go:21-35]()

---

## System Interface (WASI)

### WASI (WebAssembly System Interface)
A modular system interface for WebAssembly. wazero currently focuses on `snapshot_preview1`.
*   **Implementation**: Found in `imports/wasi_snapshot_preview1/`.
*   **Host Functions**: Functions like `fd_read` or `path_open` that are implemented in Go and exported to the Wasm guest. [imports/wasi_snapshot_preview1/fs.go:118]()

### FSContext
Manages the filesystem state for a `ModuleInstance`, including file descriptors (FDs) and pre-opened directories.
*   **Source**: [internal/sys/fs.go]()
*   **FdPreopen**: The starting index (usually 3) for pre-opened directories [internal/sys/fs.go:29]().

### FileEntry
A mapping between a guest file descriptor and a host file/filesystem.
*   **Source**: [internal/sys/fs.go:35-57]()
*   **Fields**:
    *   `FS`: The underlying `sys.FS` implementation [internal/sys/fs.go:50]().
    *   `File`: The `sys.File` handle [internal/sys/fs.go:53]().

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CGO-free** | wazero's design goal to avoid dependencies on C code/toolchains. | [RATIONALE.md:3-12]() |
| **Linear Memory** | The raw byte buffer (`[]byte`) accessible by Wasm modules. | [internal/wasm/memory.go]() |
| **Trap** | An immediate termination of execution due to an error (e.g., Out of Bounds). | [internal/wasm/wasmruntime/errors.go]() |
| **Host Function** | A Go function wrapped to be callable by WebAssembly. | [internal/wasm/host.go]() |
| **Signature** | The type definition of a function (params and results). | [api/wasm.go]() |
| **Index** | A 0-based integer used to reference elements in Wasm sections. | [internal/wasm/module.go:51]() |
| **V128** | A 128-bit vector type used for SIMD instructions. | [api/wasm.go]() |

**Sources**: [RATIONALE.md:3-12](), [internal/wasm/module.go:46-51](), [internal/sys/fs.go:14-30]()