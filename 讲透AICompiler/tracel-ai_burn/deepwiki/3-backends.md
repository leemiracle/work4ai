<!-- source: DeepWiki mcp.deepwiki.com · repo tracel-ai/burn · page 3 Backends · fetched 2026-11-17 -->

# Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/burn-autodiff/src/backend.rs](crates/burn-autodiff/src/backend.rs)
- [crates/burn-backend/src/backend/base.rs](crates/burn-backend/src/backend/base.rs)
- [crates/burn-backend/src/cubecl.rs](crates/burn-backend/src/cubecl.rs)
- [crates/burn-backend/src/lib.rs](crates/burn-backend/src/lib.rs)
- [crates/burn-cpu/src/lib.rs](crates/burn-cpu/src/lib.rs)
- [crates/burn-cubecl/src/backend.rs](crates/burn-cubecl/src/backend.rs)
- [crates/burn-cuda/src/lib.rs](crates/burn-cuda/src/lib.rs)
- [crates/burn-dispatch/src/backend.rs](crates/burn-dispatch/src/backend.rs)
- [crates/burn-fusion/src/backend.rs](crates/burn-fusion/src/backend.rs)
- [crates/burn-remote/src/client/runner.rs](crates/burn-remote/src/client/runner.rs)
- [crates/burn-remote/src/client/service.rs](crates/burn-remote/src/client/service.rs)
- [crates/burn-remote/src/server/worker.rs](crates/burn-remote/src/server/worker.rs)
- [crates/burn-remote/src/shared/task.rs](crates/burn-remote/src/shared/task.rs)
- [crates/burn-remote/tests/websocket.rs](crates/burn-remote/tests/websocket.rs)
- [crates/burn-rocm/src/lib.rs](crates/burn-rocm/src/lib.rs)
- [crates/burn-router/src/backend.rs](crates/burn-router/src/backend.rs)
- [crates/burn-router/src/client/base.rs](crates/burn-router/src/client/base.rs)
- [crates/burn-router/src/interpreter.rs](crates/burn-router/src/interpreter.rs)
- [crates/burn-wgpu/README.md](crates/burn-wgpu/README.md)
- [crates/burn-wgpu/src/lib.rs](crates/burn-wgpu/src/lib.rs)
- [examples/mnist-inference-web/src/state.rs](examples/mnist-inference-web/src/state.rs)

</details>



This page provides a high-level overview of Burn's backend ecosystem. Burn is designed to be backend-agnostic, enabling the same model code to run on diverse hardware by changing type parameters or device handles. For the low-level `Backend` trait definition and device management semantics, see [Backend System](#2.3).

For detailed implementation and usage of specific backend families and cross-cutting concerns, consult the child pages linked at the end of this page.

Sources: [crates/burn-backend/src/backend/base.rs:22-50](), [crates/burn-tensor/src/lib.rs:5-10]()

---

## What Is a Backend?

In Burn, a backend is a type implementing the `Backend` and `BackendTypes` traits [crates/burn-backend/src/backend/base.rs:22-50](). Backends define how float, int, bool, and quantized tensor primitives are represented, stored, and manipulated across compute devices [crates/burn-backend/src/backend/base.rs:26-45]().

Burn employs a decorator pattern where meta-backends (such as `Autodiff` or `Fusion`) wrap underlying execution backends to provide additional runtime capabilities like gradient tracking or operator fusion [crates/burn-autodiff/src/backend.rs:22-35](), [crates/burn-fusion/src/backend.rs:30-47]().

Sources: [crates/burn-autodiff/src/backend.rs:22-35](), [crates/burn-backend/src/backend/base.rs:22-50](), [crates/burn-fusion/src/backend.rs:30-47]()

---

## Backend Taxonomy

Burn backends are grouped by their execution model and hardware target:

### 1. JIT-Compiled Backends (CubeCL-based)
These backends rely on **CubeCL**, a Just-In-Time compilation runtime that compiles compute shaders dynamically for GPUs and CPUs [crates/burn-cubecl/src/backend.rs:100-104](). All CubeCL-based backends share the same `burn_cubecl::CubeBackend` type, with the specific runtime determined by the `CubeDevice` [crates/burn-cubecl/src/backend.rs:105-114]().
- **`burn-wgpu`**: Cross-platform GPU backend targeting Vulkan, Metal, DirectX 12, OpenGL, and WebGPU via `wgpu` [crates/burn-wgpu/src/lib.rs:3-5](). It uses `burn_cubecl::CubeBackend` and is aliased as `Wgpu` [crates/burn-wgpu/src/lib.rs:107]().
- **`burn-cuda`**: NVIDIA GPU backend using CubeCL's native CUDA runtime [crates/burn-cuda/src/lib.rs:3-4]().
- **`burn-rocm`**: AMD GPU backend using CubeCL's HIP runtime [crates/burn-rocm/src/lib.rs:3-4]().
- **`burn-cpu`**: CPU execution path built on CubeCL infrastructure [crates/burn-cpu/src/lib.rs:3-5]().

For details, see [CubeCL GPU Backend](#3.3).

### 2. Native CPU Backends
- **`burn-flex`**: A pure-Rust CPU backend featuring Arc-based copy-on-write (COW) tensors, zero-copy views, native `f16`/`bf16`, SIMD via macerator, and `no-std`/WASM support [crates/burn-cpu/src/lib.rs:12-13]().

For details, see [Flex CPU Backend](#3.1).

### 3. Backend Extensions and Custom Kernels
- **`burn-backend-extension`**: Provides extension points for adding custom operations and kernels to existing backends, including template kernels and custom CubeCL/WGPU kernel integration.

For details, see [Backend Extensions and Custom Kernels](#3.2).

### 4. Meta Backends (Decorators and Routers)
- **`burn-autodiff`**: Adds automatic differentiation and gradient tracking via decorators [crates/burn-autodiff/src/backend.rs:22-30]().
- **`burn-fusion`**: Buffers and fuses tensor operations into optimized execution graphs [crates/burn-fusion/src/backend.rs:30-34]().
- **`burn-router`**: Multi-backend routing for runtime fallback and specialization.
- **`burn-remote`**: Remote compute execution via WebSocket and Iroh P2P client-server architecture [crates/burn-remote/src/client/service.rs:56-65]().
- **`burn-shard`**: Provides sharded tensor parallelism across multiple devices.

For details, see [Kernel Fusion System](#3.4), [Autodiff and Fusion Decorators](#3.5), [Router, Group, and Remote Backends](#3.6), and [Sharded Tensor Parallelism](#3.7).

Sources: [crates/burn-autodiff/src/backend.rs:22-30](), [crates/burn-cpu/src/lib.rs:3-13](), [crates/burn-cuda/src/lib.rs:3-4](), [crates/burn-cubecl/src/backend.rs:100-114](), [crates/burn-fusion/src/backend.rs:30-34](), [crates/burn-remote/src/client/service.rs:56-65](), [crates/burn-rocm/src/lib.rs:3-4](), [crates/burn-wgpu/src/lib.rs:3-5,107]()

---

## Architecture Overview

The diagram below illustrates how meta backends (decorators) wrap underlying JIT and native execution backends.

**Diagram: Backend Crate Hierarchy**

```mermaid
graph TD
    subgraph MetaBackends["Meta Backends (Decorators)"]
        Autodiff["Autodiff<B>"]
        Fusion["Fusion<B>"]
        Router["Router<B>"]
        Remote["RemoteBackend<B>"]
        Shard["ShardBackend<B>"]
    end

    subgraph JITBackends["JIT Backends (CubeCL)"]
        CubeBackend["CubeBackend (burn-cubecl)"]
        Wgpu["Wgpu (burn-wgpu)"]
        Cuda["Cuda (burn-cuda)"]
        Rocm["Rocm (burn-rocm)"]
        CpuCubeCL["Cpu (burn-cpu)"]
    end

    subgraph NativeBackends["Native Backends"]
        Flex["Flex (burn-flex)"]
    end

    Autodiff --> Fusion
    Fusion --> Router
    Router --> Remote
    Remote --> Shard
    Shard --> Wgpu
    Shard --> Cuda
    Shard --> Rocm
    Shard --> CpuCubeCL
    Shard --> Flex

    Wgpu -- "uses" --> CubeBackend
    Cuda -- "uses" --> CubeBackend
    Rocm -- "uses" --> CubeBackend
    CpuCubeCL -- "uses" --> CubeBackend
```

Sources: [crates/burn-autodiff/src/backend.rs:22-35](), [crates/burn-cpu/src/lib.rs:3-13](), [crates/burn-cuda/src/lib.rs:3-4](), [crates/burn-cubecl/src/backend.rs:100-114](), [crates/burn-fusion/src/backend.rs:30-47](), [crates/burn-rocm/src/lib.rs:3-4](), [crates/burn-wgpu/src/lib.rs:3-5,107]()

---

## Natural Language to Code Entity Mappings

Mapping common backend names to their corresponding code entities helps navigate the codebase.

### JIT and Decorator Backends

**Diagram: Mapping JIT and Decorators to Types**

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        CubeCLWgpuName["CubeCL WGPU Backend"]
        CubeCLCudaName["CubeCL CUDA Backend"]
        CubeCLRocmName["CubeCL ROCm Backend"]
        CubeCLCpuName["CubeCL CPU Backend"]
        AutodiffName["Autodiff Decorator"]
        FusionName["Fusion Decorator"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        WgpuType["burn_wgpu::Wgpu"]
        CudaType["burn_cuda::Cuda"]
        RocmType["burn_rocm::Rocm"]
        CpuCubeCLType["burn_cpu::Cpu"]
        AutodiffType["burn_autodiff::Autodiff"]
        FusionType["burn_fusion::Fusion"]
    end

    CubeCLWgpuName --> WgpuType
    CubeCLCudaName --> CudaType
    CubeCLRocmName --> RocmType
    CubeCLCpuName --> CpuCubeCLType
    AutodiffName --> AutodiffType
    FusionName --> FusionType
```

Sources: [crates/burn-cpu/src/lib.rs:3-5](), [crates/burn-cuda/src/lib.rs:3-4](), [crates/burn-rocm/src/lib.rs:3-4](), [crates/burn-wgpu/src/lib.rs:107]()

### Native Backends and Extensions

**Diagram: Mapping Native Backends to Types**

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        FlexName["Flex Pure-Rust CPU Backend"]
        DispatchName["Multi-Backend Dispatch"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        FlexType["burn_flex::Flex"]
        DispatchType["burn_dispatch::Dispatch"]
    end

    FlexName --> FlexType
    NameDispatch --> DispatchType
```

Sources: [crates/burn-dispatch/src/backend.rs:133-160](), [crates/burn-tensor/src/lib.rs:35-42]()

---

## Child Pages

For detailed information on implementation and usage of specific backend families and cross-cutting systems, consult these child pages:

- [Flex CPU Backend](#3.1) — The burn-flex pure-Rust CPU backend: Arc-based COW tensors, zero-copy views, native f16/bf16, SIMD via macerator, conv/pool/interpolate/attention/reduce ops, quantization, and no-std/WASM support.
- [Backend Extensions and Custom Kernels](#3.2) — The burn-backend-extension crate and the pattern for adding custom ops/kernels to an existing backend, including custom CubeCL and WGPU kernel examples and template kernels.
- [CubeCL GPU Backend](#3.3) — Overview of the CubeCL JIT compilation backend, CubeTensor structure, element traits, operation dispatch, elementwise/index/cast kernels, and the relationship between burn-cubecl and burn-wgpu/burn-cuda/burn-rocm/burn-cpu.
  - [Matrix Multiplication and Autotuning](#3.3.1) — Matmul kernel implementations, strategy variants (CMMA, MMA, TMA, Double Buffering), and the autotuning system for selecting optimal implementations.
  - [Convolution and Pooling Kernels](#3.3.2) — Convolution implementations (direct, im2col/GEMM, implicit GEMM, depthwise, deformable), transposed convolutions, backward data/weight kernels, pooling, interpolation, and grid sample kernels.
  - [Reduction Operations and Autotuning](#3.3.3) — Reduction kernels (sum, mean, argmax, cumulative), strategy selection (Unit, Plane, Cube), and autotuning based on tensor characteristics.
  - [Attention Mechanisms](#3.3.4) — Attention operation implementations in the CubeCL backend, including Flash Attention optimizations, fallback strategies, and autotuning for attention kernels.
- [Kernel Fusion System](#3.4) — How operation fusion works in burn-cubecl-fusion and burn-fusion: Context/Runner architecture, fusers and traces, codegen IR, vectorization planning, fusion search/graph, and fused kernels for element-wise, matmul, reduce, and NHWC relayout.
- [Autodiff and Fusion Decorators](#3.5) — How Autodiff and Fusion backends wrap other backends. Covers the decorator pattern, backend composition, stream queues and the fusion stream execution model.
- [Router, Group, and Remote Backends](#3.6) — Multi-backend routing (burn-router), collective/multi-device backends, and remote execution (burn-remote) via WebSocket and Iroh P2P client-server architecture. Also covers burn-communication, telemetry, and the p2p-remote-training and remote-inference-web examples.
- [Sharded Tensor Parallelism](#3.7) — The burn-shard crate: sharded compute devices, sharding plans and classification, per-op sharding rules (elementwise, attention), the shard backend interpreter/client, and the Tensor shard API.

Sources: [crates/burn-tensor/src/lib.rs:35-43]()

---

