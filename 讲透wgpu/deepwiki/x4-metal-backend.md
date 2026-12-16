<!-- source: DeepWiki mcp.deepwiki.com · repo gfx-rs/wgpu · extra page Metal Backend · fetched 2026-11-18 -->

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

