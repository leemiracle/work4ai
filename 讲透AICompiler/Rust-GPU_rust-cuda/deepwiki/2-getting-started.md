<!-- source: DeepWiki mcp.deepwiki.com · repo Rust-GPU/rust-cuda · page 2 Getting Started · fetched 2026-11-17 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/container_images.yml](.github/workflows/container_images.yml)
- [.github/workflows/deploy_guide.yml](.github/workflows/deploy_guide.yml)
- [container/rockylinux9-cuda12/Dockerfile](container/rockylinux9-cuda12/Dockerfile)
- [container/rockylinux9-cuda13/Dockerfile](container/rockylinux9-cuda13/Dockerfile)
- [container/ubuntu24-cuda12-llvmdebug/Dockerfile](container/ubuntu24-cuda12-llvmdebug/Dockerfile)
- [container/ubuntu24-cuda12/Dockerfile](container/ubuntu24-cuda12/Dockerfile)
- [container/ubuntu24-cuda13/Dockerfile](container/ubuntu24-cuda13/Dockerfile)
- [guide/src/cuda/pipeline.md](guide/src/cuda/pipeline.md)
- [guide/src/features.md](guide/src/features.md)
- [guide/src/guide/getting_started.md](guide/src/guide/getting_started.md)
- [guide/src/guide/safety.md](guide/src/guide/safety.md)
- [guide/src/guide/tips.md](guide/src/guide/tips.md)

</details>



This page provides a practical introduction to developing GPU kernels with Rust-CUDA. It covers the basic development workflow, prerequisites, and walks through setting up and running your first GPU kernel. For detailed environment setup instructions, see [Environment Setup](#2.1). For a comprehensive step-by-step tutorial, see [Hello World Kernel](#2.2).

## Overview

Rust-CUDA enables GPU programming by providing:
- A custom rustc backend (`rustc_codegen_nvvm`) that compiles Rust to PTX via NVVM IR [guide/src/cuda/pipeline.md:37-64]().
- A build tool (`cuda_builder`) that orchestrates compilation in build scripts [guide/src/cuda/pipeline.md:71-71]().
- A device-side standard library (`cuda_std`) for writing GPU kernels [guide/src/cuda/pipeline.md:68-70]().
- A host-side runtime library (`cust`) for launching kernels and managing GPU resources [guide/src/cuda/pipeline.md:72-74]().

Sources: [guide/src/cuda/pipeline.md:37-74]()

## Prerequisites

### Required Software

| Component | Purpose | Version Requirement |
|-----------|---------|-----------------|
| NVIDIA GPU | Execution hardware | Compute Capability 5.0 (Maxwell) or later [guide/src/guide/getting_started.md:7-7]() |
| NVIDIA Driver | Hardware interface | Version 525+ for CUDA 12; 580+ for CUDA 13 [guide/src/guide/getting_started.md:9-11]() |
| CUDA Toolkit | `libnvvm` access | Version 12.0 or later [guide/src/guide/getting_started.md:8-8]() |
| Rust Toolchain | Compiler | Specific nightly (see `rust-toolchain.toml`) [guide/src/guide/getting_started.md:64-71]() |
| LLVM 7.x | Backend requirement | Version 7.0 to 7.4 [guide/src/guide/getting_started.md:12-18]() |

Sources: [guide/src/guide/getting_started.md:3-18](), [guide/src/guide/getting_started.md:64-71]()

## Development Approaches

### Local Development
Manual installation of LLVM 7.x and CUDA. The backend searches for `llvm-config` or `LLVM_CONFIG` to locate the correct LLVM version [guide/src/guide/getting_started.md:12-18]().

### Container-Based Development
Pre-built Docker images are provided to simplify the complex environment setup, containing both CUDA and LLVM 7 [guide/src/guide/getting_started.md:20-25]().

**Available Images:**
- `ghcr.io/rust-gpu/rust-cuda-ubuntu24-cuda12` [container/ubuntu24-cuda12/Dockerfile:1-90]()
- `ghcr.io/rust-gpu/rust-cuda-ubuntu24-cuda13` [container/ubuntu24-cuda13/Dockerfile:1-90]()
- `ghcr.io/rust-gpu/rust-cuda-rockylinux9-cuda12` [container/rockylinux9-cuda12/Dockerfile:1-93]()
- `ghcr.io/rust-gpu/rust-cuda-rockylinux9-cuda13` [container/rockylinux9-cuda13/Dockerfile:1-93]()

Sources: [guide/src/guide/getting_started.md:20-25](), [.github/workflows/container_images.yml:33-44]()

## Project Structure

A typical Rust-CUDA project consists of a workspace containing a device crate for kernels and a host crate for CPU logic.

```mermaid
graph TB
    subgraph "Project_Workspace"
        Toolchain["rust-toolchain.toml<br/>(Pin nightly version)"]
        
        subgraph "kernels/ (Device_Crate)"
            KernelCargo["Cargo.toml<br/>(crate-type = ['cdylib', 'rlib'])"]
            KernelSrc["src/lib.rs<br/>(#[kernel] unsafe fn)"]
        end
        
        subgraph "src/ (Host_Crate)"
            HostCargo["Cargo.toml<br/>(deps: cust, cuda_builder)"]
            BuildRs["build.rs<br/>(CudaBuilder::new)"]
            HostMain["main.rs<br/>(launch! macro)"]
        end
    end
    
    BuildRs -->|"compiles"| KernelSrc
    KernelSrc -->|"produces"| PTX["OUT_DIR/kernels.ptx"]
    HostMain -->|"includes"| PTX
    KernelCargo -->|"uses"| CudaStd["cuda_std"]
```

Sources: [guide/src/guide/getting_started.md:50-104]()

## Compilation Workflow

The compilation process transforms Rust kernel code into PTX through several stages:

```mermaid
graph LR
    subgraph "Host_Build_Phase"
        B["build.rs"] -->|"calls"| CB["CudaBuilder::build()"]
    end
    
    subgraph "Codegen_Phase"
        CB -->|"spawns"| R["rustc"]
        R -->|"uses"| NVVM_BE["rustc_codegen_nvvm"]
        NVVM_BE -->|"emits"| IR["NVVM IR (.bc)"]
    end
    
    subgraph "NVIDIA_Phase"
        IR -->|"optimized by"| LNV["libNVVM"]
        LNV -->|"outputs"| P["PTX (.ptx)"]
    end
    
    P -->|"embedded in"| HB["Host Binary"]
```

**Key Entities:**
- `rustc_codegen_nvvm`: The custom backend [guide/src/cuda/pipeline.md:66-67]().
- `CudaBuilder`: Helper to drive the backend from `build.rs` [guide/src/cuda/pipeline.md:71-71]().
- `libNVVM`: Closed-source NVIDIA library that generates PTX [guide/src/cuda/pipeline.md:22-24]().

Sources: [guide/src/cuda/pipeline.md:37-74]()

## Runtime Workflow

At runtime, the host application manages the GPU lifecycle using the `cust` crate:

```mermaid
sequenceDiagram
    participant H as "Host (main.rs)"
    participant C as "cust API"
    participant G as "GPU Driver"
    
    H->>C: cust::quick_init()
    C->>G: cuInit + Context Creation
    H->>C: Module::from_ptx(PTX_STR)
    C->>G: cuModuleLoadData (JIT to SASS)
    H->>C: slice.as_dbuf()
    C->>G: cuMemAlloc + cuMemcpyHtoD
    H->>C: launch!(kernel<<<grid, block, 0, stream>>>(...))
    C->>G: cuLaunchKernel
    H->>C: stream.synchronize()
    G-->>H: Execution Complete
```

Sources: [guide/src/cuda/pipeline.md:37-74](), [guide/src/guide/safety.md:69-79]()

## Safety and Undefined Behavior

Developing for GPUs in Rust introduces specific safety constraints due to the parallel execution model.

### Behavior Considered Undefined
- **Data Races:** Multiple threads writing to the same memory without synchronization [guide/src/guide/safety.md:31-35]().
- **Aliasing Violations:** Passing overlapping mutable pointers or mixing immutable references with mutable pointers for the same data [guide/src/guide/safety.md:106-114]().
- **Context Violations:** Accessing memory from a different CUDA context [guide/src/guide/safety.md:83-84]().

### Kernel Invariants
The caller must ensure:
- Parameter count and types match the kernel definition [guide/src/guide/safety.md:99-105]().
- Buffers are large enough for the kernel's access patterns [guide/src/guide/safety.md:115-116]().
- Dynamic shared memory allocation matches kernel expectations [guide/src/guide/safety.md:117-117]().

Sources: [guide/src/guide/safety.md:1-118]()

## Performance Tips

- **Dead Code Elimination (DCE):** Avoid deriving `Debug` in GPU crates, as the backend currently has limited global DCE, leading to large PTX files [guide/src/guide/tips.md:7-9]().
- **Recursion:** Do not use recursion. GPU stacks (local memory) are very limited; overflows cause `InvalidAddress` errors [guide/src/guide/tips.md:11-15]().
- **Memory Type:** Use Unified Memory (`as_unified_ptr()`) for ease of use across GPU/CPU boundaries [guide/src/guide/safety.md:89-92]().

Sources: [guide/src/guide/tips.md:1-15](), [guide/src/guide/safety.md:89-92]()

## Next Steps

- **[Environment Setup](#2.1)** — Detailed guide on installing CUDA, LLVM 7, and using Docker containers.
- **[Hello World Kernel](#2.2)** — Step-by-step tutorial building a vector addition kernel.
- **[Device-Side Programming](#5)** — Detailed documentation on using `cuda_std` and the `#[kernel]` macro.
- **[Host-Side Programming](#6)** — Detailed documentation on using `cust` for resource management.

---

