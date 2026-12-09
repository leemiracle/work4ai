<!-- source: DeepWiki mcp.deepwiki.com · repo breizhn/DTLN · page 2 DTLN Model Architecture · fetched 2026-12-09 -->

# DTLN Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DTLN_model.py](DTLN_model.py)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document explains the core architecture of the Dual-Signal Transformation LSTM Network (DTLN) model, which is designed for real-time noise suppression in audio signals. The DTLN model combines two signal transformation approaches in a stacked network to effectively separate speech from noise.

For information about model deployment options, see [Model Deployment](#3).

## Overview

The DTLN model is a dual-stage neural network that processes audio in frames and employs two different signal transformations:

1. A Short-Time Fourier Transform (STFT) based first stage
2. A learned feature representation based second stage

This dual approach allows the model to leverage both spectral magnitude information and phase information for more effective noise suppression.

```mermaid
flowchart TD
    subgraph "DTLN Model Architecture"
        A["Audio Input"] --> B["First Stage (STFT-based)"]
        B --> C["Second Stage (Learned Transform)"]
        C --> D["Enhanced Audio Output"]
        
        subgraph "First Stage"
            B1["STFT"] --> B2["Magnitude Extraction"]
            B2 --> B3["Optional Normalization"]
            B3 --> B4["LSTM Network"]
            B4 --> B5["Mask Estimation"]
            B5 --> B6["Mask Application"]
            B6 --> B7["ISTFT"]
        end
        
        subgraph "Second Stage"
            C1["Learned Analysis (Conv1D)"] --> C2["Normalization"]
            C2 --> C3["LSTM Network"]
            C3 --> C4["Mask Estimation"]
            C4 --> C5["Mask Application"]
            C5 --> C6["Learned Synthesis (Conv1D)"]
        end
    end
```

Sources: [DTLN_model.py:322-366](), [README.md:12-13]()

## Core Components

The DTLN model consists of several key components that work together to process audio signals:

### Model Class

The `DTLN_model` class in [DTLN_model.py:123-582]() is the main class that defines the model architecture, training procedures, and conversion utilities. It contains methods for building the model, compiling it, training it, and converting it to different formats for deployment.

### Signal Transformation Layers

The model uses several helper layers for signal transformation:

1. **STFT Layer**: Converts time-domain signals to frequency domain using Short-Time Fourier Transform
2. **FFT Layer**: Performs real Fast Fourier Transform on individual frames
3. **IFFT Layer**: Converts frequency domain signals back to time domain
4. **Overlap-Add Layer**: Reconstructs continuous waveform from framed signals

```mermaid
flowchart LR
    A["Time Domain Input"] --> B["stftLayer/fftLayer"]
    B --> C["Magnitude"] & D["Phase"]
    C --> E["Processing"]
    E --> F["Processed Magnitude"]
    F & D --> G["ifftLayer"]
    G --> H["Time Domain Frames"]
    H --> I["overlapAddLayer"]
    I --> J["Time Domain Output"]
```

Sources: [DTLN_model.py:203-260]()

### Separation Kernels

The separation kernels are the core processing units of the DTLN model. They consist of:

1. **LSTM Layers**: Process sequential data and capture temporal dependencies
2. **Dropout Layers**: Provide regularization to prevent overfitting
3. **Dense Layer**: Generates the mask values
4. **Activation Layer**: Applies sigmoid activation to produce mask values between 0 and 1

The model uses two separation kernels, one for each stage of processing.

```mermaid
flowchart TD
    A["Input Features"] --> B["LSTM Layer 1"]
    B --> C["Dropout"]
    C --> D["LSTM Layer 2"]
    D --> E["Dense Layer"]
    E --> F["Activation (sigmoid)"]
    F --> G["Mask Output"]
```

Sources: [DTLN_model.py:264-320]()

### Instant Layer Normalization

The `InstantLayerNormalization` class implements channel-wise layer normalization, which helps stabilize the training process and makes the model more robust to input variations. This normalization is applied to both stages of the model.

```mermaid
flowchart LR
    A["Input Features"] --> B["Calculate Mean"]
    A --> C["Calculate Variance"]
    B & C --> D["Normalize"]
    D --> E["Scale (gamma)"]
    E --> F["Shift (beta)"]
    F --> G["Normalized Output"]
```

Sources: [DTLN_model.py:586-638]()

## Model Architecture Details

### Input and Output

- **Input**: Time-domain audio signal with shape `(batch_size, samples)`
- **Output**: Enhanced time-domain audio signal with the same shape

### First Stage (STFT-based)

1. The input audio is transformed to the frequency domain using STFT
2. Magnitude and phase information are extracted
3. Optionally, log magnitude is normalized using Instant Layer Normalization
4. A separation kernel processes the magnitude to estimate a mask
5. The mask is applied to the original magnitude
6. The modified magnitude and original phase are transformed back to time domain

### Second Stage (Learned Transform)

1. The output from the first stage is transformed using a learned analysis basis (Conv1D)
2. The transformed features are normalized using Instant Layer Normalization
3. A separation kernel processes these features to estimate a mask
4. The mask is applied to the transformed features
5. The masked features are transformed back to time domain using a learned synthesis basis (Conv1D)

```mermaid
flowchart TD
    subgraph "Model Building"
        A["time_dat (Input)"] --> B["stftLayer (Lambda)"]
        B --> C["mag, angle"]
        
        C --> D{"norm_stft?"}
        D -->|"Yes"| E["InstantLayerNormalization"]
        D -->|"No"| F["mag_norm = mag"]
        
        E & F --> G["seperation_kernel"]
        G --> H["mask_1"]
        
        H & C --> I["Multiply"]
        I --> J["estimated_mag"]
        
        J & C --> K["ifftLayer (Lambda)"]
        K --> L["estimated_frames_1"]
        
        L --> M["Conv1D (encoder)"]
        M --> N["encoded_frames"]
        
        N --> O["InstantLayerNormalization"]
        O --> P["seperation_kernel"]
        P --> Q["mask_2"]
        
        Q & N --> R["Multiply"]
        R --> S["estimated"]
        
        S --> T["Conv1D (decoder)"]
        T --> U["decoded_frames"]
        
        U --> V["overlapAddLayer (Lambda)"]
        V --> W["estimated_sig (Output)"]
    end
```

Sources: [DTLN_model.py:322-366]()

## Model Parameters

The DTLN model has several configurable parameters that affect its architecture and performance:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `fs` | 16000 | Sampling rate in Hz |
| `batchsize` | 32 | Batch size for training |
| `len_samples` | 15 | Length of audio snippets in seconds |
| `activation` | 'sigmoid' | Activation function for mask generation |
| `numUnits` | 128 | Number of units in LSTM layers |
| `numLayer` | 2 | Number of LSTM layers in each separation kernel |
| `blockLen` | 512 | Block length for STFT in samples |
| `block_shift` | 128 | Block shift for STFT in samples |
| `dropout` | 0.25 | Dropout rate for regularization |
| `lr` | 1e-3 | Learning rate for Adam optimizer |
| `max_epochs` | 200 | Maximum number of training epochs |
| `encoder_size` | 256 | Size of the learned feature representation |

Sources: [DTLN_model.py:133-150]()

## Stateful Model for Real-Time Processing

For real-time processing, DTLN provides a stateful model variant that can process audio frame by frame while maintaining the LSTM states between frames. This is essential for continuous audio processing without artifacts at frame boundaries.

```mermaid
flowchart TD
    A["Audio Frame Input"] --> B["Process Frame"]
    B --> C["Enhanced Frame Output"]
    D["LSTM States"] --> B
    B --> E["Updated LSTM States"]
    E --> D
```

The stateful model is built using the `build_DTLN_model_stateful` method, which creates a model that takes a single frame of audio as input and produces a single enhanced frame as output.

Sources: [DTLN_model.py:368-404]()

## Model Variants

The DTLN model supports two main variants:

1. **Standard DTLN**: Uses raw magnitude spectrograms as input to the first separation kernel
2. **Normalized DTLN**: Applies log transformation and normalization to the magnitude spectrograms, making the model more robust to level variations

The normalized variant can be enabled by setting the `norm_stft` parameter to `True` when building the model.

Sources: [DTLN_model.py:322-366](), [README.md:92-93]()

## Model Conversion for Deployment

The DTLN model can be converted to different formats for deployment:

1. **SavedModel**: TensorFlow's format for deployment, created using the `create_saved_model` method
2. **TF-Lite**: Optimized for mobile and embedded devices, created using the `create_tf_lite_model` method
3. **ONNX**: Cross-platform format for deployment on various platforms

For TF-Lite and ONNX formats, the model is split into two separate models (one for each stage) due to limitations in handling complex numbers and LSTM states.

For more details on model deployment options, see [Model Deployment](#3).

Sources: [DTLN_model.py:417-517](), [README.md:139-151]()

## Training Process

The DTLN model is trained using the `train_model` method, which sets up data generators, callbacks, and training parameters. The training process uses:

1. **SNR Cost Function**: Optimizes the Signal-to-Noise Ratio
2. **Adam Optimizer**: With gradient clipping to prevent exploding gradients
3. **Callbacks**: For learning rate reduction, early stopping, and model checkpointing

For more information on training data preparation, see [Training Data Preparation](#5).

Sources: [DTLN_model.py:520-582](), [DTLN_model.py:163-195]()

## Performance Characteristics

The DTLN model achieves competitive performance in noise suppression while maintaining real-time capability:

- **PESQ**: 3.04 MOS (Mean Opinion Score)
- **STOI**: 94.76% (Short-Time Objective Intelligibility)
- **SI-SDR**: 16.34 dB (Scale-Invariant Signal-to-Distortion Ratio)

The model is designed to be lightweight, with less than one million parameters, making it suitable for deployment on resource-constrained devices like the Raspberry Pi.

Sources: [README.md:73-93]()

## Execution Time

The execution time of the DTLN model varies depending on the hardware and the model format:

| System | Processor | SavedModel | TF-lite | TF-lite quantized |
|--------|-----------|------------|---------|-------------------|
| Ubuntu 18.04 | Intel I5 6600k @ 3.5 GHz | 0.65 ms | 0.36 ms | 0.27 ms |
| Macbook Air mid 2012 | Intel I7 3667U @ 2.0 GHz | 1.4 ms | 0.6 ms | 0.4 ms |
| Raspberry Pi 3 B+ | ARM Cortex A53 @ 1.4 GHz | 15.54 ms | 9.6 ms | 2.2 ms |

For real-time capability, the execution time must be below 8 ms (the block shift).

Sources: [README.md:99-108]()

---

