<!-- source: DeepWiki mcp.deepwiki.com · repo clovaai/aasist · page 3 Model Architectures · fetched 2026-12-09 -->

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/AASIST.py](models/AASIST.py)
- [models/RawNet2Spoof.py](models/RawNet2Spoof.py)
- [models/RawNetGatSpoofST.py](models/RawNetGatSpoofST.py)

</details>



## Purpose and Scope

This document provides an overview of the different model architectures available in the AASIST system for audio anti-spoofing. The page describes the structure, components, and data flow of each architecture, highlighting their key features and design principles. For information about data processing and pipeline, see [Data Processing Pipeline](#2.1). For details on training and evaluation, see [Training and Evaluation Pipeline](#2.2).

## Overview of Available Architectures

The AASIST framework provides three main model architectures, each with its unique approach to audio anti-spoofing:

1. **AASIST** - Audio Anti-Spoofing using Integrated Spectro-Temporal Graph Attention Networks
2. **RawNet2Spoof** - End-to-End anti-spoofing with RawNet2
3. **RawNetGatSpoofST** - End-to-end spectro-temporal graph attention networks for anti-spoofing

### Architecture Comparison Overview

```mermaid
flowchart LR
    subgraph "Common Components"
        SincConv["Sinc Convolution"]
        ResidualBlocks["Residual Blocks"]
    end
    
    subgraph "Model-Specific Components"
        GAT["Graph Attention Networks"]
        HeterGAT["Heterogeneous GAT"]
        GRU["GRU Layers"]
        AttnMech["Attention Mechanisms"]
    end
    
    SincConv --> AASIST
    SincConv --> RawNet2
    SincConv --> RawGAT
    
    ResidualBlocks --> AASIST
    ResidualBlocks --> RawNet2
    ResidualBlocks --> RawGAT
    
    GAT --> AASIST
    GAT --> RawGAT
    
    HeterGAT --> AASIST
    
    GRU --> RawNet2
    
    AttnMech --> RawNet2
    
    AASIST --> Output["Classification Output"]
    RawNet2 --> Output
    RawGAT --> Output
    
    classDef model fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class AASIST,RawNet2,RawGAT model;
```

Sources: [models/AASIST.py](), [models/RawNet2Spoof.py](), [models/RawNetGatSpoofST.py]()

## AASIST Model Architecture

AASIST (Audio Anti-Spoofing using Integrated Spectro-Temporal Graph Attention Networks) is the primary model introduced in this repository. It employs graph attention networks to model both spectral and temporal relationships in the input audio.

### Key Components

```mermaid
classDiagram
    class Model {
        +__init__(d_args)
        +forward(x, Freq_aug)
    }
    
    class GraphAttentionLayer {
        +__init__(in_dim, out_dim)
        +forward(x)
        -_derive_att_map(x)
        -_project(x, att_map)
    }
    
    class HtrgGraphAttentionLayer {
        +__init__(in_dim, out_dim)
        +forward(x1, x2, master)
        -_update_master(x, master)
        -_derive_att_map(x, num_type1, num_type2)
    }
    
    class GraphPool {
        +__init__(k, in_dim, p)
        +forward(h)
        -top_k_graph(scores, h, k)
    }
    
    class CONV {
        +__init__(out_channels, kernel_size, sample_rate, etc)
        +forward(x, mask)
        +to_mel(hz)
        +to_hz(mel)
    }
    
    class Residual_block {
        +__init__(nb_filts, first)
        +forward(x)
    }
    
    Model --> CONV : "uses"
    Model --> Residual_block : "uses"
    Model --> GraphAttentionLayer : "uses"
    Model --> HtrgGraphAttentionLayer : "uses"
    Model --> GraphPool : "uses"
```

Sources: [models/AASIST.py:469-607]()

### AASIST Architecture Data Flow

```mermaid
flowchart TD
    Input["Raw Audio Input"] --> SincConv["Sinc Convolution\nCONV class"]
    SincConv --> Pooling["Max Pooling"]
    Pooling --> BatchNorm["Batch Normalization"]
    BatchNorm --> Encoder["Residual Encoder\n6 Residual Blocks"]
    
    Encoder --> SpectralPath["Spectral Path\nMax along time dimension"]
    Encoder --> TemporalPath["Temporal Path\nMax along frequency dimension"]
    
    SpectralPath --> GATS["Spectral Graph Attention\nGAT_layer_S"]
    TemporalPath --> GATT["Temporal Graph Attention\nGAT_layer_T"]
    
    GATS --> PoolS["Graph Pooling\npool_S"]
    GATT --> PoolT["Graph Pooling\npool_T"]
    
    PoolS --> HtrgGAT1["Heterogeneous GAT\nHtrgGAT_layer_ST11/12"]
    PoolT --> HtrgGAT1
    
    PoolS --> HtrgGAT2["Heterogeneous GAT\nHtrgGAT_layer_ST21/22"]
    PoolT --> HtrgGAT2
    
    HtrgGAT1 --> MaxPool["Max Pooling\nCombine paths"]
    HtrgGAT2 --> MaxPool
    
    MaxPool --> Features["Feature Extraction\nMax/Avg of S/T paths"]
    Features --> FullyConnected["Fully Connected\nout_layer"]
    FullyConnected --> Output["Output\nBonafide or Spoof"]
```

Sources: [models/AASIST.py:469-607](), [models/AASIST.py:528-607]()

### AASIST Distinctive Features

1. **Integrated Spectro-Temporal Approach**: AASIST processes both spectral and temporal features of audio using separate attention pathways, then integrates them using heterogeneous graph attention networks.

2. **Graph Attention Networks**: Three types of GAT layers are utilized:
   - Regular GAT for spectral and temporal paths separately
   - Heterogeneous GAT for integrating spectral and temporal information
   - Master node concept for global information aggregation

3. **Dual Inference Paths**: The model employs two parallel heterogeneous GAT pathways and combines them through max pooling, providing robustness.

Sources: [models/AASIST.py:500-516](), [models/AASIST.py:560-582]()

## RawNet2Spoof Model Architecture

RawNet2Spoof is an end-to-end anti-spoofing model adapted from the RawNet2 architecture. It primarily uses residual blocks and GRU-based sequence modeling.

### Key Components

```mermaid
classDiagram
    class Model {
        +__init__(d_args)
        +forward(x, Freq_aug)
        -_make_attention_fc(in_features, l_out_features)
        -_make_layer(nb_blocks, nb_filts, first)
    }
    
    class SincConv {
        +__init__(out_channels, kernel_size, etc)
        +forward(x)
        +to_mel(hz)
        +to_hz(mel)
    }
    
    class Residual_block {
        +__init__(nb_filts, first)
        +forward(x)
    }
    
    Model --> SincConv : "uses"
    Model --> Residual_block : "uses"
```

Sources: [models/RawNet2Spoof.py:168-327]()

### RawNet2Spoof Architecture Data Flow

```mermaid
flowchart TD
    Input["Raw Audio Input"] --> SincConv["Sinc Convolution\nSincConv class"]
    SincConv --> Pooling["Max Pooling"]
    Pooling --> BatchNorm["Batch Normalization"]
    BatchNorm --> SELU["SELU Activation"]
    
    SELU --> ResBlock0["Residual Block 0\nblock0"]
    ResBlock0 --> Attention0["Attention Block\nfc_attention0"]
    
    Attention0 --> ResBlock1["Residual Block 1\nblock1"]
    ResBlock1 --> Attention1["Attention Block\nfc_attention1"]
    
    Attention1 --> ResBlock2["Residual Block 2\nblock2"]
    ResBlock2 --> Attention2["Attention Block\nfc_attention2"]
    
    Attention2 --> ResBlock3["Residual Block 3\nblock3"]
    ResBlock3 --> Attention3["Attention Block\nfc_attention3"]
    
    Attention3 --> ResBlock4["Residual Block 4\nblock4"]
    ResBlock4 --> Attention4["Attention Block\nfc_attention4"]
    
    Attention4 --> ResBlock5["Residual Block 5\nblock5"]
    ResBlock5 --> Attention5["Attention Block\nfc_attention5"]
    
    Attention5 --> BatchNorm2["Batch Normalization\nbn_before_gru"]
    BatchNorm2 --> SELU2["SELU Activation"]
    
    SELU2 --> GRU["GRU Layers\ngru"]
    GRU --> FC1["Fully Connected\nfc1_gru"]
    FC1 --> FC2["Fully Connected\nfc2_gru"]
    FC2 --> LogSoftmax["LogSoftmax\nOutput"]
```

Sources: [models/RawNet2Spoof.py:238-306]()

### RawNet2Spoof Distinctive Features

1. **Attention Mechanism**: Uses multiple attention blocks after each residual block to focus on important features.

2. **Recurrent Neural Network**: Incorporates GRU layers for temporal sequence modeling.

3. **Multi-level Feature Extraction**: Employs a deep stack of residual blocks with progressive feature refinement.

Sources: [models/RawNet2Spoof.py:198-215](), [models/RawNet2Spoof.py:219-224]()

## RawNetGatSpoofST Model Architecture

RawNetGatSpoofST combines elements from both AASIST and RawNet2, using graph attention networks for both spectral and temporal processing in a different configuration.

### Key Components

```mermaid
classDiagram
    class Model {
        +__init__(d_args)
        +forward(x, Freq_aug)
    }
    
    class GraphAttentionLayer {
        +__init__(in_dim, out_dim)
        +forward(x)
        -_derive_att_map(x)
        -_project(x, att_map)
    }
    
    class GraphPool {
        +__init__(k, in_dim, p)
        +forward(h)
        -top_k_graph(scores, h, k)
    }
    
    class CONV {
        +__init__(out_channels, kernel_size, sample_rate, etc)
        +forward(x, mask)
    }
    
    class Residual_block {
        +__init__(nb_filts, first)
        +forward(x)
    }
    
    Model --> CONV : "uses"
    Model --> Residual_block : "uses"
    Model --> GraphAttentionLayer : "uses"
    Model --> GraphPool : "uses"
```

Sources: [models/RawNetGatSpoofST.py:281-356]()

### RawNetGatSpoofST Architecture Data Flow

```mermaid
flowchart TD
    Input["Raw Audio Input"] --> SincConv["Sinc Convolution\nCONV class"]
    SincConv --> Pooling["Max Pooling"]
    Pooling --> BatchNorm["Batch Normalization"]
    BatchNorm --> SELU["SELU Activation"]
    
    SELU --> EncoderT["Temporal Encoder\nencoder_T\n6 Residual Blocks"]
    SELU --> EncoderS["Spectral Encoder\nencoder_S\n6 Residual Blocks"]
    
    EncoderT --> MaxPoolT["Max along time dimension"]
    EncoderS --> MaxPoolS["Max along frequency dimension"]
    
    MaxPoolT --> GATT["Temporal Graph Attention\nGAT_layer_T"]
    MaxPoolS --> GATS["Spectral Graph Attention\nGAT_layer_S"]
    
    GATT --> PoolT["Graph Pooling\npool_T"]
    GATS --> PoolS["Graph Pooling\npool_S"]
    
    PoolT --> ProjT["Projection\nproj_T"]
    PoolS --> ProjS["Projection\nproj_S"]
    
    ProjT --> Multiplication["Element-wise Multiplication\ngat_ST"]
    ProjS --> Multiplication
    
    Multiplication --> GATST["Graph Attention\nGAT_layer_ST"]
    GATST --> PoolST["Graph Pooling\npool_ST"]
    PoolST --> ProjST["Projection\nproj_ST"]
    ProjST --> FC["Fully Connected\nout_layer"]
    FC --> Output["Output\nBonafide or Spoof"]
```

Sources: [models/RawNetGatSpoofST.py:324-355]()

### RawNetGatSpoofST Distinctive Features

1. **Parallel Encoders**: Uses separate residual encoder stacks for spectral and temporal processing.

2. **Feature Fusion**: Employs element-wise multiplication to combine spectral and temporal features before final GAT processing.

3. **Compact Architecture**: Compared to AASIST, it has a simpler architecture without the heterogeneous GAT or multiple inference paths.

Sources: [models/RawNetGatSpoofST.py:295-301](), [models/RawNetGatSpoofST.py:349-353]()

## Comparison of Model Architectures

### Feature Comparison

| Feature | AASIST | RawNet2Spoof | RawNetGatSpoofST |
|---------|--------|--------------|-----------------|
| Primary Architecture | Graph-based with heterogeneous GAT | Residual with GRU | Graph-based with separate encoders |
| Initial Layer | Sinc Convolution | Sinc Convolution | Sinc Convolution |
| Feature Extraction | Residual blocks | Residual blocks with attention | Parallel residual blocks |
| Temporal Modeling | Graph attention | GRU | Graph attention |
| Spectral Modeling | Graph attention | Implicit in residual | Graph attention |
| Feature Integration | Heterogeneous GAT | Sequential | Element-wise multiplication |
| Model Complexity | High (multiple GAT types) | Medium | Medium |

Sources: [models/AASIST.py](), [models/RawNet2Spoof.py](), [models/RawNetGatSpoofST.py]()

### Common Building Blocks

All three architectures share several common building blocks:

1. **Sinc Convolution**: All models use sinc convolutions as the first layer to process raw audio waveforms. This is implemented as `CONV` in AASIST and RawNetGatSpoofST, and as `SincConv` in RawNet2Spoof.

2. **Residual Blocks**: All architectures employ residual blocks, though with different configurations. AASIST and RawNetGatSpoofST use 2D convolutions in their residual blocks, while RawNet2Spoof uses 1D convolutions.

3. **Feature Pooling**: All models apply various forms of pooling to extract and condense relevant features.

Sources: [models/AASIST.py:325-411](), [models/RawNet2Spoof.py:15-103](), [models/RawNetGatSpoofST.py:137-222]()

## Using These Models

The framework allows for easy selection between these model architectures through the configuration system. Each model is implemented as a class named `Model` in its respective file, making them easily interchangeable in the main training and evaluation pipeline.

For example, to use AASIST:
```
python main.py --config ./config/AASIST.conf
```

Or to use RawNet2Spoof:
```
python main.py --config ./config/RawNet2_baseline.conf
```

Sources: [README.md:30-37](), [README.md:43-51]()

For more detailed information about individual model architectures, see:
- [AASIST Model](#3.1)
- [RawNet2Spoof Model](#3.2)
- [RawNetGatSpoofST Model](#3.3)

For information about model configuration, see [Configuration Files](#5.2).

---

