<!-- source: DeepWiki mcp.deepwiki.com · repo mlfoundations/open_clip · page 2 Model Architecture · fetched 2026-11-19 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/open_clip/__init__.py](src/open_clip/__init__.py)
- [src/open_clip/coca_model.py](src/open_clip/coca_model.py)
- [src/open_clip/factory.py](src/open_clip/factory.py)
- [src/open_clip/model.py](src/open_clip/model.py)
- [src/open_clip/modified_resnet.py](src/open_clip/modified_resnet.py)
- [src/open_clip/timm_model.py](src/open_clip/timm_model.py)
- [src/open_clip/transformer.py](src/open_clip/transformer.py)
- [src/open_clip/utils.py](src/open_clip/utils.py)
- [src/open_clip_train/precision.py](src/open_clip_train/precision.py)

</details>



This document provides an overview of the OpenCLIP model architecture, its key components, and the various model variants available. For more detailed information about specific components, please refer to the dedicated pages on [CLIP Model](#2.1), [CoCa Model](#2.2), [Vision Encoders](#2.3), [Text Encoders](#2.4), and [Hugging Face Integration](#2.5).

## Overview

OpenCLIP implements the Contrastive Language-Image Pre-training (CLIP) architecture and its variants. At its core, CLIP consists of two parallel neural networks:

1. A vision encoder that processes images.
2. A text encoder that processes text.
3. A mechanism to compute similarity between vision and text embeddings, typically involving a `logit_scale` [src/open_clip/model.py:246-248]().

The model aligns visual and textual representations in a shared multimodal embedding space, enabling zero-shot image classification and cross-modal retrieval.

## High-Level Architecture

Title: OpenCLIP High-Level Architecture

```mermaid
graph TD
    Image["Image Input"] --> VisionEncoder["Vision Encoder"]
    Text["Text Input"] --> TextEncoder["Text Encoder"]
    VisionEncoder --> ImageEmbedding["Image Embedding"]
    TextEncoder --> TextEmbedding["Text Embedding"]
    ImageEmbedding --> |"Scaled by logit_scale"| Similarity(("Cosine Similarity"))
    TextEmbedding --> Similarity
    Similarity --> ContrastiveLoss["Contrastive Loss"]

    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class VisionEncoder,TextEncoder,ImageEmbedding,TextEmbedding,Similarity component;
```

Sources: [src/open_clip/model.py:222-305](), [src/open_clip/model.py:411-431]()

## Model Variants

OpenCLIP implements three main model variants, each with different architectures and capabilities:

Title: OpenCLIP Model Variants

```mermaid
classDiagram
    class CLIP {
        +visual: VisionTransformer | ModifiedResNet | TimmModel
        +transformer: TextTransformer
        +token_embedding: nn.Embedding
        +positional_embedding: nn.Parameter
        +ln_final: LayerNorm
        +text_projection: nn.Parameter
        +logit_scale: nn.Parameter
        +encode_image()
        +encode_text()
        +forward()
    }
    
    class CustomTextCLIP {
        +visual: VisionTransformer | ModifiedResNet | TimmModel
        +text: TextTransformer | HFTextEncoder
        +logit_scale: nn.Parameter
        +encode_image()
        +encode_text()
        +forward()
    }
    
    class CoCa {
        +visual: VisionTransformer | ModifiedResNet | TimmModel
        +text: TextTransformer | HFTextEncoder
        +text_decoder: MultimodalTransformer
        +logit_scale: nn.Parameter
        +encode_image()
        +encode_text()
        +forward()
    }
    
    class nn.Module {
        +forward()
    }
    
    nn.Module <|-- CLIP
    nn.Module <|-- CustomTextCLIP
    nn.Module <|-- CoCa
```

Sources: [src/open_clip/model.py:222-431](), [src/open_clip/model.py:434-614](), [src/open_clip/coca_model.py:56-111]()

### CLIP
The standard `CLIP` class [src/open_clip/model.py:222-223]() where the text encoder components (transformer, embeddings) are directly integrated. It uses a `logit_scale` parameter to control the sharpness of the similarity distribution [src/open_clip/model.py:246-248](). For details, see [CLIP Model](#2.1).

### CustomTextCLIP
The `CustomTextCLIP` class [src/open_clip/model.py:434-435]() provides a modular design where the text tower is a separate `nn.Module`. This allows for plugging in different text architectures like `HFTextEncoder`. For details, see [CLIP Model](#2.1).

### CoCa (Contrastive Captioners)
The `CoCa` class [src/open_clip/coca_model.py:56-57]() extends CLIP by adding a `text_decoder` (a `MultimodalTransformer`) [src/open_clip/coca_model.py:95-100](). This enables generative tasks like image captioning alongside contrastive learning. For details, see [CoCa Model](#2.2).

## Vision Encoders

OpenCLIP supports multiple vision encoder architectures, which are instantiated via `_build_vision_tower` [src/open_clip/model.py:135-140](). For details, see [Vision Encoders](#2.3).

Title: Vision Encoder Types and Flow

```mermaid
graph TD
    ImageInput["Image Input"] --> VisionChoice{"Vision Type?"}
    
    VisionChoice -->|"ViT"| VT["VisionTransformer"]
    VisionChoice -->|"ResNet"| MR["ModifiedResNet"]
    VisionChoice -->|"Timm"| TM["TimmModel adapter"]
    
    VT --> ProcessImage["1. PatchDropout / Conv Projection"]
    ProcessImage --> TransformerBlocks["2. Transformer blocks (Attention)"]
    TransformerBlocks --> PoolFeatures["3. AttentionalPooler or Global Pool"]
    PoolFeatures --> ImageEmbedding["Image Embedding"]
    
    MR --> ResNetProcess["Stem -> Bottleneck Blocks"]
    ResNetProcess --> MR_Pool["AttentionPool2d"]
    MR_Pool --> ImageEmbedding
    
    TM --> TimmTrunk["timm.create_model() trunk"]
    TimmTrunk --> TimmHead["Custom Head / Proj"]
    TimmHead --> ImageEmbedding
```

Sources: [src/open_clip/model.py:135-171](), [src/open_clip/transformer.py:515-550](), [src/open_clip/modified_resnet.py:87-128](), [src/open_clip/timm_model.py:25-105]()

### Vision Transformer (ViT)
The `VisionTransformer` [src/open_clip/transformer.py:515]() uses patch-based embeddings and standard transformer blocks. It supports advanced features like `PatchDropout` [src/open_clip/transformer.py:48]() and `AttentionalPooler` [src/open_clip/transformer.py:438]().

### Modified ResNet
The `ModifiedResNet` [src/open_clip/modified_resnet.py:87]() includes a 3-layer stem [src/open_clip/modified_resnet.py:108-116]() and replaces global average pooling with an `AttentionPool2d` layer [src/open_clip/modified_resnet.py:127]().

### Timm Models
The `TimmModel` adapter [src/open_clip/timm_model.py:25]() wraps models from the `timm` library, allowing OpenCLIP to use architectures like ConvNeXt or EfficientNet as vision backbones.

## Text Encoders

Text encoders are instantiated via `_build_text_tower` [src/open_clip/model.py:174-179](). For details, see [Text Encoders](#2.4).

Title: Text Encoder Types and Flow

```mermaid
graph TD
    TextInput["Text Input"] --> TextChoice{"Text Encoder Type?"}
    
    TextChoice -->|"Native"| TT["TextTransformer"]
    TextChoice -->|"Hugging Face"| HF["HFTextEncoder"]
    
    TT --> Embed["1. Token + Pos Embedding"]
    Embed --> Blocks["2. Transformer blocks (Causal)"]
    Blocks --> Pool["3. text_global_pool (e.g. argmax/EOS)"]
    Pool --> TextEmbedding["Text Embedding"]
    
    HF --> HFModel["hf_model (e.g. BERT/RoBERTa)"]
    HFModel --> HFPool["HF Pooler (mean/cls/attentional)"]
    HFPool --> TextEmbedding
```

Sources: [src/open_clip/model.py:174-219](), [src/open_clip/transformer.py:858-925](), [src/open_clip/hf_model.py:28-105]()

### Text Transformer
The native `TextTransformer` [src/open_clip/transformer.py:858]() implements a standard GPT-style causal transformer. It uses `text_global_pool` [src/open_clip/transformer.py:406]() to extract features, typically from the EOS token position.

### Hugging Face Text Encoder
The `HFTextEncoder` [src/open_clip/hf_model.py:28]() acts as a wrapper for Hugging Face `transformers` models. It handles the mapping of HF hidden states to CLIP embeddings via custom pooling and projection layers. For details, see [Hugging Face Integration](#2.5).

## Model Configuration

OpenCLIP uses dataclasses to define model hyperparameters. These are often loaded from JSON files in `src/open_clip/model_configs/` [src/open_clip/factory.py:26]().

*   **`CLIPVisionCfg`**: Defines vision tower parameters like `patch_size`, `layers`, `width`, and `timm_model_name` [src/open_clip/model.py:37-75]().
*   **`CLIPTextCfg`**: Defines text tower parameters like `context_length`, `vocab_size`, and `hf_model_name` [src/open_clip/model.py:77-115]().
*   **`MultimodalCfg`**: Extends text config for `CoCa` specific decoder settings like `n_queries` [src/open_clip/coca_model.py:22-27]().

## Model Creation Process

The `create_model` factory function [src/open_clip/factory.py:246]() orchestrates model assembly by fetching configurations via `get_model_config` [src/open_clip/factory.py:137]() and dispatching to the appropriate builder functions.

Title: Model Creation Flow

```mermaid
flowchart TD
    Start([create_model]) --> GetCfg[get_model_config]
    GetCfg --> ModelChoice{"model_type?"}
    
    ModelChoice -->|"coca"| BuildCoCa[CoCa]
    ModelChoice -->|"custom_text"| BuildCustom[CustomTextCLIP]
    ModelChoice -->|"default"| BuildCLIP[CLIP]
    
    BuildCoCa --> BV[_build_vision_tower]
    BuildCoCa --> BT[_build_text_tower]
    BuildCoCa --> BD[_build_text_decoder_tower]
    
    BuildCustom --> BV
    BuildCustom --> BT
    
    BuildCLIP --> BV
    BuildCLIP --> TextComp[TextTransformer components]
```

Sources: [src/open_clip/factory.py:246-340](), [src/open_clip/model.py:135-219](), [src/open_clip/coca_model.py:30-53]()

---

