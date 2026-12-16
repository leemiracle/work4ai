<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/whisper.cpp · extra page Vulkan Backend · fetched 2026-11-18 -->

# Vulkan Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-cuda/lightning-indexer.cu](ggml/src/ggml-cuda/lightning-indexer.cu)
- [ggml/src/ggml-metal/kernels/fa_aux.metal](ggml/src/ggml-metal/kernels/fa_aux.metal)
- [ggml/src/ggml-vulkan/CMakeLists.txt](ggml/src/ggml-vulkan/CMakeLists.txt)
- [ggml/src/ggml-vulkan/ggml-vulkan-buffers.cpp](ggml/src/ggml-vulkan/ggml-vulkan-buffers.cpp)
- [ggml/src/ggml-vulkan/ggml-vulkan-common.h](ggml/src/ggml-vulkan/ggml-vulkan-common.h)
- [ggml/src/ggml-vulkan/ggml-vulkan-debug.cpp](ggml/src/ggml-vulkan/ggml-vulkan-debug.cpp)
- [ggml/src/ggml-vulkan/ggml-vulkan-push-constants.h](ggml/src/ggml-vulkan/ggml-vulkan-push-constants.h)
- [ggml/src/ggml-vulkan/ggml-vulkan-types.h](ggml/src/ggml-vulkan/ggml-vulkan-types.h)
- [ggml/src/ggml-vulkan/ggml-vulkan.cpp](ggml/src/ggml-vulkan/ggml-vulkan.cpp)
- [ggml/src/ggml-vulkan/vulkan-shaders/CMakeLists.txt](ggml/src/ggml-vulkan/vulkan-shaders/CMakeLists.txt)
- [ggml/src/ggml-vulkan/vulkan-shaders/conv2d_mm.comp](ggml/src/ggml-vulkan/vulkan-shaders/conv2d_mm.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/conv3d_mm.comp](ggml/src/ggml-vulkan/vulkan-shaders/conv3d_mm.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/count_experts.comp](ggml/src/ggml-vulkan/vulkan-shaders/count_experts.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/cumsum.comp](ggml/src/ggml-vulkan/vulkan-shaders/cumsum.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/cumsum_multipass1.comp](ggml/src/ggml-vulkan/vulkan-shaders/cumsum_multipass1.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/cumsum_multipass2.comp](ggml/src/ggml-vulkan/vulkan-shaders/cumsum_multipass2.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/dequant_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/dequant_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/dequant_funcs_cm2.glsl](ggml/src/ggml-vulkan/vulkan-shaders/dequant_funcs_cm2.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/dsv4_hc_comb.comp](ggml/src/ggml-vulkan/vulkan-shaders/dsv4_hc_comb.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/dsv4_hc_post.comp](ggml/src/ggml-vulkan/vulkan-shaders/dsv4_hc_post.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/dsv4_hc_pre.comp](ggml/src/ggml-vulkan/vulkan-shaders/dsv4_hc_pre.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/fa_types.glsl](ggml/src/ggml-vulkan/vulkan-shaders/fa_types.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/feature-tests/coopmat2_decode_vector.comp](ggml/src/ggml-vulkan/vulkan-shaders/feature-tests/coopmat2_decode_vector.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_1.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_1.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_2.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_2.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_dequant.glsl](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_dequant.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_mmq_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_mmq_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_sparse_compact.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_sparse_compact.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_split_k_reduce.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_split_k_reduce.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/generic_unary_head.glsl](ggml/src/ggml-vulkan/vulkan-shaders/generic_unary_head.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/ggml_type_ids.glsl](ggml/src/ggml-vulkan/vulkan-shaders/ggml_type_ids.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/glu_head.glsl](ggml/src/ggml-vulkan/vulkan-shaders/glu_head.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/glu_main.glsl](ggml/src/ggml-vulkan/vulkan-shaders/glu_main.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/iq_shmem_init.glsl](ggml/src/ggml-vulkan/vulkan-shaders/iq_shmem_init.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/lightning_indexer.comp](ggml/src/ggml-vulkan/vulkan-shaders/lightning_indexer.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_iface.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_iface.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q2_k.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q2_k.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q3_k.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q3_k.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q4_k.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q4_k.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q5_k.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q5_k.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q6_k.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q6_k.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vecq.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vecq.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vecq_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vecq_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_id_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_id_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_cm1.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_cm1.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_cm1_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_cm1_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_shmem_types.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_shmem_types.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/quantize_q8_1.comp](ggml/src/ggml-vulkan/vulkan-shaders/quantize_q8_1.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/rms_norm.comp](ggml/src/ggml-vulkan/vulkan-shaders/rms_norm.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/rope_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_head.glsl](ggml/src/ggml-vulkan/vulkan-shaders/rope_head.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_multi.comp](ggml/src/ggml-vulkan/vulkan-shaders/rope_multi.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_neox.comp](ggml/src/ggml-vulkan/vulkan-shaders/rope_neox.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_norm.comp](ggml/src/ggml-vulkan/vulkan-shaders/rope_norm.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_params.glsl](ggml/src/ggml-vulkan/vulkan-shaders/rope_params.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_vision.comp](ggml/src/ggml-vulkan/vulkan-shaders/rope_vision.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/soft_max.comp](ggml/src/ggml-vulkan/vulkan-shaders/soft_max.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/sum_rows.comp](ggml/src/ggml-vulkan/vulkan-shaders/sum_rows.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/sum_rows.glsl](ggml/src/ggml-vulkan/vulkan-shaders/sum_rows.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/types.glsl](ggml/src/ggml-vulkan/vulkan-shaders/types.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/utils.glsl](ggml/src/ggml-vulkan/vulkan-shaders/utils.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp](ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp)

</details>



## Purpose and Scope

The Vulkan backend provides cross-platform GPU acceleration for `whisper.cpp` through the Vulkan graphics API. It enables computation on GPUs from multiple vendors (NVIDIA, AMD, Intel, ARM, Qualcomm) without vendor-specific code paths. This page documents the Vulkan backend's architecture, shader compilation system, pipeline management, and compute operations.

For other GPU backends, see [CUDA Backend](#2.4.2), [Metal Backend](#2.4.3), and [SYCL Backend](#2.4.4). For CPU optimizations, see [CPU Optimizations](#2.4.7).

Sources: `ggml/src/ggml-vulkan/ggml-vulkan.cpp:1-50` [ggml/src/ggml-vulkan/ggml-vulkan.cpp:1-50]()

---

## Architecture Overview

The Vulkan backend is structured around device abstraction, compute queues, and command buffer management. The system supports both unified memory architectures (UMA) and discrete GPUs with separate host/device memory.

### Device and Queue Structure

Diagram mapping system concepts to underlying code entities (`vk_device_struct` and queue structures):

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Device["Vulkan Logical Device"]
        Queue["Compute Queue & Transfer Queue"]
        Pipelines["Compiled Pipeline Registry"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        vk_device_struct["struct vk_device_struct (ggml/src/ggml-vulkan/ggml-vulkan.cpp)"]
        physical_device["vk::PhysicalDevice physical_device"]
        device["vk::Device device"]
        compute_queue["vk_queue compute_queue"]
        transfer_queue["vk_queue transfer_queue"]
        all_pipelines["std::vector<vk_pipeline_ref> all_pipelines"]
    end

    Device --> vk_device_struct
    vk_device_struct --> physical_device
    vk_device_struct --> device
    Queue --> compute_queue
    Queue --> transfer_queue
    compute_queue --> vk_queue["struct vk_queue (ggml/src/ggml-vulkan/ggml-vulkan.cpp)"]
    Pipelines --> all_pipelines
```

Sources: `ggml/src/ggml-vulkan/ggml-vulkan.cpp:550-628` [ggml/src/ggml-vulkan/ggml-vulkan.cpp:550-628]()

The `vk_device_struct` represents a single Vulkan device and manages all resources associated with it. Key components:

| Component | Type | Purpose |
|-----------|------|---------|
| `physical_device` | `vk::PhysicalDevice` | Hardware device handle |
| `device` | `vk::Device` | Logical device for operations |
| `compute_queue` | `vk_queue` | Primary compute command queue |
| `transfer_queue` | `vk_queue` | Optional dedicated transfer queue |
| `all_pipelines` | `vector<vk_pipeline_ref>` | Registry of all compiled pipelines |

Sources: `ggml/src/ggml-vulkan/ggml-vulkan.cpp:550-628` [ggml/src/ggml-vulkan/ggml-vulkan.cpp:550-628]()

### Command Buffer Management

```mermaid
graph LR
    subgraph CommandRecording ["Command Recording"]
        GetBuffer["vk_command_pool::cmd_buffers[cmd_buffer_idx]"]
        BeginCmd["vkBeginCommandBuffer"]
        BindPipe["vkCmdBindPipeline"]
        BindDesc["vkCmdBindDescriptorSets"]
        Dispatch["vkCmdDispatch(x, y, z)"]
        EndCmd["vkEndCommandBuffer"]
    end
    
    subgraph Submission ["Submission"]
        QueueLock["std::mutex queue_mutex"]
        Submit["vk::Queue::submit"]
        Fence["vk::Fence / vk::Semaphore"]
    end
    
    GetBuffer --> BeginCmd
    BeginCmd --> BindPipe
    BindPipe --> BindDesc
    BindDesc --> Dispatch
    Dispatch --> EndCmd
    EndCmd --> QueueLock
    QueueLock --> Submit
    Submit --> Fence
```

Sources: `ggml/src/ggml-vulkan/ggml-vulkan.cpp:204-218` [ggml/src/ggml-vulkan/ggml-vulkan.cpp:204-218]()

The `vk_command_pool` structure manages command buffer allocation and reuse:
- **Command Pool**: Encapsulates `vk::CommandPool` and a vector of `vk_command_buffer` `[ggml/src/ggml-vulkan/ggml-vulkan.cpp:210-218]`.
- **In-use Tracking**: Each `vk_command_buffer` tracks its `use_counter` and `in_use` status `[ggml/src/ggml-vulkan/ggml-vulkan.cpp:204-208]`.

Sources: `ggml/src/ggml-vulkan/ggml-vulkan.cpp:204-218` [ggml/src/ggml-vulkan/ggml-vulkan.cpp:204-218]()

---

## Shader Compilation System

The Vulkan backend uses a sophisticated shader generation system that compiles GLSL compute shaders into SPIR-V binaries at build time. This enables extensive shader specialization without runtime compilation overhead.

### Shader Generation Pipeline

Diagram mapping build-time shader generation to code entities:

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        ShaderGen["Shader Generator Tool"]
        GLSLCompiler["GLSL-to-SPIRV Compiler"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        vulkan_shaders_gen["vulkan-shaders-gen.cpp (ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp)"]
        execute_command["execute_command()"]
        glslc_exe["Vulkan_GLSLC_EXECUTABLE / glslc"]
        ShaderFiles["mul_mm.comp, flash_attn.comp"]
    end

    ShaderGen --> vulkan_shaders_gen
    vulkan_shaders_gen --> execute_command
    execute_command --> glslc_exe
    ShaderFiles --> vulkan_shaders_gen
```

Sources: `ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:45-192` [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:45-192]()

### Shader Variant Generation

The generator iterates through supported `type_names` (e.g., `f32`, `f16`, `q4_0`, `bf16`) to create specialized kernels `[ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:45-71]()`.

Key variant dimensions:

| Dimension | Options | Purpose |
|-----------|---------|---------|
| Input Type | `f32`, `f16`, `bf16`, `q4_0`, `q5_0`, `q8_0`, `q*_k`, `iq*` | Source data quantization `[ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:45-71]()` |
| Flash Attention | `cm1`, `cm2`, `mmq`, `base` | Hardware-specific attention kernels `[ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp:1]()`, `[ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp:1]()` |
| Cooperative Matrix | `NONE`, `DEFAULT`, `SUBGROUP` | MatMul ID types `[ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:80-84]()` |

Sources: `ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:45-84` [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:45-84]()

### Shader Compilation Process

The generator uses `execute_command()` to invoke `glslc` `[ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:88-193]()`. It handles platform-specific process management, using `CreateProcessA` on Windows `[ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:89-142]()` and `fork`/`execvp` on Unix `[ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:143-192]()`.

Sources: `ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:88-193` [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:88-193]()

---

## Pipeline Management

Pipelines in Vulkan encapsulate the entire compute shader configuration. The backend manages hundreds of pipeline variants optimized for different operation types and hardware capabilities.

### Pipeline Specialization

Vulkan specialization constants allow parameterizing shaders at runtime without full recompilation. Common constants include:

| Constant ID | Name | Purpose |
|-------------|------|---------|
| 0 | `BLOCK_SIZE` | Total threads per workgroup `[ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:161]()` |
| 1 | `BM` | Block size in M dimension `[ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:162]()` |
| 2 | `BN` | Block size in N dimension `[ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:163]()` |
| 3 | `BK` | Block size in K dimension `[ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:176]()` |
| 10 | `WARP` | Subgroup size `[ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:170]()` |

Sources: `ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:161-176` [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:161-176]()

### Flash Attention Variants

The backend provides specialized kernels for Flash Attention:
- **`flash_attn_cm1.comp`**: Uses `gl_KHR_cooperative_matrix` `[ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp:13-17]()`.
- **`flash_attn_cm2.comp`**: Uses `gl_NV_cooperative_matrix2` for NVIDIA-specific optimizations `[ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp:13-17]()`.
- **`flash_attn.comp`**: Base implementation with optional `MMQ` (Multi-Matrix Quantization) support `[ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp:1-25]()`.

Sources: `ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp:1-25`, `ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp:13-17`, `ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp:13-17` [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp:1-25]() [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp:13-17]() [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp:13-17]()

---

## Memory Management

### Quantization Support

The backend supports extensive dequantization within shaders. For example, `fa_block_elems` determines the number of matrix elements per buffer block based on the `ggml_type` `[ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl:104-110]()`:

| Type | Block Elements |
|------|----------------|
| `FA_TYPE_F32` | 4 |
| `FA_TYPE_F16` | 1 |
| `FA_TYPE_Q4_0` | `QUANT_K_Q4_0` |
| `FA_TYPE_Q8_0` | `QUANT_K_Q8_0` |

Sources: `ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl:104-110` [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl:104-110]()

---

## Compute Operations

### Matrix Multiplication (`mul_mm.comp`)

The standard matrix multiplication kernel uses a tiling strategy with shared memory caching.

```mermaid
graph LR
    subgraph SharedMemoryLoad ["Shared Memory Load"]
        LoadA["load_a_to_shmem()"]
        LoadB["load_b_to_shmem()"]
    end
    
    subgraph Computation ["Computation"]
        LoopK["Loop over K dimension"]
        ComputeTile["Compute TM x TN tile"]
    end
    
    LoadA --> LoopK
    LoadB --> LoopK
    LoopK --> ComputeTile
```

Sources: `ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:144-223` [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:144-223](), `ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl:1-133` [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl:1-133]()

For quantized weights, the `load_a_to_shmem` function handles dequantization on-the-fly:
- **Q4_0**: Unpacks 4-bit nibbles and scales by block delta `[ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl:72-87]()`.
- **Q8_0**: Unpacks 8-bit integers and scales by block delta `[ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl:141-142]()`.

Sources: `ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl:72-142` [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl:72-142]()

### Matrix-Vector Multiplication (`mul_mat_vec.comp`)

Optimized for the case where one dimension is 1 (common in autoregressive decoding).
- **Iteration**: The `iter()` function processes `K_PER_ITER` elements per thread `[ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec.comp:45-115]()`.
- **Dequantization**: Calls `dequantize4` or `dequantize` based on the quantization format `[ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec.comp:77-80]()`.
- **Reduction**: Aggregates partial sums across the workgroup.

Sources: `ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec.comp:45-151` [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec.comp:45-151]()

---

## Hardware Support and Optimization

### Feature Detection

The build system checks for shader extension support using `test_shader_extension_support()` in CMake `[ggml/src/ggml-vulkan/CMakeLists.txt:38-57]()`. Key extensions tested:
- `GL_KHR_cooperative_matrix` `[ggml/src/ggml-vulkan/CMakeLists.txt:80-84]()`
- `GL_NV_cooperative_matrix2` `[ggml/src/ggml-vulkan/CMakeLists.txt:86-90]()`
- `GL_EXT_integer_dot_product` `[ggml/src/ggml-vulkan/CMakeLists.txt:99-102]()`
- `GL_EXT_bfloat16` `[ggml/src/ggml-vulkan/CMakeLists.txt:105-108]()`

Sources: `ggml/src/ggml-vulkan/CMakeLists.txt:38-111` [ggml/src/ggml-vulkan/CMakeLists.txt:38-111]()

### Vendor-Specific Logic

The backend identifies hardware vendors (AMD, Intel, NVIDIA, Qualcomm) via `get_device_architecture()` to apply specific optimizations and query vendor-specific pipeline properties `[ggml/src/ggml-vulkan/ggml-vulkan.cpp:8-149]()`.

Sources: `ggml/src/ggml-vulkan/ggml-vulkan.cpp:8-149` [ggml/src/ggml-vulkan/ggml-vulkan.cpp:8-149]()

### Cooperative Matrix 2 (NVIDIA)

On supported NVIDIA hardware, `mul_mm_cm2.comp` utilizes cooperative matrix operations for high-performance tensor core utilization `[ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp:11-23]()`. It supports dynamic row ID loading for MoE (Mixture of Experts) via `load_row_ids()` `[ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp:165-218]()`.

Sources: `ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp:11-23`, `ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp:165-218` [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp:11-23]() [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp:165-218]()

---

