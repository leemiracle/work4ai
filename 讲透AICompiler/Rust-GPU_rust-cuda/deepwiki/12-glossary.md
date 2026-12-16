<!-- source: DeepWiki mcp.deepwiki.com · repo Rust-GPU/rust-cuda · page 12 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer.json](.devcontainer.json)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [crates/cuda_std/src/atomic.rs](crates/cuda_std/src/atomic.rs)
- [crates/cuda_std/src/atomic/intrinsics.rs](crates/cuda_std/src/atomic/intrinsics.rs)
- [crates/cuda_std/src/atomic/mid.rs](crates/cuda_std/src/atomic/mid.rs)
- [crates/cuda_std/src/lib.rs](crates/cuda_std/src/lib.rs)
- [crates/cuda_std/src/thread.rs](crates/cuda_std/src/thread.rs)
- [crates/cust/CHANGELOG.md](crates/cust/CHANGELOG.md)
- [crates/cust/Cargo.toml](crates/cust/Cargo.toml)
- [crates/cust/src/memory/mod.rs](crates/cust/src/memory/mod.rs)
- [crates/gpu_rand/src/lib.rs](crates/gpu_rand/src/lib.rs)
- [crates/nvvm/src/lib.rs](crates/nvvm/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/allocator.rs](crates/rustc_codegen_nvvm/src/allocator.rs)
- [crates/rustc_codegen_nvvm/src/const_ty.rs](crates/rustc_codegen_nvvm/src/const_ty.rs)
- [crates/rustc_codegen_nvvm/src/context.rs](crates/rustc_codegen_nvvm/src/context.rs)
- [crates/rustc_codegen_nvvm/src/init.rs](crates/rustc_codegen_nvvm/src/init.rs)
- [crates/rustc_codegen_nvvm/src/lib.rs](crates/rustc_codegen_nvvm/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/mono_item.rs](crates/rustc_codegen_nvvm/src/mono_item.rs)
- [crates/rustc_codegen_nvvm/src/ty.rs](crates/rustc_codegen_nvvm/src/ty.rs)
- [guide/src/SUMMARY.md](guide/src/SUMMARY.md)
- [guide/src/cuda/gpu_computing.md](guide/src/cuda/gpu_computing.md)
- [guide/src/faq.md](guide/src/faq.md)
- [guide/src/guide/compute_capabilities.md](guide/src/guide/compute_capabilities.md)
- [guide/src/guide/kernel_abi.md](guide/src/guide/kernel_abi.md)
- [guide/src/introduction.md](guide/src/introduction.md)
- [guide/src/nvvm/README.md](guide/src/nvvm/README.md)
- [guide/src/nvvm/backends.md](guide/src/nvvm/backends.md)
- [guide/src/nvvm/debugging.md](guide/src/nvvm/debugging.md)
- [guide/src/nvvm/nvvm.md](guide/src/nvvm/nvvm.md)
- [guide/src/nvvm/ptxgen.md](guide/src/nvvm/ptxgen.md)
- [guide/src/nvvm/types.md](guide/src/nvvm/types.md)
- [rust-toolchain.toml](rust-toolchain.toml)
- [tests/compiletests/Cargo.toml](tests/compiletests/Cargo.toml)
- [tests/compiletests/README.md](tests/compiletests/README.md)
- [tests/compiletests/src/main.rs](tests/compiletests/src/main.rs)
- [tests/compiletests/ui/lang/compile_fail.stderr](tests/compiletests/ui/lang/compile_fail.stderr)
- [xtask/Cargo.toml](xtask/Cargo.toml)

</details>



This page provides definitions for terms, abbreviations, and domain-specific concepts used throughout the Rust-CUDA codebase. It serves as a technical reference for engineers onboarding to the project.

## Core Concepts

### NVVM (NVIDIA Virtual Machine)
The compiler backend infrastructure provided by NVIDIA. In this project, `libnvvm` is used to translate a subset of LLVM IR into PTX (Parallel Thread Execution) code.
*   **Code Pointer**: The `nvvm` crate provides safe bindings to this library [crates/nvvm/src/lib.rs:1-12]().
*   **Implementation**: `rustc_codegen_nvvm` acts as a `rustc` backend that generates LLVM IR compatible with NVVM's constraints [crates/rustc_codegen_nvvm/src/lib.rs:85-108]().

### PTX (Parallel Thread Execution)
A low-level virtual machine and instruction set architecture (ISA) used by NVIDIA GPUs. Rust code is ultimately compiled to PTX before being loaded onto the GPU.
*   **Code Pointer**: PTX assembly can be used directly via `asm!` in `cuda_std` [crates/cuda_std/src/atomic/intrinsics.rs:9-11]().

### Compute Capability
An architecture version number (e.g., `compute_70`, `compute_80`) that defines the features supported by a specific NVIDIA GPU hardware generation.
*   **Code Pointer**: Architectures are defined in the `NvvmArch` enum [crates/nvvm/src/lib.rs:145-153]().
*   **Build System**: `CudaBuilder` uses these to target specific hardware [tests/compiletests/src/main.rs:15-19]().

---

## Codebase Entities

### CodegenCx (Codegen Context)
The primary state container for the `rustc_codegen_nvvm` backend. It holds references to the LLVM module, context, and caches for types and constants.
*   **Code Pointer**: [crates/rustc_codegen_nvvm/src/context.rs:48-108]().

### cust (CUDA Rust)
The high-level host-side library for managing CUDA contexts, memory, and kernel launches. It is a reboot of the `rustacuda` project.
*   **Code Pointer**: [crates/cust/src/lib.rs]().
*   **Memory Management**: Handles `DeviceBox`, `DeviceBuffer`, and `UnifiedMemory` [crates/cust/src/memory/mod.rs:6-29]().

### cuda_std
The "standard library" for GPU device code. It provides Rust-friendly wrappers over PTX intrinsics and math functions.
*   **Code Pointer**: [crates/cuda_std/src/lib.rs:1-22]().

### DeviceCopy
A marker trait (and derive macro) indicating that a type is safe to be copied between the host and the GPU (i.e., it is "Plain Old Data" and contains no host-side pointers).
*   **Code Pointer**: Defined in `cust_core` and re-exported by `cust` [crates/cust/src/memory/mod.rs:95-97]().

---

## Technical Jargon & Abbreviations

| Term | Definition |
| :--- | :--- |
| **CTA** | Cooperative Thread Array. The PTX term for a **Thread Block**. |
| **Grid** | A collection of Thread Blocks launched together in a single kernel execution [crates/cuda_std/src/thread.rs:32-35](). |
| **Warp** | A group of 32 threads that execute in SIMT (Single Instruction, Multiple Thread) fashion [crates/cuda_std/src/thread.rs:74](). |
| **RAUW** | Replace All Uses With. An LLVM operation used during codegen to update references to globals or constants [crates/rustc_codegen_nvvm/src/context.rs:67-71](). |
| **HtoD / DtoH** | Host-to-Device and Device-to-Host memory transfers [crates/cust/CHANGELOG.md:78-80](). |
| **Unified Memory** | Memory addressable by both CPU and GPU, managed by the driver [crates/cust/src/memory/mod.rs:15-24](). |

---

## System Data Flow

The following diagram illustrates the transformation of Rust source code into executable GPU kernels.

**Rust-CUDA Compilation Pipeline**
```mermaid
graph TD
    subgraph "Host Space (Rust Toolchain)"
        RS["Rust Source (.rs)"] -- "rustc + rustc_codegen_nvvm" --> LLVM["LLVM IR (Subset)"]
        LLVM -- "libnvvm (NVIDIA)" --> PTX["PTX Assembly"]
    end

    subgraph "Runtime Space (cust)"
        PTX -- "Module::from_ptx" --> MOD["CUmodule"]
        MOD -- "Function::launch" --> KERNEL["GPU Execution"]
    end

    subgraph "Code Entities"
        RS_PTR["crates/cuda_std"]
        BACKEND["crates/rustc_codegen_nvvm"]
        NVVM_WRAP["crates/nvvm"]
        CUST_PTR["crates/cust"]
    end

    RS -.-> RS_PTR
    LLVM -.-> BACKEND
    PTX -.-> NVVM_WRAP
    MOD -.-> CUST_PTR
```
**Sources**: [crates/rustc_codegen_nvvm/src/lib.rs:85-108](), [crates/nvvm/src/lib.rs:1-2]()

---

## Memory Hierarchy Mapping

This diagram maps Rust types in the `cust` and `cuda_std` crates to their physical locations and CUDA concepts.

**Memory Type Association**
```mermaid
graph LR
    subgraph "Host Memory"
        LB["LockedBuffer<T>"] -- "Pinned" --> RAM["Host RAM"]
    end

    subgraph "Device Memory"
        DB["DeviceBuffer<T>"] -- "Global Mem" --> VRAM["GPU VRAM"]
        DS["shared_array!"] -- "Shared Mem" --> SM["SRAM (Per Block)"]
    end

    subgraph "Unified Space"
        UB["UnifiedBuffer<T>"] -- "Managed" --> MG["Managed Memory"]
    end

    MG -.-> RAM
    MG -.-> VRAM
```
**Sources**: [crates/cust/src/memory/mod.rs:6-58](), [crates/cuda_std/src/lib.rs:47-48]()

---

## Compiler Internal Types

The `rustc_codegen_nvvm` backend uses several internal structures to map Rust semantics to NVVM requirements.

### Address Spaces
CUDA uses specific integer IDs for memory segments. The backend must map Rust pointers to these during LLVM IR generation.
*   **Generic**: 0
*   **Global**: 1
*   **Shared**: 3
*   **Constant**: 4
*   **Local**: 5
*   **Code Pointer**: [crates/rustc_codegen_nvvm/src/context.rs:13-14]().

### i128 Emulation
Since older LLVM versions (like LLVM 7 used by NVVM) do not natively support 128-bit integers effectively for PTX, the backend emulates them using vector types.
*   **Implementation**: `remapped_integer_args` maps `i128` to `<2 x i64>` [crates/rustc_codegen_nvvm/src/context.rs:61-65]().

**Sources**: [crates/rustc_codegen_nvvm/src/context.rs:48-108](), [crates/rustc_codegen_nvvm/src/ty.rs:5-9]()