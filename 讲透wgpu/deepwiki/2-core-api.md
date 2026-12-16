<!-- source: DeepWiki mcp.deepwiki.com · repo gfx-rs/wgpu · page 2 Core API · fetched 2026-11-18 -->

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

