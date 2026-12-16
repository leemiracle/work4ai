<!-- source: DeepWiki mcp.deepwiki.com · repo lucidrains/vit-pytorch · extra page CCT · fetched 2026-11-19 -->

# CCT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vit_pytorch/cct.py](vit_pytorch/cct.py)
- [vit_pytorch/cct_3d.py](vit_pytorch/cct_3d.py)

</details>



## Purpose and Overview

The Compact Convolutional Transformer (CCT) is a variant of the Vision Transformer that uses convolutions for efficient tokenization. It aims to address some of the limitations of the standard Vision Transformer architecture by integrating convolutional operations for feature extraction before the transformer processing. CCT provides good performance with reduced model size, making it more efficient for deployment.

For standard Vision Transformer, see [Core Architecture](#2), and for other hybrid CNN-transformer models like CvT and T2T-ViT, see their respective wiki pages at [CvT](#3.2.1) and [T2T-ViT](#3.2.3).

Sources: [vit_pytorch/cct.py:306-350]()

## Architecture Overview

CCT combines convolution-based tokenization with a transformer encoder to process images. Unlike the standard ViT which divides images into fixed-size patches, CCT uses a convolutional tokenizer to create tokens with built-in inductive biases, followed by a transformer-based sequence classifier.

```mermaid
flowchart LR
    subgraph "CCT Architecture"
        direction LR
        input["Input Image"] --> tokenizer["Tokenizer"]
        tokenizer --> tokens["Sequence Tokens"]
        tokens --> classifier["TransformerClassifier"]
        classifier --> output["Class Probabilities"]
    end

    subgraph "Tokenizer Components"
        direction TB
        conv["Conv Layers"] --> act["Activation"]
        act --> pool["Max Pooling"]
        pool --> reshape["Reshape to Sequence"]
    end

    subgraph "TransformerClassifier Components"
        direction TB
        pos["Positional Embedding"] --> drop["Dropout"]
        drop --> blocks["Transformer Blocks"]
        blocks --> norm["LayerNorm"]
        norm --> attnpool["Attention Pooling"]
        attnpool --> fc["Classification Head"]
    end

    tokenizer -.- conv
    classifier -.- pos
```

Sources: [vit_pytorch/cct.py:306-350](), [vit_pytorch/cct.py:347-350]()

## Key Components

### Tokenizer

The Tokenizer processes the input image through convolutional layers to create token embeddings. It serves as a feature extractor and replaces the standard patch embedding used in ViT.

```mermaid
classDiagram
    class Tokenizer {
        +conv_layers: nn.Sequential
        +init_weight()
        +sequence_length()
        +forward()
    }
    
    class nn.Conv2d {
        +kernel_size
        +stride
        +padding
    }
    
    class nn.MaxPool2d {
        +kernel_size
        +stride
        +padding
    }
    
    Tokenizer --> "n_conv_layers" nn.Conv2d
    Tokenizer --> nn.MaxPool2d
    Tokenizer --> "n_conv_layers" nn.ReLU
```

Key features:
- Configurable number of convolutional layers
- Customizable kernel size, stride, and padding
- Max pooling operation
- Converts spatial features to sequence format

Sources: [vit_pytorch/cct.py:162-207](), [vit_pytorch/cct.py:324-335]()

### TransformerClassifier

The TransformerClassifier processes tokenized features through transformer encoder blocks to perform classification.

```mermaid
classDiagram
    class TransformerClassifier {
        +seq_pool: bool
        +embedding_dim: int
        +positional_emb: nn.Parameter
        +blocks: nn.ModuleList
        +norm: nn.LayerNorm
        +fc: nn.Linear
        +forward()
    }
    
    class TransformerEncoderLayer {
        +pre_norm: nn.LayerNorm
        +self_attn: Attention
        +linear1: nn.Linear
        +linear2: nn.Linear
        +forward()
    }
    
    class Attention {
        +heads: int
        +scale: float
        +qkv: nn.Linear
        +proj: nn.Linear
        +forward()
    }
    
    TransformerClassifier --> "num_layers" TransformerEncoderLayer
    TransformerEncoderLayer --> Attention
```

Key features:
- Positional embeddings (sine, learnable, or none)
- Sequence pooling or class token for classification
- Stacked transformer encoder layers
- Dropout and layer normalization

Sources: [vit_pytorch/cct.py:209-302](), [vit_pytorch/cct.py:337-346]()

### Attention Mechanism

CCT uses a standard multi-head self-attention mechanism similar to the original transformer architecture.

```mermaid
flowchart LR
    input["Input Tokens"] --> qkv["QKV Linear Projection"]
    qkv --> q["Query"]
    qkv --> k["Key"]
    qkv --> v["Value"]
    q --> scale["Scale"]
    scale --> attn["Attention Scores"]
    k --> attn
    attn --> softmax["Softmax"]
    softmax --> dropout["Attention Dropout"]
    dropout --> weighted["Weighted Value"]
    v --> weighted
    weighted --> proj["Linear Projection"]
    proj --> output["Output"]
```

Sources: [vit_pytorch/cct.py:84-111]()

### TransformerEncoderLayer

The TransformerEncoderLayer implements a single transformer encoder block with pre-layer normalization, self-attention, and feed-forward networks.

```mermaid
flowchart TB
    input["Input"] --> prenorm["Pre-Norm"]
    prenorm --> attn["Self-Attention"]
    attn --> droppath1["DropPath"]
    input --> add1["Add"]
    droppath1 --> add1
    add1 --> norm1["LayerNorm"]
    norm1 --> ff1["Linear 1"]
    ff1 --> gelu["GELU"]
    gelu --> dropout1["Dropout"]
    dropout1 --> ff2["Linear 2"]
    ff2 --> dropout2["Dropout"]
    dropout2 --> droppath2["DropPath"]
    norm1 --> add2["Add"]
    droppath2 --> add2
    add2 --> output["Output"]
```

Sources: [vit_pytorch/cct.py:114-142]()

## CCT Models

The library provides several predefined CCT model configurations with different depths and capacities:

| Model | Layers | Heads | MLP Ratio | Embedding Dim | Typical Use Case |
|-------|--------|-------|-----------|---------------|------------------|
| cct_2 | 2      | 2     | 1         | 128           | Very small models, limited resources |
| cct_4 | 4      | 2     | 1         | 128           | Small models |
| cct_6 | 6      | 4     | 2         | 256           | Medium-sized models |
| cct_7 | 7      | 4     | 2         | 256           | Medium-sized models |
| cct_8 | 8      | 4     | 2         | 256           | Medium to large models |
| cct_14| 14     | 6     | 3         | 384           | Large models |
| cct_16| 16     | 6     | 3         | 384           | Very large models |

Sources: [vit_pytorch/cct.py:20-55](), [vit_pytorch/cct.py:58-71]()

## Implementation Details

### Positional Embedding

CCT supports three types of positional embeddings:
1. Sinusoidal: Fixed, non-learnable positional encodings
2. Learnable: Trainable positional embeddings
3. None: No positional information is added

The code implements sinusoidal embedding using the standard formula from the original Transformer paper.

Sources: [vit_pytorch/cct.py:75-80](), [vit_pytorch/cct.py:242-268]()

### Sequence Pooling

CCT implements two methods for classification:
1. Sequence Pooling: Uses attention weights to pool the sequence tokens
2. Class Token: Uses a learnable class token similar to the original ViT

The sequence pooling approach is the default and uses a learnable attention mechanism to weight the importance of each token for classification.

Sources: [vit_pytorch/cct.py:257-290]()

### DropPath

CCT implements stochastic depth through a DropPath mechanism, which randomly drops entire paths during training for better regularization.

Sources: [vit_pytorch/cct.py:144-160]()

## CCT for 3D Data

The library also includes CCT3D, an extension of CCT for processing 3D data such as videos. The main differences are:

1. 3D convolutions in the tokenizer (instead of 2D)
2. Additional parameters for frame-level processing
3. Support for temporal data processing

```mermaid
classDiagram
    class CCT3D {
        +tokenizer: Tokenizer3D
        +classifier: TransformerClassifier
        +forward()
    }
    
    class Tokenizer3D {
        +conv_layers: nn.Sequential
        +sequence_length()
        +forward()
    }
    
    class nn.Conv3d {
        +kernel_size
        +stride
        +padding
    }
    
    class nn.MaxPool3d {
        +kernel_size
        +stride
        +padding
    }
    
    CCT3D --> Tokenizer3D
    CCT3D --> TransformerClassifier
    Tokenizer3D --> "n_conv_layers" nn.Conv3d
    Tokenizer3D --> "n_conv_layers" nn.MaxPool3d
```

Sources: [vit_pytorch/cct_3d.py:162-225](), [vit_pytorch/cct_3d.py:325-388]()

## Usage Example

To use CCT in your application, you can instantiate one of the predefined models or create a custom configuration:

```python
# Using a predefined model
from vit_pytorch import cct_2

model = cct_2(
    img_size=224,
    n_input_channels=3,
    num_classes=1000
)

# Forward pass
preds = model(images)  # images shape: [batch_size, channels, height, width]
```

For 3D data:

```python
# Using a predefined model for 3D data
from vit_pytorch import cct_2  # From cct_3d

model = cct_2(
    img_size=224,
    num_frames=8,
    n_input_channels=3,
    num_classes=1000
)

# Forward pass
preds = model(videos)  # videos shape: [batch_size, channels, frames, height, width]
```

Sources: [vit_pytorch/cct.py:23-26](), [vit_pytorch/cct.py:347-350]()

---

