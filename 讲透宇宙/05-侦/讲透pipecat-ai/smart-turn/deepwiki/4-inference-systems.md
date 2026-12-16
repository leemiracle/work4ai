<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/smart-turn · page 4 Inference Systems · fetched 2026-11-25 -->

## Performance Characteristics

| Metric | predict_endpoint() | record_and_predict() | predict.py |
|--------|-------------------|---------------------|------------|
| Inference Latency | ~50ms (logged) | ~50ms + VAD | ~50ms + file I/O |
| Memory Footprint | 8MB (INT8 model) + 1 audio buffer | 8MB model + VAD model + buffers | 8MB model + librosa |
| Threading | Single-threaded ONNX | Single-threaded ONNX + VAD | Single-threaded |
| Input Processing | In-memory array | PyAudio stream chunks | File loading + resampling |

**Timing Measurement** [record_and_predict.py:184-194]():
```python
t0 = time.perf_counter()
result = predict_endpoint(segment_audio_f32)
dt_ms = (time.perf_counter() - t0) * 1000.0
```

**Resource Configuration:**
- ONNX Runtime: `inter_op_num_threads=1` [inference.py:10]()
- Silero VAD: `inter_op_num_threads=1`, `intra_op_num_threads=1` [record_and_predict.py:43-44]()
- Execution: CPU-only (`CPUExecutionProvider`)

Sources: [inference.py:7-15](), [record_and_predict.py:42-46](), [record_and_predict.py:184-194]()

## Dependencies

The inference system requires the following packages [requirements_inference.txt:1-9]():

| Package | Purpose | Used In |
|---------|---------|---------|
| `numpy` | Array operations | All modules |
| `onnxruntime` | Model inference | `inference.py`, `record_and_predict.py` |
| `transformers` | WhisperFeatureExtractor | `inference.py` |
| `librosa` | Audio file loading | `predict.py` |
| `soundfile` | Audio I/O backend | `predict.py` |
| `pyaudio` | Microphone capture | `record_and_predict.py` |

Sources: [requirements_inference.txt:1-9]()
# Inference Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference.py](inference.py)
- [predict.py](predict.py)
- [record_and_predict.py](record_and_predict.py)
- [requirements_inference.txt](requirements_inference.txt)

</details>



This document provides an overview of the different inference approaches available in the Smart Turn system and their use cases. The Smart Turn inference systems enable turn detection predictions from audio input through multiple pathways, supporting both batch file processing and real-time audio streams.

For detailed technical implementation of core inference functionality, see [Standard Inference](#4.1). For real-time audio processing with voice activity detection, see [Real-time Audio Processing](#4.2). For integration patterns and deployment options, see [Integration Options](#5).

## Inference Approaches Overview

The Smart Turn system provides two primary inference approaches, each optimized for different use cases:

| Approach | Primary File | Input Type | Use Case | VAD Integration |
|----------|--------------|------------|----------|-----------------|
| Standard Inference | `inference.py` | Audio arrays or files | Batch processing, API integration | No |
| Real-time Processing | `record_and_predict.py` | Live microphone stream | Interactive applications | Yes (SileroVAD) |

### Standard Inference Pipeline

**Core Inference Flow**
```mermaid
flowchart LR
    subgraph "Audio Input"
        AudioArray["audio_array (numpy)"]
        AudioFile["Audio Files"]
    end
    
    subgraph "inference.py"
        PredictEndpoint["predict_endpoint()"]
        TruncateAudio["truncate_audio_to_last_n_seconds()"]
        FeatureExtractor["WhisperFeatureExtractor"]
        OnnxSession["ort.InferenceSession"]
    end
    
    subgraph "Output"
        Result["{'prediction': 0|1, 'probability': float}"]
    end
    
    AudioArray --> PredictEndpoint
    AudioFile --> predict_py["predict.py"] --> PredictEndpoint
    
    PredictEndpoint --> TruncateAudio
    TruncateAudio --> FeatureExtractor
    FeatureExtractor --> OnnxSession
    OnnxSession --> Result
```

Sources: [inference.py:29-72](), [predict.py:1-49]()

### Real-time Processing Pipeline

**Real-time Audio Processing Flow**
```mermaid
flowchart TB
    subgraph "Audio Capture"
        PyAudio["pyaudio.PyAudio"]
        Stream["stream.read(CHUNK)"]
    end
    
    subgraph "record_and_predict.py"
        SileroVAD["SileroVAD.prob()"]
        PreBuffer["deque(maxlen=pre_chunks)"]
        Segmentation["Speech Segmentation Logic"]
        ProcessSegment["_process_segment()"]
    end
    
    subgraph "Core Inference"
        PredictEndpoint2["predict_endpoint()"]
        InferenceEngine["inference.py"]
    end
    
    PyAudio --> Stream
    Stream --> SileroVAD
    SileroVAD --> PreBuffer
    PreBuffer --> Segmentation
    Segmentation --> ProcessSegment
    ProcessSegment --> PredictEndpoint2
    PredictEndpoint2 --> InferenceEngine
```

Sources: [record_and_predict.py:94-198](), [record_and_predict.py:38-84]()

## System Architecture

**Inference Systems in Context**
```mermaid
graph TB
    subgraph "ONNX Model Infrastructure"
        OnnxModel["smart-turn-v3.0.onnx"]
        SessionBuilder["build_session()"]
        SessionOptions["ort.SessionOptions"]
    end
    
    subgraph "Core Inference Layer"
        InferencePy["inference.py"]
        PredictEndpoint["predict_endpoint()"]
        FeatureExtract["WhisperFeatureExtractor"]
    end
    
    subgraph "Application Interfaces"
        StandardInf["Standard Inference"]
        RealtimeInf["Real-time Processing"]
        FileInf["File Processing"]
    end
    
    subgraph "External Dependencies"
        SileroVAD["SileroVAD"]
        PyAudioLib["PyAudio"]
        LibrosaLib["librosa"]
    end
    
    OnnxModel --> SessionBuilder
    SessionBuilder --> PredictEndpoint
    FeatureExtract --> PredictEndpoint
    
    PredictEndpoint --> StandardInf
    PredictEndpoint --> RealtimeInf
    PredictEndpoint --> FileInf
    
    SileroVAD --> RealtimeInf
    PyAudioLib --> RealtimeInf
    LibrosaLib --> FileInf
    
    InferencePy --> StandardInf
    InferencePy --> RealtimeInf
    InferencePy --> FileInf
```

Sources: [inference.py:1-82](), [record_and_predict.py:1-199](), [predict.py:1-49]()

## Audio Processing Requirements

All inference approaches share common audio preprocessing requirements to ensure compatibility with the Smart Turn v3 model:

| Requirement | Value | Implementation |
|-------------|-------|----------------|
| Sample Rate | 16 kHz | Automatic resampling in `predict.py` |
| Audio Format | Float32, mono | Conversion in preprocessing |
| Duration | 8 seconds max | `truncate_audio_to_last_n_seconds()` |
| Padding | Zero-pad if < 8s | `truncate_audio_to_last_n_seconds()` |
| Normalization | [-1, 1] range | WhisperFeatureExtractor |

**Audio Preprocessing Flow**
```mermaid
flowchart LR
    subgraph "Input Validation"
        RawAudio["Raw Audio Input"]
        SampleRateCheck["Sample Rate Check"]
        FormatCheck["Format Validation"]
    end
    
    subgraph "preprocessing"
        Resample["Resample to 16kHz"]
        ToFloat32["Convert to float32"]
        Normalize["Normalize to [-1,1]"]
        TruncPad["Truncate/Pad to 8s"]
    end
    
    subgraph "Feature Extraction"
        WhisperFE["WhisperFeatureExtractor"]
        MelSpectro["Mel Spectrogram Features"]
    end
    
    RawAudio --> SampleRateCheck
    SampleRateCheck --> Resample
    Resample --> ToFloat32
    ToFloat32 --> Normalize
    Normalize --> TruncPad
    TruncPad --> WhisperFE
    WhisperFE --> MelSpectro
```

Sources: [inference.py:17-26](), [inference.py:46-54](), [predict.py:22-34]()

## Use Case Mapping

### Batch Processing
- **Implementation**: `predict.py` + `inference.py`
- **Use Case**: Processing pre-recorded audio files
- **Input**: File paths to audio files
- **Output**: Turn completion predictions
- **Latency**: Optimized for throughput, not real-time

### Real-time Applications
- **Implementation**: `record_and_predict.py` + `inference.py`
- **Use Case**: Live voice applications, interactive systems
- **Input**: Microphone audio stream
- **Output**: Live turn detection events
- **Latency**: Optimized for low latency (< 100ms inference)

### API Integration
- **Implementation**: Direct `inference.py` usage
- **Use Case**: Embedding in larger applications
- **Input**: Numpy arrays from application audio pipeline
- **Output**: Structured prediction results
- **Latency**: Configurable based on application needs

## Performance Characteristics

| Metric | Standard Inference | Real-time Processing |
|--------|-------------------|---------------------|
| Inference Time | ~50ms | ~50ms + VAD overhead |
| Memory Usage | Model + single audio buffer | Model + VAD + audio buffers |
| CPU Usage | ONNX inference only | ONNX + VAD + audio capture |
| Throughput | High (batch processing) | Real-time (16kHz audio rate) |

Sources: [record_and_predict.py:184-194](), [inference.py:29-72]()

---

