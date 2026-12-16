<!-- source: DeepWiki mcp.deepwiki.com · repo maggie0830/DCCRN · page 2 System Architecture · fetched 2026-11-25 -->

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

