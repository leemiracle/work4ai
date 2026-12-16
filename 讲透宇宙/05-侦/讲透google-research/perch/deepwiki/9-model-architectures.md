<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/perch · page 9 Model Architectures · fetched 2026-11-24 -->

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/config_utils.py](chirp/config_utils.py)
- [chirp/configs/config_globals.py](chirp/configs/config_globals.py)
- [chirp/configs/hubert_base_pq.py](chirp/configs/hubert_base_pq.py)
- [chirp/models/conformer.py](chirp/models/conformer.py)
- [chirp/models/hubert.py](chirp/models/hubert.py)
- [chirp/models/layers.py](chirp/models/layers.py)
- [chirp/models/taxonomy_model.py](chirp/models/taxonomy_model.py)

</details>



This document provides a comprehensive overview of the neural network architectures implemented in the Perch bioacoustics framework. It covers the core model classes, their building blocks, and the configuration system used to instantiate them.

For information about model training procedures, see [Model Training](#5). For details on inference and embedding generation, see [Inference and Embeddings](#6). For configuration management specifics, see [Configuration System](#10).

## Overview

The Perch framework implements several specialized neural network architectures designed for bioacoustic analysis:

- **TaxonomyModel**: Multi-label classification for bird species identification
- **HuBERT**: Self-supervised learning model for audio representation learning
- **Conformer**: Transformer-based architecture combining self-attention and convolution
- **Building Blocks**: Reusable components like MBConv, EarlyFeatureExtractor, and pooling layers

## Core Model Architectures

### TaxonomyModel

The `TaxonomyModel` class serves as the primary supervised learning model for bird species classification. It implements multi-label classification across taxonomic hierarchies.

**TaxonomyModel Architecture**

```mermaid
graph TD
    A[Raw Audio] --> B[Frontend Processing]
    B --> C[Encoder Network]
    C --> D[Classification Heads]
    
    B --> E[frontend.MelSpectrogram]
    B --> F[frontend.STFT]
    B --> G[hubert.HuBERTEval]
    
    C --> H[efficientnet.EfficientNet]
    C --> I[conformer.Conformer]
    
    D --> J[Species Classification]
    D --> K[Genus Classification]
    D --> L[Family Classification]
    D --> M[Order Classification]
    D --> N[Background Labels]
    
    style A fill:#e1f5fe
    style D fill:#f3e5f5
```

The model architecture consists of three main components:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Frontend | Audio preprocessing | `frontend` module or `HuBERTEval` |
| Encoder | Feature extraction | `efficientnet`, `conformer`, or custom networks |
| Classification Heads | Multi-label prediction | Dense layers for each taxonomic level |

**Key Features:**
- Multi-label classification across taxonomic hierarchy
- Flexible frontend selection (spectrograms, raw audio, pre-trained features)
- Support for frozen pre-trained feature extractors
- Mask-aware processing for variable-length inputs

Sources: [chirp/models/taxonomy_model.py:26-117]()

### HuBERT Architecture

The `HuBERTModel` implements self-supervised learning for audio representation learning, based on the HuBERT (Hidden-Unit BERT) approach.

**HuBERT Model Components**

```mermaid
graph TB
    subgraph "Feature Extraction"
        A[Raw Audio] --> B[Frontend]
        B --> C[EarlyFeatureExtractor]
        C --> D[Masking]
        D --> E[LateFeatureExtractor]
    end
    
    subgraph "Quantization"
        F[Quantizer Points]
        G[VectorQuantizer]
        H[ProductQuantizer]
        F --> G
        F --> H
    end
    
    subgraph "Training Objectives"
        I[Masked Language Model]
        J[Classification Tasks]
        K[Quantization Loss]
    end
    
    E --> F
    E --> I
    E --> J
    G --> K
    H --> K
    
    style A fill:#e1f5fe
    style I fill:#fff3e0
    style K fill:#e8f5e8
```

**HuBERT Configuration:**
- **Early Feature Extractor**: Convolutional layers for initial feature extraction
- **Late Feature Extractor**: Conformer blocks for contextual modeling
- **Quantizers**: Vector or Product Quantizers for discrete representations
- **Masking**: Random masking strategy for self-supervised learning

**Key Components:**

| Component | Class | Purpose |
|-----------|-------|---------|
| Early Features | `EarlyFeatureExtractor` | Initial conv-based feature extraction |
| Late Features | `conformer.Conformer` | Contextual modeling with attention |
| Quantizers | `quantizers.VectorQuantizer` | Discrete representation learning |
| Masking | `compute_mask_indices` | Self-supervised pre-training |

Sources: [chirp/models/hubert.py:221-679](), [chirp/models/hubert.py:48-135]()

### Conformer Architecture

The `Conformer` class implements the Conformer architecture, combining self-attention mechanisms with convolutional layers for sequence modeling.

**Conformer Block Structure**

```mermaid
graph TD
    A[Input] --> B[Feed Forward 1]
    B --> C[Multi-Head Self-Attention]
    C --> D[Convolution Module]
    D --> E[Feed Forward 2]
    E --> F[Layer Normalization]
    F --> G[Output]
    
    A --> H[Residual Connection]
    H --> C
    C --> I[Residual Connection]
    I --> D
    D --> J[Residual Connection]
    J --> E
    E --> K[Residual Connection]
    K --> F
    
    style A fill:#e1f5fe
    style G fill:#f3e5f5
```

**Conformer Features:**
- **Multi-Head Self-Attention**: Captures long-range dependencies
- **Convolutional Module**: Processes local patterns
- **Feed-Forward Networks**: Non-linear transformations
- **Residual Connections**: Gradient flow and training stability
- **Layer Normalization**: Input conditioning

The implementation supports multiple configuration options:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `model_dims` | Hidden dimension size | 512 |
| `num_blocks` | Number of conformer blocks | 1 |
| `atten_num_heads` | Attention heads | 8 |
| `kernel_size` | Convolution kernel size | 32 |
| `downsample` | Downsampling configuration | [] |

Sources: [chirp/models/conformer.py:27-138](), [chirp/models/layers.py:552-717]()

## Building Blocks and Layers

### Core Layer Components

The framework provides a comprehensive set of building blocks for constructing neural networks:

**Layer Architecture Map**

```mermaid
graph LR
    subgraph "Convolutional Blocks"
        A[MBConv] --> B[FusedMBConv]
        C[SqueezeAndExcitation] --> A
        D[EarlyFeatureExtractor] --> E[GroupNorm]
    end
    
    subgraph "Attention Blocks"
        F[SelfAttentionWithNormAndResidual] --> G[MultiHeadDotProductAttention]
        H[TransformerFeedForward] --> I[LayerNorm]
    end
    
    subgraph "Conformer Components"
        J[Conformer] --> F
        J --> K[LightConv1D]
        K --> L[FeedForward]
    end
    
    subgraph "Pooling and Utilities"
        M[StridedAutopool] --> N[ConvolutionalSubsampling]
        O[PositionalEmbedding] --> J
    end
    
    style A fill:#e1f5fe
    style F fill:#fff3e0
    style J fill:#e8f5e8
    style M fill:#f3e5f5
```

### Mobile Inverted Bottleneck Convolution

The `MBConv` and `FusedMBConv` layers implement mobile inverted bottleneck convolutions, commonly used in efficient architectures:

**MBConv Structure:**
1. **Expansion**: 1x1 convolution to expand channels
2. **Depthwise**: Depthwise separable convolution
3. **Squeeze-and-Excitation**: Optional attention mechanism
4. **Projection**: 1x1 convolution to reduce channels

**Key Parameters:**
- `expand_ratio`: Channel expansion factor
- `reduction_ratio`: SE block reduction ratio
- `strides`: Convolution stride for downsampling

Sources: [chirp/models/layers.py:85-217](), [chirp/models/layers.py:220-292]()

### Early Feature Extractor

The `EarlyFeatureExtractor` serves as the initial feature extraction component in HuBERT, implementing a series of convolutional layers:

**Architecture:**
- Multiple 1D convolutional layers with configurable dimensions
- Group normalization after the first layer
- Dropout for regularization
- Configurable activation functions

**Configuration Example:**
```python
conv_layer_tuples = [(512, 10, 5), (512, 3, 2), (512, 3, 2)]  # (dim, kernel, stride)
```

Sources: [chirp/models/layers.py:750-813]()

### Pooling and Subsampling

**StridedAutopool** implements learnable pooling with attention weights:
- Parameterized pooling that learns optimal aggregation
- Strided processing for efficient computation
- Used in classification heads for temporal aggregation

**ConvolutionalSubsampling** provides efficient downsampling:
- Two 2D convolutional layers with stride 2
- Combines frequency and channel dimensions
- Adds positional embeddings for conformer compatibility

Sources: [chirp/models/layers.py:720-747](), [chirp/models/conformer.py:190-235]()

## Configuration System

### Dynamic Model Instantiation

The configuration system enables dynamic model instantiation using `callable_config` and module globals:

**Configuration Architecture**

```mermaid
graph TD
    A[config_globals.py] --> B[Model Registry]
    B --> C[callable_config]
    C --> D[ConfigDict]
    D --> E[parse_config]
    E --> F[Model Instance]
    
    G[baseline.py] --> C
    H[presets.py] --> C
    I[hubert_base_pq.py] --> C
    
    B --> J[taxonomy_model]
    B --> K[hubert]
    B --> L[conformer]
    B --> M[efficientnet]
    
    style A fill:#e1f5fe
    style F fill:#f3e5f5
```

**Global Registry:**
The `get_globals()` function provides access to all model classes and utilities:

| Module | Components | Purpose |
|--------|------------|---------|
| `taxonomy_model` | `TaxonomyModel` | Species classification |
| `hubert` | `HuBERTModel`, `HuBERTEval` | Self-supervised learning |
| `conformer` | `Conformer` | Sequence modeling |
| `efficientnet` | `EfficientNet` | Efficient CNN architectures |
| `layers` | Building blocks | Reusable components |

Sources: [chirp/configs/config_globals.py:40-60]()

### Model Configuration Examples

**TaxonomyModel Configuration:**
```python
model_config = callable_config(
    "taxonomy_model.TaxonomyModel",
    num_classes={"label": 983, "genus": 247, "family": 64},
    encoder=callable_config("efficientnet.EfficientNet", ...),
    frontend=callable_config("frontend.MelSpectrogram", ...)
)
```

**HuBERT Configuration:**
```python
model_config = callable_config(
    "hubert.HuBERTModel",
    early_feature_extractor=callable_config("layers.EarlyFeatureExtractor", ...),
    late_feature_extractor=callable_config("conformer.Conformer", ...),
    quantizer=[callable_config("quantizers.ProductQuantizer", ...)]
)
```

Sources: [chirp/configs/hubert_base_pq.py:24-74](), [chirp/config_utils.py:49-68]()

## Model Integration Patterns

### Frontend Integration

Models can integrate with different frontend processors:

**Frontend Options:**
- **MelSpectrogram**: Traditional mel-scale spectrograms
- **STFT**: Short-time Fourier transform
- **Raw Audio**: Direct audio input with learned preprocessing
- **Pre-trained Features**: Frozen feature extractors

**Integration Pattern:**
```python
# Frontend processing
if self.frontend is not None:
    x = self.frontend(inputs, train=train)
elif self.hubert_feature_extractor is not None:
    x = self.hubert_feature_extractor(inputs)
else:
    x = inputs
```

Sources: [chirp/models/taxonomy_model.py:84-99]()

### Multi-Scale Processing

The framework supports multi-scale processing through:

**Downsampling Strategies:**
- Configurable downsampling points in Conformer blocks
- Strided convolutions in early feature extraction
- Adaptive pooling for variable-length sequences

**Readout Points:**
- Multiple intermediate representations
- Hierarchical feature extraction
- Task-specific head selection

Sources: [chirp/models/conformer.py:105-112](), [chirp/models/hubert.py:248-251]()

This architecture design enables flexible model composition while maintaining efficiency and modularity across different bioacoustic analysis tasks.

---

