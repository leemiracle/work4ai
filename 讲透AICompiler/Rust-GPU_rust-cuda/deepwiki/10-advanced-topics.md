<!-- source: DeepWiki mcp.deepwiki.com · repo Rust-GPU/rust-cuda · page 10 Advanced Topics · fetched 2026-11-17 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp](crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp)
- [crates/rustc_codegen_nvvm/src/builder.rs](crates/rustc_codegen_nvvm/src/builder.rs)
- [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs](crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs)
- [crates/rustc_codegen_nvvm/src/intrinsic.rs](crates/rustc_codegen_nvvm/src/intrinsic.rs)
- [crates/rustc_codegen_nvvm/src/llvm.rs](crates/rustc_codegen_nvvm/src/llvm.rs)
- [guide/src/SUMMARY.md](guide/src/SUMMARY.md)
- [guide/src/cuda/gpu_computing.md](guide/src/cuda/gpu_computing.md)
- [guide/src/faq.md](guide/src/faq.md)
- [guide/src/guide/kernel_abi.md](guide/src/guide/kernel_abi.md)
- [guide/src/nvvm/README.md](guide/src/nvvm/README.md)
- [guide/src/nvvm/backends.md](guide/src/nvvm/backends.md)
- [guide/src/nvvm/debugging.md](guide/src/nvvm/debugging.md)
- [guide/src/nvvm/nvvm.md](guide/src/nvvm/nvvm.md)
- [guide/src/nvvm/ptxgen.md](guide/src/nvvm/ptxgen.md)
- [guide/src/nvvm/types.md](guide/src/nvvm/types.md)

</details>



This page covers complex internal mechanisms of the Rust-CUDA compiler backend intended for advanced users and contributors. Topics include the LLVM 7 FFI wrapper layer, CUDA address space handling, 128-bit integer emulation, intrinsic translation, and the linking pipeline. For an overview of the compiler backend architecture, see [Backend Architecture](#3.1). For information about using the compiler to build kernels, see [CudaBuilder API](#4.1).

## LLVM 7 FFI Wrapper Layer

The Rust-CUDA backend uses LLVM 7 (the version required by NVIDIA's libnvvm) through a custom C++ wrapper that bridges Rust FFI to the LLVM C++ API. The wrapper is necessary because LLVM 7 predates many modern LLVM C API features and requires specialized handling for typed pointers and fast-math flags.

### Code Entity Mapping: FFI Bridge

The following diagram maps the high-level FFI interaction between the Rust `Builder` and the underlying C++ `RustWrapper`.

```mermaid
graph TB
    subgraph "Rust Layer (crates/rustc_codegen_nvvm/src/)"
        Builder["Builder<'a, 'll, 'tcx><br/>builder.rs"]
        CodegenCx["CodegenCx<'ll, 'tcx><br/>context.rs"]
        LLVM_Mod["llvm.rs (FFI Definitions)"]
    end
    
    subgraph "FFI Boundary"
        RustFFI["extern C functions<br/>llvm.rs:690-1500"]
        WrapperFns["LLVMRust* functions<br/>RustWrapper.cpp"]
    end
    
    subgraph "C++ LLVM 7 Layer (rustc_llvm_wrapper/)"
        IRBuilder["llvm::IRBuilder"]
        Module["llvm::Module"]
        Context["llvm::Context"]
        Function["llvm::Function"]
    end
    
    Builder -->|"uses"| LLVM_Mod
    CodegenCx -->|"uses"| LLVM_Mod
    LLVM_Mod -.->|"calls"| WrapperFns
    
    WrapperFns -->|"LLVMRustSetFastMath"| IRBuilder
    WrapperFns -->|"LLVMRustBuildMemCpy"| IRBuilder
    WrapperFns -->|"LLVMRustGetFunctionType"| Function
```

**Key RustWrapper Functions**

| Function | Purpose | Location |
|----------|---------|----------|
| `LLVMRustGetFunctionType` | Retrieves the LLVM FunctionType from a Value | [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:71-74]() |
| `LLVMRustSetFastMath` | Enables fast-math flags on an instruction | [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:91-97]() |
| `LLVMRustBuildMemCpy` | Emits an LLVM memcpy with alignment | [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:112-128]() |
| `LLVMRustContextCreate` | Creates an LLVM context with name discarding | [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:190-195]() |

The wrapper handles LLVM 7 quirks like typed pointers. For example, when casting pointers, the backend must emit `addrspacecast` when address spaces differ.

**Sources:** [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:1-220](), [crates/rustc_codegen_nvvm/src/llvm.rs:1-1500](), [crates/rustc_codegen_nvvm/src/builder.rs:44-55]()

## CUDA Address Spaces

CUDA uses multiple address spaces for different memory types. The compiler must correctly annotate pointers and allocations with the appropriate address space.

### Address Space Mapping

| AddressSpace | NVVM AS | Memory Type | Characteristics |
|--------------|---------|-------------|-----------------|
| `AddressSpace::ZERO` | 0 | Generic/Local | Default, automatic variables |
| `AddressSpace(1)` | 1 | Global | Off-chip DRAM, large, slow |
| `AddressSpace(3)` | 3 | Shared | On-chip SRAM, block-local, fast |
| `AddressSpace(4)` | 4 | Constant | Read-only, cached, 64KB limit |

The `CodegenCx` selects the appropriate address space for statics based on mutability and attributes. For details, see [Address Spaces](#10.2).

**Sources:** [crates/rustc_codegen_nvvm/src/builder.rs:6-12](), [guide/src/guide/kernel_abi.md:133-138]()

## i128 Emulation on LLVM 7

LLVM 7 lacks native support for 128-bit integer operations. The backend emulates `i128` using vector types (`<2 x i64>`) and calls to compiler-builtins.

### Code Entity Mapping: i128 Emulation Flow

This diagram shows how the `Builder` dispatches `i128` operations to the emulation layer.

```mermaid
graph TB
    subgraph "Builder Dispatch"
        Imath["imath_builder_methods!<br/>builder.rs:134-148"]
        CheckI128["is_i128 check"]
    end
    
    subgraph "Emulation Logic"
        EmulateAdd["emulate_i128_add<br/>builder.rs"]
        EmulateZeros["emulate_i128_count_zeros<br/>intrinsic.rs:25-50"]
        IntrinsicCall["call_intrinsic<br/>compiler-builtins"]
    end
    
    subgraph "libdevice/compiler-rt"
        Multi3["__nvvm_multi3<br/>(128-bit multiply)"]
        DivTi3["__nvvm_divti3<br/>(128-bit divide)"]
    end
    
    Imath --> CheckI128
    CheckI128 -->|"is i128"| EmulateAdd
    CheckI128 -->|"is i128"| IntrinsicCall
    IntrinsicCall --> Multi3
    IntrinsicCall --> DivTi3
```

### Emulation Examples

**Simple operations** (add, sub, bitwise) use vector operations directly. **Complex operations** (multiplication, division) call compiler-builtins intrinsics like `__nvvm_multi3` or `__nvvm_divti3`.

**128-bit intrinsics** without LLVM 7 equivalents are emulated in `intrinsic.rs` [crates/rustc_codegen_nvvm/src/intrinsic.rs:25-81]():

```rust
match name {
    sym::ctlz | sym::cttz => {
        // LLVM 7.1 doesn't have llvm.ctlz.i128/llvm.cttz.i128
        let kind = if name == sym::ctlz { CountZerosKind::Leading } else { CountZerosKind::Trailing };
        b.emulate_i128_count_zeros(args[0].immediate(), kind, false)
    }
    sym::bswap => {
        // Emulate by swapping i64 halves and byte-swapping each
        b.emulate_i128_bswap(args[0].immediate())
    }
}
```

**Sources:** [crates/rustc_codegen_nvvm/src/builder.rs:134-148](), [crates/rustc_codegen_nvvm/src/intrinsic.rs:25-81](), [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs:78-85]()

## Intrinsic Translation System

Rust intrinsics must be translated to NVVM/libdevice equivalents. The backend maintains an `intrinsics_map` populated during context initialization.

### Intrinsic Categories

1.  **Simple Math**: Direct mapping to `__nv_*` functions (e.g., `sqrtf32` → `__nv_sqrtf`) [crates/rustc_codegen_nvvm/src/intrinsic.rs:162-212]().
2.  **Atomic Operations**: Emulated via `atomic_rmw` because LLVM 7 atomic loads are unsupported on GPU [crates/rustc_codegen_nvvm/src/intrinsic.rs:514-524]().
3.  **Saturating Arithmetic**: Manually implemented since LLVM 7 lacks saturating intrinsics [crates/rustc_codegen_nvvm/src/intrinsic.rs:85-160]().

**Sources:** [crates/rustc_codegen_nvvm/src/intrinsic.rs:85-212](), [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs:15-152]()

## Inline PTX Assembly

The backend supports Rust's `asm!` macro for inline PTX assembly. This is used for GPU-specific operations not expressible in standard Rust, such as warp-level primitives.

### Assembly Dialect

NVVM accepts PTX assembly in AT&T dialect. The `black_box` intrinsic is implemented using an empty inline assembly string with a memory clobber to prevent optimization [crates/rustc_codegen_nvvm/src/intrinsic.rs:565-597]().

For details, see [Inline Assembly](#10.4).

**Sources:** [crates/rustc_codegen_nvvm/src/intrinsic.rs:565-597](), [crates/rustc_codegen_nvvm/src/builder.rs:1025-1045]()

## Linking and Dead Code Elimination

After codegen, multiple LLVM modules must be linked. This process involves:
1.  **Merging**: Combining CGU modules and `libdevice`.
2.  **Internalization**: Marking non-kernel functions as `InternalLinkage` to enable DCE.
3.  **DCE**: Running Global Dead Code Elimination to reduce PTX size.

For details, see [Linking and Dead Code Elimination](#10.3).

**Sources:** [guide/src/nvvm/nvvm.md:43-58](), [crates/rustc_codegen_nvvm/src/llvm.rs:212-226]()

## Contributing to rust-cuda

Guidelines for contributing include requirements for LLVM 7 compatibility and specific testing procedures for the NVVM backend. For details, see [Contributing to rust-cuda](#10.5).

---

For details on specific subsystems:
- [LLVM Wrapper and FFI](#10.1) — RustWrapper.cpp: bridging Rust to LLVM 7 C++ API
- [Address Spaces](#10.2) — CUDA address space model
- [Linking and Dead Code Elimination](#10.3) — Module merging and optimization
- [Inline Assembly](#10.4) — Using `asm!` for PTX
- [Contributing to rust-cuda](#10.5) — Guidelines for contributors

---

