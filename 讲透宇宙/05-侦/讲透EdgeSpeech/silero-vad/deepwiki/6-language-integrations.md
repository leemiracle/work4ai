<!-- source: DeepWiki mcp.deepwiki.com · repo snakers4/silero-vad · page 6 Language Integrations · fetched 2026-11-25 -->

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

