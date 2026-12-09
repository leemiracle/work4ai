<!-- source: DeepWiki mcp.deepwiki.com · repo asteroid-team/asteroid · extra page Other Models · fetched 2026-12-09 -->

# Other Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/complex_nn.py](asteroid/complex_nn.py)
- [asteroid/data/utils.py](asteroid/data/utils.py)
- [asteroid/masknn/__init__.py](asteroid/masknn/__init__.py)
- [asteroid/masknn/convolutional.py](asteroid/masknn/convolutional.py)
- [asteroid/masknn/recurrent.py](asteroid/masknn/recurrent.py)
- [asteroid/models/conv_tasnet.py](asteroid/models/conv_tasnet.py)
- [asteroid/models/dprnn_tasnet.py](asteroid/models/dprnn_tasnet.py)
- [asteroid/models/dptnet.py](asteroid/models/dptnet.py)
- [asteroid/models/lstm_tasnet.py](asteroid/models/lstm_tasnet.py)
- [asteroid/models/sudormrf.py](asteroid/models/sudormrf.py)
- [asteroid/utils/generic_utils.py](asteroid/utils/generic_utils.py)

</details>



This page documents additional source separation models available in the Asteroid toolkit beyond the core ConvTasNet and DPRNNTasNet models. For detailed information about ConvTasNet, see [ConvTasNet](#2.2.1). For detailed information about DPRNNTasNet, see [DPRNNTasNet](#2.2.2).

## Model Architecture Overview

Asteroid's models follow a consistent architecture pattern based on the encoder-masker-decoder approach. While the encoder and decoder components are typically implemented as learned or fixed filterbanks, the primary differences between models are in the masker network design.

```mermaid
flowchart LR
    A["Input Mixture"] --> B["Encoder/Filterbank"]
    B --> C["Time-Frequency Representation"]
    C --> D["Masker Network"]
    D --> E["Estimated Masks"]
    C --> F["Apply Masks"]
    E --> F
    F --> G["Masked Representation"]
    G --> H["Decoder/Filterbank"]
    H --> I["Separated Sources"]
    
    subgraph "Model Variations"
        D1["TDConvNet (ConvTasNet)"]
        D2["DPRNN (DPRNNTasNet)"]
        D3["LSTMMasker (LSTMTasNet)"]
        D4["SuDORMRF"]
        D5["DPTransformer (DPTNet)"]
        D6["DCUMaskNet/DCCRMaskNet"]
    end
    
    D --"implements"---> D1
    D --"implements"---> D2
    D --"implements"---> D3
    D --"implements"---> D4
    D --"implements"---> D5
    D --"implements"---> D6
```

Sources: [asteroid/models/base_models.py](), [asteroid/masknn/__init__.py:1-12]()

## LSTMTasNet

LSTMTasNet is a source separation model that uses a bidirectional LSTM-based mask network. Unlike more complex models like ConvTasNet or DPRNNTasNet, LSTMTasNet uses a simpler masker architecture with a stack of LSTM layers.

### Architecture

The model consists of three main components:

1. **Gated Encoder**: Combines a ReLU-activated and sigmoid-activated encoder to perform a gated filtering operation on the input signal
2. **LSTM Masker**: A multi-layer bidirectional LSTM network that estimates separation masks
3. **Decoder**: Converts the masked representations back to the time domain

```mermaid
flowchart TD
    A["Input Waveform"] --> B["_GatedEncoder"]
    B --> C["ReLU Encoder"] 
    B --> D["Sigmoid Encoder"]
    C --> E["ReLU Output"]
    D --> F["Sigmoid Output"]
    E --> G["Gated Output (E * F)"]
    F --> G
    G --> H["LSTMMasker"]
    H --> I["Mask Estimation"]
    H --> J["BiLSTM Layers"]
    H --> K["Linear Output"] 
    H --> L["Activation Function"]
    G --> M["Apply Masks"]
    I --> M
    M --> N["Decoder"]
    N --> O["Separated Waveforms"]
```

Sources: [asteroid/models/lstm_tasnet.py:10-112](), [asteroid/masknn/recurrent.py:500-591]()

### Implementation

The LSTMMasker network consists of:
- Layer normalization (Global LayerNorm for bidirectional, Cumulative LayerNorm for unidirectional)
- A stack of bidirectional LSTM layers
- A final linear projection to generate source masks
- An output activation function (default: sigmoid)

```python
# Key parameters
n_src = 2       # Number of sources to separate
n_layers = 4    # Number of LSTM layers
hid_size = 512  # Hidden size in LSTM
mask_act = "sigmoid"  # Mask activation function
```

Sources: [asteroid/masknn/recurrent.py:500-591]()

## SuDORMRF Models

SuDORMRF (Sudo rm -rf) models are efficient networks for universal audio source separation. They use a U-Net inspired architecture with a series of blocks that perform successive downsampling and upsampling.

### Architecture

There are two variants of SuDORMRF in Asteroid:
1. **SuDORMRFNet**: The original architecture, using a series of UBlocks
2. **SuDORMRFImprovedNet**: An improved version with additional normalization and convolutional UConvBlocks

```mermaid
flowchart TD
    A["Input Waveform"] --> B["Encoder/Filterbank"]
    B --> C["U-Net Style Masker"]
    C --> D["SuDORMRF"] 
    C --> E["SuDORMRFImproved"]
    D --> F1["GroupNorm"]
    F1 --> F2["1D Convolution"]
    F2 --> F3["UBlocks x N"]
    F3 --> F4["2D Convolution"]
    F4 --> F5["Activation"]
    
    E --> G1["Global LayerNorm"]
    G1 --> G2["Bottleneck Conv"]
    G2 --> G3["UConvBlocks x N"]
    G3 --> G4["PReLU + Conv"]
    G4 --> G5["Reshape + Activation"]
    
    F5 --> H["Estimated Masks"]
    G5 --> H
    H --> I["Apply Masks"]
    C --> I
    I --> J["Decoder/Filterbank"]
    J --> K["Separated Waveforms"]
```

Sources: [asteroid/models/sudormrf.py:11-112](), [asteroid/masknn/convolutional.py:588-763]()

### Key Components

#### UBlock
The UBlock is a custom block with a "reduce-split-transform-merge" pattern, inspired by U-Net:
- Bottleneck projection layer
- Sequential downsampling through dilated depthwise separable convolutions
- Upsampling and merging of features

#### UConvBlock
The UConvBlock is an improved version of UBlock that:
- Uses global layer normalization
- Includes additional convolutions
- Has a simpler residual connection

```mermaid
flowchart LR
    A["Input"] --> B["proj_1x1"]
    B --> C["Split into multiple paths"]
    C --> D1["spp_dw[0]"]
    C --> D2["spp_dw[1]"]
    C --> D3["spp_dw[2]"]
    C --> D4["..."]
    
    D2 --> E2["Downsample"]
    D3 --> E3["Downsample"]
    D4 --> E4["Downsample"]
    
    E4 --> F3["Upsample"]
    E3 --> F2["Upsample"]
    F3 --> F2
    F2 --> F1["Upsample"]
    F1 --> D1
    
    D1 --> G["final_norm"]
    G --> H["conv_1x1_exp"]
    H --> I["module_act"]
    A --> I
    I --> J["Output"]
```

Sources: [asteroid/masknn/convolutional.py:764-883]()

## DPTNet

DPTNet (Dual-Path Transformer Network) replaces the RNN layers in DPRNNTasNet with transformer layers. It maintains the dual-path processing structure but uses self-attention mechanisms to better capture long-range dependencies.

### Architecture

```mermaid
flowchart TD
    A["Input Waveform"] --> B["Encoder/Filterbank"]
    B --> C["Latent Representation"]
    C --> D["Overlap-Add Chunking"]
    D --> E["DPTransformer"]
    
    subgraph "DPTransformer Block x N"
        F1["Intra-Chunk Transformer"]
        F1 --> F2["Layer Norm"]
        F2 --> F3["Linear Projection"]
        F3 --> F4["Residual Connection"]
        
        F4 --> G1["Inter-Chunk Transformer"]
        G1 --> G2["Layer Norm"]
        G2 --> G3["Linear Projection"]
        G3 --> G4["Residual Connection"]
    end
    
    E --> H["Mask Estimation"]
    C --> I["Apply Masks"]
    H --> I
    I --> J["Decoder/Filterbank"]
    J --> K["Separated Waveforms"]
```

Sources: [asteroid/models/dptnet.py:6-105]()

### Key Features

- **Transformer-based Processing**: Uses self-attention mechanisms instead of RNNs
- **Dual-Path Structure**: Maintains the intra-chunk and inter-chunk processing paths of DPRNN
- **Position-wise Feed-Forward Networks**: Standard transformer FFN layers for feature transformation
- **Layer Normalization**: Applied before attention and feed-forward layers

DPTNet generally achieves better performance than DPRNNTasNet while maintaining a similar computational structure, with the added benefit of parallel processing through the transformer architecture.

Sources: [asteroid/models/dptnet.py:6-105]()

## Complex-Valued Models

Asteroid also includes models that operate directly on complex-valued spectrograms, preserving phase information throughout the separation process.

### DCUNet (Deep Complex U-Net)

DCUMaskNet implements the Deep Complex U-Net architecture for phase-aware speech enhancement. It operates on complex spectrograms using complex-valued convolutional layers.

```mermaid
flowchart TD
    A["Complex Spectrogram Input"] --> B["DCUMaskNet"]
    
    subgraph "DCUNet Encoder Path"
        C1["DCUNetComplexEncoderBlock 1"]
        C2["DCUNetComplexEncoderBlock 2"]
        C3["DCUNetComplexEncoderBlock N"]
        
        C1 --> C2 --> C3
    end
    
    subgraph "DCUNet Decoder Path"
        D1["DCUNetComplexDecoderBlock 1"]
        D2["DCUNetComplexDecoderBlock 2"]
        D3["DCUNetComplexDecoderBlock N"]
        
        D1 --> D2 --> D3
    end
    
    B --> C1
    C3 --> D1
    
    C1 --"Skip Connection"--> D3
    C2 --"Skip Connection"--> D2
    C3 --"Skip Connection"--> D1
    
    D3 --> E["Complex Mask"]
    E --> F["Apply to Input"]
    A --> F
    F --> G["Enhanced Complex Spectrogram"]
```

Sources: [asteroid/masknn/convolutional.py:412-585](), [asteroid/complex_nn.py:13-201]()

### DCCRN (Deep Complex Convolutional Recurrent Network)

DCCRMaskNet implements the Deep Complex Convolutional Recurrent Network, which combines complex convolutional layers with complex RNN layers for phase-aware speech enhancement.

```mermaid
flowchart TD
    A["Complex Spectrogram Input"] --> B["DCCRMaskNet"]
    
    subgraph "DCCRN Architecture"
        C1["Complex Encoder Blocks"]
        C2["ComplexSingleRNN"]
        C3["Complex Decoder Blocks"]
        
        C1 --> C2 --> C3
    end
    
    B --> C1
    C3 --> D["Complex Mask"]
    D --> E["Apply to Input"]
    A --> E
    E --> F["Enhanced Complex Spectrogram"]
```

Sources: [asteroid/masknn/recurrent.py:594-698](), [asteroid/complex_nn.py:102-156]()

### Complex Neural Network Components

Asteroid provides specialized components for complex-valued processing:

- **ComplexMultiplicationWrapper**: Implements proper complex multiplication rules for neural network layers
- **ComplexConv2d/ComplexConvTranspose2d**: Complex-valued 2D convolution and transposed convolution
- **ComplexSingleRNN**: Complex-valued RNN layers (LSTM, GRU, RNN)
- **BoundComplexMask**: Implements various types of complex mask bounding

These complex-valued models maintain phase information throughout the separation process, which can lead to better performance in phase-sensitive tasks like speech enhancement.

Sources: [asteroid/complex_nn.py:59-201]()

## Model Comparison

The following table summarizes the key characteristics of the various source separation models in Asteroid:

| Model | Masker Type | Key Features | Typical Applications | Code Reference |
|-------|-------------|--------------|---------------------|----------------|
| ConvTasNet | TDConvNet | 1D convolutional blocks with dilated convolutions | Speech separation | [asteroid/models/conv_tasnet.py:8-111]() |
| DPRNNTasNet | DPRNN | Dual-path RNN with intra/inter-chunk processing | Speech separation with long context | [asteroid/models/dprnn_tasnet.py:6-111]() |
| LSTMTasNet | LSTMMasker | Simple multi-layer LSTM, gated encoder | Speech separation, dereverberation | [asteroid/models/lstm_tasnet.py:10-112]() |
| SuDORMRFNet | SuDORMRF | U-Net style with UBlocks | Universal source separation | [asteroid/models/sudormrf.py:11-83]() |
| SuDORMRFImprovedNet | SuDORMRFImproved | U-Net style with improved UConvBlocks | Universal source separation | [asteroid/models/sudormrf.py:86-158]() |
| DPTNet | DPTransformer | Transformer-based dual-path processing | Speech separation with long context | [asteroid/models/dptnet.py:6-105]() |
| DCUMaskNet | DCUMaskNet | Complex-valued U-Net | Phase-aware speech enhancement | [asteroid/masknn/convolutional.py:508-546]() |
| DCCRMaskNet | DCCRMaskNet | Complex-valued CNN-RNN | Phase-aware speech enhancement | [asteroid/masknn/recurrent.py:640-697]() |

Sources: [asteroid/masknn/__init__.py:1-12](), [asteroid/models/lstm_tasnet.py:10-112](), [asteroid/models/sudormrf.py:11-158](), [asteroid/models/dptnet.py:6-105]()

## Usage Pattern

All models in Asteroid follow a consistent usage pattern, inheriting from the `BaseEncoderMaskerDecoder` class:

```mermaid
flowchart LR
    A["BaseEncoderMaskerDecoder"] --> B["ConvTasNet"]
    A --> C["DPRNNTasNet"]
    A --> D["LSTMTasNet"]
    A --> E["SuDORMRFNet"]
    A --> F["SuDORMRFImprovedNet"]
    A --> G["DPTNet"]
    
    H["Instantiate Model"] --> I["Forward Pass"]
    I --> J["Obtain Separated Sources"]
    
    K["Common Parameters"] --> K1["n_src: Number of sources"]
    K --> K2["fb_name: Filterbank type"]
    K --> K3["n_filters: Filterbank channels"]
    K --> K4["kernel_size: Filterbank kernel"]
```

Each model can be instantiated with specific parameters, but they all share a common interface inherited from `BaseEncoderMaskerDecoder`, making them interchangeable in training and inference pipelines.

Sources: [asteroid/models/conv_tasnet.py:8-111](), [asteroid/models/dprnn_tasnet.py:6-111](), [asteroid/models/lstm_tasnet.py:10-112](), [asteroid/models/sudormrf.py:11-158](), [asteroid/models/dptnet.py:6-105]()

---

