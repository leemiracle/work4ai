<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/VoxCPM · page 9 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/voxcpm/core.py](src/voxcpm/core.py)
- [src/voxcpm/model/voxcpm.py](src/voxcpm/model/voxcpm.py)
- [src/voxcpm/model/voxcpm2.py](src/voxcpm/model/voxcpm2.py)
- [tests/test_lora_checkpoint_loading.py](tests/test_lora_checkpoint_loading.py)

</details>



This section provides complete API documentation for all public classes, methods, and utilities in VoxCPM. The API is organized into three layers:

1.  **Core API** ([Core API](#9.1)) - High-level `VoxCPM` class for speech synthesis and voice cloning.
2.  **Model API** ([Model API](#9.2)) - Lower-level `VoxCPMModel` and `VoxCPM2Model` classes and configuration objects for fine-tuning and advanced usage.
3.  **Utility APIs** ([Utility APIs](#9.3)) - Supporting utilities for text normalization and audio enhancement.

For usage examples and quick start code, see [Quick Start Guide](#2.2). For architectural details about how these APIs interact with internal components, see [Architecture](#5).

---

## API Organization

The VoxCPM package exposes APIs at different abstraction levels to support various use cases:

**User-Facing APIs**: The `VoxCPM` class provides the primary interface for speech synthesis, voice cloning, and streaming generation. It handles model selection (v1 vs v2) based on the `architecture` field in `config.json`. [src/voxcpm/core.py:14-83]()

**Model-Level APIs**: The `VoxCPMModel` and `VoxCPM2Model` classes provide direct access to the TTS model for fine-tuning, prompt caching, and custom inference pipelines. These classes manage the Text-Semantic LM (`base_lm`), Residual Acoustic LM (`residual_lm`), and Local DiT (`feat_decoder`) components. [src/voxcpm/model/voxcpm.py:113-195](), [src/voxcpm/model/voxcpm2.py:157-245]()

**Configuration APIs**: `VoxCPMConfig`, `LoRAConfig`, and other configuration classes define model architecture and fine-tuning parameters using Pydantic for validation. [src/voxcpm/model/voxcpm.py:58-109](), [src/voxcpm/model/voxcpm2.py:101-154]()

**Utility APIs**: `TextNormalizer` and `ZipEnhancer` provide preprocessing capabilities for text and audio inputs. [src/voxcpm/core.py:91-98]()

---

## Class Hierarchy

```mermaid
graph TB
    subgraph "Core API Layer"
        VoxCPM["VoxCPM<br/>src/voxcpm/core.py"]
    end
    
    subgraph "Model API Layer"
        VoxCPMModel["VoxCPMModel (v1/v1.5)<br/>src/voxcpm/model/voxcpm.py"]
        VoxCPM2Model["VoxCPM2Model (v2)<br/>src/voxcpm/model/voxcpm2.py"]
        VoxCPMConfig["VoxCPMConfig<br/>Pydantic model"]
        LoRAConfig["LoRAConfig<br/>Pydantic model"]
    end
    
    subgraph "Component Layer"
        MiniCPMModel["MiniCPMModel<br/>Language Model<br/>src/voxcpm/modules/minicpm4/model.py"]
        AudioVAE["AudioVAE / AudioVAEV2<br/>Audio Codec<br/>src/voxcpm/modules/audiovae"]
        UnifiedCFM["UnifiedCFM<br/>Diffusion Model<br/>src/voxcpm/modules/locdit"]
        VoxCPMLocEnc["VoxCPMLocEnc<br/>Feature Encoder<br/>src/voxcpm/modules/locenc"]
    end
    
    subgraph "Utility Layer"
        TextNormalizer["TextNormalizer<br/>Text Processing<br/>src/voxcpm/utils/text_normalize.py"]
        ZipEnhancer["ZipEnhancer<br/>Audio Denoising<br/>src/voxcpm/zipenhancer"]
    end
    
    VoxCPM -->|"initializes"| VoxCPMModel
    VoxCPM -->|"initializes"| VoxCPM2Model
    VoxCPM -->|"optionally uses"| TextNormalizer
    VoxCPM -->|"optionally uses"| ZipEnhancer
    
    VoxCPMModel -->|"configured by"| VoxCPMConfig
    VoxCPM2Model -->|"configured by"| VoxCPMConfig
    VoxCPMModel -->|"configured by"| LoRAConfig
    
    VoxCPMModel -->|"contains"| MiniCPMModel
    VoxCPMModel -->|"contains"| AudioVAE
    VoxCPMModel -->|"contains"| UnifiedCFM
    VoxCPMModel -->|"contains"| VoxCPMLocEnc
```

**Sources:** [src/voxcpm/core.py:14-83](), [src/voxcpm/model/voxcpm.py:113-195](), [src/voxcpm/model/voxcpm2.py:157-245]()

---

## API Method Flow

```mermaid
flowchart TD
    subgraph "Initialization"
        from_pretrained["VoxCPM.from_pretrained()"]
        init["VoxCPM.__init__()"]
        from_local_v1["VoxCPMModel.from_local()"]
        from_local_v2["VoxCPM2Model.from_local()"]
    end
    
    subgraph "Inference Methods"
        generate["VoxCPM.generate()"]
        generate_streaming["VoxCPM.generate_streaming()"]
        _generate["VoxCPM._generate()"]
        
        model_generate["VoxCPMModel.generate()"]
        _inference["VoxCPMModel._inference()"]
    end
    
    subgraph "Prompt Caching"
        build_prompt_cache["VoxCPMModel.build_prompt_cache()"]
        generate_with_cache["VoxCPMModel._generate_with_prompt_cache()"]
    end
    
    subgraph "LoRA Management"
        load_lora_init["VoxCPM (constructor)"]
        load_lora_weights["VoxCPMModel.load_lora_weights()"]
    end
    
    from_pretrained --> init
    init --> from_local_v1
    init --> from_local_v2
    
    generate --> _generate
    generate_streaming --> _generate
    _generate --> model_generate
    
    model_generate --> _inference
    _generate --> generate_with_cache
    generate_with_cache --> _inference
    
    init --> load_lora_init
    load_lora_init --> load_lora_weights
```

**Sources:** [src/voxcpm/core.py:14-150](), [src/voxcpm/model/voxcpm.py:334-954]()

---

## Public API Summary

| Class | Module | Purpose | Documentation |
|-------|--------|---------|---------------|
| `VoxCPM` | `src/voxcpm/core.py` | High-level TTS interface for synthesis and voice cloning | [Core API](#9.1) |
| `VoxCPMModel` | `src/voxcpm/model/voxcpm.py` | Core TTS model (v1/v1.5) with training and inference | [Model API](#9.2) |
| `VoxCPM2Model` | `src/voxcpm/model/voxcpm2.py` | Enhanced 2B parameter model (v2) supporting Voice Design | [Model API](#9.2) |
| `VoxCPMConfig` | `src/voxcpm/model/voxcpm.py` | Model architecture configuration (Pydantic) | [Model API](#9.2) |
| `LoRAConfig` | `src/voxcpm/model/voxcpm.py` | LoRA fine-tuning configuration (Pydantic) | [Model API](#9.2) |
| `TextNormalizer` | `src/voxcpm/utils/text_normalize.py` | Text preprocessing and normalization | [Utility APIs](#9.3) |
| `ZipEnhancer` | `src/voxcpm/zipenhancer.py` | Audio denoising and enhancement | [Utility APIs](#9.3) |

**Sources:** [src/voxcpm/core.py:14-120](), [src/voxcpm/model/voxcpm.py:58-113]()

---

## Core API Methods

The `VoxCPM` class provides the following public methods:

### Initialization Methods

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(voxcpm_model_path, zipenhancer_model_path, enable_denoiser, optimize, ...)` | Initialize from local model files. Detects architecture from `config.json`. [src/voxcpm/core.py:14-87]() |
| `from_pretrained` | `(hf_model_id, load_denoiser, zipenhancer_model_id, cache_dir, ...)` | Load from Hugging Face Hub snapshot. [src/voxcpm/core.py:107-150]() |

### Generation Methods

| Method | Signature | Return Type | Description |
|--------|-----------|-------------|-------------|
| `generate` | `(target_text, prompt_wav_path, prompt_text, reference_wav_path, ...)` | `np.ndarray` | Synthesize complete audio. Supports `reference_wav_path` for VoxCPM2 voice cloning. [src/voxcpm/core.py:154-180]() |
| `generate_streaming` | `(target_text, ...)` | `Generator` | Yield audio chunks in real-time. [src/voxcpm/core.py:182-208]() |

**Sources:** [src/voxcpm/core.py:14-208]()

---

## Model API Methods

The `VoxCPMModel` and `VoxCPM2Model` classes provide the following public methods:

### Initialization and Loading

| Method | Signature | Description |
|--------|-----------|-------------|
| `from_local` | `(path, optimize, training, lora_config, device)` | Factory method to load model from a directory. [src/voxcpm/model/voxcpm.py:824-886]() |
| `load_lora_weights` | `(lora_path, device)` | Load LoRA weights from a checkpoint file or directory. [src/voxcpm/model/voxcpm.py:888-937]() |

### Inference and Caching

| Method | Signature | Return Type | Description |
|--------|-----------|-------------|-------------|
| `generate` | `(target_text, prompt_text, prompt_wav_path, ...)` | `torch.Tensor` | High-level generation on the model object. [src/voxcpm/model/voxcpm.py:334-454]() |
| `build_prompt_cache` | `(prompt_text, prompt_wav_path)` | `dict` | Pre-processes prompt audio/text for reuse. [src/voxcpm/model/voxcpm.py:475-524]() |
| `_inference` | `(text, text_mask, feat, feat_mask, ...)` | `Tuple` | Low-level internal inference call. [src/voxcpm/model/voxcpm.py:706-822]() |

**Sources:** [src/voxcpm/model/voxcpm.py:334-954]()

---

## Configuration Classes

```mermaid
classDiagram
    class VoxCPMConfig {
        +MiniCPM4Config lm_config
        +int patch_size
        +int feat_dim
        +int residual_lm_num_layers
        +int scalar_quantization_latent_dim
        +int scalar_quantization_scale
        +VoxCPMEncoderConfig encoder_config
        +VoxCPMDitConfig dit_config
        +AudioVAEConfig audio_vae_config
        +int max_length
        +str device
        +str dtype
        +bool dit_mean_mode
    }
    
    class LoRAConfig {
        +bool enable_lm
        +bool enable_dit
        +bool enable_proj
        +int r
        +int alpha
        +float dropout
        +list target_modules_lm
        +list target_modules_dit
        +list target_proj_modules
    }
```

**Sources:** [src/voxcpm/model/voxcpm.py:58-109]()

---

## Return Type Reference

### Generation Return Types

**`VoxCPM.generate()`** returns `np.ndarray`:
- Shape: `(num_samples,)` - 1D audio waveform.
- Dtype: `float32`.
- Sample rate: 48kHz (VoxCPM2) or 16kHz/44.1kHz (depending on VAE version). [src/voxcpm/core.py:154-180]()

**`VoxCPM.generate_streaming()`** yields `np.ndarray`:
- Each chunk: `(chunk_samples,)` - 1D audio segment. [src/voxcpm/core.py:182-208]()

### LoRA Return Types

**`load_lora_weights()`** returns `tuple`:
- `(loaded_keys, skipped_keys)` - lists of parameter names (strings) successfully loaded or skipped. [src/voxcpm/model/voxcpm.py:888-937]()

**Sources:** [src/voxcpm/core.py:154-208](), [src/voxcpm/model/voxcpm.py:888-937]()

---

## Configuration Parameter Reference

### VoxCPM Initialization Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `voxcpm_model_path` | `str` | Required | Local path to model directory. |
| `enable_denoiser` | `bool` | `True` | Initialize `ZipEnhancer` pipeline. [src/voxcpm/core.py:19]() |
| `optimize` | `bool` | `True` | Apply `torch.compile` optimizations. [src/voxcpm/core.py:20]() |

### Generation Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `target_text` | `str` | Required | Target text to synthesize. |
| `prompt_wav_path` | `str` | `None` | Audio for Controllable Cloning. |
| `reference_wav_path` | `str` | `None` | Audio for Ultimate Cloning (VoxCPM2 specific). [src/voxcpm/core.py:165]() |
| `cfg_value` | `float` | `2.0` | Classifier-free guidance scale. [src/voxcpm/core.py:166]() |
| `inference_timesteps` | `int` | `10` | Diffusion sampling steps. [src/voxcpm/core.py:167]() |

**Sources:** [src/voxcpm/core.py:14-208]()

---

For detailed documentation of each API layer, see:
- [Core API](#9.1) — Complete `VoxCPM` class reference.
- [Model API](#9.2) — Complete `VoxCPMModel` and `VoxCPM2Model` class reference.
- [Utility APIs](#9.3) — Text and audio preprocessing utilities.

---

