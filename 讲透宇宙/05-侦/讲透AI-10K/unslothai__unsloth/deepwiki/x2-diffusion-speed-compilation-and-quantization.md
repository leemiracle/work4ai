<!-- source: DeepWiki mcp.deepwiki.com · repo unslothai/unsloth · extra page Diffusion Speed, Compilation and Quantization · fetched 2026-11-19 -->

# Diffusion Speed, Compilation and Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/build_ltx25_te_int8_convrot.py](scripts/build_ltx25_te_int8_convrot.py)
- [scripts/build_prequant_checkpoint.py](scripts/build_prequant_checkpoint.py)
- [scripts/build_te_int8_convrot_checkpoint.py](scripts/build_te_int8_convrot_checkpoint.py)
- [scripts/convert_prequant_to_safetensors.py](scripts/convert_prequant_to_safetensors.py)
- [studio/backend/core/_torchao_stub.py](studio/backend/core/_torchao_stub.py)
- [studio/backend/core/inference/diffusion_attention.py](studio/backend/core/inference/diffusion_attention.py)
- [studio/backend/core/inference/diffusion_block_graph.py](studio/backend/core/inference/diffusion_block_graph.py)
- [studio/backend/core/inference/diffusion_cfg_batch.py](studio/backend/core/inference/diffusion_cfg_batch.py)
- [studio/backend/core/inference/diffusion_cfg_pair.py](studio/backend/core/inference/diffusion_cfg_pair.py)
- [studio/backend/core/inference/diffusion_compile_cache.py](studio/backend/core/inference/diffusion_compile_cache.py)
- [studio/backend/core/inference/diffusion_compile_config.py](studio/backend/core/inference/diffusion_compile_config.py)
- [studio/backend/core/inference/diffusion_cuda_graph.py](studio/backend/core/inference/diffusion_cuda_graph.py)
- [studio/backend/core/inference/diffusion_fp8_unit_scale.py](studio/backend/core/inference/diffusion_fp8_unit_scale.py)
- [studio/backend/core/inference/diffusion_int8_gemv.py](studio/backend/core/inference/diffusion_int8_gemv.py)
- [studio/backend/core/inference/diffusion_measured_peaks.py](studio/backend/core/inference/diffusion_measured_peaks.py)
- [studio/backend/core/inference/diffusion_multistage.py](studio/backend/core/inference/diffusion_multistage.py)
- [studio/backend/core/inference/diffusion_nvfp4_act_quant.py](studio/backend/core/inference/diffusion_nvfp4_act_quant.py)
- [studio/backend/core/inference/diffusion_precision.py](studio/backend/core/inference/diffusion_precision.py)
- [studio/backend/core/inference/diffusion_prequant.py](studio/backend/core/inference/diffusion_prequant.py)
- [studio/backend/core/inference/diffusion_preview.py](studio/backend/core/inference/diffusion_preview.py)
- [studio/backend/core/inference/diffusion_qwenimage21_math.py](studio/backend/core/inference/diffusion_qwenimage21_math.py)
- [studio/backend/core/inference/diffusion_speed.py](studio/backend/core/inference/diffusion_speed.py)
- [studio/backend/core/inference/diffusion_stable_arena.py](studio/backend/core/inference/diffusion_stable_arena.py)
- [studio/backend/core/inference/diffusion_te_prequant.py](studio/backend/core/inference/diffusion_te_prequant.py)
- [studio/backend/core/inference/diffusion_te_release.py](studio/backend/core/inference/diffusion_te_release.py)
- [studio/backend/core/inference/diffusion_transformer_quant.py](studio/backend/core/inference/diffusion_transformer_quant.py)
- [studio/backend/core/inference/diffusion_vae_attn_chunked.py](studio/backend/core/inference/diffusion_vae_attn_chunked.py)
- [studio/backend/core/inference/family_profile.py](studio/backend/core/inference/family_profile.py)
- [studio/backend/core/inference/nvfp4_gate_record.json](studio/backend/core/inference/nvfp4_gate_record.json)
- [studio/backend/core/inference/prequant_safetensors.py](studio/backend/core/inference/prequant_safetensors.py)
- [studio/backend/core/inference/video_stream_residency.py](studio/backend/core/inference/video_stream_residency.py)
- [studio/backend/hub/services/datasets/cache_inventory.py](studio/backend/hub/services/datasets/cache_inventory.py)
- [studio/backend/hub/services/models/companion_cleanup.py](studio/backend/hub/services/models/companion_cleanup.py)
- [studio/backend/hub/tests/test_companion_assets.py](studio/backend/hub/tests/test_companion_assets.py)
- [studio/backend/hub/tests/test_dataset_services.py](studio/backend/hub/tests/test_dataset_services.py)
- [studio/backend/hub/utils/companion_assets.py](studio/backend/hub/utils/companion_assets.py)
- [studio/backend/tests/fixtures/diffusion_autoopt_parity.json](studio/backend/tests/fixtures/diffusion_autoopt_parity.json)
- [studio/backend/tests/fixtures/diffusion_family_data_freeze.json](studio/backend/tests/fixtures/diffusion_family_data_freeze.json)
- [studio/backend/tests/test_build_prequant_checkpoint.py](studio/backend/tests/test_build_prequant_checkpoint.py)
- [studio/backend/tests/test_detection_sets_from_source.py](studio/backend/tests/test_detection_sets_from_source.py)
- [studio/backend/tests/test_dgx_spark_diffusion_memory.py](studio/backend/tests/test_dgx_spark_diffusion_memory.py)
- [studio/backend/tests/test_diffusers_prewarm.py](studio/backend/tests/test_diffusers_prewarm.py)
- [studio/backend/tests/test_diffusion_attention.py](studio/backend/tests/test_diffusion_attention.py)
- [studio/backend/tests/test_diffusion_attention_install.py](studio/backend/tests/test_diffusion_attention_install.py)
- [studio/backend/tests/test_diffusion_attention_rocm_flash.py](studio/backend/tests/test_diffusion_attention_rocm_flash.py)
- [studio/backend/tests/test_diffusion_attention_sage_gate.py](studio/backend/tests/test_diffusion_attention_sage_gate.py)
- [studio/backend/tests/test_diffusion_attention_sage_probe.py](studio/backend/tests/test_diffusion_attention_sage_probe.py)
- [studio/backend/tests/test_diffusion_block_graph.py](studio/backend/tests/test_diffusion_block_graph.py)
- [studio/backend/tests/test_diffusion_cache_tag_contexts.py](studio/backend/tests/test_diffusion_cache_tag_contexts.py)
- [studio/backend/tests/test_diffusion_cache_tag_order.py](studio/backend/tests/test_diffusion_cache_tag_order.py)
- [studio/backend/tests/test_diffusion_cfg_batch.py](studio/backend/tests/test_diffusion_cfg_batch.py)
- [studio/backend/tests/test_diffusion_cfg_batch_compiled.py](studio/backend/tests/test_diffusion_cfg_batch_compiled.py)
- [studio/backend/tests/test_diffusion_cfg_batch_policy.py](studio/backend/tests/test_diffusion_cfg_batch_policy.py)
- [studio/backend/tests/test_diffusion_cfg_pair.py](studio/backend/tests/test_diffusion_cfg_pair.py)
- [studio/backend/tests/test_diffusion_compile_cache.py](studio/backend/tests/test_diffusion_compile_cache.py)
- [studio/backend/tests/test_diffusion_compile_cache_variant.py](studio/backend/tests/test_diffusion_compile_cache_variant.py)
- [studio/backend/tests/test_diffusion_cuda_graph.py](studio/backend/tests/test_diffusion_cuda_graph.py)
- [studio/backend/tests/test_diffusion_family_data_freeze.py](studio/backend/tests/test_diffusion_family_data_freeze.py)
- [studio/backend/tests/test_diffusion_fp8_unit_scale.py](studio/backend/tests/test_diffusion_fp8_unit_scale.py)
- [studio/backend/tests/test_diffusion_memory_vram_budget.py](studio/backend/tests/test_diffusion_memory_vram_budget.py)
- [studio/backend/tests/test_diffusion_multistage.py](studio/backend/tests/test_diffusion_multistage.py)
- [studio/backend/tests/test_diffusion_nvfp4_act_quant.py](studio/backend/tests/test_diffusion_nvfp4_act_quant.py)
- [studio/backend/tests/test_diffusion_nvfp4_gate.py](studio/backend/tests/test_diffusion_nvfp4_gate.py)
- [studio/backend/tests/test_diffusion_offload_cuda_graph.py](studio/backend/tests/test_diffusion_offload_cuda_graph.py)
- [studio/backend/tests/test_diffusion_offload_keep_cpu.py](studio/backend/tests/test_diffusion_offload_keep_cpu.py)
- [studio/backend/tests/test_diffusion_offload_step_graphs.py](studio/backend/tests/test_diffusion_offload_step_graphs.py)
- [studio/backend/tests/test_diffusion_phase_peaks.py](studio/backend/tests/test_diffusion_phase_peaks.py)
- [studio/backend/tests/test_diffusion_precision.py](studio/backend/tests/test_diffusion_precision.py)
- [studio/backend/tests/test_diffusion_predownload_guard_platforms.py](studio/backend/tests/test_diffusion_predownload_guard_platforms.py)
- [studio/backend/tests/test_diffusion_prequant.py](studio/backend/tests/test_diffusion_prequant.py)
- [studio/backend/tests/test_diffusion_prequant_cache_compile_key.py](studio/backend/tests/test_diffusion_prequant_cache_compile_key.py)
- [studio/backend/tests/test_diffusion_preview.py](studio/backend/tests/test_diffusion_preview.py)
- [studio/backend/tests/test_diffusion_qwenimage21_graph.py](studio/backend/tests/test_diffusion_qwenimage21_graph.py)
- [studio/backend/tests/test_diffusion_qwenimage21_math.py](studio/backend/tests/test_diffusion_qwenimage21_math.py)
- [studio/backend/tests/test_diffusion_qwenimage_mod_int8.py](studio/backend/tests/test_diffusion_qwenimage_mod_int8.py)
- [studio/backend/tests/test_diffusion_qwenimage_text_int8.py](studio/backend/tests/test_diffusion_qwenimage_text_int8.py)
- [studio/backend/tests/test_diffusion_reduction_filter_arch.py](studio/backend/tests/test_diffusion_reduction_filter_arch.py)
- [studio/backend/tests/test_diffusion_reduction_rblock.py](studio/backend/tests/test_diffusion_reduction_rblock.py)
- [studio/backend/tests/test_diffusion_speed.py](studio/backend/tests/test_diffusion_speed.py)
- [studio/backend/tests/test_diffusion_te_int8_convrot.py](studio/backend/tests/test_diffusion_te_int8_convrot.py)
- [studio/backend/tests/test_diffusion_te_prequant.py](studio/backend/tests/test_diffusion_te_prequant.py)
- [studio/backend/tests/test_diffusion_te_release.py](studio/backend/tests/test_diffusion_te_release.py)
- [studio/backend/tests/test_diffusion_transformer_quant.py](studio/backend/tests/test_diffusion_transformer_quant.py)
- [studio/backend/tests/test_diffusion_vae_attn_chunked.py](studio/backend/tests/test_diffusion_vae_attn_chunked.py)
- [studio/backend/tests/test_nvfp4_diffusion_flag.py](studio/backend/tests/test_nvfp4_diffusion_flag.py)
- [studio/backend/tests/test_prequant_native.py](studio/backend/tests/test_prequant_native.py)
- [studio/backend/tests/test_prequant_prefer_cached_pickle.py](studio/backend/tests/test_prequant_prefer_cached_pickle.py)
- [studio/backend/tests/test_prequant_safetensors.py](studio/backend/tests/test_prequant_safetensors.py)
- [studio/backend/tests/test_sandbox_upload_link_race.py](studio/backend/tests/test_sandbox_upload_link_race.py)
- [studio/backend/tests/test_torchao_fqn_alias.py](studio/backend/tests/test_torchao_fqn_alias.py)
- [studio/backend/tests/test_video_prequant.py](studio/backend/tests/test_video_prequant.py)
- [studio/backend/tests/test_video_prequant_safetensors_twins.py](studio/backend/tests/test_video_prequant_safetensors_twins.py)
- [studio/backend/tests/test_video_routes.py](studio/backend/tests/test_video_routes.py)
- [studio/backend/tests/test_video_stream_residency.py](studio/backend/tests/test_video_stream_residency.py)
- [studio/backend/tests/test_video_wan_hosted_prequant.py](studio/backend/tests/test_video_wan_hosted_prequant.py)
- [studio/backend/tests/test_warm_start_gate.py](studio/backend/tests/test_warm_start_gate.py)
- [studio/backend/tests/test_xformers_stub_diffusion_parity.py](studio/backend/tests/test_xformers_stub_diffusion_parity.py)
- [studio/backend/tests/test_xformers_torch_requirement.py](studio/backend/tests/test_xformers_torch_requirement.py)
- [studio/backend/utils/first_response_gate.py](studio/backend/utils/first_response_gate.py)
- [studio/backend/utils/torch_warmup.py](studio/backend/utils/torch_warmup.py)
- [studio/frontend/tests/hub-companion-prefetch.test.ts](studio/frontend/tests/hub-companion-prefetch.test.ts)

</details>



## Purpose and Scope
This document covers the technical implementation of Unsloth's diffusion optimization engine (Section 9.8.2). It details the `diffusion_speed` auto-optimization profiles (`off`, `eager`, `default`, `max`), the `torch.compile` caching mechanism (`diffusion_compile_cache.py`), static CUDA and block-level graph capture (`diffusion_cuda_graph.py`), multi-backend attention routing (`diffusion_attention.py`), prequantized transformer checkpoints (`diffusion_prequant.py`), text-encoder pre-casting (`diffusion_te_prequant.py`), and TorchAO-backed quantization schemes (`diffusion_transformer_quant.py`).

---

## 1. `diffusion_speed` Auto-Optimization & Runtime Flags
The `diffusion_speed` module provides process-wide optimization modes to balance throughput and fidelity [studio/backend/core/inference/diffusion_speed.py:4-5](). 

### Speed Modes
Four discrete operating modes are defined:
*   `off` (`SPEED_OFF`): Executes pure eager mode with default hardware flags [studio/backend/core/inference/diffusion_speed.py:23]().
*   `eager` (`SPEED_EAGER`): Retains eager execution while enabling minimal baseline speedups [studio/backend/core/inference/diffusion_speed.py:24]().
*   `default` (`SPEED_DEFAULT`): Enables standard graph/kernel optimizations tailored for the active model family [studio/backend/core/inference/diffusion_speed.py:25]().
*   `max` (`SPEED_MAX`): Engages aggressive compilation, custom Triton kernels, and block-level CUDA graphs [studio/backend/core/inference/diffusion_speed.py:26]().

### Context Managers and State Management
Process-wide variables such as cuDNN benchmarking and TensorFloat-32 (TF32) precision modes are manipulated via thread-safe context managers:
*   `fp16_accumulation_scope`: Forces or restricts `allow_fp16_accumulation` within math operations `[studio/backend/core/inference/diffusion_speed.py:71-91]()`.
*   `cudnn_benchmark_scope`: Toggles `torch.backends.cudnn.benchmark` dynamically per inference run `[studio/backend/core/inference/diffusion_speed.py:114-135]()`.
*   `snapshot_backend_flags`: Captures existing backend configurations prior to execution to ensure safe teardown and state restoration upon model unload `[studio/backend/core/inference/diffusion_speed.py:151-174]()`.

```mermaid
graph TD
    A["User Request"] --> B["normalize_speed_mode()"]
    B --> C{Mode Selection}
    C -->|off| D[SPEED_OFF]
    C -->|eager| E[SPEED_EAGER]
    C -->|default| F[SPEED_DEFAULT]
    C -->|max| G[SPEED_MAX]
    
    F --> H["snapshot_backend_flags()"]
    G --> H
    H --> I["cudnn_benchmark_scope()"]
    H --> J["fp16_accumulation_scope()"]
    I --> K["apply_speed_optims()"]
    J --> K

    style A fill:#fff,stroke:#000,stroke-width:1px
    style K fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [studio/backend/core/inference/diffusion_speed.py:23-174]()*

---

## 2. `torch.compile` Mega-Cache & Compilation Pipeline
To eliminate redundant compilation overhead across restarts and parameter configurations, Unsloth implements a content-addressed mega-cache in `diffusion_compile_cache.py`.

### Cache Architecture and Manifests
*   **Environment Fingerprinting**: `environment_fingerprint()` hashes PyTorch, Triton, Diffusers versions, and hardware targets to invalidate stale graphs when dependencies change [studio/backend/core/inference/diffusion_compile_cache.py:185-187]().
*   **Content-Addressed Bundles**: Compiled artifacts are written to isolated bundle files (`bundle-*.bin`) using truncated content hashes [studio/backend/core/inference/diffusion_compile_cache.py:55-57]().
*   **Manifest Validation**: Each cache entry is governed by a `manifest.json` file that acts as an atomic commit marker over the bundle files [studio/backend/core/inference/diffusion_compile_cache.py:36-43]().
*   **Eviction Policies**: Built with a size budget (`UNSLOTH_DIFFUSION_COMPILE_CACHE_MAX_GB`, defaulting to 20 GB) protected by grace periods (`_EVICT_GRACE_SECONDS`) to prevent concurrent worker eviction [studio/backend/core/inference/diffusion_compile_cache.py:27-49]().

```mermaid
graph TD
    A["Denoiser Compile Request"] --> B["environment_fingerprint()"]
    B --> C["Compute Digest Hash"]
    C --> D{"Cache Hit in Root?"}
    D -->|Yes| E["Read manifest.json"]
    E --> F["Load bundle-*.bin"]
    D -->|No| G["Execute torch.compile()"]
    G --> H["Write Temporary Bundle .tmp"]
    H --> I["Atomic Commit manifest.json"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [studio/backend/core/inference/diffusion_compile_cache.py:25-187]()*

---

## 3. CUDA Graphs and Block-Level Graph Execution
The `diffusion_cuda_graph.py` module manages static-buffer CUDA graph recording and replay for diffusion denoiser forward passes.

### Control Flags and Safety Interlocks
*   **Master Controls**: `UNSLOTH_DIFFUSION_CUDA_GRAPHS` acts as the primary kill switch (`=0` disables all graphs) [studio/backend/core/inference/diffusion_cuda_graph.py:36-38]().
*   **Offloading Interlocks**: `OFFLOAD_CUDA_GRAPH_ENV` prevents whole-step graph capture when weights are actively streamed from CPU to GPU, avoiding address translation faults [studio/backend/core/inference/diffusion_cuda_graph.py:39-50]().
*   **Exclusive Capture Locking**: `_CAPTURE_LOCK` and thread-local state (`_ThreadGateState`) ensure that CUDA stream captures remain mutually exclusive, dropping to eager execution if concurrent threads issue uncoordinated synchronizations [studio/backend/core/inference/diffusion_cuda_graph.py:141-156]().

```mermaid
graph TD
    A["Denoiser Forward Call"] --> B{"cuda_graph_disabled()?"}
    B -->|Yes| C["Execute Eager Forward"]
    B -->|No| D["Acquire _CAPTURE_LOCK"]
    D --> E{"Graph Recorded for Shape?"}
    E -->|Yes| F["Replay Static CUDA Graph"]
    E -->|No| G["Warmup Iterations (WARMUP_ITERS)"]
    G --> H["Record CUDA Graph Capture"]
    H --> I["Store in Instance __dict__"]
    I --> F

    style A fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [studio/backend/core/inference/diffusion_cuda_graph.py:36-162]()*

---

## 4. Attention Backend Dispatch System
Unsloth's attention dispatcher (`diffusion_attention.py`) routes attention workloads across multiple hardware-accelerated backends depending on the active device and user preference.

### Backend Aliases and Auto-Routing
Supported backends include `native` (SDPA), `cudnn` (`_native_cudnn`), `flash` (`flash`), `flash3` (`_flash_3_hub`), `flash4` (`flash_4_hub`), `sage`, `xformers`, and `aiter` [studio/backend/core/inference/diffusion_attention.py:22-33]().
*   **Normalization**: `normalize_attention_backend()` maps user strings to internal diffusers dispatcher names, raising a `ValueError` for unsupported strings [studio/backend/core/inference/diffusion_attention.py:37-49]().
*   **Architecture Capability Gating**: `_ARCH_CAPABILITY` restricts specialized kernels to their intended microarchitectures (e.g., Hopper `SM90` for Flash-3) [studio/backend/core/inference/diffusion_attention.py:53-59](). If a card falls outside the capability range, execution falls back automatically to native SDPA without throwing fatal errors [studio/backend/core/inference/diffusion_attention.py:73-84]().

```mermaid
graph TD
    A["Attention Request string"] --> B["normalize_attention_backend()"]
    B --> C{"Check _ARCH_CAPABILITY"}
    C -->|Unsupported| D["Fallback to ATTN_NATIVE"]
    C -->|Supported| E{"Backend Type"}
    E -->|cudnn| F["_native_cudnn (NVIDIA cuDNN)"]
    E -->|flash / flash3| G["Flash Attention Hub Kernels"]
    E -->|xformers| H["xFormers Memory-Efficient Attention"]
    E -->|native| I["PyTorch SDPA Native Engine"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [studio/backend/core/inference/diffusion_attention.py:18-84]()*

---

## 5. Prequantized Checkpoints and Safe Unpickling
The `diffusion_prequant.py` module handles the loading of pre-quantized transformer state dictionaries while mitigating arbitrary code execution risks during unpickling.

### Security and Format Versioning
*   **Safe Globals Allowlist**: `_PREQUANT_SAFE_GLOBALS` enumerates valid quantization tensor classes and layouts (such as `AffineQuantizedTensor`, `Float8Tensor`, and `LinearActivationQuantizedTensor`) permitted during checkpoint unpickling [studio/backend/core/inference/diffusion_prequant.py:64-90]().
*   **Format Tags**: Checkpoints stamp format headers (`PREQUANT_FORMAT`, `PREQUANT_FORMAT_ROTATED`, `PREQUANT_FORMAT_POLICY`) to reject incompatible artifact versions prior to operator execution [studio/backend/core/inference/diffusion_prequant.py:20-28]().

```mermaid
graph TD
    A["Load Checkpoint Path"] --> B["Open with weights_only = True"]
    B --> C["Verify _PREQUANT_SAFE_GLOBALS Allowlist"]
    C --> D{"Registered Globals Match?"}
    D -->|No| E["Refuse Load & Fallback to Dense"]
    D -->|Yes| F["Inspect Format Tag (v1/v2/v3)"]
    F --> G["Instantiate Quantized State Dict"]
    G --> H["Assign Weights to Transformer Skeleton"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [studio/backend/core/inference/diffusion_prequant.py:20-104]()*

---

## 6. Text-Encoder Prequantization Pipeline
Large-scale diffusion models utilize heavyweight text encoders (e.g., Mistral-24B, Gemma3-12B, Qwen2.5-VL) whose raw downloads exceed tens of gigabytes. The `diffusion_te_prequant.py` module optimizes this startup bottleneck.

### Layerwise Storage Casts
Instead of downloading unquantized weights and casting them on the fly, `diffusion_te_prequant.py` loads pre-cast FP8 or INT8 ConvRot safetensors directly:
*   **Meta-Initialization**: The encoder skeleton is initialized on meta devices.
*   **Direct Assignment**: `load_state_dict(assign=True)` populates weights without intermediate memory inflation [studio/backend/core/inference/diffusion_te_prequant.py:11-14]().
*   **Equivalence Mapping**: `TE_INT8_CONVROT_FILES` maps families like `flux.2-dev`, `qwen-image`, and `hidream-i1` to their pre-quantized counterpart safetensors on the HuggingFace Hub [studio/backend/core/inference/diffusion_te_prequant.py:57-140]().

```mermaid
graph TD
    A["Text Encoder Initialization"] --> B{"Pre-cast Checkpoint Available?"}
    B -->|No| C["Download Dense HF Model"]
    C -->- D["Layerwise In-Place Cast (CPU/GPU)"]
    B -->|Yes| E["Meta-Initialize Encoder Skeleton"]
    E --> F["Load precast FP8 / INT8 ConvRot Safetensors"]
    F --> G["Apply Runtime Upcast Hooks"]
    D --> H["Ready Text Encoder"]
    G --> H

    style A fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [studio/backend/core/inference/diffusion_te_prequant.py:4-24]()*

---

## 7. NVFP4, FP8, and INT8 Quantization Schemes (TorchAO Integration)
Quantization logic for diffusion transformers is implemented in `diffusion_transformer_quant.py`, leveraging TorchAO backend primitives.

### Quantization Modes
*   **Supported Schemes**: `int8`, `fp8`, `nvfp4`, and `mxfp8` (`TQ_SCHEMES`) [studio/backend/core/inference/diffusion_transformer_quant.py:34-39]().
*   **Granularity Rules**: FP8 quantization enforces per-row granularity (`FP8_GRANULARITY = "per_row"`) to preserve numerical stability across outlier-heavy DiT activations [studio/backend/core/inference/diffusion_transformer_quant.py:45-46]().
*   **Exclusions**: Timestep embeddings, modulation layers (`_INT8_EXCLUDE_NAME_TOKENS`), and small feature dimensions (`DEFAULT_MIN_LINEAR_FEATURES = 512`) are explicitly excluded from strict int8 activation quantization to prevent degradation in visual fidelity [studio/backend/core/inference/diffusion_transformer_quant.py:51-65]().

```mermaid
graph TD
    A["DiT Transformer Model"] --> B["Select Quantization Scheme (int8/fp8/nvfp4/mxfp8)"]
    B --> C{"Check Granularity & Exclusions"}
    C -->|Modulation / Norm Layers| D["Keep BF16 / FP32 Precision"]
    C -->|Linear Feature > 512| E["Apply TorchAO Quantization Workflow"]
    E --> F["Per-Row Scaling & Activation Bounds"]
    F --> G["Compiled Quantized DiT Block"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [studio/backend/core/inference/diffusion_transformer_quant.py:34-73]()*

---

