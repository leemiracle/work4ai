<!-- source: DeepWiki mcp.deepwiki.com · repo asteroid-team/asteroid · extra page ConvTasNet · fetched 2026-12-09 -->

# ConvTasNet

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/data/utils.py](asteroid/data/utils.py)
- [asteroid/models/conv_tasnet.py](asteroid/models/conv_tasnet.py)
- [asteroid/models/dprnn_tasnet.py](asteroid/models/dprnn_tasnet.py)
- [asteroid/models/dptnet.py](asteroid/models/dptnet.py)
- [asteroid/models/lstm_tasnet.py](asteroid/models/lstm_tasnet.py)
- [asteroid/models/sudormrf.py](asteroid/models/sudormrf.py)

</details>



This document provides technical documentation for the ConvTasNet model implementation in Asteroid. ConvTasNet is a time-domain audio source separation model that follows the encoder-masker-decoder architecture pattern. For information about other separation models in Asteroid, see [Model Implementations](#2.2).

## Model Overview

ConvTasNet was introduced in the paper "Conv-TasNet: Surpassing ideal time-frequency magnitude masking for speech separation" by Yi Luo and Nima Mesgarani. It is implemented as a subclass of `BaseEncoderMaskerDecoder` in Asteroid, providing a complete end-to-end solution for audio source separation tasks.

```mermaid
graph TD
    A["Input Audio Mixture"] --> B["Encoder (1D Conv)"]
    B --> C["Encoded Representation"]
    C --> D["Masker Network (TDConvNet)"]
    D --> E["Separation Masks"]
    C --> F["Mask Application"]
    E --> F
    F --> G["Masked Representations"]
    G --> H["Decoder (1D Transposed Conv)"]
    H --> I["Separated Audio Sources"]
    
    subgraph "ConvTasNet Architecture"
        B
        C
        D
        E
        F
        G
        H
    end
```

Sources: [asteroid/models/conv_tasnet.py:8-109]()

## Implementation Details

The ConvTasNet model is defined in the `ConvTasNet` class, which extends `BaseEncoderMaskerDecoder`. Its implementation includes three primary components:

1. **Encoder**: Transforms time-domain audio signal to a latent representation
2. **Masker**: A TDConvNet that generates source separation masks
3. **Decoder**: Transforms masked representations back to time-domain audio signals

```mermaid
graph TD
    subgraph "ConvTasNet Implementation"
        A["ConvTasNet Class"] --> B["make_enc_dec()"]
        B --> C["Encoder"]
        B --> D["Decoder"]
        A --> E["TDConvNet Masker"]
        A --> F["BaseEncoderMaskerDecoder.__init__()"]
        
        C --> C1["n_filters (default: 512)"]
        C --> C2["kernel_size (default: 16)"]
        C --> C3["stride (default: 8)"]
        
        E --> E1["n_blocks (default: 8)"]
        E --> E2["n_repeats (default: 3)"]
        E --> E3["skip_connections (default: 128)"]
    end
```

Sources: [asteroid/models/conv_tasnet.py:49-109]()

## Initialization Parameters

The ConvTasNet implementation accepts numerous parameters that configure its behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| n_src | int | required | Number of sources to separate |
| out_chan | int | None | Number of bins in masks (defaults to in_chan) |
| n_blocks | int | 8 | Number of convolutional blocks in each repeat |
| n_repeats | int | 3 | Number of repeats |
| bn_chan | int | 128 | Channels after bottleneck |
| hid_chan | int | 512 | Channels in convolutional blocks |
| skip_chan | int | 128 | Channels in skip connections |
| conv_kernel_size | int | 3 | Kernel size in convolutional blocks |
| norm_type | str | "gLN" | Normalization type ("BN", "gLN", "cLN") |
| mask_act | str | "sigmoid" | Non-linear activation for mask generation |
| causal | bool | False | Whether convolutions are causal |
| fb_name | str | "free" | Filterbank type ("free", "analytic_free", "param_sinc", "stft") |
| n_filters | int | 512 | Number of filters in encoder/decoder |
| kernel_size | int | 16 | Length of the filters |
| stride | int | 8 | Stride of the convolution |
| sample_rate | float | 8000 | Sampling rate in Hz |

Sources: [asteroid/models/conv_tasnet.py:11-46](), [asteroid/models/conv_tasnet.py:49-70]()

## TDConvNet Masker Architecture

The masker network is a Time-Dilated Convolutional Network (TDConvNet) which consists of several repeats of convolutional blocks with dilated convolutions. This architecture enables a large receptive field while maintaining computational efficiency.

```mermaid
graph TD
    A["TDConvNet Input"] --> B["Bottleneck Conv1D"]
    B --> C["Layer Normalization"]
    
    C --> D["Repeats (n_repeats)"]
    D --> E["Blocks (n_blocks)"]
    
    E --> F["1D-Conv"]
    F --> G["PReLU"]
    G --> H["Layer Normalization"]
    H --> I["1D-Conv"]
    I --> J["PReLU"]
    J --> K["Layer Normalization"]
    
    H --> L["Skip Connection"]
    K --> M["Skip Connection"]
    
    M --> N["Skip Aggregation"]
    N --> O["Output Conv1D"]
    O --> P["Mask Activation (sigmoid)"]
```

Sources: [asteroid/models/conv_tasnet.py:95-108]()

## Initialization Process

The initialization process for ConvTasNet follows these steps:

1. Create encoder and decoder using `make_enc_dec()` with specified parameters
2. Determine the number of features output from the encoder
3. Ensure `in_chan` matches the encoder output features
4. For causal configuration, enforce appropriate normalization ("cgLN" or "cLN")
5. Create the TDConvNet masker with appropriate parameters
6. Initialize the parent class (`BaseEncoderMaskerDecoder`) with encoder, masker, and decoder

Sources: [asteroid/models/conv_tasnet.py:71-109]()

## VADNet Extension

ConvTasNet also has a simple extension called `VADNet` that modifies the decoder output with a sigmoid activation function. This specialization is designed for voice activity detection tasks.

Sources: [asteroid/models/conv_tasnet.py:112-114]()

## Relationship with Other Models

ConvTasNet is part of a family of source separation models in Asteroid that follow the encoder-masker-decoder architecture. Other models include:

- DPRNNTasNet: Uses a Dual-Path RNN masker instead of TDConvNet
- DPTNet: Employs a Dual-Path Transformer masker
- SuDORMRFNet: Implements another convolutional architecture with different design
- LSTMTasNet: Uses an LSTM-based masker

What distinguishes ConvTasNet is its use of temporal convolutions for mask estimation, rather than recurrent or transformer-based approaches.

Sources: [asteroid/models/conv_tasnet.py:8-109](), [asteroid/models/dprnn_tasnet.py:6-111](), [asteroid/models/dptnet.py:6-105](), [asteroid/models/sudormrf.py:11-158](), [asteroid/models/lstm_tasnet.py:10-111]()

## References

- Yi Luo, Nima Mesgarani, "Conv-TasNet: Surpassing ideal time-frequency magnitude masking for speech separation" IEEE/ACM Transactions on Audio, Speech, and Language Processing (TASLP), 2019.

---

