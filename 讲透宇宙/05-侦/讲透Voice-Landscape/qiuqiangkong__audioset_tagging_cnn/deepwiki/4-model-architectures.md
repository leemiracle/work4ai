<!-- source: DeepWiki mcp.deepwiki.com · repo qiuqiangkong/audioset_tagging_cnn · page 4 Model Architectures · fetched 2026-12-09 -->

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch/models.py](pytorch/models.py)

</details>



This document provides a comprehensive overview of the neural network architectures available in the PANNs repository. These models are designed for large-scale audio pattern recognition tasks, particularly multi-label audio classification on the AudioSet dataset with 527 sound classes.

For information about training these models, see [Training System](#5). For details about using pre-trained models for inference, see [Inference System](#6).

## Architecture Overview

The repository provides a diverse collection of neural network architectures optimized for audio classification. All models share a common design pattern: they process raw audio waveforms, extract acoustic features, and output multi-label predictions for 527 AudioSet classes.

```mermaid
graph TD
    subgraph "Input Processing"
        A["Raw Audio Waveform<br/>(batch_size, data_length)"]
        B["Spectrogram Extractor<br/>torchlibrosa.stft.Spectrogram"]
        C["LogMel Extractor<br/>torchlibrosa.stft.LogmelFilterBank"]
        D["SpecAugmentation<br/>torchlibrosa.augmentation"]
    end
    
    subgraph "Feature Processing Paths"
        E["2D CNN Path<br/>Log-mel spectrograms"]
        F["1D CNN Path<br/>Raw waveforms"]
        G["Hybrid Path<br/>Wavegram + Log-mel"]
    end
    
    subgraph "Architecture Families"
        H["CNN Family<br/>Cnn6, Cnn10, Cnn14"]
        I["ResNet Family<br/>ResNet22, ResNet38, ResNet54"]
        J["Mobile Family<br/>MobileNetV1, MobileNetV2"]
        K["1D CNN Family<br/>LeeNet, DaiNet, Res1dNet"]
        L["Wavegram Family<br/>Wavegram_Cnn14"]
    end
    
    subgraph "Output Processing"
        M["Global Pooling<br/>Max + Average"]
        N["Fully Connected Layers<br/>fc1, fc_audioset"]
        O["Multi-label Output<br/>(batch_size, 527)"]
    end
    
    A --> B
    B --> C
    C --> D
    
    D --> E
    A --> F
    A --> G
    
    E --> H
    E --> I
    E --> J
    F --> K
    G --> L
    
    H --> M
    I --> M
    J --> M
    K --> M
    L --> M
    
    M --> N
    N --> O
```

**Sources:** [pytorch/models.py:1-3317]()

## Building Blocks

### Core Convolutional Blocks

The architecture implementations are built using standardized building blocks that ensure consistent initialization and activation patterns.

```mermaid
graph TD
    subgraph "ConvBlock Components"
        A["conv1<br/>nn.Conv2d(3x3)"]
        B["conv2<br/>nn.Conv2d(3x3)"]
        C["bn1<br/>nn.BatchNorm2d"]
        D["bn2<br/>nn.BatchNorm2d"]
        E["ReLU Activation"]
        F["Pooling Layer<br/>avg/max/avg+max"]
    end
    
    subgraph "Specialized Blocks"
        G["ConvBlock5x5<br/>5x5 convolutions"]
        H["AttBlock<br/>Attention mechanism"]
        I["InvertedResidual<br/>MobileNet block"]
    end
    
    subgraph "ResNet Blocks"
        J["_ResnetBasicBlock<br/>Residual connections"]
        K["_ResnetBottleneck<br/>1x1-3x3-1x1 pattern"]
    end
    
    A --> C
    C --> E
    E --> B
    B --> D
    D --> E
    E --> F
```

| Block Type | Key Features | Usage |
|------------|-------------|-------|
| `ConvBlock` | Two 3x3 convolutions, BatchNorm, flexible pooling | CNN family backbones |
| `ConvBlock5x5` | Single 5x5 convolution | Cnn6 architecture |
| `AttBlock` | Attention-based aggregation | Decision-level models |
| `_ResnetBasicBlock` | Skip connections, dropout | ResNet family |
| `_ResnetBottleneck` | Bottleneck design, 4x expansion | Deeper ResNets |

**Sources:** [pytorch/models.py:25-137]()

## CNN Architecture Family

### Core CNN Models

The CNN family represents the primary architecture line, with `Cnn14` being the flagship model achieving state-of-the-art performance.

```mermaid
graph TD
    subgraph "CNN Architecture Progression"
        A["Cnn6<br/>4 ConvBlock5x5 layers<br/>512-dim embedding"]
        B["Cnn10<br/>4 ConvBlock layers<br/>512-dim embedding"]
        C["Cnn14<br/>6 ConvBlock layers<br/>2048-dim embedding<br/>Main architecture"]
    end
    
    subgraph "Cnn14 Variants"
        D["Cnn14_no_specaug<br/>Disable SpecAugmentation"]
        E["Cnn14_no_dropout<br/>Disable dropout layers"]
        F["Cnn14_emb512<br/>512-dim embedding"]
        G["Cnn14_emb128<br/>128-dim embedding"]
        H["Cnn14_emb32<br/>32-dim embedding"]
    end
    
    subgraph "Sample Rate Variants"
        I["Cnn14_16k<br/>16kHz audio<br/>512 window, 160 hop<br/>64 mel bins"]
        J["Cnn14_8k<br/>8kHz audio<br/>256 window, 80 hop<br/>64 mel bins"]
    end
    
    subgraph "Feature Variants"
        K["Cnn14_mel32<br/>32 mel bins"]
        L["Cnn14_mel128<br/>128 mel bins"]
        M["Cnn14_mixup_time_domain<br/>Time-domain mixup"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
    C --> J
    C --> K
    C --> L
    C --> M
```

### Cnn14 Architecture Details

The `Cnn14` model follows a systematic design with progressively increasing channel dimensions and spatial downsampling:

| Layer | Input Channels | Output Channels | Pool Size | Output Shape |
|-------|---------------|-----------------|-----------|--------------|
| `conv_block1` | 1 | 64 | (2,2) | (batch, 64, T/2, 32) |
| `conv_block2` | 64 | 128 | (2,2) | (batch, 128, T/4, 16) |
| `conv_block3` | 128 | 256 | (2,2) | (batch, 256, T/8, 8) |
| `conv_block4` | 256 | 512 | (2,2) | (batch, 512, T/16, 4) |
| `conv_block5` | 512 | 1024 | (2,2) | (batch, 1024, T/32, 2) |
| `conv_block6` | 1024 | 2048 | (1,1) | (batch, 2048, T/32, 2) |

**Sources:** [pytorch/models.py:139-227](), [pytorch/models.py:399-566]()

## ResNet Architecture Family

### ResNet Model Hierarchy

The ResNet family adapts computer vision ResNet principles for audio spectrograms, providing deeper architectures with skip connections.

```mermaid
graph TD
    subgraph "ResNet Components"
        A["_ResnetBasicBlock<br/>3x3-3x3 convolutions<br/>Skip connections"]
        B["_ResnetBottleneck<br/>1x1-3x3-1x1 pattern<br/>4x channel expansion"]
        C["_ResNet<br/>Base ResNet implementation<br/>Layer construction"]
    end
    
    subgraph "ResNet Models"
        D["ResNet22<br/>layers=[2,2,2,2]<br/>BasicBlock"]
        E["ResNet38<br/>layers=[3,4,6,3]<br/>BasicBlock"]
        F["ResNet54<br/>layers=[3,4,6,3]<br/>Bottleneck"]
    end
    
    subgraph "Processing Flow"
        G["ConvBlock1<br/>Initial feature extraction"]
        H["ResNet Backbone<br/>Skip connections"]
        I["ConvBlock After<br/>Final processing"]
        J["Global Pooling<br/>Temporal aggregation"]
    end
    
    A --> D
    A --> E
    B --> F
    
    D --> G
    E --> G
    F --> G
    
    G --> H
    H --> I
    I --> J
```

**Sources:** [pytorch/models.py:569-856](), [pytorch/models.py:858-1030]()

## Mobile Architecture Family

### MobileNet Implementations

The mobile architectures provide efficient inference options using depthwise separable convolutions and inverted residuals.

```mermaid
graph TD
    subgraph "MobileNetV1 Structure"
        A["conv_bn<br/>Standard 3x3 conv"]
        B["conv_dw<br/>Depthwise + Pointwise"]
        C["Sequential Blocks<br/>13 depthwise layers"]
    end
    
    subgraph "MobileNetV2 Structure"
        D["InvertedResidual<br/>Expand-Depthwise-Project"]
        E["Residual Connections<br/>Skip connections"]
        F["Bottleneck Design<br/>Channel reduction"]
    end
    
    subgraph "Configuration"
        G["MobileNetV1<br/>1024 output channels<br/>Lightweight design"]
        H["MobileNetV2<br/>1280 output channels<br/>Inverted residuals"]
    end
    
    A --> B
    B --> C
    C --> G
    
    D --> E
    E --> F
    F --> H
```

| Model | Parameters | Key Innovation | Output Channels |
|-------|------------|----------------|-----------------|
| `MobileNetV1` | Lightweight | Depthwise separable convolutions | 1024 |
| `MobileNetV2` | Efficient | Inverted residuals with linear bottlenecks | 1280 |

**Sources:** [pytorch/models.py:1305-1602]()

## 1D CNN Architecture Family

### Raw Waveform Processing

The 1D CNN family operates directly on raw audio waveforms, bypassing traditional spectrogram computation.

```mermaid
graph TD
    subgraph "LeeNet Family"
        A["LeeNet11<br/>9 conv layers<br/>256-dim output"]
        B["LeeNet24<br/>18 conv layers<br/>1024-dim output"]
        C["LeeNetConvBlock<br/>1D convolutions<br/>Max pooling"]
    end
    
    subgraph "DaiNet Architecture"
        D["DaiNet19<br/>ResNet-style blocks<br/>1D residual connections"]
        E["DaiNetResBlock<br/>4-layer residual<br/>Skip connections"]
    end
    
    subgraph "Res1dNet Family"
        F["Res1dNet31<br/>layers=[2,2,2,2,2,2,2]<br/>Dilated convolutions"]
        G["Res1dNet51<br/>layers=[2,3,4,6,4,3,2]<br/>Deeper architecture"]
        H["_ResnetBasicBlockWav1d<br/>1D residual blocks<br/>Dilation pattern"]
    end
    
    A --> C
    B --> C
    D --> E
    F --> H
    G --> H
```

### 1D Processing Pipeline

```mermaid
graph LR
    A["Raw Audio<br/>(batch, length)"] --> B["Add Channel Dim<br/>(batch, 1, length)"]
    B --> C["1D Convolutions<br/>Feature extraction"]
    C --> D["Pooling Operations<br/>Temporal downsampling"]
    D --> E["Global Aggregation<br/>Max + Mean pooling"]
    E --> F["Classification Head<br/>527 classes"]
```

**Sources:** [pytorch/models.py:1605-2131]()

## Wavegram Architecture Family

### Hybrid Feature Processing

The Wavegram family combines raw waveform processing with traditional spectrogram features, achieving the best performance in the repository.

```mermaid
graph TD
    subgraph "Wavegram Processing Path"
        A["Raw Audio Input<br/>(batch, length)"]
        B["pre_conv0<br/>1D conv, stride=5"]
        C["ConvPreWavBlock<br/>3 layers, dilated conv"]
        D["Reshape to 2D<br/>(batch, 4, 32, time)"]
        E["pre_block4<br/>2D processing"]
    end
    
    subgraph "Spectrogram Path"
        F["Spectrogram Extractor<br/>STFT computation"]
        G["LogMel Extractor<br/>Mel filterbank"]
        H["conv_block1<br/>Initial 2D conv"]
    end
    
    subgraph "Feature Fusion"
        I["Concatenation<br/>Channel dimension"]
        J["Shared CNN Backbone<br/>conv_block2-6"]
        K["Global Pooling<br/>Classification head"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    A --> F
    F --> G
    G --> H
    
    E --> I
    H --> I
    I --> J
    J --> K
```

### Wavegram Model Variants

| Model | Wavegram Channels | Mel Bins | Key Features |
|-------|------------------|----------|--------------|
| `Wavegram_Cnn14` | 64 → 128 | None | Pure wavegram features |
| `Wavegram_Logmel_Cnn14` | 64 → 128 | 64 | Wavegram + log-mel fusion |
| `Wavegram_Logmel128_Cnn14` | 64 → 256 | 128 | Higher resolution features |

**Sources:** [pytorch/models.py:2226-2539]()

## Decision-Level Architecture Family

### Sound Event Detection Models

The decision-level models are specifically designed for sound event detection (SED) tasks, providing frame-wise predictions in addition to clip-level classifications.

```mermaid
graph TD
    subgraph "Shared Backbone"
        A["Cnn14 Feature Extractor<br/>6 ConvBlock layers"]
        B["Feature Maps<br/>(batch, 2048, time/32)"]
    end
    
    subgraph "Temporal Processing"
        C["1D Pooling<br/>kernel_size=3, stride=1"]
        D["FC Layer<br/>2048 → 2048"]
        E["Segmentwise Predictions<br/>(batch, time/32, 527)"]
    end
    
    subgraph "Aggregation Strategies"
        F["DecisionLevelMax<br/>torch.max(dim=1)"]
        G["DecisionLevelAvg<br/>torch.mean(dim=1)"]
        H["DecisionLevelAtt<br/>AttBlock aggregation"]
    end
    
    subgraph "Output Processing"
        I["Framewise Output<br/>Interpolated to original length"]
        J["Clipwise Output<br/>Aggregated prediction"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    E --> F
    E --> G
    E --> H
    
    F --> I
    G --> I
    H --> I
    
    F --> J
    G --> J
    H --> J
```

| Model | Aggregation Method | Use Case |
|-------|-------------------|----------|
| `Cnn14_DecisionLevelMax` | Maximum over time | Event detection |
| `Cnn14_DecisionLevelAvg` | Average over time | Balanced prediction |
| `Cnn14_DecisionLevelAtt` | Attention-weighted | Adaptive aggregation |

**Sources:** [pytorch/models.py:3012-3316]()

## Common Design Patterns

### Feature Extraction Pipeline

All models follow a consistent feature extraction pattern, allowing for easy comparison and experimentation:

```mermaid
graph LR
    A["Raw Audio<br/>32kHz mono"] --> B["Feature Extraction<br/>STFT + LogMel"]
    B --> C["Data Augmentation<br/>SpecAugmentation"]
    C --> D["Mixup Augmentation<br/>Training only"]
    D --> E["CNN Processing<br/>Architecture-specific"]
    E --> F["Global Aggregation<br/>Max + Mean pooling"]
    F --> G["Classification Head<br/>527 AudioSet classes"]
```

### Initialization and Training

All models use consistent initialization schemes and training patterns:

- **Weight Initialization**: Xavier uniform for convolutions, constant for batch norm
- **Dropout**: 0.2 for feature layers, 0.5 for classifier
- **Activation**: ReLU for hidden layers, Sigmoid for output
- **Output Format**: Dictionary with `clipwise_output` and `embedding` keys

**Sources:** [pytorch/models.py:10-23](), [pytorch/models.py:139-227]()

---

