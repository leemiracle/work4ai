<!-- source: DeepWiki mcp.deepwiki.com · repo rexglue/rexglue-sdk · extra page D3D12 Command Processor · fetched 2026-11-16 -->

# D3D12 Command Processor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/graphics/command_processor.h](include/rex/graphics/command_processor.h)
- [include/rex/graphics/d3d12/command_processor.h](include/rex/graphics/d3d12/command_processor.h)
- [include/rex/graphics/d3d12/deferred_command_list.h](include/rex/graphics/d3d12/deferred_command_list.h)
- [include/rex/graphics/d3d12/pipeline_cache.h](include/rex/graphics/d3d12/pipeline_cache.h)
- [include/rex/graphics/d3d12/render_target_cache.h](include/rex/graphics/d3d12/render_target_cache.h)
- [include/rex/graphics/d3d12/texture_cache.h](include/rex/graphics/d3d12/texture_cache.h)
- [include/rex/graphics/flags.h](include/rex/graphics/flags.h)
- [include/rex/graphics/register_table.inc](include/rex/graphics/register_table.inc)
- [include/rex/graphics/vulkan/command_processor.h](include/rex/graphics/vulkan/command_processor.h)
- [include/rex/graphics/vulkan/deferred_command_buffer.h](include/rex/graphics/vulkan/deferred_command_buffer.h)
- [include/rex/graphics/vulkan/pipeline_cache.h](include/rex/graphics/vulkan/pipeline_cache.h)
- [include/rex/graphics/vulkan/render_target_cache.h](include/rex/graphics/vulkan/render_target_cache.h)
- [include/rex/graphics/vulkan/texture_cache.h](include/rex/graphics/vulkan/texture_cache.h)
- [src/codegen/binary_view.cpp](src/codegen/binary_view.cpp)
- [src/codegen/codegen_logging.h](src/codegen/codegen_logging.h)
- [src/graphics/command_processor.cpp](src/graphics/command_processor.cpp)
- [src/graphics/d3d12/command_processor.cpp](src/graphics/d3d12/command_processor.cpp)
- [src/graphics/d3d12/deferred_command_list.cpp](src/graphics/d3d12/deferred_command_list.cpp)
- [src/graphics/d3d12/pipeline_cache.cpp](src/graphics/d3d12/pipeline_cache.cpp)
- [src/graphics/d3d12/render_target_cache.cpp](src/graphics/d3d12/render_target_cache.cpp)
- [src/graphics/d3d12/texture_cache.cpp](src/graphics/d3d12/texture_cache.cpp)
- [src/graphics/flags.cpp](src/graphics/flags.cpp)
- [src/graphics/pipeline/shader/dxbc_translator_om.cpp](src/graphics/pipeline/shader/dxbc_translator_om.cpp)
- [src/graphics/shaders/bytecode/d3d12_5_1/resolve_downscale_cs.h](src/graphics/shaders/bytecode/d3d12_5_1/resolve_downscale_cs.h)
- [src/graphics/shaders/placeholder.ps.glsl](src/graphics/shaders/placeholder.ps.glsl)
- [src/graphics/shaders/resolve_downscale.cs.glsl](src/graphics/shaders/resolve_downscale.cs.glsl)
- [src/graphics/shaders/resolve_downscale.cs.hlsl](src/graphics/shaders/resolve_downscale.cs.hlsl)
- [src/graphics/shaders/vulkan_spirv/resolve_downscale_cs.h](src/graphics/shaders/vulkan_spirv/resolve_downscale_cs.h)
- [src/graphics/vulkan/command_processor.cpp](src/graphics/vulkan/command_processor.cpp)
- [src/graphics/vulkan/render_target_cache.cpp](src/graphics/vulkan/render_target_cache.cpp)
- [src/ui/d3d12/d3d12_provider.cpp](src/ui/d3d12/d3d12_provider.cpp)

</details>



The D3D12 Command Processor is the core component of the Direct3D 12 graphics backend that translates Xbox 360 GPU commands into native D3D12 API calls. It manages command buffering, resource binding, descriptor heaps, pipeline state, and synchronization for the entire rendering pipeline.

For the base command processor abstraction, see [Graphics System](#6.1).

---

## Architecture Overview

The `D3D12CommandProcessor` class extends the base `CommandProcessor` [include/rex/graphics/d3d12/command_processor.h:47]() and coordinates multiple subsystems to execute guest graphics commands on the host GPU. It utilizes a `DeferredCommandList` [src/graphics/d3d12/command_processor.cpp:65]() to buffer operations before submission to the hardware.

### Code-to-System Mapping: D3D12 Command Pipeline
This diagram associates specific code entities with the functional stages of the D3D12 command processing pipeline.

```mermaid
graph TB
    subgraph "Guest Input"
        RingBuffer["memory::RingBuffer<br/>(PM4 Packets)"]
    end
    
    subgraph "Translation & Processing"
        CmdProc["D3D12CommandProcessor"]
        PrimProc["D3D12PrimitiveProcessor"]
        Translator["DxbcShaderTranslator"]
    end
    
    subgraph "Caching & Resources"
        PipelineCache["PipelineCache<br/>(PSO Management)"]
        RTCache["D3D12RenderTargetCache<br/>(EDRAM Emulation)"]
        TexCache["D3D12TextureCache"]
        SharedMem["D3D12SharedMemory"]
    end
    
    subgraph "D3D12 Execution"
        DeferredCL["DeferredCommandList"]
        D3DList["ID3D12GraphicsCommandList"]
    end
    
    RingBuffer --> CmdProc
    CmdProc --> PrimProc
    CmdProc --> PipelineCache
    PipelineCache --> Translator
    
    CmdProc --> RTCache
    CmdProc --> TexCache
    CmdProc --> SharedMem
    
    CmdProc --> DeferredCL
    DeferredCL -- "Execute()" --> D3DList
```
**Sources:** [include/rex/graphics/d3d12/command_processor.h:47-68](), [src/graphics/d3d12/command_processor.cpp:63-67](), [src/graphics/d3d12/pipeline_cache.cpp:85-107]()

---

## Command Buffering System

Commands are not executed immediately but buffered in a `DeferredCommandList` [src/graphics/d3d12/command_processor.cpp:65]() to reduce API overhead and enable optimizations. This allows the processor to batch state changes and draw calls.

### DeferredCommandList Architecture

The `DeferredCommandList` acts as an intermediate command buffer, storing D3D12-like commands in a custom `command_stream_` [src/graphics/d3d12/deferred_command_list.cpp:24]().

```mermaid
graph LR
    subgraph "Recording Phase"
        Proc["D3D12CommandProcessor"]
        Write["WriteCommand()"]
        Stream["command_stream_<br/>(vector&lt;uintmax_t&gt;)"]
    end
    
    subgraph "Command Packet"
        Header["CommandHeader<br/>(Command Enum + Size)"]
        Args["Arguments<br/>(e.g., D3DDispatchArguments)"]
    end
    
    subgraph "Replay Phase"
        Exec["Execute()"]
        Switch["Switch(header.command)"]
        Native["Native D3D12 API"]
    end
    
    Proc --> Write
    Write --> Stream
    Stream --> Header
    Header --> Args
    
    Stream --> Exec
    Exec --> Switch
    Switch --> Native
```

**Key Implementation Details:**
- **Storage**: Commands are stored as a stream of `uintmax_t` to ensure alignment for various D3D12 structures [src/graphics/d3d12/deferred_command_list.cpp:24-25]().
- **Execution**: The `Execute` function iterates through the stream, casting the data back to specific argument structures like `D3DDrawIndexedInstancedArguments` [include/rex/graphics/d3d12/deferred_command_list.h:148-152]() or `ClearRenderTargetViewHeader` [include/rex/graphics/d3d12/deferred_command_list.h:66-75]().
- **Debug Integration**: Supports embedding debug markers directly into the stream via `PushDebugMarker` and `PopDebugMarker` which call the deferred list's `BeginDebugMarker` and `EndDebugMarker` [src/graphics/d3d12/command_processor.cpp:74-91]().

**Sources:** [include/rex/graphics/d3d12/deferred_command_list.h:30-153](), [src/graphics/d3d12/deferred_command_list.cpp:21-132]()

---

## Descriptor Management

The D3D12 backend supports two descriptor binding models, with a primary focus on **bindless** resources (Tier 2+ GPUs) to match the Xbox 360's flexible memory model.

### Bindless Resources
When `d3d12_bindless` is enabled [src/graphics/d3d12/command_processor.cpp:35](), the system utilizes a large persistent descriptor heap managed via CPU and GPU start handles [include/rex/graphics/d3d12/command_processor.h:97-104]().

**System Descriptors:**
The processor maintains a set of `SystemBindlessView` descriptors for core hardware resources [include/rex/graphics/d3d12/command_processor.h:121-160]():
- `kSharedMemoryRawSRV`: Provides shaders access to the entire guest physical memory [include/rex/graphics/d3d12/command_processor.h:124]().
- `kEdramRawSRV`: Provides access to the emulated EDRAM [include/rex/graphics/d3d12/command_processor.h:139]().
- `kGammaRampTableSRV` / `kGammaRampPWLSRV`: Used for post-processing color correction [include/rex/graphics/d3d12/command_processor.h:148-149]().

**Sources:** [include/rex/graphics/d3d12/command_processor.h:97-166](), [src/graphics/d3d12/command_processor.cpp:35-36]()

---

## Pipeline and Shader Caching

The `PipelineCache` handles the conversion of Xbox 360 shader microcode into DXBC (DirectX Bytecode) or DXIL (DirectX Intermediate Language).

### Pipeline Cache Components
| Component | Role | File Reference |
| :--- | :--- | :--- |
| `DxbcShaderTranslator` | Translates Xenos microcode to DXBC | [src/graphics/d3d12/pipeline_cache.cpp:98]() |
| `CreationThread` | Background pool for parallel PSO compilation | [src/graphics/d3d12/pipeline_cache.cpp:162]() |
| `InitializeShaderStorage` | Disk-based cache for persistent shader storage | [src/graphics/d3d12/command_processor.cpp:150]() |
| `d3d12_pipeline_creation_threads` | CVAR controlling compilation parallelism | [src/graphics/d3d12/pipeline_cache.cpp:57]() |

**Multi-threaded Compilation:**
The cache initializes a thread pool based on the `logical_processor_count` [src/graphics/d3d12/pipeline_cache.cpp:139-164](). This prevents "stuttering" during gameplay by compiling new Pipeline State Objects (PSOs) asynchronously.

**Sources:** [src/graphics/d3d12/pipeline_cache.cpp:85-164](), [src/graphics/d3d12/command_processor.cpp:147-151]()

---

## Render Target and Texture Management

### Render Target Cache (EDRAM Emulation)
The `D3D12RenderTargetCache` manages the EDRAM buffer. It supports multiple paths for accuracy, including `kPixelShaderInterlock` (Rasterizer Ordered Views) which allows pixel shaders to perform manual depth/color blending [src/graphics/d3d12/pipeline_cache.cpp:95-97](). The processor also handles occlusion queries via `ExecutePacketType3_EVENT_WRITE_ZPD`, writing results to `xe_gpu_depth_sample_counts` [src/graphics/d3d12/command_processor.cpp:153-166]().

### Texture Cache
The `D3D12TextureCache` maps Xenos texture formats to native host formats. 
- **Format Mapping**: Host formats are defined in a static table `host_formats_` [src/graphics/d3d12/texture_cache.cpp:83]().
- **Load Shaders**: The cache utilizes compute shaders for format conversion and tiling/untiling, such as `texture_load_dxt5_rgba8_cs.h` [src/graphics/d3d12/texture_cache.cpp:61]().
- **Swizzling**: The cache handles mapping Xenos swizzles (e.g., `XE_GPU_TEXTURE_SWIZZLE_RGBA`) to DXGI formats [src/graphics/d3d12/texture_cache.cpp:114]().

**Sources:** [src/graphics/d3d12/texture_cache.cpp:38-125](), [include/rex/graphics/d3d12/texture_cache.h:33](), [src/graphics/d3d12/command_processor.cpp:153-166]()

---

## Post-Processing and FXAA

The `D3D12CommandProcessor` includes a built-in post-processing stack implemented via compute shaders [src/graphics/d3d12/command_processor.cpp:53-61]().

| Shader | Purpose | File Reference |
| :--- | :--- | :--- |
| `fxaa_cs.h` | Standard Fast Approximate Anti-Aliasing | [src/graphics/d3d12/command_processor.cpp:58]() |
| `fxaa_extreme_cs.h` | High-quality FXAA variant | [src/graphics/d3d12/command_processor.cpp:59]() |
| `apply_gamma_pwl_cs.h` | Gamma correction using Piecewise Linear ramps | [src/graphics/d3d12/command_processor.cpp:54]() |
| `resolve_downscale_cs.h` | Resolution downscaling for scaled rendering | [src/graphics/d3d12/command_processor.cpp:60]() |

The processor maintains gamma ramp data in `gamma_ramp_256_entry_table_` and `gamma_ramp_pwl_rgb_` [src/graphics/command_processor.cpp:124-134](), which are uploaded to the GPU for use in these shaders.

**Sources:** [src/graphics/d3d12/command_processor.cpp:53-61](), [src/graphics/command_processor.cpp:118-136]()

---

