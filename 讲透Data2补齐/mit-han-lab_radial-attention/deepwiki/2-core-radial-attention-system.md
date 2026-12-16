<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/radial-attention · page 2 Core Radial Attention System · fetched 2026-11-22 -->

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

