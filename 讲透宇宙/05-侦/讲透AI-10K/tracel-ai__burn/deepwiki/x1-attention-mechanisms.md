<!-- source: DeepWiki mcp.deepwiki.com · repo tracel-ai/burn · extra page Attention Mechanisms · fetched 2026-11-19 -->

# Attention Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/burn-autodiff/src/ops/module.rs](crates/burn-autodiff/src/ops/module.rs)
- [crates/burn-backend-tests/tests/tensor/float/module/attention.rs](crates/burn-backend-tests/tests/tensor/float/module/attention.rs)
- [crates/burn-backend/src/backend/ops/modules/attention.rs](crates/burn-backend/src/backend/ops/modules/attention.rs)
- [crates/burn-backend/src/backend/ops/modules/base.rs](crates/burn-backend/src/backend/ops/modules/base.rs)
- [crates/burn-cubecl-fusion/src/optim/matmul/tile/mod.rs](crates/burn-cubecl-fusion/src/optim/matmul/tile/mod.rs)
- [crates/burn-cubecl-fusion/src/optim/matmul/tile/operand.rs](crates/burn-cubecl-fusion/src/optim/matmul/tile/operand.rs)
- [crates/burn-cubecl-fusion/src/optim/matmul/tile/sink.rs](crates/burn-cubecl-fusion/src/optim/matmul/tile/sink.rs)
- [crates/burn-cubecl-fusion/src/tune.rs](crates/burn-cubecl-fusion/src/tune.rs)
- [crates/burn-cubecl/src/kernel/attention/backward.rs](crates/burn-cubecl/src/kernel/attention/backward.rs)
- [crates/burn-cubecl/src/kernel/attention/base.rs](crates/burn-cubecl/src/kernel/attention/base.rs)
- [crates/burn-cubecl/src/kernel/attention/tile.rs](crates/burn-cubecl/src/kernel/attention/tile.rs)
- [crates/burn-cubecl/src/kernel/matmul/tile.rs](crates/burn-cubecl/src/kernel/matmul/tile.rs)
- [crates/burn-cubecl/src/ops/module.rs](crates/burn-cubecl/src/ops/module.rs)
- [crates/burn-dispatch/src/ops/module.rs](crates/burn-dispatch/src/ops/module.rs)
- [crates/burn-flex/src/ops/attention.rs](crates/burn-flex/src/ops/attention.rs)
- [crates/burn-fusion/src/ops/module.rs](crates/burn-fusion/src/ops/module.rs)
- [crates/burn-fusion/src/stream/context.rs](crates/burn-fusion/src/stream/context.rs)
- [crates/burn-ir/src/builder.rs](crates/burn-ir/src/builder.rs)
- [crates/burn-ir/src/operation.rs](crates/burn-ir/src/operation.rs)
- [crates/burn-router/src/ops/module.rs](crates/burn-router/src/ops/module.rs)
- [crates/burn-std/src/ops.rs](crates/burn-std/src/ops.rs)
- [crates/burn-tensor/src/tensor/module.rs](crates/burn-tensor/src/tensor/module.rs)

</details>



This page details the implementation of attention operations within the Burn framework, focusing on CubeCL backend GPU optimization strategies, CPU/backend fallbacks, and the autotuning subsystem that dynamically selects optimal GPU kernels based on tensor shapes and hardware capabilities.

Attention mechanisms compute scaled dot-product attention:
\[
\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^T}{\sqrt{d}}\right) V,
\]
where \(Q\), \(K\), and \(V\) are the query, key, and value tensors, and \(d\) is the head dimension.

---

## Overview and Purpose

Burn provides a robust multi-head attention operation suite supporting:
- Custom scaling factors to modulate dot products.
- Soft capping of attention scores (useful in modern architectures like Gemma-2).
- Causal masking for autoregressive models.
- Optional additive attention biases (e.g., ALiBi, relative position biases).
- Boolean tensor masking.
- GPU execution via the CubeCL backend using Flash Attention optimized strategies via the `cubek` library crate.
- Universal fallback implementations across all backends.
- Runtime autotuning to dynamically choose the best performing execution kernel.

Sources:  
[crates/burn-cubecl/src/kernel/attention/base.rs:1-50](),  
[crates/burn-cubecl/Cargo.toml:90-104]()

---

## User-Facing API and Configuration

### Attention Function & Expected Shapes

The user-facing attention API handles multi-head attention inputs and options:

| Tensor | Shape | Description |
| :--- | :--- | :--- |
| Query | `[batch_size, num_heads, seq_q, head_dim]` | Query tensor |
| Key | `[batch_size, num_heads, seq_kv, head_dim]` | Key tensor |
| Value | `[batch_size, num_heads, seq_kv, val_dim]` | Value tensor |
| Mask (optional) | `[batch_size, num_heads, seq_q, seq_kv]` | Boolean mask (`true` blocks attention) |
| Attention Bias (optional) | `[batch_size, num_heads, seq_q, seq_kv]` | Additive bias added before softmax |
| Output | `[batch_size, num_heads, seq_q, val_dim]` | Attended output tensor |

Sources:  
[crates/burn-backend-tests/tests/tensor/float/module/attention.rs:14-60]()

### AttentionModuleOptions Configuration

```mermaid
graph TB
    UserCode["User Application Code"]
    UserOptions["Attention Configuration Options"]
    ModuleOp["burn_tensor::module::attention"]
    OptsType["burn_backend::ops::AttentionModuleOptions"]
    ModOpsImpl["attention_fallback"]

    UserCode -->|"creates"| UserOptions
    UserCode -->|"invokes"| ModuleOp
    UserOptions -->|"maps to"| OptsType
    ModuleOp -->|"dispatches to"| ModOpsImpl

    OptsType -->|"scale: Option<f64>"| ScaleField["Custom scale factor<br/>(default: 1/sqrt(head_dim))"]
    OptsType -->|"softcap: Option<f64>"| SoftcapField["Soft capping<br/>(softcap * tanh(scores/softcap))"]
    OptsType -->|"is_causal: bool"| CausalField["Causal masking<br/>(autoregressive)"]
    OptsType -->|"causal_alignment: CausalAlignment"| CausalAlignmentField["Causal alignment<br/>(e.g., Left, Right)"]
    OptsType -->|"sliding_window: Option<usize>"| SlidingWindowField["Sliding window attention"]
```
*Figure 1: Natural Language to Code Entity mapping for `AttentionModuleOptions`.*

Sources:  
[crates/burn-backend-tests/tests/tensor/float/module/attention.rs:1-9](),  
[crates/burn-cubecl/src/kernel/attention/base.rs:1-4](),
[crates/burn-backend/src/backend/ops/modules/base.rs:8]()

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `scale` | `Option<f64>` | `None` | Custom scaling factor for dot products. Defaults to \(1/\sqrt{\text{head_dim}}\). |
| `softcap` | `Option<f64>` | `None` | Scales attention scores via `softcap * tanh(scores / softcap)` prior to softmax. |
| `is_causal` | `bool` | `false` | Enables causal masking to block future token positions. |
| `causal_alignment` | `CausalAlignment` | `Left` | Specifies the alignment for causal masking (e.g., `Left` or `Right`). |
| `sliding_window` | `Option<usize>` | `None` | Defines a sliding window for attention, limiting the context size. |

Sources:  
[crates/burn-backend-tests/tests/tensor/float/module/attention.rs:71-78](),
[crates/burn-backend/src/backend/ops/modules/base.rs:8](),
[crates/burn-std/src/ops.rs:100-110]()

---

## CubeCL GPU Implementation

The CubeCL backend provides accelerated GPU execution using Flash Attention primitives, falling back to universal implementations when constraints fail or autotuning selects the fallback path.

### AttentionStrategy Enum

The `AttentionStrategy` enum controls how attention operations are dispatched in the CubeCL kernel layer:

```mermaid
graph TB
    StrategyConcept["Attention Strategy Selection"]
    Strategy["AttentionStrategy"]
    BaseMod["crates/burn-cubecl/src/kernel/attention/base.rs"]

    StrategyConcept --> Strategy
    Strategy -->|"variant"| Fallback["AttentionStrategy::Fallback<br/>Separate-kernel reference implementation"]
    Strategy -->|"variant"| Autotune["AttentionStrategy::Autotune<br/>Dynamic kernel selection via cubek routines"]

    Autotune -.->|"benchmarks & evaluates via"| ForwardServes["forward_serves(...)"]
    ForwardServes -.->|"selects tile-DSL routine"| CubekRoutine["cubek attention primitives"]
    ForwardServes -.->|"falls back if unsupported"| Fallback
```
*Figure 2: `AttentionStrategy` variants mapping from high-level selection concepts.*

Sources:  
[crates/burn-cubecl/src/kernel/attention/base.rs:6-29]()

| Strategy | Description | Typical Use Case |
| :--- | :--- | :--- |
| `Fallback` | Separate kernels: scores materialized, then softmax, then product with values. | Universal fallback for constrained or unsupported shapes |
| `Autotune` | Uses `cubek` tile-DSL routines when supported (`forward_serves`), falling back otherwise. | Default production mode when the `autotune` feature is enabled |

Sources:  
[crates/burn-cubecl/src/kernel/attention/base.rs:6-50]()

### Flash Attention Execution & Cubek Integration

The CubeCL backend integrates with the `cubek` crate, leveraging features such as `attention`, `attention-tiled`, and `attention-backward` to compile high-performance GPU kernels [crates/burn-cubecl/Cargo.toml:90-94]().

- **Strategy Dispatch**: The `attention` function in `burn-cubecl` checks whether autotuning is enabled and whether `forward_serves` validates the tensor shapes and options [crates/burn-cubecl/src/kernel/attention/base.rs:32-50]().
- **Fallback Chaining**: If `forward_serves` returns `false` or autotuning is disabled, execution delegates directly to `attention_fallback` [crates/burn-backend/src/backend/ops/modules/attention.rs:99-112]() (re-exported via `burn_backend::ops::attention::attention_fallback`) [crates/burn-cubecl/src/kernel/attention/base.rs:41-50]().

Sources:  
[crates/burn-cubecl/src/kernel/attention/base.rs:32-50](),  
[crates/burn-cubecl/Cargo.toml:90-94](),
[crates/burn-backend/src/backend/ops/modules/attention.rs:99-112]()

---

## Fallback Implementation & NaN-Safe Softmax

The fallback attention implementation executes across any backend via standard modular tensor operations:

```mermaid
graph TB
    Input["Inputs: Q, K, V, mask, attn_bias, options"]
    
    Input --> Matmul1["scores = Q @ K^T<br/>via matmul ops"]
    Matmul1 --> Scale["scores = scores * scale"]
    
    Scale --> Softcap{"softcap set?"}
    Softcap -->|"yes"| ApplySoftcap["scores = softcap * tanh(scores / softcap)"]
    Softcap -->|"no"| AddBias
    ApplySoftcap --> AddBias
    
    AddBias{"attn_bias provided?"}
    AddBias -->|"yes"| AddBiasTensor["scores += attn_bias"]
    AddBias -->|"no"| ApplyMask
    AddBiasTensor --> ApplyMask
    
    ApplyMask{"mask provided?"}
    ApplyMask -->|"yes"| MaskWhere["masked scores = mask_fill(scores, mask, -∞)"]
    ApplyMask -->|"no"| CausalMask
    MaskWhere --> CausalMask
    
    CausalMask{"is_causal == true?"}
    CausalMask -->|"yes"| BuildCausal["apply causal mask"]
    BuildCausal --> Softmax
    CausalMask -->|"no"| Softmax
    
    Softmax["NaN-safe softmax(scores)"]
    Softmax --> Matmul2["output = softmax @ V"]
    Matmul2 --> Output["Return output tensor"]
```
*Figure 3: Data flow for fallback attention execution.*

- **NaN-Safe Softmax**: When entire rows are masked out with `-inf`, standard softmax hits `-inf - (-inf) = NaN` during max shifting, and `0/0` during normalization. Clamping maximum values and denominator sums guarantees stable zero outputs for fully masked rows.
- **Causal Mask Construction**: Dynamically builds upper-triangular boolean masks with offset handling to support autoregressive constraints and cross-attention where sequence lengths differ.

Sources:  
[crates/burn-backend/src/backend/ops/modules/attention.rs:1-10](),  
[crates/burn-backend-tests/tests/tensor/float/module/attention.rs:14-230]()

### Attention with Key/Value Cache

The `attention_fallback_over_cache` function handles attention when a key/value cache is provided [crates/burn-backend/src/backend/ops/modules/attention.rs:149-181](). This is crucial for efficient inference in sequence generation tasks where previous keys and values are reused.

The `AttentionCache` struct stores:
- `lengths`: `IntTensor<B>` of shape `[batch_size]`, indicating the current sequence length for each batch item [crates/burn-backend/src/backend/ops/modules/attention.rs:119-121]().
- `pages`: `Option<IntTensor<B>>`, an optional tensor for paged attention, mapping positions to physical memory pages [crates/burn-backend/src/backend/ops/modules/attention.rs:122-125]().

When a cache is used, the function first gathers the relevant keys and values from the cache, applies masking for hidden positions, and then calls the standard `attention_fallback` with adjusted options [crates/burn-backend/src/backend/ops/modules/attention.rs:158-181]().

Sources:
[crates/burn-backend/src/backend/ops/modules/attention.rs:116-181]()

---

## Testing and Validation

Attention implementations are verified across backends using the `burn-backend-tests` suite, ensuring parity between optimized kernels and fallback implementations [crates/burn-backend-tests/tests/tensor/float/module/attention.rs:14-53]():

- `test_attention_no_mask`: Basic multi-head attention without masks [crates/burn-backend-tests/tests/tensor/float/module/attention.rs:14-53]().
- `test_attention_custom_scale`: Attention with user-supplied scaling coefficients [crates/burn-backend-tests/tests/tensor/float/module/attention.rs:56-95]().
- `test_attention_attn_bias`: Attention incorporating additive bias tensors [crates/burn-backend-tests/tests/tensor/float/module/attention.rs:98-137]().
- `test_attention_softcap`: Validation of score soft-capping [crates/burn-backend-tests/tests/tensor/float/module/attention.rs:140-179]().
- `test_attention_is_causal`: Autoregressive causal masking verification [crates/burn-backend-tests/tests/tensor/float/module/attention.rs:182-221]().
- `test_attention_cross_attention_with_bias`: Cross-attention with differing sequence lengths, causal masking, and additive bias [crates/burn-backend-tests/tests/tensor/float/module/attention.rs:228-267]().

Sources:  
[crates/burn-backend-tests/tests/tensor/float/module/attention.rs:14-267]()

---

## Appendix: Key Code Entities and Data Flow

```mermaid
graph TD
    UserInput["User Provides: Q, K, V, mask, attn_bias, options, cache (optional)"]
    AttentionCall["burn_tensor::module::attention"]
    DispatchCall["CubeBackend::ModuleOps::attention"]
    KernelBase["burn_cubecl::kernel::attention::attention"]
    AutotuneCheck["forward_serves(...)"]
    CubekRoutine["attention_autotune / cubek routines"]
    FallbackRoutine["burn_backend::ops::attention::attention_fallback"]
    FallbackCacheRoutine["burn_backend::ops::attention::attention_fallback_over_cache"]

    UserInput --> AttentionCall
    AttentionCall --> DispatchCall
    DispatchCall --> KernelBase
    KernelBase --> AutotuneCheck
    AutotuneCheck -->|"true & autotune feature"| CubekRoutine
    AutotuneCheck -->|"false or fallback strategy"| FallbackDispatch

    FallbackDispatch{Cache Provided?}
    FallbackDispatch -->|"Yes"| FallbackCacheRoutine
    FallbackDispatch -->|"No"| FallbackRoutine
```
*Figure 4: Complete end-to-end execution path bridging user space to concrete CubeCL backend implementations.*

Sources:  
[crates/burn-cubecl/src/kernel/attention/base.rs:32-50](),  
[crates/burn-backend-tests/tests/tensor/float/module/attention.rs:14-53](),
[crates/burn-backend/src/backend/ops/modules/attention.rs:149-181]()

---

