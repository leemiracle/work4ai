# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a high-level introduction to the Radial Attention system, a sparse attention mechanism designed to accelerate video diffusion models with O(n log n) computational complexity. This page covers the system's purpose, key benefits, supported models, and overall architecture.

For detailed information about the core attention mechanism and sparsity patterns, see [Core Radial Attention System](#2). For specific model integration details, see [Model Integrations](#3). For usage instructions, see [Usage and Inference](#4).

## What is Radial Attention

Radial Attention is a sparse attention mechanism that reduces the computational complexity of attention from O(n²) to O(n log n) for video diffusion models. It implements physics-inspired sparsity patterns based on spatiotemporal energy decay, where attention density decreases exponentially with temporal distance between tokens.

The system works by replacing dense attention layers in pre-trained video diffusion models with sparse attention processors that enforce static attention masks. These masks maintain full attention density in the central temporal band while progressively reducing density in outer bands, creating a radial pattern that preserves video quality while dramatically reducing computational requirements.

**Sources:** [README.md:1-120]()

## Key Benefits and Performance

Radial Attention delivers significant performance improvements across multiple dimensions:

| Metric | Improvement | Context |
|--------|-------------|---------|
| Computational Complexity | O(n²) → O(n log n) | Fundamental algorithmic improvement |
| Inference Speedup | 1.8× - 3.7× | Depends on video length and model |
| Memory Savings | Up to 4.6× | For long video generation |
| Cost Reduction | Up to 4.4× | Training/tuning costs |
| Video Length Extension | 4× longer videos | With LoRA tuning |
| Attention Computation | 9× reduction | For 500-frame 720p video |

The system maintains comparable video quality to dense attention while enabling generation of significantly longer videos that would otherwise be computationally prohibitive.

**Sources:** [README.md:33-48]()

## Supported Models

Radial Attention currently supports the following video diffusion models:

### Currently Supported
- **Wan2.1-14B**: Full integration with sparse attention processors and transformers
- **HunyuanVideo**: Complete support including LoRA compatibility for length extension

### Future Support
- **Mochi-1**: Planned integration (open-source roadmap item)

Each supported model has dedicated integration modules that replace the original dense attention mechanisms with radial attention processors while preserving the model's existing functionality and compatibility with extensions like LoRA.

**Sources:** [README.md:5, 95-100]()

## System Architecture

The following diagram shows the high-level architecture of the Radial Attention system, mapping natural language concepts to actual code entities:

### Core System Components

```mermaid
graph TB
    subgraph "radial_attn/"
        RADIAL_CORE["RadialAttention Function<br/>radial_attn/attn_mask.py"]
        MASK_MAP["MaskMap Class<br/>radial_attn/attn_mask.py"]
        UTILS["Utility Functions<br/>radial_attn/utils.py"]
    end
    
    subgraph "Model-Specific Processors"
        HV_PROC["HunyuanVideoAttnSparseProcessor2_0<br/>hunyuan_video_sparse/attention_processor.py"]
        WAN_PROC["WanSparseAttnProcessor2_0<br/>wan_sparse/attention_processor.py"]
    end
    
    subgraph "Sparse Transformers"
        HV_TRANS["HunyuanVideoSparseTransformer3DModel<br/>hunyuan_video_sparse/transformer_3d.py"]
        WAN_TRANS["WanSparseTransformer3DModel<br/>wan_sparse/transformer_3d.py"]
    end
    
    subgraph "Inference Scripts"
        HV_INF["hunyuan_t2v_inference.py"]
        WAN_INF["wan_t2v_inference.py"]
        HV_SHELL["scripts/hunyuan_t2v_inference.sh"]
        WAN_SHELL["scripts/wan_t2v_inference.sh"]
    end
    
    subgraph "External Dependencies"
        FLASHINFER["FlashInfer Integration<br/>Block-Sparse Attention"]
        DIFFUSERS["Diffusers Pipeline<br/>replace_*_attention functions"]
    end
    
    RADIAL_CORE --> MASK_MAP
    MASK_MAP --> HV_PROC
    MASK_MAP --> WAN_PROC
    
    HV_PROC --> HV_TRANS
    WAN_PROC --> WAN_TRANS
    
    HV_TRANS --> HV_INF
    WAN_TRANS --> WAN_INF
    
    HV_INF --> HV_SHELL
    WAN_INF --> WAN_SHELL
    
    FLASHINFER --> MASK_MAP
    DIFFUSERS --> HV_PROC
    DIFFUSERS --> WAN_PROC
```

**Sources:** [README.md:1-120]()

### Integration Pattern

The following diagram illustrates how Radial Attention integrates with pre-trained models through dynamic attention replacement:

```mermaid
graph LR
    subgraph "Pre-trained Models"
        PTM_HV["HunyuanVideo<br/>Dense Attention Layers"]
        PTM_WAN["Wan2.1-14B<br/>Dense Attention Layers"]
    end
    
    subgraph "Replacement Functions"
        REPLACE_HV["replace_hunyuan_video_attention<br/>hunyuan_video_sparse/inference.py"]
        REPLACE_WAN["replace_wan_attention<br/>wan_sparse/inference.py"]
    end
    
    subgraph "Sparse Components"
        SPARSE_PROC["Sparse Attention Processors<br/>*SparseAttnProcessor2_0"]
        MASK_GEN["Attention Mask Generation<br/>RadialAttention function"]
        BLOCK_SPARSE["Block-Sparse Implementation<br/>FlashInfer backend"]
    end
    
    subgraph "Modified Models"
        MOD_HV["HunyuanVideo + Radial Attention<br/>O(n log n) complexity"]
        MOD_WAN["Wan2.1-14B + Radial Attention<br/>O(n log n) complexity"]
    end
    
    PTM_HV --> REPLACE_HV
    PTM_WAN --> REPLACE_WAN
    
    REPLACE_HV --> SPARSE_PROC
    REPLACE_WAN --> SPARSE_PROC
    
    SPARSE_PROC --> MASK_GEN
    MASK_GEN --> BLOCK_SPARSE
    
    BLOCK_SPARSE --> MOD_HV
    BLOCK_SPARSE --> MOD_WAN
```

**Sources:** [README.md:18-30]()

## How Radial Attention Works

Radial Attention implements a sparse attention pattern based on spatiotemporal energy decay principles:

1. **Temporal Distance Bands**: The attention map is divided into `2⌈log₂(max(f,2))⌉ - 1` bands based on temporal distance between tokens
2. **Exponential Density Decay**: Central band has full compute density, with each outer band having half the density of the previous band
3. **Diagonal Width Doubling**: Each band (except ±1) doubles the diagonal width of its predecessor
4. **Attention Sink**: Special attention pattern for enhanced performance
5. **Block-Sparse Implementation**: Efficient computation using FlashInfer backend

The system generates static attention masks during initialization and caches them using the `MaskMap` class for efficient reuse across inference steps.

**Sources:** [README.md:23-30]()

## Configuration and Usage

The system supports several key configuration parameters:

- `pattern`: Set to `'radial'` to enable sparse attention (vs `'dense'` for original behavior)
- `decay_factor`: Controls the exponential decay rate of attention density
- `dense_layers`: Specifies which layers remain dense
- `dense_timesteps`: Defines timesteps that use dense attention
- `sparsity_type`: Determines the specific sparsity pattern variant

These parameters can be configured through the inference scripts or shell scripts, allowing fine-tuning of the sparsity-performance tradeoff for specific use cases.

**Sources:** [README.md:77-94]()

---

# Page: Core Radial Attention System

# Core Radial Attention System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [radial_attn/attn_mask.py](radial_attn/attn_mask.py)

</details>



This document details the core radial attention mechanism that reduces computational complexity from O(n²) to O(n log n) through physics-inspired sparsity patterns. It covers the mathematical foundation, mask generation algorithms, and block-sparse attention implementation using FlashInfer.

For model-specific integration details, see [Model Integrations](#3). For usage and inference instructions, see [Usage and Inference](#4).

## Physics-Inspired Sparsity Design

Radial Attention implements **spatiotemporal energy decay** principles observed in physical systems, where energy dissipates exponentially with distance. This translates to attention patterns that maintain high density for temporally close tokens while reducing density exponentially for distant token pairs.

### Temporal Distance Bands

The attention mechanism divides the temporal space into `2⌈log₂(max(f,2))⌉ - 1` bands based on temporal distance between frames, where `f` is the number of frames. Each band represents a different temporal distance range with exponentially decaying compute density.

```mermaid
graph TB
    subgraph "Temporal Distance Calculation"
        FRAMES["num_frame frames"]
        DIST["dist = abs(i - j)"]
        GROUP["group = dist.bit_length()"]
        BAND["Band Assignment"]
    end
    
    subgraph "Decay Pattern"
        CENTRAL["Central Band (±0):<br/>Full Density = 1.0"]
        BAND1["Band ±1:<br/>Density = 0.5"]
        BAND2["Band ±2:<br/>Density = 0.25"]
        BANDN["Band ±N:<br/>Density = 1/2^N"]
    end
    
    subgraph "Diagonal Width Scaling"
        DIAGONAL_RULE["Diagonal Width Doubling<br/>(Except Band ±1)"]
        WIDTH_CALC["get_window_width()"]
        DECAY_LENGTH["decay_length = 2^token_per_frame.bit_length() / 2^group"]
    end
    
    FRAMES --> DIST
    DIST --> GROUP
    GROUP --> BAND
    
    BAND --> CENTRAL
    BAND --> BAND1
    BAND --> BAND2
    BAND --> BANDN
    
    GROUP --> DIAGONAL_RULE
    DIAGONAL_RULE --> WIDTH_CALC
    WIDTH_CALC --> DECAY_LENGTH
    
    CENTRAL --> DECAY_LENGTH
    BAND1 --> DECAY_LENGTH
    BAND2 --> DECAY_LENGTH
    BANDN --> DECAY_LENGTH
```

**Sources:** [radial_attn/attn_mask.py:71-91](), [README.md:27-28]()

### Sparsity Pattern Generation

The core sparsity logic implements model-specific patterns through the `get_window_width()` function, which determines attention window sizes based on temporal distance and model architecture requirements.

```mermaid
graph LR
    subgraph "Input Parameters"
        I["Frame Index i"]
        J["Frame Index j"] 
        TPF["token_per_frame"]
        ST["sparse_type='radial'"]
        DF["decay_factor"]
        MT["model_type"]
    end
    
    subgraph "Distance Calculation"
        DIST_CALC["dist = abs(i - j)"]
        GROUP_CALC["group = dist.bit_length()"]
    end
    
    subgraph "Model-Specific Rules"
        WAN_RULE["WAN Model:<br/>dist < 1: full width<br/>dist == 1: half width"]
        HUN_RULE["HunyuanVideo:<br/>dist <= 1: full width"]
    end
    
    subgraph "Decay Computation" 
        DECAY_COMP["decay_length = 2^token_per_frame.bit_length() / 2^group * decay_factor"]
        THRESHOLD["threshold = block_size (128)"]
        FINAL_WIDTH["Final Window Width"]
    end
    
    I --> DIST_CALC
    J --> DIST_CALC
    DIST_CALC --> GROUP_CALC
    
    MT --> WAN_RULE
    MT --> HUN_RULE
    
    GROUP_CALC --> DECAY_COMP
    DF --> DECAY_COMP
    TPF --> DECAY_COMP
    
    DECAY_COMP --> THRESHOLD
    THRESHOLD --> FINAL_WIDTH
    
    WAN_RULE --> FINAL_WIDTH
    HUN_RULE --> FINAL_WIDTH
```

**Sources:** [radial_attn/attn_mask.py:71-91]()

## Computational Complexity Reduction

### Dense vs. Sparse Complexity Analysis

| Attention Type | Complexity | Memory Usage | Computation Pattern |
|---------------|------------|--------------|-------------------|
| Dense Attention | O(n²) | Full attention matrix | All token pairs computed |
| Radial Attention | O(n log n) | Block-sparse representation | Exponentially decaying bands |

### Diagonal Split Optimization

The `get_diagonal_split_mask()` function implements frequency reduction for very sparse regions by computing modular arithmetic on temporal distances, further reducing computation when decay lengths fall below the block size threshold.

```mermaid
graph TD
    subgraph "Diagonal Split Logic"
        INPUT_DIST["Input: dist = abs(i - j)"]
        GROUP_BIT["group = dist.bit_length()"]
        DECAY_LEN["decay_length = 2^token_per_frame.bit_length() / 2^group"]
        THRESHOLD_CHECK{"decay_length >= threshold?"}
    end
    
    subgraph "Full Density Path"
        FULL_MASK["Return torch.ones()<br/>(Full attention)"]
    end
    
    subgraph "Sparse Split Path"
        SPLIT_FACTOR["split_factor = threshold / decay_length"]
        MODULAR["modular = dist % split_factor"]
        MOD_CHECK{"modular == 0?"}
        MOD_ONES["torch.ones()"]
        MOD_ZEROS["torch.zeros()"]
    end
    
    INPUT_DIST --> GROUP_BIT
    GROUP_BIT --> DECAY_LEN
    DECAY_LEN --> THRESHOLD_CHECK
    
    THRESHOLD_CHECK -->|"Yes"| FULL_MASK
    THRESHOLD_CHECK -->|"No"| SPLIT_FACTOR
    
    SPLIT_FACTOR --> MODULAR
    MODULAR --> MOD_CHECK
    MOD_CHECK -->|"Yes"| MOD_ONES
    MOD_CHECK -->|"No"| MOD_ZEROS
```

**Sources:** [radial_attn/attn_mask.py:55-70]()

## Mask Generation Process

### MaskMap Class Architecture

The `MaskMap` class manages mask generation and caching to avoid recomputation across multiple attention calls within the same video sequence.

```mermaid
classDiagram
    class MaskMap {
        +int video_token_num
        +int num_frame  
        +torch.Tensor log_mask
        +__init__(video_token_num, num_frame)
        +queryLogMask(query, sparse_type, block_size, decay_factor, model_type)
    }
    
    class gen_log_mask_shrinked {
        <<function>>
        +query: torch.Tensor
        +s: int
        +video_token_num: int 
        +num_frame: int
        +block_size: int
        +sparse_type: str
        +decay_factor: float
        +model_type: str
        +returns torch.Tensor
    }
    
    class shrinkMaskStrict {
        <<function>>
        +mask: torch.Tensor
        +block_size: int
        +returns torch.Tensor
    }
    
    MaskMap --> gen_log_mask_shrinked : "calls on first access"
    gen_log_mask_shrinked --> shrinkMaskStrict : "processes frame pairs"
    gen_log_mask_shrinked --> get_window_width : "determines attention windows"
    gen_log_mask_shrinked --> get_diagonal_split_mask : "handles sparsity splits"
```

**Sources:** [radial_attn/attn_mask.py:135-149]()

### Frame-Pair Processing Algorithm

The mask generation processes each frame pair individually to create the final sparse attention pattern. This approach optimizes memory usage while building the complete sparsity structure.

```mermaid
flowchart TD
    START["gen_log_mask_shrinked()"]
    INIT["Initialize final_log_mask<br/>Set text regions to True"]
    
    subgraph "Frame Pair Loop"
        FRAME_I["For each frame i"]
        FRAME_J["For each frame j"]
        
        subgraph "Local Mask Generation"
            SINK_CHECK{"j == 0?<br/>(Attention Sink)"}
            FULL_MASK["local_mask = torch.ones()"]
            WINDOW_CALC["window_width = get_window_width()"]
            DIAGONAL_MASK["Diagonal attention pattern"]
            SPLIT_MASK["get_diagonal_split_mask()"]
            COMBINE["local_mask = AND(diagonal, split)"]
        end
        
        subgraph "Block Processing"
            PADDING["Pad local_mask to block boundaries"]
            SHRINK["shrinkMaskStrict() - block density analysis"]
            MERGE["Merge into final_log_mask"]
        end
    end
    
    OUTPUT["Return block-sparse mask"]
    
    START --> INIT
    INIT --> FRAME_I
    FRAME_I --> FRAME_J
    FRAME_J --> SINK_CHECK
    
    SINK_CHECK -->|"Yes"| FULL_MASK
    SINK_CHECK -->|"No"| WINDOW_CALC
    WINDOW_CALC --> DIAGONAL_MASK
    DIAGONAL_MASK --> SPLIT_MASK
    SPLIT_MASK --> COMBINE
    
    FULL_MASK --> PADDING
    COMBINE --> PADDING
    PADDING --> SHRINK
    SHRINK --> MERGE
    MERGE --> FRAME_J
    FRAME_J --> OUTPUT
```

**Sources:** [radial_attn/attn_mask.py:92-133]()

## Block-Sparse Attention Implementation

### FlashInfer Integration

The radial attention system integrates with FlashInfer's block-sparse attention backend to achieve hardware-optimized performance. The integration requires converting boolean attention masks into FlashInfer's CSR (Compressed Sparse Row) format.

```mermaid
graph TB
    subgraph "RadialAttention Function Flow"
        INPUT["Input: query, key, value<br/>mask_map, sparsity_type<br/>block_size, decay_factor"]
        PAD["pad_qkv() - Pad to block_size boundaries"]
        MASK_QUERY["mask_map.queryLogMask()"]
        
        subgraph "FlashInfer Setup"
            WORKSPACE["workspace_buffer allocation<br/>128MB GPU memory"]
            BSR_WRAPPER["BlockSparseAttentionWrapper<br/>backend='fa2'"]
            
            subgraph "CSR Format Conversion"
                INDPTR["get_indptr_from_mask()<br/>Row block pointers"]
                INDICES["get_indices_from_mask()<br/>Column block indices"]
            end
            
            PLAN["bsr_wrapper.plan()<br/>Configure attention geometry"]
        end
        
        EXECUTE["bsr_wrapper.run(query, key, value)"]
        UNPAD["Return original sequence length"]
    end
    
    INPUT --> PAD
    PAD --> MASK_QUERY
    MASK_QUERY --> WORKSPACE
    WORKSPACE --> BSR_WRAPPER
    BSR_WRAPPER --> INDPTR
    BSR_WRAPPER --> INDICES
    INDPTR --> PLAN
    INDICES --> PLAN
    PLAN --> EXECUTE
    EXECUTE --> UNPAD
```

**Sources:** [radial_attn/attn_mask.py:150-181]()

### CSR Format Conversion Functions

The FlashInfer backend requires attention masks in Compressed Sparse Row format, implemented through two key conversion functions:

| Function | Purpose | Input | Output |
|----------|---------|--------|--------|
| `get_indptr_from_mask()` | Row block pointers | Boolean mask | `indptr[MB+1]` array |
| `get_indices_from_mask()` | Column block indices | Boolean mask | `indices[nnz]` array |

```mermaid
graph LR
    subgraph "Boolean Mask"
        MASK["Block-sparse boolean tensor<br/>[MB x NB]"]
    end
    
    subgraph "CSR Conversion"
        ROW_COUNT["mask.sum(dim=1)<br/>Count non-zero blocks per row"]
        CUMSUM["torch.cumsum()<br/>Cumulative block counts"]
        INDPTR_OUT["indptr tensor<br/>[MB + 1]"]
        
        NONZERO["torch.nonzero(mask)"]
        COL_IDX["nonzero_indices[:, 1]"]
        INDICES_OUT["indices tensor<br/>[nnz]"]
    end
    
    subgraph "FlashInfer Input"
        PLAN_CALL["bsr_wrapper.plan(<br/>indptr=indptr,<br/>indices=indices,<br/>M=seqlen, N=seqlen,<br/>R=block_size, C=block_size<br/>)"]
    end
    
    MASK --> ROW_COUNT
    ROW_COUNT --> CUMSUM
    CUMSUM --> INDPTR_OUT
    
    MASK --> NONZERO
    NONZERO --> COL_IDX
    COL_IDX --> INDICES_OUT
    
    INDPTR_OUT --> PLAN_CALL
    INDICES_OUT --> PLAN_CALL
```

**Sources:** [radial_attn/attn_mask.py:5-24]()

### Memory-Efficient Block Shrinking

The `shrinkMaskStrict()` function analyzes block density patterns to determine which blocks contain sufficient attention computation to warrant inclusion in the sparse representation.

```mermaid
flowchart TD
    INPUT_MASK["Input mask [seqlen x seqlen]"]
    RESHAPE["Reshape to blocks<br/>[block_num, block_size, block_num, block_size]"]
    
    subgraph "Density Analysis"
        COL_DENSITY["col_densities = mask.sum(dim=1) / block_size"]
        NON_ZERO["non_zero_densities = col_densities > 0"]
        HIGH_DENSITY["high_density_cols = col_densities > 1/3"]
        FRAC_CALC["frac_high_density_cols = high_density.sum() / non_zero.sum()"]
    end
    
    subgraph "Block Decision"
        BLOCK_THRESH["block_mask = frac_high_density_cols > 0.6"]
        BOUNDARY_FIX["Set first/last blocks = True"]
    end
    
    OUTPUT_BLOCK["Return block_mask"]
    
    INPUT_MASK --> RESHAPE
    RESHAPE --> COL_DENSITY
    COL_DENSITY --> NON_ZERO
    COL_DENSITY --> HIGH_DENSITY
    NON_ZERO --> FRAC_CALC
    HIGH_DENSITY --> FRAC_CALC
    FRAC_CALC --> BLOCK_THRESH
    BLOCK_THRESH --> BOUNDARY_FIX
    BOUNDARY_FIX --> OUTPUT_BLOCK
```

**Sources:** [radial_attn/attn_mask.py:26-38]()

---

# Page: Attention Mask Generation

# Attention Mask Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [radial_attn/attn_mask.py](radial_attn/attn_mask.py)

</details>



This document covers the attention mask generation system that creates sparse attention patterns for the Radial Attention mechanism. The system generates block-sparse masks based on physics-inspired temporal decay patterns and integrates with FlashInfer for efficient computation.

For information about how these masks are used in specific model integrations, see [HunyuanVideo Integration](#3.1) and [WAN Model Integration](#3.2). For the broader context of the Radial Attention system, see [Core Radial Attention System](#2).

## Core Architecture

The attention mask generation system consists of several key components that work together to create and manage sparse attention patterns:

### RadialAttention Function Architecture

```mermaid
graph TB
    subgraph "RadialAttention Function Flow"
        RA_INPUT["RadialAttention(query, key, value, mask_map, sparsity_type, block_size, decay_factor, model_type)"]
        PAD_QKV["pad_qkv(query/key/value, block_size=128)"]
        QUERY_MASK["mask_map.queryLogMask()"]
        FLASHINFER_SETUP["FlashInfer BlockSparseAttentionWrapper setup"]
        GET_INDPTR["get_indptr_from_mask(mask, query)"]
        GET_INDICES["get_indices_from_mask(mask, query)"]
        BSR_PLAN["bsr_wrapper.plan()"]
        BSR_RUN["bsr_wrapper.run(query, key, value)"]
        TRIM_OUTPUT["Return o[:orig_seqlen, :, :]"]
    end
    
    RA_INPUT --> PAD_QKV
    PAD_QKV --> QUERY_MASK
    QUERY_MASK --> FLASHINFER_SETUP
    FLASHINFER_SETUP --> GET_INDPTR
    FLASHINFER_SETUP --> GET_INDICES
    GET_INDPTR --> BSR_PLAN
    GET_INDICES --> BSR_PLAN
    BSR_PLAN --> BSR_RUN
    BSR_RUN --> TRIM_OUTPUT
```

Sources: [radial_attn/attn_mask.py:150-180]()

### MaskMap Class and Caching System

```mermaid
graph LR
    subgraph "MaskMap Class Structure"
        MASKMAP_INIT["MaskMap.__init__(video_token_num, num_frame)"]
        MASKMAP_QUERY["queryLogMask(query, sparse_type, block_size, decay_factor, model_type)"]
        CACHE_CHECK{"self.log_mask is None?"}
        GEN_MASK["gen_log_mask_shrinked()"]
        USE_CACHED["Use cached self.log_mask"]
        RETURN_MASK["Return log_mask with video portion updated"]
    end
    
    MASKMAP_INIT --> MASKMAP_QUERY
    MASKMAP_QUERY --> CACHE_CHECK
    CACHE_CHECK -->|"Yes"| GEN_MASK
    CACHE_CHECK -->|"No"| USE_CACHED
    GEN_MASK --> RETURN_MASK
    USE_CACHED --> RETURN_MASK
```

Sources: [radial_attn/attn_mask.py:135-148]()

## Sparse Mask Generation Process

The core mask generation follows a physics-inspired radial pattern that creates temporal decay bands:

### Radial Pattern Generation Logic

```mermaid
graph TB
    subgraph "gen_log_mask_shrinked Function"
        INIT_MASK["Initialize final_log_mask with zeros"]
        CALC_PARAMS["Calculate token_per_frame, video_text_border"]
        SET_BORDER["Set text region to True"]
        FRAME_LOOP["for i in range(num_frame)"]
        FRAME_INNER_LOOP["for j in range(num_frame)"]
        
        subgraph "Local Mask Generation"
            CHECK_SINK{"j == 0 (attention sink)?"}
            FULL_ATTENTION["Set local_mask to all True"]
            CALC_WINDOW["get_window_width(i, j, ...)"]
            DIAGONAL_MASK["Apply diagonal window mask"]
            SPLIT_MASK["get_diagonal_split_mask(i, j, ...)"]
            COMBINE_MASKS["Logical AND of diagonal and split masks"]
        end
        
        BLOCK_PROCESS["Process into block format with padding"]
        SHRINK_MASK["shrinkMaskStrict(padded_local_mask)"]
        UPDATE_FINAL["Update final_log_mask with block_mask"]
    end
    
    INIT_MASK --> CALC_PARAMS
    CALC_PARAMS --> SET_BORDER
    SET_BORDER --> FRAME_LOOP
    FRAME_LOOP --> FRAME_INNER_LOOP
    FRAME_INNER_LOOP --> CHECK_SINK
    CHECK_SINK -->|"Yes"| FULL_ATTENTION
    CHECK_SINK -->|"No"| CALC_WINDOW
    CALC_WINDOW --> DIAGONAL_MASK
    DIAGONAL_MASK --> SPLIT_MASK
    SPLIT_MASK --> COMBINE_MASKS
    FULL_ATTENTION --> BLOCK_PROCESS
    COMBINE_MASKS --> BLOCK_PROCESS
    BLOCK_PROCESS --> SHRINK_MASK
    SHRINK_MASK --> UPDATE_FINAL
```

Sources: [radial_attn/attn_mask.py:92-133]()

### Window Width Calculation

The system calculates attention window widths based on temporal distance and model-specific patterns:

| Model Type | Distance Condition | Window Width Formula |
|------------|-------------------|---------------------|
| `"wan"` | `dist < 1` | `token_per_frame` |
| `"wan"` | `dist == 1` | `token_per_frame // 2` |
| `"hunyuan"` | `dist <= 1` | `token_per_frame` |
| Both | `dist > 1` | `2^token_per_frame.bit_length() / 2^group * decay_factor` |

The exponential decay pattern follows: `decay_length = 2^token_per_frame.bit_length() / 2^group * decay_factor` where `group = dist.bit_length()`.

Sources: [radial_attn/attn_mask.py:71-91]()

## Block-Sparse Representation

The system converts dense attention patterns into block-sparse format for efficient computation:

### Block-Sparse Conversion Pipeline

```mermaid
graph LR
    subgraph "Block-Sparse Conversion"
        DENSE_MASK["Dense Attention Mask (seqlen x seqlen)"]
        PAD_QKV_FUNC["pad_qkv() - Pad to block_size multiple"]
        SHRINK_FUNC["shrinkMaskStrict() - Convert to block mask"]
        
        subgraph "FlashInfer Format"
            GET_INDPTR_FUNC["get_indptr_from_mask()"]
            GET_INDICES_FUNC["get_indices_from_mask()"]
            INDPTR_TENSOR["indptr tensor (block row pointers)"]
            INDICES_TENSOR["indices tensor (block column indices)"]
        end
    end
    
    DENSE_MASK --> PAD_QKV_FUNC
    PAD_QKV_FUNC --> SHRINK_FUNC
    SHRINK_FUNC --> GET_INDPTR_FUNC
    SHRINK_FUNC --> GET_INDICES_FUNC
    GET_INDPTR_FUNC --> INDPTR_TENSOR
    GET_INDICES_FUNC --> INDICES_TENSOR
```

Sources: [radial_attn/attn_mask.py:5-24](), [radial_attn/attn_mask.py:26-38](), [radial_attn/attn_mask.py:40-53]()

### Block Density Analysis

The `shrinkMaskStrict` function analyzes block density to determine which blocks to include:

```python
# Block inclusion criteria from shrinkMaskStrict
col_densities = mask.sum(dim=1) / block_size
non_zero_densities = col_densities > 0
high_density_cols = col_densities > 1/3
frac_high_density_cols = high_density_cols.sum(dim=-1) / (non_zero_densities.sum(dim=-1) + 1e-9)
block_mask = frac_high_density_cols > 0.6
```

A block is included if more than 60% of its non-zero columns have density > 1/3.

Sources: [radial_attn/attn_mask.py:26-38]()

## FlashInfer Integration

The system integrates with FlashInfer's block-sparse attention implementation:

### FlashInfer Wrapper Configuration

```mermaid
graph TB
    subgraph "FlashInfer Integration"
        WORKSPACE["workspace_buffer = torch.empty(128MB)"]
        BSR_WRAPPER["BlockSparseAttentionWrapper(workspace_buffer, backend='fa2')"]
        
        subgraph "Planning Phase"
            PLAN_CALL["bsr_wrapper.plan()"]
            PLAN_PARAMS["indptr, indices, M, N, R, C, num_qo_heads, num_kv_heads, head_dim"]
        end
        
        subgraph "Execution Phase"
            RUN_CALL["bsr_wrapper.run(query, key, value)"]
            OUTPUT["Sparse attention output"]
        end
    end
    
    WORKSPACE --> BSR_WRAPPER
    BSR_WRAPPER --> PLAN_CALL
    PLAN_PARAMS --> PLAN_CALL
    PLAN_CALL --> RUN_CALL
    RUN_CALL --> OUTPUT
```

The FlashInfer integration uses these key parameters:
- `M`, `N`: Sequence length
- `R`, `C`: Block size (typically 128x128)
- `indptr`: Row block pointers
- `indices`: Column block indices
- `backend`: "fa2" for FlashAttention-2

Sources: [radial_attn/attn_mask.py:159-179]()

## Configuration Parameters

The mask generation system accepts several configuration parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `sparsity_type` | `str` | `"radial"` | Type of sparsity pattern |
| `block_size` | `int` | `128` | Block size for sparse representation |
| `decay_factor` | `float` | `1.0` | Exponential decay rate for temporal bands |
| `model_type` | `str` | `None` | Model-specific pattern (`"hunyuan"`, `"wan"`) |
| `video_token_num` | `int` | - | Total number of video tokens |
| `num_frame` | `int` | - | Number of video frames |

### Attention Sink Pattern

The system implements an "attention sink" pattern where the first frame (`j == 0`) receives full attention from all other frames. This ensures critical temporal information is preserved.

Sources: [radial_attn/attn_mask.py:108-109]()

## Memory and Performance Considerations

The mask generation system includes several optimizations:

1. **Memory-Friendly Generation**: Uses `gen_log_mask_shrinked` to generate masks frame-pair by frame-pair rather than all at once
2. **Mask Caching**: `MaskMap` caches generated masks to avoid recomputation
3. **Block-Sparse Format**: Reduces memory usage and enables efficient FlashInfer computation
4. **Padding Optimization**: `pad_qkv` ensures tensor dimensions are multiples of block size

The system reports sparsity levels during generation, typically achieving significant sparsity (printed as `mask sparsity: {1 - final_log_mask.sum() / final_log_mask.numel()}`).

Sources: [radial_attn/attn_mask.py:92-133](), [radial_attn/attn_mask.py:135-148]()

---

# Page: Utilities and Helpers

# Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [radial_attn/utils.py](radial_attn/utils.py)

</details>



This page documents the utility functions and helper components that support the core radial attention system. These utilities provide essential functionality for reproducibility, debugging, and system configuration across the codebase.

For information about the core attention mask generation, see [Attention Mask Generation](#2.1). For model-specific integrations that use these utilities, see [Model Integrations](#3).

## Core Utility Functions

The radial attention system includes several utility functions that ensure consistent behavior across different execution environments and provide common functionality needed by various components.

### Reproducibility Control

The primary utility function is `set_seed()`, which provides comprehensive random seed control across all major libraries used in the system.

| Function | Purpose | Libraries Affected |
|----------|---------|-------------------|
| `set_seed(seed)` | Set random seed for reproducibility | random, numpy, torch, CUDA, cuDNN |

The `set_seed()` function [radial_attn/utils.py:6-16]() configures deterministic behavior by:

- Setting Python's built-in `random` module seed
- Configuring `PYTHONHASHSEED` environment variable  
- Setting NumPy random seed
- Setting PyTorch CPU and GPU random seeds
- Enabling deterministic cuDNN operations
- Disabling cuDNN benchmark mode for consistency

**Sources:** [radial_attn/utils.py:1-16]()

## Utility Integration Architecture

The following diagram shows how the utility functions integrate with the broader radial attention system:

```mermaid
graph TB
    subgraph "radial_attn/utils.py"
        set_seed["set_seed(seed)"]
    end
    
    subgraph "Random Number Generators"
        python_random["random module"]
        numpy_random["np.random"]
        torch_cpu["torch CPU RNG"]
        torch_cuda["torch CUDA RNG"]
        cudnn["cuDNN operations"]
    end
    
    subgraph "System Components Using Utilities"
        inference_scripts["Inference Scripts<br/>hunyuan_t2v_inference.py<br/>wan_t2v_inference.py"]
        mask_generation["Mask Generation<br/>radial_attn/attn_mask.py"]
        model_processors["Attention Processors<br/>Various sparse processors"]
    end
    
    subgraph "External Libraries"
        pytorch["PyTorch Framework"]
        numpy["NumPy"]
        python_std["Python Standard Library"]
    end
    
    set_seed --> python_random
    set_seed --> numpy_random
    set_seed --> torch_cpu
    set_seed --> torch_cuda
    set_seed --> cudnn
    
    inference_scripts --> set_seed
    mask_generation --> set_seed
    model_processors --> set_seed
    
    python_random --> python_std
    numpy_random --> numpy
    torch_cpu --> pytorch
    torch_cuda --> pytorch
    cudnn --> pytorch
```

**Sources:** [radial_attn/utils.py:1-16]()

## Seed Configuration Workflow

The following diagram details the `set_seed()` function's comprehensive approach to ensuring reproducible execution:

```mermaid
graph TD
    start["set_seed(seed)"]
    
    subgraph "Python Environment"
        python_seed["random.seed(seed)"]
        hash_seed["os.environ['PYTHONHASHSEED'] = str(seed)"]
    end
    
    subgraph "NumPy Configuration"
        numpy_seed["np.random.seed(seed)"]
    end
    
    subgraph "PyTorch CPU Configuration"
        torch_manual["torch.manual_seed(seed)"]
    end
    
    subgraph "PyTorch GPU Configuration"  
        torch_cuda_seed["torch.cuda.manual_seed(seed)"]
    end
    
    subgraph "cuDNN Configuration"
        cudnn_deterministic["torch.backends.cudnn.deterministic = True"]
        cudnn_benchmark["torch.backends.cudnn.benchmark = False"]
    end
    
    reproducible_state["Reproducible Execution State"]
    
    start --> python_seed
    start --> hash_seed
    start --> numpy_seed
    start --> torch_manual
    start --> torch_cuda_seed
    start --> cudnn_deterministic
    start --> cudnn_benchmark
    
    python_seed --> reproducible_state
    hash_seed --> reproducible_state
    numpy_seed --> reproducible_state
    torch_manual --> reproducible_state
    torch_cuda_seed --> reproducible_state
    cudnn_deterministic --> reproducible_state
    cudnn_benchmark --> reproducible_state
```

**Sources:** [radial_attn/utils.py:6-16]()

## Usage Patterns

### Inference Script Integration

The `set_seed()` function is typically called at the beginning of inference scripts to ensure consistent results across runs. This is particularly important for video generation tasks where slight variations in random number generation can lead to significantly different outputs.

### Development and Testing

During development and testing, the utility provides deterministic behavior that enables:
- Reproducible debugging sessions
- Consistent performance benchmarking  
- Reliable integration testing
- Comparable experimental results

### Configuration Requirements

The function configures multiple aspects of the execution environment:

| Configuration | Purpose | Impact |
|---------------|---------|---------|
| `deterministic = True` | Force deterministic cuDNN operations | Slower but reproducible convolutions |
| `benchmark = False` | Disable cuDNN auto-tuning | Consistent performance across runs |
| `PYTHONHASHSEED` | Control hash randomization | Reproducible dictionary ordering |

**Sources:** [radial_attn/utils.py:6-16]()

## Future Utility Extensions

While the current utility module contains only the `set_seed()` function, the modular design allows for easy extension with additional helper functions as the system evolves. Common utility patterns that may be added include configuration validation, device management, and performance monitoring functions.

**Sources:** [radial_attn/utils.py:1-16]()

---

# Page: Model Integrations

# Model Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [radial_attn/models/hunyuan/inference.py](radial_attn/models/hunyuan/inference.py)
- [radial_attn/models/wan/inference.py](radial_attn/models/wan/inference.py)

</details>



This document describes how Radial Attention integrates with pre-trained video diffusion models through a plugin architecture that replaces dense attention mechanisms with sparse radial attention processors. The integration system supports HunyuanVideo and Wan models, with planned support for additional models.

For detailed implementation of specific model integrations, see [HunyuanVideo Integration](#3.1) and [WAN Model Integration](#3.2). For core radial attention mechanisms, see [Core Radial Attention System](#2).

## Integration Architecture Overview

The Radial Attention system uses a **replacement-based integration pattern** that dynamically substitutes attention processors in pre-trained models without requiring model architecture changes or retraining.

### Integration Pattern Flow

```mermaid
graph TD
    PretrainedModel["Pretrained Model Pipeline"]
    LoadModel["Load Model with Dense Attention"]
    ReplaceFunction["replace_*_attention()"]
    ConfigParams["Configuration Parameters"]
    MaskMapInit["MaskMap Initialization"]
    ProcessorReplacement["Attention Processor Replacement"]
    SparseTransformer["Sparse Transformer Forward Pass"]
    ModifiedModel["Modified Model with Radial Attention"]

    PretrainedModel --> LoadModel
    ConfigParams --> ReplaceFunction
    LoadModel --> ReplaceFunction
    ReplaceFunction --> MaskMapInit
    ReplaceFunction --> ProcessorReplacement
    ReplaceFunction --> SparseTransformer
    MaskMapInit --> ModifiedModel
    ProcessorReplacement --> ModifiedModel
    SparseTransformer --> ModifiedModel
```

Sources: [radial_attn/models/hunyuan/inference.py:7-47](), [radial_attn/models/wan/inference.py:7-41]()

### Common Integration Components

The integration system consists of several key components shared across model implementations:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `MaskMap` | Manages attention mask generation and caching | Initialized with video dimensions |
| Attention Processor | Replaces dense attention with sparse radial attention | Model-specific: `HunyuanVideoAttnSparseProcessor2_0`, `WanSparseAttnProcessor2_0` |
| Sparse Transformer | Modifies forward pass for block-sparse attention | `replace_sparse_forward()` |
| Layer Indexing | Assigns layer indices for configuration | Iterates through transformer blocks |

Sources: [radial_attn/models/hunyuan/inference.py:21-26](), [radial_attn/models/wan/inference.py:22-27]()

## Replacement Function Pattern

Both HunyuanVideo and Wan integrations follow a consistent replacement pattern implemented through dedicated functions:

### Function Signature and Parameters

```mermaid
graph LR
    ReplaceFunction["replace_*_attention()"]
    Pipeline["pipe"]
    Dimensions["height, width, num_frames"]
    DenseConfig["dense_layers, dense_timesteps"]
    SparsityConfig["decay_factor, sparsity_type"]
    
    Pipeline --> ReplaceFunction
    Dimensions --> ReplaceFunction
    DenseConfig --> ReplaceFunction
    SparsityConfig --> ReplaceFunction
    
    ReplaceFunction --> TokenCalculation["Token Number Calculation"]
    ReplaceFunction --> MaskMapCreation["MaskMap Creation"]
    ReplaceFunction -->ProcessorConfig["Attention Processor Configuration"]
    ReplaceFunction --> LayerIteration["Layer Index Assignment"]
    ReplaceFunction --> AttentionReplacement["Attention Module Replacement"]
```

### Core Configuration Parameters

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `dense_layers` | `int` | Number of layers to keep dense | `0` |
| `dense_timesteps` | `int` | Number of timesteps to keep dense | `0` |
| `decay_factor` | `float` | Exponential decay factor for sparsity pattern | `1.0` |
| `sparsity_type` | `str` | Type of sparsity pattern | `"radial"` |

Sources: [radial_attn/models/hunyuan/inference.py:12-16](), [radial_attn/models/wan/inference.py:12-16]()

## Token Dimension Calculation

Each model integration includes model-specific logic for calculating video token dimensions based on VAE scaling factors and patch sizes:

### HunyuanVideo Token Calculation

```mermaid
graph TD
    InputFrames["num_frames"]
    VAEScale["pipe.vae_scale_factor_temporal"]
    PatchSize["pipe.transformer.config.patch_size"]
    SpatialScale["pipe.vae_scale_factor_spatial"]
    
    FrameCalc["num_frames = 1 + (num_frames - 1) // vae_scale_factor_temporal"]
    ModValue["mod_value = vae_scale_factor_spatial * patch_size"]
    FrameSize["frame_size = (height // mod_value) * (width // mod_value)"]
    
    InputFrames --> FrameCalc
    VAEScale --> FrameCalc
    PatchSize --> ModValue
    SpatialScale --> ModValue
    ModValue --> FrameSize
```

Sources: [radial_attn/models/hunyuan/inference.py:17-19]()

### Wan Token Calculation

```mermaid
graph TD
    InputFrames["num_frames"]
    VAETemporal["pipe.vae_scale_factor_temporal"]
    PatchTemp["pipe.transformer.config.patch_size[0]"]
    PatchSpatial["pipe.transformer.config.patch_size[1]"]
    VAESpatial["pipe.vae_scale_factor_spatial"]
    
    FrameCalc["num_frames = 1 + num_frames // (vae_scale_factor_temporal * patch_size[0])"]
    ModValue["mod_value = vae_scale_factor_spatial * patch_size[1]"]
    FrameSize["frame_size = (height // mod_value) * (width // mod_value)"]
    
    InputFrames --> FrameCalc
    VAETemporal --> FrameCalc
    PatchTemp --> FrameCalc
    PatchSpatial --> ModValue
    VAESpatial --> ModValue
    ModValue --> FrameSize
```

Sources: [radial_attn/models/wan/inference.py:18-20]()

## Attention Processor Replacement Process

The integration process iterates through transformer layers and replaces attention processors:

### Layer Indexing and Replacement

```mermaid
graph TD
    TransformerBlocks["pipe.transformer.transformer_blocks"]
    SingleBlocks["pipe.transformer.single_transformer_blocks"]
    LayerIteration["Layer Index Assignment"]
    AttentionSearch["Search for Attention Modules"]
    ProcessorReplacement["Set New Attention Processor"]
    
    TransformerBlocks --> LayerIteration
    SingleBlocks --> LayerIteration
    LayerIteration --> AttentionSearch
    AttentionSearch --> ProcessorCheck{"Has processor.layer_idx?"}
    ProcessorCheck -->|Yes| ProcessorReplacement
    ProcessorCheck -->|No| Skip["Skip Module"]
    
    ProcessorReplacement --> AttnModule["AttnModule(layer_idx)"]
```

The replacement process searches for `Attention` modules and assigns new processors based on layer indices:

**HunyuanVideo Layer Assignment:**
- `transformer_blocks`: layers 0-19
- `single_transformer_blocks`: layers 20+ (offset by 20)

**Wan Layer Assignment:**
- `blocks`: sequential layer numbering starting from 0

Sources: [radial_attn/models/hunyuan/inference.py:34-47](), [radial_attn/models/wan/inference.py:35-41]()

## Supported Model Matrix

| Model | Status | Attention Processor | Transformer Blocks | Integration Function |
|-------|--------|-------------------|-------------------|---------------------|
| HunyuanVideo | ✅ Supported | `HunyuanVideoAttnSparseProcessor2_0` | `transformer_blocks` + `single_transformer_blocks` | `replace_hunyuan_attention` |
| Wan2.1-14B | ✅ Supported | `WanSparseAttnProcessor2_0` | `blocks` | `replace_wan_attention` |
| Mochi-1 | 🚧 Planned | TBD | TBD | TBD |

Sources: [README.md:95-100](), [radial_attn/models/hunyuan/inference.py:3](), [radial_attn/models/wan/inference.py:3]()

## Integration Output and Logging

Both integration functions provide detailed logging of the replacement process:

```
Replacing {Model} attention with {sparsity_type} attention
video token num: {video_token_num}, num frames: {num_frames}
dense layers: {dense_layers}, dense timesteps: {dense_timesteps}, decay factor: {decay_factor}
```

This logging helps verify correct configuration and debug integration issues during model setup.

Sources: [radial_attn/models/hunyuan/inference.py:28-30](), [radial_attn/models/wan/inference.py:29-31]()

---

# Page: HunyuanVideo Integration

# HunyuanVideo Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [radial_attn/models/hunyuan/attention.py](radial_attn/models/hunyuan/attention.py)
- [radial_attn/models/hunyuan/inference.py](radial_attn/models/hunyuan/inference.py)
- [radial_attn/models/hunyuan/sparse_transformer.py](radial_attn/models/hunyuan/sparse_transformer.py)

</details>



This document covers the integration of Radial Attention with the HunyuanVideo model, including the sparse attention processors, transformer modifications, and inference pipeline adaptations. The integration enables efficient video generation with reduced memory usage and improved performance while maintaining output quality.

For information about the core radial attention mechanism, see [Core Radial Attention System](#2). For usage instructions, see [HunyuanVideo Inference](#4.1).

## Integration Architecture

The HunyuanVideo integration follows a plugin architecture that replaces standard attention processors with sparse equivalents while preserving the original model structure and weights.

### Integration Flow Diagram

```mermaid
graph TD
    subgraph "Original HunyuanVideo Pipeline"
        ORIG_PIPE["HunyuanVideoPipeline"]
        ORIG_TRANS["HunyuanVideoTransformer3DModel"]
        ORIG_BLOCKS["transformer_blocks + single_transformer_blocks"]
        ORIG_ATTN["Standard Attention Processors"]
    end
    
    subgraph "Radial Attention Integration"
        REPLACE_FUNC["replace_hunyuan_attention()"]
        MASK_MAP["MaskMap(video_token_num, num_frame)"]
        SPARSE_PROC["HunyuanVideoAttnSparseProcessor2_0"]
        REPLACE_FORWARD["replace_sparse_forward()"]
    end
    
    subgraph "Modified HunyuanVideo Pipeline"
        MOD_PIPE["HunyuanVideoPipelineSparse.__call__"]
        MOD_TRANS["HunyuanVideoTransformer3DModelSparse.forward"]
        MOD_BLOCKS["Sparse transformer blocks"]
        MOD_ATTN["Sparse Attention Processors"]
    end
    
    subgraph "Configuration Parameters"
        CONFIG["dense_layers, dense_timesteps, decay_factor, sparsity_type"]
    end
    
    ORIG_PIPE --> REPLACE_FUNC
    ORIG_TRANS --> REPLACE_FUNC
    ORIG_BLOCKS --> REPLACE_FUNC
    ORIG_ATTN --> REPLACE_FUNC
    
    CONFIG --> REPLACE_FUNC
    REPLACE_FUNC --> MASK_MAP
    REPLACE_FUNC --> SPARSE_PROC
    REPLACE_FUNC --> REPLACE_FORWARD
    
    MASK_MAP --> MOD_ATTN
    SPARSE_PROC --> MOD_ATTN
    REPLACE_FORWARD --> MOD_PIPE
    REPLACE_FORWARD --> MOD_TRANS
    REPLACE_FORWARD --> MOD_BLOCKS
    
    MOD_PIPE --> MOD_TRANS
    MOD_TRANS --> MOD_BLOCKS
    MOD_BLOCKS --> MOD_ATTN
```

Sources: [radial_attn/models/hunyuan/inference.py:7-47](), [radial_attn/models/hunyuan/sparse_transformer.py:553-557]()

## Sparse Attention Processor

The `HunyuanVideoAttnSparseProcessor2_0` class replaces the standard attention mechanism with radial attention during specific conditions.

### Attention Processor Architecture

```mermaid
graph TB
    subgraph "HunyuanVideoAttnSparseProcessor2_0"
        INIT["__init__(layer_idx)"]
        CALL["__call__(attn, hidden_states, ...)"]
        
        subgraph "Class Variables"
            MASK_MAP_VAR["mask_map: MaskMap"]
            DENSE_TS["dense_timestep: int"]
            DENSE_BLK["dense_block: int"]
            DECAY["decay_factor: float"]
            SPARSE_TYPE["sparse_type: str"]
        end
        
        subgraph "Processing Logic"
            QKV_PROJ["1. QKV projections (to_q, to_k, to_v)"]
            QK_NORM["2. QK normalization"]
            ROPE["3. Rotary position embeddings"]
            ENCODER["4. Encoder condition processing"]
            ATTENTION["5. Attention computation"]
        end
        
        subgraph "Attention Branch"
            CONDITION{"timestep conditions?"}
            DENSE_ATTN["F.scaled_dot_product_attention"]
            SPARSE_ATTN["RadialAttention(query, key, value, mask_map)"]
        end
    end
    
    INIT --> CALL
    CALL --> QKV_PROJ
    QKV_PROJ --> QK_NORM
    QK_NORM --> ROPE
    ROPE --> ENCODER
    ENCODER --> ATTENTION
    ATTENTION --> CONDITION
    
    CONDITION -->|"numeral_timestep < dense_timestep OR layer_idx < dense_block"| DENSE_ATTN
    CONDITION -->|"sparse conditions met"| SPARSE_ATTN
    
    MASK_MAP_VAR --> SPARSE_ATTN
    DECAY --> SPARSE_ATTN
    SPARSE_TYPE --> SPARSE_ATTN
```

Sources: [radial_attn/models/hunyuan/attention.py:10-134]()

### Key Features

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| **Conditional Sparsity** | `numeral_timestep < dense_timestep` check | Use dense attention for early denoising steps |
| **Layer-wise Control** | `layer_idx < dense_block` check | Keep critical layers dense |
| **Rotary Embeddings** | `apply_rotary_emb()` integration | Maintain positional information |
| **Encoder Handling** | Separate encoder QKV projections | Support text conditioning |

The processor dynamically switches between dense and sparse attention based on:
- Current denoising timestep (`numeral_timestep` vs `dense_timestep`)
- Transformer layer index (`layer_idx` vs `dense_block`) 
- Sparsity type configuration (`sparse_type`)

Sources: [radial_attn/models/hunyuan/attention.py:95-116]()

## Sparse Transformer Blocks

The integration includes sparse versions of all HunyuanVideo transformer components that pass timestep information through the attention layers.

### Transformer Component Hierarchy

```mermaid
graph TD
    subgraph "Sparse Transformer Components"
        SPARSE_PIPE["HunyuanVideoPipelineSparse"]
        SPARSE_TRANS["HunyuanVideoTransformer3DModelSparse"]
        SPARSE_JOINT["HunyuanVideoTransformerBlockSparse"]
        SPARSE_SINGLE["HunyuanVideoSingleTransformerBlockSparse"]
    end
    
    subgraph "Key Modifications"
        TIMESTEP_PASS["timestep + numeral_timestep parameter passing"]
        ATTN_CALL["Modified attention calls with timestep info"]
        GRADIENT_CKPT["Gradient checkpointing support"]
    end
    
    subgraph "Original Components (replaced)"
        ORIG_PIPE["HunyuanVideoPipeline.__call__"]
        ORIG_TRANS["HunyuanVideoTransformer3DModel.forward"]
        ORIG_JOINT["HunyuanVideoTransformerBlock.forward"]
        ORIG_SINGLE["HunyuanVideoSingleTransformerBlock.forward"]
    end
    
    SPARSE_PIPE --> SPARSE_TRANS
    SPARSE_TRANS --> SPARSE_JOINT
    SPARSE_TRANS --> SPARSE_SINGLE
    SPARSE_JOINT --> ATTN_CALL
    SPARSE_SINGLE --> ATTN_CALL
    
    TIMESTEP_PASS --> ATTN_CALL
    GRADIENT_CKPT --> SPARSE_TRANS
    
    SPARSE_PIPE -.-> ORIG_PIPE
    SPARSE_TRANS -.-> ORIG_TRANS
    SPARSE_JOINT -.-> ORIG_JOINT
    SPARSE_SINGLE -.-> ORIG_SINGLE
```

Sources: [radial_attn/models/hunyuan/sparse_transformer.py:32-262](), [radial_attn/models/hunyuan/sparse_transformer.py:553-557]()

### Timestep Parameter Flow

The sparse transformer blocks add two critical parameters to support conditional sparsity:

- `timestep`: PyTorch tensor representing the current denoising step
- `numeral_timestep`: Integer step counter for comparison with `dense_timestep`

These parameters flow through:
1. `HunyuanVideoPipelineSparse.__call__` → `transformer(numeral_timestep=i)` [line 501]
2. `HunyuanVideoTransformer3DModelSparse.forward` → block calls [lines 198, 226]
3. `HunyuanVideoTransformerBlockSparse.forward` → attention call [line 107]
4. `HunyuanVideoAttnSparseProcessor2_0.__call__` → sparsity decision [line 102]

Sources: [radial_attn/models/hunyuan/sparse_transformer.py:501](), [radial_attn/models/hunyuan/sparse_transformer.py:196-242](), [radial_attn/models/hunyuan/sparse_transformer.py:89-108]()

## Integration Function

The `replace_hunyuan_attention()` function orchestrates the complete integration process.

### Integration Process

| Step | Function | Purpose |
|------|----------|---------|
| 1 | Calculate video dimensions | `num_frames = 1 + (num_frames - 1) // vae_scale_factor_temporal` |
| 2 | Initialize `MaskMap` | Create attention masks for video tokens |
| 3 | Configure processor class | Set `dense_block`, `dense_timestep`, `decay_factor`, etc. |
| 4 | Replace forward methods | Call `replace_sparse_forward()` |
| 5 | Update layer indices | Set `layer_idx` for all attention processors |
| 6 | Replace processors | Install `HunyuanVideoAttnSparseProcessor2_0` instances |

```mermaid
graph LR
    subgraph "replace_hunyuan_attention() Parameters"
        PIPE["pipe: HunyuanVideoPipeline"]
        DIMS["height, width, num_frames"]
        CONFIG["dense_layers, dense_timesteps, decay_factor, sparsity_type"]
    end
    
    subgraph "Computation"
        CALC_DIMS["Calculate video token dimensions"]
        INIT_MASK["Initialize MaskMap"]
        SET_CONFIG["Configure AttnModule class variables"]
    end
    
    subgraph "Replacement"
        REPLACE_FWD["replace_sparse_forward()"]
        SET_INDICES["Set layer_idx for all processors"]
        INSTALL_PROC["Install HunyuanVideoAttnSparseProcessor2_0"]
    end
    
    PIPE --> CALC_DIMS
    DIMS --> CALC_DIMS
    CALC_DIMS --> INIT_MASK
    CONFIG --> SET_CONFIG
    INIT_MASK --> SET_CONFIG
    SET_CONFIG --> REPLACE_FWD
    REPLACE_FWD --> SET_INDICES
    SET_INDICES --> INSTALL_PROC
```

Sources: [radial_attn/models/hunyuan/inference.py:7-47]()

### Video Token Calculation

The integration calculates the number of video tokens based on VAE scaling factors:

```python
num_frames = 1 + (num_frames - 1) // pipe.vae_scale_factor_temporal
mod_value = pipe.vae_scale_factor_spatial * pipe.transformer.config.patch_size
frame_size = int(height // mod_value) * int(width // mod_value)
video_token_num = frame_size * num_frames
```

This calculation ensures the `MaskMap` is properly sized for the actual number of tokens processed by the transformer.

Sources: [radial_attn/models/hunyuan/inference.py:17-24]()

## Configuration Parameters

The integration supports several configuration parameters to control sparsity behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dense_layers` | int | 0 | Number of initial layers to keep dense |
| `dense_timesteps` | int | 0 | Number of initial denoising steps to keep dense |
| `decay_factor` | float | 1.0 | Radial attention decay factor |
| `sparsity_type` | str | "radial" | Type of sparsity pattern ("radial" or "dense") |

### Parameter Effects

- **dense_layers**: Layers with `layer_idx < dense_layers` use standard attention
- **dense_timesteps**: Timesteps with `numeral_timestep < dense_timesteps` use standard attention  
- **decay_factor**: Controls the exponential decay rate in radial attention masks
- **sparsity_type**: When set to "dense", forces all attention to be dense

Sources: [radial_attn/models/hunyuan/inference.py:12-26](), [radial_attn/models/hunyuan/attention.py:12-16,102]()

## Layer Indexing System

The integration assigns unique layer indices to all attention processors:

- **transformer_blocks**: `layer_idx = 0` to `len(transformer_blocks) - 1`
- **single_transformer_blocks**: `layer_idx = 20` to `20 + len(single_transformer_blocks) - 1`

This indexing system enables precise control over which layers use sparse attention based on the `dense_layers` parameter.

Sources: [radial_attn/models/hunyuan/inference.py:34-38](), [radial_attn/models/hunyuan/attention.py:23]()

---

# Page: WAN Model Integration

# WAN Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [radial_attn/models/wan/attention.py](radial_attn/models/wan/attention.py)
- [radial_attn/models/wan/inference.py](radial_attn/models/wan/inference.py)
- [radial_attn/models/wan/sparse_transformer.py](radial_attn/models/wan/sparse_transformer.py)

</details>



This document covers the integration of Radial Attention with WAN (Wan2.1-14B) video diffusion models. It details the sparse attention processors, transformer modifications, and pipeline integration that enable efficient video generation with reduced computational complexity.

For HunyuanVideo model integration, see [HunyuanVideo Integration](#3.1). For core radial attention mechanisms, see [Core Radial Attention System](#2).

## Architecture Overview

The WAN model integration follows a plugin architecture where sparse attention processors replace the original dense attention mechanisms during inference. The system maintains compatibility with the original WAN pipeline while providing significant performance improvements.

### WAN Integration Components

```mermaid
graph TB
    subgraph "Original WAN Components"
        WanPipeline["WanPipeline<br/>Original Dense Pipeline"]
        WanTransformer3DModel["WanTransformer3DModel<br/>Original Transformer"]
        WanTransformerBlock["WanTransformerBlock<br/>Original Block"]
        Attention["Attention<br/>Dense Attention Processor"]
    end
    
    subgraph "Radial Attention Integration"
        WanSparseAttnProcessor2_0["WanSparseAttnProcessor2_0<br/>Sparse Attention Processor"]
        replace_wan_attention["replace_wan_attention()<br/>Integration Function"]
        MaskMap["MaskMap<br/>Attention Mask Management"]
        RadialAttention["RadialAttention()<br/>Core Sparse Function"]
    end
    
    subgraph "Sparse Components"
        WanPipeline_Sparse["WanPipeline_Sparse<br/>Sparse Pipeline"]
        WanTransformer3DModel_Sparse["WanTransformer3DModel_Sparse<br/>Sparse Transformer"]
        WanTransformerBlock_Sparse["WanTransformerBlock_Sparse<br/>Sparse Block"]
    end
    
    replace_wan_attention --> WanSparseAttnProcessor2_0
    replace_wan_attention --> MaskMap
    replace_wan_attention --> WanPipeline_Sparse
    replace_wan_attention --> WanTransformer3DModel_Sparse
    replace_wan_attention --> WanTransformerBlock_Sparse
    
    WanSparseAttnProcessor2_0 --> RadialAttention
    MaskMap --> RadialAttention
    
    WanPipeline --> WanPipeline_Sparse
    WanTransformer3DModel --> WanTransformer3DModel_Sparse
    WanTransformerBlock --> WanTransformerBlock_Sparse
    Attention --> WanSparseAttnProcessor2_0
```

Sources: [radial_attn/models/wan/attention.py:1-113](), [radial_attn/models/wan/inference.py:1-41](), [radial_attn/models/wan/sparse_transformer.py:1-371]()

## Sparse Attention Processor

The `WanSparseAttnProcessor2_0` class implements the core sparse attention mechanism for WAN models. It maintains the same interface as the original attention processor while selectively applying radial attention based on timestep and layer conditions.

### Processor Configuration

| Parameter | Type | Description |
|-----------|------|-------------|
| `mask_map` | MaskMap | Attention mask management instance |
| `dense_timestep` | int | Number of initial timesteps to use dense attention |
| `dense_block` | int | Number of initial layers to use dense attention |
| `decay_factor` | float | Radial attention decay factor |
| `sparse_type` | str | Attention type ("radial" or "dense") |

### Attention Decision Logic

```mermaid
graph TD
    Start["Attention Forward Pass"]
    CheckTimestep{"timestep == None?"}
    CheckConditions{"numeral_timestep < dense_timestep<br/>OR layer_idx < dense_block<br/>OR sparse_type == 'dense'?"}
    DenseAttention["F.scaled_dot_product_attention()<br/>Dense Attention with FlashAttention"]
    PrepareRadial["Reshape Query/Key/Value<br/>rearrange(b h s d -> (b s) h d)"]
    RadialAttention["RadialAttention()<br/>Sparse Block Attention"]
    ReshapeBack["Reshape Output<br/>rearrange((b s) h d -> b h s d)"]
    Output["Return Attention Output"]
    
    Start --> CheckTimestep
    CheckTimestep -->|Yes| DenseAttention
    CheckTimestep -->|No| CheckConditions
    CheckConditions -->|Yes| DenseAttention
    CheckConditions -->|No| PrepareRadial
    PrepareRadial --> RadialAttention
    RadialAttention --> ReshapeBack
    ReshapeBack --> Output
    DenseAttention --> Output
```

Sources: [radial_attn/models/wan/attention.py:81-103]()

The processor implements conditional sparse attention where:
- Cross-attention always uses dense attention (`timestep is None`)
- Early timesteps use dense attention for stability
- Early layers use dense attention for quality
- Self-attention in later timesteps/layers uses radial attention

### Rotary Embedding Support

The processor includes full support for rotary positional embeddings used in WAN models:

```python
def apply_rotary_emb(hidden_states: torch.Tensor, freqs: torch.Tensor):
    dtype = torch.float32 if hidden_states.device.type == "mps" else torch.float64
    x_rotated = torch.view_as_complex(hidden_states.to(dtype).unflatten(3, (-1, 2)))
    x_out = torch.view_as_real(x_rotated * freqs).flatten(3, 4)
    return x_out.type_as(hidden_states)
```

Sources: [radial_attn/models/wan/attention.py:56-60]()

## Integration Process

The `replace_wan_attention` function orchestrates the integration of sparse attention into an existing WAN pipeline. It calculates video dimensions, configures the attention processor, and replaces attention mechanisms.

### Integration Flow

```mermaid
graph TD
    Input["Pipeline + Configuration"]
    CalcDimensions["Calculate Video Dimensions<br/>num_frames = 1 + num_frames // (vae_scale_factor_temporal * patch_size[0])<br/>frame_size = (height // mod_value) * (width // mod_value)"]
    ConfigureProcessor["Configure WanSparseAttnProcessor2_0<br/>Set dense_block, dense_timestep<br/>Create MaskMap instance<br/>Set decay_factor, sparsity_type"]
    ReplaceForward["Replace Forward Functions<br/>replace_sparse_forward()"]
    SetLayerIndices["Set Layer Indices<br/>for layer_idx, m in enumerate(blocks)"]
    ReplaceProcessors["Replace Attention Processors<br/>m.set_processor(AttnModule(layer_idx))"]
    Complete["Integration Complete"]
    
    Input --> CalcDimensions
    CalcDimensions --> ConfigureProcessor
    ConfigureProcessor --> ReplaceForward
    ReplaceForward --> SetLayerIndices
    SetLayerIndices --> ReplaceProcessors
    ReplaceProcessors --> Complete
```

Sources: [radial_attn/models/wan/inference.py:7-41]()

### Dimension Calculation

The integration process calculates the effective video token dimensions based on VAE and patch size parameters:

```python
num_frames = 1 + num_frames // (pipe.vae_scale_factor_temporal * pipe.transformer.config.patch_size[0])
mod_value = pipe.vae_scale_factor_spatial * pipe.transformer.config.patch_size[1]
frame_size = int(height // mod_value) * int(width // mod_value)
```

Sources: [radial_attn/models/wan/inference.py:18-20]()

## Sparse Transformer Components

The integration includes sparse versions of WAN transformer components that pass timestep information through the forward pass to enable conditional sparse attention.

### Component Hierarchy

```mermaid
graph TB
    subgraph "WanPipeline_Sparse"
        Pipeline_Call["__call__()<br/>Main Pipeline Logic"]
        Pipeline_Loop["Denoising Loop<br/>Pass numeral_timestep"]
    end
    
    subgraph "WanTransformer3DModel_Sparse"
        Transformer_Forward["forward()<br/>Process Blocks with Timestep"]
        Transformer_Blocks["Transformer Blocks<br/>Pass timestep to each block"]
    end
    
    subgraph "WanTransformerBlock_Sparse"
        Block_Forward["forward()<br/>Self-Attention with Timestep"]
        Block_Attn1["attn1(timestep=timestep)<br/>Sparse Self-Attention"]
        Block_Attn2["attn2()<br/>Dense Cross-Attention"]
    end
    
    subgraph "WanSparseAttnProcessor2_0"
        Processor_Call["__call__()<br/>Conditional Attention"]
        Processor_Dense["Dense Attention<br/>scaled_dot_product_attention"]
        Processor_Sparse["Sparse Attention<br/>RadialAttention()"]
    end
    
    Pipeline_Call --> Pipeline_Loop
    Pipeline_Loop --> Transformer_Forward
    Transformer_Forward --> Transformer_Blocks
    Transformer_Blocks --> Block_Forward
    Block_Forward --> Block_Attn1
    Block_Forward --> Block_Attn2
    Block_Attn1 --> Processor_Call
    Block_Attn2 --> Processor_Call
    Processor_Call --> Processor_Dense
    Processor_Call --> Processor_Sparse
```

Sources: [radial_attn/models/wan/sparse_transformer.py:16-137](), [radial_attn/models/wan/sparse_transformer.py:139-366]()

### Forward Pass Modifications

The sparse transformer blocks pass timestep information to attention layers:

| Component | Key Modification |
|-----------|------------------|
| `WanTransformerBlock_Sparse` | Pass `timestep` and `numeral_timestep` to `attn1` |
| `WanTransformer3DModel_Sparse` | Pass `numeral_timestep` through block iteration |
| `WanPipeline_Sparse` | Pass `numeral_timestep=i` during denoising loop |

### Dynamic Forward Replacement

The `replace_sparse_forward` function dynamically replaces forward methods:

```python
def replace_sparse_forward():
    WanTransformerBlock.forward = WanTransformerBlock_Sparse.forward
    WanTransformer3DModel.forward = WanTransformer3DModel_Sparse.forward
    WanPipeline.__call__ = WanPipeline_Sparse.__call__
```

Sources: [radial_attn/models/wan/sparse_transformer.py:368-371]()

## Configuration Parameters

The WAN integration supports flexible configuration through class attributes and function parameters:

### Attention Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `dense_layers` | 0 | Number of initial layers to keep dense |
| `dense_timesteps` | 0 | Number of initial timesteps to keep dense |
| `decay_factor` | 1.0 | Radial attention decay factor |
| `sparsity_type` | "radial" | Attention pattern type |

### Block Size and Model Type

The sparse attention call uses fixed parameters optimized for WAN models:

```python
hidden_states = RadialAttention(
    query=query, key=key, value=value, 
    mask_map=self.mask_map, 
    sparsity_type="radial", 
    block_size=128, 
    decay_factor=self.decay_factor, 
    model_type="wan"
)
```

Sources: [radial_attn/models/wan/attention.py:99-101]()

### Usage Example

```python
# Configure and replace attention
replace_wan_attention(
    pipe=wan_pipeline,
    height=480,
    width=832, 
    num_frames=81,
    dense_layers=2,      # Keep first 2 layers dense
    dense_timesteps=5,   # Keep first 5 timesteps dense
    decay_factor=1.0,    # Default decay
    sparsity_type="radial"
)
```

Sources: [radial_attn/models/wan/inference.py:7-16]()

---

# Page: Usage and Inference

# Usage and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/prompt.txt](examples/prompt.txt)

</details>



This document provides a comprehensive guide for using the Radial Attention system to generate videos from text prompts. It covers the high-level workflow, supported models, configuration options, and command-line interfaces available for video generation.

For detailed model-specific inference instructions, see [HunyuanVideo Inference](#4.1) and [WAN Model Inference](#4.2). For installation and setup requirements, see [Installation and Setup](#5). For technical details about the core attention mechanism, see [Core Radial Attention System](#2).

## Supported Models and Inference Modes

The Radial Attention system supports multiple pre-trained video diffusion models with different inference modes:

| Model | Status | Default Resolution | Max Extension | Script Location |
|-------|--------|-------------------|---------------|-----------------|
| HunyuanVideo | ✅ Available | 720p | 4× length | `scripts/hunyuan_t2v_inference.sh` |
| Wan2.1-14B | ✅ Available | Various | 4× length | `scripts/wan_t2v_inference.sh` |
| Mochi-1 | 🔄 Future Support | TBD | TBD | TBD |

Each model supports two primary attention modes:
- **Dense Attention**: Traditional O(n²) attention for baseline comparison
- **Radial Attention**: Sparse O(n log n) attention for accelerated inference

Sources: [README.md:79-98]()

## Inference Workflow Overview

The following diagram illustrates the complete inference workflow from user input to video output:

### End-to-End Inference Pipeline

```mermaid
graph TD
    subgraph "User Input"
        PROMPT["Text Prompt<br/>examples/prompt.txt"]
        CONFIG["Configuration Parameters<br/>height, width, num_frames<br/>decay_factor, dense_layers"]
    end
    
    subgraph "Model Selection"
        HUNYUAN["HunyuanVideo Pipeline<br/>hunyuan_t2v_inference.py"]
        WAN["Wan2.1-14B Pipeline<br/>wan_t2v_inference.py"]
    end
    
    subgraph "Attention Mode Selection"
        PATTERN_CHECK{"pattern == 'radial'?"}
        RADIAL_MODE["Radial Attention Mode<br/>O(n log n) complexity"]
        DENSE_MODE["Dense Attention Mode<br/>O(n²) complexity"]
    end
    
    subgraph "Model Initialization"
        LOAD_BASE["Load Pre-trained Model"]
        LOAD_LORA["Load LoRA Weights<br/>(Optional 4× Extension)"]
        REPLACE_ATTN["Replace Attention Processors<br/>with Sparse Variants"]
    end
    
    subgraph "Video Generation"
        ENCODE_PROMPT["Encode Text Prompt"]
        DENOISE_LOOP["Denoising Loop<br/>with Configured Attention"]
        VAE_DECODE["VAE Decode to Video"]
    end
    
    subgraph "Output"
        VIDEO_FILE["Generated Video File<br/>output.mp4"]
        METRICS["Performance Metrics<br/>Speed, Memory Usage"]
    end
    
    PROMPT --> HUNYUAN
    PROMPT --> WAN
    CONFIG --> HUNYUAN
    CONFIG --> WAN
    
    HUNYUAN --> PATTERN_CHECK
    WAN --> PATTERN_CHECK
    
    PATTERN_CHECK -->|"Yes"| RADIAL_MODE
    PATTERN_CHECK -->|"No"| DENSE_MODE
    
    RADIAL_MODE --> LOAD_BASE
    DENSE_MODE --> LOAD_BASE
    
    LOAD_BASE --> LOAD_LORA
    LOAD_LORA --> REPLACE_ATTN
    REPLACE_ATTN --> ENCODE_PROMPT
    
    ENCODE_PROMPT --> DENOISE_LOOP
    DENOISE_LOOP --> VAE_DECODE
    VAE_DECODE --> VIDEO_FILE
    VIDEO_FILE --> METRICS
```

Sources: [README.md:77-93](), [examples/prompt.txt:1]()

## Command-Line Interface Structure

The system provides both shell scripts and Python scripts for different usage patterns:

### Script Architecture

```mermaid
graph TB
    subgraph "Shell Scripts (Entry Points)"
        HUNYUAN_SH["scripts/hunyuan_t2v_inference.sh<br/>Main HunyuanVideo Script"]
        WAN_SH["scripts/wan_t2v_inference.sh<br/>Main Wan2.1-14B Script"]
    end
    
    subgraph "Python Scripts (Core Logic)"
        HUNYUAN_PY["hunyuan_t2v_inference.py<br/>HunyuanVideo Implementation"]
        WAN_PY["wan_t2v_inference.py<br/>Wan2.1-14B Implementation"]
    end
    
    subgraph "Shared Configuration"
        PROMPT_FILE["examples/prompt.txt<br/>Default Text Prompts"]
        MODEL_ARGS["Model Arguments<br/>--height --width --num_frames<br/>--decay_factor --dense_layers"]
        ATTENTION_ARGS["Attention Arguments<br/>--pattern --dense_timesteps<br/>--sparsity_type"]
    end
    
    subgraph "Model Integration"
        HUNYUAN_ATTN["HunyuanVideoAttnSparseProcessor2_0<br/>Sparse Attention Processor"]
        WAN_ATTN["WanSparseAttnProcessor2_0<br/>Sparse Attention Processor"]
        MASK_GEN["RadialAttention + MaskMap<br/>Mask Generation System"]
    end
    
    HUNYUAN_SH --> HUNYUAN_PY
    WAN_SH --> WAN_PY
    
    PROMPT_FILE --> HUNYUAN_PY
    PROMPT_FILE --> WAN_PY
    
    MODEL_ARGS --> HUNYUAN_PY
    MODEL_ARGS --> WAN_PY
    ATTENTION_ARGS --> HUNYUAN_PY
    ATTENTION_ARGS --> WAN_PY
    
    HUNYUAN_PY --> HUNYUAN_ATTN
    WAN_PY --> WAN_ATTN
    
    HUNYUAN_ATTN --> MASK_GEN
    WAN_ATTN --> MASK_GEN
```

Sources: [README.md:79-93]()

## Core Configuration Parameters

The system accepts several key configuration parameters that control video generation and attention behavior:

### Video Generation Parameters

| Parameter | Type | Description | Default Range |
|-----------|------|-------------|---------------|
| `height` | int | Video height in pixels | 720-1280 |
| `width` | int | Video width in pixels | 1280-1920 |
| `num_frames` | int | Number of frames to generate | 16-500+ |
| `pattern` | str | Attention pattern ('radial' or 'dense') | 'radial' |

### Radial Attention Parameters

| Parameter | Type | Description | Impact |
|-----------|------|-------------|---------|
| `decay_factor` | float | Controls attention decay rate | Sparsity level |
| `dense_layers` | list | Layers to keep as dense attention | Quality vs Speed |
| `dense_timesteps` | list | Timesteps to use dense attention | Quality vs Speed |
| `sparsity_type` | str | Type of sparsity pattern | Attention behavior |

### Performance Configuration

```mermaid
graph LR
    subgraph "Quality vs Speed Trade-offs"
        HIGH_QUALITY["High Quality Mode<br/>More dense_layers<br/>Lower decay_factor"]
        BALANCED["Balanced Mode<br/>Default parameters<br/>Good quality/speed ratio"]
        HIGH_SPEED["High Speed Mode<br/>Fewer dense_layers<br/>Higher decay_factor"]
    end
    
    subgraph "Memory Management"
        STANDARD["Standard Memory<br/>Default num_frames<br/>Default resolution"]
        EXTENDED["Extended Length<br/>4× num_frames<br/>LoRA tuning required"]
        HIGH_RES["High Resolution<br/>Increased height/width<br/>More VRAM needed"]
    end
    
    HIGH_QUALITY --> STANDARD
    BALANCED --> STANDARD
    BALANCED --> EXTENDED
    HIGH_SPEED --> EXTENDED
    HIGH_SPEED --> HIGH_RES
```

Sources: [README.md:18-35]()

## Basic Usage Examples

### Quick Start Commands

For HunyuanVideo with default settings:
```bash
bash scripts/hunyuan_t2v_inference.sh
```

For Wan2.1-14B with default settings:
```bash
bash scripts/wan_t2v_inference.sh
```

### Common Usage Patterns

The system supports several common usage patterns:

1. **Default Video Generation**: Use pre-configured settings for standard video lengths
2. **Extended Video Generation**: Enable 4× longer videos with LoRA tuning
3. **High-Speed Generation**: Maximize inference speed with aggressive sparsity
4. **Quality-Focused Generation**: Preserve maximum quality with selective dense layers

Sources: [README.md:77-93]()

## Performance Characteristics

The Radial Attention system provides significant performance improvements over dense attention:

### Performance Metrics by Configuration

| Configuration | Speedup | Memory Savings | Quality Impact |
|---------------|---------|----------------|----------------|
| Default Length | 1.8-1.9× | 2-3× | Minimal |
| 4× Extended Length | 3.7× | 4.6× | Maintained |
| High-Speed Mode | Up to 4× | Up to 5× | Slight degradation |

### Cost Reduction Benefits

- **Tuning Costs**: Up to 4.4× reduction for extended video generation
- **Inference Costs**: Proportional to speedup improvements
- **Memory Costs**: Significant reduction enabling longer videos on same hardware

Sources: [README.md:31-44]()

---

# Page: HunyuanVideo Inference

# HunyuanVideo Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/prompt.txt](examples/prompt.txt)
- [hunyuan_t2v_inference.py](hunyuan_t2v_inference.py)
- [scripts/hunyuan_t2v_inference.sh](scripts/hunyuan_t2v_inference.sh)

</details>



This document covers the HunyuanVideo text-to-video inference system, which provides both Python script and shell script interfaces for generating videos using the HunyuanVideo model with optional radial attention acceleration. The system supports standard dense attention as well as the radial attention pattern for improved performance and memory efficiency.

For information about the underlying radial attention mechanism, see [Core Radial Attention System](#2). For details about the HunyuanVideo model integration architecture, see [HunyuanVideo Integration](#3.1).

## Inference Pipeline Architecture

The HunyuanVideo inference system follows a structured pipeline that loads the model, optionally applies radial attention, and generates video output.

```mermaid
graph TD
    CLI["Command Line Interface<br/>hunyuan_t2v_inference.py"]
    ARGS["Argument Parsing<br/>argparse.ArgumentParser"]
    SEED["Seed Setting<br/>set_seed()"]
    
    subgraph "Model Loading"
        TRANSFORMER["HunyuanVideoTransformer3DModel<br/>.from_pretrained()"]
        PIPELINE["HunyuanVideoPipeline<br/>.from_pretrained()"]
        VAE_TILING["VAE Tiling<br/>.enable_tiling()"]
        CUDA["CUDA Device<br/>.to('cuda')"]
    end
    
    subgraph "Optional Extensions"
        LORA_CHECK{"LoRA Checkpoint?"}
        LORA_LOAD["Load LoRA Weights<br/>.load_lora_weights()"]
        LORA_SET["Set Adapters<br/>.set_adapters()"]
    end
    
    subgraph "Attention Configuration"
        PATTERN_CHECK{"pattern == 'radial'?"}
        REPLACE_ATTN["replace_hunyuan_attention()<br/>Sparse Attention"]
        KEEP_DENSE["Keep Dense Attention"]
    end
    
    subgraph "Generation"
        PROMPTS["Prompt Processing<br/>Default & Negative"]
        GENERATE["Pipeline Generation<br/>pipe()"]
        EXPORT["Export Video<br/>export_to_video()"]
    end
    
    CLI --> ARGS
    ARGS --> SEED
    SEED --> TRANSFORMER
    
    TRANSFORMER --> PIPELINE
    PIPELINE --> VAE_TILING
    VAE_TILING --> CUDA
    
    CUDA --> LORA_CHECK
    LORA_CHECK -->|Yes| LORA_LOAD
    LORA_CHECK -->|No| PATTERN_CHECK
    LORA_LOAD --> LORA_SET
    LORA_SET --> PATTERN_CHECK
    
    PATTERN_CHECK -->|Yes| REPLACE_ATTN
    PATTERN_CHECK -->|No| KEEP_DENSE
    
    REPLACE_ATTN --> PROMPTS
    KEEP_DENSE --> PROMPTS
    
    PROMPTS --> GENERATE
    GENERATE --> EXPORT
```

Sources: [hunyuan_t2v_inference.py:12-114]()

## Command Line Interface

The `hunyuan_t2v_inference.py` script provides a comprehensive command line interface with parameters for model configuration, video generation settings, and radial attention control.

### Core Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--model_id` | str | `"hunyuanvideo-community/HunyuanVideo"` | Model ID for generation |
| `--prompt` | str | `None` | Text prompt for video generation |
| `--negative_prompt` | str | `None` | Negative prompt to avoid features |
| `--output_file` | str | `"output.mp4"` | Output video file name |
| `--seed` | int | `0` | Random seed for generation |

### Video Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--height` | int | `768` | Height of generated video |
| `--width` | int | `1280` | Width of generated video |
| `--num_frames` | int | `117` | Number of frames in video |
| `--num_inference_steps` | int | `50` | Number of denoising steps |

### Radial Attention Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--pattern` | str | `"dense"` | Attention pattern: `"radial"` or `"dense"` |
| `--dense_layers` | int | `0` | Number of dense layers in attention |
| `--dense_timesteps` | int | `0` | Number of dense timesteps in attention |
| `--decay_factor` | float | `1` | Decay factor controlling window width |

### Extension Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--lora_checkpoint_dir` | str | `None` | Directory containing LoRA checkpoint files |

Sources: [hunyuan_t2v_inference.py:13-46]()

## Script Configuration Options

The system provides both direct Python script execution and shell script wrappers for common configurations.

### Standard Configuration

The default shell script configuration uses radial attention with specific parameters optimized for standard video generation:

```mermaid
graph LR
    subgraph "Standard Configuration"
        VARS["dense_layers=0<br/>dense_timesteps=12<br/>pattern='radial'"]
        DIMS["height=768<br/>width=1280<br/>num_frames=117"]
        PROMPT["prompt from<br/>examples/prompt.txt"]
    end
    
    subgraph "Shell Script Execution"
        SCRIPT["hunyuan_t2v_inference.sh"]
        PYTHON["hunyuan_t2v_inference.py"]
    end
    
    VARS --> SCRIPT
    DIMS --> SCRIPT
    PROMPT --> SCRIPT
    SCRIPT --> PYTHON
```

### Extended Length Configuration

For 4x length video generation, the system supports an alternative configuration with LoRA weights:

```mermaid
graph LR
    subgraph "4x Length Configuration"
        VARS_4X["dense_layers=2<br/>dense_timesteps=2<br/>pattern='radial'"]
        DIMS_4X["height=720<br/>width=1280<br/>num_frames=509"]
        LORA_4X["lora_checkpoint_dir<br/>data/hunyuan_4x_lora"]
    end
    
    subgraph "Extended Pipeline"
        LOAD_LORA["Load LoRA Config<br/>lora_config.json"]
        CALC_SCALING["Calculate Scaling<br/>lora_alpha / rank"]
        APPLY_LORA["Apply LoRA Weights<br/>.load_lora_weights()"]
    end
    
    VARS_4X --> LOAD_LORA
    DIMS_4X --> LOAD_LORA
    LORA_4X --> LOAD_LORA
    
    LOAD_LORA --> CALC_SCALING
    CALC_SCALING --> APPLY_LORA
```

Sources: [scripts/hunyuan_t2v_inference.sh:1-29](), [hunyuan_t2v_inference.py:65-74]()

## Model Loading and Configuration

The inference system implements a specific sequence for loading and configuring the HunyuanVideo model components.

### Model Initialization Sequence

```mermaid
sequenceDiagram
    participant CLI as "CLI Script"
    participant Transform as "HunyuanVideoTransformer3DModel"
    participant Pipeline as "HunyuanVideoPipeline"
    participant VAE as "VAE Component"
    participant Device as "CUDA Device"
    
    CLI->>Transform: from_pretrained(model_id, subfolder="transformer")
    Transform-->>CLI: transformer (bfloat16)
    
    CLI->>Pipeline: from_pretrained(model_id, transformer=transformer)
    Pipeline-->>CLI: pipe (float16)
    
    CLI->>VAE: pipe.vae.enable_tiling()
    VAE-->>CLI: tiling enabled
    
    CLI->>Device: pipe.to("cuda")
    Device-->>CLI: model on GPU
```

### Data Type Configuration

The system uses mixed precision with specific data types for optimal performance:

| Component | Data Type | Purpose |
|-----------|----------|---------|
| `HunyuanVideoTransformer3DModel` | `torch.bfloat16` | Transformer precision |
| `HunyuanVideoPipeline` | `torch.float16` | Pipeline precision |
| VAE | Tiling enabled | Memory optimization |

Sources: [hunyuan_t2v_inference.py:52-63]()

## Radial Attention Integration

When the `--pattern` parameter is set to `"radial"`, the system replaces the standard attention mechanism with the radial attention implementation.

### Attention Replacement Process

```mermaid
graph TD
    CHECK["pattern == 'radial'"]
    PARAMS["Attention Parameters<br/>height, width, num_frames<br/>dense_layers, dense_timesteps<br/>decay_factor, pattern"]
    REPLACE["replace_hunyuan_attention()"]
    
    subgraph "Pipeline Modification"
        PROCESSORS["Replace Attention Processors<br/>HunyuanVideoAttnSparseProcessor2_0"]
        MASKS["Generate Attention Masks<br/>RadialAttention"]
        SPARSE["Apply Sparse Patterns<br/>Block-sparse representation"]
    end
    
    CHECK -->|Yes| PARAMS
    PARAMS --> REPLACE
    REPLACE --> PROCESSORS
    PROCESSORS --> MASKS
    MASKS --> SPARSE
```

The `replace_hunyuan_attention` function modifies the pipeline to use sparse attention processors, which are documented in detail in [HunyuanVideo Integration](#3.1).

Sources: [hunyuan_t2v_inference.py:86-96]()

## Video Generation and Output

The final stage of the pipeline handles prompt processing, video generation, and file export.

### Generation Pipeline Flow

```mermaid
graph TD
    subgraph "Prompt Processing"
        DEFAULT_CHECK{"prompt is None?"}
        DEFAULT_PROMPT["Use default prompt<br/>'A cat walks on the grass, realistic'"]
        USER_PROMPT["Use provided prompt"]
        NEG_PROMPT["Apply negative prompt<br/>Quality and artifact filters"]
    end
    
    subgraph "Generation"
        PIPE_CALL["pipe() call with parameters<br/>prompt, negative_prompt<br/>height, width, num_frames<br/>num_inference_steps"]
        FRAMES["Extract frames<br/>.frames[0]"]
    end
    
    subgraph "Export"
        OUTPUT_DIR["Create output directory<br/>os.makedirs()"]
        EXPORT_VIDEO["export_to_video()<br/>fps=24"]
        OUTPUT_FILE["Generated video file"]
    end
    
    DEFAULT_CHECK -->|Yes| DEFAULT_PROMPT
    DEFAULT_CHECK -->|No| USER_PROMPT
    DEFAULT_PROMPT --> NEG_PROMPT
    USER_PROMPT --> NEG_PROMPT
    
    NEG_PROMPT --> PIPE_CALL
    PIPE_CALL --> FRAMES
    FRAMES --> OUTPUT_DIR
    OUTPUT_DIR --> EXPORT_VIDEO
    EXPORT_VIDEO --> OUTPUT_FILE
```

### Default Negative Prompt

The system applies a comprehensive negative prompt when none is provided, targeting common video generation issues:

- Visual quality: "worst quality, low quality, JPEG compression residue"
- Structural issues: "extra fingers, poorly drawn hands, poorly drawn faces, deformed"
- Motion problems: "static, still picture, walking backwards"
- Style issues: "overexposed, style, works, paintings, images"

Sources: [hunyuan_t2v_inference.py:77-113](), [examples/prompt.txt:1]()

## Usage Examples

### Basic Dense Attention Generation

```bash
python hunyuan_t2v_inference.py \
    --prompt "A cat walks on the grass, realistic" \
    --height 768 \
    --width 1280 \
    --num_frames 117 \
    --pattern "dense"
```

### Radial Attention with Custom Parameters

```bash
python hunyuan_t2v_inference.py \
    --prompt "$(cat examples/prompt.txt)" \
    --height 768 \
    --width 1280 \
    --num_frames 117 \
    --pattern "radial" \
    --dense_layers 0 \
    --dense_timesteps 12 \
    --decay_factor 1
```

### Shell Script Execution

```bash
bash scripts/hunyuan_t2v_inference.sh
```

Sources: [scripts/hunyuan_t2v_inference.sh:4-15]()

---

# Page: WAN Model Inference

# WAN Model Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/prompt.txt](examples/prompt.txt)
- [scripts/wan_t2v_inference.sh](scripts/wan_t2v_inference.sh)
- [wan_t2v_inference.py](wan_t2v_inference.py)

</details>



This document provides a comprehensive guide for running text-to-video inference using WAN (Wan2.1) models with radial attention optimization. It covers the Python inference script, shell script configuration, parameter explanations, and performance optimization settings.

For technical details about how radial attention is integrated with WAN models, see [WAN Model Integration](#3.2). For similar inference procedures with HunyuanVideo models, see [HunyuanVideo Inference](#4.1).

## WAN Model Overview

The WAN model inference system supports the Wan2.1-T2V model family, specifically designed for text-to-video generation. The system provides both dense and radial attention patterns, with radial attention offering significant performance improvements for longer video generation.

### Inference Pipeline Architecture

```mermaid
graph TD
    subgraph "Input Processing"
        ARGS["Command Line Arguments<br/>--prompt, --height, --width, --num_frames"]
        PROMPT_FILE["examples/prompt.txt<br/>Default Text Prompt"]
        SEED["set_seed()<br/>Reproducible Generation"]
    end
    
    subgraph "Model Loading"
        MODEL_ID["Wan-AI/Wan2.1-T2V-14B-Diffusers<br/>AutoencoderKLWan"]
        VAE["AutoencoderKLWan<br/>torch.float32"]
        SCHEDULER["UniPCMultistepScheduler<br/>flow_prediction, flow_shift=5.0"]
        PIPELINE["WanPipeline<br/>torch.bfloat16, CUDA"]
    end
    
    subgraph "Attention Configuration"
        PATTERN_CHECK{"`pattern == 'radial'?`"}
        REPLACE_ATTN["replace_wan_attention()<br/>Sparse Attention Setup"]
        DENSE_ATTN["Keep Dense Attention<br/>Default Behavior"]
    end
    
    subgraph "Video Generation"
        INFERENCE["pipe()<br/>Denoising Process"]
        EXPORT["export_to_video()<br/>MP4 Output, fps=16"]
    end
    
    ARGS --> SEED
    PROMPT_FILE --> ARGS
    
    MODEL_ID --> VAE
    VAE --> SCHEDULER
    SCHEDULER --> PIPELINE
    
    PIPELINE --> PATTERN_CHECK
    PATTERN_CHECK -->|Yes| REPLACE_ATTN
    PATTERN_CHECK -->|No| DENSE_ATTN
    
    REPLACE_ATTN --> INFERENCE
    DENSE_ATTN --> INFERENCE
    
    ARGS --> INFERENCE
    INFERENCE --> EXPORT
    
    style REPLACE_ATTN fill:#f9f9f9,stroke:#333,stroke-width:2px
    style INFERENCE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [wan_t2v_inference.py:1-80]()

## Python Inference Script Usage

The main inference script is `wan_t2v_inference.py`, which provides a command-line interface for WAN model text-to-video generation.

### Basic Usage

```bash
python wan_t2v_inference.py \
    --prompt "A cat walks on the grass, realistic" \
    --height 768 \
    --width 1280 \
    --num_frames 69 \
    --pattern "radial"
```

### Core Script Components

The script implements the following key components:

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `WanPipeline` | [wan_t2v_inference.py:39]() | Main diffusion pipeline |
| `AutoencoderKLWan` | [wan_t2v_inference.py:36]() | VAE component for encoding/decoding |
| `UniPCMultistepScheduler` | [wan_t2v_inference.py:38]() | Scheduler with flow prediction |
| `replace_wan_attention` | [wan_t2v_inference.py:54-63]() | Radial attention integration |
| `export_to_video` | [wan_t2v_inference.py:80]() | Video output generation |

Sources: [wan_t2v_inference.py:1-80]()

## Shell Script Configuration

The `wan_t2v_inference.sh` script provides pre-configured settings for common use cases, particularly optimized configurations for different video lengths.

### Configuration Templates

```mermaid
graph TB
    subgraph "1x Length Configuration"
        DENSE_L1["dense_layers=1"]
        DENSE_T1["dense_timesteps=12"]
        FRAMES1["num_frames=69"]
        SIZE1["height=768, width=1280"]
    end
    
    subgraph "2x Length Configuration (Commented)"
        DENSE_L2["dense_layers=2"]
        DENSE_T2["dense_timesteps=2"]
        FRAMES2["num_frames=161"]
        SIZE2["height=720, width=1280"]
    end
    
    subgraph "Common Parameters"
        PATTERN["pattern='radial'"]
        DECAY["decay_factor=0.2"]
        PROMPT_READ["prompt=$(cat examples/prompt.txt)"]
    end
    
    PROMPT_READ --> DENSE_L1
    PROMPT_READ --> DENSE_L2
    
    PATTERN --> DENSE_L1
    PATTERN --> DENSE_L2
    
    DECAY --> DENSE_L1
    DECAY --> DENSE_L2
    
    style DENSE_L1 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style DENSE_L2 fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Shell Script Structure

The shell script provides two main configurations:

**Active 1x Length Configuration:**
- `dense_layers=1` - Minimal dense attention layers
- `dense_timesteps=12` - Standard dense timestep count
- 69 frames at 768x1280 resolution

**Commented 2x Length Configuration:**
- `dense_layers=2` - Additional dense layers for stability
- `dense_timesteps=2` - Reduced dense timesteps for efficiency  
- 161 frames at 720x1280 resolution

Sources: [scripts/wan_t2v_inference.sh:1-28]()

## Parameter Configuration

### Core Generation Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--model_id` | str | `"Wan-AI/Wan2.1-T2V-14B-Diffusers"` | Pretrained model identifier |
| `--prompt` | str | Default fallback | Text description for video generation |
| `--negative_prompt` | str | Auto-generated | Features to avoid in generation |
| `--height` | int | 768 | Video height in pixels |
| `--width` | int | 1280 | Video width in pixels |
| `--num_frames` | int | 69 | Total frames in generated video |
| `--num_inference_steps` | int | 50 | Denoising steps |
| `--seed` | int | 0 | Random seed for reproducibility |

### Radial Attention Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--pattern` | str | `"dense"` | Attention pattern: `"radial"` or `"dense"` |
| `--dense_layers` | int | 0 | Number of layers using dense attention |
| `--dense_timesteps` | int | 0 | Number of timesteps using dense attention |
| `--decay_factor` | float | 1.0 | Controls radial attention window width |

### Parameter Interaction Flow

```mermaid
graph LR
    subgraph "Pattern Selection"
        PATTERN_ARG["--pattern argument"]
        PATTERN_CHECK{"pattern == 'radial'"}
    end
    
    subgraph "Radial Configuration"
        DENSE_LAYERS["--dense_layers<br/>Layer-wise sparsity control"]
        DENSE_TIMESTEPS["--dense_timesteps<br/>Timestep-wise sparsity control"]
        DECAY_FACTOR["--decay_factor<br/>Window width control"]
    end
    
    subgraph "Generation Parameters"
        DIMENSIONS["--height, --width<br/>Video resolution"]
        FRAMES["--num_frames<br/>Video length"]
        STEPS["--num_inference_steps<br/>Quality vs speed"]
    end
    
    subgraph "Attention Replacement"
        REPLACE_FUNC["replace_wan_attention()"]
        PIPE_CALL["pipe() generation"]
    end
    
    PATTERN_ARG --> PATTERN_CHECK
    PATTERN_CHECK -->|Yes| DENSE_LAYERS
    PATTERN_CHECK -->|Yes| DENSE_TIMESTEPS
    PATTERN_CHECK -->|Yes| DECAY_FACTOR
    
    DENSE_LAYERS --> REPLACE_FUNC
    DENSE_TIMESTEPS --> REPLACE_FUNC
    DECAY_FACTOR --> REPLACE_FUNC
    DIMENSIONS --> REPLACE_FUNC
    FRAMES --> REPLACE_FUNC
    
    REPLACE_FUNC --> PIPE_CALL
    
    PATTERN_CHECK -->|No| PIPE_CALL
    DIMENSIONS --> PIPE_CALL
    FRAMES --> PIPE_CALL
    STEPS --> PIPE_CALL
    
    style REPLACE_FUNC fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [wan_t2v_inference.py:15-30](), [wan_t2v_inference.py:54-63]()

## Performance Optimization Configurations

### 1x Length Video Generation

**Recommended Settings:**
```bash
--dense_layers 1
--dense_timesteps 12
--decay_factor 0.2
--num_frames 69
--height 768
--width 1280
```

This configuration provides optimal balance between quality and performance for standard-length videos.

### 2x Length Video Generation

**Recommended Settings:**
```bash
--dense_layers 2
--dense_timesteps 2
--decay_factor 0.2
--num_frames 161
--height 720
--width 1280
```

This configuration enables generation of videos twice the standard length while maintaining efficiency through aggressive sparsity.

### Model and Scheduler Configuration

The system automatically configures several critical components:

- **VAE**: `AutoencoderKLWan` with `torch.float32` precision for stability
- **Scheduler**: `UniPCMultistepScheduler` with flow prediction and `flow_shift=5.0` for 720P+ resolutions
- **Pipeline**: `WanPipeline` with `torch.bfloat16` precision for memory efficiency
- **Default Guidance Scale**: 5.0 for balanced generation quality

Sources: [wan_t2v_inference.py:36-41](), [scripts/wan_t2v_inference.sh:1-28]()

## Output and Results

### Video Export Configuration

The generated video is exported with the following specifications:

| Setting | Value | Location |
|---------|-------|----------|
| **Format** | MP4 | [wan_t2v_inference.py:80]() |
| **Frame Rate** | 16 FPS | [wan_t2v_inference.py:80]() |
| **Default Filename** | `output.mp4` | [wan_t2v_inference.py:23]() |
| **Directory Creation** | Automatic | [wan_t2v_inference.py:76-78]() |

### Quality and Performance Benefits

When using radial attention (`--pattern radial`), the system provides:

- **Memory Efficiency**: Significant reduction in VRAM usage for longer videos
- **Speed Improvement**: Faster generation through sparse attention computation  
- **Extended Length**: Support for 2x length videos (161 frames) with maintained quality
- **Quality Preservation**: Minimal impact on visual quality compared to dense attention

### Example Output Structure

```
project_root/
├── output.mp4          # Generated video (default name)
├── custom_output.mp4   # Custom output filename
└── outputs/
    └── batch_video.mp4 # Directory-based output
```

Sources: [wan_t2v_inference.py:75-80](), [examples/prompt.txt:1]()

---

# Page: Future Model Support

# Future Model Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/mochi_t2v_inference.sh](scripts/mochi_t2v_inference.sh)

</details>



## Purpose and Scope

This document covers the planned future model integrations for the Radial Attention system and their current implementation status. It outlines the roadmap for extending sparse attention support to additional video diffusion models and integration platforms.

For information about currently supported models, see [HunyuanVideo Integration](#3.1) and [WAN Model Integration](#3.2). For usage instructions on existing models, see [HunyuanVideo Inference](#4.1) and [WAN Model Inference](#4.2).

## Current Status Overview

The Radial Attention system maintains an active development roadmap for expanding model support and platform integrations. The following table summarizes the current status of planned features:

| Feature | Priority | Status | Configuration Files |
|---------|----------|--------|-------------------|
| Mochi-1 Support | High | In Development | `scripts/mochi_t2v_inference.sh` |
| ComfyUI Integration | Medium | Planned | ComfyUI-nunchaku repository |
| Multi-GPU Inference | Medium | Planned | Not yet configured |
| LoRA Checkpoint Release | High | Planned | Not yet available |

**Sources:** [README.md:95-101]()

## Mochi-1 Integration

### Current Implementation Status

Mochi-1 support is actively under development, with basic configuration infrastructure already in place. The system includes preliminary configuration parameters for Mochi-1 integration.

```mermaid
graph TB
    subgraph "Mochi-1 Integration Status"
        PLANNED["Mochi-1 Support<br/>Status: In Development"]
        CONFIG["Basic Configuration<br/>scripts/mochi_t2v_inference.sh"]
        MISSING["Missing Components"]
    end
    
    subgraph "Existing Infrastructure"
        CORE["RadialAttention Core<br/>radial_attn/attn_mask.py"]
        UTILS["Utility Functions<br/>radial_attn/utils.py"]
        PATTERN["Attention Pattern<br/>Architecture"]
    end
    
    subgraph "Required Components"
        PROCESSOR["MochiSparseAttnProcessor<br/>Not yet implemented"]
        TRANSFORMER["Mochi Sparse Transformer<br/>Not yet implemented"]
        INFERENCE["mochi_t2v_inference.py<br/>Not yet implemented"]
    end
    
    CONFIG --> PLANNED
    CORE --> PROCESSOR
    UTILS --> PROCESSOR
    PATTERN --> TRANSFORMER
    PROCESSOR --> INFERENCE
    TRANSFORMER --> INFERENCE
    
    MISSING --> PROCESSOR
    MISSING --> TRANSFORMER
    MISSING --> INFERENCE
```

### Configuration Parameters

The preliminary Mochi-1 configuration defines basic timing and layer parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `warmup_timesteps` | 12 | Number of timesteps for model warmup |
| `warmup_layers` | 0 | Number of layers to skip during warmup |

**Sources:** [scripts/mochi_t2v_inference.sh:1-3]()

### Implementation Requirements

Based on the existing model integration patterns, Mochi-1 support will require:

```mermaid
graph LR
    subgraph "Required Components for Mochi-1"
        ATTN_PROC["MochiSparseAttnProcessor2_0<br/>Attention processor class"]
        REPLACE_FUNC["replace_mochi_attention()<br/>Dynamic replacement function"]
        SPARSE_TRANS["MochiSparseTransformer<br/>Model-specific transformer"]
        INFERENCE_SCRIPT["mochi_t2v_inference.py<br/>Main inference script"]
    end
    
    subgraph "Integration Pattern"
        LOAD["Load Mochi Model"]
        CHECK["Check pattern == 'radial'"]
        REPLACE["Apply sparse attention"]
        GENERATE["Generate video"]
    end
    
    ATTN_PROC --> REPLACE_FUNC
    REPLACE_FUNC --> SPARSE_TRANS
    SPARSE_TRANS --> INFERENCE_SCRIPT
    
    LOAD --> CHECK
    CHECK --> REPLACE
    REPLACE --> GENERATE
```

**Sources:** [README.md:98]()

## ComfyUI Integration

### Integration Architecture

ComfyUI integration is planned through the separate ComfyUI-nunchaku repository, which will provide a node-based interface for Radial Attention video generation.

```mermaid
graph TB
    subgraph "ComfyUI Integration Plan"
        COMFYUI["ComfyUI Platform"]
        NUNCHAKU["ComfyUI-nunchaku<br/>Repository"]
        NODES["Radial Attention Nodes"]
    end
    
    subgraph "Core System"
        RADIAL_CORE["Radial Attention Core<br/>This Repository"]
        MODELS["Supported Models<br/>HunyuanVideo, WAN, Mochi"]
        API["Python API Interface"]
    end
    
    subgraph "User Interface"
        WORKFLOW["Visual Workflow Editor"]
        CONFIG_UI["Configuration Interface"]
        OUTPUT["Video Generation Output"]
    end
    
    COMFYUI --> NUNCHAKU
    NUNCHAKU --> NODES
    NODES --> API
    API --> RADIAL_CORE
    RADIAL_CORE --> MODELS
    
    NODES --> WORKFLOW
    WORKFLOW --> CONFIG_UI
    CONFIG_UI --> OUTPUT
```

### Current Status

The ComfyUI integration is in the planning phase, with development targeted for the ComfyUI-nunchaku repository maintained by MIT Han Lab.

**Sources:** [README.md:97]()

## Multi-GPU Inference Support

### Planned Architecture

Multi-GPU support will enable parallel processing for faster video generation and support for longer video sequences.

```mermaid
graph TB
    subgraph "Multi-GPU Architecture Plan"
        COORD["Coordinator Process<br/>GPU 0"]
        GPU1["Worker Process<br/>GPU 1"]
        GPU2["Worker Process<br/>GPU 2"]
        GPUN["Worker Process<br/>GPU N"]
    end
    
    subgraph "Distribution Strategy"
        TEMPORAL["Temporal Parallelism<br/>Frame-based splitting"]
        SPATIAL["Spatial Parallelism<br/>Region-based splitting"]
        MODEL["Model Parallelism<br/>Layer-based splitting"]
    end
    
    subgraph "Communication"
        SYNC["Synchronization Points"]
        REDUCE["Gradient Reduction"]
        MERGE["Output Merging"]
    end
    
    COORD --> GPU1
    COORD --> GPU2
    COORD --> GPUN
    
    TEMPORAL --> COORD
    SPATIAL --> COORD
    MODEL --> COORD
    
    GPU1 --> SYNC
    GPU2 --> SYNC
    GPUN --> SYNC
    
    SYNC --> REDUCE
    REDUCE --> MERGE
```

### Implementation Considerations

Multi-GPU support will need to address:

- **Memory Distribution**: Efficient distribution of attention masks across GPUs
- **Communication Overhead**: Minimizing inter-GPU communication for sparse attention patterns
- **Load Balancing**: Ensuring even workload distribution across available GPUs

**Sources:** [README.md:99]()

## LoRA Checkpoint Release

### Planned Release Components

The system plans to release pre-trained LoRA checkpoints for extended video generation capabilities.

| Component | Purpose | Target Length |
|-----------|---------|---------------|
| HunyuanVideo LoRA | 4x length extension | Up to 500 frames |
| WAN Model LoRA | 4x length extension | Model-dependent |
| Mochi-1 LoRA | Future extension | TBD |

### Integration with Existing System

```mermaid
graph LR
    subgraph "LoRA Checkpoint Integration"
        BASE["Base Model<br/>HunyuanVideo/WAN"]
        LORA["LoRA Weights<br/>4x Extension"]
        MERGED["Extended Model<br/>Capability"]
    end
    
    subgraph "Radial Attention"
        SPARSE["Sparse Attention<br/>O(n log n)"]
        MASK["Attention Masks<br/>Longer sequences"]
        EFFICIENT["Efficient Processing<br/>Extended videos"]
    end
    
    BASE --> LORA
    LORA --> MERGED
    MERGED --> SPARSE
    SPARSE --> MASK
    MASK --> EFFICIENT
```

**Sources:** [README.md:100]()

## Model Integration Framework

### General Integration Pattern

The system follows a consistent pattern for integrating new models, making future additions straightforward:

```mermaid
graph TB
    subgraph "Integration Steps"
        ANALYZE["Analyze Model Architecture<br/>Identify attention layers"]
        PROCESSOR["Create Sparse Processor<br/>ModelSparseAttnProcessor2_0"]
        REPLACE["Implement Replacement<br/>replace_model_attention()"]
        TRANSFORMER["Create Sparse Transformer<br/>Model-specific implementation"]
        SCRIPT["Build Inference Script<br/>model_t2v_inference.py"]
        SHELL["Add Shell Script<br/>model_t2v_inference.sh"]
    end
    
    subgraph "Testing and Validation"
        QUALITY["Quality Validation<br/>Compare with dense attention"]
        PERFORMANCE["Performance Testing<br/>Speed and memory metrics"]
        COMPATIBILITY["Compatibility Check<br/>LoRA and extensions"]
    end
    
    ANALYZE --> PROCESSOR
    PROCESSOR --> REPLACE
    REPLACE --> TRANSFORMER
    TRANSFORMER --> SCRIPT
    SCRIPT --> SHELL
    
    SHELL --> QUALITY
    QUALITY --> PERFORMANCE
    PERFORMANCE --> COMPATIBILITY
```

### Required Components for New Models

Each new model integration requires implementing the following components:

1. **Sparse Attention Processor**: Model-specific attention processor class
2. **Replacement Function**: Dynamic attention replacement functionality
3. **Sparse Transformer**: Modified transformer architecture
4. **Inference Scripts**: Both Python and shell script interfaces
5. **Configuration Parameters**: Model-specific sparse attention settings

**Sources:** [README.md:5](), [README.md:95-101]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides a complete guide for setting up the Radial Attention development environment, installing all required dependencies, and configuring the system for video diffusion model inference. The installation process involves setting up Python environments, installing deep learning frameworks, and configuring specialized sparse attention libraries.

For information about using the system after installation, see [Usage and Inference](#4). For detailed dependency requirements and version specifications, see [Dependencies and Requirements](#5.1). For development tool configuration including pre-commit hooks and code formatting, see [Development Configuration](#5.2).

## Prerequisites and System Requirements

The Radial Attention system requires specific hardware and software configurations to function optimally. The system is designed for GPU-accelerated inference with CUDA support.

### Hardware Requirements

- **GPU**: NVIDIA GPU with CUDA Compute Capability 7.0 or higher
- **Memory**: Minimum 16GB GPU memory recommended for standard inference
- **Storage**: At least 50GB free disk space for models and dependencies

### Software Requirements

- **Operating System**: Linux (Ubuntu 18.04+ recommended) or macOS
- **CUDA**: Version 12.4 (recommended) or compatible versions
- **Python**: Version 3.12 (required)
- **Git**: For repository cloning with submodule support

**Installation Flow Overview**

```mermaid
graph TD
    A["clone_repository"] --> B["setup_conda_env"]
    B --> C["install_pytorch"]
    C --> D["install_requirements"]
    D --> E["install_flash_attn"]
    E --> F["install_flashinfer"]
    F --> G["verify_installation"]
    
    subgraph "Repository Setup"
        A
        H["git_submodules"] --> A
    end
    
    subgraph "Environment Setup"
        B
        I["python_3_12"] --> B
        J["conda_activate"] --> B
    end
    
    subgraph "Core Dependencies"
        C
        D
        K["torch_2_5_1"] --> C
        L["requirements_txt"] --> D
    end
    
    subgraph "Specialized Libraries"
        E
        F
        M["flash_attn_build"] --> E
        N["flashinfer_whl"] --> F
    end
```

Sources: [README.md:50-75]()

## Repository Setup

### Cloning the Repository

The repository must be cloned with the `--recursive` flag to properly initialize the FlashInfer submodule dependency.

```bash
git clone git@github.com:mit-han-lab/radial-attention --recursive
cd radial-attention
```

The `--recursive` flag is essential because the system depends on the FlashInfer library, which is included as a Git submodule. The submodule configuration is defined in [.gitmodules:1-4](), which specifies the FlashInfer repository location.

**Repository Structure After Cloning**

```mermaid
graph TB
    A["radial-attention/"] --> B["radial_attn/"]
    A --> C["scripts/"]
    A --> D["examples/"]
    A --> E["flashinfer/"]
    A --> F["requirements.txt"]
    A --> G["README.md"]
    
    B --> B1["attn_mask.py"]
    B --> B2["utils.py"]
    B --> B3["__init__.py"]
    
    C --> C1["hunyuan_t2v_inference.sh"]
    C --> C2["wan_t2v_inference.sh"]
    
    E --> E1["flashinfer_submodule"]
    
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: [README.md:54-56](), [.gitmodules:1-4]()

## Environment Configuration

### Conda Environment Setup

Create and activate a dedicated conda environment with Python 3.12:

```bash
conda create -n radial python==3.12 -y
conda activate radial
```

Python 3.12 is specifically required for compatibility with the deep learning frameworks and sparse attention libraries used in the system.

### CUDA and PyTorch Installation

Install PyTorch 2.5.1 with CUDA 12.4 support:

```bash
pip install torch==2.5.1 torchvision==0.20.1 torchaudio==2.5.1 --index-url https://download.pytorch.org/whl/cu124
```

The specific version requirements are critical for compatibility with FlashInfer and the sparse attention implementations. The CUDA 12.4 version provides optimal performance for the block-sparse attention operations.

Sources: [README.md:62-67]()

## Dependency Installation

### Core Dependencies

Install the core Python dependencies from the requirements file:

```bash
pip install -r requirements.txt
```

The `requirements.txt` file contains over 100 dependencies including:

| Category | Key Dependencies | Purpose |
|----------|------------------|---------|
| Deep Learning | `torch==2.5.1+cu124`, `torchvision==0.20.1+cu124` | Core ML framework |
| Transformers | `transformers==4.46.3`, `diffusers` (from git) | Model architectures |
| Acceleration | `accelerate==1.1.1`, `triton==3.1.0` | Training/inference optimization |
| Computer Vision | `opencv-python==4.9.0.80`, `pillow==10.2.0` | Image/video processing |
| Scientific Computing | `numpy==1.26.4`, `scipy==1.15.1` | Numerical operations |

**Dependency Architecture**

```mermaid
graph TB
    subgraph "Core Framework"
        A["torch==2.5.1"]
        B["transformers==4.46.3"]
        C["diffusers_git"]
    end
    
    subgraph "Acceleration Libraries"
        D["accelerate==1.1.1"]
        E["triton==3.1.0"]
        F["flash-attn"]
        G["flashinfer-python"]
    end
    
    subgraph "Model Support"
        H["peft==0.15.2"]
        I["safetensors==0.4.3"]
        J["huggingface-hub==0.27.1"]
    end
    
    subgraph "Utilities"
        K["einops==0.7.0"]
        L["opencv-python==4.9.0.80"]
        M["tqdm==4.66.2"]
    end
    
    A --> D
    A --> E
    B --> C
    C --> H
    D --> F
    E --> G
    
    F --> A
    G --> A
```

Sources: [requirements.txt:1-104]()

### Flash Attention Installation

Install Flash Attention for optimized attention computation:

```bash
pip install flash-attn --no-build-isolation
```

The `--no-build-isolation` flag is required to ensure proper compilation with the existing CUDA environment.

### FlashInfer Installation

Install FlashInfer for block-sparse attention operations:

```bash
pip install flashinfer-python -i https://flashinfer.ai/whl/cu124/torch2.5/
```

FlashInfer provides the core block-sparse attention functionality that enables the O(n log n) complexity of radial attention. The specific index URL ensures compatibility with CUDA 12.4 and PyTorch 2.5.

Sources: [README.md:69-75]()

## Installation Verification

### Basic Import Test

Verify the installation by testing core imports:

```python
import torch
import radial_attn
from radial_attn.attn_mask import RadialAttention, MaskMap
import flashinfer
```

### GPU Availability Check

Verify CUDA and GPU availability:

```python
print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA version: {torch.version.cuda}")
print(f"GPU count: {torch.cuda.device_count()}")
```

### Quick Functionality Test

Test basic radial attention mask generation:

```python
from radial_attn.attn_mask import RadialAttention

# Test mask generation
mask_fn = RadialAttention(
    num_frames=16,
    height=32,
    width=32,
    decay_factor=0.5,
    dense_layers=0,
    dense_timesteps=0
)

# Generate test mask
block_indices, block_offset = mask_fn()
print(f"Generated mask with {len(block_indices)} blocks")
```

## Common Installation Issues

### CUDA Version Mismatch

If you encounter CUDA version conflicts:

1. Verify your system CUDA version: `nvidia-smi`
2. Ensure PyTorch CUDA version matches: `torch.version.cuda`
3. Reinstall PyTorch with the correct CUDA version

### FlashInfer Compilation Issues

If FlashInfer installation fails:

1. Ensure CUDA development tools are installed
2. Verify `nvcc` is available in PATH
3. Try installing from source if wheel installation fails

### Memory Issues During Installation

For systems with limited memory:

1. Use `pip install --no-cache-dir` to avoid caching large packages
2. Install dependencies in smaller batches
3. Close other applications during installation

**Installation Troubleshooting Flow**

```mermaid
graph TD
    A["installation_error"] --> B{"cuda_error?"}
    B -->|Yes| C["check_nvidia_smi"]
    B -->|No| D{"flashinfer_error?"}
    
    C --> E["reinstall_pytorch_cuda"]
    D -->|Yes| F["install_cuda_dev_tools"]
    D -->|No| G{"memory_error?"}
    
    F --> H["rebuild_flashinfer"]
    G -->|Yes| I["use_no_cache_dir"]
    G -->|No| J["check_python_version"]
    
    E --> K["verify_installation"]
    H --> K
    I --> K
    J --> K
```

Sources: [README.md:59-75]()

## Next Steps

After successful installation, you can:

1. Run inference examples using the shell scripts in [Usage and Inference](#4)
2. Configure development tools as described in [Development Configuration](#5.2)
3. Explore model-specific integrations in [Model Integrations](#3)

The installation provides all necessary components for running radial attention with HunyuanVideo and WAN models, including the sparse attention processors, mask generation utilities, and inference scripts.

Sources: [README.md:50-101]()

---

# Page: Dependencies and Requirements

# Dependencies and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [requirements.txt](requirements.txt)

</details>



This document provides a comprehensive overview of all system dependencies, external libraries, and requirements needed to run the Radial Attention system. It covers Python package dependencies, external submodules, hardware requirements, and version compatibility specifications.

For information about development environment configuration and tooling setup, see [Development Configuration](#5.2).

## System Dependencies Overview

The Radial Attention system requires a carefully orchestrated set of dependencies to support video diffusion model inference with sparse attention mechanisms. The dependencies fall into several key categories: core machine learning frameworks, video diffusion model libraries, CUDA acceleration libraries, and development utilities.

```mermaid
graph TB
    subgraph "Core ML Framework"
        TORCH["torch==2.5.1+cu124"]
        TORCHVISION["torchvision==0.20.1+cu124"]
        TORCHAUDIO["torchaudio==2.5.1+cu124"]
        TRITON["triton==3.1.0"]
    end
    
    subgraph "Diffusion Model Libraries"
        DIFFUSERS["diffusers (git+huggingface)"]
        TRANSFORMERS["transformers==4.46.3"]
        ACCELERATE["accelerate==1.1.1"]
        HF_HUB["huggingface-hub==0.27.1"]
    end
    
    subgraph "Sparse Attention Backend"
        FLASHINFER["flashinfer (git submodule)"]
        FLASHINFER_GIT["flashinfer-ai/flashinfer.git"]
    end
    
    subgraph "CUDA Libraries"
        CUBLAS["nvidia-cublas-cu12==12.4.5.8"]
        CUDNN["nvidia-cudnn-cu12==9.1.0.70"]
        CUFFT["nvidia-cufft-cu12==11.2.1.3"]
        CUSOLVER["nvidia-cusolver-cu12==11.6.1.9"]
        NCCL["nvidia-nccl-cu12==2.21.5"]
    end
    
    subgraph "Video Processing"
        OPENCV["opencv-python==4.9.0.80"]
        IMAGEIO["imageio==2.34.0"]
        FFMPEG["imageio-ffmpeg==0.5.1"]
    end
    
    TORCH --> DIFFUSERS
    TRANSFORMERS --> DIFFUSERS
    ACCELERATE --> DIFFUSERS
    FLASHINFER --> TORCH
    FLASHINFER_GIT --> FLASHINFER
    CUBLAS --> TORCH
    CUDNN --> TORCH
```

**Dependency Architecture Overview**
Sources: [requirements.txt:1-104](), [.gitmodules:1-4]()

## Python Package Dependencies

### Core Machine Learning Framework

The system is built on PyTorch 2.5.1 with CUDA 12.4 support, providing the foundational tensor operations and GPU acceleration required for video diffusion model inference.

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | 2.5.1+cu124 | Core tensor operations and neural network framework |
| `torchvision` | 0.20.1+cu124 | Computer vision utilities and transforms |
| `torchaudio` | 2.5.1+cu124 | Audio processing utilities |
| `triton` | 3.1.0 | GPU kernel compilation and optimization |
| `torchao` | 0.8.0 | PyTorch architecture optimization |

Sources: [requirements.txt:92-99]()

### Diffusion Model Libraries

The Hugging Face ecosystem provides the core diffusion model implementations that the radial attention system integrates with.

| Package | Version | Purpose |
|---------|---------|---------|
| `diffusers` | git+huggingface | Video diffusion model pipelines and schedulers |
| `transformers` | 4.46.3 | Transformer model architectures and tokenizers |
| `accelerate` | 1.1.1 | Distributed training and inference acceleration |
| `huggingface-hub` | 0.27.1 | Model hub integration and downloading |
| `peft` | 0.15.2 | Parameter-Efficient Fine-Tuning for LoRA support |

The `diffusers` package is installed directly from the Hugging Face GitHub repository to ensure compatibility with the latest video diffusion model implementations.

Sources: [requirements.txt:11](), [requirements.txt:97](), [requirements.txt:1](), [requirements.txt:25](), [requirements.txt:104]()

### CUDA Acceleration Libraries

NVIDIA CUDA libraries provide GPU acceleration for tensor operations and neural network computations.

| Package | Version | Purpose |
|---------|---------|---------|
| `nvidia-cublas-cu12` | 12.4.5.8 | Basic Linear Algebra Subprograms on GPU |
| `nvidia-cudnn-cu12` | 9.1.0.70 | Deep Neural Network library |
| `nvidia-cufft-cu12` | 11.2.1.3 | Fast Fourier Transform library |
| `nvidia-cusolver-cu12` | 11.6.1.9 | Linear algebra solver library |
| `nvidia-cusparse-cu12` | 12.3.1.170 | Sparse matrix operations |
| `nvidia-nccl-cu12` | 2.21.5 | Multi-GPU communication |

Sources: [requirements.txt:46-57]()

## External Dependencies

### FlashInfer Submodule

The FlashInfer library provides optimized block-sparse attention kernels that enable efficient computation of the radial attention patterns.

```mermaid
graph LR
    subgraph "External Repository"
        FLASHINFER_REPO["flashinfer-ai/flashinfer.git"]
    end
    
    subgraph "Local Submodule"
        FLASHINFER_LOCAL["flashinfer/"]
        SPARSE_KERNELS["Block-Sparse Attention Kernels"]
        GPU_OPTIMIZATION["GPU Memory Optimization"]
    end
    
    subgraph "Integration Points"
        ATTN_MASK["radial_attn/attn_mask.py"]
        MASK_MAP["MaskMap class"]
        RADIAL_ATTN["RadialAttention function"]
    end
    
    FLASHINFER_REPO --> FLASHINFER_LOCAL
    FLASHINFER_LOCAL --> SPARSE_KERNELS
    FLASHINFER_LOCAL --> GPU_OPTIMIZATION
    SPARSE_KERNELS --> ATTN_MASK
    GPU_OPTIMIZATION --> MASK_MAP
    ATTN_MASK --> RADIAL_ATTN
```

**FlashInfer Integration Architecture**
Sources: [.gitmodules:1-4]()

The FlashInfer submodule is configured as a Git submodule pointing to `https://github.com/flashinfer-ai/flashinfer.git`. This provides:

- **Block-sparse attention kernels**: Optimized CUDA kernels for computing attention with sparse patterns
- **Memory-efficient computation**: Reduced GPU memory usage through selective attention computation
- **Integration with PyTorch**: Native PyTorch tensor compatibility and autograd support

### Development and Testing Dependencies

Development tools and testing frameworks support code quality and project maintenance.

| Package | Version | Purpose |
|---------|---------|---------|
| `pytest` | 8.3.5 | Testing framework |
| `ruff` | 0.9.2 | Fast Python linter and formatter |
| `black` | - | Code formatting (implied by pre-commit) |
| `pre-commit` | - | Git hooks for code quality |

Sources: [requirements.txt:69](), [requirements.txt:76]()

## Video Processing Dependencies

Video generation and processing capabilities are provided by computer vision and multimedia libraries.

| Package | Version | Purpose |
|---------|---------|---------|
| `opencv-python` | 4.9.0.80 | Computer vision and image processing |
| `imageio` | 2.34.0 | Image and video I/O operations |
| `imageio-ffmpeg` | 0.5.1 | FFmpeg backend for video processing |
| `pillow` | 10.2.0 | Image processing and manipulation |

Sources: [requirements.txt:58](), [requirements.txt:27-28](), [requirements.txt:62]()

## Mathematical and Scientific Computing

Scientific computing libraries support tensor operations, mathematical functions, and data processing.

| Package | Version | Purpose |
|---------|---------|---------|
| `numpy` | 1.26.4 | Fundamental array computing |
| `scipy` | 1.15.1 | Scientific computing algorithms |
| `einops` | 0.7.0 | Tensor dimension manipulation |
| `matplotlib` | 3.10.0 | Plotting and data visualization |

Sources: [requirements.txt:45](), [requirements.txt:79](), [requirements.txt:13](), [requirements.txt:40]()

## Hardware Requirements

### GPU Requirements

The system requires NVIDIA GPUs with CUDA compute capability 7.0 or higher:

- **CUDA Version**: 12.4 or compatible
- **GPU Memory**: Minimum 24GB VRAM recommended for video generation
- **Compute Capability**: 7.0+ (Tesla V100, RTX 20/30/40 series, A100, H100)

### System Requirements

- **Python Version**: 3.8+ (recommended 3.10+)
- **Operating System**: Linux (Ubuntu 20.04+), Windows 10/11 with WSL2
- **RAM**: 32GB+ system memory recommended
- **Storage**: 100GB+ free space for models and generated videos

## Version Compatibility

### PyTorch Ecosystem Compatibility

The system requires specific version alignment between PyTorch and related libraries:

- PyTorch 2.5.1 with CUDA 12.4 support
- Compatible torchvision and torchaudio versions
- Triton 3.1.0 for kernel optimization

### Model Compatibility

The dependency versions are specifically chosen to support:

- **HunyuanVideo**: Latest model checkpoints and pipeline implementations
- **WAN 2.1-14B**: Model architecture and attention mechanisms  
- **Future Mochi-1 support**: Planned compatibility with upcoming release

Sources: [requirements.txt:92-99]()

---

# Page: Development Configuration

# Development Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)

</details>



This page covers the development tools configuration and code quality setup for the Radial Attention project. It documents the pre-commit hooks, code formatting tools, and linting configurations that maintain code consistency and quality standards throughout the development process.

For information about system dependencies and installation requirements, see [Dependencies and Requirements](#5.1).

## Development Tools Overview

The project uses a comprehensive set of development tools to ensure code quality, consistency, and maintainability. The development configuration centers around pre-commit hooks that automatically format, lint, and validate code before commits.

### Pre-commit Hook Architecture

```mermaid
graph TD
    DEV["Developer"]
    COMMIT["git commit"]
    PRECOMMIT["pre-commit hooks"]
    
    subgraph "Code Quality Tools"
        BASIC["Basic Checks<br/>check-symlinks<br/>trailing-whitespace<br/>end-of-file-fixer<br/>check-yaml<br/>check-toml<br/>check-ast"]
        ISORT["Import Sorting<br/>isort"]
        RUFF["Linting<br/>ruff"]
        BLACK["Code Formatting<br/>black"]
        NBSTRIP["Notebook Cleanup<br/>nbstripout"]
        YAMLFMT["YAML Formatting<br/>yamlfmt"] 
        MDFMT["Markdown Formatting<br/>mdformat"]
    end
    
    SUCCESS["Commit Success"]
    FAILURE["Commit Blocked<br/>Fix Issues"]
    
    DEV --> COMMIT
    COMMIT --> PRECOMMIT
    PRECOMMIT --> BASIC
    PRECOMMIT --> ISORT
    PRECOMMIT --> RUFF
    PRECOMMIT --> BLACK
    PRECOMMIT --> NBSTRIP
    PRECOMMIT --> YAMLFMT
    PRECOMMIT --> MDFMT
    
    BASIC --> SUCCESS
    ISORT --> SUCCESS
    RUFF --> SUCCESS
    BLACK --> SUCCESS
    NBSTRIP --> SUCCESS
    YAMLFMT --> SUCCESS
    MDFMT --> SUCCESS
    
    BASIC --> FAILURE
    ISORT --> FAILURE
    RUFF --> FAILURE
    BLACK --> FAILURE
```

Sources: [.pre-commit-config.yaml:1-55]()

### Configuration Files Relationship

```mermaid
graph TB
    subgraph "Configuration Files"
        PRECOMMIT[".pre-commit-config.yaml<br/>Hook Configuration"]
        PYPROJECT["pyproject.toml<br/>Tool Settings"]
        GITIGNORE[".gitignore<br/>Git Exclusions"]
    end
    
    subgraph "Development Tools"
        ISORT_TOOL["isort<br/>Import Sorting"]
        BLACK_TOOL["black<br/>Code Formatting"]
        RUFF_TOOL["ruff<br/>Linting"]
    end
    
    subgraph "Target Directories"
        NUNCHAKU["nunchaku/"]
        EXAMPLES["examples/"]
        TESTS["tests/"]
        APP["app/"]
    end
    
    PRECOMMIT --> ISORT_TOOL
    PRECOMMIT --> BLACK_TOOL
    PRECOMMIT --> RUFF_TOOL
    
    PYPROJECT --> ISORT_TOOL
    PYPROJECT --> BLACK_TOOL
    PYPROJECT --> RUFF_TOOL
    
    ISORT_TOOL --> NUNCHAKU
    ISORT_TOOL --> EXAMPLES
    ISORT_TOOL --> TESTS
    ISORT_TOOL --> APP
    
    BLACK_TOOL --> NUNCHAKU
    BLACK_TOOL --> EXAMPLES
    BLACK_TOOL --> TESTS
    BLACK_TOOL --> APP
    
    RUFF_TOOL --> NUNCHAKU
    RUFF_TOOL --> EXAMPLES
    RUFF_TOOL --> TESTS
    RUFF_TOOL --> APP
```

Sources: [.pre-commit-config.yaml:1-55](), [pyproject.toml:1-12]()

## Pre-commit Configuration

The pre-commit configuration is defined in [.pre-commit-config.yaml:1-55]() and includes multiple repositories with specific hooks and configurations.

### Basic Code Quality Checks

The configuration includes fundamental code quality checks from the `pre-commit-hooks` repository:

| Hook | Purpose | Configuration |
|------|---------|---------------|
| `check-symlinks` | Validates symbolic links | Default |
| `destroyed-symlinks` | Detects broken symlinks | Default |
| `trailing-whitespace` | Removes trailing whitespace | Default |
| `end-of-file-fixer` | Ensures files end with newline | Default |
| `check-yaml` | Validates YAML syntax | `--allow-multiple-documents` |
| `check-toml` | Validates TOML syntax | Default |
| `check-ast` | Validates Python AST | Default |
| `check-added-large-files` | Prevents large file commits | Default |
| `check-merge-conflict` | Detects merge conflict markers | Default |
| `detect-private-key` | Prevents private key commits | Default |

Sources: [.pre-commit-config.yaml:4-20]()

### Import Sorting with isort

The `isort` configuration sorts Python imports consistently:

- **Version**: `5.13.2`
- **Profile**: `black` (compatible with Black formatter)
- **Known first party**: `nunchaku`
- **Line length**: `120` characters

Configuration is split between [.pre-commit-config.yaml:21-24]() and [pyproject.toml:1-5]().

### Linting with ruff

The `ruff` linter configuration provides fast Python linting:

- **Version**: `v0.11.2`
- **Fixable errors**: `F401` (unused imports)
- **Target files**: `^(nunchaku/|examples/|tests/|app/)`
- **Exclusions**: `.ipynb` files
- **Line length**: `120` characters

Sources: [.pre-commit-config.yaml:25-31](), [pyproject.toml:10-12]()

### Code Formatting with Black

Black provides consistent Python code formatting:

- **Version**: `24.10.0`
- **Line length**: `120` characters
- **Target version**: Python 3.11
- **Target files**: `^(nunchaku/|examples/|tests/|app/)`
- **Jupyter support**: Enabled via `black-jupyter`

Sources: [.pre-commit-config.yaml:32-38](), [pyproject.toml:6-9]()

### Notebook Management

Jupyter notebook cleanup is handled by `nbstripout`:

- **Version**: `0.8.1`
- **Keep output**: Enabled
- **Preserved metadata**: `kernelspec`, `language_info.version`

Sources: [.pre-commit-config.yaml:39-45]()

### Documentation Formatting

Documentation files are automatically formatted:

- **YAML formatting**: `yamlfmt` v0.17.0
- **Markdown formatting**: `mdformat` v0.7.22

Sources: [.pre-commit-config.yaml:46-54]()

## Development Workflow Integration

### Setup Process

1. **Install pre-commit**: `pip install pre-commit`
2. **Install hooks**: `pre-commit install`
3. **Run on all files**: `pre-commit run --all-files`

### Commit Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git"
    participant PC as "Pre-commit"
    participant Tools as "Quality Tools"
    
    Dev->>Git: git add files
    Dev->>Git: git commit
    Git->>PC: Trigger pre-commit hooks
    PC->>Tools: Run isort
    PC->>Tools: Run ruff
    PC->>Tools: Run black
    PC->>Tools: Run other checks
    
    alt All checks pass
        Tools->>PC: Success
        PC->>Git: Allow commit
        Git->>Dev: Commit successful
    else Checks fail
        Tools->>PC: Failure
        PC->>Git: Block commit
        Git->>Dev: Fix issues and retry
    end
```

Sources: [.pre-commit-config.yaml:2]()

### Manual Execution

Pre-commit hooks can be run manually at different stages:

- **Pre-commit**: Automatic on `git commit`
- **Pre-push**: Automatic on `git push`
- **Manual**: Via `pre-commit run`

Sources: [.pre-commit-config.yaml:2]()

## Configuration Standards

### Line Length Consistency

All tools are configured with a consistent 120-character line length:

| Tool | Configuration File | Setting |
|------|-------------------|---------|
| `isort` | `pyproject.toml` | `line_length = 120` |
| `black` | `pyproject.toml` | `line-length = 120` |
| `ruff` | `pyproject.toml` | `line-length = 120` |
| `black` (pre-commit) | `.pre-commit-config.yaml` | `args: [-l, "120"]` |

Sources: [pyproject.toml:4](), [pyproject.toml:7](), [pyproject.toml:11](), [.pre-commit-config.yaml:37]()

### Target Directory Scope

Development tools target specific directories to maintain focus on project code:

- `nunchaku/` - Main package code
- `examples/` - Example scripts
- `tests/` - Test code
- `app/` - Application code

Sources: [.pre-commit-config.yaml:30](), [.pre-commit-config.yaml:38]()

### Git Integration

The `.gitignore` file currently excludes minimal files:

- `.DS_Store` - macOS system files

Sources: [.gitignore:1]()

This development configuration ensures consistent code quality and formatting across the Radial Attention project, making collaboration easier and maintaining professional code standards.

---

# Page: License and Legal

# License and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENCE.txt](LICENCE.txt)

</details>



This document covers the licensing terms and legal information for the Radial Attention system. It explains the rights and obligations for users, contributors, and developers working with the codebase.

For information about installation and setup requirements, see [Installation and Setup](#5). For details about the core system architecture, see [Core Radial Attention System](#2).

## License Overview

The Radial Attention system is released under the **Apache License, Version 2.0**, with copyright held by MIT HAN Lab. This is a permissive open-source license that allows broad usage while maintaining certain attribution and warranty disclaimer requirements.

### License Structure

```mermaid
graph TB
    subgraph "Apache License 2.0"
        LICENSE[LICENCE.txt]
        COPYRIGHT["Copyright 2025 MIT HAN Lab"]
        TERMS["Apache 2.0 Terms and Conditions"]
    end
    
    subgraph "Covered Components"
        CORE["radial_attn/*"]
        HUNYUAN["hunyuan_video/*"]
        WAN["wan/*"]
        SCRIPTS["*.py inference scripts"]
        CONFIGS["*.sh shell scripts"]
    end
    
    subgraph "Third-Party Dependencies"
        PYTORCH["PyTorch"]
        DIFFUSERS["Diffusers"]
        FLASHINFER["FlashInfer Submodule"]
        TRANSFORMERS["Transformers"]
    end
    
    LICENSE --> COPYRIGHT
    LICENSE --> TERMS
    
    TERMS --> CORE
    TERMS --> HUNYUAN
    TERMS --> WAN
    TERMS --> SCRIPTS
    TERMS --> CONFIGS
    
    CORE -.-> PYTORCH
    HUNYUAN -.-> DIFFUSERS
    WAN -.-> TRANSFORMERS
    CORE -.-> FLASHINFER
```

**Sources:** [LICENCE.txt:1-202]()

## Key Terms and Permissions

### Granted Rights

The Apache License 2.0 provides the following permissions:

| Permission | Description | Code Reference |
|------------|-------------|----------------|
| **Use** | Run the software for any purpose | All `.py` files in repository |
| **Modification** | Create derivative works | `radial_attn/`, `hunyuan_video/`, `wan/` |
| **Distribution** | Share original or modified versions | Entire codebase |
| **Patent Grant** | Use any patents covering the software | Contributors' patent claims |
| **Private Use** | Use privately without disclosure | All components |
| **Commercial Use** | Use for commercial purposes | All inference scripts |

### License Compliance Workflow

```mermaid
graph TD
    START["Using Radial Attention"]
    
    subgraph "Distribution Requirements"
        INCLUDE_LICENSE["Include LICENCE.txt"]
        INCLUDE_COPYRIGHT["Include Copyright Notice"]
        MARK_CHANGES["Mark Modified Files"]
        INCLUDE_NOTICE["Include NOTICE file if exists"]
    end
    
    subgraph "Patent Considerations"
        NO_PATENT_LITIGATION["No Patent Litigation Against Project"]
        PATENT_TERMINATION["Patent License Terminates if Sued"]
    end
    
    subgraph "Compliance Actions"
        COPY_LICENSE["Copy LICENCE.txt to distribution"]
        ADD_HEADERS["Add license headers to modified files"]
        DOCUMENT_CHANGES["Document modifications in source"]
        RETAIN_NOTICES["Retain all existing notices"]
    end
    
    START --> INCLUDE_LICENSE
    INCLUDE_LICENSE --> INCLUDE_COPYRIGHT
    INCLUDE_COPYRIGHT --> MARK_CHANGES
    MARK_CHANGES --> INCLUDE_NOTICE
    
    START --> NO_PATENT_LITIGATION
    NO_PATENT_LITIGATION --> PATENT_TERMINATION
    
    INCLUDE_LICENSE --> COPY_LICENSE
    INCLUDE_COPYRIGHT --> ADD_HEADERS
    MARK_CHANGES --> DOCUMENT_CHANGES
    INCLUDE_NOTICE --> RETAIN_NOTICES
```

**Sources:** [LICENCE.txt:89-128](), [LICENCE.txt:66-87]()

## Attribution Requirements

### Copyright Notice

The required copyright notice format is specified in the license:

```
Copyright 2025 MIT HAN Lab

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
```

### File Modification Headers

When modifying source files, developers must add prominent notices indicating changes. The license requires modified files to carry notices stating the modifications were made.

**Sources:** [LICENCE.txt:189-201](), [LICENCE.txt:97-98]()

## Third-Party Dependencies

The Radial Attention system integrates with several third-party libraries, each with their own licensing terms:

### Dependency License Matrix

| Component | License | Integration Type | Files |
|-----------|---------|------------------|-------|
| **PyTorch** | BSD-3-Clause | Runtime Dependency | `requirements.txt` |
| **Diffusers** | Apache 2.0 | Runtime Dependency | `hunyuan_video/`, `wan/` |
| **Transformers** | Apache 2.0 | Runtime Dependency | Model loading code |
| **FlashInfer** | Apache 2.0 | Git Submodule | `3rdparty/flashinfer/` |

### Submodule Licensing

```mermaid
graph LR
    subgraph "Main Repository"
        MAIN_REPO["radial-attention"]
        MAIN_LICENSE["Apache 2.0 License"]
    end
    
    subgraph "Git Submodules"
        FLASHINFER_SUB["3rdparty/flashinfer"]
        FLASHINFER_LICENSE["FlashInfer Apache 2.0"]
    end
    
    subgraph "Runtime Dependencies"
        PYTORCH_DEP["PyTorch"]
        DIFFUSERS_DEP["Diffusers"]
        TRANSFORMERS_DEP["Transformers"]
    end
    
    MAIN_REPO --> MAIN_LICENSE
    MAIN_REPO --> FLASHINFER_SUB
    FLASHINFER_SUB --> FLASHINFER_LICENSE
    
    MAIN_REPO -.-> PYTORCH_DEP
    MAIN_REPO -.-> DIFFUSERS_DEP
    MAIN_REPO -.-> TRANSFORMERS_DEP
```

**Sources:** [LICENCE.txt:1-202]()

## Warranty and Liability Disclaimers

### "AS IS" Basis

The Apache License includes important disclaimers:

- **No Warranty**: Software provided "AS IS" without warranties of any kind
- **No Liability**: Contributors not liable for damages from use of the software
- **User Responsibility**: Users assume all risks when using the software

### Key Disclaimer Sections

| Section | Coverage | License Lines |
|---------|----------|---------------|
| **Section 7** | Warranty Disclaimer | [LICENCE.txt:143-151]() |
| **Section 8** | Liability Limitation | [LICENCE.txt:153-163]() |
| **Section 9** | Additional Liability | [LICENCE.txt:165-174]() |

## Compliance Best Practices

### For End Users

1. **Include License**: Always include `LICENCE.txt` with distributions
2. **Preserve Copyright**: Maintain copyright notices in source files
3. **Document Usage**: Keep records of how the software is used

### For Contributors

1. **Contribution Agreement**: Contributions submitted under Apache 2.0 terms
2. **Original Work**: Ensure contributions are original or properly licensed
3. **Patent Rights**: Understand patent grant implications

### For Commercial Users

1. **Commercial Use Permitted**: No restrictions on commercial usage
2. **Patent Protection**: Benefit from patent grant provisions
3. **Compliance Documentation**: Maintain compliance records for audits

**Sources:** [LICENCE.txt:130-136](), [LICENCE.txt:66-87]()

## Contact and Legal Questions

For legal questions regarding the Radial Attention system licensing, contact MIT HAN Lab. The copyright holder information is specified in the license file as "MIT HAN Lab" with a 2025 copyright date.

**Sources:** [LICENCE.txt:189]()