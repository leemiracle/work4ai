<!-- source: DeepWiki mcp.deepwiki.com · repo linkedin/Liger-Kernel · page 6 Memory Optimization Techniques · fetched 2026-11-17 -->

# Memory Optimization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liger_kernel/ops/cross_entropy.py](src/liger_kernel/ops/cross_entropy.py)
- [src/liger_kernel/ops/fused_linear_cross_entropy.py](src/liger_kernel/ops/fused_linear_cross_entropy.py)
- [src/liger_kernel/ops/geglu.py](src/liger_kernel/ops/geglu.py)
- [src/liger_kernel/ops/rms_norm.py](src/liger_kernel/ops/rms_norm.py)
- [src/liger_kernel/ops/swiglu.py](src/liger_kernel/ops/swiglu.py)
- [src/liger_kernel/ops/utils.py](src/liger_kernel/ops/utils.py)
- [src/liger_kernel/transformers/cross_entropy.py](src/liger_kernel/transformers/cross_entropy.py)
- [src/liger_kernel/transformers/fused_linear_cross_entropy.py](src/liger_kernel/transformers/fused_linear_cross_entropy.py)
- [src/liger_kernel/transformers/rms_norm.py](src/liger_kernel/transformers/rms_norm.py)
- [test/transformers/test_cross_entropy.py](test/transformers/test_cross_entropy.py)
- [test/transformers/test_fused_linear_cross_entropy.py](test/transformers/test_fused_linear_cross_entropy.py)
- [test/transformers/test_rms_norm.py](test/transformers/test_rms_norm.py)

</details>



This page provides a comprehensive guide to the memory optimization strategies employed throughout Liger-Kernel to enable efficient training of large language models. These techniques are fundamental to achieving the 60-80% memory savings advertised by the library.

**Scope**: This page covers low-level memory optimization patterns including chunking strategies, Triton kernel design, precision management, and in-place computation. For higher-level loss function implementations that use these techniques, see [Chunked Loss System (FlexChunkLoss)](#5) and [Cross Entropy and Fused Linear Cross Entropy](#4.1). For Triton kernel configuration details, see [Triton Kernel Design](#6.2).

---

## The Memory Problem in LLM Training

### Vocabulary Size Memory Explosion

The fundamental memory challenge in LLM training arises from the vocabulary projection layer, where hidden states (dimension `H`) are projected to vocabulary logits (dimension `V`):

```
Traditional Approach:
  Hidden States: (B×T, H)  →  Linear Layer  →  Logits: (B×T, V)  →  Loss Function
  
Memory Required: O(B×T×V)
```

For modern LLMs, vocabulary sizes (`V`) often range from 32K to 128K tokens, while hidden dimensions (`H`) typically range from 4K to 8K. This disparity creates a memory bottleneck: **V >> H**, causing memory usage to explode when materializing full logit tensors.

**Example**: For LLaMA-style models:
- Batch size × Sequence length (B×T): 4096 tokens
- Hidden dimension (H): 4096
- Vocabulary size (V): 32000

Memory for logits: 4096 × 32000 × 4 bytes (fp32) = **512 MB** per forward pass.

**Sources**: [src/liger_kernel/ops/fused_linear_cross_entropy.py:57-64]()

---

## Chunking Strategy

### Core Principle: Avoid Full Logit Materialization

The chunking strategy eliminates the need to materialize the full `(B×T, V)` logit tensor by processing inputs in smaller chunks. This is the primary memory optimization technique used across all fused linear losses.

```mermaid
graph TB
    subgraph "Traditional Approach"
        H1["Hidden States<br/>(BT × H)"]
        L1["Linear Layer<br/>W: (V × H)"]
        Logits1["Logits (BT × V)<br/>MEMORY BOTTLENECK"]
        Loss1["Loss Function"]
        H1 --> L1
        L1 --> Logits1
        Logits1 --> Loss1
    end
    
    subgraph "Liger Chunked Approach"
        H2["Hidden States<br/>(BT × H)"]
        Split["Split into chunks<br/>chunk_size × H"]
        Chunk1["Chunk 1"]
        Chunk2["Chunk 2"]
        ChunkN["Chunk N"]
        Process["Process Each Chunk:<br/>1. Compute logits (chunk_size × V)<br/>2. Compute loss<br/>3. Compute gradients<br/>4. Accumulate"]
        Accum["Gradient Accumulator"]
        
        H2 --> Split
        Split --> Chunk1
        Split --> Chunk2
        Split --> ChunkN
        Chunk1 --> Process
        Chunk2 --> Process
        ChunkN --> Process
        Process --> Accum
    end
    
    style Logits1 fill:#fff,stroke:#333,stroke-width:2px
    style Process fill:#fff,stroke:#333,stroke-width:2px
```

### Chunk Size Calculation

The chunk size is mathematically derived to ensure memory usage remains comparable to the hidden state size. For details, see [Chunking Strategy](#6.1).

[src/liger_kernel/ops/fused_linear_cross_entropy.py:60-70]()

```python
# Key calculation from fused_linear_cross_entropy.py:68-70
inc_factor = triton.cdiv(V, H)  # (V + H - 1) // H
chunk_size = triton.next_power_of_2(triton.cdiv(BT, inc_factor))
num_chunks = triton.cdiv(BT, chunk_size)
```

**Formula Derivation**:

1. **Memory target**: Keep chunk memory ≈ hidden state memory
   - Hidden state: `BT × H`
   - Chunk logits: `chunk_size × V`
   - Target: `chunk_size × V ≈ BT × H`

2. **Solving for chunk_size**:
   - `inc_factor = V / H` (increase factor from H to V)
   - `chunk_size = BT / inc_factor = (BT × H) / V`

3. **Rounding for efficiency**: Use power-of-2 sizes for Triton optimization.

**Sources**: [src/liger_kernel/ops/fused_linear_cross_entropy.py:60-70]()

---

## Triton Kernel Memory Optimizations

### Online Softmax Algorithm

The cross entropy kernel uses an online softmax algorithm to avoid storing intermediate exponentials, processing the vocabulary dimension in blocks. For details, see [Triton Kernel Design](#6.2).

[src/liger_kernel/ops/cross_entropy.py:135-144]()

```mermaid
graph LR
    subgraph "Traditional Softmax (3 passes)"
        T1["Pass 1: Find max"]
        T2["Pass 2: Compute exp, sum"]
        T3["Pass 3: Normalize"]
        T1 --> T2
        T2 --> T3
    end
    
    subgraph "Online Softmax (2 passes)"
        O1["Pass 1: Find max + sum<br/>m = max(x)<br/>d = sum(exp(x - m))"]
        O2["Pass 2: Compute gradients<br/>grad = exp(x - m) / d"]
        O1 --> O2
    end
    
    subgraph "Block Processing"
        B1["Block 0<br/>BLOCK_SIZE tokens"]
        B2["Block 1<br/>BLOCK_SIZE tokens"]
        BN["Block N<br/>BLOCK_SIZE tokens"]
        Update["Running max (m)<br/>Running sum (d)"]
        B1 --> Update
        B2 --> Update
        BN --> Update
    end
```

**Memory benefit**: No intermediate storage of `exp(logits)` required.

**Sources**: [src/liger_kernel/ops/cross_entropy.py:135-144]()

### In-Place Gradient Computation

A critical memory optimization is computing gradients directly into the logit tensor, eliminating the need for separate gradient storage. This is implemented in `liger_cross_entropy_kernel` [src/liger_kernel/ops/cross_entropy.py:31-60]().

[src/liger_kernel/ops/cross_entropy.py:218-232]()

```python
# From cross_entropy.py - gradients written in-place
# X_ptr initially contains logits, afterwards contains gradients
for i in range(0, n_cols, BLOCK_SIZE):
    X_block = tl.load(X_ptr + X_offsets, ...)  # Load logits
    # ... computation ...
    tl.store(X_ptr + X_offsets, X_block, ...)   # Store gradient
```

**Memory savings**: No separate `grad_logits` tensor required.

**Sources**: [src/liger_kernel/ops/cross_entropy.py:218-232]()

---

## Precision Management for Memory and Accuracy

### Multi-Precision Strategy

Liger-Kernel uses a multi-precision approach that balances memory efficiency with numerical accuracy. For details, see [Data Type Handling and Precision](#6.3).

```mermaid
graph TD
    subgraph "Forward Pass"
        Input["Input Tensor<br/>(bfloat16/float16)"]
        Matmul["Linear Layer<br/>(original dtype)"]
        Logits["Logits<br/>(original dtype)"]
        Cast1["Cast to float32"]
        Softmax["Softmax/Loss<br/>(float32)"]
        Loss["Loss Value<br/>(float32)"]
        
        Input --> Matmul
        Matmul --> Logits
        Logits --> Cast1
        Cast1 --> Softmax
        Softmax --> Loss
    end
    
    subgraph "Gradient Accumulation"
        GradInit["Initialize Accumulators"]
        CheckDtype{"accum_dtype<br/>specified?"}
        FP32Acc["grad_weight = zeros(V, H, float32)<br/>grad_bias = zeros(V, float32)"]
        OrigAcc["grad_weight = zeros(V, H, orig_dtype)<br/>grad_bias = zeros(V, orig_dtype)"]
        Accumulate["Accumulate across chunks<br/>(higher precision)"]
        CastBack["Cast back to original dtype"]
        
        GradInit --> CheckDtype
        CheckDtype -->|Yes| FP32Acc
        CheckDtype -->|No| OrigAcc
        FP32Acc --> Accumulate
        OrigAcc --> Accumulate
        Accumulate --> CastBack
    end
```

### Precision Configuration

[src/liger_kernel/ops/fused_linear_cross_entropy.py:75-84]()

```python
# Gradient accumulator dtype management
if input_requires_grad:
    if accum_dtype is None:
        grad_weight = torch.zeros_like(weight, device=device) if weight_needs_grad else None
        grad_bias = torch.zeros_like(bias, device=device) if bias is not None else None
    else:
        grad_weight = torch.zeros_like(weight, dtype=accum_dtype, device=device) if weight_needs_grad else None
        grad_bias = torch.zeros_like(bias, dtype=accum_dtype, device=device) if bias is not None else None
```

**Key insight**: Using `accum_dtype=torch.float32` prevents gradient drift across many accumulation steps.

**Sources**: [src/liger_kernel/ops/fused_linear_cross_entropy.py:75-84](), [src/liger_kernel/ops/cross_entropy.py:157-160]()

---

## Hardware-Specific Tiling

### Blackwell Column-Tiling

For wide rows on Blackwell (B200) architectures, Liger Kernel employs a 2D grid tiling strategy to maintain high SM occupancy and prevent register starvation.

[src/liger_kernel/ops/swiglu.py:10-24]()

```python
# Blackwell tiling parameters in swiglu.py
_SWIGLU_TILE = 1024
_SWIGLU_TILE_MIN_BLOCK = 16384

def _should_tile(n_cols):
    return infer_device_arch().startswith("blackwell") and triton.next_power_of_2(n_cols) >= _SWIGLU_TILE_MIN_BLOCK
```

**Sources**: [src/liger_kernel/ops/swiglu.py:10-24](), [src/liger_kernel/ops/swiglu.py:99-116]()

---

## Implementation Mapping

### Key Classes and Functions

```mermaid
graph TB
    subgraph "Natural Language Space"
        FLCE["Fused Linear Cross Entropy"]
        RMS["RMS Normalization"]
        SWI["SwiGLU Activation"]
    end

    subgraph "Code Entity Space"
        FLCE_Class["LigerFusedLinearCrossEntropyLoss<br/>(fused_linear_cross_entropy.py:9)"]
        FLCE_Func["LigerFusedLinearCrossEntropyFunction<br/>(fused_linear_cross_entropy.py:255)"]
        RMS_Class["LigerRMSNorm<br/>(rms_norm.py:7)"]
        SWI_Func["LigerGELUMulFunction<br/>(geglu.py:133)"]
        
        FLCE --- FLCE_Class
        FLCE --- FLCE_Func
        RMS --- RMS_Class
        SWI --- SWI_Func
    end
```

### Memory Optimization Locations

| Optimization | Primary Location | Key Lines |
|--------------|------------------|-----------|
| Chunk size calculation | `src/liger_kernel/ops/fused_linear_cross_entropy.py` | [68-70]() |
| Online softmax | `src/liger_kernel/ops/cross_entropy.py` | [135-144]() |
| In-place gradients | `src/liger_kernel/ops/cross_entropy.py` | [218-232]() |
| Precision management | `src/liger_kernel/ops/fused_linear_cross_entropy.py` | [75-84]() |
| Blackwell Tiling | `src/liger_kernel/ops/swiglu.py` | [158-173]() |
| GEMMA Casting | `src/liger_kernel/ops/rms_norm.py` | [100-105]() |

**Sources**: [src/liger_kernel/ops/fused_linear_cross_entropy.py:1-346](), [src/liger_kernel/ops/cross_entropy.py:1-464](), [src/liger_kernel/ops/rms_norm.py:57-141](), [src/liger_kernel/ops/swiglu.py:1-188]()

---

