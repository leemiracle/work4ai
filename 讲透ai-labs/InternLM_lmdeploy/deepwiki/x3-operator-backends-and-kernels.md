<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/lmdeploy · extra page Operator Backends and Kernels · fetched 2026-11-19 -->

# Operator Backends and Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lmdeploy/pytorch/backends/attention.py](lmdeploy/pytorch/backends/attention.py)
- [lmdeploy/pytorch/backends/base.py](lmdeploy/pytorch/backends/base.py)
- [lmdeploy/pytorch/backends/blockedf8_modules.py](lmdeploy/pytorch/backends/blockedf8_modules.py)
- [lmdeploy/pytorch/backends/causal_conv1d.py](lmdeploy/pytorch/backends/causal_conv1d.py)
- [lmdeploy/pytorch/backends/cuda/attention/default.py](lmdeploy/pytorch/backends/cuda/attention/default.py)
- [lmdeploy/pytorch/backends/cuda/attention/fa3.py](lmdeploy/pytorch/backends/cuda/attention/fa3.py)
- [lmdeploy/pytorch/backends/cuda/blockedf8_modules.py](lmdeploy/pytorch/backends/cuda/blockedf8_modules.py)
- [lmdeploy/pytorch/backends/cuda/causal_conv1d.py](lmdeploy/pytorch/backends/cuda/causal_conv1d.py)
- [lmdeploy/pytorch/backends/cuda/gated_delta_rule.py](lmdeploy/pytorch/backends/cuda/gated_delta_rule.py)
- [lmdeploy/pytorch/backends/cuda/op_backend.py](lmdeploy/pytorch/backends/cuda/op_backend.py)
- [lmdeploy/pytorch/backends/cuda/step_metadata.py](lmdeploy/pytorch/backends/cuda/step_metadata.py)
- [lmdeploy/pytorch/backends/cuda/warmup_manager.py](lmdeploy/pytorch/backends/cuda/warmup_manager.py)
- [lmdeploy/pytorch/backends/default/linear.py](lmdeploy/pytorch/backends/default/linear.py)
- [lmdeploy/pytorch/backends/default/op_backend.py](lmdeploy/pytorch/backends/default/op_backend.py)
- [lmdeploy/pytorch/backends/default/rotary_embedding.py](lmdeploy/pytorch/backends/default/rotary_embedding.py)
- [lmdeploy/pytorch/backends/dlinfer/__init__.py](lmdeploy/pytorch/backends/dlinfer/__init__.py)
- [lmdeploy/pytorch/backends/dlinfer/linear.py](lmdeploy/pytorch/backends/dlinfer/linear.py)
- [lmdeploy/pytorch/backends/dlinfer/rotary_embedding.py](lmdeploy/pytorch/backends/dlinfer/rotary_embedding.py)
- [lmdeploy/pytorch/backends/gated_delta_rule.py](lmdeploy/pytorch/backends/gated_delta_rule.py)
- [lmdeploy/pytorch/backends/linear.py](lmdeploy/pytorch/backends/linear.py)
- [lmdeploy/pytorch/backends/rotary_embedding.py](lmdeploy/pytorch/backends/rotary_embedding.py)
- [lmdeploy/pytorch/backends/selector.py](lmdeploy/pytorch/backends/selector.py)
- [lmdeploy/pytorch/check_env/__init__.py](lmdeploy/pytorch/check_env/__init__.py)
- [lmdeploy/pytorch/check_env/transformers.py](lmdeploy/pytorch/check_env/transformers.py)
- [lmdeploy/pytorch/check_env/triton_custom_add.py](lmdeploy/pytorch/check_env/triton_custom_add.py)
- [lmdeploy/pytorch/configurations/gemma.py](lmdeploy/pytorch/configurations/gemma.py)
- [lmdeploy/pytorch/configurations/qwen3_5.py](lmdeploy/pytorch/configurations/qwen3_5.py)
- [lmdeploy/pytorch/configurations/qwen3_next.py](lmdeploy/pytorch/configurations/qwen3_next.py)
- [lmdeploy/pytorch/consts.py](lmdeploy/pytorch/consts.py)
- [lmdeploy/pytorch/kernels/cuda/apply_rotary_pos_emb.py](lmdeploy/pytorch/kernels/cuda/apply_rotary_pos_emb.py)
- [lmdeploy/pytorch/kernels/cuda/blocked_fp8_gemm_gluon.py](lmdeploy/pytorch/kernels/cuda/blocked_fp8_gemm_gluon.py)
- [lmdeploy/pytorch/kernels/cuda/blocked_gemm_fp8.py](lmdeploy/pytorch/kernels/cuda/blocked_gemm_fp8.py)
- [lmdeploy/pytorch/kernels/cuda/causal_conv1d.py](lmdeploy/pytorch/kernels/cuda/causal_conv1d.py)
- [lmdeploy/pytorch/kernels/cuda/fill_kv_cache.py](lmdeploy/pytorch/kernels/cuda/fill_kv_cache.py)
- [lmdeploy/pytorch/kernels/cuda/flashattention.py](lmdeploy/pytorch/kernels/cuda/flashattention.py)
- [lmdeploy/pytorch/kernels/cuda/flatten_kv_cache.py](lmdeploy/pytorch/kernels/cuda/flatten_kv_cache.py)
- [lmdeploy/pytorch/kernels/cuda/gated_delta_rule.py](lmdeploy/pytorch/kernels/cuda/gated_delta_rule.py)
- [lmdeploy/pytorch/kernels/cuda/pagedattention.py](lmdeploy/pytorch/kernels/cuda/pagedattention.py)
- [lmdeploy/pytorch/kernels/cuda/rms_norm.py](lmdeploy/pytorch/kernels/cuda/rms_norm.py)
- [lmdeploy/pytorch/kernels/cuda/sparse_index_topk.py](lmdeploy/pytorch/kernels/cuda/sparse_index_topk.py)
- [lmdeploy/pytorch/kernels/dispatcher.py](lmdeploy/pytorch/kernels/dispatcher.py)
- [lmdeploy/pytorch/models/gemma.py](lmdeploy/pytorch/models/gemma.py)
- [lmdeploy/pytorch/models/glm4_1v.py](lmdeploy/pytorch/models/glm4_1v.py)
- [lmdeploy/pytorch/models/llama4.py](lmdeploy/pytorch/models/llama4.py)
- [lmdeploy/pytorch/models/qwen2_5_vl.py](lmdeploy/pytorch/models/qwen2_5_vl.py)
- [lmdeploy/pytorch/models/qwen2_vl.py](lmdeploy/pytorch/models/qwen2_vl.py)
- [lmdeploy/pytorch/models/qwen3_5.py](lmdeploy/pytorch/models/qwen3_5.py)
- [lmdeploy/pytorch/models/qwen3_5_moe.py](lmdeploy/pytorch/models/qwen3_5_moe.py)
- [lmdeploy/pytorch/models/qwen3_next.py](lmdeploy/pytorch/models/qwen3_next.py)
- [lmdeploy/pytorch/models/utils/cudagraph.py](lmdeploy/pytorch/models/utils/cudagraph.py)
- [lmdeploy/pytorch/nn/__init__.py](lmdeploy/pytorch/nn/__init__.py)
- [lmdeploy/pytorch/nn/attention.py](lmdeploy/pytorch/nn/attention.py)
- [lmdeploy/pytorch/nn/gated_delta.py](lmdeploy/pytorch/nn/gated_delta.py)
- [lmdeploy/pytorch/nn/linear/base.py](lmdeploy/pytorch/nn/linear/base.py)
- [lmdeploy/pytorch/nn/linear/blocked_fp8.py](lmdeploy/pytorch/nn/linear/blocked_fp8.py)
- [lmdeploy/pytorch/nn/linear/default.py](lmdeploy/pytorch/nn/linear/default.py)
- [lmdeploy/pytorch/nn/rotary_embedding.py](lmdeploy/pytorch/nn/rotary_embedding.py)
- [lmdeploy/pytorch/strategies/ar_spec/__init__.py](lmdeploy/pytorch/strategies/ar_spec/__init__.py)
- [lmdeploy/pytorch/strategies/ar_spec/cudagraph.py](lmdeploy/pytorch/strategies/ar_spec/cudagraph.py)
- [lmdeploy/pytorch/tools/audit_dependency_versions.py](lmdeploy/pytorch/tools/audit_dependency_versions.py)
- [lmdeploy/pytorch/weight_loader/model_weight_loader.py](lmdeploy/pytorch/weight_loader/model_weight_loader.py)
- [tests/pytorch/kernel/test_apply_rotary.py](tests/pytorch/kernel/test_apply_rotary.py)
- [tests/pytorch/kernel/test_blocked_fp8_gemm_gluon.py](tests/pytorch/kernel/test_blocked_fp8_gemm_gluon.py)
- [tests/pytorch/kernel/test_causal_conv1d.py](tests/pytorch/kernel/test_causal_conv1d.py)
- [tests/pytorch/kernel/test_fa3_attention.py](tests/pytorch/kernel/test_fa3_attention.py)
- [tests/pytorch/kernel/test_fill_kv_cache.py](tests/pytorch/kernel/test_fill_kv_cache.py)
- [tests/pytorch/kernel/test_flash_attention.py](tests/pytorch/kernel/test_flash_attention.py)
- [tests/pytorch/kernel/test_flatten_kv_cache.py](tests/pytorch/kernel/test_flatten_kv_cache.py)
- [tests/pytorch/kernel/test_gated_delta_rule.py](tests/pytorch/kernel/test_gated_delta_rule.py)
- [tests/pytorch/kernel/test_gemm_fp8.py](tests/pytorch/kernel/test_gemm_fp8.py)
- [tests/pytorch/kernel/test_multinomial_sampling.py](tests/pytorch/kernel/test_multinomial_sampling.py)
- [tests/pytorch/kernel/test_paged_attention.py](tests/pytorch/kernel/test_paged_attention.py)
- [tests/pytorch/kernel/test_rms_norm.py](tests/pytorch/kernel/test_rms_norm.py)
- [tests/pytorch/nn/test_rotary_embedding.py](tests/pytorch/nn/test_rotary_embedding.py)
- [tests/pytorch/spec_decode/test_cudagraph_strategy.py](tests/pytorch/spec_decode/test_cudagraph_strategy.py)

</details>



This section details the design and implementation of the operator backends and kernel libraries in LMDeploy's PyTorch engine. It covers the pluggable backend abstraction, the CUDA operator backend, the Triton-based kernel libraries featuring various advanced operations (paged attention, flash attention, KV cache fill/flatten, RMSNorm, rotary embedding, FP8 blocked GEMM, gated delta rule), and the dlinfer backends optimized for Huawei Ascend NPUs. The main focus is on explaining the software abstractions, data flows, key classes and functions, and integration flow essential for extending or understanding inference operators in LMDeploy.

---

## 1. Pluggable Backend Abstraction

LMDeploy provides a pluggable backend abstraction for operator implementations to support multiple hardware targets and optimized kernels. This abstraction is primarily represented by the `DefaultOpsBackend` base class and backend selector utilities, as well as the pattern of `BuildSpec` to operator implementation classes.

- **Backend base and selector:**

  - The base for all operator backends is defined in `backends/base.py` (not shown fully here), providing interface definitions such as:
    - `build_op(spec: BuildSpec[ImplT], **kwargs) -> ImplT` for constructing operator implementations based on a specification.
    - `get_name()` returns the backend name.
    - Methods for managing cache backend instances and other extensibility points.

  - The backend selector (`backends/selector.py`) dynamically chooses the appropriate backend based on environment, device, and model configuration.

- **BuildSpec abstractions:**

  - Backend operators are defined through `BuildSpec` classes that carry configuration and parameters needed for operator construction. For example, attention operators have their own build specs describing parameters like `head_dim`, `scale`, `window_size`, etc.

  - The `build_op()` method dispatched on the backend class takes a `BuildSpec` instance and returns a concrete operator implementation.

This abstraction layer allows LMDeploy to cleanly separate the model logic from optimized kernel implementations for different target platforms, enabling easy extensions and fallback paths.

**Sources:**  
`lmdeploy/pytorch/backends/base.py` (referenced),  
`lmdeploy/pytorch/backends/selector.py (not shown, referenced)`

---

## 2. CUDA Operator Backend

The main high-performance backend for NVIDIA GPUs is the CUDA backend implemented under `lmdeploy.pytorch.backends.cuda.op_backend.CudaOpsBackend`, subclassing from `DefaultOpsBackend`.

### 2.1 Structure and Key Functions

- `CudaOpsBackend` overrides:
  - `get_name()` returns `"cuda"` as the backend identifier.
  - `get_cache_backend()` returns `CudaCacheBackend` for cache layouts and local CUDA primitives.
  - `build_op(spec: BuildSpec, enable_deterministic=False)` is the core method constructing operator implementations by matching the incoming `BuildSpec` type and importing corresponding CUDA kernel wrappers.

- The backend supports a wide variety of operator types with corresponding Triton or CUDA implementations:

  - Activation functions like SiLU (`SiluAndMulBuildSpec`)
  - Rotary embedding application
  - RMSNorm (including W8A8 quantized variants)
  - Attention variants including paged and v4 attention
  - FlashAttention kernels
  - MoE (Mixture of Experts) fused kernels
  - AWQ and blocked FP8 quantized linear layers
  - Gated delta rule kernels for specialized training updates
  - Key-Value cache fill/flatten kernels
  - Several utility and normalization operations

- For each spec type, the factory method imports the corresponding CUDA implementation class from respective submodules under the CUDA backend and returns the constructed operator.

### 2.2 Example: Building Attention operator

- For instance, if `spec` is of type `V4AttentionBuildSpec`, the method imports `TritonV4AttentionImpl` from submodule `.attention.v4` and returns an instance configured by the spec parameters.

- This modular construction pattern enables adding new operator implementations with minimal integration code.

### 2.3 Invocation and Integration Flow

- PyTorch engine or model layers construct build specs describing the operator parameters.

- The backend selector chooses `CudaOpsBackend` if CUDA is available and compatible.

- The `build_op()` method returns operator implementations which are then called to perform the actual computation during model inference.

This backend is the cornerstone of accelerated inference on NVIDIA GPUs, leveraging Triton-generated kernels and hand-optimized CUDA code.

**Sources:**  
`lmdeploy/pytorch/backends/cuda/op_backend.py:18-156`()

---

## 3. Triton Kernel Libraries

LMDeploy uses Triton to write highly efficient GPU kernels with a Pythonic interface. The Triton kernels power many CUDA backend operators in LMDeploy, covering specialized attention types, cache management, normalization, and more.

### 3.1 Paged Attention Kernel

- Implemented in `kernels/cuda/pagedattention.py`.

- Key features:
  - Implements split-K (paged) attention for handling large sequences efficiently.
  - Uses Triton's block-level parallel programming (e.g., `tl.program_id`, `tl.arange`) and advanced memory handling for high throughput.
  - Handles smart quantization policies (INT4, INT8, FP8, Turbo quant).
  - Supports optional ALiBi slopes for relative positional bias.
  - Employs shared memory to cache token blocks and accelerate dot-product computations.
  - Integrates mechanisms for sliding window attention, causal masking, logit soft capping, and dynamic sequence length.

- The main kernel `_fwd_grouped_split_kernel` performs per-block attention computation with tiled matrix multiplications and efficient reductions.

### 3.2 Flash Attention Kernel

- Implemented in `kernels/cuda/flashattention.py`.

- Provides a Triton kernel for FlashAttention with additional options:
  - Supports soft capping of attention logits.
  - Efficient load of key/value tensors with boundary checks.
  - Handles causal masking and sliding window constraints.
  - Tuned block sizes for key and value head dimensions for optimal GPU performance.
  
- The `_flash_prefill_fwd_kernel` is the core computation kernel showing elaborate management of cu_seqlens, strides, and shared memory optimizations.

### 3.3 KV Cache Fill and Flatten Kernels

- `kernels/cuda/fill_kv_cache.py` implements kernels to efficiently scatter key/value vectors into the cache indexed by step and batch, supporting quantized formats (INT4, INT8, FP8).

- These kernels enable high-performance processing of KV cache updates needed during decoder inference.

### 3.4 RMSNorm Kernel

- RMS normalization kernels are implemented under the CUDA backend via Triton to provide fast layer normalization with root mean square.

- Variants support quantized inputs/outputs.

### 3.5 Rotary Embedding Application Kernels

- Kernel for applying rotary embeddings to queries and keys is implemented with Triton support.

- These compute rotary positional encodings in a fused GPU kernel minimizing round-trips and intermediate allocations.

### 3.6 FP8 Blocked GEMM and Quantization Kernels

- Kernels such as `blocked_gemm_fp8.py` implement blocked FP8 quantization and GEMM for linear layers.

- Supports online quantization with scale computation, rounding, and CUDA graph aware launch.

- Includes compatibility for various FP8 formats and dynamic blocking.

### 3.7 Gated Delta Rule Kernel

- Specialized GPU kernel defined in `kernels/cuda/gated_delta_rule.py` implements the gated delta rule update mechanism.

- Uses TileLang macros to orchestrate shared memory staging, vectorized loads/stores, normalization, and warp shuffles for efficient gradient updates.

- This kernel supports some forms of in-device training or adaptation.

---

### 3.8 Data Flow Diagram: Triton Kernels within CUDA Backend

```mermaid
flowchart TD
  A[BuildSpec instance in PyTorch Layer] -->|build_op()| B[CudaOpsBackend.build_op()]

  B -->|spec type based dispatch| C{Operator Type}
  
  subgraph Triton Kernel Implementations
    C -->|PagedAttentionBuildSpec| D[pagedattention.py: _fwd_grouped_split_kernel]
    C -->|FlashAttentionBuildSpec| E[flashattention.py: _flash_prefill_fwd_kernel]
    C -->|FillKVCache BuildSpec| F[fill_kv_cache.py: _fill_indexed_key_cache_kernel]
    C -->|RMSNormBuildSpec| G[rms_norm.py: Triton RMSNorm Kernel]
    C -->|ApplyRotaryEmbBuildSpec| H[apply_rotary_pos_emb.py: Rotary Embedding Kernel]
    C -->|LinearBlockedF8BuildSpec| I[blocked_gemm_fp8.py: _quant_fp8_kernel + blocked_gemm_fp8]
    C -->|GatedDeltaRuleBuildSpec| J[gated_delta_rule.py: TileLang macros for state update]
  end

  subgraph CUDA Backend Operator Implementation
    D --> K1[Cuda kernel wrapper class]
    E --> K2[Cuda kernel wrapper class]
    F --> K3[Cuda kernel wrapper class]
    G --> K4[Cuda kernel wrapper class]
    H --> K5[Cuda kernel wrapper class]
    I --> K6[Cuda kernel wrapper class]
    J --> K7[Cuda kernel wrapper class]
  end

  K1 --> L[Called inside model forward]
  K2 --> L
  K3 --> L
  K4 --> L
  K5 --> L
  K6 --> L
  K7 --> L
```

This diagram illustrates how the high-level build specification from PyTorch layers routes through the CUDA backend operator builder and selects appropriate Triton kernel implementations wrapped in classes that expose usual PyTorch-style call signatures for seamless integration.

**Sources:**  
`lmdeploy/pytorch/backends/cuda/op_backend.py:18-156`(),  
`lmdeploy/pytorch/kernels/cuda/pagedattention.py:1-191`(),  
`lmdeploy/pytorch/kernels/cuda/flashattention.py:1-212`(),  
`lmdeploy/pytorch/kernels/cuda/fill_kv_cache.py:1-174`(),  
`lmdeploy/pytorch/kernels/cuda/blocked_gemm_fp8.py:1-204`(),  
`lmdeploy/pytorch/kernels/cuda/gated_delta_rule.py:1-159`()

---

## 4. Dlinfer Backends

LMDeploy also supports backends targeting Huawei Ascend NPUs, exposed under the `dlinfer` backend namespace (`lmdeploy.pytorch.backends.dlinfer`).

### 4.1 Rotary Embedding Implementation

- The rotary embedding implementations for dlinfer are defined in `backends/dlinfer/rotary_embedding.py`.

- These are PyTorch `nn.Module` subclasses implementing rotary embedding application using Ascend-friendly code paths.

- Classes include:
  - `DlinferRotaryEmbeddingImpl` - general rotary embedding.
  - `DlinferLlamaDynamicNTKScalingRotaryEmbedding` - Llama style with dynamic NTK scaling support.
  - `DlinferLlama3RotaryEmbeddingImpl` - Llama3 styled rotary embedding adjustments.
  - `DlinferYarnRotaryEmbeddingImpl` - Yarn style rotary embedding.

- The code computes cosine and sine components of rotary embeddings given position IDs and inverse frequencies, optimized for Ascend devices.

- There is a factory `_build_rotary_embedding` which selects the appropriate implementation based on the embedding type specification.

This mechanism parallels the CUDA backend's rotary embedding but targets Ascend NPU with different implementation strategies focusing on Ascend SDK compatibility.

### 4.2 Other Dlinfer Operator Backends

- Beyond rotary embedding, dlinfer backends provide implementations for linear layers and other standard operations adapted for Ascend hardware as separate backends and operators.

- These backend implementations are registered similarly and can be selected by LMDeploy runtime for inference on Ascend devices.

---

### 4.3 Integration Diagram: Operator Backends in LMDeploy PyTorch Engine

```mermaid
graph LR
  subgraph PyTorch Engine "lmdeploy.pytorch"
    ME[Model Layers & Operator BuildSpecs] --> BS[Backend Selector]
    BS --> CUDA[CUDA Backend (CudaOpsBackend) "backends/cuda/op_backend.py"]
    BS --> DLN[Dlinfer Backend "backends/dlinfer/*"]

    CUDA --> TritonKernels[Triton-based Kernels]
    DLN --> AscendKernels[Ascend (Dlinfer) Kernels]
  end

  subgraph Triton Kernels
    TPA[PagedAttention] --> CUDA
    TFA[FlashAttention] --> CUDA
    TKV[KV Cache Fill/Flatten] --> CUDA
    TRMS[RMSNorm] --> CUDA
    TROPE[Rotary Embeddings] --> CUDA
    TFP8[Blocked FP8 GEMM] --> CUDA
    TGDR[Gated Delta Rule] --> CUDA
  end

  subgraph Dlinfer Backends
    DROPE[Rotary Embedding Implementations] --> DLN
    DLINEAR[Linear, Norm, Other Ops] --> DLN
  end
```

In this architecture overview:

- The PyTorch engine constructs operator build specifications during model forward.

- The backend selector chooses the appropriate backend on device/environment.

- The CUDA backend composes operators from Triton kernel implementations to deliver high-performance execution on NVIDIA GPUs.

- The dlinfer backend provides operators optimized for Huawei Ascend NPUs.

**Sources:**  
`lmdeploy/pytorch/backends/cuda/op_backend.py:18-156`(),  
`lmdeploy/pytorch/backends/dlinfer/rotary_embedding.py:1-182`(),  
`lmdeploy/pytorch/backends/selector.py`(referenced)

---

## 5. Summary Table of Key Operator Kernel Modules and Their Functionalities

| Module Path                            | Key Kernel(s) / Classes                         | Purpose / Description                                   |
|--------------------------------------|------------------------------------------------|---------------------------------------------------------|
| `backends/cuda/op_backend.py`        | `CudaOpsBackend`                                | Main CUDA operator backend factory with operator builders for Triton kernels  |
| `kernels/cuda/pagedattention.py`     | `_fwd_grouped_split_kernel`                     | Split-K paged attention kernel with windowing and quant support                |
| `kernels/cuda/flashattention.py`     | `_flash_prefill_fwd_kernel`                      | Flash attention kernel with soft capping and causal masking                    |
| `kernels/cuda/fill_kv_cache.py`      | `_fill_indexed_key_cache_kernel`, `_fill_kv_cache_kernel` | Kernels to scatter pre-quantized keys/values into KV cache                     |
| `kernels/cuda/blocked_gemm_fp8.py`   | `_quant_fp8_kernel`, `blocked_gemm_fp8`         | Blocked FP8 quantization and GEMM kernel for linear layers                    |
| `kernels/cuda/gated_delta_rule.py`   | TileLang macros and `_shfl_sync` functionality  | Gated delta rule kernel for in-device state update                             |
| `backends/dlinfer/rotary_embedding.py` | `DlinferRotaryEmbeddingImpl` and variants       | Ascend-optimized rotary embedding operator implementations                    |

---

# Concluding Remarks

LMDeploy’s operator backends embody a clean separation between model-level logic and hardware-optimized kernel implementations. The pluggable backend abstraction enables seamless deployment across multiple hardware targets. The CUDA backend leverages Triton kernels for state-of-the-art fast attention, quantization, and normalization operations. Meanwhile, the dlinfer backend extends inference capability to Huawei Ascend NPUs with tailored operator implementations.

Understanding these backends and kernels provides necessary insight for optimizing inference performance, extending LMDeploy to new devices, or debugging core operator functionalities.

---

# References and Sources

- `lmdeploy/pytorch/backends/cuda/op_backend.py:1-156`  
- `lmdeploy/pytorch/kernels/cuda/pagedattention.py:1-191`  
- `lmdeploy/pytorch/kernels/cuda/flashattention.py:1-212`  
- `lmdeploy/pytorch/kernels/cuda/fill_kv_cache.py:1-174`  
- `lmdeploy/pytorch/kernels/cuda/blocked_gemm_fp8.py:1-204`  
- `lmdeploy/pytorch/kernels/cuda/gated_delta_rule.py:1-159`  
- `lmdeploy/pytorch/backends/dlinfer/rotary_embedding.py:1-182`  
- `lmdeploy/pytorch/backends/base.py` (referenced)  
- `lmdeploy/pytorch/backends/selector.py` (referenced)

---

