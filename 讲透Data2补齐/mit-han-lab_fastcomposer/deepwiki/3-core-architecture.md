<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fastcomposer · page 3 Core Architecture · fetched 2026-11-22 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fastcomposer/model.py](fastcomposer/model.py)
- [fastcomposer/pipeline.py](fastcomposer/pipeline.py)

</details>



## Purpose and Scope

This document provides an overview of FastComposer's core architectural components and their interactions. It covers the major building blocks that enable tuning-free multi-subject image generation, including the model structure, encoding mechanisms, and the fusion strategy that combines text and image information.

For detailed implementation of the model components, see [FastComposerModel](#3.1). For the inference pipeline and delayed conditioning mechanism, see [Pipeline System](#3.2). For data preprocessing and tokenization, see [Data Processing](#3.3).

## System Overview

FastComposer extends Stable Diffusion with custom components that enable personalized, multi-subject image generation without fine-tuning. The architecture consists of three major subsystems:

1. **Encoding Layer** - Processes text prompts and reference images into embeddings
2. **Fusion Layer** - Combines text and image embeddings at special token positions
3. **Generation Layer** - Denoises latents conditioned on fused embeddings

The system operates in two modes: **training** (fine-tunes components with localization supervision) and **inference** (generates images using delayed conditioning).

### Component Hierarchy

```mermaid
graph TB
    subgraph Orchestrators["System Orchestrators"]
        FCM["FastComposerModel<br/>(Training)"]
        PIPE["StableDiffusionFastCompposerPipeline<br/>(Inference)"]
    end
    
    subgraph Encoding["Encoding Components"]
        TE["FastComposerTextEncoder<br/>model.py:191-278"]
        IE["FastComposerCLIPImageEncoder<br/>model.py:45-91"]
    end
    
    subgraph Fusion["Fusion Component"]
        PF["FastComposerPostfuseModule<br/>model.py:163-188"]
    end
    
    subgraph Generation["Generation Components"]
        UNET["UNet2DConditionModel<br/>(from diffusers)"]
        VAE["AutoencoderKL<br/>(from diffusers)"]
    end
    
    subgraph Training["Training Enhancements"]
        ATTN["Cross-Attention Capture<br/>model.py:280-322"]
        LOC["BalancedL1Loss<br/>model.py:325-348"]
    end
    
    FCM --> TE
    FCM --> IE
    FCM --> PF
    FCM --> UNET
    FCM --> VAE
    FCM --> ATTN
    FCM --> LOC
    
    PIPE --> TE
    PIPE --> IE
    PIPE --> PF
    PIPE --> UNET
    PIPE --> VAE
    
    TE --> PF
    IE --> PF
    PF --> UNET
    UNET --> VAE
    
    ATTN --> LOC
```

**Sources:** [fastcomposer/model.py:418-494](), [fastcomposer/pipeline.py:16-46]()

## Core Components

### FastComposerModel

The `FastComposerModel` class serves as the primary orchestrator during training. It owns and coordinates all model components:

| Component | Type | Role |
|-----------|------|------|
| `text_encoder` | `FastComposerTextEncoder` | Encodes text prompts to embeddings |
| `image_encoder` | `FastComposerCLIPImageEncoder` | Extracts visual features from reference images |
| `postfuse_module` | `FastComposerPostfuseModule` | Fuses text and image embeddings |
| `unet` | `UNet2DConditionModel` | Denoises latents with cross-attention |
| `vae` | `AutoencoderKL` | Encodes/decodes between pixel and latent space |

The model is instantiated from pretrained Stable Diffusion components via `FastComposerModel.from_pretrained(args)`, which loads the base models and wraps the text encoder and image encoder with FastComposer-specific functionality.

**Sources:** [fastcomposer/model.py:418-478]()

### FastComposerTextEncoder

A modified CLIP text encoder that outputs text embeddings without performing object fusion. The fusion is delegated to the `PostfuseModule`. The encoder inherits from `CLIPPreTrainedModel` and wraps the CLIP text transformer:

```mermaid
graph LR
    IDS["input_ids<br/>(token indices)"] --> EMB["embeddings layer"]
    EMB --> ENC["CLIP encoder<br/>(12 transformer layers)"]
    ENC --> NORM["final_layer_norm"]
    NORM --> HS["hidden_states<br/>(sequence embeddings)"]
    NORM --> POOL["pooled_output<br/>(EOS token)"]
```

The encoder produces sequence-level embeddings that preserve positional information for token-level fusion.

**Sources:** [fastcomposer/model.py:191-278]()

### FastComposerCLIPImageEncoder

Extracts visual features from reference subject images using CLIP's vision model:

```mermaid
graph LR
    PIX["object_pixel_values<br/>(b, num_objects, 3, h, w)"] --> RESIZE["Resize to 224x224<br/>(if needed)"]
    RESIZE --> NORM["Vision normalization<br/>CLIP statistics"]
    NORM --> VM["vision_model<br/>CLIP ViT-L/14"]
    VM --> PROJ["visual_projection"]
    PROJ --> EMB["object_embeds<br/>(b, num_objects, 1, 768)"]
```

The encoder processes multiple reference images in batch, producing one embedding per subject.

**Sources:** [fastcomposer/model.py:45-91]()

### FastComposerPostfuseModule

The core innovation that fuses text and image embeddings at special token positions marked by `<|image|>` placeholders:

```mermaid
graph TB
    subgraph Inputs["Inputs"]
        TE_OUT["text_embeds<br/>(b, seq_len, 768)"]
        OE["object_embeds<br/>(b, num_objects, 1, 768)"]
        MASK["image_token_mask<br/>(boolean mask)"]
    end
    
    subgraph FusionLogic["Fusion Logic"]
        EXT["Extract embeddings<br/>at masked positions"]
        CAT["Concatenate<br/>text + object features"]
        MLP1["mlp1<br/>(1536 -> 768)"]
        ADD["Add residual<br/>(text embedding)"]
        MLP2["mlp2<br/>(768 -> 768, residual)"]
        LN["layer_norm"]
    end
    
    subgraph Output["Output"]
        FUSED["fused_embeds<br/>(b, seq_len, 768)"]
    end
    
    TE_OUT --> EXT
    MASK --> EXT
    OE --> CAT
    EXT --> CAT
    CAT --> MLP1
    MLP1 --> ADD
    TE_OUT --> ADD
    ADD --> MLP2
    MLP2 --> LN
    LN --> FUSED
```

The module performs element-wise fusion at specific token positions rather than replacing tokens entirely, preserving contextual information from the text encoder.

**Sources:** [fastcomposer/model.py:163-188](), [fastcomposer/model.py:128-160]()

## Training Architecture

During training, the model processes batches with multiple subjects and uses localization supervision:

```mermaid
graph TB
    subgraph Input["Training Batch"]
        PIX["pixel_values<br/>(target images)"]
        TXT["input_ids<br/>(tokenized prompts)"]
        OBJ["object_pixel_values<br/>(reference subjects)"]
        SEG["object_segmaps<br/>(localization masks)"]
    end
    
    subgraph Forward["Forward Pass"]
        VAE_ENC["VAE Encoder<br/>pixel -> latent"]
        NOISE["Add noise<br/>at timestep t"]
        IMG_ENC["Image Encoder<br/>extract object features"]
        TXT_ENC["Text Encoder<br/>tokenize & embed"]
        FUSE["PostFuse<br/>merge features"]
        UNET_FWD["UNet Forward<br/>predict noise"]
    end
    
    subgraph Loss["Loss Computation"]
        MSE["MSE Loss<br/>(predicted vs target noise)"]
        ATTN_MAP["Extract cross-attention<br/>from UNet layers"]
        BAL_L1["BalancedL1Loss<br/>(attention vs segmaps)"]
        TOTAL["Total Loss<br/>denoise + λ * localization"]
    end
    
    PIX --> VAE_ENC
    VAE_ENC --> NOISE
    OBJ --> IMG_ENC
    TXT --> TXT_ENC
    IMG_ENC --> FUSE
    TXT_ENC --> FUSE
    FUSE --> UNET_FWD
    NOISE --> UNET_FWD
    
    UNET_FWD --> MSE
    UNET_FWD --> ATTN_MAP
    ATTN_MAP --> BAL_L1
    SEG --> BAL_L1
    MSE --> TOTAL
    BAL_L1 --> TOTAL
```

### Object Localization Supervision

The localization loss encourages cross-attention maps to focus on correct spatial regions:

| Component | Purpose | Location |
|-----------|---------|----------|
| `unet_store_cross_attention_scores` | Intercepts attention computations | [model.py:280-322]() |
| `BalancedL1Loss` | Computes balanced foreground/background loss | [model.py:325-348]() |
| `get_object_localization_loss` | Aggregates loss across UNet layers | [model.py:401-415]() |

The loss is computed as: `loss = Σ(attention × background) / |background| - Σ(attention × object) / |object|`, encouraging attention to concentrate on object regions and avoid background.

**Sources:** [fastcomposer/model.py:496-584](), [fastcomposer/model.py:280-416]()

## Inference Architecture

During inference, the `StableDiffusionFastCompposerPipeline` orchestrates generation with delayed conditioning:

```mermaid
graph TB
    subgraph InputPrep["Input Preparation"]
        PROMPT["Text prompt with<br/>&lt;|image|&gt; tokens"]
        REF["Reference images"]
        TOK["Tokenize & extract<br/>image token positions"]
        ENC_IMG["Encode reference<br/>images"]
        ENC_TXT_ONLY["Encode text-only<br/>version (no img)"]
        ENC_AUG["Encode augmented<br/>version (with img)"]
    end
    
    subgraph Denoising["Denoising Loop"]
        INIT["Initialize latents<br/>(random noise)"]
        STEP["Current step i"]
        CHECK{"i <= α * num_steps?"}
        TEXT_ONLY["Use text-only<br/>conditioning"]
        FULL_COND["Use augmented<br/>conditioning"]
        UNET_PRED["UNet prediction"]
        SCHED["Scheduler step<br/>update latents"]
        NEXT{"More steps?"}
    end
    
    subgraph Output["Output Generation"]
        VAE_DEC["VAE Decoder"]
        IMG_OUT["Generated image"]
    end
    
    PROMPT --> TOK
    REF --> ENC_IMG
    PROMPT --> ENC_TXT_ONLY
    TOK --> ENC_AUG
    ENC_IMG --> ENC_AUG
    
    ENC_TXT_ONLY --> INIT
    ENC_AUG --> INIT
    INIT --> STEP
    STEP --> CHECK
    CHECK -->|"Yes (early steps)"| TEXT_ONLY
    CHECK -->|"No (late steps)"| FULL_COND
    TEXT_ONLY --> UNET_PRED
    FULL_COND --> UNET_PRED
    UNET_PRED --> SCHED
    SCHED --> NEXT
    NEXT -->|Yes| STEP
    NEXT -->|No| VAE_DEC
    VAE_DEC --> IMG_OUT
```

### Delayed Conditioning Strategy

The `alpha_` parameter (default 0.7) controls when subject conditioning begins:

- **Steps 0 to (1-α) × num_steps**: Text-only conditioning establishes layout and composition
- **Steps (1-α) × num_steps to num_steps**: Full text+image conditioning preserves subject identity

This two-phase approach prevents subject overfitting while maintaining editability.

**Sources:** [fastcomposer/pipeline.py:112-371](), [fastcomposer/pipeline.py:282-307]()

## Token Masking and Embedding Injection

FastComposer uses special tokens to mark where subject embeddings should be injected:

```mermaid
graph LR
    subgraph Tokenization["Special Tokenization"]
        RAW["'a dog and a cat'"]
        MARKED["'a dog <|image|> and a cat <|image|>'"]
        CLEAN["Clean: [a, dog, and, a, cat]"]
        MASK["Mask: [F, T, F, F, T]"]
    end
    
    subgraph Embedding["Embedding Process"]
        TXT_EMB["Text embeddings<br/>(CLIP encoder)"]
        OBJ_EMB["Object embeddings<br/>(Image encoder)"]
        SCATTER["Fuse at mask=True<br/>positions"]
        FINAL["Final embeddings"]
    end
    
    RAW --> MARKED
    MARKED --> CLEAN
    MARKED --> MASK
    CLEAN --> TXT_EMB
    OBJ_EMB --> SCATTER
    TXT_EMB --> SCATTER
    MASK --> SCATTER
    SCATTER --> FINAL
```

The tokenizer (defined by `special_tokenizer` with `image_token_id`) identifies `<|image|>` tokens and creates a boolean mask marking the preceding token positions where object embeddings should be fused.

**Sources:** [fastcomposer/pipeline.py:49-80](), [fastcomposer/model.py:94-125]()

## Model Conversion Flow

The system supports conversion between training and inference representations:

| Method | Direction | Purpose |
|--------|-----------|---------|
| `FastComposerModel.to_pipeline()` | Model → Pipeline | Wraps trained model for inference |
| `convert_model_to_pipeline()` | Checkpoint → Pipeline | Loads saved weights into pipeline |

The conversion process transfers the following components:
- Text encoder (with learned parameters)
- Image encoder (with learned parameters)
- PostFuse module (learned fusion weights)
- UNet (with potential LoRA adapters)
- VAE (typically frozen)

**Sources:** [fastcomposer/model.py:479-494]()

## Parameter Efficiency: LoRA Integration

FastComposer supports Low-Rank Adaptation (LoRA) for parameter-efficient training. While not implemented in the core model classes, the training system can inject LoRA adapters into:

- Text encoder attention layers
- Image encoder (specific layers configurable)
- UNet cross-attention layers

This reduces trainable parameters from ~860M to ~2-10M, enabling faster training and reduced storage requirements.

**Sources:** Based on training configuration (see [Training Configuration](#4.4) for details)

## Summary

FastComposer's architecture extends Stable Diffusion with three key innovations:

1. **Dual Encoding**: Separate pathways for text (CLIP text encoder) and images (CLIP vision encoder)
2. **Position-Aware Fusion**: PostFuse module merges features at specific token positions using MLPs
3. **Delayed Conditioning**: Two-phase inference separates layout generation from identity preservation

The modular design allows independent training of components, with optional LoRA for efficiency and localization loss for spatial accuracy. The system maintains compatibility with Stable Diffusion's pipeline interface while adding multi-subject capabilities.

---

