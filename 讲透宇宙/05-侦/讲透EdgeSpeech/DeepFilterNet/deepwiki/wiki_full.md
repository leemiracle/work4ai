# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DeepFilterNet/README.md](DeepFilterNet/README.md)
- [DeepFilterNet/pyproject.toml](DeepFilterNet/pyproject.toml)
- [README.md](README.md)
- [libDF/Cargo.toml](libDF/Cargo.toml)
- [scripts/external_usage.py](scripts/external_usage.py)

</details>



## Purpose and Scope

DeepFilterNet is a low complexity speech enhancement framework designed for full-band audio (48kHz). It provides noise suppression capabilities through a technique called deep filtering, which combines traditional audio processing with deep learning. The codebase uses a hybrid approach with performance-critical components implemented in Rust and research/training components in Python.

This document provides a high-level overview of the DeepFilterNet system architecture, components, and capabilities. For details about specific subsystems, refer to their dedicated wiki pages (e.g., [System Architecture](#2), [Data Processing System](#3), or [Neural Network Models](#4)).

Sources: [README.md:1-6](), [libDF/Cargo.toml:4-6](), [DeepFilterNet/pyproject.toml:1-5]()

## System Architecture Overview

DeepFilterNet combines Rust and Python components to achieve both high performance and research flexibility. The core audio processing and real-time inference are implemented in Rust, while model definition, training, and experimentation leverage Python's deep learning ecosystem.

### System Components Diagram

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI_Rust["deep-filter\n(Rust CLI)"]
        CLI_Python["deepFilter\n(Python CLI)"]
        LADSPA["LADSPA Plugin\n(Real-time Audio)"]
        PyAPI["Python API\n(init_df, enhance)"]
    end
    
    subgraph "Deep Learning Core"
        Models["Pre-trained Models\n(DFN, DFN2, DFN3)"]
        DfNet["DfNet\n(PyTorch Models)"]
        Loss["Loss Functions"]
        Training["Training Loop"]
    end
    
    subgraph "Rust Core (libDF)"
        CoreEngine["Audio Enhancement Engine"]
        Transform["Audio Transforms\n(STFT/ISTFT)"]
        DfTract["DfTract\n(ONNX Inference)"]
        Dataset["Dataset Handling"]
    end
    
    subgraph "Python Bindings"
        PyDF["DeepFilterLib\n(pyDF)"]
        PyDFdata["DeepFilterDataLoader\n(pyDF-data)"]
    end
    
    CLI_Rust --> CoreEngine
    CLI_Python --> PyAPI
    LADSPA --> DfTract
    PyAPI --> DfNet
    PyAPI --> PyDF
    
    DfNet --> Models
    Training --> DfNet
    Training --> Loss
    Training --> PyDFdata
    
    PyDF --> CoreEngine
    PyDF --> Transform
    PyDFdata --> Dataset
    
    DfTract --> Models
    CoreEngine --> Transform
    CoreEngine --> DfTract
```

Sources: [README.md:74-83](), [libDF/Cargo.toml:1-31](), [DeepFilterNet/pyproject.toml:1-47]()

### Key Components

The repository is structured around the following main components:

| Component | Description | Implementation |
|-----------|-------------|----------------|
| `libDF` | Core audio processing library providing data loading, augmentation, and STFT/ISTFT transformations | Rust |
| `DeepFilterNet` | Model definitions, training, evaluation code and pretrained models | Python |
| `pyDF` | Python bindings for the libDF audio processing functionality | Rust/Python |
| `pyDF-data` | Python bindings for dataset handling and data loading | Rust/Python |
| `ladspa` | LADSPA plugin for real-time noise suppression in audio applications | Rust |

Sources: [README.md:74-83](), [libDF/Cargo.toml:12-30]()

## Audio Processing Pipeline

DeepFilterNet processes audio through several stages to enhance speech by removing noise. The following diagram illustrates the end-to-end processing pipeline:

### Audio Enhancement Flow

```mermaid
flowchart LR
    subgraph "Input"
        AudioIn["Noisy Audio"]
    end
    
    subgraph "Processing Pipeline"
        STFT["STFT Analysis"]
        Features["Feature Extraction\n(ERB, Spectral)"]
        ModelProc["Model Processing\n(Encoder, Mask, DF)"]
        Enhance["Apply Enhancement\n(Mask + DF Coeffs)"]
        ISTFT["ISTFT Synthesis"]
    end
    
    subgraph "Output"
        AudioOut["Enhanced Audio"]
    end
    
    AudioIn --> STFT
    STFT --> Features
    Features --> ModelProc
    ModelProc --> Enhance
    STFT --> Enhance
    Enhance --> ISTFT
    ISTFT --> AudioOut
```

Sources: [README.md:3-4](), [libDF/Cargo.toml:35-36]()

## Model Versions

DeepFilterNet has evolved through several versions, each with specific improvements:

| Version | Key Features | Papers | Year |
|---------|-------------|--------|------|
| DeepFilterNet | Original model for full-band audio (48kHz) speech enhancement | ICASSP 2022 | 2022 |
| DeepFilterNet2 | Optimized for real-time performance on embedded devices | IWAENC 2022 | 2022 |
| DeepFilterNet3 | Perceptually motivated improvements | INTERSPEECH | 2023 |
| Multi-Frame Filtering | Extended for hearing aid applications | INTERSPEECH | 2023 |

Sources: [README.md:17-39](), [README.md:278-321]()

## Usage Options

DeepFilterNet can be used in multiple ways depending on your requirements:

### Deployment Options

```mermaid
graph TD
    subgraph "Deployment Methods"
        RustCLI["deep-filter\n(Rust CLI)"]
        PythonCLI["deepFilter\n(Python CLI)"]
        PyAPI["Python API\n(init_df, enhance)"]
        LADSPA["LADSPA Plugin\n(Real-time)"]
    end
    
    subgraph "Target Use Cases"
        Batch["Batch Processing"]
        RealTime["Real-time Processing"]
        Integration["Application Integration"]
        Research["Research & Development"]
    end
    
    RustCLI --> Batch
    RustCLI --> RealTime
    PythonCLI --> Batch
    PyAPI --> Integration
    PyAPI --> Research
    LADSPA --> RealTime
```

Sources: [README.md:42-73](), [scripts/external_usage.py:1-17]()

### Command Line

For simple audio file processing, the command-line interfaces provide straightforward access:

- **Rust CLI** (`deep-filter`): Compiled binary for high-performance processing
- **Python CLI** (`deepFilter`): Access through Python with more configuration options

### Python API

For integration into Python applications, a simple API is available:

```python
from df import enhance, init_df

# Load default model
model, df_state, _ = init_df()
# Process audio
enhanced_audio = enhance(model, df_state, noisy_audio)
```

Sources: [scripts/external_usage.py:1-17](), [README.md:166-173]()

### LADSPA Plugin

For real-time audio processing in Linux audio systems, DeepFilterNet provides a LADSPA plugin that can be integrated with PipeWire or other audio frameworks to create a virtual noise-suppressing microphone.

Sources: [README.md:6](), [README.md:27-28]()

## Technical Requirements

DeepFilterNet supports multiple platforms:

- **Operating Systems**: Linux, macOS, Windows
- **Training**: Primarily tested on Linux
- **Python Version**: 3.8 or higher
- **Rust Version**: 1.70 or higher

Sources: [libDF/Cargo.toml:10](), [DeepFilterNet/pyproject.toml:27](), [README.md:76]()

## License

DeepFilterNet is dual-licensed under either:
- MIT License
- Apache License, Version 2.0

Users can choose which license they prefer for their use case.

Sources: [README.md:323-332](), [libDF/Cargo.toml:8]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DeepFilterNet/df/config.py](DeepFilterNet/df/config.py)
- [DeepFilterNet/df/deepfilternet2.py](DeepFilterNet/df/deepfilternet2.py)
- [DeepFilterNet/df/deepfilternet3.py](DeepFilterNet/df/deepfilternet3.py)
- [DeepFilterNet/df/lr.py](DeepFilterNet/df/lr.py)
- [DeepFilterNet/df/modules.py](DeepFilterNet/df/modules.py)
- [DeepFilterNet/df/multiframe.py](DeepFilterNet/df/multiframe.py)
- [ladspa/src/lib.rs](ladspa/src/lib.rs)
- [libDF/src/bin/enhance_wav.rs](libDF/src/bin/enhance_wav.rs)
- [libDF/src/capi.rs](libDF/src/capi.rs)
- [libDF/src/lib.rs](libDF/src/lib.rs)
- [libDF/src/tract.rs](libDF/src/tract.rs)

</details>



This document explains the overall architecture of DeepFilterNet, a hybrid speech enhancement system combining Rust and Python components. It provides an in-depth overview of how the various components interact, the audio processing pipeline, and the neural network architecture. For information about specific deployment options, see [Deployment Options](#7), and for details on the data processing system, see [Data Processing System](#3).

## System Overview

DeepFilterNet is designed with a hybrid architecture that leverages both the performance benefits of Rust and the flexibility of Python for deep learning. The system processes noisy audio in a series of transformations to produce enhanced speech output.

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI_Rust["deep-filter CLI\n(Rust)"]
        CLI_Python["deepFilter CLI\n(Python)"]
        LADSPA["LADSPA Plugin\n(Real-time Audio)"]
        PyAPI["Python API\n(init_df, enhance)"]
    end
    
    subgraph "Core Processing"
        LibDF["libDF\n(Rust Core Library)"]
        PyDF["Python Bindings\n(pyDF)"]
        DFTract["DfTract\n(ONNX Inference Engine)"]
    end
    
    subgraph "Neural Network Models"
        Models["Pre-trained Models\n(DFN, DFN2, DFN3)"]
        DfNet["DfNet\n(PyTorch Models)"]
    end
    
    CLI_Rust --> LibDF
    CLI_Python --> PyAPI
    LADSPA --> DFTract
    PyAPI --> PyDF
    
    PyDF --> LibDF
    LibDF --> DFTract
    DFTract --> Models
```

Sources:
- [libDF/src/tract.rs:1-713]()
- [ladspa/src/lib.rs:1-180]()
- [DeepFilterNet/df/deepfilternet2.py:1-50]()
- [DeepFilterNet/df/deepfilternet3.py:1-50]()

## Architecture Components

The DeepFilterNet system consists of several key components that work together to process and enhance audio:

### 1. Rust Core (libDF)

The performance-critical components are implemented in Rust for efficiency:

- **DFState**: Handles audio processing state, including STFT/ISTFT transformations
- **DfTract**: ONNX inference engine for model execution
- **RuntimeParams**: Configuration parameters for processing

```mermaid
classDiagram
    class DFState {
        +sr: usize
        +frame_size: usize
        +window_size: usize
        +freq_size: usize
        +analysis(input, output)
        +synthesis(input, output)
        +apply_mask(output, gains)
    }
    
    class DfTract {
        +enc: TractModel
        +erb_dec: TractModel
        +df_dec: TractModel
        +lookahead: usize
        +process(noisy, enh)
        +process_raw()
    }
    
    class RuntimeParams {
        +n_ch: usize
        +post_filter: bool
        +atten_lim_db: f32
        +min_db_thresh: f32
        +max_db_erb_thresh: f32
        +max_db_df_thresh: f32
    }
    
    DfTract --> DFState
    DfTract --> RuntimeParams
```

Sources:
- [libDF/src/lib.rs:49-146]()
- [libDF/src/tract.rs:21-148]()
- [libDF/src/tract.rs:194-221]()

### 2. Python Models

The neural network models and training logic are implemented in Python using PyTorch:

- **DfNet**: Main neural network model architecture
- **Encoder**: Processes input features to extract embeddings
- **ErbDecoder**: Estimates masks for spectral enhancement
- **DfDecoder**: Estimates deep filtering coefficients

```mermaid
classDiagram
    class DfNet {
        +erb_fb: Tensor
        +erb_inv_fb: Tensor
        +enc: Encoder
        +erb_dec: ErbDecoder
        +df_dec: DfDecoder
        +mask: Mask
        +forward(spec, feat_erb, feat_spec)
    }
    
    class Encoder {
        +erb_conv0: Conv2dNormAct
        +erb_conv1: Conv2dNormAct
        +erb_conv2: Conv2dNormAct
        +df_conv0: Conv2dNormAct
        +emb_gru: SqueezedGRU
        +forward(feat_erb, feat_spec)
    }
    
    class ErbDecoder {
        +emb_gru: SqueezedGRU
        +convt3: ConvTranspose2dNormAct
        +convt2: ConvTranspose2dNormAct
        +convt1: ConvTranspose2dNormAct
        +forward(emb, e3, e2, e1, e0)
    }
    
    class DfDecoder {
        +df_gru: SqueezedGRU
        +df_convp: Conv2dNormAct
        +df_out: Module
        +forward(emb, c0)
    }
    
    DfNet --> Encoder
    DfNet --> ErbDecoder
    DfNet --> DfDecoder
```

Sources:
- [DeepFilterNet/df/deepfilternet3.py:334-399]()
- [DeepFilterNet/df/deepfilternet3.py:100-185]()
- [DeepFilterNet/df/deepfilternet3.py:188-254]()
- [DeepFilterNet/df/deepfilternet3.py:278-331]()

### 3. Integration Layer

The integration between Rust and Python is handled through:

- **PyDF**: Python bindings for the Rust core
- **DFParams**: Configuration parameters and model loading
- **Model Export/Import**: ONNX format for cross-language model sharing

```mermaid
graph TD
    subgraph "Python Training"
        PyTorch["PyTorch Models"]
        Train["Training Loop"]
    end
    
    subgraph "ONNX Export"
        Export["Model Export"]
        ONNXModels["ONNX Models\n(enc.onnx, erb_dec.onnx, df_dec.onnx)"]
    end
    
    subgraph "Rust Inference"
        DfParams["DfParams\n(Model Loading)"]
        TractInference["Tract ONNX Runtime"]
    end
    
    PyTorch --> Train
    Train --> Export
    Export --> ONNXModels
    ONNXModels --> DfParams
    DfParams --> TractInference
```

Sources:
- [libDF/src/tract.rs:21-92]()
- [DeepFilterNet/df/config.py:12-39]()

## Signal Processing Pipeline

The DeepFilterNet audio processing pipeline consists of several stages that transform the noisy audio into enhanced speech:

```mermaid
flowchart LR
    subgraph "Input Processing"
        Audio["Noisy Audio"]
        STFT["STFT Analysis"]
        Features["Feature Extraction\n(ERB & Complex)"]
    end
    
    subgraph "Neural Network"
        Encoder["Encoder\n(Conv+GRU)"]
        ERBdec["ERB Decoder\n(Mask Estimation)"]
        DFdec["DF Decoder\n(Coefficients)"]
    end
    
    subgraph "Enhancement"
        Mask["Mask Application"]
        DF["Deep Filtering"]
        ISTFT["ISTFT Synthesis"]
    end
    
    Audio --> STFT
    STFT --> Features
    Features --> Encoder
    
    Encoder --> ERBdec
    Encoder --> DFdec
    ERBdec --> Mask
    DFdec --> DF
    
    STFT --> Mask
    Mask --> DF
    DF --> ISTFT
    ISTFT --> Enhanced["Enhanced Audio"]
```

Sources:
- [libDF/src/lib.rs:350-399]()
- [libDF/src/tract.rs:507-641]()
- [libDF/src/bin/enhance_wav.rs:156-165]()

### Feature Extraction and Processing

The feature extraction process in DeepFilterNet involves multiple specialized transformations:

1. **STFT Analysis**: Convert time-domain audio to frequency-domain spectrogram
2. **ERB Feature Extraction**: Create perceptually-relevant features using Equivalent Rectangular Bandwidth filters
3. **Complex Feature Normalization**: Normalize complex spectrum for better learning

```mermaid
flowchart TD
    STFT["STFT\n(frame_analysis)"] --> Spec["Complex Spectrogram"]
    
    Spec --> ERB["ERB Features\n(feat_erb)"]
    Spec --> Complex["Complex Features\n(feat_cplx)"]
    
    ERB --> Normalize1["Mean Normalization\n(band_mean_norm_erb)"]
    Complex --> Normalize2["Unit Normalization\n(band_unit_norm)"]
    
    Normalize1 --> Models["Neural Network\nProcessing"]
    Normalize2 --> Models
```

Sources:
- [libDF/src/lib.rs:166-226]()
- [libDF/src/tract.rs:442-458]()

## Neural Network Architecture

The neural network architecture in DeepFilterNet consists of multiple components working together to enhance speech:

```mermaid
flowchart TD
    subgraph "Input Features"
        Spec["Spectrogram"]
        ERBfeat["ERB Features"]
        SpecFeat["Complex Features"]
    end
    
    subgraph "Encoder"
        ERBconv["ERB Convolutions"]
        DFconv["DF Convolutions"]
        EmbGRU["Embedding GRU"]
        LSNR["Local SNR Estimator"]
    end
    
    subgraph "Decoders"
        ERBdec["ERB Decoder"]
        DFdec["DF Decoder"]
    end
    
    subgraph "Enhancement"
        MaskOp["Mask Operation"]
        DFOp["Deep Filtering Operation"]
    end
    
    ERBfeat --> ERBconv
    SpecFeat --> DFconv
    
    ERBconv --> EmbGRU
    DFconv --> EmbGRU
    EmbGRU --> LSNR
    
    EmbGRU --> ERBdec
    EmbGRU --> DFdec
    DFconv --> DFdec
    
    ERBdec --> MaskOp
    DFdec --> DFOp
    Spec --> MaskOp
    MaskOp --> DFOp
    
    DFOp --> Output["Enhanced Spectrogram"]
```

Sources:
- [DeepFilterNet/df/deepfilternet3.py:166-185]()
- [DeepFilterNet/df/deepfilternet3.py:245-254]()
- [DeepFilterNet/df/deepfilternet3.py:324-331]()
- [DeepFilterNet/df/deepfilternet3.py:395-405]()

### Model Components and Information Flow

The neural network model architecture handles feature processing, mask estimation, and coefficient generation:

```mermaid
classDiagram
    class Encoder {
        +erb_conv0, erb_conv1, erb_conv2
        +df_conv0, df_conv1
        +emb_gru
        +lsnr_fc
    }
    
    class ErbDecoder {
        +emb_gru
        +convt3, convt2, convt1
        +conv0_out
    }
    
    class DfDecoder {
        +df_gru
        +df_convp
        +df_out
    }
    
    class Mask {
        +erb_inv_fb
        +forward(spec, mask)
    }
    
    class DF {
        +forward(spec, coefs)
    }
    
    Encoder --> ErbDecoder: embeddings
    Encoder --> DfDecoder: embeddings
    ErbDecoder --> Mask: mask
    DfDecoder --> DF: coefficients
    Mask --> DF: masked spectrum
```

Sources:
- [DeepFilterNet/df/deepfilternet3.py:100-185]()
- [DeepFilterNet/df/deepfilternet3.py:188-254]()
- [DeepFilterNet/df/deepfilternet3.py:278-331]()
- [DeepFilterNet/df/modules.py:226-269]()
- [DeepFilterNet/df/multiframe.py:160-181]()

## Inference Engine (DfTract)

The inference engine in DeepFilterNet uses Tract (a Rust ONNX runtime) to run the neural network models efficiently:

```mermaid
flowchart TD
    subgraph "DfTract"
        Init["init(df_params, runtime_params)"]
        
        subgraph "Models"
            enc["Encoder Model"]
            erb_dec["ERB Decoder Model"]
            df_dec["DF Decoder Model"]
        end
        
        ProcessRaw["process_raw()"]
        Process["process(noisy, enh)"]
        ApplyStages["apply_stages(lsnr)"]
    end
    
    subgraph "Input/Output"
        Noisy["Noisy Audio"]
        Enh["Enhanced Audio"]
    end
    
    Init --> enc
    Init --> erb_dec
    Init --> df_dec
    
    Noisy --> Process
    Process --> ProcessRaw
    ProcessRaw --> ApplyStages
    Process --> Enh
```

Sources:
- [libDF/src/tract.rs:241-371]()
- [libDF/src/tract.rs:441-506]()
- [libDF/src/tract.rs:507-641]()
- [libDF/src/tract.rs:647-671]()

### Adaptive Processing Based on Local SNR

A key feature of DeepFilterNet is its ability to adapt processing based on the estimated local signal-to-noise ratio (LSNR):

```mermaid
flowchart TD
    LSNR["Local SNR Estimate"]
    
    LSNR -->|"< min_db_thresh"| ZeroMask["Apply Zero Mask\n(No Speech)"]
    LSNR -->|"> max_db_erb_thresh"| NoProc["Skip Processing\n(Clean Speech)"]
    LSNR -->|"> max_db_df_thresh\nbut < max_db_erb_thresh"| MaskOnly["Apply Mask Only\n(Slight Noise)"]
    LSNR -->|"Between thresholds"| FullProc["Apply Mask + DF\n(Noisy Speech)"]
    
    ZeroMask --> Out["Output Audio"]
    NoProc --> Out
    MaskOnly --> Out
    FullProc --> Out
```

Sources:
- [libDF/src/tract.rs:647-671]()

## LADSPA Plugin for Real-time Processing

The LADSPA plugin provides real-time audio processing capabilities using a worker thread architecture:

```mermaid
flowchart TD
    subgraph "LADSPA Plugin"
        Init["Initialize Plugin"]
        WorkerThread["Worker Thread"]
        ProcessFrame["Process Frame"]
        AudioBuffers["Audio Buffers"]
        ControlChannel["Control Channel"]
    end
    
    subgraph "Audio Host"
        Host["Audio Host (DAW/App)"]
        ControlGUI["Control Parameters"]
    end
    
    Host --> Init
    Init --> WorkerThread
    Init --> AudioBuffers
    Init --> ControlChannel
    
    Host -->|"Audio Data"| AudioBuffers
    ControlGUI -->|"Parameters"| ControlChannel
    
    AudioBuffers -->|"Input"| WorkerThread
    WorkerThread -->|"Output"| AudioBuffers
    ControlChannel --> WorkerThread
    
    AudioBuffers --> Host
```

Sources:
- [ladspa/src/lib.rs:50-255]()
- [ladspa/src/lib.rs:106-170]()
- [ladspa/src/lib.rs:336-489]()

## Performance Optimizations

DeepFilterNet implements several performance optimizations to enable real-time processing:

1. **SNR-based Processing**: Skip unnecessary computations based on local SNR estimates
2. **Adaptive Buffer Sizes**: Adjust processing delay based on computational load
3. **Rust Implementation**: Critical audio processing in compiled Rust code
4. **ONNX Runtime**: Optimized model inference with Tract
5. **Multi-threading**: Separate audio processing from the main thread in LADSPA

Sources:
- [libDF/src/tract.rs:647-671]()
- [ladspa/src/lib.rs:431-487]()

## Configuration Parameters

The DeepFilterNet system is highly configurable through various parameters:

| Parameter Category | Key Parameters | Description |
|-------------------|----------------|-------------|
| Audio Processing  | `sr`, `fft_size`, `hop_size` | Sample rate and STFT parameters |
| Feature Extraction| `nb_erb`, `nb_df`, `min_nb_freqs` | ERB and DF feature configuration |
| Neural Network    | `conv_ch`, `emb_hidden_dim`, `df_hidden_dim` | Model architecture parameters |
| Runtime Control   | `atten_lim_db`, `post_filter_beta` | Real-time processing control |
| Thresholds        | `min_db_thresh`, `max_db_erb_thresh`, `max_db_df_thresh` | SNR-based processing thresholds |

Sources:
- [DeepFilterNet/df/config.py:12-39]()
- [libDF/src/tract.rs:117-147]()

## Summary

DeepFilterNet's architecture combines the strengths of both Rust and Python:

1. **Hybrid Architecture**: The system leverages Python's flexibility for model development and Rust's performance for audio processing.

2. **Adaptive Processing**: The model adapts its processing strategy based on the estimated local SNR.

3. **Modular Design**: Clear separation between the audio processing core, neural network models, and user interfaces.

4. **Deployment Flexibility**: Multiple interfaces including CLI tools, a LADSPA plugin, and a Python API.

5. **Optimized for Performance**: Various optimizations to enable real-time processing with minimal latency.

The architecture enables DeepFilterNet to be both a powerful research platform and a practical tool for real-world speech enhancement applications.

---

# Page: Rust Core Components

# Rust Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [demo/Cargo.toml](demo/Cargo.toml)
- [ladspa/src/lib.rs](ladspa/src/lib.rs)
- [libDF/Cargo.toml](libDF/Cargo.toml)
- [libDF/src/bin/enhance_wav.rs](libDF/src/bin/enhance_wav.rs)
- [libDF/src/capi.rs](libDF/src/capi.rs)
- [libDF/src/lib.rs](libDF/src/lib.rs)
- [libDF/src/tract.rs](libDF/src/tract.rs)

</details>



This page details the core Rust components that form the high-performance foundation of DeepFilterNet. These components provide the critical audio processing functionality, neural network inference, and platform integration capabilities. For information about the Python integration layer that builds upon these Rust components, see [Python Integration Layer](#2.2).

## Core Architecture

```mermaid
graph TD
    subgraph "Core Library (libDF)"
        DFState["DFState"]
        DfTract["DfTract"]
        DfParams["DfParams"]
        RuntimeParams["RuntimeParams"]
        AudioTransforms["Audio Transforms"]
        
        DfTract --> |uses| DFState
        DfTract --> |loads models from| DfParams
        DfTract --> |configured by| RuntimeParams
        DFState --> |performs| AudioTransforms
    end
    
    subgraph "Interfaces"
        CLI["deep-filter CLI"]
        LADSPA["LADSPA Plugin"]
        CAPI["C API"]
        Wasm["WebAssembly"]
    end
    
    subgraph "External"
        Tract["tract-onnx"]
        RealFFT["realfft"]
        RustFFT["rustfft"]
        NdArray["ndarray"]
    end
    
    CLI --> DfTract
    LADSPA --> DfTract
    CAPI --> DfTract
    Wasm --> DfTract
    
    DfTract --> Tract
    DFState --> RealFFT
    RealFFT --> RustFFT
    DfTract --> NdArray
    DFState --> NdArray
```

Sources: [libDF/src/lib.rs:34-100](). [libDF/src/tract.rs:18-74](). [libDF/Cargo.toml:1-166]().

## Key Components Overview

The Rust core consists of several primary components that work together to perform speech enhancement:

| Component | Purpose | Source File |
|-----------|---------|-------------|
| `DFState` | Core audio processing state and operations | lib.rs |
| `DfTract` | ONNX model loading and inference | tract.rs |
| `DfParams` | Model loading and configuration | tract.rs |
| `RuntimeParams` | Runtime configuration parameters | tract.rs |
| CLI Tool | Command-line interface for batch processing | enhance_wav.rs |
| LADSPA Plugin | Real-time audio processing plugin | ladspa/lib.rs |

## Audio Processing Engine

The audio processing engine is centered around the `DFState` struct, which manages the state and operations for transforming audio between time and frequency domains.

```mermaid
graph TD
    subgraph "DFState Core Functions"
        analysis["frame_analysis()"]
        synthesis["frame_synthesis()"]
        erb["feat_erb()"]
        cplx["feat_cplx()"]
        mask["apply_mask()"]
    end

    subgraph "Audio Processing Flow"
        TimeSignal["Time Domain Signal"]
        Spectrum["Frequency Domain Spectrum"]
        ERBFeatures["ERB Features"]
        ComplexFeatures["Complex Features"]
        MaskedSpectrum["Masked Spectrum"]
        EnhancedSignal["Enhanced Time Signal"]
    end

    TimeSignal --> |"DFState.analysis()"| Spectrum
    Spectrum --> |"DFState.feat_erb()"| ERBFeatures
    Spectrum --> |"DFState.feat_cplx()"| ComplexFeatures
    Spectrum --> |"DFState.apply_mask()"| MaskedSpectrum
    MaskedSpectrum --> |"DFState.synthesis()"| EnhancedSignal

    analysis --> |"Uses realfft"| Spectrum
    erb --> |"Applies ERB filterbank"| ERBFeatures
    cplx --> |"Computes complex features"| ComplexFeatures
    mask --> |"Applies gain mask"| MaskedSpectrum
    synthesis --> |"Uses realfft"| EnhancedSignal
```

Sources: [libDF/src/lib.rs:49-177](). [libDF/src/lib.rs:206-226]().

### Audio Transformation

`DFState` handles the transformation between time and frequency domains using the Short-Time Fourier Transform (STFT) and its inverse (ISTFT). Key implementation details include:

- FFT operations using `realfft` and `rustfft` libraries
- Vorbis window implementation for improved spectral analysis
- Efficient buffer management for overlapping frames
- ERB (Equivalent Rectangular Bandwidth) filterbank implementation for psychoacoustic-based processing

The audio transformation process follows these steps:

1. Frame analysis: Convert time-domain frames to frequency domain spectra
2. Feature extraction: Compute ERB and complex spectral features
3. Apply enhancement: Apply masks and deep filtering to the spectrum
4. Frame synthesis: Convert processed spectrum back to time domain

Sources: [libDF/src/lib.rs:350-443](). [libDF/src/lib.rs:42-48]().

## ONNX Model Inference

The `DfTract` struct provides the neural network inference capabilities, integrating with the `tract-onnx` library to run the pre-trained models.

```mermaid
graph LR
    subgraph "DfTract Components"
        ModelLoader["DfParams"]
        Encoder["Encoder Model"]
        ERBDecoder["ERB Decoder Model"]
        DFDecoder["DF Decoder Model"]
        ERBBuf["ERB Features Buffer"]
        ComplexBuf["Complex Features Buffer"]
        SpecBuf["Spectrogram Buffer"]
    end

    subgraph "Processing Flow"
        InputSpectrum["Input Spectrum"]
        Features["Extracted Features"]
        Embedding["Encoder Embedding"]
        Mask["ERB Gain Mask"]
        DFCoefs["DF Coefficients"]
        EnhancedSpectrum["Enhanced Spectrum"]
    end

    ModelLoader --> |"loads"| Encoder
    ModelLoader --> |"loads"| ERBDecoder
    ModelLoader --> |"loads"| DFDecoder
    
    InputSpectrum --> |"feature extraction"| Features
    Features --> |"through encoder"| Embedding
    Embedding --> |"through ERB decoder"| Mask
    Embedding --> |"through DF decoder"| DFCoefs
    Mask --> |"mask application"| EnhancedSpectrum
    DFCoefs --> |"deep filtering"| EnhancedSpectrum
```

Sources: [libDF/src/tract.rs:196-241](). [libDF/src/tract.rs:441-643]().

### Model Loading and Configuration

`DfParams` handles loading the pre-trained DeepFilterNet models, which are packaged as tar.gz archives containing ONNX models and configuration files:

- Loads encoder, ERB decoder and DF decoder models
- Parses configuration parameters from the included INI file
- Supports default models included at compile time or loading custom models

The inference process is configured through `RuntimeParams`, which controls:

- Post-filter behavior and strength
- Attenuation limits
- Processing thresholds based on estimated local SNR
- Mask reduction strategies for multi-channel audio

Sources: [libDF/src/tract.rs:21-92](). [libDF/src/tract.rs:117-193]().

## Build System and Feature Flags

The Rust core components are built using Cargo with an extensive feature flag system that allows customizing which components are included in the build.

```mermaid
graph TB
    subgraph "Feature Groups"
        Core["Core Features"]
        Interface["Interface Features"]
        Platform["Platform Features"]
    end
    
    subgraph "Core Features"
        transforms["transforms"]
        dataset["dataset"]
        tract["tract"]
        default-model["default-model"]
        logging["logging"]
    end
    
    subgraph "Interface Features"
        bin["bin"]
        wav-utils["wav-utils"]
        capi["capi"]
        wasm["wasm"]
    end
    
    subgraph "Platform Features"
        use-jemalloc["use-jemalloc"]
        hdf5-static["hdf5-static"]
        vorbis["vorbis"]
        flac["flac"]
    end
    
    Core --> transforms
    Core --> dataset
    Core --> tract
    Core --> default-model
    Core --> logging
    
    Interface --> bin
    Interface --> wav-utils
    Interface --> capi
    Interface --> wasm
    
    Platform --> use-jemalloc
    Platform --> hdf5-static
    Platform --> vorbis
    Platform --> flac
    
    bin --> transforms
    bin --> logging
    
    capi --> tract
    capi --> default-model
    capi --> logging
    
    tract --> transforms
    tract --> logging
    
    default-model --> tract
```

Sources: [libDF/Cargo.toml:32-95](). [libDF/Cargo.toml:12-31]().

### Main Feature Groups

The library's feature flags can be categorized into several groups:

1. **Core Processing**:
   - `transforms`: Audio transformation functionality
   - `tract`: ONNX model loading and inference using tract
   - `default-model`: Include the default DFN3 model in the binary

2. **Data Handling**:
   - `dataset`: Dataset loading and processing
   - `wav-utils`: WAV file utility functions

3. **Deployment Interfaces**:
   - `bin`: Command-line interface tools
   - `capi`: C API for foreign language bindings
   - `wasm`: WebAssembly support
   - LADSPA plugin (separate crate)

4. **Platform-specific**:
   - `use-jemalloc`: Use jemalloc memory allocator for better performance
   - Audio format support: `vorbis`, `flac`

Sources: [libDF/Cargo.toml:32-95](). [libDF/Cargo.toml:135-152]().

## Deployment Interfaces

### Command Line Interface

The CLI tool (`deep-filter`) provides batch processing capabilities for enhancing audio files. It's implemented in `enhance_wav.rs` and offers the following key features:

- Process multiple WAV files in batch mode
- Configure model parameters like attenuation limit and post-filter strength
- Control processing thresholds for different SNR conditions
- Automatic resampling to match model sample rate

Sources: [libDF/src/bin/enhance_wav.rs:20-72](). [libDF/src/bin/enhance_wav.rs:140-183]().

### LADSPA Plugin

The LADSPA plugin provides real-time audio enhancement capabilities for Linux audio systems. It's implemented in a separate crate in the `ladspa` directory.

Key features include:
- Multi-channel support (mono and stereo variants)
- Real-time parameter control
- Adaptive processing to avoid audio dropouts
- Optional D-Bus interface for remote control

The plugin uses a worker thread architecture to handle audio processing in a way that minimizes blocking in the audio thread.

Sources: [ladspa/src/lib.rs:50-170](). [ladspa/src/lib.rs:575-595]().

### C API and WebAssembly

For integration with other languages and platforms, the library provides:

1. **C API**: Exposed through the `capi` feature flag for foreign language bindings
   - Functions for creating and managing DeepFilterNet instances
   - Audio frame processing functions
   - Parameter control functions

2. **WebAssembly**: Allows running DeepFilterNet in web browsers
   - Basic audio processing interface
   - Optimized for size and performance in browser environments

Sources: [libDF/src/capi.rs:12-253](). [libDF/Cargo.toml:83-94]().

## Performance Optimizations

The Rust core is designed for high-performance audio processing with several optimizations:

1. **Memory Management**:
   - Pre-allocated buffers to minimize allocations during processing
   - Optional jemalloc allocator for improved memory performance
   - Efficient buffer reuse in rolling spectral processing

2. **Computation Efficiency**:
   - SIMD optimizations through the `ndarray` library
   - Configurable processing thresholds to skip unnecessary computation
   - Real FFT implementation for efficient spectral processing

3. **Low Latency Processing**:
   - Frame-by-frame processing capability
   - Configurable lookahead for balancing quality and latency
   - Efficient post-filter implementation

Sources: [libDF/src/tract.rs:226-241](). [libDF/src/tract.rs:509-631](). [libDF/Cargo.toml:135-136]().

## Conclusion

The Rust core components provide the foundation for DeepFilterNet's speech enhancement capabilities, combining high-performance audio processing with deep learning inference. The modular architecture and extensive feature flag system allow the core to be used in a variety of deployment scenarios, from batch processing to real-time audio enhancement in plugins and embedded systems.

---

# Page: Python Integration Layer

# Python Integration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DeepFilterNet/poetry.lock](DeepFilterNet/poetry.lock)
- [DeepFilterNet/pyproject.toml](DeepFilterNet/pyproject.toml)
- [DeepFilterNet/requirements.txt](DeepFilterNet/requirements.txt)
- [DeepFilterNet/requirements_eval.txt](DeepFilterNet/requirements_eval.txt)
- [pyDF-data/pyproject.toml](pyDF-data/pyproject.toml)
- [pyDF/pyproject.toml](pyDF/pyproject.toml)

</details>



The Python Integration Layer in DeepFilterNet provides a bridge between the high-performance Rust core components and the Python ecosystem. This layer enables researchers and developers to leverage the computational efficiency of Rust while maintaining the flexibility and ease of use of Python for model development, training, and inference.

For information about the Rust core components themselves, see [Rust Core Components](#2.1).

## Overview and Architecture

The Python Integration Layer consists of two main Rust-Python binding packages and a high-level Python package that ties everything together:

```mermaid
flowchart TB
    subgraph "Python User Interfaces"
        PythonCLI["deepFilter\nPython CLI"]
        PythonAPI["Python API\n(init_df, enhance)"]
        Training["Training Scripts"]
    end

    subgraph "Python Integration Layer"
        DFNet["DfNet\n(PyTorch Models)"]
        PyDF["DeepFilterLib\n(pyDF)"]
        PyDFdata["DeepFilterDataLoader\n(pyDF-data)"]
    end

    subgraph "Rust Core"
        RustCore["libDF\n(Audio Enhancement Engine)"]
        RustDataset["Dataset Handling"]
    end

    PyDF -- "Python bindings" --> RustCore
    PyDFdata -- "Python bindings" --> RustDataset
    
    PythonCLI --> PyDF
    PythonAPI --> PyDF
    PythonAPI --> DFNet
    
    Training --> DFNet
    Training --> PyDFdata
    
    DFNet --> PyDF
```

Sources:
- [DeepFilterNet/pyproject.toml:25-27]()
- [pyDF/pyproject.toml:1-7]()
- [pyDF-data/pyproject.toml:1-7]()

## Package Structure

The Python integration consists of three main packages:

| Package | Purpose | Implementation | Dependency Type |
|---------|---------|----------------|-----------------|
| DeepFilterLib (pyDF) | Provides Python bindings to the Rust core audio enhancement engine | Rust with Python bindings via Maturin | Required |
| DeepFilterDataLoader (pyDF-data) | Provides Python bindings to the Rust dataset handling | Rust with Python bindings via Maturin | Optional (for training) |
| DeepFilterNet | High-level Python interface, models, training, and CLI | Pure Python with PyTorch | Main package |

The dependencies are structured as follows:

```mermaid
graph TD
    DeepFilterNet["DeepFilterNet\n(Main package)"]
    PyDF["DeepFilterLib\n(pyDF)"]
    PyDFdata["DeepFilterDataLoader\n(pyDF-data)"]
    
    DeepFilterNet --> PyDF
    DeepFilterNet -- "Optional (training)" --> PyDFdata
    
    subgraph "Core Dependencies"
        PyTorch["PyTorch / TorchAudio"]
        Numpy["NumPy >= 1.22"]
        Loguru["Loguru (Logging)"]
    end
    
    DeepFilterNet --> PyTorch
    DeepFilterNet --> Numpy
    DeepFilterNet --> Loguru
    PyDF --> Numpy
    PyDFdata --> Numpy
```

Sources:
- [DeepFilterNet/pyproject.toml:25-40]()
- [DeepFilterNet/requirements.txt:1-12]()
- [pyDF/pyproject.toml:1-7]()
- [pyDF-data/pyproject.toml:1-7]()

## Python Bindings Implementation

Both `PyDF` and `PyDF-data` are implemented using Maturin, a build system for Rust-Python extensions. These packages expose the Rust functionality to Python with minimal overhead:

```mermaid
flowchart LR
    subgraph "Python Code"
        PyAPI["Python API"]
    end
    
    subgraph "Binding Layer"
        Maturin["Maturin\nRust-Python Bridge"]
    end
    
    subgraph "Rust Implementation"
        RustLib["libDF / Dataset"]
    end
    
    PyAPI -- "Function calls" --> Maturin
    Maturin -- "FFI" --> RustLib
    RustLib -- "Results" --> Maturin
    Maturin -- "Python objects" --> PyAPI
```

Sources:
- [pyDF/pyproject.toml:8-14]()
- [pyDF-data/pyproject.toml:8-14]()

## Main Package Configuration

The `DeepFilterNet` package is the main Python package that users interact with. It provides:

1. A Python CLI (`deepFilter` / `deep-filter-py`)
2. Python API for speech enhancement
3. PyTorch model definitions
4. Training and evaluation tools

The package is configured with the following feature sets:

| Feature Set | Purpose | Dependencies |
|-------------|---------|--------------|
| train | Training capabilities | DeepFilterDataLoader, icecream |
| eval | Evaluation tools | pystoi, pesq, scipy |
| soundfile | Audio file I/O | soundfile |
| dnsmos-local | DNSMOS quality metrics | onnxruntime |

Sources:
- [DeepFilterNet/pyproject.toml:42-46]()
- [DeepFilterNet/pyproject.toml:48-50]()

## Key Python API Components

The Python integration layer exposes several key interfaces:

1. **Speech Enhancement API**: Functions like `init_df` and `enhance` that provide a simple way to initialize and run speech enhancement

2. **DfNet Model**: PyTorch model classes that implement the DeepFilterNet architecture

3. **Dataset Interface**: Python wrappers around the Rust dataset handling for efficient data loading during training

4. **Audio Processing**: Functions to perform audio transformations like STFT/ISTFT through the efficient Rust implementations

## Integration with PyTorch

A key aspect of the Python Integration Layer is how it connects with PyTorch for model definition and training:

```mermaid
flowchart TB
    subgraph "PyTorch Ecosystem"
        PyTorch["PyTorch Core"]
        TorchAudio["TorchAudio"]
    end
    
    subgraph "DeepFilterNet Python"
        DfNet["DfNet\nPyTorch Models"]
        Training["Training Loop"]
        Loss["Loss Functions"]
    end
    
    subgraph "Rust-Python Bindings"
        PyDF["DeepFilterLib"]
        PyDFdata["DeepFilterDataLoader"]
    end
    
    DfNet --> PyTorch
    DfNet --> PyDF
    Training --> DfNet
    Training --> Loss
    Training --> PyDFdata
    Training --> PyTorch
    Loss --> PyTorch
    PyDFdata --> TorchAudio
```

Sources:
- [DeepFilterNet/requirements.txt:1-2]()
- [DeepFilterNet/requirements_eval.txt:1-2]()

## Package Distribution

The Python packages are distributed through several mechanisms:

1. **Direct GitHub Installation**: Users can install directly from the repository
2. **PyPI**: The packages are available on the Python Package Index
3. **Local Development**: The packages can be installed in development mode

The build and distribution process uses Poetry for the main package and Maturin for the Rust binding packages.

Sources:
- [DeepFilterNet/pyproject.toml:61-64]()
- [pyDF/pyproject.toml:8-14]()
- [pyDF-data/pyproject.toml:8-14]()

## Python Package Dependencies

The Python integration layer carefully manages its dependencies to ensure compatibility and performance:

| Dependency | Version | Purpose |
|------------|---------|---------|
| numpy | >=1.22,<2.0 | Numerical operations |
| torch | >=2.0,<3.0 | Deep learning framework |
| torchaudio | >=2.0,<3.0 | Audio processing in PyTorch |
| loguru | >=0.5 | Logging utilities |
| appdirs | ^1.4 | File system directory handling |
| requests | ^2.27 | HTTP requests for model downloading |
| packaging | >=23,<25 | Package version management |
| sympy | >=1.6 | Symbolic mathematics |
| soundfile | >=0.10,<0.13 | Audio file I/O (optional) |
| pystoi | >=0.3,<0.5 | STOI metric calculation (optional) |
| pesq | >=0.0.3,<0.0.5 | PESQ metric calculation (optional) |

Sources:
- [DeepFilterNet/pyproject.toml:25-40]()
- [DeepFilterNet/requirements.txt:1-12]()
- [DeepFilterNet/requirements_eval.txt:1-12]()

## CLI Exposure

The Python Integration Layer exposes a command-line interface through the main package:

```mermaid
flowchart LR
    CLI["deepFilter/deep-filter-py\nCommand"]
    EntryPoint["df.enhance:run\nEntry Point"]
    API["Python API"]
    PyDF["DeepFilterLib"]
    
    CLI --> EntryPoint
    EntryPoint --> API
    API --> PyDF
```

This provides a user-friendly way to access the speech enhancement capabilities from the command line.

Sources:
- [DeepFilterNet/pyproject.toml:48-50]()

The Python Integration Layer is a critical component of DeepFilterNet, providing the flexibility of Python while leveraging the performance of Rust for computation-intensive tasks. It enables researchers to easily train and evaluate models while providing efficient inference capabilities for end users.

---

# Page: Data Processing System

# Data Processing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libDF/src/augmentations.rs](libDF/src/augmentations.rs)
- [libDF/src/dataloader.rs](libDF/src/dataloader.rs)
- [libDF/src/dataset.rs](libDF/src/dataset.rs)
- [libDF/src/transforms.rs](libDF/src/transforms.rs)
- [libDF/src/util.rs](libDF/src/util.rs)
- [pyDF-data/libdfdata/torch_dataloader.py](pyDF-data/libdfdata/torch_dataloader.py)
- [pyDF-data/src/lib.rs](pyDF-data/src/lib.rs)

</details>



This document describes the data processing system in DeepFilterNet, focusing on how audio data is loaded, processed, augmented, and prepared for training and inference. The data processing system bridges raw audio files and the neural network models, ensuring efficient batch processing and feature extraction for speech enhancement tasks.

For information about neural network models and architectures, see [Neural Network Models](#4). For details about the training system, see [Training System](#5).

## Overview of Data Processing Architecture

The DeepFilterNet data processing system is designed for high-performance audio processing with a hybrid Rust/Python architecture. It handles loading audio data from various sources, applying transformations and augmentations, and delivering optimized batches to neural networks for training or inference.

```mermaid
flowchart TD
    subgraph "Audio Data Sources"
        HDF5["HDF5 Datasets"]
        WAV["WAV Files"]
        FLAC["FLAC Files"]
        OGG["OGG Files"]
    end
    
    subgraph "Dataset Management"
        DSConfig["DatasetConfigJson"]
        Hdf5Cfg["Hdf5Cfg"]
        TdDataset["TdDataset\n(Time-domain)"]
        FftDataset["FftDataset\n(Frequency-domain)"]
        DatasetBuilder["DatasetBuilder"]
    end
    
    subgraph "DataLoader System"
        DataLoader["DataLoader"]
        WorkerPool["Worker Thread Pool"]
        SampleQueue["Sample Queue"]
        BatchCreation["Batch Collation"]
    end
    
    subgraph "Data Augmentation"
        Aug["Compose"]
        BiquadFilter["RandBiquadFilter"]
        Resample["RandResample"]
        Clipping["RandClipping"]
        Zeroing["RandZeroingTD"]
        Reverb["RandReverbSim"]
        Noise["NoiseGenerator"]
    end
    
    subgraph "Audio Transformations"
        STFT["STFT"]
        ISTFT["ISTFT"]
        ERB["ERB Filtering"]
        BW["Bandwidth Extension"]
    end
    
    subgraph "PyTorch Integration"
        PyDataLoader["PytorchDataLoader"]
        Batch["Batch"]
        TorchTensor["PyTorch Tensors"]
    end
    
    HDF5 --> DSConfig
    WAV --> TdDataset
    FLAC --> TdDataset
    OGG --> TdDataset
    
    DSConfig --> DatasetBuilder
    Hdf5Cfg --> DatasetBuilder
    DatasetBuilder --> TdDataset
    DatasetBuilder --> FftDataset
    TdDataset --> FftDataset
    
    FftDataset --> DataLoader
    DataLoader --> WorkerPool
    WorkerPool --> SampleQueue
    SampleQueue --> BatchCreation
    
    TdDataset --> Aug
    Aug --> BiquadFilter
    Aug --> Resample
    Aug --> Clipping
    Aug --> Zeroing
    Aug --> Reverb
    Aug --> Noise
    
    FftDataset --> STFT
    FftDataset --> ERB
    FftDataset --> BW
    STFT --> ISTFT
    
    DataLoader --> PyDataLoader
    BatchCreation --> Batch
    Batch --> TorchTensor
```

Sources: [libDF/src/dataset.rs:1-847](). [libDF/src/dataloader.rs:1-101](). [pyDF-data/libdfdata/torch_dataloader.py:1-65]()

## Dataset Management

The dataset management system handles loading and organizing audio data from HDF5 files. It supports three types of datasets: speech, noise, and room impulse responses (RIRs).

### Dataset Configuration Structure

```mermaid
classDiagram
    class DatasetConfigJson {
        +train: Vec~Hdf5Cfg~
        +valid: Vec~Hdf5Cfg~
        +test: Vec~Hdf5Cfg~
        +open(cfg_path: String)
        +split_config(split: Split)
    }
    
    class Hdf5Cfg {
        +filename: String
        +sampling_factor: f32
        +fallback_sr: Option~usize~
        +fallback_max_freq: Option~usize~
        +keys_cache: Option~Hdf5Keys~
        +modified_hash: Option~u64~
    }
    
    class Hdf5Keys {
        +filename: String
        +hash: u64
        +keys: Vec~String~
    }
    
    class Split {
        <<enumeration>>
        Train
        Valid
        Test
    }
    
    class FftDataset {
        +ds: TdDataset
        +fft_size: usize
        +hop_size: usize
        +nb_erb: Option~usize~
        +nb_spec: Option~usize~
        +norm_alpha: Option~f32~
        +get_sample(idx, seed)
    }
    
    class TdDataset {
        +config: HashMap
        +hdf5_handles: HashMap
        +max_samples: usize
        +sr: usize
        +sp_augmentations: Compose
        +ns_augmentations: Compose
        +reverb: RandReverbSim
        +noise_generator: NoiseGenerator
    }
    
    class DatasetBuilder {
        +new(ds_dir, sr)
        +build_td_dataset()
        +build_fft_dataset()
        +dataset(datasets)
        +max_len(max_len_s)
        +df_params(fft_size, hop_size, nb_erb, nb_spec, norm_alpha)
    }
    
    DatasetConfigJson --> Hdf5Cfg
    Hdf5Cfg --> Hdf5Keys
    DatasetBuilder --> TdDataset
    DatasetBuilder --> FftDataset
    TdDataset --> FftDataset
```

Sources: [libDF/src/dataset.rs:150-216](). [libDF/src/dataset.rs:234-276](). [libDF/src/dataset.rs:458-507](). [libDF/src/dataset.rs:846-857]()

### Dataset Types and Hierarchy

The dataset system is structured around three main classes:

1. **Dataset Interface**: Defines the common interface for all datasets through the `Dataset<T>` trait.
2. **TdDataset**: Time-domain dataset that loads raw audio samples and applies initial augmentations.
3. **FftDataset**: Frequency-domain dataset that transforms time-domain samples to the frequency domain using STFT.

Each dataset is configured through a set of HDF5 configuration objects, which specify:
- Dataset file paths
- Sampling factors (for over/under-sampling specific datasets)
- Sampling rate information
- Cached dataset keys for faster loading

### Dataset Construction Process

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Builder as "DatasetBuilder"
    participant Config as "DatasetConfigJson"
    participant TD as "TdDataset"
    participant FFT as "FftDataset"
    participant HDF5 as "HDF5 Files"

    User->>Config: open(config_path)
    Config-->>User: config
    User->>Builder: new(ds_dir, sr)
    User->>Builder: df_params(fft_size, hop_size, ...)
    User->>Builder: dataset(config.split_config(split))
    
    Builder->>HDF5: Open datasets in parallel
    HDF5-->>Builder: Dataset handles
    
    Builder->>TD: build_td_dataset()
    TD-->>Builder: time_domain_dataset
    
    Builder->>FFT: build_fft_dataset(time_domain_dataset)
    FFT-->>Builder: frequency_domain_dataset
    
    Builder-->>User: frequency_domain_dataset
```

Sources: [libDF/src/dataset.rs:458-507](). [libDF/src/dataset.rs:509-538](). [libDF/src/dataset.rs:539-764]()

### Dataset Sample Structure

The `Sample<T>` struct is the core data container used throughout the system:

```mermaid
classDiagram
    class Sample~T~ {
        +speech: ArrayD~T~
        +noisy: ArrayD~T~
        +feat_erb: Option~ArrayD~f32~~
        +feat_spec: Option~ArrayD~Complex32~~
        +max_freq: usize
        +snr: i8
        +gain: i8
        +idx: usize
        +downsample_freq: Option~usize~
    }
    
    class Complex32 {
        +re: f32
        +im: f32
    }
```

Sources: [libDF/src/dataset.rs:388-439]()

## Data Loading Pipeline

The data loading pipeline is responsible for efficiently loading and batching samples for training and evaluation. It uses a multi-threaded architecture to parallelize data loading and preprocessing.

### DataLoader Architecture

```mermaid
flowchart TD
    subgraph "Dataset Layer"
        FftDataset["FftDataset\n(Frequency-domain)"]
    end
    
    subgraph "DataLoader Core"
        DataLoader["DataLoader"]
        WorkerPool["Worker Thread Pool"]
        DataQueue["Data Queue"]
        IndexQueue["Index Queue"]
        Prefetch["Prefetch Buffer"]
    end
    
    subgraph "Batch Creation"
        Collate["Collate Function"]
        Batch["DsBatch"]
    end
    
    subgraph "PyTorch Integration"
        PyDataLoader["PytorchDataLoader"]
        PinMemory["Pin Memory Thread"]
        TorchBatch["Torch Batch"]
    end
    
    FftDataset --> DataLoader
    
    DataLoader --> IndexQueue
    IndexQueue --> WorkerPool
    WorkerPool --> FftDataset
    WorkerPool --> DataQueue
    DataQueue --> Prefetch
    Prefetch --> Collate
    
    Collate --> Batch
    Batch --> PyDataLoader
    PyDataLoader --> PinMemory
    PinMemory --> TorchBatch
```

Sources: [libDF/src/dataloader.rs:60-482](). [pyDF-data/libdfdata/torch_dataloader.py:65-154](). [pyDF-data/libdfdata/torch_dataloader.py:262-312]()

### DataLoader Components

1. **DataLoader**: Core Rust implementation that manages worker threads and sample queues.
2. **PytorchDataLoader**: Python wrapper that integrates with PyTorch's data loading ecosystem.
3. **Worker Thread Pool**: Parallel workers that load and process samples from the dataset.
4. **Pin Memory Thread**: Optional thread that pins tensor data to CPU memory for faster GPU transfer.
5. **Batch Collation**: Process that combines multiple samples into a single batch.

### Epoch Iteration Process

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant PyDL as "PytorchDataLoader"
    participant DL as "DataLoader"
    participant DS as "Dataset"
    participant Worker as "Worker Threads"
    participant Pin as "Pin Memory Thread"

    User->>PyDL: iter_epoch(split, seed)
    PyDL->>DL: start_epoch(split, seed)
    DL->>DS: generate_keys(seed)
    DS-->>DL: keys generated
    
    DL->>Worker: start worker threads
    
    loop Until StopIteration
        User->>PyDL: get next batch
        PyDL->>DL: get_batch()
        DL->>Worker: request samples
        
        loop For each sample in batch
            Worker->>DS: get_sample(idx, seed)
            DS-->>Worker: sample
            Worker-->>DL: processed sample
        end
        
        DL->>DL: collate samples into batch
        DL-->>PyDL: batch
        
        alt If CUDA enabled
            PyDL->>Pin: pin batch to memory
            Pin-->>PyDL: pinned batch
        end
        
        PyDL-->>User: yield batch
    end
    
    PyDL->>DL: cleanup()
    DL->>Worker: join worker threads
    PyDL->>Pin: join pin memory thread
```

Sources: [libDF/src/dataloader.rs:237-295](). [libDF/src/dataloader.rs:363-458](). [pyDF-data/libdfdata/torch_dataloader.py:262-312]()

## Audio Augmentation System

The audio augmentation system provides a wide range of transformations to enrich the training data. Augmentations are applied differently to speech and noise samples, and with different probabilities between training and evaluation.

### Augmentation Architecture

```mermaid
flowchart LR
    subgraph "Augmentation Framework"
        Transform["Transform Trait"]
        Compose["Compose"]
        TransformInput["TransformInput\n- Audio\n- Spectrum"]
    end
    
    subgraph "Time-Domain Augmentations"
        BiquadFilter["RandBiquadFilter"]
        LFilt["RandLFilt"]
        Resample["RandResample"]
        Clipping["RandClipping"]
        Zeroing["RandZeroingTD"]
        RemoveDC["RandRemoveDc"]
    end
    
    subgraph "Advanced Audio Effects"
        Reverb["RandReverbSim"]
        NoiseGen["NoiseGenerator"]
        BWLimiter["BandwidthLimiterAugmentation"]
        AirAbsorption["AirAbsorptionAugmentation"]
    end
    
    Transform --> Compose
    TransformInput --> Transform
    
    Compose --> BiquadFilter
    Compose --> LFilt
    Compose --> Resample
    Compose --> Clipping
    Compose --> Zeroing
    Compose --> RemoveDC
    
    Compose --> Reverb
    Compose --> NoiseGen
    Compose --> BWLimiter
    Compose --> AirAbsorption
```

Sources: [libDF/src/augmentations.rs:37-65](). [libDF/src/augmentations.rs:67-131](). [libDF/src/dataset.rs:644-731]()

### Augmentation Pipeline

The dataset applies different augmentation pipelines to speech and noise:

1. **Speech Augmentations**:
   - DC removal (`RandRemoveDc`)
   - Low-frequency filtering (`RandLFilt`)
   - Biquad filtering (`RandBiquadFilter`)
   - Resampling (`RandResample`)
   - Distortions: clipping, zeroing, air absorption (training only)

2. **Noise Augmentations**:
   - Low-frequency filtering (`RandLFilt`)
   - Biquad filtering (`RandBiquadFilter`) 
   - Resampling (`RandResample`)
   - Clipping (training only)

3. **Common Augmentations**:
   - Reverberation (`RandReverbSim`) - applied to both speech and noise
   - Random noise generation (`NoiseGenerator`) - for creating synthetic noise signals
   - Bandwidth limitation (`BandwidthLimiterAugmentation`) - for bandwidth extension training

### Biquad Filter Implementation Example

The Biquad filter augmentation applies various filter types including:
- Low-pass filters
- High-pass filters
- Low-shelf filters
- High-shelf filters
- Peaking EQ filters
- Notch filters

```mermaid
flowchart TD
    subgraph "RandBiquadFilter"
        Init["Initialize with probability"]
        SelectFilters["Select random filters"]
        SelectFreq["Select random frequencies"]
        SelectGain["Select random gain"]
        SelectQ["Select random Q-factor"]
        ApplyFilter["Apply filters to signal"]
        EqualizeRMS["Equalize RMS after filtering"]
        PreventClipping["Prevent clipping"]
    end
    
    Init --> SelectFilters
    SelectFilters --> SelectFreq
    SelectFreq --> SelectGain
    SelectGain --> SelectQ
    SelectQ --> ApplyFilter
    ApplyFilter --> EqualizeRMS
    EqualizeRMS --> PreventClipping
```

Sources: [libDF/src/augmentations.rs:261-396](). [libDF/src/augmentations.rs:179-253]()

## Audio Transformation System

The audio transformation system handles conversions between time and frequency domains and implements various spectral processing operations.

### STFT/ISTFT Transformation

```mermaid
flowchart TD
    subgraph "Time-Frequency Transforms"
        Audio["Audio Signal\n(Time-domain)"]
        Window["Apply Window Function"]
        FFT["FFT Transform"]
        STFT["STFT Output\n(Frequency-domain)"]
        
        ISTFT["ISTFT Input\n(Frequency-domain)"]
        IFFT["IFFT Transform"]
        OverlapAdd["Overlap-Add"]
        AudioOut["Audio Output\n(Time-domain)"]
    end
    
    Audio --> Window
    Window --> FFT
    FFT --> STFT
    
    ISTFT --> IFFT
    IFFT --> OverlapAdd
    OverlapAdd --> AudioOut
```

Sources: [libDF/src/transforms.rs:147-189](). [libDF/src/transforms.rs:191-219]()

### ERB Feature Extraction

The Equivalent Rectangular Bandwidth (ERB) feature extraction process compresses the frequency resolution of the spectral features according to the human auditory system:

```mermaid
flowchart LR
    subgraph "ERB Processing"
        Spectrum["Complex Spectrum"]
        PowerSpec["Power Spectrum"]
        ERBFilter["ERB Filter Bank"]
        ERBFeatures["ERB Features"]
        DbConversion["Log (dB) Conversion"]
        Normalization["Mean Normalization"]
    end
    
    Spectrum --> PowerSpec
    PowerSpec --> ERBFilter
    ERBFilter --> ERBFeatures
    ERBFeatures --> DbConversion
    DbConversion --> Normalization
```

Sources: [libDF/src/transforms.rs:235-255](). [libDF/src/transforms.rs:301-330]()

### Bandwidth Extension

The system includes bandwidth estimation and extension capabilities to handle audio with limited bandwidth:

```mermaid
flowchart TD
    subgraph "Bandwidth Processing"
        Spectrum["Input Spectrum"]
        BandwidthEstimation["Estimate Bandwidth"]
        FilterbankAnalysis["Analyze Energy in Bands"]
        SpectralTranslation["Spectral Translation"]
        ExtendedSpectrum["Extended Spectrum"]
    end
    
    Spectrum --> BandwidthEstimation
    BandwidthEstimation --> FilterbankAnalysis
    FilterbankAnalysis --> SpectralTranslation
    SpectralTranslation --> ExtendedSpectrum
```

Sources: [libDF/src/transforms.rs:446-478](). [libDF/src/transforms.rs:534-577]()

## Batching and Memory Management

The system efficiently creates batches for training by collating individual samples and managing memory for optimal GPU performance.

### Batch Structure

```mermaid
classDiagram
    class DsBatch~T~ {
        +speech: ArrayD~T~
        +noisy: ArrayD~T~
        +feat_erb: Option~ArrayD~f32~~
        +feat_spec: Option~ArrayD~Complex32~~
        +lengths: Array1~usize~
        +max_freq: Array1~usize~
        +snr: Vec~i8~
        +gain: Vec~i8~
        +ids: Vec~usize~
        +timings: Vec~f32~
        +batch_size()
        +sample_len()
    }
    
    class Batch {
        +speech: torch.Tensor
        +noisy: torch.Tensor
        +feat_erb: Optional[torch.Tensor]
        +feat_spec: Optional[torch.Tensor]
        +lengths: torch.Tensor
        +max_freq: torch.Tensor
        +snr: torch.Tensor
        +gain: torch.Tensor
        +ids: torch.Tensor
        +timings: torch.Tensor
        +pin_memory()
    }
```

Sources: [libDF/src/dataloader.rs:572-611](). [pyDF-data/libdfdata/torch_dataloader.py:19-62]()

### Memory Pinning Process

For GPU acceleration, the system uses memory pinning to optimize data transfer:

```mermaid
sequenceDiagram
    participant PyDL as "PytorchDataLoader"
    participant Queue as "Worker Queue"
    participant PinThread as "Pin Memory Thread"
    participant DataQueue as "Data Queue"
    participant CUDA as "CUDA Device"
    participant User as "User Code"

    PyDL->>PinThread: Start pin_memory_thread
    
    loop For each batch
        Queue->>PinThread: Sample batch
        PinThread->>PinThread: Pin tensors to CPU memory
        PinThread->>DataQueue: Send pinned batch
        
        User->>DataQueue: Get batch
        DataQueue-->>User: Return pinned batch
        
        User->>CUDA: Transfer to GPU
        Note over User,CUDA: Fast transfer due to pinned memory
    end
    
    PyDL->>PinThread: Set done event
    PyDL->>PinThread: Join thread
```

Sources: [pyDF-data/libdfdata/torch_dataloader.py:154-198](). [pyDF-data/libdfdata/torch_dataloader.py:236-249]()

## Integration with Python and PyTorch

The DeepFilterNet data processing system seamlessly integrates with PyTorch through Python bindings to the Rust implementation.

### Python Binding Architecture

```mermaid
flowchart TD
    subgraph "Rust Components"
        LibDF["libDF"]
        Dataset["Dataset Implementation"]
        DataLoader["DataLoader Implementation"]
    end
    
    subgraph "Python Bindings"
        PyO3["PyO3 Bindings"]
        _FdDataLoader["_FdDataLoader"]
    end
    
    subgraph "Python Interface"
        PytorchDataLoader["PytorchDataLoader"]
        TorchTensors["PyTorch Tensors"]
        PythonIterators["Python Iterators"]
    end
    
    LibDF --> Dataset
    LibDF --> DataLoader
    
    Dataset --> PyO3
    DataLoader --> PyO3
    
    PyO3 --> _FdDataLoader
    _FdDataLoader --> PytorchDataLoader
    PytorchDataLoader --> TorchTensors
    PytorchDataLoader --> PythonIterators
```

Sources: [pyDF-data/src/lib.rs:18-216](). [pyDF-data/libdfdata/torch_dataloader.py:65-154]()

### Python API Features

The Python API provides several features for ease of use:

1. **Iterator-based Epoch Access**: Python-style iteration through `iter_epoch(split, seed)`.
2. **Automatic Batch Conversion**: Converts Rust `DsBatch` to PyTorch-friendly `Batch` objects.
3. **Dynamic Batch Size**: Allows changing batch size dynamically with `set_batch_size()`.
4. **Logging Integration**: Routes Rust log messages to Python's logging system.
5. **CUDA Optimization**: Handles memory pinning for efficient GPU data transfer.

Sources: [pyDF-data/libdfdata/torch_dataloader.py:262-312](). [pyDF-data/libdfdata/torch_dataloader.py:146-198](). [pyDF-data/libdfdata/torch_dataloader.py:236-249]()

## Performance Considerations

The data processing system employs several strategies to optimize performance:

### Parallel Processing

1. **Multi-threaded Data Loading**: Uses worker thread pools to load samples in parallel.
2. **Prefetching**: Loads batches ahead of time to hide I/O latency.
3. **Memory Pinning**: Optimizes CPU-to-GPU memory transfers.

### Caching Mechanisms

1. **HDF5 Key Caching**: Caches dataset keys to avoid repeated HDF5 file scanning.
2. **Normalization State**: Maintains running statistics for feature normalization.

### Memory Management

1. **Zero-copy Operations**: Where possible, avoids unnecessary data copying.
2. **Efficient Array Handling**: Uses ndarray and PyTorch's tensor views to avoid copies.
3. **Batch Padding**: Pads samples efficiently to create uniform-size batches.

Sources: [libDF/src/dataloader.rs:237-295](). [libDF/src/dataset.rs:169-213](). [libDF/src/dataloader.rs:613-640]()

## Summary

The DeepFilterNet data processing system provides a high-performance pipeline for training and evaluating speech enhancement models. Its hybrid Rust/Python architecture offers the performance benefits of Rust with the flexibility and ecosystem integration of Python and PyTorch.

Key strengths of the system include:
- Efficient parallel data loading and processing
- Extensive audio augmentation capabilities
- Seamless integration with PyTorch
- Support for various audio formats and features

This system enables DeepFilterNet to handle large datasets efficiently, apply diverse augmentations for robust training, and extract meaningful spectral features for effective speech enhancement.

---

# Page: Dataset Management

# Dataset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libDF/src/augmentations.rs](libDF/src/augmentations.rs)
- [libDF/src/dataset.rs](libDF/src/dataset.rs)

</details>



This page documents the dataset management system in DeepFilterNet, which handles loading, processing, and augmentation of audio data for training and evaluation. The system provides a flexible framework for working with speech and noise datasets stored in HDF5 format, with comprehensive audio augmentation capabilities to enhance model robustness.

For information about data processing pipeline implementation details, see [Data Loading Pipeline](#3.2). For details on the audio transformations used for feature extraction, see [Audio Transformations](#3.3).

## Dataset System Architecture

The dataset management system in DeepFilterNet is built around HDF5 datasets containing speech, noise, and room impulse response (RIR) samples. The system supports configuring multiple datasets for training, validation, and testing splits, with different sampling factors to balance dataset contributions.

```mermaid
graph TD
    subgraph "Dataset Configuration"
        Config["DatasetConfigJson"] --> TrainConfig["Train Datasets"]
        Config --> ValidConfig["Validation Datasets"]
        Config --> TestConfig["Test Datasets"]
        KeyCache["DatasetConfigCacheJson"] -.-> Config
    end

    subgraph "Dataset Builder"
        Builder["DatasetBuilder"] --> TDDataset["TdDataset (Time Domain)"]
        Builder --> FFTDataset["FftDataset (Frequency Domain)"]
        Builder --> Params["Dataset Parameters<br>- Sampling Rate<br>- FFT Size<br>- Max Length<br>- Augmentation Params"]
    end
    
    subgraph "Dataset Storage"
        HDF5Speech["Speech HDF5 Files"]
        HDF5Noise["Noise HDF5 Files"]
        HDF5RIR["RIR HDF5 Files"]
    end
    
    subgraph "Dataset Interface"
        Dataset["Dataset<T> Trait"] --> SampleGen["get_sample() Method"]
    end
    
    Config --> Builder
    HDF5Speech --> TDDataset
    HDF5Noise --> TDDataset
    HDF5RIR --> TDDataset
    TDDataset --> FFTDataset
    TDDataset -.-> Dataset
    FFTDataset -.-> Dataset
```

Sources: [libDF/src/dataset.rs:234-277](), [libDF/src/dataset.rs:458-847](), [libDF/src/dataset.rs:849-944](), [libDF/src/dataset.rs:946-1452]()

## Dataset Configuration System

DeepFilterNet uses a JSON-based configuration system to define datasets for different splits (train, validation, test). The configuration specifies HDF5 dataset file paths and parameters for how each dataset should be sampled.

### Configuration Classes

The core of the configuration system consists of these main classes:

- `DatasetConfigJson`: Top-level configuration containing datasets for all splits
- `Hdf5Cfg`: Configuration for a single HDF5 dataset file
- `Hdf5Keys`: Cache of keys (sample identifiers) within an HDF5 dataset
- `DatasetSplitConfig`: Wrapper for all HDF5 configs of a single split

```mermaid
classDiagram
    class DatasetConfigJson {
        +train: Vec~Hdf5Cfg~
        +valid: Vec~Hdf5Cfg~
        +test: Vec~Hdf5Cfg~
        +open(cfg_path: &str)
        +get(split: Split)
        +split_config(split: Split)
    }
    
    class Hdf5Cfg {
        +filename: String
        +sampling_factor: f32
        +fallback_sr: Option~usize~
        +fallback_max_freq: Option~usize~
        +keys: Option~Hdf5Keys~
        +hash: Option~u64~
        +load_keys(hash: u64)
        +set_keys(keys: Hdf5Keys)
    }
    
    class Hdf5Keys {
        +filename: String
        +hash: u64
        +keys: Vec~String~
    }
    
    class DatasetSplitConfig {
        +hdf5s: Vec~Hdf5Cfg~
        +split: Split
        +extend(other: DatasetSplitConfig)
        +iter()
    }
    
    class Split {
        <<enumeration>>
        TRAIN
        VALID
        TEST
    }
    
    DatasetConfigJson --> "many" Hdf5Cfg
    DatasetSplitConfig --> "many" Hdf5Cfg
    Hdf5Cfg --> "optional" Hdf5Keys
    DatasetSplitConfig --> Split
```

Sources: [libDF/src/dataset.rs:152-214](), [libDF/src/dataset.rs:226-231](), [libDF/src/dataset.rs:234-277](), [libDF/src/dataset.rs:309-326](), [libDF/src/dataset.rs:347-378]()

### Configuration Workflow

The configuration workflow involves:

1. Loading the dataset configuration from a JSON file
2. Optionally loading cached keys from a cache file
3. Verifying if the dataset files have been modified (using hash checks)
4. Refreshing the cache if necessary

Example configuration loading:

```mermaid
sequenceDiagram
    participant App
    participant Config as DatasetConfigJson
    participant Cache as DatasetConfigCacheJson
    participant HDF5 as HDF5Dataset
    
    App->>Config: open("dataset.cfg")
    Config->>App: dataset_config
    App->>Cache: open("dataset_cache.json")
    Cache->>App: cached_keys
    App->>Config: set_keys(cached_keys)
    
    loop For each HDF5 dataset
        App->>HDF5: new(dataset_path)
        HDF5->>App: dataset_handle
        App->>HDF5: calculate_modified_hash()
        HDF5->>App: hash
        
        alt Cache valid (hash matches)
            App->>Config: use_cached_keys()
        else Cache invalid or missing
            App->>HDF5: keys()
            HDF5->>App: fresh_keys
            App->>Config: set_keys_new(hash, fresh_keys)
            App->>Cache: write(updated_cache)
        end
    end
```

Sources: [libDF/src/dataset.rs:239-245](), [libDF/src/dataset.rs:279-306](), [libDF/src/dataset.rs:558-593]()

## Dataset Types and Structure

DeepFilterNet implements several dataset types for different stages of the processing pipeline:

### Core Dataset Types

- `TdDataset`: Time-domain dataset containing raw audio samples
- `FftDataset`: Frequency-domain dataset containing STFT representations
- `Hdf5Dataset`: Low-level handler for HDF5 file operations

The datasets are built using the `DatasetBuilder` class, which implements the builder pattern for flexible dataset construction.

```mermaid
classDiagram
    class Dataset~T~ {
        <<trait>>
        +get_sample(idx: usize, seed: Option~u64~)
        +sr() usize
        +len() usize
        +max_sample_len() usize
        +set_seed(seed: u64)
        +generate_keys(epoch_seed: Option~u64~)
    }
    
    class TdDataset {
        +config: HashMap~String, Hdf5Cfg~
        +hdf5_handles: HashMap~String, Hdf5Dataset~
        +max_samples: usize
        +sr: usize
        +ds_keys: Vec~(DsType, String, Vec~String~)~
        +ds_split: Split
        +sp_keys: Vec~(String, String)~
        +ns_keys: Vec~(String, String)~
        +rir_keys: Vec~(String, String)~
        +snrs: Vec~i8~
        +gains: Vec~i8~
        +read(name: &str, key: &str)
        +read_max_len(ds_name: &str, key: &str, max_samples: Option~usize~)
    }
    
    class FftDataset {
        +ds: TdDataset
        +fft_size: usize
        +hop_size: usize
        +nb_erb: Option~usize~
        +nb_spec: Option~usize~
        +norm_alpha: Option~f32~
        +min_nb_freqs: Option~usize~
    }
    
    class Sample~T~ {
        +speech: ArrayD~T~
        +noisy: ArrayD~T~
        +feat_erb: Option~ArrayD~f32~~
        +feat_spec: Option~ArrayD~Complex32~~
        +max_freq: usize
        +snr: i8
        +gain: i8
        +idx: usize
        +downsample_freq: Option~usize~
    }
    
    class Hdf5Dataset {
        +file: File
        +dstype: DsType
        +sr: Option~usize~
        +codec: Option~Codec~
        +new(path: &str)
        +read(key: &str)
        +read_slc(key: &str, r: Range~usize~)
    }
    
    class DsType {
        <<enumeration>>
        SPEECH
        NOISE
        RIR
    }
    
    class Codec {
        <<enumeration>>
        PCM
        Vorbis
        FLAC
    }
    
    Dataset <|.. TdDataset
    Dataset <|.. FftDataset
    FftDataset --> TdDataset
    TdDataset --> "many" Hdf5Dataset
    Hdf5Dataset --> DsType
    Hdf5Dataset --> Codec
    TdDataset --> "returns" Sample~f32~
    FftDataset --> "returns" Sample~Complex32~
```

Sources: [libDF/src/dataset.rs:388-439](), [libDF/src/dataset.rs:441-455](), [libDF/src/dataset.rs:849-944](), [libDF/src/dataset.rs:946-1452](), [libDF/src/dataset.rs:1455-1470](), [libDF/src/dataset.rs:1487-1972]()

### Dataset Builder

The `DatasetBuilder` provides a fluent interface for constructing datasets with various parameters:

```mermaid
sequenceDiagram
    participant App
    participant Builder as DatasetBuilder
    participant TDDataset
    participant FFTDataset
    
    App->>Builder: new("dataset_dir", sampling_rate)
    App->>Builder: dataset(config.split_config(Split::TRAIN))
    App->>Builder: max_len(10.0)
    App->>Builder: df_params(fft_size, hop_size, nb_erb, nb_spec, norm_alpha)
    App->>Builder: prob_reverberation(0.3)
    App->>Builder: bandwidth_extension(0.5)
    
    alt Time-domain dataset
        App->>Builder: build_td_dataset()
        Builder->>TDDataset: new(...)
        TDDataset->>App: td_dataset
    else Frequency-domain dataset
        App->>Builder: build_fft_dataset()
        Builder->>TDDataset: new(...)
        Builder->>FFTDataset: new(td_dataset, ...)
        FFTDataset->>App: fft_dataset
    end
```

Sources: [libDF/src/dataset.rs:458-847]()

## Sample Generation Process

The sample generation process is at the core of the dataset system. It involves selecting speech and noise samples, applying augmentations, and mixing them at specific Signal-to-Noise Ratios (SNRs).

### Sample Generation Workflow

```mermaid
flowchart TD
    Start["get_sample(idx, seed)"] --> Seed["Set random seed"]
    Seed --> SampleSNR["Sample SNR and gain"]
    
    subgraph "Speech Processing"
        LoadSpeech["Load speech from HDF5"] --> AugSpeech["Apply speech augmentations"]
        AugSpeech --> BwLimiter["Apply bandwidth limitation (optional)"]
    end
    
    subgraph "Noise Processing"
        GenNoise["Generate random noise (optional)"] --> LoadNoise["Load noise from HDF5"]
        LoadNoise --> AugNoise["Apply noise augmentations"]
    end
    
    subgraph "Reverberation (optional)"
        LoadRIR["Load RIR from HDF5"] --> ApplyReverb["Apply reverb to speech/noise"]
    end
    
    subgraph "Distortions"
        ApplyTD["Apply time-domain distortions<br>(clipping, zeroing)"] 
        ApplyFD["Apply frequency-domain distortions<br>(air absorption)"]
    end
    
    SampleSNR --> LoadSpeech
    SampleSNR --> GenNoise
    BwLimiter --> ApplyReverb
    AugNoise --> ApplyReverb
    ApplyReverb --> ApplyTD
    ApplyTD --> ApplyFD
    
    ApplyFD --> Mix["Mix speech and noise at specified SNR"]
    Mix --> Return["Return Sample<T>"]
```

Sources: [libDF/src/dataset.rs:1210-1378]()

### Time to Frequency Domain Conversion

For `FftDataset`, the time-domain samples are converted to the frequency domain:

```mermaid
flowchart LR
    TD["Time-domain sample<br>(Sample<f32>)"] --> STFT["Apply STFT"]
    STFT --> Features["Extract features<br>(ERB, Spectral)"]
    Features --> Normalize["Normalize features"]
    Normalize --> FD["Frequency-domain sample<br>(Sample<Complex32>)"]
```

Sources: [libDF/src/dataset.rs:864-918]()

## Audio Augmentation System

DeepFilterNet includes a comprehensive audio augmentation framework to improve model robustness by simulating various real-world conditions and distortions.

### Augmentation Framework

The augmentation system is based on the `Transform` trait, which defines the interface for all augmentations:

```mermaid
classDiagram
    class Transform {
        <<trait>>
        +transform(x: &mut TransformInput)
        +default_with_prob(p: f32)
        +box_clone()
        +name() &str
    }
    
    class TransformInput {
        <<enum>>
        Audio(&mut Array2~f32~)
        Spectrum(&mut Array3~Complex32~)
    }
    
    class Compose {
        +transforms: Vec~Box~dyn Transform~~
        +new(transforms: Vec~Box~dyn Transform~~)
        +push(t: Box~dyn Transform~)
        +transform(x: &mut TransformInput)
    }
    
    Transform <|.. RandLFilt
    Transform <|.. RandBiquadFilter
    Transform <|.. RandResample
    Transform <|.. RandClipping
    Transform <|.. RandZeroingTD
    Transform <|.. RandRemoveDc
    
    Compose o-- "many" Transform
    Transform --> TransformInput
```

Sources: [libDF/src/augmentations.rs:37-133]()

### Augmentation Types

DeepFilterNet implements various audio augmentations:

| Augmentation | Purpose | Domain |
|--------------|---------|--------|
| `RandLFilt` | Apply random filtering | Time |
| `RandBiquadFilter` | Apply audio filters like low-pass, high-pass, shelving | Time |
| `RandResample` | Resample audio to simulate different sample rates | Time |
| `RandClipping` | Simulate clipping distortion | Time |
| `RandZeroingTD` | Zero out portions of audio to simulate dropouts | Time |
| `RandRemoveDc` | Remove DC offset | Time |
| `RandReverbSim` | Simulate room reverberation using RIRs | Time |
| `BandwidthLimiterAugmentation` | Limit audio bandwidth | Time |
| `AirAbsorptionAugmentation` | Simulate air absorption effects | Frequency |

Sources: [libDF/src/augmentations.rs:137-1283]()

### Augmentation Pipeline Configuration

Augmentations are composed and applied with controllable probability, enabling the creation of varied training samples:

```mermaid
sequenceDiagram
    participant Builder as DatasetBuilder
    participant Compose
    participant TDDataset
    
    Builder->>Compose: new(Vec::new())
    Builder->>Compose: push(Box::new(RandRemoveDc::default_with_prob(0.25)))
    Builder->>Compose: push(Box::new(RandLFilt::default_with_prob(0.25)))
    Builder->>Compose: push(Box::new(RandBiquadFilter::default_with_prob(0.0)))
    Builder->>Compose: push(Box::new(RandResample::default_with_prob(0.1)))
    Builder->>TDDataset: set_sp_augmentations(compose)
    
    Builder->>Compose: new(Vec::new())
    Builder->>Compose: push(Box::new(RandClipping::default_with_prob(p_clipping)))
    Builder->>Compose: push(Box::new(RandZeroingTD::default_with_prob(p_zeroing)))
    Builder->>TDDataset: set_sp_distortions_td(compose)
    
    Builder->>Compose: new(Vec::new())
    Builder->>Compose: push(Box::new(AirAbsorptionAugmentation::default_with_prob(p_air_absorption)))
    Builder->>TDDataset: set_sp_distortions_fd(compose)
```

Sources: [libDF/src/dataset.rs:644-691]()

## HDF5 Dataset Format and Handling

DeepFilterNet uses HDF5 files to store speech, noise, and RIR samples efficiently. The system supports various audio codecs and provides optimized loading mechanisms.

### HDF5 Dataset Structure

```mermaid
graph TD
    HDF5["HDF5 File"] --> Attributes["Global Attributes<br>- sr (sampling rate)<br>- max_freq<br>- codec<br>- dtype"]
    
    HDF5 --> SpeechGroup["speech/ Group"]
    HDF5 --> NoiseGroup["noise/ Group"]
    HDF5 --> RIRGroup["rir/ Group"]
    
    SpeechGroup --> Speech1["speech_sample_1<br>(PCM/Vorbis/FLAC)"]
    SpeechGroup --> Speech2["speech_sample_2<br>(PCM/Vorbis/FLAC)"]
    
    NoiseGroup --> Noise1["noise_sample_1<br>(PCM/Vorbis/FLAC)"]
    NoiseGroup --> Noise2["noise_sample_2<br>(PCM/Vorbis/FLAC)"]
    
    RIRGroup --> RIR1["rir_sample_1<br>(PCM/Vorbis/FLAC)"]
    RIRGroup --> RIR2["rir_sample_2<br>(PCM/Vorbis/FLAC)"]
```

Sources: [libDF/src/dataset.rs:1487-1972]()

### Supported Audio Codecs

The HDF5 dataset handler supports multiple audio codecs:

1. **PCM**: Uncompressed audio data
2. **Vorbis**: Compressed audio using Ogg Vorbis format
3. **FLAC**: Losslessly compressed audio

The codec support is conditionally compiled based on feature flags:
- `vorbis` feature enables Vorbis support
- `flac` feature enables FLAC support

Sources: [libDF/src/dataset.rs:1466-1480](), [libDF/src/dataset.rs:1774-1927](), [libDF/src/dataset.rs:1842-1864]()

## Integration with Training System

The dataset management system provides the foundation for the training process by generating noisy/clean pairs for model training.

```mermaid
sequenceDiagram
    participant DataLoader
    participant FftDataset
    participant Model
    participant Loss
    
    loop Training epoch
        DataLoader->>FftDataset: generate_keys(epoch_seed)
        
        loop Batch iterations
            DataLoader->>FftDataset: get_sample(idx, seed)
            FftDataset->>DataLoader: Sample<Complex32>
            DataLoader->>Model: forward(sample.noisy, sample.feat_erb, sample.feat_spec)
            Model->>DataLoader: enhanced_speech
            DataLoader->>Loss: calculate(enhanced_speech, sample.speech)
            Loss->>DataLoader: loss_value
            DataLoader->>Model: backward(loss_value)
        end
    end
```

Sources: [libDF/src/dataset.rs:441-455](), [libDF/src/dataset.rs:864-918]()

## Dataset Loading Performance Optimizations

The dataset system includes several optimizations to ensure efficient loading:

1. **Key Caching**: Dataset keys are cached to avoid re-reading them from HDF5 files
2. **Hash-based Change Detection**: Detects if HDF5 files have been modified to refresh cache
3. **Parallel Loading**: Uses Rayon for parallel dataset loading
4. **Codec Support**: Supports compressed audio formats to reduce storage requirements
5. **Efficient Mixing**: Optimized algorithms for speech and noise mixing

Sources: [libDF/src/dataset.rs:548-622](), [libDF/src/dataset.rs:1979-2074]()

## Conclusion

The DeepFilterNet dataset management system provides a robust foundation for speech enhancement training by:

1. Managing diverse audio datasets in HDF5 format
2. Supporting flexible configuration via JSON
3. Providing comprehensive audio augmentations
4. Enabling efficient sample generation in both time and frequency domains
5. Optimizing performance through caching and parallel processing

This system enables the training of robust speech enhancement models by generating realistic noisy-clean sample pairs with extensive augmentation and mixing options.

---

# Page: Data Loading Pipeline

# Data Loading Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libDF/src/dataloader.rs](libDF/src/dataloader.rs)
- [pyDF-data/libdfdata/torch_dataloader.py](pyDF-data/libdfdata/torch_dataloader.py)
- [pyDF-data/pyproject.toml](pyDF-data/pyproject.toml)
- [pyDF-data/src/lib.rs](pyDF-data/src/lib.rs)
- [pyDF/pyproject.toml](pyDF/pyproject.toml)

</details>



This document explains the data loading pipeline of DeepFilterNet, focusing on how audio data is efficiently loaded and processed in parallel for training and evaluation. For information about dataset management and structure, see [Dataset Management](#3.1), and for audio transformations applied to the loaded data, see [Audio Transformations](#3.3).

## Overview

The DeepFilterNet data loading pipeline is designed to efficiently handle audio data for neural network training and evaluation. It uses a multi-threaded architecture implemented in Rust with Python bindings for integration with PyTorch. The pipeline supports parallel sample loading, data prefetching, and efficient batch creation to minimize training bottlenecks.

```mermaid
flowchart TD
    subgraph "Configuration"
        Config["Dataset Configuration\n(JSON)"]
        Parameters["Loader Parameters\n(batch size, prefetch, etc.)"]
    end
    
    subgraph "Data Loading Pipeline"
        DataLoader["DataLoader (Rust)"]
        Workers["Worker Threads"]
        Queue["Sample Queue"]
        Collation["Batch Collation"]
    end
    
    subgraph "Python Integration"
        PyBindings["Python Bindings\n(_FdDataLoader)"]
        TorchLoader["PytorchDataLoader"]
        PinMemory["CUDA Pin Memory Thread"]
    end
    
    subgraph "Output"
        Batch["Batched Data\n(speech, noisy, features)"]
    end
    
    Config --> DataLoader
    Parameters --> DataLoader
    DataLoader --> Workers
    Workers --> Queue
    Queue --> Collation
    Collation --> PyBindings
    PyBindings --> TorchLoader
    TorchLoader --> PinMemory
    PinMemory --> Batch
```

Sources: [libDF/src/dataloader.rs:60-81](), [pyDF-data/src/lib.rs:24-28](), [pyDF-data/libdfdata/torch_dataloader.py:65-144]()

## Core Components

The data loading pipeline consists of several key components that work together:

1. **Rust DataLoader** - Core implementation that manages parallel data loading
2. **Python Bindings** - Interface between Rust and Python
3. **PyTorch Integration** - PyTorch-specific wrapper for training workflows

### DataLoader Architecture

The `DataLoader` in Rust is the central component that handles fetching, processing, and batching audio samples. It employs a multi-threaded architecture to process samples in parallel.

```mermaid
flowchart TD
    subgraph "DataLoader Structure"
        DLCore["DataLoader"]
        DSs["Dataset References\n(train, valid, test)"]
        IdxQueue["Index Queue\n(sample ordering)"]
        OutBuf["Output Buffer\n(ordered samples)"]
    end
    
    subgraph "Thread Management"
        FillThread["Fill Thread\n(worker coordinator)"]
        Workers["Worker Pool\n(parallel sample loading)"]
        OutRcv["Output Receiver\n(sample collection)"]
    end
    
    DLCore --> DSs
    DLCore --> IdxQueue
    DLCore --> FillThread
    FillThread --> Workers
    Workers --> OutRcv
    OutRcv --> OutBuf
    OutBuf --> DLCore
```

Sources: [libDF/src/dataloader.rs:60-81](), [libDF/src/dataloader.rs:142-182]()

## Data Loading Process

The data loading process follows a specific sequence of operations from initialization to batch delivery:

### 1. Initialization

The DataLoader is initialized with dataset references, batch size parameters, and configuration options:

```mermaid
sequenceDiagram
    participant Client
    participant Builder as DataLoaderBuilder
    participant Loader as DataLoader
    participant Datasets
    
    Client->>Builder: new(datasets)
    Client->>Builder: batch_size(N)
    Client->>Builder: prefetch(M)
    Client->>Builder: num_threads(T)
    Client->>Builder: build()
    Builder->>Loader: new(datasets, params)
    Loader->>Datasets: get_ds_arc(split)
    Datasets-->>Loader: Arc<FftDataset>
    Loader-->>Client: DataLoader instance
```

Sources: [libDF/src/dataloader.rs:90-139](), [libDF/src/dataloader.rs:143-145]()

### 2. Epoch Initialization

Before processing data for an epoch, the pipeline prepares indices and starts worker threads:

```mermaid
sequenceDiagram
    participant Client
    participant Loader as DataLoader
    participant Indices as Dataset Indices
    participant Workers as Worker Threads
    
    Client->>Loader: start_epoch(split, seed)
    Loader->>Indices: Generate/shuffle indices
    Loader->>Workers: start_idx_worker(split, seed)
    Workers-->>Loader: worker join handle
    Loader-->>Client: Ready for batch requests
```

Sources: [libDF/src/dataloader.rs:297-361](), [libDF/src/dataloader.rs:237-294]()

### 3. Batch Retrieval

When a batch is requested, the pipeline collects and collates samples:

```mermaid
flowchart TD
    subgraph "Batch Request Process"
        GetBatch["get_batch()"]
        CheckBuffer["Check output buffer"]
        RecvSample["Receive sample from workers"]
        Collate["Collate samples into batch"]
    end
    
    GetBatch --> CheckBuffer
    CheckBuffer -->|"Sample in buffer"| AddToOutput["Add to output"]
    CheckBuffer -->|"No sample in buffer"| RecvSample
    RecvSample -->|"Correct order"| AddToOutput
    RecvSample -->|"Out of order"| StoreInBuffer["Store in buffer"]
    AddToOutput -->|"Batch complete"| Collate
    AddToOutput -->|"Batch incomplete"| CheckBuffer
    StoreInBuffer --> CheckBuffer
    Collate --> ReturnBatch["Return batch"]
```

Sources: [libDF/src/dataloader.rs:363-458](), [libDF/src/dataloader.rs:484-548]()

## Parallel Processing

One of the key features of the data loading pipeline is its efficient parallel processing architecture:

### Worker Thread Pool

The pipeline uses Rayon for parallel processing, creating a worker thread pool to handle sample loading and processing:

```mermaid
flowchart LR
    subgraph "Thread Pool"
        Worker1["Worker Thread 1"]
        Worker2["Worker Thread 2"]
        WorkerN["Worker Thread N"]
    end
    
    subgraph "Communication Channels"
        InChannel["Index Channel\n(sample indices)"]
        OutChannel["Output Channel\n(processed samples)"]
    end
    
    subgraph "Processing"
        GetSample["get_sample()"]
        ProcessSample["Process Sample\n(transforms, augmentation)"]
    end
    
    InChannel --> Worker1 & Worker2 & WorkerN
    Worker1 & Worker2 & WorkerN --> GetSample
    GetSample --> ProcessSample
    ProcessSample --> OutChannel
```

Sources: [libDF/src/dataloader.rs:237-294](), [libDF/src/dataloader.rs:154-163]()

### Sample Collation

Individual samples are collated into batches, handling variable-length audio by padding:

```mermaid
flowchart TD
    subgraph "Sample Collection"
        Samples["Individual Samples"]
    end
    
    subgraph "Collation Process"
        Extract["Extract Array Views"]
        Pad["Pad to Maximum Length"]
        Stack["Stack Arrays on Batch Dimension"]
    end
    
    subgraph "Batch Output"
        BatchStruct["DsBatch\n(speech, noisy, features)"]
    end
    
    Samples --> Extract
    Extract --> Pad
    Pad --> Stack
    Stack --> BatchStruct
```

Sources: [libDF/src/dataloader.rs:484-548](), [libDF/src/dataloader.rs:613-640]()

## Python Integration

The Rust DataLoader is integrated with Python and PyTorch through a binding layer:

### Python Bindings

The Python binding layer (`_FdDataLoader`) exposes the Rust DataLoader functionality to Python:

```mermaid
flowchart LR
    subgraph "Rust Implementation"
        RustLoader["DataLoader"]
    end
    
    subgraph "Python Binding"
        PyBind["_FdDataLoader"]
        Methods["start_epoch()\nget_batch()\ncleanup()"]
    end
    
    subgraph "Python Interface"
        PyAPI["Python Functions\n(NumPy Arrays)"]
    end
    
    RustLoader --> PyBind
    PyBind --> Methods
    Methods --> PyAPI
```

Sources: [pyDF-data/src/lib.rs:17-28](), [pyDF-data/src/lib.rs:72-294]()

### PyTorch Integration

The PyTorch integration layer (`PytorchDataLoader`) adds PyTorch-specific functionality:

```mermaid
flowchart TD
    subgraph "Python Binding"
        PyBind["_FdDataLoader"]
    end
    
    subgraph "PyTorch Layer"
        TorchLoader["PytorchDataLoader"]
        Batch["Batch Class"]
        PinMem["Pin Memory Thread"]
        Iterator["iter_epoch()"]
    end
    
    subgraph "Application"
        TrainingLoop["PyTorch Training Loop"]
    end
    
    PyBind --> TorchLoader
    TorchLoader --> Batch
    TorchLoader --> PinMem
    TorchLoader --> Iterator
    Iterator --> TrainingLoop
```

Sources: [pyDF-data/libdfdata/torch_dataloader.py:19-43](), [pyDF-data/libdfdata/torch_dataloader.py:65-144](), [pyDF-data/libdfdata/torch_dataloader.py:263-312]()

## Data Structure

### Sample and Batch Format

The data loading pipeline works with specifically structured audio data:

| Component | Description | Shape (Dimensions) |
|-----------|-------------|-------------------|
| `speech` | Clean speech spectrogram | `[batch, channels, time, frequency]` |
| `noisy` | Noisy speech spectrogram | `[batch, channels, time, frequency]` |
| `feat_erb` | ERB features | `[batch, channels, time, erb_bands]` |
| `feat_spec` | Spectral features | `[batch, channels, time, freq_bins]` |
| `lengths` | Original lengths of each sample | `[batch]` |
| `max_freq` | Maximum frequency per sample | `[batch]` |
| `snr` | Signal-to-noise ratio | `[batch]` |
| `gain` | Applied gain | `[batch]` |
| `ids` | Sample identifiers | `[batch]` |
| `timings` | Processing times | `[batch]` |

Sources: [libDF/src/dataloader.rs:572-586](), [pyDF-data/src/lib.rs:59-70](), [pyDF-data/libdfdata/torch_dataloader.py:19-43]()

## Configuration Options

The data loading pipeline provides numerous configuration options to tune performance and behavior:

### Performance-Related Options

| Option | Description | Default |
|--------|-------------|---------|
| `batch_size` | Number of samples per batch for training | Required |
| `batch_size_eval` | Number of samples per batch for evaluation | Same as `batch_size` |
| `num_threads` | Number of worker threads | Number of CPU cores |
| `prefetch` | Number of samples to prefetch | `batch_size * num_threads` |
| `pin_memory` | Whether to pin memory for faster GPU transfer | `True` if CUDA available |

### Behavior-Related Options

| Option | Description | Default |
|--------|-------------|---------|
| `drop_last` | Whether to drop the last batch if incomplete | `False` |
| `overfit` | Whether to use the same batch repeatedly for overfitting | `False` |
| `seed` | Random seed for reproducibility | `0` |
| `max_len_s` | Maximum audio length in seconds | `10.0` |

Sources: [libDF/src/dataloader.rs:90-139](), [pyDF-data/libdfdata/torch_dataloader.py:65-144]()

## Usage Examples

Here's how the data loading pipeline is typically used in a PyTorch training context:

1. **Initialize the data loader:**
   ```python
   dataloader = PytorchDataLoader(
       ds_dir="path/to/dataset",
       ds_config="path/to/config.json",
       sr=48000,
       batch_size=32,
       fft_size=960,
       hop_size=480,
       nb_erb=32,
       num_workers=4,
       pin_memory=True
   )
   ```

2. **Iterate over epochs:**
   ```python
   for epoch in range(num_epochs):
       for batch in dataloader.iter_epoch("train", epoch):
           # Process batch
           speech = batch.speech  # [B, C, T, F]
           noisy = batch.noisy    # [B, C, T, F]
           feat_erb = batch.feat_erb  # [B, C, T, ERB]
           # Training step
   ```

Sources: [pyDF-data/libdfdata/torch_dataloader.py:263-312]()

## Error Handling

The data loading pipeline includes robust error handling for various failure scenarios:

```mermaid
flowchart TD
    subgraph "Error Types"
        Timeout["Timeout Error"]
        DatasetTooSmall["Dataset Too Small Error"]
        ThreadError["Thread Join Error"]
        ShapeError["Shape Error"]
        SendError["Send Error"]
    end
    
    subgraph "Error Handling"
        Detection["Error Detection"]
        Cleanup["Resource Cleanup"]
        Propagation["Error Propagation"]
    end
    
    Detection --> Timeout & DatasetTooSmall & ThreadError & ShapeError & SendError
    Timeout & DatasetTooSmall & ThreadError & ShapeError & SendError --> Cleanup
    Cleanup --> Propagation
```

Sources: [libDF/src/dataloader.rs:20-52](), [pyDF-data/src/lib.rs:302-333](), [pyDF-data/libdfdata/torch_dataloader.py:219-227]()

## Performance Considerations

The data loading pipeline is designed to maximize throughput and minimize training bottlenecks:

1. **Parallel Processing**: Multiple worker threads process samples simultaneously
2. **Prefetching**: Samples are loaded ahead of time to keep the GPU busy
3. **Memory Pinning**: For PyTorch integration, memory can be pinned for faster GPU transfer
4. **Efficient Collation**: Samples are efficiently combined into batches with minimal overhead
5. **Timings Tracking**: The pipeline can track and report loading times for performance tuning

Sources: [libDF/src/dataloader.rs:154-163](), [pyDF-data/libdfdata/torch_dataloader.py:297-311]()

## Summary

The DeepFilterNet data loading pipeline provides an efficient, parallel system for loading and processing audio data for training and evaluation. By leveraging Rust's performance and safety features with Python's flexibility and PyTorch integration, the pipeline achieves high throughput while maintaining ease of use for researchers and developers.

---

# Page: Audio Transformations

# Audio Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libDF/src/transforms.rs](libDF/src/transforms.rs)
- [libDF/src/util.rs](libDF/src/util.rs)

</details>



This document provides detailed information about the various audio transformation techniques implemented in DeepFilterNet's Rust core. These transformations form the foundation of the speech enhancement pipeline, enabling efficient conversion between time and frequency domains, spectral manipulation, and feature extraction. For information about the data loading pipeline, see [Data Loading Pipeline](#3.2).

## Overview of Audio Transformations in DeepFilterNet

DeepFilterNet employs several critical audio transformations to convert raw audio signals into features suitable for neural network processing and then back to enhanced audio. These transformations are primarily implemented in the Rust core for performance reasons.

```mermaid
flowchart TD
    subgraph "Time Domain"
        AudioInput["Raw Audio Input"]
        AudioOutput["Enhanced Audio Output"]
    end
    
    subgraph "Frequency Domain"
        STFT["STFT Analysis"]
        SpectralFeatures["Spectral Features"]
        ERBFeatures["ERB Features"]
        EnhancedSpectrum["Enhanced Spectrum"]
        ISTFT["ISTFT Synthesis"]
    end
    
    subgraph "Additional Transformations"
        BandwidthExt["Bandwidth Extension"]
        Normalization["Feature Normalization"]
        Resampling["Audio Resampling"]
    end
    
    AudioInput --> STFT
    STFT --> SpectralFeatures
    STFT --> ERBFeatures
    SpectralFeatures --> |"NN Processing"| EnhancedSpectrum
    ERBFeatures --> |"NN Processing"| EnhancedSpectrum
    EnhancedSpectrum --> BandwidthExt
    EnhancedSpectrum --> Normalization
    EnhancedSpectrum --> ISTFT
    AudioInput --> Resampling
    ISTFT --> AudioOutput
```

Sources: [libDF/src/transforms.rs:146-219]()

## Time-Frequency Transformations

### Short-Time Fourier Transform (STFT)

The STFT is used to convert time-domain audio signals into frequency-domain representations, enabling spectral analysis and modification. In DeepFilterNet, STFT converts the input audio into complex spectrograms.

```mermaid
flowchart LR
    subgraph "STFT Process"
        direction TB
        InputAudio["Audio Frames"]
        Window["Apply Window Function"]
        FFT["Perform FFT"]
        ComplexSpectrogram["Complex Spectrogram"]
        
        InputAudio --> Window
        Window --> FFT
        FFT --> ComplexSpectrogram
    end
```

The STFT implementation takes input audio, divides it into overlapping frames, and applies FFT to each frame:

```
stft(input: ArrayView2<f32>, state: &mut DFState, reset: bool) -> Array3<Complex32>
```

Key features:
- Processes multi-channel audio (shape: `[Channels, Samples]`)
- Returns a complex spectrogram (shape: `[Channels, Time frames, Frequency bins]`)
- Handles reset of internal state buffers
- Manages padding for incomplete frames

Sources: [libDF/src/transforms.rs:147-189]()

### Inverse Short-Time Fourier Transform (ISTFT)

The ISTFT converts frequency-domain spectrograms back to time-domain audio signals, completing the enhancement process.

```mermaid
flowchart LR
    subgraph "ISTFT Process"
        direction TB
        ComplexSpectrogram["Complex Spectrogram"]
        IFFT["Perform IFFT"]
        Window["Apply Window Function"]
        OverlapAdd["Overlap-Add Synthesis"]
        OutputAudio["Audio Frames"]
        
        ComplexSpectrogram --> IFFT
        IFFT --> Window
        Window --> OverlapAdd
        OverlapAdd --> OutputAudio
    end
```

The ISTFT implementation:

```
istft(input: ArrayViewMut3<Complex32>, state: &mut DFState, reset: bool) -> Array2<f32>
```

Key features:
- Processes complex spectrograms (shape: `[Channels, Time frames, Frequency bins]`)
- Returns time-domain audio (shape: `[Channels, Samples]`)
- Handles reset of internal state buffers
- Performs overlap-add synthesis to reconstruct smooth audio signals

Sources: [libDF/src/transforms.rs:190-219]()

## Spectral Feature Transformations

### ERB (Equivalent Rectangular Bandwidth) Features

ERB features represent the spectral content of audio signals in a perceptually relevant way that mimics human auditory frequency perception. DeepFilterNet uses ERB features as key inputs to the neural network.

```mermaid
flowchart TB
    subgraph "ERB Feature Processing"
        direction LR
        ComplexSpectrogram["Complex Spectrogram"]
        ComputeBandCorr["compute_band_corr()"]
        ERBFeatures["ERB Features"]
        OptionalDB["Optional dB Conversion"]
        NormalizedERB["Normalized ERB Features"]
        
        ComplexSpectrogram --> ComputeBandCorr
        ComputeBandCorr --> ERBFeatures
        ERBFeatures --> OptionalDB
        OptionalDB --> NormalizedERB
    end
```

The ERB implementation:

```
erb(input: &ArrayView3<Complex32>, db: bool, erb_fb: &[usize]) -> Result<Array3<f32>>
```

Key features:
- Converts complex spectrograms to ERB-scale features
- Optionally converts to decibel (dB) scale
- Uses a filterbank (`erb_fb`) to define ERB bands
- Provides normalization options through the `erb_norm` function

Additional ERB-related functions:
- `erb_compr_with_output`: Compresses ERB features
- `apply_erb_gains`: Applies ERB gains to a complex spectrogram
- `erb_inv_with_output`: Performs inverse ERB transformation

Sources: [libDF/src/transforms.rs:221-330]()

## Fast Fourier Transform (FFT) Operations

DeepFilterNet employs optimized FFT implementations for transforming between time and frequency domains.

```mermaid
flowchart LR
    subgraph "FFT Operations"
        direction TB
        TimeInput["Time Domain Input"]
        FFTOp["fft()"]
        FreqOutput["Frequency Domain Output"]
        FreqInput["Frequency Domain Input"]
        IFFTOp["ifft()"]
        TimeOutput["Time Domain Output"]
        
        TimeInput --> FFTOp
        FFTOp --> FreqOutput
        FreqInput --> IFFTOp
        IFFTOp --> TimeOutput
    end
```

Key FFT functions:
- `fft`: Performs forward FFT transformation
- `fft_with_output`: FFT with pre-allocated output buffer
- `ifft`: Performs inverse FFT transformation
- `ifft_with_output`: IFFT with pre-allocated output buffer
- `FftTransform`: Structure managing FFT planner and scratch space

Sources: [libDF/src/transforms.rs:72-145]()

## Bandwidth Extension

DeepFilterNet implements bandwidth extension techniques to recover high-frequency components that might be missing due to downsampling or lossy compression.

```mermaid
flowchart TD
    subgraph "Bandwidth Extension"
        direction TB
        input["Input Spectrogram"]
        estimate["estimate_bandwidth()"]
        cutoffBin["Cutoff Frequency Bin"]
        extension["ext_bandwidth_spectral()"]
        output["Extended Spectrogram"]
        
        input --> estimate
        estimate --> cutoffBin
        input --> extension
        cutoffBin --> extension
        extension --> output
    end
```

Key bandwidth extension functions:
- `estimate_bandwidth`: Estimates the bandwidth of audio by analyzing spectral energy
- `ext_bandwidth_spectral`: Extends bandwidth via spectral translation
- `bw_filterbank`: Creates a filterbank for bandwidth estimation
- `rfftfreqs`: Computes FFT frequencies for a given configuration

The bandwidth estimation process works by:
1. Dividing frequency bins into bands (e.g., 0-8kHz, 8-10kHz, etc.)
2. Measuring energy in each band
3. Identifying the highest band with significant energy
4. Determining the appropriate cutoff frequency

The extension process copies spectral content from lower frequencies to extend higher frequencies.

Sources: [libDF/src/transforms.rs:446-579]()

## Audio Resampling

DeepFilterNet provides resampling functionality for both preprocessing and bandwidth control.

```mermaid
flowchart LR
    subgraph "Resampling Operations"
        direction TB
        InputAudio["Input Audio"]
        Resampler["FftFixedInOut Resampler"]
        ResampledAudio["Resampled Audio"]
        LowPass["low_pass_resample()"]
        
        InputAudio --> Resampler
        Resampler --> ResampledAudio
        InputAudio --> LowPass
        LowPass --> |"Downsample and Upsample"| ResampledAudio
    end
```

Key resampling functions:
- `resample`: General-purpose resampling using the `rubato` library's FFT-based resampler
- `low_pass_resample`: Low-pass filtering by downsampling and then upsampling

The resampling implementation:
- Handles multi-channel audio
- Uses FFT-based resampling for high quality results
- Processes audio in chunks for memory efficiency
- Preserves original audio length when needed

Sources: [libDF/src/transforms.rs:364-436]()

## Audio Filtering and Normalization

DeepFilterNet implements various filtering and normalization techniques to improve audio quality and prepare signals for neural network processing.

```mermaid
flowchart TD
    subgraph "Filtering and Normalization"
        direction TB
        InputAudio["Input Audio"]
        Biquad["Biquad Filtering"]
        RMS["RMS Normalization"]
        UnitNorm["Unit Normalization"]
        OutputAudio["Processed Audio"]
        
        InputAudio --> Biquad
        InputAudio --> RMS
        InputAudio --> UnitNorm
        Biquad --> OutputAudio
        RMS --> OutputAudio
        UnitNorm --> OutputAudio
    end
```

Key filtering and normalization functions:
- `biquad_norm_inplace`: Applies normalized biquad filter in-place
- `biquad_inplace`: Applies standard biquad filter in-place
- `rms_normalize`: Normalizes audio by root mean square value
- `unit_norm`: Applies unit normalization to complex spectrograms

Additional utility functions:
- `mix_f`: Mixes clean and noise audio with a specified SNR

Sources: [libDF/src/transforms.rs:21-70](), [libDF/src/transforms.rs:331-361]()

## Integration with DeepFilterNet Pipeline

The audio transformations described above are integrated into the DeepFilterNet pipeline to facilitate speech enhancement processing.

```mermaid
flowchart TD
    subgraph "DeepFilterNet Processing Pipeline"
        direction TB
        AudioInput["Noisy Audio Input"]
        STFT["stft()"]
        ComplexSpec["Complex Spectrogram"]
        ERB["erb()"]
        ERBFeatures["ERB Features"]
        ModelProcess["NN Model Processing"]
        MaskApply["apply_erb_gains()"]
        PostProcess["Bandwidth Extension"]
        ISTFT["istft()"]
        AudioOutput["Enhanced Audio"]
        
        AudioInput --> STFT
        STFT --> ComplexSpec
        ComplexSpec --> ERB
        ERB --> ERBFeatures
        ERBFeatures --> ModelProcess
        ModelProcess --> MaskApply
        ComplexSpec --> MaskApply
        MaskApply --> PostProcess
        PostProcess --> ISTFT
        ISTFT --> AudioOutput
    end
```

The transformations form a complete pipeline:
1. Raw audio is converted to the frequency domain via STFT
2. Spectral and ERB features are extracted
3. The neural network processes these features and predicts enhancement parameters
4. Enhancement is applied to the complex spectrogram
5. Optional post-processing like bandwidth extension is performed
6. Enhanced audio is synthesized via ISTFT

Sources: [libDF/src/transforms.rs:146-219](), [libDF/src/transforms.rs:221-330](), [libDF/src/transforms.rs:446-478]()

## Performance Considerations

The audio transformations in DeepFilterNet are implemented in Rust for high performance. Several optimizations are employed:

- In-place operations to reduce memory allocations
- Pre-allocated scratch buffers for FFT operations
- Vectorized operations via the `ndarray` library
- Efficient handling of multi-channel audio
- Chunk-based processing for memory efficiency with large audio files

Sources: [libDF/src/transforms.rs:100-115](), [libDF/src/transforms.rs:131-145](), [libDF/src/transforms.rs:376-436]()

## Conclusion

The audio transformations in DeepFilterNet provide a comprehensive toolkit for speech enhancement processing. By efficiently converting between time and frequency domains, extracting perceptually relevant features, and applying various signal processing techniques, these transformations enable the neural network models to effectively enhance speech quality.

---

# Page: Neural Network Models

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

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DeepFilterNet/df/loss.py](DeepFilterNet/df/loss.py)
- [DeepFilterNet/df/stoi.py](DeepFilterNet/df/stoi.py)
- [DeepFilterNet/df/train.py](DeepFilterNet/df/train.py)
- [scripts/copy_datadir.py](scripts/copy_datadir.py)
- [scripts/has_continue_file.py](scripts/has_continue_file.py)
- [scripts/sbatch_test_voicebank.sh](scripts/sbatch_test_voicebank.sh)
- [scripts/sbatch_train.sh](scripts/sbatch_train.sh)
- [scripts/set_batch_size.py](scripts/set_batch_size.py)
- [scripts/setup_env.sh](scripts/setup_env.sh)

</details>



## Overview and Purpose

The Training System for DeepFilterNet provides a comprehensive framework for training speech enhancement neural networks. This system handles data loading, model optimization, loss calculation, and evaluation of model performance during training.

This document covers the core training pipeline, optimization strategies, and configuration options used to train DeepFilterNet models. For information about the neural network architecture, see [Neural Network Models](#4) and for information about the specific loss functions, see [Loss Functions](#5.1).

Sources: [DeepFilterNet/df/train.py:46-322]()

## Training Architecture

The training system consists of several interconnected components that work together to efficiently train speech enhancement models. The following diagram illustrates the high-level architecture:

```mermaid
flowchart TD
    subgraph "Configuration"
        config["Config System\nTraining/Loss Parameters"]
        CmdArgs["Command Line Arguments"]
    end
    
    subgraph "Data Pipeline"
        DataLoader["PytorchDataLoader\nlibdfdata"]
        Augment["Data Augmentations\nReverb, Clipping, etc."]
        Batch["Batch Processing"]
    end
    
    subgraph "Training Loop"
        Epoch["run_epoch()\nTraining Iterations"]
        Forward["Model Forward Pass\nERB, Mask, DF"]
        Loss["Loss Calculation\nMulti-Component Loss"]
        Backward["Backpropagation\nGradient Clipping"]
        Optim["Optimizer Step\nAdam/AdamW"]
    end
    
    subgraph "Optimization"
        LRScheduler["Learning Rate Scheduler\ncosine_scheduler()"]
        WDScheduler["Weight Decay Scheduler"]
    end
    
    subgraph "Checkpointing"
        Save["write_cp()\nSave Checkpoint"]
        Load["load_model()\nLoad Checkpoint"]
        EarlyStopping["Early Stopping\ncheck_patience()"]
    end
    
    subgraph "Evaluation"
        Metrics["Metrics Calculation\nLoss, STOI, SDR"]
        LogMetrics["log_metrics()\nSummary Writing"]
    end
    
    CmdArgs --> config
    config --> DataLoader
    config --> Optim
    config --> LRScheduler
    config --> Loss
    
    DataLoader --> Augment
    Augment --> Batch
    Batch --> Epoch
    
    Epoch --> Forward
    Forward --> Loss
    Loss --> Backward
    Backward --> Optim
    Optim --> Epoch
    
    LRScheduler --> Optim
    WDScheduler --> Optim
    
    Epoch --> Metrics
    Metrics --> LogMetrics
    Epoch --> Save
    Load --> Epoch
    Metrics --> EarlyStopping
    EarlyStopping --> Epoch
```

Sources: [DeepFilterNet/df/train.py:46-322](), [DeepFilterNet/df/train.py:324-457]()

## Training Workflow

The training system follows a structured workflow to train and evaluate DeepFilterNet models:

```mermaid
sequenceDiagram
    participant CLI as Command Line Interface
    participant Config as Configuration System
    participant Data as Data Loader
    participant Train as Training Loop
    participant Model as DeepFilterNet Model
    participant Loss as Loss Functions
    participant CP as Checkpoint System
    
    CLI->>Config: Parse arguments and load config
    Config->>Data: Configure data pipeline
    Config->>Model: Load or initialize model
    Config->>Loss: Set up loss components
    
    loop For each epoch
        Train->>Data: Request batch
        Data->>Data: Load and augment data
        Data->>Train: Return batch
        Train->>Model: Forward pass
        Model->>Train: Return enhanced audio
        Train->>Loss: Calculate losses
        Loss->>Train: Return combined loss
        Train->>Model: Backpropagate gradients
        Train->>Model: Update parameters
        
        alt Validation frequency reached
            Train->>Data: Request validation batch
            Train->>Model: Evaluation mode
            Model->>Train: Return predictions
            Train->>Loss: Calculate validation metrics
            Train->>CP: Save checkpoint if improved
            CP->>CP: Check early stopping criteria
        end
    end
    
    Train->>CP: Load best model
    Train->>Data: Request test batch
    Train->>Model: Final evaluation
    Train->>CLI: Report final metrics
```

Sources: [DeepFilterNet/df/train.py:46-322]()

## Command Line Interface

The training system is invoked through a command line interface that accepts several key arguments:

| Argument | Description | Required |
|----------|-------------|----------|
| `data_config_file` | Path to dataset configuration file | Yes |
| `data_dir` | Directory containing HDF5 data files | Yes |
| `base_dir` | Directory to store logs and checkpoints | Yes |
| `--host-batchsize-config` | Path to host-specific batch size configuration | No |
| `--no-resume` | Disable checkpoint resumption | No |
| `--log-level` | Logger verbosity level | No |
| `--debug` | Enable debug mode | No |

Sources: [DeepFilterNet/df/train.py:50-74](), [scripts/sbatch_train.sh:187-193]()

## Data Loading System

The data loading system uses the `PytorchDataLoader` from the `libdfdata` Rust library, providing efficient data loading and preprocessing for training:

```mermaid
flowchart LR
    subgraph "Data Sources"
        HDF5Files["HDF5 Audio Files"]
        DsConfig["Dataset Configuration"]
    end
    
    subgraph "DataLoader"
        LoadData["Load Audio"]
        STFT["Compute STFT"]
        ERB["ERB Features"]
        Spec["Spectral Features"]
        Augmentations["Apply Augmentations\nReverb, Clipping, etc."]
        BatchForm["Form Mini-batches"]
    end
    
    subgraph "Training Input"
        NoisySpec["Noisy Spectrogram"]
        CleanSpec["Clean Spectrogram"]
        Features["ERB/Spectral Features"]
        SNR["Ground Truth SNRs"]
    end
    
    HDF5Files --> LoadData
    DsConfig --> LoadData
    LoadData --> STFT
    STFT --> ERB
    STFT --> Spec
    LoadData --> Augmentations
    Augmentations --> STFT
    ERB --> BatchForm
    Spec --> BatchForm
    STFT --> BatchForm
    
    BatchForm --> NoisySpec
    BatchForm --> CleanSpec
    BatchForm --> Features
    BatchForm --> SNR
```

Key features of the data loading system:

- Data is stored in HDF5 files containing clean speech, noise, and room impulse responses
- On-the-fly mixing of speech and noise at various SNR levels
- Augmentations include reverb, clipping, bandwidth extension, and more
- Efficient loading with prefetching and parallel processing
- Support for copying data to local storage for faster access

Sources: [DeepFilterNet/df/train.py:137-168](), [scripts/copy_datadir.py:153-232]()

## Optimization Strategy

The training system employs several optimization strategies to improve training efficiency and effectiveness:

### Optimizer Configuration

The system supports multiple optimizer types with configurable parameters:

| Optimizer | Parameters |
|-----------|------------|
| Adam      | Learning rate, weight decay, betas, amsgrad |
| AdamW     | Learning rate, weight decay, betas, amsgrad |
| SGD       | Learning rate, momentum, nesterov, weight decay |
| RMSprop   | Learning rate, momentum, weight decay |

Sources: [DeepFilterNet/df/train.py:474-512]()

### Learning Rate Scheduling

The learning rate is managed through a cosine scheduler that supports:

- Warmup periods with configurable initial values
- Cycle length and multiplier for repeated cycles
- Customizable minimum learning rate

```mermaid
graph LR
    subgraph "LR Schedule Parameters"
        warmup["Warmup Epochs"]
        lr["Base Learning Rate"]
        lr_min["Minimum LR"]
        cycle_mul["Cycle Multiplier"]
        cycle_decay["Cycle Decay"]
    end
    
    subgraph "Scheduler Components"
        setup_lrs["setup_lrs()"]
        cosine["cosine_scheduler()"]
        apply["Apply to Optimizer"]
    end
    
    warmup --> setup_lrs
    lr --> setup_lrs
    lr_min --> setup_lrs
    cycle_mul --> setup_lrs
    cycle_decay --> setup_lrs
    
    setup_lrs --> cosine
    cosine --> apply
```

Sources: [DeepFilterNet/df/train.py:515-536]()

### Weight Decay Scheduling

Similar to learning rate, weight decay can also be scheduled:

- Configurable starting and ending values
- Cosine schedule between start and end values

Sources: [DeepFilterNet/df/train.py:539-553]()

### Batch Size Scheduling

The system supports dynamic batch size scheduling during training:

- Gradually increase batch size as training progresses
- Define schedule points with epoch/batch size pairs
- Automatically updates learning rate scheduling to match

Sources: [DeepFilterNet/df/train.py:170-186](), [DeepFilterNet/df/train.py:232-246]()

## Training Loop

The core of the training system is the `run_epoch()` function, which handles the execution of a single training, validation, or test epoch:

```mermaid
flowchart TD
    Start["Start Epoch"] --> SetMode["Set Model Mode\ntrain() or eval()"]
    SetMode --> LoadBatch["Load Next Batch"]
    LoadBatch --> ForwardPass["Forward Pass\nmodel.forward()"]
    ForwardPass --> ComputeLoss["Compute Loss\nlosses.forward()"]
    
    ComputeLoss --> IsTraining{"Is Training?"}
    IsTraining -- Yes --> Backward["Backward Pass\nerr.backward()"]
    IsTraining -- No --> LogMetrics["Log Metrics"]
    
    Backward --> ClipGradients["Clip Gradients\nclip_grad_norm_()"]
    ClipGradients --> OptStep["Optimizer Step\nopt.step()"]
    OptStep --> DetachHidden["Detach Hidden States"]
    DetachHidden --> LogFreq{"Log Frequency\nReached?"}
    
    LogFreq -- Yes --> LogMetrics
    LogFreq -- No --> NextBatch{"More\nBatches?"}
    LogMetrics --> NextBatch
    
    NextBatch -- Yes --> LoadBatch
    NextBatch -- No --> EndEpoch["End Epoch\nReturn Average Loss"]
```

Key aspects of the training loop:

1. Model state is set to training or evaluation mode
2. Data batches are loaded from the DataLoader
3. Forward pass processes inputs through the model
4. Loss is computed from model outputs
5. For training, gradients are computed and parameters updated
6. Gradient clipping prevents exploding gradients
7. Metrics are logged at configurable intervals
8. Hidden states are detached for RNN stability

Sources: [DeepFilterNet/df/train.py:324-457]()

## Loss System

The loss system combines multiple specialized loss components to train the model effectively:

```mermaid
flowchart LR
    subgraph "Input"
        Clean["Clean Audio"]
        Noisy["Noisy Audio"] 
        Enhanced["Enhanced Audio"]
        Mask["Estimated Mask"]
        LSNR["Local SNR Estimate"]
    end
    
    subgraph "Loss Components"
        MaskL["MaskLoss\nCompares masks"]
        SpecL["SpectralLoss\nMagnitude + Complex"]
        MRSpecL["MultiResSpecLoss\nMulti-resolution STFT"]
        SDRL["SdrLoss\nSignal-to-Distortion Ratio"]
        LSNRL["LocalSnrLoss\nSNR Estimation"]
    end
    
    subgraph "Output"
        CombLoss["Combined Loss"]
    end
    
    Clean --> MaskL
    Noisy --> MaskL
    Mask --> MaskL
    
    Clean --> SpecL
    Enhanced --> SpecL
    
    Clean --> MRSpecL
    Enhanced --> MRSpecL
    
    Clean --> SDRL
    Enhanced --> SDRL
    
    LSNR --> LSNRL
    
    MaskL --> CombLoss
    SpecL --> CombLoss
    MRSpecL --> CombLoss
    SDRL --> CombLoss
    LSNRL --> CombLoss
```

Each loss component is configurable through the configuration system, allowing flexible experimentation with different loss combinations.

Sources: [DeepFilterNet/df/loss.py:749-804](), [DeepFilterNet/df/train.py:460-471]()

## Checkpointing and Resumption

The training system includes robust checkpointing and resumption capabilities:

- Regular checkpoints saved during training
- Best model tracking based on validation metrics
- Early stopping to prevent overfitting
- Training resumption from interruptions
- Support for scheduled job termination and resubmission

```mermaid
flowchart TD
    Training["Training Loop"] --> SaveCP["Save Checkpoint\nwrite_cp()"]
    SaveCP --> BestModel{"Improved\nMetric?"}
    BestModel -- Yes --> SaveBest["Save as Best Model"]
    BestModel -- No --> PatienceCheck{"Patience\nExceeded?"}
    SaveBest --> PatienceCheck
    
    PatienceCheck -- Yes --> StopTraining["Stop Training"]
    PatienceCheck -- No --> ContinueTraining["Continue Training"]
    
    TimeOut["Timeout Signal\nSIGUSR1"] --> HandleSignal["Signal Handler"]
    HandleSignal --> WriteContinueFile["Write Continue File"]
    WriteContinueFile --> ExitTraining["Exit Training"]
    ExitTraining --> CheckContinue["Check Continue File"]
    CheckContinue -- Exists --> Resubmit["Resubmit Job"]
    CheckContinue -- Not Found --> End["End Training"]
```

Sources: [DeepFilterNet/df/train.py:267-288](), [scripts/sbatch_train.sh:145-180](), [scripts/has_continue_file.py:7-18]()

## Evaluation During Training

The training system regularly evaluates model performance using various metrics:

| Metric | Description |
|--------|-------------|
| Loss   | Combined training loss |
| STOI   | Short-Time Objective Intelligibility |
| SDR    | Signal-to-Distortion Ratio |
| Component Losses | Individual loss component values |
| SNR-specific metrics | Metrics calculated per input SNR level |

Evaluation happens at the end of each epoch on both validation and test sets, and metrics are logged for monitoring training progress.

Sources: [DeepFilterNet/df/loss.py:814-862](), [DeepFilterNet/df/stoi.py:163-231]()

## Cluster Training Support

The training system supports deployment on compute clusters using SLURM:

- Host-specific batch size configuration
- Data copying to local storage for faster access
- Graceful handling of job time limits
- Automatic job resubmission
- Resource specification (CPU, GPU, memory)

```mermaid
flowchart TD
    Submit["sbatch_train.sh\nJob Submission"] --> Setup["Setup Environment"]
    Setup --> CopyData["Copy Data to Local Storage"]
    CopyData --> StartTraining["Start Training Script"]
    StartTraining --> TrainingRunning["Training Running"]
    
    TimeLimit["Time Limit Approaching"] --> SendSignal["Send SIGUSR1 Signal"]
    SendSignal --> HandleSignal["Signal Handler"]
    HandleSignal --> TrainingScript["Training Script"]
    TrainingScript --> WriteContinue["Write Continue File"]
    WriteContinue --> Exit["Exit Training"]
    
    Exit --> CheckContinue["Check for Continue File"]
    CheckContinue -- Exists --> Resubmit["Resubmit Job"]
    CheckContinue -- Not Found --> CleanupData["Cleanup Data"]
    Resubmit --> NewJob["New Job Starts"]
    
    TrainingRunning -- Completes --> CleanupData
```

Sources: [scripts/sbatch_train.sh:1-200](), [scripts/setup_env.sh:1-109](), [scripts/copy_datadir.py:153-232]()

## Configuration System

The training system uses a flexible configuration system that manages all training parameters:

- Configuration files store default parameters
- Command-line overrides for experimentation
- Host-specific configurations for different hardware
- Environment variable integration
- Automatic saving of configurations used for training

Key configuration categories include:

1. **Training Parameters**: Batch size, epochs, learning rates
2. **Model Configuration**: Architecture, layers, dimensions
3. **Loss Components**: Weights for different loss terms
4. **Data Augmentation**: Augmentation probabilities and parameters
5. **Optimization**: Optimizer type, momentum, weight decay

Sources: [DeepFilterNet/df/train.py:90-92](), [scripts/set_batch_size.py:8-98]()

## Debug and Monitoring Features

The training system includes several features to aid debugging and monitoring:

- Configurable logging levels (trace, debug, info, error)
- Timing logs for data loading and processing
- Gradient clipping and anomaly detection
- Example audio summary writing
- NaN checking and reporting
- Detailed component-wise loss reporting

Sources: [DeepFilterNet/df/train.py:423-456](), [DeepFilterNet/df/train.py:557-593]()

---

# Page: Loss Functions

# Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DeepFilterNet/df/loss.py](DeepFilterNet/df/loss.py)
- [DeepFilterNet/df/stoi.py](DeepFilterNet/df/stoi.py)
- [DeepFilterNet/df/train.py](DeepFilterNet/df/train.py)

</details>



This page documents the loss functions used to train the DeepFilterNet speech enhancement models. Loss functions are a critical component of the training system as they define the optimization objectives for the neural network. DeepFilterNet employs a flexible combination of multiple loss functions across spectral, time, and masking domains to achieve high-quality speech enhancement. For information about the training system as a whole, see [Training System](#5).

## Overview

DeepFilterNet employs a modular loss system that combines multiple complementary loss functions with configurable weights. This approach allows the model to optimize for different aspects of speech enhancement simultaneously.

```mermaid
flowchart TD
    subgraph "Loss Components"
        M["Mask-based Losses"]
        S["Spectral Losses"]
        T["Time-domain Losses"]
        O["Other Specialized Losses"]
    end
    
    subgraph "Loss Wrapper"
        L["Loss Class"]
    end
    
    subgraph "Training System"
        TR["Training Loop"]
    end
    
    M --> L
    S --> L
    T --> L
    O --> L
    
    L --> TR
```

Sources: [DeepFilterNet/df/loss.py:651-804](), [DeepFilterNet/df/train.py:460-471]()

## Loss Class Wrapper

The `Loss` class serves as a centralized wrapper that configures, initializes, and combines all individual loss components. It reads configuration values from the project's config system and initializes the necessary loss function objects with appropriate weights.

```mermaid
classDiagram
    class Loss {
        +istft: Optional[Istft]
        +lsnr: LocalSnrTarget
        +ml: MaskLoss/MaskSpecLoss
        +sl: SpectralLoss
        +mrsl: MultiResSpecLoss
        +sdrl: SdrLoss/SegSdrLoss
        +lsnrl: LocalSnrLoss
        +asrl: ASRLoss
        +forward(clean, noisy, enhanced, mask, lsnr, snrs)
        +reset_summaries()
        +get_summaries()
        +store_summaries()
    }
    
    Loss --> "0..1" SpectralLoss
    Loss --> "0..1" MultiResSpecLoss
    Loss --> "0..1" MaskLoss
    Loss --> "0..1" MaskSpecLoss
    Loss --> "0..1" SdrLoss
    Loss --> "0..1" SegSdrLoss
    Loss --> "0..1" LocalSnrLoss
    Loss --> "0..1" ASRLoss
    Loss --> "1" LocalSnrTarget
```

During the forward pass, the `Loss` class:
1. Receives clean, noisy, and enhanced spectrograms, along with masking and SNR information
2. Computes individual loss components based on their respective weights 
3. Combines the loss components into a final loss value
4. Optionally stores summary metrics for logging

Sources: [DeepFilterNet/df/loss.py:651-804](), [DeepFilterNet/df/train.py:380-390]()

## Mask-based Losses

Mask-based losses optimize the quality of the time-frequency masks used for speech enhancement. These losses work in the Equivalent Rectangular Bandwidth (ERB) domain which represents frequencies in a way that models human auditory perception.

### MaskLoss

The `MaskLoss` class computes losses based on the quality of the estimated mask, supporting multiple mask types:

- **Ideal Amplitude Mask (IAM)**: Ratio of the clean speech magnitude to the noisy magnitude
- **Ideal Ratio Mask (IRM)**: Ratio of the clean speech magnitude to the sum of clean and noise magnitudes
- **Wiener Gain (WG)**: Ratio of the clean speech power to the noisy power

```mermaid
flowchart LR
    subgraph "Input"
        NSpec["Noisy Spectrogram"]
        CSpec["Clean Spectrogram"]
        Mask["Predicted Mask"]
    end
    
    subgraph "MaskLoss Processing"
        TM["Target Mask\nComputation"]
        ERB["ERB Domain\nTransformation"]
        ELoss["Element-wise\nLoss Calculation"]
        WL["Optional\nWeighting"]
    end
    
    subgraph "Output"
        Loss["Loss Value"]
    end
    
    NSpec --> TM
    CSpec --> TM
    TM --> ERB
    Mask --> ERB
    ERB --> ELoss
    ELoss --> WL
    WL --> Loss
```

Sources: [DeepFilterNet/df/loss.py:180-277]()

### MaskSpecLoss

`MaskSpecLoss` evaluates the mask by applying it to the noisy spectrogram and comparing the result with the clean spectrogram. It operates directly on spectrograms rather than mask values.

Sources: [DeepFilterNet/df/loss.py:280-294]()

## Spectral Losses

Spectral losses operate in the frequency domain and are designed to improve spectral characteristics of the enhanced speech.

### SpectralLoss

The `SpectralLoss` class computes the MSE loss between the enhanced and clean spectrograms. It supports:

- Magnitude component loss
- Complex component loss (real and imaginary parts)
- Gamma compression to emphasize different parts of the spectrum
- Optional increased weighting for underestimation errors

Sources: [DeepFilterNet/df/loss.py:137-177]()

### MultiResSpecLoss

The `MultiResSpecLoss` class extends spectral loss computation across multiple spectral resolutions. It:

- Applies different FFT sizes to capture both time and frequency details
- Computes the loss at each resolution and combines them
- Optionally includes complex components in the loss computation

This approach helps the model capture both fine temporal details and spectral characteristics.

```mermaid
flowchart TD
    subgraph "Inputs"
        ETime["Enhanced Time-domain\nSignal"]
        CTime["Clean Time-domain\nSignal"]
    end
    
    subgraph "Multi-resolution Processing"
        STFT1["STFT with\nFFT Size 1"]
        STFT2["STFT with\nFFT Size 2"]
        STFT3["STFT with\nFFT Size 3"]
        
        Loss1["Loss at\nResolution 1"]
        Loss2["Loss at\nResolution 2"]
        Loss3["Loss at\nResolution 3"]
    end
    
    subgraph "Output"
        CombLoss["Combined Loss"]
    end
    
    ETime --> STFT1
    ETime --> STFT2
    ETime --> STFT3
    
    CTime --> STFT1
    CTime --> STFT2
    CTime --> STFT3
    
    STFT1 --> Loss1
    STFT2 --> Loss2
    STFT3 --> Loss3
    
    Loss1 --> CombLoss
    Loss2 --> CombLoss
    Loss3 --> CombLoss
```

Sources: [DeepFilterNet/df/loss.py:95-134]()

## Time-domain Losses

Time-domain losses operate on the waveforms directly and are important for ensuring that the enhanced speech sounds natural to human listeners.

### SdrLoss

The `SdrLoss` computes the negative scale-invariant signal-to-distortion ratio (SI-SDR) between the enhanced and clean speech signals. SI-SDR is a common metric for evaluating speech enhancement quality.

Sources: [DeepFilterNet/df/loss.py:368-378]()

### SegSdrLoss

The `SegSdrLoss` extends the SDR loss by computing it over segments of the signal rather than the entire signal. This enables the loss to capture temporal variations in signal quality.

```mermaid
flowchart LR
    subgraph "Input"
        ET["Enhanced Time-domain Signal"]
        CT["Clean Time-domain Signal"]
    end
    
    subgraph "Segmental Processing"
        Win["Windowing"]
        SDR["SI-SDR Calculation\nfor Each Segment"]
        Avg["Average Across\nSegments"]
    end
    
    subgraph "Output"
        Loss["Negative SDR Loss"]
    end
    
    ET --> Win
    CT --> Win
    Win --> SDR
    SDR --> Avg
    Avg --> Loss
```

Sources: [DeepFilterNet/df/loss.py:381-405]()

## Specialized Losses

DeepFilterNet includes several specialized loss functions for specific aspects of speech enhancement.

### LocalSnrLoss

The `LocalSnrLoss` optimizes the model's ability to estimate the local signal-to-noise ratio (SNR) in each time frame. This estimation is used to guide the enhancement process.

Sources: [DeepFilterNet/df/loss.py:408-416]()

### DfAlphaLoss

The `DfAlphaLoss` penalizes the use of deep filtering in very noisy segments where it might introduce artifacts. It uses a mapping function that increases the penalty as the local SNR decreases below a threshold.

Sources: [DeepFilterNet/df/loss.py:297-342]()

### ASRLoss

The `ASRLoss` leverages an automatic speech recognition (ASR) model to guide the enhancement. It computes the loss based on:
- Differences in ASR embeddings between enhanced and clean speech
- Cross-entropy or CTC loss based on ASR token predictions

This loss helps ensure that the enhanced speech maintains linguistic content that's important for recognition tasks.

Sources: [DeepFilterNet/df/loss.py:419-648]()

## Loss Configuration

Loss functions in DeepFilterNet are configured through a configuration file. Each loss component has its own section in the config and factors that control its weight in the combined loss.

| Loss Component | Config Section | Weight Parameter | Description |
|----------------|----------------|------------------|-------------|
| Mask Loss | `MaskLoss` | `factor` | Controls mask quality |
| Spectral Loss | `SpectralLoss` | `factor_magnitude`, `factor_complex` | Spectral domain fidelity |
| Multi-resolution Spectral Loss | `MultiResSpecLoss` | `factor` | Multi-scale spectral quality |
| SDR Loss | `SdrLoss` | `factor` | Time-domain signal quality |
| LocalSnr Loss | `LocalSnrLoss` | `factor` | Local SNR estimation accuracy |
| ASR Loss | `ASRLoss` | `factor`, `factor_lm` | Speech recognition quality |

Sources: [DeepFilterNet/df/loss.py:672-747]()

## Integration with Training System

The loss system integrates with the training loop through the `Loss` class wrapper. During training:

1. The model produces enhanced spectrograms, masks, and local SNR estimates
2. These outputs, along with clean and noisy references, are passed to the `Loss` object
3. The combined loss is computed and used for backpropagation
4. Summary metrics are stored for logging and evaluation

```mermaid
sequenceDiagram
    participant TL as "Training Loop"
    participant M as "DeepFilterNet Model"
    participant L as "Loss Wrapper"
    participant IS as "Individual Loss Components"
    
    TL->>M: Forward pass with noisy input
    M->>TL: Return enhanced spectrogram, mask, lSNR
    TL->>L: Pass model outputs, clean and noisy references
    L->>IS: Compute individual loss components
    IS->>L: Return loss values
    L->>TL: Return combined loss
    TL->>TL: Backward pass, update model
```

Sources: [DeepFilterNet/df/train.py:323-456]()

## Evaluation Metrics

Beyond training losses, the system computes additional metrics during evaluation to assess enhancement quality:

- **STOI (Short-Time Objective Intelligibility)**: Measures speech intelligibility
- **SI-SDR (Scale-Invariant Signal-to-Distortion Ratio)**: Measures overall signal quality

These metrics are computed per SNR level to evaluate performance across different noise conditions.

Sources: [DeepFilterNet/df/loss.py:814-862](), [DeepFilterNet/df/stoi.py:163-231]()

## Summary

DeepFilterNet's loss system combines multiple complementary loss functions to optimize different aspects of speech enhancement:

- **Spectral domain losses** ensure frequency-domain fidelity
- **Time-domain losses** maintain signal quality and intelligibility
- **Mask-based losses** guide the masking process
- **Specialized losses** address specific enhancement challenges

This multi-objective approach ensures that the trained model performs well across various metrics and listening conditions. The configurable weights allow researchers to experiment with different optimization priorities to achieve the best results for specific use cases.

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DeepFilterNet/df/evaluation_utils.py](DeepFilterNet/df/evaluation_utils.py)
- [DeepFilterNet/df/io.py](DeepFilterNet/df/io.py)
- [DeepFilterNet/df/scripts/dnsmos_dns5.py](DeepFilterNet/df/scripts/dnsmos_dns5.py)
- [DeepFilterNet/df/scripts/print_model.py](DeepFilterNet/df/scripts/print_model.py)
- [DeepFilterNet/df/scripts/test_df.py](DeepFilterNet/df/scripts/test_df.py)
- [DeepFilterNet/df/scripts/test_dns_2020.py](DeepFilterNet/df/scripts/test_dns_2020.py)
- [DeepFilterNet/df/scripts/test_noisy_dnsmos.py](DeepFilterNet/df/scripts/test_noisy_dnsmos.py)
- [DeepFilterNet/df/scripts/test_voicebank_demand.py](DeepFilterNet/df/scripts/test_voicebank_demand.py)
- [libDF/src/logging.rs](libDF/src/logging.rs)

</details>



The DeepFilterNet Evaluation Framework provides a comprehensive system for assessing speech enhancement model performance using objective metrics. This framework enables automated testing against standard datasets, facilitates model comparisons with established benchmarks, and supports both single-file and batch evaluations.

## Overview

```mermaid
flowchart TB
    subgraph "Evaluation Process"
        Input["Audio Input\n(Clean/Noisy Pairs or Noisy Only)"]
        EvalLoop["Evaluation Loop"]
        Metrics["Speech Quality Metrics"]
        Output["Results\n(Console, CSV, etc.)"]
    end

    Input --> EvalLoop
    EvalLoop --> |"Process Each File"| Model
    Model --> |"Enhanced Audio"| Metrics
    Input --> |"Reference Audio"| Metrics
    Metrics --> Output
    
    subgraph "Model"
        LoadModel["Model Loading"]
        DFState["DF State"]
        Enhance["Enhancement Process"]
    end

    class EvalLoop,Metrics,Output,Model emphasis
```

Sources: [DeepFilterNet/df/evaluation_utils.py:90-149](), [DeepFilterNet/df/scripts/test_voicebank_demand.py:12-49]()

The evaluation framework allows for systematic comparison of speech enhancement models using standardized metrics like STOI, PESQ, SI-SDR, Composite metrics, and DNSMOS. It provides specialized evaluation loops for different scenarios, including reference-based evaluation and reference-free evaluation.

## Core Metrics System

```mermaid
classDiagram
    class Metric {
        <<abstract>>
        +name: Union[str, List[str]]
        +sr: int
        +enh_values: Dict
        +noisy_values: Dict
        +add(clean, enhanced, noisy, fn)
        +compute_metric(clean, degraded)*
        +mean(): Dict
        +flattend(): Dict
    }
    
    class MPMetric {
        +pool: Pool
        +worker_results: deque
        +is_joined: bool
        +add(clean, enhanced, noisy, fn)
        +join_pool()
    }
    
    class NoisyMetric {
        +add(enhanced, noisy, fn)
        +compute_metric(degraded)*
    }
    
    Metric <|-- MPMetric
    MPMetric <|-- NoisyMetric
    MPMetric <|-- StoiMetric
    MPMetric <|-- PesqMetric
    MPMetric <|-- CompositeMetric
    MPMetric <|-- SiSDRMetric
    NoisyMetric <|-- DnsMos5Metric
    NoisyMetric <|-- DnsMosP835LocalMetric
```

Sources: [DeepFilterNet/df/evaluation_utils.py:277-555]()

The metrics system is built on a class hierarchy that allows for consistent interface with multiprocessing capabilities. The base `Metric` class defines the common interface, while specific implementations handle different evaluation methodologies.

### Available Metrics

| Metric Type | Description | Implementation |
|-------------|-------------|----------------|
| STOI | Short-Time Objective Intelligibility | `StoiMetric` |
| PESQ | Perceptual Evaluation of Speech Quality | `PesqMetric` |
| SI-SDR | Scale-Invariant Signal-to-Distortion Ratio | `SiSDRMetric` |
| Composite | Combined metrics (PESQ, CSIG, CBAK, COVL, SSNR) | `CompositeMetric` |
| DNSMOS v1 | DNS Mean Opinion Score (original) | `DnsMosP835LocalMetric` |
| DNSMOS v5 | DNS Mean Opinion Score (latest version) | `DnsMos5Metric` |

Sources: [DeepFilterNet/df/evaluation_utils.py:78-87](), [DeepFilterNet/df/evaluation_utils.py:427-555]()

## Evaluation Loops

The framework provides three main evaluation loop functions:

### Reference-Based Evaluation

```python
evaluation_loop(
    df_state: DF,                  # DeepFilter state
    model,                         # PyTorch model
    clean_files: List[str],        # Clean reference files
    noisy_files: List[str],        # Noisy input files
    metrics: List[str],            # Metrics to compute
    save_audio_callback: Optional, # Callback to save enhanced audio
    n_workers: int,                # Multiprocessing workers
    csv_path_enh: Optional[str],   # Path to save enhanced metrics
    csv_path_noisy: Optional[str], # Path to save noisy metrics
    noisy_metric: bool             # Whether to compute metrics on noisy inputs
)
```

Sources: [DeepFilterNet/df/evaluation_utils.py:90-149]()

This function enhances noisy audio with the provided model and computes metrics between the enhanced audio and the clean reference.

### No-Reference Evaluation (DNSMOS)

```python
evaluation_loop_dns(
    df_state: DF,                  # DeepFilter state
    model,                         # PyTorch model
    noisy_files: List[str],        # Noisy input files
    metrics: List[str],            # Metrics to compute (v1 or v5)
    save_audio_callback: Optional, # Callback to save enhanced audio 
    n_workers: int,                # Multiprocessing workers
    eval_noisy: bool,              # Whether to evaluate noisy inputs
    csv_path_enh: Optional[str],   # Path to save enhanced metrics
    csv_path_noisy: Optional[str]  # Path to save noisy metrics
)
```

Sources: [DeepFilterNet/df/evaluation_utils.py:208-259]()

This function is specialized for DNSMOS evaluation, which doesn't require clean references.

### Pre-Enhanced Audio Evaluation

```python
evaluation_loop_dir_only(
    clean_files: List[str],        # Clean reference files
    enh_files: List[str],          # Enhanced audio files
    noisy_files: List[str],        # Noisy input files (optional)
    metrics: List[str],            # Metrics to compute
    n_workers: int,                # Multiprocessing workers
    csv_path_enh: Optional[str],   # Path to save enhanced metrics
    csv_path_noisy: Optional[str]  # Path to save noisy metrics
)
```

Sources: [DeepFilterNet/df/evaluation_utils.py:152-205]()

This function evaluates already enhanced audio files against clean references.

## DNSMOS Evaluation

DNSMOS (DNS Mean Opinion Score) is a specialized metric for evaluating speech quality without requiring clean references. It's particularly useful for real-world scenarios where clean references aren't available.

```mermaid
flowchart LR
    subgraph "DNSMOS Evaluation Pipeline"
        Audio["Audio Input"]
        Features["Extract Mel Features"]
        ONNXModels["ONNX Models\n(SIG/BAK/OVR & P808)"]
        Inference["Model Inference"]
        Scores["Quality Scores\n(SIG, BAK, OVRL, P808_MOS)"]
    end
    
    Audio --> Features
    Features --> Inference
    ONNXModels --> Inference
    Inference --> Scores
```

Sources: [DeepFilterNet/df/scripts/dnsmos_dns5.py:35-164]()

DeepFilterNet supports two versions of DNSMOS:
- **v1**: Original implementation (P.835)
- **v5**: Latest version with improved correlation to human ratings

The DNSMOS evaluator provides four main scores:
- **SIG**: Signal quality score (1-5)
- **BAK**: Background noise quality score (1-5)
- **OVRL**: Overall quality score (1-5)
- **P808_MOS**: P.808 Mean Opinion Score (1-5)

Sources: [DeepFilterNet/df/scripts/dnsmos_dns5.py:27-28](), [DeepFilterNet/df/scripts/dnsmos_dns5.py:160-163]()

## Evaluation Scripts

The framework includes several ready-to-use evaluation scripts for common datasets:

### VoiceBank-DEMAND Test Script

```mermaid
flowchart TB
    start["Script Entry Point"]
    init["Initialize Model & Parameters"]
    load["Load Dataset Files"]
    eval["Run Evaluation Loop"]
    result["Output Results"]
    
    start --> init
    init --> load
    load --> eval
    eval --> result
```

Sources: [DeepFilterNet/df/scripts/test_voicebank_demand.py:12-49]()

This script evaluates model performance on the VoiceBank-DEMAND dataset, which is a standard benchmark for speech enhancement.

### DNS Challenge Test Script

The DNS Challenge script evaluates performance on the DNS Challenge dataset (with optional reverb conditions).

Sources: [DeepFilterNet/df/scripts/test_dns_2020.py:12-60]()

### DNSMOS Evaluation Script

For reference-free evaluation, the DNSMOS script computes quality scores using the DNSMOS model.

Sources: [DeepFilterNet/df/scripts/test_noisy_dnsmos.py:12-66]()

## Integration with Model Testing

The evaluation framework is also used in the model testing pipeline to verify that models meet expected performance metrics:

```python
TARGET_METRICS = {
    "DeepFilterNet": {
        "composite": [2.31, 3.83, 2.36, 3.05, -2.76],
        "stoi": 0.9689,
        "sdr": 18.89,
    },
    "DeepFilterNet2": {
        "composite": [2.87, 4.17, 2.76, 3.51, -0.91],
        "stoi": 0.9726,
        "sdr": 19.42,
    },
    "DeepFilterNet3": {
        "composite": [3.05, 4.23, 2.77, 3.62, -1.52],
        "stoi": 0.9742,
        "sdr": 20.01,
    },
}
```

Sources: [DeepFilterNet/df/scripts/test_df.py:44-78]()

This allows for automated testing to ensure that model performance hasn't regressed during development.

## CSV Output Format

Evaluation results can be saved to CSV files for further analysis:

```
filename,SIG,BAK,OVRL,P808_MOS
file1.wav,4.23,3.87,4.01,3.92
file2.wav,3.98,4.12,3.95,3.85
...
```

Sources: [DeepFilterNet/df/evaluation_utils.py:262-274]()

The CSV files include per-file metrics that can be analyzed separately or aggregated for comprehensive evaluations.

## Usage Example

Here's a typical workflow for using the evaluation framework:

1. **Initialize the model and state**:
   ```python
   model, df_state, suffix = init_df(
       "DeepFilterNet3",  # or path to model
       post_filter=args.pf,
       log_level=args.log_level,
       config_allow_defaults=True
   )
   ```

2. **Prepare file lists**:
   ```python
   clean_files = glob.glob(clean_dir + "/*.wav")
   noisy_files = glob.glob(noisy_dir + "/*.wav")
   ```

3. **Run evaluation**:
   ```python
   metrics = evaluation_loop(
       df_state,
       model,
       clean_files,
       noisy_files,
       n_workers=4,
       metrics=["stoi", "composite", "sisdr"],
       csv_path_enh="results_enhanced.csv",
       csv_path_noisy="results_noisy.csv"
   )
   ```

4. **Access results**:
   ```python
   for k, v in metrics.items():
       print(f"{k}: {v}")
   ```

Sources: [DeepFilterNet/df/scripts/test_voicebank_demand.py:12-49]()

## Conclusion

The DeepFilterNet Evaluation Framework provides a comprehensive suite of tools for assessing speech enhancement performance. It supports multiple evaluation metrics, enables parallel processing for faster evaluation, and provides standardized workflows for common datasets. The framework is flexible enough to handle both reference-based evaluation (when clean speech is available) and reference-free evaluation (using DNSMOS).

For information about the training system, see [Training System](#5), and for deployment options, see [Deployment Options](#7).

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [DeepFilterNet/df/deepfilternet.py](DeepFilterNet/df/deepfilternet.py)
- [DeepFilterNet/df/deepfilternetmf.py](DeepFilterNet/df/deepfilternetmf.py)
- [DeepFilterNet/df/enhance.py](DeepFilterNet/df/enhance.py)
- [DeepFilterNet/df/scripts/export.py](DeepFilterNet/df/scripts/export.py)
- [ladspa/src/lib.rs](ladspa/src/lib.rs)
- [libDF/src/bin/enhance_wav.rs](libDF/src/bin/enhance_wav.rs)
- [libDF/src/capi.rs](libDF/src/capi.rs)
- [libDF/src/lib.rs](libDF/src/lib.rs)
- [libDF/src/tract.rs](libDF/src/tract.rs)

</details>



This document explains the various ways to deploy and use DeepFilterNet for speech enhancement. DeepFilterNet offers multiple deployment options to suit different use cases, from command-line batch processing to real-time audio enhancement in audio applications. For information about the model architecture, see [Neural Network Models](#4).

## Overview of Deployment Options

DeepFilterNet provides several deployment methods, each with different characteristics in terms of usability, performance, and integration capabilities:

```mermaid
flowchart TD
    subgraph "User Interfaces"
        PyAPI["Python API\n(init_df, enhance)"]
        PyCLI["Python CLI\n(deepFilter)"]
        RustCLI["Rust CLI\n(deep-filter)"]
        LADSPA["LADSPA Plugin\n(Real-time Audio)"]
    end

    subgraph "Core Components"
        PyModel["PyTorch Model\n(DfNet)"]
        ONNX["ONNX Model\n(enc, erb_dec, df_dec)"]
        DfTract["DfTract\n(Rust ONNX Inference)"]
    end

    PyAPI --> PyModel
    PyCLI --> PyAPI
    RustCLI --> DfTract
    LADSPA --> DfTract
    DfTract --> ONNX
    PyModel --> |"export.py"| ONNX

    subgraph "Input/Output"
        AudioIn["Audio Files\nor Streams"]
        AudioOut["Enhanced Audio"]
    end

    PyAPI -.-> AudioIn
    PyCLI -.-> AudioIn
    RustCLI -.-> AudioIn
    LADSPA -.-> AudioIn
    
    PyAPI -.-> AudioOut
    PyCLI -.-> AudioOut
    RustCLI -.-> AudioOut
    LADSPA -.-> AudioOut
```

Sources: [DeepFilterNet/df/enhance.py](), [libDF/src/bin/enhance_wav.rs](), [ladspa/src/lib.rs](), [DeepFilterNet/df/scripts/export.py]()

## Python API

The Python API provides the most flexible way to use DeepFilterNet within Python applications. The main interface consists of two key functions: `init_df()` for initialization and `enhance()` for audio processing.

### Key Components

```mermaid
classDiagram
    class "init_df()" {
        +Initialize model and state
        +Load checkpoint
        +Setup configuration
    }
    
    class "enhance()" {
        +Process audio
        +Apply filtering
        +Return enhanced audio
    }
    
    class "df_features()" {
        +Extract spectral features
        +Extract ERB features
    }
    
    class "AudioDataset" {
        +Load audio files
        +Resample if needed
    }
    
    "init_df()" --> "maybe_download_model()"
    "enhance()" --> "df_features()"
    "main()" --> "init_df()"
    "main()" --> "enhance()"
    "main()" --> "AudioDataset"
```

Sources: [DeepFilterNet/df/enhance.py:101-187](), [DeepFilterNet/df/enhance.py:207-249]()

### Usage Example

To use the Python API:

1. Initialize the model and state:
```python
from df.enhance import init_df, enhance

# Initialize with default model (DeepFilterNet3)
model, df_state, _, _ = init_df()

# Or with specific model and options
model, df_state, _, _ = init_df(
    model_base_dir="DeepFilterNet2",  # or path to custom model
    post_filter=True,                 # enable post filter
    log_level="INFO"                  # logging verbosity
)
```

2. Process audio:
```python
import torch
from df.io import load_audio, save_audio

# Load audio file
audio, sr = load_audio("noisy.wav")

# Enhance the audio
enhanced = enhance(model, df_state, audio)

# Save enhanced audio
save_audio("enhanced.wav", enhanced, sr)
```

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `model_base_dir` | Path to model directory or name of pretrained model | `"DeepFilterNet3"` |
| `post_filter` | Enable post filter for extra noise reduction | `False` |
| `atten_lim_db` | Noise attenuation limit in dB | `None` (no limit) |
| `epoch` | Checkpoint epoch to load | `"best"` |
| `log_level` | Logging verbosity | `"INFO"` |

Sources: [DeepFilterNet/df/enhance.py:28-187]()

## Command Line Interfaces

DeepFilterNet provides command-line interfaces in both Python and Rust for batch processing of audio files.

### Python CLI

The Python CLI is a wrapper around the Python API. It can be installed with pip and used directly from the command line.

```bash
deepFilter [OPTIONS] noisy_audio_files [noisy_audio_files ...]
```

Key options:
- `-m, --model-base-dir`: Model directory or name of pretrained model
- `-o, --output-dir`: Directory for enhanced audio files
- `--pf`: Enable post-filter
- `-a, --atten-lim`: Attenuation limit in dB
- `--no-df-stage`: Only apply the mask-based filtering (skip deep filtering stage)

Sources: [DeepFilterNet/df/enhance.py:343-383]()

### Rust CLI (deep-filter)

The Rust CLI provides similar functionality with potentially better performance as it uses the Rust implementation directly.

```mermaid
flowchart LR
    subgraph "Rust CLI Data Flow"
        direction LR
        Args["Command Line\nArguments"] --> RustCLI["deep-filter\nprocess"]
        RustCLI --> DfTract["DfTract\nONNX Inference"]
        DfTract --> Output["Enhanced\nAudio Files"]
    end
```

Usage:
```bash
deep-filter [OPTIONS] [FILES]...
```

Key options:
- `-m, --model`: Path to model tar.gz file
- `--pf`: Enable post-filter
- `--pf-beta`: Post-filter beta value
- `-a, --atten-lim-db`: Attenuation limit in dB
- `-o, --output-dir`: Output directory

Sources: [libDF/src/bin/enhance_wav.rs:20-186]()

## LADSPA Plugin

The LADSPA (Linux Audio Developer's Simple Plugin API) plugin enables real-time audio enhancement in Linux audio applications like PulseAudio, JACK, or Audacity.

```mermaid
flowchart LR
    subgraph "LADSPA Plugin Architecture"
        AudioIn["Audio\nInput"] --> LADSPA["DeepFilter\nLADSPA Plugin"]
        LADSPA --> AudioOut["Enhanced\nAudio Output"]
        Controls["User Controls\n- Attenuation Limit\n- Post Filter Beta\n- Thresholds"] --> LADSPA
        LADSPA --> DfTract["DfTract\nONNX Inference"]
        DfTract --> |"Process\nAudio Frames"| LADSPA
    end
```

### Plugin Variants

Two plugin variants are available:
1. **DeepFilter Mono** (ID: 7843795): For mono audio processing
2. **DeepFilter Stereo** (ID: 7843796): For stereo audio processing

### Configuration Parameters

The plugin exposes several parameters that can be adjusted during runtime:

| Parameter | Description | Range | Default |
|-----------|-------------|-------|---------|
| Attenuation Limit (dB) | Maximum noise reduction | 0-100 dB | 100 dB |
| Post Filter Beta | Post-filter strength | 0-0.05 | 0 |
| Min processing threshold (dB) | SNR threshold for processing | -15 to 35 dB | -15 dB |
| Max ERB processing threshold (dB) | Max SNR for ERB processing | -15 to 35 dB | 35 dB |
| Max DF processing threshold (dB) | Max SNR for DF processing | -15 to 35 dB | 35 dB |
| Min Processing Buffer (frames) | Minimum buffer size | 0-10 frames | 0 |

The plugin adapts to processing load by dynamically adjusting buffer size, helping to prevent audio underruns while maintaining low latency when possible.

Sources: [ladspa/src/lib.rs:30-728]()

## ONNX Export and Inference

DeepFilterNet models can be exported to ONNX format for deployment in environments without PyTorch dependencies or for better performance.

```mermaid
flowchart LR
    PyModel["PyTorch Model\n(DfNet)"] --> |"export.py"| ONNX["ONNX Models"]
    ONNX --> |"DeepFilter Models"| enc["enc.onnx\n(Encoder)"]
    ONNX --> erb_dec["erb_dec.onnx\n(ERB Decoder)"]
    ONNX --> df_dec["df_dec.onnx\n(DF Decoder)"]
    ONNX --> config["config.ini\n(Model Config)"]
    
    subgraph "Inference Engines"
        DfTract["DfTract\n(Rust)"]
        ONNXRuntime["ONNX Runtime\n(Various Platforms)"]
    end
    
    enc --> DfTract
    erb_dec --> DfTract
    df_dec --> DfTract
    config --> DfTract
    
    enc --> ONNXRuntime
    erb_dec --> ONNXRuntime
    df_dec --> ONNXRuntime
```

### Export Process

The export script separates the DeepFilterNet model into three components:
1. **Encoder** (`enc.onnx`): Processes audio features to extract embeddings
2. **ERB Decoder** (`erb_dec.onnx`): Generates masks for spectral enhancement
3. **DF Decoder** (`df_dec.onnx`): Generates deep filtering coefficients

### Export Command

```bash
python -m df.scripts.export [OPTIONS] export_dir
```

Options:
- `--model-base-dir`: Model to export (default: DeepFilterNet3)
- `--opset`: ONNX opset version
- `--simplify`: Simplify ONNX models using onnxsim
- `--check`: Check models with ONNX checker

### Using Exported Models

Exported models are packaged into a tar.gz file that can be used with the Rust implementation (DfTract) or any ONNX runtime. The Rust CLI and LADSPA plugin use these exported models for inference.

Sources: [DeepFilterNet/df/scripts/export.py:28-352](), [libDF/src/tract.rs:20-286]()

## Performance Considerations

Different deployment options have different performance characteristics:

| Deployment Option | Performance | Use Case | Real-time Capability |
|-------------------|-------------|----------|----------------------|
| Python API | Moderate | Research, Development | Limited |
| Python CLI | Moderate | Batch Processing | No |
| Rust CLI | High | Batch Processing | No |
| LADSPA Plugin | High | Real-time Audio Processing | Yes |
| ONNX Runtime | Variable (platform-dependent) | Cross-platform Deployment | Depends on hardware |

For real-time applications, the LADSPA plugin is recommended, as it's specifically optimized for low-latency operation. For batch processing of many audio files, the Rust CLI typically offers better performance.

### Hardware Requirements

- **CPU**: All deployment options work on CPU
- **Memory**: Varies by model size, typically 100-200MB
- **GPU**: Only supported by Python API/CLI (with PyTorch)

Sources: [ladspa/src/lib.rs:106-169](), [libDF/src/tract.rs:240-371]()

## C API for Third-Party Integration

For embedding DeepFilterNet in third-party applications, a C API is available that provides a simpler interface to the Rust implementation.

```mermaid
flowchart LR
    ThirdParty["Third-Party\nApplication"] --> CAPI["DeepFilter C API\n(libdf.a/.so/.dll)"]
    CAPI --> DfTract["DfTract\nONNX Inference"]
    DfTract --> ThirdParty
```

Key functions:
- `df_create()`: Create a DeepFilterNet instance
- `df_process_frame()`: Process an audio frame
- `df_set_atten_lim()`: Set attenuation limit
- `df_set_post_filter_beta()`: Configure post-filter

Sources: [libDF/src/capi.rs:12-253]()

## Model Distribution and Caching

DeepFilterNet includes a mechanism to automatically download pretrained models when needed:

```mermaid
flowchart TD
    Request["Request for\nPretrained Model\n(e.g., DeepFilterNet3)"] --> CheckCache["Check Cache\nDirectory"]
    CheckCache --> Exists{Model\nExists?}
    Exists -->|"Yes"| LoadModel["Load Model\nfrom Cache"]
    Exists -->|"No"| Download["Download Model\nfrom GitHub"]
    Download --> ExtractModel["Extract\nModel Files"]
    ExtractModel --> LoadModel
    LoadModel --> Return["Return Model\nPath"]
```

The `maybe_download_model()` function in the Python API handles the downloading and caching of pretrained models, storing them in a platform-specific cache directory.

Sources: [DeepFilterNet/df/enhance.py:253-273]()

---

# Page: Command Line Interfaces

# Command Line Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DeepFilterNet/README.md](DeepFilterNet/README.md)
- [DeepFilterNet/df/enhance.py](DeepFilterNet/df/enhance.py)
- [README.md](README.md)
- [libDF/Cargo.toml](libDF/Cargo.toml)
- [scripts/external_usage.py](scripts/external_usage.py)

</details>



## Purpose and Scope

This document covers the command-line interfaces (CLIs) available in the DeepFilterNet project for speech enhancement. DeepFilterNet provides two primary CLI tools:

1. **Rust CLI (`deep-filter`)**: A standalone binary that doesn't require Python dependencies
2. **Python CLI (`deepFilter`)**: A Python-based CLI with more configuration options and GPU acceleration support

For information about real-time audio enhancement using the LADSPA plugin, see [LADSPA Plugin](#7.2). For details about exporting and using models in ONNX format, see [ONNX Export and Inference](#7.3).

## CLI Architecture Overview

DeepFilterNet's command-line interfaces provide different methods to access the same underlying speech enhancement capabilities, each with different performance characteristics and deployment requirements.

```mermaid
flowchart TB
    subgraph "Command Line Interfaces"
        RustCLI["deep-filter\n(Rust Binary)"]
        PythonCLI["deepFilter\n(Python Script)"]
    end
    
    subgraph "Core Libraries"
        RustCore["libDF\n(Rust Core)"]
        PyBindings["pyDF\n(Python Bindings)"]
        DFNet["DfNet\n(PyTorch Models)"]
    end
    
    subgraph "Model Assets"
        Models["Pre-trained Models\n(DFN, DFN2, DFN3)"]
    end
    
    RustCLI --> RustCore
    RustCore --> Models
    
    PythonCLI --> PyBindings
    PythonCLI --> DFNet
    PyBindings --> RustCore
    DFNet --> Models
    
    User([User]) --> RustCLI
    User --> PythonCLI
```

Sources: [libDF/Cargo.toml:27-30](), [DeepFilterNet/df/enhance.py:1-47](), [DeepFilterNet/df/enhance.py:344-380]()

## Interface Comparison

Both CLI tools serve the same primary purpose of enhancing noisy audio files, but they have different characteristics:

| Feature | Rust CLI (`deep-filter`) | Python CLI (`deepFilter`) |
|---------|--------------------------|---------------------------|
| Implementation | Native Rust binary | Python script with Rust bindings |
| Dependencies | None (standalone binary) | Python, PyTorch |
| Execution Speed | Faster startup | Slightly slower startup |
| GPU Acceleration | No | Yes (via PyTorch) |
| Default Model | DeepFilterNet3 | DeepFilterNet3 |
| Configuration Options | Basic | Extensive |
| Input Formats | WAV files | Multiple audio formats |
| Output Format | WAV | Multiple audio formats |

Sources: [libDF/Cargo.toml:27-95](), [DeepFilterNet/df/enhance.py:299-340]()

## Rust CLI: deep-filter

The `deep-filter` binary is a standalone Rust application that provides noise suppression without requiring Python or any external dependencies. It's defined in the `libDF` crate and is compiled with specific features enabled.

### CLI Options

```
USAGE:
    deep-filter [OPTIONS] [FILES]...

ARGS:
    <FILES>...    One or more noisy audio files to enhance

OPTIONS:
    -D, --compensate-delay    Compensate delay of STFT and model lookahead
    -h, --help                Print help information
    -m, --model <MODEL>       Path to model tar.gz. Defaults to DeepFilterNet3
    -o, --out-dir <OUT_DIR>   Output directory [default: out]
    --pf                      Enable postfilter for additional noise reduction
    -v, --verbose             Increase logging verbosity
    -V, --version             Print version information
```

### Implementation Details

The Rust CLI is implemented as a binary target in the libDF crate with path `src/bin/enhance_wav.rs`, and requires several feature flags:

```mermaid
flowchart TD
    subgraph "deep-filter CLI"
        Main["Main Function\n(enhance_wav.rs)"]
        Args["Command-line\nArgument Parsing"]
        AudioIO["Audio I/O\n(wav-utils)"]
    end
    
    subgraph "Core Components"
        DF["DF State\n(STFT/ISTFT)"]
        Tract["DfTract\n(ONNX Inference)"]
        ModelLoader["Model Loading"]
    end
    
    Main --> Args
    Args --> ModelLoader
    Main --> AudioIO
    AudioIO --> DF
    Main --> Tract
    ModelLoader --> Tract
    DF --> Tract
```

Sources: [libDF/Cargo.toml:27-30](), [libDF/Cargo.toml:66-80]()

## Python CLI: deepFilter

The Python CLI (`deepFilter`) is a Python script that leverages the Python bindings to the Rust core, providing more flexibility and options than the Rust CLI. It's accessible either through the `deepFilter` command (when installed via pip) or by running the Python script directly.

### CLI Options

```
usage: enhance.py [-h] [--model-base-dir MODEL_BASE_DIR] [--pf] [--output-dir OUTPUT_DIR]
                 [--log-level LOG_LEVEL] [--debug] [--epoch EPOCH] [--version]
                 [--no-delay-compensation] [--atten-lim ATTEN_LIM] [--no-suffix]
                 [--no-df-stage] [--noisy-dir NOISY_DIR]
                 [noisy_audio_files ...]

positional arguments:
  noisy_audio_files     List of noisy audio files to enhance

options:
  -h, --help            Show this help message and exit
  --model-base-dir MODEL_BASE_DIR, -m MODEL_BASE_DIR
                        Model directory containing checkpoints and config
  --pf                  Post-filter for additional noise reduction
  --output-dir OUTPUT_DIR, -o OUTPUT_DIR
                        Output directory for enhanced files
  --log-level LOG_LEVEL Logger verbosity (debug, info, error, none)
  --debug, -d           Set log level to DEBUG
  --epoch EPOCH, -e EPOCH
                        Epoch for checkpoint loading (best, latest, or int)
  --no-delay-compensation
                        Don't compensate for STFT/ISTFT delay
  --atten-lim ATTEN_LIM, -a ATTEN_LIM
                        Attenuation limit in dB
  --no-suffix           Don't add model suffix to output files
  --no-df-stage         Disable deep filtering stage (mask only)
  --noisy-dir NOISY_DIR, -i NOISY_DIR
                        Input directory containing noisy audio files
```

### Implementation Details

The Python CLI is implemented in `DeepFilterNet/df/enhance.py` and consists of several key components:

```mermaid
flowchart TD
    subgraph "Python CLI Components"
        EntryPoint["run()\nEntry Point"]
        ArgParser["setup_df_argument_parser()\nArgument Parsing"]
        Main["main()\nMain Function"]
    end
    
    subgraph "Core Processing"
        InitDF["init_df()\nModel & DF State Initialization"]
        AudioDS["AudioDataset\nAudio File Loading"]
        Enhance["enhance()\nAudio Enhancement"]
    end
    
    subgraph "Infrastructure"
        ModelDownload["maybe_download_model()\nDefault Model Handling"]
        Features["df_features()\nFeature Extraction"]
        Logger["Logging System"]
    end
    
    EntryPoint --> ArgParser
    ArgParser --> Main
    Main --> InitDF
    Main --> AudioDS
    Main --> Enhance
    
    InitDF --> ModelDownload
    InitDF --> Logger
    
    Enhance --> Features
```

Sources: [DeepFilterNet/df/enhance.py:101-187](), [DeepFilterNet/df/enhance.py:206-250](), [DeepFilterNet/df/enhance.py:299-340]()

## Data Flow

The following diagram illustrates how audio data flows through both CLI tools, from input to output:

```mermaid
flowchart LR
    Input["Noisy Audio\nInput"] --> Loader["Audio Loader"]
    
    subgraph "Processing Pipeline"
        Loader --> STFT["STFT\nTransform"]
        STFT --> Features["Feature\nExtraction"]
        Features --> Model["Model\nInference"]
        Model --> Masking["Apply\nMask"]
        Masking --> DeepFiltering["Deep\nFiltering"]
        DeepFiltering --> ISTFT["ISTFT\nTransform"]
    end
    
    ISTFT --> Output["Enhanced Audio\nOutput"]
    
    %% Optional Components
    Config["Model Config"] -.-> Model
    PostFilter["Post Filter\n(Optional)"] -.-> DeepFiltering
    DelayComp["Delay Compensation\n(Optional)"] -.-> Output
```

Sources: [DeepFilterNet/df/enhance.py:190-204](), [DeepFilterNet/df/enhance.py:206-250]()

## Usage Examples

### Using the Rust CLI (deep-filter)

To enhance audio files using the standalone Rust binary:

```bash
# Basic usage with default settings
deep-filter noisy_audio.wav

# Specify output directory
deep-filter -o enhanced_output/ noisy_audio.wav

# Enable post-filter for additional noise reduction
deep-filter --pf noisy_audio.wav

# Process multiple files
deep-filter file1.wav file2.wav file3.wav

# Specify a different model
deep-filter -m /path/to/custom/model.tar.gz noisy_audio.wav
```

### Using the Python CLI (deepFilter)

To enhance audio files using the Python CLI:

```bash
# Basic usage with default settings
deepFilter noisy_audio.wav

# Specify output directory
deepFilter -o enhanced_output/ noisy_audio.wav

# Enable post-filter for additional noise reduction
deepFilter --pf noisy_audio.wav

# Specify different DeepFilterNet model version
deepFilter -m DeepFilterNet2 noisy_audio.wav

# Process all files in a directory
deepFilter --noisy-dir /path/to/noisy/files/

# Set attenuation limit to 12dB
deepFilter -a 12 noisy_audio.wav

# Set specific epoch from a trained model
deepFilter -e 50 -m /path/to/custom/model/ noisy_audio.wav
```

Sources: [README.md:46-70](), [DeepFilterNet/df/enhance.py:344-380]()

## Python API Integration

The Python CLI is built on top of an API that can be used directly in Python scripts:

```python
from df import enhance, init_df

# Initialize model and state
model, df_state, _, _ = init_df()  # Load default model

# Enhance audio
enhanced_audio = enhance(model, df_state, noisy_audio)
```

The `init_df()` function initializes the model and DF state, while the `enhance()` function processes the audio data. This allows for easy integration into other Python applications.

Sources: [scripts/external_usage.py:1-16](), [DeepFilterNet/df/enhance.py:101-187](), [DeepFilterNet/df/enhance.py:206-250]()

## Model Management

Both CLIs handle model management similarly, with support for:

1. **Default models**: DeepFilterNet, DeepFilterNet2, DeepFilterNet3
2. **Custom models**: Loaded from a specified directory or path
3. **Automatic downloading**: For default models when not available locally

The default model handling is implemented through the `get_model_basedir()` and `maybe_download_model()` functions for the Python CLI, and through the model path option for the Rust CLI.

Sources: [DeepFilterNet/df/enhance.py:92-98](), [DeepFilterNet/df/enhance.py:253-273]()

## Performance Considerations

- **Rust CLI**: Optimized for performance with lower memory usage, suitable for resource-constrained environments
- **Python CLI**: More flexible with GPU acceleration support, better for batch processing or when maximum speech enhancement quality is required

The Python CLI includes options like attenuation limits and post-filtering that can be used to fine-tune the enhancement process based on specific requirements.

Sources: [DeepFilterNet/df/enhance.py:206-250]()

---

# Page: LADSPA Plugin

# LADSPA Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ladspa/src/lib.rs](ladspa/src/lib.rs)
- [libDF/src/bin/enhance_wav.rs](libDF/src/bin/enhance_wav.rs)
- [libDF/src/capi.rs](libDF/src/capi.rs)
- [libDF/src/lib.rs](libDF/src/lib.rs)
- [libDF/src/tract.rs](libDF/src/tract.rs)

</details>



This page documents the LADSPA (Linux Audio Developer's Simple Plugin API) plugin for DeepFilterNet, which enables real-time noise reduction in Linux audio applications. The plugin allows using DeepFilterNet's speech enhancement capabilities in applications that support LADSPA, such as PulseAudio, JACK, and Ardour. For other deployment options, see [Command Line Interfaces](#7.1) and [ONNX Export and Inference](#7.3).

## Architecture Overview

The DeepFilterNet LADSPA plugin is designed with a multi-threaded architecture to ensure smooth real-time audio processing without blocking the host application's audio thread. The plugin processes audio through the `DfTract` component, which is the inference engine for DeepFilterNet models.

### Plugin Structure Diagram

```mermaid
graph TD
    subgraph "LADSPA API Layer"
        Host["LADSPA Host"] -- "Audio Samples" --> DF_Plugin["DfPlugin"]
        Host -- "Control Parameters" --> DF_Plugin
        DF_Plugin -- "Enhanced Audio" --> Host
    end

    subgraph "Threading Model"
        DF_Plugin -- "Inputs" --> I_Queue["i_tx\nSampleQueue"]
        DF_Plugin -- "Control Changes" --> Ctrl["control_tx\nControlProd"]
        O_Queue["o_rx\nSampleQueue"] -- "Outputs" --> DF_Plugin
        Worker["Worker Thread\n(_h JoinHandle)"]
    end

    subgraph "Processing Core"
        I_Queue --> Worker
        Ctrl --> Worker
        Worker --> O_Queue
        Worker -- "Uses" --> DfTract["DfTract\n(DeepFilterNet Model)"]
        DfTract -- "Inference" --> ProcessFrame["process()"]
    end
```

Sources: [ladspa/src/lib.rs:50-65](), [ladspa/src/lib.rs:106-170]()

## Plugin Implementation

The plugin is implemented as a LADSPA descriptor with two variants:

1. **Mono plugin**: `deep_filter_mono` (ID: 7843795)
2. **Stereo plugin**: `deep_filter_stereo` (ID: 7843796)

Both variants expose the same control parameters but differ in the number of audio input/output channels.

### Audio Processing Pipeline

```mermaid
sequenceDiagram
    participant Host as "LADSPA Host"
    participant Plugin as "DfPlugin.run()"
    participant IQueue as "i_tx (Input Queue)"
    participant Worker as "Worker Thread"
    participant DFTract as "DfTract.process()"
    participant OQueue as "o_rx (Output Queue)"
    
    Host->>Plugin: Call run() with audio block
    Plugin->>IQueue: Push input samples to queue
    
    loop Until enough output samples
        Worker->>IQueue: Pull frame from input queue
        Worker->>DFTract: Process frame
        DFTract->>Worker: Return enhanced frame
        Worker->>OQueue: Push enhanced frame to output queue
    end
    
    Plugin->>OQueue: Pull enhanced samples
    Plugin->>Host: Return enhanced audio block
```

Sources: [ladspa/src/lib.rs:380-489](), [ladspa/src/lib.rs:130-168]()

## Control Parameters

The plugin exposes several control parameters that allow fine-tuning the noise reduction behavior. These parameters are connected to the underlying `DfTract` model's runtime parameters.

| Control Parameter | Default | Range | Description |
|-------------------|---------|-------|-------------|
| Attenuation Limit (dB) | 100.0 | 0-100 | Maximum noise reduction strength (higher = more reduction) |
| Post Filter Beta | 0.0 | 0-0.05 | Controls post-filter strength (0 = disabled) |
| Min processing threshold (dB) | -10.0 | -15-35 | Below this SNR, maximum noise reduction is applied |
| Max ERB processing threshold (dB) | 30.0 | -15-35 | Above this SNR, no ERB mask is applied |
| Max DF processing threshold (dB) | 20.0 | -15-35 | Above this SNR, only ERB mask is applied (no DF) |
| Min Processing Buffer (frames) | 0.0 | 0-10 | Minimum processing buffer size in frames |

Sources: [ladspa/src/lib.rs:31-48](), [ladspa/src/lib.rs:576-728]()

### Parameter Control Flow

```mermaid
graph TD
    subgraph "DfTract.apply_stages() Method"
        Input["Input: Local SNR (lsnr)"] --> Threshold1{"lsnr < min_db_thresh"}
        Threshold1 -- "Yes" --> Apply1["apply_gain_zeros = true\napply_gains = false\napply_df = false"]
        Threshold1 -- "No" --> Threshold2{"lsnr > max_db_erb_thresh"}
        Threshold2 -- "Yes" --> Apply2["apply_gain_zeros = false\napply_gains = false\napply_df = false"]
        Threshold2 -- "No" --> Threshold3{"lsnr > max_db_df_thresh"}
        Threshold3 -- "Yes" --> Apply3["apply_gain_zeros = false\napply_gains = true\napply_df = false"]
        Threshold3 -- "No" --> Apply4["apply_gain_zeros = false\napply_gains = true\napply_df = true"]
    end
    
    Apply1 --> Result["Return: (apply_gains, apply_gain_zeros, apply_df)"]
    Apply2 --> Result
    Apply3 --> Result
    Apply4 --> Result
```

Sources: [libDF/src/tract.rs:647-671]()

## Worker Thread Implementation

The plugin processes audio in a separate worker thread to avoid blocking the host application's audio thread. The worker thread runs continuously, fetching audio samples from the input queue, processing them through the `DfTract` model, and pushing the enhanced samples to the output queue.

```mermaid
graph TD
    Start["get_worker_fn()"] --> Init["Initialize\nDfTract model"]
    Init --> Loop["Loop"]
    
    subgraph "Main Processing Loop"
        Loop --> CheckControl{"Check for\ncontrol updates"}
        CheckControl -- "Control received" --> UpdateParam["Update DfTract parameters"]
        CheckControl -- "No updates" --> CheckInput{"Check for\ninput samples"}
        UpdateParam --> CheckInput
        
        CheckInput -- "Enough samples" --> GetSamples["Get samples from queue"]
        CheckInput -- "Not enough" --> Sleep["Sleep briefly"] --> Loop
        
        GetSamples --> Process["df.process(inframe, outframe)"]
        Process --> PushOutput["Push results to output queue"]
        PushOutput --> Loop
    end
```

Sources: [ladspa/src/lib.rs:106-170]()

## Automatic Buffer Management

The plugin implements an adaptive buffer size mechanism to handle processing delays. If the processing cannot keep up with real-time requirements (Real-Time Factor > 1), the buffer size is automatically increased to provide more processing headroom.

```mermaid
flowchart TD
    Start["run() called"] --> TimeCheck{"Check processing time"}
    TimeCheck -- "RTF >= 1\n(Too slow)" --> IncreaseBuf["Increase buffer size"]
    TimeCheck -- "RTF < 1\n(Fast enough)" --> CheckDecrease{"Can decrease\nbuffer size?"}
    
    IncreaseBuf --> Log["Log processing latency"]
    Log --> End["Return processed audio"]
    
    CheckDecrease -- "Yes" --> DecreaseBuf["Decrease buffer size"]
    CheckDecrease -- "No" --> End
    DecreaseBuf --> End
```

Sources: [ladspa/src/lib.rs:434-488]()

## DBus Interface (Optional)

When built with the `dbus` feature, the plugin exposes a DBus interface for external control of parameters. This interface is registered at `org.deepfilter.DeepFilterLadspa` and allows external applications to adjust parameters without directly interacting with the LADSPA host.

```mermaid
graph LR
    subgraph "DBus Interface"
        Client["External Application"] -- "Call DBus Methods" --> Interface["DfDbusControl\norg.deepfilter.DeepFilterLadspa"]
    end
    
    subgraph "LADSPA Plugin"
        Interface -- "Send to control_tx" --> ControlQueue["ControlProd\ncontrol channel"]
        ControlQueue -- "Parameters" --> Worker["Worker Thread"]
    end
```

Sources: [ladspa/src/lib.rs:492-573](), [ladspa/src/lib.rs:27-29]()

## Usage Examples

### PulseAudio Configuration

To use the plugin with PulseAudio, add the following to your `default.pa` configuration file:

```
load-module module-ladspa-sink sink_name=deep_filter plugin=deep_filter_stereo label=deep_filter_stereo control=100,0.0,-10,30,20,0
```

The control parameters (in order) are:
1. Attenuation Limit (dB): 100
2. Post Filter Beta: 0.0
3. Min processing threshold (dB): -10
4. Max ERB processing threshold (dB): 30
5. Max DF processing threshold (dB): 20
6. Min Processing Buffer (frames): 0

### JACK/Ardour Usage

In JACK-based applications, the plugin can be added as a LADSPA plugin in the processing chain, where the control parameters can be adjusted through the application's interface.

## Technical Implementation Details

### Plugin Initialization

The plugin is initialized through the `get_new_df` function, which:

1. Sets up logging
2. Initializes the DeepFilterNet model with `DfParams::default()` and `RuntimeParams::default_with_ch`
3. Creates input and output sample queues
4. Spawns the worker thread to process audio asynchronously
5. Returns a configured `DfPlugin` instance

Sources: [ladspa/src/lib.rs:190-256]()

### Model Loading

The plugin loads the DeepFilterNet model embedded in the binary (when compiled with `default-model` or `default-model-ll` feature) or from a file. The model is initialized as a `DfTract` instance, which provides the speech enhancement functionality.

Sources: [libDF/src/tract.rs:72-92](), [ladspa/src/lib.rs:173-188]()

### Performance Considerations

The plugin continuously monitors processing time and automatically adjusts buffer size to maintain real-time performance. If the Real-Time Factor (RTF) exceeds 1.0, indicating that processing is taking longer than real-time, the buffer size is increased to allow for more processing time.

Sources: [ladspa/src/lib.rs:434-461]()

## Troubleshooting

### Audio Glitches or Stuttering
- Increase the "Min Processing Buffer (frames)" parameter to provide more processing headroom
- Reduce CPU load by increasing the threshold parameters to process fewer frames

### High CPU Usage
- Increase the "Min processing threshold" and "Max DF processing threshold" to reduce processing intensity
- Disable the post-filter by setting "Post Filter Beta" to 0
- Set "Attenuation Limit" to a lower value (closer to 0) to reduce processing intensity

### Insufficient Noise Reduction
- Increase "Attenuation Limit" (closer to 100) for stronger noise reduction
- Decrease "Min processing threshold" to process more frames
- Enable post-filter by setting "Post Filter Beta" to a value between 0.01 and 0.05

If processing is consistently too slow, the plugin will display a warning message and may eventually panic with an error message suggesting to upgrade CPU or decrease "Max DF processing threshold."

Sources: [ladspa/src/lib.rs:438-447]()

---

# Page: ONNX Export and Inference

# ONNX Export and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [DeepFilterNet/df/deepfilternet.py](DeepFilterNet/df/deepfilternet.py)
- [DeepFilterNet/df/deepfilternetmf.py](DeepFilterNet/df/deepfilternetmf.py)
- [DeepFilterNet/df/scripts/export.py](DeepFilterNet/df/scripts/export.py)
- [ladspa/src/lib.rs](ladspa/src/lib.rs)
- [libDF/src/bin/enhance_wav.rs](libDF/src/bin/enhance_wav.rs)
- [libDF/src/capi.rs](libDF/src/capi.rs)
- [libDF/src/lib.rs](libDF/src/lib.rs)
- [libDF/src/tract.rs](libDF/src/tract.rs)

</details>



This page documents how DeepFilterNet models can be exported to the ONNX (Open Neural Network Exchange) format and used for inference in various deployment environments. ONNX provides a standard intermediate representation for machine learning models, enabling deployment across different platforms and hardware.

For information about other deployment options, see [Command Line Interfaces](#7.1) and [LADSPA Plugin](#7.2).

## 1. Overview of ONNX in DeepFilterNet

DeepFilterNet supports exporting trained PyTorch models to ONNX format, which are then used for efficient inference in Rust-based deployments. The export process splits the model into three separate components, and the Rust inference engine combines them back into a complete pipeline.

```mermaid
flowchart LR
    subgraph "Export (Python)"
        PyTorch["PyTorch Model"]
        Export["export.py script"]
        ModelFiles["ONNX Model Files
        - enc.onnx
        - erb_dec.onnx
        - df_dec.onnx
        - config.ini"]
        PyTorch --> Export
        Export --> ModelFiles
    end
    
    subgraph "Inference (Rust)"
        TractEngine["DfTract"]
        InferenceAPI["Inference API
        - process()
        - process_frame()"]
        ModelFiles --> TractEngine
        TractEngine --> InferenceAPI
    end
    
    InferenceAPI --> CLI["Command Line Interface"]
    InferenceAPI --> LADSPA["LADSPA Plugin"]
    InferenceAPI --> CAPI["C API"]
```

Sources: [DeepFilterNet/df/scripts/export.py:133-286](), [libDF/src/tract.rs:21-136]()

## 2. Model Export Process

The export process converts the PyTorch model into ONNX format, which allows for platform-independent deployment and optimized inference.

### 2.1 Export Components

The DeepFilterNet model is divided into three main components for export:

1. **Encoder** (`enc.onnx`): Processes input ERB features and spectral features to produce embeddings
2. **ERB Decoder** (`erb_dec.onnx`): Estimates an ERB mask for speech enhancement
3. **DF Decoder** (`df_dec.onnx`): Generates deep filtering coefficients for further enhancement

These components, along with configuration data, are packaged into a single tar.gz file for deployment.

```mermaid
flowchart TD
    PyTorchModel["DeepFilterNet PyTorch Model"]
    
    subgraph "Export Process"
        Export["export() function"]
        EncExport["Export Encoder"]
        ErbDecExport["Export ERB Decoder"]
        DfDecExport["Export DF Decoder"]
        Package["Package to tar.gz"]
    end
    
    subgraph "Output Files"
        Enc["enc.onnx"]
        ErbDec["erb_dec.onnx"]
        DfDec["df_dec.onnx"]
        Config["config.ini"]
        Version["version.txt"]
        Tar["model_onnx.tar.gz"]
    end
    
    PyTorchModel --> Export
    Export --> EncExport
    Export --> ErbDecExport
    Export --> DfDecExport
    
    EncExport --> Enc
    ErbDecExport --> ErbDec
    DfDecExport --> DfDec
    
    Enc --> Package
    ErbDec --> Package
    DfDec --> Package
    Config --> Package
    Version --> Package
    
    Package --> Tar
```

Sources: [DeepFilterNet/df/scripts/export.py:133-286](), [DeepFilterNet/df/scripts/export.py:288-338]()

### 2.2 Export Script

The export functionality is implemented in the `export.py` script in the DeepFilterNet Python package. This script exports each component of the model to its own ONNX file and packages them together.

Key export options include:

- Opset version: Controls the ONNX operator set version for compatibility
- Model simplification: Simplifies the ONNX model for better performance
- Output directory: Destination for exported model files

Example usage:
```bash
python -m df.scripts.export /path/to/export/dir --simplify --opset 14
```

### 2.3 Dynamic Axes and Batch Processing

The export process uses dynamic axes to allow for variable-length inputs during inference:

```
dynamic_axes = {
    "feat_erb": {2: "S"},  # Variable sequence length
    "feat_spec": {2: "S"}, # Variable sequence length
    "e0": {2: "S"},
    "emb": {1: "S"},
    "c0": {2: "S"},
    "lsnr": {1: "S"},
}
```

This enables processing audio of any length by handling it in chunks during inference.

Sources: [DeepFilterNet/df/scripts/export.py:179-206]()

## 3. ONNX Model Structure

### 3.1 Encoder Component

The encoder processes ERB features and spectral features, producing several outputs:

- Embeddings (`emb`): Used by both decoders
- Layer outputs (`e0` - `e3`): Skip connections for the ERB decoder
- Complex features (`c0`): Used by the DF decoder
- Local SNR estimate (`lsnr`): Used for adaptive processing

Input and output tensor shapes:
```
Inputs:
  - feat_erb: [batch_size, 1, time, erb_bins]
  - feat_spec: [batch_size, 2, time, spectral_bins]
  
Outputs:
  - e0: [batch_size, conv_ch, time, erb_bins]
  - e1: [batch_size, conv_ch, time, erb_bins/2]
  - e2: [batch_size, conv_ch, time, erb_bins/4]
  - e3: [batch_size, conv_ch, time, erb_bins/4]
  - emb: [batch_size, time, hidden_dim]
  - c0: [batch_size, conv_ch, time, nb_df]
  - lsnr: [batch_size, time, 1]
```

Sources: [DeepFilterNet/df/deepfilternet.py:64-131](), [DeepFilterNet/df/scripts/export.py:179-221]()

### 3.2 ERB Decoder Component

The ERB decoder uses embeddings and skip connections from the encoder to estimate a mask in the ERB domain:

Input and output tensor shapes:
```
Inputs:
  - emb: [batch_size, time, hidden_dim]
  - e3: [batch_size, conv_ch, time, erb_bins/4]
  - e2: [batch_size, conv_ch, time, erb_bins/4]
  - e1: [batch_size, conv_ch, time, erb_bins/2]
  - e0: [batch_size, conv_ch, time, erb_bins]
  
Outputs:
  - m: [batch_size, 1, time, erb_bins]
```

Sources: [DeepFilterNet/df/deepfilternet.py:134-179](), [DeepFilterNet/df/scripts/export.py:222-257]()

### 3.3 DF Decoder Component

The DF (Deep Filtering) decoder generates complex coefficients for advanced filtering:

Input and output tensor shapes:
```
Inputs:
  - emb: [batch_size, time, hidden_dim]
  - c0: [batch_size, conv_ch, time, nb_df]
  
Outputs:
  - coefs: [batch_size, time, df_order, nb_df, 2]
```

Sources: [DeepFilterNet/df/deepfilternet.py:181-221](), [DeepFilterNet/df/scripts/export.py:258-285]()

## 4. ONNX Inference in Rust

Inference with ONNX models is implemented in Rust using the tract library, which is a neural network inference engine for ONNX models.

### 4.1 DfTract Structure

The `DfTract` struct in `libDF/src/tract.rs` encapsulates the functionality for ONNX inference. It loads and initializes the three model components and provides methods for processing audio.

```mermaid
classDiagram
    class DfTract {
        +TractModel enc
        +TractModel erb_dec
        +TractModel df_dec
        +lookahead: usize
        +df_lookahead: usize
        +conv_lookahead: usize
        +sr: usize
        +ch: usize
        +fft_size: usize
        +hop_size: usize
        +nb_erb: usize
        +nb_df: usize
        +n_freqs: usize
        +df_order: usize
        +post_filter: bool
        +post_filter_beta: f32
        +init()
        +process()
        +process_raw()
        +apply_stages()
    }
    
    class DfParams {
        +config: Ini
        +enc: Vec~u8~
        +erb_dec: Vec~u8~
        +df_dec: Vec~u8~
        +new()
        +from_bytes()
    }
    
    class RuntimeParams {
        +n_ch: usize
        +post_filter: bool
        +post_filter_beta: f32
        +atten_lim_db: f32
        +min_db_thresh: f32
        +max_db_erb_thresh: f32
        +max_db_df_thresh: f32
        +reduce_mask: ReduceMask
    }
    
    DfTract --> DfParams: "loads from"
    DfTract --> RuntimeParams: "configured by"
```

Sources: [libDF/src/tract.rs:21-712]()

### 4.2 Model Initialization

The ONNX models are loaded from a tar.gz file containing the component models and configuration. The initialization process reads the model data and creates the tract execution plans:

```mermaid
flowchart TB
    TarGzFile["model_onnx.tar.gz"]
    
    subgraph "DfParams::from_targz"
        ReadTar["Extract tar.gz contents"]
        ReadEnc["Read enc.onnx"]
        ReadErbDec["Read erb_dec.onnx"]
        ReadDfDec["Read df_dec.onnx"] 
        ReadConfig["Read config.ini"]
    end
    
    subgraph "DfTract::new"
        InitEnc["Initialize encoder"]
        InitErbDec["Initialize ERB decoder"]
        InitDfDec["Initialize DF decoder"]
        CreateBuffers["Create processing buffers"]
    end
    
    TarGzFile --> ReadTar
    ReadTar --> ReadEnc
    ReadTar --> ReadErbDec
    ReadTar --> ReadDfDec
    ReadTar --> ReadConfig
    
    ReadEnc --> InitEnc
    ReadErbDec --> InitErbDec
    ReadDfDec --> InitDfDec
    ReadConfig --> InitEnc
    ReadConfig --> InitErbDec
    ReadConfig --> InitDfDec
    
    InitEnc --> CreateBuffers
    InitErbDec --> CreateBuffers
    InitDfDec --> CreateBuffers
```

Sources: [libDF/src/tract.rs:29-71](), [libDF/src/tract.rs:241-371]()

### 4.3 Inference Process

The inference process involves:

1. Converting time-domain audio to frequency domain (STFT)
2. Extracting features for the encoder
3. Running the encoder to get embeddings and skip connections
4. Running the ERB decoder to estimate a mask
5. Applying the mask to the spectrum
6. Running the DF decoder and applying deep filtering
7. Converting back to time domain (ISTFT)

The key methods for inference are:

- `process`: Processes a frame of time-domain audio
- `process_raw`: Processes frequency-domain data to get raw gains and coefficients

```mermaid
flowchart TD
    Audio["Audio Input"]
    STFT["STFT Analysis"]
    Features["Feature Extraction"]
    Encoder["Encoder Inference"]
    ErbDecoder["ERB Decoder Inference"]
    DfDecoder["DF Decoder Inference"]
    Mask["Apply Mask"]
    DeepFilter["Apply Deep Filtering"]
    ISTFT["ISTFT Synthesis"]
    AudioOut["Enhanced Audio"]
    
    Audio --> STFT
    STFT --> Features
    Features --> Encoder
    
    Encoder --> ErbDecoder
    Encoder --> DfDecoder
    Encoder --> LocalSNR["Local SNR Estimation"]
    
    LocalSNR --> StageSelect["Stage Selection Logic"]
    StageSelect --> ErbDecoder
    StageSelect --> DfDecoder
    
    ErbDecoder --> Mask
    STFT --> Mask
    Mask --> DeepFilter
    DfDecoder --> DeepFilter
    DeepFilter --> ISTFT
    ISTFT --> AudioOut
```

Sources: [libDF/src/tract.rs:441-642]()

### 4.4 Adaptive Processing Based on SNR

An important feature of the inference process is adaptive processing based on the estimated local signal-to-noise ratio (SNR). The `apply_stages` method determines which enhancement stages to apply:

- If SNR < `min_db_thresh`: Only apply zero mask (complete noise suppression)
- If SNR > `max_db_erb_thresh`: Skip processing (clean speech)
- If SNR > `max_db_df_thresh` but < `max_db_erb_thresh`: Apply only mask (skip DF)
- Otherwise: Apply both mask and deep filtering

This adaptive approach optimizes performance by skipping unnecessary processing steps for clean or heavily noisy frames.

Sources: [libDF/src/tract.rs:646-672]()

## 5. Deployment with ONNX Models

DeepFilterNet supports several deployment options using the ONNX models:

### 5.1 Command Line Interface

The CLI tool `enhance_wav` uses the ONNX models to enhance WAV files:

```bash
deep-filter -m /path/to/model.tar.gz input.wav
```

This command loads the ONNX models, processes the audio, and outputs an enhanced version. Key runtime parameters can be configured with command-line options.

Sources: [libDF/src/bin/enhance_wav.rs:23-147]()

### 5.2 LADSPA Plugin

The LADSPA plugin provides real-time audio enhancement in Linux audio applications using the ONNX models:

```mermaid
flowchart LR
    subgraph "LADSPA Plugin"
        LadspaInterface["LADSPA Plugin Interface"]
        ModelInit["Initialize DF Model"]
        WorkerThread["Worker Thread"]
        ProcessAudio["Process Audio"]
    end
    
    subgraph "DeepFilter Backend"
        DfTract["DfTract ONNX Inference"]
    end
    
    AudioInput["Audio Input"] --> LadspaInterface
    LadspaInterface --> ModelInit
    ModelInit --> DfTract
    LadspaInterface --> WorkerThread
    WorkerThread --> ProcessAudio
    ProcessAudio --> DfTract
    DfTract --> ProcessAudio
    ProcessAudio --> AudioOutput["Enhanced Audio"]
```

The plugin loads the default ONNX model embedded in the binary or can be configured to use a custom model.

Sources: [ladspa/src/lib.rs:169-186]()

### 5.3 C API

The C API provides bindings for using DeepFilterNet with ONNX models from other programming languages:

```c
// Example C API usage
df_state = df_create("/path/to/model.tar.gz", 100.0, "info");
frame_length = df_get_frame_length(df_state);
// Process audio frames
lsnr = df_process_frame(df_state, input_buffer, output_buffer);
df_free(df_state);
```

The API loads the ONNX models and provides functions for processing audio frames.

Sources: [libDF/src/capi.rs:82-253]()

## 6. Performance Considerations

### 6.1 Model Optimizations

The export process includes options for optimizing the ONNX models:

- Model simplification: Removes unnecessary operations and optimizes the graph
- Opset selection: Choosing compatible ONNX operator versions for target platforms

These optimizations can significantly improve inference performance.

Sources: [DeepFilterNet/df/scripts/export.py:39-60]()

### 6.2 Runtime Parameters

Several runtime parameters affect inference performance:

| Parameter | Description | Impact on Performance |
|-----------|-------------|----------------------|
| `atten_lim_db` | Attenuation limit in dB | Higher values give stronger noise reduction but may introduce artifacts |
| `post_filter_beta` | Post-filter strength | Higher values give stronger suppression but can affect speech quality |
| `min_db_thresh` | Minimum SNR threshold | Controls when to apply zero mask |
| `max_db_erb_thresh` | Maximum SNR threshold for ERB | Controls when to skip ERB processing |
| `max_db_df_thresh` | Maximum SNR threshold for DF | Controls when to skip DF processing |
| `reduce_mask` | Mask reduction method | Affects multi-channel processing |

Fine-tuning these parameters can optimize the trade-off between enhancement quality and computational efficiency.

Sources: [libDF/src/tract.rs:117-193](), [libDF/src/bin/enhance_wav.rs:30-62]()

### 6.3 Hardware Considerations

The ONNX models can run on various platforms, but performance varies:

- CPU: General purpose, moderate performance
- GPU: Better performance for batch processing (requires platform support)
- DSP/NPU: Specialized hardware for edge deployment (requires compatible operators)

The tract inference engine is optimized for CPU performance on resource-constrained systems.

Sources: [libDF/src/tract.rs:12-20]()

---

# Page: Development and CI/CD

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/python_lint.yml](.github/workflows/python_lint.yml)
- [.github/workflows/rust_lint.yml](.github/workflows/rust_lint.yml)
- [.github/workflows/test_df.yml](.github/workflows/test_df.yml)
- [.github/workflows/test_pypi_release.yml](.github/workflows/test_pypi_release.yml)
- [DeepFilterNet/requirements_dnsmos.txt](DeepFilterNet/requirements_dnsmos.txt)

</details>



This page documents the development processes, continuous integration, and continuous deployment infrastructure for the DeepFilterNet project. It provides information for developers contributing to the codebase, including how testing is performed, how code quality is maintained, and how releases are managed. For information about the testing framework specifically, see [Testing Framework](#8.1).

## Development Overview

DeepFilterNet employs a comprehensive development workflow that combines Rust and Python components with robust CI/CD pipelines to ensure high-quality releases across multiple platforms and deployment targets.

```mermaid
flowchart TD
    subgraph "Development Process"
        PR["Pull Request"] --> CITests["CI Tests"]
        CITests --> CodeReview["Code Review"]
        CodeReview --> Merge["Merge to Main"]
        Merge --> ReleaseTag["Release Tag"]
        ReleaseTag --> Deployment["Deployment"]
    end

    subgraph "Quality Checks"
        direction LR
        RustLint["Rust Linting\n(fmt, clippy)"]
        PythonLint["Python Linting\n(flake8, black, isort)"]
        UnitTests["Unit Tests"]
        IntegrationTests["Integration Tests"]
        PerformanceTests["Performance Tests\n(DNSMOS metrics)"]
    end

    PR --> RustLint
    PR --> PythonLint
    PR --> UnitTests
    PR --> IntegrationTests
    PR --> PerformanceTests
```

Sources: [.github/workflows/rust_lint.yml](), [.github/workflows/python_lint.yml](), [.github/workflows/test_df.yml]()

## CI/CD Infrastructure

DeepFilterNet uses GitHub Actions for all continuous integration and deployment processes. The CI/CD infrastructure is designed to support the hybrid Rust/Python architecture of the project while ensuring consistent quality across all deployment targets.

```mermaid
flowchart TD
    subgraph "CI Workflows"
        PushEvents["Push Events"] --> RustCI["Rust CI"]
        PushEvents --> PythonCI["Python CI"]
        PushEvents --> TestDF["Test DF"]
        
        PR["Pull Requests"] --> RustCI
        PR --> PythonCI
        PR --> TestDF
        
        Schedule["Scheduled Runs"] --> RustCI
        Schedule --> PythonCI
        Schedule --> TestDF
        Schedule --> TestPyPI["Test PyPI Release"]
    end
    
    subgraph "CD Workflows"
        TagPush["Tag Push\n(v*.*.*)"] --> CreateRelease["Create GitHub Release"]
        CreateRelease --> BuildArtifacts["Build Artifacts"]
        BuildArtifacts --> PublishPyPI["Publish to PyPI"]
        BuildArtifacts --> PublishGitHub["Publish to GitHub Releases"]
        
        Manual["Manual Trigger"] --> CreateRelease
    end
    
    RustCI --> |"Success"| MergePR["Merge PR"]
    PythonCI --> |"Success"| MergePR
    TestDF --> |"Success"| MergePR
    
    MergePR --> TagPush
```

Sources: [.github/workflows/publish.yml](), [.github/workflows/test_df.yml](), [.github/workflows/rust_lint.yml](), [.github/workflows/python_lint.yml](), [.github/workflows/test_pypi_release.yml]()

## Continuous Integration

### Rust CI

The Rust CI process ensures code quality through linting and testing of the Rust components of DeepFilterNet.

```mermaid
flowchart LR
    subgraph "Rust CI Pipeline"
        direction TB
        CodePush["Code Push"] --> FmtCheck["rustfmt Check"]
        CodePush --> ClippyCheck["Clippy Check"]
        CodePush --> TestRun["Run Tests"]
        CodePush --> BuildCheck["Build Check"]
        
        FmtCheck --> |"Success"| QualityAssured["Quality Assured"]
        ClippyCheck --> |"Success"| QualityAssured
        TestRun --> |"Success"| QualityAssured
        BuildCheck --> |"Success"| QualityAssured
    end
```

The Rust CI performs the following checks:
- **Formatting**: Ensures code follows the standard Rust formatting conventions using `rustfmt`
- **Linting**: Uses `clippy` to find potential issues, with warnings treated as errors (`-D warnings`)
- **Testing**: Runs tests for the Rust components with `--all-features`
- **Building**: Verifies that all packages build properly

Sources: [.github/workflows/rust_lint.yml:12-58]()

### Python CI

The Python CI process ensures code quality through linting and formatting checks of the Python components.

```mermaid
flowchart LR
    subgraph "Python CI Pipeline"
        direction TB
        CodePush["Code Push"] --> Flake8["Flake8 Check"]
        CodePush --> Black["Black Check"]
        CodePush --> Isort["Isort Check"]
        
        Flake8 --> |"Success"| QualityAssured["Quality Assured"]
        Black --> |"Success"| QualityAssured
        Isort --> |"Success"| QualityAssured
    end
```

The Python CI performs the following checks:
- **Flake8**: Checks for PEP 8 compliance and common programming errors
- **Black**: Verifies code is formatted according to Black's style
- **Isort**: Checks that imports are properly sorted and grouped

Sources: [.github/workflows/python_lint.yml:12-34]()

### Functional Testing

The functional testing workflow verifies that DeepFilterNet performs as expected on actual audio data.

```mermaid
flowchart TD
    subgraph "Functional Testing"
        TestInput["Test Audio Input"] --> PythonAPI["Python API Test"]
        TestInput --> RustAPI["Rust API Test"]
        
        PythonAPI --> MetricsCheck["Check DNSMOS Metrics"]
        RustAPI --> MetricsCheck
        
        MetricsCheck --> |"Pass"| TestPass["Test Passed"]
        MetricsCheck --> |"Fail"| TestFail["Test Failed"]
    end
```

The functional testing:
1. Tests the Python CLI (`deepFilter`) on sample audio data with different models (DeepFilterNet, DeepFilterNet2, DeepFilterNet3)
2. Tests the Rust CLI (`deep-filter`) with ONNX models
3. Verifies the enhanced audio quality using DNSMOS metrics (overall, signal, background noise, and distortion scores)

Sources: [.github/workflows/test_df.yml:131-153]()

## Continuous Deployment

DeepFilterNet's CD process automatically builds and publishes packages and binaries to both PyPI and GitHub Releases when a version tag is pushed.

### Release Artifacts

```mermaid
flowchart TD
    subgraph "DeepFilterNet Release Artifacts"
        Release["Version Tag Release"] --> PyPI["PyPI Packages"]
        Release --> GitHubReleases["GitHub Releases"]
        
        subgraph "PyPI Packages"
            DeepFilterLib["DeepFilterLib"]
            DeepFilterDataLoader["DeepFilterDataLoader"]
            DeepFilterNet["DeepFilterNet"]
        end
        
        subgraph "GitHub Releases"
            DeepFilterBinaries["deep-filter Binaries"]
            LADSPAPlugins["LADSPA Plugins"]
        end
    end
```

Sources: [.github/workflows/publish.yml:14-48](), [.github/workflows/publish.yml:49-192](), [.github/workflows/publish.yml:293-387](), [.github/workflows/publish.yml:388-482]()

### Build Matrix

The CD pipeline uses a build matrix to create artifacts for multiple platforms, architectures, and Python versions:

| Component | Python Versions | Platforms |
|-----------|----------------|-----------|
| PyDF (DeepFilterLib) | 3.8, 3.9, 3.10, 3.11 | Linux (x86_64, aarch64), macOS (x86_64, aarch64), Windows |
| PyDF-data (DeepFilterDataLoader) | 3.8, 3.9, 3.10, 3.11 | Linux (x86_64) |
| DeepFilterNet | n/a (pure Python) | All platforms |
| deep-filter binary | n/a | Linux (x86_64, armv7, aarch64), macOS (x86_64, aarch64), Windows |
| LADSPA Plugin | n/a | Linux (x86_64, armv7, aarch64), Windows |

Sources: [.github/workflows/publish.yml:54-103](), [.github/workflows/publish.yml:313-333](), [.github/workflows/publish.yml:404-435]()

## Release Process

The release process is triggered either automatically when a version tag (matching `v*[0-9]+.[0-9]+.[0-9]+`) is pushed or manually through workflow dispatch.

```mermaid
sequenceDiagram
    participant Developer
    participant GitHub
    participant PyPI
    
    Developer->>GitHub: Push Version Tag
    GitHub->>GitHub: Create Draft Release
    
    par Build Python Packages
        GitHub->>GitHub: Build Python Wheels (PyDF, PyDF-data)
        GitHub->>GitHub: Build DeepFilterNet Package
    and Build Binaries
        GitHub->>GitHub: Build deep-filter binaries
        GitHub->>GitHub: Build LADSPA plugins
    end
    
    GitHub->>PyPI: Publish Python Packages
    GitHub->>GitHub: Upload Binaries to Release
    GitHub->>Developer: Notify Release Complete
```

The release process includes:

1. **Versioning**: The version is extracted from the `libDF/Cargo.toml` manifest
2. **Release Creation**: A draft GitHub release is created
3. **Artifact Building**:
   - Python wheels for PyDF and PyDF-data for multiple platforms and Python versions
   - Pure Python package for DeepFilterNet
   - Rust binaries for deep-filter CLI
   - LADSPA plugin libraries
4. **Publishing**:
   - Python packages published to PyPI
   - Binaries and plugins uploaded to GitHub Releases

Sources: [.github/workflows/publish.yml:14-48](), [.github/workflows/publish.yml:213-242]()

## Dependency Management

DeepFilterNet uses Dependabot for automated dependency updates:

```mermaid
flowchart LR
    subgraph "Dependency Management"
        Dependabot["GitHub Dependabot"] --> RustDeps["Rust Dependencies"]
        Dependabot --> PythonDeps["Python Dependencies"]
        Dependabot --> ActionsDeps["GitHub Actions"]
        
        RustDeps --> PRs["Pull Requests"]
        PythonDeps --> PRs
        ActionsDeps --> PRs
        
        PRs --> CI["CI Checks"]
        CI --> |"Pass"| Merge["Merge"]
    end
```

Dependabot is configured to:
- Update Cargo dependencies daily for all Rust packages
- Update Python dependencies in `DeepFilterNet/` daily
- Update GitHub Actions dependencies weekly
- Group `tract` packages together to ensure compatibility

Sources: [.github/dependabot.yml]()

## Development Guidelines

When contributing to DeepFilterNet, developers should follow these guidelines:

1. **Code Quality**:
   - Rust code should pass rustfmt and clippy checks
   - Python code should pass flake8, black, and isort checks
   - All tests should pass

2. **Testing**:
   - New features should include tests
   - Speech enhancement quality should be verified with DNSMOS metrics

3. **Versioning**:
   - Follow semantic versioning
   - Update version in `libDF/Cargo.toml`

4. **Release Process**:
   - Create a tag following the pattern `v*.*.*`
   - Push the tag to trigger the release workflow

5. **Cross-Platform**:
   - Consider compatibility with all target platforms (Linux, macOS, Windows)
   - Consider ARM and x86 architectures

Sources: [.github/workflows/publish.yml](), [.github/workflows/test_df.yml](), [.github/workflows/rust_lint.yml](), [.github/workflows/python_lint.yml]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/python_lint.yml](.github/workflows/python_lint.yml)
- [.github/workflows/rust_lint.yml](.github/workflows/rust_lint.yml)
- [.github/workflows/test_df.yml](.github/workflows/test_df.yml)
- [.github/workflows/test_pypi_release.yml](.github/workflows/test_pypi_release.yml)
- [DeepFilterNet/df/scripts/print_model.py](DeepFilterNet/df/scripts/print_model.py)
- [DeepFilterNet/df/scripts/test_df.py](DeepFilterNet/df/scripts/test_df.py)
- [DeepFilterNet/requirements_dnsmos.txt](DeepFilterNet/requirements_dnsmos.txt)
- [libDF/src/logging.rs](libDF/src/logging.rs)

</details>



This document details the testing framework employed in the DeepFilterNet codebase. It covers unit testing, integration testing, continuous integration workflows, and the metrics used to evaluate speech enhancement quality. For information about the release process and CI/CD pipelines, see [Release Process](#8.2).

## Overview of Testing Strategy

DeepFilterNet employs a comprehensive testing strategy that spans across both Python and Rust codebases, ensuring that the speech enhancement models maintain consistent quality and output accuracy across different platforms and configurations.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        direction TB
        TestTypes["Testing Types"]
        TestTypes --> UnitTests["Unit Tests"]
        TestTypes --> IntegrationTests["Integration Tests"]
        TestTypes --> QualityTests["Quality Assurance"]
        
        UnitTests --> PyUnitTest["Python unittest\nDeepFilterNet Model Tests"]
        UnitTests --> RustUnitTest["Rust Tests\nCore Functionality"]
        
        IntegrationTests --> CrossPlatformTesting["Cross-Platform\nTesting"]
        IntegrationTests --> CliTesting["CLI Tool Testing"]
        IntegrationTests --> PyPiValidation["PyPI Package\nValidation"]
        
        QualityTests --> PythonLint["Python Linting\n(flake8, black, isort)"]
        QualityTests --> RustLint["Rust Linting\n(fmt, clippy)"]
    end
```

Sources: [.github/workflows/test_df.yml](), [.github/workflows/rust_lint.yml](), [.github/workflows/python_lint.yml](), [DeepFilterNet/df/scripts/test_df.py]()

## Python Unit Testing Framework

The core Python testing is built on the standard `unittest` framework. The main test script (`test_df.py`) defines a test case class `TestDfModels` that validates the output quality of all DeepFilterNet models.

```mermaid
classDiagram
    class TestDfModels {
        +setUpClass()
        +_test_model()
        +test_deepfilternet()
        +test_deepfilternet2()
        +test_deepfilternet3()
    }
    class unittest.TestCase {
        +setUp()
        +tearDown()
        +assertXXX()
    }
    TestDfModels --|> unittest.TestCase
```

Sources: [DeepFilterNet/df/scripts/test_df.py:97-146]()

### Test Case Structure

The test suite is organized as follows:

1. **Setup Phase**: In `setUpClass()`, the test environment is initialized and all models (DeepFilterNet, DeepFilterNet2, DeepFilterNet3) are loaded.
2. **Test Methods**: Each model has a dedicated test method (`test_deepfilternet()`, `test_deepfilternet2()`, `test_deepfilternet3()`).
3. **Model Testing Helper**: The `_test_model()` method implements the actual testing logic used by all test methods.

The `_test_model()` method performs these operations:
- Loads test audio files (noisy and clean)
- Enhances the noisy audio using the model
- Saves the enhanced audio
- Computes quality metrics (composite, STOI, SDR)
- Compares metrics with expected target values

Sources: [DeepFilterNet/df/scripts/test_df.py:97-146]()

### Audio Quality Metrics Testing

The testing framework evaluates speech enhancement quality using multiple metrics that serve as regression tests. Each model has expected metric values defined in the `TARGET_METRICS` dictionary:

| Model | Metrics Type | Expected Values |
|-------|-------------|-----------------|
| DeepFilterNet | composite | [2.307, 3.830, 2.364, 3.054, -2.763] |
| DeepFilterNet | stoi | 0.969 |
| DeepFilterNet | sdr | 18.885 |
| DeepFilterNet2 | composite | [2.872, 4.171, 2.756, 3.511, -0.912] |
| DeepFilterNet2 | stoi | 0.973 |
| DeepFilterNet2 | sdr | 19.417 |
| DeepFilterNet3 | composite | [3.047, 4.231, 2.770, 3.618, -1.515] |
| DeepFilterNet3 | stoi | 0.974 |
| DeepFilterNet3 | sdr | 20.015 |

The metrics are compared using a tolerance threshold to account for minor variations due to floating-point precision, environment differences, or implementation changes:
- Absolute tolerance: 1e-4
- Relative tolerance: 1e-4

Sources: [DeepFilterNet/df/scripts/test_df.py:18-19](), [DeepFilterNet/df/scripts/test_df.py:44-77]()

## Continuous Integration Testing Workflows

DeepFilterNet employs several GitHub Actions workflows for automated testing across different platforms and configurations.

```mermaid
flowchart TD
    subgraph "Continuous Integration"
        direction TB
        Triggers["CI Triggers"]
        Triggers --> Push["Push to\nRepository"]
        Triggers --> PR["Pull Request\nto main"]
        Triggers --> Schedule["Scheduled\n(Daily/Weekly)"]
        Triggers --> PyPIRelease["PyPI Release\nCompleted"]
        
        Workflows["CI Workflows"]
        Push --> Workflows
        PR --> Workflows
        Schedule --> Workflows
        PyPIRelease --> Workflows
        
        Workflows --> test_df["test_df.yml\nDF End-to-End Testing"]
        Workflows --> rust_lint["rust_lint.yml\nRust Code Quality"]
        Workflows --> python_lint["python_lint.yml\nPython Code Quality"]
        Workflows --> test_pypi["test_pypi_release.yml\nPyPI Package Testing"]
        
        test_df --> ModelOutput["Model Output Testing"]
        test_df --> CLItesting["CLI Tool Testing"]
        
        rust_lint --> RustFmt["Code Formatting"]
        rust_lint --> RustClippy["Static Analysis"]
        rust_lint --> RustTest["Unit Tests"]
        rust_lint --> RustBuild["Build Verification"]
        
        python_lint --> Flake8["Style Enforcement"]
        python_lint --> Black["Code Formatting"]
        python_lint --> ISort["Import Sorting"]
        
        test_pypi --> PyPIinstall["Install from PyPI"]
        test_pypi --> PyPItesting["Cross-Platform Testing"]
    end
```

Sources: [.github/workflows/test_df.yml](), [.github/workflows/rust_lint.yml](), [.github/workflows/python_lint.yml](), [.github/workflows/test_pypi_release.yml]()

### DF Output Testing Workflow

The main testing workflow (`test_df.yml`) validates the speech enhancement functionality across platforms:

1. **Environment Setup**:
   - Runs on Ubuntu and Windows
   - Installs Rust and Python dependencies
   - Sets up Poetry virtual environment

2. **Testing Stages**:
   - Runs the Python unit tests (`test_df.py`)
   - Tests the Python `deepFilter` CLI script with each model
   - Tests the Rust `deep-filter` CLI application
   - Validates outputs using DNSMOS metrics

This workflow ensures that all models produce the expected enhancement quality across platforms.

Sources: [.github/workflows/test_df.yml:19-154]()

### PyPI Package Testing

The PyPI release testing workflow (`test_pypi_release.yml`) validates the published Python package:

1. **Environment Setup**:
   - Runs on Ubuntu, macOS, and Windows
   - Installs Python dependencies
   - Installs DeepFilterNet directly from PyPI

2. **Testing Stages**:
   - Tests the `deepFilter` CLI script installed from PyPI
   - Validates outputs using DNSMOS metrics

This workflow ensures that the published package works correctly across platforms.

Sources: [.github/workflows/test_pypi_release.yml:13-67]()

## Code Quality Testing

In addition to functional testing, DeepFilterNet employs code quality testing to maintain code standards.

### Rust Code Quality

The Rust CI workflow (`rust_lint.yml`) runs the following checks:

1. **Code Formatting**: Uses `cargo fmt` to ensure consistent code style
2. **Static Analysis**: Uses `cargo clippy` to catch potential bugs and improve code quality
3. **Unit Tests**: Runs `cargo test` to verify core functionality
4. **Build Verification**: Runs `cargo build` to ensure compilation succeeds for all components

The workflow runs these checks with different configurations:
- Testing with and without optional features (HDF5, ALSA)
- Testing across multiple Rust packages (`deep_filter`, `DeepFilterLib`, `DeepFilterDataLoader`)

Sources: [.github/workflows/rust_lint.yml:10-59]()

### Python Code Quality

The Python CI workflow (`python_lint.yml`) runs the following checks:

1. **Flake8**: Enforces PEP 8 style guide
2. **Black**: Verifies consistent code formatting
3. **isort**: Ensures imports are properly organized

Sources: [.github/workflows/python_lint.yml:13-35]()

## Cross-Platform Testing Strategy

DeepFilterNet's testing strategy ensures functionality across different platforms:

```mermaid
flowchart LR
    subgraph "Cross-Platform Testing Matrix"
        direction TB
        Platforms["Platforms"]
        Platforms --> Ubuntu["Ubuntu\nLinux"]
        Platforms --> macOS["macOS"]
        Platforms --> Windows["Windows"]
        
        Components["Components Tested"]
        Components --> PyDFCore["Python Core\n(deepfilternet package)"]
        Components --> PyDFCLI["Python CLI\n(deepFilter command)"]
        Components --> RustCLI["Rust CLI\n(deep-filter command)"]
        
        Tests["Test Types"]
        Tests --> ModelAccuracy["Model Accuracy\n(DNSMOS metrics)"]
        Tests --> CLIfunctionality["CLI Functionality"]
        Tests --> CompileTest["Compilation Tests"]
    end
```

Sources: [.github/workflows/test_df.yml:21-28](), [.github/workflows/test_pypi_release.yml:18-20]()

### Platform-Specific Considerations

The testing workflows implement platform-specific logic:

1. **Windows**:
   - Additional dependencies (soundfile, msvc-runtime)
   - Different PATH handling
   - Special handling for Python installations

2. **Linux**:
   - Testing with system libraries (HDF5, ALSA)
   - Full testing matrix for all components

3. **macOS**:
   - Limited testing due to package compatibility issues
   - Focused on PyPI package verification

Sources: [.github/workflows/test_df.yml:56-60](), [.github/workflows/test_df.yml:87-94](), [.github/workflows/test_pypi_release.yml:36-41]()

## Dependency Management Testing

DeepFilterNet uses Dependabot to automatically test and update dependencies:

```mermaid
flowchart LR
    subgraph "Dependency Management"
        Dependabot["Dependabot\nAutomated Updates"]
        
        Dependabot --> CargoDeps["Cargo Dependencies\n(libDF, pyDF, etc)"]
        Dependabot --> PipDeps["Python Dependencies\n(DeepFilterNet)"]
        Dependabot --> ActionDeps["GitHub Actions\nDependencies"]
        
        CargoDeps --> TractGroup["Tract Group\n(ONNX Runtime)"]
        
        UpdateFreq["Update Frequency"]
        UpdateFreq --> CargoDaily["Cargo: Daily"]
        UpdateFreq --> PipDaily["Pip: Daily"]
        UpdateFreq --> ActionsWeekly["Actions: Weekly"]
    end
```

Sources: [.github/dependabot.yml]()

The dependency testing strategy ensures that DeepFilterNet remains compatible with updated dependencies while maintaining functionality.

## Logging and Debugging Support

The testing framework is supported by a custom logging system that facilitates diagnostics:

```mermaid
classDiagram
    class DfLogger {
        +sender: Sender<LogMessage>
        +level: Level
        +build(level: Level) -> (DfLogger, DfLogReceiver)
        +enabled(metadata: &Metadata) -> bool
        +log(record: &Record)
        +flush()
    }
    class Log {
        <<interface>>
        +enabled(metadata: &Metadata) -> bool
        +log(record: &Record)
        +flush()
    }
    DfLogger ..|> Log
```

The logging system enables:
- Controlled verbosity during tests
- Capture of test output for analysis
- Module and line number tracking

Sources: [libDF/src/logging.rs]()

## Conclusion

The DeepFilterNet testing framework provides comprehensive validation of speech enhancement functionality through:

1. **Unit Testing**: Python and Rust unit tests for core components
2. **Integration Testing**: Cross-platform testing of CLI tools and model outputs
3. **Quality Metrics**: Objective metrics to validate enhancement quality
4. **Code Quality**: Automated checks for code style and potential issues
5. **CI/CD Integration**: Automated validation through GitHub Actions

This multi-faceted approach ensures that DeepFilterNet maintains high quality and consistent performance across platforms and configurations.

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)

</details>



## Purpose and Scope

This document outlines the continuous integration and continuous deployment (CI/CD) pipeline for DeepFilterNet, describing how releases are triggered, built, and published. It covers the automated workflow for building Python packages, binary executables, and LADSPA plugins across multiple platforms and Python versions.

## Release Workflow Overview

The DeepFilterNet project uses GitHub Actions to automate its release process. The workflow builds and publishes multiple components:

1. Python packages (wheels) for the Rust bindings (`pyDF` and `pyDF-data`)
2. Python package for the main DeepFilterNet functionality
3. Command-line binary executable (`deep-filter`)
4. LADSPA plugin for audio applications

```mermaid
flowchart TD
    trigger["Release Trigger\n(Manual or Tag Push)"]
    create["Create GitHub\nRelease Draft"]
    
    subgraph "Build Phase"
        pydf["Build pyDF Wheels\n(Multiple Python Versions)"]
        pydfdata["Build pyDF-data Wheels\n(Multiple Python Versions)"]
        dfn["Build DeepFilterNet\nPython Package"]
        binary["Build deep-filter\nBinary"]
        ladspa["Build LADSPA\nPlugin"]
    end
    
    publish["Publish to PyPI"]
    release["Upload Artifacts to\nGitHub Release"]
    
    trigger --> create
    create --> pydf
    create --> pydfdata
    create --> dfn
    create --> binary
    create --> ladspa
    
    pydf --> publish
    pydfdata --> publish
    dfn --> publish
    
    binary --> release
    ladspa --> release
```

Sources: [.github/workflows/publish.yml:1-38](), [.github/workflows/publish.yml:213-242]()

## Release Triggers

DeepFilterNet releases can be initiated in two ways:

1. **Manual Trigger**: Using the GitHub Actions workflow dispatch with a specified tag
2. **Tag Push**: Automatically when a tag matching the pattern `v*[0-9]+.[0-9]+.[0-9]+` is pushed

The version number for the release is extracted from the Cargo.toml manifest in the libDF directory.

```mermaid
flowchart LR
    subgraph "Manual Trigger"
        workflow["Workflow Dispatch"]
        tag_input["Tag Input Parameter"]
    end
    
    subgraph "Automatic Trigger"
        git_push["Git Push"]
        version_tag["Tag: v*[0-9]+.[0-9]+.[0-9]+"]
    end
    
    extract["Extract Version from\nlibDF/Cargo.toml"]
    create["Create GitHub Release Draft"]
    
    workflow --> tag_input
    tag_input --> extract
    git_push --> version_tag
    version_tag --> extract
    extract --> create
```

Sources: [.github/workflows/publish.yml:3-11](), [.github/workflows/publish.yml:31-39]()

## Build Matrix

The release process uses a build matrix to create artifacts for multiple platforms and Python versions. This ensures broad compatibility across different environments.

### Python Wheels Build Matrix

| Component | Python Versions | Platforms |
|-----------|----------------|-----------|
| pyDF      | 3.8, 3.9, 3.10, 3.11 | Linux x86, Linux ARM, macOS x86, macOS ARM, Windows |
| pyDF-data | 3.8, 3.9, 3.10, 3.11 | Linux x86 |
| DeepFilterNet | *(any)* | Platform-independent |

Sources: [.github/workflows/publish.yml:56-102]()

### Binary and Plugin Build Matrix

| Component | Platforms |
|-----------|-----------|
| deep-filter binary | Linux x86, Linux ARM v7, Linux ARM aarch64, macOS x86, macOS ARM, Windows |
| LADSPA plugin | Linux x86, Linux ARM v7, Linux ARM aarch64, Windows |

Sources: [.github/workflows/publish.yml:313-334](), [.github/workflows/publish.yml:404-435]()

## Building Components

### Python Packages

The build process for Python packages involves:

1. **Rust Libraries with Python Bindings**:
   - `pyDF`: DeepFilterLib - The core speech enhancement functionality
   - `pyDF-data`: DeepFilterDataLoader - Dataset handling for training

2. **Pure Python Package**:
   - `DeepFilterNet`: High-level API and user interface

The Rust libraries are built using Maturin, which handles creating Python wheels with native code extensions.

```mermaid
flowchart TD
    subgraph "Building pyDF/pyDF-data"
        maturin["Maturin Build"]
        release["--profile=release-lto"]
        target["--target Platform"]
        python["--interpreter Python Version"]
        output["--output target/wheels/"]
    end
    
    subgraph "Building DeepFilterNet"
        poetry["Poetry Build"]
        dist["DeepFilterNet/dist/"]
    end
    
    maturin --> release
    maturin --> target
    maturin --> python
    maturin --> output
    
    poetry --> dist
```

Sources: [.github/workflows/publish.yml:163-171](), [.github/workflows/publish.yml:203-207]()

### Command-line Binary and LADSPA Plugin

The command-line binary and LADSPA plugin are built using Cargo/Cross for each target platform:

```mermaid
flowchart TD
    subgraph "Binary Build Process"
        cargo_bin["Cross/Cargo Build"]
        profile_bin["--profile=release"]
        features["--features bin,tract,use-jemalloc,\nwav-utils,transforms,default-model"]
        package["--package deep_filter"]
        bin["--bin deep-filter"]
        target_bin["--target Platform"]
    end
    
    subgraph "LADSPA Build Process"
        cargo_ladspa["Cross/Cargo Build"]
        profile_ladspa["--profile=release-lto"]
        package_ladspa["--package deep-filter-ladspa"]
        target_ladspa["--target Platform"]
    end
    
    cargo_bin --> profile_bin
    cargo_bin --> features
    cargo_bin --> package
    cargo_bin --> bin
    cargo_bin --> target_bin
    
    cargo_ladspa --> profile_ladspa
    cargo_ladspa --> package_ladspa
    cargo_ladspa --> target_ladspa
```

Sources: [.github/workflows/publish.yml:359-371](), [.github/workflows/publish.yml:468]()

## Cross-Platform Compilation

For non-native platforms, the release process uses:

1. **Cross**: A tool for cross-compilation of Rust code
2. **Manylinux Containers**: For building Linux wheels on different architectures
3. **Target-specific Configurations**: For each supported platform

```mermaid
flowchart LR
    subgraph "Target Platforms"
        x86_linux["x86_64-unknown-linux-gnu/musl"]
        arm_v7["armv7-unknown-linux-gnueabihf"]
        aarch64["aarch64-unknown-linux-gnu"]
        macos_x86["x86_64-apple-darwin"]
        macos_arm["aarch64-apple-darwin"]
        windows["x86_64-pc-windows-msvc"]
    end
    
    subgraph "Build Tools"
        cross["Cross"]
        manylinux["Manylinux Containers"]
        native["Native Build"]
    end
    
    cross --> x86_linux
    cross --> arm_v7
    cross --> aarch64
    
    manylinux --> x86_linux
    manylinux --> arm_v7
    manylinux --> aarch64
    
    native --> macos_x86
    native --> macos_arm
    native --> windows
```

Sources: [.github/workflows/publish.yml:350-358](), [.github/workflows/publish.yml:244-291]()

## Publishing Process

The final stage of the release process involves:

1. **PyPI Publication**: Publishing Python wheels to PyPI
2. **GitHub Release**: Uploading binaries and plugins to the GitHub release

```mermaid
flowchart TD
    artifacts["Collect Build Artifacts"]
    
    subgraph "PyPI Publication"
        maturin_upload["Maturin Upload"]
        pypi["PyPI Repository"]
    end
    
    subgraph "GitHub Release"
        gh_upload["GitHub CLI Upload"]
        gh_release["GitHub Release"]
    end
    
    artifacts --> maturin_upload
    artifacts --> gh_upload
    
    maturin_upload --> pypi
    gh_upload --> gh_release
```

Sources: [.github/workflows/publish.yml:223-242](), [.github/workflows/publish.yml:383-386](), [.github/workflows/publish.yml:479-482]()

## Release Artifacts

A complete DeepFilterNet release includes:

### Python Packages (PyPI)

1. **DeepFilterLib**: Python bindings for the Rust core library (`pyDF`)
2. **DeepFilterDataLoader**: Python bindings for the data loading components (`pyDF-data`)
3. **DeepFilterNet**: High-level Python package

### Binary Artifacts (GitHub Release)

1. **deep-filter-[version]-[target]**: Command-line executable for each platform
2. **libdeep_filter_ladspa-[version]-[target].so/.dll**: LADSPA plugin for each platform

```mermaid
flowchart LR
    subgraph "PyPI Packages"
        lib["DeepFilterLib"]
        data["DeepFilterDataLoader"]
        net["DeepFilterNet"]
    end
    
    subgraph "GitHub Release Artifacts"
        bin["deep-filter Binary"]
        plugin["LADSPA Plugin"]
    end
    
    release["v[version] Release"]
    
    release --> lib
    release --> data
    release --> net
    release --> bin
    release --> plugin
```

Sources: [.github/workflows/publish.yml:363-363](), [.github/workflows/publish.yml:465-465]()

## Versioning

The version number for all components is synchronized and extracted from the `libDF/Cargo.toml` file. This ensures consistency across all artifacts and packages in a release.

For pre-release versions (ending with `-pre`), the short git commit hash is appended to the version number.

Sources: [.github/workflows/publish.yml:31-39]()

---

# Page: Logging and Utilities

# Logging and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DeepFilterNet/df/logger.py](DeepFilterNet/df/logger.py)
- [DeepFilterNet/df/scripts/model_summary.py](DeepFilterNet/df/scripts/model_summary.py)
- [DeepFilterNet/df/utils.py](DeepFilterNet/df/utils.py)
- [libDF/src/transforms.rs](libDF/src/transforms.rs)
- [libDF/src/util.rs](libDF/src/util.rs)

</details>



This page documents the logging system and utility functions used throughout DeepFilterNet. These components provide essential infrastructure for debugging, monitoring, and common operations across both the Python and Rust parts of the codebase.

## Overview

DeepFilterNet employs a structured logging system and various utility functions that facilitate development, debugging, and model evaluation. The codebase implements:

1. A customized logging system built on `loguru` for Python components
2. Utility functions in both Python and Rust for common operations
3. Error handling mechanisms specific to audio processing scenarios

```mermaid
flowchart TD
    subgraph "Python Logging System"
        Logger["loguru Logger"]
        LogInit["init_logger()"]
        CustomFormats["Formatter Class"]
        MetricsLog["log_metrics()"]
        ModelLog["log_model_summary()"]
        WarningUtils["warn_once(), log_deprecated()"]
        DupFilter["DuplicateFilter"]
    end
    
    subgraph "Python Utilities"
        DeviceUtils["get_device()"]
        TensorUtils["as_complex(), as_real()"]
        GitUtils["get_commit_hash(), get_branch_name()"]
        MathUtils["angle(), angle_re_im()"]
        FileUtils["download_file(), get_cache_dir()"]
    end
    
    subgraph "Rust Utilities"
        RNG["SeededRng"]
        ThreadRNG["thread_rng()"]
        UtilErrors["UtilsError"]
    end
    
    Logger --> LogInit
    Logger --> CustomFormats
    Logger --> WarningUtils
    Logger --> MetricsLog
    Logger --> ModelLog
    WarningUtils --> DupFilter
    
    LogInit --> GitUtils
```

Sources: [DeepFilterNet/df/logger.py:1-223](), [DeepFilterNet/df/utils.py:1-246](), [libDF/src/util.rs:1-98]()

## Logging System

The logging system in DeepFilterNet is built on top of the `loguru` library, providing structured and configurable logging capabilities.

### Logger Initialization

The logger is initialized through the `init_logger` function which configures output handlers (stdout, stderr, and optionally a file), sets the log level, and customizes the formatting.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Logger as "init_logger()"
    participant Loguru as "loguru"
    participant System as "System Info"
    
    App->>Logger: call init_logger(file, level, model)
    Logger->>Loguru: remove default handler
    Logger->>Loguru: add stdout handler with format
    opt file parameter provided
        Logger->>Loguru: add file handler
    end
    Logger->>System: get_host(), get_commit_hash()
    Logger->>Loguru: log system information
    Logger->>Loguru: register custom levels (WARNONCE, DEPRECATED)
    Logger->>App: return initialized logger
```

Sources: [DeepFilterNet/df/logger.py:21-68]()

Notable features of the logger initialization:

- Configurable log level (`INFO`, `DEBUG`, etc.)
- Optional file output
- Custom log formatting based on debug mode
- System information logging (host, git commit, branch)
- Special log levels for warnings and deprecation notices

### Custom Log Levels and Functions

The logger defines two special log levels:

1. `WARNONCE` - For warnings that should only appear once
2. `DEPRECATED` - For deprecated functionality warnings

```python
# Example usage:
warn_once("This will only appear once in the logs")
log_deprecated("This feature is deprecated, use X instead")
```

The `DuplicateFilter` class prevents duplicate log messages from cluttering the output.

Sources: [DeepFilterNet/df/logger.py:71-168]()

### Metrics Logging

The `log_metrics` function provides structured logging of model metrics:

```python
metrics = {"loss": 0.342, "accuracy": 0.95, "stage_1_snr": 12.5}
log_metrics("Training", metrics)
# Output: Training | loss: 0.34200 | accuracy: 0.95000 | stage 1 | snr: 12.50000
```

The function intelligently formats metrics based on their magnitude and groups metrics by stages for clearer output.

Sources: [DeepFilterNet/df/logger.py:109-150]()

### Model Summary Logging

The `log_model_summary` function logs a summary of the model architecture, parameters, and computational complexity:

```
Model complexity: 2.345M #Params, 1.2M MACS
```

This is useful for understanding the computational requirements of different model configurations.

Sources: [DeepFilterNet/df/logger.py:174-222](), [DeepFilterNet/df/scripts/model_summary.py:1-61]()

## Python Utilities

DeepFilterNet includes a collection of Python utility functions for various common operations:

### Device Management

```python
device = get_device()  # Returns torch.device based on availability and configuration
```

The `get_device` function determines the appropriate PyTorch device (CPU or CUDA) based on hardware availability and configuration settings.

Sources: [DeepFilterNet/df/utils.py:20-29]()

### Tensor Manipulation

Functions for handling complex tensors:

- `as_complex(x)`: Converts a real tensor with last dimension of size 2 to a complex tensor
- `as_real(x)`: Ensures a tensor is in real representation
- `angle(x)` and `angle_re_im(re, im)`: Custom autograd functions for robust computation of complex angle

Sources: [DeepFilterNet/df/utils.py:32-76]()

### Git Repository Utilities

Functions to interact with Git repository information:

- `get_git_root()`: Gets the top-level git directory
- `get_commit_hash()`: Gets the current git commit hash
- `get_branch_name()`: Gets the current git branch name

These functions are used during logger initialization to record version information.

Sources: [DeepFilterNet/df/utils.py:139-175]()

### File and Cache Management

- `download_file(url, download_dir, extract)`: Downloads a file from a URL, with optional extraction
- `get_cache_dir()`: Gets the cache directory for DeepFilterNet, platform-dependent

Sources: [DeepFilterNet/df/utils.py:206-246]()

## Rust Utilities

The Rust components of DeepFilterNet include utilities focused on error handling and random number generation:

### Random Number Generation

The Rust code includes a thread-local random number generator that ensures reproducibility by using the same seed across different threads:

```mermaid
flowchart TD
    SeedFn["seed_from_u64(seed)"]
    ThreadLocal["THREAD_SEEDED_RNG\n(thread_local!)"]
    RngAccess["thread_rng()"]
    SeededRng["SeededRng struct"]
    Distributions["uniform(), log_uniform()"]
    
    SeedFn -->|"initializes"| ThreadLocal
    RngAccess -->|"accesses"| ThreadLocal
    RngAccess -->|"returns"| SeededRng
    SeededRng -->|"provides"| Distributions
```

Sources: [libDF/src/util.rs:1-98]()

The main components are:

- `seed_from_u64(x)`: Sets the random seed for the current thread
- `thread_rng()`: Gets the thread-local random number generator
- `SeededRng`: Struct that implements `RngCore` and provides various random distribution methods

### Error Handling

The Rust code uses the `thiserror` crate to define error types:

- `UtilsError`: Enumerates errors that can occur in utility functions

Sources: [libDF/src/util.rs:15-24]()

## Logging Best Practices

When using the logging system in DeepFilterNet:

1. Initialize the logger early in your application:
   ```python
   from df.logger import init_logger
   init_logger(file="output.log", level="INFO")
   ```

2. Use the appropriate log level:
   ```python
   from loguru import logger
   logger.debug("Detailed debugging information")
   logger.info("Normal operation information")
   logger.warning("Warning message")
   logger.error("Error message")
   ```

3. Use structured logging for metrics:
   ```python
   from df.logger import log_metrics
   log_metrics("Validation", {"loss": 0.5, "accuracy": 0.92})
   ```

4. Use `warn_once` for warnings that should only appear once:
   ```python
   from df.logger import warn_once
   warn_once("This warning will only appear once")
   ```

Sources: [DeepFilterNet/df/logger.py:1-223]()

## Performance Considerations

- The `DuplicateFilter` maintains a set of previously seen messages, which can grow over time. For very long-running applications, this could potentially consume memory.
- The `log_model_summary` function calculates model complexity by running a forward pass with dummy inputs, which can be computationally expensive for large models.

Sources: [DeepFilterNet/df/logger.py:153-168](), [DeepFilterNet/df/logger.py:174-222]()

## Integration with Audio Transforms

The utilities and logging systems integrate closely with the audio transformation functions. Error types from the transform operations are logged appropriately:

```mermaid
flowchart TD
    subgraph "Audio Transforms"
        STFT["stft()"]
        ISTFT["istft()"]
        FFT["fft(), fft_with_output()"]
        IFFT["ifft(), ifft_with_output()"]
        ERB["erb(), erb_with_output()"]
    end
    
    subgraph "Error Handling"
        TransformError["TransformError enum"]
        ResultType["Result<T> type"]
    end
    
    subgraph "Logging"
        Logger["logger.error()"]
    end
    
    STFT --> TransformError
    ISTFT --> TransformError
    FFT --> TransformError
    IFFT --> TransformError
    ERB --> TransformError
    
    TransformError --> ResultType
    ResultType -->|"If Err"| Logger
```

Sources: [libDF/src/transforms.rs:9-19](), [libDF/src/transforms.rs:90-145]()

## Summary

The logging and utility systems in DeepFilterNet provide:

1. A structured and configurable logging system that facilitates debugging and monitoring
2. Common utility functions for device management, tensor operations, and file handling in Python
3. Thread-local random number generation in Rust for reproducible results
4. Error handling mechanisms tailored to audio processing operations

These components form the foundation for the rest of the DeepFilterNet codebase, enabling robust development, testing, and deployment of the speech enhancement system.