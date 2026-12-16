<!-- source: DeepWiki mcp.deepwiki.com · repo Vision-CAIR/MiniGPT-4 · page 2 Model Architecture · fetched 2026-11-19 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_configs/minigptv2_eval.yaml](eval_configs/minigptv2_eval.yaml)
- [minigpt4/common/config.py](minigpt4/common/config.py)
- [minigpt4/configs/models/minigpt_v2.yaml](minigpt4/configs/models/minigpt_v2.yaml)
- [minigpt4/datasets/builders/image_text_pair_builder.py](minigpt4/datasets/builders/image_text_pair_builder.py)
- [minigpt4/models/__init__.py](minigpt4/models/__init__.py)
- [minigpt4/models/base_model.py](minigpt4/models/base_model.py)
- [minigpt4/models/minigpt4.py](minigpt4/models/minigpt4.py)
- [minigpt4/models/minigpt_base.py](minigpt4/models/minigpt_base.py)
- [minigpt4/models/minigpt_v2.py](minigpt4/models/minigpt_v2.py)

</details>



This document explains the high-level architecture of the MiniGPT-4 and MiniGPT-v2 models, focusing on how they integrate vision and language capabilities. For specific implementation details about each model variant, see [MiniGPT-4 Architecture](#2.1) and [MiniGPT-v2 Architecture](#2.2).

## High-Level Overview

MiniGPT-4 and MiniGPT-v2 are multimodal models that connect a vision encoder with a large language model (LLM) to enable image understanding and text generation. Both models share a similar foundation but differ in how they bridge the vision and language components.

```mermaid
flowchart TD
    subgraph "Model Architecture"
        VE["Vision Encoder
        (EVA-ViT)"]
        
        subgraph "Cross-Modal Bridge"
            QF["Q-Former
            (MiniGPT-4 only)"]
            DP["Direct Projection
            (MiniGPT-v2)"]
        end
        
        LLM["Language Model
        (Vicuna/LLaMA)"]
        
        VE --> QF
        VE --> DP
        QF --> LLM
        DP --> LLM
    end
```

Sources: [minigpt4/models/minigpt_base.py:14-391](minigpt4/models/minigpt_base.py:14-391), [minigpt4/models/minigpt4.py:14-196](minigpt4/models/minigpt4.py:14-196), [minigpt4/models/minigpt_v2.py:14-140](minigpt4/models/minigpt_v2.py:14-140)

## Base Architecture

Both models extend the `MiniGPTBase` class, which provides the common foundation for initialization, image encoding, and text generation.

```mermaid
classDiagram
    class BaseModel {
        +init_vision_encoder()
        +init_llm()
        +load_checkpoint()
        +device
        +maybe_autocast()
    }
    class MiniGPTBase {
        +get_context_emb()
        +prompt_wrap()
        +preparing_embedding()
        +encode_img()*
        +generate()
        +forward()
    }
    class MiniGPT4 {
        +Qformer
        +query_tokens
        +llama_proj
        +encode_img()
    }
    class MiniGPTv2 {
        +llama_proj
        +encode_img()
    }
    
    BaseModel <|-- MiniGPTBase
    MiniGPTBase <|-- MiniGPT4
    MiniGPTBase <|-- MiniGPTv2
```

The `MiniGPTBase` class handles the initialization of both the vision encoder and language model, providing methods for:

1. Processing image inputs through the vision encoder
2. Managing context between images and text prompts
3. Generating text responses
4. Forward pass during training

Sources: [minigpt4/models/base_model.py:30-244](minigpt4/models/base_model.py:30-244), [minigpt4/models/minigpt_base.py:14-391](minigpt4/models/minigpt_base.py:14-391)

## Vision Encoder

Both models use the EVA-ViT (EVA-CLIP Giant) visual encoder to process images:

```mermaid
flowchart LR
    Image["Image Input
    (224x224 or 448x448)"] --> VE["EVA-ViT
    Vision Encoder"]
    VE --> LN["LayerNorm
    (visual_encoder.num_features)"]
    LN --> PE["Processed
    Image Embeddings"]
```

Key characteristics of the vision encoder:
- EVA-CLIP Giant (EVA-ViT) architecture
- Frozen during training (by default)
- Input image sizes: 224x224 (MiniGPT-4) or 448x448 (MiniGPT-v2)
- Output embedding dimension: `visual_encoder.num_features`

The vision encoder and layer normalization are typically frozen during training to preserve the pre-trained visual understanding capabilities.

Sources: [minigpt4/models/base_model.py:142-169](minigpt4/models/base_model.py:142-169)

## Cross-Modal Bridging Mechanisms

### MiniGPT-4: Q-Former Approach

MiniGPT-4 uses a Q-Former architecture to bridge the vision and language models:

```mermaid
flowchart TD
    IE["Image Embeddings
    (visual_encoder output)"] --> Attn["Image Attention Mask"]
    
    QT["Query Tokens
    (32 learnable tokens)"] --> QF["Q-Former
    (BERT-based)"]
    
    IE --> QF
    Attn --> QF
    
    QF --> QO["Q-Former Output
    (last_hidden_state)"]
    
    QO --> Proj["Linear Projection
    (llama_proj)"]
    
    Proj --> LE["Language Model
    Input Embeddings"]
```

The Q-Former uses:
- A fixed number of learnable query tokens (default: 32)
- Cross-attention to extract relevant features from the image embeddings
- BERT-based architecture with cross-attention layers
- Linear projection to map to the LLM's hidden dimension

Sources: [minigpt4/models/minigpt4.py:25-146](minigpt4/models/minigpt4.py:25-146)

### MiniGPT-v2: Direct Projection Approach

MiniGPT-v2 simplifies the architecture by removing the Q-Former and using a direct projection approach:

```mermaid
flowchart LR
    IE["Image Embeddings
    (visual_encoder output)"] --> RS1["Reshape
    (remove CLS token)"]
    
    RS1 --> RS2["Reshape
    (to token groups)"]
    
    RS2 --> Proj["Linear Projection
    (llama_proj)"]
    
    Proj --> LE["Language Model
    Input Embeddings"]
```

The direct projection approach:
- Removes the CLS token from image embeddings (first token)
- Reshapes the remaining embeddings to group every 4 patches (4x dimension increase)
- Directly projects these grouped embeddings to the language model's hidden dimension

Sources: [minigpt4/models/minigpt_v2.py:25-89](minigpt4/models/minigpt_v2.py:25-89)

## End-to-End Processing Flow

The following diagram illustrates the end-to-end processing flow from input to output:

```mermaid
flowchart TD
    subgraph "Inputs"
        IMG["Image Input"] 
        TXT["Text Prompt"]
    end
    
    subgraph "MiniGPTBase"
        IMG --> VE["encode_img()"]
        VE --> IMGF["Image Features"]
        
        TXT --> TP["prompt_wrap()"]
        
        IMGF --> GCE["get_context_emb()"]
        TP --> GCE
        
        GCE --> COMB["Combined Embeddings"]
    end
    
    subgraph "Generation"
        COMB --> GEN["generate()"]
        GEN --> OUT["Text Output"]
    end
```

During inference:
1. The image is processed through `encode_img()` which uses the vision encoder and applies model-specific processing (Q-Former or direct projection)
2. The text prompt is processed and combined with image embeddings
3. The combined embeddings are passed to the language model for generation
4. The language model generates the text output

Sources: [minigpt4/models/minigpt_base.py:317-391](minigpt4/models/minigpt_base.py:317-391)

## Configuration Management

The model architecture is configured through YAML configuration files:

```mermaid
flowchart LR
    CONFIG["YAML Configuration"] --> REG["Registry System"]
    REG --> MODEL["Model Creation"]
    
    subgraph "Config Files"
        MC["minigpt_v2.yaml"]
        EC["minigptv2_eval.yaml"]
    end
    
    subgraph "Registry"
        RM["register_model()"]
    end
    
    MC --> REG
    EC --> REG
```

Key configuration parameters include:
- Vision encoder settings (model type, image size, precision)
- LLM settings (model path, max text length)
- Training settings (LoRA parameters, freezing strategy)
- Prompt templates and special tokens

The registry system allows dynamic loading of model implementations based on the specified architecture name in the configuration.

Sources: [minigpt4/configs/models/minigpt_v2.yaml:1-32](minigpt4/configs/models/minigpt_v2.yaml:1-32), [eval_configs/minigptv2_eval.yaml:1-25](eval_configs/minigptv2_eval.yaml:1-25), [minigpt4/common/config.py:16-496](minigpt4/common/config.py:16-496)

## Implementation Details

The following table summarizes the key implementation details of both models:

| Component | MiniGPT-4 | MiniGPT-v2 |
|-----------|-----------|------------|
| Vision Encoder | EVA-ViT | EVA-ViT |
| Image Size | 224x224 | 448x448 |
| Cross-Modal Bridge | Q-Former (32 tokens) | Direct Projection |
| Language Model | Vicuna/LLaMA | LLaMA2 |
| Max Text Length | 32 tokens | 300 tokens |
| Training Method | Full model / LoRA | LoRA (r=64, alpha=16) |

Both models support:
- Low-resource mode (8-bit quantization)
- Frozen vision encoder
- Customizable prompt templates
- Multi-image inputs (image sequences)
- Conversation-based generation

Sources: [minigpt4/models/minigpt4.py:25-187](minigpt4/models/minigpt4.py:25-187), [minigpt4/models/minigpt_v2.py:25-131](minigpt4/models/minigpt_v2.py:25-131)

## Checkpoint Loading

The models support loading pre-trained checkpoints:

```python
# Load model checkpoint
ckpt_path = cfg.get("ckpt", "")
if ckpt_path:
    ckpt = torch.load(ckpt_path, map_location="cpu")
    model.load_state_dict(ckpt['model'], strict=False)
```

This allows for initializing the model with pre-trained weights from different training stages:
- Stage 1: Pre-training on large-scale image-text datasets
- Stage 2: Fine-tuning on high-quality instruction datasets

Sources: [minigpt4/models/minigpt4.py:189-194](minigpt4/models/minigpt4.py:189-194), [minigpt4/models/minigpt_v2.py:133-137](minigpt4/models/minigpt_v2.py:133-137), [minigpt4/models/base_model.py:40-67](minigpt4/models/base_model.py:40-67)

---

