<!-- source: DeepWiki mcp.deepwiki.com · repo Rikorose/DeepFilterNet · page 7 Deployment Options · fetched 2026-11-25 -->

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

