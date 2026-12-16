<!-- source: DeepWiki mcp.deepwiki.com · repo gfx-rs/wgpu · page 7 Glossary · fetched 2026-11-18 -->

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