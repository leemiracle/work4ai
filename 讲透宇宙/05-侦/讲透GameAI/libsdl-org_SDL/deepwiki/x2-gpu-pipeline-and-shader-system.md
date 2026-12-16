<!-- source: DeepWiki mcp.deepwiki.com · repo libsdl-org/SDL · extra page GPU Pipeline and Shader System · fetched 2026-11-12 -->

# GPU Pipeline and Shader System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_gpu.h
- src/gpu/SDL_gpu.c
- src/gpu/SDL_sysgpu.h
- src/gpu/d3d12/SDL_gpu_d3d12.c
- src/gpu/metal/SDL_gpu_metal.m
- src/gpu/vulkan/SDL_gpu_vulkan.c
- src/render/direct3d11/D3D11_PixelShader_Common.hlsli
- src/render/direct3d12/D3D12_PixelShader_Common.hlsli
- src/render/vulkan/SDL_shaders_vulkan.c
- src/render/vulkan/SDL_shaders_vulkan.h
- src/render/vulkan/VULKAN_PixelShader_Advanced.h
- src/render/vulkan/VULKAN_PixelShader_Advanced_YUV.h
- src/render/vulkan/VULKAN_PixelShader_Colors.h
- src/render/vulkan/VULKAN_PixelShader_Common.hlsli
- src/render/vulkan/VULKAN_PixelShader_Textures.h
- src/render/vulkan/VULKAN_VertexShader.h
- src/render/vulkan/compile_shaders.bat
- test/testgpu_simple_clear.c
- test/testgpu_spinning_cube.c

</details>



This document explains the pipeline and shader compilation system in SDL's GPU API. It covers shader creation from pre-compiled bytecode, graphics and compute pipeline state objects, and the resource binding model that determines how shaders access textures, buffers, and samplers.

For information about GPU buffers, textures, and resource management, see [3.2.1 GPU Resource Management](). For backend-specific implementations of pipeline creation, see [3.2.3 GPU Backend Implementations]().

## Overview

The SDL GPU API uses a **pipeline state object (PSO)** model similar to Vulkan, D3D12, and Metal. Pipelines are immutable objects that encapsulate all rendering or compute state. Applications create pipelines during initialization, then bind them during render or compute passes.

The system has two pipeline types:
- **Graphics pipelines** (`SDL_GPUGraphicsPipeline`) - used in render passes for drawing. [include/SDL3/SDL_gpu.h:47-49]()
- **Compute pipelines** (`SDL_GPUComputePipeline`) - used in compute passes for GPU computation. [include/SDL3/SDL_gpu.h:105-109]()

Both pipeline types require **shaders** (`SDL_GPUShader`) which are compiled from backend-specific bytecode formats. [include/SDL3/SDL_gpu.h:119-125]()

Sources: [include/SDL3/SDL_gpu.h:47-125]()

## Shader System

### Shader Format Support

SDL GPU requires **pre-compiled shaders** in platform-specific formats. The API does not perform shader compilation at runtime. Applications must provide shaders in one or more of these formats:

| Format | Backend | Description |
|--------|---------|-------------|
| `SDL_GPU_SHADERFORMAT_SPIRV` | Vulkan | SPIR-V bytecode |
| `SDL_GPU_SHADERFORMAT_DXBC` | D3D12 (legacy) | DirectX Bytecode (Shader Model 5.0) |
| `SDL_GPU_SHADERFORMAT_DXIL` | D3D12 | DirectX Intermediate Language (Shader Model 6.0+) |
| `SDL_GPU_SHADERFORMAT_MSL` | Metal | Metal Shading Language source |
| `SDL_GPU_SHADERFORMAT_METALLIB` | Metal | Metal library format |

Applications query supported formats using `SDL_GetGPUShaderFormats()` and select the appropriate shader variant. [include/SDL3/SDL_gpu.h:1394-1402]()

Sources: [include/SDL3/SDL_gpu.h:120-125](), [include/SDL3/SDL_gpu.h:1394-1402]()

### Shader Creation and Resource Declaration

#### Shader Creation Flow

```mermaid
graph TB
    Bytecode["Pre-compiled Shader Bytecode<br/>(SPIR-V, DXIL, MSL, etc.)"]
    CreateInfo["SDL_GPUShaderCreateInfo<br/>- format<br/>- code + code_size<br/>- stage<br/>- entrypoint<br/>- num_samplers/textures/buffers"]
    CreateShader["SDL_CreateGPUShader()"]
    ShaderModule["SDL_GPUShader<br/>(Opaque Handle)"]
    
    VulkanShader["VulkanShader<br/>- VkShaderModule<br/>- entrypointName<br/>- stage<br/>- resource counts"]
    D3D12Shader["D3D12Shader<br/>- ID3DBlob bytecode<br/>- resource counts"]
    MetalShader["MetalShader<br/>- MTLFunction<br/>- resource counts"]
    
    Bytecode --> CreateInfo
    CreateInfo --> CreateShader
    CreateShader --> ShaderModule
    
    ShaderModule -.Vulkan.-> VulkanShader
    ShaderModule -.D3D12.-> D3D12Shader
    ShaderModule -.Metal.-> MetalShader
```

Sources: [include/SDL3/SDL_gpu.h:1394-1444](), [src/gpu/vulkan/SDL_gpu_vulkan.c:605-615]()

#### Resource Declaration Requirements

Shaders **must** declare their resource requirements in `SDL_GPUShaderCreateInfo`. This allows backends to pre-allocate descriptor sets or root signatures:

```c
typedef struct SDL_GPUShaderCreateInfo
{
    size_t code_size;
    const Uint8 *code;
    const char *entrypoint;
    SDL_GPUShaderFormat format;
    SDL_GPUShaderStage stage;
    
    Uint32 num_samplers;              // Combined texture-sampler bindings
    Uint32 num_storage_textures;      // Read-only storage textures
    Uint32 num_storage_buffers;       // Read-only storage buffers
    Uint32 num_uniform_buffers;       // Uniform buffers
    SDL_PropertiesID props;
} SDL_GPUShaderCreateInfo;
```

The GPU API enforces limits on these counts per stage, such as `MAX_TEXTURE_SAMPLERS_PER_STAGE` (16) and `MAX_STORAGE_TEXTURES_PER_STAGE` (8). [src/gpu/SDL_sysgpu.h:31-34]()

Sources: [include/SDL3/SDL_gpu.h:1414-1444](), [src/gpu/SDL_sysgpu.h:31-34]()

### Shader Stage Types

```c
typedef enum SDL_GPUShaderStage
{
    SDL_GPU_SHADERSTAGE_VERTEX,
    SDL_GPU_SHADERSTAGE_FRAGMENT
} SDL_GPUShaderStage;
```
Note: Compute shaders are defined within the `SDL_GPUComputePipelineCreateInfo` structure rather than using a standalone `SDL_GPUShader` object in the public API. [include/SDL3/SDL_gpu.h:1340-1360]()

Sources: [include/SDL3/SDL_gpu.h:1406-1412](), [src/gpu/d3d12/SDL_gpu_d3d12.c:134](), [src/gpu/metal/SDL_gpu_metal.m:41]()

## Graphics Pipeline

### Graphics Pipeline State Object

A graphics pipeline (`SDL_GPUGraphicsPipeline`) encapsulates **all fixed-function and programmable state** required for rendering:

#### Pipeline State Components

```mermaid
graph TB
    Pipeline["SDL_GPUGraphicsPipeline"]
    
    VertexInput["Vertex Input State<br/>SDL_GPUVertexInputState<br/>- vertex_buffer_descriptions<br/>- vertex_attributes"]
    Shaders["Shader Stages<br/>- vertex_shader<br/>- fragment_shader"]
    Rasterizer["Rasterizer State<br/>SDL_GPURasterizerState<br/>- fill_mode<br/>- cull_mode<br/>- front_face<br/>- depth_bias"]
    Multisample["Multisample State<br/>SDL_GPUMultisampleState<br/>- sample_count<br/>- sample_mask"]
    DepthStencil["Depth/Stencil State<br/>SDL_GPUDepthStencilState<br/>- depth_test/write<br/>- stencil_ops"]
    TargetInfo["Target Info<br/>SDL_GPUGraphicsPipelineTargetInfo<br/>- color_target_descriptions<br/>- depth_stencil_format"]
    Primitive["Primitive Topology<br/>- TRIANGLELIST<br/>- TRIANGLESTRIP<br/>- LINELIST<br/>- POINTLIST"]
    
    Pipeline --> VertexInput
    Pipeline --> Shaders
    Pipeline --> Rasterizer
    Pipeline --> Multisample
    Pipeline --> DepthStencil
    Pipeline --> TargetInfo
    Pipeline --> Primitive
```

Sources: [include/SDL3/SDL_gpu.h:1258-1338]()

### Vertex Input Configuration

The vertex input state defines how vertex buffers map to shader inputs.

#### Vertex Buffer Descriptions
```c
typedef struct SDL_GPUVertexBufferDescription
{
    Uint32 slot;                          // Binding slot (0-15)
    Uint32 pitch;                         // Stride in bytes
    SDL_GPUVertexInputRate input_rate;    // PER_VERTEX or PER_INSTANCE
    Uint32 instance_step_rate;            // For instancing
} SDL_GPUVertexBufferDescription;
```

#### Vertex Attributes
```c
typedef struct SDL_GPUVertexAttribute
{
    Uint32 location;                      // Shader input location
    Uint32 buffer_slot;                   // References buffer description slot
    SDL_GPUVertexElementFormat format;    // Data type (FLOAT3, etc.)
    Uint32 offset;                        // Offset within vertex
} SDL_GPUVertexAttribute;
```

Sources: [include/SDL3/SDL_gpu.h:1048-1094](), [include/SDL3/SDL_gpu.h:1096-1117]()

### Rasterization State

Controls how primitives are converted to fragments.
```c
typedef struct SDL_GPURasterizerState
{
    SDL_GPUFillMode fill_mode;          // FILL or LINE (wireframe)
    SDL_GPUCullMode cull_mode;          // NONE, FRONT, BACK, FRONT_AND_BACK
    SDL_GPUFrontFace front_face;        // COUNTER_CLOCKWISE or CLOCKWISE
    float depth_bias_constant_factor;
    float depth_bias_slope_factor;
    float depth_bias_clamp;
    bool enable_depth_bias;
    bool enable_depth_clip;             
} SDL_GPURasterizerState;
```

Sources: [include/SDL3/SDL_gpu.h:1156-1172]()

### Depth and Stencil State

```c
typedef struct SDL_GPUDepthStencilState
{
    bool depth_test_enable;
    bool depth_write_enable;
    SDL_GPUCompareOp compare_op;        // LESS, GREATER, EQUAL, etc.
    bool stencil_test_enable;
    SDL_GPUStencilOpState back_stencil_state;
    SDL_GPUStencilOpState front_stencil_state;
    Uint8 compare_mask;
    Uint8 write_mask;
    bool enable_depth_bounds_test;
    float min_depth_bounds;
    float max_depth_bounds;
} SDL_GPUDepthStencilState;
```

Sources: [include/SDL3/SDL_gpu.h:1130-1154]()

## Compute Pipeline

### Compute Pipeline State

Compute pipelines encapsulate the compute shader and workgroup dimensions. Unlike graphics pipelines, they are created directly from bytecode or pre-compiled formats.

```c
typedef struct SDL_GPUComputePipelineCreateInfo
{
    size_t code_size;
    const Uint8 *code;
    const char *entrypoint;
    SDL_GPUShaderFormat format;
    
    Uint32 num_samplers;
    Uint32 num_readonly_storage_textures;
    Uint32 num_readonly_storage_buffers;
    Uint32 num_readwrite_storage_textures;
    Uint32 num_readwrite_storage_buffers;
    Uint32 num_uniform_buffers;
    
    Uint32 threadcount_x;  // Workgroup size
    Uint32 threadcount_y;
    Uint32 threadcount_z;
    
    SDL_PropertiesID props;
} SDL_GPUComputePipelineCreateInfo;
```

Sources: [include/SDL3/SDL_gpu.h:1340-1392]()

### Compute Execution Flow

```mermaid
graph TB
    CreateInfo["SDL_GPUComputePipelineCreateInfo<br/>- shader code<br/>- threadcount_x/y/z<br/>- resource counts"]
    CreatePipeline["SDL_CreateGPUComputePipeline()"]
    Pipeline["SDL_GPUComputePipeline"]
    
    ComputePass["SDL_GPUComputePass"]
    BindPipeline["SDL_BindGPUComputePipeline()"]
    BindResources["Bind Storage Buffers/Textures<br/>SDL_BindGPUComputeStorageBuffers()<br/>SDL_BindGPUComputeStorageTextures()"]
    Dispatch["SDL_DispatchGPUCompute()<br/>(groupcount_x, groupcount_y, groupcount_z)"]
    
    CreateInfo --> CreatePipeline
    CreatePipeline --> Pipeline
    
    Pipeline --> BindPipeline
    ComputePass --> BindPipeline
    BindPipeline --> BindResources
    BindResources --> Dispatch
```

Sources: [include/SDL3/SDL_gpu.h:105-116](), [include/SDL3/SDL_gpu.h:1340-1392]()

## Resource Binding Architecture

The GPU API uses a **slot-based resource binding model** where resources are bound to numbered slots that match shader declarations.

### Resource Binding Limits per Stage

| Resource Type | Graphics (Vertex/Fragment) | Compute |
|---------------|---------------------------|---------|
| Samplers | 16 | 16 |
| Storage Textures (read-only) | 8 | 8 |
| Storage Buffers (read-only) | 8 | 8 |
| Storage Textures (read-write) | N/A | 8 |
| Storage Buffers (read-write) | N/A | 8 |
| Uniform Buffers | 4 | 4 |

Sources: [src/gpu/SDL_sysgpu.h:31-36]()

### Descriptor Set Layout System (Vulkan)

Vulkan implements resource binding using descriptor sets. The backend caches layouts based on the resource counts provided in the pipeline creation info. [src/gpu/vulkan/SDL_gpu_vulkan.c:826-861]()

```mermaid
graph TB
    subgraph "Vulkan_Pipeline_Resource_Layout"
        PipelineLayout["VkPipelineLayout"]
        DescSet0["Descriptor Set 0<br/>Vertex Resources"]
        DescSet1["Descriptor Set 1<br/>Vertex Uniform Buffers"]
        DescSet2["Descriptor Set 2<br/>Fragment Resources"]
        DescSet3["Descriptor Set 3<br/>Fragment Uniform Buffers"]
    end
    
    subgraph "Vulkan_Resource_Layout_Hash"
        HashKey["GraphicsPipelineResourceLayoutHashTableKey<br/>- vertex counts<br/>- fragment counts"]
    end
    
    subgraph "Vulkan_Descriptor_Set_Layout"
        DSLayout["DescriptorSetLayout<br/>- VkDescriptorSetLayout<br/>- resource counts"]
    end
    
    PipelineLayout --> DescSet0
    PipelineLayout --> DescSet1
    PipelineLayout --> DescSet2
    PipelineLayout --> DescSet3
    
    DescSet0 --> DSLayout
    DescSet1 --> DSLayout
    DescSet2 --> DSLayout
    DescSet3 --> DSLayout
    
    HashKey -.generates.-> PipelineLayout
```

Sources: [src/gpu/vulkan/SDL_gpu_vulkan.c:826-861]()

### Root Signature System (D3D12)

D3D12 uses root signatures to define resource binding. The `ID3D12RootSignature` is generated based on the combined resource requirements of the bound shaders. [src/gpu/d3d12/SDL_gpu_d3d12.c:126]()

Sources: [src/gpu/d3d12/SDL_gpu_d3d12.c:126]()

## Performance Considerations

### Pipeline Creation Cost
**Pipeline creation is expensive** as it involves driver-side shader compilation and state validation. Applications should create all necessary pipelines during initialization.

### Descriptor Set Management
The Vulkan backend uses a `DESCRIPTOR_POOL_SIZE` (128) to manage allocations. Command buffers track allocated descriptor sets and return them to pools upon completion to minimize overhead. [src/gpu/vulkan/SDL_gpu_vulkan.c:79]()

Sources: [src/gpu/vulkan/SDL_gpu_vulkan.c:79](), [include/SDL3/SDL_gpu.h:154-156]()

---

