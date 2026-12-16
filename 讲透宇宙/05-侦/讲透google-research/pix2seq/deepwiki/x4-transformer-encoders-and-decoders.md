<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/pix2seq · extra page Transformer Encoders and Decoders · fetched 2026-11-24 -->

# Transformer Encoders and Decoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [architectures/transformers.py](architectures/transformers.py)

</details>



This document describes the transformer encoder and decoder components within the Pix2Seq framework. These architectural elements form the backbone of the system's ability to convert visual information into sequences and process them. For information about the specialized Feature Interaction Transformer (FIT) architecture, see [FIT Architecture](#3.1.2).

## Introduction

Pix2Seq frames computer vision tasks as sequence generation problems. It relies on transformer encoders to extract features from images and transformer decoders to generate sequences representing task outputs (such as coordinates, class labels, or text). This unified approach enables a single architectural framework to handle multiple vision tasks.

The transformer architectures in Pix2Seq consist of:
- **Transformer encoders** that process input images into feature representations
- **Transformer decoders** that convert these features into task-specific output sequences

Sources: [architectures/transformers.py:483-519](), [architectures/transformers.py:595-643]()

## Transformer Encoder

The `TransformerEncoder` class implements a stack of encoder layers that process input embeddings. It accepts inputs of shape `(batch_size, sequence_length, dimension)` and produces outputs of the same shape.

```mermaid
flowchart TD
    subgraph "TransformerEncoder"
        Input["Input\n(batch, seq_len, dim)"] --> Layer1["TransformerEncoderLayer 1"]
        Layer1 --> Layer2["TransformerEncoderLayer 2"]
        Layer2 --> LayerDots["..."]
        LayerDots --> LayerN["TransformerEncoderLayer N"]
        LayerN --> Output["Output\n(batch, seq_len, dim)"]
    end
```

### TransformerEncoderLayer

Each `TransformerEncoderLayer` consists of:
- A multi-head self-attention mechanism
- Layer normalization
- A feed-forward network (MLP)
- Residual connections with optional DropPath

```mermaid
flowchart LR
    subgraph "TransformerEncoderLayer"
        Input["Input"] --> LN1["Layer Norm"]
        LN1 --> MHA["Multi-Head\nSelf-Attention"]
        MHA --> Add1(("+"))
        Input --> Add1
        Add1 --> MLP["MLP\n(FeedForwardLayer)"]
        Add1 --> Add2(("+"))
        MLP --> Drop["DropPath"]
        Drop --> Add2
        Add2 --> Output["Output"]
    end
```

Key parameters:
- `num_layers`: Number of encoder layers
- `dim`: Feature dimension
- `mlp_ratio`: Ratio for MLP hidden dimension
- `num_heads`: Number of attention heads
- `self_attention`: Whether to use self-attention (can be disabled)

Sources: [architectures/transformers.py:445-480](), [architectures/transformers.py:483-519]()

## Transformer Decoder

The `TransformerDecoder` class implements a stack of decoder layers that process input embeddings with cross-attention to encoder outputs. It is designed for sequence generation tasks, supporting both training and inference modes.

```mermaid
flowchart TD
    subgraph "TransformerDecoder"
        Input["Input\n(batch, seq_len, dim)"] --> Layer1["TransformerDecoderLayer 1"]
        EncInput["Encoder Output\n(batch, enc_len, dim)"] --> Layer1
        Layer1 --> Layer2["TransformerDecoderLayer 2"]
        EncInput --> Layer2
        Layer2 --> LayerDots["..."]
        LayerDots --> LayerN["TransformerDecoderLayer N"]
        EncInput --> LayerN
        LayerN --> Output["Output\n(batch, seq_len, dim)"]
        Layer1 --> Cache1["Cache 1"]
        Layer2 --> Cache2["Cache 2"] 
        LayerN --> CacheN["Cache N"]
        
        subgraph "Caches for Autoregressive Decoding"
            Cache1
            Cache2
            CacheN
        end
    end
```

### TransformerDecoderLayer

Each `TransformerDecoderLayer` consists of:
- A masked multi-head self-attention mechanism
- Cross-attention to encoder outputs
- Layer normalization
- A feed-forward network (MLP)
- Residual connections with optional DropPath

```mermaid
flowchart LR
    subgraph "TransformerDecoderLayer"
        Input["Input"] --> LN1["Layer Norm"]
        LN1 --> SelfMHA["Self-Attention\n(masked)"]
        SelfMHA --> Add1(("+"))
        Input --> Add1
        
        Add1 --> LN2["Layer Norm"]
        Enc["Encoder Output"] --> EncLN["Layer Norm"]
        LN2 --> CrossMHA["Cross-Attention"]
        EncLN --> CrossMHA
        CrossMHA --> Add2(("+"))
        Add1 --> Add2
        
        Add2 --> MLP["MLP"]
        Add2 --> Add3(("+"))
        MLP --> Drop["DropPath"]
        Drop --> Add3
        Add3 --> Output["Output"]
    end
```

Key parameters:
- `num_layers`: Number of decoder layers
- `dim`: Feature dimension
- `mlp_ratio`: Ratio for MLP hidden dimension
- `num_heads`: Number of attention heads
- `self_attention`: Enable/disable self-attention
- `cross_attention`: Enable/disable cross-attention
- `use_mlp`: Enable/disable MLP

Sources: [architectures/transformers.py:522-592](), [architectures/transformers.py:595-643]()

## Specialized Transformer Implementations

The Pix2Seq framework includes several specialized transformer implementations for different use cases:

### VisionTransformer

The `VisionTransformer` class adapts the transformer encoder architecture for image processing by:
1. Converting image patches to tokens using a convolutional stem
2. Adding positional embeddings
3. Optionally adding a class token
4. Processing through transformer encoder layers

```mermaid
flowchart TD
    subgraph "VisionTransformer"
        Image["Input Image\n(batch, height, width, channels)"] --> ConvStem["Conv2D\n(patch embedding)"]
        ConvStem --> Reshape["Reshape to\nsequence"]
        Reshape --> AddPos["Add Positional\nEmbedding"]
        
        AddPos --> ClassToken{"Use class\ntoken?"}
        ClassToken -->|Yes| AddClass["Add class token"]
        ClassToken -->|No| SkipClass["Skip class token"]
        
        AddClass --> Encoder["TransformerEncoder"]
        SkipClass --> Encoder
        
        Encoder --> LN["Layer Norm"]
        LN --> Output["Output\n(batch, seq_len, dim)"]
    end
```

Sources: [architectures/transformers.py:646-694]()

### ResNetTransformer

The `ResNetTransformer` combines a ResNet backbone with a transformer encoder:
1. Extracts features using ResNet
2. Projects features to transformer dimension
3. Adds positional embeddings
4. Optionally adds a class token
5. Processes through transformer encoder layers

```mermaid
flowchart TD
    subgraph "ResNetTransformer"
        Image["Input Image\n(batch, height, width, channels)"] --> ResNet["ResNet\nBackbone"]
        ResNet --> Features["Feature Map"]
        Features --> Reshape["Reshape to\nsequence"]
        Reshape --> Project["Projection Layer"]
        Project --> LN1["Layer Norm"]
        LN1 --> AddPos["Add Positional\nEmbedding"]
        
        AddPos --> ClassToken{"Use class\ntoken?"}
        ClassToken -->|Yes| AddClass["Add class token"]
        ClassToken -->|No| SkipClass["Skip class token"]
        
        AddClass --> Encoder["TransformerEncoder"]
        SkipClass --> Encoder
        
        Encoder --> LN2["Layer Norm"]
        LN2 --> Output["Output\n(batch, seq_len, dim)"]
    end
```

Sources: [architectures/transformers.py:697-760]()

### AutoregressiveDecoder

The `AutoregressiveDecoder` implements an autoregressive transformer decoder for sequence generation:
1. Embeds input tokens
2. Adds positional embeddings
3. Processes through transformer decoder layers with cross-attention to encoder outputs
4. Projects outputs to vocabulary logits

```mermaid
flowchart LR
    subgraph "AutoregressiveDecoder"
        Tokens["Input Tokens\n(batch, seq_len)"] --> Embed["Token\nEmbedding"]
        Embed --> AddPos["Add Positional\nEmbedding"]
        AddPos --> Mask["Create Causal\nAttention Mask"]
        
        Encoded["Encoded Features\n(from encoder)"] --> Decoder["TransformerDecoder"]
        Mask --> Decoder
        AddPos --> Decoder
        
        Decoder --> LN["Layer Norm"]
        LN --> Project["Project to\nVocabulary"]
        Project --> Output["Output Logits\n(batch, seq_len, vocab_size)"]
    end
```

The `AutoregressiveDecoder` supports two modes:
- **Training**: Teacher-forced prediction with all tokens processed in parallel
- **Inference**: Autoregressive generation with caching for efficiency

The inference mode implements an efficient autoregressive generation loop that builds the output sequence token by token, with support for various sampling strategies (temperature, top-k, top-p sampling).

Sources: [architectures/transformers.py:763-939]()

## Integration with Pix2Seq Architecture

The transformer encoders and decoders are central to the Pix2Seq architecture, converting vision tasks into sequence generation problems:

```mermaid
flowchart TD
    subgraph "Pix2Seq Data Flow"
        Image["Input Image"] --> Encoder["Image Encoder\n(VisionTransformer or\nResNetTransformer)"]
        Encoder --> Features["Image Features"]
        
        Features --> Decoder["Autoregressive Decoder"]
        Prompt["Task-specific\nPrompt"] -->|Optional| Decoder
        
        Decoder --> SeqOutput["Output Sequence"]
        SeqOutput --> TaskProcessor["Task-specific\nProcessing"]
        TaskProcessor --> FinalOutput["Final Output\n(bboxes, masks, keypoints, text)"]
    end
```

During training, the system:
1. Encodes the input image into a feature representation
2. Processes the target sequence with the autoregressive decoder using teacher forcing
3. Computes loss based on predicted vs. target tokens

During inference, the system:
1. Encodes the input image into a feature representation
2. Generates the output sequence token by token using autoregressive decoding
3. Post-processes the sequence into task-specific outputs

The transformer architecture's flexibility is a key strength of Pix2Seq, allowing different vision tasks to be handled within the same sequence generation framework.

Sources: [architectures/transformers.py:763-939](), [architectures/transformers.py:646-694](), [architectures/transformers.py:697-760]()

## Core Implementation Components

The implementation includes several utility functions and modules that support the transformer encoders and decoders:

| Component | Purpose |
| --- | --- |
| `positional_encoding` | Creates sinusoidal position embeddings |
| `get_ar_mask` | Creates an autoregressive (causal) attention mask |
| `MLP` | Implements multi-layer perceptron for feed-forward networks |
| `FeedForwardLayer` | Implements a single feed-forward layer with GELU activation |
| `DropPath` | Implements stochastic depth for regularization |
| `top_logits` | Implements top-k and top-p filtering for sampling |
| `sample_categorical` | Samples from logits with temperature, top-k, and top-p |

Sources: [architectures/transformers.py:26-106](), [architectures/transformers.py:220-331](), [architectures/transformers.py:346-443]()

## Usage in Model Classes

The transformer encoders and decoders are used by the main model class to implement the complete Pix2Seq architecture. The model typically:

1. Encodes input images using a `VisionTransformer` or `ResNetTransformer`
2. Processes token sequences using an `AutoregressiveDecoder`
3. Generates output sequences for various vision tasks

This unified approach allows Pix2Seq to handle diverse tasks like object detection, instance segmentation, keypoint detection, and image captioning with a consistent architecture.

Sources: [architectures/transformers.py:763-939]()

---

