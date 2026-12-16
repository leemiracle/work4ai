<!-- source: DeepWiki mcp.deepwiki.com · repo Rikorose/DeepFilterNet · page 1 Overview · fetched 2026-11-25 -->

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

