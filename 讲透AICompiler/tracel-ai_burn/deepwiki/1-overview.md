<!-- source: DeepWiki mcp.deepwiki.com · repo tracel-ai/burn · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [burn-book/src/SUMMARY.md](burn-book/src/SUMMARY.md)
- [burn-book/src/building-blocks/record.md](burn-book/src/building-blocks/record.md)
- [burn-book/src/examples.md](burn-book/src/examples.md)
- [burn-book/src/overview.md](burn-book/src/overview.md)
- [contributor-book/src/overview.md](contributor-book/src/overview.md)
- [crates/burn-backend-tests/Cargo.toml](crates/burn-backend-tests/Cargo.toml)
- [crates/burn-core/Cargo.toml](crates/burn-core/Cargo.toml)
- [crates/burn-core/src/config.rs](crates/burn-core/src/config.rs)
- [crates/burn-cubecl-fusion/Cargo.toml](crates/burn-cubecl-fusion/Cargo.toml)
- [crates/burn-cubecl/Cargo.toml](crates/burn-cubecl/Cargo.toml)
- [crates/burn-cubecl/src/kernel/attention/mod.rs](crates/burn-cubecl/src/kernel/attention/mod.rs)
- [crates/burn-dispatch/Cargo.toml](crates/burn-dispatch/Cargo.toml)
- [crates/burn-router/Cargo.toml](crates/burn-router/Cargo.toml)
- [crates/burn-tensor/Cargo.toml](crates/burn-tensor/Cargo.toml)
- [crates/burn/Cargo.toml](crates/burn/Cargo.toml)
- [crates/burn/src/lib.rs](crates/burn/src/lib.rs)
- [examples/guide/README.md](examples/guide/README.md)
- [xtask/Cargo.toml](xtask/Cargo.toml)
- [xtask/src/commands/build.rs](xtask/src/commands/build.rs)
- [xtask/src/commands/doc.rs](xtask/src/commands/doc.rs)
- [xtask/src/commands/test.rs](xtask/src/commands/test.rs)
- [xtask/src/commands/validate.rs](xtask/src/commands/validate.rs)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Burn deep learning framework, its design philosophy, key features, and overall architecture [README.md:15-17](). Burn is a Rust-based deep learning framework and tensor library optimized for numerical computing, training, and production inference [README.md:15-17]().

This page acts as a parent overview in the documentation hierarchy. For detailed technical information, refer to the following child pages:

- [Crate Structure](#1.1) — Overview of the modular crate organization, showing the dependency graph and relationships between core crates (`burn-tensor`, `burn-backend`, `burn-core`, `burn-nn`, `burn-optim`, `burn-store`), backends, and high-level features [README.md:56-66](), [crates/burn/Cargo.toml:150-162]().
- [Feature Flags and Backend Selection](#1.2) — Explanation of the feature flag system for enabling backends, optimization layers, and platform-specific capabilities, including the `burn-dispatch` crate, `DispatchDevice` abstraction, and `burn-backend-extension` [README.md:67-70](), [crates/burn/Cargo.toml:29-149]().

Additionally, the repository's `assets/` directory contains logos (`assets/burn-symbol-colour.svg`) and promotional graphics (`assets/ember-blazingly-fast.png`) used across the documentation and README [README.md:2-48]().

Sources: [README.md:2-48](), [crates/burn/Cargo.toml:29-149]()

## Core Design Principles

### Unified Tensor API with Backend Abstraction

Burn unifies training and inference into a single codebase by exposing a consistent, multi-platform tensor API [README.md:27-32](). The framework supports dynamic shapes and graphs similar to PyTorch but achieves high performance by JIT-compiling streams of tensor operations with automatic kernel fusion [README.md:32-35]().

Backends are abstracted behind the `Backend` trait [crates/burn-tensor/Cargo.toml:88](). High-level code such as neural network modules and tensor operations are generic over this backend trait, enabling zero-cost abstractions and compile-time backend selection [README.md:27-35](). This design allows Burn to support multiple device types (CPU, GPU via CubeCL) and compute paradigms while maintaining ergonomic APIs [README.md:65-68]().

Title: Backend Abstraction Mapping

```mermaid
graph TB
    subgraph UserSpace["crates/burn-core"]
        Model["Module<B: Backend>"]
    end

    subgraph BackendSystem["crates/burn-tensor"]
        BackendTrait["trait Backend"]
        FloatTensor["B::FloatTensor"]
        IntTensor["B::IntTensor"]
    end

    subgraph Implementations["Backend Crates"]
        WgpuCrate["burn-wgpu"]
        CudaCrate["burn-cuda"]
        FlexCrate["burn-flex"]
        CpuCrate["burn-cpu"]
    end

    Model --> BackendTrait
    BackendTrait --> FloatTensor
    BackendTrait --> IntTensor
    FloatTensor --> WgpuCrate
    FloatTensor --> CudaCrate
    FloatTensor --> FlexCrate
    FloatTensor --> CpuCrate
```

This mapping illustrates how generic model definitions in `burn-core` parameterize over the `Backend` trait. The trait defines tensor types (`FloatTensor`, `IntTensor`), whose concrete implementations reside in specific backend crates (e.g., `burn-cuda` for CUDA GPUs or `burn-flex` for pure-Rust CPU execution) [crates/burn/Cargo.toml:134-142]().

Sources: [README.md:27-35](), [crates/burn/Cargo.toml:134-142](), [crates/burn-tensor/Cargo.toml:88]()

### Backend Composition via Decorator Pattern

Burn employs the decorator pattern to dynamically compose backends with additional capabilities such as automatic differentiation (`autodiff`) and kernel fusion (`fusion`) [README.md:65-68](). Rather than maintaining monolithic backends, Burn layers functionality by wrapping base backends in generic decorator structs [README.md:65-68]().

For example, a GPU backend like `CubeBackend` from `burn-cubecl` is wrapped by a fusion layer (`Fusion<B>`) and subsequently by an autodiff layer (`Autodiff<B>`) to track computation graphs for gradient calculation [crates/burn/Cargo.toml:110-116]().

Title: Backend Decorator Composition

```mermaid
graph LR
    subgraph Application["crates/burn-train"]
        UserCode["SupervisedTraining"]
    end

    subgraph Decorators
        AutodiffLayer["Autodiff<B> (burn-autodiff)"]
        FusionLayer["Fusion<B> (burn-fusion)"]
    end

    subgraph BaseBackend["Base Backend Crate"]
        CubeBackend["CubeBackend (burn-cubecl)"]
    end

    UserCode --> AutodiffLayer --> FusionLayer --> CubeBackend
```

This layering enables flexible runtime or compile-time backend construction, allowing features to be added or omitted as needed without duplicating implementation logic [README.md:65-68]().

For details on crate composition, see [Crate Structure](#1.1).

Sources: [README.md:65-68](), [crates/burn/Cargo.toml:110-116]()

## Crate Organization Overview

Burn is organized as a workspace containing multiple modular crates, allowing users to tailor their dependency footprint [README.md:15-17](), [crates/burn/Cargo.toml:5-11]().

The primary crates include:

- `burn-tensor` — Tensor types and numerical operations [crates/burn-tensor/Cargo.toml:9]()
- `burn-backend` — Backend trait definitions and low-level compute kernel abstractions [crates/burn-tensor/Cargo.toml:88]()
- `burn-core` — Core traits and utilities for models and tensor operations [crates/burn-core/Cargo.toml:9]()
- `burn-nn` — Neural network layers and module operations [crates/burn/Cargo.toml:158]()
- `burn-optim` — Optimizers for training [crates/burn/Cargo.toml:159]()
- `burn-store` — Model persistence, loading, and saving weights [crates/burn/Cargo.toml:157]()

Supporting crates implement specific backends (`burn-cuda`, `burn-wgpu`, `burn-flex`, `burn-cpu`) and decorators [README.md:80-91](), [crates/burn-core/Cargo.toml:156-159](). For a detailed dependency graph and modular breakdown, see [Crate Structure](#1.1).

Sources: [README.md:80-91](), [crates/burn/Cargo.toml:150-162](), [crates/burn-tensor/Cargo.toml:9-88](), [crates/burn-core/Cargo.toml:9]()

## Feature Flags and Backend Selection

The Burn ecosystem manages target-specific features, backends, and optimization layers through Cargo feature flags [README.md:102-143](). Users enable features corresponding to hardware accelerators (CUDA, ROCm, Metal, Vulkan, WebGPU via WGPU/CubeCL), optimization layers (`autodiff`, `fusion`), or platform capabilities at compile time [README.md:124-143]().

The `burn-dispatch` crate manages runtime backend selection via the dispatch abstraction, which invokes the appropriate backend code depending on the selected device [crates/burn-tensor/Cargo.toml:89](). Additionally, the `burn-backend-extension` crate enables users to extend backends with custom kernels [crates/burn/Cargo.toml:145]().

For an in-depth explanation of feature flags, backend configuration, and custom extension patterns, see [Feature Flags and Backend Selection](#1.2).

Sources: [README.md:102-143](), [crates/burn/Cargo.toml:29-149](), [crates/burn-tensor/Cargo.toml:89]()

## Assets and Documentation Resources

The `assets/` directory at the repository root contains branding assets such as logos (`assets/burn-symbol-colour.svg`) and promotional graphics (`assets/ember-blazingly-fast.png`) used within documentation and project materials [README.md:2-48]().

Sources: [README.md:2-48]()

---

This page introduces Burn's high-level architecture and design goals, setting the context for more detailed sections on crate organization and feature management.

---

