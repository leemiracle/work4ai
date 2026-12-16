<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/VoxCPM · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/voxcpm2_model.png](assets/voxcpm2_model.png)
- [scripts/train_voxcpm_finetune.py](scripts/train_voxcpm_finetune.py)
- [src/voxcpm/model/__init__.py](src/voxcpm/model/__init__.py)
- [src/voxcpm/model/voxcpm.py](src/voxcpm/model/voxcpm.py)
- [src/voxcpm/model/voxcpm2.py](src/voxcpm/model/voxcpm2.py)
- [src/voxcpm/modules/layers/__init__.py](src/voxcpm/modules/layers/__init__.py)
- [src/voxcpm/modules/layers/lora.py](src/voxcpm/modules/layers/lora.py)
- [src/voxcpm/modules/layers/scalar_quantization_layer.py](src/voxcpm/modules/layers/scalar_quantization_layer.py)
- [tests/test_lora_checkpoint_loading.py](tests/test_lora_checkpoint_loading.py)

</details>



This glossary defines technical terms, architectural components, and domain-specific jargon used within the VoxCPM codebase. It serves as a reference for engineers to understand the mapping between high-level TTS concepts and their concrete implementations.

## Core System Concepts

### Tokenizer-Free TTS
Unlike traditional TTS systems that convert text into discrete speech tokens (like VQ-VAE indices), VoxCPM directly generates continuous speech representations via an end-to-end diffusion autoregressive architecture. It bypasses discrete tokenization to achieve higher naturalness and expressiveness [README.md:37-39]().

### Voice Design
A feature in VoxCPM2 that allows creating a new voice from a natural-language description (e.g., gender, age, tone, emotion) without providing any reference audio [README.md:44-44](). This is implemented by parsing descriptions provided in parentheses at the start of the input text [README_zh.md:145-147]().

### Controllable Cloning
A mode where the model clones the timbre from a `reference_wav_path` but allows the user to steer the emotion, pace, or style using natural language control instructions [README.md:45-45]().

### Ultimate Cloning
The highest fidelity cloning mode where the user provides both `prompt_wav_path` and `prompt_text`. The model performs a "seamless continuation" of the provided audio, preserving vocal nuances like rhythm and style [README.md:46-46]().

---

## Architectural Components

### Text-Semantic LM (Base LM)
The first stage of the pipeline, responsible for processing text and generating high-level semantic features.
*   **Code Entity:** `self.base_lm` in `VoxCPM2Model` [src/voxcpm/model/voxcpm2.py:183-184]().
*   **Backbone:** Based on `MiniCPMModel` [src/voxcpm/model/voxcpm2.py:47-47]().

### Residual Acoustic LM
A secondary language model that refines the semantic features into detailed acoustic representations.
*   **Code Entity:** `self.residual_lm` in `VoxCPM2Model` [src/voxcpm/model/voxcpm2.py:198-198]().
*   **Configuration:** Uses a specific number of layers (default 8 for V2) defined by `residual_lm_num_layers` [src/voxcpm/model/voxcpm2.py:124-124]().

### Local Encoder (LocEnc)
Encodes raw audio features from the VAE into the hidden dimension used by the language models.
*   **Code Entity:** `VoxCPMLocEnc` [src/voxcpm/modules/locenc.py:1-10]() (referenced in [src/voxcpm/model/voxcpm2.py:209-209]()).
*   **Function:** Bridges the gap between audio feature space and LM embedding space.

### Local DiT (Diffusion Transformer)
A transformer-based diffusion model that converts acoustic features into high-fidelity latent representations.
*   **Code Entity:** `VoxCPMLocDiTV2` [src/voxcpm/model/voxcpm2.py:45-45]().
*   **Framework:** Wrapped in a `UnifiedCFM` (Conditional Flow Matching) module [src/voxcpm/model/voxcpm2.py:219-224]().

### Audio VAE
The Variational Autoencoder responsible for encoding audio into latents and decoding them back to waveforms. VoxCPM2 uses an asymmetric design (16kHz input to 48kHz output) with built-in super-resolution [README.md:47-47]().
*   **Code Entity:** `AudioVAEV2` [src/voxcpm/model/voxcpm2.py:42-42]().

### System Data Flow
The following diagram illustrates how data flows through these entities during inference.

**Inference Pipeline Flow**
```mermaid
graph TD
    subgraph "Input Space"
        Text["Input Text"]
        RefWav["reference_wav_path"]
    end

    subgraph "Language Modeling Stage"
        Tokenizer["LlamaTokenizerFast"]
        BaseLM["base_lm (MiniCPMModel)"]
        ResLM["residual_lm (MiniCPMModel)"]
    end

    subgraph "Acoustic Generation Stage"
        LocEnc["feat_encoder (VoxCPMLocEnc)"]
        LocDiT["feat_decoder (UnifiedCFM/LocDiTV2)"]
        FSQ["fsq_layer (ScalarQuantizationLayer)"]
    end

    subgraph "Audio Synthesis Stage"
        VAE["audio_vae (AudioVAEV2)"]
        Output["48kHz Audio Output"]
    end

    Text --> Tokenizer
    Tokenizer --> BaseLM
    RefWav -- "16kHz" --> VAE
    VAE -- "Latents" --> LocEnc
    LocEnc -- "Projection" --> BaseLM
    BaseLM --> FSQ
    FSQ --> ResLM
    ResLM --> LocDiT
    LocDiT --> VAE
    VAE -- "Decode" --> Output

    style BaseLM stroke-width:2px
    style ResLM stroke-width:2px
    style LocDiT stroke-width:2px
```
**Sources:** [src/voxcpm/model/voxcpm2.py:157-236](), [README.md:37-50]().

---

## Training & Fine-tuning Terms

### CFG (Classifier-Free Guidance)
A technique used during inference to improve the alignment between the generated audio and the input text or voice design description.
*   **Parameter:** `cfg_value` (recommended range around 2.0) [README.md:110-110]().

### LoRA (Low-Rank Adaptation)
A parameter-efficient fine-tuning method supported for the LM, DiT, and projection layers to adapt the model to specific voices or styles.
*   **Config:** `LoRAConfig` [src/voxcpm/model/voxcpm2.py:138-152]().
*   **Application:** Implemented via `LoRALinear` and `apply_lora_to_named_linear_modules` [src/voxcpm/modules/layers/lora.py:9-131]().

### ZipEnhancer
An external denoising and enhancement model used to clean up reference audio (removing background noise, etc.) before it is used for cloning.
*   **Model ID:** `iic/speech_zipenhancer_ans_multiloss_16k_base` [scripts/train_voxcpm_finetune.py:183-185]().

### BatchProcessor
A utility class used during training to handle the preparation of audio and text features, including VAE encoding and sequence padding.
*   **Code Entity:** `BatchProcessor` [scripts/train_voxcpm_finetune.py:177-182]().

---

## Code Entity Mapping

This diagram maps natural language concepts to the specific Python classes and configuration objects used in the codebase.

**Concept to Code Mapping**
```mermaid
classDiagram
    class "Core Interface" {
        VoxCPM (core.py)
        generate()
        generate_streaming()
    }
    class "Model Backbone" {
        VoxCPM2Model (voxcpm2.py)
        MiniCPMModel (minicpm4/model.py)
    }
    class "Diffusion Engine" {
        UnifiedCFM (locdit.py)
        VoxCPMLocDiTV2 (locdit.py)
    }
    class "Configurations" {
        VoxCPMConfig (voxcpm2.py)
        LoRAConfig (voxcpm2.py)
        MiniCPM4Config (minicpm4/config.py)
    }
    class "Audio Processing" {
        AudioVAEV2 (audiovae.py)
        ScalarQuantizationLayer (scalar_quantization_layer.py)
    }

    "Core Interface" ..> "Model Backbone" : orchestrates
    "Model Backbone" ..> "Configurations" : initialized by
    "Model Backbone" ..> "Diffusion Engine" : contains
    "Model Backbone" ..> "Audio Processing" : uses for latents
```
**Sources:** [src/voxcpm/model/voxcpm2.py:157-165](), [src/voxcpm/modules/layers/scalar_quantization_layer.py:5-26](), [scripts/train_voxcpm_finetune.py:32-41]().

---

## Technical Abbreviations

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **GQA** | Grouped Query Attention | Efficient attention mechanism used in the MiniCPM backbone. | [src/voxcpm/model/voxcpm2.py:104-104]() |
| **FSQ** | Finite Scalar Quantization | A quantization layer used to compress hidden representations between LM stages. | [src/voxcpm/modules/layers/scalar_quantization_layer.py:5-5]() |
| **RTF** | Real-Time Factor | Ratio of processing time to audio duration (e.g., 0.13 means 1s of audio takes 0.13s to generate). | [README.md:49-49]() |
| **muP** | Maximal Update Parameterization | A scaling method for stable training and transfer of hyperparameters across model sizes. | [src/voxcpm/model/voxcpm2.py:47-47]() |
| **LocEnc** | Local Encoder | The module responsible for encoding local audio features. | [src/voxcpm/modules/locenc.py:1-10]() |

**Sources:** [src/voxcpm/model/voxcpm2.py:1-200](), [README.md:1-60]().