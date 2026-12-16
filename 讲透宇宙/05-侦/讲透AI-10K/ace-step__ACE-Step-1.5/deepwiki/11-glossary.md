<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step-1.5 · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [acestep/acestep_v15_pipeline.py](acestep/acestep_v15_pipeline.py)
- [acestep/api_server.py](acestep/api_server.py)
- [acestep/core/generation/handler/__init__.py](acestep/core/generation/handler/__init__.py)
- [acestep/core/generation/handler/generate_music.py](acestep/core/generation/handler/generate_music.py)
- [acestep/core/generation/handler/generate_music_execute.py](acestep/core/generation/handler/generate_music_execute.py)
- [acestep/core/generation/handler/generate_music_execute_test.py](acestep/core/generation/handler/generate_music_execute_test.py)
- [acestep/core/generation/handler/generate_music_request.py](acestep/core/generation/handler/generate_music_request.py)
- [acestep/core/generation/handler/generate_music_request_test.py](acestep/core/generation/handler/generate_music_request_test.py)
- [acestep/core/generation/handler/memory_utils.py](acestep/core/generation/handler/memory_utils.py)
- [acestep/core/generation/handler/service_generate.py](acestep/core/generation/handler/service_generate.py)
- [acestep/core/generation/handler/service_generate_execute.py](acestep/core/generation/handler/service_generate_execute.py)
- [acestep/core/generation/handler/training_preset.py](acestep/core/generation/handler/training_preset.py)
- [acestep/core/generation/handler/training_preset_test.py](acestep/core/generation/handler/training_preset_test.py)
- [acestep/gpu_config.py](acestep/gpu_config.py)
- [acestep/handler.py](acestep/handler.py)
- [acestep/inference.py](acestep/inference.py)
- [acestep/llm_backend_compat.py](acestep/llm_backend_compat.py)
- [acestep/llm_backend_compat_test.py](acestep/llm_backend_compat_test.py)
- [acestep/llm_inference.py](acestep/llm_inference.py)
- [acestep/llm_inference_cfg_fixes_test.py](acestep/llm_inference_cfg_fixes_test.py)
- [acestep/models/base/modeling_acestep_v15_base.py](acestep/models/base/modeling_acestep_v15_base.py)
- [acestep/models/sft/modeling_acestep_v15_base.py](acestep/models/sft/modeling_acestep_v15_base.py)
- [acestep/models/turbo/modeling_acestep_v15_turbo.py](acestep/models/turbo/modeling_acestep_v15_turbo.py)
- [acestep/models/xl_base/modeling_acestep_v15_xl_base.py](acestep/models/xl_base/modeling_acestep_v15_xl_base.py)
- [acestep/models/xl_sft/modeling_acestep_v15_xl_base.py](acestep/models/xl_sft/modeling_acestep_v15_xl_base.py)
- [acestep/models/xl_turbo/modeling_acestep_v15_xl_turbo.py](acestep/models/xl_turbo/modeling_acestep_v15_xl_turbo.py)
- [acestep/training/__init__.py](acestep/training/__init__.py)
- [acestep/training/configs.py](acestep/training/configs.py)
- [acestep/training/data_module.py](acestep/training/data_module.py)
- [acestep/training/dataset_builder.py](acestep/training/dataset_builder.py)
- [acestep/training/lora_checkpoint.py](acestep/training/lora_checkpoint.py)
- [acestep/training/lora_injection.py](acestep/training/lora_injection.py)
- [acestep/training/lora_utils.py](acestep/training/lora_utils.py)
- [acestep/training/test_lora_utils.py](acestep/training/test_lora_utils.py)
- [acestep/training/trainer.py](acestep/training/trainer.py)
- [acestep/training_v2/__init__.py](acestep/training_v2/__init__.py)
- [acestep/training_v2/cli/args.py](acestep/training_v2/cli/args.py)
- [acestep/training_v2/cli/common.py](acestep/training_v2/cli/common.py)
- [acestep/training_v2/cli/config_builder.py](acestep/training_v2/cli/config_builder.py)
- [acestep/training_v2/cli/train_fixed.py](acestep/training_v2/cli/train_fixed.py)
- [acestep/training_v2/cli/train_fixed_standalone_test.py](acestep/training_v2/cli/train_fixed_standalone_test.py)
- [acestep/training_v2/cli/validation.py](acestep/training_v2/cli/validation.py)
- [acestep/training_v2/configs.py](acestep/training_v2/configs.py)
- [acestep/training_v2/estimate.py](acestep/training_v2/estimate.py)
- [acestep/training_v2/optim.py](acestep/training_v2/optim.py)
- [acestep/training_v2/tensorboard_utils.py](acestep/training_v2/tensorboard_utils.py)
- [docs/en/Large_Scale_SFT_Training_Guide.md](docs/en/Large_Scale_SFT_Training_Guide.md)
- [uv.lock](uv.lock)

</details>





This page defines codebase-specific terminology, architectural jargon, and domain concepts used throughout the ACE-Step 1.5 repository. It serves as a technical reference for onboarding engineers to map conceptual terms to their respective code implementations.

## 1. Core Architecture Terms

### DiT (Diffusion Transformer)
The backbone of the music synthesis engine. Unlike traditional U-Net based diffusion models, ACE-Step uses a Transformer architecture to process audio latents.
*   **Implementation**: Managed via `AceStepHandler` [acestep/handler.py:62-101]().
*   **Role**: Performs the iterative denoising process to generate audio codes from Gaussian noise, guided by cross-attention to text and metadata embeddings.

### 5Hz LM (Language Model)
A specialized causal language model (based on Qwen architecture) that acts as a "Music Planner." It operates at a 5Hz token rate to generate high-level semantic blueprints.
*   **Implementation**: `LLMHandler` [acestep/llm_inference.py:48-82]().
*   **Role**: Performs Chain-of-Thought (CoT) reasoning to expand user prompts into detailed captions, metadata (BPM, Key), and initial audio semantic codes.

### VAE (Variational Autoencoder)
The component responsible for compressing raw audio waveforms into a compact latent space (encoding) and reconstructing them back into audible sound (decoding).
*   **Implementation**: Initialized in `AceStepHandler.__init__` [acestep/handler.py:111]().
*   **Acceleration**: On Apple Silicon, a native MLX implementation is used via `MlxVaeInitMixin` [acestep/handler.py:86]().

### Hybrid LM-DiT Pipeline
The end-to-end generation flow where the LM first generates a "plan" (semantic codes and metadata), which is then used as a condition for the DiT to synthesize the final high-fidelity audio.

**System Mapping: Natural Language to Code Entities**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Write a jazz song'"] -- "User Input" --> B["Music Planner"]
        B -- "Blueprint" --> C["Synthesis Engine"]
        C -- "Latent Audio" --> D["Audio Renderer"]
    end

    subgraph "Code Entity Space"
        B1["LLMHandler.generate_music_code()"]
        C1["AceStepHandler.service_generate()"]
        D1["AceStepHandler.vae_decode()"]
    end

    B -.-> B1
    C -.-> C1
    D -.-> D1
    
    B1 -- "GenerationParams" --> C1
    C1 -- "torch.Tensor (Latents)" --> D1
```
Sources: [acestep/handler.py:62-100](), [acestep/llm_inference.py:48-82](), [acestep/inference.py:41-94](), [acestep/core/generation/handler/service_generate.py:1-10]()

---

## 2. Inference & Generation Jargon

### CoT (Chain-of-Thought)
A reasoning technique where the 5Hz LM generates internal thoughts before the final output. In ACE-Step, this is used to "think" about the musical structure, instruments, and mood.
*   **Code Pointer**: Triggered by the `thinking` flag in `GenerationParams` [acestep/inference.py:89]().
*   **Separator**: The model uses `</think>` as a stop sequence [acestep/llm_inference.py:51]().

### CFG (Classifier-Free Guidance)
A technique to increase prompt adherence by pushing the model's output away from an unconditional (null) prompt.
*   **Implementation**: Controlled via `guidance_scale` [acestep/inference.py:136]().
*   **Note**: Not used in "Turbo" model variants which use distilled sampling.

### Adaptive Dual Guidance (ADG)
An advanced guidance mechanism that improves the quality of the base (non-turbo) DiT model.
*   **Code Pointer**: `use_adg` flag in `GenerationParams` [acestep/inference.py:137]().

### DCW (Differential Correction in Wavelet domain)
An opt-in sampler-side correction for SNR-t bias introduced in ACE-Step 1.5 to improve generation quality across frequency bands.
*   **Implementation**: `DCWCorrector` [acestep/models/base/modeling_acestep_v15_base.py:56]().
*   **Code Pointer**: Enabled via `dcw_enabled` in `GenerationParams` [acestep/inference.py:148]() and resolved in `_resolve_service_dcw_enabled` [acestep/core/generation/handler/service_generate_execute.py:64-71]().

### Repaint / Inpainting
The process of modifying a specific time range of an existing audio file while keeping the rest intact.
*   **Logic**: Uses `repainting_start` and `repainting_end` to define the temporal mask [acestep/inference.py:83-84]().
*   **Implementation**: The `apply_repaint_waveform_splice` function handles the actual waveform manipulation [acestep/core/generation/handler/generate_music.py:17-19]().

---

## 3. Infrastructure & Backends

### nano-vllm
A lightweight, optimized version of the vLLM engine integrated directly into the ACE-Step source tree for high-throughput LM inference.
*   **Implementation**: `LLMHandler` attempts vLLM initialization if hardware permits [acestep/llm_inference.py:128-134]().
*   **Key Logic**: Includes pre-release Python checks for stability [acestep/llm_inference.py:36-45]().

### MLX Backend
A framework specifically for Apple Silicon (M1-M4) that allows ACE-Step to run natively on the GPU/Neural Engine of Mac devices.
*   **Code Pointer**: `MlxDitInitMixin` and `MlxVaeInitMixin` [acestep/handler.py:83-86]().
*   **Detection**: `is_mps_platform()` checks for MPS availability [acestep/gpu_config.py:44-59]().

### GPU Tiers
A system-level classification of hardware capabilities used to auto-configure batch sizes and offloading behavior.
*   **Implementation**: `get_gpu_config()` [acestep/acestep_v15_pipeline.py:149]().
*   **Thresholds**: Auto-offload is typically enabled below 20GB VRAM [acestep/gpu_config.py:36]().

**Inference Data Flow Diagram**

```mermaid
graph TD
    subgraph "User Request"
        A[User Input Text Prompt] --> B{API Server / Gradio UI}
    end

    subgraph "LM Planning Phase"
        B --> C[LLMHandler.generate_music_code()]
        C -- "CoT Reasoning" --> D[LM Output: Audio Codes, Metadata]
    end

    subgraph "DiT Synthesis Phase"
        D --> E[AceStepHandler.service_generate()]
        E -- "Diffusion Steps" --> F[DiT Model (e.g., modeling_acestep_v15_base.py)]
        F -- "Latents" --> G[VAE (Encode/Decode)]
    end

    subgraph "Audio Output"
        G --> H[AudioSaver: Final Waveform]
        H --> I[User Output Audio File]
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#cfc,stroke:#333,stroke-width:2px
    style F fill:#cfc,stroke:#333,stroke-width:2px
    style G fill:#ffc,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [acestep/api_server.py:42-50](), [acestep/handler.py:103-154](), [acestep/inference.py:41-143](), [acestep/llm_inference.py:48-82](), [acestep/core/generation/handler/service_generate.py:1-10](), [acestep/models/base/modeling_acestep_v15_base.py:1-10]()

---

## 4. Training & Fine-Tuning

### LoRA / LoKr
Lightweight adapters used to fine-tune the DiT model on specific musical styles or timbres without retraining the entire 4B+ parameter model.
*   **LoRA**: Low-Rank Adaptation [acestep/training/configs.py:42]().
*   **LoKr**: Kronecker Product Adaptation, often more parameter-efficient [acestep/training/configs.py:50-55]().
*   **Injection**: `inject_lora_into_dit` [acestep/training/lora_injection.py:1-10]() and `inject_lokr_into_dit` [acestep/training/lokr_utils.py:1-10]() are used to apply these adapters.

### Fabric (Lightning Fabric)
The underlying library used to manage distributed training, mixed precision (BF16), and device placement during LoRA training.
*   **Implementation**: `Fabric` initialization in `trainer.py` [acestep/training/trainer.py:23-28]().
*   **Precision**: `_select_fabric_precision` determines the appropriate precision setting based on the device [acestep/training/trainer.py:91-99]().

### Preprocessed Tensors
To speed up training, audio files are pre-encoded into VAE latents and saved as tensor files.
*   **Module**: `PreprocessedDataModule` [acestep/training/trainer.py:56]().
*   **Dataset Building**: The `DatasetBuilder` class is responsible for creating these preprocessed datasets [acestep/training/dataset_builder.py:1-10]().

---

## 5. API & Integration

### Job Store
An in-memory queue and status tracker for asynchronous generation tasks requested via the REST API.
*   **Implementation**: `_JobStore` [acestep/api_server.py:37]().
*   **Lifecycle**: Managed via `release_task` and `query_result` endpoints [acestep/api_server.py:4-5]().

### Constrained Decoding
A mechanism that forces the LM to output valid JSON or specific metadata formats using a Finite State Machine (FSM).
*   **Implementation**: `MetadataConstrainedLogitsProcessor` [acestep/llm_inference.py:26]().
*   **Usage**: This processor is set in the `LLMHandler` [acestep/llm_inference.py:74]().

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **SFT** | Supervised Fine-Tuning; refers to models trained on high-quality labeled datasets. | `acestep/models/xl_sft/modeling_acestep_v15_xl_base.py:1-10` |
| **Turbo** | Distilled models capable of generating audio in 8 steps instead of 50+. | `acestep/models/turbo/modeling_acestep_v15_turbo.py:1-10` |
| **Lego Task** | Multi-track generation where stems are added sequentially. | `acestep/inference.py:79` |
| **Latent Shift** | Post-processing adjustment to the DiT output before VAE decoding. | `acestep/inference.py:130` |

Sources: [acestep/handler.py:1-176](), [acestep/llm_inference.py:1-100](), [acestep/api_server.py:1-100](), [acestep/inference.py:40-150](), [acestep/training/trainer.py:1-100](), [acestep/training/configs.py:42-55](), [acestep/training/lora_injection.py:1-10](), [acestep/training/lokr_utils.py:1-10](), [acestep/training/dataset_builder.py:1-10](), [acestep/models/xl_sft/modeling_acestep_v15_xl_base.py:1-10](), [acestep/models/turbo/modeling_acestep_v15_turbo.py:1-10]()