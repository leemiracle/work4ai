<!-- source: DeepWiki mcp.deepwiki.com · repo deezer/spleeter · page 3 Technical Implementation · fetched 2026-12-09 -->

# Technical Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spleeter/model/__init__.py](spleeter/model/__init__.py)
- [spleeter/model/functions/__init__.py](spleeter/model/functions/__init__.py)
- [spleeter/model/functions/blstm.py](spleeter/model/functions/blstm.py)
- [spleeter/model/functions/unet.py](spleeter/model/functions/unet.py)
- [spleeter/utils/tensor.py](spleeter/utils/tensor.py)

</details>



This document details the technical implementation of Spleeter's core audio separation system, focusing on how the library processes audio data and applies deep learning models to separate music into distinct instrument stems. We cover the audio processing pipeline, neural network architecture, and implementation details for prediction, evaluation, and training modes.

For installation and usage information, see [Installation and Setup](#1.1) and [Command Line Interface](#1.2).

## Audio Processing Pipeline

Spleeter implements a complete audio source separation pipeline that follows a series of transformations from raw audio to separated stems:

```mermaid
flowchart LR
    A["Input Waveform"] --> B["STFT"]
    B --> C["Spectrogram"]
    C --> D["Neural Network Model"]
    D --> E["Source Masks"]
    E --> F["Masked STFTs"]
    F --> G["Optional MWF"]
    G --> H["ISTFT"]
    F -.-> H
    H --> I["Output Waveforms"]
    
    subgraph "Tensor Processing"
        B
        C
        D
        E
        F
        G
        H
    end
```

The pipeline consists of these key steps:

1. **Short-Time Fourier Transform (STFT)**: Converts the time-domain waveform into a time-frequency representation.
2. **Spectrogram Computation**: Takes the magnitude of the STFT to create a spectrogram.
3. **Neural Network Processing**: Applies a model (U-Net or BLSTM) to estimate masks for each instrument.
4. **Mask Application**: Applies the estimated masks to the original STFT.
5. **Optional Wiener Filtering**: Can apply multi-channel Wiener filtering for refinement.
6. **Inverse STFT**: Converts the masked STFTs back to time-domain waveforms.

Sources: [spleeter/model/__init__.py:249-351](), [spleeter/model/__init__.py:119-151]()

### STFT and Spectrogram Generation

The STFT operation is implemented in the `_build_stft_feature` method of the `EstimatorSpecBuilder` class:

```mermaid
flowchart TD
    A["Input Waveform"] --> B["Zero Padding"]
    B --> C["STFT Computation\n(tf.signal.stft)"]
    C --> D["Transposition"]
    D --> E["Padding & Partitioning"]
    E --> F["Spectrogram\n(magnitude of STFT)"]
```

The code uses TensorFlow's `stft` function with Hann windows and appropriate padding to ensure consistent processing. The resulting spectrogram is partitioned into segments of a specific length using the `pad_and_partition` utility.

Sources: [spleeter/model/__init__.py:249-283](), [spleeter/utils/tensor.py:96-126]()

### Mask Generation and Application

Source separation is achieved through a masking approach:

```mermaid
flowchart LR
    A["Model Outputs"] --> B["Separation Exponent\nApplication"]
    B --> C["Mask Computation"]
    C --> D["Mask Extension"]
    D --> E["Mask Reshaping"]
    E --> F["Mask Application\n(to original STFT)"]
    F --> G["Masked STFTs"]
```

Masks are computed using the model outputs raised to a separation exponent and normalized to ensure they sum to one. The masks are then extended to match the full STFT frequency range and applied to the original STFT to obtain separate instrument STFTs.

Sources: [spleeter/model/__init__.py:425-464](), [spleeter/model/__init__.py:392-423]()

### Inverse STFT and Output Generation

The separation process is completed by converting the masked STFTs back to waveforms:

```mermaid
flowchart TD
    A["Masked STFTs"] --> B["Inverse STFT\n(tf.signal.inverse_stft)"]
    B --> C["Window Compensation"]
    C --> D["Transposition"]
    D --> E["Time Cropping"]
    E --> F["Output Waveforms"]
```

The inverse STFT operation uses the same parameters as the forward STFT to ensure consistency. A window compensation factor is applied to account for the overlap-add effects of the windowing function.

Sources: [spleeter/model/__init__.py:320-350](), [spleeter/model/__init__.py:466-504]()

## Neural Network Architecture

Spleeter implements two primary model architectures for source separation:

### U-Net Model

The main source separation model is a U-Net convolutional neural network:

```mermaid
flowchart TD
    Input["Input Spectrogram"] --> Encoder["Encoder Path\n(6 Conv2D layers)"]
    Encoder --> Bottleneck["Bottleneck"]
    Bottleneck --> Decoder["Decoder Path\n(6 Conv2DTranspose layers)"]
    Decoder --> Output["Output Masks"]
    
    subgraph "Skip Connections"
        Skip1["Concatenate\n(layer 1 & 6)"]
        Skip2["Concatenate\n(layer 2 & 5)"]
        Skip3["Concatenate\n(layer 3 & 4)"]
        Skip4["Concatenate\n(layer 4 & 3)"]
        Skip5["Concatenate\n(layer 5 & 2)"]
    end
    
    Encoder -.- Skip1 & Skip2 & Skip3 & Skip4 & Skip5
    Skip1 & Skip2 & Skip3 & Skip4 & Skip5 -.- Decoder
```

Key features of the U-Net implementation:
- Six convolutional layers in the encoder path (5×5 kernel, stride 2)
- Six transposed convolutional layers in the decoder path
- Skip connections between corresponding encoder and decoder layers
- BatchNormalization and activation functions (LeakyReLU, ReLU, or ELU)
- Final 4×4 convolutional layer with sigmoid activation

Sources: [spleeter/model/functions/unet.py:82-196]()

### BLSTM Model

An alternative model is a Bidirectional LSTM network:

```mermaid
flowchart TD
    Input["Input Spectrogram"] --> Flatten["TimeDistributed\n(Flatten)"]
    Flatten --> BLSTM1["Bidirectional LSTM\n(Layer 1)"]
    BLSTM1 --> BLSTM2["Bidirectional LSTM\n(Layer 2)"]
    BLSTM2 --> BLSTM3["Bidirectional LSTM\n(Layer 3)"]
    BLSTM3 --> Dense["TimeDistributed\n(Dense, ReLU)"]
    Dense --> Reshape["TimeDistributed\n(Reshape)"]
    Reshape --> Output["Output Spectrogram"]
```

The BLSTM model consists of:
- Three stacked bidirectional LSTM layers
- Each LSTM layer has a configurable number of units (default 250)
- TimeDistributed Dense layer with ReLU activation
- TimeDistributed Reshape to match the input spectrogram dimensions

Sources: [spleeter/model/functions/blstm.py:47-98]()

### Model Selection and Application

Models are dynamically selected and applied to the input spectrogram:

```mermaid
flowchart LR
    Input["Input Tensor"] --> GetModel["get_model_function()"]
    GetModel --> ModelFunc["Model Function\n(unet or blstm)"]
    ModelFunc --> Apply["apply()"]
    Apply --> ForEach["For each instrument"]
    ForEach --> Output["Output Dict\n{instrument_spectrogram: tensor}"]
```

The system uses a factory pattern to dynamically load and apply the appropriate model function based on the configuration. The default model is "unet.unet", but this can be configured via parameters.

Sources: [spleeter/model/__init__.py:27-48](), [spleeter/model/functions/__init__.py:19-48]()

## EstimatorSpec Building Process

The core of Spleeter's TensorFlow implementation is the `EstimatorSpecBuilder` class, which handles different modes of operation:

```mermaid
flowchart TD
    Features["Features\n(waveform or spectrogram)"] --> Builder["EstimatorSpecBuilder"]
    Builder --> Modes{"Mode?"}
    
    Modes -->|"PREDICT"| Predict["build_predict_model()"]
    Modes -->|"EVAL"| Eval["build_evaluation_model()"]
    Modes -->|"TRAIN"| Train["build_train_model()"]
    
    Predict --> PredictFlow["1. Build Model Outputs\n2. Generate Masks\n3. Apply Masks\n4. Convert to Waveform"]
    Eval --> EvalFlow["1. Build Model Outputs\n2. Compute Loss\n3. Build Metrics"]
    Train --> TrainFlow["1. Build Model Outputs\n2. Compute Loss\n3. Build Optimizer\n4. Create Train Op"]
    
    PredictFlow --> PredictSpec["EstimatorSpec(PREDICT)"]
    EvalFlow --> EvalSpec["EstimatorSpec(EVAL)"]
    TrainFlow --> TrainSpec["EstimatorSpec(TRAIN)"]
```

### Prediction Mode

In prediction mode, the builder:
1. Takes a waveform input
2. Performs STFT to create a spectrogram
3. Applies the neural network to generate masks
4. Applies masks to the STFT
5. Optionally applies Multi-channel Wiener Filtering
6. Performs inverse STFT to get output waveforms

Sources: [spleeter/model/__init__.py:512-526](), [spleeter/model/__init__.py:465-511]()

### Evaluation Mode

In evaluation mode, the builder:
1. Takes a spectrogram input
2. Applies the neural network to estimate source spectrograms
3. Computes loss between estimated and ground truth spectrograms
4. Builds evaluation metrics

Sources: [spleeter/model/__init__.py:528-547](), [spleeter/model/__init__.py:184-218]()

### Training Mode

In training mode, the builder:
1. Takes a spectrogram input
2. Applies the neural network to estimate source spectrograms
3. Computes loss between estimated and ground truth spectrograms
4. Creates an optimizer and training operation

Sources: [spleeter/model/__init__.py:549-574](), [spleeter/model/__init__.py:220-235]()

## Tensor Utilities

Spleeter includes several tensor utility functions to support the audio processing pipeline:

### Padding and Reshaping

Two key utilities handle tensor manipulation for spectrograms:

```mermaid
flowchart LR
    subgraph "pad_and_partition"
        A1["Input Tensor"] --> B1["Calculate Padding Size"]
        B1 --> C1["Pad Tensor"]
        C1 --> D1["Reshape to Segments"]
        D1 --> E1["Output Partitioned Tensor"]
    end
    
    subgraph "pad_and_reshape"
        A2["Input Spectrogram"] --> B2["Create Extension Row"]
        B2 --> C2["Tile to Match Size"]
        C2 --> D2["Concatenate with Input"]
        D2 --> E2["Reshape"]
        E2 --> F2["Output Reshaped Tensor"]
    end
```

These utilities ensure that tensors have appropriate dimensions for processing by the neural networks and for reconstruction after separation.

Sources: [spleeter/utils/tensor.py:96-138]()

## Implementation Considerations

### Multi-channel Wiener Filtering

An optional post-processing step using Multi-channel Wiener Filtering (MWF) can be applied:

```mermaid
flowchart LR
    A["Model Outputs"] --> B["Stack Outputs"]
    B --> C["TF-to-NumPy Conversion"]
    C --> D["Norbert Wiener Function"]
    D --> E["NumPy-to-TF Conversion"]
    E --> F["Inverse STFT"]
    F --> G["Output Waveforms"]
```

This implementation uses the external `norbert` library to perform Wiener filtering, which requires conversion between TensorFlow tensors and NumPy arrays.

Sources: [spleeter/model/__init__.py:352-390]()

### Model Function Dynamics

The model function selection system uses Python's dynamic import capabilities:

```mermaid
flowchart TD
    ModelType["Model Type\n(e.g., 'unet.unet')"] --> Split["Split Path"]
    Split --> ModulePath["Module Path\n(e.g., 'unet')"]
    Split --> FunctionName["Function Name\n(e.g., 'unet')"]
    ModulePath --> Import["Import Module"]
    FunctionName --> GetAttr["Get Function Attribute"]
    Import --> GetAttr
    GetAttr --> ModelFunction["Return Model Function"]
```

This allows for flexible model selection without hardcoding dependencies.

Sources: [spleeter/model/__init__.py:27-48]()

## Summary

Spleeter's technical implementation centers around a TensorFlow-based audio processing pipeline that converts audio waveforms to spectrograms, applies deep learning models to generate separation masks, and reconstructs individual instrument stems. The system supports two primary model architectures (U-Net and BLSTM) and can operate in three modes (prediction, evaluation, and training).

The `EstimatorSpecBuilder` class serves as the central orchestrator, managing the different phases of the separation process based on the operational mode. Utility functions for tensor manipulation support the pipeline by ensuring proper data formatting and transformation.

---

