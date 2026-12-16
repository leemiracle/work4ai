<!-- source: DeepWiki mcp.deepwiki.com · repo ostris/ai-toolkit · page 12 Supported Model Architectures · fetched 2026-11-19 -->

# Supported Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/examples/train_lora_flux_24gb.yaml](config/examples/train_lora_flux_24gb.yaml)
- [config/examples/train_lora_flux_schnell_24gb.yaml](config/examples/train_lora_flux_schnell_24gb.yaml)
- [extensions_built_in/diffusion_models/__init__.py](extensions_built_in/diffusion_models/__init__.py)
- [requirements.txt](requirements.txt)

</details>



This document catalogs all model architectures supported by AI Toolkit, their unique features, requirements, and loading mechanisms. For training-specific features and configuration of these models, see [Job Execution Framework](#3). For video model specifics, see [Wan Video Models](#12.4). For specialized pipelines, see [Multimodal and Specialized Models](#12.5).

## Architecture Overview

AI Toolkit supports multiple diffusion model architectures through a unified abstraction layer. All architectures inherit from `BaseModel` and implement a consistent interface for training, inference, and model management. The system includes both core architectures implemented in `StableDiffusion` and extension models registered through the `AI_TOOLKIT_MODELS` registry.

**Sources:** [toolkit/models/base_model.py:98-151](), [extensions_built_in/diffusion_models/__init__.py:24-66](), [toolkit/stable_diffusion_model.py:144-154]()

---

## Model Discovery and Registration

Extension models are registered in the global `AI_TOOLKIT_MODELS` list in `extensions_built_in/diffusion_models/__init__.py`. This list is used by the toolkit to dispatch the correct implementation based on the `arch` string in the configuration via `get_model_class()`.

### Model Registration Map
```mermaid
graph TB
    Registry["AI_TOOLKIT_MODELS<br/>extensions_built_in/diffusion_models/__init__.py"]
    UI["Web UI Options<br/>ui/src/app/jobs/new/options.ts"]

    subgraph "Extension Models (AI_TOOLKIT_MODELS)"
        Chroma["ChromaModel<br/>ChromaRadianceModel"]
        HiDream["HidreamModel<br/>HidreamE1Model<br/>HidreamO1Model"]
        FLite["FLiteModel"]
        OmniGen["OmniGen2Model"]
        FluxK["FluxKontextModel"]
        Wan22["Wan225bModel<br/>Wan2214bModel<br/>Wan2214bI2VModel"]
        Qwen["QwenImageModel<br/>QwenImageEditModel<br/>QwenImageEditPlusModel<br/>QwenImage2Model"]
        MingImage["MingImageModel"]
        Flux2["Flux2Model<br/>Flux2Klein4BModel<br/>Flux2Klein9BModel"]
        ZImage["ZImageModel<br/>ZImageL2PModel"]
        LTX2["LTX2Model<br/>LTX23Model<br/>LTX25Model"]
        ZetaChroma["ZetaChromaModel"]
        Ernie["ErnieImageModel"]
        Nucleus["NucleusImageModel"]
        Anima["AnimaModel"]
        Ideogram["Ideogram4Model"]
        PRX["PRXPixelT2IModel"]
        Krea["Krea2Model"]
        Boogu["BooguImageModel<br/>BooguImageEditModel"]
        MageFlow["MageFlowModel<br/>MageFlowEditModel"]
        MiniMax["MinimaxH3Model<br/>MinimaxH3Ref2VAModel<br/>MinimaxH3FastModel"]
    end

    UI -->|"name matches arch"| Registry
    Registry --> Chroma
    Registry --> HiDream
    Registry --> FLite
    Registry --> OmniGen
    Registry --> FluxK
    Registry --> Wan22
    Registry --> Qwen
    Registry --> MingImage
    Registry --> Flux2
    Registry --> ZImage
    Registry --> LTX2
    Registry --> ZetaChroma
    Registry --> Ernie
    Registry --> Nucleus
    Registry --> Anima
    Registry --> Ideogram
    Registry --> PRX
    Registry --> Krea
    Registry --> Boogu
    Registry --> MageFlow
    Registry --> MiniMax
```
**Sources:** [extensions_built_in/diffusion_models/__init__.py:26-66](), [toolkit/util/get_model.py:74]()

The registry allows adding new models without modifying core code. Each model class defines its `arch` attribute (e.g., `arch = "minimax_h3"`). Resident components are often wrapped using `_adopt_v2` to ensure they implement `OstrisModelMixin` for consistent inference pooling and hot-swapping.

**Sources:** [toolkit/stable_diffusion_model.py:106-120](), [toolkit/stable_diffusion_model.py:123-140](), [extensions_built_in/diffusion_models/minimax_h3/src/transformer.py:33-33]()

---

## Model Architecture Catalog

### Core and Web UI Defined Models

The toolkit UI defines specific configurations for various architectures, setting defaults for samplers, noise schedulers, and quantization.

| Architecture | Label | Group | Default Path |
|:-------------|:------|:------|:-------------|
| `flux` | FLUX.1 | image | `black-forest-labs/FLUX.1-dev` |
| `flux_kontext` | FLUX.1-Kontext-dev | instruction | `black-forest-labs/FLUX.1-Kontext-dev` |
| `flex1` | Flex.1 | image | `ostris/Flex.1-alpha` |
| `flex2` | Flex.2 | image | `ostris/Flex.2-preview` |
| `wan21:1b` | Wan 2.1 (1.3B) | video | `Wan-AI/Wan2.1-T2V-1.3B-Diffusers` |
| `minimax_h3` | MiniMax-H3 | video | `MiniMaxAI/MiniMax-H3` |
| `chroma` | Chroma | image | `lodestones/Chroma1-Base` |
| `zeta_chroma` | Zeta Chroma | experimental | `lodestones/Zeta-Chroma` |

**Sources:** [extensions_built_in/diffusion_models/__init__.py:26-66](), [toolkit/config_modules.py:154-185]()

---

## Stable Diffusion Family

This group includes the classic UNet-based models and the foundation for the toolkit's LoRA implementation.

- **SD1.5, SDXL**: Foundation models using `UNet2DConditionModel` and `AutoencoderKL`.
- **SSD and Vega**: Optimized variants of the SDXL architecture.

For details on training setup and keymap handling for these models, see [Stable Diffusion Family](#12.1).

**Sources:** [toolkit/stable_diffusion_model.py:47-57](), [toolkit/stable_diffusion_model.py:81-87]()

---

## FLUX.1 Models

The FLUX.1 family features advanced transformer architectures and extensive quantization support via `optimum.quanto` and `torchao`.

- **FLUX.1-dev / schnell**: Standard transformer models using flow matching. `schnell` requires an `assistant_lora_path` for training.
- **Flux Kontext**: Instruction-following variant allowing context-aware generation using `FluxKontextModel`.
- **Flux2 / Klein**: Updated FLUX.1 variants including the 4B and 9B Klein models.
- **Flex.1 / Flex.2**: Specialized versions by `ostris` with specific control hooks.

For details on loading, quantization, and `assistant_lora_path`, see [FLUX.1 Models](#12.2).

**Sources:** [extensions_built_in/diffusion_models/__init__.py:34-35](), [extensions_built_in/diffusion_models/__init__.py:43-45](), [toolkit/stable_diffusion_model.py:45-46](), [toolkit/stable_diffusion_model.py:64-67](), [config/examples/train_lora_flux_schnell_24gb.yaml:67-67]()

---

## PixArt and Transformer Models

This category covers high-efficiency transformer models and DiT-based architectures.

- **Chroma**: Implemented via `ChromaModel` and `ChromaRadianceModel`.
- **Krea2**: A SingleStreamDiT architecture using a Qwen3-VL-4B text encoder.
- **BooguImage**: A transformer-based architecture with an edit-specific variant.
- **Mage-Flow**: A transformer model supporting both base and edit variants.
- **Lumina2**: High-resolution transformer model.
- **AuraFlow**: Another transformer-based model.
- **CogView4**: A transformer model for image generation.

For configuration details, see [PixArt and Transformer Models](#12.3).

**Sources:** [extensions_built_in/diffusion_models/__init__.py:1-1](), [extensions_built_in/diffusion_models/__init__.py:21-23](), [extensions_built_in/diffusion_models/__init__.py:28-29](), [extensions_built_in/diffusion_models/__init__.py:58-62](), [toolkit/stable_diffusion_model.py:48-53]()

---

## Wan Video Models

The Wan series provides state-of-the-art video generation capabilities.

- **Wan 2.1 / 2.2**: Features architectures like `Wan225bModel` and `Wan2214bModel`.
- **I2V Variants**: `Wan2214bI2VModel` supports image-to-video workflows.
- **Architecture**: Often utilizes `DualWanTransformer3DModel` for multi-stage noise handling.

For details, see [Wan Video Models](#12.4).

**Sources:** [extensions_built_in/diffusion_models/__init__.py:6-6](), [extensions_built_in/diffusion_models/__init__.py:36-38]()

---

## Multimodal and Specialized Models

The toolkit supports a variety of specialized models for tasks beyond standard text-to-image.

- **HiDream**: Includes `HidreamModel`, `HidreamE1Model` (image editing), and `HidreamO1Model` (multimodal).
- **Qwen Image**: Models based on the Qwen architecture, supporting complex image editing (Edit/EditPlus variants). `QwenImage2Model` is also supported.
- **OmniGen2**: A multimodal architecture implemented via `OmniGen2Model`.
- **LTX2 / LTX23 / LTX25**: Video-centric transformer models.
- **ZImage**: Includes `ZImageModel` and `ZImageL2PModel`.
- **FLite**: A lightweight image generation model.
- **ErnieImage**: An image generation model from Baidu.
- **NucleusImage**: An image generation model from NucleusAI.
- **Ideogram4**: An image generation model from Ideogram AI.
- **PRXPixelT2I**: A text-to-image model from Photoroom.
- **MageFlow**: A transformer model supporting both base and edit variants.
- **Anima**: An image generation model from Circlestone Labs.

For details on these specialized architectures and `AdvancedPromptEmbeds` usage, see [Multimodal and Specialized Models](#12.5).

**Sources:** [extensions_built_in/diffusion_models/__init__.py:2-5](), [extensions_built_in/diffusion_models/__init__.py:7-9](), [extensions_built_in/diffusion_models/__init__.py:11-20](), [extensions_built_in/diffusion_models/__init__.py:30-33](), [extensions_built_in/diffusion_models/__init__.py:39-42](), [extensions_built_in/diffusion_models/__init__.py:46-57](), [toolkit/config_modules.py:76-77]()

---

## Audio Models

The toolkit supports specialized audio generation models like AceStep.

- **AceStep 1.5**: An audio generation model utilizing the `BaseAudioModel` interface and `AceStep15Pipeline`.
- **YuE2**: An audio model that uses a community tokenizer for training.
- **Audio Training**: Differs from image training in data processing, utilizing `AudioProcessingDTOMixin` and supporting tags like `LYRICS` and `BPM`.

For details, see [Audio Models](#12.6).

**Sources:** [README.md:68-70](), [toolkit/data_transfer_object/data_loader.py:25-25](), [toolkit/data_transfer_object/data_loader.py:67-68]()

---

## MiniMax-H3 Joint Video-Audio Model

The MiniMax-H3 is a 33B joint video+audio DiT model. It uses a unique packed-sequence geometry to handle video and audio rows in a single 1-D sequence.

### MiniMax-H3 Entity Association
```mermaid
graph LR
    Model["MinimaxH3Model<br/>minimax_h3.py"]
    Pipe["MiniMaxH3Pipeline<br/>src/pipeline.py"]
    Trans["MiniMaxH3Transformer<br/>src/transformer.py"]
    Packing["Packing Geometry<br/>src/packing.py"]
    Enc["Qwen3-VL-32B<br/>src/text_encoder.py"]

    Model --> Pipe
    Pipe --> Trans
    Pipe --> Packing
    Model --> Enc

    subgraph "Modality Tags (src/packing.py)"
        VTag["VIDEO_TAG = 0"]
        TTag["TEXT_TAG = 1"]
        ATag["AUDIO_TAG = 2"]
    end
```

- **Architecture**: Packed-sequence DiT consuming $t = 1 - \sigma$ and predicting data-ward velocity (`clean - noise`).
- **Geometry**: The `build_packed_sequence` function in `src/packing.py` manages the layout of text, keyframe conditions, audio, and target video rows.
- **Registration**: Implemented via `MinimaxH3Model`, `MinimaxH3Ref2VAModel`, and `MinimaxH3FastModel`.

For details, see [MiniMax-H3 Joint Video-Audio Model](#12.7).

**Sources:** [extensions_built_in/diffusion_models/minimax_h3/src/pipeline.py:1-19](), [extensions_built_in/diffusion_models/minimax_h3/src/packing.py:1-15](), [extensions_built_in/diffusion_models/minimax_h3/src/transformer.py:1-27](), [extensions_built_in/diffusion_models/__init__.py:63-65]()

---

## LLM Models and Text Training

The toolkit also supports training for Large Language Models (LLMs), specifically for text generation tasks.

- **Qwen2.5-Omni-7B**: An example of a supported LLM, registered as `Qwen25OmniLLM`.
- **Training Differences**: LLM training jobs differ from diffusion jobs in the UI, focusing on next-token cross-entropy loss and latent caching for text embeddings.

For details, see [LLM Models and Text Training](#12.8).

**Sources:** [README.md:73-73]()

---

