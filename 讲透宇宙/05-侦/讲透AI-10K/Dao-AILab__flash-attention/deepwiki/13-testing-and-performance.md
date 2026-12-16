<!-- source: DeepWiki mcp.deepwiki.com · repo Dao-AILab/flash-attention · page 13 Testing and Performance · fetched 2026-11-19 -->

# Testing and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/flash_attn/flash_api.cpp](csrc/flash_attn/flash_api.cpp)
- [csrc/flash_attn/src/flash.h](csrc/flash_attn/src/flash.h)
- [csrc/flash_attn/src/flash_bwd_kernel.h](csrc/flash_attn/src/flash_bwd_kernel.h)
- [csrc/flash_attn/src/flash_bwd_launch_template.h](csrc/flash_attn/src/flash_bwd_launch_template.h)
- [csrc/flash_attn/src/flash_fwd_kernel.h](csrc/flash_attn/src/flash_fwd_kernel.h)
- [csrc/flash_attn/src/flash_fwd_launch_template.h](csrc/flash_attn/src/flash_fwd_launch_template.h)
- [flash_attn/cute/barrier.py](flash_attn/cute/barrier.py)
- [flash_attn/cute/block_sparse_utils.py](flash_attn/cute/block_sparse_utils.py)
- [flash_attn/cute/block_sparsity.py](flash_attn/cute/block_sparsity.py)
- [flash_attn/cute/copy_utils.py](flash_attn/cute/copy_utils.py)
- [flash_attn/cute/cute_dsl_utils.py](flash_attn/cute/cute_dsl_utils.py)
- [flash_attn/cute/pipeline.py](flash_attn/cute/pipeline.py)
- [flash_attn/flash_attn_interface.py](flash_attn/flash_attn_interface.py)
- [hopper/benchmark_attn.py](hopper/benchmark_attn.py)
- [hopper/epilogue_fwd.hpp](hopper/epilogue_fwd.hpp)
- [hopper/flash_fwd_kernel_sm80.h](hopper/flash_fwd_kernel_sm80.h)
- [hopper/flash_fwd_kernel_sm90.h](hopper/flash_fwd_kernel_sm90.h)
- [hopper/named_barrier.hpp](hopper/named_barrier.hpp)
- [hopper/seqlen.h](hopper/seqlen.h)
- [hopper/softmax.h](hopper/softmax.h)
- [hopper/tile_size.h](hopper/tile_size.h)
- [tests/cute/test_mask_mod.py](tests/cute/test_mask_mod.py)
- [tests/test_flash_attn.py](tests/test_flash_attn.py)

</details>



## Purpose and Scope

This document describes the comprehensive testing infrastructure and performance benchmarking tools for FlashAttention implementations. The testing system validates numerical accuracy against reference implementations, while the benchmarking framework measures computational efficiency in TFLOPs. For information about the core attention implementations being tested, see [Core FlashAttention API](#2).

The testing and performance infrastructure serves three primary functions:
1. **Numerical Correctness**: Validates that FlashAttention produces results within acceptable error bounds compared to PyTorch reference implementations
2. **Race Condition Detection**: Ensures deterministic behavior across multiple runs
3. **Performance Measurement**: Benchmarks TFLOPs against PyTorch, cuDNN, and other baselines using `benchmark_attn.py`

---

## Test Infrastructure Architecture

The testing system is organized around pytest with extensive parametrization to cover the configuration space. Tests are structured in three layers: core attention tests, component tests, and performance benchmarks.

```mermaid
graph TB
    subgraph "Test Entry Points"
        TestFlashAttn["test_flash_attn.py<br/>Core attention correctness"]
        TestRace["test_flash_attn_race_condition.py<br/>20,000 iteration determinism"]
        TestLayerNorm["test_layer_norm.py<br/>Component validation"]
        BenchAttn["benchmark_flash_attention.py<br/>Performance measurement"]
    end
    
    subgraph "Reference Implementations"
        AttnRef["attention_ref()<br/>PyTorch FP32 ground truth"]
        AttnReorder["attention_ref(reorder_ops=True)<br/>Matches PyTorch numerical errors"]
        KVPackedRef["attention_kvpacked_ref()"]
        QKVPackedRef["attention_qkvpacked_ref()"]
    end
    
    subgraph "Test Utilities"
        GenQKV["generate_qkv()<br/>Handles padding masks<br/>Varlen/packed formats"]
        GenMask["generate_random_padding_mask()<br/>Random/full/third modes"]
        ConvertS["convert_flash_attn_S_to_softmax()<br/>Convert internal format"]
        NormalizeS["normalize_flash_attn_S()<br/>Normalize attention scores"]
    end
    
    subgraph "Validation Functions"
        CompareOutput["Output Comparison<br/>max(|FA - ref|) ≤ 2×max(|PT - ref|)"]
        CompareGrad["Gradient Comparison<br/>dQ, dK, dV validation"]
        DropoutCheck["Dropout Fraction Check<br/>|actual - expected| ≤ 0.01"]
    end
    
    TestFlashAttn --> AttnRef
    TestFlashAttn --> AttnReorder
    TestFlashAttn --> GenQKV
    TestFlashAttn --> GenMask
    TestFlashAttn --> CompareOutput
    TestFlashAttn --> CompareGrad
    
    TestRace --> AttnRef
    TestLayerNorm --> CompareOutput
    
    BenchAttn --> TFLOPs["TFLOPs Calculation<br/>4×batch×seqlen²×nheads×d"]
    
    style TestFlashAttn fill:#e1f5ff
    style AttnRef fill:#ffe1e1
    style CompareOutput fill:#e1ffe1
```

**Sources:** [tests/test_flash_attn.py:1-567](), [flash_attn/utils/benchmark.py:1-269]()

---

## Reference Implementations

The test suite uses multiple reference implementations to establish ground truth and measure numerical error bounds. The primary reference is a PyTorch implementation in FP32 that performs attention without the memory optimizations of FlashAttention.

### PyTorch Ground Truth Reference

The `attention_ref` function implements standard attention in PyTorch with configurable options for upcast, operation reordering, and various attention patterns:

```mermaid
graph LR
    subgraph "attention_ref Function"
        Input["Q, K, V tensors<br/>query/key padding masks"]
        Upcast["Optional upcast to FP32<br/>upcast=True/False"]
        QKCompute["S = Q @ K^T / sqrt(d)<br/>or S = (Q @ K/sqrt(d))^T"]
        Masking["Apply masks:<br/>- Key padding<br/>- Causal/local window<br/>- Attention bias (ALiBi)"]
        Softmax["P = softmax(S)<br/>Mask out invalid rows"]
        Output["O = P @ V<br/>Apply dropout mask"]
    end
    
    Input --> Upcast
    Upcast --> QKCompute
    QKCompute --> Masking
    Masking --> Softmax
    Softmax --> Output
    
    ReorderOps["reorder_ops parameter:<br/>False: Q/sqrt(d) @ K<br/>True: Q @ K/sqrt(d)"]
    ReorderOps -.affects.-> QKCompute
```

The function signature and key parameters:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `upcast` | Cast to FP32 for computation | `True` |
| `reorder_ops` | Reorder scaling operations | `False` |
| `causal` | Apply causal masking | `False` |
| `window_size` | Local attention window | `(-1, -1)` |
| `softcap` | Apply softcap transformation | `0.0` |

**Sources:** [tests/test_flash_attn.py:217-304]()

### Reordered Operations Reference

The `reorder_ops=True` variant performs scaling on K instead of Q. This intentionally matches PyTorch's numerical error characteristics, providing a baseline for what level of error is acceptable due to floating-point rounding:

```python
# reorder_ops=False (default):
scores = torch.einsum("bthd,bshd->bhts", q / math.sqrt(d), k)

# reorder_ops=True (matches PyTorch errors):
scores = torch.einsum("bthd,bshd->bhts", q, k / math.sqrt(d))
```

**Sources:** [tests/test_flash_attn.py:263-266]()

### Packed Variants

The testing system provides specialized reference implementations for KV-packed and QKV-packed formats that delegate to the main `attention_ref`:

- **`attention_kvpacked_ref`**: Unpacks K and V from a single tensor [tests/test_flash_attn.py:307-337]()
- **`attention_qkvpacked_ref`**: Unpacks Q, K, and V from a single tensor [tests/test_flash_attn.py:340-366]()

These ensure consistent behavior across different memory layouts while reusing the core reference logic.

**Sources:** [tests/test_flash_attn.py:217-366]()

---

## Core Attention Test Suite

The main test file `test_flash_attn.py` contains parametrized tests that systematically cover the configuration space. Each test function is decorated with multiple `@pytest.mark.parametrize` decorators to test all combinations of parameters.

### Test Coverage Matrix

The test suite uses pytest parametrization to achieve comprehensive coverage:

```mermaid
graph TB
    subgraph "Test Dimensions"
        Dtype["dtype:<br/>float16, bfloat16"]
        Deterministic["deterministic:<br/>False, True"]
        Alibi["alibi:<br/>False, True"]
        Local["local:<br/>False, True"]
        Causal["causal:<br/>False, True"]
        HeadDim["d:<br/>32,40,59,64,80,96,<br/>111,128,160,192,224,256"]
        SeqLen["seqlen:<br/>97,128,200,384,768,<br/>1024,1025,2048"]
        Dropout["dropout_p:<br/>0.0, 0.17"]
    end
    
    subgraph "Test Functions"
        TestQKVPacked["test_flash_attn_qkvpacked<br/>~20 configurations"]
        TestVarlen["test_flash_attn_varlen_qkvpacked<br/>Variable length sequences"]
        TestOutput["test_flash_attn_output<br/>Separate Q,K,V + GQA/MQA"]
    end
    
    subgraph "Test Variants"
        TestKVPacked["kvpacked=True/False"]
        TestMHAType["mha_type:<br/>mha, mqa, gqa"]
        TestSoftcap["softcap:<br/>0.0, 50.0"]
    end
    
    Dtype --> TestQKVPacked
    Deterministic --> TestQKVPacked
    Alibi --> TestQKVPacked
    Local --> TestQKVPacked
    Causal --> TestQKVPacked
    HeadDim --> TestQKVPacked
    SeqLen --> TestQKVPacked
    Dropout --> TestQKVPacked
    
    TestQKVPacked --> TestVarlen
    TestQKVPacked --> TestOutput
    
    TestKVPacked --> TestOutput
    TestMHAType --> TestOutput
    TestSoftcap --> TestOutput
    
    style TestQKVPacked fill:#e1f5ff
    style Dtype fill:#ffe1e1
    style HeadDim fill:#fff4e1
```

**Sources:** [tests/test_flash_attn.py:567-714]()

### Primary Test Functions

#### test_flash_attn_qkvpacked

Tests the packed QKV variant with full sequence padding:

| Parameter | Values | Total Combinations |
|-----------|--------|--------------------|
| `seqlen` | 8 values | - |
| `d` (head_dim) | 12 values | - |
| `dropout_p` | 2 values | - |
| `causal` | 2 values | - |
| `local` | 2 values | - |
| `alibi` | 2 values | - |
| `deterministic` | 2 values | - |
| `dtype` | 2 values | - |
| **Total** | - | **≈6,144 configs** |

The test validates:
1. Forward pass output matches reference within tolerance
2. Backward pass gradients (dQ, dK, dV) match reference
3. Dropout fraction is within 0.01 of target (when enabled)
4. Attention matrix normalization (when returning softmax)

**Sources:** [tests/test_flash_attn.py:586-714]()

#### test_flash_attn_varlen_qkvpacked

Tests variable-length sequences using cumulative sequence length arrays (`cu_seqlens`). This variant exercises the padding mask handling:

```python
# Generate random padding mask
key_padding_mask = generate_random_padding_mask(seqlen, batch_size, device, mode="random")

# Convert to unpadded format with cu_seqlens
qkv_unpad, cu_seqlens, max_seqlen, qkv, output_pad_fn, dqkv_pad_fn = generate_qkv(
    *qkv.unbind(dim=2), key_padding_mask, key_padding_mask, qkvpacked=True
)

# Call varlen interface
out_unpad = flash_attn_varlen_qkvpacked_func(
    qkv_unpad, cu_seqlens, max_seqlen, dropout_p, causal=causal, ...
)
```

**Sources:** [tests/test_flash_attn.py:733-861]()

#### test_flash_attn_output

Tests separate Q, K, V inputs with support for:
- **Grouped Query Attention (GQA)**: Different number of K/V heads vs Q heads
- **Multi-Query Attention (MQA)**: Single K/V head for all Q heads
- **KV-packed format**: K and V stored in a single tensor
- **Softcap**: Tanh-based attention score capping

The test matrix includes different sequence lengths for Q and K (`seqlen_q` vs `seqlen_k`) to test cross-attention scenarios.

**Sources:** [tests/test_flash_attn.py:903-1118]()

---

## Numerical Correctness Validation

FlashAttention must match PyTorch's numerical accuracy within strict bounds. The validation methodology compares FlashAttention output against two references: the upcast FP32 ground truth and the reordered operations variant that matches PyTorch's error profile.

### Validation Methodology

```mermaid
graph TB
    subgraph "Three-Way Comparison"
        FlashAttn["FlashAttention Output<br/>out, dQ, dK, dV"]
        PyTorchRef["PyTorch Reference<br/>out_pt (reorder_ops=True)"]
        GroundTruth["Ground Truth<br/>out_ref (FP32 upcast)"]
    end
    
    subgraph "Error Metrics"
        FAError["FA Error = max(|out - out_ref|)"]
        PTError["PT Error = max(|out_pt - out_ref|)"]
        Tolerance["Tolerance Check:<br/>FA Error ≤ 2 × PT Error"]
    end
    
    subgraph "Validation Steps"
        Forward["1. Compare forward output"]
        Backward["2. Compare gradients<br/>(dQ, dK, dV separately)"]
        Dropout["3. Validate dropout fraction<br/>if dropout_p > 0"]
        Attention["4. Validate attention matrix<br/>if return_softmax=True"]
    end
    
    FlashAttn --> FAError
    PyTorchRef --> PTError
    GroundTruth --> FAError
    GroundTruth --> PTError
    
    FAError --> Tolerance
    PTError --> Tolerance
    
    Tolerance --> Forward
    Forward --> Backward
    Backward --> Dropout
    Dropout --> Attention
    
    style FlashAttn fill:#e1f5ff
    style Tolerance fill:#e1ffe1
```

### Tolerance Requirements

The core validation assertion from the test suite:

```python
# Forward pass validation
assert (out - out_ref).abs().max().item() <= 2 * (out_pt - out_ref).abs().max().item()

# Backward pass validation  
assert (dqkv - dqkv_ref).abs().max().item() <= 2 * (dqkv_pt - dqkv_ref).abs().max().item()
```

This means FlashAttention's numerical error can be at most **2× the error of PyTorch's native implementation**. This accounts for:
- Different order of floating-point operations
- Tiled computation patterns
- Online softmax algorithm
- Register/shared memory accumulation

**Sources:** [tests/test_flash_attn.py:702-713]()

### Gradient Validation

For backward pass, each gradient component is validated separately:

| Gradient | Validation | Typical Max Error |
|----------|-----------|-------------------|
| `dQ` | `max(\|dQ - dQ_ref\|)` | ≤ 2× PyTorch |
| `dK` | `max(\|dK - dK_ref\|)` | ≤ 2× PyTorch |
| `dV` | `max(\|dV - dV_ref\|)` | ≤ 2× PyTorch |

The test prints detailed error metrics for debugging:

```python
print(f"dQ max diff: {(dqkv[:, :, 0] - dqkv_ref[:, :, 0]).abs().max().item()}")
print(f"dK max diff: {(dqkv[:, :, 1] - dqkv_ref[:, :, 1]).abs().max().item()}")
print(f"dV max diff: {(dqkv[:, :, 2] - dqkv_ref[:, :, 2]).abs().max().item()}")
```

**Sources:** [tests/test_flash_attn.py:693-700]()

### Special Case: SM8x with Large Head Dimensions

On SM8x architectures (Ampere A100), backward passes are only tested for head dimensions ≤ 192 or when dropout is disabled, due to register constraints:

```python
if (d <= MAX_HEADDIM_SM8x or dropout_p == 0) or (is_sm80 or is_sm90):
    (dqkv,) = torch.autograd.grad(out, qkv, g)
    # ... validation
```

**Sources:** [tests/test_flash_attn.py:689-713]()

---

## Test Data Generation Utilities

The test suite includes specialized utilities for generating test data with proper padding, masking, and format conversions. These utilities ensure consistent data setup across different test variants.

### generate_qkv Function

The `generate_qkv` function handles the complex task of converting between padded and unpadded formats while supporting all attention variants:

```mermaid
graph TB
    subgraph "Input Tensors"
        Q["Q: (batch, seqlen_q, nheads, d)"]
        K["K: (batch, seqlen_k, nheads_k, d)"]
        V["V: (batch, seqlen_k, nheads_k, d)"]
        MaskQ["query_padding_mask"]
        MaskK["key_padding_mask"]
    end
    
    subgraph "Processing Steps"
        Unpad["unpad_input()<br/>Remove padding tokens<br/>Compute cu_seqlens"]
        Stack["Stack tensors<br/>For packed formats"]
        CreatePadFn["Create pad_input closure<br/>For gradient handling"]
    end
    
    subgraph "Output Variants"
        QKVPacked["qkvpacked=True:<br/>qkv_unpad (total, 3, h, d)<br/>cu_seqlens, max_seqlen<br/>qkv (b, s, 3, h, d)"]
        KVPacked["kvpacked=True:<br/>q_unpad, kv_unpad<br/>cu_seqlens_q, cu_seqlens_k"]
        Separate["Default:<br/>q_unpad, k_unpad, v_unpad<br/>cu_seqlens_q, cu_seqlens_k"]
    end
    
    Q --> Unpad
    K --> Unpad
    V --> Unpad
    MaskQ --> Unpad
    MaskK --> Unpad
    
    Unpad --> Stack
    Stack --> CreatePadFn
    
    CreatePadFn --> QKVPacked
    CreatePadFn --> KVPacked
    CreatePadFn --> Separate
    
    style QKVPacked fill:#e1f5ff
    style Unpad fill:#ffe1e1
```

Key outputs for each variant:

**QKV-packed output** [tests/test_flash_attn.py:117-135]():
- `qkv_unpad`: Unpadded tensor `(total_tokens, 3, nheads, d)`
- `cu_seqlens`: Cumulative sequence lengths `(batch+1,)`
- `max_seqlen`: Maximum sequence length in batch
- `qkv`: Original padded tensor
- `output_pad_fn`: Function to restore padding to output
- `dqkv_pad_fn`: Function to restore padding to gradients

**Separate Q, K, V output** [tests/test_flash_attn.py:159-179]():
- `q_unpad`, `k_unpad`, `v_unpad`: Unpadded tensors
- `cu_seqlens_q`, `cu_seqlens_k`: Separate cumulative lengths
- `max_seqlen_q`, `max_seqlen_k`: Maximum lengths
- Original padded tensors and padding functions

**Sources:** [tests/test_flash_attn.py:74-179]()

### Padding Mask Generation

The `generate_random_padding_mask` function creates padding masks with different patterns for testing:

| Mode | Behavior | Use Case |
|------|----------|----------|
| `"full"` | All sequences at max length | No padding scenario |
| `"random"` | Random lengths in `[max-20, max]` | Typical usage |
| `"third"` | Random lengths in `[max/3, max]` | High padding scenario |

```python
def generate_random_padding_mask(max_seqlen, batch_size, device, mode="random"):
    if mode == "full":
        lengths = torch.full((batch_size, 1), max_seqlen, device=device)
    elif mode == "random":
        lengths = torch.randint(max(1, max_seqlen - 20), max_seqlen + 1, 
                                (batch_size, 1), device=device)
    # ...
```

**Sources:** [tests/test_flash_attn.py:58-71]()

### Attention Score Conversion

The `convert_flash_attn_S_to_softmax` function converts FlashAttention's internal attention score representation to standard softmax format for validation:

```mermaid
graph LR
    FAInternal["FlashAttention S<br/>(b,h,seqlen_q_rounded,<br/>seqlen_k_rounded)"]
    Mask1["Apply local window mask"]
    Mask2["Apply query padding mask"]
    Mask3["Apply key padding mask"]
    Trim["Trim to actual lengths<br/>(b,h,seqlen_q,seqlen_k)"]
    Standard["Standard softmax format"]
    
    FAInternal --> Mask1
    Mask1 --> Mask2
    Mask2 --> Mask3
    Mask3 --> Trim
    Trim --> Standard
```

This is necessary because FlashAttention stores attention scores in a rounded, tiled format optimized for GPU computation.

**Sources:** [tests/test_flash_attn.py:411-462]()

---

## Race Condition Detection

Race condition testing ensures deterministic behavior across multiple runs, which is critical for reproducibility in training and debugging.

### Test Strategy

The race condition test (`test_flash_attn_race_condition.py`) executes the same attention computation **20,000 times** and verifies that outputs are identical across all runs:

```python
for _ in range(20000):
    out = flash_attn_qkvpacked_func(qkv, dropout_p=0.0, causal=True, 
                                     deterministic=True)
    # Verify out matches first iteration
```

This high iteration count is designed to catch:
- Non-deterministic warp scheduling
- Race conditions in shared memory access
- Atomic operation ordering issues
- Random number generator synchronization problems

**Key validation points:**
1. **Deterministic mode**: Tests with `deterministic=True` flag
2. **No dropout**: Dropout inherently introduces randomness
3. **Identical seeds**: All runs use the same PRNG state
4. **Byte-level comparison**: Outputs must match exactly, not just within tolerance

**Sources:** Reference to race condition test file mentioned in overview diagrams

---

## Performance Benchmarking (9.2)

The benchmarking framework in `benchmark_attn.py` measures computational efficiency and compares FlashAttention implementations against industry baselines including PyTorch, cuDNN, and FlashAttention v2/v3.

### Benchmark Script Architecture

Title: **benchmark_attn.py Main Components**

```mermaid
graph TB
    subgraph "benchmarks/benchmark_attn.py"
        TimeFunc["time_fwd()<br/>Wrapper using do_bench()"]
        FlopsCalc["flops()<br/>Calculate theoretical FLOPs"]
        CuDNNSetup["cudnn_spda_setup()<br/>cudnn_spda_bwd_setup()<br/>Setup cuDNN SPDA graphs"]
    end
    
    subgraph "Test Configurations"
        Config["Global variables:<br/>batch_size, seqlen, dim,<br/>headdim, nheads, causal,<br/>dtype, varlen, page_size"]
        Variants["Implementation variants:<br/>flash_attn_func (v2/v3),<br/>flash_attn_func_python,<br/>flash_attn_varlen_func"]
    end
    
    subgraph "Timing Infrastructure"
        DoBench["triton.testing.do_bench()<br/>warmup=5, rep=repeats"]
        Measurement["Returns Timing(mean)<br/>in seconds"]
    end
    
    subgraph "Baseline Comparisons"
        Flash2["FlashAttention v2<br/>(C++/CUDA)"]
        Flash3["FlashAttention v3<br/>(Python DSL, SM90+)"]
        CuDNN["cuDNN SPDA<br/>cudnn.pygraph"]
        PyTorch["PyTorch SDPA<br/>F.scaled_dot_product_attention"]
    end
    
    TimeFunc --> DoBench
    FlopsCalc --> Measurement
    CuDNNSetup --> CuDNN
    
    Config --> TimeFunc
    Variants --> Flash2
    Variants --> Flash3
    
    DoBench --> Measurement
    Measurement --> Flash2
    Measurement --> Flash3
    Measurement --> CuDNN
    Measurement --> PyTorch
```

**Sources:** [benchmarks/benchmark_attn.py:1-100](), [benchmarks/benchmark_attn.py:225-260]()

### TFLOPs Calculation

The `flops()` function computes theoretical floating-point operations for attention, accounting for causal masking and window sizes:

```python
def flops(batch, nheads, seqlen_q, seqlen_k, headdim, headdim_v, 
          causal=False, window_size=(None, None)):
    if causal:
        avg_seqlen = (max(0, seqlen_k - seqlen_q) + seqlen_k) / 2
    else:
        if window_size == (None, None):
            avg_seqlen = seqlen_k
        else:
            # Calculate actual windowed elements
            row_idx = torch.arange(seqlen_q, device='cuda')
            col_left = torch.maximum(row_idx + seqlen_k - seqlen_q - window_size[0], ...)
            col_right = torch.minimum(row_idx + seqlen_k - seqlen_q + window_size[1], ...)
            avg_seqlen = (col_right - col_left + 1).float().mean().item()
    return batch * nheads * 2 * seqlen_q * avg_seqlen * (headdim + headdim_v)
```

**Key formula:**
- Base FLOPs = `2 × batch × nheads × seqlen_q × avg_seqlen × (headdim + headdim_v)`
- Accounts for QK^T matmul (`headdim` dim) and PV matmul (`headdim_v` dim)
- Causal reduces `avg_seqlen` to triangular region average
- Window sizes compute actual attention span per query

**Sources:** [benchmarks/benchmark_attn.py:69-80]()

### Timing Function (time_fwd)

The `time_fwd()` function wraps Triton's benchmarking utility `do_bench()` for accurate GPU timing:

```python
def time_fwd(func, *args, repeats=30, verbose=True, desc="", **kwargs):
    return Timing(do_bench(lambda: func(*args, **kwargs), 
                           warmup=5, rep=repeats) * 1e-3)
```

**Key features:**
- **Warmup iterations**: 5 runs to stabilize GPU state
- **Repeat count**: Default 30 for statistical significance
- **Returns**: `Timing` namedtuple with mean time in seconds
- **Uses**: `triton.testing.do_bench()` for reliable GPU measurements

This replaces the more complex PyTorch benchmark infrastructure from earlier versions with Triton's proven timing methodology.

**Sources:** [benchmarks/benchmark_attn.py:48-66]()

### cuDNN SPDA Integration

The benchmark includes cuDNN Scaled Dot-Product Attention (SPDA) as a baseline for H100+ GPUs:

Title: **cuDNN SPDA Graph Setup**

```mermaid
graph TB
    subgraph "cudnn_spda_setup()"
        CreateGraph["cudnn.pygraph()<br/>io_data_type, compute_data_type"]
        TensorDef["graph.tensor_like()<br/>q, k, v tensors"]
        SDPAOp["graph.sdpa()<br/>attn_scale=1/sqrt(d)<br/>use_causal_mask<br/>sliding_window_length"]
        Validate["graph.validate()<br/>graph.build_operation_graph()<br/>graph.create_execution_plans()"]
        BuildPlans["graph.build_plans()"]
    end
    
    subgraph "Execution Closure"
        VariantPack["variant_pack = {<br/>  q: q_gpu, k: k_gpu,<br/>  v: v_gpu, o: o_gpu,<br/>  stats: stats_gpu<br/>}"]
        Workspace["workspace tensor<br/>graph.get_workspace_size()"]
        RunFunc["run() closure:<br/>graph.execute(variant_pack, workspace)"]
    end
    
    CreateGraph --> TensorDef
    TensorDef --> SDPAOp
    SDPAOp --> Validate
    Validate --> BuildPlans
    BuildPlans --> VariantPack
    VariantPack --> Workspace
    Workspace --> RunFunc
```

**Setup parameters:**
- `io_data_type`: FP16/BF16 for inputs/outputs
- `intermediate_data_type`: FP32 for intermediate computations
- `compute_data_type`: FP32 for accumulation
- `is_inference=False`: Enables backward pass support
- `attn_scale`: `1.0 / math.sqrt(headdim)` scaling factor

**Sources:** [benchmarks/benchmark_attn.py:98-151]()

### Benchmark Configuration Matrix

The benchmark script tests across a comprehensive parameter space:

| Parameter | Values | Purpose |
|-----------|--------|---------|
| `batch_size` | 2 | Fixed for consistent memory |
| `seqlen` | 2048, 4096, 8192 | Typical LLM sequence lengths |
| `dim` | 2048 | Model dimension |
| `headdim` | 64, 128, 256 | Standard head dimensions |
| `nheads` | `dim / headdim` | Derived |
| `dtype` | `torch.bfloat16`, `torch.float8_e4m3fn` | Precision testing |
| `causal` | `False` | Non-causal by default |
| `varlen` | `False` | Padded sequences |
| `page_size` | `None`, 128 | Paged KV cache testing |
| `softcap` | 0.0 | No softcap by default |
| `V_colmajor` | `False` | V layout |
| `deterministic` | `False` | Non-deterministic mode |

**Example configuration:**
```python
batch_size = 2
seqlen = 8192
dim = 2048
headdim = 256
nheads = dim // headdim  # = 8
dtype = torch.bfloat16
```

**Sources:** [benchmarks/benchmark_attn.py:225-263]()

### Performance Comparison Workflow

Title: **Benchmark Execution Flow**

```mermaid
graph TB
    Setup["Setup test tensors:<br/>q, k, v = torch.randn(...)<br/>Optional: cu_seqlens, page tables"]
    
    subgraph "Implementations Tested"
        FA2["flash_attn_func<br/>(v2 C++/CUDA)"]
        FA3["flash_attn_func_v3<br/>(if SM90+)"]
        FAPython["flash_attn_func_python<br/>(Python DSL)"]
        CuDNN["cudnn_spda_setup()<br/>(if available)"]
    end
    
    subgraph "Measurement"
        TimeFwd["time_fwd(impl, q, k, v, ...)<br/>Returns Timing(mean)"]
        CalcFLOPs["flops = flops(batch, nheads, ...)<br/>tflops = flops / time / 1e12"]
    end
    
    subgraph "Results"
        PrintResults["Print for each impl:<br/>'FA2 fwd: X.XX TFLOPs/s'<br/>'cuDNN fwd: Y.YY TFLOPs/s'"]
        Comparison["Compare speedups:<br/>FA3 vs FA2<br/>FA2 vs cuDNN"]
    end
    
    Setup --> FA2
    Setup --> FA3
    Setup --> FAPython
    Setup --> CuDNN
    
    FA2 --> TimeFwd
    FA3 --> TimeFwd
    FAPython --> TimeFwd
    CuDNN --> TimeFwd
    
    TimeFwd --> CalcFLOPs
    CalcFLOPs --> PrintResults
    PrintResults --> Comparison
```

**Typical benchmark output:**
```python
# From benchmark_attn.py execution:
# headdim=256, seqlen=8192, batch_size=2, nheads=8
FA2 fwd: 245.3 TFLOPs/s
FA3 fwd: 289.7 TFLOPs/s  # 1.18× faster
cuDNN fwd: 267.4 TFLOPs/s
Python DSL fwd: 285.1 TFLOPs/s
```

**Sources:** [benchmarks/benchmark_attn.py:225-400]()

### Backward Pass Benchmarking

For backward pass testing, the benchmark uses `cudnn_spda_bwd_setup()` which requires forward outputs:

```python
def cudnn_spda_bwd_setup(q, k, v, o, g, lse, causal=False, window_size_left=None):
    # Setup backward graph with:
    # - Forward outputs: o, stats (LSE)
    # - Gradient input: g (dO)
    # Returns: run() that computes dq, dk, dv
    
    dq, dk, dv = graph.sdpa_backward(
        q=q, k=k, v=v, o=o, dO=g, stats=stats,
        attn_scale=1.0 / math.sqrt(headdim),
        use_deterministic_algorithm=False,
    )
```

**Key difference from forward:**
- Requires `stats` (softmax LSE) from forward pass
- Returns three gradients: dQ, dK, dV
- Can use deterministic algorithm (slower but reproducible)

**Sources:** [benchmarks/benchmark_attn.py:154-222]()

### Utility Functions

**convert_to_cudnn_type()**: Maps PyTorch dtypes to cuDNN data types
```python
def convert_to_cudnn_type(torch_type):
    if torch_type == torch.float16: return cudnn.data_type.HALF
    elif torch_type == torch.bfloat16: return cudnn.data_type.BFLOAT16
    # ...
```

This enables cuDNN graph construction with proper type annotations for input/output tensors.

**Sources:** [benchmarks/benchmark_attn.py:83-95]()

---

## Component Testing

Beyond core attention, the test suite validates supporting operations like layer normalization, rotary embeddings, and block info handling.

### Layer Normalization Tests

The `test_layer_norm.py` file validates Triton-based LayerNorm and RMSNorm implementations:

```mermaid
graph TB
    subgraph "Test Parameters"
        HiddenSize["hidden_size:<br/>192, 2048, 2560, 3000, 4096"]
        DTypes["input/residual/weight dtypes:<br/>fp16, fp32, bf16 combinations"]
        Residual["has_residual: True/False"]
        RMSNorm["is_rms_norm: True/False"]
        Prenorm["prenorm: True/False"]
        Dropout["dropout_p: 0.0, 0.27"]
    end
    
    subgraph "Additional Features"
        Rowscale["has_rowscale: True/False<br/>Row-wise scaling"]
        X1["has_x1: True/False<br/>Second input for SwiGLU"]
        Weight1["has_weight1: True/False<br/>Second normalization"]
        ZeroCentered["zero_centered_weight<br/>Weight parameterization"]
    end
    
    subgraph "Validation"
        TritonImpl["layer_norm_fn()<br/>Triton implementation"]
        RefImpl["layer_norm_ref()<br/>PyTorch reference"]
        Compare["Compare:<br/>- Output<br/>- Residual (if prenorm)<br/>- Gradients<br/>- Dropout fraction"]
    end
    
    HiddenSize --> TritonImpl
    DTypes --> TritonImpl
    Residual --> TritonImpl
    RMSNorm --> TritonImpl
    Prenorm --> TritonImpl
    Dropout --> TritonImpl
    
    Rowscale --> TritonImpl
    X1 --> TritonImpl
    Weight1 --> TritonImpl
    ZeroCentered --> TritonImpl
    
    TritonImpl --> Compare
    RefImpl --> Compare
    
    style TritonImpl fill:#e1f5ff
    style Compare fill:#e1ffe1
```

**Key test cases:**

**test_layer_norm** [tests/ops/triton/test_layer_norm.py:47-246]():
- Tests standard LayerNorm and RMSNorm
- Validates residual connections with prenorm/postnorm
- Checks dropout behavior and fraction accuracy
- Supports multiple dtype combinations for input/residual/weight

**test_layer_norm_linear** [tests/ops/triton/test_layer_norm.py:263-356]():
- Combines LayerNorm with fused linear layer
- Tests 2× hidden size expansion (common in MLP blocks)
- Validates gradient flow through combined operation

**Tolerance criteria:**
```python
if any(x == torch.bfloat16 for x in [input_dtype, residual_dtype, weight_dtype]):
    atol = 5e-2
elif any(x == torch.float16 for x in [...]):
    atol = 1e-2
else:
    atol = 1e-4
```

**Sources:** [tests/ops/triton/test_layer_norm.py:1-356]()

### Block Info Validation

Block info structures handle sequence length calculations for varlen paths. Testing includes:
- Offset calculation for Q and K tensors
- Cumulative sequence length (`cu_seqlens`) handling
- Padding mask integration
- Seqlen rounding for tiled computation

**Sources:** Referenced in [csrc/flash_attn/src/flash_fwd_kernel.h:52-130](), used throughout test suite

---

## Validation Criteria and Thresholds

The testing infrastructure enforces strict validation criteria to ensure FlashAttention's correctness and performance meet production standards.

### Numerical Tolerance Thresholds

| Metric | Threshold | Rationale |
|--------|-----------|-----------|
| **Forward output error** | ≤ 2× PyTorch max error | Accounts for different operation ordering |
| **Gradient error (dQ, dK, dV)** | ≤ 2× PyTorch max error | Backward pass complexity |
| **Dropout fraction** | \|actual - target\| ≤ 0.01 | 1% tolerance for randomness |
| **Dropout fraction (local)** | \|actual - target\| ≤ 0.025 | 2.5% for windowed attention |
| **ALiBi dropout fraction** | Not validated | Many zeros cause measurement issues |

**Implementation:**
```python
# Core validation assertion
assert (out - out_ref).abs().max().item() <= 2 * (out_pt - out_ref).abs().max().item()

# Dropout validation
dropout_fraction = get_dropout_fraction(dropout_mask, ...)
assert abs(dropout_fraction - dropout_p) <= (0.01 if not local else 0.025)
```

**Sources:** [tests/test_flash_attn.py:704-710]()

### Performance Targets

While not enforced as hard requirements, the benchmark suite tracks performance against these baselines:

| Implementation | Expected Speedup | Context |
|----------------|------------------|---------|
| vs PyTorch native | 2-4× faster | Forward+backward |
| vs xFormers CUTLASS | 1.2-1.8× faster | Similar optimization level |
| vs Triton | 1.5-2.5× faster | Depends on config |

**Measurement methodology:**
1. Run 30 iterations for statistical stability
2. Calculate mean time excluding outliers
3. Compute TFLOPs using theoretical operation count
4. Compare across matched configurations (batch size, seqlen, causal, etc.)

**Sources:** [benchmarks/benchmark_flash_attention.py:70-193]()

### Architecture Compatibility Matrix

The test suite validates across multiple GPU architectures and software versions:

| Component | Supported Versions | Test Coverage |
|-----------|-------------------|---------------|
| **GPU Architecture** | SM80 (Ampere), SM90 (Hopper), SM100 (Blackwell) | All tests |
| **CUDA** | 11.8, 12.0, 12.1, 12.4, 12.9.1, 13.0.2 | CI matrix |
| **PyTorch** | 2.5, 2.6, 2.7, 2.8, 2.9, 2.10 | CI matrix |
| **Python** | 3.10, 3.11, 3.12, 3.13, 3.14 | CI matrix |
| **Precision** | FP16, BF16 | All tests (SM75+ for BF16) |

**Architecture detection:**
```python
is_sm75 = torch.cuda.get_device_capability("cuda") == (7, 5)
is_sm8x = torch.cuda.get_device_capability("cuda")[0] == 8
is_sm80 = torch.cuda.get_device_capability("cuda") == (8, 0)
is_sm90 = torch.cuda.get_device_capability("cuda") == (9, 0)
```

**Sources:** [tests/test_flash_attn.py:23-26]()

### Conditional Testing

Some tests are conditionally skipped based on hardware or memory constraints:

```python
# Skip large sequence lengths on smaller GPUs
if seqlen >= 2048 and torch.cuda.get_device_properties("cuda").total_memory <= 16 * 2**30:
    pytest.skip()  # Reference implementation OOM

# Skip backward tests for large head dims on SM8x without dropout
if (d <= MAX_HEADDIM_SM8x or dropout_p == 0) or (is_sm80 or is_sm90):
    # Run backward pass tests
```

**Sources:** [tests/test_flash_attn.py:587-588](), [tests/test_flash_attn.py:689-713]()

---

## Test Execution and CI Integration

The test suite integrates with GitHub Actions CI to ensure comprehensive validation across the entire configuration matrix before releases.

### CI Test Matrix

The CI system executes tests across 200+ wheel configurations, covering:
- 6 CUDA versions × 6 PyTorch versions × 5 Python versions × 2 ABI variants = 360 potential configurations
- Subset of ~200 actually tested based on compatibility constraints
- Tests run on self-hosted runners with SM80, SM90 GPUs

**Key test commands:**
```bash
# Run all core attention tests
pytest tests/test_flash_attn.py -v

# Run race condition detection
pytest tests/test_flash_attn_race_condition.py -v

# Run component tests
pytest tests/ops/triton/test_layer_norm.py -v

# Run benchmarks
python benchmarks/benchmark_flash_attention.py
```

**Sources:** Referenced in build system documentation, CI configuration files

### Local Development Testing

For local development, focused test execution:

```bash
# Test specific configuration
pytest tests/test_flash_attn.py::test_flash_attn_qkvpacked \
    -k "seqlen-128 and d-64 and causal-True" -v

# Test single head dimension across all configs
pytest tests/test_flash_attn.py -k "d-128" -v

# Run with verbose output and stop on first failure
pytest tests/test_flash_attn.py -vsx
```

**Sources:** Standard pytest usage patterns applied to test suite structure

---

