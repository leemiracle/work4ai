# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.deny.toml](.deny.toml)
- [.github/workflows/changelog.yml](.github/workflows/changelog.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cts.yml](.github/workflows/cts.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/generate.yml](.github/workflows/generate.yml)
- [.github/workflows/lazy.yml](.github/workflows/lazy.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/shaders.yml](.github/workflows/shaders.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [naga-cli/Cargo.toml](naga-cli/Cargo.toml)
- [naga/Cargo.toml](naga/Cargo.toml)
- [naga/fuzz/Cargo.toml](naga/fuzz/Cargo.toml)
- [renovate.json](renovate.json)
- [wgpu-core/Cargo.toml](wgpu-core/Cargo.toml)
- [wgpu-core/src/conv.rs](wgpu-core/src/conv.rs)
- [wgpu-core/src/instance.rs](wgpu-core/src/instance.rs)
- [wgpu-core/src/lib.rs](wgpu-core/src/lib.rs)
- [wgpu-core/src/validation.rs](wgpu-core/src/validation.rs)
- [wgpu-hal/Cargo.toml](wgpu-hal/Cargo.toml)
- [wgpu-types/Cargo.toml](wgpu-types/Cargo.toml)
- [wgpu-types/src/lib.rs](wgpu-types/src/lib.rs)
- [wgpu/Cargo.toml](wgpu/Cargo.toml)
- [wgpu/src/lib.rs](wgpu/src/lib.rs)

</details>



This document provides a high-level introduction to the `wgpu` repository, its purpose, organizational structure, and the relationships between its major components. `wgpu` is a cross-platform, safe, pure-Rust implementation of the WebGPU standard [w/src/lib.rs:1-8](). It serves as the graphics foundation for major projects including Firefox, Servo, and Deno [README.md:8-10]().

For detailed information about specific subsystems, refer to the child pages:
- **[Architecture](#1.1)** — Detailed breakdown of the layered architecture, hardware abstraction, and bridging crates.
- **[Crates Overview](#1.2)** — Comprehensive inventory and description of all workspace crates.
- **[Getting Started](#1.3)** — Setup guide, feature flags, and introductory rendering examples.

---

## Purpose and Scope

`wgpu` provides a safe and ergonomic public Rust API (`wgpu` crate) that mirrors the WebGPU standard while exposing powerful native extensions [wgpu/src/lib.rs:1-6](). The repository contains everything required to compile, validate, and execute graphics and compute workloads across multiple operating systems and hardware backends.

The repository contains:
- The **`wgpu`** public API and **`wgpu-core`** validation/logic engine [wgpu/src/lib.rs:11-12](), [wgpu-core/Cargo.toml:2-5]().
- The **`wgpu-hal`** unsafe hardware abstraction layer supporting Vulkan, Metal, DX12, and OpenGL [README.md:8-10](), [wgpu-hal/Cargo.toml:2-5]().
- The **`naga`** shader compiler and validator for cross-compiling WGSL, SPIR-V, and GLSL [naga/Cargo.toml:2-5]().
- Extensive developer tooling, test harnesses (`cts_runner`), bindings (`deno_webgpu`), and trace replay utilities (`player`) [Cargo.toml:3-33]().

Sources: [wgpu/src/lib.rs:1-7](), [README.md:8-10](), [Cargo.toml:3-33]()

---

## Architecture

The `wgpu` architecture is organized into distinct functional layers that isolate safe application code from unsafe native graphics drivers. 

```mermaid
graph TD
    subgraph "Application Layer"
        APP["Application Code"]
    end
    
    subgraph "Public API Layer"
        WGPU["wgpu crate<br/>wgpu::Instance / wgpu::Device"]
    end
    
    subgraph "Core Implementation Layer"
        CORE["wgpu-core crate<br/>Validation & Resource Tracking"]
    end
    
    subgraph "Hardware Abstraction Layer"
        HAL["wgpu-hal crate<br/>wgpu_hal::Api"]
    end
    
    subgraph "Native Backends"
        VK["Vulkan (ash)"]
        MTL["Metal (objc2)"]
        DX12["DirectX 12 (windows)"]
        GLES["OpenGL / GLES (glow)"]
    end
    
    subgraph "Shader Compiler"
        NAGA["naga crate<br/>Module IR & Validator"]
    end

    APP --> WGPU
    WGPU --> CORE
    CORE --> HAL
    CORE --> NAGA
    HAL --> VK
    HAL --> MTL
    HAL --> DX12
    HAL --> GLES
```

For a comprehensive explanation of the public API, `wgpu-core`, `wgpu-hal`, native backends, `naga`, `wgpu-naga-bridge`, `naga-types`, and `wgpu-sync`, see [Architecture](#1.1).

Sources: [wgpu/src/lib.rs:11-12](), [wgpu-core/src/instance.rs:90-121](), [wgpu-hal/Cargo.toml:72-169]()

---

## Crates Overview

The workspace is structured into core public APIs, backend implementation layers, shader compiler tools, and integration test utilities [Cargo.toml:3-33](). 

| Crate | Role | Path |
|-------|------|------|
| `wgpu` | Public-facing safe API | [wgpu/]() [Cargo.toml:31]() |
| `wgpu-core` | Validation, state management, and resource tracking | [wgpu-core/]() [Cargo.toml:22]() |
| `wgpu-hal` | Unsafe hardware abstraction layer | [wgpu-hal/]() [Cargo.toml:26]() |
| `wgpu-types` | Shared backend-agnostic types | [wgpu-types/]() [Cargo.toml:30]() |
| `naga` | Shader compiler and translation engine | [naga/]() [Cargo.toml:16]() |

For a complete inventory and description of all workspace crates (including `naga-cli`, `wgpu-naga-bridge`, `wgpu-sync`, `deno_webgpu`, `cts_runner`, `player`, and `xtask`), see [Crates Overview](#1.2).

Sources: [Cargo.toml:3-33](), [wgpu-types/src/lib.rs:1-3]()

---

## Getting Started

Using `wgpu` in an application begins with adding it as a dependency, configuring platform-specific feature flags, instantiating an [`Instance`], requesting an [`Adapter`], and initializing a [`Device`] and [`Queue`].

```rust
let instance = wgpu::Instance::new(&wgpu::InstanceDescriptor::default());
// Request an adapter for rendering/compute
```

For a step-by-step walkthrough of dependency setup, feature flags, instance/adapter creation, rendering a triangle, and exploring bundled examples, see [Getting Started](#1.3).

Sources: [wgpu/src/lib.rs:10-15](), [README.md:12-25]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/broadcast_license.nu](docs/broadcast_license.nu)
- [wgpu-core/src/conv.rs](wgpu-core/src/conv.rs)
- [wgpu-core/src/instance.rs](wgpu-core/src/instance.rs)
- [wgpu-core/src/lib.rs](wgpu-core/src/lib.rs)
- [wgpu-hal/examples/halmark/main.rs](wgpu-hal/examples/halmark/main.rs)
- [wgpu-hal/examples/ray-traced-triangle/main.rs](wgpu-hal/examples/ray-traced-triangle/main.rs)
- [wgpu-hal/src/lib.rs](wgpu-hal/src/lib.rs)
- [wgpu-hal/src/vulkan/adapter.rs](wgpu-hal/src/vulkan/adapter.rs)
- [wgpu-hal/src/vulkan/command.rs](wgpu-hal/src/vulkan/command.rs)
- [wgpu-hal/src/vulkan/conv.rs](wgpu-hal/src/vulkan/conv.rs)
- [wgpu-hal/src/vulkan/device.rs](wgpu-hal/src/vulkan/device.rs)
- [wgpu-hal/src/vulkan/instance.rs](wgpu-hal/src/vulkan/instance.rs)
- [wgpu-hal/src/vulkan/mod.rs](wgpu-hal/src/vulkan/mod.rs)
- [wgpu-sync/Cargo.toml](wgpu-sync/Cargo.toml)
- [wgpu-sync/LICENSE.APACHE](wgpu-sync/LICENSE.APACHE)
- [wgpu-sync/LICENSE.MIT](wgpu-sync/LICENSE.MIT)
- [wgpu-sync/src/atomic.rs](wgpu-sync/src/atomic.rs)
- [wgpu-sync/src/lib.rs](wgpu-sync/src/lib.rs)
- [wgpu-sync/src/mutex.rs](wgpu-sync/src/mutex.rs)
- [wgpu-sync/src/rwlock.rs](wgpu-sync/src/rwlock.rs)
- [wgpu-types/src/lib.rs](wgpu-types/src/lib.rs)
- [wgpu/src/lib.rs](wgpu/src/lib.rs)

</details>



This page describes the high-level system architecture of `wgpu`, explaining how the main crates (`wgpu`, `wgpu-core`, `wgpu-hal`, `naga`, and `wgpu-types`) work together to provide a cross-platform graphics API.

## Layered Architecture

`wgpu` uses a layered architecture where each layer provides a specific level of abstraction over graphics hardware. The design follows a clear separation of concerns, moving from a safe, ergonomic public API down to unsafe, hardware-specific implementations.

### System Overview Diagram

```mermaid
graph TB
    subgraph "Application Layer"
        [APP]:::label["Application Code"]
    end
    
    subgraph "Public API Layer - wgpu crate"
        [WGPU_API]:::label["wgpu::Instance<br/>wgpu::Device<br/>wgpu::Queue<br/>wgpu::Buffer<br/>wgpu::Texture"]
    end
    
    subgraph "Backend Dispatch Layer"
        [DISPATCH]:::label["Backend Selection<br/>ContextWgpuCore<br/>ContextWebGpu"]
    end
    
    subgraph "Core Implementation - wgpu-core crate"
        [CORE_GLOBAL]:::label["Global"]
        [CORE_DEVICE]:::label["device::resource::Device"]
        [CORE_QUEUE]:::label["device::queue::Queue"]
        [CORE_RESOURCE]:::label["Resource Management<br/>Trackers, Hubs"]
        [CORE_VALIDATION]:::label["validation::shader_io_deductions"]
    end
    
    subgraph "HAL Abstraction - wgpu-hal crate"
        [HAL_TRAITS]:::label["Trait Definitions<br/>Api, Instance<br/>Device, Queue<br/>CommandEncoder"]
        [HAL_VULKAN]:::label["vulkan::Api<br/>vulkan::Device"]
        [HAL_METAL]:::label["metal::Api<br/>metal::Device"]
        [HAL_DX12]:::label["dx12::Api<br/>dx12::Device"]
        [HAL_GLES]:::label["gles::Api<br/>gles::Device"]
    end
    
    subgraph "GPU Drivers"
        [VULKAN_DRV]:::label["Vulkan Driver"]
        [METAL_DRV]:::label["Metal Driver"]
        [DX12_DRV]:::label["DirectX 12 Driver"]
        [GLES_DRV]:::label["OpenGL/GLES Driver"]
    end
    
    subgraph "Shared Infrastructure"
        [TYPES]:::label["wgpu-types<br/>Common Types<br/>Enums, Structs"]
        [NAGA]:::label["naga<br/>Shader Compiler<br/>IR, Validator"]
        [BRIDGE]:::label["wgpu-naga-bridge<br/>Feature Conversion"]
        [SYNC]:::label["wgpu-sync<br/>Synchronization Primitives"]
    end
    
    [APP] --> [WGPU_API]
    [WGPU_API] --> [DISPATCH]
    
    [DISPATCH] -->|native| [CORE_GLOBAL]
    [DISPATCH] -->|webgpu| [WEBGPU_JS]:::label["web-sys WebGPU"]
    
    [CORE_GLOBAL] --> [CORE_DEVICE]
    [CORE_DEVICE] --> [CORE_QUEUE]
    [CORE_DEVICE] --> [CORE_RESOURCE]
    [CORE_DEVICE] --> [CORE_VALIDATION]
    
    [CORE_DEVICE] --> [HAL_TRAITS]
    [CORE_QUEUE] --> [HAL_TRAITS]
    
    [HAL_TRAITS] --> [HAL_VULKAN]
    [HAL_TRAITS] --> [HAL_METAL]
    [HAL_TRAITS] --> [HAL_DX12]
    [HAL_TRAITS] --> [HAL_GLES]
    
    [HAL_VULKAN] --> [VULKAN_DRV]
    [HAL_METAL] --> [METAL_DRV]
    [HAL_DX12] --> [DX12_DRV]
    [HAL_GLES] --> [GLES_DRV]
    
    [WGPU_API] -.uses.-> [TYPES]
    [CORE_DEVICE] -.uses.-> [TYPES]
    [HAL_TRAITS] -.uses.-> [TYPES]
    
    [CORE_VALIDATION] -.uses.-> [NAGA]
    [CORE_VALIDATION] -.uses.-> [BRIDGE]
    [HAL_VULKAN] -.uses.-> [NAGA]
    [HAL_METAL] -.uses.-> [NAGA]
    [HAL_DX12] -.uses.-> [NAGA]
    [HAL_GLES] -.uses.-> [NAGA]

    [CORE_GLOBAL] -.uses.-> [SYNC]
    [HAL_TRAITS] -.uses.-> [SYNC]
```
Sources: [wgpu/src/lib.rs:1-118](), [wgpu-core/src/lib.rs:1-100](), [wgpu-hal/Cargo.toml:1-10](), [wgpu-types/src/lib.rs:1-74](), [wgpu-sync/Cargo.toml:1-10]()

---

## The Core Components

### wgpu: Public API Layer
The `wgpu` crate is the primary entry point for users. It provides a safe, idiomatic Rust graphics API based on the WebGPU standard [wgpu/src/lib.rs:1-5](). It handles resource reference counting and dispatches calls to either the native `wgpu-core` implementation or the browser's WebGPU API [wgpu/src/lib.rs:22-23]().

*   **Responsibility**: Ergonomics, Safety, API Dispatch.
*   **Target Support**: Runs on Vulkan, Metal, D3D12, OpenGL; and on top of WebGL2 and WebGPU on wasm [wgpu/src/lib.rs:1-2]().
*   **MSRV**: The minimum supported rust version is 1.87 [wgpu/src/lib.rs:31-31]().

Sources: [wgpu/src/lib.rs:1-37](), [wgpu/Cargo.toml:1-10]()

### wgpu-core: The Engine
`wgpu-core` implements the WebGPU logic in pure Rust [wgpu-core/src/lib.rs:1-1](). It is responsible for validating all API calls, tracking resource states, and managing the lifecycle of GPU objects.

*   **Validation**: Ensures that all operations comply with the WebGPU specification, such as validating shader interface variables and binding types [wgpu-core/src/validation.rs:1-210]().
*   **Resource Tracking**: Manages resource lifecycle and state transitions to generate necessary hardware barriers.
*   **Backend Support**: Orchestrates the initialization of HAL backends like Vulkan, Metal, DX12, and GLES [wgpu-core/src/instance.rs:145-155]().

Sources: [wgpu-core/src/lib.rs:1-101](), [wgpu-core/src/instance.rs:126-157](), [wgpu-core/src/validation.rs:1-210]()

### wgpu-hal: Hardware Abstraction Layer
`wgpu-hal` is an unsafe, low-level hardware abstraction layer [wgpu-hal/Cargo.toml:1-5](). It defines traits that map closely to modern graphics APIs. Unlike `wgpu-core`, it performs **no validation** and assumes the caller has already verified the operations.

*   **Backends**: Implements specific logic for `Vulkan`, `Metal`, `Dx12`, and `Gles` [wgpu-hal/src/vulkan/mod.rs:68-99]().
*   **Safety**: Implementations use `unsafe` to interface with raw driver handles and OS APIs.
*   **Feature Control**: Backends are enabled via conditional compilation and target constraints [wgpu-hal/src/lib.rs:75-101]().

Sources: [wgpu-hal/src/lib.rs:1-143](), [wgpu-hal/src/vulkan/mod.rs:68-99]()

### Naga: Shader Translation and Validation
`naga` is the shader translator and validator. It takes shaders in various languages (WGSL, SPIR-V, GLSL) and converts them into a common Intermediate Representation (IR), then emits code for the target backend (MSL, HLSL, GLSL, SPIR-V, WGSL).

*   **naga-types**: The `naga-types` crate contains shared types used by `naga` and other crates in the `wgpu` ecosystem [wgpu-types/src/lib.rs:22-22]().
*   **wgpu-naga-bridge**: Converts `wgpu`'s `Features` and `DownlevelFlags` into `naga`'s `Capabilities`. This ensures that `naga`'s shader validation and translation processes are aware of the specific hardware capabilities and WebGPU features supported by the `wgpu` instance.

Sources: [wgpu-types/src/lib.rs:22-22](), [wgpu/src/lib.rs:136-148]()

### wgpu-types: Shared Definitions
A minimal `no_std` crate containing common structures, enums, and constants used across the entire stack [wgpu-types/src/lib.rs:1-15]().

*   **Agnostic API**: Describes the API surface of WebGPU agnostic of the backend [wgpu-types/src/lib.rs:1-2]().
*   **Constants**: Defines core alignments and limits like `COPY_BYTES_PER_ROW_ALIGNMENT` (256) and `MAP_ALIGNMENT` (8) [wgpu-types/src/lib.rs:116-138]().

Sources: [wgpu-types/src/lib.rs:1-210]()

### wgpu-sync: Cross-Platform Synchronization
The `wgpu-sync` crate provides cross-platform synchronization primitives (such as mutexes, RwLocks, and atomics). It is used by `wgpu-core` and `wgpu-hal` to manage concurrent access to resources and ensure thread safety across different targets.

Sources: [wgpu-hal/src/vulkan/adapter.rs:5-5](), [wgpu-hal/src/vulkan/device.rs:13-13]()

---

## Data Flow: Code Entity Space

The following diagram maps high-level concepts to specific code entities across the crates, illustrating how a request for a `Device` flows through the system.

```mermaid
graph TD
    subgraph "wgpu (Public API)"
        [W_INST]:::label["wgpu::Instance"]
        [W_ADAP]:::label["wgpu::Adapter"]
        [W_DEV]:::label["wgpu::Device"]
        [W_INST] -- "request_adapter()" --> [W_ADAP]
        [W_ADAP] -- "request_device()" --> [W_DEV]
    end

    subgraph "wgpu-core (Implementation)"
        [C_INST]:::label["instance::Instance"]
        [C_DEV]:::label["device::resource::Device"]
        [C_POLL]:::label["InstanceDevices::poll_all_devices()"]
        [C_INST] -- "adapter_request_device()" --> [C_DEV]
        [C_INST] -- "tracks" --> [C_POLL]
    end

    subgraph "wgpu-hal (Hardware)"
        [H_INST]:::label["hal::Api::Instance"]
        [H_DEV]:::label["hal::Api::Device"]
        [H_ADAP]:::label["hal::Api::Adapter"]
        [H_INST] -- "init()" --> [H_INST]
        [H_ADAP] -- "open()" --> [H_DEV]
    end

    [W_INST] -- "calls" --> [C_INST]
    [C_INST] -- "contains" --> [H_INST]
    [C_DEV] -- "contains" --> [H_DEV]
```
Sources: [wgpu/src/lib.rs:11-24](), [wgpu-core/src/instance.rs:58-86](), [wgpu-core/src/instance.rs:123-154]()

---

## Backend Dispatch and Implementation

The `wgpu` crate selects the backend at runtime based on the platform and requested `Backends` bitfield.

| Layer | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Native Core** | `wgpu_core::instance::Instance` | The central state container for native execution [wgpu-core/src/instance.rs:89-121](). |
| **HAL Vulkan** | `wgpu_hal::vulkan::Api` | Implementation for Vulkan (Windows, Linux, Android) [wgpu-hal/src/vulkan/mod.rs:68-99](). |
| **HAL DX12** | `wgpu_hal::dx12::Api` | Implementation for DirectX 12 (Windows). |
| **HAL Metal** | `wgpu_hal::metal::Api` | Implementation for Metal (macOS, iOS). |
| **HAL GLES** | `wgpu_hal::gles::Api` | Implementation for OpenGL ES / WebGL. |

### Hardware Abstraction Mapping

This diagram shows how `wgpu-core` interacts with the generic `wgpu-hal` traits to perform hardware operations.

```mermaid
graph LR
    subgraph "wgpu-core"
        [CORE_INST]:::label["instance::Instance"]
        [CORE_DEV]:::label["device::resource::Device"]
    end

    subgraph "wgpu-hal Dyn Traits"
        [HAL_INST_TRAIT]:::label["hal::DynInstance"]
        [HAL_DEV_TRAIT]:::label["hal::DynDevice"]
    end

    subgraph "wgpu-hal Implementations"
        [VK_INST]:::label["vulkan::Instance"]
        [DX_INST]:::label["dx12::Instance"]
        [MTL_INST]:::label["metal::Instance"]
        [GLES_INST]:::label["gles::Instance"]
    end

    [CORE_INST] -- "instance_per_backend" --> [HAL_INST_TRAIT]
    [CORE_DEV] -- "raw" --> [HAL_DEV_TRAIT]
    
    [HAL_INST_TRAIT] -. implemented by .-> [VK_INST]
    [HAL_INST_TRAIT] -. implemented by .-> [DX_INST]
    [HAL_INST_TRAIT] -. implemented by .-> [MTL_INST]
    [HAL_INST_TRAIT] -. implemented by .-> [GLES_INST]
```
Sources: [wgpu-core/src/instance.rs:93-96](), [wgpu-hal/src/vulkan/mod.rs:101-125]()

## Key Design Principles

1.  **Safety First**: The public `wgpu` API is designed to be 100% safe. Any operation that could cause a GPU crash or memory corruption is validated in `wgpu-core` [wgpu/src/lib.rs:1-5]().
2.  **Portability**: Shaders are translated by `naga` to the native language of the target backend [wgpu/src/lib.rs:136-148]().
3.  **No-Std Support**: Core crates like `wgpu-types` and `wgpu-core` are designed to be `no_std` compatible [wgpu-types/src/lib.rs:15-15](), [wgpu-core/src/lib.rs:9-9]().
4.  **Resource Management**: The API is refcounted; handles are cloneable and automatically keep dependent resources alive [wgpu/src/lib.rs:22-24]().
5.  **Coordinate Systems**: `wgpu` uses D3D and Metal coordinate systems with a depth range of [0, 1] [wgpu/src/lib.rs:25-26]().

Sources: [wgpu/src/lib.rs:1-74](), [wgpu-core/src/lib.rs:1-101](), [wgpu-types/src/lib.rs:1-15]()

---

# Page: Crates Overview

# Crates Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.deny.toml](.deny.toml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [cts_runner/README.md](cts_runner/README.md)
- [deno_webgpu/README.md](deno_webgpu/README.md)
- [naga-cli/Cargo.toml](naga-cli/Cargo.toml)
- [naga/Cargo.toml](naga/Cargo.toml)
- [naga/fuzz/Cargo.toml](naga/fuzz/Cargo.toml)
- [player/README.md](player/README.md)
- [wgpu-core/Cargo.toml](wgpu-core/Cargo.toml)
- [wgpu-core/src/validation.rs](wgpu-core/src/validation.rs)
- [wgpu-hal/Cargo.toml](wgpu-hal/Cargo.toml)
- [wgpu-hal/README.md](wgpu-hal/README.md)
- [wgpu-info/Cargo.toml](wgpu-info/Cargo.toml)
- [wgpu-info/README.md](wgpu-info/README.md)
- [wgpu-info/src/main.rs](wgpu-info/src/main.rs)
- [wgpu-info/src/report.rs](wgpu-info/src/report.rs)
- [wgpu-types/Cargo.toml](wgpu-types/Cargo.toml)
- [wgpu/Cargo.toml](wgpu/Cargo.toml)

</details>



This page provides a detailed technical breakdown of every crate within the `wgpu` Cargo workspace [Cargo.toml:1-33](). It outlines their responsibilities, architectural boundaries, inter-crate dependencies, and core code entities.

## Workspace Structure

The `wgpu` repository is organized as a Cargo workspace housing over 20 specialized crates separated into public APIs, core validation logic, hardware abstractions, shader compilation, runtimes, testing harnesses, and development utilities [Cargo.toml:1-33]().

**Workspace Crate Categorization**

```mermaid
graph TB
    subgraph "Public API & Core"
        WGPU["wgpu<br/>w/Cargo.toml:1"]
        WGPU_CORE["wgpu-core<br/>wgpu-core/Cargo.toml:1"]
        WGPU_HAL["wgpu-hal<br/>wgpu-hal/Cargo.toml:1"]
        WGPU_TYPES["wgpu-types<br/>wgpu-types/Cargo.toml:1"]
        WGPU_SYNC["wgpu-sync<br/>Cargo.toml:29"]
    end

    subgraph "Shader Pipeline"
        NAGA["naga<br/>naga/Cargo.toml:1"]
        NAGA_CLI["naga-cli<br/>naga-cli/Cargo.toml:2"]
        NAGA_TYPES["naga-types<br/>Cargo.toml:15"]
        NAGA_BRIDGE["wgpu-naga-bridge<br/>Cargo.toml:28"]
    end

    subgraph "Integration & Testing"
        DENO_WEBGPU["deno_webgpu<br/>Cargo.toml:5"]
        CTS_RUNNER["cts_runner<br/>Cargo.toml:4"]
        PLAYER["player<br/>Cargo.toml:20"]
        WGPU_INFO["wgpu-info<br/>wgpu-info/Cargo.toml:2"]
    end

    subgraph "Remoting & Tools"
        REMOTE["wgpu-core-remote<br/>Cargo.toml:24"]
        REMOTE_TYPES["wgpu-core-remote-types<br/>Cargo.toml:25"]
        XTASK["xtask<br/>Cargo.toml:32"]
    end

    WGPU --> WGPU_CORE
    WGPU_CORE --> WGPU_HAL
    WGPU_CORE --> NAGA
    WGPU_CORE --> WGPU_NAGA_BRIDGE
    WGPU_CORE --> WGPU_SYNC
    WGPU_HAL --> NAGA
    REMOTE --> REMOTE_TYPES
    CTS_RUNNER --> DENO_WEBGPU
```

Sources: [Cargo.toml:1-33](), [wgpu/Cargo.toml:1-5](), [wgpu-core/Cargo.toml:1-5](), [wgpu-hal/Cargo.toml:1-5](), [naga/Cargo.toml:1-5]()

---

## Crate Reference

### wgpu
- **Path:** `wgpu/` [wgpu/Cargo.toml:2]()
- **Description:** The public, safe, idiomatically Rust graphics library implementing the WebGPU specification [wgpu/Cargo.toml:5]().
- **Key Implementation Details:** Exports user-facing types such as `Instance`, `Adapter`, `Device`, `Queue`, `CommandEncoder`, and shader structures. It dynamically dispatches API calls either to `wgpu-core` for native execution or to browser APIs when compiled for WebAssembly [wgpu/Cargo.toml:46-87]().
- **Sources:** [wgpu/Cargo.toml:1-12](), [wgpu/src/lib.rs:1-12]()

### wgpu-core
- **Path:** `wgpu-core/` [wgpu-core/Cargo.toml:2]()
- **Description:** The cross-platform core implementation of WebGPU validation, state tracking, and command recording [wgpu-core/Cargo.toml:5]().
- **Key Implementation Details:** Houses robust API validation logic (`wgpu-core/src/validation.rs`) ensuring spec compliance, resource lifetime tracking, buffer/texture state tracking, and synchronization before dispatching commands down to `wgpu-hal`.
- **Sources:** [wgpu-core/Cargo.toml:1-10](), [wgpu-core/src/validation.rs:1-25]()

### wgpu-hal
- **Path:** `wgpu-hal/` [wgpu-hal/Cargo.toml:2]()
- **Description:** Unsafe hardware abstraction layer (HAL) providing a common trait-set over native graphics APIs [wgpu-hal/Cargo.toml:5]().
- **Key Implementation Details:** Implements static and dynamic dispatch traits (`Api`, `Instance`, `Adapter`, `Device`, `Queue`) mapping directly onto Vulkan (`ash`), Metal (`objc2`), DX12 (`windows-rs`), and OpenGL/GLES (`glow`) backends [wgpu-hal/Cargo.toml:72-173]().
- **Sources:** [wgpu-hal/Cargo.toml:1-15](), [wgpu-hal/src/api.rs]()

### wgpu-types
- **Path:** `wgpu-types/` [wgpu-types/Cargo.toml:2]()
- **Description:** Shared foundational types, limits, feature flags, and format definitions used across `wgpu`, `wgpu-core`, and `wgpu-hal` [wgpu-types/Cargo.toml:5]().
- **Key Implementation Details:** Defines `Features`, `Limits`, `TextureFormat`, and standard alignment constraints (`COPY_BYTES_PER_ROW_ALIGNMENT`) [wgpu-types/src/lib.rs:1-150]().
- **Sources:** [wgpu-types/Cargo.toml:1-10](), [wgpu-types/src/lib.rs:1-60]()

### naga
- **Path:** `naga/` [naga/Cargo.toml:2]()
- **Description:** Universal shader parser, validator, and translator [naga/Cargo.toml:5]().
- **Key Implementation Details:** Parses WGSL, SPIR-V, and GLSL into an intermediate representation (`Module`), performs strict validation passes (`Validator`), and emits MSL, HLSL, GLSL, SPIR-V, or WGSL [naga/Cargo.toml:21-82]().
- **Sources:** [naga/Cargo.toml:1-15](), [naga/src/lib.rs]()

### naga-cli
- **Path:** `naga-cli/` [naga-cli/Cargo.toml:2]()
- **Description:** Command-line interface utility for offline naga shader translation, validation, and debugging [naga-cli/Cargo.toml:5]().
- **Key Implementation Details:** Exposes a binary (`naga`) enabling developers to validate and cross-compile shader files directly from the terminal [naga-cli/Cargo.toml:11-36]().
- **Sources:** [naga-cli/Cargo.toml:1-20]()

### naga-types
- **Path:** `naga-types/` [Cargo.toml:15]()
- **Description:** Common types and fundamental data structures shared by `naga` and dependent bridge crates.
- **Key Implementation Details:** Defines core identifiers, scalar definitions, and lightweight types utilized inside shader IR arenas without pulling in the entire compiler frontend.
- **Sources:** [Cargo.toml:15](), [naga/Cargo.toml:85]()

### wgpu-naga-bridge
- **Path:** `wgpu-naga-bridge/` [Cargo.toml:28]()
- **Description:** Glue layer connecting `wgpu` capability flags with `spec` requirements expected by `naga`.
- **Key Implementation Details:** Maps `wgpu` device features and downlevel flags to `naga::valid::Capabilities` during shader pipeline creation.
- **Sources:** [Cargo.toml:28](), [wgpu-core/Cargo.toml:187]()

### wgpu-sync
- **Path:** `wgpu-sync/` [Cargo.toml:29]()
- **Description:** Synchronization primitives and atomics wrapper for `wgpu` crates supporting both `std` and `no_std` environments [Cargo.toml:29]().
- **Key Implementation Details:** Re-exports synchronization wrappers (`parking_lot` or core atomics) depending on feature selections across the workspace.
- **Sources:** [Cargo.toml:29](), [wgpu-core/Cargo.toml:189]()

### d3d12 (Platform / Backend Support)
- **Path:** Handled via backend features and target dependencies in `wgpu-hal` and `wgpu-core` [wgpu-hal/Cargo.toml:139-167]().
- **Description:** Windows-specific Direct3D 12 binding and resource management integration.
- **Key Implementation Details:** Manages descriptor heaps, resource suballocation via `gpu-allocator`, command list recording, and HLSL compilation via DXC/FXC integration [wgpu-hal/Cargo.toml:142-173]().
- **Sources:** [wgpu-hal/Cargo.toml:139-167]()

### wgpu-info
- **Path:** `wgpu-info/` [wgpu-info/Cargo.toml:2]()
- **Description:** Diagnostic CLI tool to inspect and print available GPU adapters, limits, and format support [wgpu-info/Cargo.toml:5]().
- **Key Implementation Details:** Enumerates system adapters, queries feature flags, and prints human-readable or structured JSON reports of hardware capabilities [wgpu-info/src/main.rs:1-13]().
- **Sources:** [wgpu-info/Cargo.toml:1-12](), [wgpu-info/src/main.rs:1-13]()

### player
- **Path:** `player/` [Cargo.toml:20]()
- **Description:** Trace replay engine for `wgpu-core` execution traces [Cargo.toml:20]().
- **Key Implementation Details:** Reads serialized RON trace files generated by `wgpu-core` trace captures and replays exact command sequences for regression testing and bug reproduction.
- **Sources:** [Cargo.toml:20]()

### deno_webgpu
- **Path:** `deno_webgpu/` [Cargo.toml:5]()
- **Description:** Deno runtime bindings implementing the WebGPU specification for JavaScript/TypeScript environments [Cargo.toml:5]().
- **Key Implementation Details:** Translates WebIDL JS calls into `wgpu-core` operations, bridging V8 values with native wgpu structures.
- **Sources:** [Cargo.toml:5]()

### cts_runner
- **Path:** `cts_runner/` [Cargo.toml:4]()
- **Description:** WebGPU Conformance Test Suite (CTS) execution harness [Cargo.toml:4]().
- **Key Implementation Details:** Boots a WebGPU testing environment using `deno_webgpu` to run upstream conformance test scripts in CI.
- **Sources:** [Cargo.toml:4]()

### wgpu-core-remote
- **Path:** `wgpu-core-remote/` [wgpu-core-remote/Cargo.toml:2]()
- **Description:** Client-side remoting layer designed for multi-process browser architectures (e.g., Firefox) [wgpu-core-remote/Cargo.toml:5]().
- **Key Implementation Details:** Marshals API commands and forwards them across process boundaries to a remote `wgpu-core` server instance.
- **Sources:** [wgpu-core-remote/Cargo.toml:1-5]()

### wgpu-core-remote-types
- **Path:** `wgpu-core-remote-types/` [wgpu-core-remote-types/Cargo.toml:2]()
- **Description:** Shared types and serializable IPC message definitions for `wgpu-core-remote` [wgpu-core-remote-types/Cargo.toml:5]().
- **Key Implementation Details:** Provides remote identifier mappings (`Id`) and serializable structs for cross-process communication [wgpu-core-remote-types/src/lib.rs]().
- **Sources:** [wgpu-core-remote-types/Cargo.toml:1-5]()

### xtask build tools
- **Path:** `xtask/` [Cargo.toml:32]()
- **Description:** Workspace automation tool for building, testing, and managing CI workflows [Cargo.toml:32]().
- **Key Implementation Details:** Implements custom cargo commands for running validation checks, shader snapshot tests, and executing the CTS test suite.
- **Sources:** [Cargo.toml:1-33]()

---

Sources: [Cargo.toml:1-33](), [wgpu/Cargo.toml:1-12](), [wgpu-core/Cargo.toml:1-10](), [wgpu-hal/Cargo.toml:1-15](), [wgpu-types/Cargo.toml:1-10](), [naga/Cargo.toml:1-15](), [naga-cli/Cargo.toml:1-20](), [wgpu-info/Cargo.toml:1-12]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/bug-repro/01_texture_atomic_bug/src/main.rs](examples/bug-repro/01_texture_atomic_bug/src/main.rs)
- [examples/features/Cargo.toml](examples/features/Cargo.toml)
- [examples/features/src/big_compute_buffers/mod.rs](examples/features/src/big_compute_buffers/mod.rs)
- [examples/features/src/boids/mod.rs](examples/features/src/boids/mod.rs)
- [examples/features/src/cooperative_matrix/mod.rs](examples/features/src/cooperative_matrix/mod.rs)
- [examples/features/src/cube/mod.rs](examples/features/src/cube/mod.rs)
- [examples/features/src/framework.rs](examples/features/src/framework.rs)
- [examples/features/src/hello_synchronization/mod.rs](examples/features/src/hello_synchronization/mod.rs)
- [examples/features/src/hello_triangle/mod.rs](examples/features/src/hello_triangle/mod.rs)
- [examples/features/src/hello_windows/mod.rs](examples/features/src/hello_windows/mod.rs)
- [examples/features/src/hello_workgroups/mod.rs](examples/features/src/hello_workgroups/mod.rs)
- [examples/features/src/multiple_render_targets/mod.rs](examples/features/src/multiple_render_targets/mod.rs)
- [examples/features/src/repeated_compute/mod.rs](examples/features/src/repeated_compute/mod.rs)
- [examples/features/src/shadow/mod.rs](examples/features/src/shadow/mod.rs)
- [examples/features/src/skybox/mod.rs](examples/features/src/skybox/mod.rs)
- [examples/features/src/srgb_blend/mod.rs](examples/features/src/srgb_blend/mod.rs)
- [examples/features/src/stencil_triangles/mod.rs](examples/features/src/stencil_triangles/mod.rs)
- [examples/features/src/storage_texture/mod.rs](examples/features/src/storage_texture/mod.rs)
- [examples/features/src/texture_arrays/mod.rs](examples/features/src/texture_arrays/mod.rs)
- [examples/features/src/timestamp_queries/mod.rs](examples/features/src/timestamp_queries/mod.rs)
- [examples/features/src/uniform_values/mod.rs](examples/features/src/uniform_values/mod.rs)
- [examples/features/src/utils.rs](examples/features/src/utils.rs)
- [examples/features/web-static/index.html](examples/features/web-static/index.html)
- [examples/standalone/01_hello_compute/Cargo.toml](examples/standalone/01_hello_compute/Cargo.toml)
- [examples/standalone/01_hello_compute/src/main.rs](examples/standalone/01_hello_compute/src/main.rs)
- [examples/standalone/02_hello_window/Cargo.toml](examples/standalone/02_hello_window/Cargo.toml)
- [examples/standalone/02_hello_window/src/main.rs](examples/standalone/02_hello_window/src/main.rs)
- [examples/standalone/03_hdr_surface/Cargo.toml](examples/standalone/03_hdr_surface/Cargo.toml)
- [examples/standalone/03_hdr_surface/src/main.rs](examples/standalone/03_hdr_surface/src/main.rs)
- [examples/standalone/custom_backend/Cargo.toml](examples/standalone/custom_backend/Cargo.toml)
- [wgpu-types/src/texture/format.rs](wgpu-types/src/texture/format.rs)
- [wgpu/src/api/surface_texture.rs](wgpu/src/api/surface_texture.rs)

</details>



## Purpose and Scope

This page provides a practical guide for using the `wgpu` public API, covering the basic initialization sequence from instance creation through adapter selection, device and queue setup, and triangle rendering. It references bundled examples from the codebase to illustrate canonical usage patterns.

Sources: [examples/README.md:1-13](), [examples/features/src/framework.rs:37-54]()

---

## Prerequisites and Setup

### Adding wgpu to Your Project

Add `wgpu` as a dependency in your `Cargo.toml`. Example specifications from standalone benchmarks and apps point to version `30.0.0`:

```toml
[dependencies]
wgpu = "30.0.0"
```

Sources: [examples/standalone/01_hello_compute/Cargo.toml:1-11](), [examples/standalone/custom_backend/Cargo.toml:7-15]()

### Feature Flags per Platform

`wgpu` uses feature flags to control compiled backends and shader frontends.

| Feature | Purpose |
|---------|---------|
| `vulkan` | Enables the Vulkan backend on Windows, Linux, and Android |
| `metal` | Enables the Metal backend on macOS and iOS |
| `dx12` | Enables the DX12 backend on Windows |
| `gles` | Enables the GLES backend on Windows, Linux, Android, and Emscripten |
| `webgpu` | Enables the WebGPU backend on WebAssembly |
| `wgsl` | Enables WGSL shader parsing (enabled by default) |
| `custom` | Enables custom backend contexts |

Sources: [examples/standalone/custom_backend/Cargo.toml:7-15](), [examples/features/Cargo.toml:23-28]()

---

## Initialization Flow

The initialization sequence requires invoking `wgpu::Instance::new()`, requesting an `wgpu::Adapter` via `instance.request_adapter()`, and acquiring a `wgpu::Device` and `wgpu::Queue` via `adapter.request_device()`.

### Initialization Sequence Diagram

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Inst as "wgpu::Instance"
    participant Adapter as "wgpu::Adapter"
    participant Device as "wgpu::Device"
    participant Queue as "wgpu::Queue"
    
    App->>Inst: "wgpu::Instance::new(InstanceDescriptor)"
    Note over Inst: "Entry point for backends"
    
    App->>Inst: "instance.request_adapter(&RequestAdapterOptions)"
    Inst->>Adapter: "Future resolves to Adapter"
    Note over Adapter: "Physical GPU handle"
    
    App->>Adapter: "adapter.request_device(&DeviceDescriptor)"
    Adapter->>Device: "Future resolves to (Device, Queue)"
    Note over Device,Queue: "Logical connection and command queue"
```

Sources: [examples/features/src/hello_triangle/mod.rs:122-153](), [examples/standalone/02_hello_window/src/main.rs:21-32]()

### Core Type Relationships

```mermaid
graph TB
    Instance["wgpu::Instance<br/>Entry Point"]
    Adapter["wgpu::Adapter<br/>Physical GPU"]
    Device["wgpu::Device<br/>Resource Creator"]
    Queue["wgpu::Queue<br/>Command Queue"]
    
    Shader["wgpu::ShaderModule"]
    Pipeline["wgpu::RenderPipeline"]
    Encoder["wgpu::CommandEncoder"]
    Surface["wgpu::Surface"]
    
    Instance -->|"instance.request_adapter()"| Adapter
    Adapter -->|"adapter.request_device()"| Device
    Adapter -->|"adapter.request_device()"| Queue
    Instance -->|"instance.create_surface()"| Surface
    
    Device -->|"device.create_shader_module()"| Shader
    Device -->|"device.create_render_pipeline()"| Pipeline
    Device -->|"device.create_command_encoder()"| Encoder
    
    Encoder -->|"encoder.finish()"| CmdBuf["wgpu::CommandBuffer"]
    Queue -->|"queue.submit()"| CmdBuf
```

Sources: [examples/features/src/hello_triangle/mod.rs:122-186](), [examples/standalone/02_hello_window/src/main.rs:21-146]()

---

## Creating an Instance

The `wgpu::Instance` is the first object created. It manages underlying graphics backends. In native applications using raw window handles, it is typically initialized with a display handle:

```rust
let instance = wgpu::Instance::new(
    wgpu::InstanceDescriptor::new_with_display_handle_from_env(
        Box::new(display_handle)
    )
);
```

Sources: [examples/features/src/hello_triangle/mod.rs:122-125](), [examples/standalone/02_hello_window/src/main.rs:21-24]()

---

## Requesting an Adapter

An `Adapter` represents a physical backend/device. You request an adapter from the instance, optionally passing `compatible_surface` to ensure rendering compatibility with a window surface:

```rust
let adapter = instance
    .request_adapter(&wgpu::RequestAdapterOptions {
        power_preference: wgpu::PowerPreference::default(),
        compatible_surface: Some(&surface),
        ..Default::default()
    })
    .await
    .expect("Failed to find an appropriate adapter");
```

Sources: [examples/features/src/hello_triangle/mod.rs:128-136](), [examples/standalone/02_hello_window/src/main.rs:25-28]()

---

## Requesting a Device and Queue

Once an adapter is acquired, invoke `request_device` to obtain the logical `wgpu::Device` and command `wgpu::Queue`:

```rust
let (device, queue) = adapter
    .request_device(&wgpu::DeviceDescriptor {
        label: None,
        required_features: wgpu::Features::empty(),
        required_limits: wgpu::Limits::downlevel_webgl2_defaults()
            .using_resolution(adapter.limits()),
        default_queue: wgpu::QueueDescriptor { label: None },
        experimental_features: wgpu::ExperimentalFeatures::disabled(),
        memory_hints: wgpu::MemoryHints::MemoryUsage,
        trace: wgpu::Trace::Off,
    })
    .await
    .expect("Failed to create device");
```

Sources: [examples/features/src/hello_triangle/mod.rs:139-153](), [examples/standalone/02_hello_window/src/main.rs:29-32]()

---

## Rendering a Triangle

Rendering a basic frame involves configuring the surface, compiling shaders, building a pipeline, encoding render pass commands, and submitting them to the queue [examples/features/src/hello_triangle/mod.rs:156-186](), [examples/standalone/02_hello_window/src/main.rs:83-146]().

1. **Surface Texture Acquisition**: Retrieve the current surface texture via `surface.get_current_texture()` and create a `TextureView`.
2. **Pipeline Creation**: Create a `ShaderModule` using `device.create_shader_module()` and build a `RenderPipeline` via `device.create_render_pipeline()`.
3. **Command Encoding**: Use `device.create_command_encoder()` to instantiate a `CommandEncoder`, then call `encoder.begin_render_pass()` to clear or draw to attachments.
4. **Submission and Presentation**: Call `encoder.finish()`, submit the command buffer via `queue.submit()`, and present the frame using `queue.present(surface_texture)`.

Sources: [examples/features/src/hello_triangle/mod.rs:156-186](), [examples/standalone/02_hello_window/src/main.rs:83-146]()

---

## Bundled Examples

The repository includes a comprehensive suite of standalone and framework examples under `examples/`:

### Standalone Examples (`examples/standalone/`)
- **`01_hello_compute`**: Minimal setup to execute a compute shader and read back buffer data [examples/README.md:18-18]().
- **`02_hello_window`**: Window creation and clearing a window surface to a solid color [examples/README.md:19-19]().
- **`03_hdr_surface`**: Surface capability interrogation and HDR luminance test pattern rendering [examples/README.md:20-20]().
- **`custom_backend`**: Custom implementation and usage of a `wgpu` context [examples/README.md:22-22]().

### Framework Examples (`examples/features/`)
- **`hello_triangle`**: Bare-bones pipeline rendering a triangle [examples/README.md:36-36]().
- **`uniform_values`**: Demonstrates uniform buffers and app state navigation [examples/README.md:37-37]().
- **`cube`**: Vertex/index buffer handling and transformation matrices [examples/README.md:38-38]().
- **`hello_compute`**: Basic array manipulation via compute passes [examples/README.md:52-52]().

Sources: [examples/README.md:1-55]()

---

# Page: Core API

# Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/standalone/custom_backend/src/custom.rs](examples/standalone/custom_backend/src/custom.rs)
- [wgpu-core/src/binding_model.rs](wgpu-core/src/binding_model.rs)
- [wgpu-core/src/command/bundle.rs](wgpu-core/src/command/bundle.rs)
- [wgpu-core/src/command/clear.rs](wgpu-core/src/command/clear.rs)
- [wgpu-core/src/command/compute.rs](wgpu-core/src/command/compute.rs)
- [wgpu-core/src/command/draw.rs](wgpu-core/src/command/draw.rs)
- [wgpu-core/src/command/mod.rs](wgpu-core/src/command/mod.rs)
- [wgpu-core/src/command/query.rs](wgpu-core/src/command/query.rs)
- [wgpu-core/src/command/render.rs](wgpu-core/src/command/render.rs)
- [wgpu-core/src/command/transfer.rs](wgpu-core/src/command/transfer.rs)
- [wgpu-core/src/device/life.rs](wgpu-core/src/device/life.rs)
- [wgpu-core/src/device/mod.rs](wgpu-core/src/device/mod.rs)
- [wgpu-core/src/device/queue.rs](wgpu-core/src/device/queue.rs)
- [wgpu-core/src/device/resource.rs](wgpu-core/src/device/resource.rs)
- [wgpu-core/src/pipeline.rs](wgpu-core/src/pipeline.rs)
- [wgpu-core/src/resource.rs](wgpu-core/src/resource.rs)
- [wgpu/src/api/adapter.rs](wgpu/src/api/adapter.rs)
- [wgpu/src/api/blas.rs](wgpu/src/api/blas.rs)
- [wgpu/src/api/buffer.rs](wgpu/src/api/buffer.rs)
- [wgpu/src/api/command_encoder.rs](wgpu/src/api/command_encoder.rs)
- [wgpu/src/api/device.rs](wgpu/src/api/device.rs)
- [wgpu/src/api/instance.rs](wgpu/src/api/instance.rs)
- [wgpu/src/api/queue.rs](wgpu/src/api/queue.rs)
- [wgpu/src/api/surface.rs](wgpu/src/api/surface.rs)
- [wgpu/src/api/texture.rs](wgpu/src/api/texture.rs)
- [wgpu/src/api/texture_view.rs](wgpu/src/api/texture_view.rs)
- [wgpu/src/api/tlas.rs](wgpu/src/api/tlas.rs)
- [wgpu/src/backend/webgpu.rs](wgpu/src/backend/webgpu.rs)
- [wgpu/src/dispatch.rs](wgpu/src/dispatch.rs)
- [wgpu/src/util/init.rs](wgpu/src/util/init.rs)

</details>



This page describes the `wgpu` public API surface and the underlying `wgpu-core` implementation layer. It explains the relationship between public types and internal data structures, and the validation logic performed by `wgpu-core`.

For details on specific API areas, see the child pages:
- **Instances and Adapters**: [Instances and Adapters](#2.1) — Entry points, enumeration, and capability queries.
- **Devices and Queues**: [Devices and Queues](#2.2) — Logical GPUs, device loss, and work submission.
- **Resources**: [Resources](#2.3) — Buffers, Textures, Samplers, and Bind Groups.
- **Render and Compute Pipelines**: [Render and Compute Pipelines](#2.4) — Shaders, layouts, and pipeline state.
- **Command Encoding**: [Command Encoding](#2.5) — Pass encoders and command buffers.
- **Backend Dispatch**: [Backend Dispatch](#2.6) — Routing calls to native `wgpu-core` or browser WebGPU.
- **Experimental Extensions**: [Experimental Extensions](#2.7) — Ray tracing, mesh shading, and cooperative matrices.

---

## Layered Architecture

The `wgpu` crate provides a safe Rust wrapper. On native platforms, it dispatches calls to `wgpu-core`, which manages WebGPU state and validation before calling into the `wgpu-hal` hardware abstraction layer [wgpu-core/src/lib.rs:1-4]().

**Diagram: API call flow from public type to hardware**

```mermaid
flowchart TD
    UserCode["UserCode"] --> DispatchLayer["DispatchLayer"]
    DispatchLayer --> ContextWgpuCore["ContextWgpuCore"]
    DispatchLayer --> ContextWebGpu["ContextWebGpu"]
    ContextWgpuCore --> Global["Global"]
    Global --> Hub["Hub"]
    Global --> HalTraits["HalTraits"]
    HalTraits --> Backend["Backend"]
```

Sources: [wgpu-core/src/lib.rs:1-4](), [wgpu-core/src/hub.rs:1-50]()

---

## Public API Crate (`wgpu`)

The `wgpu` crate exposes safe Rust structs that delegate behavior to a backend-agnostic dispatch interface.

| Public Type | Role |
|---|---|
| `Instance` | Entry point; creates surfaces and adapters [wgpu-core/src/instance.rs:90-121](). |
| `Adapter` | Physical GPU + backend representation [wgpu-core/src/instance.rs:1-50](). |
| `Device` | Logical device; primary resource factory [wgpu-core/src/device/resource.rs:1-60](). |
| `Queue` | Command submission and data uploads [wgpu-core/src/device/queue.rs:49-56](). |
| `Buffer` | GPU-accessible memory allocation [wgpu-core/src/resource.rs:1-50](). |
| `Texture` | Image resource [wgpu-core/src/resource.rs:1-50](). |
| `CommandEncoder` | Records commands for execution [wgpu-core/src/command/mod.rs:1-20](). |

Sources: [wgpu-core/src/instance.rs:90-121](), [wgpu-core/src/device/resource.rs:1-60](), [wgpu-core/src/device/queue.rs:49-56]()

---

## wgpu-core: Implementation Layer

`wgpu-core` implements the WebGPU specification on native APIs. Its primary entry point is the `Global` struct, which owns storage hubs and resource pools [wgpu-core/src/hub.rs:1-50]().

**Diagram: Core data structures in wgpu-core**

```mermaid
classDiagram
    class Global {
        +surfaces: Storage
        +hub: Hub
    }
    class Hub {
        +adapters: Storage
        +devices: Storage
        +queues: Storage
        +buffers: Storage
        +textures: Storage
        +render_pipelines: Storage
    }
    Global --> Hub
```

Sources: [wgpu-core/src/hub.rs:1-50]()

---

## Sub-Topics and Child Pages Overview

### 2.1 Instances and Adapters
The `Instance` type manages surfaces, handles adapter enumeration via `enumerate_adapters` and `request_adapter`, and processes `RequestAdapterOptions`. It also handles surface creation and presentation integration. For details, see [Instances and Adapters](#2.1).

Sources: [wgpu-core/src/instance.rs:90-121]()

### 2.2 Devices and Queues
`Device` and `Queue` manage logical GPU states, features, limits, device loss handling, error scopes, polling, resource transfers via `write_buffer`/`write_texture`, command submissions, and lifetime tracking [wgpu-core/src/device/resource.rs:1-60](), [wgpu-core/src/device/queue.rs:49-56](), [wgpu-core/src/device/life.rs:1-55](). For details, see [Devices and Queues](#2.2).

Sources: [wgpu-core/src/device/resource.rs:1-60](), [wgpu-core/src/device/queue.rs:49-56](), [wgpu-core/src/device/life.rs:1-55]()

### 2.3 Resources
GPU resource types include `Buffer` (mapping, `BufferSlice`, `BufferView`), `Texture` and `TextureView`, `Sampler`, `BindGroupLayout`, `BindGroup`, and `QuerySet`. They rely on usage flags, ID/storage registries, and resource lifecycles [wgpu-core/src/resource.rs:1-60](), [wgpu-core/src/binding_model.rs:1-50](). For details, see [Resources](#2.3).

Sources: [wgpu-core/src/resource.rs:1-60](), [wgpu-core/src/binding_model.rs:1-50]()

### 2.4 Render and Compute Pipelines
Shader module creation, `PipelineLayout`, `RenderPipelineDescriptor`, `ComputePipelineDescriptor`, pipeline caching, asynchronous creation, and shader interface validation are handled here [wgpu-core/src/pipeline.rs:1-80](), [wgpu-core/src/binding_model.rs:1-50](). For details, see [Render and Compute Pipelines](#2.4).

Sources: [wgpu-core/src/pipeline.rs:1-80](), [wgpu-core/src/binding_model.rs:1-50]()

### 2.5 Command Encoding
`CommandEncoder`, `RenderPass`, `ComputePass`, `RenderBundleEncoder`, and `RenderBundle` manage pass command streams, copy/clear operations, and command allocation [wgpu-core/src/command/mod.rs:1-30](), [wgpu-core/src/command/render.rs:88-110](), [wgpu-core/src/command/compute.rs:51-70](), [wgpu-core/src/command/bundle.rs:133-165](). For details, see [Command Encoding](#2.5).

Sources: [wgpu-core/src/command/mod.rs:1-30](), [wgpu-core/src/command/render.rs:88-110](), [wgpu-core/src/command/compute.rs:51-70](), [wgpu-core/src/command/bundle.rs:133-165]()

### 2.6 Backend Dispatch
The dispatch layer routes `wgpu` API calls to backends via the `dispatch_types!` macro, interface traits (`InstanceInterface`, `AdapterInterface`, `DeviceInterface`, `QueueInterface`), `ContextWgpuCore`, `ContextWebGpu`, and custom backends. For details, see [Backend Dispatch](#2.6).

Sources: [wgpu-core/src/lib.rs:1-10]()

### 2.7 Experimental Extensions
Experimental GPU feature extensions cover ray tracing (BLAS/TLAS, ray queries), mesh shading, cooperative matrices, and API specifications. For details, see [Experimental Extensions](#2.7).

Sources: [wgpu-core/src/device/mod.rs:1-30]()

---

# Page: Instances and Adapters

# Instances and Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [tests/src/init.rs](tests/src/init.rs)
- [wgpu-core/src/conv.rs](wgpu-core/src/conv.rs)
- [wgpu-core/src/instance.rs](wgpu-core/src/instance.rs)
- [wgpu-core/src/lib.rs](wgpu-core/src/lib.rs)
- [wgpu-core/src/present.rs](wgpu-core/src/present.rs)
- [wgpu-types/src/adapter.rs](wgpu-types/src/adapter.rs)
- [wgpu-types/src/backend.rs](wgpu-types/src/backend.rs)
- [wgpu-types/src/device.rs](wgpu-types/src/device.rs)
- [wgpu-types/src/instance.rs](wgpu-types/src/instance.rs)
- [wgpu-types/src/lib.rs](wgpu-types/src/lib.rs)
- [wgpu-types/src/render.rs](wgpu-types/src/render.rs)
- [wgpu-types/src/surface.rs](wgpu-types/src/surface.rs)
- [wgpu-types/src/texture.rs](wgpu-types/src/texture.rs)
- [wgpu-types/src/tokens.rs](wgpu-types/src/tokens.rs)
- [wgpu/src/lib.rs](wgpu/src/lib.rs)

</details>



This page documents the `Instance` type as the entry point to the wgpu API, the process of adapter enumeration and selection via `enumerate_adapters` and `request_adapter`, `RequestAdapterOptions`, surface creation and presentation handling, and adapter capability queries. It covers the data flow from the public `wgpu` API through `wgpu-core` down to the `wgpu-hal` implementations.

## Core Components Overview

The wgpu initialization process centers around two key types in the public API that delegate to `wgpu-core`:

1.  **`wgpu::Instance`**: Entry point for discovering graphics backends, wraps `wgpu_core::instance::Instance`. [wgpu/src/lib.rs:11-12](), [wgpu/src/api/instance.rs:34-36]()
2.  **`wgpu::Adapter`**: Represents a physical GPU device, wraps `wgpu_core::instance::Adapter`. [wgpu/src/api/adapter.rs:20-25]()

### Diagram: Initialization Flow and Code Entities

```mermaid
graph TD
    subgraph PublicAPI["wgpu crate API"]
        A["wgpu::Instance::new()"] --> B["wgpu::Instance::request_adapter()"]
        B --> C["wgpu::Adapter"]
        C --> D["wgpu::Adapter::request_device()"]
        D --> E["(wgpu::Device, wgpu::Queue)"]
    end
    
    subgraph CoreImpl["wgpu-core Implementation"]
        F["wgpu_core::instance::Instance"] --> G["Instance::request_adapter()"]
        G --> H["wgpu_core::instance::Adapter"]
        H --> I["Adapter::request_device()"]
        I --> J["wgpu_core::device::Device"]
    end
    
    subgraph HallLayer["wgpu-hal Layer"]
        K["hal::DynInstance"] --> L["hal::DynAdapter"]
        L --> M["hal::DynDevice"]
    end
    
    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
    
    F --> K
    H --> L
    J --> M
```

Sources: [wgpu-core/src/instance.rs:93-124](), [wgpu/src/api/instance.rs:58-101](), [wgpu/src/api/instance.rs:169-175]()

## Instance

The `wgpu_core::instance::Instance` struct serves as the entry point for `wgpu-core` and manages multiple backend implementations. It maintains a list of available backends and provides methods for adapter enumeration and selection.

### Instance Structure

The `wgpu_core::instance::Instance` struct maintains multiple HAL backend instances:

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `instance_per_backend` | `Vec<(Backend, Box<dyn hal::DynInstance>)>` | Successfully initialized HAL instances. [wgpu-core/src/instance.rs:96-96]() |
| `requested_backends` | `Backends` | Backends requested by the user. [wgpu-core/src/instance.rs:99-99]() |
| `supported_backends` | `Backends` | Backends compiled into the binary. [wgpu-core/src/instance.rs:108-108]() |
| `flags` | `InstanceFlags` | Configuration flags (e.g., validation, labels). [wgpu-core/src/instance.rs:110-110]() |
| `devices` | `InstanceDevices` | Tracks all devices created from this instance for polling. [wgpu-core/src/instance.rs:120-120]() |

Sources: [wgpu-core/src/instance.rs:89-121]()

### Backend Initialization

Each backend is initialized through the `Instance::try_add_hal()` helper method. This method uses conditional compilation (`#[cfg(...)]`) to only attempt initialization for backends that are compiled into the binary. [wgpu-core/src/instance.rs:157-191]()

### Diagram: try_add_hal() Logic

```mermaid
graph TD
    Start["Instance::new()"] --> TryAdd["Instance::try_add_hal()"]
    TryAdd --> CheckReq["Check Backends in InstanceDescriptor"]
    CheckReq --> BuildDesc["Build hal::InstanceDescriptor"]
    BuildDesc --> InitHAL["unsafe A::Instance::init(&hal_desc)"]
    InitHAL -->|Ok| Success["Push to instance_per_backend"]
    InitHAL -->|Err| Fail["Log debug error"]
```

Sources: [wgpu-core/src/instance.rs:123-191]()

## Adapters

Adapters represent physical graphics devices (GPUs) or software renderers.

### Adapter Enumeration and Selection

Adapters can be retrieved in two ways:
1.  **`enumerate_adapters`**: Returns all available adapters matching the specified backends. [wgpu/src/api/instance.rs:147-159]()
2.  **`request_adapter`**: Selects a single adapter based on `RequestAdapterOptions`. [wgpu/src/api/instance.rs:169-175]()

The utility function `initialize_adapter_from_env` allows selecting an adapter via the `WGPU_ADAPTER_NAME` environment variable. [tests/src/init.rs:110-163]()

### RequestAdapterOptions

When requesting an adapter, the following options influence the selection:

| Option | Type | Description |
| :--- | :--- | :--- |
| `power_preference` | `PowerPreference` | Prefers `LowPower` (integrated) or `HighPerformance` (discrete) GPUs. [wgpu-types/src/adapter.rs:88-100]() |
| `force_fallback_adapter` | `bool` | If true, only software adapters are considered. [wgpu-types/src/adapter.rs:105-105]() |
| `compatible_surface` | `Option<&Surface>` | Ensures the adapter can present to the given surface. [wgpu-types/src/adapter.rs:103-103]() |

Sources: [wgpu-types/src/adapter.rs:86-106]()

### Querying Adapter Capabilities

Once an adapter is obtained, its hardware capabilities and limits can be queried:

*   **`get_info()`**: Returns `AdapterInfo` (name, vendor, device ID, backend). [wgpu/src/api/adapter.rs:104-106]()
*   **`features()`**: Returns the set of `Features` supported by the hardware. [wgpu/src/api/adapter.rs:77-79]()
*   **`limits()`**: Returns the `Limits` (e.g., max texture size, max bind groups). [wgpu/src/api/adapter.rs:85-87]()
*   **`downlevel_capabilities()`**: Returns `DownlevelCapabilities`, which describes features that may not be available on older or less capable hardware. [wgpu/src/api/adapter.rs:93-95]()
*   **`get_texture_format_features()`**: Returns `TextureFormatFeatures` for a given `TextureFormat`, indicating its support for various usages. [wgpu/src/api/adapter.rs:131-133]()
*   **`is_surface_supported()`**: Checks if a specific surface is compatible with the adapter. [wgpu/src/api/adapter.rs:112-114]()

Sources: [wgpu/src/api/adapter.rs:75-139](), [wgpu-types/src/adapter.rs:110-112]()

## Data Flow: Public API to HAL

When a user calls `request_adapter` on a `wgpu::Instance`, the call is dispatched through the internal `DispatchInstance` to the underlying implementation (usually `ContextWgpuCore`).

### Diagram: Adapter Selection Data Flow

```mermaid
sequenceDiagram
    participant User as "wgpu::Instance"
    participant Dispatch as "DispatchInstance"
    participant Core as "wgpu_core::instance::Instance"
    participant HAL as "hal::DynInstance"

    User->>Dispatch: "request_adapter(options)"
    Dispatch->>Core: "request_adapter(options)"
    Core->>HAL: "enumerate_adapters()"
    HAL-->>Core: "Vec<ExposedAdapter>"
    Core->>Core: "Filter by Surface/Power/Fallback"
    Core-->>Dispatch: "AdapterId"
    Dispatch-->>User: "wgpu::Adapter"
```

Sources: [wgpu/src/api/instance.rs:169-175](), [wgpu-core/src/instance.rs:127-157]()

## Surface Compatibility and Presentation

Compatibility between an adapter and a surface is checked using `get_capabilities`. This returns `SurfaceCapabilities`, which includes supported `TextureFormat`s, `PresentMode`s, and `SurfaceColorSpace`s. [wgpu/src/api/surface.rs:55-57]()

### Surface Configuration

A surface must be configured for a specific `Device` before use. This process involves setting the `SurfaceConfiguration`, which defines the width, height, and format of the swapchain textures. [wgpu/src/api/surface.rs:119-124]()

### Getting Current Texture

The `Surface::get_current_texture` function retrieves the next texture from the swapchain for rendering, wrapped inside a `SurfaceOutput`. [wgpu-core/src/present.rs:154-176]()

Sources: [wgpu/src/api/surface.rs:51-124](), [wgpu-core/src/present.rs:154-176]()

## Implementation Details

### Device Polling

The `Instance` tracks all created devices in an `InstanceDevices` structure. This allows for `poll_all_devices`, which can block or check for completion of submissions across all devices associated with the instance. [wgpu-core/src/instance.rs:34-87]()

### Backend Dispatch

The `wgpu` crate uses a dispatch layer to route calls to either the native `wgpu-core` backend or the browser `webgpu` backend. This is established during `Instance::new` based on enabled features and platform. [wgpu/src/api/instance.rs:58-101]()

The `wgpu::Instance::new` function creates a `wgpu::Instance` which internally holds a `dispatch::DispatchInstance`. This `DispatchInstance` is an enum that can be either `ContextWgpuCore` (for native backends) or `ContextWebGpu` (for WebGPU in browsers). [wgpu/src/api/instance.rs:58-60]()

Sources: [wgpu-core/src/instance.rs:123-154](), [wgpu/src/api/instance.rs:58-101]()

---

# Page: Devices and Queues

# Devices and Queues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/tests/wgpu-validation/limit_buckets.rs](tests/tests/wgpu-validation/limit_buckets.rs)
- [tests/tests/wgpu-validation/main.rs](tests/tests/wgpu-validation/main.rs)
- [tests/tests/wgpu-validation/util.rs](tests/tests/wgpu-validation/util.rs)
- [wgpu-core/src/binding_model.rs](wgpu-core/src/binding_model.rs)
- [wgpu-core/src/command/bundle.rs](wgpu-core/src/command/bundle.rs)
- [wgpu-core/src/command/clear.rs](wgpu-core/src/command/clear.rs)
- [wgpu-core/src/command/compute.rs](wgpu-core/src/command/compute.rs)
- [wgpu-core/src/command/draw.rs](wgpu-core/src/command/draw.rs)
- [wgpu-core/src/command/mod.rs](wgpu-core/src/command/mod.rs)
- [wgpu-core/src/command/query.rs](wgpu-core/src/command/query.rs)
- [wgpu-core/src/command/render.rs](wgpu-core/src/command/render.rs)
- [wgpu-core/src/command/transfer.rs](wgpu-core/src/command/transfer.rs)
- [wgpu-core/src/device/life.rs](wgpu-core/src/device/life.rs)
- [wgpu-core/src/device/mod.rs](wgpu-core/src/device/mod.rs)
- [wgpu-core/src/device/queue.rs](wgpu-core/src/device/queue.rs)
- [wgpu-core/src/device/resource.rs](wgpu-core/src/device/resource.rs)
- [wgpu-core/src/error.rs](wgpu-core/src/error.rs)
- [wgpu-core/src/pipeline.rs](wgpu-core/src/pipeline.rs)
- [wgpu-core/src/resource.rs](wgpu-core/src/resource.rs)
- [wgpu/src/util/belt.rs](wgpu/src/util/belt.rs)

</details>



## Purpose and Scope

This page describes how logical GPU devices are created from adapters, how they are configured with features and limits, and how queues are used to submit work to the GPU. A `Device` represents a logical connection to the GPU and serves as a factory for creating resources. A `Queue` is the mechanism through which command buffers and direct data transfers are submitted for GPU execution.

For information about discovering and selecting adapters, see [Instances and Adapters](). For details on creating GPU resources like buffers and textures, see [Resources](). For information on recording commands, see [Command Encoding]().

Sources: [wgpu-core/src/device/mod.rs:1-42](), [wgpu-core/src/device/resource.rs:1-70]()

## Device Architecture

### Core Device Structure

The `Device` is the central object in `wgpu-core` representing a logical GPU device. It owns the underlying HAL device, tracks all created resources, and maintains validation state.

**Diagram: Device Core Components**

```mermaid
graph TB
    Device["Device"]
    HAL["raw: Box<dyn hal::DynDevice>"]
    Adapter["adapter: Arc<Adapter>"]
    Queue["queue: OnceCellOrLock<Weak<Queue>>"]
    Fence["fence: RwLock<Fence>"]
    Trackers["trackers: Mutex<DeviceTracker>"]
    Valid["valid: AtomicBool"]
    Features["features: wgt::Features"]
    Limits["limits: wgt::Limits"]
    
    Device --> HAL
    Device --> Adapter
    Device --> Queue
    Device --> Fence
    Device --> Trackers
    Device --> Valid
    Device --> Features
    Device --> Limits
```

Sources: [wgpu-core/src/device/resource.rs:54-63]()

The device maintains several internal resources for operation:

| Field | Purpose |
|-------|---------|
| `zero_buffer` | Internal buffer filled with zeros for clearing uninitialized resources |
| `command_allocator` | Pool of command encoders for reuse via `CommandAllocator` |
| `snatchable_lock` | Synchronization primitive `SnatchLock` for safe resource destruction |
| `device_lost_closure` | Callback invoked when device is lost |

Sources: [wgpu-core/src/device/mod.rs:36-37](), [wgpu-core/src/device/resource.rs:57-63]()

### Device Validity States

A device's validity is tracked separately from its encoder state using an `AtomicBool`. The device can be in one of several states:

| State | Condition | Behavior |
|-------|-----------|----------|
| **Valid** | `valid == true` | All operations proceed normally |
| **Invalid** | `valid == false` | Operations return validation errors |
| **Lost** | Device lost, `valid == false` | Operations fail, `device_lost_closure` invoked |

Sources: [wgpu-core/src/device/resource.rs:19-20]()

## Device Creation Process

### Requesting a Device

Devices are created by calling `Adapter::request_device()`. This process validates the requested configuration against adapter capabilities and creates both a device and its associated queue.

**Diagram: Device Creation Flow**

```mermaid
sequenceDiagram
    participant App as Application
    participant Adapter as Adapter
    participant HAL as hal::DynDevice
    participant Device as Device
    participant Queue as Queue
    
    App->>Adapter: request_device(desc)
    
    Note over Adapter: Validation Phase
    Adapter->>Adapter: validate_features(desc.required_features)
    Adapter->>Adapter: check_limits(desc.required_limits)
    
    Note over Adapter: HAL Device Creation
    Adapter->>HAL: open(features, limits)
    HAL-->>Adapter: OpenDevice { device, queue }
    
    Note over Device: Device Initialization
    Adapter->>Device: Device::new(hal_device, adapter, desc)
    Device->>Device: create_fence()
    Device->>Device: create_zero_buffer()
    
    Note over Queue: Queue Initialization
    Adapter->>Queue: Queue::new(device, hal_queue, desc, flags)
    Queue->>Queue: PendingWrites::new()
    Queue->>Queue: LifetimeTracker::new()
    
    Device-->>Adapter: Arc<Device>
    Queue-->>Adapter: Queue
```

Sources: [wgpu-core/src/instance.rs:486-629](), [wgpu-core/src/device/queue.rs:59-112]()

### Device Descriptor Configuration

The `DeviceDescriptor` specifies the device configuration:

```rust
pub type DeviceDescriptor<'a> = wgt::DeviceDescriptor<Label<'a>>;
```

Key aspects of the descriptor:
- `label`: Debug identifier for graphics debugging tools.
- `required_features`: Features that must be available (creation fails if unsupported).
- `required_limits`: Resource limits that must be satisfiable.

Sources: [wgpu-core/src/device/mod.rs:40-41]()

## Features and Limits

### Feature Validation

Features represent optional GPU capabilities. The device creation process validates that all `required_features` are supported by the adapter.

**Feature Categories:**
- Texture Features: e.g., `TEXTURE_COMPRESSION_BC`
- Compute Features: e.g., `TIMESTAMP_QUERY`, `PIPELINE_STATISTICS_QUERY`
- Advanced Features: e.g., Ray Tracing extensions

Sources: [wgpu-core/src/device/resource.rs:38-40]()

### Limits Validation

Limits define resource capacity constraints. During device creation, requested limits are validated against adapter limits to ensure requested maximums do not exceed adapter capabilities.

Sources: [wgpu-core/src/device/resource.rs:35-40]()

### Naga Validator Configuration

The `create_validator()` function configures Naga's shader validator based on device features and downlevel capabilities.

**Diagram: Feature to Capability Mapping**

```mermaid
graph LR
    Features["wgt::Features"]
    Validator["naga::valid::Validator"]
    Capabilities["naga::valid::Capabilities"]
    
    Features --> Capabilities
    Capabilities --> Validator
    
    Features --> F64["SHADER_F64 → Caps::FLOAT64"]
    Features --> F16["SHADER_F16 → Caps::SHADER_FLOAT16"]
    Features --> SUBGROUP["SUBGROUP → Caps::SUBGROUP"]
```

Sources: [wgpu-core/src/device/resource.rs:37-40]()

## Queue Architecture

### Queue Structure

Each device has a `Queue` wrapping `hal::DynQueue` that handles all command submission and direct GPU operations.

**Diagram: Queue Internal Organization**

```mermaid
graph TB
    Queue["Queue"]
    
    subgraph "Core Components"
        HAL["raw: Box<dyn hal::DynQueue>"]
        Device["device: Arc<Device>"]
    end
    
    subgraph "State Management"
        PendingWrites["pending_writes: Mutex<PendingWrites>"]
        LifeTracker["life_tracker: Mutex<LifetimeTracker>"]
    end
    
    Queue --> HAL
    Queue --> Device
    Queue --> PendingWrites
    Queue --> LifeTracker
```

Sources: [wgpu-core/src/device/queue.rs:49-56]()

### Pending Writes System

The `PendingWrites` structure maintains a private command encoder for operations that bypass standard command buffers, such as `queue_write_buffer` and `queue_write_texture`.

Sources: [wgpu-core/src/device/queue.rs:51-112]()

### Lifetime Tracking

The `LifetimeTracker` (`life_tracker`) manages GPU resource lifecycles by tracking active submissions and their associated resources (`ActiveSubmission`).

Sources: [wgpu-core/src/device/life.rs:25-56](), [wgpu-core/src/device/queue.rs:110-121]()

## Work Submission

### Queue Submit Flow

The submission process coordinates pending writes, command buffer validation, resource tracking, and HAL queue submission (`hal::DynQueue::submit`).

**Diagram: Complete Queue Submit Process**

```mermaid
sequenceDiagram
    participant App as Application
    participant Queue as Queue
    participant PendingWrites as PendingWrites
    participant HAL as hal::DynQueue
    participant Tracker as LifetimeTracker
    
    App->>Queue: submit(command_buffers)
    Queue->>PendingWrites: flush pending operations
    PendingWrites->>HAL: submit(pending_commands)
    
    loop For each command_buffer
        Queue->>HAL: submit(command_buffer)
        Queue->>Tracker: track_submission(encoders, resources)
    end
    
    Queue->>HAL: signal fence
```

Sources: [wgpu-core/src/device/queue.rs:650-1029]()

### Submission Index Management

Each successful submission is assigned a monotonically increasing `SubmissionIndex`, used to track completion and manage buffer mappings via `LifetimeTracker`.

Sources: [wgpu-core/src/device/life.rs:25-35]()

## Device Polling

Applications poll the device to process completed GPU work, invoke buffer mapping callbacks (`BufferMapPendingClosure`), and trigger `on_submitted_work_done` closures.

Sources: [wgpu-core/src/device/life.rs:174-192]()

## Resource Tracking

Resources are managed using `TrackingData` which allocates a `TrackerIndex` from a shared allocator (`SharedTrackerIndexAllocator`). The `SnatchGuard` mechanism protects against use-after-destroy race conditions on raw HAL resources.

Sources: [wgpu-core/src/resource.rs:57-79](), [wgpu-core/src/resource.rs:171-191]()

## Device Lifecycle Management

### Device Loss and Destruction

Devices handle device loss events via `DeviceLostInvocation` and callbacks. When dropping a `Device` or `Queue`, internal HAL resources and associated state are torn down gracefully.

Sources: [wgpu-core/src/device/mod.rs:177-192](), [wgpu-core/src/device/queue.rs:49-56]()

Sources: [wgpu-core/src/device/mod.rs:1-192](), [wgpu-core/src/device/resource.rs:1-63](), [wgpu-core/src/device/queue.rs:49-112](), [wgpu-core/src/device/life.rs:25-56](), [wgpu-core/src/resource.rs:57-79]()

---

# Page: Resources

# Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wgpu-core/src/binding_model.rs](wgpu-core/src/binding_model.rs)
- [wgpu-core/src/command/bundle.rs](wgpu-core/src/command/bundle.rs)
- [wgpu-core/src/command/clear.rs](wgpu-core/src/command/clear.rs)
- [wgpu-core/src/command/compute.rs](wgpu-core/src/command/compute.rs)
- [wgpu-core/src/command/draw.rs](wgpu-core/src/command/draw.rs)
- [wgpu-core/src/command/mod.rs](wgpu-core/src/command/mod.rs)
- [wgpu-core/src/command/query.rs](wgpu-core/src/command/query.rs)
- [wgpu-core/src/command/render.rs](wgpu-core/src/command/render.rs)
- [wgpu-core/src/command/transfer.rs](wgpu-core/src/command/transfer.rs)
- [wgpu-core/src/device/life.rs](wgpu-core/src/device/life.rs)
- [wgpu-core/src/device/mod.rs](wgpu-core/src/device/mod.rs)
- [wgpu-core/src/device/queue.rs](wgpu-core/src/device/queue.rs)
- [wgpu-core/src/device/resource.rs](wgpu-core/src/device/resource.rs)
- [wgpu-core/src/id.rs](wgpu-core/src/id.rs)
- [wgpu-core/src/pipeline.rs](wgpu-core/src/pipeline.rs)
- [wgpu-core/src/resource.rs](wgpu-core/src/resource.rs)
- [wgpu-core/src/storage.rs](wgpu-core/src/storage.rs)
- [wgpu/src/util/device.rs](wgpu/src/util/device.rs)

</details>



This document covers GPU resource management in `wgpu-core`, including buffers, textures, samplers, bind groups, and their lifecycle management. Resources are the fundamental GPU objects that hold data and state, managed by the `Device` and tracked throughout their lifetime.

## Resource Types and Hierarchy

Resources in `wgpu-core` are structured around several core types that represent different kinds of GPU objects. All resources are managed within a hierarchy that ensures they are associated with a parent `Device` and carry metadata for debugging and tracking.

### Core Resource Traits and Entities

The following diagram maps the natural language concepts of GPU resources to the specific code entities in `wgpu-core`.

Title: Resource Traits and Entities Mapping

```mermaid
graph TB
    subgraph "Resource Traits"
        ParentDevice["ParentDevice [wgpu-core/src/resource.rs:125-157]"]
        Labeled["Labeled [wgpu-core/src/resource.rs:206-220]"]
        ResourceType["ResourceType [wgpu-core/src/resource.rs:193-204]"]
        RawResourceAccess["RawResourceAccess [wgpu-core/src/resource.rs:171-191]"]
    end

    subgraph "Resource Entities"
        Buffer["Buffer [wgpu-core/src/resource.rs]"]
        Texture["Texture [wgpu-core/src/resource.rs]"]
        TextureView["TextureView [wgpu-core/src/resource.rs]"]
        Sampler["Sampler [wgpu-core/src/resource.rs]"]
        QuerySet["QuerySet [wgpu-core/src/resource.rs]"]
        BindGroupLayout["BindGroupLayout [wgpu-core/src/binding_model.rs]"]
        BindGroup["BindGroup [wgpu-core/src/binding_model.rs]"]
    end

    ParentDevice --> Buffer
    ParentDevice --> Texture
    ParentDevice --> TextureView
    ParentDevice --> Sampler
    ParentDevice --> QuerySet
    ParentDevice --> BindGroupLayout
    ParentDevice --> BindGroup
    
    Labeled --> Buffer
    Labeled --> Texture
    Labeled --> TextureView
    Labeled --> Sampler
    Labeled --> QuerySet
    Labeled --> BindGroupLayout
    Labeled --> BindGroup
    
    RawResourceAccess --> Buffer
    RawResourceAccess --> Texture
    RawResourceAccess --> QuerySet
```

Sources: [wgpu-core/src/resource.rs:125-157](), [wgpu-core/src/resource.rs:171-191](), [wgpu-core/src/resource.rs:193-204](), [wgpu-core/src/resource.rs:206-220]()

### Resource Tracking Infrastructure

Every trackable resource contains `TrackingData` [wgpu-core/src/resource.rs:57-80](), which links it to a `TrackerIndex` [wgpu-core/src/resource.rs:77-79](). This index is used by the `DeviceTracker` to manage transitions and barriers.

Title: Resource Tracking Infrastructure Data Flow

```mermaid
graph LR
    Resource["Resource"] --> TD["TrackingData [wgpu-core/src/resource.rs:57-80]"]
    TD --> TI["TrackerIndex [wgpu-core/src/resource.rs:77-79]"]
    TD --> STIA["SharedTrackerIndexAllocator"]
    
    STIA -- "alloc" --> TI
    TI -- "free" --> STIA
```

Sources: [wgpu-core/src/resource.rs:57-80]()

## Resource Lifecycle Management

### Creation Flow

Resources are created via device methods that allocate the underlying `wgpu-hal` resource and wrap it into reference-counted handles (`Arc`).

Title: Resource Creation Flow Sequence

```mermaid
sequenceDiagram
    participant D as Device [wgpu-core/src/device/resource.rs]
    participant HAL as wgpu-hal Backend

    D->>HAL: device.create_buffer(desc)
    HAL-->>D: raw_buffer
    D-->>D: Wrap in Arc<Buffer>
```

Sources: [wgpu-core/src/device/resource.rs:208-250]()

### Destruction and Snatching

`wgpu` uses a "snatching" mechanism for resource destruction via `Snatchable` and `SnatchGuard` [wgpu-core/src/snatch.rs:1-50](), `RawResourceAccess` [wgpu-core/src/resource.rs:171-191](). When a resource is destroyed, its raw handle is snatched, allowing concurrent GPU operations to finish safely.

Sources: [wgpu-core/src/resource.rs:171-191]()

## Buffer Management

### Buffer Structure

A `Buffer` represents a linear allocation of GPU memory [wgpu-core/src/resource.rs](). It tracks its mapping state (`BufferMapState`) and initialization status (`BufferInitTracker`) [wgpu-core/src/init_tracker.rs]().

Sources: [wgpu-core/src/resource.rs:427-448]()

### Buffer Mapping Flow

Mapping a buffer involves asynchronous state transitions handled via `BufferMapOperation` and completed through `UserClosures` [wgpu-core/src/device/mod.rs:174-210]() processed by `LifetimeTracker` [wgpu-core/src/device/life.rs:162-181]().

Sources: [wgpu-core/src/device/mod.rs:174-210](), [wgpu-core/src/device/life.rs:162-181]()

### `BufferSlice` and `BufferView`

`wgpu` provides `BufferSlice` and `BufferView` for safely accessing mapped regions and specifying sub-ranges for copies or bindings.

Sources: [wgpu-core/src/resource.rs:427-448]()

## Texture and TextureView

### Texture Resources

Textures use `TextureInner` to distinguish native textures from surface textures, alongside `TextureInitTracker` for initialization state [wgpu-core/src/resource.rs:665-702]().

Sources: [wgpu-core/src/resource.rs:665-702]()

### Texture Views

A `TextureView` acts as a subresource selector defining how a texture is interpreted by shaders and render passes [wgpu-core/src/resource.rs:759-775]().

Sources: [wgpu-core/src/resource.rs:759-775]()

## Binding Model: BindGroupLayout and BindGroup

### BindGroupLayout (BGL)

`BindGroupLayout` defines the expected layout and visibility of bindings (`BindGroupLayoutEntryError`, `CreateBindGroupLayoutError`) [wgpu-core/src/binding_model.rs:38-86]().

Sources: [wgpu-core/src/binding_model.rs:38-86]()

### BindGroup

`BindGroup` binds concrete resources (`BindingResource`) matching a `BindGroupLayout` [wgpu-core/src/binding_model.rs:322-375]().

Sources: [wgpu-core/src/binding_model.rs:322-375]()

## Samplers and QuerySets

### Samplers

Samplers configure texture filtering and wrapping modes [wgpu-core/src/resource.rs:608-620]().

Sources: [wgpu-core/src/resource.rs:608-620]()

### QuerySets

`QuerySet` manages occlusion, pipeline statistics, and timestamp queries [wgpu-core/src/resource.rs:888-903]().

Sources: [wgpu-core/src/resource.rs:888-903]()

## Resource Lifecycle and Submissions

Resources remain alive while referenced by `ActiveSubmission` in `LifetimeTracker` until GPU completion [wgpu-core/src/device/life.rs:27-56]().

Sources: [wgpu-core/src/device/life.rs:27-56]()

---

# Page: Render and Compute Pipelines

# Render and Compute Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.deny.toml](.deny.toml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [naga-cli/Cargo.toml](naga-cli/Cargo.toml)
- [naga/Cargo.toml](naga/Cargo.toml)
- [naga/fuzz/Cargo.toml](naga/fuzz/Cargo.toml)
- [wgpu-core/Cargo.toml](wgpu-core/Cargo.toml)
- [wgpu-core/src/command/bind.rs](wgpu-core/src/command/bind.rs)
- [wgpu-core/src/validation.rs](wgpu-core/src/validation.rs)
- [wgpu-hal/Cargo.toml](wgpu-hal/Cargo.toml)
- [wgpu-types/Cargo.toml](wgpu-types/Cargo.toml)
- [wgpu-types/src/compilation_info.rs](wgpu-types/src/compilation_info.rs)
- [wgpu/Cargo.toml](wgpu/Cargo.toml)
- [wgpu/src/api/bind_group_layout.rs](wgpu/src/api/bind_group_layout.rs)
- [wgpu/src/api/compute_pass.rs](wgpu/src/api/compute_pass.rs)
- [wgpu/src/api/compute_pipeline.rs](wgpu/src/api/compute_pipeline.rs)
- [wgpu/src/api/pipeline_layout.rs](wgpu/src/api/pipeline_layout.rs)
- [wgpu/src/api/query_set.rs](wgpu/src/api/query_set.rs)
- [wgpu/src/api/render_pass.rs](wgpu/src/api/render_pass.rs)
- [wgpu/src/api/render_pipeline.rs](wgpu/src/api/render_pipeline.rs)
- [wgpu/src/api/shader_module.rs](wgpu/src/api/shader_module.rs)

</details>



## Purpose and Scope

This page describes the creation and configuration of render and compute pipelines in `wgpu-core`. Pipelines encapsulate shader code, resource layouts, and fixed-function state into objects that can be efficiently bound during command encoding. This page covers shader module creation, pipeline layout configuration, render pipeline construction (including vertex, primitive, and fragment state), compute pipeline creation, and the validation and lifecycle of these objects.

For information about using pipelines in render and compute passes, see [Command Encoding](2.5). For details on bind groups and resource binding, see [Resources](2.3).

---

## Overview

Pipelines are immutable objects that configure the GPU's programmable and fixed-function stages. `wgpu-core` provides two main pipeline types:

- **Render Pipelines** (`RenderPipeline`): Configure the vertex processing, rasterization, and fragment processing stages for drawing geometry.
- **Compute Pipelines** (`ComputePipeline`): Configure a compute shader for general-purpose GPU computation.

Both pipeline types reference a `PipelineLayout` that defines the organization of resources (bind groups) and a `ShaderModule` containing compiled shader code. Pipelines are created via the `Device` and validated against device capabilities and limits.

**Key Code Entities:**
- `RenderPipeline` struct in [wgpu-core/src/pipeline.rs:151-196]()
- `ComputePipeline` struct in [wgpu-core/src/pipeline.rs:428-444]()
- `ShaderModule` struct in [wgpu-core/src/pipeline.rs:64-81]()
- `PipelineLayout` struct in [wgpu-core/src/binding_model.rs:21-43]()

Sources: [wgpu-core/src/pipeline.rs:64-444](), [wgpu-core/src/binding_model.rs:21-43]()

---

## Pipeline Architecture

Pipeline creation involves transforming high-level descriptors into hardware-specific objects.

```mermaid
graph TB
    subgraph "Application"
        App["Application Code"]
    end
    
    subgraph "wgpu Public API"
        DeviceAPI["Device"]
        ShaderDesc["ShaderModuleDescriptor"]
        RenderDesc["RenderPipelineDescriptor"]
        ComputeDesc["ComputePipelineDescriptor"]
    end
    
    subgraph "wgpu-core Pipeline Types"
        ShaderModule["ShaderModule<br/>- raw: hal::DynShaderModule<br/>- naga::Module<br/>- entry_points"]
        PipelineLayout["PipelineLayout<br/>- bind_group_layouts<br/>- immediate_size"]
        RenderPipeline["RenderPipeline<br/>- raw: hal::DynRenderPipeline<br/>- layout<br/>- vertex_steps<br/>- pass_context<br/>- strip_index_format"]
        ComputePipeline["ComputePipeline<br/>- raw: hal::DynComputePipeline<br/>- layout<br/>- late_sized_buffer_groups"]
    end
    
    subgraph "Shader Compilation (Naga)"
        NagaFront["naga::front<br/>wgsl/glsl/spv parsers"]
        NagaValid["naga::valid::Validator"]
        NagaBack["naga::back<br/>SPIR-V/MSL/HLSL/GLSL writers"]
    end
    
    subgraph "wgpu-hal"
        HalShader["hal::DynShaderModule"]
        HalRenderPipeline["hal::DynRenderPipeline"]
        HalComputePipeline["hal::DynComputePipeline"]
    end
    
    App --> ShaderDesc
    App --> RenderDesc
    App --> ComputeDesc
    
    DeviceAPI --> ShaderModule
    ShaderDesc --> NagaFront
    NagaFront --> NagaValid
    NagaValid --> NagaBack
    NagaBack --> HalShader
    HalShader --> ShaderModule
    
    DeviceAPI --> RenderPipeline
    DeviceAPI --> ComputePipeline
    
    RenderDesc --> RenderPipeline
    ComputeDesc --> ComputePipeline
    
    ShaderModule --> RenderPipeline
    ShaderModule --> ComputePipeline
    PipelineLayout --> RenderPipeline
    PipelineLayout --> ComputePipeline
    
    RenderPipeline --> HalRenderPipeline
    ComputePipeline --> HalComputePipeline
```

**Diagram: Pipeline Creation Flow**

This diagram shows how application descriptors flow through `wgpu`'s public API into `wgpu-core` pipeline objects, with shader modules being compiled through Naga and converted to backend-specific formats via `wgpu-hal`.

Sources: [wgpu-core/src/pipeline.rs:64-444](), [wgpu-core/src/device/resource.rs:1-100]()

---

## Shader Modules

Shader modules contain compiled shader code. `wgpu-core` accepts shaders in multiple formats via the `ShaderModuleSource` enum [wgpu-core/src/pipeline.rs:41-53]():

| Input Format | Feature Flag | Naga Frontend |
|--------------|--------------|---------------|
| WGSL | `wgsl` | `naga/wgsl-in` [wgpu-core/Cargo.toml:91-91]() |
| GLSL | `glsl` | `naga/glsl-in` [wgpu-core/Cargo.toml:94-94]() |
| SPIR-V | `spirv` | `naga/spv-in` [wgpu-core/Cargo.toml:97-97]() |

**Creation Process:**

1.  **Parsing**: Source code is parsed by the appropriate Naga frontend into `naga::Module`.
2.  **Validation**: The module is validated using `naga::valid::Validator` with device capabilities.
3.  **Backend Translation**: Naga backends generate target-specific shader code (SPIR-V for Vulkan, MSL for Metal, HLSL for DX12).
4.  **HAL Compilation**: Backend-specific compilation creates `hal::DynShaderModule`.

**Validation:**
Shader validation checks are performed using `create_validator()` [wgpu-core/src/device/resource.rs:35-35](), which configures Naga's validator with device-supported capabilities derived from `features_to_naga_capabilities` [wgpu-core/src/device/resource.rs:35-35]().

Sources: [wgpu-core/src/pipeline.rs:41-81](), [wgpu-core/src/device/resource.rs:35-35](), [wgpu-core/Cargo.toml:90-98]()

---

## Pipeline Layouts

Pipeline layouts define the organization of resources accessible to shaders, including bind group layouts and immediate data (push constants).

```mermaid
graph LR
    subgraph "PipelineLayout"
        BGL0["BindGroupLayout 0<br/>@group(0)"]
        BGL1["BindGroupLayout 1<br/>@group(1)"]
        BGL2["BindGroupLayout 2<br/>@group(2)"]
        BGL3["BindGroupLayout 3<br/>@group(3)"]
        Imm["immediate_size<br/>var&lt;immediate&gt;"]
    end
    
    subgraph "Shader Bindings"
        G0B0["@group(0) @binding(0)<br/>uniform buffer"]
        G0B1["@group(0) @binding(1)<br/>texture"]
        G1B0["@group(1) @binding(0)<br/>sampler"]
        ImmData["var&lt;immediate&gt; data"]
    end
    
    BGL0 --> G0B0
    BGL0 --> G0B1
    BGL1 --> G1B0
    Imm --> ImmData
    
    G0B0 -.validates against.-> BGL0
    G0B1 -.validates against.-> BGL0
    G1B0 -.validates against.-> BGL1
    ImmData -.validates against.-> Imm
```

**Diagram: Pipeline Layout Structure**

The pipeline layout maps shader `@group(N)` annotations to bind group layouts and validates immediate data declarations.

**Key Fields:**
- `bind_group_layouts`: Array of `BindGroupLayout` references [wgpu-core/src/binding_model.rs:29-30]().
- `immediate_size`: Size of immediate data storage in bytes [wgpu-core/src/pipeline.rs:121-121]().

Sources: [wgpu-core/src/binding_model.rs:21-43](), [wgpu-core/src/pipeline.rs:107-139]()

---

## Render Pipelines

Render pipelines configure the complete graphics pipeline from vertex input through fragment output.

### Render Pipeline Structure

```mermaid
graph TB
    subgraph "RenderPipeline Components"
        Layout["PipelineLayout"]
        
        subgraph "Shader Stages"
            VS["Vertex/Mesh/Task<br/>ShaderModule"]
            FS["Fragment<br/>ShaderModule"]
        end
        
        subgraph "Vertex State"
            VB["VertexBuffers<br/>layout & stride"]
            VA["VertexAttributes<br/>format & location"]
            VertexSteps["VertexStep[]<br/>stride calculations"]
        end
        
        subgraph "Primitive State"
            Topology["PrimitiveTopology<br/>TriangleList/LineList/etc"]
            StripIndex["strip_index_format<br/>Option&lt;IndexFormat&gt;"]
            CullMode["CullMode"]
            FrontFace["FrontFace"]
        end
        
        subgraph "Fragment State"
            Targets["ColorTargetState[]<br/>format & blend"]
            DepthStencil["DepthStencilState"]
            Multisample["MultisampleState"]
        end
        
        subgraph "Pass Context"
            PassCtx["RenderPassContext<br/>- attachment formats<br/>- sample_count<br/>- multiview_mask"]
        end
        
        subgraph "HAL Object"
            HalRP["hal::DynRenderPipeline"]
        end
    end
    
    VS --> HalRP
    FS --> HalRP
    VB --> VertexSteps
    VA --> VertexSteps
    VertexSteps --> HalRP
    Topology --> HalRP
    StripIndex --> HalRP
    CullMode --> HalRP
    FrontFace --> HalRP
    Targets --> PassCtx
    DepthStencil --> PassCtx
    Multisample --> PassCtx
    PassCtx --> HalRP
    Layout --> HalRP
```

**Diagram: Render Pipeline Components**

Sources: [wgpu-core/src/pipeline.rs:151-196](), [wgpu-core/src/device/mod.rs:62-66]()

### Vertex Processing

Render pipelines support traditional vertex shaders and modern mesh/task shaders. The `vertex_steps` field contains `VertexStep` structures [wgpu-core/src/pipeline.rs:452-456]() used for draw call validation:

```rust
pub struct VertexStep {
    pub stride: BufferAddress,
    pub last_stride: BufferAddress,
    pub mode: VertexStepMode,
}
```

These calculate buffer limits to ensure vertex/instance indices do not overflow buffer bounds during draw calls [wgpu-core/src/command/render.rs:1-100]().

Sources: [wgpu-core/src/pipeline.rs:452-456](), [wgpu-core/src/command/render.rs:41-41]()

### Render Pass Compatibility

Each `RenderPipeline` stores a `RenderPassContext` [wgpu-core/src/device/mod.rs:62-66]() describing the attachment configuration it was created for. When a pipeline is bound, it is validated using `RenderPassContext::check_compatible()` [wgpu-core/src/device/mod.rs:124-172]().

Sources: [wgpu-core/src/device/mod.rs:62-172](), [wgpu-core/src/command/render.rs:34-37]()

---

## Compute Pipelines

Compute pipelines consist of a single compute shader stage.

### Compute Pipeline Structure

```mermaid
graph TB
    subgraph "ComputePipeline"
        HalCP["hal::DynComputePipeline"]
        Device["Arc&lt;Device&gt;"]
        Layout["Arc&lt;PipelineLayout&gt;"]
        ShaderMod["Arc&lt;ShaderModule&gt;"]
        LateSized["LateSizedBufferGroup[]"]
        Label["label: String"]
        Tracking["TrackingData"]
    end
    
    Layout --> HalCP
    ShaderMod --> HalCP
    
    subgraph "ComputeShader"
        EntryPoint["@compute<br/>entry point"]
        Workgroup["@workgroup_size(x,y,z)"]
        Bindings["@group(N) @binding(M)<br/>resources"]
    end
    
    ShaderMod --> EntryPoint
    EntryPoint --> Workgroup
    EntryPoint --> Bindings
    
    Bindings -.validates.-> Layout
```

**Diagram: Compute Pipeline Structure**

**Late-Sized Buffers:**
The `late_sized_buffer_groups` field [wgpu-core/src/pipeline.rs:435-435]() records buffer bindings that require runtime size validation at dispatch time via `LateMinBufferBindingSizeMismatch` [wgpu-core/src/command/compute.rs:13-13]().

Sources: [wgpu-core/src/pipeline.rs:428-444](), [wgpu-core/src/command/compute.rs:133-148]()

---

## Async Pipeline Creation

`wgpu` supports asynchronous pipeline creation to avoid blocking the main thread during shader compilation and pipeline state object (PSO) generation.

1.  **Request**: The application calls `create_compute_pipeline_async` or `create_render_pipeline_async`.
2.  **Background Task**: `wgpu-core` performs validation and HAL compilation.
3.  **Completion**: A callback or future is resolved once the `hal::DynRenderPipeline` or `hal::DynComputePipeline` is ready.

Sources: [wgpu-core/src/device/resource.rs:1-100]() (Conceptual flow), [wgpu-core/src/device/mod.rs:176-182]() (User closures handling)

---

## Pipeline Caching

Pipeline caching allows `wgpu` to reuse previously compiled pipeline data.

-   **Storage**: Caches are stored as `PipelineCache` objects [wgpu-core/src/pipeline.rs:18-18]().
-   **Benefit**: Reduces frame stutters and application startup time by skipping expensive shader translation and driver-level PSO compilation.
-   **Backend Support**: Implemented via native backend mechanisms (e.g., Vulkan pipeline cache blobs).

Sources: [wgpu-core/src/pipeline.rs:15-30]()

---

## Summary Table

| Pipeline Type | Key Stages | Fixed-Function State | Primary Use Case |
|---------------|------------|----------------------|------------------|
| Render Pipeline | Vertex/Mesh → Fragment | Rasterization, Depth/Stencil, Blending | Geometry rendering |
| Compute Pipeline | Compute | None | GPGPU, physics, post-processing |

**Key Implementation Files:**
- Pipeline types: [wgpu-core/src/pipeline.rs]()
- Creation logic: [wgpu-core/src/device/resource.rs]()
- Render pass usage: [wgpu-core/src/command/render.rs]()
- Compute pass usage: [wgpu-core/src/command/compute.rs]()

Sources: [wgpu-core/src/pipeline.rs:1-500](), [wgpu-core/src/device/resource.rs:1-500](), [wgpu-core/src/command/render.rs:1-500](), [wgpu-core/src/command/compute.rs:1-250]()

---

# Page: Command Encoding

# Command Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/features/src/msaa_line/mod.rs](examples/features/src/msaa_line/mod.rs)
- [examples/features/src/water/mod.rs](examples/features/src/water/mod.rs)
- [tests/tests/wgpu-gpu/immediates.rs](tests/tests/wgpu-gpu/immediates.rs)
- [tests/tests/wgpu-gpu/vertex_indices/mod.rs](tests/tests/wgpu-gpu/vertex_indices/mod.rs)
- [wgpu-core/src/command/allocator.rs](wgpu-core/src/command/allocator.rs)
- [wgpu-core/src/command/compute_command.rs](wgpu-core/src/command/compute_command.rs)
- [wgpu-core/src/command/pass.rs](wgpu-core/src/command/pass.rs)
- [wgpu-core/src/command/render_command.rs](wgpu-core/src/command/render_command.rs)
- [wgpu-core/src/command/transition_resources.rs](wgpu-core/src/command/transition_resources.rs)
- [wgpu/src/api/render_bundle_encoder.rs](wgpu/src/api/render_bundle_encoder.rs)

</details>



This page documents how GPU commands are recorded and submitted in `wgpu`: the `CommandEncoder` type, `RenderPass`, `ComputePass`, `RenderBundleEncoder`/`RenderBundle`, pass command streams, copy/clear operations, and command allocation. For information about the GPU resources that commands operate on (buffers, textures, bind groups), see [Resources](#2.3). For information about render and compute pipelines that are bound during passes, see [Render and Compute Pipelines](#2.4). For how the queue submits completed command buffers, see [Devices and Queues](#2.2).

---

## Overview

Command encoding is a two-phase process: commands are first *recorded* into a `CommandEncoder`, which is then *finished* into a `CommandBuffer` and submitted to the `Queue`. The encoder enforces WebGPU's encoder-state rules — it can only be in one active pass at a time, and attempting invalid operations puts it into an error state.

**Command encoding component map:**

```mermaid
graph TD
    Device["Device (wgpu-core/src/device/resource.rs)"] -->|"create_command_encoder()"| CE["CommandEncoder\n(wgpu-core/src/command/encoder.rs)"]
    CE -->|"begin_render_pass()"| RP["RenderPass\n(wgpu-core/src/command/render.rs)"]
    CE -->|"begin_compute_pass()"| CP["ComputePass\n(wgpu-core/src/command/compute.rs)"]
    CE -->|"copy_buffer_to_buffer(), etc."| Copy["Copy Operations\n(wgpu-core/src/command/transfer.rs)"]
    CE -->|"clear_buffer(), clear_texture()"| Clear["Clear Operations\n(wgpu-core/src/command/clear.rs)"]
    CE -->|"write_timestamp(), resolve_query_set()"| Query["Query Operations\n(wgpu-core/src/command/query.rs)"]
    CE -->|"finish()"| CB["CommandBuffer (wgpu-core/src/command/encoder.rs)"]
    CB -->|"Queue::submit()"| Queue["Queue (wgpu-core/src/device/queue.rs)"]
    Device -->|"create_render_bundle_encoder()"| RBE["RenderBundleEncoder\n(wgpu-core/src/command/bundle.rs)"]
    RBE -->|"finish()"| RB["RenderBundle"]
    RB -->|"execute_bundles()"| RP
```

Sources: [wgpu-core/src/command/mod.rs:1-88](), [wgpu-core/src/command/render.rs:1-49](), [wgpu-core/src/command/compute.rs:1-37](), [wgpu-core/src/command/bundle.rs:1-75]()

---

## CommandEncoder and Command Allocation

### Lifecycle and States

`CommandEncoder` tracks its state using the internal `CommandEncoderStatus` enum. Each state corresponds to a WebGPU encoder state.

| `CommandEncoderStatus` variant | Meaning | Allowed operations |
|---|---|---|
| `Recording(CommandBufferMutable)` | Open; ready to record | All encoder methods (copy, clear, pass begin, etc.) |
| `Locked(CommandBufferMutable)` | Locked by an active render or compute pass | None — any call immediately errors the encoder |
| `Error(EncoderErrorState)` | A previous command produced an error | None — errors propagate to `finish()` |
| `Finished(CommandBufferMutable)` | Recording is complete; ready for submission | None |
| `Consumed` | The encoder has already been used | None |

**Encoder state machine:**

```mermaid
stateDiagram-v2
    [*] --> Recording: "create_command_encoder()"
    Recording --> Locked: "begin_render_pass() / begin_compute_pass()"
    Locked --> Recording: "RenderPass::end() / ComputePass::end()"
    Recording --> Finished: "finish() -> CommandBuffer"
    Recording --> Error: "validation failure"
    Locked --> Error: "illegal encoder use while locked"
    Error --> Finished: "finish() (returns error)"
    Finished --> Consumed: "Queue::submit()"
    Consumed --> [*]
```

Sources: [wgpu-core/src/command/mod.rs:146-195](), [wgpu-core/src/command/encoder.rs:1-59]()

### Command Allocation

Under the hood, `wgpu-core` manages underlying hardware command encoders using `CommandAllocator`. The `CommandAllocator` maintains a pool of free `wgpu_hal::CommandEncoder` instances owned by the `Device` to avoid frequent re-allocation overheads.

**Command allocation and encoding data flow:**

```mermaid
graph TD
    Device["Device"] -->|"CommandAllocator::acquire_encoder()"| CA["CommandAllocator\n(wgpu-core/src/command/allocator.rs)"]
    CA -->|"Takes from free pool or creates new"| RawCE["Box<dyn hal::DynCommandEncoder>\n(wgpu-core/src/command/allocator.rs)"]
    CA -->|"release_encoder()"| FreePool["free_encoders: Mutex<Vec<Box<dyn hal::DynCommandEncoder>>>"]
    Device -->|"create_command_encoder()"| UserCE["CommandEncoder\n(wgpu-core/src/command/encoder.rs)"]
```

Sources: [wgpu-core/src/command/allocator.rs:1-52](), [wgpu-core/src/command/encoder.rs:1-59]()

---

## RenderPass and Pass Command Streams

`RenderPass` records rendering commands — pipeline binding, vertex/index buffers, draw calls — into the parent encoder.

### Pass Command Streams (`RenderCommand`)

Commands issued inside a render pass are serialized into a command stream consisting of `RenderCommand` (or `ArcRenderCommand` where resource IDs are resolved into `Arc` references).

```mermaid
graph TD
    RP["RenderPass API Calls"] --> RC["RenderCommand<R>\n(wgpu-core/src/command/render_command.rs)"]
    RC --> SetBG["SetBindGroup"]
    RC --> SetPipe["SetPipeline"]
    RC --> Draw["Draw / DrawIndexed"]
    RC --> Immed["SetImmediate"]
    RC --> ArcRC["ArcRenderCommand (ArcReferences)\n(wgpu-core/src/command/render_command.rs)"]
```

Sources: [wgpu-core/src/command/render_command.rs:1-131](), [wgpu-core/src/command/pass.rs:1-125]()

### Attachments and Immediates

Render passes accept color attachments, depth-stencil attachments, and timestamp writes, governed by `LoadOp`, `StoreOp`, and `PassChannel`. Additionally, passes manage push constants / immediates via `ImmediateState` and `set_immediates`.

Sources: [wgpu-core/src/command/render.rs:59-249](), [wgpu-core/src/command/pass.rs:35-105]()

---

## ComputePass

`ComputePass` records compute dispatch commands and storage/buffer transitions using `ComputeCommand` and `ArcComputeCommand`.

```mermaid
graph TD
    CP["ComputePass API Calls"] --> CC["ComputeCommand<R>\n(wgpu-core/src/command/compute_command.rs)"]
    CC --> SetBG["SetBindGroup"]
    CC --> SetPipe["SetPipeline"]
    CC --> Dispatch["DispatchWorkgroups / Indirect"]
    CC --> Transition["TransitionResources"]
    CC --> ArcCC["ArcComputeCommand (ArcReferences)\n(wgpu-core/src/command/compute_command.rs)"]
```

Sources: [wgpu-core/src/command/compute_command.rs:1-70](), [wgpu-core/src/command/compute.rs:51-67]()

---

## RenderBundleEncoder and RenderBundle

A `RenderBundle` is a pre-recorded sequence of commands that can be replayed on a command encoder via render passes.

### Purpose and Isolation

Render bundles are *isolated*: draw calls within a bundle depend solely on the pipeline and state established within the bundle itself. Vertex buffers or pipelines set in the `RenderPass` before executing the bundle do not leak into the bundle.

```mermaid
flowchart LR
    D["Device"] -->|"create_render_bundle_encoder"| RBE["RenderBundleEncoder\n(wgpu/src/api/render_bundle_encoder.rs)"]
    RBE -->|"set_pipeline, draw, ..."| Record["Record commands"]
    Record --> RBE
    RBE -->|"finish()"| RB["RenderBundle"]
    RP["RenderPass"] -->|"execute_bundles()"| Replay["Replay commands"]
```

Sources: [wgpu/src/api/render_bundle_encoder.rs:1-158](), [examples/features/src/msaa_line/mod.rs:41-97]()

---

## Buffer and Texture Copy Operations & Resource Transitions

Copy operations and explicit resource transitions are recorded directly on the `CommandEncoder` and processed in `wgpu-core`.

### Copy Functions & Transitions

| Method / Operation | Description |
|---|---|
| `copy_buffer_to_buffer` | Copies data between buffers ([wgpu-core/src/command/transfer.rs:1-38]()) |
| `copy_buffer_to_texture` | Uploads buffer data to a texture |
| `copy_texture_to_buffer` | Downloads texture data to a buffer |
| `copy_texture_to_texture` | Copies data between textures |
| `transition_resources` | Explicitly transitions buffers and texture states and inserts pipeline barriers ([wgpu-core/src/command/transition_resources.rs:1-128]()) |

Sources: [wgpu-core/src/command/transfer.rs:1-38](), [wgpu-core/src/command/transition_resources.rs:1-128]()

---

# Page: Backend Dispatch

# Backend Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cts_runner/fail.lst](cts_runner/fail.lst)
- [cts_runner/skip.lst](cts_runner/skip.lst)
- [cts_runner/test.lst](cts_runner/test.lst)
- [deno_webgpu/device.rs](deno_webgpu/device.rs)
- [examples/standalone/custom_backend/src/custom.rs](examples/standalone/custom_backend/src/custom.rs)
- [player/src/lib.rs](player/src/lib.rs)
- [wgpu-core-remote/src/global/device.rs](wgpu-core-remote/src/global/device.rs)
- [wgpu-core/src/as_hal.rs](wgpu-core/src/as_hal.rs)
- [wgpu-core/src/device/trace.rs](wgpu-core/src/device/trace.rs)
- [wgpu-core/src/device/trace/record.rs](wgpu-core/src/device/trace/record.rs)
- [wgpu/src/api/adapter.rs](wgpu/src/api/adapter.rs)
- [wgpu/src/api/blas.rs](wgpu/src/api/blas.rs)
- [wgpu/src/api/buffer.rs](wgpu/src/api/buffer.rs)
- [wgpu/src/api/command_encoder.rs](wgpu/src/api/command_encoder.rs)
- [wgpu/src/api/device.rs](wgpu/src/api/device.rs)
- [wgpu/src/api/instance.rs](wgpu/src/api/instance.rs)
- [wgpu/src/api/queue.rs](wgpu/src/api/queue.rs)
- [wgpu/src/api/surface.rs](wgpu/src/api/surface.rs)
- [wgpu/src/api/texture.rs](wgpu/src/api/texture.rs)
- [wgpu/src/api/texture_view.rs](wgpu/src/api/texture_view.rs)
- [wgpu/src/api/tlas.rs](wgpu/src/api/tlas.rs)
- [wgpu/src/backend/mod.rs](wgpu/src/backend/mod.rs)
- [wgpu/src/backend/webgpu.rs](wgpu/src/backend/webgpu.rs)
- [wgpu/src/backend/wgpu_core.rs](wgpu/src/backend/wgpu_core.rs)
- [wgpu/src/dispatch.rs](wgpu/src/dispatch.rs)
- [wgpu/src/util/init.rs](wgpu/src/util/init.rs)

</details>



The purpose of this page is to explain the dispatch layer that routes `wgpu` public API calls to the appropriate backend implementations (`wgpu-core`, browser `WebGPU`, or custom backends). It covers the `dispatch_types!` macro, the core interface traits (`InstanceInterface`, `AdapterInterface`, `DeviceInterface`, `QueueInterface`), the concrete contexts (`ContextWgpuCore`, `ContextWebGpu`), and custom backend support.

Sources: [wgpu/src/dispatch.rs:1-10](), [wgpu/src/backend/wgpu_core.rs:36-45](), [wgpu/src/backend/webgpu.rs:55-64]()

## Architecture Overview

The backend dispatch system uses a multi-layered architecture where public API types wrap internal dispatch types (`DispatchInstance`, `DispatchAdapter`, `DispatchDevice`, `DispatchQueue`). These dispatch types implement object-safe interface traits, allowing `wgpu` to route calls polymorphically or statically depending on compilation flags.

### Diagram: Backend Dispatch Layer Routing

```mermaid
graph TB
    subgraph "Public API Layer"
        Instance["crate::api::instance::Instance"]
        Adapter["crate::api::adapter::Adapter"] 
        Device["crate::api::device::Device"]
        Queue["crate::api::queue::Queue"]
    end

    subgraph "Dispatch Enums"
        DispatchInstance["crate::dispatch::DispatchInstance"]
        DispatchAdapter["crate::dispatch::DispatchAdapter"]
        DispatchDevice["crate::dispatch::DispatchDevice"]
        DispatchQueue["crate::dispatch::DispatchQueue"]
    end

    subgraph "Interface Traits"
        InstanceInterface["crate::dispatch::InstanceInterface"]
        AdapterInterface["crate::dispatch::AdapterInterface"] 
        DeviceInterface["crate::dispatch::DeviceInterface"]
        QueueInterface["crate::dispatch::QueueInterface"]
    end

    subgraph "Backend Implementations"
        ContextWgpuCore["crate::backend::wgpu_core::ContextWgpuCore"]
        ContextWebGpu["crate::backend::webgpu::ContextWebGpu"]
        CustomBackend["crate::backend::custom::*"]
    end

    Instance -- ".inner" --> DispatchInstance
    Adapter -- ".inner" --> DispatchAdapter
    Device -- ".inner" --> DispatchDevice
    Queue -- ".inner" --> DispatchQueue

    DispatchInstance -- "implements" --> InstanceInterface
    DispatchAdapter -- "implements" --> AdapterInterface
    DispatchDevice -- "implements" --> DeviceInterface
    DispatchQueue -- "implements" --> QueueInterface

    ContextWgpuCore -.-> InstanceInterface
    ContextWgpuCore -.-> AdapterInterface
    ContextWgpuCore -.-> DeviceInterface
    ContextWgpuCore -.-> QueueInterface

    ContextWebGpu -.-> InstanceInterface
    ContextWebGpu -.-> AdapterInterface
    ContextWebGpu -.-> DeviceInterface
    ContextWebGpu -.-> QueueInterface

    CustomBackend -.-> InstanceInterface
    CustomBackend -.-> AdapterInterface
    CustomBackend -.-> DeviceInterface
    CustomBackend -.-> QueueInterface
```

Sources: [wgpu/src/dispatch.rs:1-12](), [wgpu/src/backend/wgpu_core.rs:36-45](), [wgpu/src/backend/webgpu.rs:55-64]()

## Interface Traits

The dispatch layer defines interface traits in `wgpu/src/dispatch.rs` that abstract all operations across backends [wgpu/src/dispatch.rs:6-10](). All interface traits inherit from `CommonTraits` (`AsAny + Any + Debug + WasmNotSendSync`) [wgpu/src/dispatch.rs:90]().

### Core Interface Traits

| Interface | Key Methods | Source |
|-----------|-------------|--------|
| `InstanceInterface` | `new`, `create_surface`, `request_adapter`, `poll_all_devices`, `enumerate_adapters` | [wgpu/src/dispatch.rs:92-114]() |
| `AdapterInterface` | `request_device`, `is_surface_supported`, `features`, `limits`, `get_info` | [wgpu/src/dispatch.rs:116-140]() |
| `DeviceInterface` | `create_shader_module`, `create_bind_group`, `create_render_pipeline`, `create_buffer`, `create_texture` | [wgpu/src/dispatch.rs:142-195]() |
| `QueueInterface` | `submit`, `write_buffer`, `write_texture`, `on_submitted_work_done` | [wgpu/src/dispatch.rs:197-235]() |

Sources: [wgpu/src/dispatch.rs:6-10](), [wgpu/src/dispatch.rs:90-235]()

## Backend Implementations

### ContextWgpuCore (Native Backend)

`ContextWgpuCore` wraps native `wgpu-core` structures and routes calls through `wgc::instance::Instance` [wgpu/src/backend/wgpu_core.rs:36-45](). It provides unsafe helper functions to bridge between `wgpu-core` and `wgpu-hal` (`instance_as_hal`, `adapter_as_hal`, `device_as_hal`) [wgpu/src/backend/wgpu_core.rs:53-217]().

### Diagram: ContextWgpuCore Code Entity Mapping

```mermaid
graph LR
    subgraph "Dispatch Wrappers"
        CWC["crate::backend::wgpu_core::ContextWgpuCore"]
        CA["crate::backend::wgpu_core::CoreAdapter"]
        CD["crate::backend::wgpu_core::CoreDevice"]
        CQ["crate::backend::wgpu_core::CoreQueue"]
    end

    subgraph "wgpu-core Internals"
        WgcInstance["wgpu_core::instance::Instance"]
        WgcAdapter["wgpu_core::instance::Adapter"]
        WgcDevice["wgpu_core::device::Device"]
        WgcQueue["wgpu_core::device::queue::Queue"]
    end

    CWC -- "wraps Arc" --> WgcInstance
    CA -- "wraps Arc" --> WgcAdapter
    CD -- "wraps Arc" --> WgcDevice
    CQ -- "wraps Arc" --> WgcQueue
```

Sources: [wgpu/src/backend/wgpu_core.rs:36-208]()

### ContextWebGpu (Browser Backend)

`ContextWebGpu` routes calls directly to the browser WebGPU API using `wasm-bindgen` and `webgpu_sys` [wgpu/src/backend/webgpu.rs:55-64](). It converts JavaScript validation, out-of-memory, and internal errors into native `crate::Error` types [wgpu/src/backend/webgpu.rs:74-97]().

Sources: [wgpu/src/backend/webgpu.rs:55-97]()

## Dispatch Types and Macros

The dispatch system utilizes macro-generated enums (`DispatchInstance`, `DispatchAdapter`, `DispatchDevice`, `DispatchQueue`) to delegate calls statically or dynamically. 

When a method on `crate::Device` is invoked [wgpu/src/api/device.rs:20](), it calls the corresponding method on `dispatch::DispatchDevice`, which matches on the active backend variant (`Core`, `Web`, or `Custom`) and executes the implementation defined by `DeviceInterface` [wgpu/src/dispatch.rs:142-195]().

Sources: [wgpu/src/api/device.rs:20](), [wgpu/src/dispatch.rs:142-195]()

## Custom Backend Support

When the `custom` feature flag is enabled, custom backends can be registered via `Device::as_custom` and `Device::from_custom` [wgpu/src/api/device.rs:48-60](). These interact directly with types implementing `DeviceInterface` and other interface traits [wgpu/src/dispatch.rs:34-40]().

Sources: [wgpu/src/api/device.rs:48-60](), [wgpu/src/dispatch.rs:34-40]()

---

# Page: Experimental Extensions

# Experimental Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/features/src/ray_cube_compute/mod.rs](examples/features/src/ray_cube_compute/mod.rs)
- [examples/features/src/ray_cube_fragment/mod.rs](examples/features/src/ray_cube_fragment/mod.rs)
- [examples/features/src/ray_cube_normals/mod.rs](examples/features/src/ray_cube_normals/mod.rs)
- [examples/features/src/ray_scene/mod.rs](examples/features/src/ray_scene/mod.rs)
- [examples/features/src/ray_shadows/mod.rs](examples/features/src/ray_shadows/mod.rs)
- [examples/features/src/ray_traced_triangle/mod.rs](examples/features/src/ray_traced_triangle/mod.rs)
- [naga/tests/in/wgsl/ray-tracing-pipeline.wgsl](naga/tests/in/wgsl/ray-tracing-pipeline.wgsl)
- [naga/tests/out/spv/wgsl-ray-tracing-pipeline.spvasm](naga/tests/out/spv/wgsl-ray-tracing-pipeline.spvasm)
- [naga/tests/out/spv/wgsl-ray-tracing-pipeline.spvasm.glsl](naga/tests/out/spv/wgsl-ray-tracing-pipeline.spvasm.glsl)
- [naga/tests/out/wgsl/wgsl-primitive-index-mesh-shader.wgsl](naga/tests/out/wgsl/wgsl-primitive-index-mesh-shader.wgsl)
- [naga/tests/out/wgsl/wgsl-ray-tracing-pipeline.wgsl](naga/tests/out/wgsl/wgsl-ray-tracing-pipeline.wgsl)
- [tests/src/params.rs](tests/src/params.rs)
- [wgpu-core/src/command/ray_tracing.rs](wgpu-core/src/command/ray_tracing.rs)
- [wgpu-core/src/device/ray_tracing.rs](wgpu-core/src/device/ray_tracing.rs)
- [wgpu-core/src/ray_tracing.rs](wgpu-core/src/ray_tracing.rs)
- [wgpu-types/src/features.rs](wgpu-types/src/features.rs)

</details>



This page documents `wgpu`'s experimental GPU feature extensions, which provide access to advanced hardware capabilities not yet standardized in WebGPU. These features are guarded by specific `Features` flags and often require the `EXPERIMENTAL_RAY_QUERY`, `EXPERIMENTAL_MESH_SHADER`, or `EXPERIMENTAL_COOPERATIVE_MATRIX` flags to be enabled during device creation [wgpu-core/src/device/ray_tracing.rs:54-56]().

## Ray Tracing

`wgpu` implements hardware-accelerated ray tracing through Acceleration Structures. The implementation follows a two-level hierarchy: Bottom-Level Acceleration Structures (BLAS) containing geometry, and Top-Level Acceleration Structures (TLAS) containing instances of BLAS.

### Acceleration Structure Hierarchy

The ray tracing data flow involves creating geometries, building a BLAS, and then referencing that BLAS within a TLAS via `TlasInstance`.

| Entity | Role | Key Structs |
| :--- | :--- | :--- |
| **BLAS** | Contains actual vertex/index or AABB data. | `Blas`, `BlasTriangleGeometry`, `BlasAabbGeometry` |
| **TLAS** | Contains a list of instances with transforms. | `Tlas`, `TlasInstance`, `TlasPackage` |
| **Shader** | Queries the TLAS to perform intersection tests. | `EXPERIMENTAL_RAY_QUERY` |

Sources: [wgpu-core/src/ray_tracing.rs:1-30]()

### Code Entity Space: Ray Tracing Resources

The following diagram shows the relationship between the public API types and the internal `wgpu-core` resource management, bridging high-level operations to concrete code entities.

#### Diagram: Ray Tracing Resource Relationship
```mermaid
graph TD
    subgraph "Public API wgpu"
        Device_create_blas["Device::create_blas"] --> Blas["Blas"]
        Device_create_tlas["Device::create_tlas"] --> Tlas["Tlas"]
        TlasInstance_new["TlasInstance::new"] --> TlasInstance["TlasInstance"]
        TlasInstance -- "references" --> Blas
    end

    subgraph "Core Implementation wgpu-core"
        Blas --> CoreBlas["resource::Blas"]
        Tlas --> CoreTlas["resource::Tlas"]
        CommandEncoder_build_acceleration_structures["CommandEncoder::build_acceleration_structures"]
    end

    subgraph "Hardware Abstraction wgpu-hal"
        CoreBlas --> HalApi["hal::Api::AccelerationStructure"]
        CoreTlas --> HalApi2["hal::Api::AccelerationStructure"]
    end

    CommandEncoder_build_acceleration_structures -- "encodes" --> HalApi
    CommandEncoder_build_acceleration_structures -- "encodes" --> HalApi2
```
Sources: [wgpu-core/src/device/ray_tracing.rs:24-48](), [wgpu-core/src/command/ray_tracing.rs:104-108]()

### Building Acceleration Structures

Acceleration structures must be built on the GPU before use. This is performed via `CommandEncoder::build_acceleration_structures` [wgpu-core/src/command/ray_tracing.rs:104-108]().

1.  **BLAS Creation**: Define geometry sizes using `BlasGeometrySizeDescriptors` [wgpu-core/src/device/ray_tracing.rs:27-27](). The `Device::create_blas` function takes a `BlasDescriptor` and `BlasGeometrySizeDescriptors` to create a `Blas` object [wgpu-core/src/device/ray_tracing.rs:24-48]().
2.  **TLAS Creation**: Define the maximum instance count [wgpu-core/src/ray_tracing.rs:73-74](). The `Device::create_tlas` function takes a `CreateTlasDescriptor` to create a `Tlas` object [wgpu-core/src/device/ray_tracing.rs:150-155]().
3.  **Encoding the Build**:
    *   `BlasBuildEntry`: Combines a `Blas` handle with its source geometry (vertex/index buffers) [wgpu-core/src/command/ray_tracing.rs:106-106]().
    *   `TlasPackage`: Combines a `Tlas` handle with an iterator of `TlasInstance` [wgpu-core/src/command/ray_tracing.rs:107-107]().

An example of building a BLAS and TLAS can be seen in the `ray_shadows` example [examples/features/src/ray_shadows/mod.rs:139-155]().

Sources: [wgpu-core/src/command/ray_tracing.rs:104-163](), [examples/features/src/ray_shadows/mod.rs:139-155]()

### Ray Queries in Shaders

To use ray tracing in shaders, the `EXPERIMENTAL_RAY_QUERY` feature must be enabled [wgpu-core/src/device/ray_tracing.rs:55-55](). Naga translates WGSL ray query intrinsics to backend-specific instructions (e.g., `OpRayQueryInitializeKHR` in SPIR-V) [naga/tests/out/spv/wgsl-ray-tracing-pipeline.spvasm:6-7]().

The `ray_cube_compute` example demonstrates ray queries in a compute shader [examples/features/src/ray_cube_compute/mod.rs:122-126](), while `ray_cube_normals` shows it using `EXPERIMENTAL_RAY_HIT_VERTEX_RETURN` to retrieve vertex data from ray hits [examples/features/src/ray_cube_normals/mod.rs:113-115]().

Sources: [naga/tests/in/wgsl/ray-tracing-pipeline.wgsl:1-20](), [examples/features/src/ray_cube_compute/mod.rs:122-126]()

### BLAS Compaction

After a BLAS is built, it can be compacted to reduce its memory footprint. This is an asynchronous process managed through specialized builder and state transitions in `wgpu-core`.

Sources: [wgpu-core/src/ray_tracing.rs:173-174]()

## Mesh Shading

Mesh shading replaces the traditional Input Assembler and Vertex Shader stages with Task and Mesh shaders, allowing for more flexible geometry processing.

### Mesh Shader Pipeline

The pipeline introduces specialized stages:
*   **Task Shader**: Optional stage for coarse-grained culling and work distribution.
*   **Mesh Shader**: Generates meshlets (small batches of vertices and primitives) for the rasterizer.

#### Diagram: Mesh Shading Data Flow
```mermaid
graph LR
    subgraph "PipelineState"
        FeatureCheck["EXPERIMENTAL_MESH_SHADER"] --> RenderPipeline["RenderPipeline"]
    end

    subgraph "ExecutionFlow"
        DrawMeshTasks["draw_mesh_tasks"] --> TaskShader["TaskShader"]
        TaskShader --> MeshShader["MeshShader"]
        MeshShader --> Rasterizer["Rasterizer"]
    end

    subgraph "NagaIR"
        EntryPointMesh["EntryPoint::Mesh"]
        EntryPointTask["EntryPoint::Task"]
    end

    RenderPipeline --> EntryPointMesh
    RenderPipeline --> EntryPointTask
```
Sources: [wgpu-types/src/features.rs:1-15]()

## Cooperative Matrices

The `EXPERIMENTAL_COOPERATIVE_MATRIX` extension provides access to hardware-accelerated Matrix-Multiply-Accumulate (MMA) operations, typically found on Tensor Cores (NVIDIA) or Matrix Cores (AMD).

### Implementation Details

*   **Hardware Acceleration**: These operations allow a whole group of threads (a subgroup/warp) to cooperate in loading, storing, and multiplying small matrices.
*   **Data Layout**: Matrices are stored in backend-defined layouts optimized for tensor core hardware.
*   **Shader Integration**: Shaders utilize specialized cooperative types translated from experimental WGSL or SPIR-V inputs.

Sources: [wgpu-types/src/features.rs:1-15]()

## Feature Validation and Limits

Experimental features are subject to strict validation in `wgpu-core`.

*   **Feature Gating**: All experimental calls check for required features using `device.require_features()` [wgpu-core/src/device/ray_tracing.rs:55-55]().
*   **Resource Limits**: Ray tracing and mesh shading introduce new limits, such as `max_blas_geometry_count` and `max_tlas_instance_count` [wgpu-core/src/ray_tracing.rs:44-49]().
*   **Alignment**: Acceleration structure buffers have specific alignment requirements.

| Extension | Required Feature Flag | Key Native Backend Support |
| :--- | :--- | :--- |
| Ray Tracing | `EXPERIMENTAL_RAY_QUERY` | Vulkan (`KHR_ray_query`), DX12, Metal |
| Mesh Shading | `EXPERIMENTAL_MESH_SHADER` | Vulkan (`EXT_mesh_shader`), DX12 |
| Cooperative Matrix | `EXPERIMENTAL_COOPERATIVE_MATRIX` | Vulkan (`KHR_cooperative_matrix`) |

Sources: [wgpu-core/src/ray_tracing.rs:32-85](), [wgpu-core/src/device/ray_tracing.rs:24-65]()

---

# Page: Hardware Abstraction Layer

# Hardware Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cts_runner/README.md](cts_runner/README.md)
- [deno_webgpu/README.md](deno_webgpu/README.md)
- [player/README.md](player/README.md)
- [wgpu-hal/README.md](wgpu-hal/README.md)
- [wgpu-hal/examples/halmark/main.rs](wgpu-hal/examples/halmark/main.rs)
- [wgpu-hal/examples/ray-traced-triangle/main.rs](wgpu-hal/examples/ray-traced-triangle/main.rs)
- [wgpu-hal/src/lib.rs](wgpu-hal/src/lib.rs)
- [wgpu-hal/src/vulkan/adapter.rs](wgpu-hal/src/vulkan/adapter.rs)
- [wgpu-hal/src/vulkan/command.rs](wgpu-hal/src/vulkan/command.rs)
- [wgpu-hal/src/vulkan/conv.rs](wgpu-hal/src/vulkan/conv.rs)
- [wgpu-hal/src/vulkan/device.rs](wgpu-hal/src/vulkan/device.rs)
- [wgpu-hal/src/vulkan/instance.rs](wgpu-hal/src/vulkan/instance.rs)
- [wgpu-hal/src/vulkan/mod.rs](wgpu-hal/src/vulkan/mod.rs)
- [wgpu-info/README.md](wgpu-info/README.md)

</details>



The Hardware Abstraction Layer (HAL) provides a unified, trait-based interface over multiple native graphics APIs including Vulkan, Metal, DirectX 12, and OpenGL/GLES. The `wgpu-hal` crate sits between `wgpu-core` (which provides validation and state tracking) and native GPU APIs, offering zero-overhead abstraction through static dispatch [wgpu-hal/src/lib.rs:1-11]().

For information about the validation and resource tracking that sits above this layer, see [Core API](#2). For details about shader compilation that integrates with the HAL, see [Shader Compilation](#4).

## Design Principles

The `wgpu-hal` crate follows several key design principles that distinguish it from higher-level APIs:

* **Unsafe and Unvalidated**: HAL traits expose `unsafe` methods with minimal validation. Implementations perform minimal checks, and incorrect use often causes undefined behavior [wgpu-hal/src/lib.rs:18-20]().
* **Portable Behavior**: Proper use of HAL traits must produce equivalent results regardless of the backend [wgpu-hal/src/lib.rs:15-16]().
* **Static Dispatch**: Backends are selected at compile time through generic types, not trait objects. You must select a specific backend type like `vulkan::Api` or `metal::Api` [wgpu-hal/src/lib.rs:34-37]().
* **Explicit State Management**: The HAL requires explicit resource barriers (e.g., `CommandEncoder::transition_buffers`), persistent buffer mapping, and manual pipeline layout specification [wgpu-hal/src/lib.rs:43-56]().
* **Minimal Error Surface**: Errors only cover cases the user cannot anticipate, such as running out of memory or device loss [wgpu-hal/src/lib.rs:27-32]().
* **Iterator-based API**: To avoid forcing specific containers on users, the API accepts collections as iterators [wgpu-hal/src/lib.rs:57-61]().

Sources: [wgpu-hal/src/lib.rs:1-69]()

## Architecture Overview

The following diagram illustrates how the HAL traits bridge the gap between the high-level `wgpu-core` logic and the low-level native API calls.

Title: wgpu-hal Layered Architecture
```mermaid
graph TB
    subgraph "wgpu-core Layer"
        DEVICE_CORE["core::Device"]
        TRACKER["Resource Tracker"]
    end
    
    subgraph "wgpu-hal Traits"
        API_TRAIT["hal::Api trait"]
        INSTANCE_TRAIT["hal::Instance trait"]
        ADAPTER_TRAIT["hal::Adapter trait"]
        DEVICE_TRAIT["hal::Device trait"]
        QUEUE_TRAIT["hal::Queue trait"]
        ENCODER_TRAIT["hal::CommandEncoder trait"]
    end
    
    subgraph "Backend Implementations"
        VK["vulkan::Api<br/>vulkan::Instance<br/>vulkan::Device"]
        MTL["metal::Api<br/>metal::Instance<br/>metal::Device"]
        DX12["dx12::Api<br/>dx12::Instance<br/>dx12::Device"]
        GL["gles::Api<br/>gles::Instance<br/>gles::Device"]
    end
    
    subgraph "Native APIs"
        VK_API["Vulkan API<br/>via ash"]
        MTL_API["Metal API<br/>via metal-rs"]
        D3D12_API["Direct3D 12 API<br/>via windows-rs"]
        GL_API["OpenGL/GLES API<br/>via glow"]
    end
    
    DEVICE_CORE --> TRACKER
    TRACKER --> INSTANCE_TRAIT
    
    API_TRAIT -.defines.-> INSTANCE_TRAIT
    API_TRAIT -.defines.-> ADAPTER_TRAIT
    API_TRAIT -.defines.-> DEVICE_TRAIT
    API_TRAIT -.defines.-> QUEUE_TRAIT
    API_TRAIT -.defines.-> ENCODER_TRAIT
    
    INSTANCE_TRAIT -.implemented by.-> VK
    INSTANCE_TRAIT -.implemented by.-> MTL
    INSTANCE_TRAIT -.implemented by.-> DX12
    INSTANCE_TRAIT -.implemented by.-> GL
    
    VK --> VK_API
    MTL --> MTL_API
    DX12 --> D3D12_API
    GL --> GL_API
```

Sources: [wgpu-hal/src/lib.rs:112-148](), [wgpu-hal/src/vulkan/mod.rs:59-89]()

## HAL Architecture

The core trait set of `wgpu-hal` centers around the `Api` trait, which defines associated types for instances, adapters, devices, queues, command encoders, and various GPU resources [wgpu-hal/src/lib.rs:112-148](). 

For deep technical details on core HAL traits (`Api`, `Instance`, `Adapter`, `Device`, `Queue`, `CommandEncoder`, `Surface`), design patterns, the dynamic dispatch layer, auxiliary helpers, and the noop backend, see [HAL Architecture](#3.1).

Sources: [wgpu-hal/src/lib.rs:112-148]()

## Backend Implementations

`wgpu-hal` provides full-featured backends for Vulkan, Metal, and DirectX 12, alongside a partial implementation for OpenGL/GLES and WebGL [wgpu-hal/src/lib.rs:75-108](). 

For detailed breakdowns of each backend—including Vulkan physical device features and workarounds [wgpu-hal/src/vulkan/adapter.rs:1-141](), DX12 descriptor heaps and HLSL compilation, Metal argument buffers and EDR, and GLES context creation—see [Backend Implementations](#3.2).

Sources: [wgpu-hal/src/lib.rs:75-110]()

## Device Capabilities

Hardware limits and features are queried from adapters via `ExposedAdapter::capabilities`, exposing `Features` bitflags, `Limits`, and `DownlevelCapabilities` [wgpu-hal/src/lib.rs:101-105](). These capabilities flow from HAL adapters up through `wgpu-core` to the public `wgpu` API.

For detailed documentation on how capabilities are queried, mapped, and exposed across layers, see [Device Capabilities](#3.3).

Sources: [wgpu-hal/src/lib.rs:101-110](), [wgpu-hal/src/vulkan/adapter.rs:15-146]()

---

# Page: HAL Architecture

# HAL Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wgpu-hal/src/auxil/mod.rs](wgpu-hal/src/auxil/mod.rs)
- [wgpu-hal/src/dynamic/command.rs](wgpu-hal/src/dynamic/command.rs)
- [wgpu-hal/src/dynamic/device.rs](wgpu-hal/src/dynamic/device.rs)
- [wgpu-hal/src/dynamic/mod.rs](wgpu-hal/src/dynamic/mod.rs)
- [wgpu-hal/src/noop/mod.rs](wgpu-hal/src/noop/mod.rs)

</details>



The `wgpu-hal` crate defines a trait-based hardware abstraction layer over modern graphics APIs (Vulkan, Metal, DirectX 12, OpenGL ES). This architecture enables portable, zero-overhead GPU programming through unsafe trait interfaces and static dispatch.

For backend-specific implementation details, see [Backend Implementations](3.2). For device capability querying, see [Device Capabilities](3.3).

Sources: [wgpu-hal/src/lib.rs:1-74]()

## Design Principles

The HAL architecture is built on the following core principles defined in `wgpu-hal/src/lib.rs`:

*   **Portable Traits**: Proper use of HAL traits produces equivalent results across all backends. Backend-specific behavior is minimized and documented where unavoidable [wgpu-hal/src/lib.rs:15-17]().
*   **Unsafe Contracts**: Trait methods are marked `unsafe` and perform minimal validation [wgpu-hal/src/lib.rs:18-26](). The caller (typically `wgpu-core`) is responsible for ensuring correct usage. This eliminates overhead and allows zero-cost abstraction over native graphics APIs.
*   **Static Dispatch**: All HAL traits use associated types and static dispatch. There are no virtual function calls in the core path. Backend selection happens at compile time through the `Api` trait [wgpu-hal/src/lib.rs:34-38]().
*   **Explicit Errors**: Methods only return errors for conditions the caller cannot reasonably anticipate (out of memory, device loss). User errors like mapping unmappable buffers result in undefined behavior rather than error returns [wgpu-hal/src/lib.rs:27-33]().
*   **Idiomatic Rust Parameter Passing**: Objects are passed by reference and returned by value, unlike `wgpu-core` which refers to objects by ID [wgpu-hal/src/lib.rs:39-42]().
*   **Persistent Buffer Mapping**: Buffers can remain mapped while the GPU accesses them. The caller must explicitly manage synchronization if the implementation indicates it is necessary [wgpu-hal/src/lib.rs:43-47]().
*   **Explicit Barriers**: Resource transitions between different usages must be recorded explicitly via `CommandEncoder::transition_buffers` and similar methods [wgpu-hal/src/lib.rs:48-53]().
*   **Explicit Pipeline Layouts**: Pipeline layouts are explicitly specified when setting bind groups. Incompatible layouts disturb groups bound at higher indices [wgpu-hal/src/lib.rs:54-56]().

Sources: [wgpu-hal/src/lib.rs:1-74](), [wgpu-hal/src/lib.rs:111-150]()

## The Api Trait

The `Api` trait is the root of the HAL type system. Each backend (Vulkan, Metal, DX12, GLES, Noop) implements `Api` to provide its concrete resource types via associated types.

Title: "Api Trait Structure and Associated Types"
```mermaid
graph TB
    Api["Api trait (wgpu-hal/src/lib.rs)"]
    
    Api --> VARIANT["const VARIANT: wgt::Backend"]
    
    subgraph "Core Objects"
        Api --> Instance["type Instance: Instance"]
        Api --> Surface["type Surface: Surface"]
        Api --> Adapter["type Adapter: Adapter"]
        Api --> Device["type Device: Device"]
    end
    
    subgraph "Commands"
        Api --> Queue["type Queue: Queue"]
        Api --> CommandEncoder["type CommandEncoder: CommandEncoder"]
        Api --> CommandBuffer["type CommandBuffer"]
    end
    
    subgraph "Resources"
        Api --> Buffer["type Buffer"]
        Api --> Texture["type Texture"]
        Api --> Sampler["type Sampler"]
        Api --> QuerySet["type QuerySet"]
        Api --> Fence["type Fence"]
    end
```

Sources: [wgpu-hal/src/lib.rs:34-74](), [wgpu-hal/src/vulkan/mod.rs:59-89](), [wgpu-hal/src/noop/mod.rs:19-64]()

## HAL Trait Hierarchy

The HAL traits form a hierarchy that mirrors the initialization and usage flow of GPU APIs.

Title: "HAL Trait Initialization and Ownership Flow"
```mermaid
graph TB
    Instance["Instance trait"]
    Surface["Surface trait"]
    Adapter["Adapter trait"]
    Device["Device trait"]
    Queue["Queue trait"]
    CommandEncoder["CommandEncoder trait"]
    CommandBuffer["CommandBuffer (Api::CommandBuffer)"]
    
    Instance -->|"init()"| Instance
    Instance -->|"create_surface()"| Surface
    Instance -->|"enumerate_adapters()"| Adapter
    Adapter -->|"open()"| Device
    Adapter -->|"open()"| Queue
    Device -->|"create_command_encoder()"| CommandEncoder
    CommandEncoder -->|"end_encoding() / discard_encoding()"| CommandBuffer
    Queue -->|"submit()"| CommandBuffer
```

Sources: [wgpu-hal/src/lib.rs:111-150](), [wgpu-hal/examples/halmark/main.rs:97-142]()

## Core HAL Traits

The HAL defines several primary traits that represent the phases of graphics API interaction:

*   `Instance`: Entry point for backend initialization and physical device enumeration [wgpu-hal/src/noop/mod.rs:91-153]().
*   `Surface`: Manages window surface configuration, swapchain unconfiguration, and texture acquisition [wgpu-hal/src/noop/mod.rs:194-215]().
*   `Adapter`: Represents a physical device, exposing capabilities, format support, and logical device opening (`open`) [wgpu-hal/src/noop/mod.rs:217-235]().
*   `Device`: Core resource factory and management interface (buffers, textures, pipelines, bind groups, command encoders) [wgpu-hal/src/dynamic/device.rs:20-174]().
*   `Queue`: Handles command buffer submission (`submit`) and queue synchronization [wgpu-hal/src/lib.rs:133-135]().
*   `CommandEncoder`: Records GPU commands including render passes, compute passes, copies, and resource barrier transitions [wgpu-hal/src/dynamic/command.rs:18-206]().

Title: "Core HAL Concept to Code Entity Mapping"
```mermaid
graph TB
    subgraph "Natural Language Space"
        NLInstance["Graphics Instance"]
        NLAdapter["Physical GPU Adapter"]
        NLDevice["Logical Device"]
        NLQueue["Command Queue"]
        NLEncoder["Command Encoder"]
        NLSurface["Window Surface"]
    end

    subgraph "Code Entity Space"
        CodeInstance["trait Instance (wgpu-hal/src/noop/mod.rs)"]
        CodeAdapter["trait Adapter (wgpu-hal/src/noop/mod.rs)"]
        CodeDevice["trait Device (wgpu-hal/src/dynamic/device.rs)"]
        CodeQueue["trait Queue (wgpu-hal/src/lib.rs)"]
        CodeEncoder["trait CommandEncoder (wgpu-hal/src/dynamic/command.rs)"]
        CodeSurface["trait Surface (wgpu-hal/src/noop/mod.rs)"]
    end

    NLInstance --> CodeInstance
    NLAdapter --> CodeAdapter
    NLDevice --> CodeDevice
    NLQueue --> CodeQueue
    NLEncoder --> CodeEncoder
    NLSurface --> CodeSurface
```

Sources: [wgpu-hal/src/lib.rs:111-150](), [wgpu-hal/src/noop/mod.rs:91-235](), [wgpu-hal/src/dynamic/device.rs:20-174](), [wgpu-hal/src/dynamic/command.rs:18-206]()

## Dynamic Dispatch Layer

While `wgpu-hal` favors static dispatch for performance, it provides a dynamic dispatch layer via the `dynamic` module (`wgpu-hal/src/dynamic/mod.rs`) for use cases where the backend is selected at runtime (such as within `wgpu-core`).

Title: "Dynamic Dispatch and Resource Downcasting"
```mermaid
graph TB
    subgraph "Code Entity Space"
        DynDevice["trait DynDevice (wgpu-hal/src/dynamic/device.rs)"]
        DynBuffer["trait DynBuffer (wgpu-hal/src/dynamic/mod.rs)"]
        VkDevice["impl Device for Device (wgpu-hal/src/vulkan/device.rs)"]
        VkBuffer["impl Buffer for Buffer (wgpu-hal/src/vulkan/mod.rs)"]
    end

    subgraph "Natural Language Space"
        LogicalDevice["Logical GPU Device"]
        GPUResource["GPU Memory Buffer"]
    end

    LogicalDevice --> DynDevice
    GPUResource --> DynBuffer
    DynDevice -.->|"implemented by"| VkDevice
    DynBuffer -.->|"implemented by"| VkBuffer
```

The `impl_dyn_resource!` macro is used across backends to implement these dynamic traits (`wgpu-hal/src/dynamic/mod.rs`), enabling safe runtime downcasting via `DynResource` [wgpu-hal/src/dynamic/mod.rs:31-52]().

Sources: [wgpu-hal/src/dynamic/mod.rs:31-52](), [wgpu-hal/src/dynamic/device.rs:20-174]()

## Auxiliary Helpers

The `wgpu-hal` crate includes auxiliary helper modules under `wgpu-hal/src/auxil/` (`wgpu-hal/src/auxil/mod.rs`) that provide shared utilities across backends. These include:
*   `dxgi` and `dyn_lib` for DirectX Graphics Infrastructure integration and dynamic library loading on Windows / Vulkan-on-Windows [wgpu-hal/src/auxil/mod.rs:1-9]().
*   Vendor ID constants for major hardware vendors (`amd`, `apple`, `arm`, `broadcom`, `imgtec`, `intel`, `mesa`, `nvidia`, `qualcomm`) in `wgpu-hal/src/auxil/mod.rs:13-56` [wgpu-hal/src/auxil/mod.rs:13-56]().
*   Limit clamping and capability adjustment functions such as `adjust_raw_limits` to ensure raw limits comply with WebGPU adapter capability guarantees [wgpu-hal/src/auxil/mod.rs:128-182]().

Sources: [wgpu-hal/src/auxil/mod.rs:1-182]()

## Noop Backend

The `noop` backend (`wgpu-hal/src/noop/mod.rs`) provides a complete implementation of the HAL traits that performs no actual GPU work. It is used for testing `wgpu-core` logic and for trace playback where a physical GPU is not required.

*   **Instance**: Implemented by `Context`, checks `NoopBackendOptions::enable` before succeeding [wgpu-hal/src/noop/mod.rs:91-103]().
*   **Adapter**: Exposes configurable or unlimited limits and device options via `enumerate_adapters` [wgpu-hal/src/noop/mod.rs:113-152]().
*   **Surface**: Stubs out surface configuration, unconfiguration, and texture acquisition [wgpu-hal/src/noop/mod.rs:194-215]().

Sources: [wgpu-hal/src/noop/mod.rs:1-217]()

---

# Page: Backend Implementations

# Backend Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wgpu-hal/examples/halmark/main.rs](wgpu-hal/examples/halmark/main.rs)
- [wgpu-hal/examples/ray-traced-triangle/main.rs](wgpu-hal/examples/ray-traced-triangle/main.rs)
- [wgpu-hal/src/auxil/dxgi/factory.rs](wgpu-hal/src/auxil/dxgi/factory.rs)
- [wgpu-hal/src/dx12/adapter.rs](wgpu-hal/src/dx12/adapter.rs)
- [wgpu-hal/src/dx12/command.rs](wgpu-hal/src/dx12/command.rs)
- [wgpu-hal/src/dx12/conv.rs](wgpu-hal/src/dx12/conv.rs)
- [wgpu-hal/src/dx12/descriptor.rs](wgpu-hal/src/dx12/descriptor.rs)
- [wgpu-hal/src/dx12/device.rs](wgpu-hal/src/dx12/device.rs)
- [wgpu-hal/src/dx12/instance.rs](wgpu-hal/src/dx12/instance.rs)
- [wgpu-hal/src/dx12/mod.rs](wgpu-hal/src/dx12/mod.rs)
- [wgpu-hal/src/dx12/shader_compilation.rs](wgpu-hal/src/dx12/shader_compilation.rs)
- [wgpu-hal/src/dx12/suballocation.rs](wgpu-hal/src/dx12/suballocation.rs)
- [wgpu-hal/src/gles/adapter.rs](wgpu-hal/src/gles/adapter.rs)
- [wgpu-hal/src/gles/command.rs](wgpu-hal/src/gles/command.rs)
- [wgpu-hal/src/gles/device.rs](wgpu-hal/src/gles/device.rs)
- [wgpu-hal/src/gles/mod.rs](wgpu-hal/src/gles/mod.rs)
- [wgpu-hal/src/gles/queue.rs](wgpu-hal/src/gles/queue.rs)
- [wgpu-hal/src/lib.rs](wgpu-hal/src/lib.rs)
- [wgpu-hal/src/metal/adapter.rs](wgpu-hal/src/metal/adapter.rs)
- [wgpu-hal/src/metal/command.rs](wgpu-hal/src/metal/command.rs)
- [wgpu-hal/src/metal/device.rs](wgpu-hal/src/metal/device.rs)
- [wgpu-hal/src/metal/mod.rs](wgpu-hal/src/metal/mod.rs)
- [wgpu-hal/src/metal/surface.rs](wgpu-hal/src/metal/surface.rs)
- [wgpu-hal/src/vulkan/adapter.rs](wgpu-hal/src/vulkan/adapter.rs)
- [wgpu-hal/src/vulkan/command.rs](wgpu-hal/src/vulkan/command.rs)
- [wgpu-hal/src/vulkan/conv.rs](wgpu-hal/src/vulkan/conv.rs)
- [wgpu-hal/src/vulkan/device.rs](wgpu-hal/src/vulkan/device.rs)
- [wgpu-hal/src/vulkan/instance.rs](wgpu-hal/src/vulkan/instance.rs)
- [wgpu-hal/src/vulkan/mod.rs](wgpu-hal/src/vulkan/mod.rs)

</details>



This page provides a high-level overview of the native backend implementations in `wgpu-hal` [wgpu-hal/src/lib.rs:1-12](). The hardware abstraction layer defines an `Api` trait that each backend implements to expose platform-specific graphics APIs under a unified interface [wgpu-hal/src/lib.rs:112-143](). 

As a PARENT page, this section summarizes the available backends, platform targets, and backend feature flags. For in-depth technical details on individual backends—such as instance/adapter creation, swapchains, shader compilation, and descriptor management—see the respective child pages:
- Vulkan Backend: See [Vulkan Backend](#3.2.1)
- DX12 Backend: See [DX12 Backend](#3.2.2)
- Metal Backend: See [Metal Backend](#3.2.3)
- GLES and WebGL Backend: See [GLES and WebGL Backend](#3.2.4)

Sources: [wgpu-hal/src/lib.rs:1-143]()

## Backend Architecture & Platform Targets

The `wgpu-hal` crate organizes backends into primary backends (offering full feature parity and low overhead) and secondary backends (supporting broader compatibility with higher abstraction costs) [wgpu-hal/src/lib.rs:75-108](). Each backend implements the `Api` trait associated types, binding `wgpu-hal` interfaces directly to platform drivers [wgpu-hal/src/lib.rs:116-143]().

```mermaid
graph TD
    subgraph "HAL Trait Space [wgpu-hal/src/lib.rs]"
        Api["crate::Api"]
    end

    subgraph "Primary Backends"
        VulkanApi["vulkan::Api [wgpu-hal/src/vulkan/mod.rs:66]"]
        Dx12Api["dx12::Api [wgpu-hal/src/dx12/mod.rs:100]"]
        MetalApi["metal::Api [wgpu-hal/src/metal/mod.rs:61]"]
    end

    subgraph "Secondary Backends"
        GlesApi["gles::Api [wgpu-hal/src/gles/mod.rs]"]
    end

    VulkanApi -- "implements" --> Api
    Dx12Api -- "implements" --> Api
    MetalApi -- "implements" --> Api
    GlesApi -- "implements" --> Api
```

Sources: [wgpu-hal/src/lib.rs:75-143](), [wgpu-hal/src/vulkan/mod.rs:66-97](), [wgpu-hal/src/metal/mod.rs:61-96](), [wgpu-hal/src/dx12/mod.rs:100-135]()

## Vulkan Backend

The Vulkan backend interfaces with the Vulkan API using the `ash` crate [wgpu-hal/src/lib.rs:80-82](). It serves as a primary backend on Linux, Android, and Windows, and supports macOS via MoltenVK [wgpu-hal/src/lib.rs:80-82](). It manages explicit validation layers, physical device feature mapping via `PhysicalDeviceFeatures`, and render pass caching [wgpu-hal/src/vulkan/adapter.rs:41-43](), [wgpu-hal/src/vulkan/device.rs:76-80]().

For detailed coverage of Vulkan-specific instance handling, workarounds, swapchain synchronization, and semaphore management, see [Vulkan Backend](#3.2.1).

Sources: [wgpu-hal/src/lib.rs:80-82](), [wgpu-hal/src/vulkan/adapter.rs:41-43](), [wgpu-hal/src/vulkan/device.rs:76-80]()

## DirectX 12 Backend

The Direct3D 12 backend targets Windows environments using the `windows` crate for COM bindings [wgpu-hal/src/lib.rs:85](). It handles root signature serialization, custom memory suballocation via `suballocation::Allocator` [wgpu-hal/src/dx12/device.rs:63-64](), and shader compilation via DXC or FXC [wgpu-hal/src/dx12/mod.rs:176-205]().

For detailed information on DXGI factory enumeration, device creation, descriptor heap management, and HLSL compilation, see [DX12 Backend](#3.2.2).

Sources: [wgpu-hal/src/lib.rs:85](), [wgpu-hal/src/dx12/device.rs:63-64](), [wgpu-hal/src/dx12/mod.rs:176-205]()

## Metal Backend

The Metal backend targets macOS and iOS, utilizing `objc2` and `objc2_metal` for Objective-C interop [wgpu-hal/src/metal/mod.rs:41-45](). It integrates argument buffers, storage modes, and command encoders while applying specific workarounds for command buffer limits and timestamp queries [wgpu-hal/src/metal/adapter.rs:46-120]().

For complete details on Metal adapter capability queries, MSL shader loading, CAMetalLayer surface handling, and EDR support, see [Metal Backend](#3.2.3).

Sources: [wgpu-hal/src/metal/mod.rs:41-45](), [wgpu-hal/src/metal/adapter.rs:46-120]()

## GLES and WebGL Backend

The OpenGL ES and WebGL backend provides cross-platform support via the `glow` crate [wgpu-hal/src/gles/adapter.rs:3](), running across EGL (Linux/Android), WGL (Windows), and web browsers via WebGL 2. It performs version string parsing and device type inference to accommodate differences in GL driver implementations [wgpu-hal/src/gles/adapter.rs:25-162]().

For information on adapter probing, deferred command execution in `Queue::process`, program caching, and context creation, see [GLES and WebGL Backend](#3.2.4).

Sources: [wgpu-hal/src/gles/adapter.rs:3](), [wgpu-hal/src/gles/adapter.rs:25-162]()

---

# Page: Vulkan Backend

# Vulkan Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wgpu-hal/examples/halmark/main.rs](wgpu-hal/examples/halmark/main.rs)
- [wgpu-hal/examples/ray-traced-triangle/main.rs](wgpu-hal/examples/ray-traced-triangle/main.rs)
- [wgpu-hal/src/lib.rs](wgpu-hal/src/lib.rs)
- [wgpu-hal/src/vulkan/adapter.rs](wgpu-hal/src/vulkan/adapter.rs)
- [wgpu-hal/src/vulkan/command.rs](wgpu-hal/src/vulkan/command.rs)
- [wgpu-hal/src/vulkan/conv.rs](wgpu-hal/src/vulkan/conv.rs)
- [wgpu-hal/src/vulkan/device.rs](wgpu-hal/src/vulkan/device.rs)
- [wgpu-hal/src/vulkan/instance.rs](wgpu-hal/src/vulkan/instance.rs)
- [wgpu-hal/src/vulkan/mod.rs](wgpu-hal/src/vulkan/mod.rs)
- [wgpu-hal/src/vulkan/pnext_chain.rs](wgpu-hal/src/vulkan/pnext_chain.rs)
- [wgpu-hal/src/vulkan/semaphore_list.rs](wgpu-hal/src/vulkan/semaphore_list.rs)
- [wgpu-hal/src/vulkan/swapchain/mod.rs](wgpu-hal/src/vulkan/swapchain/mod.rs)
- [wgpu-hal/src/vulkan/swapchain/native.rs](wgpu-hal/src/vulkan/swapchain/native.rs)

</details>



The Vulkan backend is a primary hardware abstraction implementation within `wgpu-hal` (`[wgpu-hal/src/vulkan/mod.rs:1-25]()`), providing high-performance, low-overhead graphics operations across Linux, Android, Windows, and macOS (via MoltenVK). It bridges wgpu's platform-agnostic graphics abstractions to raw Vulkan API calls using the `ash` crate (`[wgpu-hal/src/lib.rs:77-82]()`).

---

## 1. Core Architecture & Backend Modules

The Vulkan backend implements the `wgpu_hal::Api` trait (`[wgpu-hal/src/vulkan/mod.rs:70-99]`), mapping high-level hardware resources to Vulkan handles (`VkInstance`, `VkPhysicalDevice`, `VkDevice`, `VkCommandBuffer`, etc.). The subsystem is divided into several internal modules:

*   `instance`: Manages `VkInstance`, extension loading, and debug messenger callbacks (`[wgpu-hal/src/vulkan/instance.rs:1-1232]()`).
*   `adapter`: Handles physical device enumeration, capability probing, and `PhysicalDeviceFeatures` collection (`[wgpu-hal/src/vulkan/adapter.rs:1-3648]()`).
*   `device`: Manages logical `VkDevice` creation, memory management, render pass caching, and object naming (`[wgpu-hal/src/vulkan/device.rs:1-3169]()`).
*   `command`: Implements command buffer allocation, encoding, timestamp queries, and framebuffer management (`[wgpu-hal/src/vulkan/command.rs:1-1533]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Vulkan Instance Layer"] --> B["Physical Adapter Probing"]
        B --> C["Logical Device Operations"]
        C --> D["Command Buffer Encoding"]
    end

    subgraph "Code Entity Space"
        E["wgpu_hal::vulkan::Instance<br/>wgpu-hal/src/vulkan/instance.rs"] --> F["wgpu_hal::vulkan::Adapter<br/>wgpu-hal/src/vulkan/adapter.rs"]
        F --> G["wgpu_hal::vulkan::Device<br/>wgpu-hal/src/vulkan/device.rs"]
        G --> H["wgpu_hal::vulkan::CommandEncoder<br/>wgpu-hal/src/vulkan/command.rs"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
*Sources: `[wgpu-hal/src/vulkan/mod.rs:27-38]`, `[wgpu-hal/src/vulkan/instance.rs:1-10]`, `[wgpu-hal/src/vulkan/adapter.rs:40-50]`, `[wgpu-hal/src/vulkan/command.rs:41-55]()`*

---

## 2. PhysicalDeviceFeatures and PrivateCapabilities

The adapter module uses `PhysicalDeviceFeatures` to track both available physical device features during enumeration and requested features when opening a device (`[wgpu-hal/src/vulkan/adapter.rs:23-41]()`).

### PhysicalDeviceFeatures Struct
`PhysicalDeviceFeatures` wraps core Vulkan 1.0 features alongside extension structures (promoted to newer Vulkan standards or exposed via extensions) (`[wgpu-hal/src/vulkan/adapter.rs:40-141]()`):
*   `core`: `vk::PhysicalDeviceFeatures` basic flags.
*   `descriptor_indexing`: `VK_EXT_descriptor_indexing` (promoted to Vulkan 1.2).
*   `timeline_semaphore`: `VK_KHR_timeline_semaphore` (promoted to Vulkan 1.2).
*   `robustness2`: `VK_EXT_robustness2` feature structures.
*   `ray_query` / `acceleration_structure`: Ray tracing extension features.

### PrivateCapabilities and Conversion Helpers
`PrivateCapabilities` tracks driver quirks and backend-specific support details. Conversion helpers in `conv.rs` map `wgt::TextureFormat` and other wgpu types to their Vulkan equivalents (`[wgpu-hal/src/vulkan/conv.rs:1-10]()`):

```rust
// Example mapping pattern in wgpu-hal/src/vulkan/conv.rs
pub fn map_texture_format(&self, format: wgt::TextureFormat) -> vk::Format {
    // Maps wgpu format enums to ash::vk::Format values
}
```

```mermaid
graph TD
    subgraph "Capabilities Flow"
        I["ExposedAdapter"] -->|Collects| PDF["PhysicalDeviceFeatures<br/>wgpu-hal/src/vulkan/adapter.rs"]
        PDF -->|Informs| PC["PrivateCapabilities"]
        PC -->|Uses| CH["conv::map_texture_format<br/>wgpu-hal/src/vulkan/conv.rs"]
    end
```
*Sources: `[wgpu-hal/src/vulkan/adapter.rs:23-41]`, `[wgpu-hal/src/vulkan/conv.rs:1-10]()`*

---

## 3. Workarounds and Validation Suppression

The Vulkan validation layers occasionally emit false positives or benign driver warnings. The debug utils messenger callback inspects incoming messages and filters specific Vulkan Validation ID (VUID) codes (`[wgpu-hal/src/vulkan/instance.rs:18-85]()`):

*   `VUID_VKCMDENDDEBUGUTILSLABELEXT_COMMANDBUFFER_01912`: Suppresses spurious errors in Vulkan versions `1.3.240` through `1.3.250` when debug ranges span multiple command buffers (`[wgpu-hal/src/vulkan/instance.rs:33-46]()`).
*   `VUID_VKSWAPCHAINCREATEINFOKHR_PNEXT_07781`: Silences false positives caused by asynchronous surface resizing (`[wgpu-hal/src/vulkan/instance.rs:48-54]()`).
*   `VUID_VKRENDERPASSBEGININFO_FRAMEBUFFER_04627`: Mitigates compatibility bugs stemming from third-party overlays such as OBS Studio (`[wgpu-hal/src/vulkan/instance.rs:56-67]()`).

*Sources: `[wgpu-hal/src/vulkan/instance.rs:18-85]()`*

---

## 4. Swapchain and Semaphore Handling

### Semaphore Management via `SemaphoreList`
The `SemaphoreList` type manages collections of binary and timeline semaphores, ensuring array alignment for `vkQueueSubmit` calls (`[wgpu-hal/src/vulkan/semaphore_list.rs:13-51]()`):

```rust
pub struct SemaphoreList {
    mode: SemaphoreListMode,
    semaphores: Vec<vk::Semaphore>,
    values: Vec<u64>,
    pub stage_masks: Vec<vk::PipelineStageFlags>,
}
```
If timeline semaphores are present, `SemaphoreList::add_to_submit` automatically populates the `vk::TimelineSemaphoreSubmitInfo` extension structure (`[wgpu-hal/src/vulkan/semaphore_list.rs:77-113]()`).

### Native Surface and Swapchain Lifecycle
Surfaces interact with native window systems through `NativeSurface` (`[wgpu-hal/src/vulkan/swapchain/native.rs:18-32]()`). The swapchain protocol implements resource acquisition, texture presentation, and cleanup via the `Swapchain` trait (`[wgpu-hal/src/vulkan/swapchain/mod.rs:55-95]()`).

```mermaid
graph TD
    subgraph "Swapchain Data Flow"
        NS["NativeSurface<br/>wgpu-hal/src/vulkan/swapchain/native.rs"] -->|create_swapchain| SC["Swapchain Instance"]
        SC -->|acquire| AST["AcquiredSurfaceTexture"]
        AST -->|Submit with Guard| SL["SemaphoreList<br/>wgpu-hal/src/vulkan/semaphore_list.rs"]
        SL -->|vkQueueSubmit| VK["Vulkan Queue"]
    end
```
*Sources: `[wgpu-hal/src/vulkan/swapchain/native.rs:18-32]`, `[wgpu-hal/src/vulkan/swapchain/mod.rs:55-95]`, `[wgpu-hal/src/vulkan/semaphore_list.rs:27-51]()`*

---

# Page: DX12 Backend

# DX12 Experience and Backend Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wgpu-hal/src/auxil/dxgi/conv.rs](wgpu-hal/src/auxil/dxgi/conv.rs)
- [wgpu-hal/src/auxil/dxgi/factory.rs](wgpu-hal/src/auxil/dxgi/factory.rs)
- [wgpu-hal/src/dx12/adapter.rs](wgpu-hal/src/dx12/adapter.rs)
- [wgpu-hal/src/dx12/command.rs](wgpu-hal/src/dx12/command.rs)
- [wgpu-hal/src/dx12/conv.rs](wgpu-hal/src/dx12/conv.rs)
- [wgpu-hal/src/dx12/descriptor.rs](wgpu-hal/src/dx12/descriptor.rs)
- [wgpu-hal/src/dx12/device.rs](wgpu-hal/src/dx12/device.rs)
- [wgpu-hal/src/dx12/instance.rs](wgpu-hal/src/dx12/instance.rs)
- [wgpu-hal/src/dx12/mod.rs](wgpu-hal/src/dx12/mod.rs)
- [wgpu-hal/src/dx12/shader_compilation.rs](wgpu-hal/src/dx12/shader_compilation.rs)
- [wgpu-hal/src/dx12/suballocation.rs](wgpu-hal/src/dx12/suballocation.rs)

</details>



The DirectX 12 (DX12) backend in `wgpu-hal` (`[wgpu-hal/src/dx12/mod.rs:1-73]()`) implements the hardware abstraction layer targeting Microsoft's DirectX 12 API. It manages `IDXGIFactory` enumeration, `ID3D12Device` creation, memory suballocation via `gpu_allocator`, descriptor heap organization, command encoding, and shader compilation using DXC or FXC.

---

## 1. DXGI Factory and Adapter Enumeration

The DX12 backend initializes by loading `dxgi.dll` and `d3d12.dll` dynamically or statically, establishing an `IDXGIFactory` instance with optional debugging capabilities (`[wgpu-hal/src/auxil/dxgi/factory.rs:143-180]`, `[wgpu-hal/src/dx12/instance.rs:14-30]()`).

```mermaid
graph TD
    InstanceInit["Instance::init"] --> LoadDxgi["DxgiLib::new"]
    LoadDxgi --> CreateFactory["auxil::dxgi::factory::create_factory"]
    CreateFactory --> EnumAdapters["enumerate_adapters"]
    EnumAdapters --> Filter["should_keep_adapter"]
    Filter --> Expose["Adapter::expose"]
```
*Sources: `[wgpu-hal/src/auxil/dxgi/factory.rs:1-180]()`, `[wgpu-hal/src/dx12/instance.rs:14-30]()`*

### Adapter Filtering and Capability Extraction
When `enumerate_adapters` runs, `should_keep_adapter` filters out known problematic hardware (such as Intel Haswell iGPUs that dropped reliable D3D12 support due to security vulnerabilities) and software WARP duplicates (`[wgpu-hal/src/auxil/dxgi/factory.rs:11-48]()`). 

`Adapter::expose` queries the `IDXGIAdapter2` descriptor, verifies feature support across Direct3D feature levels (`Direct3D::D3D_FEATURE_LEVEL_11_0` up to `D3D_FEATURE_LEVEL_12_2`), and populates feature structures like `Direct3D12::D3D12_FEATURE_DATA_D3D12_OPTIONS1` (`[wgpu-hal/src/dx12/adapter.rs:65-170]()`).

*Sources: `[wgpu-hal/src/auxil/dxgi/factory.rs:11-109]()`, `[wgpu-hal/src/dx12/adapter.rs:65-170]()`*

---

## 2. Device Creation and Initialization

Device creation is handled via `D3D12Lib::create_device` which calls into `D3D12CreateDevice` using `d3d12.dll` symbols (`[wgpu-hal/src/dx12/mod.rs:139-175]()`).

```mermaid
graph TD
    DeviceFactoryCreate["DeviceFactory::create_device"] --> CallD3D12CreateDevice["D3D12Lib::create_device"]
    CallD3D12CreateDevice --> DeviceNew["Device::new"]
    DeviceNew --> AllocAllocator["suballocation::Allocator::new"]
    DeviceNew --> CreateIdleFence["ID3D12Device::CreateFence"]
    DeviceNew --> CreateZeroBuffer["ID3D12Device::CreateCommittedResource"]
    DeviceNew --> CreateHeaps["descriptor::GeneralHeap::new"]
```
*Sources: `[wgpu-hal/src/dx12/mod.rs:139-175]()`, `[wgpu-hal/src/dx12/device.rs:40-182]()`*

`Device::new` sets up foundational device resources:
- Registers exception handlers if `InstanceFlags::VALIDATION` is active (`[wgpu-hal/src/dx12/device.rs:56-61]()`).
- Initializes `suballocation::Allocator` for memory management (`[wgpu-hal/src/dx12/device.rs:63-64]()`).
- Creates an idle fence via `ID3D12Device::CreateFence` (`[wgpu-hal/src/dx12/device.rs:66-70]()`).
- Allocates a zero-initialized default buffer (`ZERO_BUFFER_SIZE`) via `ID3D12Device::CreateCommittedResource` (`[wgpu-hal/src/dx12/device.rs:101-113]()`).
- Sets up command signatures for indirect draws/dispatches (`[wgpu-hal/src/dx12/device.rs:121-174]()`).
- Instantiates the global shader-visible descriptor heap (`descriptor::GeneralHeap`) and sampler heap (`[wgpu-hal/src/dx12/device.rs:175-180]()`).

*Sources: `[wgpu-hal/src/dx12/device.rs:40-182]()`, `[wgpu-hal/src/dx12/mod.rs:139-175]()`*

---

## 3. Descriptor Heaps and Management

Direct3D 12 requires contiguous descriptor ranges inside descriptor heaps for shader-visible bindings. `wgpu-hal` implements two main strategies:

1. **General Heap (`descriptor::GeneralHeap`)**: Manages CBV/SRV/UAV descriptors using a range allocator (`range_alloc::RangeAllocator`) backed by a shader-visible `ID3D12DescriptorHeap` of type `D3D12_DESCRIPTOR_HEAP_TYPE_CBV_SRV_UAV` (`[wgpu-hal/src/dx12/descriptor.rs:33-111]()`).
2. **CPU Pool (`descriptor::CpuPool`)**: Manages non-shader-visible CPU descriptor allocations via fixed-size heaps (`FixedSizeHeap`) with free-lists tracked via bitsets (`[wgpu-hal/src/dx12/descriptor.rs:114-203]()`).

### Sampler Heap Indirection
Because D3D12 limits sampler heaps to 2048 entries, `wgpu` maps samplers indirectly (`[wgpu-hal/src/dx12/mod.rs:16-54]()`). The entire sampler heap is bound globally, and bind groups supply index buffers (`StructuredBuffer<uint>`) pointing to the correct sampler entries within the heap (`[wgpu-hal/src/dx12/mod.rs:24-49]()`).

*Sources: `[wgpu-hal/src/dx12/descriptor.rs:1-203]`, `[wgpu-hal/src/dx12/mod.rs:16-54]()`*

---

## 4. Memory Suballocation

Memory allocation is integrated with the `gpu_allocator` crate via `suballocation::Allocator` (`[wgpu-hal/src/dx12/suballocation.rs:64-98]()`). 

```mermaid
graph TD
    DeviceAllocCtx["DeviceAllocationContext::create_buffer"] --> MapDesc["conv::map_buffer_descriptor"]
    MapDesc --> CheckSuballoc{"suballocation_supported?"}
    CheckSuballoc -- Yes --> CreatePlaced["create_placed_buffer"]
    CheckSuballoc -- No --> CreateCommitted["create_committed_buffer"]
    CreatePlaced --> WrapAllocation["Allocation::placed"]
    CreateCommitted --> WrapCommitted["Allocation::none"]
```
*Sources: `[wgpu-hal/src/dx12/suballocation.rs:168-199]()`*

### Placed vs. Committed Resources
- **Placed Resources (`AllocationInner::Placed`)**: Suballocated from large pre-allocated memory heaps (`ID3D12Heap`) managed by `gpu_allocator::d3d12::Allocator`.
- **Committed Resources (`AllocationInner::Committed`)**: Created directly via `CreateCommittedResource`. This fallback path is used on specific hardware configurations (such as certain Intel Xe drivers) where suballocation is buggy (`[wgpu-hal/src/dx12/suballocation.rs:21-33]()`).

*Sources: `[wgpu-hal/src/dx12/suballocation.rs:1-199]()`*

---

## 5. Command Encoding and Resource Transitions

Command encoding translates WebGPU commands into `ID3D12GraphicsCommandList` operations.

### Resource Barriers
`CommandEncoder::push_barrier` converts WebGPU resource usages (`wgt::TextureUses`, `wgt::BufferUses`) into D3D12 resource states (`Direct3D12::D3D12_RESOURCE_STATES`) and appends `D3D12_RESOURCE_BARRIER` structures (`[wgpu-hal/src/dx12/command.rs:90-170]()`). Special UAV barriers are issued when synchronizing storage writes and reads within the same state (`[wgpu-hal/src/dx12/mod.rs:8-10]()`).

*Sources: `[wgpu-hal/src/dx12/command.rs:90-170]`, `[wgpu-hal/src/dx12/mod.rs:6-10]()`*

---

## 6. HLSL Shader Compilation via DXC and FXC

The backend compiles shaders through `shader_compilation::CompilerContainer`, which wraps one of three compiler implementations (`[wgpu-hal/src/dx12/shader_compilation.rs:12-34]()`):

1. **Static DXC (`CompilerStaticDxc`)**: Links statically against `mach-dxcompiler-rs` supporting up to Shader Model 6.7 (`[wgpu-hal/src/dx12/shader_compilation.rs:31-34, 70-88]()`).
2. **Dynamic DXC (`CompilerDynamicDxc`)**: Loads `dxcompiler.dll` at runtime using `libloading` and interfaces with `IDxcCompiler3` (`[wgpu-hal/src/dx12/shader_compilation.rs:23-29, 49-68]()`).
3. **FXC (`CompilerFxc`)**: Loads `d3dcompiler_47.dll` at runtime and invokes `D3DCompile` for legacy support (`[wgpu-hal/src/dx12/shader_compilation.rs:19-21, 140-176]()`).

*Sources: `[wgpu-hal/src/dx12/shader_compilation.rs:1-176]()`*

---

# Page: Metal Backend

# Metal Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wgpu-hal/src/metal/adapter.rs](wgpu-hal/src/metal/adapter.rs)
- [wgpu-hal/src/metal/command.rs](wgpu-hal/src/metal/command.rs)
- [wgpu-hal/src/metal/conv.rs](wgpu-hal/src/metal/conv.rs)
- [wgpu-hal/src/metal/device.rs](wgpu-hal/src/metal/device.rs)
- [wgpu-hal/src/metal/mod.rs](wgpu-hal/src/metal/mod.rs)
- [wgpu-hal/src/metal/surface.rs](wgpu-hal/src/metal/surface.rs)

</details>



This document details the Metal backend implementation within `wgpu-hal` (`[wgpu-hal/src/metal/mod.rs:1-1427]()`), mapping WebGPU abstractions to Apple's Metal API using the `objc2` and `objc2-metal` bindings.

---

## 1. Adapter Capability Queries and Initialization

The Metal backend enumerates available GPUs using `MTLCopyAllDevices()` [wgpu-hal/src/metal/mod.rs:189-193](). Adapters are sorted by power efficiency and headless status [wgpu-hal/src/metal/mod.rs:199-204](). When an adapter opens a device via `Adapter::open`, it creates an `MTLCommandQueue` with a bounded command buffer capacity (`MAX_BUFFERS = 31` [wgpu-hal/src/metal/adapter.rs:52](), `MAX_COMMAND_BUFFERS = 4096` [wgpu-hal/src/metal/adapter.rs:46]()) to prevent deadlocks under heavy command generation.

```mermaid
graph TD
    subcode["Code Entity Space"]
    Instance["Instance::enumerate_adapters() [wgpu-hal/src/metal/mod.rs:189]"]
    MTLCopy["objc2_metal::MTLCopyAllDevices() [wgpu-hal/src/metal/mod.rs:193]"]
    AdapterExpose["AdapterShared::expose() [wgpu-hal/src/metal/mod.rs:197]"]
    AdapterOpen["Adapter::open() [wgpu-hal/src/metal/adapter.rs:66]"]
    NewQueue["MTLDevice::newCommandQueueWithMaxCommandBufferCount() [wgpu-hal/src/metal/adapter.rs:75]"]

    Instance --> MTLCopy
    MTLCopy --> AdapterExpose
    AdapterExpose --> AdapterOpen
    AdapterOpen --> NewQueue
```
*Figure 1: Metal Adapter Enumeration and Open Flow.*

Sources: `wgpu-hal/src/metal/mod.rs`, `wgpu-hal/src/metal/adapter.rs`

---

## 2. MSL Shader Loading and Compilation

Shaders compiled via Naga are translated into Metal Shading Language (MSL) source strings. The `Device` compiles these strings into `MTLLibrary` and `MTLFunction` instances using `MTLCompileOptions` [wgpu-hal/src/metal/device.rs:13-16](). 

The compilation routine tracks runtime-sized storage buffer bindings and variable-sized arrays (`CompiledShader`) to handle runtime bounds checks and `arrayLength()` queries [wgpu-hal/src/metal/device.rs:40-58]().

Sources: `wgpu-hal/src/metal/device.rs`, `wgpu-hal/src/metal/library_from_metallib.rs`

---

## 3. Argument Buffers and Pipeline Layout

Metal resource binding maps immediates, vertex buffers, and bind group resources into unified Metal resource binding tables [wgpu-hal/src/metal/mod.rs:4-14](). 
- Immediate data is placed first.
- Bind group resources follow sequentially (bind group 0, 1, etc.) [wgpu-hal/src/metal/mod.rs:10-12]().
- Vertex buffers are placed at the highest indices of the buffer table, counting down from `MAX_BUFFERS - 1` [wgpu-hal/src/metal/adapter.rs:48-52]().

Sources: `wgpu-hal/src/metal/mod.rs`, `wgpu-hal/src/metal/adapter.rs`

---

## 4. Storage Modes and Memory Management

GPU resources map onto Metal's explicit memory management model via `MTLStorageMode`:
- **Shared**: Accessible by both CPU and GPU (common on Apple Silicon unified memory architectures).
- **Managed**: Requires explicit synchronization sync calls (`synchronizeResource`) between CPU and discrete GPU memory domains.
- **Private**: GPU-only accessible memory for optimal performance on render targets and intermediate buffers.

Sources: `wgpu-hal/src/metal/device.rs`

---

## 5. Command Encoders and State Management

Command recording is managed by `CommandEncoder` [wgpu-hal/src/metal/command.rs:156]() which multiplexes specialized Metal command encoders (`MTLBlitCommandEncoder`, `MTLRenderCommandEncoder`, `MTLComputeCommandEncoder`, and `MTLAccelerationStructureCommandEncoder`) [wgpu-hal/src/metal/command.rs:7-13](). 

The internal `Encoder` abstraction unifies stage-specific binding calls (`setBuffer`, `setTexture`, `setSamplerState`) across vertex, fragment, object (task), mesh, and compute pipelines [wgpu-hal/src/metal/command.rs:55-154]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    Enc["CommandEncoder [wgpu-hal/src/metal/command.rs:156]"]
    Blit["enter_blit() [wgpu-hal/src/metal/command.rs:161]"]
    EncEnum["Encoder<'e> [wgpu-hal/src/metal/command.rs:55]"]
    VertEnc["Encoder::Vertex(MTLRenderCommandEncoder) [wgpu-hal/src/metal/command.rs:56]"]
    CompEnc["Encoder::Compute(MTLComputeCommandEncoder) [wgpu-hal/src/metal/command.rs:60]"]
    SetBuf["Encoder::set_buffer() [wgpu-hal/src/metal/command.rs:74]"]

    Enc --> Blit
    Enc --> EncEnum
    EncEnum --> VertEnc
    EncEnum --> CompEnc
    EncEnum --> SetBuf
```
*Figure 2: Command Encoding and Stage Abstraction.*

Sources: `wgpu-hal/src/metal/command.rs`

---

## 6. CAMetalLayer Surface Handling and EDR

Surface creation supports AppKit (`NSView`) and UIKit (`UIView`) window handles, wrapping them in a `CAMetalLayer` [wgpu-hal/src/metal/mod.rs:164-187](). 

Extended Dynamic Range (EDR) is exposed through `Surface::display_hdr_info` [wgpu-hal/src/metal/surface.rs:65](). It resolves the hosting `NSScreen` via `hosting_window` [wgpu-hal/src/metal/surface.rs:22](), querying `maximumExtendedDynamicRangeColorComponentValue` and other EDR headroom multipliers [wgpu-hal/src/metal/surface.rs:118-145]().

Sources: `wgpu-hal/src/metal/surface.rs`, `wgpu-hal/src/metal/mod.rs`

---

# Page: GLES and WebGL Backend

# GLES and WebGL Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wgpu-hal/examples/raw-gles.rs](wgpu-hal/examples/raw-gles.rs)
- [wgpu-hal/src/gles/adapter.rs](wgpu-hal/src/gles/adapter.rs)
- [wgpu-hal/src/gles/command.rs](wgpu-hal/src/gles/command.rs)
- [wgpu-hal/src/gles/conv.rs](wgpu-hal/src/gles/conv.rs)
- [wgpu-hal/src/gles/device.rs](wgpu-hal/src/gles/device.rs)
- [wgpu-hal/src/gles/egl.rs](wgpu-hal/src/gles/egl.rs)
- [wgpu-hal/src/gles/mod.rs](wgpu-hal/src/gles/mod.rs)
- [wgpu-hal/src/gles/queue.rs](wgpu-hal/src/gles/queue.rs)
- [wgpu-hal/src/gles/web.rs](wgpu-hal/src/gles/web.rs)
- [wgpu-hal/src/gles/wgl.rs](wgpu-hal/src/gles/wgl.rs)

</details>



The OpenGL ES (GLES) and WebGL backend in `wgpu-hal` provides cross-platform support for OpenGL ES 3.0+ and WebGL 2.0. It bridges WebGPU concepts—such as explicit bind groups, pipeline layouts, and deferred command submission—onto the imperative and stateful GL API model using the `glow` crate for OpenGL function loading. 

This section details platform-specific context creation (EGL, WGL, and Web), adapter probing, device resource allocation, program compilation/reflection, and the deferred command execution architecture managed by `Queue`.

---

## 1. Context Creation: EGL, WGL, and Web

To interact with a display surface or offscreen target, the GLES backend relies on platform-specific context providers that manage OpenGL context lifetime, thread association, and function loading.

### EGL (Linux, Android, and ANGLE on Windows)
Managed in `wgpu-hal/src/gles/egl.rs`, EGL handles configuration selection via `choose_config`, which iterates through offscreen and windowed tiers to find an acceptable framebuffer configuration supporting ES2/ES3 and optional sRGB surfaces [wgpu-hal/src/gles/egl.rs:93-177]. It also hooks into `EGL_KHR_debug` extensions to route runtime errors and warnings through the `log` facade (`egl_debug_proc`) [wgpu-hal/src/gles/egl.rs:55-80].

### WGL (Native Windows)
Managed in `wgpu-hal/src/gles/wgl.rs`, the WGL provider wraps `HGLRC` contexts. The `AdapterContext` structure guards thread access using a `Mutex` with timeout protection to prevent deadlocks [wgpu-hal/src/gles/wgl.rs:42-77]. Function pointers are loaded dynamically via `wglGetProcAddress` with fallbacks to standard module exports [wgpu-hal/src/gles/wgl.rs:190-199].

### Web / WebGL (Wasm Browsers)
Managed in `wgpu-hal/src/gles/web.rs`, the WebGL provider interfaces directly with `web_sys::WebGl2RenderingContext`. `Instance::create_surface_from_canvas` extracts the WebGL2 context from HTML canvas elements or offscreen canvases using `canvas.get_context_with_context_options("webgl2", ...)` [wgpu-hal/src/gles/web.rs:36-52]. The resulting `AdapterContext` wraps a `glow::Context` initialized from the web context [wgpu-hal/src/gles/web.rs:12-28].

```mermaid
graph TD
  A["Instance"] -->|wgpu-hal/src/gles/egl.rs| B["EglContext"]
  A -->|wgpu-hal/src/gles/wgl.rs| C["WglContext"]
  A -->|wgpu-hal/src/gles/web.rs| D["AdapterContext (WebGL)"]
  B --> E["glow::Context"]
  C --> E
  D --> E
```
*Sources: [wgpu-hal/src/gles/egl.rs:55-177](), [wgpu-hal/src/gles/wgl.rs:42-199](), [wgpu-hal/src/gles/web.rs:12-108]()*

---

## 2. Adapter Probing and Capabilities

Adapter probing queries the underlying GL driver for version strings, renderer information, and extension support. 

### Version Parsing
`Adapter::parse_version` and `Adapter::parse_full_version` extract major and minor version numbers from strings returned by `gl::VERSION` and `gl::SHADING_LANGUAGE_VERSION`, handling vendor-specific prefixes and WebGL signatures (e.g., mapping WebGL 2.0 to OpenGL ES 3.0) [wgpu-hal/src/gles/adapter.rs:25-110].

### Adapter Information and Inference
`Adapter::make_info` constructs a `wgt::AdapterInfo` struct [wgpu-hal/src/gles/adapter.rs:112-179]. Because standard OpenGL does not provide a direct query for device type (Discrete vs. Integrated), `wgpu-hal` inspects the vendor and renderer strings against heuristic lists (e.g., detecting `tegra`, `intel`, `swiftshader`, or `mali`) to assign appropriate `wgt::DeviceType` values [wgpu-hal/src/gles/adapter.rs:116-179].

```mermaid
graph TD
  S["gl::GetString"] -->|Version String| P["Adapter::parse_version"]
  S -->|Renderer String| I["Adapter::make_info"]
  P --> V["Major / Minor Version"]
  I --> T["wgt::DeviceType Inference"]
  I --> D["Vendor ID Mapping"]
```
*Sources: [wgpu-hal/src/gles/adapter.rs:25-179]()*

---

## 3. Device Resource Creation and Shader Reflection

The GLES backend maps WebGPU resources to OpenGL handles (textures, buffers, query sets) and manages shader compilation and reflection.

### Native and External Interop
Devices can wrap pre-existing OpenGL resources via unsafe interop methods like `Device::texture_from_raw` and `Device::texture_from_raw_renderbuffer`, which accept raw `NonZeroU32` handles and optional drop callbacks [wgpu-hal/src/gles/device.rs:134-178].

### Shader Compilation and Reflection (`CompilationContext`)
During pipeline creation, `CompilationContext::consume_reflection` processes reflection data from `naga::back::glsl` [wgpu-hal/src/gles/device.rs:37-124]:
1. **Uniform and Storage Buffers**: Maps global variables to uniform buffer objects (UBOs) or shader storage buffer objects (SSBOs) and records their layout slots [wgpu-hal/src/gles/device.rs:46-71].
2. **Textures and Samplers**: Associates texture bindings with sampler linear indices in `SamplerBindMap` to accommodate GL's combined texture-sampler model [wgpu-hal/src/gles/device.rs:73-96].
3. **Attributes and Varyings**: Binds vertex attribute locations (`gl.bind_attrib_location`) and fragment data outputs (`gl.bind_frag_data_location`) [wgpu-hal/src/gles/device.rs:98-116].

```mermaid
graph TD
  CM["Naga Shader Module"] --> CC["CompilationContext::consume_reflection"]
  CC -->|Uniform / Storage| UB["Name Binding Map"]
  CC -->|Textures / Samplers| SB["Sampler Bind Map"]
  CC -->|Varyings| AT["Attrib / Frag Data Locations"]
```
*Sources: [wgpu-hal/src/gles/device.rs:37-124], [wgpu-hal/src/gles/device.rs:134-178]*

---

## 4. Deferred Command Stream and Queue Execution

Unlike native APIs with immediate command buffer recording, GLES is stateful and immediate. `wgpu-hal` implements a deferred command stream where recording operations append abstract `Command` variants to a `CommandBuffer` [wgpu-hal/src/gles/command.rs:76-99].

### Command Recording and State Tracking
`CommandEncoder` tracks internal pipeline states (topology, vertex buffers, blend state, samplers) inside a `State` struct [wgpu-hal/src/gles/command.rs:8-43]. When vertex data or bindings change, dirty masks trigger updates (e.g., `CommandEncoder::rebind_vertex_data` handles instance offsets and strides depending on whether `VERTEX_BUFFER_LAYOUT` private capabilities are available) [wgpu-hal/src/gles/command.rs:134-177].

### Queue Execution (`Queue::process`)
When commands are submitted, `Queue` executes the recorded command stream by issuing corresponding `glow` API calls. This phase handles:
- Framebuffer attachment setup (`Queue::set_attachment`) [wgpu-hal/src/gles/queue.rs:107-174].
- Manual shader clears (`Queue::perform_shader_clear`) as workarounds for driver-specific clearing bugs on Mesa [wgpu-hal/src/gles/queue.rs:55-86].
- Resetting rendering states between passes [wgpu-hal/src/gles/queue.rs:88-105].

```mermaid
graph TD
  CE["CommandEncoder"] -->|Records Commands| CB["CommandBuffer"]
  CB -->|Submitted to| Q["Queue::process"]
  Q -->|Invokes glow calls| GL["glow::Context"]
  GL -->|State changes| DRV["OpenGL Driver"]
```
*Sources: [wgpu-hal/src/gles/command.rs:8-99], [wgpu-hal/src/gles/queue.rs:53-174]*

---

## 5. Program Cache and Binding Model

The GLES backend addresses architectural mismatches between WebGPU and OpenGL through specialized binding strategies:

| Feature | WebGPU Model | GLES Backend Strategy |
| :--- | :--- | :--- |
| **Samplers** | Independent bind group entries | Combined texture-sampler objects tracked via `SamplerBindMap` [wgpu-hal/src/gles/mod.rs:16-26] |
| **Vertex Buffers** | Separate layout and buffer bindings | Lazy binding with stride/offset tracking; emulation for `first_instance` via uniform adjustments or attribute offset modification [wgpu-hal/src/gles/mod.rs:35-80] |
| **Capabilities** | Core feature flags | `PrivateCapabilities` bitflags managing `BUFFER_ALLOCATION`, `SHADER_BINDING_LAYOUT`, etc. [wgpu-hal/src/gles/mod.rs:194-202] |

*Sources: [wgpu-hal/src/gles/mod.rs:16-202]*

---

# Page: Device Capabilities

# Device Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/src/init.rs](tests/src/init.rs)
- [wgpu-core/src/limits.rs](wgpu-core/src/limits.rs)
- [wgpu-info/src/human.rs](wgpu-info/src/human.rs)
- [wgpu-types/src/adapter.rs](wgpu-types/src/adapter.rs)
- [wgpu-types/src/backend.rs](wgpu-types/src/backend.rs)
- [wgpu-types/src/device.rs](wgpu-types/src/device.rs)
- [wgpu-types/src/features.rs](wgpu-types/src/features.rs)
- [wgpu-types/src/instance.rs](wgpu-types/src/instance.rs)
- [wgpu-types/src/limits.rs](wgpu-types/src/limits.rs)
- [wgpu-types/src/render.rs](wgpu-types/src/render.rs)
- [wgpu-types/src/surface.rs](wgpu-types/src/surface.rs)
- [wgpu-types/src/texture.rs](wgpu-types/src/texture.rs)
- [wgpu-types/src/tokens.rs](wgpu-types/src/tokens.rs)

</details>



## Purpose and Scope

This page describes how `wgpu-hal` queries device capabilities from native graphics APIs and maps them to WebGPU's portable feature set. This includes:

- Detecting supported features, limits, and format capabilities from native APIs [wgpu-types/src/features.rs:1-10](), [wgpu-types/src/limits.rs:1-10]().
- Mapping native capabilities to `wgt::Features`, `wgt::DownlevelFlags`, and `wgt::Limits`.
- Validating that requested features are available on the device [wgpu-core/src/limits.rs:61-73]().
- Determining texture format and surface capabilities.
- How these capabilities flow from the HAL up through `wgpu-core` to the public `wgpu` API.

For information about the HAL trait architecture that defines these capability interfaces, see [3.1 HAL Architecture](). For details on individual backend implementations, see [3.2 Backend Implementations]().

Sources: [wgpu-types/src/features.rs:1-10](), [wgpu-types/src/limits.rs:1-10](), [wgpu-core/src/limits.rs:61-73]()

## Capability Type System

`wgpu-hal` represents device capabilities through several distinct type categories, primarily defined in the `wgpu-types` (aliased as `wgt`) crate:

| Type | Purpose | Examples |
|------|---------|----------|
| `wgt::Features` | Optional capabilities that enable additional functionality beyond the core WebGPU spec [wgpu-types/src/features.rs:1-10]. | `DEPTH_CLIP_CONTROL`, `TIMESTAMP_QUERY`, `SHADER_F16` [wgpu-types/src/features.rs:39-66] |
| `wgt::Limits` | Numeric constraints on resource sizes and quantities [wgpu-types/src/limits.rs:106-120]. | `max_texture_dimension_2d`, `max_bind_groups`, `max_buffer_size` [wgpu-types/src/limits.rs:20-57] |
| `TextureFormatCapabilities` | Operations supported for specific texture formats at the HAL level. | `SAMPLED_LINEAR`, `STORAGE_READ_WRITE`, `COLOR_ATTACHMENT` |
| `SurfaceCapabilities` | Swapchain presentation modes, alpha modes, and format support. | `present_modes`, `formats`, `alpha_modes` [wgpu-types/src/surface.rs:1-11] |

Sources: [wgpu-types/src/features.rs:1-10](), [wgpu-types/src/limits.rs:1-120](), [wgpu-types/src/surface.rs:1-11]()

## Capability Detection Flow

The flow of capability information starts at the hardware/driver level and is normalized as it moves up the stack from `wgpu-hal` through `wgpu-core` to the public `wgpu` API [wgpu-core/src/limits.rs:156-174]().

### Data Flow and Code Entity Space Diagram

```mermaid
graph TD
    subgraph "HAL Layer (wgpu-hal)"
        Adapter["hal::Adapter"] -->|"enumerate_adapters()"| Native["Native API Queries"]
        Native -->|"Map to"| RawCaps["hal::ExposedAdapter::capabilities"]
    end

    subgraph "Core Layer (wgpu-core)"
        RawCaps -->|"AdapterId"| CoreAdapter["wgpu_core::hub::Adapter"]
        CoreAdapter -->|"wgpu_core::limits::check_limits()"| DeviceDesc["wgt::DeviceDescriptor"]
    end

    subgraph "Public API (wgpu)"
        DeviceDesc -->|"request_device()"| PublicDevice["wgpu::Device"]
        PublicDevice -->|"limits()"| App["Application"]
    end

    Native -- "vkGetPhysicalDeviceFeatures2" --> Vulkan["Vulkan Backend"]
    Native -- "CheckFeatureSupport" --> DX12["DX12 Backend"]
    Native -- "MTLDevice features" --> Metal["Metal Backend"]
```

Sources: [wgpu-core/src/limits.rs:61-74](), [wgpu-core/src/limits.rs:156-174]()

## Features Bitflags

`wgpu` distinguishes between WebGPU standard features and native extensions. These are managed via bitflags in `wgpu-types` using an array-backed bitflags macro structure to handle the large number of flags without exceeding primitive word sizes in FFI [wgpu-types/src/features.rs:149-191]().

### Feature Categories

1. **WebGPU Standard Features**: Mapped from the official spec (e.g., `DEPTH_CLIP_CONTROL`, `TEXTURE_COMPRESSION_BC`) [wgpu-types/src/features.rs:39-46]().
2. **Native Extensions**: Features specific to `wgpu` or underlying native APIs (e.g., `PUSH_CONSTANTS`, `TEXTURE_BINDING_ARRAY`).
3. **WGPU Internal Features**: Used for internal tracking or experimental functionality guarded by `ExperimentalFeatures` [wgpu-types/src/tokens.rs:5-9]().

### Vulkan Physical Device Mapping

The Vulkan backend manages features by inspecting `VkPhysicalDeviceFeatures2` and mapping them to `wgt::Features`.

```mermaid
classDiagram
    class PhysicalDeviceFeatures {
        +vk::PhysicalDeviceFeatures core
        +Option descriptor_indexing
        +Option timeline_semaphore
        +Option robustness2
        +Option multiview
        +Option mesh_shader
        +from_extensions_and_requested_features()
    }
    class VulkanAdapter {
        +raw_physical_device
        +expose_adapter()
    }
    VulkanAdapter --> PhysicalDeviceFeatures : "populates"
```

Sources: [wgpu-types/src/features.rs:39-191](), [wgpu-types/src/tokens.rs:5-9]()

## Numeric Limits

Limits define the boundary constraints of GPU resources. `wgpu` provides several default limit sets such as `Limits::downlevel_defaults()`, `Limits::downlevel_webgl2_defaults()`, and `Limits::default()` [wgpu-types/src/limits.rs:109-120]().

### Limit Adjustment and Validation

When a device is requested via `DeviceDescriptor`, `wgpu-core` validates the requested limits using `wgpu_core::limits::check_limits`, which compares requested values against allowed hardware limits and returns any `FailedLimit` errors [wgpu-core/src/limits.rs:46-73]().

```mermaid
graph LR
    Req["wgt::DeviceDescriptor.required_limits"] --> Check["wgpu_core::limits::check_limits"]
    Allowed["hal::ExposedAdapter.capabilities.limits"] --> Check
    Check -->|"Valid"| Success["Device Creation Succeeds"]
    Check -->|"Invalid"| Fail["FailedLimit Error Returned"]
```

`wgpu-core` can also apply limit bucketing via `Bucket::try_apply_to` to reduce fingerprinting risks in web environments by rounding down hardware capabilities to predefined buckets [wgpu-core/src/limits.rs:156-174]().

Sources: [wgpu-types/src/limits.rs:106-120](), [wgpu-core/src/limits.rs:46-73](), [wgpu-core/src/limits.rs:156-174]()

## Implementation Details: Mapping and Conversion

The system relies on conversion functions to bridge types between the public API and `wgpu-hal`.

### Resource Usage and Format Mapping
The HAL uses granular usage flags for textures and buffers (`TextureUsages`) [wgpu-types/src/texture.rs:173-193](). For example, texture formats (`wgt::TextureFormat`) are mapped directly to backend-specific formats (such as `vk::Format` in Vulkan or Metal pixel formats).

Sources: [wgpu-types/src/texture.rs:173-193]()

---

# Page: Shader Compilation

# Shader Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [naga/src/back/glsl/features.rs](naga/src/back/glsl/features.rs)
- [naga/src/back/glsl/mod.rs](naga/src/back/glsl/mod.rs)
- [naga/src/back/hlsl/writer.rs](naga/src/back/hlsl/writer.rs)
- [naga/src/back/msl/writer.rs](naga/src/back/msl/writer.rs)
- [naga/src/back/spv/block.rs](naga/src/back/spv/block.rs)
- [naga/src/back/spv/image.rs](naga/src/back/spv/image.rs)
- [naga/src/back/spv/index.rs](naga/src/back/spv/index.rs)
- [naga/src/back/spv/mod.rs](naga/src/back/spv/mod.rs)
- [naga/src/back/spv/subgroup.rs](naga/src/back/spv/subgroup.rs)
- [naga/src/back/spv/writer.rs](naga/src/back/spv/writer.rs)
- [naga/src/back/wgsl/writer.rs](naga/src/back/wgsl/writer.rs)
- [naga/src/diagnostic_filter.rs](naga/src/diagnostic_filter.rs)
- [naga/src/front/wgsl/error.rs](naga/src/front/wgsl/error.rs)
- [naga/src/front/wgsl/lower/construction.rs](naga/src/front/wgsl/lower/construction.rs)
- [naga/src/front/wgsl/lower/conversion.rs](naga/src/front/wgsl/lower/conversion.rs)
- [naga/src/front/wgsl/lower/mod.rs](naga/src/front/wgsl/lower/mod.rs)
- [naga/src/front/wgsl/mod.rs](naga/src/front/wgsl/mod.rs)
- [naga/src/front/wgsl/parse/ast.rs](naga/src/front/wgsl/parse/ast.rs)
- [naga/src/front/wgsl/parse/directive/enable_extension.rs](naga/src/front/wgsl/parse/directive/enable_extension.rs)
- [naga/src/front/wgsl/parse/lexer.rs](naga/src/front/wgsl/parse/lexer.rs)
- [naga/src/front/wgsl/parse/mod.rs](naga/src/front/wgsl/parse/mod.rs)
- [naga/src/front/wgsl/tests.rs](naga/src/front/wgsl/tests.rs)
- [naga/src/lib.rs](naga/src/lib.rs)
- [naga/src/proc/constant_evaluator.rs](naga/src/proc/constant_evaluator.rs)
- [naga/src/proc/index.rs](naga/src/proc/index.rs)
- [naga/src/proc/mod.rs](naga/src/proc/mod.rs)
- [naga/src/proc/type_methods.rs](naga/src/proc/type_methods.rs)
- [naga/src/valid/compose.rs](naga/src/valid/compose.rs)
- [naga/src/valid/expression.rs](naga/src/valid/expression.rs)
- [naga/tests/naga/validation.rs](naga/tests/naga/validation.rs)
- [naga/tests/naga/wgsl_errors.rs](naga/tests/naga/wgsl_errors.rs)

</details>



This page introduces `naga`, the shader compiler and validator used by wgpu. It covers the supported shader languages, the high-level compilation pipeline, and how naga integrates with `wgpu-core` during pipeline creation. 

For architectural detail on the IR and internal pipeline, see [Naga Architecture](#4.1). For the WGSL frontend specifically, see [WGSL Frontend](#4.2). For backend translation details, see [Shader Translation](#4.3). For validation internals, see [Shader Validation](#4.4). For CLI tooling and CI validation, see [Shader Tools](#4.5).

---

## What naga does

`naga` is a pure-Rust, `no_std`-compatible shader compilation and validation library. It provides parsing of various shader source languages into a unified intermediate representation (`ir::Module`), validation of this IR against WebGPU and language specifications via `valid::Validator`, and translation into native target shading languages using backend `Writer` implementations [naga/src/lib.rs:1-60]().

It serves as the single chokepoint through which all shader code passes in wgpu, ensuring safety, portability, and correct resource layout translation across disparate graphics APIs.

Sources: [naga/src/lib.rs:1-60]()

---

## Supported Languages

The set of active frontends and backends is controlled by Cargo feature flags on the `naga` crate. The compiler supports multiple input formats and can emit code for multiple target environments.

| Direction | Language | Feature flag | Key module |
|-----------|----------|--------------|------------|
| **Frontend** | WGSL | `wgsl-in` | `naga::front::wgsl` |
| **Frontend** | SPIR-V | `spv-in` | `naga::front::spv` |
| **Frontend** | GLSL | `glsl-in` | `naga::front::glsl` |
| **Backend** | SPIR-V | `spv-out` | `naga::back::spv` |
| **Backend** | MSL | `msl-out` | `naga::back::msl` |
| **Backend** | HLSL | `hlsl-out` | `naga::back::hlsl` |
| **Backend** | GLSL | `glsl-out` | `naga::back::glsl` |
| **Backend** | WGSL | `wgsl-out` | `naga::back::wgsl` |

Sources: [naga/src/lib.rs:11-13](), [naga/src/back/wgsl/writer.rs:9-20](), [naga/src/back/msl/writer.rs:16-34](), [naga/src/back/hlsl/writer.rs:11-25](), [naga/src/back/glsl/mod.rs:46-48]()

---

## High-Level Pipeline

All shader inputs follow a standardized three-phase path: parsing into IR, structural and semantic validation, and backend translation. 

**Naga Compilation Pipeline Integration**
```mermaid
flowchart LR
  WGSL["WGSL source"]
  SPIRVIN["SPIR-V binary"]
  GLSLIN["GLSL source"]

  subgraph "naga"
    FW["front::wgsl::parse_str"]
    FS["front::spv::Frontend"]
    FG["front::glsl::Frontend"]
  end

  IR["ir::Module"]

  subgraph "validation and backends"
    VAL["valid::Validator::validate"]
    BSP["back::spv::Writer"]
    BMS["back::msl::Writer"]
    BHL["back::hlsl::Writer"]
    BGL["back::glsl::Writer"]
    BWG["back::wgsl::Writer"]
  end

  SPIRVOUT["SPIR-V binary"]
  MSLOUT["MSL source"]
  HLSLOUT["HLSL source"]
  GLSLOUT["GLSL source"]
  WGSLOUT["WGSL source"]

  WGSL --> FW --> IR
  SPIRVIN --> FS --> IR
  GLSLIN --> FG --> IR
  IR --> VAL --> BSP --> SPIRVOUT
  VAL --> BMS --> MSLOUT
  VAL --> BHL --> HLSLOUT
  VAL --> BGL --> GLSLOUT
  VAL --> BWG --> WGSLOUT
```
Sources: [naga/src/lib.rs:13-66](), [naga/src/back/spv/writer.rs:68-124](), [naga/src/back/msl/writer.rs:189-200](), [naga/src/back/hlsl/writer.rs:154-172](), [naga/src/back/wgsl/writer.rs:142-160]()

---

## The Intermediate Representation: `naga::Module`

The central data structure is `ir::Module`. Every frontend produces a `Module` and every backend consumes one. It holds arenas for types, constants, global variables, and functions to ensure memory safety and efficient lookup.

**Module IR Data Structures**
```mermaid
classDiagram
  class Module["ir::Module"] {
    +UniqueArena~Type~ types
    +Arena~Constant~ constants
    +Arena~Override~ overrides
    +Arena~GlobalVariable~ global_variables
    +Arena~Function~ functions
    +Vec~EntryPoint~ entry_points
    +Arena~Expression~ global_expressions
  }
  class Function["ir::Function"] {
    +Vec~FunctionArgument~ arguments
    +Option~FunctionResult~ result
    +Arena~LocalVariable~ local_variables
    +Arena~Expression~ expressions
    +Block body
  }
  class EntryPoint["ir::EntryPoint"] {
    +ShaderStage stage
    +String name
    +Function function
    +u32[3] workgroup_size
  }
  class Type["ir::Type"] {
    +Option~String~ name
    +TypeInner inner
  }
  class Expression["ir::Expression"] {
    <<enum>>
  }

  Module --> Function
  Module --> EntryPoint
  Module --> Type
  EntryPoint --> Function
  Function --> Expression
```
Sources: [naga/src/lib.rs:125-135](), [naga/src/front/wgsl/lower/mod.rs:101-109](), [naga/src/front/wgsl/lower/mod.rs:185-189]()

---

## Child Pages

For more detailed information on specific subsystems of Naga, refer to the following child pages:

- **[Naga Architecture](#4.1)** — Describe naga's overall architecture: the Module IR, arenas and handles, frontend/backend pipeline, module compaction, spans/errors, naga-types and wgpu-naga-bridge integration.
- **[WGSL Frontend](#4.2)** — Document the WGSL frontend: Lexer, Parser/ast::TranslationUnit, Lowerer contexts, conversions and construction, enable extensions, diagnostic filters, constant evaluation, and ParseError reporting.
- **[Shader Translation](#4.3)** — Document naga's backends: the Writer pattern across MSL, HLSL, GLSL, SPIR-V, WGSL and DOT; pipeline constants/override processing; namer and keyword lists; backend-specific concerns.
- **[Shader Validation](#4.4)** — Document naga validation: Validator, ValidationFlags, Capabilities, ModuleInfo, the analyzer (uniformity, global usage), type/expression/function/interface/handle validation and error types.
- **[Shader Tools](#4.5)** — Document the naga-cli tool and the naga-xtask validation system used in CI with external validators (spirv-val, xcrun, glslangValidator, dxc/fxc), plus snapshot test outputs.

Sources: [naga/src/lib.rs:1-100]()

---

# Page: Naga Architecture

# Naga Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/review-checklist.md](docs/review-checklist.md)
- [naga/src/arena/handle.rs](naga/src/arena/handle.rs)
- [naga/src/arena/handle_set.rs](naga/src/arena/handle_set.rs)
- [naga/src/arena/handlevec.rs](naga/src/arena/handlevec.rs)
- [naga/src/arena/mod.rs](naga/src/arena/mod.rs)
- [naga/src/arena/range.rs](naga/src/arena/range.rs)
- [naga/src/arena/unique_arena.rs](naga/src/arena/unique_arena.rs)
- [naga/src/back/dot/mod.rs](naga/src/back/dot/mod.rs)
- [naga/src/back/glsl/conv.rs](naga/src/back/glsl/conv.rs)
- [naga/src/common/diagnostic_debug.rs](naga/src/common/diagnostic_debug.rs)
- [naga/src/common/diagnostic_display.rs](naga/src/common/diagnostic_display.rs)
- [naga/src/common/mod.rs](naga/src/common/mod.rs)
- [naga/src/common/predeclared.rs](naga/src/common/predeclared.rs)
- [naga/src/common/wgsl/diagnostics.rs](naga/src/common/wgsl/diagnostics.rs)
- [naga/src/common/wgsl/mod.rs](naga/src/common/wgsl/mod.rs)
- [naga/src/common/wgsl/to_wgsl.rs](naga/src/common/wgsl/to_wgsl.rs)
- [naga/src/common/wgsl/types.rs](naga/src/common/wgsl/types.rs)
- [naga/src/compact/expressions.rs](naga/src/compact/expressions.rs)
- [naga/src/compact/functions.rs](naga/src/compact/functions.rs)
- [naga/src/compact/handle_set_map.rs](naga/src/compact/handle_set_map.rs)
- [naga/src/compact/mod.rs](naga/src/compact/mod.rs)
- [naga/src/compact/statements.rs](naga/src/compact/statements.rs)
- [naga/src/compact/types.rs](naga/src/compact/types.rs)
- [naga/src/error.rs](naga/src/error.rs)
- [naga/src/front/glsl/error.rs](naga/src/front/glsl/error.rs)
- [naga/src/front/spv/error.rs](naga/src/front/spv/error.rs)
- [naga/src/front/type_gen.rs](naga/src/front/type_gen.rs)
- [naga/src/front/wgsl/index.rs](naga/src/front/wgsl/index.rs)
- [naga/src/front/wgsl/parse/conv.rs](naga/src/front/wgsl/parse/conv.rs)
- [naga/src/front/wgsl/parse/directive.rs](naga/src/front/wgsl/parse/directive.rs)
- [naga/src/ir/mod.rs](naga/src/ir/mod.rs)
- [naga/src/non_max_u32.rs](naga/src/non_max_u32.rs)
- [naga/src/proc/layouter.rs](naga/src/proc/layouter.rs)
- [naga/src/proc/overloads/constructor_set.rs](naga/src/proc/overloads/constructor_set.rs)
- [naga/src/proc/overloads/rule.rs](naga/src/proc/overloads/rule.rs)
- [naga/src/proc/overloads/utils.rs](naga/src/proc/overloads/utils.rs)
- [naga/src/span.rs](naga/src/span.rs)

</details>



## Purpose and Scope

This document describes the design of Naga's Intermediate Representation (IR), the `naga::Module` structure that contains all shader data, and the overall compilation pipeline from frontend to backend. Naga serves as the shader translation and validation engine for `wgpu`.

Sources: [naga/src/lib.rs:1-68]()

## Core Design Principles

Naga's architecture is built on fundamental principles that enable robust cross-language shader translation:

### IR-Based Translation

All shader translations flow through a common intermediate representation. Rather than implementing N×M translators for N input languages and M output languages, Naga implements N frontends and M backends, requiring only N+M components.

```mermaid
graph LR
    WGSL["WGSL Source"]
    GLSL_IN["GLSL Source"]
    SPIRV_IN["SPIR-V Binary"]
    
    IR["naga::Module"]
    
    MSL["naga::back::msl::Writer"]
    SPIRV_OUT["naga::back::spv::Writer"]
    HLSL["naga::back::hlsl::Writer"]
    GLSL_OUT["naga::back::glsl::Writer"]
    WGSL_OUT["naga::back::wgsl::Writer"]
    
    WGSL --> IR
    GLSL_IN --> IR
    SPIRV_IN --> IR
    
    IR --> MSL
    IR --> SPIRV_OUT
    IR --> HLSL
    IR --> GLSL_OUT
    IR --> WGSL_OUT
```
Sources: [naga/src/lib.rs:1-68]()

### Arenas, Unique Arenas, and Handles

All major IR components (types, constants, expressions, statements) are stored in `Arena<T>` [naga/src/arena/mod.rs:52-57]() or `UniqueArena<T>` [naga/src/arena/unique_arena.rs:27-37]() structures. References between components use typed `Handle<T>` [naga/src/arena/handle.rs:1-20]() values rather than raw pointers or indices. This provides type safety, efficient iteration, and clear ownership.

```mermaid
graph TB
    Module["naga::ir::Module"]
    TypeArena["UniqueArena&lt;Type&gt;<br/>types"]
    ConstArena["Arena&lt;Constant&gt;<br/>constants"]
    GlobalArena["Arena&lt;GlobalVariable&gt;<br/>global_variables"]
    FuncArena["Arena&lt;Function&gt;<br/>functions"]
    
    Module --> TypeArena
    Module --> ConstArena
    Module --> GlobalArena
    Module --> FuncArena
    
    Function["naga::ir::Function"]
    ExprArena["Arena&lt;Expression&gt;<br/>expressions"]
    LocalArena["Arena&lt;LocalVariable&gt;<br/>local_variables"]
    
    FuncArena --> Function
    Function --> ExprArena
    Function --> LocalArena
```
Sources: [naga/src/lib.rs:112-135](), [naga/src/arena/mod.rs:52-57](), [naga/src/arena/unique_arena.rs:27-37](), [naga/src/ir/mod.rs:1-130]()

### Two-Phase Compilation

Naga separates parsing from code generation with an intermediate validation phase:

1.  **Frontend Phase**: Parse source → Build IR `naga::Module`.
2.  **Validation Phase**: Validate IR → Generate `naga::valid::ModuleInfo` via `naga::valid::Validator::validate`.
3.  **Backend Phase**: Generate target code using `naga::Module` + `naga::valid::ModuleInfo`.

Sources: [naga/src/lib.rs:21-49](), [naga/src/valid/mod.rs:1-100]()

## Module Compaction

To reduce memory usage and eliminate dead code prior to backend code generation, Naga provides module compaction via `naga::compact::compact` [naga/src/compact/mod.rs:68-68](). 

The `KeepUnused` configuration enum [naga/src/compact/mod.rs:21-24]() determines whether named objects like functions and global variables are retained or removed if they are unreferenced by entry points.

```mermaid
graph TB
    Module["naga::Module"] --> Tracer["naga::compact::ModuleTracer"]
    Tracer --> EntryPoints["Entry Points & Used Functions"]
    Tracer --> Retain["Retain Live Arenas via ExpressionTracer"]
    Retain --> Compact["naga::compact::compact"]
```
Sources: [naga/src/compact/mod.rs:19-68](), [naga/src/compact/expressions.rs:4-35]()

## Spans and Error Reporting

Source location tracking and error diagnostics are handled through `naga::Span` [naga/src/span.rs:14-17](), `naga::span::SourceLocation` [naga/src/span.rs:122-131](), and `naga::WithSpan` [naga/src/span.rs:138-141]().

- `Span` stores 32-bit byte offsets (`start` and `end`) within the source text [naga/src/span.rs:14-17]().
- `WithSpan<E>` augments errors with contextual `SpanContext` information [naga/src/span.rs:134-141]().
- `ShaderError<E>` formats parser and validation errors for output [naga/src/error.rs:5-10](). Control characters in source buffers are sanitized using `naga::error::replace_control_chars` [naga/src/error.rs:169-188]().

Sources: [naga/src/span.rs:14-141](), [naga/src/error.rs:5-188]()

## Frontend/Backend Pipeline Integration

```mermaid
graph TB
    subgraph "Frontends"
        WGSL["naga::front::wgsl"]
        SPV["naga::front::spv"]
        GLSL["naga::front::glsl"]
    end
    
    WGSL --> Module["naga::Module"]
    SPV --> Module
    GLSL --> Module
    
    Module --> Validator["naga::valid::Validator"]
    Validator --> Info["naga::valid::ModuleInfo"]
    
    Module --> Backends["naga::back::..."]
    Info --> Backends
```
Sources: [naga/src/lib.rs:21-49](), [naga/src/valid/mod.rs:1-100]()

## Naga Integration with wgpu

Naga integrates into `wgpu-core` and `wgpu-hal` via bridging crates:

- `wgpu-naga-bridge`: Converts `wgpu-types` features and downlevel limits into Naga `naga::valid::Capabilities` and validation flags.
- `naga-types`: Shares common type definitions across `naga` and `wgpu` workspace boundaries to avoid circular dependencies.

Sources: [naga/src/lib.rs:110-110]()

---

# Page: WGSL Frontend

# WGSL Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [naga/src/back/glsl/conv.rs](naga/src/back/glsl/conv.rs)
- [naga/src/common/wgsl/to_wgsl.rs](naga/src/common/wgsl/to_wgsl.rs)
- [naga/src/diagnostic_filter.rs](naga/src/diagnostic_filter.rs)
- [naga/src/front/wgsl/error.rs](naga/src/front/wgsl/error.rs)
- [naga/src/front/wgsl/lower/construction.rs](naga/src/front/wgsl/lower/construction.rs)
- [naga/src/front/wgsl/lower/conversion.rs](naga/src/front/wgsl/lower/conversion.rs)
- [naga/src/front/wgsl/lower/mod.rs](naga/src/front/wgsl/lower/mod.rs)
- [naga/src/front/wgsl/mod.rs](naga/src/front/wgsl/mod.rs)
- [naga/src/front/wgsl/parse/ast.rs](naga/src/front/wgsl/parse/ast.rs)
- [naga/src/front/wgsl/parse/conv.rs](naga/src/front/wgsl/parse/conv.rs)
- [naga/src/front/wgsl/parse/directive/enable_extension.rs](naga/src/front/wgsl/parse/directive/enable_extension.rs)
- [naga/src/front/wgsl/parse/lexer.rs](naga/src/front/wgsl/parse/lexer.rs)
- [naga/src/front/wgsl/parse/mod.rs](naga/src/front/wgsl/parse/mod.rs)
- [naga/src/front/wgsl/tests.rs](naga/src/front/wgsl/tests.rs)
- [naga/src/ir/mod.rs](naga/src/ir/mod.rs)
- [naga/src/proc/constant_evaluator.rs](naga/src/proc/constant_evaluator.rs)
- [naga/src/proc/type_methods.rs](naga/src/proc/type_methods.rs)
- [naga/src/valid/compose.rs](naga/src/valid/compose.rs)
- [naga/tests/naga/validation.rs](naga/tests/naga/validation.rs)
- [naga/tests/naga/wgsl_errors.rs](naga/tests/naga/wgsl_errors.rs)

</details>



This page documents the WGSL (WebGPU Shading Language) frontend in Naga, which parses WGSL shader code into an Abstract Syntax Tree (AST) and then lowers it to Naga's intermediate representation (IR). The frontend consists of three main phases: lexical analysis, AST construction, and lowering to IR.

For information about translating the IR into target shader languages after parsing, see [Shader Translation](4.3).

## Architecture Overview

The WGSL frontend processes source code through three main phases: lexical analysis, parsing into an AST, and lowering to Naga IR.

Title: WGSL Frontend Data Flow
```mermaid
graph TD
    source["WGSL Source Code"] --> lexer["Lexer"]
    lexer --> tokenStream["Token Stream"]
    tokenStream --> parser["Parser::parse()"]
    parser --> translationUnit["ast::TranslationUnit<'a>"]
    
    translationUnit --> indexGen["Index::generate()"]
    indexGen --> depOrder["dependency_order"]
    
    translationUnit --> lowerer["Lowerer::lower()"]
    depOrder --> lowerer
    
    lowerer --> nagaModule["ir::Module"]
    
    subgraph "AST Structures (ast.rs)"
        globalDecl["ast::GlobalDecl"]
        expression["ast::Expression<'a>"]
        statement["ast::Statement<'a>"]
        type["ast::Type<'a>"]
    end
    
    translationUnit --> globalDecl
    globalDecl --> expression
    globalDecl --> statement
    globalDecl --> type
    
    subgraph "Lowering Contexts (lower/mod.rs)"
        globalCtx["GlobalContext"]
        stmtCtx["StatementContext"]
        exprCtx["ExpressionContext"]
    end
    
    lowerer --> globalCtx
    globalCtx --> stmtCtx
    stmtCtx --> exprCtx
```

The key components are:

| Component | Primary Struct | Primary File | Purpose |
|-----------|----------------|--------------|---------|
| Lexer | `Lexer<'a>` | [naga/src/front/wgsl/parse/lexer.rs:135-140]() | Tokenizes source into token stream |
| Parser | `Parser` | [naga/src/front/wgsl/parse/mod.rs:194-198]() | Constructs `TranslationUnit` AST from tokens |
| Index Generator | `Index<'a>` | [naga/src/front/wgsl/index.rs:8-20]() | Orders global declarations by dependencies |
| Lowerer | `Lowerer<'source, '_>` | [naga/src/front/wgsl/lower/mod.rs:252-258]() | Transforms AST into `ir::Module` |
| Error Handler | `ParseError` | [naga/src/front/wgsl/error.rs:37-42]() | Provides detailed error reporting |

Sources: [naga/src/front/wgsl/parse/lexer.rs:135-140](), [naga/src/front/wgsl/parse/mod.rs:194-198](), [naga/src/front/wgsl/lower/mod.rs:252-258](), [naga/src/front/wgsl/error.rs:37-42]()

## Parsing Process

The parsing process converts WGSL source code into an Abstract Syntax Tree (AST) representation.

### Lexical Analysis

The lexer in [naga/src/front/wgsl/parse/lexer.rs]() breaks WGSL source code into tokens. It identifies tokens such as keywords, identifiers, and literals. A unique feature is the `discover_template_lists` function, which implements the WGSL template list discovery algorithm to distinguish `<` and `>` as either comparison operators or template brackets [naga/src/front/wgsl/parse/lexer.rs:135-158]().

Key token types include:

```rust
Token::Word(&'a str)      // Identifiers and keywords
Token::Number(Result)     // Numeric literals with potential NumberError
Token::Operation(char)    // Arithmetic/assignment operators
Token::LogicalOperation   // !=, ==, &&, ||, <=, >=
Token::Paren(char)        // (), [], {}
Token::TemplateArgsStart  // Discovered < for templates
Token::Attribute          // The @ symbol
```

Sources: [naga/src/front/wgsl/parse/lexer.rs:14-99](), [naga/src/front/wgsl/parse/lexer.rs:135-158]()

### Syntax Parsing

The `Parser` struct in [naga/src/front/wgsl/parse/mod.rs]() uses recursive descent parsing to construct an AST. It maintains a `Rule` stack for error checking [naga/src/front/wgsl/parse/mod.rs:125-139]().

Key parsing methods:
- `Parser::parse()`: Entry point that returns a `ast::TranslationUnit<'a>`.
- `Parser::global_decl()`: Handles global variables, functions, and structs.
- `Parser::statement()`: Processes function body statements.
- `Parser::expression()`: Parses expressions using an `ExpressionContext`.

The `ExpressionContext` used during parsing (not to be confused with the lowering context) manages the `local_table` for symbol resolution via a `SymbolTable` and tracks `unresolved` dependencies for global declarations [naga/src/front/wgsl/parse/mod.rs:30-83]().

Sources: [naga/src/front/wgsl/parse/mod.rs:30-83](), [naga/src/front/wgsl/parse/mod.rs:125-139]()

## Lowering to IR

Lowering transforms the AST into Naga's `ir::Module`. This is handled by the `Lowerer` and specialized contexts.

### Lowering Contexts

The lowering process uses several context structures to maintain state during AST-to-IR transformation:

Title: Lowering Context Hierarchy
```mermaid
graph TD
    lowerer["Lowerer::lower()"] --> globalCtx["GlobalContext"]
    
    subgraph "GlobalContext (lower/mod.rs)"
        gc_mod["module: &mut ir::Module"]
        gc_ext["enable_extensions: EnableExtensions"]
        gc_ast["ast_expressions: &Arena<ast::Expression>"]
    end
    
    globalCtx --> stmtCtx["StatementContext"]
    
    subgraph "StatementContext (lower/mod.rs)"
        sc_fun["function: &mut ir::Function"]
        sc_loc["local_table: &mut FastHashMap<Handle<ast::Local>, ...>"]
        sc_named["named_expressions: &mut FastIndexMap<Handle<ir::Expression>, (String, Span)>"]
    end
    
    stmtCtx --> exprCtx["ExpressionContext"]
    
    subgraph "ExpressionContext (lower/mod.rs)"
        ec_typ["typifier: &mut Typifier"]
        ec_type["expr_type: ExpressionContextType"]
        ec_ext["enable_extensions: EnableExtensions"]
    end
```

**Key Context Structures:**

1.  **`GlobalContext`**: Tracks `enable_extensions` and module-scope declarations [naga/src/front/wgsl/lower/mod.rs:90-109](). It can be converted into an `ExpressionContext` for constant or override evaluation via `as_const()` or `as_override()` [naga/src/front/wgsl/lower/mod.rs:112-136]().
2.  **`StatementContext`**: Manages the current `ir::Function` being built and its `local_table` (mapping `ast::Local` to Naga expressions) [naga/src/front/wgsl/lower/mod.rs:150-180]().
3.  **`ExpressionContext`**: Handles type resolution via the `Typifier` and differentiates between `Runtime`, `Constant`, and `Override` contexts [naga/src/front/wgsl/lower/mod.rs:215-241](). It provides the `grow_types` method to ensure type information is up to date.

Sources: [naga/src/front/wgsl/lower/mod.rs:90-147](), [naga/src/front/wgsl/lower/mod.rs:150-202](), [naga/src/front/wgsl/lower/mod.rs:215-241]()

### Expression Lowering and Construction

Expression lowering transforms AST nodes into `ir::Expression` handles. The `resolve_inner!`, `resolve_inner_binary!`, and `resolve!` macros are used extensively to query type information during this process [naga/src/front/wgsl/lower/mod.rs:45-86]().

**Constructor Handling:**
Constructor expressions (e.g., `vec3<f32>(...)` or `array(1, 2)`) are handled by `Lowerer::construct()` [naga/src/front/wgsl/lower/construction.rs:107-114]().
-   **Explicit Types**: `Constructor::Type` handles cases where the type is fully specified [naga/src/front/wgsl/lower/construction.rs:48-49]().
-   **Inferred Types**: `PartialVector`, `PartialMatrix`, and `PartialArray` variants handle inference (e.g., `vec3(1.0)` infers `f32` or `AbstractFloat`) [naga/src/front/wgsl/lower/construction.rs:25-40]().

Sources: [naga/src/front/wgsl/lower/mod.rs:45-86](), [naga/src/front/wgsl/lower/construction.rs:25-49](), [naga/src/front/wgsl/lower/construction.rs:107-146]()

## Automatic Conversions

WGSL supports automatic conversions, primarily for abstract numeric types (`AbstractInt`, `AbstractFloat`).

### Conversion Logic
The `try_automatic_conversions` function in [naga/src/front/wgsl/lower/conversion.rs]() implements the logic for:
1.  **Abstract to Concrete**: Converting `AbstractInt` to `i32`, `u32`, or `f32` [naga/src/front/wgsl/lower/conversion.rs:25-51]().
2.  **Leaf Scalars**: Using `try_automatic_conversion_for_leaf_scalar` to convert components of vectors or arrays [naga/src/front/wgsl/lower/conversion.rs:86-110]().
3.  **Load Rule**: While assumed applied before conversion, it ensures references are loaded to values where necessary [naga/src/front/wgsl/lower/conversion.rs:20-22]().

If a conversion is required for an array, the `ConstantEvaluator::cast_array` is invoked [naga/src/front/wgsl/lower/conversion.rs:131-137](). For other types, an `ir::Expression::As` is appended to the IR [naga/src/front/wgsl/lower/conversion.rs:139-144]().

Sources: [naga/src/front/wgsl/lower/conversion.rs:25-72](), [naga/src/front/wgsl/lower/conversion.rs:86-123](), [naga/src/front/wgsl/lower/conversion.rs:125-146]()

## Extensions and Diagnostics

### Enable Extensions
WGSL extensions are tracked via the `EnableExtensions` struct [naga/src/front/wgsl/parse/directive/enable_extension.rs:12-28](). It stores booleans for supported extensions like `f16`, `wgpu_ray_query`, and `clip_distances`. The `require` method ensures an extension is enabled before a feature is used (e.g., `task_payload` address space requires `wgpu_mesh_shader`) [naga/src/front/wgsl/parse/conv.rs:23-26]().

Sources: [naga/src/front/wgsl/parse/directive/enable_extension.rs:12-43](), [naga/src/front/wgsl/parse/conv.rs:23-26]()

### Diagnostic Filters
The frontend supports `@diagnostic` attributes and `diagnostic(...)` directives. These are managed via `DiagnosticFilterMap`, which associates a `FilterableTriggeringRule` (like `derivative_uniformity`) with a `Severity` (`Off`, `Info`, `Warning`, `Error`) [naga/src/diagnostic_filter.rs:134-136](). The `DiagnosticFilterMap::add` method handles adding new filters and detecting conflicts [naga/src/diagnostic_filter.rs:145-177]().

Sources: [naga/src/diagnostic_filter.rs:25-30](), [naga/src/diagnostic_filter.rs:134-136](), [naga/src/diagnostic_filter.rs:145-177]()

## Error Reporting

Errors are encapsulated in the `ParseError` struct, which integrates with `codespan-reporting` for high-quality terminal output [naga/src/front/wgsl/error.rs:37-42]().

| Method | Description |
|--------|-------------|
| `emit_to_stderr` | Prints the error with source snippets to stderr [naga/src/front/wgsl/error.rs:81-89](). |
| `emit_to_string` | Returns the formatted error message as a String [naga/src/front/wgsl/error.rs:110-116](). |
| `labels` | Returns an iterator over error spans and messages [naga/src/front/wgsl/error.rs:45-49](). |
| `location` | Returns a `SourceLocation` for the first label in the error message [naga/src/front/wgsl/error.rs:130-133](). |

The internal `Error` enum covers hundreds of specific WGSL validation and syntax issues, such as `UnknownAddressSpace`, `BadTextureSampleType`, and `Redefinition`. The `ExpectedToken` enum provides detailed information about what token was expected during parsing [naga/src/front/wgsl/error.rs:173-203]().

Sources: [naga/src/front/wgsl/error.rs:37-42](), [naga/src/front/wgsl/error.rs:81-89](), [naga/src/front/wgsl/error.rs:110-116](), [naga/src/front/wgsl/error.rs:45-49](), [naga/src/front/wgsl/error.rs:130-133](), [naga/src/front/wgsl/error.rs:173-203]()

---

- For details on non-WGSL frontends, see [SPIR-V and GLSL Frontends](#4.2.1).

---

# Page: SPIR-V and GLSL Frontends

# SPIR-V and GLSL Frontends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [naga/build.rs](naga/build.rs)
- [naga/fuzz/build.rs](naga/fuzz/build.rs)
- [naga/fuzz/fuzz_targets/glsl_parser.rs](naga/fuzz/fuzz_targets/glsl_parser.rs)
- [naga/fuzz/fuzz_targets/ir.rs](naga/fuzz/fuzz_targets/ir.rs)
- [naga/fuzz/fuzz_targets/spv_parser.rs](naga/fuzz/fuzz_targets/spv_parser.rs)
- [naga/fuzz/fuzz_targets/wgsl_parser.rs](naga/fuzz/fuzz_targets/wgsl_parser.rs)
- [naga/src/front/glsl/builtins.rs](naga/src/front/glsl/builtins.rs)
- [naga/src/front/glsl/context.rs](naga/src/front/glsl/context.rs)
- [naga/src/front/glsl/functions.rs](naga/src/front/glsl/functions.rs)
- [naga/src/front/glsl/parser.rs](naga/src/front/glsl/parser.rs)
- [naga/src/front/glsl/parser/declarations.rs](naga/src/front/glsl/parser/declarations.rs)
- [naga/src/front/glsl/parser/functions.rs](naga/src/front/glsl/parser/functions.rs)
- [naga/src/front/glsl/parser/types.rs](naga/src/front/glsl/parser/types.rs)
- [naga/src/front/spv/function.rs](naga/src/front/spv/function.rs)
- [naga/src/front/spv/image.rs](naga/src/front/spv/image.rs)
- [naga/src/front/spv/mod.rs](naga/src/front/spv/mod.rs)
- [naga/tests/in/glsl/5246-dual-iteration.frag](naga/tests/in/glsl/5246-dual-iteration.frag)
- [naga/tests/in/glsl/931-constant-emitting.frag](naga/tests/in/glsl/931-constant-emitting.frag)
- [naga/tests/in/glsl/constant-array-size.frag](naga/tests/in/glsl/constant-array-size.frag)
- [naga/tests/in/glsl/expressions.frag](naga/tests/in/glsl/expressions.frag)
- [naga/tests/in/glsl/fma.frag](naga/tests/in/glsl/fma.frag)
- [naga/tests/in/glsl/functions_call.frag](naga/tests/in/glsl/functions_call.frag)
- [naga/tests/in/glsl/images.frag](naga/tests/in/glsl/images.frag)
- [naga/tests/in/glsl/sampler-functions.frag](naga/tests/in/glsl/sampler-functions.frag)
- [naga/tests/in/glsl/samplers.frag](naga/tests/in/glsl/samplers.frag)
- [naga/tests/in/glsl/statements.frag](naga/tests/in/glsl/statements.frag)
- [naga/tests/in/glsl/vector-functions.frag](naga/tests/in/glsl/vector-functions.frag)
- [naga/tests/in/spv/gather-cmp.slang](naga/tests/in/spv/gather-cmp.slang)
- [naga/tests/in/spv/gather-cmp.spvasm](naga/tests/in/spv/gather-cmp.spvasm)
- [naga/tests/in/spv/gather.slang](naga/tests/in/spv/gather.slang)
- [naga/tests/in/spv/gather.spvasm](naga/tests/in/spv/gather.spvasm)
- [naga/tests/out/wgsl/glsl-images.frag.wgsl](naga/tests/out/wgsl/glsl-images.frag.wgsl)
- [naga/tests/out/wgsl/glsl-samplers.frag.wgsl](naga/tests/out/wgsl/glsl-samplers.frag.wgsl)
- [naga/tests/out/wgsl/spv-gather-cmp.wgsl](naga/tests/out/wgsl/spv-gather-cmp.wgsl)
- [naga/tests/out/wgsl/spv-gather.wgsl](naga/tests/out/wgsl/spv-gather.wgsl)

</details>



This page documents the non-WGSL shader frontends provided by the Naga shader compiler (`naga::front::spv` and `naga::front::glsl`). It details how binary SPIR-V modules and text-based GLSL shaders are parsed, mapped to Naga’s intermediate representation (IR) via lookup tables and context structures, handled for image/sampling operations, and verified through dedicated fuzzing targets.

---

## 1. SPIR-V Frontend Architecture

The SPIR-V parser transforms standard portable intermediate representation binary blobs into Naga `Module` IR (`[naga/src/front/spv/mod.rs:1-28]()`). Because SPIR-V identifies types, constants, variables, and instructions using numerical IDs (`spirv::Word`), while Naga relies on strongly typed `Handle` indices into `Arena` and `UniqueArena` collections, the SPIR-V frontend maintains extensive lookup tables (`[naga/src/front/spv/mod.rs:4-11]()`).

### ID Lookups and State Tracking
The parser validates instruction sequencing against the SPIR-V specification using a `ModuleState` automaton (`[naga/src/front/spv/mod.rs:145-160]`). Lookups from `spirv::Word` to IR handles use helper traits that return structured parser errors (`[naga/src/front/spv/mod.rs:162-172]`).

```mermaid
graph TD
  A["SPIR-V Binary Stream"] --> B["Instruction Iterator"]
  B --> C["ModuleState Validation\nnaga::front::spv::ModuleState"]
  C --> D["ID Lookup Maps\nFastHashMap<spirv::Word, T>"]
  D --> E["Function Processing\nnaga::front::spv::parse_function"]
  E --> F["Naga Arena / UniqueArena\ncrate::Module"]

  subgraph "Code Entities"
    C
    D
    E
    F
  end
```
*Sources: `[naga/src/front/spv/mod.rs:103-172]()`, `[naga/src/front/spv/function.rs:28-66]()`*

### Function and Block Handling
Functions are scanned sequentially. Instructions like `OpFunction` and `OpFunctionParameter` are mapped into function arguments and local variables (`[naga/src/front/spv/function.rs:28-113]()`). Control flow blocks (`OpLabel`) are processed via `BlockContext` structures (`[naga/src/front/spv/function.rs:120-156]()`). Entry points wrap internal functions to manage return statements cleanly (`[naga/src/front/spv/mod.rs:14-18]()`).

Row-major matrices are handled transparently: instead of native runtime support, `OpAccessChain` accesses on row-major matrices generate parallel expressions that load and transpose values dynamically (`[naga/src/front/spv/mod.rs:20-25]`).

### Image and Sampling Operations
Image queries, coordinate extraction, projection division, and sampling operations are implemented in `naga::front::spv::image` (`[naga/src/front/spv/image.rs:10-94]()`). The helper `extract_image_coordinates` separates texture coordinates from array layers and projection components (`[naga/src/front/spv/image.rs:66-178]()`).

```
| Operation Type   | SPIR-V Instruction Focus        | Naga IR Mapping                          |
|------------------|---------------------------------|------------------------------------------|
| Sampled Image    | `OpSampledImage`, `OpImage`     | `Expression::SampledImage`               |
| Texture Sample   | `OpImageSample*`                | `Expression::ImageSample`                |
| Image Fetch      | `OpImageFetch`                  | `Expression::ImageFetch`                 |
| Coordinate Ext.  | `OpAccessChain`                 | `Expression::AccessIndex` / `Compose`    |
```
*Sources: `[naga/src/front/spv/image.rs:10-182]()`*

---

## 2. GLSL Frontend Architecture

The GLSL frontend parses human-readable GLSL source text, processing preprocessor directives, maintaining symbol tables, and building high-level intermediate expressions (`HirExpr`) that lower into Naga IR statements (`[naga/src/front/glsl/context.rs:47-87]()`, `[naga/src/front/glsl/parser.rs:24-38]()`).

### Parsing, Context, and Expressions
The parser (`ParsingContext`) manages token streams, lookaheads, backtracking, and external declarations (`[naga/src/front/glsl/parser.rs:24-116]()`). Context management (`Context`) tracks expressions, local variables, function arguments, parameter metadata, typifiers, and statement emission blocks (`[naga/src/front/glsl/context.rs:47-87]()`).

```mermaid
graph TD
  A["GLSL Source / Lexer\nnaga::front::glsl::lex::Lexer"] --> B["ParsingContext\nnaga::front::glsl::ParsingContext"]
  B --> C["External Declarations\nnaga::front::glsl::ParsingContext::parse_external_declaration"]
  C --> D["Context Execution\nnaga::front::glsl::Context"]
  D --> E["Typifier & Emitter\nnaga::front::Typifier / Emitter"]
  E --> F["Naga Module IR\ncrate::Module"]

  subgraph "Code Entities"
    B
    C
    D
    E
    F
  end
```
*Sources: `[naga/src/front/glsl/context.rs:47-127]()`, `[naga/src/front/glsl/parser.rs:24-183]()`*

### Expressions and Position Tracking
During parsing and lowering, expressions are categorized by position (`ExprPos`), which differentiates left-hand side assignment targets, right-hand side values, and array access bases (`[naga/src/front/glsl/context.rs:19-45]()`). Type constructors handle scalar conversions, vector resizing, matrix construction, and struct/array composition (`[naga/src/front/glsl/functions.rs:34-187]()`).

### Built-in Injection
GLSL built-in functions (such as texture sampling variants, mathematical functions, and derivatives) are not loaded upfront to avoid startup overhead; instead, they are lazily injected via `inject_builtin` (`[naga/src/front/glsl/builtins.rs:78-101]()`). Texture variations (proj, offset, shadow, level type) are dynamically instantiated to match standard GLSL overloads (`[naga/src/front/glsl/builtins.rs:102-177]()`).

---

## 3. Fuzzing Targets

To ensure robustness against malformed or malicious shader inputs, Naga maintains dedicated fuzzing targets for its frontends under the `naga/fuzz/` directory.

| Fuzz Target File | Target Frontend / Component | Description |
|------------------|-----------------------------|-------------|
| `naga/fuzz/fuzz_targets/spv_parser.rs` | SPIR-V Parser (`naga::front::spv`) | Feeds arbitrary byte streams into `naga::front::spv::parse_u8_slice` to verify safety against panics. |
| `naga/fuzz/fuzz_targets/glsl_parser.rs` | GLSL Parser (`naga::front::glsl`) | Feeds arbitrary text streams into GLSL frontend parsing routines. |
| `naga/fuzz/fuzz_targets/wgsl_parser.rs` | WGSL Parser (`naga::front::wgsl`) | Validates WGSL text parsing resilience. |
| `naga/fuzz/fuzz_targets/ir.rs` | Naga IR Validation | Direct mutation and validation of Naga module IR structures. |

*Sources: `[naga/fuzz/build.rs:1-7]()`*

---

# Page: Shader Translation

# Shader Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [naga/src/back/glsl/features.rs](naga/src/back/glsl/features.rs)
- [naga/src/back/glsl/keywords.rs](naga/src/back/glsl/keywords.rs)
- [naga/src/back/glsl/mod.rs](naga/src/back/glsl/mod.rs)
- [naga/src/back/glsl/writer.rs](naga/src/back/glsl/writer.rs)
- [naga/src/back/hlsl/help.rs](naga/src/back/hlsl/help.rs)
- [naga/src/back/hlsl/keywords.rs](naga/src/back/hlsl/keywords.rs)
- [naga/src/back/hlsl/mod.rs](naga/src/back/hlsl/mod.rs)
- [naga/src/back/hlsl/writer.rs](naga/src/back/hlsl/writer.rs)
- [naga/src/back/mod.rs](naga/src/back/mod.rs)
- [naga/src/back/msl/keywords.rs](naga/src/back/msl/keywords.rs)
- [naga/src/back/msl/writer.rs](naga/src/back/msl/writer.rs)
- [naga/src/back/spv/block.rs](naga/src/back/spv/block.rs)
- [naga/src/back/spv/helpers.rs](naga/src/back/spv/helpers.rs)
- [naga/src/back/spv/image.rs](naga/src/back/spv/image.rs)
- [naga/src/back/spv/index.rs](naga/src/back/spv/index.rs)
- [naga/src/back/spv/instructions.rs](naga/src/back/spv/instructions.rs)
- [naga/src/back/spv/mod.rs](naga/src/back/spv/mod.rs)
- [naga/src/back/spv/subgroup.rs](naga/src/back/spv/subgroup.rs)
- [naga/src/back/spv/writer.rs](naga/src/back/spv/writer.rs)
- [naga/src/back/wgsl/writer.rs](naga/src/back/wgsl/writer.rs)
- [naga/src/front/spv/next_block.rs](naga/src/front/spv/next_block.rs)
- [naga/src/keywords/wgsl.rs](naga/src/keywords/wgsl.rs)
- [naga/src/lib.rs](naga/src/lib.rs)
- [naga/src/proc/index.rs](naga/src/proc/index.rs)
- [naga/src/proc/mod.rs](naga/src/proc/mod.rs)
- [naga/src/proc/namer.rs](naga/src/proc/namer.rs)
- [naga/src/racy_lock.rs](naga/src/racy_lock.rs)
- [naga/src/valid/expression.rs](naga/src/valid/expression.rs)
- [naga/tests/in/spv/subgroup-reduce-issue-8389.spvasm](naga/tests/in/spv/subgroup-reduce-issue-8389.spvasm)
- [naga/tests/in/spv/subgroup-reduce-issue-8389.toml](naga/tests/in/spv/subgroup-reduce-issue-8389.toml)
- [naga/tests/in/wgsl/9883-atomic_sub-negative.toml](naga/tests/in/wgsl/9883-atomic_sub-negative.toml)
- [naga/tests/in/wgsl/9883-atomic_sub-negative.wgsl](naga/tests/in/wgsl/9883-atomic_sub-negative.wgsl)
- [naga/tests/naga/main.rs](naga/tests/naga/main.rs)
- [naga/tests/naga/spirv_debug_info.rs](naga/tests/naga/spirv_debug_info.rs)
- [naga/tests/naga/spirv_roundtrip.rs](naga/tests/naga/spirv_roundtrip.rs)
- [naga/tests/out/glsl/wgsl-9883-atomic_sub-negative.main.Compute.glsl](naga/tests/out/glsl/wgsl-9883-atomic_sub-negative.main.Compute.glsl)
- [naga/tests/out/glsl/wgsl-atomicOps.cs_main.Compute.glsl](naga/tests/out/glsl/wgsl-atomicOps.cs_main.Compute.glsl)
- [naga/tests/out/hlsl/wgsl-9883-atomic_sub-negative.hlsl](naga/tests/out/hlsl/wgsl-9883-atomic_sub-negative.hlsl)
- [naga/tests/out/hlsl/wgsl-9883-atomic_sub-negative.ron](naga/tests/out/hlsl/wgsl-9883-atomic_sub-negative.ron)
- [naga/tests/out/wgsl/spv-subgroup-reduce-issue-8389.wgsl](naga/tests/out/wgsl/spv-subgroup-reduce-issue-8389.wgsl)
- [naga/tests/out/wgsl/wgsl-9883-atomic_sub-negative.wgsl](naga/tests/out/wgsl/wgsl-9883-atomic_sub-negative.wgsl)

</details>



Naga's shader translation system converts the validated intermediate representation (IR) into target-specific shader languages. Each backend implements a `Writer` pattern that consumes a `naga::Module` and `naga::valid::ModuleInfo` to generate the final code.

## Backend Writer API Pattern

All backends follow a common structural pattern for code generation. While SPIR-V produces binary words, the MSL, HLSL, GLSL, and WGSL backends produce text source code.

| Backend | Writer Type | Output Format | Key Files |
| :--- | :--- | :--- | :--- |
| **SPIR-V** | `spv::Writer` | Binary `Vec<u32>` | [naga/src/back/spv/writer.rs:68-124]() |
| **MSL** | `msl::Writer<W>` | Text `String` | [naga/src/back/msl/writer.rs:186-210]() |
| **HLSL** | `hlsl::Writer<W>` | Text `String` | [naga/src/back/hlsl/writer.rs:155-173]() |
| **GLSL** | `glsl::Writer<W>` | Text `String` | [naga/src/back/glsl/writer.rs:82-142]() |
| **WGSL** | `wgsl::Writer<W>` | Text `String` | [naga/src/back/wgsl/writer.rs:81-99]() |

### Common Translation Flow

The translation process typically involves:
1.  **Module Creation**: Frontends parse source into `naga::Module` [naga/src/lib.rs:22-22]().
2.  **Validation**: `naga::valid::Validator` produces `naga::valid::ModuleInfo` [naga/src/lib.rs:26-33]().
3.  **Naming**: `naga::proc::Namer` generates unique, valid identifiers for the target language [naga/src/proc/mod.rs:16-18]().
4.  **Translation**: The `Writer` iterates through types, constants, globals, and functions to emit code.

Title: Backend Translation Architecture

```mermaid
graph TB
    Module["naga::Module"] --> Validator["naga::valid::Validator"]
    Validator --> ModuleInfo["naga::valid::ModuleInfo"]
    
    subgraph "Backend Writer Pattern"
        Writer["Writer Struct"]
        Namer["proc::Namer"]
        Names["names: FastHashMap<NameKey, String>"]
        NamedExpr["named_expressions: NamedExpressions"]
    end
    
    Module --> Writer
    ModuleInfo --> Writer
    Namer --> Names
    Names --> Writer
    
    Writer --> SPV["spv::Writer (Binary)"]
    Writer --> MSL["msl::Writer (Text)"]
    Writer --> HLSL["hlsl::Writer (Text)"]
    Writer --> GLSL["glsl::Writer (Text)"]
    Writer --> WGSL["wgsl::Writer (Text)"]
```

Sources: [naga/src/lib.rs:22-49](), [naga/src/back/msl/writer.rs:186-210](), [naga/src/back/hlsl/writer.rs:155-173](), [naga/src/back/wgsl/writer.rs:81-99](), [naga/src/proc/mod.rs:16-18]()

## Core Translation Components

### Pipeline Constants and Overrides

Naga handles pipeline-overridable constants through the `Override` IR construct and the `process_overrides` logic. During pipeline creation, WebGPU "overrides" are evaluated or substituted.

-   **ConstantEvaluator**: Evaluates expressions at compile-time to simplify the IR before translation. It handles component-wise extraction and math arg validation via `gen_component_wise_extractor` [naga/src/proc/constant_evaluator.rs:39-165]().
-   **ExpressionKindTracker**: Tracks which expressions are used in contexts requiring specific properties (e.g., constant expressions vs. runtime expressions) [naga/src/proc/mod.rs:16-18]().

Sources: [naga/src/proc/mod.rs:16-18](), [naga/src/proc/constant_evaluator.rs:39-165](), [naga/src/back/wgsl/writer.rs:175-184]()

### SPIR-V Backend (`spv::Writer`)

The SPIR-V backend generates binary words by building logical layout sections (Capabilities, Extensions, EntryPoints, Annotations, Types, Functions) and then serializing them [naga/src/back/spv/mod.rs:146-158]().

-   **BlockContext**: Manages the state for a single SPIR-V block, including expression caching and access chain generation [naga/src/back/spv/block.rs:10-14]().
-   **Bounds Checking**: Implements `BoundsCheckResult` to inject `OpUMin` or conditional branches for buffer/array access [naga/src/back/spv/block.rs:11-13]().
-   **Coordinate Space**: Handles Y-coordinate flipping to adjust for coordinate space differences between SPIR-V and Naga IR [naga/src/back/spv/block.rs:172-185]().

Sources: [naga/src/back/spv/writer.rs:68-124](), [naga/src/back/spv/block.rs:10-40](), [naga/src/back/spv/block.rs:172-185]()

## Backend-Specific Concerns

### HLSL Matrix Layout and Interface Flattening

HLSL translation must handle significant differences in matrix majorness and entry point signatures.

-   **Matrix Layout**: HLSL defaults to column-major, but Naga IR handles explicit layouts. The writer uses specific internal prefixes like `naga_` for statements to avoid collisions [naga/src/back/hlsl/writer.rs:54-55]().
-   **Interface Flattening**: HLSL entry points require inputs and outputs to be gathered into structs or parameters with specific semantics (e.g., `LOC` for locations). The `EntryPointInterface` and `EntryPointBinding` structs manage this mapping [naga/src/back/hlsl/writer.rs:72-96]().

Title: HLSL Interface Mapping

```mermaid
graph LR
    subgraph "Naga IR Space"
        GlobalVar["ir::GlobalVariable"]
        Binding["ir::Binding::Location"]
    end

    subgraph "HLSL Code Entity Space"
        EPStruct["EntryPointBinding Struct"]
        EPSemantic["LOCATION_SEMANTIC (LOC)"]
        EPArg["arg_name: String"]
    end

    GlobalVar --> EPStruct
    Binding --> EPSemantic
    EPStruct --> EPArg
```

Sources: [naga/src/back/hlsl/writer.rs:27-32](), [naga/src/back/hlsl/writer.rs:72-96](), [naga/src/back/hlsl/writer.rs:155-173]()

### MSL Binding Models and External Textures

Metal Shading Language (MSL) requires specialized handling for resource bindings and argument buffers.

-   **Binding Model**: MSL uses a slot-based binding model. The writer maps Naga `(group, binding)` pairs to Metal buffer/texture/sampler indices via `BindingMap` [naga/src/back/msl/mod.rs:147-148]().
-   **Argument Buffer Wrappers**: To work around Metal's limitations with pointers to textures in buffer arguments, Naga wraps them in `ARGUMENT_BUFFER_WRAPPER_STRUCT` [naga/src/back/msl/writer.rs:60-64]().
-   **External Textures**: Lowered to `EXTERNAL_TEXTURE_WRAPPER_STRUCT` which bundles multiple textures and a parameter struct [naga/src/back/msl/writer.rs:65-69]().
-   **Numeric Type Conversion**: MSL uses the `NAMESPACE` (typically `metal`) for numeric types, vectors, and matrices via `put_numeric_type` [naga/src/back/msl/writer.rs:81-111]().

Sources: [naga/src/back/msl/writer.rs:60-72](), [naga/src/back/msl/writer.rs:81-111](), [naga/src/back/msl/mod.rs:147-158]()

### GLSL Versions and Features

The GLSL backend supports Desktop (Core) and ES profiles across many versions.

-   **FeaturesManager**: Tracks which GLSL features are required (e.g., `textureQueryLod`) and ensures the appropriate `#version` and `#extension` directives are emitted [naga/src/back/glsl/mod.rs:73-78]().
-   **Options**: Configures the target `Version` and `WriterFlags` such as coordinate space adjustment [naga/src/back/glsl/mod.rs:180-193]().
-   **Atomic Ops**: Maps Naga `AtomicFunction` to GLSL-specific strings like `Add`, `And`, `Min`, etc [naga/src/back/glsl/mod.rs:113-126]().

Sources: [naga/src/back/glsl/mod.rs:73-86](), [naga/src/back/glsl/mod.rs:113-126](), [naga/src/back/glsl/mod.rs:180-193]()

## Translation Summary Table

| Feature | SPIR-V | MSL | HLSL |
| :--- | :--- | :--- | :--- |
| **Atomic Ops** | `OpAtomic*` | `metal::atomic` | `Interlocked*` |
| **Matrix Access** | `OpAccessChain` | `metal::matrix` | `WrappedStructMatrixAccess` |
| **Bounds Checks** | `OpUMin` / Branch | `metal::min` | `min()` / Branch |
| **Coordinate Space** | Vulkan Y-down | Metal Y-up | DX Y-up |

Sources: [naga/src/back/spv/block.rs:172-185](), [naga/src/back/msl/writer.rs:41-52](), [naga/src/back/hlsl/writer.rs:34-48](), [naga/src/back/glsl/mod.rs:113-126]()

---

# Page: Shader Validation

# Shader Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [naga/src/back/glsl/features.rs](naga/src/back/glsl/features.rs)
- [naga/src/back/glsl/mod.rs](naga/src/back/glsl/mod.rs)
- [naga/src/back/hlsl/conv.rs](naga/src/back/hlsl/conv.rs)
- [naga/src/back/hlsl/writer.rs](naga/src/back/hlsl/writer.rs)
- [naga/src/back/msl/mod.rs](naga/src/back/msl/mod.rs)
- [naga/src/back/msl/writer.rs](naga/src/back/msl/writer.rs)
- [naga/src/back/pipeline_constants.rs](naga/src/back/pipeline_constants.rs)
- [naga/src/back/spv/block.rs](naga/src/back/spv/block.rs)
- [naga/src/back/spv/image.rs](naga/src/back/spv/image.rs)
- [naga/src/back/spv/index.rs](naga/src/back/spv/index.rs)
- [naga/src/back/spv/mod.rs](naga/src/back/spv/mod.rs)
- [naga/src/back/spv/subgroup.rs](naga/src/back/spv/subgroup.rs)
- [naga/src/back/spv/writer.rs](naga/src/back/spv/writer.rs)
- [naga/src/back/wgsl/writer.rs](naga/src/back/wgsl/writer.rs)
- [naga/src/lib.rs](naga/src/lib.rs)
- [naga/src/proc/index.rs](naga/src/proc/index.rs)
- [naga/src/proc/mod.rs](naga/src/proc/mod.rs)
- [naga/src/valid/analyzer.rs](naga/src/valid/analyzer.rs)
- [naga/src/valid/expression.rs](naga/src/valid/expression.rs)
- [naga/src/valid/function.rs](naga/src/valid/function.rs)
- [naga/src/valid/handles.rs](naga/src/valid/handles.rs)
- [naga/src/valid/interface.rs](naga/src/valid/interface.rs)
- [naga/src/valid/mod.rs](naga/src/valid/mod.rs)
- [naga/src/valid/type.rs](naga/src/valid/type.rs)

</details>



This page covers naga's built-in IR validation system and wgpu-core's pipeline-level validation layer. Naga validation checks that a shader module is semantically correct; pipeline validation (in wgpu-core) checks that shader interfaces are compatible with pipeline layouts and resource bindings at pipeline creation time.

For information about shader translation (code generation backends), see [4.3](). For the WGSL frontend that produces the IR being validated here, see [4.2](). For the naga-cli and CI-level validation tooling, see [4.5]().

---

## Validation Architecture

Shader validation in wgpu is split across two layers: Naga IR validation (`naga/src/valid/`) and wgpu-core pipeline validation (`wgpu-core/src/validation.rs`).

**Validation flow overview:**

```mermaid
flowchart TD
  S["ShaderSource"] --> F["naga::front (parse + lower)"]
  F --> IR["naga::Module"]
  IR --> V["naga::valid::Validator::validate()"]
  V --> MI["naga::valid::ModuleInfo"]
  MI --> WC["wgpu-core pipeline creation"]
  WC --> PI["Interface::new()"]
  PI --> PV["Pipeline stage + binding validation"]
  PV --> PE["StageError / BindingError"]
```
Diagram: Validation Flow Architecture
Sources: [naga/src/valid/mod.rs:1-35](), [wgpu-core/src/validation.rs:1-25]()

| Layer | Location | Validates | Triggered by |
|---|---|---|---|
| Naga IR validation | `naga/src/valid/` | Type correctness, control flow, uniformity, handle integrity | `Device::create_shader_module` |
| wgpu-core pipeline validation | `wgpu-core/src/validation.rs` | Binding layout compatibility, vertex input types, inter-stage locations | `Device::create_render_pipeline` / `create_compute_pipeline` |

Sources: [naga/src/valid/mod.rs:1-35](), [wgpu-core/src/validation.rs:1-25]()

---

## Naga Validator

### The `Validator` Struct

`Validator` is the top-level entry point for naga IR validation, defined in `naga/src/valid/mod.rs`. It is created with `ValidationFlags` and `Capabilities` bitflags, then called repeatedly with `validate()` on different modules.

Key fields of `Validator`:

| Field | Type | Purpose |
|---|---|---|
| `flags` | `ValidationFlags` | Which validation checks to run [naga/src/valid/mod.rs:60-74]() |
| `capabilities` | `Capabilities` | Which IR features are permitted [naga/src/valid/mod.rs:88-212]() |
| `subgroup_stages` | `ShaderStages` | Stages where subgroup ops are permitted [naga/src/valid/mod.rs:360-360]() |
| `subgroup_operations` | `SubgroupOperationSet` | Which subgroup operations are permitted [naga/src/valid/mod.rs:361-361]() |
| `layouter` | `Layouter` | Computes memory layout for types [naga/src/valid/mod.rs:362-362]() |

Sources: [naga/src/valid/mod.rs:349-397]()

### `ValidationFlags`

`ValidationFlags` is a bitflags type that controls which validation passes are active. The default value is `ValidationFlags::all()`.

| Flag | Meaning |
|---|---|
| `EXPRESSIONS` | Validate all expressions are correctly typed and in scope |
| `BLOCKS` | Validate statements and control-flow blocks |
| `CONTROL_FLOW_UNIFORMITY` | Enforce uniformity requirements for barriers, derivatives, etc. |
| `STRUCT_LAYOUTS` | Check host-shareable structure layouts (alignment and padding) |
| `CONSTANTS` | Validate constant expressions |
| `BINDINGS` | Validate group, binding, and location attributes |

Skipping flags is only appropriate for trusted shaders; invalid modules that bypass validation can cause panics in naga backends.

Sources: [naga/src/valid/mod.rs:41-78]()

### `Capabilities`

`Capabilities` is a 64-bit bitflags type that specifies which optional IR features the validator will accept. Backends pass their supported capabilities when creating the validator. Any module feature not covered by the active capabilities produces a validation error.

Selected capabilities:

| Capability | Bit | Meaning |
|---|---|---|
| `FLOAT64` | 1 | `f64` scalar types |
| `PRIMITIVE_INDEX` | 2 | `@builtin(primitive_index)` support |
| `TEXTURE_AND_SAMPLER_BINDING_ARRAY` | 3 | Binding arrays of textures/samplers |
| `CLIP_DISTANCES` | 7 | Support for `BuiltIn::ClipDistances` |
| `MULTIVIEW` | 10 | Support for `BuiltIn::ViewIndex` |
| `EARLY_DEPTH_TEST` | 11 | Support for `early_depth_test` |
| `RAY_QUERY` | 13 | Ray queries and acceleration structures |
| `SHADER_INT64` | 16 | 64-bit signed and unsigned integers |
| `SUBGROUP` | 17 | Subgroup operations support |

Sources: [naga/src/valid/mod.rs:80-212]()

### Validation Phases

The `Validator::validate()` method processes a `naga::Module` through ordered phases. Each phase can emit a `ValidationError`.

```mermaid
flowchart LR
  subgraph "naga::valid::Validator"
    H["validate_module_handles()"]
    T["validate_type()"]
    G["validate_global_variable()"]
    C["validate_const_expression()"]
    F["validate_function()"]
    EP["validate_entry_point()"]
  end

  H --> T --> G --> C --> F --> EP
```
Diagram: Validator Phase Flow
Sources: [naga/src/valid/mod.rs:349-397](), [naga/src/valid/handles.rs:16-35]()

| Phase | Submodule | Checks |
|---|---|---|
| Handle validation | `valid/handles.rs` | All arena handles are valid, no forward references, no cycles [naga/src/valid/handles.rs:16-35]() |
| Type validation | `valid/type.rs` | Type sizes, alignment, and recursive validity [naga/src/valid/type.rs:1-40]() |
| Global variable validation | `valid/interface.rs` | Address space legality and binding decorations [naga/src/valid/interface.rs:109-145]() |
| Const expression validation | `valid/expression.rs` | Global const expressions are evaluable [naga/src/valid/expression.rs:32-32]() |
| Function validation | `valid/function.rs` | Statement correctness, expression scope, and uniformity [naga/src/valid/function.rs:92-237]() |
| Entry point validation | `valid/interface.rs` | Built-in usage and workgroup size constraints [naga/src/valid/interface.rs:109-145]() |

Sources: [naga/src/valid/mod.rs:349-397](), [naga/src/valid/handles.rs:16-35](), [naga/src/valid/type.rs:1-40](), [naga/src/valid/interface.rs:109-145](), [naga/src/valid/expression.rs:32-32](), [naga/src/valid/function.rs:92-237]()

### `ModuleInfo`

`ModuleInfo` is the output of a successful `Validator::validate()` call, defined in `naga/src/valid/mod.rs`. It stores per-item analysis results indexed by the same handles as the module itself.

```mermaid
classDiagram
  class ModuleInfo {
    +type_flags: Vec~TypeFlags~
    +functions: Vec~FunctionInfo~
    +entry_points: Vec~FunctionInfo~
    +const_expression_types: Box~TypeResolution~
  }
  class ModuleInfoTypeIndex {
    +"Index Handle~Type~ -> TypeFlags"
  }
  class ModuleInfoFunctionIndex {
    +"Index Handle~Function~ -> FunctionInfo"
  }
  class ModuleInfoExpressionIndex {
    +"Index Handle~Expression~ -> TypeResolution"
  }
  ModuleInfo --> ModuleInfoTypeIndex
  ModuleInfo --> ModuleInfoFunctionIndex
  ModuleInfo --> ModuleInfoExpressionIndex
```
Diagram: ModuleInfo Structure and Indexing
Sources: [naga/src/valid/mod.rs:318-347]()

`ModuleInfo` is consumed by naga backends and by `process_overrides` in `naga/src/back/pipeline_constants.rs`. After override processing, the module is re-validated and a new `ModuleInfo` is produced [naga/src/back/pipeline_constants.rs:66-71]().

Sources: [naga/src/valid/mod.rs:318-347](), [naga/src/back/pipeline_constants.rs:66-104]()

---

## Module Analysis

The analyzer runs as part of validation (`naga/src/valid/analyzer.rs`), producing `FunctionInfo` for each function and entry point. It computes uniformity properties, expression types, and global variable usage.

### `FunctionInfo` and `ExpressionInfo`

`FunctionInfo` accumulates analysis results for a single function or entry point, providing per-expression `ExpressionInfo`.

| Field | Type | Meaning |
|---|---|---|
| `available_stages` | `ShaderStages` | Which shader stages may call this function |
| `uniformity` | `Uniformity` | Whether the function's result is uniform |
| `may_kill` | `bool` | Whether the function may discard an invocation |
| `global_uses` | `Vec<GlobalUse>` | How each global variable is accessed [naga/src/valid/analyzer.rs:125-140]() |

Sources: [naga/src/valid/analyzer.rs:240-320]()

### Uniformity Analysis

Uniformity tracks whether an expression's value is the same across all active invocations. Operations like `workgroupBarrier()` and implicit texture level-of-detail require uniform control flow.

```mermaid
flowchart TD
  Expr["Expression evaluated"]
  U{"is uniform?"}
  NU["non_uniform_result = Some(handle)"]
  UD["UniformityDisruptor recorded"]
  Req["UniformityRequirements checked"]
  Err["FunctionError::NonUniformControlFlow"]

  Expr --> U
  U -- "yes" --> Req
  U -- "no" --> NU --> UD --> Req
  Req -- "violated" --> Err
```
Diagram: Uniformity Analysis Flow
Sources: [naga/src/valid/analyzer.rs:23-123]()

`UniformityRequirements` flags include `WORK_GROUP_BARRIER`, `DERIVATIVE`, and `IMPLICIT_LEVEL` [naga/src/valid/analyzer.rs:23-38]().

Sources: [naga/src/valid/analyzer.rs:23-123]()

### Global Variable Usage (`GlobalUse`)

`GlobalUse` is a bitflags type recording how a global variable is accessed within a function.

| Flag | Meaning |
|---|---|
| `READ` | Variable is loaded from |
| `WRITE` | Variable is stored to |
| `QUERY` | Variable metadata is queried (e.g. texture dimensions) |
| `ATOMIC` | Atomic operations are performed on the variable |

Sources: [naga/src/valid/analyzer.rs:125-140]()

---

## Validation Error Types

### Top-Level Error Hierarchy

Naga uses a comprehensive error hierarchy to report validation failures. Errors are wrapped in `WithSpan` to provide source location context.

```mermaid
flowchart TD
  VE["ValidationError"] --> GVE["GlobalVariableError"]
  VE --> EE["ExpressionError"]
  VE --> TE["TypeError"]
  VE --> FE["FunctionError"]
  VE --> EPE["EntryPointError"]
  FE --> CE["CallError"]
  FE --> AE["AtomicError"]
  FE --> SGE["SubgroupError"]
  FE --> LVE["LocalVariableError"]
```
Diagram: ValidationError Hierarchy
Sources: [naga/src/valid/mod.rs:29-38](), [naga/src/valid/function.rs:13-91](), [naga/src/valid/expression.rs:9-11]()

### Expression Errors (`ExpressionError`)

`ExpressionError` covers semantic errors within expressions (`naga/src/valid/expression.rs`), such as type mismatches or out-of-bounds access.

| Variant | Meaning |
|---|---|
| `InvalidBaseType` | Base type not compatible with expression |
| `IndexOutOfBounds` | Accessing index outside of bounds [naga/src/valid/expression.rs:21-21]() |
| `InvalidBinaryOperandTypes` | Operation incompatible with operand types [naga/src/valid/expression.rs:52-58]() |
| `ExpectedImageType` | Expression expected to be an image [naga/src/valid/expression.rs:78-79]() |
| `ComparisonSamplingMismatch` | Image class and sampler comparison mode mismatch [naga/src/valid/expression.rs:106-111]() |

Sources: [naga/src/valid/expression.rs:9-150]()

### Function Errors (`FunctionError`)

`FunctionError` covers semantic errors within a function body (`naga/src/valid/function.rs`).

| Variant | Meaning |
|---|---|
| `Expression { handle, source }` | An expression failed validation |
| `LocalVariable { handle, name, source }` | Local variable validation failed |
| `InvalidArgumentType` | Argument type cannot be passed into functions |
| `InvalidReturnType` | Return expression doesn't match declared return type [naga/src/valid/function.rs:123-126]() |
| `InvalidStorePointer` | Pointer doesn't relate to a valid store destination [naga/src/valid/function.rs:141-141]() |

Sources: [naga/src/valid/function.rs:92-237]()

### Interface and Entry Point Errors

- **`GlobalVariableError`** (`naga/src/valid/interface.rs`): Reports issues with global variable usage, incompatible types, or incorrect struct alignments.
- **`EntryPointError`** (`naga/src/valid/interface.rs`): Reports naming conflicts, out-of-range workgroup sizes, or invalid global usage at specific pipeline stages.

Sources: [naga/src/valid/interface.rs:35-145]()

---

## Integration and Pipeline Overrides

During pipeline creation, wgpu processes overridable constants via `process_overrides` (`naga/src/back/pipeline_constants.rs`), which evaluates `Override` expressions and replaces them with `Constant` expressions.

1. **Override Matching**: Matches provided pipeline constants against module overrides by name or ID [naga/src/back/pipeline_constants.rs:77-86]().
2. **Compaction**: Removes unreachable items from the module [naga/src/back/pipeline_constants.rs:116-116]().
3. **Constant Evaluation**: Uses `ConstantEvaluator` to compute final values [naga/src/back/pipeline_constants.rs:16-16]().
4. **Re-validation**: The simplified module is re-validated to ensure no new errors were introduced [naga/src/back/pipeline_constants.rs:120-120]().

Sources: [naga/src/back/pipeline_constants.rs:1-270](), [naga/src/valid/mod.rs:318-347]()

---

# Page: Shader Tools

# Shader Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [benches/Cargo.toml](benches/Cargo.toml)
- [benches/README.md](benches/README.md)
- [benches/benches/wgpu-benchmark/bind_groups.rs](benches/benches/wgpu-benchmark/bind_groups.rs)
- [benches/benches/wgpu-benchmark/renderpass.rs](benches/benches/wgpu-benchmark/renderpass.rs)
- [benches/benches/wgpu-benchmark/resource_creation.rs](benches/benches/wgpu-benchmark/resource_creation.rs)
- [benches/benches/wgpu-benchmark/shader.rs](benches/benches/wgpu-benchmark/shader.rs)
- [benches/src/context.rs](benches/src/context.rs)
- [naga-cli/src/bin/naga.rs](naga-cli/src/bin/naga.rs)
- [naga/tests/in/wgsl/abstract-types-return.wgsl](naga/tests/in/wgsl/abstract-types-return.wgsl)
- [naga/tests/in/wgsl/const_assert.wgsl](naga/tests/in/wgsl/const_assert.wgsl)
- [naga/tests/in/wgsl/operators.wgsl](naga/tests/in/wgsl/operators.wgsl)
- [naga/tests/naga/snapshots.rs](naga/tests/naga/snapshots.rs)
- [naga/tests/out/glsl/wgsl-operators.main.Compute.glsl](naga/tests/out/glsl/wgsl-operators.main.Compute.glsl)
- [naga/tests/out/hlsl/wgsl-operators.hlsl](naga/tests/out/hlsl/wgsl-operators.hlsl)
- [naga/tests/out/ir/wgsl-const_assert.compact.ron](naga/tests/out/ir/wgsl-const_assert.compact.ron)
- [naga/tests/out/ir/wgsl-const_assert.ron](naga/tests/out/ir/wgsl-const_assert.ron)
- [naga/tests/out/msl/wgsl-operators.metal](naga/tests/out/msl/wgsl-operators.metal)
- [naga/tests/out/spv/wgsl-operators.spvasm](naga/tests/out/spv/wgsl-operators.spvasm)
- [naga/tests/out/wgsl/wgsl-operators.wgsl](naga/tests/out/wgsl/wgsl-operators.wgsl)
- [naga/xtask/Cargo.toml](naga/xtask/Cargo.toml)
- [naga/xtask/src/cli.rs](naga/xtask/src/cli.rs)
- [naga/xtask/src/fs.rs](naga/xtask/src/fs.rs)
- [naga/xtask/src/glob.rs](naga/xtask/src/glob.rs)
- [naga/xtask/src/jobserver.rs](naga/xtask/src/jobserver.rs)
- [naga/xtask/src/main.rs](naga/xtask/src/main.rs)
- [naga/xtask/src/validate.rs](naga/xtask/src/validate.rs)
- [xtask/Cargo.toml](xtask/Cargo.toml)

</details>



This page covers the two developer-facing tools that sit around the `naga` shader compiler: the `naga-cli` command-line binary for ad-hoc shader translation and validation, and the `naga-xtask` CI automation tool that validates naga's snapshot outputs using real platform compilers and validators.

For documentation on the naga compiler internals themselves — the IR, frontends, backends, and validation passes — see pages [4.1](4.1), [4.2](4.2), [4.3](4.3), and [4.4](4.4). For the CI workflows that invoke `naga-xtask`, see [6.1](6.1).

---

## naga-cli

`naga-cli` is the `naga` binary defined in [naga-cli/src/bin/naga.rs](). It translates shaders between formats and runs naga's validation on them. Its primary uses are:

- Manually testing shader translation (e.g. WGSL → MSL, SPIR-V → WGSL)
- Inspecting naga's IR by dumping it as a Graphviz `.dot` file
- Validating shader source without running it on a GPU

### Supported Input and Output Formats

| Input flag / extension | Format |
|---|---|
| `--input-kind glsl` | GLSL source |
| `--input-kind wgsl` | WGSL source |
| `--input-kind spv` | SPIR-V binary |
| `--input-kind bin` | naga binary IR |
| _(auto-detected from file extension)_ | — |

| Output file extension | Format |
|---|---|
| `.msl` | Metal Shading Language |
| `.hlsl` | HLSL |
| `.glsl` | GLSL |
| `.spv` | SPIR-V binary |
| `.spvasm` | SPIR-V assembly (text) |
| `.wgsl` | WGSL |
| `.dot` | Graphviz control-flow graph |

### Command-Line Arguments

All arguments are defined on the `Args` struct in [naga-cli/src/bin/naga.rs:7-163]().

| Argument | Type | Purpose |
|---|---|---|
| `--validate` | `u8` bitmask | `ValidationFlags` bitmask; `0` disables validation [naga-cli/src/bin/naga.rs:8-10]() |
| `--entry-point` | `String` | Selects one entry point for output; required for GLSL/HLSL [naga-cli/src/bin/naga.rs:43-53]() |
| `--profile` | `GlslProfileArg` | GLSL output profile, e.g. `es`, `core`, `es330` [naga-cli/src/bin/naga.rs:55-57]() |
| `--shader-model` | `ShaderModelArg` | HLSL shader model: `50`, `51`, `60` [naga-cli/src/bin/naga.rs:59-63]() |
| `--spirv-version` | `SpirvVersionArg` | SPIR-V version for output, e.g. `1.0`, `1.4` [naga-cli/src/bin/naga.rs:65-69]() |
| `--metal-version` | `MslVersionArg` | MSL language version for output [naga-cli/src/bin/naga.rs:81-83]() |
| `--shader-stage` | `ShaderStage` | `frag`, `vert`, `compute`; may be inferred from extension [naga-cli/src/bin/naga.rs:71-75]() |
| `--index-bounds-check-policy` | `BoundsCheckPolicyArg` | `Restrict`, `ReadZeroSkipWrite`, or `Unchecked` [naga-cli/src/bin/naga.rs:12-21]() |
| `--buffer-bounds-check-policy` | `BoundsCheckPolicyArg` | Bounds check policy for globals in `storage` or `uniform` storage classes [naga-cli/src/bin/naga.rs:23-30]() |
| `--image-load-bounds-check-policy` | `BoundsCheckPolicyArg` | Bounds check policy for texture loads [naga-cli/src/bin/naga.rs:32-36]() |
| `--compact` | switch | Compact the module IR before output; also filters to one entry point [naga-cli/src/bin/naga.rs:102-110]() |
| `--capabilities` | `CapabilitiesArg` | Numeric bitflags or comma-separated names (e.g. `shader_float16`) [naga-cli/src/bin/naga.rs:148-154]() |
| `--bulk-validate` | switch | All filenames are inputs to read and validate [naga-cli/src/bin/naga.rs:119-121]() |
| `--task-limits` | `TaskDispatchLimitsArg` | Limits on the task shader dispatch size (e.g., `x,y`) [naga-cli/src/bin/naga.rs:156-158]() |
| `--validate-mesh-output` | `bool` | Whether or not the mesh shader output should be validated (default: `true`) [naga-cli/src/bin/naga.rs:160-162]() |

### Processing Pipeline

Diagram: "naga-cli Processing Pipeline and Code Entities"
```mermaid
flowchart LR
    Input["InputFile[\"naga-cli/src/bin/naga.rs\"]"]
    Frontend["FrontendParser[\"naga::front::*\"]"]
    Module["naga::Module[\"naga::Module\"]"]
    Validator["naga::valid::Validator[\"naga::valid::Validator\"]"]
    ModuleInfo["valid::ModuleInfo[\"naga::valid::ModuleInfo\"]"]
    Compact["compact[\"naga::compact::compact\"]"]
    Backend["BackendWriter[\"naga::back::*\"]"]
    Output["OutputFile[\"naga-cli/src/bin/naga.rs\"]"]

    Input --> Frontend
    Frontend --> Module
    Module --> Validator
    Validator --> ModuleInfo
    ModuleInfo --> Compact
    Compact --> Backend
    Module --> Backend
    Backend --> Output
```
Sources: [naga-cli/src/bin/naga.rs:5-163]()

The tool reads a single input and can produce multiple output files simultaneously by listing them all on the command line. Each output file's extension determines which backend to invoke.

---

## naga-xtask

`naga-xtask` is a Cargo xtask (defined in `naga/xtask/`) that drives CI validation of naga's snapshot outputs using external platform toolchains. It is separate from `wgpu-xtask` (the workspace-level xtask in `xtask/`).

Its main role is: for each format in naga's snapshot test suite, take the generated output and pass it through an external compiler or validator to verify it is actually accepted by the real toolchain.

### Snapshot Test Structure

The snapshot files that `naga-xtask` validates are generated by naga's test suite and stored in:

```
naga/tests/out/
  spv/         # SPIR-V assembly (.spvasm)
  msl/         # Metal Shading Language (.metal)
  glsl/        # GLSL (.glsl)
  hlsl/        # HLSL (.hlsl)
  wgsl/        # WGSL (.wgsl)
```

Source: [naga/tests/naga/snapshots.rs:4-5](), [naga/xtask/src/validate.rs:70-145]()

When naga's test suite runs, it renders each test shader to all supported output formats and stores the result [naga/tests/naga/snapshots.rs:103-193](). `naga-xtask validate` then feeds those outputs to external validators.

### Validation Subcommands

The `validate` function in [naga/xtask/src/validate.rs:18-67]() dispatches to format-specific validators via `collect_validation_jobs` at [naga/xtask/src/validate.rs:69-173]().

| Subcommand | External tool(s) | Files validated |
|---|---|---|
| `validate spv` | `spirv-as`, `spirv-val` | `tests/out/spv/*.spvasm` [naga/xtask/src/validate.rs:72-82]() |
| `validate msl` | `xcrun metal` | `tests/out/msl/*.metal` [naga/xtask/src/validate.rs:83-89]() |
| `validate glsl` | `glslangValidator` | `tests/out/glsl/*.glsl` [naga/xtask/src/validate.rs:90-102]() |
| `validate hlsl` | `dxc` or `fxc` | `tests/out/hlsl/*.hlsl` [naga/xtask/src/validate.rs:122-145]() |
| `validate wgsl` | (internal naga validation) | `tests/out/wgsl/*.wgsl` [naga/xtask/src/validate.rs:110-121]() |
| `validate dot` | `dot` | `tests/out/dot/*.dot` [naga/xtask/src/validate.rs:103-109]() |

### Job Execution Model

Diagram: "naga-xtask Job Execution Model"
```mermaid
flowchart TD
    CMD["ValidateSubcommand[\"naga/xtask/src/cli.rs\"]"]
    Collect["collect_validation_jobs[\"naga/xtask/src/validate.rs\"]"]
    Jobs["VecJob[\"naga/xtask/src/validate.rs\"]"]
    ProgressBar["indicatif::ProgressBar[\"naga/xtask/src/validate.rs\"]"]
    MPSCChannel["std::sync::mpsc::channel[\"naga/xtask/src/validate.rs\"]"]
    JobThreads["start_job_thread[\"naga/xtask/src/jobserver.rs\"]"]
    Results["VecResult[\"naga/xtask/src/validate.rs\"]"]
    Output["LogOrError[\"naga/xtask/src/validate.rs\"]"]

    CMD --> Collect
    Collect --> Jobs
    Jobs --> ProgressBar
    Jobs --> MPSCChannel
    MPSCChannel --> JobThreads
    JobThreads -->|"tx_results.send(result)"| MPSCChannel
    MPSCChannel --> Results
    Results --> Output
```
Sources: [naga/xtask/src/validate.rs:18-67](), [naga/xtask/src/jobserver.rs]()

Jobs run in parallel via a jobserver-controlled thread pool [naga/xtask/src/validate.rs:25-42](). Each job catches panics via `std::panic::catch_unwind`. Failed validations are logged via `log::error!` but do not abort other jobs [naga/xtask/src/validate.rs:45-53](). Concurrency is managed by a `jobserver::Client` initialized in [naga/xtask/src/jobserver.rs:9-21]().

### SPIR-V Validation Detail

For SPIR-V, two tools are chained in `validate_spirv`:

1. **`spirv-as`** assembles the `.spvasm` text file into a binary SPIR-V blob.
2. **`spirv-val`** validates the binary blob against the SPIR-V specification.

Source: [naga/xtask/src/validate.rs:199-201]()

### HLSL Validation Detail

HLSL validation is configurable via `ValidateHlslCommand`, which accepts either `Dxc` or `Fxc` [naga/xtask/src/cli.rs:138-141]().
- `validate_hlsl_with_dxc` invokes the modern `dxc` compiler.
- `validate_hlsl_with_fxc` invokes the legacy `fxc` compiler.
These are restricted to Windows targets in the `All` command [naga/xtask/src/validate.rs:154-162]().

### Relationship to naga-cli

`naga-xtask` does **not** use `naga-cli` internally. It reads the snapshot files that naga's Rust test suite has already generated and passes them directly to external platform tools.

Diagram: "Code Entity Map for Shader Tools"
```mermaid
flowchart LR
    subgraph "naga-cli"
        NagaBin["naga-cli/src/bin/naga.rs"]
        ArgsStruct["ArgsStruct[\"naga-cli/src/bin/naga.rs\"]"]
        InputKind["InputKind[\"naga-cli/src/bin/naga.rs\"]"]
        BoundsCheckPolicyArg["BoundsCheckPolicyArg[\"naga-cli/src/bin/naga.rs\"]"]
        TaskDispatchLimitsArg["TaskDispatchLimitsArg[\"naga-cli/src/bin/naga.rs\"]"]
    end

    subgraph "naga-xtask"
        XtaskMain["naga/xtask/src/main.rs"]
        ValidateFn["validate[\"naga/xtask/src/validate.rs\"]"]
        CollectJobs["collect_validation_jobs[\"naga/xtask/src/validate.rs\"]"]
        ValidateSubcommand["ValidateSubcommand[\"naga/xtask/src/cli.rs\"]"]
        ValidateHlslCommand["ValidateHlslCommand[\"naga/xtask/src/cli.rs\"]"]
        ValidateSpirv["validate_spirv[\"naga/xtask/src/validate.rs\"]"]
        JobServer["jobserver::init[\"naga/xtask/src/jobserver.rs\"]"]
    end

    subgraph "External Tools"
        SpirvAs["spirv-as"]
        SpirvVal["spirv-val"]
        Xcrun["xcrun_metal"]
        GlslangValidator["glslangValidator"]
        Dxc["dxc"]
        Fxc["fxc"]
        Dot["dot"]
    end

    subgraph "Snapshot Files"
        SpvDir["tests/out/spv/*.spvasm"]
        MslDir["tests/out/msl/*.metal"]
        GlslDir["tests/out/glsl/*.glsl"]
        HlslDir["tests/out/hlsl/*.hlsl"]
        WgslDir["tests/out/wgsl/*.wgsl"]
        DotDir["tests/out/dot/*.dot"]
    end

    NagaBin --> ArgsStruct
    ArgsStruct --> InputKind
    ArgsStruct --> BoundsCheckPolicyArg
    ArgsStruct --> TaskDispatchLimitsArg

    XtaskMain --> ValidateFn
    ValidateFn --> CollectJobs
    CollectJobs --> ValidateSubcommand
    ValidateSubcommand --> ValidateSpirv
    ValidateFn --> JobServer
    ValidateHlslCommand --> Dxc
    ValidateHlslCommand --> Fxc
    ValidateSpirv --> SpirvAs
    ValidateSpirv --> SpirvVal
    CollectJobs -->|"xcrun"| Xcrun
    CollectJobs -->|"glslangValidator"| GlslangValidator
    CollectJobs -->|"dxc/fxc"| Dxc
    CollectJobs -->|"dxc/fxc"| Fxc
    CollectJobs -->|"dot"| Dot
    SpvDir --> ValidateSpirv
    MslDir --> Xcrun
    GlslDir --> GlslangValidator
    HlslDir --> Dxc
    HlslDir --> Fxc
    WgslDir --> CollectJobs
    DotDir --> Dot
```
Sources: [naga-cli/src/bin/naga.rs:7-163](), [naga/xtask/src/validate.rs:18-173](), [naga/xtask/src/main.rs:21-66](), [naga/xtask/src/jobserver.rs:9-21](), [naga/xtask/src/cli.rs:76-84]()

---

## Running the Tools

### naga-cli

Build and invoke directly via Cargo:

```bash
# Translate WGSL to SPIR-V
cargo run -p naga-cli -- input.wgsl output.spv

# Validate a SPIR-V binary and output WGSL
cargo run -p naga-cli -- input.spv output.wgsl --validate 1

# Translate GLSL to MSL for a specific entry point
cargo run -p naga-cli -- input.glsl --shader-stage frag output.msl --entry-point main
```
Sources: [naga-cli/src/bin/naga.rs:1-1079]()

### naga-xtask

The xtask subcommands are invoked via cargo from the workspace root or naga directory. The root `.cargo/config.toml` defines an alias for the workspace-level xtask [xtask/Cargo.toml](), but `naga-xtask` is typically invoked from within the `naga/` subdirectory or via its own package name:

```bash
# Run all platform validations
cargo run -p naga-xtask -- validate all

# Run specific backend validation
cargo run -p naga-xtask -- validate spv
cargo run -p naga-xtask -- validate msl
cargo run -p naga-xtask -- validate glsl
cargo run -p naga-xtask -- validate hlsl dxc
cargo run -p naga-xtask -- validate wgsl
cargo run -p naga-xtask -- validate dot
```
Sources: [.cargo/config.toml:1-2](), [naga/xtask/src/main.rs:41-66](), [naga/xtask/Cargo.toml:1-5]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cts_runner/fail.lst](cts_runner/fail.lst)
- [cts_runner/skip.lst](cts_runner/skip.lst)
- [cts_runner/test.lst](cts_runner/test.lst)
- [deno_webgpu/device.rs](deno_webgpu/device.rs)
- [player/src/lib.rs](player/src/lib.rs)
- [wgpu-core-remote/src/global/device.rs](wgpu-core-remote/src/global/device.rs)
- [wgpu-core/src/device/trace.rs](wgpu-core/src/device/trace.rs)
- [wgpu-core/src/device/trace/record.rs](wgpu-core/src/device/trace/record.rs)
- [wgpu-core/src/track/buffer.rs](wgpu-core/src/track/buffer.rs)
- [wgpu-core/src/track/metadata.rs](wgpu-core/src/track/metadata.rs)
- [wgpu-core/src/track/mod.rs](wgpu-core/src/track/mod.rs)
- [wgpu-core/src/track/stateless.rs](wgpu-core/src/track/stateless.rs)
- [wgpu-core/src/track/texture.rs](wgpu-core/src/track/texture.rs)
- [wgpu/src/backend/wgpu_core.rs](wgpu/src/backend/wgpu_core.rs)

</details>



This page provides an overview of specialized subsystems within `wgpu-core` that handle complex internal operations. These systems are typically relevant for contributors working on wgpu internals, debugging GPU issues, or integrating wgpu into larger systems.

For basic usage of wgpu's public API, see [Core API](#2). For information about the hardware abstraction layer, see [Hardware Abstraction Layer](#3).

## Scope and Organization

The advanced topics covered here include:

- **Resource Tracking** ([Resource Tracking](#5.1)): The system that tracks resource state, generates synchronization barriers, and ensures memory safety.
- **Trace Playback** ([Trace Playback](#5.2)): Recording and replaying GPU command sequences for debugging.
- **WebGPU Integration** ([WebGPU Integration](#5.3)): Integration via `deno_webgpu` and the remote FFI layer (`wgpu-core-remote`).
- **Performance and Diagnostics** ([Performance and Diagnostics](#5.4)): Tools like `wgpu-info`, internal counters, and diagnostic interfaces.
- **WebGPU Conformance Testing** ([WebGPU Conformance Testing](#5.5)): Running the official WebGPU Conformance Test Suite (CTS).

These subsystems operate primarily within `wgpu-core` and are abstracted away from typical API users, but understanding them is essential for debugging, performance optimization, and contributing to wgpu.

Sources: [wgpu-core/src/track/mod.rs:1-96]()

## System Overview

**Diagram: Advanced subsystems and their position within wgpu's architecture**

```mermaid
graph TB
    subgraph "Public API (wgpu crate)"
        id1["Application Code"] --> id2["wgpu::Device / wgpu::Queue"]
    end

    subgraph "wgpu-core Advanced Systems"
        id3["Tracker / DeviceTracker"]
        id4["trace::Action"]
        id5["ResourceUsageCompatibilityError"]
    end

    subgraph "External Integration"
        id6["deno_webgpu"]
        id7["player::Player"]
    end

    subgraph "Testing"
        id8["cts_runner"]
        id9["test.lst / fail.lst"]
    end

    id2 --> id3
    id2 --> id4
    id6 --> id10["wgpu_core_remote::global::Global"]
    id4 -. "replay" .-> id7
    id8 --> id6
```

Sources: [wgpu-core/src/track/mod.rs:1-96](), [player/src/lib.rs:93-99](), [deno_webgpu/device.rs:47-64](), [cts_runner/test.lst:1-16]()

## Advanced Subsystems

### Resource Tracking

The resource tracking system in `wgpu-core/src/track/` maintains state for all GPU resources and generates synchronization barriers. Each resource receives a `TrackerIndex` (a compact `u32`) allocated from a per-type `TrackerIndexAllocator` ([wgpu-core/src/track/mod.rs:136-159]()). Tracking is optimized for cache efficiency using flat vectors and bit vectors in `ResourceMetadata` to represent resource occupancy ([wgpu-core/src/track/mod.rs:57-70](), [wgpu-core/src/track/metadata.rs:1-22]()).

| Category | Buffer type | Texture type | Stateless type |
|----------|------------|--------------|----------------|
| BindGroup | `BufferBindGroupState` | `TextureViewBindGroupState` | `StatelessTracker<T>` |
| UsageScope | `BufferUsageScope` | `TextureUsageScope` | — |
| Full Tracker | `BufferTracker` | `TextureTracker` | `StatelessTracker<T>` |
| Device-level | `DeviceBufferTracker` | `DeviceTextureTracker` | — |

Key implementation details:
- **Buffers**: Tracked as a single state for the whole resource using `BufferUses` ([wgpu-core/src/track/buffer.rs:3-5]()).
- **Textures**: More complex due to `ComplexTextureState` where individual subresources (mips/layers) can have different states ([wgpu-core/src/track/texture.rs:88-93]()).
- **Stateless**: The `StatelessTracker` simply holds strong `Arc<T>` references to keep resources alive ([wgpu-core/src/track/stateless.rs:4-10]()).

For details, see [Resource Tracking](#5.1).

Sources: [wgpu-core/src/track/mod.rs:1-96](), [wgpu-core/src/track/buffer.rs:1-43](), [wgpu-core/src/track/texture.rs:1-93](), [wgpu-core/src/track/stateless.rs:1-27]()

### Trace Playback

The trace system records API calls (enabled by the `trace` feature flag) for deterministic replay. The `trace::Action` enum represents recordable operations ([wgpu-core/src/device/trace.rs:118-209]()). The `player` crate provides the infrastructure to execute these recorded actions against a live device.

| Component | Location | Purpose |
|-----------|----------|---------|
| `trace::Action` | [wgpu-core/src/device/trace.rs:118]() | Serialized API calls (recorded in RON format) |
| `Player` | [player/src/lib.rs:28]() | Replays traces against a live wgpu device and queue |
| `DataLoader` | [player/src/lib.rs:105]() | Loads external resources (buffers, shaders) from disk during replay |

The `Player::process` method executes the corresponding `wgpu-core` operation for each action ([player/src/lib.rs:100-106]()).

For details, see [Trace Playback](#5.2).

Sources: [player/src/lib.rs:28-106](), [wgpu-core/src/device/trace.rs:118-209]()

### WebGPU Integration

The `deno_webgpu` crate bridges the JavaScript WebGPU API to `wgpu-core`, while `wgpu-core-remote` provides a Global/Hub FFI remoting layer used by host runtimes like Firefox.

- **`deno_webgpu`**: Maps WebIDL-compliant JS calls to Rust implementations of `GPUDevice`, `GPUBuffer`, and related objects ([deno_webgpu/device.rs:47-64]()).
- **`wgpu-core-remote`**: Exposes registries, hub structures, and error-propagation mechanisms such as `create_buffer_error` to mirror browser spec requirements ([wgpu-core-remote/src/global/device.rs:35-118]()).

For details, see [WebGPU Integration](#5.3).

Sources: [deno_webgpu/device.rs:47-64](), [wgpu-core-remote/src/global/device.rs:35-118]()

### Performance and Diagnostics

wgpu provides several mechanisms for diagnostics:
- **wgpu-info**: Reports adapter features, limits, and format capabilities.
- **Error Scopes**: Handled via `wgpu_core::error::EmptyErrorScopeStack` and device error pipelines.
- **Tracing & Debug Markers**: Command encoding supports push/pop debug groups and markers for external debugging integration.

For details, see [Performance and Diagnostics](#5.4).

Sources: [wgpu-core-remote/src/global/device.rs:11-22]()

### WebGPU Conformance Testing

The `cts_runner` crate executes the WebGPU Conformance Test Suite (CTS).
- **Test Lists**: Uses `test.lst`, `fail.lst`, and `skip.lst` to define expected test behavior, failures, and exclusions across backends ([cts_runner/test.lst:1-16](), [cts_runner/fail.lst:1-15]()).
- **Runtime Integration**: Bootstraps the WebGPU environment using `deno_webgpu` extensions inside a test runner framework.

For details, see [WebGPU Conformance Testing](#5.5).

Sources: [cts_runner/test.lst:1-16](), [cts_runner/fail.lst:1-15]()

## Implementation Architecture

**Diagram: Mapping Subsystems to Code Entities**

```mermaid
graph TB
    subgraph "wgpu-core Tracking"
        id1["TrackerIndexAllocator"]
        id2["BufferUsageScope"]
        id3["TextureUsageScope"]
        id4["ComplexTextureState"]
    end

    subgraph "Tracing & Replay"
        id5["trace::Action"]
        id6["Player::process"]
    end

    subgraph "WebGPU Integration"
        id8["Global::device_create_buffer"]
        id9["GPUDevice"]
    end

    id1 --- wgpu_core_src_track_mod_rs_158_161["wgpu-core/src/track/mod.rs:158-161"]
    id2 --- wgpu_core_src_track_buffer_rs_72_77["wgpu-core/src/track/buffer.rs:72-77"]
    id3 --- wgpu_core_src_track_texture_rs_90_93["wgpu-core/src/track/texture.rs:90-93"]
    id4 --- wgpu_core_src_track_texture_rs_90_93["wgpu-core/src/track/texture.rs:90-93"]
    
    id5 --- wgpu_core_src_device_trace_rs_118_209["wgpu-core/src/device/trace.rs:118-209"]
    id6 --- player_src_lib_rs_100_106["player/src/lib.rs:100-106"]
    
    id8 --- wgpu_core_remote_src_global_device_rs_60_76["wgpu-core-remote/src/global/device.rs:60-76"]
    id9 --- deno_webgpu_device_rs_47_64["deno_webgpu/device.rs:47-64"]
```

Sources: [wgpu-core/src/track/mod.rs:158-161](), [wgpu-core/src/track/buffer.rs:72-77](), [wgpu-core/src/track/texture.rs:90-93](), [wgpu-core/src/device/trace.rs:118-209](), [player/src/lib.rs:100-106](), [wgpu-core-remote/src/global/device.rs:60-76](), [deno_webgpu/device.rs:47-64]()

---

# Page: Resource Tracking

# Resource Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wgpu-core/src/command/memory_init.rs](wgpu-core/src/command/memory_init.rs)
- [wgpu-core/src/init_tracker/mod.rs](wgpu-core/src/init_tracker/mod.rs)
- [wgpu-core/src/lock/mod.rs](wgpu-core/src/lock/mod.rs)
- [wgpu-core/src/lock/observing.rs](wgpu-core/src/lock/observing.rs)
- [wgpu-core/src/lock/rank.rs](wgpu-core/src/lock/rank.rs)
- [wgpu-core/src/lock/ranked.rs](wgpu-core/src/lock/ranked.rs)
- [wgpu-core/src/lock/vanilla.rs](wgpu-core/src/lock/vanilla.rs)
- [wgpu-core/src/snatch.rs](wgpu-core/src/snatch.rs)
- [wgpu-core/src/track/buffer.rs](wgpu-core/src/track/buffer.rs)
- [wgpu-core/src/track/metadata.rs](wgpu-core/src/track/metadata.rs)
- [wgpu-core/src/track/mod.rs](wgpu-core/src/track/mod.rs)
- [wgpu-core/src/track/stateless.rs](wgpu-core/src/track/stateless.rs)
- [wgpu-core/src/track/texture.rs](wgpu-core/src/track/texture.rs)

</details>



## Purpose and Scope

This page documents `wgpu-core`'s internal resource tracking system, implemented in `wgpu-core/src/track/`. The system serves two primary roles:

1.  **State Tracking**: Recording the current GPU usage state (e.g., `COPY_SRC`, `RENDER_TARGET`, `STORAGE`) of every buffer and texture subresource. This allows the automatic generation of pipeline barriers and layout transitions when commands require a change in state [wgpu-core/src/track/mod.rs:1-32]().
2.  **Lifetime Management**: Maintaining strong `Arc` references to GPU resources via trackers to ensure they remain alive until all in-flight GPU work referencing them has completed [wgpu-core/src/track/mod.rs:3-6]().

The tracking system is designed for high performance, utilizing Cache-Efficient Data Structures (SOA style) and dense index allocation to minimize memory overhead and maximize cache hits [wgpu-core/src/track/mod.rs:9-17]().

Sources: [wgpu-core/src/track/mod.rs:1-32]()

---

## TrackerIndex and Index Allocation

In `wgpu`, every tracked resource is assigned a `TrackerIndex`. This is a unique, compact integer used to index into the flat vectors of the tracking system [wgpu-core/src/track/mod.rs:19-22]().

Indices are managed by a `TrackerIndexAllocator`. To keep data structures dense, indices are recycled: when a resource is created, an index is allocated; when the resource is dropped, the index is returned to a pool for reuse [wgpu-core/src/track/mod.rs:156-183]().

### Resource Identification and Storage
Resources that participate in tracking implement the `Trackable` trait, which provides access to their `TrackerIndex` [wgpu-core/src/track/buffer.rs:17-17](). The tracking system uses a bit vector (`BitVec`) to represent resource residency within a specific tracker, allowing the system to skip blocks of 32-64 unused resources with a single comparison [wgpu-core/src/track/mod.rs:58-65]().

**Diagram: TrackerIndex Allocation and Resource Mapping**

```mermaid
graph TD
    subgraph ResourceCreation ["wgpu-core/src/track/mod.rs"]
        TIA["TrackerIndexAllocator"]
        Alloc["alloc()"]
        Free["free(index)"]
    end

    subgraph ResourceEntity ["Resource Entity"]
        Buf["Buffer"]
        Tex["Texture"]
        TI["TrackerIndex"]
    end

    subgraph TrackerStorage ["wgpu-core/src/track/metadata.rs"]
        RM["ResourceMetadata<T>"]
        Owned["owned: BitVec<usize>"]
        ResVec["resources: Vec<Option<Arc<T>>>"]
    end

    TIA -->|"provides"| TI
    TI -->|"embedded in"| Buf
    TI -->|"embedded in"| Tex
    TI -->|"used as index in"| RM
    RM -->|"manages"| Owned
    RM -->|"holds"| ResVec
```
Sources: [wgpu-core/src/track/mod.rs:134-183](), [wgpu-core/src/track/metadata.rs:8-22](), [wgpu-core/src/track/buffer.rs:17-17]()

---

## Tracker Categories

Trackers are split into three use cases based on their scope and functional requirements [wgpu-core/src/track/mod.rs:37-38]().

| Category | Type | Purpose | Implementation |
| :--- | :--- | :--- | :--- |
| **Bind Group** | `BindGroupState` | A static list of resources and their usages defined by a `BindGroup`. | `BufferBindGroupState`, `TextureViewBindGroupState` |
| **Usage Scope** | `UsageScope` | Represents a single synchronization scope (e.g., a Pass). Validates and merges usages. | `BufferUsageScope`, `TextureUsageScope` |
| **Full Tracker** | `Tracker` | Tracks "before" and "after" states. Used on Command Buffers and the Device. | `BufferTracker`, `TextureTracker` |

### Stateless Tracking: StatelessTracker
The `StatelessTracker<T>` is used for resources that do not have mutable GPU state (like Samplers or BindGroups themselves) but still need their lifetimes managed while a command buffer is in flight [wgpu-core/src/track/stateless.rs:4-10]().

Sources: [wgpu-core/src/track/mod.rs:35-55](), [wgpu-core/src/track/stateless.rs:1-10]()

---

## Stateful Tracking: Buffers and Textures

### BufferTracker
Buffers are treated as a single unit. Their state is represented by `BufferUses` bitflags [wgpu-core/src/track/buffer.rs:1-5](). 
- **Merging**: When a new usage is added to a `BufferUsageScope`, it is checked for compatibility (e.g., you cannot have a Read usage and an Exclusive Write usage simultaneously) [wgpu-core/src/track/buffer.rs:131-153]().

### TextureTracker
Textures are significantly more complex because they support subresource tracking. A texture can be in a **Simple** state (entire texture is one usage) or a **Complex** state (different mip levels or array layers have different usages) [wgpu-core/src/track/texture.rs:3-10]().
- **Complex State**: Stored in `ComplexTextureState`, which uses `RangedStates` to track mips and layers [wgpu-core/src/track/texture.rs:90-94]().
- **Special States**: Includes `UNKNOWN` (tracker knows nothing) and `UNINITIALIZED` (contents are junk/need clearing) [wgpu-core/src/track/texture.rs:12-19]().

Sources: [wgpu-core/src/track/buffer.rs:1-5](), [wgpu-core/src/track/texture.rs:1-20](), [wgpu-core/src/track/texture.rs:90-94]()

---

## Barrier and Transition Generation

The "Full Trackers" (`BufferTracker` and `TextureTracker`) maintain two sets of states: **Start** and **End** [wgpu-core/src/track/mod.rs:49-54]().

1.  **Start State**: The state the resource was in when first encountered in the command buffer.
2.  **End State**: The state the resource is in after the last operation in the command buffer.

### The Transition Logic
When a command buffer is submitted, `wgpu-core` performs the following logic to generate transitions:
- **Device -> CommandBuffer**: Compare `DeviceTracker.end` with `CommandBuffer.start`. If they differ, generate a barrier [wgpu-core/src/track/mod.rs:89-92]().
- **Update**: Set `DeviceTracker.end` to `CommandBuffer.end`.

**Diagram: State Transition Flow**

```mermaid
sequenceDiagram
    participant D as "DeviceTracker"
    participant CB as "CommandBuffer Tracker"
    participant HAL as "wgpu-hal (Barriers)"

    Note over D: "Current State: S0"
    Note over CB: "Recorded Start: S1, End: S2"

    D->>CB: "Submit Command Buffer"
    alt "S0 != S1"
        CB->>HAL: "barrier(S0 -> S1)"
        Note right of HAL: "Transition to required start state"
    end
    Note over CB: "Internal CB operations (S1 -> S2)"
    CB->>D: "update(S2)"
    Note over D: "New Authoritative State: S2"
```
Sources: [wgpu-core/src/track/mod.rs:71-93](), [wgpu-core/src/track/texture.rs:21-30]()

---

## Lazy Initialization (Memory Actions)

Resource initialization ensures the WebGPU requirement that memory is zero-initialized on first read. This is handled by `CommandBufferTextureMemoryActions` and buffer initialization logic during command baking [wgpu-core/src/command/memory_init.rs:32-40]().
- **Buffer Initialization**: Tracks uninitialized ranges and collapses them to minimize clear operations [wgpu-core/src/command/memory_init.rs:161-185]().
- **Texture Initialization**: Tracks per mip-level per layer via `TextureSurfaceDiscard`. Actions like `MemoryInitKind::NeedsInitializedMemory` trigger immediate clears if the surface was previously discarded [wgpu-core/src/command/memory_init.rs:55-108]().
- **Fixup**: The `fixup_discarded_surfaces` function is used to initialize surfaces on the spot during command encoding, ensuring barriers are correctly handled [wgpu-core/src/command/memory_init.rs:133-156]().

Sources: [wgpu-core/src/command/memory_init.rs:1-185](), [wgpu-core/src/init_tracker/mod.rs:1-32]()

---

## The Snatch System

Used for resources that might be destroyed while the GPU is still using them. Accessing a `Snatchable` resource requires a `SnatchGuard` (read) or `ExclusiveSnatchGuard` (write/snatch) [wgpu-core/src/snatch.rs:10-18](). The `SnatchLock` is a device-global lock that prevents "snatching" a resource while it is being read by the tracker [wgpu-core/src/snatch.rs:129-142]().

**Diagram: Resource Snatching System**

```mermaid
graph LR
    subgraph DeviceContext ["wgpu-core/src/snatch.rs"]
        SL["SnatchLock (RwLock)"]
    end

    subgraph ResourceStorage ["wgpu-core/src/snatch.rs"]
        S["Snatchable<Buffer>"]
        V["UnsafeCell<Option<Buffer>>"]
    end

    subgraph Operations ["wgpu-core/src/snatch.rs"]
        Read["get(SnatchGuard)"]
        Write["snatch(ExclusiveSnatchGuard)"]
    end

    SL -->|"provides"| Read
    SL -->|"provides"| Write
    Read -->|"Safe Read"| S
    Write -->|"Take Ownership"| S
    S -->|"wraps"| V
```
Sources: [wgpu-core/src/snatch.rs:1-142]()

---

## Lock Ranking and Deadlock Prevention

To prevent deadlocks when multiple threads acquire locks across devices, command buffers, and trackers, `wgpu-core` implements a strict lock ranking system (`wgpu-core/src/lock/rank.rs`) [wgpu-core/src/lock/rank.rs:1-12](). 

- **LockRanks**: Every `Mutex`, `RwLock`, and `SnatchLock` is assigned a rank (`LockRank`), which defines its position in a Directed Acyclic Graph (DAG) [wgpu-core/src/lock/rank.rs:5-12]().
- **Validation**: When `--cfg wgpu_validate_locks` is enabled (`wgpu-core/src/lock/ranked.rs`), thread-local `LockState` checks that any newly acquired lock is a permitted successor (`followers`) of the currently held youngest lock [wgpu-core/src/lock/ranked.rs:1-48]().
- **Observation**: The `observe_locks` feature (`wgpu-core/src/lock/observing.rs`) logs nestings to analyze lock acquisition order and generate updated rank definitions [wgpu-core/src/lock/observing.rs:1-17]().

Sources: [wgpu-core/src/lock/rank.rs:1-50](), [wgpu-core/src/lock/ranked.rs:1-48](), [wgpu-core/src/lock/observing.rs:1-21]()

---

# Page: Trace Playback

# Trace Playback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cts_runner/Cargo.toml](cts_runner/Cargo.toml)
- [cts_runner/fail.lst](cts_runner/fail.lst)
- [cts_runner/skip.lst](cts_runner/skip.lst)
- [cts_runner/src/main.rs](cts_runner/src/main.rs)
- [cts_runner/test.lst](cts_runner/test.lst)
- [deno_webgpu/Cargo.toml](deno_webgpu/Cargo.toml)
- [deno_webgpu/device.rs](deno_webgpu/device.rs)
- [player/Cargo.toml](player/Cargo.toml)
- [player/src/bin/play.rs](player/src/bin/play.rs)
- [player/src/lib.rs](player/src/lib.rs)
- [player/tests/player/main.rs](player/tests/player/main.rs)
- [tests/tests/wgpu_trace.rs](tests/tests/wgpu_trace.rs)
- [wgpu-core-remote/src/global/device.rs](wgpu-core-remote/src/global/device.rs)
- [wgpu-core/src/device/trace.rs](wgpu-core/src/device/trace.rs)
- [wgpu-core/src/device/trace/record.rs](wgpu-core/src/device/trace/record.rs)
- [wgpu/src/backend/wgpu_core.rs](wgpu/src/backend/wgpu_core.rs)

</details>



## Purpose and Scope

This document describes wgpu's trace recording and playback system, which allows WebGPU operations to be captured to disk and replayed later for debugging and testing. The system records all API calls and associated data (buffers, textures, shaders) into a directory structure that can be executed independently of the original application.

The core components include the `Action` enum for representing recorded calls, the `trace` module in `wgpu-core` for recording, and the `player` crate for replaying traces against a live device.

Sources: [player/src/bin/play.rs:1-9](), [wgpu-core/src/device/trace.rs:118-220](), [player/src/lib.rs:1-7]()

## Trace Recording

Trace recording is enabled by configuring a trace path when creating a device. The system serializes all WebGPU API calls to a human-readable RON (Rust Object Notation) file named `trace.ron`, with binary data (buffer contents, shader code, texture data) saved to separate files in the same directory.

```mermaid
graph TD
    App["Application Code"]
    Device["wgpu_core::device::Device"]
    TraceWriter["DiskTrace (wgpu_core::device::trace::record::DiskTrace)"]
    TraceFile["trace.ron (Action list)"]
    DataFiles["Binary Data Files (data1.bin, etc.)"]
    
    App -- "API Calls" --> Device
    Device -- "Enabled via Trace feature" --> TraceWriter
    TraceWriter -- "Serialize Action enum" --> TraceFile
    TraceWriter -- "Write binary data via make_binary()" --> DataFiles
    
    subgraph "Trace Directory Structure"
        TraceFile
        DataFiles
    end
```

**Diagram: Trace Recording Flow**

The `wgpu-core` crate uses the `trace` feature flag to enable recording logic. The `DiskTrace` struct implements the `Trace` trait to handle writing actions and binary data to the filesystem.

Sources: [wgpu-core/src/device/trace/record.rs:42-50](), [wgpu-core/src/device/trace/record.rs:52-71](), [wgpu-core/src/device/trace/record.rs:74-107]()

### Trace Action Format

The `trace::Action<'a, R>` enum defines all recordable operations. Actions are parameterized by reference type `R` to support both `PointerReferences` (for recording/serialized storage) and `ArcReferences` (for playback, though `player` uses `PointerReferences` and resolves them).

| Action Category | Examples | Data Type |
|-----------------|----------|-----------|
| Resource Creation | `CreateBuffer`, `CreateTexture`, `CreateShaderModule` | `Action` variants |
| Resource Data | `WriteBuffer`, `WriteTexture` | `Data::File` or `Data::Binary` |
| Pipeline Creation | `CreateComputePipeline`, `CreateGeneralRenderPipeline` | `TraceComputePipelineDescriptor` |
| Command Submission | `Submit(commands)` | `Command<R>` |
| Resource Destruction | `DestroyBuffer`, `DestroyTexture` | `Action` variants |

The format supports both standard shader modules (WGSL/Naga IR) and passthrough shaders (native SPIR-V/DXIL/MSL/HLSL). The `Data` enum within `Action::CreateShaderModule` specifies the type and content of the shader data.

Sources: [wgpu-core/src/device/trace.rs:118-220](), [wgpu-core/src/device/trace.rs:27-32](), [wgpu-core/src/device/trace.rs:181-192]()

## Player Architecture

The `player` crate provides trace replay functionality through the `Player` struct, which maintains resource mappings and processes actions sequentially against a `wgc::device::Device`.

```mermaid
graph TD
    PlayBin["play binary (player/src/bin/play.rs)"]
    Player["Player struct (player::Player)"]
    TraceFile["trace.ron"]
    DataDir["Trace Directory"]
    
    subgraph "Player State"
        ResourceMaps["Resource HashMaps (wgc::id::PointerId -> Arc<wgc::resource::*>)"]
    end
    
    subgraph "wgpu-core Integration"
        Device["Arc<wgc::device::Device>"]
        Queue["Arc<wgc::device::queue::Queue>"]
    end
    
    PlayBin -- "Load & deserialize" --> TraceFile
    PlayBin -- "Create Player" --> Player
    PlayBin -- "Create device" --> Device
    PlayBin -- "For each action" --> Player::process
    Player::process -- "Resolve IDs via resolve_*_id()" --> ResourceMaps
    Player::process -- "Execute operations" --> Device
    Player::process -- "Queue commands" --> Queue
    Player::process -- "Read data via DataLoader" --> DataDir
```

**Diagram: Player Architecture and Dependencies**

Sources: [player/src/bin/play.rs:103-112](), [player/src/lib.rs:21-74](), [player/src/lib.rs:99-106]()

### Player Resource Management

The `Player` struct maintains `HashMap`s for all WebGPU resource types, mapping `PointerId` values from the trace to `Arc<Resource>` instances. This allows actions recorded with pointer IDs to be resolved to actual resource references during playback. For example, `player.buffers` stores `PointerId<markers::Buffer>` to `Arc<wgc::resource::Buffer>`.

The system uses `PointerId` as a stable identifier for resources that may have different memory addresses between recording and playback sessions. The `IntoTrace` trait and `to_trace` function are used during recording to convert `Arc<T>` into `PointerId<T::Marker>`.

Sources: [player/src/lib.rs:21-74](), [wgpu-core/src/device/trace/record.rs:167-175](), [wgpu-core/src/device/trace/record.rs:178-185]()

## Action Processing

The `Player::process()` method is the core replay function, taking an action from the trace and executing it against the device.

```mermaid
flowchart TD
    Start["Player::process(device, queue, action, loader)"]
    Match["Match action type (wgc::device::trace::Action)"]
    
    CreateRes["Create Resource Actions (e.g., Action::CreateBuffer)"]
    DeviceCreate["device.create_buffer(&desc)"]
    StoreMap["Store Arc<Buffer> in player.buffers"]
    
    WriteData["Data Transfer Actions (e.g., Action::WriteBuffer)"]
    LoadData["loader.load_binary(data)"]
    QueueWrite["queue.write_buffer(...)"]
    
    Submit["Submit Action (Action::Submit)"]
    ResolveCmd["Recursively resolve PointerId in commands to Arc<Resource>"]
    QueueSubmit["queue.submit(resolved_commands)"]
    
    Destroy["Destroy Actions (e.g., Action::DestroyBuffer)"]
    Remove["Remove from player.buffers"]
    
    Start --> Match
    Match -- "e.g., CreateBuffer" --> CreateRes
    Match -- "e.g., WriteBuffer" --> WriteData
    Match -- "e.g., Submit" --> Submit
    Match -- "e.g., DestroyBuffer" --> Destroy
    
    CreateRes --> DeviceCreate --> StoreMap
    WriteData --> LoadData --> QueueWrite
    Submit --> ResolveCmd --> QueueSubmit
    Destroy --> Remove
```

**Diagram: Action Processing Flow in Player::process()**

Sources: [player/src/lib.rs:99-106](), [player/src/lib.rs:119-122](), [player/src/lib.rs:123-130]()

### Resource Creation and Destruction

Resource creation actions, such as `Action::CreateBuffer(id, desc)`, call the corresponding `device.create_*()` method. The returned `Arc<Resource>` is then stored in the appropriate `HashMap` within the `Player` struct, keyed by the `PointerId` from the trace. Destruction actions, like `Action::DestroyBuffer(id)` or `Action::DropBuffer(id)`, retrieve the resource from the map, call its `destroy()` method if applicable, and remove the entry.

Sources: [player/src/lib.rs:119-122](), [player/src/lib.rs:123-130](), [player/src/lib.rs:131-136]()

### Data Transfer Actions

`Action::WriteBuffer` and `Action::WriteTexture` actions utilize a `DataLoader` (e.g., `trace::DiskTraceLoader`) to read binary data from disk. This data is then transferred to the GPU resource using `queue.write_buffer()` or `queue.write_texture()`. The `DataLoader` trait provides an interface for loading data based on the `Data` enum, which can point to files or contain inline data.

Sources: [player/src/lib.rs:99-106](), [wgpu-core/src/device/trace.rs:27-32](), [wgpu-core/src/device/trace.rs:71-112]()

## Command Replay

The `Action::Submit` variant contains a list of `Command<PointerReferences>` that were recorded. Before these commands can be submitted to the device queue, the `PointerId` references within them must be resolved to actual `Arc` references to live GPU resources. The `Player`'s `resolve_*_id` methods perform these lookups against its internal `HashMap`s.

Sources: [player/src/lib.rs:21-74](), [wgpu-core/src/device/trace/record.rs:187-215]()

## Testing with Player

The `player` crate is used extensively in integration testing. Test traces, typically defined in `.ron` files, include expectations that specify which buffers to check and their expected contents after replay.

```mermaid
graph TD
    TestDef["Test Definition (.ron file)"]
    Actions["Actions List (wgc::device::trace::Action)"]
    Expect["Expectations (name, buffer: PointerId, offset, data: ExpectedData)"]
    
    Run["player_test harness (player/tests/player/main.rs)"]
    Process["player.process()"]
    MapBuf["Map buffers for reading (wgc::resource::Buffer::map_async)"]
    Check["Compare actual vs expected"]
    
    TestDef --> Actions
    TestDef --> Expect
    Actions --> Run
    Run --> Process
    Expect --> MapBuf
    MapBuf --> Check
```

**Diagram: Test Execution Flow with Player**

The test harness loads a `.ron` test file, sets up the backend, iterates through the actions, and processes them using `Player`. After all actions are processed, it maps the specified buffers and compares their contents against the expected data defined in the test file.

Sources: [player/src/bin/play.rs:41-60](), [player/src/bin/play.rs:103-113]()

## Use Cases

### Debugging and Bug Reproduction

Tracing allows developers to capture a sequence of API calls that lead to a crash or validation error. This trace can then be replayed:
- On different hardware or backends to isolate the issue.
- With additional logging or under a debugger (e.g., RenderDoc) using the `play` binary.
- To create a minimal reproduction case for bug reports.

The `play` binary in `player/src/bin/play.rs` provides a command-line interface for replaying traces.

Sources: [player/src/bin/play.rs:35-53](), [player/src/bin/play.rs:103-113]()

### Performance Diagnostics

The `play` binary can trigger graphics debugger captures (like RenderDoc or PIX) during replay using `device.start_graphics_debugger_capture()` and `device.stop_graphics_debugger_capture()`, allowing for detailed performance analysis of a specific captured workload.

Sources: [player/src/bin/play.rs:103-113]()

Sources: [player/src/bin/play.rs:1-9](), [wgpu-core/src/device/trace.rs:118-220](), [player/src/lib.rs:1-7](), [wgpu-core/src/device/trace/record.rs:42-107]()

---

# Page: WebGPU Integration

# WebGPU Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cts_runner/src/bootstrap.js](cts_runner/src/bootstrap.js)
- [cts_runner/tests/integration.rs](cts_runner/tests/integration.rs)
- [deno_webgpu/01_webgpu.js](deno_webgpu/01_webgpu.js)
- [deno_webgpu/adapter.rs](deno_webgpu/adapter.rs)
- [deno_webgpu/error.rs](deno_webgpu/error.rs)
- [deno_webgpu/lib.rs](deno_webgpu/lib.rs)
- [tests/tests/wgpu-gpu/dual_source_blending.rs](tests/tests/wgpu-gpu/dual_source_blending.rs)
- [tests/tests/wgpu-gpu/shader/compilation_messages/mod.rs](tests/tests/wgpu-gpu/shader/compilation_messages/mod.rs)
- [wgpu-core-remote-types/src/binding_model.rs](wgpu-core-remote-types/src/binding_model.rs)
- [wgpu-core-remote-types/src/encoders.rs](wgpu-core-remote-types/src/encoders.rs)
- [wgpu-core-remote-types/src/ffi.rs](wgpu-core-remote-types/src/ffi.rs)
- [wgpu-core-remote-types/src/lib.rs](wgpu-core-remote-types/src/lib.rs)
- [wgpu-core-remote/src/global/command_encoder.rs](wgpu-core-remote/src/global/command_encoder.rs)
- [wgpu-core-remote/src/global/compute_pass.rs](wgpu-core-remote/src/global/compute_pass.rs)
- [wgpu-core-remote/src/global/instance.rs](wgpu-core-remote/src/global/instance.rs)
- [wgpu-core-remote/src/global/mod.rs](wgpu-core-remote/src/global/mod.rs)
- [wgpu-core-remote/src/global/queue.rs](wgpu-core-remote/src/global/queue.rs)
- [wgpu-core-remote/src/global/render_pass.rs](wgpu-core-remote/src/global/render_pass.rs)
- [wgpu-core-remote/src/registry.rs](wgpu-core-remote/src/registry.rs)

</details>



This page provides a high-level overview of embedding `wgpu` in host runtimes and cross-process setups. `wgpu` supports embedding via JavaScript bindings for runtimes like Deno, as well as remoting layers designed for multi-process browser architectures.

---

## Overview

Embedding `wgpu` into external environments bridges native rendering capabilities with higher-level execution contexts. The repository provides two main integration paths:
1. **`deno_webgpu`**: A Deno extension exposing a WebGPU-compliant JavaScript API backed by `wgpu-core` [deno_webgpu/lib.rs:70-113]().
2. **`wgpu-core-remote`**: A remoting and serialization layer used in multi-process architectures (such as Firefox) to separate untrusted content processes from trusted GPU processes [wgpu-core-remote-types/src/lib.rs:1-14]().

```mermaid
flowchart TD
    subgraph JS["JavaScript / Host Runtimes"]
        CTS["cts_runner"]
        DenoWebGPU["deno_webgpu\n(deno_webgpu/lib.rs)"]
    end

    subgraph IPC["Cross-Process Architecture"]
        RemoteTypes["wgpu-core-remote-types\n(wgpu-core-remote-types/src/lib.rs)"]
        RemoteCore["wgpu-core-remote\n(wgpu-core-remote/src/global/mod.rs)"]
    end

    Core["wgpu-core"]

    CTS --> DenoWebGPU
    DenoWebGPU --> Core
    RemoteTypes --> RemoteCore
    RemoteCore --> Core
```

Sources: [deno_webgpu/lib.rs:70-113](), [wgpu-core-remote-types/src/lib.rs:1-14](), [wgpu-core-remote/src/global/mod.rs:27-44]()

---

## 1. Deno WebGPU Bindings (`deno_webgpu`)

The `deno_webgpu` crate implements the WebGPU specification for the Deno JavaScript runtime [deno_webgpu/lib.rs:70-113](). It exposes a V8 cppgc-managed object model (`GPU`, `GPUAdapter`, `GPUDevice`, `GPUQueue`, buffers, textures, encoders, and passes), handles WebIDL argument conversions, and translates `wgpu-core` errors into JavaScript exceptions like `GPUValidationError` and `GPUOutOfMemoryError` [deno_webgpu/error.rs:80-115](). It also bundles the `cts_runner` binary to execute the official WebGPU Conformance Test Suite.

For details, see [Deno WebGPU Bindings](#5.3.1).

Sources: [deno_webgpu/lib.rs:70-113](), [deno_webgpu/error.rs:80-115]()

---

## 2. wgpu-core-remote

The `wgpu-core-remote` crate provides a serialization and remoting layer designed for multi-process browser environments [wgpu-core-remote-types/src/lib.rs:1-14](). Instead of holding direct `Arc` references to `wgpu-core` objects across process boundaries, `wgpu-core-remote` manages registries (`IdentityHub`) keyed by serializable `Id` types [wgpu-core-remote-types/src/lib.rs:1-12](), [wgpu-core-remote/src/global/mod.rs:27-44](). This allows untrusted content processes to construct command streams and resource descriptors that are safely validated and replayed in a trusted GPU process.

For details, see [wgpu-core-remote](#5.3.2).

Sources: [wgpu-core-remote-types/src/lib.rs:1-14](), [wgpu-core-remote/src/global/mod.rs:27-44]()

---

# Page: Deno WebGPU Bindings

# Deno WebGPU Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cts_runner/src/bootstrap.js](cts_runner/src/bootstrap.js)
- [cts_runner/tests/integration.rs](cts_runner/tests/integration.rs)
- [deno_webgpu/01_webgpu.js](deno_webgpu/01_webgpu.js)
- [deno_webgpu/adapter.rs](deno_webgpu/adapter.rs)
- [deno_webgpu/buffer.rs](deno_webgpu/buffer.rs)
- [deno_webgpu/command_encoder.rs](deno_webgpu/command_encoder.rs)
- [deno_webgpu/compute_pass.rs](deno_webgpu/compute_pass.rs)
- [deno_webgpu/error.rs](deno_webgpu/error.rs)
- [deno_webgpu/lib.rs](deno_webgpu/lib.rs)
- [deno_webgpu/query_set.rs](deno_webgpu/query_set.rs)
- [deno_webgpu/queue.rs](deno_webgpu/queue.rs)
- [deno_webgpu/render_bundle.rs](deno_webgpu/render_bundle.rs)
- [deno_webgpu/render_pass.rs](deno_webgpu/render_pass.rs)
- [deno_webgpu/sampler.rs](deno_webgpu/sampler.rs)
- [deno_webgpu/shader.rs](deno_webgpu/shader.rs)
- [deno_webgpu/surface.rs](deno_webgpu/surface.rs)
- [deno_webgpu/texture.rs](deno_webgpu/texture.rs)
- [tests/tests/wgpu-gpu/dual_source_blending.rs](tests/tests/wgpu-gpu/dual_source_blending.rs)
- [tests/tests/wgpu-gpu/shader/compilation_messages/mod.rs](tests/tests/wgpu-gpu/shader/compilation_messages/mod.rs)

</details>



## Purpose and Scope

The `deno_webgpu` crate bridges the WebGPU JavaScript API specification to `wgpu-core` within the Deno runtime environment [deno_webgpu/lib.rs:1-22](). It uses `deno_core`'s `op2` architecture [deno_webgpu/lib.rs:12]() and `deno_webidl` to expose high-performance GPU operations, resource management, command recording, error scoping, and canvas presentation directly to JavaScript/TypeScript code running inside Deno or the WebGPU Conformance Test Suite (`cts_runner`) bootstrap [deno_webgpu/lib.rs:74-117](), [cts_runner/src/bootstrap.js:29-32]().

Sources: `deno_webgpu/lib.rs:1-117`, `cts_runner/src/bootstrap.js:29-32`

---

## The GPU JS Object and Initialization

The entry point for all WebGPU operations in Deno is the `GPU` JavaScript object, which is constructed via the `op_create_gpu` host operation [deno_webgpu/lib.rs:123-150](). When invoked, `op_create_gpu` initializes V8 tracking maps in the `OpState`—specifically `WeakDeviceHM` and `LostPromiseResolverHM`—and configures event target setups for uncaptured errors and pipeline errors [deno_webgpu/lib.rs:133-146](). 

The JavaScript side (`01_webgpu.js`) loads the extension through `loadWebGPU()` and registers error classes such as `GPUValidationError`, `GPUOutOfMemoryError`, `GPUInternalError`, and `GPUPipelineError` [deno_webgpu/01_webgpu.js:31-148]().

```mermaid
graph TD
    subcode["JS Space"]
    JS["nav.gpu / loadWebGPU()"] -->|Calls| Op["op_create_gpu"]
    
    subcode2["Rust Space (deno_webgpu/lib.rs)"]
    Op -->|Initializes| State["OpState"]
    State -->|Stores| WeakHM["WeakDeviceHM"]
    State -->|Stores| LostHM["LostPromiseResolverHM"]
    Op -->|Returns| GPUObj["GPU (GarbageCollected)"]
    GPUObj -->|Exposes| ReqAdapter["GPU::request_adapter"]
```
*Figure 1: Initialization Flow from JavaScript to the Rust OpState.*

Sources: `deno_webgpu/lib.rs:74-175]`, `deno_webgpu/01_webgpu.js:31-148`

---

## WebIDL Bindings and the Op System

`deno_webgpu` relies heavily on `deno_core::op2` annotations and `#[derive(WebIDL)]` structs to parse dictionaries, enums, and primitives from JavaScript without manual V8 handle manipulation [deno_webgpu/adapter.rs:29-66](). Operations are annotated with `#[op2]`, `#[cppgc]`, `#[async_method]`, or `#[fast]` attributes [deno_webgpu/lib.rs:123-184]().

Parameters passing through the WebIDL layer are validated against WebGPU specifications, converting JavaScript objects into native structures understood by `wgpu-core` [deno_webgpu/command_encoder.rs:63-141]().

Sources: `deno_webgpu/lib.rs:12-15`, `deno_webgpu/adapter.rs:29-66`, `deno_webgpu/command_encoder.rs:63-141`

---

## GPUDevice, GPUAdapter, and GPUQueue Implementations

### GPUAdapter
`GPUAdapter` wraps an `Arc<wgpu_core::instance::Adapter>` and lazy-loads features, limits, and adapter information [deno_webgpu/adapter.rs:68-119](). Requesting a device via `GPUAdapter::request_device` validates requested features (such as `EXTERNAL_TEXTURE`) and limits against the adapter capabilities [deno_webgpu/adapter.rs:123-179]().

### GPUDevice
`GPUDevice` manages device loss handlers, error scopes, uncaptured error event dispatching, and resource registries [deno_webgpu/adapter.rs:178-207]() [deno_webgpu/error.rs:42-60](). It configures tracing via `DENO_WEBGPU_TRACE` if set [deno_webgpu/adapter.rs:162-164]().

### GPUQueue
`GPUQueue` wraps `wgpu_core::device::queue::Queue` [deno_webgpu/queue.rs:25-30]() and provides methods:
* `submit`: Submits an array of `GPUCommandBuffer` instances to the GPU queue [deno_webgpu/queue.rs:60-72]().
* `on_submitted_work_done`: Asynchronously polls the device until submitted work completes [deno_webgpu/queue.rs:77-114]().
* `write_buffer`: Copies data from a JavaScript array buffer slice into a `GPUBuffer` [deno_webgpu/queue.rs:116-136]().
* `write_texture`: Copies pixel/texel data into a `GPUTexture` destination using layout parameters [deno_webgpu/queue.rs:138-164]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    JSQ["GPUQueue.submit"] -->|Calls| RsQ["wgpu_core::device::queue::Queue::submit"]
    JSW["GPUQueue.write_buffer"] -->|Calls| RsB["wgpu_core::device::queue::Queue::write_buffer"]
    JST["GPUQueue.write_texture"] -->|Calls| RsT["wgpu_core::device::queue::Queue::write_texture"]
    
    RsQ --> HalQ["wgpu_hal::Queue"]
    RsB --> HalQ
    RsT --> HalQ
```
*Figure 2: Queue Operation Routing from JavaScript Bindings to `wgpu-core` and `wgpu-hal`.*

Sources: `deno_webgpu/adapter.rs:68-207`, `deno_webgpu/queue.rs:25-164`, `deno_webgpu/error.rs:42-60`

---

## Command Encoders, Render Passes, and Render Bundles

### GPUCommandEncoder
`GPUCommandEncoder` wraps `wgpu_core::command::CommandEncoder` [deno_webgpu/command_encoder.rs:28-36]() and exposes recording functions:
* `begin_render_pass`: Resolves color attachments, depth-stencil settings, occlusion query sets, and timestamp writes into a `ResolvedRenderPassDescriptor`, returning a `GPURenderPassEncoder` [deno_webgpu/command_encoder.rs:63-141]().
* `begin_compute_pass`: Initializes compute passes with optional timestamp writes [deno_webgpu/command_encoder.rs:143-172]().
* `copy_buffer_to_buffer`: Validates offsets and sizes across source and destination `GPUBuffer` references [deno_webgpu/command_encoder.rs:174-207]().

### GPURenderPassEncoder & GPURenderBundleEncoder
* `GPURenderPassEncoder` manages active render pass state (`RefCell<wgpu_core::command::RenderPass>`) including viewports, scissor rects, blend constants, stencil references, and draw commands [deno_webgpu/render_pass.rs:31-254]().
* `GPURenderBundleEncoder` records pre-compiled render command bundles via `wgpu_core::command::RenderBundleEncoder` [deno_webgpu/render_bundle.rs:25-70]().

Sources: `deno_webgpu/command_encoder.rs:28-207`, `deno_webgpu/render_pass.rs:31-254`, `deno_webgpu/render_bundle.rs:25-70`

---

## Textures and Buffers

### GPUTexture
`GPUTexture` wraps `wgpu_core::resource::Texture` [deno_webgpu/texture.rs:45-57](). It exposes dimensions, mip level counts, sample counts, format, usage flags, and a `destroy()` method [deno_webgpu/texture.rs:97-135](). `create_view()` validates format features against the parent device and constructs a `GPUTextureView` [deno_webgpu/texture.rs:137-176]().

### GPUBuffer
`GPUBuffer` wraps `wgpu_core::resource::Buffer` [deno_webgpu/buffer.rs:62-75](). 
* `map_async`: Dispatches asynchronous buffer mapping operations, polling the device until mapping resolves [deno_webgpu/buffer.rs:125-197]().
* `get_mapped_range`: Obtains a V8 `ArrayBuffer` backed by the mapped buffer memory pointer, handling read and write mapping modes [deno_webgpu/buffer.rs:199-249]().

Sources: `deno_webgpu/texture.rs:45-176`, `deno_webgpu/buffer.rs:62-249`

---

## Canvas Integration and Surface Configuration

`GPUCanvasContext` wraps `wgpu_core::instance::Surface` to support native window surfaces and canvas rendering targets [deno_webgpu/surface.rs:42-51]().
* `configure`: Translates a `GPUCanvasConfiguration` dictionary into a `wgpu_types::SurfaceConfiguration`, rejecting `TRANSIENT_ATTACHMENT` usage flags, and configures the surface on the provided device [deno_webgpu/surface.rs:75-122]().
* `get_current_texture`: Retrieves the next swapchain texture frame, wrapping it in a garbage-collected `GPUTexture` object [deno_webgpu/surface.rs:130-173]().
* `present`: Presents the current swapchain frame [deno_webgpu/surface.rs:177-189]().
* `resize_configure`: Updates surface dimensions and re-configures the underlying swapchain [deno_webgpu/surface.rs:191-209]().

Sources: `deno_webgpu/surface.rs:42-209`

---

## Error Handling and Device Loss

Errors occurring in `wgpu-core` and validation layers are caught and converted into JavaScript exceptions via `DeviceErrorHandler` and `GPUError` [deno_webgpu/error.rs:42-145]().
* `DeviceErrorHandler::push_error`: Pushes errors into active device error scopes or handles uncaptured errors [deno_webgpu/error.rs:42-60]().
* `GPUError::from_webgpu`: Maps internal `WebGpuError` types (`Internal`, `DeviceLost`, `OutOfMemory`, `Validation`) to appropriate JS error classes (`GPUInternalError`, `GPUOutOfMemoryError`, `GPUValidationError`) [deno_webgpu/error.rs:107-115]().

Sources: `deno_webgpu/error.rs:42-145`, `deno_webgpu/adapter.rs:186-207`

---

## The `cts_runner` Bootstrap

The WebGPU Conformance Test Suite bootstrap script (`cts_runner/src/bootstrap.js`) sets up a complete WebGPU-enabled worker/window global scope within Deno [cts_runner/src/bootstrap.js:29-33](). It removes `Object.prototype.__proto__` for security compliance, imports standard web APIs (such as text encoding, base64, performance, and timers), invokes `loadWebGPU().initGPU()`, and populates `globalThis` with all WebGPU classes (`GPUDevice`, `GPUBuffer`, `GPUTexture`, `GPURenderPipeline`, etc.) [cts_runner/src/bootstrap.js:3-210]().

Sources: `cts_runner/src/bootstrap.js:1-210`

---

# Page: wgpu-core-remote

# wgpu-core-remote

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wgpu-core-remote-types/Cargo.toml](wgpu-core-remote-types/Cargo.toml)
- [wgpu-core-remote-types/src/binding_model.rs](wgpu-core-remote-types/src/binding_model.rs)
- [wgpu-core-remote-types/src/encoders.rs](wgpu-core-remote-types/src/encoders.rs)
- [wgpu-core-remote-types/src/ffi.rs](wgpu-core-remote-types/src/ffi.rs)
- [wgpu-core-remote-types/src/id.rs](wgpu-core-remote-types/src/id.rs)
- [wgpu-core-remote-types/src/identity.rs](wgpu-core-remote-types/src/identity.rs)
- [wgpu-core-remote-types/src/lib.rs](wgpu-core-remote-types/src/lib.rs)
- [wgpu-core-remote-types/src/pipelines.rs](wgpu-core-remote-types/src/pipelines.rs)
- [wgpu-core-remote/Cargo.toml](wgpu-core-remote/Cargo.toml)
- [wgpu-core-remote/src/global/bundle.rs](wgpu-core-remote/src/global/bundle.rs)
- [wgpu-core-remote/src/global/command_encoder.rs](wgpu-core-remote/src/global/command_encoder.rs)
- [wgpu-core-remote/src/global/compute_pass.rs](wgpu-core-remote/src/global/compute_pass.rs)
- [wgpu-core-remote/src/global/instance.rs](wgpu-core-remote/src/global/instance.rs)
- [wgpu-core-remote/src/global/mod.rs](wgpu-core-remote/src/global/mod.rs)
- [wgpu-core-remote/src/global/queue.rs](wgpu-core-remote/src/global/queue.rs)
- [wgpu-core-remote/src/global/render_pass.rs](wgpu-core-remote/src/global/render_pass.rs)
- [wgpu-core-remote/src/hub.rs](wgpu-core-remote/src/hub.rs)
- [wgpu-core-remote/src/id.rs](wgpu-core-remote/src/id.rs)
- [wgpu-core-remote/src/lib.rs](wgpu-core-remote/src/lib.rs)
- [wgpu-core-remote/src/registry.rs](wgpu-core-remote/src/registry.rs)
- [wgpu-core-remote/src/storage.rs](wgpu-core-remote/src/storage.rs)

</details>



The purpose and scope of `wgpu-core-remote` and its companion crate `wgpu-core-remote-types` is to provide a multi-process remoting and IPC infrastructure for `wgpu-core`. This layer is designed specifically for browsers like Firefox, where untrusted web content runs in a sandboxed content process while WebGPU commands are executed in a trusted GPU process. It manages client-side ID generation, serialization of command structures via `serde`, and resource registries that map IPC messages to internal `wgpu-core` executions.

Sources: `wgpu-core-remote-types/src/lib.rs:1-14` [], `wgpu-core-remote/src/hub.rs:44-84` []

---

## 1. Remoting Architecture & Data Flow

In a traditional single-process engine, resource allocation functions return a resource identifier upon success. In a multi-process browser architecture, waiting for a synchronous return value for every resource creation (e.g., buffer creation) introduces severe round-trip latency over IPC. 

`wgpu-core-remote` resolves this by allowing the untrusted content process to pre-allocate resource IDs using an `IdentityHub`. The content process assigns an ID, serializes the command or descriptor, and immediately sends subsequent commands referencing that ID without waiting for a round-trip acknowledgment. If resource creation fails, the ID is flagged via *Contagious Invalidity*, ensuring that dependent operations are correctly marked as errors.

```mermaid
graph TD
    CP["ContentProcess"] -->| "Serializes IPC Message & Pre-allocates Id" | IPC["IPCLayer"]
    IPC -->| "Deserializes wgpu-core-remote-types" | GP["GPUProcess"]
    GP -->| "Invokes methods on Global" | G["Global"]
    G -->| "Borrows RefCell<Hub>" | H["Hub"]
    H -->| "Stores Arc<T> in Registry" | R["Registry"]
    R -->| "Delegates to wgpu_core" | WC["wgpu_core"]
```
*Figure 1: Cross-Process Data Flow bridging IPC to `Global` and `Hub` structures.*

Sources: `wgpu-core-remote/src/hub.rs:46-76` []

---

## 2. Identity and ID Management

Identifiers in the remoting layer (`id::Id`) incorporate a generation number for validation, matching the core model of `wgpu-core`. However, because IDs are generated on the client side, `IdentityHub` manages the pool of valid IDs and epochs across process boundaries. 

Resources are explicitly freed, and attempting to use an identifier that has been released or marked invalid triggers validation failures or panics in `wgpu-core`.

Sources: `wgpu-core-remote/src/hub.rs:1-24` [], `wgpu-core-remote-types/src/lib.rs:20-26` []

---

## 3. The Global Hub and Registries

The central coordination structure in the GPU process is `Global`, which wraps an `Arc<Instance>` and a `RefCell<Hub>`. The `Hub` struct acts as a collection of `Registry` instances, each holding a `Storage<T>` for a specific resource type (`Arc<Device>`, `Arc<Buffer>`, `RenderPass`, etc.).

```mermaid
graph TD
    G["Global"] -->| "Holds RefCell" | H["Hub"]
    H -->| "adapters" | RA["Registry<Arc<Adapter>>"]
    H -->| "devices" | RD["Registry<Arc<Device>>"]
    H -->| "buffers" | RB["Registry<Arc<Buffer>>"]
    H -->| "render_passes" | RRP["Registry<RenderPass>"]
    RA -->| "Wraps" | SA["Storage<Arc<Adapter>>"]
    RD -->| "Wraps" | SD["Storage<Arc<Device>>"]
    RB -->| "Wraps" | SB["Storage<Arc<Buffer>>"]
    RRP -->| "Wraps" | SRP["Storage<RenderPass>"]
```
*Figure 2: Structure of `Global`, `Hub`, and resource `Registry` mappings.*

Registries manage the reference counts (`Arc`) of active resources, ensuring that resources remain alive as long as active submissions or dependent bindings reference them, even if released from user-land code.

Sources: `wgpu-core-remote/src/global/mod.rs:32-67` [], `wgpu-core-remote/src/hub.rs:119-141` [], `wgpu-core-remote/src/registry.rs:18-20` []

---

## 4. Global Operations and Subsystem Replay

`Global` implements methods that receive remote types and IDs, resolve them against the `Hub` registries, and execute the underlying `wgpu-core` logic.

### Render and Compute Passes
Render and compute pass commands are recorded by assigning pass encoders via `command_encoder_begin_render_pass` and `command_encoder_begin_compute_pass`. These methods resolve texture views, query sets, and buffers from `Hub` and delegate to `wgpu_core::command::RenderPass` and `ComputePass`.

Sources: `wgpu-core-remote/src/global/render_pass.rs:26-103` [], `wgpu-core-remote/src/global/compute_pass.rs:22-53` []

### Command Encoders and Queues
Command buffer finalization and submission are handled through `command_encoder_finish`, which consumes an encoder and registers a `CommandBuffer`. Queue operations (`queue_write_buffer`, `queue_write_texture`, and `queue_submit`) fetch target queues and buffers from the hub before invoking core queue methods.

Sources: `wgpu-core-remote/src/global/command_encoder.rs:20-36` [], `wgpu-core-remote/src/global/queue.rs:8-41` []

---

## 5. Serialization & FFI Surface

The `wgpu-core-remote-types` crate defines all data structures required for IPC, implementing `serde::Serialize` and `serde::Deserialize`. 

Types are maintained separately from standard `wgpu-core` or `wgpu-types` structures. This ensures that experimental or native features not exposed or approved for WebGPU (such as raw raytracing capabilities or non-standard device features) cannot be injected by a potentially compromised content process, as Serde's deserialization rejects unexpected or unauthorized values. Structs in this crate also make use of FFI-safe representations and validation macros like `assert_ffi_safe!`.

Sources: `wgpu-core-remote-types/src/lib.rs:1-13` [], `wgpu-core-remote-types/src/encoders.rs:80-99` []

---

# Page: Performance and Diagnostics

# Performance and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benches/Cargo.toml](benches/Cargo.toml)
- [benches/README.md](benches/README.md)
- [benches/benches/wgpu-benchmark/bind_groups.rs](benches/benches/wgpu-benchmark/bind_groups.rs)
- [benches/benches/wgpu-benchmark/renderpass.rs](benches/benches/wgpu-benchmark/renderpass.rs)
- [benches/benches/wgpu-benchmark/resource_creation.rs](benches/benches/wgpu-benchmark/resource_creation.rs)
- [benches/benches/wgpu-benchmark/shader.rs](benches/benches/wgpu-benchmark/shader.rs)
- [benches/src/context.rs](benches/src/context.rs)
- [naga-cli/src/bin/naga.rs](naga-cli/src/bin/naga.rs)
- [naga/tests/naga/snapshots.rs](naga/tests/naga/snapshots.rs)
- [wgpu-core/src/indirect_validation/dispatch.rs](wgpu-core/src/indirect_validation/dispatch.rs)
- [wgpu-core/src/indirect_validation/draw.rs](wgpu-core/src/indirect_validation/draw.rs)
- [wgpu-core/src/indirect_validation/mod.rs](wgpu-core/src/indirect_validation/mod.rs)
- [wgpu-core/src/indirect_validation/utils.rs](wgpu-core/src/indirect_validation/utils.rs)
- [wgpu-core/src/indirect_validation/validate_draw.wgsl](wgpu-core/src/indirect_validation/validate_draw.wgsl)
- [wgpu-core/src/limits.rs](wgpu-core/src/limits.rs)
- [wgpu-core/src/timestamp_normalization/mod.rs](wgpu-core/src/timestamp_normalization/mod.rs)
- [wgpu-info/Cargo.toml](wgpu-info/Cargo.toml)
- [wgpu-info/src/human.rs](wgpu-info/src/human.rs)
- [wgpu-info/src/main.rs](wgpu-info/src/main.rs)
- [wgpu-info/src/report.rs](wgpu-info/src/report.rs)
- [wgpu-types/src/limits.rs](wgpu-types/src/limits.rs)

</details>



This page documents the diagnostic tools, performance monitoring infrastructure, and debugging features within the `wgpu` ecosystem. It covers the `wgpu-info` CLI tool, internal metrics and counters, error scopes, GPU-based validation (including indirect draw/dispatch validation), timestamp normalization, RenderDoc integration, deadlock prevention via lock ranking, and performance benchmarks.

---

## The `wgpu-info` Tool and Capability Reporting

`wgpu-info` is a command-line utility used to query and report the capabilities of all available adapters on a system. It serves as the primary diagnostic tool for verifying hardware support and feature availability across different backends.

### Capability Reporting Data Flow

The tool generates a comprehensive `GpuReport`, which aggregates `AdapterReport` objects for every detected GPU `[wgpu-info/src/report.rs:11-17]()`. These reports include detailed information about limits, features, and texture format support `[wgpu-info/src/report.rs:63-70]()`.

```mermaid
classDiagram
    class GpuReport {
        +Vec~AdapterReport~ devices
        +generate() GpuReport
        +from_json(file) GpuReport
        +into_json(writer)
    }
    class AdapterReport {
        +AdapterInfo info
        +Features features
        +Limits limits
        +DownlevelCapabilities downlevel_caps
        +HashMap~TextureFormat, TextureFormatFeatures~ texture_format_features
    }
    class Instance {
        +enumerate_adapters(Backends) Vec~Adapter~
    }
    GpuReport *-- AdapterReport : "contains"
    GpuReport --> Instance : "uses wgpu::Instance::new"
```
**Figure 1: GpuReport and AdapterReport Code Entities (`[wgpu-info/src/report.rs:11-70]()`)**

The `GpuReport::generate` function initializes a `wgpu::Instance` with debugging flags enabled via `wgpu::InstanceFlags::debugging()` `[wgpu-info/src/report.rs:20-26]()`. It iterates through all adapters returned by `enumerate_adapters` `[wgpu-info/src/report.rs:28]()`. For each adapter, it uses the `exhaust` crate to iterate through every possible `TextureFormat` defined in the specification to determine its supported `TextureFormatFeatures` `[wgpu-info/src/report.rs:35-37]()`. Verbosity levels (`PrintingVerbosity`) format output ranging from simple name listings to full feature/limit/texture matrices `[wgpu-info/src/human.rs:67-76]()`.

Sources: `[wgpu-info/src/report.rs:1-70]()`, `[wgpu-info/src/main.rs:1-13]`, `[wgpu-info/Cargo.toml:1-25]`, `[wgpu-info/src/human.rs:67-128]()`

---

## Internal Performance Counters and Metrics

`wgpu-core` provides internal performance and diagnostic counters when specific compile features or debug configurations are active. These counters track allocations, active resource counts, command buffer submissions, and queue operations to assist developers in identifying resource leaks or performance bottlenecks.

- **Resource Tracking Counters**: Measure active buffers, textures, bind groups, and pipelines currently managed by registries.
- **Submission Metrics**: Track command buffer encoding overhead, validation passes, and GPU submission frequencies.

Sources: `[wgpu-core/src/device/mod.rs]()`

---

## Error Scopes and Validation

WebGPU provides asynchronous error scopes (`push_error_scope` and `pop_error_scope`) to catch out-of-memory, validation, and internal errors without crashing the application. 

- **Validation Errors**: Triggered by invalid API parameter combinations, incompatible descriptor states, or exceeded limits (e.g., `FailedLimit` checks in `[wgpu-core/src/limits.rs:46-73]()`).
- **Out of Memory Errors**: Generated when the underlying graphics backend fails to allocate device memory for resources.
- **Internal Errors**: Unrecoverable backend driver faults or lost device scenarios.

When an error scope catches an error, `wgpu-core` dispatches the error callback asynchronously, isolating failure domains within larger rendering loops.

Sources: `[wgpu-core/src/limits.rs:46-73]()`

---

## GPU-Based Validation and Indirect Validation

For hardware that does not natively support robust bounds checking for indirect commands or storage buffers, `wgpu-core` provides internal GPU-side validation layers.

### Indirect Draw and Dispatch Validation

The `Draw` struct `[wgpu-core/src/indirect_validation/draw.rs:48-58]()` and `Dispatch` struct `[wgpu-core/src/indirect_validation/dispatch.rs:23-31]()` manage device-level resources (compute pipelines, bind group layouts, and metadata buffers) required to validate indirect draw and dispatch arguments on the GPU before execution.

```mermaid
graph TD
    A["wgpu::CommandEncoder"] -->|draw_indirect| B["wgpu-core Indirect Validation"]
    B -->|Allocate Metadata| C["BufferPoolEntry"]
    B -->|Execute Compute Shader| D["validate_draw.wgsl / dispatch shader"]
    D -->|Check Limits & Bounds| E{Valid Args?}
    E -->|Yes| F["Proceed to Native GPU Draw/Dispatch"]
    E -->|No| G["Zero-out Arguments / Report Error"]
```
**Figure 2: Indirect Validation Pipeline Flow (`[wgpu-core/src/indirect_validation/draw.rs:48-172]()`)**

- **Draw Validation**: Uses a compute shader to check vertex counts, index counts, and instance ranges against `Limits` and buffer capacities `[wgpu-core/src/indirect_validation/draw.rs:35-75]()`.
- **Dispatch Validation**: Ensures workgroup sizes and dispatch counts do not exceed `max_compute_workgroups_per_dimension` `[wgpu-core/src/indirect_validation/dispatch.rs:48-75]`.

Sources: `[wgpu-core/src/indirect_validation/draw.rs:1-179]()`, `[wgpu-core/src/indirect_validation/dispatch.rs:1-170]()`

---

## Timestamp Normalization

WebGPU requires GPU timestamps to be reported with a consistent 1GHz period. Since different hardware backends and drivers use varying clock frequencies, `wgpu-core` provides a `TimestampNormalizer` `[wgpu-core/src/timestamp_normalization/mod.rs:73-75]()`.

The normalization is performed via a compute shader `[wgpu-core/src/timestamp_normalization/mod.rs:136]()` that decomposes the hardware-specific timestamp period into a `u32` fraction. The shader evaluates a `u64 * u32` multiplication and bit-shifts the result to achieve the normalized 1ns period `[wgpu-core/src/timestamp_normalization/mod.rs:8-28]()`. If the hardware period is already 1.0ns or automatic normalization is disabled via `InstanceFlags`, the normalizer passes timestamps through without modification `[wgpu-core/src/timestamp_normalization/mod.rs:90-110]()`.

Sources: `[wgpu-core/src/timestamp_normalization/mod.rs:1-178]()`

---

## RenderDoc and Graphics Debuggers Integration

`wgpu` supports frame capture and debugging tools such as RenderDoc through backend-specific hooks and instance configuration flags.

- **Debugging Flags**: Enabling `InstanceFlags::debugging()` `[wgpu-info/src/report.rs:24]()` instructs underlying native backends (Vulkan, DX12, Metal) to enable validation layers, debug marker groups, and object naming.
- **Marker Annotations**: Command encoders accept debug group push/pop and insert marker calls, which map directly to RenderDoc event markers for easy pass identification during captures.

Sources: `[wgpu-info/src/report.rs:20-27]()`

---

## Lock Observation and Deadlock Prevention

`wgpu-core` implements a sophisticated lock ranking system to prevent deadlocks and a diagnostic feature to observe lock acquisition patterns.

### Lock Ranking (Deadlock Prevention)

To prevent circular wait conditions, every internal lock in `wgpu-core` is assigned a `LockRank` `[wgpu-core/src/lock/rank.rs:5-34]()`. A thread is only permitted to acquire a lock if its rank is a valid "follower" of the most recently acquired lock still held by that thread `[wgpu-core/src/lock/rank.rs:40-49]()`.

```mermaid
graph TD
    A[COMMAND_BUFFER_DATA] --> B[DEVICE_SNATCHABLE_LOCK]
    A --> C[DEVICE_USAGE_SCOPES]
    B --> D[DEVICE_COMMAND_INDICES]
    B --> E[BUFFER_MAP_STATE]
    D --> F[QUEUE_PENDING_WRITES]
    D --> G[QUEUE_LIFE_TRACKER]
    F --> H[DEVICE_TRACKERS]
    G --> I[DEVICE_DEFERRED_DESTROY]
```
**Figure 3: Lock Rank Hierarchy (`[wgpu-core/src/lock/rank.rs:107-188]()`)**

When the `wgpu_validate_locks` configuration is enabled, `wgpu-core` uses the `ranked` module `[wgpu-core/src/lock/ranked.rs:1-73]()`. This module uses thread-local storage (`LOCK_STATE`) to track the current `LockState` `[wgpu-core/src/lock/ranked.rs:86-100]()`. The `acquire` function `[wgpu-core/src/lock/ranked.rs:135-159]()` asserts that the `new_rank` bit is contained within the `last_rank.followers` set. If no instrumentation is selected, `wgpu-core` falls back to the `vanilla` module `[wgpu-core/src/lock/vanilla.rs:1-22]()`.

Sources: `[wgpu-core/src/lock/rank.rs:1-188]()`, `[wgpu-core/src/lock/ranked.rs:1-178]`, `[wgpu-core/src/lock/vanilla.rs:1-149]`

### Observe Locks Feature

The `observe_locks` feature allows developers to record actual lock acquisition orders. When enabled via the `observe_locks` feature flag and if the `WGPU_CORE_LOCK_OBSERVE_DIR` environment variable is set, every thread writes a log of its lock activity to a file `[wgpu-core/src/lock/observing.rs:10-21]()`.

The `observing::Mutex` and `observing::RwLock` types wrap `parking_lot` types and call `acquire` and `release` to log the `Location::caller()` and the `LockRank` `[wgpu-core/src/lock/observing.rs:73-80]()`. This data can be processed by a `lock-analyzer` utility to update the `define_lock_ranks!` macro `[wgpu-core/src/lock/rank.rs:52-105]()`.

Sources: `[wgpu-core/src/lock/observing.rs:1-138]()`

---

## Benchmarking Infrastructure

The `benches` crate provides a standardized suite for measuring the performance of various `wgpu` and `naga` operations `[benches/Cargo.toml:1-51]()`.

### Naga Performance Testing

Shader benchmarks measure the time taken for critical compiler stages:
1. **Parsing**: Source text to `naga::Module` `[benches/Cargo.toml:32]()`.
2. **Validation**: Running the `naga::valid::Validator` with specific `Capabilities` and `ValidationFlags` `[naga/tests/naga/snapshots.rs:59-60]()`.
3. **Backend Translation**: Measuring time to emit MSL, HLSL, SPIR-V, or GLSL `[benches/Cargo.toml:35-39]()`.

The benchmarks support `tracy` integration via the `tracy-client` crate for deep profiling when the `tracy` feature is enabled `[benches/Cargo.toml:18-23]()`.

Sources: `[benches/Cargo.toml:1-51]()`, `[naga/tests/naga/snapshots.rs:59-60]()`

---

## Diagnostic Integration Summary

| Feature | Code Entity / Location | Purpose |
| :--- | :--- | :--- |
| **Adapter Info Reports** | `wgpu-info` crate (`[wgpu-info/src/report.rs:11-70]`) | Query hardware limits, texture formats, and features. |
| **Deadlock Check** | `wgpu-core::lock::ranked` (`[wgpu-core/src/lock/rank.rs]`) | Enforce strict lock acquisition order via ranks. |
| **Lock Profiling** | `wgpu-core::lock::observing` (`[wgpu-core/src/lock/observing.rs]`) | Log lock nesting for offline analysis. |
| **Indirect Validation** | `wgpu-core::indirect_validation` (`[wgpu-core/src/indirect_validation/draw.rs]`) | GPU-side bounds checking for indirect draw/dispatch calls. |
| **Timestamp Normalization**| `wgpu-core::timestamp_normalization` (`[wgpu-core/src/timestamp_normalization/mod.rs]`) | Standardize GPU timing queries to a 1GHz period. |
| **Profiling** | `tracy-client` / `profiling` (`[benches/Cargo.toml:18-50]`) | Real-time instrumentation of GPU/CPU events and compiler benchmarks. |

Sources: `[wgpu-info/src/report.rs:1-70]()`, `[wgpu-core/src/lock/rank.rs:1-188]`, `[wgpu-core/src/lock/observing.rs:1-138]`, `[wgpu-core/src/indirect_validation/draw.rs:1-179]`, `[wgpu-core/src/timestamp_normalization/mod.rs:1-178]`, `[benches/Cargo.toml:1-51]()`

---

# Page: WebGPU Conformance Testing

# WebGPU Conformance Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/nextest.toml](.config/nextest.toml)
- [.gitignore](.gitignore)
- [cts_runner/Cargo.toml](cts_runner/Cargo.toml)
- [cts_runner/fail.lst](cts_runner/fail.lst)
- [cts_runner/revision.txt](cts_runner/revision.txt)
- [cts_runner/skip.lst](cts_runner/skip.lst)
- [cts_runner/src/main.rs](cts_runner/src/main.rs)
- [cts_runner/test.lst](cts_runner/test.lst)
- [deno_webgpu/Cargo.toml](deno_webgpu/Cargo.toml)
- [deno_webgpu/device.rs](deno_webgpu/device.rs)
- [player/Cargo.toml](player/Cargo.toml)
- [player/src/lib.rs](player/src/lib.rs)
- [tests/tests/wgpu-gpu/oom.rs](tests/tests/wgpu-gpu/oom.rs)
- [typos.toml](typos.toml)
- [wgpu-core-remote/src/global/device.rs](wgpu-core-remote/src/global/device.rs)
- [wgpu-core/src/device/trace.rs](wgpu-core/src/device/trace.rs)
- [wgpu-core/src/device/trace/record.rs](wgpu-core/src/device/trace/record.rs)
- [wgpu-info/src/tests.rs](wgpu-info/src/tests.rs)
- [wgpu/src/backend/webgpu/webgpu_sys/gen_GpuInternalError.rs](wgpu/src/backend/webgpu/webgpu_sys/gen_GpuInternalError.rs)
- [wgpu/src/backend/webgpu/webgpu_sys/mod.rs](wgpu/src/backend/webgpu/webgpu_sys/mod.rs)
- [wgpu/src/backend/wgpu_core.rs](wgpu/src/backend/wgpu_core.rs)
- [xtask/src/changelog.rs](xtask/src/changelog.rs)
- [xtask/src/cts.rs](xtask/src/cts.rs)
- [xtask/src/main.rs](xtask/src/main.rs)
- [xtask/src/run_wasm.rs](xtask/src/run_wasm.rs)
- [xtask/src/test.rs](xtask/src/test.rs)
- [xtask/src/util.rs](xtask/src/util.rs)
- [xtask/src/vendor_web_sys.rs](xtask/src/vendor_web_sys.rs)

</details>



This document describes how wgpu validates compliance with the WebGPU specification using the official WebGPU Conformance Test Suite (CTS). It covers the test infrastructure, execution mechanisms, test list management, and CI integration.

For information about other testing approaches in wgpu, see [Testing](#6.2). For details on the Deno WebGPU bindings used to execute CTS tests, see [WebGPU Integration](#5.3).

## Purpose and Scope

The WebGPU Conformance Test Suite is the official test suite maintained by the W3C WebGPU working group to validate WebGPU implementations against the specification. The `cts_runner` infrastructure allows wgpu to execute these tests via Deno bindings to `wgpu-core`, ensuring specification compliance across all supported platforms and backends.

Sources: [xtask/src/cts.rs:1-31]()

## CTS Infrastructure Overview

The CTS testing infrastructure consists of several components that work together to check out, build, and execute conformance tests.

Title: "CTS Infrastructure and Data Flow"
```mermaid
graph TB
    subgraph "CTS Repository"
        CTS_REVISION_TXT["cts_runner/revision.txt"] -- "defines" --> CTS_REPO["WebGPU CTS Repository<br/>gpuweb/cts"]
    end
    
    subgraph "Test Management"
        CTS_TEST_LST["cts_runner/test.lst"] -- "default input" --> XTASK_CTS["xtask::cts::run_cts"]
        CTS_FAIL_LST["cts_runner/fail.lst"] -- "documentation" --> CTS_TEST_LST
    end
    
    subgraph "Execution Layer"
        XTASK_CTS -- "clones/checks out" --> CTS_REPO
        XTASK_CTS -- "invokes" --> CTS_RUNNER["cts_runner::main"]
    end
    
    subgraph "WebGPU Implementation"
        CTS_RUNNER -- "executes via Deno" --> CTS_REPO
        CTS_RUNNER -- "calls through" --> DENO_WEBGPU["deno_webgpu::GPUDevice"]
        DENO_WEBGPU -- "uses" --> WGPU_CORE["wgpu-core"]
    end
    
    subgraph "Native Backends"
        WGPU_CORE -- "dispatches" --> DX12["DirectX 12"]
        WGPU_CORE -- "dispatches" --> METAL["Metal"]
        WGPU_CORE -- "dispatches" --> VULKAN["Vulkan"]
    end
```

Sources: [xtask/src/cts.rs:42-52](), [cts_runner/revision.txt:1](), [cts_runner/test.lst:1-15](), [cts_runner/fail.lst:1-14]()

### CTS Repository Management

The CTS is checked out from the official repository at a pinned revision to ensure reproducible test results.

| Component | Path | Purpose |
|-----------|------|---------|
| Git Repository | `https://github.com/gpuweb/cts.git` | Official WebGPU CTS [xtask/src/cts.rs:49]() |
| Revision File | `cts_runner/revision.txt` | Pinned commit SHA [cts_runner/revision.txt:1]() |
| Checkout Location | `cts/` | Local CTS working directory [xtask/src/cts.rs:43]() |

The checkout process in `xtask` supports both shallow and full clones depending on Git version availability.

Title: "CTS Checkout Logic in xtask/src/cts.rs"
```mermaid
flowchart TD
    START["run_cts()"] --> CHECK_EXISTS{"CTS directory exists?"}
    CHECK_EXISTS -->|No| GIT_VERSION{"git_version_at_least(2, 49, 0)?"}
    CHECK_EXISTS -->|Yes| SKIP_CHECK{"--skip-checkout flag?"}
    SKIP_CHECK -->|Yes| RUN["Run tests"]
    SKIP_CHECK -->|No| FETCH["Fetch revision"]
    GIT_VERSION -->|Yes| SHALLOW["Shallow clone --depth=1 --revision"]
    GIT_VERSION -->|No| FULL["Full clone --single-branch"]
    SHALLOW --> CHECKOUT["git checkout pinned revision"]
    FULL --> CHECKOUT
    FETCH --> CHECKOUT
    CHECKOUT --> RUN
```

Sources: [xtask/src/cts.rs:42-52](), [cts_runner/revision.txt:1]()

## Test List Format

Test lists define which CTS tests to execute. Each line specifies a test selector with optional conditional execution directives.

### Test Selector Syntax

Test selectors follow the CTS hierarchical naming scheme. Lines starting with `//` or `#` are ignored [xtask/src/cts.rs:30-31]().

```
[fails-if(backend1,backend2)] test:suite,subsuite,operation:subtest:parameters
```

Example entries from `test.lst`:

```
unittests:*
webgpu:api,operation,adapter,requestAdapter:*
webgpu:api,operation,buffers,createBindGroup:buffer_binding_resource:*
fails-if(vulkan) webgpu:api,operation,command_buffer,copyTextureToTexture:copy_depth_stencil:format="depth16unorm"
fails-if(dx12) webgpu:api,operation,command_buffer,image_copy:offsets_and_sizes:*
```

Sources: [cts_runner/test.lst:1-30]()

### Test Line Components

The `xtask` test line regex parser extracts components using a `RegexBuilder`:

Title: "Test Line Parsing Architecture"
```mermaid
graph LR
    LINE["TestLine"] --> FAILS_IF["fails-if Clause<br/>Optional"]
    LINE --> SELECTOR["selector: OsString<br/>Required"]
    
    FAILS_IF --> BACKENDS["fails_if: Vec<String><br/>vulkan, dx12, metal"]
    SELECTOR --> SUITE["Test Selector<br/>webgpu:api,operation"]
```

The regex pattern used in `xtask/src/cts.rs`:
`r#"(?:fails-if\s*\(\s*(?<fails_if>\w+(?:,\w+)*?)\s*\)\s+)?(?<selector>.*)"#` [xtask/src/cts.rs:186-192]()

Sources: [xtask/src/cts.rs:54-58](), [xtask/src/cts.rs:186-192]()

### Backend-Specific Test Skipping

The `fails-if` directive allows tests to be conditionally skipped based on the backend being tested. The directive accepts comma-separated backend names. Backend specification is provided via the `--backend` flag to `xtask cts` [xtask/src/cts.rs:103](). If no backend is specified, all `fails-if` conditions are ignored, and a warning is logged [xtask/src/cts.rs:146-149]().

Sources: [xtask/src/cts.rs:103-108](), [xtask/src/cts.rs:146-149]()

### fail.lst — Known Failures

`cts_runner/fail.lst` catalogs tests that are currently not expected to pass. This file serves as a progress-tracking document for validation and shader conformance.

| Feature | Description |
|---------|-------------|
| **Percentages** | Portion of subtests passing (e.g., `// 21%`) [cts_runner/fail.lst:6]() |
| **`***`** | Intermittent or platform-dependent failures [cts_runner/fail.lst:7]() |
| **Issue Links** | Links to tracking issues (e.g., `https://github.com/gfx-rs/wgpu/issues/7881`) [cts_runner/fail.lst:28]() |
| **Sorting** | Enforced to be sorted by `lst_files_are_sorted` integration test [cts_runner/fail.lst:12-13]() |

Sources: [cts_runner/fail.lst:1-13](), [cts_runner/fail.lst:14-69]()

## CTS Runner Bootstrap Process

The `cts_runner` binary initializes a Deno JavaScript runtime with a custom environment expected by the CTS.

### Deno Runtime Initialization

The `cts_runner` entry point registers standard Deno extensions (`deno_webgpu`, `deno_web`, `deno_console`, etc.) and a local extension for bootstrapping.

Key Deno Ops registered in `cts_runner`:
- `op_exit`: Terminates the process with a specific exit code.
- `op_read_file_sync`: Synchronous file access for loading CTS fixtures.
- `op_write_file_sync`: Synchronous file writing for reporting.

Sources: [cts_runner/src/main.rs:1-100]()

### JavaScript Global Environment

The `cts_runner` bootstraps the V8 environment by calling a `bootstrap` function in JavaScript with configuration including command line arguments and backend settings.

Title: "WebGPU Bootstrap Entity Mapping"
```mermaid
graph TD
    JS_GLOBAL["globalThis"] --> JS_RUNTIME["JsRuntime::new"]
    JS_RUNTIME --> BOOTSTRAP_JS["bootstrap.js"]
    BOOTSTRAP_JS --> JS_GLOBAL
    JS_GLOBAL --> GPU_OBJ["navigator.gpu"]
    
    subgraph "Code Entity Integration"
        GPU_OBJ --> DENO_WEBGPU["deno_webgpu::GPUDevice"]
        DENO_WEBGPU --> WGPU_CORE["wgpu_core::device::Device"]
    end
```

Sources: [cts_runner/src/main.rs:1-100](), [deno_webgpu/device.rs:47-50]()

## Running CTS Tests

### Command-Line Interface

The `xtask cts` command provides the primary interface for running conformance tests:

```bash
# Run default test list from cts_runner/test.lst
cargo xtask cts

# Run specific test selector with backend check
cargo xtask cts --backend vulkan 'webgpu:api,operation,command_buffer,basic:*'

# Run with regex filter
cargo xtask cts --filter 'compute_pipeline'

# Run in release mode with coverage
cargo xtask cts --release --llvm-cov --backend metal
```

Sources: [xtask/src/cts.rs:3-32]()

### Test Execution Flow

Title: "CTS Execution Logic in xtask::cts::run_cts"
```mermaid
sequenceDiagram
    participant X as "xtask::cts::run_cts"
    participant R as "cts_runner"
    participant D as "deno_core::JsRuntime"
    participant W as "deno_webgpu::GPUDevice"
    
    X->>X: Read test.lst / parse selectors
    X->>X: Apply --backend and --filter
    loop For each Selector
        X->>R: cargo run --bin cts_runner -- <Selector>
        R->>D: JsRuntime::new(options)
        D->>W: WebGPU API Call (create_buffer, create_texture)
        W-->>D: Result / GPUError
        D->>R: op_exit(code)
        R-->>X: Process Exit Code
    end
```

Sources: [xtask/src/cts.rs:66-110](), [deno_webgpu/device.rs:184-192]()

### Backend Environment Configuration

On Windows, the runner defaults to using `dynamicdxc` for the DX12 compiler unless the `DENO_WEBGPU_DX12_COMPILER` environment variable is set [xtask/src/cts.rs:151-167](). Additionally, `cts_runner` enables strict WebGPU compliance by default.

Sources: [xtask/src/cts.rs:151-167]()

## Deno WebGPU Integration

The `deno_webgpu` crate implements the WebGPU API for Deno, acting as the bridge between the CTS JavaScript environment and `wgpu-core`.

### Resource and Implementation

`deno_webgpu` depends on `wgpu-core` and `wgpu-types`, exposing types such as `GPUDevice` which wraps `wgpu_core::device::Device` [deno_webgpu/device.rs:47-48]() and `wgpu_core::instance::Adapter` [deno_webgpu/device.rs:49](). Methods like `create_buffer` [deno_webgpu/device.rs:158-211]() and `create_texture` [deno_webgpu/device.rs:213-220]() translate WebIDL descriptors into `wgpu_core` structures and invoke backend operations, returning appropriate JavaScript errors or success objects.

Sources: [deno_webgpu/device.rs:45-50](), [deno_webgpu/device.rs:158-220]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/other.md](.github/ISSUE_TEMPLATE/other.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/changelog.yml](.github/workflows/changelog.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cts.yml](.github/workflows/cts.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/generate.yml](.github/workflows/generate.yml)
- [.github/workflows/lazy.yml](.github/workflows/lazy.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/shaders.yml](.github/workflows/shaders.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [docs/release-checklist.md](docs/release-checklist.md)
- [docs/testing.md](docs/testing.md)
- [renovate.json](renovate.json)
- [taplo.toml](taplo.toml)

</details>



This page provides an introduction to the development environment, tooling, and processes for contributing to the `wgpu` repository. It covers the high-level architecture of the build workspace, minimum supported Rust versions (MSRV), task automation, and links to detailed child pages for CI/CD, testing, build systems, and contribution guidelines.

For detailed information, refer to the child pages:
- [CI/CD Pipeline](#6.1) — GitHub Actions workflows, composite install actions, environment variables, and MSRV policies.
- [Testing](#6.2) — The `gpu_test` harness, integration tests, validation tests, compilation tests, and `cargo xtask test`.
- [Contributing Guidelines](#6.3) — Issue templates, PR workflow, review checklists, release checklists, and project governance.
- [Build System and Workspace](#6.4) — Cargo workspace layout, feature flags, build scripts, `xtask` automation commands, and `deny.toml` policies.

---

## Repository Structure and Workspace Overview

The `wgpu` repository is organized as a Cargo workspace containing multiple interdependent crates. The core graphics library is partitioned into distinct layers, ranging from the public API down to the hardware abstraction layer and shader compiler.

| Crate | Path | Purpose |
|-------|------|---------|
| `wgpu` | `wgpu/` | Public Rust API surface [README.md:8-10]() |
| `wgpu-core` | `wgpu-core/` | Core implementation, state tracking, and validation [.github/workflows/ci.yml:26-28]() |
| `wgpu-hal` | `wgpu-hal/` | Unsafe hardware abstraction layer [.github/workflows/ci.yml:26-28]() |
| `wgpu-types` | `wgpu-types/` | Shared types, limits, and feature flags [.github/workflows/ci.yml:26-28]() |
| `naga` | `naga/` | Shader compiler and validator [.github/workflows/ci.yml:26-28]() |
| `xtask` | `xtask/` | Development task automation and build tools [.github/workflows/cts.yml:176-176]() |

For details on workspace configuration and feature flags, see [Build System and Workspace](#6.4).

Sources: [.github/workflows/ci.yml:25-31](), [.github/workflows/cts.yml:175-177](), [README.md:8-10]()

---

## Development Environment Setup

Setting up a local development environment for `wgpu` requires matching the toolchain versions and installing necessary graphics SDKs.

### MSRV Policy

`wgpu` enforces a tiered Minimum Supported Rust Version (MSRV) policy to balance modern tooling benefits with downstream consumer requirements (such as Firefox and Servo):

| Component | MSRV | Environment Variable | Description |
|-----------|------|---------------------|-------------|
| `wgpu` | **1.87** | `WGPU_MSRV` | Aligned with Servo's MSRV requirements [README.md:109-121]() |
| `wgpu-core`, `wgpu-hal`, `wgpu-types`, `naga` | **1.87** | `CORE_MSRV` | Aligned with Firefox nightly requirements [.github/workflows/ci.yml:26-28](), [README.md:110-110]() |
| Repository Infrastructure (`xtask`, tests) | **1.93** | `REPO_MSRV` | Uses modern Rust features for tooling [.github/workflows/ci.yml:23-23]() |

Sources: [.github/workflows/ci.yml:22-29](), [README.md:98-113]()

### Essential Development Tools

Contributors need the following tools installed locally:
- **Rust Toolchain**: Managed automatically via `rustup` and `rust-toolchain.toml` [CONTRIBUTING.md:105-108]().
- **Vulkan SDK**: Required for Vulkan validation layers and `naga` testing [CONTRIBUTING.md:110-111]().
- **Shader Compilers**: `dxc` and `fxc` for HLSL validation on Windows [README.md:88-88]().
- **Tombi**: For maintaining TOML file formatting [CONTRIBUTING.md:109-109]().

Sources: [CONTRIBUTING.md:101-112](), [README.md:88-88]()

---

## Development Tools and Task Runner

The repository uses `cargo xtask` as a unified task runner for cross-platform automation, testing, and shader validation.

```mermaid
graph TD
    subgraph "xtask Commands"
        A[run-wasm]
        B[cts]
        C[validate]
    end

    subgraph "Workflows"
        PUBLISH_WF[.github/workflows/publish.yml]
        CTS_WF[.github/workflows/cts.yml]
        SHADERS_WF[.github/workflows/shaders.yml]
    end

    PUBLISH_WF -- "invokes" --> A
    CTS_WF -- "invokes" --> B
    SHADERS_WF -- "invokes" --> C

    A -- "Builds" --> "cargo build --target wasm32-unknown-unknown"
    B -- "Executes" --> "cts_runner"
    C -- "Runs" --> "External Validators"
```

Sources: [.github/workflows/publish.yml:67-68](), [.github/workflows/cts.yml:175-177](), [.github/workflows/shaders.yml:67-70]()

Common automation commands include:
```bash
# Run WebGPU conformance tests with backend filtering
cargo xtask cts --backend dx12 --filter 'webgpu:api,validation,*'

# Build WASM examples for local verification
cargo xtask run-wasm --no-serve

# Validate Naga shaders for MSL or HLSL
cd naga && cargo xtask validate msl
cd naga && cargo xtask validate hlsl dxc
```

Sources: [.github/workflows/publish.yml:67-68](), [.github/workflows/cts.yml:175-177](), [.github/workflows/shaders.yml:67-70]()

---

## CI/CD Pipeline Overview

The `wgpu` project uses GitHub Actions for continuous integration, multi-platform testing, shader verification, and documentation deployment. 

For full details on workflow configurations, composite actions, and environment variables, see [CI/CD Pipeline](#6.1).

Sources: [.github/workflows/ci.yml:1-50](), [.github/workflows/shaders.yml:1-30]()

---

## Testing Infrastructure

Testing spans unit tests, integration tests via the `gpu_test` harness, validation test suites, and shader round-trip conversion checks.

For detailed information on test categories and execution commands, see [Testing](#6.2).

Sources: [docs/testing.md]()

---

## Contribution Process

Contributions are welcomed via GitHub pull requests. Contributors should adhere to the project governance model and review checklists.

For detailed guidelines on filing issues, structuring PRs, and review expectations, see [Contributing Guidelines](#6.3).

Sources: [CONTRIBUTING.md:1-36](), [.github/pull_request_template.md:31-42]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/install-agility-sdk/action.yml](.github/actions/install-agility-sdk/action.yml)
- [.github/actions/install-dxc/action.yml](.github/actions/install-dxc/action.yml)
- [.github/actions/install-mesa/action.yml](.github/actions/install-mesa/action.yml)
- [.github/actions/install-vulkan-sdk/action.yml](.github/actions/install-vulkan-sdk/action.yml)
- [.github/actions/install-warp/action.yml](.github/actions/install-warp/action.yml)
- [.github/workflows/changelog.yml](.github/workflows/changelog.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cts.yml](.github/workflows/cts.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/generate.yml](.github/workflows/generate.yml)
- [.github/workflows/lazy.yml](.github/workflows/lazy.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/shaders.yml](.github/workflows/shaders.yml)
- [README.md](README.md)
- [naga/tests/out/spv/wgsl-functions-optimized-by-capability.spvasm.glsl](naga/tests/out/spv/wgsl-functions-optimized-by-capability.spvasm.glsl)
- [naga/tests/out/spv/wgsl-functions-optimized-by-version.spvasm.glsl](naga/tests/out/spv/wgsl-functions-optimized-by-version.spvasm.glsl)
- [naga/tests/out/spv/wgsl-functions-unoptimized.spvasm.glsl](naga/tests/out/spv/wgsl-functions-unoptimized.spvasm.glsl)
- [naga/tests/out/spv/wgsl-functions.spvasm.glsl](naga/tests/out/spv/wgsl-functions.spvasm.glsl)
- [naga/tests/out/spv/wgsl-operators.spvasm.glsl](naga/tests/out/spv/wgsl-operators.spvasm.glsl)
- [renovate.json](renovate.json)
- [rust-toolchain.toml](rust-toolchain.toml)
- [wgpu-hal/src/dx12/device_creation.rs](wgpu-hal/src/dx12/device_creation.rs)
- [xtask/src/install_agility_sdk.rs](xtask/src/install_agility_sdk.rs)
- [xtask/src/install_warp.rs](xtask/src/install_warp.rs)

</details>



This page documents the Continuous Integration and Continuous Deployment (CI/CD) infrastructure for the `wgpu` repository. It covers the GitHub Actions workflows, platform testing matrix, composite install actions for graphics drivers and tooling, custom `xtask` build operations, environment variables, and Minimum Supported Rust Version (MSRV) policies.

## Overview

The `wgpu` CI/CD system uses **GitHub Actions** as its primary automation platform, orchestrated extensively through the custom `xtask` build tool. The pipeline validates cross-platform compilation, runs conformance tests, validates shaders, generates documentation, and deploys examples to GitHub Pages.

Key characteristics:
- **Multi-platform testing**: Windows, macOS, Linux across x86_64, aarch64, mobile, and WASM targets [.github/workflows/ci.yml:85-214]().
- **Multiple test categories**: Clippy checks, unit/integration tests, WebGPU CTS, shader validation, and template generation [.github/workflows/ci.yml:73-217](), [.github/workflows/cts.yml:40-187](), [.github/workflows/shaders.yml:21-140](), [.github/workflows/generate.yml:30-125]().
- **MSRV enforcement**: Separate MSRVs for core crates (`CORE_MSRV`: 1.87), wgpu itself (`WGPU_MSRV`: 1.87), and repository infrastructure (`REPO_MSRV`: 1.93) [.github/workflows/ci.yml:23-28]().
- **Automatic cancellation**: In-progress jobs are cancelled on PR updates to ensure fast turnaround times [.github/workflows/ci.yml:55-57]().

Sources: [.github/workflows/ci.yml:1-217](), [.github/workflows/cts.yml:1-187](), [.github/workflows/shaders.yml:1-140]()

## GitHub Actions Workflow Architecture

The repository employs specialized workflow files to decouple concerns across the development lifecycle.

### Core Workflows

```mermaid
graph TD
    subgraph "Workflows"
        CI["ci.yml<br/>[.github/workflows/ci.yml:1-217]()"]
        CTS["cts.yml<br/>[.github/workflows/cts.yml:1-187]()"]
        SHADERS["shaders.yml<br/>[.github/workflows/shaders.yml:1-140]()"]
        GEN["generate.yml<br/>[.github/workflows/generate.yml:1-125]()"]
        DOCS["docs.yml<br/>[.github/workflows/docs.yml:1-77]()"]
        PUB["publish.yml<br/>[.github/workflows/publish.yml:1-76]()"]
        LAZY["lazy.yml<br/>[.github/workflows/lazy.yml:1-171]()"]
        CHG["changelog.yml<br/>[.github/workflows/changelog.yml:1-55]()"]
    end

    subgraph "Target Operations"
        T_CLIPPY["Clippy Matrix & Build Checks<br/>[.github/workflows/ci.yml:73-217]()"]
        T_CTS["WebGPU CTS & Coverage<br/>[.github/workflows/cts.yml:40-187]()"]
        T_VAL["Naga Shader Validation<br/>[.github/workflows/shaders.yml:21-140]()"]
        T_GEN["Standalone Examples Check<br/>[.github/workflows/generate.yml:30-125]()"]
        T_DOC["API Docs Generation<br/>[.github/workflows/docs.yml:28-77]()"]
        T_PUB["WASM Examples Deployment<br/>[.github/workflows/publish.yml:26-76]()"]
        T_LAZY["Extended Shader Suites<br/>[.github/workflows/lazy.yml:26-171]()"]
        T_CHG["Changelog Verification<br/>[.github/workflows/changelog.yml:35-55]()"]
    end

    CI --> T_CLIPPY
    CTS --> T_CTS
    SHADERS --> T_VAL
    GEN --> T_GEN
    DOCS --> T_DOC
    PUB --> T_PUB
    LAZY --> T_LAZY
    CHG --> T_CHG
```

**Figure 1: GitHub Actions Workflow Architecture**

- **Main CI (`ci.yml`)**: Runs `Clippy` and build checks across a diverse matrix of over 20 targets, including desktop OSes, mobile runtimes, and WebAssembly flavors [.github/workflows/ci.yml:73-217]().
- **CTS (`cts.yml`)**: Executes WebGPU Conformance Test Suite suites (`API Operation`, `API Validation`, `Other`) via `cargo xtask cts` and uploads code coverage via `cargo-llvm-cov` [.github/workflows/cts.yml:40-187]().
- **Shaders (`shaders.yml`)**: Validates `naga` shader compilation against native backend compilers (`dxc`, `fxc`, `xcrun`, `spirv-val`, `glslangValidator`) [.github/workflows/shaders.yml:21-140]().
- **Cargo Generate (`generate.yml`)**: Discovers standalone examples under `examples/standalone/` and verifies they build successfully against the repository MSRV [.github/workflows/generate.yml:30-125]().
- **Changelog (`changelog.yml`)**: Runs `cargo xtask changelog` to ensure PR changes properly modify `CHANGELOG.md` [.github/workflows/changelog.yml:35-55]().

Sources: [.github/workflows/ci.yml:73-217](), [.github/workflows/cts.yml:40-187](), [.github/workflows/shaders.yml:21-140](), [.github/workflows/generate.yml:30-125](), [.github/workflows/changelog.yml:35-55]()

## Composite Install Actions

To set up complex graphics toolchains and software rasterizers across runners, `wgpu` uses reusable GitHub composite actions located under `.github/actions/`.

- **Mesa (`.github/actions/install-mesa/action.yml`)**: Installs llvmpipe Mesa drivers on Linux and Windows runners (.github/actions/install-mesa/action.yml:1-76). On Linux, it generates a custom Vulkan installable client driver (`icd.json`) pointing to `libvulkan_lvp.so` and sets environment variables like `VK_DRIVER_FILES` and `LD_LIBRARY_PATH` [.github/actions/install-mesa/action.yml:35-51](). On Windows, it extracts release binaries and configures `GALLIUM_DRIVER=llvmpipe` [.github/actions/install-mesa/action.yml:53-76]().
- **DXC & Agility SDK (`.github/actions/install-dxc/` and `install-agility-sdk/`)**: Installs Microsoft DirectX Shader Compiler binaries required for robust HLSL compilation and DX12 execution.
- **WARP (`.github/actions/install-warp/`)**: Installs Windows Advanced Rasterization Platform for software-based DX12 testing.
- **Vulkan SDK (`.github/actions/install-vulkan-sdk/`)**: Configures the LunarG Vulkan SDK for SPIR-V tooling (`spirv-val`, `spirv-as`, `glslangValidator`).

Sources: [.github/actions/install-mesa/action.yml:1-76]()

## Platform Coverage Matrix

The `check` job validates code across three support tiers [.github/workflows/ci.yml:83-214]().

```mermaid
graph LR
    subgraph "Tier 1 Platforms"
        T1_WIN["Windows x86_64<br/>windows-2022"]
        T1_MAC_X64["macOS x86_64<br/>macos-14"]
        T1_MAC_ARM["macOS aarch64<br/>macos-14"]
        T1_LIN_X64["Linux x86_64<br/>ubuntu-24.04"]
        T1_LIN_ARM["Linux aarch64<br/>ubuntu-24.04"]
    end
    
    subgraph "Tier 2 Platforms"
        T2_WIN_ARM["Windows aarch64"]
        T2_IOS["iOS aarch64"]
        T2_ANDROID["Android (aarch64, ARMv7, x86_64)"]
        T2_WASM["WebAssembly (Wasm32, Emscripten, Core 1.0)"]
        T2_BSD["FreeBSD/NetBSD x86_64"]
        T2_OHOS["OpenHarmony aarch64"]
        T2_PPC32["Linux ppc32"]
    end
    
    subgraph "Tier 3 Platforms"
        T3_VISION["VisionOS aarch64"]
        T3_WASM64["WebAssembly 64-bit"]
    end
    
    REPO_MSRV["REPO_MSRV: 1.93"] --> T1_WIN
    REPO_MSRV --> T1_MAC_X64
    REPO_MSRV --> T2_IOS
    REPO_MSRV --> T2_OHOS
    REPO_MSRV --> T2_PPC32
    RUSTC_BOOTSTRAP["RUSTC_BOOTSTRAP=1"] --> T3_VISION
    RUSTC_BOOTSTRAP --> T3_WASM64
```

**Figure 2: Platform Tier Distribution**

Sources: [.github/workflows/ci.yml:85-214](), [.github/workflows/ci.yml:23-28]()

## Shader Validation Data Flow

The `naga-xtask` tool coordinates validation by mapping shader snapshots to platform-specific compilers [naga/xtask/src/validate.rs:18-67]().

```mermaid
graph TD
    subgraph "GitHub Actions Workflows"
        W_WIN["shaders.yml<br/>[.github/workflows/shaders.yml:21-70]()"]
        W_MAC["shaders.yml<br/>[.github/workflows/shaders.yml:71-103]()"]
        W_LIN["shaders.yml<br/>[.github/workflows/shaders.yml:104-140]()"]
    end

    subgraph "Code Entity Space: naga-xtask"
        V_HLSL["validate_hlsl<br/>[naga/xtask/src/validate.rs:18-67]()"]
        V_MSL["validate_metal<br/>[naga/xtask/src/validate.rs:73-77]()"]
        V_SPV["validate_spirv<br/>[naga/xtask/src/validate.rs:86-89]()"]
        V_GLSL["validate_glsl<br/>[naga/xtask/src/validate.rs:91-100]()"]
        V_WGSL["validate_wgsl<br/>[naga/xtask/src/validate.rs:111-120]()"]
    end

    subgraph "External Validators"
        DXC["dxc.exe"]
        FXC["fxc.exe"]
        XCRUN["xcrun"]
        SPV_VAL["spirv-val"]
        GLSLANG["glslangValidator"]
        NAGA_CLI["naga-cli"]
    end

    W_WIN --> V_HLSL
    W_MAC --> V_MSL
    W_LIN --> V_SPV
    W_LIN --> V_GLSL
    W_LIN --> V_WGSL

    V_HLSL --> DXC
    V_HLSL --> FXC
    V_MSL --> XCRUN
    V_SPV --> SPV_VAL
    V_GLSL --> GLSLANG
    V_WGSL --> NAGA_CLI
```

**Figure 3: Shader Validation Pipeline**

Sources: [.github/workflows/shaders.yml:21-140](), [naga/xtask/src/validate.rs:18-120]()

## Environment Variables and MSRV Policies

The CI system relies on standardized environment variables and strict MSRV policies defined across workflow configuration files.

| Variable | Scope / File | Value | Purpose |
|----------|-------------|-------|---------|
| `REPO_MSRV` | `ci.yml`, `cts.yml`, `docs.yml`, `changelog.yml` | `1.93` | Minimum Supported Rust Version for infrastructure and examples [.github/workflows/ci.yml:23](), [.github/workflows/cts.yml:18]() |
| `WGPU_MSRV` | `ci.yml`, `generate.yml` | `1.87` | MSRV for the `wgpu` crate itself [.github/workflows/ci.yml:25](), [.github/workflows/generate.yml:19]() |
| `CORE_MSRV` | `ci.yml` | `1.87` | MSRV for `wgpu-core`, `wgpu-hal`, `wgpu-sync`, and `wgpu-types` to ensure Firefox compatibility [.github/workflows/ci.yml:28]() |
| `WGPU_DX12_COMPILER` | `ci.yml` | `dxc` | Selects DX12 shader compiler (`dxc` or `fxc`) [.github/workflows/ci.yml:50]() |
| `WGPU_CI` | `ci.yml` | `true` | Identifies active CI environment execution [.github/workflows/ci.yml:43]() |
| `DENO_WEBGPU_BACKEND` | `cts.yml` | Matrix (`vulkan`, `metal`, `dx12`) | Sets backend for `cts_runner` tests [.github/workflows/cts.yml:171]() |

Sources: [.github/workflows/ci.yml:23-50](), [.github/workflows/cts.yml:18-171](), [.github/workflows/generate.yml:19]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benches/benches/wgpu-benchmark/computepass.rs](benches/benches/wgpu-benchmark/computepass.rs)
- [examples/features/src/big_compute_buffers/tests.rs](examples/features/src/big_compute_buffers/tests.rs)
- [tests/Cargo.toml](tests/Cargo.toml)
- [tests/src/config.rs](tests/src/config.rs)
- [tests/src/copy_texture_to_buffer.wgsl](tests/src/copy_texture_to_buffer.wgsl)
- [tests/src/expectations.rs](tests/src/expectations.rs)
- [tests/src/image.rs](tests/src/image.rs)
- [tests/src/lib.rs](tests/src/lib.rs)
- [tests/src/native.rs](tests/src/native.rs)
- [tests/src/report.rs](tests/src/report.rs)
- [tests/src/run.rs](tests/src/run.rs)
- [tests/tests/wgpu-gpu/bind_groups.rs](tests/tests/wgpu-gpu/bind_groups.rs)
- [tests/tests/wgpu-gpu/binding_array/buffers.rs](tests/tests/wgpu-gpu/binding_array/buffers.rs)
- [tests/tests/wgpu-gpu/binding_array/sampled_textures.rs](tests/tests/wgpu-gpu/binding_array/sampled_textures.rs)
- [tests/tests/wgpu-gpu/binding_array/samplers.rs](tests/tests/wgpu-gpu/binding_array/samplers.rs)
- [tests/tests/wgpu-gpu/binding_array/storage_textures.rs](tests/tests/wgpu-gpu/binding_array/storage_textures.rs)
- [tests/tests/wgpu-gpu/buffer.rs](tests/tests/wgpu-gpu/buffer.rs)
- [tests/tests/wgpu-gpu/clip_distances.rs](tests/tests/wgpu-gpu/clip_distances.rs)
- [tests/tests/wgpu-gpu/compute_pass_ownership.rs](tests/tests/wgpu-gpu/compute_pass_ownership.rs)
- [tests/tests/wgpu-gpu/device.rs](tests/tests/wgpu-gpu/device.rs)
- [tests/tests/wgpu-gpu/draw_index.rs](tests/tests/wgpu-gpu/draw_index.rs)
- [tests/tests/wgpu-gpu/life_cycle.rs](tests/tests/wgpu-gpu/life_cycle.rs)
- [tests/tests/wgpu-gpu/main.rs](tests/tests/wgpu-gpu/main.rs)
- [tests/tests/wgpu-gpu/multiview/mod.rs](tests/tests/wgpu-gpu/multiview/mod.rs)
- [tests/tests/wgpu-gpu/naga_capabilities.rs](tests/tests/wgpu-gpu/naga_capabilities.rs)
- [tests/tests/wgpu-gpu/oob_indexing.rs](tests/tests/wgpu-gpu/oob_indexing.rs)
- [tests/tests/wgpu-gpu/per_vertex/mod.rs](tests/tests/wgpu-gpu/per_vertex/mod.rs)
- [tests/tests/wgpu-gpu/planar_texture/mod.rs](tests/tests/wgpu-gpu/planar_texture/mod.rs)
- [tests/tests/wgpu-gpu/regression/issue_10038.rs](tests/tests/wgpu-gpu/regression/issue_10038.rs)
- [tests/tests/wgpu-gpu/regression/issue_4024.rs](tests/tests/wgpu-gpu/regression/issue_4024.rs)
- [tests/tests/wgpu-gpu/regression/issue_6827.rs](tests/tests/wgpu-gpu/regression/issue_6827.rs)
- [tests/tests/wgpu-gpu/render_pass_ownership.rs](tests/tests/wgpu-gpu/render_pass_ownership.rs)
- [tests/tests/wgpu-gpu/samplers.rs](tests/tests/wgpu-gpu/samplers.rs)
- [tests/tests/wgpu-gpu/shader/array_size_overrides.rs](tests/tests/wgpu-gpu/shader/array_size_overrides.rs)
- [tests/tests/wgpu-gpu/shader/zero_init_workgroup_mem.rs](tests/tests/wgpu-gpu/shader/zero_init_workgroup_mem.rs)
- [tests/tests/wgpu-gpu/subgroup_operations/mod.rs](tests/tests/wgpu-gpu/subgroup_operations/mod.rs)
- [tests/tests/wgpu-gpu/vertex_formats/mod.rs](tests/tests/wgpu-gpu/vertex_formats/mod.rs)
- [tests/tests/wgpu-gpu/write_texture.rs](tests/tests/wgpu-gpu/write_texture.rs)
- [tests/tests/wgpu-gpu/zero_init.rs](tests/tests/wgpu-gpu/zero_init.rs)
- [tests/tests/wgpu-validation/api/device.rs](tests/tests/wgpu-validation/api/device.rs)
- [tests/tests/wgpu-validation/api/error_scopes.rs](tests/tests/wgpu-validation/api/error_scopes.rs)
- [tests/tests/wgpu-validation/api/mesh_shader.rs](tests/tests/wgpu-validation/api/mesh_shader.rs)
- [tests/tests/wgpu-validation/api/mod.rs](tests/tests/wgpu-validation/api/mod.rs)
- [tests/tests/wgpu-validation/api/ray_tracing_pipeline.rs](tests/tests/wgpu-validation/api/ray_tracing_pipeline.rs)
- [tests/tests/wgpu-validation/api/render_pipeline.rs](tests/tests/wgpu-validation/api/render_pipeline.rs)
- [tests/tests/wgpu-validation/api/texture.rs](tests/tests/wgpu-validation/api/texture.rs)

</details>



This page documents the testing infrastructure used across the `wgpu` workspace. The repository employs a multi-layered testing strategy encompassing integration tests on real hardware via the `gpu_test` harness, validation tests, compilation checks, dependency tree constraints, visual regression comparisons, and WebGPU Conformance Test Suite (CTS) execution.

Sources: [tests/Cargo.toml:1-59](), [tests/src/lib.rs:1-28]()

## Test Suite Architecture & Orchestration

The testing infrastructure is orchestrated primarily through `cargo xtask` subcommands, which manage environment setup, software renderers, hardware discovery (via `.gpuconfig`), and external tool execution before invoking test runners like `cargo-nextest` or wasm runtimes.

Title: Testing Data Flow and Orchestration
```mermaid
graph TD
    subgraph "Orchestration"
        XT_TEST["xtask::test::run_tests"]
        XT_CTS["xtask::cts::run_cts"]
        XT_WASM["xtask::test_wasm::run_wasm_tests"]
    end

    subgraph "GPU Harness [tests/src/lib.rs]"
        GPU_MAIN["gpu_test_main!"]
        GPU_EXEC["execute_test"]
        GPU_PARAMS["TestParameters"]
        GPU_IMG["compare_image_output"]
    end

    subgraph "External Runners"
        NEXTEST["cargo-nextest"]
        DENO["Deno [cts_runner]"]
    end

    subgraph "Validation & Snapshots"
        TRYBUILD["trybuild [wgpu-compile]"]
        WGPU_TRACE["wgpu_trace [noop backend]"]
        DEP_TEST["wgpu-dependency"]
    end

    XT_TEST --> NEXTEST
    XT_WASM --> NEXTEST
    NEXTEST --> GPU_MAIN
    GPU_MAIN --> GPU_EXEC
    GPU_EXEC --> GPU_IMG
    
    XT_CTS --> DENO
    
    NEXTEST --> TRYBUILD
    NEXTEST --> WGPU_TRACE
    NEXTEST --> DEP_TEST
```
Sources: [tests/Cargo.toml:14-33](), [tests/src/lib.rs:118-146](), [tests/src/run.rs:32-132]()

## GPU Integration Tests (`wgpu-test`)

The `wgpu-test` crate located in `tests/` provides a custom integration test harness. It drives tests across physical and software adapters using structured configurations.

### The `gpu_test` Macro and Initialization
Tests are declared as static configurations using the `#[apply(gpu_test!)]` attribute macro, which wraps test items and infers test names from their identifiers [tests/src/lib.rs:153-170](). 

When executed via `cargo-nextest` or native trial runners [tests/src/native.rs:81-87](), `execute_test` [tests/src/run.rs:32-132]() initializes the adapter according to `TestParameters`, instantiates a logical `Device` and `Queue`, and wraps them in a `TestingContext` [tests/src/run.rs:76-85]().

### Validation Helpers
The harness exposes helper functions in `tests/src/lib.rs` to verify that invalid sequences trigger expected validation errors or pass successfully:
- `fail`: Pushes a `wgpu::ErrorFilter::Validation` error scope, executes a callback, and asserts that a validation error matching an optional substring is popped [tests/src/lib.rs:37-61]().
- `valid`: Asserts that a block executes without any validation errors [tests/src/lib.rs:63-76]().
- `fail_if`: Conditionally invokes either `fail` or `valid` based on a boolean parameter [tests/src/lib.rs:78-91]().
- `did_fail` / `did_oom`: Inspects error scopes returning a boolean status along with the callback result [tests/src/lib.rs:107-115]().

Sources: [tests/src/lib.rs:37-115](), [tests/src/run.rs:32-132](), [tests/src/native.rs:81-87]()

## Image Comparison and FLIP

Visual regression testing is handled via `nv-flip` integration within `tests/src/image.rs`. Rendered frame buffers are read back and compared against reference PNG files.

| Feature | Implementation Details | Code Pointer |
| :--- | :--- | :--- |
| **Comparison Metric** | Per-pixel error map and weighted histogram evaluation via `nv_flip::FlipPool` | [tests/src/image.rs:100-118]() |
| **Criteria Types** | `ComparisonType::Mean(f32)` or `ComparisonType::Percentile { percentile, threshold }` | [tests/src/image.rs:111-118]() |
| **Artifact Output**| Writes `*-actual.png` and `*-difference.png` next to reference images on failure | [tests/src/image.rs:186-199]() |

Sources: [tests/src/image.rs:100-199]()

## Specialized Test Categories

### Trace Tests (`wgpu_trace`)
Tests located in `tests/tests/wgpu_trace` record API call traces via `wgpu-core` tracing infrastructure and replay them against backends, often targeting the `noop` backend to ensure serialization and state tracking correctness without hardware dependency [tests/Cargo.toml:27-28]().

### Validation Tests (`wgpu-validation`)
The `wgpu-validation` test suite targets strict enforcement of state tracking, bind group layouts, resource binding limits, and pipeline state constraints implemented in `wgpu-core` [tests/Cargo.toml:30-32]().

### Compile Tests (`wgpu-compile`)
Leverages the `trybuild` crate to execute compile-fail tests, ensuring that API misuse (such as lifetime violations or un-sendable types crossing thread boundaries) is rejected at compile time [tests/Cargo.toml:14-16](), [tests/Cargo.toml:87-87]().

### Dependency Tests (`wgpu-dependency`)
Ensures that workspace crate boundaries and dependency graphs adhere to strict layering constraints, preventing lower-level crates from inadvertently depending on high-level features [tests/Cargo.toml:18-20]().

### WebGPU CTS
The WebGPU Conformance Test Suite is driven via `cargo xtask cts`, checking out pinned revisions from `cts_runner/revision.txt` and executing them through `deno_webgpu`.

Sources: [tests/Cargo.toml:14-32]()

## Running Tests Locally

Test execution is standardized through `cargo xtask` or direct cargo/nextest invocations:

```bash
# Run all GPU integration tests across available adapters
cargo xtask test

# Run WebAssembly tests in a browser or headless runner
cargo xtask test-wasm

# Run tests using the noop backend (useful for Miri or minimal environments)
WGPU_GPU_TESTS_USE_NOOP_BACKEND=1 cargo test --test wgpu-gpu
```

Sources: [tests/src/init.rs:80-90](), [tests/src/native.rs:97-127]()

## Code Entity Mapping

Title: Testing Framework Entity Association
```mermaid
classDiagram
    class GpuTestInitializer {
        <<type>>
        Fn() -> GpuTestConfiguration
    }
    class GpuTestConfiguration {
        +String name
        +TestParameters params
        +Option~BoxFuture~ test
        +run_async(Closure) GpuTestConfiguration
        +run_sync(Closure) GpuTestConfiguration
    }
    class TestParameters {
        +Features required_features
        +Limits required_limits
        +Vec~FailureCase~ expected_failures
        +enable_noop() TestParameters
    }
    class FailureCase {
        +Option~Backends~ backends
        +Option~u32~ vendor
        +Option~str~ adapter
        +Vec~FailureReason~ reasons
        +always() FailureCase
        +webgl2() FailureCase
    }
    class TestingContext {
        +Instance instance
        +Adapter adapter
        +Device device
        +Queue queue
    }

    GpuTestConfiguration "1" *-- "1" TestParameters
    TestParameters "1" *-- "many" FailureCase
    GpuTestConfiguration ..> TestingContext : passes into
    GpuTestInitializer ..> GpuTestConfiguration : instantiates
```
Sources: [tests/src/config.rs:1-50](), [tests/src/params.rs:1-30](), [tests/src/expectations.rs:40-150](), [tests/src/run.rs:16-26]()

Title: Harness Execution and Validation Functions
```mermaid
classDiagram
    class execute_test {
        +execute_test(AdapterReport, GpuTestConfiguration, TestInfo)
    }
    class NativeTest {
        +from_configuration(GpuTestConfiguration, AdapterReport, usize) NativeTest
        +into_trial() libtest_mimic::Trial
    }
    class ValidationHelpers {
        +fail(Device, FnOnce, Option~str~) T
        +valid(Device, FnOnce) T
        +fail_if(Device, bool, FnOnce, Option~str~) T
        +did_fail(Device, FnOnce) tuple
    }

    execute_test ..> TestingContext : constructs
    NativeTest ..> execute_test : invokes in future
    ValidationHelpers ..> wgpu_Device : pushes error scope
```
Sources: [tests/src/run.rs:32-132](), [tests/src/native.rs:17-87](), [tests/src/lib.rs:37-115]()

Sources: [tests/Cargo.toml:1-59](), [tests/src/lib.rs:1-175](), [tests/src/run.rs:1-132](), [tests/src/native.rs:1-152](), [tests/src/image.rs:1-199](), [tests/src/expectations.rs:1-199]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/other.md](.github/ISSUE_TEMPLATE/other.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [SECURITY.md](SECURITY.md)
- [docs/release-checklist.md](docs/release-checklist.md)
- [docs/testing.md](docs/testing.md)
- [taplo.toml](taplo.toml)

</details>



This page documents the contribution process for the `wgpu` repository, covering issue templates, pull request workflows, review and release checklists, testing infrastructure (`docs/testing.md`), governance structures, and the project's code of conduct.

## Welcome and Community Governance

The `wgpu` project is an open-source set of libraries providing a safe, portable, and performant graphics API implementing WebGPU in Rust [GOVERNANCE.md:1-8](). Community contributions are vital to its mission. Before contributing, please review our governing principles and code of conduct:
*   **Governance (`GOVERNANCE.md`)**: Outlines project goals (correctness, portability, performance, and experimentation platform) and decision-making structures [GOVERNance.md:10-28]() rooted in meritocracy [GOVERNANCE.md:43-46]().
*   **Code of Conduct (`CODE_OF_CONDUCT.md`)**: Establishes community standards, pledge requirements, and moderation policies across official venues [CODE_OF_CONDUCT.md:5-39]().
*   **Communication**: Community discussions take place on the Matrix channel `wgpu:matrix.org` [CONTRIBUTING.md:41](), the Rust Gamedev Discord `#wgpu` channel [CONTRIBUTING.md:54](), and GitHub issues [CONTRIBUTING.md:59](). Public maintainership meetings are held weekly [CONTRIBUTING.md:73-81]().

Sources: [CONTRIBUTING.md:1-90](), [GOVERNANCE.md:1-55](), [CODE_OF_CONDUCT.md:1-39]()

## Filing Issues

To keep issues actionable, the project utilizes strict issue templates and disables blank issues via configuration [.github/ISSUE_TEMPLATE/config.yml:1]().

### Bug Reports and Feature Requests
*   **Bug Reports**: File using [.github/ISSUE_TEMPLATE/bug_report.md](), providing a clear description, reproduction steps, expected vs. observed behavior, platform details, and diagnostic assets (validation logs or API traces) [.github/ISSUE_TEMPLATE/bug_report.md:12-27]().
*   **Feature Requests**: File using [.github/ISSUE_TEMPLATE/feature_request.md](), describing the problem, proposed solution, and alternatives considered [.github/ISSUE_TEMPLATE/feature_request.md:9-19]().

```mermaid
graph TD
    A["User discovers bug or feature need"] --> B{Is blank issue allowed?}
    B -- "No (.github/ISSUE_TEMPLATE/config.yml)" --> C["Select Template"]
    C --> D["Bug Report (.github/ISSUE_TEMPLATE/bug_report.md)"]
    C --> E["Feature Request (.github/ISSUE_TEMPLATE/feature_request.md)"]
    C --> F["Other (.github/ISSUE_TEMPLATE/other.md)"]
    D --> G["Submit with Repro Steps & Platform Info"]
    E --> G
    F --> G
    G --> H["Maintainer Triage & Milestone Assignment"]

    subgraph "Code Entities"
        Config[".github/ISSUE_TEMPLATE/config.yml"]
        Bug[".github/ISSUE_TEMPLATE/bug_report.md"]
        Feature[".github/ISSUE_TEMPLATE/feature_request.md"]
        Other[".github/ISSUE_TEMPLATE/other.md"]
    end

    B -.-> Config
    D -.-> Bug
    E -.-> Feature
    F -.-> Other
```
Title: "Issue Filing Workflow"

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-27](), [.github/ISSUE_TEMPLATE/config.yml:1-5](), [.github/ISSUE_TEMPLATE/other.md:1-7](), [.github/ISSUE_TEMPLATE/feature_request.md:1-19]()

## Development Environment and Testing

Setting up a development environment requires specific tooling:
*   **Rust Toolchain**: Matches the version in `rust-toolchain.toml` [CONTRIBUTING.md:105-108]().
*   **Tombi**: Formats TOML configuration files (`taplo.toml`) [CONTRIBUTING.md:109]().
*   **Vulkan SDK**: Provides validation layers and SPIR-V tools for testing [CONTRIBUTING.md:110-111]().

### Testing Infrastructure (`docs/testing.md`)
The repository includes comprehensive test suites managed via `cargo xtask test` [docs/testing.md:19]() and executed using `cargo-nextest` [docs/testing.md:14]():
*   **Example Tests**: Located in `examples/features`, validating examples using image comparison [docs/testing.md:68-83]().
*   **Naga Tests**: Snapshot, WGSL error, validation, and SPIR-V capability tests inside `naga/tests/` [docs/testing.md:87-148]().
*   **wgpu Tests**: Compile tests (`trybuild`), dependency tree checks, and GPU integration tests under `tests/` [docs/testing.md:164-185]().

Sources: [CONTRIBUTING.md:101-131](), [docs/testing.md:1-186](), [taplo.toml:1-2]()

## Pull Request Process

Modifications must be submitted via Pull Requests referencing the template in `.github/pull_request_template.md` [.github/pull_request_template.md:1-42]().

### PR Checklist and Review Flow
Contributors must verify safety, validation gates, minimal commit scoping, and changelog updates [.github/pull_request_template.md:31-42](). Reviewers use `docs/review-checklist.md` during evaluation [CONTRIBUTING.md:28]().

```mermaid
graph TD
    A["Create Branch in Fork"] --> B["Implement Changes & Test via cargo xtask test"]
    B --> C["Open Pull Request using .github/pull_request_template.md"]
    C --> D["Maintainer Assignment during Weekly Meeting"]
    D --> E["Code Review against docs/review-checklist.md"]
    E --> F{Changes Requested?}
    F -- "Yes" --> G["Address Comments & Re-request Review"]
    G --> E
    F -- "No" --> H["Merge to trunk"]

    subgraph "Code Entities"
        PRTemplate[".github/pull_request_template.md"]
        ReviewChecklist["docs/review-checklist.md"]
        XtaskTest["xtask/src/main.rs"]
    end

    C -.-> PRTemplate
    E -.-> ReviewChecklist
    B -.-> XtaskTest
```
Title: "Pull Request Lifecycle"

Sources: [.github/pull_request_template.md:1-42](), [CONTRIBUTING.md:71-81](), [docs/testing.md:19-20]()

## Release Process (`docs/release-checklist.md`)

The `@gfx-rs/wgpu` team manages releases on a strict 12-week major cycle [docs/release-checklist.md:5, 9-11]().

*   **Major Releases**: Involve bumping versions in the root `Cargo.toml`, updating standalone examples, validating with `cargo publish --dry-run --workspace --all-features --exclude deno_webgpu`, and executing workspace publication [docs/release-checklist.md:26-45]().
*   **Patch Releases**: Handle critical compilation bugs by cherry-picking commits labeled `PR: needs back-porting` onto release branches [docs/release-checklist.md:7, 69-71]().

Sources: [docs/release-checklist.md:1-88]()

## Security Policy (`SECURITY.md`)

Because `wgpu` provides WebGPU access to arbitrary web content (e.g., in Firefox), strict safety guarantees are enforced [SECURITY.md:8-18]().
*   **Vulnerability Definition**: Any failure preventing memory unsafety, sandbox escapes, or data leaks under API misuse is treated as a high-severity vulnerability [SECURITY.md:12-32]().
*   **Reporting**: Security reports must be filed through Mozilla's Bugzilla under `Core :: Graphics :: WebGPU` with security groups enabled [SECURITY.md:64-74]().

Sources: [SECURITY.md:1-81]()

---

# Page: Build System and Workspace

# Build System and Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/nextest.toml](.config/nextest.toml)
- [.deny.toml](.deny.toml)
- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [cts_runner/revision.txt](cts_runner/revision.txt)
- [naga-cli/Cargo.toml](naga-cli/Cargo.toml)
- [naga/Cargo.toml](naga/Cargo.toml)
- [naga/fuzz/Cargo.toml](naga/fuzz/Cargo.toml)
- [tests/tests/wgpu-gpu/oom.rs](tests/tests/wgpu-gpu/oom.rs)
- [typos.toml](typos.toml)
- [wgpu-core/Cargo.toml](wgpu-core/Cargo.toml)
- [wgpu-core/build.rs](wgpu-core/build.rs)
- [wgpu-core/platform-deps/apple/Cargo.toml](wgpu-core/platform-deps/apple/Cargo.toml)
- [wgpu-core/platform-deps/emscripten/Cargo.toml](wgpu-core/platform-deps/emscripten/Cargo.toml)
- [wgpu-core/platform-deps/linux-android-bsd/Cargo.toml](wgpu-core/platform-deps/linux-android-bsd/Cargo.toml)
- [wgpu-core/platform-deps/wasm/Cargo.toml](wgpu-core/platform-deps/wasm/Cargo.toml)
- [wgpu-core/platform-deps/windows/Cargo.toml](wgpu-core/platform-deps/windows/Cargo.toml)
- [wgpu-core/src/validation.rs](wgpu-core/src/validation.rs)
- [wgpu-hal/Cargo.toml](wgpu-hal/Cargo.toml)
- [wgpu-hal/build.rs](wgpu-hal/build.rs)
- [wgpu-info/src/tests.rs](wgpu-info/src/tests.rs)
- [wgpu-types/Cargo.toml](wgpu-types/Cargo.toml)
- [wgpu/Cargo.toml](wgpu/Cargo.toml)
- [wgpu/build.rs](wgpu/build.rs)
- [wgpu/src/backend/webgpu/webgpu_sys/gen_GpuInternalError.rs](wgpu/src/backend/webgpu/webgpu_sys/gen_GpuInternalError.rs)
- [wgpu/src/backend/webgpu/webgpu_sys/mod.rs](wgpu/src/backend/webgpu/webgpu_sys/mod.rs)
- [xtask/src/changelog.rs](xtask/src/changelog.rs)
- [xtask/src/cts.rs](xtask/src/cts.rs)
- [xtask/src/main.rs](xtask/src/main.rs)
- [xtask/src/run_wasm.rs](xtask/src/run_wasm.rs)
- [xtask/src/test.rs](xtask/src/test.rs)
- [xtask/src/util.rs](xtask/src/util.rs)
- [xtask/src/vendor_web_sys.rs](xtask/src/vendor_web_sys.rs)

</details>



This document describes the Cargo workspace structure, feature flag system, platform-dependent crate separation, dependency management strategy via `.deny.toml`, build automation via `xtask`, and the project's MSRV requirements.

---

## Workspace Organization

The `wgpu` repository is organized as a Cargo workspace using resolver version 3 [Cargo.toml:1-2](). The workspace contains 31 members [Cargo.toml:3-33](), ranging from public API crates to internal hardware abstraction layers, platform-deps helpers, and specialized tools.

### Workspace Members and Structure

The workspace differentiates between standard library crates, platform-specific dependency shims, and testing/automation tools.

Title: Workspace Dependency Flow
```mermaid
graph TD
    subgraph "PublicAPI&Types"
        WGPU["wgpu"]
        WGT["wgpu-types"]
    end

    subgraph "ImplementationLayers"
        WGC["wgpu-core"]
        HAL["wgpu-hal"]
        BRIDGE["wgpu-naga-bridge"]
    end

    subgraph "ShaderTooling"
        NAGA["naga"]
        NTYPES["naga-types"]
    end

    subgraph "PlatformAdapters"
        WCD_WIN["wgpu-core-deps-windows"]
        WCD_APPLE["wgpu-core-deps-apple"]
        WCD_WASM["wgpu-core-deps-wasm"]
        WCD_LINUX["wgpu-core-deps-linux-android-bsd"]
        WCD_EMSCRIPTEN["wgpu-core-deps-emscripten"]
    end

    subgraph "Automation&Testing"
        XTASK["xtask"]
        CTS["cts_runner"]
        PLAYER["player"]
        INFO["wgpu-info"]
    end

    WGPU --> WGC
    WGC --> HAL
    WGC --> BRIDGE
    HAL --> BRIDGE
    BRIDGE --> NAGA
    WGC --> WCD_WIN
    WGC --> WCD_APPLE
    WGC --> WCD_LINUX
    WGC --> WCD_WASM
    WGC --> WCD_EMSCRIPTEN
    NAGA --> NTYPES
```

**Sources:** [Cargo.toml:1-33](), [Cargo.toml:110-117]()

### Common Workspace Configuration

Shared metadata for all crates is defined in the root `[workspace.package]` section [Cargo.toml:73-80]():

| Field | Value | Purpose |
| :--- | :--- | :--- |
| `edition` | `2021` | Rust edition for the entire workspace [Cargo.toml:74]() |
| `version` | `30.0.0` | Synchronized version across workspace crates [Cargo.toml:80]() |
| `rust-version` | `1.93` | Default workspace MSRV [Cargo.toml:75]() |
| `license` | `MIT OR Apache-2.0` | Dual-licensing strategy [Cargo.toml:77]() |

**Sources:** [Cargo.toml:73-80]()

---

## Dependency Management and Policies (`deny.toml`)

The workspace uses centralized dependency management via `[workspace.dependencies]` to ensure version consistency across crates [Cargo.toml:82-203]().

### License and Ban Policies (`.deny.toml`)

The project enforces strict dependency policies using `cargo-deny` via `.deny.toml`.

*   **Bans**: Multiple versions of the same crate are generally denied to prevent bloat, with specific exceptions for crates like `rustc-hash` (v1.1.0) or specific minor version divergences in `hashbrown` [.deny.toml:10-24]().
*   **Advisories**: Specific advisories are ignored, such as for the `bincode` crate used in tests/tools [.deny.toml:28-33]().
*   **Licenses**: Only permissive licenses are allowed, including `Apache-2.0`, `BSD-2-Clause`, `BSD-3-Clause`, `ISC`, `MIT`, `Unicode-3.0`, and `Zlib` [.deny.toml:35-44]().
*   **Sources**: Unknown registries and git dependencies without explicit `rev` specifiers are denied [.deny.toml:47-50]().

**Sources:** [.deny.toml:1-53]()

---

## Feature Flag System Across Crates

Features are layered across crates to provide fine-grained control over backend support, shader languages, and debugging tools.

### Backend and Platform Features

Backend selection is coordinated between `wgpu`, `wgpu-core`, and `wgpu-hal`.

| Feature | Crates Involved | Description |
| :--- | :--- | :--- |
| `vulkan` | `wgpu`, `wgpu-core`, `wgpu-hal` | Enables Vulkan backend on Windows, Linux, and Android [wgpu/Cargo.toml:55](), [wgpu-core/Cargo.toml:136](), [wgpu-hal/Cargo.toml:91](). |
| `metal` | `wgpu`, `wgpu-core`, `wgpu-hal` | Enables Metal backend on macOS and iOS [wgpu/Cargo.toml:52](), [wgpu-core/Cargo.toml:133](), [wgpu-hal/Cargo.toml:73](). |
| `dx12` | `wgpu`, `wgpu-core`, `wgpu-hal` | Enables DX12 backend on Windows [wgpu/Cargo.toml:50](), [wgpu-core/Cargo.toml:131](), [wgpu-hal/Cargo.toml:139](). |
| `gles` | `wgpu`, `wgpu-core`, `wgpu-hal` | Enables OpenGL/GLES backend [wgpu/Cargo.toml:58](), [wgpu-core/Cargo.toml:140](), [wgpu-hal/Cargo.toml:114](). |
| `webgl` | `wgpu-core`, `wgpu-hal` | Enables WebGL backend on Emscripten/WASM [wgpu/Cargo.toml:84](), [wgpu-core/Cargo.toml:147]() |
| `angle` | `wgpu-core`, `wgpu-hal` | Enables OpenGL backend via ANGLE on macOS [wgpu/Cargo.toml:78](), [wgpu-core/Cargo.toml:149]() |
| `vulkan-portability` | `wgpu`, `wgpu-core`, `wgpu-hal` | Enables Vulkan portability backend on macOS [wgpu/Cargo.toml:81](), [wgpu-core/Cargo.toml:151]() |

**Sources:** [wgpu/Cargo.toml:35-104](), [wgpu-hal/Cargo.toml:45-167](), [wgpu-core/Cargo.toml:37-164]()

### Shader Language Features

`wgpu` supports multiple shader input and output languages through Naga integration.

*   **`wgsl`**: Enables WGSL shader input parsing [wgpu/Cargo.toml:117](), [wgpu-core/Cargo.toml:90]()
*   **`spirv`**: Enables SPIR-V shader input parsing [wgpu/Cargo.toml:111](), [wgpu-core/Cargo.toml:96]()
*   **`glsl`**: Enables GLSL shader input parsing [wgpu/Cargo.toml:114](), [wgpu-core/Cargo.toml:93]()
*   **`hlsl-out`**: Enables HLSL code generation backend in Naga [wgpu-hal/Cargo.toml:150]()
*   **`msl-out`**: Enables MSL code generation backend in Naga [wgpu-hal/Cargo.toml:75]()

**Sources:** [wgpu/Cargo.toml:111-122](), [naga/Cargo.toml:21-73]()

---

## Build Scripts and Platform-Deps Architecture

The interaction of features between `wgpu-core` and `wgpu-hal` requires platform-specific shims (`platform-deps/*`) to handle feature unification correctly without complicating conditional dependencies in root crates [wgpu-hal/Cargo.toml:50-70]().

*   **Platform-Deps Crates**: `wgpu-core-deps-linux-android-bsd` [Cargo.toml:112](), `wgpu-core-deps-windows` [Cargo.toml:113](), `wgpu-core-deps-apple` [Cargo.toml:114](), `wgpu-core-deps-wasm` [Cargo.toml:115](), and `wgpu-core-deps-emscripten` [Cargo.toml:116]() are conditionally included depending on target architecture and vendor configuration [wgpu-core/Cargo.toml:169-183]().
*   **Build Scripts (`build.rs`)**: Crates such as `wgpu-hal` use `build.rs` to handle native library linking and optional features like static DXC linking (`static-dxc`) [wgpu-hal/Cargo.toml:173](). Other crates use `cfg_aliases` to manage compile-time target feature checks.

**Sources:** [wgpu-hal/Cargo.toml:50-70](), [wgpu-core/Cargo.toml:126-183]()

---

## Build Automation (`xtask`)

The workspace includes a custom build automation tool located in the `xtask` directory, following the `cargo xtask` pattern.

Title: xtask Command Dispatch
```mermaid
graph TD
    USER([User]) --> XTASK_BIN["cargo xtask"]
    XTASK_BIN --> CTS["xtask::cts::run_cts"]
    XTASK_BIN --> TEST["xtask::test::run_tests"]
    XTASK_BIN --> RUN_WASM["xtask::run_wasm::run_wasm"]
    XTASK_BIN --> TEST_WASM["xtask::run_wasm::run_wasm_tests"]
    XTASK_BIN --> VENDOR["xtask::vendor_web_sys::vendor_web_sys"]
    XTASK_BIN --> CHANGELOG["xtask::changelog::check_changelog"]

    subgraph "Naga Validation"
        NAGA_XTASK["cargo xtask -p naga-xtask"]
        NAGA_XTASK --> NVALIDATE["validate::validate"]
    end
```

*   **`cts`**: Invokes `xtask::cts::run_cts` [xtask/src/cts.rs:66]() to execute the WebGPU Conformance Test Suite. It checks out the CTS revision specified in `cts_runner/revision.txt` [xtask/src/cts.rs:46]() and applies backend-specific test failure filters.
*   **`test`**: Orchestrates wgpu GPU integration tests [xtask/src/main.rs:58]().
*   **`run-wasm`**: Builds and runs web examples [xtask/src/main.rs:51]().
*   **`changelog`**: Audits and generates changelog entries [xtask/src/main.rs:85]().

**Sources:** [xtask/src/main.rs:20-126](), [xtask/src/cts.rs:42-53]()

---

## MSRV (Minimum Supported Rust Version)

The project maintains a tiered MSRV policy. While the root workspace specifies an MSRV for modern tooling, individual library crates maintain slightly older MSRVs to allow downstream consumers (such as Firefox) flexibility in compiler upgrades.

| Crate | MSRV | Source Reference |
| :--- | :--- | :--- |
| **Workspace** | `1.93` | [Cargo.toml:75]() |
| **`wgpu`** | `1.87.0` | [wgpu/Cargo.toml:17]() |
| **`wgpu-core`** | `1.87` | [wgpu-core/Cargo.toml:15]() |
| **`wgpu-hal`** | `1.87` | [wgpu-hal/Cargo.toml:15]() |
| **`naga`** | `1.87` | [naga/Cargo.toml:16]() |
| **`wgpu-types`** | `1.87` | [wgpu-types/Cargo.toml:15]() |

**Sources:** [Cargo.toml:75](), [wgpu/Cargo.toml:13-17](), [wgpu-core/Cargo.toml:11-15](), [wgpu-hal/Cargo.toml:11-15](), [naga/Cargo.toml:12-16](), [wgpu-types/Cargo.toml:11-15]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [naga/src/diagnostic_filter.rs](naga/src/diagnostic_filter.rs)
- [naga/src/front/wgsl/error.rs](naga/src/front/wgsl/error.rs)
- [naga/src/front/wgsl/lower/construction.rs](naga/src/front/wgsl/lower/construction.rs)
- [naga/src/front/wgsl/lower/conversion.rs](naga/src/front/wgsl/lower/conversion.rs)
- [naga/src/front/wgsl/lower/mod.rs](naga/src/front/wgsl/lower/mod.rs)
- [naga/src/front/wgsl/mod.rs](naga/src/front/wgsl/mod.rs)
- [naga/src/front/wgsl/parse/ast.rs](naga/src/front/wgsl/parse/ast.rs)
- [naga/src/front/wgsl/parse/directive/enable_extension.rs](naga/src/front/wgsl/parse/directive/enable_extension.rs)
- [naga/src/front/wgsl/parse/lexer.rs](naga/src/front/wgsl/parse/lexer.rs)
- [naga/src/front/wgsl/parse/mod.rs](naga/src/front/wgsl/parse/mod.rs)
- [naga/src/front/wgsl/tests.rs](naga/src/front/wgsl/tests.rs)
- [naga/src/proc/constant_evaluator.rs](naga/src/proc/constant_evaluator.rs)
- [naga/src/proc/type_methods.rs](naga/src/proc/type_methods.rs)
- [naga/src/valid/compose.rs](naga/src/valid/compose.rs)
- [naga/tests/naga/validation.rs](naga/tests/naga/validation.rs)
- [naga/tests/naga/wgsl_errors.rs](naga/tests/naga/wgsl_errors.rs)
- [wgpu-core/src/binding_model.rs](wgpu-core/src/binding_model.rs)
- [wgpu-core/src/command/bundle.rs](wgpu-core/src/command/bundle.rs)
- [wgpu-core/src/command/clear.rs](wgpu-core/src/command/clear.rs)
- [wgpu-core/src/command/compute.rs](wgpu-core/src/command/compute.rs)
- [wgpu-core/src/command/draw.rs](wgpu-core/src/command/draw.rs)
- [wgpu-core/src/command/mod.rs](wgpu-core/src/command/mod.rs)
- [wgpu-core/src/command/query.rs](wgpu-core/src/command/query.rs)
- [wgpu-core/src/command/render.rs](wgpu-core/src/command/render.rs)
- [wgpu-core/src/command/transfer.rs](wgpu-core/src/command/transfer.rs)
- [wgpu-core/src/conv.rs](wgpu-core/src/conv.rs)
- [wgpu-core/src/device/life.rs](wgpu-core/src/device/life.rs)
- [wgpu-core/src/device/mod.rs](wgpu-core/src/device/mod.rs)
- [wgpu-core/src/device/queue.rs](wgpu-core/src/device/queue.rs)
- [wgpu-core/src/device/resource.rs](wgpu-core/src/device/resource.rs)
- [wgpu-core/src/instance.rs](wgpu-core/src/instance.rs)
- [wgpu-core/src/lib.rs](wgpu-core/src/lib.rs)
- [wgpu-core/src/pipeline.rs](wgpu-core/src/pipeline.rs)
- [wgpu-core/src/resource.rs](wgpu-core/src/resource.rs)
- [wgpu-core/src/track/buffer.rs](wgpu-core/src/track/buffer.rs)
- [wgpu-core/src/track/metadata.rs](wgpu-core/src/track/metadata.rs)
- [wgpu-core/src/track/mod.rs](wgpu-core/src/track/mod.rs)
- [wgpu-core/src/track/stateless.rs](wgpu-core/src/track/stateless.rs)
- [wgpu-core/src/track/texture.rs](wgpu-core/src/track/texture.rs)
- [wgpu-hal/examples/halmark/main.rs](wgpu-hal/examples/halmark/main.rs)
- [wgpu-hal/examples/ray-traced-triangle/main.rs](wgpu-hal/examples/ray-traced-triangle/main.rs)
- [wgpu-hal/src/lib.rs](wgpu-hal/src/lib.rs)
- [wgpu-hal/src/vulkan/adapter.rs](wgpu-hal/src/vulkan/adapter.rs)
- [wgpu-hal/src/vulkan/command.rs](wgpu-hal/src/vulkan/command.rs)
- [wgpu-hal/src/vulkan/conv.rs](wgpu-hal/src/vulkan/conv.rs)
- [wgpu-hal/src/vulkan/device.rs](wgpu-hal/src/vulkan/device.rs)
- [wgpu-hal/src/vulkan/instance.rs](wgpu-hal/src/vulkan/instance.rs)
- [wgpu-hal/src/vulkan/mod.rs](wgpu-hal/src/vulkan/mod.rs)
- [wgpu-types/src/lib.rs](wgpu-types/src/lib.rs)
- [wgpu/src/lib.rs](wgpu/src/lib.rs)

</details>



This glossary defines codebase-specific terms, jargon, and abbreviations used throughout the `wgpu` ecosystem. It covers the public API, internal core logic, hardware abstraction layer (HAL), and the Naga shader compiler.

## Core Architecture Terms

### Instance
The entry point for a `wgpu` application. It is used to create surfaces and enumerate adapters.
*   **wgpu API:** `wgpu::Instance` [wgpu/src/lib.rs:11-12]()
*   **wgpu-core:** `wgpu_core::instance::Instance` [wgpu-core/src/instance.rs:90-121]()
*   **wgpu-hal:** `wgpu_hal::Instance` trait [wgpu-core/src/instance.rs:189-191]()

### Adapter
A handle to a physical graphics/compute device (e.g., an integrated or discrete GPU).
*   **wgpu API:** `wgpu::Adapter` [wgpu/src/lib.rs:11-12]()
*   **wgpu-core:** `wgpu_core::instance::Adapter` [wgpu-core/src/device/resource.rs:47-47]()
*   **wgpu-hal:** `wgpu_hal::Adapter` trait [wgpu-hal/src/vulkan/adapter.rs:41-43]()

### Device
A logical connection to an `Adapter`. This is the primary object used to create resources (buffers, textures, pipelines).
*   **wgpu API:** `wgpu::Device` [wgpu/src/lib.rs:11-12]()
*   **wgpu-core:** `wgpu_core::device::resource::Device` [wgpu-core/src/device/resource.rs:31-31]()
*   **wgpu-hal:** `wgpu_hal::Device` trait [wgpu-hal/src/vulkan/device.rs:1-5]()

### Queue
The execution context for GPU commands. It is used to submit command buffers and perform write operations to buffers/textures.
*   **wgpu API:** `wgpu::Queue` [wgpu/src/lib.rs:102-105]()
*   **wgpu-core:** `wgpu_core::device::queue::Queue` [wgpu-core/src/device/queue.rs:49-56]()
*   **wgpu-hal:** `wgpu_hal::Queue` trait [wgpu-hal/src/vulkan/adapter.rs:7-9]()

Sources: [wgpu/src/lib.rs:11-105](), [wgpu-core/src/instance.rs:90-121](), [wgpu-core/src/device/resource.rs:31-47](), [wgpu-core/src/device/queue.rs:49-56](), [wgpu-hal/src/vulkan/adapter.rs:7-43]()

## System Mapping: Natural Language to Code Entities

The following diagram maps high-level system concepts to the specific structs and traits used in the implementation layers, bridging natural language descriptions to code identifiers.

**Architecture Mapping Diagram**
```mermaid
graph TD
    subgraph "PublicAPI"
        W_INST["wgpu::Instance"]
        W_ADAPTER["wgpu::Adapter"]
        W_DEV["wgpu::Device"]
        W_QUE["wgpu::Queue"]
    end

    subgraph "InternalCore"
        C_INST["wgpu_core::instance::Instance"]
        C_ADAPTER["wgpu_core::instance::Adapter"]
        C_DEV["wgpu_core::device::resource::Device"]
        C_QUE["wgpu_core::device::queue::Queue"]
        C_TRACK["wgpu_core::track::Tracker"]
    end

    subgraph "HardwareAbstraction"
        H_API["wgpu_hal::Api"]
        H_INST_TRAIT["wgpu_hal::Instance"]
        H_ADAPTER_TRAIT["wgpu_hal::Adapter"]
        H_DEV_TRAIT["wgpu_hal::Device"]
        H_QUE_TRAIT["wgpu_hal::Queue"]
    end

    W_INST --> C_INST
    W_ADAPTER --> C_ADAPTER
    W_DEV --> C_DEV
    W_QUE --> C_QUE
    
    C_INST --> C_ADAPTER
    C_ADAPTER --> C_DEV
    C_DEV --> C_QUE
    C_DEV --> C_TRACK

    C_INST --> H_INST_TRAIT
    C_ADAPTER --> H_ADAPTER_TRAIT
    C_DEV --> H_DEV_TRAIT
    C_QUE --> H_QUE_TRAIT
    
    H_INST_TRAIT --> H_API
    H_ADAPTER_TRAIT --> H_API
    H_DEV_TRAIT --> H_API
    H_QUE_TRAIT --> H_API
```
Sources: [wgpu/src/lib.rs:11-12](), [wgpu-core/src/instance.rs:90-121](), [wgpu-core/src/device/resource.rs:31-31](), [wgpu-core/src/device/queue.rs:49-56](), [wgpu-hal/src/lib.rs:1-10]()

## wgpu-core Internals

### SnatchLock / Snatchable
A synchronization primitive used to manage resources that can be "snatched" (destroyed or invalidated) while other parts of the system might hold references to them. This is critical for handling `destroy()` calls on buffers and textures.
*   **Implementation:** `wgpu_core::snatch::SnatchLock` and `SnatchGuard` [wgpu-core/src/resource.rs:31-31]()
*   **Usage:** Used in `Queue` to protect resources during surface presentation [wgpu-core/src/device/queue.rs:131-134]()

### Tracker
The system responsible for maintaining the state of resources (e.g., buffer usages, texture layouts) and generating the necessary synchronization barriers for the HAL.
*   **Implementation:** `wgpu_core::track::Tracker` [wgpu-core/src/device/resource.rs:59-60]()
*   **Specific Trackers:** `BufferTracker` [wgpu-core/src/track/buffer.rs:1-10](), `TextureTracker` [wgpu-core/src/track/texture.rs:1-10]()
*   **Stateless Tracker:** `StatelessTracker` for lifetime management [wgpu-core/src/track/stateless.rs:1-10]()

### LifeTracker
Manages the lifecycle of GPU resources and user-provided closures. It tracks which resources are "in-flight" on the GPU and ensures they are not dropped until the GPU has finished processing the commands that reference them.
*   **Implementation:** `wgpu_core::device::life::LifetimeTracker` [wgpu-core/src/device/life.rs:1-10]()
*   **Location:** Owned by the `Queue` [wgpu-core/src/device/queue.rs:52-56]()

Sources: [wgpu-core/src/resource.rs:31-31](), [wgpu-core/src/device/queue.rs:52-134](), [wgpu-core/src/device/resource.rs:59-60](), [wgpu-core/src/device/life.rs:1-10]()

## Naga (Shader Compiler) Terms

### Naga IR / Module
The intermediate representation used by Naga to represent a shader. It consists of arenas for types, constants, and functions.
*   **Implementation:** `naga::Module` [CHANGELOG.md:1-15]()

### WGSL Frontend
The component that parses WebGPU Shading Language (WGSL) into Naga IR.
*   **Lexer:** `naga::front::wgsl::parse::lexer::Lexer` [wgpu/src/lib.rs:141-147]()
*   **Parser:** `naga::front::wgsl::parse::Parser` [wgpu/src/lib.rs:141-147]()
*   **Lowerer:** `naga::front::wgsl::lower::Lowerer` [wgpu/src/lib.rs:141-147]()

### Validator
The component that ensures a Naga IR module is valid according to the WebGPU specification and hardware capabilities.
*   **Implementation:** `naga::valid::Validator` [wgpu/src/lib.rs:141-147]()

**Shader Compilation Data Flow Diagram**
```mermaid
graph LR
    subgraph "NagaFrontendSpace"
        WGSL_SRC["wgsl_source"]
        WGSL_LEX["naga::front::wgsl::parse::lexer::Lexer"]
        WGSL_PAR["naga::front::wgsl::parse::Parser"]
    end

    subgraph "NagaCoreSpace"
        NAGA_IR["naga::Module"]
        NAGA_VALID["naga::valid::Validator"]
    end

    subgraph "NagaBackendSpace"
        MSL_OUT["naga::back::msl::Writer"]
        HLSL_OUT["naga::back::hlsl::Writer"]
        SPV_OUT["naga::back::spv::Writer"]
    end

    WGSL_SRC --> WGSL_LEX
    WGSL_LEX --> WGSL_PAR
    WGSL_PAR --> NAGA_IR
    NAGA_IR --> NAGA_VALID
    NAGA_VALID --> MSL_OUT
    NAGA_VALID --> HLSL_OUT
    NAGA_VALID --> SPV_OUT
```
Sources: [wgpu/src/lib.rs:141-147](), [CHANGELOG.md:1-15]()

## Hardware Abstraction Layer (HAL) Jargon

### Backend (hal::Api)
A specific implementation of the HAL traits for a native API.
*   **Vulkan:** `wgpu_hal::vulkan::Api` [wgpu-hal/src/vulkan/adapter.rs:41-43]()
*   **Metal:** `wgpu_hal::metal::Api` [wgpu-hal/src/vulkan/adapter.rs:41-43]()
*   **DX12:** `wgpu_hal::dx12::Api` [wgpu-hal/src/vulkan/adapter.rs:41-43]()
*   **GLES:** `wgpu_hal::gles::Api` [wgpu-hal/src/vulkan/adapter.rs:41-43]()

### Barrier
A synchronization primitive at the HAL level that tells the GPU to finish certain operations before starting others.
*   **Buffer Barrier:** `hal::BufferBarrier` [wgpu-core/src/device/queue.rs:84-90]()
*   **Texture Barrier:** `hal::TextureBarrier` [CHANGELOG.md:112-112]()

### FenceValue
A monotonically increasing integer used to track progress of work on the GPU.
*   **Implementation:** `hal::FenceValue` [wgpu-core/src/device/resource.rs:80-80]()

Sources: [wgpu-hal/src/vulkan/adapter.rs:41-43](), [wgpu-core/src/device/queue.rs:84-90](), [CHANGELOG.md:112-112](), [wgpu-core/src/device/resource.rs:80-80]()

## Miscellaneous Abbreviations

| Term | Full Name | Definition | Code Pointer |
| :--- | :--- | :--- | :--- |
| **BGL** | Bind Group Layout | Defines the "interface" of a shader's resources. | `wgt::BindGroupLayout` [wgpu-types/src/lib.rs:64-64]() |
| **BG** | Bind Group | A collection of actual resources (buffers, samplers) bound to a BGL. | `wgt::BindGroup` [wgpu-types/src/lib.rs:64-64]() |
| **MSL** | Metal Shading Language | The shading language used by Apple's Metal API. | `naga` backend [wgpu/src/lib.rs:141-147]() |
| **HLSL** | High-Level Shader Language | The shading language used by Microsoft's Direct3D. | `naga` backend [wgpu/src/lib.rs:141-147]() |
| **SPV** | SPIR-V | Standard Portable Intermediate Representation (Vulkan). | `naga` parser [wgpu/src/lib.rs:141-147]() |
| **MSRV** | Minimum Supported Rust Version | The oldest version of the Rust compiler that can build the project. | `rust-version` [wgpu/src/lib.rs:32-32]() |
| **CTS** | Conformance Test Suite | The official WebGPU test suite. | `cts_runner` [wgpu-types/src/lib.rs:1-3]() |
| **BLAS** | Bottom Level Acceleration Structure | Used for Ray Tracing geometry. | `wgt::Blas` [wgpu-types/src/lib.rs:73-73]() |
| **TLAS** | Top Level Acceleration Structure | Used for Ray Tracing geometry. | `wgt::Tlas` [wgpu-types/src/lib.rs:73-73]() |
| **WGSL** | WebGPU Shading Language | The primary shading language for WebGPU. | `wgpu` types [wgpu-types/src/lib.rs:1-3]() |

Sources: [wgpu-types/src/lib.rs:1-73](), [wgpu/src/lib.rs:32-147]()