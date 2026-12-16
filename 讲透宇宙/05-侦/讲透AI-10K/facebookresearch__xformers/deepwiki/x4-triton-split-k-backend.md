<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/xformers · extra page Triton Split-K Backend · fetched 2026-11-19 -->

# Triton Split-K Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xformers/ops/fmha/_triton/__init__.py](xformers/ops/fmha/_triton/__init__.py)
- [xformers/ops/fmha/_triton/splitk_kernels.py](xformers/ops/fmha/_triton/splitk_kernels.py)
- [xformers/ops/fmha/triton_splitk.py](xformers/ops/fmha/triton_splitk.py)

</details>



The Triton Split-K backend (`triton_splitk.FwOp`) is a memory-efficient attention operator that uses split-K parallelization to process very long sequences. It is particularly effective for decoding workloads with long KV sequences and supports fused FP8/INT4 quantization for reduced memory bandwidth. For information about how this operator fits into the dispatch system, see page 2.2. For other attention backends, see page 2.1.

## Operator Overview

The `triton_splitk.FwOp` class implements memory-efficient attention using Triton kernels with split-K parallelization. It is registered as an attention operator and selected automatically by the dispatch system for appropriate workloads.

### Operator Registration and Dispatch

Operator registration and dispatch flow:

```mermaid
graph TB
    subgraph "Dispatch System"
        DispatchFw["_dispatch_fw"]
        PriorityList["_dispatch_fw_priority_list"]
        TritonOp["triton_splitk.FwOp"]
    end
    
    subgraph "Operator Class"
        FwOp["triton_splitk.FwOp"]
        Supports["supports(Inputs)"]
        Apply["apply(Inputs)"]
    end
    
    subgraph "Operator Metadata"
        Name["NAME = 'triton_splitKF'"]
        Devices["SUPPORTED_DEVICES = {'cuda'}"]
        Dtypes["SUPPORTED_DTYPES = {fp16, bf16}"]
        MaxK["SUPPORTED_MAX_K = 512"]
    end
    
    DispatchFw --> PriorityList
    PriorityList --> TritonOp
    TritonOp --> FwOp
    
    FwOp --> Supports
    Supports --> Apply
    
    FwOp --> Name
    FwOp --> Devices
    FwOp --> Dtypes
    FwOp --> MaxK
```

The operator is automatically selected by `_dispatch_fw` when specific criteria are met, such as MQA/GQA workloads with low query counts and high parallelism requirements. The registration of custom ops and autograd integration for merging attentions is handled in the main entry point.

**Sources:** [xformers/ops/fmha/triton_splitk.py:36-66]()

### Supported Features

Feature support matrix:

| Feature | Supported | Notes |
|---------|-----------|-------|
| FP16/BF16 | ✓ | Primary dtypes |
| FP8 quantization | ✓ | Row-wise K/V quantization via `InputsFp8` |
| INT4 quantization | ✓ | Group-wise (1,2,4,8 groups) |
| Paged attention | ✓ | Virtual memory support via `_is_supported_paged_bias` |
| Causal masking | ✓ | Via `_is_supported_causal_bias` |
| Local attention | ✓ | Via `_is_supported_local_bias` |
| Block diagonal | ✓ | Variable sequence lengths |
| Dropout | ✗ | Not supported |
| LSE Amalgamation | ✓ | Via `merge_attentions` |

**Sources:** [xformers/ops/fmha/triton_splitk.py:8-34](), [xformers/ops/fmha/triton_splitk.py:28-28]()

## Split-K Optimization Strategy

The split-K approach divides the key/value sequence dimension into independent chunks that are processed in parallel, then combines the results using numerically stable log-sum-exp (LSE) reduction.

### Split-K Computation Flow

High-level split-K computation:

```mermaid
graph TB
    subgraph "Input"
        Q["Query (B,Mq,H,K)"]
        K["Key (B,Mkv,H,K)"]
        V["Value (B,Mkv,H,Kv)"]
    end
    
    subgraph "Split Stage"
        Split["Split Mkv into k chunks"]
        Chunk0["Chunk 0: [0, Mkv/k)"]
        Chunk1["Chunk 1: [Mkv/k, 2*Mkv/k)"]
        ChunkK["Chunk k-1: [(k-1)*Mkv/k, Mkv)"]
    end
    
    subgraph "Parallel Computation"
        Attn0["Attention on Chunk 0"]
        Attn1["Attention on Chunk 1"]
        AttnK["Attention on Chunk k-1"]
        LSE0["LSE0"]
        LSE1["LSE1"]
        LSEK["LSEk-1"]
    end
    
    subgraph "Reduction"
        Reduce["merge_attentions / _splitK_reduce"]
        Out["Final Output"]
        LSEOut["Final LSE"]
    end
    
    Q --> Split
    K --> Split
    V --> Split
    
    Split --> Chunk0
    Split --> Chunk1
    Split --> ChunkK
    
    Chunk0 --> Attn0
    Chunk1 --> Attn1
    ChunkK --> AttnK
    
    Attn0 --> LSE0
    Attn1 --> LSE1
    AttnK --> LSEK
    
    Attn0 --> Reduce
    Attn1 --> Reduce
    AttnK --> Reduce
    LSE0 --> Reduce
    LSE1 --> Reduce
    LSEK --> Reduce
    
    Reduce --> Out
    Reduce --> LSEOut
```

**Sources:** [xformers/ops/fmha/triton_splitk.py:29-33]()

### LSE Amalgamation

The reduction stage combines partial attention outputs using the log-sum-exp trick for numerical stability. This is implemented via several custom operators:
- `merge_attentions`: Merges attention outputs and LSE values.
- `merge_attentions_varargs`: Handles variable number of attention outputs.
- `_merge_attentions_backward`: Provides autograd support for the reduction step.

The backend registers these as custom PyTorch operations to support both eager execution and TorchScript/AOTInductor workflows.

**Sources:** [xformers/ops/fmha/triton_splitk.py:42-65]()

## FP8 Quantization Support

The operator supports fused row-wise FP8 dequantization for K/V tensors, reducing memory bandwidth and enabling longer context lengths.

### FP8 Input Format

FP8 quantization uses the `InputsFp8` dataclass. The backend handles the logic for checking SM80+ compatibility and appropriate strides for quantized inputs.

```mermaid
graph LR
    subgraph "Standard Inputs"
        Query["query: Tensor (fp16/bf16)"]
        Key["key: Tensor (int32, fp8 data)"]
        Value["value: Tensor (int32, fp8 data)"]
    end
    
    subgraph "FP8 Logic"
        InputsFp8["InputsFp8 Class"]
        CUDA_SM80["_is_cuda_at_least_sm80"]
        Strides["_strides function"]
    end
    
    Query --> InputsFp8
    Key --> InputsFp8
    Value --> InputsFp8
    InputsFp8 --> CUDA_SM80
    InputsFp8 --> Strides
```

**Sources:** [xformers/ops/fmha/triton_splitk.py:9-10](), [xformers/ops/fmha/triton_splitk.py:17-17](), [xformers/ops/fmha/triton_splitk.py:28-28]()

## Kernel Implementation and Autotuning

The backend relies on specialized Triton kernels defined in `_triton.splitk_kernels`. These kernels are optimized for different head dimensions (S1 to S128) and use an autotuning mechanism to select the best execution parameters for the hardware.

### Kernel Selection Map

The `FwOp_Map` provides a lookup for different head dimension specializations:

| Head Dim Range | Operator Class |
|----------------|----------------|
| S1 | `FwOp_S1` |
| S2 | `FwOp_S2` |
| S4 | `FwOp_S4` |
| S8 | `FwOp_S8` |
| S16 | `FwOp_S16` |
| S32 | `FwOp_S32` |
| S64 | `FwOp_S64` |
| S128 | `FwOp_S128` |

**Sources:** [xformers/ops/fmha/triton_splitk.py:18-27]()

### Autotuning Mechanism

The backend uses a persistent cache for autotuning results, allowing it to bypass the expensive tuning phase in subsequent runs.

```python
# Accessing the autotuner cache
from ._triton.splitk_kernels import (
    AUTOTUNER_KEY,
    get_autotuner_cache,
    set_autotuner_cache,
)
```

The `AUTOTUNER_KEY` is used to index into the configuration cache based on the specific hardware and input shapes.

**Sources:** [xformers/ops/fmha/_triton/splitk_kernels.py:10-13](), [xformers/ops/fmha/triton_splitk.py:38-40]()

---

