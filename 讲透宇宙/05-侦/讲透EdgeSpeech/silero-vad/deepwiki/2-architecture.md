<!-- source: DeepWiki mcp.deepwiki.com · repo snakers4/silero-vad · page 2 Architecture · fetched 2026-11-25 -->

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

