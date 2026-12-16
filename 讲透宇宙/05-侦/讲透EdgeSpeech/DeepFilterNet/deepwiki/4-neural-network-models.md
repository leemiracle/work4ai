<!-- source: DeepWiki mcp.deepwiki.com · repo Rikorose/DeepFilterNet · page 4 Neural Network Models · fetched 2026-11-25 -->

# Neural Network Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DeepFilterNet/df/config.py](DeepFilterNet/df/config.py)
- [DeepFilterNet/df/deepfilternet2.py](DeepFilterNet/df/deepfilternet2.py)
- [DeepFilterNet/df/deepfilternet3.py](DeepFilterNet/df/deepfilternet3.py)
- [DeepFilterNet/df/lr.py](DeepFilterNet/df/lr.py)
- [DeepFilterNet/df/modules.py](DeepFilterNet/df/modules.py)
- [DeepFilterNet/df/multiframe.py](DeepFilterNet/df/multiframe.py)

</details>



This document describes the neural network architectures used in DeepFilterNet for speech enhancement. It focuses on the model structure, components, and implementation details of different model variants. For information about the training system, see [Training System](#5).

## Overview

DeepFilterNet employs specialized neural network architectures to perform speech enhancement in the time-frequency domain. The models use a dual-path approach that combines:

1. ERB (Equivalent Rectangular Bandwidth) mask estimation for spectral suppression
2. Deep filtering coefficients for spectral enhancement

This combination allows for effective noise reduction while preserving speech quality.

## Model Variants

DeepFilterNet has evolved through multiple versions with architectural improvements:

```mermaid
graph LR
    DFN["DeepFilterNet\n(Original)"]
    DFN2["DeepFilterNet2\nDual Path with Complex DF"]
    DFN3["DeepFilterNet3\nStreaming Optimizations"]
    
    DFN --> DFN2
    DFN2 --> DFN3
```

| Feature | DeepFilterNet2 | DeepFilterNet3 |
|---------|---------------|---------------|
| File    | deepfilternet2.py | deepfilternet3.py |
| GRU Type | GroupedGRU/SqueezedGRU | SqueezedGRU_S |
| DF Method | Multiple options | Multiframe only |
| Post-Filter | Optional | Enhanced implementation |
| Streaming | Limited support | Optimized |

Sources: [DeepFilterNet/df/deepfilternet2.py](), [DeepFilterNet/df/deepfilternet3.py]()

## Core Architecture

The high-level architecture follows an encoder-dual decoder pattern:

```mermaid
graph TD
    subgraph "Input Features"
        Spec["Spectrogram\n[B, 1, T, F, 2]"]
        FeatsERB["ERB Features\n[B, 1, T, Fe]"]
        FeatsSpec["Spectral Features\n[B, 2, T, Fc]"]
    end
    
    subgraph "DfNet"
        Encoder["Encoder"]
        ERBdec["ERB Decoder"]
        DFdec["DF Decoder"]
        Mask["Mask\nApplication"]
        DFop["Deep Filtering\nOperation"]
    end
    
    subgraph "Output"
        EnhSpec["Enhanced Spectrogram"]
        LSNR["Local SNR Estimate"]
    end
    
    Spec --> DFop
    FeatsERB --> Encoder
    FeatsSpec --> Encoder
    
    Encoder --> ERBdec
    Encoder --> DFdec
    Encoder --> LSNR
    
    ERBdec --> Mask
    Spec --> Mask
    Mask --> DFop
    
    DFdec --> DFop
    DFop --> EnhSpec
```

Sources: [DeepFilterNet/df/deepfilternet2.py:419-506](), [DeepFilterNet/df/deepfilternet3.py:334-456]()

### Model Initialization

The model is initialized through a factory function that handles configuration and component setup:

```mermaid
graph TD
    Config["ModelParams\nConfiguration"]
    DfState["DF State\nAudio Processing"]
    ERB["ERB Filter Bank"]
    ERBinv["ERB Inverse Filter Bank"]
    
    Config --> InitModel["init_model()"]
    DfState --> InitModel
    ERB --> InitModel
    ERBinv --> InitModel
    
    InitModel --> Model["DfNet\nModel Instance"]
```

Sources: [DeepFilterNet/df/deepfilternet2.py:78-85](), [DeepFilterNet/df/deepfilternet3.py:80-87]()

## Detailed Components

### Encoder

The encoder processes both ERB and spectral features through convolutional pathways:

```mermaid
graph TD
    subgraph "ERB Path"
        ErIn["ERB Features\n[B, 1, T, Fe]"] --> ErC0["erb_conv0"]
        ErC0 --> ErC1["erb_conv1\n(stride=2)"]
        ErC1 --> ErC2["erb_conv2\n(stride=2)"]
        ErC2 --> ErC3["erb_conv3"]
        ErC3 --> ErEmb["ERB Embeddings"]
    end
    
    subgraph "Spectral Path"
        SpIn["Spectral Features\n[B, 2, T, Fc]"] --> SpC0["df_conv0"]
        SpC0 --> SpC1["df_conv1\n(stride=2)"]
        SpC1 --> SpFC["df_fc_emb"]
        SpFC --> SpEmb["Spec Embeddings"]
    end
    
    ErEmb --> Comb["combine\n(Add/Concat)"]
    SpEmb --> Comb
    
    Comb --> GRU["emb_gru"]
    GRU --> Emb["Final Embeddings"]
    
    Emb --> LocSNR["lsnr_fc\nLocal SNR Estimate"]
    
    ErC0 --> OutE0["e0 (to decoder)"]
    ErC1 --> OutE1["e1 (to decoder)"]
    ErC2 --> OutE2["e2 (to decoder)"]
    ErC3 --> OutE3["e3 (to decoder)"]
    SpC0 --> OutC0["c0 (to decoder)"]
```

The encoder features include:
- Convolutional layers with progressive downsampling (stride=2)
- Feature fusion through addition or concatenation
- GRU-based temporal processing
- Local SNR estimation
- Skip connections to decoders

Sources: [DeepFilterNet/df/deepfilternet2.py:98-184](), [DeepFilterNet/df/deepfilternet3.py:100-185]()

### ERB Decoder

The ERB decoder estimates a mask in the ERB domain:

```mermaid
graph TD
    Emb["Embeddings\n[B, T, H]"] --> EmGRU["emb_gru"]
    EmGRU --> Reshape["Reshape"]
    
    E3["e3 from Encoder"] --> C3p["conv3p\n(1x1 Conv)"]
    Reshape --> Add3["+ C3p"]
    C3p --> Add3
    
    Add3 --> Convt3["convt3"]
    
    E2["e2 from Encoder"] --> C2p["conv2p\n(1x1 Conv)"]
    Convt3 --> Add2["+ C2p"]
    C2p --> Add2
    
    Add2 --> Convt2["convt2\n(Transposed Conv)"]
    
    E1["e1 from Encoder"] --> C1p["conv1p\n(1x1 Conv)"]
    Convt2 --> Add1["+ C1p"]
    C1p --> Add1
    
    Add1 --> Convt1["convt1\n(Transposed Conv)"]
    
    E0["e0 from Encoder"] --> C0p["conv0p\n(1x1 Conv)"]
    Convt1 --> Add0["+ C0p"]
    C0p --> Add0
    
    Add0 --> OutConv["conv0_out\n(Sigmoid)"]
    OutConv --> Mask["ERB Mask\n[B, 1, T, Fe]"]
```

Key features:
- GRU processing of embeddings
- Skip connections from encoder
- Transposed convolutions for frequency upsampling
- Final sigmoid activation for mask values between 0 and 1

Sources: [DeepFilterNet/df/deepfilternet2.py:188-258](), [DeepFilterNet/df/deepfilternet3.py:188-254]()

### DF Decoder

The DF decoder produces deep filtering coefficients:

```mermaid
graph TD
    Emb["Embeddings\n[B, T, H]"] --> DFGRU["df_gru"]
    DFGRU --> H["Hidden\nState"]
    
    H --> Skip{"df_skip?"}
    Emb --> Skip
    Skip --> Comb["Combined"]
    
    C0["c0 from Encoder"] --> DFConvp["df_convp"]
    DFConvp --> C0Flat["Reshape"]
    
    Comb --> DFOut["df_out\n(Tanh)"]
    DFOut --> CoefFlat["Coefficients"]
    
    C0Flat --> Add["+ CoefFlat"]
    Add --> Coefs["DF Coefficients\n[B, T, F, O*2]"]
    
    H --> AlphaFC["df_fc_a\n(Sigmoid)"]
    AlphaFC --> Alpha["Alpha\n[B, T, 1]"]
```

Key features:
- GRU-based temporal processing
- Optional skip connection architectures
- Pathway from encoder features
- Output coefficients with tanh activation
- Alpha parameter for weighted filtering application

Sources: [DeepFilterNet/df/deepfilternet2.py:299-371](), [DeepFilterNet/df/deepfilternet3.py:278-331]()

### Mask Application

The mask module applies the estimated ERB mask to the spectrogram:

```mermaid
graph TD
    Spec["Spectrogram\n[B, 1, T, F, 2]"] --> MaskApp["Multiply"]
    Mask["ERB Mask\n[B, 1, T, Fe]"] --> ERBInv["erb_inv_fb\nTransform"]
    ERBInv --> FullMask["Full Mask\n[B, 1, T, F]"]
    FullMask --> PF{"post_filter?"}
    
    PF -- "Yes" --> PostFilter["Perceptual\nEnhancement"]
    PostFilter --> EnhMask["Enhanced Mask"]
    EnhMask --> MaskApp
    
    PF -- "No" --> MaskApp
    
    MaskApp --> OutSpec["Masked Spec\n[B, 1, T, F, 2]"]
```

Mask application includes:
- Transformation from ERB to STFT domain
- Optional post-filtering for perceptual enhancement
- Complex multiplication with spectrogram

Sources: [DeepFilterNet/df/modules.py:226-269](), [DeepFilterNet/df/deepfilternet3.py:448-455]()

### Deep Filtering Operation

The deep filtering operation applies the complex filtering coefficients to the spectrogram:

```mermaid
graph TD
    Spec["Spectrogram\n[B, 1, T, F, 2]"] --> Pad["Causal Padding"]
    Pad --> Unfold["Frame Unfolding"]
    
    Coefs["Coefficients\n[B, T, O, F, 2]"] --> UnfoldC["Frame Processing"]
    
    Unfold --> MF["MultiFrameModule\n(DF Operation)"]
    UnfoldC --> MF
    
    MF --> EnhSpec["Enhanced\nSpectrogram"]
    
    Alpha["Alpha\n[B, T, 1]"] --> MF
```

The model supports multiple deep filtering implementations:
- `DfOp` in `modules.py` with various computation methods
- `DF` in `multiframe.py` for multi-frame processing
- Multiple forward methods optimized for different scenarios

Sources: [DeepFilterNet/df/modules.py:307-467](), [DeepFilterNet/df/multiframe.py:160-207]()

## Forward Pass Flow

The forward pass integrates all components:

```mermaid
sequenceDiagram
    participant Input
    participant Encoder
    participant ERBDecoder
    participant DFDecoder
    participant Mask
    participant DFOp
    participant Output
    
    Input->>Encoder: spec, feat_erb, feat_spec
    Encoder->>ERBDecoder: e0, e1, e2, e3, emb
    Encoder->>DFDecoder: emb, c0
    
    ERBDecoder->>Mask: ERB mask
    Input->>Mask: spectrogram
    Mask->>DFOp: masked spectrogram
    
    DFDecoder->>DFOp: df_coefs, alpha
    DFOp->>Output: enhanced spectrogram
    Encoder->>Output: lsnr (local SNR)
```

Sources: [DeepFilterNet/df/deepfilternet2.py:481-505](), [DeepFilterNet/df/deepfilternet3.py:389-456]()

## Component Implementation Details

### GRU Variants

DeepFilterNet implements several optimized GRU variants:

| GRU Type | Description | File Path |
|----------|-------------|-----------|
| GroupedGRU | Groups inputs and processes them in parallel | [df/modules.py:577-660]() |
| SqueezedGRU | Linear compression before standard GRU | [df/modules.py:663-699]() |
| SqueezedGRU_S | Streaming variant with different skip connection | [df/modules.py:702-738]() |

These variants improve efficiency with techniques like:
- Grouping for reduced parameter count
- Linear compression of dimensions
- Skip connection optimizations

Sources: [DeepFilterNet/df/modules.py:503-738]()

### Convolution Modules

The model uses specialized convolutional modules:

```mermaid
graph LR
    subgraph "Conv2dNormAct"
        CNAIn["Input"] --> Pad["Causal\nPadding"]
        Pad --> Conv["Conv2d\n(Optional Separable)"]
        Conv --> Norm["BatchNorm2d"]
        Norm --> Act["Activation"]
        Act --> CNAOut["Output"]
    end
```

Features of convolution modules:
- Causal padding for streaming/real-time processing
- Separable convolutions for parameter efficiency
- Integrated normalization and activation

Sources: [DeepFilterNet/df/modules.py:18-126]()

### MultiFrame Processing

For advanced spectral enhancement, DeepFilterNet3 uses multiframe processing:

```mermaid
graph TD
    subgraph "MultiFrameModule"
        MFIn["Input\nSpectrogram"] --> Unfold["Unfold\nFrames"]
        Unfold --> Filter["Apply\nCoefficients"]
        Filter --> MFOut["Enhanced\nOutput"]
    end
    
    subgraph "Implementations"
        Base["MultiFrameModule\n(Base Class)"] --> DF["DF\n(Deep Filtering)"]
        Base --> DFreal["DFreal\n(Real Operations)"]
        Base --> CRM["CRM\n(Complex Ratio Mask)"]
        Base --> MfWf["MfWf\n(Wiener Filter)"]
        Base --> MfMvdr["MfMvdr\n(MVDR Beamformer)"]
    end
```

The multiframe modules process multiple time frames simultaneously, enabling:
- Context-aware filtering
- Efficient implementation of various speech enhancement algorithms
- Flexibility for different enhancement strategies

Sources: [DeepFilterNet/df/multiframe.py:40-207]()

## Configuration System

Models use a hierarchical parameter system:

```mermaid
graph TD
    subgraph "Configuration Classes"
        DP["DfParams\nAudio Parameters"] --> MP["ModelParams\nModel Parameters"]
    end
    
    subgraph "Parameter Categories"
        MP --> AP["Audio\nsr, fft_size, hop_size"]
        MP --> CP["Conv\nconv_ch, kernels, etc."]
        MP --> EP["Embedding\nemb_hidden_dim, layers"]
        MP --> DFP["DF\ndf_order, df_lookahead"]
    end
    
    subgraph "Sources"
        ENV["Environment\nVariables"] --> Config["Config\nSystem"]
        INI["INI Files"] --> Config
        Defaults["Default\nValues"] --> Config
    end
    
    Config --> MP
```

The configuration system provides:
- Flexible parameter specification via environment or config files
- Default values for all parameters
- Hierarchical organization of parameters
- Automatic type conversion

Sources: [DeepFilterNet/df/config.py:12-39](), [DeepFilterNet/df/deepfilternet2.py:26-77](), [DeepFilterNet/df/deepfilternet3.py:25-77]()

## Neural Network Design Considerations

The DeepFilterNet models incorporate several important design considerations:

1. **Dual Enhancement Strategy**: Combining spectral masking with deep filtering for comprehensive enhancement

2. **Causal Processing**: All convolution and sequence processing operations are causal to support real-time applications

3. **ERB Domain Processing**: Using psychoacoustically-motivated ERB bands for perceptually relevant enhancement

4. **Parameter Efficiency**: Using techniques like grouped operations and separable convolutions

5. **Streaming Support**: Optimized for frame-by-frame processing with minimal lookahead

These design choices enable DeepFilterNet to achieve high-quality speech enhancement with reasonable computational requirements, making it suitable for both offline and real-time applications.

---

