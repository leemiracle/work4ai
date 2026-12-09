<!-- source: DeepWiki mcp.deepwiki.com · repo wesbz/SoundStream · page 4 Discriminators · fetched 2026-12-09 -->

# Discriminators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [net.py](net.py)

</details>



## Purpose and Scope

This document covers the dual discriminator system used in the SoundStream neural audio codec for adversarial training. The discriminators analyze both time-domain and frequency-domain representations of audio to guide the generator toward producing realistic audio reconstructions.

The system consists of two complementary discriminators: `WaveDiscriminator` for time-domain analysis and `STFTDiscriminator` for frequency-domain analysis. For information about the generator being trained against these discriminators, see [SoundStream Generator](#3). For details about the training loop that orchestrates the adversarial process, see [Training System](#6).

## Architecture Overview

The discriminator system implements a multi-scale, multi-domain approach to audio discrimination, combining time-domain waveform analysis with frequency-domain spectral analysis.

```mermaid
graph TB
    subgraph "Input Audio Processing"
        AudioReal["Real Audio x"]
        AudioGen["Generated Audio G_x"]
    end
    
    subgraph "Time Domain Analysis"
        WaveDisc["WaveDiscriminator"]
        WaveDisc1["WaveDiscriminatorBlock<br/>Scale 1"]
        WaveDisc2["WaveDiscriminatorBlock<br/>Scale 2"] 
        WaveDisc4["WaveDiscriminatorBlock<br/>Scale 4"]
        AvgPool["AvgPool1d<br/>Downsampling"]
    end
    
    subgraph "Frequency Domain Analysis"
        STFT["STFT Transform"]
        STFTDisc["STFTDiscriminator"]
        ResUnit2D["ResidualUnit2d<br/>Building Blocks"]
    end
    
    subgraph "Output Features"
        WaveFeats["Wave Feature Maps<br/>Multi-scale"]
        STFTFeats["STFT Feature Maps<br/>Spectral"]
    end
    
    AudioReal --> WaveDisc
    AudioGen --> WaveDisc
    AudioReal --> STFT
    AudioGen --> STFT
    
    WaveDisc --> WaveDisc1
    WaveDisc1 --> AvgPool
    AvgPool --> WaveDisc2
    WaveDisc2 --> AvgPool
    AvgPool --> WaveDisc4
    
    STFT --> STFTDisc
    STFTDisc --> ResUnit2D
    
    WaveDisc1 --> WaveFeats
    WaveDisc2 --> WaveFeats
    WaveDisc4 --> WaveFeats
    STFTDisc --> STFTFeats
```

Sources: [net.py:227-252](), [net.py:290-344]()

## WaveDiscriminator - Time Domain Analysis

The `WaveDiscriminator` operates directly on audio waveforms, using multiple scales to capture patterns at different temporal resolutions. It consists of multiple `WaveDiscriminatorBlock` instances operating on progressively downsampled versions of the input audio.

### WaveDiscriminatorBlock Architecture

Each `WaveDiscriminatorBlock` implements a convolutional hierarchy that processes raw audio waveforms through increasingly complex feature representations.

```mermaid
graph TD
    Input["Input Waveform<br/>1 channel"] --> Pad["ReflectionPad1d<br/>padding=7"]
    Pad --> Conv1["WNConv1d<br/>1→16 channels<br/>kernel=15"]
    Conv1 --> LReLU1["LeakyReLU<br/>slope=0.2"]
    
    LReLU1 --> Conv2["WNConv1d<br/>16→64 channels<br/>kernel=41, stride=4<br/>groups=4"]
    Conv2 --> LReLU2["LeakyReLU<br/>slope=0.2"]
    
    LReLU2 --> Conv3["WNConv1d<br/>64→256 channels<br/>kernel=41, stride=4<br/>groups=16"]
    Conv3 --> LReLU3["LeakyReLU<br/>slope=0.2"]
    
    LReLU3 --> Conv4["WNConv1d<br/>256→1024 channels<br/>kernel=41, stride=4<br/>groups=64"]
    Conv4 --> LReLU4["LeakyReLU<br/>slope=0.2"]
    
    LReLU4 --> Conv5["WNConv1d<br/>1024→1024 channels<br/>kernel=41, stride=4<br/>groups=256"]
    Conv5 --> LReLU5["LeakyReLU<br/>slope=0.2"]
    
    LReLU5 --> Conv6["WNConv1d<br/>1024→1024 channels<br/>kernel=5, stride=1"]
    Conv6 --> LReLU6["LeakyReLU<br/>slope=0.2"]
    
    LReLU6 --> ConvFinal["WNConv1d<br/>1024→1 channels<br/>kernel=3, stride=1"]
    
    LReLU1 --> FeatureMap["Feature Maps<br/>for Feature Matching"]
    LReLU2 --> FeatureMap
    LReLU3 --> FeatureMap
    LReLU4 --> FeatureMap
    LReLU5 --> FeatureMap
    LReLU6 --> FeatureMap
    ConvFinal --> FeatureMap
```

Sources: [net.py:169-225]()

### Multi-Scale Processing

The `WaveDiscriminator` creates multiple discriminators operating at different temporal scales by progressively downsampling the input audio.

| Scale | Downsampling Factor | Purpose |
|-------|-------------------|---------|
| 1 | 1x (original) | Fine-grained temporal details |
| 2 | 2x downsampled | Mid-level temporal patterns |
| 4 | 4x downsampled | Coarse temporal structures |

```mermaid
graph LR
    subgraph "Multi-Scale Wave Discrimination"
        Input["Original Audio"]
        
        Input --> Disc1["disc_1<br/>WaveDiscriminatorBlock"]
        Input --> Down1["AvgPool1d<br/>kernel=4, stride=2"]
        Down1 --> Disc2["disc_2<br/>WaveDiscriminatorBlock"]
        Down1 --> Down2["AvgPool1d<br/>kernel=4, stride=2"]
        Down2 --> Disc4["disc_4<br/>WaveDiscriminatorBlock"]
        
        Disc1 --> Features1["Scale 1 Features"]
        Disc2 --> Features2["Scale 2 Features"]
        Disc4 --> Features4["Scale 4 Features"]
    end
```

Sources: [net.py:227-252]()

### Implementation Details

The `WaveDiscriminator` uses several key architectural choices:

- **Weight Normalization**: All convolutions use `weight_norm` via the `WNConv1d` helper function [net.py:165-166]()
- **Grouped Convolutions**: Later layers use grouped convolutions to reduce parameters while maintaining representational capacity [net.py:180-197]()
- **Feature Length Tracking**: The `features_lengths` method calculates output dimensions for each layer to support variable-length inputs [net.py:208-217]()

## STFTDiscriminator - Frequency Domain Analysis

The `STFTDiscriminator` operates on Short-Time Fourier Transform (STFT) representations of audio, analyzing spectral patterns in the frequency-time domain using 2D convolutions.

### ResidualUnit2d Building Blocks

The core building block is `ResidualUnit2d`, which implements residual connections for 2D convolutions with separate stride control for time and frequency dimensions.

```mermaid
graph TD
    Input2D["Input STFT<br/>2D Feature Map"] --> MainPath["Main Processing Path"]
    Input2D --> SkipPath["Skip Connection Path"]
    
    subgraph "Main Processing"
        MainPath --> Conv2D1["Conv2d<br/>kernel=(3,3)<br/>padding=same"]
        Conv2D1 --> ELU1["ELU Activation"]
        ELU1 --> Pad2D["F.pad<br/>[s_t+1,0,s_f+1,0]"]
        Pad2D --> Conv2D2["Conv2d<br/>kernel=(s_f+2,s_t+2)<br/>stride=(s_f,s_t)"]
    end
    
    subgraph "Skip Connection"
        SkipPath --> SkipConv["Conv2d<br/>1x1 kernel<br/>stride=(s_f,s_t)"]
    end
    
    Conv2D2 --> Add["Addition"]
    SkipConv --> Add
    Add --> Output["Output Feature Map"]
```

Sources: [net.py:257-287]()

### STFTDiscriminator Layer Stack

The `STFTDiscriminator` combines multiple `ResidualUnit2d` blocks with varying stride patterns to progressively downsample the frequency-time representation.

| Layer | Input Channels | Output Channels | Time Stride | Frequency Stride | Purpose |
|-------|---------------|----------------|-------------|------------------|---------|
| Initial | 2 | 32 | - | - | STFT preprocessing |
| ResUnit 1 | 32 | 2*C | 1 | 2 | Initial feature extraction |
| ResUnit 2 | 2*C | 4*C | 2 | 2 | Temporal downsampling |
| ResUnit 3 | 4*C | 4*C | 1 | 2 | Frequency downsampling |
| ResUnit 4 | 4*C | 8*C | 2 | 2 | Joint downsampling |
| ResUnit 5 | 8*C | 8*C | 1 | 2 | Frequency focus |
| ResUnit 6 | 8*C | 16*C | 2 | 2 | Final downsampling |
| Output | 16*C | 1 | - | - | Classification head |

```mermaid
graph TD
    STFTInput["STFT Input<br/>2 channels<br/>(real, imaginary)"] --> InitConv["Conv2d<br/>2→32 channels<br/>kernel=(7,7)"]
    InitConv --> InitELU["ELU"]
    
    InitELU --> RU1["ResidualUnit2d<br/>32→2*C<br/>s_t=1, s_f=2"]
    RU1 --> ELU1["ELU"]
    
    ELU1 --> RU2["ResidualUnit2d<br/>2*C→4*C<br/>s_t=2, s_f=2"]
    RU2 --> ELU2["ELU"]
    
    ELU2 --> RU3["ResidualUnit2d<br/>4*C→4*C<br/>s_t=1, s_f=2"]
    RU3 --> ELU3["ELU"]
    
    ELU3 --> RU4["ResidualUnit2d<br/>4*C→8*C<br/>s_t=2, s_f=2"]
    RU4 --> ELU4["ELU"]
    
    ELU4 --> RU5["ResidualUnit2d<br/>8*C→8*C<br/>s_t=1, s_f=2"]
    RU5 --> ELU5["ELU"]
    
    ELU5 --> RU6["ResidualUnit2d<br/>8*C→16*C<br/>s_t=2, s_f=2"]
    RU6 --> ELU6["ELU"]
    
    ELU6 --> FinalConv["Conv2d<br/>16*C→1<br/>kernel=(F_bins//64, 1)"]
```

Sources: [net.py:290-344]()

## Feature Extraction and Integration

Both discriminators return hierarchical feature maps that serve dual purposes in the adversarial training process:

1. **Adversarial Loss**: Final layer outputs provide real/fake classification signals
2. **Feature Matching Loss**: Intermediate layer outputs enable feature matching between real and generated audio

### Feature Map Structure

```mermaid
graph TB
    subgraph "WaveDiscriminator Features"
        WaveInput["Audio Waveform"] --> WaveBlock["WaveDiscriminatorBlock"]
        WaveBlock --> WaveF1["Layer 1 Features<br/>16 channels"]
        WaveBlock --> WaveF2["Layer 2 Features<br/>64 channels"]
        WaveBlock --> WaveF3["Layer 3 Features<br/>256 channels"]
        WaveBlock --> WaveF4["Layer 4 Features<br/>1024 channels"]
        WaveBlock --> WaveF5["Layer 5 Features<br/>1024 channels"]
        WaveBlock --> WaveF6["Layer 6 Features<br/>1024 channels"]
        WaveBlock --> WaveF7["Final Output<br/>1 channel"]
    end
    
    subgraph "STFTDiscriminator Features"
        STFTInput["STFT Spectrogram"] --> STFTBlock["STFTDiscriminator"]
        STFTBlock --> STFTF1["Layer 1 Features<br/>32 channels"]
        STFTBlock --> STFTF2["Layer 2 Features<br/>2*C channels"]
        STFTBlock --> STFTF3["Layer 3 Features<br/>4*C channels"]
        STFTBlock --> STFTF4["Layer 4 Features<br/>4*C channels"]
        STFTBlock --> STFTF5["Layer 5 Features<br/>8*C channels"]
        STFTBlock --> STFTF6["Layer 6 Features<br/>8*C channels"]
        STFTBlock --> STFTF7["Layer 7 Features<br/>16*C channels"]
        STFTBlock --> STFTF8["Final Output<br/>1 channel"]
    end
    
    subgraph "Loss Computation"
        WaveF1 --> FeatureMatch["Feature Matching Loss"]
        WaveF2 --> FeatureMatch
        WaveF3 --> FeatureMatch
        WaveF4 --> FeatureMatch
        WaveF5 --> FeatureMatch
        WaveF6 --> FeatureMatch
        STFTF1 --> FeatureMatch
        STFTF2 --> FeatureMatch
        STFTF3 --> FeatureMatch
        STFTF4 --> FeatureMatch
        STFTF5 --> FeatureMatch
        STFTF6 --> FeatureMatch
        STFTF7 --> FeatureMatch
        
        WaveF7 --> AdvLoss["Adversarial Loss"]
        STFTF8 --> AdvLoss
    end
```

Sources: [net.py:219-224](), [net.py:339-344]()

The discriminator system provides comprehensive analysis of audio quality across multiple scales and domains, enabling the SoundStream generator to produce high-fidelity audio reconstructions through adversarial training.

---

