<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasmtime · page 10 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/install-rust/action.yml](.github/actions/install-rust/action.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [ci/build-build-matrix.js](ci/build-build-matrix.js)
- [ci/build-test-matrix.js](ci/build-test-matrix.js)
- [cranelift/Cargo.toml](cranelift/Cargo.toml)
- [cranelift/bforest/Cargo.toml](cranelift/bforest/Cargo.toml)
- [cranelift/codegen/Cargo.toml](cranelift/codegen/Cargo.toml)
- [cranelift/codegen/meta/Cargo.toml](cranelift/codegen/meta/Cargo.toml)
- [cranelift/codegen/src/isa/pulley_shared/abi.rs](cranelift/codegen/src/isa/pulley_shared/abi.rs)
- [cranelift/codegen/src/isa/pulley_shared/inst.isle](cranelift/codegen/src/isa/pulley_shared/inst.isle)
- [cranelift/codegen/src/isa/pulley_shared/inst/args.rs](cranelift/codegen/src/isa/pulley_shared/inst/args.rs)
- [cranelift/codegen/src/isa/pulley_shared/inst/emit.rs](cranelift/codegen/src/isa/pulley_shared/inst/emit.rs)
- [cranelift/codegen/src/isa/pulley_shared/inst/mod.rs](cranelift/codegen/src/isa/pulley_shared/inst/mod.rs)
- [cranelift/codegen/src/isa/pulley_shared/lower.isle](cranelift/codegen/src/isa/pulley_shared/lower.isle)
- [cranelift/codegen/src/isa/pulley_shared/lower.rs](cranelift/codegen/src/isa/pulley_shared/lower.rs)
- [cranelift/codegen/src/isa/pulley_shared/lower/isle.rs](cranelift/codegen/src/isa/pulley_shared/lower/isle.rs)
- [cranelift/codegen/src/isa/riscv64/lower.rs](cranelift/codegen/src/isa/riscv64/lower.rs)
- [cranelift/entity/Cargo.toml](cranelift/entity/Cargo.toml)
- [cranelift/filetests/Cargo.toml](cranelift/filetests/Cargo.toml)
- [cranelift/filetests/filetests/isa/pulley32/call.clif](cranelift/filetests/filetests/isa/pulley32/call.clif)
- [cranelift/filetests/filetests/isa/pulley64/call.clif](cranelift/filetests/filetests/isa/pulley64/call.clif)
- [cranelift/frontend/Cargo.toml](cranelift/frontend/Cargo.toml)
- [cranelift/isle/docs/language-reference.md](cranelift/isle/docs/language-reference.md)
- [cranelift/isle/isle/build.rs](cranelift/isle/isle/build.rs)
- [cranelift/isle/isle/isle_examples/run/tuple_variants.isle](cranelift/isle/isle/isle_examples/run/tuple_variants.isle)
- [cranelift/isle/isle/isle_examples/run/tuple_variants_main.rs](cranelift/isle/isle/isle_examples/run/tuple_variants_main.rs)
- [cranelift/isle/isle/src/ast.rs](cranelift/isle/isle/src/ast.rs)
- [cranelift/isle/isle/src/codegen.rs](cranelift/isle/isle/src/codegen.rs)
- [cranelift/isle/isle/src/compile.rs](cranelift/isle/isle/src/compile.rs)
- [cranelift/isle/isle/src/error.rs](cranelift/isle/isle/src/error.rs)
- [cranelift/isle/isle/src/lexer.rs](cranelift/isle/isle/src/lexer.rs)
- [cranelift/isle/isle/src/lib.rs](cranelift/isle/isle/src/lib.rs)
- [cranelift/isle/isle/src/overlap.rs](cranelift/isle/isle/src/overlap.rs)
- [cranelift/isle/isle/src/parser.rs](cranelift/isle/isle/src/parser.rs)
- [cranelift/isle/isle/src/printer.rs](cranelift/isle/isle/src/printer.rs)
- [cranelift/isle/isle/src/sema.rs](cranelift/isle/isle/src/sema.rs)
- [cranelift/isle/isle/src/trie_again.rs](cranelift/isle/isle/src/trie_again.rs)
- [cranelift/isle/isle/tests/run_tests.rs](cranelift/isle/isle/tests/run_tests.rs)
- [cranelift/isle/islec/Cargo.toml](cranelift/isle/islec/Cargo.toml)
- [cranelift/isle/islec/src/main.rs](cranelift/isle/islec/src/main.rs)
- [cranelift/module/Cargo.toml](cranelift/module/Cargo.toml)
- [cranelift/native/Cargo.toml](cranelift/native/Cargo.toml)
- [cranelift/reader/Cargo.toml](cranelift/reader/Cargo.toml)
- [cranelift/serde/Cargo.toml](cranelift/serde/Cargo.toml)
- [cranelift/umbrella/Cargo.toml](cranelift/umbrella/Cargo.toml)
- [crates/cranelift/Cargo.toml](crates/cranelift/Cargo.toml)
- [crates/environ/Cargo.toml](crates/environ/Cargo.toml)
- [crates/wasi-nn/Cargo.toml](crates/wasi-nn/Cargo.toml)
- [crates/wasi/Cargo.toml](crates/wasi/Cargo.toml)
- [crates/wasi/src/cli.rs](crates/wasi/src/cli.rs)
- [crates/wasi/src/cli/file.rs](crates/wasi/src/cli/file.rs)
- [crates/wasi/src/cli/stdout.rs](crates/wasi/src/cli/stdout.rs)
- [crates/wasi/src/clocks.rs](crates/wasi/src/clocks.rs)
- [crates/wasi/src/ctx.rs](crates/wasi/src/ctx.rs)
- [crates/wasi/src/lib.rs](crates/wasi/src/lib.rs)
- [crates/wasi/src/p2/host/env.rs](crates/wasi/src/p2/host/env.rs)
- [crates/wasi/src/p2/host/exit.rs](crates/wasi/src/p2/host/exit.rs)
- [crates/wasi/src/p2/host/instance_network.rs](crates/wasi/src/p2/host/instance_network.rs)
- [crates/wasi/src/p2/host/random.rs](crates/wasi/src/p2/host/random.rs)
- [crates/wasi/src/p2/host/tcp.rs](crates/wasi/src/p2/host/tcp.rs)
- [crates/wasi/src/p2/host/tcp_create_socket.rs](crates/wasi/src/p2/host/tcp_create_socket.rs)
- [crates/wasi/src/p2/host/udp_create_socket.rs](crates/wasi/src/p2/host/udp_create_socket.rs)
- [crates/wasi/src/p2/mod.rs](crates/wasi/src/p2/mod.rs)
- [crates/wasi/src/p2/pipe.rs](crates/wasi/src/p2/pipe.rs)
- [crates/wasi/src/p2/stdio.rs](crates/wasi/src/p2/stdio.rs)
- [crates/wasi/src/p2/write_stream.rs](crates/wasi/src/p2/write_stream.rs)
- [crates/wasi/src/p3/cli/mod.rs](crates/wasi/src/p3/cli/mod.rs)
- [crates/wasi/src/p3/clocks/host.rs](crates/wasi/src/p3/clocks/host.rs)
- [crates/wasi/src/p3/clocks/mod.rs](crates/wasi/src/p3/clocks/mod.rs)
- [crates/wasi/src/p3/random/mod.rs](crates/wasi/src/p3/random/mod.rs)
- [crates/wasi/src/random.rs](crates/wasi/src/random.rs)
- [crates/wasi/src/view.rs](crates/wasi/src/view.rs)
- [crates/wasmtime/Cargo.toml](crates/wasmtime/Cargo.toml)
- [crates/wasmtime/src/lib.rs](crates/wasmtime/src/lib.rs)
- [crates/wasmtime/src/runtime.rs](crates/wasmtime/src/runtime.rs)
- [crates/wasmtime/src/runtime/fiber.rs](crates/wasmtime/src/runtime/fiber.rs)
- [crates/wasmtime/src/runtime/store/async_.rs](crates/wasmtime/src/runtime/store/async_.rs)
- [crates/wasmtime/src/sync_nostd.rs](crates/wasmtime/src/sync_nostd.rs)
- [deny.toml](deny.toml)
- [examples/min-platform/embedding/wasmtime-platform.c](examples/min-platform/embedding/wasmtime-platform.c)
- [pulley/src/interp.rs](pulley/src/interp.rs)
- [pulley/src/lib.rs](pulley/src/lib.rs)
- [scripts/publish.rs](scripts/publish.rs)
- [supply-chain/audits.toml](supply-chain/audits.toml)
- [supply-chain/config.toml](supply-chain/config.toml)
- [supply-chain/imports.lock](supply-chain/imports.lock)
- [tests/disas/pulley/epoch-simple.wat](tests/disas/pulley/epoch-simple.wat)

</details>



This glossary provides definitions for codebase-specific terminology, architectural patterns, and domain concepts used within the Wasmtime and Cranelift projects. It is intended to help onboarding engineers navigate the relationships between WebAssembly (Wasm) specifications and their implementation in Rust.

## Core Runtime Terminology

### Engine
The global, thread-safe context for WebAssembly execution. It manages the compilation of Wasm modules, shared resources like the JIT cache, and global configuration.
*   **Implementation**: Defined as `Engine` in [crates/wasmtime/src/lib.rs:91-98]().
*   **Data Flow**: Holds a `Config` and a `StoreData` structure to manage long-lived state.

### Store
A container for all objects (instances, memories, globals) related to a specific set of WebAssembly executions. Unlike the `Engine`, a `Store` is not thread-safe and represents a single unit of isolation.
*   **Implementation**: Defined as `Store<T>` in [crates/wasmtime/src/lib.rs:100-112]().
*   **Resource Limiting**: The `Store` tracks resource usage via the `ResourceLimiter` trait [crates/wasmtime/src/runtime.rs:100-101]().

### Instance
The runtime representation of a `Module`. It contains the state of the module, including its linear memory, table elements, and global variables.
*   **Implementation**: Found in [crates/wasmtime/src/lib.rs:135-138]() and backed by `InstanceHandle` in [crates/wasmtime/src/runtime.rs:100-101]().

### Pooling Allocator
A specialized memory management strategy that pre-allocates large chunks of memory (slots) for instances, memories, and tables to avoid expensive syscalls during instantiation.
*   **Implementation**: Controlled by `PoolingAllocationConfig` in [crates/wasmtime/Cargo.toml:144-144]().
*   **Protection**: Often uses Memory Protection Keys (MPK) on supported hardware to isolate slots.

Sources: [crates/wasmtime/src/lib.rs:91-138](), [crates/wasmtime/src/runtime.rs:100-101](), [crates/wasmtime/Cargo.toml:144-144]()

---

## Cranelift & Compilation Jargon

### CLIF (Cranelift IR)
The intermediate representation used by Cranelift. It is a Static Single Assignment (SSA) based language that represents functions as a series of basic blocks.
*   **Source**: The core IR definitions are within the `cranelift-codegen` crate, for example, `cranelift_codegen::ir` [cranelift/codegen/Cargo.toml:5-6]().

### ISLE (Instruction Selection Language)
A Domain Specific Language (DSL) used in Cranelift to define rules for lowering CLIF to machine-specific instructions. ISLE patterns match CLIF nodes and produce `MInst` (Machine Instruction) variants.
*   **Logic**: Rules are defined in `.isle` files, such as [cranelift/codegen/src/isa/pulley_shared/inst.isle:1-10]().
*   **Integration**: The generated Rust code is typically found in `cranelift-codegen/src/isa/<arch>/lower/isle/generated_code.rs`. The `cranelift-isle` crate is responsible for this generation [cranelift/codegen/build.rs:1-10]().

### VCode
A virtual-register based machine code representation used after instruction selection but before register allocation.
*   **Usage**: Lowering logic in `cranelift-codegen` manipulates VCode through the `Lower` context.

### MachBuffer
A buffer used during the final emission phase to resolve labels (branch targets) and emit final binary machine code.
*   **Usage**: See `MachBuffer` in `cranelift_codegen::machinst::MachBuffer`.

### Pulley
Pulley is a portable bytecode interpreter backend for Wasmtime. It provides an alternative execution engine to Cranelift and Winch, particularly useful for platforms that do not support JIT compilation or for debugging purposes.
*   **Implementation**: The core VM and interpreter logic is found in [pulley/src/interp.rs:28-31]().
*   **Bytecode Format**: Pulley defines its own bytecode format, which is generated from Cranelift IR. The encoding logic is in [pulley/src/encode.rs:1-10]().
*   **Integration**: Wasmtime can be configured to use Pulley as a compilation target via the `pulley` feature [crates/wasmtime/Cargo.toml:182-187]().

#### Pulley VM Architecture
This diagram illustrates the key components and data flow within the Pulley interpreter.

```mermaid
graph TD
    A[Wasm Module] --> B{Cranelift IR}
    B --> C[Pulley Bytecode Encoder]
    C --> D[Pulley Bytecode]
    D --> E[Pulley VM "Vm"]
    E --> F[MachineState]
    E --> G[Interpreter "Interpreter"]
    F --> H[Registers "XReg, FReg, VReg"]
    F --> I[Stack]
    G --> H
    G --> I
    E -- "call_start" --> F
    E -- "call_run" --> G
    E -- "call_end" --> F
    G -- "run" --> D

    classDef Highlight fill:#f9f,stroke:#333,stroke-width:2px;
    class E,F,G,H,I Highlight;

    link E "pulley/src/interp.rs:28-31"
    link F "pulley/src/interp.rs:29-29"
    link G "pulley/src/interp.rs:145-149"
    link H "pulley/src/regs.rs:1-10"
    link I "pulley/src/interp.rs:25-25"
    link C "pulley/src/encode.rs:1-10"
    link D "pulley/src/interp.rs:58-68"
```
**Sources**: [pulley/src/interp.rs:28-31](), [pulley/src/interp.rs:58-68](), [pulley/src/interp.rs:145-149](), [pulley/src/regs.rs:1-10](), [pulley/src/encode.rs:1-10](), [crates/wasmtime/Cargo.toml:182-187]()

### System Architecture Diagram: Compilation Pipeline
This diagram illustrates how a WebAssembly module is transformed into executable machine code.

```mermaid
graph TD
    WASM["WebAssembly Binary"] --> TRANSLATOR["Wasm Translator"]
    TRANSLATOR --> CLIF["Cranelift IR (CLIF)"]
    
    subgraph "Cranelift Backend"
        CLIF --> ISLE_RULES["ISLE Lowering Rules"]
        ISLE_RULES --> VCODE["VCode (Virtual Regs)"]
        VCODE --> REGALLOC["regalloc2 (Register Allocation)"]
        REGALLOC --> MACH_INST["Machine Instructions (Real Regs)"]
        MACH_INST --> MACH_BUFFER["MachBuffer (Label Resolution)"]
    end
    
    MACH_BUFFER --> NATIVE["Native Machine Code"]

    style WASM stroke-dasharray: 5 5
    style NATIVE stroke-width:4px
```
**Sources**: [cranelift/codegen/src/isa/pulley_shared/lower.isle:1-10](), [cranelift/codegen/src/isa/pulley_shared/inst/emit.rs:1-10](), [crates/wasmtime/Cargo.toml:166-170]()

---

## WebAssembly & WASI Concepts

### WASI (WebAssembly System Interface)
A collection of modular APIs (Preview 1, Preview 2) that provide Wasm modules access to operating system features like filesystems and networking.
*   **Wasmtime Support**: Implemented in crates like `wasmtime-wasi` [crates/wasi/Cargo.toml:1-10]() and `wasi-common`.
*   **Context**: The `WasiCtx` struct holds the state for a WASI environment [crates/wasi/src/ctx.rs:1-10]().

### Component Model
A high-level specification built on top of WebAssembly that allows different modules (components) to communicate using high-level types (strings, records) rather than just integers/floats.
*   **WIT (Wasm Interface Type)**: The IDL used to define component interfaces.
*   **Implementation**: Managed via `wit-bindgen` and the `wasmtime-component-macro` crate [crates/wasmtime/Cargo.toml:28-29]().

Sources: [crates/wasi/Cargo.toml:1-10](), [crates/wasi/src/ctx.rs:1-10](), [crates/wasmtime/Cargo.toml:28-29]()

---

## Testing & Infrastructure

### Fuzzing Oracles
A testing pattern where the output of Wasmtime is compared against another "known-good" source (like the spec interpreter or another engine like V8).
*   **Implementation**: Located in `crates/fuzzing/src/oracles.rs`.
*   **Differential Fuzzing**: Compares execution across `DiffEngine` implementations.

### Cargo Vet
A tool used to ensure that third-party dependencies have been audited for security and correctness.
*   **Configuration**: Audits are stored in [supply-chain/audits.toml:1-20]() and imports in [supply-chain/imports.lock:1-10]().
*   **CI Integration**: The `cargo_vet` job in the CI workflow checks for vetting status [.github/workflows/main.yml:111-129]().

Sources: [supply-chain/audits.toml:1-20](), [supply-chain/imports.lock:1-10](), [.github/workflows/main.yml:111-129]()

---

## Code Entity Mapping

The following diagram maps high-level concepts to specific Rust structures and files within the repository.

```mermaid
classDiagram
    class Engine {
        +Config config
        +compile_module()
    }
    class Store {
        +T data
        +ResourceLimiter limiter
    }
    class Instance {
        +VMContext* vmctx
        +Memory memory
    }
    class MInst {
        <<enumeration>>
        +CallKnown
        +JmpCond
        +TrapIf
    }
    class MachBuffer {
        +add_reloc()
        +use_label_at_offset()
    }
    class Vm {
        +MachineState state
        +ExecutingPc executing_pc
        +call()
    }
    class Interpreter {
        +state: &mut MachineState
        +pc: UnsafeBytecodeStream
        +run()
    }

    Engine ..> Store : "Creates"
    Store ..> Instance : "Owns"
    Instance ..> MachBuffer : "Executes code from"
    MInst ..> MachBuffer : "Emitted into"
    Vm ..> Interpreter : "Uses"
    Vm ..> Store : "Can be part of"

    link Engine "crates/wasmtime/src/lib.rs:91-98"
    link Store "crates/wasmtime/src/lib.rs:100-112"
    link Instance "crates/wasmtime/src/lib.rs:135-138"
    link MInst "cranelift/codegen/src/isa/pulley_shared/inst.isle:1-10"
    link MachBuffer "cranelift/codegen/src/isa/pulley_shared/inst/emit.rs:1-10"
    link Vm "pulley/src/interp.rs:28-31"
    link Interpreter "pulley/src/interp.rs:145-149"
```
**Sources**: [crates/wasmtime/src/lib.rs:91-138](), [cranelift/codegen/src/isa/pulley_shared/inst.isle:1-10](), [cranelift/codegen/src/isa/pulley_shared/inst/emit.rs:1-10](), [pulley/src/interp.rs:28-31](), [pulley/src/interp.rs:145-149]()

## Abbreviations Table

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **AOT** | Ahead-of-Time | Compiling Wasm to native code before execution [crates/wasmtime/Cargo.toml:131-131](). |
| **JIT** | Just-in-Time | Compiling Wasm to native code at runtime. |
| **SSA** | Static Single Assignment | The form of Cranelift IR where each variable is assigned exactly once. |
| **WIT** | Wasm Interface Type | Interface definition language for the Component Model [crates/wasmtime/Cargo.toml:39-39](). |
| **MPK** | Memory Protection Keys | Hardware feature used by the pooling allocator for isolation [crates/wasmtime/Cargo.toml:168-168](). |
| **ISLE** | Instruction Selection Language | DSL for backend lowering [cranelift/codegen/src/isa/pulley_shared/lower.isle:1-10](). |
| **WASI** | WebAssembly System Interface | Standardized APIs for Wasm to interact with the host system [crates/wasi/src/lib.rs:1-10]().
| **Pulley** | Portable Bytecode Interpreter | A Wasmtime backend for interpreting bytecode [pulley/src/lib.rs:1-10]().

**Sources**: [crates/wasmtime/Cargo.toml:39-168](), [cranelift/codegen/src/isa/pulley_shared/lower.isle:1-10](), [crates/wasi/src/lib.rs:1-10](), [pulley/src/lib.rs:1-10]()