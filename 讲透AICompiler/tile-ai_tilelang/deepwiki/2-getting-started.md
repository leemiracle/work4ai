<!-- source: DeepWiki mcp.deepwiki.com · repo tile-ai/tilelang · page 2 Getting Started · fetched 2026-11-17 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmake/load_tvm.cmake](cmake/load_tvm.cmake)
- [docs/get_started/Installation.md](docs/get_started/Installation.md)
- [examples/quickstart.py](examples/quickstart.py)
- [images/mha_performance_h100.png](images/mha_performance_h100.png)
- [images/op_benchmark_consistent_gemm_fp16.png](images/op_benchmark_consistent_gemm_fp16.png)

</details>



This page serves as a high-level guide to installing TileLang and executing your first GPU kernel. It covers the basic workflow from environment setup through writing and running a simple matrix multiplication kernel, introducing the core concepts and APIs used throughout TileLang development.

For detailed installation instructions including building from source, Docker containers, and hardware backend options (CUDA, ROCm), see [Installation](#2.1). For a comprehensive step-by-step tutorial walking through kernel implementation and optimization techniques, see [Quick Start Tutorial](#2.2).

Sources: [docs/get_started/Installation.md:1-50](), [examples/quickstart.py:1-48]()

## Prerequisites and System Requirements

TileLang has the following baseline system requirements:

- **Operating System**: Linux (Ubuntu 20.04+ recommended with glibc >= 2.28), macOS, or Windows [docs/get_started/Installation.md:7-8](), [docs/get_started/Installation.md:74-75]().
- **Python**: Version 3.10 or higher [docs/get_started/Installation.md:8-8]().
- **Hardware Backends**:
  - NVIDIA GPUs with CUDA 10.0+ (host installation), or pip-provided CUDA toolchain (>= 13.0) [docs/get_started/Installation.md:9-9]().
  - AMD GPUs with a host ROCm installation providing `hipcc` [docs/get_started/Installation.md:10-10]().

TileLang supports portable compilation and wheel distribution without requiring a full host GPU toolchain by leveraging pip-provided CUDA toolchains and stub libraries [docs/get_started/Installation.md:103-122]().

Sources: [docs/get_started/Installation.md:5-76]()

## Installation Overview

The fastest way to install TileLang is via PyPI:

```bash
pip install tilelang
```

For advanced installation scenarios — such as building custom source trees with CMake, setting up ROCm support on AMD hardware, or utilizing development containers — consult the detailed [Installation](#2.1) child page.

| Installation Target    | Primary Method                             | Reference                                   |
|-----------------------|--------------------------------------------|---------------------------------------------|
| PyPI / Wheel          | `pip install tilelang`                      | [docs/get_started/Installation.md:11-15]() |
| Development Head      | `pip install git+https://github.com/tile-ai/tilelang.git` | [docs/get_started/Installation.md:24-28]() |
| Source Build (CUDA/ROCm) | `cmake .. -DUSE_CUDA=ON && make`          | [docs/get_started/Installation.md:135-142]() |

Sources: [docs/get_started/Installation.md:11-149]()

## TileLang Execution Workflow

The following diagram bridges natural language concepts to code entities by illustrating the end-to-end JIT compilation and execution pipeline, linking user-facing decorators to underlying compilation and adapter modules:

### TileLang JIT and Compilation Pipeline

```mermaid
graph TD
    UserCode["UserPythonCode"] --> JitDecorator["@tilelang.jit"]
    JitDecorator --> JitKernel["tilelang.jit.jit"]
    JitKernel --> Lower["tilelang.engine.lower"]
    Lower --> CodeGen["LibraryGenerator"]
    CodeGen --> Adapter["TVMFFIKernelAdapter"]
    Adapter --> Artifact["CompiledArtifact"]
    Artifact --> Execute["torch.Tensor"]
```

Sources: [README.md:19-20](), [docs/get_started/Installation.md:135-142](), [examples/quickstart.py:8-68]()

### Workflow Steps

1. **Decoration:** The `@tilelang.jit` decorator wraps Python functions containing TileLang kernel implementations [examples/quickstart.py:8-9]().
2. **Lowering:** The engine processes DSL definitions into lower-level IR representations, splitting functionality across host and device targets [README.md:19-20]().
3. **Code Generation:** Target-specific utilities compile generated device code into shared libraries [docs/get_started/Installation.md:135-142]().
4. **Adapter Integration:** Runtime adapters manage FFI dispatch and memory binding [README.md:19-20]().
5. **Execution:** Compiled kernels are invoked directly using PyTorch or NumPy tensors [examples/quickstart.py:67-68]().

Sources: [README.md:19-20](), [docs/get_started/Installation.md:135-142](), [examples/quickstart.py:8-68]()

## Quick Start Overview

TileLang uses a Pythonic syntax designed around block-level and tile-level scheduling. For a complete walkthrough covering shared memory allocation, software pipelining, correctness checks with PyTorch, and kernel profiling, refer to the [Quick Start Tutorial](#2.2).

A minimal matrix multiplication kernel structure is outlined in [examples/quickstart.py:8-48]().

Sources: [examples/quickstart.py:8-48]()

## Kernel Structure and Core Constructs

The following diagram maps high-level language concepts to concrete code entities in the `tilelang.language` module, demonstrating the hierarchy of constructs used when structuring kernels:

### TileLang Language Hierarchy

```mermaid
graph TB
    Function["@tilelang.jit"] --> PrimFunc["T.prim_func"]
    PrimFunc --> KernelCtx["T.Kernel"]
    KernelCtx --> SharedMem["T.alloc_shared"]
    KernelCtx --> FragMem["T.alloc_fragment"]
    KernelCtx --> Pipeline["T.Pipelined"]
    Pipeline --> Copy["T.copy"]
    Pipeline --> Gemm["T.gemm"]
```

Sources: [examples/quickstart.py:8-48]()

### Key Language Constructs

| Construct         | Code Reference / Purpose                                                |
|-------------------|------------------------------------------------------------------------|
| `@tilelang.jit`   | Entrypoint decorator for JIT compilation [examples/quickstart.py:8-9]() |
| `T.Kernel`        | Defines the thread grid and block launch dimensions [examples/quickstart.py:18-18]() |
| `T.alloc_shared`  | Allocates block-local shared memory buffers [examples/quickstart.py:19-20]() |
| `T.alloc_fragment`| Allocates thread-local registers or hardware fragments [examples/quickstart.py:21-21]() |
| `T.Pipelined`     | Constructs software pipelining loops for compute-memory overlap [examples/quickstart.py:29-29]() |
| `T.gemm`          | Executes high-performance hardware matrix multiplication [examples/quickstart.py:39-39]() |

Sources: [examples/quickstart.py:8-48]()

## Next Steps

1. **[Installation](#2.1):** Review detailed installation workflows, environment flags, and Docker images.
2. **[Quick Start Tutorial](#2.2):** Follow the complete step-by-step tutorial to build, validate, and benchmark a GEMM kernel.
3. **[TileLang Language Reference](#3):** Explore the comprehensive documentation for core constructs, data types, and layout annotations.

Sources: [docs/get_started/Installation.md:1-169](), [examples/quickstart.py:1-87]()

---

