# Page: Overview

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

# Page: Crate Structure

# Crate Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/burn-autodiff/Cargo.toml](crates/burn-autodiff/Cargo.toml)
- [crates/burn-backend-tests/Cargo.toml](crates/burn-backend-tests/Cargo.toml)
- [crates/burn-backend/Cargo.toml](crates/burn-backend/Cargo.toml)
- [crates/burn-core/Cargo.toml](crates/burn-core/Cargo.toml)
- [crates/burn-cubecl-fusion/Cargo.toml](crates/burn-cubecl-fusion/Cargo.toml)
- [crates/burn-cubecl/Cargo.toml](crates/burn-cubecl/Cargo.toml)
- [crates/burn-cubecl/src/kernel/attention/mod.rs](crates/burn-cubecl/src/kernel/attention/mod.rs)
- [crates/burn-cuda/Cargo.toml](crates/burn-cuda/Cargo.toml)
- [crates/burn-dataset/Cargo.toml](crates/burn-dataset/Cargo.toml)
- [crates/burn-dispatch/Cargo.toml](crates/burn-dispatch/Cargo.toml)
- [crates/burn-fusion/Cargo.toml](crates/burn-fusion/Cargo.toml)
- [crates/burn-no-std-tests/Cargo.toml](crates/burn-no-std-tests/Cargo.toml)
- [crates/burn-router/Cargo.toml](crates/burn-router/Cargo.toml)
- [crates/burn-store/Cargo.toml](crates/burn-store/Cargo.toml)
- [crates/burn-tensor/Cargo.toml](crates/burn-tensor/Cargo.toml)
- [crates/burn-train/Cargo.toml](crates/burn-train/Cargo.toml)
- [crates/burn-vision/Cargo.toml](crates/burn-vision/Cargo.toml)
- [crates/burn-wgpu/Cargo.toml](crates/burn-wgpu/Cargo.toml)
- [crates/burn/Cargo.toml](crates/burn/Cargo.toml)
- [crates/burn/src/lib.rs](crates/burn/src/lib.rs)
- [examples/dqn-agent/Cargo.toml](examples/dqn-agent/Cargo.toml)
- [examples/modern-lstm/Cargo.toml](examples/modern-lstm/Cargo.toml)
- [examples/wgan/Cargo.toml](examples/wgan/Cargo.toml)
- [xtask/Cargo.toml](xtask/Cargo.toml)
- [xtask/src/commands/build.rs](xtask/src/commands/build.rs)
- [xtask/src/commands/doc.rs](xtask/src/commands/doc.rs)
- [xtask/src/commands/test.rs](xtask/src/commands/test.rs)
- [xtask/src/commands/validate.rs](xtask/src/commands/validate.rs)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



## Purpose and Scope

This document provides a technical overview of the modular crate organization of the Burn deep learning framework. It details the workspace layout, dependency graph, relationships between foundational crates (`burn-tensor`, `burn-backend`, `burn-core`, `burn-nn`, `burn-optim`, `burn-store`), hardware backends, high-level features, and feature flag systems.

Sources: [Cargo.toml:1-12](), [crates/burn/Cargo.toml:1-144](), [crates/burn-core/Cargo.toml:1-189]()

## Workspace Organization

Burn is structured as a Cargo workspace with strict separation between core libraries, hardware backends, domain extensions, and build tools. This design enables selective compilation, feature gating, and compatibility with `no_std` environments.

Title: "Workspace Member Structure"
```mermaid
graph TB
    Root["Cargo.toml"] --> WorkspaceMembers["workspace.members"]
    WorkspaceMembers --> CratesWildcard["crates/*"]
    WorkspaceMembers --> ExamplesWildcard["examples/*"]
    WorkspaceMembers --> XtaskCrate["xtask/"]
```
Sources: [Cargo.toml:1-11]()

- **Root `Cargo.toml`**: Defines workspace settings, MSRV, workspace lints, and shared dependency versions (`workspace.dependencies`) [Cargo.toml:1-195]().
- **`crates/`**: Houses all core library crates, hardware backends, decorators, and utilities [Cargo.toml:5]().
- **`examples/`**: Contains standalone runnable examples demonstrating framework usage [Cargo.toml:9]().
- **`xtask/`**: Custom development task runner for building, testing, linting, and documentation generation [Cargo.toml:10]().

Sources: [Cargo.toml:1-12]()

## Crate Hierarchy and Dependency Graph

Burn crates form a layered architecture progressing from low-level runtime foundations to high-level neural network abstractions and user facades.

Title: "Crate Dependency Hierarchy"
```mermaid
graph TB
    subgraph "Foundation"
        BurnStd["burn-std"]
        BurnBackend["burn-backend"]
        BurnDispatch["burn-dispatch"]
    end
    
    subgraph "Abstractions"
        BurnTensor["burn-tensor"]
        BurnIR["burn-ir"]
        BurnDerive["burn-derive"]
    end
    
    subgraph "ML_Primitives"
        BurnCore["burn-core"]
        BurnNN["burn-nn"]
        BurnOptim["burn-optim"]
        BurnDataset["burn-dataset"]
    end
    
    subgraph "Backends"
        BurnWGPU["burn-wgpu"]
        BurnCUDA["burn-cuda"]
        BurnROCM["burn-rocm"]
        BurnFlex["burn-flex"]
        BurnCPU["burn-cpu"]
        BurnCubeCL["burn-cubecl"]
    end
    
    subgraph "Decorators"
        BurnFusion["burn-fusion"]
        BurnAutodiff["burn-autodiff"]
        BurnCubeCLFusion["burn-cubecl-fusion"]
    end
    
    subgraph "HighLevel"
        BurnTrain["burn-train"]
        BurnStore["burn-store"]
        BurnRL["burn-rl"]
    end
    
    subgraph "UserFacing"
        Burn["burn"]
    end
    
    BurnStd --> BurnBackend
    BurnStd --> BurnTensor
    BurnBackend --> BurnTensor
    BurnBackend --> BurnIR
    BurnDispatch --> BurnTensor
    
    BurnTensor --> BurnCore
    BurnDerive --> BurnCore
    BurnBackend --> BurnCore
    
    BurnCore --> BurnNN
    BurnCore --> BurnOptim
    BurnCore --> BurnDataset
    BurnCore --> BurnTrain
    
    BurnBackend --> BurnWGPU
    BurnBackend --> BurnCUDA
    BurnBackend --> BurnROCM
    BurnBackend --> BurnFlex
    BurnBackend --> BurnCPU
    BurnBackend --> BurnCubeCL
    
    BurnIR --> BurnFusion
    BurnBackend --> BurnAutodiff
    BurnFusion --> BurnCubeCLFusion
    BurnCubeCL --> BurnCubeCLFusion
    
    BurnCore --> BurnStore
    BurnOptim --> BurnTrain
    BurnTrain --> BurnRL
    
    BurnCore --> Burn
    BurnNN --> Burn
    BurnOptim --> Burn
    BurnTrain -.optional.-> Burn
    BurnStore -.optional.-> Burn
    BurnAutodiff -.optional.-> Burn
    BurnRL -.optional.-> Burn
```
Sources: [crates/burn/Cargo.toml:144-168](), [crates/burn-core/Cargo.toml:134-170](), [crates/burn-tensor/Cargo.toml:81-92]()

## Core Crate Architecture (Natural Language to Code Entity Space)

Title: "Core Crate Architecture Mapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        TensorAPI["Tensor API"]
        BackendContract["Backend Contract"]
        ModuleSystem["Module & Parameters"]
        DispatchLayer["Runtime Dispatch"]
    end
    
    subgraph "CodeEntitySpace"
        TensorStruct["burn_tensor::tensor::Tensor"]
        BackendTrait["burn_backend::Backend"]
        ModuleTrait["burn_core::module::Module"]
        DispatchDevice["burn_dispatch::DispatchDevice"]
    end
    
    TensorAPI --> TensorStruct
    BackendContract --> BackendTrait
    ModuleSystem --> ModuleTrait
    DispatchLayer --> DispatchDevice
```
Sources: [crates/burn-core/Cargo.toml:134-159](), [crates/burn-tensor/Cargo.toml:75-91](), [crates/burn/Cargo.toml:144-158]()

## Backend and Decorator Architecture (Natural Language to Code Entity Space)

Title: "Backend and Decorator Architecture Mapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        AutodiffDecorator["Autodiff Decorator"]
        FusionDecorator["Kernel Fusion Decorator"]
        PureRustCPU["Pure-Rust CPU Backend"]
        GPUCompiler["GPU JIT Compiler Backend"]
        BackendExtension["Backend Extension API"]
    end
    
    subgraph "CodeEntitySpace"
        AutodiffStruct["burn_autodiff::Autodiff"]
        FusionStruct["burn_fusion::Fusion"]
        FlexBackend["burn_flex::FlexBackend"]
        CubeBackend["burn_cubecl::CubeBackend"]
        BackendExtensionCrate["burn_backend_extension::BackendExtension"]
    end
    
    AutodiffDecorator --> AutodiffStruct
    FusionDecorator --> FusionStruct
    PureRustCPU --> FlexBackend
    GPUCompiler --> CubeBackend
    BackendExtension --> BackendExtensionCrate
```
Sources: [crates/burn-core/Cargo.toml:135](), [crates/burn-tensor/Cargo.toml:60](), [crates/burn-cubecl/Cargo.toml:1-49]()

## Top-Level `burn` Crate and Feature Flags

The primary user-facing crate `burn` aggregates framework functionality conditionally using Cargo feature flags. This enables modular compilation, embedded `no_std` builds, or full-featured GPU training pipelines [crates/burn/src/lib.rs:1-140]().

| Feature Category | Feature Flags | Effect / Enabled Crates |
|------------------|---------------|------------------------|
| **Core** | `default` | Enables `std`, `optim`, `burn-core`, `burn-nn`, and core domain features [crates/burn/Cargo.toml:28-39]() |
| | `std` | Enables standard library features across subcrates [crates/burn/Cargo.toml:54-61]() |
| **Training & RL** | `train`, `rl` | Enables training orchestration (`burn-train`), optimizers, datasets, and reinforcement learning (`burn-rl`) [crates/burn/Cargo.toml:76-109]() |
| **Backends** | `wgpu`, `cuda`, `rocm`, `metal`, `vulkan`, `webgpu`, `cpu`, `flex` | Enables hardware execution backends and runtimes [crates/burn/Cargo.toml:131-143]() |
| **Backend Features** | `simd`, `rayon`, `autotune`, `fusion`, `autodiff`, `persistence` | Enables specialized vectorization, multi-threading, kernel fusion, autodiff, and disk caching [crates/burn/Cargo.toml:111-129]() |

Sources: [crates/burn/Cargo.toml:28-149](), [crates/burn/src/lib.rs:1-140]()

## Foundation and Core Framework Crates

- **`burn-std`**: Provides core platform-agnostic utilities and traits supporting both `std` and `no_std` targets [crates/burn-tensor/Cargo.toml:33-35](), [crates/burn-core/Cargo.toml:148]().
- **`burn-backend`**: Defines the foundational `Backend` trait abstracting tensor operations and device descriptors [crates/burn-tensor/Cargo.toml:88](), [crates/burn-core/Cargo.toml:162]().
- **`burn-tensor`**: Implements the user-facing `Tensor<D, K>` type, generic over rank `D` and kind `K`, delegating operations via `burn-dispatch` [crates/burn-tensor/Cargo.toml:81-89]().
- **`burn-core`**: Bundles neural network modules, parameter wrappers, persistence via `burn-pack`, configuration macros, and dataset APIs [crates/burn-core/Cargo.toml:1-189]().
- **`burn-nn`**: Implements pre-built layers, activation functions, and loss functions [crates/burn/Cargo.toml:158]().
- **`burn-optim`**: Provides optimization algorithms (SGD, Adam, AdamW, etc.), gradient clipping, and gradient accumulation [crates/burn/Cargo.toml:160]().
- **`burn-store`**: Handles serialization and loading of weights across SafeTensors, PyTorch `.pt/.pth`, and Burnpack formats [crates/burn/Cargo.toml:157]().

Sources: [crates/burn-tensor/Cargo.toml:81-89](), [crates/burn-core/Cargo.toml:136-160](), [crates/burn/Cargo.toml:148-158]()

## Backend Implementations and Decorator Crates

Backends translate tensor operations into target-specific hardware instructions, while decorator crates wrap backends to provide cross-cutting capabilities such as automatic differentiation and kernel fusion.

- **CubeCL-Based Backends** (`burn-cubecl`, `burn-wgpu`, `burn-cuda`, `burn-rocm`, `burn-cpu`): Compile runtime compute shaders dynamically using the CubeCL JIT compilation system [crates/burn-cubecl/Cargo.toml:1-49]().
- **Pure-Rust CPU Backend (`burn-flex`)**: Provides an `Arc`-based Copy-On-Write CPU tensor runtime with optional SIMD via `macerator` and multi-threading via `rayon` [crates/burn/Cargo.toml:136](), [crates/burn-core/Cargo.toml:83]().
- **Decorator Crates**:
  - `burn-autodiff`: Intercepts graph execution to record operations and run backward gradient passes [crates/burn/Cargo.toml:115]().
  - `burn-fusion` / `burn-cubecl-fusion`: Fuses sequential element-wise and reduction kernels into single GPU/CPU dispatches to eliminate memory roundtrips [crates/burn-cubecl/Cargo.toml:72](), [crates/burn-cubecl-fusion/Cargo.toml:1-15]().

Sources: [crates/burn-cubecl/Cargo.toml:1-49](), [crates/burn-fusion/Cargo.toml:1-12]()

## Training, Optimization, Dataset, and Storage Crates

| Crate | Purpose | Key Roles and Features |
|-------|---------|-----------------------|
| `burn-train` | Training Pipeline | Defines `TrainStep` and `InferenceStep` traits, `SupervisedTraining` orchestrators, early stopping, checkpointing, and metrics reporting [crates/burn/Cargo.toml:156]() |
| `burn-optim` | Optimization | Implements optimizer states, learning rate scheduling, and gradient clipping primitives [crates/burn/Cargo.toml:160]() |
| `burn-dataset` | Data Loading | Provides `Dataset` and `DataLoader` abstractions, batching, CSV, SQLite/Turso integration, and HuggingFace dataset downloaders [crates/burn-dataset/Cargo.toml:1-85]() |
| `burn-store` | Persistence | Implements serialization apps, tensor remapping, and format support for SafeTensors and PyTorch state dicts [crates/burn/Cargo.toml:157]() |
| `burn-rl` | Reinforcement Learning | Implements environment traits, policy learners, and transition buffers for agents like DQN [crates/burn/Cargo.toml:161]() |

Sources: [crates/burn/Cargo.toml:148-162](), [crates/burn-dataset/Cargo.toml:1-85]()

---

## Summary Table of Core Crates

| Crate           | Role                                                | Dependencies / Notes                    |
|-----------------|-----------------------------------------------------|---------------------------------------|
| `burn-std`      | Platform agnostic utilities (`no_std` compatible)   | Foundation                           |
| `burn-backend`  | Backend trait and device primitives                  | Depends on `burn-std`                 |
| `burn-dispatch` | Backend selection and dynamic dispatch               | Depends on `burn-backend`             |
| `burn-tensor`   | Tensor data structure and operations API             | Depends on `burn-dispatch`            |
| `burn-core`     | Modules, parameters, serialization (burn-pack)      | Depends on `burn-tensor`, `burn-backend` |
| `burn-nn`       | Neural network layers and activations                | Depends on `burn-core`                 |
| `burn-optim`    | Optimizers and optimization tools                    | Depends on `burn-core`                 |
| `burn-store`    | Model storage and checkpoint loading                 | Depends on `burn-core`                 |
| `burn-train`    | Training pipeline and ML workflow                     | Depends on `burn-core`, `burn-optim` |
| `burn-dataset`  | Dataset API and data loaders                          | Optional for `burn-core`               |
| `burn-autodiff` | Autodiff decorator backend                            | Depends on `burn-backend`             |
| `burn-fusion`   | Kernel fusion decorator backend                       | Depends on `burn-backend` and `burn-ir` |
| `burn-cubecl`   | CubeCL GPU/CPU backend runtime family                | Depends on `burn-backend`             |

Sources: [crates/burn/Cargo.toml:1-144](), [crates/burn-core/Cargo.toml:1-189](), [crates/burn-tensor/Cargo.toml:1-91]()

---

# Page: Feature Flags and Backend Selection

# Feature Flags and Backend Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burn-book/src/building-blocks/autodiff.md](burn-book/src/building-blocks/autodiff.md)
- [burn-book/src/building-blocks/backend.md](burn-book/src/building-blocks/backend.md)
- [crates/burn-backend-extension/src/catalog.rs](crates/burn-backend-extension/src/catalog.rs)
- [crates/burn-backend-extension/src/derive.rs](crates/burn-backend-extension/src/derive.rs)
- [crates/burn-backend-extension/src/dispatch.rs](crates/burn-backend-extension/src/dispatch.rs)
- [crates/burn-backend-extension/src/extension.rs](crates/burn-backend-extension/src/extension.rs)
- [crates/burn-backend-extension/src/fusion.rs](crates/burn-backend-extension/src/fusion.rs)
- [crates/burn-backend-extension/src/lib.rs](crates/burn-backend-extension/src/lib.rs)
- [crates/burn-backend-extension/src/remote.rs](crates/burn-backend-extension/src/remote.rs)
- [crates/burn-backend-extension/src/routing.rs](crates/burn-backend-extension/src/routing.rs)
- [crates/burn-core/src/backend.rs](crates/burn-core/src/backend.rs)
- [crates/burn-cpu/Cargo.toml](crates/burn-cpu/Cargo.toml)
- [crates/burn-dispatch/build.rs](crates/burn-dispatch/build.rs)
- [crates/burn-dispatch/src/device.rs](crates/burn-dispatch/src/device.rs)
- [crates/burn-dispatch/src/lib.rs](crates/burn-dispatch/src/lib.rs)
- [crates/burn-dispatch/src/macros.rs](crates/burn-dispatch/src/macros.rs)
- [crates/burn-dispatch/src/ops/qtensor.rs](crates/burn-dispatch/src/ops/qtensor.rs)
- [crates/burn-dispatch/src/tensor.rs](crates/burn-dispatch/src/tensor.rs)
- [crates/burn-rocm/Cargo.toml](crates/burn-rocm/Cargo.toml)
- [crates/burn-tensor/src/device.rs](crates/burn-tensor/src/device.rs)
- [crates/burn/tests/backend_extension_runtime.rs](crates/burn/tests/backend_extension_runtime.rs)
- [examples/server/Cargo.toml](examples/server/Cargo.toml)

</details>



## Purpose and Scope

This page details the feature flag system for enabling various backends, optimization layers, and platform-specific capabilities in Burn. It explains how runtime backend selection is achieved through the `burn-dispatch` crate and the `DispatchDevice` abstraction, enabling multi-backend support. Additionally, it describes the `burn-backend-extension` crate, which provides procedural macros for defining custom backend extensions and managing the dispatch boundary for user-defined traits.

Sources: [crates/burn-dispatch/src/lib.rs:20-38](), [crates/burn-backend-extension/src/lib.rs:1-17]()

---

## Feature Flag Architecture

Burn's modular design relies on Cargo feature flags to selectively compile and include support for different backends, optimization layers, and platform-specific features. This approach enables fine-grained control over dependencies and capabilities to tailor builds to target environments.

The main crate architecture relies on granular features defined across `burn-dispatch`, `burn-tensor`, and backend crates. Features are categorized as follows:

| Category        | Description                                | Key Features                              |
|-----------------|--------------------------------------------|------------------------------------------|
| **Backends**    | Enable hardware execution engines.         | `flex`, `wgpu`, `cuda`, `rocm`, `cpu`, `remote` |
| **Decorators**  | Add extended capabilities to backends.     | `autodiff`, `fusion`                     |
| **Optimizations**| Enable performance enhancements.            | `autotune`, `simd`, `rayon`, `x86-v4`     |
| **Runtime**     | Dynamic dispatch and lifecycle layers.     | `capture`, `shard`, `remote-websocket` |

This system allows multiple backends and optional layers to be enabled concurrently, with selective runtime dispatch to preserve flexibility.

Sources: [crates/burn-dispatch/src/lib.rs:22-38](), [crates/burn-dispatch/Cargo.toml:40-62]()

---

## Backend Selection Features and Matrix

Backends provide the hardware execution implementations of Burn's tensor operations, each implementing the `Backend` trait from `burn-backend` [crates/burn-backend/src/backend/base.rs:117-135]().

### Primary Backend Features

| Feature  | Target Hardware        | Implementation Detail                                                                                   |
|----------|-----------------------|---------------------------------------------------------------------------------------------------------|
| `flex`   | CPU                   | High-performance Rust CPU backend with copy-on-write tensors (`burn-flex`) [crates/burn-dispatch/Cargo.toml:45]()                               |
| `wgpu`   | Cross-platform GPU     | WebGPU backend via CubeCL supporting Vulkan, Metal, DX12, WebGPU runtimes [crates/burn-dispatch/Cargo.toml:51]()                                |
| `cuda`   | NVIDIA GPU            | Native CUDA backend leveraging CubeCL [crates/burn-dispatch/Cargo.toml:44]()                                     |
| `rocm`   | AMD GPU               | ROCm/HIP backend via CubeCL [crates/burn-dispatch/Cargo.toml:46]()                                                |
| `cpu`    | CPU                   | CubeCL JIT-compiled CPU runtime [crates/burn-dispatch/Cargo.toml:52]()                                            |
| `remote` | Distributed compute   | Remote execution backend client using Iroh P2P or WebSocket transport [crates/burn-dispatch/Cargo.toml:55-59]()                                    |
| `shard`  | Sharded compute       | Experimental: tensors split over several devices [crates/burn-dispatch/Cargo.toml:62]() |
| `capture`| Graph capture         | Records operation graphs instead of executing them [crates/burn-dispatch/Cargo.toml:61]() |

Each backend is gated by a Cargo feature and compiles conditionally, enabling modular builds. The CubeCL runtimes (`cuda`, `rocm`, `cpu`, `wgpu`, `vulkan`, `metal`, `webgpu`) share a unified `Cube` variant under dispatch [crates/burn-dispatch/src/lib.rs:26-38]().

Sources: [crates/burn-tensor/src/device.rs:51-84](), [crates/burn-dispatch/src/lib.rs:26-37](), [crates/burn-dispatch/Cargo.toml:44-62]()

---

## Optimization and Decorator Features

### Kernel Fusion

The `fusion` feature enables kernel fusion optimizations primarily for CubeCL-based backends (`wgpu`, `cuda`, `rocm`, `cpu`), as well as `remote` and `router` backends [crates/burn-dispatch/Cargo.toml:68-73](). Fusion combines multiple operations into a single backend kernel, reducing memory bandwidth and improving performance. This feature requires enabling both `burn-fusion` and related runtime crates.

### Autotune

The `autotune` feature activates runtime benchmarking for kernel strategy selection [crates/burn-dispatch/Cargo.toml:66](). Burn dynamically chooses the fastest kernel implementation based on measured throughput for given tensor shapes and hardware, enhancing overall execution speed.

### Autodiff

The `autodiff` feature enables automatic differentiation for backends [crates/burn-dispatch/Cargo.toml:54](). This is implemented as a backend decorator, wrapping an inner backend to track operations and compute gradients [crates/burn-autodiff/src/backend.rs:20-26]().

Sources: [crates/burn-dispatch/src/lib.rs:20-60](), [crates/burn-dispatch/Cargo.toml:54,66-73](), [crates/burn-autodiff/src/backend.rs:20-26]()

---

## Runtime Backend Selection: `burn-dispatch` and `DispatchDevice`

The `burn-dispatch` crate provides the unified global backend type `Dispatch` [crates/burn-dispatch/src/backend.rs:133-158](). This dispatch abstraction multiplexes operations transparently across all enabled backends at runtime, eliminating the need for manual backend selection in tensor APIs.

### `DispatchDevice` Abstraction

The `DispatchDevice` enum models all possible backend devices enabled via Cargo features [crates/burn-dispatch/src/device.rs:35-64](). It acts as a tagged union (sum type), where each variant holds the backend-specific device handle or state. Backends supported include `Cube` (all CubeCL runtimes), `Flex`, `Remote`, `Capture`, `ShardedCompute`, and `Autodiff` wrappers [crates/burn-dispatch/src/device.rs:36-64]().

```rust
pub enum DispatchDevice {
    #[cfg(cube_backend)]
    Cube(CubeDevice),
    #[cfg(feature = "flex")]
    Flex(FlexDevice),
    #[cfg(feature = "remote")]
    Remote(RemoteDevice),
    #[cfg(feature = "capture")]
    Capture(CaptureDevice),
    #[cfg(feature = "shard")]
    ShardedCompute(ShardedComputeDevice),
    #[cfg(feature = "autodiff")]
    Autodiff(AutodiffDevice),
}
```

This enum centralizes device management, enabling the `Dispatch` backend to route calls to the correct implementation.

Sources: [crates/burn-dispatch/src/device.rs:36-64](), [crates/burn-dispatch/src/backend.rs:169-188]()

### Device Wrapping in `burn-tensor`

The `Device` struct in `burn-tensor` wraps an opaque storage of `DispatchDevice` to hide backend type complexity from downstream compilation units, reducing compile time penalties [crates/burn-tensor/src/device.rs:112-124]().

```rust
pub struct Device {
    blob: device_opaque::Opaque,
}

impl Device {
    pub fn new(device: impl Into<DispatchDevice>) -> Self { /* ... */ }
    pub fn as_dispatch(&self) -> &DispatchDevice { /* ... */ }
}
```

This design permits generic tensor APIs to be backend-agnostic with runtime dispatch.

Sources: [crates/burn-tensor/src/device.rs:112-190]()

### Dispatch Execution Flow

The `Dispatch` type implements the `Backend` trait by matching the `DispatchDevice` variant [crates/burn-dispatch/src/backend.rs:169-188](). Operations dynamically dispatch to the concrete backend implementations.

Title: Device Abstraction and Dispatch Flow
```mermaid
graph TD
    subgraph Natural_Language_Space
        A["User instantiates a unified Device"] --> B["Runtime backend execution via Dispatch"]
    end

    subgraph Code_Entity_Space
        C["Device (crates/burn-tensor/src/device.rs)"] --> D["DispatchDevice (crates/burn-dispatch/src/device.rs)"]
        D --> E["DispatchDevice::Cube (burn-cubecl)"]
        D --> F["DispatchDevice::Flex (burn-flex)"]
        D --> G["DispatchDevice::Remote (burn-remote)"]
        D --> H["DispatchDevice::Capture (burn-capture)"]
        D --> I["DispatchDevice::ShardedCompute (burn-shard)"]
        D --> K["DispatchDevice::Autodiff (burn-autodiff)"]
        E --> J["Dispatch (crates/burn-dispatch/src/backend.rs)"]
        F --> J
        G --> J
        H --> J
        I --> J
        K --> J
    end

    A --> C
    C -->|"wraps opaque DispatchDevice"| D
    J --> B
```

Sources: [crates/burn-tensor/src/device.rs:112-184](), [crates/burn-dispatch/src/device.rs:36-64](), [crates/burn-dispatch/src/backend.rs:169-188]()

---

## Custom Backend Extensions: `burn-backend-extension`

The `burn-backend-extension` crate provides a robust procedural macro framework for defining and managing custom backend extension traits that integrate seamlessly into Burn’s dispatch system [crates/burn-backend-extension/src/lib.rs:1-70]().

### Extension Architecture

This crate supports:
- `#[backend_dispatch]`: Transforms generic `impl Trait<Self> for Dispatch` blocks into direct enum dispatch across each enabled backend [crates/burn-backend-extension/src/lib.rs:47-67]().
- `#[backend_extension]`: Generates the `Dispatch` backend implementation for user-defined backend traits, extracting backend context from input tensors and merging autodiff states [crates/burn-backend-extension/src/lib.rs:69-86](). It also supports generating lazy implementations for `Fusion<B>` [crates/burn-backend-extension/src/lib.rs:97-144]().
- `#[derive(ExtensionType)]`: Enables mapping of custom structs or enums that wrap backend tensor primitives, facilitating their passage over the dispatch boundary via the `ExtensionType` trait [crates/burn-backend-extension/src/derive.rs]().

Title: Extension and Routing Architecture
```mermaid
graph TD
    subgraph Natural_Language_Space
        L["User defines custom backend trait"] --> M["Struct/Enum arguments passed across dispatch boundary"]
        M --> N["Fusion behavior defined for custom ops"]
    end

    subgraph Code_Entity_Space
        O["#[backend_extension] (crates/burn-backend-extension/src/lib.rs)"] --> P["#[backend_dispatch] (crates/burn-backend-extension/src/lib.rs)"]
        Q["#[derive(ExtensionType)] (crates/burn-backend-extension/src/derive.rs)"] --> R["ExtensionType trait (crates/burn-core/src/backend.rs)"]
        O --> R
        O --> S["Fusion Code Generation (crates/burn-backend-extension/src/fusion.rs)"]
    end

    L --> O
    M --> Q
    N --> S
```

This architecture ensures that extensions integrate naturally with existing backend dispatch, support autodiff contexts, and enable deferred execution fusion.

Sources: [crates/burn-backend-extension/src/lib.rs:1-144](), [crates/burn-backend-extension/src/derive.rs](), [crates/burn-backend-extension/src/fusion.rs](), [crates/burn-core/src/backend.rs:44-124]()

---

## Performance Statistics Support

For CubeCL-backed devices (the `Cube` variant of `DispatchDevice`), `burn-dispatch` exposes methods to query device capabilities such as `capabilities()` to inspect hardware features, limits, and memory limits [crates/burn-dispatch/src/device.rs:72-98](). This enables adaptive kernel optimizations by inspecting properties on the underlying client [crates/burn-dispatch/src/device.rs:77-86]().

The underlying CubeCL backend exposes device identity metadata and throughput measurement capabilities which `DispatchDevice` transparently reroutes [crates/burn-dispatch/src/device.rs:72-98]().

Sources: [crates/burn-dispatch/src/device.rs:72-98]()

---

# Summary

Burn's feature-flag-driven architecture provides a powerful, flexible mechanism for selectively enabling backends, optimizations, and platform capabilities. The `burn-dispatch` crate exposes a unified `Dispatch` backend with the `DispatchDevice` abstraction for runtime backend selection and operation dispatch. Meanwhile, the `burn-backend-extension` crate enables user-defined backend extension traits with seamless integration into dispatch and autodiff contexts.

This model keeps Burn modular, extensible, and performant across diverse hardware targets and runtime conditions.

Sources: [crates/burn-dispatch/src/lib.rs:20-38](), [crates/burn-tensor/src/device.rs:112-184](), [crates/burn-dispatch/src/device.rs:36-64](), [crates/burn-dispatch/src/backend.rs:169-188](), [crates/burn-backend-extension/src/lib.rs:1-140]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [burn-book/src/SUMMARY.md](burn-book/src/SUMMARY.md)
- [burn-book/src/building-blocks/record.md](burn-book/src/building-blocks/record.md)
- [burn-book/src/building-blocks/tensor.md](burn-book/src/building-blocks/tensor.md)
- [burn-book/src/examples.md](burn-book/src/examples.md)
- [burn-book/src/overview.md](burn-book/src/overview.md)
- [contributor-book/src/overview.md](contributor-book/src/overview.md)
- [crates/burn-core/src/config.rs](crates/burn-core/src/config.rs)
- [crates/burn-tensor/src/tensor/api/base.rs](crates/burn-tensor/src/tensor/api/base.rs)
- [crates/burn-tensor/src/tensor/api/bool.rs](crates/burn-tensor/src/tensor/api/bool.rs)
- [crates/burn-tensor/src/tensor/api/check.rs](crates/burn-tensor/src/tensor/api/check.rs)
- [crates/burn-tensor/src/tensor/api/float.rs](crates/burn-tensor/src/tensor/api/float.rs)
- [crates/burn-tensor/src/tensor/api/int.rs](crates/burn-tensor/src/tensor/api/int.rs)
- [crates/burn-tensor/src/tensor/api/numeric.rs](crates/burn-tensor/src/tensor/api/numeric.rs)
- [crates/burn-tensor/src/tensor/api/orderable.rs](crates/burn-tensor/src/tensor/api/orderable.rs)
- [examples/guide/README.md](examples/guide/README.md)

</details>



This page introduces the fundamental abstractions and patterns used throughout Burn: `Tensor`, `TensorData`, `Backend`, `Module`, `Autodiff`, the Intermediate Representation (IR), and specialized math operation libraries. Each abstraction is described at a high level with links to child pages for comprehensive details.

Detailed coverage of each concept is provided in the child pages:

- [Tensor API](#2.1) — Comprehensive coverage of the `Tensor` type [crates/burn-tensor/src/tensor/api/base.rs:31-82](), its generic parameters (rank `D`, `TensorKind` `K`), creation methods, operations, ownership model, and the `TensorCheck` validation system [crates/burn-tensor/src/tensor/api/check.rs:36-39]().
- [Tensor Data and Storage](#2.2) — Internal tensor data representation, `TensorData` type, `DType` system, quantization primitives, and zero-copy loading mechanisms. Covers shape/slice utilities.
- [Backend System](#2.3) — The `Backend` trait architecture (`burn-backend` crate), how backends implement tensor operations, the `DeviceOps` trait, memory pools, and the decorator pattern for composing backend capabilities.
- [Module System](#2.4) — The `Module` derive macro, parameter management with `Param` vs `Tensor`, visitor/mapper patterns, persistence with `Records`, and the `Config` derive macro. Also covers LoRA adapters, reparameterization, and module quantization.
- [Automatic Differentiation](#2.5) — How the `Autodiff` backend tracks operations, builds computation graphs, computes gradients during backward passes, and manages memory with checkpointing strategies.
- [Intermediate Representation](#2.6) — The Burn IR system (`burn-ir` crate) for representing operations backend-agnostically. Covers operation types, tensor handles, and how fusion and router backends consume the IR. Also mentions `burn-capture`.
- [Linalg, Signal, and Einsum Operations](#2.7) — Specialized math op crates: `burn-linalg` (decompositions, solvers), `burn-signal` (FFT/signal processing), and `burn-einsum` (einstein summation), including how they layer on top of the Tensor API.

---

## Abstraction Composition

Burn’s architecture revolves around composable abstractions that interoperate seamlessly. The core entities include `Tensor`, `Device`, `Backend`, `Module`, and runtime decorators like `Autodiff` and `Fusion`. These are orchestrated in user code through procedural macros and runtime device dispatch.

Title: Core Abstraction Flow
```mermaid
graph TD
    UserCode["UserCode"]
    ModuleMacro["#[derive(Module)]"]
    ConfigMacro["#[derive(Config)]"]
    TensorStruct["Tensor<const D: usize, K>"]
    DeviceStruct["Device"]
    BackendTrait["Backend"]
    AutodiffStruct["Autodiff<B>"]
    FusionStruct["Fusion<B>"]
    CubeBackend["CubeCL Backend"]
    LearnerStruct["Learner"]
    TrainStepTrait["TrainStep"]

    UserCode --> ModuleMacro
    UserCode --> ConfigMacro
    ModuleMacro -- "defines parameters with" --> TensorStruct
    TensorStruct -- "associated with" --> DeviceStruct
    DeviceStruct -- "dispatches to" --> BackendTrait
    BackendTrait -- "wrapped by" --> AutodiffStruct
    BackendTrait -- "wrapped by" --> FusionStruct
    CubeBackend -- "implements" --> BackendTrait
    LearnerStruct -- "executes" --> TrainStepTrait
    TrainStepTrait -- "implemented by" --> ModuleMacro
```

This diagram bridges natural language roles to concrete code entities. User-defined modules and configurations rely on the `Tensor` API (`crates/burn-tensor/src/tensor/api/base.rs`), which runs operations dispatched at runtime to a selected `Device` [burn-book/src/basic-workflow/model.md:97-101](). Each `Device` uses a specific backend implementation conforming to the `Backend` trait [burn-book/src/building-blocks/backend.md:3-5](). For additional capabilities like automatic differentiation and kernel fusion, the backend can be dynamically decorated by `Autodiff` or `Fusion` wrappers [burn-book/src/building-blocks/backend.md:118-131]().

Sources: [burn-book/src/basic-workflow/model.md:97-101](), [burn-book/src/building-blocks/backend.md:3-5](), [burn-book/src/building-blocks/backend.md:118-131](), [crates/burn-tensor/src/tensor/api/base.rs:76-82]()

---

## Tensor API

`Tensor<const D: usize, K = Float>` is the central multidimensional array type in Burn, generic over rank `D` and tensor kind `K` (`Float`, `Int`, `Bool`) [burn-book/src/getting-started.md:124-128](), [crates/burn-tensor/src/tensor/api/base.rs:76-82](). Tensors do not carry a compile-time generic for backend; they execute via runtime device dispatch (`Device`) [burn-book/src/building-blocks/backend.md:3-5]().

Tensors are created via constructors like `Tensor::from_data` and `Tensor::ones_like` [burn-book/src/getting-started.md:85-86](). They support a rich set of numeric operations (`crates/burn-tensor/src/tensor/api/numeric.rs`) [crates/burn-tensor/src/tensor/api/numeric.rs:14-17](), activation functions (`crates/burn-tensor/src/tensor/api/float.rs`) [crates/burn-tensor/src/tensor/api/float.rs:37-37](), signal processing transforms, and linear algebra modules. Operations consume input tensors for in-place optimization, requiring explicit cloning for reuse [burn-book/src/basic-workflow/training.md:25-29](). Shape checks and consistency validations are ensured by the `TensorCheck` system [crates/burn-tensor/src/tensor/api/check.rs:36-39]().

Title: Tensor API and Validation Architecture
```mermaid
graph TD
    TensorStruct["Tensor<D, K>"]
    NumericTrait["Numeric"]
    TensorCheckStruct["TensorCheck"]
    BridgeTensorStruct["BridgeTensor"]
    BasicOpsTrait["BasicOps"]

    TensorStruct --> NumericTrait
    NumericTrait --> TensorCheckStruct
    TensorCheckStruct --> BridgeTensorStruct
    BridgeTensorStruct --> BasicOpsTrait
```

For details, see [Tensor API](#2.1).

Sources: [burn-book/src/getting-started.md:124-128](), [burn-book/src/building-blocks/backend.md:3-5](), [burn-book/src/getting-started.md:85-86](), [burn-book/src/basic-workflow/training.md:25-29](), [crates/burn-tensor/src/tensor/api/base.rs:76-82](), [crates/burn-tensor/src/tensor/api/numeric.rs:14-17](), [crates/burn-tensor/src/tensor/api/float.rs:37-37](), [crates/burn-tensor/src/tensor/api/check.rs:36-39]()

---

## Tensor Data and Storage

The underlying numeric data of tensors is managed by the `TensorData` type, which contains the shape, `DType` information, and a byte buffer holding the tensor’s raw elements [burn-book/src/basic-workflow/data.md:74-75](). This representation decouples the tensor API from the actual storage, allowing for flexible backend implementations and zero-copy loading strategies.

Burn supports a rich `DType` system covering standard floating-point and integer types, as well as quantization primitives to optimize for efficient storage and computation across diverse hardware. Advanced storage features include zero-copy loading for datasets or model parameters, enabling memory mapping and minimal copying when loading models from disk [burn-book/src/building-blocks/record.md:10-18]().

For details, see [Tensor Data and Storage](#2.2).

Sources: [burn-book/src/basic-workflow/data.md:74-75](), [burn-book/src/building-blocks/record.md:10-18]()

---

## Backend System

Burn’s `Backend` trait architecture (`burn-backend` crate) centralizes hardware-specific tensor operation implementations. The `Backend` abstracts over kernel executions, memory allocation, and device capabilities [burn-book/src/building-blocks/backend.md:3-5]().

Each backend implements the `DeviceOps` trait, defining primitive operations for various tensor kinds and ranks. Backends can maintain internal memory pools and device-specific context for performance. Functionalities can be composed dynamically using the decorator pattern, where capabilities like automatic differentiation (`Autodiff`) and kernel fusion (`Fusion`) wrap an existing `Backend`, intercept operations, and augment execution behavior transparently [burn-book/src/building-blocks/backend.md:118-131]().

For details, see [Backend System](#2.3).

Sources: [burn-book/src/building-blocks/backend.md:3-5](), [burn-book/src/building-blocks/backend.md:118-131]()

---

## Module System

Neural network layers and models are defined as Rust structs annotated with the `#[derive(Module)]` macro [burn-book/src/basic-workflow/model.md:39-41](). This macro transforms the struct into a parameter container, supporting parameter initialization, state visiting, and device transfer.

Parameters inside modules are represented as `Param<Tensor<D>>` to distinguish trainable parameters from fixed constants. Parameters carry unique IDs to aid in optimizations and are serializable to/from persistent storage using `Records` [burn-book/src/building-blocks/record.md:23-30](). Hyperparameters and configuration data are managed by the `#[derive(Config)]` macro, which generates builders and validation code for flexible model instantiation [burn-book/src/basic-workflow/training.md:73-73]().

For details, see [Module System](#2.4).

Sources: [burn-book/src/basic-workflow/model.md:39-41](), [burn-book/src/basic-workflow/training.md:73-73](), [burn-book/src/building-blocks/record.md:23-30]()

---

## Automatic Differentiation

The `Autodiff` backend decorator intercepts tensor operations to build a computation graph during forward passes, recording metadata about operations and dependencies [burn-book/src/building-blocks/autodiff.md:3-5]().

During backward passes, it computes gradients by traversing the graph, using first-order differentiation only [burn-book/src/building-blocks/autodiff.md:135-136](). Memory management uses checkpointing strategies to balance computational cost with memory usage. `Autodiff` integrates seamlessly with any base backend by wrapping its operations and can be toggled independently per device context [burn-book/src/building-blocks/backend.md:118-131]().

For details, see [Automatic Differentiation](#2.5).

Sources: [burn-book/src/building-blocks/autodiff.md:3-5](), [burn-book/src/building-blocks/autodiff.md:135-136](), [burn-book/src/building-blocks/backend.md:118-131]()

---

## Intermediate Representation

The Burn Intermediate Representation (IR) system, implemented in the `burn-ir` crate, models tensor operations and computation graphs in a backend-agnostically way. It defines operation types, tensor handles, and metadata, facilitating graph-level optimizations, analysis, and kernel fusion.

Backends like `Fusion` and `Router` consume the IR to optimize execution or route operations dynamically. The IR supports operation capture via the `burn-capture` crate, enabling tracing and caching of executed kernels [crates/burn-tensor/src/tensor/api/base.rs:157-160]().

For details, see [Intermediate Representation](#2.6).

Sources: [crates/burn-tensor/src/tensor/api/base.rs:157-160]()

---

## Linalg, Signal, and Einsum Operations

Specialized math operation libraries extend the core Tensor API with advanced mathematical capabilities across separate crates:
- `burn-linalg`: Matrix decompositions, linear solvers, and advanced matrix operations.
- `burn-signal`: Fast Fourier Transforms (FFT) and signal processing utilities.
- `burn-einsum`: Einstein summation notation for complex tensor contractions.

These modules layer directly on top of the core `Tensor` API and backend dispatch system.

For details, see [Linalg, Signal, and Einsum Operations](#2.7).

Sources: []()

---

# Page: Tensor API

# Tensor API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burn-book/src/building-blocks/tensor.md](burn-book/src/building-blocks/tensor.md)
- [crates/burn-backend-tests/benches/binary_ops.rs](crates/burn-backend-tests/benches/binary_ops.rs)
- [crates/burn-backend-tests/tests/autodiff/fmod.rs](crates/burn-backend-tests/tests/autodiff/fmod.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/fmod.rs](crates/burn-backend-tests/tests/tensor/float/ops/fmod.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/padding.rs](crates/burn-backend-tests/tests/tensor/float/ops/padding.rs)
- [crates/burn-backend-tests/tests/tensor/float/stats/cov.rs](crates/burn-backend-tests/tests/tensor/float/stats/cov.rs)
- [crates/burn-backend-tests/tests/tensor/float/stats/median.rs](crates/burn-backend-tests/tests/tensor/float/stats/median.rs)
- [crates/burn-backend-tests/tests/tensor/float/stats/mod.rs](crates/burn-backend-tests/tests/tensor/float/stats/mod.rs)
- [crates/burn-backend-tests/tests/tensor/float/stats/var.rs](crates/burn-backend-tests/tests/tensor/float/stats/var.rs)
- [crates/burn-nn/src/modules/norm/group.rs](crates/burn-nn/src/modules/norm/group.rs)
- [crates/burn-nn/src/modules/norm/layer.rs](crates/burn-nn/src/modules/norm/layer.rs)
- [crates/burn-nn/src/modules/norm/local_response.rs](crates/burn-nn/src/modules/norm/local_response.rs)
- [crates/burn-nn/src/modules/norm/mod.rs](crates/burn-nn/src/modules/norm/mod.rs)
- [crates/burn-nn/src/modules/norm/rms.rs](crates/burn-nn/src/modules/norm/rms.rs)
- [crates/burn-tensor/src/tensor/api/base.rs](crates/burn-tensor/src/tensor/api/base.rs)
- [crates/burn-tensor/src/tensor/api/bool.rs](crates/burn-tensor/src/tensor/api/bool.rs)
- [crates/burn-tensor/src/tensor/api/cartesian_grid.rs](crates/burn-tensor/src/tensor/api/cartesian_grid.rs)
- [crates/burn-tensor/src/tensor/api/check.rs](crates/burn-tensor/src/tensor/api/check.rs)
- [crates/burn-tensor/src/tensor/api/float.rs](crates/burn-tensor/src/tensor/api/float.rs)
- [crates/burn-tensor/src/tensor/api/fmod.rs](crates/burn-tensor/src/tensor/api/fmod.rs)
- [crates/burn-tensor/src/tensor/api/int.rs](crates/burn-tensor/src/tensor/api/int.rs)
- [crates/burn-tensor/src/tensor/api/numeric.rs](crates/burn-tensor/src/tensor/api/numeric.rs)
- [crates/burn-tensor/src/tensor/api/orderable.rs](crates/burn-tensor/src/tensor/api/orderable.rs)
- [crates/burn-tensor/src/tensor/api/pad.rs](crates/burn-tensor/src/tensor/api/pad.rs)
- [crates/burn-tensor/src/tensor/api/trunc.rs](crates/burn-tensor/src/tensor/api/trunc.rs)
- [crates/burn-tensor/src/tensor/stats/mod.rs](crates/burn-tensor/src/tensor/stats/mod.rs)

</details>



This page provides comprehensive technical coverage of the `Tensor` type in Burn, detailing its generic parameters (compile-init rank `D`, tensor kind `K`), runtime data type system (`DType`), initialization methods, memory ownership model, operation libraries, and the internal `TensorCheck` validation system.

---

## Overview

The `Tensor` API serves as Burn's foundational multidimensional array abstraction, bridging high-level deep learning models with heterogeneous backend execution engines [crates/burn-tensor/src/tensor/api/base.rs:31-82](). Key architectural properties include:
- **Compile-Time Rank (`D`)**: Statically enforces tensor dimensionality [burn-book/src/building-blocks/tensor.md:70-75]().
- **Tensor Kind (`K`)**: Categorizes tensors into `Float`, `Int`, or `Bool` via the `Basic` trait [crates/burn-tensor/src/tensor/api/base.rs:75-82]().
- **Backend-Agnostic Primitive**: Encapsulates a `BridgeTensor` handle that delegates execution to active backends [crates/burn-tensor/src/tensor/api/base.rs:80-81]().
- **Strict Ownership**: Adopts Rust ownership semantics where operations consume their inputs, requiring explicit cloning or utilizing in-place mutation when reference counts permit [burn-book/src/building-blocks/tensor.md:133-171](), [crates/burn-tensor/src/tensor/api/base.rs:105-151]().

Sources:
- [burn-book/src/building-blocks/tensor.md:70-171]()
- [crates/burn-tensor/src/tensor/api/base.rs:31-82]()

---

## Tensor Structure and Generic Parameters

Title: "Tensor Struct Generic Architecture"
```mermaid
graph TB
    subgraph "Tensor<const D: usize, K = Float>"
        TensorStruct["TensorStruct"]
        PrimitiveField["primitive: BridgeTensor"]
        PhantomField["_kind: PhantomData<K>"]
    end

    subgraph "Generic Parameters"
        ConstD["const D: usize"]
        KindK["K: Basic"]
    end

    subgraph "Kind Implementations"
        FloatKind["Float"]
        IntKind["Int"]
        BoolKind["Bool"]
    end

    TensorStruct --> ConstD
    TensorStruct --> KindK
    TensorStruct --> PrimitiveField
    TensorStruct --> PhantomField
    KindK -.-> FloatKind
    KindK -.-> IntKind
    KindK -.-> BoolKind
```
Sources:
- [crates/burn-tensor/src/tensor/api/base.rs:75-82]()

The `Tensor` struct is defined with two generic parameters: a const generic rank `D` and an element kind `K` that defaults to `Float` [crates/burn-tensor/src/tensor/api/base.rs:75-82](). 

| Parameter | Type / Constraint | Role |
|-----------|------------------|------|
| `D` | `const usize` | Represents the rank (number of dimensions) of the tensor at compile time [burn-book/src/building-blocks/tensor.md:70-75](). |
| `K` | `K: Basic` | Categorizes the tensor into `Float`, `Int`, or `Bool`, determining valid mathematical and logical operations [crates/burn-tensor/src/tensor/api/base.rs:75-82](). |

Sources:
- [burn-book/src/building-blocks/tensor.md:70-75]()
- [crates/burn-tensor/src/tensor/api/base.rs:75-82]()

---

## Data Type System and Initialization

### Runtime DTypes and Device Settings
While `K` defines the major category (`Float`, `Int`, `Bool`), the exact bit-width (`F32`, `F64`, `F16`, `BF16`, `I64`, `I32`, `I16`, `I8`) is a runtime property managed via `DType` [burn-book/src/building-blocks/tensor.md:13-27](). Each device maintains default data types that lock permanently upon the first tensor allocation or operation on that device [burn-book/src/building-blocks/tensor.md:43-48]().

```rust, ignore
// Device configuration before first use
let mut device = Device::wgpu(Default::default());
device.configure((FloatDType::F16, IntDType::I32))?;
let x = Tensor::<2>::zeros([2, 3], &device); // Uses device default (F16)
let x_f64 = Tensor::<2>::zeros([2, 3], (&device, DType::F64)); // Explicit dtype override
```

Sources:
- [burn-book/src/building-blocks/tensor.md:13-68]()

### Initialization Methods
Tensors are initialized primarily through `TensorData` or helper functions [burn-book/src/building-blocks/tensor.md:87-94]().

| Method | Signature / Description | Sources |
|--------|-------------------------|---------|
| `Tensor::from_data` | Creates a tensor from a `TensorData` container and device. | [burn-book/src/building-blocks/tensor.md:89-94]() |
| `Tensor::from_floats` | Converts `f32` arrays/iterators into a `Float` tensor. | [crates/burn-tensor/src/tensor/api/float.rs:166-168]() |
| `Tensor::from_ints` | Converts integer arrays into an `Int` tensor. | [crates/burn-tensor/src/tensor/api/int.rs:53-55]() |
| `Tensor::from_bool` | Converts boolean arrays into a `Bool` tensor. | [crates/burn-tensor/src/tensor/api/bool.rs:41-43]() |
| `Tensor::zeros` / `Tensor::ones` | Fills a shape with `0` or `1` values. | [burn-book/src/building-blocks/tensor.md:17-18]() |
| `Tensor::arange` / `arange_step` | Generates 1D integer sequences across a range. | [crates/burn-tensor/src/tensor/api/int.rs:11-38]() |

Sources:
- [burn-book/src/building-blocks/tensor.md:87-128]()
- [crates/burn-tensor/src/tensor/api/base.rs:177-183]()
- [crates/burn-tensor/src/tensor/api/float.rs:166-168]()
- [crates/burn-tensor/src/tensor/api/int.rs:11-55]()
- [crates/burn-tensor/src/tensor/api/bool.rs:41-43]()

---

## Ownership, Cloning, and Mutation Model

Title: "Tensor Ownership And Mutation Lifecycle"
```mermaid
graph TB
    subgraph "OwnershipFlow"
    InputTensor["TensorD_K"] -->|ConsumedByOp| OpExecution["MathematicalOperation"]
    InputTensor -->|ExplicitClone| ClonedTensor["ClonedTensorHandle"]
    ClonedTensor -->|SafeReuse| OpExecution2["SecondOperation"]
    end

    subgraph "InplaceAndExtractionUtilities"
    MutRef["MutTensorReference"] -->|extract| OwnedPlaceholder["ExtractedTensorPlaceholder"]
    MutRef -->|inplace| MutateBuffer["MutatesBufferIfCanMutTrue"]
    end
```
Sources:
- [burn-book/src/building-blocks/tensor.md:133-171]()
- [crates/burn-tensor/src/tensor/api/base.rs:105-151]()

Because Burn tensors do not implement `Copy`, operations consume ownership of their input parameters [burn-book/src/building-blocks/tensor.md:133-152](). To enable reuse, tensors must be explicitly cloned [burn-book/src/building-blocks/tensor.md:156-160]().

- **`can_mut()`**: Queries whether the underlying buffer handle has a unique reference count (`refcount == 1`), allowing backends to perform in-place updates without copying [crates/burn-tensor/src/tensor/api/base.rs:143-151]().
- **`extract()`**: Swaps the tensor behind a `&mut` reference with an empty placeholder, allowing owned operations to be called from mutable references [crates/burn-tensor/src/tensor/api/base.rs:105-109]().
- **`inplace(func)`**: Applies a closure on an extracted tensor and stores the result back into the mutable reference [crates/burn-tensor/src/tensor/api/base.rs:121-124]().

Sources:
- [burn-book/src/building-blocks/tensor.md:133-171]()
- [crates/burn-tensor/src/tensor/api/base.rs:105-151]()

---

## Tensor Operations

Tensors provide comprehensive mathematical, logical, and structural manipulation methods categorized by element kind:

### Numeric Operations
Numeric tensors (`Float` and `Int`) support element-wise arithmetic (`add`, `sub`, `div`, `remainder`) and scalar counterparts (`add_scalar`, `sub_scalar`, `div_scalar`) [crates/burn-tensor/src/tensor/api/numeric.rs:14-203](). Integer tensors additionally expose bitwise operations (`bitwise_and`, `bitwise_or`, `bitwise_xor`, `bitwise_not`, and shift operators) [crates/burn-tensor/src/tensor/api/int.rs:110-168]().

Sources:
- [crates/burn-tensor/src/tensor/api/numeric.rs:14-203]()
- [crates/burn-tensor/src/tensor/api/int.rs:110-168]()

### Float-Specific Operations
Float tensors provide specialized mathematical functions including error function (`erf`), hypotenuse (`hypot`), reciprocal (`recip`), angle conversions (`deg2rad`, `rad2deg`), rounding (`round`, `round_to`, `floor`, `ceil`), and tensor casting [crates/burn-tensor/src/tensor/api/float.rs:37-185]().

Sources:
- [crates/burn-tensor/src/tensor/api/float.rs:37-185]()

### Orderable and Boolean Operations
- **Sorting**: Orderable tensors implement `sort`, `sort_descending`, `sort_with_indices`, and `argsort` along arbitrary dimensions [crates/burn-tensor/src/tensor/api/orderable.rs:9-187]().
- **Boolean Logic**: Boolean tensors support `bool_not`, `bool_and`, `bool_or`, `bool_xor`, and conversions (`int`, `float`, `cast`) [crates/burn-tensor/src/tensor/api/bool.rs:61-201]().
- **Padding**: Tensors support padding modes via `IntoPadding` (`pad`) [crates/burn-tensor/src/tensor/api/pad.rs:79-132]().

Sources:
- [crates/burn-tensor/src/tensor/api/orderable.rs:9-187]()
- [crates/burn-tensor/src/tensor/api/bool.rs:61-201]()
- [crates/burn-tensor/src/tensor/api/pad.rs:79-132]()

---

## TensorCheck Validation System

Title: "TensorCheck Validation Pipeline"
```mermaid
graph TB
    subgraph "ValidationPipeline"
    UserOp["TensorAddInvocation"] --> CheckMacro["checkTensorCheckMacro"]
    CheckMacro --> ValidateShape["TensorCheckBinaryOpsEwShape"]
    CheckMacro --> ValidateDevice["TensorCheckBinaryOpsDevice"]
    ValidateShape -->|Valid| BackendDispatch["BridgeTensorDispatch"]
    ValidateShape -->|Invalid| PanicExecution["PanicDetailedErrorMessage"]
    end
```
Sources:
- [crates/burn-tensor/src/tensor/api/check.rs:35-50]()

The `TensorCheck` enum acts as a lightweight runtime assertion mechanism evaluated via the `check!` macro before backend dispatch [crates/burn-tensor/src/tensor/api/check.rs:8-38](). It catches shape mismatches, device incompatibilities, and out-of-bounds indexing errors early, generating descriptive panic messages [crates/burn-tensor/src/tensor/api/check.rs:11-26](). Key validation checks include:
- **`binary_ops_ew`**: Asserts identical devices and broadcast-compatible shapes for element-wise binary operations [crates/burn-tensor/src/tensor/api/check.rs:41-50]().
- **`creation_ops`**: Validates that initialization dimensions match compile-time rank `D` and `D > 0` [crates/burn-tensor/src/tensor/api/check.rs:69-89]().
- **`narrow`**: Asserts valid slice start indices and non-zero lengths along target dimensions [crates/burn-tensor/src/tensor/api/check.rs:91-131]().

Sources:
- [crates/burn-tensor/src/tensor/api/check.rs:8-131]()

---

## Summary Diagrams: Natural Language Space to Code Entity Space

Title: "Tensor Creation Mapping To Code Entities"
```mermaid
graph LR
    NaturalTensor["MultiDimensionalTensorConcept"] -->|ImplementedByStruct| CodeTensor["Tensor"]
    NaturalCreation["ArrayInitialization"] -->|FunctionCall| CodeFromFloats["Tensor::from_floats"]
    NaturalCreation -->|FunctionCall| CodeFromData["Tensor::from_data"]
    NaturalCreation -->|FunctionCall| CodeZeros["Tensor::zeros"]
    CodeTensor -->|HoldsBackendHandle| CodeBridge["BridgeTensor"]
```
Sources:
- [crates/burn-tensor/src/tensor/api/base.rs:75-82]()
- [crates/burn-tensor/src/tensor/api/float.rs:166-168]()

Title: "Tensor Operation Mapping To Code Entities"
```mermaid
graph LR
    NaturalArithmetic["ElementWiseAddition"] -->|Method| CodeAdd["Tensor::add"]
    NaturalValidation["ShapeAndDeviceChecks"] -->|ValidationStruct| CodeCheck["TensorCheck::binary_ops_ew"]
    NaturalMutation["InPlaceBufferMutation"] -->|Method| CodeInplace["Tensor::inplace"]
    NaturalMemoryManagement["ReferenceCountedBufferReuse"] -->|Method| CodeCanMut["Tensor::can_mut"]
```
Sources:
- [crates/burn-tensor/src/tensor/api/base.rs:121-151]()
- [crates/burn-tensor/src/tensor/api/numeric.rs:39-42]()
- [crates/burn-tensor/src/tensor/api/check.rs:41-50]()

---

# Page: Tensor Data and Storage

# Tensor Data and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burn-book/src/performance/quantization.md](burn-book/src/performance/quantization.md)
- [crates/burn-backend-tests/tests/autodiff/cast.rs](crates/burn-backend-tests/tests/autodiff/cast.rs)
- [crates/burn-backend-tests/tests/tensor/bool/ops/init.rs](crates/burn-backend-tests/tests/tensor/bool/ops/init.rs)
- [crates/burn-backend-tests/tests/tensor/bool/ops/repeat_dim.rs](crates/burn-backend-tests/tests/tensor/bool/ops/repeat_dim.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/cat.rs](crates/burn-backend-tests/tests/tensor/float/ops/cat.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/one_hot.rs](crates/burn-backend-tests/tests/tensor/float/ops/one_hot.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/repeat.rs](crates/burn-backend-tests/tests/tensor/float/ops/repeat.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/repeat_dim.rs](crates/burn-backend-tests/tests/tensor/float/ops/repeat_dim.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/slice.rs](crates/burn-backend-tests/tests/tensor/float/ops/slice.rs)
- [crates/burn-backend-tests/tests/tensor/float/quantization/accuracy.rs](crates/burn-backend-tests/tests/tensor/float/quantization/accuracy.rs)
- [crates/burn-backend-tests/tests/tensor/float/quantization/mod.rs](crates/burn-backend-tests/tests/tensor/float/quantization/mod.rs)
- [crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/repeat_dim.rs](crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/repeat_dim.rs)
- [crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/slice.rs](crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/slice.rs)
- [crates/burn-backend-tests/tests/tensor/float/stats/display.rs](crates/burn-backend-tests/tests/tensor/float/stats/display.rs)
- [crates/burn-backend-tests/tests/tensor/int/ops/one_hot.rs](crates/burn-backend-tests/tests/tensor/int/ops/one_hot.rs)
- [crates/burn-backend-tests/tests/tensor/int/ops/slice.rs](crates/burn-backend-tests/tests/tensor/int/ops/slice.rs)
- [crates/burn-backend/src/quantization/mod.rs](crates/burn-backend/src/quantization/mod.rs)
- [crates/burn-flex/src/ops/qtensor.rs](crates/burn-flex/src/ops/qtensor.rs)
- [crates/burn-flex/src/quant_codes.rs](crates/burn-flex/src/quant_codes.rs)
- [crates/burn-pack/src/tensor.rs](crates/burn-pack/src/tensor.rs)
- [crates/burn-std/src/data/tensor/base.rs](crates/burn-std/src/data/tensor/base.rs)
- [crates/burn-std/src/data/tensor/conversion.rs](crates/burn-std/src/data/tensor/conversion.rs)
- [crates/burn-std/src/tensor/mod.rs](crates/burn-std/src/tensor/mod.rs)
- [crates/burn-std/src/tensor/quantization/base.rs](crates/burn-std/src/tensor/quantization/base.rs)
- [crates/burn-std/src/tensor/quantization/mod.rs](crates/burn-std/src/tensor/quantization/mod.rs)
- [crates/burn-std/src/tensor/quantization/packing.rs](crates/burn-std/src/tensor/quantization/packing.rs)
- [crates/burn-std/src/tensor/shape.rs](crates/burn-std/src/tensor/shape.rs)
- [crates/burn-std/src/tensor/slice.rs](crates/burn-std/src/tensor/slice.rs)
- [crates/burn-store/src/bridge.rs](crates/burn-store/src/bridge.rs)
- [crates/burn-tensor/src/bridge/kind.rs](crates/burn-tensor/src/bridge/kind.rs)
- [crates/burn-tensor/src/bridge/ops/base.rs](crates/burn-tensor/src/bridge/ops/base.rs)
- [crates/burn-tensor/src/bridge/ops/float.rs](crates/burn-tensor/src/bridge/ops/float.rs)
- [crates/burn-tensor/src/bridge/ops/int.rs](crates/burn-tensor/src/bridge/ops/int.rs)
- [crates/burn-tensor/src/bridge/ops/numeric.rs](crates/burn-tensor/src/bridge/ops/numeric.rs)
- [crates/burn-tensor/src/tensor/api/options.rs](crates/burn-tensor/src/tensor/api/options.rs)
- [crates/burn-tensor/src/tensor/api/take.rs](crates/burn-tensor/src/tensor/api/take.rs)
- [crates/burn-tensor/src/tensor/kind.rs](crates/burn-tensor/src/tensor/kind.rs)
- [crates/burn-tensor/src/tensor/quantization.rs](crates/burn-tensor/src/tensor/quantization.rs)

</details>



This page covers Burn's internal tensor data representation, the `TensorData` container, the `DType` element type system, quantization primitives, zero-copy loading mechanisms, and shape/slice utilities provided by `burn-std`.

Sources: [crates/burn-std/src/data/tensor/base.rs:1-120]()

---

## TensorData Structure and Zero-Copy Loading

The `TensorData` type is Burn's device-agnostic container for tensor contents, serving as the principal interface for initializing tensors from host memory and reading back tensor data. It decouples tensor content storage from backend-specific representations, defining a standard format for persistence, serialization, and interoperation.

### Core Fields and Construction

`TensorData` encapsulates:

- **bytes**: Raw element bytes wrapped in a `Bytes` container for efficient memory management and safe conversions [crates/burn-std/src/data/tensor/base.rs:127-128]().
- **shape**: Multi-dimensional tensor shape, represented as a `Shape` type capturing dimension sizes [crates/burn-std/src/data/tensor/base.rs:131-132]().
- **dtype**: The associated element data type as a `DType` enum [crates/burn-std/src/data/tensor/base.rs:134-135]().

The constructor enforces that the byte storage length matches the shape's element count multiplied by the element size, raising a panic otherwise. Deserialization validates these constraints strictly via `TensorDataDe` and `TryFrom` implementations [crates/burn-std/src/data/tensor/base.rs:138-154]().

### Safe Conversion and Data Access

`TensorData` provides constructors and accessors such as `TensorData::new` and `TensorData::quantized` [crates/burn-std/src/data/tensor/base.rs:177-209](), enabling checked conversions into owned vectors or byte views without redundant allocations.

### TensorData Access Flow Diagram

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        TD["TensorData<br/>crates/burn-std/src/data/tensor/base.rs"]
        TDD["TensorDataDe<br/>crates/burn-std/src/data/tensor/base.rs"]
        TF["TensorData::try_from_bytes()<br/>crates/burn-std/src/data/tensor/base.rs"]
        TDN["TensorData::new()<br/>crates/burn-std/src/data/tensor/base.rs"]
        TDQ["TensorData::quantized()<br/>crates/burn-std/src/data/tensor/base.rs"]
    end
    
    TDD --> TF
    TF --> TD
    TDN --> TD
    TDQ --> TD
```

Sources: [crates/burn-std/src/data/tensor/base.rs:120-210]()

---

## DType System and Backend Representations

`DType` is the core system describing the primitive data types of tensor elements in Burn, designed to be compatible with diverse backend implementations while providing strong type semantics.

### Backend Type Mapping and Usage

Backends map `DType` onto their native tensor formats:

- **Flex CPU backend (`burn-flex`)**:
  - Pure-Rust CPU backend utilizing Arc-based COW tensors, zero-copy views, and native element types including `f16`/`bf16`, implementing quantized tensor operations (`QTensorOps`) directly via buffer transformations [crates/burn-flex/src/ops/qtensor.rs:42-176]().
- **Burn Store bridge (`burn-store`)**:
  - Bridges `burn-core` tensors and format-agnostic `burnpack` entries using deferred tensor providers, mapping data lengths via `data_len` [crates/burn-store/src/bridge.rs:32-37]().

Sources: [crates/burn-store/src/bridge.rs:32-37](), [crates/burn-flex/src/ops/qtensor.rs:42-62]()

---

## Quantization Primitives and Layouts

Quantization support in Burn enhances performance and memory usage by encoding floating point values into compact discrete representations.

### Key Types and Concepts

- **QuantScheme** encapsulates the strategy:
  - `QuantMode` describes quantization type: Symmetric, Asymmetric, or lookup-table based.
  - `QuantStore` defines storage format, including native bytes or packed U32-based layouts [crates/burn-std/src/tensor/quantization/base.rs:1-10]().
- **QParams** holds quantization parameters:
  - `scales`: Element-wise scaling factors [crates/burn-std/src/tensor/quantization/base.rs:75-80]().
  - `global`: Optional single global scale for two-level quantization schemes [crates/burn-std/src/tensor/quantization/base.rs:81-82]().
- **BlockLayout** calculates block boundaries for block-quantized tensors via `BlockLayout::new` and `BlockLayout::block_of`, allowing indexing of quantization blocks efficiently [crates/burn-std/src/tensor/quantization/base.rs:145-179]().

Sources: [crates/burn-std/src/tensor/quantization/base.rs:1-179](), [crates/burn-flex/src/ops/qtensor.rs:42-123]()

---

## Ownership, Storage Management, and Copy-on-Write Semantics

Burn backends adopt different memory ownership models and copy-on-write (COW) strategies for efficient tensor storage management:

- **Flex CPU Backend (`burn-flex`)**:
  - Implements Arc-based COW semantics for zero-copy views and thread-safe data sharing. Quantized variants maintain backing buffers mapped via `Bytes` and layout structures [crates/burn-flex/src/ops/qtensor.rs:118-123]().
- **Deferred Store Bridge (`burn-store`)**:
  - Avoids premature host materialization of module parameters by leveraging lazy evaluation closures (`deferred`) that only evaluate tensor bytes when requested by disk serialization [crates/burn-store/src/bridge.rs:107-135]().

Sources: [crates/burn-flex/src/ops/qtensor.rs:118-123](), [crates/burn-store/src/bridge.rs:107-135]()

---

## Shape, Strides, and Slicing Utilities

Burn provides sophisticated utilities for managing tensor shapes, computing strides, and applying multi-dimensional slicing.

### Shape and Stride Utilities

- **Contiguous and Dense Checks:**
  - `is_contiguous(shape, strides)` verifies if strides correspond to row-major contiguous layouts ignoring singleton dimensions [crates/burn-std/src/tensor/mod.rs:36-56]().
  - `is_dense(shape, strides)` checks if the buffer is densely packed regardless of dimension order [crates/burn-std/src/tensor/mod.rs:58-88]().
- **Contiguous Strides Calculation:**
  - `contiguous_strides(shape)` computes row-major strides for each dimension [crates/burn-std/src/tensor/mod.rs:94-104]().
- **Reshape Analysis and Actions:**
  - `ReshapeAnalysis` enum classifies reshape scenarios and computes `ReshapeAction` via `ReshapeAnalysis::action` [crates/burn-std/src/tensor/mod.rs:120-168]().

### Slicing System and `SliceArg`

- `SliceArg` trait allows various slice argument forms (single slice, arrays of slices, macro invocations) to convert into vectors of aligned `Slice` objects clamped to shape dimensions [crates/burn-std/src/tensor/slice.rs:14-49]().
- The `s!` macro supports combined multi-dimensional range slicing using Rust range syntax with comprehensive support for negative indices, step sizes for strided slicing, and mixed slicing forms [crates/burn-std/src/tensor/slice.rs:76-128]().
- `Shape` type implements `SliceOps` trait methods:
  - `into_ranges` converts dimensions into full ranges (`0..dim`) [crates/burn-std/src/tensor/shape.rs:81-84]().
  - `into_slices` converts slice arguments into clamped `Slice` vectors [crates/burn-std/src/tensor/shape.rs:86-91]().
  - `slice` calculates output shape after slicing [crates/burn-std/src/tensor/shape.rs:93-107]().

### SliceArg Conversion and Slicing Flow Diagram

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        SA["SliceArg<br/>crates/burn-std/src/tensor/slice.rs"]
        SO["Shape::into_slices()<br/>crates/burn-std/src/tensor/shape.rs"]
        SL["Shape::slice()<br/>crates/burn-std/src/tensor/shape.rs"]
        IC["is_contiguous()<br/>crates/burn-std/src/tensor/mod.rs"]
        CS["contiguous_strides()<br/>crates/burn-std/src/tensor/mod.rs"]
    end
    
    SA --> SO
    SO --> SL
    IC --> CS
```

Sources: [crates/burn-std/src/tensor/slice.rs:14-49](), [crates/burn-std/src/tensor/shape.rs:81-107](), [crates/burn-std/src/tensor/mod.rs:36-104]()

---

## Summary Table of Key Types

| Type            | Purpose                                      | Location & Lines                         |
|-----------------|----------------------------------------------|-----------------------------------------|
| `TensorData`    | Internal tensor data container, bytes + shape + dtype | crates/burn-std/src/data/tensor/base.rs:120-137 |
| `DType`         | Describes tensor element primitive types     | crates/burn-std/src/tensor/dtype.rs     |
| `QuantScheme`   | Defines quantization methods and storage      | crates/burn-std/src/tensor/quantization/base.rs:1-10 |
| `BlockLayout`   | Manages quantization block boundaries        | crates/burn-std/src/tensor/quantization/base.rs:145-179 |
| `SliceArg`      | Trait for tensor slicing argument flexibility  | crates/burn-std/src/tensor/slice.rs:14-49 |
| `Shape`         | Tensor dimension metadata representation     | crates/burn-std/src/tensor/shape.rs:9-10  |

Sources: [crates/burn-std/src/data/tensor/base.rs:120-137](), [crates/burn-std/src/tensor/quantization/base.rs:1-10](), [crates/burn-std/src/tensor/slice.rs:14-49](), [crates/burn-std/src/tensor/shape.rs:9-10]()

---

# Page: Backend System

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burn-book/src/building-blocks/autodiff.md](burn-book/src/building-blocks/autodiff.md)
- [burn-book/src/building-blocks/backend.md](burn-book/src/building-blocks/backend.md)
- [crates/burn-autodiff/src/backend.rs](crates/burn-autodiff/src/backend.rs)
- [crates/burn-backend/src/backend/base.rs](crates/burn-backend/src/backend/base.rs)
- [crates/burn-backend/src/backend/ops/int_tensor.rs](crates/burn-backend/src/backend/ops/int_tensor.rs)
- [crates/burn-backend/src/backend/ops/tensor.rs](crates/burn-backend/src/backend/ops/tensor.rs)
- [crates/burn-cubecl/src/backend.rs](crates/burn-cubecl/src/backend.rs)
- [crates/burn-cubecl/src/ops/int_tensor.rs](crates/burn-cubecl/src/ops/int_tensor.rs)
- [crates/burn-cubecl/src/ops/tensor.rs](crates/burn-cubecl/src/ops/tensor.rs)
- [crates/burn-dispatch/build.rs](crates/burn-dispatch/build.rs)
- [crates/burn-dispatch/src/backend.rs](crates/burn-dispatch/src/backend.rs)
- [crates/burn-dispatch/src/device.rs](crates/burn-dispatch/src/device.rs)
- [crates/burn-dispatch/src/lib.rs](crates/burn-dispatch/src/lib.rs)
- [crates/burn-dispatch/src/macros.rs](crates/burn-dispatch/src/macros.rs)
- [crates/burn-dispatch/src/ops/int_tensor.rs](crates/burn-dispatch/src/ops/int_tensor.rs)
- [crates/burn-dispatch/src/ops/qtensor.rs](crates/burn-dispatch/src/ops/qtensor.rs)
- [crates/burn-dispatch/src/ops/tensor.rs](crates/burn-dispatch/src/ops/tensor.rs)
- [crates/burn-dispatch/src/tensor.rs](crates/burn-dispatch/src/tensor.rs)
- [crates/burn-fusion/src/backend.rs](crates/burn-fusion/src/backend.rs)
- [crates/burn-fusion/src/ops/int_tensor.rs](crates/burn-fusion/src/ops/int_tensor.rs)
- [crates/burn-fusion/src/ops/tensor.rs](crates/burn-fusion/src/ops/tensor.rs)
- [crates/burn-fusion/src/ops/unary.rs](crates/burn-fusion/src/ops/unary.rs)
- [crates/burn-remote/src/client/runner.rs](crates/burn-remote/src/client/runner.rs)
- [crates/burn-remote/src/client/service.rs](crates/burn-remote/src/client/service.rs)
- [crates/burn-remote/src/server/worker.rs](crates/burn-remote/src/server/worker.rs)
- [crates/burn-remote/src/shared/task.rs](crates/burn-remote/src/shared/task.rs)
- [crates/burn-remote/tests/websocket.rs](crates/burn-remote/tests/websocket.rs)
- [crates/burn-router/src/backend.rs](crates/burn-router/src/backend.rs)
- [crates/burn-router/src/client/base.rs](crates/burn-router/src/client/base.rs)
- [crates/burn-router/src/interpreter.rs](crates/burn-router/src/interpreter.rs)
- [crates/burn-router/src/ops/int_tensor.rs](crates/burn-router/src/ops/int_tensor.rs)
- [crates/burn-router/src/ops/tensor.rs](crates/burn-router/src/ops/tensor.rs)
- [crates/burn-router/src/ops/unary.rs](crates/burn-router/src/ops/unary.rs)
- [crates/burn-tensor/src/device.rs](crates/burn-tensor/src/device.rs)

</details>



## Purpose and Scope

The Backend System is Burn's hardware abstraction layer defined primarily in the `burn-backend` crate [crates/burn-backend/src/backend/base.rs:117-135](). Its purpose is to decouple tensor and neural network logic from underlying compute hardware, such as CPUs, GPUs, and remote clusters. By parameterizing computations over the `Backend` trait, Burn ensures that identical model definitions execute across diverse platforms without modification. This page details the `Backend` trait hierarchy, tensor operation dispatch, the `DeviceOps` interface, memory pool management, and the decorator pattern used to compose capabilities like automatic differentiation and operation fusion.

Sources: [crates/burn-backend/src/backend/base.rs:117-135]()

---

## Backend Trait Architecture

The foundation of Burn's hardware abstraction is the `Backend` trait, which extends `BackendTypes` and incorporates numerous operation traits [crates/burn-backend/src/backend/base.rs:117-135]().

### The Backend Trait and BackendTypes

The `BackendTypes` trait specifies the core associated types required by any backend implementation [crates/burn-backend/src/backend/base.rs:22-46]():
- `Device`: Represents the target hardware device, implementing `DeviceOps` [crates/burn-backend/src/backend/base.rs:24]().
- `FloatTensorPrimitive`: The primitive representation for floating-point tensors [crates/burn-backend/src/backend/base.rs:27]().
- `IntTensorPrimitive`: The primitive representation for integer tensors [crates/burn-backend/src/backend/base.rs:30]().
- `BoolTensorPrimitive`: The primitive representation for boolean tensors [crates/burn-backend/src/backend/base.rs:33]().
- `QuantizedTensorPrimitive`: The primitive representation for quantized tensors [crates/burn-backend/src/backend/base.rs:36]().
- `GraphPrimitive`: An optional captured computation graph handle [crates/burn-backend/src/backend/base.rs:38-45]().

The `Backend` trait additionally mandates methods for seeding random generation (`seed`, `next_random_key`), synchronization (`sync`), profiling (`profile`, `profile_start`, `profile_end`), execution modes, environment persistence, and memory utilities [crates/burn-backend/src/backend/base.rs:117-135]().

Title: "CodeEntityBridgeBackendHierarchy"
```mermaid
graph TD
    subgraph "burn-backend crate"
        BT["BackendTypes<Device = Self::Device>"]
        B["Backend trait"]
        DO["DeviceOps trait"]
        FTO["FloatTensorOps<Self>"]
        ITO["IntTensorOps<Self>"]
        BTO["BoolTensorOps<Self>"]
    end

    subgraph "Concrete Backend Crates"
        CB["CubeBackend in burn-cubecl"]
        FB["Flex in burn-flex"]
        DB["Dispatch in burn-dispatch"]
    end

    B --> BT
    BT --> DO
    B --> FTO
    B --> ITO
    B --> BTO
    CB -.->|"implements Backend"| B
    FB -.->|"implements Backend"| B
    DB -.->|"implements Backend"| B
```

Sources: [crates/burn-backend/src/backend/base.rs:22-46](), [crates/burn-backend/src/backend/base.rs:117-135](), [crates/burn-cubecl/src/backend.rs:98-107](), [crates/burn-dispatch/src/backend.rs:180-189]()

---

## Tensor Operations Implementation

Backends implement tensor operations by providing concrete implementations for specialized operation traits defined in `burn-backend`.

### Key Operation Traits

- **`FloatTensorOps`**: Defines floating-point tensor creation, elementwise arithmetic, advanced math, reduction, and random number generation [crates/burn-backend/src/backend/ops/tensor.rs:13-112]().
- **`IntTensorOps`**: Covers integer tensor APIs including creation, slicing, gather/scatter, and casting [crates/burn-backend/src/backend/ops/int_tensor.rs:1-50]().
- **`BoolTensorOps`**: Provides boolean tensor operations such as logical operations and masking.
- **`QTensorOps`**: Handles quantized tensor encoding, decoding, and quantized arithmetic.

### Backend-Specific Implementations

| Backend Crate       | Implementation Strategy                                      | Key Primitive Type          | Source Citation                          |
|---------------------|--------------------------------------------------------------|-----------------------------|-----------------------------------------|
| `burn-cubecl`       | JIT compiles operations into runtime GPU/CPU shaders         | `CubeTensor`                | [crates/burn-cubecl/src/backend.rs:98-107]() |
| `burn-flex`         | Pure-Rust CPU backend with Arc-based COW tensors and SIMD    | `FlexTensor`                | [crates/burn-flex/src/ops/float.rs:49-52]() |
| `burn-dispatch`     | Dispatches operations to the appropriate underlying backend  | `DispatchTensor`            | [crates/burn-dispatch/src/ops/tensor.rs:13-18]() |

Sources: [crates/burn-backend/src/backend/ops/tensor.rs:13-112](), [crates/burn-cubecl/src/backend.rs:98-107](), [crates/burn-flex/src/ops/float.rs:49-52](), [crates/burn-dispatch/src/ops/tensor.rs:13-18]()

---

## Device Operations (`DeviceOps`) and Memory Management

The `DeviceOps` trait abstracts hardware-level device operations associated with the backend's device type. It includes device creation, synchronization, and hardware capability queries.

### DeviceOps Overview

The `Device` struct in `burn-tensor` provides a high-level handle for tensor operations, unifying interaction with the underlying compute backend [crates/burn-tensor/src/device.rs:51-55](). It wraps a `DispatchDevice` [crates/burn-tensor/src/device.rs:112-114](), which is an enum representing various backend devices like `CubeDevice`, `FlexDevice`, `RemoteDevice`, `CaptureDevice`, `ShardedComputeDevice`, and `AutodiffDevice` [crates/burn-dispatch/src/device.rs:37-65]().

- Devices can query supported data types, synchronization primitives, and device counts. For `CubeDevice`, capabilities like features, limits, memory, identity, and compile target can be queried [crates/burn-dispatch/src/device.rs:78-86]().
- Memory management hooks such as `memory_cleanup` and `memory_persistent_allocations` let backends manage dynamic allocation lifetimes safely [crates/burn-backend/src/backend/base.rs:141-158]().
- Profiling APIs (`profile_start`, `profile_end`, etc.) enable measuring operation durations attached to command streams [crates/burn-backend/src/backend/base.rs:16-19]().
- Memory pools and reporting structures (`MemoryReport`, `MemoryPoolUsage`, `SlicedPoolReport`) allow backends to track peak memory consumption and pool allocation statistics across execution streams [crates/burn-tensor/src/device.rs:10-14]().

Sources: [crates/burn-backend/src/backend/base.rs:141-168](), [crates/burn-tensor/src/device.rs:51-114](), [crates/burn-dispatch/src/device.rs:37-65](), [crates/burn-dispatch/src/device.rs:78-86]()

---

## Decorator Pattern for Backend Composition

To extend backend capabilities modularly, Burn uses the decorator pattern, allowing composition of additional features around base backends without modifying them.

### Autodiff Decorator

The `Autodiff<B, C>` struct wraps any backend `B` and adds automatic differentiation support [crates/burn-autodiff/src/backend.rs:24-28](). It:
- Implements `AutodiffBackend` to manage gradient computation and tape tracking [crates/burn-autodiff/src/backend.rs:164-171]().
- Wraps primitive float tensors with `AutodiffTensor` types that track computational graphs [crates/burn-autodiff/src/backend.rs:30-34]().
- Delegates non-autodiff operations to the inner backend [crates/burn-autodiff/src/backend.rs:46-162]().

### Fusion Decorator

Similarly, `Fusion<B>` acts as a wrapper backend that intercepts tensor operations to perform dynamic operation fusion [crates/burn-fusion/src/backend.rs:26-31]().
- Internally, it queues operations on a separate fusion server thread (`GlobalFusionClient`) [crates/burn-fusion/src/backend.rs:17-20]().
- Reduces dispatch overhead and increases kernel efficiency.

Title: "CodeEntityBridgeDecoratorFlow"
```mermaid
graph TD
    subgraph "burn-dispatch"
        Dispatch["Dispatch struct"]
        DispatchTensor["DispatchTensor primitive"]
    end

    subgraph "burn-autodiff"
        Autodiff["Autodiff struct"]
        AutodiffTensor["AutodiffTensor struct"]
    end

    subgraph "burn-fusion"
        Fusion["Fusion struct"]
        FusionTensor["FusionTensor struct"]
        GlobalFusionClient["GlobalFusionClient struct"]
    end

    subgraph "burn-cubecl"
        CubeBackend["CubeBackend struct"]
        CubeTensor["CubeTensor struct"]
    end

    Dispatch --> DispatchTensor
    Autodiff --> AutodiffTensor
    Fusion --> FusionTensor
    FusionTensor --> GlobalFusionClient
    GlobalFusionClient --> CubeBackend
    CubeBackend --> CubeTensor
```

Sources: [crates/burn-dispatch/src/backend.rs:133-178](), [crates/burn-autodiff/src/backend.rs:24-44](), [crates/burn-fusion/src/backend.rs:17-44](), [crates/burn-cubecl/src/backend.rs:95-107]()

---

# Page: Module System

# Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burn-book/src/building-blocks/config.md](burn-book/src/building-blocks/config.md)
- [crates/burn-core/src/lib.rs](crates/burn-core/src/lib.rs)
- [crates/burn-core/src/module/base.rs](crates/burn-core/src/module/base.rs)
- [crates/burn-core/src/module/lora.rs](crates/burn-core/src/module/lora.rs)
- [crates/burn-core/src/module/param/base.rs](crates/burn-core/src/module/param/base.rs)
- [crates/burn-core/src/module/param/constant.rs](crates/burn-core/src/module/param/constant.rs)
- [crates/burn-core/src/module/param/flag.rs](crates/burn-core/src/module/param/flag.rs)
- [crates/burn-core/src/module/param/group.rs](crates/burn-core/src/module/param/group.rs)
- [crates/burn-core/src/module/param/lora.rs](crates/burn-core/src/module/param/lora.rs)
- [crates/burn-core/src/module/param/mod.rs](crates/burn-core/src/module/param/mod.rs)
- [crates/burn-core/src/module/param/primitive.rs](crates/burn-core/src/module/param/primitive.rs)
- [crates/burn-core/src/module/param/reparameterization.rs](crates/burn-core/src/module/param/reparameterization.rs)
- [crates/burn-core/src/module/param/reparameterization_dyn.rs](crates/burn-core/src/module/param/reparameterization_dyn.rs)
- [crates/burn-core/src/module/param/running.rs](crates/burn-core/src/module/param/running.rs)
- [crates/burn-core/src/module/param/tensor.rs](crates/burn-core/src/module/param/tensor.rs)
- [crates/burn-core/src/module/quantize.rs](crates/burn-core/src/module/quantize.rs)
- [crates/burn-core/src/store/mod.rs](crates/burn-core/src/store/mod.rs)
- [crates/burn-core/tests/reparameterization.rs](crates/burn-core/tests/reparameterization.rs)
- [crates/burn-core/tests/test_derive_config.rs](crates/burn-core/tests/test_derive_config.rs)
- [crates/burn-core/tests/test_derive_module.rs](crates/burn-core/tests/test_derive_module.rs)
- [crates/burn-derive/src/config/analyzer.rs](crates/burn-derive/src/config/analyzer.rs)
- [crates/burn-derive/src/config/analyzer_struct.rs](crates/burn-derive/src/config/analyzer_struct.rs)
- [crates/burn-derive/src/config/base.rs](crates/burn-derive/src/config/base.rs)
- [crates/burn-derive/src/lib.rs](crates/burn-derive/src/lib.rs)
- [crates/burn-derive/src/module/codegen.rs](crates/burn-derive/src/module/codegen.rs)
- [crates/burn-derive/src/module/codegen_enum.rs](crates/burn-derive/src/module/codegen_enum.rs)
- [crates/burn-derive/src/module/codegen_struct.rs](crates/burn-derive/src/module/codegen_struct.rs)
- [crates/burn-derive/src/shared/field.rs](crates/burn-derive/src/shared/field.rs)
- [crates/burn-derive/src/shared/mod.rs](crates/burn-derive/src/shared/mod.rs)
- [crates/burn-shard/src/backend/client.rs](crates/burn-shard/src/backend/client.rs)
- [crates/burn-shard/src/backend/device.rs](crates/burn-shard/src/backend/device.rs)
- [crates/burn-shard/src/backend/interpreter.rs](crates/burn-shard/src/backend/interpreter.rs)
- [crates/burn-shard/src/backend/mod.rs](crates/burn-shard/src/backend/mod.rs)
- [crates/burn-shard/src/lib.rs](crates/burn-shard/src/lib.rs)
- [crates/burn-shard/src/sharding.rs](crates/burn-shard/src/sharding.rs)
- [crates/burn-std/src/distributed.rs](crates/burn-std/src/distributed.rs)
- [crates/burn-tensor/src/lib.rs](crates/burn-tensor/src/lib.rs)
- [crates/burn-tensor/src/tensor/api/mod.rs](crates/burn-tensor/src/tensor/api/mod.rs)
- [crates/burn-tensor/src/tensor/api/shard.rs](crates/burn-tensor/src/tensor/api/shard.rs)
- [examples/text-classification/src/finetune.rs](examples/text-classification/src/finetune.rs)

</details>



The Burn module system is the central abstraction for defining, managing, and persisting neural network architectures. It provides a declarative and composable way to build layers, enabling seamless parameter tracking for optimization, device management, serialization, and advanced reparameterization techniques.

---

## 1. Overview and Architecture

The core abstraction in Burn for neural network components is the `Module` trait [crates/burn-core/src/module/base.rs:132](). A `Module` acts primarily as a container for parameters such as trainable tensors, buffers, and control flags [crates/burn-core/src/module/param/base.rs:101-106](). This trait standardizes operations like device transfers, parameter counting, lazy initialization, serialization, and traversal.

The `#[derive(Module)]` procedural macro generates implementations of this trait for user-defined structs and enums whose constituent fields themselves implement `Module`. This macro focuses purely on managing module state and structural traversal without imposing any assumptions about computation or the `forward` pass [burn-book/src/building-blocks/module.md:3-5]().

Below is an architectural diagram bridging natural language concepts to their corresponding code entities, illustrating how backends, tensors, parameters, and modules relate.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        BackendConcept["Compute Backend"]
        TensorConcept["Multi-dimensional Tensor"]
        ParamConcept["Trainable Parameter"]
        ModuleConcept["Neural Network Module"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        burn_tensor_backend["burn_tensor::backend::Backend"]
        burn_tensor_Tensor["burn_tensor::Tensor"]
        burn_core_module_Param["burn_core::module::Param"]
        burn_core_module_Module["burn_core::module::Module"]
        burn_core_store_ModuleRecord["burn_core::store::ModuleRecord"]
    end

    BackendConcept --> burn_tensor_backend
    TensorConcept --> burn_tensor_Tensor
    ParamConcept --> burn_core_module_Param
    ModuleConcept --> burn_core_module_Module
    burn_core_module_Module --> burn_core_store_ModuleRecord
```

Sources: [burn-book/src/building-blocks/module.md:3-29](), [crates/burn-core/src/module/base.rs:132-187](), [crates/burn-core/src/module/param/base.rs:117-139]()

---

## 2. Defining a Module and Forward Contract

A type can derive `Module` provided all its fields implement the `Module` trait, enabling recursive traversal and transformation [burn-book/src/building-blocks/module.md:30-31](). Burn also provides native `Module` implementations for standard types such as `Option<T>`, `Vec<T>`, and fixed-size arrays `[T; N]` where `T: Module` [crates/burn-core/src/module/param/primitive.rs:10-148]().

Fields that are configuration options, runtime state, or non-persistent helpers should be marked with `#[module(skip)]`. Skipped fields require `Clone + Debug + Send` [burn-book/src/building-blocks/module.md:32-36]().

The derive macro **does not** prescribe the way `forward` is defined or constrain its shape contract [burn-book/src/building-blocks/module.md:3-5](). Instead, shape expectations are documented explicitly in method comments (under `# Shapes`), and enforced at method boundaries using:

- `assert_shape!` (always enabled, including release builds) [burn-book/src/building-blocks/module.md:94](),
- `debug_assert_shape!` (enabled only when debug assertions are active) [burn-book/src/building-blocks/module.md:95]().

### Macro Code Generation

The derive macro code generation is specialized depending on the module kind:

- **Structs**: The macro generates code that recursively calls `visit`, `map`, and device transfer methods on each field [crates/burn-derive/src/module/codegen_struct.rs:39-211]().
- **Enums**: It generates a `match` dispatch statement calling the corresponding module method on active variants.

Sources: [burn-book/src/building-blocks/module.md:32-94](), [crates/burn-derive/src/module/codegen_struct.rs:39-211]()

---

## 3. Parameter Management: Param vs Tensor

Inside modules, tensors can be either plain `Tensor<D>` fields or wrapped in the `Param<T>` type [crates/burn-core/src/module/param/base.rs:117-134](). This distinction determines parameter behavior with respect to persistence, gradient tracking, and optimization.

| Field Type | Saved in Record | Gradient Tracked | Description |
|---|---|---|---|
| `Param<Tensor<D>>` | Yes | Yes (default) | Standard trainable parameter, tracked and persisted. |
| `Param<Tensor<D>>.set_require_grad(false)` | Yes | No | Trainable parameter but frozen; saved but not updated. |
| `Tensor<D>` | No | No | Constants or buffers not persisted but recreated at instantiation. |

### Param Architecture and Lazy Initialization

The `Param<T>` type relies on a dual-state lazy initialization mechanism coordinate through `LazyInitState` to ensure efficient construction and cloning [crates/burn-core/src/module/param/base.rs:40-99]():

- **Initialized State**: Stores the fully constructed parameter value inside a `SyncOnceCell<T>` [crates/burn-core/src/module/param/base.rs:58-60]().
- **Lazily Managed State**: Holds an initialization closure inside a `RwLock<Option<Uninitialized<T>>>` that runs once on first access via `.val()` to initialize the value [crates/burn-core/src/module/param/base.rs:61-98]().

Synchronization across clones ensures only one initialization occurs, but later mutations copy-on-write the stored value [crates/burn-core/src/module/param/base.rs:40-44](). Each parameter receives a unique `ParamId` to associate gradients for optimizer updates [crates/burn-core/src/module/param/base.rs:118-119]().

Additionally, `RunningState<Tensor<D>>` is used to handle non-trainable buffers like batch norm running statistics that evolve during forward passes and synchronize across threads [crates/burn-core/src/module/param/running.rs:37-47]().

Sources: [burn-book/src/building-blocks/module.md:154-167](), [crates/burn-core/src/module/param/base.rs:40-139](), [crates/burn-core/src/module/param/running.rs:37-47]()

---

## 4. Visitor and Mapper Patterns

Burn uses visitor and mapper design patterns to uniformly traverse and transform module trees [crates/burn-core/src/module/base.rs:114-129]().

- **ModuleVisitor**: Provides read-only inspection callbacks over parameter tensors and nested modules (`visit_float`, `enter_module`, `exit_module`), enabling functionality like device collection, summary printing, or validation [crates/burn-core/src/module/base.rs:114-123]().

- **ModuleMapper**: Defines functional transformations over modules—mapping parameters and nested modules into transformed versions (`map_float`, `map_flag`) [crates/burn-core/src/module/base.rs:23-41](). This pattern underlies optimizer implementations and advanced transformation features.

Diagram: Visitor and Mapper Flow
```mermaid
graph LR
    subgraph VisitorSpace["Visitor Space"]
        ModuleVisitor_visit["ModuleVisitor::visit"] --> ModuleVisitor_visit_float["ModuleVisitor::visit_float"]
        ModuleVisitor_visit_float --> StateInspection["State Inspection (e.g. collect_devices)"]
    end
    
    subgraph MapperSpace["Mapper Space"]
        ModuleMapper_map["ModuleMapper::map"] --> ModuleMapper_map_float["ModuleMapper::map_float"]
        ModuleMapper_map_float --> TransformedParam["Transformed Param<Tensor>"]
    end
```

Sources: [crates/burn-core/src/module/base.rs:17-129]()

---

## 5. Persistence with Records

Persistence of module parameters is decoupled from execution logic and handled through the `burn-store` and record system [crates/burn-store/src/lib.rs:1-14]() (exposed via `burn_core::store`) [crates/burn-core/src/store/mod.rs:1-8]().

- `into_record()`: Traverses the module tree to collect the current values of all `Param`s into a structured, serializable record [crates/burn-core/src/store/mod.rs:4-7]().
- `load_record(record)`: Loads parameter values from a record into an existing module, overwriting stored parameters [crates/burn-core/src/store/mod.rs:4-7]().
- `DTypePolicy`: Controls whether loaded tensors adopt record dtypes (`DTypePolicy::FromRecord`) or cast to the target parameter dtype (`DTypePolicy::CastToModule`) [crates/burn-core/src/store/mod.rs:28-36]().
- The internal `ParamMapper` system supports transformations during load/save (e.g., quantization, remapping, or precision conversion) which are applied transparently [crates/burn-core/src/module/param/base.rs:139-154]().

This enables checkpointing and model saving in flexible formats (such as Burnpack and SafeTensors) without coupling to any particular backend [crates/burn-core/src/store/mod.rs:1-14]().

Sources: [crates/burn-core/src/store/mod.rs:1-36](), [crates/burn-core/src/module/param/base.rs:139-154]()

---

## 6. LoRA, QLoRA, and Reparameterization

Burn supports advanced parameter reparameterizations like Low-Rank Adaptation (`Lora`), Quantized LoRA (`QLora`), and arbitrary transformations via the `Reparameterization` trait [crates/burn-core/src/module/lora.rs:5-161]().

- **LoRA**: Introduced via the `Lora` type, it freezes matching rank-2 weight parameters and attaches `LoraAdapter`s—trainable low-rank factors $A$ and $B$ which add a scaled update to the original weight [crates/burn-core/src/module/lora.rs:5-145]():
  $$\text{effective} = \text{base} + \text{scale} \times (A \times B)$$
  This allows efficient finetuning of large models by training only adapter parameters [crates/burn-core/src/module/lora.rs:85-145]().

- **QLoRA**: Combines quantization with LoRA adapters. The base weight tensor is quantized and frozen, while LoRA factors remain full precision and trainable. The base is dequantized dynamically on the fly during the forward pass when composed [crates/burn-core/src/module/lora.rs:159-167]().

- **Reparameterization Field**: The optional `reparameterization` field inside a `Param` holds a boxed dynamic trait object (`DynReparameterization`), which intercepts parameter access and maps to transformed versions transparently during execution and serialization [crates/burn-core/src/module/param/base.rs:132-134]().

Sources: [crates/burn-core/src/module/param/base.rs:132-165](), [crates/burn-core/src/module/lora.rs:5-167]()

---

## 7. Hyperparameter Management: Config Derive Macro

The `Config` derive macro complements `Module` by providing a clean pattern for defining configuration structs and enums used to instantiate modules and activation layers [crates/burn-core/src/lib.rs:14-14](). It supports default values (`#[config(default = ...)]`) and builder-like conversion (`#[config(into)]`) [burn-book/src/building-blocks/config.md:28-63]().

Diagram: Config to Module Bridge (Natural Language to Code Entity Space)
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        HyperparameterConcept["Model Hyperparameters"]
        InstantiationConcept["Module Builder / Initializer"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ConfigTrait["burn::config::Config"]
        ModuleStruct["MyModuleConfig"]
        InitMethod["MyModuleConfig::init()"]
        ModuleOutput["MyModule"]
    end

    HyperparameterConcept --> ConfigTrait
    ConfigTrait --> ModuleStruct
    InstantiationConcept --> InitMethod
    ModuleStruct --> InitMethod
    InitMethod --> ModuleOutput
```

This structuring encourages separation of static model architecture and dynamic initialization from runtime logic, facilitating config-driven workflows and serialization compatibility.

Sources: [crates/burn-core/src/lib.rs:14-14](), [burn-book/src/building-blocks/config.md:1-91]()

---

## 8. Module System API Highlights

| Method | Description | Source Lines |
|---|---|---|
| `devices()` | Returns unique devices used by all parameters recursively. | [crates/burn-core/src/module/base.rs:175-177]() |
| `collect_devices()` | Helper to collect devices, avoids initializing lazy params. | [crates/burn-core/src/module/base.rs:168-176]() |
| `to_device(device)` | Moves module and submodules to provided device, preserving autodiff. | [crates/burn-core/src/module/base.rs:180-185]() |
| `fork(device)` | Moves module to device with fresh autodiff graph (copies state). | [crates/burn-core/src/module/base.rs:179-185]() |
| `into_record()` | Serializes parameters to a record for saving and loading. | [crates/burn-core/src/store/mod.rs:4-7]() |
| `load_record(record)` | Loads parameters from a record into module state. | [crates/burn-core/src/store/mod.rs:4-7]() |
| `valid()` | Sets module to evaluation mode (e.g., disables dropout). | [burn-book/src/building-blocks/module.md:32-36]() |
| `train()` | Sets module to training mode (enables dropout, grads, etc.). | [burn-book/src/building-blocks/module.md:32-36]() |
| `apply_lora(lora)` | Attaches LoRA adapters to 2D weight tensors, freezing bases. | [crates/burn-core/src/module/lora.rs:5-7]() |

Sources:  
- [burn-book/src/building-blocks/module.md:1-168]()  
- [burn-book/src/building-blocks/config.md:1-91]()  
- [crates/burn-core/src/module/base.rs:1-182]()  
- [crates/burn-core/src/module/param/base.rs:1-167]()  
- [crates/burn-core/src/module/param/primitive.rs:1-224]()  
- [crates/burn-core/src/module/param/running.rs:37-47]()  
- [crates/burn-core/src/module/lora.rs:1-168]()  
- [crates/burn-core/src/store/mod.rs:1-36]()

---

# Page: Automatic Differentiation

# Automatic Differentiation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/burn-autodiff/src/grads.rs](crates/burn-autodiff/src/grads.rs)
- [crates/burn-autodiff/src/graph/base.rs](crates/burn-autodiff/src/graph/base.rs)
- [crates/burn-autodiff/src/graph/node.rs](crates/burn-autodiff/src/graph/node.rs)
- [crates/burn-autodiff/src/graph/traversal.rs](crates/burn-autodiff/src/graph/traversal.rs)
- [crates/burn-autodiff/src/ops/base.rs](crates/burn-autodiff/src/ops/base.rs)
- [crates/burn-autodiff/src/ops/bool_tensor.rs](crates/burn-autodiff/src/ops/bool_tensor.rs)
- [crates/burn-autodiff/src/ops/collective.rs](crates/burn-autodiff/src/ops/collective.rs)
- [crates/burn-autodiff/src/ops/int_tensor.rs](crates/burn-autodiff/src/ops/int_tensor.rs)
- [crates/burn-autodiff/src/ops/tensor.rs](crates/burn-autodiff/src/ops/tensor.rs)
- [crates/burn-autodiff/src/runtime/client.rs](crates/burn-autodiff/src/runtime/client.rs)
- [crates/burn-autodiff/src/runtime/graph.rs](crates/burn-autodiff/src/runtime/graph.rs)
- [crates/burn-autodiff/src/runtime/memory_management.rs](crates/burn-autodiff/src/runtime/memory_management.rs)
- [crates/burn-autodiff/src/runtime/server.rs](crates/burn-autodiff/src/runtime/server.rs)
- [crates/burn-autodiff/src/tensor.rs](crates/burn-autodiff/src/tensor.rs)
- [crates/burn-backend-tests/tests/autodiff/mod.rs](crates/burn-backend-tests/tests/autodiff/mod.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/mod.rs](crates/burn-backend-tests/tests/tensor/float/ops/mod.rs)
- [crates/burn-backend/src/backend/ops/bool_tensor.rs](crates/burn-backend/src/backend/ops/bool_tensor.rs)
- [crates/burn-cubecl/src/ops/bool_tensor.rs](crates/burn-cubecl/src/ops/bool_tensor.rs)
- [crates/burn-dispatch/src/ops/bool_tensor.rs](crates/burn-dispatch/src/ops/bool_tensor.rs)
- [crates/burn-dispatch/src/ops/transfer.rs](crates/burn-dispatch/src/ops/transfer.rs)
- [crates/burn-fusion/src/ops/bool_tensor.rs](crates/burn-fusion/src/ops/bool_tensor.rs)
- [crates/burn-router/src/ops/bool_tensor.rs](crates/burn-router/src/ops/bool_tensor.rs)
- [crates/burn-tensor/src/bridge/ops/bool.rs](crates/burn-tensor/src/bridge/ops/bool.rs)
- [crates/burn-tensor/src/tensor/api/collective.rs](crates/burn-tensor/src/tensor/api/collective.rs)

</details>



## Purpose and Scope

The autodiff system in Burn implements reverse-mode automatic differentiation by wrapping existing tensor backends with a decorator backend pattern (`Autodiff<B, C>`) [crates/burn-autodiff/src/ops/tensor.rs:9](), [crates/burn-autodiff/src/ops/tensor.rs:109](). This backend tracks tensor operations at runtime, builds a computation graph representing dependencies among operations, and during the backward pass computes gradients via chain rule execution [crates/burn-autodiff/src/tensor.rs:144-217](), [crates/burn-autodiff/src/runtime/server.rs:62-102](). It optimizes memory usage by supporting checkpointing and retro-forwarding strategies, enabling recomputation of intermediate tensors during backward propagation rather than retaining them all in memory [crates/burn-autodiff/src/ops/tensor.rs:10-13](), [crates/burn-autodiff/src/ops/base.rs:133-173]().

This page details the architecture, core components, operation registration and backward pass mechanics, and memory management strategies employed by the Burn autodiff system.

Sources: [crates/burn-autodiff/src/tensor.rs:1-183](), [crates/burn-autodiff/src/ops/tensor.rs:9-13](), [crates/burn-autodiff/src/ops/tensor.rs:109]()

---

## Autodiff Backend Architecture

Burn implements autodiff as a **backend decorator** that wraps any base backend (e.g., `Flex`, `CubeCL`) adding gradient tracking without modifying the base backend's implementation [crates/burn-autodiff/src/tensor.rs:21-27]().

At the core lies the **computation graph** composed of nodes representing tensors and edges representing operations and their dependencies [crates/burn-autodiff/src/graph/node.rs:38-41](). The graph is built dynamically during the forward pass.

The backend uses a **client-server architecture**:

- **`AutodiffServer`**: Maintains the current computation graph, execution steps for backward pass, checkpointing strategies, and memory management state [crates/burn-autodiff/src/runtime/server.rs:30-36]().
- **`AutodiffClient`**: Communicates with the server to register new operations and steps, allowing thread-safe graph updates [crates/burn-autodiff/src/runtime/client.rs:10-15]().

### System Entity Mapping

```mermaid
graph TB
    subgraph "DataEntities"
        AT["AutodiffTensor<B>"]
        NR["NodeId"]
        NRC["NodeRefCount"]
        PR["B::FloatTensorPrimitive"]
    end
    
    subgraph "GraphManagement"
        GL["GraphLocator"]
        GMC["GraphMutexClient"]
        AS["AutodiffServer"]
        GMM["GraphMemoryManagement"]
    end
    
    subgraph "ExecutionEntities"
        SB["StepBoxed"]
        GR["Gradients"]
        CP["Checkpointer"]
        CB["CheckpointerBuilder"]
    end

    AT --> NR
    AT --> NRC
    AT --> PR

    GMC --> GL
    GL --> AS
    AS --> GMM
    AS --> SB
    AS --> CB

    SB -->|"executes"| GR
    SB -->|"uses"| CP

    linkStyle default stroke-width:2px;
```

- **`AutodiffTensor<B>`** is a tensor wrapper associating tensors with computation graph nodes [crates/burn-autodiff/src/tensor.rs:21-27]().
- **`NodeId`** and **`NodeRefCount`** (`Arc<NodeId>`) track nodes uniquely and via reference counts [crates/burn-autodiff/src/tensor.rs:88](), [crates/burn-autodiff/src/graph/node.rs:65-70]().
- **`AutodiffServer`** manages the graph state and backward steps [crates/burn-autodiff/src/runtime/server.rs:30-36]().
- **`GraphMemoryManagement`** optimizes graph memory by pruning unused nodes [crates/burn-autodiff/src/runtime/memory_management.rs:13-18]().
- **`StepBoxed`** represents backward steps executed with **`Gradients`** and **`Checkpointer`** [crates/burn-autodiff/src/graph/base.rs:7-33]().

Sources: [crates/burn-autodiff/src/tensor.rs:21-88](), [crates/burn-autodiff/src/runtime/server.rs:30-36](), [crates/burn-autodiff/src/runtime/memory_management.rs:13-18]()

---

## Core Components 

### AutodiffTensor and Node Tracking

- `AutodiffTensor<B>` wraps a primitive tensor from base backend `B`, associating it with a **unique computation graph node** by a `NodeId` [crates/burn-autodiff/src/tensor.rs:21-27]().
- A wrapping reference count type `NodeRefCount` manages node lifetimes safely using atomic reference counting (`Arc<NodeId>`) [crates/burn-autodiff/src/tensor.rs:88]().
- Each tensor node has associated **Requirements** (`Requirement::None`, `Requirement::Grad`, etc.) indicating whether gradients are required or if the node is a leaf/no-gradient tensor [crates/burn-autodiff/src/graph/node.rs:41]().
- Nodes and their parents (dependencies) are tracked to enable dynamic graph traversal and gradient computation during backpropagation [crates/burn-autodiff/src/graph/node.rs:38](), [crates/burn-autodiff/src/graph/traversal.rs:23-49]().

### Autodiff Server

- The `AutodiffServer` holds the graph state and a mapping from nodes to their execution **steps** (operations with their backward computations) [crates/burn-autodiff/src/runtime/server.rs:30-36]().
- Checkpointing logic is housed alongside the graph structure to support re-execution of segments during backward passes to save memory [crates/burn-autodiff/src/runtime/server.rs:188]().
- A **memory management** module (`GraphMemoryManagement`) interfaces to prune and clean nodes that are no longer needed to optimize runtime memory footprint [crates/burn-autodiff/src/runtime/memory_management.rs:58-92]().

Sources: [crates/burn-autodiff/src/tensor.rs:144-217](), [crates/burn-autodiff/src/runtime/server.rs:30-36](), [crates/burn-autodiff/src/runtime/memory_management.rs:58-92]()

---

## Operation Implementation Pattern

Autodiff operations conform to a common lifecycle for forward evaluation, graph registration, and backward gradient computation using traits like `OpsPrep` and `Backward` [crates/burn-autodiff/src/ops/base.rs:52-208]().

### Forward Pass and Registration

1. **Forward Phase**:
   - Operations are prepared via `OpsPrep` which collects input nodes and parent dependencies [crates/burn-autodiff/src/ops/base.rs:71-81]().
   - Calls to `.compute_bound()` mark the operation as compute-bound, whereas `.memory_bound()` flags it as lightweight and eligible for recomputation [crates/burn-autodiff/src/ops/base.rs:103-123]().
   - Result nodes with unique `NodeId`s are created and wrapped in `AutodiffTensor` [crates/burn-autodiff/src/tensor.rs:158-177]().

2. **Registration Phase**:
   - Steps are registered on the `AutodiffClient` and propagated to `AutodiffServer` [crates/burn-autodiff/src/runtime/graph.rs:103-109]().
   - The server stores the step, linking it to graph nodes and checkpointing strategies [crates/burn-autodiff/src/runtime/server.rs:52-60]().

3. **Backward Pass**:
   - Each operation implements the `Backward` trait defining how to compute gradients for its inputs given upstream gradients [crates/burn-autodiff/src/ops/tensor.rs:162-175]().
   - Gradient logic for complex ops (e.g., product reduction) uses special helper functions like `prod_backward` [crates/burn-autodiff/src/ops/tensor.rs:51-107]().

#### Example: Backward for product reduction avoiding division by zero
Handles corner cases where elements are zero to maintain numerical stability in gradients [crates/burn-autodiff/src/ops/tensor.rs:51-107]().

### Autodiff Operation Registration Flow

```mermaid
graph LR
    subgraph "ForwardPhase"
        Prep["OpsPrep"]
        Bound["compute_bound"]
        State["stateful"]
    end
    
    subgraph "RegistrationPhase"
        RegStep["register_step"]
        CliReg["GraphMutexClient::register"]
        SrvReg["AutodiffServer::register"]
    end

    Prep --> RegStep
    RegStep --> CliReg
    CliReg --> SrvReg

    linkStyle default stroke-width:2px;
```

- `OpsPrep` builds the operation [crates/burn-autodiff/src/ops/base.rs:71-81]().
- `register_step` dispatches it into the client-server graph [crates/burn-autodiff/src/ops/base.rs:55-65]().
- The server stores and prepares for backward computation [crates/burn-autodiff/src/runtime/server.rs:52-60]().

### Retro-Forwarding and Checkpointing

- To reduce memory footprint, backward computations may **retro-forward** operations, recomputing intermediate tensors instead of storing them [crates/burn-autodiff/src/ops/base.rs:133-144]().
- The `OpsPrep` builder configures whether an operation is memory-bound or compute-bound, impacting checkpoint strategy [crates/burn-autodiff/src/ops/base.rs:103-123]().
- Checkpointing strategies are applied automatically to optimize backward graph storage and re-execution cost trade-offs [crates/burn-autodiff/src/ops/base.rs:153-173]().

Sources: [crates/burn-autodiff/src/ops/base.rs:52-208](), [crates/burn-autodiff/src/ops/tensor.rs:51-107](), [crates/burn-autodiff/src/runtime/graph.rs:103-109]()

---

## Backward Pass and Memory Management

### Gradient Computation Flow

When a backward pass is triggered (e.g., via `tensor.backward()`):

1. **Triggering Backward** performs dispatch to the autodiff backend’s backward method via the client [crates/burn-autodiff/src/runtime/graph.rs:111-125]().
2. The `AutodiffServer::backward` method uses `GraphTraversal` to **build a backward tape** by traversing graph dependencies and ordering operations by depth [crates/burn-autodiff/src/runtime/server.rs:62-86]().
3. The backward tape consists of **execution steps** (`StepBoxed`) arranged by execution depth [crates/burn-autodiff/src/runtime/server.rs:23-28]().
4. Backward steps are executed sequentially, each calling `.step()` method, which applies chain rule multiplications and accumulates gradients in the `Gradients` structure [crates/burn-autodiff/src/graph/base.rs:7-33]().
5. A `Checkpointer` is used during execution to manage any recomputation or retro-forwarding checkpoints [crates/burn-autodiff/src/runtime/server.rs:188]().
6. After completion, gradient tensors are ready, and memory cleanup triggers [crates/burn-autodiff/src/runtime/server.rs:97-99]().

```mermaid
graph TB
    BackwardCall["AutodiffClient::backward"]
    GraphTraversal["GraphTraversal::collect_steps"]
    Tape["AutodiffServer::build_tape"]
    StepExec["AutodiffServer::execute_steps"]
    Gradients["Gradients accumulate grads"]
    Checkpointer["Checkpointer manages recomputations"]

    BackwardCall --> GraphTraversal
    GraphTraversal --> Tape
    Tape --> StepExec
    StepExec --> Gradients
    StepExec --> Checkpointer

    linkStyle default stroke-width:2px;
```

### Distributed Autodiff

- With the `std` feature enabled, the backward pass also integrates distributed gradient synchronization via **`DistributedParams`** [crates/burn-autodiff/src/runtime/server.rs:154-165]().
- Steps that hold distributed parameters aggregate and communicate gradients across devices as part of backward execution [crates/burn-autodiff/src/tensor.rs:106-109]().
  
### Memory Management and Checkpointing

- The graph memory management system (`GraphMemoryManagement`) tracks node dependencies and reachability to decide when nodes become **unavailable** or **useless** for further forward or backward passes [crates/burn-autodiff/src/runtime/memory_management.rs:13-18](), [crates/burn-autodiff/src/runtime/memory_management.rs:54-92]().
- Unavailable nodes occur when their parents have been freed [crates/burn-autodiff/src/runtime/memory_management.rs:130-152]().
- Useful nodes are necessary for some leaf backward computation [crates/burn-autodiff/src/runtime/memory_management.rs:155]().
- The system prunes all nodes that are neither useful nor referenced by any tensor [crates/burn-autodiff/src/runtime/memory_management.rs:78-92]().
- Pruning is done through **propagation steps**:
  - `unavailable_propagation` marks nodes unavailable if any parents are unavailable [crates/burn-autodiff/src/runtime/memory_management.rs:120-153]().
  - `useful_propagation` marks nodes that still contribute to some backward pass [crates/burn-autodiff/src/runtime/memory_management.rs:155]().
- After propagation, unused nodes are cleared from memory [crates/burn-autodiff/src/runtime/memory_management.rs:82-92]().

```mermaid
graph LR
    Nodes["Graph nodes"]
    UnavailableProp["GraphMemoryManagement::unavailable_propagation"]
    UsefulProp["GraphMemoryManagement::useful_propagation"]
    Prune["GraphMemoryManagement::free_unavailable_nodes"]

    Nodes --> UnavailableProp --> UsefulProp --> Prune

    linkStyle default stroke-width:2px;
```

Sources: [crates/burn-autodiff/src/runtime/server.rs:62-123](), [crates/burn-autodiff/src/runtime/memory_management.rs:13-92](), [crates/burn-autodiff/src/graph/base.rs:7-33]()

---

## Summary

The Burn autodiff backend enriches any base backend with efficient and scalable reverse-mode differentiation by:

- Dynamically constructing a computation graph of operations tracked by `AutodiffTensor` [crates/burn-autodiff/src/tensor.rs:21-27]().
- Managing unique identifiers and reference counts for graph nodes [crates/burn-autodiff/src/tensor.rs:88](), [crates/burn-autodiff/src/graph/node.rs:65-70]().
- Registering backward computation steps in a centralized `AutodiffServer` [crates/burn-autodiff/src/runtime/server.rs:30-60]().
- Computing gradients via backward execution tape ordered through graph traversal [crates/burn-autodiff/src/runtime/server.rs:62-102]().
- Using checkpointing and retro-forwarding for memory efficiency [crates/burn-autodiff/src/ops/base.rs:133-173]().
- Optimizing graph memory usage by advanced availability and usefulness analysis [crates/burn-autodiff/src/runtime/memory_management.rs:54-92]().

This design achieves modularity, backend agnosticism, and memory performance necessary for deep learning workflows.

---

## References

- [crates/burn-autodiff/src/tensor.rs:1-183]()  
- [crates/burn-autodiff/src/runtime/server.rs:30-102]()  
- [crates/burn-autodiff/src/runtime/memory_management.rs:13-92]()  
- [crates/burn-autodiff/src/runtime/graph.rs:34-126]()  
- [crates/burn-autodiff/src/ops/base.rs:52-208]()  
- [crates/burn-autodiff/src/ops/tensor.rs:51-175]()

---

# Page: Intermediate Representation

# Intermediate Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/burn-autodiff/src/ops/module.rs](crates/burn-autodiff/src/ops/module.rs)
- [crates/burn-backend-tests/tests/tensor/float/module/attention.rs](crates/burn-backend-tests/tests/tensor/float/module/attention.rs)
- [crates/burn-backend/src/backend/ops/modules/attention.rs](crates/burn-backend/src/backend/ops/modules/attention.rs)
- [crates/burn-backend/src/backend/ops/modules/base.rs](crates/burn-backend/src/backend/ops/modules/base.rs)
- [crates/burn-capture/src/capture.rs](crates/burn-capture/src/capture.rs)
- [crates/burn-communication/Cargo.toml](crates/burn-communication/Cargo.toml)
- [crates/burn-cubecl/src/kernel/attention/base.rs](crates/burn-cubecl/src/kernel/attention/base.rs)
- [crates/burn-cubecl/src/ops/module.rs](crates/burn-cubecl/src/ops/module.rs)
- [crates/burn-dispatch/src/ops/module.rs](crates/burn-dispatch/src/ops/module.rs)
- [crates/burn-flex/src/ops/attention.rs](crates/burn-flex/src/ops/attention.rs)
- [crates/burn-fusion/src/ops/module.rs](crates/burn-fusion/src/ops/module.rs)
- [crates/burn-fusion/src/stream/context.rs](crates/burn-fusion/src/stream/context.rs)
- [crates/burn-ir/src/builder.rs](crates/burn-ir/src/builder.rs)
- [crates/burn-ir/src/operation.rs](crates/burn-ir/src/operation.rs)
- [crates/burn-remote/Cargo.toml](crates/burn-remote/Cargo.toml)
- [crates/burn-remote/src/client/channel.rs](crates/burn-remote/src/client/channel.rs)
- [crates/burn-remote/src/lib.rs](crates/burn-remote/src/lib.rs)
- [crates/burn-remote/src/server/mod.rs](crates/burn-remote/src/server/mod.rs)
- [crates/burn-router/src/bridge/base.rs](crates/burn-router/src/bridge/base.rs)
- [crates/burn-router/src/channel/base.rs](crates/burn-router/src/channel/base.rs)
- [crates/burn-router/src/ops/module.rs](crates/burn-router/src/ops/module.rs)
- [crates/burn-shard/src/backend/channel.rs](crates/burn-shard/src/backend/channel.rs)
- [crates/burn-std/src/ops.rs](crates/burn-std/src/ops.rs)
- [crates/burn-tensor/src/tensor/module.rs](crates/burn-tensor/src/tensor/module.rs)

</details>



The Burn Intermediate Representation (IR) system, defined in the `burn-ir` crate, provides a backend-agnostic representation of tensor operations. This abstraction enables consistent operation definition, analysis, optimization, serialization, and deserialization, independent of hardware-specific backend implementations. The IR serves as a universal language for expressing tensor computations in Burn’s ecosystem, bridging high-level model definitions and low-level kernel execution.

The IR system is consumed chiefly by:
- The **Fusion backend** (`burn-fusion` and `burn-cubecl-fusion` crates) to analyze operation streams, identify fusible sequences, and generate efficient fused kernels.
- The **Router backend** (`burn-router` crate) and **Remote backend** (`burn-remote`) to dispatch operations dynamically across multiple backend devices and serialize transaction primitives over the wire.
- The **ONNX import workflow** (`burn-onnx`) for representing external models in an interoperable Burn-native format.
- The **burn-capture** crate, enabling tracing of execution to serialized IR logs for offline analysis or replay.

Sources: [crates/burn-fusion/src/stream/context.rs:5-175](), [crates/burn-ir/src/operation.rs:1-175]()

---

## Core IR Structure

The central abstraction is the `OperationIr` enum (`crates/burn-ir/src/operation.rs`), representing all tensor operations in a serializable, backend-independent form. Every operation encodes its input tensors, output tensors, scalar arguments, and metadata such as data type and shape, enabling downstream consumers to interpret and manipulate the computation graph.

### OperationIr Variants and Code Entities

```mermaid
graph TB
    OperationIr["OperationIr"]
    OperationIr --> BaseFloat["BaseFloat(BaseOperationIr)"]
    OperationIr --> BaseInt["BaseInt(BaseOperationIr)"]
    OperationIr --> BaseBool["BaseBool(BaseOperationIr)"]
    OperationIr --> NumericFloat["NumericFloat(DType, NumericOperationIr)"]
    OperationIr --> NumericInt["NumericInt(DType, NumericOperationIr)"]
    OperationIr --> Float["Float(DType, FloatOperationIr)"]
    OperationIr --> Int["Int(IntOperationIr)"]
    OperationIr --> Bool["Bool(BoolOperationIr)"]
    OperationIr --> Module["Module(ModuleOperationIr)"]
    OperationIr --> Init["Init(InitOperationIr)"]
    OperationIr --> Custom["Custom(CustomOpIr)"]
    OperationIr --> Drop["Drop(TensorIr)"]
    OperationIr --> Activation["Activation(ActivationOperationIr)"]

    subgraph RustTypes ["Code Entity Space"]
        BaseOperationIr["BaseOperationIr"]
        NumericOperationIr["NumericOperationIr"]
        FloatOperationIr["FloatOperationIr"]
        IntOperationIr["IntOperationIr"]
        BoolOperationIr["BoolOperationIr"]
        ModuleOperationIr["ModuleOperationIr"]
        InitOperationIr["InitOperationIr"]
        ActivationOperationIr["ActivationOperationIr"]
        CustomOpIr["CustomOpIr"]
    end

    BaseFloat --> BaseOperationIr
    BaseInt --> BaseOperationIr
    BaseBool --> BaseOperationIr
    NumericFloat --> NumericOperationIr
    NumericInt --> NumericOperationIr
    Float --> FloatOperationIr
    Int --> IntOperationIr
    Bool --> BoolOperationIr
    Module --> ModuleOperationIr
    Init --> InitOperationIr
    Activation --> ActivationOperationIr
    Custom --> CustomOpIr
```

| Variant | Description | Examples |
| ------- | ----------- | -------- |
| `BaseFloat`/`BaseInt`/`BaseBool` (`BaseOperationIr`) | Core shape and layout ops common on float/int/bool | `Reshape`, `SwapDims`, `Slice`, `Cat`, `Expand` |
| `NumericFloat`/`NumericInt` (`NumericOperationIr`) | Arithmetic and reduction ops on float/int | `Add`, `Mul`, `Sum`, `Mean`, `Clamp` |
| `Float` (`FloatOperationIr`) | Float-specific math operations | `Exp`, `Log`, `Sqrt`, `Matmul`, `Cos`, `Sin`, `Quantize`, `Dequantize` |
| `Int` (`IntOperationIr`) | Integer-specific operations | `IntoFloat`, `BitwiseAnd`, `BitwiseOr` |
| `Bool` (`BoolOperationIr`) | Boolean tensor operations | `Not`, `And`, `Or`, `IntoFloat`, `IntoInt` |
| `Module` (`ModuleOperationIr`) | Neural network layers and modules | `Conv1d`, `MaxPool2d`, `Attention`, `Embedding` |
| `Init` (`InitOperationIr`) | Tracks tensor initialization | Marks tensor creation with associated metadata |
| `Custom` (`CustomOpIr`) | Custom user-defined operations | Fusion custom operations with explicit inputs/outputs |
| `Drop` (`TensorIr`) | Marks tensor dropping (lifecycle management) | Signaling tensor memory release |
| `Activation` (`ActivationOperationIr`) | Activation functions | `Relu`, `Gelu`, `Sigmoid`, `Softmax` |

Sources: [crates/burn-ir/src/operation.rs:113-140]()

---

### TensorIr, ScalarIr, and Handle Containers

Each tensor in the IR stream is represented by a `TensorIr` struct which wraps a unique tensor identifier (`TensorId`), shape (`Shape`), tensor status (`TensorStatus`), and data type (`DType`) [crates/burn-ir/src/operation.rs:19-48](). Individual scalars are represented by `ScalarIr`, associating scalar values with unique `ScalarId`s for argument tracking during graph replay and fusion [crates/burn-fusion/src/stream/context.rs:11-25]().

Concrete backend handles corresponding to these `TensorId`s are managed by `HandleContainer<H>` [crates/burn-fusion/src/stream/context.rs:11-25](). The container maps `TensorId` to handle states:
- Uninitialized (`NotInit`)
- Existing handles (`H`)
- Errored states capturing `TensorError` for safe downstream fault isolation.

Sources: [crates/burn-ir/src/operation.rs:19-48](), [crates/burn-fusion/src/stream/context.rs:11-25]()

---

## Operation Building Patterns and IR Builders

The IR defines reusable struct patterns for common operation types in `crates/burn-ir/src/builder.rs` and `crates/burn-ir/src/operation.rs`:

| IR Struct | Description | Fields | Examples of Usage |
| --------- | ----------- | ------ | ----------------- |
| `UnaryOpIr` | Unary ops with one input tensor | `{ input: TensorIr, out: TensorIr }` | `Exp`, `Log`, `Sqrt` |
| `BinaryOpIr` | Binary ops with two input tensors | `{ lhs: TensorIr, rhs: TensorIr, out: TensorIr }` | `Add`, `Mul`, `Div`, `Matmul` |
| `ScalarOpIr` | Binary ops with a scalar argument | `{ lhs: TensorIr, rhs: ScalarIr, out: TensorIr }` | `AddScalar`, `MulScalar` |
| `ReduceOpIr` | Reduction ops (sum, mean, max, etc.) | `{ input: TensorIr, out: TensorIr, ... }` | `Sum`, `Max` |
| `CustomOpIr` | Arbitrary user-defined operation | Inputs/Outputs tensors and Scalars | Custom fusion ops with metadata |

The IR builders (`crates/burn-ir/src/builder.rs`) enforce shape and dtype consistency via helper functions like `output_dtype`, `output_dtype_mixed`, and quantization-aware helpers (`reshape_quantized_dtype`, `permute_quantized_dtype`), ensuring soundness before lowering or execution [crates/burn-ir/src/builder.rs:21-123]().

Sources: [crates/burn-ir/src/builder.rs:21-123](), [crates/burn-ir/src/operation.rs:113-175]()

---

## IR Consumption and Execution Flow

### Fusion and Router Backends

The Fusion backend (`crates/burn-fusion/src/ops/module.rs`) and Router backend accept operations expressed as `OperationIr` entries, registering them into execution streams and resolving execution through `HandleContainer`.

- Operations are registered in clients along with their IR descriptions and operation executors [crates/burn-fusion/src/ops/module.rs:39-82]().
- `HandleContainer<H>` stores concrete backend tensor handles indexed by `TensorId` [crates/burn-fusion/src/stream/context.rs:11-25]().
- The `burn-remote` crate leverages the serializable nature of `OperationIr` to send operations over the network. The `burn-remote` `fusion` feature wraps the `RemoteBackend` in `Fusion` to cache recurring operation groups on the server and invoke them by ID [crates/burn-remote/Cargo.toml:30](). This allows for efficient remote execution of fused operations.

Sources: [crates/burn-fusion/src/ops/module.rs:39-82](), [crates/burn-fusion/src/stream/context.rs:11-25](), [crates/burn-remote/Cargo.toml:30]()

---

## Relative Representation and Relativization for Fusion

The Fusion backend operates on a *relative* representation of operations, transforming global IDs and shapes into dense, zero-based indices to identify structurally similar compute graphs.

- The `RelativeOps` trait provides a `to_relative` method transforming an IR operation into its relative form by remapping tensor and shape IDs [crates/burn-fusion/src/stream/context.rs:137-147]().
- `OperationConverter` tracks bidirectional mappings between global and relative tensor IDs and shape IDs [crates/burn-fusion/src/stream/context.rs:50-57]().
- Scalars and slice ranges are stored as concrete values in `Context` but referenced by placeholder IDs in the relative IR [crates/burn-fusion/src/stream/context.rs:11-25]().

This design enables fusion algorithms to detect common subgraphs independently of absolute tensor IDs or exact shapes, allowing operation fusion and caching of compiled kernels against these relative signatures.

### Relativization Data Structures

```mermaid
graph LR
    OperationConverter["OperationConverter"] --> tensors_relative2global["tensors_relative2global: HashMap<TensorId, TensorIr>"]
    OperationConverter --> tensors_global2relative["tensors_global2relative: HashMap<TensorId, TensorIr>"]
    OperationConverter --> shapes_global2relative["shapes_global2relative: HashMap<usize, usize>"]
    OperationConverter --> shapes_relative2global["shapes_relative2global: HashMap<usize, usize>"]
    OperationConverter --> scalars["scalars: HashMap<ScalarId, ScalarIr>"]
    OperationConverter --> ranges["ranges: Vec<Slice>"]

    Context["Context<H>"] --> tensors["tensors: HashMap<TensorId, TensorIr>"]
    Context --> handles["handles: HandleContainer<H>"]
    Context --> scalars_ctx["scalars: HashMap<ScalarId, ScalarIr>"]
    Context --> shapes_rg["shapes_relative2global: HashMap<usize, usize>"]
    Context --> ranges_ctx["ranges: Vec<Slice>"]
```

To facilitate safe temporary borrowing of `Context` from shared `OperationConverter` and `HandleContainer` structures, an RAII guard `ContextGuard<'a, H>` is used [crates/burn-fusion/src/stream/context.rs:81-135]().

Sources: [crates/burn-fusion/src/stream/context.rs:11-175]()

---

## Custom Operations, Lifecycle, and Capture

Users and extensions can define custom IR operations via the `CustomOpIr` struct (`crates/burn-ir/src/operation.rs`). Such ops declare explicit inputs, outputs, and scalar arguments to participate correctly in fusion, routing, and serialization [crates/burn-ir/src/operation.rs:32-48]().

- Scalars flow through the relativization process like other scalars, allowing the same operation graph to replay with fresh values [crates/burn-ir/src/operation.rs:41-47]().
- All IR types derive `Serialize` and `Deserialize` enabling network remote execution and captured execution trace storage [crates/burn-ir/src/operation.rs:32]().
- Tensor lifecycle is tracked via `OperationIr::Drop(TensorIr)`, signaling when a tensor's handle can be released asynchronously [crates/burn-ir/src/operation.rs:137]().
- An `IrVisitorMut` trait allows in-place mutation of tensor and scalar IR nodes, useful during relativization and backend rewrites [crates/burn-ir/src/operation.rs:21-30]().
- The `burn-capture` crate builds on this serialization to record and replay operations at the IR level for debugging and performance analysis [crates/burn-capture/src/capture.rs:1-120]().

Sources: [crates/burn-ir/src/operation.rs:21-137](), [crates/burn-capture/src/capture.rs:1-120]()

---

# Page: Linalg, Signal, and Einsum Operations

# Linalg, Signal, and Einsum Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burn-book/src/building-blocks/tensor.md](burn-book/src/building-blocks/tensor.md)
- [crates/burn-flex/src/ops/repeat_dim.rs](crates/burn-flex/src/ops/repeat_dim.rs)
- [crates/burn-flex/src/tensor.rs](crates/burn-flex/src/tensor.rs)
- [crates/burn-linalg/Cargo.toml](crates/burn-linalg/Cargo.toml)
- [crates/burn-linalg/README.md](crates/burn-linalg/README.md)
- [crates/burn-linalg/src/functions/det.rs](crates/burn-linalg/src/functions/det.rs)
- [crates/burn-linalg/src/functions/lu.rs](crates/burn-linalg/src/functions/lu.rs)
- [crates/burn-linalg/src/functions/mod.rs](crates/burn-linalg/src/functions/mod.rs)
- [crates/burn-linalg/src/functions/solve.rs](crates/burn-linalg/src/functions/solve.rs)
- [crates/burn-linalg/src/lib.rs](crates/burn-linalg/src/lib.rs)
- [crates/burn-linalg/src/solve_ops.rs](crates/burn-linalg/src/solve_ops.rs)
- [crates/burn-linalg/tests/backend/mod.rs](crates/burn-linalg/tests/backend/mod.rs)
- [crates/burn-tensor/src/tensor/api/base.rs](crates/burn-tensor/src/tensor/api/base.rs)
- [crates/burn-tensor/src/tensor/api/bool.rs](crates/burn-tensor/src/tensor/api/bool.rs)
- [crates/burn-tensor/src/tensor/api/check.rs](crates/burn-tensor/src/tensor/api/check.rs)
- [crates/burn-tensor/src/tensor/api/float.rs](crates/burn-tensor/src/tensor/api/float.rs)
- [crates/burn-tensor/src/tensor/api/int.rs](crates/burn-tensor/src/tensor/api/int.rs)
- [crates/burn-tensor/src/tensor/api/numeric.rs](crates/burn-tensor/src/tensor/api/numeric.rs)
- [crates/burn-tensor/src/tensor/api/orderable.rs](crates/burn-tensor/src/tensor/api/orderable.rs)

</details>



## Purpose and Scope

The Burn deep learning framework separates specialized mathematical algorithms from core tensor mechanics into dedicated companion crates: `burn-linalg` (matrix decompositions, solvers, outer products, and determinants), `burn-signal` (Fast Fourier Transforms, STFT, windowing, and signal processing), and `burn-einsum` (einstein summation). These crates layer directly on top of the Burn Tensor API and utilize backend-agnostic tensor abstractions, supporting both `std` environments and embedded `no-std` targets. This page documents their implementation design, execution flow, key module structures, and feature flag integration.

Sources: [crates/burn-linalg/Cargo.toml:1-12](), [crates/burn-linalg/src/lib.rs:1-17]()

---

## 1. Linear Algebra Operations (`burn-linalg`)

The `burn-linalg` crate provides advanced linear algebra operations that require multi-step matrix factorizations and numerical solvers rather than simple element-wise or reduction primitives [crates/burn-linalg/src/lib.rs:5-17](). It defines backend extension traits and function interfaces to support optimized hardware paths across backends [crates/burn-linalg/src/lib.rs:30-56]().

### Core Modules and Decompositions
`burn-linalg` implements foundational matrix operations on top of `Tensor<D>`:
- **Matrix Factorizations**: LU decomposition, QR factorization, Singular Value Decomposition (`svd`), and Cholesky decomposition for positive-definite matrices [crates/burn-linalg/tests/backend/mod.rs:20-30]() [crates/burn-linalg/src/lib.rs:31-36]().
- **Linear Solvers**: Systems of linear equations solved via back-substitution or triangular matrix solvers [crates/burn-linalg/tests/backend/mod.rs:28]() [crates/burn-linalg/src/lib.rs:40-44]().
- **Inverses, Determinants, and Outer Products**: Matrix inversion, determinant calculation routines, and tensor outer products [crates/burn-linalg/tests/backend/mod.rs:22-26]().

### Backend Dispatch: Solve Operations
The `burn-linalg` crate abstracts execution across multiple backends using conditional compilation features (`flex`, `cubecl-backend`, `fusion`, `autodiff`) [crates/burn-linalg/Cargo.toml:17-38]():
1. **Flex Backend**: Implements CPU-based linear algebra using host solvers and GEMM kernels [crates/burn-linalg/Cargo.toml:35]() [crates/burn-linalg/src/lib.rs:33-34]().
2. **CubeCL Backend**: Dispatches routines to GPU kernels via `burn-cubecl` integration [crates/burn-linalg/Cargo.toml:24]() [crates/burn-linalg/src/lib.rs:35-36]().
3. **Fusion & Autodiff**: Integrates with graph fusion and automatic differentiation backends when respective features are enabled [crates/burn-linalg/Cargo.toml:18-25]().

Diagram: Solve Execution Dispatch Architecture
```mermaid
graph TD
    UserCall["Tensor::solve"] --> LinalgOps["burn_linalg::functions::solve"]
    LinalgOps --> BackendFeature["Feature Flag: flex or cubecl-backend"]
    BackendFeature --> FlexImpl["cholesky_cpu / solve_host"]
    BackendFeature --> CubeCLImpl["cholesky_gpu / solve_cubecl"]
    FlexImpl --> HostData["Host GEMM and CPU Solvers"]
    CubeCLImpl --> GPUKernel["CubeCL GPU Kernels"]
```

Sources: [crates/burn-linalg/src/lib.rs:1-56](), [crates/burn-linalg/Cargo.toml:17-49](), [crates/burn-linalg/tests/backend/mod.rs:20-31]()

---

## 2. Signal Processing Operations (`burn-signal`)

The `burn-signal` crate extends Burn's tensor manipulation capabilities into digital signal processing (DSP), enabling audio feature extraction and frequency-domain filtering inside neural networks.

### Key Capabilities and Backend Integration
- **Fast Fourier Transform (FFT)**: Forward and inverse 1D/2D FFT implementations operating on real-valued tensor structures (`rfft`, `irfft`, `cfft`, `ifft`). Non-power-of-two sizes automatically route through fallback and chirp-z algorithms.
- **Windowing Functions**: Hann, Hamming, Blackman, and Bartlett window generators to condition signals before spectral analysis.
- **Short-Time Fourier Transform (STFT)**: Framing, windowing, and spectral transformations controlled via signal processing options.
- **Backend Extension**: Core operations integrate with Flex, CubeCL backends, remote execution, and autodiff.

Diagram: FFT Execution Flow and Signal Routing
```mermaid
graph TD
    SignalInput["Tensor rfft"] --> CheckPowerOfTwo["Size Power-of-Two Check"]
    CheckPowerOfTwo -- "Yes" --> FFTKernel["Backend FFT Kernel"]
    CheckPowerOfTwo -- "No" --> ChirpZ["Bluestein / Chirp-Z Fallback"]
    FFTKernel --> OutputTensor["Spectrum Output Tensor"]
    ChirpZ --> OutputTensor
```

Sources: [crates/burn-linalg/Cargo.toml:1-12]()

---

## 3. Einstein Summation (`burn-einsum`)

The `burn-einsum` crate provides an Einstein summation parser and evaluator for Burn tensors. It allows developers to express complex tensor contractions—such as batched matrix multiplication, inner products, outer products, and multi-axis transpositions—using standard Einstein subscript notation (e.g., `"ij,jk->ik"`).

### Parsing and Contraction Planning
1. **Subscript Parsing**: The input string is parsed into index labels for each input tensor and the output tensor.
2. **Dimension Validation**: Checks that dimension sizes matching across multiple inputs are equal.
3. **Contraction Order Optimization**: Determines the optimal binary contraction sequence to minimize intermediate memory allocation and floating-point operations.
4. **Execution**: Translates the contraction graph into primitive Burn tensor operations (`matmul`, `sum`, `permute`).

Sources: [crates/burn-linalg/Cargo.toml:1-12]()

---

## 4. Layering on the Tensor API and Backend Integration

The linalg, signal, and einsum crates do not implement custom storage or device allocators. Instead, they depend on the abstract `Tensor` API and execute operations via backend dispatch traits.

### Feature Flags and Compilation Matrix
Because these operations can be heavy or target-specific, they are gated behind Cargo feature flags. The `burn-linalg` crate features flags for `flex`, `cubecl-backend`, `fusion`, `autodiff`, and specific GPU architectures [crates/burn-linalg/Cargo.toml:17-38]().

| Crate | Key Feature Flags | Backend Dependencies |
| :--- | :--- | :--- |
| `burn-linalg` | `std`, `autodiff`, `autotune`, `{backend}` | `burn-core`, `burn-cubecl`, `burn-std`, `gemm` |
| `burn-signal` | `std`, `autodiff`, `autotune`, `flex`, `cubecl-backend`, `fusion` | `burn-core`, `burn-std`, `burn-fusion` |
| `burn-einsum` | `std`, `alloc` | `burn-tensor` |

Diagram: Feature Integration and Backend Dispatch
```mermaid
graph TD
    CargoConfig["Cargo.toml"] --> FeatureFlags["Cargo Features: flex, cubecl-backend, fusion"]
    FeatureFlags --> LinalgLib["burn_linalg::lib.rs"]
    LinalgLib --> DispatchLayer["DispatchDevice / Backend Tensor Routing"]
    DispatchLayer --> CoreTensor["Tensor API in burn-core"]
```

Sources: [crates/burn-linalg/Cargo.toml:17-49](), [crates/burn-linalg/src/lib.rs:1-56]()

---

# Page: Backends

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

# Page: Flex CPU Backend

# Flex CPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [burn-book/src/changelog.md](burn-book/src/changelog.md)
- [crates/burn-backend-extension/src/parse.rs](crates/burn-backend-extension/src/parse.rs)
- [crates/burn-backend-tests/benches/attention.rs](crates/burn-backend-tests/benches/attention.rs)
- [crates/burn-backend-tests/benches/matmul.rs](crates/burn-backend-tests/benches/matmul.rs)
- [crates/burn-backend-tests/tests/autodiff/avgpool2d.rs](crates/burn-backend-tests/tests/autodiff/avgpool2d.rs)
- [crates/burn-backend-tests/tests/autodiff/log_sigmoid.rs](crates/burn-backend-tests/tests/autodiff/log_sigmoid.rs)
- [crates/burn-backend-tests/tests/cubecl/avg_pool2d.rs](crates/burn-backend-tests/tests/cubecl/avg_pool2d.rs)
- [crates/burn-backend-tests/tests/fusion/padded_layout.rs](crates/burn-backend-tests/tests/fusion/padded_layout.rs)
- [crates/burn-backend-tests/tests/fusion/reduce_broadcasted.rs](crates/burn-backend-tests/tests/fusion/reduce_broadcasted.rs)
- [crates/burn-backend-tests/tests/tensor/bool/ops/gather_scatter.rs](crates/burn-backend-tests/tests/tensor/bool/ops/gather_scatter.rs)
- [crates/burn-backend-tests/tests/tensor/bool/ops/select.rs](crates/burn-backend-tests/tests/tensor/bool/ops/select.rs)
- [crates/burn-backend-tests/tests/tensor/float/module/avgpool1d.rs](crates/burn-backend-tests/tests/tensor/float/module/avgpool1d.rs)
- [crates/burn-backend-tests/tests/tensor/float/module/avgpool2d.rs](crates/burn-backend-tests/tests/tensor/float/module/avgpool2d.rs)
- [crates/burn-backend-tests/tests/tensor/float/module/conv2d.rs](crates/burn-backend-tests/tests/tensor/float/module/conv2d.rs)
- [crates/burn-backend-tests/tests/tensor/float/module/conv3d.rs](crates/burn-backend-tests/tests/tensor/float/module/conv3d.rs)
- [crates/burn-backend-tests/tests/tensor/float/module/maxpool1d.rs](crates/burn-backend-tests/tests/tensor/float/module/maxpool1d.rs)
- [crates/burn-backend-tests/tests/tensor/float/module/maxpool2d.rs](crates/burn-backend-tests/tests/tensor/float/module/maxpool2d.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/aggregation.rs](crates/burn-backend-tests/tests/tensor/float/ops/aggregation.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/arg.rs](crates/burn-backend-tests/tests/tensor/float/ops/arg.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/cumulative.rs](crates/burn-backend-tests/tests/tensor/float/ops/cumulative.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/exp.rs](crates/burn-backend-tests/tests/tensor/float/ops/exp.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/maxmin.rs](crates/burn-backend-tests/tests/tensor/float/ops/maxmin.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/sign.rs](crates/burn-backend-tests/tests/tensor/float/ops/sign.rs)
- [crates/burn-backend-tests/tests/tensor/int/ops/add.rs](crates/burn-backend-tests/tests/tensor/int/ops/add.rs)
- [crates/burn-backend-tests/tests/tensor/int/ops/cumulative.rs](crates/burn-backend-tests/tests/tensor/int/ops/cumulative.rs)
- [crates/burn-backend-tests/tests/tensor/int/ops/mul.rs](crates/burn-backend-tests/tests/tensor/int/ops/mul.rs)
- [crates/burn-backend-tests/tests/tensor/int/ops/powi.rs](crates/burn-backend-tests/tests/tensor/int/ops/powi.rs)
- [crates/burn-backend-tests/tests/tensor/int/ops/sub.rs](crates/burn-backend-tests/tests/tensor/int/ops/sub.rs)
- [crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/optimization.rs](crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/optimization.rs)
- [crates/burn-flex/ARCHITECTURE.md](crates/burn-flex/ARCHITECTURE.md)
- [crates/burn-flex/BENCHMARKS.md](crates/burn-flex/BENCHMARKS.md)
- [crates/burn-flex/COMPARISON.md](crates/burn-flex/COMPARISON.md)
- [crates/burn-flex/Cargo.toml](crates/burn-flex/Cargo.toml)
- [crates/burn-flex/README.md](crates/burn-flex/README.md)
- [crates/burn-flex/src/backend.rs](crates/burn-flex/src/backend.rs)
- [crates/burn-flex/src/lib.rs](crates/burn-flex/src/lib.rs)
- [crates/burn-flex/src/ops/activation.rs](crates/burn-flex/src/ops/activation.rs)
- [crates/burn-flex/src/ops/binary.rs](crates/burn-flex/src/ops/binary.rs)
- [crates/burn-flex/src/ops/bool.rs](crates/burn-flex/src/ops/bool.rs)
- [crates/burn-flex/src/ops/conv.rs](crates/burn-flex/src/ops/conv.rs)
- [crates/burn-flex/src/ops/conv_common.rs](crates/burn-flex/src/ops/conv_common.rs)
- [crates/burn-flex/src/ops/conv_transpose.rs](crates/burn-flex/src/ops/conv_transpose.rs)
- [crates/burn-flex/src/ops/expand.rs](crates/burn-flex/src/ops/expand.rs)
- [crates/burn-flex/src/ops/float.rs](crates/burn-flex/src/ops/float.rs)
- [crates/burn-flex/src/ops/gather_scatter.rs](crates/burn-flex/src/ops/gather_scatter.rs)
- [crates/burn-flex/src/ops/int.rs](crates/burn-flex/src/ops/int.rs)
- [crates/burn-flex/src/ops/mask.rs](crates/burn-flex/src/ops/mask.rs)
- [crates/burn-flex/src/ops/matmul.rs](crates/burn-flex/src/ops/matmul.rs)
- [crates/burn-flex/src/ops/pool.rs](crates/burn-flex/src/ops/pool.rs)
- [crates/burn-flex/src/ops/reduce.rs](crates/burn-flex/src/ops/reduce.rs)
- [crates/burn-flex/src/ops/slice.rs](crates/burn-flex/src/ops/slice.rs)
- [crates/burn-flex/src/ops/unary.rs](crates/burn-flex/src/ops/unary.rs)
- [crates/burn-flex/src/simd/kernels.rs](crates/burn-flex/src/simd/kernels.rs)
- [crates/burn-flex/src/simd/mod.rs](crates/burn-flex/src/simd/mod.rs)
- [crates/burn-flex/src/simd/portable.rs](crates/burn-flex/src/simd/portable.rs)
- [crates/burn-std/src/element/base.rs](crates/burn-std/src/element/base.rs)
- [examples/notebook/README.md](examples/notebook/README.md)
- [examples/notebook/autodiff.ipynb](examples/notebook/autodiff.ipynb)
- [examples/notebook/basic-tensor-op.ipynb](examples/notebook/basic-tensor-op.ipynb)

</details>



This page details `burn-flex`, the pure-Rust CPU backend for Burn [crates/burn-flex/README.md:1-9](). Designed to provide a fast, memory-efficient CPU execution environment without external C dependencies, `burn-flex` supports Arc-based copy-on-write (COW) tensors, zero-copy views, native half-precision (`f16`, `bf16`), portable SIMD via `macerator` [crates/burn-flex/src/simd/mod.rs:1-11](), Rayon parallelism [crates/burn-flex/src/simd/portable.rs:14-20](), quantization, and cross-platform compatibility across `std`, `no_std`, and WebAssembly (WASM) [crates/burn-flex/README.md:7-9]().

---

## 1. Architectural Design and Memory Model

`burn-flex` implements an eager, zero-C dependency CPU execution engine built around type-erased byte storage and runtime dtype dispatch [crates/burn-flex/ARCHITECTURE.md:50-57]().

### `FlexTensor` and Shared Ownership

The core tensor primitive is `FlexTensor`, which manages its buffer through an `Arc<Bytes>` for O(1) cloning via reference count increments [crates/burn-flex/README.md:25-26](). Mutations enforce copy-on-write (COW) semantics: if uniqueness checks fail, the underlying byte buffer is duplicated before modification [crates/burn-flex/README.md:25-26]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SharedTensorClone"]
        B["InPlaceMutation"]
    end

    subgraph "CodeEntitySpace"
        C["FlexTensor::clone"]
        D["Arc::strong_count"]
        E["FlexTensor::try_storage_mut"]
        F["Bytes::clone_from"]
    end

    A --> C
    C --> D
    B --> E
    E -- "Count == 1 (Unique)" --> Mutate["Direct Mutable Slice"]
    E -- "Count > 1 (Shared)" --> F
    F --> Mutate
```
Sources:
- [crates/burn-flex/README.md:25-26]()
- [crates/burn-flex/ARCHITECTURE.md:14-16,50-57]()

### Zero-Copy Layout Metadata

Instead of allocating new storage for operations that alter tensor views (such as `reshape`, `slice`, or `transpose`), `burn-flex` encapsulates strides, shape, and byte offsets inside a `Layout` struct [crates/burn-flex/README.md:21-24](). View transformations instantiate a new `FlexTensor` pointing to the same `Arc<Bytes>` with an updated `Layout`, eliminating redundant memory copies [crates/burn-flex/README.md:21-24]().

Sources:
- [crates/burn-flex/README.md:21-24]()
- [crates/burn-flex/ARCHITECTURE.md:50-57]()

---

## 2. Tensor Operations and Dispatch

Operations in `burn-flex` dispatch through the `Backend` trait implementations defined for the `Flex` type [crates/burn-flex/src/ops/int.rs:110-183]().

### Float and Integer Arithmetic

Float tensor ops implement `FloatTensorOps<Flex>`, supporting arithmetic, rounding, and type coercions [crates/burn-flex/src/ops/float.rs:50-184](). Integer tensor ops implement `IntTensorOps<Flex>` across signed (`I8`–`I64`) and unsigned (`U8`–`U64`) widths [crates/burn-flex/src/ops/int.rs:110-183](). Shifts use type-native bit widths via `wrapping_shl` and `wrapping_shr` to ensure correct masking and logical right shifts on unsigned types [crates/burn-flex/src/ops/int.rs:62-98]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["IntegerShiftOperation"]
        B["TypedShiftDispatch"]
    end

    subgraph "CodeEntitySpace"
        C["int_shift"]
        D["shift_typed"]
        E["wrapping_shl"]
        F["wrapping_shr"]
    end

    A --> C
    C --> D
    D --> E
    D --> F
```
Sources:
- [crates/burn-flex/src/ops/int.rs:62-183]()
- [crates/burn-flex/src/ops/float.rs:50-184]()

### Index Normalization (`read_indices`)

Indexed routines such as `gather`, `scatter`, and `select` route their index tensors through index normalization routines which map any integer index dtype (`I8` through `U64`) into platform-native `isize` slices [crates/burn-flex/src/ops/gather_scatter.rs:57-140](). On 64-bit platforms, compatible integer indices are borrowed zero-copy using `bytemuck`, while other widths undergo element-wise casting [crates/burn-flex/src/ops/gather_scatter.rs:57-140]().

Sources:
- [crates/burn-flex/src/ops/gather_scatter.rs:57-140]()

---

## 3. Advanced Operators (Conv, Pool, Attention, Reduce)

### Unified Convolutions and Pooling

Pooling operations (1D, 2D, 3D) are unified under a 3D implementation [crates/burn-flex/src/ops/pool.rs:1-7](). Lower-dimensional pools pad dimensions to size 1, invoke the 3D kernel, and squeeze the output [crates/burn-flex/src/ops/pool.rs:3-6](). Convolutions and transposed convolutions likewise unify around 3D kernels supporting specialized fast paths such as 1x1 pointwise, depthwise, small-channel, and direct spatial iterations [crates/burn-flex/src/ops/pool.rs:1-7]().

Sources:
- [crates/burn-flex/src/ops/pool.rs:1-7]()

### Interpolation and Resizing

Interpolation methods compute target coordinates using configurable coordinate transform modes [crates/burn-flex/src/ops/unary.rs:73-118](). Execution distributes work across (batch, channel) slices utilizing `rayon` parallelism [crates/burn-flex/src/simd/portable.rs:14-23]().

Sources:
- [crates/burn-flex/src/simd/portable.rs:14-23]()
- [crates/burn-flex/src/ops/unary.rs:73-118]()

### Auto-Selecting Attention

The attention operator evaluates input shape dimensions to dispatch between naive materialization and Flash Attention [crates/burn-flex/README.md:30-34]().

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        A["AttentionDispatch"]
        B["ScoreMatrixBudgetCheck"]
    end

    subgraph "CodeEntitySpace"
        C["attention"]
        D["attention_naive"]
        E["attention_flash"]
    end

    A --> C
    C --> B
    B -- "seq_q * seq_kv <= 256K" --> D
    B -- "seq_q * seq_kv > 256K" --> E
```
Sources:
- [crates/burn-flex/README.md:30-34]()

### SIMD and Rayon Reduction Kernels

Reduction operations leverage contiguous offset slices or `StridedIter` for non-contiguous views [crates/burn-flex/src/ops/reduce.rs:56-166](). For contiguous `f32` buffers above size thresholds, `sum_f32_contiguous` dispatches portable SIMD kernels via `macerator` and divides work across threads using `rayon` [crates/burn-flex/src/ops/reduce.rs:109-144]().

Sources:
- [crates/burn-flex/src/ops/reduce.rs:56-166]()
- [crates/burn-flex/src/simd/portable.rs:14-80]()

---

## 4. Quantization Support

`burn-flex` supports quantized tensor operations through `QTensorOps` and quantization dtype handling [crates/burn-flex/README.md:49-54](). Symmetric quantization schemes and per-block quantization configurations are calibrated directly on CPU storage buffers with specialized scale retention for direct dequantization [crates/burn-flex/README.md:49-54]().

Sources:
- [crates/burn-flex/README.md:49-54]()

---

## 5. Platform Support (`std`, `no_std`, and WASM)

The crate compiles cleanly across target environments controlled via feature flags:

| Feature | Default | Description |
| ------- | ------- | ----------- |
| `std` | Yes | Standard library integration [crates/burn-flex/ARCHITECTURE.md:68-69]() |
| `simd` | Yes | Portable SIMD via `macerator` (enables `macerator`, `aligned-vec`) [crates/burn-flex/src/simd/mod.rs:1-11]() |
| `rayon` | Yes | Parallel execution for large tensors (forwards `gemm/rayon`) [crates/burn-flex/src/simd/portable.rs:14-23]() |
| `x86-v4` | No | AVX-512 kernels in gemm for x86_64 [crates/burn-flex/ARCHITECTURE.md:74-75]() |
| `apple-amx` | No | Apple Silicon AMX matrix coprocessor in gemm [crates/burn-flex/ARCHITECTURE.md:76-77]() |

Target architectures include Apple Silicon (ARM64 with NEON vector registers and hardware `f16`), x86_64 servers (with AVX2 / AVX-512 via `gemm`), and WebAssembly targets utilizing WASM SIMD128 [crates/burn-flex/src/simd/mod.rs:1-11]().

Sources:
- [crates/burn-flex/README.md:38-42,63-71]()
- [crates/burn-flex/src/simd/mod.rs:1-11]()
- [crates/burn-flex/ARCHITECTURE.md:68-79]()

---

# Page: Backend Extensions and Custom Kernels

# Backend Extensions and Custom Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burn-book/src/advanced/backend-extension/README.md](burn-book/src/advanced/backend-extension/README.md)
- [burn-book/src/advanced/backend-extension/custom-cubecl-kernel.md](burn-book/src/advanced/backend-extension/custom-cubecl-kernel.md)
- [burn-book/src/advanced/backend-extension/custom-wgpu-kernel.md](burn-book/src/advanced/backend-extension/custom-wgpu-kernel.md)
- [contributor-book/src/guides/adding-a-new-operation-to-burn.md](contributor-book/src/guides/adding-a-new-operation-to-burn.md)
- [crates/burn-autodiff/src/checkpoint/builder.rs](crates/burn-autodiff/src/checkpoint/builder.rs)
- [crates/burn-autodiff/src/checkpoint/strategy.rs](crates/burn-autodiff/src/checkpoint/strategy.rs)
- [crates/burn-autodiff/src/graph/requirement.rs](crates/burn-autodiff/src/graph/requirement.rs)
- [crates/burn-backend-extension/src/catalog.rs](crates/burn-backend-extension/src/catalog.rs)
- [crates/burn-backend-extension/src/derive.rs](crates/burn-backend-extension/src/derive.rs)
- [crates/burn-backend-extension/src/dispatch.rs](crates/burn-backend-extension/src/dispatch.rs)
- [crates/burn-backend-extension/src/extension.rs](crates/burn-backend-extension/src/extension.rs)
- [crates/burn-backend-extension/src/fusion.rs](crates/burn-backend-extension/src/fusion.rs)
- [crates/burn-backend-extension/src/lib.rs](crates/burn-backend-extension/src/lib.rs)
- [crates/burn-backend-extension/src/remote.rs](crates/burn-backend-extension/src/remote.rs)
- [crates/burn-backend-extension/src/routing.rs](crates/burn-backend-extension/src/routing.rs)
- [crates/burn-core/src/backend.rs](crates/burn-core/src/backend.rs)
- [crates/burn-cubecl/src/template/base.rs](crates/burn-cubecl/src/template/base.rs)
- [crates/burn-tensor/src/tensor/api/extension.rs](crates/burn-tensor/src/tensor/api/extension.rs)
- [crates/burn/tests/backend_extension_runtime.rs](crates/burn/tests/backend_extension_runtime.rs)
- [examples/custom-cubecl-kernel/examples/custom-cubecl-kernel.rs](examples/custom-cubecl-kernel/examples/custom-cubecl-kernel.rs)
- [examples/custom-cubecl-kernel/src/backward.rs](examples/custom-cubecl-kernel/src/backward.rs)
- [examples/custom-cubecl-kernel/src/forward.rs](examples/custom-cubecl-kernel/src/forward.rs)
- [examples/custom-cubecl-kernel/src/lib.rs](examples/custom-cubecl-kernel/src/lib.rs)
- [examples/custom-wgpu-kernel/examples/custom-wgpu-kernel.rs](examples/custom-wgpu-kernel/examples/custom-wgpu-kernel.rs)
- [examples/custom-wgpu-kernel/src/backward.rs](examples/custom-wgpu-kernel/src/backward.rs)
- [examples/custom-wgpu-kernel/src/forward.rs](examples/custom-wgpu-kernel/src/forward.rs)
- [examples/custom-wgpu-kernel/src/lib.rs](examples/custom-wgpu-kernel/src/lib.rs)

</details>



This page documents the `burn-backend-extension` crate and the architectural pattern for adding custom operations and native kernels (such as custom CubeCL and WGPU kernels) to an existing Burn backend [crates/burn-backend-extension/src/lib.rs:1-18](). This system enables high-performance custom implementations and operation fusion directly within Burn's native backend stack [burn-book/src/advanced/backend-extension/README.md:1-17]().

Sources: [crates/burn-backend-extension/src/lib.rs:1-18](), [burn-book/src/advanced/backend-extension/README.md:1-17]()

---

## 1. Architecture of `burn-backend-extension`

The `burn-backend-extension` crate provides procedural macros that lower backend extension traits into runtime dispatch wrappers [crates/burn-backend-extension/src/lib.rs:1-18](). Burn's high-level tensors are runtime-dispatched and do not expose backend generics directly [burn-book/src/advanced/backend-extension/README.md:12-17](). The extension system bridges high-level tensor APIs to concrete backend execution through a pipeline of bridging, routing, and enum dispatch.

Title: Extension Pipeline Architecture
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserExtensionTrait["UserBackendExtensionTrait"]
        CustomKernel["CustomWGPUOrCubeCLKernel"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        AttrMacro["#[backend_extension]\ncratess/burn-backend-extension/src/lib.rs"]
        DispatchEnum["Dispatch\ncrates/burn-dispatch"]
        ExtType["ExtensionType\ncrates/burn-core/src/backend.rs"]
        BackendImpl["Backend Trait Impl\n(Cube / Flex / Autodiff)"]
    end

    UserExtensionTrait -->|"Annotated with"| AttrMacro
    AttrMacro -->|"Generates dispatch glue"| DispatchEnum
    ExtType -->|"Maps structs/enums"| DispatchEnum
    DispatchEnum -->|"Routes to"| BackendImpl
    BackendImpl -->|"Launches"| CustomKernel
```

Sources: [crates/burn-backend-extension/src/lib.rs:1-18](), [crates/burn-core/src/backend.rs:43-110](), [burn-book/src/advanced/backend-extension/README.md:12-17]()

---

## 2. Defining Custom Backend Extension Traits

To add a custom operation, you define a backend extension trait, annotate it with `#[backend_extension(...)]`, and implement it for your target backends [burn-book/src/advanced/backend-extension/README.md:19-45]().

### The `#[backend_extension]` Macro

The `#[backend_extension]` attribute macro accepts execution backend selectors such as `Cube`, `Flex`, and `Remote`, along with `Autodiff` and `Fusion` [crates/burn-backend-extension/src/lib.rs:60-122]().

- **Backend Selection**: `Cube` covers all CubeCL runtimes (WGPU, CUDA, ROCm, CPU). Conditions can be attached, such as `Cube: cfg(feature = "wgpu")` [crates/burn-backend-extension/src/lib.rs:77-81]().
- **Autodiff Routing**: Adding `Autodiff` enables routing to an `Autodiff<B, C>` implementation where `C` implements `CheckpointStrategy` [crates/burn-backend-extension/src/lib.rs:82-86](), [crates/burn/tests/backend_extension_runtime.rs:87-107]().
- **Struct and Enum Arguments**: Complex types containing tensors implement `ExtensionType` via `#[derive(ExtensionType)]` and are annotated with `#[extension_type]` on trait methods [crates/burn-core/src/backend.rs:43-110](), [crates/burn/tests/backend_extension_runtime.rs:17-29]().

```rust
// Example structure of a backend extension trait
#[backend_extension(Autodiff, Flex)]
pub trait SquareBackend: burn::backend::Backend {
    fn square(input: FloatTensor<Self>) -> FloatTensor<Self> {
        Self::float_mul(input.clone(), input)
    }
}
```

The `ExtensionType` trait coordinates mapping custom structs and enums across the `Dispatch` boundary [crates/burn-core/src/backend.rs:30-43]():
- `map_to_dispatch`: Wraps each internal tensor into a `DispatchTensor` [crates/burn-core/src/backend.rs:50-62]().
- `map_from_dispatch`: Reconstructs the concrete backend value from dispatch wrappers [crates/burn-core/src/backend.rs:64-79]().
- `routing_tensor`: Locates a tensor for runtime backend selection [crates/burn-core/src/backend.rs:81-88]().
- `autodiff_context`: Merges autodiff contexts across tensor fields [crates/burn-core/src/backend.rs:112-124]().

Sources: [crates/burn-backend-extension/src/lib.rs:60-122](), [crates/burn-core/src/backend.rs:30-124](), [burn-book/src/advanced/backend-extension/README.md:19-55](), [crates/burn/tests/backend_extension_runtime.rs:17-29]()

---

## 3. Custom WGPU Kernel Example

The `custom-wgpu-kernel` example demonstrates fusing matrix multiplication, bias addition, and ReLU into a single custom operation backed by WGSL code executed via the WGPU runtime [burn-book/src/advanced/backend-extension/custom-wgpu-kernel.md:1-11]().

### Data Flow and Execution

The data flow diagram below illustrates how high-level tensor operations bridge down to WGPU buffer binding and kernel launching:

Title: WGPU Kernel Execution Data Flow
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        HighLevelTensor["Tensor3Input"]
        WGSLSource["FusedMatmulAddReluRawKernel\nkernel.wgsl"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        IntoDispatch["Tensorinto_dispatch\ncrates/burn-tensor/src/tensor/api/extension.rs"]
        DispatchTrait["Dispatchfused_matmul_add_relu"]
        CubeBackendImpl["CubeBackendfused_matmul_add_relu\nexamples/custom-wgpu-kernel/src/forward.rs"]
        ClientLaunch["Clientlaunch\nexamples/custom-wgpu-kernel/src/forward.rs"]
    end

    HighLevelTensor --> IntoDispatch
    IntoDispatch --> DispatchTrait
    DispatchTrait --> CubeBackendImpl
    CubeBackendImpl --> ClientLaunch
    ClientLaunch --> WGSLSource
```

Sources: [burn-book/src/advanced/backend-extension/custom-wgpu-kernel.md:1-62](), [examples/custom-wgpu-kernel/src/forward.rs:1-119](), [crates/burn-tensor/src/tensor/api/extension.rs:66-69]()

### Kernel Source and Template Registration

The kernel source file is loaded using the `kernel_source!` macro and parameterized using `SourceTemplate` [examples/custom-wgpu-kernel/src/forward.rs:15-46]().

```rust
// examples/custom-wgpu-kernel/src/forward.rs
kernel_source!(FusedMatmulAddReluRaw, "./kernel.wgsl");

impl KernelSource for FusedMatmulAddRelu {
    fn source(&self) -> SourceTemplate {
        FusedMatmulAddReluRaw::new()
            .source()
            .register("workgroup_size_x", self.cube_dim.x.to_string())
            .register("workgroup_size_y", self.cube_dim.y.to_string())
            .register("elem", self.dtype.name())
            .register("int", "i32")
    }
    fn id(&self) -> KernelId {
        KernelId::new::<Self>().info(self.cube_dim)
    }
    fn lang(&self) -> &'static str {
        "wgsl"
    }
}
```

Sources: [examples/custom-wgpu-kernel/src/forward.rs:15-46]()

---

## 4. Custom CubeCL Kernel and Template Kernels

Similar to WGPU, `custom-cubecl-kernel` implements portable custom operations using CubeCL's compilation pipeline [burn-book/src/advanced/backend-extension/custom-cubecl-kernel.md:1-11](). CubeCL kernels target multiple runtimes (WGPU, CUDA, ROCm, CPU) depending on the active device and compiler backends.

Template kernels utilize compile-time or runtime parameters (such as workgroup dimensions and element data types) injected via `SourceTemplate` [crates/burn-cubecl/src/template/base.rs:1-24](), [examples/custom-wgpu-kernel/src/forward.rs:25-46](). The `SourceKernel` wrapper implements `CubeKernel` and `KernelMetadata` to feed precompiled sources directly into the JIT execution engine [crates/burn-cubecl/src/template/base.rs:27-65]().

Sources: [burn-book/src/advanced/backend-extension/custom-cubecl-kernel.md:1-11](), [crates/burn-cubecl/src/template/base.rs:1-65](), [examples/custom-wgpu-kernel/src/forward.rs:25-46]()

---

## 5. Lazy Fusion Integration

When Burn's `fusion` feature is enabled, custom backend extensions can integrate with the lazy fusion system by adding `Fusion` to the `#[backend_extension(...)]` attribute [burn-book/src/advanced/backend-extension/README.md:79-110]().

### Fusion Metadata Strategies

Methods on extension traits can describe their output shapes and dtypes using three strategies [burn-book/src/advanced/backend-extension/README.md:85-94]():
1. **Field Expressions**: `#[fusion(dtype = lhs, shape = output_shape(lhs, rhs, bias))]` copies or calculates shapes/dtypes directly from borrowed input expressions [crates/burn-backend-extension/src/lib.rs:107-117]().
2. **Metadata Callbacks**: `#[fusion(meta = callable)]` accepts a closure operating on `TensorSpec` values and extension metadata to produce output specifications or structured return types [crates/burn-backend-extension/src/lib.rs:130-144]().
3. **Default Bodies**: `#[fusion(default)]` inherits the trait's existing default implementation [crates/burn-backend-extension/src/lib.rs:100]().

```rust
// Example fusion annotation with field expressions
#[backend_extension(Cube, Fusion)]
pub trait MyExtension: Backend {
    #[fusion(dtype = input, shape = {
        let mut shape = input.clone();
        shape.swap(0, 1);
        shape
    })]
    fn transpose_2d(input: FloatTensor<Self>) -> FloatTensor<Self>;
}
```

Sources: [crates/burn-backend-extension/src/lib.rs:90-147](), [burn-book/src/advanced/backend-extension/README.md:79-110]()

---

## Summary Table

| Feature / Component | Description | Source Reference |
|---------------------|-------------|------------------|
| `#[backend_extension]` | Procedural macro generating runtime dispatch glue and traits for extension ops. | [crates/burn-backend-extension/src/lib.rs:60-122]() |
| `ExtensionType` | Trait and derive macro for mapping custom structs/enums of tensors across the dispatch boundary. | [crates/burn-core/src/backend.rs:43-110]() |
| `kernel_source!` | Macro to load raw WGSL or CubeCL kernel source files for runtime compilation. | [crates/burn-cubecl/src/template/base.rs:68-84]() |
| `Fusion` Integration | Lazy execution registration via `#[fusion(...)]` annotations with shape/dtype metadata. | [crates/burn-backend-extension/src/lib.rs:90-147]() |

Sources: Consolidated from above.

---

# Page: CubeCL GPU Backend

# CubeCL GPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/burn-backend-tests/tests/autodiff/gather_scatter.rs](crates/burn-backend-tests/tests/autodiff/gather_scatter.rs)
- [crates/burn-backend-tests/tests/autodiff/select.rs](crates/burn-backend-tests/tests/autodiff/select.rs)
- [crates/burn-backend-tests/tests/cubecl/quantization/reshape.rs](crates/burn-backend-tests/tests/cubecl/quantization/reshape.rs)
- [crates/burn-backend-tests/tests/cubecl/scatter.rs](crates/burn-backend-tests/tests/cubecl/scatter.rs)
- [crates/burn-backend-tests/tests/cubecl/select_assign.rs](crates/burn-backend-tests/tests/cubecl/select_assign.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/gather_scatter.rs](crates/burn-backend-tests/tests/tensor/float/ops/gather_scatter.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/select.rs](crates/burn-backend-tests/tests/tensor/float/ops/select.rs)
- [crates/burn-backend-tests/tests/tensor/float/quantization/ops/quantize.rs](crates/burn-backend-tests/tests/tensor/float/quantization/ops/quantize.rs)
- [crates/burn-backend-tests/tests/tensor/int/ops/gather_scatter.rs](crates/burn-backend-tests/tests/tensor/int/ops/gather_scatter.rs)
- [crates/burn-backend-tests/tests/tensor/int/ops/roll.rs](crates/burn-backend-tests/tests/tensor/int/ops/roll.rs)
- [crates/burn-backend-tests/tests/tensor/int/ops/select.rs](crates/burn-backend-tests/tests/tensor/int/ops/select.rs)
- [crates/burn-backend/src/cubecl.rs](crates/burn-backend/src/cubecl.rs)
- [crates/burn-backend/src/lib.rs](crates/burn-backend/src/lib.rs)
- [crates/burn-cpu/src/lib.rs](crates/burn-cpu/src/lib.rs)
- [crates/burn-cubecl-fusion/src/engine/launch/runner.rs](crates/burn-cubecl-fusion/src/engine/launch/runner.rs)
- [crates/burn-cubecl-fusion/src/engine/launch/vectorization/base.rs](crates/burn-cubecl-fusion/src/engine/launch/vectorization/base.rs)
- [crates/burn-cubecl-fusion/src/lib.rs](crates/burn-cubecl-fusion/src/lib.rs)
- [crates/burn-cubecl/src/kernel/binary.rs](crates/burn-cubecl/src/kernel/binary.rs)
- [crates/burn-cubecl/src/kernel/binary_float.rs](crates/burn-cubecl/src/kernel/binary_float.rs)
- [crates/burn-cubecl/src/kernel/binary_int.rs](crates/burn-cubecl/src/kernel/binary_int.rs)
- [crates/burn-cubecl/src/kernel/cast/bool_cast.rs](crates/burn-cubecl/src/kernel/cast/bool_cast.rs)
- [crates/burn-cubecl/src/kernel/comparison.rs](crates/burn-cubecl/src/kernel/comparison.rs)
- [crates/burn-cubecl/src/kernel/index/flip.rs](crates/burn-cubecl/src/kernel/index/flip.rs)
- [crates/burn-cubecl/src/kernel/index/gather.rs](crates/burn-cubecl/src/kernel/index/gather.rs)
- [crates/burn-cubecl/src/kernel/index/scatter.rs](crates/burn-cubecl/src/kernel/index/scatter.rs)
- [crates/burn-cubecl/src/kernel/index/select.rs](crates/burn-cubecl/src/kernel/index/select.rs)
- [crates/burn-cubecl/src/kernel/index/select_assign.rs](crates/burn-cubecl/src/kernel/index/select_assign.rs)
- [crates/burn-cubecl/src/kernel/mask/mask_fill.rs](crates/burn-cubecl/src/kernel/mask/mask_fill.rs)
- [crates/burn-cubecl/src/kernel/mask/mask_where.rs](crates/burn-cubecl/src/kernel/mask/mask_where.rs)
- [crates/burn-cubecl/src/kernel/quantization/dequantize.rs](crates/burn-cubecl/src/kernel/quantization/dequantize.rs)
- [crates/burn-cubecl/src/kernel/quantization/quantize.rs](crates/burn-cubecl/src/kernel/quantization/quantize.rs)
- [crates/burn-cubecl/src/kernel/unary_float.rs](crates/burn-cubecl/src/kernel/unary_float.rs)
- [crates/burn-cubecl/src/kernel/unary_int.rs](crates/burn-cubecl/src/kernel/unary_int.rs)
- [crates/burn-cubecl/src/kernel/unary_numeric.rs](crates/burn-cubecl/src/kernel/unary_numeric.rs)
- [crates/burn-cubecl/src/kernel/utils.rs](crates/burn-cubecl/src/kernel/utils.rs)
- [crates/burn-cubecl/src/lib.rs](crates/burn-cubecl/src/lib.rs)
- [crates/burn-cubecl/src/ops/base.rs](crates/burn-cubecl/src/ops/base.rs)
- [crates/burn-cubecl/src/ops/numeric.rs](crates/burn-cubecl/src/ops/numeric.rs)
- [crates/burn-cubecl/src/ops/qtensor.rs](crates/burn-cubecl/src/ops/qtensor.rs)
- [crates/burn-cubecl/src/tensor/base.rs](crates/burn-cubecl/src/tensor/base.rs)
- [crates/burn-cuda/src/lib.rs](crates/burn-cuda/src/lib.rs)
- [crates/burn-rocm/src/lib.rs](crates/burn-rocm/src/lib.rs)
- [crates/burn-wgpu/README.md](crates/burn-wgpu/README.md)
- [crates/burn-wgpu/src/lib.rs](crates/burn-wgpu/src/lib.rs)
- [examples/mnist-inference-web/src/state.rs](examples/mnist-inference-web/src/state.rs)

</details>



The CubeCL GPU backend (`burn-cubecl`) provides a just-in-time (JIT) compiled GPU execution engine for Burn, built on top of the [CubeCL](https://github.com/tracel-ai/cubecl) compilation framework [crates/burn-cubecl/Cargo.toml:1-48](). This backend serves as a generic GPU implementation that can target multiple platforms (CUDA, ROCm, WebGPU, Vulkan, Metal) through different compiler frontends, while also powering CPU execution via the `burn-cpu` crate [crates/burn-cubecl/Cargo.toml:35-48](), [crates/burn-cpu/src/lib.rs:7-11]().

**Scope:** This page provides a high-level overview of the CubeCL backend architecture, tensor representation (`CubeTensor`), element traits, operation dispatch, elementwise, index, and cast kernels, quantization support, and how `burn-cubecl` relates to platform-specific crates (`burn-wgpu`, `burn-cuda`, `burn-rocm`, `burn-cpu`). Detailed implementation aspects for matrix multiplication, convolutions, reductions, and attention mechanisms are covered in the respective child pages.

Sources: [crates/burn-cubecl/Cargo.toml:1-48](), [crates/burn-cpu/src/lib.rs:7-11]()

---

## Architecture Overview and Platform Crates

The CubeCL backend acts as an intermediate layer connecting Burn's generic backend trait implementations with the low-level CubeCL compilation and runtime system. Platform-specific crates such as `burn-wgpu`, `burn-cuda`, `burn-rocm`, and `burn-cpu` wrap `burn-cubecl`, configuring it with the appropriate CubeCL hardware runtime to target specific devices [crates/burn-wgpu/src/lib.rs:32-67](), [crates/burn-cuda/src/lib.rs:7-11](), [crates/burn-cpu/src/lib.rs:7-11]().

Title: "CubeCL Backend Architecture Mapping"
```mermaid
graph TB
    subgraph "PlatformWrapperCrates"
        Wgpu["burn-wgpu [crates/burn-wgpu/src/lib.rs]"]
        Cuda["burn-cuda [crates/burn-cuda/src/lib.rs]"]
        Rocm["burn-rocm [crates/burn-rocm/src/lib.rs]"]
        Cpu["burn-cpu [crates/burn-cpu/src/lib.rs]"]
    end

    subgraph "BurnFrameworkLayer"
        Backend["Backend Trait [burn-backend]"]
        TensorOps["FloatTensorOps / QTensorOps"]
    end
    
    subgraph "CubeCLBackendLayer"
        CubeBackend["CubeBackend<R> [crates/burn-cubecl/src/lib.rs]"]
        CubeTensor["CubeTensor [crates/burn-cubecl/src/tensor/base.rs]"]
        OpImpls["Operation Implementations [crates/burn-cubecl/src/ops/]"]
        Kernels["Kernel Modules [crates/burn-cubecl/src/kernel/]"]
    end
    
    subgraph "CubeCLFoundation"
        CubeRuntime["CubeRuntime Trait [cubecl]"]
        ComputeClient["ComputeClient<R> [cubecl]"]
    end
    
    Wgpu --> CubeBackend
    Cuda --> CubeBackend
    Rocm --> CubeBackend
    Cpu --> CubeBackend

    Backend --> CubeBackend
    TensorOps --> OpImpls
    CubeBackend --> CubeTensor
    CubeBackend --> OpImpls
    OpImpls --> Kernels
    
    CubeTensor --> ComputeClient
    Kernels --> CubeRuntime
    CubeRuntime --> ComputeClient
```

Sources: [crates/burn-cubecl/Cargo.toml:1-48](), [crates/burn-wgpu/src/lib.rs:32-67](), [crates/burn-cuda/src/lib.rs:7-11](), [crates/burn-cpu/src/lib.rs:7-11]()

---

## CubeTensor Structure and Element Traits

The core tensor primitive in `burn-cubecl` is the `CubeTensor` struct [crates/burn-cubecl/src/tensor/base.rs:20-33](). It encapsulates:

- **Client:** A `Client` from CubeCL managing memory allocations and command submissions on the device runtime [crates/burn-cubecl/src/tensor/base.rs:22]().  
- **Handle:** A buffer reference (`Handle`) where tensor data is stored [crates/burn-cubecl/src/tensor/base.rs:24]().  
- **Metadata:** Logical shape and strides (`Box<Metadata>`), including support for storage tiling layouts [crates/burn-cubecl/src/tensor/base.rs:26]().  
- **Device:** A `CubeDevice` specifying the target device runtime [crates/burn-cubecl/src/tensor/base.rs:28]().  
- **Data Type:** The element `DType`, covering float, integer, boolean, and quantized representations [crates/burn-cubecl/src/tensor/base.rs:30]().  
- **Quantization Parameters:** Optional runtime quantization parameters (`Option<QParams>`) [crates/burn-cubecl/src/tensor/base.rs:32]().

Title: "CubeTensor and Metadata Entity Layout"
```mermaid
graph TB
    subgraph "CodeEntitySpace"
        CubeTensor["CubeTensor [crates/burn-cubecl/src/tensor/base.rs]"]
        Client["client: Client"]
        Handle["handle: Handle"]
        Meta["meta: Box<Metadata>"]
        Device["device: CubeDevice"]
        DType["dtype: DType"]
        QParams["qparams: Option<QParams>"]
        
        MetadataStruct["Metadata [burn-std]"]
        Shape["shape: Shape"]
        Strides["strides: Strides"]
    end
    
    CubeTensor --> Client
    CubeTensor --> Handle
    CubeTensor --> Meta
    CubeTensor --> Device
    CubeTensor --> DType
    CubeTensor --> QParams
    
    Meta --> MetadataStruct
    MetadataStruct --> Shape
    MetadataStruct --> Strides
```

Element traits bridge Burn's `DType` abstraction with CubeCL element types using helper functions such as `dtype_to_storage_type()` [crates/burn-backend/src/cubecl.rs:33-128](). Key tensor management functions include `from_data()` [crates/burn-cubecl/src/ops/base.rs:17-35](), `into_data()` [crates/burn-cubecl/src/ops/base.rs:37-59](), `to_device()` [crates/burn-cubecl/src/ops/base.rs:77-93](), and `empty()` [crates/burn-cubecl/src/ops/base.rs:138-149]().

Sources: [crates/burn-cubecl/src/tensor/base.rs:19-122](), [crates/burn-cubecl/src/ops/base.rs:1-183](), [crates/burn-backend/src/cubecl.rs:30-128]()

---

## Operation Dispatch and Kernel Families

Operation dispatch in `burn-cubecl` maps high-level tensor operations to JIT-compiled kernels annotated with `#[cube]`. 

### Elementwise, Index, and Cast Kernels

- **Elementwise Kernels:** Unary and binary operations (e.g., `kernel_binop` in `crates/burn-cubecl/src/kernel/binary.rs` [crates/burn-cubecl/src/kernel/binary.rs:210-213]() and unary float/int operators) execute elementwise transformations over vectorized inputs using `LinearView` and `LinearViewMut` abstractions.
- **Index Kernels:** Operations like `select`, `gather`, `scatter`, and `select_assign` handle advanced indexing and mutable updates with bounds checking [crates/burn-cubecl/src/kernel/index/select_assign.rs:13-60]().
- **Cast Kernels:** Type conversion operations convert tensor elements between numeric and boolean types across different precision tiers.

Sources: [crates/burn-cubecl/src/kernel/binary.rs:210-213](), [crates/burn-cubecl/src/kernel/index/select_assign.rs:13-60]()

---

## Quantization Support

`burn-cubecl` provides robust support for quantized tensors (`QFloat` dtypes) with block scales and packed layouts. Quantization parameters (`QParams`) are managed alongside tensor handles, and `QTensorOps` implementations handle operations like quantization, dequantization, and quantized linear/matmul routines [crates/burn-cubecl/src/ops/qtensor.rs:1-180]().

Sources: [crates/burn-cubecl/src/ops/qtensor.rs:1-180]()

---

## Child Pages

For more detailed technical coverage, see the following child pages:

- [Matrix Multiplication and Autotuning](#3.3.1) — Matmul kernel implementations, strategy variants (CMMA, MMA, TMA, Double Buffering), and the autotuning system for selecting optimal implementations.
- [Convolution and Pooling Kernels](#3.3.2) — Convolution implementations (direct, im2col/GEMM, implicit GEMM, depthwise, deformable), transposed convolutions, backward data/weight kernels, pooling, interpolation, and grid sample kernels.
- [Reduction Operations and Autotuning](#3.3.3) — Reduction kernels (sum, mean, argmax, cumulative), strategy selection (Unit, Plane, Cube), and autotuning based on tensor characteristics.
- [Attention Mechanisms](#3.3.4) — Attention operation implementations in the CubeCL backend, including Flash Attention optimizations, fallback strategies, and autotuning for attention kernels.

---

# Page: Matrix Multiplication and Autotuning

# Matrix Multiplication and Autotuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/burn-backend-tests/tests/cubecl/collective_skip.rs](crates/burn-backend-tests/tests/cubecl/collective_skip.rs)
- [crates/burn-backend-tests/tests/cubecl/interpolate_nearest.rs](crates/burn-backend-tests/tests/cubecl/interpolate_nearest.rs)
- [crates/burn-backend-tests/tests/cubecl/matmul.rs](crates/burn-backend-tests/tests/cubecl/matmul.rs)
- [crates/burn-backend-tests/tests/cubecl/mod.rs](crates/burn-backend-tests/tests/cubecl/mod.rs)
- [crates/burn-backend-tests/tests/cubecl/scatter_nd.rs](crates/burn-backend-tests/tests/cubecl/scatter_nd.rs)
- [crates/burn-backend-tests/tests/tensor/bool/ops/gather_scatter_nd.rs](crates/burn-backend-tests/tests/tensor/bool/ops/gather_scatter_nd.rs)
- [crates/burn-backend-tests/tests/tensor/bool/ops/mod.rs](crates/burn-backend-tests/tests/tensor/bool/ops/mod.rs)
- [crates/burn-cubecl-fusion/src/engine/codegen/base.rs](crates/burn-cubecl-fusion/src/engine/codegen/base.rs)
- [crates/burn-cubecl-fusion/src/engine/codegen/tensor.rs](crates/burn-cubecl-fusion/src/engine/codegen/tensor.rs)
- [crates/burn-cubecl-fusion/src/engine/codegen/view.rs](crates/burn-cubecl-fusion/src/engine/codegen/view.rs)
- [crates/burn-cubecl-fusion/src/engine/trace/base.rs](crates/burn-cubecl-fusion/src/engine/trace/base.rs)
- [crates/burn-cubecl-fusion/src/optim/matmul/args.rs](crates/burn-cubecl-fusion/src/optim/matmul/args.rs)
- [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs](crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs)
- [crates/burn-cubecl-fusion/src/optim/reduce/optimization.rs](crates/burn-cubecl-fusion/src/optim/reduce/optimization.rs)
- [crates/burn-cubecl-fusion/src/optim/reduce/tune.rs](crates/burn-cubecl-fusion/src/optim/reduce/tune.rs)
- [crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/launch.rs](crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/launch.rs)
- [crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/tune.rs](crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/tune.rs)
- [crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/unit.rs](crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/unit.rs)
- [crates/burn-cubecl/src/element.rs](crates/burn-cubecl/src/element.rs)
- [crates/burn-cubecl/src/kernel/conv/conv_transpose2d/base.rs](crates/burn-cubecl/src/kernel/conv/conv_transpose2d/base.rs)
- [crates/burn-cubecl/src/kernel/conv/conv_transpose2d/tune.rs](crates/burn-cubecl/src/kernel/conv/conv_transpose2d/tune.rs)
- [crates/burn-cubecl/src/kernel/index/gather_nd.rs](crates/burn-cubecl/src/kernel/index/gather_nd.rs)
- [crates/burn-cubecl/src/kernel/index/scatter_nd.rs](crates/burn-cubecl/src/kernel/index/scatter_nd.rs)
- [crates/burn-cubecl/src/kernel/matmul/base.rs](crates/burn-cubecl/src/kernel/matmul/base.rs)
- [crates/burn-cubecl/src/kernel/reduce/base.rs](crates/burn-cubecl/src/kernel/reduce/base.rs)
- [crates/burn-cubecl/src/kernel/reduce/tune.rs](crates/burn-cubecl/src/kernel/reduce/tune.rs)

</details>



This page describes the matrix multiplication kernel implementations and the autotuning system within Burn's CubeCL-based backends (`burn-cubecl` and `burn-cubecl-fusion`). It covers strategy variants built on top of `cubek` tile-DSL routines (such as CMMA, MMA, TMA, and double buffering), tensor transformation policies, quantization handling, and the runtime autotuning system used to select optimal implementations.

Sources: [crates/burn-cubecl/src/kernel/matmul/base.rs:1-67](), [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:1-215]()

## Overview and Execution Flow

Matrix multiplication in the CubeCL backend is implemented through tile-DSL routines provided by the `cubek` library [crates/burn-cubecl/src/kernel/matmul/base.rs:5-8](). The high-level entry point `matmul` manages output allocation, global/tensor-wide scale dequantization, broadcast-rhs folding, and delegates to tile-DSL launcher routines [crates/burn-cubecl/src/kernel/matmul/base.rs:42-67]().

| Component | Role | Source |
|---|---|---|
| `matmul` | High-level entry point for matrix multiplication supporting autotuning or direct heuristic selection. | [crates/burn-cubecl/src/kernel/matmul/base.rs:42-67]() |
| `MatmulStrategy` | Enum defining runtime execution mode (`Autotune` vs `Cube`). | [crates/burn-cubecl/src/kernel/matmul/base.rs:12-29]() |

### Natural Language to Code Entity Mapping: Matmul Dispatch

This diagram bridges natural language space to code entity space for matrix multiplication invocation and dispatch.

```mermaid
graph TD
    User["UserTensorMatmul"] -->|Calls| MatmulFunc["matmul(lhs, rhs, out, strategy, out_dtype) [crates/burn-cubecl/src/kernel/matmul/base.rs:42-48]"]
    MatmulFunc -->|Checks| TransformPolicy["MatmulTransformPolicy [crates/burn-cubecl/src/kernel/matmul/base.rs:58-63]"]
    TransformPolicy -->|Invokes| TileLaunch["tile::launch() [crates/burn-cubecl/src/kernel/matmul/base.rs:65]"]
    TileLaunch -->|Strategy| StrategyEnum["MatmulStrategy [crates/burn-cubecl/src/kernel/matmul/base.rs:12-29]"]
    StrategyEnum -->|Converts| OpStrategy["MatmulOpStrategy [crates/burn-cubecl/src/kernel/matmul/base.rs:31-39]"]
```

Sources: [crates/burn-cubecl/src/kernel/matmul/base.rs:12-67]()

## Matmul Strategies and Tile-DSL Routines

Burn leverages `cubek`'s tile-DSL routines to execute hardware-accelerated matrix multiplication across different GPU architectures.

### Strategy Variants and Hardware Acceleration

The `MatmulStrategy` enum controls whether kernel execution relies on runtime autotuning or standard heuristic selection [crates/burn-cubecl/src/kernel/matmul/base.rs:12-29]().

```rust
pub enum MatmulStrategy {
    #[cfg(feature = "autotune")]
    Autotune,
    Cube,
}
```
* **`Autotune`**: Measures different tile-DSL routines against the problem shape and hardware capability to select the fastest variant [crates/burn-cubecl/src/kernel/matmul/base.rs:13-15]().
* **`Cube`**: Uses `cubek`'s heuristic rules directly without running a calibration benchmarking phase [crates/burn-cubecl/src/kernel/matmul/base.rs:16-17]().

Under the hood, tile routines utilize specialized hardware features when available:
- **CMMA / MMA**: Cooperative Matrix Multiply and Accumulate instructions (such as Tensor Cores on NVIDIA GPUs or equivalent matrix instructions on AMD/other accelerators) executed via `cubek` tile-DSL.
- **TMA**: Tensor Memory Accelerator asynchronous bulk copy mechanisms for moving data between global and shared memory efficiently.
- **Double Buffering**: Overlapping global-to-shared memory loads with compute cycles to hide latency in heavy matrix multiplication loops.

When executing batched matrix multiplications with broadcast RHS shapes (e.g., `[.., b, m, k] @ [.., 1, k, n]`), Burn applies a metadata transformation policy to fold the batch dimensions into a single matrix multiplication (`[.., 1, b*m, k]`), avoiding redundant RHS re-reads [crates/burn-cubecl/src/kernel/matmul/base.rs:51-63]().

Sources: [crates/burn-cubecl/src/kernel/matmul/base.rs:12-39]()

## Fused Matmuls and Autotuning Architecture

Within `burn-cubecl-fusion`, matrix multiplication operations can be fused with subsequent element-wise operations using `MatmulOptimization` [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:18-21]().

### Natural Language to Code Entity Mapping: Fusion Optimization and Autotune

This diagram maps the fusion and autotune execution flow to their concrete code entities in `burn-cubecl-fusion`.

```mermaid
graph TD
    FusionEngine["FusedOperation::run [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:214-220]"] -->|Wraps| OptExec["MatmulOptimization::execute [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:126-130]"]
    OptExec -->|Builds Arg| TunableArg["MatmulOptimizationTuneArg [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:23-28]"]
    TunableArg -->|Checks Stored Tiles| CheckStored["tile::execute [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:141]"]
    CheckStored -->|Fallback| FallbackRun["MatmulOptimizationTuneArg::execute_fallback [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:68-100]"]
    FallbackRun -->|Launches Fallback| Launcher["FuseTraceLauncher [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:94-96]"]
```

Sources: [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:23-28], [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:68-100], [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:126-145], [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:214-220]()

### Key Components of Fused Matmul Optimization

| Component | Description | Source |
|---|---|---|
| `MatmulOptimization` | Represents a fused matmul operation followed by element-wise operations into a single kernel. | [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:18-21]() |
| `MatmulOptimizationTuneArg` | Holds optimization info and fallback execution handlers for the autotuner. | [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:23-28]() |
| `FusedMatmul` | Struct storing left-hand side (`lhs`), right-hand side (`rhs`), output (`out`), and binary operator IR (`op`). | [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:179-191]() |
| `MatmulArg` | Argument enum representing either normal fuse arguments or quantized data, scales, precision, and schemes. | [crates/burn-cubecl-fusion/src/optim/matmul/args.rs:5-15]() |

Sources: [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:18-191](), [crates/burn-cubecl-fusion/src/optim/matmul/args.rs:5-15]()

## Quantization and Data Handling

Quantized inputs are handled seamlessly across both unfused and fused matmul pipelines:
1. **Quantized Matmul Arguments**: In `burn-cubecl-fusion`, `MatmulArg::Quantized` explicitly carries quantization data, scales, precision types, and `QuantScheme` specifications [crates/burn-cubecl-fusion/src/optim/matmul/args.rs:9-14]().
2. **Framework Fallback**: If a storage-tiled or complex quantized operand requires special handling, the execution path falls back to safe execution routines [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:137-145]().

Sources: [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:137-145](), [crates/burn-cubecl-fusion/src/optim/matmul/args.rs:5-15]()

---

# Page: Convolution and Pooling Kernels

# Convolution and Pooling Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/burn-backend-tests/tests/autodiff/adaptive_avgpool3d.rs](crates/burn-backend-tests/tests/autodiff/adaptive_avgpool3d.rs)
- [crates/burn-backend-tests/tests/autodiff/conv2d.rs](crates/burn-backend-tests/tests/autodiff/conv2d.rs)
- [crates/burn-backend-tests/tests/autodiff/nearest_interpolate.rs](crates/burn-backend-tests/tests/autodiff/nearest_interpolate.rs)
- [crates/burn-backend-tests/tests/autodiff_f16.rs](crates/burn-backend-tests/tests/autodiff_f16.rs)
- [crates/burn-backend-tests/tests/cubecl/conv1d.rs](crates/burn-backend-tests/tests/cubecl/conv1d.rs)
- [crates/burn-backend-tests/tests/cubecl/conv2d.rs](crates/burn-backend-tests/tests/cubecl/conv2d.rs)
- [crates/burn-backend-tests/tests/cubecl/slice.rs](crates/burn-backend-tests/tests/cubecl/slice.rs)
- [crates/burn-backend-tests/tests/tensor/float/module/adaptive_avgpool2d.rs](crates/burn-backend-tests/tests/tensor/float/module/adaptive_avgpool2d.rs)
- [crates/burn-backend-tests/tests/tensor/float/module/adaptive_avgpool3d.rs](crates/burn-backend-tests/tests/tensor/float/module/adaptive_avgpool3d.rs)
- [crates/burn-backend-tests/tests/tensor/float/module/bicubic_interpolate.rs](crates/burn-backend-tests/tests/tensor/float/module/bicubic_interpolate.rs)
- [crates/burn-backend-tests/tests/tensor/float/module/bilinear_interpolate.rs](crates/burn-backend-tests/tests/tensor/float/module/bilinear_interpolate.rs)
- [crates/burn-backend-tests/tests/tensor/float/module/nearest_interpolate.rs](crates/burn-backend-tests/tests/tensor/float/module/nearest_interpolate.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/grid_sample.rs](crates/burn-backend-tests/tests/tensor/float/ops/grid_sample.rs)
- [crates/burn-backend-tests/tests/tensor_f16.rs](crates/burn-backend-tests/tests/tensor_f16.rs)
- [crates/burn-backend/src/backend/ops/modules/grid_sample.rs](crates/burn-backend/src/backend/ops/modules/grid_sample.rs)
- [crates/burn-cubecl/src/kernel/conv/backward_data/implicit_gemm/mod.rs](crates/burn-cubecl/src/kernel/conv/backward_data/implicit_gemm/mod.rs)
- [crates/burn-cubecl/src/kernel/conv/backward_data/mod.rs](crates/burn-cubecl/src/kernel/conv/backward_data/mod.rs)
- [crates/burn-cubecl/src/kernel/conv/backward_data/stride_phases.rs](crates/burn-cubecl/src/kernel/conv/backward_data/stride_phases.rs)
- [crates/burn-cubecl/src/kernel/conv/backward_data/tune.rs](crates/burn-cubecl/src/kernel/conv/backward_data/tune.rs)
- [crates/burn-cubecl/src/kernel/conv/backward_weight/depthwise.rs](crates/burn-cubecl/src/kernel/conv/backward_weight/depthwise.rs)
- [crates/burn-cubecl/src/kernel/conv/backward_weight/fallback.rs](crates/burn-cubecl/src/kernel/conv/backward_weight/fallback.rs)
- [crates/burn-cubecl/src/kernel/conv/backward_weight/mod.rs](crates/burn-cubecl/src/kernel/conv/backward_weight/mod.rs)
- [crates/burn-cubecl/src/kernel/conv/backward_weight/split_implicit.rs](crates/burn-cubecl/src/kernel/conv/backward_weight/split_implicit.rs)
- [crates/burn-cubecl/src/kernel/conv/backward_weight/tune.rs](crates/burn-cubecl/src/kernel/conv/backward_weight/tune.rs)
- [crates/burn-cubecl/src/kernel/conv/conv_transpose2d/col2im.rs](crates/burn-cubecl/src/kernel/conv/conv_transpose2d/col2im.rs)
- [crates/burn-cubecl/src/kernel/conv/conv_transpose2d/transpose_direct.rs](crates/burn-cubecl/src/kernel/conv/conv_transpose2d/transpose_direct.rs)
- [crates/burn-cubecl/src/kernel/conv/deform_conv2d.rs](crates/burn-cubecl/src/kernel/conv/deform_conv2d.rs)
- [crates/burn-cubecl/src/kernel/conv/deform_conv_transpose2d.rs](crates/burn-cubecl/src/kernel/conv/deform_conv_transpose2d.rs)
- [crates/burn-cubecl/src/kernel/conv/direct.rs](crates/burn-cubecl/src/kernel/conv/direct.rs)
- [crates/burn-cubecl/src/kernel/conv/forward/depthwise.rs](crates/burn-cubecl/src/kernel/conv/forward/depthwise.rs)
- [crates/burn-cubecl/src/kernel/conv/forward/tune.rs](crates/burn-cubecl/src/kernel/conv/forward/tune.rs)
- [crates/burn-cubecl/src/kernel/conv/im2col.rs](crates/burn-cubecl/src/kernel/conv/im2col.rs)
- [crates/burn-cubecl/src/kernel/conv/mod.rs](crates/burn-cubecl/src/kernel/conv/mod.rs)
- [crates/burn-cubecl/src/kernel/conv/unit.rs](crates/burn-cubecl/src/kernel/conv/unit.rs)
- [crates/burn-cubecl/src/kernel/ctc.rs](crates/burn-cubecl/src/kernel/ctc.rs)
- [crates/burn-cubecl/src/kernel/grid_sample/base.rs](crates/burn-cubecl/src/kernel/grid_sample/base.rs)
- [crates/burn-cubecl/src/kernel/grid_sample/bilinear.rs](crates/burn-cubecl/src/kernel/grid_sample/bilinear.rs)
- [crates/burn-cubecl/src/kernel/grid_sample/mod.rs](crates/burn-cubecl/src/kernel/grid_sample/mod.rs)
- [crates/burn-cubecl/src/kernel/index/repeat_dim.rs](crates/burn-cubecl/src/kernel/index/repeat_dim.rs)
- [crates/burn-cubecl/src/kernel/index/slice.rs](crates/burn-cubecl/src/kernel/index/slice.rs)
- [crates/burn-cubecl/src/kernel/interpolate/base.rs](crates/burn-cubecl/src/kernel/interpolate/base.rs)
- [crates/burn-cubecl/src/kernel/interpolate/tune.rs](crates/burn-cubecl/src/kernel/interpolate/tune.rs)
- [crates/burn-cubecl/src/kernel/pool/avg_pool3d.rs](crates/burn-cubecl/src/kernel/pool/avg_pool3d.rs)
- [crates/burn-cubecl/src/kernel/pool/base.rs](crates/burn-cubecl/src/kernel/pool/base.rs)
- [crates/burn-cubecl/src/kernel/pool/max_pool3d.rs](crates/burn-cubecl/src/kernel/pool/max_pool3d.rs)
- [crates/burn-flex/src/ops/grid_sample.rs](crates/burn-flex/src/ops/grid_sample.rs)
- [crates/burn-flex/src/ops/mod.rs](crates/burn-flex/src/ops/mod.rs)
- [crates/burn-nn/src/modules/interpolate/interpolate1d.rs](crates/burn-nn/src/modules/interpolate/interpolate1d.rs)
- [crates/burn-nn/src/modules/interpolate/interpolate2d.rs](crates/burn-nn/src/modules/interpolate/interpolate2d.rs)
- [examples/custom-cubecl-kernel/src/kernel.rs](examples/custom-cubecl-kernel/src/kernel.rs)

</details>



## Purpose and Scope

This document details the implementation of convolution, transposed convolution, backward gradient data/weight kernels, pooling, interpolation, and grid sample operations within the `burn-cubecl` backend. These kernels provide optimized, GPU-accelerated execution paths for convolutional neural networks and spatial transformations, leveraging multiple algorithmic strategies such as direct evaluation, `im2col`/GEMM reduction, implicit GEMM, deformable extensions, and dynamic autotuning.

Sources:  
[crates/burn-cubecl/src/kernel/conv/direct.rs:16-78](),  
[crates/burn-cubecl/src/kernel/interpolate/base.rs:48-132](),  
[crates/burn-cubecl/src/kernel/conv/deform_conv_transpose2d.rs:40-122]()

---

## Convolution Strategy Overview

The CubeCL backend selects convolution strategies dynamically based on convolution parameters such as kernel size, stride, dilation, padding, group count, and hardware characteristics. 

Diagram: Convolution Dispatch Routing
```mermaid
graph TD
    subgraph "Execution Dispatch"
        module_conv2d["module::conv2d"]
        conv_im2col_1x1["conv_im2col_1x1"]
        conv_direct["conv_direct"]
        deform_conv2d_backward["deform_conv2d_backward"]
        conv_transpose2d_direct["conv_transpose2d_direct"]
        wgrad_autotune["wgrad_autotune"]
        dgrad_autotune["dgrad_autotune"]
    end

    subgraph "Autotune & Fallback Targets"
        wgrad_fallback["conv_weight_backward_fallback"]
        wgrad_im2col["wgrad_im2col"]
        wgrad_gemm["wgrad_gemm_simple_sync"]
        dgrad_fallback["conv_data_backward_fallback"]
        dgrad_im2col["dgrad_im2col"]
        dgrad_gemm["dgrad_gemm_simple_sync"]
    end

    module_conv2d --> conv_im2col_1x1
    module_conv2d --> conv_direct
    module_conv2d --> deform_conv2d_backward
    module_conv2d --> conv_transpose2d_direct
    module_conv2d --> wgrad_autotune
    module_conv2d --> dgrad_autotune

    wgrad_autotune --> wgrad_fallback
    wgrad_autotune --> wgrad_im2col
    wgrad_autotune --> wgrad_gemm

    dgrad_autotune --> dgrad_fallback
    dgrad_autotune --> dgrad_im2col
    dgrad_autotune --> dgrad_gemm

    style module_conv2d fill:none,stroke:#333,stroke-width:1px
    style conv_direct fill:none,stroke:#333,stroke-width:1px
```
Sources:  
[crates/burn-cubecl/src/kernel/conv/im2col.rs:70-119](),  
[crates/burn-cubecl/src/kernel/conv/direct.rs:16-78](),  
[crates/burn-cubecl/src/kernel/conv/deform_conv_transpose2d.rs:40-122](),  
[crates/burn-cubecl/src/kernel/conv/conv_transpose2d/transpose_direct.rs:74-87](),  
[crates/burn-cubecl/src/kernel/conv/backward_weight/tune.rs:21-105](),  
[crates/burn-cubecl/src/kernel/conv/backward_data/tune.rs:25-178]()

---

## Direct Convolution Implementation

The function `conv_direct` implements the straightforward convolution algorithm using explicit loops over kernel spatial dimensions and channel groups [crates/burn-cubecl/src/kernel/conv/direct.rs:16-21](). This method is used when stride, dilation, or padding patterns do not align with GEMM-based mappings.

- Input and weight tensors are checked for contiguity and aligned via `into_contiguous_aligned` [crates/burn-cubecl/src/kernel/conv/direct.rs:27-32]().
- Output dimensions are determined using `calculate_conv_output_sizes` [crates/burn-cubecl/src/kernel/conv/direct.rs:39-45]().
- Execution is dispatched via `launch_direct` [crates/burn-cubecl/src/kernel/conv/direct.rs:75]().

Sources:  
[crates/burn-cubecl/src/kernel/conv/direct.rs:16-78]()

---

## Matrix Multiplication and GEMM-based Convolutions

Many spatial convolutions reduce to general matrix multiplication (GEMM) to saturate GPU compute units.

- **1x1 Convolutions**: Implemented in `conv_im2col_1x1`, reshaping NHWC inputs `[N, H, W, C_in]` into 2D matrices `[M, K]` where `M = N*H*W` and `K = C_in`, and mapping weights to `[K, N_out]` [crates/burn-cubecl/src/kernel/conv/im2col.rs:70-115]().
- **General `im2col`**: For larger kernels, `conv_im2col` materializes an `im2col` matrix, then performs a GEMM [crates/burn-cubecl/src/kernel/conv/im2col.rs:129-175](). This approach is limited by `MAX_WORKSPACE_BYTES` to prevent excessive memory usage [crates/burn-cubecl/src/kernel/conv/im2col.rs:177-191]().
- **Weight Gradient Autotuning (`wgrad_autotune`)**: Benchmarks multiple backward weight implementations, including fallback convolutions, im2col variants (`wgrad_im2col`, `wgrad_im2col_1x1`, `wgrad_im2col_1x1_split`), implicit GEMM variants (`wgrad_split_implicit`, `wgrad_gemm_simple_sync`, `wgrad_gemm_simple_async`), and unit strategies (`wgrad_unit`) [crates/burn-cubecl/src/kernel/conv/backward_weight/tune.rs:21-175]().
- **Data Gradient Autotuning (`dgrad_autotune`)**: Similar to weight gradients, this function selects the optimal strategy for data gradients, including fallback, `im2col` variants (`dgrad_im2col`, `dgrad_im2col_1x1`), implicit GEMM (`dgrad_gemm_simple_sync`, `dgrad_gemm_simple_async`), and unit strategies (`dgrad_unit`, `dgrad_stride_phases`) [crates/burn-cubecl/src/kernel/conv/backward_data/tune.rs:25-178]().

Sources:  
[crates/burn-cubecl/src/kernel/conv/im2col.rs:70-191](),  
[crates/burn-cubecl/src/kernel/conv/backward_weight/tune.rs:21-175](),  
[crates/burn-cubecl/src/kernel/conv/backward_data/tune.rs:25-178]()

---

## Transposed Convolution

Transposed convolution kernels serve as the backward operator for convolutions, used in decoders and upsampling layers.

### Direct Transposed Convolution
- `conv_transpose2d_direct` executes transposed convolution over NHWC tensors after metadata permutations [crates/burn-cubecl/src/kernel/conv/conv_transpose2d/transpose_direct.rs:74-87]().
- Threads map to output coordinates via `decompose_linear`, calculating contributing input ranges via `contributing_range` [crates/burn-cubecl/src/kernel/conv/conv_transpose2d/transpose_direct.rs:44-61]().
- The core kernel `conv_transpose2d_direct_nhwc_kernel` performs the computation, handling batch, spatial, and channel dimensions [crates/burn-cubecl/src/kernel/conv/conv_transpose2d/transpose_direct.rs:105-177]().

### Col2Im Strategy
- Implemented in `conv_transpose2d_col2im`, combining matrix multiplication with a `col2im` scatter kernel to reconstruct output feature maps [crates/burn-cubecl/src/kernel/conv/conv_transpose2d/col2im.rs:30-172]().
- The `col2im` function handles the scattering of columns back into the image, potentially with bias addition [crates/burn-cubecl/src/kernel/conv/conv_transpose2d/col2im.rs:177-209]().

Sources:  
[crates/burn-cubecl/src/kernel/conv/conv_transpose2d/transpose_direct.rs:27-186](),  
[crates/burn-cubecl/src/kernel/conv/conv_transpose2d/col2im.rs:30-209]()

---

## Depthwise Convolution

Depthwise convolutions are a special case of grouped convolutions where the number of groups equals the number of input channels. Each input channel is convolved with its own filter.

- `conv_depthwise` handles 2D depthwise convolutions [crates/burn-cubecl/src/kernel/conv/forward/depthwise.rs]().
- It checks for constraints and conditions, falling back to `conv_direct` for unsupported configurations or large filters [crates/burn-cubecl/src/kernel/conv/forward/depthwise.rs]().
- The `launch_depthwise` function from `cubek` is used for the actual computation, taking a `DepthwiseStrategy` to optimize tiling [crates/burn-cubecl/src/kernel/conv/forward/depthwise.rs]().

Sources:  
[crates/burn-cubecl/src/kernel/conv/forward/depthwise.rs]()

---

## Deformable Convolution

Deformable convolutions dynamically calculate sampling locations using learned offset and mask tensors.

- The backward pass is orchestrated by `deform_conv2d_backward` [crates/burn-cubecl/src/kernel/conv/deform_conv_transpose2d.rs:40-122]().
- Weight gradients are computed via `compute_weight_grad` using `deform_im2col` and `matmul` [crates/burn-cubecl/src/kernel/conv/deform_conv_transpose2d.rs:124-158]().
- Input, offset, and mask gradients are computed via `backward_gradient_inputs` [crates/burn-cubecl/src/kernel/conv/deform_conv_transpose2d.rs:162-210]().

Sources:  
[crates/burn-cubecl/src/kernel/conv/deform_conv_transpose2d.rs:40-210]()

---

## Pooling Kernels

Pooling operations such as max pooling and average pooling reduce spatial dimensions by aggregating neighborhood values.

- Implemented in `crates/burn-cubecl/src/kernel/pool/base.rs`, functions like `max_pool2d`, `max_pool2d_with_indices`, and `avg_pool2d` permute input tensors to NHWC layout, align memory via `into_contiguous_aligned`, and invoke underlying `cubek` pool primitives [crates/burn-cubecl/src/kernel/pool/base.rs:18-226]().
- Backward passes (`max_pool2d_with_indices_backward`, `avg_pool2d_backward`) propagate gradients back through recorded indices or spatial windows [crates/burn-cubecl/src/kernel/pool/base.rs:133-177]().
- 3D pooling operations are also supported, such as `max_pool3d` and `avg_pool3d` [crates/burn-cubecl/src/kernel/pool/max_pool3d.rs](), [crates/burn-cubecl/src/kernel/pool/avg_pool3d.rs]().

Sources:  
[crates/burn-cubecl/src/kernel/pool/base.rs:1-446]()

---

## Interpolation Kernels

Interpolation handles spatial resizing using modes such as nearest neighbor, bilinear, bicubic, and Lanczos3 [crates/burn-cubecl/src/kernel/interpolate/base.rs:47-142]().

- `interpolate` dispatches between fixed strategies and runtime autotuning (`interpolate_autotune`) [crates/burn-cubecl/src/kernel/interpolate/base.rs:48-61]().
- Execution permutes input to NHWC, allocates tensors, invokes `cubek_interpolate`, and permutes back to NCHW [crates/burn-cubecl/src/kernel/interpolate/base.rs:65-94]().
- Backward passes support nearest and bilinear modes via `interpolate_backward` [crates/burn-cubecl/src/kernel/interpolate/base.rs:99-132]().

Diagram: Interpolation Execution Flow (Code Entity Bridge)
```mermaid
graph TD
    subgraph "Public API Entry"
        interpolate["interpolate_fn"]
    end

    subgraph "Strategy Router"
        InterpolateStrategy["InterpolateStrategy::Specific"]
        execute_interpolate["execute_interpolate"]
        interpolate_autotune["interpolate_autotune"]
    end

    subgraph "Low-Level Operations"
        permute_nchw_to_nhwc["permute_nchw_to_nhwc"]
        into_contiguous["into_contiguous"]
        cubek_interpolate["cubek_interpolate"]
        permute_nhwc_to_nchw["permute_nhwc_to_nchw"]
    end

    interpolate --> InterpolateStrategy
    InterpolateStrategy -->|Specific| execute_interpolate
    InterpolateStrategy -->|Autotune| interpolate_autotune

    execute_interpolate --> permute_nchw_to_nhwc
    permute_nchw_to_nhwc --> into_contiguous
    into_contiguous --> cubek_interpolate
    cubek_interpolate --> permute_nhwc_to_nchw

    style interpolate fill:none,stroke:#333,stroke-width:1px
    style execute_interpolate fill:none,stroke:#333,stroke-width:1px
```
Sources:  
[crates/burn-cubecl/src/kernel/interpolate/base.rs:48-132](),  
[crates/burn-cubecl/src/kernel/interpolate/tune.rs:47-70]()

---

## Grid Sample Kernels

Grid sampling is a spatial transformer operation that samples input features at locations specified by a grid.

- The `grid_sample` function in `crates/burn-cubecl/src/kernel/grid_sample/base.rs` orchestrates the operation.
- It supports bilinear interpolation for sampling [crates/burn-cubecl/src/kernel/grid_sample/bilinear.rs]().
- The implementation handles different padding modes and alignment options.

Sources:  
[crates/burn-cubecl/src/kernel/grid_sample/base.rs](),  
[crates/burn-cubecl/src/kernel/grid_sample/bilinear.rs]()

---

# Page: Reduction Operations and Autotuning

# Reduction Operations and Autotuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/burn-backend-tests/tests/fusion/reduce_broadcasted.rs](crates/burn-backend-tests/tests/fusion/reduce_broadcasted.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/aggregation.rs](crates/burn-backend-tests/tests/tensor/float/ops/aggregation.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/arg.rs](crates/burn-backend-tests/tests/tensor/float/ops/arg.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/cumulative.rs](crates/burn-backend-tests/tests/tensor/float/ops/cumulative.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/maxmin.rs](crates/burn-backend-tests/tests/tensor/float/ops/maxmin.rs)
- [crates/burn-backend-tests/tests/tensor/int/ops/cumulative.rs](crates/burn-backend-tests/tests/tensor/int/ops/cumulative.rs)
- [crates/burn-cubecl-fusion/src/engine/codegen/base.rs](crates/burn-cubecl-fusion/src/engine/codegen/base.rs)
- [crates/burn-cubecl-fusion/src/engine/codegen/tensor.rs](crates/burn-cubecl-fusion/src/engine/codegen/tensor.rs)
- [crates/burn-cubecl-fusion/src/engine/codegen/view.rs](crates/burn-cubecl-fusion/src/engine/codegen/view.rs)
- [crates/burn-cubecl-fusion/src/engine/trace/base.rs](crates/burn-cubecl-fusion/src/engine/trace/base.rs)
- [crates/burn-cubecl-fusion/src/optim/matmul/args.rs](crates/burn-cubecl-fusion/src/optim/matmul/args.rs)
- [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs](crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs)
- [crates/burn-cubecl-fusion/src/optim/reduce/optimization.rs](crates/burn-cubecl-fusion/src/optim/reduce/optimization.rs)
- [crates/burn-cubecl-fusion/src/optim/reduce/tune.rs](crates/burn-cubecl-fusion/src/optim/reduce/tune.rs)
- [crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/launch.rs](crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/launch.rs)
- [crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/optimization.rs](crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/optimization.rs)
- [crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/tune.rs](crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/tune.rs)
- [crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/unit.rs](crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/unit.rs)
- [crates/burn-cubecl/src/element.rs](crates/burn-cubecl/src/element.rs)
- [crates/burn-cubecl/src/kernel/conv/conv_transpose2d/base.rs](crates/burn-cubecl/src/kernel/conv/conv_transpose2d/base.rs)
- [crates/burn-cubecl/src/kernel/conv/conv_transpose2d/tune.rs](crates/burn-cubecl/src/kernel/conv/conv_transpose2d/tune.rs)
- [crates/burn-cubecl/src/kernel/matmul/base.rs](crates/burn-cubecl/src/kernel/matmul/base.rs)
- [crates/burn-cubecl/src/kernel/reduce/base.rs](crates/burn-cubecl/src/kernel/reduce/base.rs)
- [crates/burn-cubecl/src/kernel/reduce/tune.rs](crates/burn-cubecl/src/kernel/reduce/tune.rs)
- [crates/burn-flex/src/ops/matmul.rs](crates/burn-flex/src/ops/matmul.rs)
- [crates/burn-flex/src/ops/reduce.rs](crates/burn-flex/src/ops/reduce.rs)

</details>



## Purpose and Scope

This page details the implementation of reduction operations and the autotuning system used in the CubeCL backend of Burn. Reduction operations reduce tensor dimensions by aggregating values (sum, mean, argmax, cumulative, etc.) along specified axes. The CubeCL backend supports multiple reduction kernel strategies—including `Unit`, `Plane`, and `Cube`—to optimize performance depending on tensor characteristics. These strategies are selected automatically at runtime by an autotuner, which analyzes tensor metadata and hardware features to choose the best kernel.

The page covers both raw reduction kernels and fused reduction operations (integration with elementwise and broadcasted kernels), as well as the autotuning infrastructure underpinning strategy selection. For details on matrix multiplication autotuning in CubeCL, refer to [3.3.1 Matrix Multiplication and Autotuning](). For fused kernel design, see [3.4 Kernel Fusion System]().

Sources: [crates/burn-cubecl/src/kernel/reduce/base.rs:1-80](), [crates/burn-cubecl/src/kernel/reduce/tune.rs:10-181](), [crates/burn-cubecl-fusion/src/optim/reduce/optimization.rs:43-191]()

---

## Reduction Operations and Kernel Implementation

Reduction collapses one or more dimensions of a tensor by applying aggregation functions such as sum, mean, min, max, argmax, and cumulative scan operations. CubeCL implements these through specialized GPU kernels designed for different workloads and tensor memory layouts.

### Core Reduction API

The main entry points for reduction are defined in `crates/burn-cubecl/src/kernel/reduce/base.rs`:

| Function | Code Range | Description |
|---|---|---|
| `reduce` | [crates/burn-cubecl/src/kernel/reduce/base.rs:170-173]() | Reduces input tensor along specified axis using given strategy and operation |
| `sum` | [crates/burn-cubecl/src/kernel/reduce/base.rs:112-142]() | Specialized reduction to sum all elements of a tensor |
| `sum_fallback` | [crates/burn-cubecl/src/kernel/reduce/base.rs:93-104]() | Sum with fallback strategy if atomic add unsupported |

These functions internally dispatch to Cubek's reduce routines or shared summation kernels. The `sum` operation offers an optimized "one-shot" kernel using atomic add on hardware that supports it via `supports_atomic_add()` [crates/burn-cubecl/src/kernel/reduce/base.rs:85-90](); otherwise, it falls back to multi-step chained kernels [crates/burn-cubecl/src/kernel/reduce/base.rs:136-138]().

#### Diagram: Sum and Reduce Dispatch Flow

```mermaid
graph TB
    UserCode["UserCode"]
    SumFallback["sum_fallback()"]
    Sum["sum()"]
    ReduceAll["reduce()"]
    SharedSum["shared_sum()"]
    ReduceVirtual["reduce_kernel_virtual()"]

    UserCode -->|"sum"| SumFallback
    SumFallback --> Sum
    UserCode -->|"reduce"| ReduceAll

    Sum -->|"OneShot"| SharedSum
    Sum -->|"Chained"| ReduceAll
    ReduceAll --> ReduceVirtual
```
Sources: [crates/burn-cubecl/src/kernel/reduce/base.rs:85-142](), [crates/burn-cubecl/src/kernel/reduce/base.rs:170-173]()

---

### Reduction Operation Types and Identity Values

Reductions rely on an identity value to handle empty input ranges via `empty_reduce_identity()` [crates/burn-cubecl/src/kernel/reduce/base.rs:40-53]():

| Operation | Identity Value / Behavior | Notes |
|---|---|---|
| `Sum`, `Any` | `0.0` | Additive identity |
| `Prod`, `All` | `1.0` | Multiplicative identity |
| `Mean` | `NaN` (for floats), `None` for integers | No mathematically valid identity |
| `Max`, `Min`, `ArgMax`, `ArgMin`, `TopK` | `None` (no identity) | Empty reduction is invalid |

Zero-length axes are handled by `reduce_empty_axis()` [crates/burn-cubecl/src/kernel/reduce/base.rs:64-82](), which explicitly fills the output with the reduction identity or returns an error (`ReduceError::ReduceAxisTooSmall`) if no identity exists.

Sources: [crates/burn-cubecl/src/kernel/reduce/base.rs:38-82]()

---

### Cumulative Operations (`cumsum`, `cumprod`, `cummin`, `cummax`)

In addition to dimensional aggregations, Burn supports prefix-scan operations along dimensions:
- `cumsum` and `cumprod`: Compute cumulative sums and products [crates/burn-backend-tests/tests/tensor/float/ops/cumulative.rs:7-110]().
- `cummin` and `cummax`: Compute cumulative minimums and maximums, including proper NaN propagation semantics [crates/burn-backend-tests/tests/tensor/float/ops/cumulative.rs:113-241]().

Sources: [crates/burn-backend-tests/tests/tensor/float/ops/cumulative.rs:7-241]()

---

## Execution Strategies (`Unit`, `Plane`, `Cube`)

CubeCL provides three principal kernel strategies to implement reductions, selected based on workload size, vectorization possibilities, and hardware:

| Strategy | Description | Optimized For |
|---|---|---|
| `Unit` | One-dimensional reduction units processing entire vectors | Large vector counts (many elements) |
| `Plane` | Plane-level partial reductions independently combined | Balanced workloads |
| `Cube` | Multi-dimensional cube reductions with hierarchical steps | Small vector counts (few elements) |

These strategies correspond to the `RoutineStrategy` enum variants used by the cubek kernel launcher [crates/burn-cubecl/src/kernel/reduce/tune.rs:20-25]().

Sources: [crates/burn-cubecl/src/kernel/reduce/tune.rs:20-25]()

---

## Autotuning System Architecture

The CubeCL backend uses an autotuning mechanism to select the most efficient kernel strategy for reduction operations at runtime. This mechanism benchmarks multiple candidates and caches the best one keyed by tensor shapes, dtypes, and other metadata.

### Core Autotuning Components

| Component | Role | Code Entities |
|---|---|---|
| `LocalTuner` | Thread-local cache and executor of tuning benchmarks | `cubecl::tune::LocalTuner` [crates/burn-cubecl/src/kernel/reduce/tune.rs:84-85]() |
| Autotune Key Types | Encode key characteristics to identify unique tuning cases | `ReduceDimAutotuneKey` [crates/burn-cubecl/src/kernel/reduce/tune.rs:35-40](), `SumAutotuneKey` [crates/burn-cubecl/src/kernel/reduce/base.rs:26-32]() |
| Tunable Sets | Collections of candidate kernel strategies | `with_routine_tunables` [crates/burn-cubecl/src/kernel/reduce/tune.rs:159-167]() |
| Strategies | Different kernel routines with metadata-based priorities | `RoutineStrategy` variants (`Unit`, `Plane`, `Cube`) [crates/burn-cubecl/src/kernel/reduce/tune.rs:20-25]() |

Sources: [crates/burn-cubecl/src/kernel/reduce/base.rs:26-32](), [crates/burn-cubecl/src/kernel/reduce/tune.rs:18-40](), [crates/burn-cubecl/src/kernel/reduce/tune.rs:159-167]()

---

### Autotuning Tuner Setup and Strategy Priorities

The `with_routine_tunables()` function builds a `TunableSet` containing candidates for each routine and vectorization mode [crates/burn-cubecl/src/kernel/reduce/tune.rs:159-167]().

#### Diagram: Autotuning Strategy Routing and Selection Flow

```mermaid
graph TD
    autotune_reduce_dims_plan["autotune_reduce_dims_plan()"] --> ReduceDimAutotuneKey["ReduceDimAutotuneKey"]
    ReduceDimAutotuneKey --> with_routine_tunables["with_routine_tunables()"]
    with_routine_tunables --> Unit["RoutineStrategy::Unit"]
    with_routine_tunables --> Plane["RoutineStrategy::Plane"]
    with_routine_tunables --> Cube["RoutineStrategy::Cube"]
    Unit --> LocalTunerExecute["LocalTuner::execute()"]
    Plane --> LocalTunerExecute
    Cube --> LocalTunerExecute
```
Sources: [crates/burn-cubecl/src/kernel/reduce/tune.rs:77-99](), [crates/burn-cubecl/src/kernel/reduce/tune.rs:159-181]()

---

## Reduction in Fused Kernels (`burn-cubecl-fusion`)

Reduction operations can be fused with adjacent elementwise or broadcasted operations to minimize global memory roundtrips.

### Fused Reduction Structures

- `ReduceOptimization`: Manages fused reduction state and execution flow [crates/burn-cubecl-fusion/src/optim/reduce/optimization.rs:45-47]().
- `FusedReduce`: Encodes reduction IR metadata, including input/output arguments, accumulator type, axis, and `ReduceInstruction` (`Sum`, `Mean`, `ArgMax`, etc.) [crates/burn-cubecl-fusion/src/optim/reduce/optimization.rs:160-170]().
- `FusedReduceAutotuneKey`: Extends `ReduceAutotuneKey` with fusion block statistics (`fuse_num_reads`, `fuse_num_writes`, `fuse_num_ops`) to ensure correct kernel caching [crates/burn-cubecl-fusion/src/optim/reduce/tune.rs:24-32]().
- `FusedReduceBroadcastedLaunch`: Handles specialized broadcasted reductions within fusion traces [crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/launch.rs:40-45]().

#### Diagram: Fused Reduction Optimization Flow

```mermaid
graph TD
    ReduceOptimizationExecute["ReduceOptimization::execute()"] --> ReduceOptimizationTuneArg["ReduceOptimizationTuneArg"]
    ReduceOptimizationTuneArg --> fused_reduce_autotune["fused_reduce_autotune()"]
    fused_reduce_autotune --> FusedReduceLaunch["FusedReduceLaunch"]
    FusedReduceLaunch -->|Success| Complete["Execution Finished"]
    FusedReduceLaunch -->|Error| execute_fallback["ReduceOptimizationTuneArg::execute_fallback()"]
    execute_fallback --> Complete
```
Sources: [crates/burn-cubecl-fusion/src/optim/reduce/optimization.rs:45-47](), [crates/burn-cubecl-fusion/src/optim/reduce/optimization.rs:160-170](), [crates/burn-cubecl-fusion/src/optim/reduce/tune.rs:24-32](), [crates/burn-cubecl-fusion/src/optim/reduce/tune.rs:38-120](), [crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/launch.rs:40-45]()

---

# Page: Attention Mechanisms

# Attention Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/burn-autodiff/src/ops/module.rs](crates/burn-autodiff/src/ops/module.rs)
- [crates/burn-backend-tests/tests/tensor/float/module/attention.rs](crates/burn-backend-tests/tests/tensor/float/module/attention.rs)
- [crates/burn-backend/src/backend/ops/modules/attention.rs](crates/burn-backend/src/backend/ops/modules/attention.rs)
- [crates/burn-backend/src/backend/ops/modules/base.rs](crates/burn-backend/src/backend/ops/modules/base.rs)
- [crates/burn-cubecl-fusion/src/optim/matmul/tile/mod.rs](crates/burn-cubecl-fusion/src/optim/matmul/tile/mod.rs)
- [crates/burn-cubecl-fusion/src/optim/matmul/tile/operand.rs](crates/burn-cubecl-fusion/src/optim/matmul/tile/operand.rs)
- [crates/burn-cubecl-fusion/src/optim/matmul/tile/sink.rs](crates/burn-cubecl-fusion/src/optim/matmul/tile/sink.rs)
- [crates/burn-cubecl-fusion/src/tune.rs](crates/burn-cubecl-fusion/src/tune.rs)
- [crates/burn-cubecl/src/kernel/attention/backward.rs](crates/burn-cubecl/src/kernel/attention/backward.rs)
- [crates/burn-cubecl/src/kernel/attention/base.rs](crates/burn-cubecl/src/kernel/attention/base.rs)
- [crates/burn-cubecl/src/kernel/attention/tile.rs](crates/burn-cubecl/src/kernel/attention/tile.rs)
- [crates/burn-cubecl/src/kernel/matmul/tile.rs](crates/burn-cubecl/src/kernel/matmul/tile.rs)
- [crates/burn-cubecl/src/ops/module.rs](crates/burn-cubecl/src/ops/module.rs)
- [crates/burn-dispatch/src/ops/module.rs](crates/burn-dispatch/src/ops/module.rs)
- [crates/burn-flex/src/ops/attention.rs](crates/burn-flex/src/ops/attention.rs)
- [crates/burn-fusion/src/ops/module.rs](crates/burn-fusion/src/ops/module.rs)
- [crates/burn-fusion/src/stream/context.rs](crates/burn-fusion/src/stream/context.rs)
- [crates/burn-ir/src/builder.rs](crates/burn-ir/src/builder.rs)
- [crates/burn-ir/src/operation.rs](crates/burn-ir/src/operation.rs)
- [crates/burn-router/src/ops/module.rs](crates/burn-router/src/ops/module.rs)
- [crates/burn-std/src/ops.rs](crates/burn-std/src/ops.rs)
- [crates/burn-tensor/src/tensor/module.rs](crates/burn-tensor/src/tensor/module.rs)

</details>



This page details the implementation of attention operations within the Burn framework, focusing on CubeCL backend GPU optimization strategies, CPU/backend fallbacks, and the autotuning subsystem that dynamically selects optimal GPU kernels based on tensor shapes and hardware capabilities.

Attention mechanisms compute scaled dot-product attention:
\[
\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^T}{\sqrt{d}}\right) V,
\]
where \(Q\), \(K\), and \(V\) are the query, key, and value tensors, and \(d\) is the head dimension.

---

## Overview and Purpose

Burn provides a robust multi-head attention operation suite supporting:
- Custom scaling factors to modulate dot products.
- Soft capping of attention scores (useful in modern architectures like Gemma-2).
- Causal masking for autoregressive models.
- Optional additive attention biases (e.g., ALiBi, relative position biases).
- Boolean tensor masking.
- GPU execution via the CubeCL backend using Flash Attention optimized strategies via the `cubek` library crate.
- Universal fallback implementations across all backends.
- Runtime autotuning to dynamically choose the best performing execution kernel.

Sources:  
[crates/burn-cubecl/src/kernel/attention/base.rs:1-50](),  
[crates/burn-cubecl/Cargo.toml:90-104]()

---

## User-Facing API and Configuration

### Attention Function & Expected Shapes

The user-facing attention API handles multi-head attention inputs and options:

| Tensor | Shape | Description |
| :--- | :--- | :--- |
| Query | `[batch_size, num_heads, seq_q, head_dim]` | Query tensor |
| Key | `[batch_size, num_heads, seq_kv, head_dim]` | Key tensor |
| Value | `[batch_size, num_heads, seq_kv, val_dim]` | Value tensor |
| Mask (optional) | `[batch_size, num_heads, seq_q, seq_kv]` | Boolean mask (`true` blocks attention) |
| Attention Bias (optional) | `[batch_size, num_heads, seq_q, seq_kv]` | Additive bias added before softmax |
| Output | `[batch_size, num_heads, seq_q, val_dim]` | Attended output tensor |

Sources:  
[crates/burn-backend-tests/tests/tensor/float/module/attention.rs:14-60]()

### AttentionModuleOptions Configuration

```mermaid
graph TB
    UserCode["User Application Code"]
    UserOptions["Attention Configuration Options"]
    ModuleOp["burn_tensor::module::attention"]
    OptsType["burn_backend::ops::AttentionModuleOptions"]
    ModOpsImpl["attention_fallback"]

    UserCode -->|"creates"| UserOptions
    UserCode -->|"invokes"| ModuleOp
    UserOptions -->|"maps to"| OptsType
    ModuleOp -->|"dispatches to"| ModOpsImpl

    OptsType -->|"scale: Option<f64>"| ScaleField["Custom scale factor<br/>(default: 1/sqrt(head_dim))"]
    OptsType -->|"softcap: Option<f64>"| SoftcapField["Soft capping<br/>(softcap * tanh(scores/softcap))"]
    OptsType -->|"is_causal: bool"| CausalField["Causal masking<br/>(autoregressive)"]
    OptsType -->|"causal_alignment: CausalAlignment"| CausalAlignmentField["Causal alignment<br/>(e.g., Left, Right)"]
    OptsType -->|"sliding_window: Option<usize>"| SlidingWindowField["Sliding window attention"]
```
*Figure 1: Natural Language to Code Entity mapping for `AttentionModuleOptions`.*

Sources:  
[crates/burn-backend-tests/tests/tensor/float/module/attention.rs:1-9](),  
[crates/burn-cubecl/src/kernel/attention/base.rs:1-4](),
[crates/burn-backend/src/backend/ops/modules/base.rs:8]()

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `scale` | `Option<f64>` | `None` | Custom scaling factor for dot products. Defaults to \(1/\sqrt{\text{head_dim}}\). |
| `softcap` | `Option<f64>` | `None` | Scales attention scores via `softcap * tanh(scores / softcap)` prior to softmax. |
| `is_causal` | `bool` | `false` | Enables causal masking to block future token positions. |
| `causal_alignment` | `CausalAlignment` | `Left` | Specifies the alignment for causal masking (e.g., `Left` or `Right`). |
| `sliding_window` | `Option<usize>` | `None` | Defines a sliding window for attention, limiting the context size. |

Sources:  
[crates/burn-backend-tests/tests/tensor/float/module/attention.rs:71-78](),
[crates/burn-backend/src/backend/ops/modules/base.rs:8](),
[crates/burn-std/src/ops.rs:100-110]()

---

## CubeCL GPU Implementation

The CubeCL backend provides accelerated GPU execution using Flash Attention primitives, falling back to universal implementations when constraints fail or autotuning selects the fallback path.

### AttentionStrategy Enum

The `AttentionStrategy` enum controls how attention operations are dispatched in the CubeCL kernel layer:

```mermaid
graph TB
    StrategyConcept["Attention Strategy Selection"]
    Strategy["AttentionStrategy"]
    BaseMod["crates/burn-cubecl/src/kernel/attention/base.rs"]

    StrategyConcept --> Strategy
    Strategy -->|"variant"| Fallback["AttentionStrategy::Fallback<br/>Separate-kernel reference implementation"]
    Strategy -->|"variant"| Autotune["AttentionStrategy::Autotune<br/>Dynamic kernel selection via cubek routines"]

    Autotune -.->|"benchmarks & evaluates via"| ForwardServes["forward_serves(...)"]
    ForwardServes -.->|"selects tile-DSL routine"| CubekRoutine["cubek attention primitives"]
    ForwardServes -.->|"falls back if unsupported"| Fallback
```
*Figure 2: `AttentionStrategy` variants mapping from high-level selection concepts.*

Sources:  
[crates/burn-cubecl/src/kernel/attention/base.rs:6-29]()

| Strategy | Description | Typical Use Case |
| :--- | :--- | :--- |
| `Fallback` | Separate kernels: scores materialized, then softmax, then product with values. | Universal fallback for constrained or unsupported shapes |
| `Autotune` | Uses `cubek` tile-DSL routines when supported (`forward_serves`), falling back otherwise. | Default production mode when the `autotune` feature is enabled |

Sources:  
[crates/burn-cubecl/src/kernel/attention/base.rs:6-50]()

### Flash Attention Execution & Cubek Integration

The CubeCL backend integrates with the `cubek` crate, leveraging features such as `attention`, `attention-tiled`, and `attention-backward` to compile high-performance GPU kernels [crates/burn-cubecl/Cargo.toml:90-94]().

- **Strategy Dispatch**: The `attention` function in `burn-cubecl` checks whether autotuning is enabled and whether `forward_serves` validates the tensor shapes and options [crates/burn-cubecl/src/kernel/attention/base.rs:32-50]().
- **Fallback Chaining**: If `forward_serves` returns `false` or autotuning is disabled, execution delegates directly to `attention_fallback` [crates/burn-backend/src/backend/ops/modules/attention.rs:99-112]() (re-exported via `burn_backend::ops::attention::attention_fallback`) [crates/burn-cubecl/src/kernel/attention/base.rs:41-50]().

Sources:  
[crates/burn-cubecl/src/kernel/attention/base.rs:32-50](),  
[crates/burn-cubecl/Cargo.toml:90-94](),
[crates/burn-backend/src/backend/ops/modules/attention.rs:99-112]()

---

## Fallback Implementation & NaN-Safe Softmax

The fallback attention implementation executes across any backend via standard modular tensor operations:

```mermaid
graph TB
    Input["Inputs: Q, K, V, mask, attn_bias, options"]
    
    Input --> Matmul1["scores = Q @ K^T<br/>via matmul ops"]
    Matmul1 --> Scale["scores = scores * scale"]
    
    Scale --> Softcap{"softcap set?"}
    Softcap -->|"yes"| ApplySoftcap["scores = softcap * tanh(scores / softcap)"]
    Softcap -->|"no"| AddBias
    ApplySoftcap --> AddBias
    
    AddBias{"attn_bias provided?"}
    AddBias -->|"yes"| AddBiasTensor["scores += attn_bias"]
    AddBias -->|"no"| ApplyMask
    AddBiasTensor --> ApplyMask
    
    ApplyMask{"mask provided?"}
    ApplyMask -->|"yes"| MaskWhere["masked scores = mask_fill(scores, mask, -∞)"]
    ApplyMask -->|"no"| CausalMask
    MaskWhere --> CausalMask
    
    CausalMask{"is_causal == true?"}
    CausalMask -->|"yes"| BuildCausal["apply causal mask"]
    BuildCausal --> Softmax
    CausalMask -->|"no"| Softmax
    
    Softmax["NaN-safe softmax(scores)"]
    Softmax --> Matmul2["output = softmax @ V"]
    Matmul2 --> Output["Return output tensor"]
```
*Figure 3: Data flow for fallback attention execution.*

- **NaN-Safe Softmax**: When entire rows are masked out with `-inf`, standard softmax hits `-inf - (-inf) = NaN` during max shifting, and `0/0` during normalization. Clamping maximum values and denominator sums guarantees stable zero outputs for fully masked rows.
- **Causal Mask Construction**: Dynamically builds upper-triangular boolean masks with offset handling to support autoregressive constraints and cross-attention where sequence lengths differ.

Sources:  
[crates/burn-backend/src/backend/ops/modules/attention.rs:1-10](),  
[crates/burn-backend-tests/tests/tensor/float/module/attention.rs:14-230]()

### Attention with Key/Value Cache

The `attention_fallback_over_cache` function handles attention when a key/value cache is provided [crates/burn-backend/src/backend/ops/modules/attention.rs:149-181](). This is crucial for efficient inference in sequence generation tasks where previous keys and values are reused.

The `AttentionCache` struct stores:
- `lengths`: `IntTensor<B>` of shape `[batch_size]`, indicating the current sequence length for each batch item [crates/burn-backend/src/backend/ops/modules/attention.rs:119-121]().
- `pages`: `Option<IntTensor<B>>`, an optional tensor for paged attention, mapping positions to physical memory pages [crates/burn-backend/src/backend/ops/modules/attention.rs:122-125]().

When a cache is used, the function first gathers the relevant keys and values from the cache, applies masking for hidden positions, and then calls the standard `attention_fallback` with adjusted options [crates/burn-backend/src/backend/ops/modules/attention.rs:158-181]().

Sources:
[crates/burn-backend/src/backend/ops/modules/attention.rs:116-181]()

---

## Testing and Validation

Attention implementations are verified across backends using the `burn-backend-tests` suite, ensuring parity between optimized kernels and fallback implementations [crates/burn-backend-tests/tests/tensor/float/module/attention.rs:14-53]():

- `test_attention_no_mask`: Basic multi-head attention without masks [crates/burn-backend-tests/tests/tensor/float/module/attention.rs:14-53]().
- `test_attention_custom_scale`: Attention with user-supplied scaling coefficients [crates/burn-backend-tests/tests/tensor/float/module/attention.rs:56-95]().
- `test_attention_attn_bias`: Attention incorporating additive bias tensors [crates/burn-backend-tests/tests/tensor/float/module/attention.rs:98-137]().
- `test_attention_softcap`: Validation of score soft-capping [crates/burn-backend-tests/tests/tensor/float/module/attention.rs:140-179]().
- `test_attention_is_causal`: Autoregressive causal masking verification [crates/burn-backend-tests/tests/tensor/float/module/attention.rs:182-221]().
- `test_attention_cross_attention_with_bias`: Cross-attention with differing sequence lengths, causal masking, and additive bias [crates/burn-backend-tests/tests/tensor/float/module/attention.rs:228-267]().

Sources:  
[crates/burn-backend-tests/tests/tensor/float/module/attention.rs:14-267]()

---

## Appendix: Key Code Entities and Data Flow

```mermaid
graph TD
    UserInput["User Provides: Q, K, V, mask, attn_bias, options, cache (optional)"]
    AttentionCall["burn_tensor::module::attention"]
    DispatchCall["CubeBackend::ModuleOps::attention"]
    KernelBase["burn_cubecl::kernel::attention::attention"]
    AutotuneCheck["forward_serves(...)"]
    CubekRoutine["attention_autotune / cubek routines"]
    FallbackRoutine["burn_backend::ops::attention::attention_fallback"]
    FallbackCacheRoutine["burn_backend::ops::attention::attention_fallback_over_cache"]

    UserInput --> AttentionCall
    AttentionCall --> DispatchCall
    DispatchCall --> KernelBase
    KernelBase --> AutotuneCheck
    AutotuneCheck -->|"true & autotune feature"| CubekRoutine
    AutotuneCheck -->|"false or fallback strategy"| FallbackDispatch

    FallbackDispatch{Cache Provided?}
    FallbackDispatch -->|"Yes"| FallbackCacheRoutine
    FallbackDispatch -->|"No"| FallbackRoutine
```
*Figure 4: Complete end-to-end execution path bridging user space to concrete CubeCL backend implementations.*

Sources:  
[crates/burn-cubecl/src/kernel/attention/base.rs:32-50](),  
[crates/burn-backend-tests/tests/tensor/float/module/attention.rs:14-53](),
[crates/burn-backend/src/backend/ops/modules/attention.rs:149-181]()

---

# Page: Kernel Fusion System

# Kernel Fusion System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/burn-backend-tests/tests/cubecl.rs](crates/burn-backend-tests/tests/cubecl.rs)
- [crates/burn-backend-tests/tests/cubecl/quantization/quantize_dequantize.rs](crates/burn-backend-tests/tests/cubecl/quantization/quantize_dequantize.rs)
- [crates/burn-backend-tests/tests/fusion/cat.rs](crates/burn-backend-tests/tests/fusion/cat.rs)
- [crates/burn-backend-tests/tests/fusion/dequantize.rs](crates/burn-backend-tests/tests/fusion/dequantize.rs)
- [crates/burn-backend-tests/tests/fusion/fusion_shape.rs](crates/burn-backend-tests/tests/fusion/fusion_shape.rs)
- [crates/burn-backend-tests/tests/fusion/gather.rs](crates/burn-backend-tests/tests/fusion/gather.rs)
- [crates/burn-backend-tests/tests/fusion/inplace.rs](crates/burn-backend-tests/tests/fusion/inplace.rs)
- [crates/burn-backend-tests/tests/fusion/mod.rs](crates/burn-backend-tests/tests/fusion/mod.rs)
- [crates/burn-backend-tests/tests/fusion/select.rs](crates/burn-backend-tests/tests/fusion/select.rs)
- [crates/burn-backend-tests/tests/memory_cleaning.rs](crates/burn-backend-tests/tests/memory_cleaning.rs)
- [crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/all.rs](crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/all.rs)
- [crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/any.rs](crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/any.rs)
- [crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/arg.rs](crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/arg.rs)
- [crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/map_comparison.rs](crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/map_comparison.rs)
- [crates/burn-cubecl-fusion/src/base.rs](crates/burn-cubecl-fusion/src/base.rs)
- [crates/burn-cubecl-fusion/src/engine/codegen/io.rs](crates/burn-cubecl-fusion/src/engine/codegen/io.rs)
- [crates/burn-cubecl-fusion/src/engine/codegen/ir.rs](crates/burn-cubecl-fusion/src/engine/codegen/ir.rs)
- [crates/burn-cubecl-fusion/src/engine/codegen/kernel.rs](crates/burn-cubecl-fusion/src/engine/codegen/kernel.rs)
- [crates/burn-cubecl-fusion/src/engine/fuser.rs](crates/burn-cubecl-fusion/src/engine/fuser.rs)
- [crates/burn-cubecl-fusion/src/engine/launch/executor.rs](crates/burn-cubecl-fusion/src/engine/launch/executor.rs)
- [crates/burn-cubecl-fusion/src/engine/launch/input.rs](crates/burn-cubecl-fusion/src/engine/launch/input.rs)
- [crates/burn-cubecl-fusion/src/engine/launch/output.rs](crates/burn-cubecl-fusion/src/engine/launch/output.rs)
- [crates/burn-cubecl-fusion/src/engine/launch/plan.rs](crates/burn-cubecl-fusion/src/engine/launch/plan.rs)
- [crates/burn-cubecl-fusion/src/engine/launch/vectorization/planner.rs](crates/burn-cubecl-fusion/src/engine/launch/vectorization/planner.rs)
- [crates/burn-cubecl-fusion/src/engine/trace/block.rs](crates/burn-cubecl-fusion/src/engine/trace/block.rs)
- [crates/burn-cubecl-fusion/src/engine/trace/fuser.rs](crates/burn-cubecl-fusion/src/engine/trace/fuser.rs)
- [crates/burn-cubecl-fusion/src/optim/matmul/fuser.rs](crates/burn-cubecl-fusion/src/optim/matmul/fuser.rs)
- [crates/burn-cubecl-fusion/src/optim/reduce/fuser.rs](crates/burn-cubecl-fusion/src/optim/reduce/fuser.rs)
- [crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/fuser/base.rs](crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/fuser/base.rs)
- [crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/fuser/full.rs](crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/fuser/full.rs)
- [crates/burn-cubecl/src/kernel/contiguous.rs](crates/burn-cubecl/src/kernel/contiguous.rs)
- [crates/burn-cubecl/src/tensor/quantization.rs](crates/burn-cubecl/src/tensor/quantization.rs)
- [crates/burn-fusion/src/inspect.rs](crates/burn-fusion/src/inspect.rs)
- [crates/burn-fusion/src/search/block.rs](crates/burn-fusion/src/search/block.rs)
- [crates/burn-fusion/src/search/graph/dag.rs](crates/burn-fusion/src/search/graph/dag.rs)
- [crates/burn-fusion/src/search/graph/lifetime.rs](crates/burn-fusion/src/search/graph/lifetime.rs)
- [crates/burn-fusion/src/search/graph/mod.rs](crates/burn-fusion/src/search/graph/mod.rs)
- [crates/burn-fusion/src/search/graph/node.rs](crates/burn-fusion/src/search/graph/node.rs)
- [crates/burn-fusion/src/search/graph/subgraph.rs](crates/burn-fusion/src/search/graph/subgraph.rs)
- [crates/burn-fusion/src/search/graph/tests.rs](crates/burn-fusion/src/search/graph/tests.rs)
- [crates/burn-fusion/src/search/merging.rs](crates/burn-fusion/src/search/merging.rs)
- [crates/burn-fusion/src/search/mod.rs](crates/burn-fusion/src/search/mod.rs)
- [crates/burn-fusion/src/search/optimization/blocks.rs](crates/burn-fusion/src/search/optimization/blocks.rs)
- [crates/burn-fusion/src/search/optimization/stream.rs](crates/burn-fusion/src/search/optimization/stream.rs)
- [crates/burn-fusion/src/search/optimization/tests.rs](crates/burn-fusion/src/search/optimization/tests.rs)

</details>



## Purpose and Scope

The Kernel Fusion System in the Burn framework combines multiple tensor operations into single optimized GPU kernels to reduce global memory traffic and kernel launch overhead. It encompasses two main components:

- **`burn-fusion`**: Responsible for graph capture, operation streaming, multi-stream coordination, and beam search-based fusion optimization.
- **`burn-cubecl-fusion`**: Focused on CubeCL-specific fusion logic, optimization passes, vectorization planning, and code generation for fused kernels.

This page covers the internal workings of the fusion system, including the Context/Runner architecture, the role and implementation of fusers and fusion traces, the codegen Intermediate Representation (IR), vectorization planning strategies, fusion search and graph analysis, and specialized fused kernels for element-wise operations, matrix multiplication, reduction, and NHWC layout relayouts.

Sources: [crates/burn-fusion/src/lib.rs](), [crates/burn-cubecl-fusion/src/lib.rs]()

---

## 1. Context / Runner Architecture & Fusion Stream Model

The fusion system operates in a client-server model where tensor operations are lazily captured as an IR graph (`OperationIr`) inside asynchronous execution streams.

### Key Components

- **`GlobalFusionClient`**: Entry point for dispatching fusion operations and sending them to the server [crates/burn-fusion/src/client.rs]().
- **`MultiStream`**: Manages multiple asynchronous streams and orchestrates tensor handle sharing across them to enforce dependencies [crates/burn-fusion/src/stream/multi.rs]().
- **`Context`**: Maintains runtime mappings of `TensorIr` ids to fusion handles during execution [crates/burn-fusion/src/stream/execution/processor.rs]().
- **`LaunchPlanExecutor`**: Converts fused resource allocations and execution blocks into run instructions dispatched on CubeCL [crates/burn-cubecl-fusion/src/engine/launch/executor.rs:23-46]().
- **`StreamOptimizer`**: Analyzes operation streams to detect fusion opportunities, scheduling execution blocks and dependency-aware ordering [crates/burn-fusion/src/search/optimization/stream.rs:18-41]().

The asynchronous model records operations into a fusion execution stream where dependencies are respected by sharing tensor views and synchronizing operations. Execution streams are optimized into blocks (groups of operations) which are fused into kernels and finally dispatched via runners.

Title: "Fusion Stream and Executor Architecture"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserAction["UserInvokesTensorOperations"]
        StreamExec["AsynchronousStreamExecution"]
    end

    subgraph "CodeEntitySpace"
        Client["GlobalFusionClient\n[crates/burn-fusion/src/client.rs]"]
        Server["FusionServer\n[crates/burn-fusion/src/server.rs]"]
        MultiStream["MultiStream\n[crates/burn-fusion/src/stream/multi.rs]"]
        StreamOpt["StreamOptimizer\n[crates/burn-fusion/src/search/optimization/stream.rs]"]
        Executor["LaunchPlanExecutor\n[crates/burn-cubecl-fusion/src/engine/launch/executor.rs]"]
        Container["CubeFusionHandle\n[crates/burn-cubecl-fusion/src/base.rs]"]
    end

    UserAction --> Client
    Client -- "register()" --> Server
    Server -- "enqueue" --> MultiStream
    MultiStream -- "optimize" --> StreamOpt
    StreamOpt -- "execute blocks" --> Executor
    Executor -- "resolves handles" --> Container
```

Sources: [crates/burn-fusion/src/client.rs](), [crates/burn-fusion/src/server.rs](), [crates/burn-fusion/src/stream/multi.rs](), [crates/burn-fusion/src/search/optimization/stream.rs](), [crates/burn-cubecl-fusion/src/engine/launch/executor.rs:23-46](), [crates/burn-cubecl-fusion/src/base.rs]()

---

## 2. Fusers and Traces

The fusion of operations is driven by entities called *fusers* that implement the `OperationFuser` trait from `burn-fusion`. Fusers receive streams of `OperationIr` nodes and decide which operations can be combined into a fused kernel.

### Main Fusers and Trace Structures

| Entity | Role | File |
|--------|------|------|
| `TraceOperationFuser` | High-level fuser managing operation sequences, scoring heuristics, and translation of `OperationIr` to `FuseOp` | [`crates/burn-cubecl-fusion/src/engine/fuser.rs`]() |
| `TryTraceFuser` | Lower-level fuser handling block-level merging of individual `FuseOp` instructions | [`crates/burn-cubecl-fusion/src/engine/fuser.rs`]() |
| `TraceFuser` | Composes multiple fused blocks into a full fusion trace accommodating multi-block fusion strategy | [`crates/burn-cubecl-fusion/src/engine/trace/fuser.rs:15-37`]() |
| `Block` | Logical container of operations with dependency tracking and optimization ordering in the fusion stream | [`crates/burn-fusion/src/search/block.rs:14-39`]() |
| `ReduceBroadcastedFuser` | Fuses element-wise operations around broadcasted reduce operations with consistency verification | [`crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/fuser/base.rs:18-28`]() |

### Operation Flow

- Incoming operation IRs are passed to `TraceOperationFuser` [crates/burn-cubecl-fusion/src/engine/fuser.rs:79-158]().
- `TraceOperationFuser` translates `OperationIr` into `FuseOp` instructions suitable for backend fusion.
- The internal `TryTraceFuser` accumulates blocks of fuse ops, controlling when fusion closes due to constraints.
- `TraceFuser` manages multiple blocks and resources to build a `FuseTrace` that represents the full fused program [crates/burn-cubecl-fusion/src/engine/trace/fuser.rs:15-37]().
- Blocks are organized into the fused execution plan respecting data dependencies.

Title: "Trace Fuser Components and Data Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        OpStream["IncomingOperationStream"]
        ScoreEval["FusionScoringEvaluation"]
    end

    subgraph "CodeEntitySpace"
        TraceOpFuser["TraceOperationFuser\n[crates/burn-cubecl-fusion/src/engine/fuser.rs]"]
        TryTraceFuser["TryTraceFuser\n[crates/burn-cubecl-fusion/src/engine/fuser.rs]"]
        TraceFuser["TraceFuser\n[crates/burn-cubecl-fusion/src/engine/trace/fuser.rs]"]
        BlockStruct["Block\n[crates/burn-fusion/src/search/block.rs]"]
        ReduceFuser["ReduceBroadcastedFuser\n[crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/fuser/base.rs]"]
    end

    OpStream --> TraceOpFuser
    TraceOpFuser -- "delegates to" --> TryTraceFuser
    TryTraceFuser -- "builds blocks" --> TraceFuser
    TraceOpFuser -- "organizes into" --> BlockStruct
    TraceOpFuser -- "evaluates score" --> ScoreEval
    TraceOpFuser --> ReduceFuser
```

Sources: [crates/burn-cubecl-fusion/src/engine/fuser.rs](), [crates/burn-cubecl-fusion/src/engine/fuser.rs:79-158](), [crates/burn-cubecl-fusion/src/engine/trace/fuser.rs:15-37](), [crates/burn-fusion/src/search/block.rs:14-39](), [crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/fuser/base.rs:18-28]()

---

## 3. Codegen IR and Memory I/O

After fusion traces finalize, they are translated into backend-agnostic code generation IR which abstracts tensor variables, operations, and memory layouts, ready for kernel expansion.

### Core IR Types

- **`FuseArg`**: Represents kernel arguments including inputs, outputs, local variables, scalars, literals, and virtual layouts like reshaped or dimension-swapped tensors [crates/burn-cubecl-fusion/src/engine/codegen/ir.rs:17-56]().
- **`FuseOp`**: Enumerates the set of allowed fused operations including arithmetic, logical, clamping, gathers, concatenations, and quantization transformations [crates/burn-cubecl-fusion/src/engine/codegen/ir.rs:144-211]().
- **`Transform`**: Describes runtime tensor view transformations like reshape and axis swaps, which guide how data is read/written at runtime [crates/burn-cubecl-fusion/src/engine/codegen/io.rs:18-28]().

### Kernel Expansion IO Functions

- **`read()`**: Given a `FuseArg`, reads the corresponding value from inputs, outputs, or local variables applying necessary layout transformations and broadcast handling [crates/burn-cubecl-fusion/src/engine/codegen/io.rs:40-156]().
- **`init_locals()`**: Initializes per-thread local variables holding reference shapes and strides, normalizing zero strides found in broadcasted singleton dimensions to prevent division errors in indexing [crates/burn-cubecl-fusion/src/engine/codegen/kernel.rs:109-185]().
- **`fuse_on_read()` and `fuse_on_write()`**: Define the expandable code sections executed when the kernel reads from or writes to tensor locations, where the fused operations are applied around read/write points [crates/burn-cubecl-fusion/src/engine/codegen/kernel.rs:29-90]().

Sources: [crates/burn-cubecl-fusion/src/engine/codegen/ir.rs](), [crates/burn-cubecl-fusion/src/engine/codegen/ir.rs:17-56](), [crates/burn-cubecl-fusion/src/engine/codegen/ir.rs:144-211](), [crates/burn-cubecl-fusion/src/engine/codegen/io.rs:18-28](), [crates/burn-cubecl-fusion/src/engine/codegen/io.rs:40-156](), [crates/burn-cubecl-fusion/src/engine/codegen/kernel.rs](), [crates/burn-cubecl-fusion/src/engine/codegen/kernel.rs:29-90](), [crates/burn-cubecl-fusion/src/engine/codegen/kernel.rs:109-185]()

---

## 4. Vectorization Planning

Efficiently packed vector operations improve throughput by processing multiple elements simultaneously within each kernel thread.

### Components and Workflow

- **`VectorizationPlanner`**: Evaluates tensor handles, data types, and reference layouts to determine optimal vector size and axis for memory accesses, ensuring alignment with backend device capabilities [crates/burn-cubecl-fusion/src/engine/launch/vectorization/planner.rs]().
- Vectorization checks ensure that memory reads/writes align with storage structures and that non-broadcast dimensions can utilize vector types (`Vector<C, N>`) safely.

Sources: [crates/burn-cubecl-fusion/src/engine/launch/vectorization/planner.rs]()

---

## 5. Fusion Search and Graph Analysis

Before execution, `burn-fusion` builds an operation graph where nodes represent operations and edges represent tensor producer-consumer dependencies.

### Key Search Mechanisms

- **`Block`**: Aggregates operations into logical units of execution, tracking produced, read, and freed tensor IDs [crates/burn-fusion/src/search/block.rs:14-39]().
- **`StreamOptimizer`**: Searches through valid execution orders and merges sub-graphs while respecting data reachability guards to maximize fusion span without introducing data hazards [crates/burn-fusion/src/search/optimization/stream.rs]().
- **Consistency Verification**: Fusers like `ReduceBroadcastedFuser` perform dry-run simulations (`is_consistent()`) to ensure full coverage across fallback blocks and primary fused representations before finalizing optimizations [crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/fuser/base.rs:73-97]().

Sources: [crates/burn-fusion/src/search/block.rs:14-39](), [crates/burn-fusion/src/search/optimization/stream.rs](), [crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/fuser/base.rs:73-97]()

---

## 6. Fused Kernels for Element-wise, Matmul, Reduce, and NHWC Relayout Operations

The fusion system supports specialized fused kernels for major operator categories.

### Element-wise Fusion

- Chains of element-wise unary and binary operations are merged into a single fused kernel using `TraceOperationFuser` [crates/burn-cubecl-fusion/src/engine/fuser.rs]().
- This kernel executes by reading inputs, applying fused operations on-the-fly, and writing outputs in one pass.

### Matrix Multiplication Fusion

- Matrix multiplication fusers incorporate additional operations such as bias addition, scaling, and activation functions (epilogues) fused directly into output write stages [crates/burn-backend-tests/tests/fusion/matmul_epilogue_view.rs]().
- This reduces kernel launch overhead and global memory traffic for common matmul patterns.

### Reduction Fusion

- Special fusers like `ReduceFuser` and `ReduceBroadcastedFuser` fuse element-wise operations around reductions [crates/burn-cubecl-fusion/src/optim/reduce/fuser.rs](), [crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/fuser/base.rs]().
- They handle accumulator type promotion and multi-block parallel reduction strategies.

### NHWC Layout Relayout

- The fusion trace can register special output views to apply NHWC memory layout transformations during global memory writeback [crates/burn-cubecl-fusion/src/engine/trace/fuser.rs:144-153]().
- This reduces data shuffle overhead on hardware that prefers NHWC layout.

### Output Planning & In-Place Reuse

- `LaunchPlanExecutor` registers outputs, potentially aliasing input buffers for in-place computation, reducing memory allocations [crates/burn-cubecl-fusion/src/engine/launch/executor.rs:90-95]().
- It classifies outputs into normal outputs, inplace aliases, or transform views like reshape or permuted strides. The `inplace_alias_count` from `burn_cubecl_fusion::inspect` can be used to verify that in-place writes occur as expected [crates/burn-backend-tests/tests/fusion/inplace.rs:13]().

Title: "Mapping of Fusers and Kernel Types to Operation Categories"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Ops["TensorOperations(element-wise, matmul, reduce, relayout)"]
    end

    subgraph "CodeEntitySpace"
        TraceOpFuser["TraceOperationFuser\n[crates/burn-cubecl-fusion/src/engine/fuser.rs]"]
        ReduceFuser["ReduceFuser\n[crates/burn-cubecl-fusion/src/optim/reduce/fuser.rs]"]
        MatmulFuser["MatmulFuser\n[crates/burn-cubecl-fusion/src/optim/matmul/fuser.rs]"]
        NHWCRelayout["TraceFuser::output_nhwc_layout\n[crates/burn-cubecl-fusion/src/engine/trace/fuser.rs]"]
        Executor["LaunchPlanExecutor\n[crates/burn-cubecl-fusion/src/engine/launch/executor.rs]"]
    end

    Ops --> TraceOpFuser
    Ops --> ReduceFuser
    Ops --> MatmulFuser
    TraceOpFuser --> NHWCRelayout
    NHWCRelayout --> Executor
```

Sources: [crates/burn-cubecl-fusion/src/engine/fuser.rs](), [crates/burn-cubecl-fusion/src/optim/reduce/fuser.rs](), [crates/burn-cubecl-fusion/src/optim/matmul/fuser.rs](), [crates/burn-cubecl-fusion/src/engine/trace/fuser.rs:144-153](), [crates/burn-cubecl-fusion/src/engine/launch/executor.rs:90-95](), [crates/burn-backend-tests/tests/fusion/matmul_epilogue_view.rs](), [crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/fuser/base.rs](), [crates/burn-backend-tests/tests/fusion/inplace.rs:13]()

---

## Summary Architecture Diagram

Title: "Kernel Fusion System Architecture Summary"
```mermaid
graph TD
    NL["NaturalLanguageSpace:TensorComputeModel"]
    Code["CodeEntitySpace:BurnFusionAndCubeCL"]

    NL -->|Lazy recording| OpIr["OperationIr (Tensor Ops)"]
    OpIr -->|Fusing chop+score| TraceOpFuser["TraceOperationFuser\n[crates/burn-cubecl-fusion/src/engine/fuser.rs]"]
    TraceOpFuser -->|Block fusing| TryTraceFuser["TryTraceFuser\n[crates/burn-cubecl-fusion/src/engine/fuser.rs]"]
    TryTraceFuser --> TraceFuser["TraceFuser\n[crates/burn-cubecl-fusion/src/engine/trace/fuser.rs]"]
    TraceFuser --> FuseTrace["FuseTrace (multi-block)"]
    FuseTrace -->|Translate| CodegenIR["FuseArg, FuseOp\n[crates/burn-cubecl-fusion/src/engine/codegen/ir.rs]"]
    CodegenIR -->|Kernel codegen| KernelExpansion["read / fuse_on_read / init_locals\n[crates/burn-cubecl-fusion/src/engine/codegen/kernel.rs]"]
    KernelExpansion --> VectorPlanner["VectorizationPlanner\n[crates/burn-cubecl-fusion/src/engine/launch/vectorization/planner.rs]"]
    VectorPlanner -->|Codegen inputs/outputs| LaunchPlanExecutor["LaunchPlanExecutor\n[crates/burn-cubecl-fusion/src/engine/launch/executor.rs]"]
    LaunchPlanExecutor -->|Manage outputs| OutputRegistration["register_outputs\n[crates/burn-cubecl-fusion/src/engine/launch/executor.rs]"]
```

Sources: [crates/burn-cubecl-fusion/src/engine/fuser.rs](), [crates/burn-cubecl-fusion/src/engine/trace/fuser.rs](), [crates/burn-cubecl-fusion/src/engine/codegen/ir.rs](), [crates/burn-cubecl-fusion/src/engine/codegen/kernel.rs](), [crates/burn-cubecl-fusion/src/engine/launch/vectorization/planner.rs](), [crates/burn-cubecl-fusion/src/engine/launch/executor.rs]()

---

# Page: Autodiff and Fusion Decorators

# Autodiff and Fusion Decorators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/burn-backend-tests/tests/tensor/collective.rs](crates/burn-backend-tests/tests/tensor/collective.rs)
- [crates/burn-cubecl/src/fusion.rs](crates/burn-cubecl/src/fusion.rs)
- [crates/burn-cubecl/src/ops/collective.rs](crates/burn-cubecl/src/ops/collective.rs)
- [crates/burn-cubecl/src/ops/mod.rs](crates/burn-cubecl/src/ops/mod.rs)
- [crates/burn-fusion/src/client.rs](crates/burn-fusion/src/client.rs)
- [crates/burn-fusion/src/lib.rs](crates/burn-fusion/src/lib.rs)
- [crates/burn-fusion/src/op.rs](crates/burn-fusion/src/op.rs)
- [crates/burn-fusion/src/ops/collective.rs](crates/burn-fusion/src/ops/collective.rs)
- [crates/burn-fusion/src/ops/mod.rs](crates/burn-fusion/src/ops/mod.rs)
- [crates/burn-fusion/src/server.rs](crates/burn-fusion/src/server.rs)
- [crates/burn-fusion/src/stream/execution/base.rs](crates/burn-fusion/src/stream/execution/base.rs)
- [crates/burn-fusion/src/stream/execution/explorer.rs](crates/burn-fusion/src/stream/execution/explorer.rs)
- [crates/burn-fusion/src/stream/execution/mod.rs](crates/burn-fusion/src/stream/execution/mod.rs)
- [crates/burn-fusion/src/stream/execution/ordering.rs](crates/burn-fusion/src/stream/execution/ordering.rs)
- [crates/burn-fusion/src/stream/execution/policy.rs](crates/burn-fusion/src/stream/execution/policy.rs)
- [crates/burn-fusion/src/stream/execution/processor.rs](crates/burn-fusion/src/stream/execution/processor.rs)
- [crates/burn-fusion/src/stream/execution/tests.rs](crates/burn-fusion/src/stream/execution/tests.rs)
- [crates/burn-fusion/src/stream/multi.rs](crates/burn-fusion/src/stream/multi.rs)
- [crates/burn-fusion/src/stream/multi/tests.rs](crates/burn-fusion/src/stream/multi/tests.rs)
- [crates/burn-fusion/src/stream/queue/base.rs](crates/burn-fusion/src/stream/queue/base.rs)
- [crates/burn-fusion/src/stream/queue/execution.rs](crates/burn-fusion/src/stream/queue/execution.rs)
- [crates/burn-fusion/src/stream/store/index.rs](crates/burn-fusion/src/stream/store/index.rs)
- [crates/burn-nn/src/modules/pos_encoding.rs](crates/burn-nn/src/modules/pos_encoding.rs)
- [crates/burn-router/src/fusion.rs](crates/burn-router/src/fusion.rs)

</details>



## Purpose and Scope

This page provides a detailed technical explanation of how the **Autodiff** and **Fusion** backends enhance existing backend implementations in Burn by wrapping them using the **decorator pattern**. These decorators add core features—automatic differentiation and operation fusion/optimization—while preserving the underlying backend’s API surface. The page covers their architecture, key data flows, components such as streams, queues, handle containers, and the execution model with illustrative diagrams.

Sources:
- [crates/burn-fusion/src/client.rs:20-28]()
- [crates/burn-fusion/src/server.rs:8-11]()
- [crates/burn-fusion/src/stream/multi.rs:99-110]()
- [crates/burn-fusion/src/stream/queue/base.rs:13-37]()
- [crates/burn-fusion/src/stream/queue/execution.rs:20-58]()

---

## Fusion Backend Decorator

### Overview and Architecture

The `Fusion<B>` struct is a backend decorator that wraps any backend `B` implementing the `FusionBackend` trait, enabling dynamic kernel fusion on top of that backend [crates/burn-fusion/src/client.rs:98-148](). Instead of immediately executing tensor operations, calls are intercepted and converted into a graph of operations represented as `OperationIr` (intermediate representation). These are accumulated on *streams* and sent asynchronously to a *fusion server* which optimizes and executes them batched together [crates/burn-fusion/src/client.rs:129-141]().

Key components are:

- **`FusionTensor`**: The wrapped tensor type representing tensors within the fusion backend. Each `FusionTensor` references internals including a unique `TensorId`, shape, `DType`, client, and the `StreamId` it resides on [crates/burn-fusion/src/client.rs:111-122]().
- **`GlobalFusionClient`**: A client handle managing communication with a single `FusionServer` instance associated with a device using an internal channel/mutex [crates/burn-fusion/src/client.rs:24-28](). It provides asynchronous task submission via `submit`, operation registration via `register`, and synchronization via `sync` / `try_sync` [crates/burn-fusion/src/client.rs:98-202]().
- **`FusionServer`**: The backend server owning the core stream execution state (`MultiStream`), the map of tensor handles (`HandleContainer`), and server utilities [crates/burn-fusion/src/server.rs:8-11](). It receives operations from the client and manages execution and resource lifetime [crates/burn-fusion/src/server.rs:24-36]().
- **`MultiStream`**: Manages multiple concurrent streams of lazy operations, handles cross-thread tensor sharing, and implements execution queue mechanics [crates/burn-fusion/src/stream/multi.rs:99-110]().

**Architecture Diagram (Natural Language ↔ Code Entity Space)**

```mermaid
flowchart TD
    subgraph UserSpace["User Code / Frontend"]
        FusionTensor["FusionTensor"] -->|"Registers Op"| GlobalFusionClient["GlobalFusionClient"]
    end

    subgraph ServerSpace["Backend Server Layer"]
        GlobalFusionClient -->|"Submits Closure"| FusionServer["FusionServer"]
        FusionServer -->|"Owns State"| MultiStream["MultiStream"]
        FusionServer -->|"Manages Buffers"| HandleContainer["HandleContainer"]
    end

    subgraph ExecutionSpace["Execution Engine"]
        MultiStream -->|"Runs Queue"| OperationQueue["OperationQueue"]
        OperationQueue -->|"Executes Plan"| BlockOptimization["BlockOptimization"]
    end
```

Sources:
- [crates/burn-fusion/src/client.rs:24-28]()
- [crates/burn-fusion/src/client.rs:98-148]()
- [crates/burn-fusion/src/server.rs:8-11]()
- [crates/burn-fusion/src/stream/multi.rs:99-110]()

---

### Key Data Flow: Registering and Queuing Operations

When an operation is performed on a `FusionTensor`, the decorator calls into `GlobalFusionClient::register()` which creates output tensor handles for the new operation and queues the operation IR into the stream’s queue on the fusion server [crates/burn-fusion/src/client.rs:98-148](). Depending on size heuristics (`size_of::<O>() < size_of::<UnfusedOp<R>>()`), the operation structure is sent directly or wrapped as an `UnfusedOp` before submission for efficiency [crates/burn-fusion/src/client.rs:126-141]().

Sources:
- [crates/burn-fusion/src/client.rs:98-148]()

---

## Fusion Stream Execution Model and MultiStream

### Motivation

Burn’s fusion backend supports multiple concurrent streams identified by `StreamId`. Because user code may move or clone tensors between threads (and thus streams), the system must maintain stream-local guarantees while enabling safe cross-stream tensor sharing [crates/burn-fusion/src/stream/multi.rs:11-23]().

### MultiStream Responsibilities

The `MultiStream` struct tracks active streams and their lazy queues of operations (`OperationQueue`), manages cross-stream tensor sharing via `tag_shared_view`, and controls execution and draining [crates/burn-fusion/src/stream/multi.rs:99-110](), [crates/burn-fusion/src/stream/queue/base.rs:13-37](). Its key strategies include:

- **Cross-Stream Tensor Sharing via `tag_shared_view`**:  
  When a tensor is cloned or transferred to a different stream, the system materializes the source tensor on its original stream (running any pending operations to produce its handle if needed), then registers a fully aliased handle with a fresh tensor ID on the destination stream [crates/burn-fusion/src/stream/multi.rs:25-52]().
- **Deferred Freeing**:  
  Tensor drops occurring on foreign streams enqueue special drop operations or go out-of-band via `foreign_drop` to prevent race conditions or execution reordering problems with pending ops [crates/burn-fusion/src/server.rs:34-36]().
- **Handle Container Management (`HandleContainer`)**:  
  The `HandleContainer` structure tracks all backend tensor primitives (`Handle<H>`) indexed by `TensorId`, managing allocation states, errors (`TensorError`), and reference counts [crates/burn-ir/src/handle.rs:12-26]().
- **Execution Plan and Optimization Search**:  
  At execution boundaries (`sync`, tensor reads), the operation queue attempts to find or compute an efficient fused execution plan (`BlockOptimization`) which may reorder and fuse operations to minimize overhead and increase kernel utilization [crates/burn-fusion/src/stream/queue/execution.rs:20-58]().

**MultiStream and Execution Flow Diagram (Natural Language ↔ Code Entity Space)**

```mermaid
flowchart LR
    subgraph ClientLayer["Client Layer"]
        GlobalFusionClient["GlobalFusionClient"]
    end
    subgraph ServerLayer["Fusion Server Layer"]
        GlobalFusionClient --> MultiStreamRegister["MultiStream::register()"]
        MultiStreamRegister --> OperationQueue["OperationQueue"]
        OperationQueue --> OperationQueueExecute["OperationQueue::execute()"]
    end
    subgraph PlanLayer["Execution Plan Layer"]
        OperationQueueExecute --> ExecutionPlanStore["ExecutionPlanStore"]
        ExecutionPlanStore --> BlockOptimization["BlockOptimization"]
        BlockOptimization --> Processor["Processor"]
    end
```

Sources:
- [crates/burn-fusion/src/server.rs:34-36]()
- [crates/burn-fusion/src/stream/multi.rs:99-110]()
- [crates/burn-fusion/src/stream/queue/base.rs:13-37]()
- [crates/burn-fusion/src/stream/queue/execution.rs:20-58]()
- [crates/burn-ir/src/handle.rs:12-26]()

---

## Autodiff Backend Decorator

### Overview

The `Autodiff<B, C>` struct decorates any backend `B` (implementing `Backend`) by adding reverse-mode automatic differentiation support. It tracks the computation graph dynamically during forward operations using augmented tensor wrappers, enabling backward passes to compute gradients efficiently.

### Key Implementation Details

- **Tensor Wrapper**: Wraps inner backend float tensors to include gradient node bookkeeping, while integer, boolean, and quantized tensors delegate directly to inner backend tensor types to minimize overhead.
- **Dynamic Tape Construction**: Operations on tensors record graph nodes in a tape structure allowing traversal during backward passes to accumulate gradients lazily.
- **Gradient API**: Exposes methods like `backward()` and gradient retrieval APIs to compute and retrieve gradients for differentiable tensors.
- **Checkpointing Strategy**: Supports customizing checkpointing mechanisms for managing graph node storage and recomputation trade-offs.

Sources:
- [crates/burn-fusion/src/client.rs:24-28]()

---

## Backend Composition and Nesting of Decorators

Burn supports flexible backend layering, whereby decorators can be stacked arbitrarily. A common pattern is to enable autodiff on top of fusion which itself wraps a hardware backend:

```
Autodiff <
  Fusion <
    CubeBackend
  >
>
```

- `Fusion` buffers and fuses operations to optimize kernel dispatch.
- `Autodiff` tracks gradients and dynamically builds computational graphs.
- The inner backend performs the actual tensor operations on the target device.

**Decorator Composition Diagram**

```mermaid
flowchart TD
    subgraph AutodiffLayer["Autodiff Decorator"]
        Autodiff["Autodiff<B, C>"] -->|"Wraps" AutodiffTensor["AutodiffTensor"]
    end

    subgraph FusionLayer["Fusion Decorator"]
        Fusion["Fusion<B>"] -->|"Wraps" FusionTensor["FusionTensor<R>"]
    end

    subgraph HardwareLayer["Target Backend"]
        InnerBackend["Backend / CubeBackend"] -->|"Dispatches Kernels" Hardware["Device Hardware"]
    end

    Autodiff --> Fusion
    Fusion --> InnerBackend
```

Sources:
- [crates/burn-fusion/src/client.rs:98-148]()

---

## Summary

The **Autodiff** and **Fusion** backends exemplify the use of the decorator pattern in Burn’s backend system, enabling powerful features without modifying inner backend implementations. The fusion backend introduces a lazy stream execution model with intermediate representations, operation queuing, optimization search, and execution on a fusion server. The autodiff backend wraps tensors to maintain a computation graph supporting gradient computations.

Sources:
- [crates/burn-fusion/src/client.rs:24-28]()
- [crates/burn-fusion/src/server.rs:8-11]()

---

## Appendix: Key Classes and Traits Mapping

| Concept | Code Entity / Type | Description |
|---|---|---|
| Fusion Backend | `Fusion<B>` | Backend decorator for operation fusion |
| FusionTensor | `FusionTensor<R>` | Tensor wrapper holding tensor IDs and stream [crates/burn-fusion/src/client.rs:111-122]() |
| Fusion Server | `FusionServer<R>` | Server executing fused ops and managing streams [crates/burn-fusion/src/server.rs:8-11]() |
| Global Fusion Client | `GlobalFusionClient<R>` | Client interface to the fusion server [crates/burn-fusion/src/client.rs:24-28]() |
| MultiStream | `MultiStream<R>` | Manages multiple streams and cross-stream tensor sharing [crates/burn-fusion/src/stream/multi.rs:99-110]() |
| Operation Queue | `OperationQueue<R>` | Holds lazy ops per stream before execution [crates/burn-fusion/src/stream/queue/base.rs:13-37]() |
| Handle Container | `HandleContainer<H>` | Central container managing backend tensor handles and errors [crates/burn-ir/src/handle.rs:12-26]() |
| Block Optimization | `BlockOptimization` | Encapsulates optimized execution plans [crates/burn-fusion/src/stream/queue/execution.rs:20-58]() |

Sources:
- [crates/burn-fusion/src/client.rs:24-148]()
- [crates/burn-fusion/src/server.rs:8-11]()
- [crates/burn-fusion/src/stream/multi.rs:99-110]()
- [crates/burn-fusion/src/stream/queue/base.rs:13-37]()
- [crates/burn-fusion/src/stream/queue/execution.rs:20-58]()
- [crates/burn-ir/src/handle.rs:12-26]()

---

# Page: Router, Group, and Remote Backends

# Router, Group, and Remote Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/burn-autodiff/src/backend.rs](crates/burn-autodiff/src/backend.rs)
- [crates/burn-backend/src/backend/base.rs](crates/burn-backend/src/backend/base.rs)
- [crates/burn-capture/src/capture.rs](crates/burn-capture/src/capture.rs)
- [crates/burn-communication/Cargo.toml](crates/burn-communication/Cargo.toml)
- [crates/burn-cubecl/src/backend.rs](crates/burn-cubecl/src/backend.rs)
- [crates/burn-dispatch/src/backend.rs](crates/burn-dispatch/src/backend.rs)
- [crates/burn-fusion/src/backend.rs](crates/burn-fusion/src/backend.rs)
- [crates/burn-remote/Cargo.toml](crates/burn-remote/Cargo.toml)
- [crates/burn-remote/src/client/channel.rs](crates/burn-remote/src/client/channel.rs)
- [crates/burn-remote/src/client/runner.rs](crates/burn-remote/src/client/runner.rs)
- [crates/burn-remote/src/client/service.rs](crates/burn-remote/src/client/service.rs)
- [crates/burn-remote/src/lib.rs](crates/burn-remote/src/lib.rs)
- [crates/burn-remote/src/server/local_comm.rs](crates/burn-remote/src/server/local_comm.rs)
- [crates/burn-remote/src/server/logging.rs](crates/burn-remote/src/server/logging.rs)
- [crates/burn-remote/src/server/mod.rs](crates/burn-remote/src/server/mod.rs)
- [crates/burn-remote/src/server/pump.rs](crates/burn-remote/src/server/pump.rs)
- [crates/burn-remote/src/server/service/mod.rs](crates/burn-remote/src/server/service/mod.rs)
- [crates/burn-remote/src/server/session.rs](crates/burn-remote/src/server/session.rs)
- [crates/burn-remote/src/server/spawn.rs](crates/burn-remote/src/server/spawn.rs)
- [crates/burn-remote/src/server/worker.rs](crates/burn-remote/src/server/worker.rs)
- [crates/burn-remote/src/shared/buffer.rs](crates/burn-remote/src/shared/buffer.rs)
- [crates/burn-remote/src/shared/encode.rs](crates/burn-remote/src/shared/encode.rs)
- [crates/burn-remote/src/shared/mod.rs](crates/burn-remote/src/shared/mod.rs)
- [crates/burn-remote/src/shared/task.rs](crates/burn-remote/src/shared/task.rs)
- [crates/burn-remote/src/transport/iroh/link.rs](crates/burn-remote/src/transport/iroh/link.rs)
- [crates/burn-remote/src/transport/iroh/node.rs](crates/burn-remote/src/transport/iroh/node.rs)
- [crates/burn-remote/src/transport/iroh/protocol.rs](crates/burn-remote/src/transport/iroh/protocol.rs)
- [crates/burn-remote/src/transport/iroh/transfer.rs](crates/burn-remote/src/transport/iroh/transfer.rs)
- [crates/burn-remote/src/transport/link.rs](crates/burn-remote/src/transport/link.rs)
- [crates/burn-remote/src/transport/message.rs](crates/burn-remote/src/transport/message.rs)
- [crates/burn-remote/tests/iroh.rs](crates/burn-remote/tests/iroh.rs)
- [crates/burn-remote/tests/websocket.rs](crates/burn-remote/tests/websocket.rs)
- [crates/burn-router/src/backend.rs](crates/burn-router/src/backend.rs)
- [crates/burn-router/src/bridge/base.rs](crates/burn-router/src/bridge/base.rs)
- [crates/burn-router/src/channel/base.rs](crates/burn-router/src/channel/base.rs)
- [crates/burn-router/src/client/base.rs](crates/burn-router/src/client/base.rs)
- [crates/burn-router/src/interpreter.rs](crates/burn-router/src/interpreter.rs)
- [crates/burn-shard/src/backend/channel.rs](crates/burn-shard/src/backend/channel.rs)

</details>



## Purpose and Scope

This document covers advanced backend composition and distributed execution patterns in Burn, specifically focusing on three components:
1. **Router Backend (`burn-router`)**: Facilitates multi-backend routing, fallback strategies, and operation dispatch across heterogeneous backends [crates/burn-router/Cargo.toml:1-28](), [crates/burn-router/src/client/base.rs:20-42]().
2. **Group Backend (`burn-group`)**: Implements collective and multi-device backend composition for parallel execution across multiple devices.
3. **Remote Backend (`burn-remote`)**: Enables executing tensor operations on remote compute resources over a network [crates/burn-remote/Cargo.toml:1-12]().

`burn-remote` supports two primary transport architectures:
- **WebSocket**: Client-server transport over TCP/IP for unencrypted or trusted networks [crates/burn-remote/Cargo.toml:39-45]().
- **Iroh P2P**: Peer-to-peer transport using the Iroh protocol providing authenticated QUIC connections, encrypted streams, and peer identities for efficient cross-peer tensor movement [crates/burn-remote/Cargo.toml:38](), [crates/burn-remote/tests/iroh.rs:29-64]().

These systems integrate networking primitives from `burn-communication`, telemetry probes [crates/burn-remote/tests/iroh.rs:51-64](), the intermediate representation system (`burn-ir`), and are showcased in example projects such as `p2p-remote-training` and `remote-inference-web`.

Sources: [crates/burn-remote/Cargo.toml:1-46](), [crates/burn-remote/tests/iroh.rs:29-64](), [crates/burn-router/Cargo.toml:1-28](), [crates/burn-router/src/client/base.rs:20-42]()

---

## Router Backend (`burn-router`)

The Router backend (`burn-router`) implements multi-backend routing and dispatch, enabling operations on tensors across heterogeneous device and backend types [crates/burn-router/Cargo.toml:7](), [crates/burn-router/src/client/base.rs:20-42]().

### Multi-Backend Composition Pattern

`BackendRouter<R>` acts as the central router struct implementing backend traits by translating tensor operations into `OperationIr` instructions and dispatching them via a `RouterClient` implementation [crates/burn-router/src/client/base.rs:20-42](). The router tracks `RouterTensor` handles that reference the client for dispatch or route resolution [crates/burn-router/src/client/base.rs:1-2]() [crates/burn-router/src/client/base.rs:38-42]().

At runtime, the router maintains one or more `RouterClient` handles corresponding to physical backends, local devices, or remote clients [crates/burn-router/src/client/base.rs:20-42]().

### Diagram: Router Architecture Mapping

Title: Router Architecture Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserCode["Model Training Code"]
        RoutingLayer["Multi-Backend Router"]
    end

    subgraph "Code Entity Space"
        ModelStruct["Model<BackendRouter<R>>"]
        BackendRouter["BackendRouter<R>"]
        RouterClient["RouterClient trait"]
        RemoteClient["RemoteClient struct"]
        OperationIr["OperationIr struct"]
    end

    UserCode --> ModelStruct
    RoutingLayer --> BackendRouter
    ModelStruct --> BackendRouter
    BackendRouter --> RouterClient
    RouterClient -.-> RemoteClient
    RemoteClient -->|register_op| OperationIr
```
*Figure 1: Bridging high-level user models to the `BackendRouter` and `RouterClient` code entities.*

Sources: [crates/burn-router/Cargo.toml:1-28](), [crates/burn-router/src/client/base.rs:1-42]()

### Key Router Types and Traits

| Type | Role | Code Location |
|------|------|---------------|
| `RouterClient` | Trait defining the client-side API to submit operations and manage tensors remotely or across backends | `burn_router::RouterClient` [crates/burn-router/src/client/base.rs:23-42]() |
| `RouterTensor` | Tensor handle that references a `RouterClient` for lifecycle and operations | `burn_router::RouterTensor` [crates/burn-router/src/client/base.rs:1-2]() |
| `TensorInterpreter` | Executes IR graphs on underlying backends by consuming `OperationIr` | `burn_router::TensorInterpreter` [crates/burn-router/src/interpreter.rs:61-67]() |

Sources: [crates/burn-router/Cargo.toml:1-28](), [crates/burn-router/src/client/base.rs:1-2](), [crates/burn-router/src/client/base.rs:23-42](), [crates/burn-router/src/interpreter.rs:61-67]()

---

## Group Backend (`burn-group`)

The group backend (`burn-group`) coordinates multi-device and collective operations across multiple backend instances. It allows tensors to be split, broadcast, reduced, or gathered across a collection of local or logical devices.

### Collective Execution and Plans

The group backend manages communication plans and execution synchronization across devices. It uses execution planners to sequence collective primitives like all-reduce, reduce, and broadcast across member backends. Tensors participating in group execution are wrapped with group-aware metadata, and the group interpreter coordinates state transitions across member devices [crates/burn-router/src/interpreter.rs:61-153]().

Sources: [crates/burn-router/src/interpreter.rs:61-153]()

---

## Remote Backend Architecture (`burn-remote`)

The Remote backend (`burn-remote`) extends the router pattern to perform distributed execution by dispatching tensor operations over a network transport to a remote server hosting Burn compute devices [crates/burn-remote/Cargo.toml:4-8]().

Operations are serialized as `OperationIr` and streamed as `Task` messages over a session managed by the remote transport protocol [crates/burn-remote/src/shared/task.rs:159-166](). The remote server executes operations on its local device backend via `TensorInterpreter` and returns results asynchronously [crates/burn-router/src/interpreter.rs:61-67](), [crates/burn-remote/src/client/runner.rs:23-42]().

### Diagram: Remote Execution Architecture

Title: Remote Execution Architecture
```mermaid
graph TB
    subgraph "Natural Language Space"
        ClientDevice["Remote Device Proxy"]
        RemoteServer["Compute Server"]
    end

    subgraph "Code Entity Space"
        RemoteDeviceStruct["RemoteDevice struct"]
        RemoteClient["RemoteClient struct"]
        DriveSession["drive_session function"]
        SessionHandler["SessionHandler struct"]
        TensorInterpreter["TensorInterpreter struct"]
    end

    ClientDevice --> RemoteDeviceStruct
    RemoteDeviceStruct --> RemoteClient
    RemoteClient -->|stream tasks| DriveSession
    DriveSession --> SessionHandler
    SessionHandler --> TensorInterpreter
```
*Figure 2: Mapping abstract client and server roles to concrete types in `burn-remote`.*

Sources: [crates/burn-remote/src/client/runner.rs:23-42](), [crates/burn-remote/src/shared/task.rs:159-166](), [crates/burn-router/src/interpreter.rs:61-67]()

### Transports: WebSocket and Iroh P2P

- **WebSocket Transport (`websocket`)**: Utilizes `WebSocketTransport` over TCP/IP connections, enabling integration with web browsers and standard servers [crates/burn-remote/Cargo.toml:39-45](), [crates/burn-remote/tests/websocket.rs:81-87]().
- **Iroh P2P Transport (`iroh`)**: Built on Iroh `Endpoint` nodes using `BURN_REMOTE_ALPN` to establish authenticated, encrypted, and multiplexed QUIC streams with peer discovery [crates/burn-remote/Cargo.toml:38](), [crates/burn-remote/tests/iroh.rs:29-64]().

Sources: [crates/burn-remote/Cargo.toml:38-45](), [crates/burn-remote/src/client/runner.rs:20-70](), [crates/burn-remote/src/shared/task.rs:159-166](), [crates/burn-remote/tests/iroh.rs:29-64](), [crates/burn-remote/tests/websocket.rs:81-87]()

---

## Session Management and Worker Threads

On the server side, `BackendServer` and session handlers coordinate isolated execution environments [crates/burn-remote/src/client/service.rs:84-127](). Each session runs on a dedicated worker thread, processing incoming tasks in global submission order to guarantee correct execution semantics across streams [crates/burn-remote/src/client/runner.rs:19-29]().

The transport-agnostic pump function `drive_session` manages the duplex link lifecycle: parsing the `SessionInit` handshake, executing authorization callbacks, transmitting device settings, and concurrently forwarding tasks and responses [crates/burn-remote/src/shared/task.rs:171-181]().

Sources: [crates/burn-remote/src/client/runner.rs:19-29](), [crates/burn-remote/src/client/service.rs:84-127](), [crates/burn-remote/src/shared/task.rs:171-181]()

---

## Tensor Transfers and Communication

Remote tensor communication supports efficient data exchanges across nodes:
- **P2P Transfer:** Nodes exchange tensor data protected by `TransferCapability` tokens for secure authorized downloads [crates/burn-remote/src/shared/task.rs:109-118]().
- **Same-Host Transfer:** Uses local communication service primitives for zero-copy rendezvous points between sessions hosted on the same physical server.

Transports are unified under `burn-communication`, where WebSocket implementations handle TCP streams and Iroh implementations use `BURN_REMOTE_ALPN` for encrypted QUIC streams [crates/burn-remote/Cargo.toml:39-45](), [crates/burn-remote/tests/iroh.rs:61-64](), [crates/burn-remote/tests/websocket.rs:81-87]().

Sources: [crates/burn-remote/Cargo.toml:39-45](), [crates/burn-remote/src/shared/task.rs:109-118](), [crates/burn-remote/tests/iroh.rs:61-64](), [crates/burn-remote/tests/websocket.rs:81-87]()

---

## Telemetry and Fusion

- **Telemetry (`burn-remote::telemetry`)**: `TelemetryProbe` and `TelemetryLogger` record execution events, operation classes, and session lifecycles for diagnostics and monitoring [crates/burn-remote/src/client/service.rs:113-115](), [crates/burn-remote/tests/iroh.rs:51-64]().
- **Fusion Curation (`fusion` feature)**: When the `fusion` feature is enabled, `burn-remote` wraps backend logic to cache recurring operation groups on the server and invoke them by ID [crates/burn-remote/Cargo.toml:29-30]().

Sources: [crates/burn-remote/Cargo.toml:29-30](), [crates/burn-remote/src/client/service.rs:113-115](), [crates/burn-remote/tests/iroh.rs:51-64]()

---

## Summary of Crates and Examples

| Crate / Example | Role / Characteristics |
|-----------------|------------------------|
| `burn-router` | Multi-backend routing logic, `BackendRouter`, and `RouterClient` [crates/burn-router/src/client/base.rs:20-42]() |
| `burn-group` | Collective and multi-device backend coordination |
| `burn-remote` | Remote execution server/client infrastructure and protocol handling [crates/burn-remote/Cargo.toml:1-12]() |
| `burn-communication` | Underlying networking, websocket data services, and transport primitives [crates/burn-remote/Cargo.toml:39-45]() |
| `p2p-remote-training` | Example demonstrating distributed multi-peer training using Iroh P2P transport [crates/burn-remote/tests/iroh.rs:1-10]() |
| `remote-inference-web` | Example demonstrating web browser inference over WebSocket connections [crates/burn-remote/tests/websocket.rs:1-15]() |

Sources: [crates/burn-remote/Cargo.toml:1-45](), [crates/burn-router/src/client/base.rs:20-42](), [crates/burn-remote/tests/iroh.rs:1-10](), [crates/burn-remote/tests/websocket.rs:1-15]()

---

# Page: Sharded Tensor Parallelism

# Sharded Tensor Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/burn-backend/src/backend/ops/collective.rs](crates/burn-backend/src/backend/ops/collective.rs)
- [crates/burn-core/src/lib.rs](crates/burn-core/src/lib.rs)
- [crates/burn-core/src/module/base.rs](crates/burn-core/src/module/base.rs)
- [crates/burn-core/src/module/param/base.rs](crates/burn-core/src/module/param/base.rs)
- [crates/burn-core/src/module/param/tensor.rs](crates/burn-core/src/module/param/tensor.rs)
- [crates/burn-core/src/store/mod.rs](crates/burn-core/src/store/mod.rs)
- [crates/burn-dispatch/src/shard.rs](crates/burn-dispatch/src/shard.rs)
- [crates/burn-shard/src/backend/classify.rs](crates/burn-shard/src/backend/classify.rs)
- [crates/burn-shard/src/backend/client.rs](crates/burn-shard/src/backend/client.rs)
- [crates/burn-shard/src/backend/device.rs](crates/burn-shard/src/backend/device.rs)
- [crates/burn-shard/src/backend/interpreter.rs](crates/burn-shard/src/backend/interpreter.rs)
- [crates/burn-shard/src/backend/mod.rs](crates/burn-shard/src/backend/mod.rs)
- [crates/burn-shard/src/backend/plan.rs](crates/burn-shard/src/backend/plan.rs)
- [crates/burn-shard/src/backend/tensor.rs](crates/burn-shard/src/backend/tensor.rs)
- [crates/burn-shard/src/kind.rs](crates/burn-shard/src/kind.rs)
- [crates/burn-shard/src/lib.rs](crates/burn-shard/src/lib.rs)
- [crates/burn-shard/src/resharding.rs](crates/burn-shard/src/resharding.rs)
- [crates/burn-shard/src/rules/along_dim.rs](crates/burn-shard/src/rules/along_dim.rs)
- [crates/burn-shard/src/rules/attention.rs](crates/burn-shard/src/rules/attention.rs)
- [crates/burn-shard/src/rules/elementwise.rs](crates/burn-shard/src/rules/elementwise.rs)
- [crates/burn-shard/src/rules/layout.rs](crates/burn-shard/src/rules/layout.rs)
- [crates/burn-shard/src/rules/matmul.rs](crates/burn-shard/src/rules/matmul.rs)
- [crates/burn-shard/src/rules/reduce.rs](crates/burn-shard/src/rules/reduce.rs)
- [crates/burn-shard/src/rules/reshape.rs](crates/burn-shard/src/rules/reshape.rs)
- [crates/burn-shard/src/sharding.rs](crates/burn-shard/src/sharding.rs)
- [crates/burn-shard/tests/shard_backend.rs](crates/burn-shard/tests/shard_backend.rs)
- [crates/burn-shard/tests/tensor.rs](crates/burn-shard/tests/tensor.rs)
- [crates/burn-std/src/distributed.rs](crates/burn-std/src/distributed.rs)
- [crates/burn-tensor/src/lib.rs](crates/burn-tensor/src/lib.rs)
- [crates/burn-tensor/src/tensor/api/mod.rs](crates/burn-tensor/src/tensor/api/mod.rs)
- [crates/burn-tensor/src/tensor/api/shard.rs](crates/burn-tensor/src/tensor/api/shard.rs)

</details>



This page details the `burn-shard` crate, which provides sharded tensor parallelism capabilities across multiple compute devices in Burn. It covers sharded compute devices (`ShardedComputeDevice`), sharding plans (`OpPlan`), classification (`OpClass`), per-op sharding rules (elementwise, attention), the shard backend interpreter and client (`ShardInterpreter`, `ShardClient`), and the `Tensor` shard API.

## Sharded Compute Devices

A sharded compute device represents a collection of individual compute devices (members) that collectively process tensors. Tensors on a sharded compute device are distributed across these members according to a `Sharding` strategy.

The `ShardedComputeDevice` struct [crates/burn-shard/src/backend/device.rs:15-20]() encapsulates the configuration for such a device, including its unique ID and the list of member devices. Each member device is represented by `MemberDevice` [crates/burn-shard/src/backend/device.rs:22-26](), which stores the actual backend device and its settings.

```mermaid
graph TD
    ShardedComputeDevice["ShardedComputeDevice"] --> MemberVec["Vec<MemberDevice>"]
    MemberVec --> MemberDevice["MemberDevice"]
    MemberDevice --> Device["Backend::Device"]
    MemberDevice --> Settings["DeviceSettings"]
```
**Diagram: Sharded Compute Device Structure**

Sources: 
- [crates/burn-shard/src/backend/device.rs:15-26]()
- [crates/burn-shard/src/backend/interpreter.rs:116-116]()
- [crates/burn-shard/src/backend/client.rs:19-25]()

When a `ShardBackend` is initialized, it takes a list of member devices implementing `BackendIr` [crates/burn-shard/src/backend/interpreter.rs:116-116](). The `ShardBackend` instantiates a `ShardClient` [crates/burn-shard/src/backend/client.rs:19-25]() which manages communication with these member devices through a `DynShardInterpreter` [crates/burn-shard/src/backend/interpreter.rs:33-104]().

Sources:
- [crates/burn-shard/src/backend/device.rs:15-26]()
- [crates/burn-shard/src/backend/interpreter.rs:116-116]()
- [crates/burn-shard/src/backend/client.rs:19-25]()

## Sharding Plans and Classification

Every tensor on a sharded compute device has a `Sharding` [crates/burn-std/src/distributed.rs:10-15](), which defines how its data is distributed across member devices. Available sharding types include:
- `Replicated`: The tensor is duplicated on every member device.
- `Split { dim: usize }`: The tensor is split along dimension `dim` across member devices.
- `PartialSum`: Each member device holds a partial sum of the tensor.

Operations on sharded tensors require an `OpPlan` [crates/burn-shard/src/backend/plan.rs:15-19]() to determine input sharding requirements, output shardings, and the execution strategy. The `OpPlan` is derived from the `OpClass` [crates/burn-shard/src/backend/classify.rs:10-14]() and the current `Sharding` of inputs.

```mermaid
graph TD
    OperationIr["OperationIr"] --> OpClass["OpClass::from(op)"]
    OpClass -->|"OpClass::Kind"| TensorShardingsApply["TensorShardings::apply()"]
    OpClass -->|"OpClass::Custom"| TensorShardingsCustom["TensorShardings::custom()"]
    OpClass -->|"OpClass::Gathered"| OpPlanGathered["OpPlan::gathered()"]
    TensorShardingsApply --> OpPlan["OpPlan"]
    TensorShardingsCustom --> OpPlan
    OpPlanGathered --> OpPlan
```
**Diagram: OpPlan Generation Flow**

Sources:
- [crates/burn-shard/src/backend/plan.rs:39-52]()
- [crates/burn-shard/src/backend/classify.rs:10-14]()
- [crates/burn-shard/src/backend/shardings.rs:10-12]()
- [crates/burn-shard/src/backend/custom_ops.rs:10-12]()

The `Execution` enum [crates/burn-shard/src/backend/plan.rs:22-34]() within an `OpPlan` defines how execution proceeds:
- `EveryMember`: Each member executes the operation on local shards.
- `FirstMemberCopied`: The first member executes, and its output is copied to others (e.g., random number generation).
- `Collective`: Executed collectively across all members via custom handlers.
- `Refused`: Execution fails due to incompatible shardings.

Sources:
- [crates/burn-std/src/distributed.rs:10-15]()
- [crates/burn-shard/src/backend/plan.rs:15-19]()
- [crates/burn-shard/src/backend/classify.rs:10-14]()
- [crates/burn-shard/src/backend/plan.rs:39-52]()
- [crates/burn-shard/src/backend/plan.rs:135-139]()
- [crates/burn-shard/src/backend/plan.rs:22-34]()

## Per-Op Sharding Rules

`burn-shard` defines rules governing how operations propagate or transform shardings across inputs and outputs.

### Elementwise Operations

Elementwise operations (e.g., addition, multiplication, ReLU) use `ElementwiseRule` [crates/burn-shard/src/rules/elementwise.rs:10-12](). 
- If all inputs are `Replicated`, output is `Replicated`.
- If inputs are `Split`, they must match along the split dimension.
- Linear elementwise operations can propagate `PartialSum` shardings.

### Attention Operations

Attention operations rely on `AttentionRule` [crates/burn-shard/src/rules/attention.rs:10-12]() to handle query (Q), key (K), and value (V) tensors.
- When Q, K, and V are `Split` along the head or batch dimensions, attention proceeds without gathering.
- Incompatible shardings trigger resharding or fallback to `Gathered` execution.

Sources:
- [crates/burn-shard/src/rules/elementwise.rs:10-12]()
- [crates/burn-shard/src/rules/elementwise.rs:14-14]()
- [crates/burn-shard/src/rules/attention.rs:10-12]()
- [crates/burn-shard/src/rules/attention.rs:14-14]()

## The Shard Backend Interpreter and Client

`burn-shard` implements `ShardBackend` as a decorator over underlying backends, utilizing a client-interpreter architecture.

### ShardClient

`ShardClient` [crates/burn-shard/src/backend/client.rs:19-25]() implements `RouterClient` [crates/burn-shard/src/backend/client.rs:96-96](), acting as the primary entry point for tensor operations on sharded devices. It delegates execution to an `Arc<Mutex<dyn DynShardInterpreter>>` [crates/burn-shard/src/backend/client.rs:21-21]().

### DynShardInterpreter and ShardInterpreter

`DynShardInterpreter` [crates/burn-shard/src/backend/interpreter.rs:33-104]() defines the interpreter interface, implemented concretely by `ShardInterpreter<B>` [crates/burn-shard/src/backend/interpreter.rs:116-124]().

```mermaid
graph TD
    ShardClient["ShardClient"] --> DynShardInterpreter["Arc<Mutex<dyn DynShardInterpreter>>"]
    DynShardInterpreter --> ShardInterpreter["ShardInterpreter<B>"]
    ShardInterpreter --> TensorInterpreter["Vec<TensorInterpreter<B>>"]
    ShardInterpreter --> Shardings["Shardings"]
    ShardInterpreter --> CollectiveRegistry["CollectiveOpRegistry<B>"]
    ShardInterpreter --> CustomOpRules["CustomOpRuleMap"]
```
**Diagram: Shard Backend Client-Interpreter Architecture**

Sources:
- [crates/burn-shard/src/backend/client.rs:19-25]()
- [crates/burn-shard/src/backend/client.rs:96-96]()
- [crates/burn-shard/src/backend/interpreter.rs:33-104]()
- [crates/burn-shard/src/backend/interpreter.rs:116-124]()

When `ShardInterpreter::register_op` [crates/burn-shard/src/backend/interpreter.rs:65-65]() runs:
1. An `OpPlan` is generated [crates/burn-shard/src/backend/plan.rs:39-52]().
2. Inputs are resharded [crates/burn-shard/src/resharding.rs:10-10]() if current shardings mismatch the plan requirements.
3. Operations are dispatched according to `OpPlan::execution` [crates/burn-shard/src/backend/plan.rs:67-67]().

Sources:
- [crates/burn-shard/src/backend/client.rs:19-25]()
- [crates/burn-shard/src/backend/interpreter.rs:33-104]()
- [crates/burn-shard/src/backend/interpreter.rs:116-124]()
- [crates/burn-shard/src/backend/interpreter.rs:65-65]()
- [crates/burn-shard/src/backend/plan.rs:39-52]()
- [crates/burn-shard/src/resharding.rs:10-10]()

## The Tensor Shard API

The `burn-tensor` crate provides integration APIs for sharded tensors under the `shard` feature flag:
- `Tensor::from_shards` [crates/burn-tensor/src/tensor/api/shard.rs:16-20](): Constructs a sharded tensor from backend-specific `Shards`.
- `Tensor::sharding` [crates/burn-tensor/src/tensor/api/shard.rs:23-25](): Inspects the current `Sharding` configuration.
- `Tensor::into_shards` [crates/burn-tensor/src/tensor/api/shard.rs:28-30](): Consumes the sharded tensor to extract underlying `Shards`.
- `Tensor::num_members` [crates/burn-tensor/src/tensor/api/shard.rs:33-35](): Reports the number of participating member devices.

Sources:
- [crates/burn-tensor/src/tensor/api/shard.rs:16-20]()
- [crates/burn-tensor/src/tensor/api/shard.rs:23-25]()
- [crates/burn-tensor/src/tensor/api/shard.rs:28-30]()
- [crates/burn-tensor/src/tensor/api/shard.rs:33-35]()

---

# Page: Neural Network Layers

# Neural Network Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burn-book/src/building-blocks/module.md](burn-book/src/building-blocks/module.md)
- [crates/burn-backend-tests/tests/tensor/float/activation/mod.rs](crates/burn-backend-tests/tests/tensor/float/activation/mod.rs)
- [crates/burn-backend-tests/tests/tensor/float/activation/threshold.rs](crates/burn-backend-tests/tests/tensor/float/activation/threshold.rs)
- [crates/burn-nn/Cargo.toml](crates/burn-nn/Cargo.toml)
- [crates/burn-nn/src/activation/activation_wrapper.rs](crates/burn-nn/src/activation/activation_wrapper.rs)
- [crates/burn-nn/src/activation/mod.rs](crates/burn-nn/src/activation/mod.rs)
- [crates/burn-nn/src/activation/threshold.rs](crates/burn-nn/src/activation/threshold.rs)
- [crates/burn-nn/src/initializer.rs](crates/burn-nn/src/initializer.rs)
- [crates/burn-nn/src/lib.rs](crates/burn-nn/src/lib.rs)
- [crates/burn-nn/src/loss/mod.rs](crates/burn-nn/src/loss/mod.rs)
- [crates/burn-nn/src/modules/identity.rs](crates/burn-nn/src/modules/identity.rs)
- [crates/burn-nn/src/modules/mod.rs](crates/burn-nn/src/modules/mod.rs)
- [crates/burn-nn/src/modules/norm/normalization_wrapper.rs](crates/burn-nn/src/modules/norm/normalization_wrapper.rs)
- [crates/burn-tensor/src/tensor/activation/base.rs](crates/burn-tensor/src/tensor/activation/base.rs)
- [crates/burn/tests/initializer_memory.rs](crates/burn/tests/initializer_memory.rs)

</details>





## Purpose and Scope

This document covers the neural network layer components available in Burn's `burn-nn` crate [crates/burn-nn/src/lib.rs:1-20](). It explains the module system for composing layers, the configuration pattern for initializing them, and the comprehensive set of built-in layers including linear transformations, normalization, convolutions, pooling, recurrent networks, transformers, and loss functions [crates/burn-nn/src/modules/mod.rs:1-49]().

As a parent overview, this page introduces high-level concepts and links to detailed child pages:
- For activation function architecture and the `ActivationConfig`/`Activation` enum system, see [Activation Functions](#4.1).
- For backend-level operations that power convolution, pooling, unfold/fold, multi-head attention, cross-attention, and interpolation layers, see [Convolution, Pooling, and Attention](#4.2).
- For normalization layers (`BatchNorm`, `LayerNorm`, `GroupNorm`, `RMSNorm`, `InstanceNorm`, `LocalResponseNorm`), embedding layers, positional encoding, dropout, pixel shuffle, and transformer building blocks, see [Normalization, Embedding, and Positional Encoding](#4.3).
- For objective functions (`CrossEntropy`, `MSE`, `Huber`, `BinaryCrossEntropy`, `LpLoss`, `CTC`, `RNNT`) and recurrent modules (`LSTM`, `GRU`), see [Loss Functions](#4.4).

For information about the general Module system including the `Module` derive macro, parameter management with `Param<Tensor>`, and visitor/mapper patterns, see [Module System](#2.4).

Sources: [crates/burn-nn/src/lib.rs:1-20](), [crates/burn-nn/src/modules/mod.rs:1-49]().

## Module System for Neural Network Layers

Neural network layers in Burn are implemented using the `Module` derive macro, which transforms structs into containers of parameters and submodules [burn-book/src/building-blocks/module.md:3-31](), allowing flexible forward pass methods.

### Module Derive and Parameter Management

Parameters are typically stored as `Param<Tensor<D>>` to be trainable with unique IDs. Non-trainable tensors can be stored with disabled gradients or as plain `Tensor<D>` for constant values. This enables flexible parameter management within layers, e.g., weights and biases, learned embeddings, or fixed constants [crates/burn-nn/src/modules/norm/group.rs:45-58]().

Sources: [burn-book/src/building-blocks/module.md:3-167](), [crates/burn-nn/src/modules/norm/group.rs:45-58]().

### Layer Initialization and Composition Workflow

Layer configurations use the `Config` derive macro to declare hyperparameters and provide the `init` method for instantiating layers on devices with parameters initialized accordingly [crates/burn-nn/src/modules/norm/group.rs:16-30](). For example, `GroupNormConfig` specifies group count and epsilon, creating a `GroupNorm` module with optional affine parameters [crates/burn-nn/src/modules/norm/group.rs:77-104](). This modular approach supports easy layer composition into larger modules, such as transformer blocks and feedforward networks.

Title: Layer Initialization and Composition Flow
```mermaid
graph TB
    subgraph "User_Code"
        UserCode["GroupNormConfig"]
    end

    subgraph "Initialization"
        InitMethod["init(device)"]
        Initializer["Initializer::Ones / Zeros"]
        ModuleInstance["GroupNorm"]
    end

    subgraph "Module_Internals"
        Weights["gamma: Param<Tensor<1>>"]
        Bias["beta: Option<Param<Tensor<1>>>"]
        Forward["forward<const D: usize>"]
    end

    subgraph "Higher_Level_Composition"
        ParentModule["PositionWiseFeedForward"]
        Child1["LinearConfig::init"]
        Child2["Gelu"]
        Child3["LinearConfig::init"]
    end

    UserCode --> InitMethod
    InitMethod --> Initializer
    Initializer --> ModuleInstance

    ModuleInstance --> Weights
    ModuleInstance --> Bias
    ModuleInstance --> Forward

    ParentModule --> Child1
    ParentModule --> Child2
    ParentModule --> Child3
```

Sources: [burn-book/src/building-blocks/module.md:3-167](), [crates/burn-nn/src/modules/norm/group.rs:16-104]().

### Forward Pass Pattern

Forward passes are implemented as regular methods on modules, rather than trait implementations, allowing flexible input shapes and additional arguments [crates/burn-nn/src/modules/norm/group.rs:119-134](). For example, `GroupNorm::forward` takes a generic rank tensor and computes normalization per group of channels, honoring affine parameters if present [crates/burn-nn/src/modules/norm/group.rs:119-134]().

Sources: [crates/burn-nn/src/modules/norm/group.rs:119-134]().

## Built-in Neural Network Layers

Burn's built-in layers are organized into modules by functionality and accessed via the `burn_nn::modules` namespace [crates/burn-nn/src/modules/mod.rs:1-49]().

### General Layers

Common foundational layers include:

| Burn Layer       | Module Path            | Description                                     |
|------------------|------------------------|------------------------------------------------|
| `Linear`         | `linear::Linear`       | Fully connected linear transformation module   |
| `Embedding`      | `embedding::Embedding` | Token/feature lookup embedding table            |
| `Dropout`        | `dropout::Dropout`     | Regularization by zeroing activations           |
| `Identity`       | `identity::Identity`   | Pass-through layer (no operation)               |
| `CosineSimilarity` | `cosine_similarity::CosineSimilarity`  | Computes pairwise cosine similarity between vectors |
| `PairwiseDistance` | `pairwise_distance::PairwiseDistance`  | Computes L_p distance between input vector pairs [crates/burn-nn/src/modules/pairwise_distance.rs:30-44]() |
| `PixelShuffle`   | `pixel_shuffle::PixelShuffle`        | Rearranges tensor to upscale spatial resolution [crates/burn-nn/src/modules/pixel_shuffle.rs:24-34]() |
| `RNN`            | `rnn::Rnn`             | Recurrent network layers including LSTM and GRU |

Sources: [crates/burn-nn/src/modules/mod.rs:1-49](), [crates/burn-nn/src/modules/pairwise_distance.rs:30-44](), [crates/burn-nn/src/modules/pixel_shuffle.rs:24-34]().

### Normalization Layers

Normalization layers are bundled under the `norm` module providing various normalization techniques [crates/burn-nn/src/modules/norm/mod.rs:1-50]():

- **BatchNorm**: Normalization over a mini-batch of samples [crates/burn-nn/src/modules/norm/batch.rs]().
- **LayerNorm**: Normalization across feature dimensions of each sample [crates/burn-nn/src/modules/norm/layer.rs:31-51]().
- **GroupNorm**: Normalization by dividing channels into groups [crates/burn-nn/src/modules/norm/group.rs:32-58]().
- **InstanceNorm**: Normalization per individual sample [crates/burn-nn/src/modules/norm/instance.rs]().
- **RmsNorm**: Root Mean Square normalization over features [crates/burn-nn/src/modules/norm/rms.rs:42-61]().
- **LocalResponseNorm**: Local response normalization across neighborhoods of channels [crates/burn-nn/src/modules/norm/local_response.rs:44-67]().

These layers share a common interface using the `Module` macro and can be swapped via the `Normalization` wrapper enum [crates/burn-nn/src/modules/norm/normalization_wrapper.rs:139-160](). Initialization configs support parameters like epsilon and affine flags [crates/burn-nn/src/modules/norm/group.rs:16-30](), [crates/burn-nn/src/modules/norm/layer.rs:18-29](). For details, see [Normalization, Embedding, and Positional Encoding](#4.3).

Title: Normalization Module Hierarchy
```mermaid
graph LR
    subgraph "Normalization_Enum_System"
        NormalizationConfig["NormalizationConfig"]
        Normalization["Normalization"]
        BatchNorm["BatchNorm"]
        GroupNorm["GroupNorm"]
        InstanceNorm["InstanceNorm"]
        LayerNorm["LayerNorm"]
        RmsNorm["RmsNorm"]
        LocalResponseNorm["LocalResponseNorm"]
    end
    
    NormalizationConfig --> Normalization
    Normalization --> BatchNorm
    Normalization --> GroupNorm
    Normalization --> InstanceNorm
    Normalization --> LayerNorm
    Normalization --> RmsNorm
    Normalization --> LocalResponseNorm
```

Sources: [crates/burn-nn/src/modules/norm/mod.rs:1-50](), [crates/burn-nn/src/modules/norm/group.rs:16-58](), [crates/burn-nn/src/modules/norm/layer.rs:18-51](), [crates/burn-nn/src/modules/norm/rms.rs:14-61](), [crates/burn-nn/src/modules/norm/local_response.rs:9-67](), [crates/burn-nn/src/modules/norm/normalization_wrapper.rs:139-160]().

### Convolution, Pooling, and Interpolation Layers

Spatial feature extraction layers include a variety of convolution and pooling modules:

- **Convolution Modules**: Support for 1D, 2D, 3D convolutions, including regular, deformable, and transposed convolutions [crates/burn-nn/src/modules/conv/]().
- **Pooling Modules**: Max/average pooling layers for downsampling [crates/burn-nn/src/modules/pool/]().
- **Interpolation Modules**: Upsampling via nearest, bilinear, bicubic strategies [crates/burn-nn/src/modules/interpolate/]().
- **Unfold and Fold layers**: Facilitating sliding windows extraction and reconstruction [crates/burn-nn/src/modules/fold/](), [crates/burn-nn/src/modules/unfold/]().

For in-depth explanations, refer to [Convolution, Pooling, and Attention](#4.2).

Sources: [crates/burn-nn/src/modules/mod.rs:7-18]().

### Loss Functions and Recurrent Layers

Burn provides a suite of loss functions to support supervised learning objectives:

| Loss Category   | Examples                                |
|-----------------|---------------------------------------|
| Regression      | `MSELoss`, `HuberLoss`, `LpLoss`      |
| Classification  | `CrossEntropyLoss`, `BinaryCrossEntropyLoss` |
| Sequence        | `CTCLoss`, `RNNTLoss`                  |
| Ranking         | Margin and distance losses            |

Recurrent layers such as LSTM and GRU are implemented as submodules in the recurrent module folder (`rnn`) and are commonly used in sequence modeling tasks [crates/burn-nn/src/modules/rnn/]().

For details, see [Loss Functions](#4.4).

Sources: [crates/burn-nn/src/lib.rs:1-20](), [crates/burn-nn/src/modules/mod.rs:29]().

### Activation Functions

Activation functions are encapsulated in a dedicated module supporting runtime selection using the `ActivationConfig` and `Activation` enum system [crates/burn-nn/src/activation/activation_wrapper.rs:15-180](). Core activations include `ReLU`, `GELU`, `PReLU`, and others.

For a detailed description, see [Activation Functions](#4.1).

Sources: [crates/burn-nn/src/modules/mod.rs:1-49](), [crates/burn-nn/src/activation/activation_wrapper.rs:15-180]().

---

## Summary Diagrams: Neural Network Layers to Code Entities

Title: Mapping Neural Network Concepts to burn-nn Code Entities
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        LinearConcept["Linear Transformation"]
        EmbeddingConcept["Embedding Lookup"]
        ConvPoolConcept["Convolutions and Pooling"]
        NormConcept["Normalization"]
        ActivationConcept["Activation Functions"]
        LossConcept["Loss Functions"]
    end

    subgraph "CodeEntitySpace"
        LinearStruct["burn_nn::modules::linear::Linear"]
        EmbeddingStruct["burn_nn::modules::embedding::Embedding"]
        ConvModule["burn_nn::modules::conv"]
        PoolModule["burn_nn::modules::pool"]
        NormModule["burn_nn::modules::norm::LayerNorm"]
        GroupNormStruct["burn_nn::modules::norm::GroupNorm"]
        RmsNormStruct["burn_nn::modules::norm::RmsNorm"]
        ActivationModule["burn_nn::modules::activation"]
        LossModule["burn_nn::loss"]
    end

    LinearConcept --> LinearStruct
    EmbeddingConcept --> EmbeddingStruct
    ConvPoolConcept --> ConvModule
    ConvPoolConcept --> PoolModule
    NormConcept --> NormModule
    NormConcept --> GroupNormStruct
    NormConcept --> RmsNormStruct
    ActivationConcept --> ActivationModule
    LossConcept --> LossModule
```

Title: Mapping Layer Components to Backend Module Operations
```mermaid
graph TD
    subgraph "LayerAPI"
        ConvLayer["burn_nn::modules::conv::Conv2d"]
        AttnLayer["burn_nn::modules::transformer::MultiHeadAttention"]
        NormLayer["burn_nn::modules::norm::BatchNorm"]
    end

    subgraph "BackendOps"
        ModuleOpsTrait["burn_backend::ops::ModuleOps"]
        Conv2dOp["ModuleOps::conv2d"]
        AttentionOp["ModuleOps::attention_with_logsumexp"]
        BatchNormOp["ModuleOps::batch_norm_train"]
    end

    ConvLayer --> ModuleOpsTrait
    AttnLayer --> ModuleOpsTrait
    NormLayer --> ModuleOpsTrait

    ModuleOpsTrait --> Conv2dOp
    ModuleOpsTrait --> AttentionOp
    ModuleOpsTrait --> BatchNormOp
```

Sources: [crates/burn-nn/src/modules/mod.rs:1-49](), [crates/burn-nn/src/modules/norm/group.rs:32-58]()

---

# Page: Activation Functions

# Activation Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burn-book/src/building-blocks/module.md](burn-book/src/building-blocks/module.md)
- [crates/burn-backend-tests/tests/autodiff/relu.rs](crates/burn-backend-tests/tests/autodiff/relu.rs)
- [crates/burn-backend-tests/tests/tensor/bool/ops/comparison.rs](crates/burn-backend-tests/tests/tensor/bool/ops/comparison.rs)
- [crates/burn-backend-tests/tests/tensor/bool/ops/expand.rs](crates/burn-backend-tests/tests/tensor/bool/ops/expand.rs)
- [crates/burn-backend-tests/tests/tensor/bool/ops/logical.rs](crates/burn-backend-tests/tests/tensor/bool/ops/logical.rs)
- [crates/burn-backend-tests/tests/tensor/float/activation/gelu.rs](crates/burn-backend-tests/tests/tensor/float/activation/gelu.rs)
- [crates/burn-backend-tests/tests/tensor/float/activation/leaky_relu.rs](crates/burn-backend-tests/tests/tensor/float/activation/leaky_relu.rs)
- [crates/burn-backend-tests/tests/tensor/float/activation/mod.rs](crates/burn-backend-tests/tests/tensor/float/activation/mod.rs)
- [crates/burn-backend-tests/tests/tensor/float/activation/relu.rs](crates/burn-backend-tests/tests/tensor/float/activation/relu.rs)
- [crates/burn-backend-tests/tests/tensor/float/activation/sigmoid.rs](crates/burn-backend-tests/tests/tensor/float/activation/sigmoid.rs)
- [crates/burn-backend-tests/tests/tensor/float/activation/threshold.rs](crates/burn-backend-tests/tests/tensor/float/activation/threshold.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/abs.rs](crates/burn-backend-tests/tests/tensor/float/ops/abs.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/clamp.rs](crates/burn-backend-tests/tests/tensor/float/ops/clamp.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/recip.rs](crates/burn-backend-tests/tests/tensor/float/ops/recip.rs)
- [crates/burn-backend-tests/tests/tensor/int/ops/remainder.rs](crates/burn-backend-tests/tests/tensor/int/ops/remainder.rs)
- [crates/burn-cubecl/src/kernel/clamp.rs](crates/burn-cubecl/src/kernel/clamp.rs)
- [crates/burn-nn/Cargo.toml](crates/burn-nn/Cargo.toml)
- [crates/burn-nn/src/activation/activation_wrapper.rs](crates/burn-nn/src/activation/activation_wrapper.rs)
- [crates/burn-nn/src/activation/mod.rs](crates/burn-nn/src/activation/mod.rs)
- [crates/burn-nn/src/activation/threshold.rs](crates/burn-nn/src/activation/threshold.rs)
- [crates/burn-nn/src/initializer.rs](crates/burn-nn/src/initializer.rs)
- [crates/burn-nn/src/lib.rs](crates/burn-nn/src/lib.rs)
- [crates/burn-nn/src/loss/mod.rs](crates/burn-nn/src/loss/mod.rs)
- [crates/burn-nn/src/modules/identity.rs](crates/burn-nn/src/modules/identity.rs)
- [crates/burn-nn/src/modules/mod.rs](crates/burn-nn/src/modules/mod.rs)
- [crates/burn-nn/src/modules/norm/normalization_wrapper.rs](crates/burn-nn/src/modules/norm/normalization_wrapper.rs)
- [crates/burn-tensor/src/tensor/activation/base.rs](crates/burn-tensor/src/tensor/activation/base.rs)
- [crates/burn/tests/initializer_memory.rs](crates/burn/tests/initializer_memory.rs)

</details>



This page covers the activation function architecture in `burn-nn` and `burn-tensor`, detailing the `ActivationConfig` and `Activation` enum system, the functional API in `burn-tensor`, specific implementations, and backend integration.

Sources: [crates/burn-nn/src/lib.rs:1-40](), [crates/burn-nn/src/activation/mod.rs:1-84]()

---

## Three-Layer Architecture

Burn provides activation functions through a robust three-layer architecture that enables flexible usage from low-level functional operations on tensors to high-level configurable modules with runtime polymorphism. This architecture integrates:

- Layer 1: **Functional API** in `burn-tensor` (`[crates/burn-tensor/src/tensor/activation/base.rs]()`) — pure functions operating on tensors, delegating to backend operations.
- Layer 2: **Module Wrappers** in `burn-nn` (`[crates/burn-nn/src/activation/mod.rs]()`) — `Module` structs wrapping activations with configuration support.
- Layer 3: **Runtime Polymorphism** with `ActivationConfig` and `Activation` enums allowing runtime selection via config (`[crates/burn-nn/src/activation/activation_wrapper.rs]()`).

### Diagram: Activation Function System Architecture (Code Entity Mapping)

```mermaid
graph TB
    subgraph Layer3["Layer 3: Runtime Polymorphism"]
        ActivationConfig["ActivationConfig"]
        ActivationEnum["Activation"]
    end
    
    subgraph Layer2["Layer 2: Module Wrappers"]
        GeluMod["Gelu"]
        SeluMod["Selu"]
        CeluMod["Celu"]
        PReluMod["PRelu"]
        LeakyReluMod["LeakyRelu"]
        ReluMod["Relu"]
    end
    
    subgraph Layer1["Layer 1: Functional API"]
        gelu_fn["gelu() in crates/burn-tensor/src/tensor/activation/base.rs"]
        selu_fn["selu() in crates/burn-tensor/src/tensor/activation/base.rs"]
        celu_fn["celu() in crates/burn-tensor/src/tensor/activation/base.rs"]
        prelu_fn["prelu() in crates/burn-tensor/src/tensor/activation/base.rs"]
        leaky_relu_fn["leaky_relu() in crates/burn-tensor/src/tensor/activation/base.rs"]
        relu_fn["relu() in crates/burn-tensor/src/tensor/activation/base.rs"]
    end
    
    subgraph Backend["Backend Trait"]
        ActivationOps["ActivationOps trait in burn-backend"]
    end
    
    ActivationConfig -->|"init()"| ActivationEnum
    ActivationEnum -->|"match variants"| GeluMod
    ActivationEnum -->|"match variants"| PReluMod
    
    GeluMod -->|"forward()"| gelu_fn
    SeluMod -->|"forward()"| selu_fn
    CeluMod -->|"forward()"| celu_fn
    PReluMod -->|"forward()"| prelu_fn
    LeakyReluMod -->|"forward()"| leaky_relu_fn
    ReluMod -->|"forward()"| relu_fn
    
    gelu_fn --> ActivationOps
    prelu_fn --> ActivationOps
    leaky_relu_fn --> ActivationOps
```

Sources: [crates/burn-tensor/src/tensor/activation/base.rs:1-191](), [crates/burn-nn/src/activation/activation_wrapper.rs:16-171](), [crates/burn-nn/src/activation/mod.rs:1-84]()

---

## Layer 1: Functional API (`burn-tensor`)

At the foundational level, `burn-tensor` exposes stateless functions that operate directly on `Tensor<D>` types. These functions are effectively pure operations delegating to the backend implementations (`ActivationOps` trait) for hardware acceleration.

### Examples of Stateless Activation Functions

| Function         | Mathematical Expression                                          | Reference                                    |
|------------------|----------------------------------------------------------------|----------------------------------------------|
| `relu`           | \( \max(0, x) \)                                               | [crates/burn-tensor/src/tensor/activation/base.rs:13-16]()   |
| `gelu`           | \( x \cdot \Phi(x) \), where \(\Phi\) is the Gaussian CDF      | [crates/burn-tensor/src/tensor/activation/base.rs:93-95]()   |
| `gelu_approximate`| \( \frac{x}{2} \left(1 + \tanh \left( \sqrt{\frac{2}{\pi}}(x + 0.044715 x^3) \right) \right) \) | [crates/burn-tensor/src/tensor/activation/base.rs:112-121]()|
| `relu6`          | \( \min(\max(0, x), 6) \)                                     | [crates/burn-tensor/src/tensor/activation/base.rs:38-40]()   |
| `tanhshrink`     | \( x - \tanh(x) \)                                             | [crates/burn-tensor/src/tensor/activation/base.rs:29-31]()   |
| `hardtanh`       | \( \text{clamp}(x, \text{min_val}, \text{max_val}) \)          | [crates/burn-tensor/src/tensor/activation/base.rs:22-24]()   |

### Parameterized and Dimension-Aware Functions

Some activation functions require parameters or operate along specific dimensions:

| Function         | Parameters                      | Description & Reference                                   |
|------------------|--------------------------------|----------------------------------------------------------|
| `leaky_relu`     | `negative_slope: f64`           | Negative slope multiplier for \(x < 0\) [crates/burn-tensor/src/tensor/activation/base.rs:66-68]() |
| `prelu`          | `alpha: Tensor<1>`              | Learnable slope parameters per channel [crates/burn-tensor/src/tensor/activation/base.rs:148-168]()|
| `softmax`        | `dim: impl AsIndex`             | Softmax along a given dimension [crates/burn-tensor/src/tensor/activation/base.rs:188-191]()       |
| `softmin`        | `dim: impl AsIndex`             | Softmin (negative softmax) [crates/burn-tensor/src/tensor/activation/base.rs:211-214]()            |

Functions generally validate input shapes and raise panics if dimensions mismatch.

Sources: [crates/burn-tensor/src/tensor/activation/base.rs:1-214](), [crates/burn-backend-tests/tests/tensor/float/activation/mod.rs:1-27]()

---

## Layer 2: Module Wrappers (`burn-nn`)

`burn-nn` exposes each activation as a `Module` wrapper (`[crates/burn-nn/src/activation/mod.rs]()`), enabling integration with the module system supporting parameter management, configuration, and composability.

### Module Pattern

Most activation modules consist of:
- A `Config` struct deriving `Config` for declarative configuration.
- A `Module` struct implementing the forward pass.
- Conversion from configuration to instantiated module.
- Support for `ModuleDisplay` for pretty printing.

### Diagram: Code-to-Entity Mapping for Activation Modules

```mermaid
graph LR
    subgraph Code_Entities["Code Entities"]
        SoftplusConfig["SoftplusConfig"]
        SoftplusMod["Softplus"]
        PReluMod["PRelu"]
        RReluMod["RRelu"]
        ActivationConfig["ActivationConfig"]
    end

    subgraph Logical_Roles["Logical Roles"]
        R_Hyper["HyperparameterContainer"]
        R_Layer["NeuralNetworkLayer"]
        R_Enum["RuntimeSelector"]
    end

    SoftplusConfig --- R_Hyper
    SoftplusMod --- R_Layer
    PReluMod --- R_Layer
    RReluMod --- R_Layer
    ActivationConfig --- R_Enum
```

Sources: [crates/burn-nn/src/activation/activation_wrapper.rs:16-78](), [crates/burn-nn/src/activation/mod.rs:25-84]()

### Selected Modules

- **Softplus**: Implements \(\frac{1}{\beta} \log(1 + e^{\beta x})\) with numerical stability thresholds.
- **RReLU**: Randomized Leaky ReLU; samples negative slope per element during training, fixed midpoint during evaluation.
- **GLU and SwiGLU**: Gated linear units that modify tensor shapes, thus outside usual trait bounds.
- **ThresholdedRelu, HardShrink, SoftShrink, Shrink**: Threshold and shrinkage modules for sparsity and robustness.
- **CELU, ELU**, etc: Exponential linear units with parameterized alpha and smoothness control.

Modules implement `forward` methods forwarding the input tensor through layer-specific logic using the functional API.

Sources: [crates/burn-nn/src/activation/mod.rs:25-84](), [crates/burn-nn/src/lib.rs:14-19]()

---

## Layer 3: Runtime Polymorphism

To support configuration-driven dynamic selection of activation functions at runtime, Burn uses two related enums (`[crates/burn-nn/src/activation/activation_wrapper.rs]()`):

- `ActivationConfig`: Derives `Config` and represents variant choices with optional parameters.
- `Activation`: Derives `Module` and wraps instantiated activation modules.

### Enum Definitions

The `ActivationConfig` enum declares variants such as `Relu`, `Gelu`, `PRelu(PReluConfig)`, etc.
The `Activation` enum contains the corresponding instantiated modules.

### Initialization Flow

`ActivationConfig::init(&self, device: &Device)` constructs concrete `Activation` modules, forwarding device references to those needing parameters:

| Config Variant                   | Instantiation Target          | Source |
|---------------------------------|------------------------------|--------|
| `Identity`                      | `Identity`                   | [crates/burn-nn/src/activation/activation_wrapper.rs:150-151]() |
| `Relu`                         | `Relu`                       | [crates/burn-nn/src/activation/activation_wrapper.rs:151]() |
| `LeakyRelu(conf)`              | `LeakyRelu`                  | [crates/burn-nn/src/activation/activation_wrapper.rs:152]() |
| `Gelu`                        | `Gelu`                       | [crates/burn-nn/src/activation/activation_wrapper.rs:153]() |
| `GeluApproximate`              | `Gelu::new_approximate()`    | [crates/burn-nn/src/activation/activation_wrapper.rs:154]() |
| `PRelu(conf)`                  | `PRelu::init(device)`        | [crates/burn-nn/src/activation/activation_wrapper.rs:155]() |
| `SwiGlu(conf)`                 | `SwiGlu::init(device)`       | [crates/burn-nn/src/activation/activation_wrapper.rs:156]() |
| `Softplus(conf)`               | `Softplus::init()`           | [crates/burn-nn/src/activation/activation_wrapper.rs:159]() |

Sources: [crates/burn-nn/src/activation/activation_wrapper.rs:146-172]()

### Runtime Dispatch at Forward Pass

The `Activation` enum implements `Module` with a `forward` method that matches on the variant and delegates to the wrapped module's forward pass.

### Diagram: Runtime Dispatch Flow (Code Entity Mapping)

```mermaid
graph TD
    User["User Module Forward Pass"]
    Wrapper["Activation enum in crates/burn-nn/src/activation/activation_wrapper.rs"]
    
    subgraph Variants["Activation Variants"]
        Activation_Relu["Activation::Relu"]
        Activation_Gelu["Activation::Gelu"]
        Activation_Softplus["Activation::Softplus"]
    end

    subgraph Methods["Target Module Forward Calls"]
        Relu_forward["Relu::forward"]
        Softplus_forward["Softplus::forward"]
    end

    User -->|"forward()"| Wrapper
    Wrapper -->|"match activation variant"| Variants
    Activation_Relu -->|"delegates to"| Relu_forward
    Activation_Softplus -->|"delegates to"| Softplus_forward
```

Sources: [crates/burn-nn/src/activation/activation_wrapper.rs:174-237]()

---

## Backend Implementation and Testing

Backends implement the low-level mechanics of activation functions via backend traits, which the functional API calls.

### Verification and Tests

The `burn-backend-tests` crate (`[crates/burn-backend-tests/tests/tensor/float/activation/mod.rs]()`) provides comprehensive tests validating activations across backends:
- Checks for correct value propagation, including NaNs (`[crates/burn-backend-tests/tests/tensor/float/ops/clamp.rs:83-104]()`).
- Gradient correctness across element-wise and parametric activations.
- Shape validation.

Sources: [crates/burn-backend-tests/tests/tensor/float/activation/mod.rs:1-27](), [crates/burn-backend-tests/tests/tensor/float/ops/clamp.rs:1-209]()

---

# Summary

The Burn activation function system provides a layered approach that balances ease of use, configurability, and extensibility by combining a low-level tensor operation API, high-level configurable `Module` structs, and dynamic runtime polymorphism through enum wrappers.

---

# Page: Convolution, Pooling, and Attention

# Convolution, Pooling, and Attention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/burn-autodiff/src/ops/module.rs](crates/burn-autodiff/src/ops/module.rs)
- [crates/burn-backend-tests/tests/autodiff/conv3d.rs](crates/burn-backend-tests/tests/autodiff/conv3d.rs)
- [crates/burn-backend-tests/tests/tensor/float/module/attention.rs](crates/burn-backend-tests/tests/tensor/float/module/attention.rs)
- [crates/burn-backend-tests/tests/tensor/float/module/maxpool3d.rs](crates/burn-backend-tests/tests/tensor/float/module/maxpool3d.rs)
- [crates/burn-backend/src/backend/ops/modules/attention.rs](crates/burn-backend/src/backend/ops/modules/attention.rs)
- [crates/burn-backend/src/backend/ops/modules/base.rs](crates/burn-backend/src/backend/ops/modules/base.rs)
- [crates/burn-cubecl/src/kernel/attention/base.rs](crates/burn-cubecl/src/kernel/attention/base.rs)
- [crates/burn-cubecl/src/ops/module.rs](crates/burn-cubecl/src/ops/module.rs)
- [crates/burn-dispatch/src/ops/module.rs](crates/burn-dispatch/src/ops/module.rs)
- [crates/burn-flex/src/ops/attention.rs](crates/burn-flex/src/ops/attention.rs)
- [crates/burn-fusion/src/ops/module.rs](crates/burn-fusion/src/ops/module.rs)
- [crates/burn-fusion/src/stream/context.rs](crates/burn-fusion/src/stream/context.rs)
- [crates/burn-ir/src/builder.rs](crates/burn-ir/src/builder.rs)
- [crates/burn-ir/src/operation.rs](crates/burn-ir/src/operation.rs)
- [crates/burn-nn/src/activation/gelu.rs](crates/burn-nn/src/activation/gelu.rs)
- [crates/burn-nn/src/modules/attention/mha.rs](crates/burn-nn/src/modules/attention/mha.rs)
- [crates/burn-nn/src/modules/attention/mha_cache_tests.rs](crates/burn-nn/src/modules/attention/mha_cache_tests.rs)
- [crates/burn-nn/src/modules/conv/conv1d.rs](crates/burn-nn/src/modules/conv/conv1d.rs)
- [crates/burn-nn/src/modules/conv/conv2d.rs](crates/burn-nn/src/modules/conv/conv2d.rs)
- [crates/burn-nn/src/modules/conv/conv3d.rs](crates/burn-nn/src/modules/conv/conv3d.rs)
- [crates/burn-nn/src/modules/conv/deform_conv2d.rs](crates/burn-nn/src/modules/conv/deform_conv2d.rs)
- [crates/burn-nn/src/modules/pool/avg_pool1d.rs](crates/burn-nn/src/modules/pool/avg_pool1d.rs)
- [crates/burn-nn/src/modules/pool/avg_pool2d.rs](crates/burn-nn/src/modules/pool/avg_pool2d.rs)
- [crates/burn-nn/src/modules/pool/avg_pool3d.rs](crates/burn-nn/src/modules/pool/avg_pool3d.rs)
- [crates/burn-nn/src/modules/pool/max_pool1d.rs](crates/burn-nn/src/modules/pool/max_pool1d.rs)
- [crates/burn-nn/src/modules/pool/max_pool2d.rs](crates/burn-nn/src/modules/pool/max_pool2d.rs)
- [crates/burn-nn/src/modules/pool/max_pool3d.rs](crates/burn-nn/src/modules/pool/max_pool3d.rs)
- [crates/burn-nn/src/modules/rope_encoding.rs](crates/burn-nn/src/modules/rope_encoding.rs)
- [crates/burn-nn/src/modules/transformer/decoder.rs](crates/burn-nn/src/modules/transformer/decoder.rs)
- [crates/burn-nn/src/modules/transformer/encoder.rs](crates/burn-nn/src/modules/transformer/encoder.rs)
- [crates/burn-nn/src/modules/transformer/pwff.rs](crates/burn-nn/src/modules/transformer/pwff.rs)
- [crates/burn-nn/src/padding.rs](crates/burn-nn/src/padding.rs)
- [crates/burn-optim/tests/pwff_activation.rs](crates/burn-optim/tests/pwff_activation.rs)
- [crates/burn-router/src/ops/module.rs](crates/burn-router/src/ops/module.rs)
- [crates/burn-std/src/ops.rs](crates/burn-std/src/ops.rs)
- [crates/burn-store/safetensors-tests/tests/multi_layer/mod.rs](crates/burn-store/safetensors-tests/tests/multi_layer/mod.rs)
- [crates/burn-store/tests/pwff_activation.rs](crates/burn-store/tests/pwff_activation.rs)
- [crates/burn-tensor/src/tensor/module.rs](crates/burn-tensor/src/tensor/module.rs)

</details>



This page details the `ModuleOps` trait implementations and architectural design for neural network layers—including 1D, 2D, and 3D convolutions (regular, deformable, and transposed), pooling operations, fold/unfold transformations, multi-head and cross-attention mechanisms, linear layers, and interpolation layers within `burn-nn`, `burn-core`, and backend crates `[crates/burn-backend/src/backend/ops/modules/base.rs:160-161]`. These components constitute the primary structural building blocks for computer vision, time-series, and transformer-based architectures in Burn.

For activation function implementations, see [Activation Functions](4.1). For details on the underlying backend execution model, see [Backend System](2.3).

---

## ModuleOps Trait Overview

The `ModuleOps<B: Backend>` trait defines the unified interface for complex neural network module operations that backends must implement `[crates/burn-backend/src/backend/ops/modules/base.rs:160-161]`. Unlike basic element-wise tensor arithmetic, module operations encapsulate multi-step transformations, sliding window reductions, spatial indexing, and kernel-specific optimizations.

### Module Operation Hierarchy

Title: "ModuleOps Functional Grouping"
```mermaid
graph TB
    ModuleOps["ModuleOps<B:Backend>"]
    
    subgraph "Convolution_Operations"
        Conv1D["Conv1d"]
        Conv2D["Conv2d"]
        Conv3D["Conv3d"]
        DeformConv["DeformConv2d"]
        ConvTranspose["ConvTranspose2d"]
    end
    
    subgraph "Pooling_Operations"
        MaxPool["MaxPool2d"]
        AvgPool["AvgPool2d"]
        AdaptivePool["AdaptiveAvgPool2d"]
    end
    
    subgraph "Attention_and_Other"
        Embedding["Embedding"]
        Linear["Linear"]
        BatchNorm["BatchNorm"]
        CTC["CtcLoss"]
        Attention["Attention"]
        Interpolate["Interpolate"]
        Unfold["Unfold"]
    end
    
    ModuleOps --> Conv1D
    ModuleOps --> Conv2D
    ModuleOps --> Conv3D
    ModuleOps --> DeformConv
    ModuleOps --> ConvTranspose
    ModuleOps --> MaxPool
    ModuleOps --> AvgPool
    ModuleOps --> AdaptivePool
    ModuleOps --> Embedding
    ModuleOps --> Linear
    ModuleOps --> BatchNorm
    ModuleOps --> CTC
    ModuleOps --> Attention
    ModuleOps --> Interpolate
    ModuleOps --> Unfold
```

Sources: `[crates/burn-backend/src/backend/ops/modules/base.rs:160-161]`, `[crates/burn-tensor/src/tensor/module.rs:1-14]`

### Natural Language Space to Code Entity Space: Dispatch Routing

Title: "Module Operation Dispatch Flow"
```mermaid
graph LR
    UserSpace["burn_tensor::tensor::module::conv2d"] -- "Calls" --> Dispatch["burn_dispatch::ops::module::Dispatch::conv2d"]
    
    Dispatch -- "Routes to Backend" --> CubeCL["burn_cubecl::ops::module::CubeBackend::conv2d"]
    Dispatch -- "Routes to Backend" --> Fusion["burn_fusion::ops::module::Fusion::conv2d"]
    Dispatch -- "Routes to Backend" --> Router["burn_router::ops::module::BackendRouter::linear"]
    Dispatch -- "Routes to Backend" --> Autodiff["burn_autodiff::ops::module::Autodiff::conv2d"]
    Dispatch -- "Routes to Backend" --> Flex["burn_flex::ops::attention::FlexBackend::attention"]
    
    CubeCL -- "Implements via" --> CubeKernel["kernel::conv::conv_forward"]
    Fusion -- "Registers IR" --> FusionIR["ModuleOperationIr::Conv1d"]
    Router -- "Registers IR" --> RouterIR["LinearOpIr"]
    Autodiff -- "Wraps with Backward Ops" --> AutodiffOps["OpsKind::Tracked"]
    Flex -- "Implements directly" --> FlexImpl["FlexBackend::attention"]
```

Sources: `[crates/burn-tensor/src/tensor/module.rs:181-204]`, `[crates/burn-cubecl/src/ops/module.rs:61-68]`, `[crates/burn-fusion/src/ops/module.rs:45-83]`, `[crates/burn-router/src/ops/module.rs:186-202]`, `[crates/burn-autodiff/src/ops/module.rs:19-189]`, `[crates/burn-backend/src/backend/ops/modules/base.rs:7-12]`

---

## Convolution Operations

### Standard Convolutions

Burn supports 1D, 2D, and 3D convolutions via configurations alongside their respective module structs. These layers validate input and output channels against groups.

| Operation | Input Shape | Weight Shape | Output Shape | Primary Use Case |
|-----------|-------------|--------------|--------------|------------------|
| `Conv1d`  | `[batch, channels_in, length]` | `[channels_out, channels_in/groups, kernel]` | `[batch, channels_out, length']` | Time-series, audio processing |
| `Conv2d`  | `[batch, channels_in, height, width]` | `[channels_out, channels_in/groups, kh, kw]` | `[batch, channels_out, h', w']` | Image processing, vision CNNs |
| `Conv3d`  | `[batch, channels_in, depth, height, width]` | `[channels_out, channels_in/groups, kd, kh, kw]` | `[batch, channels_out, d', h', w']` | Video analysis, 3D volumetric data |

All convolution configurations use `ConvOptions<N>` `[crates/burn-backend/src/backend/ops/modules/base.rs:8]` to handle non-uniform padding structures prior to hardware kernel execution.

Sources: `[crates/burn-backend/src/backend/ops/modules/base.rs:8]`, `[crates/burn-backend/src/backend/ops/modules/base.rs:30-73]`

### Convolution Gradient Computation

During backpropagation, `Autodiff` tracks convolution and module operations by wrapping them with `Backward` trait implementations and returning specialized gradient structures such as `Conv2dBackward` `[crates/burn-backend/src/backend/ops/modules/base.rs:30-41]` and `Conv3dBackward` `[crates/burn-backend/src/backend/ops/modules/base.rs:63-73]`. Data backpropagation routines like `conv_data_backward` `[crates/burn-cubecl/src/ops/module.rs:36-42]` route through direct NHWC or column-to-image pathways depending on rank and backend strategies.

Title: "Convolution Autodiff Data Flow"
```mermaid
graph LR
    subgraph "Forward_Pass"
        X["Tensor<B, D>"]
        W["Tensor<B, D>"]
        B["Option<Tensor<B, 1>>"]
        Conv["ModuleOps::convNd"]
        Out["Tensor<B, D>"]
        
        X --> Conv
        W --> Conv
        B --> Conv
        Conv --> Out
    end
    
    subgraph "Backward_Pass"
        OutGrad["Tensor<B, D> (Gradient)"]
        ConvXBack["ModuleOps::convNd_x_backward"]
        ConvWBack["ModuleOps::convNd_weight_backward"]
        ConvBBias["ModuleOps::convNd_bias_backward"]
        XGrad["Tensor<B, D> (Gradient)"]
        WGrad["Tensor<B, D> (Gradient)"]
        BGrad["Option<Tensor<B, 1>> (Gradient)"]
        
        OutGrad --> ConvXBack
        OutGrad --> ConvWBack
        OutGrad --> ConvBBias
        ConvXBack --> XGrad
        ConvWBack --> WGrad
        ConvBBias --> BGrad
    end
```

Sources: `[crates/burn-backend/src/backend/ops/modules/base.rs:30-41]`, `[crates/burn-backend/src/backend/ops/modules/base.rs:63-73]`, `[crates/burn-autodiff/src/ops/module.rs:1-189]`, `[crates/burn-cubecl/src/ops/module.rs:36-42]`

### Deformable and Transposed Convolutions

Deformable convolutions introduce learnable spatial offsets and optional modulation masks. The `DeformConv2dBackward` struct `[crates/burn-backend/src/backend/ops/modules/base.rs:43-60]` captures gradients for the input, offset, weight, mask, and bias. Transposed convolutions perform fractional-stride convolutions for upsampling via `ModuleOps::conv_transpose2d` `[crates/burn-backend/src/backend/ops/modules/base.rs:161-199]` and backend-specific kernel implementations `[crates/burn-cubecl/src/ops/module.rs:201-209]`.

Sources: `[crates/burn-backend/src/backend/ops/modules/base.rs:43-60]`, `[crates/burn-backend/src/backend/ops/modules/base.rs:161-199]`, `[crates/burn-cubecl/src/ops/module.rs:201-209]`

---

## Pooling Operations

### Max Pooling

Max pooling extracts the maximum activation in sliding windows via `MaxPool1d`, `MaxPool2d`, and `MaxPool3d` modules.
- `max_pool2d_with_indices` `[crates/burn-backend/src/backend/ops/modules/base.rs:126-134]` returns both the pooled output and an integer tensor containing argmax indices necessary for exact backward routing.
- Backward passes reconstruct input gradients using recorded indices via structs like `MaxPool1dBackward` `[crates/burn-backend/src/backend/ops/modules/base.rs:75-79]`, `MaxPool2dBackward` `[crates/burn-backend/src/backend/ops/modules/base.rs:93-97]`, and `MaxPool3dBackward` `[crates/burn-backend/src/backend/ops/modules/base.rs:137-141]`.
- Output dimensions are checked using shape utility functions such as `calculate_pool_output_shape` `[crates/burn-ir/src/builder.rs:9]`.

Sources: `[crates/burn-backend/src/backend/ops/modules/base.rs:75-79]`, `[crates/burn-backend/src/backend/ops/modules/base.rs:93-97]`, `[crates/burn-backend/src/backend/ops/modules/base.rs:126-134]`, `[crates/burn-backend/src/backend/ops/modules/base.rs:137-141]`, `[crates/burn-ir/src/builder.rs:9]`

### Average Pooling

Average pooling computes spatial window means via average pool operations. Standard pooling supports configuration options to determine whether padding cells contribute to the divisor `[crates/burn-backend/src/backend/ops/modules/base.rs:161-199]`, alongside adaptive average pooling operations.

Sources: `[crates/burn-backend/src/backend/ops/modules/base.rs:161-199]`

---

## Attention Mechanisms

### Attention API

Attention modules implement multi-head attention, transformer encoders, decoders, position-wise feed-forward networks, and positional encodings.

The core attention logic is exposed through `ModuleOps::attention` and `ModuleOps::attention_with_logsumexp` `[crates/burn-backend/src/backend/ops/modules/base.rs:161-199]`. The `AttentionModuleOptions` struct `[crates/burn-backend/src/backend/ops/modules/base.rs:8]` allows configuration of scaling, softcapping, causality, and sliding window behavior. `AttentionCache` `[crates/burn-backend/src/backend/ops/modules/attention.rs:114-126]` is used for efficient key/value caching in sequential inference.

### Implementation Strategies

Title: "Attention Code Entity Association"
```mermaid
graph LR
    subgraph "Module_API"
        MHA["MultiHeadAttention"]
        Encoder["TransformerEncoder"]
        Decoder["TransformerDecoder"]
        PWFF["PositionWiseFeedForward"]
        RoPE["RotaryEncoding"]
    end

    subgraph "Backend_ModuleOps"
        ModOpsAttention["ModuleOps::attention"]
        ModOpsAttentionLogsumexp["ModuleOps::attention_with_logsumexp"]
        ModOpsAttentionBackward["ModuleOps::attention_backward"]
        Fallback["attention_fallback"]
        FallbackCache["attention_fallback_over_cache"]
    end

    subgraph "IR_System"
        OpIrAttention["ModuleOperationIr::Attention"]
        OpIrAttentionLogsumexp["ModuleOperationIr::AttentionWithLogsumexp"]
        OpIrAttentionBackward["ModuleOperationIr::AttentionBackward"]
    end

    subgraph "CubeCL_Backend"
        CubeCLAttention["burn_cubecl::kernel::attention::base::attention"]
        CubeCLAutotune["AttentionStrategy::Autotune"]
        CubeCLFallback["AttentionStrategy::Fallback"]
    end

    MHA -- "Uses" --> ModOpsAttention
    Encoder -- "Uses" --> MHA
    Decoder -- "Uses" --> MHA
    PWFF -- "Uses" --> Linear["Linear"]
    RoPE -- "Transforms inputs for" --> MHA

    ModOpsAttention -- "Default implementation" --> Fallback
    ModOpsAttention -- "With cache" --> FallbackCache
    ModOpsAttention -- "Records to IR" --> OpIrAttention
    ModOpsAttentionLogsumexp -- "Records to IR" --> OpIrAttentionLogsumexp
    ModOpsAttentionBackward -- "Records to IR" --> OpIrAttentionBackward

    CubeCLAttention -- "Selects strategy" --> CubeCLAutotune
    CubeCLAttention -- "Selects strategy" --> CubeCLFallback
    CubeCLFallback -- "Delegates to" --> Fallback
    CubeCLFallback -- "Delegates to" --> FallbackCache
```

The backend-agnostic `attention_fallback` function `[crates/burn-backend/src/backend/ops/modules/attention.rs:99-112]` provides a reference implementation using core tensor operators. Backends route attention computations through optimized kernel paths or fallbacks. For instance, `burn-cubecl` uses `AttentionStrategy` `[crates/burn-cubecl/src/kernel/attention/base.rs:11-20]` to select between an autotuned kernel or the fallback implementation `[crates/burn-cubecl/src/kernel/attention/base.rs:46-67]`. The `AttentionBackward` struct `[crates/burn-backend/src/backend/ops/modules/base.rs:17-28]` holds gradients for query, key, and value.

Sources: `[crates/burn-backend/src/backend/ops/modules/base.rs:8]`, `[crates/burn-backend/src/backend/ops/modules/base.rs:17-28]`, `[crates/burn-backend/src/backend/ops/modules/base.rs:161-199]`, `[crates/burn-backend/src/backend/ops/modules/attention.rs:99-112]`, `[crates/burn-backend/src/backend/ops/modules/attention.rs:114-126]`, `[crates/burn-cubecl/src/kernel/attention/base.rs:11-20]`, `[crates/burn-cubecl/src/kernel/attention/base.rs:46-67]`

---

## Additional Operations

### Interpolation and Normalization

- **Interpolation**: Layers resize feature maps using modes like `Nearest`, `Bilinear`, or `Bicubic` through `InterpolateOptions` `[crates/burn-backend/src/backend/ops/modules/base.rs:10]`. Gradients flow through `InterpolateBackward` `[crates/burn-backend/src/backend/ops/modules/base.rs:155-159]`.
- **Batch Normalization**: `batch_norm` `[crates/burn-backend/src/backend/ops/modules/base.rs:170-190]` and `batch_norm_train` normalize inputs across channels using running or batch statistics, with specialized autodiff backward tracking via `BatchNormTrainBackward` `[crates/burn-backend/src/backend/ops/modules/base.rs:115-123]`.

Sources: `[crates/burn-backend/src/backend/ops/modules/base.rs:10]`, `[crates/burn-backend/src/backend/ops/modules/base.rs:115-123]`, `[crates/burn-backend/src/backend/ops/modules/base.rs:155-159]`, `[crates/burn-backend/src/backend/ops/modules/base.rs:170-190]`, `[crates/burn-tensor/src/tensor/module.rs:24-110]`

### Linear, Embedding, and CTC Loss

- **Linear**: Defined in `ModuleOps` `[crates/burn-backend/src/backend/ops/modules/base.rs:161-199]` and dispatched via matrix multiplication and bias addition primitives. `Autodiff` provides specialized gradient handlers `[crates/burn-autodiff/src/ops/module.rs:161-189]`.
- **Embedding**: Performs index-based weight lookups via `embedding` `[crates/burn-tensor/src/tensor/module.rs:145-151]` and `embedding_backward` `[crates/burn-autodiff/src/ops/module.rs:119-159]`.
- **CTC Loss**: Computes Connectionist Temporal Classification loss over log-probabilities and target label sequences `[crates/burn-tensor/src/tensor/module.rs:129-143]`.

Sources: `[crates/burn-tensor/src/tensor/module.rs:129-151]`, `[crates/burn-autodiff/src/ops/module.rs:119-189]`, `[crates/burn-backend/src/backend/ops/modules/base.rs:161-199]`

---

# Page: Normalization, Embedding, and Positional Encoding

# Normalization, Embedding, and Positional Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burn-book/src/performance/profiling.md](burn-book/src/performance/profiling.md)
- [crates/burn-backend-tests/tests/tensor/float/activation/celu.rs](crates/burn-backend-tests/tests/tensor/float/activation/celu.rs)
- [crates/burn-backend-tests/tests/tensor/float/activation/hardtanh.rs](crates/burn-backend-tests/tests/tensor/float/activation/hardtanh.rs)
- [crates/burn-backend-tests/tests/tensor/float/activation/tanhshrink.rs](crates/burn-backend-tests/tests/tensor/float/activation/tanhshrink.rs)
- [crates/burn-backend-tests/tests/tensor/float/stats/cov.rs](crates/burn-backend-tests/tests/tensor/float/stats/cov.rs)
- [crates/burn-backend-tests/tests/tensor/float/stats/median.rs](crates/burn-backend-tests/tests/tensor/float/stats/median.rs)
- [crates/burn-backend-tests/tests/tensor/float/stats/mod.rs](crates/burn-backend-tests/tests/tensor/float/stats/mod.rs)
- [crates/burn-backend-tests/tests/tensor/float/stats/var.rs](crates/burn-backend-tests/tests/tensor/float/stats/var.rs)
- [crates/burn-instrument-macros/src/compute.rs](crates/burn-instrument-macros/src/compute.rs)
- [crates/burn-instrument-macros/src/lib.rs](crates/burn-instrument-macros/src/lib.rs)
- [crates/burn-instrument/src/bounds.rs](crates/burn-instrument/src/bounds.rs)
- [crates/burn-instrument/src/observed.rs](crates/burn-instrument/src/observed.rs)
- [crates/burn-instrument/src/observer.rs](crates/burn-instrument/src/observer.rs)
- [crates/burn-instrument/tests/fusion_attribution.rs](crates/burn-instrument/tests/fusion_attribution.rs)
- [crates/burn-nn/src/activation/celu.rs](crates/burn-nn/src/activation/celu.rs)
- [crates/burn-nn/src/activation/hardtanh.rs](crates/burn-nn/src/activation/hardtanh.rs)
- [crates/burn-nn/src/activation/rrelu.rs](crates/burn-nn/src/activation/rrelu.rs)
- [crates/burn-nn/src/activation/tanhshrink.rs](crates/burn-nn/src/activation/tanhshrink.rs)
- [crates/burn-nn/src/modules/dropout.rs](crates/burn-nn/src/modules/dropout.rs)
- [crates/burn-nn/src/modules/embedding.rs](crates/burn-nn/src/modules/embedding.rs)
- [crates/burn-nn/src/modules/linear.rs](crates/burn-nn/src/modules/linear.rs)
- [crates/burn-nn/src/modules/noise.rs](crates/burn-nn/src/modules/noise.rs)
- [crates/burn-nn/src/modules/norm/batch.rs](crates/burn-nn/src/modules/norm/batch.rs)
- [crates/burn-nn/src/modules/norm/group.rs](crates/burn-nn/src/modules/norm/group.rs)
- [crates/burn-nn/src/modules/norm/instance.rs](crates/burn-nn/src/modules/norm/instance.rs)
- [crates/burn-nn/src/modules/norm/layer.rs](crates/burn-nn/src/modules/norm/layer.rs)
- [crates/burn-nn/src/modules/norm/local_response.rs](crates/burn-nn/src/modules/norm/local_response.rs)
- [crates/burn-nn/src/modules/norm/mod.rs](crates/burn-nn/src/modules/norm/mod.rs)
- [crates/burn-nn/src/modules/norm/rms.rs](crates/burn-nn/src/modules/norm/rms.rs)
- [crates/burn-tensor/src/tensor/stats/mod.rs](crates/burn-tensor/src/tensor/stats/mod.rs)
- [examples/text-classification/examples/profile.rs](examples/text-classification/examples/profile.rs)

</details>



This page details the implementation, data flow, and architecture of normalization layers, embedding layers, positional encoding primitives, regularization modules, pixel shuffle operations, and transformer building blocks provided by the `burn-nn` and `burn-core` crates. These components are essential for stabilizing training dynamics, mapping discrete representations to continuous spaces, and constructing attention-based architectures.

---

## Normalization Layers

Normalization layers stabilize training trajectories by centering and scaling activations. They are instantiated via configuration structs (e.g., `BatchNormConfig`, `LayerNormConfig`, `GroupNormConfig`) and support distinct behaviors for training and inference modes [crates/burn-nn/src/modules/norm/mod.rs:1-15](). Users can also wrap them generically using the `Normalization` enum and `NormalizationConfig` [crates/burn-nn/src/modules/norm/mod.rs:3-14]().

A critical consideration in low-precision execution (such as `f16`) is numerical overflow during reduction steps. Squaring inputs in `f16` can easily exceed its maximum value (~65,504) because its 5-bit exponent limits its range, turning larger activations into infinity and subsequent divisions into `NaN`. Burn addresses this by widening reductions to `f32` via `accumulation_dtype()` when the input is `f16`, while leaving `bf16` untouched since its 8-bit exponent matches `f32` [crates/burn-nn/src/modules/norm/mod.rs:19-33]().

### Batch Normalization

`BatchNorm` normalizes input tensors of shape `[batch_size, channels, ...]` and maintains running statistics during training [crates/burn-nn/src/modules/norm/batch.rs:14-178]().

- **Running State Management**: Holds running mean and variance in `RunningState<Tensor<1>>`, updated each training step using momentum [crates/burn-nn/src/modules/norm/batch.rs:56-64]().
- **Training vs Inference Behaviour**: The `forward` method calls either `forward_train` or `forward_inference`, depending on whether the input device tracks gradients and the layer's training flag status [crates/burn-nn/src/modules/norm/batch.rs:131-168]().
- **Freezing API**: Clearing the training flag disables gradient updates and forces using the inference path [crates/burn-nn/src/modules/norm/batch.rs:131-168]().

Sources: [crates/burn-nn/src/modules/norm/batch.rs:14-178](), [crates/burn-nn/src/modules/norm/mod.rs:1-33]()

### Layer Normalization

`LayerNorm` normalizes across the last dimension (`d_model`) per sample, typical for transformers and sequence models [crates/burn-nn/src/modules/norm/layer.rs:18-106]().

- **Learnable Scale and Bias**: Has learnable scale (`gamma`) and optional bias (`beta`) parameters, initialized via `LayerNormConfig` [crates/burn-nn/src/modules/norm/layer.rs:44-53]().
- **Numerical Stability**: Uses `accumulation_dtype()` to widen computation precision if input is `f16` to prevent overflow [crates/burn-nn/src/modules/norm/layer.rs:105-120]().
- **Shape Assertion**: Asserts the last axis size matches `d_model` during forward pass [crates/burn-nn/src/modules/norm/layer.rs:99-103]().

Sources: [crates/burn-nn/src/modules/norm/layer.rs:18-120](), [crates/burn-nn/src/modules/norm/mod.rs:19-33]()

### Group Normalization

`GroupNorm` divides channels into groups and normalizes separately within each group, useful for batch size agnostic normalization [crates/burn-nn/src/modules/norm/group.rs:16-104,146-207]().

- **Reshaping Input**: Input of shape `[batch_size, num_channels, ...]` is reshaped into `[batch_size, num_groups, hidden_size]` [crates/burn-nn/src/modules/norm/group.rs:181-185]().
- **Affine Parameters**: Supports learnable per-channel affine parameters (`gamma` and `beta`) if `affine` is true [crates/burn-nn/src/modules/norm/group.rs:27-32]().
- **Precision Handling**: Also applies widening dtype if needed for numerical stability during reduction [crates/burn-nn/src/modules/norm/group.rs:191-196]().

Sources: [crates/burn-nn/src/modules/norm/group.rs:16-104,146-207]()

### Other Normalization Variants

- **RMSNorm**: Implements Root Mean Square Normalization, normalizing based on RMS of features without centering [crates/burn-nn/src/modules/norm/rms.rs:12-20]().
- **InstanceNorm**: Normalizes each instance's channel independently, commonly used in style transfer [crates/burn-nn/src/modules/norm/instance.rs:12-20]().
- **Local Response Normalization (LRN)**: Applies normalization with lateral inhibition across adjacent channels in a sliding window via `LocalResponseNorm` [crates/burn-nn/src/modules/norm/local_response.rs:45-68]().

Sources: [crates/burn-nn/src/modules/norm/rms.rs:12-20](), [crates/burn-nn/src/modules/norm/instance.rs:12-20](), [crates/burn-nn/src/modules/norm/local_response.rs:45-68]()

### Normalization Code-Entity Architecture

Title: "Normalization Code-Entity Mapping Architecture"
```mermaid
graph TD
    subgraph "burn_core::module"
        ModuleTrait["Module"]
        ParamType["Param<Tensor<1>>"]
        RunningState["RunningState<Tensor<1>>"]
    end

    subgraph "burn_nn::modules::norm"
        BatchNormStruct["BatchNorm (batch.rs)"]
        LayerNormStruct["LayerNorm (layer.rs)"]
        GroupNormStruct["GroupNorm (group.rs)"]
        RmsNormStruct["RmsNorm (rms.rs)"]
        InstanceNormStruct["InstanceNorm (instance.rs)"]
        LocalResponseNormStruct["LocalResponseNorm (local_response.rs)"]
        AccumDType["accumulation_dtype (mod.rs)"]
    end

    BatchNormStruct --> ParamType
    BatchNormStruct --> RunningState
    LayerNormStruct --> ParamType
    GroupNormStruct --> ParamType
    RmsNormStruct --> ParamType
    InstanceNormStruct --> ParamType
    LayerNormStruct -- "uses" --> AccumDType
    GroupNormStruct -- "uses" --> AccumDType
    ParamType -.-> ModuleTrait
```
Sources: [crates/burn-nn/src/modules/norm/batch.rs:14-157](), [crates/burn-nn/src/modules/norm/layer.rs:18-106](), [crates/burn-nn/src/modules/norm/group.rs:16-104,146-207](), [crates/burn-nn/src/modules/norm/mod.rs:19-33](), [crates/burn-nn/src/modules/norm/rms.rs:12-20](), [crates/burn-nn/src/modules/norm/instance.rs:12-20](), [crates/burn-nn/src/modules/norm/local_response.rs:45-68]()

---

## Embedding Layers

Embedding layers map discrete token indices into continuous dense vector spaces. They are typically implemented by storing a learnable weight matrix with shape `[vocab_size, d_model]`, which acts as the lookup table for embeddings.

- **Weight Parameterization**: The embedding weights are encapsulated in `Param<Tensor<2>>`, enabling automatic gradient computation during training.
- **Forward Lookup**: The forward pass performs tensor gather operations to map input token IDs to their vector embeddings.

Sources: [crates/burn-nn/src/modules/embedding.rs:1-45]()

---

## Positional Encoding

Positional encoding modules inject position dependent signals into embeddings to provide sequence order information, essential for transformer models.

### 1. Sinusoidal Positional Encoding

`PositionalEncoding` implements fixed sinusoidal encodings added element-wise to token embeddings [crates/burn-nn/src/modules/pos_encoding.rs:29-145]().

- **Precomputed Sinusoids**: Frequencies based on `max_timescale` and dimension count `d_model` are precomputed to cover maximum sequence length [crates/burn-nn/src/modules/pos_encoding.rs:29-70]().
- **Forward Pass**: The module slices the sinusoid table per input sequence length and broadcasts it across batch dimension, then adds it to input embeddings [crates/burn-nn/src/modules/pos_encoding.rs:71-120]().

Sources: [crates/burn-nn/src/modules/pos_encoding.rs:29-145]()

### 2. Rotary Positional Embedding (RoPE)

`RotaryEncoding` applies a rotation to query/key vectors using complex numbers with frequencies modulated by theta and position indices [crates/burn-nn/src/modules/rope_encoding.rs:15-103]().

- **Frequency Table**: Precomputes cosine and sine values as complex tensors for given maximum sequence length `max_seq_len` and model dimension `d_model` [crates/burn-nn/src/modules/rope_encoding.rs:15-50]().
- **Application**: It rotates pairs of vector components according to their position and frequency by complex multiplication, blending relative positional information directly into queries and keys [crates/burn-nn/src/modules/rope_encoding.rs:51-103]().

Sources: [crates/burn-nn/src/modules/rope_encoding.rs:15-103]()

### Positional Encoding and Regularization Code-Entity Bridge

Title: "Positional Encoding and Regularization Code-Entity Bridge"
```mermaid
graph TD
    subgraph "burn_nn::modules"
        PosEncStruct["PositionalEncoding (pos_encoding.rs)"]
        RopeStruct["RotaryEncoding (rope_encoding.rs)"]
        DropoutStruct["Dropout (dropout.rs)"]
        NoiseStruct["GaussianNoise (noise.rs)"]
    end

    subgraph "Configurations"
        PosConfig["PositionalEncodingConfig"]
        RopeConfig["RotaryEncodingConfig"]
        DropConfig["DropoutConfig"]
        NoiseConfig["GaussianNoiseConfig"]
    end

    PosConfig -- "init" --> PosEncStruct
    RopeConfig -- "init" --> RopeStruct
    DropConfig -- "init" --> DropoutStruct
    NoiseConfig -- "init" --> NoiseStruct
```
Sources: [crates/burn-nn/src/modules/pos_encoding.rs:29-145](), [crates/burn-nn/src/modules/rope_encoding.rs:15-103](), [crates/burn-nn/src/modules/dropout.rs:7-47](), [crates/burn-nn/src/modules/noise.rs:7-46]()

---

## Dropout, Noise, and Regularization

The `burn-nn` crate also includes modules for stochastic regularization and noise injection to improve generalization during training.

### Dropout

Randomly zeroes elements of the input tensor during training according to probability `prob` [crates/burn-nn/src/modules/dropout.rs:14-72]().
- Surviving elements are scaled by `1 / (1 - prob)` to maintain expected sums [crates/burn-nn/src/modules/dropout.rs:19,66-70]().
- Acts only during training (`training` flag enabled and device is autodiff) [crates/burn-nn/src/modules/dropout.rs:62]().
- Frozen modes bypass dropout (pass input directly).

Sources: [crates/burn-nn/src/modules/dropout.rs:14-72]()

### Gaussian Noise

Adds Gaussian noise with standard deviation `std` during training to input tensors [crates/burn-nn/src/modules/noise.rs:14-68]().
- The noise is sampled on the same device as the input [crates/burn-nn/src/modules/noise.rs:58-63]().
- No noise added during evaluation or frozen mode [crates/burn-nn/src/modules/noise.rs:58-67]().

Sources: [crates/burn-nn/src/modules/noise.rs:14-68]()

### Pixel Shuffle

Rearranges elements in a tensor for sub-pixel convolution upscaling, from `[N, C * r^2, H, W]` to `[N, C, H*r, W*r]` where `r` is upscale factor.

Sources: [crates/burn-nn/src/modules/pixel_shuffle.rs:1-40]()

---

## Transformer Building Blocks

The `burn-nn` crate provides high-level transformer and attention modules optimized for sequence modeling.

### Position-Wise Feed-Forward (PWFF)

`PositionWiseFeedForward` implements the standard FFN sublayer consisting of two linear transformations with an intervening activation and dropout [crates/burn-nn/src/modules/transformer/pwff.rs:12-61]().

- **Inner Expansion**: Projects `d_model` to inner dimension `d_ff` via `linear_inner` [crates/burn-nn/src/modules/transformer/pwff.rs:34-36]().
- **Activation & Dropout**: Applies a configurable activation function (default: GELU) and dropout [crates/burn-nn/src/modules/transformer/pwff.rs:25-27,57-60]().
- **Outer Projection**: Projects back from `d_ff` to `d_model` via `linear_outer` [crates/burn-nn/src/modules/transformer/pwff.rs:35-36]().

Sources: [crates/burn-nn/src/modules/transformer/pwff.rs:12-117]()

### Multi-Head Attention (MHA)

`MultiHeadAttention` supports self-attention and cross-attention mechanisms with configurable heads:
- **Linear Projections**: Projection layers for query, key, value, and output are implemented using `Linear` modules.
- **Masking and Dropout**: Supports attention masks, key padding masks, and dropout regularization.
- **Training Stability**: Includes minimum floating point clamping to avoid numerical instabilities during softmax.

Sources: [crates/burn-nn/src/modules/attention/mha.rs:16-150]()

### Transformer Encoder

`TransformerEncoder` stacks multiple encoder layers (`TransformerEncoderLayer`), managing sequence-level transformations, padding masks, and attention masks [crates/burn-nn/src/modules/transformer/encoder.rs:17-88]().

- **Autoregressive Inference**: Supports `forward_autoregressive_inference` leveraging caching mechanisms for efficient sequence generation [crates/burn-nn/src/modules/transformer/encoder.rs:182-202]().

Sources: [crates/burn-nn/src/modules/transformer/encoder.rs:17-202]()

### Transformer Component Code-Entity Architecture

Title: "Transformer and Attention Code-Entity Mapping Architecture"
```mermaid
graph TD
    subgraph "burn_nn::modules::transformer"
        EncoderStruct["TransformerEncoder (encoder.rs)"]
        EncoderLayer["TransformerEncoderLayer"]
        PwffStruct["PositionWiseFeedForward (pwff.rs)"]
    end

    subgraph "burn_nn::modules::attention"
        MhaStruct["MultiHeadAttention (mha.rs)"]
    end

    subgraph "burn_nn::modules"
        LinearLayer["Linear"]
        DropoutLayer["Dropout (dropout.rs)"]
    end

    EncoderStruct --> EncoderLayer
    EncoderLayer --> MhaStruct
    EncoderLayer --> PwffStruct
    PwffStruct --> LinearLayer
    PwffStruct --> DropoutLayer
    MhaStruct --> LinearLayer
```
Sources: [crates/burn-nn/src/modules/transformer/encoder.rs:17-88](), [crates/burn-nn/src/modules/transformer/pwff.rs:12-61](), [crates/burn-nn/src/modules/attention/mha.rs:16-150](), [crates/burn-nn/src/modules/dropout.rs:14-72]()

---

## Technical Summary Table

| Feature | Code Reference | Key Configuration |
| :--- | :--- | :--- |
| **BatchNorm** | `nn::BatchNorm` | `BatchNormConfig` (num_features, momentum, epsilon) |
| **LayerNorm** | `nn::LayerNorm` | `LayerNormConfig` (d_model, epsilon, bias) |
| **GroupNorm** | `nn::GroupNorm` | `GroupNormConfig` (num_groups, num_channels, epsilon, affine) |
| **RMSNorm** | `nn::RmsNorm` | `RmsNormConfig` (d_model, epsilon) |
| **InstanceNorm** | `nn::InstanceNorm` | `InstanceNormConfig` (num_channels, epsilon, affine) |
| **LocalResponseNorm** | `nn::LocalResponseNorm` | `LocalResponseNormConfig` (size, alpha, beta, k) |
| **RoPE** | `nn::RotaryEncoding` | `RotaryEncodingConfig` (max_sequence_length, d_model, theta) |
| **PositionalEncoding** | `nn::PositionalEncoding` | `PositionalEncodingConfig` (max_sequence_size, d_model, max_timescale) |
| **Embedding** | `nn::Embedding` | `EmbeddingConfig` (vocab_size, d_model) |
| **MultiHeadAttention** | `nn::MultiHeadAttention` | `MultiHeadAttentionConfig` (d_model, n_heads, dropout) |
| **PositionWiseFeedForward** | `nn::PositionWiseFeedForward` | `PositionWiseFeedForwardConfig` (d_model, d_ff, dropout, activation) |
| **PixelShuffle** | `nn::PixelShuffle` | `PixelShuffleConfig` (upscale_factor) |
| **GaussianNoise** | `nn::GaussianNoise` | `GaussianNoiseConfig` (std) |

Sources: [crates/burn-nn/src/modules/norm/batch.rs:14-24](), [crates/burn-nn/src/modules/norm/layer.rs:18-28](), [crates/burn-nn/src/modules/norm/group.rs:16-29](), [crates/burn-nn/src/modules/norm/rms.rs:15-22](), [crates/burn-nn/src/modules/norm/instance.rs:11-23](), [crates/burn-nn/src/modules/norm/local_response.rs:12-25](), [crates/burn-nn/src/modules/rope_encoding.rs:15-26](), [crates/burn-nn/src/modules/pos_encoding.rs:15-27](), [crates/burn-nn/src/modules/attention/mha.rs:17-60](), [crates/burn-nn/src/modules/transformer/pwff.rs:12-28](), [crates/burn-nn/src/modules/pixel_shuffle.rs:1-20](), [crates/burn-nn/src/modules/noise.rs:8-12]()

---

# Page: Loss Functions

# Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/audit.toml](.cargo/audit.toml)
- [contributor-book/src/project-architecture/README.md](contributor-book/src/project-architecture/README.md)
- [contributor-book/src/project-architecture/module.md](contributor-book/src/project-architecture/module.md)
- [crates/burn-nn/src/loss/cosine_embedding.rs](crates/burn-nn/src/loss/cosine_embedding.rs)
- [crates/burn-nn/src/loss/ctc.rs](crates/burn-nn/src/loss/ctc.rs)
- [crates/burn-nn/src/loss/huber.rs](crates/burn-nn/src/loss/huber.rs)
- [crates/burn-nn/src/loss/kldiv.rs](crates/burn-nn/src/loss/kldiv.rs)
- [crates/burn-nn/src/loss/lp_loss.rs](crates/burn-nn/src/loss/lp_loss.rs)
- [crates/burn-nn/src/loss/mse.rs](crates/burn-nn/src/loss/mse.rs)
- [crates/burn-nn/src/loss/poisson.rs](crates/burn-nn/src/loss/poisson.rs)
- [crates/burn-nn/src/loss/reduction.rs](crates/burn-nn/src/loss/reduction.rs)
- [crates/burn-nn/src/loss/smooth_l1.rs](crates/burn-nn/src/loss/smooth_l1.rs)
- [crates/burn-nn/src/modules/attention/cross_attention.rs](crates/burn-nn/src/modules/attention/cross_attention.rs)
- [crates/burn-nn/src/modules/attention/mod.rs](crates/burn-nn/src/modules/attention/mod.rs)
- [crates/burn-nn/src/modules/conv/conv_transpose1d.rs](crates/burn-nn/src/modules/conv/conv_transpose1d.rs)
- [crates/burn-nn/src/modules/conv/conv_transpose2d.rs](crates/burn-nn/src/modules/conv/conv_transpose2d.rs)
- [crates/burn-nn/src/modules/conv/conv_transpose3d.rs](crates/burn-nn/src/modules/conv/conv_transpose3d.rs)
- [crates/burn-nn/src/modules/cosine_similarity.rs](crates/burn-nn/src/modules/cosine_similarity.rs)
- [crates/burn-nn/src/modules/rnn/lstm/bilstm_module.rs](crates/burn-nn/src/modules/rnn/lstm/bilstm_module.rs)
- [crates/burn-nn/src/modules/rnn/lstm/checkpoint_tests.rs](crates/burn-nn/src/modules/rnn/lstm/checkpoint_tests.rs)
- [crates/burn-nn/src/modules/rnn/lstm/lstm_module.rs](crates/burn-nn/src/modules/rnn/lstm/lstm_module.rs)
- [crates/burn-nn/src/modules/rnn/lstm/lstm_state.rs](crates/burn-nn/src/modules/rnn/lstm/lstm_state.rs)
- [crates/burn-nn/src/modules/rnn/lstm/mod.rs](crates/burn-nn/src/modules/rnn/lstm/mod.rs)
- [crates/burn-optim/tests/lstm.rs](crates/burn-optim/tests/lstm.rs)
- [examples/modern-lstm/src/model.rs](examples/modern-lstm/src/model.rs)

</details>



This page covers the technical implementation of loss functions and recurrent neural network modules within the `burn-nn` crate [crates/burn-nn/src/loss/mod.rs](). Loss functions quantify the discrepancy between model predictions and target ground-truth data, providing the foundational gradients required for backpropagation and parameter optimization. Recurrent modules such as `Lstm`, `Gru`, `BiLstm`, and state management structures provide sequential modeling capabilities backed by flexible state-management abstractions. All components are implemented backend-agnostically using the `burn-tensor` API.

---

## Loss Reduction Modes

Loss modules support flexible reduction strategies via the `Reduction` enum [crates/burn-nn/src/loss/reduction.rs:5-19](), determining how element-wise losses across batches or spatial dimensions are aggregated:

| Reduction Variant | Description | Code Reference |
|-------------------|-------------|----------------|
| `Mean` | Computes the arithmetic mean of all element-wise losses. | [crates/burn-nn/src/loss/reduction.rs:8-9]() |
| `Sum` | Sums all element-wise losses into a single scalar value. | [crates/burn-nn/src/loss/reduction.rs:11-12]() |
| `BatchMean` | Sums losses and divides by the batch size (commonly used in KL divergence). | [crates/burn-nn/src/loss/reduction.rs:14-15]() |
| `Auto` | Selects a standard default reduction mode (typically `Mean`). | [crates/burn-nn/src/loss/reduction.rs:17-18]() |

Sources: [crates/burn-nn/src/loss/reduction.rs:5-19]()

---

## Core Loss Implementations

### LpLoss: Generalized Power-Norm Loss

The `LpLoss` module computes element-wise $L_p$ power errors between predictions $\hat{y}$ and targets $y$ [crates/burn-nn/src/loss/lp_loss.rs:67-118]():

- Configured by an exponent parameter `p` in `LpLossConfig` [crates/burn-nn/src/loss/lp_loss.rs:24-33]().
- Common configurations include `p = 1.0` (L1 / Mean Absolute Error, robust to outliers) and `p = 2.0` (L2 / Mean Squared Error) [crates/burn-nn/src/loss/lp_loss.rs:27-31]().
- Optimized execution paths bypass general power functions for `p = 1.0` (using `.abs()`) and `p = 2.0` (using element-wise multiplication) [crates/burn-nn/src/loss/lp_loss.rs:179-189]().

Sources: [crates/burn-nn/src/loss/lp_loss.rs:24-33](), [crates/burn-nn/src/loss/lp_loss.rs:67-118](), [crates/burn-nn/src/loss/lp_loss.rs:179-189]()

### Diagram: LpLoss Execution Flow

```mermaid
graph TD
    User["UserCode"]
    LpLossConfig["LpLossConfig"]
    LpLossStruct["LpLoss"]
    SubOp["Tensor::sub"]
    AbsOp["Tensor::abs"]
    MulOp["Tensor::mul"]
    PowfOp["Tensor::powf_scalar"]
    Unreduced["UnreducedLossTensor"]
    MeanOp["Tensor::mean"]
    SumOp["Tensor::sum"]
    Result["FinalScalarLossTensor"]

    User -->|configure| LpLossConfig
    LpLossConfig -->|init| LpLossStruct
    User -->|forward| LpLossStruct
    LpLossStruct -->|forward_no_reduction| SubOp
    SubOp -->|error| AbsOp
    SubOp -->|error| MulOp
    SubOp -->|error| PowfOp
    AbsOp --> Unreduced
    MulOp --> Unreduced
    PowfOp --> Unreduced
    Unreduced -->|Reduction::Mean| MeanOp --> Result
    Unreduced -->|Reduction::Sum| SumOp --> Result
```
Sources: [crates/burn-nn/src/loss/lp_loss.rs:24-33](), [crates/burn-nn/src/loss/lp_loss.rs:113-190]()

### MSE (Mean Squared Error)

The `MseLoss` module computes the mean squared error between predictions and targets, leveraging `LpLoss` with `p = 2.0` or direct tensor squared differences [crates/burn-nn/src/loss/mse.rs]().

Sources: [crates/burn-nn/src/loss/mse.rs]()

### Huber and Smooth L1 Loss

- **SmoothL1Loss:** Combines L1 and L2 characteristics using a transition threshold `beta` [crates/burn-nn/src/loss/smooth_l1.rs:7-30](). For small errors ($|x_i - y_i| < \beta$), it applies an L2 penalty; for larger errors, it switches to an L1 penalty to limit outlier influence [crates/burn-nn/src/loss/smooth_l1.rs:54-60]().
- **HuberLoss:** Implements a closely related robust regression loss controlled via a `delta` parameter [crates/burn-nn/src/loss/huber.rs:9-57](). It transitions from quadratic to linear behavior at `delta`, making it less sensitive to outliers than MSE [crates/burn-nn/src/loss/huber.rs:38-46]().

Sources: [crates/burn-nn/src/loss/smooth_l1.rs:7-30](), [crates/burn-nn/src/loss/smooth_l1.rs:54-60](), [crates/burn-nn/src/loss/huber.rs:9-57](), [crates/burn-nn/src/loss/huber.rs:38-46]()

---

## Probabilistic and Classification Losses

- **CrossEntropyLoss:** Supports multi-class classification tasks with options for class weighting, label smoothing, and ignored target indices [crates/burn-nn/src/loss/cross_entropy.rs]().
- **BinaryCrossEntropy:** Computes binary classification loss over probabilistic outputs [crates/burn-nn/src/loss/binary_cross_entropy.rs]().
- **KLDivLoss:** Computes the Kullback-Leibler divergence between predicted and target probability distributions via `KLDivLossConfig` and `KLDivLoss`, supporting log-space inputs and `log_target` configurations [crates/burn-nn/src/loss/kldiv.rs:8-102]().
- **PoissonNllLoss:** Negative log-likelihood loss for count data modeled by a Poisson distribution [crates/burn-nn/src/loss/poisson.rs]().
- **GaussianNLLLoss:** Negative log-likelihood loss for Gaussian distributions with estimated variance [crates/burn-nn/src/loss/gaussian_nll.rs]().

Sources: [crates/burn-nn/src/loss/cross_entropy.rs](), [crates/burn-nn/src/loss/kldiv.rs:8-102](), [crates/burn-nn/src/loss/gaussian_nll.rs]()

---

## Margin and Ranking Losses

- **MultiMarginLoss:** Multi-class classification margin loss [crates/burn-nn/src/loss/multi_margin.rs]().
- **HingeEmbeddingLoss:** Computes hinge loss for non-linear embedding distance pairs [crates/burn-nn/src/loss/hinge_embedding.rs]().
- **MarginRankingLoss:** Computes ranking loss between pairs based on relative ordering [crates/burn-nn/src/loss/margin_ranking.rs]().
- **SoftMarginLoss:** Binary classification loss using a smooth `softplus` formulation [crates/burn-nn/src/loss/soft_margin.rs]().
- **TripletMarginLoss:** Enforces anchor-positive distance to be smaller than anchor-negative distance by a specified margin using $p$-norm distances [crates/burn-nn/src/loss/triplet_margin.rs]().
- **CosineEmbeddingLoss / CosineSimilarity:** Measures cosine similarity or distance between tensor pairs for metric learning [crates/burn-nn/src/loss/cosine_embedding.rs](), [crates/burn-nn/src/modules/cosine_similarity.rs:33-48]().

Sources: [crates/burn-nn/src/loss/triplet_margin.rs](), [crates/burn-nn/src/loss/cosine_embedding.rs](), [crates/burn-nn/src/modules/cosine_similarity.rs:33-48]()

---

## Specialized and Sequence Losses

- **CTCLoss:** Connectionist Temporal Classification loss for sequence alignment tasks without explicit frame-level labels [crates/burn-nn/src/loss/ctc.rs:30-81](). Configured via `CTCLossConfig` with a blank token index and optional infinity-masking (`zero_infinity`) [crates/burn-nn/src/loss/ctc.rs:9-18]().
- **RNNTLoss:** RNN Transducer loss for end-to-end speech recognition and sequence mapping, operating over lattice alignments [crates/burn-nn/src/loss/rnnt.rs]().

Sources: [crates/burn-nn/src/loss/ctc.rs:9-81](), [crates/burn-nn/src/loss/rnnt.rs]()

### Diagram: CTCLoss Execution Flow

```mermaid
graph TD
    User["UserCode"]
    CTCLossConfig["CTCLossConfig"]
    CTCLossStruct["CTCLoss"]
    BackendCall["burn::tensor::module::ctc_loss"]
    IsInfOp["Tensor::is_inf"]
    MaskWhereOp["Tensor::mask_where"]
    Result["FinalLossTensor"]

    User -->|configure| CTCLossConfig
    CTCLossConfig -->|init| CTCLossStruct
    User -->|forward| CTCLossStruct
    CTCLossStruct --> BackendCall
    BackendCall -->|loss_per_sample| IsInfOp
    IsInfOp --> MaskWhereOp
    MaskWhereOp --> Result
    BackendCall --> Result
```
Sources: [crates/burn-nn/src/loss/ctc.rs:9-151]()

---

## Recurrent Modules (LSTM / GRU / BiLSTM)

### State Management

- **LstmState:** Encapsulates hidden states ($h$) and cell states ($c$) across time steps via `LstmState<const D: usize>` [crates/burn-nn/src/modules/rnn/lstm/lstm_state.rs:8-15](). It supports zero-initialization, slicing, chunking, and tensor stacking to facilitate multi-layer and batched recurrent operations [crates/burn-nn/src/modules/rnn/lstm/lstm_state.rs:40-142](). The `OptionalInitialLstmState` trait provides a convenient way to initialize states if not provided [crates/burn-nn/src/modules/rnn/lstm/lstm_state.rs:146-167]().
- **GruState:** Encapsulates hidden states for GRU modules.

Sources: [crates/burn-nn/src/modules/rnn/lstm/lstm_state.rs:8-167]()

### Recurrent Modules

- **Lstm:** A unidirectional LSTM module supporting features such as input-forget coupling, optional state clipping, and reverse sequence processing.
- **LstmCell:** A single LSTM cell implementation, often used as a building block for stacked LSTMs. The example `modern-lstm` demonstrates an `LstmCell` structure with layer normalization and specific weight/bias initializations [examples/modern-lstm/src/model.rs:26-97]().
- **Gru:** A gated recurrent unit module providing fewer gates than LSTM with similar sequence modeling capabilities.
- **BiLstm / BiGru:** Bidirectional wrapper modules combining forward and reverse execution paths to capture full contextual sequence dependencies.

Sources: [crates/burn-nn/src/modules/rnn/lstm/lstm_state.rs:8-143](), [examples/modern-lstm/src/model.rs:26-97]()

### Diagram: Recurrent Module Class Structure

```mermaid
classDiagram
    class LstmState {
        +Tensor cell
        +Tensor hidden
        +new(cell: Tensor, hidden: Tensor) LstmState
        +initial(shape, device) LstmState
        +slice(slices) LstmState
        +chunk(n, dim) List~LstmState~
        +stack(states, dim) LstmState
        +map_state(f) LstmState
    }

    class LstmCell {
        +usize hidden_size
        +Linear weight_ih
        +Linear weight_hh
        +LayerNorm norm_x
        +LayerNorm norm_h
        +LayerNorm norm_c
        +Dropout dropout
        +forward(x: Tensor<2>, state: LstmState<2>) LstmState<2>
        +init_state(batch_size: usize, device: &Device) LstmState<2>
    }

    class Lstm {
        +LstmCell cell
        +bool bidirectional
        +bool input_forget
        +forward(input: Tensor, state: Option~LstmState~) Tuple
    }

    class BiLstm {
        +Lstm forward_lstm
        +Lstm reverse_lstm
        +forward(input: Tensor, state: Option~LstmState~) Tuple
    }

    LstmCell --> LstmState : "updates"
    Lstm --> LstmCell : "uses"
    BiLstm --> Lstm : "composes"
```
Sources: [crates/burn-nn/src/modules/rnn/lstm/lstm_state.rs:8-143](), [examples/modern-lstm/src/model.rs:26-97]()

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/burn-train/src/components.rs](crates/burn-train/src/components.rs)
- [crates/burn-train/src/learner/base.rs](crates/burn-train/src/learner/base.rs)
- [crates/burn-train/src/learner/supervised/paradigm.rs](crates/burn-train/src/learner/supervised/paradigm.rs)
- [crates/burn-train/src/learner/supervised/strategies/ddp/epoch.rs](crates/burn-train/src/learner/supervised/strategies/ddp/epoch.rs)
- [crates/burn-train/src/learner/supervised/strategies/ddp/strategy.rs](crates/burn-train/src/learner/supervised/strategies/ddp/strategy.rs)
- [crates/burn-train/src/learner/supervised/strategies/ddp/worker.rs](crates/burn-train/src/learner/supervised/strategies/ddp/worker.rs)
- [crates/burn-train/src/learner/supervised/strategies/multi/epoch.rs](crates/burn-train/src/learner/supervised/strategies/multi/epoch.rs)
- [crates/burn-train/src/learner/supervised/strategies/multi/strategy.rs](crates/burn-train/src/learner/supervised/strategies/multi/strategy.rs)
- [crates/burn-train/src/learner/supervised/strategies/single/epoch.rs](crates/burn-train/src/learner/supervised/strategies/single/epoch.rs)
- [crates/burn-train/src/learner/supervised/strategies/single/strategy.rs](crates/burn-train/src/learner/supervised/strategies/single/strategy.rs)
- [crates/burn-train/src/metric/processor/async_wrapper.rs](crates/burn-train/src/metric/processor/async_wrapper.rs)
- [examples/custom-learning-strategy/src/training.rs](examples/custom-learning-strategy/src/training.rs)

</details>



This wiki page provides an overview of the training infrastructure in the Burn deep learning framework. The framework offers a high-level supervised training abstraction with automatic epoch management, metrics, and checkpointing, as well as low-level primitives for custom training loops, distributed data parallel training, and reinforcement learning.

This is a **parent page**. For detailed coverage, see the child pages:  
- [Training Pipeline](#5.1) — The complete training workflow: `TrainStep`/`InferenceStep` traits, `SupervisedTraining` orchestrator, `Learner` builder, the training loop, early stopping, checkpointing, evaluator, and DDP multi-GPU strategies [crates/burn-train/src/learner/supervised/paradigm.rs:43-71]().  
- [Optimizers](#5.2) — Optimizer trait, gradient clipping, `OptimizerAdaptor`, and common optimizer implementations in `burn-optim` (SGD, Adam, AdamW, AdaGrad, RMSProp, LBFGS, Adan, Muon, Lamb, Lion, Adafactor) and gradient accumulation.  
- [Learner Strategies and Metrics](#5.3) — Learning rate schedulers, metric tracking (accuracy, loss, precision, recall, AUROC, BLEU, ROUGE, perplexity), vision metrics (SSIM, PSNR, Dice, FID, LPIPS), metric processors/stores, and rendering (CLI/TUI).  
- [Distributed Training](#5.4) — Distributed training support: the `DistributedBackend` trait in `burn-backend` for all-reduce/reduce/broadcast primitives; the DDP learning strategy; `DistributedConfig` and `CollectiveTensor` types; layer/pipeline parallelism in `burn-core`, and integration with supervised training strategies.  
- [Reinforcement Learning](#5.5) — Reinforcement learning support via the `burn-rl` crate and `burn-train` RL learner. Covers `Environment`, `Policy`, and `PolicyLearner` traits; `RLTraining` orchestrator; off-policy strategies; transition buffers; RL metrics; and the DQN agent example.

---

## Overview

Burn provides flexible approaches to training deep learning models, ranging from ready-to-use orchestrators to fully customizable manual loops:

1. **Supervised Training (`burn-train`)**  
   The `SupervisedTraining` builder coordinates training and validation splits along with metrics and checkpointing. It uses the `Learner` struct as the core orchestrator to manage the model, optimizer, and learning rate scheduler [crates/burn-train/src/learner/supervised/paradigm.rs:43-71](). This orchestrator supports single-device, multi-device, and Distributed Data Parallel (DDP) execution strategies. The training pipeline handles epochs, early stopping, and evaluation automatically.

2. **Custom Training Loops**  
   For complex scenarios such as GANs or fine-tuned control flows, Burn exposes core primitives to manually implement training steps, including explicit backward passes and fine-grained gradient updates using training traits. This offers maximum flexibility beyond the packaged orchestrators.

3. **Optimizers and Learning Rate Schedulers**  
   Burn supports modular optimizers conforming to the underlying optimizer traits, gradient clipping, and adapter patterns for customization [crates/burn-train/src/learner/base.rs:19-51](). Learning rate schedulers provide fine control over dynamic learning rate adjustment during training phases.

4. **Reinforcement Learning**  
   Specialized training orchestrators and traits support reinforcement learning paradigms through the `burn-rl` crate, including policy and environment abstractions, off-policy training strategies, transition replay buffers, and RL-specific metrics.

Sources: [crates/burn-train/src/learner/supervised/paradigm.rs:43-71](), [crates/burn-train/src/learner/base.rs:19-51]()

---

## Core Training Abstractions

### Learner, SupervisedTraining, and Execution Strategies

| Concept                   | Code Entity                 | Role                                                   | Source Location                                         |
|---------------------------|-----------------------------|--------------------------------------------------------|---------------------------------------------------------|
| **Learner**               | `Learner<M>`                | Central orchestrator managing model, optimizer, scheduler | [crates/burn-train/src/learner/base.rs:19-24]()         |
| **SupervisedTraining**    | `SupervisedTraining<M>`     | Configures the training setup; launches training loop    | [crates/burn-train/src/learner/supervised/paradigm.rs:43-71]() |

The `Learner` struct manages training iterations, applying optimizer updates and stepping learning rate schedulers [crates/burn-train/src/learner/base.rs:53-130](). The `SupervisedTraining` builder configures everything needed for orchestrated supervised training: loaders, metrics, progress loggers, early stopping, checkpointing, and execution devices [crates/burn-train/src/learner/supervised/paradigm.rs:43-71]().

Execution strategies abstract hardware configurations supporting training topologies such as single device (`SingleDeviceTrainingStrategy` [crates/burn-train/src/learner/supervised/strategies/single/strategy.rs:10-16]()), multi-device (`MultiDeviceLearningStrategy` [crates/burn-train/src/learner/supervised/strategies/multi/strategy.rs:10-13]()), and Distributed Data Parallel training (`DdpTrainingStrategy` [crates/burn-train/src/learner/supervised/strategies/ddp/strategy.rs:42-47]()).

### Learning Rate Schedulers and Parameter Groups

Learner integrates with learning rate schedulers that adjust the learning rate dynamically during training. Parameter groups enable applying different optimization hyperparameters (e.g., learning rates or weight decays) to subsets of model parameters, supporting fine-grained control essential for transfer learning and complex models [crates/burn-train/src/learner/base.rs:19-51]().

Sources: [crates/burn-train/src/learner/base.rs:19-51](), [crates/burn-train/src/learner/supervised/paradigm.rs:43-71](), [crates/burn-train/src/learner/base.rs:53-130](), [crates/burn-train/src/learner/supervised/strategies/single/strategy.rs:10-16](), [crates/burn-train/src/learner/supervised/strategies/multi/strategy.rs:10-13](), [crates/burn-train/src/learner/supervised/strategies/ddp/strategy.rs:42-47]()

---

## System Diagrams

Training Entity Mapping Diagram:
```mermaid
graph TD
    ST["SupervisedTraining<M>"]
    L["Learner<M>"]
    SDTS["SingleDeviceTrainingStrategy"]
    MDLS["MultiDeviceLearningStrategy"]
    DDPS["DdpTrainingStrategy"]
    TS["TrainingStrategy<M>"]

    ST -- "launches" --> L
    ST -- "uses" --> TS
    TS -- "enum variant" --> SDTS
    TS -- "enum variant" --> MDLS
    TS -- "enum variant" --> DDPS
    SDTS -- "coordinates" --> L
    MDLS -- "coordinates" --> L
    DDPS -- "coordinates" --> L
```

Sources: [crates/burn-train/src/learner/supervised/paradigm.rs:43-71](), [crates/burn-train/src/learner/base.rs:19-24](), [crates/burn-train/src/learner/supervised/strategies/single/strategy.rs:10-16](), [crates/burn-train/src/learner/supervised/strategies/multi/strategy.rs:10-13](), [crates/burn-train/src/learner/supervised/strategies/ddp/strategy.rs:42-47]()

Learning Rate Step Flow Diagram:
```mermaid
sequenceDiagram
    participant L as "Learner<M>"
    participant MLS as "ModuleLrScheduler"
    participant MO as "ModuleOptimizer"
    participant M as "Module"

    L->>MLS: "lr_step()"
    MLS-->>L: "ModuleLearningRate"
    L->>M: "train_step(item)"
    M-->>L: "TrainOutput<TrainingModelOutput<M>>"
    L->>MO: "optimizer_step(grads)"
    MO-->>M: "optimize(optim, lr, grads)"
    M-->>L: "updated_model"
```

Sources: [crates/burn-train/src/learner/base.rs:69-72](), [crates/burn-train/src/learner/base.rs:94-98](), [crates/burn-train/src/learner/base.rs:87-89](), [crates/burn-train/src/learner/base.rs:99-101]()

---

## Child Pages

- [Training Pipeline](#5.1) — The complete training workflow: `TrainStep`/`InferenceStep` traits, `SupervisedTraining` orchestrator, `Learner` builder, training loop, early stopping, checkpointing, evaluator, and learning strategies.
- [Optimizers](#5.2) — Optimizer trait, gradient clipping, `OptimizerAdaptor`, and implementations in `burn-optim` (SGD, Adam, AdamW, AdaGrad, RMSProp, LBFGS, Adan, Muon, Lamb, Lion, Adafactor) and gradient accumulation.
- [Learner Strategies and Metrics](#5.3) — Learning rate schedulers, metric tracking (accuracy, loss, precision, recall, AUROC, BLEU, ROUGE, perplexity), vision metrics (SSIM, PSNR, Dice, FID, LPIPS), metric processors/stores, and rendering (CLI/TUI).
- [Distributed Training](#5.4) — Distributed training: `DistributedBackend` trait for all-reduce/reduce/broadcast primitives, the DDP learning strategy, `DistributedConfig` and `CollectiveTensor` types, layer/pipeline parallelism in `burn-core`, and integration with supervised training.
- [Reinforcement Learning](#5.5) — RL support via `burn-rl` and the `burn-train` RL learner: `Environment`, `Policy`, `PolicyLearner` traits; `RLTraining` orchestrator; off-policy strategies; transition buffers; RL metrics; and the DQN agent example.

Sources: [crates/burn-train/src/learner/base.rs:19-24](), [crates/burn-train/src/learner/supervised/paradigm.rs:43-71]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/burn-train/src/components.rs](crates/burn-train/src/components.rs)
- [crates/burn-train/src/learner/base.rs](crates/burn-train/src/learner/base.rs)
- [crates/burn-train/src/learner/supervised/paradigm.rs](crates/burn-train/src/learner/supervised/paradigm.rs)
- [crates/burn-train/src/learner/supervised/strategies/ddp/epoch.rs](crates/burn-train/src/learner/supervised/strategies/ddp/epoch.rs)
- [crates/burn-train/src/learner/supervised/strategies/ddp/strategy.rs](crates/burn-train/src/learner/supervised/strategies/ddp/strategy.rs)
- [crates/burn-train/src/learner/supervised/strategies/ddp/worker.rs](crates/burn-train/src/learner/supervised/strategies/ddp/worker.rs)
- [crates/burn-train/src/learner/supervised/strategies/multi/epoch.rs](crates/burn-train/src/learner/supervised/strategies/multi/epoch.rs)
- [crates/burn-train/src/learner/supervised/strategies/multi/strategy.rs](crates/burn-train/src/learner/supervised/strategies/multi/strategy.rs)
- [crates/burn-train/src/learner/supervised/strategies/single/epoch.rs](crates/burn-train/src/learner/supervised/strategies/single/epoch.rs)
- [crates/burn-train/src/learner/supervised/strategies/single/strategy.rs](crates/burn-train/src/learner/supervised/strategies/single/strategy.rs)
- [crates/burn-train/src/learner/train_val.rs](crates/burn-train/src/learner/train_val.rs)
- [crates/burn-train/src/metric/processor/async_wrapper.rs](crates/burn-train/src/metric/processor/async_wrapper.rs)
- [examples/custom-image-dataset/src/training.rs](examples/custom-image-dataset/src/training.rs)
- [examples/custom-learning-strategy/src/training.rs](examples/custom-learning-strategy/src/training.rs)
- [examples/guide/src/training.rs](examples/guide/src/training.rs)
- [examples/mnist/src/training.rs](examples/mnist/src/training.rs)
- [examples/simple-regression/src/training.rs](examples/simple-regression/src/training.rs)
- [examples/text-classification/src/training.rs](examples/text-classification/src/training.rs)
- [examples/text-generation/examples/text-generation.rs](examples/text-generation/examples/text-generation.rs)
- [examples/text-generation/src/training.rs](examples/text-generation/src/training.rs)

</details>



## Purpose and Scope

The training pipeline in Burn encompasses the complete workflow for training neural network models, from defining custom training steps and output adapters to executing orchestrator-driven training loops, handling checkpointing, early stopping, evaluation, and multi-device or distributed strategies such as Distributed Data Parallel (DDP).

This page covers the core traits (`TrainStep` and `InferenceStep`), the `SupervisedTraining` orchestrator builder [crates/burn-train/src/learner/supervised/paradigm.rs:43-73](), the `Learner` training state container [crates/burn-train/src/learner/base.rs:18-24](), the training loop implementations via different `SupervisedLearningStrategy`s [crates/burn-train/src/learner/supervised/strategies/single/strategy.rs:45-119](), [crates/burn-train/src/learner/supervised/strategies/multi/strategy.rs:20-106](), metric synchronization (`ItemLazy`), model checkpointing [crates/burn-train/src/learner/base.rs:137-188](), early stopping strategies, evaluators, and multi-device strategies. For specific optimizers, see **5.2 Optimizers**; for learning rate schedulers and metrics, see **5.3 Learner Strategies and Metrics**; for data loading, see **6.1 Dataset API and Batching**.

Sources: [crates/burn-train/src/learner/supervised/paradigm.rs:43-73](), [crates/burn-train/src/learner/base.rs:18-188](), [crates/burn-train/src/learner/supervised/strategies/single/strategy.rs:45-119](), [crates/burn-train/src/learner/supervised/strategies/multi/strategy.rs:20-106]()

---

## 1. Overview and Architecture

The training pipeline isolates the model's forward/backward logic from orchestration concerns such as epoch iteration, batch processing, metric logging, checkpointing, hardware placement, and gradient accumulation.

### System Entity Mapping: Domain Concepts and Code Entities

```mermaid
graph TB
subgraph CodeEntitySpace["Code Entity Space"]
    SupervisedTrainingStruct["SupervisedTraining<M><br/>crates/burn-train/src/learner/supervised/paradigm.rs"]
    LearnerStruct["Learner<M><br/>crates/burn-train/src/learner/base.rs"]
    TrainStepTrait["TrainStep<br/>crates/burn-train/src/learner/train_val.rs"]
    InferenceStepTrait["InferenceStep<br/>crates/burn-train/src/learner/train_val.rs"]
    SingleStrat["SingleDeviceTrainingStrategy<br/>crates/burn-train/src/learner/supervised/strategies/single/strategy.rs"]
    MultiStrat["MultiDeviceLearningStrategy<br/>crates/burn-train/src/learner/supervised/strategies/multi/strategy.rs"]
end

subgraph NaturalLanguageSpace["Domain Concepts"]
    Orchestrator["Supervised Training Orchestrator"]
    StateContainer["Learner State & Optimizer"]
    StepLogic["Training Forward/Backward Step"]
    EvalLogic["Validation Inference Step"]
    SingleGPU["Single-Device Loop"]
    MultiGPU["Multi-Device Sharded/DDP Loop"]
end

Orchestrator --> SupervisedTrainingStruct
StateContainer --> LearnerStruct
StepLogic --> TrainStepTrait
EvalLogic --> InferenceStepTrait
SingleGPU --> SingleStrat
MultiGPU --> MultiStrat
```

This mapping shows:
- The **`SupervisedTraining`** struct is the orchestrator coordinating training, validation, checkpointing, and metric logging [crates/burn-train/src/learner/supervised/paradigm.rs:43-73]().
- The **`Learner`** tracks model parameters, optimizer state, and learning rate scheduler [crates/burn-train/src/learner/base.rs:18-24]().
- The **`TrainStep`** and **`InferenceStep`** traits define the model's training and validation steps, respectively.
- Various training strategies implement the training loop logic, such as **single-device** or **multi-device** (sharded/DDP) [crates/burn-train/src/learner/supervised/strategies/single/strategy.rs:45-119](), [crates/burn-train/src/learner/supervised/strategies/multi/strategy.rs:20-106]().

Sources: [crates/burn-train/src/learner/supervised/paradigm.rs:43-73](), [crates/burn-train/src/learner/base.rs:18-24](), [crates/burn-train/src/learner/supervised/strategies/single/strategy.rs:45-119](), [crates/burn-train/src/learner/supervised/strategies/multi/strategy.rs:20-106]()

---

## 2. Core Training Traits

### `TrainStep` and `InferenceStep`

- **`TrainStep`** defines how a model executes a training iteration:
  - It accepts the model-specific input type (`Self::Input`) [crates/burn-train/src/learner/train_val.rs:49]().
  - Runs forward pass, loss computation, and backward pass [crates/burn-train/src/learner/train_val.rs:61]().
  - Returns a `TrainOutput` containing gradients wrapped in `GradientsParams` alongside training output (`Self::Output`), which must implement `ItemLazy` for asynchronous metric processing [crates/burn-train/src/learner/train_val.rs:51-52]().
  - Has default methods `optimize` and `optimize_multi` for applying optimizer steps [crates/burn-train/src/learner/train_val.rs:73-105]().

- **`InferenceStep`** defines the validation or inference iteration:
  - Accepts `Self::Input` and returns output `Self::Output` which must implement `ItemLazy` [crates/burn-train/src/learner/train_val.rs:111-113]().
  - No gradient or optimizer logic involved [crates/burn-train/src/learner/train_val.rs:123]().

Title: Training Step Dataflow
```mermaid
graph LR
    Input["Input Data"] --> TrainStepImpl["TrainStep::step(&self, item)"]
    TrainStepImpl --> Forward["Forward Pass & Loss Computation"]
    Forward --> Backward["loss.backward()"]
    Backward --> TrainOutputConstruct["TrainOutput::new(module, grads, item)"]
    TrainOutputConstruct --> Learner["Learner / Strategy"]
```

Key methods:
- `TrainStep::step(item)` runs forward and backward, collects gradients into `TrainOutput` [crates/burn-train/src/learner/train_val.rs:61]().
- `TrainStep::optimize` applies optimizer step to model using the gradients and learning rate [crates/burn-train/src/learner/train_val.rs:73-83]().
- `InferenceStep::step(item)` runs inference pass returning validation output [crates/burn-train/src/learner/train_val.rs:123]().

Sources: [crates/burn-train/src/learner/train_val.rs:47-124]()

---

## 3. The `Learner` and Orchestration

### `SupervisedTraining` Builder

`SupervisedTraining<M>` is a configurable orchestrator structure to launch supervised learning on a model `M` implementing `LearnerModel` [crates/burn-train/src/learner/supervised/paradigm.rs:43-73](). It bundles:
- Training and validation dataloaders (`TrainLoader<M>`, `ValidLoader<M>`) [crates/burn-train/src/learner/supervised/paradigm.rs:33-36]()
- Metrics tracking and event processing pipeline [crates/burn-train/src/learner/supervised/paradigm.rs:38-41]()
- Checkpointing handlers for model, optimizer, and scheduler state [crates/burn-train/src/learner/supervised/paradigm.rs:47-51]()
- Early stopping configuration [crates/burn-train/src/learner/supervised/paradigm.rs:64]()
- Training strategy (single device, multi device, or DDP) [crates/burn-train/src/learner/supervised/paradigm.rs:65]()

### `Learner<M>`

- Maintains model parameters (`model: M`) and training state including [crates/burn-train/src/learner/base.rs:18-24]():
  - `ModuleOptimizer` [crates/burn-train/src/learner/base.rs:21]()
  - `ModuleLrScheduler` [crates/burn-train/src/learner/base.rs:22]()
  - Current `ModuleLearningRate` [crates/burn-train/src/learner/base.rs:23]()

- Provides methods to [crates/burn-train/src/learner/base.rs:53-134]():
  - Fork model to devices (`fork`) [crates/burn-train/src/learner/base.rs:55-57]()
  - Execute train step (`train_step` delegating to `TrainStep`) [crates/burn-train/src/learner/base.rs:87-89]()
  - Apply optimizer step (`optimizer_step`) with provided gradients and LR [crates/burn-train/src/learner/base.rs:98-102]()
  - Load/save model and optimizer state from checkpoint records [crates/burn-train/src/learner/base.rs:117-133]()

Title: Learner Execution Flow
```mermaid
graph TB
    SupervisedTraining["SupervisedTraining<M>"] -->|".with_training_strategy(...)"| Strategy["SupervisedLearningStrategy::fit()"]
    Strategy --> LearnerInst["Learner<M>"]
    LearnerInst -->|"train_step()"| ModelTrain["TrainStep::step()"]
    LearnerInst -->|"optimizer_step()"| ModelOpt["ModuleOptimizer::step()"]
    Strategy --> Checkpointer["LearningCheckpointer"]
    Strategy --> EarlyStop["EarlyStoppingStrategy"]
```

Sources: [crates/burn-train/src/learner/supervised/paradigm.rs:33-73](), [crates/burn-train/src/learner/base.rs:18-134]()

---

## 4. Execution Strategies & Training Loops

Training loops are implemented via the `SupervisedLearningStrategy<M>` trait, which exposes a `fit` function that performs the epoch and batch iterations [crates/burn-train/src/learner/supervised/strategies/single/strategy.rs:45-119]().

### Single Device Strategy

- **`SingleDeviceTrainingStrategy`** runs training and validation on a single device sequentially [crates/burn-train/src/learner/supervised/strategies/single/strategy.rs:10-17]().
- Uses `TrainingLoop` iterator for epoch progress [crates/burn-train/src/learner/supervised/strategies/single/strategy.rs:20-43]().
- Runs through training and validation epochs, processing and logging metrics [crates/burn-train/src/learner/supervised/strategies/single/strategy.rs:66-115]().

Title: Single Device Training Strategy Loop
```mermaid
graph TB
    TrainingLoop["TrainingLoop Iterator"] --> Epoch["Epoch N"]
    Epoch --> StartSplitTrain["Start Training Split Event"]
    Epoch --> RunTrainEpoch["Run SingleDeviceTrainEpoch::run()"]
    RunTrainEpoch --> EndSplitTrain["End Training Split Event"]
    Epoch --> EarlyStopCheck["Early Stopping Check"]
    Epoch --> Checkpoint["Checkpoint Save/Delete"]
    Epoch --> StartSplitValid["Start Validation Split Event"]
    Epoch --> RunValidEpoch["Run SingleDeviceValidEpoch::run()"]
    RunValidEpoch --> EndSplitValid["End Validation Split Event"]
    Epoch --> EndEpochEvent["End Epoch Event"]
    Epoch --> InterruptCheck["Interrupter Check"]
```

### Multi-Device Strategy

- **`MultiDeviceLearningStrategy`** handles multi-GPU or multi-device sharded training [crates/burn-train/src/learner/supervised/strategies/multi/strategy.rs:10-18]().
- Splits the training dataloader across devices (`split_dataloader`) [crates/burn-train/src/learner/supervised/strategies/multi/strategy.rs:34]().
- Coordinates multi-device training epochs (`MultiDeviceTrainEpoch`), and single-device validation epoch [crates/burn-train/src/learner/supervised/strategies/multi/strategy.rs:43-48]().

### Execution Strategy System Mapping

```mermaid
graph TB
    subgraph CodeEntitySpaceExecution["Training Execution Strategy Entities"]
    SingleStratCode["SingleDeviceTrainingStrategy<br/>crates/burn-train/src/learner/supervised/strategies/single/strategy.rs"]
    MultiStratCode["MultiDeviceLearningStrategy<br/>crates/burn-train/src/learner/supervised/strategies/multi/strategy.rs"]
    LoopIter["TrainingLoop<br/>crates/burn-train/src/learner/supervised/strategies/single/strategy.rs"]
    end

    subgraph ConceptualFlow["Training Loop Execution Concepts"]
    SingleExec["Single-Device Fit Flow"]
    MultiExec["Multi-Device Sharded Fit Flow"]
    EpochIter["Epoch Progress Iterator"]
    end

    SingleExec --> SingleStratCode
    MultiExec --> MultiStratCode
    EpochIter --> LoopIter
```

Sources: [crates/burn-train/src/learner/supervised/strategies/single/strategy.rs:10-119](), [crates/burn-train/src/learner/supervised/strategies/multi/strategy.rs:10-106]()

---

## 5. Checkpointing, Early Stopping, and Evaluation

### Checkpointing

- Managed by `LearningCheckpointer`, which combines async checkpointers for the model, optimizer, and scheduler states [crates/burn-train/src/learner/base.rs:137-160]().
- Uses a `CheckpointingStrategy` trait to decide when to save and/or delete checkpoints [crates/burn-train/src/learner/base.rs:163-187]().
- Built-in strategies include keep-last-N and metric-based checkpointing [crates/burn-train/src/learner/supervised/paradigm.rs:105-115]().

### Early Stopping

- Controlled by `EarlyStoppingStrategy` trait references [crates/burn-train/src/learner/supervised/paradigm.rs:64]().
- `MetricEarlyStoppingStrategy` monitors a metric over epochs and stops training if no improvement is detected over a configured number of epochs [examples/mnist/src/training.rs:104-110]().

### Evaluation and Metrics

- After training, evaluation passes track metrics via `MetricsTraining` and `MetricsEvaluation` event structures [crates/burn-train/src/metric/processor/async_wrapper.rs:10-11]().
- Metrics are tracked asynchronously via event processors to avoid blocking training threads [crates/burn-train/src/metric/processor/async_wrapper.rs:10-11]().

Sources: [crates/burn-train/src/learner/supervised/paradigm.rs:64-115](), [crates/burn-train/src/learner/base.rs:137-187](), [examples/mnist/src/training.rs:104-110](), [crates/burn-train/src/metric/processor/async_wrapper.rs:10-11]()

---

## 6. Metric Synchronization and Data Flow (`ItemLazy`)

To avoid blocking training progress or leaking autodiff graphs (tapes) during metrics computation, training and validation outputs implement the `ItemLazy` trait.
- `ItemLazy` requires syncing device streams and detaching tensors from the autodiff backend [crates/burn-train/src/learner/train_val.rs:51-52]().
- This allows transferring outputs safely to asynchronous metric processing threads.

Sources: [crates/burn-train/src/learner/train_val.rs:51-52]()

---

## Summary Diagram of the Training Pipeline Architecture

Title: Training Pipeline Architecture
```mermaid
graph TD
    subgraph TrainingPipeline["Training Pipeline Components"]
    
    ST["SupervisedTraining<M>"]
    Lrn["Learner<M>"]
    TS["TrainStep"]
    IS["InferenceStep"]
    Strats["SupervisedLearningStrategy"]
    CP["LearningCheckpointer"]
    ES["EarlyStoppingStrategy"]
    EP["AsyncProcessorTraining"]
    DL["DataLoader"]
    EventStore["LogEventStore"]
    ItemLazy["ItemLazy"]
    
    ST --> Strats
    ST --> CP
    ST --> ES
    ST --> EP
    Strats --> Lrn
    Strats --> DL
    Lrn --> TS
    Lrn --> IS
    EP --> EventStore
    EventStore --> ES
    TS --> ItemLazy
    IS --> ItemLazy
    end
```

Sources: [crates/burn-train/src/learner/supervised/paradigm.rs:43-124](), [crates/burn-train/src/learner/base.rs:18-188]()

---

# References

- [`crates/burn-train/src/learner/base.rs:18-188`]()
- [`crates/burn-train/src/learner/supervised/paradigm.rs:43-124`]()
- [`crates/burn-train/src/learner/supervised/strategies/single/strategy.rs:10-119`]()
- [`crates/burn-train/src/learner/supervised/strategies/multi/strategy.rs:10-106`]()
- [`crates/burn-train/src/learner/train_val.rs:47-124`]()
- [`crates/burn-train/src/metric/processor/async_wrapper.rs:10-11`]()
- [`examples/mnist/src/training.rs:104-110`]()

---

# Page: Optimizers

# Optimizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burn-book/src/building-blocks/optimizer.md](burn-book/src/building-blocks/optimizer.md)
- [crates/burn-optim/src/grad_clipping/base.rs](crates/burn-optim/src/grad_clipping/base.rs)
- [crates/burn-optim/src/optim/adafactor.rs](crates/burn-optim/src/optim/adafactor.rs)
- [crates/burn-optim/src/optim/adafactor/tests.rs](crates/burn-optim/src/optim/adafactor/tests.rs)
- [crates/burn-optim/src/optim/adagrad.rs](crates/burn-optim/src/optim/adagrad.rs)
- [crates/burn-optim/src/optim/adam.rs](crates/burn-optim/src/optim/adam.rs)
- [crates/burn-optim/src/optim/adamw.rs](crates/burn-optim/src/optim/adamw.rs)
- [crates/burn-optim/src/optim/adan.rs](crates/burn-optim/src/optim/adan.rs)
- [crates/burn-optim/src/optim/lamb.rs](crates/burn-optim/src/optim/lamb.rs)
- [crates/burn-optim/src/optim/lbfgs.rs](crates/burn-optim/src/optim/lbfgs.rs)
- [crates/burn-optim/src/optim/lion.rs](crates/burn-optim/src/optim/lion.rs)
- [crates/burn-optim/src/optim/mod.rs](crates/burn-optim/src/optim/mod.rs)
- [crates/burn-optim/src/optim/module/mod.rs](crates/burn-optim/src/optim/module/mod.rs)
- [crates/burn-optim/src/optim/module/module_optimizer.rs](crates/burn-optim/src/optim/module/module_optimizer.rs)
- [crates/burn-optim/src/optim/module/parameter_context.rs](crates/burn-optim/src/optim/module/parameter_context.rs)
- [crates/burn-optim/src/optim/module/record/mod.rs](crates/burn-optim/src/optim/module/record/mod.rs)
- [crates/burn-optim/src/optim/muon.rs](crates/burn-optim/src/optim/muon.rs)
- [crates/burn-optim/src/optim/rmsprop.rs](crates/burn-optim/src/optim/rmsprop.rs)
- [crates/burn-optim/src/optim/sgd.rs](crates/burn-optim/src/optim/sgd.rs)

</details>



This page documents the optimizer system in the Burn deep learning framework (`burn-optim`), which provides the infrastructure for updating model parameters during training using computed gradients. Optimizers implement various gradient-based optimization algorithms and integrate seamlessly with training loops and modules via `ModuleOptimizer`.

Sources: [crates/burn-optim/src/optim/mod.rs:1-41]()

## Core Architecture

The optimizer system is built around the `Optimizer` trait, which defines the high-level interface for updating individual parameter tensors. Most optimizers are implemented using a modular approach where the algorithm logic is decoupled from parameter traversal.

### Optimizer Trait and ModuleOptimizer

The `Optimizer` trait defines the core update logic for a single parameter tensor. Its signature involves a single step that consumes a learning rate (`LearningRate`), a parameter tensor (`Tensor<D>`), the corresponding gradient tensor (`Tensor<D>`), and an optional state (`Option<Self::State<D>>`), returning a tuple of the updated tensor and the updated state.

`ModuleOptimizer` is an adaptor that enables applying these tensor-level optimizers to a full `Module` [crates/burn-optim/src/optim/module/module_optimizer.rs:48-62](). It traverses trainable parameters via `Module::map`, retrieves matching gradients by `ParamId`, selects the appropriate optimizer group, manages state, and applies gradient clipping [crates/burn-optim/src/optim/module/module_optimizer.rs:115-196]().

### Optimizer Architecture Bridge from Traits to Module Execution

```mermaid
graph TB
    subgraph "CodeEntitySpace_Traits"
        OptimizerTrait["Optimizer"]
        StepFunction["step"]
        ToDeviceFunction["to_device"]
        OptimizerTrait -->|"defines"| StepFunction
        OptimizerTrait -->|"defines"| ToDeviceFunction
    end

    subgraph "CodeEntitySpace_Module"
        ModuleOptimizerStruct["ModuleOptimizer"]
        OptimizerGroupStruct["OptimizerGroup"]
        OptimizationContextStruct["OptimizationContext"]
        ModuleStep["step_common"]
        WithGroup["with_group"]
        
        ModuleOptimizerStruct -->|"contains"| OptimizerGroupStruct
        ModuleOptimizerStruct -->|"caches"| OptimizationContextStruct
        ModuleOptimizerStruct -->|"calls"| ModuleStep
        ModuleOptimizerStruct -->|"configures"| WithGroup
    end

    OptimizerTrait -.->|"Implemented by specific optimizers & type erased via DynOptimizer"| ModuleOptimizerStruct
```

Sources: [crates/burn-optim/src/optim/module/module_optimizer.rs:27-180]()

## Gradient Management

### GradientsParams and Accumulation

Gradients in Burn are stored and passed around using the `GradientsParams` type, which represents gradients keyed by `ParamId` [burn-book/src/building-blocks/optimizer.md:60-75](). For scenarios requiring gradient accumulation—simulating larger batch sizes by accumulating gradients over multiple steps before updating—`GradientsAccumulator` provides aggregation facilities prior to calling `ModuleOptimizer::step` [burn-book/src/building-blocks/optimizer.md:77-80]().

### Gradient Clipping

To prevent exploding gradients during training, Burn supports gradient clipping integrated with `ModuleOptimizer` and configured using `GradientClippingConfig` [crates/burn-optim/src/optim/module/module_optimizer.rs:58-62]().

#### Gradient Clipping Types

| Type           | Config Variant                  | Description                                                  |
|----------------|--------------------------------|--------------------------------------------------------------|
| Clip by Value  | `GradientClippingConfig::Value(f32)` | Clamps every gradient component to the interval `[-threshold, threshold]` [crates/burn-optim/src/grad_clipping/base.rs:10-12](), [crates/burn-optim/src/grad_clipping/base.rs:61-68](). |
| Clip by Norm   | `GradientClippingConfig::Norm(f32)`  | Scales gradients such that their L2 norm does not exceed the `max_norm` [crates/burn-optim/src/grad_clipping/base.rs:14-16](), [crates/burn-optim/src/grad_clipping/base.rs:70-88](). |

Sources: [crates/burn-optim/src/optim/module/module_optimizer.rs:58-113](), [crates/burn-optim/src/grad_clipping/base.rs:10-88](), [burn-book/src/building-blocks/optimizer.md:60-80]()

## Optimizer Implementations

`burn-optim` provides several production-ready optimizers implementing the `Optimizer` trait:

| Optimizer | Config Type | Summary and Key Features |
|-----------|-------------|--------------------------|
| **SGD** | `SgdConfig` | Stochastic gradient descent with optional momentum and weight decay [crates/burn-optim/src/optim/sgd.rs:16-32](). |
| **Adam** | `AdamConfig` | Adaptive moment estimation tracking first and second order moments [crates/burn-optim/src/optim/adam.rs:22-50](). Supports AMSGrad. |
| **AdamW** | `AdamWConfig` | Adam variant with decoupled weight decay, cautious weight decay, and AMSGrad [crates/burn-optim/src/optim/adamw.rs:17-57](). |
| **AdaGrad** | `AdaGradConfig` | Adapts learning rates inversely to the cumulative sum of squared gradients [crates/burn-optim/src/optim/adagrad.rs:17-34](). |
| **RMSProp** | `RmsPropConfig` | Maintains moving average of squared gradients [crates/burn-optim/src/optim/rmsprop.rs:16-81](). Supports centered RMSProp and momentum. |
| **LBFGS** | `LbfgsConfig` | Quasi-Newton second-order method using curvature information and strong Wolfe line search [crates/burn-optim/src/optim/lbfgs.rs:20-224](). |
| **Adan** | `AdanConfig` | Adaptive Nesterov Momentum Algorithm tracking three moments [crates/burn-optim/src/optim/adan.rs:20-54](). |
| **Muon** | `MuonConfig` | Specialized for 2D weight matrices; adjusts learning rates by aspect ratio and applies Newton-Schulz iterations [crates/burn-optim/src/optim/muon.rs:31-160](). |
| **Adafactor** | `AdafactorConfig` | Memory-efficient optimizer tracking factored second moments for row/column dimensions [burn-book/src/building-blocks/optimizer.md:29-32](). |
| **Lamb** | `LambConfig` | Layer-wise Adaptive Moments optimizer for large-batch training. |
| **Lion** | `LionConfig` | Sign-based optimizer maintaining a single momentum tensor. |

### AdamW Detailed Features

`AdamW` implements decoupled weight decay and cautious weight decay (which zeroes decay when the tensor sign and first-order momentum disagree) [crates/burn-optim/src/optim/adamw.rs:31-36](), [crates/burn-optim/src/optim/adamw.rs:87-95]().

### LBFGS Line Search

LBFGS uses `strong_wolfe` line search satisfying the Armijo condition and curvature condition, leveraging `cubic_interpolate` to find step sizes [crates/burn-optim/src/optim/lbfgs.rs:24-56](), [crates/burn-optim/src/optim/lbfgs.rs:70-84]().

### Muon Learning Rate Adjustment

Muon adjusts learning rates per parameter shape via `AdjustLrFn` (`Original` vs `MatchRmsAdamW`), maintaining stable training dynamics across rectangular weight matrices [crates/burn-optim/src/optim/muon.rs:31-180]().

Sources: [crates/burn-optim/src/optim/mod.rs:7-40](), [crates/burn-optim/src/optim/sgd.rs:16-96](), [crates/burn-optim/src/optim/adam.rs:22-90](), [crates/burn-optim/src/optim/adamw.rs:17-112](), [crates/burn-optim/src/optim/adagrad.rs:17-73](), [crates/burn-optim/src/optim/rmsprop.rs:16-140](), [crates/burn-optim/src/optim/lbfgs.rs:20-224](), [crates/burn-optim/src/optim/adan.rs:20-133](), [crates/burn-optim/src/optim/muon.rs:31-180](), [burn-book/src/building-blocks/optimizer.md:29-32]()

## State Management and Persistence

Each optimizer maintains internal state per parameter tensor keyed by `ParamId` [crates/burn-optim/src/optim/module/module_optimizer.rs:61-62](). `ModuleOptimizer` can serialize states into an `OptimizerRecord` for checkpointing and resuming training [crates/burn-optim/src/optim/module/module_optimizer.rs:199-210]().

### Optimizer State Persistence and Serialization Data Flow

```mermaid
graph TB
    subgraph "CodeEntitySpace_Persistence"
        ModuleOptim["ModuleOptimizer"]
        OptRecord["OptimizerRecord"]
        RecordTensor["RecordTensor"]
        BurnPackWriter["burn_pack::Writer"]
        BurnPackReader["burn_pack::Reader"]
        DiskFile["BurnpackFile"]

        ModuleOptim -->|"to_record()"| OptRecord
        OptRecord -->|"contains"| RecordTensor
        OptRecord -->|"into_writer() / into_bytes()"| BurnPackWriter
        BurnPackWriter -->|"writes"| DiskFile
        DiskFile -->|"reads"| BurnPackReader
        BurnPackReader -->|"OptimizerRecord::from_bytes()"| OptRecord
        OptRecord -->|"load_record()"| ModuleOptim
    end
```

States move to target devices when calling `to_device` on optimizer states [crates/burn-optim/src/optim/module/module_optimizer.rs:59-62](), [crates/burn-optim/src/optim/module/module_optimizer.rs:199-210]().

Sources: [crates/burn-optim/src/optim/module/module_optimizer.rs:59-62](), [crates/burn-optim/src/optim/module/module_optimizer.rs:199-210]()

---

# Page: Learner Strategies and Metrics

# Learner Strategies and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_typos.toml](_typos.toml)
- [burn-book/src/building-blocks/metric.md](burn-book/src/building-blocks/metric.md)
- [crates/burn-tensor/src/tensor/api/autodiff.rs](crates/burn-tensor/src/tensor/api/autodiff.rs)
- [crates/burn-train/src/checkpoint/strategy/metric.rs](crates/burn-train/src/checkpoint/strategy/metric.rs)
- [crates/burn-train/src/evaluator/base.rs](crates/burn-train/src/evaluator/base.rs)
- [crates/burn-train/src/evaluator/builder.rs](crates/burn-train/src/evaluator/builder.rs)
- [crates/burn-train/src/learner/classification.rs](crates/burn-train/src/learner/classification.rs)
- [crates/burn-train/src/learner/early_stopping.rs](crates/burn-train/src/learner/early_stopping.rs)
- [crates/burn-train/src/learner/regression.rs](crates/burn-train/src/learner/regression.rs)
- [crates/burn-train/src/learner/sequence.rs](crates/burn-train/src/learner/sequence.rs)
- [crates/burn-train/src/learner/summary.rs](crates/burn-train/src/learner/summary.rs)
- [crates/burn-train/src/lib.rs](crates/burn-train/src/lib.rs)
- [crates/burn-train/src/logger/metric.rs](crates/burn-train/src/logger/metric.rs)
- [crates/burn-train/src/logger/progress.rs](crates/burn-train/src/logger/progress.rs)
- [crates/burn-train/src/metric/acc.rs](crates/burn-train/src/metric/acc.rs)
- [crates/burn-train/src/metric/auc_pr.rs](crates/burn-train/src/metric/auc_pr.rs)
- [crates/burn-train/src/metric/auroc.rs](crates/burn-train/src/metric/auroc.rs)
- [crates/burn-train/src/metric/base.rs](crates/burn-train/src/metric/base.rs)
- [crates/burn-train/src/metric/bleu.rs](crates/burn-train/src/metric/bleu.rs)
- [crates/burn-train/src/metric/classification.rs](crates/burn-train/src/metric/classification.rs)
- [crates/burn-train/src/metric/confusion_stats.rs](crates/burn-train/src/metric/confusion_stats.rs)
- [crates/burn-train/src/metric/cuda.rs](crates/burn-train/src/metric/cuda.rs)
- [crates/burn-train/src/metric/fbetascore.rs](crates/burn-train/src/metric/fbetascore.rs)
- [crates/burn-train/src/metric/hamming.rs](crates/burn-train/src/metric/hamming.rs)
- [crates/burn-train/src/metric/iteration.rs](crates/burn-train/src/metric/iteration.rs)
- [crates/burn-train/src/metric/loss.rs](crates/burn-train/src/metric/loss.rs)
- [crates/burn-train/src/metric/mae.rs](crates/burn-train/src/metric/mae.rs)
- [crates/burn-train/src/metric/mod.rs](crates/burn-train/src/metric/mod.rs)
- [crates/burn-train/src/metric/mse.rs](crates/burn-train/src/metric/mse.rs)
- [crates/burn-train/src/metric/perplexity.rs](crates/burn-train/src/metric/perplexity.rs)
- [crates/burn-train/src/metric/precision.rs](crates/burn-train/src/metric/precision.rs)
- [crates/burn-train/src/metric/processor/base.rs](crates/burn-train/src/metric/processor/base.rs)
- [crates/burn-train/src/metric/processor/full.rs](crates/burn-train/src/metric/processor/full.rs)
- [crates/burn-train/src/metric/processor/metrics.rs](crates/burn-train/src/metric/processor/metrics.rs)
- [crates/burn-train/src/metric/processor/minimal.rs](crates/burn-train/src/metric/processor/minimal.rs)
- [crates/burn-train/src/metric/processor/mod.rs](crates/burn-train/src/metric/processor/mod.rs)
- [crates/burn-train/src/metric/processor/rl_processor.rs](crates/burn-train/src/metric/processor/rl_processor.rs)
- [crates/burn-train/src/metric/r2_score.rs](crates/burn-train/src/metric/r2_score.rs)
- [crates/burn-train/src/metric/recall.rs](crates/burn-train/src/metric/recall.rs)
- [crates/burn-train/src/metric/regression.rs](crates/burn-train/src/metric/regression.rs)
- [crates/burn-train/src/metric/rouge.rs](crates/burn-train/src/metric/rouge.rs)
- [crates/burn-train/src/metric/state.rs](crates/burn-train/src/metric/state.rs)
- [crates/burn-train/src/metric/store/aggregate.rs](crates/burn-train/src/metric/store/aggregate.rs)
- [crates/burn-train/src/metric/store/base.rs](crates/burn-train/src/metric/store/base.rs)
- [crates/burn-train/src/metric/store/log.rs](crates/burn-train/src/metric/store/log.rs)
- [crates/burn-train/src/metric/top_k_acc.rs](crates/burn-train/src/metric/top_k_acc.rs)
- [crates/burn-train/src/metric/vision/dice.rs](crates/burn-train/src/metric/vision/dice.rs)
- [crates/burn-train/src/metric/vision/mod.rs](crates/burn-train/src/metric/vision/mod.rs)
- [crates/burn-train/src/metric/vision/ms_ssim.rs](crates/burn-train/src/metric/vision/ms_ssim.rs)
- [crates/burn-train/src/metric/vision/psnr.rs](crates/burn-train/src/metric/vision/psnr.rs)
- [crates/burn-train/src/metric/vision/ssim.rs](crates/burn-train/src/metric/vision/ssim.rs)
- [crates/burn-train/src/renderer/base.rs](crates/burn-train/src/renderer/base.rs)
- [crates/burn-train/src/renderer/cli.rs](crates/burn-train/src/renderer/cli.rs)
- [crates/burn-train/src/renderer/mod.rs](crates/burn-train/src/renderer/mod.rs)
- [crates/burn-train/src/renderer/tui/progress.rs](crates/burn-train/src/renderer/tui/progress.rs)
- [crates/burn-train/src/renderer/tui/renderer.rs](crates/burn-train/src/renderer/tui/renderer.rs)
- [crates/burn-train/src/renderer/tui/status.rs](crates/burn-train/src/renderer/tui/status.rs)
- [examples/custom-renderer/src/lib.rs](examples/custom-renderer/src/lib.rs)

</details>



This page documents the metric tracking system, learning rate scheduling infrastructure, event processing, and rendering/monitoring tools within the `burn-train` and `burn-optim` crates. It covers how training progress is measured, how hyperparameters such as learning rate evolve over steps, how metrics are stored and processed asynchronously, and how signals are rendered via TUI and CLI interfaces.

---

## Metric System Architecture

The Burn metric system decouples model execution from evaluation tracking. Model outputs are converted into metric-specific inputs via the `Adaptor` trait [crates/burn-train/src/metric/base.rs:134-142](), ensuring that metrics remain independent of particular model definitions. The core is the `Metric` trait, which defines update, compute, and clear semantics [crates/burn-train/src/metric/base.rs:80-125]().

### Core Traits and Data Flow

- **`Metric` Trait**: Defines associated input type, `name()`, `update()`, `compute()`, and `clear()` methods used to accumulate and finalize metric values during training [crates/burn-train/src/metric/base.rs:80-125]().
- **`Adaptor<T>` Trait**: Bridges model output structs to metric input types by defining how training/evaluation outputs adapt into specific metric inputs [crates/burn-train/src/metric/base.rs:134-142]().
- **`Numeric` Trait**: Specialized sub-trait for scalar numeric metrics supporting incremental access through `value()`, `running_value()`, and `final_value()` [crates/burn-train/src/metric/base.rs:178-190]().
- **`ItemLazy` Trait**: Allows deferred synchronization of tensor data off the GPU or autodiff backend asynchronously on background worker threads, preventing blocking of training steps during metric collection [crates/burn-train/src/metric/processor/base.rs:72-80](), [crates/burn-train/src/learner/classification.rs:32-48]().
- **`MetricMetadata`**: Provides contextual information such as current iteration, learning rate state, and progress snapshots for metrics to incorporate contextual awareness during updates [crates/burn-train/src/metric/base.rs:7-17]().

Title: "Metric Adaptation and Update Flow"
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace
        MO["ClassificationOutput"]
        AD["AdaptorTraitImplementation"]
    end

    subgraph CodeEntitySpace
        MI["AccuracyInput"]
        MT["AccuracyMetric"]
        UP["AccuracyMetric::update"]
        SE["SerializedEntry"]
        NMS["NumericMetricState"]
    end

    MO -->|"adapt()"| AD
    AD --> MI
    MI --> UP
    MT --> UP
    UP --> SE
    UP -->|"numeric extraction"| NMS
```
Sources: [crates/burn-train/src/metric/base.rs:1-205](), [crates/burn-train/src/metric/mod.rs:1-89](), [crates/burn-train/src/metric/processor/base.rs:55-136](), [crates/burn-train/src/learner/classification.rs:20-54]()

---

## Built-in Metric Types

Burn ships with a comprehensive set of common metrics for monitoring performance across classification, regression, sequence prediction, and vision domains.

### Classification and General Metrics

| Metric Name            | Purpose                                         | Input Type & Location                                         |
|-----------------------|------------------------------------------------|-------------------------------------------------------------|
| Accuracy              | Percentage of correct categorical predictions | `AccuracyInput` — `crates/burn-train/src/metric/acc.rs`     |
| TopKAccuracy          | Target present within top K logits             | `TopKAccuracyInput` — `crates/burn-train/src/metric/top_k_acc.rs` |
| Precision             | Precision (TP / (TP + FP))                      | `ConfusionStatsInput` — `crates/burn-train/src/metric/precision.rs` |
| Recall                | Recall (TP / (TP + FN))                         | `ConfusionStatsInput` — `crates/burn-train/src/metric/recall.rs` |
| FBetaScore            | Fβ-score harmonic mean of precision and recall| `ConfusionStatsInput` — `crates/burn-train/src/metric/fbetascore.rs` |
| AUROC                 | Area under ROC curve (One-vs-Rest)             | `ConfusionStatsInput` — `crates/burn-train/src/metric/auroc.rs` |
| AUC-PR                | Area under Precision-Recall curve               | `ConfusionStatsInput` — `crates/burn-train/src/metric/auc_pr.rs` |
| Loss                  | Reports scalar loss values from the model      | `LossInput` — `crates/burn-train/src/metric/loss.rs`        |
| Perplexity            | Evaluates probability models on text sequences | `PerplexityInput` — `crates/burn-train/src/metric/perplexity.rs` |
| CharErrorRate (CER)   | Character error rate for sequences              | `CerInput` — `crates/burn-train/src/metric/cer.rs`          |
| WordErrorRate (WER)   | Word error rate for sequences                    | `WerInput` — `crates/burn-train/src/metric/wer.rs`          |
| HammingScore          | Multi-label label-based accuracy score          | `HammingScoreInput` — `crates/burn-train/src/metric/hamming.rs` |
| BLEU                  | Machine translation score measure                | `BleuInput` — `crates/burn-train/src/metric/bleu.rs`        |
| ROUGE-L               | Recall-Oriented Understudy for Gisting Evaluation (L variant) | `RougeLInput` — `crates/burn-train/src/metric/rouge.rs`     |

These metrics provide detailed feedback in supervised training scenarios via their respective input types, often adapting outputs like `ClassificationOutput` which bundles loss, model outputs (logits/scores), and targets [crates/burn-train/src/learner/classification.rs:20-30]().

Example output struct for single-label classification:

```rust,ignore
#[derive(new)]
pub struct ClassificationOutput {
    pub loss: Tensor<1>,
    pub output: Tensor<2>,
    pub targets: Tensor<1, Int>,
}

impl Adaptor<AccuracyInput> for ClassificationOutput {
    fn adapt(&self) -> AccuracyInput {
        AccuracyInput::new(self.output.clone(), self.targets.clone())
    }
}
```
[crates/burn-train/src/learner/classification.rs:20-54]()

Sources: [crates/burn-train/src/metric/mod.rs:34-83](), [crates/burn-train/src/metric/precision.rs:1-198](), [crates/burn-train/src/metric/auroc.rs:1-194](), [crates/burn-train/src/metric/acc.rs:1-216](), [crates/burn-train/src/learner/classification.rs:1-141]()

---

### Vision Metrics

The vision metrics collection, conditioned on the `vision` feature, evaluates image quality and segmentation similarity in computer vision benchmarks.

Title: "Vision Metrics Module Hierarchy"
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace
        VT["VisionTasks"]
    end

    subgraph CodeEntitySpace
        VM["VisionMetricModule"]
        SSIM["SsimMetric"]
        MSSSIM["MsSsimMetric"]
        PSNR["PsnrMetric"]
        DICE["DiceMetric"]
        FID["FidMetric"]
        LPIPS["LpipsMetric"]
        DISTS["DistsMetric"]
        AFINE["AfineMetric"]
    end

    VT --> VM
    VM --> SSIM
    VM --> MSSSIM
    VM --> PSNR
    VM --> DICE
    VM --> FID
    VM --> LPIPS
    VM --> DISTS
    VM --> AFINE
```
Sources: [burn-book/src/building-blocks/metric.md:31-41](), [crates/burn-train/src/metric/vision/mod.rs:1-17](), [crates/burn-train/src/metric/vision/ssim.rs:1-193](), [crates/burn-train/src/metric/vision/dice.rs:1-213]()

| Metric           | Description                                                | Configuration Parameters                                |
|------------------|------------------------------------------------------------|---------------------------------------------------------|
| SSIM             | Structural Similarity Index Measure using Gaussian kernel  | `SsimMetricConfig` with pixel_range, k1, k2, kernel_size, sigma |
| MS-SSIM          | Multi-scale SSIM across image resolutions                  | `MsSsimMetricConfig`                                    |
| PSNR             | Peak Signal-to-Noise Ratio for image reconstruction quality| `PsnrMetricConfig`                                      |
| Dice             | Dice coefficient evaluating overlap between binary masks   | `DiceMetricConfig`                                      |
| FID              | Frechet Inception Distance for generative model evaluation | `FidMetricConfig`                                       |
| LPIPS            | Learned Perceptual Image Patch Similarity                  | `LpipsMetricConfig`                                     |
| DISTS            | Deep Image Structure and Texture Similarity                | `DistsMetricConfig`                                     |
| A-FINE           | Adaptive Fidelity-Naturalness Evaluator based on CLIP      | `AfineMetricConfig`                                     |

All vision metrics accept tensors with shape `[N, C, H, W]` representing batch, channels, height, and width respectively and validate input shapes appropriately.

Sources: [burn-book/src/building-blocks/metric.md:31-41](), [crates/burn-train/src/metric/vision/mod.rs:1-17](), [crates/burn-train/src/metric/vision/ssim.rs:1-193]()

---

## Learning Rate Schedulers

Learning rate schedulers in Burn produce stepwise adjustments to optimizer learning rates during training to facilitate convergence and generalization. They are part of the `burn-optim` crate and expose scheduling parameters via `ModuleLearningRate` structures that tie into metric metadata [crates/burn-train/src/metric/base.rs:5-16]().

### Supported Scheduler Types

- **Cosine Annealing**: Smooth decay following a cosine function, often with warm restarts.
- **Linear**: Gradually changes learning rate linearly from a start to an end.
- **Exponential**: Decays learning rate exponentially by a fixed factor per step.
- **Noam Scheduler**: Combines warm-up with inverse square root decay for Transformer optimizers.
- **Step Scheduler**: Decays learning rate by a factor every predefined step intervals.
- **Sequential Scheduler**: Chains multiple schedulers sequentially over training ranges.
- **Composed Schedulers**: Combine schedules by sum, product, or average reductions.

Sources: [burn-book/src/building-blocks/metric.md:28-28](), [crates/burn-train/src/metric/base.rs:1-17]()

---

## Metric Processors and Event Store

During the learner loop, raw training/inference outputs flow as events that must be processed, stored, and aggregated for reporting and early stopping [crates/burn-train/src/metric/processor/base.rs:12-67]().

### Event Processing Pipeline

- **`EventProcessorTraining`**: Handles incoming training (`process_train`) and validation (`process_valid`) events to accumulate batch-wise metric updates [crates/burn-train/src/metric/processor/base.rs:83-97]().
- **`EventProcessorEvaluation`**: Operates on evaluation/test split events, coordinating final reporting after epochs [crates/burn-train/src/metric/processor/base.rs:112-140]().
- **`FullEventProcessorTraining`**: Combines metric computation, calls to event logging, updates to `EventStoreClient` (local event database), and dispatches rendering updates to UI or logger sinks [crates/burn-train/src/metric/processor/full.rs:12-72]().
- **`MinimalEventProcessor`**: A lighter weight event processor implementation for logging minimal CLI updates and writing to the event store [crates/burn-train/src/metric/processor/minimal.rs:13-33]().
- **`MetricEarlyStoppingStrategy`**: Queries validation metrics from the event store following epochs and applies stopping criteria to halt training early [crates/burn-train/src/learner/early_stopping.rs:46-115]().

Title: "Event Processing and Storage Data Flow"
```mermaid
graph TD
    subgraph TrainingPipeline
        LS["SupervisedTraining"]
        EE["LearnerEvent"]
    end

    subgraph StorageAndProcessing
        FEP["FullEventProcessorTraining"]
        ESC["EventStoreClient"]
        ESS["MetricEarlyStoppingStrategy"]
    end

    subgraph RenderingInfrastructure
        MR["TuiMetricsRendererWrapper"]
        NMS["NumericMetricsState"]
        LMS["LearnerSummary"]
    end

    LS -->|"emits events"| EE
    EE --> FEP
    FEP -->|"store updates"| ESC
    ESC --> ESS
    FEP -->|"renderer update"| MR
    MR --> NMS
    FEP -->|"process end"| LMS
```
Sources: [crates/burn-train/src/metric/processor/base.rs:1-196](), [crates/burn-train/src/metric/processor/full.rs:1-93](), [crates/burn-train/src/learner/early_stopping.rs:46-115](), [crates/burn-train/src/metric/processor/minimal.rs:1-164]()

---

## Rendering and Monitoring

Burn provides terminal user interface (TUI) and command line interface (CLI) renderers to monitor real-time training metrics, displaying progress, metric values, and learning rate schedules efficiently [crates/burn-train/src/renderer/tui/renderer.rs:66-76]().

### TUI Renderer

Built on top of the `ratatui` crate, `TuiMetricsRendererWrapper` asynchronously handles event updates pushing data to terminal widgets [crates/burn-train/src/renderer/tui/renderer.rs:66-131](). It provides:

- **`NumericMetricsState`**: Maintains state for all numeric metrics with historical buffers for trend visualization and selection management [crates/burn-train/src/renderer/tui/metric_numeric.rs:57-80]().
- **`LearnerSummary`**: Collects final aggregate metrics and timing stats at the end of a training or evaluation run [crates/burn-train/src/renderer/tui/renderer.rs:48-64]().

Sources: [crates/burn-train/src/renderer/tui/renderer.rs:6-186](), [crates/burn-train/src/metric/processor/full.rs:9-93](), [crates/burn-train/src/renderer/tui/metric_numeric.rs:57-80]()

---

# Summary

This section of the Burn framework covers:

- Comprehensive metric tracking with extensible inputs and adaptors.
- Specialized metrics for classification, text, sequence, and vision tasks.
- Advanced learning rate scheduling supporting multiple decay and warmup strategies.
- Event-driven processing with asynchronous metric storage and early stopping integration.
- Rich rendering interfaces using terminal UI and CLI for training monitoring.

---

# References

- Metric system base, adaptors, and definitions: `crates/burn-train/src/metric/base.rs`
- Metric implementations including Accuracy, Precision, AUROC, BLEU, etc.: `crates/burn-train/src/metric/*.rs`
- Built-in classification output definitions and adaptations: `crates/burn-train/src/learner/classification.rs`
- Vision metrics detail and configs: `crates/burn-train/src/metric/vision/*.rs`
- Metric processors and event store: `crates/burn-train/src/metric/processor/base.rs`, `full.rs`, `minimal.rs`
- Rendering infrastructure and numeric states: `crates/burn-train/src/renderer/tui/renderer.rs`, `metric_numeric.rs`
- Early stopping strategy usage: `crates/burn-train/src/learner/early_stopping.rs`
- Learning rate scheduler metadata linkage: `crates/burn-train/src/metric/base.rs`

Sources:  
[burn-book/src/building-blocks/metric.md:1-122](), [crates/burn-train/src/metric/base.rs:1-205](), [crates/burn-train/src/metric/mod.rs:1-89](), [crates/burn-train/src/metric/acc.rs:1-216](), [crates/burn-train/src/metric/top_k_acc.rs:1-221](), [crates/burn-train/src/metric/precision.rs:1-198](), [crates/burn-train/src/metric/auroc.rs:1-194](), [crates/burn-train/src/metric/vision/mod.rs:1-17](), [crates/burn-train/src/metric/vision/ssim.rs:1-193](), [crates/burn-train/src/metric/vision/dice.rs:1-213](), [crates/burn-train/src/metric/processor/base.rs:1-196](), [crates/burn-train/src/metric/processor/full.rs:1-93](), [crates/burn-train/src/metric/processor/minimal.rs:1-164](), [crates/burn-train/src/renderer/tui/renderer.rs:6-186](), [crates/burn-train/src/renderer/tui/metric_numeric.rs:57-80](), [crates/burn-train/src/learner/early_stopping.rs:46-115]()

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burn-book/src/performance/distributed-computing.md](burn-book/src/performance/distributed-computing.md)
- [crates/burn-backend-tests/tests/tensor/collective.rs](crates/burn-backend-tests/tests/tensor/collective.rs)
- [crates/burn-core/src/module/parallel/base.rs](crates/burn-core/src/module/parallel/base.rs)
- [crates/burn-core/src/module/parallel/mod.rs](crates/burn-core/src/module/parallel/mod.rs)
- [crates/burn-core/src/module/parallel/model.rs](crates/burn-core/src/module/parallel/model.rs)
- [crates/burn-core/src/module/parallel/parts.rs](crates/burn-core/src/module/parallel/parts.rs)
- [crates/burn-core/src/module/parallel/pipeline.rs](crates/burn-core/src/module/parallel/pipeline.rs)
- [crates/burn-core/src/module/parallel/schedule.rs](crates/burn-core/src/module/parallel/schedule.rs)
- [crates/burn-core/src/module/parallel/signal.rs](crates/burn-core/src/module/parallel/signal.rs)
- [crates/burn-core/tests/autodiff_signal.rs](crates/burn-core/tests/autodiff_signal.rs)
- [crates/burn-core/tests/layer_placement.rs](crates/burn-core/tests/layer_placement.rs)
- [crates/burn-cubecl/src/fusion.rs](crates/burn-cubecl/src/fusion.rs)
- [crates/burn-cubecl/src/ops/collective.rs](crates/burn-cubecl/src/ops/collective.rs)
- [crates/burn-cubecl/src/ops/mod.rs](crates/burn-cubecl/src/ops/mod.rs)
- [crates/burn-fusion/src/client.rs](crates/burn-fusion/src/client.rs)
- [crates/burn-fusion/src/lib.rs](crates/burn-fusion/src/lib.rs)
- [crates/burn-fusion/src/op.rs](crates/burn-fusion/src/op.rs)
- [crates/burn-fusion/src/ops/collective.rs](crates/burn-fusion/src/ops/collective.rs)
- [crates/burn-fusion/src/ops/mod.rs](crates/burn-fusion/src/ops/mod.rs)
- [crates/burn-fusion/src/server.rs](crates/burn-fusion/src/server.rs)
- [crates/burn-fusion/src/stream/execution/base.rs](crates/burn-fusion/src/stream/execution/base.rs)
- [crates/burn-fusion/src/stream/execution/mod.rs](crates/burn-fusion/src/stream/execution/mod.rs)
- [crates/burn-fusion/src/stream/execution/ordering.rs](crates/burn-fusion/src/stream/execution/ordering.rs)
- [crates/burn-fusion/src/stream/multi.rs](crates/burn-fusion/src/stream/multi.rs)
- [crates/burn-fusion/src/stream/multi/tests.rs](crates/burn-fusion/src/stream/multi/tests.rs)
- [crates/burn-fusion/src/stream/queue/base.rs](crates/burn-fusion/src/stream/queue/base.rs)
- [crates/burn-fusion/src/stream/queue/execution.rs](crates/burn-fusion/src/stream/queue/execution.rs)
- [crates/burn-remote/src/transport/iroh/server.rs](crates/burn-remote/src/transport/iroh/server.rs)
- [crates/burn-router/src/fusion.rs](crates/burn-router/src/fusion.rs)
- [examples/layer-parallelism-text/src/finetune.rs](examples/layer-parallelism-text/src/finetune.rs)
- [examples/layer-parallelism-text/src/layered.rs](examples/layer-parallelism-text/src/layered.rs)
- [examples/p2p-remote-training/src/lib.rs](examples/p2p-remote-training/src/lib.rs)

</details>



Distributed training in Burn enables scaling model training across multiple devices or nodes, splitting models across devices, and running distributed data-parallel (DDP) or tensor-parallel workloads. This page details backend collective primitives, collective tensor operations, the DDP learning strategy, group interpreters (`burn-shard`), and layer/pipeline parallelism in `burn-core`.

---

## 1. Distributed Tensor Operations and Collective Primitives

At the core of Burn's distributed capabilities are backend primitives for collective communication across a group of devices [crates/burn-backend/src/backend/ops/collective.rs:10-18](). The `CollectiveOps` trait defines collective primitives that backends implement (with `EmulatedCollectives` providing default emulations via ordinary tensor ops and transfers) [crates/burn-backend/src/backend/ops/collective.rs:18-113]().

| Operation | Member `i` receives | Source Citation |
| :--- | :--- | :--- |
| `Tensor::all_reduce(tensors, op)` | `op` over every member's tensor | [burn-book/src/performance/distributed-computing.md:25-25]() |
| `Tensor::all_gather(tensors, dim)` | every member's tensor, concatenated in member order | [burn-book/src/performance/distributed-computing.md:26-26]() |
| `Tensor::reduce_scatter(tensors, dim, op)` | chunk `i` of `op` over every member's tensor | [burn-book/src/performance/distributed-computing.md:27-27]() |
| `Tensor::all_to_all(tensors, split, concat)` | chunk `i` of every member's tensor, concatenated | [burn-book/src/performance/distributed-computing.md:28-28]() |
| `Tensor::broadcast(tensor, devices)` | the tensor, on each of `devices` | [burn-book/src/performance/distributed-computing.md:29-29]() |

Reductions accept numeric tensors (float or int), while others accept any kind including bool [burn-book/src/performance/distributed-computing.md:31-31](). Quantized tensors are refused by collectives [burn-book/src/performance/distributed-computing.md:31-32]().

Sources: [crates/burn-backend/src/backend/ops/collective.rs:10-113](), [burn-book/src/performance/distributed-computing.md:16-32]()

---

## 2. Distributed Data Parallel (DDP) Training

DDP maintains one model replica on each device and splits training input across them. Each replica performs local forward/backward passes, and Burn all-reduces the gradients before applying optimizer updates [burn-book/src/performance/distributed-computing.md:56-61]().

`DistributedConfig` and `ReduceOperation` configure gradient aggregation [burn-book/src/performance/distributed-computing.md:48-55]().

```rust
let devices = Device::enumerate(DeviceType::Cuda).into_vec();
let strategy = ExecutionStrategy::ddp(
    devices,
    DistributedConfig {
        all_reduce_op: ReduceOperation::Mean,
    },
);
```

Sources: [burn-book/src/performance/distributed-computing.md:48-75]()

---

## 3. Sharded Backend and Tensor Parallelism (`burn-shard`)

For tensor parallelism (such as Megatron-style MLPs), the `burn-shard` crate provides `ShardBackend`, `ShardedComputeDevice`, and `ShardClient` [crates/burn-shard/src/lib.rs:1-6](), [crates/burn-shard/src/backend/mod.rs:14-18](). The `ShardBackend` runs any backend's operations by interpreting how they should be sharded across member devices [crates/burn-shard/src/lib.rs:6-6]().

- **`ShardedComputeDevice`**: Represents a group of devices that collectively form a single logical compute device. It lists its member devices in order [crates/burn-shard/tests/shard_backend.rs:57-61]().
- **`ShardBackend`**: A backend that operates on sharded tensors. It uses an `OpPlan` to determine how operations are executed across its member devices [crates/burn-shard/src/backend/plan.rs:39-52]().
- **`ShardedTensor`**: Represents a tensor whose data is split across multiple member devices. It can be `Float`, `Int`, `Bool`, or `Quantized` [crates/burn-shard/src/backend/tensor.rs:10-16]().
- **`Sharding`**: An enum defining how a tensor is distributed: `Replicated` (on every member), `Split` (along one dimension), or `PartialSum` (a partial sum across members) [crates/burn-shard/src/lib.rs:19-19]().
- **`OpPlan`**: Determines the required input shardings, resulting output shardings, and execution strategy (`EveryMember`, `FirstMemberCopied`, `Collective`, `Refused`) for a given operation [crates/burn-shard/src/backend/plan.rs:15-34]().
    - An `OpPlan` is derived from an `OpClass` (e.g., `Elementwise`, `Matmul`, `Reduction`) [crates/burn-shard/src/backend/plan.rs:141-147]().
    - Operations without a specific rule, or those requiring conflicting shardings, are "gathered" and run whole on every member [crates/burn-shard/src/backend/plan.rs:50-52](), [crates/burn-shard/src/backend/plan.rs:124-131]().
- **`ElementwiseRule`**: Defines how element-wise operations handle shardings, particularly for `PartialSum` and `Split` shardings, considering the operation's `Linearity` [crates/burn-shard/src/rules/elementwise.rs:6-11]().

The `burn-dispatch` crate integrates `burn-shard` by providing `DispatchTensor::from_shards` and `DispatchTensor::into_shards` methods, allowing `DispatchTensor` to handle sharded tensors [crates/burn-dispatch/src/shard.rs:23-70]().

Sources: [crates/burn-shard/src/lib.rs:1-6](), [crates/burn-shard/src/backend/mod.rs:14-18](), [crates/burn-shard/src/backend/plan.rs:15-34](), [crates/burn-shard/src/backend/plan.rs:39-52](), [crates/burn-shard/src/backend/plan.rs:124-131](), [crates/burn-shard/src/backend/plan.rs:141-147](), [crates/burn-shard/src/backend/tensor.rs:10-16](), [crates/burn-shard/src/rules/elementwise.rs:6-11](), [crates/burn-shard/src/lib.rs:19-19](), [crates/burn-shard/tests/shard_backend.rs:57-61](), [crates/burn-dispatch/src/shard.rs:23-70]()

---

## 4. Layer and Pipeline Parallelism in `burn-core`

When models exceed single-device memory limits, layer parallelism splits models by whole layers across several devices [burn-book/src/performance/distributed-computing.md:95-100]().

- **`LayerParallelism` trait**: Defines a model's `InputLayer`, `HiddenLayer`, and `OutputLayer`, along with methods to access and deconstruct them into a `LayerSequence` [crates/burn-core/src/module/parallel/base.rs:60-80]().
- **`DistributedLayeredModel`**: Wraps a `LayerParallelism` model and a `LayerPlacement`, executing forward passes across stage devices and moving intermediate signals [crates/burn-core/src/module/parallel/model.rs:14-55]().
- **`LayerPlacement`**: Maps layers to specific target devices by stages or memory [burn-book/src/performance/distributed-computing.md:134-136]().
- **`LayerPipeline`**: Manages pipelined batch execution across split model stages [crates/burn-core/src/module/parallel/pipeline.rs:14-20]().

Sources: [burn-book/src/performance/distributed-computing.md:95-146](), [crates/burn-core/src/module/parallel/base.rs:60-80](), [crates/burn-core/src/module/parallel/model.rs:14-105](), [crates/burn-core/src/module/parallel/pipeline.rs:14-20]()

---

## 5. Data Flow and Code Entity Mappings

The following diagrams bridge natural language concepts to code entities for both DDP training and layer parallelism.

Title: "DDP Training Architecture and Execution Flow"
```mermaid
flowchart TD
    SupervisedTraining["SupervisedTraining::launch"] --> DdpStrategy["ExecutionStrategy::ddp / DdpTrainingStrategy"]
    DdpStrategy --> SplitDataloader["split_dataloader"]
    SplitDataloader --> SpawnWorkers["DdpWorker::start"]
    
    SpawnWorkers --> MainWorker["DdpWorker (Main)"]
    SpawnWorkers --> SecWorker["DdpWorker (Secondary)"]
    
    MainWorker --> TrainEpochMain["DdpTrainEpoch::run"]
    SecWorker --> TrainEpochSec["DdpTrainEpoch::run"]
    
    TrainEpochMain --> TrainStep["Learner::train_step"]
    TrainEpochSec --> TrainStep
    
    TrainStep --> CollectiveOps["CollectiveOps::float_all_reduce"]
    CollectiveOps --> EmulatedCollectives["EmulatedCollectives / NCCL"]
    EmulatedCollectives --> OptimizerStep["Learner::optimizer_step"]
```

Sources: [burn-book/src/performance/distributed-computing.md:48-90](), [crates/burn-backend/src/backend/ops/collective.rs:18-52]()

Title: "Layer Parallelism and Model Sharding Code Entities"
```mermaid
flowchart TD
    ModelStruct["Model (impl LayerParallelism)"] --> LayerSeq["LayerSequence"]
    LayerSeq --> InputLayer["InputLayer (Embedding)"]
    LayerSeq --> HiddenLayers["HiddenLayer (Block / Tanh)"]
    LayerSeq --> OutputLayer["OutputLayer (Head / Linear)"]
    
    LayerPlacement["LayerPlacement::even"] --> DistributedModel["DistributedLayeredModel::new"]
    InputLayer --> DistributedModel
    HiddenLayers --> DistributedModel
    OutputLayer --> DistributedModel
    
    DistributedModel --> ForwardPass["DistributedLayeredModel::forward"]
    ForwardPass --> StageExecution["HeldStage::forward"]
    StageExecution --> DeviceTransfer["Tensor::to_device"]
```

Sources: [burn-book/src/performance/distributed-computing.md:95-146](), [crates/burn-core/src/module/parallel/model.rs:14-192](), [crates/burn-core/src/module/parallel/base.rs:60-100]()

---

# Page: Reinforcement Learning

# Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/burn-rl/Cargo.toml](crates/burn-rl/Cargo.toml)
- [crates/burn-rl/README.md](crates/burn-rl/README.md)
- [crates/burn-rl/src/transition_buffer/base.rs](crates/burn-rl/src/transition_buffer/base.rs)
- [crates/burn-rl/src/transition_buffer/mod.rs](crates/burn-rl/src/transition_buffer/mod.rs)
- [crates/burn-rl/src/transition_buffer/slice_access.rs](crates/burn-rl/src/transition_buffer/slice_access.rs)
- [crates/burn-train/src/learner/rl/off_policy.rs](crates/burn-train/src/learner/rl/off_policy.rs)
- [crates/burn-train/src/learner/rl/paradigm.rs](crates/burn-train/src/learner/rl/paradigm.rs)
- [crates/burn-train/src/learner/rl/strategy.rs](crates/burn-train/src/learner/rl/strategy.rs)
- [crates/burn-train/src/learner/supervised/strategies/base.rs](crates/burn-train/src/learner/supervised/strategies/base.rs)
- [examples/dqn-agent/src/agent.rs](examples/dqn-agent/src/agent.rs)
- [examples/import-model-weights/src/bin/convert.rs](examples/import-model-weights/src/bin/convert.rs)

</details>



## Purpose and Scope

This page details the reinforcement learning (RL) support in the Burn ecosystem, primarily enabled by the `burn-rl` crate and the RL-specific learner within `burn-train`. The framework provides abstractions and components to implement environments, agents (policies), experience replay buffers, training orchestration, off-policy strategies, evaluation metrics, and example agents such as DQN.

The content covers the foundational traits (`Environment`, `Policy`, `PolicyLearner`), the RL training orchestrator (`RLTraining`), transition buffers for storing experiences, RL-specific metrics, and a DQN agent example demonstrating practical usage.

Sources: [crates/burn-train/src/learner/rl/paradigm.rs:27-72](), [crates/burn-rl/src/transition_buffer/base.rs:7-154](), [crates/burn-rl/Cargo.toml:1-25]()

---

## Core Abstractions

The reinforcement learning system is centered on three primary traits which establish the interface between the environment, the policy (agent), and the learning procedure.

### Environment

The `Environment` trait models the external world with which the agent interacts. It abstracts the state transitions, actions, observations, and rewards. Environments typically expose a state representation and a means of stepping the environment forward in time with an action input.

The environment can be constructed via an `EnvironmentInit` trait to provide controlled initialization and configuration [crates/burn-train/src/learner/rl/paradigm.rs:53-73]().

### Policy and PolicyLearner

- **Policy**: Defines the agent's decision-making rule by mapping from observations to an action distribution [crates/burn-rl/README.md:9-11](). Policies expose a functional `forward` interface to compute this mapping, allowing for stochastic or deterministic behavior.

- **PolicyLearner**: Extends upon `Policy` by including training capabilities [crates/burn-rl/README.md:9-11](). It can update its parameters given batched experience, supports checkpointing via a serializable `Record`, and contains logic to improve behavior through repeated environment interactions.

This setup clearly separates the interaction loop (policy acting on environment observations) from the learning mechanics (policy updating parameters from experience).

### Data Flow: Environment to Agent

The data flow and transformations between environment state, observations, and agent actions have an explicit structure:

Data Flow from Environment to Agent
```mermaid
graph TD
    subgraph "EnvironmentSpace"
        Environment["Environment"]
        EState["State"]
        EAction["Action"]
    end

    subgraph "PolicySpace"
        Policy["Policy"]
        Observation["Observation"]
        Action["Action"]
        ActionDistribution["ActionDistribution"]
    end

    subgraph "ConversionLayer"
        ToObservation["ToObservation"]
        ToAction["ToAction"]
    end

    EState --> ToObservation
    ToObservation --> Observation
    Observation --> Policy
    Policy --> ActionDistribution
    ActionDistribution --> Action
    Action --> ToAction
    ToAction --> EAction
```
Sources: [crates/burn-train/src/learner/rl/paradigm.rs:52-72](), [crates/burn-rl/src/transition_buffer/base.rs:7-19]()

---

## Training Orchestration

`RLTraining` is the main struct orchestrating reinforcement learning experiments [crates/burn-train/src/learner/rl/paradigm.rs:27-51](). It manages environment stepping, policy updates, checkpointing, and metric reporting.

### Key Components

- **Learning Strategy**: Defines how experiences are collected and used to update the policy [crates/burn-train/src/learner/rl/strategy.rs:35-42](). The default is an `OffPolicyStrategy` that samples experiences from a replay buffer asynchronously and performs gradient steps [crates/burn-train/src/learner/rl/off_policy.rs:45-54]().

- **Checkpointer**: Saves the state of policy parameters and agent-related state like optimizer progress, encapsulated as `RLPolicyRecord` and `RLAgentRecord` respectively [crates/burn-train/src/learner/rl/paradigm.rs:27-33]().

- **Event Store**: A `LogEventStore` collects and aggregates training metrics for both environment episodes and policy training steps [crates/burn-train/src/learner/rl/paradigm.rs:40-41]().

### Off-Policy Learning Strategy

Off-policy methods update the policy using experiences generated by a behavior policy stored in a transition buffer, decoupling data generation and learning steps:

Off-Policy Training Loop Execution
```mermaid
graph TD
    Start_Loop["StartTrainingLoop"] --> EnvStep["RunEnvironmentSteps"]
    EnvStep --> BufferPush["StoreTransitionsInBuffer"]
    BufferPush --> WarmupCheck{"HasWarmupCompleted"}
    WarmupCheck -- "No" --> EvalCheck
    WarmupCheck -- "Yes" --> SampleBatch["SampleTransitionBatch"]
    SampleBatch --> PolicyUpdate["UpdatePolicyWithBatch"]
    PolicyUpdate --> EnvUpdate["UpdateEnvironmentPolicy"]
    EnvUpdate --> EvalCheck
    EvalCheck{"IsEvaluationDue"}
    EvalCheck -- "Yes" --> RunEvaluation["RunEvaluationEpisodes"]
    RunEvaluation --> Checkpoint["SaveCheckpoints"]
    Checkpoint --> Start_Loop
    EvalCheck -- "No" --> Start_Loop
```
Each loop iteration steps the environment, stores experiences, performs policy updates when the buffer is sufficiently populated, and checkpoints or evaluates periodically [crates/burn-train/src/learner/rl/off_policy.rs:109-170]().

Sources: [crates/burn-train/src/learner/rl/paradigm.rs:27-115](), [crates/burn-train/src/learner/rl/strategy.rs:35-95](), [crates/burn-train/src/learner/rl/off_policy.rs:45-170]()

---

## Transition Buffers

The `TransitionBuffer` is a tensor-backed, memory efficient experience replay buffer [crates/burn-rl/src/transition_buffer/base.rs:35-50](). It supports circular overwriting and efficient slice access for batch sampling.

| Component | Description |
| :--- | :--- |
| `Transition` | A tuple $(s, s', a, r, \text{done})$ representing a single experience [crates/burn-rl/src/transition_buffer/base.rs:7-19](). |
| `TransitionBatch` | A batched tensor form of multiple transitions for minibatch training [crates/burn-rl/src/transition_buffer/base.rs:22-33](). |
| `SliceAccess` | Trait enabling efficient subslicing of tensor-backed data [crates/burn-rl/src/transition_buffer/slice_access.rs:11-21](). |
| `TransitionBuffer::sample` | Samples random batched experiences by indexing slices [crates/burn-rl/src/transition_buffer/base.rs:116-154](). |

This buffer supports storing and sampling large collections of experiences for off-policy updates.

Sources: [crates/burn-rl/src/transition_buffer/base.rs:7-154](), [crates/burn-rl/src/transition_buffer/slice_access.rs:11-21]()

---

## RL-Specific Metrics

Burn provides dedicated metrics to track reinforcement learning progress and control checkpoints.

- **Cumulative Reward**: The total reward accumulated in an episode. This metric is often used for checkpoint decisions by `MetricCheckpointingStrategy` [crates/burn-train/src/learner/rl/paradigm.rs:98-105]().

- **Episode Length**: Tracks the number of steps per episode, useful to monitor the efficiency and progress towards task completion [crates/burn-train/src/learner/rl/paradigm.rs:8-10]().

- **Metric Registration**: `RLTraining` exposes APIs to register numeric and text metrics through `metrics_train()`, `metrics_agent()`, and `text_metrics_train()` methods for user customization [crates/burn-train/src/learner/rl/paradigm.rs:161-173]().

Sources: [crates/burn-train/src/learner/rl/paradigm.rs:8-10](), [crates/burn-train/src/learner/rl/paradigm.rs:98-105](), [crates/burn-train/src/learner/rl/paradigm.rs:161-173]()

---

## Implementation Example: DQN Agent

The example DQN (Deep Q-Network) agent illustrates assembling components to build a functional RL agent with Burn [examples/dqn-agent/src/agent.rs:216-230]().

### Architecture Overview

DQN Agent Class Structure
```mermaid
classDiagram
    class DQN {
        +model: M
        +set_model(M)
    }
    class DqnState {
        +model: ModuleRecord
    }
    class MlpNet {
        +linears: Vec~Linear~
        +forward(ObservationTensor) DiscreteLogitsTensor
    }
    class ObservationTensor {
        +state: Tensor
        +batch(Vec~Self~) Self
    }

    DQN o-- MlpNet : "uses"
    DQN ..|> Policy : "implements"
    DqnState ..|> PolicyState : "implements"
    MlpNet ..|> DiscreteActionModel : "implements"
    ObservationTensor ..|> SliceAccess : "implements"
    ObservationTensor ..|> Batchable : "implements"
```
Sources: [examples/dqn-agent/src/agent.rs:27-132](), [examples/dqn-agent/src/agent.rs:196-230]()

### Key Details

- The DQN agent defines a multilayer perceptron (`MlpNet`) to estimate Q-values given observations [examples/dqn-agent/src/agent.rs:53-58]().
- `ObservationTensor` implements required traits to support efficient batch operations and buffer slice access [examples/dqn-agent/src/agent.rs:82-129]().
- The policy uses an epsilon-greedy strategy to balance exploration and exploitation [examples/dqn-agent/src/agent.rs:156-175]().
- Transition buffer stores `ObservationTensor` and corresponding policy outputs for replay [crates/burn-rl/src/transition_buffer/base.rs:35-50]().
- A target network variant is present for more stable Q-target computation with soft-update synchronization [examples/dqn-agent/src/agent.rs:177-194]().

This example showcases how custom models and Burn traits combine into an RL agent.

Sources: [examples/dqn-agent/src/agent.rs:27-230](), [crates/burn-rl/src/transition_buffer/base.rs:35-50]()

---

## System Overview from Natural Language to Code Entities

This diagram maps RL concepts to their implementing code entities:

Mapping of RL Concepts to Code Entities
```mermaid
graph TD
    NL_Environment["Natural Language: Environment"] --> Code_Env["Trait: Environment (crates/burn-train/src/learner/rl/paradigm.rs)"]
    NL_Policy["Natural Language: Policy"] --> Code_Policy["Trait: Policy (crates/burn-train/src/learner/rl/paradigm.rs)"]
    NL_PolicyLearner["Natural Language: PolicyLearner"] --> Code_PolicyLearner["Trait: PolicyLearner (crates/burn-train/src/learner/rl/paradigm.rs)"]
    NL_TrainingLoop["Natural Language: Training Loop"] --> Code_RLTraining["Struct: RLTraining (crates/burn-train/src/learner/rl/paradigm.rs)"]
    NL_OffPolicy["Natural Language: OffPolicyStrategy"] --> Code_OffPolicy["Struct: OffPolicyStrategy (crates/burn-train/src/learner/rl/strategy.rs)"]
    NL_TransitionBuffer["Natural Language: TransitionBuffer"] --> Code_TransitionBuffer["Struct: TransitionBuffer (crates/burn-rl/src/transition_buffer/base.rs)"]
    NL_DQNAgent["Natural Language: DQN Agent Example"] --> Code_DQN["Struct: DQN (examples/dqn-agent/src/agent.rs)"]

    Code_Env --> Code_RLTraining
    Code_Policy --> Code_RLTraining
    Code_PolicyLearner --> Code_RLTraining
    Code_OffPolicy --> Code_RLTraining
    Code_TransitionBuffer --> Code_OffPolicy
    Code_DQN --> Code_PolicyLearner
```
Sources: [crates/burn-train/src/learner/rl/paradigm.rs:1-115](), [crates/burn-train/src/learner/rl/strategy.rs:30-95](), [crates/burn-rl/src/transition_buffer/base.rs:7-154](), [examples/dqn-agent/src/agent.rs:216-230]()

---

## Key Reinforcement Learning Components

| Concept | Code Entity / File | Description |
| :--- | :--- | :--- |
| Environment | Trait `Environment` (`crates/burn-train/src/learner/rl/paradigm.rs`) | Defines the external environment interface for RL agents. |
| Policy | Trait `Policy` (`crates/burn-train/src/learner/rl/paradigm.rs`) | Maps observations to action distributions. |
| PolicyLearner | Trait `PolicyLearner` (`crates/burn-train/src/learner/rl/paradigm.rs`) | Extends Policy with trainable parameters and updates. |
| RLTraining | Struct `RLTraining` (`crates/burn-train/src/learner/rl/paradigm.rs`) | Orchestrates the RL training loop, checkpointing, and metrics. |
| OffPolicyStrategy | Off-policy training strategy (`crates/burn-train/src/learner/rl/strategy.rs`) | Implements off-policy training behavior decoupling sampling and updates. |
| TransitionBuffer | Struct `TransitionBuffer` (`crates/burn-rl/src/transition_buffer/base.rs`) | Efficient replay buffer for experience storage and sampling. |
| DQN Agent Example | Struct `DQN` (`examples/dqn-agent/src/agent.rs`) | Demonstrates a functional Deep Q-Network RL agent. |

Sources: [crates/burn-train/src/learner/rl/paradigm.rs:1-115](), [crates/burn-train/src/learner/rl/strategy.rs:30-95](), [crates/burn-rl/src/transition_buffer/base.rs:7-154](), [examples/dqn-agent/src/agent.rs:216-230]()

---

## References

- `burn-train` crate: reinforcement learning paradigm and trainer — [crates/burn-train/src/learner/rl/paradigm.rs:1-115]()
- Off-policy strategy and update — [crates/burn-train/src/learner/rl/strategy.rs:30-95]()
- Transition buffers and experience replay — [crates/burn-rl/src/transition_buffer/base.rs:7-154]()
- DQN agent example — [examples/dqn-agent/src/agent.rs:216-230]()

Sources: [crates/burn-train/src/learner/rl/paradigm.rs:1-115](), [crates/burn-train/src/learner/rl/strategy.rs:30-95](), [crates/burn-rl/src/transition_buffer/base.rs:7-154](), [examples/dqn-agent/src/agent.rs:216-230]()

---

# Page: Data Loading

# Data Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burn-book/src/building-blocks/dataset.md](burn-book/src/building-blocks/dataset.md)
- [crates/burn-communication/src/util.rs](crates/burn-communication/src/util.rs)
- [crates/burn-core/src/data/dataloader/base.rs](crates/burn-core/src/data/dataloader/base.rs)
- [crates/burn-core/src/data/dataloader/batch.rs](crates/burn-core/src/data/dataloader/batch.rs)
- [crates/burn-core/src/data/dataloader/batcher.rs](crates/burn-core/src/data/dataloader/batcher.rs)
- [crates/burn-core/src/data/dataloader/builder.rs](crates/burn-core/src/data/dataloader/builder.rs)
- [crates/burn-core/src/data/dataloader/multithread.rs](crates/burn-core/src/data/dataloader/multithread.rs)
- [crates/burn-core/src/data/dataloader/split.rs](crates/burn-core/src/data/dataloader/split.rs)
- [crates/burn-core/src/data/dataloader/strategy.rs](crates/burn-core/src/data/dataloader/strategy.rs)
- [crates/burn-dataset/src/dataset/base.rs](crates/burn-dataset/src/dataset/base.rs)
- [crates/burn-dataset/src/dataset/dataframe.rs](crates/burn-dataset/src/dataset/dataframe.rs)
- [crates/burn-dataset/src/dataset/iterator.rs](crates/burn-dataset/src/dataset/iterator.rs)
- [crates/burn-dataset/src/dataset/mod.rs](crates/burn-dataset/src/dataset/mod.rs)
- [crates/burn-dataset/src/lib.rs](crates/burn-dataset/src/lib.rs)
- [crates/burn-dataset/src/transform/mod.rs](crates/burn-dataset/src/transform/mod.rs)
- [crates/burn-dataset/src/transform/options.rs](crates/burn-dataset/src/transform/options.rs)
- [crates/burn-dataset/src/transform/partial.rs](crates/burn-dataset/src/transform/partial.rs)
- [crates/burn-dataset/src/transform/sampler.rs](crates/burn-dataset/src/transform/sampler.rs)
- [crates/burn-dataset/src/transform/selection.rs](crates/burn-dataset/src/transform/selection.rs)
- [crates/burn-dataset/src/transform/window.rs](crates/burn-dataset/src/transform/window.rs)
- [crates/burn-train/src/learner/supervised/strategies/ddp/processor.rs](crates/burn-train/src/learner/supervised/strategies/ddp/processor.rs)
- [crates/burn-train/tests/gradient_accumulation.rs](crates/burn-train/tests/gradient_accumulation.rs)

</details>



This page provides an overview of the data loading and batching systems in Burn, spanning storage backends, lazy transformations, and parallel data loaders [burn-book/src/building-blocks/dataset.md:1-24](). Burn's data loading architecture is partitioned between the `burn-dataset` crate (handling raw data ingestion, persistence, and transformations) and `burn-core` (handling batching, iteration, and multi-threaded loading) [burn-book/src/building-blocks/dataset.md:1-24](). 

For deep technical details on individual dataset types, error handling, the HuggingFace downloader, and custom batching implementations, see [Dataset API and Batching](#6.1). For GPU-accelerated computer vision operations and image datasets, see [Vision and Computer Vision Ops](#6.2).

Sources: [burn-book/src/building-blocks/dataset.md:1-24]()

---

## Overview

The framework relies on a unified `Dataset<I, E>` abstraction that cleanly decouples how data is stored from how it is transformed, batched, and fed into training pipelines [burn-book/src/building-blocks/dataset.md:3-12](). This architecture enables modular construction of data pipelines that can scale from in-memory datasets to large persistent stores, supporting lazy transformations and efficient iteration with parallel workers [burn-book/src/building-blocks/dataset.md:34-41]().

Sources: [burn-book/src/building-blocks/dataset.md:3-12](), [burn-book/src/building-blocks/dataset.md:34-41]()

---

## The `Dataset` Trait

The core abstraction across all data sources is the `Dataset<I, E>` trait defined in `burn-dataset` [burn-book/src/building-blocks/dataset.md:13-24](). It defines a fixed-length collection supporting random access by index [burn-book/src/building-blocks/dataset.md:34-37]().

```rust
pub trait Dataset<I, E = DatasetError>: Send + Sync
where
    E: Error + Send + Sync + 'static,
{
    fn get(&self, index: usize) -> Result<I, E>;
    fn len(&self) -> usize;
}
``` [burn-book/src/building-blocks/dataset.md:13-24]()

Key design attributes:

- **Random Access:** Items are retrieved via integer indices in constant time, supporting efficient shuffling and batching [burn-book/src/building-blocks/dataset.md:34-37]().
- **Error Propagation:** Retrieval returns a `Result<I, E>` to enable robust handling of data access errors during iteration [burn-book/src/building-blocks/dataset.md:26-28]().
- **Thread Safety:** `Send + Sync` bounds enable safe concurrent loading across worker threads [burn-book/src/building-blocks/dataset.md:17-20]().

This trait models a collection of items accessible by index, analogous to PyTorch’s dataset abstraction but generalized for both synchronous and error-prone IO [burn-book/src/building-blocks/dataset.md:10-12]().

Sources: [burn-book/src/building-blocks/dataset.md:10-38]()

---

## Architectural Mapping: Data Loading Systems and Code Entities

This diagram connects natural language concepts of data loading modules with their corresponding code entities (`Dataset`, `InMemDataset`, `SqliteDataset`, `DataframeDataset`, `SamplerDataset`, `SelectionDataset`, `ShuffledDataset`, `PartialDataset`, `MapperDataset`, `ComposedDataset`, `WindowsDataset`, `Batcher`, `DataLoader`) in the Burn codebase.

Title: "Data Loading System Component Architecture"

```mermaid
flowchart TD
    subgraph StorageBackend["Storage Backends (burn-dataset)"]
        InMemDataset["InMemDataset"]
        SqliteDataset["SqliteDataset"]
        DataframeDataset["DataframeDataset"]
    end

    subgraph Transformations["Dataset Transformations (burn-dataset)"]
        SamplerDataset["SamplerDataset"]
        SelectionDataset["SelectionDataset"]
        ShuffledDataset["ShuffledDataset"]
        PartialDataset["PartialDataset"]
        MapperDataset["MapperDataset"]
        ComposedDataset["ComposedDataset"]
        WindowsDataset["WindowsDataset"]
    end

    subgraph LoadingLayer["Loading & Batching (burn-core)"]
        Batcher["Batcher Trait"]
        DataLoader["DataLoader"]
    end

    subgraph ExternalDatasets["External Sources"]
        HuggingfaceDatasetLoader["HuggingfaceDatasetLoader"]
    end

    HuggingfaceDatasetLoader --> SqliteDataset
    InMemDataset --> SamplerDataset
    SqliteDataset --> SamplerDataset
    DataframeDataset --> SamplerDataset

    SamplerDataset --> SelectionDataset
    SelectionDataset --> ShuffledDataset
    ShuffledDataset --> PartialDataset
    PartialDataset --> MapperDataset
    MapperDataset --> ComposedDataset
    ComposedDataset --> WindowsDataset

    Batcher --> DataLoader
    DataLoader --> TrainingLoop["SupervisedTraining"]
```

Sources: [burn-book/src/building-blocks/dataset.md:53-62](), [crates/burn-dataset/src/dataset/dataframe.rs:32-37](), [crates/burn-dataset/src/transform/sampler.rs:128-133](), [crates/burn-dataset/src/transform/selection.rs:39-47]()

---

## Storage Backends

Burn includes several dataset backends optimized for different scales and modalities [crates/burn-dataset/src/lib.rs:11-18]():

| Dataset Type           | Location                                       | Characteristics                                           |
|-----------------------|------------------------------------------------|-----------------------------------------------------------|
| `InMemDataset<I>`     | `crates/burn-dataset/src/dataset/in_memory.rs` | Small datasets held fully in-memory as vectors [crates/burn-dataset/src/lib.rs:11-12]() |
| `SqliteDataset<I>`    | `crates/burn-dataset/src/dataset/sqlite/mod.rs`  | Large datasets, persistent storage with SQLite/Turso [crates/burn-dataset/src/lib.rs:21-22]() |
| `DataframeDataset<I>` | `crates/burn-dataset/src/dataset/dataframe.rs` | Structured tabular data using Polars DataFrame [crates/burn-dataset/src/dataset/dataframe.rs:32-37]() |

Each backend supports the `Dataset` trait with a default error implementation `DatasetError` or custom error types such as `SqliteDatasetError` or `DataframeDatasetError` [burn-book/src/building-blocks/dataset.md:28-46](), [crates/burn-dataset/src/dataset/dataframe.rs:14-20]().

For more on error handling and backend-specific configurations, see [Dataset API and Batching](#6.1).

Sources: [burn-book/src/building-blocks/dataset.md:28-46](), [crates/burn-dataset/src/dataset/dataframe.rs:14-37](), [crates/burn-dataset/src/lib.rs:11-28]()

---

## Dataset Transformations and Lazy Composition

To enable flexible and efficient data pipeline construction, Burn provides a set of composable, lazy dataset transformations [burn-book/src/building-blocks/dataset.md:39-41]():

| Transformation         | Description                                                                                                     |
|-----------------------|-----------------------------------------------------------------------------------------------------------------|
| `SamplerDataset`       | Samples items from an underlying dataset to model custom distributions and epoch sizes [burn-book/src/building-blocks/dataset.md:55-55]. |
| `SelectionDataset`     | Selects a fixed subset of dataset items by index; supports shuffling and reselection [burn-book/src/building-blocks/dataset.md:56-56]. |
| `ShuffledDataset`      | Shuffles a wrapped dataset; implemented as a thin wrapper around `SelectionDataset` [burn-book/src/building-blocks/dataset.md:57-57]. |
| `PartialDataset`       | Returns a contiguous sub-range view of the base dataset [burn-book/src/building-blocks/dataset.md:58-58]. |
| `MapperDataset`        | Lazily computes transformations on items as they are retrieved [burn-book/src/building-blocks/dataset.md:59-59]. |
| `ComposedDataset`      | Combines multiple datasets together to produce one larger concatenated dataset without copying data [burn-book/src/building-blocks/dataset.md:60-60]. |
| `WindowsDataset`       | Provides overlapping, sliding windows of data from the input dataset; useful for temporal data and sequences [burn-book/src/building-blocks/dataset.md:61-61]. |

These transformations reduce the need for costly pre-processing steps and allow pipelines to start immediately [burn-book/src/building-blocks/dataset.md:39-41](). They can be chained arbitrarily to model complex data distributions or augmentations [burn-book/src/building-blocks/dataset.md:49-52]().

For details on the full transformation suite, see [Dataset API and Batching](#6.1).

Sources: [burn-book/src/building-blocks/dataset.md:39-62]()

---

## Parallel Loading and Batching

The transition from individual dataset items to model-ready batches is handled by the `DataLoader`, `BatchDataLoader`, `MultiThreadDataLoader`, and `Batcher` components defined primarily in `burn-core` [crates/burn-core/src/data/dataloader/multithread.rs:19-36](), [crates/burn-core/src/data/dataloader/batch.rs:11-18](), [burn-core/src/data/dataloader/builder.rs:10-19]().

### Data Loading Flow and Interactions

Title: "DataLoader and Batcher Execution Sequence"

```mermaid
sequenceDiagram
    participant BatchDataLoader as BatchDataLoader
    participant Batcher as Batcher
    participant Dataset as Dataset

    BatchDataLoader->>Dataset: "get(index)"
    Dataset-->>BatchDataLoader: "Result<Item, Error>"
    loop "Batch Accumulation"
        BatchDataLoader->>BatchDataLoader: "Accumulate items into batch strategy"
    end
    BatchDataLoader->>Batcher: "batch(items)"
    Batcher-->>BatchDataLoader: "Batched tensor output"
    BatchDataLoader-->>TrainingLoop: "Feed batch to training loop"
```

Sources: [burn-core/src/data/dataloader/batch.rs:11-18](), [crates/burn-core/src/data/dataloader/multithread.rs:19-36]()

- The `BatchDataLoader` or `MultiThreadDataLoader` uses multiple worker threads to fetch items in parallel via indexed `get` calls [crates/burn-core/src/data/dataloader/multithread.rs:19-36](), [crates/burn-core/src/data/dataloader/batch.rs:76-98]().
- Items gathered are accumulated then passed to the configured `Batcher` implementation [crates/burn-core/src/data/dataloader/batch.rs:191-204]().
- The `Batcher` converts vectors of items into batched tensors suitable for model input [crates/burn-core/src/data/dataloader/batch.rs:203-203]().
- The resulting tensor batches flow into the main training or inference loops [crates/burn-core/src/data/dataloader/batch.rs:203-210]().

This architecture maximizes throughput by overlapping IO and computation and provides flexibility with custom batching or error handling [burn-core/src/data/dataloader/multithread.rs:19-36]().

For details on `DataLoaderBuilder`, worker pools, and batching strategies, see [Dataset API and Batching](#6.1).

Sources: [crates/burn-core/src/data/dataloader/batch.rs:76-216](), [crates/burn-core/src/data/dataloader/multithread.rs:19-36]()

---

## Child Pages

| Page                         | Description                                                                                                           |
| ---------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| [Dataset API and Batching](#6.1)  | Deep dive on the `Dataset` trait, `DataLoader` parallelization, `Batcher` trait and implementations, SQLite datasets, the HuggingFace downloader, and dataset transforms. Also covers CSV and DataFrame-backed datasets. |
| [Vision and Computer Vision Ops](#6.2) | GPU-accelerated computer vision primitives in the `burn-vision` crate (connected components, NMS, morphology, image transforms), plus support for `image_folder` dataset and custom image datasets. |

Sources: [burn-book/src/building-blocks/dataset.md:1-24]()

---

This page offers a high-level orientation to Burn's data ingestion and batching system, with detailed building blocks and implementation specifics covered in the linked child pages.

---

# Page: Dataset API and Batching

# Dataset API and Batching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burn-book/src/building-blocks/dataset.md](burn-book/src/building-blocks/dataset.md)
- [crates/burn-autodiff/Cargo.toml](crates/burn-autodiff/Cargo.toml)
- [crates/burn-communication/src/util.rs](crates/burn-communication/src/util.rs)
- [crates/burn-core/src/data/dataloader/base.rs](crates/burn-core/src/data/dataloader/base.rs)
- [crates/burn-core/src/data/dataloader/batch.rs](crates/burn-core/src/data/dataloader/batch.rs)
- [crates/burn-core/src/data/dataloader/batcher.rs](crates/burn-core/src/data/dataloader/batcher.rs)
- [crates/burn-core/src/data/dataloader/builder.rs](crates/burn-core/src/data/dataloader/builder.rs)
- [crates/burn-core/src/data/dataloader/multithread.rs](crates/burn-core/src/data/dataloader/multithread.rs)
- [crates/burn-core/src/data/dataloader/split.rs](crates/burn-core/src/data/dataloader/split.rs)
- [crates/burn-core/src/data/dataloader/strategy.rs](crates/burn-core/src/data/dataloader/strategy.rs)
- [crates/burn-cuda/Cargo.toml](crates/burn-cuda/Cargo.toml)
- [crates/burn-dataset/Cargo.toml](crates/burn-dataset/Cargo.toml)
- [crates/burn-dataset/examples/hf_dataset.rs](crates/burn-dataset/examples/hf_dataset.rs)
- [crates/burn-dataset/src/audio/speech_commands.rs](crates/burn-dataset/src/audio/speech_commands.rs)
- [crates/burn-dataset/src/dataset/base.rs](crates/burn-dataset/src/dataset/base.rs)
- [crates/burn-dataset/src/dataset/dataframe.rs](crates/burn-dataset/src/dataset/dataframe.rs)
- [crates/burn-dataset/src/dataset/iterator.rs](crates/burn-dataset/src/dataset/iterator.rs)
- [crates/burn-dataset/src/dataset/mod.rs](crates/burn-dataset/src/dataset/mod.rs)
- [crates/burn-dataset/src/lib.rs](crates/burn-dataset/src/lib.rs)
- [crates/burn-dataset/src/source/huggingface/downloader.rs](crates/burn-dataset/src/source/huggingface/downloader.rs)
- [crates/burn-dataset/src/source/huggingface/importer.py](crates/burn-dataset/src/source/huggingface/importer.py)
- [crates/burn-dataset/src/transform/mod.rs](crates/burn-dataset/src/transform/mod.rs)
- [crates/burn-dataset/src/transform/options.rs](crates/burn-dataset/src/transform/options.rs)
- [crates/burn-dataset/src/transform/partial.rs](crates/burn-dataset/src/transform/partial.rs)
- [crates/burn-dataset/src/transform/sampler.rs](crates/burn-dataset/src/transform/sampler.rs)
- [crates/burn-dataset/src/transform/selection.rs](crates/burn-dataset/src/transform/selection.rs)
- [crates/burn-dataset/src/transform/window.rs](crates/burn-dataset/src/transform/window.rs)
- [crates/burn-dataset/src/vision/cifar.rs](crates/burn-dataset/src/vision/cifar.rs)
- [crates/burn-dataset/src/vision/mnist.rs](crates/burn-dataset/src/vision/mnist.rs)
- [crates/burn-dataset/src/vision/mod.rs](crates/burn-dataset/src/vision/mod.rs)
- [crates/burn-fusion/Cargo.toml](crates/burn-fusion/Cargo.toml)
- [crates/burn-train/Cargo.toml](crates/burn-train/Cargo.toml)
- [crates/burn-train/src/learner/supervised/strategies/ddp/processor.rs](crates/burn-train/src/learner/supervised/strategies/ddp/processor.rs)
- [crates/burn-train/tests/gradient_accumulation.rs](crates/burn-train/tests/gradient_accumulation.rs)
- [crates/burn-wgpu/Cargo.toml](crates/burn-wgpu/Cargo.toml)
- [examples/text-classification/src/data/dataset.rs](examples/text-classification/src/data/dataset.rs)
- [examples/text-classification/src/data/tokenizer.rs](examples/text-classification/src/data/tokenizer.rs)
- [examples/text-generation/src/data/dataset.rs](examples/text-generation/src/data/dataset.rs)
- [examples/text-generation/src/data/tokenizer.rs](examples/text-generation/src/data/tokenizer.rs)

</details>



## Purpose and Scope

This page documents Burn's data loading infrastructure (`burn-dataset` and parts of `burn-core`), which handles the acquisition, transformation, batching, and parallelized streaming of data for training and inference models. The scope includes the core `Dataset` trait and its storage backends (`InMemDataset`, `SqliteDataset`, `DataframeDataset`), lazy dataset transformations (sampling, windowing, mapping, partial views, and selections), external data downloaders (`HuggingfaceDatasetLoader`), the `Batcher` trait for tensor conversion, and parallelized data loading via `MultiThreadDataLoader` and `DataLoaderBuilder`.

Sources: [crates/burn-dataset/Cargo.toml:1-45](), [crates/burn-dataset/src/lib.rs:1-10](), [burn-book/src/building-blocks/dataset.md:3-26](), [crates/burn-core/src/data/dataloader/builder.rs:10-17]()

---

## Data Loading Architecture & Pipeline

The data loading pipeline bridges raw, heterogeneous data sources with backend tensors. It operates in three main stages:

1. **Dataset (`Dataset<I>`)**: Represents a fixed-length collection of items supporting random access.
2. **DataLoader (`BatchDataLoader` / `MultiThreadDataLoader`)**: Orchestrates iteration, slicing, multi-threaded worker pools, and shuffling strategies.
3. **Batcher (`Batcher<I, O>`)**: Transforms collections of items (`Vec<I>`) into batched tensor outputs (`O`) on a target device.

### Diagram: Data Loading Pipeline Code Entity Mapping

```mermaid
graph LR
    Dataset["Dataset<I> crates/burn-dataset/src/dataset/base.rs"]
    DataLoader["DataLoader<O> crates/burn-core/src/data/dataloader/base.rs"]
    Batcher["Batcher<I, O> crates/burn-core/src/data/dataloader/batcher.rs"]
    Model["Model burn-core Module"]

    Dataset -->|"get(index) / get_many()"| DataLoader
    DataLoader -->|"Vec<I>"| Batcher
    Batcher -->|"O (Batched Tensors)"| Model

    DataLoaderBuilder["DataLoaderBuilder<I, O> crates/burn-core/src/data/dataloader/builder.rs"] -.builds.-> DataLoader
```

Sources: [crates/burn-core/src/data/dataloader/batch.rs:12-18](), [crates/burn-core/src/data/dataloader/batcher.rs:1-20](), [crates/burn-core/src/data/dataloader/builder.rs:11-17](), [crates/burn-dataset/src/dataset/base.rs:13-57]()

---

## Dataset Trait and Storage Backends

### Dataset Trait

The `Dataset<I>` trait captures the essential contract for any data source, requiring thread safety (`Send + Sync`) to enable parallel data loading across background worker threads:

```rust
pub trait Dataset<I, E = DatasetError>: Send + Sync
where
    E: Error + Send + Sync + 'static,
{
    fn get(&self, index: usize) -> Result<I, E>;
    fn len(&self) -> usize;

    fn get_many(&self, indexes: Vec<usize>) -> Result<Vec<I>, E> {
        let mut items = Vec::with_capacity(indexes.len());
        for index in indexes {
            items.push(self.get(index)?);
        }
        Ok(items)
    }

    fn is_empty(&self) -> bool {
        self.len() == 0
    }
}
```

Accessing an index at or beyond `len()` must panic. `DatasetError` wraps standard errors during retrieval [burn-book/src/building-blocks/dataset.md:26-30]().

### Storage Backend Implementations

Burn provides multiple dataset implementations optimized for different storage paradigms:

### Diagram: Storage Backend Class Hierarchy

```mermaid
classDiagram
    class Dataset~I,E~ {
        <<trait>>
        +get(index: usize) Result~I,E~
        +get_many(indices: Vec~usize~) Result~Vec~I~,E~
        +len() usize
        +is_empty() bool
    }

    class InMemDataset~I~ {
        +items: Vec~I~
        +new(items: Vec~I~) Self
        +from_csv(path: P, format: CsvFormat) Self
    }

    class SqliteDataset~I~ {
        +connection: SqliteConnection
        +from_db_file(path: PathBuf, split: &str) Result~Self, SqliteDatasetError~
    }

    class DataframeDataset~I~ {
        +df: DataFrame
        +new(df: DataFrame) Result~Self, DataframeDatasetError~
    }

    Dataset~I, DatasetError~ <|.. InMemDataset~I~
    Dataset~I, SqliteDatasetError~ <|.. SqliteDataset~I~
    Dataset~I, DataframeDatasetError~ <|.. DataframeDataset~I~
```

- **InMemDataset**: Wraps a contiguous `Vec<I>` storing all items in-memory. Ideal for small-to-medium datasets [crates/burn-dataset/Cargo.toml:17-21](). Supports CSV parsing via `InMemDataset::from_csv` using the underlying `csv` crate dependency [crates/burn-dataset/Cargo.toml:52]().
- **SqliteDataset**: Stores data externally in embedded SQLite database files (via `turso`), exposing indexed querying [crates/burn-dataset/Cargo.toml:30-37](). Essential for large datasets.
- **DataframeDataset**: Wraps a `polars::DataFrame` (`polars-core`) to support tabular data access behind the `dataframe` feature [crates/burn-dataset/Cargo.toml:44](). Implements a custom Serde `Deserializer` (`RowDeserializer`) to translate dataframe rows into typed Rust structs `I` [crates/burn-dataset/src/dataset/dataframe.rs:32-72]().

Sources: [crates/burn-dataset/Cargo.toml:17-52](), [crates/burn-dataset/src/dataset/base.rs:13-57](), [crates/burn-dataset/src/dataset/dataframe.rs:32-72]()

---

## Lazy Dataset Transformations

Burn provides lazy dataset wrappers that modify or view datasets without copying data. Transformations are evaluated on-demand during `get` calls.

| Transformation     | Description                                                                                       | Code References                              |
|--------------------|---------------------------------------------------------------------------------------------------|----------------------------------------------|
| `SamplerDataset`    | Samples items with or without replacement to emulate sampling distributions and control epoch size. | [burn-book/src/building-blocks/dataset.md:55](), [burn-book/src/building-blocks/dataset.md:68-72]() |
| `SelectionDataset` | Selects a subset of indices from an existing dataset. Supports shuffling and slicing of selections. | [burn-book/src/building-blocks/dataset.md:56]() |
| `ShuffledDataset`  | Wraps `SelectionDataset` to provide full randomized shuffling of dataset indices.                 | [burn-book/src/building-blocks/dataset.md:57]() |
| `PartialDataset`   | Defines contiguous range slices and splits (e.g., train/val/test data splits).                   | [burn-book/src/building-blocks/dataset.md:58]() |
| `MapperDataset`    | Lazy map transformation applying a function (e.g., preprocessing) to dataset items.              | [burn-book/src/building-blocks/dataset.md:59]() |
| `ComposedDataset`  | Composes multiple datasets into a unified view without data duplication.                         | [burn-book/src/building-blocks/dataset.md:60]() |
| `WindowsDataset`   | Produces overlapping windows of items, useful for time-series and sequential models like LSTMs.    | [burn-book/src/building-blocks/dataset.md:61]() |

Randomness and reproducibility are managed through deterministic random number generator seeding (`rand` dependency [crates/burn-dataset/Cargo.toml:75]()).

Sources: [burn-book/src/building-blocks/dataset.md:47-62](), [crates/burn-dataset/Cargo.toml:75]()

---

## External Data Sources & Downloaders

### HuggingFace Dataset Loader

The `HuggingfaceDatasetLoader` enables integration with datasets hosted on the HuggingFace Hub [crates/burn-dataset/src/source/huggingface/downloader.rs:41-65]().

- Uses a Python subprocess running `importer.py` to download datasets via the Python `datasets` library [crates/burn-dataset/src/source/huggingface/downloader.rs:11-161](), [crates/burn-dataset/src/source/huggingface/importer.py:37-44]().
- Disables decoding on image and audio columns to preserve raw file bytes, flattens dataset features, and exports splits into a local SQLite database with binary columns stored as `LargeBinary` blobs [crates/burn-dataset/src/source/huggingface/importer.py:61-122]().
- Caches the generated SQLite `.db` file locally, allowing subsequent dataset initialization to load directly from disk without Python dependencies [crates/burn-dataset/src/source/huggingface/downloader.rs:166-192]().

### Diagram: HuggingFace Import Pipeline

```mermaid
graph TD
    HFL["HuggingfaceDatasetLoader crates/burn-dataset/src/source/huggingface/downloader.rs"]
    PyScript["importer.py crates/burn-dataset/src/source/huggingface/importer.py"]
    SQLite["SqliteDataset crates/burn-dataset/src/source/huggingface/downloader.rs"]
    Training["Training Pipeline crates/burn-core"]

    HFL -- "spawns python process" --> PyScript
    PyScript -- "load_dataset() & export to_sql()" --> SQLite
    SQLite -- "Dataset Trait API" --> Training
```

Sources: [crates/burn-dataset/src/source/huggingface/downloader.rs:41-192](), [crates/burn-dataset/src/source/huggingface/importer.py:9-122]()

---

## Batcher Trait

The `Batcher<I, O>` trait converts a collection of dataset items (`Vec<I>`) into a batched tensor output object (`O`) suitable for model execution.

```rust
pub trait Batcher<I, O>: Send + Sync {
    fn batch(&self, items: Vec<I>, device: &Device) -> O;
}
```

Implementations stack tensors, handle padding for variable-length sequences, and transfer data onto the target `Device` (such as a GPU).

Sources: [crates/burn-core/src/data/dataloader/builder.rs:21-48]()

---

## DataLoader, Parallelization, and Batch Strategies

### `DataLoader` Trait and Iteration

The `DataLoader<O>` trait encapsulates iteration over batched outputs, dataset slicing, and device migration. The primary synchronous implementation is `BatchDataLoader`.

### MultiThreadDataLoader and Worker Pools

To maximize throughput and prevent I/O or CPU bottlenecks during batching, `MultiThreadDataLoader` partitions datasets across background worker threads [crates/burn-core/src/data/dataloader/multithread.rs:19-36]().

### Diagram: Multi-Threaded Data Loading Flow

```mermaid
sequenceDiagram
    participant Main as "MainThread"
    participant DL as "MultiThreadDataLoader<I,O> crates/burn-core/src/data/dataloader/multithread.rs"
    participant WP as "WorkerPool<O> crates/burn-core/src/data/dataloader/multithread.rs"
    participant W1 as "WorkerThread0 crates/burn-core/src/data/dataloader/multithread.rs"
    participant B as "Batcher<I,O> crates/burn-core/src/data/dataloader/batcher.rs"

    Main->>DL: iter()
    DL->>WP: Initialize or reuse worker pool
    WP->>W1: Send per-epoch WorkerCommand channel
    W1->>B: batch(items, device)
    B-->>W1: Batch O
    W1->>Main: mpsc::send(Message::Batch)
```

Key features of `MultiThreadDataLoader`:
- **Persistent Workers**: Workers are spawned once and reused across epochs to maintain stable execution contexts [crates/burn-core/src/data/dataloader/multithread.rs:33-36]().
- **Dataset Splitting**: Partitions datasets into chunks using `PartialDataset::split` or `split_chunks` [crates/burn-core/src/data/dataloader/multithread.rs:165-170]().
- **Bounded Channel Communication**: Uses synchronized `mpsc` channels with configurable prefetch limits (`with_prefetch`) to manage backpressure and memory consumption [crates/burn-core/src/data/dataloader/multithread.rs:13-16](), [crates/burn-core/src/data/dataloader/multithread.rs:146-149]().

### Batch Strategies

Batch formation is controlled by `BatchStrategy` implementations. `FixBatchStrategy` groups items until a fixed batch size is reached [crates/burn-core/src/data/dataloader/builder.rs:57-60](). `DataLoaderBuilder` provides a fluent builder API to configure batch size, shuffles, worker counts, prefetch depth, and target devices [crates/burn-core/src/data/dataloader/builder.rs:10-180]().

Sources: [crates/burn-core/src/data/dataloader/multithread.rs:13-170](), [crates/burn-core/src/data/dataloader/builder.rs:10-180]()

---

# Page: Vision and Computer Vision Ops

# Vision and Computer Vision Ops

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/burn-backend-tests/tests/tensor/bool/ops/flip.rs](crates/burn-backend-tests/tests/tensor/bool/ops/flip.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/flip.rs](crates/burn-backend-tests/tests/tensor/float/ops/flip.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/full.rs](crates/burn-backend-tests/tests/tensor/float/ops/full.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/init.rs](crates/burn-backend-tests/tests/tensor/float/ops/init.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/negative_dims.rs](crates/burn-backend-tests/tests/tensor/float/ops/negative_dims.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/reshape.rs](crates/burn-backend-tests/tests/tensor/float/ops/reshape.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/split.rs](crates/burn-backend-tests/tests/tensor/float/ops/split.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/squeeze.rs](crates/burn-backend-tests/tests/tensor/float/ops/squeeze.rs)
- [crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/flip.rs](crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/flip.rs)
- [crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/reshape.rs](crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/reshape.rs)
- [crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/split.rs](crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/split.rs)
- [crates/burn-dataset/src/transform/mapper.rs](crates/burn-dataset/src/transform/mapper.rs)
- [crates/burn-dataset/src/vision/image_folder.rs](crates/burn-dataset/src/vision/image_folder.rs)
- [crates/burn-dataset/tests/data/image_folder/red/dot.JPG](crates/burn-dataset/tests/data/image_folder/red/dot.JPG)
- [crates/burn-store/pytorch-tests/tests/complex_nested/mod.rs](crates/burn-store/pytorch-tests/tests/complex_nested/mod.rs)
- [crates/burn-store/pytorch-tests/tests/integer/mod.rs](crates/burn-store/pytorch-tests/tests/integer/mod.rs)
- [crates/burn-vision/src/backends/cpu/connected_components.rs](crates/burn-vision/src/backends/cpu/connected_components.rs)
- [crates/burn-vision/src/backends/cube/connected_components/hardware_accelerated.rs](crates/burn-vision/src/backends/cube/connected_components/hardware_accelerated.rs)
- [crates/burn-vision/src/backends/cube/connected_components/mod.rs](crates/burn-vision/src/backends/cube/connected_components/mod.rs)
- [crates/burn-vision/src/backends/cube/connected_components/prefix_sum.rs](crates/burn-vision/src/backends/cube/connected_components/prefix_sum.rs)
- [crates/burn-vision/src/backends/cube/mod.rs](crates/burn-vision/src/backends/cube/mod.rs)
- [crates/burn-vision/src/backends/cube/ops.rs](crates/burn-vision/src/backends/cube/ops.rs)
- [crates/burn-vision/src/backends/mod.rs](crates/burn-vision/src/backends/mod.rs)
- [crates/burn-vision/src/color.rs](crates/burn-vision/src/color.rs)
- [crates/burn-vision/src/lib.rs](crates/burn-vision/src/lib.rs)
- [crates/burn-vision/src/ops/base.rs](crates/burn-vision/src/ops/base.rs)
- [crates/burn-vision/src/tensor.rs](crates/burn-vision/src/tensor.rs)
- [crates/burn-vision/src/transform/transform2d.rs](crates/burn-vision/src/transform/transform2d.rs)
- [crates/burn-vision/src/utils/mod.rs](crates/burn-vision/src/utils/mod.rs)
- [crates/burn-vision/src/utils/save.rs](crates/burn-vision/src/utils/save.rs)
- [crates/burn-vision/tests/connected_components.rs](crates/burn-vision/tests/connected_components.rs)
- [examples/custom-image-dataset/Cargo.toml](examples/custom-image-dataset/Cargo.toml)
- [examples/custom-image-dataset/examples/custom-image-dataset.rs](examples/custom-image-dataset/examples/custom-image-dataset.rs)
- [examples/custom-image-dataset/src/data.rs](examples/custom-image-dataset/src/data.rs)
- [examples/custom-image-dataset/src/dataset.rs](examples/custom-image-dataset/src/dataset.rs)
- [examples/custom-image-dataset/src/lib.rs](examples/custom-image-dataset/src/lib.rs)
- [examples/custom-image-dataset/src/model.rs](examples/custom-image-dataset/src/model.rs)

</details>



The `burn-vision` crate provides GPU-accelerated and CPU-optimized computer vision operations, extending the base tensor manipulation capabilities of the Burn deep learning framework [crates/burn-vision/src/lib.rs:1-7](). It supplies primitive vision algorithms and processing utilities such as connected components analysis (CCA), non-maximum suppression (NMS), morphological image operations, 2D filtering, image transformations, and color space conversions [crates/burn-vision/src/lib.rs:8-20](). This page covers the architecture, core operations, datasets, and custom dataset patterns implemented in `burn-vision` and related data modules [crates/burn-vision/src/lib.rs:1-7]().

## Architecture and Integration

`burn-vision` integrates as an extension layer to existing backends in Burn, leveraging the `backend_extension` macro system which helps implement vision operations on multiple backend targets (such as `Cube`, `Flex`, and `Fusion`) transparently [crates/burn-vision/src/ops/base.rs:171-187](). The actual computational kernels are dispatched at runtime based on device capabilities, exploiting GPU JIT-compilation through CubeCL or optimized CPU fallbacks [crates/burn-vision/src/lib.rs:1-7](), [crates/burn-vision/src/backends/cube/ops.rs:22-38]().

| Component | Role | Code Entity/Module |
|-----------|------|--------------------|
| CubeCL Backend | JIT-accelerated GPU kernels | `burn_vision::backends::cube` [crates/burn-vision/src/backends/cube/mod.rs:1-2]() |
| CPU Backend | Optimized CPU fallback implementations | `burn_vision::backends::cpu` [crates/burn-vision/src/backends/cpu/connected_components.rs]() |
| Type Dispatch Macros | Dispatch implementations based on boolean/int dtypes | `dispatch_int_dtype!` and `dispatch_bool_dtype!` macros [crates/burn-vision/src/lib.rs:69-129]() |
| Common Operations | Core vision ops implementations | `burn_vision::ops` and `burn_vision::tensor` modules [crates/burn-vision/src/lib.rs:40-44]() |

### Backend Extension Flow

```mermaid
flowchart LR
    subgraph Natural_Language_Space
        User["VisionOperationsRequest"]
        Runtime["RuntimeDeviceSelection"]
        BackendImpl["BackendSpecificKernelExecution"]
    end

    subgraph Code_Entity_Space
        ExtMacro["backend_extension"]
        Dispatch["dispatch_int_dtype"]
        CubeCLMod["burn_vision::backends::cube"]
        CpuMod["burn_vision::backends::cpu"]
    end

    User --> ExtMacro --> Runtime --> Dispatch --> BackendImpl
    BackendImpl --> CubeCLMod
    BackendImpl --> CpuMod
```

Sources: [crates/burn-vision/src/lib.rs:27-46](), [crates/burn-vision/src/ops/base.rs:171-187](), [crates/burn-vision/src/backends/cube/ops.rs:16-78]()

## Key Vision Operations

### Morphological Operations and Filtering

The crate supports core morphological image processing typically used for binary or grayscale images:

- **Morphology Trait**: Key functions include `erode` and `dilate`, defined on `Tensor` (assumed NHWC layout). Operations take a binary kernel (`Tensor<2, Bool>`) and options encapsulated in `MorphOptions` for anchor points, iteration counts, and border handling [crates/burn-vision/src/tensor.rs:29-37](), [crates/burn-vision/src/ops/base.rs:37-61]().
- **Filter2D**: Depthwise 2D convolution (correlation) applied channel-wise independently via `filter2d` [crates/burn-vision/src/filter.rs:34-59]().
- **BoxBlur and Median Filters**: Preconfigured augmentation filters like `BoxBlur` [crates/burn-vision/src/filter.rs:62-137]() and depthwise median filtering [crates/burn-vision/src/filter.rs:139-176]() for robust noise reduction.
- **Color Space Conversion**: Common conversions such as RGB to grayscale, RGB to HSV, and their inverses [crates/burn-vision/src/lib.rs:17-17]().
- **Transform2D**: Affine spatial transformations including rotation, translation, scaling, shear, and composition [crates/burn-vision/src/transform/transform2d.rs:10-160]().

Sources: [crates/burn-vision/src/lib.rs:16-18](), [crates/burn-vision/src/tensor.rs:29-37](), [crates/burn-vision/src/ops/base.rs:37-61](), [crates/burn-vision/src/filter.rs:34-176](), [crates/burn-vision/src/transform/transform2d.rs:10-160]()

### Non-Maximum Suppression (NMS)

The `Nms` trait operates on `Tensor<2>` representing bounding boxes with associated scores [crates/burn-vision/src/tensor.rs:39-55](). It processes inputs in descending order of scores and suppresses boxes with Intersection-over-Union (IoU) above a configurable `iou_threshold` state managed by `NmsOptions` [crates/burn-vision/src/tensor.rs:39-55](), [crates/burn-vision/src/ops/base.rs:148-169](). This operation is vital in object detection pipelines to remove redundant detections.

Sources: [crates/burn-vision/src/tensor.rs:39-55](), [crates/burn-vision/src/ops/base.rs:148-169]()

### Connected Components Analysis (CCA)

Connected components labeling assigns distinct labels to spatially contiguous foreground regions [crates/burn-vision/src/tensor.rs:10-27]():

- **GPU-Accelerated Strip Labeling**: The `strip_labeling` kernel processes horizontal strips of the image in parallel on CubeCL GPUs, using ballot intrinsics for efficient neighborhood inspection and shared memory for communication [crates/burn-vision/src/backends/cube/connected_components/hardware_accelerated.rs:85-135]().
- **Label Equivalence Merging**: Atomic operations (`fetch_min`) in the `merge` function resolve connected regions between strips [crates/burn-vision/src/backends/cube/connected_components/hardware_accelerated.rs:29-64]().
- **Optional Connectivity Modes**: Supports both 4-connected and 8-connected pixel neighborhoods, affecting adjacency rules during labeling [crates/burn-vision/src/ops/base.rs:14-21]().
- **Statistics with Connected Components**: The method `connected_components_with_stats` returns both the labeled image and a statistics structure (`ConnectedStats` or `ConnectedStatsPrimitive`), which holds region attributes like bounding box and area [crates/burn-vision/src/tensor.rs:22-26](), [crates/burn-vision/src/ops/base.rs:80-120]().
- **CPU Fallbacks**: When GPU backend is unavailable, CPU implementations handle connected components labeling [crates/burn-vision/src/backends/cube/ops.rs:33-38]().

Sources: [crates/burn-vision/src/tensor.rs:10-55](), [crates/burn-vision/src/ops/base.rs:14-169](), [crates/burn-vision/src/backends/cube/connected_components/hardware_accelerated.rs:29-184](), [crates/burn-vision/src/backends/cube/ops.rs:16-74]()

## Vision Datasets and Custom Dataset Patterns

### ImageFolder Dataset

`burn-dataset` includes an `ImageFolderDataset` struct which loads datasets organized on disk using a folder hierarchy where subdirectories represent class labels [crates/burn-dataset/src/vision/image_folder.rs:1-13](). Key points:

- **Supported Formats**: Supports image files with extensions `bmp`, `jpg`, `jpeg`, and `png` [crates/burn-dataset/src/vision/image_folder.rs:13-13]().
- **Pixel Representation**: Uses a packed `PixelData` enum (`PixelData::U8`, `PixelData::U16`, `PixelData::F32`) to store image data efficiently, avoiding per-pixel overhead [crates/burn-dataset/src/vision/image_folder.rs:32-40]().
- **Annotations**: Multi-format task support via the `Annotation` enum including single labels, multilabels, bounding boxes, and segmentation masks [crates/burn-dataset/src/vision/image_folder.rs:157-168]().

Sources: [crates/burn-dataset/src/vision/image_folder.rs:1-168]()

### Custom Image Dataset Example

The example `custom-image-dataset` implements a custom dataset pipeline for classification tasks using `burn` with vision features enabled, demonstrating how to load images from disk and interface with model training structures [examples/custom-image-dataset/Cargo.toml:13-20](). The `ClassificationBatcher` [examples/custom-image-dataset/src/data.rs:49-51]() and `ClassificationBatch` [examples/custom-image-dataset/src/data.rs:54-58]() structs define how image data and labels are batched for training. The `Normalizer` struct [examples/custom-image-dataset/src/data.rs:15-18]() handles image normalization. The `main` function in `examples/custom-image-dataset/examples/custom-image-dataset.rs` orchestrates the training process [examples/custom-image-dataset/examples/custom-image-dataset.rs:17-27]().

Sources: [examples/custom-image-dataset/Cargo.toml:13-20](), [examples/custom-image-dataset/examples/custom-image-dataset.rs:17-27](), [examples/custom-image-dataset/src/data.rs:15-58]()

## Implementation Details and Data Flow

### Vision Pipeline to Code Entities Bridge

```mermaid
graph TD
    subgraph Natural_Language_Space
        Morphology["MorphologyOperations"]
        Suppression["NonMaximumSuppression"]
        ConnectedStats["ConnectedComponentStats"]
        GPUComms["GPUMemoryAndSynchronization"]
    end

    subgraph Code_Entity_Space
        MorphErode["Morphology::erode"]
        MorphOpts["MorphOptions"]
        NmsFunc["Nms::nms"]
        NmsOpts["NmsOptions"]
        ConnStats["ConnectedStats"]
        ConnectivityEnum["Connectivity"]
        SharedMem["Shared"]
        CubeTensor["CubeTensor"]
    end

    Morphology --> MorphErode
    Morphology --> MorphOpts
    Suppression --> NmsFunc
    Suppression --> NmsOpts
    ConnectedStats --> ConnStats
    ConnectedStats --> ConnectivityEnum
    GPUComms --> SharedMem
    GPUComms --> CubeTensor
```

Sources: [crates/burn-vision/src/tensor.rs:29-55](), [crates/burn-vision/src/ops/base.rs:14-169](), [crates/burn-vision/src/backends/cube/connected_components/hardware_accelerated.rs:29-91]()

### GPU Accelerated Connected Components Data Flow

```mermaid
graph LR
    subgraph Natural_Language_Space
        InputImage["BinaryImageTensorInput"]
        ParallelStripe["ParallelStripLabelingKernel"]
        LabelMerge["AtomicLabelEquivalenceMerge"]
    end

    subgraph Code_Entity_Space
        CubeTensor["CubeTensor"]
        StripKernel["strip_labeling"]
        MergeFunc["merge"]
    end

    InputImage --> CubeTensor
    CubeTensor --> StripKernel
    StripKernel --> MergeFunc
```

Sources: [crates/burn-vision/src/backends/cube/connected_components/hardware_accelerated.rs:29-184]()

## Summary Table of Key Operations and Data Entities

| Operation/Entity | Traits / Types | Location / Source File | Notes |
|------------------|----------------|------------------------|-------|
| Connected Components & Stats | `connected_components_with_stats` | `crates/burn-vision/src/tensor.rs:22-26` | Returns labels + region stats |
| Morphology | `Morphology` trait, `MorphOptions` | `crates/burn-vision/src/tensor.rs:30-37`, `ops/base.rs:38-61` | Erode, dilate kernels |
| Non-Maximum Suppression (NMS) | `Nms` trait, `NmsOptions` | `crates/burn-vision/src/tensor.rs:39-55`, `ops/base.rs:148-169` | IoU-based box suppression |
| ImageFolder Dataset | `ImageFolderDataset` | `crates/burn-dataset/src/vision/image_folder.rs:1-13` | Disk-based image dataset |
| PixelData enum | `PixelData` for packed pixel buffers | `crates/burn-dataset/src/vision/image_folder.rs:32-40` | Efficient pixel storage |
| Annotation enum | `Annotation` and related structs | `crates/burn-dataset/src/vision/image_folder.rs:157-168` | Task annotation types |

Sources:
[crates/burn-vision/src/lib.rs:1-129]()
[crates/burn-vision/src/ops/base.rs:14-187]()
[crates/burn-vision/src/tensor.rs:10-55]()
[crates/burn-vision/src/backends/cube/connected_components/hardware_accelerated.rs:29-184]()
[crates/burn-dataset/src/vision/image_folder.rs:1-168]()
[examples/custom-image-dataset/Cargo.toml:1-24]()
[examples/custom-image-dataset/src/data.rs:15-58]()

---

# Page: Model Import and Storage

# Model Import and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burn-book/src/saving-and-loading.md](burn-book/src/saving-and-loading.md)
- [crates/burn-store/README.md](crates/burn-store/README.md)
- [crates/burn-store/src/adapter.rs](crates/burn-store/src/adapter.rs)
- [crates/burn-store/src/keyremapper.rs](crates/burn-store/src/keyremapper.rs)
- [crates/burn-store/src/lib.rs](crates/burn-store/src/lib.rs)
- [crates/burn-store/src/pytorch/store.rs](crates/burn-store/src/pytorch/store.rs)
- [crates/burn-store/src/pytorch/tests/store/mod.rs](crates/burn-store/src/pytorch/tests/store/mod.rs)
- [crates/burn-store/src/safetensors/store.rs](crates/burn-store/src/safetensors/store.rs)
- [crates/burn-store/src/safetensors/tests/direct_access.rs](crates/burn-store/src/safetensors/tests/direct_access.rs)
- [crates/burn-store/tests/safetensors_atomic_save.rs](crates/burn-store/tests/safetensors_atomic_save.rs)

</details>



Burn provides a robust ecosystem for model persistence, external weight checkpoint ingestion, and cross-framework interoperability. This ecosystem includes two main capabilities:

1. **Model Import**: Converting pre-trained models from external formats such as ONNX and PyTorch into Burn-compatible representations and Rust code.
2. **Model Storage**: Persisting and loading trained Burn models using efficient and flexible storage formats like Burnpack (`.bpk`), SafeTensors (`.safetensors`), and legacy PyTorch checkpoint files (`.pt`, `.pth`).

Detailed information on importing and storage mechanisms is covered in dedicated child pages. This page offers a high-level overview linking those concepts and illustrating how they fit together in the Burn framework.

Sources: [burn-book/src/saving-and-loading.md:3-190]()

---

## Overview

Burn supports two complementary systems for model management, addressing both the conversion of existing models into Burn and the serialization of Burn models for reuse and deployment:

| System | Primary Use Case | When It Runs | Key Crates & Modules |
|---|---|---|---|
| **Model Import** | Importing pre-trained ONNX or PyTorch models | Build or Initialization time | `burn-onnx`, `pytorch-reader` |
| **Model Storage** | Saving/loading Burn model weights and states | Runtime | `burn-store`, `burn-pack`, `burn_store::BurnpackStore` |

Within runtime storage, Burn exposes two abstraction tiers:

| API Tier | Core Types & Traits | Key Features |
|---|---|---|
| **burn-store API** | `BurnpackStore`, `SafetensorsStore`, `PytorchStore`, `ModuleSnapshot` | Zero-copy mmap, cross-framework adapters, key remapping, lazy loading |
| **Core Record API** | `ModuleRecord` | Simple non-generic record serialization, format-agnostic |

Sources: [burn-book/src/saving-and-loading.md:11-17](), [burn-book/src/saving-and-loading.md:24-36](), [crates/burn-store/src/lib.rs:1-125]()

---

## System Architecture

The following diagram illustrates how model import and storage concepts relate to concrete code entities in the Burn codebase, bridging natural language descriptions to code entities like `BurnpackStore`, `SafetensorsStore`, and `ModuleSnapshot`.

### Model Import and Storage Code Entity Architecture

```mermaid
graph TB
    subgraph "External Formats"
        onnx["Model.onnx"]
        pytorch["Model.pt / .pth"]
        safetensors["Model.safetensors"]
    end

    subgraph "Import & Reading Crates"
        burnonnx["burn-onnx"]
        pyreader["pytorch_reader::PytorchReader"]
    end

    subgraph "Burn Store Crate"
        burnpackstore["burn_store::BurnpackStore"]
        safetensorsstore["burn_store::SafetensorsStore"]
        pytorchstore["burn_store::PytorchStore"]
        modulesnapshot["burn_store::ModuleSnapshot"]
    end

    onnx --> burnonnx
    pytorch --> pyreader
    pytorch --> pytorchstore
    safetensors --> safetensorsstore
    pyreader --> pytorchstore
    
    modulesnapshot --> burnpackstore
    modulesnapshot --> safetensorsstore
    modulesnapshot --> pytorchstore
```

Sources: [burn-book/src/saving-and-loading.md:79-125](), [crates/burn-store/src/pytorch/store.rs:73-130](), [crates/burn-store/src/lib.rs:108-125]()

---

## Model Import and Ingestion Overview

Burn enables importing model weights and parameters from prominent external deep learning frameworks, facilitating reuse of pre-trained networks:

- The **PyTorch import** workflow relies on the `pytorch-reader` crate [crates/burn-store/src/lib.rs:116-124](), a standalone checkpoint and pickle parser that supports various PyTorch checkpoint formats including nested `state_dict`s. This allows Burn to directly load `.pt` and `.pth` files seamlessly with automatic weight transformation (e.g., transposing linear layers, renaming normalization parameters) [crates/burn-store/src/pytorch/store.rs:73]().
- **ONNX import** is supported via the external `burn-onnx` crate, which converts ONNX model files into Burn IR and Rust code representations.

These import workflows allow the translation of popular model formats into Burn’s tensor and module abstractions, preparing them for training or inference in Rust.

For detailed information on the ONNX and PyTorch import mechanisms, including pickle reading, storage, and nested data deserialization, see the child page **[ONNX and PyTorch Import](#7.1)**.

Sources: [crates/burn-store/src/lib.rs:108-125](), [burn-book/src/saving-and-loading.md:115-165]()

---

## Model Storage and Persistence Overview

Burn’s runtime model persistence is encapsulated in the `burn-store` crate [crates/burn-store/src/lib.rs:3-9](), which manages model weight storage and loading with flexible and efficient support for multiple serialization formats:

- **Burnpack format (`.bpk`)**: Burn’s native binary format featuring CBOR metadata, ParamId-based persistence for stateful training, and built-in support for no-std environments [crates/burn-store/src/lib.rs:13-18](). Offers memory-efficient streaming saves and zero-copy loading.
- **SafeTensors format (`.safetensors`)**: An industry-standard serialization offering secure, fast tensor storage used widely in HuggingFace projects and supported by Burn for model interchange [burn-book/src/saving-and-loading.md:86-86]().
- **PyTorch checkpoint files (`.pt` / `.pth`)**: Supported for read-only loading using `PytorchStore` [crates/burn-store/src/pytorch/store.rs:71-72](), with automatic adaptations for naming and tensor layout differences.

The `burn-store` API provides:

- **Zero-copy memory-mapped loading** for large models to minimize memory usage.
- **Filtering and remapping** to selectively load subsets of model parameters and rename keys for compatibility. The `KeyRemapper` struct [crates/burn-store/src/keyremapper.rs:26-30]() handles pattern-based remapping rules.
- **Adapters** that transform tensor data during load/save (e.g., PyTorch-to-Burn conversions, dtype casting) [crates/burn-store/src/adapter.rs:4-7](). The `ModuleAdapter` trait [crates/burn-store/src/adapter.rs:93-144]() defines the interface for these transformations.
- **Flexible partial loading** for incomplete checkpoint recovery [burn-book/src/saving-and-loading.md:71-72]().

At the core, the `ModuleSnapshot` trait allows uniform collection (`collect()`) and application (`apply()`) of parameters across modules with the different stores exposing common interfaces. The `Applier` struct is responsible for applying loaded tensors to module parameters, while `Collector` gathers module tensors.

For deep details on zero-copy loading, key remapping, filtering, appliers, collectors, and backward compatibility, please visit **[Model Records and Persistence](#7.2)**.

Sources: [burn-book/src/saving-and-loading.md:72-88](), [burn-book/src/saving-and-loading.md:81-190](), [crates/burn-store/src/lib.rs:1-155](), [crates/burn-store/src/keyremapper.rs:26-30](), [crates/burn-store/src/adapter.rs:4-7](), [crates/burn-store/src/adapter.rs:93-144]()

---

## Child Pages

This parent page primarily introduces foundational concepts and links to the following child pages for technical detail:

- **[ONNX and PyTorch Import](#7.1)**  
  Describes how Burn imports models: ONNX workflow via `burn-onnx`, PyTorch import via `pytorch-reader` and `burn-store` for loading `.pt`/`.pth` weights, pickle reading, and deserialization strategies.  
  Sources: [crates/burn-store/src/pytorch/store.rs:73-130](), [crates/burn-store/src/lib.rs:108-125]()

- **[Model Records and Persistence](#7.2)**  
  Covers `burn-store` internals for saving/loading parameters using Burnpack format, SafeTensors support, zero-copy loading, tensor remapping/filtering approaches, appliers and collectors, adapters for cross-format transformation, and backward compatibility mechanisms.  
  Sources: [burn-book/src/saving-and-loading.md:72-102](), [crates/burn-store/src/lib.rs:1-155]()

---

By structuring model import and storage capabilities with modular crates and adapters, Burn provides a flexible foundation for high-performance training and deployment workflows compatible with popular external frameworks and formats.

Sources: [burn-book/src/saving-and-loading.md:1-190](), [crates/burn-store/src/lib.rs:1-155](), [crates/burn-store/src/pytorch/store.rs:1-130]()

---

# Page: ONNX and PyTorch Import

# ONNX and PyTorch Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/burn-store/pytorch-tests/tests/linear/export_weights.py](crates/burn-store/pytorch-tests/tests/linear/export_weights.py)
- [crates/burn-store/pytorch-tests/tests/linear/linear_full_model.pt](crates/burn-store/pytorch-tests/tests/linear/linear_full_model.pt)
- [crates/burn-store/pytorch-tests/tests/linear/mod.rs](crates/burn-store/pytorch-tests/tests/linear/mod.rs)
- [crates/burn-store/src/pytorch/mod.rs](crates/burn-store/src/pytorch/mod.rs)
- [crates/pytorch-reader/Cargo.toml](crates/pytorch-reader/Cargo.toml)
- [crates/pytorch-reader/README.md](crates/pytorch-reader/README.md)
- [crates/pytorch-reader/src/lib.rs](crates/pytorch-reader/src/lib.rs)
- [crates/pytorch-reader/src/pickle_reader.rs](crates/pytorch-reader/src/pickle_reader.rs)
- [crates/pytorch-reader/src/reader.rs](crates/pytorch-reader/src/reader.rs)
- [crates/pytorch-reader/src/storage.rs](crates/pytorch-reader/src/storage.rs)
- [crates/pytorch-reader/src/tensor.rs](crates/pytorch-reader/src/tensor.rs)
- [crates/pytorch-reader/src/tests/create_full_model.py](crates/pytorch-reader/src/tests/create_full_model.py)
- [crates/pytorch-reader/src/tests/mod.rs](crates/pytorch-reader/src/tests/mod.rs)
- [crates/pytorch-reader/src/tests/test_data.py](crates/pytorch-reader/src/tests/test_data.py)
- [crates/pytorch-reader/src/tests/test_data/no_crc32.pt](crates/pytorch-reader/src/tests/test_data/no_crc32.pt)

</details>



## Purpose and Scope

The model import infrastructure in Burn provides robust pipelines for converting and loading pre-trained models from external deep learning frameworks into native Burn modules and storage types. This section covers two primary mechanisms:
1. **The ONNX Workflow**: Translating ONNX models into native Rust source code and weight files via the external `burn-onnx` crate (`ModelGen`).
2. **The PyTorch Import Pipeline**: Directly parsing and loading PyTorch checkpoint files (`.pt`/`.pth`) using the in-repo `pytorch-reader` crate (`PytorchReader`, `Tensor`, `StorageSource`) and the `PytorchStore` abstraction in `burn-store`.

The objective is to enable cross-framework interoperability without requiring heavy runtime dependencies, supporting zero-copy parsing, nested state dictionary deserialization, and automatic weight transformation via adapters.

Sources: [crates/burn-store/src/pytorch/mod.rs:1-47](), [crates/pytorch-reader/src/tensor.rs:43-52]()

---

## ONNX Workflow via `burn-onnx`

Burn's ONNX support centers on a code generation approach implemented in the external `burn-onnx` crate. Instead of interpreting ONNX graphs at runtime, the system converts ONNX protobuf definitions into idiomatic Rust source code using `ModelGen`. This Rust code integrates directly with Burn’s native module system and configuration macros.

### Workflow Architecture and Data Flow

ONNX Workflow Architecture
```mermaid
graph TD
    subgraph NaturalLanguageSpace["ModelConversionDomain"]
        ONNX_File["model.onnx"]
    end

    subgraph CodeEntitySpace["BurnOnnxCrateAndBuildSystem"]
        ModelGen["burn_onnx::ModelGen"]
        BuildRS["build.rs"]
        Parser["ONNX Parser & IR"]
        Codegen["Burn Code Generator"]
    end

    subgraph RuntimeSpace["BurnRuntimeAndStorage"]
        GeneratedRust["Generated Rust Module"]
        BPKWeights["Burnpack Weights"]
        ModuleTrait["burn::module::Module"]
    end

    ONNX_File --> ModelGen
    ModelGen --> BuildRS
    BuildRS --> Parser
    Parser --> Codegen
    Codegen --> GeneratedRust
    Codegen --> BPKWeights
    GeneratedRust --> ModuleTrait
```

This flow outlines:
- The initial ONNX file is provided as input to the `ModelGen` struct in `burn-onnx`.
- `build.rs` scripts orchestrate the generation during the build process.
- The parser consumes ONNX protobufs and builds an intermediate representation (IR).
- The IR is translated into Burn-native Rust code, including Rust module structure and definitions.
- The weights are serialized into a Burnpack file (`.bpk`).
- At runtime, the generated Rust module conforms to Burn’s `Module` trait, enabling native execution and further training if needed.

### Key Benefits of Burn's ONNX Import
- **Compile-time Code Generation**: Rust compiler optimizations apply directly on the generated source for performance gains like inlining and dead code elimination.
- **No ONNX Runtime Dependency**: Eliminates the need for an ONNX runtime or interpreter.
- **Backend Independence**: Models run on any Burn-supported backend (e.g., Flex, CubeCL).
- **Trainability & Embedding**: Generated models support further training and can embed weights in binary for portability.

Sources: [crates/burn-store/src/pytorch/mod.rs:1-47]()

---

## PyTorch Import Workflow via `pytorch-reader` and `PytorchStore`

Burn’s PyTorch import pipeline is implemented entirely in Rust via the `pytorch-reader` crate combined with the higher-level `PytorchStore` abstraction in `burn-store`. This enables loading PyTorch checkpoint files directly without requiring Python or the PyTorch runtime.

### Overall PyTorch Import Architecture

PyTorch Architecture Mapping
```mermaid
graph TD
    subgraph CodeEntitySpace["PyTorch Reading & Storage Layer"]
        PytorchStore["burn_store::pytorch::PytorchStore"]
        PytorchReader["pytorch_reader::reader::PytorchReader"]
        StorageSource["pytorch_reader::storage::StorageSource"]
        Tensor["pytorch_reader::tensor::Tensor"]
        Deserializer["pytorch_reader::nested::de::Deserializer"]
    end

    PytorchStore --> PytorchReader
    PytorchReader --> StorageSource
    PytorchReader --> Tensor
    PytorchStore --> Deserializer
```

- `PytorchStore` encapsulates the primary API for reading `.pt` and `.pth` files [crates/burn-store/src/pytorch/mod.rs:21-37](). It provides features like top-level key extraction, regex filtering, key remapping, and partial loading [crates/burn-store/src/pytorch/mod.rs:25-28]().
- Internally, it uses `PytorchReader` to parse and lazily load tensors from checkpoint files [crates/pytorch-reader/src/reader.rs:160-162]().
- `StorageSource` manages container-specific byte retrieval (`ZipSource`, `TarSource`, `LegacySource`) [crates/pytorch-reader/src/storage.rs:23-68]().
- `Tensor` represents individual lazily-loaded tensors with metadata and read handles [crates/pytorch-reader/src/tensor.rs:53-76]().
- `Deserializer` handles nested configuration and state structures via Serde [crates/pytorch-reader/src/reader.rs:5-5]().

Sources: [crates/burn-store/src/pytorch/mod.rs:1-47](), [crates/pytorch-reader/src/reader.rs:160-162](), [crates/pytorch-reader/src/storage.rs:23-68](), [crates/pytorch-reader/src/tensor.rs:53-76](), [crates/pytorch-reader/src/reader.rs:5-5]()

### `PytorchReader`: Container Formats and Lazy Tensor Loading

`pytorch-reader` supports several PyTorch checkpoint formats represented under `FileFormat` and `StorageSource` [crates/pytorch-reader/src/reader.rs:100-110](), [crates/pytorch-reader/src/storage.rs:23-28]():
- **ZIP-based (`FileFormat::Zip`)** — Files saved as ZIP archives containing a pickle (`data.pkl`) and storage entries [crates/pytorch-reader/src/lib.rs:32-34](), [crates/pytorch-reader/src/storage.rs:103-128]().
- **Legacy Stream (`FileFormat::Legacy`)** — Serialized in a custom binary layout with tensor metadata and storage concatenated [crates/pytorch-reader/src/lib.rs:36-39]().
- **TAR-based (`FileFormat::Tar`)** — Compressed tar archive format [crates/pytorch-reader/src/lib.rs:41-45]().
- **Plain Pickle Files (`FileFormat::Pickle`)** — For configurations or non-tensor data [crates/pytorch-reader/src/lib.rs:47-48]().

The reader automatically detects the format and reads tensor metadata lazily, deferring actual byte reading until `Tensor::read` is invoked [crates/pytorch-reader/src/tensor.rs:113-134]().

Sources: [crates/pytorch-reader/src/lib.rs:32-48](), [crates/pytorch-reader/src/storage.rs:103-128](), [crates/pytorch-reader/src/tensor.rs:113-134](), [crates/pytorch-reader/src/reader.rs:100-110]()

### Core Tensor Representation

- **Metadata**: Includes the tensor’s dotted path name (e.g., `"encoder.0.weight"`), data type (`DType`), and shape dimensions [crates/pytorch-reader/src/tensor.rs:57-63]().
- **Lazy Byte Reader**: The closure stored in `read` will, when invoked, read tensor bytes from the source container, supporting multi-threaded concurrent reads [crates/pytorch-reader/src/tensor.rs:43-44](), [crates/pytorch-reader/src/tensor.rs:113-134]().
- **Transposed Views**: The `transposed` field allows for efficient loading of 2-D tensors that were saved as transposed views, avoiding an extra copy operation [crates/pytorch-reader/src/tensor.rs:64-65](), [crates/pytorch-reader/src/tensor.rs:147-156]().
- **DType Variants**: Supported data types include floating-point (`F64`, `F32`, `F16`, `BF16`), integer variants (`I64`, `I32`, `I16`, `I8`, `U64`, `U32`, `U16`, `U8`), and normalized boolean values (`Bool`) guaranteed to be 0 or 1 [crates/pytorch-reader/src/tensor.rs:13-29](). The `DType::size` method returns the byte size of one element [crates/pytorch-reader/src/tensor.rs:33-40]().

Sources: [crates/pytorch-reader/src/tensor.rs:13-66](), [crates/pytorch-reader/src/tensor.rs:113-156](), [crates/pytorch-reader/src/tensor.rs:33-40]()

### Pickle Reading and Container Mechanics

The pickle parser in `pytorch-reader` acts as a stack machine modeled after CPython's unpickler [crates/pytorch-reader/src/pickle_reader.rs:9-14](). Three key hooks make it PyTorch-aware:
1. Persistent IDs resolve storage references [crates/pytorch-reader/src/pickle_reader.rs:9-14]().
2. `REDUCE` calls to `torch._utils._rebuild_tensor*` turn storage references into lazy tensors [crates/pytorch-reader/src/pickle_reader.rs:9-14]().
3. `BUILD` calls on `torch.nn.Module` objects unpack full-model saves into `state_dict()` representations [crates/pytorch-reader/src/pickle_reader.rs:9-14]().

The `OpCode` enum defines all supported pickle opcodes, from protocol 0 to 5 [crates/pytorch-reader/src/pickle_reader.rs:69-141](). The `PickleError` enum covers various parsing issues, including unsupported opcodes, invalid protocols, and stack underflows [crates/pytorch-reader/src/pickle_reader.rs:28-61]().

`StorageSource` abstracts over `ZipSource`, `TarSource`, and `LegacySource` to provide positional read access (`read(&self, key, start, max_len)`) without holding the entire storage in memory [crates/pytorch-reader/src/storage.rs:23-56]().

Sources: [crates/pytorch-reader/src/pickle_reader.rs:9-14](), [crates/pytorch-reader/src/storage.rs:23-56](), [crates/pytorch-reader/src/pickle_reader.rs:69-141](), [crates/pytorch-reader/src/pickle_reader.rs:28-61]()

### Nested Data Deserialization

`pytorch-reader` parses PyTorch state dictionary structures, which can contain nested Python dictionaries, lists, and primitive types for configurations or parameters [crates/pytorch-reader/src/lib.rs:23-26]().

- These nested data are represented by the `NestedValue` enum, a tree structure for holding maps, vectors, and scalar values [crates/pytorch-reader/src/reader.rs:5-5]().
- A custom Serde-compatible `Deserializer` converts `NestedValue` into Rust types, supporting custom adapters for deserializing into Burn module configurations [crates/pytorch-reader/src/reader.rs:5-5]().
- Safety limits such as `MAX_PICKLE_SIZE` (100 MiB) and `MAX_TENSOR_SIZE` (10 GiB on 64-bit, 2 GiB on 32-bit) protect against malformed or malicious files [crates/pytorch-reader/src/lib.rs:81-97]().

Sources: [crates/pytorch-reader/src/lib.rs:23-26](), [crates/pytorch-reader/src/reader.rs:5-5](), [crates/pytorch-reader/src/lib.rs:81-97]()

### Data Flow Diagram For PyTorch Reader

PyTorch Reader Sequence Diagram
```mermaid
sequenceDiagram
    participant User as "UserCode"
    participant PyStore as "PytorchStore"
    participant PyReader as "PytorchReader"
    participant Tensor as "Tensor"
    participant StorageSource as "StorageSource"

    User->>PyStore: "from_file(path)"
    PyStore->>PyReader: "PytorchReader::new(path)"
    PyReader->>StorageSource: "ZipSource::open(path)"
    PyReader->>Tensor: "Parse metadata, construct Tensor"
    PyStore->>User: "Return initialized store"

    User->>Tensor: "tensor.read()"
    Tensor->>StorageSource: "storage.read(key, start, max_len)"
    StorageSource-->>Tensor: "Contiguous raw bytes"
    Tensor-->>User: "Result<Vec<u8>>"
```

Sources: [crates/pytorch-reader/src/reader.rs:145-189](), [crates/pytorch-reader/src/tensor.rs:43-146](), [crates/pytorch-reader/src/storage.rs:23-68](), [crates/pytorch-reader/src/lib.rs:59-97]()

---

## Summary

This page detailed the two principal model import workflows Burn supports:

| Model Format | Crate & Key Entities | Description & Features |
|--------------|----------------------|------------------------|
| ONNX | `burn-onnx` (`ModelGen`) | Compile-time Rust source generation, zero runtime ONNX dependency, multi-backend support |
| PyTorch | `pytorch-reader` (`PytorchReader`, `Tensor`, `StorageSource`) + `burn-store` (`PytorchStore`) | Pure Rust checkpoint parsing, lazy tensor reads, nested config deserialization via `Deserializer`, weight remapping and adapters |

Sources: [crates/burn-store/src/pytorch/mod.rs:1-47](), [crates/pytorch-reader/src/reader.rs:145-189]()

---

## Appendix: Key `pytorch-reader` Types Overview

| Type/Struct | Role | Source File & Lines |
|---|---|---|
| `PytorchReader` | Entrypoint for loading PyTorch checkpoint files | [crates/pytorch-reader/src/reader.rs:146-189]() |
| `Tensor` | Representation of a checkpoint tensor with lazy read handle | [crates/pytorch-reader/src/tensor.rs:53-146]() |
| `DType` | Enum of supported tensor data types | [crates/pytorch-reader/src/tensor.rs:13-41]() |
| `StorageSource` | Trait over container storage formats (ZIP/TAR/Legacy) | [crates/pytorch-reader/src/storage.rs:23-68]() |
| `Deserializer` | Serde-compatible deserializer from `NestedValue` | [crates/pytorch-reader/src/reader.rs:5-5]() |
| `PickleError` | Error type for pickle parsing operations | [crates/pytorch-reader/src/pickle_reader.rs:28-61]() |
| `OpCode` | Enum of supported pickle opcodes | [crates/pytorch-reader/src/pickle_reader.rs:69-141]() |

Sources: [crates/pytorch-reader/src/reader.rs:146-189](), [crates/pytorch-reader/src/tensor.rs:13-146](), [crates/pytorch-reader/src/storage.rs:23-68](), [crates/pytorch-reader/src/pickle_reader.rs:28-61](), [crates/pytorch-reader/src/pickle_reader.rs:69-141]()

---

*This page is a leaf page and contains no child pages.*

---

# Page: Model Records and Persistence

# Model Records and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burn-book/src/saving-and-loading.md](burn-book/src/saving-and-loading.md)
- [crates/burn-pack/README.md](crates/burn-pack/README.md)
- [crates/burn-pack/src/atomic.rs](crates/burn-pack/src/atomic.rs)
- [crates/burn-pack/src/base.rs](crates/burn-pack/src/base.rs)
- [crates/burn-pack/src/lib.rs](crates/burn-pack/src/lib.rs)
- [crates/burn-pack/src/reader.rs](crates/burn-pack/src/reader.rs)
- [crates/burn-pack/src/writer.rs](crates/burn-pack/src/writer.rs)
- [crates/burn-pack/tests/common/mod.rs](crates/burn-pack/tests/common/mod.rs)
- [crates/burn-pack/tests/errors.rs](crates/burn-pack/tests/errors.rs)
- [crates/burn-pack/tests/lazy_writer.rs](crates/burn-pack/tests/lazy_writer.rs)
- [crates/burn-pack/tests/round_trip.rs](crates/burn-pack/tests/round_trip.rs)
- [crates/burn-store/README.md](crates/burn-store/README.md)
- [crates/burn-store/benches/unified_loading.rs](crates/burn-store/benches/unified_loading.rs)
- [crates/burn-store/benches/unified_saving.rs](crates/burn-store/benches/unified_saving.rs)
- [crates/burn-store/benches/zero_copy_loading.rs](crates/burn-store/benches/zero_copy_loading.rs)
- [crates/burn-store/src/adapter.rs](crates/burn-store/src/adapter.rs)
- [crates/burn-store/src/applier.rs](crates/burn-store/src/applier.rs)
- [crates/burn-store/src/burnpack.rs](crates/burn-store/src/burnpack.rs)
- [crates/burn-store/src/collector.rs](crates/burn-store/src/collector.rs)
- [crates/burn-store/src/keyremapper.rs](crates/burn-store/src/keyremapper.rs)
- [crates/burn-store/src/lib.rs](crates/burn-store/src/lib.rs)
- [crates/burn-store/src/pytorch/store.rs](crates/burn-store/src/pytorch/store.rs)
- [crates/burn-store/src/pytorch/tests/store/mod.rs](crates/burn-store/src/pytorch/tests/store/mod.rs)
- [crates/burn-store/src/safetensors/store.rs](crates/burn-store/src/safetensors/store.rs)
- [crates/burn-store/src/safetensors/tests/adapter.rs](crates/burn-store/src/safetensors/tests/adapter.rs)
- [crates/burn-store/src/safetensors/tests/direct_access.rs](crates/burn-store/src/safetensors/tests/direct_access.rs)
- [crates/burn-store/src/safetensors/tests/error_handling.rs](crates/burn-store/src/safetensors/tests/error_handling.rs)
- [crates/burn-store/src/safetensors/tests/file_io.rs](crates/burn-store/src/safetensors/tests/file_io.rs)
- [crates/burn-store/src/safetensors/tests/filtering.rs](crates/burn-store/src/safetensors/tests/filtering.rs)
- [crates/burn-store/src/safetensors/tests/integration.rs](crates/burn-store/src/safetensors/tests/integration.rs)
- [crates/burn-store/src/safetensors/tests/metadata.rs](crates/burn-store/src/safetensors/tests/metadata.rs)
- [crates/burn-store/src/safetensors/tests/mixed_datatypes.rs](crates/burn-store/src/safetensors/tests/mixed_datatypes.rs)
- [crates/burn-store/src/safetensors/tests/pytorch_import.rs](crates/burn-store/src/safetensors/tests/pytorch_import.rs)
- [crates/burn-store/src/safetensors/tests/round_trip.rs](crates/burn-store/src/safetensors/tests/round_trip.rs)
- [crates/burn-store/tests/apply_dtype.rs](crates/burn-store/tests/apply_dtype.rs)
- [crates/burn-store/tests/burnpack_store.rs](crates/burn-store/tests/burnpack_store.rs)
- [crates/burn-store/tests/safetensors_atomic_save.rs](crates/burn-store/tests/safetensors_atomic_save.rs)
- [crates/burn-vision/tests/common/mod.rs](crates/burn-vision/tests/common/mod.rs)

</details>



This page covers Burn's persistence systems for saving and loading model parameters and state. It details the core **Record API**, the high-level **Store API** (`burn-store`), the native **Burnpack** format via `burn-pack`, SafeTensors integration, PyTorch `.pt/.pth` pickle parsing, zero-copy lazy loading, tensor remapping and filtering, appliers and collectors, adapters for cross-framework compatibility, and backward compatibility.

---

## Overview

Burn provides two primary and complementary persistence mechanisms:

1.  **Record API**: A minimal, non-generic system in `burn-core` for serializing module parameters, storing the triplet of parameter path, `ParamId`, and `TensorData`, serialized using the Burnpack format [crates/burn-core/src/store/mod.rs:1-13]().

2.  **Store API (`burn-store` crate)**: An advanced serialization and persistence library that builds on the Record API to provide:
    *   Efficient, zero-copy, lazy memory-mapped loading [crates/burn-store/src/lib.rs:16-20]()
    *   Support for multiple file formats: Burnpack (native `.bpk`), SafeTensors (`.safetensors`), and PyTorch pickle files (`.pt/.pth`) [crates/burn-store/src/lib.rs:13-18]()
    *   Tensor filtering (selective loading/saving) [crates/burn-store/src/lib.rs:17-18]()
    *   Key remapping for name translation during import/export [crates/burn-store/src/lib.rs:18-19]()
    *   Adapters to convert between different module formats (e.g., PyTorch to Burn) [crates/burn-store/README.md:20-21]()
    *   Partial loading and backward compatibility [burn-book/src/saving-and-loading.md:71-72]()
    *   Streaming saves to bound peak memory usage [crates/burn-store/README.md:24-26]()

The Store API transparently handles backend independence and precision conversions (e.g., F32 to F16) using a flexible adapter system [burn-book/src/saving-and-loading.md:34-36](). Module weights can therefore be saved with one backend and loaded on another or with different precision settings.

**Important:** Parameter initialization is lazy; no tensor allocation or kernels run until the module is used. This allows safe loading and applying weights without immediate materialization cost [burn-book/src/saving-and-loading.md:40-44]().

Sources: [crates/burn-core/src/store/mod.rs:1-13](), [crates/burn-store/src/lib.rs:13-20](), [crates/burn-store/README.md:16-33](), [burn-book/src/saving-and-loading.md:34-44]()

---

## The Store API and Core Abstractions

The `burn-store` crate exposes traits and core components orchestrating the persistence workflow. At the core are the `ModuleSnapshot` and `ModuleStore` traits, with `Collector` and `Applier` handling tensor extraction and application respectively.

### Key Components and Data Flow

Diagram: Store Architecture and Component Flow
```mermaid
graph TD
    ModuleSnapshot["ModuleSnapshot (burn_store::traits::ModuleSnapshot)"] -->|collect/save| PackTensorVec["Vec<burn_pack::Tensor>"]
    PackTensorVec -->|apply/load| ModuleSnapshot

    Collector["Collector (burn_store::collector::Collector)"] -->|traverses & captures tensors| PackTensor["burn_pack::Tensor"]
    Applier["Applier (burn_store::applier::Applier)"] -->|walks module & applies tensors| ModuleAdapter["ModuleAdapter (burn_store::adapter::ModuleAdapter)"]

    BurnpackStore["BurnpackStore (burn_store::burnpack::BurnpackStore)"] -.->|implements| ModuleSnapshot
    SafetensorsStore["SafetensorsStore (burn_store::safetensors::store::SafetensorsStore)"] -.->|implements| ModuleSnapshot
    PytorchStore["PytorchStore (burn_store::pytorch::store::PytorchStore)"] -.->|implements| ModuleSnapshot

    ModuleAdapter -.->|adapts weights/transforms keys| Applier
    ModuleAdapter -.->|adapts weights/transforms keys| Collector

    KeyRemapper["KeyRemapper (burn_store::keyremapper::KeyRemapper)"] -.->|tensor key remapping| Applier
```
Sources: [crates/burn-store/src/applier.rs:73-135](), [crates/burn-store/src/collector.rs:1-110](), [crates/burn-store/src/adapter.rs:93-143](), [crates/burn-store/src/lib.rs:65-73](), [crates/burn-store/src/burnpack.rs](), [crates/burn-store/src/safetensors/store.rs:79](), [crates/burn-store/src/pytorch/store.rs:71](), [crates/burn-store/src/keyremapper.rs]()

-   **`ModuleSnapshot` trait** extends Burn modules with `save_into()` and `load_from()` to interact with model storage backends [crates/burn-store/src/lib.rs:65-73]().
-   **`Collector`** traverses the module structure, extracting tensors as `burn_pack::Tensor` entries, tracking module container stacks for context [crates/burn-store/src/collector.rs:1-110]().
-   **`Applier`** traverses the module and applies loaded tensors back to parameters, with support for adapters that transform data or rename parameters. It enforces dtype consistency through `TargetDType` checks and tracks applied, skipped, and missing tensors [crates/burn-store/src/applier.rs:36-135]().
-   **Adapters** are composable transformations of tensors and their keys, supporting cross-format compatibility (e.g., PyTorch weight transposition) and mixed-precision storage [crates/burn-store/src/adapter.rs:93-143]().

Sources: [crates/burn-store/src/applier.rs:36-135](), [crates/burn-store/src/collector.rs:1-110](), [crates/burn-store/src/adapter.rs:93-143](), [crates/burn-store/src/lib.rs:65-73]()

---

## Supported Storage Formats

| Format          | Extension      | Crate Feature | Description                                                                               |
| :-------------- | :------------- | :------------ | :---------------------------------------------------------------------------------------- |
| **Burnpack**    | `.bpk`         | default       | Burn's native format based on CBOR metadata and aligned tensor data [crates/burn-store/src/lib.rs:13](), [crates/burn-pack/src/writer.rs:49-62]() |
| **SafeTensors** | `.safetensors` | `safetensors` | Industry-standard secure tensor serialization format [crates/burn-store/src/safetensors/store.rs:77-84]() |
| **PyTorch**     | `.pt`, `.pth`  | `pytorch`     | Direct loading of PyTorch state dict files via pickle parsing [crates/burn-store/src/pytorch/store.rs:73-87]() |

### Burnpack Format

-   Uses a magic number header `"BURN"` and stores metadata in CBOR for flexibility and easy extensibility [crates/burn-pack/src/lib.rs:56-73]().
-   Tensors are serialized with a 256-byte aligned data section (`TENSOR_ALIGNMENT`), enabling zero-copy memory mapping [crates/burn-pack/src/lib.rs:85-91]().
-   Parameters are keyed by path and persist `ParamId` for saved training state [crates/burn-pack/src/lib.rs:69-71]().
-   The `burn_pack::Writer` supports streaming writes, reading tensors to bytes lazily, which bounds peak memory to the size of the largest tensor [crates/burn-pack/src/writer.rs:46-49]().

### SafeTensors Format

-   Implemented in `SafetensorsStore` wrapping the official `safetensors` Rust crate for serialization and deserialization [crates/burn-store/src/safetensors/store.rs:1-84]().
-   Supports file and in-memory stores, filters tensors, and remaps names [crates/burn-store/src/safetensors/store.rs:77-175]().
-   Saves are atomic: a temporary sibling file is written and renamed into place to prevent truncation or partial files [crates/burn-store/src/safetensors/store.rs:110-123]().

### PyTorch Store

-   `PytorchStore` supports loading PyTorch `.pt/.pth` files, parsing their pickle format using the external `pytorch-reader` crate [crates/burn-store/src/pytorch/store.rs:18-87]().
-   Supports top-level dictionary keys (e.g., `"state_dict"`) to access nested parameter dictionaries [crates/burn-store/src/pytorch/store.rs:119-134]().
-   Applies weight transformation adapters such as `PyTorchToBurnAdapter` to convert PyTorch layouts to Burn-compatible formats (e.g., transposing Linear layer weights) [crates/burn-store/src/pytorch/store.rs:65-70]().

Sources: [crates/burn-store/src/lib.rs:13-20](), [crates/burn-pack/src/writer.rs:30-48](), [crates/burn-pack/src/lib.rs:56-91](), [crates/burn-store/src/safetensors/store.rs:77-143](), [crates/burn-store/src/pytorch/store.rs:18-134]()

---

## Zero-Copy Loading, Lazy Tensor Materialization, and Streaming Serialization

### Lazy Materialization and Streaming Writes

-   Tensors can be constructed with deferred byte providers (`Tensor::deferred`) that produce raw bytes only when requested [crates/burn-pack/tests/lazy_writer.rs:67-77](). This allows the `Writer` to stream model serialization without materializing all data upfront [crates/burn-pack/src/writer.rs:46-49]().
-   The `Writer` can compute the data layout (`plan()`) without causing any tensor byte evaluation [crates/burn-pack/tests/lazy_writer.rs:97-110]().

### Memory-Mapped Loading

-   When available (with the `std` feature), Burnpack and SafeTensors loaders use memory mapping for efficient zero-copy access to tensor bytes, minimizing RAM usage during loading [crates/burn-store/src/lib.rs:73-80]().

### Streaming Saves and Atomic File Updates

-   `burn-pack::Writer` streams tensor data sequentially, reading each tensor's bytes lazily into a fixed-size buffer chunk (`WRITE_CHUNK_SIZE = 8 MiB`), bounding peak memory use [crates/burn-pack/src/writer.rs:30-38]().
-   SafeTensors saves are performed atomically by writing first to a temporary sibling file and renaming, preserving the previous checkpoint on failures [crates/burn-store/src/safetensors/store.rs:110-123]().

Diagram: Zero-Copy and Lazy Loading Mechanisms
```mermaid
graph TD
    LazyTensorMaterialization["Lazy Tensor Materialization"] --> TensorDeferred["burn_pack::tensor::Tensor::deferred"]
    StreamingSave["Streaming Container Save"] --> WriterComponent["burn_pack::writer::Writer"]
    MemoryMappedLoad["Memory-Mapped File Loading"] --> ReaderComponent["burn_pack::reader::Reader"]
```
Sources: [crates/burn-pack/tests/lazy_writer.rs:67-110](), [crates/burn-pack/src/writer.rs:30-49](), [crates/burn-store/src/lib.rs:73-80](), [crates/burn-store/src/safetensors/store.rs:110-123]()

---

## Filtering, Key Remapping, and Adapters

### Filtering

The `PathFilter` system enables selection of which tensors to load or save:
-   Supports regex-based matching, exact full-path matches, and custom predicates [crates/burn-store/src/pytorch/store.rs:136-207]().
-   Enables partial loading scenarios (subsets of model weights) [burn-book/src/saving-and-loading.md:71-72]().

### Key Remapping

-   The `KeyRemapper` component uses regex search/replace rules to rename keys (tensor paths) during load/save [crates/burn-store/src/lib.rs:104-106]().
-   Used extensively when importing PyTorch weights or saving SafeTensors with alternate naming conventions [crates/burn-store/README.md:27-29]().

### Module Adapters

-   The `ModuleAdapter` trait applies transformations to tensors during load or save to reconcile format differences [crates/burn-store/src/adapter.rs:93-143]().
-   Common adapters include `PyTorchToBurnAdapter` which transposes weights of fully connected and convolution layers, and renames batch norm parameters [crates/burn-store/src/pytorch/store.rs:65-70]().
-   `HalfPrecisionAdapter` performs dtype casting F32↔F16 transparently [crates/burn-store/src/adapter.rs:5-6]().
-   Adapters can be chained for composability via `ChainAdapter` [crates/burn-store/src/adapter.rs:127-160]().

Adapters receive tensors and the **module container stack** context—a stack of user-defined module names (`Struct:Linear`, `Vec`, `Enum:ConvType`, etc.) representing the path in the module hierarchy—allowing context-aware transformations [crates/burn-store/src/adapter.rs:22-90]().

Sources: [crates/burn-store/src/pytorch/store.rs:136-207](), [burn-book/src/saving-and-loading.md:71-72](), [crates/burn-store/src/lib.rs:104-106](), [crates/burn-store/src/adapter.rs:22-160]()

---

## Partial Loading, Backward Compatibility, and Robustness

### Partial and Selective Loading

-   `allow_partial(true)` enables loading of records where not all parameters are present, skipping missing tensors without error [burn-book/src/saving-and-loading.md:71-72]().
-   `try_load_record()` supports fallible loading for partial or robust recovery [burn-book/src/saving-and-loading.md:71-72]().

### Enum Variant Skipping

-   The `skip_enum_variants` option enables path matching where intermediate Burn enum variant names are ignored [crates/burn-store/src/applier.rs:96-98](). For instance, a parameter path `"feature.BaseConv.weight"` can match just `"feature.weight"` in the loaded checkpoint, easing imports from frameworks without equivalent enum variant hierarchy [crates/burn-store/src/applier.rs:96-98]().

### Application Results and Error Tracking

-   The `Applier` collects detailed result data in `ApplyResult`:
    *   Which tensor paths were successfully applied
    *   Which were skipped or unused
    *   Errors encountered during application (`ApplyError`)
-   This facilitates debugging and validation of checkpoint loading [crates/burn-store/src/applier.rs:86-91]().

### Pickle Parsing and PyTorch Integration

-   The PyTorch loader works with Python pickle format files directly via the `pytorch-reader` crate [crates/burn-store/src/pytorch/store.rs:18-19]().
-   The internal `pytorch-reader` crate decodes nested dictionaries representing state dicts, mapping pytorch tensors to Burn format tensors [crates/burn-store/src/lib.rs:113-122]().
-   Key remapping and adapters automatically handle naming conventions and tensor layout differences [crates/burn-store/src/pytorch/store.rs:65-70]().

Diagram: Robustness and Application Flow
```mermaid
graph TD
    PartialLoading["Partial Loading and Validation"] --> ModuleRecordCode["burn_core::store::ModuleRecord"]
    EnumVariantSkipping["Enum Variant Path Skipping"] --> ApplierCode["burn_store::applier::Applier"]
    ApplyResultMetrics["Application Result Metrics"] --> ApplyResultCode["burn_store::apply_result::ApplyResult"]
```
Sources: [crates/burn-core/src/store/mod.rs:1-13](), [crates/burn-store/src/applier.rs:75-99](), [crates/burn-store/src/pytorch/store.rs:18-19](), [crates/burn-store/src/lib.rs:113-122]()

---

## Example Usage for Saving and Loading Models

```rust
use burn_store::{ModuleSnapshot, BurnpackStore, SafetensorsStore, PytorchStore, PyTorchToBurnAdapter, HalfPrecisionAdapter};

// Save a model to Burnpack format
let mut burnpack_store = BurnpackStore::from_file("model.bpk");
model.save_into(&mut burnpack_store)?;

// Load from Burnpack
let mut burnpack_store = BurnpackStore::from_file("model.bpk");
model.load_from(&mut burnpack_store)?;

// Save to SafeTensors with half-precision conversion (F32 -> F16)
let half_adapter = HalfPrecisionAdapter::new();
let mut safetensors_store = SafetensorsStore::from_file("model_f16.safetensors")
    .with_to_adapter(half_adapter.clone());
model.save_into(&mut safetensors_store)?;

// Load SafeTensors back with F16 -> F32
let mut safetensors_store = SafetensorsStore::from_file("model_f16.safetensors")
    .with_from_adapter(half_adapter);
model.load_from(&mut safetensors_store)?;

// Load weights from PyTorch `.pth` file with automatic conversion
let mut pytorch_store = PytorchStore::from_file("model.pth")
    .with_top_level_key("state_dict")
    .allow_partial(true);
model.load_from(&mut pytorch_store)?;
```
Sources: [burn-book/src/saving-and-loading.md:74-190](), [crates/burn-store/README.md:36-62]()

---

## Summary

Burn’s **model records and persistence** system enables efficient, flexible, and backend-agnostic saving and loading of deep learning models with:

-   Native Burnpack format optimized for streaming and zero-copy memory-mapped loading [crates/burn-store/README.md:16-18]()
-   Industry-standard SafeTensors support providing secure serialization [crates/burn-store/README.md:19-19]()
-   Direct PyTorch weight import with adapters for conversion [crates/burn-store/README.md:20-21]()
-   Lazy tensor materialization and streaming serialization to constrain memory usage [crates/burn-store/README.md:22-26]()
-   Powerful tensor filtering and remapping for flexible workflows [crates/burn-store/README.md:27-29]()
-   Adapter system for layout transformations and mixed precision [crates/burn-store/README.md:30-31]()
-   Robust partial loading and backwards compatibility support [burn-book/src/saving-and-loading.md:71-72]()

This ecosystem supports a variety of hardware backends and training workflows, easing interoperability with PyTorch-based ecosystems and providing a solid foundation for training state persistence.

Sources: [crates/burn-core/src/store/mod.rs:1-13](), [crates/burn-store/README.md:15-33](), [burn-book/src/saving-and-loading.md:71-72]()

---

## References and Sources

-   [crates/burn-core/src/store/mod.rs:1-13]()
-   [crates/burn-store/src/lib.rs:3-81]()
-   [crates/burn-store/src/applier.rs:36-135]()
-   [crates/burn-store/src/adapter.rs:22-160]()
-   [crates/burn-store/src/collector.rs:1-110]()
-   [crates/burn-store/src/safetensors/store.rs:77-143]()
-   [crates/burn-store/src/pytorch/store.rs:18-134]()
-   [crates/burn-pack/src/writer.rs:30-49]()
-   [crates/burn-pack/tests/lazy_writer.rs:67-110]()
-   [burn-book/src/saving-and-loading.md:34-72]()

---

# Page: Quantization

# Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burn-book/src/performance/quantization.md](burn-book/src/performance/quantization.md)
- [crates/burn-backend-tests/tests/tensor/float/quantization/accuracy.rs](crates/burn-backend-tests/tests/tensor/float/quantization/accuracy.rs)
- [crates/burn-backend-tests/tests/tensor/float/quantization/mod.rs](crates/burn-backend-tests/tests/tensor/float/quantization/mod.rs)
- [crates/burn-backend-tests/tests/tensor/float/stats/display.rs](crates/burn-backend-tests/tests/tensor/float/stats/display.rs)
- [crates/burn-backend/src/quantization/mod.rs](crates/burn-backend/src/quantization/mod.rs)
- [crates/burn-flex/src/ops/qtensor.rs](crates/burn-flex/src/ops/qtensor.rs)
- [crates/burn-flex/src/quant_codes.rs](crates/burn-flex/src/quant_codes.rs)
- [crates/burn-pack/src/tensor.rs](crates/burn-pack/src/tensor.rs)
- [crates/burn-std/src/data/tensor/base.rs](crates/burn-std/src/data/tensor/base.rs)
- [crates/burn-std/src/data/tensor/conversion.rs](crates/burn-std/src/data/tensor/conversion.rs)
- [crates/burn-std/src/tensor/quantization/base.rs](crates/burn-std/src/tensor/quantization/base.rs)
- [crates/burn-std/src/tensor/quantization/mod.rs](crates/burn-std/src/tensor/quantization/mod.rs)
- [crates/burn-std/src/tensor/quantization/packing.rs](crates/burn-std/src/tensor/quantization/packing.rs)
- [crates/burn-store/src/bridge.rs](crates/burn-store/src/bridge.rs)

</details>



This wiki page provides a high-level overview of quantized tensor support in the Burn deep learning framework. Quantization reduces memory footprints and accelerates computations by storing tensors and executing operations in lower-precision data types (such as 8-bit, 4-bit, or 2-bit integers or floating-point representations) alongside scaling parameters. Burn supports post-training quantization (PTQ) with flexible granularities, multi-level scaling, and various calibration methods.

For detailed technical information on quantization configurations, schemes, strategies, and calibration, see the child page [Quantization Schemes and Strategies](#8.1). For backend-specific trait implementations, kernel execution details, and integration approaches, see [Backend Quantization Implementations](#8.2).

---

## Overview and Architecture

Burn's quantization framework separates the concerns of quantization scheme representation (`QuantScheme`) and quantized tensor operations (`QTensorOps`). The `QuantScheme` encapsulates how tensors are quantized, including the value range, quantization granularity (per-tensor or per-block), scaling data types, and storage format [crates/burn-std/src/tensor/quantization/base.rs:3-4]().

Quantized tensors carry the quantized integer or low-bit data plus associated quantization parameters such as block and global scales. These parameters are managed by `QuantizedBytes` [crates/burn-std/src/data/tensor/base.rs:202]() and `QParams` [crates/burn-std/src/tensor/quantization/base.rs:77](). The flexible two-level scaling model allows Burn to use block-level scales normalized by a global per-tensor scale to avoid precision loss or underflow in narrow scale formats [crates/burn-std/src/tensor/quantization/base.rs:123-129]().

Quantized tensor trait implementations (`QTensorOps`) provide core methods to create quantized tensors from raw data, perform dynamic quantization using calibration, and dequantize for inference or evaluation [crates/burn-flex/src/ops/qtensor.rs:43-176](). These operations are implemented per backend, allowing optimization and device-specific kernels (such as CubeCL JIT kernels or pure-Rust CPU SIMD routines).

### Quantization Core Components and Code Entities
```mermaid
graph TB
    subgraph "burn_std"
        QS["QuantScheme\ncrate:burn-std/src/tensor/quantization/base.rs"]
        QB["QuantizedBytes\ncrate:burn-backend/src/quantization/mod.rs"]
        QP["QParams<S>\ncrate:burn-std/src/tensor/quantization/base.rs"]
        TD["TensorData\ncrate:burn-std/src/data/tensor/base.rs"]
    end
    
    subgraph "burn_backend"
        QTO["QTensorOps<B>\ncrate:burn-backend/src/ops/qtensor.rs"]
    end
    
    subgraph "Backend_Implementations"
        FLX_QT["FlexQTensor\ncrate:burn-flex/src/ops/qtensor.rs"]
        CUBE_QT["CubeQTensor\ncrate:burn-cubecl/src/compute/qtensor.rs"]
    end
    
    QS -- "defines" --> QB
    QS -- "defines" --> QP
    TD -- "can contain" --> QB
    QB -- "used by" --> QTO
    QP -- "used by" --> QTO
    QTO -- "implemented by" --> FLX_QT
    QTO -- "implemented by" --> CUBE_QT
```

Sources:
- [crates/burn-std/src/tensor/quantization/base.rs:3-4]()
- [crates/burn-std/src/data/tensor/base.rs:202]()
- [crates/burn-std/src/tensor/quantization/base.rs:77]()
- [crates/burn-std/src/tensor/quantization/base.rs:123-129]()
- [crates/burn-flex/src/ops/qtensor.rs:43-176]()
- [crates/burn-backend/src/quantization/mod.rs:9]()

---

## Quantization Schemes and Strategies

A `QuantScheme` defines the core behavior of quantization: the range and representation of quantized values (`QuantValue`), scale types (`ScaleDtype`), block sizes (`BlockSize`), and storage scheme (`QuantStore`) [crates/burn-std/src/tensor/quantization/base.rs:3-4](). Burn supports:

- **Per-tensor quantization**, applying a single scale to the entire tensor.
- **Per-block quantization**, where the tensor is divided into blocks (1D, 2D, or higher) each having independent scales [crates/burn-std/src/tensor/quantization/base.rs:134-138]().
- Multi-level scaling where block scales are normalized by a global per-tensor scale to maintain precision for narrow scale types [crates/burn-std/src/tensor/quantization/base.rs:123-129]().

Calibration computes the floating-point range that maps to the quantized integer domain. Burn supports methods such as `MinMax` calibration and `AbsMean` calibration for BitNet b1.58-style quantization [crates/burn-std/src/tensor/quantization/base.rs:52-60]().

For comprehensive coverage of `QuantScheme`, quantization parameter design, calibration techniques, and accuracy considerations, see the detailed child page: [Quantization Schemes and Strategies](#8.1).

Sources:
- [crates/burn-std/src/tensor/quantization/base.rs:3-4]()
- [crates/burn-std/src/tensor/quantization/base.rs:52-60]()
- [crates/burn-std/src/tensor/quantization/base.rs:123-129]()
- [crates/burn-std/src/tensor/quantization/base.rs:134-138]()

---

## Backend Quantization Implementations

Each Burn backend implements the `QTensorOps` trait, which defines operations for:

- Constructing quantized tensors from serialized data (`q_from_data`) [crates/burn-flex/src/ops/qtensor.rs:43-62]().
- Dynamically quantizing floating-point tensors at runtime (`quantize_dynamic`) [crates/burn-flex/src/ops/qtensor.rs:64-123]().
- Quantizing using precomputed quantization parameters (`quantize`) [crates/burn-flex/src/ops/qtensor.rs:125-173]().
- Dequantizing tensors back to floating-point (`dequantize`) [crates/burn-flex/src/ops/qtensor.rs:175-176]().

Backends like `burn-flex` use pure-Rust implementations that handle block scaling, scale normalization, and validity checks on scale values [crates/burn-flex/src/ops/qtensor.rs:64-173](). GPU backends (such as CubeCL-based implementations) provide JIT-compiled kernels for quantize and dequantize operations. Fusion and routing backends handle quantized tensor dispatch and kernel fusion for performance.

### Quantized Tensor Operation Dispatch Flow
```mermaid
graph TD
    subgraph "burn_std"
        TD_NEW_Q["TensorData::quantized\ncrate:burn-std/src/data/tensor/base.rs"]
        DTYPE_QFLOAT["DType::QFloat\ncrate:burn-std/src/data/tensor/base.rs"]
        QB_NEW["QuantizedBytes::new\ncrate:burn-backend/src/quantization/mod.rs"]
    end

    subgraph "burn_backend"
        QTOPS_Q_FROM_DATA["QTensorOps::q_from_data\ncrate:burn-backend/src/ops/qtensor.rs"]
        QTOPS_QUANTIZE_DYNAMIC["QTensorOps::quantize_dynamic\ncrate:burn-backend/src/ops/qtensor.rs"]
        QTOPS_QUANTIZE["QTensorOps::quantize\ncrate:burn-backend/src/ops/qtensor.rs"]
        QTOPS_DEQUANTIZE["QTensorOps::dequantize\ncrate:burn-backend/src/ops/qtensor.rs"]
    end

    subgraph "burn_flex"
        FLEX_Q_FROM_DATA["Flex::q_from_data\ncrate:burn-flex/src/ops/qtensor.rs"]
        FLEX_QUANTIZE_DYNAMIC["Flex::quantize_dynamic\ncrate:burn-flex/src/ops/qtensor.rs"]
        FLEX_QUANTIZE["Flex::quantize\ncrate:burn-flex/src/ops/qtensor.rs"]
        FLEX_DEQUANTIZE["Flex::dequantize\ncrate:burn-flex/src/ops/qtensor.rs"]
        FLEX_QTENSOR_NEW["FlexQTensor::new\ncrate:burn-flex/src/ops/qtensor.rs"]
        QUANT_CODES_ENCODE["QuantCodes::encode_all\ncrate:burn-flex/src/quant_codes.rs"]
        QUANT_CODES_DECODE["QuantCodes::decode_all\ncrate:burn-flex/src/quant_codes.rs"]
    end

    TD_NEW_Q --> QB_NEW
    QB_NEW --> DTYPE_QFLOAT
    DTYPE_QFLOAT --> QTOPS_Q_FROM_DATA
    QTOPS_Q_FROM_DATA --> FLEX_Q_FROM_DATA
    QTOPS_QUANTIZE_DYNAMIC --> FLEX_QUANTIZE_DYNAMIC
    QTOPS_QUANTIZE --> FLEX_QUANTIZE
    QTOPS_DEQUANTIZE --> FLEX_DEQUANTIZE

    FLEX_QUANTIZE_DYNAMIC -- "uses" --> QUANT_CODES_ENCODE
    FLEX_QUANTIZE -- "uses" --> QUANT_CODES_ENCODE
    FLEX_DEQUANTIZE -- "uses" --> QUANT_CODES_DECODE

    FLEX_Q_FROM_DATA --> FLEX_QTENSOR_NEW
    FLEX_QUANTIZE_DYNAMIC --> FLEX_QTENSOR_NEW
    FLEX_QUANTIZE --> FLEX_QTENSOR_NEW
```

These bindings ensure that quantized tensor creation and transformation are handled efficiently per device backend. For detailed backend implementations of these operations, including CubeCL kernel design, flex optimizations, and router handling, see the child page: [Backend Quantization Implementations](#8.2).

Sources:
- [crates/burn-flex/src/ops/qtensor.rs:64-173]()
- [crates/burn-flex/src/ops/qtensor.rs:43-62]()
- [crates/burn-flex/src/ops/qtensor.rs:64-123]()
- [crates/burn-flex/src/ops/qtensor.rs:125-173]()
- [crates/burn-flex/src/ops/qtensor.rs:175-176]()
- [crates/burn-std/src/data/tensor/base.rs:192-209]()
- [crates/burn-std/src/tensor/quantization/base.rs:3-4]()
- [crates/burn-flex/src/quant_codes.rs:10-17]()
- [crates/burn-backend/src/quantization/mod.rs:9]()

---

This page provides the structural context and conceptual mappings of Burn's quantization infrastructure. For in-depth learning and development, users should consult the linked child pages specializing in scheme design and backend implementation details.

---

# Page: Quantization Schemes and Strategies

# Quantization Schemes and Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burn-book/src/performance/quantization.md](burn-book/src/performance/quantization.md)
- [crates/burn-backend-tests/tests/tensor/float/quantization/accuracy.rs](crates/burn-backend-tests/tests/tensor/float/quantization/accuracy.rs)
- [crates/burn-backend-tests/tests/tensor/float/quantization/mod.rs](crates/burn-backend-tests/tests/tensor/float/quantization/mod.rs)
- [crates/burn-backend-tests/tests/tensor/float/stats/display.rs](crates/burn-backend-tests/tests/tensor/float/stats/display.rs)
- [crates/burn-backend/src/quantization/mod.rs](crates/burn-backend/src/quantization/mod.rs)
- [crates/burn-core/src/module/lora.rs](crates/burn-core/src/module/lora.rs)
- [crates/burn-core/src/module/param/flag.rs](crates/burn-core/src/module/param/flag.rs)
- [crates/burn-core/src/module/param/group.rs](crates/burn-core/src/module/param/group.rs)
- [crates/burn-core/src/module/param/lora.rs](crates/burn-core/src/module/param/lora.rs)
- [crates/burn-core/src/module/param/mod.rs](crates/burn-core/src/module/param/mod.rs)
- [crates/burn-core/src/module/param/reparameterization.rs](crates/burn-core/src/module/param/reparameterization.rs)
- [crates/burn-core/src/module/param/reparameterization_dyn.rs](crates/burn-core/src/module/param/reparameterization_dyn.rs)
- [crates/burn-core/src/module/quantize.rs](crates/burn-core/src/module/quantize.rs)
- [crates/burn-core/tests/reparameterization.rs](crates/burn-core/tests/reparameterization.rs)
- [crates/burn-flex/src/ops/qtensor.rs](crates/burn-flex/src/ops/qtensor.rs)
- [crates/burn-flex/src/quant_codes.rs](crates/burn-flex/src/quant_codes.rs)
- [crates/burn-pack/src/tensor.rs](crates/burn-pack/src/tensor.rs)
- [crates/burn-std/src/data/tensor/base.rs](crates/burn-std/src/data/tensor/base.rs)
- [crates/burn-std/src/data/tensor/conversion.rs](crates/burn-std/src/data/tensor/conversion.rs)
- [crates/burn-std/src/tensor/quantization/base.rs](crates/burn-std/src/tensor/quantization/base.rs)
- [crates/burn-std/src/tensor/quantization/mod.rs](crates/burn-std/src/tensor/quantization/mod.rs)
- [crates/burn-std/src/tensor/quantization/packing.rs](crates/burn-std/src/tensor/quantization/packing.rs)
- [crates/burn-store/src/bridge.rs](crates/burn-store/src/bridge.rs)
- [examples/text-classification/src/finetune.rs](examples/text-classification/src/finetune.rs)

</details>



## Purpose and Scope

This page documents the quantization infrastructure in the Burn deep learning framework. It covers the core design and implementation of:

- Quantization configuration (`QuantConfig`), schemes (`QuantScheme`), and parameter representations (`QParams`).
- Quantization data types (`QuantValue`), storage formats (`QuantStore`), scale precisions (`ScaleDtype`), and packing layouts (`ValueLayout`, `PackedWordLayout`, `PackedOrder`).
- Post-training quantization (PTQ) strategies, including per-tensor and per-block granularity, static vs. dynamic quantization, and calibration methods (`Calibration::MinMax`, `Calibration::AbsMean`).
- Intermediate representation (IR) handling of quantized dtypes (`DType::QFloat`) and shape/dimension transformations via builder functions in `burn-ir`.
- Backend-agnostic and backend-specific execution flows (e.g., `QTensorOps<Flex>` implementation in `burn-flex`) and quantization accuracy considerations.
- Module quantization via `Quantizer` and its integration with `Module::quantize_weights`.
- Quantized tensor data representation (`TensorData::quantized`) and its serialization.

This page is a LEAF and fully self-contained, drawing explicitly from quantization-related modules in `crates/burn-backend/src/quantization/mod.rs` [crates/burn-backend/src/quantization/mod.rs:1-10](), `crates/burn-flex/src/ops/qtensor.rs` [crates/burn-flex/src/ops/qtensor.rs:42-172](), `crates/burn-std/src/tensor/quantization/packing.rs` [crates/burn-std/src/tensor/quantization/packing.rs:1-45](), `crates/burn-std/src/tensor/quantization/base.rs` [crates/burn-std/src/tensor/quantization/base.rs:21-60](), `crates/burn-core/src/module/quantize.rs` [crates/burn-core/src/module/quantize.rs:1-22](), and `crates/burn-std/src/data/tensor/base.rs` [crates/burn-std/src/data/tensor/base.rs:191-209]().

Sources:  
`crates/burn-backend/src/quantization/mod.rs:1-10`(),  
`crates/burn-flex/src/ops/qtensor.rs:42-172`(),  
`crates/burn-std/src/tensor/quantization/packing.rs:1-45`(),  
`crates/burn-std/src/tensor/quantization/base.rs:21-60`(),
`crates/burn-core/src/module/quantize.rs:1-22`(),
`crates/burn-std/src/data/tensor/base.rs:191-209`()

---

## 1. Quantization Scheme and Core Types (`QuantScheme` and `QuantConfig`)

### Overview

Quantization schemes specify how floating-point tensor data are mapped to compact lower-precision representations. Burn’s quantization system is defined by:

- `QuantConfig`: Device-level configuration of quantization behavior (`QuantConfig`), including `scheme` and `propagation` policies (`QuantPropagation`) [crates/burn-std/src/tensor/quantization/base.rs:21-35]().
- `QuantScheme`: Specifies bitwidth, storage format (`QuantStore`), scale data types (`ScaleDtype`), quantization mode (`QuantMode`), and block sizing (`BlockSize`) [crates/burn-backend/src/quantization/mod.rs:7-10]().
- `QuantValue`: Target numeric format and bitwidth, categorized into full-range/symmetric integer types (`Q8S`, `Q4S`, `Q2S`, `Q8F`, `Q4F`, `Q2F`) and floating-point types (`E5M2`, `E4M3`, `E2M1`) [crates/burn-std/src/tensor/quantization/base.rs:3-4]().
- `BlockLayout`: Computes how tensor dimensions are tiled into blocks for scale granularity [crates/burn-std/src/tensor/quantization/base.rs:144-160]().

### Key Types and Relationships

| Concept | Code Entity | Description |
| :--- | :--- | :--- |
| Quantization Config | `QuantConfig` | Device-level settings wrapping `QuantScheme` and `QuantPropagation` [crates/burn-std/src/tensor/quantization/base.rs:21-35](). |
| Quantization Scheme | `QuantScheme` | Specifies block sizing, quantized value format, scale dtypes, storage, and mode [crates/burn-backend/src/quantization/mod.rs:7-10](). |
| Quantization Value | `QuantValue` | Numeric format and bitwidth (e.g., `Q8S`, `Q4S`, `E4M3`) [crates/burn-std/src/tensor/quantization/base.rs:3-4](). |
| Quantization Storage | `QuantStore` | Byte layout in memory (`Native`, `PackedU32`, `PackedNative`) [crates/burn-std/src/tensor/quantization/base.rs:3-4](). |
| Scale Data Type | `ScaleDtype` | Floating-point precision for scale factors (`F32`, `F16`, `UE4M3`) [crates/burn-backend/src/quantization/mod.rs:7-10](). |
| Block Layout | `BlockLayout` | Tiling structure for block-wise scaling over tensor shapes [crates/burn-std/src/tensor/quantization/base.rs:144-160](). |

### Two-Level Quantization Scheme

Burn supports hierarchical "two-level" quantization schemes where narrow block scales (such as 8-bit `UE4M3`) are normalized by a per-tensor global scale stored in `F32` [crates/burn-std/src/tensor/quantization/base.rs:127-129](). This prevents underflow and precision loss common in low-bit scaling without forcing all scales to full `F32` precision.

Sources:  
`crates/burn-backend/src/quantization/mod.rs:7-10`(),  
`crates/burn-std/src/tensor/quantization/base.rs:21-160`()

### Diagram: QuantScheme and Configuration Entities

```mermaid
graph TD
    QC["QuantConfig (crates/burn-std/src/tensor/quantization/base.rs)"] --> QS["QuantScheme (cubecl_common::quant::scheme)"]
    QC --> QP["QuantPropagation (crates/burn-std/src/tensor/quantization/base.rs)"]
    QS --> QV["QuantValue (cubecl_common::quant::scheme)"]
    QS --> QSStore["QuantStore (cubecl_common::quant::scheme)"]
    QS --> BS["BlockSize (cubecl_common::quant::scheme)"]
    QS --> SD["ScaleDtype (cubecl_common::quant::scheme)"]
    BS --> BL["BlockLayout (crates/burn-std/src/tensor/quantization/base.rs)"]
    QSStore --> VL["ValueLayout (crates/burn-std/src/tensor/quantization/packing.rs)"]
```

*Figure 1: Quantization configuration and scheme entities mapped to code structures.*

Sources:  
`crates/burn-backend/src/quantization/mod.rs:7-10`(),  
`crates/burn-std/src/tensor/quantization/base.rs:21-35`(),  
`crates/burn-std/src/tensor/quantization/packing.rs:20-30`()

---

## 2. Storage, Packing, and Layouts (`ValueLayout`, `PackedWordLayout`, `PackedOrder`)

### Overview

When tensors are quantized to low bitwidths (e.g., 4-bit or 2-bit), memory footprint is minimized by packing multiple narrow elements into larger words (`u32` or native bytes). Burn handles this via packing utilities in `burn-std` [crates/burn-std/src/tensor/quantization/packing.rs:1-30]().

### Key Packing Structures

- `ValueLayout`: Determines whether a quantization scheme uses `Bytes` (`QuantStore::Native`) or packed words (`QuantStore::PackedU32` / `QuantStore::PackedNative`) along a specific `packed_dim` [crates/burn-std/src/tensor/quantization/packing.rs:8-30]().
- `PackedWordLayout`: Defines how values sit side-by-side in a little-endian word (e.g., value `k` at bit `k * bits`), providing methods like `code()` for sign-extending narrow integers or interpreting float codes [crates/burn-std/src/tensor/quantization/packing.rs:50-79]().
- `PackedOrder`: Manages tensor dimensions and axis swapping for storage layouts where packed values and block scales are stored with an outer packed dimension swapped innermost [crates/burn-std/src/tensor/quantization/packing.rs:83-103](). It provides `pack()`, `to_stored()`, and `to_row_major()` transformations [crates/burn-std/src/tensor/quantization/packing.rs:136-190]().

Sources:  
`crates/burn-std/src/tensor/quantization/packing.rs:8-190`()

### Diagram: Packing Layout Architecture

```mermaid
graph TD
    Scheme["QuantScheme"] --> Store["QuantStore"]
    Store --> VL["ValueLayout (crates/burn-std/src/tensor/quantization/packing.rs)"]
    VL -->|Packed| PWL["PackedWordLayout (crates/burn-std/src/tensor/quantization/packing.rs)"]
    VL -->|Packed| PO["PackedOrder (crates/burn-std/src/tensor/quantization/packing.rs)"]
    PWL --> CodeExt["code() / Bit Extraction & Sign Extension"]
    PO --> Stored["pack() / Row-Major to Stored Buffer Layout"]
```

*Figure 2: Data flow for tensor packing, word layout, and reordering.*

Sources:  
`crates/burn-std/src/tensor/quantization/packing.rs:8-190`()

---

## 3. Post-Training Quantization Strategies & Execution Flow

### Granularity and Calibration

Burn supports Post-Training Quantization (PTQ) with per-tensor and per-block granularity:
- **Per-Tensor**: A single scale factor for the entire tensor.
- **Per-Block**: Tensor divided into rectangular blocks (`BlockSize`), each with its own scale factor.

Calibration computes the range mapping for floating-point tensors prior to quantization:
- `Calibration::MinMax`: Computes range mapping based on running min and max values [crates/burn-std/src/tensor/quantization/base.rs:52-53]().
- `Calibration::AbsMean`: Absolute-mean calibration for BitNet b1.58-style `{-1, 0, +1}` weight quantization (`[-γ, +γ]` where `γ = mean(|W|)`) [crates/burn-std/src/tensor/quantization/base.rs:55-60]().

### Dynamic Quantization Example: Flex Backend Implementation

The Flex CPU backend implements `QTensorOps<Flex>`, providing `q_from_data`, `quantize`, `quantize_dynamic`, and `dequantize` [crates/burn-flex/src/ops/qtensor.rs:42-176](). `quantize_dynamic` extracts contiguous float storage as `f32`, calculates block maximums or tensor ranges, validates scales via `validated_scale()`, and encodes values using `QuantCodes::encode_all()` [crates/burn-flex/src/ops/qtensor.rs:64-123]().

#### Data Flow in Dynamic Quantization

```mermaid
graph TD
    InputFloat["FloatTensor<Flex> input tensor"] --> ToContig["to_contiguous() (crates/burn-flex/src/ops/qtensor.rs)"]
    ToContig --> ExtractF32["float_storage_as_f32() (crates/burn-flex/src/ops/qtensor.rs)"]
    ExtractF32 --> CheckBlock{"scheme.block_size()?"}
    CheckBlock -->|Some(block)| ComputeBlockMax["block_max_abs() (crates/burn-flex/src/ops/qtensor.rs)"]
    ComputeBlockMax --> NormalizeScales["validated_scale() (crates/burn-flex/src/ops/qtensor.rs) for scales"]
    CheckBlock -->|None| ComputeTensorMax["block_max_abs_scale() (crates/burn-flex/src/ops/qtensor.rs)"]
    ComputeTensorMax --> NormalizeScales
    NormalizeScales --> QuantizeLoop["QuantValue::encode_all() (cubecl_common::quant::scheme)"]
    QuantizeLoop --> BuildBytes["Bytes::from_elems() (crates/burn-std/src/bytes.rs)"]
    BuildBytes --> FlexQT["FlexQTensor::new() (crates/burn-flex/src/ops/qtensor.rs)"]
```

*Figure 3: Dynamic quantization execution flow in `burn-flex` (`FlexQTensor`).*

Sources:  
`crates/burn-flex/src/ops/qtensor.rs:42-123`(),  
`crates/burn-flex/src/quant_codes.rs:10-43`()

---

## 4. Module Quantization

Burn provides a `Quantizer` struct [crates/burn-core/src/module/quantize.rs:14-22]() to apply quantization to module parameters. This allows for post-training quantization of entire neural network modules.

### `Quantizer` Structure and Usage

The `Quantizer` struct holds:
- `calibration`: The method used to compute quantization ranges (`Calibration::MinMax` or `Calibration::AbsMean`) [crates/burn-core/src/module/quantize.rs:17]().
- `scheme`: The `QuantScheme` to apply [crates/burn-core/src/module/quantize.rs:19]().
- `group`: An optional `ParamGroup` to specify which parameters should be quantized. If not set, all float parameters are quantized [crates/burn-core/src/module/quantize.rs:21]().

Modules can be quantized using `Module::quantize_weights` or `Module::quantize_weights_group` [crates/burn-core/src/module/mod.rs](). The `Quantizer` acts as a `ModuleMapper` [crates/burn-core/src/module/quantize.rs:57-70](), traversing the module's parameters and applying quantization to those that match the specified `ParamGroup`.

The `map_float_at_path` method [crates/burn-core/src/module/quantize.rs:40-54]() is responsible for:
1. Checking if the parameter's path matches the `ParamGroup`.
2. Computing the quantization range using `compute_range` based on the `scheme` and `calibration` [crates/burn-core/src/module/quantize.rs:47]().
3. Computing quantization parameters (`qparams`) using `compute_q_params` [crates/burn-core/src/module/quantize.rs:48]().
4. Calling `tensor.quantize(&self.scheme, qparams)` to quantize the tensor [crates/burn-core/src/module/quantize.rs:49]().

### Diagram: Module Quantization Flow

```mermaid
graph TD
    Module["Module (e.g., SimpleLinear)"] --> QuantizeCall["module.quantize_weights(&mut quantizer)"]
    QuantizeCall --> QuantizerMapper["Quantizer as ModuleMapper (crates/burn-core/src/module/quantize.rs)"]
    QuantizerMapper --> TraverseParams["Iterate over Module Parameters"]
    TraverseParams --> ParamCheck{"Param in QuantGroup?"}
    ParamCheck -->|Yes| MapFloat["Quantizer::map_float_at_path (crates/burn-core/src/module/quantize.rs)"]
    MapFloat --> ComputeRange["compute_range(scheme, tensor, calibration)"]
    MapFloat --> ComputeQParams["compute_q_params(scheme, range)"]
    MapFloat --> TensorQuantize["tensor.quantize(scheme, qparams)"]
    TensorQuantize --> QuantizedParam["Param<QTensor>"]
    ParamCheck -->|No| OriginalParam["Param<Tensor>"]
    QuantizedParam --> QuantizedModule["Quantized Module"]
    OriginalParam --> QuantizedModule
```

*Figure 4: Flow of module quantization using `Quantizer`.*

Sources:  
`crates/burn-core/src/module/quantize.rs:14-70`(),
`crates/burn-core/src/module/mod.rs`(),
`crates/burn-std/src/tensor/quantization/base.rs:52-60`()

---

## 5. Quantized Tensor Data Representation

Quantized tensor data is represented by `TensorData` with a `DType::QFloat(scheme)` [crates/burn-std/src/data/tensor/base.rs:207-208](). The `TensorData::quantized` constructor [crates/burn-std/src/data/tensor/base.rs:191-209]() creates a `TensorData` instance specifically for quantized values.

This constructor takes:
- `value`: A `Vec<E>` of the quantized integer values (e.g., `i8`).
- `shape`: The shape of the tensor.
- `scheme`: The `QuantScheme` used for quantization.
- `qparams`: A slice of `f32` representing block-wise quantization parameters.
- `global`: An optional `f32` for a global per-tensor scale.

These parameters are encapsulated within a `QuantizedBytes` struct [crates/burn-std/src/data/tensor/base.rs:202](), which then stores the raw bytes and the `QuantScheme`. The `dtype` of the resulting `TensorData` is set to `DType::QFloat(q_bytes.scheme)` [crates/burn-std/src/data/tensor/base.rs:208]().

When saving or loading models, the `burn-store` crate handles the serialization and deserialization of `TensorData`. The `data_len` function in `burn-store` [crates/burn-store/src/bridge.rs:32-36]() correctly calculates the byte length for `DType::QFloat` by calling `quantized_data_len(&scheme, shape)`. This ensures that the serialized size accounts for both the packed quantized values and their associated scales.

Sources:  
`crates/burn-std/src/data/tensor/base.rs:191-209`(),
`crates/burn-store/src/bridge.rs:32-36`(),
`crates/burn-backend/src/quantization/mod.rs:1-10`()

---

## 6. Intermediate Representation (IR) Quantization Support

### Overview

When operations involve quantized tensors, the Burn IR system (`burn-ir`) propagates and tracks quantized data types (`DType::QFloat(scheme)`) [crates/burn-std/src/data/tensor/base.rs:207-208](). Operations that alter shape or dimensions must update the embedded quantization scheme accordingly so that packing dimensions and block layouts remain valid.

### Key IR Helper Functions

- `permute_quantized_dtype`: Updates the dimensions of a `QuantScheme` when permuting tensor axes via `scheme.permute_dims(axes)` [crates/burn-std/src/tensor/quantization/base.rs:700-702]().
- `swap_dims_quantized_dtype`: Adjusts dimension mapping in the quantization scheme during transpose/swap operations [crates/burn-std/src/tensor/quantization/base.rs:704-706]().
- `reshape_quantized_dtype`: Reshapes the packing dimension of the quantization scheme when a tensor is reshaped [crates/burn-std/src/tensor/quantization/base.rs:708-710]().

Sources:  
`crates/burn-std/src/tensor/quantization/base.rs:700-710`()

### Diagram: IR Quantized DType Propagation

```mermaid
graph TD
    InputTensor["TensorIr with DType::QFloat(scheme)"] --> OpCheck{"Shape Operation (Reshape/Permute/Swap)"}
    OpCheck -->|Reshape| ReshapeFn["QuantScheme::reshape_dims (crates/burn-std/src/tensor/quantization/base.rs)"]
    OpCheck -->|Permute| PermuteFn["QuantScheme::permute_dims (crates/burn-std/src/tensor/quantization/base.rs)"]
    OpCheck -->|Swap Dims| SwapFn["QuantScheme::swap_dims (crates/burn-std/src/tensor/quantization/base.rs)"]
    ReshapeFn --> UpdatedIR["Updated TensorIr with modified QuantScheme"]
    PermuteFn --> UpdatedIR
    SwapFn --> UpdatedIR
```

*Figure 5: Quantized dtype transformations inside `burn-ir` builder operations.*

Sources:  
`crates/burn-std/src/tensor/quantization/base.rs:700-710`()

---

## 7. Accuracy Considerations and Quantization Error

To evaluate whether a quantization scheme offers a favorable trade-off between memory footprint and numerical accuracy, the test suite (`burn-backend-tests`) measures dequantization error against bits per element (`bits_per_element`) and relative Frobenius error (`relative_error`) [crates/burn-backend-tests/tests/tensor/float/quantization/ops/quantize.rs:135-138]().

Key factors affecting accuracy include:
- **Scale Dtype Precision**: Using narrower scale dtypes (such as 8-bit `UE4M3`) without a normalizing per-tensor scale can lead to scale underflow and severe degradation in weight precision [crates/burn-std/src/tensor/quantization/base.rs:112-117]().
- **Rounding Modes**: Rounding half to even (`round_half_even`) matches hardware quantization behavior and prevents bias accumulation compared to round-away-from-zero [crates/burn-flex/src/quant_codes.rs:69-76]().

Sources:  
`crates/burn-backend-tests/tests/tensor/float/quantization/ops/quantize.rs:135-138`(),  
`crates/burn-flex/src/quant_codes.rs:69-76`(),  
`crates/burn-std/src/tensor/quantization/base.rs:112-117`()

---

## Summary Table: Quantization Scheme, Packing, and Backend Ops

| Aspect | Description | Code Entities / Methods |
| --- | --- | --- |
| QuantScheme | Defines quantized value format, scale dtype, and block size | `QuantScheme`, `QuantValue`, `ScaleDtype` ([crates/burn-backend/src/quantization/mod.rs]()) |
| Packing & Layout | Layout strategy for native vs packed bit storage | `ValueLayout`, `PackedWordLayout`, `PackedOrder` ([crates/burn-std/src/tensor/quantization/packing.rs]()) |
| Dynamic Quantization | On-the-fly activation/tensor quantization on backend | `QTensorOps::quantize_dynamic()` ([crates/burn-flex/src/ops/qtensor.rs:64-123]()) |
| Module Quantization | Applying quantization to module parameters | `Quantizer`, `Module::quantize_weights` ([crates/burn-core/src/module/quantize.rs]()) |
| Quantized TensorData | Representation of quantized tensor data | `TensorData::quantized`, `DType::QFloat` ([crates/burn-std/src/data/tensor/base.rs:191-209]()) |
| IR DType Propagation | Adjusting quantization schemes during reshape and permute | `QuantScheme::reshape_dims`, `QuantScheme::permute_dims` ([crates/burn-std/src/tensor/quantization/base.rs:700-710]()) |

Sources:  
`crates/burn-backend/src/quantization/mod.rs:1-10`(),  
`crates/burn-flex/src/ops/qtensor.rs:42-172`(),  
`crates/burn-std/src/tensor/quantization/base.rs:700-710`(),  
`crates/burn-std/src/tensor/quantization/packing.rs:1-190`(),
`crates/burn-core/src/module/quantize.rs:1-70`(),
`crates/burn-std/src/data/tensor/base.rs:191-209`()

---

# Page: Backend Quantization Implementations

# Backend Quantization Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/burn-backend-tests/tests/cubecl/quantization/quantize_dequantize.rs](crates/burn-backend-tests/tests/cubecl/quantization/quantize_dequantize.rs)
- [crates/burn-backend-tests/tests/cubecl/quantization/reshape.rs](crates/burn-backend-tests/tests/cubecl/quantization/reshape.rs)
- [crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/all.rs](crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/all.rs)
- [crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/any.rs](crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/any.rs)
- [crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/arg.rs](crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/arg.rs)
- [crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/map_comparison.rs](crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/map_comparison.rs)
- [crates/burn-backend-tests/tests/tensor/float/quantization/ops/quantize.rs](crates/burn-backend-tests/tests/tensor/float/quantization/ops/quantize.rs)
- [crates/burn-cubecl-fusion/src/base.rs](crates/burn-cubecl-fusion/src/base.rs)
- [crates/burn-cubecl-fusion/src/engine/launch/input.rs](crates/burn-cubecl-fusion/src/engine/launch/input.rs)
- [crates/burn-cubecl-fusion/src/engine/launch/output.rs](crates/burn-cubecl-fusion/src/engine/launch/output.rs)
- [crates/burn-cubecl-fusion/src/engine/launch/runner.rs](crates/burn-cubecl-fusion/src/engine/launch/runner.rs)
- [crates/burn-cubecl-fusion/src/engine/launch/vectorization/base.rs](crates/burn-cubecl-fusion/src/engine/launch/vectorization/base.rs)
- [crates/burn-cubecl/src/kernel/contiguous.rs](crates/burn-cubecl/src/kernel/contiguous.rs)
- [crates/burn-cubecl/src/kernel/quantization/dequantize.rs](crates/burn-cubecl/src/kernel/quantization/dequantize.rs)
- [crates/burn-cubecl/src/kernel/quantization/quantize.rs](crates/burn-cubecl/src/kernel/quantization/quantize.rs)
- [crates/burn-cubecl/src/ops/base.rs](crates/burn-cubecl/src/ops/base.rs)
- [crates/burn-cubecl/src/ops/qtensor.rs](crates/burn-cubecl/src/ops/qtensor.rs)
- [crates/burn-cubecl/src/tensor/base.rs](crates/burn-cubecl/src/tensor/base.rs)
- [crates/burn-cubecl/src/tensor/quantization.rs](crates/burn-cubecl/src/tensor/quantization.rs)

</details>



This page details the implementation of quantized tensor operations (`QTensorOps`) across Burn's supported backends. It covers GPU acceleration via CubeCL (`burn-cubecl` and `burn-cubecl-fusion`), CPU quantization using the pure-Rust `burn-flex` backend, fusion and router qtensor handling, and quantization test coverage ensuring correctness of quantization flows.

---

## 1. CubeCL Quantization and Dequantization Kernels (`burn-cubecl`)

The CubeCL backend implements quantization primitives targeting GPU compute through specialized `CubeTensor` structures representing quantized tensors. These hold device buffers for packed quantized values, block scales, and optional global scale factors wrapped in a `QParams` struct [crates/burn-cubecl/src/tensor/base.rs:19-33]().

### Quantized Tensor Representation

`CubeTensor` is the primary tensor type, augmented with an optional `qparams: Option<QParams>` field to represent quantization metadata such as per-block scales and global scale tensors [crates/burn-cubecl/src/tensor/base.rs:31-32](). The implementation relies on fine control of memory layouts using `cubecl::server::MemoryLayoutDescriptor` and strategies for packing sub-byte values (`PackedU32`, `PackedNative`) [crates/burn-cubecl/src/ops/qtensor.rs:31-135]().

When creating quantized tensors from raw data, the `new_quantized()` function partitions the underlying device buffer into separate tensors for quantized values, scales (per-block), and optional global scale [crates/burn-cubecl/src/ops/qtensor.rs:84-179](). It carefully adjusts shape dimensions and element sizes according to the quantization scheme's packing strategy (e.g., dividing the last dimension size by `num_quants` for packed data) [crates/burn-cubecl/src/ops/qtensor.rs:107-134](). Furthermore, `CubeTensor::quantized_handles()` extracts the individual underlying handles for values and parameters for kernel consumption [crates/burn-cubecl/src/tensor/quantization.rs:42-110]().

### Quantize and Dequantize Kernel Launch

Quantization leverages CubeCL kernels exposed via the `cubek` crate. The dequantize kernel is invoked through a launch function that binds tensor buffers and parameters, generating high-precision output aligned with the scheme [crates/burn-cubecl/src/kernel/quantization/dequantize.rs:12-69]():

- `cubek::quantization::quantize::launch_ref` for quantization [crates/burn-cubecl/src/kernel/quantization/quantize.rs:36]()
- `cubek::quantization::dequantize::launch_ref` for dequantization [crates/burn-cubecl/src/kernel/quantization/dequantize.rs:61-69]()

Before launching dequantization on packed layouts with block scales along specific dimensions, the implementation calls `swap_dims` or permutes axes for correct interpretation [crates/burn-cubecl/src/ops/qtensor.rs:21-45]().

```mermaid
graph TD
    "CubeTensor[crates/burn-cubecl/src/tensor/base.rs:19-33]" -->|"holds optional"| "QParams[crates/burn-cubecl/src/tensor/base.rs:31-32]"
    "CubeTensor" -->|"created by"| "new_quantized[crates/burn-cubecl/src/ops/qtensor.rs:84-101]"
    "new_quantized" -->|"uses"| "MemoryLayoutDescriptor[crates/burn-cubecl/src/ops/qtensor.rs:145-147]"
    "new_quantized" -->|"calls"| "client_create[crates/burn-cubecl/src/ops/qtensor.rs:168-177]"
    "quantize_kernel[crates/burn-cubecl/src/kernel/quantization/quantize.rs:36]" -->|"runs on"| "CubeTensor"
    "dequantize_kernel[crates/burn-cubecl/src/kernel/quantization/dequantize.rs:61-69]" -->|"runs on"| "CubeTensor"
```
*Bridge from concepts of CubeCL quantized tensors to code entities managing their lifecycle and kernel launches.*

Sources:  
`crates/burn-cubecl/src/tensor/base.rs:19-33`  
`crates/burn-cubecl/src/ops/qtensor.rs:31-179`  
`crates/burn-cubecl/src/kernel/quantization/dequantize.rs:12-69`  
`crates/burn-cubecl/src/kernel/quantization/quantize.rs:59-67`  
`crates/burn-cubecl/src/tensor/quantization.rs:42-110`  

---

## 2. Flex CPU Backend Quantization (`burn-flex`)

The `burn-flex` backend serves as Burn's modern, pure-Rust CPU backend, replacing legacy implementations with type-erased byte storage and runtime `DType` dispatch [crates/burn-flex/src/tensor.rs:10-22]().

### FlexQTensor Implementation

Quantized tensors under `burn-flex` are handled via `FlexQTensor`, which encapsulates quantized data storage, layout metadata, and dynamic quantization parameters [crates/burn-flex/src/backend.rs:113-120](). Key architectural properties include:
- **Direct Dequantization**: Rather than reparsing raw byte structures on every call, dequantization directly multiplies scales and quantized code vectors, achieving significant performance benefits.
- **Zero-Copy Layouts**: Operations like permute, slice, and expand on quantized tensors avoid duplicating memory by working directly over the layout abstraction.
- **Arc-based COW**: Shared references rely on `Arc<Bytes>` with copy-on-write semantics for thread-safe mutation and zero-copy slicing [crates/burn-flex/src/tensor.rs:10-18]().

Sources:  
`crates/burn-flex/src/tensor.rs:10-22`  
`crates/burn-flex/src/backend.rs:113-120`  

---

## 3. Fusion and Router Qtensor Handling

### Fusion Backend

Fusion backends (`burn-cubecl-fusion` and `burn-fusion`) process quantized tensors via a hybrid of IR lowering and kernel fusion stages [crates/burn-fusion/src/ops/qtensor.rs:25-123]().

- They map quantization nodes from the IR graph to concrete intermediate representations (`QuantizeOpIr`, `DequantizeOpIr`), managing quantize/dequantize staging nodes through container abstractions [crates/burn-fusion/src/ops/qtensor.rs:36-123]().
- Fused kernels and operations consume these representations leveraging stream queues and dependency tracking.
- The `CubeFusionHandle` structure, used within `burn-cubecl-fusion`, can carry `qparams` for quantized tensors, allowing fusion to be aware of and potentially optimize operations on quantized data [crates/burn-cubecl-fusion/src/base.rs:43-44](). It also provides methods to construct separate tensor arguments for scales from the base tensor handle [crates/burn-cubecl-fusion/src/base.rs:172-186]().
- When processing inputs, `InputPlanner` in `burn-cubecl-fusion` handles `RegisterTensor::QuantValues` and `RegisterTensor::QuantParams` by extracting the `CubeFusionHandle` for the values and scales, respectively, and adding them to the launch plan [crates/burn-cubecl-fusion/src/engine/launch/input.rs:63-94]().
- Similarly, `OutputPlanner` in `burn-cubecl-fusion` filters out `RegisterTensor::QuantValues` and `RegisterTensor::QuantParams` when sorting outputs, indicating that these are handled as part of the quantized tensor's overall structure rather than as independent outputs [crates/burn-cubecl-fusion/src/engine/launch/output.rs:63-67]().

This enables quantization-aware kernel fusion and optimizations on both CubeCL GPU and Flex CPU backends.

### Router Backend

The router backend (`burn-router`) multiplexes execution across multiple underlying backends based on device assignment. For quantization operations (`QTensorOps`), it inspects the target device and routes tensor primitives and scale parameters to the appropriate backend executor.

The `BackendRouter` implements the `BackendIr` trait, allowing it to handle `quantized_tensor` and `quantized_tensor_handle` conversions, effectively passing through the `RouterTensor` which encapsulates the backend-specific handle [crates/burn-router/src/fusion.rs:60-64](). The `RouterFusionRuntime` uses `RouterTensor` as its `FusionHandle`, which is a lightweight reference to a backend-resident tensor [crates/burn-router/src/fusion.rs:113-113]().

```mermaid
graph TD
    "QTensorOps" --> "burn_router"
    "burn_router" --> "HandleContainer"
    "HandleContainer" --> "FusionIR"
    "FusionIR" --> "CubeBackend"
    "FusionIR" --> "CubeFusionHandle[crates/burn-cubecl-fusion/src/base.rs:27-44]"
    "burn_router" --> "RouterTensor[crates/burn-router/src/fusion.rs:113-113]"
    "FusionIR" --> "InputPlanner[crates/burn-cubecl-fusion/src/engine/launch/input.rs:13-16]"
    "FusionIR" --> "OutputPlanner[crates/burn-cubecl-fusion/src/engine/launch/output.rs:32-38]"
    "InputPlanner" --> "CubeFusionHandle[crates/burn-cubecl-fusion/src/base.rs:27-44]"
    "OutputPlanner" --> "CubeFusionHandle[crates/burn-cubecl-fusion/src/base.rs:27-44]"
```
*Bridge showing router dispatch and fusion lowering of quantized tensor operations.*

Sources:  
`crates/burn-fusion/src/ops/qtensor.rs:25-197`  
`crates/burn-cubecl-fusion/src/base.rs:43-44`  
`crates/burn-cubecl-fusion/src/base.rs:172-186`  
`crates/burn-cubecl-fusion/src/engine/launch/input.rs:63-94`  
`crates/burn-cubecl-fusion/src/engine/launch/output.rs:63-67`  
`crates/burn-router/src/fusion.rs:60-64`  
`crates/burn-router/src/fusion.rs:113-113`  

---

## 4. Quantization Test Coverage and Verification (`burn-backend-tests`)

The correctness and robustness of quantization implementations across backends are validated by the shared `burn-backend-tests` suite [crates/burn-backend-tests/tests/tensor/float/quantization/ops/quantize.rs:25-206]().

Key test coverage areas include:
- **Round-trip quantization**: quantizing a floating-point tensor and subsequently dequantizing it should yield values matching within specified tolerances (e.g., `Tolerance::rel_abs(1e-1, 1e-2)`) [crates/burn-backend-tests/tests/tensor/float/quantization/ops/quantize.rs:25-68]().
- **Per-block vs Per-tensor quantization**: validating symmetric per-tensor, dynamic int8, and per-block quantization schemes (including blocks that do not span the trailing dimension) [crates/burn-backend-tests/tests/tensor/float/quantization/ops/quantize.rs:71-206]().
- **Layout transformations**: tests like `should_quantize_dequantize_per_block_arange_reshaped` verify that operations such as `reshape` correctly handle quantized tensors, ensuring that block boundaries are not split incorrectly [crates/burn-backend-tests/tests/cubecl/quantization/reshape.rs:16-45](). Specific panics are expected for unsupported operations, such as reshaping with sub-byte values or reshaping a 2D block-quantized tensor [crates/burn-backend-tests/tests/cubecl/quantization/reshape.rs:61-71]().
- **Slice operations**: tests ensure that slicing quantized tensors works as expected, maintaining the integrity of the quantized data and scales [crates/burn-backend-tests/tests/cubecl/quantization/slice.rs]().
- **Comparison operations**: Tests for `any`, `all`, `arg_max`, and `arg_min` ensure that these operations function correctly on quantized tensors, returning the expected boolean or index values [crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/any.rs](), [crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/all.rs](), [crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/arg.rs](), [crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/map_comparison.rs]().

```mermaid
graph TD
    "TestTensor[crates/burn-backend-tests/tests/tensor/float/quantization/ops/quantize.rs:31]" --> "QuantizedTensor[crates/burn-backend-tests/tests/tensor/float/quantization/ops/quantize.rs:42]"
    "QuantizedTensor" --> "deq_op[crates/burn-backend-tests/tests/tensor/float/quantization/ops/quantize.rs:64]"
    "deq_op" --> "approx_eq[crates/burn-backend-tests/tests/tensor/float/quantization/ops/quantize.rs:67]"
    "QuantizedTensor" --> "reshape_op[crates/burn-backend-tests/tests/cubecl/quantization/reshape.rs:39]"
    "reshape_op" --> "deq_op"
    "QuantizedTensor" --> "slice_op"
    "slice_op" --> "deq_op"
    "QuantizedTensor" --> "any_op"
    "QuantizedTensor" --> "all_op"
    "QuantizedTensor" --> "arg_max_op"
    "QuantizedTensor" --> "arg_min_op"
```
*Simplified data flow for testing quantization round-trip accuracy and layout transformations.*

Sources:  
`crates/burn-backend-tests/tests/tensor/float/quantization/ops/quantize.rs:25-206`  
`crates/burn-backend-tests/tests/cubecl/quantization/reshape.rs:16-45`  
`crates/burn-backend-tests/tests/cubecl/quantization/reshape.rs:61-71`  
`crates/burn-backend-tests/tests/cubecl/quantization/slice.rs`  
`crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/any.rs`  
`crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/all.rs`  
`crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/arg.rs`  
`crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/map_comparison.rs`  

---

# Summary

Backend quantization implementations in Burn leverage backend-specific data layouts, kernel implementations, and runtime dispatch to transparently provide fast and correct quantized tensor support. CubeCL dedicates GPU kernels and memory layout strategies to efficient quantize/dequantize and related operations. The pure-Rust CPU backend `burn-flex` integrates quantization using type-erased byte structures, Arc-based COW, and direct scale operations. Meanwhile, router and fusion backends coordinate multi-backend execution models, allowing flexible fusion and optimization passes involving quantized tensors. Comprehensive backend test suites assure these implementations are numerically consistent and robust to common tensor transformations.

Sources:  
- `crates/burn-cubecl/src/tensor/base.rs:19-33`  
- `crates/burn-cubecl/src/ops/qtensor.rs:31-179`  
- `crates/burn-cubecl/src/kernel/quantization/dequantize.rs:12-69`  
- `crates/burn-cubecl/src/kernel/quantization/quantize.rs:59-67`  
- `crates/burn-flex/src/tensor.rs:10-22`  
- `crates/burn-flex/src/backend.rs:113-120`  
- `crates/burn-fusion/src/ops/qtensor.rs:25-197`  
- `crates/burn-cubecl-fusion/src/base.rs:43-44`  
- `crates/burn-cubecl-fusion/src/base.rs:172-186`  
- `crates/burn-cubecl-fusion/src/engine/launch/input.rs:63-94`  
- `crates/burn-cubecl-fusion/src/engine/launch/output.rs:63-67`  
- `crates/burn-router/src/fusion.rs:60-64`  
- `crates/burn-router/src/fusion.rs:113-113`  
- `crates/burn-backend-tests/tests/tensor/float/quantization/ops/quantize.rs:25-206`  
- `crates/burn-backend-tests/tests/cubecl/quantization/reshape.rs:16-45`  
- `crates/burn-backend-tests/tests/cubecl/quantization/reshape.rs:61-71`  
- `crates/burn-backend-tests/tests/cubecl/quantization/slice.rs`  
- `crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/any.rs`  
- `crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/all.rs`  
- `crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/arg.rs`  
- `crates/burn-backend-tests/tests/tensor/float/quantization/ops/extended/map_comparison.rs`

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/custom-image-dataset/README.md](examples/custom-image-dataset/README.md)
- [examples/mnist-inference-web/Cargo.toml](examples/mnist-inference-web/Cargo.toml)
- [examples/mnist/Cargo.toml](examples/mnist/Cargo.toml)
- [examples/mnist/README.md](examples/mnist/README.md)
- [examples/mnist/examples/mnist.rs](examples/mnist/examples/mnist.rs)
- [examples/mnist/src/lib.rs](examples/mnist/src/lib.rs)
- [examples/modern-lstm/README.md](examples/modern-lstm/README.md)
- [examples/simple-regression/README.md](examples/simple-regression/README.md)
- [examples/text-classification/Cargo.toml](examples/text-classification/Cargo.toml)
- [examples/text-classification/README.md](examples/text-classification/README.md)
- [examples/text-generation/Cargo.toml](examples/text-generation/Cargo.toml)
- [examples/text-generation/README.md](examples/text-generation/README.md)
- [examples/wgan/README.md](examples/wgan/README.md)

</details>



This document describes the practical examples provided in the Burn repository that demonstrate the framework's capabilities across different domains, including supervised training, generative modeling, natural language processing, image classification, web deployment, and advanced neural network architectures [examples/text-classification/README.md:3-4](), [examples/mnist/README.md:3-8]().

For detailed walkthroughs of specific example categories, see [MNIST and Image Classification](#9.1), [Text Classification and Generation](#9.2), [Basic Workflow Guide](#9.3), and [Advanced Examples](#9.4).

Sources: [examples/text-classification/README.md:3-4](), [examples/mnist/README.md:3-8]()

---

## Purpose and Organization

The examples in Burn serve as both learning resources and reference implementations. Each example demonstrates specific features or workflows, from basic model training loops to advanced deployment scenarios like WebAssembly-based browser inference or reinforcement learning agents.

Examples are structured as independent packages within the `examples/` directory. Each example typically includes a library crate containing model and data logic plus one or more executable binaries for training, inference, or evaluation [examples/text-classification/README.md:3-4](), [examples/mnist/README.md:3-8]().

Sources: [examples/text-classification/README.md:3-4](), [examples/mnist/README.md:3-8]()

---

## Example Package Structure

Each example follows Rust's standard cargo package pattern containing:

- **Library crate** (`src/lib.rs`): Contains reusable modules for model definition, dataset loading, and training logic.
- **Executable examples** (`examples/*.rs` or `src/main.rs`): Binary entry points for training, inference, or evaluation.
- **Cargo.toml**: Describes dependencies, features, and example binaries.

### Diagram: MNIST Example Structure

This diagram maps the high-level conceptual components of the MNIST example to key code entities within the codebase, illustrating the flow from model definition through dataset and training logic:

```mermaid
graph TB
subgraph "Natural Language Space"
    Model["Neural Network Model"]
    Data["Data Pipeline"]
    Logic["Training Logic"]
    Binary["Executable Entry Point"]
end

subgraph "Code Entity Space (examples/mnist/)"
    Model --> ModelStruct["Model struct in src/model.rs"]
    Data --> DataMod["mod data in src/data.rs"]
    Logic --> TrainMod["mod training in src/training.rs"]
    Binary --> MainFunc["fn main() in examples/mnist/examples/mnist.rs"]
end

MainFunc -- "calls" --> RunTrain["training::run(device)"]
RunTrain -- "uses" --> TrainMod
TrainMod -- "instantiates" --> ModelStruct
```

Sources: [examples/mnist/README.md:3-8](), [examples/mnist/src/lib.rs:1-3](), [examples/mnist/examples/mnist.rs:27-27]()

---

## Running Examples and Backend Selection

To run examples, use `cargo run` with the relevant package and example name, specifying backend features at compile time. Feature flags enable selecting CPU or GPU backends transparently.

### Common Backend Feature Flags

| Feature   | Description                                      | Source                                                  |
|-----------|--------------------------------------------------|---------------------------------------------------------|
| `flex`    | Pure-Rust CPU backend (`burn-flex`)              | [examples/text-classification/Cargo.toml:19-19]()       |
| `wgpu`    | GPU backend using `burn-wgpu` (WebGPU/Metal)     | [examples/text-classification/Cargo.toml:17-17]()       |
| `cuda`    | Native CUDA backend using CubeCL                 | [examples/text-classification/Cargo.toml:21-21]()       |
| `metal`   | GPU backend on Apple Metal                       | [examples/text-classification/Cargo.toml:23-23]()       |

Example invocation with backend selection:

```bash
cargo run -p mnist --example mnist --release --features flex
```

Sources: [examples/text-classification/Cargo.toml:17-23](), [examples/mnist/README.md:15-18]()

---

### Diagram: Text Classification Architecture

This diagram shows how natural language processing concepts map to code entities in the `text-classification` example, highlighting the tokenizer, transformer model, and training orchestrator:

```mermaid
graph TB
subgraph "Natural Language Space"
    Tokenizer["Tokenization Pipeline"]
    TransformerModel["Transformer Architecture"]
    TrainingOrchestrator["Supervised Training Loop"]
end

subgraph "Code Entity Space (examples/text-classification/)"
    Tokenizer --> TokenizerCrate["tokenizers::Tokenizer"]
    TransformerModel --> TextModelStruct["model::TextClassifierModel"]
    TrainingOrchestrator --> LearnerBuilder["burn::train::LearnerBuilder"]
end

LearnerBuilder -- "trains" --> TextModelStruct
TextModelStruct -- "uses" --> TokenizerCrate
```

Sources: [examples/text-classification/README.md:1-5](), [examples/text-classification/Cargo.toml:47-50]()

---

## Example Categories Overview

The repository offers comprehensive examples spanning different machine learning domains:

### Image Classification

- **MNIST Training**: Trains a CNN model on MNIST, including data pipeline setup, batch loading, and a complete training loop with metric reporting [examples/mnist/README.md:3-8]().
- **Custom Image Dataset**: Loading and training on image data arranged in folders (e.g., CIFAR-10) using the `ImageFolderDataset` pattern [examples/custom-image-dataset/README.md:1-5]().
- **MNIST Web Inference**: Demonstration of WebAssembly-based inference for MNIST — enabling browser deployment [examples/mnist-inference-web/Cargo.toml:5-6]().

For details, see [MNIST and Image Classification](#9.1).

Sources: [examples/mnist/README.md:3-8](), [examples/custom-image-dataset/README.md:1-5](), [examples/mnist-inference-web/Cargo.toml:5-6]()

---

### Natural Language Processing

- **Text Classification**: Implements transformer-based text classification on AG News and DbPedia datasets. Supports multiple backends, LoRA finetuning, and multi-GPU DDP training [examples/text-classification/README.md:3-5]().
- **Text Generation**: Autoregressive text generation example leveraging HuggingFace datasets [examples/text-generation/README.md:1-8]().

For details, see [Text Classification and Generation](#9.2).

Sources: [examples/text-classification/README.md:3-5](), [examples/text-generation/README.md:1-8]()

---

### Basic Workflows

- **Basic Workflow Guide**: Step-by-step tutorial walking through model creation, data loading, training, and inference.
- **Simple Regression**: Demonstrates regression using custom datasets (e.g., California Housing) with feature scaling and training [examples/simple-regression/README.md:1-11]().
- **Wasserstein GAN (WGAN)**: Generative adversarial network training on MNIST for digit generation [examples/wgan/README.md:1-4]().

For details, see [Basic Workflow Guide](#9.3).

Sources: [examples/simple-regression/README.md:1-11](), [examples/wgan/README.md:1-4]()

---

### Advanced Examples

- **Reinforcement Learning**: Example DQN agent utilizing Burn’s RL crate demonstrating environment interaction and policy learning.
- **Modern LSTM**: Advanced LSTM implementation with combined input/hidden weights and bidirectional layers suitable for sequence data [examples/modern-lstm/README.md:1-8]().
- **No-std Embedded Inference**: Running Burn models on embedded devices without standard library support.
- **Multi-GPU Distributed Training**: Setup for DDP across GPUs [examples/text-classification/Cargo.toml:26-26]().
- **Remote Backend Server & Browser-Based Remote Inference**: Examples of remote execution architectures using WebSocket or Iroh transports.

For details, see [Advanced Examples](#9.4).

Sources: [examples/modern-lstm/README.md:1-8](), [examples/text-classification/Cargo.toml:26-26]()

---

## Summary Table of Example Topics and Corresponding Child Pages

| Topic                      | Description                                                  | See Section |
|----------------------------|--------------------------------------------------------------|-------------|
| MNIST and Image Classification | CNN models, data loaders, training loops, custom image datasets, web inference | 9.1         |
| Text Classification and Generation | Transformer models, finetuning, multiple backends, tokenization, text generation | 9.2         |
| Basic Workflow Guide       | Step-by-step training and inference workflow examples; custom loops; regression; GAN | 9.3         |
| Advanced Examples          | Reinforcement learning, advanced LSTM, no-std inference, multi-GPU, remote backend, custom kernels | 9.4         |

Sources: [examples/mnist/README.md:3-8](), [examples/text-classification/README.md:3-5]()

---

### Diagram: Overview of Examples and Code Relationships

```mermaid
graph LR
    subgraph "Natural Language Space"
        ImgCls["Image Classification"]
        TxtCls["Text Classification and Generation"]
        BasicWL["Basic Workflow"]
        Advanced["Advanced Examples"]
    end

    subgraph "Code Entity Space (examples/)"
        MNIST["mnist/"]
        ImgDS["custom-image-dataset/"]
        TxtClsPkg["text-classification/"]
        TxtGenPkg["text-generation/"]
        RegPkg["simple-regression/"]
        WganPkg["wgan/"]
        LstmPkg["modern-lstm/"]
        MnistWeb["mnist-inference-web/"]

        MNIST -.-> ImgCls
        ImgDS -.-> ImgCls
        MnistWeb -.-> ImgCls
        TxtClsPkg -.-> TxtCls
        TxtGenPkg -.-> TxtCls
        RegPkg -.-> BasicWL
        WganPkg -.-> BasicWL
        LstmPkg -.-> Advanced
    end

    ImgCls --> MNIST
    ImgCls --> ImgDS
    ImgCls --> MnistWeb
    TxtCls --> TxtClsPkg
    TxtCls --> TxtGenPkg
    BasicWL --> RegPkg
    BasicWL --> WganPkg
    Advanced --> LstmPkg
```

Sources: [examples/mnist/README.md:3-8](), [examples/custom-image-dataset/README.md:1-5](), [examples/text-classification/README.md:3-5](), [examples/text-generation/README.md:1-8](), [examples/simple-regression/README.md:1-11](), [examples/wgan/README.md:1-4](), [examples/modern-lstm/README.md:1-8](), [examples/mnist-inference-web/Cargo.toml:5-6]()

---

This completes the high-level overview of Burn's example ecosystem. For hands-on instructions and source code details, please refer to the corresponding child pages listed above.

---

# Page: MNIST and Image Classification

# MNIST and Image Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burn-book/src/advanced/web-assembly.md](burn-book/src/advanced/web-assembly.md)
- [crates/burn-backend-tests/tests/tensor/float/ops/full.rs](crates/burn-backend-tests/tests/tensor/float/ops/full.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/init.rs](crates/burn-backend-tests/tests/tensor/float/ops/init.rs)
- [crates/burn-dataset/src/transform/mapper.rs](crates/burn-dataset/src/transform/mapper.rs)
- [crates/burn-dataset/src/vision/image_folder.rs](crates/burn-dataset/src/vision/image_folder.rs)
- [crates/burn-dataset/tests/data/image_folder/red/dot.JPG](crates/burn-dataset/tests/data/image_folder/red/dot.JPG)
- [examples/custom-image-dataset/Cargo.toml](examples/custom-image-dataset/Cargo.toml)
- [examples/custom-image-dataset/examples/custom-image-dataset.rs](examples/custom-image-dataset/examples/custom-image-dataset.rs)
- [examples/custom-image-dataset/src/data.rs](examples/custom-image-dataset/src/data.rs)
- [examples/custom-image-dataset/src/dataset.rs](examples/custom-image-dataset/src/dataset.rs)
- [examples/custom-image-dataset/src/lib.rs](examples/custom-image-dataset/src/lib.rs)
- [examples/custom-image-dataset/src/model.rs](examples/custom-image-dataset/src/model.rs)
- [examples/mnist-inference-web/README.md](examples/mnist-inference-web/README.md)
- [examples/mnist-inference-web/build-for-web.sh](examples/mnist-inference-web/build-for-web.sh)
- [examples/mnist-inference-web/index.html](examples/mnist-inference-web/index.html)
- [examples/mnist-inference-web/index.js](examples/mnist-inference-web/index.js)
- [examples/mnist-inference-web/src/model.rs](examples/mnist-inference-web/src/model.rs)
- [examples/mnist/src/data.rs](examples/mnist/src/data.rs)
- [examples/mnist/src/model.rs](examples/mnist/src/model.rs)
- [examples/text-classification/src/data/batcher.rs](examples/text-classification/src/data/batcher.rs)
- [examples/text-classification/src/inference.rs](examples/text-classification/src/inference.rs)
- [examples/text-classification/src/lib.rs](examples/text-classification/src/lib.rs)
- [examples/text-classification/src/model.rs](examples/text-classification/src/model.rs)
- [examples/text-generation/src/data/batcher.rs](examples/text-generation/src/data/batcher.rs)
- [examples/text-generation/src/model.rs](examples/text-generation/src/model.rs)

</details>



This page documents Burn's example implementations for image classification tasks, focusing on the MNIST handwritten digit recognition example, handling of custom image datasets, and web-based WASM inference demonstrations [examples/mnist/src/model.rs:1-150](). It covers the full pipeline from dataset ingestion and augmentation through model definition, training, evaluation, and deployment in the browser as a WebAssembly (WASM) application.

## Overview and Example Suite

Burn provides several image classification and vision examples showcasing diverse aspects of the framework:

| Example | Purpose | Key Features | Sources |
|---|---|---|---|
| `examples/mnist/` | Full MNIST training | CNN architecture, random data augmentations (`MnistMapper`), multi-backend support, TUI training monitor. | [examples/mnist/src/model.rs:12-150](), [examples/mnist/src/data.rs:1-159]() |
| `examples/mnist-inference-web/` | Browser deployment | WASM-based inference in-browser using `flex` or `wgpu` backends, web worker execution, zero runtime overhead. | [examples/mnist-inference-web/README.md:1-48](), [examples/mnist-inference-web/src/model.rs:9-70]() |
| `examples/custom-image-dataset/` | Custom Data Loading | Loading image datasets from disk with rich annotations including labels, bounding boxes, and segmentation masks. | [examples/custom-image-dataset/Cargo.toml:1-24]() |

Sources: [examples/mnist/src/model.rs:12-150](), [examples/mnist/src/data.rs:1-159](), [examples/mnist-inference-web/README.md:1-48](), [examples/mnist-inference-web/src/model.rs:9-70](), [examples/custom-image-dataset/Cargo.toml:1-24]()

---

## MNIST Training Example Architecture

The MNIST example (`examples/mnist`) demonstrates training a Convolutional Neural Network (CNN) on MNIST handwritten digit images using the Burn training infrastructure. The implementation manages configuration parameters, data splitting, augmentation, batching, and optimizer configurations [examples/mnist/src/model.rs:12-150](), [examples/mnist/src/data.rs:1-159]().

### CNN Model Definition

The model architecture is defined in `examples/mnist/src/model.rs`. It uses two convolutional blocks (`ConvBlock`) each composed of `Conv2d`, `BatchNorm`, `Relu` activation, and optionally max pooling [examples/mnist/src/model.rs:91-130](). The CNN outputs are flattened and passed through three fully connected (`Linear`) layers interleaved with GELU activations and dropout for regularization [examples/mnist/src/model.rs:12-46]().

This design outputs classification logits for the 10 digit classes. The forward pass expects a tensor of shape `[batch_size, 28, 28]` and returns output logits of shape `[batch_size, 10]` [examples/mnist/src/model.rs:52-74]().

#### Diagram: MNIST CNN Architecture
```mermaid
graph TD
    subgraph "Code Entity Space [examples/mnist/src/model.rs]"
        Input["Tensor<3> input"]
        Conv1["ConvBlock::forward()"]
        Conv2["ConvBlock::forward()"]
        Reshape["Tensor::reshape()"]
        FC1["nn::Linear::forward() + Gelu + Dropout"]
        FC2["nn::Linear::forward() + Gelu + Dropout"]
        FC3["nn::Linear::forward()"]
        Output["Tensor<2> logits"]
    end

    subgraph "Natural Language Space"
        NL1["Input: MNIST Image Tensor [batch, 28, 28]"]
        NL2["ConvBlock #1: 64 channels, 3x3 kernel, max pooling"]
        NL3["ConvBlock #2: 64 channels, 3x3 kernel, max pooling"]
        NL4["Fully Connected Layers with GELU + Dropout"]
        NL5["Output: classification logits"]
    end

    NL1 -.-> Input
    NL2 -.-> Conv1
    NL3 -.-> Conv2
    NL4 -.-> FC1
    NL5 -.-> Output

    Input --> Conv1
    Conv1 --> Conv2
    Conv2 --> Reshape
    Reshape --> FC1
    FC1 --> FC2
    FC2 --> FC3
    FC3 --> Output
```
Sources: [examples/mnist/src/model.rs:12-74]()

### Data Pipeline and Augmentation

The MNIST data pipeline is implemented in `examples/mnist/src/data.rs`. It defines `MnistBatcher` which batches `MnistItemPrepared` structures into `MnistBatch` tensors containing images and integer target labels [examples/mnist/src/data.rs:13-41]().

Data augmentation is handled by `MnistMapper`, which applies random transformations such as translation, shearing, scaling, and rotation via `Transform2D` [examples/mnist/src/data.rs:62-159](). Images are normalized using standard MNIST mean (0.1307) and standard deviation (0.3081) [examples/mnist/src/data.rs:104-123]().

#### Diagram: MNIST Data Pipeline
```mermaid
flowchart TD
    D1["MnistDataset::train()"]
    D2["MnistMapper::map()"]
    D3["prepare_image() (normalization & transform)"]
    D4["mangle_image_batch() (Transform2D ops)"]
    D5["MnistBatcher::batch() (Concatenation & Device transfer)"]
    D6["MnistBatch (images & targets)"]

    D1 --> D2
    D2 --> D3
    D3 --> D4
    D4 --> D5
    D5 --> D6
```
Sources: [examples/mnist/src/data.rs:1-159]()

### Training Loop and Step Implementation

The `Model` struct implements the `TrainStep` and `InferenceStep` traits to integrate seamlessly with Burn's training infrastructure [examples/mnist/src/model.rs:132-150]().

- `TrainStep::step` executes `forward_classification` which computes output logits and evaluates cross-entropy loss using `CrossEntropyLossConfig` [examples/mnist/src/model.rs:76-88]().
- Gradients are computed via `item.loss.backward()` and returned within a `TrainOutput` container [examples/mnist/src/model.rs:132-141]().

#### Diagram: Training Step Flow
```mermaid
graph TD
    subgraph "Code Entity Space [examples/mnist/src/model.rs]"
        TrainStep["TrainStep::step()"]
        Forward["forward_classification()"]
        LossComp["CrossEntropyLossConfig::forward()"]
        Backward["Tensor::<B>::backward()"]
        TrainOutput["TrainOutput::new()"]
    end

    subgraph "Natural Language Space"
        BatchInput["Input: MnistBatch (images, targets)"]
        ForwardPass["Forward pass & compute outputs"]
        Loss["Calculate cross-entropy loss"]
        Backprop["Backward propagate gradients"]
        Output["Produce training outputs & gradients"]
    end

    BatchInput -.-> TrainStep
    ForwardPass -.-> Forward
    Loss -.-> LossComp
    Backprop -.-> Backward
    Output -.-> TrainOutput
```
Sources: [examples/mnist/src/model.rs:76-150]()

---

## Custom Image Datasets and Vision Support

Burn supports loading and handling custom image datasets through primitives in the `burn-dataset` and vision utility modules [examples/custom-image-dataset/Cargo.toml:1-24](). The `ImageDatasetItem` struct in `crates/burn-dataset/src/vision/image_folder.rs` represents a single item in an image dataset, containing the image data (`PixelData`), dimensions, annotation (`Annotation`), and original path [crates/burn-dataset/src/vision/image_folder.rs:191-206](). `PixelData` can store image components as `U8`, `U16`, or `F32` vectors [crates/burn-dataset/src/vision/image_folder.rs:33-40](). Annotations can be `Label`, `MultiLabel`, `BoundingBoxes`, or `SegmentationMask` [crates/burn-dataset/src/vision/image_folder.rs:159-168]().

The custom image dataset example demonstrates how to configure dataset structures, transforms, and dataloaders for vision models outside the standard benchmark sets.

Sources: [examples/custom-image-dataset/Cargo.toml:1-24](), [crates/burn-dataset/src/vision/image_folder.rs:191-206](), [crates/burn-dataset/src/vision/image_folder.rs:33-40](), [crates/burn-dataset/src/vision/image_folder.rs:159-168]()

---

## Web-Based WASM Inference and Image Classification Web App

The `mnist-inference-web` example demonstrates compiling an MNIST-trained model into WebAssembly to execute inference directly in the browser [examples/mnist-inference-web/README.md:1-48]().

### Design Highlights

- The Rust model and Burn inference codebases compile for the `wasm32-unknown-unknown` target [examples/mnist-inference-web/README.md:27-30]().
- Supported backends include `flex` (pure-Rust CPU inference with `no_std`) and `wgpu` (GPU inference via WebGPU) [examples/mnist-inference-web/README.md:15-27]().
- Browser integration utilizes `wasm-bindgen` to expose Rust inference API bindings to JavaScript [examples/mnist-inference-web/README.md:36-37]().
- A dedicated Web Worker (`inference-worker.js`) runs asynchronously to keep the UI responsive while executing model predictions [examples/mnist-inference-web/README.md:41-43]().
- Parameters are loaded from embedded bytecode using Burnpack (`model.bpk`) format via `ModuleRecord::from_bytes` [examples/mnist-inference-web/src/model.rs:9-70]().

#### Diagram: WASM Web Inference Pipeline
```mermaid
graph TD
    subgraph "Code Entity Space [examples/mnist-inference-web]"
        WASM_Module["Compiled WASM module"]
        StateLoad["build_and_load_model()"]
        Model["Model::forward()"]
        Record["ModuleRecord::from_bytes()"]
    end

    subgraph "Natural Language Space"
        JS_UI["JavaScript UI: canvas & input capture"]
        Worker["Web Worker: async inference loop"]
        InputProcessing["Image transformation (crop, scale, grayscale)"]
        Output["Prediction display on UI"]
    end

    JS_UI --> InputProcessing
    InputProcessing --> Worker
    Worker --> WASM_Module
    WASM_Module --> StateLoad
    StateLoad --> Record
    Record --> Model
    Model --> Worker
    Worker --> Output
```
Sources: [examples/mnist-inference-web/README.md:1-48](), [examples/mnist-inference-web/src/model.rs:9-70]()

### Model Summary and Training Stats

The deployed model architecture matches the MNIST training example:
1. Input Image: 28x28 grayscale [examples/mnist-inference-web/README.md:51-52]()
2. `Conv2d` (3x3 kernel, 64 channels) + `BatchNorm` + `Gelu` + `MaxPool` (2x2) [examples/mnist-inference-web/README.md:54]()
3. `Conv2d` (3x3 kernel, 16 channels) + `BatchNorm` + `Gelu` + `MaxPool` (2x2) [examples/mnist-inference-web/README.md:55]()
4. `Linear` layers: 1600 → 128 → 128 → 10 [examples/mnist-inference-web/README.md:56-58]()
5. Softmax output [examples/mnist-inference-web/README.md:59]()

Total parameter count is 260,810, achieving a test accuracy of 95.83% after 18 epochs [examples/mnist-inference-web/README.md:61-63]().

Sources: [examples/mnist-inference-web/README.md:50-63]()

---

# Page: Text Classification and Generation

# Text Classification and Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/burn-dataset/examples/hf_dataset.rs](crates/burn-dataset/examples/hf_dataset.rs)
- [crates/burn-dataset/src/audio/speech_commands.rs](crates/burn-dataset/src/audio/speech_commands.rs)
- [crates/burn-dataset/src/source/huggingface/downloader.rs](crates/burn-dataset/src/source/huggingface/downloader.rs)
- [crates/burn-dataset/src/source/huggingface/importer.py](crates/burn-dataset/src/source/huggingface/importer.py)
- [crates/burn-dataset/src/vision/cifar.rs](crates/burn-dataset/src/vision/cifar.rs)
- [crates/burn-dataset/src/vision/mnist.rs](crates/burn-dataset/src/vision/mnist.rs)
- [crates/burn-dataset/src/vision/mod.rs](crates/burn-dataset/src/vision/mod.rs)
- [examples/mnist-inference-web/Cargo.toml](examples/mnist-inference-web/Cargo.toml)
- [examples/mnist/Cargo.toml](examples/mnist/Cargo.toml)
- [examples/mnist/examples/mnist.rs](examples/mnist/examples/mnist.rs)
- [examples/mnist/src/lib.rs](examples/mnist/src/lib.rs)
- [examples/simple-regression/Cargo.toml](examples/simple-regression/Cargo.toml)
- [examples/simple-regression/examples/regression.rs](examples/simple-regression/examples/regression.rs)
- [examples/simple-regression/src/dataset.rs](examples/simple-regression/src/dataset.rs)
- [examples/simple-regression/src/inference.rs](examples/simple-regression/src/inference.rs)
- [examples/simple-regression/src/lib.rs](examples/simple-regression/src/lib.rs)
- [examples/simple-regression/src/model.rs](examples/simple-regression/src/model.rs)
- [examples/text-classification/Cargo.toml](examples/text-classification/Cargo.toml)
- [examples/text-classification/examples/ag-news-infer.rs](examples/text-classification/examples/ag-news-infer.rs)
- [examples/text-classification/examples/ag-news-train.rs](examples/text-classification/examples/ag-news-train.rs)
- [examples/text-classification/examples/db-pedia-infer.rs](examples/text-classification/examples/db-pedia-infer.rs)
- [examples/text-classification/examples/db-pedia-train.rs](examples/text-classification/examples/db-pedia-train.rs)
- [examples/text-classification/src/data/dataset.rs](examples/text-classification/src/data/dataset.rs)
- [examples/text-classification/src/data/tokenizer.rs](examples/text-classification/src/data/tokenizer.rs)
- [examples/text-generation/Cargo.toml](examples/text-generation/Cargo.toml)
- [examples/text-generation/src/data/dataset.rs](examples/text-generation/src/data/dataset.rs)
- [examples/text-generation/src/data/tokenizer.rs](examples/text-generation/src/data/tokenizer.rs)

</details>



This page details the natural language processing (NLP) example implementations in the Burn deep learning framework, covering text classification on the AG News dataset, autoregressive text generation on DbPedia, integration with HuggingFace tokenizers, transformer architectures, parameter-efficient finetuning with LoRA, and multi-GPU Distributed Data Parallel (DDP) training pipelines [examples/text-classification/examples/ag-news-train.rs:1-172](), [examples/text-generation/Cargo.toml:1-36](), [examples/text-classification/Cargo.toml:1-51]().

---

## 1. Dataset Details and Execution Backends

The text classification example processes news articles from AG News into four categorical classes ("World", "Sports", "Business", "Technology") [examples/text-classification/Cargo.toml:1-51](), [examples/text-classification/examples/ag-news-train.rs:60-81](). The text generation example performs next-token prediction across multi-class Wikipedia articles extracted into 14 categories via DbPedia [examples/text-generation/Cargo.toml:1-36]().

Both pipelines support multiple backend execution targets configured through Cargo feature flags [examples/text-classification/Cargo.toml:12-27](), [examples/text-generation/Cargo.toml:12-25](). Entry point routines configure hardware devices and floating-point datatypes — such as half-precision `f16`, `bf16`, or `flex32` — before handing execution over to training or inference functions [examples/text-classification/examples/ag-news-train.rs:14-74](), [examples/text-classification/examples/ag-news-infer.rs:1-35]().

| Backend Feature Flag | Target Infrastructure | Entry Point / Module Function |
|---|---|---|
| `flex` | Flex CPU Backend | `flex::run()` [examples/text-classification/examples/ag-news-train.rs:152-159]() |
| `wgpu` / `metal` | WGPU / Metal GPU Runtime | `wgpu::run()` [examples/text-classification/examples/ag-news-train.rs:83-90]() |
| `cuda` | Native CUDA Acceleration | `cuda::run()` [examples/text-classification/examples/ag-news-train.rs:136-141]() |
| `rocm` | AMD ROCm Acceleration | `rocm::run()` [examples/text-classification/examples/ag-news-train.rs:143-150]() |
| `remote` | `burn-remote` WebSocket Server | `remote::run()` [examples/text-classification/examples/ag-news-train.rs:92-134]() |

Sources: [examples/text-classification/Cargo.toml:12-27](), [examples/text-generation/Cargo.toml:12-25](), [examples/text-classification/examples/ag-news-train.rs:14-172]()

---

## 2. Tokenization and Data Pipeline

Corpus ingestion for both text classification and generation relies on dataset downloading, SQLite caching, and tokenization wrappers that interface with HuggingFace tokenizers.

### Dataset Downloader and SQLite Caching

The `HuggingfaceDatasetLoader` manages fetching datasets from HuggingFace using a Python-based importer script to download datasets and serialize them into local SQLite databases (`SqliteDataset`). This process enables efficient reuse across runs [crates/burn-dataset/src/source/huggingface/downloader.rs:41-161](), [crates/burn-dataset/src/source/huggingface/importer.py:1-80]().

### Tokenizers and Batchers

- **`BertCasedTokenizer`** — Used for the AG News classification example, it implements tokenization with the `bert-base-cased` vocabulary to convert raw text to token IDs, padded tensors, and attention masks [examples/text-classification/Cargo.toml:1-51]().
- **`Gpt2Tokenizer`** — Used in text generation with DbPedia, it applies GPT-2 style tokenization rules required for autoregressive language modeling [examples/text-generation/Cargo.toml:1-36]().
- **Batching** — Datasets are combined into batches via `TextClassificationBatcher` or `TextGenerationBatcher` containing padded sequences and attention masks to allow parallel GPU execution.

### Tokenization and Dataset Pipeline Mapping

Title: "Tokenization Pipeline Data Flow"

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawText["RawTextArticlesAGNewsOrDbPedia"]
    end

    subgraph "CodeEntitySpace"
        HFLoader["HuggingfaceDatasetLoader"]
        ImporterScript["importer.py"]
        SQLiteDB["SqliteDataset"]
        Tokenizer["BertCasedTokenizerOrGpt2Tokenizer"]
        DatasetBatcher["TextClassificationBatcherOrTextGenerationBatcher"]
    end

    RawText -->|"Downloaded and Cached"| HFLoader
    HFLoader -->|"Runs Python Importer"| ImporterScript
    ImporterScript -->|"Stores in"| SQLiteDB
    SQLiteDB -->|"Streams Dataset Items"| DatasetBatcher
    Tokenizer -->|"Converts to IDs & Masks"| DatasetBatcher
```

Sources: [crates/burn-dataset/src/source/huggingface/downloader.rs:41-161](), [crates/burn-dataset/src/source/huggingface/importer.py:1-80](), [examples/text-classification/Cargo.toml:1-51](), [examples/text-generation/Cargo.toml:1-36]()

---

## 3. Transformer Architectures and Training Pipelines

The models in both examples utilize transformer architectures with modular components, embedding layers, and configurable training orchestration.

### Model Configurations

- **Classification Model** (AG News example) — Configured via `TextClassificationModelConfig`, combining:
  - Token embedding layer mapping input token IDs to vector embeddings.
  - Positional encoding to inject sequence order information.
  - Transformer encoder stack configured by `TransformerEncoderConfig` for layers, heads, and hidden dimensions [examples/text-classification/examples/ag-news-train.rs:61-64]().
  - Output classification projection head to predict among classification classes (`D::num_classes()`).

- **Generation Model** (DbPedia example) — Configured via `TextGenerationModelConfig`, applying causal masked attention enabling autoregressive next-token prediction:
  - Uses GPT-2 style token embedding.
  - Causal masking in attention blocks to prevent attending to future tokens.
  - Linear projection to vocabulary logits for text generation.

### Training Orchestration

Training workflows rely on the following mechanisms:
- `SupervisedTraining` for managing forward/backward passes, checkpoints, and metrics logging.
- `Learner` to assemble model, optimizer (`AdamConfig`), and learning rate scheduler (`NoamLrSchedulerConfig`) into the training loop.
- Hyperparameters are grouped in `ExperimentConfig` structs that include transformer config, optimizer config, weight decay specs, learning rate, batch size, and number of epochs [examples/text-classification/src/training.rs:27-41](), [examples/text-generation/src/training.rs:24-34]().

### Training Pipeline Architecture Mapping

Title: "Training Pipeline Architecture"

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TokenizedCorpus["TokenizedTextCorpus"]
    end

    subgraph "CodeEntitySpace"
        ExpConfig["ExperimentConfig"]
        TransConfig["TransformerEncoderConfig"]
        OptimConfig["AdamConfig"]
        TrainFn["train::<Dataset>"]
        SupTraining["SupervisedTraining"]
        LearnerObj["Learner"]
    end

    TokenizedCorpus -->|"Input to"| TrainFn
    TransConfig -->|"Transformer Settings"| ExpConfig
    OptimConfig -->|"Optimizer Settings"| ExpConfig
    ExpConfig -->|"Passed as parameter to"| TrainFn
    TrainFn -->|"Constructs and runs"| SupTraining
    SupTraining -->|"Executes training loop on"| LearnerObj
```

Sources: [examples/text-classification/examples/ag-news-train.rs:60-81](), [examples/text-classification/src/training.rs:27-41](), [examples/text-generation/src/training.rs:24-34]()

---

## 4. Finetuning Using LoRA

The text classification example includes support for parameter-efficient finetuning via Low-Rank Adaptation (LoRA).

- LoRA modules wrap existing transformer linear layers, injecting trainable low-rank decomposition matrices while freezing the core pretrained weights [examples/text-classification/examples/ag-news-train.rs:1-172]().
- This reduces memory overhead and parameter counts during gradient updates.
- Pretrained weights can be loaded from existing model records (`.bpk` / `model` checkpoints) before attaching adapters [examples/text-classification/examples/ag-news-train.rs:1-172]().

Sources: [examples/text-classification/examples/ag-news-train.rs:1-172]()

---

## 5. Distributed Training and Multi-GPU Execution

Burn provides primitives and abstractions to scale training workloads across multiple devices with multi-GPU and distributed training.

### Execution Strategies

The `ExecutionStrategy` enum enables flexible orchestration [examples/text-classification/examples/ag-news-train.rs:9-10]():

- **`SingleDevice`** — Basic single device execution strategy [examples/text-classification/examples/ag-news-train.rs:52-58]().
- **`MultiDevice`** — Sharded optimizer strategy (`MultiDeviceOptim::OptimSharded`) across multiple CUDA devices, parallelizing data loading and gradient calculation [examples/text-classification/examples/ag-news-train.rs:31-34]().
- **`DDP` (Distributed Data Parallel)** — Synchronizes gradients using all-reduce operations (`ReduceOperation::Mean`) across devices via `ExecutionStrategy::ddp` and `DistributedConfig` [examples/text-classification/examples/ag-news-train.rs:37-50]().
- **Remote Execution** — Offloads execution to remote compute nodes connected via `burn-remote` WebSocket servers (`RemoteHost::websocket`), allowing remote multi-device training or DDP [examples/text-classification/examples/ag-news-train.rs:92-134]().

Sources: [examples/text-classification/examples/ag-news-train.rs:9-50](), [examples/text-classification/examples/ag-news-train.rs:92-134]()

---

## 6. Inference and Model Persistence

Inference procedures deserialize saved model artifacts (including configuration files and parameter records) and execute evaluation on sample inputs [examples/text-classification/examples/ag-news-infer.rs:10-35](), [examples/text-classification/examples/db-pedia-infer.rs:11-32]().

- Raw textual inputs are tokenized using matching vocabulary configurations [examples/text-classification/examples/ag-news-infer.rs:15-33]().
- Token ID batches with attention masks are evaluated by the loaded model instance [examples/text-classification/examples/ag-news-infer.rs:15-17]().
- The model outputs class probabilities (classification) or next-token logits (generation) [examples/text-classification/examples/ag-news-infer.rs:15-17]().
- Model states and configuration metadata are stored persistently via `into_record()` and `config.save()`.

Sources: [examples/text-classification/examples/ag-news-infer.rs:1-35](), [examples/text-classification/examples/db-pedia-infer.rs:1-32]()

---

# Page: Basic Workflow Guide

# Basic Workflow Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burn-book/src/basic-workflow/README.md](burn-book/src/basic-workflow/README.md)
- [burn-book/src/basic-workflow/backend.md](burn-book/src/basic-workflow/backend.md)
- [burn-book/src/basic-workflow/data.md](burn-book/src/basic-workflow/data.md)
- [burn-book/src/basic-workflow/inference.md](burn-book/src/basic-workflow/inference.md)
- [burn-book/src/basic-workflow/model.md](burn-book/src/basic-workflow/model.md)
- [burn-book/src/basic-workflow/training.md](burn-book/src/basic-workflow/training.md)
- [burn-book/src/building-blocks/learner.md](burn-book/src/building-blocks/learner.md)
- [burn-book/src/custom-training-loop.md](burn-book/src/custom-training-loop.md)
- [burn-book/src/getting-started.md](burn-book/src/getting-started.md)
- [examples/custom-training-loop/src/lib.rs](examples/custom-training-loop/src/lib.rs)
- [examples/guide/src/data.rs](examples/guide/src/data.rs)
- [examples/guide/src/model.rs](examples/guide/src/model.rs)
- [examples/modern-lstm/examples/lstm-infer.rs](examples/modern-lstm/examples/lstm-infer.rs)
- [examples/modern-lstm/examples/lstm-train.rs](examples/modern-lstm/examples/lstm-train.rs)
- [examples/modern-lstm/src/dataset.rs](examples/modern-lstm/src/dataset.rs)
- [examples/modern-lstm/src/inference.rs](examples/modern-lstm/src/inference.rs)
- [examples/modern-lstm/src/lib.rs](examples/modern-lstm/src/lib.rs)
- [examples/modern-lstm/src/training.rs](examples/modern-lstm/src/training.rs)
- [examples/wgan/src/model.rs](examples/wgan/src/model.rs)
- [examples/wgan/src/training.rs](examples/wgan/src/training.rs)

</details>



## Purpose and Scope

This page provides a comprehensive, step-by-step technical walkthrough of implementing a complete deep learning workflow using Burn's reference guide implementation (`examples/guide`) [burn-book/src/basic-workflow/README.md:1-11](). It covers model definition with the Burn Module system [burn-book/src/basic-workflow/model.md:37-43](), data preparation through the `Batcher` trait [burn-book/src/basic-workflow/data.md:9-11](), supervised training orchestration via the `Learner` and `SupervisedTraining` infrastructure [burn-book/src/building-blocks/learner.md:3-9](), and inference execution with burnpack serialization [burn-book/src/basic-workflow/inference.md:5-18](). Additionally, it examines advanced patterns including custom training loops [custom-training-loop.md:1-6](), Wasserstein GAN (WGAN) implementation [examples/wgan/src/training.rs:1-37](), and interactive Jupyter/Evcxr notebook evaluation.

Sources: [burn-book/src/basic-workflow/README.md:1-11](), [burn-book/src/basic-workflow/README.md:20-24]()

---

## Project Structure and Dependencies

Burn applications are structured around Cargo packages configured with execution backends and feature flags. The guide example is initialized via cargo and builds upon specific crate features (`train`, `vision`, `wgpu`) [burn-book/src/basic-workflow/model.md:13-15]().

```console
cargo new guide
```

In `Cargo.toml`, dependencies are specified to pull in the core training and vision modules alongside the WGPU GPU acceleration backend [burn-book/src/basic-workflow/model.md:17-25]():
```toml
[package]
name = "guide"
version = "0.1.0"
edition = "2024"

[dependencies]
burn = { version = "~0.22", features = ["train", "vision", "wgpu"] }
```

### Code Entity and Architecture Mapping

The following diagram bridges the conceptual workflow steps to their concrete code entities within the `examples/guide` directory.

```mermaid
graph TB
subgraph NaturalLanguageSpace["Conceptual Workflow Steps"]
    EntryPoint["Backend Initialization"]
    ModelArch["Neural Network Definition"]
    DataPipe["Dataset Loading and Batching"]
    TrainLoop["Supervised Training Pipeline"]
    InferRoutine["Record Loading and Inference"]
end

subgraph CodeEntitySpace["Code Entities and Files"]
    MainRs["src/main.rs::<main>"]
    ModelRs["src/model.rs::<Model>"]
    ConfigRs["src/model.rs::<ModelConfig>"]
    DataRs["src/data.rs::<MnistBatcher>"]
    TrainRs["src/training.rs::<train>"]
    InferRs["src/inference.rs::<infer>"]
end

EntryPoint --> MainRs
ModelArch --> ModelRs
ModelArch --> ConfigRs
DataPipe --> DataRs
TrainLoop --> TrainRs
InferRoutine --> InferRs
```

Sources: [burn-book/src/basic-workflow/model.md:3-15](), [burn-book/src/getting-started.md:43-69](), [burn-book/src/basic-workflow/backend.md:14-37]()

---

## Model Definition Workflow

Neural network models in Burn are defined as Rust structs annotated with procedural derive macros. The guide model (`examples/guide/src/model.rs`) constructs a convolutional neural network for MNIST image classification, consisting of two convolutional layers, adaptive pooling, dropout, linear projection layers, and ReLU activations [burn-book/src/basic-workflow/model.md:27-35]().

```rust,ignore
#[derive(Module, Debug)]
pub struct Model {
    conv1: Conv2d,
    conv2: Conv2d,
    pool: AdaptiveAvgPool2d,
    dropout: Dropout,
    linear1: Linear,
    linear2: Linear,
    activation: Relu,
}
```

The `#[derive(Module)]` macro automatically implements the `Module` trait, enabling parameter registration, serialization to burnpack files, device migration, and visitor/mapper patterns [burn-book/src/basic-workflow/model.md:37-43](). Hyperparameters are captured in a configuration struct annotated with `#[derive(Config)]` (`ModelConfig`), which exposes an `.init(&device)` method to lazily instantiate parameter tensors on the target runtime device [burn-book/src/basic-workflow/model.md:114-119]().

### Model Architecture to Code Entity Mapping

```mermaid
graph LR
subgraph NaturalLanguageModel["Conceptual Layers"]
    Layer1["First Convolution"]
    Layer2["Second Convolution"]
    Pooling["Adaptive Pooling"]
    Reg["Dropout Regularization"]
    Dense1["Hidden Linear Layer"]
    Dense2["Output Linear Layer"]
end

subgraph CodeModelStructs["Code Structs in src/model.rs"]
    ModelStruct["Model"]
    FieldConv1["conv1: Conv2d"]
    FieldConv2["conv2: Conv2d"]
    FieldPool["pool: AdaptiveAvgPool2d"]
    FieldDropout["dropout: Dropout"]
    FieldLinear1["linear1: Linear"]
    FieldLinear2["linear2: Linear"]
    ModelConfigStruct["ModelConfig"]
end

Layer1 --> FieldConv1
Layer2 --> FieldConv2
Pooling --> FieldPool
Reg --> FieldDropout
Dense1 --> FieldLinear1
Dense2 --> FieldLinear2
ModelConfigStruct --> ModelStruct
```

Sources: [burn-book/src/basic-workflow/model.md:33-119](), [burn-book/src/basic-workflow/model.md:120-149]()

---

## Data Preparation and Batching Workflow

To feed datasets into models efficiently, Burn provides dataset utilities and the `Batcher` trait (`examples/guide/src/data.rs`) [burn-book/src/basic-workflow/data.md:3-11](). For the MNIST task, `MnistDataset` provides raw items (`MnistItem`) containing image arrays and label indices [burn-book/src/basic-workflow/data.md:6-7]().

The `MnistBatcher` implements the `Batcher` trait, mapping vectors of dataset items into batched tensors (`MnistBatch`) placed on the caller-specified runtime `Device` [burn-book/src/basic-workflow/data.md:21-24]():
1. `TensorData::from(item.image)` wraps raw pixel buffers [burn-book/src/basic-workflow/data.md:57]().
2. `Tensor::<2>::from_data(data, device)` allocates tensors on the target device [burn-book/src/basic-workflow/data.md:58]().
3. `.reshape([1, 28, 28])` structures tensors into channel-height-width format (`[C, H, W]`) [burn-book/src/basic-workflow/data.md:59]().
4. Normalization applies standard scaling: `((tensor / 255) - 0.1307) / 0.3081` [burn-book/src/basic-workflow/data.md:60]().

Sources: [burn-book/src/basic-workflow/data.md:3-75]()

---

## Training Pipeline Workflow

Training and validation logic is implemented in `examples/guide/src/training.rs` via the `TrainStep` and `InferenceStep` traits [burn-book/src/basic-workflow/training.md:3-36]().

### Training and Inference Step Execution

- `TrainStep::step`: Takes an `MnistBatch`, executes the forward pass through the `Model`, calculates cross-entropy loss via `CrossEntropyLoss`, and calls `loss.backward()` to compute gradients [burn-book/src/basic-workflow/training.md:38-42](). The backward pass returns a gradient container from which individual parameter gradients are extracted [burn-book/src/basic-workflow/training.md:41-43]().
- `InferenceStep::step`: Executes the forward pass without gradient recording under an autodiff-disabled device context [burn-book/src/basic-workflow/training.md:45-46]().

Outputs are encapsulated in `ClassificationOutput`, containing loss logits and target labels for metric evaluation [burn-book/src/basic-workflow/training.md:11-23]().

```mermaid
graph TB
subgraph NaturalLanguageTraining["Training Step Flow"]
    InputBatch["MnistBatch Input"]
    ForwardPass["Model Forward Pass"]
    LossCalc["CrossEntropyLoss Evaluation"]
    Backprop["loss.backward()"]
    GradExt["Extract Gradients & Optimizer Step"]
end

subgraph CodeTrainingEntities["Code Entities in src/training.rs"]
    MnistBatchStruct["MnistBatch"]
    ModelForward["Model::forward"]
    LossStruct["CrossEntropyLoss"]
    LossBackward["loss.backward()"]
    GradParams["GradientsParams"]
end

InputBatch --> MnistBatchStruct
ForwardPass --> ModelForward
LossCalc --> LossStruct
Backprop --> LossBackward
GradExt --> GradParams
```

Sources: [burn-book/src/basic-workflow/training.md:3-46]()

### Training Configuration and Orchestration

The `train` function initializes training using the `Learner` builder and `SupervisedTraining` orchestrator, parameterized by `TrainingConfig` [burn-book/src/basic-workflow/training.md:67-81](). 

Key configuration components include:
- Checkpointing enabled via `with_default_checkpointers()`, persisting model records, optimizer states, and learning rate schedulers into Burnpack (`.bpk`) files under the specified artifact directory [burn-book/src/basic-workflow/training.md:81-83]().
- Constant learning rate scheduling derived from float configuration parameters [burn-book/src/basic-workflow/training.md:88-92]().
- Accuracy and loss metrics tracked across training and validation splits [burn-book/src/basic-workflow/training.md:79-80]().

Upon completion, the trained model record is saved via `.into_record().save()` [burn-book/src/basic-workflow/training.md:100-103]().

Sources: [burn-book/src/basic-workflow/training.md:67-103]()

---

## Inference Execution Workflow

Inference routines (`examples/guide/src/inference.rs`) load trained model weights and execute predictions on evaluation samples [burn-book/src/basic-workflow/inference.md:1-14](). Because Burn parameters are lazily initialized, model allocation occurs on first use, allowing weight records to be loaded safely without upfront execution overhead [burn-book/src/basic-workflow/inference.md:5-9]().

The inference sequence performs the following operations:
1. Load training configuration from the artifact directory [burn-book/src/basic-workflow/inference.md:16]().
2. Instantiate the `ModelConfig` and initialize the model structure on the target `Device` [burn-book/src/basic-workflow/inference.md:17-18]().
3. Load saved weights from the burnpack file using `.load_record(record)` [burn-book/src/basic-workflow/inference.md:17]().
4. Process evaluation items through `MnistBatcher` and run `.forward()` [burn-book/src/basic-workflow/inference.md:18-19]().

Sources: [burn-book/src/basic-workflow/inference.md:1-50]()

---

## Custom Training Loops and Specialized Examples

When low-level control over gradient manipulation or unconventional training dynamics is needed, developers can implement custom training loops [custom-training-loop.md:3-7]().

### Custom Training Loop Implementation

In a custom training loop (`examples/custom-training-loop/src/lib.rs`), gradient tracking and optimizer stepping are managed explicitly [examples/custom-training-loop/src/lib.rs:67-89]():
```rust
let output = model.forward(batch.images);
let loss = CrossEntropyLoss::new(None, &output.device())
    .forward(output.clone(), batch.targets.clone());

let grads = loss.backward();
let grads = GradientsParams::from_grads(grads, &model);
model = optim.step(config.lr, model, grads);
```
Accuracy calculations are implemented directly using tensor operations such as `.argmax()`, `.squeeze_dim()`, and `.equal()` [examples/custom-training-loop/src/lib.rs:114-121]().

Sources: [examples/custom-training-loop/src/lib.rs:65-121]()

### Wasserstein GAN (WGAN) Example

The WGAN implementation (`examples/wgan/src/training.rs`) demonstrates adversarial training with asynchronous discriminator and generator updates [examples/wgan/src/training.rs:119-165]():
- Noise inputs are sampled from a normal distribution (`Distribution::Normal`) [examples/wgan/src/training.rs:122-126]().
- Discriminator parameters are updated multiple times per generator step (controlled by `num_critic`) [examples/wgan/src/training.rs:149-150]().
- A custom `Clip` module mapper implementing `ModuleMapper` enforces weight clipping constraints on discriminator parameters [examples/wgan/src/model.rs:137-156]().

Sources: [examples/wgan/src/training.rs:86-165](), [examples/wgan/src/model.rs:137-156]()

---

## Interactive Exploration with Jupyter / Evcxr Notebooks

Burn supports interactive REPL environments and Jupyter notebooks via Evcxr (`examples/notebook/basic-tensor-op.ipynb` and `examples/notebook/autodiff.ipynb`). These environments allow step-by-step evaluation of:
- Tensor creation and shape manipulation (`Tensor::empty`, `Tensor::zeros`, `reshape`, `transpose`, `squeeze`).
- Slicing, indexing, and element-wise arithmetic.
- Automatic differentiation tracing and gradient inspection (`tensor.backward()`, `tensor.grad(&gradients)`).

Sources: [examples/notebook/basic-tensor-op.ipynb:18-213](), [examples/notebook/autodiff.ipynb:1-100]()

---

Sources: [burn-book/src/basic-workflow/README.md:1-34](), [burn-book/src/basic-workflow/model.md:3-149](), [burn-book/src/basic-workflow/data.md:3-75](), [burn-book/src/basic-workflow/training.md:3-103](), [burn-book/src/basic-workflow/backend.md:1-50](), [burn-book/src/basic-workflow/inference.md:1-50](), [examples/custom-training-loop/src/lib.rs:5-121](), [examples/wgan/src/training.rs:1-174](), [examples/wgan/src/model.rs:1-156]()

---

# Page: Advanced Examples

# Advanced Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burn-book/src/advanced/backend-extension/README.md](burn-book/src/advanced/backend-extension/README.md)
- [burn-book/src/advanced/backend-extension/custom-cubecl-kernel.md](burn-book/src/advanced/backend-extension/custom-cubecl-kernel.md)
- [burn-book/src/advanced/backend-extension/custom-wgpu-kernel.md](burn-book/src/advanced/backend-extension/custom-wgpu-kernel.md)
- [burn-book/src/performance/distributed-computing.md](burn-book/src/performance/distributed-computing.md)
- [contributor-book/src/guides/adding-a-new-operation-to-burn.md](contributor-book/src/guides/adding-a-new-operation-to-burn.md)
- [crates/burn-autodiff/src/checkpoint/builder.rs](crates/burn-autodiff/src/checkpoint/builder.rs)
- [crates/burn-autodiff/src/checkpoint/strategy.rs](crates/burn-autodiff/src/checkpoint/strategy.rs)
- [crates/burn-autodiff/src/graph/requirement.rs](crates/burn-autodiff/src/graph/requirement.rs)
- [crates/burn-core/src/module/parallel/base.rs](crates/burn-core/src/module/parallel/base.rs)
- [crates/burn-core/src/module/parallel/mod.rs](crates/burn-core/src/module/parallel/mod.rs)
- [crates/burn-core/src/module/parallel/model.rs](crates/burn-core/src/module/parallel/model.rs)
- [crates/burn-core/src/module/parallel/parts.rs](crates/burn-core/src/module/parallel/parts.rs)
- [crates/burn-core/src/module/parallel/pipeline.rs](crates/burn-core/src/module/parallel/pipeline.rs)
- [crates/burn-core/src/module/parallel/schedule.rs](crates/burn-core/src/module/parallel/schedule.rs)
- [crates/burn-core/src/module/parallel/signal.rs](crates/burn-core/src/module/parallel/signal.rs)
- [crates/burn-core/tests/autodiff_signal.rs](crates/burn-core/tests/autodiff_signal.rs)
- [crates/burn-core/tests/layer_placement.rs](crates/burn-core/tests/layer_placement.rs)
- [crates/burn-cpu/Cargo.toml](crates/burn-cpu/Cargo.toml)
- [crates/burn-cubecl/src/template/base.rs](crates/burn-cubecl/src/template/base.rs)
- [crates/burn-remote/src/transport/iroh/server.rs](crates/burn-remote/src/transport/iroh/server.rs)
- [crates/burn-rl/Cargo.toml](crates/burn-rl/Cargo.toml)
- [crates/burn-rl/README.md](crates/burn-rl/README.md)
- [crates/burn-rl/src/transition_buffer/base.rs](crates/burn-rl/src/transition_buffer/base.rs)
- [crates/burn-rl/src/transition_buffer/mod.rs](crates/burn-rl/src/transition_buffer/mod.rs)
- [crates/burn-rl/src/transition_buffer/slice_access.rs](crates/burn-rl/src/transition_buffer/slice_access.rs)
- [crates/burn-rocm/Cargo.toml](crates/burn-rocm/Cargo.toml)
- [crates/burn-tensor/src/tensor/api/extension.rs](crates/burn-tensor/src/tensor/api/extension.rs)
- [crates/burn-train/src/learner/rl/off_policy.rs](crates/burn-train/src/learner/rl/off_policy.rs)
- [crates/burn-train/src/learner/rl/paradigm.rs](crates/burn-train/src/learner/rl/paradigm.rs)
- [crates/burn-train/src/learner/rl/strategy.rs](crates/burn-train/src/learner/rl/strategy.rs)
- [crates/burn-train/src/learner/supervised/strategies/base.rs](crates/burn-train/src/learner/supervised/strategies/base.rs)
- [examples/custom-cubecl-kernel/examples/custom-cubecl-kernel.rs](examples/custom-cubecl-kernel/examples/custom-cubecl-kernel.rs)
- [examples/custom-cubecl-kernel/src/backward.rs](examples/custom-cubecl-kernel/src/backward.rs)
- [examples/custom-cubecl-kernel/src/forward.rs](examples/custom-cubecl-kernel/src/forward.rs)
- [examples/custom-cubecl-kernel/src/lib.rs](examples/custom-cubecl-kernel/src/lib.rs)
- [examples/custom-wgpu-kernel/examples/custom-wgpu-kernel.rs](examples/custom-wgpu-kernel/examples/custom-wgpu-kernel.rs)
- [examples/custom-wgpu-kernel/src/backward.rs](examples/custom-wgpu-kernel/src/backward.rs)
- [examples/custom-wgpu-kernel/src/forward.rs](examples/custom-wgpu-kernel/src/forward.rs)
- [examples/custom-wgpu-kernel/src/lib.rs](examples/custom-wgpu-kernel/src/lib.rs)
- [examples/dqn-agent/src/agent.rs](examples/dqn-agent/src/agent.rs)
- [examples/import-model-weights/src/bin/convert.rs](examples/import-model-weights/src/bin/convert.rs)
- [examples/layer-parallelism-text/src/finetune.rs](examples/layer-parallelism-text/src/finetune.rs)
- [examples/layer-parallelism-text/src/layered.rs](examples/layer-parallelism-text/src/layered.rs)
- [examples/p2p-remote-training/src/lib.rs](examples/p2p-remote-training/src/lib.rs)
- [examples/server/Cargo.toml](examples/server/Cargo.toml)

</details>



## Purpose and Scope

This page covers advanced usage patterns of the Burn deep learning framework. It provides full technical details, implementation strategies, and data-flow explanations for custom CubeCL and WGPU backend kernels, modern LSTM architectures, reinforcement learning with `burn-rl`, `no_std` embedded inference, multi-GPU distributed training, layer parallelism, remote backend server setups via WebSocket/Iroh P2P, browser-based remote inference via WebAssembly, custom training strategies/renderers, and model weight importing from ONNX and PyTorch.

---

## Custom Backend Kernels

Burn allows developers to extend existing backends with custom operations. This is crucial for manual kernel fusion, combining multiple operations into a single GPU pass to reduce memory bandwidth overhead.

### Implementation Pattern

Extending a backend involves a three-layer approach:

1.  **Define the Trait**: A new trait extending the base `Backend` trait is defined using the `#[backend_extension]` macro [examples/custom-wgpu-kernel/src/lib.rs:9-18](). This macro registers the trait with runtime dispatch [burn-book/src/advanced/backend-extension/README.md:23-24]().
2.  **User API via Dispatch**: A public user API function is implemented, using `Dispatch` to route calls to the appropriate backend implementation [examples/custom-wgpu-kernel/src/lib.rs:46-54](). The `into_dispatch()` and `from_dispatch()` methods handle the conversion between `Tensor<D>` and `FloatTensor<Self>` [burn-book/src/advanced/backend-extension/custom-wgpu-kernel.md:14-16]().
3.  **GPU Kernel Implementation**: Write the kernel code. For WGPU, WGSL source is embedded via `kernel_source!`. For CubeCL, Rust-like macros provide runtime portability [examples/custom-wgpu-kernel/src/forward.rs:14-46](). The `KernelSource` trait is implemented for the custom kernel type to provide the source template and kernel ID [examples/custom-wgpu-kernel/src/forward.rs:25-46]().

```mermaid
graph TD
    UserCall["Tensor::fused_matmul_add_relu()"] --> DispatchCall["Dispatch::fused_matmul_add_relu(input.into_dispatch())"]
    DispatchCall --> BackendImpl["CubeBackend::fused_matmul_add_relu(lhs, rhs, bias)"]
    BackendImpl --> Contig["into_contiguous(lhs)"]
    Contig --> BuildInfo["build_info(&[&lhs, &rhs, &output])"]
    BuildInfo --> Launch["lhs.client.launch(SourceKernel::new(FusedMatmulAddRelu), cube_count, args)"]
    Launch --> WgpuRuntime["CubeBackend: FusedMatmulAddReluRaw (WGSL)"]
```
*Figure 1: Natural Language to Code Entity Mapping for WGPU Kernel Dispatch (`CubeBackend`, `Dispatch`, `SourceKernel`).*

| Feature            | WGPU (WGSL)                                   | CubeCL                                    |
| :----------------- | :-------------------------------------------- | :---------------------------------------- |
| **Language**       | Raw WGSL strings with `kernel_source!` macro  | Rust-like `#[cube]` macro with IR support |
| **Portability**    | WebGPU-compatible targets                     | Multiple runtimes: CUDA, WGPU, ROCm, CPU  |
| **Launch Style**   | Manual kernel building and launch             | Automatic launch via annotated macros     |

Sources: [examples/custom-wgpu-kernel/src/lib.rs:9-54](), [examples/custom-wgpu-kernel/src/forward.rs:14-118](), [burn-book/src/advanced/backend-extension/README.md:23-24](), [burn-book/src/advanced/backend-extension/custom-wgpu-kernel.md:14-16](), [crates/burn-tensor/src/tensor/api/extension.rs:54-68]()

### Autodiff Integration

To support training with custom kernels, you must implement the corresponding backward pass for the `Autodiff` backend decorator. This involves implementing the custom trait for `Autodiff<B, C>` where `B` is the inner backend and `C` is the `CheckpointStrategy` [examples/custom-wgpu-kernel/src/backward.rs:22-23](). The `Backward` trait is implemented for a zero-sized type, defining the `State` needed for gradient computation [examples/custom-wgpu-kernel/src/backward.rs:30-32]().

```mermaid
graph LR
    Forward["fused_matmul_add_relu()"] --> PrepareOps["FusedMatmulAddReluBackward.prepare()"]
    PrepareOps --> TrackedOps{Is Tracked?}
    TrackedOps -- Yes --> Checkpoint["prep.checkpoint(&lhs)"]
    Checkpoint --> ComputeForward["B::fused_matmul_add_relu()"]
    ComputeForward --> FinishTracked["prep.finish(state, output)"]
    TrackedOps -- No --> ComputeForwardUntracked["B::fused_matmul_add_relu()"]
    ComputeForwardUntracked --> FinishUntracked["prep.finish(output)"]

    subgraph Backward Pass
        BackwardCall["Backward::backward()"] --> GetNodes["ops.parents"]
        GetNodes --> FetchGrad["grads.consume(&ops.node)"]
        FetchGrad --> RetrieveState["checkpointer.retrieve_node_output(lhs_state)"]
        RetrieveState --> ComputeGradOutput["B::relu_backward(output, grad)"]
        ComputeGradOutput --> ComputeGradLHS["broadcast_shape(B::float_matmul(grad_output, B::float_transpose(rhs)))"]
        ComputeGradLHS --> ComputeGradRHS["broadcast_shape(B::float_matmul(B::float_transpose(lhs), grad_output))"]
        ComputeGradRHS --> ComputeGradBias["broadcast_shape(grad_output, &shape_bias)"]
        ComputeGradBias --> RegisterGrads["grads.register(node.id, grad_tensor)"]
    end
```
*Figure 2: Autodiff backward pass execution flow with `Backward`, `Checkpointer`, and `Gradients`.*

Sources: [examples/custom-wgpu-kernel/src/backward.rs:22-140](), [crates/burn-autodiff/src/checkpoint/strategy.rs:1-20]()

---

## Modern LSTM Implementation

Burn supports complex recurrent neural network modules. The modern LSTM implementation incorporates performance and stability improvements.

### LSTM Architecture Highlights

-   **Combined Weights**: Input-hidden and hidden-hidden weights (`weight_ih` and `weight_hh`) are concatenated to handle all gates (`i_t`, `f_t`, `g_t`, `o_t`) in a single matrix multiplication [examples/modern-lstm/src/model.rs:30-31]().
-   **Layer Normalization**: Applied to gate pre-activations (`norm_x`), hidden states (`norm_h`), and cell states (`norm_c`) to stabilize training [examples/modern-lstm/src/model.rs:35-37]().
-   **State Encapsulation**: The `LstmState` struct bundles hidden and cell states for clear multi-layer propagation [crates/burn-nn/src/modules/rnn/lstm/lstm_state.rs:1-18]().
-   **Initialization**: Forget gate bias is initialized to `1.0` to prevent forgetting at the start of training [examples/modern-lstm/src/model.rs:55-56]().

```mermaid
graph TD
    Input["Input: x, LstmState"] --> GatesX["gates_x = weight_ih.forward(x)"]
    Input --> GatesH["gates_h = weight_hh.forward(h_prev)"]
    GatesX --> NormX["norm_x.forward(gates_x)"]
    GatesH --> GatesCombined["gates = norm_x + gates_h"]
    GatesCombined --> Chunk["gates.chunk(4, 1) -> i_gate, f_gate, g_gate, o_gate"]
    Chunk --> IT["i_t = Sigmoid(i_gate)"]
    Chunk --> FT["f_t = Sigmoid(f_gate)"]
    Chunk --> GT["g_t = Tanh(g_gate)"]
    Chunk --> OT["o_t = Sigmoid(o_gate)"]
    FT & GT & IT & c_prev --> CTUpdate["c_t = f_t * c_prev + i_t * g_t"]
    CTUpdate --> NormC["norm_c.forward(c_t)"]
    NormC & OT --> HTUpdate["h_t = o_t * Tanh(norm_c)"]
    HTUpdate --> NormH["norm_h.forward(h_t)"]
    NormH --> Dropout["dropout.forward(h_t)"]
    Dropout --> Output["Output: LstmState"]
```
*Figure 3: Modern LSTM cell forward pass data flow (`LstmState`, `weight_ih`, `weight_hh`).*

Sources: [examples/modern-lstm/src/model.rs:30-37](), [examples/modern-lstm/src/model.rs:55-56](), [crates/burn-nn/src/modules/rnn/lstm/lstm_state.rs:1-18]()

---

## Distributed, Remote, and Embedded Inference

### Multi-GPU Distributed Training and Layer Parallelism

Distributed training is supported via the `DistributedBackend` trait, providing primitives for all-reduce, reduce, and broadcast operations across devices using collective tensor abstractions [burn-book/src/performance/distributed-computing.md:23-30](). The `ExecutionStrategy::ddp` synchronizes gradients with the backends' collectives during distributed data-parallel (DDP) training [burn-book/src/performance/distributed-computing.md:9-10]().

Layer parallelism splits a model by whole layers across several devices when the model does not fit on one device [burn-book/src/performance/distributed-computing.md:96-99](). This is achieved by implementing the `LayerParallelism` trait, which defines input, hidden, and output layers as `DistributedLayer` [burn-book/src/performance/distributed-computing.md:106-110]().

```mermaid
graph TD
    Model["Model (implements LayerParallelism)"] --> InputLayer["InputLayer (Embedding)"]
    InputLayer --> HiddenLayers["HiddenLayer (Block)"]
    HiddenLayers --> OutputLayer["OutputLayer (Head)"]

    subgraph Distributed Data Parallel (DDP)
        DDP_Device1["Device 1"] -- Model Replica --> DDP_Forward1["Forward Pass"]
        DDP_Device2["Device 2"] -- Model Replica --> DDP_Forward2["Forward Pass"]
        DDP_Forward1 --> DDP_Backward1["Backward Pass"]
        DDP_Forward2 --> DDP_Backward2["Backward Pass"]
        DDP_Backward1 & DDP_Backward2 --> AllReduce["Tensor::all_reduce(gradients, ReduceOperation::Mean)"]
        AllReduce --> OptimizerUpdate["Optimizer Update"]
    end

    subgraph Layer Parallelism
        LP_DeviceA["Device A"] -- Layer 1-N --> LP_ComputeA["Compute Stage A"]
        LP_ComputeA -->|Output Tensor| LP_DeviceB["Device B"]
        LP_DeviceB -- Layer N+1-M --> LP_ComputeB["Compute Stage B"]
        LP_ComputeB -->|Output Tensor| LP_DeviceC["Device C"]
        LP_DeviceC -- Layer M+1-P --> LP_ComputeC["Compute Stage C"]
    end
```
*Figure 4: Distributed training strategies (`LayerParallelism`, `ExecutionStrategy::ddp`, `DistributedConfig`).*

Sources: [burn-book/src/performance/distributed-computing.md:9-10](), [burn-book/src/performance/distributed-computing.md:23-30](), [burn-book/src/performance/distributed-computing.md:96-99](), [burn-book/src/performance/distributed-computing.md:106-110]()

### Remote Backend Server (WebSocket & Iroh P2P)

Burn supports offloading training and inference via `burn-remote`. The `burn-remote` crate provides a backend router decorator over the network [burn-book/src/performance/distributed-computing.md:11-12](). It allows a client to send tensor operations to a server that runs them on its devices.

-   `RemoteServerBuilder` configures and starts a remote device server over WebSocket or Iroh P2P transports [crates/burn-remote/src/transport/iroh/server.rs:1-10]().
-   `RouterClient` defines how to interact with the interpreter (server).
-   `RemoteService` runs device runner threads with batching and serialization.

```mermaid
graph LR
    ClientApp["Client Application"] --> BurnRemoteClient["burn-remote Client"]
    BurnRemoteClient -->|Tensor Ops| RemoteService["RemoteService"]
    RemoteService -->|RemoteMessage::Task| Transport["WebSocket or Iroh P2P Transport"]
    Transport --> BurnRemoteServer["burn-remote Server"]
    BurnRemoteServer --> SessionManager["SessionManager"]
    SessionManager -->|TensorInterpreter| BackendDevice["FlexDevice or GPU Device"]
    BackendDevice -->|Execution| Result["Computation Result"]
    Result --> Transport
    Transport --> RemoteService
    RemoteService -->|TaskResponse| BurnRemoteClient
    BurnRemoteClient --> ClientApp
```
*Figure 5: Remote backend architecture (`RemoteServerBuilder`, `RouterClient`, `TensorInterpreter`).*

Sources: [burn-book/src/performance/distributed-computing.md:11-12](), [crates/burn-remote/src/transport/iroh/server.rs:1-10]()

### Browser-Based Remote Inference & Wasm

Burn models can be compiled to WebAssembly (`cdylib` target) using `burn-flex` or `burn-wgpu` extension features, allowing browser-based inference via `wasm-bindgen`. When targeting WebGPU or Wasm, explicit startup initialization via `__wasm_call_ctors()` is required to prevent linker constructor performance regressions.

### No-Std Embedded Inference

Resource-constrained embedded environments without the Rust standard library run inference via:
-   The `burn-flex` backend which supports `no_std`.
-   A global allocator (e.g., `embedded_alloc`).
-   ONNX model generation via `burn-onnx` with embedded weights (`ModelGen::embed_states(true)`).

Sources: [crates/burn-cpu/Cargo.toml:17-20](), [crates/burn-rocm/Cargo.toml:17-21]()

---

## Reinforcement Learning (`burn-rl`)

The `burn-rl` crate provides abstractions for reinforcement learning:
-   Defines `Environment`, `Policy`, and `PolicyLearner` traits [crates/burn-rl/README.md:1-10]().
-   Supports off-policy learning methods with replay buffers and Deep Q-Network (DQN) agents [examples/dqn-agent/Cargo.toml:28-30](). The `OffPolicyLearner` orchestrates the training loop for off-policy algorithms [crates/burn-train/src/learner/rl/off_policy.rs:1-10]().
-   Integrates with Burn's automatic differentiation and optimization pipelines.
-   Transition buffers (`ReplayBuffer`) store experiences for training [crates/burn-rl/src/transition_buffer/base.rs:1-10]().

```mermaid
graph TD
    Env["Environment"] --> Agent["DQN Agent"]
    Agent --> EnvRunner["EnvRunner"]
    EnvRunner --> ReplayBuffer["ReplayBuffer"]
    ReplayBuffer --> OffPolicyLearner["OffPolicyLearner"]
    OffPolicyLearner --> Policy["Policy"]
    Policy --> Optimizer["Optimizer"]
    Policy --> Loss["Loss Function"]
```
*Figure 6: Reinforcement Learning (DQN) data flow (`Environment`, `PolicyLearner`, `ReplayBuffer`).*

Sources: [crates/burn-rl/README.md:1-10](), [crates/burn-train/src/learner/rl/off_policy.rs:1-10](), [crates/burn-rl/src/transition_buffer/base.rs:1-10]()

---

## Custom Training Strategies and Renderers

The training pipeline in `burn-train` can be customized by implementing training strategy traits. For instance, `SingleDeviceTrainingStrategy` orchestrates training and validation epochs on a single device, managing interrupters, checkpointers, and early stopping. Custom renderers and loggers (CLI or TUI via Ratatui) visualize progress and metrics during training runs.

```mermaid
graph TD
    Fit["SingleDeviceTrainingStrategy::fit()"] --> InitDataloader["dataloader_train.to_device(&self.device)"]
    InitDataloader --> ForkLearner["learner.fork(&self.device)"]
    ForkLearner --> Loop["TrainingLoop::new()"]
    Loop --> TrainEpoch["SingleDeviceTrainEpoch::run()"]
    TrainEpoch --> ValidEpoch["SingleDeviceValidEpoch::run()"]
    ValidEpoch --> Checkpoint["checkpointer.checkpoint()"]
    Checkpoint --> EarlyStop["early_stopping.should_stop()"]
```
*Figure 7: Training strategy execution flow (`SingleDeviceTrainingStrategy`, `Learner`).*

Sources: [crates/burn-train/src/learner/supervised/strategies/base.rs:1-35]()

---

## Model Weight Import and Storage

Burn provides robust tools for interoperability and weight persistence:
-   **ONNX Import**: `burn-onnx` translates ONNX models into native Rust code and `.bpk` weight files at build time.
-   **PyTorch Reader**: `pytorch-reader` deserializes `.pt`/`.pth` checkpoint pickles.
-   **Burnpack & SafeTensors**: `burn-store` manages zero-copy loading, safe deserialization, and parameter remapping. The `burn-store` crate provides the `BurnpackFile` for native Burn model storage [crates/burn-store/Cargo.toml:1-46]().

Sources: [crates/burn-store/Cargo.toml:1-46]()

---

## Summary

This page outlined advanced Burn capabilities, including:
-   Custom WGPU/CubeCL backend kernels with autograd integration,
-   Modern recurrent architectures like LayerNorm LSTM,
-   Distributed DDP training and layer parallelism, remote WebSocket/Iroh servers, and WebAssembly browser inference,
-   Embedded `no_std` execution on microcontrollers,
-   Reinforcement learning via `burn-rl`,
-   Custom training strategies, renderers, and metrics,
-   Inter-framework weight import (ONNX/PyTorch) and serialization via `burn-store`.

Sources: [examples/custom-wgpu-kernel/src/lib.rs:9-54](), [examples/custom-wgpu-kernel/src/forward.rs:14-118](), [examples/custom-wgpu-kernel/src/backward.rs:22-140](), [examples/modern-lstm/src/model.rs:30-37](), [examples/modern-lstm/src/model.rs:55-56](), [crates/burn-nn/src/modules/rnn/lstm/lstm_state.rs:1-18](), [burn-book/src/performance/distributed-computing.md:9-10](), [burn-book/src/performance/distributed-computing.md:23-30](), [burn-book/src/performance/distributed-computing.md:96-99](), [burn-book/src/performance/distributed-computing.md:106-110](), [burn-book/src/performance/distributed-computing.md:11-12](), [crates/burn-remote/src/transport/iroh/server.rs:1-10](), [crates/burn-rl/README.md:1-10](), [crates/burn-train/src/learner/rl/off_policy.rs:1-10](), [crates/burn-rl/src/transition_buffer/base.rs:1-10](), [crates/burn-store/Cargo.toml:1-46]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/instructions/backend-ops.instructions.md](.github/instructions/backend-ops.instructions.md)
- [.github/instructions/design.instructions.md](.github/instructions/design.instructions.md)
- [.github/instructions/tests.instructions.md](.github/instructions/tests.instructions.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [contributor-book/src/getting-started/setting-up-the-environment.md](contributor-book/src/getting-started/setting-up-the-environment.md)
- [contributor-book/src/project-architecture/backend.md](contributor-book/src/project-architecture/backend.md)

</details>



This page provides a high-level overview of the tooling, workflows, and conventions used by developers and contributors working on the Burn deep learning framework. It covers the `cargo xtask` build tool [.cargo/config.toml:1-3](), automated CI/CD pipelines, contributor guidelines [CONTRIBUTING.md:1-124](), and the backend test suite [crates/burn-backend-tests/tests/tensor/float/ops/transaction.rs:1-33]().

- For pipeline specifications, test sharding, and publishing rules, see [CI/CD Workflows](#10.1)
- For the full local task runner reference and context-aware building, see [xtask Build Tool](#10.2)
- For PR checklists, change ownership, and contribution standards, see [Contributing Guide](#10.3)
- For shared test structure, parameterization, and benchmarking integration, see [Backend Test Suite](#10.4)
- For details on performance analysis and reporting, see [Profiling and Instrumentation](#10.5)

---

## Repository Tooling and Automation Overview

Burn employs a custom task runner implemented via `cargo xtask` to streamline local development workflows, code quality audits, and test execution [.cargo/config.toml:1-3](). This approach centralizes common tasks such as formatting checks, typo detection, dependency auditing, linting with Clippy, no-std compilation validations, and backend tests. For convenience, the alias `cargo run-checks` is provided, invoking these validations in a standard manner, with backend selection possible through command arguments [contributor-book/src/getting-started/setting-up-the-environment.md:16-33]().

**Diagram: Development Task Automation Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TaskValidation["PrePRValidation"]
        TaskTest["ShardTesting"]
    end

    subgraph "CodeEntitySpace"
        xtask_alias[".cargo/config.toml::alias.run-checks"]
        validate_cmd["xtask::validate"]
        test_suite["crates/burn-backend-tests"]
    end

    TaskValidation --> xtask_alias
    xtask_alias --> validate_cmd
    TaskTest --> test_suite
```
Sources: [.cargo/config.toml:1-3](), [contributor-book/src/getting-started/setting-up-the-environment.md:16-33]()

---

## 10.1. CI/CD Workflows

The Burn project integrates continuous integration and deployment workflows via GitHub Actions. This system manages multiple platforms, including GPU runners on Google Cloud Platform [.github/workflows/test-gpu.yml:24-28](), and implements test matrix sharding across various backends and environment configurations [.github/workflows/test.yml:122-140](). The workflows incorporate quality gates like sanitizers [.github/workflows/vulnerabilities.yml:45-131](), valgrind [.github/workflows/valgrind.yml:12-22](), cargo-careful [.github/workflows/vulnerabilities.yml:18-44](), cargo-udeps [.github/workflows/dependencies.yml:46-55](), dependency audits [.github/workflows/dependencies.yml:30-34](), and semantic version verification to maintain code quality and compliance. Publishing is coordinated with careful crate ordering based on topological dependency graphs [.github/workflows/publish.yml:16-201]().

For comprehensive implementation details about the workflows, test matrix, auditing, and publishing process, please consult [CI/CD Workflows](#10.1).

Sources: [.github/workflows/test.yml:122-140](), [.github/workflows/publish.yml:16-201](), [.github/workflows/vulnerabilities.yml:18-131](), [.github/workflows/valgrind.yml:12-22](), [.github/workflows/test-gpu.yml:24-28](), [.github/workflows/dependencies.yml:30-55]()

---

## 10.2. xtask Build Tool

Burn leverages the `xtask` build automation tool offering a rich suite of commands to simplify developer workflows. This includes building, testing, code validation, documentation generation, and coverage reporting [contributor-book/src/getting-started/setting-up-the-environment.md:16-33](). It also supports context-sensitive operations, such as targeting std or no-std environments, and lets developers select backend devices dynamically via the `BURN_DEVICE` environment variable. The `cargo run-checks` alias invokes xtask commands for local validation, integrating seamlessly with CI [contributor-book/src/getting-started/setting-up-the-environment.md:16-33]().

**Diagram: Build Tool Execution Space**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        LocalChecks["LocalValidation"]
        TaskAlias["XtaskAliasResolution"]
        BookBuilding["DocumentationBuilding"]
    end

    subgraph "CodeEntitySpace"
        cfg_toml[".cargo/config.toml::alias.xtask"]
        xtask_bin["xtask"]
        xtask_books_cmd["xtask::books"]
    end

    LocalChecks --> cfg_toml
    cfg_toml --> xtask_bin
    BookBuilding --> xtask_books_cmd
```
Sources: [.cargo/config.toml:1-3](), [contributor-book/src/getting-started/setting-up-the-environment.md:16-33](), [contributor-book/src/getting-started/setting-up-the-environment.md:57-60]()

For an exhaustive command reference and usage scenarios, see [xtask Build Tool](#10.2).

---

## 10.3. Contributing Guide

Contributions to Burn are governed by explicit quality standards and best practices [CONTRIBUTING.md:98-105](). Contributors must comply with idiomatic Rust guidelines, maintain clear and thorough documentation [CONTRIBUTING.md:106-107](), and assume complete intellectual ownership of their code, including AI-assisted contributions [CONTRIBUTING.md:36-69](). The contributor documentation emphasizes small, focused PRs with comprehensive descriptions and testing [CONTRIBUTING.md:23-28](). Useful resources include the pull request template [.github/pull_request_template.md:1-33](), and editor configuration recommendations [contributor-book/src/getting-started/configuring-your-editor.md:1-36](). Common development pitfalls such as floating-point precision sensitivities are documented in the frequently encountered issues section [contributor-book/src/frequently-encountered-issues/issues-while-adding-ops.md:1-19]().

For detailed contribution process, ownership philosophy, and guidelines on adding new operations, refer to [Contributing Guide](#10.3).

Sources: [CONTRIBUTING.md:23-107](), [.github/pull_request_template.md:1-33](), [contributor-book/src/getting-started/configuring-your-editor.md:1-36](), [contributor-book/src/frequently-encountered-issues/issues-while-adding-ops.md:1-19]()

---

## 10.4. Backend Test Suite

The backend test suite located in the `burn-backend-tests` crate provides a comprehensive, shared testing infrastructure for validating tensor operations, automatic differentiation, kernel fusion, and quantization functionality across all supported backends. It utilizes parameterized tests to execute consistent validations and capture regressions, such as those involving transactions in tensor operations [crates/burn-backend-tests/tests/tensor/float/ops/transaction.rs:1-33](). The suite is also integrated with benchmarking tools to assess performance characteristics. The `AGENTS.md` file provides guidance on how to trace public API calls through bridge and dispatch layers to the backend implementation, considering autodiff, IR, fusion, and router paths [AGENTS.md:34-41]().

**Diagram: Backend Test Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TensorOps["TensorOperationsTesting"]
        Regression["TransactionAndOpRegression"]
        BackendTracing["BackendOperationTracing"]
    end

    subgraph "CodeEntitySpace"
        transaction_test["crates/burn-backend-tests/tests/tensor/float/ops/transaction.rs"]
        agents_md["AGENTS.md"]
    end

    TensorOps --> transaction_test
    Regression --> transaction_test
    BackendTracing --> agents_md
```
Sources: [crates/burn-backend-tests/tests/tensor/float/ops/transaction.rs:1-33](), [AGENTS.md:34-41]()

For additional details on test parameterization, benchmarks, and how to add new operation tests, see [Backend Test Suite](#10.4).

---

## 10.5. Profiling and Instrumentation

Burn provides a dedicated set of crates for profiling and instrumentation: `burn-instrument`, `burn-instrument-macros`, and `burn-instrument-report`. The `#[compute]` attribute allows developers to annotate code sections for performance measurement, enabling the collection of device-time metrics by model component [burn-book/src/changelog.md:9-11](). Observers, component trees, and fusion attribution are used to analyze performance, including peak/roofline analysis. These tools facilitate the generation of performance reports, which can be analyzed without a runtime, and include the measured cost of kernel launches [burn-book/src/changelog.md:11-13](). Enabling Burn's `instrument` feature allows profiling built-in layers without explicit annotations [burn-book/src/changelog.md:13-14]().

For detailed information on using these tools, including the `#[compute]` attribute, observers, and generating performance reports, refer to [Profiling and Instrumentation](#10.5).

Sources: [burn-book/src/changelog.md:9-14]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/audit.toml](.cargo/audit.toml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/combine-dependabot-prs.yml](.github/workflows/combine-dependabot-prs.yml)
- [.github/workflows/dependencies.yml](.github/workflows/dependencies.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/stale-pr.yml](.github/workflows/stale-pr.yml)
- [.github/workflows/test-gpu.yml](.github/workflows/test-gpu.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.github/workflows/valgrind.yml](.github/workflows/valgrind.yml)
- [.github/workflows/vulnerabilities.yml](.github/workflows/vulnerabilities.yml)
- [NOTICES.md](NOTICES.md)
- [contributor-book/src/getting-started/testing.md](contributor-book/src/getting-started/testing.md)
- [contributor-book/src/project-architecture/README.md](contributor-book/src/project-architecture/README.md)
- [contributor-book/src/project-architecture/module.md](contributor-book/src/project-architecture/module.md)
- [crates/burn-nn/src/loss/ctc.rs](crates/burn-nn/src/loss/ctc.rs)
- [crates/burn-nn/src/loss/kldiv.rs](crates/burn-nn/src/loss/kldiv.rs)
- [deny.toml](deny.toml)

</details>



This page documents the GitHub Actions workflows that govern testing, security scanning, dependency management, quality gates, and crate publishing for the Burn repository. All workflow definitions are located in `.github/workflows/` [.github/workflows/test.yml:1-189]().

Most workflows delegate to the `cargo xtask` automation tool for executing checks, builds, and tests. For detailed documentation on `xtask` commands and their implementation, see page [10.2](). For local development guidelines and pre-submission checklists, see page [10.3]().

Sources:  
[.github/workflows/test.yml:1-189](),  
[.github/workflows/test-gpu.yml:1-165](),  
[.github/workflows/publish.yml:1-201](),  
[.github/workflows/vulnerabilities.yml:1-131](),  
[.github/workflows/valgrind.yml:1-39](),  
[.github/workflows/dependencies.yml:1-55]()

---

## Workflow Overview

| Workflow File | Name | Trigger |
|---|---|---|
| `.github/workflows/test.yml` | `CI` | Push to `main`, pull request [.github/workflows/test.yml:3-28]() |
| `.github/workflows/test-gpu.yml` | `CI GPU` | `workflow_dispatch` only [.github/workflows/test-gpu.yml:3-10]() |
| `.github/workflows/publish.yml` | `publish` | Push of `v*` tag, `workflow_dispatch` [.github/workflows/publish.yml:3-13]() |
| `.github/workflows/vulnerabilities.yml` | `vulnerabilities` | Weekly (Wed), push of version tag [.github/workflows/vulnerabilities.yml:3-9]() |
| `.github/workflows/valgrind.yml` | `valgrind` | Weekly (Wed) [.github/workflows/valgrind.yml:3-6]() |
| `.github/workflows/dependencies.yml` | `dependencies` | Weekly (Tue), push of version tag [.github/workflows/dependencies.yml:3-9]() |

Sources:  
[.github/workflows/test.yml:1-28](),  
[.github/workflows/test-gpu.yml:1-10](),  
[.github/workflows/publish.yml:1-13](),  
[.github/workflows/vulnerabilities.yml:1-9](),  
[.github/workflows/valgrind.yml:1-6](),  
[.github/workflows/dependencies.yml:1-9]()

---

## CI Workflow (`test.yml`)

### Triggers and Concurrency

The `CI` workflow triggers on every push to the `main` branch and on every opened or synchronized pull request. It is configured with path filters to avoid triggering on changes to Markdown documentation or license files [.github/workflows/test.yml:3-28]().

Concurrency is controlled by grouping runs under `${{ github.workflow }}-${{ github.ref }}`, which causes any in-progress run for the same workflow and branch to be cancelled when a new one starts [.github/workflows/test.yml:46-48]().

### Environment Variables

| Variable | Value | Purpose |
|---|---|---|
| `RUST_PREVIOUS_VERSION` | `1.95.0` | Previous Rust version pinned for Minimum Supported Rust Version (MSRV) compatibility tests [.github/workflows/test.yml:36]() |
| `GRCOV_VERSION` | `0.8.19` | Version of the `grcov` coverage tool [.github/workflows/test.yml:43]() |
| `TEST_RELEASE_FLAG` | `--release` | Passed to `cargo xtask test` to instruct release mode testing [.github/workflows/test-gpu.yml:62]() |

Sources:  
[.github/workflows/test.yml:32-49](),  
[.github/workflows/test-gpu.yml:61-63]()

### Job Graph

The CI workflow consists of the following jobs in this order:

- `prepare-checks`: Prepares environment variables for downstream jobs [.github/workflows/test.yml:51-58]().
- `code-quality`: Runs audit, formatting, linting, and typo checks [.github/workflows/test.yml:63-94]().
- `documentation`: Builds and tests documentation [.github/workflows/test.yml:95-114]().
- `linux-std-tests`: Runs tests split by rust version and test shard groups (backend, crates, examples) [.github/workflows/test.yml:115-171]().
- `linux-prev-checks`: Validates compilation on the previous supported Rust version [.github/workflows/test.yml:172-189]().

Diagram: CI Job Dependency Graph
```mermaid
flowchart TD
    PC["prepare-checks"] --> CQ["code-quality"]
    PC --> DOC["documentation"]
    CQ --> LST["linux-std-tests"]
    PC --> LPC["linux-prev-checks"]
```

Sources:  
[.github/workflows/test.yml:51-189]()

### Job Details

#### `prepare-checks`

This job sets outputs including `RUST_PREVIOUS_VERSION` for use by dependent jobs [.github/workflows/test.yml:51-58]().

#### `code-quality`

Runs on Ubuntu 22.04 with stable Rust. It performs the following sequential tasks:

- **Audit**: Runs `cargo xtask check audit` which uses `cargo audit` to detect security vulnerabilities in dependencies [.github/workflows/test.yml:77-78]().
- **Format**: Validates code formatting using `cargo xtask check format`. It sets `TERM=xterm-256color` for proper color output in CI logs [.github/workflows/test.yml:80-86]().
- **Lint**: Runs `cargo xtask check --features burn/tracing lint` enabling backend instrumentation features for full lint coverage [.github/workflows/test.yml:88-90]().
- **Typos**: Runs an action for spell-checking code and comments [.github/workflows/test.yml:92-93]().

#### `documentation`

Runs on Ubuntu 22.04 stable Rust. It builds documentation using `cargo xtask doc build` and runs documentation tests with `cargo xtask doc tests` [.github/workflows/test.yml:96-114]().

#### `linux-std-tests`

This is the primary testing job with a matrix of test shard types (`backends`, `crates`, `crates-features`, `examples`) [.github/workflows/test.yml:115-125]():

- Environment variable `DISABLE_WGPU_SPIRV=1` disables WGPU SPIR-V compilation in tests [.github/workflows/test.yml:119]().
- `grcov` is installed only on stable builds to collect code coverage [.github/workflows/test.yml:139-145]().
- Tests are run via `cargo xtask` with appropriate flags to enable coverage, and passed the `--ci` flag with the test shard name [.github/workflows/test.yml:147-148]().
- After testing, `lcov.info` coverage files are generated and uploaded as artifacts named `coverage-linux-${{ matrix.ci_type }}` [.github/workflows/test.yml:150-170]().

Sources:  
[.github/workflows/test.yml:51-189]()

---

## GPU CI Workflow (`test-gpu.yml`)

### Overview

The GPU-focused CI workflow runs on-demand via `workflow_dispatch` with an optional pull request number input. The run name incorporates this PR number for traceability [.github/workflows/test-gpu.yml:1-13]().

### GCP Runner Setup

GPU tests run on ephemeral Google Cloud Platform (GCP) runner instances configured by environment variables [./.github/workflows/test-gpu.yml:25-60]():

| Variable | Value |
|---|---|
| `GCP_RUNNERS_IMAGE_FAMILY` | `tracel-ci-ubuntu-2404-amd64-nvidia` [.github/workflows/test-gpu.yml:28]() |
| `GCP_RUNNERS_MACHINE_TYPE` | `g2-standard-4` [.github/workflows/test-gpu.yml:29]() |
| `GCP_RUNNERS_ZONES_*` | Split zones across NA East, NA West, Europe, Middle East, and APAC [.github/workflows/test-gpu.yml:38-59]() |

Jobs declare unique `@id` labels based on the GitHub run to uniquely identify ephemeral runners and avoid conflicts [.github/workflows/test-gpu.yml:85-104]().

### GPU Test Jobs

| Job | `xtask` Test Target | GPU Environment Details |
|---|---|---|
| `linux-std-cuda-tests` | `gcp-cuda-runner` | Sets `LD_LIBRARY_PATH` to CUDA libraries [.github/workflows/test-gpu.yml:85-121]() |
| `linux-std-vulkan-tests` | `gcp-vulkan-runner` | Runs on Vulkan-enabled GCP runners [.github/workflows/test-gpu.yml:122-157]() |
| `linux-std-wgpu-tests` | `gcp-wgpu-runner` | Runs on WGPU-enabled GCP runners [.github/workflows/test-gpu.yml:158-192]() |

All jobs disable incremental compilation and Rust caching to suit ephemeral runner environments [.github/workflows/test-gpu.yml:105-109]().

Diagram: GCP GPU Infrastructure and Test Runners
```mermaid
flowchart TD
    subgraph GCP["GCP_Infrastructure"]
        Image["ImageFamily:tracel-ci-ubuntu-2404-amd64-nvidia"]
        Machine["MachineType:g2-standard-4"]
        Zones["Zones:NA_East_NA_West_Europe_APAC"]
    end

    PC["prepare-checks"] --> CUDA["linux-std-cuda-tests"]
    PC --> VULKAN["linux-std-vulkan-tests"]
    PC --> WGPU["linux-std-wgpu-tests"]

    CUDA -.-> Image
    CUDA -.-> Machine
    CUDA -.-> Zones
    VULKAN -.-> Image
    VULKAN -.-> Machine
    VULKAN -.-> Zones
    WGPU -.-> Image
    WGPU -.-> Machine
    WGPU -.-> Zones
```

Sources:  
[.github/workflows/test-gpu.yml:1-192]()

---

## Publish Workflow (`publish.yml`)

### Triggers

The crate publishing workflow triggers on:

- Git tags matching `v*` pushed to the repository [.github/workflows/publish.yml:4-6]().
- Manual dispatch (`workflow_dispatch`) with an optional `dry-run-only` boolean input, which runs the publishing steps without actually publishing to crates.io [.github/workflows/publish.yml:7-13]().

### Execution Model

Each crate that is published corresponds to a job which delegates to a shared `publish-crate.yml` composite workflow defined under the `tracel-ai/github-actions` organization at version `v12`. The crates.io API token is passed as a secret for authentication [.github/workflows/publish.yml:16-25]().

### Topological Ordering of Publishing

Jobs declare dependencies using `needs:` so that the crates are published respecting dependency order. This ensures libraries are published in a topological order required by Rust's crate dependency graph [.github/workflows/publish.yml:16-201]().

Diagram: Crate Publishing Topological Order
```mermaid
graph TD
    BurnStd["publish-burn-std"] --> BurnDataset["publish-burn-dataset"]
    BurnStd --> BurnBackend["publish-burn-backend"]
    BurnStd --> BurnTensor["publish-burn-tensor"]
    BurnBackend --> BurnTensor
    BurnDispatch["publish-burn-dispatch"] --> BurnTensor
    BurnBackendExtension["publish-burn-backend-extension"] --> BurnTensor
    BurnTensor --> BurnIr["publish-burn-ir"]
    BurnIr --> BurnFusion["publish-burn-fusion"]
    BurnTensor --> BurnFusion
    BurnStd --> BurnFusion
    BurnCore["publish-burn-core"] --> BurnNn["publish-burn-nn"]
    BurnCore --> BurnOptim["publish-burn-optim"]
    BurnCore --> BurnStore["publish-burn-store"]
    BurnNn --> BurnStore
    BurnOptim --> BurnRl["publish-burn-rl"]
    BurnCore --> BurnRl
    BurnIr --> BurnRouter["publish-burn-router"]
    BurnStd --> BurnRouter
    BurnBackend --> BurnRouter
    BurnFusion --> BurnRouter
    BurnRouter --> BurnLinalg["publish-burn-linalg"]
    BurnCubecl["publish-burn-cubecl"] --> BurnLinalg
    BurnFusion --> BurnLinalg
    BurnCore --> BurnLinalg
    BurnRouter --> BurnSignal["publish-burn-signal"]
    BurnCubecl --> BurnSignal
    BurnFusion --> BurnSignal
    BurnAutodiff["publish-burn-autodiff"] --> BurnSignal
    BurnFlex["publish-burn-flex"] --> BurnSignal
    BurnRemote["publish-burn-remote"] --> BurnSignal
    BurnCore --> BurnSignal
    BurnFusion --> BurnVision["publish-burn-vision"]
    BurnCubecl --> BurnVision
    BurnCore --> BurnVision
    BurnStore --> BurnVision
    BurnIr --> BurnCapture["publish-burn-capture"]
    BurnBackend --> BurnCapture
    BurnRouter --> BurnCapture
    BurnStd --> BurnCapture
    BurnEinsum["publish-burn-einsum"] --> BurnDerive["publish-burn-derive"]
    BurnEinsum --> BurnTensor
```

Sources:  
[.github/workflows/publish.yml:1-201]()

---

## Security and Quality Gates

### Vulnerability Scanning (`vulnerabilities.yml`)

Runs weekly on Wednesdays at 21:00 UTC and on pushes of version tags. All jobs run with the Rust nightly toolchain and install Mesa to support GPU compilation steps [.github/workflows/vulnerabilities.yml:1-9]().

The jobs include:

| Job | Tool | Purpose |
|---|---|---|
| `cargo-careful` | `cargo-careful` v0.4.10 | Detects undefined behavior via `cargo +nightly careful test` [.github/workflows/vulnerabilities.yml:18-43]() |
| `address-sanitizer` | LLVM AddressSanitizer | Detects memory errors using `-Zsanitizer=address` [.github/workflows/vulnerabilities.yml:45-65]() |
| `thread-sanitizer` | LLVM ThreadSanitizer | Detects threading data races using `-Zsanitizer=thread` [.github/workflows/vulnerabilities.yml:67-87]() |
| `memory-sanitizer` | LLVM MemorySanitizer | Detects uninitialized memory using `-Zsanitizer=memory` [.github/workflows/vulnerabilities.yml:89-109]() |
| `safe-stack` | LLVM SafeStack | Detects control flow integrity violations via `-Zsanitizer=safestack` [.github/workflows/vulnerabilities.yml:111-131]() |

### Valgrind Memory Checks (`valgrind.yml`)

Runs weekly on Wednesdays at 23:00 UTC on GCP-provisioned Ubuntu instances with 16 CPU cores and 100GB disk. It installs Valgrind and runs tests using `cargo test` with `CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_RUNNER` configured for full leak checks [.github/workflows/valgrind.yml:12-39]().

### Dependency, License, and Unused Code Checks (`dependencies.yml`)

Runs weekly on Tuesdays at 21:00 UTC and on version tag pushes [.github/workflows/dependencies.yml:1-9](). This workflow performs:

- `cargo audit` — Checks Rust dependencies for security vulnerabilities, opening issues automatically if any found on the main branch [.github/workflows/dependencies.yml:30-33]().
- `cargo-deny` — Checks for license compliance and banned sources using a matrix across `licenses` (non-fatal) and `bans sources` (fatal) rule sets. Configuration is defined in `.cargo/audit.toml` and `.github/workflows/dependencies.yml` [.github/workflows/dependencies.yml:35-38](), [.cargo/audit.toml:1-32]().
- `cargo-udeps` — Runs nightly Rust toolchain to detect unused dependencies across all targets [.github/workflows/dependencies.yml:40-55]().

The `.cargo/audit.toml` configures advisories to be ignored (such as unmaintained crates with no upgrade path) and enforces a severity threshold of "low" to catch even low-severity issues [.cargo/audit.toml:1-32]().

Sources:  
[.github/workflows/vulnerabilities.yml:1-131](),  
[.github/workflows/valgrind.yml:1-39](),  
[.github/workflows/dependencies.yml:1-55](),  
[.cargo/audit.toml:1-32]()

---

## Dependency Management & Dependabot

Dependabot is configured via `.github/dependabot.yml` to automatically keep GitHub Actions and Cargo dependencies up to date on a daily and weekly schedule [.github/dependabot.yml:1-21](). Automated PRs generated by Dependabot are combined using the `Combine Dependabot PRs` workflow (`combine-dependabot-prs.yml`), which runs every Monday or via manual dispatch [.github/workflows/combine-dependabot-prs.yml:1-21]().

Sources:  
[.github/dependabot.yml:1-21](),  
[.github/workflows/combine-dependabot-prs.yml:1-21]()

---

## Linkage of System Names to Code Artifacts

Diagram: Natural Language to Code Artifact Space for CI and Quality Gates
```mermaid
flowchart TD
    subgraph CI["CI Workflow"]
        CargoXtaskCheckAudit["cargo xtask check audit"] --> CargoAudit["cargo audit"]
        CargoXtaskCheckFormat["cargo xtask check format"] --> Rustfmt["rustfmt"]
        CargoXtaskCheckLint["cargo xtask check --features burn/tracing lint"] --> Clippy["clippy"]
    end

    subgraph Gates["Quality Gates"]
        CargoCarefulCmd["cargo +nightly careful test"] --> CargoCareful["cargo-careful"]
        ASan["address_sanitizer"] --> LLVMASan["LLVM AddressSanitizer"]
        TSan["thread_sanitizer"] --> LLVMTSan["LLVM ThreadSanitizer"]
        MSan["memory_sanitizer"] --> LLVMSan["LLVM MemorySanitizer"]
        ValgrindTool["valgrind"] --> ValgrindBin["valgrind tool"]
        CargoDeny["cargo_deny"] --> DenyBin["cargo-deny"]
        CargoUdeps["cargo_udeps"] --> UdepsBin["cargo-udeps"]
    end
```

Sources:  
[.github/workflows/test.yml:63-90](),  
[.github/workflows/vulnerabilities.yml:18-131](),  
[.github/workflows/valgrind.yml:30-39](),  
[.github/workflows/dependencies.yml:35-55]()

Diagram: Natural Language to Code Artifact Space for Publishing
```mermaid
flowchart TD
    subgraph Publish["Publish Workflow"]
        PublishStd["publish-burn-std"] --> CrateStd["burn-std"]
        PublishDataset["publish-burn-dataset"] --> CrateDataset["burn-dataset"]
        PublishCore["publish-burn-core"] --> CrateCore["burn-core"]
        PublishNn["publish-burn-nn"] --> CrateNn["burn-nn"]
        PublishRl["publish-burn-rl"] --> CrateRl["burn-rl"]
    end
```

Sources:  
[.github/workflows/publish.yml:16-201]()

---

## Summary

The Burn project uses a comprehensive CI/CD setup via GitHub Actions featuring:

- Matrix testing on multiple Rust versions and test shards [.github/workflows/test.yml:63-171]().
- GPU tests on ephemeral GCP runners for CUDA, Vulkan, and WGPU backends [.github/workflows/test-gpu.yml:1-192]().
- Quality gates including sanitizers (ASan, TSan, MSan), safe stack, valgrind, cargo-careful, cargo-udeps, and cargo-deny for license and source compliance [.github/workflows/vulnerabilities.yml:1-131](), [.github/workflows/valgrind.yml:1-39](), [.github/workflows/dependencies.yml:1-55]().
- Automated dependency vulnerability audits and detection of unused dependencies [.github/workflows/dependencies.yml:30-55](), [.cargo/audit.toml:1-32]().
- A topologically ordered publishing workflow ensuring that crates are published in correct dependency order [.github/workflows/publish.yml:1-201]().
- Integration with the `cargo xtask` utility for consistent local and CI automation [.github/workflows/test.yml:77-148]().

Sources:  
All cited files above.

---

# Page: xtask Build Tool

# xtask Build Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/burn-backend-tests/Cargo.toml](crates/burn-backend-tests/Cargo.toml)
- [crates/burn-core/Cargo.toml](crates/burn-core/Cargo.toml)
- [crates/burn-cubecl-fusion/Cargo.toml](crates/burn-cubecl-fusion/Cargo.toml)
- [crates/burn-cubecl/Cargo.toml](crates/burn-cubecl/Cargo.toml)
- [crates/burn-cubecl/src/kernel/attention/mod.rs](crates/burn-cubecl/src/kernel/attention/mod.rs)
- [crates/burn-dispatch/Cargo.toml](crates/burn-dispatch/Cargo.toml)
- [crates/burn-router/Cargo.toml](crates/burn-router/Cargo.toml)
- [crates/burn-tensor/Cargo.toml](crates/burn-tensor/Cargo.toml)
- [crates/burn/Cargo.toml](crates/burn/Cargo.toml)
- [crates/burn/src/lib.rs](crates/burn/src/lib.rs)
- [xtask/Cargo.toml](xtask/Cargo.toml)
- [xtask/src/commands/build.rs](xtask/src/commands/build.rs)
- [xtask/src/commands/doc.rs](xtask/src/commands/doc.rs)
- [xtask/src/commands/test.rs](xtask/src/commands/test.rs)
- [xtask/src/commands/validate.rs](xtask/src/commands/validate.rs)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



This page documents the `cargo xtask` build tool used in the Burn repository for local development tasks, including building, testing, validation, documentation generation, coverage reporting, cross-compilation targets, and performance benchmarking configuration. It covers workspace configuration, command dispatch mechanics, execution contexts (`std`/`no-std`), backend device selection via the `BURN_DEVICE` environment variable, and the pre-PR validation workflow. For CI/CD pipeline automation, see [10.1 CI/CD Workflows](). For contributing guidelines, see [10.3 Contributing Guide]().

---

## 1. Overview and Command Dispatch

Burn uses the `tracel-xtask` framework, packaged as a dedicated binary inside the `xtask/` crate with dependencies on utility modules for building, testing, validation, and coverage [xtask/Cargo.toml:1-22]().

The main entry point `xtask/src/main.rs::main()` parses command-line arguments using `clap` and dispatches actions through a central `Command` enum [xtask/src/main.rs:28-54](). Subcommands are mapped to specific handler modules under `xtask/src/commands/`. Common base operations are handled by delegating to `dispatch_base_commands` [xtask/src/main.rs:55-72]().

```mermaid
graph TD
    Main["xtask/src/main.rs::main"] --> Init["tracel_xtask::init_xtask::<Command>"]
    Init --> MatchCmd{"Command"}

    MatchCmd -->|"Command::Build(cmd)"| Build["xtask/src/commands/build.rs::handle_command"]
    MatchCmd -->|"Command::Test(cmd)"| Test["xtask/src/commands/test.rs::handle_backend_tests"]
    MatchCmd -->|"Command::Validate(cmd)"| Validate["xtask/src/commands/validate.rs::handle_command"]
    MatchCmd -->|"Command::Remote(cmd)"| Remote["xtask/src/commands/remote::handle_command"]
    MatchCmd -->|"Command::Doc(cmd)"| Doc["xtask/src/commands/doc.rs::handle_command"]
    MatchCmd -->|"Base Commands"| Base["xtask/src/main.rs::dispatch_base_commands"]
```

**Figure 1:** Command dispatch architecture mapping CLI command invocations to handler functions in `xtask/src/main.rs`.

Sources: `[xtask/src/main.rs:1-118]`, `[xtask/Cargo.toml:1-22]`

---

## 2. Execution Contexts and Target Management

All xtask commands support execution contexts provided via `args.context` [xtask/src/main.rs:82-84](). The supported contexts include:
- `Context::Std` – standard environment with standard library support enabled [xtask/src/commands/build.rs:108]().
- `Context::NoStd` – embedded or WASM-targeted environment without the standard library [xtask/src/commands/build.rs:19]().

When `Context::NoStd` is active, the framework provisions necessary compilation targets using `rustup_add_target` [xtask/src/main.rs:84-89]():
- `wasm32-unknown-unknown` (`WASM32_TARGET`) for browser and WASM runtimes [xtask/src/main.rs:10]()
- `thumbv7m-none-eabi` (`ARM_TARGET`) for ARM Cortex-M3 microcontrollers [xtask/src/main.rs:11]()
- `thumbv6m-none-eabi` (`ARM_NO_ATOMIC_PTR_TARGET`) for ARM Cortex-M0 microcontrollers lacking pointer-width atomics [xtask/src/main.rs:12]()

The constant `NO_STD_CRATES` explicitly lists workspace packages verified for no-std compliance, including `burn`, `burn-core`, `burn-dispatch`, `burn-tensor`, `burn-backend`, and others [xtask/src/main.rs:13-26]().

Sources: `[xtask/src/main.rs:1-118]`, `[xtask/src/commands/build.rs:19-106]`

---

## 3. Backend Test Orchestration and Device Selection

Backend testing is orchestrated in `xtask/src/commands/test.rs` via `handle_backend_tests` [xtask/src/commands/test.rs:69-189](). Hardware and software backends are defined by the `TestBackend` enum [xtask/src/commands/test.rs:45-60]():

```rust
pub(crate) enum TestBackend {
    Cuda,
    Metal,
    Vulkan,
    Wgpu,
    Rocm,
    Flex,
}
```

### Device Selection via `BURN_DEVICE`

Before spawning test processes, the environment variable `BURN_DEVICE` is set using `set_burn_device`, ensuring runtime backend selection routes operations correctly [xtask/src/commands/test.rs:62-67]().

```rust
fn set_burn_device(device: &str) {
    unsafe {
        std::env::set_var("BURN_DEVICE", device);
    }
}
```

```mermaid
graph TD
    TestCall["xtask/src/commands/test.rs::handle_backend_tests"] --> SetDev["xtask/src/commands/test.rs::set_burn_device"]
    SetDev --> FeatCheck{"TestBackend"}

    FeatCheck -->|"TestBackend::Cuda"| CudaFeat["Enable features: cuda"]
    FeatCheck -->|"TestBackend::Flex / Wgpu"| StdFeat["Enable features: backend, std, autotune"]

    CudaFeat --> RunTest["build_helpers::custom_crates_tests"]
    StdFeat --> RunTest
```

**Figure 2:** Backend test execution flow bridging natural language test configurations to code execution functions (`xtask/src/commands/test.rs::handle_backend_tests`).

Sources: `[xtask/src/commands/test.rs:45-190]`

---

## 4. Validation Pipeline (`validate` Command)

The validation command implemented in `xtask/src/commands/validate.rs::handle_command` executes pre-PR checks [xtask/src/commands/validate.rs:14-70](). Its main stages include:
1. **Static Checks:** Runs formatting, typo verification, `cargo audit` security checks, and clippy lints [xtask/src/commands/validate.rs:21-44]().
2. **No-Std Verification:** Executes backend-free checks across `NO_STD_CRATES` via `check_no_std` [xtask/src/commands/validate.rs:46,73-89]().
3. **Dependency Feature Isolation:** Runs `check_backend_features` to verify that workspace feature unification does not accidentally pull backend dependencies into core packages [xtask/src/commands/validate.rs:47,90-144]().
4. **Backend Test Suite Run:** Runs backend-specific tests under standard conditions using `TestCmdArgs` [xtask/src/commands/validate.rs:49-67]().

Sources: `[xtask/src/commands/validate.rs:1-144]`

---

## 5. Build, Documentation, and Benchmarks Configuration

### Build Command (`xtask/src/commands/build.rs`)
The build orchestrator handles building workspace members for standard and embedded contexts [xtask/src/commands/build.rs:14-149](). For `Context::NoStd`, it loops through target architectures (`Default`, `wasm32-unknown-unknown`, `thumbv7m-none-eabi`, `thumbv6m-none-eabi`), injecting `--cfg portable_atomic_unsafe_assume_single_core` or enabling `critical-section` features where necessary [xtask/src/commands/build.rs:19-106](). In standard mode (`Context::Std`), it supports CI exclusions via `BurnBuildCmdArgs` [xtask/src/commands/build.rs:108-129]().

### Documentation Command (`xtask/src/commands/doc.rs`)
The documentation command sets `BURN_DEVICE` to `"flex"` via `set_burn_device` so that doctests execute using a lightweight, portable CPU backend without requiring system GPU libraries [xtask/src/commands/doc.rs:1-41]().

### Benchmarks Configuration (`benchmarks.toml`)
The `benchmarks.toml` file defines the environment and specific benchmarks to be run, primarily for CI/CD performance testing on Google Cloud Platform (GCP) [benchmarks.toml:1-82](). It specifies:
- **Environment details**: `gcp_gpu_attached`, `gcp_image_family`, `gcp_machine_types`, and `gcp_zones` for GPU-accelerated instances [benchmarks.toml:1-50]().
- **Repository information**: `repo_full`, `rust_toolchain`, `rust_version` [benchmarks.toml:51-53]().
- **Burn-specific benchmark settings**:
    - `github_organization`, `github_repository`, `github_branch`, `github_workflow` for integration with GitHub Actions [benchmarks.toml:55-59]().
    - `backends`: Specifies which backends to benchmark, e.g., `"cuda-fusion"`, `"cuda"` [benchmarks.toml:60-62]().
    - `benches`: A list of specific benchmark groups to execute, such as `"autodiff"`, `"matmul"`, `"conv2d"`, `"transformer-encoder"` [benchmarks.toml:63-80]().
    - `dtypes`: Data types to use for benchmarks, e.g., `"f16"` [benchmarks.toml:81-82]().

Sources: `[xtask/src/commands/build.rs:1-149]`, `[xtask/src/commands/doc.rs:1-41]`, `[benchmarks.toml:1-83]`

---

## 6. Common Usage Reference

| Task | Command | Implementation Location |
| :--- | :--- | :--- |
| Full pre-PR validation | `cargo run-checks` | `xtask/src/commands/validate.rs::handle_command` [xtask/src/commands/validate.rs:14-69]() |
| Validation with custom backend | `cargo run-checks --backend cuda` | `BurnValidateCmdArgs` [xtask/src/commands/validate.rs:7-12]() |
| Build workspace (Standard) | `cargo xtask build` | `xtask/src/commands/build.rs::handle_command` [xtask/src/commands/build.rs:108-129]() |
| Build workspace (No-Std) | `cargo xtask build --context no-std` | `xtask/src/commands/build.rs::handle_command` [xtask/src/commands/build.rs:19-107]() |
| Run backend tests | `cargo xtask test --ci Backends` | `xtask/src/commands/test.rs::handle_backend_tests` [xtask/src/commands/test.rs:69-189]() |
| Build workspace documentation | `cargo xtask doc build` | `xtask/src/commands/doc.rs::handle_command` [xtask/src/commands/doc.rs:11-41]() |

Sources: `[xtask/src/commands/validate.rs:1-144]`, `[xtask/src/commands/build.rs:1-149]`, `[xtask/src/commands/test.rs:45-190]`, `[xtask/src/commands/doc.rs:1-41]`

---

## 7. Summary

The `xtask` tool centralizes Burn's local development operations, providing structured CLI commands for compilation, testing, cross-compilation target management, documentation generation, and rigorous pre-PR validation.

Sources: `[xtask/src/main.rs:1-118]`, `[xtask/src/commands/validate.rs:1-144]`

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/instructions/backend-ops.instructions.md](.github/instructions/backend-ops.instructions.md)
- [.github/instructions/design.instructions.md](.github/instructions/design.instructions.md)
- [.github/instructions/tests.instructions.md](.github/instructions/tests.instructions.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [burn-book/src/advanced/backend-extension/README.md](burn-book/src/advanced/backend-extension/README.md)
- [burn-book/src/advanced/backend-extension/custom-cubecl-kernel.md](burn-book/src/advanced/backend-extension/custom-cubecl-kernel.md)
- [burn-book/src/advanced/backend-extension/custom-wgpu-kernel.md](burn-book/src/advanced/backend-extension/custom-wgpu-kernel.md)
- [contributor-book/src/SUMMARY.md](contributor-book/src/SUMMARY.md)
- [contributor-book/src/frequently-encountered-issues/README.md](contributor-book/src/frequently-encountered-issues/README.md)
- [contributor-book/src/frequently-encountered-issues/issues-while-adding-ops.md](contributor-book/src/frequently-encountered-issues/issues-while-adding-ops.md)
- [contributor-book/src/getting-started/README.md](contributor-book/src/getting-started/README.md)
- [contributor-book/src/getting-started/configuring-your-editor.md](contributor-book/src/getting-started/configuring-your-editor.md)
- [contributor-book/src/getting-started/setting-up-the-environment.md](contributor-book/src/getting-started/setting-up-the-environment.md)
- [contributor-book/src/guides/README.md](contributor-book/src/guides/README.md)
- [contributor-book/src/guides/adding-a-new-operation-to-burn.md](contributor-book/src/guides/adding-a-new-operation-to-burn.md)
- [contributor-book/src/guides/submitting-examples.md](contributor-book/src/guides/submitting-examples.md)
- [contributor-book/src/project-architecture/backend.md](contributor-book/src/project-architecture/backend.md)
- [contributor-book/src/project-architecture/module-serialization.png](contributor-book/src/project-architecture/module-serialization.png)
- [contributor-book/src/project-architecture/serialization.md](contributor-book/src/project-architecture/serialization.md)
- [contributor-book/src/project-architecture/tensor.md](contributor-book/src/project-architecture/tensor.md)
- [crates/burn-autodiff/src/checkpoint/builder.rs](crates/burn-autodiff/src/checkpoint/builder.rs)
- [crates/burn-autodiff/src/checkpoint/strategy.rs](crates/burn-autodiff/src/checkpoint/strategy.rs)
- [crates/burn-autodiff/src/graph/requirement.rs](crates/burn-autodiff/src/graph/requirement.rs)
- [crates/burn-cubecl/src/template/base.rs](crates/burn-cubecl/src/template/base.rs)
- [crates/burn-tensor/src/tensor/api/extension.rs](crates/burn-tensor/src/tensor/api/extension.rs)
- [examples/custom-cubecl-kernel/examples/custom-cubecl-kernel.rs](examples/custom-cubecl-kernel/examples/custom-cubecl-kernel.rs)
- [examples/custom-cubecl-kernel/src/backward.rs](examples/custom-cubecl-kernel/src/backward.rs)
- [examples/custom-cubecl-kernel/src/forward.rs](examples/custom-cubecl-kernel/src/forward.rs)
- [examples/custom-cubecl-kernel/src/lib.rs](examples/custom-cubecl-kernel/src/lib.rs)
- [examples/custom-wgpu-kernel/examples/custom-wgpu-kernel.rs](examples/custom-wgpu-kernel/examples/custom-wgpu-kernel.rs)
- [examples/custom-wgpu-kernel/src/backward.rs](examples/custom-wgpu-kernel/src/backward.rs)
- [examples/custom-wgpu-kernel/src/forward.rs](examples/custom-wgpu-kernel/src/forward.rs)
- [examples/custom-wgpu-kernel/src/lib.rs](examples/custom-wgpu-kernel/src/lib.rs)
- [examples/import-model-weights/README.md](examples/import-model-weights/README.md)

</details>



This page serves as the comprehensive contributing guide for the Burn deep learning framework. Its purpose is to outline the end-to-end contribution workflow, local environment setup, editor configurations, architectural guardrails, pull request standards (including AI-assisted development policies and changelog updates), and a technical walkthrough on adding new tensor operations.

Sources: [CONTRIBUTING.md:1-135](), [.github/pull_request_template.md:1-35](), [AGENTS.md:1-108]()

## Contribution Workflow and Policies

The contribution lifecycle proceeds from identifying work through issue tracking, local environment preparation, validation via `cargo run-checks`, pull request submission adhering to Conventional Commits, and maintainer review.

Title: "Contribution Process Flow"
```mermaid
graph TB
    Start["ContributorIdentifiesWork"]
    Issue["CheckExistingIssues<br/>github.com/tracel-ai/burn/issues"]
    NewIssue["OpenNewIssue<br/>DiscussApproach"]
    GoodFirst["good first issue label"]
    ReadDocs["ReadContributorBook<br/>contributor-book/src/SUMMARY.md"]
    LocalDev["LocalDevelopment"]
    RunChecks["cargo run-checks"]
    OpenPR["OpenPullRequest<br/>Use pull_request_template.md"]
    CIRuns["CIValidationRuns"]
    Review["MaintainerReview"]
    Feedback["AddressFeedback"]
    Merge["PRMerged"]
    Stale["StaleAfter14Days"]
    
    Start --> Issue
    Issue -->|Found| ReadDocs
    Issue -->|Not Found| NewIssue
    NewIssue --> ReadDocs
    Issue -.->|New Contributors| GoodFirst
    ReadDocs --> LocalDev
    LocalDev --> RunChecks
    RunChecks -->|Pass| OpenPR
    RunChecks -->|Fail| LocalDev
    OpenPR --> CIRuns
    CIRuns --> Review
    Review -->|Changes Requested| Feedback
    Feedback --> RunChecks
    Review -->|Approved| Merge
    Feedback -.->|No Response| Stale
```
Sources: [CONTRIBUTING.md:1-120](), [.github/pull_request_template.md:1-35]()

### Pull Request Checklist and Templates
Every pull request must fulfill the requirements listed in the pull request template [.github/pull_request_template.md:1-35]():
- Review and understand all changes in the PR [.github/pull_request_template.md:5]().
- Execute `cargo run-checks` successfully [.github/pull_request_template.md:6]().
- Keep the book documentation up to date with code changes [.github/pull_request_template.md:7]().
- Add or update changelog entries under `Unreleased` in `burn-book/src/changelog.md` for user-visible changes [CONTRIBUTING.md:112-118](), [.github/pull_request_template.md:8-9]().

### Pull Request Titles and Commit Messages
PR titles and commits must follow [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) using the format `type(scope): description` [CONTRIBUTING.md:38-39](). Breaking changes relative to the latest official release require an exclamation mark (`!`) before the colon and a detailed migration explanation in the description [CONTRIBUTING.md:41-43]().

### Change Ownership and AI Assistance
**PR authors must understand, justify, and explain every change they propose** [CONTRIBUTING.md:50-52](). When using LLMs or AI tools:
- Read and verify every generated line [CONTRIBUTING.md:65]().
- Review code for correctness and style consistency [CONTRIBUTING.md:66]().
- Test changes locally and confirm they work as intended [CONTRIBUTING.md:67]().
- Disclose AI tool usage in the PR template's AI Usage section while omitting AI co-author trailers from commit messages [CONTRIBUTING.md:72-81]().

Sources: [CONTRIBUTING.md:1-85](), [.github/pull_request_template.md:1-35]()

## Environment Setup and Local Validation

Development environments require standard Rust toolchains alongside `xtask` integration aliases defined in `.cargo/config.toml` [.cargo/config.toml:1-3]().

### Local Checks and Testing
The core validation command is executed via cargo:
```bash
cargo run-checks
```
This invokes `xtask validate`, running formatting checks, typo checks, dependency audits (`cargo audit`), workspace Clippy lints, host `no-std` compilation checks, and backend tests in release mode using the `Flex` backend [contributor-book/src/getting-started/setting-up-the-environment.md:17-28](). To target alternative backends, use:
```bash
cargo run-checks --backend <backend>
```

Book documentation can be built or served locally via `xtask`:
```bash
cargo xtask books burn build
cargo xtask books contributor build
```

Sources: [.cargo/config.toml:1-3](), [contributor-book/src/getting-started/setting-up-the-environment.md:1-85]()

## Code Quality Standards and Architecture Guardrails

Contributions must adhere to rigid quality guidelines and architectural rules [CONTRIBUTING.md:97-135](), [AGENTS.md:33-108]():
- **Idiomatic Rust**: Follow existing patterns and structures across crates [CONTRIBUTING.md:100]().
- **Minimal Dependencies**: Do not introduce new crates without discussion [CONTRIBUTING.md:101]().
- **Documentation**: Document public APIs. Non-trivial logic should have comments explaining *why*, not just *what* [CONTRIBUTING.md:102]().
- **Testing**: Bug fixes must include a regression test [CONTRIBUTING.md:104]().
- **Changelog Updates**: User-visible changes must be recorded under `Unreleased` in `burn-book/src/changelog.md` within the same PR [CONTRIBUTING.md:112-118]().
- **Backend Traits**: Backend trait methods should be required rather than adding `unimplemented!()` defaults [AGENTS.md:50]().
- **Input Validation**: Validate user input at the `burn-tensor` API boundary with `check!(TensorCheck::...)`, naming the operation and offending values [AGENTS.md:48-49]().
- **Dtype Handling**: Derive dtypes and epsilons from the input (`FloatDType::finfo`) instead of hardcoding `f32` or `i64` [AGENTS.md:51-52]().
- **Avoid Host Synchronization**: Avoid host synchronization (`into_data`, `into_scalar`) in forward passes, losses, and metrics [AGENTS.md:53]().

Sources: [CONTRIBUTING.md:97-135](), [AGENTS.md:33-108]()

## Editor Configuration

### VSCode Setup
Recommended extensions for development in Visual Studio Code [contributor-book/src/getting-started/configuring-your-editor.md:6-17]():
- `rust-lang.rust-analyzer`
- `tamasfe.even-better-toml`
- `fill-labs.dependi`
- `vadimcn.vscode-lldb`

### Debugger Configuration
To configure debugging [contributor-book/src/getting-started/configuring-your-editor.md:21-27]():
1. Execute `LLDB: Generate Launch Configurations from Cargo.toml` via the Command Palette to generate `.vscode/launch.json`.
2. Update the root `Cargo.toml` setting `debug = 0` to `debug = true` when actively debugging with breakpoints.

Sources: [contributor-book/src/getting-started/configuring-your-editor.md:1-35]()

## Technical Guide: Adding a New Operation

Implementing a new tensor operation touches the public API, bridge layers, backend dispatch contracts, and backend decorators (`Autodiff`, `IR`, `Fusion`, `Router`).

### 1. Scope and Location
General-purpose operations reside in `crates/burn-tensor`, while domain-specific primitives belong in specialized crates such as `crates/burn-vision`, `crates/burn-linalg`, or `crates/burn-signal` [contributor-book/src/guides/adding-a-new-operation-to-burn.md:4-13]().

### 2. Public Tensor API and Bridge
Add the method to the appropriate file in `crates/burn-tensor/src/tensor/api` (e.g., `base.rs`, `numeric.rs`, `float.rs`, `int.rs`, `bool.rs`) [contributor-book/src/guides/adding-a-new-operation-to-burn.md:29-31](). Keep generic method bodies thin, routing through a non-generic `*_impl` helper and corresponding kind operations in `crates/burn-tensor/src/bridge/ops` [contributor-book/src/guides/adding-a-new-operation-to-burn.md:35-37]().

Title: "Operation Propagation from Natural Language to Code Entities"
```mermaid
graph TD
    UserOp["Tensor::powf"]
    TensorApiModule["crates/burn-tensor/src/tensor/api/numeric.rs"]
    BridgeOps["crates/burn-tensor/src/bridge/ops"]
    DispatchOps["crates/burn-dispatch/src/ops"]
    BackendOps["crates/burn-backend/src/backend/ops"]
    
    UserOp --> TensorApiModule
    TensorApiModule --> BridgeOps
    BridgeOps --> DispatchOps
    DispatchOps --> BackendOps
```
Sources: [contributor-book/src/guides/adding-a-new-operation-to-burn.md:27-38]()

### 3. Backend Contract and Dispatch
Define the primitive operation in the relevant trait under `crates/burn-backend/src/backend/ops` [contributor-book/src/guides/adding-a-new-operation-to-burn.md:41-43](). Forwarding is added in `crates/burn-dispatch/src/ops` using `#[backend_dispatch]` or `#[backend_dispatch(skip)]` [contributor-book/src/guides/adding-a-new-operation-to-burn.md:47-50]().

Title: "Backend and Decorator Integration Mapping"
```mermaid
graph TD
    PrimOp["FloatTensorOps"]
    AutodiffDec["crates/burn-autodiff/src/ops"]
    IrRep["crates/burn-ir/src/operation.rs"]
    FusionDec["crates/burn-fusion/src/ops"]
    RouterDec["crates/burn-router/src/ops"]
    
    PrimOp --> AutodiffDec
    PrimOp --> IrRep
    IrRep --> FusionDec
    IrRep --> RouterDec
```
Sources: [contributor-book/src/guides/adding-a-new-operation-to-burn.md:40-78]()

Additional integration points:
- **Autodiff**: Implement the derivative in `crates/burn-autodiff/src/ops` [contributor-book/src/guides/adding-a-new-operation-to-burn.md:63-65](). An example of a custom backward pass is found in [examples/custom-wgpu-kernel/src/backward.rs:22-141]().
- **IR**: Add the representation under `crates/burn-ir/src/operation.rs` [contributor-book/src/guides/adding-a-new-operation-to-burn.md:67-68]().
- **Fusion**: Record the operation in `crates/burn-fusion/src/ops` [contributor-book/src/guides/adding-a-new-operation-to-burn.md:68-70]().
- **Router**: Record the operation in `crates/burn-router/src/ops` and add execution to `TensorInterpreter` in `crates/burn-router/src/interpreter.rs` [contributor-book/src/guides/adding-a-new-operation-to-burn.md:71-73]().

Sources: [contributor-book/src/guides/adding-a-new-operation-to-burn.md:40-78](), [examples/custom-wgpu-kernel/src/backward.rs:22-141]()

### 4. Concrete Backends and Custom Kernels
Implement the operation on concrete backends such as `CubeBackend` [contributor-book/src/guides/adding-a-new-operation-to-burn.md:56-59](). Custom kernels can be integrated using `burn-backend-extension` and `KernelSource` implementations [burn-book/src/advanced/backend-extension/custom-wgpu-kernel.md:12-46](), [examples/custom-wgpu-kernel/src/forward.rs:25-46](). The `#[backend_extension]` macro registers a trait with runtime dispatch, allowing custom operations to be defined and implemented for specific backends [burn-book/src/advanced/backend-extension/README.md:23-24](). This macro also supports `Autodiff` and `Fusion` selectors for automatic routing and lazy registration [burn-book/src/advanced/backend-extension/README.md:60-61]().

Sources: [contributor-book/src/guides/adding-a-new-operation-to-burn.md:56-59](), [examples/custom-wgpu-kernel/src/forward.rs:25-46](), [burn-book/src/advanced/backend-extension/custom-wgpu-kernel.md:12-46](), [burn-book/src/advanced/backend-extension/README.md:23-24](), [burn-book/src/advanced/backend-extension/README.md:60-61]()

### 5. Tests and Documentation
Add forward and backward test coverage to `burn-backend-tests` verifying shapes, values, broadcasting, and dtypes [contributor-book/src/guides/adding-a-new-operation-to-burn.md:84-88](). Update the Burn Book if the operation introduces user-facing workflows [contributor-book/src/guides/adding-a-new-operation-to-burn.md:89-92]().

Sources: [contributor-book/src/guides/adding-a-new-operation-to-burn.md:83-92]()

---

# Page: Backend Test Suite

# Backend Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/burn-backend-tests/tests/autodiff/mod.rs](crates/burn-backend-tests/tests/autodiff/mod.rs)
- [crates/burn-backend-tests/tests/autodiff/relu.rs](crates/burn-backend-tests/tests/autodiff/relu.rs)
- [crates/burn-backend-tests/tests/cubecl/collective_skip.rs](crates/burn-backend-tests/tests/cubecl/collective_skip.rs)
- [crates/burn-backend-tests/tests/cubecl/interpolate_nearest.rs](crates/burn-backend-tests/tests/cubecl/interpolate_nearest.rs)
- [crates/burn-backend-tests/tests/cubecl/matmul.rs](crates/burn-backend-tests/tests/cubecl/matmul.rs)
- [crates/burn-backend-tests/tests/cubecl/mod.rs](crates/burn-backend-tests/tests/cubecl/mod.rs)
- [crates/burn-backend-tests/tests/cubecl/scatter_nd.rs](crates/burn-backend-tests/tests/cubecl/scatter_nd.rs)
- [crates/burn-backend-tests/tests/tensor/bool/ops/comparison.rs](crates/burn-backend-tests/tests/tensor/bool/ops/comparison.rs)
- [crates/burn-backend-tests/tests/tensor/bool/ops/expand.rs](crates/burn-backend-tests/tests/tensor/bool/ops/expand.rs)
- [crates/burn-backend-tests/tests/tensor/bool/ops/gather_scatter_nd.rs](crates/burn-backend-tests/tests/tensor/bool/ops/gather_scatter_nd.rs)
- [crates/burn-backend-tests/tests/tensor/bool/ops/logical.rs](crates/burn-backend-tests/tests/tensor/bool/ops/logical.rs)
- [crates/burn-backend-tests/tests/tensor/bool/ops/mod.rs](crates/burn-backend-tests/tests/tensor/bool/ops/mod.rs)
- [crates/burn-backend-tests/tests/tensor/float/activation/gelu.rs](crates/burn-backend-tests/tests/tensor/float/activation/gelu.rs)
- [crates/burn-backend-tests/tests/tensor/float/activation/leaky_relu.rs](crates/burn-backend-tests/tests/tensor/float/activation/leaky_relu.rs)
- [crates/burn-backend-tests/tests/tensor/float/activation/relu.rs](crates/burn-backend-tests/tests/tensor/float/activation/relu.rs)
- [crates/burn-backend-tests/tests/tensor/float/activation/sigmoid.rs](crates/burn-backend-tests/tests/tensor/float/activation/sigmoid.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/abs.rs](crates/burn-backend-tests/tests/tensor/float/ops/abs.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/clamp.rs](crates/burn-backend-tests/tests/tensor/float/ops/clamp.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/mod.rs](crates/burn-backend-tests/tests/tensor/float/ops/mod.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/recip.rs](crates/burn-backend-tests/tests/tensor/float/ops/recip.rs)
- [crates/burn-backend-tests/tests/tensor/int/ops/remainder.rs](crates/burn-backend-tests/tests/tensor/int/ops/remainder.rs)
- [crates/burn-cubecl/src/kernel/clamp.rs](crates/burn-cubecl/src/kernel/clamp.rs)
- [crates/burn-cubecl/src/kernel/index/gather_nd.rs](crates/burn-cubecl/src/kernel/index/gather_nd.rs)
- [crates/burn-cubecl/src/kernel/index/scatter_nd.rs](crates/burn-cubecl/src/kernel/index/scatter_nd.rs)

</details>



The `burn-backend-tests` crate (`crates/burn-backend-tests`) serves as the core testing and benchmarking hub for the Burn deep learning framework [crates/burn-backend-tests/Cargo.toml:4](). Its primary scope is verifying that all backend implementations consistently adhere to Burn's correctness, numerical precision, and performance standards across floating-point, integer, boolean data types, automatic differentiation, operation fusion, and quantization features.

---

## 1. Crate Architecture and Feature Flags

The crate is structured as a parameterized test suite using Cargo feature flags to selectively compile and execute tests against specific backends and optional subsystems (`cube`, `fusion`, `quantization`, `autotune`, etc.).

**Diagram: Crate Architecture and Feature Flags Mapping to Code Entities**
```mermaid
graph TD
    CargoToml["Cargo.toml"] --> FeatCube["Feature cube"]
    CargoToml --> FeatFusion["Feature fusion"]
    CargoToml --> FeatQuant["Feature quantization"]
    CargoToml --> FeatBackends["Feature backends"]

    FeatCube --> BurnCubeclFusion["burn-cubecl-fusion"]
    FeatFusion --> BurnFusion["burn-fusion"]
    FeatQuant --> BurnTensor["burn-tensor"]
    FeatBackends --> BurnBackend["burn-backend"]
```
Sources: [crates/burn-backend-tests/Cargo.toml:1-181]()

---

## 2. Test Suite Layout and Organization

The test suite organizes tests under `tests/` by operational domains:
- **Data types**: `float/ops/`, `int/ops/`, `bool/ops/`
- **Modules and Attention**: `tensor/float/module/attention.rs`
- **Autodiff**: Tests verifying gradient computation correctness across modules ([crates/burn-backend-tests/tests/autodiff/mod.rs:1-92]())
- **Fusion**: Tests for operation fusion, shape propagation, and stream execution
- **CubeCL GPU Backends**: Specialized GPU kernel tests ([crates/burn-backend-tests/tests/cubecl/mod.rs:1-35]())
- **Memory Cleaning**: Leak detection and handle cleanup tests

**Diagram: Test Directory Layout Mapping to Code Modules**
```mermaid
graph TD
    TestsDir["tests"] --> TensorDir["tensor"]
    TestsDir --> CubeclDir["cubecl"]
    TestsDir --> AutodiffDir["autodiff"]

    TensorDir --> FloatOps["float/ops"]
    TensorDir --> IntOps["int/ops"]
    TensorDir --> BoolOps["bool/ops"]

    FloatOps --> AbsFloat["abs.rs"]
    FloatOps --> ClampOpFloat["clamp.rs"]
    FloatOps --> RecipFloat["recip.rs"]

    IntOps --> RemainderOpInt["remainder.rs"]

    BoolOps --> GatherScatterNdBool["gather_scatter_nd.rs"]
    BoolOps --> LogicalBool["logical.rs"]

    AutodiffDir --> AbsAutodiff["abs.rs"]
    AutodiffDir --> ReluAutodiff["relu.rs"]

    CubeclDir --> MatmulFile["matmul.rs"]
    CubeclDir --> ScatterNdCubecl["scatter_nd.rs"]
    CubeclDir --> InterpolateNearestCubecl["interpolate_nearest.rs"]
```
Sources: [crates/burn-backend-tests/tests/autodiff/mod.rs:1-92](), [crates/burn-backend-tests/tests/tensor/float/ops/mod.rs:1-137](), [crates/burn-backend-tests/tests/tensor/int/ops/remainder.rs:1-58](), [crates/burn-backend-tests/tests/tensor/bool/ops/mod.rs:1-29](), [crates/burn-backend-tests/tests/cubecl/mod.rs:1-35]()

---

## 3. Reference Testing and Validation Methodology

To guarantee numerical accuracy across diverse execution engines, the test suite executes operations on target backends (e.g., `Cube` via `burn-cubecl` or `Flex` via `burn-flex`) and asserts correctness against expected tensor values using `TensorData::assert_eq`. Floating-point comparisons use tolerance parameters to manage hardware-specific precision profiles, including special edge cases like NaN propagation ([crates/burn-backend-tests/tests/tensor/float/ops/clamp.rs:85-104](), [crates/burn-backend-tests/tests/tensor/float/activation/relu.rs:27-37]()).

**Sequence Diagram: Multi-backend Validation Flow**
```mermaid
sequenceDiagram
    participant TestSuite as "clamp.rs"
    participant TargetTensor as "TestTensor"
    participant Device as "Default::default()"

    TestSuite->>TargetTensor: "Initialize input tensor from_data"
    TestSuite->>Device: "Resolve execution device"
    TestSuite->>TargetTensor: "Execute operation clamp_min/clamp_max/clamp"
    TargetTensor-->>TestSuite: "Output TensorPrimitive"
    TestSuite->>TestSuite: "Assert equality against TensorData::assert_eq"
```
Sources: [crates/burn-backend-tests/tests/tensor/float/ops/clamp.rs:4-15](), [crates/burn-backend-tests/tests/tensor/float/ops/clamp.rs:85-104](), [crates/burn-backend-tests/tests/tensor/float/activation/relu.rs:27-37]()

---

## 4. Complex Operation Testing, Fusion, and Memory Management

Specialized test subsuites target complex features:
- **Indexing & Scatter/Gather**: `gather_scatter_nd` operations are tested for boolean tensors, including `Assign`, `Add`, `Max`, `Mul`, and `Min` update operations, and handling of repeated targets and strided data ([crates/burn-backend-tests/tests/tensor/bool/ops/gather_scatter_nd.rs:32-171]()). CubeCL kernels for `scatter_nd` are defined in [crates/burn-cubecl/src/kernel/index/scatter_nd.rs:84-114]() and `gather_nd` in [crates/burn-cubecl/src/kernel/index/gather_nd.rs:1-100]().
- **CubeCL Kernels**: Specialized GPU primitives are verified, including clamp kernels such as `clamp_float` and `clamp_int` defined in [crates/burn-cubecl/src/kernel/clamp.rs:17-71]() to handle clamping operations and NaN propagation for floats. Matrix multiplication tests cover various scenarios like transposed operands and tall matrices ([crates/burn-backend-tests/tests/cubecl/matmul.rs:5-124]()). Distributed collectives are verified with skip guards in [crates/burn-backend-tests/tests/cubecl/collective_skip.rs:1-58]().
- **Operation Fusion**: Verifies that composite kernels correctly fuse and calculate accurate outputs (e.g., vectorized clamp operations in [crates/burn-backend-tests/tests/tensor/float/ops/clamp.rs:198-209]()).
- **Autodiff**: Tests in `crates/burn-backend-tests/tests/autodiff/` ensure that gradients are correctly computed for operations like `relu` ([crates/burn-backend-tests/tests/autodiff/relu.rs:1-20]()) and `abs` ([crates/burn-backend-tests/tests/autodiff/abs.rs:1-19]()).

Sources: [crates/burn-backend-tests/tests/tensor/bool/ops/gather_scatter_nd.rs:32-171](), [crates/burn-cubecl/src/kernel/index/scatter_nd.rs:84-114](), [crates/burn-cubecl/src/kernel/index/gather_nd.rs:1-100](), [crates/burn-cubecl/src/kernel/clamp.rs:17-71](), [crates/burn-backend-tests/tests/cubecl/matmul.rs:5-124](), [crates/burn-backend-tests/tests/tensor/float/ops/clamp.rs:198-209](), [crates/burn-backend-tests/tests/autodiff/relu.rs:1-20](), [crates/burn-backend-tests/tests/autodiff/abs.rs:1-19](), [crates/burn-backend-tests/tests/cubecl/collective_skip.rs:1-58]()

---

## 5. Performance Benchmarking Subsystem

The crate integrates the `divan` benchmarking framework to track performance regressions across iterations [crates/burn-backend-tests/Cargo.toml:99](). Benchmarks are declared as separate binaries in Cargo covering attention mechanisms, binary element-wise ops, matrix multiplications, convolutions, reductions, quantization, and slicing/gather/scatter throughput.

Sources: [crates/burn-backend-tests/Cargo.toml:99-181]()

---

## 6. Adding New Operation Tests

When introducing a new tensor operation, developers must add test coverage to `burn-backend-tests`:
1. Choose the target folder under `tests/tensor/float/ops/`, `int/ops/`, or `bool/ops/`.
2. Write parameterized test cases using `TestTensor` and `TestTensorInt` [crates/burn-backend-tests/tests/tensor/float/ops/clamp.rs:9-10]().
3. Declare submodules in parent `mod.rs` files ([crates/burn-backend-tests/tests/autodiff/mod.rs:1-92](), [crates/burn-backend-tests/tests/tensor/float/ops/mod.rs:1-137](), [crates/burn-backend-tests/tests/tensor/bool/ops/mod.rs:1-29](), [crates/burn-backend-tests/tests/cubecl/mod.rs:1-35]()).
4. For operations involving automatic differentiation, add tests to the `tests/autodiff/` directory, ensuring gradients are correctly computed ([crates/burn-backend-tests/tests/autodiff/relu.rs:1-20]()).
5. For CubeCL-specific kernels, add tests under appropriate kernel test modules, such as `crates/burn-backend-tests/tests/cubecl/matmul.rs` for matrix multiplication.
6. Run validation across backends using Cargo feature flags.

Sources: [crates/burn-backend-tests/tests/autodiff/mod.rs:1-92](), [crates/burn-backend-tests/tests/tensor/float/ops/clamp.rs:9-10](), [crates/burn-backend-tests/tests/autodiff/relu.rs:1-20](), [crates/burn-backend-tests/tests/tensor/float/ops/mod.rs:1-137](), [crates/burn-backend-tests/tests/tensor/bool/ops/mod.rs:1-29](), [crates/burn-backend-tests/tests/cubecl/mod.rs:1-35]()

---

## Glossary of Key Code Entities

| Entity | Description | Location |
|---|---|---|
| `burn-backend-tests` crate | Main test suite and benchmark crate | `crates/burn-backend-tests/` |
| `TestTensor` | Backend-parameterized tensor type alias in tests | Defined per-test via feature flags |
| `TestTensorInt` | Backend-parameterized integer tensor type alias in tests | Defined per-test via feature flags |
| `IndexingUpdateOp` | Enum defining update operations for `select_assign` and `scatter` | `burn_tensor::IndexingUpdateOp` |
| `clamp_float` | CubeCL kernel for clamping float tensors | `crates/burn-cubecl/src/kernel/clamp.rs:18-42` |
| `clamp_int` | CubeCL kernel for clamping integer tensors | `crates/burn-cubecl/src/kernel/clamp.rs:45-71` |
| `scatter_nd_kernel` | CubeCL kernel for scatter_nd operations | `crates/burn-cubecl/src/kernel/index/scatter_nd.rs:84-114` |
| `gather_nd_kernel` | CubeCL kernel for gather_nd operations | `crates/burn-cubecl/src/kernel/index/gather_nd.rs:1-100` |

Sources: [crates/burn-backend-tests/](), [crates/burn-tensor/](), [crates/burn-cubecl/src/kernel/clamp.rs:18-71](), [crates/burn-cubecl/src/kernel/index/scatter_nd.rs:84-114](), [crates/burn-cubecl/src/kernel/index/gather_nd.rs:1-100]()

---

# Page: Profiling and Instrumentation

# Profiling and Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burn-book/src/performance/profiling.md](burn-book/src/performance/profiling.md)
- [crates/burn-instrument-macros/src/compute.rs](crates/burn-instrument-macros/src/compute.rs)
- [crates/burn-instrument-macros/src/lib.rs](crates/burn-instrument-macros/src/lib.rs)
- [crates/burn-instrument-report/src/comparison.rs](crates/burn-instrument-report/src/comparison.rs)
- [crates/burn-instrument-report/src/reading.rs](crates/burn-instrument-report/src/reading.rs)
- [crates/burn-instrument-report/src/report/table/base.rs](crates/burn-instrument-report/src/report/table/base.rs)
- [crates/burn-instrument-report/src/report/table/mod.rs](crates/burn-instrument-report/src/report/table/mod.rs)
- [crates/burn-instrument-report/src/report/tests.rs](crates/burn-instrument-report/src/report/tests.rs)
- [crates/burn-instrument/src/bounds.rs](crates/burn-instrument/src/bounds.rs)
- [crates/burn-instrument/src/breakdown/base.rs](crates/burn-instrument/src/breakdown/base.rs)
- [crates/burn-instrument/src/breakdown/file.rs](crates/burn-instrument/src/breakdown/file.rs)
- [crates/burn-instrument/src/instrument/base.rs](crates/burn-instrument/src/instrument/base.rs)
- [crates/burn-instrument/src/instrument/component_tree.rs](crates/burn-instrument/src/instrument/component_tree.rs)
- [crates/burn-instrument/src/instrument/cursor.rs](crates/burn-instrument/src/instrument/cursor.rs)
- [crates/burn-instrument/src/instrument/recorder.rs](crates/burn-instrument/src/instrument/recorder.rs)
- [crates/burn-instrument/src/instrument/watching.rs](crates/burn-instrument/src/instrument/watching.rs)
- [crates/burn-instrument/src/lib.rs](crates/burn-instrument/src/lib.rs)
- [crates/burn-instrument/src/observed.rs](crates/burn-instrument/src/observed.rs)
- [crates/burn-instrument/src/observer.rs](crates/burn-instrument/src/observer.rs)
- [crates/burn-instrument/tests/fusion_attribution.rs](crates/burn-instrument/tests/fusion_attribution.rs)
- [crates/burn-nn/src/modules/embedding.rs](crates/burn-nn/src/modules/embedding.rs)
- [crates/burn-nn/src/modules/linear.rs](crates/burn-nn/src/modules/linear.rs)
- [crates/burn-nn/src/modules/norm/instance.rs](crates/burn-nn/src/modules/norm/instance.rs)
- [examples/text-classification/examples/profile.rs](examples/text-classification/examples/profile.rs)

</details>



This page details Burn's profiling and instrumentation capabilities, provided by the `burn-instrument`, `burn-instrument-macros`, and `burn-instrument-report` crates. These tools allow developers to measure where a model's device time goes component-by-component, identify bottlenecks, analyze hardware utilization via peak and roofline analysis, attribute fused kernels, compare performance across runs, and generate detailed performance reports.

---

## Declaring Components with `#[compute]`

The core of Burn's instrumentation is the `#[compute]` attribute macro provided by `burn-instrument-macros`. By annotating methods with `#[compute]`, you declare them as components in the profiling report. These annotated calls form a hierarchical component tree that mirrors the execution call structure of your model `[burn-book/src/performance/profiling.md:3-11]()`.

To enable `#[compute]` annotations, enable the `instrument` feature on your `burn` dependency. Without this feature flag, the annotations compile away into standard method calls, incurring zero runtime overhead `[burn-book/src/performance/profiling.md:13-14]()`.

### Custom Modules

You can apply `#[compute]` to methods within custom `Module` implementations to isolate specific operations or sub-layers `[burn-book/src/performance/profiling.md:16-19]()`. For instance, distinct `Linear` layers can be separated by wrapping their projection calls in `#[compute]`-annotated methods `[burn-book/src/performance/profiling.md:16-19]()`.

Calling a model forward pass produces a component tree representing the nested structure of modules and layers `[burn-book/src/performance/profiling.md:61-66]()`. Unannotated calls have their work folded into the parent component, and when a kernel fuses work from several components, its time is charged to their closest common parent `[burn-book/src/performance/profiling.md:69-71]()`.

### Built-in Layers and Bounds

Built-in layers in `burn::nn` (such as `Linear` `[crates/burn-nn/src/modules/linear.rs:156]`, `Embedding`, normalization layers, convolutions, pooling, interpolation, and positional encoding) are pre-annotated with `#[compute]` and declare their own performance bounds. Higher-level transformer blocks and feed-forward stacks also declare bounds for the entire component to quantify potential fusion savings `[burn-book/src/performance/profiling.md:73-78]`.

The `#[compute]` attribute supports three primary parameters:
- **`label`**: A string expression naming the component. Defaults to the type's name in words (e.g., `RmsNorm` becomes `rms norm`). Components with identical labels under the same parent merge `[burn-book/src/performance/profiling.md:117-118]()`.
- **`variant`**: Naming the specific execution variant chosen at runtime. The report tracks call counts per variant `[burn-book/src/performance/profiling.md:119-120]()`.
- **`bounds`**: An expression yielding a `Bounds` struct `[crates/burn-instrument/src/lib.rs:86]()` specifying the theoretical minimum read/write traffic in bytes and arithmetic FLOPs required to run the component in isolation `[burn-book/src/performance/profiling.md:121-124]`.

Sources:
* `[burn-book/src/performance/profiling.md:3-124]()`
* `[crates/burn-nn/src/modules/linear.rs:156]()`
* `[crates/burn-instrument/src/lib.rs:86]()`

---

## Observers and Component Trees

The runtime mechanism underlying profiling relies on the `ComponentObserver` trait `[crates/burn-instrument/src/observer.rs:16-27]()`. When an annotated method is entered, `observing()` checks thread-local state and invokes `ComponentObserver::enter` with a `Declaration` struct containing the label, variant, static site, and bounds `[crates/burn-instrument/src/observer.rs:49-71]()`. Upon exit, `ComponentObserver::exit` is called `[crates/burn-instrument/src/observer.rs:19-20]()`.

The `ComponentTree` struct `[crates/burn-instrument/src/instrument/component_tree.rs:32-48]()` manages the hierarchical structure of components during a run. It stores `ComponentRecord`s and tracks currently `open` components. When `ComponentTree::enter` is called, it resolves the component based on its label and current path, merging if an identical component already exists at that level, and then pushes the new `ComponentId` onto the `open` stack `[crates/burn-instrument/src/instrument/component_tree.rs:61-66]()`. `ComponentTree::exit` pops the innermost component from the stack `[crates/burn-instrument/src/instrument/component_tree.rs:69-74]()`.

Kernel launches are counted and attributed using `ComponentTree::count_launch` `[crates/burn-instrument/src/instrument/component_tree.rs:90-93]()` and `ComponentTree::credit` `[crates/burn-instrument/src/instrument/component_tree.rs:96-98]()`. The `Attribution` enum `[crates/burn-instrument/src/instrument/cursor.rs:49-58]()` determines where a launch is recorded: `Untagged`, `Component(ComponentId)`, or `EndOfRun`.

### Diagram: Component Observation and Runtime Flow

```mermaid
graph TD
    ComputeMacro["#[compute]"] --> Observing["burn_instrument::observing"]
    Observing --> ComponentObserver["ComponentObserver trait"]
    ComponentObserver --> RunRecorder["RunRecorder"]
    RunRecorder --> ComponentTree["ComponentTree"]
    ComponentTree --> LaunchCursor["LaunchCursor"]
    LaunchCursor --> CubeCLKernel["Kernel Launch (cubecl)"]
    CubeCLKernel --> RunRecorder
```
*Diagram: Component Observation and Runtime Flow bridging macro invocation to code execution entities.*

Sources:
* `[crates/burn-instrument/src/observer.rs:16-71]()`
* `[crates/burn-instrument/src/instrument/component_tree.rs:32-74]()`
* `[crates/burn-instrument/src/instrument/component_tree.rs:90-98]()`
* `[crates/burn-instrument/src/instrument/cursor.rs:49-58]()`

---

## Measuring a Model

The `Instrument` struct `[crates/burn-instrument/src/instrument/base.rs:22-28]()` coordinates end-to-end model profiling. Its `measure` method executes a structured measurement sequence `[burn-book/src/performance/profiling.md:149-158]()`:

1. **Warmup**: Runs the model multiple times (default 5) to complete JIT compilation and autotuning `[burn-book/src/performance/profiling.md:149-151]()`.
2. **Peak Probing**: Probes device bandwidth and FLOP limits using saturating kernels before timing `[burn-book/src/performance/profiling.md:152-154]()`.
3. **Clean Wall Time**: Records the median wall time across clean runs (default 10 samples) to establish baseline execution speed `[burn-book/src/performance/profiling.md:155-157]()`.
4. **Pricing Run**: Performs an untimed pass to evaluate component `Bounds` `[burn-book/src/performance/profiling.md:156]()`.
5. **Instrumented Run**: Executes with active observers, recording kernel launches and mapping them to component nodes `[burn-book/src/performance/profiling.md:157]()`.

The `Instrument::new` constructor `[crates/burn-instrument/src/instrument/base.rs:44-75]()` initializes the instrument, ensuring that only one `Instrument` exists at a time to prevent interference. It also checks for the `fusion` feature if the device uses fusion workers. The `measure` method `[crates/burn-instrument/src/instrument/base.rs:99-138]()` orchestrates these steps, returning a `Measurement` struct `[crates/burn-instrument/src/breakdown/file.rs:33-46]()` containing the device, peaks, clean wall time, and the detailed `Breakdown` `[crates/burn-instrument/src/breakdown/base.rs:28-100]()`.

The `Measurement` can be written to a JSON file using `Measurement::write` `[crates/burn-instrument/src/breakdown/file.rs:113-128]()` and read back using `Measurement::read` `[crates/burn-instrument/src/breakdown/file.rs:133-159]()`. This allows for offline analysis and comparison across different machines or runs.

Sources:
* `[burn-book/src/performance/profiling.md:132-158]()`
* `[crates/burn-instrument/src/instrument/base.rs:22-138]()`
* `[crates/burn-instrument/src/breakdown/file.rs:33-159]()`
* `[crates/burn-instrument/src/breakdown/base.rs:28-100]()`

---

## Peak and Roofline Analysis

The `burn-instrument-report` crate processes `Measurement` data into roofline scores and performance breakdowns `[crates/burn-instrument-report/src/lib.rs:4-13]()`.

### Peaks and Floors

The `Peaks` struct captures hardware ceilings (`copy_bytes_per_s`, `flops`, etc.). The roofline engine computes a `Floor` for each component by taking the maximum time dictated by memory traffic (bytes divided by bandwidth) or arithmetic intensity (FLOPs divided by peak FLOP/s) `[crates/burn-instrument-report/src/roofline/base.rs:77-127]()`.

The `Roofline` struct calculates theoretical performance limits based on the `Peaks` of the device and determines the floor for each component `[crates/burn-instrument-report/src/roofline/base.rs:14-20]()`.

### Diagram: Roofline Analysis Data Flow

```mermaid
graph TD
    Measurement["Measurement"] --> Report["Report::new"]
    Peaks["Peaks"] --> Roofline["Roofline::new"]
    Breakdown["Breakdown"] --> Component["Component"]
    Component --> Bounds["Bounds"]
    Roofline --> Floor["Floor::new"]
    Bounds --> Floor
    Floor --> ComponentReading["ComponentReading"]
    ComponentReading --> ComponentTable["ComponentTable"]
```
*Diagram: Roofline Analysis Data Flow mapping reporting structures to underlying metric entities.*

Sources:
* `[crates/burn-instrument-report/src/lib.rs:4-13]()`
* `[crates/burn-instrument-report/src/report/base.rs:49-60]()`
* `[crates/burn-instrument-report/src/roofline/base.rs:14-127]()`

---

## Fusion Attribution

When running on backends with operation fusion (such as CubeCL fusion backends), kernels often execute work spanning multiple components. The `RunRecorder` interacts with the fusion server observer to attribute fused kernels to their closest common parent component `[burn-book/src/performance/profiling.md:69-70]()`.

The `LaunchCursor` `[crates/burn-instrument/src/instrument/cursor.rs:118-124]()` is responsible for tracking which component a kernel launch is recorded under, even when operations are processed asynchronously by fusion workers. It ensures that the attribution follows the logical flow of operations rather than the physical timing of kernel launches `[crates/burn-instrument/src/instrument/cursor.rs:1-37]()`.

Components whose work is entirely absorbed into a fused kernel record zero independent time, and the report attributes the execution to the parent container while noting fusion shares (`FusedShare::All` or `FusedShare::Part`) `[crates/burn-instrument/src/breakdown/base.rs:100-143]()`. The `Breakdown` struct contains fields like `unfused` `[crates/burn-instrument/src/breakdown/base.rs:87-87]()` to indicate whether the run was performed with fusion enabled.

Sources:
* `[burn-book/src/performance/profiling.md:69-70]()`
* `[crates/burn-instrument/src/breakdown/base.rs:28-143]()`
* `[crates/burn-instrument/src/instrument/cursor.rs:1-37]()`
* `[crates/burn-instrument/src/instrument/cursor.rs:118-124]()`

---

## Generating Performance Reports and Comparisons

The `Report` struct `[crates/burn-instrument-report/src/report/base.rs:24-60]()` formats measurements into text tables containing device headers, component trees, ladder summaries, and individual kernel metrics `[crates/burn-instrument-report/src/report/table/base.rs:16-27]()`.

`Report` implements the `Display` trait `[crates/burn-instrument-report/src/report/table/base.rs:16-27]()`, allowing it to be printed directly to a console or file. It composes various sub-tables including device headers, component tables, summary statistics, roofline notes, and worklists.

Furthermore, `Report::against` generates a `Comparison` struct `[crates/burn-instrument-report/src/comparison.rs:21-51]()` that contrasts two measurements side-by-side by component path, highlighting regressions and performance deltas while checking for configuration mismatches `[crates/burn-instrument-report/src/comparison.rs:86-111]()`. The `Comparison` struct identifies `Mismatch`es `[crates/burn-instrument-report/src/comparison.rs:115-126]()` such as different devices, fusion states, or timing methods, which could invalidate a direct comparison.

Sources:
* `[crates/burn-instrument-report/src/report/base.rs:24-60]()`
* `[crates/burn-instrument-report/src/report/table/base.rs:16-27]()`
* `[crates/burn-instrument-report/src/comparison.rs:21-126]()`

---

# Page: Glossary

# Glossary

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
- [crates/burn-autodiff/src/ops/module.rs](crates/burn-autodiff/src/ops/module.rs)
- [crates/burn-backend-tests/Cargo.toml](crates/burn-backend-tests/Cargo.toml)
- [crates/burn-backend-tests/tests/tensor/float/module/attention.rs](crates/burn-backend-tests/tests/tensor/float/module/attention.rs)
- [crates/burn-backend/src/backend/ops/modules/attention.rs](crates/burn-backend/src/backend/ops/modules/attention.rs)
- [crates/burn-backend/src/backend/ops/modules/base.rs](crates/burn-backend/src/backend/ops/modules/base.rs)
- [crates/burn-core/Cargo.toml](crates/burn-core/Cargo.toml)
- [crates/burn-core/src/config.rs](crates/burn-core/src/config.rs)
- [crates/burn-cubecl-fusion/Cargo.toml](crates/burn-cubecl-fusion/Cargo.toml)
- [crates/burn-cubecl/Cargo.toml](crates/burn-cubecl/Cargo.toml)
- [crates/burn-cubecl/src/kernel/attention/base.rs](crates/burn-cubecl/src/kernel/attention/base.rs)
- [crates/burn-cubecl/src/kernel/attention/mod.rs](crates/burn-cubecl/src/kernel/attention/mod.rs)
- [crates/burn-cubecl/src/ops/module.rs](crates/burn-cubecl/src/ops/module.rs)
- [crates/burn-dispatch/Cargo.toml](crates/burn-dispatch/Cargo.toml)
- [crates/burn-dispatch/src/ops/module.rs](crates/burn-dispatch/src/ops/module.rs)
- [crates/burn-flex/src/ops/attention.rs](crates/burn-flex/src/ops/attention.rs)
- [crates/burn-fusion/src/ops/module.rs](crates/burn-fusion/src/ops/module.rs)
- [crates/burn-fusion/src/stream/context.rs](crates/burn-fusion/src/stream/context.rs)
- [crates/burn-ir/src/builder.rs](crates/burn-ir/src/builder.rs)
- [crates/burn-ir/src/operation.rs](crates/burn-ir/src/operation.rs)
- [crates/burn-router/Cargo.toml](crates/burn-router/Cargo.toml)
- [crates/burn-router/src/ops/module.rs](crates/burn-router/src/ops/module.rs)
- [crates/burn-std/src/ops.rs](crates/burn-std/src/ops.rs)
- [crates/burn-tensor/Cargo.toml](crates/burn-tensor/Cargo.toml)
- [crates/burn-tensor/src/tensor/module.rs](crates/burn-tensor/src/tensor/module.rs)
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

This wiki page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the Burn framework. It serves as a technical reference for navigating the relationship between high-level deep learning concepts and their specific implementations in Rust across the codebase.

---

## Core Abstractions and Architecture

### Backend, Bridge, and Dispatch

- **Backend**  
  A trait defining the implementation of tensor operations (`[crates/burn-backend/src/lib.rs]()`). Backends can be hardware-specific (e.g., CUDA, ROCm, Wgpu via CubeCL, `burn-flex`) or functional decorators (e.g., autodiff, fusion). Each backend manages its own memory and execution strategies, such as asynchronous dispatch or JIT compilation.  
  Relevant traits and implementations can be found in the `burn-backend` crate (`[crates/burn-dispatch/src/backend.rs:1-190]()`), with runtime device selection handled via `burn-dispatch` (`[crates/burn-dispatch/src/device.rs:40-121]()`).  
  Sources: [README.md:67-70](), [crates/burn-dispatch/src/backend.rs:1-190](), [crates/burn-dispatch/src/device.rs:40-121]()

- **Bridge**  
  The abstraction layer bridging tensor data representations and operations across backend boundaries. It erases backend details, enabling runtime dispatch and type-erased operation calls (`[crates/burn-tensor/src/tensor/module.rs:40-48]()`). The bridge is implemented primarily within `burn-tensor` and `burn-dispatch`, decoupling frontend tensor APIs from backend-specific implementations.  
  Relevant files: `crates/burn-tensor/src/device.rs`, `crates/burn-dispatch/src/lib.rs`  
  Sources: [crates/burn-tensor/src/tensor/module.rs:40-48]()

- **Dispatch**  
  The dynamic backend dispatch system (`Dispatch` struct in `[crates/burn-dispatch/src/backend.rs:129-155]()`) that routes tensor operations at runtime to the correct backend implementation. Managed by the `burn-dispatch` crate, it uses the `DispatchDevice` enum (`[crates/burn-dispatch/src/device.rs:40-64]()`) to represent various backend devices uniformly and `DispatchTensor` as a type-erased tensor container.  
  Dispatch supports multiple backends (CubeCL family, Flex, Remote, Capture) and decorators like Autodiff and Fusion.  
  Relevant files: `crates/burn-dispatch/src/device.rs`, `crates/burn-dispatch/src/backend.rs`  
  Sources: [crates/burn-dispatch/src/device.rs:40-64](), [crates/burn-dispatch/src/backend.rs:129-155]()

### Diagram: Backend, Bridge, Dispatch Stack

```mermaid
graph TD
    UserTensor["User Tensor API (`Tensor<D, K>`)"] --> Bridge["BridgeTensor / Opaque Storage"]
    Bridge --> Dispatch["Dispatch (runtime backend router)"]
    subgraph Backends
        CubeCL["CubeCL Backend (burn-cubecl, CUDA, ROCm, WGPU...)"]
        Flex["Flex Backend (burn-flex, pure Rust CPU)"]
        Remote["Remote Backend (burn-remote)"]
        Capture["Capture Backend (burn-capture)"]
    end
    Dispatch --> CubeCL
    Dispatch --> Flex
    Dispatch --> Remote
    Dispatch --> Capture
    
    subgraph "Natural Language Space"
    UserTensor
    end
    subgraph "Code Entity Space"
    Bridge
    Dispatch
    CubeCL
    Flex
    Remote
    Capture
    end
```

Sources: [crates/burn-tensor/src/tensor/module.rs:40-48](), [crates/burn-dispatch/src/device.rs:40-64](), [crates/burn-dispatch/src/backend.rs:129-155]()

---

### CubeCL

CubeCL is a GPU JIT compilation framework enabling writing GPU kernels once in Rust and running them on CUDA, ROCm, Metal, Vulkan, WebGPU, and CPU via LLVM (`[README.md:56-56]()`). It underpins the `burn-cubecl` backend family (`[crates/burn-cubecl/Cargo.toml]()`). CubeCL exposes `CubeTensor` types and provides element-wise traits, complex kernels (matmul, conv, reduction, attention via `cubek`), and autotuning to select optimal variants at runtime based on kernel inputs and hardware.  
Relevant crates: `burn-cubecl`, `cubecl`.  
Sources: [README.md:56-56](), [crates/burn-cubecl/Cargo.toml]()

---

### Intermediate Representation (IR)

The Burn Intermediate Representation (`burn-ir` crate) provides a backend-agnostic representation of computational graphs via `OperationIr` types. This IR enables backend-neutral analysis, optimization, fusion, and routing fallback strategies. The IR workflow includes:

- Representing tensor operations as IR nodes with typed handles (`[crates/burn-core/Cargo.toml:93-93]()`).  
- Supporting operation fusion and code generation in `burn-fusion` and `burn-cubecl-fusion`.  
- Enabling multi-backend routing with Burn Router.  
- Backend decorators and remote execution tasks consume IR graphs.  

Relevant files: `crates/burn-ir/src/operation.rs` (`[crates/burn-ir/src/operation.rs:111-141]()`).  
Sources: [crates/burn-core/Cargo.toml:93-93](), [crates/burn-ir/src/operation.rs:111-141]()

---

### Fusion Traces and Autotune Keys

- **Fusion Traces**:  
  In `burn-fusion` and `burn-cubecl-fusion`, fusion collects sequences of tensor operations into traces during execution. These traces are relativized with context types and converted into fused kernel code, improving runtime performance by reducing kernel launch overhead and memory accesses (`[crates/burn-fusion/src/stream/context.rs:137-147]()`).  
  The trace system manages handle containers, converters, and runner streams to execute fused kernels seamlessly.  
  Sources: [crates/burn-fusion/src/stream/context.rs:137-147]()

- **Autotune Keys**:  
  Burn's autotuning system generates keys based on tensor shapes, operation parameters, and hardware info to dynamically select the most performant kernel implementations at runtime, especially for CubeCL kernels (`[crates/burn-core/Cargo.toml:104-110]()`). This balances optimized kernel use with general applicability across devices.  
  Sources: [crates/burn-core/Cargo.toml:104-110]()

---

### Param and ParamId

- **Param**:  
  Wrapper over a trainable tensor representing model parameters such as weights or biases. Unlike ordinary intermediate tensors, `Param` explicitly marks these for optimization and serialization (`[crates/burn-backend/src/backend/ops/modules/base.rs]()`).  

- **ParamId**:  
  A unique identifier assigned to model parameters for tracking across the lifetime of training, optimizer updates, and distribution, including the `DistributedParamId` used in distributed training and synchronization primitives (`[crates/burn-backend/src/backend/ops/modules/base.rs]()`).  
  Sources: [crates/burn-backend/src/backend/ops/modules/base.rs]()

---

## Data Persistence, Formats, and Quantization

### Records and Burnpack

- **Record**:  
  Serialized representation of a model's parameters and configuration, enabling saving/loading model states consistently (`[crates/burn/src/lib.rs]()`).  
- **Burnpack**:  
  Burn's native optimized binary format (`burn-pack` crate, `[crates/burn-core/Cargo.toml:60-60]()`) providing zero-copy loading, filtering, and remapping of tensors in saved model records. Supported via the `burn-store` crate, allowing cross-language interoperability and efficient storage.  

Sources: [crates/burn/src/lib.rs](), [crates/burn-core/Cargo.toml:60-60]()

---

### QuantScheme

Defines the scheme and strategies for quantized tensor support. It encapsulates parameterization (scale, zero point) and calibration techniques for post-training quantization, supporting per-tensor, per-block, static, and dynamic strategies (`[README.md]()`).  
The `QuantScheme` trait and `QTensorOps` implementations provide the quantization APIs for backends.  
The `QuantScheme` enum is defined in `burn_backend::quantization::QuantScheme` (`[crates/burn-ir/src/operation.rs:17-17]()`).

Sources: [README.md](), [crates/burn-ir/src/operation.rs:17-17]()

---

## Distributed Computing, CPU Backends, and Domain Frameworks

### DistributedBackend

A trait in `burn-backend` that exposes primitives for multi-device distributed operations such as all-reduce, reduce, and broadcast (`[crates/burn-backend/src/backend/ops/modules/base.rs]()`). It is foundational for implementing distributed data parallel (DDP) training strategies in Burn.  

Sources: [crates/burn-backend/src/backend/ops/modules/base.rs]()

---

### burn-flex

The pure Rust CPU backend designed for CPU computations without native dependencies (`[crates/burn/Cargo.toml:136-136]()`). Features include Arc-based Copy-On-Write tensor storage for zero-copy views, native support for `f16`/`bf16` tensors, FFT implementations, flash attention kernels, and SIMD acceleration (`[crates/burn/Cargo.toml:136-136]()`).  
This backend supports `no_std` and WebAssembly targets, making it suitable for embedded and WASM inference.  

Sources: [crates/burn/Cargo.toml:136-136]()

---

### burn-rl

The reinforcement learning building block crate for Burn (`[README.md:60-60]()`). It provides training orchestrators, environment and policy traits, transition buffer management for experience replay, and supports off-policy algorithms like DQN (`[README.md:60-60]()`).  
The `burn-rl` crate integrates with the Burn training ecosystem to implement reinforcement learning workflows (`[crates/burn/Cargo.toml:108-108]()`).  

Sources: [README.md:60-60](), [crates/burn/Cargo.toml:108-108]()

---

### burn-pack

The dedicated crate (`burn-pack`) responsible for serializing, deserializing, and managing Burn's native binary format (`Burnpack`) for model weights and records, facilitating efficient memory mapped zero-copy reads.  
Sources: [crates/burn-core/Cargo.toml:60-60]()

---

### burn-instrument

The instrumentation and profiling crate (`burn-instrument`, `burn-instrument-macros`, and `burn-instrument-report`) used to annotate code blocks with `#[compute]`, monitor execution phases, capture execution trees, and generate performance and roofline analysis reports.  
Sources: [crates/burn-core/Cargo.toml:42-42]()

---

### ONNX Import Note

Burn's ONNX model import machinery does **not** live inside core crates. Instead, it is implemented in the **external** `burn-onnx` crate (`[README.md:57-57]()`), which handles:

- Parsing protocol buffers of ONNX files.  
- Translating ONNX opsets into `burn-ir` operations.  
- Running shape inference and dimension propagation.  
- Generating Rust code to instantiate native Burn modules representing the ONNX model graph.  

Hence, users and contributors should look to the separate repository for details on ONNX integration.

Sources: [README.md:57-57]()

---

### Removed Backends Note (NdArray & LibTorch)

The legacy `burn-ndarray` and `burn-tch` (LibTorch) backends have been removed. Users should migrate from NdArray to `burn-flex` (`Device::flex()`) and from LibTorch to CubeCL-based GPU backends (`cuda`, `rocm`, `metal`, `vulkan`, `webgpu`) or CPU backends (`cpu`, `flex`).

Sources: [README.md]()

---

## Natural Language to Code Entity Mapping

### Tensor Operation Lifecycle

This diagram maps the pathway of a high-level tensor API call through the system layers to backend execution.

```mermaid
graph TD
    UserCode["Tensor::add / other ops"] --> TensorApi["burn-tensor API (`Tensor<D, K>` methods)"]
    TensorApi --> Dispatch["burn-dispatch Runtime Dispatcher (`Dispatch`)"]
    Dispatch --> BackendImpl["Concrete Backend Implementation\n(CubeCL, Flex, Remote)"]

    subgraph "Natural Language Space"
    UserCode
    end

    subgraph "Code Entity Space"
    TensorApi
    Dispatch
    BackendImpl
    end
```

Sources: [crates/burn-dispatch/src/backend.rs:129-155]()

---

### Fusion Stream Execution Model

This diagram illustrates the flow of fusion trace management from operation queueing through context handling to fused kernel execution.

```mermaid
graph TD
    OpQueue["Operation Queue"] --> Context["Context / HandleContainer (burn-fusion)"]
    Context --> OperationConverter["OperationConverter"]
    OperationConverter --> FusedKernel["Fused Kernel Execution"]

    subgraph "Natural Language Space"
    OpQueue
    FusedKernel
    end

    subgraph "Code Entity Space"
    Context
    OperationConverter
    end
```

Sources: [crates/burn-fusion/src/stream/context.rs:1-25]()

---

## Jargon and Abbreviations

| Term             | Definition                                                        | Code Pointer                                  |
|------------------|-------------------------------------------------------------------|-----------------------------------------------|
| **AD**           | Autodiff (Automatic Differentiation). Tracking gradients and building computation graphs. | [crates/burn-tensor/Cargo.toml:60-60]()|
| **DType**        | Data Type (e.g., `F32`, `F16`, `I32`, `U8`, `Bool`).             | [crates/burn-ir/src/operation.rs:10-18]()     |
| **Rank**         | The number of dimensions in a tensor (const `D: usize`).          | [crates/burn/src/lib.rs]()        |
| **IR**           | Intermediate Representation. Backend-agnostic description of operations. | [crates/burn-core/Cargo.toml:93-93]()  |
| **DDP**          | Distributed Data Parallel. Strategy for multi-device training synchronization. | [crates/burn-backend/src/backend/ops/modules/base.rs]()     |
| **Burnpack**     | The native binary format for Burn model records (`burn-pack`).    | [crates/burn-core/Cargo.toml:60-60]()       |

Sources: [crates/burn-tensor/Cargo.toml:60-60](), [crates/burn-ir/src/operation.rs:10-18](), [crates/burn/src/lib.rs](), [crates/burn-core/Cargo.toml:93-93](), [crates/burn-backend/src/backend/ops/modules/base.rs](), [crates/burn-core/Cargo.toml:60-60]()

---

## Technical Definitions Table

| Term             | Implementation Detail                                               | Relevant Files                              |
|------------------|-------------------------------------------------------------------|---------------------------------------------|
| **Autotuning**   | Dynamic selection of optimal GPU kernels based on hardware and tensor shapes, primarily for CubeCL backends. | [crates/burn-core/Cargo.toml:104-110]() |
| **Kernel Fusion** | Combining element-wise, reduction, or other ops into a single GPU kernel via fusion traces resulting in faster runtime. | [crates/burn-core/Cargo.toml:118-126]() |
| **Learner**      | Training orchestrator managing training loops, optimizers, and metrics aggregation. | [crates/burn/src/lib.rs]()                         |
| **Record**       | Serializable state snapshot of a `Module` including weights and configs, handled via `burn-store`. | [crates/burn/src/lib.rs]()                         |
| **burn-pack**    | Standalone crate for native Burn model record binary format.       | [crates/burn-core/Cargo.toml:60-60]()       |
| **AutodiffBackend** | Decorator trait that wraps a backend to add automatic differentiation support. | [crates/burn-tensor/Cargo.toml:60-60]()   |

Sources: [crates/burn/src/lib.rs](), [crates/burn-core/Cargo.toml:104-110](), [crates/burn-core/Cargo.toml:118-126](), [crates/burn-core/Cargo.toml:60-60](), [crates/burn-tensor/Cargo.toml:60-60]()