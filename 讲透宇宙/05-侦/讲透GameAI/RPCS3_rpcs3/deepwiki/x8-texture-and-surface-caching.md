<!-- source: DeepWiki mcp.deepwiki.com · repo RPCS3/rpcs3 · extra page Texture and Surface Caching · fetched 2026-11-12 -->

# Texture and Surface Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- rpcs3/Emu/Audio/Cubeb/cubeb_enumerator.cpp
- rpcs3/Emu/Audio/XAudio2/xaudio2_enumerator.cpp
- rpcs3/Emu/RSX/Common/TextureUtils.cpp
- rpcs3/Emu/RSX/Common/TextureUtils.h
- rpcs3/Emu/RSX/Common/ranged_map.hpp
- rpcs3/Emu/RSX/Common/surface_store.h
- rpcs3/Emu/RSX/Common/surface_utils.h
- rpcs3/Emu/RSX/Common/texture_cache.h
- rpcs3/Emu/RSX/Common/texture_cache_helpers.h
- rpcs3/Emu/RSX/Common/texture_cache_utils.h
- rpcs3/Emu/RSX/GL/GLCompute.cpp
- rpcs3/Emu/RSX/GL/GLCompute.h
- rpcs3/Emu/RSX/GL/GLHelpers.cpp
- rpcs3/Emu/RSX/GL/GLHelpers.h
- rpcs3/Emu/RSX/GL/GLOverlays.cpp
- rpcs3/Emu/RSX/GL/GLOverlays.h
- rpcs3/Emu/RSX/GL/GLRenderTargets.cpp
- rpcs3/Emu/RSX/GL/GLRenderTargets.h
- rpcs3/Emu/RSX/GL/GLTexture.cpp
- rpcs3/Emu/RSX/GL/GLTexture.h
- rpcs3/Emu/RSX/GL/GLTextureCache.cpp
- rpcs3/Emu/RSX/GL/GLTextureCache.h
- rpcs3/Emu/RSX/GL/glutils/sampler.cpp
- rpcs3/Emu/RSX/GL/glutils/sampler.h
- rpcs3/Emu/RSX/RSXTexture.cpp
- rpcs3/Emu/RSX/RSXTexture.h
- rpcs3/Emu/RSX/VK/VKCompute.cpp
- rpcs3/Emu/RSX/VK/VKCompute.h
- rpcs3/Emu/RSX/VK/VKDMA.cpp
- rpcs3/Emu/RSX/VK/VKDMA.h
- rpcs3/Emu/RSX/VK/VKFormats.cpp
- rpcs3/Emu/RSX/VK/VKFormats.h
- rpcs3/Emu/RSX/VK/VKHelpers.cpp
- rpcs3/Emu/RSX/VK/VKHelpers.h
- rpcs3/Emu/RSX/VK/VKOverlays.cpp
- rpcs3/Emu/RSX/VK/VKOverlays.h
- rpcs3/Emu/RSX/VK/VKRenderTargets.cpp
- rpcs3/Emu/RSX/VK/VKRenderTargets.h
- rpcs3/Emu/RSX/VK/VKResolveHelper.h
- rpcs3/Emu/RSX/VK/VKTexture.cpp
- rpcs3/Emu/RSX/VK/VKTextureCache.cpp
- rpcs3/Emu/RSX/VK/VKTextureCache.h
- rpcs3/Emu/RSX/VK/upscalers/fsr1/fsr_pass.cpp
- rpcs3/Emu/RSX/VK/upscalers/fsr_pass.h
- rpcs3/Emu/RSX/VK/vkutils/chip_class.cpp
- rpcs3/Emu/RSX/VK/vkutils/chip_class.h
- rpcs3/Emu/RSX/VK/vkutils/framebuffer_object.hpp
- rpcs3/Emu/RSX/VK/vkutils/query_pool.hpp
- rpcs3/Emu/RSX/color_utils.h

</details>



## Purpose and Scope

The texture and surface caching system manages GPU resources for the RSX graphics emulation layer. It handles caching of textures uploaded from CPU memory and render targets (color and depth surfaces) to minimize redundant GPU operations. The cache uses memory protection mechanisms to detect CPU writes and implements sophisticated invalidation strategies to maintain coherency between CPU and GPU views of memory.

This document covers the common texture cache infrastructure and render target (surface) management. For shader texture sampling mechanics, see [2.3.2](). For RSX command processing, see [2.3.1]().

**Sources:** [rpcs3/Emu/RSX/Common/texture_cache.h:1-20]()

## Architecture Overview

The caching system consists of two primary subsystems: the texture cache for uploaded textures and the surface cache for render targets.

Title: Texture and Surface Cache Architecture
```mermaid
graph TB
    subgraph "RSX Thread Space"
        CMD["RSX Command Processing<br/>RSXThread"]
        UPLOAD["texture_upload_context"]
    end
    
    subgraph "Texture Cache Subsystem"
        TC["rsx::texture_cache&lt;derived, traits&gt;<br/>Common Template"]
        VK_TC["vk::texture_cache<br/>Vulkan Implementation"]
        GL_TC["gl::texture_cache<br/>OpenGL Implementation"]
        
        TC --> VK_TC
        TC --> GL_TC
    end
    
    subgraph "Surface Cache Subsystem"
        SC["rsx::surface_store&lt;Traits&gt;<br/>Common Template"]
        VK_RT["vk::render_target"]
        GL_RT["gl::render_target"]
        
        SC --> VK_RT
        SC --> GL_RT
    end
    
    subgraph "Memory Protection & Invalidation"
        PROT["utils::protection<br/>(ro, no, rw)"]
        FAULT["handle_access_violation<br/>Exception Handler"]
        INVALIDATE["invalidate_range_impl_base"]
    end
    
    subgraph "Data Structures"
        TEX_SECTION["cached_texture_section<br/>Texture Entry"]
        RANGED["rsx::ranged_storage<br/>Address-Based Index"]
        TH_SET["rsx::texture_cache::thrashed_set"]
    end
    
    CMD --> TC
    CMD --> SC
    UPLOAD --> TC
    
    TC --> TEX_SECTION
    SC --> VK_RT
    
    TEX_SECTION --> RANGED
    VK_RT --> RANGED
    
    RANGED --> PROT
    FAULT --> INVALIDATE
    INVALIDATE --> TH_SET
    TH_SET --> TC
```

**Sources:** [rpcs3/Emu/RSX/Common/texture_cache.h:18-35](), [rpcs3/Emu/RSX/Common/surface_store.h:24-60](), [rpcs3/Emu/RSX/Common/texture_cache.h:54-82]()

The texture cache and surface cache are independent but share common patterns:
- Both use memory protection to track modifications via `utils::protection` [rpcs3/Emu/RSX/Common/texture_cache_utils.h:30-40]().
- Both maintain address-based indices using `rsx::ranged_storage` [rpcs3/Emu/RSX/Common/texture_cache.h:33-34]().
- Both handle invalidation through a common fault handler that generates a `thrashed_set` [rpcs3/Emu/RSX/Common/texture_cache.h:54-82]().

## Cache Section Structure

### Texture Cache Sections

Each cached texture is represented by a `cached_texture_section` that tracks its GPU resource and memory state. Backend implementations (Vulkan/OpenGL) extend the base class.

Title: Texture Cache Section Data Flow
```mermaid
graph TD
    SECTION["cached_texture_section"]
    
    subgraph "Memory Tracking"
        ADDR["base_addr<br/>section_range<br/>confirmed_range"]
        PROT_STATE["protection: ro/no/rw<br/>is_locked()<br/>synchronized"]
        TAG["sync_timestamp<br/>cache_tag"]
    end
    
    subgraph "GPU Resource (Vulkan/GL)"
        IMAGE["vram_texture<br/>viewable_image*"]
        MANAGED["managed_texture<br/>unique_ptr"]
        DMA["dma_fence (VK)<br/>pbo (GL)"]
    end
    
    subgraph "Format Metadata"
        GCM["gcm_format<br/>width/height/depth<br/>mipmaps"]
        RSX["rsx_pitch<br/>real_pitch<br/>swizzled"]
        CONTEXT["texture_upload_context"]
    end
    
    SECTION --> ADDR
    SECTION --> PROT_STATE
    SECTION --> TAG
    SECTION --> IMAGE
    SECTION --> MANAGED
    SECTION --> DMA
    SECTION --> GCM
    SECTION --> RSX
    SECTION --> CONTEXT
```

**Sources:** [rpcs3/Emu/RSX/VK/VKTextureCache.h:33-45](), [rpcs3/Emu/RSX/GL/GLTextureCache.h:33-48]()

Key fields and behaviors:
- `vram_texture`: Points to the underlying GPU image resource [rpcs3/Emu/RSX/VK/VKTextureCache.h:43]().
- `managed_texture`: A `unique_ptr` that owns the image if the cache created it [rpcs3/Emu/RSX/VK/VKTextureCache.h:38]().
- `synchronized`: Boolean indicating if a DMA readback is pending or completed [rpcs3/Emu/RSX/VK/VKTextureCache.h:88-96]().
- `context`: Identifies if the texture is for shader reading, blit destination, or framebuffer storage [rpcs3/Emu/RSX/VK/VKTextureCache.h:215-220]().

### Render Target (Surface) Sections

Render targets are managed by `rsx::surface_store` and use `vk::render_target` or `gl::render_target` which inherit from `viewable_image`.

Title: Render Target Management
```mermaid
graph TD
    RT["vk::render_target<br/>viewable_image"]
    
    subgraph "Surface Attributes"
        DIM["width / height<br/>rsx_pitch<br/>raster_type"]
        AA["samples_x / samples_y<br/>surface_antialiasing"]
        FMT["surface_color_format<br/>VkFormat / GLenum"]
    end
    
    subgraph "MSAA & Spilling"
        RESOLVE["resolve_image()<br/>unresolve_image()"]
        SPILL["m_spilled_mem<br/>spill() / unspill()"]
    end
    
    subgraph "Memory Continuity"
        OLD["old_contents<br/>deferred_clipped_region"]
        SPLIT["split_surface_region()"]
    end
    
    RT --> DIM
    RT --> AA
    RT --> FMT
    RT --> RESOLVE
    RT --> SPILL
    RT --> OLD
    RT --> SPLIT
```

**Sources:** [rpcs3/Emu/RSX/VK/VKRenderTargets.h:70-125](), [rpcs3/Emu/RSX/Common/surface_store.h:89-162]()

The `old_contents` vector tracks memory regions rendered to previous surfaces. When a new surface is bound, `inherit_surface_contents` may copy pixel data from overlapping surfaces to maintain continuity [rpcs3/Emu/RSX/Common/surface_store.h:70-74]().

## Memory Protection and Invalidation

### Invalidation Strategy

RPCS3 uses page guards to detect CPU writes to memory currently cached on the GPU. When a fault occurs, `invalidate_range` is called.

Title: Invalidation and Thrashed Set Logic
```mermaid
graph TD
    FAULT["Access Violation<br/>fault_range"]
    GET_SET["get_intersecting_set()<br/>Find Overlapping Sections"]
    
    subgraph "Classification (thrashed_set)"
        FLUSH["sections_to_flush<br/>(GPU -> CPU)"]
        UNPROT["sections_to_unprotect<br/>(Discard GPU data)"]
        EXCLUDE["sections_to_exclude<br/>(Keep RO data)"]
    end
    
    EXEC_FLUSH["flush_set()<br/>DMA wait + Memcpy"]
    EXEC_UNPROT["unprotect_set()<br/>Remove Guards"]
    
    FAULT --> GET_SET
    GET_SET --> FLUSH
    GET_SET --> UNPROT
    GET_SET --> EXCLUDE
    
    FLUSH --> EXEC_FLUSH
    EXEC_FLUSH --> EXEC_UNPROT
    UNPROT --> EXEC_UNPROT
```

**Sources:** [rpcs3/Emu/RSX/Common/texture_cache.h:54-82](), [rpcs3/Emu/RSX/Common/texture_cache.h:90-134]()

The `thrashed_set` classifies sections:
- `sections_to_flush`: Contains sections with valid GPU data (like render targets) that must be read back to CPU memory before the CPU can write [rpcs3/Emu/RSX/Common/texture_cache.h:60]().
- `sections_to_unprotect`: Sections to be discarded because their data is now stale [rpcs3/Emu/RSX/Common/texture_cache.h:61]().
- `sections_to_exclude`: Read-only sections that do not overlap the faulting write and can be kept [rpcs3/Emu/RSX/Common/texture_cache.h:62]().

## Backend Operations

### Vulkan Texture Upload and DMA

Vulkan uses `vk::copy_image_to_buffer` and compute shaders for complex transfers. For depth and stencil formats, RPCS3 performs interleaved transfers using specialized gather kernels.

Title: Vulkan DMA Transfer Implementation
```mermaid
sequenceDiagram
    participant TC as "vk::cached_texture_section"
    participant BUF as "vk::scratch_buffer"
    participant CS as "vk::get_compute_task"
    participant CMD as "vk::command_buffer"
    
    TC->>CMD: push_layout(TRANSFER_SRC)
    TC->>BUF: get_scratch_buffer()
    
    alt Depth/Stencil Format
        TC->>CS: cs_gather_d24x8 / cs_gather_d32x8
        CS->>CMD: run compute conversion
    else Byte Swapping
        TC->>CS: cs_shuffle_16 / cs_shuffle_32
        CS->>CMD: run byte swap
    end
    
    TC->>CMD: vkCmdCopyImageToBuffer()
    TC->>CMD: signal(dma_fence)
```

**Sources:** [rpcs3/Emu/RSX/VK/VKTextureCache.cpp:65-115](), [rpcs3/Emu/RSX/VK/VKTexture.cpp:48-134](), [rpcs3/Emu/RSX/VK/VKTextureCache.cpp:148-185]()

### OpenGL Texture and Blit

The OpenGL backend utilizes PBOs and a dedicated `blitter` class for texture operations.

| Operation | Entity | Function / Resource |
|-----------|--------|---------------------|
| Texture Target | `gl::get_target` | `GL_TEXTURE_2D`, `GL_TEXTURE_CUBE_MAP`, etc. [rpcs3/Emu/RSX/GL/GLTexture.cpp:71-81]() |
| Format Mapping | `gl::get_sized_internal_format` | Maps `CELL_GCM_TEXTURE` to `GL_RGBA8`, `GL_DEPTH24_STENCIL8`, etc. [rpcs3/Emu/RSX/GL/GLTexture.cpp:83-117]() |
| DMA Transfer | `gl::cached_texture_section::dma_transfer` | Uses `GL_PIXEL_PACK_BUFFER` (PBO) for readback [rpcs3/Emu/RSX/GL/GLTextureCache.h:151-180]() |
| Blit Engine | `gl::blitter` | `g_blitter.scale_image()` for hardware scaling [rpcs3/Emu/RSX/GL/GLTexture.cpp:25-30]() |

**Sources:** [rpcs3/Emu/RSX/GL/GLTexture.cpp:1-124](), [rpcs3/Emu/RSX/GL/GLTextureCache.h:151-180]()

## Surface and Texture Composition

### Deferred Subresources and Gathering

When a requested texture is not a simple 1:1 match with a cached section, the cache uses `deferred_subresource` to plan a composition.

Title: Texture Gathering Operations
```mermaid
graph TD
    REQ["Texture Request"]
    TC["texture_cache::upload_texture"]
    
    subgraph "Gathering Logic"
        MIP["mipmap_gather<br/>(Multiple Levels)"]
        CUBE["cubemap_gather<br/>(6 Faces)"]
        ATLAS["atlas_gather<br/>(Multiple Sections)"]
        _3D["_3d_gather<br/>(Slices)"]
    end
    
    DEF["deferred_subresource"]
    CMD["deferred_request_command"]
    
    REQ --> TC
    TC --> MIP
    TC --> CUBE
    TC --> ATLAS
    TC --> _3D
    
    MIP --> DEF
    CUBE --> DEF
    ATLAS --> DEF
    _3D --> DEF
    
    DEF --> CMD
```

**Sources:** [rpcs3/Emu/RSX/Common/texture_cache.h:143-190](), [rpcs3/Emu/RSX/Common/texture_cache_helpers.h:35-47]()

Common deferred commands defined in `deferred_request_command` [rpcs3/Emu/RSX/Common/texture_cache_helpers.h:35-47]():
- `cubemap_gather`: Reassembles 6 separate sections into a single cubemap resource.
- `mipmap_gather`: Reassembles multiple sections into mipmap levels of a single texture.
- `atlas_gather`: Combines multiple small sections into a larger texture atlas.

## Surface Store and RTT Management

The `rsx::surface_store` manages the binding and lifecycle of render targets.

### Binding and Inheritance
When a surface is bound via `m_bound_render_targets` [rpcs3/Emu/RSX/Common/surface_store.h:67](), the store checks for overlapping existing surfaces. If a mismatch occurs, `split_surface_region` is called to preserve memory that isn't being overwritten by splitting the old surface into smaller chunks [rpcs3/Emu/RSX/Common/surface_store.h:89-162]().

### Surface Scaling
RPCS3 supports resolution scaling. The `surface_scaling_config_t` [rpcs3/Emu/RSX/VK/VKRenderTargets.h:203]() determines how the native PS3 resolution is mapped to the host resolution. Vulkan surfaces are created using `get_attachment_create_flags` to handle vendor-specific quirks like feedback loops [rpcs3/Emu/RSX/VK/VKRenderTargets.h:147-196]().

**Sources:** [rpcs3/Emu/RSX/Common/surface_store.h:1-243](), [rpcs3/Emu/RSX/VK/VKRenderTargets.h:198-204]()

---

