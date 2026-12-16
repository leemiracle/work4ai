<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step-1.5 · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [acestep/acestep_v15_pipeline.py](acestep/acestep_v15_pipeline.py)
- [acestep/api_server.py](acestep/api_server.py)
- [acestep/core/generation/handler/__init__.py](acestep/core/generation/handler/__init__.py)
- [acestep/core/generation/handler/training_preset.py](acestep/core/generation/handler/training_preset.py)
- [acestep/core/generation/handler/training_preset_test.py](acestep/core/generation/handler/training_preset_test.py)
- [acestep/handler.py](acestep/handler.py)
- [acestep/llm_backend_compat.py](acestep/llm_backend_compat.py)
- [acestep/llm_backend_compat_test.py](acestep/llm_backend_compat_test.py)
- [acestep/llm_inference.py](acestep/llm_inference.py)
- [acestep/llm_inference_cfg_fixes_test.py](acestep/llm_inference_cfg_fixes_test.py)
- [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py](acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py)
- [acestep/third_parts/nano-vllm/pyproject.toml](acestep/third_parts/nano-vllm/pyproject.toml)
- [acestep/ui/gradio/api/api_routes.py](acestep/ui/gradio/api/api_routes.py)
- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/en/INSTALL.md](docs/en/INSTALL.md)
- [docs/en/UI_SUPPORT.md](docs/en/UI_SUPPORT.md)
- [docs/ja/INSTALL.md](docs/ja/INSTALL.md)
- [docs/zh/INSTALL.md](docs/zh/INSTALL.md)
- [pyproject.toml](pyproject.toml)
- [requirements-rocm-linux.txt](requirements-rocm-linux.txt)
- [requirements-rocm.txt](requirements-rocm.txt)
- [requirements-xpu.txt](requirements-xpu.txt)
- [requirements.txt](requirements.txt)
- [start_api_server_rocm.bat](start_api_server_rocm.bat)
- [start_gradio_ui_rocm.bat](start_gradio_ui_rocm.bat)
- [uv.lock](uv.lock)

</details>



This document introduces ACE-Step 1.5, its hybrid LM-DiT architecture, key components, and high-level system organization. ACE-Step 1.5 is an open-source music foundation model that combines a Language Model (LM) as a planner with a Diffusion Transformer (DiT) for audio synthesis.

---

## What is ACE-Step 1.5?

ACE-Step 1.5 achieves commercial-grade music generation on consumer hardware with minimal VRAM requirements (≥4GB for DiT-only mode, ≥6GB for LLM+DiT mode) [docs/en/INSTALL.md:26-34](). It is designed for high efficiency, capable of generating a full song in under 10 seconds on an RTX 3090 [README.md:41-42]().

**Key Characteristics**:
- **Hybrid Architecture**: A novel two-stage pipeline where the Language Model (LM) functions as an omni-capable planner—transforming user queries into song blueprints via Chain-of-Thought—while the Diffusion Transformer (DiT) performs the actual synthesis [README.md:43-45]().
- **Multi-Platform**: Native support for NVIDIA CUDA, AMD ROCm, Apple MLX (Apple Silicon), Intel XPU, and CPU-only inference [docs/en/INSTALL.md:26-34]().
- **Flexible Duration**: Supports generation from 10 seconds up to 10 minutes (600s) [acestep/llm_inference.py:27]().
- **Reinforcement Learning**: Alignment is achieved through intrinsic reinforcement learning, eliminating biases from external reward models [README.md:43-44]().
- **XL Series**: Includes a 4B-parameter DiT decoder variant for higher audio quality [README.md:26-26]().

**Sources**: [README.md:1-45](), [acestep/handler.py:62-176](), [acestep/llm_inference.py:48-82](), [docs/en/INSTALL.md:26-34]()

---

## System Entry Points

ACE-Step 1.5 provides multiple user-facing interfaces that route through standardized core handlers. The primary entry point for launching these services is `acestep_v15_pipeline.py` [acestep/acestep_v15_pipeline.py:144-182]().

**Interface to Code Entity Mapping**:

```mermaid
graph TB
    subgraph "User_Interfaces"
        GradioUI["Gradio Web UI<br/>acestep_v15_pipeline.py<br/>create_demo()"]
        RestAPI["REST API Server<br/>api_server.py<br/>create_app()"]
        OpenRouter["OpenRouter API<br/>openrouter_api_server.py"]
    end
    
    subgraph "Core_Orchestration"
        Handler["AceStepHandler<br/>acestep/handler.py"]
        LLMHandler["LLMHandler<br/>acestep/llm_inference.py"]
    end
    
    subgraph "Inference_API"
        GenMusic["generate_music()<br/>acestep/inference.py"]
        CreateSample["create_sample()<br/>acestep/inference.py"]
        FormatSample["format_sample()<br/>acestep/inference.py"]
    end
    
    GradioUI --> Handler
    GradioUI --> LLMHandler
    RestAPI --> Handler
    RestAPI --> LLMHandler
    OpenRouter --> LLMHandler
    
    Handler --> GenMusic
    LLMHandler --> GenMusic
    GenMusic --> CreateSample
    GenMusic --> FormatSample
```

**Key Entry Points**:

| Interface | File Path | Default Port | Primary Use Case |
|-----------|-----------|--------------|------------------|
| **Gradio Web UI** | [acestep/acestep_v15_pipeline.py:87-127]() | 7860 | Interactive generation, LoRA training, and dataset management. |
| **REST API** | [acestep/api_server.py:187-254]() | 8001 | FastAPI-based service for programmatic integration and job queuing. |
| **OpenRouter API** | `openrouter/openrouter_api_server.py` | 8002 | OpenAI-compatible Chat Completions API for music generation. |

**Sources**: [acestep/acestep_v15_pipeline.py:87-127](), [acestep/api_server.py:1-14](), [docs/en/INSTALL.md:57-79](), [pyproject.toml:96-101]()

---

## Core Architecture Components

### 1. AceStepHandler (The Synthesis Orchestrator)
The `AceStepHandler` class in [acestep/handler.py:62-100]() is the central business logic hub. It uses a heavy mixin architecture to encapsulate specialized behaviors:
- **Diffusion Control**: `DiffusionMixin` manages the iterative denoising process [acestep/handler.py:63]().
- **Audio Codecs**: `VaeEncodeMixin` and `VaeDecodeMixin` handle audio-to-latent and latent-to-audio conversions [acestep/handler.py:94-96]().
- **LoRA Management**: `LoraManagerMixin` provides runtime loading and merging of adapters [acestep/handler.py:80]().
- **Acceleration**: `MlxDitInitMixin` and `MlxVaeInitMixin` provide native Apple Silicon support [acestep/handler.py:83-86]().

### 2. LLMHandler (The Planner)
The `LLMHandler` in [acestep/llm_inference.py:48-82]() manages the 5Hz Language Model. It is responsible for:
- **Chain-of-Thought**: Expanding simple user prompts into detailed musical blueprints via `<think>` tags [acestep/llm_inference.py:51]().
- **Audio Code Generation**: Producing semantic audio codes (5Hz) that guide the DiT synthesis [acestep/llm_inference.py:49]().
- **Constrained Decoding**: Using `MetadataConstrainedLogitsProcessor` to ensure generated metadata (BPM, key, etc.) follows strict schemas [acestep/llm_inference.py:74]().

### 3. Inference Backends
The system supports multiple backends for the Language Model:
- **nano-vllm**: A lightweight vLLM implementation for high-speed CUDA inference [pyproject.toml:82](), [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:109-173]().
- **PyTorch (pt)**: Standard fallback for broad compatibility [acestep/llm_backend_compat.py:1-36]().
- **MLX**: Native acceleration for Apple Silicon [acestep/llm_inference.py:81-83]().

**Sources**: [acestep/handler.py:62-100](), [acestep/llm_inference.py:48-82](), [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:109-173]()

---

## Hybrid LM+DiT Generation Flow

The system operates in a two-phase "Plan-then-Synthesize" workflow.

**Natural Language to Code Entity Space Bridge**:

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Prompt["User Prompt<br/>'Epic Orchestral'"]
        Lyrics["Lyrics Prompt<br/>'[Verse] ...'"]
        CoT["LLMHandler.generate()<br/>acestep/llm_inference.py"]
    end
    
    subgraph "Latent_Code_Space"
        Codes["Audio Codes<br/>(5Hz semantic tokens)"]
        Metadata["Music Metadata<br/>(BPM, Key, Time Sig)"]
        Latents["DiT Latents<br/>(64-channel tensors)"]
        Diffusion["DiffusionMixin.diffusion_loop()<br/>acestep/handler.py"]
    end
    
    subgraph "Audio_Space"
        Decode["VaeDecodeMixin.vae_decode()<br/>acestep/handler.py"]
        Output["48kHz Stereo Audio"]
    end
    
    Prompt --> CoT
    Lyrics --> CoT
    CoT --> Codes
    CoT --> Metadata
    Codes --> Diffusion
    Metadata --> Diffusion
    Diffusion --> Latents
    Latents --> Decode
    Decode --> Output
```

1.  **Planning Phase**: The `LLMHandler` processes text inputs to generate structured metadata (BPM, key, time signature) and high-level audio codes via Chain-of-Thought reasoning [acestep/llm_inference.py:48-82]().
2.  **Synthesis Phase**: The `AceStepHandler` takes these codes and metadata as conditioning. The `DiffusionMixin` performs iterative denoising to create audio latents [acestep/handler.py:63]().
3.  **Decoding Phase**: The `VaeDecodeMixin` transforms the 64-channel latents back into a high-fidelity 48kHz stereo waveform [acestep/handler.py:94]().

**Sources**: [acestep/handler.py:62-100](), [acestep/llm_inference.py:48-82](), [README.md:43-45]()

---

## Key System Features

| Feature | Implementation | Description |
|:---|:---|:---|
| **Text-to-Music** | `task_type="text2music"` | Standard generation from caption and lyrics. |
| **Cover Generation** | `task_type="cover"` | Style transfer using reference audio tracks [README.md:69](). |
| **Repaint & Edit** | `task_type="repaint"` | Selective local audio editing and regeneration [README.md:70](). |
| **Multi-Track (Lego)** | `task_type="lego"` | Layered generation similar to DAW "Add Layer" features [README.md:72](). |
| **LoRA Training** | `LoraManagerMixin` | Efficient fine-tuning on consumer GPUs (12GB VRAM) [acestep/handler.py:80](), [README.md:79](). |
| **MLX Acceleration** | `mlx_decoder` | Native Apple Silicon acceleration for DiT and VAE [acestep/handler.py:165-176](). |
| **Quality Scoring** | `LyricScoreMixin` | Automatic quality assessment for generated audio [acestep/handler.py:78](). |

**Sources**: [acestep/handler.py:62-100](), [README.md:48-81]()

---

## Platform-Specific Optimization

ACE-Step 1.5 dynamically configures itself based on detected hardware via `get_gpu_config` [acestep/acestep_v15_pipeline.py:149-150]().

-   **NVIDIA CUDA**: Supports `nano-vllm` for high-speed LM inference and quantization (INT8/FP8/w8a8) [acestep/handler.py:152-154](), [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:109-173]().
-   **Apple Silicon (MLX)**: Uses the `mlx` backend for native acceleration on M-series chips, including unified memory optimizations and chunked VAE decoding [acestep/handler.py:165-176](), [pyproject.toml:45-46]().
-   **AMD ROCm**: Utilizes PyTorch (`pt`) backend with ROCm-specific environment variables for optimization [docs/en/INSTALL.md:116]().
-   **Intel XPU**: Supports Intel Arc/Data Center GPUs via the PyTorch backend [docs/en/INSTALL.md:31]().

**Sources**: [acestep/handler.py:165-176](), [acestep/acestep_v15_pipeline.py:149-182](), [docs/en/INSTALL.md:26-34](), [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:127-130]()

---

