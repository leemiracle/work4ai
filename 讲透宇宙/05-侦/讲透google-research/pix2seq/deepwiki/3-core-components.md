<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/pix2seq · page 3 Core Components · fetched 2026-11-24 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [architectures/transformers.py](architectures/transformers.py)
- [models/ar_model.py](models/ar_model.py)

</details>



## Purpose and Scope

This page documents the core components that form the foundation of the Pix2Seq system. Pix2Seq is a framework that transforms computer vision tasks into sequence generation problems through an encoder-decoder architecture. The core components described here include the various encoder architectures, the autoregressive decoder, and their integration into complete models.

For information about specific task implementations (object detection, instance segmentation, etc.), see [Tasks](#3.2). For configuration details, see [Configuration System](#4).

## System Architecture Overview

Pix2Seq follows an encoder-decoder architecture where images are encoded into latent representations, and sequences are then autoregressively generated from these representations.

```mermaid
flowchart LR
    subgraph "Pix2Seq System"
        Image["Input Image"] --> Encoder["Image Encoder"]
        Encoder --> Latent["Latent Representation"]
        Latent --> Decoder["Autoregressive Decoder"]
        Decoder --> Sequence["Output Sequence"]
    end
```

The encoder processes an input image to create a latent representation, which is then passed to the decoder. The decoder generates a sequence of tokens representing the desired output (e.g., coordinates and class labels for object detection, mask points for instance segmentation, etc.).

Sources: [models/ar_model.py:96-134]()

## Encoder Implementations

Pix2Seq provides multiple encoder implementations to accommodate different requirements.

### Vision Transformer (ViT)

The VisionTransformer divides an image into patches, projects them into a token space, and processes them through transformer encoder layers.

```mermaid
flowchart TD
    subgraph "VisionTransformer"
        direction TB
        Image["Input Image"] --> StemConv["Stem Convolution\n(patch extraction)"]
        StemConv --> StemLN["Layer Normalization"]
        StemLN --> AddPosEmb["Add Positional Embeddings"]
        AddPosEmb --> AddCls["Add Class Token\n(optional)"]
        AddCls --> TransEncoder["Transformer Encoder\nLayers"]
        TransEncoder --> OutputLN["Output Layer Normalization"]
        OutputLN --> Output["Output Representations"]
    end
```

Key implementation details:
- Creates non-overlapping patches of size `patch_size × patch_size`
- Optional class token that can be prepended to the sequence
- Configurable number of layers, heads, and embedding dimensions
- Supports both learned and sinusoidal positional embeddings

Sources: [architectures/transformers.py:646-694]()

### ResNet Transformer

The ResNetTransformer uses a ResNet backbone for initial feature extraction, followed by transformer encoder layers.

```mermaid
flowchart TD
    subgraph "ResNetTransformer"
        direction TB
        Image["Input Image"] --> ResNet["ResNet Backbone"]
        ResNet --> Projection["Projection Layer"]
        Projection --> LayerNorm["Layer Normalization"]
        LayerNorm --> AddPosEmb["Add Positional Embeddings"]
        AddPosEmb --> AddCls["Add Class Token\n(optional)"]
        AddCls --> TransEncoder["Transformer Encoder\nLayers"]
        TransEncoder --> OutputLN["Output Layer Normalization"]
        OutputLN --> Output["Output Representations"]
    end
```

Key implementation details:
- Uses configurable ResNet variants (c3, c4, dc5) as the backbone
- Configurable depth, width multiplier, and SK ratio for the ResNet
- Projects ResNet features to the transformer dimension
- Same transformer architecture as the Vision Transformer after feature extraction

Sources: [architectures/transformers.py:697-760]()

### Feature Interaction Transformer (FIT)

The Feature Interaction Transformer (FIT) provides more flexible interaction between local and global features.

```mermaid
flowchart TD
    subgraph "FIT Architecture"
        direction TB
        Input["Input Features"] --> Stem["Stem Layer"]
        Stem --> XPos["Add X Positional\nEmbeddings"]
        XPos --> XNetwork["X Network\n(Local Processing)"]
        LatentPos["Latent Positional\nEmbeddings"] --> LatentTokens["Latent Tokens"]
        XNetwork --> L2X["Latent-to-X\nCross Attention"]
        LatentTokens --> L2X
        L2X --> LNetwork["L Network\n(Global Processing)"]
        LNetwork --> X2L["X-to-Latent\nCross Attention"]
        X2L --> XNetwork2["X Network\n(continued)"]
        XNetwork2 --> OutputLN["Output\nLayer Normalization"]
        OutputLN --> Output["Output\nRepresentations"]
    end
```

Key implementation details:
- Divides input into local groups and processes them in parallel
- Uses latent tokens to capture global interactions
- Interleaves local (X) and global (L) processing paths
- Configurable layer structure using a string format (e.g., "(2)4(2)" means 2 local layers, 4 global layers, 2 local layers)
- Supports various attention patterns including causal attention

Sources: [architectures/transformers.py:957-1097]()

## Transformer Layers

The core building blocks of the encoders and decoders are transformer layers.

### Transformer Encoder Layer

```mermaid
flowchart LR
    subgraph "TransformerEncoderLayer"
        direction LR
        Input["Input"] --> LN1["Layer\nNormalization"]
        LN1 --> MHA["Multi-Head\nSelf-Attention"]
        MHA --> Add1["Add & Dropout"]
        Input --> Add1
        Add1 --> LN2["Layer\nNormalization"]
        LN2 --> FFN["Feed-Forward\nNetwork"]
        FFN --> Add2["Add & Dropout"]
        Add1 --> Add2
        Add2 --> Output["Output"]
    end
```

Key implementation details:
- Multi-head self-attention mechanism
- Feed-forward network with GELU activation
- Residual connections and layer normalization
- Optional dropout for regularization

Sources: [architectures/transformers.py:445-481]()

### Transformer Decoder Layer

```mermaid
flowchart LR
    subgraph "TransformerDecoderLayer"
        direction LR
        Input["Input"] --> LN1["Layer\nNormalization"]
        LN1 --> SelfMHA["Self-Attention"]
        SelfMHA --> Add1["Add & Dropout"]
        Input --> Add1
        Add1 --> LN2["Layer\nNormalization"]
        LN2 --> CrossMHA["Cross-Attention"]
        EncoderOutput["Encoder\nOutput"] --> CrossMHA
        CrossMHA --> Add2["Add & Dropout"]
        Add1 --> Add2
        Add2 --> LN3["Layer\nNormalization"]
        LN3 --> FFN["Feed-Forward\nNetwork"]
        FFN --> Add3["Add & Dropout"]
        Add2 --> Add3
        Add3 --> Output["Output"]
    end
```

Key implementation details:
- Self-attention for attending to previous tokens
- Cross-attention for attending to encoder outputs
- Feed-forward network with GELU activation
- Residual connections and layer normalization
- Support for caching previous key/value pairs during autoregressive generation

Sources: [architectures/transformers.py:522-572]()

## Autoregressive Decoder

The AutoregressiveDecoder generates sequences one token at a time, conditioned on previous tokens and encoded image features.

```mermaid
flowchart TD
    subgraph "AutoregressiveDecoder"
        direction TB
        InputTokens["Input Tokens"] --> TokenEmb["Token Embedding"]
        TokenEmb --> PosEmb["Add Positional\nEmbeddings"]
        PosEmb --> TransDecoder["Transformer\nDecoder"]
        EncodedImage["Encoded Image\nFeatures"] --> TransDecoder
        TransDecoder --> OutputLN["Output\nLayer Normalization"]
        OutputLN --> Projection["Projection to\nVocabulary"]
        Projection --> Logits["Output Logits"]
    end
```

The decoder supports two modes of operation:

1. **Training Mode (Teacher Forcing)**:
   - The entire target sequence is provided as input
   - The model predicts each token given the previous tokens
   - Loss is computed based on the predictions and the target sequence

2. **Inference Mode**:
   - Starts with a prompt sequence
   - Autoregressively generates one token at a time
   - Supports temperature, top-k, and top-p sampling for controlling generation diversity

Sources: [architectures/transformers.py:763-939]()

## Main Model Implementation

The main model classes combine the encoder and decoder components into complete models.

### Encoder-AR-Decoder Model

```mermaid
classDiagram
    class Model {
        +encoder: Encoder
        +proj: Dense
        +proj_ln: LayerNormalization
        +decoder: AutoregressiveDecoder
        +call(images, seq, training): logits
        +infer(images, prompt_seq, encoded, ...): pred_seq, logits, encoded
        -_encode_images(images, training): encoded
        -_tile_vis_output(vis_output, seq): vis_output, seq
    }
```

The `Model` class is the primary implementation, integrating an encoder (either VisionTransformer or ResNetTransformer) with an AutoregressiveDecoder:

1. The encoder processes the input image to produce encoded features
2. A projection layer maps the encoder features to the decoder dimension
3. The decoder generates a sequence based on the encoded features
4. During inference, tokens are generated autoregressively

Key methods:
- `call`: Forward pass during training (using teacher forcing)
- `infer`: Generation during inference (autoregressive)
- `_encode_images`: Internal method to encode images using the selected encoder
- `_tile_vis_output`: Handles batching when multiple sequences are generated per image

Sources: [models/ar_model.py:32-176]()

### FIT-Encoder-AR-Decoder Model

The `ModelT` class is an alternative implementation that uses the FIT architecture as the encoder.

```mermaid
classDiagram
    class ModelT {
        +encoder: FIT
        +decoder: AutoregressiveDecoder
        +call(images, seq, training): logits
        +infer(images, prompt_seq, encoded, ...): pred_seq, logits, encoded
        -_encode_images(images, training): encoded
        -_tile_vis_output(vis_output, seq): vis_output, seq
    }
```

This implementation follows the same general structure as the base `Model` but uses the more sophisticated FIT architecture for encoding images.

Sources: [models/ar_model.py:227-286]()

## Training Mechanism

The `ARTrainer` class provides the training logic for Pix2Seq models.

```mermaid
classDiagram
    class ARTrainer {
        +_metrics: dictionary
        +compute_loss(preprocess_outputs): loss
        +train_step(examples, tasks, strategy): loss
    }
```

The training process:
1. Takes preprocessed outputs from the task (image, input sequence, target sequence, token weights)
2. Passes the image and input sequence to the model
3. Computes the loss by comparing the model's output logits to the target sequence
4. Updates model parameters through backpropagation
5. Tracks metrics such as loss and accuracy on non-padding tokens

Sources: [models/ar_model.py:179-224]()

## Data Flow During Inference

The following diagram illustrates the data flow through the Pix2Seq system during inference:

```mermaid
sequenceDiagram
    participant IMG as "Input Image"
    participant ENC as "Encoder"
    participant DEC as "Decoder"
    participant OUT as "Output Sequence"
    
    IMG->>ENC: Forward pass
    ENC->>DEC: Encoded features
    Note over DEC: Initialize with prompt sequence
    loop Token Generation
        DEC->>DEC: Generate next token
        DEC->>OUT: Add token to sequence
        alt End condition met
            OUT->>DEC: Stop generation
        else Continue
            OUT->>DEC: Continue generation
        end
    end
```

The inference process:
1. The input image is passed through the encoder to produce encoded features
2. The decoder starts with a prompt sequence (task-specific tokens)
3. The decoder autoregressively generates tokens one at a time
4. Each new token is conditioned on previously generated tokens and the encoded image features
5. Generation continues until a maximum sequence length is reached or a special end token is generated

Sources: [models/ar_model.py:135-176]()

## Integration with Tasks

The core components described here are task-agnostic and can be used for various computer vision tasks. The task-specific logic is implemented in separate task classes that:

1. Preprocess the data into appropriate sequences
2. Define the prompt sequences for inference
3. Interpret the generated sequences as task-specific outputs (bounding boxes, masks, keypoints, etc.)

This architecture allows Pix2Seq to handle multiple vision tasks with the same underlying model architecture, demonstrating the flexibility of the sequence generation approach.

---

