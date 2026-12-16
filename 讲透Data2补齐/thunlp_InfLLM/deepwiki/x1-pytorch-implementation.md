<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/InfLLM · extra page PyTorch Implementation · fetched 2026-11-22 -->

# PyTorch Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inf_llm/attention/dot_production_attention/torch_impl.py](inf_llm/attention/dot_production_attention/torch_impl.py)

</details>



This document covers the PyTorch-based implementation of multi-stage dot product attention in InfLLM. This implementation serves as the standard fallback backend for attention computation when Triton kernels are not available or preferred. For the high-performance Triton GPU kernel implementation, see [3.3.1](#3.3.1).

The PyTorch implementation provides the same multi-stage attention functionality as the Triton version but uses standard PyTorch operations for broader compatibility across different hardware configurations.

## TorchMultiStageDotProductionAttention Class

The core PyTorch implementation is contained in the `TorchMultiStageDotProductionAttention` class, which inherits from `MultiStageDotProductionAttention` and implements the multi-stage attention pattern using PyTorch tensors and operations.

```mermaid
graph TD
    Base["MultiStageDotProductionAttention<br/>(base.py)"]
    Torch["TorchMultiStageDotProductionAttention<br/>(torch_impl.py)"]
    
    Base --> Torch
    
    subgraph "Instance Variables"
        logits_list["logits_list[]<br/>Accumulated logits"]
        v_list["v_list[]<br/>Value tensors"]
        mask_list["mask_list[]<br/>Attention masks"]
        get_score_list["get_score_list[]<br/>Score tracking flags"]
        kv_len_list["kv_len_list[]<br/>Key-value lengths"]
    end
    
    Torch --> logits_list
    Torch --> v_list
    Torch --> mask_list
    Torch --> get_score_list
    Torch --> kv_len_list
```

**Sources:** [inf_llm/attention/dot_production_attention/torch_impl.py:6-14]()

## Multi-Stage Processing Workflow

The PyTorch implementation follows a two-phase approach: accumulation during `append()` calls and final computation during `finalize()`.

### Stage Accumulation Process

```mermaid
graph TB
    subgraph "append() Method Flow"
        Input["q, k, v tensors<br/>sliding_window params"]
        GQA["Group Query Attention<br/>Head Expansion"]
        Mask["Sliding Window<br/>Mask Generation"]
        Logits["Attention Logits<br/>q @ k.T / √d"]
        Store["Store in Lists<br/>logits_list, v_list, etc."]
    end
    
    Input --> GQA
    GQA --> Mask
    Mask --> Logits
    Logits --> Store
    
    subgraph "Mask Types"
        Standard["Standard: ones mask"]
        Window["Sliding Window: dist < window_size"]
        Complement["Complement: dist >= window_size"]
    end
    
    Mask --> Standard
    Mask --> Window
    Mask --> Complement
```

**Sources:** [inf_llm/attention/dot_production_attention/torch_impl.py:39-97]()

### Final Computation Process

```mermaid
graph TB
    subgraph "finalize() Method Flow"
        Concat["Concatenate Logits<br/>torch.cat(logits_list, dim=-1)"]
        Softmax["Global Softmax<br/>torch.softmax(logits, dim=-1)"]
        Split["Split Probabilities<br/>by kv_len_list"]
        MaskApply["Apply Masks<br/>torch.masked_fill"]
        MatMul["Weighted Sum<br/>p @ v for each stage"]
        Accumulate["Accumulate Results<br/>self.ret.add_()"]
    end
    
    Concat --> Softmax
    Softmax --> Split
    Split --> MaskApply
    MaskApply --> MatMul
    MatMul --> Accumulate
    
    subgraph "Score Tracking"
        ScoreCheck["get_score flag check"]
        ScoreSum["tmp.sum(dim=-2)"]
        ScoreStore["score_list.append()"]
    end
    
    MaskApply --> ScoreCheck
    ScoreCheck --> ScoreSum
    ScoreSum --> ScoreStore
```

**Sources:** [inf_llm/attention/dot_production_attention/torch_impl.py:15-37]()

## Grouped Query Attention Support

The implementation supports Grouped Query Attention (GQA) where the number of key-value heads differs from the number of query heads. This is handled by expanding the key and value tensors to match the query head dimension.

| Feature | Implementation | Code Location |
|---------|---------------|---------------|
| Head Count Check | `num_heads != num_heads_kv` | [torch_impl.py:52]() |
| Group Calculation | `num_group = num_heads // num_heads_kv` | [torch_impl.py:54]() |
| Tensor Expansion | `k[:, :, None, :, :].expand()` | [torch_impl.py:55-56]() |
| Reshaping | `k.reshape(shape[0], num_heads, ...)` | [torch_impl.py:56]() |

**Sources:** [inf_llm/attention/dot_production_attention/torch_impl.py:50-58]()

## Sliding Window Attention Mechanisms

The PyTorch implementation supports multiple sliding window attention patterns through configurable masking:

```mermaid
graph LR
    subgraph "Window Types"
        NoWindow["sliding_window=None<br/>Full Attention"]
        IntWindow["sliding_window=int<br/>Fixed Window Size"]
        TupleWindow["sliding_window=(offset, size)<br/>Custom Window"]
    end
    
    subgraph "Distance Calculation"
        QPos["Query Positions<br/>arange(len_q)"]
        KPos["Key Positions<br/>arange(len_k)"]
        Dist["Distance Matrix<br/>q_idx - k_idx + offset"]
    end
    
    subgraph "Mask Generation"
        Standard["Standard Window<br/>(dist < size) & (dist >= 0)"]
        Complement["Complement Window<br/>dist >= size"]
    end
    
    NoWindow --> QPos
    IntWindow --> QPos
    TupleWindow --> QPos
    
    QPos --> Dist
    KPos --> Dist
    
    Dist --> Standard
    Dist --> Complement
```

**Sources:** [inf_llm/attention/dot_production_attention/torch_impl.py:60-79]()

## Integration with InfLLM Attention System

The `TorchMultiStageDotProductionAttention` class integrates with the broader InfLLM attention mechanisms by providing the computational backend for multi-stage attention operations:

```mermaid
graph TB
    subgraph "Attention Layer Selection"
        AttentionType["inf_llm_forward<br/>attention_type parameter"]
        Backend["Backend Selection<br/>torch vs triton"]
    end
    
    subgraph "PyTorch Implementation"
        TorchClass["TorchMultiStageDotProductionAttention"]
        Methods["append() → finalize()"]
    end
    
    subgraph "Usage Patterns"
        LocalAttn["Local Attention<br/>Recent tokens"]
        InitAttn["Initial Attention<br/>First tokens"]
        GlobalAttn["Global Attention<br/>Memory units"]
    end
    
    AttentionType --> Backend
    Backend --> TorchClass
    TorchClass --> Methods
    
    Methods --> LocalAttn
    Methods --> InitAttn
    Methods --> GlobalAttn
```

**Sources:** [inf_llm/attention/dot_production_attention/torch_impl.py:6]()

## Performance Characteristics

The PyTorch implementation provides several advantages for compatibility and debugging:

| Aspect | PyTorch Implementation | Notes |
|--------|----------------------|-------|
| **Hardware Support** | All PyTorch-compatible devices | CPU, GPU, TPU support |
| **Memory Management** | Standard PyTorch operations | Automatic gradient tracking |
| **Debugging** | Full PyTorch debugging tools | Tensor inspection, profiling |
| **Precision** | Standard PyTorch dtypes | fp16, fp32, bf16 support |
| **Overhead** | Higher than Triton | Multiple tensor operations |

The implementation trades some performance for compatibility, making it suitable for development, debugging, and deployment scenarios where Triton kernels are not available.

**Sources:** [inf_llm/attention/dot_production_attention/torch_impl.py:1-97]()

---

