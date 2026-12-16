<!-- source: DeepWiki mcp.deepwiki.com · repo gfx-rs/wgpu · extra page wgpu-core-remote · fetched 2026-11-18 -->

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

