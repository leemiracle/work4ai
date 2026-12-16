<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasmtime · page 4 Compilation System · fetched 2026-11-17 -->

# Compilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/Cargo.toml](cranelift/Cargo.toml)
- [cranelift/bforest/Cargo.toml](cranelift/bforest/Cargo.toml)
- [cranelift/codegen/Cargo.toml](cranelift/codegen/Cargo.toml)
- [cranelift/codegen/meta/Cargo.toml](cranelift/codegen/meta/Cargo.toml)
- [cranelift/entity/Cargo.toml](cranelift/entity/Cargo.toml)
- [cranelift/filetests/Cargo.toml](cranelift/filetests/Cargo.toml)
- [cranelift/frontend/Cargo.toml](cranelift/frontend/Cargo.toml)
- [cranelift/module/Cargo.toml](cranelift/module/Cargo.toml)
- [cranelift/native/Cargo.toml](cranelift/native/Cargo.toml)
- [cranelift/reader/Cargo.toml](cranelift/reader/Cargo.toml)
- [cranelift/serde/Cargo.toml](cranelift/serde/Cargo.toml)
- [cranelift/umbrella/Cargo.toml](cranelift/umbrella/Cargo.toml)
- [crates/cranelift/src/alias_region.rs](crates/cranelift/src/alias_region.rs)
- [crates/cranelift/src/bounds_checks.rs](crates/cranelift/src/bounds_checks.rs)
- [crates/cranelift/src/compiler.rs](crates/cranelift/src/compiler.rs)
- [crates/cranelift/src/debug.rs](crates/cranelift/src/debug.rs)
- [crates/cranelift/src/func_environ.rs](crates/cranelift/src/func_environ.rs)
- [crates/cranelift/src/func_environ/gc.rs](crates/cranelift/src/func_environ/gc.rs)
- [crates/cranelift/src/lib.rs](crates/cranelift/src/lib.rs)
- [crates/cranelift/src/obj.rs](crates/cranelift/src/obj.rs)
- [crates/cranelift/src/translate/code_translator.rs](crates/cranelift/src/translate/code_translator.rs)
- [crates/cranelift/src/translate/func_translator.rs](crates/cranelift/src/translate/func_translator.rs)
- [crates/environ/src/builtin.rs](crates/environ/src/builtin.rs)
- [crates/environ/src/component/vmcomponent_offsets.rs](crates/environ/src/component/vmcomponent_offsets.rs)
- [crates/environ/src/vmoffsets.rs](crates/environ/src/vmoffsets.rs)
- [crates/environ/src/vmtypes.rs](crates/environ/src/vmtypes.rs)
- [crates/wasmtime/src/runtime/vm/vmcontext.rs](crates/wasmtime/src/runtime/vm/vmcontext.rs)

</details>



The compilation system transforms WebAssembly bytecode into executable machine code through a configurable multi-stage pipeline. Wasmtime supports both Just-In-Time (JIT) and Ahead-Of-Time (AOT) compilation modes and provides three compilation backends with different trade-offs:

- **Cranelift**: Optimizing compiler producing high-performance native code.
- **Winch**: Fast baseline compiler for rapid compilation.
- **Pulley**: Portable bytecode interpreter for platforms without native code generation.

The compilation system is orchestrated by the `Compiler` trait [crates/cranelift/src/compiler.rs:79-89](), which abstracts over the backends. The primary entry point for Cranelift-based compilation is the `Compiler` struct in `wasmtime-cranelift` [crates/cranelift/src/compiler.rs:79-89](), which manages compilation contexts and target ISA configurations.

This page provides an overview of the compilation pipeline, backend selection, and compilation modes. For detailed information about specific backends, see:
- [Cranelift Compiler](#4.1) — Overview of Cranelift as the optimizing compiler backend, its role in Wasmtime, and key design principles.
- [Winch Baseline Compiler](#4.2) — Document Winch's single-pass compilation approach, visitor pattern, direct emission strategy, and performance characteristics.
- [Pulley Bytecode Interpreter](#4.3) — Explain Pulley as a portable interpreter backend, bytecode format, instruction encoding, and use cases for non-JIT environments.
- [WebAssembly Translation](#4.4) — Document the translation from WebAssembly to Cranelift IR, module environment, function translation, and validation.

## Compilation Pipeline Overview

The compilation system transforms WebAssembly through several distinct stages, from binary input to executable code stored in an in-memory object file.

### High-Level Compilation Flow

**Module Compilation Stages**

```mermaid
graph TD
    WasmBytes["WebAssembly Binary"] --> Parser["wasmparser::Parser"]
    Parser --> Validator["wasmparser::Validator"]
    Validator --> FuncTranslator["FuncTranslator::translate"]
    
    FuncTranslator --> CLIF["Cranelift IR (ir::Function)"]
    CLIF --> Context["cranelift_codegen::Context"]
    
    Context --> Optimize["Context::optimize"]
    Optimize --> ISACompile["TargetIsa::compile_function"]
    
    ISACompile --> CompiledCode["CompiledCode"]
    CompiledCode --> ObjectModule["ObjectModule (cranelift_object)"]
    
    ObjectModule --> ELF["In-memory ELF (.text, .rodata)"]
```

Sources: [crates/cranelift/src/compiler.rs:55-62](), [cranelift/codegen/src/context.rs:151-190](), [cranelift/object/src/backend.rs:27-37]()

The pipeline begins with translation from WebAssembly to Cranelift IR (CLIF) via `FuncTranslator` [crates/cranelift/src/compiler.rs:67](). This IR is then held in a `Context` [cranelift/codegen/src/context.rs:40-58](), which drives optimization and machine-code lowering. Finally, the `ObjectModule` from the `cranelift-object` crate [cranelift/object/src/backend.rs:1-37]() collects the compiled functions into a standard binary format.

### Compiler Context and State

**Compiler Context Relationships**

```mermaid
graph TD
    Compiler["wasmtime_cranelift::Compiler"] --> MutexContexts["Mutex<Vec<CompilerContext>>"]
    MutexContexts --> ContextEntry["CompilerContext"]
    
    ContextEntry --> FuncTranslator["FuncTranslator"]
    ContextEntry --> CodegenContext["cranelift_codegen::Context"]
    
    CodegenContext --> IRFunc["ir::Function"]
    CodegenContext --> CFG["ControlFlowGraph"]
    CodegenContext --> DomTree["DominatorTree"]
```

Sources: [crates/cranelift/src/compiler.rs:55-81](), [cranelift/codegen/src/context.rs:40-58]()

To avoid repeated allocations, Wasmtime reuses `CompilerContext` structures [crates/cranelift/src/compiler.rs:55-62](). Each context contains a `FuncTranslator` for Wasm-to-IR conversion and a `cranelift_codegen::Context` [cranelift/codegen/src/context.rs:40-58]() for the heavy lifting of optimization and lowering.

## Compilation Modes

Wasmtime supports two distinct compilation modes: Just-In-Time (JIT) and Ahead-Of-Time (AOT).

### JIT Compilation
In JIT mode, WebAssembly is compiled to machine code at runtime. The `JITModule` [cranelift/jit/src/backend.rs:169-178]() manages the emission of code directly into executable memory. It uses a `JITMemoryProvider` [cranelift/jit/src/backend.rs:33]() to allocate pages that are then made executable.

### AOT Compilation
In AOT mode, WebAssembly is compiled to an object file (typically with a `.cwasm` extension) which is later loaded. The `ObjectBuilder` [cranelift/object/src/backend.rs:27-37]() handles the creation of these binary artifacts, supporting formats like ELF, Mach-O, and COFF depending on the target triple [cranelift/object/src/backend.rs:53-70]().

## Backend Selection

The choice of backend impacts compilation speed and runtime performance.

### Cranelift (Optimizing)
The default backend. It uses a sophisticated pipeline including:
- **Legalization**: Transforming high-level IR into instructions supported by the target ISA [cranelift/codegen/src/context.rs:176]().
- **Optimization**: Passes like E-graphs, constant folding, and unreachable code elimination [cranelift/codegen/src/context.rs:180-187]().
- **Regalloc**: High-performance register allocation via `regalloc2` [cranelift/codegen/Cargo.toml:42]().

For details, see [Cranelift Compiler](#4.1).

### Winch (Baseline)
Winch is designed for high compilation throughput. It avoids complex IR optimizations and uses a single-pass approach to emit machine code. It is currently implemented for x64 and AArch64 [crates/cranelift/src/lib.rs:182-188]().

For details, see [Winch Baseline Compiler](#4.2).

### Pulley (Interpreter)
Pulley is used for portable execution. When the target is Pulley, Cranelift emits special relocations and opcodes like `call_indirect_host` to transition between the interpreter and host native code [crates/cranelift/src/compiler.rs:151-171](). The `pulley` feature in `cranelift-codegen` enables the Pulley backend [cranelift/codegen/Cargo.toml:98-103]().

For details, see [Pulley Bytecode Interpreter](#4.3).

## Binary Emission and Relocations

Once a function is compiled, it produces a `CompiledCode` object [cranelift/codegen/src/context.rs:54](). This contains the raw machine code bytes and a set of `Reloc` entries [cranelift/codegen/src/binemit/mod.rs:22-141]().

**Common Relocation Kinds**
| Kind | Description |
|------|-------------|
| `Abs8` | Absolute 8-byte address [cranelift/codegen/src/binemit/mod.rs:25]() |
| `X86PCRel4` | x86 PC-relative 4-byte offset [cranelift/codegen/src/binemit/mod.rs:27-28]() |
| `Arm64Call` | AArch64 call target (26-bit immediate) [cranelift/codegen/src/binemit/mod.rs:41-44]() |
| `PulleyPcRel` | Pulley-specific PC-relative offset [cranelift/codegen/src/binemit/mod.rs:134-135]() |

The `ModuleReloc` struct [cranelift/module/src/module.rs:26-36]() bridges the gap between raw machine relocations and module-level symbols like functions (`FuncId`) or data objects (`DataId`).

Sources: [cranelift/codegen/src/binemit/mod.rs:22-141](), [cranelift/module/src/module.rs:26-36](), [crates/cranelift/src/compiler.rs:151-190]()

---

