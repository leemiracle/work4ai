<!-- source: DeepWiki mcp.deepwiki.com · repo vosen/ZLUDA · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/rocm_setup_build.sh](.github/workflows/rocm_setup_build.sh)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [cuda_types/Cargo.toml](cuda_types/Cargo.toml)
- [cuda_types/src/cusparse.rs](cuda_types/src/cusparse.rs)
- [cuda_types/src/dark_api.rs](cuda_types/src/dark_api.rs)
- [dark_api/Cargo.toml](dark_api/Cargo.toml)
- [dark_api/src/fatbin.rs](dark_api/src/fatbin.rs)
- [dark_api/src/lib.rs](dark_api/src/lib.rs)
- [detours-sys/build.rs](detours-sys/build.rs)
- [geekbench.svg](geekbench.svg)
- [ptx/Cargo.toml](ptx/Cargo.toml)
- [ptx/lib/zluda_ptx_impl.bc](ptx/lib/zluda_ptx_impl.bc)
- [ptx/lib/zluda_ptx_impl.cpp](ptx/lib/zluda_ptx_impl.cpp)
- [ptx/src/lib.rs](ptx/src/lib.rs)
- [ptx/src/pass/insert_post_saturation.rs](ptx/src/pass/insert_post_saturation.rs)
- [ptx/src/pass/instruction_mode_to_global_mode/mod.rs](ptx/src/pass/instruction_mode_to_global_mode/mod.rs)
- [ptx/src/pass/llvm/emit.rs](ptx/src/pass/llvm/emit.rs)
- [ptx/src/pass/mod.rs](ptx/src/pass/mod.rs)
- [ptx/src/pass/replace_instructions_with_functions.rs](ptx/src/pass/replace_instructions_with_functions.rs)
- [ptx/src/test/mod.rs](ptx/src/test/mod.rs)
- [ptx/src/test/spirv_run/mod.rs](ptx/src/test/spirv_run/mod.rs)
- [ptx_parser/src/ast.rs](ptx_parser/src/ast.rs)
- [ptx_parser/src/lib.rs](ptx_parser/src/lib.rs)
- [xtask/src/main.rs](xtask/src/main.rs)
- [zluda/Cargo.toml](zluda/Cargo.toml)
- [zluda/src/impl/driver.rs](zluda/src/impl/driver.rs)
- [zluda/src/impl/library.rs](zluda/src/impl/library.rs)
- [zluda/src/lib.rs](zluda/src/lib.rs)
- [zluda_bindgen/src/main.rs](zluda_bindgen/src/main.rs)
- [zluda_common/Cargo.toml](zluda_common/Cargo.toml)
- [zluda_common/src/lib.rs](zluda_common/src/lib.rs)
- [zluda_inject/Cargo.toml](zluda_inject/Cargo.toml)
- [zluda_inject/src/bin.rs](zluda_inject/src/bin.rs)
- [zluda_redirect/Cargo.toml](zluda_redirect/Cargo.toml)
- [zluda_redirect/src/lib.rs](zluda_redirect/src/lib.rs)

</details>



This page provides definitions and technical details for terms, jargon, and architectural patterns used throughout the ZLUDA codebase.

## Core Domain Concepts

### PTX (Parallel Thread Execution)
The low-level virtual machine and instruction set architecture (ISA) used by NVIDIA CUDA. ZLUDA consumes PTX text or binaries and translates them into executable code for non-NVIDIA GPUs [README.md:1-1](). In ZLUDA, PTX is parsed into an AST defined in `ptx_parser` [ptx_parser/src/lib.rs:21-22]() and then lowered to LLVM IR [ptx/src/pass/llvm/emit.rs:65-70]().

### HIP & ROCm
**ROCm** (Radeon Open Compute) is AMD's open-source software stack for GPU computing. **HIP** (Heterogeneous-compute Interface for Portability) is a C++ runtime API that allows developers to write portable code for both NVIDIA and AMD. ZLUDA often targets ROCm libraries (like `rocBLAS` or `MIOpen`) as backends for CUDA library emulation [zluda_common/src/lib.rs:11-15]().

### SASS, GCN, and RDNA
*   **SASS**: The actual hardware-specific ISA (Streaming Assembler) for NVIDIA GPUs. Unlike PTX (virtual), SASS is what runs on the hardware.
*   **GCN / RDNA**: Architectural generations of AMD GPUs (Graphics Core Next and Radeon DNA). ZLUDA translates PTX into LLVM IR, which the AMDGPU LLVM backend then compiles into GCN/RDNA machine code [ptx/src/pass/llvm/emit.rs:109-111]().

### Wavefront vs. Warp
*   **Warp**: A group of 32 threads in NVIDIA hardware that execute in lock-step.
*   **Wavefront**: The AMD equivalent of a warp. On GCN/RDNA, a wavefront typically consists of 64 threads (though some newer RDNA hardware supports 32) [ptx/src/test/spirv_run/mod.rs:112-112]().

### Fatbin (Fat Binary)
A container format used by CUDA to store multiple versions of GPU code (PTX and SASS) for different GPU architectures within a single host executable. ZLUDA parses these using `FatbincWrapper` and `FatbinHeader` [zluda_common/src/lib.rs:7-7]() to extract PTX code for translation [dark_api/src/fatbin.rs:1-10]().

### Dark API
Undocumented or internal CUDA Driver API functions that are not part of the public headers but are used by NVIDIA's own libraries (like `cuBLAS`). ZLUDA implements these to ensure compatibility with unmodified NVIDIA binaries [cuda_types/src/dark_api.rs:1-10]().

---

## ZLUDA-Specific Patterns

### ZludaObject
A trait used to wrap raw CUDA handles into Rust types. It facilitates the mapping between the opaque handles expected by the CUDA API and the internal ZLUDA implementation objects [zluda_common/src/lib.rs:176-185]().

### LiveCheck & COOKIE
A safety mechanism used to validate that a pointer passed from the application is a valid ZLUDA-allocated object.
*   **COOKIE**: A specific bit pattern stored at the start of ZLUDA objects.
*   **LiveCheck**: A utility that checks for this magic cookie before dereferencing a handle to prevent crashes from invalid API usage [zluda_common/src/lib.rs:183-183]().

### SpirvWord
Despite the name, in the current ZLUDA architecture, this type is used as a generic identifier/operand representation during PTX translation passes, even when the target is LLVM rather than SPIR-V [ptx/src/pass/llvm/emit.rs:68-68]().

### Directive2
An intermediate representation (IR) element used during PTX transformation passes. It represents either a global variable declaration or a method (function/kernel) [ptx/src/pass/llvm/emit.rs:72-76]().

### Code Entity Mapping: API Interception
The following diagram shows how CUDA API calls are mapped from the application space into ZLUDA's implementation using the `implemented!` macro and `FromCuda` trait.

**API Mapping Flow**
```mermaid
graph TD
    App["Application Call (e.g., cuCtxCreate)"] -- "Library Redirection" --> ZL["zluda/src/lib.rs"]
    ZL -- "macro: implemented!" --> NC["cuda_normalize_fn!"]
    NC -- "trait: FromCuda" --> FC["zluda_common/src/lib.rs"]
    FC -- "Validation" --> Impl["zluda/src/impl/driver.rs"]
    
    subgraph "Code Entities"
        ZL_File["zluda/src/lib.rs:74-75"]
        FC_Trait["zluda_common/src/lib.rs:94-97"]
        Driver_Impl["zluda/src/impl/driver.rs"]
    end
```
Sources: [zluda/src/lib.rs:33-48](), [zluda/src/lib.rs:74-75](), [zluda_common/src/lib.rs:94-97]()

---

## Key Crate Names

| Crate | Purpose |
| :--- | :--- |
| `zluda` | The main implementation of the CUDA Driver API (`nvcuda.dll` / `libcuda.so`) [zluda/src/lib.rs:1-10](). |
| `ptx_parser` | A Winnow-based parser that converts PTX text into an AST [ptx_parser/src/lib.rs:152-155](). |
| `ptx` | The compiler backend that transforms PTX AST into LLVM IR and manages compilation passes [ptx/src/lib.rs:1-10](). |
| `zluda_common` | Shared utilities, error types (`CudaErrorType`), and the `FromCuda` trait [zluda_common/src/lib.rs:46-49](). |
| `zluda_inject` | Utility for injecting ZLUDA into existing processes [zluda_inject/src/bin.rs:1-5](). |
| `zluda_redirect` | Handles library call redirection for different OS platforms [zluda_redirect/src/lib.rs:1-10](). |
| `cuda_types` | Rust FFI bindings for CUDA types and undocumented Dark API structures [cuda_types/src/dark_api.rs:1-5](). |

---

## PTX Translation Pipeline

The translation from PTX to executable code involves several stages, moving from raw text to an AST, then through various passes, and finally to LLVM IR.

**Translation Data Flow**
```mermaid
graph LR
    PTX_Text["PTX Source Text"] -- "ptx_parser" --> AST["AST (ptx_parser/src/ast.rs)"]
    AST -- "ptx/src/pass/mod.rs" --> D2["Directive2 IR"]
    D2 -- "Transformation Passes" --> D2_Opt["Normalized Directive2"]
    D2_Opt -- "ptx/src/pass/llvm/emit.rs" --> LLVM_IR["LLVM Module"]
    LLVM_IR -- "LLVM AMDGPU Backend" --> Binary["GPU Binary (GCN/RDNA)"]

    subgraph "Transformation Passes"
        P1["insert_post_saturation.rs"]
        P2["instruction_mode_to_global_mode"]
        P3["replace_instructions_with_functions"]
    end
```
Sources: [ptx_parser/src/ast.rs:14-19](), [ptx/src/pass/llvm/emit.rs:65-70](), [ptx/src/pass/insert_post_saturation.rs:4-7](), [ptx/src/pass/instruction_mode_to_global_mode/mod.rs:106-111]()

### PTX Runtime Implementation
Certain PTX instructions or special registers (like `%clock`) cannot be directly mapped to single LLVM instructions. ZLUDA uses a pre-compiled LLVM bitcode library, `zluda_ptx_impl.bc`, which contains implementations for these complex operations [ptx/lib/zluda_ptx_impl.bc:1-4]().

### Mode Register System
PTX instructions often have implicit state (e.g., floating-point rounding modes). ZLUDA's `instruction_mode_to_global_mode` pass resolves these modes and ensures the GPU's mode registers are correctly configured or that instructions are emitted with the correct explicit flags [ptx/src/pass/instruction_mode_to_global_mode/mod.rs:113-118]().

Sources: [ptx/src/pass/llvm/emit.rs:1-20](), [ptx/src/pass/instruction_mode_to_global_mode/mod.rs:25-32](), [zluda_common/src/lib.rs:1-20](), [Cargo.toml:5-50]()