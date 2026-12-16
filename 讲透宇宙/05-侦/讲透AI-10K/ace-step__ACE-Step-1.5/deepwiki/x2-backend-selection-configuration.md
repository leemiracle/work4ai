<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step-1.5 · extra page Backend Selection & Configuration · fetched 2026-11-19 -->

# Backend Selection & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/core/generation/handler/memory_utils.py](acestep/core/generation/handler/memory_utils.py)
- [acestep/core/generation/handler/mlx_dit_init.py](acestep/core/generation/handler/mlx_dit_init.py)
- [acestep/core/generation/handler/mlx_dit_init_test.py](acestep/core/generation/handler/mlx_dit_init_test.py)
- [acestep/core/generation/handler/mlx_vae_decode_native.py](acestep/core/generation/handler/mlx_vae_decode_native.py)
- [acestep/core/generation/handler/mlx_vae_encode_native.py](acestep/core/generation/handler/mlx_vae_encode_native.py)
- [acestep/core/generation/handler/mlx_vae_init.py](acestep/core/generation/handler/mlx_vae_init.py)
- [acestep/core/generation/handler/mlx_vae_init_test.py](acestep/core/generation/handler/mlx_vae_init_test.py)
- [acestep/core/generation/handler/mlx_vae_native_test.py](acestep/core/generation/handler/mlx_vae_native_test.py)
- [acestep/gpu_config.py](acestep/gpu_config.py)
- [acestep/launcher_compat_test.py](acestep/launcher_compat_test.py)
- [acestep/launcher_legacy_torch_fix_test.py](acestep/launcher_legacy_torch_fix_test.py)
- [acestep/models/mlx/__init__.py](acestep/models/mlx/__init__.py)
- [acestep/models/mlx/dit_convert.py](acestep/models/mlx/dit_convert.py)
- [acestep/models/mlx/dit_model.py](acestep/models/mlx/dit_model.py)
- [acestep/models/mlx/dit_model_static_buffers_test.py](acestep/models/mlx/dit_model_static_buffers_test.py)
- [acestep/models/mlx/vae_convert.py](acestep/models/mlx/vae_convert.py)
- [acestep/models/mlx/vae_model.py](acestep/models/mlx/vae_model.py)
- [acestep/ui/gradio/events/generation/service_init.py](acestep/ui/gradio/events/generation/service_init.py)
- [acestep/ui/gradio/events/generation/service_init_test.py](acestep/ui/gradio/events/generation/service_init_test.py)
- [start_api_server.bat](start_api_server.bat)
- [start_api_server.sh](start_api_server.sh)
- [start_api_server_macos.sh](start_api_server_macos.sh)
- [start_gradio_ui.bat](start_gradio_ui.bat)
- [start_gradio_ui.sh](start_gradio_ui.sh)
- [start_gradio_ui_macos.sh](start_gradio_ui_macos.sh)

</details>



## Purpose and Scope

This page documents how ACE-Step v1.5 selects and configures inference backends for both the Language Model (5Hz LM) and DiT model components. The system supports a hybrid architecture where the LM acts as a planner and the DiT performs audio synthesis. Backend selection is performed dynamically during service initialization based on hardware platform, available VRAM, and user-specified parameters.

For detailed information about the nano-vllm backend architecture, see [nano-vllm Architecture (3.5.1)](). For general inference system overview, see [Inference Backends (3.5)]().

---

## Backend Types

ACE-Step v1.5 provides three distinct inference backends for the Language Model and two execution paths for the DiT model:

### Language Model Backends

| Backend | Name | Platform Support | Key Features |
|---------|------|-----------------|--------------|
| `vllm` | nano-vllm | CUDA, ROCm | Paged KV cache, CUDA graphs, high throughput |
| `pt` | PyTorch | All platforms | Universal fallback, standard autoregressive generation |
| `mlx` | MLX | Apple Silicon (MPS) | Native Metal acceleration, unified memory |

**Sources:** [acestep/gpu_config.py:41-41]()

### DiT Model Execution Paths

| Path | Platform Support | Implementation |
|------|-----------------|----------------|
| PyTorch | All platforms | Standard `torch.nn.Module` with optional `torch.compile` |
| MLX DiT | Apple Silicon (MPS/CPU) | Native MLX acceleration via `MlxDitInitMixin` |

**Sources:** [acestep/ui/gradio/events/generation/service_init.py:127-133](), [acestep/core/generation/handler/mlx_dit_init.py:40-40]()

---

## Backend Selection Logic

### Language Model Backend Selection

The `LLMHandler.initialize` method orchestrates backend selection. It uses a priority-based fallback chain that prioritizes hardware-specific acceleration (vLLM for NVIDIA/AMD, MLX for Apple) before falling back to standard PyTorch.

**Natural Language Space to Code Entity Space: LM Selection**

```mermaid
graph TD
    "User_Request" -- "backend_param" --> "LLMHandler.initialize()"
    "LLMHandler.initialize()" -- "Check_Platform" --> "gpu_config.resolve_lm_backend()"
    
    subgraph "Backend_Resolution_Logic"
        "resolve_lm_backend()" -- "is_mps_platform()" --> "MLX_Path"
        "resolve_lm_backend()" -- "is_cuda_available()" --> "VLLM_Path"
        "VLLM_Path" -- "VRAM_Check" --> "VRAM_SAFE_FREE_GB"
    end

    "MLX_Path" --> "LLMHandler._initialize_5hz_lm_mlx()"
    "VLLM_Path" --> "LLMHandler._initialize_5hz_lm_vllm()"
    "VRAM_Check" -- "Fail" --> "LLMHandler._load_pytorch_model()"
    "LLMHandler._initialize_5hz_lm_vllm()" -- "Triton_Error" --> "LLMHandler._load_pytorch_model()"
```

**Selection Rules:**

1.  **Explicit MLX request** (`backend="mlx"`): Forced via environment variables like `ACESTEP_LM_BACKEND="mlx"` on macOS launchers [start_gradio_ui_macos.sh:75-75]().
2.  **CUDA with vLLM** (`backend="vllm"`):
    *   Checks for minimum free VRAM. If VRAM is below `VRAM_AUTO_OFFLOAD_THRESHOLD_GB` (20.0 GB), auto-offload is considered [acestep/gpu_config.py:36-36]().
    *   Pre-Volta CUDA GPUs (Compute Capability < 7) are identified to avoid vLLM defaults [acestep/gpu_config.py:136-139]().
3.  **Automatic Fallback**: The `init_service_wrapper` resolves the backend using `resolve_lm_backend(backend, gpu_config)` [acestep/ui/gradio/events/generation/service_init.py:110-110](). If the requested backend is unsupported for the detected `gpu_config.tier`, it falls back to a supported one [acestep/ui/gradio/events/generation/service_init.py:111-116]().

**Sources:** [acestep/ui/gradio/events/generation/service_init.py:92-117](), [acestep/gpu_config.py:136-139](), [acestep/gpu_config.py:36-36]()

### DiT Model Execution Path Selection

The DiT model execution is managed by `AceStepHandler`. While it primarily uses PyTorch, it can hot-swap to an MLX implementation on Apple Silicon via `MlxDitInitMixin`.

**Natural Language Space to Code Entity Space: DiT Selection**

```mermaid
graph TD
    "Initialization" -- "use_mlx_dit" --> "AceStepHandler.initialize_service()"
    "AceStepHandler.initialize_service()" -- "Platform_Check" --> "is_mps_platform()"
    "AceStepHandler.initialize_service()" -- "Compile_Check" --> "compile_model"
    
    "is_mps_platform()" -- "True" --> "AceStepHandler.MlxDitInitMixin"
    "AceStepHandler.MlxDitInitMixin" -- "Import_MLX" --> "acestep.models.mlx"
    
    "MLX_Success" --> "AceStepHandler.use_mlx_dit = True"
    "MLX_Fail" --> "AceStepHandler.use_mlx_dit = False"
```

**Selection Criteria:**
- `use_mlx_dit`: User-controlled flag passed to `initialize_service` [acestep/ui/gradio/events/generation/service_init.py:131-131]().
- `is_mps_platform()`: The canonical check used to apply Mac-specific overrides like `mlx` backend and disabling `torch.compile` [acestep/gpu_config.py:44-50]().

**Sources:** [acestep/ui/gradio/events/generation/service_init.py:78-88](), [acestep/gpu_config.py:44-50]()

---

## Platform Compatibility Matrix

### Language Model Backend Compatibility

| Platform | vllm | PyTorch | MLX | Default Backend |
|----------|------|---------|-----|----------------|
| CUDA (NVIDIA) | ✅ | ✅ | ❌ | `vllm` |
| ROCm (AMD) | ✅ | ✅ | ❌ | `vllm` |
| XPU (Intel) | ❌ | ✅ | ❌ | `pt` |
| MPS (Apple Silicon) | ❌ | ✅ | ✅ | `mlx` |
| CPU | ❌ | ✅ | ❌ | `pt` |

**Sources:** [acestep/gpu_config.py:41-41](), [acestep/gpu_config.py:61-108]()

---

## Backend-Specific Configuration

### nano-vllm Backend Configuration (CUDA/ROCm)

The `vllm` backend utilizes paged attention and CUDA graphs where supported.

**Key Parameters:**
- **VRAM Utilization**: Calibrated based on `LM_VRAM` estimates for 0.6B, 1.7B, and 4B models, including KV cache overhead [acestep/gpu_config.py:160-164]().
- **ROCm Support**: `is_rocm_available()` detects AMD hardware by checking `torch.version.hip` [acestep/gpu_config.py:91-108]().
- **Legacy GPU Handling**: `is_legacy_cuda_gpu()` identifies older hardware that should avoid certain vLLM optimizations [acestep/gpu_config.py:136-141]().

**Sources:** [acestep/gpu_config.py:160-164](), [acestep/gpu_config.py:91-108](), [acestep/gpu_config.py:136-141]()

### PyTorch Backend Configuration

The universal fallback backend (`pt`) uses standard `torch` operations.

**Configuration Details:**
- **Precision**: Supports `bfloat16` if `cuda_supports_bfloat16()` returns true (Compute Capability >= 8) [acestep/gpu_config.py:111-121]().
- **Quantization**: On CUDA, the UI selects `int8_weight_only` or `w8a8_dynamic` for pre-Ampere GPUs to maintain stability [acestep/ui/gradio/events/generation/service_init.py:21-46]().

**Sources:** [acestep/gpu_config.py:111-121](), [acestep/ui/gradio/events/generation/service_init.py:21-46]()

### MLX Backend Configuration (Apple Silicon)

Native acceleration for macOS users via the `mlx` library.

**Configuration Details:**
- **Native Implementation**: Uses `MLXDiTDecoder` and `MLXRotaryEmbedding` for performance [acestep/models/mlx/dit_model.py:62-80]().
- **Static Buffers**: RoPE tables are materialized via `materialize_static_buffers()` to ensure they are ready before inference [acestep/models/mlx/dit_model.py:86-92]().
- **Unified Memory**: `_get_effective_mps_memory_gb()` estimates available memory as 75% of system RAM or via `torch.mps.recommended_max_memory()` [acestep/core/generation/handler/memory_utils.py:67-77]().

**Sources:** [acestep/models/mlx/dit_model.py:62-92](), [acestep/core/generation/handler/memory_utils.py:67-77]()

---

## Memory Management & VRAM Guards

The `MemoryUtilsMixin` provides logic to prevent OOMs by dynamically scaling batch sizes and chunking VAE operations.

**VRAM Guard Logic:**
- **`_vram_guard_reduce_batch`**: Reduces `batch_size` based on `get_effective_free_vram_gb()`. It estimates `per_sample_gb` based on model type (e.g., XL models use 1.7x more activations) and duration [acestep/core/generation/handler/memory_utils.py:138-193]().
- **`_get_auto_decode_chunk_size`**: Adjusts VAE decoding chunks. On CUDA, it scales from 128 (low VRAM) to 512 (24GB+ VRAM). On MPS, it scales up to 1536 for 48GB+ devices [acestep/core/generation/handler/memory_utils.py:81-116]().
- **Offloading**: `_should_offload_wav_to_cpu()` decides whether to move decoded waveforms to CPU memory based on a 24GB VRAM threshold [acestep/core/generation/handler/memory_utils.py:118-136]().

**Sources:** [acestep/core/generation/handler/memory_utils.py:81-193](), [acestep/gpu_config.py:36-36]()

---

## Service Initialization Flow

The `init_service_wrapper` coordinates the setup of both DiT and LLM handlers, ensuring project paths and device settings are consistent.

```mermaid
sequenceDiagram
    participant UI as Gradio UI
    participant Wrap as init_service_wrapper
    participant DIT as AceStepHandler
    participant LLM as LLMHandler
    participant GPU as gpu_config.py

    UI->>Wrap: init_service_wrapper(params)
    Wrap->>GPU: get_global_gpu_config()
    Wrap->>GPU: resolve_lm_backend(backend, gpu_config)
    Wrap->>DIT: initialize_service(project_root, config_path, device, ...)
    Note over DIT: project_root is derived from __file__
    Wrap->>LLM: initialize(checkpoint_dir, lm_model_path, backend, device, ...)
    LLM-->>Wrap: lm_status, lm_success
    DIT-->>Wrap: status, enable
    Wrap-->>UI: status updates & UI limits
```

**Sources:** [acestep/ui/gradio/events/generation/service_init.py:55-163](), [acestep/ui/gradio/events/generation/service_init_test.py:19-79]()

---

