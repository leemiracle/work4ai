<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/InternAgent · extra page Attention Masking · fetched 2026-11-19 -->

# Attention Masking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/AutoTSF/utils/masking.py](tasks/AutoTSF/utils/masking.py)

</details>



## Purpose and Scope

This document describes the attention masking utilities provided in [tasks/AutoTSF/utils/masking.py](). These classes implement two types of attention masks used in transformer-based sequence models:

- **TriangularCausalMask**: A standard causal mask that prevents attention to future positions
- **ProbMask**: A probabilistic sparse attention mask based on top-k score selection

While the primary AutoTSF implementation uses a Decomposition-Linear architecture (see [Model Architecture](#5.2)), these masking utilities are available for transformer-based extensions or alternative model architectures. For information about the core Linear forecasting model, see [Linear Forecasting Layers](#5.2.2). For general utilities used in training, see [Training Utilities](#5.5).

**Sources:** [tasks/AutoTSF/utils/masking.py:1-27]()

---

## Attention Masking Fundamentals

### What Are Attention Masks?

Attention masks are binary tensors that control which positions in a sequence can attend to which other positions in attention mechanisms. They are applied during the scaled dot-product attention computation:

```
Attention(Q, K, V, mask) = softmax((Q·K^T / √d_k) + mask) · V
```

where masked positions receive large negative values (e.g., `-inf`) before the softmax, effectively zeroing their attention weights.

### Masking Types

| Mask Type | Purpose | Typical Use Case |
|-----------|---------|------------------|
| **Causal (Autoregressive)** | Prevents attending to future positions | Decoder-only models, autoregressive generation |
| **Probabilistic (Sparse)** | Selects top-k positions based on scores | Efficient attention in long sequences |

**Sources:** [tasks/AutoTSF/utils/masking.py:1-27]()

---

## TriangularCausalMask Class

### Overview

The `TriangularCausalMask` class implements a standard causal attention mask using an upper triangular matrix structure. Position `i` can only attend to positions `0` through `i` (inclusive), ensuring no information leakage from future timesteps.

### Class Structure

```mermaid
classDiagram
    class TriangularCausalMask {
        -_mask: torch.Tensor
        +__init__(B: int, L: int, device: str)
        +mask: torch.Tensor
    }
    
    note for TriangularCausalMask "Creates causal mask of shape [B, 1, L, L]\nTrue values indicate positions to mask out"
```

**Diagram: TriangularCausalMask Class Structure**

**Sources:** [tasks/AutoTSF/utils/masking.py:4-12]()

### Initialization Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `B` | `int` | Batch size |
| `L` | `int` | Sequence length |
| `device` | `str` | Device placement (`"cpu"` or `"cuda"`) |

**Sources:** [tasks/AutoTSF/utils/masking.py:5]()

### Mask Construction Process

```mermaid
graph LR
    Init["__init__(B, L, device)"] --> CreateShape["Create mask_shape\n[B, 1, L, L]"]
    CreateShape --> Triu["torch.triu(..., diagonal=1)"]
    Triu --> ToDtype["Convert to torch.bool"]
    ToDtype --> ToDevice["Move to device"]
    ToDevice --> Store["Store in self._mask"]
    
    Store --> Property["Access via\nmask property"]
```

**Diagram: TriangularCausalMask Construction Pipeline**

**Sources:** [tasks/AutoTSF/utils/masking.py:6-8]()

### Implementation Details

The mask is constructed using `torch.triu` (upper triangular) with `diagonal=1`:

1. **Shape Creation**: `[B, 1, L, L]` where the middle dimension is 1 for broadcasting across attention heads
2. **Upper Triangular**: `torch.triu(..., diagonal=1)` creates True values above the main diagonal
3. **No-Grad Context**: Mask creation happens in `torch.no_grad()` to prevent gradient computation
4. **Boolean Dtype**: Uses `torch.bool` for memory efficiency

**Example Mask Structure** (L=4):

```
Position:  0  1  2  3
    0   [  F  T  T  T  ]  <- Can only attend to position 0
    1   [  F  F  T  T  ]  <- Can attend to positions 0-1
    2   [  F  F  F  T  ]  <- Can attend to positions 0-2
    3   [  F  F  F  F  ]  <- Can attend to positions 0-3

F = False (allow attention)
T = True (mask out)
```

**Sources:** [tasks/AutoTSF/utils/masking.py:6-12]()

### Property Access

The mask is accessed via a read-only property:

```python
@property
def mask(self):
    return self._mask
```

This encapsulation prevents external modification of the mask tensor.

**Sources:** [tasks/AutoTSF/utils/masking.py:10-12]()

---

## ProbMask Class

### Overview

The `ProbMask` class implements a probabilistic sparse attention mask that selects specific positions based on attention scores and indices. This is commonly used in ProbSparse attention mechanisms (e.g., Informer architecture) to reduce computational complexity from O(L²) to O(L log L).

### Class Structure

```mermaid
classDiagram
    class ProbMask {
        -_mask: torch.Tensor
        +__init__(B: int, H: int, L: int, index: torch.Tensor, scores: torch.Tensor, device: str)
        +mask: torch.Tensor
    }
    
    note for ProbMask "Creates sparse attention mask\nbased on top-k scoring\nShape matches scores tensor"
```

**Diagram: ProbMask Class Structure**

**Sources:** [tasks/AutoTSF/utils/masking.py:15-26]()

### Initialization Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `B` | `int` | Batch size |
| `H` | `int` | Number of attention heads |
| `L` | `int` | Query sequence length |
| `index` | `torch.Tensor` | Selected indices for sparse attention (shape: `[B, H, top_k]`) |
| `scores` | `torch.Tensor` | Attention scores tensor defining output shape |
| `device` | `str` | Device placement |

**Sources:** [tasks/AutoTSF/utils/masking.py:16]()

### Mask Construction Process

```mermaid
graph TB
    Start["__init__(B, H, L, index, scores, device)"] --> BaseMatrix["Create base triangular matrix\n_mask = torch.ones(L, scores.shape[-1])\n.triu(1)"]
    
    BaseMatrix --> Expand["Expand to\n[B, H, L, scores.shape[-1]]"]
    
    Expand --> Index["Select rows using index\nindicator = _mask_ex[B_idx, H_idx, index, :]"]
    
    Index --> Reshape["Reshape to scores.shape\nview(scores.shape)"]
    
    Reshape --> Store["Store in self._mask"]
    
    Store --> Access["Access via mask property"]
```

**Diagram: ProbMask Construction Pipeline**

**Sources:** [tasks/AutoTSF/utils/masking.py:17-22]()

### Implementation Details

#### Step-by-Step Construction

1. **Base Triangular Matrix** ([line 17]()):
   ```python
   _mask = torch.ones(L, scores.shape[-1], dtype=torch.bool).to(device).triu(1)
   ```
   Creates an `L × K` matrix with upper triangular structure, where `K = scores.shape[-1]`

2. **Expansion** ([line 18]()):
   ```python
   _mask_ex = _mask[None, None, :].expand(B, H, L, scores.shape[-1])
   ```
   Broadcasts to `[B, H, L, K]` for batch and multi-head dimensions

3. **Index-Based Selection** ([lines 19-21]()):
   ```python
   indicator = _mask_ex[torch.arange(B)[:, None, None],
                        torch.arange(H)[None, :, None],
                        index, :]
   ```
   Uses advanced indexing to select specific rows from the expanded mask based on the `index` tensor

4. **Reshaping** ([line 22]()):
   ```python
   self._mask = indicator.view(scores.shape).to(device)
   ```
   Final mask shape matches the attention scores tensor

**Sources:** [tasks/AutoTSF/utils/masking.py:17-22]()

### Indexing Mechanics

The advanced indexing operation `_mask_ex[B_idx, H_idx, index, :]` performs:

```mermaid
graph LR
    subgraph "Input Tensors"
        B_range["torch.arange(B)\n[:, None, None]\nshape: [B, 1, 1]"]
        H_range["torch.arange(H)\n[None, :, None]\nshape: [1, H, 1]"]
        Index["index tensor\nshape: [B, H, U]"]
    end
    
    subgraph "Indexing Operation"
        B_range --> Select["Select batch positions"]
        H_range --> Select
        Index --> Select["Select rows\nat positions in index"]
    end
    
    subgraph "Output"
        Select --> Result["indicator\nshape: [B, H, U, K]"]
    end
```

**Diagram: ProbMask Advanced Indexing Operation**

Where `U` is the number of selected indices (typically `top_k` in sparse attention).

**Sources:** [tasks/AutoTSF/utils/masking.py:19-21]()

---

## Usage Patterns

### Creating a TriangularCausalMask

```python
# Example instantiation
batch_size = 32
seq_len = 96
device = "cuda"

causal_mask = TriangularCausalMask(B=batch_size, L=seq_len, device=device)
mask_tensor = causal_mask.mask  # Shape: [32, 1, 96, 96]

# Apply to attention scores before softmax
# attention_scores shape: [B, H, L, L]
# attention_scores.masked_fill_(causal_mask.mask, -1e9)
```

**Sources:** [tasks/AutoTSF/utils/masking.py:4-12]()

### Creating a ProbMask

```python
# Example instantiation for sparse attention
batch_size = 32
num_heads = 8
query_len = 96
top_k = 25  # Number of selected keys

# Assume we have computed attention scores and selected top-k indices
indices = torch.topk(scores, k=top_k, dim=-1).indices  # [B, H, top_k]
score_tensor = torch.randn(batch_size, num_heads, query_len, top_k)

prob_mask = ProbMask(
    B=batch_size,
    H=num_heads, 
    L=query_len,
    index=indices,
    scores=score_tensor,
    device="cuda"
)
mask_tensor = prob_mask.mask  # Shape matches score_tensor
```

**Sources:** [tasks/AutoTSF/utils/masking.py:15-26]()

---

## Comparison Table

| Feature | TriangularCausalMask | ProbMask |
|---------|---------------------|----------|
| **Primary Use** | Autoregressive attention | Sparse attention mechanisms |
| **Mask Shape** | `[B, 1, L, L]` | Matches `scores.shape` |
| **Construction Complexity** | O(L²) | O(BHL) + indexing overhead |
| **Memory Requirement** | `B × L × L` bools | Variable, depends on sparsity |
| **Causal Property** | Yes (upper triangular) | Yes (inherits from base triangular) |
| **Configurable Sparsity** | No (full lower triangle) | Yes (via `index` selection) |
| **Typical Application** | Decoder self-attention | Informer-style ProbSparse attention |

**Sources:** [tasks/AutoTSF/utils/masking.py:1-27]()

---

## Technical Considerations

### Memory Efficiency

Both mask classes use `torch.bool` dtype, which requires 1 byte per element:

- **TriangularCausalMask**: `B × L × L` bytes
- **ProbMask**: Varies based on `scores.shape`

For long sequences (L > 1000), memory can be significant:
- L=2048, B=32: ~128 MB per causal mask

**Sources:** [tasks/AutoTSF/utils/masking.py:8,17]()

### Device Placement

Both classes support explicit device specification:

```python
# CPU usage
mask_cpu = TriangularCausalMask(B=16, L=512, device="cpu")

# GPU usage
mask_gpu = TriangularCausalMask(B=16, L=512, device="cuda")
mask_gpu_0 = TriangularCausalMask(B=16, L=512, device="cuda:0")
```

The `.to(device)` calls ensure all tensors are properly placed.

**Sources:** [tasks/AutoTSF/utils/masking.py:8,17,21,22]()

### No-Grad Context

`TriangularCausalMask` constructs the mask within `torch.no_grad()`:

```python
with torch.no_grad():
    self._mask = torch.triu(...)
```

This prevents gradient tracking for the mask tensor, as masks are not trainable parameters. `ProbMask` does not use this context, as it typically operates on already-computed indices.

**Sources:** [tasks/AutoTSF/utils/masking.py:7-8]()

---

## Code Reference Summary

### File Structure

```mermaid
graph TB
    File["tasks/AutoTSF/utils/masking.py"]
    
    File --> Class1["TriangularCausalMask\n(lines 4-12)"]
    File --> Class2["ProbMask\n(lines 15-26)"]
    
    Class1 --> Init1["__init__(B, L, device)"]
    Class1 --> Prop1["mask property"]
    
    Class2 --> Init2["__init__(B, H, L, index, scores, device)"]
    Class2 --> Prop2["mask property"]
    
    Init1 --> Impl1["torch.triu mask creation"]
    Init2 --> Impl2["Advanced indexing + reshaping"]
```

**Diagram: masking.py Module Structure**

**Sources:** [tasks/AutoTSF/utils/masking.py:1-27]()

### Key Methods and Properties

| Class | Method/Property | Lines | Description |
|-------|----------------|-------|-------------|
| `TriangularCausalMask` | `__init__` | 5-8 | Constructs upper triangular causal mask |
| `TriangularCausalMask` | `mask` | 10-12 | Property returning `_mask` tensor |
| `ProbMask` | `__init__` | 16-22 | Constructs probabilistic sparse mask from indices |
| `ProbMask` | `mask` | 24-26 | Property returning `_mask` tensor |

**Sources:** [tasks/AutoTSF/utils/masking.py:1-27]()

---

