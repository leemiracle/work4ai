<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/VoxCPM · page 5 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/voxcpm2_model.png](assets/voxcpm2_model.png)
- [assets/voxcpm_model.png](assets/voxcpm_model.png)

</details>



## Purpose and Scope

This page provides a deep dive into VoxCPM's internal architecture, explaining how the system components are organized and interact to deliver tokenizer-free text-to-speech synthesis. The architecture consists of three main layers: an orchestration layer that handles user requests, a core TTS engine containing the neural network components, and supporting systems for preprocessing and enhancement.

For specific implementation details of individual components, see the following subsections:
- System Overview: [System Overview](#5.1) — High-level pipeline and data flow.
- VoxCPMModel and VoxCPM2Model: [VoxCPMModel and VoxCPM2Model](#5.2) — Core model classes and inference logic.
- Language Model Backbone: [Language Model Backbone](#5.3) — MiniCPM-4 backbone and KV caching.
- Audio VAE: [Audio VAE](#5.4) — Asymmetric encoder/decoder for 48kHz output.
- Diffusion Module: [Diffusion Module](#5.5) — LocDiT and UnifiedCFM implementation.
- Text Processing Pipeline: [Text Processing Pipeline](#5.6) — Text normalization and paragraph splitting.
- Audio Enhancement: [Audio Enhancement](#5.7) — ZipEnhancer for denoising reference audio.
- Local Encoder: [Local Encoder](#5.8) — Bridging audio features to the LM space.

---

## High-Level Architecture

VoxCPM follows a three-tier architecture pattern that separates concerns between orchestration, core TTS generation, and auxiliary processing.

### Component Hierarchy

```mermaid
graph TB
    subgraph "Orchestration Layer"
        VoxCPM["VoxCPM<br/>src/voxcpm/core.py"]
    end
    
    subgraph "Core TTS Engine"
        VoxCPMModel["VoxCPMModel / VoxCPM2Model<br/>src/voxcpm/model/voxcpm.py"]
        
        subgraph "Neural Components"
            BaseLM["base_lm<br/>MiniCPMModel"]
            ResLM["residual_lm<br/>MiniCPMModel"]
            FeatEnc["feat_encoder<br/>VoxCPMLocEnc"]
            FeatDec["feat_decoder<br/>UnifiedCFM (LocDiT)"]
            AudioVAE["audio_vae<br/>AudioVAE / AudioVAEV2"]
        end
    end
    
    subgraph "Supporting Systems"
        TextNorm["TextNormalizer<br/>src/voxcpm/utils/text_normalize.py"]
        ZipEnh["ZipEnhancer<br/>src/voxcpm/zipenhancer.py"]
    end
    
    subgraph "Configuration"
        LoRAConf["LoRAConfig<br/>src/voxcpm/model/voxcpm.py"]
        VoxCPMConfig["VoxCPMConfig<br/>src/voxcpm/model/voxcpm.py"]
    end
    
    VoxCPM --> VoxCPMModel
    VoxCPM --> TextNorm
    VoxCPM --> ZipEnh
    VoxCPM --> LoRAConf
    
    VoxCPMModel --> BaseLM
    VoxCPMModel --> ResLM
    VoxCPMModel --> FeatEnc
    VoxCPMModel --> FeatDec
    VoxCPMModel --> AudioVAE
    
    LoRAConf -.-> BaseLM
    LoRAConf -.-> ResLM
    LoRAConf -.-> FeatDec
```

**Orchestration Layer (`VoxCPM`)**: The `VoxCPM` class [src/voxcpm/core.py:9-280]() serves as the primary API endpoint, managing model lifecycle, coordinating preprocessing, and exposing high-level generation methods (`generate`, `generate_streaming`).

**Core TTS Engine (`VoxCPMModel`)**: The `VoxCPMModel` class [src/voxcpm/model/voxcpm.py:105-187]() implements the tokenizer-free TTS architecture with five neural components: `base_lm` and `residual_lm` (dual language models), `feat_encoder` (VoxCPMLocEnc), `feat_decoder` (UnifiedCFM with LocDiT), and `audio_vae`.

**Supporting Systems**: `TextNormalizer` handles text preprocessing including formula expansion and pronunciation normalization. `ZipEnhancer` [src/voxcpm/zipenhancer.py:17-76]() provides acoustic noise suppression for reference audio.

**Configuration**: `LoRAConfig` [src/voxcpm/model/voxcpm.py:86-100]() enables parameter-efficient fine-tuning by selectively applying LoRA adapters to language models, diffusion transformer, and projection layers.

**Sources:** [src/voxcpm/core.py:9-280](), [src/voxcpm/model/voxcpm.py:105-187](), [README.md:37-50]()

---

## Core Components Overview

The following table summarizes the key neural network components and their responsibilities:

| Component | Class/Module | Role | Key Logic |
|-----------|--------------|------|-----------|
| **Language Model (Base)** | `base_lm` (MiniCPMModel) | Primary autoregressive generation | [src/voxcpm/model/voxcpm.py:127-128]() |
| **Language Model (Residual)** | `residual_lm` (MiniCPMModel) | Acoustic detail refinement | [src/voxcpm/model/voxcpm.py:138-139]() |
| **FSQ Quantization** | `fsq_layer` (ScalarQuantizationLayer) | Semantic-acoustic decoupling | [src/voxcpm/model/voxcpm.py:167-172]() |
| **Local Encoder** | `feat_encoder` (VoxCPMLocEnc) | Reference audio encoding | [src/voxcpm/model/voxcpm.py:149]() |
| **Local DiT** | `feat_decoder` (UnifiedCFM) | Diffusion-based generation | [src/voxcpm/model/voxcpm.py:159-164]() |
| **Audio VAE** | `audio_vae` (AudioVAE/V2) | Audio codec & Super-resolution | [src/voxcpm/model/voxcpm.py:184-186]() |

The architecture achieves implicit semantic-acoustic decoupling through hierarchical language modeling: `base_lm` focuses on semantic content while `residual_lm` adds acoustic detail. FSQ quantization between them enforces this separation.

**Sources:** [src/voxcpm/model/voxcpm.py:105-187](), [README.md:37-50]()

---

## Data Flow Through Inference Pipeline

### Method-Level Data Flow

```mermaid
flowchart TD
    subgraph "VoxCPM.generate()"
        Input["text<br/>reference_wav_path<br/>prompt_wav_path"]
        ValidateInput["Input validation<br/>[core.py:177-185]"]
        Denoise["ZipEnhancer.enhance()<br/>[core.py:196-197]"]
        BuildCache["VoxCPMModel.build_prompt_cache()<br/>[core.py:198-201]"]
        Normalize["TextNormalizer.normalize()<br/>[core.py:206-209]"]
        GenWithCache["VoxCPMModel._generate_with_prompt_cache()<br/>[core.py:211-222]"]
        Output["numpy.ndarray<br/>waveform"]
    end
    
    subgraph "VoxCPMModel._generate_with_prompt_cache()"
        TokenizeText["LlamaTokenizer<br/>text → token_ids"]
        EncodeRef["feat_encoder.forward()<br/>audio → ref_features"]
        
        subgraph "Autoregressive Loop"
            BaseLMFwd["base_lm.forward()<br/>token_ids + ref_features"]
            FSQQuant["fsq_layer.forward()<br/>semantic codes"]
            ResLMFwd["residual_lm.forward()<br/>base_output → acoustic codes"]
            StopCheck["Stop token detection"]
        end
        
        DiffusionGen["feat_decoder.forward()<br/>UnifiedCFM (LocDiT)<br/>inference_timesteps steps"]
        VAEDecode["audio_vae.decode()<br/>features → waveform"]
    end
    
    Input --> ValidateInput
    ValidateInput --> Denoise
    Denoise --> BuildCache
    ValidateInput --> BuildCache
    BuildCache --> Normalize
    Normalize --> GenWithCache
    
    GenWithCache --> TokenizeText
    GenWithCache --> EncodeRef
    TokenizeText --> BaseLMFwd
    EncodeRef --> BaseLMFwd
    BaseLMFwd --> FSQQuant
    FSQQuant --> ResLMFwd
    ResLMFwd --> StopCheck
    StopCheck -->|not stopped| BaseLMFwd
    StopCheck -->|stopped| DiffusionGen
    DiffusionGen --> VAEDecode
    VAEDecode --> Output
```

The inference pipeline begins in `VoxCPM.generate()` [src/voxcpm/core.py:129-232](), which validates inputs, optionally denoises reference audio with `ZipEnhancer.enhance()` [src/voxcpm/zipenhancer.py:43-76](), builds a prompt cache if reference audio is provided, and normalizes text if requested. The core generation happens in `VoxCPMModel._generate_with_prompt_cache()`, which tokenizes text, encodes reference audio features using `feat_encoder`, runs the dual language model autoregressive loop until a stop token is detected, applies conditional flow matching diffusion through `feat_decoder` (LocDiT), and decodes the final waveform through `audio_vae`.

**Sources:** [src/voxcpm/core.py:129-232](), [src/voxcpm/model/voxcpm.py:105-187](), [src/voxcpm/zipenhancer.py:43-76]()

---

## Initialization and Configuration

### Model Loading Sequence

```mermaid
flowchart LR
    subgraph "from_pretrained()"
        RepoID["hf_model_id<br/>e.g., 'openbmb/VoxCPM2'"]
        Snapshot["snapshot_download()<br/>Hugging Face Hub<br/>[core.py:113-117]"]
        LocalPath["local_path<br/>cached model directory"]
    end
    
    subgraph "VoxCPM.__init__()"
        InitModel["VoxCPMModel.from_local()<br/>[core.py:44]"]
        InitLoRA["LoRAConfig setup<br/>[core.py:36-42]"]
        LoadLoRA["load_lora_weights()<br/>[core.py:47-50]"]
        InitDenoiser["ZipEnhancer.__init__()<br/>[core.py:53-57]"]
        Warmup["Warmup generation<br/>[core.py:59-62]"]
    end
    
    subgraph "VoxCPMModel.from_local()"
        LoadConfig["config.json<br/>VoxCPMConfig"]
        LoadWeights["model.safetensors<br/>base_lm, residual_lm"]
        LoadVAE["audiovae.pth<br/>AudioVAE weights"]
        ApplyLoRA["_apply_lora()<br/>[voxcpm.py:191-194]"]
    end
    
    RepoID --> Snapshot
    Snapshot --> LocalPath
    LocalPath --> InitModel
    
    InitModel --> LoadConfig
    LoadConfig --> LoadWeights
    LoadWeights --> LoadVAE
    LoadVAE --> ApplyLoRA
    
    InitModel --> InitLoRA
    InitLoRA --> LoadLoRA
    InitModel --> InitDenoiser
    InitDenoiser --> Warmup
```

The model loading process starts with `VoxCPM.from_pretrained()` [src/voxcpm/core.py:64-127](), which downloads the model from Hugging Face Hub. The constructor initializes `VoxCPMModel` (or `VoxCPM2Model`) from the local path [src/voxcpm/core.py:44](), optionally applies LoRA layers [src/voxcpm/model/voxcpm.py:191-194](), initializes the `ZipEnhancer` denoiser [src/voxcpm/core.py:53-57](), and runs a warmup generation [src/voxcpm/core.py:59-62]().

**Sources:** [src/voxcpm/core.py:9-127](), [src/voxcpm/model/voxcpm.py:105-194]()

---

## LoRA Integration Architecture

VoxCPM supports parameter-efficient fine-tuning through LoRA (Low-Rank Adaptation), which can be selectively applied to different model components via `LoRAConfig` [src/voxcpm/model/voxcpm.py:86-100]().

### LoRA Configuration and State Management

```mermaid
graph TB
    subgraph "LoRAConfig"
        EnableLM["enable_lm: bool<br/>base_lm + residual_lm"]
        EnableDiT["enable_dit: bool<br/>feat_decoder"]
        EnableProj["enable_proj: bool<br/>projection layers"]
        Rank["r: int<br/>Rank of LoRA matrices"]
        Alpha["alpha: int<br/>Scaling factor"]
    end
    
    subgraph "VoxCPM API"
        LoadLora["load_lora(path)<br/>[core.py:237-255]"]
        UnloadLora["unload_lora()<br/>[core.py:257-259]"]
        SetEnabled["set_lora_enabled(bool)<br/>[core.py:261-267]"]
    end
    
    subgraph "VoxCPMModel Delegation"
        ApplyLoRA["_apply_lora()<br/>apply_lora_to_named_linear_modules"]
        ResetWeights["reset_lora_weights()"]
    end
    
    EnableLM --> ApplyLoRA
    EnableDiT --> ApplyLoRA
    EnableProj --> ApplyLoRA
    
    LoadLora --> ApplyLoRA
    UnloadLora --> ResetWeights
```

The `VoxCPM` class provides a high-level API [src/voxcpm/core.py:237-280]() that delegates to `VoxCPMModel` methods. `_apply_lora()` [src/voxcpm/model/voxcpm.py:191-194]() uses `apply_lora_to_named_linear_modules` [src/voxcpm/model/voxcpm.py:43]() to inject LoRA layers into the specified target modules.

**Sources:** [src/voxcpm/core.py:237-280](), [src/voxcpm/model/voxcpm.py:86-100](), [src/voxcpm/model/voxcpm.py:191-194]()

---

## Model Version Differences

VoxCPM2 introduces significant architectural upgrades over VoxCPM1.5:

| Feature | VoxCPM1.5 | VoxCPM2 |
|---------|-----------|---------|
| **Parameters** | 800M | 2B |
| **Backbone** | MiniCPM-4 | MiniCPM-4 |
| **Audio Output** | 44.1kHz | 48kHz (Studio Quality) |
| **Audio VAE** | AudioVAE | AudioVAEV2 (Asymmetric) |
| **New Capabilities** | Cloning | Voice Design, Controllable Cloning |
| **Language Support** | Multilingual | 30 Languages |

VoxCPM2 uses `AudioVAEV2` with an asymmetric design that accepts 16kHz reference audio and outputs 48kHz audio directly [README.md:47]().

**Sources:** [README.md:39-47](), [README.md:59-64]()

---

## Streaming Generation Architecture

VoxCPM supports both non-streaming and streaming generation modes through a unified internal generator pattern:

```mermaid
flowchart TD
    subgraph "API Layer"
        GenerateSync["VoxCPM.generate()<br/>Returns single array"]
        GenerateStream["VoxCPM.generate_streaming()<br/>Returns generator"]
    end
    
    subgraph "Internal Generator"
        GenInternal["VoxCPM._generate()<br/>[core.py:135-232]"]
        GenWithCache["VoxCPMModel._generate_with_prompt_cache()"]
    end
    
    GenerateSync --> GenInternal
    GenerateStream --> GenInternal
    GenInternal --> GenWithCache
    GenWithCache -->|yields chunks| GenerateStream
    GenWithCache -->|concatenates| GenerateSync
```

The architecture uses a single internal generator `_generate()` [src/voxcpm/core.py:135-232]() that yields audio chunks. `generate()` calls `next()` on the generator to return the first chunk or final result [src/voxcpm/core.py:130](), while `generate_streaming()` returns the generator directly [src/voxcpm/core.py:132-133]().

**Sources:** [src/voxcpm/core.py:129-133](), [src/voxcpm/core.py:135-232]()

---

