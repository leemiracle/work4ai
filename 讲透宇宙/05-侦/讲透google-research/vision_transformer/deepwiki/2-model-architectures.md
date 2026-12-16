<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/vision_transformer · page 2 Model Architectures · fetched 2026-11-24 -->

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vit_jax/models.py](vit_jax/models.py)
- [vit_jax/models_test.py](vit_jax/models_test.py)

</details>



This page provides an overview of the different model architectures implemented in the Vision Transformer repository. We cover the core architectures - Vision Transformer (ViT), MLP-Mixer, and Locked-image text Tuning (LiT) - as well as hybrid models that combine convolutional neural networks with transformers.

For details on model configurations and how to customize them, see [Model Configuration System](#3).

## Model Family Overview

The repository implements three primary model architectures and their variants:

```mermaid
flowchart TD
    subgraph "Model Architecture Families"
        VT["VisionTransformer"]
        MM["MlpMixer"]
        LIT["LitModel"]
    end
    
    subgraph "Model Factory"
        GM["get_model(name, **kw)"]
    end
    
    subgraph "Model Configuration System"
        MC["MODEL_CONFIGS Dictionary"]
    end
    
    GM --> VT
    GM --> MM
    GM --> LIT
    MC --> GM
    
    VT --> B16["ViT-B/16"]
    VT --> L16["ViT-L/16"]
    VT --> S32["ViT-S/32"]
    
    MM --> MB16["Mixer-B/16"]
    MM --> ML16["Mixer-L/16"]
    
    LIT --> LB16B["LiT-B16B"]
    LIT --> LL16L["LiT-L16L"]
```

Sources: [vit_jax/models.py:32-40](), [vit_jax/models_test.py:25-54]()

## Model Instantiation

All models in the repository are accessed through the `get_model` function, which selects the appropriate model class based on the name prefix:

```mermaid
flowchart LR
    subgraph "Model Instantiation"
        input["Model Name and Parameters"]
        get_model["get_model(name, **kw)"]
        
        subgraph "Model Types"
            vit["VisionTransformer Models\n(name without prefix)"]
            mixer["MlpMixer Models\n(prefix: 'Mixer-')"]
            lit["LitModel Models\n(prefix: 'LiT-')"]
        end
        
        input --> get_model
        get_model --> vit
        get_model --> mixer
        get_model --> lit
    end
    
    subgraph "Configuration Source"
        configs["MODEL_CONFIGS Dictionary"]
    end
    
    configs --> get_model
```

Sources: [vit_jax/models.py:32-40]()

## Available Models

The repository provides a wide range of pre-trained models with varying parameter counts:

| Model Type | Model Name | Parameters | Description |
|------------|------------|------------|-------------|
| **Vision Transformer** | ViT-Ti_16 | 5.7M | Tiny ViT with patch size 16×16 |
| | ViT-S_16 | 22.1M | Small ViT with patch size 16×16 |
| | ViT-B_16 | 86.6M | Base ViT with patch size 16×16 |
| | ViT-L_16 | 304.3M | Large ViT with patch size 16×16 |
| | ViT-H_14 | 632.0M | Huge ViT with patch size 14×14 |
| **MLP-Mixer** | Mixer-B_16 | 59.9M | Base Mixer with patch size 16×16 |
| | Mixer-L_16 | 208.2M | Large Mixer with patch size 16×16 |
| **Hybrid Models** | R50+ViT-B_16 | 98.7M | ResNet50 + ViT-B/16 |
| | R26+ViT-S_32 | 36.4M | ResNet26 + ViT-S/32 |
| **LiT Models** | LiT-B16B | 195.9M | ViT-B/16 image encoder + BERT-Base text encoder |
| | LiT-L16L | 638.4M | ViT-L/16 image encoder + BERT-Large text encoder |

Sources: [vit_jax/models_test.py:25-54]()

## Vision Transformer (ViT) Architecture

The Vision Transformer (ViT) adapts the transformer architecture from natural language processing to computer vision tasks.

```mermaid
flowchart TD
    subgraph "VisionTransformer Architecture"
        input["Input Image"]
        patches["Patch Extraction"]
        embed["Linear Embedding"]
        pos["Add Position Embeddings\n(AddPositionEmbs)"]
        prepend["Prepend CLS Token"]
        encoder["Transformer Encoder\n(Encoder)"]
        mlp["MLP Head\n(MlpBlock)"]
        output["Class Predictions"]
        
        input --> patches
        patches --> embed
        embed --> pos
        pos --> prepend
        prepend --> encoder
        encoder --> mlp
        mlp --> output
    end
```

The ViT architecture processes images by:
1. Dividing the input image into fixed-size patches (typically 16×16 pixels)
2. Linearly projecting each patch to obtain patch embeddings
3. Adding position embeddings to retain spatial information
4. Prepending a learnable [CLS] token for classification
5. Processing the sequence through a standard Transformer encoder
6. Using the final representation of the [CLS] token for classification

All ViT models follow the same architecture but differ in size (number of layers, hidden dimensions) and patch size, which is denoted in the model name (e.g., B/16 means "Base model with 16×16 patches").

Sources: [README.md:177-190]()

## MLP-Mixer Architecture

MLP-Mixer is an all-MLP architecture for vision that eschews both convolutions and self-attention.

```mermaid
flowchart TD
    subgraph "MLP-Mixer Architecture"
        input["Input Image"]
        patches["Patch Extraction"]
        embed["Linear Embedding"]
        
        subgraph "Mixer Layers (Repeated)"
            token_mix["Token-Mixing MLP\n(across spatial dimension)"]
            channel_mix["Channel-Mixing MLP\n(across feature dimension)"]
            
            token_mix --> channel_mix
        end
        
        classifier["Linear Classifier Head"]
        output["Class Predictions"]
        
        input --> patches
        patches --> embed
        embed --> token_mix
        channel_mix --> classifier
        classifier --> output
    end
```

The key components of MLP-Mixer are:
1. Patch extraction and linear embedding, similar to ViT
2. Alternating MLP layers operating on different dimensions:
   - Token-mixing MLPs operate across the spatial dimension (mixing information between different patches)
   - Channel-mixing MLPs operate across the feature dimension (mixing different channels for each patch)
3. Each MLP block consists of two fully-connected layers with GELU activation
4. Skip connections around each MLP block, similar to residual connections in ResNets
5. A final linear classifier head

Sources: [README.md:262-275]()

## LiT (Locked-image text Tuning) Architecture

LiT (Locked-image text Tuning) is a dual-encoder model that combines a pre-trained vision encoder with a text encoder for zero-shot classification and retrieval tasks.

```mermaid
flowchart TD
    subgraph "LiT Model Architecture"
        subgraph "Image Pathway"
            img_in["Input Image"]
            img_enc["Vision Transformer Encoder\n(frozen during LiT training)"]
            img_proj["Linear Projection"]
            img_norm["L2 Normalization"]
            img_out["Image Embedding"]
            
            img_in --> img_enc
            img_enc --> img_proj
            img_proj --> img_norm
            img_norm --> img_out
        end
        
        subgraph "Text Pathway"
            txt_in["Input Text"]
            txt_tok["Text Tokenization"]
            txt_enc["Transformer Encoder"]
            txt_proj["Linear Projection"]
            txt_norm["L2 Normalization"]
            txt_out["Text Embedding"]
            
            txt_in --> txt_tok
            txt_tok --> txt_enc
            txt_enc --> txt_proj
            txt_proj --> txt_norm
            txt_norm --> txt_out
        end
        
        similarity["Cosine Similarity"]
        
        img_out --> similarity
        txt_out --> similarity
    end
```

The key aspects of LiT architecture:
1. Uses a pre-trained vision transformer as the image encoder
2. Pairs it with a text encoder (typically a BERT-style model)
3. Both encoders project their outputs to a shared embedding space
4. During LiT training, the image encoder weights are "locked" (frozen) while the text encoder is fine-tuned
5. This approach enables zero-shot classification by computing similarity between image embeddings and text embeddings of class descriptions

LiT models in the repository are named according to their encoder sizes, e.g., LiT-B16B uses a ViT-B/16 image encoder and a BERT-Base text encoder.

Sources: [README.md:306-335]()

## Hybrid Models Architecture

Hybrid models combine a convolutional neural network (typically ResNet) with a Vision Transformer.

```mermaid
flowchart TD
    subgraph "Hybrid Model Architecture"
        input["Input Image"]
        stem["ResNet Stem"]
        stages["ResNet Stages\n(reducing spatial dimensions)"]
        patches["Conv-based Patch Extraction"]
        embed["Linear Embedding"]
        pos["Add Position Embeddings"]
        cls["Prepend CLS Token"]
        encoder["Transformer Encoder"]
        mlp["MLP Head"]
        output["Class Predictions"]
        
        input --> stem
        stem --> stages
        stages --> patches
        patches --> embed
        embed --> pos
        pos --> cls
        cls --> encoder
        encoder --> mlp
        mlp --> output
    end
```

The hybrid architecture:
1. Processes the input image through a ResNet backbone first
2. The output feature maps from the ResNet are treated as "patches" for the transformer
3. These patches are linearly embedded and processed by the transformer, similar to the standard ViT
4. Hybrid models (e.g., R50+ViT-B/16) often achieve better performance than pure ViT models with less computational cost

The repository provides several hybrid variants combining different ResNet backbones (R26, R50) with different ViT configurations.

Sources: [README.md:550-556]()

## Model Parameter Overview

Models in the repository are distinguished by their size and architecture characteristics:

| Model Size | Transformer Layers | Hidden Size | MLP Size | Heads | Parameters |
|------------|-------------------|-------------|----------|-------|------------|
| Tiny (Ti)  | 12                | 192         | 768      | 3     | ~6M        |
| Small (S)  | 12                | 384         | 1536     | 6     | ~22M       |
| Base (B)   | 12                | 768         | 3072     | 12    | ~86M       |
| Large (L)  | 24                | 1024        | 4096     | 16    | ~304M      |
| Huge (H)   | 32                | 1280        | 5120     | 16    | ~632M      |

The patch size (e.g., 16×16, 32×32) affects the sequence length processed by the transformer and is denoted in the model name after the size (e.g., B/16, L/32).

For hybrid models, the prefix indicates the ResNet variant (e.g., R50+ViT-B/16 uses ResNet50 backbone with ViT-B/16).

Sources: [README.md:217-226](), [vit_jax/models_test.py:25-54]()

## Model Naming Convention

The models follow a consistent naming pattern:

```
[Prefix-]Size_PatchSize[-Variant]
```

- **Prefix**: Optional indicator of model type (Mixer-, LiT-, R50+)
- **Size**: Model size (Ti, S, B, L, H)
- **PatchSize**: Patch size (8, 16, 32)
- **Variant**: Optional variant indicator (e.g., gap-norep)

Examples:
- `ViT-B_16`: Vision Transformer, Base size, 16×16 patches
- `Mixer-L_16`: MLP-Mixer, Large size, 16×16 patches
- `R50+ViT-B_16`: Hybrid model with ResNet50 backbone and ViT-B/16
- `LiT-B16B`: LiT model with ViT-B/16 image encoder and BERT-Base text encoder

Sources: [vit_jax/models_test.py:25-54]()

---

