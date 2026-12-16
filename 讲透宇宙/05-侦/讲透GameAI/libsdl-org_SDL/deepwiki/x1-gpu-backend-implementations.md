<!-- source: DeepWiki mcp.deepwiki.com · repo libsdl-org/SDL · extra page GPU Backend Implementations · fetched 2026-11-12 -->

# GPU Backend Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_gpu.h
- src/gpu/SDL_gpu.c
- src/gpu/SDL_sysgpu.h
- src/gpu/d3d12/SDL_gpu_d3d12.c
- src/gpu/metal/SDL_gpu_metal.m
- src/gpu/vulkan/SDL_gpu_vulkan.c
- src/gpu/xr/SDL_gpu_openxr.c
- src/gpu/xr/SDL_openxrdyn.c
- src/joystick/hidapi/SDL_hidapi_gamesir.c
- src/video/khronos/openxr/openxr.h
- src/video/khronos/openxr/openxr_loader_negotiation.h
- src/video/khronos/openxr/openxr_platform.h
- src/video/khronos/openxr/openxr_platform_defines.h
- src/video/khronos/openxr/openxr_reflection.h
- src/video/khronos/openxr/openxr_reflection_parent_structs.h
- src/video/khronos/openxr/openxr_reflection_structs.h
- src/video/khronos/vulkan/vulkan_core.h
- test/testgpu_simple_clear.c
- test/testgpu_spinning_cube.c

</details>



## Purpose and Scope

This page documents the backend implementations of SDL_GPU: Vulkan, Direct3D 12, and Metal, as well as OpenXR integration. It covers backend selection, texture format conversion, command buffer management, memory allocation strategies, and platform-specific features. For information about the GPU API's general architecture and resource types, see [Modern GPU API (SDL_GPU)](https://wiki.libsdl.org/SDL3/3.2). For shader compilation and pipeline creation, see [GPU Pipeline and Shader System](https://wiki.libsdl.org/SDL3/3.2.2).

## Backend Architecture Overview

SDL_GPU abstracts modern graphics APIs through a unified interface. Each backend implements the `SDL_GPURenderer` structure (often referred to as driver data) and provides platform-specific driver implementations.

**Backend Bootstrap Array and Driver Registration**

```mermaid
graph TB
    subgraph "Public API Layer"
        SDL_CreateGPUDevice["SDL_CreateGPUDevice() [include/SDL3/SDL_gpu.h:33]"]
        SDL_ClaimWindowForGPUDevice["SDL_ClaimWindowForGPUDevice() [include/SDL3/SDL_gpu.h:34]"]
    end
    
    subgraph "Core Implementation"
        backends_array["backends[] array [src/gpu/SDL_gpu.c:514-530]"]
        SDL_GPUBootstrap["SDL_GPUBootstrap struct"]
    end
    
    subgraph "Backend Entries"
        VulkanDriver["VulkanDriver [&VulkanDriver]"]
        D3D12Driver["D3D12Driver [&D3D12Driver]"]
        MetalDriver["MetalDriver [&MetalDriver]"]
    end
    
    subgraph "Vulkan Backend Files"
        vk_driver_c["src/gpu/vulkan/SDL_gpu_vulkan.c"]
        VulkanRenderer["VulkanRenderer [typedef struct]"]
        VULKAN_CreateDevice["VULKAN_CreateDevice()"]
    end
    
    subgraph "D3D12 Backend Files"
        d3d12_driver_c["src/gpu/d3d12/SDL_gpu_d3d12.c"]
        D3D12Renderer["D3D12Renderer [typedef struct]"]
        D3D12_CreateDevice["D3D12_CreateDevice()"]
    end
    
    subgraph "Metal Backend Files"
        metal_driver_m["src/gpu/metal/SDL_gpu_metal.m"]
        MetalRenderer["MetalRenderer [typedef struct]"]
        METAL_CreateDevice["METAL_CreateDevice()"]
    end
    
    SDL_CreateGPUDevice --> backends_array
    backends_array --> VulkanDriver
    backends_array --> D3D12Driver
    backends_array --> MetalDriver
    
    VulkanDriver --> vk_driver_c
    vk_driver_c --> VULKAN_CreateDevice
    VULKAN_CreateDevice --> VulkanRenderer
    
    D3D12Driver --> d3d12_driver_c
    d3d12_driver_c --> D3D12_CreateDevice
    D3D12_CreateDevice --> D3D12Renderer
    
    MetalDriver --> metal_driver_m
    metal_driver_m --> METAL_CreateDevice
    METAL_CreateDevice --> MetalRenderer
```

Sources: [src/gpu/SDL_gpu.c:514-530](), [include/SDL3/SDL_gpu.h:33-34]()

**Backend Driver Selection Order**

The backend selection occurs at device creation. The bootstrap array defines the priority order based on platform availability and provided shader formats.

| Priority | Backend | Platforms | Shader Format |
|----------|---------|-----------|---------------|
| 1 | Metal | macOS, iOS, tvOS | MSL (MetalLib) |
| 2 | Direct3D 12 | Windows, Xbox | DXIL, DXBC |
| 3 | Vulkan | Windows, Linux, Android, Switch | SPIRV |

Sources: [src/gpu/SDL_gpu.c:514-530](), [include/SDL3/SDL_gpu.h:119-129]()

## Texture Format Conversion

Each backend maintains conversion logic mapping `SDL_GPUTextureFormat` enums to native API formats.

**Vulkan Format Conversion**

The Vulkan backend uses a static array `SDLToVK_TextureFormat[]` for primary mapping.

```mermaid
graph TB
    subgraph "Vulkan Format Mapping"
        SDL_FMT["SDL_GPUTextureFormat [include/SDL3/SDL_gpu.h]"]
        VK_TABLE["SDLToVK_TextureFormat[] [src/gpu/vulkan/SDL_gpu_vulkan.c:129]"]
        VK_FMT["VkFormat [src/video/khronos/vulkan/vulkan_core.h:108]"]
    end
    
    subgraph "Special Vulkan Cases"
        A8_UNORM["SDL_GPU_TEXTUREFORMAT_A8_UNORM"]
        A8_SWIZZLE["VK_COMPONENT_SWIZZLE_R to Alpha"]
        ASTC_HDR["ASTC HDR Formats"]
        EXT_ASTC["EXT_texture_compression_astc_hdr [src/gpu/vulkan/SDL_gpu_vulkan.c:70]"]
    end
    
    SDL_FMT --> VK_TABLE
    VK_TABLE --> VK_FMT
    A8_UNORM --> A8_SWIZZLE
    ASTC_HDR --> EXT_ASTC
```

Sources: [src/gpu/vulkan/SDL_gpu_vulkan.c:129-235](), [src/gpu/vulkan/SDL_gpu_vulkan.c:69-71](), [src/video/khronos/vulkan/vulkan_core.h:108]()

**Direct3D 12 Format Conversion**

D3D12 requires distinct mappings for depth-stencil views (DSV) versus shader resource views (SRV) to ensure compatibility with hardware requirements.

| SDL Format | D3D12 Color/SRV Format | D3D12 Depth/DSV Format |
|------------|------------------------|------------------------|
| `D16_UNORM` | `DXGI_FORMAT_R16_UNORM` | `DXGI_FORMAT_D16_UNORM` |
| `D32_FLOAT` | `DXGI_FORMAT_R32_FLOAT` | `DXGI_FORMAT_D32_FLOAT` |

Sources: [src/gpu/d3d12/SDL_gpu_d3d12.c:275-490]()

**Metal Format Conversion**

Metal uses `SDLToMetal_TextureFormat()` with `@available` checks to handle platform-specific availability for formats like BC compression on iOS.

Sources: [src/gpu/metal/SDL_gpu_metal.m:92-211]()

## Vulkan Backend Implementation

The Vulkan backend features an aggressive memory sub-allocation strategy and descriptor set management.

### Vulkan Memory Allocation Strategy

Vulkan uses a tiered allocation system to reduce the number of `vkAllocateMemory` calls, which are expensive operations.

| Constant | Value | Purpose |
|----------|-------|---------|
| `SMALL_ALLOCATION_THRESHOLD` | 2 MiB | Allocations smaller than this use sub-allocation |
| `SMALL_ALLOCATION_SIZE` | 16 MiB | Block size for sub-allocators |
| `LARGE_ALLOCATION_INCREMENT` | 64 MiB | Increment for large dedicated allocations |

Sources: [src/gpu/vulkan/SDL_gpu_vulkan.c:75-77]()

**Memory Allocator Data Space**

```mermaid
graph TB
    subgraph "VulkanMemoryAllocator [src/gpu/vulkan/SDL_gpu_vulkan.c:488]"
        subAllocators["subAllocators[VK_MAX_MEMORY_TYPES]"]
    end
    
    subgraph "VulkanMemorySubAllocator"
        allocations["allocations[]: VulkanMemoryAllocation**"]
        sortedFreeRegions["sortedFreeRegions[]: VulkanMemoryFreeRegion**"]
    end
    
    subgraph "VulkanMemoryAllocation"
        vkMem["memory: VkDeviceMemory [src/video/khronos/vulkan/vulkan_core.h:106]"]
        usedRegions["usedRegions[]: VulkanMemoryUsedRegion**"]
    end
    
    subAllocators --> allocations
    allocations --> vkMem
    allocations --> usedRegions
```

Sources: [src/gpu/vulkan/SDL_gpu_vulkan.c:488-546](), [src/video/khronos/vulkan/vulkan_core.h:106]()

### Vulkan Descriptor Set Management

The Vulkan backend manages descriptor sets via a `DescriptorSetCache` associated with each command buffer. It pools sets based on `DescriptorSetLayoutID` and uses `DESCRIPTOR_POOL_SIZE` for pool increments.

Sources: [src/gpu/vulkan/SDL_gpu_vulkan.c:766-860](), [src/gpu/vulkan/SDL_gpu_vulkan.c:79]()

## Direct3D 12 Backend Implementation

The D3D12 backend manages GPU-visible descriptor heaps and root signatures.

**D3D12 Descriptor Heaps**

The backend allocates large heaps to minimize binding overhead.

| Heap Type | Size (Descriptors) | Purpose |
|-----------|-------------------|---------|
| View Heap | 65536 | CBV, SRV, UAV |
| Sampler Heap | 2048 | Samplers |
| Staging Heap | 1024 | Staging/Upload |

Sources: [src/gpu/d3d12/SDL_gpu_d3d12.c:130-132]()

## Metal Backend Implementation

The Metal backend maps SDL resources to Objective-C protocols like `id<MTLBuffer>` and `id<MTLTexture>`.

**Metal Buffer Slots**

Metal reserves lower indices for internal uniforms (such as blit parameters). SDL vertex buffers are offset by `METAL_FIRST_VERTEX_BUFFER_SLOT`.

| Index Range | Usage |
|-------------|-------|
| 0 - 13 | Reserved/Internal |
| 14 - 29 | Vertex Buffers (16 total) |

Sources: [src/gpu/metal/SDL_gpu_metal.m:39]()

## OpenXR Integration

SDL_GPU supports OpenXR for VR/AR applications. This integration requires specific initialization of the XR loader, especially on Android.

**OpenXR Initialization Flow**

```mermaid
graph LR
    subgraph "XR Loader [src/gpu/xr/SDL_openxrdyn.c]"
        LoadLib["SDL_OpenXR_LoadLibrary() [src/gpu/xr/SDL_openxrdyn.c:95]"]
        InitLoader["InitializeAndroidLoader() [src/gpu/xr/SDL_gpu_openxr.c:39]"]
    end
    
    subgraph "GPU Device Creation"
        XR_Init["SDL_OPENXR_INTERNAL_GPUInitOpenXR() [src/gpu/xr/SDL_gpu_openxr.c:90]"]
        EnumLayers["xrEnumerateApiLayerProperties()"]
        CreateInst["xrCreateInstance()"]
    end
    
    LoadLib --> InitLoader
    InitLoader --> XR_Init
    XR_Init --> EnumLayers
    EnumLayers --> CreateInst
```

Sources: [src/gpu/xr/SDL_gpu_openxr.c:39-143](), [src/gpu/xr/SDL_openxrdyn.c:95-176]()

**Android OpenXR Specifics**

On Android, the OpenXR loader must be initialized before any other XR calls. SDL handles the JNI context (`JNIEnv` and `JavaVM`) and the Android Activity during instance creation using `XrInstanceCreateInfoAndroidKHR`.

Sources: [src/gpu/xr/SDL_gpu_openxr.c:144-158]()

## Command Submission and Synchronization

All backends use command buffer structures that track state and lifecycle through a common header.

**Command Buffer Common Header**

The `CommandBufferCommonHeader` is shared across backends to track the status of render, compute, and copy passes.

```mermaid
graph TB
    subgraph "CommandBufferCommonHeader [src/gpu/SDL_sysgpu.h:85]"
        device["device: SDL_GPUDevice*"]
        render_pass["render_pass: RenderPass [src/gpu/SDL_sysgpu.h:66]"]
        compute_pass["compute_pass: ComputePass [src/gpu/SDL_sysgpu.h:52]"]
        submitted["submitted: bool"]
    end
    
    subgraph "Pass State"
        in_progress["in_progress: bool [src/gpu/SDL_sysgpu.h:49]"]
    end
    
    render_pass --> in_progress
    compute_pass --> in_progress
```

Sources: [src/gpu/SDL_sysgpu.h:49-97]()

**Submission Mechanisms**

- **Vulkan**: Uses `vkQueueSubmit` with a `VkFence`. Fences are tracked via `VulkanFenceHandle` with atomic reference counting.
- **D3D12**: Uses `ID3D12CommandQueue::ExecuteCommandLists` and `ID3D12Fence`.
- **Metal**: Uses `[MTLCommandBuffer commit]`.

Sources: [src/gpu/vulkan/SDL_gpu_vulkan.c:482-486](), [src/gpu/d3d12/SDL_gpu_d3d12.c:127-128](), [src/gpu/metal/SDL_gpu_metal.m:61]()

## Built-in Blit Resources

Backends include pre-compiled or runtime-compiled shaders for blitting operations (e.g., texture copying with format conversion).

- **D3D12**: Uses pre-compiled DXIL headers such as `D3D12_Blit.h`.
- **Metal**: Uses runtime-compiled MSL from `Metal_Blit.h`.
- **Vulkan**: Uses SPIR-V shaders.

Sources: [src/gpu/d3d12/SDL_gpu_d3d12.c:43-57](), [src/gpu/metal/SDL_gpu_metal.m:77]()

---

