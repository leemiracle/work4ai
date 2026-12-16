<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/whisper.cpp · extra page Flash Attention · fetched 2026-11-19 -->

# Flash Attention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-cuda/fattn-common.cuh](ggml/src/ggml-cuda/fattn-common.cuh)
- [ggml/src/ggml-cuda/fattn-mma-f16.cuh](ggml/src/ggml-cuda/fattn-mma-f16.cuh)
- [ggml/src/ggml-cuda/fattn-tile.cu](ggml/src/ggml-cuda/fattn-tile.cu)
- [ggml/src/ggml-cuda/fattn-tile.cuh](ggml/src/ggml-cuda/fattn-tile.cuh)
- [ggml/src/ggml-cuda/fattn-vec.cuh](ggml/src/ggml-cuda/fattn-vec.cuh)
- [ggml/src/ggml-cuda/fattn.cu](ggml/src/ggml-cuda/fattn.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_1-ncols2_8.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_1-ncols2_8.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_16-ncols2_4.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_16-ncols2_4.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_2-ncols2_4.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_2-ncols2_4.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_2-ncols2_8.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_2-ncols2_8.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_4-ncols2_4.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_4-ncols2_4.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_4-ncols2_8.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_4-ncols2_8.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_8-ncols2_4.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_8-ncols2_4.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_8-ncols2_8.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_8-ncols2_8.cu)
- [ggml/src/ggml-cuda/template-instances/generate_cu_files.py](ggml/src/ggml-cuda/template-instances/generate_cu_files.py)

</details>



## Purpose and Scope

This page documents the Flash Attention implementation in the CUDA backend of `whisper.cpp` (`ggml/src/ggml-cuda/fattn.cu`) [ggml/src/ggml-cuda/fattn.cu:1-](). Flash Attention is a memory-efficient attention algorithm that reduces memory bandwidth requirements by fusing operations and computing attention scores in tiles without materializing the full attention matrix. The implementation provides specialized Matrix Multiply-Accumulate (MMA), Tile, and Vector kernels for different NVIDIA GPU architectures and quantization configurations.

For general CUDA backend architecture, see [CUDA Backend](#2.4.2).

Sources: [ggml/src/ggml-cuda/fattn.cu:1-]()

## Algorithm Overview

Flash Attention computes the standard attention operation `softmax(QK^T / sqrt(d)) V` in a tiled fashion to minimize global memory transfers. Instead of materializing the full `QK^T` matrix, the algorithm:
1. Divides query (`Q`), key (`K`), and value (`V`) tensors into blocks.
2. Computes partial attention scores using thread-block shared memory and hardware tensor cores via configuration factories like `ggml_cuda_fattn_mma_get_config_ampere()` [ggml/src/ggml-cuda/fattn-mma-f16.cuh:38-89]().
3. Maintains running online softmax statistics (maximums and sums) across blocks to avoid numerical overflow, using adjustments such as `FATTN_KQ_MAX_OFFSET` [ggml/src/ggml-cuda/fattn-common.cuh:10-20]().
4. Accumulates final output vectors (`dst`) defined in the core function signatures [ggml/src/ggml-cuda/fattn-common.cuh:21-42]().

Sources: [ggml/src/ggml-cuda/fattn-common.cuh:10-42](), [ggml/src/ggml-cuda/fattn-mma-f16.cuh:38-89]()

## Kernel Dispatch Architecture

The dispatcher selects the optimal kernel implementation based on compute capability, head size, tensor quantization formats, and mask sparsity. It uses specialized routines like `ggml_cuda_flash_attn_ext_mma_f16_switch_ncols1` and `ggml_cuda_flash_attn_ext_tile` [ggml/src/ggml-cuda/fattn.cu:132-167](), [ggml/src/ggml-cuda/fattn-tile.cu:4-60](). Additionally, sparse index compaction is handled by `ggml_cuda_flash_attn_ext_compact_mask` and `flash_attn_mask_to_sparse_indices` [ggml/src/ggml-cuda/fattn.cu:106-126]().

Diagram: Kernel Dispatch and Code Entities Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        EntryPoint["FlashAttentionEntryPoint"]
        SparseCheck["SparseMaskSelector"]
        TileFallback["TileBasedFallback"]
        VectorKernel["VectorDotKernel"]
    end

    subgraph "CodeEntitySpace"
        DispatchFunc["ggml_cuda_flash_attn_ext_mma_f16_switch_ncols1"]
        SparseFunc["ggml_cuda_flash_attn_ext_mma_f16_shall_use_sparse"]
        TileFunc["ggml_cuda_flash_attn_ext_tile"]
        VecFunc["flash_attn_ext_vec"]
    end

    EntryPoint --> DispatchFunc
    SparseCheck --> SparseFunc
    TileFallback --> TileFunc
    VectorKernel --> VecFunc
```

Sources: [ggml/src/ggml-cuda/fattn.cu:106-167](), [ggml/src/ggml-cuda/fattn-tile.cu:4-60](), [ggml/src/ggml-cuda/fattn-vec.cuh:19-42]()

### Kernel Selection Logic

| Selection Function / Wrapper | Target Architecture / Condition | Coded Entity |
|------------------------------|---------------------------------|--------------|
| `ggml_cuda_flash_attn_ext_mma_f16_switch_ncols1` | Turing, Ampere, Hopper, Blackwell | [ggml/src/ggml-cuda/fattn.cu:132-167]() |
| `ggml_cuda_flash_attn_ext_tile` | Legacy / Non-standard head dimensions | [ggml/src/ggml-cuda/fattn-tile.cu:4-60]() |
| `flash_attn_ext_vec` | Vector-quantized KV variants | [ggml/src/ggml-cuda/fattn-vec.cuh:19-42]() |

Sources: [ggml/src/ggml-cuda/fattn.cu:132-167](), [ggml/src/ggml-cuda/fattn-tile.cu:4-60](), [ggml/src/ggml-cuda/fattn-vec.cuh:19-42]()

## MMA Implementation & Configuration

### Configuration System

The MMA path uses the `fattn_mma_config` structure to specify thread counts, batch dimensions, and pipeline stages per head size (`HEAD_SIZES_KQ`) [ggml/src/ggml-cuda/fattn-mma-f16.cuh:10-24](), [ggml/src/ggml-cuda/template-instances/generate_cu_files.py:6](). Helper methods like `ggml_cuda_fattn_mma_get_config_ampere()` and `ggml_cuda_fattn_mma_get_config_turing()` populate these settings [ggml/src/ggml-cuda/fattn-mma-f16.cuh:38-94]().

Diagram: Configuration Class Association

```mermaid
classDiagram
    class fattn_mma_config {
        +int nthreads
        +int occupancy
        +int nbatch_fa
        +int nbatch_K2
        +int nbatch_V2
        +int nbatch_combine
        +int nstages_target
        +bool Q_in_reg
    }

    class AmpereConfigGen {
        +ggml_cuda_fattn_mma_get_config_ampere()
    }

    class TuringConfigGen {
        +ggml_cuda_fattn_mma_get_config_turing()
    }

    AmpereConfigGen ..> fattn_mma_config : "creates"
    TuringConfigGen ..> fattn_mma_config : "creates"
```

Sources: [ggml/src/ggml-cuda/fattn-mma-f16.cuh:10-24](), [ggml/src/ggml-cuda/fattn-mma-f16.cuh:38-94]()

## Template Instance Generation

To handle combinatorial blowup across head sizes (`HEAD_SIZES_KQ`) and quantization types (`TYPES_KV`), a Python build script (`generate_cu_files.py`) automatically generates compilation units (`.cu` files) for tile, vector, and MMA variants [ggml/src/ggml-cuda/template-instances/generate_cu_files.py:1-119]().

Diagram: Code Generator to Compilation Units Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        GeneratorTool["TemplateInstanceGenerator"]
    end

    subgraph "CodeEntitySpace"
        Script["generate_cu_files.py"]
        TileInst["fattn-tile-instance-dkq-dv.cu"]
        VecInst["fattn-vec-instance-type.cu"]
        MmaInst["fattn-mma-f16-instance.cu"]
    end

    GeneratorTool --> Script
    Script --> TileInst
    Script --> VecInst
    Script --> MmaInst
```

Sources: [ggml/src/ggml-cuda/template-instances/generate_cu_files.py:1-119]()

## Quantization and Vector Kernels

Flash Attention supports quantized key and value representations (e.g., `GGML_TYPE_Q4_0`, `GGML_TYPE_Q8_0`), evaluated via `vec_dot_KQ_t` function pointers and dequantization routines defined in `fattn-common.cuh` [ggml/src/ggml-cuda/fattn-common.cuh:44-46](), [ggml/src/ggml-cuda/template-instances/generate_cu_files.py:11](). Additionally, `ggml_cuda_flash_attn_ext_get_f16_extra_data()` manages fallback memory buffers for unquantized or converted F16 tensors [ggml/src/ggml-cuda/fattn-common.cuh:53-85]().

Sources: [ggml/src/ggml-cuda/fattn-common.cuh:44-85](), [ggml/src/ggml-cuda/fattn-vec.cuh:19-42](), [ggml/src/ggml-cuda/template-instances/generate_cu_files.py:11-12]()

---

