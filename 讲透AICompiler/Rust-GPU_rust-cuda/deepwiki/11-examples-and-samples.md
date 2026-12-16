<!-- source: DeepWiki mcp.deepwiki.com · repo Rust-GPU/rust-cuda · page 11 Examples and Samples · fetched 2026-11-17 -->

# Examples and Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/assets/path_tracer.png](examples/assets/path_tracer.png)
- [examples/gemm/Cargo.toml](examples/gemm/Cargo.toml)
- [examples/gemm/build.rs](examples/gemm/build.rs)
- [examples/gemm/kernels/Cargo.toml](examples/gemm/kernels/Cargo.toml)
- [examples/gemm/kernels/src/gemm_naive.rs](examples/gemm/kernels/src/gemm_naive.rs)
- [examples/gemm/kernels/src/gemm_tiled.rs](examples/gemm/kernels/src/gemm_tiled.rs)
- [examples/gemm/kernels/src/lib.rs](examples/gemm/kernels/src/lib.rs)
- [examples/gemm/src/main.rs](examples/gemm/src/main.rs)
- [examples/i128_demo/Cargo.toml](examples/i128_demo/Cargo.toml)
- [examples/vecadd/Cargo.toml](examples/vecadd/Cargo.toml)
- [examples/vecadd/build.rs](examples/vecadd/build.rs)
- [examples/vecadd/src/main.rs](examples/vecadd/src/main.rs)
- [samples/README.md](samples/README.md)

</details>



The Rust-GPU `rust-cuda` project provides a comprehensive suite of examples and samples to demonstrate how to author, build, and execute GPU kernels using Rust. These range from basic "Hello World" style vector additions to complex ports of official NVIDIA CUDA samples.

The repository is organized into two primary directories for learning:
- `examples/`: Focuses on idiomatic Rust-CUDA patterns, including cross-crate dependency usage and complex data types like `i128`.
- `samples/`: Contains Rust ports of the official NVIDIA CUDA Samples, providing a familiar starting point for developers coming from C++.

### Example Project Structure

Most examples follow a split architecture where the host code and device code are separated into distinct crates or modules. This allows the host to use the full Rust `std` library while the device code uses `cuda_std`.

| Component | Responsibility | Key Code Entities |
| :--- | :--- | :--- |
| **Build Script** | Orchestrates the compilation of Rust kernels into PTX. | `cuda_builder::CudaBuilder` [examples/vecadd/build.rs:24-35]() |
| **Kernel Crate** | Contains the GPU code marked with `#[kernel]`. | `cuda_std::kernel` [examples/gemm/kernels/src/gemm_naive.rs:4-25]() |
| **Host Application** | Manages GPU context, memory transfers, and kernel launches. | `cust::launch!`, `cust::quick_init` [examples/vecadd/src/main.rs:120-178]() |

### Build and Execution Flow

The following diagram illustrates how the `CudaBuilder` integrates with the Cargo build process to produce a runnable GPU application.

**Build-Time to Runtime Bridge**
```mermaid
graph TD
    subgraph "Build Phase (Cargo)"
        A["build.rs"] -- "uses" --> B["cuda_builder::CudaBuilder"]
        B -- "compiles" --> C["kernels/src/lib.rs"]
        C -- "generates" --> D["OUT_DIR/kernels.ptx"]
    end

    subgraph "Runtime Phase (Host Binary)"
        E["src/main.rs"] -- "include_str!" --> D
        E -- "calls" --> F["cust::Module::from_ptx"]
        F -- "calls" --> G["cust::launch!"]
        G -- "executes on" --> H["NVIDIA GPU"]
    end
```
Sources: [examples/vecadd/build.rs:24-35](), [examples/vecadd/src/main.rs:13-152]()

---

## Core Examples

The `examples/` directory showcases end-to-end kernel authoring patterns. These examples demonstrate how to handle various challenges, such as shared memory synchronization, 128-bit integers, and using external crates within a GPU kernel.

*   **vecadd**: The entry-point example. It demonstrates basic `cust` initialization, memory allocation via `DeviceBuffer`, and the `launch!` macro [examples/vecadd/src/main.rs:154-191]().
*   **gemm**: A more advanced example comparing naive and tiled matrix multiplication. It highlights the use of `#[address_space(shared)]` for collaborative loading into shared memory [examples/gemm/kernels/src/gemm_tiled.rs:50-85]().
*   **i128_demo**: Showcases the backend's ability to emulate 128-bit integer operations on hardware that does not natively support them [examples/README.md:16-19]().
*   **sha2_crates_io**: A significant demonstration of Rust's portability, running the standard `sha2` crate on the GPU without modification [examples/README.md:20-25]().

For details, see [Core Examples](#11.1).

**Sources:** [examples/README.md:1-37](), [examples/gemm/kernels/src/gemm_tiled.rs:33-101]()

---

## NVIDIA CUDA Samples Ports

The `samples/` directory contains Rust translations of the official [NVIDIA cuda-samples](https://github.com/NVIDIA/cuda-samples). These are intended to show that `cust` and `cuda_std` provide a feature-complete alternative to the C++ CUDA toolkit.

**System Mapping: C++ CUDA to Rust-CUDA**
```mermaid
graph LR
    subgraph "NVIDIA C++ Sample"
        CA["cudaMalloc"]
        CB["<<< grid, block >>>"]
        CC["__global__"]
        CD["__shared__"]
    end

    subgraph "Rust-CUDA Port"
        RA["cust::memory::DeviceBuffer"]
        RB["cust::launch!"]
        RC["cuda_std::kernel"]
        RD["cuda_std::address_space(shared)"]
    end

    CA -.-> RA
    CB -.-> RB
    CC -.-> RC
    CD -.-> RD
```
Sources: [examples/gemm/kernels/src/gemm_tiled.rs:8-51](), [examples/vecadd/src/main.rs:178-186]()

These samples cover:
*   **Introduction**: Basic API usage and environment setup.
*   **Async API**: Demonstrating overlapping computation and memory transfers using `cust::stream::Stream` [examples/gemm/src/main.rs:52-54]().
*   **Matrix Multiplication**: Comparing Rust-authored kernels against hardware-vendor libraries like `cuBLAS` (via the `blastoff` crate) [examples/gemm/src/main.rs:67-101]().

For details, see [NVIDIA CUDA Samples Ports](#11.2).

**Sources:** [samples/README.md:1-5](), [examples/gemm/src/main.rs:67-71]()

---

