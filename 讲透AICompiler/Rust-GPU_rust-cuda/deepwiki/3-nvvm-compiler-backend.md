<!-- source: DeepWiki mcp.deepwiki.com · repo Rust-GPU/rust-cuda · page 3 NVVM Compiler Backend · fetched 2026-11-17 -->

# NVVM Compiler Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cuda_builder/src/lib.rs](crates/cuda_builder/src/lib.rs)
- [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp](crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp)
- [crates/rustc_codegen_nvvm/src/allocator.rs](crates/rustc_codegen_nvvm/src/allocator.rs)
- [crates/rustc_codegen_nvvm/src/back.rs](crates/rustc_codegen_nvvm/src/back.rs)
- [crates/rustc_codegen_nvvm/src/builder.rs](crates/rustc_codegen_nvvm/src/builder.rs)
- [crates/rustc_codegen_nvvm/src/const_ty.rs](crates/rustc_codegen_nvvm/src/const_ty.rs)
- [crates/rustc_codegen_nvvm/src/context.rs](crates/rustc_codegen_nvvm/src/context.rs)
- [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs](crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs)
- [crates/rustc_codegen_nvvm/src/intrinsic.rs](crates/rustc_codegen_nvvm/src/intrinsic.rs)
- [crates/rustc_codegen_nvvm/src/lib.rs](crates/rustc_codegen_nvvm/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/link.rs](crates/rustc_codegen_nvvm/src/link.rs)
- [crates/rustc_codegen_nvvm/src/llvm.rs](crates/rustc_codegen_nvvm/src/llvm.rs)
- [crates/rustc_codegen_nvvm/src/mono_item.rs](crates/rustc_codegen_nvvm/src/mono_item.rs)
- [crates/rustc_codegen_nvvm/src/nvvm.rs](crates/rustc_codegen_nvvm/src/nvvm.rs)
- [crates/rustc_codegen_nvvm/src/ty.rs](crates/rustc_codegen_nvvm/src/ty.rs)
- [rust-toolchain.toml](rust-toolchain.toml)

</details>



## Purpose and Scope

This page provides a deep dive into the `rustc_codegen_nvvm` compiler backend, which translates Rust code to PTX (Parallel Thread Execution) assembly for NVIDIA GPUs. The backend integrates with the Rust compiler (`rustc`) as a custom codegen backend and uses LLVM IR as an intermediate representation before feeding it to NVIDIA's `libnvvm` library for PTX generation.

For information about:
- Building and configuring GPU code, see [Build System](#4)
- Writing device-side GPU kernels, see [Device-Side Programming](#5)
- Host-side runtime execution, see [Host-Side Programming](#6)

## Overview

The NVVM compiler backend serves as a bridge between Rust's compiler infrastructure and NVIDIA's compilation toolchain. It intercepts the normal Rust compilation process and redirects it through a specialized path that generates GPU-compatible code.

**Key Design Constraints:**

- **LLVM 7 Requirement**: The backend primarily targets LLVM 7 bitcode because `libnvvm` expects this format for its input. While the project has added support for newer LLVM versions (like LLVM 19), the core integration remains focused on compatibility with the NVVM IR dialect. [crates/rustc_codegen_nvvm/src/nvvm.rs:46-51](), [crates/rustc_codegen_nvvm/src/llvm.rs:3-5]()
- **Typed Pointers**: Due to the LLVM 7 baseline, the backend handles typed pointers (e.g., `i32*` vs `i8*`), requiring extra casting logic compared to modern LLVM's opaque pointers. [crates/rustc_codegen_nvvm/src/ty.rs:128-158]()
- **No Exception Handling**: GPU code doesn't support standard Rust exceptions. The backend provides an empty `__rust_eh_personality` function to satisfy rustc requirements. [crates/rustc_codegen_nvvm/src/context.rs:122-129]()
- **Limited Standard Library**: Many Rust standard library features aren't available on the GPU. The backend uses `libdevice` and a custom `libintrinsics` to provide GPU-specific implementations of math and core operations. [crates/rustc_codegen_nvvm/src/nvvm.rs:17-18](), [crates/rustc_codegen_nvvm/src/nvvm.rs:130-131]()

The backend is implemented as a dynamically loaded library that rustc loads via the codegen-backend entry point. [crates/rustc_codegen_nvvm/src/lib.rs:84-97]()

Sources: [crates/rustc_codegen_nvvm/src/lib.rs:1-121](), [rust-toolchain.toml:1-4](), [crates/rustc_codegen_nvvm/src/context.rs:122-129](), [crates/rustc_codegen_nvvm/src/nvvm.rs:1-131]()

## Backend Architecture

```mermaid
graph TB
    subgraph "Rustc Compilation Pipeline"
        MIR["MIR<br/>(Mid-level IR)"]
        Backend["NvvmCodegenBackend"]
    end
    
    subgraph "NVVM Backend Core"
        CodegenCx["CodegenCx<br/>Compilation Context"]
        Builder["Builder<br/>LLVM IR Generator"]
        LlvmMod["LlvmMod<br/>LLVM Module Wrapper"]
    end
    
    subgraph "LLVM Infrastructure"
        LLVMContext["llvm::Context"]
        LLVMModule["llvm::Module"]
        LLVMBuilder["llvm::Builder"]
    end
    
    subgraph "Supporting Systems"
        TypeSystem["Type System<br/>LayoutLlvmExt"]
        Intrinsics["Intrinsics Map<br/>LLVM/NVVM Functions"]
        DebugInfo["Debug Info<br/>DWARF Generation"]
        Attributes["Attributes<br/>NVVM Metadata"]
    end
    
    MIR -->|codegen_crate| Backend
    Backend -->|creates| CodegenCx
    CodegenCx -->|contains| LlvmMod
    CodegenCx -->|uses| TypeSystem
    CodegenCx -->|uses| Intrinsics
    CodegenCx -->|uses| DebugInfo
    
    Builder -->|builds with| CodegenCx
    Builder -->|generates IR via| LLVMBuilder
    
    LlvmMod -->|wraps| LLVMContext
    LlvmMod -->|wraps| LLVMModule
    
    TypeSystem -->|queries| CodegenCx
    Attributes -->|applies to| LLVMModule
```

**Diagram: Backend Architecture - Core Components**

The backend architecture consists of three main layers:

1. **Backend Entry Point** (`NvvmCodegenBackend`): Implements rustc's `CodegenBackend` trait. [crates/rustc_codegen_nvvm/src/lib.rs:100-105]()
2. **Compilation Context** (`CodegenCx`): Maintains state during compilation of a codegen unit. [crates/rustc_codegen_nvvm/src/context.rs:48-108]()
3. **IR Generation** (`Builder`): Generates LLVM IR instructions. [crates/rustc_codegen_nvvm/src/builder.rs:44-47]()

Sources: [crates/rustc_codegen_nvvm/src/lib.rs:84-213](), [crates/rustc_codegen_nvvm/src/context.rs:48-108](), [crates/rustc_codegen_nvvm/src/builder.rs:44-132]()

### CodegenCx: The Compilation Context

`CodegenCx` is the central data structure that maintains all state needed during compilation of a single codegen unit (CGU).

```mermaid
graph LR
    CodegenCx["CodegenCx<'ll, 'tcx>"]
    
    CodegenCx -->|"llcx"| LLVMContext["&'ll llvm::Context"]
    CodegenCx -->|"llmod"| LLVMModule["&'ll llvm::Module"]
    CodegenCx -->|"lltypes"| TypeMap["lltypes (Rust→LLVM types)"]
    CodegenCx -->|"instances"| InstanceMap["RefCell<FxHashMap<Instance, Value>>"]
    CodegenCx -->|"intrinsics_map"| IntrinsicsMap["RefCell<FxHashMap<&str, (Vec<Type>, Type)>>"]
    CodegenCx -->|"dbg_cx"| DebugContext["Option<CodegenUnitDebugContext>"]
    CodegenCx -->|"symbols"| Symbols["Symbols (kernel, nvvm_internal, etc.)"]
```

**Diagram: CodegenCx Structure**

Key components of `CodegenCx`:
- **LLVM Module Management**: Holds references to `llmod` and `llcx`. [crates/rustc_codegen_nvvm/src/context.rs:51-52]()
- **Type Caching**: Maps Rust types and variants to LLVM types in `lltypes`. [crates/rustc_codegen_nvvm/src/context.rs:81]()
- **Instance Tracking**: Maps MIR function instances to LLVM function values in `instances`. [crates/rustc_codegen_nvvm/src/context.rs:56]()
- **Intrinsics Registry**: Maintains `intrinsics_map` for available but undeclared functions and `intrinsics` for active ones. [crates/rustc_codegen_nvvm/src/context.rs:89-91]()

Sources: [crates/rustc_codegen_nvvm/src/context.rs:48-108]()

### Builder: LLVM IR Generation

The `Builder` is responsible for generating LLVM IR instructions. It wraps an `llvm::Builder` and implements various rustc `BuilderMethods`. [crates/rustc_codegen_nvvm/src/builder.rs:44-47]()

```mermaid
graph TB
    Builder["Builder<'a, 'll, 'tcx>"]
    BuilderMethods["BuilderMethods Trait"]
    IntrinsicMethods["IntrinsicCallBuilderMethods Trait"]
    AsmMethods["AsmBuilderMethods Trait"]
    DebugMethods["CoverageInfoBuilderMethods Trait"]
    
    Builder -.implements.-> BuilderMethods
    Builder -.implements.-> IntrinsicMethods
    Builder -.implements.-> AsmMethods
    Builder -.implements.-> DebugMethods
    
    BuilderMethods -->|"ret_void(), br(), cond_br()"| ControlFlow["Control Flow"]
    BuilderMethods -->|"add(), mul(), icmp()"| Arithmetic["Arithmetic/Logic"]
    BuilderMethods -->|"load(), store(), alloca()"| Memory["Memory Operations"]
    
    IntrinsicMethods -->|"call_intrinsic()"| LLVMIntrinsics["LLVM/NVVM Intrinsics"]
    
    AsmMethods -->|"codegen_inline_asm()"| InlineAsm["Inline PTX Assembly"]
```

**Diagram: Builder Methods Organization**

The `Builder` handles complex operations such as:
- **i128 Emulation**: Intercepts arithmetic on 128-bit integers to use vector-based emulation. [crates/rustc_codegen_nvvm/src/builder.rs:135-148]()
- **Intrinsic Translation**: Maps Rust intrinsics like `sqrtf32` to NVVM-specific `__nv_sqrtf`. [crates/rustc_codegen_nvvm/src/intrinsic.rs:162-182]()

Sources: [crates/rustc_codegen_nvvm/src/builder.rs:1-226](), [crates/rustc_codegen_nvvm/src/intrinsic.rs:25-81]()

## Compilation Flow

The compilation process concludes in the `codegen_bitcode_modules` function, which merges generated bitcode and invokes `libnvvm`. [crates/rustc_codegen_nvvm/src/nvvm.rs:69-74]()

1. **Merging**: LLVM modules from different CGUs are merged into a single module. [crates/rustc_codegen_nvvm/src/nvvm.rs:94]()
2. **Passes**: Runs internalization and Dead Code Elimination (DCE) passes to prune unused code before PTX generation. [crates/rustc_codegen_nvvm/src/nvvm.rs:96-97]()
3. **Dependency Injection**: Adds `libdevice` and `libintrinsics` bitcode to the `NvvmProgram`. [crates/rustc_codegen_nvvm/src/nvvm.rs:130-131]()
4. **Verification**: Invokes `prog.verify()` to ensure IR validity before compilation. [crates/rustc_codegen_nvvm/src/nvvm.rs:144-148]()
5. **PTX Generation**: Calls `prog.compile()` with user-specified `NvvmOption` (architecture, FTZ, etc.). [crates/rustc_codegen_nvvm/src/nvvm.rs:170-176]()

Sources: [crates/rustc_codegen_nvvm/src/nvvm.rs:69-179]()

## LLVM Interop

The backend interfaces with LLVM through a custom FFI layer in `llvm.rs` and a C++ shim `RustWrapper.cpp`. [crates/rustc_codegen_nvvm/src/llvm.rs:1-7]()

Key interop features:
- **Custom FFI**: Avoids `llvm-sys` to prevent version conflicts with rustc's internal LLVM. [crates/rustc_codegen_nvvm/src/llvm.rs:3-5]()
- **Target Machine**: Created via `llvm::create_target_machine` using the NVPTX triple. [crates/rustc_codegen_nvvm/src/back.rs:106-121]()
- **Optimization Mapping**: Rust optimization levels are mapped to LLVM levels (e.g., `OptLevel::Aggressive` to `CodeGenOptLevel::Aggressive`). [crates/rustc_codegen_nvvm/src/back.rs:38-53]()

Sources: [crates/rustc_codegen_nvvm/src/llvm.rs:1-125](), [crates/rustc_codegen_nvvm/src/back.rs:78-128]()

## Key Subsystems Overview

The NVVM backend contains several specialized subsystems, each documented in detail in child pages:

| Subsystem | Page | Description |
|-----------|------|-------------|
| **Backend Architecture** | [Backend Architecture](#3.1) | Detailed structure of `CodegenCx` and its integration with rustc queries. |
| **LLVM IR Generation** | [LLVM IR Generation](#3.2) | Implementation of `BuilderMethods` for generating NVPTX-compatible IR. |
| **Type System** | [Type System and Layouts](#3.3) | Mapping Rust types to LLVM, including `LayoutLlvmExt` and address space handling. |
| **Intrinsics** | [Intrinsics and Special Operations](#3.4) | Mapping Rust math and atomic intrinsics to `libdevice` and NVVM. |
| **i128 Emulation** | [i128 Emulation](#3.5) | Emulating 128-bit integers using `<2 x i64>` vectors for LLVM 7 compatibility. |
| **Debug Information** | [Debug Information Generation](#3.6) | Generating DWARF metadata for GPU kernels. |
| **Attributes & Metadata** | [Attributes and Metadata](#3.7) | Handling `#[kernel]` and other NVVM-specific function attributes. |

### Special Considerations

**i128 Operations**: Since LLVM 7's NVPTX target lacks native i128 support, the backend emulates these via vector transformations. [crates/rustc_codegen_nvvm/src/intrinsic.rs:25-81]()

**Address Spaces**: The backend must track CUDA address spaces (Global, Shared, Constant, Local). Constant memory is specifically monitored to ensure it doesn't exceed the 64KB hardware limit. [crates/rustc_codegen_nvvm/src/context.rs:41-46]()

**Target Features**: The backend synthesizes `target_feature` attributes (like `compute_70`) based on the selected architecture, enabling conditional compilation in Rust code. [crates/rustc_codegen_nvvm/src/lib.rs:135-155]()

Sources: [crates/rustc_codegen_nvvm/src/context.rs:41-46](), [crates/rustc_codegen_nvvm/src/lib.rs:135-155](), [crates/rustc_codegen_nvvm/src/intrinsic.rs:25-81]()

---

