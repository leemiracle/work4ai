<!-- source: DeepWiki mcp.deepwiki.com · repo EmbarkStudios/rust-gpu · extra page Code Generation · fetched 2026-11-17 -->

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/rustc_codegen_spirv/src/builder/builder_methods.rs](crates/rustc_codegen_spirv/src/builder/builder_methods.rs)
- [crates/rustc_codegen_spirv/src/builder/mod.rs](crates/rustc_codegen_spirv/src/builder/mod.rs)
- [crates/rustc_codegen_spirv/src/builder_spirv.rs](crates/rustc_codegen_spirv/src/builder_spirv.rs)
- [crates/rustc_codegen_spirv/src/codegen_cx/mod.rs](crates/rustc_codegen_spirv/src/codegen_cx/mod.rs)

</details>



This document explains how the Rust-GPU code generation system translates Rust code into SPIR-V (Standard Portable Intermediate Representation - Vulkan) instructions. It focuses on the core components responsible for creating SPIR-V code from Rust's MIR (Mid-level Intermediate Representation).

For information about ABI translation between Rust and SPIR-V, refer to [ABI Translation](#3.1.1). For details on the linking process and optimization passes, see [Linker and Optimization](#3.1.3).

## Core Architecture

The code generation system follows a similar architecture to rustc's LLVM backend but adapted for SPIR-V target:

```mermaid
graph TD
    subgraph "Code Generation System"
        CodegenCx["CodegenCx<'tcx>"]
        Builder["Builder<'a, 'tcx>"]
        BuilderSpirv["BuilderSpirv<'tcx>"]
        TypeCache["TypeCache<'tcx>"]
        RspirvBuilder["rspirv::Builder"]
    end
    
    MIR["Rust MIR"] --> CodegenCx
    CodegenCx -- "creates" --> Builder
    CodegenCx -- "contains" --> BuilderSpirv
    CodegenCx -- "contains" --> TypeCache
    Builder -- "emits via" --> BuilderSpirv
    BuilderSpirv -- "wraps" --> RspirvBuilder
    CodegenCx -- "produces" --> SPIRVModule["SPIR-V Module"]
```

Sources: [crates/rustc_codegen_spirv/src/codegen_cx/mod.rs:38-86], [crates/rustc_codegen_spirv/src/builder/mod.rs:38-45]

## Key Components

### CodegenCx

The `CodegenCx` is the central context for code generation that maintains the state needed to translate Rust to SPIR-V:

```mermaid
classDiagram
    class CodegenCx {
        +tcx: TyCtxt<'tcx>
        +builder: BuilderSpirv<'tcx>
        +type_cache: TypeCache<'tcx>
        +instances: RefCell~FxHashMap~
        +function_parameter_values: RefCell~FxHashMap~
        +zombie_decorations: RefCell~FxHashMap~
        +emit_global() RefMut
        +lookup_type(ty) SpirvType
        +zombie_with_span(word, span, reason)
        +finalize_module() Module
    }
```

Sources: [crates/rustc_codegen_spirv/src/codegen_cx/mod.rs:38-86]

`CodegenCx` encapsulates:
- A reference to rustc's type context (`tcx`)
- The SPIR-V builder (`BuilderSpirv`)
- Type cache for SPIR-V type definitions
- Maps of instances, function parameters, and other state
- Error handling through the "zombie" system

It provides methods like:
- `emit_global()` - Emit global SPIR-V instructions
- `lookup_type()` - Access cached SPIR-V types
- `finalize_module()` - Produce the final SPIR-V module

### Builder

The `Builder` provides methods for constructing SPIR-V instructions:

```mermaid
classDiagram
    class Builder {
        +cx: &'a CodegenCx<'tcx>
        +cursor: BuilderCursor
        +current_fn: Function
        +basic_block: BasicBlock
        +current_span: Option~Span~
        +emit() RefMut~rspirv::Builder~
        +zombie(word, reason)
        +gep_help(ty, ptr, indices, is_inbounds)
        +span() Span
    }
```

Sources: [crates/rustc_codegen_spirv/src/builder/mod.rs:38-45], [crates/rustc_codegen_spirv/src/builder/builder_methods.rs:153-166]

`Builder` acts as:
- The primary interface for emitting SPIR-V instructions
- A cursor/pointer to the current function and basic block
- A context for tracking source spans and error reporting

It implements:
- The rustc `BuilderMethods` trait to integrate with the compiler
- Methods for all SPIR-V operations (arithmetic, control flow, memory access)

### BuilderSpirv

`BuilderSpirv` manages the rspirv `Builder` and maintains SPIR-V state:

```mermaid
classDiagram
    class BuilderSpirv {
        +builder: RefCell~Builder~
        +const_to_id: RefCell~FxHashMap~
        +id_to_const: RefCell~FxHashMap~
        +debug_file_cache: RefCell~FxHashMap~
        +enabled_capabilities: FxHashSet
        +enabled_extensions: FxHashSet
        +builder(cursor) RefMut~Builder~
        +def_constant_cx(ty, val, cx) SpirvValue
        +lookup_const(def) Option~SpirvConst~
        +finalize() Module
    }
```

Sources: [crates/rustc_codegen_spirv/src/builder_spirv.rs:416-515]

`BuilderSpirv`:
- Wraps rspirv's `Builder` which generates the actual SPIR-V module
- Manages constants and caches their IDs
- Handles debug information and source location
- Tracks enabled SPIR-V capabilities and extensions

## Value and Type Representation

SPIR-V values are represented by `SpirvValue`:

```mermaid
classDiagram
    class SpirvValue {
        +kind: SpirvValueKind
        +ty: Word
        +strip_ptrcasts() SpirvValue
        +const_fold_load(cx) Option~SpirvValue~
        +def(bx) Word
        +def_cx(cx) Word
    }
    
    class SpirvValueKind {
        <<enum>>
        +Def(Word)
        +IllegalConst(Word)
        +IllegalTypeUsed(Word)
        +FnAddr{function: Word}
        +LogicalPtrCast{...}
    }
    
    SpirvValue *-- SpirvValueKind
```

Sources: [crates/rustc_codegen_spirv/src/builder_spirv.rs:29-72], [crates/rustc_codegen_spirv/src/builder_spirv.rs:73-207]

Each `SpirvValue` contains:
- A kind (via `SpirvValueKind`) identifying what type of definition it is
- A type ID (`ty`) representing its SPIR-V type

`SpirvValueKind` variants:
- `Def` - A normal SPIR-V definition
- `IllegalConst` - A constant that can't be legally represented in SPIR-V
- `FnAddr` - A function pointer (address)
- `LogicalPtrCast` - A deferred pointer cast in the logical addressing model

## The Cursor System

The code generation system uses a cursor mechanism to manage where SPIR-V instructions are inserted:

```mermaid
flowchart TD
    subgraph "Cursor System"
        BuilderCursor["BuilderCursor {
          function: Option<usize>,
          block: Option<usize>
        }"]
        
        Builder["Builder instance"] -- "stores" --> BuilderCursor
        
        Builder -- "emit()" --> BorrowBuilder["Borrow rspirv::Builder"]
        BorrowBuilder -- "apply cursor" --> SetPosition["Set position in module"]
        SetPosition --> EmitInstructions["Emit instructions at position"]
    end
```

Sources: [crates/rustc_codegen_spirv/src/builder_spirv.rs:388-414], [crates/rustc_codegen_spirv/src/builder/mod.rs:46-52]

The cursor system enables:
- Multiple builders to work with the same module concurrently
- Different parts of the code to emit instructions at specific locations
- Switching between function definitions, basic blocks, and global scope

From the comments in the code:
> The LLVM module builder model assumes that there is a central module object, then, builder objects are created pointing at that central module object. Several of these builder objects can be live at the same time, mutating the central module object all at once.

Since rspirv works differently (with a single builder owning a module and cursor), this cursor system is used to emulate the LLVM model.

## Code Generation Process

The code generation process follows these steps:

```mermaid
flowchart TD
    A["Initialize CodegenCx"] --> B["Process Functions"]
    B --> C["Translate MIR to SPIR-V"]
    C --> D["Emit Global Declarations/Constants"]
    D --> E["Finalize SPIR-V Module"]
    
    subgraph "Function Translation"
        F["Create Function Declaration"] --> G["Create Basic Blocks"]
        G --> H["Translate MIR Statements"]
        H --> I["Generate Control Flow"]
    end
    
    C --> F
```

Sources: [crates/rustc_codegen_spirv/src/codegen_cx/mod.rs:88-138], [crates/rustc_codegen_spirv/src/builder/builder_methods.rs:720-747]

### Building Instructions

The `Builder` provides methods for emitting SPIR-V instructions, which are mostly defined in `builder_methods.rs`:

1. **Arithmetic operations**:
   ```rust
   fn add(&mut self, lhs: Self::Value, rhs: Self::Value) -> Self::Value
   fn sub(&mut self, lhs: Self::Value, rhs: Self::Value) -> Self::Value
   // and many more...
   ```

2. **Control flow**:
   ```rust
   fn br(&mut self, dest: Self::BasicBlock)
   fn cond_br(&mut self, cond: Self::Value, then_llbb: Self::BasicBlock, else_llbb: Self::BasicBlock)
   fn switch(&mut self, v: Self::Value, else_llbb: Self::BasicBlock, cases: impl Iterator<Item = (u128, Self::BasicBlock)>)
   ```

3. **Memory operations**:
   ```rust
   fn load(&mut self, ty: Self::Type, ptr: Self::Value, _align: Align) -> Self::Value
   fn store(&mut self, val: Self::Value, ptr: Self::Value, _align: Align)
   fn gep_help(&mut self, ty: Word, ptr: SpirvValue, indices: &[SpirvValue], is_inbounds: bool) -> SpirvValue
   ```

Sources: [crates/rustc_codegen_spirv/src/builder/builder_methods.rs:720-1304]

## Error Handling with "Zombies"

The "zombie" system is a unique error handling approach in rust-gpu:

```mermaid
flowchart TD
    A["Encounter Unrepresentable Construct"] --> B["Emit Instruction Anyway"]
    B --> C["Mark Instruction as Zombie"]
    C --> D["Continue Compilation"]
    D --> E["Linker Detects Zombies"]
    E --> F["Report Errors Only for Reachable Zombies"]
    E --> G["Strip Unreachable Zombies Silently"]
```

Sources: [crates/rustc_codegen_spirv/src/codegen_cx/mod.rs:172-199]

When invalid SPIR-V is encountered:
1. An approximation of the code is still emitted
2. The resulting SPIR-V ID is marked as a "zombie" with an error message
3. Compilation continues normally
4. Later, during linking, zombies in reachable code generate errors
5. Unreachable zombies are silently stripped from the binary

From the code comments:
> If something unrepresentable is encountered, we don't want to fail the compilation. Instead, we emit something bogus, and then mark the resulting ID as a "zombie". We continue compiling the rest of the crate, then, at the very end, anything that transitively references a zombie value is stripped from the binary.

This approach allows compilation to continue and only reports errors for code that would actually be executed.

## Module Finalization

When code generation is complete, the SPIR-V module is finalized:

```mermaid
flowchart LR
    A["CodegenCx.finalize_module()"] --> B["Get rspirv Builder's Module"]
    B --> C["Add Zombie Decorations"]
    C --> D["Return Final SPIR-V Module"]
    D --> E["Pass to Linker"]
```

Sources: [crates/rustc_codegen_spirv/src/codegen_cx/mod.rs:200-212]

Finalization:
1. Obtains the built module from the rspirv Builder
2. Adds decorations for zombie instructions to enable error reporting
3. Returns the complete SPIR-V module
4. The module is then passed to the linker for further processing and optimization

## Debugging & Diagnostics

The code generation system provides several debugging capabilities:

```mermaid
flowchart TD
    A["Debug Information"] --> B["Source Location Tracking"]
    A --> C["Module Dumping"]
    A --> D["Disassembly Options"]
    
    B --> B1["file_line_col_range_for_debuginfo()"]
    B --> B2["SetDebugSrcLoc Instructions"]
    
    C --> C1["dump_module()"]
    C --> C2["dump_module_str()"]
    
    D --> D1["Disassemble Functions"]
    D --> D2["Disassemble Entry Points"]
    D --> D3["Disassemble Globals"]
```

Sources: [crates/rustc_codegen_spirv/src/builder_spirv.rs:520-529], [crates/rustc_codegen_spirv/src/codegen_cx/mod.rs:605-712]

The system supports:
- Mapping Rust source spans to SPIR-V debug information
- Dumping the entire module to file or string for inspection
- Disassembling specific functions, entry points, or globals
- Command-line flags to control the level of debug information

These capabilities are essential for debugging and understanding the generated SPIR-V code.

---

