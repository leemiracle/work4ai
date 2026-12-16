<!-- source: DeepWiki mcp.deepwiki.com · repo Rikorose/DeepFilterNet · page 2 System Architecture · fetched 2026-11-25 -->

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

