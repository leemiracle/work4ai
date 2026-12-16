<!-- source: DeepWiki mcp.deepwiki.com · repo libsdl-org/SDL · extra page GPU Resource Management · fetched 2026-11-12 -->

# GPU Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_gpu.h
- src/gpu/SDL_gpu.c
- src/gpu/SDL_sysgpu.h
- src/gpu/d3d12/SDL_gpu_d3d12.c
- src/gpu/metal/SDL_gpu_metal.m
- src/gpu/vulkan/SDL_gpu_vulkan.c
- test/testgpu_simple_clear.c
- test/testgpu_spinning_cube.c

</details>



## Overview

This page documents GPU resource management in SDL's modern GPU API. It covers five core resource types—`SDL_GPUBuffer`, `SDL_GPUTexture`, `SDL_GPUSampler`, `SDL_GPUTransferBuffer`, and `SDL_GPUFence`—along with their creation parameters, the transfer buffer system for CPU↔GPU data movement, the automatic cycling mechanism for handling in-flight resources, and resource lifetime management.

All GPU resources are owned by an `SDL_GPUDevice` and created through device-level factory functions [include/SDL3/SDL_gpu.h:33-49](). Resource handles are opaque and backend-specific; the same public API maps to native Vulkan, D3D12, or Metal objects depending on the active backend [src/gpu/SDL_sysgpu.h:46-83]().

For details on graphics and compute pipelines, see GPU Pipeline and Shader System. For backend-specific implementation details including memory management strategies, see GPU Backend Implementations.

---

## Resource Types at a Glance

All resource types are opaque handles owned by an `SDL_GPUDevice`. Each is created by a device-level factory function and released back to the device when done. Handles are not sharable across devices.

| Handle Type | Purpose | Create Function | Release Function |
|---|---|---|---|
| `SDL_GPUBuffer` | Vertex, index, indirect draw, compute storage | `SDL_CreateGPUBuffer` | `SDL_ReleaseGPUBuffer` |
| `SDL_GPUTexture` | Sampled images, render targets, storage textures | `SDL_CreateGPUTexture` | `SDL_ReleaseGPUTexture` |
| `SDL_GPUSampler` | Sampling parameters for texture reads | `SDL_CreateGPUSampler` | `SDL_ReleaseGPUSampler` |
| `SDL_GPUTransferBuffer` | Staging area for CPU↔GPU data transfer | `SDL_CreateGPUTransferBuffer` | `SDL_ReleaseGPUTransferBuffer` |
| `SDL_GPUFence` | CPU-side synchronization for command buffer completion | `SDL_SubmitGPUCommandBufferAndAcquireFence` | `SDL_ReleaseGPUFence` |

Sources: [include/SDL3/SDL_gpu.h:413-435](), [include/SDL3/SDL_gpu.h:437-453](), [include/SDL3/SDL_gpu.h:455-473](), [include/SDL3/SDL_gpu.h:475-485](), [include/SDL3/SDL_gpu.h:588-598]()

---

**Resource Lifecycle Diagram**

```mermaid
graph TB
    Device["SDL_GPUDevice"]
    
    Device -->|SDL_CreateGPUBuffer| Buffer["SDL_GPUBuffer"]
    Device -->|SDL_CreateGPUTexture| Texture["SDL_GPUTexture"]
    Device -->|SDL_CreateGPUSampler| Sampler["SDL_GPUSampler"]
    Device -->|SDL_CreateGPUTransferBuffer| TransferBuffer["SDL_GPUTransferBuffer"]
    
    Buffer -->|SDL_ReleaseGPUBuffer| Released["Resource Released<br/>(deferred if in-flight)"]
    Texture -->|SDL_ReleaseGPUTexture| Released
    Sampler -->|SDL_ReleaseGPUSampler| Released
    TransferBuffer -->|SDL_ReleaseGPUTransferBuffer| Released
    
    Buffer -.used in.-> CommandBuffer["SDL_GPUCommandBuffer<br/>(holds reference)"]
    Texture -.used in.-> CommandBuffer
    
    CommandBuffer -->|SDL_SubmitGPUCommandBuffer| Submitted["Submitted to GPU"]
    Submitted -->|"GPU completes execution"| Unbound["Resource unbound<br/>(actual destruction)"]
```

Sources: [include/SDL3/SDL_gpu.h:413-598](), [src/gpu/vulkan/SDL_gpu_vulkan.c:557-586]()

---

## SDL_GPUBuffer

`SDL_GPUBuffer` holds arbitrary binary data on the GPU. It is used for vertices, indices, indirect draw commands, and general-purpose storage accessed by graphics and compute shaders [include/SDL3/SDL_gpu.h:413-435]().

### Buffer Usage Flags

A buffer must be created with at least one usage flag via `SDL_GPUBufferCreateInfo.usage` (`SDL_GPUBufferUsageFlags`). Multiple flags may be combined.

| Flag | Description |
|---|---|
| `SDL_GPU_BUFFERUSAGE_VERTEX` | Bound as a vertex buffer via `SDL_BindGPUVertexBuffers` |
| `SDL_GPU_BUFFERUSAGE_INDEX` | Bound as an index buffer via `SDL_BindGPUIndexBuffer` |
| `SDL_GPU_BUFFERUSAGE_INDIRECT` | Used as source for `SDL_DrawGPUPrimitivesIndirect` / `SDL_DispatchGPUComputeIndirect` |
| `SDL_GPU_BUFFERUSAGE_GRAPHICS_STORAGE_READ` | Read-only storage in vertex/fragment shaders |
| `SDL_GPU_BUFFERUSAGE_COMPUTE_STORAGE_READ` | Read-only storage in compute shaders |
| `SDL_GPU_BUFFERUSAGE_COMPUTE_STORAGE_WRITE` | Writable storage in compute shaders |

Sources: [include/SDL3/SDL_gpu.h:958-973]()

### Creation

```c
SDL_GPUBufferCreateInfo buf_info;
buf_info.usage = SDL_GPU_BUFFERUSAGE_VERTEX;
buf_info.size  = sizeof(vertex_data);
buf_info.props = 0;
SDL_GPUBuffer *buf = SDL_CreateGPUBuffer(device, &buf_info);
```
Sources: [test/testgpu_spinning_cube.c:632-636]()

### Binding in a Render Pass

```c
SDL_GPUBufferBinding binding;
binding.buffer = buf;
binding.offset = 0;
SDL_BindGPUVertexBuffers(render_pass, 0, &binding, 1);
```
Sources: [test/testgpu_spinning_cube.c:704-707]()

---

## SDL_GPUTexture

`SDL_GPUTexture` is an image resource on the GPU. It may serve as a sampled texture, color/depth render target, or compute storage texture depending on its usage flags [include/SDL3/SDL_gpu.h:455-473]().

### Texture Types

`SDL_GPUTextureCreateInfo.type` (`SDL_GPUTextureType`) determines the dimensionality.

| Enum Value | Description |
|---|---|
| `SDL_GPU_TEXTURETYPE_2D` | Standard 2D image |
| `SDL_GPU_TEXTURETYPE_2D_ARRAY` | Array of 2D layers |
| `SDL_GPU_TEXTURETYPE_3D` | Volumetric 3D image |
| `SDL_GPU_TEXTURETYPE_CUBE` | Cube map (6 faces) |
| `SDL_GPU_TEXTURETYPE_CUBE_ARRAY` | Array of cube maps |

Sources: [include/SDL3/SDL_gpu.h:921-928]()

### Texture Usage Flags

`SDL_GPUTextureCreateInfo.usage` (`SDL_GPUTextureUsageFlags`) controls how the texture may be used.

| Flag | Description |
|---|---|
| `SDL_GPU_TEXTUREUSAGE_SAMPLER` | Readable via a sampler in shaders |
| `SDL_GPU_TEXTUREUSAGE_COLOR_TARGET` | Render pass color attachment |
| `SDL_GPU_TEXTUREUSAGE_DEPTH_STENCIL_TARGET` | Render pass depth/stencil attachment |
| `SDL_GPU_TEXTUREUSAGE_GRAPHICS_STORAGE_READ` | Storage read in vertex/fragment stage |
| `SDL_GPU_TEXTUREUSAGE_COMPUTE_STORAGE_READ` | Storage read in compute stage |
| `SDL_GPU_TEXTUREUSAGE_COMPUTE_STORAGE_WRITE` | Storage write in compute stage |
| `SDL_GPU_TEXTUREUSAGE_COMPUTE_STORAGE_SIMULTANEOUS_READ_WRITE` | Reads and writes within the same compute shader |

Sources: [include/SDL3/SDL_gpu.h:884-912]()

### Texture Formats

`SDL_GPUTextureFormat` covers unorm/snorm/float/uint/int color formats, BC and ASTC compressed formats, and depth/stencil formats. Universally guaranteed formats include `R8G8B8A8_UNORM`, `B8G8R8A8_UNORM`, and `D16_UNORM` [include/SDL3/SDL_gpu.h:674-882](). Backends map these to native formats like `VkFormat` [src/gpu/vulkan/SDL_gpu_vulkan.c:129-166]() or `MTLPixelFormat` [src/gpu/metal/SDL_gpu_metal.m:92-133]().

### Creation Example

```c
SDL_GPUTextureCreateInfo ci;
ci.type                = SDL_GPU_TEXTURETYPE_2D;
ci.format              = SDL_GPU_TEXTUREFORMAT_D16_UNORM;
ci.usage               = SDL_GPU_TEXTUREUSAGE_DEPTH_STENCIL_TARGET;
ci.width               = w;
ci.height              = h;
ci.layer_count_or_depth = 1;
ci.num_levels          = 1;
ci.sample_count        = SDL_GPU_SAMPLECOUNT_1;
ci.props               = 0;
SDL_GPUTexture *depth = SDL_CreateGPUTexture(device, &ci);
```
Sources: [test/testgpu_spinning_cube.c:557-576]()

---

## SDL_GPUSampler

`SDL_GPUSampler` encapsulates the sampling state used when a shader reads from a texture: filtering, mip mapping, and address wrapping [include/SDL3/SDL_gpu.h:475-485]().

### Creation Example

```c
SDL_GPUSamplerCreateInfo sci;
SDL_zero(sci);
sci.min_filter     = SDL_GPU_FILTER_NEAREST;
sci.mag_filter     = SDL_GPU_FILTER_NEAREST;
sci.mipmap_mode    = SDL_GPU_SAMPLERMIPMAPMODE_NEAREST;
sci.address_mode_u = SDL_GPU_SAMPLERADDRESSMODE_CLAMP_TO_EDGE;
sci.address_mode_v = SDL_GPU_SAMPLERADDRESSMODE_CLAMP_TO_EDGE;
sci.address_mode_w = SDL_GPU_SAMPLERADDRESSMODE_CLAMP_TO_EDGE;
SDL_GPUSampler *sampler = SDL_CreateGPUSampler(device, &sci);
```
Sources: [test/testgpu_spinning_cube.c:225-238]()

---

## SDL_GPUTransferBuffer

`SDL_GPUTransferBuffer` is a CPU-accessible staging buffer used to move data to or from the GPU [include/SDL3/SDL_gpu.h:437-453]().

### Transfer Buffer Usage

`SDL_GPUTransferBufferCreateInfo.usage` (`SDL_GPUTransferBufferUsage`) must be set to `UPLOAD` (CPU → GPU) or `DOWNLOAD` (GPU → CPU) [include/SDL3/SDL_gpu.h:984-988]().

### Map/Unmap

The CPU accesses a transfer buffer's memory by mapping it:

```c
void *ptr = SDL_MapGPUTransferBuffer(device, transfer_buf, /*cycle=*/false);
SDL_memcpy(ptr, my_data, my_data_size);
SDL_UnmapGPUTransferBuffer(device, transfer_buf);
```
Sources: [include/SDL3/SDL_gpu.h:557-586]()

---

## Cycling Mechanism

### Concept

When a command buffer is submitted, GPU execution is asynchronous. A resource used in a pending command buffer is considered **bound**. To avoid complex manual synchronization, resources support a **cycle** parameter on write operations [include/SDL3/SDL_gpu.h:309-354]().

When `cycle = true` and the resource is bound:
- The API rotates to the next available unbound internal resource in a pool.
- After cycling, data in the resource is considered undefined until written again.

### Internal Implementation (Container Pattern)

Each public SDL GPU resource handle points to a **container** structure that manages a pool of backend-specific resource objects.

**Vulkan Buffer Container and Cycling**

```mermaid
graph TB
    subgraph PublicAPI["Public API Layer"]
        PublicHandle["SDL_GPUBuffer<br/>(opaque handle)"]
    end
    
    subgraph VulkanContainer["VulkanBufferContainer"]
        ActivePtr["activeBuffer pointer"]
        BufferArray["buffers array"]
        Count["bufferCount, bufferCapacity"]
        Dedicated["dedicated flag"]
    end
    
    subgraph BufferPool["Buffer Pool"]
        Active["VulkanBuffer<br/>(active, in-use)"]
        Pool1["VulkanBuffer<br/>(pooled)"]
        Pool2["VulkanBuffer<br/>(pooled)"]
    end
    
    subgraph ActiveBufferStruct["Active VulkanBuffer Structure"]
        VkBufferHandle["VkBuffer handle"]
        MemRegion["VulkanMemoryUsedRegion"]
        RefCount["referenceCount<br/>(SDL_AtomicInt)"]
    end
    
    PublicHandle -.cast to.-> VulkanContainer
    VulkanContainer --> ActivePtr
    VulkanContainer --> BufferArray
    ActivePtr --> Active
    BufferArray --> Active
    BufferArray --> Pool1
    BufferArray --> Pool2
    Active --> VkBufferHandle
    Active --> RefCount
```

Sources: [src/gpu/vulkan/SDL_gpu_vulkan.c:557-587](), [src/gpu/vulkan/SDL_gpu_vulkan.c:654-668]()

Each command buffer increments the `referenceCount` when it records a resource binding, ensuring resources are not destroyed while in-flight on the GPU [src/gpu/metal/SDL_gpu_metal.m:43-62]().

---

## Backend Limits

`SDL_sysgpu.h` defines the hard per-stage resource binding limits respected by all backends:

| Limit Constant | Value | Meaning |
|---|---|---|
| `MAX_TEXTURE_SAMPLERS_PER_STAGE` | 16 | Max sampler bindings per shader stage |
| `MAX_STORAGE_TEXTURES_PER_STAGE` | 8 | Max storage texture bindings per shader stage |
| `MAX_STORAGE_BUFFERS_PER_STAGE` | 8 | Max storage buffer bindings per shader stage |
| `MAX_UNIFORM_BUFFERS_PER_STAGE` | 4 | Max uniform buffer slots per shader stage |
| `MAX_VERTEX_BUFFERS` | 16 | Max vertex buffer bindings |
| `MAX_COLOR_TARGET_BINDINGS` | 8 | Max simultaneous color render targets |

Sources: [src/gpu/SDL_sysgpu.h:31-42]()

---

