# Page: Home

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This documentation covers the Silero VAD (Voice Activity Detection) system, a pre-trained enterprise-grade Voice Activity Detector that provides fast, accurate speech detection capabilities across multiple programming languages and deployment environments. The system supports both batch processing of audio files and real-time streaming applications.

For detailed installation instructions, see [Installation and Setup](#3). For basic usage patterns, see [Basic Usage](#4). For advanced streaming applications, see [Advanced Usage](#5). For language-specific implementations, see [Language Integrations](#6).

## System Overview

### Core System Architecture

The Silero VAD system is built around a modular architecture that separates model management, audio processing, and detection logic:

```mermaid
graph TB
    subgraph "Model Loading Layer"
        A["load_silero_vad()"]
        B["torch.hub.load()"]
        C["OnnxWrapper"]
        D["JIT Model"]
    end
    
    subgraph "Audio Processing Layer"
        E["read_audio()"]
        F["save_audio()"]
        G["Audio Tensor Processing"]
    end
    
    subgraph "Detection Engine"
        H["get_speech_timestamps()"]
        I["VADIterator"]
        J["collect_chunks()"]
        K["drop_chunks()"]
    end
    
    subgraph "Model Assets"
        L["silero_vad.onnx"]
        M["silero_vad.jit"]
    end
    
    A --> C
    A --> D
    B --> C
    B --> D
    C --> L
    D --> M
    
    E --> G
    G --> H
    G --> I
    
    H --> J
    H --> K
    I --> J
    I --> K
    
    J --> F
    
    style A fill:#e3f2fd
    style H fill:#f3e5f5
    style I fill:#f3e5f5
```

**Sources:** [README.md:65-90]()

### Processing Flow Diagram

The system provides two primary processing modes for different use cases:

```mermaid
flowchart TD
    subgraph "Input Sources"
        A["Audio File"]
        B["Microphone Stream"]
    end
    
    subgraph "Audio Loading"
        C["read_audio()"]
        D["Real-time Buffer"]
    end
    
    subgraph "Model Selection"
        E["load_silero_vad()"]
        F["Model Format Choice"]
        G["silero_vad.jit"]
        H["silero_vad.onnx"]
    end
    
    subgraph "Processing Mode"
        I["get_speech_timestamps()"]
        J["VADIterator()"]
    end
    
    subgraph "Output Processing"
        K["Speech Timestamps"]
        L["collect_chunks()"]
        M["save_audio()"]
    end
    
    A --> C
    B --> D
    C --> I
    D --> J
    
    E --> F
    F --> G
    F --> H
    G --> I
    G --> J
    H --> I
    H --> J
    
    I --> K
    J --> K
    K --> L
    L --> M
```

**Sources:** [README.md:65-90]()

## Quick Start

### Installation

The system can be installed using pip:

```bash
pip install silero-vad
```

### Basic Usage Examples

**Method 1: Direct Package Import**
```python
from silero_vad import load_silero_vad, read_audio, get_speech_timestamps

model = load_silero_vad()
wav = read_audio('path_to_audio_file')
speech_timestamps = get_speech_timestamps(
    wav,
    model,
    return_seconds=True,
)
```

**Method 2: PyTorch Hub**
```python
import torch
torch.set_num_threads(1)

model, utils = torch.hub.load(repo_or_dir='snakers4/silero-vad', model='silero_vad')
(get_speech_timestamps, _, read_audio, _, _) = utils

wav = read_audio('path_to_audio_file')
speech_timestamps = get_speech_timestamps(
    wav,
    model,
    return_seconds=True,
)
```

**Sources:** [README.md:62-90]()

## Key Features

| Feature | Description | Performance |
|---------|-------------|-------------|
| **Accuracy** | Excellent results on speech detection tasks | See [Quality Metrics](#2) |
| **Speed** | Single audio chunk processing | <1ms per 30ms chunk |
| **Model Size** | Lightweight JIT model | ~2MB |
| **Language Support** | Trained on diverse corpora | 6000+ languages |
| **Sampling Rates** | Flexible rate support | 8kHz, 16kHz |
| **Portability** | Cross-platform deployment | PyTorch + ONNX ecosystems |
| **License** | No vendor lock-in | MIT License |

**Sources:** [README.md:97-124]()

## System Dependencies

### Core Requirements

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.8+ | Runtime environment |
| PyTorch | ≥1.12.0 | Deep learning framework |
| torchaudio | ≥0.12.0 | Audio I/O operations |
| onnxruntime | ≥1.16.1 | ONNX model execution |

### Audio Backend Options

The system requires one of the following audio backends:

1. **FFmpeg**: `conda install -c conda-forge 'ffmpeg<7'`
2. **sox_io**: `apt-get install sox` (tested on libsox 14.4.2) 
3. **soundfile**: `pip install soundfile`

**Sources:** [README.md:37-59]()

## Project Structure

### Multi-Language Implementation Matrix

```mermaid
graph LR
    subgraph "Model Formats"
        A["silero_vad.onnx"]
        B["silero_vad.jit"]
    end
    
    subgraph "Language Implementations"
        C["Python (Reference)"]
        D["C++ ONNX"]
        E["C++ LibTorch"]
        F["Java"]
        G["Go"]
        H["C#"]
        I["Rust"]
        J["Haskell"]
    end
    
    A --> D
    A --> F
    A --> G
    A --> H
    A --> I
    B --> C
    B --> E
    B --> J
    
    style A fill:#fff3e0
    style B fill:#fff3e0
    style C fill:#e8f5e8
```

**Sources:** [README.md:174-178]()

## Typical Use Cases

The system addresses multiple deployment scenarios:

- **IoT/Edge/Mobile**: Lightweight model deployment for resource-constrained devices
- **Data Processing**: Voice detection for audio dataset cleaning and preparation  
- **Telephony**: Call-center automation and voice bot applications
- **Voice Interfaces**: Real-time voice activity detection for interactive systems

**Sources:** [README.md:130-134]()

## Community and Support

### Resources

- **Interactive Examples**: Colab notebook for hands-on experimentation
- **Real-time Demos**: Video demonstrations of streaming capabilities
- **Multi-language Examples**: Implementation guides for various programming languages
- **Performance Benchmarks**: Detailed metrics for different deployment scenarios

### Getting Help

- **Issues**: [GitHub Issues](https://github.com/snakers4/silero-vad/issues) for bug reports
- **Discussions**: [GitHub Discussions](https://github.com/snakers4/silero-vad/discussions) for questions
- **Community**: [Telegram Chat](https://t.me/silero_speech) for real-time support
- **Contact**: hello@silero.ai for direct communication

**Sources:** [README.md:148-154]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hubconf.py](hubconf.py)
- [src/silero_vad/utils_vad.py](src/silero_vad/utils_vad.py)

</details>



This document provides a comprehensive overview of the Silero Voice Activity Detection (VAD) system architecture. It explains the high-level design, core components, data flow patterns, and integration approaches used throughout the system. For specific installation instructions or usage examples, see [Installation and Setup](#3) and [Basic Usage](#4).

## System Overview

Silero VAD is structured as a modular voice activity detection system designed for deployment across multiple platforms and programming languages. The architecture follows a core-and-extensions pattern with a pre-trained neural network model at its center, supported by utility functions and language-specific wrappers.

### High-Level Architecture Diagram

```mermaid
graph TB
    subgraph "Core Components"
        Model["VAD Neural Network Model<br>(silero_vad.jit & silero_vad.onnx)"]
        Utils["Utility Functions<br>(get_speech_timestamps, VADIterator, etc.)"]
    end
    
    subgraph "Access Layers"
        PyTorch["PyTorch Hub Interface<br>(silero_vad())"]
        PIP["pip Package Interface<br>(load_silero_vad())"]
        Direct["Direct Repository Access"]
    end
    
    subgraph "Integration Layers"
        PyInt["Python Integration"]
        CppInt["C++ Integration<br>(ONNX & LibTorch)"]
        OtherInt["Other Language Integrations<br>(Java, Go, C#, Rust, etc.)"]
    end
    
    Model --> Utils
    
    PyTorch --> Model
    PIP --> Model
    Direct --> Model
    
    Utils --> PyInt
    Utils --> CppInt
    Model --> OtherInt
```

Sources: [hubconf.py:1-56](), [src/silero_vad/utils_vad.py:1-594]()

## Core Components

The Silero VAD system consists of several key architectural components that work together to provide voice activity detection functionality.

### Model Formats

The foundational component is the pre-trained neural network model, available in two formats:

1. **JIT Model** (`silero_vad.jit`) - PyTorch's Just-In-Time compiled format for Python environments
2. **ONNX Model** (`silero_vad.onnx`) - Open Neural Network Exchange format for cross-language compatibility

### Model Loading Mechanisms

The primary mechanism for loading models is:

1. **PyTorch Hub Loading** - Implemented in `hubconf.py` via the `silero_vad()` function [hubconf.py:26-56]()
2. **Direct Package Import** - Users can directly import utilities from the `silero_vad` package and use `init_jit_model()` or `OnnxWrapper` classes

The `silero_vad()` function returns a tuple containing the model and a set of utility functions: `(get_speech_timestamps, save_audio, read_audio, VADIterator, collect_chunks)` [hubconf.py:50-54]().

### Utility Functions

A comprehensive set of utility functions forms the API layer that developers interact with:

| Function/Class | Purpose | Key Implementation Details |
|----------------|---------|---------------------------|
| `get_speech_timestamps()` | Detect speech segments in batch audio | Main VAD function [utils_vad.py:191-395](), processes complete audio files |
| `read_audio()` | Read audio files for processing | Handles multiple backends (sox, soundfile, ffmpeg) [utils_vad.py:137-164]() |
| `save_audio()` | Save processed audio segments | Writes 16-bit audio files [utils_vad.py:167-170]() |
| `collect_chunks()` | Extract speech segments from audio | Concatenates audio chunks based on timestamps [utils_vad.py:492-535]() |
| `drop_chunks()` | Remove speech segments from audio | Removes specified audio chunks [utils_vad.py:538-584]() |
| `VADIterator` | Process audio in streaming mode | Stateful streaming interface [utils_vad.py:398-489]() |
| `OnnxWrapper` | Interface for ONNX models | Manages ONNX runtime sessions and state [utils_vad.py:9-110]() |
| `init_jit_model()` | Initialize JIT model | Loads PyTorch JIT models [utils_vad.py:173-177]() |

### Component Relationship Diagram

```mermaid
graph TD
    subgraph ModelFiles["Model Files"]
        JIT["silero_vad.jit"]
        ONNX_16["silero_vad.onnx"]
        ONNX_15["silero_vad_16k_op15.onnx"]
    end
    
    subgraph EntryPoints["Entry Points"]
        HubFunc["hubconf.silero_vad()"]
        DirectImport["from silero_vad.utils_vad import ..."]
    end
    
    subgraph ModelWrappers["Model Wrappers"]
        OnnxWrapper["OnnxWrapper"]
        InitJit["init_jit_model()"]
    end
    
    subgraph CoreFunctions["Core Functions"]
        GST["get_speech_timestamps()"]
        VADIter["VADIterator"]
        ReadAudio["read_audio()"]
        SaveAudio["save_audio()"]
        CollectChunks["collect_chunks()"]
        DropChunks["drop_chunks()"]
    end
    
    HubFunc --> OnnxWrapper
    HubFunc --> InitJit
    DirectImport --> OnnxWrapper
    DirectImport --> InitJit
    
    ONNX_16 --> OnnxWrapper
    ONNX_15 --> OnnxWrapper
    JIT --> InitJit
    
    OnnxWrapper --> GST
    OnnxWrapper --> VADIter
    InitJit --> GST
    InitJit --> VADIter
    
    ReadAudio --> GST
    GST --> CollectChunks
    GST --> SaveAudio
    VADIter --> SaveAudio
```

Sources: [hubconf.py:26-56](), [src/silero_vad/utils_vad.py:9-594]()

## Model Loading Flow

The model loading process follows the PyTorch Hub pattern with conditional model format selection:

### Model Loading Flow Diagram

```mermaid
flowchart TD
    Start["User Access Point"]
    
    subgraph HubPath["PyTorch Hub Path"]
        TorchHub["torch.hub.load('snakers4/silero-vad', 'silero_vad')"]
        HubConf["hubconf.silero_vad()"]
    end
    
    subgraph DirectPath["Direct Import Path"]
        DirectImport["from silero_vad.utils_vad import OnnxWrapper, init_jit_model"]
        ManualLoad["Manual model instantiation"]
    end
    
    subgraph LoadingLogic["Loading Logic"]
        CheckONNX{"onnx parameter?"}
        CheckOpset{"opset_version check"}
        ModelDir["model_dir = 'src/silero_vad/data'"]
        InitJIT["init_jit_model(silero_vad.jit)"]
        InitONNX["OnnxWrapper(model_path, force_onnx_cpu)"]
    end
    
    subgraph ModelFiles["Model Files"]
        JIT["silero_vad.jit"]
        ONNX16["silero_vad.onnx"]
        ONNX15["silero_vad_16k_op15.onnx"]
    end
    
    subgraph ReturnValues["Return Values"]
        ModelUtils["(model, utils_tuple)"]
        Utils["(get_speech_timestamps, save_audio, read_audio, VADIterator, collect_chunks)"]
    end
    
    Start --> TorchHub
    Start --> DirectImport
    TorchHub --> HubConf
    DirectImport --> ManualLoad
    
    HubConf --> CheckONNX
    CheckONNX -->|"True"| CheckOpset
    CheckONNX -->|"False"| ModelDir
    CheckOpset --> ModelDir
    
    ModelDir -->|"onnx=False"| InitJIT
    ModelDir -->|"onnx=True, opset=16"| InitONNX
    ModelDir -->|"onnx=True, opset=15"| InitONNX
    
    InitJIT --> JIT
    InitONNX --> ONNX16
    InitONNX --> ONNX15
    
    JIT --> ModelUtils
    ONNX16 --> ModelUtils
    ONNX15 --> ModelUtils
    ModelUtils --> Utils
```

Sources: [hubconf.py:26-56](), [src/silero_vad/utils_vad.py:9-24](), [src/silero_vad/utils_vad.py:173-177]()

## Functional Data Flow

The data flow in Silero VAD follows two main patterns: batch processing and streaming processing.

### Batch Processing Data Flow

```mermaid
flowchart TD
    subgraph InputStage["Audio Input Stage"]
        AudioFile["Audio File"]
        ReadAudio["read_audio(path, sampling_rate=16000)"]
        AudioTensor["torch.Tensor (1D audio)"]
    end
    
    subgraph ModelStage["Model Processing Stage"]
        Model["VAD Model (OnnxWrapper or JIT)"]
        GetTimestamps["get_speech_timestamps(audio, model, threshold=0.5)"]
        WindowProcessing["Window-by-window processing (512/256 samples)"]
        SpeechProbs["Speech probabilities per window"]
        TimestampLogic["Timestamp detection logic"]
    end
    
    subgraph OutputStage["Output Processing Stage"]
        Timestamps["List[{'start': int, 'end': int}]"]
        CollectChunks["collect_chunks(timestamps, wav)"]
        DropChunks["drop_chunks(timestamps, wav)"]
        SaveAudio["save_audio(path, tensor, sampling_rate)"]
        ProcessedAudio["Processed Audio Files"]
    end
    
    AudioFile --> ReadAudio
    ReadAudio --> AudioTensor
    AudioTensor --> GetTimestamps
    GetTimestamps --> Model
    Model --> WindowProcessing
    WindowProcessing --> SpeechProbs
    SpeechProbs --> TimestampLogic
    TimestampLogic --> Timestamps
    
    Timestamps --> CollectChunks
    Timestamps --> DropChunks
    CollectChunks --> SaveAudio
    DropChunks --> SaveAudio
    SaveAudio --> ProcessedAudio
```

### Streaming Processing Data Flow

```mermaid
flowchart TD
    subgraph StreamInput["Streaming Input"]
        AudioStream["Audio Stream (microphone/real-time)"]
        AudioChunk["Audio Chunks (512/256 samples)"]
    end
    
    subgraph StreamProcessing["Streaming Processing"]
        VADIterator["VADIterator(model, threshold=0.5)"]
        ModelCall["model(chunk, sampling_rate)"]
        StateManagement["Internal state management (_state, _context)"]
        ThresholdCheck["Threshold comparison logic"]
    end
    
    subgraph StreamOutput["Stream Output"]
        SpeechEvents["Speech events: {'start': timestamp} or {'end': timestamp}"]
        RealtimeDecisions["Real-time speech/silence decisions"]
    end
    
    AudioStream --> AudioChunk
    AudioChunk --> VADIterator
    VADIterator --> ModelCall
    ModelCall --> StateManagement
    StateManagement --> ThresholdCheck
    ThresholdCheck --> SpeechEvents
    SpeechEvents --> RealtimeDecisions
```

Sources: [src/silero_vad/utils_vad.py:137-164](), [src/silero_vad/utils_vad.py:191-395](), [src/silero_vad/utils_vad.py:398-489](), [src/silero_vad/utils_vad.py:492-535]()

## Cross-Language Support Architecture

A key architectural strength of Silero VAD is its cross-language support, primarily enabled through the ONNX model format:

```mermaid
graph TB
    subgraph "Model Formats"
        JIT["JIT Model<br>(silero_vad.jit)"]
        ONNX["ONNX Model<br>(silero_vad.onnx)"]
    end
    
    subgraph "Language Support"
        Python["Python<br>(via JIT & ONNX)"]
        CPP["C++<br>(via ONNX & LibTorch)"]
        Java["Java<br>(via ONNX)"]
        CSharp["C#<br>(via ONNX)"]
        Go["Go<br>(via ONNX)"]
        Rust["Rust<br>(via ONNX)"]
        Haskell["Haskell<br>(via ONNX)"]
        Web["Browser JS<br>(via ONNX Runtime Web)"]
    end
    
    JIT --> Python
    JIT -.->|"via LibTorch"| CPP
    
    ONNX --> Python
    ONNX --> CPP
    ONNX --> Java
    ONNX --> CSharp
    ONNX --> Go
    ONNX --> Rust
    ONNX --> Haskell
    ONNX --> Web
```

Sources: [README.md:117-178]()

## Processing Modes: Streaming vs. Batch

Silero VAD supports two distinct processing modes with different APIs and use cases:

### Processing Mode Comparison

```mermaid
graph TB
    subgraph BatchMode["Batch Processing Mode"]
        BatchInput["Complete audio file/tensor"]
        GST["get_speech_timestamps(audio, model, ...)"]
        BatchOutput["Complete list of speech segments"]
        BatchFeatures["• Processes entire audio at once<br/>• Returns all timestamps<br/>• model.reset_states() called internally<br/>• Supports visualization"]
    end
    
    subgraph StreamingMode["Streaming Processing Mode"]
        StreamInput["Audio chunks (512/256 samples)"]
        VADIter["VADIterator(model, threshold, ...)"]
        IterCall["iterator(audio_chunk)"]
        StreamOutput["Individual speech events or None"]
        StreamFeatures["• Maintains internal state<br/>• Processes chunk-by-chunk<br/>• Returns {'start': ts} or {'end': ts}<br/>• Requires manual state management"]
    end
    
    BatchInput --> GST
    GST --> BatchOutput
    BatchOutput --> BatchFeatures
    
    StreamInput --> VADIter
    VADIter --> IterCall
    IterCall --> StreamOutput
    StreamOutput --> StreamFeatures
    
    subgraph StateManagement["State Management Details"]
        BatchState["Batch: Stateless (resets each call)"]
        StreamState["Streaming: Stateful (_state, _context, _current_sample)"]
    end
    
    GST --> BatchState
    VADIter --> StreamState
```

### VADIterator State Management

The `VADIterator` class maintains several internal state variables for streaming operation:

| State Variable | Purpose | Location |
|----------------|---------|----------|
| `self.triggered` | Whether currently in speech segment | [utils_vad.py:442]() |
| `self.temp_end` | Temporary end timestamp for silence detection | [utils_vad.py:443]() |
| `self.current_sample` | Running sample count | [utils_vad.py:444]() |
| `model._state` | Neural network hidden state | [utils_vad.py:50-54]() |
| `model._context` | Audio context buffer | [utils_vad.py:52]() |

Sources: [src/silero_vad/utils_vad.py:191-395](), [src/silero_vad/utils_vad.py:398-489](), [src/silero_vad/utils_vad.py:439-444]()

## Integration Patterns

Silero VAD supports multiple integration approaches based on deployment requirements:

### Integration Architecture Patterns

```mermaid
graph TD
    subgraph AccessMethods["Access Methods"]
        Hub["torch.hub.load('snakers4/silero-vad', 'silero_vad')"]
        DirectImport["from silero_vad.utils_vad import *"]
        GitClone["Git clone + local import"]
    end
    
    subgraph ModelFormats["Model Format Selection"]
        JITPath["JIT Models (PyTorch only)"]
        ONNXPath["ONNX Models (Cross-platform)"]
    end
    
    subgraph DeploymentPatterns["Deployment Patterns"]
        PythonApp["Python Applications"]
        CppApp["C++ Applications (ONNX Runtime / LibTorch)"]
        WebApp["Web Applications (ONNX Runtime Web)"]
        MobileApp["Mobile Applications (ONNX Runtime Mobile)"]
        EdgeDevice["Edge Devices (ONNX Runtime)"]
    end
    
    subgraph ProcessingPatterns["Processing Patterns"]
        FileProcessing["File Processing: read_audio() → get_speech_timestamps()"]
        StreamProcessing["Stream Processing: VADIterator() → chunk processing"]
        MicrophoneProcessing["Microphone: pyaudio → VADIterator()"]
        RealtimeProcessing["Real-time: WebRTC → ONNX model"]
    end
    
    Hub --> JITPath
    Hub --> ONNXPath
    DirectImport --> JITPath
    DirectImport --> ONNXPath
    GitClone --> ONNXPath
    
    JITPath --> PythonApp
    ONNXPath --> CppApp
    ONNXPath --> WebApp
    ONNXPath --> MobileApp
    ONNXPath --> EdgeDevice
    
    PythonApp --> FileProcessing
    PythonApp --> StreamProcessing
    PythonApp --> MicrophoneProcessing
    CppApp --> RealtimeProcessing
    WebApp --> RealtimeProcessing
```

### ONNX Runtime Configuration

The `OnnxWrapper` class provides configurable ONNX Runtime integration:

```mermaid
graph TD
    subgraph ONNXConfig["OnnxWrapper Configuration"]
        SessionOpts["onnxruntime.SessionOptions()"]
        ThreadConfig["inter_op_num_threads=1, intra_op_num_threads=1"]
        ProviderSelection["CPU vs GPU execution providers"]
        ForceCPU["force_onnx_cpu parameter"]
    end
    
    subgraph RuntimeOptimization["Runtime Optimization"]
        SampleRateCheck["Automatic sample rate validation"]
        BatchProcessing["Batch size adaptation"]
        StateManagement["Neural network state persistence"]
        ContextBuffering["Audio context buffering"]
    end
    
    SessionOpts --> ThreadConfig
    ThreadConfig --> ProviderSelection
    ProviderSelection --> ForceCP
    ProviderSelection --> SampleRateCheck
    SampleRateCheck --> BatchProcessing
    BatchProcessing --> StateManagement
    StateManagement --> ContextBuffering
```

Sources: [hubconf.py:26-56](), [src/silero_vad/utils_vad.py:9-24](), [src/silero_vad/utils_vad.py:16-23]()

## Design Decisions and Trade-offs

The architecture reflects several key design decisions that shape the system's capabilities:

| Design Decision | Implementation | Benefits | Trade-offs |
|-----------------|----------------|----------|------------|
| Dual model formats | `silero_vad.jit` & `silero_vad.onnx` | Cross-language support, flexibility | Maintenance complexity |
| Pre-trained model approach | No training required | Immediate usability | Less domain-specific customization |
| Lightweight model design | ~2MB model size | Edge deployment capability | Potentially less accuracy in specific contexts |
| Multi-sampling rate support | 8kHz and 16kHz compatibility | Works with various audio sources | Slightly more complex usage |
| Utility-based API | Functional interfaces | Simple, intuitive usage patterns | Less object-oriented structure |
| Multiple access methods | pip, PyTorch Hub, direct | User flexibility | Interface maintenance overhead |

Sources: [README.md:97-123]()

This architecture enables Silero VAD to serve a wide range of use cases while maintaining simplicity, performance, and flexibility across different programming environments and deployment scenarios.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hubconf.py](hubconf.py)
- [src/silero_vad/utils_vad.py](src/silero_vad/utils_vad.py)

</details>



This document describes the core components that form the foundation of the silero-vad system. These components handle model loading, audio processing, voice activity detection, and utility operations. For information about model loading infrastructure specifically, see [Model Loading System](#2.2). For basic usage patterns with these components, see [Core Functions](#4.1).

## Component Overview

The silero-vad system is built around several key components that work together to provide voice activity detection capabilities:

| Component | Purpose | Key Classes/Functions |
|-----------|---------|----------------------|
| Model Wrappers | Provide unified interface for different model formats | `OnnxWrapper`, `init_jit_model` |
| Processing Engines | Core VAD logic for batch and streaming modes | `get_speech_timestamps`, `VADIterator` |
| Audio Utilities | Handle audio I/O and manipulation | `read_audio`, `save_audio`, `collect_chunks`, `drop_chunks` |
| Integration Layer | Provide entry points and model loading | `silero_vad`, hub integration |

**High-Level Component Architecture**

```mermaid
graph TB
    subgraph "Entry Points"
        entry["silero_vad()"]
        hub["torch.hub.load()"]
    end
    
    subgraph "Model Wrappers"
        onnx["OnnxWrapper"]
        jit["init_jit_model"]
    end
    
    subgraph "Processing Engines"
        batch["get_speech_timestamps"]
        stream["VADIterator"]
    end
    
    subgraph "Audio Utilities"
        readaudio["read_audio"]
        saveaudio["save_audio"]
        collect["collect_chunks"]
        drop["drop_chunks"]
    end
    
    entry --> onnx
    entry --> jit
    hub --> onnx
    hub --> jit
    
    onnx --> batch
    onnx --> stream
    jit --> batch
    jit --> stream
    
    readaudio --> batch
    readaudio --> stream
    batch --> collect
    batch --> drop
    collect --> saveaudio
    drop --> saveaudio
```

Sources: [hubconf.py:26-56](), [src/silero_vad/utils_vad.py:1-594]()

## Model Wrapper Components

### OnnxWrapper Class

The `OnnxWrapper` class provides a unified interface for ONNX model inference with state management and input validation.

**OnnxWrapper State Management**

```mermaid
stateDiagram-v2
    [*] --> Initialized: "__init__(path, force_onnx_cpu)"
    Initialized --> ValidatedInput: "_validate_input(x, sr)"
    ValidatedInput --> Processing: "__call__(x, sr)"
    Processing --> StateUpdated: "Update _state, _context"
    StateUpdated --> Processing: "Next chunk"
    StateUpdated --> Reset: "reset_states()"
    Reset --> Initialized
    Processing --> BatchMode: "audio_forward(x, sr)"
    BatchMode --> [*]
```

Key features:
- **State Management**: Maintains internal RNN states via `_state` and `_context` tensors [src/silero_vad/utils_vad.py:50-54]()
- **Input Validation**: Handles dimension checking, sample rate conversion, and chunk size validation [src/silero_vad/utils_vad.py:32-48]()
- **Batch Processing**: Provides `audio_forward()` method for processing entire audio files [src/silero_vad/utils_vad.py:93-109]()
- **Hardware Optimization**: Supports CPU-only execution via `force_onnx_cpu` parameter [src/silero_vad/utils_vad.py:20-23]()

Sources: [src/silero_vad/utils_vad.py:9-110]()

### JIT Model Loading

The `init_jit_model` function handles PyTorch JIT model loading with device placement.

```python
# Function signature from utils_vad.py
def init_jit_model(model_path: str, device=torch.device('cpu'))
```

- Loads TorchScript models via `torch.jit.load()` [src/silero_vad/utils_vad.py:175]()
- Sets model to evaluation mode for inference [src/silero_vad/utils_vad.py:176]()
- Supports custom device placement [src/silero_vad/utils_vad.py:174]()

Sources: [src/silero_vad/utils_vad.py:173-177]()

## Processing Engine Components

### get_speech_timestamps Function

The `get_speech_timestamps` function performs batch voice activity detection on complete audio files.

**Processing Pipeline Flow**

```mermaid
flowchart TD
    input["Audio Input"] --> validate["Input Validation"]
    validate --> resample["Sample Rate Handling"]
    resample --> windowing["Window-based Processing"]
    windowing --> inference["Model Inference"]
    inference --> thresholding["Probability Thresholding"]
    thresholding --> state["State Machine Logic"]
    state --> segments["Speech Segment Detection"]
    segments --> padding["Speech Padding"]
    padding --> output["Timestamp Output"]
    
    subgraph "State Variables"
        triggered["triggered"]
        temp_end["temp_end"]
        current_speech["current_speech"]
    end
    
    state --> triggered
    state --> temp_end
    state --> current_speech
```

Key parameters and functionality:
- **Thresholding**: Uses `threshold` (default 0.5) and `neg_threshold` for speech detection [src/silero_vad/utils_vad.py:214-218]()
- **Duration Constraints**: Enforces `min_speech_duration_ms`, `max_speech_duration_s`, `min_silence_duration_ms` [src/silero_vad/utils_vad.py:223-232]()
- **Output Formats**: Supports sample-based or time-based timestamps via `return_seconds` [src/silero_vad/utils_vad.py:237-238]()
- **Progress Tracking**: Optional callback for processing progress [src/silero_vad/utils_vad.py:246-247]()

Sources: [src/silero_vad/utils_vad.py:190-395]()

### VADIterator Class

The `VADIterator` class provides streaming voice activity detection for real-time applications.

**VADIterator State Machine**

```mermaid
stateDiagram-v2
    [*] --> Idle: "reset_states()"
    Idle --> Processing: "__call__(x)"
    Processing --> SpeechDetected: "prob >= threshold"
    Processing --> Idle: "prob < threshold"
    SpeechDetected --> SpeechContinues: "prob >= threshold"
    SpeechDetected --> SilenceStart: "prob < threshold - 0.15"
    SpeechContinues --> SpeechDetected
    SpeechContinues --> SilenceStart: "prob < threshold - 0.15"
    SilenceStart --> SpeechDetected: "prob >= threshold"
    SilenceStart --> SpeechEnd: "silence > min_silence_samples"
    SpeechEnd --> Idle
```

Key features:
- **Streaming Interface**: Processes audio chunks incrementally [src/silero_vad/utils_vad.py:447-489]()
- **State Persistence**: Maintains speech detection state across chunks [src/silero_vad/utils_vad.py:439-444]()
- **Configurable Parameters**: Supports threshold tuning and timing constraints [src/silero_vad/utils_vad.py:399-426]()
- **Return Values**: Returns `{'start': timestamp}`, `{'end': timestamp}`, or `None` [src/silero_vad/utils_vad.py:476-487]()

Sources: [src/silero_vad/utils_vad.py:398-489]()

## Audio Utility Components

### Audio I/O Functions

**read_audio Function**
- Handles multiple audio backends (sox, torchaudio, ffmpeg) [src/silero_vad/utils_vad.py:139-142]()
- Performs automatic resampling and channel reduction [src/silero_vad/utils_vad.py:144-161]()
- Returns single-channel tensors at specified sampling rate [src/silero_vad/utils_vad.py:163-164]()

**save_audio Function**
- Saves tensors as 16-bit audio files [src/silero_vad/utils_vad.py:170]()
- Handles tensor dimension expansion automatically [src/silero_vad/utils_vad.py:170]()

Sources: [src/silero_vad/utils_vad.py:137-170]()

### Audio Manipulation Functions

**Audio Chunk Processing**

```mermaid
graph LR
    audio["Input Audio"] --> timestamps["Speech Timestamps"]
    timestamps --> collect["collect_chunks()"]
    timestamps --> drop["drop_chunks()"]
    collect --> extracted["Extracted Speech"]
    drop --> cleaned["Cleaned Audio"]
    
    subgraph "Support Functions"
        helper["_seconds_to_samples_tss()"]
    end
    
    collect --> helper
    drop --> helper
```

**collect_chunks Function**
- Extracts and concatenates speech segments from audio [src/silero_vad/utils_vad.py:492-535]()
- Supports both sample-based and time-based coordinates [src/silero_vad/utils_vad.py:509-510]()
- Returns concatenated speech-only audio tensor [src/silero_vad/utils_vad.py:535]()

**drop_chunks Function**
- Removes specified segments from audio, keeping everything else [src/silero_vad/utils_vad.py:538-584]()
- Useful for noise removal and silence cleaning [src/silero_vad/utils_vad.py:542-547]()
- Returns audio with dropped segments removed [src/silero_vad/utils_vad.py:584]()

Sources: [src/silero_vad/utils_vad.py:492-594]()

## Integration Layer Components

### Hub Integration

The `silero_vad` function in `hubconf.py` serves as the main entry point for the system.

**Model Selection Logic**

```mermaid
flowchart TD
    entry["silero_vad(onnx, force_onnx_cpu, opset_version)"] --> onnx_check{"onnx == True?"}
    onnx_check -->|Yes| opset_validate["Validate opset_version"]
    onnx_check -->|No| torch_validate["Validate torch version"]
    
    opset_validate --> onnx_load["Load ONNX model"]
    torch_validate --> jit_load["Load JIT model"]
    
    onnx_load --> onnx_wrapper["OnnxWrapper instance"]
    jit_load --> jit_model["JIT model instance"]
    
    onnx_wrapper --> utils["Return (model, utils)"]
    jit_model --> utils
    
    subgraph "Utils Tuple"
        get_timestamps["get_speech_timestamps"]
        save_func["save_audio"]
        read_func["read_audio"]
        vad_iter["VADIterator"]
        collect_func["collect_chunks"]
    end
    
    utils --> get_timestamps
    utils --> save_func
    utils --> read_func
    utils --> vad_iter
    utils --> collect_func
```

Key functionality:
- **Model Format Selection**: Chooses between ONNX and JIT based on `onnx` parameter [src/hubconf.py:42-49]()
- **Version Validation**: Ensures compatible PyTorch versions for JIT models [src/hubconf.py:36-39]()
- **Utility Bundle**: Returns model with all utility functions as a tuple [src/hubconf.py:50-56]()
- **ONNX Configuration**: Supports different opset versions and CPU-only execution [src/hubconf.py:31-47]()

Sources: [hubconf.py:26-56]()

### Validator Class

The `Validator` class provides model validation capabilities for different model formats.

- **Unified Interface**: Handles both ONNX and JIT model validation [src/silero_vad/utils_vad.py:114-124]()
- **Dynamic Loading**: Downloads models from URLs for validation [src/silero_vad/utils_vad.py:115]()
- **Format Detection**: Automatically detects model format from file extension [src/silero_vad/utils_vad.py:114]()

Sources: [src/silero_vad/utils_vad.py:112-134]()

---

# Page: Model Loading System

# Model Loading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/silero_vad/__init__.py](src/silero_vad/__init__.py)
- [src/silero_vad/data/__init__.py](src/silero_vad/data/__init__.py)
- [src/silero_vad/data/silero_vad.jit](src/silero_vad/data/silero_vad.jit)
- [src/silero_vad/data/silero_vad.onnx](src/silero_vad/data/silero_vad.onnx)
- [src/silero_vad/data/silero_vad_16k_op15.onnx](src/silero_vad/data/silero_vad_16k_op15.onnx)
- [src/silero_vad/model.py](src/silero_vad/model.py)

</details>



## Purpose and Scope

The Model Loading System provides the core infrastructure for loading and initializing silero-vad neural network models in both ONNX and PyTorch JIT formats. This system handles model format detection, resource management, and wrapper instantiation to provide a unified interface for voice activity detection models.

For information about using the loaded models for voice activity detection, see [Core Functions](#4.1). For deployment-specific model usage patterns, see [Using with ONNX](#4.3) and [Using with PyTorch JIT](#4.2).

## Architecture Overview

The Model Loading System operates as the central hub for model initialization, supporting multiple model formats and providing abstracted access to embedded model files.

```mermaid
graph TB
    subgraph "Public API"
        A[load_silero_vad]
    end
    
    subgraph "Model Format Selection"
        B["onnx parameter"]
        C["opset_version parameter"]
    end
    
    subgraph "Resource Management"
        D["importlib_resources"]
        E["silero_vad.data package"]
    end
    
    subgraph "Model Files"
        F["silero_vad.onnx"]
        G["silero_vad_16k_op15.onnx"]
        H["silero_vad.jit"]
    end
    
    subgraph "Model Wrappers"
        I["OnnxWrapper"]
        J["init_jit_model"]
    end
    
    A --> B
    A --> C
    A --> D
    D --> E
    E --> F
    E --> G
    E --> H
    
    B --> I
    B --> J
    I --> F
    I --> G
    J --> H
```

**Sources:** [src/silero_vad/model.py:1-37]()

## Model Format Support

The system supports two primary model formats with specific configuration options:

| Format | File Extension | Wrapper Class | Configuration |
|--------|---------------|---------------|---------------|
| ONNX | `.onnx` | `OnnxWrapper` | Opset versions 15, 16 |
| PyTorch JIT | `.jit` | Direct PyTorch | TorchScript format |

### ONNX Model Configuration

The ONNX format supports multiple opset versions with corresponding model files:

- **Opset 16**: `silero_vad.onnx` (default)
- **Opset 15**: `silero_vad_16k_op15.onnx`

**Sources:** [src/silero_vad/model.py:6-17]()

## Model Loading Process

The loading process follows a structured sequence that handles format selection, resource resolution, and wrapper instantiation:

```mermaid
sequenceDiagram
    participant Client
    participant load_silero_vad
    participant importlib_resources
    participant silero_vad_data
    participant OnnxWrapper
    participant init_jit_model
    
    Client->>load_silero_vad: "call with onnx=True/False"
    
    alt ONNX Format
        load_silero_vad->>load_silero_vad: "validate opset_version"
        load_silero_vad->>load_silero_vad: "determine model_name"
        load_silero_vad->>importlib_resources: "resolve model file path"
        importlib_resources->>silero_vad_data: "access model file"
        silero_vad_data-->>importlib_resources: "file path"
        importlib_resources-->>load_silero_vad: "model_file_path"
        load_silero_vad->>OnnxWrapper: "initialize with force_onnx_cpu=True"
        OnnxWrapper-->>load_silero_vad: "onnx model instance"
    else JIT Format
        load_silero_vad->>importlib_resources: "resolve silero_vad.jit"
        importlib_resources->>silero_vad_data: "access JIT file"
        silero_vad_data-->>importlib_resources: "file path"
        importlib_resources-->>load_silero_vad: "model_file_path"
        load_silero_vad->>init_jit_model: "initialize JIT model"
        init_jit_model-->>load_silero_vad: "jit model instance"
    end
    
    load_silero_vad-->>Client: "model instance"
```

**Sources:** [src/silero_vad/model.py:18-36]()

## Configuration Parameters

### `onnx` Parameter
- **Type**: `bool`
- **Default**: `False`
- **Purpose**: Selects between ONNX and PyTorch JIT model formats

### `opset_version` Parameter
- **Type**: `int`
- **Default**: `16`
- **Valid Values**: `[15, 16]`
- **Purpose**: Specifies ONNX opset version for model compatibility

**Sources:** [src/silero_vad/model.py:6-9]()

## Resource Management

The system uses a multi-stage fallback mechanism for accessing embedded model files:

```mermaid
flowchart TD
    A["load_silero_vad function"] --> B["Try importlib_resources import"]
    B --> C{"Import successful?"}
    C -->|Yes| D["Use importlib_resources.files()"]
    C -->|No| E["Try stdlib importlib.resources"]
    E --> F["Use impresources.path() context"]
    F --> G{"Context successful?"}
    G -->|Yes| H["Extract file path"]
    G -->|No| I["Fallback to files() method"]
    D --> J["Resolve model file path"]
    H --> J
    I --> J
    J --> K["Initialize model wrapper"]
```

The package structure for model files:
- **Package**: `silero_vad.data`
- **ONNX Files**: `silero_vad.onnx`, `silero_vad_16k_op15.onnx`
- **JIT File**: `silero_vad.jit`

**Sources:** [src/silero_vad/model.py:18-29](), [src/silero_vad/data/__init__.py:1]()

## Integration Points

The Model Loading System integrates with several other components:

### Import Structure
The `load_silero_vad` function is exposed at the package level through the main `__init__.py`:

```python
from silero_vad.model import load_silero_vad
```

### Utility Dependencies
The system depends on utility modules for model wrapper implementations:
- `OnnxWrapper` from `utils_vad`
- `init_jit_model` from `utils_vad`

### Threading Configuration
The module sets PyTorch to single-threaded operation:
```python
torch.set_num_threads(1)
```

**Sources:** [src/silero_vad/model.py:1-3](), [src/silero_vad/__init__.py:7]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document covers the installation requirements, setup procedures, and initial configuration for the silero-vad Voice Activity Detection system. It focuses on getting the core Python package operational across different platforms and deployment scenarios.

For advanced usage patterns and streaming applications, see [Advanced Usage](#5). For language-specific integrations beyond Python, see [Language Integrations](#6).

## System Requirements

The silero-vad system has specific hardware and software requirements that must be met before installation.

### Hardware Requirements

| Component | Minimum Requirement | Recommended |
|-----------|-------------------|-------------|
| Architecture | x86-64 systems | x86-64 with modern instruction sets |
| CPU Instructions | AVX support | AVX2, AVX-512, or AMX instruction sets |
| RAM | 1GB+ available | 2GB+ for batch processing |
| Storage | 50MB for models | 100MB+ for examples and datasets |

### Software Requirements

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.8+ | Core runtime environment |
| Operating System | Linux, macOS, Windows | Cross-platform support |

**ONNX-Only Deployments**: When using solely `onnxruntime`, the system can run on any architecture where ONNX Runtime is [supported](https://onnxruntime.ai/getting-started), but requires custom I/O implementation.

Sources: [README.md:37-59](), [pyproject.toml:12-23]()

## Dependencies

The silero-vad system requires several core dependencies and at least one audio backend for proper operation.

### Core Dependencies

```mermaid
graph TB
    subgraph "Core Dependencies"
        A["torch>=1.12.0"]
        B["torchaudio>=0.12.0"]
        C["onnxruntime>=1.16.1"]
    end
    
    subgraph "silero-vad Functions"
        D["load_silero_vad"]
        E["get_speech_timestamps"]
        F["VADIterator"]
        G["read_audio / save_audio"]
    end
    
    subgraph "Audio Backends"
        H["FFmpeg backend"]
        I["sox_io backend"]
        J["soundfile backend"]
    end
    
    A --> D
    A --> E
    A --> F
    C --> D
    B --> G
    H --> G
    I --> G
    J --> G
```

**Dependency Installation Flow**

### Audio Backend Selection

silero-vad uses `torchaudio` for audio I/O operations (`torchaudio.info`, `torchaudio.load`, `torchaudio.save`), requiring one audio backend:

| Backend | Installation Command | Use Case |
|---------|---------------------|----------|
| **FFmpeg** | `conda install -c conda-forge 'ffmpeg<7'` | General purpose, most formats |
| **sox_io** | `apt-get install sox` | Linux systems, tested on libsox 14.4.2 |
| **soundfile** | `pip install soundfile` | Simple installation, basic formats |

Sources: [README.md:43-53](), [pyproject.toml:27-31]()

## Installation Methods

silero-vad supports multiple installation approaches to accommodate different deployment scenarios and development workflows.

### Method 1: PyPI Installation (Recommended)

The simplest installation method using the published Python package:

```bash
pip install silero-vad
```

**Verification**:
```python
from silero_vad import load_silero_vad, read_audio, get_speech_timestamps
model = load_silero_vad()
# Model should load without errors
```

### Method 2: PyTorch Hub Installation

Installation through PyTorch Hub for direct model access:

```python
import torch
torch.set_num_threads(1)

model, utils = torch.hub.load(repo_or_dir='snakers4/silero-vad', model='silero_vad')
(get_speech_timestamps, _, read_audio, _, _) = utils
```

**Installation Flow Diagram**

```mermaid
flowchart TD
    subgraph "Installation Methods"
        A["pip install silero-vad"]
        B["torch.hub.load"]
    end
    
    subgraph "Package Resolution"
        C["PyPI package download"]
        D["GitHub repository clone"]
        E["hubconf.py execution"]
    end
    
    subgraph "Core Components Available"
        F["load_silero_vad function"]
        G["get_speech_timestamps function"]
        H["VADIterator class"]
        I["read_audio / save_audio functions"]
        J["OnnxWrapper class"]
    end
    
    A --> C
    B --> D
    D --> E
    C --> F
    C --> G
    C --> H
    C --> I
    E --> F
    E --> G
    E --> H
    E --> I
    F --> J
```

### Method 3: Development Installation

For development or custom modifications, install from source:

```bash
git clone https://github.com/snakers4/silero-vad.git
cd silero-vad
pip install -e .
```

Sources: [README.md:62-90](), [pyproject.toml:1-36]()

## Installation Verification

After installation, verify that all components are working correctly using this systematic approach.

### Basic Functionality Test

```python
# Test 1: Model loading
from silero_vad import load_silero_vad
model = load_silero_vad()
print(f"Model type: {type(model)}")

# Test 2: Audio I/O capabilities  
from silero_vad import read_audio
# This will fail gracefully if no audio backend is available

# Test 3: Core VAD functions
from silero_vad import get_speech_timestamps
print("All core functions imported successfully")
```

### Model Format Verification

```mermaid
graph LR
    subgraph "Verification Steps"
        A["load_silero_vad call"]
        B["Model format detection"]
        C["OnnxWrapper or JIT model"]
        D["Model ready for inference"]
    end
    
    subgraph "Possible Outcomes"
        E["ONNX model loaded"]
        F["JIT model loaded"]
        G["Error: missing dependencies"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    C --> G
```

**Verification with Test Audio**

If you have an audio file available:

```python
from silero_vad import load_silero_vad, read_audio, get_speech_timestamps

model = load_silero_vad()
wav = read_audio('path_to_test_file.wav')  # Replace with actual file
speech_timestamps = get_speech_timestamps(wav, model)
print(f"Detected {len(speech_timestamps)} speech segments")
```

Sources: [README.md:65-89]()

## Environment Configuration

### Thread Configuration

For optimal performance, configure PyTorch threading:

```python
import torch
torch.set_num_threads(1)  # Recommended for single-threaded applications
```

### Memory Management

For batch processing or large files, monitor memory usage:

```python
import torch
torch.cuda.empty_cache()  # If using GPU
# Monitor RAM usage for large audio files
```

### Platform-Specific Considerations

| Platform | Configuration Notes |
|----------|-------------------|
| **Linux** | Usually works out of the box with any audio backend |
| **macOS** | May require Xcode command line tools for some backends |
| **Windows** | FFmpeg backend often requires additional PATH configuration |

Sources: [README.md:78-79]()

## Troubleshooting Common Issues

### Audio Backend Issues

**Problem**: `torchaudio` cannot load audio files  
**Solution**: Install an audio backend:
- Try `pip install soundfile` first (simplest)
- For more formats: `conda install -c conda-forge 'ffmpeg<7'`

**Problem**: ONNX Runtime errors  
**Solution**: Verify ONNX Runtime version compatibility:
```bash
pip install "onnxruntime>=1.16.1"
```

### Model Loading Issues

**Problem**: Model fails to download  
**Solution**: Check internet connection and PyTorch Hub cache:
```python
import torch
print(torch.hub.get_dir())  # Check cache directory
```

**Problem**: Memory errors during model loading  
**Solution**: Ensure sufficient RAM (1GB+ minimum)

Sources: [README.md:37-59]()

## Next Steps

After successful installation:

1. **Basic Usage**: Start with [Basic Usage](#4) for fundamental VAD operations
2. **Advanced Features**: Explore [VADIterator for Streaming](#5.1) for real-time applications  
3. **Integration**: Check [Language Integrations](#6) for non-Python deployments
4. **Performance**: Review system performance with your specific use case

The installation provides access to both ONNX and JIT model formats, enabling flexible deployment across different environments and performance requirements.

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [silero-vad.ipynb](silero-vad.ipynb)

</details>



This document covers the fundamental usage patterns for getting started with Silero VAD voice activity detection. It introduces the core functions, basic workflows, and essential concepts needed to begin detecting speech in audio files.

For advanced streaming applications, see [VADIterator for Streaming](#5.1). For real-time microphone processing, see [Real-time Audio Processing](#5.2). For multi-language deployment options, see [Language Integrations](#6).

## Installation Methods

Silero VAD can be installed and used through two primary approaches: pip package installation and PyTorch Hub integration.

### Package Installation Approach

```bash
pip install silero-vad
```

This method provides direct access to the `silero_vad` module with all core functions:

```python
from silero_vad import load_silero_vad, read_audio, get_speech_timestamps
```

### PyTorch Hub Approach

```python
import torch
model, utils = torch.hub.load(repo_or_dir='snakers4/silero-vad', model='silero_vad')
(get_speech_timestamps, _, read_audio, _, _) = utils
```

Both approaches provide the same core functionality but differ in how dependencies and utilities are accessed.

**Sources:** [README.md:62-90](), [silero-vad.ipynb:46-70]()

## Basic VAD Workflow

The standard voice activity detection workflow follows a consistent pattern regardless of installation method:

**Basic VAD Workflow Diagram**
```mermaid
flowchart TD
    A["load_silero_vad()"] --> B["Model Instance"]
    C["read_audio()"] --> D["Audio Tensor"]
    B --> E["get_speech_timestamps()"]
    D --> E
    E --> F["Speech Timestamps"]
    F --> G["collect_chunks()"]
    F --> H["save_audio()"]
    G --> I["Extracted Speech"]
    H --> J["Audio Files"]
```

**Sources:** [README.md:65-89](), [silero-vad.ipynb:89-107]()

## Core Functions Overview

The basic usage revolves around four primary functions that handle the complete VAD pipeline:

**Core Function Relationships**
```mermaid
graph TB
    subgraph "Model Management"
        A["load_silero_vad"]
        B["Model Instance"]
    end
    
    subgraph "Audio I/O"
        C["read_audio"]
        D["save_audio"]
        E["Audio Tensor"]
        F["Audio Files"]
    end
    
    subgraph "VAD Processing"
        G["get_speech_timestamps"]
        H["Speech Timestamps"]
        I["collect_chunks"]
    end
    
    A --> B
    C --> E
    B --> G
    E --> G
    G --> H
    H --> I
    I --> D
    D --> F
```

### Model Loading Functions

- `load_silero_vad()`: Loads the pre-trained VAD model, supports both ONNX and JIT formats
- Returns model instance compatible with all processing functions

### Audio Processing Functions

- `read_audio(path, sampling_rate)`: Loads audio files into tensor format
- `save_audio(path, tensor, sampling_rate)`: Saves audio tensors to files
- `get_speech_timestamps(wav, model, sampling_rate)`: Detects speech segments in audio
- `collect_chunks(timestamps, wav)`: Extracts speech segments based on timestamps

**Sources:** [README.md:66-74](), [silero-vad.ipynb:52-57]()

## Simple Detection Example

The most basic usage pattern involves loading a model, reading an audio file, and detecting speech timestamps:

```python
from silero_vad import load_silero_vad, read_audio, get_speech_timestamps

# Load model
model = load_silero_vad()

# Read audio file
wav = read_audio('path_to_audio_file')

# Get speech timestamps
speech_timestamps = get_speech_timestamps(
    wav,
    model,
    return_seconds=True,  # Return timestamps in seconds vs samples
)
```

The `speech_timestamps` result contains a list of dictionaries with `start` and `end` keys indicating speech segments.

**Sources:** [README.md:65-74](), [silero-vad.ipynb:89-93]()

## Input and Output Formats

### Audio Input Requirements

- **Sampling Rate**: 8000 Hz or 16000 Hz supported
- **Format**: Single-channel (mono) audio
- **Input Types**: WAV, MP3, FLAC, and other formats supported by torchaudio backend

### Timestamp Output Format

The `get_speech_timestamps` function returns a list of dictionaries:

```python
[
    {'start': 1.5, 'end': 3.2},
    {'start': 4.1, 'end': 6.8},
    # ... more segments
]
```

- `return_seconds=True`: Timestamps in seconds (float)
- `return_seconds=False`: Timestamps in samples (int)

**Sources:** [README.md:45-54](), [silero-vad.ipynb:91-92]()

## Model Format Options

Silero VAD supports two model formats with different performance characteristics:

**Model Format Selection**
```mermaid
flowchart LR
    A["load_silero_vad()"] --> B{"onnx parameter"}
    B -->|"onnx=False"| C["JIT Model"]
    B -->|"onnx=True"| D["ONNX Model"]
    C --> E["PyTorch Backend"]
    D --> F["ONNX Runtime"]
```

### JIT Model (Default)
- Uses PyTorch's TorchScript format
- Approximately 2MB model size
- Optimized for PyTorch ecosystem

### ONNX Model
- Cross-platform compatibility
- Can run 4-5x faster under certain conditions
- Enables deployment across different runtimes

```python
# Load ONNX model
model = load_silero_vad(onnx=True)

# Load JIT model (default)
model = load_silero_vad(onnx=False)
```

**Sources:** [README.md:107-119](), [silero-vad.ipynb:47-48]()

## Audio Backend Configuration

The `read_audio` function requires a properly configured audio backend through torchaudio:

| Backend | Installation | Use Case |
|---------|-------------|----------|
| FFmpeg | `conda install -c conda-forge 'ffmpeg<7'` | General purpose, wide format support |
| sox_io | `apt-get install sox` | Linux systems, lightweight |
| soundfile | `pip install soundfile` | Simple file format support |

The backend choice affects which audio formats can be processed by `read_audio`.

**Sources:** [README.md:49-54]()

## Complete Processing Example

A typical complete workflow combines all core functions:

```python
from silero_vad import load_silero_vad, read_audio, get_speech_timestamps, save_audio, collect_chunks

# Initialize model
model = load_silero_vad()

# Process audio file
wav = read_audio('input.wav', sampling_rate=16000)
speech_timestamps = get_speech_timestamps(wav, model, sampling_rate=16000)

# Extract only speech segments
speech_audio = collect_chunks(speech_timestamps, wav)
save_audio('output_speech_only.wav', speech_audio, sampling_rate=16000)
```

This pattern represents the most common usage scenario for batch processing of audio files.

**Sources:** [silero-vad.ipynb:89-107](), [README.md:65-74]()

---

# Page: Core Functions

# Core Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hubconf.py](hubconf.py)
- [silero-vad.ipynb](silero-vad.ipynb)

</details>



This page documents the essential utility functions provided by the Silero Voice Activity Detection (VAD) system. These functions serve as the primary interface for loading, processing, and manipulating audio data to detect speech segments.

For information on streaming processing with the VAD model, see [VADIterator for Streaming](#5.1). For details on how to load the model, see [Installation and Setup](#3).

## Function Overview

Silero-VAD provides a collection of utility functions that handle different aspects of voice activity detection:

| Function | Purpose |
|----------|---------|
| `read_audio` | Load audio from a file and convert to appropriate format |
| `save_audio` | Save processed audio to a file |
| `get_speech_timestamps` | Detect speech segments in audio and return timestamps |
| `collect_chunks` | Extract speech segments from audio based on timestamps |
| `drop_chunks` | Remove specified segments from audio |
| `VADIterator` | Class for streaming audio processing |

Sources: [hubconf.py:6-12](), [silero-vad.ipynb:52-69]()

## Function Relationships and Data Flow

The following diagram illustrates how the core functions interact with each other and the VAD model:

```mermaid
graph TD
    subgraph "Input Processing"
        AudioFile["Audio File"] --> |"read_audio(path, sampling_rate)"| AudioTensor["torch.Tensor<br>(1D audio data)"]
    end
    
    subgraph "Voice Activity Detection"
        AudioTensor --> |"get_speech_timestamps(wav, model, ...)"| SpeechTimestamps["List[Dict[str, int]]<br>[{'start': int, 'end': int}, ...]"]
        AudioTensor --> |"model(chunk, SAMPLING_RATE)"| SpeechProb["torch.Tensor<br>(speech probability)"]
        SpeechProb --> SpeechTimestamps
    end
    
    subgraph "Output Processing"
        AudioTensor --> |"collect_chunks(speech_timestamps, wav)"| SpeechAudio["torch.Tensor<br>(concatenated speech)"]
        SpeechTimestamps --> |"input"| SpeechAudio
        AudioTensor --> |"drop_chunks(speech_timestamps, wav)"| NonSpeechAudio["torch.Tensor<br>(non-speech audio)"]
        SpeechTimestamps --> |"input"| NonSpeechAudio
        SpeechAudio --> |"save_audio(path, tensor, sampling_rate)"| OutputFile["Audio File"]
    end
    
    subgraph "Streaming Processing"
        AudioChunks["Audio Chunks<br>(512 or 256 samples)"] --> |"VADIterator(model, sampling_rate)"| VADIteratorObj["VADIterator instance"]
        VADIteratorObj --> |"vad_iterator(chunk, return_seconds)"| StreamingDict["Dict or None<br>{'start': float, 'end': float}"]
    end
```

Sources: [hubconf.py:6-12](), [hubconf.py:50-54](), [silero-vad.ipynb:89-93](), [silero-vad.ipynb:149-162]()

## Usage Workflow

This diagram shows the typical workflow for batch processing with Silero-VAD:

```mermaid
sequenceDiagram
    participant User
    participant read_audio as "read_audio()"
    participant Model as "silero_vad model"
    participant get_speech_timestamps as "get_speech_timestamps()"
    participant collect_chunks as "collect_chunks()"
    participant save_audio as "save_audio()"
    
    User->>read_audio: "'en_example.wav', sampling_rate=SAMPLING_RATE"
    read_audio->>User: "wav (torch.Tensor)"
    User->>get_speech_timestamps: "wav, model, sampling_rate=SAMPLING_RATE"
    get_speech_timestamps->>Model: "model(chunk, SAMPLING_RATE)"
    Model->>get_speech_timestamps: "speech_prob.item()"
    get_speech_timestamps->>User: "speech_timestamps (List[Dict])"
    User->>collect_chunks: "speech_timestamps, wav"
    collect_chunks->>User: "speech_audio (torch.Tensor)"
    User->>save_audio: "'only_speech.wav', speech_audio, sampling_rate"
```

Sources: [silero-vad.ipynb:89-106]()

## read_audio Function

The `read_audio` function loads audio from a file and prepares it for processing by the VAD model.

### Parameters

- `path` (str): Path to the audio file
- `sampling_rate` (int, default=16000): Target sampling rate

### Return Value

Returns a 1D PyTorch tensor containing the audio data.

### Technical Details

The function:
1. First attempts to use torchaudio's sox_effects to load and process the audio
2. Falls back to regular torchaudio.load if that fails
3. Converts stereo to mono by averaging channels if necessary
4. Resamples to the target sampling rate if different from original
5. Returns a squeezed 1D tensor ready for VAD processing

### Example Usage

```python
SAMPLING_RATE = 16000
wav = read_audio('en_example.wav', sampling_rate=SAMPLING_RATE)
```

Sources: [silero-vad.ipynb:27](), [silero-vad.ipynb:89]()

## save_audio Function

The `save_audio` function saves processed audio data to a file.

### Parameters

- `path` (str): Output file path
- `tensor` (torch.Tensor): Audio data as a PyTorch tensor
- `sampling_rate` (int, default=16000): Sampling rate of the audio

### Example Usage

```python
save_audio('only_speech.wav',
           collect_chunks(speech_timestamps, wav), sampling_rate=SAMPLING_RATE)
```

Sources: [silero-vad.ipynb:104-105]()

## get_speech_timestamps Function

The `get_speech_timestamps` function is the core function for detecting speech segments in audio. It processes audio with the VAD model and returns timestamps where speech is detected.

### Parameters

- `audio` (torch.Tensor): One-dimensional float tensor containing audio data
- `model`: Preloaded Silero VAD model (JIT or ONNX)
- `threshold` (float, default=0.5): Speech threshold (probabilities above this are considered speech)
- `sampling_rate` (int, default=16000): Audio sampling rate
- `min_speech_duration_ms` (int, default=250): Minimum speech chunk duration in milliseconds
- `max_speech_duration_s` (float, default=infinity): Maximum speech chunk duration in seconds
- `min_silence_duration_ms` (int, default=100): Minimum silence duration between speech chunks
- `speech_pad_ms` (int, default=30): Padding added to speech chunks
- `return_seconds` (bool, default=False): Whether to return timestamps in seconds (True) or samples (False)
- `time_resolution` (int, default=1): Time resolution of timestamps when returned in seconds
- `visualize_probs` (bool, default=False): Whether to visualize speech probabilities
- `progress_tracking_callback` (Callable, default=None): Optional callback for tracking progress
- `neg_threshold` (float, default=threshold-0.15): Threshold for determining non-speech

### Return Value

Returns a list of dictionaries, each containing:
- `start`: Start of speech segment (in samples or seconds)
- `end`: End of speech segment (in samples or seconds)

### Technical Implementation

The function:
1. Processes the audio in fixed-size chunks (512 samples for 16kHz, 256 for 8kHz)
2. Passes each chunk through the VAD model to get speech probability
3. Uses a state machine approach to track speech/non-speech transitions
4. Applies configured thresholds and duration constraints
5. Adds padding to the detected speech segments
6. Converts timestamps to seconds if requested

### Example Usage

```python
speech_timestamps = get_speech_timestamps(wav, model, sampling_rate=SAMPLING_RATE)
pprint(speech_timestamps)
# Output example: [{'start': 16000, 'end': 32000}, {'start': 48000, 'end': 64000}]
```

Sources: [silero-vad.ipynb:91-92]()

## collect_chunks Function

The `collect_chunks` function extracts speech segments from audio based on timestamps provided by `get_speech_timestamps`.

### Parameters

- `tss` (List[dict]): List of timestamps, each with 'start' and 'end' keys
- `wav` (torch.Tensor): Audio tensor from which to extract chunks
- `seconds` (bool, default=False): Whether timestamps are in seconds (True) or samples (False)
- `sampling_rate` (int, default=None): Required if seconds=True

### Return Value

Returns a 1D PyTorch tensor containing the concatenated speech segments.

### Technical Implementation

The function:
1. Converts timestamps from seconds to samples if necessary
2. Extracts each audio segment based on start/end coordinates
3. Concatenates all extracted segments into a single tensor

### Example Usage

```python
# Extract just the speech segments
speech_audio = collect_chunks(speech_timestamps, wav)
# Use in save_audio to create speech-only file
save_audio('only_speech.wav', speech_audio, sampling_rate=SAMPLING_RATE)
```

Sources: [silero-vad.ipynb:104-105]()

## drop_chunks Function

The `drop_chunks` function does the opposite of `collect_chunks` - it removes specified segments from audio.

### Parameters

- `tss` (List[dict]): List of timestamps to remove, each with 'start' and 'end' keys
- `wav` (torch.Tensor): Audio tensor from which to remove chunks
- `seconds` (bool, default=False): Whether timestamps are in seconds (True) or samples (False)
- `sampling_rate` (int, default=None): Required if seconds=True

### Return Value

Returns a PyTorch tensor with the specified segments removed.

### Technical Implementation

The function:
1. Converts timestamps from seconds to samples if necessary
2. Extracts audio between the specified segments (i.e., keeps everything except the segments)
3. Concatenates the remaining parts into a single tensor

### Example Usage

```python
# Remove speech segments to keep only non-speech
non_speech_audio = drop_chunks(speech_timestamps, wav)
```

Sources: [hubconf.py:6-12]()

## Comprehensive Processing Flow

This diagram illustrates the detailed internal processing flow of the `get_speech_timestamps` function, which is the core of the speech detection process:

```mermaid
flowchart TD
    subgraph "get_speech_timestamps function"
        Start["Input: wav, model, threshold=0.5..."] --> ValidateInputs["Validate inputs and set defaults"]
        ValidateInputs --> ResetModel["Reset model states"]
        ResetModel --> ProcessChunks["Process audio in chunks<br>window_size_samples"]
        
        ProcessChunks --> |"For each chunk"| ModelInference["model(chunk, SAMPLING_RATE)"]
        ModelInference --> CollectProbs["speech_prob.item()"]
        
        CollectProbs --> |"After all chunks"| StateMachine["Apply speech detection logic<br>threshold comparisons"]
        StateMachine --> ApplyConstraints["Apply duration constraints<br>min_speech_duration_ms<br>max_speech_duration_s<br>min_silence_duration_ms"]
        
        ApplyConstraints --> AddPadding["Add padding to speech chunks<br>speech_pad_ms"]
        AddPadding --> FormatOutput["Format output timestamps<br>return_seconds parameter"]
        
        FormatOutput --> Return["Return: List[Dict[str, int]]<br>[{'start': int, 'end': int}, ...]"]
    end
    
    subgraph "Model Inference"
        ModelInference --> |"chunk tensor"| VADModel["silero_vad model<br>(JIT or ONNX)"]
        VADModel --> |"speech probability"| ModelInference
    end
```

Sources: [silero-vad.ipynb:91-92](), [silero-vad.ipynb:182-184]()

## Complete Usage Example

Here's a complete example that demonstrates how to use the core functions to extract speech from an audio file:

```python
# Method 1: Using pip package
from silero_vad import (load_silero_vad,
                        read_audio,
                        get_speech_timestamps,
                        save_audio,
                        collect_chunks)
model = load_silero_vad(onnx=USE_ONNX)

# Method 2: Using torch.hub
model, utils = torch.hub.load(repo_or_dir='snakers4/silero-vad',
                              model='silero_vad',
                              force_reload=True,
                              onnx=USE_ONNX)
(get_speech_timestamps,
 save_audio,
 read_audio,
 VADIterator,
 collect_chunks) = utils

# Process audio file
SAMPLING_RATE = 16000
wav = read_audio('en_example.wav', sampling_rate=SAMPLING_RATE)

# Get speech timestamps
speech_timestamps = get_speech_timestamps(wav, model, sampling_rate=SAMPLING_RATE)

# Extract speech segments
speech_audio = collect_chunks(speech_timestamps, wav)

# Save the result
save_audio('only_speech.wav', speech_audio, sampling_rate=SAMPLING_RATE)
```

Sources: [silero-vad.ipynb:44-69](), [silero-vad.ipynb:89-106]()

---

# Page: Using with PyTorch JIT

# Using with PyTorch JIT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hubconf.py](hubconf.py)
- [src/silero_vad/data/silero_vad_16k_op15.onnx](src/silero_vad/data/silero_vad_16k_op15.onnx)
- [src/silero_vad/model.py](src/silero_vad/model.py)

</details>



This page covers how to use the PyTorch JIT (TorchScript) model format with silero-vad for voice activity detection. The JIT format provides optimized inference performance within PyTorch environments and enables deployment scenarios where PyTorch is already available.

For cross-platform deployment using ONNX models, see [Using with ONNX](#4.3). For general usage patterns with core functions, see [Core Functions](#4.1).

## Overview

The silero-vad system supports two primary model formats: PyTorch JIT (TorchScript) and ONNX. The JIT format offers several advantages for PyTorch-based deployments:

- **Optimized Performance**: TorchScript models benefit from PyTorch's built-in optimizations
- **Native Integration**: Seamless integration with existing PyTorch pipelines
- **Memory Efficiency**: Lower memory overhead compared to ONNX in PyTorch environments
- **Simplified Dependencies**: No additional runtime dependencies beyond PyTorch

## JIT Model Loading Architecture

```mermaid
flowchart TD
    subgraph "Entry Points"
        A[load_silero_vad] --> B["onnx=False"]
        C[torch.hub.load] --> D["onnx=False"]
    end
    
    subgraph "Model Resolution"
        B --> E["model_name = 'silero_vad.jit'"]
        D --> F["model_name = 'silero_vad.jit'"]
        E --> G[importlib_resources]
        F --> H["model_dir path resolution"]
    end
    
    subgraph "Model Loading"
        G --> I[init_jit_model]
        H --> I
        I --> J["torch.jit.load()"]
        J --> K["JIT Model Instance"]
    end
    
    subgraph "Integration"
        K --> L[get_speech_timestamps]
        K --> M[VADIterator]
        L --> N["Speech Timestamps"]
        M --> O["Streaming Detection"]
    end
```

**JIT Model Loading Flow**: This diagram shows how PyTorch JIT models are loaded through both the package API and torch.hub, ultimately integrating with the VAD processing pipeline.

Sources: [src/silero_vad/model.py:6-36](), [hubconf.py:26-56]()

## Loading JIT Models

### Method 1: Package Import

The primary method for loading JIT models uses the `load_silero_vad` function with default parameters:

```python
from silero_vad import load_silero_vad

# Load JIT model (default behavior)
model = load_silero_vad()

# Explicitly specify JIT format
model = load_silero_vad(onnx=False)
```

The `load_silero_vad` function automatically resolves the model file path using `importlib_resources` and calls `init_jit_model` to create the model instance.

Sources: [src/silero_vad/model.py:6-36]()

### Method 2: Torch Hub

The torch.hub interface provides an alternative loading method:

```python
import torch

# Load JIT model via torch.hub
model, utils = torch.hub.load(repo_or_dir='snakers4/silero-vad', 
                              model='silero_vad', 
                              onnx=False)
```

The hub interface returns both the model and utility functions as a tuple.

Sources: [hubconf.py:26-56]()

## Model File Structure

```mermaid
graph TB
    subgraph "Package Structure"
        A["silero_vad.data/"] --> B["silero_vad.jit"]
        A --> C["silero_vad.onnx"]
        A --> D["silero_vad_16k_op15.onnx"]
    end
    
    subgraph "Model Loading Logic"
        E["onnx=False"] --> F["init_jit_model()"]
        G["onnx=True"] --> H["OnnxWrapper()"]
        F --> B
        H --> C
        H --> D
    end
    
    subgraph "Runtime Resolution"
        I["importlib_resources.files()"] --> A
        J["model_dir path"] --> A
    end
```

**Model File Organization**: Shows how the JIT model file is organized within the package structure and selected based on format parameters.

Sources: [src/silero_vad/model.py:16-34](), [hubconf.py:41-49]()

## Integration with VAD Processing

The JIT model integrates seamlessly with the VAD processing pipeline through the same interface as ONNX models:

| Function | Purpose | JIT Model Usage |
|----------|---------|-----------------|
| `get_speech_timestamps` | Batch processing of audio files | Accepts JIT model as `model` parameter |
| `VADIterator` | Streaming/real-time processing | Uses JIT model for continuous detection |
| `collect_chunks` | Extract speech segments | Processes timestamps from JIT model output |

### Processing Flow

```mermaid
sequenceDiagram
    participant U as "User Code"
    participant L as "load_silero_vad"
    participant J as "init_jit_model"
    participant M as "JIT Model"
    participant V as "get_speech_timestamps"
    
    U->>L: load_silero_vad(onnx=False)
    L->>J: init_jit_model(model_path)
    J->>M: torch.jit.load()
    M-->>J: JIT model instance
    J-->>L: model
    L-->>U: model
    
    U->>V: get_speech_timestamps(audio, model)
    V->>M: model(audio_chunk)
    M-->>V: speech probabilities
    V-->>U: speech timestamps
```

**JIT Model Processing Sequence**: Illustrates the complete flow from model loading to speech detection using the JIT format.

Sources: [src/silero_vad/model.py:34](), [hubconf.py:49-54]()

## Performance Considerations

### Memory and Compute Efficiency

The JIT model format provides several performance benefits:

- **Reduced Memory Footprint**: TorchScript models typically use less memory than ONNX equivalents in PyTorch environments
- **Optimized Inference**: Benefits from PyTorch's graph optimizations and fusion passes
- **Threading Control**: The system sets `torch.set_num_threads(1)` for predictable performance in multi-process scenarios

### Version Requirements

JIT model usage requires specific PyTorch versions as enforced in the loading logic:

- **Minimum Version**: PyTorch 1.12.0 or greater
- **Version Checking**: Automatic validation during model loading prevents compatibility issues

Sources: [src/silero_vad/model.py:3](), [hubconf.py:36-39]()

## Deployment Scenarios

The JIT format is particularly well-suited for:

- **PyTorch-Native Applications**: Where PyTorch is already a dependency
- **Research Environments**: Jupyter notebooks and experimental setups
- **Server Deployments**: Python-based web services and APIs
- **Batch Processing**: Large-scale audio file processing pipelines

For cross-platform deployment or environments without PyTorch, consider using the ONNX format as covered in [Using with ONNX](#4.3).

Sources: [hubconf.py:26-56](), [src/silero_vad/model.py:6-36]()

---

# Page: Using with ONNX

# Using with ONNX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hubconf.py](hubconf.py)
- [src/silero_vad/data/silero_vad_16k_op15.onnx](src/silero_vad/data/silero_vad_16k_op15.onnx)
- [src/silero_vad/model.py](src/silero_vad/model.py)

</details>



This document covers how to use the silero-vad library with ONNX models for cross-platform deployment. ONNX (Open Neural Network Exchange) enables voice activity detection across different programming languages and runtime environments without requiring PyTorch dependencies.

For PyTorch JIT model usage, see [Using with PyTorch JIT](#4.2). For advanced streaming applications, see [VADIterator for Streaming](#5.1). For other language implementations that use these ONNX models, see [Language Integrations](#6).

## ONNX Model Loading

The silero-vad library provides two primary methods for loading ONNX models: `load_silero_vad()` function and `torch.hub.load()` with the `silero_vad()` function.

### Using load_silero_vad

The `load_silero_vad()` function from [src/silero_vad/model.py:6-36]() provides direct ONNX model loading:

```python
from silero_vad import load_silero_vad

# Load ONNX model with default settings
model = load_silero_vad(onnx=True)

# Load ONNX model with specific opset version
model = load_silero_vad(onnx=True, opset_version=15)
```

### Using torch.hub.load

The `silero_vad()` function from [hubconf.py:26-56]() provides additional configuration options:

```python
import torch

# Load ONNX model with utilities
model, utils = torch.hub.load(repo_or_dir='snakers4/silero-vad',
                              model='silero_vad',
                              onnx=True)

# Force CPU execution
model, utils = torch.hub.load(repo_or_dir='snakers4/silero-vad',
                              model='silero_vad',
                              onnx=True,
                              force_onnx_cpu=True)
```

Sources: [src/silero_vad/model.py:6-36](), [hubconf.py:26-56]()

## ONNX Model Loading Flow

```mermaid
flowchart TD
    A["load_silero_vad(onnx=True)"] --> B{"opset_version check"}
    B -->|"version in [15, 16]"| C["Select model file"]
    B -->|"invalid version"| D["Raise Exception"]
    
    C --> E{"opset_version == 16?"}
    E -->|"Yes"| F["silero_vad.onnx"]
    E -->|"No"| G["silero_vad_16k_op{version}.onnx"]
    
    F --> H["Locate model file path"]
    G --> H
    H --> I["OnnxWrapper(model_file_path)"]
    I --> J["Return ONNX model instance"]
    
    K["torch.hub.load(onnx=True)"] --> L["silero_vad() function"]
    L --> M{"force_onnx_cpu check"}
    M --> N["OnnxWrapper(path, force_onnx_cpu)"]
    N --> O["Return (model, utils) tuple"]
```

Sources: [src/silero_vad/model.py:6-36](), [hubconf.py:26-56]()

## Available Model Variants

The library supports multiple ONNX model files with different opset versions:

| Opset Version | Model File | Usage |
|---------------|------------|-------|
| 16 (default) | `silero_vad.onnx` | Standard ONNX deployment |
| 15 | `silero_vad_16k_op15.onnx` | Legacy ONNX runtime compatibility |

The opset version selection logic is implemented in both loading functions [src/silero_vad/model.py:12-17]() and [hubconf.py:42-46]():

```python
# Model file selection logic
if opset_version == 16:
    model_name = 'silero_vad.onnx'
else:
    model_name = f'silero_vad_16k_op{opset_version}.onnx'
```

Sources: [src/silero_vad/model.py:12-17](), [hubconf.py:42-46]()

## OnnxWrapper Integration

```mermaid
flowchart LR
    A["ONNX Model File"] --> B["OnnxWrapper"]
    B --> C["Model Inference"]
    
    D["force_onnx_cpu=True"] --> B
    E["model_file_path"] --> B
    
    B --> F["get_speech_timestamps()"]
    B --> G["VADIterator()"]
    
    H["importlib_resources"] --> I["Model Path Resolution"]
    I --> B
```

The `OnnxWrapper` class handles ONNX model execution and is instantiated in both loading methods [src/silero_vad/model.py:32]() and [hubconf.py:47]().

Sources: [src/silero_vad/model.py:32](), [hubconf.py:47](), [hubconf.py:12]()

## Configuration Options

### CPU Enforcement

The `force_onnx_cpu` parameter ensures CPU-only execution:

- `load_silero_vad()`: Always sets `force_onnx_cpu=True` [src/silero_vad/model.py:32]()
- `torch.hub.load()`: Configurable via parameter [hubconf.py:47]()

### Opset Version Selection

Available opset versions are validated against `[15, 16]` [src/silero_vad/model.py:7-9]() and [hubconf.py:31-33]():

```python
available_ops = [15, 16]
if onnx and opset_version not in available_ops:
    raise Exception(f'Available ONNX opset_version: {available_ops}')
```

### Model File Path Resolution

The library uses `importlib_resources` for robust model file location [src/silero_vad/model.py:20-29]():

```python
try:
    import importlib_resources as impresources
    model_file_path = str(impresources.files(package_path).joinpath(model_name))
except:
    from importlib import resources as impresources
    # Fallback path resolution logic
```

Sources: [src/silero_vad/model.py:7-9](), [hubconf.py:31-33](), [src/silero_vad/model.py:20-29](), [src/silero_vad/model.py:32](), [hubconf.py:47]()

## Thread Configuration

The ONNX loading system sets single-threaded execution [src/silero_vad/model.py:3]():

```python
torch.set_num_threads(1)
```

This configuration optimizes ONNX inference performance and prevents thread contention in multi-process environments.

Sources: [src/silero_vad/model.py:3]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [silero-vad.ipynb](silero-vad.ipynb)
- [src/silero_vad/utils_vad.py](src/silero_vad/utils_vad.py)

</details>



This document covers advanced usage patterns and techniques for the Silero Voice Activity Detection (VAD) system. It explores features beyond basic usage to help you optimize VAD performance for specialized applications. For basic usage examples, see [Basic Usage](#4). For streaming-specific information or model tuning, refer to [VADIterator for Streaming](#5.1) and [Model Tuning](#5.4) respectively.

## Model Access Patterns

Silero VAD provides multiple ways to access the underlying model for different use cases, each with specific advantages for different application scenarios.

**Model Access Pattern Overview**
```mermaid
flowchart TD
    subgraph "Model Access Methods"
        model_call["model()"]
        audio_forward["model.audio_forward()"]
        get_speech_timestamps["get_speech_timestamps()"]
        vad_iterator["VADIterator()"]
    end
    
    subgraph "Use Cases"
        chunk_processing["Chunk-by-chunk<br>Processing"]
        batch_processing["Entire Audio<br>Batch Processing"]
        speech_detection["Speech Timestamp<br>Detection"]
        streaming["Real-time<br>Streaming"]
    end
    
    model_call --> chunk_processing
    audio_forward --> batch_processing
    get_speech_timestamps --> speech_detection
    vad_iterator --> streaming
```

Sources: [src/silero_vad/utils_vad.py:93-109](), [silero-vad.ipynb:125-186]()

## Working with Raw Probabilities

Advanced applications often require direct access to speech probabilities for custom decision logic or integration with other systems.

### Chunk-by-Chunk Probability Access

For granular control over individual audio chunks:

```python
# Process audio in fixed-size windows
speech_probs = []
window_size_samples = 512 if SAMPLING_RATE == 16000 else 256
for i in range(0, len(wav), window_size_samples):
    chunk = wav[i: i + window_size_samples]
    if len(chunk) < window_size_samples:
        chunk = torch.nn.functional.pad(chunk, (0, int(window_size_samples - len(chunk))))
    speech_prob = model(chunk, SAMPLING_RATE).item()
    speech_probs.append(speech_prob)
```

### Batch Probability Processing

For processing entire audio files efficiently:

```python
# Process entire audio file in one call
wav = read_audio('audio_file.wav', sampling_rate=SAMPLING_RATE)
# Returns probabilities for 31.25ms chunks (ceil(input_length * 31.25 / SAMPLING_RATE))
probabilities = model.audio_forward(wav, sr=SAMPLING_RATE)
```

The `audio_forward` method automatically handles:
- Audio padding for incomplete chunks
- State management across the entire audio
- Efficient batch processing of all chunks

Sources: [silero-vad.ipynb:125-130](), [silero-vad.ipynb:172-186](), [src/silero_vad/utils_vad.py:93-109]()

## Advanced Parameters in get_speech_timestamps

The `get_speech_timestamps` function offers extensive customization through various parameters.

```mermaid
flowchart TD
    subgraph "Speech Detection Parameters"
        threshold["threshold<br>Default: 0.5"]
        neg_threshold["neg_threshold<br>Default: threshold-0.15"]
        min_speech_duration_ms["min_speech_duration_ms<br>Default: 250ms"]
        max_speech_duration_s["max_speech_duration_s<br>Default: inf"]
        min_silence_duration_ms["min_silence_duration_ms<br>Default: 100ms"]
        speech_pad_ms["speech_pad_ms<br>Default: 30ms"]
    end
    
    subgraph "Function Implementation"
        detect["get_speech_timestamps()"]
    end
    
    subgraph "Results Configuration"
        return_seconds["return_seconds<br>Default: False"]
        time_resolution["time_resolution<br>Default: 1"]
        visualize_probs["visualize_probs<br>Default: False"]
    end
    
    threshold --> detect
    neg_threshold --> detect
    min_speech_duration_ms --> detect
    max_speech_duration_s --> detect
    min_silence_duration_ms --> detect
    speech_pad_ms --> detect
    
    detect --> return_seconds
    detect --> time_resolution
    detect --> visualize_probs
```

### Key Parameter Explanations:

- **threshold** (default: 0.5): Probabilities above this value are considered speech
- **neg_threshold** (default: threshold-0.15): Once in a speech segment, probabilities below this value are considered non-speech, creating hysteresis
- **min_speech_duration_ms** (default: 250ms): Speech segments shorter than this are discarded
- **max_speech_duration_s** (default: infinite): Splits speech segments longer than this threshold
- **min_silence_duration_ms** (default: 100ms): Duration of silence needed to end a speech segment
- **speech_pad_ms** (default: 30ms): Each speech segment is extended by this amount

Example with customized parameters:

```python
# For more sensitive speech detection with shorter segments
speech_timestamps = get_speech_timestamps(
    wav, 
    model, 
    sampling_rate=16000,
    threshold=0.3,                  # More sensitive detection
    neg_threshold=0.1,              # Customized negative threshold
    min_speech_duration_ms=150,     # Allow shorter speech segments
    min_silence_duration_ms=200,    # Require longer silence to split segments
    return_seconds=True             # Return timestamps in seconds
)
```

Sources: [src/silero_vad/utils_vad.py:190-395]()

## Advanced Audio Chunk Manipulation

Silero VAD provides utilities to manipulate audio based on detected speech segments.

```mermaid
flowchart TD
    subgraph "Input"
        wav["Audio Tensor"]
        timestamps["Speech Timestamps"]
    end
    
    subgraph "Manipulation Functions"
        collect["collect_chunks()"]
        drop["drop_chunks()"]
    end
    
    subgraph "Output"
        speech_only["Speech-Only Audio"]
        silence_only["Non-Speech Audio"]
    end
    
    wav --> collect
    timestamps --> collect
    collect --> speech_only
    
    wav --> drop
    timestamps --> drop
    drop --> silence_only
```

### collect_chunks

This function extracts and concatenates speech segments from the original audio:

```python
# Extract all speech segments and concatenate them
speech_audio = collect_chunks(speech_timestamps, wav)

# When timestamps are in seconds
speech_audio = collect_chunks(
    speech_timestamps, 
    wav, 
    seconds=True, 
    sampling_rate=16000
)
```

### drop_chunks

The inverse of `collect_chunks`, this function removes speech segments from the audio:

```python
# Remove all speech segments to keep only background/silence
background_audio = drop_chunks(speech_timestamps, wav)
```

Sources: [src/silero_vad/utils_vad.py:492-593]()

## Performance Optimization

For performance-critical applications, consider these advanced optimization techniques:

```mermaid
mindmap
    root("Performance Optimization")
        Batch Processing
            ("Full audio processing")
            ("Suitable for offline analysis")
        Streaming Processing
            ("Chunk-by-chunk processing")
            ("Lower memory footprint")
            ("Real-time applications")
        Model Selection
            ("JIT vs ONNX models")
            ("Hardware acceleration")
        Parameter Tuning
            ("Larger window_size_samples")
            ("Adjust processing granularity")
        Thread Control
            ("torch.set_num_threads()")
```

### Batch vs. Streaming Processing

- **Batch processing** (using `get_speech_timestamps` on full audio): 
  - Suitable for offline analysis
  - More accurate due to global context
  - Higher memory usage

- **Streaming processing** (using `VADIterator`): 
  - Lower memory footprint
  - Suitable for real-time applications
  - May have edge detection differences compared to batch processing

### Resource Management

```python
# Control PyTorch thread usage
torch.set_num_threads(1)  # Restrict to single thread for predictable performance

# Reset model states to avoid memory leaks in long-running applications
model.reset_states()
vad_iterator.reset_states()
```

Sources: [silero-vad.ipynb:29-30](), [src/silero_vad/utils_vad.py:437-444]()

## Visualization

For debugging and analysis, Silero VAD provides visualization capabilities:

```python
# Visualize speech probabilities over time
speech_timestamps = get_speech_timestamps(
    wav, 
    model, 
    sampling_rate=16000,
    visualize_probs=True  # This will generate a visualization
)
```

The visualization shows speech probability over time, which is useful for:
- Fine-tuning threshold parameters
- Analyzing model behavior on challenging audio
- Debugging speech detection issues

Sources: [src/silero_vad/utils_vad.py:180-187](), [src/silero_vad/utils_vad.py:392-393]()

## Code Entity to Functionality Mapping

```mermaid
graph TD
    subgraph "Advanced Audio Processing"
        A1["get_speech_timestamps()"] --- B1["Speech segment detection<br>with custom parameters"]
        A2["collect_chunks()"] --- B2["Extract & combine<br>speech segments"]
        A3["drop_chunks()"] --- B3["Remove speech segments<br>from audio"]
        A4["model()"] --- B4["Direct probability access"]
    end
    
    subgraph "Streaming Processing"
        C1["VADIterator"] --- D1["Stream-based speech detection"]
        C2["reset_states()"] --- D2["Reset internal model state"]
    end
    
    subgraph "Optimization"
        E1["torch.set_num_threads()"] --- F1["Control CPU resource usage"]
        E2["model.reset_states()"] --- F2["Prevent resource leaks"]
    end
```

This diagram maps the key code entities to their functional roles in advanced Silero VAD usage.

Sources: [src/silero_vad/utils_vad.py:190-395](), [src/silero_vad/utils_vad.py:398-489](), [src/silero_vad/utils_vad.py:492-593]()

---

# Page: VADIterator for Streaming

# VADIterator for Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [silero-vad.ipynb](silero-vad.ipynb)
- [src/silero_vad/utils_vad.py](src/silero_vad/utils_vad.py)

</details>



This document covers the `VADIterator` class, which provides streaming voice activity detection capabilities for real-time audio processing. The `VADIterator` is designed for continuous audio streams where speech detection must happen incrementally as audio chunks arrive, maintaining state between processing calls.

For batch processing of complete audio files, see [Core Functions](#4.1). For microphone integration examples, see [Microphone Integration](#7.1).

## Overview

The `VADIterator` class implements a stateful streaming interface for voice activity detection. Unlike batch processing with `get_speech_timestamps`, the iterator processes audio in small chunks while maintaining internal state to detect speech boundaries across multiple calls.

**Key Characteristics:**
- Processes audio in fixed-size chunks (512 samples for 16kHz, 256 samples for 8kHz)
- Maintains model state and speech detection state between calls
- Returns speech start/end timestamps as they are detected
- Supports configurable thresholds and timing parameters

Sources: [src/silero_vad/utils_vad.py:398-490]()

## Streaming Workflow

```mermaid
flowchart TD
    A["VADIterator()"] --> B["reset_states()"]
    B --> C["Audio Stream"]
    
    subgraph "Streaming Loop"
        D["audio_chunk"] --> E["__call__(chunk)"]
        E --> F{"Speech Detected?"}
        F -->|"Yes"| G["Return {'start': timestamp}"]
        F -->|"No"| H["Return None"]
        G --> I["Continue Processing"]
        H --> I
        I --> J{"More Chunks?"}
        J -->|"Yes"| D
        J -->|"No"| K["reset_states()"]
    end
    
    C --> D
    K --> L["Stream Complete"]
    
    subgraph "Internal State"
        M["model.reset_states()"]
        N["triggered = False"]
        O["temp_end = 0"]
        P["current_sample = 0"]
    end
    
    B --> M
    B --> N
    B --> O
    B --> P
```

**Streaming Workflow Process**

The streaming workflow maintains continuous processing state:

1. **Initialization**: Create `VADIterator` with model and parameters
2. **State Reset**: Call `reset_states()` to initialize internal state
3. **Chunk Processing**: Process audio chunks sequentially through `__call__()`
4. **State Tracking**: Maintain speech detection state across chunks
5. **Timestamp Generation**: Return speech start/end events as detected
6. **Stream Completion**: Reset states when switching to new audio stream

Sources: [src/silero_vad/utils_vad.py:439-445](), [src/silero_vad/utils_vad.py:446-489]()

## VADIterator Class Structure

```mermaid
classDiagram
    class VADIterator {
        +model
        +threshold: float
        +sampling_rate: int
        +min_silence_samples: int
        +speech_pad_samples: int
        +triggered: bool
        +temp_end: int
        +current_sample: int
        
        +__init__(model, threshold, sampling_rate, min_silence_duration_ms, speech_pad_ms)
        +reset_states()
        +__call__(x, return_seconds, time_resolution)
    }
    
    class OnnxWrapper {
        +__call__(x, sr)
        +reset_states()
        +audio_forward(x, sr)
    }
    
    class JITModel {
        +__call__(x, sr)
        +reset_states()
    }
    
    VADIterator --> OnnxWrapper : uses
    VADIterator --> JITModel : uses
```

**Core Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `model` | OnnxWrapper/JIT | Underlying VAD model for speech probability calculation |
| `threshold` | float | Speech detection threshold (default: 0.5) |
| `sampling_rate` | int | Audio sampling rate (8000 or 16000 Hz) |
| `triggered` | bool | Current speech detection state |
| `temp_end` | int | Temporary end position for speech boundary detection |
| `current_sample` | int | Running sample counter for timestamp calculation |

Sources: [src/silero_vad/utils_vad.py:398-437]()

## Configuration Parameters

The `VADIterator` constructor accepts several parameters for customizing detection behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | VAD Model | Required | Pre-loaded silero VAD model (ONNX or JIT) |
| `threshold` | float | 0.5 | Speech probability threshold for detection |
| `sampling_rate` | int | 16000 | Audio sampling rate (8000 or 16000 Hz only) |
| `min_silence_duration_ms` | int | 100 | Minimum silence duration before ending speech segment |
| `speech_pad_ms` | int | 30 | Padding added to start/end of detected speech segments |

**Threshold Behavior:**
- Values ≥ `threshold`: Considered speech
- Values < `threshold - 0.15`: Considered silence (negative threshold)
- The negative threshold prevents rapid switching between speech/silence states

Sources: [src/silero_vad/utils_vad.py:399-437]()

## State Management

```mermaid
stateDiagram-v2
    [*] --> Initialized : reset_states()
    
    Initialized --> Listening : process chunk
    Listening --> SpeechDetected : prob >= threshold
    Listening --> Listening : prob < threshold
    
    SpeechDetected --> SpeechContinues : prob >= threshold
    SpeechDetected --> SilenceBuffer : prob < (threshold - 0.15)
    SpeechContinues --> SpeechContinues : prob >= threshold
    SpeechContinues --> SilenceBuffer : prob < (threshold - 0.15)
    
    SilenceBuffer --> SpeechContinues : prob >= threshold (temp_end reset)
    SilenceBuffer --> SpeechEnded : silence duration >= min_silence_samples
    SilenceBuffer --> SilenceBuffer : silence duration < min_silence_samples
    
    SpeechEnded --> Listening : return end timestamp
    
    note right of SpeechDetected : triggered = True\nreturn start timestamp
    note right of SilenceBuffer : temp_end set\nwaiting for min silence
    note right of SpeechEnded : triggered = False\ntemp_end = 0
```

**State Variables:**

- `triggered`: Boolean indicating if currently in speech segment
- `temp_end`: Sample position where potential speech end was detected
- `current_sample`: Running total of processed samples for timestamp calculation

**State Transitions:**

1. **Speech Start**: When `prob >= threshold` and not triggered → return start timestamp
2. **Speech Continue**: When `prob >= threshold` and triggered → continue processing
3. **Potential End**: When `prob < threshold - 0.15` and triggered → set `temp_end`
4. **Speech End**: When silence duration exceeds minimum → return end timestamp

Sources: [src/silero_vad/utils_vad.py:470-488]()

## Usage Examples

### Basic Streaming Example

```python
# Initialize VADIterator
vad_iterator = VADIterator(model, sampling_rate=16000)
wav = read_audio('audio_file.wav', sampling_rate=16000)

# Process in chunks
window_size_samples = 512
for i in range(0, len(wav), window_size_samples):
    chunk = wav[i: i + window_size_samples]
    if len(chunk) < window_size_samples:
        break
    
    speech_dict = vad_iterator(chunk, return_seconds=True)
    if speech_dict:
        print(speech_dict)  # {'start': 1.23} or {'end': 4.56}

# Reset for next audio stream
vad_iterator.reset_states()
```

Sources: [silero-vad.ipynb:149-163]()

### Return Value Format

The `__call__` method returns different dictionary formats based on detection events:

| Event | Return Value | Description |
|-------|--------------|-------------|
| Speech Start | `{'start': timestamp}` | Beginning of speech segment detected |
| Speech End | `{'end': timestamp}` | End of speech segment detected |
| No Event | `None` | No speech boundary detected in current chunk |

**Timestamp Formats:**
- Samples: Integer sample position when `return_seconds=False`
- Seconds: Float time position when `return_seconds=True`

Sources: [src/silero_vad/utils_vad.py:476](), [src/silero_vad/utils_vad.py:487]()

## Integration with Real-time Systems

### Chunk Size Requirements

The `VADIterator` requires specific chunk sizes based on sampling rate:

| Sampling Rate | Required Chunk Size |
|---------------|-------------------|
| 8000 Hz | 256 samples (32ms) |
| 16000 Hz | 512 samples (32ms) |

**Important Notes:**
- Chunk sizes must be exact - no padding or truncation
- Chunks that are too short will cause validation errors
- The iterator maintains context between chunks using internal model state

Sources: [src/silero_vad/utils_vad.py:465-466](), [silero-vad.ipynb:154]()

### Model State Management

```mermaid
sequenceDiagram
    participant App as "Application"
    participant VAD as "VADIterator"
    participant Model as "VAD Model"
    
    App->>VAD: VADIterator(model)
    VAD->>Model: reset_states()
    
    loop Audio Stream Processing
        App->>VAD: __call__(chunk)
        VAD->>Model: model(chunk, sampling_rate)
        Model-->>VAD: speech_probability
        VAD-->>App: speech_event or None
    end
    
    App->>VAD: reset_states()
    VAD->>Model: reset_states()
    
    Note over VAD: Internal state cleared:<br/>triggered=False<br/>temp_end=0<br/>current_sample=0
```

**State Reset Requirements:**
- Call `reset_states()` when switching between different audio streams
- Model state is automatically managed during continuous processing of same stream
- Failure to reset states can cause incorrect speech boundary detection

Sources: [src/silero_vad/utils_vad.py:439-444]()

## Performance Considerations

### Memory Usage
- The `VADIterator` maintains minimal state between calls
- Model state includes context buffer and RNN hidden states
- Memory usage is constant regardless of stream length

### Processing Latency
- Each chunk processes in ~32ms of audio (one model inference)
- Detection latency includes configured silence duration
- Speech start detection has minimal latency (one chunk processing time)
- Speech end detection has `min_silence_duration_ms` latency by design

### Threading Considerations
- Model inference is not thread-safe
- Create separate `VADIterator` instances for concurrent audio streams
- Each iterator maintains independent state

Sources: [src/silero_vad/utils_vad.py:435-436]()

---

# Page: Real-time Audio Processing

# Real-time Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/colab_record_example.ipynb](examples/colab_record_example.ipynb)
- [examples/pyaudio-streaming/README.md](examples/pyaudio-streaming/README.md)
- [examples/pyaudio-streaming/pyaudio-streaming-examples.ipynb](examples/pyaudio-streaming/pyaudio-streaming-examples.ipynb)

</details>



This document covers real-time audio processing with silero-vad, focusing on microphone input capture and live audio streaming applications. This includes direct model integration with audio capture libraries, format conversion, and real-time visualization techniques.

For streaming applications using the `VADIterator` class, see [VADIterator for Streaming](#5.1). For batch processing of audio files, see [Core Functions](#4.1).

## Real-time Audio Pipeline Architecture

Real-time audio processing in silero-vad involves capturing live audio from microphones or other input sources, converting the audio format, and applying voice activity detection in near real-time. The system processes audio in small chunks to minimize latency while maintaining detection accuracy.

```mermaid
flowchart TD
    subgraph "Audio Input Layer"
        A[PyAudio] --> B["Audio Stream"]
        B --> C["Raw Audio Chunks<br/>(int16, 16kHz)"]
    end
    
    subgraph "Processing Layer"
        C --> D["int2float()<br/>Format Conversion"]
        D --> E["torch.Tensor<br/>(float32)"]
        E --> F["model(tensor, sr)<br/>VAD Processing"]
        F --> G["Speech Confidence<br/>(0.0 - 1.0)"]
    end
    
    subgraph "Output Layer"
        G --> H["Real-time Visualization"]
        G --> I["Confidence Logging"]
        G --> J["Trigger Actions"]
    end
    
    subgraph "Configuration"
        K["SAMPLE_RATE = 16000<br/>CHANNELS = 1<br/>CHUNK_SIZE = 512"]
    end
    
    K -.-> A
    K -.-> D
    K -.-> F
```

**Real-time Audio Processing Pipeline**

Sources: [examples/pyaudio-streaming/pyaudio-streaming-examples.ipynb:164-169](), [examples/pyaudio-streaming/pyaudio-streaming-examples.ipynb:198-202]()

## PyAudio Integration

The primary real-time audio integration uses PyAudio for microphone capture. The system configures PyAudio with specific parameters optimized for the silero-vad model requirements.

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `FORMAT` | `pyaudio.paInt16` | 16-bit signed integer audio format |
| `CHANNELS` | `1` | Mono audio input |
| `SAMPLE_RATE` | `16000` | Required sample rate for silero-vad |
| `CHUNK` | `512` or `SAMPLE_RATE / 10` | Processing chunk size |

```mermaid
graph TB
    subgraph "PyAudio Configuration"
        A[FORMAT] --> B["pyaudio.paInt16"]
        C[CHANNELS] --> D["1 (mono)"]
        E[SAMPLE_RATE] --> F["16000 Hz"]
        G[CHUNK] --> H["512 samples<br/>(32ms @ 16kHz)"]
    end
    
    subgraph "Stream Management"
        I["audio.open()"] --> J["Input Stream"]
        J --> K["stream.read(num_samples)"]
        K --> L["Raw Audio Chunk"]
    end
    
    subgraph "Model Requirements"
        M["16kHz Sample Rate"]
        N["Float32 Format"]
        O["Mono Channel"]
    end
    
    B --> I
    D --> I
    F --> I
    H --> I
    
    L --> M
    L --> N
    L --> O
```

**PyAudio Configuration and Stream Management**

Sources: [examples/pyaudio-streaming/pyaudio-streaming-examples.ipynb:164-169](), [examples/pyaudio-streaming/pyaudio-streaming-examples.ipynb:198-202]()

## Audio Format Conversion

Real-time processing requires converting PyAudio's int16 format to the float32 format expected by the silero-vad model. The `int2float()` function handles this conversion with proper normalization.

```mermaid
flowchart LR
    subgraph "Input Format"
        A["PyAudio Stream<br/>np.int16<br/>Range: -32768 to 32767"]
    end
    
    subgraph "Conversion Process"
        B["np.frombuffer(audio_chunk, np.int16)"]
        C["int2float() Function"]
        D["Normalize by 32768"]
        E["Convert to float32"]
        F["Apply squeeze()"]
    end
    
    subgraph "Output Format"
        G["torch.Tensor<br/>float32<br/>Range: -1.0 to 1.0"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

**Audio Format Conversion Pipeline**

The `int2float()` function implementation ensures proper amplitude scaling and format compatibility:

- Converts int16 samples to float32
- Normalizes amplitude range from [-32768, 32767] to [-1.0, 1.0]
- Handles edge cases where maximum amplitude is zero
- Applies `squeeze()` to remove unnecessary dimensions

Sources: [examples/pyaudio-streaming/pyaudio-streaming-examples.ipynb:140-146](), [examples/pyaudio-streaming/pyaudio-streaming-examples.ipynb:216-218]()

## Real-time Processing Examples

The codebase provides two main approaches for real-time audio processing: simple batch recording and continuous real-time visualization.

### Simple Real-time Processing

The basic approach processes a fixed number of audio frames and visualizes results after recording completes:

```mermaid
sequenceDiagram
    participant S as "Audio Stream"
    participant P as "Processing Loop"
    participant M as "VAD Model"
    participant V as "Visualization"
    
    S->>P: Read audio chunk (512 samples)
    P->>P: Convert int16 to float32
    P->>M: model(tensor, 16000)
    M->>P: Return confidence score
    P->>P: Store confidence in list
    Note over P: Repeat for frames_to_record
    P->>V: Plot all confidences
```

**Simple Real-time Processing Sequence**

### Continuous Real-time Visualization

The advanced approach provides live visualization using threading and real-time plotting:

```mermaid
graph TB
    subgraph "Main Thread"
        A["start_recording()"] --> B["Initialize ProgressPlot"]
        B --> C["Create Audio Stream"]
        C --> D["Processing Loop"]
    end
    
    subgraph "Background Thread"
        E["stop_listener Thread"] --> F["Wait for Enter Key"]
        F --> G["Set continue_recording = False"]
    end
    
    subgraph "Processing Loop"
        D --> H["Read Audio Chunk"]
        H --> I["Convert to Float32"]
        I --> J["Get VAD Confidence"]
        J --> K["Update Real-time Plot"]
        K --> L{"continue_recording?"}
        L -->|Yes| H
        L -->|No| M["Finalize Plot"]
    end
    
    A --> E
    G -.-> L
```

**Continuous Real-time Processing Architecture**

Key components for continuous processing:
- `threading.Thread` for non-blocking user input
- `ProgressPlot` from `jupyterplot` for real-time visualization
- Global `continue_recording` flag for thread coordination
- Continuous loop with model prediction and plot updates

Sources: [examples/pyaudio-streaming/pyaudio-streaming-examples.ipynb:264-308](), [examples/pyaudio-streaming/pyaudio-streaming-examples.ipynb:271-308]()

## Model Integration Patterns

Real-time processing uses direct model invocation rather than higher-level utility functions. This provides lower latency and more control over the processing pipeline.

| Processing Method | Use Case | Latency | Implementation |
|-------------------|----------|---------|----------------|
| Direct Model Call | Real-time streaming | ~1-5ms | `model(tensor, sample_rate)` |
| `get_speech_timestamps` | Batch processing | Variable | Full file processing |
| `VADIterator` | Streaming with state | ~1-5ms | Stateful chunk processing |

### Direct Model Usage

Real-time applications call the model directly with individual audio chunks:

```python
# From the streaming examples
new_confidence = model(torch.from_numpy(audio_float32), 16000).item()
```

This approach:
- Minimizes processing overhead
- Provides immediate confidence scores
- Requires manual audio format handling
- Does not maintain state between chunks

Sources: [examples/pyaudio-streaming/pyaudio-streaming-examples.ipynb:221](), [examples/pyaudio-streaming/pyaudio-streaming-examples.ipynb:302]()

## Performance Considerations

Real-time audio processing requires careful attention to latency, throughput, and resource usage.

### Timing Parameters

| Parameter | Typical Value | Impact |
|-----------|---------------|--------|
| Chunk Size | 512 samples | 32ms latency @ 16kHz |
| Processing Time | 1-5ms | Model inference overhead |
| Buffer Time | 10-50ms | Audio system buffering |
| Total Latency | 43-87ms | End-to-end delay |

### Optimization Strategies

```mermaid
graph LR
    subgraph "Performance Optimizations"
        A["torch.set_num_threads(1)"] --> B["Single-threaded Inference"]
        C["Smaller Chunk Sizes"] --> D["Lower Latency"]
        E["Direct Model Calls"] --> F["Reduced Overhead"]
        G["Efficient Format Conversion"] --> H["int2float() Function"]
    end
    
    subgraph "Trade-offs"
        B --> I["Lower CPU Usage"]
        D --> J["Higher CPU Load"]
        F --> K["Manual State Management"]
        H --> L["Optimized Conversion"]
    end
```

**Performance Optimization Strategies**

Key optimizations implemented in the examples:
- `torch.set_num_threads(1)` for consistent single-threaded performance
- Efficient numpy-based format conversion
- Direct tensor creation from numpy arrays
- Minimal memory allocation in processing loops

Sources: [examples/pyaudio-streaming/pyaudio-streaming-examples.ipynb:84](), [examples/pyaudio-streaming/pyaudio-streaming-examples.ipynb:140-146]()

## Platform Compatibility

Real-time audio processing has different requirements and limitations across platforms:

| Platform | PyAudio Installation | Audio Backend | Notes |
|----------|---------------------|---------------|-------|
| Ubuntu/Linux | `apt install python3-pyaudio` | ALSA/PulseAudio | Recommended for development |
| Windows | `pip install pyaudio` | DirectSound/WASAPI | May require Visual C++ |
| macOS | `pip install pyaudio` | CoreAudio | Requires microphone permissions |
| Google Colab | Not supported | Web Audio API | Use colab_record_example.ipynb |

### Alternative Implementations

For environments where PyAudio is not available, the codebase includes web-based alternatives using browser audio capture APIs.

Sources: [examples/pyaudio-streaming/README.md:11](), [examples/colab_record_example.ipynb:1-237]()

---

# Page: Parallel Processing

# Parallel Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/parallel_example.ipynb](examples/parallel_example.ipynb)

</details>



This document covers how to process multiple audio files simultaneously using multiprocessing with the silero-vad library. This approach is particularly useful for batch processing large numbers of audio files to extract speech timestamps efficiently.

For real-time audio processing from microphones or streams, see [Real-time Audio Processing](#5.2). For single-file processing patterns, see [Core Functions](#4.1).

## Purpose and Architecture

Parallel processing in silero-vad enables concurrent processing of multiple audio files by distributing the workload across multiple CPU cores. The implementation uses Python's `concurrent.futures.ProcessPoolExecutor` to create worker processes, each maintaining its own VAD model instance.

### Parallel Processing Architecture

```mermaid
graph TD
    A["Main Process"] --> B["ProcessPoolExecutor"]
    B --> C["Worker Process 1<br/>PID: 1234"]
    B --> D["Worker Process 2<br/>PID: 1235"] 
    B --> E["Worker Process N<br/>PID: 123N"]
    
    C --> F["vad_models[1234]<br/>Model Instance"]
    D --> G["vad_models[1235]<br/>Model Instance"]
    E --> H["vad_models[123N]<br/>Model Instance"]
    
    F --> I["vad_process()<br/>Audio File 1"]
    G --> J["vad_process()<br/>Audio File 2"]
    H --> K["vad_process()<br/>Audio File N"]
    
    I --> L["Speech Timestamps"]
    J --> M["Speech Timestamps"]
    K --> N["Speech Timestamps"]
```

Sources: [examples/parallel_example.ipynb:70-99]()

### Process Initialization System

The parallel processing system requires careful model initialization since each worker process needs its own model instance. The system uses a global dictionary `vad_models` keyed by process ID to store model instances per worker.

```mermaid
graph LR
    A["init_model()"] --> B["multiprocessing.current_process().pid"]
    B --> C["torch.hub.load()"]
    C --> D["vad_models[pid]"]
    
    E["vad_process()"] --> F["Get current PID"]
    F --> G["vad_models[pid]"]
    G --> H["get_speech_timestamps()"]
```

Sources: [examples/parallel_example.ipynb:74-80]()

## Worker Process Setup

### Model Initialization Function

The `init_model` function serves as the initializer for each worker process in the process pool. It loads a fresh model instance and stores it in the global `vad_models` dictionary using the process ID as the key.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `init_model` | Process initializer | Loads model per worker process |
| `vad_models` | Global dictionary | Maps PID to model instances |
| `multiprocessing.current_process().pid` | Process identification | Unique key for model storage |

The initialization ensures that each worker process has its own model instance, avoiding potential threading issues and memory conflicts between processes.

Sources: [examples/parallel_example.ipynb:74-80]()

### VAD Processing Function

The `vad_process` function handles the actual voice activity detection for a single audio file. It retrieves the appropriate model instance using the current process ID and applies VAD processing with configurable parameters.

```mermaid
flowchart TD
    A["vad_process(audio_file)"] --> B["Get current PID"] 
    B --> C["vad_models[pid]"]
    C --> D["read_audio()"]
    D --> E["get_speech_timestamps()"]
    E --> F["Return timestamps"]
    
    G["VAD Parameters"] --> E
    G --> |"threshold: 0.46"| H["Speech probability threshold"]
    G --> |"min_speech_duration: 300ms"| I["Minimum speech duration"]
    G --> |"max_speech_duration: 20s"| J["Maximum speech duration"]
    G --> |"min_silence_duration: 600ms"| K["Minimum silence duration"]
```

Sources: [examples/parallel_example.ipynb:82-99]()

## Parallel Execution Workflow

### ProcessPoolExecutor Configuration

The parallel processing implementation uses `ProcessPoolExecutor` with specific configuration for optimal performance:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `max_workers` | `NUM_PROCESS` | Number of concurrent worker processes |
| `initializer` | `init_model` | Function called when worker starts |
| `initargs` | `(model,)` | Arguments passed to initializer |

### Execution Pattern

The execution follows a submit-and-collect pattern using `concurrent.futures`:

```mermaid
sequenceDiagram
    participant Main as "Main Process"
    participant Pool as "ProcessPoolExecutor"
    participant W1 as "Worker 1"
    participant W2 as "Worker 2"
    
    Main->>Pool: Create with init_model
    Pool->>W1: Initialize with model
    Pool->>W2: Initialize with model
    
    Main->>Pool: Submit vad_process tasks
    Pool->>W1: Process file 1
    Pool->>W2: Process file 2
    
    W1->>Pool: Return timestamps
    W2->>Pool: Return timestamps
    
    Pool->>Main: Collect results via as_completed
```

Sources: [examples/parallel_example.ipynb:114-124]()

## Configuration and Performance

### Thread and Process Configuration

The implementation includes specific thread management for optimal performance:

| Setting | Value | Rationale |
|---------|-------|-----------|
| `torch.set_num_threads(1)` | Single thread per process | Prevents oversubscription |
| `NUM_PROCESS=4` | Match CPU cores | Optimal parallelization |
| `NUM_COPIES=8` | Test file count | Demonstrate workload distribution |

### Memory and Resource Management

Each worker process maintains its own:
- Model instance in `vad_models[pid]`
- Memory space for audio processing
- Torch computation context with `torch.no_grad()`

The `torch.no_grad()` context manager prevents gradient computation, reducing memory overhead during inference.

Sources: [examples/parallel_example.ipynb:23-24](), [examples/parallel_example.ipynb:86]()

## Best Practices

### Process Pool Sizing

Set `max_workers` to match the number of CPU cores available on the system. This prevents oversubscription while maximizing parallelization benefits.

### Model Loading Strategy

Use the initializer pattern to load models once per worker process rather than loading models repeatedly in the processing function. This significantly improves performance by amortizing model loading costs.

### Error Handling

When using `as_completed()`, implement proper error handling to manage failed processing tasks:

```python
for finished in as_completed(futures):
    try:
        result = finished.result()
        pprint(result)
    except Exception as e:
        print(f"Processing failed: {e}")
```

### Resource Cleanup

The `ProcessPoolExecutor` context manager automatically handles process cleanup, ensuring that worker processes are properly terminated when processing completes.

Sources: [examples/parallel_example.ipynb:114-124]()

---

# Page: Model Tuning

# Model Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tuning/README.md](tuning/README.md)
- [tuning/__init__.py](tuning/__init__.py)
- [tuning/config.yml](tuning/config.yml)
- [tuning/example_dataframe.feather](tuning/example_dataframe.feather)
- [tuning/search_thresholds.py](tuning/search_thresholds.py)
- [tuning/tune.py](tuning/tune.py)
- [tuning/utils.py](tuning/utils.py)

</details>



This document provides detailed information on how to fine-tune the Silero Voice Activity Detection (VAD) model on custom datasets to improve its speech detection quality for specific use cases. Model tuning is useful when you need to adapt the pre-trained Silero VAD model to your specific audio conditions or requirements.

For information about streaming audio processing, see [VADIterator for Streaming](#5.1).

## Overview of the Tuning Process

Model tuning in Silero VAD involves retraining the decoder part of the neural network on your custom labeled data. This process preserves most of the pre-trained model while adapting its detection capabilities to your specific audio characteristics.

```mermaid
flowchart TD
    subgraph Tuning["Model Tuning Process"]
        DataPreparation["Data Preparation<br>(.feather format)"]
        ConfigSetup["Configuration Setup<br>(config.yml)"]
        ModelLoading["Load Base Model<br>(JIT format)"]
        Training["Fine-tune Decoder<br>(num_epochs)"]
        Evaluation["Validation<br>(ROC-AUC)"]
        SaveModel["Save Best Model"]
        ThresholdOptimization["Threshold<br>Optimization"]
    end

    DataPreparation --> ConfigSetup
    ConfigSetup --> ModelLoading
    ModelLoading --> Training
    Training --> Evaluation
    Evaluation --> |"Improvement"| SaveModel
    Evaluation --> |"Continue"| Training
    SaveModel --> ThresholdOptimization
```

Sources: [tuning/README.md:1-52](), [tuning/tune.py:1-65]()

## Prerequisites

Before tuning the Silero VAD model, ensure you have the following dependencies installed:

```
torchaudio>=0.12.0
omegaconf>=2.3.0
sklearn>=1.2.0
torch>=1.12.0
pandas>=2.2.2
tqdm
```

These dependencies are specifically required for the tuning functionality and may not be needed for basic Silero VAD usage.

Sources: [tuning/README.md:8-15]()

## Data Preparation

The tuning process requires properly formatted datasets for both training and validation. Data must be prepared as `.feather` format dataframes with specific columns.

### Required Dataframe Structure

| Column | Description |
|--------|-------------|
| `audio_path` | Absolute path to the audio file (PCM data, preferably .wav or .opus) |
| `speech_ts` | List of dictionaries with speech timestamps in format `{'start': START_SEC, 'end': END_SEC'}` |

For optimal results:
- Pre-resample your audio files to 16000 Hz to speed up training
- Use precise speech annotations (accuracy of ~30ms is recommended)
- Longer audio files will be automatically truncated to `max_train_length_sec` during training

```mermaid
classDiagram
    class FeatherDataframe {
        +String audio_path
        +List~Dictionary~ speech_ts
    }
    
    class SpeechTimestamp {
        +float start
        +float end
    }
    
    FeatherDataframe "1" --> "many" SpeechTimestamp : contains
```

Sources: [tuning/README.md:17-25](), [tuning/example_dataframe.feather]()

## Configuration Setup

The tuning process is controlled by a configuration file `config.yml` that specifies various parameters for the training process.

### Key Configuration Parameters

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `jit_model_path` | Path to base Silero-VAD model in JIT format (if empty, model is loaded automatically) | `''` |
| `use_torchhub` | Whether to load model via torch.hub (True) or pip package (False) | `True` |
| `tune_8k` | Whether to tune the 8kHz model head (True) or 16kHz head (False) | `False` |
| `train_dataset_path` | Path to training dataset in .feather format | `'train_dataset_path.feather'` |
| `val_dataset_path` | Path to validation dataset in .feather format | `'val_dataset_path.feather'` |
| `model_save_path` | Path where the tuned model will be saved | `'model_save_path.jit'` |
| `noise_loss` | Weight coefficient for loss on non-speech windows | `0.5` |
| `max_train_length_sec` | Maximum audio length in seconds for training (longer clips are truncated) | `8` |
| `aug_prob` | Probability of applying audio augmentations during training | `0.4` |
| `learning_rate` | Learning rate for the optimizer | `5e-4` |
| `batch_size` | Batch size for training and validation | `128` |
| `num_workers` | Number of parallel workers for data loading | `4` |
| `num_epochs` | Number of training epochs | `20` |
| `device` | Device for training ('cpu' or 'cuda') | `'cuda'` |

Sources: [tuning/config.yml:1-17](), [tuning/README.md:27-43]()

## Model Architecture for Tuning

The Silero VAD model consists of several components, but during tuning, only the decoder part is retrained while keeping the STFT layer and encoder frozen.

```mermaid
flowchart LR
    subgraph "Silero VAD Model"
        direction TB
        STFT["STFT Layer<br>(Frozen)"]
        Encoder["Encoder<br>(Frozen)"]
        Decoder["VADDecoderRNN<br>(Trainable)"]
    end
    
    Audio["Audio Input"] --> STFT
    STFT --> Encoder
    Encoder --> Decoder
    Decoder --> Prediction["Speech Probability"]
```

The `VADDecoderRNN` component consists of:
- An LSTM cell with 128 hidden units
- A decoder with dropout, ReLU activation, 1D convolution, and sigmoid activation

Sources: [tuning/utils.py:165-186](), [tuning/tune.py:39-45]()

## Tuning Process

### Running the Tuning

To start the tuning process, run:

```
python tune.py
```

This script performs the following steps:

1. Loads the configuration from `config.yml`
2. Prepares the training and validation data loaders
3. Loads the base Silero VAD model (local, torch.hub, or pip)
4. Extracts and initializes the decoder component for training
5. Runs the training loop for the specified number of epochs
6. Evaluates performance on the validation dataset after each epoch
7. Saves the best model based on validation ROC-AUC score

During training, the loss is weighted differently for speech and non-speech segments according to the `noise_loss` parameter.

Sources: [tuning/tune.py:1-65](), [tuning/README.md:45-51]()

### Training and Validation Details

The training process:
- Uses Adam optimizer with the configured learning rate
- Applies Binary Cross-Entropy loss with weighting
- Processes audio in chunks of fixed size (512 samples for 16kHz model, 256 for 8kHz model)
- Applies audio augmentations with the configured probability

Validation computes:
- Loss on the validation dataset
- ROC-AUC score to measure detection quality

```mermaid
sequenceDiagram
    participant Config as "config.yml"
    participant Tune as "tune.py"
    participant Utils as "utils.py"
    participant Model as "Silero VAD Model"
    
    Config->>Tune: Load configuration
    Tune->>Utils: Create SileroVadDataset
    Tune->>Model: Load base model
    Tune->>Model: Extract decoder component
    loop For each epoch
        Tune->>Utils: train()
        Utils->>Model: Forward pass
        Utils->>Utils: Compute weighted loss
        Utils->>Model: Backward pass
        Tune->>Utils: validate()
        Utils->>Utils: Compute ROC-AUC
        alt Improved ROC-AUC
            Tune->>Model: Update model with new decoder
            Tune->>Model: Save best model
        end
    end
```

Sources: [tuning/utils.py:208-299](), [tuning/tune.py:46-64]()

## Threshold Optimization

After tuning the model, you can find optimal threshold values for speech detection using the `search_thresholds.py` script:

```
python search_thresholds.py
```

This script:
1. Loads the tuned model
2. Makes predictions on the validation dataset
3. Searches for the best combination of:
   - `threshold_enter` - above which a segment is considered speech
   - `threshold_exit` - below which a segment is considered non-speech

The thresholds are optimized for accuracy on your validation dataset.

```mermaid
flowchart TD
    subgraph ThresholdSearch["Threshold Optimization"]
        LoadModel["Load Tuned Model"]
        MakePredictions["Make Predictions<br>on Validation Set"]
        GridSearch["Grid Search<br>for Best Thresholds"]
        Evaluation["Evaluate Accuracy<br>with Each Threshold Pair"]
        FindBest["Find Best<br>threshold_enter & threshold_exit"]
    end
    
    LoadModel --> MakePredictions
    MakePredictions --> GridSearch
    GridSearch --> Evaluation
    Evaluation --> FindBest
```

Sources: [tuning/README.md:53-59](), [tuning/search_thresholds.py:1-36](), [tuning/utils.py:327-357]()

## Technical Implementation Details

### Audio Augmentation Strategy

During training, audio augmentations are applied with the configured probability to improve model robustness. The augmentations include:

- Aliasing
- Gaussian noise addition
- Air absorption simulation
- Band pass/stop filtering
- Clipping distortion
- High/low pass filtering
- High/low shelf filtering
- MP3 compression artifacts
- Peaking filters
- Pitch shifting
- Room simulation effects
- Parametric EQ

These augmentations help the model generalize better to various audio conditions.

Sources: [tuning/utils.py:37-146]()

### Dataset Implementation

The `SileroVadDataset` class handles:
- Loading audio files
- Processing speech timestamps into frame-level labels
- Applying audio augmentations during training
- Cropping audio to the maximum allowed length
- Resampling to 8kHz if needed (when `tune_8k` is True)

For each audio file, the corresponding speech timestamps are converted to frame-level binary indicators (1 for speech, 0 for non-speech) at a frame size of 512 samples (or 256 for 8kHz).

Sources: [tuning/utils.py:60-145]()

## Best Practices

For optimal tuning results:

1. **Data Quality**: Ensure your speech annotations are precise (±30ms)
2. **Data Quantity**: Use as much labeled data as possible for better adaptation
3. **Balanced Dataset**: Include various acoustic conditions relevant to your target use case
4. **Augmentation**: Start with the default `aug_prob` of 0.4 and adjust if needed
5. **Validation**: Use a representative validation set that reflects real-world conditions
6. **Training Time**: Allow sufficient epochs (20 is recommended) for convergence
7. **Thresholds**: Always run the threshold optimization after tuning

Sources: [tuning/README.md:17-25](), [tuning/README.md:45-59]()

---

# Page: Language Integrations

# Language Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cpp/README.md](examples/cpp/README.md)
- [examples/cpp/silero-vad-onnx.cpp](examples/cpp/silero-vad-onnx.cpp)
- [examples/cpp/wav.h](examples/cpp/wav.h)
- [examples/go/README.md](examples/go/README.md)
- [examples/go/cmd/main.go](examples/go/cmd/main.go)
- [examples/go/go.mod](examples/go/go.mod)
- [examples/go/go.sum](examples/go/go.sum)

</details>



This document covers the multi-language implementations and bindings available for the silero-vad system. The project provides native implementations across multiple programming languages, all utilizing the same pre-trained ONNX and TorchScript models for consistent voice activity detection across different runtime environments.

For Python-specific examples and usage patterns, see [Python Examples](#6.1). For real-time streaming implementations across languages, see [Real-time Audio Processing](#5.2).

## Overview and Architecture

The silero-vad project achieves cross-platform compatibility through shared model files that can be consumed by different language-specific runtime environments. This approach enables consistent VAD performance regardless of the target programming language or deployment platform.

### Cross-Language Model Access Pattern

```mermaid
graph TB
    subgraph "Shared Model Assets"
        A["silero_vad.onnx"]
        B["silero_vad.jit"]
    end
    
    subgraph "Language Runtime Environments"
        C["Python<br/>torch + onnxruntime"]
        D["C++<br/>VadIterator + onnxruntime"]
        E["Go<br/>speech.NewDetector + onnxruntime"]
        F["Java<br/>OrtSession + onnxruntime"]
        G["C#<br/>InferenceSession + onnxruntime"]
        H["Rust<br/>ort::Session + onnxruntime"]
        I["Haskell<br/>silero-vad package"]
    end
    
    subgraph "Common Processing Pipeline"
        J["Audio Input<br/>WAV/PCM data"]
        K["Preprocessing<br/>16kHz mono conversion"]
        L["Windowing<br/>32ms chunks + context"]
        M["Model Inference<br/>Speech probability"]
        N["Post-processing<br/>Timestamp detection"]
        O["Speech Segments<br/>Start/end timestamps"]
    end
    
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    B --> C
    B --> I
    
    C --> J
    D --> J
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
    
    J --> K
    K --> L
    L --> M
    M --> N
    N --> O
```

**Sources:** [examples/cpp/silero-vad-onnx.cpp:1-367](), [examples/go/cmd/main.go:1-64]()

### Language Implementation Comparison

| Language | Runtime | Model Format | Key Classes/Functions | Audio I/O Library |
|----------|---------|-------------|----------------------|-------------------|
| Python | PyTorch/ONNX | `.onnx`, `.jit` | `get_speech_timestamps`, `VADIterator` | torchaudio |
| C++ | ONNX Runtime | `.onnx` | `VadIterator`, `timestamp_t` | Custom WAV reader |
| Go | ONNX Runtime | `.onnx` | `speech.NewDetector`, `speech.Detect` | go-audio/wav |
| Java | ONNX Runtime | `.onnx` | `OrtSession`, `OrtEnvironment` | Java Sound API |
| C# | ONNX Runtime | `.onnx` | `InferenceSession`, `NamedOnnxValue` | NAudio |
| Rust | ONNX Runtime | `.onnx` | `ort::Session`, `ort::Value` | hound |
| Haskell | TorchScript | `.jit` | `silero-vad` package | Custom bindings |

## C++ Implementation Details

The C++ implementation provides a complete `VadIterator` class that mirrors the Python functionality while using ONNX Runtime for inference.

### C++ Class Structure

```mermaid
classDiagram
    class VadIterator {
        -Ort::Session session
        -vector~float~ _context
        -vector~float~ _state
        -vector~timestamp_t~ speeches
        -int window_size_samples
        -float threshold
        -bool triggered
        +VadIterator(ModelPath, Sample_rate, windows_frame_size, Threshold)
        +process(input_wav)
        +get_speech_timestamps()
        +reset()
        -predict(data_chunk)
        -reset_states()
        -init_onnx_model(model_path)
    }
    
    class timestamp_t {
        +int start
        +int end
        +timestamp_t(start, end)
        +c_str()
    }
    
    class WavReader {
        -float* data_
        -int num_samples_
        -int sample_rate_
        +Open(filename)
        +data()
        +num_samples()
        +sample_rate()
    }
    
    VadIterator --> timestamp_t : creates
    VadIterator --> WavReader : uses
```

The C++ implementation includes context management with a 64-sample buffer and processes audio in 32ms windows, exactly matching the Python reference implementation.

**Sources:** [examples/cpp/silero-vad-onnx.cpp:80-328](), [examples/cpp/wav.h:49-170]()

### C++ Processing Flow

```mermaid
flowchart TD
    A["WavReader::Open()"]
    B["Load ONNX model<br/>VadIterator constructor"]
    C["VadIterator::process()"]
    D["Split into 32ms chunks<br/>window_size_samples"]
    E["Add 64-sample context<br/>_context buffer"]
    F["predict() with ONNX Runtime<br/>session->Run()"]
    G["Update internal state<br/>_state, triggered, current_sample"]
    H["Detect speech boundaries<br/>threshold comparison"]
    I["VadIterator::get_speech_timestamps()"]
    J["timestamp_t objects<br/>start/end samples"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    
    E --> D
    G --> E
```

**Sources:** [examples/cpp/silero-vad-onnx.cpp:272-291](), [examples/cpp/silero-vad-onnx.cpp:158-268]()

## Go Implementation Details

The Go implementation uses a third-party library that wraps ONNX Runtime through CGO bindings, providing a clean Go-native API.

### Go Usage Pattern

The Go implementation follows a simple detector pattern:

```mermaid
sequenceDiagram
    participant M as main()
    participant SD as speech.NewDetector
    participant D as wav.NewDecoder
    participant B as PCMBuffer
    
    M->>SD: Create detector with config
    Note over SD: ModelPath: silero_vad.onnx<br/>SampleRate: 16000<br/>Threshold: 0.5
    M->>D: wav.NewDecoder(file)
    D->>B: dec.FullPCMBuffer()
    B->>M: pcmBuf.AsFloat32Buffer()
    M->>SD: sd.Detect(pcmBuf.Data)
    SD->>M: []speech.Segment
    M->>SD: sd.Destroy()
```

The Go implementation configuration maps directly to the Python parameters:

- `ModelPath`: Path to the ONNX model file
- `SampleRate`: Audio sample rate (typically 16000)
- `Threshold`: Speech detection threshold (0.0-1.0)
- `MinSilenceDurationMs`: Minimum silence duration to end speech
- `SpeechPadMs`: Padding around detected speech segments

**Sources:** [examples/go/cmd/main.go:13-22](), [examples/go/cmd/main.go:47-57]()

## Common Integration Patterns

All language implementations share several common patterns that ensure consistent behavior across platforms:

### Model Configuration Parameters

```mermaid
graph LR
    subgraph "Universal Parameters"
        A["sample_rate: 16000"]
        B["window_size: 32ms"]
        C["threshold: 0.5"]
        D["min_silence_duration: 100ms"]
        E["speech_pad: 30ms"]
        F["min_speech_duration: 250ms"]
    end
    
    subgraph "Implementation Mapping"
        G["Python: get_speech_timestamps()"]
        H["C++: VadIterator constructor"]
        I["Go: DetectorConfig struct"]
        J["Java: VAD configuration"]
        K["C#: ModelConfig class"]
        L["Rust: VadConfig struct"]
    end
    
    A --> G
    A --> H  
    A --> I
    A --> J
    A --> K
    A --> L
    
    B --> G
    B --> H
    B --> I
    B --> J
    B --> K
    B --> L
```

### Audio Processing Requirements

All implementations require:
- **16 kHz sample rate**: The model is trained specifically for this rate
- **Mono audio**: Single-channel audio input
- **32ms window size**: Corresponding to 512 samples at 16 kHz
- **Context preservation**: 64-sample context buffer for temporal continuity
- **Float32 format**: Normalized audio data between -1.0 and 1.0

**Sources:** [examples/cpp/silero-vad-onnx.cpp:313-314](), [examples/go/cmd/main.go:15-16]()

### Error Handling Patterns

Different languages implement error handling according to their conventions:

| Language | Error Pattern | Example |
|----------|---------------|---------|
| Python | Exceptions | `try/except` blocks |
| C++ | Return codes/exceptions | Error checking after ONNX calls |
| Go | Error returns | `if err != nil` checks |
| Java | Exceptions | Try-catch with `OrtException` |
| C# | Exceptions | Try-catch with .NET exceptions |
| Rust | Result types | `Result<T, E>` return values |

## Integration Requirements

### ONNX Runtime Dependencies

Most language implementations require ONNX Runtime libraries:

- **C++**: `onnxruntime_cxx_api.h` and `libonnxruntime.so`
- **Go**: CGO bindings to ONNX Runtime C API
- **Java**: `onnxruntime-java` Maven dependency
- **C#**: `Microsoft.ML.OnnxRuntime` NuGet package
- **Rust**: `ort` crate with ONNX Runtime backend

### Model File Access

All implementations need access to the pre-trained model files:
- ONNX format: `src/silero_vad/data/silero_vad.onnx`
- TorchScript format: `src/silero_vad/data/silero_vad.jit`

The ONNX format provides broader language compatibility, while TorchScript is primarily used for Python/PyTorch environments.

**Sources:** [examples/cpp/silero-vad-onnx.cpp:340](), [examples/go/cmd/main.go:14]()

---

# Page: Python Examples

# Python Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/colab_record_example.ipynb](examples/colab_record_example.ipynb)
- [examples/pyaudio-streaming/README.md](examples/pyaudio-streaming/README.md)
- [examples/pyaudio-streaming/pyaudio-streaming-examples.ipynb](examples/pyaudio-streaming/pyaudio-streaming-examples.ipynb)
- [silero-vad.ipynb](silero-vad.ipynb)

</details>



This page provides detailed examples of using Silero Voice Activity Detection (VAD) in Python. It covers basic usage patterns, real-time audio processing from microphones, and integration with technologies such as WebRTC. For information about using Silero VAD in other programming languages, please refer to the relevant language integration pages: [C++ Integration](#6.2), [Java Integration](#6.3), and [Other Languages](#6.4).

## Basic Usage Examples

The following examples demonstrate the fundamental ways to use Silero VAD in Python applications. These examples show how to process audio files, extract speech segments, and handle streaming audio data.

### Installation and Model Loading

Before using Silero VAD, install the required dependencies and load the model. The main notebook demonstrates two approaches:

#### Dependencies Installation
```python
# Core dependencies
!pip install -q torchaudio
!pip install -q onnxruntime  # Optional, for ONNX model
```

#### Model Loading Approaches

**Method 1: Using pip package**
```python
!pip install -q silero-vad
from silero_vad import (load_silero_vad, read_audio, get_speech_timestamps, 
                        save_audio, VADIterator, collect_chunks)
model = load_silero_vad(onnx=USE_ONNX)
```

**Method 2: Using torch.hub**
```python
model, utils = torch.hub.load(repo_or_dir='snakers4/silero-vad',
                              model='silero_vad', force_reload=True, onnx=USE_ONNX)
(get_speech_timestamps, save_audio, read_audio, VADIterator, collect_chunks) = utils
```

The notebook uses `USE_ONNX` flag to toggle between PyTorch JIT and ONNX Runtime backends.

Sources: [silero-vad.ipynb:22-69]()

### Processing Full Audio Files

The most common use case processes complete audio files to detect speech segments:

**Function Flow Diagram**
```mermaid
flowchart LR
    A["read_audio()"] --> B["get_speech_timestamps()"]
    B --> C["collect_chunks()"]
    C --> D["save_audio()"]
    
    A --> E["wav tensor"]
    B --> F["speech_timestamps list"]
    C --> G["merged speech tensor"]
```

**Implementation Steps:**
1. `read_audio('en_example.wav', sampling_rate=SAMPLING_RATE)` - loads audio as tensor
2. `get_speech_timestamps(wav, model, sampling_rate=SAMPLING_RATE)` - returns list of `{'start': ms, 'end': ms}` dictionaries
3. `collect_chunks(speech_timestamps, wav)` - merges all speech segments
4. `save_audio('only_speech.wav', merged_audio, sampling_rate=SAMPLING_RATE)` - saves result

The notebook demonstrates downloading a sample file via `torch.hub.download_url_to_file()` and processing it with these functions.

Sources: [silero-vad.ipynb:35-106]()

### Model Inference on Entire Audio

For continuous speech probability analysis, use `model.audio_forward()`:

**audio_forward() Processing**
```mermaid
flowchart TD
    A["wav tensor"] --> B["model.audio_forward(wav, sr=SAMPLING_RATE)"]
    B --> C["predicts tensor"]
    
    D["Audio split into 31.25ms pieces"] --> E["Output length = ceil(input_length * 31.25 / SAMPLING_RATE)"]
```

The `audio_forward()` method:
- Processes entire audio tensors in one call
- Splits audio into 31.25ms windows internally
- Returns tensor of speech probabilities for each window
- Output length equals `ceil(input_length * 31.25 / SAMPLING_RATE)`

This approach is efficient for batch processing of complete audio files where you need frame-level speech probabilities.

Sources: [silero-vad.ipynb:126-129]()

### Stream Processing Simulation

The main notebook demonstrates two streaming approaches using file-based simulation:

#### Using VADIterator Class

**VADIterator Streaming Implementation**
```mermaid
flowchart TD
    A["VADIterator(model, sampling_rate=SAMPLING_RATE)"] --> B["window_size_samples = 512 or 256"]
    B --> C["for i in range(0, len(wav), window_size_samples)"]
    C --> D["chunk = wav[i: i+ window_size_samples]"]
    D --> E["speech_dict = vad_iterator(chunk, return_seconds=True)"]
    E --> F{"speech_dict?"}
    F -->|"Yes"| G["print(speech_dict)"]
    F -->|"No"| H["Continue"]
    G --> I["vad_iterator.reset_states()"]
    H --> I
```

The `VADIterator` returns speech event dictionaries with start/end timestamps when speech is detected.

#### Using Raw Probabilities

**Direct Model Inference**
```mermaid
flowchart TD
    A["speech_probs = []"] --> B["window_size_samples = 512 or 256"]
    B --> C["for i in range(0, len(wav), window_size_samples)"]
    C --> D["chunk = wav[i: i+ window_size_samples]"]
    D --> E["speech_prob = model(chunk, SAMPLING_RATE).item()"]
    E --> F["speech_probs.append(speech_prob)"]
    F --> G["vad_iterator.reset_states()"]
```

This approach provides direct access to speech probability values (0.0 to 1.0) for each audio chunk without temporal grouping.

**Window Size Selection:**
- 512 samples for 16kHz audio
- 256 samples for 8kHz audio

Sources: [silero-vad.ipynb:149-186]()

## Real-Time Audio Processing

### Microphone Integration with PyAudio

The PyAudio streaming example demonstrates real-time microphone processing:

**PyAudio Setup and Processing Flow**
```mermaid
flowchart TD
    A["pyaudio.PyAudio()"] --> B["audio.open()"]
    B --> C["stream.read(num_samples)"]
    C --> D["np.frombuffer(audio_chunk, np.int16)"]
    D --> E["int2float()"]
    E --> F["model(torch.from_numpy(audio_float32), 16000)"]
    F --> G["speech_confidence.item()"]
    G --> H["voiced_confidences.append()"]
    H --> C
```

**Key Configuration:**
```python
FORMAT = pyaudio.paInt16
CHANNELS = 1
SAMPLE_RATE = 16000
CHUNK = int(SAMPLE_RATE / 10)  # 100ms chunks
num_samples = 512  # Model input size
```

**Helper Functions:**
- `int2float(sound)` - converts int16 to float32 normalized audio
- `validate(model, inputs)` - runs model inference with `torch.no_grad()`

**Real-time Visualization:**
The notebook includes a real-time plotting example using `jupyterplot.ProgressPlot` that updates speech probabilities live while recording from the microphone.

Sources: [examples/pyaudio-streaming/pyaudio-streaming-examples.ipynb:140-318]()

### WebRTC Integration

For web applications, Silero VAD can be integrated with WebRTC for more robust voice activity detection:

```mermaid
flowchart LR
    subgraph "WebRTC + Silero VAD Integration"
        A["Audio Input"] --> B["WebRTC VAD (First Pass)"]
        B --> C{"Speech Detected?"}
        C -->|"Yes"| D["Process with Silero VAD (Second Pass)"]
        D --> E{"Confirm Speech?"}
        E -->|"Yes"| F["Handle Speech"]
        E -->|"No"| G["Reject as Noise"]
        C -->|"No"| A
    end
```

This integration uses WebRTC VAD as a first-pass filter to identify potential speech segments, then confirms them with the more accurate Silero VAD model.

Sources: [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:111-153]()

## Google Colab Integration

The Colab example demonstrates browser-based audio recording with visualization:

**Colab Audio Recording Pipeline**
```mermaid
flowchart TD
    A["HTML(AUDIO_HTML)"] --> B["MediaRecorder API"]
    B --> C["output.eval_js('data')"]
    C --> D["AudioSegment.from_file(BytesIO(b64decode()))"]
    D --> E["audio.set_channels(1).set_frame_rate(16000)"]
    E --> F["int2float(audio)"]
    F --> G["torch.tensor(audio_float)"]
    G --> H["model.audio_forward(tensor, sr=16000)"]
    H --> I["make_animation(speech_probs, duration)"]
    I --> J["combine_audio('animation.mp4', 'test.mp3', 'merged.mp4')"]
```

**Key Components:**

**Audio Capture:**
- `AUDIO_HTML` contains JavaScript `MediaRecorder` interface
- Records as 'audio/webm;codecs=opus' format
- Uses `output.eval_js()` to get base64 encoded audio data

**Audio Processing:**
- `int2float()` converts `AudioSegment` samples to normalized float32 array
- `model.audio_forward()` processes entire tensor at once
- Returns list of speech probabilities for visualization

**Visualization:**
- `make_animation()` creates matplotlib animation with speech probabilities
- `FuncAnimation` with moving timeline overlay
- `combine_audio()` merges animation with original audio using moviepy

**Usage:**
`record_make_animation()` orchestrates the complete workflow from recording to final video output.

Sources: [examples/colab_record_example.ipynb:48-195]()

## Common Python Usage Patterns

The following table summarizes the common Python usage patterns with Silero VAD:

| Task | Key Functions | Description |
|------|--------------|-------------|
| Load model | `load_silero_vad()` or `torch.hub.load()` | Load the Silero VAD model |
| Read audio | `read_audio()` | Convert audio file to tensor |
| Get speech timestamps | `get_speech_timestamps()` | Find start/end points of speech |
| Extract speech | `collect_chunks()` | Extract speech segments from audio |
| Save audio | `save_audio()` | Save processed audio to file |
| Stream processing | `VADIterator()` | Process audio in streaming mode |
| Raw probabilities | `model()` | Get speech probabilities for a chunk |
| Full audio inference | `model.audio_forward()` | Process entire audio at once |

## Implementation Comparison: Batch vs. Streaming

```mermaid
graph TB
    subgraph "Implementation Approaches"
        subgraph "Batch Processing"
            A1["read_audio()"] --> B1["get_speech_timestamps()"]
            B1 --> C1["collect_chunks()"]
        end
        
        subgraph "Streaming Processing"
            A2["Initialize VADIterator"] --> B2["Process Chunks"]
            B2 --> C2["Collect Results"]
            C2 --> D2["Reset States"]
        end
    end
```

Sources: [silero-vad.ipynb:89-106](), [silero-vad.ipynb:149-162]()

## Advanced Configuration

When using Silero VAD in streaming mode with microphones or WebRTC, several parameters can be tuned:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `window_size_samples` | Number of samples per window | 512 (16kHz) / 256 (8kHz) |
| `trig_sum` | Threshold for entering speech state | 0.25 |
| `neg_trig_sum` | Threshold for exiting speech state | 0.07 |
| `num_steps` | Number of overlapping windows | 8 |
| `num_samples_per_window` | Samples per model inference window | 4000 |
| `min_speech_samples` | Minimum speech chunk duration | 10000 |
| `min_silence_samples` | Minimum silence duration | 500 |

These parameters can be adjusted based on the specific requirements of your application to optimize the trade-off between sensitivity and specificity in speech detection.

Sources: [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:182-198]()

## Silero VAD Python Interface Components

```mermaid
classDiagram
    class "Model" {
        +__call__(audio_tensor, sample_rate) float
        +audio_forward(audio_tensor, sr) tensor
        +reset_states() None
    }
    
    class "VADIterator" {
        +__init__(model, sampling_rate)
        +__call__(chunk, return_seconds) dict
        +reset_states() None
    }
    
    class "UtilityFunctions" {
        +get_speech_timestamps(audio, model, ...) list
        +save_audio(path, tensor, ...) None
        +read_audio(path, sampling_rate) tensor
        +collect_chunks(timestamps, audio) tensor
    }
    
    Model --> VADIterator : used by
    VADIterator --> Model : contains
    UtilityFunctions --> Model : supports
```

Sources: [silero-vad.ipynb:52-69]()

This diagram illustrates the main components of the Silero VAD Python interface and their relationships. The `Model` class provides the core functionality for speech detection, `VADIterator` provides a convenient interface for streaming processing, and various utility functions support audio file operations and post-processing.

---

# Page: C++ Integration

# C++ Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cpp/README.md](examples/cpp/README.md)
- [examples/cpp/silero-vad-onnx.cpp](examples/cpp/silero-vad-onnx.cpp)
- [examples/cpp/wav.h](examples/cpp/wav.h)
- [examples/cpp_libtorch/README.md](examples/cpp_libtorch/README.md)
- [examples/cpp_libtorch/main.cc](examples/cpp_libtorch/main.cc)
- [examples/cpp_libtorch/silero](examples/cpp_libtorch/silero)
- [examples/cpp_libtorch/silero_torch.cc](examples/cpp_libtorch/silero_torch.cc)
- [examples/cpp_libtorch/silero_torch.h](examples/cpp_libtorch/silero_torch.h)

</details>



This page documents the C++ implementations of silero-vad for high-performance voice activity detection in C++ applications. The C++ integration provides two distinct approaches: ONNX Runtime for maximum cross-platform compatibility and LibTorch for PyTorch ecosystem integration.

For Python-based usage, see [Python Examples](#6.1). For other language integrations, see the respective language-specific pages under [Language Integrations](#6).

## Implementation Approaches

The silero-vad C++ integration offers two separate implementations, each optimized for different deployment scenarios and performance requirements.

### ONNX Runtime Implementation

The ONNX Runtime implementation provides maximum portability and deployment flexibility using the standardized ONNX model format.

**C++ ONNX Runtime Architecture**

```mermaid
graph TB
    subgraph "Model Assets"
        A["silero_vad.onnx<br/>ONNX Model File"]
    end
    
    subgraph "Core Classes"
        B["VadIterator<br/>Main Processing Class"]
        C["timestamp_t<br/>Speech Segment Storage"]
        D["wav::WavReader<br/>Audio Input Handler"]
    end
    
    subgraph "ONNX Runtime Integration"
        E["Ort::Session<br/>ONNX Inference Session"]
        F["Ort::Value<br/>Input/Output Tensors"]
        G["Ort::Env<br/>Runtime Environment"]
    end
    
    subgraph "Processing Pipeline"
        H["init_onnx_model()<br/>Model Loading"]
        I["predict()<br/>Chunk Inference"]
        J["process()<br/>Full Audio Processing"]
        K["get_speech_timestamps()<br/>Result Extraction"]
    end
    
    A --> E
    B --> C
    B --> E
    B --> F
    B --> G
    D --> B
    
    H --> E
    I --> F
    J --> I
    K --> C
    
    style B fill:#e8f5e8
    style C fill:#e8f5e8
    style E fill:#fff3e0
```

Sources: [examples/cpp/silero-vad-onnx.cpp:80-328](), [examples/cpp/silero-vad-onnx.cpp:28-77](), [examples/cpp/wav.h:49-170]()

### LibTorch Implementation

The LibTorch implementation leverages PyTorch's C++ frontend for optimal integration with PyTorch-trained models and supports advanced features like batch processing and GPU acceleration.

**C++ LibTorch Architecture**

```mermaid
graph TB
    subgraph "Model Assets"
        A["silero_vad.jit<br/>TorchScript Model"]
    end
    
    subgraph "Core Classes"
        B["silero::VadIterator<br/>Main Processing Class"]
        C["silero::SpeechSegment<br/>Speech Segment Storage"]
        D["wav::WavReader<br/>Audio Input Handler"]
    end
    
    subgraph "LibTorch Integration"
        E["torch::jit::script::Module<br/>TorchScript Model"]
        F["torch::Tensor<br/>Input/Output Tensors"]
        G["torch::NoGradGuard<br/>Inference Context"]
    end
    
    subgraph "Processing Pipeline"
        H["init_torch_model()<br/>Model Loading"]
        I["SpeechProbs()<br/>Batch/Individual Inference"]
        J["DoVad()<br/>VAD Logic"]
        K["GetSpeechTimestamps()<br/>Result Processing"]
        L["mergeSpeeches()<br/>Post-processing"]
    end
    
    A --> E
    B --> C
    B --> E
    B --> F
    D --> B
    
    H --> E
    I --> F
    I --> G
    J --> I
    K --> J
    L --> K
    
    style B fill:#e8f5e8
    style C fill:#e8f5e8
    style E fill:#fff3e0
```

Sources: [examples/cpp_libtorch/silero_torch.h:29-72](), [examples/cpp_libtorch/silero_torch.cc:11-285](), [examples/cpp_libtorch/main.cc:18-52]()

## Core Components

### VadIterator Classes

Both implementations provide a `VadIterator` class as the primary interface, though with different internal architectures.

**ONNX Runtime VadIterator**

The ONNX implementation's `VadIterator` class handles model loading, state management, and inference processing with context awareness.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| Model Management | ONNX Runtime session handling | `init_onnx_model()`, `init_engine_threads()` |
| State Management | Internal VAD state tracking | `reset_states()`, context buffer management |
| Audio Processing | Chunk-based inference | `predict()`, `process()` |
| Result Extraction | Speech timestamp generation | `get_speech_timestamps()` |

**LibTorch VadIterator**

The LibTorch implementation supports both individual and batch processing modes with optional GPU acceleration.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| Model Management | TorchScript model handling | `init_torch_model()`, `SetVariables()` |
| Inference Modes | Batch and individual processing | `SpeechProbs()` with batch/individual paths |
| VAD Logic | Speech detection algorithm | `DoVad()`, threshold-based detection |
| Post-processing | Speech segment refinement | `mergeSpeeches()`, duration filtering |

Sources: [examples/cpp/silero-vad-onnx.cpp:134-157](), [examples/cpp_libtorch/silero_torch.cc:153-189]()

### Audio Input Handling

Both implementations use the shared `wav::WavReader` class for audio file processing.

**WAV Reader Capabilities**

```mermaid
graph LR
    subgraph "Supported Formats"
        A["8-bit PCM"]
        B["16-bit PCM"]
        C["32-bit PCM"]
        D["32-bit IEEE Float"]
    end
    
    subgraph "wav::WavReader"
        E["Open()<br/>File Loading"]
        F["data()<br/>Audio Data Access"]
        G["num_samples()<br/>Sample Count"]
        H["sample_rate()<br/>Sample Rate"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    E --> G
    E --> H
    
    style E fill:#e8f5e8
```

Sources: [examples/cpp/wav.h:54-151](), [examples/cpp/wav.h:104-147]()

## Configuration Parameters

Both implementations support extensive configuration for different audio processing scenarios.

### Common Parameters

| Parameter | ONNX Default | LibTorch Default | Purpose |
|-----------|--------------|------------------|---------|
| `sample_rate` | 16000 | 16000 | Audio sample rate (Hz) |
| `threshold` | 0.5 | 0.5 | Speech detection threshold |
| `window_size_ms` | 32 | 32 | Processing window size (ms) |
| `speech_pad_ms` | 30 | 30 | Speech padding (ms) |
| `min_silence_duration_ms` | 100 | 100 | Minimum silence duration (ms) |
| `min_speech_duration_ms` | 250 | 250 | Minimum speech duration (ms) |

### ONNX-Specific Parameters

The ONNX implementation includes context handling for improved accuracy:

- `context_samples`: 64 samples of context from previous chunks
- `effective_window_size`: Original window size + context samples
- `max_speech_duration_s`: Maximum speech segment duration

Sources: [examples/cpp/silero-vad-onnx.cpp:306-327](), [examples/cpp_libtorch/silero_torch.h:32-47]()

### LibTorch-Specific Parameters

The LibTorch implementation supports additional features:

- `max_duration_merge_ms`: Maximum duration for merging adjacent segments (300ms default)
- `print_as_samples`: Output format control (samples vs. seconds)
- Batch processing mode (`USE_BATCH` compilation flag)
- GPU acceleration (`USE_GPU` compilation flag)

Sources: [examples/cpp_libtorch/silero_torch.cc:11-16](), [examples/cpp_libtorch/main.cc:22-27]()

## Build Configuration

### ONNX Runtime Build

The ONNX implementation requires ONNX Runtime libraries and follows a straightforward compilation process.

**Requirements:**
- GCC 12.2.0 or compatible
- ONNX Runtime 1.12.1 or later
- Standard C++11 support

**Build Command:**
```bash
g++ silero-vad-onnx.cpp \
  -I /path/to/onnxruntime/include/ \
  -L /path/to/onnxruntime/lib/ \
  -lonnxruntime \
  -Wl,-rpath,/path/to/onnxruntime/lib/ \
  -o vad_onnx
```

Sources: [examples/cpp/README.md:37-42]()

### LibTorch Build

The LibTorch implementation supports multiple compilation configurations with optional features.

**Requirements:**
- GCC 11.4.0 or later (GCC >= 5.1)
- LibTorch 1.13.0 or compatible
- C++14 standard support

**Build Configurations:**

| Configuration | Command Flags | Purpose |
|---------------|---------------|---------|
| CPU Only | `-ltorch -ltorch_cpu -lc10` | Standard CPU inference |
| GPU Enabled | `-ltorch -ltorch_cuda -ltorch_cpu -lc10 -DUSE_GPU` | CUDA acceleration |
| Batch Mode | `-DUSE_BATCH` | Batch processing optimization |

**Example Build Command:**
```bash
g++ main.cc silero_torch.cc \
  -I ./libtorch/include/ \
  -I ./libtorch/include/torch/csrc/api/include \
  -L ./libtorch/lib/ \
  -ltorch -ltorch_cpu -lc10 \
  -Wl,-rpath,./libtorch/lib/ \
  -o vad_libtorch \
  -std=c++14 -D_GLIBCXX_USE_CXX11_ABI=0
```

Sources: [examples/cpp_libtorch/README.md:24-37]()

## Usage Patterns

### ONNX Runtime Usage

The ONNX implementation follows a simple instantiate-process-extract pattern:

```cpp
// Model initialization
std::wstring model_path = L"model/silero_vad.onnx";
VadIterator vad(model_path);

// Audio processing
vad.process(input_wav);

// Result extraction
std::vector<timestamp_t> stamps = vad.get_speech_timestamps();
```

Sources: [examples/cpp/silero-vad-onnx.cpp:340-349]()

### LibTorch Usage

The LibTorch implementation provides more configuration options and processing modes:

```cpp
// Model and configuration
std::string model_path = "../../src/silero_vad/data/silero_vad.jit";
silero::VadIterator vad(model_path);
vad.threshold = 0.5;
vad.sample_rate = 16000;
vad.SetVariables();

// Processing
vad.SpeechProbs(input_wav);
std::vector<silero::SpeechSegment> speeches = vad.GetSpeechTimestamps();
```

Sources: [examples/cpp_libtorch/main.cc:18-40]()

## Performance Considerations

### ONNX Runtime Performance

The ONNX implementation prioritizes accuracy through context awareness:

- **Context Handling**: Maintains 64 samples of context between chunks for improved boundary detection
- **Threading**: Configurable inter-op and intra-op thread counts
- **Memory Management**: Efficient tensor reuse and state management

### LibTorch Performance

The LibTorch implementation offers multiple optimization strategies:

- **Batch Processing**: Process multiple chunks simultaneously for improved throughput
- **GPU Acceleration**: CUDA support for hardware acceleration
- **Speech Merging**: Post-processing to combine nearby speech segments
- **Memory Optimization**: Tensor reuse and efficient memory allocation

**Batch vs Individual Processing:**

| Mode | Throughput | Accuracy | Memory Usage |
|------|------------|----------|--------------|
| Individual | Standard | Highest | Lower |
| Batch | Higher | Good* | Higher |

*Note: Batch processing may have slightly different speech probabilities due to caching differences.

Sources: [examples/cpp_libtorch/README.md:3-6](), [examples/cpp/silero-vad-onnx.cpp:89-96]()

---

# Page: Java Integration

# Java Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/java-example/pom.xml](examples/java-example/pom.xml)
- [examples/java-example/src/main/java/org/example/App.java](examples/java-example/src/main/java/org/example/App.java)
- [examples/java-example/src/main/java/org/example/SlieroVadDetector.java](examples/java-example/src/main/java/org/example/SlieroVadDetector.java)
- [examples/java-example/src/main/java/org/example/SlieroVadOnnxModel.java](examples/java-example/src/main/java/org/example/SlieroVadOnnxModel.java)
- [examples/java-wav-file-example/src/main/java/org/example/App.java](examples/java-wav-file-example/src/main/java/org/example/App.java)
- [examples/java-wav-file-example/src/main/java/org/example/SileroSpeechSegment.java](examples/java-wav-file-example/src/main/java/org/example/SileroSpeechSegment.java)
- [examples/java-wav-file-example/src/main/java/org/example/SileroVadDetector.java](examples/java-wav-file-example/src/main/java/org/example/SileroVadDetector.java)
- [examples/java-wav-file-example/src/main/java/org/example/SileroVadOnnxModel.java](examples/java-wav-file-example/src/main/java/org/example/SileroVadOnnxModel.java)

</details>



This document explains how to integrate and use Silero-VAD in Java applications. The Java integration enables voice activity detection through ONNX Runtime, providing functionality to process both WAV files and real-time audio streams. For Python integration, see [Python Examples](#6.1), and for C++ integration, see [C++ Integration](#6.2).

## Architecture Overview

Silero-VAD's Java integration uses the ONNX format of the model, allowing the core voice detection capabilities to be accessed from Java applications. The integration consists of several key components that work together to provide speech detection functionality.

### Implementation Variants

The Java integration provides two distinct implementations optimized for different use cases:

#### File Processing Architecture

```mermaid
graph TD
    subgraph "WAV File Processing"
        App1["App.main()"]
        Detector1["SileroVadDetector"]
        Model1["SileroVadOnnxModel"] 
        Segment1["SileroSpeechSegment"]
        Method1["getSpeechSegmentList()"]
    end
    
    subgraph "External Dependencies"
        OnnxRuntime1["ai.onnxruntime.OrtSession"]
        VadModel1["silero_vad.onnx"]
        AudioAPI1["javax.sound.sampled.AudioInputStream"]
    end
    
    App1 --> Detector1
    Detector1 --> Method1
    Method1 --> Model1
    Detector1 --> Segment1
    Model1 --> OnnxRuntime1
    OnnxRuntime1 --> VadModel1
    Method1 --> AudioAPI1
```

#### Real-time Processing Architecture

```mermaid
graph TD
    subgraph "Real-time Audio Processing"
        App2["App.main()"]
        Detector2["SlieroVadDetector"]
        Model2["SlieroVadOnnxModel"]
        Method2["apply()"]
    end
    
    subgraph "External Dependencies"
        OnnxRuntime2["ai.onnxruntime.OrtSession"]
        VadModel2["silero_vad.onnx"]
        AudioAPI2["javax.sound.sampled.TargetDataLine"]
    end
    
    App2 --> Detector2
    Detector2 --> Method2
    Method2 --> Model2
    Model2 --> OnnxRuntime2
    OnnxRuntime2 --> VadModel2
    Method2 --> AudioAPI2
```

Sources: [examples/java-wav-file-example/src/main/java/org/example/App.java](), [examples/java-wav-file-example/src/main/java/org/example/SileroVadDetector.java](), [examples/java-wav-file-example/src/main/java/org/example/SileroVadOnnxModel.java](), [examples/java-wav-file-example/src/main/java/org/example/SileroSpeechSegment.java](), [examples/java-example/src/main/java/org/example/App.java](), [examples/java-example/src/main/java/org/example/SlieroVadDetector.java](), [examples/java-example/src/main/java/org/example/SlieroVadOnnxModel.java]()

## Requirements and Setup

To use Silero-VAD in Java applications, you need:

1. Java JDK 8 or higher
2. ONNX Runtime for Java
3. Silero-VAD ONNX model file

Add the ONNX Runtime dependency to your Maven project:

```xml
<dependency>
  <groupId>com.microsoft.onnxruntime</groupId>
  <artifactId>onnxruntime</artifactId>
  <version>1.16.0-rc1</version>
</dependency>
```

Sources: [examples/java-example/pom.xml:17-29]()

## Core Components

### ONNX Model Wrappers

Both implementations provide ONNX model wrapper classes with different state management approaches:

#### File Processing Model (`SileroVadOnnxModel`)

```mermaid
classDiagram
    class SileroVadOnnxModel {
        -OrtSession session
        -float[][][] state
        -float[][] context
        -int lastSr
        -int lastBatchSize
        +SileroVadOnnxModel(String modelPath)
        +void resetStates()
        +void close()
        +float[] call(float[][] x, int sr)
        -ValidationResult validateInput(float[][] x, int sr)
        -float[][] concatenate(float[][] a, float[][] b)
        -float[][] getLastColumns(float[][] array, int contextSize)
    }
```

State management uses `state` tensor and `context` buffer for processing sequential audio chunks in files.

#### Real-time Processing Model (`SlieroVadOnnxModel`)

```mermaid
classDiagram
    class SlieroVadOnnxModel {
        -OrtSession session
        -float[][][] h
        -float[][][] c
        -int lastSr  
        -int lastBatchSize
        +SlieroVadOnnxModel(String modelPath)
        +void resetStates()
        +void close()
        +float[] call(float[][] x, int sr)
        -ValidationResult validateInput(float[][] x, int sr)
    }
```

State management uses LSTM hidden states (`h`, `c`) for continuous streaming audio processing.

Sources: [examples/java-wav-file-example/src/main/java/org/example/SileroVadOnnxModel.java:12-50](), [examples/java-example/src/main/java/org/example/SlieroVadOnnxModel.java:12-50]()

### Detection Logic Classes

#### File Processing Detector (`SileroVadDetector`)

Processes complete WAV files and returns all speech segments at once:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `getSpeechSegmentList(File wavFile)` | Process entire WAV file | `List<SileroSpeechSegment>` |
| `calculateProb(List<Float> speechProbList)` | Convert probabilities to segments | `List<SileroSpeechSegment>` |
| `reset()` | Reset model state | void |

Sources: [examples/java-wav-file-example/src/main/java/org/example/SileroVadDetector.java:29-68]()

#### Real-time Detector (`SlieroVadDetector`)

Processes audio chunks incrementally and returns speech events:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `apply(byte[] data, boolean returnSeconds)` | Process audio chunk | `Map<String, Double>` |
| `reset()` | Reset detector state | void |
| `close()` | Release resources | void |

Returns maps with keys `"start"` or `"end"` containing timestamps when speech begins or ends.

Sources: [examples/java-example/src/main/java/org/example/SlieroVadDetector.java:32-61]()

### Data Structures

#### SileroSpeechSegment

Used by file processing implementation to represent complete speech segments:

```mermaid
classDiagram
    class SileroSpeechSegment {
        -Integer startOffset
        -Integer endOffset  
        -Float startSecond
        -Float endSecond
        +getStartOffset() Integer
        +getEndOffset() Integer
        +getStartSecond() Float
        +getEndSecond() Float
        +setStartOffset(Integer)
        +setEndOffset(Integer)
        +setStartSecond(Float)
        +setEndSecond(Float)
    }
```

Sources: [examples/java-wav-file-example/src/main/java/org/example/SileroSpeechSegment.java]()

## Usage Examples

### File Processing Example

Complete WAV file processing with batch speech segment detection:

#### Processing Flow

```mermaid
sequenceDiagram
    participant App
    participant SileroVadDetector  
    participant AudioInputStream
    participant SileroVadOnnxModel
    
    App->>SileroVadDetector: new SileroVadDetector(modelPath, threshold, samplingRate, ...)
    App->>SileroVadDetector: getSpeechSegmentList(wavFile)
    SileroVadDetector->>SileroVadDetector: reset()
    SileroVadDetector->>AudioInputStream: AudioSystem.getAudioInputStream(wavFile)
    
    loop Process audio chunks
        SileroVadDetector->>AudioInputStream: read(data)
        SileroVadDetector->>SileroVadDetector: Convert bytes to float[]
        SileroVadDetector->>SileroVadOnnxModel: call(audioData, samplingRate)
        SileroVadOnnxModel-->>SileroVadDetector: speechProb
        SileroVadDetector->>SileroVadDetector: speechProbList.add(speechProb)
    end
    
    SileroVadDetector->>SileroVadDetector: calculateProb(speechProbList)
    SileroVadDetector->>SileroVadDetector: mergeListAndCalculateSecond()
    SileroVadDetector-->>App: List<SileroSpeechSegment>
```

#### Configuration Parameters

| Parameter | Type | Purpose | Example Value |
|-----------|------|---------|---------------|
| `threshold` | float | Speech detection threshold | 0.5f |
| `samplingRate` | int | Audio sample rate (8000/16000) | 16000 |
| `minSpeechDurationMs` | int | Minimum speech segment length | 250 |
| `maxSpeechDurationSeconds` | float | Maximum speech segment length | Float.POSITIVE_INFINITY |
| `minSilenceDurationMs` | int | Minimum silence to split segments | 100 |
| `speechPadMs` | int | Padding around speech segments | 30 |

Sources: [examples/java-wav-file-example/src/main/java/org/example/App.java:9-16](), [examples/java-wav-file-example/src/main/java/org/example/SileroVadDetector.java:29-61]()

### Real-time Processing Example

Continuous microphone input processing with streaming speech detection:

#### Processing Flow

```mermaid
sequenceDiagram
    participant App
    participant TargetDataLine
    participant SlieroVadDetector
    participant SlieroVadOnnxModel
    
    App->>SlieroVadDetector: new SlieroVadDetector(modelPath, startThreshold, endThreshold, ...)
    App->>TargetDataLine: AudioSystem.getLine(info)
    App->>TargetDataLine: open(format), start()
    
    loop Continuous processing
        App->>TargetDataLine: read(data)
        App->>SlieroVadDetector: apply(data, returnSeconds=true)
        SlieroVadDetector->>SlieroVadDetector: Convert bytes to float[]
        SlieroVadDetector->>SlieroVadOnnxModel: call(audioData, samplingRate)
        SlieroVadOnnxModel-->>SlieroVadDetector: speechProb
        
        alt speechProb >= startThreshold && !triggered
            SlieroVadDetector-->>App: {"start": timestamp}
        else speechProb < endThreshold && triggered
            SlieroVadDetector-->>App: {"end": timestamp}
        else
            SlieroVadDetector-->>App: {} (empty map)
        end
    end
```

#### State Management

The real-time detector maintains internal state across audio chunks:

| State Variable | Type | Purpose |
|----------------|------|---------|
| `triggered` | boolean | Whether currently detecting speech |
| `tempEnd` | int | Temporary end sample for silence detection |
| `currentSample` | int | Running total of processed samples |

Sources: [examples/java-example/src/main/java/org/example/App.java:17-69](), [examples/java-example/src/main/java/org/example/SlieroVadDetector.java:63-139]()

## Implementation Details

### Implementation Comparison

The Java integration provides two distinct implementations optimized for different use cases:

| Feature | File Processing | Real-time Processing |
|---------|----------------|---------------------|
| **Classes** | `SileroVadDetector`, `SileroVadOnnxModel` | `SlieroVadDetector`, `SlieroVadOnnxModel` |
| **Input** | WAV files via `AudioInputStream` | Live audio via `TargetDataLine` |
| **Processing** | Batch - entire file at once | Streaming - chunk by chunk |
| **Output** | `List<SileroSpeechSegment>` | `Map<String, Double>` with start/end events |
| **State Management** | `state`/`context` tensors | LSTM `h`/`c` hidden states |
| **Thresholds** | Single `threshold` parameter | Separate `startThreshold`/`endThreshold` |
| **Buffer Size** | Fixed window (256/512 samples) | Configurable `WINDOW_SIZE_SAMPLES` |
| **Use Case** | Offline analysis of audio files | Real-time voice activity monitoring |

#### Audio Format Requirements

Both implementations share common audio format constraints:

| Parameter | Supported Values | Notes |
|-----------|-----------------|-------|
| Sample Rate | 8000Hz, 16000Hz | Higher rates downsampled if multiple of 16000 |
| Channels | 1 (mono) | Stereo not supported |
| Bit Depth | 16-bit PCM | Standard PCM encoding |
| Window Size | 256 samples (8kHz), 512 samples (16kHz) | Fixed based on sample rate |

Sources: [examples/java-wav-file-example/src/main/java/org/example/SileroVadDetector.java:74-105](), [examples/java-example/src/main/java/org/example/SlieroVadDetector.java:63-139](), [examples/java-wav-file-example/src/main/java/org/example/SileroVadOnnxModel.java:104-116]()

### ONNX Runtime Configuration

Both implementations use identical ONNX Runtime session configuration:

```java
OrtSession.SessionOptions opts = new OrtSession.SessionOptions();
opts.setInterOpNumThreads(1);  // Parallel ops between graph nodes
opts.setIntraOpNumThreads(1);  // Parallel execution within ops
opts.addCPU(true);             // Enable CPU optimizations
```

These settings provide deterministic single-threaded execution optimized for real-time performance.

Sources: [examples/java-wav-file-example/src/main/java/org/example/SileroVadOnnxModel.java:28-36](), [examples/java-example/src/main/java/org/example/SlieroVadOnnxModel.java:28-36]()

### Model Input Validation

Both implementations include comprehensive input validation through `validateInput()`:

#### Sample Rate Processing

```mermaid
flowchart TD
    Input["Audio input<br>(x, sr)"] --> Check1{"sr == 8000 or 16000?"}
    Check1 -->|Yes| Check2{"Audio length OK?"}
    Check1 -->|No| Downsample{"sr % 16000 == 0?"}
    Downsample -->|Yes| Reduce["Downsample by<br>step = sr/16000"]
    Downsample -->|No| Error1["IllegalArgumentException<br>Unsupported sample rate"]
    Reduce --> Check2
    Check2 -->|Yes| Validate["Return ValidationResult"]
    Check2 -->|No| Error2["IllegalArgumentException<br>Input audio too short"]
```

#### Window Size Requirements

| Sample Rate | Window Size | Context Size | Model Input Format |
|-------------|-------------|--------------|-------------------|
| 8000Hz | 256 samples | 32 samples | `float[batch][256]` |
| 16000Hz | 512 samples | 64 samples | `float[batch][512]` |

Sources: [examples/java-wav-file-example/src/main/java/org/example/SileroVadOnnxModel.java:73-115](), [examples/java-wav-file-example/src/main/java/org/example/SileroVadOnnxModel.java:159-166]()

## Best Practices

1. **Resource Management**: Always close resources (OnnxTensor, OrtSession) to prevent memory leaks
2. **Error Handling**: Implement proper error handling for model loading and inference
3. **Parameter Tuning**: Adjust detection thresholds and timing parameters for your specific use case
4. **Buffer Sizing**: Use appropriate buffer sizes to balance latency and accuracy
5. **State Management**: Call `resetStates()` when starting with new audio streams

## Troubleshooting

Common issues and solutions:

| Issue | Solution |
|-------|----------|
| Model not found | Verify the ONNX model path is correct |
| Unsupported sample rate | Use 8kHz or 16kHz (or downsample higher rates) |
| Audio input too short | Ensure input chunks meet minimum size requirements |
| OutOfMemoryError | Close resources properly and check for memory leaks |
| Poor detection accuracy | Adjust threshold parameters and speech/silence durations |

Sources: [examples/java-wav-file-example/src/main/java/org/example/SileroVadOnnxModel.java:104-111](), [examples/java-wav-file-example/src/main/java/org/example/SileroVadDetector.java:43-45]()

## Performance Considerations

1. The model processes audio in chunks, with the chunk size affecting both latency and accuracy
2. For real-time applications, balance buffer size with processing latency requirements
3. ONNX Runtime CPU optimization settings can affect performance on different hardware
4. Memory usage increases with longer audio files when processing in batch mode

---

# Page: Go Integration

# Go Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/go/README.md](examples/go/README.md)
- [examples/go/cmd/main.go](examples/go/cmd/main.go)
- [examples/go/go.mod](examples/go/go.mod)
- [examples/go/go.sum](examples/go/go.sum)

</details>



This document covers the Go language integration for silero-vad, including architecture, dependencies, and usage patterns for voice activity detection in Go applications. The Go integration leverages ONNX Runtime through CGO bindings to provide native performance while maintaining Go's simplicity and concurrency features.

For Python-specific examples and core functionality, see [Python Examples](#6.1). For other native language integrations using ONNX Runtime, see [C++ Integration](#6.2) and [C# Integration](#6.5).

## Architecture Overview

The Go integration follows a layered architecture that bridges Go application code with the native ONNX Runtime through external bindings.

### Go Integration Architecture

```mermaid
graph TB
    subgraph "Go Application Layer"
        A["main.go"]
        B["speech.Detector"]
        C["DetectorConfig"]
    end
    
    subgraph "Go Audio Processing"
        D["wav.NewDecoder"]
        E["PCMBuffer"]
        F["AsFloat32Buffer"]
    end
    
    subgraph "External Go Library"
        G["github.com/streamer45/silero-vad-go"]
        H["speech.NewDetector"]
        I["Detect method"]
    end
    
    subgraph "Native Runtime"
        J["ONNX Runtime (CGO)"]
        K["silero_vad.onnx"]
    end
    
    A --> B
    A --> C
    A --> D
    D --> E
    E --> F
    B --> H
    C --> H
    H --> G
    I --> G
    G --> J
    J --> K
    F --> I
```

Sources: [examples/go/cmd/main.go:1-64](), [examples/go/go.mod:1-14]()

### Dependency Structure

The Go implementation relies on several key dependencies that handle different aspects of the VAD pipeline:

| Component | Package | Purpose |
|-----------|---------|---------|
| VAD Engine | `github.com/streamer45/silero-vad-go` | Main VAD functionality and ONNX bindings |
| Audio Decoding | `github.com/go-audio/wav` | WAV file parsing and PCM extraction |
| Audio Buffers | `github.com/go-audio/audio` | Audio buffer management (indirect dependency) |
| Audio Format | `github.com/go-audio/riff` | RIFF format support (indirect dependency) |

Sources: [examples/go/go.mod:5-13](), [examples/go/go.sum:1-18]()

## Data Flow Pipeline

The Go integration processes audio through a straightforward pipeline from file input to speech segment detection.

### Audio Processing Data Flow

```mermaid
flowchart LR
    subgraph "Input Processing"
        A["os.Args[1]<br/>WAV file path"]
        B["os.Open"]
        C["wav.NewDecoder"]
        D["dec.IsValidFile"]
    end
    
    subgraph "Audio Extraction"
        E["dec.FullPCMBuffer"]
        F["buf.AsFloat32Buffer"]
        G["pcmBuf.Data<br/>[]float32"]
    end
    
    subgraph "VAD Processing"
        H["speech.NewDetector"]
        I["DetectorConfig"]
        J["sd.Detect"]
        K["[]SpeechSegment"]
    end
    
    subgraph "Output Processing"
        L["SpeechStartAt"]
        M["SpeechEndAt"]
        N["log.Printf"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    
    I --> H
    H --> J
    G --> J
    J --> K
    
    K --> L
    K --> M
    L --> N
    M --> N
```

Sources: [examples/go/cmd/main.go:24-63]()

## Key Components

### Speech Detector Configuration

The `DetectorConfig` struct provides comprehensive configuration options for the VAD system:

```go
DetectorConfig{
    ModelPath:            "../../src/silero_vad/data/silero_vad.onnx",
    SampleRate:           16000,
    Threshold:            0.5,
    MinSilenceDurationMs: 100,
    SpeechPadMs:          30,
}
```

| Parameter | Type | Purpose |
|-----------|------|---------|
| `ModelPath` | string | Path to the ONNX model file |
| `SampleRate` | int | Audio sample rate in Hz |
| `Threshold` | float64 | VAD sensitivity threshold (0.0-1.0) |
| `MinSilenceDurationMs` | int | Minimum silence duration to end speech segment |
| `SpeechPadMs` | int | Padding around detected speech segments |

Sources: [examples/go/cmd/main.go:13-19]()

### Detector Lifecycle

The Go implementation follows a clear lifecycle pattern for the speech detector:

1. **Initialization**: `speech.NewDetector()` creates detector instance
2. **Processing**: `sd.Detect()` processes audio data
3. **Cleanup**: `sd.Destroy()` releases native resources

This pattern ensures proper resource management, particularly important when dealing with native ONNX Runtime resources through CGO.

Sources: [examples/go/cmd/main.go:13-22](), [examples/go/cmd/main.go:59-62]()

### Audio Processing Pipeline

The audio processing follows the go-audio library conventions:

1. **File Opening**: Standard Go file operations
2. **WAV Decoding**: `wav.NewDecoder` for format parsing
3. **Validation**: `dec.IsValidFile()` ensures valid WAV format
4. **Buffer Extraction**: `dec.FullPCMBuffer()` gets raw audio data
5. **Format Conversion**: `AsFloat32Buffer()` converts to required format

Sources: [examples/go/cmd/main.go:28-46]()

## Speech Segment Results

The detection process returns structured speech segment information:

### SpeechSegment Structure

Each detected speech segment contains timing information:

- `SpeechStartAt`: Start time of speech segment in seconds
- `SpeechEndAt`: End time of speech segment in seconds (0 if ongoing)

The example implementation iterates through segments and logs timing information for analysis.

Sources: [examples/go/cmd/main.go:52-57]()

## Setup Requirements

### System Dependencies

The Go integration requires several system-level components:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Go | >= 1.21 | Go runtime and compiler |
| ONNX Runtime | Latest | Native inference engine |
| CGO | Enabled | C library binding support |

### Runtime Configuration

The implementation expects:
- ONNX Runtime libraries in system library path
- ONNX Runtime C headers accessible for compilation
- Valid ONNX model file at specified path

Sources: [examples/go/README.md:5-18](), [examples/go/go.mod:3]()

## Usage Pattern

### Basic File Processing

The standard usage pattern processes a single WAV file:

```bash
go run ./cmd/main.go test.wav
```

The application expects exactly one command-line argument containing the path to a WAV audio file for processing.

Sources: [examples/go/README.md:12-14](), [examples/go/cmd/main.go:24-26]()

### Error Handling

The implementation includes comprehensive error handling for common failure scenarios:

- Invalid command-line arguments
- File access errors
- Invalid WAV file format
- PCM buffer extraction failures
- VAD detection errors
- Resource cleanup failures

Sources: [examples/go/cmd/main.go:20-21](), [examples/go/cmd/main.go:29-31](), [examples/go/cmd/main.go:36-38](), [examples/go/cmd/main.go:40-42](), [examples/go/cmd/main.go:47-50](), [examples/go/cmd/main.go:59-62]()

## Integration Considerations

### Memory Management

The Go integration requires explicit resource management due to CGO interaction with native ONNX Runtime. The `sd.Destroy()` method must be called to prevent memory leaks.

### Concurrency

While the example shows sequential processing, the underlying Go architecture supports concurrent processing of multiple audio files, though each detector instance should be used from a single goroutine.

### Performance

The implementation leverages native ONNX Runtime performance while maintaining Go's ease of use. Audio processing occurs in memory without intermediate file operations.

Sources: [examples/go/cmd/main.go:59-62](), [examples/go/cmd/main.go:47-50]()

---

# Page: C# Integration

# C# Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/csharp/Program.cs](examples/csharp/Program.cs)
- [examples/csharp/SileroSpeechSegment.cs](examples/csharp/SileroSpeechSegment.cs)
- [examples/csharp/SileroVadDetector.cs](examples/csharp/SileroVadDetector.cs)
- [examples/csharp/SileroVadOnnxModel.cs](examples/csharp/SileroVadOnnxModel.cs)
- [examples/csharp/VadDotNet.csproj](examples/csharp/VadDotNet.csproj)
- [examples/csharp/resources/put_model_here.txt](examples/csharp/resources/put_model_here.txt)

</details>



This document covers the C# implementation of Silero VAD using ONNX Runtime for .NET applications. The C# integration provides a complete voice activity detection solution that can process audio files and detect speech segments with configurable parameters.

For Python usage examples, see [Python Examples](#6.1). For other cross-platform implementations, see [Language Integrations](#6).

## Architecture Overview

The C# implementation follows a layered architecture that separates model inference, audio processing, and speech segment detection logic:

```mermaid
graph TB
    subgraph "Application Layer"
        A[Program] --> B["SileroVadDetector"]
    end
    
    subgraph "Detection Layer"
        B --> C["SileroVadOnnxModel"]
        B --> D["SileroSpeechSegment"]
    end
    
    subgraph "Runtime Layer"
        C --> E["Microsoft.ML.OnnxRuntime"]
        B --> F["NAudio.Wave"]
    end
    
    subgraph "Model Assets"
        G["silero_vad.onnx"]
        H["AudioFileReader"]
    end
    
    E --> G
    F --> H
    
    style A fill:#e1f5fe
    style B fill:#f3e5f5
    style C fill:#fff3e0
    style D fill:#c8e6c9
```

**Architecture Diagram: C# Implementation Structure**

Sources: [examples/csharp/Program.cs:1-36](), [examples/csharp/SileroVadDetector.cs:1-250](), [examples/csharp/SileroVadOnnxModel.cs:1-221](), [examples/csharp/VadDotNet.csproj:1-26]()

## Key Components

### SileroVadDetector Class

The `SileroVadDetector` class is the main interface for voice activity detection, providing configurable parameters for speech detection:

| Parameter | Type | Description |
|-----------|------|-------------|
| `onnxModelPath` | string | Path to the ONNX model file |
| `threshold` | float | Speech detection threshold (default: 0.5) |
| `samplingRate` | int | Audio sampling rate (8000 or 16000 Hz) |
| `minSpeechDurationMs` | int | Minimum speech duration in milliseconds |
| `maxSpeechDurationSeconds` | float | Maximum speech duration in seconds |
| `minSilenceDurationMs` | int | Minimum silence duration between segments |
| `speechPadMs` | int | Padding added to speech segments |

Sources: [examples/csharp/SileroVadDetector.cs:25-45]()

### SileroVadOnnxModel Class

The `SileroVadOnnxModel` class handles ONNX Runtime inference and model state management:

```mermaid
graph TD
    A["SileroVadOnnxModel"] --> B["InferenceSession"]
    A --> C["ValidateInput()"]
    A --> D["Call()"]
    A --> E["ResetStates()"]
    
    B --> F["Microsoft.ML.OnnxRuntime"]
    C --> G["Sample Rate Validation"]
    C --> H["Audio Length Validation"]
    D --> I["Model Inference"]
    E --> J["State Reset"]
    
    style A fill:#f3e5f5
    style B fill:#fff3e0
    style D fill:#c8e6c9
```

**Model Inference Flow Diagram**

Sources: [examples/csharp/SileroVadOnnxModel.cs:10-46](), [examples/csharp/SileroVadOnnxModel.cs:148-219]()

### SileroSpeechSegment Class

The `SileroSpeechSegment` class represents detected speech segments with both sample offsets and time information:

```csharp
public class SileroSpeechSegment
{
    public int? StartOffset { get; set; }
    public int? EndOffset { get; set; }
    public float? StartSecond { get; set; }
    public float? EndSecond { get; set; }
}
```

Sources: [examples/csharp/SileroSpeechSegment.cs:3-21]()

## Project Setup

### Dependencies

The C# implementation requires the following NuGet packages:

| Package | Version | Purpose |
|---------|---------|---------|
| Microsoft.ML.OnnxRuntime | 1.18.1 | ONNX model inference |
| NAudio | 2.2.1 | Audio file processing |

Sources: [examples/csharp/VadDotNet.csproj:10-13]()

### Project Configuration

The project targets .NET 8.0 and includes resource file management:

- Target Framework: `net8.0`
- Output Type: Console application
- Resources folder: `resources/` for model and audio files
- Resource copying: `PreserveNewest` to output directory

Sources: [examples/csharp/VadDotNet.csproj:3-24]()

## Processing Pipeline

The speech detection process follows this data flow:

```mermaid
flowchart TD
    A["Audio File Input"] --> B["AudioFileReader"]
    B --> C["Window-based Processing"]
    C --> D["SileroVadOnnxModel.Call()"]
    D --> E["Speech Probability List"]
    E --> F["CalculateProb()"]
    F --> G["Segment Detection Logic"]
    G --> H["MergeListAndCalculateSecond()"]
    H --> I["Final Speech Segments"]
    
    subgraph "Configuration Parameters"
        J["threshold = 0.5f"]
        K["windowSizeSample = 512"]
        L["minSpeechSamples"]
        M["speechPadSamples"]
    end
    
    J --> F
    K --> C
    L --> G
    M --> H
    
    style A fill:#e1f5fe
    style I fill:#c8e6c9
    style F fill:#f3e5f5
```

**Speech Detection Pipeline Diagram**

Sources: [examples/csharp/SileroVadDetector.cs:52-70](), [examples/csharp/SileroVadDetector.cs:72-201]()

## Usage Example

The main program demonstrates typical usage with configurable parameters:

```csharp
// Configuration constants
private const string MODEL_PATH = "./resources/silero_vad.onnx";
private const string EXAMPLE_WAV_FILE = "./resources/example.wav";
private const int SAMPLE_RATE = 16000;
private const float THRESHOLD = 0.5f;
private const int MIN_SPEECH_DURATION_MS = 250;
private const int MIN_SILENCE_DURATION_MS = 100;
private const int SPEECH_PAD_MS = 30;
```

The detection process involves:
1. Creating a `SileroVadDetector` instance with configuration parameters
2. Calling `GetSpeechSegmentList()` with an audio file
3. Processing the returned `SileroSpeechSegment` list

Sources: [examples/csharp/Program.cs:8-32]()

## Model State Management

The ONNX model maintains internal state for continuous processing:

### State Structure

- `state`: 3D float array `[2][1][128]` for model internal state
- `context`: 2D float array for audio context window
- `lastSr`: Last used sampling rate
- `lastBatchSize`: Last processed batch size

### State Reset Conditions

The model automatically resets state when:
- Sampling rate changes
- Batch size changes  
- First call after initialization
- Manual `ResetStates()` call

Sources: [examples/csharp/SileroVadOnnxModel.cs:30-40](), [examples/csharp/SileroVadOnnxModel.cs:163-174]()

## Audio Processing Details

### Supported Sample Rates

The implementation supports two sample rates with corresponding window sizes:

| Sample Rate | Window Size | Context Size |
|-------------|-------------|--------------|
| 8000 Hz | 256 samples | 32 samples |
| 16000 Hz | 512 samples | 64 samples |

### Input Validation

The `ValidateInput()` method performs:
- Sample rate validation against supported rates
- Audio length validation (minimum duration check)
- Automatic downsampling for multiples of 16000 Hz
- Dimension validation for audio arrays

Sources: [examples/csharp/SileroVadOnnxModel.cs:59-103](), [examples/csharp/SileroVadDetector.cs:29-32]()

## Resource Requirements

### Model Files

The implementation expects these files in the `resources/` directory:
- `silero_vad.onnx`: The ONNX model file
- `example.wav`: Sample audio file for testing

### Memory Management

The `SileroVadOnnxModel` implements `IDisposable` for proper resource cleanup of the ONNX Runtime session.

Sources: [examples/csharp/resources/put_model_here.txt:1-2](), [examples/csharp/SileroVadOnnxModel.cs:42-45]()

---

# Page: Rust Integration

# Rust Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rust-example/src/silero.rs](examples/rust-example/src/silero.rs)
- [examples/rust-example/src/vad_iter.rs](examples/rust-example/src/vad_iter.rs)

</details>



This document covers the Rust implementation of silero-vad, providing high-performance voice activity detection capabilities for Rust applications. The Rust integration uses ONNX Runtime for cross-platform model inference and implements both batch and streaming VAD functionality.

For Python-based VAD processing, see [Core Functions](#4.1). For C++ integration alternatives, see [C++ Integration](#6.2).

## Architecture Overview

The Rust implementation follows a two-layer architecture similar to the Python reference implementation, with a low-level model wrapper and a high-level streaming processor.

**Rust Integration System Architecture**

```mermaid
graph TB
    subgraph "Model Layer"
        A[Silero] --> B["ort::Session"]
        A --> C["ndarray::ArrayD<f32>"]
        A --> D["sample_rate: Array<i64>"]
    end
    
    subgraph "Processing Layer" 
        E[VadIter] --> A
        E --> F[Params]
        E --> G[State]
    end
    
    subgraph "External Dependencies"
        H["ort crate"] --> B
        I["ndarray crate"] --> C
        J["silero_vad.onnx"] --> B
    end
    
    subgraph "Audio Pipeline"
        K["&[i16] samples"] --> E
        E --> L["Vec<TimeStamp>"]
        A --> M["f32 speech_prob"]
    end
    
    F --> N["frame_size_samples"]
    F --> O["threshold"]
    F --> P["min_speech_samples"]
    
    G --> Q["current_sample"]
    G --> R["triggered: bool"]
    G --> S["speeches: Vec<TimeStamp>"]
```

**Sources:** [examples/rust-example/src/silero.rs:5-54](), [examples/rust-example/src/vad_iter.rs:4-33]()

## Core Components

### Silero Model Wrapper

The `Silero` struct provides the foundational model interface, wrapping ONNX Runtime for efficient inference operations.

| Component | Type | Purpose |
|-----------|------|---------|
| `session` | `ort::Session` | ONNX Runtime session for model inference |
| `sample_rate` | `ArrayBase<OwnedRepr<i64>, Dim<[usize; 1]>>` | Model input parameter for sample rate |
| `state` | `ArrayBase<OwnedRepr<f32>, Dim<IxDynImpl>>` | Internal model state for streaming processing |

**Key Methods:**

- `new(sample_rate, model_path)` - Initializes ONNX session and state tensors
- `reset()` - Resets internal state to zeros for new audio stream
- `calc_level(audio_frame)` - Processes audio frame and returns speech probability

The implementation handles tensor operations using `ndarray` and converts i16 audio samples to normalized f32 values for model input.

**Sources:** [examples/rust-example/src/silero.rs:12-54]()

### VadIter Streaming Processor

The `VadIter` struct implements streaming voice activity detection with configurable parameters and stateful processing.

**VadIter State Management**

```mermaid
stateDiagram-v2
    [*] --> Silence
    Silence --> Speaking: "speech_prob > threshold"
    Speaking --> Silence: "silence duration > min_silence_samples"
    Speaking --> MaxSpeech: "speech duration > max_speech_samples"
    MaxSpeech --> Speaking: "next_start available"
    MaxSpeech --> Silence: "no next_start"
    Speaking --> [*]: "audio stream end"
    MaxSpeech --> [*]: "audio stream end"
    
    note right of Speaking
        current_speech.start set
        triggered = true
    end note
    
    note right of Silence
        triggered = false
        temp_end tracking
    end note
```

**Core Processing Parameters:**

| Parameter | Purpose | Derived From |
|-----------|---------|--------------|
| `frame_size_samples` | Audio chunk size in samples | `frame_size * sr_per_ms` |
| `min_speech_samples` | Minimum speech duration threshold | `sr_per_ms * min_speech_duration_ms` |
| `speech_pad_samples` | Padding around speech segments | `sr_per_ms * speech_pad_ms` |
| `max_speech_samples` | Maximum continuous speech length | `sample_rate * max_speech_duration_s` |

**Sources:** [examples/rust-example/src/vad_iter.rs:42-96](), [examples/rust-example/src/vad_iter.rs:98-223]()

## Processing Pipeline

The Rust implementation processes audio through a frame-based pipeline with continuous state management.

**Audio Processing Flow**

```mermaid
flowchart TD
    A["process(&[i16] samples)"] --> B["reset_states()"]
    B --> C["chunks_exact(frame_size_samples)"]
    C --> D["silero.calc_level(audio_frame)"]
    D --> E["state.update(params, speech_prob)"]
    E --> F{"speech_prob > threshold?"}
    
    F -->|Yes| G["Set triggered = true"]
    F -->|No| H{"triggered && silence_duration > min?"}
    
    G --> I["Update current_speech.start"]
    H -->|Yes| J["Set current_speech.end"]
    H -->|No| K["Continue tracking"]
    
    I --> L["Check max_speech_samples"]
    J --> M["Push to speeches Vec"]
    K --> N["Update temp_end"]
    
    L -->|Exceeded| O["Force speech end"]
    M --> P["Reset triggered state"]
    N --> Q["Track silence duration"]
    
    O --> M
    P --> R["Continue processing"]
    Q --> R
    R --> S["check_for_last_speech()"]
```

**State Update Logic:**

The `State::update` method implements the core VAD logic with multiple conditions:

1. **Speech Detection**: When `speech_prob > threshold`, sets `triggered = true` and records speech start
2. **Silence Tracking**: Uses `temp_end` to track potential speech endings
3. **Duration Limits**: Enforces `max_speech_samples` to prevent excessively long segments
4. **Minimum Requirements**: Applies `min_speech_samples` filter before adding to results

**Sources:** [examples/rust-example/src/vad_iter.rs:20-32](), [examples/rust-example/src/vad_iter.rs:114-188]()

## Implementation Details

### Memory Management

The Rust implementation uses several strategies for efficient memory handling:

- **Zero-Copy Processing**: Audio frames are processed in-place where possible
- **State Reuse**: Model state tensors are reused across inference calls via `std::mem::take`
- **Chunk Processing**: Uses `chunks_exact` for predictable memory allocation patterns

### Error Handling

The implementation uses `Result<T, ort::Error>` for all fallible operations, primarily around ONNX Runtime calls. The `process` method propagates errors from `calc_level` while maintaining internal state consistency.

### Type Safety

Strong typing is used throughout:
- Audio samples are explicitly `&[i16]` to match typical audio formats
- Speech probabilities are `f32` for numerical precision
- Sample counts use `usize` for memory-safe indexing
- Timestamps use `i64` to handle large audio files

**Sources:** [examples/rust-example/src/vad_iter.rs:20-28](), [examples/rust-example/src/silero.rs:31-53]()

## Integration Patterns

### Basic Usage Pattern

```rust
// Initialize model and iterator
let silero = Silero::new(sample_rate, model_path)?;
let params = VadParams::default();
let mut vad_iter = VadIter::new(silero, params);

// Process audio samples
vad_iter.process(&audio_samples)?;

// Extract speech timestamps
let speeches = vad_iter.speeches();
```

### Performance Characteristics

The Rust implementation provides several performance advantages:

- **Zero-Allocation Processing**: Frame processing avoids dynamic allocations
- **Batch Tensor Operations**: Uses `ndarray` for efficient tensor manipulations  
- **Native ONNX Runtime**: Direct bindings without Python overhead
- **Memory Safety**: Compile-time guarantees prevent common audio processing bugs

### Dependencies

| Crate | Purpose | Version Requirement |
|-------|---------|-------------------|
| `ort` | ONNX Runtime bindings | Latest stable |
| `ndarray` | N-dimensional arrays | Compatible with ort |
| `std` | Standard library collections | Built-in |

The implementation follows Rust idioms with owned data structures and explicit error handling, making it suitable for both embedded and server applications requiring high-performance VAD processing.

**Sources:** [examples/rust-example/src/silero.rs:1-4](), [examples/rust-example/src/vad_iter.rs:1-2]()

---

# Page: Haskell Integration

# Haskell Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/haskell/README.md](examples/haskell/README.md)
- [examples/haskell/app/Main.hs](examples/haskell/app/Main.hs)
- [examples/haskell/example.cabal](examples/haskell/example.cabal)
- [examples/haskell/package.yaml](examples/haskell/package.yaml)
- [examples/haskell/stack.yaml](examples/haskell/stack.yaml)
- [examples/haskell/stack.yaml.lock](examples/haskell/stack.yaml.lock)

</details>



## Purpose and Scope

This document covers the Haskell integration for silero-vad, which provides voice activity detection capabilities through a dedicated Haskell package. The integration allows Haskell applications to perform speech detection on audio files using the same underlying models as the core Python implementation.

For real-time streaming applications, see [VADIterator for Streaming](#5.1). For other language integrations, see the parent section [Language Integrations](#6).

## Overview

The Haskell integration is implemented as a separate package called `silero-vad` published on Hackage. Unlike other language bindings that directly use ONNX models, the Haskell implementation provides a native functional programming interface for voice activity detection.

## Haskell Package Architecture

```mermaid
graph TB
    subgraph "External Dependencies"
        A["WAVE"]
        B["vector"] 
        C["base"]
    end
    
    subgraph "silero-vad Package"
        D["Silero module"]
        E["withModel function"]
        F["defaultVad function"]
        G["detectSegments function"]
        H["VadConfig type"]
    end
    
    subgraph "Example Application"
        I["Main.hs"]
        J["getWAVEFile"]
        K["Vector.fromList"]
        L["sampleToDouble"]
    end
    
    A --> I
    B --> I
    B --> K
    C --> D
    D --> E
    D --> F
    D --> G
    D --> H
    E --> I
    F --> I
    G --> I
    J --> I
    K --> I
    L --> I
```

**Sources:** [examples/haskell/package.yaml:4-8](), [examples/haskell/app/Main.hs:1-22](), [examples/haskell/stack.yaml:7-11]()

## Dependencies and Setup

The Haskell integration uses Stack for build management and requires the following dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| `silero-vad` | 0.1.0.4 | Core VAD functionality |
| `WAVE` | 0.1.6 | WAV file reading/writing |
| `vector` | 0.13.2.0 | Efficient array operations |
| `base` | ≥4.7 && <5 | Standard Haskell library |

The project uses Stack with LTS 20.26 snapshot for consistent builds across environments.

**Sources:** [examples/haskell/stack.yaml:1-11](), [examples/haskell/package.yaml:4-8]()

## Core API Components

```mermaid
flowchart TD
    subgraph "Model Management"
        A["withModel"]
        B["model :: Model"]
    end
    
    subgraph "VAD Configuration"
        C["defaultVad model"]
        D["VadConfig"]
        E["startThreshold :: Double"]
        F["endThreshold :: Double"]
    end
    
    subgraph "Audio Processing"
        G["Vector.Storable Float"]
        H["detectSegments"]
        I["[(Int, Int)]"]
    end
    
    subgraph "File I/O"
        J["getWAVEFile"]
        K["WAVE"]
        L["waveSamples"]
        M["sampleToDouble"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    D --> H
    
    J --> K
    K --> L
    L --> M
    M --> G
    G --> H
    H --> I
```

**Sources:** [examples/haskell/app/Main.hs:10-22]()

The core Haskell API provides these key functions:

- **`withModel`**: Resource-safe model loading that ensures proper cleanup
- **`defaultVad`**: Creates a VAD configuration with default parameters
- **`detectSegments`**: Performs voice activity detection on audio samples
- **Configuration fields**: `startThreshold` and `endThreshold` for detection sensitivity

## Usage Example Walkthrough

The example implementation demonstrates the complete workflow from audio file to speech segments:

### Model Initialization

```haskell
withModel $ \model -> do
```

The `withModel` function provides resource-safe access to the VAD model, ensuring proper initialization and cleanup.

### Audio File Processing

```haskell
wav <- getWAVEFile "example.wav"
let samples =
      concat (waveSamples wav)
        & Vector.fromList
        & Vector.map (realToFrac . sampleToDouble)
```

This code sequence:
1. Loads a WAV file using the `WAVE` library
2. Extracts samples and flattens them into a single list
3. Converts to the required `Float` format using `sampleToDouble`
4. Creates an efficient `Vector.Storable` for processing

### VAD Configuration

```haskell
let vad =
      (defaultVad model)
        { startThreshold = 0.5
        , endThreshold = 0.35
        }
```

The configuration allows fine-tuning of detection sensitivity through threshold parameters.

### Speech Detection

```haskell
segments <- detectSegments vad samples
print segments
```

The `detectSegments` function returns a list of tuples representing start and end positions of detected speech segments.

**Sources:** [examples/haskell/app/Main.hs:8-22]()

## Audio Requirements

The Haskell implementation has specific audio format requirements that must be met for proper operation:

| Requirement | Value | Reason |
|-------------|-------|--------|
| Sample Rate | 16 kHz | Model training specification |
| Channels | Mono (1 channel) | VAD model expects single channel |
| Bit Depth | 16-bit | Standard audio format for speech processing |

These requirements align with the model's training parameters and ensure optimal detection accuracy.

**Sources:** [examples/haskell/README.md:8-12]()

## Data Flow Architecture

```mermaid
sequenceDiagram
    participant Main as "Main.hs"
    participant WAVE as "WAVE library"
    participant Vector as "Vector processing"
    participant Silero as "silero-vad package"
    
    Main->>WAVE: "getWAVEFile example.wav"
    WAVE-->>Main: "WAVE data structure"
    
    Main->>Main: "concat (waveSamples wav)"
    Main->>Vector: "Vector.fromList samples"
    Main->>Vector: "Vector.map sampleToDouble"
    Vector-->>Main: "Vector.Storable Float"
    
    Main->>Silero: "withModel"
    Silero-->>Main: "model"
    
    Main->>Silero: "defaultVad model"
    Silero-->>Main: "VadConfig"
    
    Main->>Main: "Configure thresholds"
    Main->>Silero: "detectSegments vad samples"
    Silero-->>Main: "[(Int, Int)]"
    
    Main->>Main: "print segments"
```

**Sources:** [examples/haskell/app/Main.hs:8-22]()

## Build System Integration

The example uses Stack for dependency management and building, with configuration split across multiple files:

- **`stack.yaml`**: Defines the Stackage snapshot and extra dependencies
- **`package.yaml`**: Hpack configuration for package metadata and dependencies  
- **`example.cabal`**: Generated Cabal file (auto-generated from package.yaml)
- **`stack.yaml.lock`**: Lock file ensuring reproducible builds

The build system ensures consistent dependency versions and enables easy distribution of Haskell applications using silero-vad.

**Sources:** [examples/haskell/stack.yaml:1-11](), [examples/haskell/package.yaml:1-28](), [examples/haskell/example.cabal:1-24](), [examples/haskell/stack.yaml.lock:1-42]()

---

# Page: Other Languages

# Other Languages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cpp_libtorch/aepyx.wav](examples/cpp_libtorch/aepyx.wav)
- [examples/cpp_libtorch/wav.h](examples/cpp_libtorch/wav.h)

</details>



This document covers additional language implementations and community contributions beyond the primary language integrations documented in sections [6.1](#6.1) through [6.7](#6.7). It also provides guidance for implementing silero-vad support in new programming languages through ONNX interoperability.

For specific implementations in Python, C++, Java, Go, C#, Rust, or Haskell, see their respective sections under Language Integrations.

## ONNX-Based Language Support

The silero-vad project's use of ONNX (Open Neural Network Exchange) format enables deployment across any programming language with ONNX Runtime bindings. This cross-platform compatibility is the foundation for extending silero-vad to additional languages beyond the officially supported implementations.

### ONNX Runtime Language Bindings

The following diagram shows how different languages can integrate with silero-vad through ONNX Runtime:

```mermaid
graph TB
    subgraph "Model Assets"
        A["silero_vad.onnx"]
    end
    
    subgraph "Officially Supported"
        B["Python<br/>onnxruntime"]
        C["C++<br/>ONNX Runtime C++"]
        D["Java<br/>ONNX Runtime JNI"]
        E["C#<br/>ONNX Runtime .NET"]
        F["Go<br/>Go ONNX bindings"]
        G["Rust<br/>ort crate"]
    end
    
    subgraph "Potential Languages"
        H["JavaScript<br/>onnxjs / onnxruntime-web"]
        I["Swift<br/>ONNX Runtime iOS"]
        J["Kotlin<br/>ONNX Runtime Android"]
        K["Ruby<br/>Community bindings"]
        L["PHP<br/>Community bindings"]
        M["Scala<br/>JVM-based bindings"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    A --> K
    A --> L
    A --> M
```

Sources: Based on ONNX Runtime official language support and community ecosystem analysis.

## Implementation Requirements

Any language implementation of silero-vad must handle the following core requirements:

| Component | Requirement | Description |
|-----------|-------------|-------------|
| Model Loading | ONNX Runtime integration | Load `silero_vad.onnx` through language-specific ONNX bindings |
| Audio Processing | 16kHz mono conversion | Convert input audio to 16kHz sample rate, single channel |
| Tensor Operations | Float32 arrays | Handle model input/output as 32-bit floating point tensors |
| Post-processing | Timestamp extraction | Convert model probabilities to speech/non-speech timestamps |
| Streaming Support | Chunked processing | Optional: Implement streaming inference for real-time applications |

### Common Implementation Pattern

The following diagram illustrates the standard implementation pattern across languages:

```mermaid
flowchart TD
    A["Audio Input<br/>(various formats)"] --> B["Audio Preprocessing<br/>16kHz mono conversion"]
    B --> C["Tensor Preparation<br/>Float32 array"]
    C --> D["ONNX Session<br/>Load silero_vad.onnx"]
    D --> E["Model Inference<br/>Run session"]
    E --> F["Output Processing<br/>Extract probabilities"]
    F --> G["Timestamp Generation<br/>Speech segments"]
    
    subgraph "Language-Specific"
        H["Audio Libraries<br/>FFmpeg, native codecs"]
        I["ONNX Runtime Bindings<br/>Language-specific API"]
        J["Array Operations<br/>Native data structures"]
    end
    
    B -.-> H
    D -.-> I
    C -.-> J
    F -.-> J
```

Sources: Derived from patterns observed in [examples/cpp/](), [examples/java/](), and other language implementations.

## Community Contributions

### Potential Language Targets

Several programming languages have ONNX Runtime support but lack silero-vad implementations:

- **JavaScript/TypeScript**: Web deployment through `onnxruntime-web` or `onnxjs`
- **Swift**: iOS/macOS applications using ONNX Runtime iOS bindings  
- **Kotlin**: Android applications leveraging ONNX Runtime mobile
- **Ruby**: Server-side applications using community ONNX bindings
- **PHP**: Web applications with ONNX Runtime PHP extensions
- **Scala**: JVM-based applications using Java ONNX Runtime bindings

### Implementation Examples

Based on the C++ LibTorch example structure, audio handling typically follows this pattern:

```mermaid
classDiagram
    class AudioReader {
        +Open(filename) bool
        +num_samples() int
        +sample_rate() int
        +data() float[]
    }
    
    class VADProcessor {
        +LoadModel(model_path) bool
        +ProcessAudio(audio_data) timestamps
        +ProcessStreaming(chunk) probability
    }
    
    class TimestampExtractor {
        +ExtractSpeech(probabilities) segments
        +ApplyThreshold(threshold) segments
    }
    
    AudioReader --> VADProcessor
    VADProcessor --> TimestampExtractor
```

Sources: [examples/cpp_libtorch/wav.h:47-168]() demonstrates audio reading patterns that can be adapted to other languages.

## Creating New Language Bindings

### Step-by-Step Implementation Guide

1. **Set up ONNX Runtime**: Install ONNX Runtime bindings for your target language
2. **Audio Processing**: Implement audio file reading and 16kHz conversion
3. **Model Loading**: Load the `silero_vad.onnx` model file
4. **Tensor Operations**: Create input tensors and handle model outputs
5. **Post-processing**: Convert probabilities to speech timestamps
6. **Testing**: Validate against reference Python implementation

### Required Dependencies

| Language Category | Dependencies |
|-------------------|--------------|
| ONNX Runtime | Language-specific ONNX Runtime package |
| Audio Processing | FFmpeg bindings, native audio libraries, or file format parsers |
| Numerical Computing | Array/tensor manipulation libraries |
| File I/O | Standard library file operations |

### Validation Approach

New language implementations should validate against the Python reference implementation using identical test audio files and comparing:

- Speech segment timestamps (within tolerance)
- Overall detection accuracy metrics
- Performance characteristics for batch and streaming modes

```mermaid
graph LR
    A["Reference Audio"] --> B["Python Implementation"]
    A --> C["New Language Implementation"]
    B --> D["Reference Timestamps"]
    C --> E["Implementation Timestamps"]
    D --> F["Comparison & Validation"]
    E --> F
    F --> G["Accuracy Metrics"]
```

Sources: Testing methodology derived from validation patterns in existing language implementations.

## Integration Considerations

### Performance Optimization

Language-specific optimizations to consider:

- **Memory Management**: Efficient handling of audio buffers and tensor data
- **Concurrency**: Multi-threading support for batch processing
- **Platform Integration**: Native platform audio APIs for real-time applications
- **Packaging**: Distribution mechanisms appropriate for the language ecosystem

### Cross-Platform Deployment

Each language implementation should consider:

- ONNX Runtime availability across target platforms
- Audio library dependencies and their platform support  
- Model file distribution and loading mechanisms
- Integration with existing language-specific audio processing workflows

Sources: Deployment considerations synthesized from multi-platform requirements across existing language implementations.

---

# Page: Special Use Cases

# Special Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/microphone_and_webRTC_integration/README.md](examples/microphone_and_webRTC_integration/README.md)
- [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py](examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py)

</details>



This document covers specialized applications and integration patterns for silero-vad that extend beyond basic batch processing and streaming use cases. It focuses on complex integration scenarios that combine silero-vad with other technologies and frameworks for specific domain applications.

For basic microphone input processing, see [Real-time Audio Processing](#5.2). For general streaming patterns, see [VADIterator for Streaming](#5.1).

## Overview

The silero-vad system supports several specialized integration patterns that address specific deployment scenarios:

- **Hybrid VAD Systems**: Combining silero-vad with other VAD algorithms like WebRTC for enhanced accuracy
- **Real-time Pipeline Integration**: Embedding VAD into continuous audio processing workflows
- **Multi-stage Detection**: Using different VAD models in sequence for improved precision
- **Custom Audio Source Integration**: Adapting VAD to work with specialized audio input sources

The primary example implementation demonstrates a hybrid approach combining WebRTC VAD with silero-vad for microphone-based real-time speech detection.

Sources: [examples/microphone_and_webRTC_integration/README.md:1-29]()

## Hybrid VAD Architecture

### WebRTC + Silero VAD Integration

The hybrid VAD system implements a two-stage detection process where WebRTC VAD performs initial speech activity detection, and silero-vad provides secondary validation to reduce false positives.

**System Architecture:**

```mermaid
flowchart TD
    subgraph "Audio Input Layer"
        A[pyaudio_stream] --> B["Audio class"]
        B --> C["buffer_queue"]
    end
    
    subgraph "Primary VAD Stage"
        D["VADAudio class"] --> E["webrtcvad.Vad"]
        E --> F["vad_collector()"]
        F --> G["frame_generator()"]
    end
    
    subgraph "Secondary VAD Stage"
        H["silero_model"] --> I["get_speech_ts()"]
        I --> J["speech_timestamps"]
    end
    
    subgraph "Audio Processing Pipeline"
        K["Audio.read()"] --> L["VADAudio.frame_generator()"]
        L --> M["VADAudio.vad_collector()"]
        M --> N["frame_buffer"]
        N --> O["Int2Float()"]
        O --> P["torch_tensor"]
    end
    
    C --> K
    D --> G
    N --> H
    P --> I
    
    style B fill:#e8f5e8
    style D fill:#e8f5e8
    style H fill:#e8f5e8
```

**Processing Flow:**

The system processes audio through multiple stages:

1. **Audio Capture**: The `Audio` class handles microphone input via PyAudio with configurable sample rates and blocking behavior
2. **WebRTC Pre-filtering**: `VADAudio` extends the base audio class to add WebRTC VAD functionality with configurable aggressiveness levels
3. **Frame Collection**: The `vad_collector()` method buffers audio frames and uses ratio-based triggering to identify potential speech segments
4. **Silero Validation**: Detected segments are passed to silero-vad via `get_speech_ts()` for final validation

Sources: [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:9-164]()

### Audio Processing Classes

```mermaid
classDiagram
    class Audio {
        +FORMAT: paInt16
        +RATE_PROCESS: 16000
        +CHANNELS: 1
        +buffer_queue: Queue
        +stream: PyAudio.Stream
        +read() bytearray
        +destroy() void
        +frame_duration_ms: property
    }
    
    class VADAudio {
        +vad: webrtcvad.Vad
        +aggressiveness: int
        +frame_generator() Generator
        +vad_collector(padding_ms, ratio) Generator
    }
    
    class webrtcvad_Vad {
        +is_speech(frame, sample_rate) bool
    }
    
    class torch_hub_model {
        +get_speech_ts() function
    }
    
    Audio <|-- VADAudio
    VADAudio --> webrtcvad_Vad
    VADAudio --> torch_hub_model
```

The `Audio` class [microphone_and_webRTC_integration.py:9-59]() provides the foundation for microphone input handling with:
- Fixed audio format configuration (`FORMAT = pyaudio.paInt16`)
- 16kHz sample rate processing (`RATE_PROCESS = 16000`)
- Threaded audio capture with callback-based buffering
- Queue-based data flow management via `buffer_queue`

The `VADAudio` class [microphone_and_webRTC_integration.py:61-110]() extends the base functionality with:
- WebRTC VAD integration via `webrtcvad.Vad(aggressiveness)`
- Frame-based processing through `frame_generator()`
- Utterance segmentation via `vad_collector()` with configurable padding and ratio thresholds

Sources: [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:9-110]()

## Real-time Processing Pipeline

### Configuration Parameters

The hybrid system exposes multiple configuration parameters for fine-tuning detection behavior:

| Parameter | Default | Purpose | Code Reference |
|-----------|---------|---------|----------------|
| `webRTC_aggressiveness` | 3 | WebRTC sensitivity (0-3) | [microphone_and_webRTC_integration.py:171-172]() |
| `trig_sum` | 0.25 | Silero trigger threshold | [microphone_and_webRTC_integration.py:182-183]() |
| `neg_trig_sum` | 0.07 | Silero non-speech threshold | [microphone_and_webRTC_integration.py:185-186]() |
| `num_steps` | 8 | Overlapping window count | [microphone_and_webRTC_integration.py:188-189]() |
| `num_samples_per_window` | 4000 | Window size (250ms) | [microphone_and_webRTC_integration.py:191-192]() |
| `min_speech_samples` | 10000 | Minimum speech duration | [microphone_and_webRTC_integration.py:194-195]() |
| `min_silence_samples` | 500 | Minimum silence gap | [microphone_and_webRTC_integration.py:197-198]() |

### Processing Workflow

The main processing loop [microphone_and_webRTC_integration.py:111-154]() implements the following workflow:

```mermaid
sequenceDiagram
    participant M as "main()"
    participant V as "VADAudio"
    participant W as "WebRTC VAD"
    participant S as "Silero VAD"
    participant U as "User Output"
    
    M->>V: Initialize vad_audio
    M->>S: Load silero model via torch.hub
    
    loop "Continuous Processing"
        V->>W: Process audio frames
        W->>V: Return is_speech boolean
        
        alt "Speech detected by WebRTC"
            V->>M: Yield audio frame
            M->>M: Accumulate wav_data
        else "End of utterance"
            V->>M: Yield None
            M->>M: Convert Int2Float(wav_data)
            M->>S: Call get_speech_ts()
            S->>M: Return timestamps
            
            alt "Silero confirms speech"
                M->>U: "silero VAD has detected a possible speech"
            else "Silero detects noise"
                M->>U: "silero VAD has detected a noise"
            end
        end
    end
```

The `Int2Float()` function [microphone_and_webRTC_integration.py:156-163]() handles the conversion from integer PCM audio to floating-point tensors required by silero-vad:
- Normalizes audio data to [-1, 1] range
- Converts numpy arrays to PyTorch tensors
- Handles dynamic range scaling based on maximum amplitude

Sources: [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:111-163]()

## System Dependencies

### Required Libraries

The hybrid VAD system requires specific library versions for compatibility:

| Library | Version | Purpose |
|---------|---------|---------|
| `webrtcvad` | ≥2.0.10 | WebRTC VAD implementation |
| `pyaudio` | Latest | Real-time audio I/O |
| `torch` | ≥1.8.1 | PyTorch model execution |
| `torchaudio` | ≥0.8.1 | Audio processing utilities |
| `soundfile` | ≥0.13.3 | Audio backend for torchaudio |
| `halo` | ≥0.0.31 | Terminal spinner for UI feedback |

The system uses `torchaudio.set_audio_backend("soundfile")` [microphone_and_webRTC_integration.py:121]() to ensure consistent audio processing across platforms.

### Platform Requirements

The example has been tested on Ubuntu 18.04.3 LTS with Python 3.6.9. The system requires:
- 16kHz audio input without resampling for optimal performance
- PyAudio-compatible audio devices
- Sufficient computational resources for real-time processing

Sources: [examples/microphone_and_webRTC_integration/README.md:7-28]()

## Integration Patterns

### Model Loading Strategy

The system loads silero-vad models using the torch.hub interface with configurable model selection:

```python
model, utils = torch.hub.load(repo_or_dir='snakers4/silero-vad',
                               model=ARGS.silaro_model_name,
                               force_reload=ARGS.reload)
(get_speech_ts,_,_, _,_, _, _) = utils
```

This approach supports multiple model variants:
- `silero_vad` (default)
- `silero_vad_micro`
- `silero_vad_micro_8k`  
- `silero_vad_mini`
- `silero_vad_mini_8k`

### Error Handling and Edge Cases

The implementation includes several robustness features:
- Frame size validation: `if len(frame) < 640: return` [microphone_and_webRTC_integration.py:88-89]()
- Resampling requirement checking in `frame_generator()` [microphone_and_webRTC_integration.py:70-74]()
- Audio normalization with zero-division protection in `Int2Float()` [microphone_and_webRTC_integration.py:160-161]()

Sources: [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:120-152]()

---

# Page: Microphone Integration

# Microphone Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/microphone_and_webRTC_integration/README.md](examples/microphone_and_webRTC_integration/README.md)
- [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py](examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py)

</details>



This page documents how to integrate silero-vad with microphone input for real-time voice activity detection. The microphone integration combines WebRTC VAD for initial speech detection with silero VAD for refined speech classification, providing a robust two-stage approach to real-time audio processing.

For general real-time audio processing concepts, see [Real-time Audio Processing](#5.2). For streaming VAD without microphone integration, see [VADIterator for Streaming](#5.1).

## System Architecture

The microphone integration implements a two-stage VAD pipeline that combines WebRTC VAD with silero VAD for improved accuracy in real-time scenarios.

### Component Overview

```mermaid
graph TB
    subgraph "Audio Input Layer"
        A[PyAudio] --> B["Audio Class"]
        B --> C["VADAudio Class"]
    end
    
    subgraph "First Stage Processing"
        C --> D["webRTC VAD"]
        D --> E["vad_collector()"]
        E --> F["Speech Segments"]
    end
    
    subgraph "Second Stage Processing"
        F --> G["silero VAD Model"]
        G --> H["get_speech_ts()"]
        H --> I["Final Classification"]
    end
    
    subgraph "Output"
        I --> J["Speech/Noise Decision"]
    end
```

**Two-Stage VAD Pipeline Architecture**

Sources: [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:1-202]()

### Data Flow Diagram

```mermaid
flowchart TD
    A["Microphone Input"] --> B["PyAudio Stream"]
    B --> C["Audio.read()"]
    C --> D["VADAudio.frame_generator()"]
    D --> E["webrtcvad.Vad.is_speech()"]
    E --> F["VADAudio.vad_collector()"]
    F --> G["Speech Segment Buffer"]
    G --> H["Int2Float() Conversion"]
    H --> I["silero get_speech_ts()"]
    I --> J["Final Classification"]
    
    subgraph "Configuration"
        K["webRTC_aggressiveness"]
        L["silero VAD Parameters"]
    end
    
    K --> E
    L --> I
```

**Real-time Audio Processing Flow**

Sources: [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:111-154]()

## Core Components

### Audio Class

The `Audio` class provides the foundation for microphone audio streaming with configurable parameters for real-time processing.

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `FORMAT` | `pyaudio.paInt16` | Audio format (16-bit integers) |
| `RATE_PROCESS` | `16000` | Target sample rate for processing |
| `CHANNELS` | `1` | Mono audio channel |
| `BLOCKS_PER_SECOND` | `50` | Audio blocks per second (20ms chunks) |

Key methods:
- `read()`: Returns audio blocks from the buffer queue
- `destroy()`: Cleanly stops the audio stream

Sources: [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:9-59]()

### VADAudio Class

The `VADAudio` class extends `Audio` to add WebRTC VAD functionality for initial speech detection.

```mermaid
classDiagram
    class Audio {
        +FORMAT: pyaudio.paInt16
        +RATE_PROCESS: 16000
        +CHANNELS: 1
        +BLOCKS_PER_SECOND: 50
        +read() bytes
        +destroy() void
    }
    
    class VADAudio {
        +vad: webrtcvad.Vad
        +frame_generator() Generator
        +vad_collector() Generator
    }
    
    Audio <|-- VADAudio
```

**Class Hierarchy and Key Methods**

The `vad_collector()` method implements utterance segmentation with configurable parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `padding_ms` | `300` | Padding around speech segments (ms) |
| `ratio` | `0.75` | Ratio of voiced frames to trigger speech |
| `aggressiveness` | `3` | WebRTC VAD sensitivity (0-3) |

Sources: [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:61-110]()

## Implementation Details

### Real-time Processing Loop

The main processing loop combines WebRTC VAD for initial detection with silero VAD for final classification:

```mermaid
sequenceDiagram
    participant M as "Microphone"
    participant VA as "VADAudio"
    participant WV as "WebRTC VAD"
    participant SV as "Silero VAD"
    participant O as "Output"
    
    loop "Continuous Processing"
        M->>VA: "Audio Frame"
        VA->>WV: "is_speech(frame)"
        WV->>VA: "Speech Detection"
        
        alt "Speech Detected"
            VA->>VA: "Accumulate Frames"
        else "Speech End"
            VA->>SV: "Speech Segment"
            SV->>SV: "get_speech_ts()"
            SV->>O: "Final Classification"
            VA->>VA: "Reset Buffer"
        end
    end
```

**Processing Sequence for Real-time VAD**

Sources: [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:132-154]()

### Audio Conversion Pipeline

The system requires audio format conversion between different stages:

1. **PyAudio Input**: 16-bit integer PCM data
2. **WebRTC Processing**: Requires specific frame sizes (640 bytes minimum)
3. **Silero VAD Input**: Float32 normalized audio tensors

The `Int2Float()` function handles conversion from integer PCM to normalized float32:

```mermaid
graph LR
    A["PyAudio Int16"] --> B["numpy.frombuffer()"]
    B --> C["Float32 Conversion"]
    C --> D["Normalization"]
    D --> E["torch.Tensor"]
    E --> F["Silero VAD"]
```

**Audio Format Conversion Pipeline**

Sources: [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:156-163]()

## Configuration Parameters

### WebRTC VAD Parameters

| Parameter | Range | Description |
|-----------|-------|-------------|
| `webRTC_aggressiveness` | 0-3 | VAD sensitivity (0=least aggressive, 3=most aggressive) |
| `padding_ms` | 100-1000 | Padding around detected speech segments |
| `ratio` | 0.5-1.0 | Fraction of voiced frames needed to trigger speech |

### Silero VAD Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `trig_sum` | 0.25 | Threshold for switching to speech state |
| `neg_trig_sum` | 0.07 | Threshold for switching to non-speech state |
| `num_steps` | 8 | Number of overlapping windows |
| `num_samples_per_window` | 4000 | Samples per window (250ms at 16kHz) |
| `min_speech_samples` | 10000 | Minimum speech segment duration |
| `min_silence_samples` | 500 | Minimum silence between segments |

Sources: [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:171-199]()

## System Requirements

### Dependencies

The microphone integration requires several additional packages beyond the core silero-vad dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| `webrtcvad` | ≥2.0.10 | First-stage VAD processing |
| `pyaudio` | Latest | Microphone audio capture |
| `halo` | ≥0.0.31 | Visual feedback (spinner) |
| `soundfile` | ≥0.13.3 | Audio backend for torchaudio |

### Platform Support

The example has been tested on Ubuntu 18.04.3 LTS with Python 3.6.9. The system requires:
- 16kHz sample rate (no resampling implemented)
- Mono audio input
- Real-time audio processing capabilities

Sources: [examples/microphone_and_webRTC_integration/README.md:7-28]()

## Usage Patterns

### Basic Usage

To run the microphone integration with default settings:

```bash
python microphone_and_webRTC_integration.py
```

### Advanced Configuration

The system supports extensive configuration through command-line arguments:

```bash
python microphone_and_webRTC_integration.py \
    --webRTC_aggressiveness 2 \
    --silaro_model_name silero_vad_mini \
    --trig_sum 0.3 \
    --neg_trig_sum 0.05 \
    --num_steps 4
```

### Device Selection

To use a specific audio device:

```bash
python microphone_and_webRTC_integration.py --device 1
```

The device index corresponds to PyAudio's device enumeration.

Sources: [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:165-201]()

## Performance Considerations

### Two-Stage Processing Benefits

The combination of WebRTC VAD and silero VAD provides several advantages:

1. **Fast Initial Filtering**: WebRTC VAD provides rapid initial speech detection
2. **Accurate Classification**: Silero VAD refines detection with higher accuracy
3. **Reduced Computational Load**: Only detected speech segments are processed by silero VAD
4. **Real-time Performance**: The pipeline maintains real-time processing capabilities

### Memory Management

The system uses a ring buffer approach in `vad_collector()` to manage memory efficiently:
- Fixed-size buffer based on `padding_ms` parameter
- Automatic buffer clearing after utterance completion
- Minimal memory footprint for continuous operation

Sources: [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:76-110]()

---

# Page: WebRTC Integration

# WebRTC Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/microphone_and_webRTC_integration/README.md](examples/microphone_and_webRTC_integration/README.md)
- [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py](examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py)

</details>



This document describes how to integrate Silero VAD with WebRTC for real-time voice activity detection in audio streams. This integration allows for a two-stage VAD process that combines the speed of WebRTC VAD with the accuracy of Silero VAD. For information about general microphone input processing without WebRTC, see [Microphone Integration](#7.1).

## Purpose and Benefits

The WebRTC integration provides several advantages:

1. **Two-stage detection** - Uses WebRTC for initial fast screening followed by Silero VAD for higher accuracy
2. **Real-time processing** - Allows for processing live audio streams with minimal latency
3. **Reduced computational load** - WebRTC's lightweight VAD acts as a pre-filter to reduce unnecessary processing
4. **Enhanced accuracy** - Combines strengths of both VAD systems to reduce false positives

## System Architecture

### Two-Stage VAD Processing Pipeline

```mermaid
flowchart TD
    subgraph "Audio Capture Layer"
        pyaudio["pyaudio.PyAudio"]
        stream["audio_stream"]
        buffer_queue["buffer_queue"]
    end
    
    subgraph "WebRTC VAD Layer"
        Audio["Audio.read()"]
        VADAudio["VADAudio.frame_generator()"]
        vad_collector["VADAudio.vad_collector()"]
        webrtc_vad["webrtcvad.Vad.is_speech()"]
        ring_buffer["ring_buffer (deque)"]
    end
    
    subgraph "Silero VAD Layer"
        torch_hub["torch.hub.load()"]
        get_speech_ts["get_speech_ts()"]
        Int2Float["Int2Float()"]
        model["silero_vad_model"]
    end
    
    pyaudio --> stream
    stream --> buffer_queue
    buffer_queue --> Audio
    Audio --> VADAudio
    VADAudio --> vad_collector
    vad_collector --> webrtc_vad
    webrtc_vad --> ring_buffer
    ring_buffer --> |"speech_frames"| Int2Float
    Int2Float --> get_speech_ts
    torch_hub --> model
    model --> get_speech_ts
```

### Code Entity Mapping

```mermaid
classDiagram
    class Audio {
        +FORMAT: paInt16
        +RATE_PROCESS: 16000
        +CHANNELS: 1
        +BLOCKS_PER_SECOND: 50
        +buffer_queue: Queue
        +pa: PyAudio
        +stream: Stream
        +read() bytes
        +destroy() void
        +frame_duration_ms: int
    }
    
    class VADAudio {
        +vad: webrtcvad.Vad
        +aggressiveness: int
        +frame_generator() Generator
        +vad_collector(padding_ms, ratio, frames) Generator
    }
    
    class webrtcvad_Vad {
        +is_speech(frame, sample_rate) bool
    }
    
    class SileroVAD {
        +model: torch.jit.ScriptModule
        +get_speech_ts() List[Dict]
    }
    
    Audio <|-- VADAudio
    VADAudio --> webrtcvad_Vad
    VADAudio --> SileroVAD
```

Sources: [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:9-59](), [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:61-109]()

## Requirements and Setup

To use the WebRTC integration example, you'll need:

| Requirement | Version |
|-------------|---------|
| Python | 3.6.9 |
| webrtcvad | >= 2.0.10 |
| torchaudio | >= 0.8.1 |
| torch | >= 1.8.1 |
| halo | >= 0.0.31 |
| Soundfile | >= 0.13.3 |
| PyAudio | - |

Install the required packages:

```
pip3 install webrtcvad torchaudio torch halo soundfile pyaudio
```

**Note:** The example assumes a sample rate of 16kHz without resampling.

Sources: [examples/microphone_and_webRTC_integration/README.md:8-26]()

## Implementation Details

## Implementation Components

### Core Classes and Methods

The WebRTC integration is implemented through several key classes and functions:

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `Audio` | [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:9-59]() | Base audio streaming class using PyAudio |
| `VADAudio` | [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:61-109]() | WebRTC VAD integration layer |
| `frame_generator()` | [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:68-74]() | Yields audio frames from microphone |
| `vad_collector()` | [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:76-109]() | WebRTC VAD processing with ring buffer |
| `Int2Float()` | [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:156-163]() | Converts int16 audio to float32 for Silero VAD |
| `main()` | [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:111-154]() | Main processing loop |

### Processing Workflow

```mermaid
sequenceDiagram
    participant main as "main()"
    participant vad_audio as "VADAudio"
    participant vad_collector as "vad_collector()"
    participant webrtc as "webrtcvad.Vad"
    participant silero as "get_speech_ts()"
    
    main->>vad_audio: "VADAudio(aggressiveness=3)"
    main->>vad_collector: "vad_collector()"
    
    loop "Frame Processing"
        vad_collector->>webrtc: "is_speech(frame, 16000)"
        webrtc-->>vad_collector: "bool"
        
        alt "Speech detected"
            vad_collector-->>main: "yield frame"
            main->>main: "wav_data.extend(frame)"
        else "End of speech segment"
            vad_collector-->>main: "yield None"
            main->>main: "Int2Float(wav_data)"
            main->>silero: "get_speech_ts(audio_float32, model)"
            silero-->>main: "time_stamps[]"
            
            alt "len(time_stamps) > 0"
                main->>main: "print('silero VAD detected speech')"
            else "len(time_stamps) == 0"
                main->>main: "print('silero VAD detected noise')"
            end
        end
    end
```

### Ring Buffer State Machine

The `vad_collector()` method implements a state machine using a ring buffer:

```mermaid
stateDiagram-v2
    [*] --> NotTriggered
    
    NotTriggered --> NotTriggered: "Add frame to ring_buffer"
    NotTriggered --> Triggered: "num_voiced > ratio * maxlen"
    
    Triggered --> Triggered: "yield frame"
    Triggered --> NotTriggered: "num_unvoiced > ratio * maxlen"
    Triggered --> [*]: "yield None (end utterance)"
    
    note right of NotTriggered
        ring_buffer stores frames
        with speech flags
        checks ratio threshold
    end note
    
    note right of Triggered
        yields all buffered frames
        continues yielding new frames
        monitors for silence
    end note
```

Sources: [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:76-109](), [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:111-154]()

## Configuration Parameters

### Command Line Arguments

The integration script accepts the following command line arguments:

| Argument | Type | Default | Description | Code Reference |
|----------|------|---------|-------------|----------------|
| `-v, --webRTC_aggressiveness` | int | 3 | WebRTC VAD aggressiveness (0-3) | [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:171-172]() |
| `-d, --device` | int | None | PyAudio device index | [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:175-176]() |
| `--nospinner` | flag | False | Disable console spinner | [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:173-174]() |
| `--reload` | flag | False | Force download latest Silero VAD model | [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:180]() |

### WebRTC VAD Configuration

| Parameter | Location | Default | Description |
|-----------|----------|---------|-------------|
| `aggressiveness` | `VADAudio.__init__()` | 3 | Passed to `webrtcvad.Vad()` constructor |
| `padding_ms` | `vad_collector()` | 300 | Ring buffer padding duration |
| `ratio` | `vad_collector()` | 0.75 | Speech/silence frame ratio threshold |

### Silero VAD Configuration

| Argument | Type | Default | Description | Code Reference |
|----------|------|---------|-------------|----------------|
| `-name, --silaro_model_name` | str | "silero_vad" | Model variant selection | [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:178-179]() |
| `-ts, --trig_sum` | float | 0.25 | Speech probability threshold | [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:182-183]() |
| `-nts, --neg_trig_sum` | float | 0.07 | Non-speech probability threshold | [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:185-186]() |
| `-N, --num_steps` | int | 8 | Overlapping windows count | [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:188-189]() |
| `-nspw, --num_samples_per_window` | int | 4000 | Window size in samples (250ms at 16kHz) | [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:191-192]() |
| `-msps, --min_speech_samples` | int | 10000 | Minimum speech chunk duration | [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:194-195]() |
| `-msis, --min_silence_samples` | int | 500 | Minimum silence between chunks | [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:197-198]() |

### Audio Processing Constants

| Constant | Value | Location | Description |
|----------|-------|----------|-------------|
| `Audio.FORMAT` | `pyaudio.paInt16` | [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:12]() | 16-bit audio format |
| `Audio.RATE_PROCESS` | 16000 | [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:14]() | Sample rate |
| `Audio.CHANNELS` | 1 | [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:15]() | Mono audio |
| `Audio.BLOCKS_PER_SECOND` | 50 | [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:16]() | 20ms frame duration |

Sources: [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:168-199](), [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:12-16]()

## Example Usage

Run the integration script with:

```
python3 microphone_and_webRTC_integration.py
```

You can customize parameters as needed:

```
python3 microphone_and_webRTC_integration.py --webRTC_aggressiveness 2 --trig_sum 0.3 --neg_trig_sum 0.1
```

### Console Output

When running, the script displays detection results:

```
Listening (ctrl-C to exit)...
webRTC has detected a possible speech
silero VAD has detected a possible speech

webRTC has detected a possible speech
silero VAD has detected a noise
```

This demonstrates the two-stage detection process where WebRTC detects potential speech, but Silero VAD may confirm or reject it as actual speech.

Sources: [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:136-153]()

## Technical Implementation Details

### Model Loading and Integration

The integration loads the Silero VAD model using the torch.hub interface:

```python
model, utils = torch.hub.load(repo_or_dir='snakers4/silero-vad',
                              model=ARGS.silaro_model_name,
                              force_reload=ARGS.reload)
(get_speech_ts,_,_, _,_, _, _) = utils
```

### Audio Format Conversion

The `Int2Float()` function converts WebRTC's int16 format to Silero VAD's expected float32:

```mermaid
flowchart LR
    int16["int16 audio data<br/>(from WebRTC)"] --> copy["np.copy()"]
    copy --> abs_max["np.abs().max()"]
    abs_max --> normalize["normalize by abs_max"]
    normalize --> float32["float32 numpy array"]
    float32 --> torch_tensor["torch.from_numpy()"]
    torch_tensor --> silero["Silero VAD input"]
```

### Frame Processing Logic

The `vad_collector()` method implements sophisticated buffering logic:

| State | Condition | Action | Ring Buffer |
|-------|-----------|--------|-------------|
| `not triggered` | `num_voiced > ratio * maxlen` | Transition to triggered, yield all buffered frames | Clear buffer |
| `not triggered` | `num_voiced <= ratio * maxlen` | Continue buffering | Add `(frame, is_speech)` |
| `triggered` | `num_unvoiced > ratio * maxlen` | Transition to not triggered, yield `None` | Clear buffer |
| `triggered` | `num_unvoiced <= ratio * maxlen` | Continue yielding frames | Add `(frame, is_speech)` |

### Error Handling

The implementation includes frame size validation:

```python
if len(frame) < 640:
    return
```

This ensures frames meet WebRTC VAD's minimum size requirement of 640 bytes (320 samples at 16-bit).

Sources: [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:122-125](), [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:156-163](), [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:88-89](), [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:93-109]()

## Performance Considerations

1. **WebRTC Aggressiveness Level**: Higher levels (2-3) may miss some speech but reduce false positives
2. **Memory Usage**: The frame buffer size is determined by `padding_ms` - larger values capture more context but use more memory
3. **CPU Usage**: The two-stage approach reduces overall CPU usage compared to running only Silero VAD on all audio
4. **Latency**: WebRTC detection introduces minimal latency, making this approach suitable for real-time applications

---

# Page: Data and Datasets

# Data and Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/README.md](datasets/README.md)

</details>



This document covers the training datasets, data formats, and speech corpora used by the Silero-VAD system. It explains the structure of annotated datasets, data access methods, and how the training data relates to model performance.

For information about model training and fine-tuning processes, see [Model Tuning](#5.4). For details on model loading and deployment, see [Model Loading System](#2.2).

## Overview

The Silero-VAD project provides access to a comprehensive dataset collection totaling over 150,000 hours of annotated speech data across 6,000+ languages. These datasets serve as the foundation for training robust voice activity detection models and enable researchers to evaluate VAD performance across diverse linguistic and acoustic conditions.

## Dataset Architecture

The dataset system uses a standardized `.feather` file format for efficient storage and access of speech annotations. Each dataset maintains consistent column structures while accommodating different audio access patterns.

### Dataset Collection Structure

```mermaid
graph TD
    subgraph "Silero-VAD Dataset Collection"
        A["datasets/README.md<br/>Dataset Documentation"]
        B["BibleIs.feather<br/>53,138 hours, 1,596 languages"]
        C["globalrecordings.feather<br/>9,743 hours, 6,171 languages"]
        D["VoxLingua107.feather<br/>6,628 hours, 107 languages"]
        E["common_voice.feather<br/>30,329 hours, 120 languages"]
        F["MLS.feather<br/>50,709 hours, 8 languages"]
    end
    
    subgraph "Data Access Methods"
        G["Direct Audio Links<br/>audio_link column"]
        H["ZIP Archive Links<br/>folder_link + audio_path"]
        I["Dataset Download<br/>External portal access"]
    end
    
    subgraph "Annotation Format"
        J["speech_timings<br/>List of start/end dictionaries"]
        K["language<br/>ISO language codes"]
        L["Temporal Resolution<br/>~30ms, num_samples=512"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    
    B --> G
    C --> H
    D --> H
    E --> I
    F --> H
    
    B --> J
    C --> J
    D --> J
    E --> J
    F --> J
    
    J --> K
    J --> L
```

**Sources:** [datasets/README.md:1-85]()

### Annotation Data Structure

The standardized annotation format ensures consistency across all datasets in the collection:

```mermaid
graph LR
    subgraph "Feather File Structure"
        A["pandas.read_feather()"]
        B["speech_timings<br/>Column"]
        C["language<br/>Column"]
        D["Audio Access<br/>Columns"]
    end
    
    subgraph "speech_timings Format"
        E["List of Dictionaries"]
        F["{'start': START_SECOND}<br/>Speech segment start"]
        G["{'end': END_SECOND}<br/>Speech segment end"]
    end
    
    subgraph "Audio Access Variants"
        H["audio_link<br/>Direct URL access"]
        I["folder_link + audio_path<br/>Archive-based access"]
        J["audio_path<br/>Local file reference"]
    end
    
    A --> B
    A --> C
    A --> D
    
    B --> E
    E --> F
    E --> G
    
    D --> H
    D --> I
    D --> J
```

**Sources:** [datasets/README.md:12-16](), [datasets/README.md:6-10]()

## Dataset Specifications

The collection comprises five major speech corpora, each with specific access patterns and licensing terms:

| Dataset | Hours | Languages | Access Method | License |
|---------|-------|-----------|---------------|---------|
| Bible.is | 53,138 | 1,596 | Direct audio links (`audio_link`) | [Unique Terms](https://live.bible.is/terms) |
| globalrecordings.net | 9,743 | 6,171 | ZIP archives (`folder_link` + `audio_path`) | CC BY-NC-SA 4.0 |
| VoxLingua107 | 6,628 | 107 | ZIP archives (`folder_link` + `audio_path`) | CC BY 4.0 |
| Common Voice | 30,329 | 120 | Portal download (`audio_path` only) | CC0 |
| MLS | 50,709 | 8 | ZIP archives (`folder_link` + `audio_path`) | CC BY 4.0 |
| **Total** | **150,547** | **6,171+** | - | - |

**Sources:** [datasets/README.md:20-27]()

### Temporal Resolution Standard

All datasets maintain consistent temporal annotation at approximately 30-millisecond resolution:

- **Sample Window**: 512 samples
- **Temporal Precision**: ~30 milliseconds  
- **Annotation Granularity**: Speech segment start/end times in seconds

**Sources:** [datasets/README.md:18]()

## Data Access Patterns

### Direct Link Access (Bible.is)

```python
import pandas as pd

# Load dataset annotations  
df = pd.read_feather('BibleIs.feather')

# Access audio directly via URL
audio_url = df.iloc[0]['audio_link']
speech_segments = df.iloc[0]['speech_timings']
language_code = df.iloc[0]['language']
```

### Archive-Based Access (VoxLingua107, MLS, globalrecordings.net)

```python  
import pandas as pd

# Load dataset annotations
df = pd.read_feather('VoxLingua107.feather')

# Download ZIP archive first
archive_url = df.iloc[0]['folder_link']  
# Extract and locate specific audio file
audio_file_path = df.iloc[0]['audio_path']
speech_segments = df.iloc[0]['speech_timings']
```

### Portal-Based Access (Common Voice)

```python
import pandas as pd

# Load dataset annotations (requires prior dataset download)
df = pd.read_feather('common_voice.feather')

# Reference to downloaded MP3 file
mp3_filename = df.iloc[0]['audio_path']  # Unique .mp3 filename
speech_segments = df.iloc[0]['speech_timings']
```

**Sources:** [datasets/README.md:31-65]()

## Speech Timing Format

The `speech_timings` column contains structured annotations for each audio file:

```python
# Example speech_timings structure
speech_timings = [
    {'start': 0.512, 'end': 3.840},
    {'start': 4.352, 'end': 8.192},
    {'start': 9.216, 'end': 12.288}
]

# Each dictionary represents one continuous speech segment
# Times are in seconds with ~30ms precision
```

### Integration with VAD Processing

The annotation format directly corresponds to the output format of `get_speech_timestamps`:

```mermaid
graph LR
    subgraph "Dataset Annotations"
        A["speech_timings<br/>Ground Truth"]
        B["{'start': float, 'end': float}<br/>Segment Dictionary"]
    end
    
    subgraph "VAD Processing Output"
        C["get_speech_timestamps()<br/>Function Output"]
        D["List[Dict[str, float]]<br/>Same Format"]
    end
    
    subgraph "Model Training Loop"
        E["Audio Input<br/>Raw Waveform"]
        F["VAD Model<br/>silero_vad.onnx"]
        G["Prediction<br/>Speech Timestamps"]
        H["Loss Calculation<br/>vs Ground Truth"]
    end
    
    A --> B
    C --> D
    
    B -.-> H
    D --> H
    
    E --> F
    F --> G
    G --> C
    G --> H
```

**Sources:** [datasets/README.md:12-13]()

## Dataset Licensing and Usage

### License Summary

- **CC0**: Common Voice (30,329 hours) - Public domain
- **CC BY 4.0**: VoxLingua107 (6,628 hours), MLS (50,709 hours) - Attribution required  
- **CC BY-NC-SA 4.0**: globalrecordings.net (9,743 hours) - Non-commercial, share-alike
- **Unique Terms**: Bible.is (53,138 hours) - Custom licensing

### Collection License

The complete Silero-VAD dataset collection is distributed under **CC BY-NC-SA 4.0** license, requiring attribution and restricting commercial use.

**Sources:** [datasets/README.md:66-68]()

## Citation and Attribution

When using the dataset collection, use the following citation format:

```bibtex
@misc{Silero VAD Dataset,
  author = {Silero Team},
  title = {Silero-VAD Dataset: a large public Internet-scale dataset for voice activity detection for 6000+ languages},
  year = {2024},
  publisher = {GitHub},
  journal = {GitHub repository},
  howpublished = {\url{https://github.com/snakers4/silero-vad/datasets/README.md}},
  email = {hello@silero.ai}
}
```

**Sources:** [datasets/README.md:70-82]()

## Data Loading Example

Complete example for accessing and processing dataset annotations:

```python
import pandas as pd

def load_dataset_annotations(feather_path):
    """Load VAD dataset annotations from feather file."""
    df = pd.read_feather(feather_path)
    
    processed_data = []
    for idx, row in df.iterrows():
        entry = {
            'speech_segments': row['speech_timings'],
            'language_iso': row['language'],
            'total_speech_duration': sum(
                seg['end'] - seg['start'] 
                for seg in row['speech_timings']
            )
        }
        
        # Add audio access information based on dataset type
        if 'audio_link' in row:
            entry['audio_url'] = row['audio_link']
        elif 'folder_link' in row and 'audio_path' in row:
            entry['archive_url'] = row['folder_link']  
            entry['audio_path'] = row['audio_path']
        elif 'audio_path' in row:
            entry['audio_filename'] = row['audio_path']
            
        processed_data.append(entry)
    
    return processed_data

# Usage example
voxlingua_data = load_dataset_annotations('VoxLingua107.feather')
print(f"Loaded {len(voxlingua_data)} audio files")
print(f"First entry: {voxlingua_data[0]}")
```

**Sources:** [datasets/README.md:6-10](), [datasets/README.md:12-16]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)

</details>



This page outlines how to contribute to the Silero Voice Activity Detection (VAD) project. Whether you're fixing bugs, adding language integrations, improving documentation, or enhancing the core functionality, this guide will help you understand the contribution process.

For information on using Silero VAD, see the [Home](#1) and [Basic Usage](#4) pages. For technical details about the model architecture, see the [Architecture](#2) page.

## Ways to Contribute

There are many ways to contribute to the Silero VAD project, regardless of your technical expertise:

| Contribution Type | Description | Suitable For |
|-------------------|-------------|--------------|
| Bug Reports | Report issues you encounter when using Silero VAD | All users |
| Feature Requests | Suggest new features or improvements | All users |
| Documentation | Improve or expand documentation | Users familiar with the project |
| Code Examples | Add or enhance examples in various languages | Developers |
| Core Functionality | Improve the main VAD model or utilities | Experienced contributors |
| Testing | Validate functionality across environments | Developers |

Sources: [README.md:146-153](), [.github/ISSUE_TEMPLATE/bug_report.md:1-52](), [.github/ISSUE_TEMPLATE/feature_request.md:1-27]()

## Contribution Workflow

The general process for contributing to Silero VAD follows these steps:

```mermaid
flowchart LR
    subgraph "Preparation"
        A["Fork Repository"] --> B["Clone Repository"]
        B --> C["Set Up Environment"]
    end
    
    subgraph "Development"
        C --> D["Create Branch"]
        D --> E["Make Changes"]
        E --> F["Test Changes"]
        F --> G["Commit Changes"]
    end
    
    subgraph "Submission"
        G --> H["Push to Fork"]
        H --> I["Create Pull Request"]
        I --> J["Address Feedback"]
        J --> K["Merged!"]
    end
```

Sources: [README.md:1-179]()

## Repository Structure

Understanding the repository structure is essential for effective contributions. The following diagram shows the key directories and files mapped to their contribution areas:

**Repository Structure by Contribution Area**

```mermaid
graph TD
    subgraph "Core Python Package - src/silero_vad/"
        A["__init__.py<br/>load_silero_vad function"]
        B["utils.py<br/>read_audio, save_audio, collect_chunks"]
        C["utils_vad.py<br/>get_speech_timestamps, VADIterator"]
        D["model.py<br/>OnnxWrapper class"]
    end
    
    subgraph "Model Assets - files/"
        E["silero_vad.onnx<br/>ONNX runtime model"]
        F["silero_vad.jit<br/>TorchScript model"] 
    end
    
    subgraph "Build & Distribution"
        G["pyproject.toml<br/>Project configuration"]
        H["hubconf.py<br/>torch.hub integration"]
    end
    
    subgraph "Language Examples - examples/"
        I["cpp/<br/>ONNX Runtime + LibTorch"]
        J["go/<br/>ONNX Runtime bindings"]
        K["java*/<br/>JNI implementations"]
        L["csharp/<br/>.NET ONNX Runtime"]
        M["rust-example/<br/>ort crate usage"]
        N["haskell/<br/>Functional approach"]
    end
    
    subgraph "Development Tools"
        O["datasets/<br/>Training data structure"]
        P["tuning/<br/>Model optimization"]
        Q[".github/<br/>Issue templates, workflows"]
    end
    
    A --> E
    A --> F
    B --> C
    C --> D
    G --> A
    H --> A
```

**Key Contribution Areas by File Path**

| Area | Primary Files | Key Classes/Functions |
|------|---------------|----------------------|
| Core VAD Logic | `src/silero_vad/utils_vad.py` | `get_speech_timestamps`, `VADIterator` |
| Audio Processing | `src/silero_vad/utils.py` | `read_audio`, `save_audio`, `collect_chunks` |
| Model Loading | `src/silero_vad/__init__.py`, `src/silero_vad/model.py` | `load_silero_vad`, `OnnxWrapper` |
| Package Distribution | `pyproject.toml`, `hubconf.py` | Project metadata, torch.hub functions |
| Language Bindings | `examples/*/` | Platform-specific implementations |

Sources: [pyproject.toml:1-36](), [src/silero_vad/__init__.py](), [src/silero_vad/utils.py](), [src/silero_vad/utils_vad.py]()

## Setting Up Your Development Environment

Before contributing code, set up your development environment according to the project specifications defined in `pyproject.toml`:

**Development Environment Requirements**

```mermaid
flowchart TD
    subgraph "System Requirements"
        A["Python ≥3.8<br/>(3.8-3.12 supported)"]
        B["1GB+ RAM"]
        C["CPU with AVX/AVX2/AVX-512"]
    end
    
    subgraph "Core Dependencies - pyproject.toml"
        D["torch≥1.12.0<br/>Deep learning framework"]
        E["torchaudio≥0.12.0<br/>Audio I/O operations"]
        F["onnxruntime≥1.16.1<br/>Cross-platform inference"]
    end
    
    subgraph "Audio Backend (choose one)"
        G["FFmpeg<br/>Recommended for most users"]
        H["sox_io<br/>Linux/Unix systems"]
        I["soundfile<br/>Pure Python option"]
    end
    
    subgraph "Development Tools"
        J["Git<br/>Version control"]
        K["Text Editor/IDE<br/>Code editing"]
        L["Terminal<br/>Command line access"]
    end
    
    A --> D
    D --> E
    E --> F
    F --> G
    F --> H
    F --> I
```

**Installation Steps**

1. **Fork and Clone Repository**:
   ```bash
   git clone https://github.com/your-username/silero-vad.git
   cd silero-vad
   ```

2. **Set Up Python Environment**:
   ```bash
   # Create virtual environment (recommended)
   python -m venv silero-dev
   source silero-dev/bin/activate  # Windows: silero-dev\Scripts\activate
   ```

3. **Install Dependencies from pyproject.toml**:
   ```bash
   # Install core dependencies
   pip install torch>=1.12.0 torchaudio>=0.12.0 onnxruntime>=1.16.1
   
   # Install in development mode
   pip install -e .
   ```

4. **Install Audio Backend**:
   ```bash
   # Option 1: FFmpeg (recommended)
   conda install -c conda-forge 'ffmpeg<7'
   
   # Option 2: sox_io (Linux/Unix)
   sudo apt-get install sox libsox-fmt-all
   
   # Option 3: soundfile
   pip install soundfile
   ```

5. **Verify Installation**:
   ```bash
   python -c "import silero_vad; print('Installation successful')"
   ```

**Testing Your Setup**

Run basic functionality tests to ensure your environment is working:

```bash
# Test model loading
python -c "
import silero_vad
model, utils = silero_vad.load_silero_vad()
print('Model loaded successfully')
"

# Test audio processing
python -c "
import silero_vad
wav = silero_vad.read_audio('path/to/test.wav')  # Use your test file
print(f'Audio loaded: {wav.shape}')
"
```

Sources: [pyproject.toml:12-31](), [README.md:34-59]()

## Reporting Issues

### Bug Reports

When reporting bugs, please use the bug report template and include:

1. A clear description of the issue
2. Steps to reproduce
3. Expected behavior
4. Environment information (OS, Python version, PyTorch version, etc.)
5. Any relevant code samples or error messages

To report a bug, create a new issue using the bug report template in the GitHub repository.

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-52]()

### Feature Requests

When requesting features, please use the feature request template and include:

1. A clear description of the proposed feature
2. The motivation behind the feature
3. Potential implementation approaches
4. Alternative solutions you've considered

Sources: [.github/ISSUE_TEMPLATE/feature_request.md:1-27]()

### Questions and Support

For general questions or support:

1. First, check the [wiki](https://github.com/snakers4/silero-models/wiki) to see if your question is already answered
2. If not, create a new issue using the questions/help/support template

Sources: [.github/ISSUE_TEMPLATE/questions---help---support.md:1-12]()

## Code Contributions

### Core Components

When contributing to core components, focus on the specific modules and their responsibilities:

**Core Module Structure and Contribution Areas**

```mermaid
flowchart TD
    subgraph "src/silero_vad/__init__.py"
        A["load_silero_vad()<br/>Main entry point"]
        B["torch.hub integration<br/>Hub loading functions"]
    end
    
    subgraph "src/silero_vad/utils_vad.py"
        C["get_speech_timestamps()<br/>Batch processing"]
        D["VADIterator class<br/>Streaming processing"]
        E["collect_chunks()<br/>Speech extraction"]
        F["drop_chunks()<br/>Silence removal"]
    end
    
    subgraph "src/silero_vad/utils.py"
        G["read_audio()<br/>File I/O operations"]
        H["save_audio()<br/>Audio output"]
        I["validate_input()<br/>Input validation"]
    end
    
    subgraph "src/silero_vad/model.py"
        J["OnnxWrapper class<br/>ONNX Runtime interface"]
        K["Model validation<br/>Format checking"]
    end
    
    A --> J
    C --> J
    D --> J
    C --> E
    C --> F
    G --> C
    G --> D
    E --> H
```

**Core Component Contribution Guidelines**

| Component | File Path | Key Functions/Classes | Contribution Focus |
|-----------|-----------|----------------------|-------------------|
| **Model Loading** | `src/silero_vad/__init__.py` | `load_silero_vad()` | Model format support, error handling |
| **VAD Processing** | `src/silero_vad/utils_vad.py` | `get_speech_timestamps()`, `VADIterator` | Algorithm improvements, performance |
| **Audio I/O** | `src/silero_vad/utils.py` | `read_audio()`, `save_audio()` | Format support, backend compatibility |
| **ONNX Interface** | `src/silero_vad/model.py` | `OnnxWrapper` | Runtime optimization, compatibility |

**Code Quality Standards**

1. **Maintain Compatibility**: Both ONNX and JIT model formats must work
2. **Input Validation**: Add proper validation in `validate_input()` functions
3. **Error Handling**: Use descriptive error messages with context
4. **Performance**: Profile changes, especially for `VADIterator` streaming use cases
5. **Documentation**: Update docstrings following existing format
6. **Testing**: Test with various audio formats and sampling rates

### Language Integrations

Contributing to language integrations requires understanding the model deployment architecture and specific implementation patterns for each language.

**Model Format to Language Implementation Mapping**

```mermaid
graph TD
    subgraph "Model Assets"
        A["silero_vad.onnx<br/>Cross-platform ONNX model"]
        B["silero_vad.jit<br/>PyTorch TorchScript model"]
    end
    
    subgraph "Python Implementations"
        C["load_silero_vad()<br/>Primary Python interface"]
        D["OnnxWrapper class<br/>ONNX Runtime binding"]
        E["JIT model loading<br/>torch.jit.load()"]
    end
    
    subgraph "Native Language Bindings"
        F["examples/cpp/<br/>ONNX Runtime C++ API"]
        G["examples/cpp_libtorch/<br/>LibTorch C++ API"]
        H["examples/go/<br/>onnxruntime-go bindings"]
        I["examples/java*/<br/>ONNX Runtime Java API"]
        J["examples/csharp/<br/>Microsoft.ML.OnnxRuntime"]
        K["examples/rust-example/<br/>ort crate"]
        L["examples/haskell/<br/>silero-vad package"]
    end
    
    A --> F
    A --> H
    A --> I
    A --> J
    A --> K
    A --> L
    
    B --> C
    B --> G
    
    C --> D
    C --> E
```

**Language-Specific Contribution Guidelines**

| Language | Directory | Key Dependencies | Implementation Notes |
|----------|-----------|------------------|---------------------|
| **C++** | `examples/cpp/` | ONNX Runtime C++ API | Use `Ort::Session`, handle memory management |
| **C++ LibTorch** | `examples/cpp_libtorch/` | LibTorch C++ API | Use `torch::jit::load()`, tensor operations |
| **Go** | `examples/go/` | `onnxruntime-go` | Interface with ONNX Runtime via CGO |
| **Java** | `examples/java*/` | ONNX Runtime Java | Use `OrtSession`, handle JNI memory |
| **C#** | `examples/csharp/` | `Microsoft.ML.OnnxRuntime` | .NET Standard 2.0+ compatibility |
| **Rust** | `examples/rust-example/` | `ort` crate | Safe Rust bindings to ONNX Runtime |
| **Haskell** | `examples/haskell/` | Custom bindings | Functional interface design |

**Contributing to Language Integrations**

When adding or improving language integrations:

1. **Model Loading Pattern**: Follow the established pattern of loading `silero_vad.onnx` or `silero_vad.jit`
2. **Audio Preprocessing**: Implement 16kHz sampling rate conversion and normalization
3. **Inference Interface**: Maintain consistent input/output formats across languages
4. **Error Handling**: Handle model loading failures, audio format issues, and runtime errors
5. **Memory Management**: Properly manage memory allocation/deallocation for native libraries
6. **Documentation**: Include setup instructions, dependencies, and usage examples

Sources: [examples/cpp/](), [examples/go/](), [examples/java/](), [examples/csharp/](), [examples/rust-example/](), [examples/haskell/]()

## Documentation Contributions

Good documentation is essential for the project. When contributing to documentation:

1. **Accuracy**: Ensure information is accurate and up-to-date
2. **Clarity**: Write clear, concise explanations
3. **Examples**: Include practical examples
4. **Formatting**: Follow the existing documentation format
5. **Links**: Include links to related resources

### Wiki Contributions

The wiki is a comprehensive resource for users. Contributions to the wiki should:

1. Be organized and structured
2. Include diagrams where helpful
3. Provide code examples
4. Explain concepts at an appropriate technical level
5. Be accessible to users with different levels of expertise

## Development Workflow

The development workflow follows standard GitHub practices with specific considerations for the silero-vad project:

**Development Process Flow**

```mermaid
flowchart LR
    subgraph "Local Development"
        A["Fork Repository"] --> B["git clone"]
        B --> C["Create Feature Branch<br/>git checkout -b feature-name"]
        C --> D["Make Changes<br/>Edit code/docs"]
        D --> E["Test Changes<br/>Run validation"]
    end
    
    subgraph "Quality Assurance"
        E --> F["Test Core Functions<br/>load_silero_vad, get_speech_timestamps"]
        F --> G["Test Audio I/O<br/>read_audio, save_audio"]
        G --> H["Validate Model Loading<br/>ONNX and JIT formats"]
        H --> I["Check Documentation<br/>Docstrings, examples"]
    end
    
    subgraph "Submission"
        I --> J["Commit Changes<br/>git commit -m 'description'"]
        J --> K["Push to Fork<br/>git push origin feature-name"]
        K --> L["Create Pull Request<br/>Via GitHub interface"]
        L --> M["Address Review Feedback"]
        M --> N["Merge to Main"]
    end
```

**Testing Checklist for Contributors**

Before submitting a pull request, verify:

| Test Area | Command/Check | Expected Outcome |
|-----------|---------------|------------------|
| **Model Loading** | `model, utils = load_silero_vad()` | No errors, both model and utils returned |
| **ONNX Compatibility** | `load_silero_vad(onnx=True)` | ONNX model loads successfully |
| **JIT Compatibility** | `load_silero_vad(onnx=False)` | JIT model loads successfully |
| **Audio Processing** | `read_audio('test.wav')` | Audio tensor with correct shape |
| **VAD Functionality** | `get_speech_timestamps(wav, model)` | Speech timestamps returned |
| **Streaming** | `VADIterator(model)` | Iterator initializes correctly |

## Communication Channels

Development discussions and support:

1. **GitHub Issues**: Primary channel for bug reports, feature requests, and questions
2. **Pull Request Reviews**: Code review discussions happen in PR comments  
3. **Telegram Chat**: [Silero Speech telegram chat](https://t.me/silero_speech) for real-time discussion
4. **Email**: Technical inquiries to [hello@silero.ai](mailto:hello@silero.ai)
5. **GitHub Discussions**: For broader architectural discussions

**Issue Templates Available**

- Bug Report: `.github/ISSUE_TEMPLATE/bug_report.md`
- Feature Request: `.github/ISSUE_TEMPLATE/feature_request.md`  
- Questions/Help/Support: `.github/ISSUE_TEMPLATE/questions---help---support.md`

Sources: [README.md:146-153](), [.github/ISSUE_TEMPLATE/]()

## Code of Conduct

All contributors are expected to adhere to the project's Code of Conduct, which promotes a respectful and inclusive environment for all participants.

The Code of Conduct covers:
- Using welcoming and inclusive language
- Being respectful of differing viewpoints
- Gracefully accepting constructive criticism
- Focusing on what is best for the community
- Showing empathy towards others

Unacceptable behavior includes harassment, trolling, derogatory comments, and other unprofessional conduct.

Sources: [CODE_OF_CONDUCT.md:1-76]()

## Citation

If you contribute to the project and it becomes part of a publication, please use the following citation format:

```
@misc{Silero VAD,
  author = {Silero Team},
  title = {Silero VAD: pre-trained enterprise-grade Voice Activity Detector (VAD), Number Detector and Language Classifier},
  year = {2024},
  publisher = {GitHub},
  journal = {GitHub repository},
  howpublished = {\url{https://github.com/snakers4/silero-vad}},
  commit = {insert_some_commit_here},
  email = {hello@silero.ai}
}
```

Sources: [README.md:154-168]()