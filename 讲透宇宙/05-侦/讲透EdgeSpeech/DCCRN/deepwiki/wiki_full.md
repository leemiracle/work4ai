# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train.py](train.py)

</details>



The DCCRN (Deep Complex Convolutional Recurrent Network) is a phase-aware speech enhancement system implementing the architecture described in the paper "DCCRN-Deep Complex Convolution Recurrent Network for Phase-Aware Speech Enhancement". This system aims to reduce background noise from speech signals while preserving speech quality through a novel complex-valued neural network approach.

## Purpose and Scope

This documentation covers the implementation of the DCCRN speech enhancement system, including its architecture, components, training pipeline, and usage. The system processes noisy audio through a complex-valued neural network to produce enhanced speech with reduced noise. For detailed information about the model architecture, see [DCCRN Model](#2.1), and for training procedures, see [Training Pipeline](#3).

## System Architecture

The DCCRN speech enhancement system consists of three primary subsystems:

1. The model architecture (complex-valued neural network)
2. The training pipeline
3. Data management and processing utilities

Below is a high-level view of the system components and their relationships:

```mermaid
graph TD
    subgraph "System Architecture"
        input["Input: Noisy Speech"] --> DCCRN
        DCCRN --> output["Output: Enhanced Speech"]
        
        subgraph "DCCRN Model"
            STFT["STFT Module"] --> complexNN["Complex Neural Network"]
            complexNN --> mask["Mask Generation"]
            mask --> applyMask["Apply Mask"]
            STFT -.-> applyMask
            applyMask --> ISTFT["ISTFT Module"]
        end
        
        subgraph "Training Components"
            trainData["Training Dataset"] --> dataLoader["WavDataset/DataLoader"]
            dataLoader --> DCCRN
            DCCRN --> loss["Si-SNR Loss"]
            cleanRef["Clean Speech Reference"] --> loss
            loss --> backprop["Backpropagation"]
            backprop --> DCCRN
        end
    end
```

Sources: [train.py:4-47](), [README.md:1-23]()

## Key Components

### DCCRN Model

The DCCRN model processes audio using complex-valued neural network components to handle both magnitude and phase information of speech signals. The core model structure is defined in `module.py`.

```mermaid
graph TD
    subgraph "DCCRN Model Structure"
        input["Noisy Audio Input"] --> stft["STFT"]
        stft --> encoder["Complex Encoder\n(6 Conv Blocks)"]
        encoder --> lstm["Complex LSTM\nLayers"]
        lstm --> decoder["Complex Decoder\n(6 ConvTranspose Blocks)"]
        encoder -.->|"Skip Connections"| decoder
        decoder --> mask["Mask Generator"]
        mask --> applyMask["Apply Mask to Spectrogram"]
        stft -.-> applyMask
        applyMask --> istft["ISTFT"]
        istft --> output["Enhanced Audio"]
    end
```

Sources: [module.py](), [train.py:39-41]()

### Complex-Valued Neural Network Components

The DCCRN leverages complex-valued neural network layers to process both the real and imaginary parts of the spectrograms. These specialized components are a key innovation in the system.

Key complex components include:
- ComplexConv2d
- ComplexConvTranspose2d
- ComplexLSTM
- ComplexBatchNormal
- ComplexDense

Sources: [module.py]()

### Training Pipeline

The training pipeline orchestrates data loading, model training, and evaluation. It's primarily controlled by `train.py` and `train_utils.py`.

```mermaid
flowchart LR
    subgraph "Training Pipeline"
        direction TB
        config["Configuration\n(train.py)"] --> dataLoad["Data Loading\n(wav_loader.py)"]
        dataLoad --> model["DCCRN Model Init\n(module.py)"]
        model --> train["Training Loop\n(train_utils.py)"]
        train --> loss["Si-SNR Loss\n(si_snr.py)"]
        loss --> update["Model Update"]
        update --> evaluate["Evaluation\n(test_epoch)"]
        evaluate --> save["Save Checkpoint"]
        save --> |"Next Epoch"| train
    end
```

Sources: [train.py:4-47](), [train_utils.py]()

## Data Flow

The following diagram illustrates how audio data flows through the system during processing:

```mermaid
flowchart LR
    subgraph "Data Processing Flow"
        direction LR
        input["Noisy Audio\n(16kHz)"] --> frames["Frame Segmentation\n(37.5ms frames)"]
        frames --> stft["STFT\n(512-point FFT)"]
        stft --> complex["Complex Spectrogram"]
        complex --> dccrn["DCCRN Processing"]
        dccrn --> mask["Estimated Mask"]
        mask --> apply["Apply Mask"]
        complex -.-> apply
        apply --> istft["ISTFT"]
        istft --> output["Enhanced Audio"]
    end
```

Sources: [train.py:20-35](), [README.md:17-23]()

## Technical Specifications

The DCCRN implementation uses the following key parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Frame Duration | 37.5ms | Duration of each audio frame |
| Hop Length | 6.25ms | Frame shift interval (100ms) |
| FFT Size | 512 | Size of the FFT for STFT |
| Window Length | 25ms | Analysis window duration |
| Sample Rate | 16kHz | Audio sampling frequency |
| Optimizer | Adam | Optimization algorithm |
| Learning Rate | 0.001 | Initial learning rate |

Sources: [train.py:20-43](), [README.md:17-23]()

## Dataset Structure

The system is designed to work with the DNS-Challenge dataset, which should be organized as follows:

```
dns_datas/
    -clean/    # Clean speech recordings
    -noise/    # Noise samples
    -noisy/    # Noisy speech recordings
```

Source: [README.md:10-16](), [train.py:16]()

## Implementation Requirements

The system requires the following dependencies:
- Python 3
- numpy 1.19.0
- librosa 0.8.0
- PyTorch 1.6.0
- torchaudio-contrib 0.1

Source: [README.md:4-9]()

For detailed information about specific components, refer to the relevant sections in this documentation:
- [System Architecture](#2) - High-level system design
- [DCCRN Model](#2.1) - Detailed model architecture
- [Complex-Valued Neural Network Layers](#2.2) - Implementation of complex-valued components
- [Training Pipeline](#3) - The training process and utilities
- [Usage Guide](#4) - How to use the system

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [complex_progress.py](complex_progress.py)
- [module.py](module.py)

</details>



This page provides a comprehensive overview of the DCCRN (Deep Complex Convolution Recurrent Network) speech enhancement system architecture. It covers the high-level system components, data flow, and detailed model structure. For information about the specific implementation of complex-valued neural network layers, see [Complex-Valued Neural Network Layers](#2.2). For details on the training process, see [Training Pipeline](#3).

## Overview of System Components

The DCCRN speech enhancement system consists of several interconnected components that work together to transform noisy speech into enhanced speech.

```mermaid
graph TD
    subgraph "DCCRN System"
        input["Input Noisy Speech"]
        stft["STFT Module"]
        dccrn_model["DCCRN Model"]
        mask["Mask Estimation"]
        apply["Mask Application"]
        istft["ISTFT Module"]
        output["Enhanced Speech"]

        input --> stft
        stft --> dccrn_model
        dccrn_model --> mask
        mask --> apply
        stft -.-> apply
        apply --> istft
        istft --> output
    end
```

Sources: [module.py:145-157]()

## Data Flow Architecture

The system processes audio data through several transformations, from time domain to frequency domain and back.

```mermaid
flowchart LR
    subgraph "Time-Frequency Transformation"
        noisy["Noisy Audio Signal"]
        stft["STFT"]
        complex_spec["Complex Spectrogram"]
        
        noisy --> stft
        stft --> complex_spec
    end
    
    subgraph "DCCRN Processing"
        complex_spec --> model["DCCRN Model"]
        model --> est_mask["Estimated Mask"]
        complex_spec -.-> mult["Multiplication"]
        est_mask --> mult
        mult --> enhanced_spec["Enhanced Spectrogram"]
    end
    
    subgraph "Frequency-Time Transformation"
        enhanced_spec --> istft["ISTFT"]
        istft --> clean["Enhanced Audio Signal"]
    end
```

Sources: [module.py:145-157](), [module.py:152-157]()

## DCCRN Model Architecture

The DCCRN model is the core component of the system, implementing a complex-valued encoder-decoder architecture with LSTM layers.

```mermaid
classDiagram
    class DCCRN_ {
        +STFT stft
        +DCCRN dccrn
        +ISTFT istft
        +forward(signal, train)
    }
    
    class DCCRN {
        +encoders[]
        +lstms[]
        +decoders[]
        +ComplexDense dense
        +ComplexConv2d linear
        +forward(x, train)
    }
    
    class Encoder {
        +ComplexConv2d conv
        +ComplexBatchNormal bn
        +PReLU prelu
        +forward(x, train)
    }
    
    class Decoder {
        +ComplexConvTranspose2d transconv
        +ComplexBatchNormal bn
        +PReLU prelu
        +forward(x, train)
    }
    
    class STFT {
        +n_fft
        +hop_length
        +forward(signal)
    }
    
    class ISTFT {
        +n_fft
        +hop_length
        +win_length
        +forward(x)
    }
    
    DCCRN_ *-- STFT
    DCCRN_ *-- DCCRN
    DCCRN_ *-- ISTFT
    DCCRN *-- Encoder
    DCCRN *-- ComplexLSTM
    DCCRN *-- ComplexDense
    DCCRN *-- Decoder
```

Sources: [module.py:11-157](), [complex_progress.py]()

### Detailed Model Structure

The DCCRN model follows an encoder-decoder architecture with skip connections and LSTM layers, processing complex-valued spectrograms.

```mermaid
flowchart TD
    subgraph "DCCRN Model Structure"
        input["Input Complex Spectrogram"]
        
        subgraph "Encoder Path"
            enc1["Encoder 1"]
            enc2["Encoder 2"]
            enc3["Encoder 3"]
            enc4["Encoder 4"]
            enc5["Encoder 5"]
            enc6["Encoder 6"]
            
            input --> enc1
            enc1 --> enc2
            enc2 --> enc3
            enc3 --> enc4
            enc4 --> enc5
            enc5 --> enc6
        end
        
        lstm_reshape["Reshape for LSTM"]
        lstm["Complex LSTM Layers"]
        dense["Complex Dense Layer"]
        dec_reshape["Reshape for Decoder"]
        
        enc6 --> lstm_reshape
        lstm_reshape --> lstm
        lstm --> dense
        dense --> dec_reshape
        
        subgraph "Decoder Path"
            dec1["Decoder 1"]
            dec2["Decoder 2"]
            dec3["Decoder 3"]
            dec4["Decoder 4"]
            dec5["Decoder 5"]
            dec6["Decoder 6"]
            
            dec_reshape --> dec1
            dec1 --> dec2
            dec2 --> dec3
            dec3 --> dec4
            dec4 --> dec5
            dec5 --> dec6
        end
        
        mask_gen["Mask Generator (tanh)"]
        output["Output Mask"]
        
        dec6 --> mask_gen
        mask_gen --> output
        
        %% Skip connections
        enc1 -.-> dec6
        enc2 -.-> dec5
        enc3 -.-> dec4
        enc4 -.-> dec3
        enc5 -.-> dec2
        enc6 -.-> dec1
    end
```

Sources: [module.py:72-142](), [module.py:123-142]()

## Implementation Structure

The system is implemented across several key files, with each file containing specific components of the architecture.

```mermaid
graph TD
    subgraph "Core Components"
        module["module.py"]
        complex_progress["complex_progress.py"]
    end
    
    subgraph "Module Components"
        stft["STFT Class"]
        istft["ISTFT Class"]
        encoder["Encoder Class"]
        decoder["Decoder Class"]
        dccrn["DCCRN Class"]
        dccrn_["DCCRN_ Class"]
    end
    
    subgraph "Complex Neural Network Components"
        complex_conv["ComplexConv2d"]
        complex_bn["ComplexBatchNormal"]
        complex_lstm["ComplexLSTM"]
        complex_dense["ComplexDense"]
        complex_tconv["ComplexConvTranspose2d"]
    end
    
    module --> stft
    module --> istft
    module --> encoder
    module --> decoder
    module --> dccrn
    module --> dccrn_
    
    complex_progress --> complex_conv
    complex_progress --> complex_bn
    complex_progress --> complex_lstm
    complex_progress --> complex_dense
    complex_progress --> complex_tconv
    
    encoder --> complex_conv
    encoder --> complex_bn
    
    decoder --> complex_tconv
    decoder --> complex_bn
    
    dccrn --> encoder
    dccrn --> complex_lstm
    dccrn --> complex_dense
    dccrn --> decoder
    dccrn --> complex_conv
    
    dccrn_ --> stft
    dccrn_ --> dccrn
    dccrn_ --> istft
```

Sources: [module.py](), [complex_progress.py]()

## DCCRN Class Structure

The `DCCRN` class is the main model class, which contains multiple encoders, LSTM layers, and decoders.

```mermaid
classDiagram
    class DCCRN {
        -batch_size
        -device
        -encoders[]
        -lstms[]
        -dense
        -decoders[]
        -linear
        +__init__(net_params, device, batch_size)
        +forward(x, train)
    }
    
    class Encoder {
        -conv
        -bn
        -prelu
        +__init__(in_channel, out_channel, kernel_size, stride, chw, padding)
        +forward(x, train)
    }
    
    class Decoder {
        -transconv
        -bn
        -prelu
        +__init__(in_channel, out_channel, kernel_size, stride, chw, padding)
        +forward(x, train)
    }
    
    class ComplexLSTM {
        -num_layer
        -hidden_size
        -device
        -lstm_re
        -lstm_im
        +__init__(input_size, hidden_size, device, num_layers, bias, dropout, bidirectional)
        +forward(x)
    }
    
    class ComplexDense {
        -linear_read
        -linear_imag
        +__init__(in_channel, out_channel)
        +forward(x)
    }
    
    DCCRN o-- Encoder : contains
    DCCRN o-- ComplexLSTM : contains
    DCCRN o-- ComplexDense : contains
    DCCRN o-- Decoder : contains
```

Sources: [module.py:72-142](), [complex_progress.py:24-67]()

## End-to-End Processing Flow

The complete flow of data through the DCCRN speech enhancement system, from input to output.

```mermaid
sequenceDiagram
    participant Input as "Noisy Speech Input"
    participant STFT as "STFT Module"
    participant DCCRN as "DCCRN Model"
    participant Mask as "Mask Generator"
    participant Apply as "Apply Mask"
    participant ISTFT as "ISTFT Module"
    participant Output as "Enhanced Speech Output"
    
    Input->>STFT: Raw audio waveform
    STFT->>DCCRN: Complex spectrogram
    
    Note over DCCRN: Complex Encoders
    Note over DCCRN: LSTMs
    Note over DCCRN: Complex Decoders
    
    DCCRN->>Mask: Feature maps
    Mask->>Apply: Estimated mask
    STFT-->>Apply: Original complex spectrogram
    Apply->>ISTFT: Enhanced complex spectrogram
    ISTFT->>Output: Enhanced audio waveform
```

Sources: [module.py:145-157]()

## Complex-Valued Signal Processing

The system processes complex-valued spectrograms through specialized neural network components.

```mermaid
graph TD
    subgraph "Signal Processing Pipeline"
        input["Noisy Audio Signal"]
        stft["STFT (Torchaudio-contrib)"]
        spec["Complex Spectrogram [Mag, Phase]"]
        dccrn["DCCRN Processing"]
        mask["Estimated Mask"]
        apply["Apply Mask to Spectrogram"]
        istft["ISTFT"]
        output["Enhanced Audio Signal"]
        
        input --> stft
        stft --> spec
        spec --> dccrn
        dccrn --> mask
        mask --> apply
        spec -.-> apply
        apply --> istft
        istft --> output
    end
```

Sources: [module.py:11-36](), [module.py:145-157]()

## Component Specifications

### STFT Module
The STFT (Short-Time Fourier Transform) module converts time-domain audio signals to complex spectrograms.

| Parameter | Description |
|-----------|-------------|
| n_fft | FFT size (number of frequency bins) |
| hop_length | Hop size between frames |
| win_length | Window length for analysis |

Sources: [module.py:11-23]()

### ISTFT Module
The ISTFT (Inverse Short-Time Fourier Transform) module converts complex spectrograms back to time-domain audio signals.

| Parameter | Description |
|-----------|-------------|
| n_fft | FFT size (number of frequency bins) |
| hop_length | Hop size between frames |
| win_length | Window length for synthesis |

Sources: [module.py:26-35]()

### Encoder Module
Each encoder block in the DCCRN model processes the complex-valued spectrograms.

| Component | Description |
|-----------|-------------|
| ComplexConv2d | Complex-valued convolution |
| ComplexBatchNormal | Complex-valued batch normalization |
| PReLU | Parametric ReLU activation |

Sources: [module.py:38-54]()

### Decoder Module
Each decoder block in the DCCRN model upsamples features and combines them with skip connections.

| Component | Description |
|-----------|-------------|
| ComplexConvTranspose2d | Complex-valued transposed convolution |
| ComplexBatchNormal | Complex-valued batch normalization |
| PReLU | Parametric ReLU activation |

Sources: [module.py:57-69]()

## Network Configuration

The DCCRN model is configured with specific parameters for the encoders, decoders, and LSTM layers.

| Component | Configuration Parameters |
|-----------|--------------------------|
| Encoders | Channels, kernel sizes, strides, paddings |
| LSTMs | Input dimensions, hidden dimensions, number of layers |
| Decoders | Channels, kernel sizes, strides, paddings |
| Dense Layer | Input and output dimensions |

Sources: [module.py:72-121]()

## Summary

The DCCRN speech enhancement system implements a complex-valued convolutional recurrent network for speech enhancement. The system processes noisy speech through a series of transformations and neural network layers to produce enhanced speech. The key innovation is the use of complex-valued neural network components, which enable the system to process both magnitude and phase information of the audio signal, leading to better speech enhancement performance.

---

# Page: DCCRN Model

# DCCRN Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [module.py](module.py)
- [net_config.py](net_config.py)

</details>



## Purpose and Scope

This document provides a comprehensive explanation of the Deep Complex Convolutional Recurrent Network (DCCRN) model architecture used for speech enhancement. The DCCRN model processes noisy audio inputs and generates enhanced audio outputs with reduced noise. This page focuses on the model's structure, components, and data flow, while the implementation details of complex-valued neural network layers are covered in [Complex-Valued Neural Network Layers](#2.2).

## Model Overview

The DCCRN is a complex-valued neural network designed for monaural speech enhancement. It combines convolutional neural networks (CNN) and recurrent neural networks (RNN) to effectively process both the magnitude and phase information of audio signals.

```mermaid
graph TD
    subgraph "DCCRN_ Wrapper"
        input["Input Audio"] --> stft["STFT Module"]
        stft --> dccrn["DCCRN Core Model"]
        dccrn --> mask["Mask Prediction"]
        mask --> apply["Mask Application"]
        stft -.-> apply
        apply --> istft["ISTFT Module"]
        istft --> output["Enhanced Audio"]
    end
```

Sources: [module.py:145-157]()

The DCCRN model processes audio in the complex time-frequency domain. It transforms the input audio signal using Short-Time Fourier Transform (STFT), applies neural network processing to predict a mask, applies this mask to the original spectrogram, and then converts back to the time domain using Inverse STFT (ISTFT).

## Core Architecture

The DCCRN core architecture follows a U-Net-like structure with complex-valued operations:

```mermaid
graph TD
    subgraph "DCCRN Core Model"
        input["Complex STFT Input"] --> enc1["Encoder Block 1"]
        enc1 --> enc2["Encoder Block 2"]
        enc2 --> enc3["Encoder Block 3"]
        enc3 --> enc4["Encoder Block 4"]
        enc4 --> enc5["Encoder Block 5"]
        enc5 --> enc6["Encoder Block 6"]
        
        enc6 --> reshape["Reshape for LSTM"]
        reshape --> lstm["Complex LSTM Layers"]
        lstm --> dense["Complex Dense Layer"]
        dense --> reshape2["Reshape for Decoder"]
        
        reshape2 --> dec1["Decoder Block 1"]
        enc6 -.->|"Skip Connection"| dec1
        dec1 --> dec2["Decoder Block 2"]
        enc5 -.->|"Skip Connection"| dec2
        dec2 --> dec3["Decoder Block 3"]
        enc4 -.->|"Skip Connection"| dec3
        dec3 --> dec4["Decoder Block 4"]
        enc3 -.->|"Skip Connection"| dec4
        dec4 --> dec5["Decoder Block 5"]
        enc2 -.->|"Skip Connection"| dec5
        dec5 --> dec6["Decoder Block 6"]
        enc1 -.->|"Skip Connection"| dec6
        dec6 --> mask["Mask Generation"]
    end
```

Sources: [module.py:72-142]()

The architecture consists of:
- Encoder network with six convolutional blocks
- LSTM network for temporal modeling
- Decoder network with six transposed convolutional blocks
- Skip connections between corresponding encoder and decoder layers
- Final mask generation layer

## Model Components

### 1. Encoder Blocks

Each encoder block consists of:
- Complex convolutional layer
- Complex batch normalization
- PReLU activation function

```mermaid
graph LR
    in["Input"] --> conv["ComplexConv2d"]
    conv --> bn["ComplexBatchNormal"]
    bn --> prelu["PReLU"]
    prelu --> out["Output"]
```

Sources: [module.py:38-54]()

The encoder progressively reduces the frequency dimension while increasing the number of channels. The network starts with an encoder_dim_start of 32 channels and doubles the number of channels in each subsequent block (except for the last two blocks).

### 2. LSTM Layers

After the encoder, the feature maps are reshaped and processed through Complex LSTM layers:

```mermaid
graph LR
    in["Encoder Output\n(B, C, F, T, D)"] --> reshape["Reshape\n(B, F*C, T, D)"]
    reshape --> permute["Permute\n(T, B, F*C, D)"]
    permute --> lstm["Complex LSTM\n(2 layers)"]
    lstm --> permute2["Permute Back\n(B, T, F*C, D)"]
    permute2 --> dense["Complex Dense Layer"]
    dense --> reshape2["Reshape\n(B, T, C, F, D)"]
    reshape2 --> permute3["Permute\n(B, C, F, T, D)"]
    permute3 --> out["To Decoder"]
```

Sources: [module.py:128-137]()

The LSTM component processes the time sequence and models the temporal dependencies in the speech signal.

### 3. Decoder Blocks

Each decoder block consists of:
- Complex transposed convolutional layer
- Complex batch normalization
- PReLU activation function
- Skip connection from the corresponding encoder block

```mermaid
graph LR
    in["Input"] --> tconv["ComplexConvTranspose2d"]
    tconv --> bn["ComplexBatchNormal"]
    bn --> prelu["PReLU"]
    prelu --> cat["Concatenate"]
    skip["Skip Connection"] --> cat
    cat --> out["Output"]
```

Sources: [module.py:57-69](), [module.py:138-141]()

The decoder progressively increases the frequency dimension while decreasing the number of channels, returning to the original dimensions.

### 4. Mask Generation

The final layer generates a mask using a 1×1 complex convolution followed by a tanh activation:

```mermaid
graph LR
    in["Decoder Output"] --> conv["ComplexConv2d (1×1)"]
    conv --> tanh["tanh"]
    tanh --> out["Mask"]
```

Sources: [module.py:121](), [module.py:141-142]()

## Model Configuration

The DCCRN model uses a configuration dictionary defined in `net_config.py`. Key configuration parameters include:

| Parameter | Description |
|-----------|-------------|
| encoder_channels | Channel dimensions for each encoder block (starting at 1, then 32, 64, 128, 256, 256, 256) |
| encoder_kernel_sizes | Kernel sizes for each encoder block (all 5×2) |
| encoder_strides | Stride values for each encoder block (all 2×1) |
| lstm_dim | Dimensions for LSTM layers (1280 to 128) |
| lstm_layer_num | Number of LSTM layers (2) |
| decoder_channels | Channel dimensions for each decoder block (reverse of encoder) |

Sources: [net_config.py:5-99]()

## Data Flow

The complete data flow through the DCCRN_ model is as follows:

```mermaid
sequenceDiagram
    participant Input as "Input Noisy Audio"
    participant STFT as "STFT Module"
    participant Encoder as "Encoder Blocks"
    participant LSTM as "LSTM Layers"
    participant Decoder as "Decoder Blocks"
    participant Mask as "Mask Generation"
    participant Apply as "Mask Application"
    participant ISTFT as "ISTFT Module"
    participant Output as "Enhanced Audio"
    
    Input->>STFT: Raw audio waveform
    STFT->>Encoder: Complex spectrogram (B,1,F,T,2)
    Note over Encoder: Each block downsamples frequency dimension
    Encoder->>LSTM: Encoded features
    Note over LSTM: Process temporal information
    LSTM->>Decoder: Processed features
    Note over Decoder: Each block upsamples with skip connections
    Decoder->>Mask: Decoded features
    Mask->>Apply: Estimated mask
    STFT-->>Apply: Original complex spectrogram
    Apply->>ISTFT: Masked complex spectrogram
    ISTFT->>Output: Enhanced audio waveform
```

Sources: [module.py:152-157]()

## Implementation

### DCCRN_ Class

The `DCCRN_` class wraps the STFT, core DCCRN model, and ISTFT for end-to-end processing:

```python
class DCCRN_(nn.Module):
    def __init__(self, n_fft, hop_len, net_params, batch_size, device, win_length):
        super().__init__()
        self.stft = STFT(n_fft, hop_len, win_length=win_length)
        self.DCCRN = DCCRN(net_params, device=device, batch_size=batch_size)
        self.istft = ISTFT(n_fft, hop_len, win_length=win_length)

    def forward(self, signal, train=True):
        stft = self.stft(signal)
        mask_predict = self.DCCRN(stft, train=train)
        predict = stft * mask_predict
        clean = self.istft(predict)
        return clean
```

Sources: [module.py:145-157]()

### DCCRN Class

The `DCCRN` class implements the core model:

```python
class DCCRN(nn.Module):
    def __init__(self, net_params, device, batch_size=36):
        # Initialize encoder, LSTM, dense, and decoder components
        # ...

    def forward(self, x, train=True):
        # Encode
        skiper = []
        for index, encoder in enumerate(self.encoders):
            skiper.append(x)
            x = encoder(x, train)
        
        # LSTM processing
        B, C, F, T, D = x.size()
        lstm_ = x.reshape(B, -1, T, D)
        lstm_ = lstm_.permute(2, 0, 1, 3)
        for index, lstm in enumerate(self.lstms):
            lstm_ = lstm(lstm_)
        lstm_ = lstm_.permute(1, 0, 2, 3)
        
        # Dense layer
        lstm_out = lstm_.reshape(B * T, -1, D)
        dense_out = self.dense(lstm_out)
        dense_out = dense_out.reshape(B, T, C, F, D)
        
        # Decode with skip connections
        p = dense_out.permute(0, 2, 3, 1, 4)
        for index, decoder in enumerate(self.decoders):
            p = decoder(p, train)
            p = torch.cat([p, skiper[len(skiper) - index - 1]], dim=1)
        
        # Generate mask
        mask = torch.tanh(self.linear(p))
        return mask
```

Sources: [module.py:72-142]()

## Dimensions and Data Shapes

The model operates on the following data dimensions:

- Input audio: `[Batch, Channels=1, Time]`
- STFT output: `[Batch, Channels=1, Freq=257, Time, Complex=2]`
- Encoder output (before LSTM): `[Batch, Channels=256, Freq=5, Time, Complex=2]`
- LSTM input: `[Time, Batch, Features=1280, Complex=2]`
- Decoder final output: `[Batch, Channels=1, Freq=257, Time, Complex=2]`
- Final enhanced audio: `[Batch, Channels=1, Time]`

Sources: [module.py:128-137](), [net_config.py:83-98]()

This detailed architecture allows the DCCRN model to effectively process both magnitude and phase information of audio signals, leading to improved speech enhancement compared to models that only process magnitude information.

---

# Page: Complex-Valued Neural Network Layers

# Complex-Valued Neural Network Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [complex_progress.py](complex_progress.py)

</details>



## Purpose and Scope

This document details the implementation of complex-valued neural network layers used in the DCCRN (Deep Complex Convolutional Recurrent Network) speech enhancement system. Complex-valued layers enable the model to process both magnitude and phase information of audio signals simultaneously, which is crucial for effective speech enhancement. For information about the overall DCCRN model architecture, see [DCCRN Model](#2.1).

## Introduction to Complex-Valued Neural Networks

Complex-valued neural networks extend traditional real-valued neural networks by operating on complex numbers. In the context of speech enhancement, this allows direct processing of complex spectrograms from the Short-Time Fourier Transform (STFT), preserving both magnitude and phase information.

```mermaid
graph LR
    subgraph "Standard Real-Valued Approach"
        A["Noisy Spectrogram"] --> B["Magnitude Processing"]
        A --> C["Phase Processing"]
        B --> D["Enhanced Magnitude"]
        C --> E["Enhanced Phase"]
        D --> F["Recombine"]
        E --> F
        F --> G["Enhanced Spectrogram"]
    end

    subgraph "Complex-Valued Approach"
        H["Noisy Spectrogram"] --> I["Complex-Valued Neural Network"]
        I --> J["Enhanced Spectrogram"]
    end
```

Sources: [complex_progress.py:9-184]()

## Core Complex-Valued Layer Types

The DCCRN implementation includes five types of complex-valued neural network layers:

```mermaid
classDiagram
    class "nn.Module" {
        +forward()
    }
    
    class "ComplexConv2d" {
        +nn.Conv2d conv_re
        +nn.Conv2d conv_im
        +forward(x)
    }
    
    class "ComplexConvTranspose2d" {
        +nn.ConvTranspose2d tconv_re
        +nn.ConvTranspose2d tconv_im
        +forward(x)
    }
    
    class "ComplexLSTM" {
        +nn.LSTM lstm_re
        +nn.LSTM lstm_im
        +forward(x)
    }
    
    class "ComplexDense" {
        +nn.Linear linear_read
        +nn.Linear linear_imag
        +forward(x)
    }
    
    class "ComplexBatchNormal" {
        +gamma_rr, gamma_ri, gamma_ii
        +beta
        +forward(x, train)
        -cbn(real_centred, imag_centred, Vrr, Vii, Vri, B)
    }
    
    "nn.Module" <|-- "ComplexConv2d"
    "nn.Module" <|-- "ComplexConvTranspose2d"
    "nn.Module" <|-- "ComplexLSTM"
    "nn.Module" <|-- "ComplexDense"
    "nn.Module" <|-- "ComplexBatchNormal"
```

Sources: [complex_progress.py:9-184]()

### Data Representation

All complex-valued layers in the DCCRN system follow a consistent data representation approach:

- Complex tensors are represented with an additional dimension at the end of shape [..., 2]
- Index 0 in the last dimension represents the real part
- Index 1 in the last dimension represents the imaginary part

## Complex Convolution (ComplexConv2d)

The `ComplexConv2d` class implements a complex-valued 2D convolution using two standard PyTorch `Conv2d` operations.

### Implementation Details

```mermaid
flowchart TB
    subgraph "ComplexConv2d"
        input["Input [B, C, H, W, 2]"] --> split["Split real/imaginary"]
        split --> real["Real Part [B, C, H, W]"]
        split --> imag["Imaginary Part [B, C, H, W]"]
        
        real --> real_real["conv_re(real)"]
        real --> imag_real["conv_im(real)"]
        imag --> real_imag["conv_re(imag)"]
        imag --> imag_imag["conv_im(imag)"]
        
        real_real --> sub["−"]
        imag_imag --> sub
        sub --> output_real["Output Real Part"]
        
        real_imag --> add["+"]
        imag_real --> add
        add --> output_imag["Output Imaginary Part"]
        
        output_real --> stack["Stack"]
        output_imag --> stack
        stack --> output["Output [B, C', H', W', 2]"]
    end
```

The implementation follows the formula for complex multiplication:
- Output real part = conv_re(input_real) - conv_im(input_imag)
- Output imaginary part = conv_re(input_imag) + conv_im(input_real)

Sources: [complex_progress.py:9-21]()

## Complex Transposed Convolution (ComplexConvTranspose2d)

The `ComplexConvTranspose2d` class implements complex-valued transposed convolution (also known as deconvolution) operations, primarily used in the decoder part of the DCCRN architecture.

### Implementation Details

Similar to `ComplexConv2d`, this class uses two standard PyTorch `ConvTranspose2d` operations:
- `tconv_re` processes the real part
- `tconv_im` processes the imaginary part

The implementation follows the same mathematical formula as complex convolution:
- Output real part = tconv_re(input_real) - tconv_im(input_imag)
- Output imaginary part = tconv_re(input_imag) + tconv_im(input_real)

Sources: [complex_progress.py:158-184]()

## Complex LSTM (ComplexLSTM)

The `ComplexLSTM` class implements a complex-valued Long Short-Term Memory (LSTM) network for sequence modeling of complex spectrograms.

### Implementation Details

```mermaid
flowchart TB
    subgraph "ComplexLSTM"
        input["Input [T, B, F, 2]"] --> split["Split real/imaginary"]
        split --> real["Real Part [T, B, F]"]
        split --> imag["Imaginary Part [T, B, F]"]
        
        subgraph "Real Output Computation"
            real --> rr["lstm_re(real)"]
            imag --> ii["lstm_im(imag)"]
            rr --> sub["-"]
            ii --> sub
            sub --> real_out["Real Output"]
        end
        
        subgraph "Imaginary Output Computation"
            real --> ir["lstm_im(real)"]
            imag --> ri["lstm_re(imag)"]
            ir --> add["+"]
            ri --> add
            add --> imag_out["Imaginary Output"] 
        end
        
        real_out --> stack["Stack"]
        imag_out --> stack
        stack --> output["Output [T, B, F, 2]"]
    end
```

Key components:
- Two separate LSTM layers (`lstm_re` and `lstm_im`)
- Hidden state and cell state initialization for both real and imaginary parts
- Complex arithmetic to compute the output following complex multiplication rules

Sources: [complex_progress.py:24-52]()

## Complex Dense Layer (ComplexDense)

The `ComplexDense` class implements a complex-valued fully connected (linear) layer.

### Implementation Details

This class uses two standard PyTorch `Linear` layers:
- `linear_read` processes the real part
- `linear_imag` processes the imaginary part

The implementation is simpler than other complex layers as it doesn't involve cross-term operations:
- It applies `linear_read` to the real part
- It applies `linear_imag` to the imaginary part
- The results are stacked to form the complex output

Sources: [complex_progress.py:55-67]()

## Complex Batch Normalization (ComplexBatchNormal)

The `ComplexBatchNormal` class implements complex-valued batch normalization, which is more intricate than standard batch normalization due to the need to handle correlations between real and imaginary components.

### Implementation Details

```mermaid
flowchart TB
    subgraph "ComplexBatchNormal"
        input["Input [B, C, H, W, 2]"] --> split["Split real/imaginary"]
        split --> real["Real Part"]
        split --> imag["Imaginary Part"]
        
        real --> mean_r["Calculate Mean (real)"]
        imag --> mean_i["Calculate Mean (imag)"]
        
        mean_r --> center_r["Center Real Data"]
        mean_i --> center_i["Center Imaginary Data"]
        real --> center_r
        imag --> center_i
        
        center_r --> var_rr["Calculate Vrr"]
        center_i --> var_ii["Calculate Vii"]
        center_r --> var_ri["Calculate Vri"]
        center_i --> var_ri
        
        var_rr --> whitening["Whitening Transform"]
        var_ii --> whitening
        var_ri --> whitening
        
        center_r --> transform_r["Apply Whitening (real)"]
        center_i --> transform_i["Apply Whitening (imag)"]
        whitening --> transform_r
        whitening --> transform_i
        
        transform_r --> scale_r["Apply Scaling (real)"]
        transform_i --> scale_i["Apply Scaling (imag)"]
        
        scale_r --> stack["Stack"]
        scale_i --> stack
        stack --> output["Output [B, C, H, W, 2]"]
    end
```

Key components:
- Learnable parameters: `gamma_rr`, `gamma_ri`, `gamma_ii`, `beta`
- Running statistics: `running_mean_real`, `running_mean_imag`, `Vrr`, `Vri`, `Vii`
- Whitening transformation in the `cbn` method to normalize the complex data

The implementation follows these steps:
1. Calculate means of real and imaginary parts
2. Center the data by subtracting means
3. Calculate variance and covariance matrices
4. Apply whitening transformation
5. Scale and shift using learnable parameters

Sources: [complex_progress.py:70-144]()

## Usage of Complex-Valued Layers in DCCRN

These complex-valued layers form the building blocks of the DCCRN architecture:

```mermaid
flowchart TB
    subgraph "DCCRN Architecture"
        input["Complex STFT Input"] --> enc["Encoder Blocks"]
        enc --> lstm["ComplexLSTM Layer"]
        lstm --> dense["ComplexDense Layer"]
        dense --> dec["Decoder Blocks"]
        dec --> mask["Mask Generator"]
        input --> apply["Apply Mask"]
        mask --> apply
        apply --> istft["ISTFT"]
        istft --> output["Enhanced Audio"]
    end
    
    subgraph "Encoder Block"
        conv["ComplexConv2d"] --> bn["ComplexBatchNormal"]
        bn --> prelu["PReLU Activation"]
    end
    
    subgraph "Decoder Block" 
        tconv["ComplexConvTranspose2d"] --> tbn["ComplexBatchNormal"]
        tbn --> tprelu["PReLU Activation"]
    end
```

Sources: [complex_progress.py:9-184]()

## Helper Functions

The module includes two helper functions:
- `init_get(kind)`: Returns initialization functions based on specified kind
- `sqrt_init(shape)`: Creates a tensor initialized with 1/√2, used for proper complex weight initialization

Sources: [complex_progress.py:147-155]()

## Summary

The complex-valued neural network layers provide the foundation for the DCCRN model to process complex spectrograms directly, maintaining both magnitude and phase information throughout the network. This approach allows for more effective speech enhancement compared to traditional methods that process magnitude and phase separately.

Each complex-valued layer is implemented by extending standard PyTorch layers to handle complex arithmetic operations, ensuring proper processing of both real and imaginary components of the input signal.

---

# Page: Signal Processing Utilities

# Signal Processing Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils.py](utils.py)

</details>



## Purpose and Scope

This document details the signal processing utilities within the DCCRN speech enhancement system, focusing primarily on the Inverse Short-Time Fourier Transform (ISTFT) implementation. Signal processing utilities are crucial components that bridge the gap between the complex-valued neural network processing and the actual audio signals that users hear.

For information about the DCCRN model architecture, see [DCCRN Model](#2.1). For details on complex-valued neural network layers, see [Complex-Valued Neural Network Layers](#2.2).

## ISTFT Implementation

The DCCRN system processes audio in the frequency domain using spectrograms, but the final output needs to be converted back to the time domain for human listening. This conversion is performed using the Inverse Short-Time Fourier Transform (ISTFT).

### Overview

The ISTFT implementation in the codebase is an adaptation of librosa's ISTFT function, customized for PyTorch tensor operations. It converts a complex spectrogram back into a time-domain audio signal.

```mermaid
flowchart LR
    subgraph "ISTFT Process"
        direction LR
        A["Complex Spectrogram<br>(batch, freq, time, complex)"] --> B["Inverse FFT<br>per Frame"]
        B --> C["Window Multiplication"]
        C --> D["Overlap-Add"]
        D --> E["Scaling"]
        E --> F["Time-Domain Signal"]
    end
```

Sources: [utils.py:9-67]()

### Implementation Details

The ISTFT function in `utils.py` makes several assumptions:
- Uses a Hann window (`window="hann"`)
- Assumes center-aligned frames (`center=True`) 
- Works with one-sided spectrograms (`onesided=True`)
- Does not use normalization (`normalized=False`)

The function handles:
1. Frame-by-frame inverse FFT processing
2. Window application
3. Overlap-add reconstruction
4. Length adjustment
5. Scaling to compensate for window effects

```mermaid
classDiagram
    class ISTFT {
        +stft_matrix: Tensor (input)
        +hop_length: int
        +win_length: int
        +window: str
        +center: bool
        +normalized: bool
        +onesided: bool
        +length: Optional[int]
        +calculate_n_fft()
        +create_window()
        +calculate_expected_length()
        +overlap_add_frames()
        +scale_output()
        +return: Tensor (time domain)
    }
```

Sources: [utils.py:9-67]()

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `stft_matrix` | Input complex spectrogram tensor with shape (batch, freq, time, complex) | Required |
| `hop_length` | Number of samples between adjacent frames | win_length // 4 |
| `win_length` | Length of the window function | n_fft |
| `window` | Type of window function | "hann" (fixed) |
| `center` | Whether to center the windows | True (fixed) |
| `normalized` | Whether the STFT was normalized | False (fixed) |
| `onesided` | Whether the STFT was one-sided | True (fixed) |
| `length` | Target length for the output signal | None |

Sources: [utils.py:9-38]()

### Code Walkthrough

The ISTFT implementation proceeds as follows:

1. **Initialization**:
   - Determines the FFT size from the input spectrogram: `n_fft = 2 * (stft_matrix.shape[-3] - 1)`
   - Sets default values for `win_length` and `hop_length` if not provided
   - Creates a Hann window for the inverse process

2. **Frame Processing**:
   - Calculates expected signal length based on frame count and hop size
   - Initializes an output tensor of zeros
   - For each frame:
     - Extracts the complex spectrum
     - Applies inverse FFT (IFFT)
     - Multiplies by the window function
     - Adds to the output at the appropriate time position (overlap-add)

3. **Post-processing**:
   - Removes padding from the beginning
   - Adjusts output length if specified
   - Applies scaling to compensate for window overlap

Sources: [utils.py:39-67]()

## Integration in Signal Flow

The ISTFT utility plays a crucial role in the overall signal processing pipeline of the DCCRN system. Below is a diagram showing where ISTFT fits in the signal flow:

```mermaid
flowchart LR
    A["Noisy Audio<br>(Time Domain)"] --> B["STFT"]
    B --> C["Complex Spectrogram"]
    C --> D["DCCRN Model"]
    D --> E["Enhanced Complex<br>Spectrogram"]
    E --> F["ISTFT Function<br>in utils.py"]
    F --> G["Enhanced Audio<br>(Time Domain)"]
    
    subgraph "Frequency Domain Processing"
        C
        D
        E
    end
    
    subgraph "Time Domain"
        A
        G
    end
```

Sources: [utils.py:9-67]()

## ISTFT Technical Implementation

The implementation uses PyTorch's `torch.irfft` function to perform the inverse FFT on each frame. This is a critical operation that converts the complex spectrum back to real-valued time-domain samples.

```mermaid
sequenceDiagram
    participant Main as "Main Process"
    participant ISTFT as "istft() function"
    participant IRFFT as "torch.irfft"
    
    Main->>ISTFT: Call with stft_matrix
    ISTFT->>ISTFT: Calculate parameters
    ISTFT->>ISTFT: Create Hann window
    
    loop For each frame
        ISTFT->>ISTFT: Extract frame spectrum
        ISTFT->>IRFFT: Apply inverse FFT
        IRFFT-->>ISTFT: Return time-domain frame
        ISTFT->>ISTFT: Apply window
        ISTFT->>ISTFT: Add to output (overlap-add)
    end
    
    ISTFT->>ISTFT: Remove padding
    ISTFT->>ISTFT: Adjust length (if needed)
    ISTFT->>ISTFT: Scale output
    ISTFT-->>Main: Return time-domain signal
```

Sources: [utils.py:46-67]()

### Overlap-Add Reconstruction

One of the key aspects of the ISTFT implementation is the overlap-add process, which reconstructs the continuous signal from overlapping frames:

```mermaid
flowchart TB
    subgraph "Overlap-Add Process"
        direction TB
        I1["Frame 1<br>after IFFT+Window"] --> O1["Output Signal"]
        I2["Frame 2<br>after IFFT+Window"] --> O2["Output Signal<br>(offset by hop_length)"]
        I3["Frame 3<br>after IFFT+Window"] --> O3["Output Signal<br>(offset by 2*hop_length)"]
        
        subgraph "Final Reconstruction"
            direction LR
            O1 --> Sum["Sum all<br>overlapping frames"]
            O2 --> Sum
            O3 --> Sum
            Sum --> Final["Final Time-Domain Signal"]
        end
    end
```

Sources: [utils.py:47-54]()

## Scaling Factor

The final step in the ISTFT process is applying a scaling factor to the reconstructed signal:

```
coeff = n_fft / float(hop_length) / 2.0
y = y / coeff
```

This scaling compensates for the energy modifications introduced by the windowing and overlap-add process, ensuring the output signal has the correct amplitude.

Sources: [utils.py:65-67]()

## Relation to Other Components

The ISTFT utility is critical for the final stage of the DCCRN speech enhancement pipeline. It works directly with the output of the complex-valued neural network to produce audible results.

```mermaid
flowchart LR
    CM["Complex Neural<br>Network Model"] -->|"Enhanced Complex<br>Spectrogram"| SP["Signal Processing<br>Utilities"]
    SP -->|"istft() function"| EA["Enhanced Audio"]
    
    subgraph "Neural Network Domain"
        CM
    end
    
    subgraph "Signal Processing Domain"
        SP
        EA
    end
```

Sources: [utils.py:9-67]()

The ISTFT implementation enables the DCCRN system to convert its internal frequency-domain representations back to user-friendly audio signals, completing the speech enhancement process.

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)
- [train_utils.py](train_utils.py)

</details>



This document details the training pipeline for the DCCRN (Deep Complex Convolutional Recurrent Network) speech enhancement system. It covers the data preparation, training process, evaluation methodology, and checkpoint management involved in training the DCCRN model. For information about the model architecture itself, see [DCCRN Model](#2.1), and for details about the complex-valued neural network layers, see [Complex-Valued Neural Network Layers](#2.2).

## Training Pipeline Overview

The training pipeline handles the entire process from data preparation to model evaluation and saving. It includes data loading, model training, periodic evaluation, and checkpoint management.

```mermaid
flowchart TD
    subgraph "Configuration & Setup"
        A["Hyperparameter Configuration"]
        B["Data Path Configuration"]
        C["Model Initialization"]
        D["Optimizer Setup"]
        E["Loss Function (Si-SNR)"]
    end
    
    subgraph "Data Preparation"
        F["Dataset Splitting (train_test)"]
        G["File Path Generation"]
        H["WavDataset Creation"]
        I["DataLoader Creation"]
    end
    
    subgraph "Training Loop"
        J["Epoch Iteration"]
        K["Batch Processing"]
        L["Forward Pass"]
        M["Loss Calculation"]
        N["Backpropagation"]
        O["Parameter Update"]
    end
    
    subgraph "Evaluation & Logging"
        P["Test Evaluation"]
        Q["Loss Plotting"]
        R["Model Checkpointing"]
        S["Loss Logging"]
    end
    
    A --> C
    B --> F
    F --> G
    G --> H
    H --> I
    C --> J
    D --> N
    E --> M
    I --> K
    K --> L
    L --> M
    M --> N
    N --> O
    J --> K
    K --> P
    P --> Q
    P --> R
    Q --> S
```

Sources: [train.py:1-47](), [train_utils.py:59-118]()

## Configuration and Setup

The training pipeline begins with configuration of hyperparameters and system paths.

### Key Hyperparameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| batch_size | 400 | Calculation batch size |
| load_batch | 100 | Data loading batch size |
| lr | 0.001 | Learning rate for Adam optimizer |
| max_epoch | 500 | Maximum number of training epochs |
| n_fft | 512 | FFT size for STFT |
| hop_len | 100 | Hop length (6.25ms at 16kHz) |
| win_length | 400 | Window length (25ms at 16kHz) |

Sources: [train.py:15-22](), [train.py:24-41]()

### Model and Optimizer Initialization

The DCCRN model is initialized with network parameters from `net_config.py`. The Adam optimizer is used with the learning rate specified in the configuration. The Scale-Invariant Signal-to-Noise Ratio (Si-SNR) is used as the loss function.

```python
dccrn = model_cov_bn.DCCRN_(
    n_fft=512, hop_len=int(6.25 * 16000 / 1000), 
    net_params=net_config.get_net_params(), 
    batch_size=batch_size, device=device, 
    win_length=int((25 * 16000 / 1000))).to(device)

optimizer = torch.optim.Adam(dccrn.parameters(), lr=lr)
criterion = SiSnr()
```

Sources: [train.py:39-44]()

## Data Preparation

The training pipeline handles data preparation in multiple steps, including dataset splitting, file path generation, and dataloader creation.

```mermaid
flowchart TD
    A["DNS Dataset Directory"] --> B["get_train_test_name()"]
    B --> C["Train/Test Split Dictionary"]
    C --> D["get_all_names()"]
    D --> E["File Paths for Clean/Noisy Samples"]
    E --> F["WavDataset Creation"]
    F --> G["DataLoader Creation"]
    G --> H["Training Pipeline"]
    
    subgraph "Data Structure"
        I["DNS Dataset"]
        I --> J["clean/"]
        I --> K["noisy/"]
        J --> L["clean_fileid_XXXXX"]
        K --> M["noisy_fileid_XXXXX"]
    end
    
    A -.-> I
```

Sources: [train.py:25-37](), [train_utils.py:15-36](), [train_utils.py:120-131]()

### Dataset Splitting

The dataset is split into training (80%) and testing (20%) sets. The function `get_train_test_name` processes the DNS Challenge dataset directory and creates this split:

```python
def get_train_test_name(dns_home):
    all_name = []
    for i in os.walk(os.path.join(dns_home, "noisy")):
        for name in i[2]:
            all_name.append(name)
    train_names = all_name[:-len(all_name) // 5]
    test_names = all_name[-len(all_name) // 5:]
    data = {"train": train_names, "test": test_names}
    pickle.dump(data, open("./train_test_names.data", "wb"))
    return data
```

Sources: [train_utils.py:120-131]()

### File Path Generation

The function `get_all_names` generates the complete file paths for both noisy and clean audio files based on the train/test split:

```python
def get_all_names(train_test, dns_home):
    train_names = train_test["train"]
    test_names = train_test["test"]
    
    train_noisy_names = []
    train_clean_names = []
    test_noisy_names = []
    test_clean_names = []
    
    # Generate paths for training files
    for name in train_names:
        code = str(name).split('_')[-1]
        clean_file = os.path.join(dns_home, 'clean', 'clean_fileid_%s' % code)
        noisy_file = os.path.join(dns_home, 'noisy', name)
        train_clean_names.append(clean_file)
        train_noisy_names.append(noisy_file)
        
    # Generate paths for testing files
    for name in test_names:
        # Similar process for test files
        ...
        
    return train_noisy_names, train_clean_names, test_noisy_names, test_clean_names
```

Sources: [train_utils.py:15-36]()

### Dataset and DataLoader Creation

After preparing file paths, `WavDataset` objects are created for both training and testing data, which are then wrapped in PyTorch DataLoaders for efficient batch processing:

```python
train_dataset = loader.WavDataset(train_noisy_names, train_clean_names, frame_dur=37.5)
test_dataset = loader.WavDataset(test_noisy_names, test_clean_names, frame_dur=37.5)

train_dataloader = DataLoader(train_dataset, batch_size=load_batch, shuffle=True)
test_dataloader = DataLoader(test_dataset, batch_size=load_batch, shuffle=True)
```

Sources: [train.py:33-37]()

## Training Process

The training process is orchestrated by the `train` function in `train_utils.py`. This function manages the training loop, evaluation, and model checkpointing.

```mermaid
sequenceDiagram
    participant Main as train.py
    participant Trainer as train_utils.train()
    participant Model as DCCRN_
    participant Eval as test_epoch()
    participant DataLoader
    
    Main->>Trainer: train(model, optimizer, criterion, train_iter, test_iter, ...)
    loop For each epoch
        Trainer->>DataLoader: Get batch (x, y)
        DataLoader-->>Trainer: Batch of noisy/clean samples
        Trainer->>Trainer: Reshape and shuffle data
        loop For each mini-batch
            Trainer->>Model: Forward pass (x_item)
            Model-->>Trainer: Enhanced audio (y_p)
            Trainer->>Trainer: Calculate loss
            Trainer->>Trainer: Backpropagation
            Trainer->>Trainer: Optimizer step
        end
        
        alt Periodic evaluation
            Trainer->>Eval: test_epoch(model, test_iter, ...)
            Eval->>Model: Forward pass (test mode)
            Model-->>Eval: Enhanced audio (y_p)
            Eval->>Eval: Calculate test loss
            Eval-->>Trainer: Test loss
            Trainer->>Trainer: Log and plot losses
        end
        
        alt Periodic checkpointing
            Trainer->>Trainer: Save model and losses
        end
    end
```

Sources: [train_utils.py:59-118](), [train.py:45-47]()

### Main Training Loop

The main training function iterates through epochs, batches, and mini-batches:

1. For each epoch:
   - Iterate through batches from the DataLoader
   - For each batch:
     - Reshape and shuffle data
     - Process in mini-batches of size `batch_size`
     - Forward pass through model
     - Calculate loss using Si-SNR
     - Backpropagation and parameter update
   - Periodically evaluate on test data
   - Save model checkpoints

The key part of the training loop:

```python
for epoch in range(max_epoch):
    loss_sum = 0
    i = 0
    for step, (x, y) in enumerate(train_iter):
        x = x.view(x.size(0) * x.size(1), x.size(2)).to(device).float()
        y = y.view(y.size(0) * y.size(1), y.size(2)).to(device).float()
        shuffle = torch.randperm(x.size(0))
        x = x[shuffle]
        y = y[shuffle]
        for index in range(0, x.size(0) - batch_size + 1, batch_size):
            model.train()
            x_item = x[index:index + batch_size, :].squeeze(0)
            y_item = y[index:index + batch_size, :].squeeze(0)
            optimizer.zero_grad()
            y_p = model(x_item)
            loss = criterion(source=y_item.unsqueeze(1), estimate_source=y_p)
            loss.backward()
            optimizer.step()
            loss_sum += loss.item()
            i += 1
```

Sources: [train_utils.py:62-93]()

### Evaluation Process

The model is periodically evaluated on the test dataset using the `test_epoch` function:

```python
def test_epoch(model, test_iter, device, criterion, batch_size, test_all=False):
    model.eval()
    with torch.no_grad():
        loss_sum = 0
        i = 0
        for ind, (x, y) in enumerate(test_iter):
            x = x.view(x.size(0) * x.size(1), x.size(2)).to(device).float()
            y = y.view(y.size(0) * y.size(1), y.size(2)).to(device).float()
            for index in range(0, x.size(0) - batch_size, batch_size):
                x_item = x[index:index + batch_size, :].squeeze(0)
                y_item = y[index:index + batch_size, :].squeeze(0)
                y_p = model(x_item, train=False)
                loss = criterion(source=y_item.unsqueeze(1), estimate_source=y_p)
                loss_sum += loss.item()
                i += 1
            if not test_all:
                break
    return loss_sum / i
```

Evaluation happens at specific intervals during training:
- After the first mini-batch of the first epoch
- Every 10% of an epoch
- At the end of each epoch

Sources: [train_utils.py:39-56](), [train_utils.py:94-107]()

### Checkpointing and Logging

The training pipeline includes a comprehensive logging and checkpointing mechanism:

1. **Loss Tracking**: Both training and test losses are recorded throughout training
2. **Loss Visualization**: Matplotlib is used to plot the losses and save the plots as PNG files
3. **Model Checkpointing**: The model is saved periodically (every 1/3 of an epoch and at the end of each epoch)
4. **Loss Logging**: Loss data is pickled and saved for later analysis

Example from the code:

```python
if (step % int(len(train_iter) // 3) == 0 and step != 0) or step == len(train_iter) - 1:
    print("save model,epoch:%d,step:%d,time:%s" % (
        epoch, step, time.strftime("%Y-%m-%d %H-%M-%S", time.localtime())))
    torch.save(model, os.path.join(log_path, "parameter_epoch%d_%s.pth" % (
        epoch, time.strftime("%Y-%m-%d %H-%M-%S", time.localtime()))))
    pickle.dump({"train loss": train_losses, "test loss": test_losses},
                open(os.path.join(log_path, "loss_time%s_epoch%d.log" % (
                    time.strftime("%Y-%m-%d %H-%M-%S", time.localtime()), epoch)), "wb"))
```

Sources: [train_utils.py:108-115]()

## Component Interactions in Training Pipeline

The following diagram illustrates how the different components of the training pipeline interact:

```mermaid
classDiagram
    class train.py {
        +Set hyperparameters
        +Configure paths
        +Create model
        +Create optimizer
        +Create loss function
        +Call train()
    }
    
    class train_utils {
        +get_train_test_name()
        +get_all_names()
        +test_epoch()
        +train()
    }
    
    class WavDataset {
        +__init__(noisy_names, clean_names, frame_dur)
        +__getitem__(index)
        +__len__()
    }
    
    class DCCRN_ {
        +__init__(n_fft, hop_len, net_params, ...)
        +forward(x, train=True)
    }
    
    class SiSnr {
        +__init__()
        +forward(source, estimate_source)
    }
    
    train.py --> train_utils : uses
    train.py --> WavDataset : creates
    train.py --> DCCRN_ : instantiates
    train.py --> SiSnr : creates loss function
    train_utils --> DCCRN_ : trains model
    train_utils --> SiSnr : calculates loss
    WavDataset --> train_utils : provides data
```

Sources: [train.py:1-47](), [train_utils.py:1-131]()

## Data Flow in Training Process

This diagram illustrates the data flow during the training process:

```mermaid
flowchart LR
    A["Noisy Audio"] --> B["WavDataset"]
    C["Clean Audio"] --> B
    B --> D["DataLoader"]
    D --> E["Batch Processing"]
    E --> F["Model Forward Pass"]
    F --> G["Enhanced Audio"]
    G --> H["Loss Calculation"]
    C -.-> H
    H --> I["Backpropagation"]
    I --> J["Parameter Update"]
    
    subgraph "Model Processing"
        F1["STFT"] --> F2["Complex DCCRN"]
        F2 --> F3["Apply Mask"]
        F3 --> F4["ISTFT"]
    end
    
    F -.-> F1
    F4 -.-> G
```

Sources: [train.py:33-47](), [train_utils.py:59-118]()

## Summary

The DCCRN training pipeline consists of several interconnected components that work together to train the speech enhancement model:

1. **Data Preparation**: Handling dataset splitting, file path generation, and data loading
2. **Model Configuration**: Setting up the DCCRN model with appropriate parameters
3. **Training Process**: Iterating through batches, calculating losses, and updating parameters
4. **Evaluation**: Periodically evaluating model performance on test data
5. **Checkpointing**: Saving model parameters and training logs

This pipeline is designed to train the DCCRN model on the DNS Challenge dataset, which consists of pairs of clean and noisy speech samples. The training process optimizes the model to enhance noisy speech by minimizing the Scale-Invariant Signal-to-Noise Ratio (Si-SNR) loss between the enhanced and clean speech.

For more details on data preparation and loading, see [Data Preparation and Loading](#3.1). For information about the Si-SNR loss function, see [Loss Function](#3.2).

---

# Page: Data Preparation and Loading

# Data Preparation and Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train_utils.py](train_utils.py)
- [wav_loader.py](wav_loader.py)

</details>



## Purpose and Scope

This document details the data preparation and loading process for the DCCRN (Deep Complex Convolutional Recurrent Network) speech enhancement system. It covers how audio data is organized, loaded, preprocessed, and fed to the model during both training and inference. For information about the model architecture itself, see [DCCRN Model](#2.1), and for details about the training process, see [Training Process and Utilities](#3.3).

## Data Organization

The DCCRN system uses the DNS (Deep Noise Suppression) dataset, which contains pairs of clean and noisy speech samples. The dataset is organized in a specific directory structure that the data loading utilities expect.

```mermaid
graph TD
    subgraph "DNS Dataset Structure"
        dns["DNS Dataset Root Directory"]
        clean["clean/ directory"]
        noisy["noisy/ directory"]
        dns --> clean
        dns --> noisy
        clean --> clean_files["clean_fileid_XXXX files"]
        noisy --> noisy_files["noisy_fileid_XXXX files"]
    end
```

Sources: [train_utils.py:15-36](), [train_utils.py:120-131]()

## Data Loading Components

The data loading system consists of several components that work together to prepare audio data for the DCCRN model:

```mermaid
flowchart TD
    subgraph "Data Preparation Pipeline"
        direction TB
        dns["DNS Dataset Directory"] --> tt["get_train_test_name()"]
        tt --> train_test["Train/Test Split Dictionary"]
        train_test --> gan["get_all_names()"]
        gan --> file_paths["File Paths for Clean/Noisy Audio"]
        file_paths --> wd["WavDataset/WavHopDataset"]
        wd --> dl["DataLoader"]
        dl --> batches["Batched Audio Frames"]
        batches --> model["DCCRN Model"]
    end
```

Sources: [train_utils.py:15-36](), [train_utils.py:120-131](), [wav_loader.py:18-32](), [wav_loader.py:45-60]()

### Train-Test Split Generation

Before loading audio data, the system splits the dataset into training and testing sets. This is handled by the `get_train_test_name` function in `train_utils.py`.

```mermaid
flowchart LR
    subgraph "Train-Test Split"
        a["DNS Noisy Directory"] --> b["List All Files"]
        b --> c["Split into Train (80%)"]
        b --> d["and Test (20%)"]
        c --> e["Save Split to File"]
        d --> e
        e --> f["Return Dictionary"]
    end
```

Sources: [train_utils.py:120-131]()

The function:
1. Lists all audio files in the noisy directory
2. Reserves the last 20% for testing and uses the first 80% for training
3. Saves the split information to a file for reproducibility
4. Returns a dictionary with "train" and "test" keys containing file names

### File Path Generation

Once the train-test split is determined, the `get_all_names` function generates the complete file paths for both noisy and clean audio files:

```mermaid
flowchart TD
    subgraph "File Path Generation"
        split["Train/Test Dictionary"] --> noisy_train["Train Noisy Paths"]
        split --> clean_train["Train Clean Paths"]
        split --> noisy_test["Test Noisy Paths"]
        split --> clean_test["Test Clean Paths"]
    end
```

Sources: [train_utils.py:15-36]()

The function matches noisy files with their corresponding clean files by extracting a code from the file name and using it to identify the matching clean file.

## Audio Dataset Classes

Two dataset classes handle the actual loading of audio data:

### WavDataset

The `WavDataset` class loads audio files and splits them into fixed-length frames:

```mermaid
classDiagram
    class WavDataset {
        +noisy_paths: List
        +clean_paths: List
        +loader: Function
        +frame_dur: Float
        +__getitem__(item): Tuple
        +__len__(): Int
    }
    
    class load_wav {
        +path: String
        +frame_dur: Float
        +sr: Int
        +return: Tensor
    }
    
    WavDataset --> load_wav: uses
```

Sources: [wav_loader.py:12-32]()

The `load_wav` function:
1. Loads an audio file using librosa
2. Splits the signal into fixed-size frames based on the `frame_dur` parameter
3. Returns a tensor containing all frames

### WavHopDataset

The `WavHopDataset` extends this concept to create overlapping frames using a hop size:

```mermaid
classDiagram
    class WavHopDataset {
        +noisy_paths: List
        +clean_paths: List
        +loader: Function
        +frame_dur: Float
        +hop_dur: Float
        +__getitem__(item): Tuple
        +__len__(): Int
    }
    
    class load_hop_wav {
        +path: String
        +frame_dur: Float
        +hop_dur: Float
        +sr: Int
        +return: Tensor
    }
    
    WavHopDataset --> load_hop_wav: uses
```

Sources: [wav_loader.py:34-60]()

The `load_hop_wav` function:
1. Loads an audio file using librosa
2. Creates overlapping frames using the stride trick, with frame size determined by `frame_dur` and overlap controlled by `hop_dur`
3. Returns a tensor containing all overlapping frames

## Data Flow during Training

During the training process, data flows through the system as follows:

```mermaid
sequenceDiagram
    participant TU as train_utils.py
    participant WL as wav_loader.py
    participant DL as DataLoader
    participant TR as Training Loop
    participant MD as DCCRN Model
    
    TU->>TU: get_train_test_name()
    TU->>TU: get_all_names()
    TU->>WL: Create WavDataset/WavHopDataset
    WL->>DL: Feed dataset to DataLoader
    DL->>TR: Batch data for training
    TR->>TR: Reshape data (x.view, y.view)
    TR->>TR: Shuffle data
    TR->>TR: Extract batch items
    TR->>MD: Forward pass
```

Sources: [train_utils.py:59-117](), [wav_loader.py:18-32](), [wav_loader.py:45-60]()

The training function processes data in these steps:
1. Reshape the batch data to flatten the frames
2. Convert to the appropriate device (CPU/GPU) and data type (float)
3. Shuffle the data to improve training
4. Process data in smaller batches
5. Feed the data to the model

## Data Preprocessing

The following table summarizes the key data preprocessing steps:

| Step | Description | Relevant Code |
|------|-------------|---------------|
| Audio Loading | Load audio files using librosa | `load_wav()`, `load_hop_wav()` |
| Framing | Split audio into fixed or overlapping frames | `load_wav()`, `load_hop_wav()` |
| Reshaping | Reshape tensors for batch processing | `x.view()`, `y.view()` in training loop |
| Data Type Conversion | Convert to appropriate tensor type | `.to(device).float()` |
| Shuffling | Randomize data order | `torch.randperm()` |
| Batching | Group data into smaller batches | Index selection in training loop |

Sources: [train_utils.py:59-117](), [wav_loader.py:12-15](), [wav_loader.py:34-42]()

## Data Processing Parameters

The audio processing parameters control how data is prepared:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| frame_dur | Duration of each audio frame in milliseconds | 37.5 |
| hop_dur | Overlap duration between frames in milliseconds | Varies |
| sr | Sample rate of audio files | 16000 (16 kHz) |
| batch_size | Number of samples in each mini-batch | Set during training |

Sources: [wav_loader.py:12-15](), [wav_loader.py:34-42](), [wav_loader.py:18-32](), [wav_loader.py:45-60]()

## Full Data Preparation Workflow

The complete workflow for data preparation in the DCCRN system is illustrated below:

```mermaid
flowchart TB
    subgraph "Data Preparation Workflow"
        dns["DNS Dataset"] --> split["Train-Test Split"]
        split --> paths["File Path Generation"]
        paths --> ds["Dataset Creation"]
        ds --> dl["DataLoader Creation"]
        dl --> batch["Batch Processing"]
        batch --> reshape["Tensor Reshaping"]
        reshape --> device["Device Transfer"]
        device --> shuffle["Data Shuffling"]
        shuffle --> minibatch["Mini-Batch Extraction"]
        minibatch --> forward["Model Forward Pass"]
    end
```

Sources: [train_utils.py:15-36](), [train_utils.py:59-117](), [train_utils.py:120-131](), [wav_loader.py:18-32](), [wav_loader.py:45-60]()

## Integration with Training Pipeline

The data preparation system integrates with the broader training pipeline, providing processed audio frames that are ready for model consumption:

```mermaid
flowchart LR
    subgraph "Data Integration with Training"
        data["Data Loading"] --> train["Training Loop"]
        train --> batch["Process Batches"]
        batch --> model["DCCRN Model"]
        model --> loss["SiSNR Loss"]
        loss --> backprop["Backpropagation"]
        backprop --> update["Model Update"]
    end
```

Sources: [train_utils.py:59-117]()

## Summary

The data preparation and loading system in DCCRN handles the process of:
1. Organizing the DNS dataset into train and test splits
2. Loading audio files and converting them into tensor frames
3. Creating datasets with fixed or overlapping frames
4. Batching and preprocessing data for model consumption
5. Feeding processed data into the training pipeline

This system ensures that the DCCRN model receives properly formatted audio data, enabling effective training and inference for speech enhancement tasks.

---

# Page: Loss Function

# Loss Function

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [si_snr.py](si_snr.py)

</details>



This page details the Scale-Invariant Signal-to-Noise Ratio (Si-SNR) loss function used in the DCCRN speech enhancement system. The Si-SNR loss is a critical component of the training pipeline as it measures how well the enhanced speech matches the clean speech reference. For information on the overall training process, see [Training Pipeline](#3) and for details on data preparation, see [Data Preparation and Loading](#3.1).

## What is Si-SNR?

The Scale-Invariant Signal-to-Noise Ratio (Si-SNR) is a popular metric for evaluating speech enhancement and source separation performance. Unlike traditional SNR metrics, Si-SNR is invariant to scaling, making it more suitable for comparing audio signals that may differ in amplitude but have similar content.

Si-SNR measures how much of the estimated signal corresponds to the target source versus interfering noise by:
1. Decomposing the estimated signal into a target component (aligned with the reference)
2. Calculating the ratio between the target component and the noise component

A higher Si-SNR value indicates better enhancement quality, while for training purposes, we minimize the negative Si-SNR.

```mermaid
graph LR
    subgraph "Si-SNR Measurement"
        direction TB
        E["Estimated Signal (ŝ)"] --> D["Decomposition"]
        T["Target Signal (s)"] --> D
        D --> TC["Target Component (s_target)"]
        D --> NC["Noise Component (e_noise)"]
        TC --> R["Ratio Calculation"]
        NC --> R
        R --> L["Si-SNR Value"]
    end
```

Sources: [si_snr.py]()

## Implementation in DCCRN

The Si-SNR loss is implemented in the `si_snr.py` file, which provides both a functional interface `si_snr()` and a class-based interface `SiSnr` for use in the training pipeline.

### Si-SNR Calculation Algorithm

The Si-SNR calculation follows these steps:

```mermaid
flowchart TD
    A["Input: source(s) and estimated_source(ŝ)"] --> B["Reshape tensors to 2D (B,T)"]
    B --> C["Calculate source energy: source**2"]
    C --> D["Project estimate onto source: <ŝ,s>s/||s||²"]
    D --> E["Calculate noise component: ŝ - s_target"]
    E --> F["Compute SNR: 10*log10(||s_target||²/||e_noise||²)"]
    F --> G["Return negative mean SNR as loss"]
```

Sources: [si_snr.py:7-17]()

### Code Structure

The implementation consists of two main components:

1. **Function-based API**: The `si_snr()` function takes source and estimate tensors and returns the loss value
2. **Class-based API**: The `SiSnr` class provides an object-oriented wrapper for use with PyTorch training loops

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `si_snr()` | Core loss calculation function | [si_snr.py:7-17]() |
| `SiSnr` class | OOP wrapper for the loss function | [si_snr.py:20-22]() |

Sources: [si_snr.py]()

## Mathematical Details

The Si-SNR loss is calculated using the following formula:

For a batch of audio signals, where:
- `source` is the clean reference signal of shape (B, T) 
- `estimate_source` is the enhanced output of shape (B, T)
- B is batch size, T is signal length

The calculation steps are:

1. Calculate source energy: 
   ```
   source_energy = Σ(source² over time dimension)
   ```

2. Calculate the dot product between estimate and source:
   ```
   dot = estimate_source · source^T
   ```

3. Calculate the target component (projection of estimate onto source):
   ```
   s_target = (dot · source) / (source_energy + eps)
   ```

4. Calculate the noise component:
   ```
   e_noise = estimate_source - s_target
   ```

5. Calculate the SNR:
   ```
   snr = 10 * log10(Σ(s_target²) / (Σ(e_noise²) + eps))
   ```

6. Return the negative mean SNR as the loss:
   ```
   loss = -mean(snr)
   ```

Where `eps` is a small constant (1e-5) to prevent division by zero.

Sources: [si_snr.py:7-17]()

## Integration with Training Pipeline

The Si-SNR loss function is integrated into the training process as follows:

```mermaid
graph TD
    subgraph "Training Loop"
        direction TB
        train["train.py"] -->|"creates"| sisnr["SiSnr object"]
        train -->|"loads"| data["Audio data batches"]
        data --> forward["Forward pass through DCCRN"]
        forward --> enhanced["Enhanced audio output"]
        enhanced --> loss_calc["Loss calculation"]
        clean["Clean reference audio"] --> loss_calc
        sisnr -->|"used in"| loss_calc
        loss_calc --> backprop["Backpropagation"]
        backprop --> update["Update model parameters"]
    end
```

The Si-SNR loss connects the model output to the training objective by:
1. Measuring how well the enhanced speech matches the clean reference
2. Providing a gradient signal that encourages the model to produce outputs that maximize the ratio of target components to noise components

Sources: [si_snr.py]()

## Example Usage

The Si-SNR loss function is used in the training pipeline as follows:

1. Create an instance of the `SiSnr` class
2. Use it as the criterion in the training loop
3. Calculate loss between the enhanced output and clean reference
4. Backpropagate gradients

The `train.py` script initializes the loss function and passes it to the training utilities, which then use it to compare the model's output with the clean reference signals.

Sources: [si_snr.py:20-22]()

## Advantages for Speech Enhancement

Si-SNR offers several advantages for speech enhancement:

1. **Scale Invariance**: The metric is invariant to scaling of the signals, focusing on signal content rather than amplitude
2. **Perceptual Relevance**: Correlates well with perceived speech quality
3. **Decomposition-based**: Explicitly separates the enhanced signal into target and noise components
4. **Dimensionless Metric**: Measured in dB, making it easy to interpret across different datasets

This loss function guides the DCCRN model to effectively separate speech from noise, improving the overall quality of the enhanced speech output.

Sources: [si_snr.py]()

---

# Page: Training Process and Utilities

# Training Process and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)
- [train_utils.py](train_utils.py)

</details>



This document details the training process for the DCCRN speech enhancement model, focusing on the training loops, evaluation procedures, and model checkpointing utilities. For information about data preparation and loading, see [Data Preparation and Loading](#3.1). For details about the loss function used during training, see [Loss Function](#3.2).

## Overview of the Training Pipeline

The training pipeline orchestrates the entire process of training the DCCRN model, from loading data to saving trained models. It provides mechanisms for iterative model training, periodic evaluation, visualization of training progress, and model checkpointing.

```mermaid
flowchart TD
    subgraph "Training Setup"
        A["Configuration Parameters"] --> B["Load Train/Test Names"]
        B --> C["Create Datasets & DataLoaders"]
        C --> D["Initialize DCCRN Model"]
        D --> E["Setup Optimizer & Loss"]
    end
    
    subgraph "Training Loop"
        E --> F["Process Batches"]
        F --> G["Forward Pass"]
        G --> H["Calculate Loss"]
        H --> I["Backward Pass"]
        I --> J["Update Model"]
        J --> |"Next Batch"| F
    end
    
    subgraph "Evaluation & Checkpointing"
        J --> |"Periodically"| K["Evaluate on Test Data"]
        K --> L["Plot Loss Curves"]
        L --> M["Save Model Checkpoint"]
        M --> |"Next Epoch"| F
    end
```

Sources: [train.py:43-47](), [train_utils.py:59-117]()

## Training Configuration

The training process starts with setting up the necessary configuration parameters in the main training script.

### Key Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `dns_home` | Path to DNS Challenge dataset | Depends on local setup |
| `save_file` | Directory to save model checkpoints | "./logs" |
| `batch_size` | Number of samples for computation at once | 400 |
| `load_batch` | Number of samples to load from disk at once | 100 |
| `device` | Computation device | "cuda:0" |
| `lr` | Learning rate for optimizer | 0.001 |

Sources: [train.py:14-24]()

### Model and Optimizer Setup

The DCCRN model is initialized with specific FFT parameters and network configuration, then an Adam optimizer is set up with the configured learning rate:

```mermaid
flowchart LR
    A["net_config.get_net_params()"] --> B["Initialize DCCRN_"]
    B --> C["Create Adam Optimizer"]
    C --> D["Initialize SiSnr Loss"]
    D --> E["Start Training"]
```

Sources: [train.py:39-44]()

## Training Loop Implementation

The core training functionality is implemented in the `train` function in `train_utils.py`, which handles the iteration through epochs and batches.

### Training Process Flow

```mermaid
sequenceDiagram
    participant M as Model
    participant O as Optimizer
    participant T as Training Function
    participant D as DataLoader
    participant L as Loss Function
    
    T->>D: Request batch of data
    D-->>T: Return (noisy_audio, clean_audio)
    Note over T: Reshape and transfer to device
    T->>T: Shuffle data
    
    loop For each mini-batch
        T->>O: Zero gradients
        T->>M: Forward pass (noisy_audio)
        M-->>T: Return enhanced_audio
        T->>L: Calculate loss(enhanced, clean)
        L-->>T: Return loss value
        T->>T: Backward pass
        T->>O: Update model parameters
    end
    
    Note over T: Periodically test model
    T->>T: Call test_epoch function
    T->>T: Plot and save loss curves
    T->>T: Save model checkpoint
```

Sources: [train_utils.py:59-117]()

### Batch Processing Details

During training, audio data is processed in these steps:

1. Reshape loaded batch data to match the required dimensions
2. Transfer data to the computation device
3. Shuffle data to enhance training randomness
4. Process data in smaller mini-batches for computation efficiency
5. Forward pass through model to get enhanced audio
6. Calculate loss between enhanced and clean audio
7. Backward pass to compute gradients
8. Update model parameters via optimizer

Sources: [train_utils.py:63-93]()

## Evaluation and Monitoring

The training process includes periodic evaluation on test data to monitor the model's performance and prevent overfitting.

### Test Evaluation Process

```mermaid
flowchart TD
    A["test_epoch Function"] --> B["Set Model to Eval Mode"]
    B --> C["Process Test Batches"]
    C --> D["Forward Pass Without Gradient"]
    D --> E["Calculate Test Loss"]
    E --> F["Return Average Test Loss"]
```

The `test_epoch` function evaluates the model on test data without updating model parameters:

- Sets the model to evaluation mode
- Disables gradient computation for efficiency
- Processes test data in batches
- Calculates average loss on test data

Sources: [train_utils.py:39-56]()

### Loss Visualization

The training process records both training and test losses and periodically generates plots to visualize the training progress:

```mermaid
flowchart LR
    A["Calculate Train/Test Loss"] --> B["Append to Loss Lists"]
    B --> C["Generate Loss Plot"]
    C --> D["Save Plot to Disk"]
    D --> E["Display Plot"]
```

Loss plots are saved with timestamps and epoch information for easy tracking.

Sources: [train_utils.py:101-107]()

## Model Checkpointing

The training process includes a checkpointing mechanism to save model states throughout training.

### Checkpointing Strategy

Models are saved:
1. At the end of each epoch
2. At regular intervals during training (approximately every third of the training dataset)
3. At the end of training

```mermaid
flowchart TD
    A["Training Loop"] --> B{"Save Checkpoint?"}
    B -->|"Yes (Every 1/3 of dataset or end of epoch)"| C["Save Model State"]
    B -->|"No"| D["Continue Training"]
    C --> E["Save Loss History"]
    E --> D
```

### Checkpoint Naming Convention

Model checkpoints are saved with a naming pattern that includes epoch number and timestamp:
```
parameter_epoch{epoch_number}_{timestamp}.pth
```

Similarly, loss logs are saved with:
```
loss_time{timestamp}_epoch{epoch_number}.log
```

Sources: [train_utils.py:108-115]()

## Utility Functions

The training pipeline includes several utility functions that support the training process.

### Train-Test Split Creation

The `get_train_test_name` function creates a train-test split from the DNS Challenge dataset:

- Reads all filenames from the noisy audio directory
- Allocates 80% for training and 20% for testing
- Saves the split information to a file for future use

Sources: [train_utils.py:120-131]()

### File Path Generation

The `get_all_names` function constructs full file paths for clean and noisy audio files:

- Takes the train-test split information
- Maps noisy filenames to their corresponding clean versions
- Returns lists of file paths for training and testing

```mermaid
flowchart LR
    A["train_test Split Dictionary"] --> B["get_all_names Function"]
    B --> C["Extract File IDs"]
    C --> D["Construct Clean File Paths"]
    C --> E["Construct Noisy File Paths"]
    D --> F["Return Path Lists"]
    E --> F
```

Sources: [train_utils.py:15-36]()

## Putting It All Together

The complete training process is orchestrated by the `train.py` script, which:

1. Sets up configuration parameters
2. Prepares train and test datasets
3. Initializes the DCCRN model, optimizer, and loss function
4. Calls the `train` function to execute the training loop
5. Periodically evaluates, visualizes, and saves the model

This comprehensive training pipeline enables efficient and effective training of the DCCRN speech enhancement model.

Sources: [train.py:1-47](), [train_utils.py:1-131]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train.py](train.py)

</details>



This document provides detailed instructions on how to use the DCCRN (Deep Complex Convolutional Recurrent Network) speech enhancement system for both training and inference purposes. For a general overview of the system architecture, refer to [System Architecture](#2), and for details about the training pipeline internals, see [Training Pipeline](#3).

## 1. Installation and Setup

### 1.1 Dependencies

The DCCRN system requires the following dependencies:

```
numpy==1.19.0
librosa==0.8.0
torch==1.6.0
torchaudio-contrib==0.1 (git+https://github.com/keunwoochoi/torchaudio-contrib@61fc6a804c941dec3cf8a06478704d19fc5e415a)
```

### 1.2 Environment Setup

1. Clone the repository
2. Install the dependencies using pip:
   ```bash
   pip install numpy==1.19.0 librosa==0.8.0 torch==1.6.0
   pip install git+https://github.com/keunwoochoi/torchaudio-contrib@61fc6a804c941dec3cf8a06478704d19fc5e415a
   ```

Sources: [README.md:4-9]()

## 2. Data Preparation

The DCCRN model is designed to work with the DNS Challenge dataset, which should be organized in the following directory structure:

```
-dns_datas/
    -clean/    # Contains clean speech audio files
    -noise/    # Contains noise audio files
    -noisy/    # Contains noisy speech audio files
```

Sources: [README.md:10-16]()

## 3. Training the Model

### 3.1 Configuration Parameters

Before running the training script, you need to modify key parameters in `train.py`:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `dns_home` | Path to the DNS Challenge dataset directory | `r"F:\Traindata\DNS-Challenge\make_data"` |
| `save_file` | Directory to save model checkpoints | `"./logs"` |
| `batch_size` | Number of inputs to calculate | `400` |
| `load_batch` | Number of sounds loaded into memory | `100` |
| `device` | Computing device | `torch.device("cuda:0")` |
| `lr` | Learning rate | `0.001` |

**Note on batch_size and load_batch:**
Each speech file (16000*30 samples) is divided into 800 frames of 600 samples each (37.5ms per frame). The `load_batch` parameter defines how many audio files to load into memory at once, while `batch_size` defines how many frames to process in a single batch. Ensure that 800 is divisible by `batch_size` (i.e., use 800, 400, 200, 100, or 50).

Sources: [train.py:14-22](), [README.md:18-23]()

### 3.2 Training Process Diagram

```mermaid
graph TD
    A["Set Configuration Parameters"] --> B["Prepare Dataset"]
    B --> C["Initialize DCCRN Model"]
    C --> D["Set Up Optimizer and Loss"]
    D --> E["Run Training Loop"]
    E --> F["Save Trained Model"]
    
    subgraph "DataPreparation"
        B1["Split Train/Test Data<br>train_utils.get_train_test_name()"] --> B2["Load File Names<br>train_utils.get_all_names()"]
        B2 --> B3["Create Datasets<br>loader.WavDataset()"]
        B3 --> B4["Create DataLoaders"]
    end
    
    B --> B1
```

Sources: [train.py:25-37]()

### 3.3 Running the Training

1. Modify the configuration parameters in `train.py` to match your setup
2. Execute the training script:
   ```bash
   python train.py
   ```

The training process will:
1. Load and split the data (80% training, 20% testing)
2. Initialize the DCCRN model with the specified parameters
3. Train the model for up to 500 epochs
4. Save model checkpoints during training

Sources: [train.py:38-47]()

## 4. Model Configuration

The DCCRN model is configured through several parameters that control its architecture and behavior.

### 4.1 DCCRN Model Configuration Diagram

```mermaid
graph TD
    A["DCCRN_ Model"] --> B["STFT Parameters"]
    A --> C["Network Parameters"]
    A --> D["Runtime Settings"]
    
    subgraph "STFT_Parameters"
        B1["n_fft=512"]
        B2["hop_len=100 samples"]
        B3["win_length=400 samples"]
    end
    
    subgraph "Network_Parameters"
        C1["net_params from net_config.py"]
        C1 --> C2["Encoder/Decoder Structure"]
        C1 --> C3["LSTM Configuration"]
    end
    
    subgraph "Runtime_Settings"
        D1["batch_size"]
        D2["device (CPU/GPU)"]
    end
```

Sources: [train.py:39-41]()

### 4.2 Network Parameters

The DCCRN model architecture is configured through a dictionary returned by `net_config.get_net_params()`, which includes:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `filters` | Number of filters in each encoder/decoder layer | `[32, 64, 128, 256, 256, 256]` |
| `kernel_size` | Kernel size for each layer | `[5, 4, 4, 4, 4, 4]` |
| `stride` | Stride for each layer | `[2, 2, 2, 2, 2, 2]` |
| `padding` | Padding for each layer | `[2, 1, 1, 1, 1, 1]` |
| `padding_mode` | Type of padding | `'reflect'` |
| `rnn_layers` | Number of LSTM layers | `2` |
| `rnn_dims` | Dimension of LSTM hidden states | `128` |

Sources: [train.py:39-41]()

## 5. Inference with Trained Model

Once the model is trained, you can use it for speech enhancement. Here's the typical data flow during inference:

### 5.1 Inference Data Flow

```mermaid
flowchart LR
    A["Noisy Audio Input"] --> B["STFT Processing<br>(Short-Time Fourier Transform)"]
    B --> C["DCCRN Model"]
    C --> D["Complex Mask Generation"]
    D --> E["Apply Mask to Noisy STFT"]
    E --> F["ISTFT Processing<br>(Inverse STFT)"]
    F --> G["Enhanced Audio Output"]
```

### 5.2 Inference Code Example

To use the trained model for inference:

1. Load the trained model
2. Process your noisy audio through the model
3. Save or play the enhanced audio

```python
import torch
import module as model_cov_bn
import net_config
import librosa
import soundfile as sf

# Load the trained model
device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
model = model_cov_bn.DCCRN_(
    n_fft=512, 
    hop_len=int(6.25 * 16000 / 1000), 
    net_params=net_config.get_net_params(), 
    batch_size=1,  # For inference, batch size is typically 1
    device=device, 
    win_length=int((25 * 16000 / 1000))
).to(device)

# Load the model weights
model.load_state_dict(torch.load('path/to/saved/model.pth'))
model.eval()

# Load noisy audio file
noisy_audio, sr = librosa.load('path/to/noisy/audio.wav', sr=16000)
noisy_tensor = torch.FloatTensor(noisy_audio).unsqueeze(0).to(device)

# Process through the model
with torch.no_grad():
    enhanced_audio = model(noisy_tensor).squeeze(0).cpu().numpy()

# Save the enhanced audio
sf.write('enhanced_audio.wav', enhanced_audio, sr)
```

## 6. Practical Considerations

### 6.1 Memory Requirements

The training process loads audio files in batches to manage memory usage. If you encounter memory issues:

1. Reduce the `load_batch` parameter to load fewer audio files at once
2. Reduce the `batch_size` parameter (ensure it divides 800 evenly)

Sources: [README.md:18-23]()

### 6.2 GPU Acceleration

DCCRN training benefits significantly from GPU acceleration:

1. Ensure your system has a CUDA-compatible GPU
2. Install the appropriate CUDA toolkit and cuDNN libraries for your PyTorch version
3. Verify GPU detection by checking the output of `torch.cuda.is_available()`

### 6.3 Data Splitting

By default, the system splits the DNS Challenge dataset into 80% training and 20% testing sets. This split is saved to `train_test_names.data` to ensure consistent splits across multiple training runs.

Sources: [train.py:25-31]()

## 7. Troubleshooting

### Common Issues and Solutions

| Issue | Possible Solution |
|-------|------------------|
| Out of memory error | Reduce `load_batch` and/or `batch_size` |
| Slow training | Ensure you're using GPU acceleration; consider reducing network complexity |
| Poor enhancement results | Increase training epochs; ensure proper data preprocessing |
| CUDA errors | Check CUDA/PyTorch compatibility; update GPU drivers |

For more advanced development and modification of the DCCRN system, refer to the [Development Guide](#5).

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [net_config.py](net_config.py)
- [test.py](test.py)

</details>



This guide provides developers with detailed information for extending, modifying, or customizing the DCCRN speech enhancement system. It covers the development workflow, codebase structure, and explains how to implement and test changes. For information about the overall system architecture, see [System Architecture](#2), and for details on how to use the system, refer to [Usage Guide](#4).

## Environment Setup

To set up a development environment for DCCRN, follow these steps:

1. Clone the repository:
   ```bash
   git clone https://github.com/maggie0830/DCCRN
   cd DCCRN
   ```

2. Set up a virtual environment (recommended):
   ```bash
   python -m venv dccrn-env
   source dccrn-env/bin/activate  # On Windows: dccrn-env\Scripts\activate
   ```

3. Install required dependencies:
   ```bash
   pip install torch torchaudio numpy matplotlib scipy librosa
   ```

Sources: [.gitignore:118-125]()

## Repository Structure

The codebase is organized as follows:

```mermaid
graph TD
    subgraph "Core DCCRN Implementation"
        module["module.py - Main model implementation"]
        complex_progress["complex_progress.py - Complex-valued neural network components"]
        net_config["net_config.py - Network configuration"]
        utils["utils.py - Utility functions"]
    end
    
    subgraph "Training Infrastructure"
        train["train.py - Training script"]
        train_utils["train_utils.py - Training utilities"]
        si_snr["si_snr.py - Loss function"]
        wav_loader["wav_loader.py - Data loading"]
    end
    
    subgraph "Development Tools"
        test["test.py - Testing script"]
        logs["logs/ - Training logs"]
    end
    
    train -->|uses| module
    train -->|configures with| net_config
    train -->|calculates loss with| si_snr
    train -->|loads data with| wav_loader
    train -->|uses utilities from| train_utils
    module -->|uses components from| complex_progress
    module -->|uses| utils
```

Key components for developers:

| Component | File | Purpose |
|-----------|------|---------|
| Model Configuration | net_config.py | Defines network parameters (channels, kernel sizes, etc.) |
| DCCRN Model | module.py | Implements the DCCRN architecture |
| Complex Neural Network | complex_progress.py | Implements complex-valued neural network layers |
| Training Script | train.py | Orchestrates model training |
| Training Utilities | train_utils.py | Contains helper functions for training |
| Data Loading | wav_loader.py | Handles audio data loading and preprocessing |
| Loss Function | si_snr.py | Implements Scale-Invariant SNR loss |

Sources: [net_config.py:1-99](), [test.py:1-8]()

## Model Configuration

The network architecture is configured through parameters defined in `net_config.py`. Understanding these parameters is essential for modifying or extending the model.

```mermaid
flowchart TD
    subgraph "net_config.py"
        get_net_params["get_net_params()"]
    end
    
    subgraph "Configuration Parameters"
        encoder_channels["encoder_channels - Channel dimensions for encoder layers"]
        encoder_kernel_sizes["encoder_kernel_sizes - Kernel sizes for encoder layers"]
        encoder_strides["encoder_strides - Stride values for encoder layers"]
        encoder_paddings["encoder_paddings - Padding values for encoder layers"]
        lstm_dim["lstm_dim - LSTM hidden dimensions"]
        dense["dense - Dense layer dimensions"]
        lstm_layer_num["lstm_layer_num - Number of LSTM layers"]
        decoder_channels["decoder_channels - Channel dimensions for decoder layers"]
        decoder_kernel_sizes["decoder_kernel_sizes - Kernel sizes for decoder layers"]
        decoder_strides["decoder_strides - Stride values for decoder layers"]
        decoder_paddings["decoder_paddings - Padding values for decoder layers"]
        encoder_chw["encoder_chw - Output shapes after each encoder layer"]
        decoder_chw["decoder_chw - Output shapes after each decoder layer"]
    end
    
    get_net_params --> encoder_channels
    get_net_params --> encoder_kernel_sizes
    get_net_params --> encoder_strides
    get_net_params --> encoder_paddings
    get_net_params --> lstm_dim
    get_net_params --> dense
    get_net_params --> lstm_layer_num
    get_net_params --> decoder_channels
    get_net_params --> decoder_kernel_sizes
    get_net_params --> decoder_strides
    get_net_params --> decoder_paddings
    get_net_params --> encoder_chw
    get_net_params --> decoder_chw
```

To modify the model architecture:

1. Adjust the parameters in `get_net_params()` function in `net_config.py`
2. Ensure layer dimensions match correctly across encoder-decoder pairs
3. Update the `encoder_chw` and `decoder_chw` to reflect the expected tensor shapes

Sources: [net_config.py:5-99]()

## Extending the DCCRN Model

The DCCRN model architecture can be extended in several ways:

### Modifying Network Depth

To change the depth of the network (number of encoder/decoder layers):

1. Modify the `encoder_channels`, `encoder_kernel_sizes`, `encoder_strides`, and `encoder_paddings` lists in `net_config.py`
2. Make corresponding changes to `decoder_channels`, `decoder_kernel_sizes`, `decoder_strides`, and `decoder_paddings`
3. Update `encoder_chw` and `decoder_chw` to reflect the new layer configurations

### Customizing the Complex Network Components

The complex-valued neural network components can be modified or extended:

```mermaid
classDiagram
    class ComplexBase {
        <<abstract>>
        +forward(x)
    }
    
    class ComplexConv2d {
        +conv_re: nn.Conv2d
        +conv_im: nn.Conv2d
        +forward(x)
    }
    
    class ComplexConvTranspose2d {
        +tconv_re: nn.ConvTranspose2d
        +tconv_im: nn.ConvTranspose2d
        +forward(x)
    }
    
    class ComplexLSTM {
        +lstm_re: nn.LSTM
        +lstm_im: nn.LSTM
        +forward(x)
    }
    
    class ComplexBatchNormal {
        +forward(x, train)
    }
    
    class ComplexDense {
        +linear_re: nn.Linear
        +linear_im: nn.Linear
        +forward(x)
    }
    
    ComplexBase <|-- ComplexConv2d
    ComplexBase <|-- ComplexConvTranspose2d
    ComplexBase <|-- ComplexLSTM
    ComplexBase <|-- ComplexBatchNormal
    ComplexBase <|-- ComplexDense
```

To implement a new complex-valued layer:

1. Create a new class that inherits from `torch.nn.Module`
2. Implement separate processing for real and imaginary components
3. Ensure proper handling of complex multiplication in the forward pass

### Adding New Features to the Model

Common extensions include:

1. **Attention mechanisms**: Implement complex-valued attention in the LSTM or convolutional layers
2. **Residual connections**: Add additional skip connections between layers
3. **Different activation functions**: Replace PReLU with other activation functions

## Data Processing Pipeline

When extending the data processing pipeline, work with the following components:

```mermaid
flowchart LR
    subgraph "wav_loader.py"
        WavDataset["WavDataset class"]
    end
    
    subgraph "Training Data Flow"
        AudioFiles["Audio files (.wav)"] --> WavDataset
        WavDataset --> DataLoader["torch.utils.data.DataLoader"]
        DataLoader --> TrainingLoop["Training loop in train.py"]
    end
    
    subgraph "Data Augmentation"
        direction TB
        AddNoise["Add noise samples"]
        TimeStretch["Time stretching"]
        PitchShift["Pitch shifting"]
    end
    
    WavDataset --> AddNoise
    WavDataset --> TimeStretch
    WavDataset --> PitchShift
```

To extend the data pipeline:

1. Modify the `WavDataset` class to implement new preprocessing steps
2. Add data augmentation techniques to increase training data variety
3. Implement custom collate functions for the DataLoader to handle variable-length sequences

## Training Process Modifications

The training process can be customized through the following components:

```mermaid
flowchart TB
    subgraph "Training Configuration"
        direction LR
        batch_size["batch_size"]
        learning_rate["learning_rate"]
        epochs["epochs"]
        loss_function["loss_function (Si-SNR)"]
        optimizer["Adam optimizer"]
    end
    
    subgraph "Training Loop"
        direction TB
        load_data["Load batch data"]
        forward_pass["Forward pass through model"]
        calculate_loss["Calculate Si-SNR loss"]
        backward_pass["Backward pass"]
        update_weights["Update model weights"]
        evaluation["Periodic evaluation"]
        checkpointing["Save checkpoints"]
    end
    
    TrainingConfig["Configuration in train.py"] --> batch_size
    TrainingConfig --> learning_rate
    TrainingConfig --> epochs
    TrainingConfig --> loss_function
    TrainingConfig --> optimizer
    
    batch_size --> load_data
    load_data --> forward_pass
    forward_pass --> calculate_loss
    loss_function --> calculate_loss
    calculate_loss --> backward_pass
    backward_pass --> update_weights
    optimizer --> update_weights
    update_weights --> evaluation
    evaluation --> checkpointing
```

To modify the training process:

1. Adjust hyperparameters in the training script
2. Implement alternative loss functions beyond Si-SNR
3. Add custom learning rate schedulers
4. Implement advanced training techniques like gradient clipping or mixed precision training

## Testing and Evaluation

The evaluation process can be extended with the following metrics:

| Metric | Description | Implementation Location |
|--------|-------------|-------------------------|
| Si-SNR | Scale-invariant signal-to-noise ratio | si_snr.py |
| PESQ | Perceptual Evaluation of Speech Quality | Can be added using external libraries |
| STOI | Short-Time Objective Intelligibility | Can be added using external libraries |
| SDR | Signal-to-Distortion Ratio | Can be implemented in evaluation code |

To implement a new evaluation metric:

1. Create a new function that calculates the metric
2. Add the metric to the evaluation process in `train_utils.py`
3. Update the logging mechanism to track the new metric

## Debugging and Troubleshooting

When developing and debugging extensions to the DCCRN system:

1. **Tensor shape mismatches**: Check the dimensions of tensors throughout the forward pass, especially after reshaping operations
2. **Complex-valued operations**: Ensure proper implementation of complex multiplication and division
3. **Memory issues**: Monitor memory usage during training, especially with large batch sizes
4. **Gradient instability**: Implement gradient clipping if encountering exploding gradients

Useful debugging techniques:

```python
# Add print statements to track tensor shapes
print(f"After encoder block 1: {x.shape}")

# Check for NaN values in tensors
if torch.isnan(x).any():
    print("NaN values detected!")

# Monitor gradient norms
for name, param in model.named_parameters():
    if param.grad is not None:
        grad_norm = param.grad.norm()
        print(f"Gradient norm for {name}: {grad_norm}")
```

## Common Development Tasks

### Adding a New Model Configuration

To add a new model configuration:

1. Create a new function in `net_config.py` (e.g., `get_net_params_large()`)
2. Define the layer parameters for your new architecture
3. Modify the model initialization in `train.py` to use your new configuration

### Implementing a Custom Loss Function

To implement a custom loss function:

1. Create a new loss function file (e.g., `custom_loss.py`)
2. Implement your loss function as a PyTorch module
3. Import and use your loss function in `train.py`

### Creating a Custom Dataset

To work with new types of data:

1. Extend the `WavDataset` class or create a new dataset class
2. Implement the `__getitem__` and `__len__` methods
3. Add any necessary preprocessing in the `__getitem__` method

## Contributing Guidelines

When contributing to the DCCRN repository:

1. Follow the existing code style and organization
2. Add appropriate comments to explain complex operations
3. Update relevant documentation when making changes
4. Write tests for new functionality
5. Keep modifications modular to facilitate future extensions

## Conclusion

This development guide provides the essential information needed to extend and modify the DCCRN speech enhancement system. For more details on the model architecture, refer to [DCCRN Model](#2.1) and [Complex-Valued Neural Network Layers](#2.2). For information on the training pipeline, see [Training Pipeline](#3).