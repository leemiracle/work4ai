<!-- source: DeepWiki mcp.deepwiki.com · repo gfx-rs/wgpu · extra page Deno WebGPU Bindings · fetched 2026-11-18 -->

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

