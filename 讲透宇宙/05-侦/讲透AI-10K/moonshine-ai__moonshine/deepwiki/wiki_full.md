# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a high-level introduction to the Moonshine ASR (Automatic Speech Recognition) repository, its purpose as a fast and accurate speech-to-text system optimized for resource-constrained devices, and an overview of available models and backends. For detailed installation instructions, see [Getting Started](#2). For specific model documentation, see [Model Variants](#3). For backend-specific implementation details, see [Backends and Deployment](#4).

## What is Moonshine

Moonshine is a family of encoder-decoder speech-to-text models designed for fast and accurate automatic speech recognition on resource-constrained devices. The system achieves word-error rates (WER) comparable to or better than OpenAI's Whisper models while processing audio **5x-15x faster** and using significantly fewer parameters. This performance advantage stems from Moonshine's variable-length processing architecture, which scales compute requirements with input audio duration rather than processing all audio as fixed 30-second chunks.

The repository provides two primary Python packages:
- `useful-moonshine`: Keras/TensorFlow-based implementation for model development and experimentation
- `useful-moonshine-onnx`: ONNX Runtime-based implementation for production deployment on edge devices

Sources: [README.md:1-174]()

## Key Characteristics

| Characteristic | Description |
|---------------|-------------|
| **Parameter Efficiency** | Tiny: 27M params (~190MB), Base: 62M params (~400MB) |
| **Processing Speed** | 5x-15x faster than Whisper on comparable hardware |
| **Variable-Length Processing** | Compute scales with input duration; shorter audio processes faster |
| **Audio Segment Support** | Accepts audio segments between 0.1s and 64s |
| **Language Support** | 8 languages: English, Arabic, Chinese, Japanese, Korean, Spanish, Ukrainian, Vietnamese |
| **Accuracy** | Tiny English: 12.66% WER (vs Whisper Tiny: 12.81% WER); Base English: 10.07% WER (vs Whisper Base: 10.32% WER) |

The variable-length processing is particularly significant for real-time applications. Unlike Whisper's fixed 30-second processing window, Moonshine can process a 1-second audio segment in approximately 0.1 seconds on appropriate hardware, enabling responsive live transcription.

Sources: [README.md:9-13](), [README.md:17-32]()

## System Architecture

The following diagram maps the high-level system architecture to specific code entities in the repository:

**Moonshine System Architecture with Code Entities**

```mermaid
graph TB
    subgraph "Python Packages"
        MOON["useful-moonshine<br/>(moonshine/setup.py)<br/>Keras/TF Implementation"]
        ONNX_PKG["useful-moonshine-onnx<br/>(moonshine-onnx/setup.py)<br/>ONNX Runtime"]
    end
    
    subgraph "Model Implementations"
        KERAS_MODEL["moonshine.model<br/>MoonshineModel class<br/>AudioPreprocessor<br/>Encoder + Decoder"]
        ONNX_MODEL["moonshine_onnx.model<br/>MoonshineOnnxModel class<br/>preprocess.onnx<br/>encode.onnx<br/>uncached_decode.onnx<br/>cached_decode.onnx"]
    end
    
    subgraph "High-Level APIs"
        TRANSCRIBE_KERAS["moonshine.transcribe()<br/>load_model()<br/>load_audio()"]
        TRANSCRIBE_ONNX["moonshine_onnx.transcribe()<br/>MoonshineOnnxModel.generate()"]
    end
    
    subgraph "Model Assets"
        TOKENIZER["tokenizer.json<br/>32768 tokens"]
        WEIGHTS["Model Weights<br/>HuggingFace Hub<br/>UsefulSensors/moonshine-*"]
    end
    
    subgraph "Demo Applications"
        LIVE["demo/live_captions.py<br/>silero-vad + sounddevice"]
        WEB_RTC["demo/live_captions_web.py<br/>FastRTC + Gradio"]
        BROWSER["moonshine-web/<br/>onnxruntime-web<br/>moonshine.js"]
    end
    
    MOON --> KERAS_MODEL
    ONNX_PKG --> ONNX_MODEL
    
    KERAS_MODEL --> TRANSCRIBE_KERAS
    ONNX_MODEL --> TRANSCRIBE_ONNX
    
    TRANSCRIBE_KERAS --> TOKENIZER
    TRANSCRIBE_ONNX --> TOKENIZER
    
    ONNX_MODEL --> WEIGHTS
    KERAS_MODEL --> WEIGHTS
    
    TRANSCRIBE_ONNX --> LIVE
    TRANSCRIBE_ONNX --> WEB_RTC
    ONNX_MODEL --> BROWSER
```

The architecture separates model implementation (Keras/TensorFlow vs ONNX) from the high-level transcription APIs, allowing the same models to be deployed through different backends. The `transcribe()` function provides a unified interface across both packages, abstracting audio loading, preprocessing, model inference, and tokenization.

Sources: [README.md:36-49](), [README.md:52-62](), [README.md:79-96]()

## Available Models

Moonshine provides 9 model variants across 8 languages. The models fall into two size categories: **tiny** (27M parameters) and **base** (62M parameters).

**English Models**

| Model Name | Parameters | Size | WER | Whisper Comparison |
|-----------|-----------|------|-----|-------------------|
| `moonshine/tiny` | 27M | ~190MB | 12.66% | Better than Whisper Tiny (12.81%) |
| `moonshine/base` | 62M | ~400MB | 10.07% | Better than Whisper Base (10.32%) |

**Non-English Models**

| Model Name | Language | Tag | Parameters | CER/WER | Whisper Tiny | Whisper Base |
|-----------|----------|-----|-----------|---------|-------------|-------------|
| `moonshine/tiny-ar` | Arabic | `ar` | 27M | 24.76% CER | 52.40% | 48.25% |
| `moonshine/tiny-zh` | Chinese | `zh` | 27M | 32.77% CER | 68.51% | 59.13% |
| `moonshine/tiny-ja` | Japanese | `ja` | 27M | 15.69% CER | 96.71% | 72.69% |
| `moonshine/tiny-ko` | Korean | `ko` | 27M | 9.85% CER | 23.92% | 15.93% |
| `moonshine/base-es` | Spanish | `es` | 62M | TBA | - | - |
| `moonshine/tiny-uk` | Ukrainian | `uk` | 27M | 19.70% WER | 66.77% | 48.56% |
| `moonshine/tiny-vi` | Vietnamese | `vi` | 27M | 15.92% WER | 96.4% | 52.79% |

Non-English Moonshine Tiny models significantly outperform Whisper Small (244M params, 9x larger) and Whisper Medium (769M params, 28x larger) on their respective languages.

Sources: [README.md:15-32]()

## Deployment Options

The following diagram shows the relationship between model variants, backend implementations, and deployment targets:

**Deployment Paths and Backend Support**

```mermaid
graph LR
    subgraph "Model Variants"
        EN["English Models<br/>tiny, base"]
        NON_EN["Non-English Models<br/>tiny-ar, tiny-zh, etc."]
    end
    
    subgraph "Backend Implementations"
        TF["Transformers<br/>AutoProcessor +<br/>MoonshineForConditional<br/>Generation"]
        ONNX_RT["ONNX Runtime<br/>moonshine_onnx<br/>MoonshineOnnxModel"]
        KERAS["Keras/TF<br/>moonshine.load_model<br/>DEPRECATED"]
        CT2["CTranslate2<br/>ctranslate2 files<br/>PR pending"]
        WEB["Browser<br/>onnxruntime-web<br/>MoonshineJS"]
    end
    
    subgraph "Use Cases"
        RESEARCH["Research &<br/>Experimentation"]
        EDGE["Edge Devices<br/>Raspberry Pi"]
        BROWSER_APP["Web Applications<br/>Client-side"]
        PROD["Production<br/>Inference"]
    end
    
    EN --> TF
    EN --> ONNX_RT
    EN --> KERAS
    EN --> CT2
    EN --> WEB
    
    NON_EN --> TF
    NON_EN --> ONNX_RT
    
    TF --> RESEARCH
    ONNX_RT --> EDGE
    ONNX_RT --> PROD
    WEB --> BROWSER_APP
    CT2 --> PROD
    KERAS --> RESEARCH
```

### Backend Comparison

| Backend | English | Non-English | Speed | Primary Use Case |
|---------|---------|-------------|-------|-----------------|
| **Transformers** | ✅ | ✅ | Baseline | Research, prototyping, integration with Hugging Face ecosystem |
| **ONNX Runtime** | ✅ | ✅ | 5x-15x faster | Production deployment, edge devices, resource-constrained environments |
| **ONNX Runtime Web** | ✅ | ✅ | Browser native | Client-side web applications, privacy-focused applications |
| **CTranslate2** | ✅ | ❌ | Optimized | Specialized inference backend (pending PR merge) |
| **Keras/TF** | ✅ | ❌ | Baseline | DEPRECATED - model development only |

The **ONNX Runtime backend** (`useful-moonshine-onnx`) is the recommended choice for production deployments and on-device applications due to its performance optimizations and broad hardware support.

Sources: [README.md:34-49](), [README.md:104-139]()

## Repository Structure

**Code Organization**

```mermaid
graph TB
    subgraph "Repository Root"
        ROOT["/"]
    end
    
    subgraph "Core Package: useful-moonshine"
        MOON_DIR["moonshine/<br/>Keras/TF implementation"]
        MOON_SETUP["moonshine/setup.py"]
        MOON_MODEL["moonshine/model.py<br/>MoonshineModel<br/>Encoder, Decoder"]
        MOON_INIT["moonshine/__init__.py<br/>transcribe()<br/>load_model()<br/>load_audio()"]
    end
    
    subgraph "ONNX Package: useful-moonshine-onnx"
        ONNX_DIR["moonshine-onnx/"]
        ONNX_SETUP["moonshine-onnx/setup.py"]
        ONNX_MODEL["moonshine-onnx/src/model.py<br/>MoonshineOnnxModel"]
        ONNX_INIT["moonshine-onnx/src/__init__.py<br/>transcribe()"]
    end
    
    subgraph "Shared Assets"
        ASSETS["assets/<br/>tokenizer.json"]
    end
    
    subgraph "Conversion Tools"
        CONVERT["convert_to_onnx.py<br/>Keras to ONNX"]
    end
    
    subgraph "Demos"
        DEMO_DIR["demo/"]
        LIVE_PY["demo/live_captions.py"]
        WEB_RTC_PY["demo/live_captions_web.py"]
        WEB_DIR["moonshine-web/"]
    end
    
    ROOT --> MOON_DIR
    ROOT --> ONNX_DIR
    ROOT --> ASSETS
    ROOT --> CONVERT
    ROOT --> DEMO_DIR
    
    MOON_DIR --> MOON_SETUP
    MOON_DIR --> MOON_MODEL
    MOON_DIR --> MOON_INIT
    
    ONNX_DIR --> ONNX_SETUP
    ONNX_DIR --> ONNX_MODEL
    ONNX_DIR --> ONNX_INIT
    
    DEMO_DIR --> LIVE_PY
    DEMO_DIR --> WEB_RTC_PY
    DEMO_DIR --> WEB_DIR
    
    MOON_MODEL --> CONVERT
    CONVERT --> ONNX_MODEL
```

The repository is organized into two independent packages that can be installed separately:
- **moonshine/**: Core package with Keras/TensorFlow implementation
- **moonshine-onnx/**: ONNX Runtime package for production deployment

Both packages share the `assets/tokenizer.json` file and can load model weights from Hugging Face Hub. The `convert_to_onnx.py` script bridges the two implementations by converting trained Keras models to ONNX format.

Sources: [README.md:52-96]()

## Core Transcription Workflow

The following diagram bridges natural language concepts to specific code functions and classes:

**Transcription Pipeline: Code Entity Flow**

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant API as "transcribe()<br/>(moonshine.__init__<br/>or moonshine_onnx)"
    participant Loader as "load_audio()<br/>librosa integration"
    participant Model as "MoonshineModel<br/>or<br/>MoonshineOnnxModel"
    participant Preproc as "AudioPreprocessor<br/>or preprocess.onnx"
    participant Encoder as "Encoder<br/>or encode.onnx"
    participant Decoder as "Decoder.generate()<br/>or cached_decode.onnx"
    participant Tokenizer as "Tokenizer<br/>(tokenizer.json)"
    
    User->>API: "transcribe(audio_path, model_name)"
    API->>Loader: "load_audio(path)"
    Loader-->>API: "audio_array (16kHz)"
    
    API->>Model: "load_model(model_name)"
    Model-->>API: "model instance"
    
    API->>Preproc: "audio_array"
    Preproc-->>Encoder: "audio features"
    
    Encoder->>Encoder: "Transformer layers<br/>with RoPE attention"
    Encoder-->>Decoder: "encoder output"
    
    Decoder->>Decoder: "Autoregressive<br/>token generation<br/>(with KV cache)"
    Decoder->>Tokenizer: "token_ids"
    
    Tokenizer-->>Decoder: "text tokens"
    Decoder-->>API: "transcription text"
    API-->>User: "transcribed text"
```

Both `useful-moonshine` and `useful-moonshine-onnx` packages expose a `transcribe()` function as their primary entry point. This function orchestrates:
1. **Audio loading**: Using `load_audio()` to load and resample audio to 16kHz
2. **Model loading**: Loading the specified model variant from local assets or Hugging Face Hub
3. **Preprocessing**: Converting raw audio to features via strided convolutions
4. **Encoding**: Processing features through transformer layers with rotary position embeddings (RoPE)
5. **Decoding**: Autoregressive token generation with KV caching for efficiency
6. **Tokenization**: Converting token IDs to human-readable text using `tokenizer.json`

Sources: [README.md:88-98]()

## Model Architecture Overview

Moonshine implements an encoder-decoder architecture with the following key components:

| Component | Implementation | Key Features |
|-----------|---------------|--------------|
| **AudioPreprocessor** | [moonshine/model.py]() | Conv1D layers with strides [64, 3, 2], group normalization |
| **Encoder** | [moonshine/model.py]() | Transformer layers with RoPE attention, SwiGLU FFN. Tiny: 6 layers, Base: 8 layers |
| **Decoder** | [moonshine/model.py]() | Causal self-attention + cross-attention to encoder, cached/uncached modes |
| **RotaryEmbedding** | [moonshine/model.py]() | GPT-J style partial RoPE for positional encoding |
| **Tokenizer** | [assets/tokenizer.json]() | 32,768 token vocabulary, shared across all languages |

The ONNX implementation splits this architecture into separate executable graphs:
- `preprocess.onnx`: Audio preprocessing
- `encode.onnx`: Encoder transformer stack
- `uncached_decode.onnx`: Initial decoder pass without KV cache
- `cached_decode.onnx`: Subsequent decoder passes with KV cache for efficient autoregressive generation

For detailed architecture documentation, see [Model Architecture](#7).

Sources: [README.md:1-174]()

## Licensing

Moonshine employs a dual licensing structure:

| Component | License | Usage Rights |
|-----------|---------|--------------|
| **English models** (`moonshine/tiny`, `moonshine/base`) | MIT License | Unrestricted use for all purposes |
| **Non-English models** (`moonshine/tiny-ar`, etc.) | Moonshine AI Community License | Free for research, non-commercial, and small businesses (<$1M revenue); paid license required for large commercial entities |
| **All inference code** | MIT License | Unrestricted use for all purposes |

The Community License allows free usage for researchers, developers, hobbyists, and businesses with less than $1 million in annual revenue. Larger commercial entities require a paid license. See [Licensing and Usage](#10) for complete details.

Sources: [README.md:141-146]()

## Getting Started

To begin using Moonshine, install the ONNX package for production deployment:

```bash
pip install useful-moonshine-onnx@git+https://git@github.com/moonshine-ai/moonshine.git#subdirectory=moonshine-onnx
```

Basic transcription example:

```python
import moonshine_onnx

# Transcribe an audio file
result = moonshine_onnx.transcribe('path/to/audio.wav', 'moonshine/tiny')
print(result)  # ['transcribed text']
```

For Hugging Face Transformers integration:

```python
from transformers import AutoProcessor, MoonshineForConditionalGeneration

processor = AutoProcessor.from_pretrained("UsefulSensors/moonshine-tiny")
model = MoonshineForConditionalGeneration.from_pretrained("UsefulSensors/moonshine-tiny")

# Process audio and generate transcription
inputs = processor(audio_array, return_tensors="pt")
generated_ids = model.generate(**inputs)
transcription = processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
```

For complete installation instructions, see [Getting Started](#2). For live transcription demos, see [Demo Applications](#9).

Sources: [README.md:64-98](), [README.md:104-127]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [android/moonshine-jni/moonshine-jni.cpp](android/moonshine-jni/moonshine-jni.cpp)
- [build.gradle.kts](build.gradle.kts)
- [core/CMakeLists.txt](core/CMakeLists.txt)
- [core/benchmark.cpp](core/benchmark.cpp)
- [core/moonshine-cpp-test.cpp](core/moonshine-cpp-test.cpp)
- [core/moonshine-cpp.h](core/moonshine-cpp.h)
- [examples/android/Transcriber/gradle/libs.versions.toml](examples/android/Transcriber/gradle/libs.versions.toml)
- [images/moonshine-voice-architecture.png](images/moonshine-voice-architecture.png)
- [python/pyproject.toml](python/pyproject.toml)
- [python/setup.py](python/setup.py)

</details>



This page describes the overall system architecture of Moonshine Voice: the C++ core library, the ONNX Runtime inference layer, the language binding hierarchy, and the event-driven processing model. For detailed documentation on individual subsystems, see [Core C++ Library](#2.1), [Processing Pipeline](#2.2), and [ONNX Runtime Integration](#2.3). For API usage, see [Python API](#4), [Swift API](#5), [Android API](#6), and [C++ API](#7).

---

## Overview

Moonshine Voice is structured as a portable C++ core that runs on all supported platforms, exposed through a stable C API, with thin idiomatic wrappers for each supported language. All inference is handled via ONNX Runtime, which abstracts hardware differences across x86, ARM, and mobile targets.

**Layered structure (bottom to top):**

1. **ONNX Runtime** — cross-platform inference engine, vendored as pre-built binaries
2. **libmoonshine** — C++ core: VAD, ASR models, speaker identification, intent recognition
3. **C API** (`moonshine-c-api.h`) — stable ABI boundary; all language bindings call through this
4. **Language bindings** — Python, Swift/iOS/macOS, Android/JNI, C++ header wrapper

**Overall Architecture**

```mermaid
graph TB
  subgraph "Application Layer"
    PY["Python\n(moonshine_voice package)"]
    SW["Swift\n(MoonshineVoice XCFramework)"]
    AND["Android\n(ai.moonshine:moonshine-voice)"]
    CPP["C++\n(moonshine-cpp.h header-only)"]
  end

  subgraph "C ABI Boundary"
    CAPI["moonshine-c-api.h"]
  end

  subgraph "libmoonshine - C++ Core (core/)"
    TR["transcriber.cpp"]
    VAD["voice-activity-detector.cpp\nsilero-vad.cpp"]
    ASR["moonshine-streaming-model.cpp\nmoonshine-model.cpp"]
    SPK["speaker-embedding-model.cpp\nonline-clusterer.cpp"]
    INT["intent-recognizer.cpp\ngemma-embedding-model.cpp"]
    CAPI_IMPL["moonshine-c-api.cpp"]
    RESAMPLER["resampler.cpp"]
    CDIST["cosine-distance.cpp"]
  end

  subgraph "Inference Utilities"
    ORTUTILS["ort-utils/"]
    BINTOK["bin-tokenizer/"]
  end

  subgraph "ONNX Runtime"
    ORT["third-party/onnxruntime/"]
  end

  PY --> CAPI
  SW --> CAPI
  AND --> CAPI
  CPP --> CAPI
  CAPI --> CAPI_IMPL
  CAPI_IMPL --> TR
  TR --> VAD
  TR --> ASR
  TR --> SPK
  CAPI_IMPL --> INT
  VAD --> ORTUTILS
  ASR --> ORTUTILS
  SPK --> ORTUTILS
  INT --> ORTUTILS
  ASR --> BINTOK
  INT --> BINTOK
  ORTUTILS --> ORT
```

Sources: [core/CMakeLists.txt:44-70](), [core/moonshine-cpp.h:1-60](), [android/moonshine-jni/moonshine-jni.cpp:1-15](), [README.md:164-179]()

---

## C++ Core Library

The entire processing logic lives in `core/`. CMake assembles it into a single library target named `moonshine` ([core/CMakeLists.txt:63-70]()). The output is a shared library on Linux, macOS, and Android; a static framework on iOS and Windows.

### Source Modules

| File | Responsibility |
|---|---|
| `moonshine-c-api.cpp` | Implements all public C API functions declared in `moonshine-c-api.h` |
| `transcriber.cpp` | Orchestrates the full pipeline: VAD → ASR → speaker ID → event dispatch |
| `moonshine-streaming-model.cpp` | Streaming ASR with KV caching (encoder, adapter, decoder sessions) |
| `moonshine-model.cpp` | Non-streaming (batch) encoder-decoder ASR model |
| `voice-activity-detector.cpp` | Segments continuous audio into speech regions using configurable thresholds |
| `silero-vad.cpp` | Runs the Silero VAD ONNX model as a sub-component of the detector |
| `resampler.cpp` | Resamples arbitrary input sample rates to the 16 kHz required by models |
| `speaker-embedding-model.cpp` / `speaker-embedding-model-data.cpp` | Generates per-segment speaker embeddings (model weights are compiled in) |
| `online-clusterer.cpp` | Assigns speaker IDs using a Sequential Leader online clustering algorithm |
| `gemma-embedding-model.cpp` | Generates sentence embeddings (Gemma-based) for intent matching |
| `intent-recognizer.cpp` | Compares utterance embeddings to registered trigger phrases via cosine distance |
| `cosine-distance.cpp` | Utility: cosine distance computation used by intent recognizer and clusterer |

Sub-libraries compiled separately and linked into `moonshine`:

| Directory | Role |
|---|---|
| `core/ort-utils/` | Helpers for OrtSession lifecycle: loading, running, and freeing ONNX sessions |
| `core/bin-tokenizer/` | Decodes byte-level token sequences from ASR model output into UTF-8 strings |

Sources: [core/CMakeLists.txt:44-58](), [core/CMakeLists.txt:27-35]()

---

## C API Boundary

`core/moonshine-c-api.h` is the single point of integration for all language bindings. It exposes C-linkage functions that cover:

- Transcriber lifecycle: `moonshine_load_transcriber_from_files`, `moonshine_free_transcriber`
- Non-streaming transcription: `moonshine_transcribe_without_streaming`
- Stream management: `moonshine_create_stream`, `moonshine_start_stream`, `moonshine_stop_stream`, `moonshine_free_stream`
- Audio ingestion: `moonshine_transcribe_add_audio_to_stream`
- Transcription polling: `moonshine_transcribe_stream`
- Intent recognizer: `moonshine_load_intent_recognizer`, `moonshine_free_intent_recognizer`, `moonshine_register_intent`, `moonshine_process_utterance`

All handles are integer `int32_t` values. Error codes are returned as negative integers and mapped to strings via `moonshine_error_to_string`. This C ABI is stable across all platforms and language bindings.

Sources: [core/moonshine-cpp.h:50-60](), [android/moonshine-jni/moonshine-jni.cpp:171-232]()

---

## Language Binding Layers

**Binding Structure Diagram**

```mermaid
graph LR
  subgraph "C++ wrapper (header-only)"
    MTC["moonshine::Transcriber"]
    MTS["moonshine::Stream"]
    MTEL["moonshine::TranscriptEventListener"]
    MTE["moonshine::TranscriptEvent\n(LineStarted / LineUpdated /\nLineTextChanged / LineCompleted / Error)"]
  end

  subgraph "Python wrapper"
    PyT["moonshine_voice.Transcriber"]
    PyMT["moonshine_voice.MicTranscriber"]
    PyS["moonshine_voice.Stream"]
    PyIR["moonshine_voice.IntentRecognizer"]
  end

  subgraph "Swift wrapper"
    SwT["MoonshineVoice.Transcriber"]
    SwMT["MoonshineVoice.MicTranscriber"]
    SwS["MoonshineVoice.Stream"]
  end

  subgraph "Android / JNI"
    JNI["moonshine-jni.cpp\n(Java_ai_moonshine_voice_JNI_*)"]
    JavaT["ai.moonshine.voice.Transcriber"]
  end

  CAPI["moonshine-c-api.h"]

  MTC --> CAPI
  PyT --> CAPI
  SwT --> CAPI
  JNI --> CAPI
  JavaT --> JNI
  PyMT --> PyT
  SwMT --> SwT
  PyIR --> PyT
```

### C++ Header Wrapper (`moonshine-cpp.h`)

`core/moonshine-cpp.h` is a C++11 header-only library that wraps the C API. The main classes are:

- `moonshine::Transcriber` — owns an `int32_t handle_` and a `defaultStream_`; delegates to `moonshine_load_transcriber_from_files` on construction ([core/moonshine-cpp.h:748-758]())
- `moonshine::Stream` — holds an `int32_t handle_`; stores `objectListeners_` and `functionListeners_` vectors; calls `moonshine_transcribe_stream` on `updateTranscription()` ([core/moonshine-cpp.h:513-590]())
- `moonshine::TranscriptEventListener` — abstract base with virtual `onLineStarted`, `onLineUpdated`, `onLineTextChanged`, `onLineCompleted`, `onError`
- `moonshine::ModelArch` — enum: `TINY`, `BASE`, `TINY_STREAMING`, `BASE_STREAMING`, `SMALL_STREAMING`, `MEDIUM_STREAMING`

### Python Binding

Distributed as the `moonshine-voice` PyPI package. Python code calls the native `moonshine` shared library directly using ctypes or cffi. The package ships the `libmoonshine` shared object alongside the Python source. Classes mirror the C++ wrapper.

### Swift Binding

Distributed as the `moonshine-swift` Swift Package. It wraps a prebuilt XCFramework that bundles the static `moonshine.framework` (which includes ONNX Runtime merged in via `libtool`) for both iOS and macOS slices. Swift classes (`MoonshineVoice.Transcriber`, `MoonshineVoice.Stream`, `MoonshineVoice.MicTranscriber`) call through to `moonshine-c-api.h` via a bridging header.

### Android Binding

Published as the Maven artifact `ai.moonshine:moonshine-voice`. The JNI layer at `android/moonshine-jni/moonshine-jni.cpp` exposes functions named `Java_ai_moonshine_voice_JNI_*` that convert between Java objects and the C API structs ([android/moonshine-jni/moonshine-jni.cpp:171-232]()). `transcript_t` / `transcript_line_t` structs are marshalled to/from Java `TranscriptLine` and `Transcript` objects.

| Platform | Distribution | Key Native Entry Point |
|---|---|---|
| Python | PyPI `moonshine-voice` | `libmoonshine.so` / `.dylib` / `.dll` |
| Swift/iOS/macOS | SPM `moonshine-swift` | `moonshine.xcframework` (static) |
| Android | Maven `ai.moonshine:moonshine-voice` | `moonshine-jni.cpp` → `libmoonshine.so` |
| C++ | Binary release / CMake | `moonshine-cpp.h` (header) + `libmoonshine` |

Sources: [core/moonshine-cpp.h:396-507](), [android/moonshine-jni/moonshine-jni.cpp:171-330](), [python/pyproject.toml:1-50](), [build.gradle.kts:47-49](), [core/CMakeLists.txt:62-70]()

---

## Event-Driven Processing Model

The library communicates results to applications entirely through events, not through polling. The flow from audio input to event emission is:

**Processing Pipeline and Event Dispatch**

```mermaid
sequenceDiagram
  participant App as "Application"
  participant Stream as "moonshine::Stream"
  participant CAPI as "moonshine-c-api.h"
  participant Tr as "transcriber.cpp"
  participant VAD as "voice-activity-detector.cpp"
  participant ASR as "moonshine-streaming-model.cpp"
  participant Spk as "speaker-embedding-model.cpp +\nonline-clusterer.cpp"

  App->>Stream: "addAudio(audioData, sampleRate)"
  Stream->>CAPI: "moonshine_transcribe_add_audio_to_stream()"
  CAPI->>Tr: "add audio to ring buffer"
  Tr->>VAD: "detect speech segments"
  VAD->>ASR: "segment audio"
  ASR->>Spk: "transcribed text + audio"
  Spk-->>Tr: "speaker_id assigned to line"

  Note over Stream: "updateInterval_ timer elapses\nor stop() called"
  App->>Stream: "updateTranscription() [or auto-triggered]"
  Stream->>CAPI: "moonshine_transcribe_stream()"
  CAPI-->>Stream: "transcript_t* with updated lines"
  Stream->>Stream: "notifyFromTranscript()"
  Stream-->>App: "onLineStarted(LineStarted&)"
  Stream-->>App: "onLineTextChanged(LineTextChanged&)"
  Stream-->>App: "onLineCompleted(LineCompleted&)"
```

### Event Types

Each event carries a `TranscriptLine` and a `streamHandle`. The four main event types are dispatched based on flags on each `TranscriptLine` returned from the C API:

| Event Class | Condition in `notifyFromTranscript` | Meaning |
|---|---|---|
| `LineStarted` | `line.isNew == true` | A new speech segment began |
| `LineUpdated` | `line.isUpdated && !line.isNew && !line.isComplete` | Non-text properties of an existing line changed |
| `LineTextChanged` | `line.hasTextChanged == true` | The transcript text of a line was updated |
| `LineCompleted` | `line.isComplete && line.isUpdated` | A speech segment is finalized |
| `Error` | On exception in stream operations | Processing error occurred |

Dispatch logic is in `Stream::notifyFromTranscript` ([core/moonshine-cpp.h:645-660]()).

### Listener Registration

Two listener variants are supported on both `Stream` and `Transcriber`:

- **Object listener**: `addListener(TranscriptEventListener*)` — stores raw pointer in `objectListeners_`; caller manages lifetime
- **Function listener**: `addListener(std::function<void(const TranscriptEvent&)>)` — stored in `functionListeners_`

Multiple listeners can be registered; all receive every event. Listener exceptions are caught and re-emitted as `Error` events to avoid breaking the stream ([core/moonshine-cpp.h:662-740]()).

### Stream vs. Transcriber

A `Transcriber` owns one default `Stream` (lazily created) and exposes `start()`, `stop()`, `addAudio()`, and `updateTranscription()` as pass-through methods for the single-source case. For multi-source use, `createStream()` returns independent `Stream` objects that share the underlying model resources but maintain separate audio buffers and transcript state.

```mermaid
graph TD
  T["moonshine::Transcriber\n(handle_: int32_t)"]
  DS["defaultStream_: unique_ptr<Stream>"]
  S1["Stream 1\n(handle_: int32_t)"]
  S2["Stream 2\n(handle_: int32_t)"]
  L1["TranscriptEventListener* (objectListeners_)"]
  L2["function<void(TranscriptEvent)> (functionListeners_)"]

  T --> DS
  T -- "createStream()" --> S1
  T -- "createStream()" --> S2
  DS --> L1
  DS --> L2
  S1 --> L1
  S2 --> L1
```

Sources: [core/moonshine-cpp.h:645-660](), [core/moonshine-cpp.h:513-590](), [core/moonshine-cpp.h:817-830](), [README.md:271-288]()

---

## ONNX Runtime Integration

ONNX Runtime is the sole inference backend. Pre-built binaries for all supported platforms are vendored under `core/third-party/onnxruntime/`. Platform selection is handled at CMake time via `core/third-party/onnxruntime/find-ort-library-path.cmake` ([core/CMakeLists.txt:25]()).

The `ort-utils/` sub-library provides shared helpers for:
- Opening and managing `OrtSession` objects
- Preparing and running inference with named input/output tensors
- Error checking and memory management for ONNX Runtime types

The `bin-tokenizer/` sub-library handles converting model token output (byte-level encoding) back to UTF-8 text, used by both ASR and embedding models.

For iOS/Swift builds, ONNX Runtime is merged into the static framework binary at build time via `libtool` ([core/CMakeLists.txt:131-140]()) so the XCFramework is self-contained.

Sources: [core/CMakeLists.txt:25-35](), [core/CMakeLists.txt:131-140](), [core/CMakeLists.txt:88-94]()

---

# Page: Core C++ Library

# Core C++ Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.gradle.kts](build.gradle.kts)
- [core/CMakeLists.txt](core/CMakeLists.txt)
- [core/moonshine-c-api-test.cpp](core/moonshine-c-api-test.cpp)
- [core/moonshine-c-api.cpp](core/moonshine-c-api.cpp)
- [core/moonshine-utils/debug-utils-test.cpp](core/moonshine-utils/debug-utils-test.cpp)
- [core/moonshine-utils/debug-utils.cpp](core/moonshine-utils/debug-utils.cpp)
- [core/moonshine-utils/debug-utils.h](core/moonshine-utils/debug-utils.h)
- [core/ort-utils/ort-utils-test.cpp](core/ort-utils/ort-utils-test.cpp)
- [core/transcriber-test.cpp](core/transcriber-test.cpp)
- [core/transcriber.cpp](core/transcriber.cpp)
- [core/transcriber.h](core/transcriber.h)
- [examples/android/Transcriber/gradle/libs.versions.toml](examples/android/Transcriber/gradle/libs.versions.toml)
- [python/pyproject.toml](python/pyproject.toml)
- [python/setup.py](python/setup.py)
- [test-assets/two_cities_librivox_48k.wav](test-assets/two_cities_librivox_48k.wav)

</details>



This page describes the internal structure of `libmoonshine` — the C++ core library that implements all Moonshine Voice functionality. It covers the source modules, how they relate to each other, the public API boundary, and how `CMakeLists.txt` assembles them into a library.

For the public C API functions exposed by the library, see [C API Reference](#7.2). For the C++ wrapper header, see [C++ Transcriber and Stream](#7.1). For ONNX Runtime integration details, see [ONNX Runtime Integration](#2.3).

---

## Overview

All source lives under `core/`. The library is named `moonshine` in CMake and compiles to either `libmoonshine.a` (static, for iOS and Swift builds) or `libmoonshine.dylib`/`libmoonshine.so`/`moonshine.dll` (shared, for macOS, Linux, Android, and Windows). The public boundary is a single C header: `core/moonshine-c-api.h`.

Two sub-libraries are always linked in:

| Sub-library | Location | Role |
|---|---|---|
| `ort-utils` | `core/ort-utils/` | ONNX Runtime session helpers |
| `bin-tokenizer` | `core/bin-tokenizer/` | Binary tokenizer for ASR output decoding |

---

## Source Modules

**Source module to concept mapping:**

```mermaid
graph TD
    subgraph "Public API"
        capi["moonshine-c-api.cpp\nmoonshine-c-api.h"]
    end
    subgraph "Orchestration"
        trans["transcriber.cpp\ntranscriber.h"]
    end
    subgraph "ASR Models"
        model["moonshine-model.cpp\n(non-streaming)"]
        smodel["moonshine-streaming-model.cpp\n(streaming)"]
    end
    subgraph "Voice Activity Detection"
        vad["voice-activity-detector.cpp"]
        silero["silero-vad.cpp"]
        resampler["resampler.cpp"]
    end
    subgraph "Speaker Identification"
        spkemb["speaker-embedding-model.cpp"]
        spkdata["speaker-embedding-model-data.cpp"]
        cluster["online-clusterer.cpp"]
    end
    subgraph "Intent Recognition"
        intent["intent-recognizer.cpp"]
        gemma["gemma-embedding-model.cpp"]
        cosine["cosine-distance.cpp"]
    end
    capi --> trans
    capi --> intent
    trans --> model
    trans --> smodel
    trans --> vad
    trans --> spkemb
    trans --> cluster
    vad --> silero
    vad --> resampler
    spkemb --> resampler
    spkemb --> spkdata
    intent --> gemma
    intent --> cosine
```

Sources: [core/CMakeLists.txt:44-58]()

The thirteen source files compiled into the library are listed explicitly in `MOONSHINE_SRC_FILES`:

```
moonshine-c-api.cpp
cosine-distance.cpp
moonshine-model.cpp
moonshine-streaming-model.cpp
voice-activity-detector.cpp
silero-vad.cpp
resampler.cpp
transcriber.cpp
gemma-embedding-model.cpp
intent-recognizer.cpp
speaker-embedding-model.cpp
speaker-embedding-model-data.cpp
online-clusterer.cpp
```

Sources: [core/CMakeLists.txt:44-58]()

Each module's role:

| Source file | Key class/struct | Responsibility |
|---|---|---|
| `moonshine-c-api.cpp` | (free functions) | Translates C API calls to C++ objects via integer handles |
| `transcriber.cpp` | `Transcriber`, `TranscriberStream`, `TranscriptStreamOutput` | Orchestrates VAD → ASR → speaker ID pipeline |
| `moonshine-model.cpp` | `MoonshineModel` | Non-streaming ONNX inference (Tiny, Base) |
| `moonshine-streaming-model.cpp` | `MoonshineStreamingModel`, `MoonshineStreamingState` | Streaming ONNX inference with KV cache |
| `voice-activity-detector.cpp` | `VoiceActivityDetector`, `VoiceActivitySegment` | Segments audio into speech regions |
| `silero-vad.cpp` | `SileroVad` | ONNX session wrapper around the Silero VAD model |
| `resampler.cpp` | (free function `resample_audio`) | Resamples arbitrary sample rates to 16 kHz |
| `gemma-embedding-model.cpp` | `GemmaEmbeddingModel` | Produces text embeddings for intent matching |
| `intent-recognizer.cpp` | `IntentRecognizer` | Registers trigger phrases, dispatches intent callbacks |
| `cosine-distance.cpp` | (free function) | Computes cosine distance between embedding vectors |
| `speaker-embedding-model.cpp` | `SpeakerEmbeddingModel` | Produces speaker embeddings from audio |
| `speaker-embedding-model-data.cpp` | (binary blob) | Compiled-in ONNX bytes for the speaker embedding model |
| `online-clusterer.cpp` | `OnlineClusterer` | Sequential Leader Algorithm for speaker diarization |

Sources: [core/CMakeLists.txt:44-58](), [core/transcriber.h:1-40](), [core/transcriber.cpp:1-30]()

---

## The Transcriber Class

`Transcriber` is the central coordinator. It owns all model instances and stream state, and is the only object directly exposed through the C API.

**Internal class relationships:**

```mermaid
classDiagram
    class Transcriber {
        -MoonshineModel* stt_model
        -MoonshineStreamingModel* streaming_model
        -MoonshineStreamingState streaming_state
        -SpeakerEmbeddingModel* speaker_embedding_model
        -OnlineClusterer* online_clusterer
        -TranscriberStreamMap streams
        -TranscriberStream* batch_stream
        -atomic~uint64_t~ next_line_id
        +transcribe_without_streaming()
        +create_stream() int32_t
        +free_stream()
        +start_stream()
        +stop_stream()
        +add_audio_to_stream()
        +transcribe_stream()
        -transcribe_segment_with_streaming_model()
        -update_transcript_from_segments()
        -load_from_files()
        -load_from_memory()
        -sanitize_text() string*
    }
    class TranscriberStream {
        +VoiceActivityDetector* vad
        +TranscriptStreamOutput* transcript_output
        +vector~float~ new_audio_buffer
        +int32_t stream_id
        +start()
        +stop()
        +add_to_new_audio_buffer()
        +clear_new_audio_buffer()
        +save_audio_data_to_wav()
    }
    class TranscriptStreamOutput {
        +map~uint64_t_TranscriberLine~ internal_lines_map
        +vector~uint64_t~ ordered_internal_line_ids
        +vector~transcript_line_t~ output_lines
        +transcript_t transcript
        +add_or_update_line()
        +update_transcript_from_lines()
        +mark_all_lines_as_complete()
        +clear_update_flags()
    }
    class TranscriberLine {
        +string* text
        +vector~float~ audio_data
        +float start_time
        +float duration
        +bool is_complete
        +bool just_updated
        +bool is_new
        +bool has_text_changed
        +uint64_t id
        +uint64_t speaker_id
        +uint32_t speaker_index
    }
    Transcriber "1" --> "many" TranscriberStream : "streams map"
    Transcriber "1" --> "1" TranscriberStream : "batch_stream"
    TranscriberStream --> TranscriptStreamOutput
    TranscriptStreamOutput --> TranscriberLine : "internal_lines_map"
```

Sources: [core/transcriber.h:20-189](), [core/transcriber.cpp:54-205]()

### Model Loading

`Transcriber` accepts a `TranscriberOptions` struct at construction. The `model_source` field controls loading mode:

| `ModelSource` | Behaviour |
|---|---|
| `FILES` | Loads ONNX files from `model_path` directory |
| `MEMORY` | Loads non-streaming encoder/decoder/tokenizer from raw byte buffers |
| `NONE` | No ASR model; VAD and speaker ID still run if configured |

Streaming model architectures are identified by `is_streaming_model_arch()`, which checks for `MOONSHINE_MODEL_ARCH_TINY_STREAMING`, `MOONSHINE_MODEL_ARCH_BASE_STREAMING`, `MOONSHINE_MODEL_ARCH_SMALL_STREAMING`, and `MOONSHINE_MODEL_ARCH_MEDIUM_STREAMING`. Non-streaming architectures are `MOONSHINE_MODEL_ARCH_TINY` and `MOONSHINE_MODEL_ARCH_BASE`. Loading from memory only supports non-streaming models.

Sources: [core/transcriber.cpp:27-32](), [core/transcriber.cpp:68-192]()

### TranscriberOptions Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `model_source` | `ModelSource` | `FILES` | Loading strategy |
| `model_path` | `const char*` | `nullptr` | Directory path for file-based loading |
| `model_arch` | `uint32_t` | — | Model architecture constant |
| `identify_speakers` | `bool` | `true` | Enable speaker diarization |
| `transcription_interval` | `float` | `0.5` | Minimum seconds of audio before re-transcribing |
| `vad_threshold` | `float` | `0.5` | Silero VAD speech probability threshold |
| `vad_window_duration` | `float` | `0.5` | VAD sliding window duration in seconds |
| `vad_hop_size` | `int32_t` | `512` | VAD hop size in samples |
| `vad_look_behind_sample_count` | `size_t` | `8192` | Pre-speech lookahead samples |
| `vad_max_segment_duration` | `float` | `15.0` | Maximum VAD segment length in seconds |
| `max_tokens_per_second` | `float` | `6.5` | Token budget for decoder (caps latency) |
| `speaker_id_cluster_threshold` | `float` | `0.6` | OnlineClusterer cosine distance threshold |
| `return_audio_data` | `bool` | `true` | Include raw audio in transcript lines |
| `save_input_wav_path` | `string` | `""` | Debug: save input audio to this directory |
| `log_ort_run` | `bool` | `false` | Log each ONNX Runtime session run |
| `log_output_text` | `bool` | `false` | Log transcribed text to stderr |

Sources: [core/transcriber.h:86-114]()

### Internal Sample Rate

All audio is normalised to **16 000 Hz** internally. The constant `INTERNAL_SAMPLE_RATE = 16000` is defined at file scope in `transcriber.cpp`. `TranscriberStream::add_to_new_audio_buffer` resamples incoming audio via `resample_audio()` before storing it.

Sources: [core/transcriber.cpp:16-16](), [core/transcriber.cpp:881-890]()

### Stream Lifecycle

The `Transcriber` manages a `TranscriberStreamMap` (a `std::map<int32_t, TranscriberStream*>`). Each stream holds its own `VoiceActivityDetector` and `TranscriptStreamOutput`. Line IDs are 64-bit values incremented from a random seed to be globally unique.

For batch (non-streaming) use, a single lazily-created `batch_stream` is shared across all `transcribe_without_streaming` calls.

Sources: [core/transcriber.h:139-145](), [core/transcriber.cpp:241-257](), [core/transcriber.cpp:60-66]()

---

## The C API Layer

`moonshine-c-api.cpp` implements the public C API declared in `moonshine-c-api.h`. It uses a handle pattern: each `Transcriber` and `IntentRecognizer` instance is assigned an `int32_t` handle and stored in a process-global map.

**Handle management flow:**

```mermaid
graph LR
    caller["Caller (C, Python, Swift, JNI)"] -->|"moonshine_load_transcriber_from_files()"| alloc["allocate_transcriber_handle()"]
    alloc -->|"int32_t handle"| caller
    caller -->|"handle + audio"| ops["moonshine_transcribe_without_streaming()\nmoonshine_transcribe_stream()"]
    ops --> tmap["transcriber_map\nmap~int32_t, Transcriber*~"]
    tmap --> cppobj["Transcriber (C++ object)"]
    caller -->|"moonshine_free_transcriber(handle)"| free["free_transcriber_handle()"]
    free --> tmap
```

Sources: [core/moonshine-c-api.cpp:117-133](), [core/moonshine-c-api.cpp:159-238]()

The same pattern applies to `IntentRecognizer` objects, which are tracked in `intent_recognizer_map`.

Options are passed as an array of `transcriber_option_t` name-value string pairs, parsed by `parse_transcriber_options()` into a `TranscriberOptions` struct before constructing the `Transcriber`.

Sources: [core/moonshine-c-api.cpp:74-115]()

---

## Sub-libraries

### `ort-utils`

Located at `core/ort-utils/`. Provides helpers for creating ONNX Runtime sessions (`ort_session_from_path`, `ort_session_from_memory`), managing allocators (`moonshine-ort-allocator`), and wrapping tensor views (`moonshine-tensor-view`). All ONNX model wrappers (`MoonshineModel`, `MoonshineStreamingModel`, `SileroVad`, `SpeakerEmbeddingModel`, `GemmaEmbeddingModel`) depend on this sub-library.

Sources: [core/CMakeLists.txt:27-30](), [core/CMakeLists.txt:88-94]()

### `bin-tokenizer`

Located at `core/bin-tokenizer/`. Implements the tokenizer used to convert decoder token IDs back to text strings. Both `MoonshineModel` and `MoonshineStreamingModel` depend on it.

Sources: [core/CMakeLists.txt:32-35]()

### `moonshine-utils`

Located at `core/moonshine-utils/`. Contains `debug-utils.h`/`debug-utils.cpp` with logging macros (`LOGF`, `LOG`), WAV file I/O helpers (`load_wav_data`, `save_wav_data`), and utility macros (`RETURN_ON_ERROR`, `TIMER_START`/`TIMER_END`). This is a header-only utility layer used internally; it is not a separate CMake target but is included via `target_include_directories`.

Sources: [core/CMakeLists.txt:88-94](), [core/moonshine-utils/debug-utils.h:1-50]()

---

## Build Assembly

**Library type selection:**

```mermaid
graph TD
    cmake["core/CMakeLists.txt"] --> check{"IOS or MOONSHINE_BUILD_SWIFT\nor WIN32?"}
    check -->|"Yes (and NOT MOONSHINE_BUILD_SHARED)"| static["add_library(moonshine STATIC)"]
    check -->|"No"| shared["add_library(moonshine SHARED)"]
    static --> ios_post["POST_BUILD: libtool merge\n(moonshine + ort-utils + bin-tokenizer\n+ moonshine-utils + onnxruntime)\ninto single .a file"]
    static --> plist["POST_BUILD: fix Info.plist,\ncodesign framework"]
    shared --> rpath["macOS: INSTALL_RPATH = @loader_path"]
    static --> fw["FRAMEWORK = TRUE\nPUBLIC_HEADER = moonshine-c-api.h\nBundle ID = ai.moonshine.voice"]
```

Sources: [core/CMakeLists.txt:60-161]()

The version string (`MOONSHINE_VERSION`) is set to `0.0.49` and is embedded in the framework bundle properties for iOS/Swift targets.

Sources: [core/CMakeLists.txt:7-7]()

For Android, the `android/moonshine-jni` subdirectory is conditionally included when the `ANDROID` CMake variable is set. The `build.gradle.kts` at the repo root points at `core/CMakeLists.txt` as the external native build entry point.

Sources: [core/CMakeLists.txt:37-42](), [build.gradle.kts:46-51]()

---

## Test Executables

All test executables use the [doctest](https://github.com/doctest/doctest) header-only framework. On Windows shared builds, symbol export limitations mean some tests are skipped.

| Executable | Source file | C++ standard | Links against |
|---|---|---|---|
| `moonshine-c-api-test` | `moonshine-c-api-test.cpp` | C++20 | `moonshine` |
| `moonshine-cpp-test` | `moonshine-cpp-test.cpp` | **C++11** | `moonshine`, `moonshine-utils` |
| `benchmark` | `benchmark.cpp` | (default) | `moonshine` |
| `voice-activity-detector-test` | `voice-activity-detector-test.cpp` | C++20 | `ort-utils`, ONNX Runtime |
| `resampler-test` | `resampler-test.cpp` | C++20 | `moonshine-utils` |
| `cosine-distance-test` | `cosine-distance-test.cpp` | C++20 | `moonshine` |
| `transcriber-test` | `transcriber-test.cpp` | C++20 | `moonshine` |
| `intent-recognizer-test` | `intent-recognizer-test.cpp` | C++20 | `moonshine`, `bin-tokenizer`, ONNX Runtime |
| `gemma-embedding-model-test` | `gemma-embedding-model-test.cpp` | C++20 | `bin-tokenizer`, `ort-utils`, ONNX Runtime |
| `speaker-embedding-model-test` | `speaker-embedding-model-test.cpp` | C++20 | `moonshine`, ONNX Runtime |
| `online-clusterer-test` | `online-clusterer-test.cpp` | C++20 | `moonshine` |

`moonshine-cpp-test` is deliberately compiled as C++11 to verify that the public `moonshine-cpp.h` header remains backwards compatible even though the implementation uses C++20 internally.

Sources: [core/CMakeLists.txt:163-474]()

---

# Page: Processing Pipeline

# Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [core/moonshine-streaming-model.cpp](core/moonshine-streaming-model.cpp)
- [core/moonshine-streaming-model.h](core/moonshine-streaming-model.h)
- [core/moonshine-utils/string-utils-test.cpp](core/moonshine-utils/string-utils-test.cpp)
- [core/moonshine-utils/string-utils.cpp](core/moonshine-utils/string-utils.cpp)
- [core/moonshine-utils/string-utils.h](core/moonshine-utils/string-utils.h)
- [core/online-clusterer-test.cpp](core/online-clusterer-test.cpp)
- [core/online-clusterer.cpp](core/online-clusterer.cpp)
- [core/online-clusterer.h](core/online-clusterer.h)
- [core/voice-activity-detector.cpp](core/voice-activity-detector.cpp)
- [core/voice-activity-detector.h](core/voice-activity-detector.h)
- [images/lang-chart.png](images/lang-chart.png)
- [scripts/eval-speaker-id.py](scripts/eval-speaker-id.py)

</details>



This page describes the end-to-end audio processing pipeline that Moonshine Voice executes to transform raw audio samples into transcript events and intent matches. It covers the six sequential stages—audio ingestion, VAD segmentation, ASR transcription, speaker identification, intent recognition, and event emission—along with the data structures and C++ classes that implement each stage.

For details on specific subsystems, see:
- VAD internals: [9.1]()
- Streaming model architecture: [9.2]()
- Speaker identification internals: [9.3]()
- Intent recognition engine: [9.4]()
- Event system API: [4.4]()

---

## Overview

The pipeline is designed as a continuous processing loop. Audio samples arrive in arbitrary chunk sizes from any source (microphone, file, network stream). The library transforms those samples into actionable events that reach application code through the `TranscriptEventListener` interface, without requiring the application to understand anything about signal processing or model inference.

**End-to-End Pipeline Diagram**

```mermaid
flowchart TD
    A["Audio Source\n(add_audio calls)"] --> B["VoiceActivityDetector\nprocess_audio()"]
    B --> C["VoiceActivitySegment\n(is_complete = false / true)"]
    C -->|"in-progress segment"| D["MoonshineStreamingModel\nprocess_audio_chunk() + encode()"]
    C -->|"completed segment"| D
    D --> E["decode_full()\ntokens_to_text()"]
    E --> F["SpeakerEmbeddingModel\nembed()"]
    F --> G["OnlineClusterer\nembed_and_cluster()"]
    G --> H["speaker_id assigned\nto TranscriptLine"]
    E --> I["TranscriptLine\n(text, start_time, duration, speaker_id)"]
    H --> I
    I --> J["TranscriptEventListener\non_line_started / on_line_text_changed\non_line_completed"]
    J --> K["IntentRecognizer\n(optional listener)"]
    K --> L["GemmaEmbeddingModel\ncosine similarity match"]
    L --> M["Intent callback\n(trigger, utterance, similarity)"]
```

Sources: `README.md`, `core/voice-activity-detector.h`, `core/moonshine-streaming-model.h`, `core/online-clusterer.h`

---

## Stage 1: Audio Ingestion

Application code feeds raw PCM audio through `add_audio(samples, sample_rate)`. The method accepts:

- **Any sample rate** — the library resamples internally.
- **Mono float32 samples** — stereo mixing, if needed, is the caller's responsibility.
- **Arbitrary chunk sizes** — no alignment requirements.

The `Transcriber` (and `Stream`) objects multiplex audio from multiple sources, each maintaining independent pipeline state.

A session begins on `start()` and ends on `stop()`. Active lines receive a final `LineCompleted` event at `stop()` time.

---

## Stage 2: Voice Activity Detection

The `VoiceActivityDetector` class ([core/voice-activity-detector.h:22-67]()) converts a continuous PCM stream into discrete `VoiceActivitySegment` objects.

### Processing Steps

| Step | Detail |
|------|--------|
| Resample | Input resampled to 16000 Hz via `resample_audio()` |
| Hop chunking | Audio consumed in `hop_size`-sample chunks (default: 512 samples = 32ms) |
| Silero inference | Each hop passed to `SileroVad::predict()` → raw speech probability |
| Smoothing window | Probabilities averaged over a ring buffer of `window_size` hops (default: 32) |
| Threshold | Smoothed probability compared to `threshold` (default: 0.5) |
| Look-behind | On voice-start, the segment audio is prepended with the last `look_behind_sample_count` samples (default: 4096 = 256ms) to capture word onsets |
| Max duration fade | If a segment grows longer than `max_segment_sample_count` (default: 15s), the effective probability is linearly reduced to force a segment end |

### VoiceActivitySegment

```
VoiceActivitySegment {
  audio_data     []float   // full audio for this segment at 16kHz
  start_time     float     // seconds from stream start
  end_time       float     // seconds from stream start
  is_complete    bool      // true after voice_end detected
  just_updated   bool      // dirty flag, cleared each process_audio() call
}
```

The `just_updated` flag tells the transcriber which segments to re-process after each audio chunk arrives. An in-progress segment (`is_complete = false`) causes an incremental transcription update; a newly completed segment (`is_complete = true`) triggers final transcription.

**VAD State Machine Diagram**

```mermaid
stateDiagram-v2
    [*] --> "Silence"
    "Silence" --> "VoiceActive": "smoothed_prob > threshold\n(on_voice_start)"
    "VoiceActive" --> "Silence": "smoothed_prob <= threshold\n(on_voice_end, is_complete=true)"
    "VoiceActive" --> "VoiceActive": "smoothed_prob > threshold\n(on_voice_continuing, just_updated=true)"
    "VoiceActive" --> "Silence": "segment >= max_duration\n(forced end)"
```

Sources: `core/voice-activity-detector.h`, `core/voice-activity-detector.cpp`

---

## Stage 3: ASR Transcription

Each `VoiceActivitySegment` is transcribed by `MoonshineStreamingModel` ([core/moonshine-streaming-model.h:71-172]()). The streaming model maintains per-segment state in a `MoonshineStreamingState` object ([core/moonshine-streaming-model.h:34-69]()).

### Five ONNX Sessions

**Streaming Model Session Pipeline**

```mermaid
flowchart LR
    A["audio_chunk\n(float32[])"] --> B["frontend_session\nfrontend.ort"]
    B --> C["accumulated_features\n[T, encoder_dim]"]
    C --> D["encoder_session\nencoder.ort"]
    D --> E["encoded\n[T, encoder_dim]"]
    E --> F["adapter_session\nadapter.ort"]
    F --> G["memory\n[T, decoder_dim]"]
    G --> H["cross_kv_session\ncross_kv.ort"]
    H --> I["k_cross, v_cross\n[depth, 1, nheads, T, head_dim]"]
    I --> J["decoder_kv_session\ndecoder_kv.ort"]
    G --> J
    J --> K["logits → tokens\n→ tokens_to_text()"]
```

| Session | File | Role |
|---------|------|------|
| `frontend_session` | `frontend.ort` | Converts raw audio samples to frame-level features; maintains conv buffer state |
| `encoder_session` | `encoder.ort` | Applies transformer encoder to feature frames; uses a sliding window with left-context |
| `adapter_session` | `adapter.ort` | Projects encoded frames into decoder-dimension memory vectors |
| `cross_kv_session` | `cross_kv.ort` | Precomputes cross-attention K/V tensors from the memory buffer; cached until memory changes |
| `decoder_kv_session` | `decoder_kv.ort` | Autoregressive decoder that uses precomputed cross K/V for efficiency |

### MoonshineStreamingState Buffers

The `MoonshineStreamingState` struct ([core/moonshine-streaming-model.h:34-69]()) holds all mutable inference state for a single audio stream:

| Field | Description |
|-------|-------------|
| `sample_buffer`, `conv1_buffer`, `conv2_buffer` | Carry-over state between frontend calls |
| `accumulated_features` | Growing buffer of frame features, shape `[T, encoder_dim]` |
| `encoder_frames_emitted` | Tracks how many frames have been encoded so far |
| `memory`, `memory_len` | Adapter output; grows as audio arrives |
| `cross_kv_valid`, `k_cross`, `v_cross` | Cached cross-attention K/V; invalidated when memory changes |
| `k_self`, `v_self`, `cache_seq_len` | Decoder self-attention KV cache |

### Streaming Inference Call Sequence

For each `add_audio()` call, the transcriber executes:

1. `process_audio_chunk()` — runs `frontend_session`; extends `accumulated_features`.
2. `encode()` — if enough new frames are stable (beyond `total_lookahead`), runs `encoder_session` then `adapter_session`; extends `memory`; invalidates `cross_kv_valid`.
3. `compute_cross_kv()` (if memory changed) — runs `cross_kv_session`; caches `k_cross` / `v_cross`.
4. `decode_full()` — autoregressive decode using `decoder_kv_session` and precomputed cross K/V; supports speculative token verification.
5. `tokens_to_text()` — converts token IDs to a string via `BinTokenizer`.

The lookahead logic in `encode()` ([core/moonshine-streaming-model.cpp:598-602]()) ensures the encoder only processes frames whose context is fully available:

```
stable_count = is_final ? total_features
                        : max(0, total_features - config.total_lookahead)
new_frames   = stable_count - encoder_frames_emitted
```

Sources: `core/moonshine-streaming-model.h`, `core/moonshine-streaming-model.cpp`

---

## Stage 4: Speaker Identification

After each segment is decoded, a speaker embedding is generated from the segment's audio and compared against known speaker clusters.

### OnlineClusterer — Sequential Leader Algorithm

`OnlineClusterer` ([core/online-clusterer.h:21-33]()) implements a streaming clustering algorithm. The method `embed_and_cluster(embedding, audio_duration)` ([core/online-clusterer.cpp:77-143]()) assigns a `uint64_t` cluster ID to each new embedding.

**Algorithm Steps:**

1. Compute cosine distance from the new embedding to every existing cluster's centroid.
2. Apply a duration-scaled threshold to decide whether to assign to an existing cluster or create a new one.
3. If assigned, update the cluster's centroid as a running average.
4. Record the result as `previous_cluster_id`.

**Duration-Based Threshold Scaling**

Short speech segments are unreliable for speaker identification. The threshold is relaxed for short segments:

| Audio Duration | Effective Threshold |
|---------------|---------------------|
| < 1s | Return `previous_cluster_id` immediately |
| 1s – 2s | `threshold_max` (1.5) — always assign to nearest cluster |
| 2s – 3s | Linearly interpolated between 1.5 and `options.threshold` |
| > 3s | `options.threshold` (default: 0.8) |

The assigned cluster ID appears as `speaker_id` on the `TranscriptLine` delivered in `LineCompleted`.

**Speaker Clustering Data Flow**

```mermaid
flowchart TD
    A["VoiceActivitySegment\naudio_data, duration"] --> B["SpeakerEmbeddingModel\nembed()"]
    B --> C["embedding\n[512 float]"]
    C --> D["OnlineClusterer\nembed_and_cluster(embedding, duration)"]
    D --> E{"distance < threshold?"}
    E -->|"yes"| F["Update centroid\n(running average)\nreturn cluster_id"]
    E -->|"no"| G["Create new cluster\nreturn new_cluster_id"]
    F --> H["TranscriptLine.speaker_id"]
    G --> H
```

Sources: `core/online-clusterer.h`, `core/online-clusterer.cpp`

---

## Stage 5: Intent Recognition

`IntentRecognizer` is an optional stage that implements `TranscriptEventListener`. When `on_line_completed` fires, it:

1. Takes the completed line's text.
2. Generates a text embedding via `GemmaEmbeddingModel`.
3. Computes cosine similarity against all registered trigger phrase embeddings.
4. Fires the registered callback for any intent whose similarity exceeds the configured `threshold`.

This stage is entirely decoupled from the transcription pipeline. It connects via the listener interface—the same interface used for any other output handler.

---

## Stage 6: Event Emission

The event system is the primary output interface. The transcriber emits events for every `TranscriptEventListener` registered via `add_listener()`.

### Event Lifecycle Guarantees

```mermaid
sequenceDiagram
    participant "Transcriber" as T
    participant "Listener" as L
    T->>L: "on_line_started(LineStarted)"
    loop "while segment in-progress"
        T->>L: "on_line_updated(LineUpdated)"
        T->>L: "on_line_text_changed(LineTextChanged)"
    end
    T->>L: "on_line_completed(LineCompleted)"
```

| Guarantee | Detail |
|-----------|--------|
| `LineStarted` called exactly once per segment | Fired at voice-start detection |
| `LineCompleted` called exactly once per segment | Fired at voice-end detection or `stop()` |
| `LineUpdated` / `LineTextChanged` only between start and complete | Never fired before `LineStarted` or after `LineCompleted` |
| Only one active line per stream at a time | |
| `lineId` is stable for the segment's lifetime | Set at `LineStarted`, unchanged through `LineCompleted` |
| Completed line data is immutable | No further mutations after `LineCompleted` |

### Update Interval

The transcriber re-runs inference (and emits `LineTextChanged`) on a timer. The default interval is 500ms of audio. This can be set with `update_interval` in `transcriber_option_t`. For streaming models, most incremental work happens as audio arrives, so the interval primarily controls how frequently mid-segment text updates are emitted to listeners.

### TranscriptLine Fields

| Field | Type | Description |
|-------|------|-------------|
| `line_id` | `uint64_t` | Unique identifier, stable across events |
| `text` | `string` | Current transcription text |
| `start_time` | `float` | Seconds from session start |
| `duration` | `float` | Segment duration in seconds |
| `speaker_id` | `uint64_t` | Cluster ID from `OnlineClusterer` |
| `is_complete` | `bool` | True only after `LineCompleted` |

Sources: `README.md`, `core/voice-activity-detector.h`, `core/online-clusterer.h`

---

## End-to-End Data Flow Summary

**Code Entity Data Flow**

```mermaid
flowchart LR
    subgraph "Input"
        A["add_audio(samples, rate)"]
    end
    subgraph "VAD Stage"
        B["VoiceActivityDetector"]
        B2["SileroVad\n(silero-vad.ort)"]
        B3["VoiceActivitySegment[]"]
    end
    subgraph "ASR Stage"
        C["MoonshineStreamingModel"]
        C1["MoonshineStreamingState"]
        C2["frontend.ort\nencoder.ort\nadapter.ort\ncross_kv.ort\ndecoder_kv.ort"]
        C3["BinTokenizer\ntokens_to_text()"]
    end
    subgraph "Speaker Stage"
        D["SpeakerEmbeddingModel"]
        D2["OnlineClusterer\nembed_and_cluster()"]
    end
    subgraph "Output"
        E["TranscriptLine\n(text, speaker_id, times)"]
        F["TranscriptEventListener\non_line_started\non_line_text_changed\non_line_completed"]
        G["IntentRecognizer\n(optional)"]
    end
    A --> B --> B2 --> B3 --> C
    C <--> C1
    C --> C2
    C --> C3
    C3 --> D --> D2 --> E --> F --> G
```

Sources: `core/voice-activity-detector.h`, `core/voice-activity-detector.cpp`, `core/moonshine-streaming-model.h`, `core/moonshine-streaming-model.cpp`, `core/online-clusterer.h`, `core/online-clusterer.cpp`, `README.md`

---

# Page: ONNX Runtime Integration

# ONNX Runtime Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/moonshine-jni/CMakeLists.txt](android/moonshine-jni/CMakeLists.txt)
- [core/bin-tokenizer/CMakeLists.txt](core/bin-tokenizer/CMakeLists.txt)
- [core/moonshine-model.cpp](core/moonshine-model.cpp)
- [core/moonshine-model.h](core/moonshine-model.h)
- [core/ort-utils/CMakeLists.txt](core/ort-utils/CMakeLists.txt)
- [core/ort-utils/moonshine-tensor-view.cpp](core/ort-utils/moonshine-tensor-view.cpp)
- [core/ort-utils/ort-utils.cpp](core/ort-utils/ort-utils.cpp)
- [core/ort-utils/ort-utils.h](core/ort-utils/ort-utils.h)
- [core/third-party/onnxruntime/CMakeLists.txt](core/third-party/onnxruntime/CMakeLists.txt)
- [core/third-party/onnxruntime/find-ort-library-path.cmake](core/third-party/onnxruntime/find-ort-library-path.cmake)
- [core/third-party/onnxruntime/lib/linux/aarch64/libonnxruntime.so.1](core/third-party/onnxruntime/lib/linux/aarch64/libonnxruntime.so.1)
- [core/third-party/onnxruntime/lib/windows/x86_64/onnxruntime.dll](core/third-party/onnxruntime/lib/windows/x86_64/onnxruntime.dll)
- [core/third-party/onnxruntime/lib/windows/x86_64/onnxruntime.lib](core/third-party/onnxruntime/lib/windows/x86_64/onnxruntime.lib)

</details>



## Purpose and Scope

The ONNX Runtime Backend provides optimized inference for Moonshine models on resource-constrained devices like Raspberry Pi and other edge hardware. This backend delivers 5x-15x faster processing compared to Whisper while maintaining comparable accuracy. The implementation is distributed as the `useful-moonshine-onnx` package and uses ONNX Runtime for inference.

This page documents the ONNX runtime implementation, including the `MoonshineOnnxModel` class, model loading strategies, and the optimized inference pipeline. For Transformers-based inference, see [Transformers Backend](#4.1). For browser deployment using onnxruntime-web, see [Browser Deployment](#4.3). For detailed API documentation, see [ONNX Transcription API](#6.3) and [MoonshineOnnxModel Class](#6.1).

**Sources:** [README.md:1-174](), [moonshine-onnx/README.md:1-3]()

## Architecture Overview

The ONNX runtime backend separates the Moonshine model into two distinct ONNX files for optimized execution. The architecture achieves efficiency through merged decoder models that combine cached and uncached execution paths using conditional branching.

```mermaid
graph TB
    subgraph "ONNX Package Structure"
        PKG["useful-moonshine-onnx<br/>moonshine-onnx/"]
        MODEL_PY["src/model.py<br/>MoonshineOnnxModel"]
        INIT["src/__init__.py<br/>transcribe()"]
        FLAVORS["_MOONSHINE_FLAVORS<br/>Model configurations"]
    end
    
    subgraph "ONNX Model Files"
        ENCODER_ONNX["encoder_model.onnx<br/>Audio → Hidden States"]
        DECODER_ONNX["decoder_model_merged.onnx<br/>Hidden States + KV Cache → Tokens"]
    end
    
    subgraph "Hugging Face Hub"
        HF_REPO["UsefulSensors/moonshine<br/>onnx/merged/{model}/{precision}/"]
        HF_ENCODER["encoder_model.onnx"]
        HF_DECODER["decoder_model_merged.onnx"]
    end
    
    subgraph "Runtime Components"
        ONNX_RT["onnxruntime.InferenceSession"]
        ENCODER_SESSION["self.encoder<br/>InferenceSession"]
        DECODER_SESSION["self.decoder<br/>InferenceSession"]
    end
    
    PKG --> MODEL_PY
    PKG --> INIT
    MODEL_PY --> FLAVORS
    
    MODEL_PY --> ENCODER_SESSION
    MODEL_PY --> DECODER_SESSION
    
    ENCODER_SESSION --> ENCODER_ONNX
    DECODER_SESSION --> DECODER_ONNX
    
    HF_REPO --> HF_ENCODER
    HF_REPO --> HF_DECODER
    
    HF_ENCODER -.->|hf_hub_download| ENCODER_ONNX
    HF_DECODER -.->|hf_hub_download| DECODER_ONNX
    
    ENCODER_SESSION --> ONNX_RT
    DECODER_SESSION --> ONNX_RT
```

**Diagram: ONNX Backend Architecture**

The backend consists of three main layers:

1. **Package Layer**: The `useful-moonshine-onnx` package provides the high-level API through `transcribe()` and the `MoonshineOnnxModel` class
2. **Model Files Layer**: Two ONNX files (`encoder_model.onnx` and `decoder_model_merged.onnx`) contain the optimized graph representations
3. **Runtime Layer**: ONNX Runtime `InferenceSession` objects execute the models efficiently

**Sources:** [moonshine-onnx/src/model.py:37-82](), [README.md:79-96]()

## Model Flavors and Configuration

The ONNX backend supports multiple model variants through the `_MOONSHINE_FLAVORS` configuration system. Each flavor specifies language support and token rate parameters that control generation length.

```mermaid
graph LR
    subgraph "Model Flavor System"
        FLAVORS["_MOONSHINE_FLAVORS dict"]
        
        subgraph "English Models"
            TINY_EN["'tiny'<br/>token_rate: 6<br/>6 layers"]
            BASE_EN["'base'<br/>token_rate: 6<br/>8 layers"]
        end
        
        subgraph "Non-English Tiny Models"
            TINY_AR["'tiny-ar'<br/>token_rate: 13"]
            TINY_ZH["'tiny-zh'<br/>token_rate: 13"]
            TINY_JA["'tiny-ja'<br/>token_rate: 13"]
            TINY_KO["'tiny-ko'<br/>token_rate: 13"]
            TINY_UK["'tiny-uk'<br/>token_rate: 8"]
            TINY_VI["'tiny-vi'<br/>token_rate: 13"]
        end
        
        subgraph "Non-English Base Models"
            BASE_ES["'base-es'<br/>token_rate: 6"]
        end
    end
    
    FLAVORS --> TINY_EN
    FLAVORS --> BASE_EN
    FLAVORS --> TINY_AR
    FLAVORS --> TINY_ZH
    FLAVORS --> TINY_JA
    FLAVORS --> TINY_KO
    FLAVORS --> TINY_UK
    FLAVORS --> TINY_VI
    FLAVORS --> BASE_ES
```

**Diagram: Model Flavor Configuration**

| Model Flavor | Language | Token Rate | Layers | Key-Value Heads | Head Dimension |
|-------------|----------|------------|--------|-----------------|----------------|
| `tiny` | English | 6 | 6 | 8 | 36 |
| `base` | English | 6 | 8 | 8 | 52 |
| `tiny-ar` | Arabic | 13 | 6 | 8 | 36 |
| `tiny-zh` | Chinese | 13 | 6 | 8 | 36 |
| `tiny-ja` | Japanese | 13 | 6 | 8 | 36 |
| `tiny-ko` | Korean | 13 | 6 | 8 | 36 |
| `tiny-uk` | Ukrainian | 8 | 6 | 8 | 36 |
| `tiny-vi` | Vietnamese | 13 | 6 | 8 | 36 |
| `base-es` | Spanish | 6 | 8 | 8 | 52 |

The `token_rate` parameter controls the maximum generation length calculation: `max_len = (audio_seconds) * token_rate`. Higher token rates are used for languages with character-based transcription (Chinese, Japanese, Korean, Arabic, Vietnamese).

**Sources:** [moonshine-onnx/src/model.py:1-11](), [moonshine-onnx/src/model.py:67-76]()

## MoonshineOnnxModel Initialization

The `MoonshineOnnxModel` class constructor supports two loading strategies: automatic download from Hugging Face Hub or loading from local model files.

```mermaid
flowchart TD
    INIT["MoonshineOnnxModel.__init__()"]
    
    CHECK_DIR{"models_dir<br/>provided?"}
    
    HF_PATH["_load_weights_from_hf_hub()"]
    HF_DOWNLOAD["hf_hub_download()"]
    HF_FILES["encoder_model.onnx<br/>decoder_model_merged.onnx<br/>from HF Hub"]
    
    LOCAL_PATH["Local file paths"]
    LOCAL_FILES["{models_dir}/encoder_model.onnx<br/>{models_dir}/decoder_model_merged.onnx"]
    
    TOKEN_CHECK{"token_rate<br/>provided?"}
    TOKEN_FLAVOR["Get from _MOONSHINE_FLAVORS"]
    TOKEN_PARAM["Use provided value"]
    
    SESSIONS["Create InferenceSession objects"]
    ENCODER_SESSION["self.encoder = InferenceSession(encoder)"]
    DECODER_SESSION["self.decoder = InferenceSession(decoder)"]
    
    ARCH_CHECK{"'tiny' in<br/>model_name?"}
    TINY_PARAMS["num_layers = 6<br/>num_key_value_heads = 8<br/>head_dim = 36"]
    BASE_PARAMS["num_layers = 8<br/>num_key_value_heads = 8<br/>head_dim = 52"]
    
    SPECIAL_TOKENS["decoder_start_token_id = 1<br/>eos_token_id = 2"]
    
    INIT --> CHECK_DIR
    CHECK_DIR -->|No| HF_PATH
    CHECK_DIR -->|Yes| LOCAL_PATH
    
    HF_PATH --> HF_DOWNLOAD
    HF_DOWNLOAD --> HF_FILES
    LOCAL_PATH --> LOCAL_FILES
    
    HF_FILES --> TOKEN_CHECK
    LOCAL_FILES --> TOKEN_CHECK
    
    TOKEN_CHECK -->|No| TOKEN_FLAVOR
    TOKEN_CHECK -->|Yes| TOKEN_PARAM
    
    TOKEN_FLAVOR --> SESSIONS
    TOKEN_PARAM --> SESSIONS
    
    SESSIONS --> ENCODER_SESSION
    SESSIONS --> DECODER_SESSION
    
    ENCODER_SESSION --> ARCH_CHECK
    ARCH_CHECK -->|Yes| TINY_PARAMS
    ARCH_CHECK -->|No| BASE_PARAMS
    
    TINY_PARAMS --> SPECIAL_TOKENS
    BASE_PARAMS --> SPECIAL_TOKENS
```

**Diagram: MoonshineOnnxModel Initialization Flow**

The initialization process configures several key attributes:

- **Model Architecture**: Layer counts and attention head dimensions based on model size (tiny vs base)
- **Token Rate**: Generation length calculation parameter from `_MOONSHINE_FLAVORS`
- **Special Tokens**: `decoder_start_token_id = 1` initiates generation, `eos_token_id = 2` terminates it
- **ONNX Sessions**: Two `InferenceSession` objects for encoder and decoder execution

**Sources:** [moonshine-onnx/src/model.py:37-82]()

## Model Loading from Hugging Face Hub

The `_get_onnx_weights()` function downloads ONNX model files from the Hugging Face Hub when models are not available locally. Models are organized by precision (float/quantized) and model variant.

```mermaid
graph TB
    GET_WEIGHTS["_get_onnx_weights(model_name, precision)"]
    
    ASSERT["Assert model_name in _MOONSHINE_FLAVORS"]
    
    REPO_CONFIG["repo = 'UsefulSensors/moonshine'<br/>subfolder = 'onnx/merged/{model_name}/{precision}'"]
    
    DOWNLOAD1["hf_hub_download()<br/>encoder_model.onnx"]
    DOWNLOAD2["hf_hub_download()<br/>decoder_model_merged.onnx"]
    
    RETURN["Return (encoder_path, decoder_path)"]
    
    HF_STRUCTURE["Hugging Face Repository Structure:<br/>onnx/merged/tiny/float/<br/>  encoder_model.onnx<br/>  decoder_model_merged.onnx<br/>onnx/merged/base/float/<br/>  encoder_model.onnx<br/>  decoder_model_merged.onnx<br/>onnx/merged/tiny-ko/float/<br/>  encoder_model.onnx<br/>  decoder_model_merged.onnx"]
    
    GET_WEIGHTS --> ASSERT
    ASSERT --> REPO_CONFIG
    REPO_CONFIG --> DOWNLOAD1
    REPO_CONFIG --> DOWNLOAD2
    DOWNLOAD1 --> RETURN
    DOWNLOAD2 --> RETURN
    
    REPO_CONFIG -.->|Accesses| HF_STRUCTURE
```

**Diagram: Hugging Face Hub Model Loading**

The loading function performs the following steps:

1. **Validation**: Verifies the model name exists in `_MOONSHINE_FLAVORS`
2. **Path Construction**: Builds the subfolder path based on model name and precision
3. **Download**: Uses `hf_hub_download()` to retrieve both ONNX files
4. **Return**: Provides local file paths for ONNX Runtime initialization

Example usage:
```python
# From Hugging Face Hub
model = MoonshineOnnxModel(model_name="moonshine/tiny", model_precision="float")

# From local directory
model = MoonshineOnnxModel(models_dir="/path/to/models", token_rate=6)
```

**Sources:** [moonshine-onnx/src/model.py:23-34](), [moonshine-onnx/src/model.py:81-82]()

## Autoregressive Generation with KV Caching

The `generate()` method implements autoregressive token generation with key-value (KV) cache optimization. This approach significantly reduces computation by reusing previous attention states.

```mermaid
sequenceDiagram
    participant API as generate(audio)
    participant ENC as self.encoder<br/>InferenceSession
    participant INIT as Initialize KV Cache
    participant LOOP as Generation Loop
    participant DEC as self.decoder<br/>InferenceSession
    participant TOK as Token Processing
    
    API->>API: Calculate max_len =<br/>(audio_seconds) * token_rate
    API->>ENC: input_values = audio
    ENC->>API: last_hidden_state
    
    API->>INIT: Create empty KV cache<br/>past_key_values dict
    Note over INIT: Shape: (0, 8, 1, head_dim)<br/>for each layer, decoder/encoder, key/value
    
    API->>TOK: tokens = [decoder_start_token_id]
    
    loop For i in range(max_len)
        TOK->>LOOP: use_cache_branch = (i > 0)
        
        LOOP->>DEC: input_ids<br/>encoder_hidden_states<br/>use_cache_branch<br/>past_key_values
        
        Note over DEC: First iteration: uncached path<br/>Subsequent: cached path
        
        DEC->>LOOP: logits<br/>present_key_values
        
        LOOP->>TOK: next_token = argmax(logits[0, -1])
        TOK->>TOK: tokens.append(next_token)
        
        alt next_token == eos_token_id
            TOK->>API: return tokens
        end
        
        TOK->>LOOP: input_ids = [[next_token]]
        
        loop Update KV cache
            Note over LOOP: If uncached or decoder key/value:<br/>past_key_values[k] = v
        end
    end
    
    LOOP->>API: return tokens
```

**Diagram: Autoregressive Generation Process**

The generation process follows these stages:

### Stage 1: Encoder Execution
```python
# From model.py:91
last_hidden_state = self.encoder.run(None, dict(input_values=audio))[0]
```

The encoder processes the entire audio array once, producing hidden states that remain constant throughout generation.

### Stage 2: KV Cache Initialization
```python
# From model.py:93-100
past_key_values = {
    f"past_key_values.{i}.{a}.{b}": np.zeros(
        (0, self.num_key_value_heads, 1, self.head_dim), dtype=np.float32
    )
    for i in range(self.num_layers)
    for a in ("decoder", "encoder")
    for b in ("key", "value")
}
```

Creates empty cache tensors for all attention layers. The structure includes:
- `num_layers`: 6 for tiny, 8 for base
- Both `decoder` and `encoder` attention
- Both `key` and `value` tensors

### Stage 3: Iterative Decoding
```python
# From model.py:104-116
for i in range(max_len):
    use_cache_branch = i > 0
    decoder_inputs = dict(
        input_ids=input_ids,
        encoder_hidden_states=last_hidden_state,
        use_cache_branch=[use_cache_branch],
        **past_key_values,
    )
    logits, *present_key_values = self.decoder.run(None, decoder_inputs)
    next_token = logits[0, -1].argmax().item()
```

The `use_cache_branch` boolean controls execution path in the merged ONNX decoder:
- `False` (i=0): Uncached path processes full sequence
- `True` (i>0): Cached path processes only new token

### Stage 4: Cache Update
```python
# From model.py:119-122
input_ids = [[next_token]]
for k, v in zip(past_key_values.keys(), present_key_values):
    if not use_cache_branch or "decoder" in k:
        past_key_values[k] = v
```

The cache update strategy:
- On first iteration (`use_cache_branch=False`): Update all cache entries
- On subsequent iterations: Update only decoder cache (encoder attention is static)

**Sources:** [moonshine-onnx/src/model.py:84-124]()

## Performance Characteristics

The ONNX runtime backend achieves significant performance advantages through architectural optimizations and efficient execution.

| Characteristic | Value | Description |
|----------------|-------|-------------|
| Speed vs Whisper | 5x-15x faster | Processes audio segments faster than real-time |
| Model Size (tiny) | 27M parameters | ~190MB unquantized |
| Model Size (base) | 62M parameters | ~400MB unquantized |
| Variable Length | Yes | Computation scales with audio duration, not fixed 30s chunks |
| KV Caching | Merged ONNX | Single decoder file with conditional branching |
| Target Hardware | Edge devices | Raspberry Pi, mobile, embedded systems |

### Real-Time Factor

The speed advantage enables responsive real-time applications:

```mermaid
graph LR
    subgraph "Audio Duration"
        AUDIO["1 second audio"]
    end
    
    subgraph "Processing Time"
        WHISPER["Whisper: ~1 second<br/>(Real-time factor: 1x)"]
        MOONSHINE["Moonshine: 0.07-0.2 seconds<br/>(Real-time factor: 5x-15x)"]
    end
    
    AUDIO --> WHISPER
    AUDIO --> MOONSHINE
    
    subgraph "Application Impact"
        RT_CAPTION["Live captioning<br/>with frequent updates"]
        RT_CMD["Voice command<br/>recognition"]
        RT_MULTI["Multi-speaker<br/>transcription"]
    end
    
    MOONSHINE --> RT_CAPTION
    MOONSHINE --> RT_CMD
    MOONSHINE --> RT_MULTI
```

**Diagram: Performance Impact on Real-Time Applications**

The variable-length processing is particularly efficient for shorter audio segments. Unlike Whisper, which always processes 30-second chunks, Moonshine processes only the actual audio duration:

- **Short audio (5 seconds)**: 6x speedup from variable-length + 5-15x from optimizations
- **Long audio (30 seconds)**: 5-15x speedup primarily from ONNX optimizations
- **Real-time applications**: Enables sub-100ms latency for voice commands

**Sources:** [README.md:9-13](), [README.md:79-96]()

## Integration with Transcription API

The ONNX backend integrates with the high-level `transcribe()` API, providing a simple interface for end users while leveraging the optimized inference implementation.

```mermaid
flowchart TD
    USER["User Code"]
    
    TRANSCRIBE["moonshine_onnx.transcribe()<br/>moonshine-onnx/src/__init__.py"]
    
    LOAD_AUDIO["Load audio file<br/>librosa integration<br/>Resample to 16kHz"]
    
    MODEL_CHECK{"Model<br/>cached?"}
    
    MODEL_LOAD["MoonshineOnnxModel()<br/>Download from HF Hub"]
    MODEL_CACHE["Use cached model instance"]
    
    PREP_AUDIO["Prepare numpy array<br/>shape: (1, num_samples)"]
    
    GENERATE["model.generate(audio)<br/>Autoregressive decoding"]
    
    TOKENIZER["Load tokenizer.json<br/>Decode token IDs"]
    
    RESULT["Return transcription text"]
    
    USER --> TRANSCRIBE
    TRANSCRIBE --> LOAD_AUDIO
    LOAD_AUDIO --> MODEL_CHECK
    
    MODEL_CHECK -->|No| MODEL_LOAD
    MODEL_CHECK -->|Yes| MODEL_CACHE
    
    MODEL_LOAD --> PREP_AUDIO
    MODEL_CACHE --> PREP_AUDIO
    
    PREP_AUDIO --> GENERATE
    GENERATE --> TOKENIZER
    TOKENIZER --> RESULT
    RESULT --> USER
```

**Diagram: Transcription API Integration**

Example usage from the repository:

```python
# From README.md:92-96
>>> import moonshine_onnx
>>> moonshine_onnx.transcribe(moonshine_onnx.ASSETS_DIR / 'beckett.wav', 'moonshine/tiny')
['Ever tried ever failed, no matter try again, fail again, fail better.']
```

The API accepts model names with or without the `moonshine/` prefix:
- `"moonshine/tiny"` → loads tiny English model
- `"moonshine/tiny-ko"` → loads tiny Korean model  
- `"tiny"` → also accepts without prefix

The function handles:
1. Audio loading and preprocessing (see [Audio Loading and Preprocessing](#5.3))
2. Model instantiation with automatic HF Hub downloads
3. Inference execution through `generate()`
4. Token decoding through shared tokenizer assets

**Sources:** [README.md:89-98](), [moonshine-onnx/src/model.py:37-124]()

## Supported Languages Function

The `get_supported_languages()` function provides programmatic access to available models organized by language.

```python
# Returns dictionary mapping languages to model names
{
    'Arabic': ['tiny-ar'],
    'Chinese': ['tiny-zh'],
    'English': ['tiny', 'base'],
    'Japanese': ['tiny-ja'],
    'Korean': ['tiny-ko'],
    'Spanish': ['base-es'],
    'Ukrainian': ['tiny-uk'],
    'Vietnamese': ['tiny-vi']
}
```

The function implementation:

```python
# From model.py:14-20
def get_supported_languages():
    models = {k: v["language"] for k, v in _MOONSHINE_FLAVORS.items()}
    languages = sorted(list(set(models.values())))
    return {
        l: [k for k, v in _MOONSHINE_FLAVORS.items() if v["language"] == l]
        for l in languages
    }
```

This enables applications to:
- Discover available models dynamically
- Present language options to users
- Validate model selection based on language requirements

**Sources:** [moonshine-onnx/src/model.py:14-20](), [README.md:15-32]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/c++/README.md](examples/c++/README.md)
- [examples/windows/cli-transcriber/README.md](examples/windows/cli-transcriber/README.md)
- [examples/windows/cli-transcriber/download-lib.bat](examples/windows/cli-transcriber/download-lib.bat)
- [python/getting-started-with-moonshine-voice.ipynb](python/getting-started-with-moonshine-voice.ipynb)
- [scripts/convert_tokenizer.py](scripts/convert_tokenizer.py)
- [scripts/run-core-tests.bat](scripts/run-core-tests.bat)

</details>



This page provides an overview of the Moonshine installation process and basic usage patterns. It covers the two main packages available (`useful-moonshine` and `useful-moonshine-onnx`), helps you choose the appropriate package for your use case, and introduces the core transcription APIs.

For detailed installation instructions, see [Installation](#2.1). For complete usage examples, see [Quick Start Guide](#2.2). For information about specific deployment backends, see [Backends and Deployment](#4).

---

## Package Overview

The Moonshine repository provides two Python packages with different purposes and backend implementations:

| Package | Backend | Primary Use Case | Status |
|---------|---------|------------------|--------|
| `useful-moonshine` | Keras/TensorFlow or JAX | Model experimentation, training | Deprecated for new models |
| `useful-moonshine-onnx` | ONNX Runtime | Production deployment, resource-constrained devices | **Recommended** |

**Note**: The Keras-based `useful-moonshine` package is deprecated but still supports English models (`moonshine/tiny` and `moonshine/base`) for backward compatibility. All new non-English models are only available through the ONNX runtime and Hugging Face Transformers.

Sources: [README.md:36-48]()

### Package Selection Guide

```mermaid
flowchart TD
    START["Need to use Moonshine?"]
    
    START --> PURPOSE{"What is your use case?"}
    
    PURPOSE -->|"Production deployment"| PROD["Production Use"]
    PURPOSE -->|"Research/experimentation"| RESEARCH["Research Use"]
    PURPOSE -->|"Quick prototyping"| PROTO["Prototyping"]
    
    PROD --> DEVICE{"Target device?"}
    DEVICE -->|"Edge device<br/>(Raspberry Pi, etc.)"| ONNX_PKG["Install<br/>useful-moonshine-onnx"]
    DEVICE -->|"Server/Cloud"| ONNX_OR_HF["Install<br/>useful-moonshine-onnx<br/>or use Transformers"]
    DEVICE -->|"Web browser"| BROWSER["Use MoonshineJS<br/>library"]
    
    RESEARCH --> LANG{"Which language?"}
    LANG -->|"English only"| HF_OR_KERAS["Use Transformers<br/>(recommended)<br/>or useful-moonshine"]
    LANG -->|"Non-English"| HF_ONLY["Use Transformers<br/>(required)"]
    
    PROTO --> QUICK["Use Transformers<br/>for fastest setup"]
    
    ONNX_PKG --> API1["moonshine_onnx.transcribe"]
    ONNX_OR_HF --> API1
    HF_OR_KERAS --> API2["transformers.generate<br/>or moonshine.transcribe"]
    HF_ONLY --> API3["transformers.generate"]
    QUICK --> API3
    BROWSER --> API4["MoonshineJS API"]
```

Sources: [README.md:34-48](), [README.md:104-139]()

---

## Installation Approaches

Moonshine offers multiple installation paths depending on your backend choice and deployment target. All installations start with creating a Python virtual environment (Python 3.8 or higher required).

### Installation Path Comparison

```mermaid
flowchart LR
    subgraph ENV["Virtual Environment Setup"]
        VENV["python -m venv<br/>or uv venv"]
    end
    
    subgraph INSTALL["Package Installation"]
        ONNX_INSTALL["pip install<br/>useful-moonshine-onnx"]
        BASE_INSTALL["pip install<br/>useful-moonshine"]
        TF_INSTALL["pip install<br/>useful-moonshine tensorflow"]
        JAX_INSTALL["pip install<br/>useful-moonshine jax keras"]
        HF_INSTALL["pip install<br/>transformers torch"]
    end
    
    subgraph DEPS["Core Dependencies"]
        ONNX_DEPS["onnxruntime<br/>numba<br/>tokenizers<br/>librosa<br/>huggingface_hub"]
        MOON_DEPS["numba<br/>tokenizers<br/>einops<br/>librosa"]
        TF_DEPS["tensorflow==2.17.0"]
        JAX_DEPS["jax==0.4.34<br/>keras==3.6.0"]
        HF_DEPS["transformers<br/>torch/jax"]
    end
    
    VENV --> ONNX_INSTALL
    VENV --> BASE_INSTALL
    VENV --> TF_INSTALL
    VENV --> JAX_INSTALL
    VENV --> HF_INSTALL
    
    ONNX_INSTALL --> ONNX_DEPS
    BASE_INSTALL --> MOON_DEPS
    TF_INSTALL --> MOON_DEPS
    TF_INSTALL --> TF_DEPS
    JAX_INSTALL --> MOON_DEPS
    JAX_INSTALL --> JAX_DEPS
    HF_INSTALL --> HF_DEPS
```

**Minimal Installation (Recommended for most users)**:
```bash
pip install useful-moonshine-onnx@git+https://github.com/moonshine-ai/moonshine.git#subdirectory=moonshine-onnx
```

This installs the ONNX runtime backend with minimal dependencies, suitable for production deployment on edge devices.

For complete installation instructions including virtual environment setup and optional dependencies, see [Installation](#2.1).

Sources: [README.md:64-86](), [setup.py:17-42](), [moonshine-onnx/setup.py:17-37]()

---

## Core Transcription APIs

Moonshine provides simple, unified transcription APIs across different backends. All APIs follow a similar pattern: load audio, transcribe, and receive text output.

### API Function Mapping

```mermaid
flowchart TB
    subgraph INPUT["Input"]
        AUDIO["Audio file path<br/>or numpy array<br/>(16kHz, mono)"]
        MODEL_NAME["Model identifier<br/>e.g., 'moonshine/tiny'"]
    end
    
    subgraph ONNX_PATH["ONNX Runtime Path"]
        ONNX_TRANS["moonshine_onnx.transcribe()<br/>[moonshine-onnx/src/__init__.py]"]
        ONNX_MODEL["MoonshineOnnxModel<br/>[moonshine-onnx/src/model.py]"]
        ONNX_GEN["MoonshineOnnxModel.generate()<br/>Autoregressive decoding"]
    end
    
    subgraph KERAS_PATH["Keras/TensorFlow Path (Deprecated)"]
        KERAS_TRANS["moonshine.transcribe()<br/>[moonshine/__init__.py]"]
        KERAS_MODEL["moonshine.load_model()<br/>Returns Keras model"]
        KERAS_GEN["Model inference<br/>model(audio_input)"]
    end
    
    subgraph HF_PATH["Hugging Face Transformers Path"]
        HF_PROC["AutoProcessor.from_pretrained()<br/>Loads preprocessor + tokenizer"]
        HF_MODEL["MoonshineForConditionalGeneration<br/>.from_pretrained()"]
        HF_GEN["model.generate(**inputs)<br/>Standard HF generation API"]
    end
    
    subgraph OUTPUT["Output"]
        TEXT["List of transcription strings<br/>['transcribed text']"]
    end
    
    AUDIO --> ONNX_TRANS
    MODEL_NAME --> ONNX_TRANS
    ONNX_TRANS --> ONNX_MODEL
    ONNX_MODEL --> ONNX_GEN
    
    AUDIO --> KERAS_TRANS
    MODEL_NAME --> KERAS_TRANS
    KERAS_TRANS --> KERAS_MODEL
    KERAS_MODEL --> KERAS_GEN
    
    AUDIO --> HF_PROC
    MODEL_NAME --> HF_MODEL
    HF_PROC --> HF_GEN
    HF_MODEL --> HF_GEN
    
    ONNX_GEN --> TEXT
    KERAS_GEN --> TEXT
    HF_GEN --> TEXT
```

### Basic Usage Patterns

**ONNX Runtime (Recommended)**:
```python
import moonshine_onnx

# Transcribe audio file
result = moonshine_onnx.transcribe(
    audio='path/to/audio.wav',
    model='moonshine/tiny'
)
# Returns: ['transcribed text']
```

**Hugging Face Transformers**:
```python
from transformers import AutoProcessor, MoonshineForConditionalGeneration

processor = AutoProcessor.from_pretrained("UsefulSensors/moonshine-tiny")
model = MoonshineForConditionalGeneration.from_pretrained("UsefulSensors/moonshine-tiny")

inputs = processor(audio_array, return_tensors="pt")
generated_ids = model.generate(**inputs)
transcription = processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
```

**Keras/TensorFlow (Deprecated, English only)**:
```python
import moonshine

model = moonshine.load_model('moonshine/tiny')
audio = moonshine.load_audio('path/to/audio.wav')
result = moonshine.transcribe(audio, model)
# Returns: ['transcribed text']
```

For complete code examples with error handling and advanced options, see [Quick Start Guide](#2.2).

Sources: [README.md:88-125](), [moonshine-onnx/src/__init__.py](), [moonshine/__init__.py]()

---

## Model Availability by Backend

Different backends support different model variants. This table shows which models are available through each installation method:

| Model | Language | Transformers | ONNX Runtime | Keras (Deprecated) |
|-------|----------|--------------|--------------|-------------------|
| `tiny` | English | ✅ | ✅ | ✅ |
| `base` | English | ✅ | ✅ | ✅ |
| `tiny-ar` | Arabic | ✅ | ✅ | ❌ |
| `tiny-zh` | Chinese | ✅ | ✅ | ❌ |
| `tiny-ja` | Japanese | ✅ | ✅ | ❌ |
| `tiny-ko` | Korean | ✅ | ✅ | ❌ |
| `base-es` | Spanish | ✅ | ✅ | ❌ |
| `tiny-uk` | Ukrainian | ✅ | ✅ | ❌ |
| `tiny-vi` | Vietnamese | ✅ | ✅ | ❌ |

**Model Naming Convention**: 
- For ONNX and Keras: Use `moonshine/tiny`, `moonshine/base`, `moonshine/tiny-ko`, etc.
- For Transformers: Use `UsefulSensors/moonshine-tiny`, `UsefulSensors/moonshine-tiny-ko`, etc.

For detailed information about model variants, see [Model Variants](#3).

Sources: [README.md:15-48]()

---

## Audio Requirements

All Moonshine backends require audio to meet specific format requirements for optimal performance:

| Requirement | Specification | Note |
|-------------|---------------|------|
| Sample Rate | 16,000 Hz | Automatically resampled if using `load_audio()` |
| Channels | Mono (1 channel) | Stereo audio is converted to mono |
| Format | WAV, FLAC, MP3, etc. | Any format supported by `librosa` |
| Segment Length | 0.1s - 64s per segment | Optimal range for best results |
| Bit Depth | 16-bit or 32-bit float | Converted internally to float32 |

**Automatic Preprocessing**: The `load_audio()` function (available in both packages) handles format conversion, resampling, and normalization automatically. You can also pass raw numpy arrays if you handle preprocessing yourself.

```mermaid
flowchart LR
    INPUT["Raw Audio File<br/>(any sample rate,<br/>stereo/mono)"]
    
    LOAD["load_audio()<br/>[librosa integration]"]
    
    RESAMPLE["Resample to 16kHz<br/>librosa.resample()"]
    MONO["Convert to mono<br/>librosa.to_mono()"]
    NORM["Normalize amplitude<br/>float32 array"]
    
    OUTPUT["Preprocessed Audio<br/>(16kHz, mono, float32<br/>numpy array)"]
    
    INPUT --> LOAD
    LOAD --> RESAMPLE
    RESAMPLE --> MONO
    MONO --> NORM
    NORM --> OUTPUT
    
    OUTPUT --> TRANSCRIBE["transcribe() function"]
```

For details on audio loading and preprocessing APIs, see [Audio Loading and Preprocessing](#5.3).

Sources: [README.md:88-96](), [moonshine-onnx/src/__init__.py]()

---

## Next Steps

After completing installation and understanding the basic APIs:

1. **[Installation](#2.1)**: Set up your environment and install the appropriate package
2. **[Quick Start Guide](#2.2)**: Run your first transcription with complete code examples
3. **[Model Variants](#3)**: Choose the right model size and language variant
4. **[Backends and Deployment](#4)**: Understand performance characteristics and deployment options
5. **[Demo Applications](#9)**: Explore real-time transcription examples

For production deployments, especially on edge devices like Raspberry Pi, the ONNX runtime backend ([ONNX Runtime Backend](#4.2)) offers 5x-15x speedup compared to Whisper while maintaining comparable accuracy.

Sources: [README.md:1-174]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [build.gradle.kts](build.gradle.kts)
- [core/CMakeLists.txt](core/CMakeLists.txt)
- [examples/android/Transcriber/gradle/libs.versions.toml](examples/android/Transcriber/gradle/libs.versions.toml)
- [python/pyproject.toml](python/pyproject.toml)
- [python/setup.py](python/setup.py)
- [scripts/build-pip-docker.sh](scripts/build-pip-docker.sh)
- [scripts/build-pip.sh](scripts/build-pip.sh)

</details>



## Purpose and Scope

This document provides detailed instructions for installing the Moonshine ASR packages. It covers both the `useful-moonshine` package (for model development and experimentation with Keras/TensorFlow backends) and the `useful-moonshine-onnx` package (for production deployment with ONNX Runtime). For information about using these packages after installation, see [Quick Start Guide](#2.2). For details about which backend to use for your use case, see [Backends and Deployment](#4).

---

## Prerequisites

Both Moonshine packages require Python 3.8 or higher. The packages have been tested on Linux, macOS, and Windows.

| Requirement | Version |
|-------------|---------|
| Python | ≥ 3.8 |
| pip | Latest recommended |
| Operating System | Linux, macOS, or Windows |

**Sources:** [setup.py:25](), [moonshine-onnx/setup.py:26]()

---

## Package Overview

Moonshine provides two separate packages with different purposes and dependency profiles:

```mermaid
graph TB
    subgraph PyPI["PyPI Repository"]
        PKG_MOON["useful-moonshine<br/>Training & Experimentation"]
        PKG_ONNX["useful-moonshine-onnx<br/>Production Deployment"]
    end
    
    subgraph Imports["Python Imports"]
        IMP_MOON["import moonshine<br/>moonshine.transcribe()<br/>moonshine.load_model()"]
        IMP_ONNX["import moonshine_onnx<br/>moonshine_onnx.transcribe()<br/>MoonshineOnnxModel"]
    end
    
    subgraph Backends["Backend Frameworks"]
        TF["TensorFlow 2.17.0<br/>(optional extra)"]
        JAX["JAX 0.4.34<br/>(optional extra)"]
        ONNX_RT["ONNX Runtime<br/>(core dependency)"]
    end
    
    PKG_MOON --> IMP_MOON
    PKG_ONNX --> IMP_ONNX
    
    IMP_MOON -.->|optional| TF
    IMP_MOON -.->|optional| JAX
    IMP_ONNX --> ONNX_RT
    
    style PKG_MOON fill:#f9f9f9
    style PKG_ONNX fill:#f9f9f9
```

**Package Selection Guide:**

- **Use `useful-moonshine`** for model training, experimentation with Keras/TensorFlow, or when using Hugging Face Transformers integration
- **Use `useful-moonshine-onnx`** for production deployments, edge devices, or when prioritizing inference speed and minimal dependencies

**Sources:** [setup.py:18](), [moonshine-onnx/setup.py:18](), Diagram 4 from context

---

## Installing useful-moonshine

### Basic Installation

The core `useful-moonshine` package can be installed with minimal dependencies:

```bash
pip install useful-moonshine
```

This installs the package as the `moonshine` module with the following core dependencies:

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| numba | (latest) | JIT compilation for performance |
| tokenizers | ≥ 0.19.0 | Fast tokenization |
| einops | == 0.8.0 | Tensor operations |
| librosa | ≥ 0.9.0 | Audio loading and preprocessing |
| torch | ≥ 2.4.0 | PyTorch backend |
| keras | == 3.6.0 | Multi-framework model API |

**Sources:** [setup.py:17-35](), [requirements.txt:1-6]()

### Installation with TensorFlow Backend

To use TensorFlow as the backend for Keras:

```bash
pip install useful-moonshine tensorflow
```

Or using the extras syntax:

```bash
pip install useful-moonshine[tensorflow]
```

This installs TensorFlow 2.17.0 specifically, which is the tested version.

**Sources:** [setup.py:36-40]()

### Installation with JAX Backend

For JAX backend support (CPU version):

```bash
pip install useful-moonshine[jax]
```

This installs:
- JAX 0.4.34
- Keras 3.6.0

For CUDA 12 GPU support:

```bash
pip install useful-moonshine[jax-cuda]
```

This installs JAX with CUDA 12 support and Keras 3.6.0.

**Sources:** [setup.py:36-40]()

### Package Module Structure

After installation, the package is imported as `moonshine`:

```python
import moonshine

# Core API available
moonshine.transcribe(model, audio)
moonshine.load_model(model_name)
moonshine.load_audio(audio_path)
moonshine.benchmark(model, audio)
```

**Sources:** [setup.py:19]()

---

## Installing useful-moonshine-onnx

The ONNX package is designed for production deployment with minimal dependencies:

```bash
pip install useful-moonshine-onnx
```

This installs the package as the `moonshine_onnx` module with the following dependencies:

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| numba | ≥ 0.61.2 | JIT compilation for performance |
| tokenizers | ≥ 0.19.0 | Fast tokenization |
| onnxruntime | (latest) | ONNX model inference |
| huggingface_hub | (latest) | Model downloading from HF Hub |
| librosa | (latest) | Audio loading and preprocessing |

**Note:** The ONNX package does **not** require TensorFlow, JAX, or PyTorch, making it much lighter for deployment scenarios.

**Sources:** [moonshine-onnx/setup.py:17-37](), [moonshine-onnx/requirements.txt:1-5]()

### Package Module Structure

After installation, the package is imported as `moonshine_onnx`:

```python
import moonshine_onnx
from moonshine_onnx import MoonshineOnnxModel

# Core API available
moonshine_onnx.transcribe(audio_path)
model = MoonshineOnnxModel(model_name="moonshine/tiny")
text = model.generate(audio_array)
```

**Sources:** [moonshine-onnx/setup.py:19-20]()

---

## Dependency Comparison

```mermaid
graph LR
    subgraph MOON["useful-moonshine Dependencies"]
        MOON_CORE["Core:<br/>numba, tokenizers, einops,<br/>librosa, torch, keras"]
        MOON_OPT_TF["Optional [tensorflow]:<br/>tensorflow==2.17.0"]
        MOON_OPT_JAX["Optional [jax]:<br/>jax==0.4.34, keras==3.6.0"]
    end
    
    subgraph ONNX["useful-moonshine-onnx Dependencies"]
        ONNX_CORE["Core:<br/>numba, tokenizers,<br/>onnxruntime, huggingface_hub,<br/>librosa"]
    end
    
    subgraph SHARED["Shared Dependencies"]
        SHARED_DEPS["numba<br/>tokenizers<br/>librosa"]
    end
    
    MOON_CORE -.-> SHARED_DEPS
    ONNX_CORE -.-> SHARED_DEPS
    
    style MOON_CORE fill:#f9f9f9
    style ONNX_CORE fill:#f9f9f9
    style SHARED_DEPS fill:#f9f9f9
```

**Key Differences:**

| Feature | useful-moonshine | useful-moonshine-onnx |
|---------|------------------|----------------------|
| ML Framework | Requires Keras 3.6.0 + backend | No ML framework required |
| Package Size | Larger (~500MB+ with TensorFlow) | Smaller (~100MB) |
| Use Case | Training, experimentation | Production inference |
| Model Format | Keras checkpoints | ONNX models |
| Model Source | Local assets | HuggingFace Hub |

**Sources:** [requirements.txt:1-6](), [moonshine-onnx/requirements.txt:1-5]()

---

## Virtual Environment Setup

It is recommended to use a virtual environment to avoid dependency conflicts:

### Using venv

```bash
# Create virtual environment
python -m venv moonshine-env

# Activate (Linux/macOS)
source moonshine-env/bin/activate

# Activate (Windows)
moonshine-env\Scripts\activate

# Install package
pip install useful-moonshine-onnx
```

### Using conda

```bash
# Create environment
conda create -n moonshine python=3.10

# Activate
conda activate moonshine

# Install package
pip install useful-moonshine-onnx
```

**Sources:** General Python best practices

---

## Installation Flow Diagram

```mermaid
flowchart TD
    START["User Installation Command"]
    
    subgraph CHOICE["Package Choice"]
        CMD_MOON["pip install useful-moonshine"]
        CMD_MOON_TF["pip install useful-moonshine[tensorflow]"]
        CMD_MOON_JAX["pip install useful-moonshine[jax]"]
        CMD_ONNX["pip install useful-moonshine-onnx"]
    end
    
    subgraph DEPS["Dependency Resolution"]
        MOON_BASE["Install requirements.txt:<br/>numba, tokenizers, einops,<br/>librosa, torch, keras"]
        MOON_TF_DEP["Add tensorflow==2.17.0"]
        MOON_JAX_DEP["Add jax==0.4.34, keras==3.6.0"]
        ONNX_BASE["Install onnx requirements.txt:<br/>numba, tokenizers, onnxruntime,<br/>huggingface_hub, librosa"]
    end
    
    subgraph RESULT["Resulting Modules"]
        MOON_MOD["moonshine module<br/>moonshine.transcribe()<br/>moonshine.load_model()"]
        ONNX_MOD["moonshine_onnx module<br/>moonshine_onnx.transcribe()<br/>MoonshineOnnxModel"]
    end
    
    START --> CHOICE
    
    CMD_MOON --> MOON_BASE
    CMD_MOON_TF --> MOON_BASE --> MOON_TF_DEP
    CMD_MOON_JAX --> MOON_BASE --> MOON_JAX_DEP
    CMD_ONNX --> ONNX_BASE
    
    MOON_BASE --> MOON_MOD
    MOON_TF_DEP --> MOON_MOD
    MOON_JAX_DEP --> MOON_MOD
    ONNX_BASE --> ONNX_MOD
```

This diagram maps installation commands to the actual Python modules and functions available after installation.

**Sources:** [setup.py:17-42](), [moonshine-onnx/setup.py:17-37]()

---

## Verifying Installation

After installation, verify that the package is correctly installed:

### For useful-moonshine

```python
import moonshine
print(moonshine.__version__)  # Should print version number

# Check available functions
print(dir(moonshine))  # Should include: transcribe, load_model, load_audio, benchmark
```

### For useful-moonshine-onnx

```python
import moonshine_onnx
print(moonshine_onnx.__version__)  # Should print version number

# Check available classes and functions
print(dir(moonshine_onnx))  # Should include: transcribe, MoonshineOnnxModel
```

### Testing Basic Functionality

Quick test for ONNX package (requires internet for model download):

```python
import moonshine_onnx

# This will download the model from HuggingFace Hub on first run
text = moonshine_onnx.transcribe("path/to/audio.wav")
print(text)
```

**Note:** On first use, models will be automatically downloaded from HuggingFace Hub to `~/.cache/huggingface/hub/`. This may take a few minutes depending on network speed.

**Sources:** [moonshine/version.py:1](), [moonshine-onnx/setup.py:7-14]()

---

## Common Installation Issues

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: No module named 'moonshine'` | Ensure you installed `useful-moonshine` not `moonshine` |
| `ModuleNotFoundError: No module named 'moonshine_onnx'` | Ensure you installed `useful-moonshine-onnx` (note the hyphen) |
| Version conflicts with Keras | Install in a clean virtual environment; Keras 3.6.0 is required |
| ONNX runtime not found | Run `pip install onnxruntime` explicitly |
| Numba compilation errors | Update numba to latest version: `pip install -U numba` |

---

## Next Steps

After successful installation:
- See [Quick Start Guide](#2.2) for basic usage examples
- See [Model Variants](#3) to choose the appropriate model for your use case
- See [Backends and Deployment](#4) to understand different deployment options

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/c++/README.md](examples/c++/README.md)
- [examples/python/basic_transcription.py](examples/python/basic_transcription.py)
- [examples/python/mic_transcription.py](examples/python/mic_transcription.py)
- [examples/windows/cli-transcriber/README.md](examples/windows/cli-transcriber/README.md)
- [examples/windows/cli-transcriber/download-lib.bat](examples/windows/cli-transcriber/download-lib.bat)
- [python/getting-started-with-moonshine-voice.ipynb](python/getting-started-with-moonshine-voice.ipynb)
- [python/src/moonshine_voice/mic_transcriber.py](python/src/moonshine_voice/mic_transcriber.py)
- [scripts/convert_tokenizer.py](scripts/convert_tokenizer.py)
- [scripts/run-core-tests.bat](scripts/run-core-tests.bat)

</details>



This page provides minimal working examples to get started with Moonshine ASR transcription. It demonstrates the simplest paths to transcribe audio files using the ONNX runtime (recommended for production) and the Transformers backend (recommended for experimentation).

For installation instructions, see [Installation](#2.1). For detailed API documentation, see [Transcription API](#5.1) for the core package and [ONNX Transcription API](#6.3) for the ONNX package. For real-time applications, see [Demo Applications](#9).

## Prerequisites

This guide assumes you have already installed either:
- `useful-moonshine-onnx` (recommended for most use cases)
- `useful-moonshine` with optional TensorFlow or JAX backend
- Hugging Face `transformers` library

See [Installation](#2.1) for setup instructions.

## Quick Start: ONNX Runtime (Recommended)

The ONNX runtime provides the fastest inference and is recommended for production deployments, especially on resource-constrained devices.

### Basic Transcription

```python
import moonshine_onnx

# Transcribe an audio file
text = moonshine_onnx.transcribe(
    moonshine_onnx.ASSETS_DIR / 'beckett.wav', 
    'moonshine/tiny'
)
print(text)
# Output: ['Ever tried ever failed, no matter try again, fail again, fail better.']
```

### Transcribing Your Own Audio

```python
import moonshine_onnx

# Transcribe any audio file (supports WAV, MP3, FLAC, etc.)
result = moonshine_onnx.transcribe('/path/to/audio.wav', 'moonshine/base')
print(result[0])
```

### Non-English Models

```python
import moonshine_onnx

# Korean transcription
korean_text = moonshine_onnx.transcribe('/path/to/korean.wav', 'moonshine/tiny-ko')

# Chinese transcription
chinese_text = moonshine_onnx.transcribe('/path/to/chinese.wav', 'moonshine/tiny-zh')

# Arabic transcription
arabic_text = moonshine_onnx.transcribe('/path/to/arabic.wav', 'moonshine/tiny-ar')
```

Sources: [README.md:89-98](), [moonshine-onnx/src/__init__.py:1-12]()

---

## ONNX Transcription Workflow

```mermaid
graph LR
    AudioFile["Audio File<br/>(WAV/MP3/FLAC)"]
    TranscribeFunc["moonshine_onnx.transcribe()"]
    ModelName["Model Name<br/>'moonshine/tiny'<br/>'moonshine/base'<br/>'moonshine/tiny-ko'"]
    
    LoadAudio["load_audio()<br/>→ numpy array<br/>16kHz, mono"]
    ModelLoad["MoonshineOnnxModel<br/>from HuggingFace Hub"]
    ONNXInference["ONNX Runtime<br/>preprocess.onnx<br/>encode.onnx<br/>cached_decode.onnx"]
    Tokenizer["Tokenizer<br/>tokenizer.json"]
    Result["List[str]<br/>Transcribed text"]
    
    AudioFile --> TranscribeFunc
    ModelName --> TranscribeFunc
    TranscribeFunc --> LoadAudio
    TranscribeFunc --> ModelLoad
    LoadAudio --> ONNXInference
    ModelLoad --> ONNXInference
    ONNXInference --> Tokenizer
    Tokenizer --> Result
```

Sources: [moonshine-onnx/src/__init__.py:1-12](), [README.md:89-98]()

---

## Quick Start: Transformers Backend

The Transformers backend integrates Moonshine into the Hugging Face ecosystem and is useful for experimentation, fine-tuning, and research workflows.

### Basic Usage

```python
import torch
from transformers import AutoProcessor, MoonshineForConditionalGeneration
from datasets import load_dataset

# Load model and processor
processor = AutoProcessor.from_pretrained("UsefulSensors/moonshine-tiny")
model = MoonshineForConditionalGeneration.from_pretrained("UsefulSensors/moonshine-tiny")

# Load sample audio
ds = load_dataset("hf-internal-testing/librispeech_asr_dummy", "clean", split="validation")
audio_array = ds[0]["audio"]["array"]

# Transcribe
inputs = processor(audio_array, return_tensors="pt")
generated_ids = model.generate(**inputs)
transcription = processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
print(transcription)
```

### Using Base Model

```python
from transformers import AutoProcessor, MoonshineForConditionalGeneration

processor = AutoProcessor.from_pretrained("UsefulSensors/moonshine-base")
model = MoonshineForConditionalGeneration.from_pretrained("UsefulSensors/moonshine-base")

# Same transcription workflow as above
```

### Non-English Models with Transformers

```python
from transformers import AutoProcessor, MoonshineForConditionalGeneration

# Korean model
processor = AutoProcessor.from_pretrained("UsefulSensors/moonshine-tiny-ko")
model = MoonshineForConditionalGeneration.from_pretrained("UsefulSensors/moonshine-tiny-ko")

# Japanese model
processor = AutoProcessor.from_pretrained("UsefulSensors/moonshine-tiny-ja")
model = MoonshineForConditionalGeneration.from_pretrained("UsefulSensors/moonshine-tiny-ja")
```

Sources: [README.md:104-127]()

---

## Transformers Backend Architecture

```mermaid
graph TB
    HFRepo["Hugging Face Repository<br/>UsefulSensors/moonshine-*"]
    
    AutoProcessor["AutoProcessor.from_pretrained()"]
    ModelClass["MoonshineForConditionalGeneration<br/>.from_pretrained()"]
    
    AudioInput["Audio Array<br/>numpy.ndarray<br/>16kHz sampling rate"]
    
    ProcessorCall["processor()<br/>return_tensors='pt'"]
    InputTensors["Input Tensors<br/>torch.Tensor"]
    
    Generate["model.generate()"]
    TokenIDs["Generated Token IDs<br/>torch.Tensor"]
    
    BatchDecode["processor.batch_decode()<br/>skip_special_tokens=True"]
    TextOutput["Transcription Text<br/>str"]
    
    HFRepo --> AutoProcessor
    HFRepo --> ModelClass
    
    AudioInput --> ProcessorCall
    AutoProcessor --> ProcessorCall
    ProcessorCall --> InputTensors
    
    InputTensors --> Generate
    ModelClass --> Generate
    Generate --> TokenIDs
    
    TokenIDs --> BatchDecode
    AutoProcessor --> BatchDecode
    BatchDecode --> TextOutput
```

Sources: [README.md:108-125]()

---

## Quick Start: Core Package (Keras Backend)

The Keras backend in the `useful-moonshine` package is deprecated but still available for English models. For new projects, use ONNX runtime or Transformers.

### Basic Usage

```python
import moonshine

# Transcribe with Keras backend
text = moonshine.transcribe(
    moonshine.ASSETS_DIR / 'beckett.wav',
    'moonshine/tiny'
)
print(text)
```

**Note**: The Keras backend only supports English models (`moonshine/tiny` and `moonshine/base`). For non-English models, use ONNX runtime or Transformers.

Sources: [moonshine/__init__.py:1-12](), [README.md:36-48]()

---

## Model Selection Guide

| Use Case | Recommended Model | Backend | Rationale |
|----------|-------------------|---------|-----------|
| Production edge device | `moonshine/tiny` | ONNX | Smallest size (27M params), fastest inference |
| Production server | `moonshine/base` | ONNX | Better accuracy (62M params), still efficient |
| Quick experimentation | `moonshine/tiny` | Transformers | Easy integration with HF ecosystem |
| Fine-tuning | `moonshine/tiny` or `base` | Transformers | Native PyTorch training support |
| Non-English (Korean) | `moonshine/tiny-ko` | ONNX or Transformers | Language-specific model |
| Non-English (Arabic) | `moonshine/tiny-ar` | ONNX or Transformers | Language-specific model |
| Browser deployment | `moonshine/tiny` | ONNX Web | See [Browser Deployment](#4.3) |

Sources: [README.md:15-48]()

---

## Backend Comparison

```mermaid
graph TB
    subgraph "Use Case Decision"
        Production["Production Deployment<br/>Edge/Server"]
        Research["Research & Development<br/>Experimentation"]
        Browser["Web Browser<br/>Client-side"]
    end
    
    subgraph "Backend Selection"
        ONNXRuntime["ONNX Runtime<br/>moonshine_onnx.transcribe()<br/>5x-15x faster than Whisper"]
        Transformers["Transformers<br/>AutoProcessor +<br/>MoonshineForConditionalGeneration"]
        ONNXWeb["ONNX Runtime Web<br/>MoonshineJS<br/>JavaScript API"]
        KerasBackend["Keras Backend<br/>moonshine.transcribe()<br/>(DEPRECATED)"]
    end
    
    subgraph "Key Properties"
        Speed["Speed<br/>Real-time factor > 5x"]
        Integration["HF Ecosystem<br/>Easy fine-tuning"]
        ClientSide["No server required<br/>Privacy-preserving"]
        Legacy["English only<br/>Use alternatives"]
    end
    
    Production --> ONNXRuntime
    Research --> Transformers
    Browser --> ONNXWeb
    
    ONNXRuntime --> Speed
    Transformers --> Integration
    ONNXWeb --> ClientSide
    KerasBackend --> Legacy
```

Sources: [README.md:34-48]()

---

## Audio Format Requirements

All backends accept audio files in common formats (WAV, MP3, FLAC, etc.) and automatically convert them to the required format:

| Property | Requirement | Notes |
|----------|-------------|-------|
| Sample Rate | 16 kHz | Automatically resampled via librosa |
| Channels | Mono | Stereo automatically converted to mono |
| Duration | 0.1s - 64s per segment | Optimal: 5-30 seconds |
| Format | Any supported by librosa | WAV, MP3, FLAC, OGG, etc. |

**Note**: For segments longer than 64 seconds, the audio should be split into smaller chunks before transcription. For real-time streaming applications, see [Live Captions](#9.2) and [WebRTC Demo](#9.3).

Sources: [README.md:89-98](), [README.md:108-125]()

---

## Model Naming Convention

Model names follow a consistent pattern for easy selection:

```mermaid
graph LR
    Pattern["'moonshine/{size}-{language}'"]
    
    Size["Size Options:<br/>• tiny (27M params)<br/>• base (62M params)"]
    Language["Language Tags:<br/>• (none) = English<br/>• -ar = Arabic<br/>• -zh = Chinese<br/>• -ja = Japanese<br/>• -ko = Korean<br/>• -es = Spanish<br/>• -uk = Ukrainian<br/>• -vi = Vietnamese"]
    
    Examples["Examples:<br/>• 'moonshine/tiny'<br/>• 'moonshine/base'<br/>• 'moonshine/tiny-ko'<br/>• 'moonshine/base-es'"]
    
    Pattern --> Size
    Pattern --> Language
    Size --> Examples
    Language --> Examples
```

Sources: [README.md:15-29](), [README.md:98](), [README.md:127]()

---

## Next Steps

After completing this quick start:

- For detailed transcription API parameters, see [Transcription API](#5.1) or [ONNX Transcription API](#6.3)
- For real-time microphone input, see [Command-Line Live Captions](#9.2)
- For web browser integration, see [Browser Deployment](#4.3)
- For performance tuning, see [Performance Characteristics](#8.3)
- For model architecture details, see [Model Architecture](#7)

Sources: [README.md:50-62]()

---

# Page: Python API

# Core Package (useful-moonshine)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/README.md](python/README.md)
- [python/src/moonshine_voice/__init__.py](python/src/moonshine_voice/__init__.py)
- [python/src/moonshine_voice/download.py](python/src/moonshine_voice/download.py)
- [python/src/moonshine_voice/requirements.txt](python/src/moonshine_voice/requirements.txt)
- [scripts/run-benchmarks.py](scripts/run-benchmarks.py)

</details>



## Purpose and Scope

The `useful-moonshine` package is the core Python package providing Keras/TensorFlow-based implementations of the Moonshine automatic speech recognition models. This package serves as the primary development and experimentation interface for Moonshine ASR, offering a high-level API for model loading, audio transcription, and performance benchmarking.

This document covers the package structure, exported APIs, dependency requirements, and architectural organization. For detailed information about specific APIs, see:
- Transcription functionality: [Transcription API](#5.1)
- Model loading and management: [Model Loading and Management](#5.2)
- Audio preprocessing: [Audio Loading and Preprocessing](#5.3)
- Performance measurement: [Benchmarking Tools](#5.4)

For deployment-focused ONNX implementations optimized for resource-constrained devices, see [ONNX Package (useful-moonshine-onnx)](#6).

**Sources:** [setup.py:1-43](), [moonshine/__init__.py:1-13](), [model-card.md:1-55]()

## Package Structure and Exports

The `useful-moonshine` package is distributed via PyPI and organized as a standard Python package with the following structure:

```
useful-moonshine/
├── setup.py              # Package configuration
├── requirements.txt      # Core dependencies
├── moonshine/
│   ├── __init__.py      # Public API exports
│   ├── version.py       # Version information
│   ├── model.py         # Keras model implementations
│   ├── transcribe.py    # High-level transcription API
│   └── assets/          # Model weights and tokenizer
```

### Primary Exports

The package exports the following public API surface through `moonshine/__init__.py`:

| Export | Type | Purpose |
|--------|------|---------|
| `transcribe()` | Function | High-level API for audio transcription |
| `load_model()` | Function | Load Moonshine models from assets |
| `Moonshine` | Class | Keras model class for encoder-decoder architecture |
| `load_audio()` | Function | Load and preprocess audio files |
| `load_tokenizer()` | Function | Load tokenizer for token-to-text conversion |
| `benchmark()` | Function | Measure transcription performance |
| `ASSETS_DIR` | Path | Directory containing model weights and tokenizer |
| `__version__` | String | Package version identifier |

**Sources:** [moonshine/__init__.py:1-13]()

### Exported API Diagram

```mermaid
graph TB
    subgraph "moonshine/__init__.py"
        INIT["Public Exports"]
    end
    
    subgraph "Core Functions"
        TRANSCRIBE["transcribe()"]
        LOAD_MODEL["load_model()"]
        LOAD_AUDIO["load_audio()"]
        LOAD_TOK["load_tokenizer()"]
        BENCHMARK["benchmark()"]
    end
    
    subgraph "Core Classes"
        MOONSHINE["Moonshine"]
    end
    
    subgraph "Constants"
        ASSETS["ASSETS_DIR"]
        VERSION["__version__"]
    end
    
    subgraph "Source Modules"
        MODEL_PY["moonshine/model.py"]
        TRANSCRIBE_PY["moonshine/transcribe.py"]
        VERSION_PY["moonshine/version.py"]
    end
    
    INIT --> TRANSCRIBE
    INIT --> LOAD_MODEL
    INIT --> LOAD_AUDIO
    INIT --> LOAD_TOK
    INIT --> BENCHMARK
    INIT --> MOONSHINE
    INIT --> ASSETS
    INIT --> VERSION
    
    MODEL_PY --> LOAD_MODEL
    MODEL_PY --> MOONSHINE
    TRANSCRIBE_PY --> TRANSCRIBE
    TRANSCRIBE_PY --> BENCHMARK
    TRANSCRIBE_PY --> LOAD_TOK
    TRANSCRIBE_PY --> LOAD_AUDIO
    VERSION_PY --> VERSION
```

**Sources:** [moonshine/__init__.py:1-13]()

## Installation and Dependencies

The package is installed via pip and supports Python 3.8 or higher:

```bash
pip install useful-moonshine
```

### Core Dependencies

The base installation requires the following core dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `numba` | Latest | JIT compilation for performance-critical operations |
| `tokenizers` | ≥0.19.0 | Fast tokenization using Hugging Face tokenizers |
| `einops` | 0.8.0 | Tensor shape manipulation |
| `librosa` | ≥0.9.0 | Audio loading and preprocessing |
| `torch` | ≥2.4.0 | PyTorch backend for tensor operations |
| `keras` | 3.6.0 | Multi-backend deep learning framework |

**Sources:** [requirements.txt:1-7](), [setup.py:30-35]()

### Optional Backend Dependencies

The package supports multiple backend frameworks through optional dependencies:

```bash
# TensorFlow backend
pip install useful-moonshine[tensorflow]

# JAX backend for CPU
pip install useful-moonshine[jax]

# JAX backend for CUDA
pip install useful-moonshine[jax-cuda]
```

#### Optional Extras Configuration

| Extra | Dependencies | Use Case |
|-------|--------------|----------|
| `tensorflow` | `tensorflow==2.17.0` | TensorFlow backend for Keras 3 |
| `jax` | `jax==0.4.34`, `keras==3.6.0` | JAX backend for CPU execution |
| `jax-cuda` | `jax[cuda12]`, `keras==3.6.0` | JAX backend with CUDA 12 support |

**Sources:** [setup.py:36-40]()

### Dependency Architecture

```mermaid
graph TD
    subgraph "Installation Options"
        BASE["pip install useful-moonshine"]
        TF["pip install useful-moonshine[tensorflow]"]
        JAX["pip install useful-moonshine[jax]"]
        JAX_CUDA["pip install useful-moonshine[jax-cuda]"]
    end
    
    subgraph "Core Dependencies"
        NUMBA["numba"]
        TOKENIZERS["tokenizers>=0.19.0"]
        EINOPS["einops==0.8.0"]
        LIBROSA["librosa>=0.9.0"]
        TORCH["torch>=2.4.0"]
        KERAS["keras==3.6.0"]
    end
    
    subgraph "Optional Backend"
        TF_DEP["tensorflow==2.17.0"]
        JAX_DEP["jax==0.4.34"]
        JAX_CUDA_DEP["jax[cuda12]"]
    end
    
    BASE --> NUMBA
    BASE --> TOKENIZERS
    BASE --> EINOPS
    BASE --> LIBROSA
    BASE --> TORCH
    BASE --> KERAS
    
    TF --> TF_DEP
    JAX --> JAX_DEP
    JAX_CUDA --> JAX_CUDA_DEP
```

**Sources:** [setup.py:30-42](), [requirements.txt:1-7]()

## Package Configuration

The package is configured through `setup.py` with the following metadata:

| Attribute | Value |
|-----------|-------|
| Package Name | `useful-moonshine` |
| License | MIT |
| Python Requirement | ≥3.8 |
| Author | Useful Sensors |
| Repository | https://github.com/moonshine-ai/moonshine |
| Description | Speech recognition for live transcription and voice commands |

### Version Management

The package version is dynamically read from `moonshine/version.py` at build time using the `read_version()` function in setup.py. The current version format is a date-based identifier (e.g., "20241016").

**Sources:** [setup.py:7-14](), [setup.py:17-28](), [moonshine/version.py:1-2]()

## Package Architecture Overview

The `useful-moonshine` package implements the Keras/TensorFlow path of the Moonshine dual-architecture system. It serves as the reference implementation for model training, experimentation, and provides the source models for ONNX conversion.

### Dual-Path Architecture Context

```mermaid
graph TB
    subgraph "User Applications"
        USER["User Code"]
    end
    
    subgraph "useful-moonshine Package"
        direction TB
        TRANSCRIBE_K["transcribe()"]
        LOAD_MODEL_K["load_model()"]
        LOAD_AUDIO_K["load_audio()"]
        
        subgraph "Keras Implementation"
            PREPROCESS_K["AudioPreprocessor"]
            ENCODER_K["Encoder"]
            DECODER_K["Decoder"]
        end
        
        ASSETS_K["ASSETS_DIR<br/>weights + tokenizer"]
    end
    
    subgraph "useful-moonshine-onnx Package"
        direction TB
        TRANSCRIBE_O["moonshine_onnx.transcribe()"]
        MODEL_O["MoonshineOnnxModel"]
        
        subgraph "ONNX Runtime"
            PREPROCESS_O["preprocess.onnx"]
            ENCODER_O["encode.onnx"]
            DECODER_O["decode.onnx"]
        end
    end
    
    subgraph "Model Conversion"
        CONVERT["convert_to_onnx.py"]
    end
    
    USER --> TRANSCRIBE_K
    USER --> TRANSCRIBE_O
    
    TRANSCRIBE_K --> LOAD_MODEL_K
    TRANSCRIBE_K --> LOAD_AUDIO_K
    
    LOAD_MODEL_K --> ASSETS_K
    LOAD_MODEL_K --> PREPROCESS_K
    LOAD_MODEL_K --> ENCODER_K
    LOAD_MODEL_K --> DECODER_K
    
    PREPROCESS_K --> CONVERT
    ENCODER_K --> CONVERT
    DECODER_K --> CONVERT
    
    CONVERT --> PREPROCESS_O
    CONVERT --> ENCODER_O
    CONVERT --> DECODER_O
    
    MODEL_O --> PREPROCESS_O
    MODEL_O --> ENCODER_O
    MODEL_O --> DECODER_O
```

**Sources:** [moonshine/__init__.py:1-13]()

### Keras 3 Multi-Backend Support

The package leverages Keras 3's multi-backend architecture, allowing users to choose between TensorFlow, JAX, or PyTorch as the execution backend. This flexibility enables:

- **TensorFlow**: Mature ecosystem with extensive tooling
- **JAX**: High-performance with XLA compilation
- **PyTorch**: Direct integration with PyTorch workflows

The backend is selected through Keras 3's environment configuration and affects model execution but not the API surface.

**Sources:** [setup.py:36-40](), [requirements.txt:6-7]()

## API Usage Patterns

### Basic Transcription Workflow

The typical usage pattern involves three steps:

1. **Load Model**: Initialize the Moonshine model from assets
2. **Load Audio**: Preprocess audio file to required format
3. **Transcribe**: Generate text from audio

```python
import moonshine

# Step 1: Load model
model = moonshine.load_model(model_name='moonshine/tiny')

# Step 2: Load audio
audio = moonshine.load_audio('example.wav')

# Step 3: Transcribe
text = moonshine.transcribe(audio, model)
```

### High-Level API Alternative

For simpler use cases, the `transcribe()` function handles model and audio loading internally:

```python
import moonshine

# One-step transcription
text = moonshine.transcribe('example.wav', 'moonshine/tiny')
```

**Sources:** [moonshine/__init__.py:6-12]()

## Asset Management

The package includes a dedicated assets directory accessible through the `ASSETS_DIR` constant:

```python
from moonshine import ASSETS_DIR

# ASSETS_DIR points to: moonshine/assets/
```

This directory contains:
- **Model Weights**: Pre-trained weights for Moonshine models
- **Tokenizer Configuration**: `tokenizer.json` for text encoding/decoding

The `load_model()` and `load_tokenizer()` functions automatically resolve paths relative to `ASSETS_DIR`.

**Sources:** [moonshine/__init__.py:4-5]()

## Development vs Deployment

The `useful-moonshine` package is optimized for:

| Aspect | Optimization |
|--------|--------------|
| **Primary Use** | Development, experimentation, training |
| **Performance** | Moderate (standard Keras execution) |
| **Flexibility** | High (full model access, gradient computation) |
| **Deployment** | Suitable for server-side with ample resources |

For deployment on resource-constrained devices (edge devices, embedded systems), the [ONNX Package](#6) provides optimized inference with 5x-15x speed improvements through:
- Operator fusion
- Quantization support
- Reduced memory footprint
- Cross-platform ONNX Runtime

**Sources:** [model-card.md:29-36]()

## Package Metadata

The package exposes version information through the `__version__` attribute:

```python
import moonshine

print(moonshine.__version__)  # e.g., "20241016"
```

This version identifier uses a date-based scheme (YYYYMMDD) indicating the release date of the package.

**Sources:** [moonshine/__init__.py:2](), [moonshine/version.py:1-2]()

---

# Page: Transcriber

# Transcription API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/c++/README.md](examples/c++/README.md)
- [examples/windows/cli-transcriber/README.md](examples/windows/cli-transcriber/README.md)
- [examples/windows/cli-transcriber/download-lib.bat](examples/windows/cli-transcriber/download-lib.bat)
- [python/getting-started-with-moonshine-voice.ipynb](python/getting-started-with-moonshine-voice.ipynb)
- [python/src/moonshine_voice/moonshine_api.py](python/src/moonshine_voice/moonshine_api.py)
- [python/src/moonshine_voice/transcriber.py](python/src/moonshine_voice/transcriber.py)
- [scripts/convert_tokenizer.py](scripts/convert_tokenizer.py)
- [scripts/run-core-tests.bat](scripts/run-core-tests.bat)

</details>



## Purpose and Scope

This document details the primary transcription API provided by the `useful-moonshine` package, centered around the `transcribe()` function. This function serves as the main entry point for converting audio to text using Moonshine models.

For information about the ONNX package's transcription API, see [ONNX Transcription API](#6.3). For details on model loading and management, see [Model Loading and Management](#5.2). For audio preprocessing internals, see [Audio Loading and Preprocessing](#5.3).

**Sources:** [moonshine/__init__.py:7-12](), [moonshine/transcribe.py:1-76]()

## Function Signature

The core transcription API is exposed through the `transcribe()` function:

```python
def transcribe(audio, model="moonshine/base")
```

This function accepts audio input in multiple formats and returns the transcribed text as a list of strings (one per batch element).

**Sources:** [moonshine/transcribe.py:29-40]()

## API Overview

```mermaid
graph TD
    USER["User Code"]
    TRANSCRIBE["transcribe(audio, model)"]
    LOAD_AUDIO["load_audio(audio)"]
    ASSERT_SIZE["assert_audio_size(audio)"]
    LOAD_MODEL["load_model(model)"]
    GENERATE["model.generate(audio)"]
    LOAD_TOK["load_tokenizer()"]
    DECODE["tokenizer.decode_batch(tokens)"]
    OUTPUT["List[str]"]
    
    USER --> TRANSCRIBE
    TRANSCRIBE --> LOAD_AUDIO
    LOAD_AUDIO --> ASSERT_SIZE
    TRANSCRIBE --> LOAD_MODEL
    ASSERT_SIZE --> GENERATE
    LOAD_MODEL --> GENERATE
    GENERATE --> LOAD_TOK
    LOAD_TOK --> DECODE
    DECODE --> OUTPUT
    OUTPUT --> USER
    
    TRANSCRIBE -.->|"validation"| ASSERT_SIZE
    TRANSCRIBE -.->|"type check"| LOAD_MODEL
```

**Diagram: Transcribe API Function Dependencies**

The `transcribe()` function orchestrates several components to convert audio to text. It delegates audio loading to `load_audio()`, validates constraints via `assert_audio_size()`, ensures a proper model instance is available via `load_model()`, executes generation through the model's `generate()` method, and finally decodes tokens using a tokenizer.

**Sources:** [moonshine/transcribe.py:29-40]()

## Parameters

### audio Parameter

The `audio` parameter accepts three input formats:

| Input Type | Description | Processing |
|------------|-------------|------------|
| `str` or `Path` | File path to audio file | Loaded via `librosa.load()` at 16kHz sample rate |
| NumPy array | Pre-loaded audio samples | Converted to Keras tensor with batch dimension |
| Keras tensor | Already processed tensor | Used directly (must have batch dimension) |

When a file path is provided, `load_audio()` uses librosa to load the audio and automatically resamples to 16,000 Hz if necessary. The function ensures the audio has the correct shape `[batch, samples]` before returning.

**Sources:** [moonshine/transcribe.py:9-17](), [moonshine/transcribe.py:36]()

### model Parameter

The `model` parameter accepts two formats:

- **String model name** (default: `"moonshine/base"`): Valid model names include `"moonshine/tiny"` and `"moonshine/base"`. When a string is provided, `load_model()` is called internally to instantiate the model.
- **Moonshine instance**: A pre-loaded `Moonshine` model object can be passed directly to avoid reloading the model on repeated calls.

The function validates that the model is a `Moonshine` instance and raises an assertion error if an incompatible type is provided.

**Sources:** [moonshine/transcribe.py:30-34]()

## Audio Input Handling Flow

```mermaid
flowchart TD
    INPUT["audio parameter"]
    CHECK_TYPE{"isinstance(audio,<br/>(str, Path))?"}
    LIBROSA["librosa.load(audio, sr=16_000)"]
    EXPAND_NP{"return_numpy?"}
    NP_OUTPUT["audio = audio[None, ...]"]
    KERAS_CONV["keras.ops.convert_to_tensor(audio)"]
    EXPAND_KERAS["keras.ops.expand_dims(audio, 0)"]
    OUTPUT["audio tensor<br/>[batch, samples]"]
    
    INPUT --> CHECK_TYPE
    CHECK_TYPE -->|"Yes"| LIBROSA
    CHECK_TYPE -->|"No"| OUTPUT
    LIBROSA --> EXPAND_NP
    EXPAND_NP -->|"Yes"| NP_OUTPUT
    EXPAND_NP -->|"No"| KERAS_CONV
    NP_OUTPUT --> OUTPUT
    KERAS_CONV --> EXPAND_KERAS
    EXPAND_KERAS --> OUTPUT
```

**Diagram: Audio Input Normalization in load_audio()**

The `load_audio()` function normalizes various audio input formats into a consistent tensor shape. File paths trigger librosa loading at 16kHz, while arrays and tensors are validated and expanded to include a batch dimension if needed.

**Sources:** [moonshine/transcribe.py:9-17]()

## Audio Validation and Constraints

The `assert_audio_size()` function enforces critical constraints on audio input:

```mermaid
graph TD
    AUDIO["audio tensor"]
    CHECK_SHAPE{"shape has<br/>2 dimensions?"}
    CALC_DUR["num_seconds = size(audio) / 16_000"]
    CHECK_DUR{"0.1s < duration < 64s?"}
    ERROR_SHAPE["AssertionError:<br/>audio should be [batch, samples]"]
    ERROR_DUR["AssertionError:<br/>segment between 0.1s and 64s"]
    RETURN["Return num_seconds"]
    
    AUDIO --> CHECK_SHAPE
    CHECK_SHAPE -->|"No"| ERROR_SHAPE
    CHECK_SHAPE -->|"Yes"| CALC_DUR
    CALC_DUR --> CHECK_DUR
    CHECK_DUR -->|"No"| ERROR_DUR
    CHECK_DUR -->|"Yes"| RETURN
```

**Diagram: Audio Size Validation Logic**

### Validation Rules

| Constraint | Requirement | Error Message |
|------------|-------------|---------------|
| **Shape** | Exactly 2 dimensions `[batch, samples]` | "audio should be of shape [batch, samples]" |
| **Duration** | Between 0.1 seconds and 64 seconds | "Moonshine models support audio segments that are between 0.1s and 64s in a single transcribe call. For transcribing longer segments, pre-segment your audio and provide shorter segments." |
| **Sample Rate** | Implicitly 16,000 Hz (enforced by `load_audio`) | N/A |

The duration is calculated as `size(audio) / 16_000`, assuming the audio has been loaded or provided at the required 16kHz sample rate.

**Sources:** [moonshine/transcribe.py:20-26]()

## Transcription Process

The complete transcription process follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant transcribe
    participant load_audio
    participant assert_audio_size
    participant load_model
    participant Moonshine
    participant load_tokenizer
    participant Tokenizer
    
    User->>transcribe: transcribe(audio, model)
    
    alt model is string
        transcribe->>load_model: load_model(model)
        load_model-->>transcribe: Moonshine instance
    end
    
    transcribe->>load_audio: load_audio(audio)
    
    alt audio is file path
        load_audio->>load_audio: librosa.load(audio, sr=16_000)
    end
    
    load_audio-->>transcribe: audio tensor [batch, samples]
    
    transcribe->>assert_audio_size: assert_audio_size(audio)
    assert_audio_size->>assert_audio_size: validate shape & duration
    assert_audio_size-->>transcribe: num_seconds
    
    transcribe->>Moonshine: model.generate(audio)
    Moonshine->>Moonshine: preprocess → encode → decode
    Moonshine-->>transcribe: tokens [batch, seq_len]
    
    transcribe->>load_tokenizer: load_tokenizer()
    load_tokenizer-->>transcribe: Tokenizer instance
    
    transcribe->>Tokenizer: tokenizer.decode_batch(tokens)
    Tokenizer-->>transcribe: List[str]
    
    transcribe-->>User: transcribed text
```

**Diagram: Complete Transcription Sequence**

The transcription process involves several stages:

1. **Model Resolution**: If a model name string is provided, it's loaded via `load_model()` [moonshine/transcribe.py:30-31]()
2. **Audio Loading**: Audio is normalized to a tensor via `load_audio()` [moonshine/transcribe.py:36]()
3. **Validation**: Audio constraints are checked by `assert_audio_size()` [moonshine/transcribe.py:37]()
4. **Token Generation**: The model's `generate()` method produces token sequences [moonshine/transcribe.py:39]()
5. **Text Decoding**: Tokens are decoded to text using the tokenizer [moonshine/transcribe.py:40]()

**Sources:** [moonshine/transcribe.py:29-40]()

## Return Value

The `transcribe()` function returns a **list of strings**, where each element corresponds to one batch item in the input audio. For typical single-audio transcription (batch size of 1), this returns a list with one string element.

```python
# Example return value for single audio
result = transcribe("audio.wav")
# result: ['this is the transcribed text']

# For batched input (though typically not used)
# result would be: ['first transcription', 'second transcription', ...]
```

The decoded text is produced by the `tokenizers.Tokenizer.decode_batch()` method, which processes the token sequences generated by the model.

**Sources:** [moonshine/transcribe.py:40]()

## Tokenizer Integration

The `load_tokenizer()` function provides access to the tokenizer used for decoding:

```mermaid
graph LR
    ASSETS["ASSETS_DIR"]
    TOK_FILE["tokenizer.json"]
    LOAD["tokenizers.Tokenizer.from_file()"]
    TOKENIZER["Tokenizer instance"]
    
    ASSETS --> TOK_FILE
    TOK_FILE --> LOAD
    LOAD --> TOKENIZER
```

**Diagram: Tokenizer Loading from Assets**

The tokenizer is loaded from `tokenizer.json` located in the package's `ASSETS_DIR`. This tokenizer handles the vocabulary of 32,768 tokens used by Moonshine models (see [Tokenization](#7.5) for architectural details).

**Sources:** [moonshine/transcribe.py:43-46](), [moonshine/__init__.py:4]()

## Error Conditions

The `transcribe()` function raises `AssertionError` under these conditions:

| Condition | Error Message | Location |
|-----------|---------------|----------|
| Model not a `Moonshine` instance | "Expected a Moonshine model or a model name, not a \{type\}" | [moonshine/transcribe.py:32-34]() |
| Audio not 2D | "audio should be of shape [batch, samples]" | [moonshine/transcribe.py:21]() |
| Audio duration out of range | "Moonshine models support audio segments that are between 0.1s and 64s..." | [moonshine/transcribe.py:23-25]() |

## Usage Examples

### Basic File Transcription

```python
import moonshine

# Transcribe with default base model
text = moonshine.transcribe("speech.wav")
print(text[0])

# Transcribe with tiny model
text = moonshine.transcribe("speech.wav", model="moonshine/tiny")
print(text[0])
```

### Reusing a Loaded Model

```python
import moonshine

# Load model once
model = moonshine.load_model("moonshine/base")

# Transcribe multiple files without reloading
for audio_file in audio_files:
    text = moonshine.transcribe(audio_file, model=model)
    print(text[0])
```

### Working with Pre-loaded Audio

```python
import moonshine
import librosa
import numpy as np

# Load audio manually
audio_data, sr = librosa.load("speech.wav", sr=16000)

# Transcribe from numpy array
text = moonshine.transcribe(audio_data)
print(text[0])
```

**Sources:** [moonshine/transcribe.py:29-40]()

## Integration with Benchmarking

The `benchmark()` function provides a similar interface to `transcribe()` but measures performance instead of returning text. See [Benchmarking Tools](#5.4) for details on performance measurement capabilities.

**Sources:** [moonshine/transcribe.py:49-76]()

## Implementation Notes

### Audio Duration Limits

The 64-second upper limit exists because Moonshine models are designed for processing speech segments, not entire audio files. For longer recordings:

1. Pre-segment the audio into chunks ≤ 64 seconds
2. Process each chunk independently with `transcribe()`
3. Concatenate the results

The 0.1-second lower limit prevents issues with very short audio that may not contain meaningful speech content.

### Sample Rate Requirement

The 16kHz sample rate is fundamental to the model architecture. The audio preprocessing pipeline ([Audio Preprocessing Pipeline](#7.1)) uses convolutional layers with specific strides optimized for this sample rate. All audio is automatically resampled to 16kHz by `load_audio()` when loaded from files.

**Sources:** [moonshine/transcribe.py:20-26](), [moonshine/transcribe.py:13]()

## Relationship to ONNX API

While this document covers the core `useful-moonshine` package API, the `useful-moonshine-onnx` package provides a parallel `transcribe()` function with similar semantics but optimized for ONNX runtime. For ONNX-specific details, see [ONNX Transcription API](#6.3).

**Sources:** [moonshine/transcribe.py:1-76]()

---

# Page: MicTranscriber

# MicTranscriber

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/python/basic_transcription.py](examples/python/basic_transcription.py)
- [examples/python/mic_transcription.py](examples/python/mic_transcription.py)
- [python/src/moonshine_voice/mic_transcriber.py](python/src/moonshine_voice/mic_transcriber.py)

</details>



`MicTranscriber` is the Python class that combines microphone capture with speech transcription into a single convenience object. It wraps a `Transcriber` and a sounddevice `InputStream`, handling the audio capture loop so that callers only need to attach listeners and call `start()`/`stop()`.

This page covers the Python implementation only. For the equivalent Swift class that uses `AVAudioEngine`, see [5.2](#5.2). For the underlying `Transcriber` class that `MicTranscriber` delegates to, see [4.1](#4.1). For the `Stream` object created internally, see [4.3](#4.3). For the event types delivered to listeners, see [4.4](#4.4).

---

## Class Overview

`MicTranscriber` is defined in [python/src/moonshine_voice/mic_transcriber.py:16-86]().

It can also be invoked directly as a runnable module:

```
python -m moonshine_voice.mic_transcriber --language en
```

**Internal structure** — the class holds three main objects:

| Attribute | Type | Role |
|---|---|---|
| `self.transcriber` | `Transcriber` | Owns the ONNX models and processing pipeline |
| `self.mic_stream` | `Stream` | The single audio stream created via `transcriber.create_stream()` |
| `self._sd_stream` | `sd.InputStream` | The sounddevice input stream for microphone capture |

Sources: [python/src/moonshine_voice/mic_transcriber.py:16-37]()

---

## Object Composition

**Diagram: MicTranscriber internal composition**

```mermaid
classDiagram
    class MicTranscriber {
        +model_path: str
        +model_arch: ModelArch
        +update_interval: float
        +device: int
        +samplerate: int
        +channels: int
        +blocksize: int
        -transcriber: Transcriber
        -mic_stream: Stream
        -_sd_stream: sd.InputStream
        -_should_listen: bool
        +start()
        +stop()
        +close()
        +add_listener(listener)
        +remove_listener(listener)
        +remove_all_listeners()
        -_start_listening()
    }

    class Transcriber {
        +create_stream(update_interval)
        +close()
    }

    class Stream {
        +start()
        +stop()
        +close()
        +add_audio(data, samplerate)
        +add_listener(listener)
        +remove_listener(listener)
        +remove_all_listeners()
    }

    class sd_InputStream["sd.InputStream"] {
        +start()
        +callback: audio_callback
    }

    MicTranscriber --> Transcriber : "owns"
    MicTranscriber --> Stream : "owns (mic_stream)"
    MicTranscriber --> sd_InputStream : "owns (_sd_stream)"
    Transcriber --> Stream : "creates via create_stream()"
```

Sources: [python/src/moonshine_voice/mic_transcriber.py:16-86]()

---

## Constructor

```python
MicTranscriber(
    model_path: str,
    model_arch: ModelArch = ModelArch.TINY,
    update_interval: float = 0.5,
    device: int = None,
    samplerate: int = 16000,
    channels: int = 1,
    blocksize: int = 1024,
)
```

[python/src/moonshine_voice/mic_transcriber.py:19-36]()

| Parameter | Default | Description |
|---|---|---|
| `model_path` | required | Path to the directory containing ONNX model files |
| `model_arch` | `ModelArch.TINY` | Model architecture enum value (determines which model variant to load) |
| `update_interval` | `0.5` | How often (in seconds) the transcription is refreshed during active speech |
| `device` | `None` | sounddevice device index; `None` uses the system default input device |
| `samplerate` | `16000` | Capture sample rate in Hz passed to `sd.InputStream` |
| `channels` | `1` | Number of audio channels; mono is required for the transcription pipeline |
| `blocksize` | `1024` | Number of frames per audio callback invocation |

The constructor immediately instantiates `Transcriber` and calls `create_stream(update_interval)` on it. The sounddevice stream is **not** opened until `start()` is first called.

Sources: [python/src/moonshine_voice/mic_transcriber.py:19-36]()

---

## Audio Capture Pipeline

**Diagram: Audio callback data flow from microphone to transcription**

```mermaid
flowchart LR
    MIC["Microphone\n(hardware)"]
    SDS["sd.InputStream\n(_sd_stream)"]
    CB["audio_callback(in_data, frames, time, status)"]
    CAST["in_data.astype(np.float32).flatten()"]
    ADDAUDIO["mic_stream.add_audio(audio_data, samplerate)"]
    TRANSCRIBER["Transcriber\n(C++ core)"]
    LISTENERS["TranscriptEventListener\ncallbacks"]

    MIC --> SDS
    SDS --> CB
    CB --> CAST
    CAST --> ADDAUDIO
    ADDAUDIO --> TRANSCRIBER
    TRANSCRIBER --> LISTENERS
```

Sources: [python/src/moonshine_voice/mic_transcriber.py:38-63]()

### `_start_listening()`

[python/src/moonshine_voice/mic_transcriber.py:38-63]()

`_start_listening()` is a private method called once during the first `start()` invocation. It:

1. Defines the `audio_callback` closure, which:
   - Returns immediately if `self._should_listen` is `False`.
   - Prints any status errors from sounddevice.
   - Casts the incoming `in_data` array to `np.float32` and flattens it.
   - Calls `self.mic_stream.add_audio(audio_data, self._samplerate)`.
2. Constructs an `sd.InputStream` with the configured `samplerate`, `blocksize`, `device`, `channels`, and `dtype="float32"`.
3. Calls `.start()` on the sounddevice stream.

The `_should_listen` boolean acts as a lightweight gate inside the callback so that audio is silently ignored when the transcriber is stopped, without needing to tear down and recreate the sounddevice stream on every `start()`/`stop()` cycle.

Sources: [python/src/moonshine_voice/mic_transcriber.py:38-63]()

---

## Lifecycle Methods

### `start()`

[python/src/moonshine_voice/mic_transcriber.py:65-69]()

1. Calls `self.mic_stream.start()` — begins a new transcription session.
2. If `self._sd_stream` is `None` (first call), calls `_start_listening()` to open the sounddevice stream.
3. Sets `self._should_listen = True` so that `audio_callback` begins forwarding data.

### `stop()`

[python/src/moonshine_voice/mic_transcriber.py:71-73]()

1. Sets `self._should_listen = False` — the audio callback stops forwarding data.
2. Calls `self.mic_stream.stop()` — finalizes the current transcription session and delivers any pending `LineCompleted` events.

The sounddevice stream itself is **not** closed on `stop()`, avoiding the overhead of reopening it on the next `start()`.

### `close()`

[python/src/moonshine_voice/mic_transcriber.py:75-77]()

Releases all resources. Calls `mic_stream.close()` followed by `transcriber.close()`. Should be called when the object is no longer needed (e.g., in a `finally` block).

**Diagram: MicTranscriber lifecycle state machine**

```mermaid
stateDiagram-v2
    [*] --> Created : "__init__() called"
    Created --> Listening : "start()\nopens sd.InputStream\nsets _should_listen=True"
    Listening --> Paused : "stop()\n_should_listen=False\nmic_stream.stop()"
    Paused --> Listening : "start()\nmic_stream.start()\n_should_listen=True"
    Paused --> Closed : "close()"
    Listening --> Closed : "close()"
    Closed --> [*]
```

Sources: [python/src/moonshine_voice/mic_transcriber.py:65-77]()

---

## Listener Management

`MicTranscriber` delegates all listener operations directly to `self.mic_stream`:

| Method | Delegation target |
|---|---|
| `add_listener(listener)` | `self.mic_stream.add_listener(listener)` |
| `remove_listener(listener)` | `self.mic_stream.remove_listener(listener)` |
| `remove_all_listeners()` | `self.mic_stream.remove_all_listeners()` |

Listeners must implement the `TranscriptEventListener` abstract base class, or be any callable accepting a `TranscriptEvent`. See [4.4](#4.4) for a full description of event types.

Sources: [python/src/moonshine_voice/mic_transcriber.py:79-86]()

---

## Running as a Module

The file includes a `__main__` block that serves as a ready-to-use CLI transcription tool:

```
python -m moonshine_voice.mic_transcriber --language en [--model-arch N]
```

[python/src/moonshine_voice/mic_transcriber.py:89-161]()

The `__main__` block:
1. Parses `--language` and `--model-arch` arguments.
2. Calls `get_model_for_language()` to resolve the model path and architecture.
3. Instantiates `MicTranscriber`.
4. Selects a listener based on whether stdout is a TTY:
   - `TerminalListener` — uses carriage-return (`\r`) overwriting to update the current line in place.
   - `FileListener` — prints only completed lines (suitable for piped output).
5. Calls `start()` and loops with `time.sleep(0.1)` until `Ctrl+C`.

Sources: [python/src/moonshine_voice/mic_transcriber.py:89-161](), [examples/python/mic_transcription.py:1-78]()

---

## Typical Usage Pattern

The example in [examples/python/mic_transcription.py:49-78]() demonstrates the standard usage pattern:

```
model_path, model_arch = get_model_for_language(language, model_arch)
mic_transcriber = MicTranscriber(model_path=model_path, model_arch=model_arch)
mic_transcriber.add_listener(listener)
mic_transcriber.start()
# ... keep alive ...
mic_transcriber.stop()
mic_transcriber.close()
```

**Diagram: Call sequence for a typical MicTranscriber session**

```mermaid
sequenceDiagram
    participant App
    participant MicTranscriber
    participant Stream["mic_stream (Stream)"]
    participant sd_InputStream["_sd_stream (sd.InputStream)"]
    participant Transcriber

    App->>MicTranscriber: "__init__(model_path, model_arch)"
    MicTranscriber->>Transcriber: "Transcriber(model_path, model_arch)"
    MicTranscriber->>Transcriber: "create_stream(update_interval)"
    Transcriber-->>MicTranscriber: "Stream (mic_stream)"

    App->>MicTranscriber: "add_listener(listener)"
    MicTranscriber->>Stream: "add_listener(listener)"

    App->>MicTranscriber: "start()"
    MicTranscriber->>Stream: "mic_stream.start()"
    MicTranscriber->>sd_InputStream: "_start_listening() → sd.InputStream.start()"

    loop "Audio capture"
        sd_InputStream->>MicTranscriber: "audio_callback(in_data, ...)"
        MicTranscriber->>Stream: "mic_stream.add_audio(float32_data, samplerate)"
        Stream->>Transcriber: "C++ core processes audio"
        Transcriber-->>App: "TranscriptEvent via listener callbacks"
    end

    App->>MicTranscriber: "stop()"
    MicTranscriber->>Stream: "mic_stream.stop()"

    App->>MicTranscriber: "close()"
    MicTranscriber->>Stream: "mic_stream.close()"
    MicTranscriber->>Transcriber: "transcriber.close()"
```

Sources: [python/src/moonshine_voice/mic_transcriber.py:16-161](), [examples/python/mic_transcription.py:49-78]()

---

## Dependencies

| Dependency | Purpose |
|---|---|
| `sounddevice` (`sd`) | Cross-platform audio capture via `sd.InputStream` |
| `numpy` (`np`) | Array type conversion (`astype(np.float32)`, `flatten()`) |
| `moonshine_voice.Transcriber` | ONNX inference pipeline and stream management |
| `moonshine_voice.get_model_for_language` | Model path resolution (used in `__main__` only) |

Sources: [python/src/moonshine_voice/mic_transcriber.py:1-13]()

---

# Page: Stream

# Stream

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/src/moonshine_voice/moonshine_api.py](python/src/moonshine_voice/moonshine_api.py)
- [python/src/moonshine_voice/transcriber.py](python/src/moonshine_voice/transcriber.py)

</details>



This page covers the `Stream` class in the Python `moonshine_voice` package: its purpose, lifecycle, how to create and use multiple streams on a single `Transcriber`, and how listeners receive events from a stream.

For the `Transcriber` class that owns and creates streams, see [4.1](#4.1). For the event types and `TranscriptEventListener` base class that streams dispatch to, see [4.4](#4.4). For the equivalent Swift `Stream`, see [5.1](#5.1).

---

## Purpose

A `Stream` represents one independent audio input channel attached to a `Transcriber`. The primary motivation is **resource sharing**: model weights and inference sessions are expensive to duplicate, so a single `Transcriber` can host multiple streams — one per audio source — without loading additional copies of the models.

If your application has only one audio input (e.g., a microphone), you do not need to work with `Stream` directly. `Transcriber` exposes `start()`, `stop()`, `add_audio()`, and the listener API as pass-throughs to an internal default stream. Use `Stream` explicitly only when you need to multiplex several sources.

---

## Relationship Between Transcriber and Stream

**Diagram: Transcriber ↔ Stream ownership model**

```mermaid
classDiagram
    class Transcriber {
        +_handle int
        +_default_stream Stream
        +create_stream(update_interval, flags) Stream
        +get_default_stream() Stream
        +start()
        +stop()
        +add_audio(audio_data, sample_rate)
        +update_transcription(flags)
        +add_listener(listener)
        +remove_listener(listener)
        +remove_all_listeners()
    }
    class Stream {
        +_handle int
        +_listeners list
        +_update_interval float
        +_stream_time float
        +_last_update_time float
        +start()
        +stop()
        +add_audio(audio_data, sample_rate)
        +update_transcription(flags) Transcript
        +add_listener(listener)
        +remove_listener(listener)
        +remove_all_listeners()
        +close()
    }
    Transcriber "1" --> "1..*" Stream : "owns / delegates to"
    Transcriber --> Stream : "create_stream() returns"
```

Sources: [python/src/moonshine_voice/transcriber.py:239-287]()

---

## Creating a Stream

Streams are obtained by calling `Transcriber.create_stream()`. The method allocates a C-side stream handle via `moonshine_create_stream` and wraps it in a Python `Stream` object.

```
stream = transcriber.create_stream(update_interval=0.5, flags=0)
```

| Parameter | Type | Default | Description |
|---|---|---|---|
| `update_interval` | `float` | inherits from `Transcriber` | Minimum elapsed audio time (seconds) between automatic `update_transcription` calls inside `add_audio` |
| `flags` | `int` | `0` | Reserved; pass `0` |

The returned `Stream` holds an integer `_handle` that pairs with the parent `Transcriber._handle` in every subsequent C API call.

Sources: [python/src/moonshine_voice/transcriber.py:239-252]()

---

## Stream Lifecycle

**Diagram: Stream state transitions**

```mermaid
stateDiagram-v2
    [*] --> "Created": "create_stream()"
    "Created" --> "Active": "start()"
    "Active" --> "Stopped": "stop()"
    "Stopped" --> "Active": "start()"
    "Active" --> "Closed": "close()"
    "Stopped" --> "Closed": "close()"
    "Closed" --> [*]
```

Sources: [python/src/moonshine_voice/transcriber.py:339-471]()

### `start()`

Calls `moonshine_start_stream(transcriber_handle, stream_handle)`. Begins a new transcription session; the internal transcript is reset. Must be called before any `add_audio()` call.

### `stop()`

Calls `moonshine_stop_stream(transcriber_handle, stream_handle)`, then immediately calls `update_transcription(0)` to flush any buffered audio and emit final `LineCompleted` events for any active line.

[python/src/moonshine_voice/transcriber.py:346-358]()

### `close()`

Calls `moonshine_free_stream(transcriber_handle, stream_handle)` to release C-side resources, clears `_handle` to `None`, and removes all listeners. The `Stream` class supports use as a context manager (`with` statement); `__exit__` calls `close()`.

[python/src/moonshine_voice/transcriber.py:466-479]()

---

## Feeding Audio

```python
stream.add_audio(audio_data, sample_rate=16000)
```

| Parameter | Type | Description |
|---|---|---|
| `audio_data` | `List[float]` | Mono PCM samples, −1.0 to 1.0 |
| `sample_rate` | `int` | Source sample rate; the library resamples to 16 kHz internally |

Internally, `add_audio` wraps the Python list in a `ctypes` float array and passes it to `moonshine_transcribe_add_audio_to_stream`. After each call it advances the running `_stream_time` counter. When `_stream_time - _last_update_time >= _update_interval`, `update_transcription(0)` is called automatically, which triggers listener events.

[python/src/moonshine_voice/transcriber.py:359-374]()

---

## Triggering Transcription Updates

```python
transcript = stream.update_transcription(flags=0)
```

Calls `moonshine_transcribe_stream`, parses the returned `TranscriptC` pointer into a Python `Transcript`, then calls `_notify_from_transcript()` to dispatch events. Returns the `Transcript` object.

The flag `MOONSHINE_FLAG_FORCE_UPDATE` (`1 << 0`, defined on `Transcriber`) bypasses the internal 200 ms debounce inside the C library.

[python/src/moonshine_voice/transcriber.py:376-385]()

---

## Event Dispatch Internals

**Diagram: `_notify_from_transcript` → event routing**

```mermaid
flowchart TD
    NT["_notify_from_transcript(transcript)"] --> ForEachLine["for line in transcript.lines"]
    ForEachLine --> CheckNew{"line.is_new?"}
    CheckNew -->|yes| EmitLS["_emit(LineStarted)"]
    CheckNew -->|no| CheckUpdated{"line.is_updated AND NOT is_new AND NOT is_complete?"}
    CheckUpdated -->|yes| EmitLU["_emit(LineUpdated)"]
    CheckUpdated -->|no| CheckTextChanged{"line.has_text_changed?"}
    EmitLS --> CheckTextChanged
    EmitLU --> CheckTextChanged
    CheckTextChanged -->|yes| EmitLTC["_emit(LineTextChanged)"]
    CheckTextChanged -->|no| CheckCompleted{"line.is_complete AND line.is_updated?"}
    EmitLTC --> CheckCompleted
    CheckCompleted -->|yes| EmitLC["_emit(LineCompleted)"]
```

Sources: [python/src/moonshine_voice/transcriber.py:411-421]()

`_emit()` iterates over `_listeners`. For each listener:
- If the listener is an instance of `TranscriptEventListener`, the appropriate method (`on_line_started`, `on_line_updated`, `on_line_text_changed`, `on_line_completed`, or `on_error`) is called directly.
- Otherwise, the listener is called as a plain callable with the event object.

Exceptions thrown by a listener are caught, printed to `stderr`, and re-emitted as an `Error` event to the remaining listeners (not the failing one), to prevent one bad listener from blocking others.

[python/src/moonshine_voice/transcriber.py:423-459]()

---

## Listener Management

All listener methods operate on the `Stream._listeners` list, which holds callables or `TranscriptEventListener` instances.

| Method | Description |
|---|---|
| `add_listener(listener)` | Appends `listener` to `_listeners` |
| `remove_listener(listener)` | Removes `listener` from `_listeners` if present |
| `remove_all_listeners()` | Clears the entire `_listeners` list |

Listeners are per-stream. When using the default stream via the `Transcriber` proxy methods, listeners added with `transcriber.add_listener()` are attached to that default stream only.

[python/src/moonshine_voice/transcriber.py:387-409]()

---

## Multi-Stream Pattern

The diagram below shows a typical multi-source setup, mapping the natural-language concept of "multiple audio inputs" to the concrete classes and C API calls involved.

**Diagram: Two-stream setup with shared Transcriber**

```mermaid
sequenceDiagram
    participant App
    participant T as "Transcriber"
    participant S1 as "Stream (mic)"
    participant S2 as "Stream (system audio)"
    participant CAPI as "moonshine C API"

    App->>T: "create_stream()"
    T->>CAPI: "moonshine_create_stream(t_handle, flags)"
    CAPI-->>T: "stream_handle_1"
    T-->>App: S1

    App->>T: "create_stream()"
    T->>CAPI: "moonshine_create_stream(t_handle, flags)"
    CAPI-->>T: "stream_handle_2"
    T-->>App: S2

    App->>S1: "add_listener(listener_A)"
    App->>S2: "add_listener(listener_B)"

    App->>S1: "start()"
    App->>S2: "start()"

    loop "audio loop"
        App->>S1: "add_audio(mic_chunk, sr)"
        App->>S2: "add_audio(sys_chunk, sr)"
    end

    App->>S1: "stop()"
    App->>S2: "stop()"
```

Sources: [python/src/moonshine_voice/transcriber.py:239-252](), [python/src/moonshine_voice/transcriber.py:321-479](), [python/src/moonshine_voice/moonshine_api.py:226-266]()

Each stream fires events independently. The `stream_handle` integer on every `TranscriptEvent` (`event.stream_handle`) identifies which stream produced that event, allowing a single shared listener to distinguish sources.

[python/src/moonshine_voice/transcriber.py:24-28]()

---

## C API Mapping

The `Stream` class is a Python-side wrapper around a small set of C API functions. The table below shows the direct correspondence.

| Python `Stream` method | C API function | Signature |
|---|---|---|
| `__init__` | `moonshine_create_stream` | `(transcriber_handle, flags) → stream_handle` |
| `close` | `moonshine_free_stream` | `(transcriber_handle, stream_handle) → int` |
| `start` | `moonshine_start_stream` | `(transcriber_handle, stream_handle) → int` |
| `stop` | `moonshine_stop_stream` | `(transcriber_handle, stream_handle) → int` |
| `add_audio` | `moonshine_transcribe_add_audio_to_stream` | `(t_handle, s_handle, audio_data, length, sample_rate, flags) → int` |
| `update_transcription` | `moonshine_transcribe_stream` | `(t_handle, s_handle, flags, out_transcript**) → int` |

Return values from C API calls are passed through `check_error()` (from `moonshine_voice.errors`), which raises a `MoonshineError` on failure.

Sources: [python/src/moonshine_voice/moonshine_api.py:226-266](), [python/src/moonshine_voice/transcriber.py:339-385]()

---

## `Transcriber` as a Single-Stream Proxy

When working with a single audio source, there is no need to call `create_stream()` directly. `Transcriber` lazily creates one default stream (`_default_stream`) on the first call to any of its lifecycle methods and delegates to it.

| `Transcriber` method | Delegates to |
|---|---|
| `start()` | `get_default_stream().start()` |
| `stop()` | `get_default_stream().stop()` |
| `add_audio(...)` | `get_default_stream().add_audio(...)` |
| `update_transcription(...)` | `get_default_stream().update_transcription(...)` |
| `add_listener(...)` | `get_default_stream().add_listener(...)` |
| `remove_listener(...)` | `get_default_stream().remove_listener(...)` |
| `remove_all_listeners()` | `get_default_stream().remove_all_listeners()` |

[python/src/moonshine_voice/transcriber.py:254-286]()

---

# Page: Event System

# Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/src/moonshine_voice/moonshine_api.py](python/src/moonshine_voice/moonshine_api.py)
- [python/src/moonshine_voice/transcriber.py](python/src/moonshine_voice/transcriber.py)

</details>



This page documents the event-driven communication model used by the Moonshine Voice Python API: the `TranscriptEvent` class hierarchy, the `TranscriptEventListener` abstract base class, the `TranscriptLine` and `Transcript` data structures, and the mechanics of how events are dispatched from a `Stream` to registered listeners.

For the `Transcriber` and `Stream` classes that generate and dispatch these events, see [Transcriber (4.1)](#4.1) and [Stream (4.3)](#4.3). For the equivalent Swift API types, see [Swift API (5.1)](#5.1). For the equivalent C++ types, see [C++ Transcriber and Stream (7.1)](#7.1).

---

## Overview

Moonshine Voice uses an event-driven model to notify application code when speech recognition produces results. Rather than requiring callers to poll for transcript state, the library calls registered listener objects whenever meaningful changes occur. The central path is:

1. Audio data is fed into a `Stream`.
2. The `Stream` periodically calls `update_transcription()`, which queries the C core and returns a `Transcript`.
3. Each `TranscriptLine` in the `Transcript` carries boolean flags (`is_new`, `is_updated`, `has_text_changed`, `is_complete`) describing what changed since the last update.
4. `Stream._notify_from_transcript()` inspects these flags and constructs `TranscriptEvent` instances.
5. `Stream._emit()` dispatches those events to all registered listeners.

**Event flow diagram**

```mermaid
flowchart TD
    A["add_audio()"] --> B["moonshine_transcribe_add_audio_to_stream (C API)"]
    B --> C["update_transcription() triggered by interval"]
    C --> D["moonshine_transcribe_stream (C API)"]
    D --> E["Transcript (list of TranscriptLine)"]
    E --> F["Stream._notify_from_transcript()"]
    F --> G{"line flags"}
    G -->|"is_new"| H["LineStarted"]
    G -->|"is_updated\n and not is_new\n and not is_complete"| I["LineUpdated"]
    G -->|"has_text_changed"| J["LineTextChanged"]
    G -->|"is_complete\n and is_updated"| K["LineCompleted"]
    H --> L["Stream._emit()"]
    I --> L
    J --> L
    K --> L
    L --> M["TranscriptEventListener callbacks"]
```

Sources: [python/src/moonshine_voice/transcriber.py:411-421]()

---

## TranscriptEvent Class Hierarchy

All event objects are Python `dataclass` instances. The base class `TranscriptEvent` carries the affected line and the originating stream handle. All concrete event types inherit from it and add no additional fields. The `Error` type is a parallel structure that does not inherit from `TranscriptEvent`.

**Class hierarchy diagram**

```mermaid
classDiagram
    class TranscriptEvent {
        +line: TranscriptLine
        +stream_handle: int
    }
    class LineStarted {
    }
    class LineUpdated {
    }
    class LineTextChanged {
    }
    class LineCompleted {
    }
    class Error {
        +error: Exception
        +stream_handle: int
        +line: Optional~TranscriptLine~
    }

    TranscriptEvent <|-- LineStarted
    TranscriptEvent <|-- LineUpdated
    TranscriptEvent <|-- LineTextChanged
    TranscriptEvent <|-- LineCompleted
```

Sources: [python/src/moonshine_voice/transcriber.py:23-65]()

### Event Type Reference

| Class | Listener Method | When Emitted |
|---|---|---|
| `LineStarted` | `on_line_started()` | A new speech segment is first detected (`line.is_new == True`) |
| `LineUpdated` | `on_line_updated()` | Any line property changes mid-segment (not on start or completion) |
| `LineTextChanged` | `on_line_text_changed()` | The recognized text for a line is revised (`line.has_text_changed == True`) |
| `LineCompleted` | `on_line_completed()` | VAD detects end of a speech segment (`line.is_complete == True`) |
| `Error` | `on_error()` | An exception occurs in a listener or the stream internals |

Sources: [python/src/moonshine_voice/transcriber.py:22-65](), [python/src/moonshine_voice/transcriber.py:411-421]()

### Fields on TranscriptEvent

Every `TranscriptEvent` subclass (except `Error`) carries these two fields:

| Field | Type | Description |
|---|---|---|
| `line` | `TranscriptLine` | The line this event refers to, with its current state |
| `stream_handle` | `int` | Integer handle identifying which `Stream` produced the event |

The `Error` event carries `error: Exception`, `stream_handle: int`, and an optional `line: Optional[TranscriptLine]`.

Sources: [python/src/moonshine_voice/transcriber.py:23-65]()

---

## TranscriptLine

`TranscriptLine` is a Python `dataclass` defined in `moonshine_api.py`. It is the primary data carrier for all event types. Every `TranscriptEvent` exposes the current state of the line through its `.line` attribute.

```mermaid
classDiagram
    class TranscriptLine {
        +text: str
        +start_time: float
        +duration: float
        +line_id: int
        +is_complete: bool
        +is_updated: bool
        +is_new: bool
        +has_text_changed: bool
        +has_speaker_id: bool
        +speaker_id: int
        +speaker_index: int
        +audio_data: Optional~List~float~~
        +last_transcription_latency_ms: int
    }
```

Sources: [python/src/moonshine_voice/moonshine_api.py:99-118]()

### Field Reference

| Field | Type | Description |
|---|---|---|
| `text` | `str` | UTF-8 text recognized for this speech segment. Changes over the segment's lifetime. |
| `start_time` | `float` | Seconds since the session started (`Stream.start()`) when speech was first detected. |
| `duration` | `float` | Duration in seconds of the current segment. |
| `line_id` | `int` | 64-bit collision-resistant identifier, stable across all events for the same segment. |
| `is_complete` | `bool` | `False` until the segment ends; `True` for all subsequent events. |
| `is_updated` | `bool` | `True` if any field changed in the last `update_transcription()` call. |
| `is_new` | `bool` | `True` only on the first update that introduces this line. |
| `has_text_changed` | `bool` | `True` if `text` changed in the last update. Always implies `is_updated`. |
| `has_speaker_id` | `bool` | `True` once a speaker has been identified. Requires `identify_speakers` option. |
| `speaker_id` | `int` | 64-bit identifier for the speaker, designed for cross-session persistence. |
| `speaker_index` | `int` | Ordinal position of the speaker in this session (0-based). Useful for labels like "Speaker 1". |
| `audio_data` | `Optional[List[float]]` | 16 kHz mono PCM audio samples for this segment, as 32-bit floats in range `[-1.0, 1.0]`. May be `None` if `return_audio_data` option is disabled. |
| `last_transcription_latency_ms` | `int` | Time in milliseconds between end of speech detection and text being available. |

Sources: [python/src/moonshine_voice/moonshine_api.py:99-118](), [python/src/moonshine_voice/moonshine_api.py:13-31]()

### Mapping Between C and Python Fields

The Python `TranscriptLine` is parsed from the C structure `transcript_line_t` via `Transcriber._parse_transcript()`. The field name mapping is:

| C field (`TranscriptLineC`) | Python field (`TranscriptLine`) |
|---|---|
| `text` | `text` |
| `audio_data` / `audio_data_count` | `audio_data` |
| `start_time` | `start_time` |
| `duration` | `duration` |
| `id` | `line_id` |
| `is_complete` | `is_complete` |
| `is_updated` | `is_updated` |
| `is_new` | `is_new` |
| `has_text_changed` | `has_text_changed` |
| `has_speaker_id` | `has_speaker_id` |
| `speaker_id` | `speaker_id` |
| `speaker_index` | `speaker_index` |
| `last_transcription_latency_ms` | `last_transcription_latency_ms` |

Sources: [python/src/moonshine_voice/moonshine_api.py:13-31](), [python/src/moonshine_voice/transcriber.py:187-233]()

---

## Transcript

`Transcript` is a `dataclass` containing an ordered list of `TranscriptLine` objects.

```python
@dataclass
class Transcript:
    lines: List[TranscriptLine]
```

- `lines` is ordered in ascending time sequence.
- The transcript is reset on every `Stream.start()` call.
- `update_transcription()` returns the current `Transcript` snapshot, which is also passed internally to `_notify_from_transcript()` to derive events.
- Most applications do not need to inspect `Transcript` directly; the event callbacks provide the same information on demand.

Sources: [python/src/moonshine_voice/moonshine_api.py:121-129]()

---

## TranscriptEventListener

`TranscriptEventListener` is an abstract base class (`ABC`) that provides a structured interface for receiving events. All handler methods have default no-op implementations, so subclasses only need to override the methods they care about.

```mermaid
classDiagram
    class TranscriptEventListener {
        <<abstract>>
        +on_line_started(event: LineStarted) None
        +on_line_updated(event: LineUpdated) None
        +on_line_text_changed(event: LineTextChanged) None
        +on_line_completed(event: LineCompleted) None
        +on_error(event: Error) None
    }
    class IntentRecognizer {
        +on_line_completed(event: LineCompleted) None
    }
    TranscriptEventListener <|-- IntentRecognizer
```

Sources: [python/src/moonshine_voice/transcriber.py:290-317]()

Listeners are registered via `Stream.add_listener()` or the equivalent `Transcriber.add_listener()` convenience method (which delegates to the default stream). Listeners can be either:

- A subclass of `TranscriptEventListener`, in which case the appropriate named method is called.
- Any plain callable (function or lambda), in which case it receives the raw `TranscriptEvent` object.

The dispatch logic in `Stream._emit()` handles both cases:

Sources: [python/src/moonshine_voice/transcriber.py:423-459]()

---

## Event Dispatch Mechanics

### _notify_from_transcript

`Stream._notify_from_transcript()` ([python/src/moonshine_voice/transcriber.py:411-421]()) iterates over all lines in a `Transcript` and emits events based on their boolean flags:

```mermaid
flowchart LR
    subgraph "For each TranscriptLine"
        A{"line.is_new?"}
        B{"line.is_updated\nand not is_new\nand not is_complete?"}
        C{"line.has_text_changed?"}
        D{"line.is_complete\nand is_updated?"}
    end
    A -->|yes| E["emit LineStarted"]
    B -->|yes| F["emit LineUpdated"]
    C -->|yes| G["emit LineTextChanged"]
    D -->|yes| H["emit LineCompleted"]
```

Note that `LineTextChanged` can be emitted on the same update as `LineStarted` if text is already available when the line first appears.

### _emit

`Stream._emit()` ([python/src/moonshine_voice/transcriber.py:423-459]()) sends an event to every registered listener in `Stream._listeners`. If a listener raises an exception:

1. The exception is caught and an `Error` event is constructed.
2. The `Error` event is dispatched to all *other* listeners (not the one that failed).
3. The stream continues processing; a single listener failure does not halt dispatch.

---

## Event Ordering Guarantees

The library provides the following invariants, which hold across all supported platforms:

| Guarantee | Detail |
|---|---|
| `LineStarted` fires exactly once per segment | No segment begins without a `LineStarted` event. |
| `LineCompleted` fires exactly once per segment | Always follows `LineStarted`; never fired more than once. |
| `LineUpdated` and `LineTextChanged` are bounded | Only emitted after `LineStarted` and before `LineCompleted` for a given segment. |
| Update events are not guaranteed | If `update_interval` is large, no intermediate updates may fire. |
| Only one active line per stream at a time | A new `LineStarted` will not fire until the previous segment is complete. |
| Completed lines are immutable | After `LineCompleted`, the library never modifies that line's data. |
| `stop()` flushes active segments | Any in-progress line receives `LineCompleted` when `Stream.stop()` is called. |
| `line_id` is stable | The same 64-bit `line_id` value is carried on every event for a given segment, from `LineStarted` onwards. |

Sources: [README.md:278-287]()

---

## Implementing a Listener

**Minimal subclass example**

```python
class MyListener(TranscriptEventListener):
    def on_line_started(self, event: LineStarted) -> None:
        print(f"Started: {event.line.text!r}")

    def on_line_text_changed(self, event: LineTextChanged) -> None:
        print(f"Update: {event.line.text!r}")

    def on_line_completed(self, event: LineCompleted) -> None:
        print(f"Final: {event.line.text!r}  (speaker #{event.line.speaker_index})")
```

A working example of this pattern with `LineStarted`, `LineTextChanged`, and `LineCompleted` handling is in [python/src/moonshine_voice/transcriber.py:546-565]().

**Plain callable example**

Any callable that accepts a `TranscriptEvent` argument can also be passed to `add_listener()`:

```python
transcriber.add_listener(lambda event: print(type(event).__name__, event.line.text))
```

Sources: [python/src/moonshine_voice/transcriber.py:387-395](), [python/src/moonshine_voice/transcriber.py:423-459]()

---

## Relationship to IntentRecognizer

`IntentRecognizer` is a concrete subclass of `TranscriptEventListener`. It overrides `on_line_completed()` and performs semantic similarity matching on the finalized text. It is added to a `Transcriber` or `Stream` exactly like any other listener. For details, see [IntentRecognizer (4.5)](#4.5).

Sources: [README.md:347-352]()

---

# Page: IntentRecognizer

# IntentRecognizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/python/intent_recognition.py](examples/python/intent_recognition.py)
- [python/src/moonshine_voice/intent_recognizer.py](python/src/moonshine_voice/intent_recognizer.py)
- [test-assets/intent.wav](test-assets/intent.wav)

</details>



This page documents the Python `IntentRecognizer` class: how to initialize it, register and remove intents, process utterances, configure the similarity threshold, use the global `set_on_intent` callback, and integrate it as a `TranscriptEventListener` in a live transcription pipeline. It also documents the `IntentMatch` dataclass and the `IntentHandler` type alias.

For the underlying C++ engine that powers intent matching, see [9.4](). For model downloading (`get_embedding_model`, `EmbeddingModelArch`), see [4.6](). For the event system (`TranscriptEventListener`, `LineCompleted`) that `IntentRecognizer` extends, see [4.4]().

---

## Overview

`IntentRecognizer` matches spoken utterances against a set of registered trigger phrases using semantic similarity rather than exact string matching. It is backed by a Gemma-based sentence embedding model ([8.4]()) running entirely on-device. When the cosine similarity between the embedding of a spoken utterance and the embedding of a trigger phrase exceeds a configurable threshold, the corresponding handler is called.

It has two usage modes:

| Mode | Description |
|---|---|
| **Standalone** | Call `process_utterance(text)` directly with any string |
| **Listener** | Add to a `Transcriber` or `MicTranscriber`; completed transcript lines are automatically forwarded |

---

## Architecture

**Diagram: IntentRecognizer in the processing pipeline**

```mermaid
flowchart TD
    Mic["Microphone / WAV input"]
    MT["MicTranscriber / Transcriber"]
    VAD["VAD (C++ core)"]
    ASR["ASR model (C++ core)"]
    LC["LineCompleted event"]
    IR["IntentRecognizer\n(TranscriptEventListener)"]
    PE["process_utterance()"]
    CE["C API:\nmoonshine_process_utterance"]
    EM["GemmaEmbeddingModel\n(C++ core)"]
    TH["threshold check\n(cosine similarity)"]
    CB["IntentHandler callback\n(trigger, utterance, similarity)"]
    OI["on_intent callback\n(IntentMatch)"]

    Mic --> MT
    MT --> VAD
    VAD --> ASR
    ASR --> LC
    LC --> IR
    IR --> PE
    PE --> CE
    CE --> EM
    EM --> TH
    TH -- "similarity >= threshold" --> CB
    TH -- "similarity >= threshold" --> OI
```

Sources: [python/src/moonshine_voice/intent_recognizer.py:45-349]()

---

## Key Types

**Diagram: Code entities and their relationships**

```mermaid
classDiagram
    class TranscriptEventListener {
        +on_line_completed(event)
        +on_error(event)
    }
    class IntentRecognizer {
        -_handle int
        -_handlers Dict~str~IntentHandler~
        -_c_callbacks Dict~str~_INTENT_CALLBACK~
        -_on_intent_callback Optional~Callable~
        +__init__(model_path, model_arch, model_variant, threshold)
        +register_intent(trigger_phrase, handler)
        +unregister_intent(trigger_phrase) bool
        +process_utterance(utterance) bool
        +threshold float
        +intent_count int
        +clear_intents()
        +set_on_intent(callback)
        +close()
        +on_line_completed(event)
        +on_error(event)
    }
    class IntentMatch {
        +trigger_phrase str
        +utterance str
        +similarity float
    }
    class IntentHandler {
        <<type alias>>
        Callable~str, str, float, None~
    }
    class EmbeddingModelArch {
        <<enum>>
        GEMMA_300M
    }

    TranscriptEventListener <|-- IntentRecognizer
    IntentRecognizer --> IntentMatch : "produces via on_intent callback"
    IntentRecognizer --> IntentHandler : "stores per trigger phrase"
    IntentRecognizer --> EmbeddingModelArch : "constructor arg"
```

Sources: [python/src/moonshine_voice/intent_recognizer.py:24-43](), [python/src/moonshine_voice/intent_recognizer.py:45-349]()

### `IntentMatch`

A `@dataclass` returned to the `set_on_intent` callback.

| Field | Type | Description |
|---|---|---|
| `trigger_phrase` | `str` | The registered phrase that matched |
| `utterance` | `str` | The actual text spoken by the user |
| `similarity` | `float` | Cosine similarity score, range 0.0–1.0 |

Sources: [python/src/moonshine_voice/intent_recognizer.py:36-42]()

### `IntentHandler`

```
IntentHandler = Callable[[str, str, float], None]
```

The signature for per-intent callbacks: `(trigger_phrase: str, utterance: str, similarity: float) -> None`.

Sources: [python/src/moonshine_voice/intent_recognizer.py:24-24]()

---

## Initialization

```python
IntentRecognizer(
    model_path: str,
    model_arch: EmbeddingModelArch = EmbeddingModelArch.GEMMA_300M,
    model_variant: str = "fp32",
    threshold: float = 0.7,
)
```

| Parameter | Type | Default | Description |
|---|---|---|---|
| `model_path` | `str` | — | Directory containing the embedding model files (`.ort` + `tokenizer.bin`) |
| `model_arch` | `EmbeddingModelArch` | `GEMMA_300M` | Model architecture enum; only `GEMMA_300M` is currently supported |
| `model_variant` | `str` | `"fp32"` | Quantization variant: `"fp32"`, `"fp16"`, `"q8"`, `"q4"`, `"q4f16"` |
| `threshold` | `float` | `0.7` | Minimum similarity score to trigger a match (0.0–1.0) |

The constructor calls `moonshine_create_intent_recognizer` via ctypes and stores the returned integer handle. A `MoonshineError` is raised if the handle is negative (e.g., model files not found).

Use `get_embedding_model()` (see [4.6]()) to obtain `model_path` and `model_arch`:

```python
embedding_model_path, embedding_model_arch = get_embedding_model(
    "embeddinggemma-300m", "q4"
)
intent_recognizer = IntentRecognizer(
    model_path=embedding_model_path,
    model_arch=embedding_model_arch,
    model_variant="q4",
    threshold=0.6,
)
```

Sources: [python/src/moonshine_voice/intent_recognizer.py:64-108](), [examples/python/intent_recognition.py:117-133]()

---

## Registering and Removing Intents

### `register_intent(trigger_phrase, handler)`

Registers a trigger phrase and its `IntentHandler`. Internally:

1. The Python handler is stored in `_handlers[trigger_phrase]`.
2. A ctypes-compatible `_INTENT_CALLBACK` closure is created and stored in `_c_callbacks[trigger_phrase]` to prevent garbage collection.
3. `moonshine_register_intent` is called with the handle, encoded trigger phrase, and the C callback.

```python
def on_lights_on(trigger: str, utterance: str, similarity: float):
    print(f"LIGHTS ON — '{utterance}' matched with {similarity:.0%}")

intent_recognizer.register_intent("turn on the lights", on_lights_on)
```

Each trigger phrase can only have one handler. Re-registering the same phrase overwrites the previous handler.

Sources: [python/src/moonshine_voice/intent_recognizer.py:190-231]()

### `unregister_intent(trigger_phrase) -> bool`

Removes the intent for the given phrase. Calls `moonshine_unregister_intent`. Returns `True` if the phrase was found and removed, `False` otherwise. Also removes the Python handler and C callback references.

Sources: [python/src/moonshine_voice/intent_recognizer.py:233-253]()

### `clear_intents()`

Removes all registered intents at once. Calls `moonshine_clear_intents` and clears `_handlers` and `_c_callbacks`.

Sources: [python/src/moonshine_voice/intent_recognizer.py:301-308]()

### `intent_count` (property)

Returns the number of currently registered intents as reported by `moonshine_get_intent_count`.

```python
print(f"Registered {intent_recognizer.intent_count} intents")
```

Sources: [python/src/moonshine_voice/intent_recognizer.py:291-299]()

---

## Processing Utterances

### `process_utterance(utterance: str) -> bool`

Computes the embedding of `utterance` and compares it against all registered trigger phrases. If the highest similarity score exceeds the threshold, the corresponding `IntentHandler` is called. Also calls `_on_intent_callback` (if set) with an `IntentMatch`.

Returns `True` if an intent was matched, `False` otherwise. Raises `MoonshineError` on a negative error code from the C layer.

This method is called automatically in listener mode (see below), but can also be called directly for offline or batch scenarios.

Sources: [python/src/moonshine_voice/intent_recognizer.py:255-274]()

---

## Threshold

### `threshold` (property)

A read/write property backed by `moonshine_get_intent_threshold` and `moonshine_set_intent_threshold`.

| Value | Behavior |
|---|---|
| Low (e.g., 0.4) | More matches; higher false-positive rate |
| High (e.g., 0.85) | Fewer matches; only close paraphrases match |
| Default | 0.7 (constructor), 0.6 (built-in CLI example) |

```python
intent_recognizer.threshold = 0.75
print(intent_recognizer.threshold)  # 0.75
```

Sources: [python/src/moonshine_voice/intent_recognizer.py:276-289]()

---

## Global Intent Callback

### `set_on_intent(callback)`

Sets a single callback that fires for every matched intent, regardless of which trigger phrase was matched. The argument is `Optional[Callable[[IntentMatch], None]]`. Pass `None` to clear it.

This is complementary to per-phrase `IntentHandler`s: both fire on a match. Use `set_on_intent` when centralizing logic (e.g., logging or routing) is more convenient than registering individual handlers.

```python
def on_any_intent(match: IntentMatch):
    print(f"Intent: {match.trigger_phrase}, said: {match.utterance}, score: {match.similarity:.2f}")

intent_recognizer.set_on_intent(on_any_intent)
```

Sources: [python/src/moonshine_voice/intent_recognizer.py:310-322]()

---

## Integration as a `TranscriptEventListener`

`IntentRecognizer` extends `TranscriptEventListener`. Adding it to a `Transcriber` or `MicTranscriber` with `add_listener()` causes `on_line_completed` to be invoked automatically for each completed transcript line.

```python
mic_transcriber.add_listener(intent_recognizer)
mic_transcriber.start()
```

**`on_line_completed(event: LineCompleted)`** strips whitespace from `event.line.text` and calls `process_utterance()` on any non-empty result. `on_error` is implemented as a no-op.

Multiple listeners can coexist. A typical setup uses both a display listener and the `IntentRecognizer`:

```python
mic_transcriber.add_listener(transcript_printer)
mic_transcriber.add_listener(intent_recognizer)
```

**Diagram: Listener dispatch flow**

```mermaid
sequenceDiagram
    participant T as "Transcriber (C++ core)"
    participant EL as "event dispatch loop"
    participant TP as "TranscriptPrinter\n(TranscriptEventListener)"
    participant IR as "IntentRecognizer\n(TranscriptEventListener)"
    participant PU as "process_utterance()"
    participant CA as "IntentHandler / on_intent callback"

    T->>EL: "LineCompleted event"
    EL->>TP: "on_line_completed(event)"
    EL->>IR: "on_line_completed(event)"
    IR->>PU: "utterance = event.line.text.strip()"
    PU->>CA: "if similarity >= threshold"
```

Sources: [python/src/moonshine_voice/intent_recognizer.py:323-349](), [examples/python/intent_recognition.py:147-153]()

---

## Resource Management

`IntentRecognizer` should be explicitly closed when no longer needed. Three options:

**Explicit `close()`:**
```python
intent_recognizer.close()
```

**Context manager:**
```python
with IntentRecognizer(...) as ir:
    ir.register_intent(...)
    # use ir
# freed automatically
```

**Destructor (`__del__`):** Calls `close()` if the handle is still open. Relying on `__del__` is not recommended in CPython when order of cleanup matters.

`close()` calls `moonshine_free_intent_recognizer` and clears `_handlers` and `_c_callbacks`.

Sources: [python/src/moonshine_voice/intent_recognizer.py:169-188]()

---

## C API Mapping

`IntentRecognizer` is a thin Python wrapper over the C API in `moonshine-c-api.h`. The handle returned by `moonshine_create_intent_recognizer` is an `int32` index into a C-side table.

| Python method | C API function |
|---|---|
| `__init__` | `moonshine_create_intent_recognizer` |
| `close()` | `moonshine_free_intent_recognizer` |
| `register_intent()` | `moonshine_register_intent` |
| `unregister_intent()` | `moonshine_unregister_intent` |
| `process_utterance()` | `moonshine_process_utterance` |
| `threshold` (get) | `moonshine_get_intent_threshold` |
| `threshold` (set) | `moonshine_set_intent_threshold` |
| `intent_count` | `moonshine_get_intent_count` |
| `clear_intents()` | `moonshine_clear_intents` |

All C function signatures are configured via ctypes in `_setup_function_signatures()`.

Sources: [python/src/moonshine_voice/intent_recognizer.py:110-168]()

---

## Complete Example

The following is a condensed version of `examples/python/intent_recognition.py`:

```python
from moonshine_voice import (
    MicTranscriber, IntentRecognizer,
    get_model_for_language, get_embedding_model,
)

model_path, model_arch = get_model_for_language("en")
emb_path, emb_arch = get_embedding_model("embeddinggemma-300m", "q4")

intent_recognizer = IntentRecognizer(
    model_path=emb_path,
    model_arch=emb_arch,
    model_variant="q4",
    threshold=0.6,
)

intent_recognizer.register_intent(
    "turn on the lights",
    lambda t, u, s: print(f"LIGHTS ON ({s:.0%})")
)

mic_transcriber = MicTranscriber(model_path=model_path, model_arch=model_arch)
mic_transcriber.add_listener(intent_recognizer)
mic_transcriber.start()
# ... wait / sleep loop ...
mic_transcriber.stop()
intent_recognizer.close()
mic_transcriber.close()
```

Sources: [examples/python/intent_recognition.py:116-175]()

---

# Page: Model Management

# Model Loading and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/README.md](python/README.md)
- [python/src/moonshine_voice/__init__.py](python/src/moonshine_voice/__init__.py)
- [python/src/moonshine_voice/download.py](python/src/moonshine_voice/download.py)
- [python/src/moonshine_voice/download_file.py](python/src/moonshine_voice/download_file.py)
- [python/src/moonshine_voice/errors.py](python/src/moonshine_voice/errors.py)
- [python/src/moonshine_voice/requirements.txt](python/src/moonshine_voice/requirements.txt)
- [python/src/moonshine_voice/utils.py](python/src/moonshine_voice/utils.py)
- [scripts/run-benchmarks.py](scripts/run-benchmarks.py)

</details>



This document explains how models are loaded and managed in the `useful-moonshine` package. It covers the `load_model()` function, available model variants, weight management strategies, and the `Moonshine` class lifecycle. For information about using loaded models for transcription, see [Transcription API](#5.1). For ONNX-specific model loading, see [MoonshineOnnxModel Class](#6.1).

## Overview

The core package provides a simple interface for loading pre-trained Moonshine models through the `load_model()` function exported from the `moonshine` module. This function handles model instantiation, architecture configuration, and automatic weight downloading from HuggingFace Hub.

Sources: [moonshine/__init__.py:1-12]()

## Model Loading Function

The `load_model()` function is the primary entry point for obtaining a ready-to-use Moonshine model instance. It accepts a model name string and returns a fully initialized `Moonshine` object with pre-trained weights loaded.

**Model Loading Flow**

```mermaid
flowchart TB
    User["User Code"]
    LoadModel["load_model(model_name)"]
    ValidateName{"Validate model_name"}
    CreateBase["Moonshine(416, 416, 8, 8, 8)"]
    CreateTiny["Moonshine(288, 288, 8, 6, 6)"]
    GetWeights["_get_weights(variant)"]
    HFHub["HuggingFace Hub<br/>UsefulSensors/moonshine"]
    LoadWeights["model._load_weights()"]
    ReturnModel["Return Moonshine instance"]
    Error["AssertionError"]
    
    User --> LoadModel
    LoadModel --> ValidateName
    ValidateName -->|"moonshine/base"| CreateBase
    ValidateName -->|"moonshine/tiny"| CreateTiny
    ValidateName -->|"invalid"| Error
    CreateBase --> GetWeights
    CreateTiny --> GetWeights
    GetWeights --> HFHub
    HFHub -->|"preprocessor.weights.h5<br/>encoder.weights.h5<br/>decoder.weights.h5"| LoadWeights
    LoadWeights --> ReturnModel
    ReturnModel --> User
```

Sources: [moonshine/model.py:636-657]()

### Function Signature

```python
def load_model(model_name: str) -> Moonshine
```

The function accepts one parameter:
- `model_name`: String identifier for the model variant. Must be either `"moonshine/base"` or `"moonshine/tiny"`.

**Supported Model Names:**

| Model Name | Description |
|------------|-------------|
| `moonshine/base` | Larger model with 62M parameters (61M reported in documentation) |
| `moonshine/tiny` | Smaller model with 27M parameters |

Sources: [moonshine/model.py:647-656]()

### Implementation Details

The function follows a branching pattern based on the model name:

1. **Name Validation**: Checks if the provided `model_name` matches a supported variant
2. **Architecture Instantiation**: Creates a `Moonshine` object with variant-specific hyperparameters
3. **Weight Retrieval**: Calls `_get_weights()` to download weight files from HuggingFace
4. **Weight Loading**: Invokes `model._load_weights()` to populate model parameters
5. **Return**: Returns the fully initialized model instance

If an invalid model name is provided, the function raises an `AssertionError` with the message: `"{model_name} not a valid moonshine model"`.

Sources: [moonshine/model.py:647-657]()

## Available Model Variants

Each model variant is defined by a specific set of architectural hyperparameters passed to the `Moonshine` class constructor.

**Model Architecture Parameters**

```mermaid
graph TB
    subgraph Base["moonshine/base"]
        BaseParams["<b>Moonshine Constructor</b><br/>dim=416<br/>inner_dim=416<br/>n_head=8<br/>enc_n_layers=8<br/>dec_n_layers=8"]
    end
    
    subgraph Tiny["moonshine/tiny"]
        TinyParams["<b>Moonshine Constructor</b><br/>dim=288<br/>inner_dim=288<br/>n_head=8<br/>enc_n_layers=6<br/>dec_n_layers=6"]
    end
    
    subgraph Components["Shared Architecture"]
        Preproc["AudioPreprocessor(dim)"]
        Enc["Encoder(enc_n_layers, dim,<br/>inner_dim, n_head, ...)"]
        Dec["Decoder(dec_n_layers, dim,<br/>inner_dim, n_head, ...)"]
    end
    
    BaseParams --> Preproc
    BaseParams --> Enc
    BaseParams --> Dec
    TinyParams --> Preproc
    TinyParams --> Enc
    TinyParams --> Dec
```

Sources: [moonshine/model.py:648-655]()

### Parameter Comparison Table

| Parameter | moonshine/base | moonshine/tiny | Description |
|-----------|---------------|----------------|-------------|
| `dim` | 416 | 288 | Model embedding dimension |
| `inner_dim` | 416 | 288 | Inner dimension for attention |
| `n_head` | 8 | 8 | Number of attention heads |
| `enc_n_layers` | 8 | 6 | Number of encoder layers |
| `dec_n_layers` | 8 | 6 | Number of decoder layers |
| `enc_ff_mult` | 4 (default) | 4 (default) | Encoder feedforward multiplier |
| `dec_ff_mult` | 4 (default) | 4 (default) | Decoder feedforward multiplier |
| `enc_ff_swiglu` | False (default) | False (default) | Use SwiGLU in encoder |
| `dec_ff_swiglu` | True (default) | True (default) | Use SwiGLU in decoder |
| `vocab_size` | 32768 (default) | 32768 (default) | Vocabulary size |

The key differences between variants are:
- **Model dimension**: Base uses 416-dim embeddings vs Tiny's 288-dim
- **Layer depth**: Base has 8 encoder/decoder layers vs Tiny's 6

Sources: [moonshine/model.py:578-604](), [moonshine/model.py:648-655]()

## Weight Management

Weights are stored as HDF5 files on HuggingFace Hub under the repository `UsefulSensors/moonshine`. Each model variant has three separate weight files corresponding to the three main components.

### Weight File Structure

The `_get_weights()` helper function retrieves weight files from HuggingFace Hub:

```mermaid
flowchart LR
    GetWeights["_get_weights(model_name)"]
    HFDownload["hf_hub_download()"]
    Repo["Repository:<br/>UsefulSensors/moonshine"]
    
    subgraph Files["Weight Files (per variant)"]
        PrepWeights["preprocessor.weights.h5"]
        EncWeights["encoder.weights.h5"]
        DecWeights["decoder.weights.h5"]
    end
    
    GetWeights --> HFDownload
    HFDownload --> Repo
    Repo --> PrepWeights
    Repo --> EncWeights
    Repo --> DecWeights
    PrepWeights --> Return["Returns tuple of<br/>file paths"]
    EncWeights --> Return
    DecWeights --> Return
```

Sources: [moonshine/model.py:636-644]()

### Weight File Naming Convention

For each model variant (e.g., "base" or "tiny"), the weight files are organized in a subfolder structure:

- **Subfolder**: `{variant}/` (e.g., `base/` or `tiny/`)
- **Files**:
  - `preprocessor.weights.h5` - Audio preprocessing layer weights
  - `encoder.weights.h5` - Transformer encoder weights
  - `decoder.weights.h5` - Transformer decoder weights

The `_get_weights()` function returns a generator that yields the three file paths in order.

Sources: [moonshine/model.py:636-644]()

### Weight Loading Process

The `Moonshine._load_weights()` method loads the downloaded weight files into the model's three main components:

**Weight Loading Sequence**

```mermaid
sequenceDiagram
    participant load_model
    participant _get_weights
    participant HF as HuggingFace Hub
    participant _load_weights
    participant preprocess as preprocessor.preprocess
    participant encoder as encoder.encoder
    participant decoder as decoder.uncached_call
    
    load_model->>_get_weights: Get weight paths for variant
    _get_weights->>HF: hf_hub_download(preprocessor.weights.h5)
    HF-->>_get_weights: Local file path
    _get_weights->>HF: hf_hub_download(encoder.weights.h5)
    HF-->>_get_weights: Local file path
    _get_weights->>HF: hf_hub_download(decoder.weights.h5)
    HF-->>_get_weights: Local file path
    _get_weights-->>load_model: (prep_path, enc_path, dec_path)
    
    load_model->>_load_weights: Load weights into model
    _load_weights->>preprocess: load_weights(preprocessor_weights)
    _load_weights->>encoder: load_weights(encoder_weights)
    _load_weights->>decoder: load_weights(decoder_weights)
    _load_weights-->>load_model: Weights loaded
```

Sources: [moonshine/model.py:605-609](), [moonshine/model.py:636-657]()

The `_load_weights()` method implementation:

```python
def _load_weights(self, preprocessor_weights, encoder_weights, decoder_weights):
    self.preprocessor.preprocess.load_weights(preprocessor_weights)
    self.encoder.encoder.load_weights(encoder_weights)
    self.decoder.uncached_call.load_weights(decoder_weights)
```

Note that decoder weights are loaded only into the `uncached_call` model, not the `cached_call` model. This is because both decoder variants share the same underlying layer weights.

Sources: [moonshine/model.py:605-609]()

## Moonshine Class Structure

The `Moonshine` class is a container object that orchestrates three main neural network components: preprocessor, encoder, and decoder. It provides the high-level `generate()` method for autoregressive token generation.

**Moonshine Class Architecture**

```mermaid
classDiagram
    class Moonshine {
        +AudioPreprocessor preprocessor
        +Encoder encoder
        +Decoder decoder
        +int dim
        +int inner_dim
        +int n_head
        +int enc_n_layers
        +int dec_n_layers
        +__init__(dim, inner_dim, n_head, enc_n_layers, dec_n_layers, ...)
        +_load_weights(preprocessor_weights, encoder_weights, decoder_weights)
        +generate(audio, max_len) array
    }
    
    class AudioPreprocessor {
        +Model preprocess
        +__init__(dim)
        +set_weights(weights)
        +__call__(inputs) tensor
    }
    
    class Encoder {
        +Model encoder
        +__init__(n_layers, dim, inner_dim, n_head, ...)
        +set_weights(weights)
        +__call__(x, seq_len) tensor
    }
    
    class Decoder {
        +ReversibleEmbedding embedding_layer
        +List~DecoderLayer~ decoder_layers
        +LayerNormalization post_norm
        +Model uncached_call
        +Model cached_call
        +__init__(n_layers, dim, inner_dim, n_head, vocab_size, ...)
        +set_weights(weights)
    }
    
    Moonshine *-- AudioPreprocessor
    Moonshine *-- Encoder
    Moonshine *-- Decoder
```

Sources: [moonshine/model.py:578-634]()

### Constructor Parameters

The `Moonshine.__init__()` method accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dim` | int | - | Model embedding dimension |
| `inner_dim` | int | - | Inner dimension for multi-head attention |
| `n_head` | int | - | Number of attention heads |
| `enc_n_layers` | int | - | Number of encoder transformer layers |
| `dec_n_layers` | int | - | Number of decoder transformer layers |
| `enc_ff_mult` | int | 4 | Encoder feedforward multiplier |
| `dec_ff_mult` | int | 4 | Decoder feedforward multiplier |
| `enc_ff_swiglu` | bool | False | Use SwiGLU activation in encoder |
| `dec_ff_swiglu` | bool | True | Use SwiGLU activation in decoder |
| `vocab_size` | int | 32768 | Vocabulary size for tokenization |

Sources: [moonshine/model.py:579-604]()

### Component Initialization

During initialization, the constructor creates three component objects:

1. **AudioPreprocessor**: Initialized with the model dimension
2. **Encoder**: Initialized with encoder-specific parameters
3. **Decoder**: Initialized with decoder-specific parameters and vocabulary size

The constructor also stores architecture metadata as instance attributes (`dim`, `inner_dim`, `n_head`, `enc_n_layers`, `dec_n_layers`) for reference.

Sources: [moonshine/model.py:592-604]()

## Model Lifecycle

The typical lifecycle of a Moonshine model instance involves four phases: loading, inference, memory management, and cleanup.

**Model Lifecycle Phases**

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    Uninitialized --> Instantiated: load_model(name)
    
    state Instantiated {
        [*] --> ArchitectureCreated: Moonshine() constructor
        ArchitectureCreated --> WeightsDownloading: _get_weights()
        WeightsDownloading --> WeightsLoading: _load_weights()
        WeightsLoading --> Ready
    }
    
    Instantiated --> Ready
    
    state Ready {
        [*] --> Idle
        Idle --> Preprocessing: generate(audio)
        Preprocessing --> Encoding: preprocessor()
        Encoding --> Decoding: encoder()
        Decoding --> TokenGeneration: decoder.uncached_call()
        TokenGeneration --> CachedDecoding: decoder.cached_call()
        CachedDecoding --> CachedDecoding: Loop until EOS
        CachedDecoding --> Idle: Return tokens
    }
    
    Ready --> [*]: Reference released
```

Sources: [moonshine/model.py:610-634](), [moonshine/model.py:647-657]()

### Loading Phase

1. User calls `load_model(model_name)`
2. Function validates model name and selects architecture parameters
3. `Moonshine` instance created with uninitialized weights
4. `_get_weights()` downloads weight files from HuggingFace Hub (cached after first download)
5. `_load_weights()` populates model parameters from files
6. Fully initialized model returned to user

### Inference Phase

The `generate()` method implements the autoregressive generation loop:

1. **Audio Preprocessing**: Converts raw audio to features via `self.preprocessor()`
2. **Encoding**: Processes audio features through `self.encoder()` to produce context vectors
3. **Uncached Decoding**: First token generated using `decoder.uncached_call()` which initializes KV caches
4. **Cached Decoding Loop**: Subsequent tokens generated using `decoder.cached_call()` for efficiency
5. **Termination**: Loop exits when EOS token (ID=2) is generated or `max_len` is reached

Sources: [moonshine/model.py:610-634]()

### Memory Considerations

Model instances maintain several large tensors in memory:

- **Model Weights**: Stored in Keras layer objects (preprocessor, encoder, decoder)
- **KV Caches**: Generated during decoding and passed between cached decoder calls
- **Intermediate Activations**: Created during forward passes

The model does not provide explicit memory management methods. Users should rely on Python's garbage collection to reclaim memory when model instances are no longer referenced.

### Weight Reuse

HuggingFace Hub's `hf_hub_download()` function automatically caches downloaded weight files locally. Subsequent calls to `load_model()` with the same model name will reuse cached files rather than re-downloading, significantly improving load times.

Sources: [moonshine/model.py:636-644]()

## Usage Example

Basic usage pattern for loading and using a model:

```python
import moonshine

# Load model (downloads weights on first call, uses cache subsequently)
model = moonshine.load_model("moonshine/tiny")

# Model is ready for inference
# See Transcription API documentation for usage
```

For complete transcription workflows, see [Transcription API](#5.1).

Sources: [moonshine/__init__.py:1-12](), [moonshine/model.py:647-657]()

---

# Page: Swift API

# Swift API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/moonshine-utils/test-utils.h](core/moonshine-utils/test-utils.h)
- [examples/macos/BasicTranscription/BasicTranscription.xcodeproj/project.xcworkspace/contents.xcworkspacedata](examples/macos/BasicTranscription/BasicTranscription.xcodeproj/project.xcworkspace/contents.xcworkspacedata)
- [examples/macos/BasicTranscription/BasicTranscription.xcodeproj/xcshareddata/xcschemes/BasicTranscription.xcscheme](examples/macos/BasicTranscription/BasicTranscription.xcodeproj/xcshareddata/xcschemes/BasicTranscription.xcscheme)
- [examples/macos/BasicTranscription/BasicTranscription.xcodeproj/xcuserdata/petewarden.xcuserdatad/xcschemes/xcschememanagement.plist](examples/macos/BasicTranscription/BasicTranscription.xcodeproj/xcuserdata/petewarden.xcuserdatad/xcschemes/xcschememanagement.plist)
- [examples/macos/BasicTranscription/project.yml](examples/macos/BasicTranscription/project.yml)
- [scripts/build-swift.sh](scripts/build-swift.sh)
- [swift/Package.swift](swift/Package.swift)
- [swift/Package.swift.remote](swift/Package.swift.remote)
- [swift/README.md](swift/README.md)
- [swift/Sources/MoonshineVoice/Errors.swift](swift/Sources/MoonshineVoice/Errors.swift)
- [swift/Sources/MoonshineVoice/Events.swift](swift/Sources/MoonshineVoice/Events.swift)
- [swift/Sources/MoonshineVoice/MoonshineAPI.swift](swift/Sources/MoonshineVoice/MoonshineAPI.swift)
- [swift/Sources/MoonshineVoice/Stream.swift](swift/Sources/MoonshineVoice/Stream.swift)
- [swift/Sources/MoonshineVoice/Transcriber.swift](swift/Sources/MoonshineVoice/Transcriber.swift)
- [swift/Sources/MoonshineVoice/Transcript.swift](swift/Sources/MoonshineVoice/Transcript.swift)
- [swift/Tests/MoonshineVoiceTests/TranscriberTests.swift](swift/Tests/MoonshineVoiceTests/TranscriberTests.swift)

</details>



This page covers the `MoonshineVoice` Swift package: its package structure, binary framework dependency, public types, and the relationship between its classes. It targets iOS and macOS developers integrating Moonshine Voice into native Apple platform applications.

For step-by-step integration instructions using Swift Package Manager, see [Swift Package Integration](#5.3). For the `MicTranscriber` class that wraps `AVAudioEngine`, see [MicTranscriber](#5.2). For `Transcriber` and `Stream` API details, see [Transcriber and Stream](#5.1).

---

## Package Structure

The Swift package lives in the `swift/` directory and is defined by [swift/Package.swift]().

| Layer | Target Name | Type | Role |
|---|---|---|---|
| C library wrapper | `Moonshine` | Binary XCFramework | Wraps the compiled C API (`moonshine-c-api.h`) |
| Swift API | `MoonshineVoice` | Static library | Public Swift classes and protocols |
| Tests | `MoonshineVoiceTests` | Test target | XCTest-based integration tests |

**Supported platforms:**
- iOS 14+
- macOS 13+

The `MoonshineVoice` target depends on `Moonshine` (the binary XCFramework) and links `libc++` via linker settings [swift/Package.swift:26-28]().

---

## XCFramework Binary Target

The `Moonshine` binary target bundles the compiled C core for all supported architectures. In development, the local path `Moonshine.xcframework` is used. In released versions distributed via SPM, a remote URL and SHA256 checksum are used instead [swift/Package.swift.remote:14-20]().

The XCFramework contains slices for:
- `ios-arm64` (physical devices)
- `ios-arm64_x86_64-simulator` (simulator)
- `macos-arm64_x86_64` (macOS)

Each slice includes `moonshine-c-api.h` and a `module.modulemap` so that Swift can import the C API directly as `import Moonshine` [scripts/build-swift.sh:59-70]().

---

## Source File Layout

**Title: MoonshineVoice source file organization**

```mermaid
graph TD
    subgraph "swift/Sources/MoonshineVoice"
        A["Transcriber.swift\n(Transcriber)"]
        B["Stream.swift\n(Stream)"]
        C["MoonshineAPI.swift\n(MoonshineAPI, TranscriberOption)"]
        D["Transcript.swift\n(Transcript, TranscriptLine)"]
        E["Events.swift\n(TranscriptEvent, LineStarted,\nLineUpdated, LineTextChanged,\nLineCompleted, TranscriptError)"]
        F["Errors.swift\n(MoonshineError, checkError)"]
        G["MicTranscriber.swift\n(MicTranscriber)"]
    end

    A --> C
    A --> B
    B --> C
    B --> D
    B --> E
    C --> D
    A --> E
    A --> F
    B --> F
    G --> A
```

Sources: [swift/Sources/MoonshineVoice/Transcriber.swift](), [swift/Sources/MoonshineVoice/Stream.swift](), [swift/Sources/MoonshineVoice/MoonshineAPI.swift](), [swift/Sources/MoonshineVoice/Transcript.swift](), [swift/Sources/MoonshineVoice/Events.swift](), [swift/Sources/MoonshineVoice/Errors.swift]()

---

## Public Types Summary

**Title: Public API surface of MoonshineVoice**

```mermaid
classDiagram
    class Transcriber {
        +init(modelPath: String, modelArch: ModelArch, options: [TranscriberOption]?)
        +transcribeWithoutStreaming(audioData: [Float], sampleRate: Int32) Transcript
        +createStream(updateInterval: TimeInterval, flags: UInt32) Stream
        +start()
        +stop()
        +addAudio([Float], sampleRate: Int32)
        +updateTranscription() Transcript
        +addListener(TranscriptEventListener)
        +addListener(closure)
        +close()
    }

    class Stream {
        +start()
        +stop()
        +addAudio([Float], sampleRate: Int32)
        +updateTranscription(flags: UInt32) Transcript
        +addListener(TranscriptEventListener)
        +addListener(closure)
        +removeListener(TranscriptEventListener)
        +removeAllListeners()
        +isActive() Bool
        +close()
    }

    class MicTranscriber {
        +start()
        +stop()
        +addListener(TranscriptEventListener)
    }

    class TranscriptEventListener {
        <<protocol>>
        +onLineStarted(LineStarted)
        +onLineUpdated(LineUpdated)
        +onLineTextChanged(LineTextChanged)
        +onLineCompleted(LineCompleted)
        +onError(TranscriptError)
    }

    class Transcript {
        +lines: [TranscriptLine]
    }

    class TranscriptLine {
        +text: String
        +startTime: Float
        +duration: Float
        +lineId: UInt64
        +isComplete: Bool
        +isUpdated: Bool
        +isNew: Bool
        +hasTextChanged: Bool
        +hasSpeakerId: Bool
        +speakerId: UInt64
        +speakerIndex: UInt32
        +audioData: [Float]?
    }

    class MoonshineError {
        <<enum>>
        unknown
        invalidHandle
        invalidArgument
        custom(message, code)
    }

    class ModelArch {
        <<enum>>
        tiny
        base
    }

    class TranscriberOption {
        +name: String
        +value: String
    }

    Transcriber --> Stream : "creates / delegates to"
    MicTranscriber --> Transcriber : "wraps"
    Stream --> Transcript : "returns"
    Transcript --> TranscriptLine : "contains"
    Stream --> TranscriptEventListener : "notifies"
    Transcriber ..> TranscriberOption : "init param"
    Transcriber ..> ModelArch : "init param"
```

Sources: [swift/Sources/MoonshineVoice/Transcriber.swift](), [swift/Sources/MoonshineVoice/Stream.swift](), [swift/Sources/MoonshineVoice/Transcript.swift](), [swift/Sources/MoonshineVoice/Events.swift](), [swift/Sources/MoonshineVoice/Errors.swift](), [swift/Sources/MoonshineVoice/MoonshineAPI.swift]()

---

## Core Classes

### `Transcriber`

Defined in [swift/Sources/MoonshineVoice/Transcriber.swift](). The primary entry point for transcription. On initialization it calls `MoonshineAPI.shared.loadTranscriberFromFiles(...)`, which invokes the C API function `moonshine_load_transcriber_from_files`.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `modelPath` | `String` | — | Path to directory containing model ONNX files |
| `modelArch` | `ModelArch` | `.base` | Model architecture (`.tiny` or `.base`) |
| `options` | `[TranscriberOption]?` | `nil` | Advanced key-value options (e.g. `save_input_wav_path`) |

`Transcriber` maintains a *default stream* internally. Calling `start()`, `stop()`, `addAudio()`, `updateTranscription()`, and `addListener()` directly on a `Transcriber` instance delegates to this default stream. For managing multiple concurrent audio sources, call `createStream()` to obtain independent `Stream` objects [swift/Sources/MoonshineVoice/Transcriber.swift:109-155]().

`transcribeWithoutStreaming(audioData:sampleRate:flags:)` bypasses the streaming pipeline and processes audio as a single batch, returning a `Transcript` directly [swift/Sources/MoonshineVoice/Transcriber.swift:71-82]().

Always call `close()` when finished, or wrap usage with `defer { transcriber.close() }`. The `deinit` also calls `close()` as a safety net.

---

### `Stream`

Defined in [swift/Sources/MoonshineVoice/Stream.swift](). Manages one real-time audio source feeding the transcriber.

**Key behaviors:**

- `addAudio(_:sampleRate:)` accumulates PCM samples (normalized `Float`, −1.0 to 1.0) and triggers `updateTranscription()` automatically when `streamTime - lastUpdateTime >= updateInterval` [swift/Sources/MoonshineVoice/Stream.swift:60-78]().
- `stop()` sets `isActive_` to `false`, calls `moonshine_stop_stream`, then forces a final `updateTranscription(flags: TranscribeStreamFlags.flagForceUpdate)` to emit any remaining audio results [swift/Sources/MoonshineVoice/Stream.swift:40-50]().
- `updateTranscription(flags:)` calls `MoonshineAPI.transcribeStream(...)`, which invokes `moonshine_transcribe_stream`, then calls `notifyFromTranscript(_:)` to dispatch events to all registered listeners [swift/Sources/MoonshineVoice/Stream.swift:84-93]().

**Listener registration** supports two forms:
- Closure: `addListener { event in ... }` — closures may throw; errors are caught and re-emitted as `TranscriptError` events.
- Protocol object: `addListener(myListenerObject)` — the object must conform to `TranscriptEventListener`.

> **Note:** Closure-based listeners cannot be reliably removed by identity due to Swift limitations. Use `TranscriptEventListener` objects if listener removal is required [swift/Sources/MoonshineVoice/Stream.swift:110-122]().

**`TranscribeStreamFlags`**

| Constant | Value | Effect |
|---|---|---|
| `flagForceUpdate` | `1 << 0` | Forces a transcription update even if no new audio was added |

Defined in [swift/Sources/MoonshineVoice/MoonshineAPI.swift:4-6]().

---

### `MoonshineAPI`

Defined in [swift/Sources/MoonshineVoice/MoonshineAPI.swift](). Internal singleton (`MoonshineAPI.shared`) that wraps every call to the C API imported from `import Moonshine`. Not part of the public API surface.

Responsibilities:
- Converts Swift types to C-compatible types (strings to C strings, `[Float]` to `UnsafePointer<Float>`)
- Calls C functions: `moonshine_load_transcriber_from_files`, `moonshine_free_transcriber`, `moonshine_transcribe_without_streaming`, `moonshine_create_stream`, `moonshine_start_stream`, `moonshine_stop_stream`, `moonshine_transcribe_add_audio_to_stream`, `moonshine_transcribe_stream`, `moonshine_free_stream`
- Parses `transcript_t` C structs into Swift `Transcript` / `TranscriptLine` values via `parseTranscript(_:)` [swift/Sources/MoonshineVoice/MoonshineAPI.swift:205-260]()

---

### `TranscriptLine` and `Transcript`

Defined in [swift/Sources/MoonshineVoice/Transcript.swift]().

`TranscriptLine` is a value type (`struct`) carrying all metadata for a single recognized speech segment:

| Property | Type | Description |
|---|---|---|
| `text` | `String` | Recognized UTF-8 text |
| `startTime` | `Float` | Offset from audio start in seconds |
| `duration` | `Float` | Segment duration in seconds |
| `lineId` | `UInt64` | Stable line identifier across updates |
| `isComplete` | `Bool` | True when VAD has closed the segment |
| `isUpdated` | `Bool` | True if changed since last poll |
| `isNew` | `Bool` | True if first appearance since last poll |
| `hasTextChanged` | `Bool` | True if text content changed since last poll |
| `hasSpeakerId` | `Bool` | True if speaker diarization has assigned an ID |
| `speakerId` | `UInt64` | Opaque speaker cluster identifier |
| `speakerIndex` | `UInt32` | Ordinal position of speaker in transcript |
| `audioData` | `[Float]?` | Raw PCM samples for this segment, if available |

`Transcript` is a thin wrapper: `struct Transcript { let lines: [TranscriptLine] }`.

---

## Event System

Defined in [swift/Sources/MoonshineVoice/Events.swift]().

All events conform to `TranscriptEvent`:

```swift
public protocol TranscriptEvent {
    var line: TranscriptLine { get }
    var streamHandle: Int32 { get }
}
```

**Title: Event dispatch flow from Stream to listeners**

```mermaid
sequenceDiagram
    participant Caller
    participant Stream
    participant MoonshineAPI
    participant Listeners

    Caller->>Stream: "addAudio([Float], sampleRate:)"
    Stream->>MoonshineAPI: "addAudioToStream(...)"
    Stream->>Stream: "check updateInterval"
    Stream->>MoonshineAPI: "transcribeStream(...)"
    MoonshineAPI-->>Stream: "Transcript"
    Stream->>Stream: "notifyFromTranscript(_:)"
    Stream->>Listeners: "LineStarted (if isNew)"
    Stream->>Listeners: "LineUpdated (if isUpdated && !isNew && !isComplete)"
    Stream->>Listeners: "LineTextChanged (if hasTextChanged)"
    Stream->>Listeners: "LineCompleted (if isComplete && isUpdated)"
```

Sources: [swift/Sources/MoonshineVoice/Stream.swift:157-172]()

| Event Type | Struct | Emitted When |
|---|---|---|
| `LineStarted` | `struct LineStarted` | `line.isNew == true` |
| `LineUpdated` | `struct LineUpdated` | `line.isUpdated && !line.isNew && !line.isComplete` |
| `LineTextChanged` | `struct LineTextChanged` | `line.hasTextChanged == true` |
| `LineCompleted` | `struct LineCompleted` | `line.isComplete && line.isUpdated` |
| `TranscriptError` | `struct TranscriptError` | Error in C API call or listener closure |

`TranscriptEventListener` is a protocol with one method per event type:

```
onLineStarted(_ event: LineStarted)
onLineUpdated(_ event: LineUpdated)
onLineTextChanged(_ event: LineTextChanged)
onLineCompleted(_ event: LineCompleted)
onError(_ event: TranscriptError)
```

---

## Error Handling

Defined in [swift/Sources/MoonshineVoice/Errors.swift]().

All throwing methods in `Transcriber` and `Stream` throw `MoonshineError`:

| Case | C Error Code | Meaning |
|---|---|---|
| `.unknown` | −1 | Unspecified internal error |
| `.invalidHandle` | −2 | Invalid transcriber or stream handle |
| `.invalidArgument` | −3 | Bad parameter passed to C API |
| `.custom(message:code:)` | other | Error string from `moonshine_error_to_string` |

The internal helper `checkError(_ errorCode: Int32)` converts C return codes to thrown Swift errors [swift/Sources/MoonshineVoice/Errors.swift:40-53]().

---

## `TranscriberOption`

Defined in [swift/Sources/MoonshineVoice/MoonshineAPI.swift:263-272](). A plain key-value struct forwarded to `moonshine_load_transcriber_from_files` as a `transcriber_option_t` array. Used for options like `save_input_wav_path` (debugging WAV input capture).

```
TranscriberOption(name: "save_input_wav_path", value: "output")
```

For the full list of recognized option names, see [C API Reference](#7.2).

---

## Related Pages

- [Transcriber and Stream](#5.1) — detailed API reference for `Transcriber` and `Stream`
- [MicTranscriber](#5.2) — `AVAudioEngine`-based microphone capture
- [Swift Package Integration](#5.3) — SPM setup, version pinning, `ModelArch` enum
- [Swift Examples](#11.2) — `BasicTranscription`, `MicTranscription`, iOS app, `OpenNoteTaker`
- [C API Reference](#7.2) — underlying C functions and `transcriber_option_t` fields

---

# Page: Transcriber and Stream

# Transcriber and Stream

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/moonshine-utils/test-utils.h](core/moonshine-utils/test-utils.h)
- [examples/macos/BasicTranscription/BasicTranscription.xcodeproj/project.xcworkspace/contents.xcworkspacedata](examples/macos/BasicTranscription/BasicTranscription.xcodeproj/project.xcworkspace/contents.xcworkspacedata)
- [examples/macos/BasicTranscription/BasicTranscription.xcodeproj/xcshareddata/xcschemes/BasicTranscription.xcscheme](examples/macos/BasicTranscription/BasicTranscription.xcodeproj/xcshareddata/xcschemes/BasicTranscription.xcscheme)
- [examples/macos/BasicTranscription/BasicTranscription.xcodeproj/xcuserdata/petewarden.xcuserdatad/xcschemes/xcschememanagement.plist](examples/macos/BasicTranscription/BasicTranscription.xcodeproj/xcuserdata/petewarden.xcuserdatad/xcschemes/xcschememanagement.plist)
- [examples/macos/BasicTranscription/project.yml](examples/macos/BasicTranscription/project.yml)
- [scripts/build-swift.sh](scripts/build-swift.sh)
- [swift/Package.swift](swift/Package.swift)
- [swift/Package.swift.remote](swift/Package.swift.remote)
- [swift/README.md](swift/README.md)
- [swift/Sources/MoonshineVoice/Errors.swift](swift/Sources/MoonshineVoice/Errors.swift)
- [swift/Sources/MoonshineVoice/Events.swift](swift/Sources/MoonshineVoice/Events.swift)
- [swift/Sources/MoonshineVoice/MoonshineAPI.swift](swift/Sources/MoonshineVoice/MoonshineAPI.swift)
- [swift/Sources/MoonshineVoice/Stream.swift](swift/Sources/MoonshineVoice/Stream.swift)
- [swift/Sources/MoonshineVoice/Transcriber.swift](swift/Sources/MoonshineVoice/Transcriber.swift)
- [swift/Sources/MoonshineVoice/Transcript.swift](swift/Sources/MoonshineVoice/Transcript.swift)
- [swift/Sources/MoonshineVoice/TranscriptEventListener.swift](swift/Sources/MoonshineVoice/TranscriptEventListener.swift)
- [swift/Tests/MoonshineVoiceTests/TranscriberTests.swift](swift/Tests/MoonshineVoiceTests/TranscriberTests.swift)

</details>



This page documents the Swift `Transcriber` and `Stream` classes in the `MoonshineVoice` package, along with the `TranscriptEventListener` protocol, all `TranscriptEvent` types, and the `TranscriptLine`/`Transcript` data structures. These are the core building blocks for adding speech-to-text to iOS and macOS applications.

For microphone capture built on top of `Transcriber`, see [MicTranscriber](#5.2). For Swift Package integration and setup, see [Swift Package Integration](#5.3). For the equivalent Python API, see [Python Transcriber](#4.1).

---

## Overview

`Transcriber` is the top-level object that loads a Moonshine ONNX model and exposes two transcription modes:

1. **Non-streaming** — submits a complete audio buffer and returns a finished `Transcript`.
2. **Streaming** — manages one or more `Stream` objects that accept incremental audio chunks and emit `TranscriptEvent` notifications as transcription evolves.

`Stream` holds all per-stream state: audio timing, the auto-update interval, and the list of registered listeners.

**Class/type to file mapping:**

| Type | File |
|---|---|
| `Transcriber` | `swift/Sources/MoonshineVoice/Transcriber.swift` |
| `Stream` | `swift/Sources/MoonshineVoice/Stream.swift` |
| `TranscriptEventListener` | `swift/Sources/MoonshineVoice/TranscriptEventListener.swift` |
| `TranscriptEvent`, `LineStarted`, `LineUpdated`, `LineTextChanged`, `LineCompleted`, `TranscriptError` | `swift/Sources/MoonshineVoice/Events.swift` |
| `TranscriptLine`, `Transcript` | `swift/Sources/MoonshineVoice/Transcript.swift` |
| `MoonshineAPI` (internal) | `swift/Sources/MoonshineVoice/MoonshineAPI.swift` |
| `MoonshineError` | `swift/Sources/MoonshineVoice/Errors.swift` |
| `TranscriberOption`, `TranscribeStreamFlags` | `swift/Sources/MoonshineVoice/MoonshineAPI.swift` |

Sources: [swift/Sources/MoonshineVoice/Transcriber.swift:1-156](), [swift/Sources/MoonshineVoice/Stream.swift:1-263]()

---

## Architecture

**Transcriber and Stream relationship:**

```mermaid
flowchart TD
    subgraph "Public API"
        T["Transcriber"]
        S["Stream"]
        TEL["TranscriptEventListener (protocol)"]
        TE["TranscriptEvent (protocol)"]
    end

    subgraph "Internal"
        API["MoonshineAPI (shared singleton)"]
        CAPI["moonshine C API (via XCFramework)"]
    end

    subgraph "Data"
        TR["Transcript"]
        TL["TranscriptLine"]
    end

    T -->|"createStream()"| S
    T -->|"getDefaultStream()"| S
    T -->|"delegates start/stop/addAudio"| S
    S -->|"holds [ListenerWrapper]"| TEL
    S -->|"emits"| TE
    T -->|"uses"| API
    S -->|"uses"| API
    API -->|"wraps"| CAPI
    API -->|"returns"| TR
    TR -->|"contains"| TL
```

Sources: [swift/Sources/MoonshineVoice/Transcriber.swift:1-156](), [swift/Sources/MoonshineVoice/Stream.swift:1-263](), [swift/Sources/MoonshineVoice/MoonshineAPI.swift:1-273]()

---

## Transcriber

### Initialization

```swift
public init(
    modelPath: String,
    modelArch: ModelArch = .base,
    options: [TranscriberOption]? = nil
) throws
```

[swift/Sources/MoonshineVoice/Transcriber.swift:38-53]()

| Parameter | Type | Description |
|---|---|---|
| `modelPath` | `String` | Path to directory containing model ONNX files |
| `modelArch` | `ModelArch` | Architecture variant; defaults to `.base` |
| `options` | `[TranscriberOption]?` | Optional key-value configuration (see below) |

Internally calls `MoonshineAPI.shared.loadTranscriberFromFiles(...)`, which calls `moonshine_load_transcriber_from_files` from the C API. A negative return value from the C layer is converted to a `MoonshineError.custom` throw.

`Transcriber.moonshineHeaderVersion` is the constant `20000`, passed to the C API to verify ABI compatibility.

#### TranscriberOption

`TranscriberOption` is a simple key-value struct defined in `MoonshineAPI.swift`:

```
TranscriberOption(name: "save_input_wav_path", value: "output")
```

Options are forwarded as `transcriber_option_t` structs to the C API. See the test in [swift/Tests/MoonshineVoiceTests/TranscriberTests.swift:277-299]() for a usage example.

### Non-Streaming Transcription

```swift
public func transcribeWithoutStreaming(
    audioData: [Float],
    sampleRate: Int32 = 16000,
    flags: UInt32 = 0
) throws -> Transcript
```

[swift/Sources/MoonshineVoice/Transcriber.swift:71-82]()

Accepts a complete PCM buffer (normalized to `-1.0…1.0`), delegates to `MoonshineAPI.transcribeWithoutStreaming`, and returns a `Transcript`. No `Stream` is created. Suitable for processing pre-recorded audio or WAV files in batch.

### Streaming via the Default Stream

`Transcriber` exposes a simplified streaming interface that transparently creates and reuses a single internal `Stream` called the *default stream*:

| Method | Delegates to |
|---|---|
| `start()` | `defaultStream.start()` |
| `stop()` | `defaultStream.stop()` |
| `addAudio(_:sampleRate:)` | `defaultStream.addAudio(_:sampleRate:)` |
| `updateTranscription()` | `defaultStream.updateTranscription()` |
| `addListener(_:)` (closure) | `defaultStream.addListener(_:)` |
| `addListener(_:)` (object) | `defaultStream.addListener(_:)` |
| `removeListener(_:)` | `defaultStream.removeListener(_:)` |
| `removeAllListeners()` | `defaultStream.removeAllListeners()` |

[swift/Sources/MoonshineVoice/Transcriber.swift:121-155]()

The default stream is created lazily by `getDefaultStream()` on the first call. If your use case involves multiple concurrent audio sources, create streams explicitly with `createStream()` instead.

### Creating Explicit Streams

```swift
public func createStream(
    updateInterval: TimeInterval = 0.5,
    flags: UInt32 = 0
) throws -> Stream
```

[swift/Sources/MoonshineVoice/Transcriber.swift:96-107]()

Returns a new `Stream` with its own handle and listener list. Each stream is independent, allowing concurrent audio sources against one loaded model.

### Resource Management

Call `close()` when done. `deinit` also calls `close()`, which calls `moonshine_free_transcriber`. Calling `close()` more than once is safe.

Sources: [swift/Sources/MoonshineVoice/Transcriber.swift:1-156]()

---

## Stream

`Stream` is created only through `Transcriber.createStream()` or `Transcriber.getDefaultStream()`. Its initializer is `internal`.

### Lifecycle

**Stream state machine:**

```mermaid
stateDiagram-v2
    [*] --> "Created": "createStream()"
    "Created" --> "Active": "start()"
    "Active" --> "Stopped": "stop()"
    "Stopped" --> "Active": "start()"
    "Active" --> "Closed": "close() / deinit"
    "Stopped" --> "Closed": "close() / deinit"
    "Closed" --> [*]
```

Sources: [swift/Sources/MoonshineVoice/Stream.swift:33-50]()

### start() and stop()

- `start()` — calls `moonshine_start_stream` and sets `isActive_ = true`.
- `stop()` — sets `isActive_ = false`, calls `moonshine_stop_stream`, then calls `updateTranscription(flags: TranscribeStreamFlags.flagForceUpdate)` to flush any remaining buffered audio and emit final events.

[swift/Sources/MoonshineVoice/Stream.swift:33-50]()

### addAudio

```swift
public func addAudio(_ audioData: [Float], sampleRate: Int32 = 16000) throws
```

[swift/Sources/MoonshineVoice/Stream.swift:60-79]()

- Silently returns if `isActive_` is `false`.
- Passes the PCM buffer to `MoonshineAPI.addAudioToStream`, which calls `moonshine_transcribe_add_audio_to_stream`.
- Advances an internal `streamTime` counter.
- **Auto-update**: if `streamTime - lastUpdateTime >= updateInterval`, calls `updateTranscription(flags: 0)` automatically. `updateInterval` defaults to `0.5` seconds.

### updateTranscription

```swift
@discardableResult
public func updateTranscription(flags: UInt32 = 0) throws -> Transcript
```

[swift/Sources/MoonshineVoice/Stream.swift:85-93]()

Calls `MoonshineAPI.transcribeStream` (`moonshine_transcribe_stream`), receives a `Transcript`, and calls `notifyFromTranscript(_:)` to dispatch events to all registered listeners. Returns the `Transcript` for callers that want direct access.

Pass `TranscribeStreamFlags.flagForceUpdate` (`1 << 0`) to force inference even if less audio has accumulated than the model's normal threshold.

### Listener Management

Listeners may be either closures or `TranscriptEventListener` objects. Both are stored in a private `[ListenerWrapper]` enum array.

| Method | Notes |
|---|---|
| `addListener(_ listener: @escaping (TranscriptEvent) throws -> Void)` | Closures may throw; errors are caught and re-emitted as `TranscriptError` to other listeners |
| `addListener(_ listener: TranscriptEventListener)` | Protocol methods are non-throwing; dispatched via type checks |
| `removeListener(_ listener: TranscriptEventListener)` | Reliable; uses reference identity (`===`) |
| `removeListener(_ listener: @escaping ...)` | **Best-effort only** — Swift cannot compare closure identities. Removes the first closure found. |
| `removeAllListeners()` | Clears all listeners |

[swift/Sources/MoonshineVoice/Stream.swift:96-139]()

### close()

Calls `moonshine_free_stream` and `removeAllListeners()`. Safe to call from `deinit`.

[swift/Sources/MoonshineVoice/Stream.swift:142-149]()

---

## TranscriptEventListener Protocol

Defined in [swift/Sources/MoonshineVoice/TranscriptEventListener.swift:1-32]().

```swift
public protocol TranscriptEventListener: AnyObject {
    func onLineStarted(_ event: LineStarted)
    func onLineUpdated(_ event: LineUpdated)
    func onLineTextChanged(_ event: LineTextChanged)
    func onLineCompleted(_ event: LineCompleted)
    func onError(_ event: TranscriptError)
}
```

All five methods have default no-op implementations via a protocol extension, so conforming types only need to override the events they care about.

The `AnyObject` constraint means only classes (not structs) can conform. This is required so that `removeListener` can use `===` for reference equality.

---

## Event Types

All events are defined in [swift/Sources/MoonshineVoice/Events.swift:1-79]() and conform to the `TranscriptEvent` protocol, which requires:

```
var line: TranscriptLine { get }
var streamHandle: Int32 { get }
```

**Event dispatch logic (inside `notifyFromTranscript`):**

```mermaid
flowchart TD
    NT["notifyFromTranscript(_ transcript: Transcript)"]
    FL["for line in transcript.lines"]
    IS["line.isNew == true"]
    IU["line.isUpdated && !isNew && !isComplete"]
    HTC["line.hasTextChanged"]
    IC["line.isComplete && line.isUpdated"]

    NT --> FL
    FL --> IS
    IS -->|"yes"| LS["emit LineStarted"]
    FL --> IU
    IU -->|"yes"| LU["emit LineUpdated"]
    FL --> HTC
    HTC -->|"yes"| LTC["emit LineTextChanged"]
    FL --> IC
    IC -->|"yes"| LC["emit LineCompleted"]
```

Sources: [swift/Sources/MoonshineVoice/Stream.swift:157-172]()

### Event Reference Table

| Event Struct | Trigger Condition | `line` field |
|---|---|---|
| `LineStarted` | `line.isNew == true` | The new line |
| `LineUpdated` | `line.isUpdated && !isNew && !isComplete` | The updated line |
| `LineTextChanged` | `line.hasTextChanged == true` | The line with changed text |
| `LineCompleted` | `line.isComplete && line.isUpdated` | The finalized line |
| `TranscriptError` | Listener closure throws, or `stop()` update fails | `nil` or relevant line |

`LineTextChanged` fires independently of `LineStarted`/`LineUpdated`; it can co-occur with any of them in a single update cycle.

---

## TranscriptLine and Transcript

### TranscriptLine

Defined in [swift/Sources/MoonshineVoice/Transcript.swift:4-72]().

| Property | Type | Description |
|---|---|---|
| `text` | `String` | UTF-8 transcription text |
| `startTime` | `Float` | Seconds from start of audio |
| `duration` | `Float` | Segment duration in seconds |
| `lineId` | `UInt64` | Stable identifier across updates |
| `isComplete` | `Bool` | Line will not be updated further |
| `isUpdated` | `Bool` | Changed since last `updateTranscription` call |
| `isNew` | `Bool` | First time this line has appeared |
| `hasTextChanged` | `Bool` | Text content changed since last update |
| `hasSpeakerId` | `Bool` | Speaker identification is available |
| `speakerId` | `UInt64` | Opaque speaker identifier |
| `speakerIndex` | `UInt32` | Order in which the speaker first appeared |
| `audioData` | `[Float]?` | PCM audio for this segment, if available |

### Transcript

```swift
public struct Transcript {
    public let lines: [TranscriptLine]
}
```

[swift/Sources/MoonshineVoice/Transcript.swift:75-82]()

A plain value type wrapping an ordered array of `TranscriptLine` values. Returned by `transcribeWithoutStreaming` and `updateTranscription`.

---

## Internal Layer: MoonshineAPI

`MoonshineAPI` is an `internal final class` singleton (`MoonshineAPI.shared`) that wraps every C API call from the `Moonshine` XCFramework. Neither `Transcriber` nor `Stream` call C functions directly.

**C API call mapping:**

```mermaid
flowchart LR
    subgraph "Swift (Public)"
        T["Transcriber"]
        S["Stream"]
    end
    subgraph "MoonshineAPI (internal)"
        LTF["loadTranscriberFromFiles()"]
        FT["freeTranscriber()"]
        TWS["transcribeWithoutStreaming()"]
        CS["createStream()"]
        FS["freeStream()"]
        SS["startStream()"]
        STS["stopStream()"]
        AAS["addAudioToStream()"]
        TS["transcribeStream()"]
    end
    subgraph "C API (XCFramework)"
        C1["moonshine_load_transcriber_from_files"]
        C2["moonshine_free_transcriber"]
        C3["moonshine_transcribe_without_streaming"]
        C4["moonshine_create_stream"]
        C5["moonshine_free_stream"]
        C6["moonshine_start_stream"]
        C7["moonshine_stop_stream"]
        C8["moonshine_transcribe_add_audio_to_stream"]
        C9["moonshine_transcribe_stream"]
    end

    T --> LTF --> C1
    T --> FT --> C2
    T --> TWS --> C3
    T --> CS --> C4
    S --> FS --> C5
    S --> SS --> C6
    S --> STS --> C7
    S --> AAS --> C8
    S --> TS --> C9
```

Sources: [swift/Sources/MoonshineVoice/MoonshineAPI.swift:1-261]()

All C API calls that return a negative integer are converted to thrown `MoonshineError` values via `checkError(_:)` defined in [swift/Sources/MoonshineVoice/Errors.swift:40-53]().

The `parseTranscript` method in `MoonshineAPI` converts the C `transcript_t` / `transcript_line_t` structs into Swift `Transcript` / `TranscriptLine` values, including safety bounds on `audio_data_count`.

[swift/Sources/MoonshineVoice/MoonshineAPI.swift:205-260]()

---

## Error Handling

`MoonshineError` is a Swift `enum` with four cases:

| Case | C error code |
|---|---|
| `.unknown` | `-1` |
| `.invalidHandle` | `-2` |
| `.invalidArgument` | `-3` |
| `.custom(message:code:)` | any other negative value |

[swift/Sources/MoonshineVoice/Errors.swift:4-37]()

All public methods on `Transcriber` and `Stream` that call into the C layer are marked `throws`. Errors from listener closures during event dispatch are caught internally; they do not propagate up through `addAudio` or `updateTranscription`. Instead, a `TranscriptError` event is emitted to all other registered listeners.

[swift/Sources/MoonshineVoice/Stream.swift:176-217]()

---

## Usage Patterns

### Batch transcription (non-streaming)

```swift
let transcriber = try Transcriber(modelPath: "/path/to/model", modelArch: .tiny)
defer { transcriber.close() }

let transcript = try transcriber.transcribeWithoutStreaming(
    audioData: pcmSamples,
    sampleRate: 16000
)
for line in transcript.lines {
    print(line.text)
}
```

### Streaming with closure listener (default stream)

```swift
let transcriber = try Transcriber(modelPath: modelPath, modelArch: .base)
try transcriber.addListener { event in
    if let completed = event as? LineCompleted {
        print(completed.line.text)
    }
}
try transcriber.start()
// ... feed audio chunks via transcriber.addAudio(_:sampleRate:) ...
try transcriber.stop()
transcriber.close()
```

### Streaming with explicit Stream and protocol listener

```swift
class MyListener: TranscriptEventListener {
    func onLineCompleted(_ event: LineCompleted) {
        print(event.line.text)
    }
}

let transcriber = try Transcriber(modelPath: modelPath, modelArch: .base)
let stream = try transcriber.createStream(updateInterval: 0.3)
let listener = MyListener()
stream.addListener(listener)
try stream.start()
// ... stream.addAudio(...) ...
try stream.stop()
stream.close()
transcriber.close()
```

Sources: [swift/Tests/MoonshineVoiceTests/TranscriberTests.swift:127-199](), [swift/Sources/MoonshineVoice/Transcriber.swift:60-82]()

---

# Page: MicTranscriber

# MicTranscriber

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/macos/MicTranscription/Sources/MicTranscription/main.swift](examples/macos/MicTranscription/Sources/MicTranscription/main.swift)
- [swift/Sources/MoonshineVoice/MicTranscriber.swift](swift/Sources/MoonshineVoice/MicTranscriber.swift)

</details>



This page documents the Swift `MicTranscriber` class, which combines `AVAudioEngine`-based microphone capture with the Moonshine transcription pipeline into a single, easy-to-use interface. It covers initialization parameters, the audio capture and format conversion pipeline, platform-specific microphone permission handling, the session lifecycle, and listener management.

For details on the underlying `Transcriber` and `Stream` types that `MicTranscriber` wraps, see [Swift Transcriber and Stream](#5.1). For Swift package setup, see [Swift Package Integration](#5.3). For the equivalent Python class, see [Python MicTranscriber](#4.2).

---

## Overview

`MicTranscriber` is defined in [swift/Sources/MoonshineVoice/MicTranscriber.swift]() as a `public class` that owns:

| Property | Type | Role |
|---|---|---|
| `transcriber` | `Transcriber` | Runs the ASR model |
| `micStream` | `Stream` | Receives audio and emits transcript events |
| `audioEngine` | `AVAudioEngine?` | Captures raw microphone audio |
| `isListening` | `Bool` | Guards against double-start/stop |
| `sampleRate` | `Double` | Target sample rate for ASR (default `16000`) |
| `channels` | `Int` | Target channel count (default `1`) |
| `bufferSize` | `AVAudioFrameCount` | Tap buffer size in frames (default `1024`) |

Internally, the constructor immediately calls `transcriber.createStream(updateInterval:)` to obtain `micStream`. All listener management and audio delivery operate through this stream for the lifetime of the object.

Sources: [swift/Sources/MoonshineVoice/MicTranscriber.swift:1-39]()

---

## Initialization

```
MicTranscriber(
    modelPath:      String,
    modelArch:      ModelArch  = .tiny,
    updateInterval: TimeInterval = 0.5,
    sampleRate:     Double      = 16000,
    channels:       Int         = 1,
    bufferSize:     AVAudioFrameCount = 1024,
    options:        [TranscriberOption]? = nil
) throws
```

| Parameter | Default | Description |
|---|---|---|
| `modelPath` | — | Path to the directory containing ONNX model files |
| `modelArch` | `.tiny` | `ModelArch` enum selecting the model size/variant |
| `updateInterval` | `0.5` | Seconds between periodic `update_transcription` calls on the stream |
| `sampleRate` | `16000` | Target sample rate in Hz fed to the ASR model |
| `channels` | `1` | Target channel count (mono recommended) |
| `bufferSize` | `1024` | Frames per tap callback from `AVAudioEngine` |
| `options` | `nil` | Optional `[TranscriberOption]` for enabling VAD, speaker ID, etc. |

Throws `MoonshineError` if the underlying `Transcriber` cannot be loaded (e.g., model files missing or incompatible).

Sources: [swift/Sources/MoonshineVoice/MicTranscriber.swift:14-39]()

---

## Ownership and Object Graph

**MicTranscriber object graph**

```mermaid
graph TD
    MicTranscriber["MicTranscriber"]
    Transcriber["Transcriber\n(transcriber)"]
    Stream["Stream\n(micStream)"]
    AVAudioEngine["AVAudioEngine\n(audioEngine)"]
    InputNode["AVAudioEngine.inputNode"]
    Tap["installTap(onBus:bufferSize:format:)"]
    Converter["AVAudioConverter\n(optional)"]

    MicTranscriber -->|"owns"| Transcriber
    MicTranscriber -->|"owns"| Stream
    MicTranscriber -->|"owns (nil when stopped)"| AVAudioEngine
    Transcriber -->|"createStream(updateInterval:)"| Stream
    AVAudioEngine -->|"inputNode"| InputNode
    InputNode -->|"installTap"| Tap
    Tap -->|"if format differs"| Converter
    Tap -->|"micStream.addAudio(_:sampleRate:)"| Stream
```

Sources: [swift/Sources/MoonshineVoice/MicTranscriber.swift:1-43]()

---

## Lifecycle

### `start()`

[swift/Sources/MoonshineVoice/MicTranscriber.swift:47-209]()

`start()` performs the following steps in order:

1. **Guard** — exits early if `isListening` is already `true`.
2. **Permission request** — platform-specific (see [Platform Permission Handling](#platform-permission-handling) below).
3. **Stream start** — calls `micStream.start()`.
4. **Engine setup**:
   - Creates a new `AVAudioEngine`.
   - Reads `inputNode.inputFormat(forBus: 0)` to discover the hardware format.
   - Constructs a `targetFormat` of `pcmFormatFloat32` at `sampleRate`/`channels`.
   - Creates an `AVAudioConverter` if the hardware format differs from the target.
5. **Tap installation** — installs a tap on `inputNode` at `bufferSize`. Inside the tap callback:
   - If conversion is needed: allocates a converted buffer, runs `AVAudioConverter.convert(to:error:withInputFrom:)`, extracts `floatChannelData[0]`.
   - If no conversion needed: extracts `floatChannelData[0]` directly; uses `inputFormat.sampleRate` as the final sample rate.
   - Calls `micStream.addAudio(_:sampleRate:)` with the resulting `[Float]` array.
6. **Engine start** — calls `engine.start()`, stores the engine, and sets `isListening = true`.

### `stop()`

[swift/Sources/MoonshineVoice/MicTranscriber.swift:212-232]()

1. Guards against calling when not listening.
2. Sets `isListening = false` so the tap callback exits immediately.
3. Calls `engine.inputNode.removeTap(onBus: 0)` and `engine.stop()`, then nils `audioEngine`.
4. Calls `micStream.stop()`.
5. On iOS/tvOS/watchOS only: calls `AVAudioSession.sharedInstance().setActive(false)`.

### `close()`

[swift/Sources/MoonshineVoice/MicTranscriber.swift:235-243]()

Calls `stop()` (ignoring errors), then `micStream.close()` and `transcriber.close()` to release all native resources. Also called from `deinit`.

---

## Audio Processing Pipeline

**Audio path from microphone to stream**

```mermaid
flowchart TD
    Mic["Microphone Hardware"]
    InputNode["AVAudioEngine.inputNode\n(hardware format)"]
    Tap["tap callback\n(buffer: AVAudioPCMBuffer)"]
    NeedsConv{"needsConversion?"}
    Converter["AVAudioConverter\nconvert(to:error:withInputFrom:)"]
    ExtractConverted["extract floatChannelData[0]\nfrom convertedBuffer"]
    ExtractDirect["extract floatChannelData[0]\nfrom buffer\n(use inputFormat.sampleRate)"]
    AddAudio["micStream.addAudio(_:sampleRate:)"]
    Stream["Stream → Transcriber"]

    Mic --> InputNode
    InputNode --> Tap
    Tap --> NeedsConv
    NeedsConv -->|"yes"| Converter
    Converter --> ExtractConverted
    ExtractConverted --> AddAudio
    NeedsConv -->|"no"| ExtractDirect
    ExtractDirect --> AddAudio
    AddAudio --> Stream
```

Conversion is triggered when any of the following differ between the hardware format and the target format:

- `sampleRate` (most common — hardware is often 44.1 kHz or 48 kHz vs the 16 kHz target)
- `channelCount`
- `commonFormat` (e.g., hardware provides integer PCM)

Sources: [swift/Sources/MoonshineVoice/MicTranscriber.swift:124-203]()

---

## Platform Permission Handling

`MicTranscriber.start()` uses conditional compilation (`#if`) to request microphone access differently per platform.

**Permission handling by platform**

```mermaid
flowchart TD
    Start["start() called"]
    Platform{"Platform"}
    iOS["iOS / tvOS / watchOS"]
    macOS["macOS"]
    AVAudioSession["AVAudioSession.sharedInstance()\nsetCategory(.record, mode:.default)\nsetActive(true)"]
    RecordPerm["audioSession.recordPermission"]
    Denied1["throw MoonshineError\n(permission denied)"]
    Undetermined1["audioSession.requestRecordPermission\n(async + semaphore.wait())"]
    AVCapture["AVCaptureDevice\n.authorizationStatus(for: .audio)"]
    Denied2["throw MoonshineError\n(permission denied)"]
    NotDetermined["AVCaptureDevice.requestAccess(for: .audio)\n(async + semaphore.wait())"]
    Continue["Continue to AVAudioEngine setup"]

    Start --> Platform
    Platform --> iOS
    Platform --> macOS
    iOS --> AVAudioSession
    AVAudioSession --> RecordPerm
    RecordPerm -->|".denied"| Denied1
    RecordPerm -->|".undetermined"| Undetermined1
    RecordPerm -->|".granted"| Continue
    Undetermined1 -->|"not granted"| Denied1
    Undetermined1 -->|"granted"| Continue
    macOS --> AVCapture
    AVCapture -->|".denied"| Denied2
    AVCapture -->|".notDetermined"| NotDetermined
    AVCapture -->|".authorized"| Continue
    NotDetermined -->|"not granted"| Denied2
    NotDetermined -->|"granted"| Continue
```

Both paths use a `DispatchSemaphore` to block the calling thread until the user responds to the system permission dialog, because `start()` is synchronous.

Sources: [swift/Sources/MoonshineVoice/MicTranscriber.swift:51-102]()

---

## Listener Management

All listener methods delegate directly to `micStream`:

| Method | Description |
|---|---|
| `addListener(_ listener: @escaping (TranscriptEvent) throws -> Void)` | Register a closure listener |
| `addListener(_ listener: TranscriptEventListener)` | Register a protocol-conforming object |
| `removeListener(_ listener: @escaping (TranscriptEvent) throws -> Void)` | Remove a closure listener |
| `removeListener(_ listener: TranscriptEventListener)` | Remove a protocol-conforming object |
| `removeAllListeners()` | Remove all listeners from the stream |

Listeners may be added before or after calling `start()`. The `TranscriptEventListener` protocol and all `TranscriptEvent` subtypes (`LineStarted`, `LineTextChanged`, `LineCompleted`, `LineUpdated`, `Error`) are documented in [Swift Transcriber and Stream](#5.1).

Sources: [swift/Sources/MoonshineVoice/MicTranscriber.swift:246-272]()

---

## Example Usage

The macOS example at [examples/macos/MicTranscription/Sources/MicTranscription/main.swift]() shows the complete minimal usage pattern:

1. Construct `MicTranscriber(modelPath:modelArch:)` — throws on failure.
2. Implement `TranscriptEventListener` and call `micTranscriber.addListener(_:)`.
3. Call `micTranscriber.start()`.
4. Keep the process alive (e.g., with an async sleep loop).
5. Call `micTranscriber.stop()` or `close()` when done.

The `defer { micTranscriber.close() }` pattern ensures native resources are freed even on early exit.

Sources: [examples/macos/MicTranscription/Sources/MicTranscription/main.swift:38-75]()

---

# Page: Swift Package Integration

# Swift Package Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ios/Transcriber/Transcriber.xcodeproj/project.pbxproj](examples/ios/Transcriber/Transcriber.xcodeproj/project.pbxproj)
- [examples/macos/BasicTranscription/BasicTranscription.xcodeproj/project.pbxproj](examples/macos/BasicTranscription/BasicTranscription.xcodeproj/project.pbxproj)
- [examples/macos/BasicTranscription/Package.swift](examples/macos/BasicTranscription/Package.swift)
- [examples/macos/MicTranscription/MicTranscription.xcodeproj/project.pbxproj](examples/macos/MicTranscription/MicTranscription.xcodeproj/project.pbxproj)
- [examples/macos/MicTranscription/Package.swift](examples/macos/MicTranscription/Package.swift)
- [scripts/publish-swift.sh](scripts/publish-swift.sh)
- [swift/Sources/MoonshineVoice/ModelArch.swift](swift/Sources/MoonshineVoice/ModelArch.swift)

</details>



This page covers how to add `moonshine-swift` as a Swift Package Manager (SPM) dependency, the structure of the distributed XCFramework binary, version pinning strategies, the `ModelArch` enum used to select model variants, and the local development path override pattern used when building from source.

For documentation of the Swift classes themselves (e.g., `Transcriber`, `MicTranscriber`, event types), see [Swift API](#5), [Transcriber and Stream](#5.1), and [MicTranscriber](#5.2). For information on how the XCFramework is built and published, see [Swift Package Distribution](#10.3).

---

## Package Identity

The Swift package is hosted in a separate repository and exposes a single product:

| Property | Value |
|---|---|
| Repository URL | `https://github.com/moonshine-ai/moonshine-swift.git` |
| Product name | `Moonshine` |
| Package name (in `Package.swift`) | `moonshine-swift` |
| Module name (import) | `MoonshineVoice` |
| Minimum macOS deployment target | macOS 13 |
| Minimum iOS deployment target | iOS 18.4 |

Sources: [examples/macos/BasicTranscription/Package.swift:1-22](), [examples/ios/Transcriber/Transcriber.xcodeproj/project.pbxproj:580-585]()

---

## Dependency Graph

The diagram below shows how an application project relates to the package and the underlying binary framework.

**Diagram: SPM dependency resolution chain**

```mermaid
graph TD
  AppPackageSwift["Package.swift\n(consumer app)"]
  MoonshineSwiftRepo["moonshine-swift\n(SPM repository)"]
  XCFrameworkZip["Moonshine.xcframework.zip\n(GitHub Release asset)"]
  XCFramework["Moonshine.xcframework\n(binary target)"]
  MoonshineVoiceModule["MoonshineVoice\n(Swift module)"]

  AppPackageSwift -->|"from: version"| MoonshineSwiftRepo
  MoonshineSwiftRepo -->|"binaryTarget checksum URL"| XCFrameworkZip
  XCFrameworkZip --> XCFramework
  XCFramework --> MoonshineVoiceModule
```

Sources: [scripts/publish-swift.sh:1-43](), [examples/macos/BasicTranscription/Package.swift:1-22]()

---

## Adding the Dependency

### Swift Package Manager (`Package.swift`)

Add the remote package URL and the `Moonshine` product to your target's dependencies:

[examples/macos/BasicTranscription/Package.swift:1-22]()

```
dependencies: [
    .package(url: "https://github.com/moonshine-ai/moonshine-swift.git", from: "0.0.49")
],
targets: [
    .executableTarget(
        name: "YourTarget",
        dependencies: [
            .product(name: "Moonshine", package: "moonshine-swift")
        ]
    )
]
```

The same pattern applies to both macOS and iOS targets. See [examples/macos/MicTranscription/Package.swift:1-22]() for the `MicTranscription` example, which uses identical configuration.

### Xcode Project (`.xcodeproj`)

When using an Xcode project instead of a `Package.swift`, SPM is configured via an `XCRemoteSwiftPackageReference` entry in the `.pbxproj` file:

[examples/macos/BasicTranscription/BasicTranscription.xcodeproj/project.pbxproj:302-318]()

The key fields are:

| Field | Value |
|---|---|
| `repositoryURL` | `https://github.com/moonshine-ai/moonshine-swift.git` |
| `requirement.kind` | `upToNextMajorVersion` |
| `requirement.minimumVersion` | `0.0.49` |
| `productName` | `Moonshine` |

In Xcode's UI this corresponds to: **File → Add Package Dependencies**, then entering the repository URL and choosing a version rule.

Sources: [examples/macos/BasicTranscription/BasicTranscription.xcodeproj/project.pbxproj:301-318](), [examples/ios/Transcriber/Transcriber.xcodeproj/project.pbxproj:577-594]()

---

## XCFramework Binary Target Structure

The `moonshine-swift` repository does not ship compiled Swift source — it ships a pre-built `Moonshine.xcframework` as a binary SPM target. The framework is distributed as a ZIP archive attached to each GitHub Release.

The publish script computes the checksum and patches `Package.swift.remote` before pushing:

[scripts/publish-swift.sh:20-33]()

**Diagram: XCFramework publication flow (file-level)**

```mermaid
sequenceDiagram
  participant BuildScript as "build-swift.sh"
  participant PublishScript as "publish-swift.sh"
  participant Repo as "moonshine-swift repo"
  participant GHRelease as "GitHub Release"

  BuildScript->>PublishScript: "Moonshine.xcframework ready"
  PublishScript->>PublishScript: "zip → Moonshine.xcframework.zip"
  PublishScript->>PublishScript: "swift package compute-checksum"
  PublishScript->>Repo: "patch Package.swift (url + checksum)"
  PublishScript->>Repo: "git commit + tag vVERSION"
  PublishScript->>GHRelease: "gh release create + upload ZIP"
```

Sources: [scripts/publish-swift.sh:1-43]()

When SPM resolves the `moonshine-swift` dependency, it downloads the ZIP from the GitHub Release URL embedded in the remote `Package.swift`, verifies the SHA256 checksum, and links the extracted `.xcframework` into your build.

---

## Version Pinning

Both example projects pin to a minimum version of `0.0.49` using the `upToNextMajorVersion` rule:

```
from: "0.0.49"          // Package.swift syntax
minimumVersion = 0.0.49 // .pbxproj syntax (kind = upToNextMajorVersion)
```

The `upToNextMajorVersion` rule accepts any release `>= 0.0.49` and `< 1.0.0`. To pin to an exact version, use `.exact("0.0.49")` in `Package.swift`.

SPM records the resolved version in `Package.resolved`. This file should be committed in application repositories to ensure reproducible builds.

Sources: [examples/macos/BasicTranscription/Package.swift:10](), [examples/macos/BasicTranscription/BasicTranscription.xcodeproj/project.pbxproj:302-309]()

---

## `ModelArch` Enum

The `ModelArch` enum, defined in `swift/Sources/MoonshineVoice/ModelArch.swift`, is the primary way callers specify which Moonshine model to load:

[swift/Sources/MoonshineVoice/ModelArch.swift:1-11]()

| Case | Raw Value | Description |
|---|---|---|
| `tiny` | `0` | Non-streaming tiny model |
| `base` | `1` | Non-streaming base model |
| `tinyStreaming` | `2` | Streaming tiny model |
| `baseStreaming` | `3` | Streaming base model |
| `smallStreaming` | `4` | Streaming small model |
| `mediumStreaming` | `5` | Streaming medium model |

The raw `UInt32` values map directly to the C API's model arch constants, allowing the Swift layer to pass them through the `libmoonshine` C boundary without conversion overhead. For a discussion of streaming vs. non-streaming model tradeoffs, see [Streaming Models](#8.1) and [Non-Streaming Models](#8.2).

**Diagram: ModelArch cases and their C API mapping**

```mermaid
graph LR
  SwiftEnum["ModelArch\n(Swift enum: UInt32)"]

  tiny["tiny = 0"]
  base["base = 1"]
  tinyStreaming["tinyStreaming = 2"]
  baseStreaming["baseStreaming = 3"]
  smallStreaming["smallStreaming = 4"]
  mediumStreaming["mediumStreaming = 5"]

  CAPI["libmoonshine C API\n(model arch constants)"]

  SwiftEnum --> tiny
  SwiftEnum --> base
  SwiftEnum --> tinyStreaming
  SwiftEnum --> baseStreaming
  SwiftEnum --> smallStreaming
  SwiftEnum --> mediumStreaming
  tiny -->|"rawValue"| CAPI
  base -->|"rawValue"| CAPI
  tinyStreaming -->|"rawValue"| CAPI
  baseStreaming -->|"rawValue"| CAPI
  smallStreaming -->|"rawValue"| CAPI
  mediumStreaming -->|"rawValue"| CAPI
```

Sources: [swift/Sources/MoonshineVoice/ModelArch.swift:1-11]()

---

## Local Development Path Override

When working on the Swift package locally (for example, after building a new version of the XCFramework from source), the remote URL can be replaced with a local path reference. Both example `Package.swift` files include this pattern as a comment:

[examples/macos/BasicTranscription/Package.swift:8-18]()

```swift
// Remote (default):
.package(url: "https://github.com/moonshine-ai/moonshine-swift.git", from: "0.0.49")
.product(name: "Moonshine", package: "moonshine-swift")

// Local override (uncomment to use):
.package(path: "../../../swift")
.product(name: "Moonshine", package: "swift")
```

When using the local path override:
- The `package:` label in `.product(name:package:)` must match the `name` field in the local `Package.swift` (which is `"swift"` for the checked-out source tree, not `"moonshine-swift"`).
- Only one of the two dependency declarations should be active at a time.
- The `path` is relative to the consuming `Package.swift` file's location. For `examples/macos/BasicTranscription`, `"../../../swift"` resolves to the `swift/` directory at the repository root.

Sources: [examples/macos/BasicTranscription/Package.swift:8-18](), [examples/macos/MicTranscription/Package.swift:8-18]()

---

## Platform Requirements Summary

| Platform | Minimum Version | Source |
|---|---|---|
| macOS | 13.0 | `platforms: [.macOS(.v13)]` in example `Package.swift` files |
| iOS | 18.4 | `IPHONEOS_DEPLOYMENT_TARGET = 18.4` in iOS `.pbxproj` |

Sources: [examples/macos/BasicTranscription/Package.swift:5](), [examples/ios/Transcriber/Transcriber.xcodeproj/project.pbxproj:337]()

---

# Page: Android API

# Android API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/java/main/java/ai/moonshine/voice/JNI.java](android/java/main/java/ai/moonshine/voice/JNI.java)
- [android/java/main/java/ai/moonshine/voice/MicTranscriber.java](android/java/main/java/ai/moonshine/voice/MicTranscriber.java)
- [android/java/main/java/ai/moonshine/voice/Transcriber.java](android/java/main/java/ai/moonshine/voice/Transcriber.java)
- [android/moonshine-jni/moonshine-jni.cpp](android/moonshine-jni/moonshine-jni.cpp)
- [build.gradle.kts](build.gradle.kts)
- [core/CMakeLists.txt](core/CMakeLists.txt)
- [core/benchmark.cpp](core/benchmark.cpp)
- [core/moonshine-cpp-test.cpp](core/moonshine-cpp-test.cpp)
- [core/moonshine-cpp.h](core/moonshine-cpp.h)
- [examples/android/Transcriber/gradle/libs.versions.toml](examples/android/Transcriber/gradle/libs.versions.toml)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [python/pyproject.toml](python/pyproject.toml)
- [python/setup.py](python/setup.py)

</details>



This page documents the `ai.moonshine:moonshine-voice` Android library: its Gradle dependency, Java class structure, JNI bindings layer, model loading patterns, and event-driven usage. For the underlying C API that the JNI layer wraps, see [C API Reference](#7.2). For the equivalent Swift/iOS API, see [Swift API](#5).

---

## Package Overview

The Android library is published to Maven Central under the coordinates:

```
ai.moonshine:moonshine-voice:0.0.49
```

| Property | Value |
|---|---|
| Group ID | `ai.moonshine` |
| Artifact ID | `moonshine-voice` |
| Java namespace | `ai.moonshine.voice` |
| `minSdk` | 35 |
| `compileSdk` | 35 |
| Supported ABI | `arm64-v8a` |
| NDK version | `25.2.9519653` |
| Java compatibility | 11 |

Sources: [build.gradle.kts:8-52]()

---

## Adding the Dependency

In the consuming app's `libs.versions.toml`:

```toml
[versions]
moonshineVoice = "0.0.49"

[libraries]
moonshine-voice = { group = "ai.moonshine", name = "moonshine-voice", version.ref = "moonshineVoice" }
```

In the app module's `build.gradle` (or `build.gradle.kts`):

```kotlin
dependencies {
    implementation(libs.moonshine.voice)
}
```

Sources: [examples/android/Transcriber/gradle/libs.versions.toml:11-22]()

---

## Architecture

The library is structured in three layers.

**Layer Diagram: Android API Stack**

```mermaid
flowchart TD
    App["Android App (Java/Kotlin)"]
    Transcriber["ai.moonshine.voice.Transcriber"]
    MicTranscriber["ai.moonshine.voice.MicTranscriber"]
    JNIClass["ai.moonshine.voice.JNI (native bridge)"]
    NativeLib["libmoonshine-jni.so"]
    CApi["moonshine-c-api.h (C API)"]
    CoreLib["libmoonshine.so (C++ Core)"]

    App --> Transcriber
    App --> MicTranscriber
    MicTranscriber --> Transcriber
    Transcriber --> JNIClass
    JNIClass --> NativeLib
    NativeLib --> CApi
    CApi --> CoreLib
```

Sources: [android/java/main/java/ai/moonshine/voice/Transcriber.java:1-10](), [android/java/main/java/ai/moonshine/voice/JNI.java:1-64](), [android/moonshine-jni/moonshine-jni.cpp:1-15](), [core/CMakeLists.txt:37-42]()

**Class and File Map**

```mermaid
classDiagram
    class Transcriber {
        +loadFromFiles(modelRootDir, modelArch)
        +loadFromMemory(encoderData, decoderData, tokenizerData, modelArch)
        +loadFromAssets(context, path, modelArch)
        +transcribeWithoutStreaming(audioData, sampleRate) Transcript
        +start()
        +stop()
        +addAudio(audioData, sampleRate)
        +createStream() int
        +freeStream(streamHandle)
        +startStream(streamHandle)
        +stopStream(streamHandle)
        +addAudioToStream(streamHandle, audioData, sampleRate)
        +addListener(Consumer~TranscriptEvent~)
        +removeListener(Consumer~TranscriptEvent~)
        +removeAllListeners()
    }

    class MicTranscriber {
        +onMicPermissionGranted()
        +start()
        +stop()
    }

    class JNI {
        +moonshineLoadTranscriberFromFiles()
        +moonshineLoadTranscriberFromMemory()
        +moonshineFreeTranscriber()
        +moonshineTranscribeWithoutStreaming()
        +moonshineCreateStream()
        +moonshineFreeStream()
        +moonshineStartStream()
        +moonshineStopStream()
        +moonshineAddAudioToStream()
        +moonshineTranscribeStream()
        +ensureLibraryLoaded()
    }

    class Transcript {
        +List~TranscriptLine~ lines
    }

    class TranscriptLine {
        +String text
        +float startTime
        +float duration
        +long id
        +boolean isComplete
        +boolean isUpdated
        +boolean isNew
        +boolean hasTextChanged
        +boolean hasSpeakerId
        +long speakerId
        +int speakerIndex
        +float[] audioData
    }

    class TranscriptEvent {
        <<sealed>>
        +LineStarted
        +LineUpdated
        +LineTextChanged
        +LineCompleted
    }

    class TranscriberOption {
        +String name
        +String value
    }

    MicTranscriber --|> Transcriber
    Transcriber --> JNI : delegates to
    Transcriber --> TranscriptEvent : emits
    TranscriptEvent --> TranscriptLine : contains
    Transcript --> TranscriptLine : contains
```

Sources: [android/java/main/java/ai/moonshine/voice/Transcriber.java:28-216](), [android/java/main/java/ai/moonshine/voice/MicTranscriber.java:14-117](), [android/java/main/java/ai/moonshine/voice/JNI.java:3-64]()

---

## JNI Layer

The native bridge is implemented in `android/moonshine-jni/moonshine-jni.cpp` and loaded as `libmoonshine-jni.so`. `JNI.ensureLibraryLoaded()` calls `System.loadLibrary("moonshine-jni")` on first use.

[android/java/main/java/ai/moonshine/voice/JNI.java:51-63]()

The JNI functions map directly to their C API counterparts:

| Java (`JNI.java`) | JNI export (`moonshine-jni.cpp`) | C API function |
|---|---|---|
| `moonshineLoadTranscriberFromFiles` | `Java_ai_moonshine_voice_JNI_moonshineLoadTranscriberFromFiles` | `moonshine_load_transcriber_from_files` |
| `moonshineLoadTranscriberFromMemory` | `Java_ai_moonshine_voice_JNI_moonshineLoadTranscriberFromMemory` | `moonshine_load_transcriber_from_memory` |
| `moonshineFreeTranscriber` | `Java_ai_moonshine_voice_JNI_moonshineFreeTranscriber` | `moonshine_free_transcriber` |
| `moonshineTranscribeWithoutStreaming` | `Java_ai_moonshine_voice_JNI_moonshineTranscribeWithoutStreaming` | `moonshine_transcribe_without_streaming` |
| `moonshineCreateStream` | `Java_ai_moonshine_voice_JNI_moonshineCreateStream` | `moonshine_create_stream` |
| `moonshineFreeStream` | `Java_ai_moonshine_voice_JNI_moonshineFreeStream` | `moonshine_free_stream` |
| `moonshineStartStream` | `Java_ai_moonshine_voice_JNI_moonshineStartStream` | `moonshine_start_stream` |
| `moonshineStopStream` | `Java_ai_moonshine_voice_JNI_moonshineStopStream` | `moonshine_stop_stream` |
| `moonshineAddAudioToStream` | `Java_ai_moonshine_voice_JNI_moonshineAddAudioToStream` | `moonshine_transcribe_add_audio_to_stream` |
| `moonshineTranscribeStream` | `Java_ai_moonshine_voice_JNI_moonshineTranscribeStream` | `moonshine_transcribe_stream` |

The JNI layer converts `Transcript` and `TranscriptLine` Java objects to and from C `transcript_t` / `transcript_line_t` structs using reflection in `c_transcript_to_jobject` and `c_transcript_from_jobject`.

[android/moonshine-jni/moonshine-jni.cpp:44-167]()

The CMake build conditionally includes the JNI subdirectory only when building for Android:

[core/CMakeLists.txt:37-42]()

Sources: [android/moonshine-jni/moonshine-jni.cpp:1-393](), [android/java/main/java/ai/moonshine/voice/JNI.java:1-64]()

---

## Constants

`JNI.java` exposes constants for model architectures, error codes, and flags:

**Model Architecture Constants**

| Constant | Value | Description |
|---|---|---|
| `MOONSHINE_MODEL_ARCH_TINY` | `0` | Non-streaming tiny model |
| `MOONSHINE_MODEL_ARCH_BASE` | `1` | Non-streaming base model |
| `MOONSHINE_MODEL_ARCH_TINY_STREAMING` | `2` | Streaming tiny model |
| `MOONSHINE_MODEL_ARCH_BASE_STREAMING` | `3` | Streaming base model |
| `MOONSHINE_MODEL_ARCH_SMALL_STREAMING` | `4` | Streaming small model |
| `MOONSHINE_MODEL_ARCH_MEDIUM_STREAMING` | `5` | Streaming medium model |

**Error Codes**

| Constant | Value |
|---|---|
| `MOONSHINE_ERROR_NONE` | `0` |
| `MOONSHINE_ERROR_UNKNOWN` | `-1` |
| `MOONSHINE_ERROR_INVALID_HANDLE` | `-2` |
| `MOONSHINE_ERROR_INVALID_ARGUMENT` | `-3` |

**Flags**

| Constant | Value | Description |
|---|---|---|
| `MOONSHINE_FLAG_FORCE_UPDATE` | `1 << 0` | Force a transcription update even if nothing has changed |

Sources: [android/java/main/java/ai/moonshine/voice/JNI.java:4-16]()

---

## Transcriber Class

`Transcriber` is the primary class for on-device transcription. It holds a native transcriber handle (`transcriberHandle`) and a default stream handle (`defaultStreamHandle`) allocated on first use.

### Loading the Model

Three loading strategies are available:

**From the filesystem** — use when model files are stored in app-internal or external storage:

```java
Transcriber transcriber = new Transcriber();
transcriber.loadFromFiles("/data/data/com.example/files/moonshine/tiny-en",
                          JNI.MOONSHINE_MODEL_ARCH_TINY_STREAMING);
```

**From Android assets** — use when model files are bundled in the APK `assets/` directory. This reads `encoder_model.ort`, `decoder_model_merged.ort`, and `tokenizer.bin` from the given asset path, then calls `loadFromMemory` internally:

```java
transcriber.loadFromAssets(this, "models/tiny-en",
                           JNI.MOONSHINE_MODEL_ARCH_TINY_STREAMING);
```

[android/java/main/java/ai/moonshine/voice/Transcriber.java:69-86]()

**From memory** — use when you have already loaded the model bytes yourself:

```java
transcriber.loadFromMemory(encoderBytes, decoderBytes, tokenizerBytes,
                           JNI.MOONSHINE_MODEL_ARCH_TINY_STREAMING);
```

### Transcriber Options

`TranscriberOption` (name/value pairs) can be passed to the constructor to configure the transcriber. These map to `transcriber_option_t` in the C API.

```java
List<TranscriberOption> opts = new ArrayList<>();
opts.add(new TranscriberOption("some_option", "value"));
Transcriber transcriber = new Transcriber(opts);
```

Sources: [android/java/main/java/ai/moonshine/voice/Transcriber.java:40-55]()

### Non-Streaming Transcription

```java
float[] audio = /* 16kHz PCM float32 samples, range -1.0 to 1.0 */;
Transcript transcript = transcriber.transcribeWithoutStreaming(audio, 16000);
for (TranscriptLine line : transcript.lines) {
    System.out.println(line.text);
}
```

[android/java/main/java/ai/moonshine/voice/Transcriber.java:100-104]()

### Streaming Transcription

The default stream is created lazily. Use `start()` / `stop()` and `addAudio()` to drive it:

```java
transcriber.addListener(event -> {
    if (event instanceof TranscriptEvent.LineCompleted) {
        TranscriptLine line = ((TranscriptEvent.LineCompleted) event).line;
        System.out.println("Completed: " + line.text);
    }
});
transcriber.start();
// ... loop: transcriber.addAudio(audioChunk, 16000);
transcriber.stop();
```

`addAudioToStream` internally calls `moonshineAddAudioToStream` followed by `moonshineTranscribeStream`, then dispatches events through `notifyFromTranscript`.

[android/java/main/java/ai/moonshine/voice/Transcriber.java:141-157]()

### Event Dispatch

`notifyFromTranscript` maps `TranscriptLine` flags to event types:

| Condition | Event emitted |
|---|---|
| `line.isNew == true` | `TranscriptEvent.LineStarted` |
| `line.isUpdated && !isNew && !isComplete` | `TranscriptEvent.LineUpdated` |
| `line.hasTextChanged` | `TranscriptEvent.LineTextChanged` |
| `line.isComplete && isUpdated` | `TranscriptEvent.LineCompleted` (deduplicated by `completedLines` map) |

`LineCompleted` is guarded by a `ReentrantLock` and a `ConcurrentHashMap` (`completedLines`) so that only one event is emitted per line ID even when `stop()` is called from a separate thread.

[android/java/main/java/ai/moonshine/voice/Transcriber.java:159-188]()

### Multiple Streams

Use `createStream()` / `freeStream()` / `startStream()` / `stopStream()` / `addAudioToStream()` directly to manage multiple independent audio streams on a single `Transcriber` instance.

Sources: [android/java/main/java/ai/moonshine/voice/Transcriber.java:106-157]()

---

## MicTranscriber Class

`MicTranscriber` extends `Transcriber` with built-in Android microphone capture via `MicCaptureProcessor` and `AudioRecord`.

### Initialization and Permission Flow

`MicTranscriber` uses two `CompletableFuture` signals — `isLoadedSignal` and `hasMicPermissionSignal` — that must both complete before audio processing begins. This decouples model loading (which may be slow) from the runtime permission request.

**Startup Sequence Diagram**

```mermaid
sequenceDiagram
    participant App
    participant MicTranscriber
    participant CompletableFuture
    participant MicCaptureProcessor
    participant AudioProcessingThread

    App->>MicTranscriber: "new MicTranscriber(activity)"
    App->>MicTranscriber: "loadFromAssets(...)"
    MicTranscriber->>CompletableFuture: "isLoadedSignal.complete()"
    App->>App: "request RECORD_AUDIO permission"
    App->>MicTranscriber: "onMicPermissionGranted()"
    MicTranscriber->>CompletableFuture: "hasMicPermissionSignal.complete()"
    CompletableFuture->>MicTranscriber: "allOf(...).thenRun(startProcessing)"
    MicTranscriber->>MicCaptureProcessor: "start mic capture thread"
    MicTranscriber->>AudioProcessingThread: "start audio processing thread"
    AudioProcessingThread->>MicTranscriber: "createStream() / startStream()"
    loop "audio loop"
        MicCaptureProcessor->>AudioProcessingThread: "consumeAudio()"
        AudioProcessingThread->>MicTranscriber: "addAudioToStream()"
    end
```

[android/java/main/java/ai/moonshine/voice/MicTranscriber.java:23-116]()

### Usage Pattern

```java
MicTranscriber micTranscriber = new MicTranscriber(this);
micTranscriber.addListener(event -> {
    if (event instanceof TranscriptEvent.LineCompleted) {
        runOnUiThread(() -> textView.setText(
            ((TranscriptEvent.LineCompleted) event).line.text));
    }
});
micTranscriber.loadFromAssets(this, "models/tiny-en",
                              JNI.MOONSHINE_MODEL_ARCH_TINY_STREAMING);

// In your permission result callback:
if (granted) {
    micTranscriber.onMicPermissionGranted();
}
```

### `start()` / `stop()` Behavior

`start()` and `stop()` set an `isRunning` flag. The internal `audioProcessingLoop` thread polls this flag: when `isRunning` transitions from `false` to `true`, it calls `startStream`; when it transitions from `true` to `false`, it calls `stopStream`. This allows the user to pause and resume capture without destroying the stream.

[android/java/main/java/ai/moonshine/voice/MicTranscriber.java:83-116]()

Sources: [android/java/main/java/ai/moonshine/voice/MicTranscriber.java:1-117]()

---

## Data Structures

### `TranscriptLine`

Fields surfaced from the underlying `transcript_line_t` C struct:

| Field | Type | Description |
|---|---|---|
| `text` | `String` | UTF-8 transcription text |
| `startTime` | `float` | Offset from audio start (seconds) |
| `duration` | `float` | Segment duration (seconds) |
| `id` | `long` | Stable line identifier |
| `isComplete` | `boolean` | Line has been finalized |
| `isUpdated` | `boolean` | Line has changed since the last update |
| `isNew` | `boolean` | Line is newly added |
| `hasTextChanged` | `boolean` | Text content changed since last update |
| `hasSpeakerId` | `boolean` | Speaker ID has been assigned |
| `speakerId` | `long` | Speaker identifier |
| `speakerIndex` | `int` | Speaker order in transcript |
| `audioData` | `float[]` | 16kHz PCM audio for this line |

Sources: [android/moonshine-jni/moonshine-jni.cpp:59-103]()

### `Transcript`

Contains a `List<TranscriptLine> lines`.

### `TranscriptEvent`

Sealed event hierarchy. Each subtype wraps a `TranscriptLine` and a `streamHandle`:

- `TranscriptEvent.LineStarted`
- `TranscriptEvent.LineUpdated`
- `TranscriptEvent.LineTextChanged`
- `TranscriptEvent.LineCompleted`

Sources: [android/java/main/java/ai/moonshine/voice/Transcriber.java:159-188]()

---

## Build System Integration

The CMake build is driven from `core/CMakeLists.txt`. When the `ANDROID` CMake variable is set (i.e., the Android NDK is building), the `android/moonshine-jni` subdirectory is included, which compiles `moonshine-jni.cpp` into `libmoonshine-jni.so`. The shared `libmoonshine.so` is built from the same sources as all other platforms.

[core/CMakeLists.txt:37-42]()

The `build.gradle.kts` at the project root references `core/CMakeLists.txt` as the external native build path and restricts the ABI filter to `arm64-v8a`.

[build.gradle.kts:46-51]()

Sources: [build.gradle.kts:1-52](), [core/CMakeLists.txt:37-42]()

---

# Page: C++ API

# C++ API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/moonshine-jni/moonshine-jni.cpp](android/moonshine-jni/moonshine-jni.cpp)
- [core/benchmark.cpp](core/benchmark.cpp)
- [core/moonshine-c-api.h](core/moonshine-c-api.h)
- [core/moonshine-cpp-test.cpp](core/moonshine-cpp-test.cpp)
- [core/moonshine-cpp.h](core/moonshine-cpp.h)
- [scripts/build-pip.bat](scripts/build-pip.bat)

</details>



This page covers direct integration of Moonshine Voice from C or C++ applications. It introduces both available interfaces: the low-level C API defined in `core/moonshine-c-api.h` and the header-only C++ wrapper defined in `core/moonshine-cpp.h`. Detailed reference for each is in the sub-pages: [C++ Transcriber and Stream](#7.1) and [C API Reference](#7.2).

For information on the Python bindings built on top of this C API, see [Python API](#4). For the Swift bindings, see [Swift API](#5). For Android/JNI bindings, see [Android API](#6).

---

## Overview

The Moonshine C++ integration layer is organized into two files:

| File | Language | Style |
|---|---|---|
| `core/moonshine-c-api.h` | C (C99) | Procedural, handle-based |
| `core/moonshine-cpp.h` | C++ (C++11, header-only) | Object-oriented, RAII, event-driven |

All higher-level language bindings (Python, Swift, Android/JNI) wrap `moonshine-c-api.h`. The C++ wrapper `moonshine-cpp.h` is a direct, thin layer over the C API that adds RAII lifetime management, typed event dispatch, and `std::exception`-based error handling.

All C API calls are documented as thread-safe. Calls on a single transcriber handle are serialized internally.

Sources: [core/moonshine-c-api.h:1-69](), [core/moonshine-cpp.h:1-51]()

---

## Architecture

**Diagram: API Layering**

```mermaid
graph TD
    AppCpp["C++ Application"]
    AppC["C Application"]
    CppWrapper["moonshine-cpp.h\n(namespace moonshine)"]
    CAPI["moonshine-c-api.h\n(extern C)"]
    Libmoonshine["libmoonshine\n(core C++ library)"]

    AppCpp --> CppWrapper
    AppC --> CAPI
    CppWrapper --> CAPI
    CAPI --> Libmoonshine
```

**Diagram: Key Types and Their Relationships**

```mermaid
classDiagram
    class Transcriber {
        +Transcriber(modelPath, ModelArch, updateInterval)
        +transcribeWithoutStreaming(audioData, sampleRate, flags) Transcript
        +createStream(updateInterval, flags) Stream
        +start()
        +stop()
        +addAudio(audioData, sampleRate)
        +updateTranscription(flags) Transcript
        +addListener(TranscriptEventListener*)
        +close()
        -handle_ int32_t
        -defaultStream_ Stream
    }

    class Stream {
        +start()
        +stop()
        +addAudio(audioData, sampleRate)
        +updateTranscription(flags) Transcript
        +addListener(TranscriptEventListener*)
        +close()
        -handle_ int32_t
        -transcriber_ Transcriber*
    }

    class Transcript {
        +lines vector~TranscriptLine~
    }

    class TranscriptLine {
        +text string
        +startTime float
        +duration float
        +lineId uint64_t
        +isComplete bool
        +isUpdated bool
        +isNew bool
        +hasTextChanged bool
        +hasSpeakerId bool
        +speakerId uint64_t
        +speakerIndex uint32_t
        +audioData vector~float~
    }

    class TranscriptEventListener {
        <<abstract>>
        +onLineStarted(LineStarted)
        +onLineUpdated(LineUpdated)
        +onLineTextChanged(LineTextChanged)
        +onLineCompleted(LineCompleted)
        +onError(Error)
    }

    class TranscriptEvent {
        +line TranscriptLine
        +streamHandle int32_t
        +type Type
    }

    Transcriber "1" --> "0..1" Stream : "defaultStream_"
    Transcriber --> Transcript : "returns"
    Stream --> Transcript : "returns"
    Transcript --> TranscriptLine : "contains"
    TranscriptEvent --> TranscriptLine : "carries"
    Stream --> TranscriptEventListener : "notifies"
```

Sources: [core/moonshine-cpp.h:53-510]()

---

## C++ Wrapper (`moonshine-cpp.h`)

`moonshine-cpp.h` is a single-file, header-only C++11 library. Include it in place of `moonshine-c-api.h`; it includes the C header automatically.

### `ModelArch` Enum

Maps model size/variant selections to the C API integer constants:

| C++ Enum Value | C Constant | Description |
|---|---|---|
| `ModelArch::TINY` | `MOONSHINE_MODEL_ARCH_TINY` | Non-streaming, tiny |
| `ModelArch::BASE` | `MOONSHINE_MODEL_ARCH_BASE` | Non-streaming, base |
| `ModelArch::TINY_STREAMING` | `MOONSHINE_MODEL_ARCH_TINY_STREAMING` | Streaming, tiny |
| `ModelArch::BASE_STREAMING` | `MOONSHINE_MODEL_ARCH_BASE_STREAMING` | Streaming, base |
| `ModelArch::SMALL_STREAMING` | `MOONSHINE_MODEL_ARCH_SMALL_STREAMING` | Streaming, small |
| `ModelArch::MEDIUM_STREAMING` | `MOONSHINE_MODEL_ARCH_MEDIUM_STREAMING` | Streaming, medium |

Sources: [core/moonshine-cpp.h:62-70](), [core/moonshine-c-api.h:97-103]()

### `TranscriptLine` and `Transcript`

`TranscriptLine` wraps `transcript_line_t` from the C API. Its constructor at [core/moonshine-cpp.h:130-149]() copies all fields and converts the `audio_data` pointer into a `std::vector<float>`.

Key fields on `TranscriptLine`:

| Field | Type | Notes |
|---|---|---|
| `text` | `std::string` | UTF-8 transcription |
| `startTime` | `float` | Seconds from start of stream/array |
| `duration` | `float` | Length of this segment in seconds |
| `lineId` | `uint64_t` | Stable 64-bit random identifier |
| `isComplete` | `bool` | Streaming: speaker finished this segment |
| `isUpdated` | `bool` | Streaming: updated since last call |
| `isNew` | `bool` | Streaming: newly appeared since last call |
| `hasTextChanged` | `bool` | Streaming: text changed since last call |
| `hasSpeakerId` | `bool` | Whether speaker diarization is available |
| `speakerId` | `uint64_t` | 64-bit speaker identifier |
| `speakerIndex` | `uint32_t` | Order of this speaker in the transcript |
| `audioData` | `std::vector<float>` | 16 kHz float PCM, –1.0 to 1.0 |
| `lastTranscriptionLatencyMs` | `int32_t` | Streaming: latency of last transcription |

`Transcript` holds a `std::vector<TranscriptLine>` and is constructed from a `transcript_t*` pointer at [core/moonshine-cpp.h:174-183]().

Sources: [core/moonshine-cpp.h:74-193]()

### Event System

**Diagram: Event Dispatch Flow**

```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant Stream as "moonshine::Stream"
    participant CAPI as "moonshine_transcribe_stream()"
    participant Notify as "notifyFromTranscript()"
    participant Listener as "TranscriptEventListener"

    Caller->>Stream: "addAudio(audioData, sampleRate)"
    Stream->>CAPI: "moonshine_transcribe_add_audio_to_stream()"
    Stream->>CAPI: "moonshine_transcribe_stream() [if interval elapsed]"
    CAPI-->>Stream: "transcript_t*"
    Stream->>Notify: "notifyFromTranscript(transcript)"
    Notify->>Listener: "onLineStarted() [if isNew]"
    Notify->>Listener: "onLineUpdated() [if isUpdated && !isNew && !isComplete]"
    Notify->>Listener: "onLineTextChanged() [if hasTextChanged]"
    Notify->>Listener: "onLineCompleted() [if isComplete && isUpdated]"
```

The five event types in the `moonshine` namespace all extend `TranscriptEvent`:

| Class | Condition Emitted |
|---|---|
| `LineStarted` | `line.isNew == true` |
| `LineUpdated` | `line.isUpdated && !line.isNew && !line.isComplete` |
| `LineTextChanged` | `line.hasTextChanged == true` |
| `LineCompleted` | `line.isComplete && line.isUpdated` |
| `Error` | Exception in transcription or in a listener callback |

Dispatch logic is in `Stream::notifyFromTranscript` at [core/moonshine-cpp.h:645-660]() and `Stream::emit` at [core/moonshine-cpp.h:662-740]().

`TranscriptEventListener` is an abstract base class [core/moonshine-cpp.h:276-294](). All methods have default no-op implementations, so only the events of interest need to be overridden.

Listeners can also be added as `std::function<void(const TranscriptEvent&)>` objects. Note that removal of function-based listeners is best-effort only because `std::function` targets are not reliably comparable; prefer pointer-based listeners when removal is required [core/moonshine-cpp.h:609-630]().

Sources: [core/moonshine-cpp.h:195-294](), [core/moonshine-cpp.h:645-745]()

### `MoonshineException`

Thrown by the C++ wrapper whenever a C API function returns a negative error code. The message is the human-readable string from `moonshine_error_to_string`. See [core/moonshine-cpp.h:299-303]() and the `checkError` helper at [core/moonshine-cpp.h:878-892]().

### `Transcriber` Class

Constructed with a path to a model directory, a `ModelArch`, and an optional `updateInterval` (default 0.5 s). Internally calls `moonshine_load_transcriber_from_files` [core/moonshine-cpp.h:748-758]().

Key behaviors:

- **Copying is disabled.** Only move construction and move assignment are supported.
- `close()` frees the default stream (if any), then frees the transcriber handle via `moonshine_free_transcriber`.
- `start()` / `stop()` / `addAudio()` / `updateTranscription()` / `addListener()` all delegate to an internal default `Stream`, which is lazily created on first use via `getDefaultStream()`.
- `transcribeWithoutStreaming()` bypasses streaming and returns a complete `Transcript` for a full audio buffer in one call.
- `createStream()` returns a new, independent `Stream` object that the caller owns.

Sources: [core/moonshine-cpp.h:396-507](), [core/moonshine-cpp.h:748-884]()

### `Stream` Class

Manages one independent audio stream on a `Transcriber`. A single `Transcriber` can have multiple concurrent `Stream` objects, each processing a separate audio source.

- Constructed via `Transcriber::createStream()` or `Transcriber::getDefaultStream()`.
- Copying is disabled; move is supported.
- `addAudio()` appends audio to the stream buffer and triggers `updateTranscription()` automatically when `updateInterval_` seconds of audio have accumulated since the last update [core/moonshine-cpp.h:567-581]().
- `stop()` calls `moonshine_stop_stream` then calls `updateTranscription(0)` to flush any remaining audio and emit final events [core/moonshine-cpp.h:556-565]().
- `close()` calls `moonshine_free_stream` and clears all listeners.

Sources: [core/moonshine-cpp.h:308-390](), [core/moonshine-cpp.h:512-643]()

---

## C API (`moonshine-c-api.h`)

The C API is the foundation all bindings share. Handles are `int32_t` values. A negative return value indicates an error; pass it to `moonshine_error_to_string` for a human-readable description.

### Constants

| Constant | Value | Purpose |
|---|---|---|
| `MOONSHINE_HEADER_VERSION` | `20000` | Pass to loader functions for compatibility |
| `MOONSHINE_ERROR_NONE` | `0` | No error |
| `MOONSHINE_ERROR_UNKNOWN` | `-1` | Unspecified error |
| `MOONSHINE_ERROR_INVALID_HANDLE` | `-2` | Bad transcriber or stream handle |
| `MOONSHINE_ERROR_INVALID_ARGUMENT` | `-3` | Bad argument |
| `MOONSHINE_FLAG_FORCE_UPDATE` | `1 << 0` | Force full analysis in `moonshine_transcribe_stream` |

Sources: [core/moonshine-c-api.h:87-112]()

### Data Structures

**`transcript_line_t`** — one phrase of speech [core/moonshine-c-api.h:169-202]()

**`transcript_t`** — full result, array of `transcript_line_t` [core/moonshine-c-api.h:205-208]()

**`transcriber_option_t`** — key/value string pair for advanced transcriber configuration [core/moonshine-c-api.h:121-124]()

Memory for `transcript_t` and all data it references is owned by the transcriber and is valid only until the next call to that transcriber or until the transcriber is freed.

### Transcriber Lifecycle Functions

| Function | Description |
|---|---|
| `moonshine_load_transcriber_from_files(path, model_arch, options, options_count, version)` | Load from a model directory on disk |
| `moonshine_load_transcriber_from_memory(encoder_data, ..., decoder_data, ..., tokenizer_data, ..., model_arch, options, options_count, version)` | Load from in-memory buffers |
| `moonshine_free_transcriber(handle)` | Release all resources |
| `moonshine_get_version()` | Returns the loaded library version |
| `moonshine_error_to_string(error)` | Human-readable error message |
| `moonshine_transcript_to_string(transcript)` | Debug string for a transcript |

`moonshine_load_transcriber_from_files` expects these files in the model directory: `encoder_model.ort`, `decoder_model_merged.ort`, and `tokenizer.bin` [core/moonshine-c-api.h:228-265]().

Sources: [core/moonshine-c-api.h:211-282]()

### Non-Streaming Transcription

```
moonshine_transcribe_without_streaming(transcriber_handle, audio_data, audio_length, sample_rate, flags, &out_transcript)
```

Processes a complete audio buffer at once. Suitable for file transcription. Audio must be float PCM in the range –1.0 to 1.0; the library resamples internally to 16 kHz if needed [core/moonshine-c-api.h:284-319]().

### Streaming Transcription

**Diagram: Streaming API Call Sequence**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "moonshine-c-api"

    App->>API: "moonshine_load_transcriber_from_files()"
    API-->>App: "transcriber_handle"
    App->>API: "moonshine_create_stream(transcriber_handle, flags)"
    API-->>App: "stream_handle"
    App->>API: "moonshine_start_stream(transcriber_handle, stream_handle)"

    loop "audio loop"
        App->>API: "moonshine_transcribe_add_audio_to_stream(..., audio, length, sample_rate, 0)"
        App->>API: "moonshine_transcribe_stream(..., flags, &out_transcript)"
        API-->>App: "transcript_t*"
    end

    App->>API: "moonshine_stop_stream(transcriber_handle, stream_handle)"
    App->>API: "moonshine_transcribe_stream(..., 0, &out_transcript)"
    App->>API: "moonshine_free_stream(transcriber_handle, stream_handle)"
    App->>API: "moonshine_free_transcriber(transcriber_handle)"
```

| Function | Description |
|---|---|
| `moonshine_create_stream(transcriber_handle, flags)` | Returns a stream handle |
| `moonshine_free_stream(transcriber_handle, stream_handle)` | Release stream resources |
| `moonshine_start_stream(transcriber_handle, stream_handle)` | Begin a fresh recording segment |
| `moonshine_stop_stream(transcriber_handle, stream_handle)` | Signal end of audio |
| `moonshine_transcribe_add_audio_to_stream(...)` | Enqueue audio samples; does not transcribe |
| `moonshine_transcribe_stream(transcriber_handle, stream_handle, flags, &out_transcript)` | Run inference and return updated transcript |

`moonshine_transcribe_add_audio_to_stream` is safe to call from time-critical threads. By default `moonshine_transcribe_stream` skips analysis if fewer than 200 ms of new samples have arrived; use `MOONSHINE_FLAG_FORCE_UPDATE` to bypass this [core/moonshine-c-api.h:455-485]().

Streaming result guarantees (from the C API documentation):
- Lines are never removed, only added.
- Only the last line may be incomplete.
- Line IDs are stable identifiers across repeated calls.
- Updated lines appear only at the end of the list.

Sources: [core/moonshine-c-api.h:322-485]()

### Intent Recognizer Functions

The C API also exposes an intent recognizer backed by an embedding model. These functions are separate from the transcription pipeline but can be integrated with it.

| Function | Description |
|---|---|
| `moonshine_create_intent_recognizer(model_path, model_arch, model_variant, threshold)` | Load embedding model; returns handle |
| `moonshine_free_intent_recognizer(handle)` | Release resources |
| `moonshine_register_intent(handle, trigger_phrase, callback, user_data)` | Register a phrase and callback |
| `moonshine_unregister_intent(handle, trigger_phrase)` | Remove a registered phrase |
| `moonshine_process_utterance(handle, utterance)` | Run similarity check; fires callback if above threshold |
| `moonshine_set_intent_threshold(handle, threshold)` | Update similarity threshold (0.0–1.0) |
| `moonshine_get_intent_threshold(handle)` | Read current threshold |
| `moonshine_get_intent_count(handle)` | Number of registered intents |
| `moonshine_clear_intents(handle)` | Remove all registered intents |

`model_variant` accepts `"fp32"`, `"fp16"`, `"q8"`, `"q4"`, or `"q4f16"` (default: `"q4"`). Only `MOONSHINE_EMBEDDING_MODEL_ARCH_GEMMA_300M` is currently supported [core/moonshine-c-api.h:489-574]().

The `moonshine_intent_callback` type is defined as [core/moonshine-c-api.h:498-501]():

```
typedef void (*moonshine_intent_callback)(void *user_data,
                                          const char *trigger_phrase,
                                          const char *utterance,
                                          float similarity);
```

Sources: [core/moonshine-c-api.h:487-574]()

---

## Choosing Between the C and C++ APIs

| Concern | C API | C++ API |
|---|---|---|
| Language compatibility | C and C++ | C++11 and later |
| Lifetime management | Manual (`free_*` calls) | RAII destructors |
| Error handling | Integer return codes | `MoonshineException` |
| Event dispatch | Poll `transcript_t` fields | Virtual callbacks / `std::function` |
| Header size | Single header | Single header (includes C header) |
| FFI / binding authoring | Preferred starting point | Not needed |

For new C++ projects, `moonshine-cpp.h` is the recommended starting point. For FFI, language binding authorship, or environments without a C++ runtime, use `moonshine-c-api.h` directly.

Sources: [core/moonshine-cpp.h:1-51](), [core/moonshine-c-api.h:1-69]()

---

# Page: C++ Transcriber and Stream

# C++ Transcriber and Stream

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [android/moonshine-jni/moonshine-jni.cpp](android/moonshine-jni/moonshine-jni.cpp)
- [core/benchmark.cpp](core/benchmark.cpp)
- [core/moonshine-cpp-test.cpp](core/moonshine-cpp-test.cpp)
- [core/moonshine-cpp.h](core/moonshine-cpp.h)
- [examples/c++/transcriber.cpp](examples/c++/transcriber.cpp)

</details>



This page documents the C++ wrapper API defined in [core/moonshine-cpp.h](), covering the `moonshine::Transcriber`, `moonshine::Stream`, `moonshine::TranscriptEventListener`, all event types, and the `TranscriptLine` and `Transcript` data structures. This API is a C++11 header-only layer on top of the lower-level C API. For documentation of the underlying C functions, see [7.2](#7.2). For the Python equivalent of these classes, see [4.1](#4.1) and [4.3](#4.3).

---

## Overview

`moonshine-cpp.h` is a single-header, header-only library. Including it brings the entire C++ API into scope under the `moonshine` namespace. Internally, every method calls through to a corresponding `moonshine_*` function from `moonshine-c-api.h`. The C API uses integer handles to identify transcriber and stream instances; the C++ wrapper manages those handles automatically via RAII and move semantics.

**Class diagram: C++ namespace `moonshine`**

```mermaid
classDiagram
    class Transcriber {
        -int32_t handle_
        -unique_ptr~Stream~ defaultStream_
        +Transcriber(modelPath, modelArch, updateInterval)
        +transcribeWithoutStreaming(audioData, sampleRate, flags) Transcript
        +start()
        +stop()
        +addAudio(audioData, sampleRate)
        +updateTranscription(flags) Transcript
        +createStream(updateInterval, flags) Stream
        +getDefaultStream() Stream
        +addListener(TranscriptEventListener*)
        +addListener(function)
        +removeListener(TranscriptEventListener*)
        +removeAllListeners()
        +close()
        +getVersion() int32_t
    }
    class Stream {
        -int32_t handle_
        -Transcriber* transcriber_
        -double updateInterval_
        +start()
        +stop()
        +addAudio(audioData, sampleRate)
        +updateTranscription(flags) Transcript
        +addListener(TranscriptEventListener*)
        +addListener(function)
        +removeListener(TranscriptEventListener*)
        +removeAllListeners()
        +close()
        +getHandle() int32_t
    }
    class TranscriptEventListener {
        <<abstract>>
        +onLineStarted(LineStarted)
        +onLineUpdated(LineUpdated)
        +onLineTextChanged(LineTextChanged)
        +onLineCompleted(LineCompleted)
        +onError(Error)
    }
    class TranscriptEvent {
        +TranscriptLine line
        +int32_t streamHandle
        +Type type
    }
    class LineStarted
    class LineUpdated
    class LineTextChanged
    class LineCompleted
    class Error {
        +string errorMessage
    }
    class Transcript {
        +vector~TranscriptLine~ lines
    }
    class TranscriptLine {
        +string text
        +float startTime
        +float duration
        +uint64_t lineId
        +bool isComplete
        +bool isNew
        +bool isUpdated
        +bool hasTextChanged
        +bool hasSpeakerId
        +uint64_t speakerId
        +uint32_t speakerIndex
        +int32_t lastTranscriptionLatencyMs
        +vector~float~ audioData
    }

    Transcriber --> Stream : "owns defaultStream_"
    Transcriber ..> Stream : "creates via createStream()"
    Stream --> TranscriptEventListener : "notifies"
    TranscriptEvent <|-- LineStarted
    TranscriptEvent <|-- LineUpdated
    TranscriptEvent <|-- LineTextChanged
    TranscriptEvent <|-- LineCompleted
    TranscriptEvent <|-- Error
    Transcript --> TranscriptLine
    TranscriptEvent --> TranscriptLine
```

Sources: [core/moonshine-cpp.h:53-507]()

---

## ModelArch Enum

`moonshine::ModelArch` maps to the integer values used by the C API.

[core/moonshine-cpp.h:63-70]()

| Enum Value | C API Constant | Description |
|---|---|---|
| `ModelArch::TINY` | `MOONSHINE_MODEL_ARCH_TINY` | Non-streaming Tiny model |
| `ModelArch::BASE` | `MOONSHINE_MODEL_ARCH_BASE` | Non-streaming Base model |
| `ModelArch::TINY_STREAMING` | `MOONSHINE_MODEL_ARCH_TINY_STREAMING` | Streaming Tiny model |
| `ModelArch::BASE_STREAMING` | `MOONSHINE_MODEL_ARCH_BASE_STREAMING` | Streaming Base model |
| `ModelArch::SMALL_STREAMING` | `MOONSHINE_MODEL_ARCH_SMALL_STREAMING` | Streaming Small model |
| `ModelArch::MEDIUM_STREAMING` | `MOONSHINE_MODEL_ARCH_MEDIUM_STREAMING` | Streaming Medium model |

Sources: [core/moonshine-cpp.h:63-70]()

---

## Data Structures

### TranscriptLine

`moonshine::TranscriptLine` represents a single utterance segment returned in a transcript. It can be constructed directly from a C API `transcript_line_t` struct.

[core/moonshine-cpp.h:75-163]()

| Field | Type | Description |
|---|---|---|
| `text` | `std::string` | UTF-8 transcription text |
| `startTime` | `float` | Offset from audio start, in seconds |
| `duration` | `float` | Duration of this segment, in seconds |
| `lineId` | `uint64_t` | Stable identifier, consistent across updates |
| `isComplete` | `bool` | True when the line will not be updated further |
| `isNew` | `bool` | True on the first update containing this line |
| `isUpdated` | `bool` | True when this line changed since the last call |
| `hasTextChanged` | `bool` | True when `text` changed since the last call |
| `hasSpeakerId` | `bool` | True when a speaker ID has been assigned |
| `speakerId` | `uint64_t` | Opaque speaker identifier |
| `speakerIndex` | `uint32_t` | Ordinal position of speaker in current transcript |
| `lastTranscriptionLatencyMs` | `int32_t` | Latency of the most recent transcription inference |
| `audioData` | `std::vector<float>` | 16 kHz PCM audio for this segment (−1.0 to 1.0) |

The `toString()` method returns a human-readable summary of the line.

### Transcript

`moonshine::Transcript` is a container of `TranscriptLine` objects, returned from `transcribeWithoutStreaming()` and `updateTranscription()`.

[core/moonshine-cpp.h:166-193]()

| Field | Type | Description |
|---|---|---|
| `lines` | `std::vector<TranscriptLine>` | All lines in order |

`Transcript` can be constructed from a raw C API `transcript_t*` pointer via its constructor, which copies the data and owns it. `toString()` renders all lines.

Sources: [core/moonshine-cpp.h:75-193]()

---

## Event System

### TranscriptEvent Hierarchy

All events derive from `moonshine::TranscriptEvent`, which carries the affected `TranscriptLine`, the originating `streamHandle`, and an enum `type`.

[core/moonshine-cpp.h:198-267]()

**Event type flow during streaming**

```mermaid
sequenceDiagram
    participant "Caller" as caller
    participant "Stream::addAudio()" as addAudio
    participant "Stream::updateTranscription()" as update
    participant "Stream::notifyFromTranscript()" as notify
    participant "TranscriptEventListener" as listener

    caller->>addAudio: "float[] audio, sampleRate"
    addAudio->>update: "auto-trigger when updateInterval_ elapsed"
    update->>notify: "Transcript"
    loop "for each TranscriptLine"
        alt "line.isNew"
            notify->>listener: "onLineStarted(LineStarted)"
        end
        alt "line.isUpdated && !line.isNew && !line.isComplete"
            notify->>listener: "onLineUpdated(LineUpdated)"
        end
        alt "line.hasTextChanged"
            notify->>listener: "onLineTextChanged(LineTextChanged)"
        end
        alt "line.isComplete && line.isUpdated"
            notify->>listener: "onLineCompleted(LineCompleted)"
        end
    end
```

Sources: [core/moonshine-cpp.h:645-660]()

| Event Class | Trigger Condition | Key Field |
|---|---|---|
| `LineStarted` | `line.isNew == true` | `line` |
| `LineUpdated` | `line.isUpdated && !line.isNew && !line.isComplete` | `line` |
| `LineTextChanged` | `line.hasTextChanged == true` | `line` |
| `LineCompleted` | `line.isComplete && line.isUpdated` | `line` |
| `Error` | Exception thrown in transcription or listener | `errorMessage` |

### TranscriptEventListener

`moonshine::TranscriptEventListener` is an abstract base class. All virtual methods have default no-op implementations, so only the events of interest need to be overridden.

[core/moonshine-cpp.h:276-294]()

```cpp
class MyListener : public moonshine::TranscriptEventListener {
public:
    void onLineCompleted(const moonshine::LineCompleted& event) override {
        std::cout << event.line.text << std::endl;
    }
};
```

Two listener registration styles are supported on both `Transcriber` and `Stream`:

1. **Object listener** — a pointer to a `TranscriptEventListener` subclass. Removal by pointer is reliable.
2. **Function listener** — a `std::function<void(const TranscriptEvent&)>`. Removal is best-effort for free functions only; lambda removal is not reliable.

Sources: [core/moonshine-cpp.h:276-294](), [core/moonshine-cpp.h:592-635]()

---

## Transcriber Class

`moonshine::Transcriber` is the top-level object. It loads models, manages a default `Stream`, and provides convenience methods that delegate to that default stream.

[core/moonshine-cpp.h:396-507]()

### Constructor

```
Transcriber(const std::string& modelPath,
            ModelArch modelArch,
            double updateInterval = 0.5)
```

- `modelPath` — path to a directory containing the model files (encoder, decoder, tokenizer).
- `modelArch` — selects the model variant.
- `updateInterval` — seconds between automatic `updateTranscription()` calls when using `addAudio()`.

Throws `MoonshineException` if the underlying `moonshine_load_transcriber_from_files()` call fails.

`Transcriber` is move-only (copy is deleted). On move, `defaultStream_->transcriber_` is updated to point at the new owner.

### Default Stream Methods

These methods operate on the lazily-created internal `defaultStream_`. Calling any of them before calling `start()` causes `getDefaultStream()` to create the stream on first access.

| Method | Description |
|---|---|
| `start()` | Starts the default stream via `moonshine_start_stream()` |
| `stop()` | Stops the default stream and flushes remaining audio |
| `addAudio(audioData, sampleRate)` | Feeds PCM audio to the default stream |
| `updateTranscription(flags)` | Explicitly runs transcription on buffered audio; returns `Transcript` |
| `addListener(listener*)` | Registers an object listener on the default stream |
| `addListener(fn)` | Registers a function listener on the default stream |
| `removeListener(listener*)` | Removes an object listener |
| `removeAllListeners()` | Clears all listeners |

### Non-Streaming Transcription

```
Transcript transcribeWithoutStreaming(
    const std::vector<float>& audioData,
    int32_t sampleRate = 16000,
    uint32_t flags = 0)
```

Runs a single batch inference over the provided audio. Suitable for processing pre-recorded clips. Returns a `Transcript` with all lines marked `isComplete`, `isNew`, and `isUpdated`. Throws `MoonshineException` on failure.

### Multi-Stream Usage

```
Stream createStream(double updateInterval = 0.5, uint32_t flags = 0)
```

Creates an independent `Stream` object bound to this `Transcriber`. Use this when multiple audio sources must be transcribed concurrently with separate event listeners.

Sources: [core/moonshine-cpp.h:396-507](), [core/moonshine-cpp.h:748-892]()

---

## Stream Class

`moonshine::Stream` wraps a single C API stream handle. It accumulates audio, triggers periodic transcription, and dispatches events to registered listeners.

[core/moonshine-cpp.h:308-390]()

### Lifecycle

**Stream state transitions**

```mermaid
stateDiagram-v2
    [*] --> "Created": "Stream(transcriber, updateInterval, flags)"
    "Created" --> "Running": "start()"
    "Running" --> "Stopped": "stop()"
    "Stopped" --> "Running": "start()"
    "Running" --> "Closed": "close() / ~Stream()"
    "Stopped" --> "Closed": "close() / ~Stream()"
    "Closed" --> [*]
```

`Stream` is move-only. The destructor calls `close()`, which calls `moonshine_free_stream()` and clears all listeners.

### Audio Ingestion and Auto-Update

[core/moonshine-cpp.h:567-581]()

`addAudio()` appends samples and tracks cumulative stream time. When the elapsed time since the last update exceeds `updateInterval_`, it automatically calls `updateTranscription(0)`. This means callers do not need to manually poll — they can simply call `addAudio()` in a loop and respond to listener events.

### updateTranscription

[core/moonshine-cpp.h:583-590]()

Calls `moonshine_transcribe_stream()`, wraps the result into a `Transcript`, and passes it to `notifyFromTranscript()`. Returns the `Transcript` for callers that want to inspect it directly.

The `FLAG_FORCE_UPDATE` flag (exposed as `Stream::FLAG_FORCE_UPDATE`) can be passed to force a transcription run even when the internal model state has not changed.

### Listener Management

Both `addListener(TranscriptEventListener*)` and `addListener(std::function<...>)` are supported. Internally, listeners are stored in two separate vectors: `objectListeners_` and `functionListeners_`. The `emit()` method dispatches to both. If a listener throws, an `Error` event is forwarded to all other listeners; the exception does not propagate to the caller.

Sources: [core/moonshine-cpp.h:308-390](), [core/moonshine-cpp.h:512-745]()

---

## Error Handling

`moonshine::MoonshineException` inherits from `std::runtime_error`.

[core/moonshine-cpp.h:299-303]()

All C API error codes (negative integers) are converted to exceptions via `checkError()`, which calls `moonshine_error_to_string()` to produce a message. This method is present on both `Transcriber` and `Stream`.

[core/moonshine-cpp.h:878-892]()

---

## Call Flow: C++ API to C API

**How C++ methods map to C API functions**

```mermaid
flowchart TD
    A["Transcriber(modelPath, modelArch)"] --> B["moonshine_load_transcriber_from_files()"]
    C["Transcriber::start()"] --> D["getDefaultStream().start()"]
    D --> E["moonshine_start_stream(handle_, streamHandle)"]
    F["Transcriber::addAudio(audio, sr)"] --> G["Stream::addAudio(audio, sr)"]
    G --> H["moonshine_transcribe_add_audio_to_stream()"]
    G --> I{"updateInterval_ elapsed?"}
    I -- "yes" --> J["Stream::updateTranscription()"]
    J --> K["moonshine_transcribe_stream()"]
    K --> L["Stream::notifyFromTranscript()"]
    L --> M["TranscriptEventListener callbacks"]
    N["Transcriber::stop()"] --> O["Stream::stop()"]
    O --> P["moonshine_stop_stream()"]
    O --> J
    Q["Transcriber::close()"] --> R["moonshine_free_transcriber()"]
    S["Stream::close()"] --> T["moonshine_free_stream()"]
```

Sources: [core/moonshine-cpp.h:512-892]()

---

## Usage Patterns

### Streaming Transcription (Default Stream)

From [examples/c++/transcriber.cpp:51-92]():

```
moonshine::Transcriber transcriber(model_path, model_arch);
PrintLinesListener listener;
transcriber.addListener(&listener);
transcriber.start();
// feed chunks in a loop
transcriber.addAudio(chunk_audio_data, sample_rate);
transcriber.updateTranscription();
// ...
transcriber.stop();
```

The `PrintLinesListener` class (defined at [examples/c++/transcriber.cpp:37-48]()) overrides `onLineStarted`, `onLineTextChanged`, and `onLineCompleted`.

### Non-Streaming Transcription

From [core/moonshine-cpp-test.cpp:168-174]():

```
moonshine::Transcriber transcriber(root_model_path, moonshine::ModelArch::TINY);
moonshine::Transcript transcript = transcriber.transcribeWithoutStreaming(
    std::vector<float>(wav_data, wav_data + wav_data_size), wav_sample_rate, 0);
```

### Multiple Independent Streams

```
moonshine::Transcriber transcriber(model_path, moonshine::ModelArch::BASE_STREAMING);
moonshine::Stream stream1 = transcriber.createStream(0.5);
moonshine::Stream stream2 = transcriber.createStream(0.5);
stream1.addListener(&listener_a);
stream2.addListener(&listener_b);
stream1.start();
stream2.start();
```

Each `Stream` has its own handle, listener list, and time tracking, so events from different sources remain independent.

Sources: [examples/c++/transcriber.cpp:51-92](), [core/moonshine-cpp.h:817-819](), [core/moonshine-cpp-test.cpp:157-280]()

---

# Page: C API Reference

# C API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/moonshine-c-api-test.cpp](core/moonshine-c-api-test.cpp)
- [core/moonshine-c-api.cpp](core/moonshine-c-api.cpp)
- [core/moonshine-c-api.h](core/moonshine-c-api.h)
- [core/moonshine-utils/debug-utils-test.cpp](core/moonshine-utils/debug-utils-test.cpp)
- [core/moonshine-utils/debug-utils.cpp](core/moonshine-utils/debug-utils.cpp)
- [core/moonshine-utils/debug-utils.h](core/moonshine-utils/debug-utils.h)
- [core/transcriber-test.cpp](core/transcriber-test.cpp)
- [core/transcriber.cpp](core/transcriber.cpp)
- [core/transcriber.h](core/transcriber.h)
- [scripts/build-pip.bat](scripts/build-pip.bat)
- [test-assets/two_cities_librivox_48k.wav](test-assets/two_cities_librivox_48k.wav)

</details>



This page documents the public C API surface defined in [core/moonshine-c-api.h]() and implemented in [core/moonshine-c-api.cpp](). It covers every function, data structure, constant, and option key exposed to C (and C-compatible) callers. This is the lowest-level integration point for the Moonshine library; all higher-level language bindings (Python, Swift, Android/JNI) are built on top of it.

For the C++ wrapper built on top of this API, see [7.1](#7.1). For Python-specific usage, see [4](#4).

---

## Overview

The C API uses an opaque integer handle system. `moonshine_load_transcriber_from_files` or `moonshine_load_transcriber_from_memory` returns a `int32_t` handle that identifies a `Transcriber` instance stored inside the library. Every subsequent call takes that handle as its first argument. Streams follow the same pattern: `moonshine_create_stream` returns a stream handle, and all stream operations take both the transcriber handle and the stream handle.

**Handle lifecycle diagram:**

```mermaid
flowchart LR
    A["moonshine_load_transcriber_from_files\nor\nmoonshine_load_transcriber_from_memory"] --> B["transcriber_handle (int32_t)"]
    B --> C["moonshine_create_stream"]
    C --> D["stream_handle (int32_t)"]
    D --> E["moonshine_start_stream"]
    E --> F["moonshine_transcribe_add_audio_to_stream (loop)"]
    F --> G["moonshine_transcribe_stream (loop)"]
    G --> H["moonshine_stop_stream"]
    H --> I["moonshine_free_stream"]
    B --> J["moonshine_transcribe_without_streaming\n(batch, no stream needed)"]
    B --> K["moonshine_free_transcriber"]
```

Sources: [core/moonshine-c-api.h:36-68](), [core/moonshine-c-api.cpp:137-378]()

---

## Constants

### Version

| Macro | Value | Meaning |
|---|---|---|
| `MOONSHINE_HEADER_VERSION` | `20000` | Version encoded as `MAJOR*10000 + MINOR*100 + PATCH`. Pass this to every loader call. |

### Model Architecture Constants

| Macro | Value | Description |
|---|---|---|
| `MOONSHINE_MODEL_ARCH_TINY` | `0` | Non-streaming Tiny model |
| `MOONSHINE_MODEL_ARCH_BASE` | `1` | Non-streaming Base model |
| `MOONSHINE_MODEL_ARCH_TINY_STREAMING` | `2` | Streaming Tiny model |
| `MOONSHINE_MODEL_ARCH_BASE_STREAMING` | `3` | Streaming Base model |
| `MOONSHINE_MODEL_ARCH_SMALL_STREAMING` | `4` | Streaming Small model |
| `MOONSHINE_MODEL_ARCH_MEDIUM_STREAMING` | `5` | Streaming Medium model |

### Error Codes

| Macro | Value | Meaning |
|---|---|---|
| `MOONSHINE_ERROR_NONE` | `0` | Success |
| `MOONSHINE_ERROR_UNKNOWN` | `-1` | Unspecified internal error |
| `MOONSHINE_ERROR_INVALID_HANDLE` | `-2` | Handle not found in the internal map |
| `MOONSHINE_ERROR_INVALID_ARGUMENT` | `-3` | A required argument was null or invalid |

Loading functions return a non-negative handle on success or a negative error code on failure. All other functions return `MOONSHINE_ERROR_NONE` (0) on success.

### Flags

| Macro | Value | Meaning |
|---|---|---|
| `MOONSHINE_FLAG_FORCE_UPDATE` | `1 << 0` | Force `moonshine_transcribe_stream` to run inference even if the minimum `transcription_interval` has not elapsed |

Sources: [core/moonshine-c-api.h:88-113]()

---

## Data Structures

### `transcriber_option_t`

A key-value pair used to configure a transcriber at creation time. Values are always passed as C strings, regardless of the underlying type.

```c
struct transcriber_option_t {
  const char *name;
  const char *value;
};
```

The full set of recognized option keys is documented in the [Transcriber Options](#transcriber-options) section below.

Sources: [core/moonshine-c-api.h:121-124]()

---

### `transcript_line_t`

Represents one "line" of a transcript — a phrase or sentence bounded by silence. Returned as part of `transcript_t`.

| Field | Type | Description |
|---|---|---|
| `text` | `const char *` | UTF-8 transcription. `nullptr` if `skip_transcription` option is set. |
| `audio_data` | `const float *` | 16 kHz mono float PCM for this phrase, range `[-1.0, 1.0]`. `nullptr` if `return_audio_data` is false. |
| `audio_data_count` | `size_t` | Number of samples in `audio_data`. |
| `start_time` | `float` | Seconds from the start of the stream or array. |
| `duration` | `float` | Duration of this phrase in seconds. |
| `id` | `uint64_t` | Stable 64-bit random identifier for the line. Unique within a session. |
| `is_complete` | `int8_t` | Non-zero once VAD detects the speaker has finished this phrase. |
| `is_updated` | `int8_t` | Set to 1 if this line was updated in the most recent `moonshine_transcribe_stream` call. Cleared on the next call. |
| `is_new` | `int8_t` | Set to 1 if this line was newly added in the most recent call. |
| `has_text_changed` | `int8_t` | Set to 1 if `text` differs from the previous call's value. |
| `has_speaker_id` | `int8_t` | Non-zero once speaker identification has completed for this line. |
| `speaker_id` | `uint64_t` | Stable random ID identifying the estimated speaker. |
| `speaker_index` | `uint32_t` | Zero-based order in which this speaker first appeared in the current transcript. |
| `last_transcription_latency_ms` | `uint32_t` | Milliseconds taken by the most recent inference call for this line. |

**Streaming guarantees:**
- Lines are only added, never removed.
- Only the last line may have `is_complete == 0`.
- Updated lines (those with `is_updated == 1`) always appear consecutively at the end of the array.
- Once `is_complete` is set, the line will not be updated again.

Sources: [core/moonshine-c-api.h:127-202]()

---

### `transcript_t`

The top-level structure returned by all transcription calls.

| Field | Type | Description |
|---|---|---|
| `lines` | `struct transcript_line_t *` | Pointer to the array of lines. Owned by the transcriber. |
| `line_count` | `uint64_t` | Number of entries in `lines`. |

**Memory ownership:** All data reachable from `transcript_t` (including strings and audio arrays) is owned by the transcriber. It remains valid until the next call to the same transcriber or until `moonshine_free_transcriber` is called. Do not free this pointer.

Sources: [core/moonshine-c-api.h:204-208](), [core/transcriber.cpp:759-786]()

---

## Transcriber Functions

### `moonshine_get_version`

```c
int32_t moonshine_get_version(void);
```

Returns the version of the loaded library as an integer. May differ from `MOONSHINE_HEADER_VERSION` if a shared library newer than the header is loaded.

---

### `moonshine_error_to_string`

```c
const char *moonshine_error_to_string(int32_t error);
```

Converts an error code to a human-readable string. Returns `"Success"`, `"Invalid handle"`, `"Invalid argument"`, or `"Unknown error"`.

---

### `moonshine_transcript_to_string`

```c
const char *moonshine_transcript_to_string(const struct transcript_t *transcript);
```

Returns a debug string representation of a transcript. The returned pointer is a pointer to a static string inside the library and is overwritten by the next call to this function.

---

### `moonshine_load_transcriber_from_files`

```c
int32_t moonshine_load_transcriber_from_files(
    const char *path,
    uint32_t model_arch,
    const struct transcriber_option_t *options,
    uint64_t options_count,
    int32_t moonshine_version);
```

Loads a transcriber from model files on disk. Returns a non-negative transcriber handle on success, or a negative error code on failure.

| Parameter | Type | Description |
|---|---|---|
| `path` | `const char *` | Path to the model directory. Must contain `encoder_model.ort`, `decoder_model_merged.ort` (non-streaming) or `frontend.onnx`, `encoder.onnx`, `adapter.onnx`, `decoder.onnx`, `streaming_config.json` (streaming), plus `tokenizer.bin`. |
| `model_arch` | `uint32_t` | One of the `MOONSHINE_MODEL_ARCH_*` constants. |
| `options` | `const struct transcriber_option_t *` | Array of option key-value pairs, or `NULL`. |
| `options_count` | `uint64_t` | Length of the `options` array. |
| `moonshine_version` | `int32_t` | Pass `MOONSHINE_HEADER_VERSION` for forward compatibility. |

Sources: [core/moonshine-c-api.h:262-265](), [core/moonshine-c-api.cpp:159-186]()

---

### `moonshine_load_transcriber_from_memory`

```c
int32_t moonshine_load_transcriber_from_memory(
    const uint8_t *encoder_model_data,
    size_t encoder_model_data_size,
    const uint8_t *decoder_model_data,
    size_t decoder_model_data_size,
    const uint8_t *tokenizer_data,
    size_t tokenizer_data_size,
    uint32_t model_arch,
    const struct transcriber_option_t *options,
    uint64_t options_count,
    int32_t moonshine_version);
```

Same as `moonshine_load_transcriber_from_files`, but accepts in-memory buffers instead of file paths. The caller retains ownership of all buffers; the library copies what it needs during initialization. **Note:** Only non-streaming model architectures (`MOONSHINE_MODEL_ARCH_TINY`, `MOONSHINE_MODEL_ARCH_BASE`) are supported when loading from memory.

Sources: [core/moonshine-c-api.h:272-277](), [core/moonshine-c-api.cpp:188-230]()

---

### `moonshine_free_transcriber`

```c
void moonshine_free_transcriber(int32_t transcriber_handle);
```

Releases all resources held by the transcriber, including any associated streams. The handle must not be used after this call. A future `moonshine_load_transcriber_*` call may reuse the same handle integer value.

Sources: [core/moonshine-c-api.h:282](), [core/moonshine-c-api.cpp:232-238]()

---

### `moonshine_transcribe_without_streaming`

```c
int32_t moonshine_transcribe_without_streaming(
    int32_t transcriber_handle,
    float *audio_data,
    uint64_t audio_length,
    int32_t sample_rate,
    uint32_t flags,
    struct transcript_t **out_transcript);
```

Processes a complete audio buffer and returns a fully finalized transcript. All lines in the result have `is_complete == 1`. Use this when you have all audio available at once (e.g., a WAV file). For real-time microphone input, use the streaming API.

| Parameter | Description |
|---|---|
| `audio_data` | Float PCM samples, range `[-1.0, 1.0]`. |
| `audio_length` | Number of samples. |
| `sample_rate` | Sample rate in Hz. The library resamples internally to 16,000 Hz. |
| `flags` | Reserved; pass `0`. |
| `out_transcript` | Written with a pointer to the result. Valid until the next call on this transcriber. |

Sources: [core/moonshine-c-api.h:317-319](), [core/moonshine-c-api.cpp:240-261]()

---

## Stream Functions

Streaming allows incremental transcription of audio arriving in real time. A single transcriber can have multiple independent streams.

**Streaming workflow diagram:**

```mermaid
sequenceDiagram
    participant C as "Caller"
    participant API as "moonshine-c-api"
    participant T as "Transcriber (C++)"

    C->>API: "moonshine_create_stream(transcriber_handle, 0)"
    API->>T: "create_stream()"
    T-->>API: "stream_id (int32_t)"
    API-->>C: "stream_handle"

    C->>API: "moonshine_start_stream(transcriber_handle, stream_handle)"
    API->>T: "start_stream(stream_id)"

    loop "audio chunks from mic"
        C->>API: "moonshine_transcribe_add_audio_to_stream(...)"
        API->>T: "add_audio_to_stream(...)"
        C->>API: "moonshine_transcribe_stream(..., &out_transcript)"
        API->>T: "transcribe_stream(...)"
        T-->>API: "transcript_t *"
        API-->>C: "MOONSHINE_ERROR_NONE"
    end

    C->>API: "moonshine_stop_stream(transcriber_handle, stream_handle)"
    API->>T: "stop_stream(stream_id)"
    C->>API: "moonshine_transcribe_stream(...) [final flush]"
    C->>API: "moonshine_free_stream(transcriber_handle, stream_handle)"
    API->>T: "free_stream(stream_id)"
```

Sources: [core/moonshine-c-api.h:321-441](), [core/moonshine-c-api.cpp:263-378]()

---

### `moonshine_create_stream`

```c
int32_t moonshine_create_stream(int32_t transcriber_handle, uint32_t flags);
```

Allocates a new stream associated with the given transcriber. Returns a non-negative stream handle on success, or a negative error code on failure. The `flags` parameter is reserved; pass `0`.

---

### `moonshine_free_stream`

```c
int32_t moonshine_free_stream(int32_t transcriber_handle, int32_t stream_handle);
```

Releases all resources for the stream. The stream handle must not be used after this call.

---

### `moonshine_start_stream`

```c
int32_t moonshine_start_stream(int32_t transcriber_handle, int32_t stream_handle);
```

Activates the stream and resets its internal state, including the transcript. Call this before feeding audio. Also call it after any audio discontinuity (e.g., mute/unmute) to restart cleanly.

---

### `moonshine_stop_stream`

```c
int32_t moonshine_stop_stream(int32_t transcriber_handle, int32_t stream_handle);
```

Deactivates the stream. After stopping, call `moonshine_transcribe_stream` one final time with `MOONSHINE_FLAG_FORCE_UPDATE` to flush any remaining audio. All lines in the final transcript will have `is_complete == 1`.

---

### `moonshine_transcribe_add_audio_to_stream`

```c
int32_t moonshine_transcribe_add_audio_to_stream(
    int32_t transcriber_handle,
    int32_t stream_handle,
    const float *new_audio_data,
    uint64_t audio_length,
    int32_t sample_rate,
    uint32_t flags);
```

Appends new audio samples to the stream's internal buffer. Audio is resampled to 16,000 Hz if `sample_rate` differs. This function does not trigger transcription; call `moonshine_transcribe_stream` separately. The `flags` parameter is reserved; pass `0`.

---

### `moonshine_transcribe_stream`

```c
int32_t moonshine_transcribe_stream(
    int32_t transcriber_handle,
    int32_t stream_handle,
    uint32_t flags,
    struct transcript_t **out_transcript);
```

Runs VAD and transcription on any buffered audio and updates `out_transcript`. The library throttles inference by `transcription_interval`; if not enough time has elapsed, it returns the cached transcript with update flags cleared. Pass `MOONSHINE_FLAG_FORCE_UPDATE` to bypass this throttle.

`out_transcript` points into library-owned memory; it is valid until the next call on this transcriber.

Sources: [core/moonshine-c-api.cpp:360-378](), [core/transcriber.cpp:304-362]()

---

## Intent Recognizer Functions

The intent recognizer uses a Gemma-based embedding model to match spoken utterances to registered trigger phrases by cosine similarity. For more on the internal engine, see [9.4](#9.4).

**Intent recognizer API structure:**

```mermaid
flowchart LR
    A["moonshine_create_intent_recognizer\n(model_path, model_arch, model_variant, threshold)"] --> B["intent_recognizer_handle (int32_t)"]
    B --> C["moonshine_register_intent\n(handle, trigger_phrase, callback, user_data)"]
    B --> D["moonshine_process_utterance\n(handle, utterance)"]
    D --> E{"similarity >= threshold?"}
    E -- "yes" --> F["moonshine_intent_callback\n(user_data, trigger_phrase, utterance, similarity)"]
    E -- "no" --> G["no callback"]
    B --> H["moonshine_unregister_intent"]
    B --> I["moonshine_clear_intents"]
    B --> J["moonshine_free_intent_recognizer"]
```

Sources: [core/moonshine-c-api.h:441-570](), [core/moonshine-c-api.cpp:422-609]()

---

### `moonshine_create_intent_recognizer`

```c
int32_t moonshine_create_intent_recognizer(
    const char *model_path,
    uint32_t model_arch,
    const char *model_variant,
    float threshold);
```

| Parameter | Description |
|---|---|
| `model_path` | Path to the embedding model directory. |
| `model_arch` | Embedding model architecture (see [8.4](#8.4)). |
| `model_variant` | Quantization variant string, e.g. `"q4"`, `"q4f16"`, `"q8"`, `"fp16"`, `"fp32"`. Defaults to `"q4"` if `NULL`. |
| `threshold` | Cosine similarity threshold `[0.0, 1.0]`. Intents are triggered when similarity exceeds this value. |

Returns a non-negative handle on success, or a negative error code on failure.

---

### `moonshine_free_intent_recognizer`

```c
void moonshine_free_intent_recognizer(int32_t intent_recognizer_handle);
```

Frees the intent recognizer and all registered intents.

---

### `moonshine_register_intent`

```c
int32_t moonshine_register_intent(
    int32_t intent_recognizer_handle,
    const char *trigger_phrase,
    moonshine_intent_callback callback,
    void *user_data);
```

Registers a trigger phrase. When `moonshine_process_utterance` matches this phrase, `callback` is invoked:

```c
typedef void (*moonshine_intent_callback)(
    void *user_data,
    const char *trigger_phrase,
    const char *utterance,
    float similarity);
```

The `trigger_phrase` string is copied internally; the pointer need not remain valid after this call returns.

---

### `moonshine_unregister_intent`

```c
int32_t moonshine_unregister_intent(
    int32_t intent_recognizer_handle,
    const char *trigger_phrase);
```

Removes a previously registered intent. Returns `MOONSHINE_ERROR_INVALID_ARGUMENT` if the phrase is not found.

---

### `moonshine_process_utterance`

```c
int32_t moonshine_process_utterance(
    int32_t intent_recognizer_handle,
    const char *utterance);
```

Embeds `utterance` and compares it against all registered trigger phrases. Returns `1` if any callback was fired, `0` if no intent matched, or a negative error code on failure.

---

### `moonshine_set_intent_threshold` / `moonshine_get_intent_threshold`

```c
int32_t moonshine_set_intent_threshold(int32_t intent_recognizer_handle, float threshold);
float   moonshine_get_intent_threshold(int32_t intent_recognizer_handle);
```

Get and set the similarity threshold at runtime. `moonshine_get_intent_threshold` returns `-1.0f` if the handle is invalid.

---

### `moonshine_get_intent_count`

```c
int32_t moonshine_get_intent_count(int32_t intent_recognizer_handle);
```

Returns the number of currently registered intents, or `MOONSHINE_ERROR_INVALID_HANDLE`.

---

### `moonshine_clear_intents`

```c
int32_t moonshine_clear_intents(int32_t intent_recognizer_handle);
```

Removes all registered intents and their callbacks.

Sources: [core/moonshine-c-api.cpp:455-609]()

---

## Transcriber Options

Options are passed as an array of `transcriber_option_t` name-value pairs at transcriber creation time. All values are strings; the library parses them internally.

| Name | Default | Type | Description |
|---|---|---|---|
| `skip_transcription` | `false` | bool | Disable model inference. VAD still runs; `text` will be `NULL` on all lines. |
| `transcription_interval` | `0.5` | float (seconds) | Minimum time between transcription runs in streaming mode. |
| `vad_threshold` | `0.5` | float | VAD confidence threshold. Set to `0.0` to treat all audio as speech. |
| `vad_window_duration` | `0.5` | float (seconds) | Duration of the VAD analysis window. |
| `vad_hop_size` | `512` | int | VAD hop size in samples. |
| `vad_look_behind_sample_count` | `8192` | size_t | Number of samples the VAD looks behind a detected speech onset. |
| `vad_max_segment_duration` | `15.0` | float (seconds) | Maximum duration of a single speech segment before it is forcibly cut. |
| `max_tokens_per_second` | `6.5` | float | Cap on decoder tokens per second of audio, used to limit maximum output length. |
| `identify_speakers` | `true` | bool | Enable speaker diarization. |
| `speaker_id_cluster_threshold` | `0.6` | float | Cosine distance threshold for the online speaker clustering algorithm. |
| `return_audio_data` | `true` | bool | Whether to populate `audio_data` / `audio_data_count` on each line. |
| `save_input_wav_path` | `""` | string | Directory path; if non-empty, input audio is saved to WAV files for debugging. |
| `log_api_calls` | `false` | bool | Log every C API call to stderr. |
| `log_ort_run` | `false` | bool | Log every ONNX Runtime inference call. |
| `log_output_text` | `false` | bool | Log transcribed text to stderr after each inference. |

Sources: [core/moonshine-c-api.cpp:74-115](), [core/transcriber.h:86-114]()

---

## Memory Ownership

All data reachable through a `transcript_t *` pointer (including the `lines` array, each `text` string, and each `audio_data` array) is owned by the transcriber. It is valid only until:

- The next call to **any** function on the same transcriber handle, or
- `moonshine_free_transcriber` is called.

Do not `free()` any pointer obtained from `transcript_t`. If you need data to outlive the next API call, copy it before making the next call.

Sources: [core/moonshine-c-api.h:127-166](), [core/transcriber.cpp:759-786]()

---

## Thread Safety

All C API functions are thread-safe. Internally, `transcriber_map` is protected by `transcriber_map_mutex`, and each `Transcriber` serializes model inference with per-model mutexes. Multiple concurrent callers on different transcriber handles proceed without blocking each other. Concurrent calls on the **same** transcriber handle will serialize at the inference step.

Sources: [core/moonshine-c-api.h:63-68](), [core/moonshine-c-api.cpp:117-133](), [core/transcriber.h:116-148]()

---

## Internal Architecture

The following diagram maps the public C API functions to the internal C++ classes they delegate to:

```mermaid
flowchart TD
    subgraph "moonshine-c-api.cpp"
        LF["moonshine_load_transcriber_from_files"]
        LM["moonshine_load_transcriber_from_memory"]
        FT["moonshine_free_transcriber"]
        TWS["moonshine_transcribe_without_streaming"]
        CS["moonshine_create_stream"]
        SS["moonshine_start_stream"]
        STS["moonshine_stop_stream"]
        AAS["moonshine_transcribe_add_audio_to_stream"]
        TS["moonshine_transcribe_stream"]
        FS["moonshine_free_stream"]
        CIR["moonshine_create_intent_recognizer"]
        RI["moonshine_register_intent"]
        PU["moonshine_process_utterance"]
    end

    subgraph "transcriber_map (std::map int32_t -> Transcriber*)"
        TM["transcriber_map"]
    end

    subgraph "Transcriber (transcriber.h)"
        TR["Transcriber"]
        TRWS["transcribe_without_streaming()"]
        TRCS["create_stream()"]
        TRSS["start_stream()"]
        TRSTS["stop_stream()"]
        TRAAS["add_audio_to_stream()"]
        TRTS["transcribe_stream()"]
        TRFS["free_stream()"]
    end

    subgraph "intent_recognizer_map"
        IRM["intent_recognizer_map"]
    end

    subgraph "IntentRecognizer (intent-recognizer.h)"
        IR["IntentRecognizer"]
        IRRI["register_intent()"]
        IRPU["process_utterance()"]
    end

    LF --> TM
    LM --> TM
    FT --> TM
    TWS --> TM --> TR --> TRWS
    CS --> TM --> TR --> TRCS
    SS --> TM --> TR --> TRSS
    STS --> TM --> TR --> TRSTS
    AAS --> TM --> TR --> TRAAS
    TS --> TM --> TR --> TRTS
    FS --> TM --> TR --> TRFS
    CIR --> IRM
    RI --> IRM --> IR --> IRRI
    PU --> IRM --> IR --> IRPU
```

Sources: [core/moonshine-c-api.cpp:70-135](), [core/moonshine-c-api.cpp:382-420](), [core/transcriber.h:116-189]()

---

# Page: Model Variants

# Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/README.md](python/README.md)
- [python/src/moonshine_voice/__init__.py](python/src/moonshine_voice/__init__.py)
- [python/src/moonshine_voice/download.py](python/src/moonshine_voice/download.py)
- [python/src/moonshine_voice/requirements.txt](python/src/moonshine_voice/requirements.txt)
- [scripts/run-benchmarks.py](scripts/run-benchmarks.py)

</details>



This page documents the available Moonshine model variants, their characteristics, parameter sizes, language support, and performance metrics. Model variants are differentiated by size class (`tiny` or `base`) and target language. For detailed documentation on using these models with different backends, see [Backends and Deployment](#4). For implementation details of the underlying architecture, see [Model Architecture](#7).

## Model Family Structure

Moonshine provides nine distinct model variants across eight languages, organized into two size classes:

```mermaid
graph TB
    subgraph "Moonshine Model Family"
        direction TB
        
        subgraph "Tiny Models - 27M Parameters"
            TINY["moonshine/tiny<br/>English<br/>Token Rate: 6"]
            TINY_AR["moonshine/tiny-ar<br/>Arabic<br/>Token Rate: 13"]
            TINY_ZH["moonshine/tiny-zh<br/>Chinese<br/>Token Rate: 13"]
            TINY_JA["moonshine/tiny-ja<br/>Japanese<br/>Token Rate: 13"]
            TINY_KO["moonshine/tiny-ko<br/>Korean<br/>Token Rate: 13"]
            TINY_UK["moonshine/tiny-uk<br/>Ukrainian<br/>Token Rate: 8"]
            TINY_VI["moonshine/tiny-vi<br/>Vietnamese<br/>Token Rate: 13"]
        end
        
        subgraph "Base Models - 62M Parameters"
            BASE["moonshine/base<br/>English<br/>Token Rate: 6"]
            BASE_ES["moonshine/base-es<br/>Spanish<br/>Token Rate: 6"]
        end
    end
    
    FLAVOR_DICT["_MOONSHINE_FLAVORS<br/>moonshine-onnx/src/model.py"]
    
    TINY -.-> FLAVOR_DICT
    TINY_AR -.-> FLAVOR_DICT
    TINY_ZH -.-> FLAVOR_DICT
    TINY_JA -.-> FLAVOR_DICT
    TINY_KO -.-> FLAVOR_DICT
    TINY_UK -.-> FLAVOR_DICT
    TINY_VI -.-> FLAVOR_DICT
    BASE -.-> FLAVOR_DICT
    BASE_ES -.-> FLAVOR_DICT
```

**Sources:** [README.md:15-32](), [moonshine-onnx/src/model.py:1-11]()

## Model Naming and Registry

Model variants are identified by a consistent naming scheme: `moonshine/<size>[-<language_tag>]`. The English models omit the language tag. All model names and their associated metadata are registered in the `_MOONSHINE_FLAVORS` dictionary:

```mermaid
graph LR
    subgraph "Model Name Resolution"
        INPUT["Model Name Input<br/>'moonshine/tiny-ko' or 'tiny-ko'"]
        SPLIT["Split on '/'<br/>model.py:45"]
        LOOKUP["_MOONSHINE_FLAVORS Lookup<br/>model.py:1-11"]
        METADATA["Model Metadata<br/>language, token_rate"]
        
        INPUT --> SPLIT
        SPLIT --> LOOKUP
        LOOKUP --> METADATA
    end
    
    subgraph "Metadata Structure"
        DICT["Dictionary Entry"]
        LANG["'language': 'Korean'"]
        RATE["'token_rate': 13"]
        
        DICT --> LANG
        DICT --> RATE
    end
    
    METADATA --> DICT
```

The model name can be specified with or without the `moonshine/` prefix. The code normalizes this by splitting on `/` and taking the last component at [moonshine-onnx/src/model.py:45]().

**Sources:** [moonshine-onnx/src/model.py:1-11](), [moonshine-onnx/src/model.py:38-76]()

## Size Variants

### Tiny Models (27M Parameters)

Tiny models contain approximately 27 million parameters (~190MB unquantized) and use a 6-layer encoder architecture. These models are optimized for resource-constrained environments and real-time applications.

**Architecture Configuration:**
- Encoder layers: 6
- Key-value heads: 8
- Head dimension: 36

Configuration is determined at [moonshine-onnx/src/model.py:67-70]().

### Base Models (62M Parameters)

Base models contain approximately 62 million parameters (~400MB unquantized) and use an 8-layer encoder architecture. These models provide improved accuracy at the cost of increased computational requirements.

**Architecture Configuration:**
- Encoder layers: 8
- Key-value heads: 8
- Head dimension: 52

Configuration is determined at [moonshine-onnx/src/model.py:71-74]().

**Sources:** [README.md:13](), [moonshine-onnx/src/model.py:67-76]()

## Language Coverage

Moonshine currently supports eight languages across nine model variants:

| Language   | IETF Tag | Tiny Variant      | Base Variant      | Token Rate |
|------------|----------|-------------------|-------------------|------------|
| Arabic     | `ar`     | `moonshine/tiny-ar` | —                 | 13         |
| Chinese    | `zh`     | `moonshine/tiny-zh` | —                 | 13         |
| English    | —        | `moonshine/tiny`    | `moonshine/base`  | 6          |
| Japanese   | `ja`     | `moonshine/tiny-ja` | —                 | 13         |
| Korean     | `ko`     | `moonshine/tiny-ko` | —                 | 13         |
| Spanish    | `es`     | —                   | `moonshine/base-es` | 6        |
| Ukrainian  | `uk`     | `moonshine/tiny-uk` | —                 | 8          |
| Vietnamese | `vi`     | `moonshine/tiny-vi` | —                 | 13         |

The `get_supported_languages()` function at [moonshine-onnx/src/model.py:14-20]() provides programmatic access to this mapping, organizing models by language.

**Sources:** [README.md:15-32](), [moonshine-onnx/src/model.py:1-11](), [moonshine-onnx/src/model.py:14-20]()

## Token Rate Specifications

Token rate determines the expected number of tokens generated per second of audio, which directly impacts the maximum generation length calculation at [moonshine-onnx/src/model.py:87](). This varies by language and writing system:

```mermaid
graph TD
    subgraph "Token Rate by Writing System"
        RATE_6["Token Rate: 6<br/>English, Spanish"]
        RATE_8["Token Rate: 8<br/>Ukrainian"]
        RATE_13["Token Rate: 13<br/>Arabic, Chinese, Japanese,<br/>Korean, Vietnamese"]
    end
    
    subgraph "Max Length Calculation"
        AUDIO["Audio Duration<br/>audio.shape[-1] / 16000"]
        MULTIPLY["Multiply by token_rate<br/>model.py:87"]
        MAX_LEN["max_len for Generation"]
        
        AUDIO --> MULTIPLY
        MULTIPLY --> MAX_LEN
    end
    
    RATE_6 -.-> MULTIPLY
    RATE_8 -.-> MULTIPLY
    RATE_13 -.-> MULTIPLY
```

Lower token rates (6) are more efficient for generation, as fewer tokens are needed to represent the same amount of audio content. Languages with character-based writing systems typically require higher token rates (13).

**Sources:** [moonshine-onnx/src/model.py:1-11](), [moonshine-onnx/src/model.py:84-87]()

## Performance Characteristics

### Accuracy Metrics

Performance is measured using Word Error Rate (WER) for alphabetic languages and Character Error Rate (CER) for character-based languages:

| Model              | Arabic (CER) | English (WER) | Chinese (CER) | Japanese (CER) | Korean (CER) | Ukrainian (WER) | Vietnamese (WER) |
|-------------------|--------------|---------------|---------------|----------------|--------------|-----------------|------------------|
| moonshine/tiny    | —            | 12.66         | —             | —              | —            | —               | —                |
| moonshine/tiny-ar | 24.76        | —             | —             | —              | —            | —               | —                |
| moonshine/tiny-zh | —            | —             | 32.77         | —              | —            | —               | —                |
| moonshine/tiny-ja | —            | —             | —             | 15.69          | —            | —               | —                |
| moonshine/tiny-ko | —            | —             | —             | —              | 9.85         | —               | —                |
| moonshine/tiny-uk | —            | —             | —             | —              | —            | 19.70           | —                |
| moonshine/tiny-vi | —            | —             | —             | —              | —            | —               | 15.92            |
| moonshine/base    | —            | 10.07         | —             | —              | —            | —               | —                |

### Whisper Comparison

Moonshine tiny models (27M parameters) achieve competitive accuracy with Whisper Tiny (39M) and Base (74M) models, while Moonshine base models match or exceed Whisper Base performance. For non-English languages, Moonshine tiny variants significantly outperform Whisper Small (244M) and Medium (769M) models that are 9x and 28x larger respectively.

**Processing Speed:** All Moonshine variants process audio 5x-15x faster than comparable Whisper models due to variable-length processing. Unlike Whisper's fixed 30-second chunks, Moonshine's compute scales with actual audio duration.

**Sources:** [README.md:9-32]()

## Model Selection Guide

### Choose Tiny When:
- Deploying to resource-constrained devices (Raspberry Pi, mobile)
- Real-time processing is critical
- Non-English language support is needed (most languages only available in tiny)
- Model size must be minimized (190MB vs 400MB)

### Choose Base When:
- Accuracy is prioritized over size
- Sufficient compute resources are available
- English or Spanish transcription is required
- Lower error rates justify the 2x parameter increase

### Architecture Detection

The `MoonshineOnnxModel` constructor automatically determines architecture parameters based on the model name at [moonshine-onnx/src/model.py:67-76]():

- If `"tiny"` appears in model name → 6 layers, 8 KV heads, 36 head dimension
- If `"base"` appears in model name → 8 layers, 8 KV heads, 52 head dimension
- Otherwise → raises `ValueError`

**Sources:** [README.md:9-32](), [moonshine-onnx/src/model.py:67-76]()

## Backend Support Matrix

| Model            | Transformers | ONNX Runtime | Keras (deprecated) |
|------------------|--------------|--------------|---------------------|
| tiny             | ✅           | ✅           | ✅                  |
| tiny-ar          | ✅           | ✅           | ❌                  |
| tiny-zh          | ✅           | ✅           | ❌                  |
| tiny-ja          | ✅           | ✅           | ❌                  |
| tiny-ko          | ✅           | ✅           | ❌                  |
| tiny-uk          | ✅           | ✅           | ❌                  |
| tiny-vi          | ✅           | ✅           | ❌                  |
| base             | ✅           | ✅           | ✅                  |
| base-es          | ✅           | ✅           | ❌                  |

The Keras backend is deprecated and only supports English models. For production deployments, use ONNX Runtime (see [ONNX Runtime Backend](#4.2)). For experimentation and model evaluation, use the Transformers backend (see [Transformers Backend](#4.1)).

**Sources:** [README.md:34-49]()

---

# Page: Streaming Models

# Streaming Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [core/moonshine-streaming-model.cpp](core/moonshine-streaming-model.cpp)
- [core/moonshine-streaming-model.h](core/moonshine-streaming-model.h)
- [images/lang-chart.png](images/lang-chart.png)
- [scripts/quantize-streaming-model.sh](scripts/quantize-streaming-model.sh)

</details>



This page explains how streaming models work within Moonshine Voice: their ONNX session decomposition, the `MoonshineStreamingState` buffer design, KV caching, speculative decoding, and the `streaming_config.json` format. For a comparison with the non-streaming (batch) architecture, see [Non-Streaming Models](#8.2). For a deeper internal dive into the C++ implementation, see [Streaming Model Architecture](#9.2). For an overview of all model variants including size and language options, see [Model Variants](#8).

---

## Why Streaming Models Enable Lower Latency

Whisper-style models have two fundamental latency problems for live speech:

1. **Fixed 30-second input window.** Zero-padding is used to fill unused time, wasting encoder compute proportional to the gap between actual speech length and 30 seconds.
2. **No caching.** When a model is called repeatedly as audio arrives (to show live transcription updates), every call recomputes everything from scratch.

Moonshine streaming models address both:

- **Flexible input.** The encoder only processes audio that actually exists—no zero-padding.
- **Incremental frontend.** Raw audio is processed chunk-by-chunk through a stateful frontend. Only newly-arrived features are re-encoded; the encoder uses a sliding left-context window rather than reprocessing the full utterance.
- **KV caching.** The decoder's self-attention and cross-attention key-value pairs are cached across decode calls. The cross-attention KV is recomputed only when new encoder frames arrive.
- **Speculative decoding.** The previous transcription result is used as a speculative hypothesis that the new decode can verify and reuse, skipping redundant token generation.

The result is dramatically lower latency compared to both Whisper and Moonshine's own non-streaming models:

| Model | WER | Parameters | MacBook Pro | Linux x86 | Raspberry Pi 5 |
|---|---|---|---|---|---|
| Moonshine Medium Streaming | 6.65% | 245M | 107ms | 269ms | 802ms |
| Whisper Large v3 | 7.44% | 1.5B | 11,286ms | 16,919ms | N/A |
| Moonshine Small Streaming | 7.84% | 123M | 73ms | 165ms | 527ms |
| Whisper Small | 8.59% | 244M | 1,940ms | 3,425ms | 10,397ms |
| Moonshine Tiny Streaming | 12.00% | 34M | 34ms | 69ms | 237ms |
| Whisper Tiny | 12.81% | 39M | 277ms | 1,141ms | 5,863ms |

Sources: [README.md:101-110]()

---

## Five ONNX Sessions

A streaming model is not a single ONNX graph. It is decomposed into five separate `OrtSession` instances that are called in a specific sequence during inference. This decomposition is what makes incremental processing and caching possible.

**Figure: Five ORT Sessions in MoonshineStreamingModel**

```mermaid
graph TD
    AudioChunk["Raw audio chunk (float[])"]
    FE["frontend_session\n(frontend.ort)"]
    Feat["Accumulated features\n[T, encoder_dim]"]
    ENC["encoder_session\n(encoder.ort)"]
    Encoded["Encoded frames\n[T, encoder_dim]"]
    ADP["adapter_session\n(adapter.ort)"]
    Mem["Memory buffer\n[T, decoder_dim]"]
    CKV["cross_kv_session\n(cross_kv.ort)"]
    KVCross["k_cross, v_cross\n[depth, 1, nheads, cross_len, head_dim]"]
    DEC["decoder_kv_session\n(decoder_kv.ort)"]
    Logits["Logits → token IDs → text"]

    AudioChunk --> FE
    FE --> Feat
    Feat --> ENC
    ENC --> Encoded
    Encoded --> ADP
    ADP --> Mem
    Mem --> CKV
    CKV --> KVCross
    KVCross --> DEC
    DEC --> Logits
```

Sources: [core/moonshine-streaming-model.h:71-102](), [core/moonshine-streaming-model.cpp:220-283]()

| Session field | File loaded | Role |
|---|---|---|
| `frontend_session` | `frontend.ort` | Converts raw 16kHz audio samples into feature frames, maintaining a small conv state between calls |
| `encoder_session` | `encoder.ort` | Transformer encoder over a sliding window of accumulated features |
| `adapter_session` | `adapter.ort` | Projects encoder output into decoder dimension; produces the `memory` buffer |
| `cross_kv_session` | `cross_kv.ort` | Precomputes cross-attention K/V pairs from `memory`; called once per new encoder batch |
| `decoder_kv_session` | `decoder_kv.ort` | Autoregressive decoder that accepts precomputed cross K/V, returns logits and updated self-attention KV cache |

Sources: [core/moonshine-streaming-model.h:78-85](), [core/moonshine-streaming-model.cpp:246-276]()

---

## MoonshineStreamingState

Each audio stream (i.e., each `Stream` in the transcriber pipeline) maintains its own `MoonshineStreamingState` instance, created via `MoonshineStreamingModel::create_state()`. The `MoonshineStreamingModel` itself holds no mutable per-stream state; all mutable buffers live in `MoonshineStreamingState`.

**Figure: MoonshineStreamingState Buffer Groups**

```mermaid
graph LR
    subgraph "Frontend state"
        sb["sample_buffer [79]"]
        sl["sample_len"]
        c1["conv1_buffer [d_model_frontend × 4]"]
        c2["conv2_buffer [c1 × 4]"]
        fc["frame_count"]
    end

    subgraph "Encoder pipeline"
        af["accumulated_features [T × encoder_dim]"]
        afc["accumulated_feature_count"]
        efe["encoder_frames_emitted"]
        apo["adapter_pos_offset"]
        mem["memory [T × decoder_dim]"]
        ml["memory_len"]
    end

    subgraph "Decoder KV cache"
        ks["k_self [depth, 1, nheads, cache_len, head_dim]"]
        vs["v_self [depth, 1, nheads, cache_len, head_dim]"]
        csl["cache_seq_len"]
        kc["k_cross [depth, 1, nheads, cross_len, head_dim]"]
        vc["v_cross [depth, 1, nheads, cross_len, head_dim]"]
        cl["cross_len"]
        ckv["cross_kv_valid (bool)"]
    end
```

Sources: [core/moonshine-streaming-model.h:34-69]()

| Field | Type | Description |
|---|---|---|
| `sample_buffer` | `float[79]` | Partial audio samples held between frontend calls |
| `conv1_buffer` / `conv2_buffer` | `float[]` | Convolutional carry-over state between frontend calls |
| `accumulated_features` | `float[]` | All frontend feature frames since `reset()` |
| `accumulated_feature_count` | `int` | Number of frames in `accumulated_features` |
| `encoder_frames_emitted` | `int` | How many frames have been passed through the encoder so far |
| `adapter_pos_offset` | `int64_t` | Positional offset for the adapter, advances with each encode call |
| `memory` | `float[]` | Adapter output; input to `cross_kv_session` |
| `memory_len` | `int` | Frame count of `memory` |
| `k_self` / `v_self` | `float[]` | Decoder self-attention KV cache, grows with each decoded token |
| `cache_seq_len` | `int` | Current length of the self-attention cache |
| `k_cross` / `v_cross` | `float[]` | Precomputed cross-attention KV from `cross_kv_session` |
| `cross_kv_valid` | `bool` | `false` after any new encode; triggers `compute_cross_kv()` on next decode |

Sources: [core/moonshine-streaming-model.h:34-69](), [core/moonshine-streaming-model.cpp:107-139]()

---

## Incremental Audio Processing Pipeline

When audio arrives from an input stream, it flows through four steps:

**Figure: Incremental Processing Call Sequence**

```mermaid
sequenceDiagram
    participant Caller as "Transcriber (stream)"
    participant M as "MoonshineStreamingModel"
    participant S as "MoonshineStreamingState"

    Caller->>M: "process_audio_chunk(state, audio, len)"
    M->>S: "Append features to accumulated_features"
    M-->>Caller: "returns new feature count"

    Caller->>M: "encode(state, is_final)"
    Note over M: "Stable frames = total - total_lookahead"
    Note over M: "Window = [encoder_frames_emitted - left_context, total]"
    M->>M: "Run encoder_session on window"
    M->>M: "Run adapter_session on new frames"
    M->>S: "Append adapter output to memory"
    M->>S: "Set cross_kv_valid = false"

    Caller->>M: "decode_full(state, speculative_tokens)"
    M->>M: "compute_cross_kv() if !cross_kv_valid"
    M->>S: "Set cross_kv_valid = true"
    M->>M: "run_decoder_with_cross_kv() loop"
    M->>S: "Update k_self / v_self / cache_seq_len"
    M-->>Caller: "tokens_out, tokens_len_out"
```

Sources: [core/moonshine-streaming-model.cpp:416-746](), [core/moonshine-streaming-model.cpp:754-835]()

### Encoder Lookahead and Left Context

The encoder call in `encode()` uses two windowing parameters:

- **`total_lookahead`** (from config): When `is_final=false`, only frames up to `total_features - total_lookahead` are considered stable and encoded. The lookahead frames provide right-context for the encoder on future calls.
- **Left context**: `left_context_frames = 16 × config.depth`. The encoder window always includes this many prior frames as context, even though only `new_frames` are appended to `memory`.

```
stable_count  = is_final ? total_features : max(0, total_features - total_lookahead)
new_frames    = stable_count - encoder_frames_emitted
window_start  = max(0, encoder_frames_emitted - left_context_frames)
window_size   = total_features - window_start
```

Sources: [core/moonshine-streaming-model.cpp:579-746]()

---

## KV Cache Design

### Cross-Attention KV

The cross-attention KV cache (`k_cross`, `v_cross`) is derived from the `memory` buffer. Computing it is relatively expensive, so it is cached in `MoonshineStreamingState` and only recomputed when `cross_kv_valid` is `false`.

`cross_kv_valid` is set to `false` whenever `encode()` appends new frames to `memory` [core/moonshine-streaming-model.cpp:737](). On the next call to `decode_step()` or `decode_full()`, `compute_cross_kv()` is invoked automatically, which runs `cross_kv_session` and copies results into `state->k_cross` / `state->v_cross`.

Shape: `[depth, 1, nheads, cross_len, head_dim]`

### Self-Attention KV

The decoder's self-attention cache (`k_self`, `v_self`) grows by one position per decoded token. The `decoder_kv_session` takes the existing cache as input and returns an extended version.

Shape: `[depth, 1, nheads, cache_seq_len, head_dim]`

`decoder_reset()` clears the self-attention cache without resetting the encoder/frontend state. This is called at the start of each new decode cycle (new utterance or phrase boundary) to allow the decoder to start fresh while the encoder memory remains intact.

Sources: [core/moonshine-streaming-model.cpp:754-988](), [core/moonshine-streaming-model.h:56-68]()

---

## Speculative Decoding

`decode_full()` accepts an optional array of speculative tokens (typically the token sequence from the previous transcription of the same audio). It works as follows:

1. Run `compute_cross_kv()` if the cross cache is stale.
2. Feed all speculative tokens to `decoder_kv_session` in a single batched call using `run_decoder_with_cross_kv()` (which accepts a multi-token sequence).
3. At each position, check whether the predicted token matches the speculative token.
4. If a mismatch is found, stop verification and continue generating autoregressively from the divergence point.
5. If all speculative tokens are verified, generate one additional token to continue.

This reuses `decode_tokens()` for the batch verification step (which returns logits for all positions at once, not just the last), making verification much cheaper than generating from scratch.

Sources: [core/moonshine-streaming-model.cpp:1093-](), [core/moonshine-streaming-model.h:145-152]()

---

## streaming_config.json Format

Each streaming model directory contains a `streaming_config.json` file that is parsed at load time by `load_config()` into a `MoonshineStreamingConfig` struct. All architecture hyperparameters live here, making the sessions architecture-agnostic.

| JSON key | Struct field | Description | Example |
|---|---|---|---|
| `encoder_dim` | `encoder_dim` | Encoder hidden dimension | 288 (Tiny), 416 (Base) |
| `decoder_dim` | `decoder_dim` | Decoder hidden dimension | 288 (Tiny), 416 (Base) |
| `depth` | `depth` | Number of transformer layers | 6 (Tiny), 8 (Base) |
| `nheads` | `nheads` | Number of attention heads | 8 |
| `head_dim` | `head_dim` | Dimension per attention head | 36 (Tiny), 52 (Base) |
| `vocab_size` | `vocab_size` | Tokenizer vocabulary size | 32768 |
| `bos_id` | `bos_id` | Beginning-of-sequence token ID | 1 |
| `eos_id` | `eos_id` | End-of-sequence token ID | 2 |
| `frame_len` | `frame_len` | Audio samples per feature frame | 80 |
| `total_lookahead` | `total_lookahead` | Encoder lookahead frames | 16 |
| `d_model_frontend` | `d_model_frontend` | Frontend linear output dimension | 320 |
| `c1` | `c1` | First conv output channels | 640 |
| `c2` | `c2` | Second conv output channels | 320 |
| `max_seq_len` | `max_seq_len` | Maximum decoder sequence length (defaults to 448) | 448 |

If `max_seq_len` is absent or zero in the JSON, the parser defaults it to 448. If `depth`, `decoder_dim`, or `vocab_size` are zero after parsing, `load_config_from_string()` returns an error.

Sources: [core/moonshine-streaming-model.h:16-31](), [core/moonshine-streaming-model.cpp:58-100]()

---

## Model Files Layout

A complete streaming model directory contains:

```
<model_dir>/
├── frontend.ort
├── encoder.ort
├── adapter.ort
├── cross_kv.ort
├── decoder_kv.ort
├── streaming_config.json
└── tokenizer.bin          (path provided separately)
```

The `load()` method accepts the `model_dir` path and a separate `tokenizer_path`. On Android, `load_from_assets()` reads all files through the `AAssetManager` API. A memory-load path (`load_from_memory()`) is also available for embedding model bytes directly.

Sources: [core/moonshine-streaming-model.cpp:212-283](), [core/moonshine-streaming-model.cpp:285-324](), [core/moonshine-streaming-model.cpp:326-398]()

---

## Quantization

The `scripts/quantize-streaming-model.sh` script converts all five `.onnx` files in a model directory to quantized `.ort` format using `onnx_shrink_ray` and `onnxruntime.tools.convert_onnx_models_to_ort`.

Two different quantization strategies are applied:

| Session | Method | Rationale |
|---|---|---|
| `frontend` | `integer_weights` | Weight-only quantization; activations remain float |
| `encoder`, `adapter`, `cross_kv`, `decoder_kv` | `integer_activations` | Both weights and activations are quantized |

The output of quantization is a `.ort` file with the same basename, which the `load()` method prefers over `.onnx` when both exist.

Sources: [scripts/quantize-streaming-model.sh:1-20]()

---

## Model Size Variants

The C++ implementation defines constants for two internally-named size variants. The actual values used at runtime always come from `streaming_config.json`.

| Constant prefix | `encoder_dim` | `decoder_dim` | `depth` | `nheads` | `head_dim` |
|---|---|---|---|---|---|
| `MOONSHINE_STREAMING_TINY_*` | 288 | 288 | 6 | 8 | 36 |
| `MOONSHINE_STREAMING_BASE_*` | 416 | 416 | 8 | 8 | 52 |

Additional streaming model sizes (Small, Medium) use the same five-session architecture and the same `streaming_config.json` format; their dimensions are defined in the config file rather than compiled-in constants.

Sources: [core/moonshine-streaming-model.cpp:29-43]()

---

# Page: Non-Streaming Models

# Non-Streaming Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [core/moonshine-model.cpp](core/moonshine-model.cpp)
- [core/moonshine-model.h](core/moonshine-model.h)
- [core/ort-utils/ort-utils.cpp](core/ort-utils/ort-utils.cpp)
- [core/ort-utils/ort-utils.h](core/ort-utils/ort-utils.h)

</details>



This page describes the non-streaming (batch) model architecture used in Moonshine Voice: the `MoonshineModel` C++ class, its two-session ONNX encoder-decoder design, how `past_key_values` are cached within a single transcription call, and when batch transcription is preferable to streaming.

For the streaming variant — which caches state across multiple calls and uses speculative decoding to reduce latency during live speech — see [Streaming Models](#8.1). For a general overview of the model family (sizes, quantization, languages), see [Model Variants](#8).

---

## Overview

Non-streaming transcription takes a complete audio buffer and returns a transcript in one call. There is no incremental state carried between calls. This makes the API simple: provide samples, receive text.

The implementation lives in [`core/moonshine-model.h`]() and [`core/moonshine-model.cpp`](). The central class is `MoonshineModel`, which holds two `OrtSession` handles — one for the encoder and one for the decoder — and a `BinTokenizer`.

---

## Architecture: Encoder-Decoder ONNX Design

The non-streaming model is split into two ONNX model files:

| File | Role |
|---|---|
| `encoder_model.ort` | Encodes raw audio samples into a hidden-state tensor |
| `decoder_model_merged.ort` | Auto-regressively decodes tokens from the encoder output |

The decoder file is called "merged" because it combines two execution paths into one ONNX graph, controlled by a `use_cache_branch` boolean input. On the first decoder step (`use_cache_branch = false`) the full initial computation runs; on subsequent steps (`use_cache_branch = true`) it uses the cached `past_key_values` to skip redundant computation.

**Diagram: MoonshineModel ONNX Session Structure**

```mermaid
flowchart TD
    A["float* input_audio_data"] --> B["encoder_session\n(encoder_model.ort)"]
    B --> C["last_hidden_state\n(OrtValue)"]
    C --> D["decoder_session\n(decoder_model_merged.ort)"]
    D --> E["logits → argmax → next_token"]
    E --> F{"next_token == EOS?"}
    F -- "No" --> G["update past_key_values\nset use_cache_branch=true"]
    G --> D
    F -- "Yes" --> H["BinTokenizer::tokens_to_text()"]
    H --> I["char* out_text"]
```

Sources: [`core/moonshine-model.h:14-74`](), [`core/moonshine-model.cpp:210-498`]()

---

## MoonshineModel Struct

[`core/moonshine-model.h:14-74`]()

```
MoonshineModel
├── ort_api, ort_env, ort_session_options, ort_memory_info   // ORT lifecycle handles
├── ort_session_allocator, ort_string_allocator               // custom allocators
├── encoder_session   OrtSession*                             // encoder ONNX session
├── decoder_session   OrtSession*                             // decoder ONNX session
├── tokenizer         BinTokenizer*
├── num_layers, num_kv_heads, head_dim, past_element_count    // arch-specific dims
├── encoder_mmapped_data / decoder_mmapped_data               // mmap pointers (non-Windows)
├── max_tokens_per_second  float   (default: 6.5)
└── last_result       std::string
```

Key methods:

| Method | Description |
|---|---|
| `load()` | Load encoder, decoder, and tokenizer from file paths |
| `load_from_memory()` | Load from raw byte buffers |
| `load_from_assets()` | Android-only: load from `AAssetManager` |
| `transcribe()` | Run a full encode-decode pass on a float audio buffer |
| `transcribe_wav()` | Convenience wrapper: load a WAV file then call `transcribe()` |

Sources: [`core/moonshine-model.h:50-74`]()

---

## Architecture Variants

Two architectures are supported by `MoonshineModel`. The correct constants are set by the internal `set_model_options_from_arch()` function at load time.

[`core/moonshine-model.cpp:60-79`]()

| Constant | `num_layers` | `num_kv_heads` | `head_dim` | `past_element_count` |
|---|---|---|---|---|
| `MOONSHINE_MODEL_ARCH_TINY` (0) | 6 | 8 | 36 | 288 |
| `MOONSHINE_MODEL_ARCH_BASE` (1) | 8 | 8 | 52 | 416 |

These dimensions determine the shape of every `past_key_values` tensor allocated during decoding: `{1, num_kv_heads, 1, head_dim}`.

Sources: [`core/moonshine-model.cpp:41-54`](), [`core/moonshine-model.cpp:60-79`]()

---

## Session Loading

Encoder and decoder sessions are created via helpers in [`core/ort-utils/ort-utils.h`]() and [`core/ort-utils/ort-utils.cpp`]().

On non-Windows platforms, `.ort` files are memory-mapped (`mmap`) rather than read into heap buffers. The ORT session is then created with `CreateSessionFromArray` pointing at the mapped memory. Pointers to the mapped regions are kept in `encoder_mmapped_data` and `decoder_mmapped_data` for later cleanup in `~MoonshineModel`.

On Windows, regular file paths are passed to `CreateSession` using a wide-string (`wchar`) path.

**Diagram: Session Loading Code Path**

```mermaid
flowchart TD
    M["MoonshineModel::load()"] --> E["ort_session_from_path()\nencoder_model_path"]
    M --> D["ort_session_from_path()\ndecoder_model_path"]
    M --> T["new BinTokenizer(tokenizer_path)"]
    E --> P{".ort extension?"}
    P -- "Yes (non-Win)" --> MM["mmap() → CreateSessionFromArray\nstores encoder_mmapped_data"]
    P -- "No or Win" --> FS["CreateSession() from filesystem path"]
    MM --> ES["encoder_session"]
    FS --> ES
    D --> DS["decoder_session"]
    T --> TK["tokenizer"]
```

Sources: [`core/moonshine-model.cpp:139-155`](), [`core/ort-utils/ort-utils.cpp:35-78`]()

---

## The `transcribe()` Method: Step-by-Step

[`core/moonshine-model.cpp:210-498`]()

### 1. Encoder Pass

The audio buffer (`float*`, mono, 16 kHz) is wrapped in a `MoonshineTensorView` with shape `[1, input_audio_data_size]` and fed into `encoder_session`. The output `last_hidden_state` is retained for every decoder step.

If the encoder has more than one input (some ONNX conversion tool versions include an `attention_mask`), a tensor of all-ones with shape `[1, input_audio_data_size]` is constructed automatically.

[`core/moonshine-model.cpp:219-284`]()

### 2. Past Key-Value Initialization

For every layer `i` in `[0, num_layers)` and for each of `{decoder.key, decoder.value, encoder.key, encoder.value}`, a zero-initialized `MoonshineTensorView` with shape `{1, num_kv_heads, 1, head_dim}` is created and stored in `past_key_values_by_name`. These are used as inputs on the first decoder step.

[`core/moonshine-model.cpp:334-350`]()

### 3. Decoder Loop

The maximum output length is capped at:

```
max_len = ceil(audio_duration_seconds * max_tokens_per_second)
```

where `max_tokens_per_second` defaults to `6.5` [(`core/moonshine-model.h:42`)]().

Each iteration of the loop:

1. Assembles decoder inputs: `input_ids`, `encoder_hidden_states`, optionally `encoder_attention_mask`, `use_cache_branch`, and all `past_key_values.*` tensors.
2. Calls `decoder_session` via `ORT_RUN`.
3. Reads `logits` output, takes `argmax` to get `next_token`.
4. Copies `present.*` outputs back into `past_key_values_by_name` for the next step.  
   - On the first step (`use_cache_branch = false`), both decoder and encoder KV caches are updated.  
   - On subsequent steps (`use_cache_branch = true`), only decoder KV caches are updated (encoder KV is stable).
5. Appends `next_token` to the token list.
6. Breaks if `next_token == MOONSHINE_EOS_TOKEN_ID` (2).

[`core/moonshine-model.cpp:355-465`]()

### 4. Tokenization

The collected token IDs are passed to `BinTokenizer::tokens_to_text()`. The result string is stored in `last_result` (kept alive for the lifetime of the model) and its `c_str()` pointer is returned via `out_text`.

[`core/moonshine-model.cpp:493-494`]()

**Diagram: Decoder Loop Data Flow**

```mermaid
sequenceDiagram
    participant C as "caller"
    participant M as "MoonshineModel::transcribe()"
    participant E as "encoder_session"
    participant D as "decoder_session"
    participant T as "BinTokenizer"

    C->>M: "float* audio, size_t size"
    M->>E: "input: audio tensor [1, N]"
    E-->>M: "last_hidden_state"
    M->>M: "init past_key_values (zeros)"
    loop "token_index = 0..max_len"
        M->>D: "input_ids, encoder_hidden_states,\npast_key_values.*, use_cache_branch"
        D-->>M: "logits, present.*"
        M->>M: "argmax(logits) → next_token"
        M->>M: "copy present.* → past_key_values.*"
        alt "next_token == EOS"
            M->>M: "break"
        end
    end
    M->>T: "tokens_to_text(token_ids)"
    T-->>M: "std::string"
    M-->>C: "char* out_text"
```

Sources: [`core/moonshine-model.cpp:210-498`]()

---

## `use_cache_branch`: The Merged Decoder

The decoder is a single ONNX graph that handles both the "prefill" step and the "cached" step:

| `use_cache_branch` value | Behavior |
|---|---|
| `false` (first step) | Full initial computation; populates both decoder and encoder KV caches |
| `true` (subsequent steps) | Uses cached encoder KV; only updates decoder KV |

This avoids the need to ship two separate decoder files. The `use_cache_branch` tensor has shape `[1]` and dtype `BOOL`.

[`core/moonshine-model.cpp:387-394`](), [`core/moonshine-model.cpp:440-454`]()

---

## ORT Session Options

`MoonshineModel`'s constructor applies consistent ORT session configuration:

[`core/moonshine-model.cpp:82-118`]()

| Option | Value | Purpose |
|---|---|---|
| `SetSessionGraphOptimizationLevel` | `ORT_ENABLE_EXTENDED` | Enable all graph optimizations |
| `session.load_model_format` | `"ORT"` | Load pre-optimized ORT format files |
| `session.use_ort_model_bytes_directly` | `"1"` | Use mmap'd memory without copying |
| `session.use_env_allocators` | `"1"` | Shared allocator across sessions |
| `session.disable_prepacking` | `"1"` | Avoid weight repacking overhead |
| `DisableCpuMemArena` | — | Disable memory arena to reduce peak usage |

Separate allocators (`ort_session_allocator`, `ort_string_allocator`) are maintained to reduce heap fragmentation; string allocations (input/output names) go through `ort_string_allocator`.

---

## When to Use Batch (Non-Streaming) Transcription

Non-streaming transcription via `MoonshineModel::transcribe()` (exposed as `transcribe_without_streaming` in all language bindings) is appropriate in these situations:

| Scenario | Reason |
|---|---|
| Processing a pre-recorded audio file | Audio is fully available upfront; no latency requirement |
| Batch offline processing | Simpler call pattern, no streaming state to manage |
| One-shot API call from a script or notebook | Single function call, returns immediately |
| Evaluating model accuracy (WER benchmarks) | Deterministic, no VAD or streaming artefacts |

For live microphone input where partial results should appear while the user is still speaking, use the streaming model path instead. See [Streaming Models](#8.1) and the [Processing Pipeline](#2.2) for how the streaming path integrates with VAD and incremental transcript events.

---

## Relationship to the Transcriber API

In the higher-level language APIs, `MoonshineModel` is used internally by the C++ `Transcriber` class. The `transcribe_without_streaming()` method on `Transcriber` (and its Python, Swift, and Android equivalents) maps directly to `MoonshineModel::transcribe()`. When a `Transcriber` is operating in streaming mode, it uses `MoonshineStreamingModel` instead; `MoonshineModel` is only used for the batch path.

See [C++ Transcriber and Stream](#7.1) and [Python Transcriber](#4.1) for the public API surface built on top of this internal class.

Sources: [`core/moonshine-model.h`](), [`core/moonshine-model.cpp`](), [`core/ort-utils/ort-utils.h`](), [`core/ort-utils/ort-utils.cpp`]()

---

# Page: Language Support

# Non-English Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/README.md](python/README.md)
- [python/src/moonshine_voice/__init__.py](python/src/moonshine_voice/__init__.py)
- [python/src/moonshine_voice/download.py](python/src/moonshine_voice/download.py)
- [python/src/moonshine_voice/requirements.txt](python/src/moonshine_voice/requirements.txt)
- [scripts/run-benchmarks.py](scripts/run-benchmarks.py)

</details>



## Purpose and Scope

This document describes the non-English language variants of Moonshine ASR models. These models support 7 additional languages beyond English: Arabic, Chinese, Japanese, Korean, Spanish, Ukrainian, and Vietnamese. Non-English models are optimized for their target languages and significantly outperform Whisper Small and Medium models (which are 9x and 28x larger, respectively) on character error rate (CER) and word error rate (WER) benchmarks.

For information about English models (`moonshine/tiny` and `moonshine/base`), see [English Models](#3.1). For backend deployment options, see [Backends and Deployment](#4).

**Sources:** [README.md:15-32]()

---

## Available Languages and Model Variants

Moonshine currently provides non-English models for seven languages. All non-English models are based on the `tiny` architecture (27M parameters) except Spanish, which has a `base` variant (62M parameters).

| Language   | IETF Tag | Model Name         | Size  | Parameters |
|------------|----------|--------------------|-------|------------|
| Arabic     | `ar`     | `moonshine/tiny-ar` | Tiny  | 27M        |
| Chinese    | `zh`     | `moonshine/tiny-zh` | Tiny  | 27M        |
| Japanese   | `ja`     | `moonshine/tiny-ja` | Tiny  | 27M        |
| Korean     | `ko`     | `moonshine/tiny-ko` | Tiny  | 27M        |
| Spanish    | `es`     | `moonshine/base-es` | Base  | 62M        |
| Ukrainian  | `uk`     | `moonshine/tiny-uk` | Tiny  | 27M        |
| Vietnamese | `vi`     | `moonshine/tiny-vi` | Tiny  | 27M        |

### Model Flavor System

The model variants are defined in the `_MOONSHINE_FLAVORS` dictionary, which maps each model name to its language and token generation rate:

```mermaid
graph TB
    subgraph "_MOONSHINE_FLAVORS Dictionary"
        FLAVORS["_MOONSHINE_FLAVORS<br/>(moonshine-onnx/src/model.py:1-11)"]
        
        FLAVORS --> AR["'tiny-ar'<br/>language: Arabic<br/>token_rate: 13"]
        FLAVORS --> ZH["'tiny-zh'<br/>language: Chinese<br/>token_rate: 13"]
        FLAVORS --> JA["'tiny-ja'<br/>language: Japanese<br/>token_rate: 13"]
        FLAVORS --> KO["'tiny-ko'<br/>language: Korean<br/>token_rate: 13"]
        FLAVORS --> UK["'tiny-uk'<br/>language: Ukrainian<br/>token_rate: 8"]
        FLAVORS --> VI["'tiny-vi'<br/>language: Vietnamese<br/>token_rate: 13"]
        FLAVORS --> ES["'base-es'<br/>language: Spanish<br/>token_rate: 6"]
    end
    
    GET_LANGS["get_supported_languages()<br/>(model.py:14-20)"]
    
    GET_LANGS --> FLAVORS
```

**Diagram: Model Flavor Configuration System**

The `get_supported_languages()` function provides a programmatic way to query available models by language, returning a dictionary that maps language names to their corresponding model identifiers.

**Sources:** [moonshine-onnx/src/model.py:1-20](), [README.md:15-32]()

---

## Model Naming Convention

Non-English models follow a consistent naming pattern: the base model name followed by a hyphen and the [IETF language tag](https://en.wikipedia.org/wiki/IETF_language_tag).

### Usage Examples

When using the ONNX runtime package:

```python
import moonshine_onnx
moonshine_onnx.transcribe(audio_path, 'moonshine/tiny-ko')  # Korean
moonshine_onnx.transcribe(audio_path, 'moonshine/tiny-zh')  # Chinese
```

When using Hugging Face Transformers:

```python
from transformers import AutoProcessor, MoonshineForConditionalGeneration

processor = AutoProcessor.from_pretrained("UsefulSensors/moonshine-tiny-ko")
model = MoonshineForConditionalGeneration.from_pretrained("UsefulSensors/moonshine-tiny-ko")
```

The `MoonshineOnnxModel` constructor accepts model names with or without the `moonshine/` prefix:

```python
# Both forms are equivalent
model = MoonshineOnnxModel(model_name="moonshine/tiny-ja")
model = MoonshineOnnxModel(model_name="tiny-ja")
```

This flexibility is handled by [moonshine-onnx/src/model.py:44-45](), which splits on "/" and uses the last component.

**Sources:** [README.md:98-99](), [README.md:127](), [moonshine-onnx/src/model.py:38-62]()

---

## Performance Characteristics

Non-English Moonshine models achieve significantly better error rates than larger Whisper models on their target languages. Performance is measured using character error rate (CER) for logographic/phonetic scripts (Arabic, Chinese, Japanese, Korean) and word error rate (WER) for others.

### Error Rate Comparisons

| Language   | Moonshine Tiny (27M) | Whisper Tiny (39M) | Whisper Base (74M) | Whisper Small (244M) | Whisper Medium (769M) |
|------------|----------------------|--------------------|--------------------|----------------------|-----------------------|
| Arabic     | **24.76** CER        | 52.40              | 48.25              | 32.44                | 25.44                 |
| Chinese    | **32.77** CER        | 68.51              | 59.13              | 46.76                | 40.41                 |
| Japanese   | **15.69** CER        | 96.71              | 72.69              | 40.94                | 27.88                 |
| Korean     | **9.85** CER         | 23.92              | 15.93              | 9.87                 | 7.68                  |
| Ukrainian  | **19.70** WER        | 66.77              | 48.56              | 25.93                | 16.51                 |
| Vietnamese | **15.92** WER        | 96.4               | 52.79              | 26.46                | 18.49                 |
| Spanish    | TBA                  | —                  | —                  | —                    | —                     |

```mermaid
graph LR
    subgraph "Performance Advantage Pattern"
        MOON_TINY["Moonshine Tiny<br/>27M params"]
        
        WHISPER_TINY["Whisper Tiny<br/>39M params<br/>(1.4x larger)"]
        WHISPER_BASE["Whisper Base<br/>74M params<br/>(2.7x larger)"]
        WHISPER_SMALL["Whisper Small<br/>244M params<br/>(9x larger)"]
        WHISPER_MED["Whisper Medium<br/>769M params<br/>(28x larger)"]
    end
    
    MOON_TINY -->|"Outperforms"| WHISPER_TINY
    MOON_TINY -->|"Outperforms"| WHISPER_BASE
    MOON_TINY -->|"Outperforms (most)"| WHISPER_SMALL
    MOON_TINY -->|"Competitive with"| WHISPER_MED
    
    NOTE["Moonshine non-English models<br/>achieve better accuracy than<br/>models up to 28x larger"]
```

**Diagram: Performance Comparison Hierarchy**

The most dramatic improvements are seen in Japanese (15.69 vs 96.71 CER for Whisper Tiny) and Vietnamese (15.92 vs 96.4 WER for Whisper Tiny), representing over 6x error reduction.

**Sources:** [README.md:17-29]()

---

## Token Generation Rates

Each model variant has an associated `token_rate` that determines the expected number of tokens generated per second of audio. This rate varies based on the linguistic characteristics of each language.

### Token Rate Configuration

```mermaid
graph TB
    subgraph "Token Rate Groups"
        HIGH["High Token Rate: 13 tokens/sec<br/>Arabic, Chinese, Japanese,<br/>Korean, Vietnamese"]
        MED["Medium Token Rate: 8 tokens/sec<br/>Ukrainian"]
        LOW["Low Token Rate: 6 tokens/sec<br/>English (tiny/base), Spanish (base)"]
    end
    
    subgraph "Code Implementation"
        FLAVORS_DICT["_MOONSHINE_FLAVORS<br/>(model.py:1-11)"]
        TOKEN_RATE_FIELD["'token_rate' field"]
        MAX_LEN_CALC["max_len calculation<br/>(model.py:87)"]
    end
    
    HIGH --> FLAVORS_DICT
    MED --> FLAVORS_DICT
    LOW --> FLAVORS_DICT
    
    FLAVORS_DICT --> TOKEN_RATE_FIELD
    TOKEN_RATE_FIELD --> MAX_LEN_CALC
    
    MAX_LEN_CALC --> DECODING["Autoregressive<br/>Decoding Loop"]
```

**Diagram: Token Rate System**

The `token_rate` is used by the `MoonshineOnnxModel.generate()` method to calculate the maximum generation length:

```python
max_len = int((audio.shape[-1] / 16_000) * self.token_rate)
```

This calculation at [moonshine-onnx/src/model.py:87]() ensures that the decoder generates an appropriate number of tokens for the audio duration.

### Linguistic Basis for Token Rates

- **High rate (13)**: Languages with dense information encoding (logographic scripts, agglutinative morphology)
- **Medium rate (8)**: Languages with moderate morphological complexity
- **Low rate (6)**: Languages with simpler morphological structures or alphabetic scripts

The `token_rate` is stored in the `MoonshineOnnxModel` instance at initialization and can be explicitly set via the `token_rate` parameter when using local model files.

**Sources:** [moonshine-onnx/src/model.py:1-11](), [moonshine-onnx/src/model.py:61-62](), [moonshine-onnx/src/model.py:84-87]()

---

## Model Loading and Usage

### ONNX Runtime (Recommended)

The ONNX runtime provides optimized inference for non-English models. Models are automatically downloaded from Hugging Face Hub when specified by name:

```python
from moonshine_onnx import MoonshineOnnxModel

# Load Korean model
model = MoonshineOnnxModel(model_name="tiny-ko")

# Generate tokens from audio
tokens = model.generate(audio_array)
```

The loading process is handled by `_load_weights_from_hf_hub()` at [moonshine-onnx/src/model.py:81-82](), which delegates to `_get_onnx_weights()`:

```mermaid
flowchart TD
    USER["User Code"]
    
    USER --> INIT["MoonshineOnnxModel.__init__()<br/>(model.py:38-66)"]
    
    INIT --> CHECK_DIR{"models_dir<br/>specified?"}
    
    CHECK_DIR -->|No| HF_LOAD["_load_weights_from_hf_hub()<br/>(model.py:81-82)"]
    CHECK_DIR -->|Yes| LOCAL["Load from local path<br/>(model.py:55-59)"]
    
    HF_LOAD --> GET_WEIGHTS["_get_onnx_weights()<br/>(model.py:23-34)"]
    
    GET_WEIGHTS --> HF_HUB["hf_hub_download()<br/>UsefulSensors/moonshine<br/>onnx/merged/{model_name}/{precision}"]
    
    HF_HUB --> ENCODER["encoder_model.onnx"]
    HF_HUB --> DECODER["decoder_model_merged.onnx"]
    
    ENCODER --> SESSION["onnxruntime.InferenceSession"]
    DECODER --> SESSION
    
    LOCAL --> SESSION
    
    SESSION --> MODEL_READY["Model Ready for Inference"]
```

**Diagram: Model Loading Flow**

### Architecture-Specific Configuration

The model's architecture parameters are inferred from the model name:

- `tiny-*` models: 6 layers, 8 key-value heads, 36-dimensional head size
- `base-*` models: 8 layers, 8 key-value heads, 52-dimensional head size

This logic is implemented at [moonshine-onnx/src/model.py:67-76]().

### Hugging Face Transformers

Non-English models are available through the Transformers API:

```python
from transformers import AutoProcessor, MoonshineForConditionalGeneration

processor = AutoProcessor.from_pretrained("UsefulSensors/moonshine-tiny-ja")
model = MoonshineForConditionalGeneration.from_pretrained("UsefulSensors/moonshine-tiny-ja")

inputs = processor(audio_array, return_tensors="pt")
generated_ids = model.generate(**inputs)
transcription = processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
```

**Sources:** [moonshine-onnx/src/model.py:23-82](), [README.md:108-127]()

---

## Backend Support Matrix

Non-English models have specific backend support that differs from English models:

| Model        | Language   | Transformers | ONNX Runtime | Keras (deprecated) |
|--------------|------------|--------------|--------------|---------------------|
| `tiny-ar`    | Arabic     | ✅            | ✅            | ❌                  |
| `tiny-zh`    | Chinese    | ✅            | ✅            | ❌                  |
| `tiny-ja`    | Japanese   | ✅            | ✅            | ❌                  |
| `tiny-ko`    | Korean     | ✅            | ✅            | ❌                  |
| `base-es`    | Spanish    | ✅            | ✅            | ❌                  |
| `tiny-uk`    | Ukrainian  | ✅            | ✅            | ❌                  |
| `tiny-vi`    | Vietnamese | ✅            | ✅            | ❌                  |

```mermaid
graph TB
    subgraph "Non-English Models"
        NON_EN["Non-English Model Variants<br/>(7 languages)"]
    end
    
    subgraph "Supported Backends"
        TF["Transformers Backend<br/>AutoProcessor<br/>MoonshineForConditionalGeneration"]
        ONNX["ONNX Runtime Backend<br/>MoonshineOnnxModel<br/>moonshine_onnx.transcribe()"]
    end
    
    subgraph "Unsupported"
        KERAS["Keras Backend<br/>(DEPRECATED)"]
    end
    
    NON_EN --> TF
    NON_EN --> ONNX
    NON_EN -.->|"Not Available"| KERAS
    
    TF --> USE_CASE_EXP["Use Case: Experimentation<br/>Research, Prototyping"]
    ONNX --> USE_CASE_PROD["Use Case: Production<br/>Edge Devices, Real-time Apps"]
```

**Diagram: Backend Support for Non-English Models**

**Key Points:**

1. **Transformers**: Suitable for experimentation and model evaluation
2. **ONNX Runtime**: Recommended for production deployments, especially on resource-constrained devices
3. **Keras**: All non-English models were developed after the Keras backend was deprecated and are not available in that format

The backend support is documented in the README at [README.md:36-48]().

**Sources:** [README.md:36-48]()

---

## Hugging Face Hub Distribution

All non-English models are distributed through Hugging Face Hub under the `UsefulSensors` organization.

### Repository Structure

```mermaid
graph TB
    subgraph "Hugging Face Hub"
        ORG["UsefulSensors Organization"]
        
        ORG --> MAIN_REPO["UsefulSensors/moonshine<br/>Main Repository"]
        ORG --> TINY_AR["UsefulSensors/moonshine-tiny-ar"]
        ORG --> TINY_ZH["UsefulSensors/moonshine-tiny-zh"]
        ORG --> TINY_JA["UsefulSensors/moonshine-tiny-ja"]
        ORG --> TINY_KO["UsefulSensors/moonshine-tiny-ko"]
        ORG --> BASE_ES["UsefulSensors/moonshine-base-es"]
        ORG --> TINY_UK["UsefulSensors/moonshine-tiny-uk"]
        ORG --> TINY_VI["UsefulSensors/moonshine-tiny-vi"]
    end
    
    subgraph "Model Artifacts"
        MAIN_REPO --> ONNX_WEIGHTS["onnx/merged/{model_name}/{precision}/<br/>encoder_model.onnx<br/>decoder_model_merged.onnx"]
        TINY_AR --> TF_WEIGHTS["Transformers Format<br/>config.json<br/>model.safetensors<br/>tokenizer.json"]
    end
    
    subgraph "Download Mechanisms"
        ONNX_WEIGHTS --> HF_DL["hf_hub_download()<br/>(model.py:24)"]
        TF_WEIGHTS --> AUTO_DL["AutoProcessor.from_pretrained()<br/>MoonshineForConditionalGeneration.from_pretrained()"]
    end
```

**Diagram: Hugging Face Hub Distribution Structure**

### ONNX Model Paths

The ONNX models are stored in the main repository with the following structure:

```
UsefulSensors/moonshine/
└── onnx/
    └── merged/
        ├── tiny-ar/
        │   └── float/
        │       ├── encoder_model.onnx
        │       └── decoder_model_merged.onnx
        ├── tiny-zh/
        │   └── float/
        │       ├── encoder_model.onnx
        │       └── decoder_model_merged.onnx
        └── [other models...]
```

This structure is defined by the `_get_onnx_weights()` function at [moonshine-onnx/src/model.py:23-34](), which constructs the subfolder path as `onnx/merged/{model_name}/{precision}`.

**Sources:** [moonshine-onnx/src/model.py:23-34](), [README.md:106-127]()

---

## Licensing

Non-English models use a different license than English models, reflecting a dual licensing strategy.

| Asset Type           | License                                   | Applicable Models                |
|----------------------|-------------------------------------------|----------------------------------|
| English Models       | MIT License                               | `tiny`, `base`                   |
| Non-English Models   | Moonshine AI Community License            | `tiny-ar`, `tiny-zh`, `tiny-ja`, `tiny-ko`, `base-es`, `tiny-uk`, `tiny-vi` |
| Inference Code       | MIT License                               | All packages                     |

### Moonshine AI Community License Terms

The Community License provides free usage for:
- Research and academic purposes
- Non-commercial personal projects
- Small businesses with less than $1M in annual revenue

Large commercial entities (≥$1M annual revenue) require a paid license.

```mermaid
graph TB
    subgraph "Model Licensing"
        NON_EN_MODELS["Non-English Models"]
    end
    
    subgraph "Usage Categories"
        FREE_RESEARCH["Research & Academic<br/>FREE"]
        FREE_PERSONAL["Non-Commercial Personal<br/>FREE"]
        FREE_SMALL["Small Business < $1M revenue<br/>FREE with registration"]
        PAID_LARGE["Large Business ≥ $1M revenue<br/>PAID LICENSE REQUIRED"]
    end
    
    NON_EN_MODELS --> FREE_RESEARCH
    NON_EN_MODELS --> FREE_PERSONAL
    NON_EN_MODELS --> FREE_SMALL
    NON_EN_MODELS --> PAID_LARGE
    
    NOTE["All inference code (MIT)<br/>can be used without restriction"]
```

**Diagram: Licensing Structure for Non-English Models**

For detailed information about the Community License terms and commercial usage guidelines, see [Licensing and Usage](#10) and [Community License (Non-English Models)](#10.2).

**Sources:** [README.md:141-146]()

---

# Page: Embedding Models

# Embedding Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [core/gemma-embedding-model.cpp](core/gemma-embedding-model.cpp)
- [examples/python/intent_recognition.py](examples/python/intent_recognition.py)
- [examples/raspberry-pi/my-dalek/README.md](examples/raspberry-pi/my-dalek/README.md)
- [examples/raspberry-pi/my-dalek/my-dalek.py](examples/raspberry-pi/my-dalek/my-dalek.py)
- [python/src/moonshine_voice/intent_recognizer.py](python/src/moonshine_voice/intent_recognizer.py)
- [scripts/build-all-platforms.sh](scripts/build-all-platforms.sh)
- [test-assets/intent.wav](test-assets/intent.wav)

</details>



This page covers the embedding models used in Moonshine Voice for semantic intent matching: the available model architecture, quantization variants, file layout, download API, and internal inference pipeline. Embedding models are distinct from the ASR (speech-to-text) models documented in pages [8.1](8.1), [8.2](8.2), and [8.3](8.3). For how the `IntentRecognizer` consumes these models at the Python API level, see [4.5](4.5). For the C++ `GemmaEmbeddingModel` and cosine-similarity logic, see [9.4](9.4).

---

## Purpose

Embedding models convert text strings into dense float vectors (embeddings) such that sentences with similar meanings are geometrically close. In Moonshine Voice, this capability powers the `IntentRecognizer`: each registered trigger phrase and each incoming utterance are independently embedded, and a cosine similarity score determines whether a match is declared.

---

## Model Family

There is currently one supported embedding model architecture.

| Architecture Enum | Model Name | Parameters | Base |
|---|---|---|---|
| `EmbeddingModelArch.GEMMA_300M` | `embeddinggemma-300m` | ~300 million | Gemma |

The `EmbeddingModelArch` enum is defined in `python/src/moonshine_voice/download.py` and imported by the `IntentRecognizer` class.

Sources: [python/src/moonshine_voice/intent_recognizer.py:19](), [python/src/moonshine_voice/intent_recognizer.py:64-68]()

---

## Quantization Variants

The `GemmaEmbeddingModel::load()` method in the C++ core selects a different ONNX file depending on the `model_variant` string.

| Variant String | ONNX Filename | Notes |
|---|---|---|
| `fp32` | `model.onnx` | Full precision, largest file |
| `fp16` | `model_fp16.onnx` | Half precision |
| `q8` or `quantized` | `model_quantized.onnx` | 8-bit quantized |
| `q4` | `model_q4.onnx` | 4-bit quantized, recommended for edge |
| `q4f16` | `model_q4f16.onnx` | 4-bit weights, fp16 activations |

The default variant in `IntentRecognizer.__init__()` is `"fp32"`, but example scripts targeting resource-constrained devices (Raspberry Pi, `intent_recognition.py`) use `"q4"`.

Sources: [core/gemma-embedding-model.cpp:75-91](), [python/src/moonshine_voice/intent_recognizer.py:69](), [examples/raspberry-pi/my-dalek/my-dalek.py:72](), [examples/python/intent_recognition.py:106]()

---

## Model Directory Layout

Each downloaded embedding model is a directory containing:

```
embeddinggemma-300m/
├── model.onnx           # fp32 variant
├── model_fp16.onnx      # fp16 variant
├── model_quantized.onnx # q8 variant
├── model_q4.onnx        # q4 variant
├── model_q4f16.onnx     # q4f16 variant
└── tokenizer.bin        # BinTokenizer (SentencePiece vocabulary)
```

The tokenizer uses the Gemma SentencePiece space character `▁` (U+2581) as its word-boundary marker.

Sources: [core/gemma-embedding-model.cpp:93-108](), [core/gemma-embedding-model.cpp:131-138]()

---

## Downloading Embedding Models

Use `get_embedding_model()` from the `moonshine_voice` package to download and cache an embedding model. It returns the local directory path and the `EmbeddingModelArch` value needed to construct an `IntentRecognizer`.

```python
from moonshine_voice import get_embedding_model

embedding_model_path, embedding_model_arch = get_embedding_model(
    "embeddinggemma-300m",  # model name
    "q4"                    # quantization variant
)
```

The returned values map directly to `IntentRecognizer` constructor parameters:

```python
from moonshine_voice import IntentRecognizer

intent_recognizer = IntentRecognizer(
    model_path=embedding_model_path,
    model_arch=embedding_model_arch,
    model_variant="q4",
    threshold=0.6,
)
```

Sources: [python/src/moonshine_voice/intent_recognizer.py:64-101](), [examples/python/intent_recognition.py:122-133](), [examples/raspberry-pi/my-dalek/my-dalek.py:77-90]()

---

## Inference Pipeline

**Embedding Model Inference Flow**

```mermaid
flowchart LR
    T["text input\n(trigger phrase or utterance)"]
    TOK["BinTokenizer\n(tokenizer.bin)"]
    IDS["input_ids\n+ attention_mask\nvectors"]
    ORT["OrtSession\n(ONNX model)"]
    EMB["sentence_embedding\n(float vector)"]
    NORM["normalize_embedding()\nL2 norm"]
    OUT["unit-norm embedding"]

    T --> TOK --> IDS --> ORT --> EMB --> NORM --> OUT
```

Sources: [core/gemma-embedding-model.cpp:298-312](), [core/gemma-embedding-model.cpp:186-296](), [core/gemma-embedding-model.cpp:346-360]()

**Tokenization details:**

- `GemmaEmbeddingModel::tokenize()` calls `BinTokenizer::text_to_tokens<int64_t>()`, then prepends BOS token and appends EOS token.
- Sequences longer than `config_.max_seq_length` are truncated; the final token is always forced to `eos_token_id`.

**ONNX session inputs and outputs:**

| Name | Type | Shape |
|---|---|---|
| `input_ids` | `INT64` | `[1, seq_len]` |
| `attention_mask` | `INT64` | `[1, seq_len]` |
| `sentence_embedding` (output) | `FLOAT` | `[1, embedding_dim]` |

The output embedding is L2-normalized before being returned.

Sources: [core/gemma-embedding-model.cpp:161-183](), [core/gemma-embedding-model.cpp:195-243]()

---

## Query vs. Document Embeddings

`GemmaEmbeddingModel` exposes asymmetric embedding methods using GTE-style prefixes:

- `get_query_embeddings(query)` — prepends `QUERY_PREFIX` before embedding.
- `get_document_embeddings(document)` — prepends `DOCUMENT_PREFIX` before embedding.
- `get_embeddings(text)` — embeds raw text without any prefix.

This asymmetry can improve retrieval quality when queries and documents have different linguistic styles. Internally all three methods converge on `get_embeddings_with_prefix()`.

The `IntentRecognizer`'s C++ backend (`IntentRecognizer` in `core/intent-recognizer.cpp`) uses these methods when generating embeddings for registered phrases versus incoming utterances. See [9.4](9.4) for the cosine-distance computation and threshold dispatch.

Sources: [core/gemma-embedding-model.cpp:315-328]()

---

## Matryoshka (MRL) Support

`GemmaEmbeddingModel::truncate_embedding()` supports Matryoshka Representation Learning: it slices the full embedding to a shorter target dimension and re-normalizes. This allows trading embedding size against matching accuracy without retraining.

```
truncate_embedding(embedding, target_dim)
  → embedding[0:target_dim] normalized
```

Sources: [core/gemma-embedding-model.cpp:330-344]()

---

## Code Entity Map

**GemmaEmbeddingModel — Class and Dependency Map**

```mermaid
flowchart TD
    subgraph "Python Layer"
        IR["IntentRecognizer\n(intent_recognizer.py)"]
        GEM["get_embedding_model()\n(download.py)"]
        EMA["EmbeddingModelArch.GEMMA_300M\n(download.py)"]
    end

    subgraph "C API"
        CAPI["moonshine_create_intent_recognizer()\n(moonshine-c-api.h)"]
    end

    subgraph "C++ Core\n(gemma-embedding-model.cpp)"
        GEM_CLASS["GemmaEmbeddingModel"]
        LOAD["load(model_dir, model_variant)"]
        TOK_LOAD["load_tokenizer(tokenizer_path)"]
        INFER["run_inference(input_ids, attention_mask)"]
        EMBED["get_embeddings(text)"]
        QEMBED["get_query_embeddings(query)"]
        DEMBED["get_document_embeddings(document)"]
        NORM["normalize_embedding(embedding)"]
        TRUNC["truncate_embedding(embedding, target_dim)"]
    end

    subgraph "Dependencies"
        BINTOK["BinTokenizer\n(bin-tokenizer.h)"]
        ORTS["OrtSession\n(ort-utils.h)"]
        ORTAPI["OrtApi\n(onnxruntime_c_api.h)"]
    end

    GEM --> EMA
    IR --> GEM
    IR --> CAPI
    CAPI --> GEM_CLASS
    GEM_CLASS --> LOAD
    GEM_CLASS --> TOK_LOAD
    GEM_CLASS --> INFER
    GEM_CLASS --> EMBED
    GEM_CLASS --> QEMBED
    GEM_CLASS --> DEMBED
    GEM_CLASS --> NORM
    GEM_CLASS --> TRUNC
    LOAD --> ORTS
    TOK_LOAD --> BINTOK
    INFER --> ORTAPI
    EMBED --> INFER
    QEMBED --> EMBED
    DEMBED --> EMBED
```

Sources: [core/gemma-embedding-model.cpp:1-367](), [python/src/moonshine_voice/intent_recognizer.py:1-109]()

---

## Concurrency

`GemmaEmbeddingModel::run_inference()` holds a `std::mutex` (`mutex_`) for the duration of each ONNX session run, making the model safe to call from multiple threads (one call at a time).

Sources: [core/gemma-embedding-model.cpp:189]()

---

## Summary of Parameters

| Parameter | Where set | Effect |
|---|---|---|
| `model_variant` | `IntentRecognizer(model_variant=...)` | Selects ONNX file (precision/size tradeoff) |
| `threshold` | `IntentRecognizer(threshold=...)` | Minimum cosine similarity to fire an intent (0.0–1.0) |
| `model_arch` | `IntentRecognizer(model_arch=...)` | Selects model family (`GEMMA_300M`) |
| `model_path` | `IntentRecognizer(model_path=...)` | Directory containing ONNX files and `tokenizer.bin` |

Sources: [python/src/moonshine_voice/intent_recognizer.py:64-101]()

---

# Page: Internal Components

# Internal Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.gradle.kts](build.gradle.kts)
- [core/CMakeLists.txt](core/CMakeLists.txt)
- [core/bin-tokenizer/bin-tokenizer.cpp](core/bin-tokenizer/bin-tokenizer.cpp)
- [core/moonshine-utils/CMakeLists.txt](core/moonshine-utils/CMakeLists.txt)
- [core/resampler.cpp](core/resampler.cpp)
- [core/third-party/onnxruntime/lib/ios/README.md](core/third-party/onnxruntime/lib/ios/README.md)
- [core/third-party/onnxruntime/lib/ios/arm64/libonnxruntime.a](core/third-party/onnxruntime/lib/ios/arm64/libonnxruntime.a)
- [core/third-party/onnxruntime/lib/ios/simulator/libonnxruntime.a](core/third-party/onnxruntime/lib/ios/simulator/libonnxruntime.a)
- [core/third-party/onnxruntime/lib/macos/arm64/libonnxruntime.a](core/third-party/onnxruntime/lib/macos/arm64/libonnxruntime.a)
- [examples/android/Transcriber/gradle/libs.versions.toml](examples/android/Transcriber/gradle/libs.versions.toml)
- [python/pyproject.toml](python/pyproject.toml)
- [python/setup.py](python/setup.py)

</details>



This page is a technical reference for contributors and advanced integrators covering the C++ source modules that make up `libmoonshine`. It describes what each module does, how the modules depend on each other, and where shared utilities fit in.

For the public API surfaces that sit on top of these internals, see the [C++ API](#7), [Python API](#4), [Swift API](#5), and [Android API](#6) pages. For ONNX Runtime integration specifically, see [ONNX Runtime Integration](#2.3).

---

## Source Module Inventory

All modules listed below are compiled into `libmoonshine` by [core/CMakeLists.txt:44-58]().

| Source File | Class / Symbol | Role |
|---|---|---|
| `moonshine-c-api.cpp` | C API functions | Public C interface; thin wrappers over `Transcriber` and `IntentRecognizer` |
| `transcriber.cpp` | `Transcriber` | Central pipeline coordinator: VAD → ASR → speaker ID → event emission |
| `moonshine-model.cpp` | `MoonshineModel` | Non-streaming ONNX encoder-decoder inference |
| `moonshine-streaming-model.cpp` | `MoonshineStreamingModel`, `MoonshineStreamingState` | Five-session streaming ONNX inference with KV caching |
| `voice-activity-detector.cpp` | `VoiceActivityDetector` | Segments audio into speech / silence spans |
| `silero-vad.cpp` | `SileroVad` | ONNX wrapper for the Silero VAD model |
| `resampler.cpp` | `resample_audio`, `downsample_audio`, `upsample_audio` | Sample-rate conversion to 16 kHz |
| `speaker-embedding-model.cpp` | `SpeakerEmbeddingModel` | Generates fixed-size speaker embeddings from audio |
| `speaker-embedding-model-data.cpp` | Embedded binary data | Model weights bundled into the library binary |
| `online-clusterer.cpp` | `OnlineClusterer` | Sequential Leader Algorithm for real-time speaker clustering |
| `gemma-embedding-model.cpp` | `GemmaEmbeddingModel` | Text embedding via Gemma ONNX model |
| `intent-recognizer.cpp` | `IntentRecognizer` | Cosine-distance matching of utterances to registered intent phrases |
| `cosine-distance.cpp` | `cosine_distance` | Vector similarity primitive used by `IntentRecognizer` |

Sources: [core/CMakeLists.txt:44-58]()

---

## Component Dependency Diagram

The diagram below maps each major runtime component to its source file and shows compile-time and runtime dependencies between them.

**Diagram: libmoonshine Internal Component Graph**

```mermaid
graph TD
    subgraph "libmoonshine"
        CAPI["moonshine-c-api.cpp\n(C API)"]
        TR["transcriber.cpp\n(Transcriber)"]
        MM["moonshine-model.cpp\n(MoonshineModel)"]
        SM["moonshine-streaming-model.cpp\n(MoonshineStreamingModel)"]
        VAD["voice-activity-detector.cpp\n(VoiceActivityDetector)"]
        SVAD["silero-vad.cpp\n(SileroVad)"]
        RSMP["resampler.cpp\n(resample_audio)"]
        SEM["speaker-embedding-model.cpp\n(SpeakerEmbeddingModel)"]
        SEMD["speaker-embedding-model-data.cpp"]
        OC["online-clusterer.cpp\n(OnlineClusterer)"]
        GEM["gemma-embedding-model.cpp\n(GemmaEmbeddingModel)"]
        IR["intent-recognizer.cpp\n(IntentRecognizer)"]
        CD["cosine-distance.cpp\n(cosine_distance)"]
    end

    subgraph "Utility Libraries"
        ORT["ort-utils\n(OrtSession helpers)"]
        BT["bin-tokenizer\n(BinTokenizer)"]
        MU["moonshine-utils\n(string-utils, debug-utils)"]
    end

    ONNX["ONNX Runtime\n(libonnxruntime)"]

    CAPI --> TR
    CAPI --> IR
    TR --> VAD
    TR --> SM
    TR --> MM
    TR --> SEM
    TR --> OC
    VAD --> SVAD
    VAD --> RSMP
    SVAD --> ORT
    SM --> ORT
    SM --> BT
    MM --> ORT
    MM --> BT
    SEM --> SEMD
    SEM --> RSMP
    IR --> GEM
    IR --> CD
    GEM --> ORT
    GEM --> BT
    ORT --> ONNX
    BT --> MU
    ORT --> MU
```

Sources: [core/CMakeLists.txt:44-161]()

---

## Utility Libraries

Three static libraries are built alongside `libmoonshine` and are not part of its public API.

### `moonshine-utils`

Defined in [core/moonshine-utils/CMakeLists.txt]().

| Source | Contents |
|---|---|
| `string-utils.cpp` | String trimming, `replace_all`, and other text helpers |
| `debug-utils.cpp` | Logging/assertion helpers; Android `log` integration |

Used by `ort-utils` and `bin-tokenizer`.

### `ort-utils`

Wraps the raw ONNX Runtime C API into C++ convenience types. Provides `OrtSession` lifecycle management, tensor creation helpers, and platform-specific library path resolution. See [ONNX Runtime Integration](#2.3) for a full description.

### `bin-tokenizer`

Implements `BinTokenizer` in [core/bin-tokenizer/bin-tokenizer.cpp](). Reads a compact binary file where each token is represented as a length-prefixed byte sequence. Provides:

- `BinTokenizer(const char *path, ...)` — file-based constructor
- `BinTokenizer(const uint8_t *data, size_t size, ...)` — in-memory constructor (used when weights are embedded)
- `tokens_to_text<T>(...)` — converts a token sequence to a UTF-8 string
- `text_to_tokens<T>(...)` — encodes text back to tokens using longest-match search

The `space_string` parameter replaces the ASCII space character with a model-specific sentinel (e.g., `▁`) during encoding.

Sources: [core/bin-tokenizer/bin-tokenizer.cpp:1-82](), [core/moonshine-utils/CMakeLists.txt]()

---

## Resampler

`resampler.cpp` provides three free functions:

| Function | Algorithm |
|---|---|
| `resample_audio` | Dispatches to downsample or upsample based on rates |
| `downsample_audio` | Box (averaging) filter over the input range for each output sample |
| `upsample_audio` | Linear interpolation between adjacent samples |

Both `VoiceActivityDetector` and `SpeakerEmbeddingModel` use this to normalize incoming audio to 16 kHz before inference.

Sources: [core/resampler.cpp:1-87]()

---

## Cosine Distance

`cosine-distance.cpp` provides the `cosine_distance` primitive used by `IntentRecognizer` to compare text embedding vectors. It returns a value in [0, 2] where 0 means identical direction and 2 means opposite.

---

## Major Subsystems

Each subsystem has a dedicated child page with implementation details.

### Voice Activity Detection (VAD)

`VoiceActivityDetector` in `voice-activity-detector.cpp` consumes raw PCM audio and emits `VoiceActivitySegment` structs marking speech boundaries. It delegates ONNX inference to `SileroVad` in `silero-vad.cpp`.

→ See [Voice Activity Detection](#9.1) for threshold parameters, window sizes, and the resampling path.

### Streaming Model

`MoonshineStreamingModel` in `moonshine-streaming-model.cpp` runs five ONNX Runtime sessions (frontend, encoder, adapter, cross KV, decoder KV) and manages `MoonshineStreamingState` KV caches.

→ See [Streaming Model Architecture](#9.2) for session descriptions, KV cache invalidation, and speculative decoding.

### Speaker Identification

`SpeakerEmbeddingModel` in `speaker-embedding-model.cpp` produces embedding vectors from audio frames. `OnlineClusterer` in `online-clusterer.cpp` assigns speaker IDs using the Sequential Leader Algorithm with centroid averaging.

→ See [Speaker Identification](#9.3) for the clustering algorithm, threshold scaling, and `speaker_id` surface on `TranscriptLine`.

### Intent Recognition Engine

`IntentRecognizer` in `intent-recognizer.cpp` embeds utterances with `GemmaEmbeddingModel` and matches them against registered phrases via `cosine_distance`. Results are dispatched through the C API.

→ See [Intent Recognition Engine](#9.4) for embedding generation, threshold configuration, and dispatch mechanics.

---

## Diagram: Source Files Mapped to Subsystems

**Diagram: Source-to-Subsystem Mapping**

```mermaid
graph LR
    subgraph "VAD Subsystem (9.1)"
        SVAD["silero-vad.cpp\n(SileroVad)"]
        VAD["voice-activity-detector.cpp\n(VoiceActivityDetector)"]
        RSMP1["resampler.cpp"]
        VAD --> SVAD
        VAD --> RSMP1
    end

    subgraph "ASR Subsystem (9.2)"
        SM["moonshine-streaming-model.cpp\n(MoonshineStreamingModel)"]
        MM["moonshine-model.cpp\n(MoonshineModel)"]
        BT["bin-tokenizer\n(BinTokenizer)"]
        SM --> BT
        MM --> BT
    end

    subgraph "Speaker ID Subsystem (9.3)"
        SEM["speaker-embedding-model.cpp\n(SpeakerEmbeddingModel)"]
        OC["online-clusterer.cpp\n(OnlineClusterer)"]
        SEMD["speaker-embedding-model-data.cpp"]
        RSMP2["resampler.cpp"]
        SEM --> SEMD
        SEM --> RSMP2
    end

    subgraph "Intent Subsystem (9.4)"
        GEM["gemma-embedding-model.cpp\n(GemmaEmbeddingModel)"]
        IR["intent-recognizer.cpp\n(IntentRecognizer)"]
        CD["cosine-distance.cpp\n(cosine_distance)"]
        IR --> GEM
        IR --> CD
    end

    subgraph "Pipeline Coordinator"
        TR["transcriber.cpp\n(Transcriber)"]
        CAPI["moonshine-c-api.cpp"]
    end

    CAPI --> TR
    TR --> VAD
    TR --> SM
    TR --> MM
    TR --> SEM
    TR --> OC
    CAPI --> IR
```

Sources: [core/CMakeLists.txt:44-58]()

---

## Test Executables

The build system compiles a separate test binary for each major component. These are skipped on Windows shared builds due to symbol export limitations.

| Test Executable | Source |
|---|---|
| `moonshine-c-api-test` | `moonshine-c-api-test.cpp` |
| `moonshine-cpp-test` | `moonshine-cpp-test.cpp` (compiled as C++11 to verify API backwards compatibility) |
| `voice-activity-detector-test` | `voice-activity-detector-test.cpp` |
| `resampler-test` | `resampler-test.cpp` |
| `cosine-distance-test` | `cosine-distance-test.cpp` |
| `transcriber-test` | `transcriber-test.cpp` |
| `intent-recognizer-test` | `intent-recognizer-test.cpp` |
| `gemma-embedding-model-test` | `gemma-embedding-model-test.cpp` |
| `speaker-embedding-model-test` | `speaker-embedding-model-test.cpp` |
| `online-clusterer-test` | `online-clusterer-test.cpp` |

Sources: [core/CMakeLists.txt:163-474]()

---

# Page: Voice Activity Detection

# Voice Activity Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [core/moonshine-utils/string-utils-test.cpp](core/moonshine-utils/string-utils-test.cpp)
- [core/moonshine-utils/string-utils.cpp](core/moonshine-utils/string-utils.cpp)
- [core/moonshine-utils/string-utils.h](core/moonshine-utils/string-utils.h)
- [core/silero-vad-model-data.h](core/silero-vad-model-data.h)
- [core/silero-vad.cpp](core/silero-vad.cpp)
- [core/silero-vad.h](core/silero-vad.h)
- [core/voice-activity-detector-test.cpp](core/voice-activity-detector-test.cpp)
- [core/voice-activity-detector.cpp](core/voice-activity-detector.cpp)
- [core/voice-activity-detector.h](core/voice-activity-detector.h)

</details>



This document explains the role of Voice Activity Detection (VAD) in Moonshine's demo applications, specifically focusing on the `silero-vad` library integration for speech segmentation and efficient real-time processing. VAD is a critical component that enables the live captioning demos to process only speech-containing audio segments, dramatically improving efficiency and reducing hallucinations on silence.

For information about the overall demo architecture, see [Demo Applications](#9). For details on performance tuning of VAD-related parameters, see [Performance Tuning for Demos](#9.5).

## Overview of Voice Activity Detection

Voice Activity Detection is the process of identifying time segments in an audio stream that contain human speech versus silence, background noise, or non-speech audio. In the context of Moonshine's demo applications, VAD serves two critical functions:

1. **Efficiency**: By segmenting audio streams into speech-containing chunks, the transcription model only processes relevant audio, avoiding wasteful inference on silence
2. **Segmentation**: VAD identifies natural pause boundaries in speech, enabling the system to transcribe complete utterances rather than arbitrary time windows

The demo applications use the `silero-vad` library, a lightweight neural network-based VAD that provides accurate speech detection with minimal computational overhead.

**Sources:** [demo/README.md:60-60]()

## Silero-VAD Integration in Demos

The `silero-vad` package is integrated into both live captioning demos as a required dependency. It provides a pre-trained neural VAD model that operates on 16kHz audio and returns speech probability scores for audio segments.

```mermaid
graph TB
    subgraph "Demo Dependencies"
        REQ["requirements.txt"]
        SILERO["silero_vad package"]
        SOUND["sounddevice<br/>(audio capture)"]
        FASTRTC["fastrtc<br/>(WebRTC streaming)"]
    end
    
    subgraph "Live Caption Demos"
        CLI["live_captions.py<br/>(CLI Demo)"]
        WEB["live_captions_web.py<br/>(WebRTC Demo)"]
    end
    
    REQ --> SILERO
    REQ --> SOUND
    REQ --> FASTRTC
    
    CLI --> SILERO
    CLI --> SOUND
    
    WEB --> SILERO
    WEB --> FASTRTC
    
    SILERO --> VAD_LOGIC["Speech Detection Logic"]
    VAD_LOGIC --> SEGMENT["Speech Segment<br/>Identification"]
```

**Silero-VAD Dependency**

| Package | Purpose | Used By |
|---------|---------|---------|
| `silero_vad` | Neural VAD model for speech detection | `live_captions.py`, `live_captions_web.py` |
| `sounddevice` | Microphone audio capture | `live_captions.py` |
| `fastrtc` | WebRTC audio streaming | `live_captions_web.py` |

Note that while `useful-moonshine-onnx` has no PyTorch dependency, the demos introduce this dependency due to `silero-vad`'s PyTorch implementation.

**Sources:** [demo/moonshine-onnx/requirements.txt:1-4](), [demo/README.md:92-92]()

## Speech Segmentation Process

The VAD-driven segmentation process operates on incoming audio streams to identify and extract speech segments. The system maintains an audio buffer that is continuously analyzed by the VAD to detect speech activity boundaries.

```mermaid
sequenceDiagram
    participant AudioIn as "Audio Input<br/>(16kHz stream)"
    participant Buffer as "Audio Buffer"
    participant VAD as "silero-vad<br/>Model"
    participant Segment as "Speech Segmenter"
    participant Moonshine as "Moonshine Model"
    
    Note over AudioIn,Moonshine: Continuous Stream Processing
    
    loop Audio Capture
        AudioIn->>Buffer: "Append audio chunk"
        Buffer->>VAD: "Check speech probability"
        
        alt "Speech Detected (prob > threshold)"
            VAD->>Segment: "Mark as speech"
            Segment->>Segment: "Accumulate speech segment"
            
            alt "Pause Detected"
                Segment->>Moonshine: "Complete segment<br/>(natural boundary)"
                Note over Moonshine: High-quality transcription<br/>cached for final output
            else "Time >= MIN_REFRESH_SECS"
                Segment->>Moonshine: "Truncated segment<br/>(partial speech)"
                Note over Moonshine: Fast partial transcription<br/>for live display
            end
        else "Silence Detected"
            VAD->>Segment: "Mark as silence"
            Note over Segment: No transcription needed
        end
    end
```

The segmentation logic implements two processing paths:

1. **Complete Segments**: When VAD detects a pause after speech, the accumulated audio is sent to Moonshine as a complete utterance. These transcriptions are cached and represent the final, high-quality output.

2. **Partial Segments**: When speech continues beyond `MIN_REFRESH_SECS` without a pause, the system sends a truncated segment for a fast partial transcription, providing immediate feedback to the user.

**Sources:** [demo/README.md:60-61](), [demo/README.md:168-172]()

## VAD-Driven Processing Strategy

The integration between VAD and Moonshine implements a dual-path processing strategy that balances responsiveness with transcription quality. This strategy leverages Moonshine's speed advantage (5x-15x faster than real-time) to enable frequent updates.

```mermaid
flowchart TD
    START["Audio Stream Start"] --> BUFFER["Audio Buffer<br/>(accumulating samples)"]
    
    BUFFER --> VAD_CHECK{"silero-vad<br/>Speech Check"}
    
    VAD_CHECK -->|"No Speech"| BUFFER
    
    VAD_CHECK -->|"Speech Active"| ACCUMULATE["Accumulate Speech<br/>(active segment)"]
    
    ACCUMULATE --> DECISION{"Segment State"}
    
    DECISION -->|"Pause Detected<br/>(natural boundary)"| COMPLETE["Complete Segment<br/>Processing"]
    
    DECISION -->|"Duration >= MIN_REFRESH_SECS<br/>(speech continues)"| TRUNCATE["Truncated Segment<br/>Processing"]
    
    DECISION -->|"Duration < MIN_REFRESH_SECS<br/>(still accumulating)"| ACCUMULATE
    
    COMPLETE --> CACHE["Cache Transcription<br/>(final output)"]
    TRUNCATE --> LIVE["Display Live Caption<br/>(may have errors)"]
    
    CACHE --> OUTPUT["Output on Exit"]
    LIVE --> ACCUMULATE
    
    ACCUMULATE --> MAX_CHECK{"Duration ><br/>MAX_SPEECH_SECS"}
    MAX_CHECK -->|"Yes"| FORCE["Force Segment End"]
    MAX_CHECK -->|"No"| ACCUMULATE
    FORCE --> COMPLETE
```

**Processing Path Characteristics**

| Path | Trigger | Transcription Quality | Purpose |
|------|---------|----------------------|---------|
| Complete Segment | VAD detects pause | High (cached for final output) | Accurate transcription of natural utterances |
| Truncated Segment | `MIN_REFRESH_SECS` elapsed | Lower (may have errors) | Real-time feedback during continuous speech |
| Forced Segment | `MAX_SPEECH_SECS` exceeded | Medium | Prevent excessive context windows |

The cached captions from complete segments are printed on script exit, providing the most accurate transcription results. Truncated speech segments may contain partial or sliced words, leading to unpredictable transcriptions and some hallucinations during live display.

**Sources:** [demo/README.md:168-172](), [demo/README.md:170-172]()

## Configuration Parameters

The VAD-driven processing behavior is controlled by several configuration parameters that determine segmentation timing and model invocation frequency. These parameters can be tuned based on processor speed and application requirements.

**Key Parameters**

| Parameter | Default | Description | Impact |
|-----------|---------|-------------|--------|
| `MIN_REFRESH_SECS` | 0.2s | Minimum time between partial transcriptions | Lower values increase responsiveness but require faster hardware |
| `MAX_SPEECH_SECS` | (configurable) | Maximum duration of accumulated speech | Prevents excessive context windows and slower inference |
| VAD threshold | (silero-vad default) | Speech probability threshold | Higher thresholds reduce false positives but may miss weak speech |

**Tuning for Different Processors**

On slower processors:
- Consider using the `moonshine/tiny` model instead of `moonshine/base`
- Increase `MIN_REFRESH_SECS` if model inference time exceeds the refresh interval
- Reduce `MAX_SPEECH_SECS` to avoid slower inference on longer segments

On faster processors:
- Decrease `MIN_REFRESH_SECS` for more frequent caption updates
- Use `moonshine/base` for improved accuracy

The effectiveness of `MIN_REFRESH_SECS` depends on the model's actual inference time. If inference takes longer than the configured refresh interval, the parameter becomes ineffective.

**Sources:** [demo/README.md:174-182](), [demo/README.md:128-128]()

## Performance Implications

VAD integration provides significant performance benefits by ensuring the Moonshine model processes only speech-containing audio. This architectural decision has multiple positive effects on system performance and transcription quality.

```mermaid
graph LR
    subgraph "Without VAD"
        RAW["Raw Audio<br/>Stream"] --> ALL["Process All<br/>Audio Segments"]
        ALL --> WASTE["Wasteful Inference<br/>on Silence"]
        ALL --> NOISE["Hallucinations<br/>on Non-Speech"]
    end
    
    subgraph "With VAD (silero-vad)"
        STREAM["Raw Audio<br/>Stream"] --> VAD["Speech<br/>Detection"]
        VAD -->|"Speech"| SPEECH["Process Speech<br/>Segments Only"]
        VAD -->|"Silence"| SKIP["Skip Processing"]
        SPEECH --> EFFICIENT["Efficient Resource<br/>Usage"]
        SPEECH --> CLEAN["Clean Transcriptions"]
    end
    
    style WASTE fill:#ffcccc
    style NOISE fill:#ffcccc
    style EFFICIENT fill:#ccffcc
    style CLEAN fill:#ccffcc
```

**Performance Benefits**

1. **Reduced Inference Load**: Only speech segments are transcribed, eliminating wasteful computation on silence and background noise
2. **Natural Segmentation**: VAD-detected pauses provide natural utterance boundaries, improving transcription coherence
3. **Adaptive Processing**: The dual-path strategy (complete vs. truncated segments) adapts to speech patterns, optimizing for both speed and accuracy
4. **Hallucination Reduction**: By not processing silence, VAD prevents the model from generating spurious text on non-speech audio

**Example Performance Metrics**

From a test run on Ubuntu 24.04 with Moonshine Base ONNX:
- Model realtime factor: 27.82x (model processes audio 27.82x faster than playback)
- Mean inference time: 0.14s per segment
- Refresh rate: 0.2s (`MIN_REFRESH_SECS`)
- Number of inferences: 25 (only on speech segments, not continuous audio)

The metrics vary based on speaking style. Speakers with more frequent pauses produce shorter speech segments and lower mean inference times, demonstrating Moonshine's variable-length processing advantage as described in the research paper.

**Sources:** [demo/README.md:129-132](), [demo/README.md:184-186]()

## VAD Error Handling and Edge Cases

The VAD-based segmentation system must handle several edge cases to provide robust real-time transcription:

1. **Speech Truncation**: When speech exceeds `MIN_REFRESH_SECS` without pauses, segments are forcibly truncated. This truncation can slice words, leading to unpredictable transcriptions in live display. The cached complete segments provide correct transcriptions on script exit.

2. **VAD False Positives**: Background noise may occasionally trigger VAD, causing the model to transcribe non-speech audio. The threshold tuning in `silero-vad` helps minimize this.

3. **VAD False Negatives**: Weak or distant speech may not trigger VAD, resulting in missed transcriptions. Proper microphone placement and volume settings are important.

4. **Context Window Management**: `MAX_SPEECH_SECS` prevents indefinite speech accumulation, which would create very long context windows and slow inference times.

The system prioritizes real-time responsiveness, accepting that live captions may contain errors from truncated speech. The final cached output, based on complete VAD-segmented utterances, provides the authoritative transcription.

**Sources:** [demo/README.md:170-172]()

---

# Page: Streaming Model Architecture

# Encoder Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/moonshine-streaming-model.cpp](core/moonshine-streaming-model.cpp)
- [core/moonshine-streaming-model.h](core/moonshine-streaming-model.h)
- [images/lang-chart.png](images/lang-chart.png)

</details>



## Purpose and Scope

This document describes the encoder component of the Moonshine ASR model, which transforms audio features into contextual representations for transcription. The encoder applies a stack of transformer layers with Rotary Position Embeddings (RoPE) to audio features produced by the preprocessing stage.

For information about the audio preprocessing stage that precedes the encoder, see [Audio Preprocessing Pipeline](#7.1). For details about the decoder that consumes encoder outputs, see [Decoder Architecture](#7.3). For in-depth coverage of the RoPE mechanism, see [Rotary Position Embeddings](#7.4).

Sources: [moonshine/model.py:205-237]()

## Architecture Overview

The encoder consists of a stack of transformer layers that process audio features with self-attention and feedforward networks. Each layer applies RoPE to enable position-aware attention without absolute position embeddings. The architecture follows the standard transformer encoder design with pre-normalization and residual connections.

```mermaid
graph TB
    Input["Audio Features<br/>[batch, seq_len, dim]"]
    SeqLen["Sequence Length<br/>(int32 scalar)"]
    
    RoPE["RotaryEmbedding<br/>rot_pos_emb()"]
    PosEmb["Position Embeddings<br/>[seq_len, rot_embed_dim]"]
    
    Layer1["EncoderLayer 0<br/>encoder_layers[0]"]
    Layer2["EncoderLayer 1<br/>encoder_layers[1]"]
    LayerN["EncoderLayer n-1<br/>encoder_layers[n-1]"]
    
    FinalNorm["LayerNormalization<br/>final_norm"]
    Output["Encoder Output<br/>[batch, seq_len, dim]"]
    
    Input --> Layer1
    SeqLen --> RoPE
    RoPE --> PosEmb
    PosEmb --> Layer1
    PosEmb --> Layer2
    PosEmb --> LayerN
    
    Layer1 --> Layer2
    Layer2 -.-> LayerN
    LayerN --> FinalNorm
    FinalNorm --> Output
    
    subgraph "Encoder Class"
        RoPE
        Layer1
        Layer2
        LayerN
        FinalNorm
    end
```

**Figure 1: Encoder Architecture Data Flow**

The encoder processes inputs through multiple layers, with each layer receiving the same position embeddings computed once at the beginning.

Sources: [moonshine/model.py:205-237]()

## Encoder Class

The `Encoder` class implements the complete encoder stack, managing layer construction, position embedding generation, and final normalization.

### Configuration Parameters

| Parameter | Description | tiny Value | base Value |
|-----------|-------------|------------|------------|
| `n_layers` | Number of encoder layers | 6 | 8 |
| `dim` | Model dimension | 288 | 416 |
| `inner_dim` | Attention inner dimension | 288 | 416 |
| `n_head` | Number of attention heads | 8 | 8 |
| `ff_mult` | Feedforward multiplier | 4 | 4 |
| `ff_swiglu` | Use SwiGLU feedforward | False | False |

The `rot_embed_dim` for position embeddings is calculated as `max(inner_dim // n_head // 2, 32)`, yielding 32 dimensions for both model variants.

Sources: [moonshine/model.py:206-207](), [moonshine/model.py:648-656]()

### Encoder Constructor

The encoder initializes its components in the following order:

1. **Rotary Embedding Module**: Creates a `RotaryEmbedding` instance with `rot_embed_dim` dimensions
2. **Encoder Layers**: Constructs `n_layers` instances of `EncoderLayer` with identical configurations
3. **Final Normalization**: Applies `LayerNormalization` after all encoder layers
4. **Model Assembly**: Builds a Keras `Model` that accepts audio features and sequence length, producing normalized encoder outputs

Sources: [moonshine/model.py:205-237]()

### Encoder Inference

The encoder's `__call__` method [moonshine/model.py:236-237]() processes audio through the following steps:

```mermaid
sequenceDiagram
    participant Caller
    participant Encoder
    participant RotaryEmbedding
    participant EncoderLayers
    participant FinalNorm
    
    Caller->>Encoder: __call__(x, seq_len)
    Encoder->>RotaryEmbedding: rot_pos_emb(arange(seq_len))
    RotaryEmbedding-->>Encoder: pos_emb
    
    loop For each layer in encoder_layers
        Encoder->>EncoderLayers: layer(x, pos_emb)
        EncoderLayers-->>Encoder: x (transformed)
    end
    
    Encoder->>FinalNorm: final_norm(x)
    FinalNorm-->>Encoder: outputs
    Encoder-->>Caller: outputs
```

**Figure 2: Encoder Forward Pass Sequence**

Sources: [moonshine/model.py:223-231]()

## EncoderLayer Structure

Each `EncoderLayer` implements a standard transformer encoder block with pre-normalization:

```mermaid
graph TB
    Input["Input x<br/>[batch, seq_len, dim]"]
    PosEmb["Position Embeddings<br/>rot_pos_emb"]
    
    Residual1["Residual Connection"]
    Norm1["LayerNormalization<br/>norm1"]
    Attention["MHAWithRope<br/>self-attention"]
    Add1["Add"]
    
    Residual2["Residual Connection"]
    Norm2["LayerNormalization<br/>norm2"]
    FF["FFSwiGLU or FFLinearGelu<br/>feedforward"]
    Add2["Add"]
    
    Output["Output<br/>[batch, seq_len, dim]"]
    
    Input --> Residual1
    Input --> Norm1
    Norm1 --> Attention
    PosEmb --> Attention
    Attention --> Add1
    Residual1 --> Add1
    
    Add1 --> Residual2
    Add1 --> Norm2
    Norm2 --> FF
    FF --> Add2
    Residual2 --> Add2
    
    Add2 --> Output
```

**Figure 3: EncoderLayer Internal Structure**

### Layer Components

1. **First Normalization** (`norm1`): `LayerNormalization` with `epsilon=1e-5`, no centering, scale only
2. **Self-Attention** (`attention`): `MHAWithRope` instance with `num_heads=n_head` and `key_dim=inner_dim // n_head`
3. **Second Normalization** (`norm2`): Same configuration as `norm1`
4. **Feedforward Network** (`ff`): Either `FFSwiGLU` or `FFLinearGelu` based on `ff_swiglu` parameter

Sources: [moonshine/model.py:124-161]()

### Residual Connections

The layer implements two residual connections:
- After self-attention: `x = attention_output + x`
- After feedforward: `x = ff_output + x`

This follows the pre-normalization pattern where normalization occurs before the transformation, not after.

Sources: [moonshine/model.py:146-154]()

## Multi-Head Attention with RoPE

The `MHAWithRope` class extends Keras's `MultiHeadAttention` to incorporate rotary position embeddings into the attention computation.

### Attention Mechanism

The attention process with RoPE follows these steps:

1. **Linear Projections**: Transform input to query, key, and value
2. **Apply RoPE**: Apply rotary embeddings to query and key vectors
3. **Compute Attention**: Calculate attention scores and weighted values
4. **Output Projection**: Project attention output back to model dimension

```mermaid
graph LR
    Q["Query"]
    K["Key"]
    V["Value"]
    RoPE["rot_pos_emb"]
    
    Q_Dense["_query_dense"]
    K_Dense["_key_dense"]
    V_Dense["_value_dense"]
    
    Q_Rope["apply_rotary_pos_emb"]
    K_Rope["apply_rotary_pos_emb"]
    
    Attn["_compute_attention"]
    Out["_output_dense"]
    Output["Output"]
    
    Q --> Q_Dense
    K --> K_Dense
    V --> V_Dense
    
    Q_Dense --> Q_Rope
    K_Dense --> K_Rope
    
    RoPE --> Q_Rope
    RoPE --> K_Rope
    
    Q_Rope --> Attn
    K_Rope --> Attn
    V_Dense --> Attn
    
    Attn --> Out
    Out --> Output
```

**Figure 4: MHAWithRope Attention Flow**

Sources: [moonshine/model.py:59-79]()

### RoPE Application

The `apply_rotary_pos_emb` function [moonshine/model.py:42-56]() implements partial rotary embeddings following the GPT-J style:

1. Split input into rotated and unrotated portions based on `rot_dim`
2. Apply rotation to the first `rot_dim` dimensions
3. Concatenate rotated and unrotated portions

The rotation is computed as:
```
t_rotated = t * cos(freqs) + rotate_half(t) * sin(freqs)
```

where `rotate_half` swaps and negates pairs of dimensions to implement complex rotation.

Sources: [moonshine/model.py:35-56]()

## Feedforward Networks

The encoder supports two feedforward network architectures, selected via the `ff_swiglu` parameter.

### FFLinearGelu

The standard feedforward network with GELU activation:

| Layer | Operation | Output Dimension |
|-------|-----------|------------------|
| Dense 1 | Linear projection | `dim * ff_mult` |
| GELU | Activation | `dim * ff_mult` |
| Dense 2 | Linear projection | `dim` |

For both tiny and base models with `ff_mult=4`, the intermediate dimension is:
- tiny: 288 × 4 = 1152
- base: 416 × 4 = 1664

Sources: [moonshine/model.py:82-99]()

### FFSwiGLU

The SwiGLU feedforward network (not used in encoder, but available):

| Layer | Operation | Output Dimension |
|-------|-----------|------------------|
| Dense | Linear projection | `dim * ff_mult * 2` |
| Split | Split into `x` and `gate` | `dim * ff_mult` each |
| SiLU | Activation on `gate` | `dim * ff_mult` |
| Multiply | `x * silu(gate)` | `dim * ff_mult` |
| Dense | Linear projection | `dim` |

The SwiGLU variant uses gated linear units with SiLU (Swish) activation, providing stronger non-linearity.

Sources: [moonshine/model.py:102-121]()

## Model Configurations

The Moonshine architecture defines two encoder variants with different capacity:

### Tiny Model (moonshine/tiny)

```python
Encoder(
    n_layers=6,
    dim=288,
    inner_dim=288,
    n_head=8,
    ff_mult=4,
    ff_swiglu=False
)
```

- **Total Parameters**: Approximately 27M (across entire model)
- **Encoder Layers**: 6 transformer layers
- **Hidden Size**: 288 dimensions
- **Attention Heads**: 8 heads (36 dimensions per head)
- **Feedforward**: FFLinearGelu with 1152 intermediate dimensions
- **RoPE Dimension**: 32

Sources: [moonshine/model.py:652-655]()

### Base Model (moonshine/base)

```python
Encoder(
    n_layers=8,
    dim=416,
    inner_dim=416,
    n_head=8,
    ff_mult=4,
    ff_swiglu=False
)
```

- **Total Parameters**: Approximately 62M (across entire model)
- **Encoder Layers**: 8 transformer layers
- **Hidden Size**: 416 dimensions
- **Attention Heads**: 8 heads (52 dimensions per head)
- **Feedforward**: FFLinearGelu with 1664 intermediate dimensions
- **RoPE Dimension**: 32

Sources: [moonshine/model.py:648-651]()

### Configuration Comparison

| Aspect | Tiny | Base | Ratio |
|--------|------|------|-------|
| Encoder Layers | 6 | 8 | 1.33× |
| Model Dimension | 288 | 416 | 1.44× |
| Per-Head Dimension | 36 | 52 | 1.44× |
| FF Intermediate | 1152 | 1664 | 1.44× |
| Total Parameters | 27M | 62M | 2.30× |

The base model provides significantly more capacity while maintaining the same number of attention heads.

Sources: [moonshine/model.py:647-656]()

## Complete Data Flow

The following diagram shows the complete encoder data flow from audio features to encoder outputs:

```mermaid
flowchart TB
    AudioFeatures["Audio Features<br/>from AudioPreprocessor<br/>[batch, seq_len, 288/416]"]
    SeqLenInput["Sequence Length<br/>[1] (int32)"]
    
    subgraph EncoderClass["Encoder"]
        Arange["Arange()<br/>generates position indices"]
        RotEmb["RotaryEmbedding<br/>rot_embed_dim=32"]
        PosEmb["Position Embeddings<br/>[seq_len, 32]"]
        
        subgraph Layer0["EncoderLayer 0"]
            L0_Norm1["norm1"]
            L0_Attn["MHAWithRope"]
            L0_Norm2["norm2"]
            L0_FF["FFLinearGelu"]
        end
        
        subgraph Layer1["EncoderLayer 1"]
            L1_Norm1["norm1"]
            L1_Attn["MHAWithRope"]
            L1_Norm2["norm2"]
            L1_FF["FFLinearGelu"]
        end
        
        LayerDots["..."]
        
        subgraph LayerN["EncoderLayer n-1"]
            LN_Norm1["norm1"]
            LN_Attn["MHAWithRope"]
            LN_Norm2["norm2"]
            LN_FF["FFLinearGelu"]
        end
        
        FinalNorm["final_norm<br/>LayerNormalization"]
    end
    
    EncoderOutput["Encoder Output<br/>[batch, seq_len, 288/416]"]
    
    AudioFeatures --> L0_Norm1
    SeqLenInput --> Arange
    Arange --> RotEmb
    RotEmb --> PosEmb
    
    PosEmb --> L0_Attn
    L0_Norm1 --> L0_Attn
    L0_Attn --> L0_Norm2
    L0_Norm2 --> L0_FF
    L0_FF --> L1_Norm1
    
    PosEmb --> L1_Attn
    L1_Norm1 --> L1_Attn
    L1_Attn --> L1_Norm2
    L1_Norm2 --> L1_FF
    L1_FF --> LayerDots
    
    LayerDots --> LN_Norm1
    PosEmb --> LN_Attn
    LN_Norm1 --> LN_Attn
    LN_Attn --> LN_Norm2
    LN_Norm2 --> LN_FF
    LN_FF --> FinalNorm
    
    FinalNorm --> EncoderOutput
```

**Figure 5: Complete Encoder Data Flow**

Key characteristics:
1. Position embeddings are computed once and shared across all layers
2. Each layer applies pre-normalization before transformations
3. Residual connections (not shown) bypass each transformation
4. The same RoPE embeddings are broadcast to all attention operations

Sources: [moonshine/model.py:205-237](), [moonshine/model.py:124-161]()

## Weight Loading

The encoder weights are loaded from HuggingFace Hub using the `_load_weights` method in the `Moonshine` class. The encoder weights file is named `encoder.weights.h5` and contains all parameters for the encoder layers and final normalization.

The weight loading follows this structure:
1. Download `encoder.weights.h5` from HuggingFace Hub
2. Load weights into `encoder.encoder` Model instance
3. Weights are automatically distributed to all layers based on layer names

Sources: [moonshine/model.py:605-608](), [moonshine/model.py:636-644]()

---

# Page: Speaker Identification

# Speaker Identification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/online-clusterer-test.cpp](core/online-clusterer-test.cpp)
- [core/online-clusterer.cpp](core/online-clusterer.cpp)
- [core/online-clusterer.h](core/online-clusterer.h)
- [core/speaker-embedding-model-test.cpp](core/speaker-embedding-model-test.cpp)
- [core/speaker-embedding-model.cpp](core/speaker-embedding-model.cpp)
- [core/speaker-embedding-model.h](core/speaker-embedding-model.h)
- [scripts/eval-speaker-id.py](scripts/eval-speaker-id.py)
- [test-assets/speaker-embedding-model.ort](test-assets/speaker-embedding-model.ort)
- [test-assets/two_cities_16k.wav](test-assets/two_cities_16k.wav)

</details>



This page covers the internal C++ components that implement real-time speaker diarization in Moonshine Voice: the `SpeakerEmbeddingModel` class that converts audio to speaker embeddings and the `OnlineClusterer` class that groups embeddings into speaker identities. The resulting `speaker_id` field is exposed on `TranscriptLine` objects emitted through the event system (see [Event System](#4.4)). For the Python API surface and how to consume speaker IDs from application code, see [Transcriber](#4.1). For the evaluation tooling used to measure Diarization Error Rate, see [Benchmarking and Evaluation](#12).

---

## Overview

Speaker identification in Moonshine Voice works in two stages executed per completed speech segment:

1. **Embedding extraction** — the raw audio for the segment is passed through `SpeakerEmbeddingModel`, which runs an ONNX session and produces a fixed-size 512-dimensional embedding vector that encodes the speaker's vocal characteristics.
2. **Online clustering** — the embedding is passed to `OnlineClusterer`, which compares it against known speaker centroids using cosine distance and either assigns the segment to an existing speaker or creates a new one. The returned `uint64_t` cluster ID becomes the `speaker_id` on the `TranscriptLine`.

Because clustering happens incrementally with no buffering of past audio, the system adds no latency beyond the per-segment embedding inference.

**Pipeline diagram: Speaker Identification**

```mermaid
flowchart LR
    A["VAD segment\n(float* audio)"] --> B["SpeakerEmbeddingModel\ncalculate_embedding()"]
    B --> C["embedding\n(vector<float>, size=512)"]
    C --> D["OnlineClusterer\nembed_and_cluster()"]
    D --> E["speaker_id\n(uint64_t)"]
    E --> F["TranscriptLine\n.speaker_id"]
```

Sources: [core/speaker-embedding-model.h:1-38](), [core/online-clusterer.h:1-33](), [core/online-clusterer.cpp:1-20]()

---

## SpeakerEmbeddingModel

`SpeakerEmbeddingModel` (declared in `core/speaker-embedding-model.h`) wraps a single ONNX Runtime session that runs a speaker embedding model.

### Constants

| Constant | Value | Meaning |
|---|---|---|
| `ideal_input_size` | `80000` samples | Preferred input length (5 seconds at 16 kHz) |
| `embedding_size` | `512` | Output embedding dimensionality |
| `input_sample_rate` | `16000` Hz | Required sample rate for input audio |

Sources: [core/speaker-embedding-model.h:13-15]()

### Loading

Two load paths are available:

- `load(const char* path)` — loads a model from a filesystem path using `ort_session_from_path`, which memory-maps the file on non-Windows platforms.
- `load_from_memory(const uint8_t* data, size_t size)` — loads from a byte buffer using `ort_session_from_memory`.

The model file is expected to be in ORT format (`session.load_model_format = ORT`). The session is configured with `ORT_ENABLE_EXTENDED` graph optimization and `session.use_ort_model_bytes_directly = 1` to allow zero-copy model loading.

Sources: [core/speaker-embedding-model.cpp:50-65](), [core/speaker-embedding-model.cpp:13-35]()

### `calculate_embedding`

```
int calculate_embedding(const float* input_audio_data,
                        size_t input_audio_data_size,
                        std::vector<float>* out_embedding)
```

**Short audio padding**: If `input_audio_data_size < ideal_input_size` (80 000 samples), the function repeats the audio cyclically to fill a buffer of exactly `ideal_input_size` samples before running inference. This ensures the model always receives a full-length input regardless of VAD segment duration.

The session is called with:
- Input name: `"waveform"`, shape `[1, input_audio_data_size]`
- Output name: `"embeddings"`

The output tensor is read back into `out_embedding`, which will have exactly 512 elements on success.

Sources: [core/speaker-embedding-model.cpp:67-114]()

**Class and session structure diagram**

```mermaid
classDiagram
    class SpeakerEmbeddingModel {
        +ideal_input_size: size_t = 80000
        +embedding_size: size_t = 512
        +input_sample_rate: int32_t = 16000
        -ort_api: OrtApi*
        -ort_env: OrtEnv*
        -ort_session_options: OrtSessionOptions*
        -ort_memory_info: OrtMemoryInfo*
        -embedding_session: OrtSession*
        -embedding_mmapped_data: char*
        +load(path: char*) int
        +load_from_memory(data: uint8_t*, size: size_t) int
        +calculate_embedding(audio: float*, size: size_t, out: vector~float~*) int
    }
```

Sources: [core/speaker-embedding-model.h:12-38]()

---

## OnlineClusterer

`OnlineClusterer` (declared in `core/online-clusterer.h`) implements the **Sequential Leader Algorithm** with incremental centroid updating. It is designed for streaming use: embeddings arrive one at a time and each is assigned to a speaker cluster immediately.

### Data Structures

```
struct OnlineClustererOptions {
  size_t embedding_size = 512;
  float threshold = 0.8f;
};

struct Cluster {
  uint64_t id;
  std::vector<float> centroid;
  size_t sample_count = 0;
};
```

The clusterer maintains a `std::map<uint64_t, Cluster> clusters` internally. Cluster IDs are random `uint64_t` values generated at creation time using `std::mt19937_64`.

Sources: [core/online-clusterer.h:10-33]()

### `embed_and_cluster`

```
uint64_t embed_and_cluster(const std::vector<float>& embedding,
                           float audio_duration)
```

This is the sole public method beyond the constructor. It performs:

1. **Find closest cluster** — iterate all known clusters, compute `cosine_distance(embedding, cluster.centroid)`, track the minimum distance and corresponding cluster ID.
2. **Apply duration-scaled threshold** — determine the effective threshold based on `audio_duration`.
3. **Assign or create** — if the minimum distance is below the threshold, update the matching cluster's centroid; otherwise create a new cluster.
4. **Update `previous_cluster_id`** — store the assigned cluster for use in future calls.
5. **Return** the assigned cluster ID.

Sources: [core/online-clusterer.cpp:77-143]()

### Duration-Based Threshold Scaling

Short speech segments are unreliable for speaker disambiguation. The algorithm scales the effective threshold based on `audio_duration`:

| `audio_duration` | Effective threshold |
|---|---|
| `> 3.0 s` | `options.threshold` (default `0.8`) |
| `2.0–3.0 s` | Linear interpolation between `0.8` and `1.5` |
| `1.0–2.0 s` | `1.5` (maximum — very permissive, will not create new clusters easily) |
| `< 1.0 s` | Returns `previous_cluster_id` immediately if one exists; otherwise uses `1.5` |

The constants are defined inline in `embed_and_cluster`:

```
constexpr float scale_min = 2.0f;
constexpr float scale_max = 3.0f;
constexpr float duration_min = 1.0f;
constexpr float threshold_max = 1.5f;
```

This means very short segments are always placed in the nearest cluster (or the previous speaker's cluster), preventing fragmentation from brief utterances. This optimization reduced average speaker confusion from 30.67% to 26.44% in evaluation.

Sources: [core/online-clusterer.cpp:97-118]()

### Centroid Updating

When an embedding is assigned to an existing cluster with `sample_count = n`, the centroid is updated using a running weighted average:

```
scale_old = n / (n + 1)
scale_new = 1 / (n + 1)
centroid[i] = scale_old * centroid[i] + scale_new * embedding[i]
sample_count++
```

This is an O(embedding_size) operation with no memory growth beyond the centroid vector.

Sources: [core/online-clusterer.cpp:120-131]()

### Previous Cluster Bias

The `previous_cluster_id` / `has_previous_cluster` pair tracks the last assigned cluster. For segments shorter than 1.0 second, the previous speaker's ID is returned directly without any distance computation. This reflects the intuition that very short segments are almost certainly from the same speaker as the immediately preceding one.

Sources: [core/online-clusterer.cpp:113-116](), [core/online-clusterer.h:25-26]()

---

## Algorithm Flow

**`embed_and_cluster` decision logic**

```mermaid
flowchart TD
    A["embed_and_cluster(embedding, audio_duration)"] --> B["Compute cosine_distance\nto all cluster centroids"]
    B --> C["Determine current_threshold\nbased on audio_duration"]
    C --> D{"audio_duration\n< 1.0s AND\nhas_previous_cluster?"}
    D -- "Yes" --> E["Return previous_cluster_id"]
    D -- "No" --> F{"found_cluster AND\nmin_distance < current_threshold?"}
    F -- "Yes" --> G["Update centroid\n(running average)\nincrement sample_count"]
    F -- "No" --> H["Create new Cluster\nwith random uint64 id\ncentroid = embedding\nsample_count = 1"]
    G --> I["Update previous_cluster_id"]
    H --> I
    I --> J["Return cluster_id"]
```

Sources: [core/online-clusterer.cpp:77-143]()

---

## Algorithm Strengths and Limitations

The implementation comments in `core/online-clusterer.cpp` explicitly document the trade-offs:

| Property | Detail |
|---|---|
| Time complexity | O(n) per call, single pass (n = number of known clusters) |
| Memory footprint | Only centroids and counts are stored, not raw embeddings |
| Order dependence | Cluster assignment depends on arrival order of segments |
| No cluster merging | Two clusters accidentally created for the same speaker will never merge |
| Centroid drift | Running-average centroid moves over time, potentially causing reassignment inconsistency |
| Threshold sensitivity | `threshold = 0.8` is the primary tuning parameter controlling over- vs. under-segmentation |

Sources: [core/online-clusterer.cpp:40-70]()

---

## Evaluation

The script `scripts/eval-speaker-id.py` measures Diarization Error Rate (DER) using the `pyannote.metrics` library against the `diarizers-community/callhome` dataset.

The evaluation loop:
1. Creates a fresh `Transcriber` per audio sample (to avoid cross-sample speaker memory).
2. Feeds the full audio array via `transcriber.add_audio()`.
3. Compares `line.speaker_index` on `TranscriptLine` objects against ground-truth `timestamps_start`/`timestamps_end`/`speakers` fields.

Baseline and post-optimization numbers recorded in the script:

| Configuration | Average speaker confusion |
|---|---|
| Initial v1 | 30.67% |
| With short-segment threshold scaling | 26.44% |

Sources: [scripts/eval-speaker-id.py:1-99]()

---

## Integration with the Processing Pipeline

The diagram below maps the C++ types involved in the speaker identification path through the broader system.

```mermaid
flowchart LR
    subgraph "core"
        VAD["VoiceActivityDetector\n(vad segment)"]
        SEM["SpeakerEmbeddingModel\nembedding_session: OrtSession*"]
        OC["OnlineClusterer\nclusters: map&lt;uint64_t, Cluster&gt;"]
    end
    subgraph "Output"
        TL["TranscriptLine\n.speaker_id: uint64_t"]
    end
    VAD -- "float* audio\nsize_t n_samples" --> SEM
    SEM -- "vector&lt;float&gt; embedding\n(size=512)" --> OC
    OC -- "uint64_t cluster_id" --> TL
```

Sources: [core/speaker-embedding-model.h:12-38](), [core/online-clusterer.h:21-33](), [core/online-clusterer.cpp:77-143]()

---

# Page: Intent Recognition Engine

# Intent Recognition Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/cosine-distance-test.cpp](core/cosine-distance-test.cpp)
- [core/cosine-distance.cpp](core/cosine-distance.cpp)
- [core/cosine-distance.h](core/cosine-distance.h)
- [core/embedding-model.h](core/embedding-model.h)
- [core/gemma-embedding-model-test.cpp](core/gemma-embedding-model-test.cpp)
- [core/gemma-embedding-model.h](core/gemma-embedding-model.h)
- [core/intent-recognizer-test.cpp](core/intent-recognizer-test.cpp)
- [core/intent-recognizer.cpp](core/intent-recognizer.cpp)
- [core/intent-recognizer.h](core/intent-recognizer.h)
- [examples/python/intent_recognition.py](examples/python/intent_recognition.py)
- [python/src/moonshine_voice/intent_recognizer.py](python/src/moonshine_voice/intent_recognizer.py)
- [test-assets/intent.wav](test-assets/intent.wav)

</details>



This page describes the internal C++ implementation of the intent recognition subsystem: the `IntentRecognizer` class, the `GemmaEmbeddingModel` that produces text embeddings, and the cosine similarity computation used for intent matching. It covers how trigger phrases are stored, how utterances are compared against them, and how results are dispatched through the C API.

For the public Python API surface (`IntentRecognizer`, `register_intent`, `process_utterance`, `IntentMatch`), see [4.5](). For the C API functions (`moonshine_create_intent_recognizer`, etc.), see [7.2](). For the embedding model download and quantization variants, see [8.4]().

---

## Architecture Overview

The intent recognition engine is a three-layer stack:

**Class hierarchy diagram**
```mermaid
classDiagram
    class EmbeddingModel {
        <<abstract>>
        +get_embeddings(text) vector~float~
        +get_similarity(a, b) float
        +get_similarity(text, embedding) float
        +get_similarity(emb_a, emb_b) float
        -cosine_similarity(a, b) float
    }

    class GemmaEmbeddingModel {
        -OrtSession* session_
        -BinTokenizer* tokenizer_
        -GemmaEmbeddingConfig config_
        -mutex_ mutex_
        +load(model_dir, model_variant) int
        +load_from_memory(...) int
        +get_embeddings(text) vector~float~
        +get_embeddings_with_prefix(text, prefix) vector~float~
        +get_query_embeddings(query) vector~float~
        +get_document_embeddings(document) vector~float~
        +truncate_embedding(embedding, target_dim) vector~float~
        +is_loaded() bool
        -tokenize(text) vector~int64_t~
        -run_inference(input_ids, mask) vector~float~
        -normalize_embedding(embedding) void
    }

    class IntentRecognizer {
        -unique_ptr~EmbeddingModel~ embedding_model_
        -vector~Intent~ intents_
        -float threshold_
        -mutex_ mutex_
        -vector~uint64_t~ processed_line_ids_
        +register_intent(trigger_phrase, callback) void
        +unregister_intent(trigger_phrase) bool
        +process_utterance(utterance) bool
        +process_transcript(transcript_t*) void
        +set_threshold(threshold) void
        +get_threshold() float
        +get_intent_count() size_t
        +clear_intents() void
        -find_best_intent(utterance, out_similarity) Intent*
    }

    class Intent {
        +string trigger_phrase
        +vector~float~ embedding
        +IntentCallback callback
    }

    EmbeddingModel <|-- GemmaEmbeddingModel
    IntentRecognizer --> EmbeddingModel : owns
    IntentRecognizer --> Intent : stores many
```

Sources: [core/embedding-model.h:1-90](), [core/gemma-embedding-model.h:1-181](), [core/intent-recognizer.h:1-160]()

---

## GemmaEmbeddingModel

`GemmaEmbeddingModel` is defined in [core/gemma-embedding-model.h]() and implements the `EmbeddingModel` abstract interface from [core/embedding-model.h](). It wraps a single ONNX Runtime `OrtSession` and a `BinTokenizer` to produce fixed-size floating-point vectors from text input.

### Configuration

| Parameter | Value | Description |
|---|---|---|
| `embedding_dim` | 768 | Output vector dimension |
| `max_seq_length` | 2048 | Maximum tokenized length |
| `vocab_size` | 262144 | Tokenizer vocabulary size |
| `bos_token_id` | 2 | Beginning-of-sequence token |
| `eos_token_id` | 1 | End-of-sequence token |
| `pad_token_id` | 0 | Padding token |

Sources: [core/gemma-embedding-model.h:17-24]()

### Model Loading

`GemmaEmbeddingModel::load()` takes a directory path and a variant string (`"fp32"`, `"fp16"`, `"q8"`, `"q4"`, `"q4f16"`). It locates the correct `.onnx` file in that directory and a `tokenizer.bin` file. Alternatively, `load_from_memory()` accepts raw byte buffers for environments where file I/O is restricted.

The model uses `MoonshineOrtAllocator` and the ONNX Runtime C API (`OrtSession`, `OrtEnv`, `OrtSessionOptions`, `OrtMemoryInfo`) — consistent with the rest of the C++ core. See [2.3]() for the ONNX Runtime integration pattern.

Sources: [core/gemma-embedding-model.h:46-63]()

### Inference Pipeline

**Embedding generation flow**
```mermaid
flowchart LR
    text["text: string"] --> tokenize["tokenize(text)\nBinTokenizer"]
    tokenize --> ids["input_ids: vector&lt;int64_t&gt;"]
    tokenize --> mask["attention_mask: vector&lt;int64_t&gt;"]
    ids --> inference["run_inference(input_ids, mask)\nOrtSession"]
    mask --> inference
    inference --> raw["raw output tensor\n768-dim float"]
    raw --> normalize["normalize_embedding()\nL2 norm to unit length"]
    normalize --> embedding["embedding: vector&lt;float&gt;\nunit-norm, 768-dim"]
```

Sources: [core/gemma-embedding-model.h:160-178](), [core/gemma-embedding-model-test.cpp:38-44]()

The output embedding is always L2-normalized to unit length. This means all similarity comparisons reduce to a simple dot product — the magnitude difference between embeddings is removed, and only directional similarity matters.

### Embedding Prefixes

The model supports task-conditioned embeddings through text prefixes:

| Method | Prefix applied |
|---|---|
| `get_embeddings()` | none |
| `get_query_embeddings()` | `"task: search result \| query: "` |
| `get_document_embeddings()` | `"title: none \| text: "` |

For intent recognition, `get_embeddings()` without a prefix is used — intent trigger phrases and utterances are treated symmetrically.

Sources: [core/gemma-embedding-model.h:138-141]()

### MRL Truncation

`GemmaEmbeddingModel::truncate_embedding()` supports Matryoshka Representation Learning (MRL) truncation: the full 768-dim embedding is sliced to 128, 256, or 512 dimensions and then renormalized. This is not used in the intent recognition path but is available for memory-constrained retrieval applications.

Sources: [core/gemma-embedding-model.h:99-103](), [core/gemma-embedding-model-test.cpp:99-124]()

---

## IntentRecognizer C++ Internals

The `IntentRecognizer` class is defined in [core/intent-recognizer.h]() and implemented in [core/intent-recognizer.cpp]().

### Data Structures

```
IntentRecognizerOptions
├── model_path: string         // directory with .onnx + tokenizer.bin
├── model_arch: EmbeddingModelArch  // currently only GEMMA_300M = 0
├── model_variant: string      // "fp32", "fp16", "q8", "q4", "q4f16"
└── threshold: float           // default 0.7

Intent
├── trigger_phrase: string     // canonical phrase registered by user
├── embedding: vector<float>   // pre-computed 768-dim embedding
└── callback: IntentCallback   // function<void(string, float)>
```

Sources: [core/intent-recognizer.h:17-52]()

### Construction

[core/intent-recognizer.cpp:30-33]() — The constructor calls the file-local `create_embedding_model()` factory function, which reads `options.model_arch` and constructs the appropriate `EmbeddingModel` subclass (currently only `GemmaEmbeddingModel`). The `EmbeddingModel` is owned via `std::unique_ptr`.

### Intent Registration

When `register_intent(trigger_phrase, callback)` is called [core/intent-recognizer.cpp:37-57]():

1. Acquires `mutex_`.
2. Searches `intents_` for an existing entry with the same `trigger_phrase`.
3. If found, updates its `callback` and recomputes its `embedding`.
4. If not found, constructs a new `Intent`, calls `embedding_model_->get_embeddings(trigger_phrase)` to precompute and store the embedding, then appends it.

The embedding is computed once at registration time — not at matching time. This amortizes the cost across all future utterances.

### Utterance Processing

**`process_utterance()` execution path**
```mermaid
flowchart TD
    call["process_utterance(utterance)"] --> empty{"utterance.empty()"}
    empty -->|yes| ret_false["return false"]
    empty -->|no| find["find_best_intent(utterance, similarity)"]
    find --> embed_utt["embedding_model_->get_embeddings(utterance)"]
    embed_utt --> loop["for each Intent in intents_"]
    loop --> sim["embedding_model_->get_similarity(utterance_emb, intent.embedding)"]
    sim --> best{"better than best_similarity?"}
    best -->|yes| update["best_intent = &intent\nbest_similarity = similarity"]
    update --> loop
    best -->|no| loop
    loop --> done["return best_intent, out_similarity"]
    done --> threshold{"similarity >= threshold_?"}
    threshold -->|no| return_false2["return false"]
    threshold -->|yes| invoke["best_intent->callback(utterance, similarity)"]
    invoke --> return_true["return true"]
```

Sources: [core/intent-recognizer.cpp:75-178]()

The key design decision: only the best-matching intent fires, never multiple intents for a single utterance. If the best similarity is below `threshold_`, no callback is invoked.

### Transcript Integration

`process_transcript(const transcript_t *transcript)` [core/intent-recognizer.cpp:92-122]() provides direct integration with the C transcriber output:

- Iterates over all `transcript_line_t` entries in the transcript.
- Skips incomplete lines (`line.is_complete == false`).
- Tracks processed line IDs in `processed_line_ids_` (a `vector<uint64_t>`) to prevent double-firing.
- Calls `process_utterance()` on each newly-completed line's text.

This is how the C API-level `IntentRecognizer` hooks into the transcription pipeline without going through the event system.

### Thread Safety

All public methods that read or write `intents_`, `threshold_`, or `processed_line_ids_` acquire `mutex_` (a `mutable std::mutex`). `get_embeddings()` on `GemmaEmbeddingModel` also has its own internal mutex for the ONNX session.

Sources: [core/intent-recognizer.h:143-148](), [core/intent-recognizer.cpp:39-152]()

---

## Similarity Computation

The `EmbeddingModel` base class provides `get_similarity()` overloads [core/embedding-model.h:29-56]() that compute cosine similarity inline:

```
cosine_similarity(a, b) = (a · b) / (||a|| * ||b||)
```

Because `GemmaEmbeddingModel` normalizes all embeddings to unit length, this reduces to a plain dot product. The result is in the range `[-1, 1]`, where `1.0` means identical direction (exact semantic match) and `0.0` means orthogonal.

A separate utility, `cosine_distance()` in [core/cosine-distance.h]() / [core/cosine-distance.cpp](), computes `1 - cosine_similarity`. It is used in the speaker identification subsystem (see [9.3]()) but **not** in the intent recognition path. The intent recognizer uses the `get_similarity()` methods directly on `EmbeddingModel`.

**Similarity vs. threshold mapping**
```mermaid
flowchart LR
    A["trigger_phrase embedding\nvector&lt;float&gt; 768-dim\npre-computed at register_intent()"]
    B["utterance embedding\nvector&lt;float&gt; 768-dim\ncomputed at process_utterance()"]
    C["cosine_similarity()\n= dot product (unit vectors)"]
    D["similarity score\nfloat in -1..1"]
    E{"score >= threshold_\ndefault 0.7"}
    F["IntentCallback(utterance, similarity)"]
    G["no match"]

    A --> C
    B --> C
    C --> D --> E
    E -->|yes| F
    E -->|no| G
```

Sources: [core/embedding-model.h:65-87](), [core/cosine-distance.cpp:1-32](), [core/intent-recognizer.cpp:150-177]()

### Threshold Guidance

From the test suite [core/intent-recognizer-test.cpp:263-376]():

| Threshold | Behavior |
|---|---|
| `0.5` | Broad matching; higher false-positive rate |
| `0.6` | Recommended default for most use cases |
| `0.7` | Conservative; reduces false positives |
| `0.8+` | Strict; may miss valid paraphrases |

Exact phrase matches (e.g., utterance == trigger phrase) produce similarity `>= 0.95`. Semantic paraphrases (e.g., "switch on the lights" for "turn on the lights") typically fall in the `0.65–0.85` range.

---

## C API Surface

The C API (`moonshine-c-api.h`) exposes the `IntentRecognizer` behind an integer handle. The Python wrapper in [python/src/moonshine_voice/intent_recognizer.py:110-167]() declares the full ctypes signatures:

| C function | Handle type | Purpose |
|---|---|---|
| `moonshine_create_intent_recognizer` | returns `int32` | Construct and load model |
| `moonshine_free_intent_recognizer` | `int32` | Destroy and release |
| `moonshine_register_intent` | `int32` | Add trigger phrase + C callback |
| `moonshine_unregister_intent` | `int32` | Remove trigger phrase |
| `moonshine_process_utterance` | `int32` | Match utterance, fire callback |
| `moonshine_set_intent_threshold` | `int32` | Update threshold at runtime |
| `moonshine_get_intent_threshold` | `int32` | Read current threshold |
| `moonshine_get_intent_count` | `int32` | Count registered intents |
| `moonshine_clear_intents` | `int32` | Remove all intents |

The C callback signature passed to `moonshine_register_intent` is:

```
void callback(void *user_data, const char *trigger_phrase, const char *utterance, float similarity)
```

This differs from the C++ `IntentCallback` (which only takes `utterance` and `similarity`); the C API adds `trigger_phrase` and `user_data` for use in multiplexed callback scenarios.

Sources: [python/src/moonshine_voice/intent_recognizer.py:27-33](), [python/src/moonshine_voice/intent_recognizer.py:110-167]()

---

## Python Wrapper

`IntentRecognizer` in [python/src/moonshine_voice/intent_recognizer.py]() wraps the C API handle and also subclasses `TranscriptEventListener`, making it usable in two modes.

**Two usage modes**
```mermaid
flowchart TD
    subgraph "Standalone mode"
        A1["IntentRecognizer.__init__()"]
        A2["register_intent(phrase, handler)"]
        A3["process_utterance(utterance)"]
        A4["IntentCallback fires"]
        A1 --> A2 --> A3 --> A4
    end

    subgraph "TranscriptEventListener mode"
        B1["transcriber.add_listener(recognizer)"]
        B2["LineCompleted event"]
        B3["on_line_completed(event)"]
        B4["process_utterance(event.line.text.strip())"]
        B5["IntentCallback fires"]
        B1 --> B2 --> B3 --> B4 --> B5
    end
```

Sources: [python/src/moonshine_voice/intent_recognizer.py:45-62](), [python/src/moonshine_voice/intent_recognizer.py:325-349]()

### Callback Bridging

Because ctypes callbacks must remain alive for the duration of use, the Python layer stores two dictionaries:

- `_handlers: Dict[str, IntentHandler]` — the Python-side per-phrase callable
- `_c_callbacks: Dict[str, _INTENT_CALLBACK]` — the ctypes function object, preventing garbage collection

When the C layer fires a callback, the `c_callback` closure [python/src/moonshine_voice/intent_recognizer.py:209-221]() decodes the C strings from UTF-8, dispatches to the per-phrase `_handlers` entry, and also calls `_on_intent_callback` (set via `set_on_intent()`) if one is registered.

### `set_on_intent()`

An optional general-purpose callback that receives an `IntentMatch` dataclass for every recognized intent, regardless of which trigger phrase matched. Useful when all intents share a single handler and the caller inspects `IntentMatch.trigger_phrase` to discriminate.

```python
@dataclass
class IntentMatch:
    trigger_phrase: str
    utterance: str
    similarity: float
```

Sources: [python/src/moonshine_voice/intent_recognizer.py:36-43](), [python/src/moonshine_voice/intent_recognizer.py:310-321]()

---

## End-to-End Data Flow

**From audio to intent dispatch**
```mermaid
sequenceDiagram
    participant mic as "MicTranscriber"
    participant vad as "VoiceActivityDetector"
    participant asr as "MoonshineStreamingModel"
    participant trans as "Transcriber"
    participant ir as "IntentRecognizer\n(on_line_completed)"
    participant gemma as "GemmaEmbeddingModel\n(OrtSession)"
    participant cb as "IntentCallback"

    mic->>vad: "raw audio chunks"
    vad->>asr: "voiced segments"
    asr->>trans: "LineCompleted event"
    trans->>ir: "on_line_completed(LineCompleted)"
    ir->>ir: "process_utterance(line.text)"
    ir->>gemma: "get_embeddings(utterance)"
    gemma-->>ir: "vector<float> 768-dim"
    ir->>ir: "find_best_intent(): cosine_similarity vs stored embeddings"
    ir->>cb: "callback(utterance, similarity) if score >= threshold_"
```

Sources: [python/src/moonshine_voice/intent_recognizer.py:325-339](), [core/intent-recognizer.cpp:75-90](), [core/intent-recognizer.cpp:150-177]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.gradle.kts](build.gradle.kts)
- [core/CMakeLists.txt](core/CMakeLists.txt)
- [core/gemma-embedding-model.cpp](core/gemma-embedding-model.cpp)
- [examples/android/Transcriber/gradle/libs.versions.toml](examples/android/Transcriber/gradle/libs.versions.toml)
- [examples/raspberry-pi/my-dalek/README.md](examples/raspberry-pi/my-dalek/README.md)
- [examples/raspberry-pi/my-dalek/my-dalek.py](examples/raspberry-pi/my-dalek/my-dalek.py)
- [python/pyproject.toml](python/pyproject.toml)
- [python/setup.py](python/setup.py)
- [scripts/build-all-platforms.sh](scripts/build-all-platforms.sh)
- [scripts/publish-binary.bat](scripts/publish-binary.bat)
- [scripts/publish-binary.sh](scripts/publish-binary.sh)
- [scripts/update-version.sh](scripts/update-version.sh)

</details>



This page describes the overall build infrastructure: how the repository is versioned, how each platform artifact is compiled and packaged, and how the `build-all-platforms.sh` orchestration script ties them together. For details on what `CMakeLists.txt` compiles into `libmoonshine`, see [Building the C++ Core](#10.1). For the Python wheel build pipeline specifically, see [Python Package Build](#10.2). For the Swift XCFramework pipeline, see [Swift Package Distribution](#10.3). For binary tarball releases, see [Binary Releases](#10.4).

---

## Repository Layout

The build system spans several directories. Understanding their roles is necessary before tracing any individual build pipeline.

| Directory / File | Role |
|---|---|
| `core/CMakeLists.txt` | Defines `libmoonshine` and all test executables for all non-Android/non-Python targets |
| `build.gradle.kts` | Android library module; invokes `core/CMakeLists.txt` via AGP's `externalNativeBuild` |
| `python/pyproject.toml` | Python package metadata and `setuptools` build backend declaration |
| `python/setup.py` | Custom `bdist_wheel` / `BinaryDistribution` subclasses that mark the wheel as platform-specific |
| `scripts/build-all-platforms.sh` | Top-level orchestrator; calls all per-platform scripts and remote SSH builds |
| `scripts/update-version.sh` | Validates and applies a version bump across every versioned file |
| `scripts/publish-binary.sh` | Builds and uploads a C++ binary tarball on Unix/macOS |
| `scripts/publish-binary.bat` | Equivalent for Windows |

Sources: [scripts/build-all-platforms.sh:1-37](), [scripts/update-version.sh:1-74](), [core/CMakeLists.txt:1-10](), [build.gradle.kts:1-52](), [python/pyproject.toml:1-50](), [python/setup.py:1-91]()

---

## Version Management

The canonical version string is `0.0.49` (at the time of writing). It is embedded in multiple files, and `scripts/update-version.sh` is the single tool that manages version bumps.

**Usage:**
```
scripts/update-version.sh <OLD_VERSION> <NEW_VERSION>
```

The script operates in two passes:

1. **Audit pass** — it greps the entire repository for files containing `OLD_VERSION`. Any file found that is not in the `KNOWN_FILES` list causes the script to exit with an error, prompting the developer to register the new file.
2. **Replacement pass** — it runs `sed -i ''` on every `KNOWN_FILES` entry, substituting `OLD_VERSION` with `NEW_VERSION`.

**Registered files** (the `KNOWN_FILES` array):

| File | What it versions |
|---|---|
| `./README.md` | Badge / install instructions |
| `./core/CMakeLists.txt` | `MOONSHINE_VERSION` CMake variable |
| `./python/pyproject.toml` | `version` field |
| `./python/setup.py` | `version` argument to `setup()` |
| `./build.gradle.kts` | `coordinates(...)` in `mavenPublishing` block |
| `./scripts/publish-swift.sh` | `VERSION` variable |
| `./scripts/publish-binary.sh` | `VERSION` variable |
| `./scripts/publish-binary.bat` | `set VERSION=...` |
| Xcode `.pbxproj` files | `MARKETING_VERSION` in example projects |
| `./examples/android/Transcriber/gradle/libs.versions.toml` | `moonshineVoice` version catalog entry |

The script enforces a strict bidirectional contract: every file in `KNOWN_FILES` must contain `OLD_VERSION`, and no other file may contain it. This prevents silent version drift.

Sources: [scripts/update-version.sh:1-74](), [core/CMakeLists.txt:7](), [python/pyproject.toml:6](), [python/setup.py:49](), [build.gradle.kts:58](), [examples/android/Transcriber/gradle/libs.versions.toml:11]()

---

## Build Orchestration

**Diagram: `build-all-platforms.sh` execution flow**

```mermaid
flowchart TD
    START["build-all-platforms.sh"]
    ENV["source .env (optional)"]
    TESTS["run-core-tests.sh (local)"]
    SWIFT_BUILD["build-swift.sh"]
    SWIFT_PUB["publish-swift.sh"]
    ANDROID["publish-android.sh"]
    PIP["build-pip.sh upload"]
    PIP_DOCKER["build-pip-docker.sh"]
    BIN["publish-binary.sh upload (macOS local)"]
    LINUX_SSH["ssh LINUX_CLOUD_HOST"]
    RPI_SSH["ssh RPI_CLOUD_HOST"]
    WIN_SSH["ssh WINDOWS_CLOUD_HOST"]
    LINUX_STEPS["run-core-tests.sh + publish-binary.sh"]
    RPI_STEPS["run-core-tests.sh + build-pip.sh + publish-binary.sh"]
    WIN_STEPS["run-core-tests.bat + publish-binary.bat + build-pip.bat"]

    START --> ENV
    ENV --> TESTS
    TESTS --> SWIFT_BUILD
    SWIFT_BUILD --> SWIFT_PUB
    SWIFT_PUB --> ANDROID
    ANDROID --> PIP
    PIP --> PIP_DOCKER
    PIP_DOCKER --> BIN
    BIN --> LINUX_SSH
    BIN --> RPI_SSH
    BIN --> WIN_SSH
    LINUX_SSH --> LINUX_STEPS
    RPI_SSH --> RPI_STEPS
    WIN_SSH --> WIN_STEPS
```

The script sources an optional `.env` file at the repository root for credentials and hostnames (`LINUX_CLOUD_HOST`, `RPI_CLOUD_HOST`, `RPI_CLOUD_PORT`, `WINDOWS_CLOUD_HOST`, `WINDOWS_CLOUD_USER`). After running local steps, it SSHs into three remote hosts to run the platform-native parts of the build.

Sources: [scripts/build-all-platforms.sh:1-37]()

---

## Platform Build Pipelines

### C++ Core (CMake)

`core/CMakeLists.txt` declares `MOONSHINE_VERSION`, sets C++20, and assembles `libmoonshine` from sources listed in `MOONSHINE_SRC_FILES` [core/CMakeLists.txt:44-58](). The library type is determined by platform flags:

| Condition | Output type |
|---|---|
| `IOS` or `MOONSHINE_BUILD_SWIFT` or `WIN32` (and `NOT MOONSHINE_BUILD_SHARED`) | `STATIC` library / framework |
| All other platforms | `SHARED` library |

On Apple platforms, the build merges `ort-utils`, `bin-tokenizer`, `moonshine-utils`, and the ORT library into a single static framework binary using `libtool -static` [core/CMakeLists.txt:130-141]().

For Android, `build.gradle.kts` points `externalNativeBuild.cmake.path` at `core/CMakeLists.txt` and restricts the ABI filter to `arm64-v8a` [build.gradle.kts:47-51]().

**Diagram: CMake target graph**

```mermaid
graph TD
    moonshine["moonshine (STATIC or SHARED)"]
    ort_utils["ort-utils"]
    bin_tokenizer["bin-tokenizer"]
    moonshine_utils["moonshine-utils"]
    onnxruntime["libonnxruntime (pre-built)"]
    capi_test["moonshine-c-api-test"]
    cpp_test["moonshine-cpp-test"]
    benchmark["benchmark"]
    vad_test["voice-activity-detector-test"]
    resampler_test["resampler-test"]
    cosine_test["cosine-distance-test"]
    transcriber_test["transcriber-test"]
    intent_test["intent-recognizer-test"]
    gemma_test["gemma-embedding-model-test"]
    speaker_test["speaker-embedding-model-test"]
    clusterer_test["online-clusterer-test"]
    jni["moonshine-jni (ANDROID only)"]

    moonshine --> ort_utils
    moonshine --> bin_tokenizer
    moonshine --> onnxruntime
    capi_test --> moonshine
    cpp_test --> moonshine
    cpp_test --> moonshine_utils
    benchmark --> moonshine
    vad_test --> ort_utils
    vad_test --> onnxruntime
    resampler_test --> moonshine_utils
    cosine_test --> moonshine
    transcriber_test --> moonshine
    intent_test --> moonshine
    intent_test --> bin_tokenizer
    intent_test --> onnxruntime
    gemma_test --> bin_tokenizer
    gemma_test --> ort_utils
    gemma_test --> onnxruntime
    speaker_test --> moonshine
    speaker_test --> onnxruntime
    clusterer_test --> moonshine
    jni --> moonshine
```

Sources: [core/CMakeLists.txt:27-475](), [build.gradle.kts:44-51]()

### Python Wheel

`python/pyproject.toml` declares `setuptools` as the build backend [python/pyproject.toml:1-3](). `python/setup.py` customises two classes:

- `BinaryDistribution` — overrides `has_ext_modules()` to return `True`, forcing a platform-specific wheel tag.
- `PlatformWheel` — overrides `get_tag()` to return `"py3", "none", <platform>`, allowing the same wheel to work with any CPython 3.x interpreter on that platform.

Package data includes `*.dylib`, `*.so`, `*.dll`, and `assets/**/*` [python/pyproject.toml:48-49](), meaning the compiled `libmoonshine` shared library is bundled inside the wheel. The `build-pip.sh` script (not shown here but called from `build-all-platforms.sh`) handles copying the built library into `python/src/moonshine_voice/` before packaging. A Docker-based pipeline (`build-pip-docker.sh`) handles cross-architecture Linux builds for `manylinux` compliance.

Sources: [python/pyproject.toml:1-50](), [python/setup.py:1-91]()

### Android (Gradle + AGP)

`build.gradle.kts` defines the `ai.moonshine:moonshine-voice` Android library. The `mavenPublishing` block configures publishing to Maven Central via Sonatype's Central Portal, coordinates `ai.moonshine:moonshine-voice:0.0.49` [build.gradle.kts:54-83](). Signing is enabled for all publications. The Android Gradle Plugin invokes CMake at build time, so there is no separate binary bundling step needed — AGP handles `.so` packaging.

Sources: [build.gradle.kts:1-84]()

### Swift (XCFramework)

`build-swift.sh` (called locally) compiles `libmoonshine` as a static framework for macOS/iOS targets. `publish-swift.sh` wraps it into an XCFramework, computes a SHA256 checksum, patches `Package.swift.remote`, and uploads to a GitHub Release. See [Swift Package Distribution](#10.3) for full details.

### Binary Releases (Unix and Windows)

`scripts/publish-binary.sh` and `scripts/publish-binary.bat` handle platform-native binary packaging. See [Binary Releases](#10.4) for a detailed breakdown. At a high level, the scripts:

1. Detect platform (`macos`, `linux-x86_64`, `linux-arm64`, `rpi-arm64`, `windows-x86_64`).
2. Run CMake configure and build in `core/build/`.
3. Assemble a staging directory containing `include/` (headers) and `lib/` (compiled library).
4. Pack as `moonshine-voice-<platform>.tar.gz`.
5. Upload to the GitHub Release for `v<VERSION>` using the `gh` CLI.
6. Package each subdirectory under `examples/` as a separate tarball and upload it alongside the binary.

**Diagram: `publish-binary.sh` artifact assembly**

```mermaid
flowchart LR
    cmake["cmake configure + build\n(core/build/)"]
    headers["moonshine-c-api.h\nmoonshine-cpp.h"]
    lib_macos["lib/libmoonshine.a\n(from moonshine.framework)"]
    lib_linux["lib/libmoonshine.so"]
    lib_windows["lib/moonshine.lib\nlib/onnxruntime.lib\nlib/onnxruntime.dll\n..."]
    staging["moonshine-voice-PLATFORM/\n  include/\n  lib/"]
    tarball["moonshine-voice-PLATFORM.tar.gz"]
    gh_release["gh release upload v0.0.49"]

    cmake --> lib_macos
    cmake --> lib_linux
    cmake --> lib_windows
    headers --> staging
    lib_macos --> staging
    lib_linux --> staging
    lib_windows --> staging
    staging --> tarball
    tarball --> gh_release
```

Sources: [scripts/publish-binary.sh:1-84](), [scripts/publish-binary.bat:1-69]()

---

## Remote Build Hosts

`build-all-platforms.sh` connects to three remote hosts to produce artifacts that cannot be cross-compiled locally:

| Variable | Platform | Build actions |
|---|---|---|
| `LINUX_CLOUD_HOST` | Linux x86_64 | `run-core-tests.sh`, `publish-binary.sh` |
| `RPI_CLOUD_HOST` / `RPI_CLOUD_PORT` | Raspberry Pi (Linux ARM64) | `run-core-tests.sh`, `build-pip.sh`, `publish-binary.sh` |
| `WINDOWS_CLOUD_HOST` / `WINDOWS_CLOUD_USER` | Windows x86_64 | `run-core-tests.bat`, `publish-binary.bat`, `build-pip.bat` |

Credentials and hostnames are read from a `.env` file at the repository root before any SSH commands are executed [scripts/build-all-platforms.sh:6-10]().

Sources: [scripts/build-all-platforms.sh:21-37]()

---

# Page: Building the C++ Core

# Building the C++ Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/moonshine-jni/CMakeLists.txt](android/moonshine-jni/CMakeLists.txt)
- [build.gradle.kts](build.gradle.kts)
- [core/CMakeLists.txt](core/CMakeLists.txt)
- [core/bin-tokenizer/CMakeLists.txt](core/bin-tokenizer/CMakeLists.txt)
- [core/ort-utils/CMakeLists.txt](core/ort-utils/CMakeLists.txt)
- [core/third-party/onnxruntime/CMakeLists.txt](core/third-party/onnxruntime/CMakeLists.txt)
- [core/third-party/onnxruntime/find-ort-library-path.cmake](core/third-party/onnxruntime/find-ort-library-path.cmake)
- [core/third-party/onnxruntime/lib/linux/aarch64/libonnxruntime.so.1](core/third-party/onnxruntime/lib/linux/aarch64/libonnxruntime.so.1)
- [core/third-party/onnxruntime/lib/windows/x86_64/onnxruntime.dll](core/third-party/onnxruntime/lib/windows/x86_64/onnxruntime.dll)
- [core/third-party/onnxruntime/lib/windows/x86_64/onnxruntime.lib](core/third-party/onnxruntime/lib/windows/x86_64/onnxruntime.lib)
- [examples/android/Transcriber/gradle/libs.versions.toml](examples/android/Transcriber/gradle/libs.versions.toml)
- [python/pyproject.toml](python/pyproject.toml)
- [python/setup.py](python/setup.py)
- [scripts/run-core-tests.sh](scripts/run-core-tests.sh)

</details>



This page covers how to build `libmoonshine` (the C++ core library) from source using CMake, including required dependencies, available build flags, ONNX Runtime library selection logic, and the test executables produced. For a description of what the resulting library contains architecturally, see the Core C++ Library overview at [2.1](#2.1). For how the Python, Swift, or Android packages invoke this build as part of their own pipelines, see [10.2](#10.2), [10.3](#10.3), and the Android Gradle integration at [6](#6).

---

## Source Layout

All C++ source lives under the `core/` directory. The top-level `core/CMakeLists.txt` is the entry point for all desktop/server builds and is also referenced directly by the Android Gradle build.

**Sub-directories assembled by `core/CMakeLists.txt`:**

| Directory | CMake target | Type | Purpose |
|---|---|---|---|
| `core/ort-utils/` | `ort-utils` | STATIC | ONNX Runtime session and tensor helpers |
| `core/bin-tokenizer/` | `bin-tokenizer` | STATIC | Binary tokenizer for ASR output |
| `core/moonshine-utils/` | `moonshine-utils` | STATIC | General C++ utility helpers |
| `core/third-party/onnxruntime/` | `onnxruntime` | IMPORTED | Pre-built ONNX Runtime binaries |
| `android/moonshine-jni/` | `moonshine-jni` | SHARED | JNI bridge (Android only) |

Sources: [core/CMakeLists.txt:27-42]()

---

## Source Files Compiled into `moonshine`

The `moonshine` target is assembled from the following translation units, each corresponding to a functional subsystem:

| Source file | Subsystem |
|---|---|
| `moonshine-c-api.cpp` | Public C API surface |
| `moonshine-model.cpp` | Non-streaming ONNX model |
| `moonshine-streaming-model.cpp` | Streaming ONNX model with KV cache |
| `voice-activity-detector.cpp` | VAD coordinator |
| `silero-vad.cpp` | Silero VAD ONNX session |
| `resampler.cpp` | Audio resampling to 16 kHz |
| `transcriber.cpp` | Transcriber pipeline logic |
| `gemma-embedding-model.cpp` | Gemma text embedding model |
| `intent-recognizer.cpp` | Intent matching engine |
| `speaker-embedding-model.cpp` | Speaker embedding model |
| `speaker-embedding-model-data.cpp` | Embedded model weights |
| `online-clusterer.cpp` | Sequential Leader clustering |
| `cosine-distance.cpp` | Cosine similarity computation |

Sources: [core/CMakeLists.txt:44-58]()

---

## Build System Diagram

**`core/CMakeLists.txt` target dependency graph**

```mermaid
graph TD
    moonshine["moonshine (STATIC or SHARED)"]
    ort_utils["ort-utils (STATIC)"]
    bin_tokenizer["bin-tokenizer (STATIC)"]
    moonshine_utils["moonshine-utils (STATIC)"]
    onnxruntime["onnxruntime (IMPORTED)"]
    moonshine_jni["moonshine-jni (SHARED, Android only)"]

    moonshine --> ort_utils
    moonshine --> bin_tokenizer
    ort_utils --> moonshine_utils
    ort_utils --> onnxruntime
    bin_tokenizer --> moonshine_utils
    moonshine_jni --> moonshine
```

Sources: [core/CMakeLists.txt:27-42](), [core/ort-utils/CMakeLists.txt:11-64](), [core/bin-tokenizer/CMakeLists.txt:1-27](), [android/moonshine-jni/CMakeLists.txt:1-16]()

---

## Prerequisites

| Requirement | Version |
|---|---|
| CMake | ≥ 3.22.1 |
| C++ compiler | C++20 support required |
| ONNX Runtime | Pre-built binaries included under `core/third-party/onnxruntime/lib/` |

No separate ONNX Runtime download is needed; the repository ships pre-built binaries for all supported platforms under `core/third-party/onnxruntime/lib/`.

---

## Basic Build (Linux / macOS)

```bash
cd core
mkdir build && cd build
cmake ..
cmake --build .
```

On macOS (non-Swift), this produces `libmoonshine.dylib`. On Linux, it produces `libmoonshine.so`.

Sources: [scripts/run-core-tests.sh:1-16]()

---

## CMake Build Flags

| Flag | Effect |
|---|---|
| `MOONSHINE_BUILD_SWIFT` | Builds a static `.framework` suitable for Swift/macOS SPM integration |
| `IOS=ON` (via Xcode toolchain) | Builds a static `.framework` for iOS device or simulator |
| `ANDROID=ON` (via NDK toolchain) | Builds shared library + `moonshine-jni`; selects ABI-specific ORT binary |
| `MOONSHINE_BUILD_SHARED` | Forces a shared library even on platforms that default to static |

### Library Type Selection Logic

The `moonshine` target is built as **STATIC** when any of the following is true and `MOONSHINE_BUILD_SHARED` is not set: `IOS`, `MOONSHINE_BUILD_SWIFT`, or `WIN32`. Otherwise it is built as **SHARED**.

```mermaid
flowchart TD
    A["cmake configure"]
    B{"MOONSHINE_BUILD_SHARED set?"}
    C{"IOS or MOONSHINE_BUILD_SWIFT or WIN32?"}
    D["add_library moonshine STATIC"]
    E["add_library moonshine SHARED"]

    A --> B
    B -- "yes" --> E
    B -- "no" --> C
    C -- "yes" --> D
    C -- "no" --> E
```

Sources: [core/CMakeLists.txt:62-70]()

---

## ONNX Runtime Library Selection

The file `core/third-party/onnxruntime/find-ort-library-path.cmake` sets `ONNXRUNTIME_LIB_PATH` based on platform and architecture. This variable is consumed by both `ort-utils` and `moonshine` during linking.

**ONNX Runtime library path resolution**

```mermaid
flowchart TD
    start["find-ort-library-path.cmake"]
    android_check{"ANDROID?"}
    ios_check{"IOS or MOONSHINE_BUILD_SWIFT?"}
    apple_check{"APPLE (macOS)?"}
    linux_check{"LINUX?"}
    win_check{"WIN32?"}

    android_check -- "yes" --> android_path["lib/android/{ABI}/libonnxruntime.so"]
    android_check -- "no" --> ios_check
    ios_check -- "MOONSHINE_BUILD_SWIFT" --> swift_path["lib/macos/arm64/libonnxruntime.a"]
    ios_check -- "iphonesimulator sysroot" --> sim_path["lib/ios/simulator/libonnxruntime.a"]
    ios_check -- "iOS device" --> ios_path["lib/ios/arm64/libonnxruntime.a"]
    ios_check -- "no" --> apple_check
    apple_check -- "yes" --> macos_path["lib/macos/arm64/libonnxruntime.1.23.2.dylib"]
    apple_check -- "no" --> linux_check
    linux_check -- "aarch64" --> linux_arm["lib/linux/aarch64/libonnxruntime.so.1"]
    linux_check -- "x86_64" --> linux_x86["lib/linux/x86_64/libonnxruntime.so.1"]
    linux_check -- "no" --> win_check
    win_check -- "yes" --> win_path["lib/windows/x86_64/onnxruntime.lib"]
    win_check -- "no" --> fatal["FATAL_ERROR: Unsupported platform"]
```

Sources: [core/third-party/onnxruntime/find-ort-library-path.cmake:1-36]()

### Windows DLL Handling

On Windows, `copy_onnxruntime_dll()` is a CMake function defined in `find-ort-library-path.cmake` that adds a post-build step to copy `onnxruntime.dll` next to any test executable. This prevents the test from inadvertently loading a system-installed ORT version.

Sources: [core/third-party/onnxruntime/find-ort-library-path.cmake:38-48]()

---

## Platform-Specific Build Notes

### macOS (Non-Framework)

`libmoonshine.dylib` is built with `INSTALL_RPATH` set to `@loader_path`. This means the dynamic linker looks for `libonnxruntime` in the same directory as `libmoonshine.dylib` at runtime.

Sources: [core/CMakeLists.txt:81-86]()

### iOS and Swift Framework

When `IOS` or `MOONSHINE_BUILD_SWIFT` is set, CMake builds a static `.framework` bundle. Three post-build commands run after the initial archive is created:

1. **Library merge** — `libtool -static` merges `moonshine-utils`, `onnxruntime`, `ort-utils`, `bin-tokenizer`, and `moonshine` into a single archive. This is required because static libraries do not transitively bundle their dependencies.
2. **Header copy** — `moonshine-c-api.h` is copied into `Headers/` inside the framework directory.
3. **Info.plist fixup** — Adds `CFBundleName`, `CFBundleVersion`, `CFBundleShortVersionString`; removes the legacy `CFBundleSignature` key; converts to binary plist format; re-signs with `codesign`.

Sources: [core/CMakeLists.txt:96-155]()

### Android

When `ANDROID` is set, CMake additionally builds the `moonshine-jni` target from `android/moonshine-jni/`. `moonshine-jni` links against `moonshine` and the Android system `android` and `log` libraries. The Android NDK toolchain file sets `ANDROID_ABI`, which `find-ort-library-path.cmake` maps to the corresponding `libonnxruntime.so` under `lib/android/`.

Sources: [core/CMakeLists.txt:37-42](), [android/moonshine-jni/CMakeLists.txt:1-16](), [core/third-party/onnxruntime/find-ort-library-path.cmake:1-15]()

---

## Test Executables

`core/CMakeLists.txt` defines the following test executables. All tests except `moonshine-c-api-test`, `moonshine-cpp-test`, and `benchmark` are skipped on Windows shared builds because Windows DLLs do not export all symbols by default.

| Executable | C++ Standard | Description |
|---|---|---|
| `moonshine-c-api-test` | C++20 | Tests the public C API (`moonshine-c-api.h`) |
| `moonshine-cpp-test` | **C++11** | Tests the C++ wrapper header; intentionally C++11 to verify API backwards compatibility |
| `benchmark` | C++20 | Performance benchmarking harness |
| `voice-activity-detector-test` | C++20 | Unit tests for `VoiceActivityDetector` |
| `resampler-test` | C++20 | Unit tests for the audio resampler |
| `cosine-distance-test` | C++20 | Unit tests for cosine similarity |
| `transcriber-test` | C++20 | Unit tests for `Transcriber` pipeline |
| `intent-recognizer-test` | C++20 | Unit tests for `IntentRecognizer` |
| `gemma-embedding-model-test` | C++20 | Unit tests for `GemmaEmbeddingModel` |
| `speaker-embedding-model-test` | C++20 | Unit tests for `SpeakerEmbeddingModel` |
| `online-clusterer-test` | C++20 | Unit tests for `OnlineClusterer` |

`moonshine-cpp-test` is intentionally compiled as C++11 to ensure the public header `moonshine-cpp.h` remains compatible with C++11 consumers, even though the internal implementation requires C++20.

Sources: [core/CMakeLists.txt:163-474]()

---

## Running the Tests

The script `scripts/run-core-tests.sh` automates the full build and test cycle on Linux. It:

1. Removes and recreates `core/build/`
2. Runs `cmake ..` then `cmake --build .`
3. Changes directory to `test-assets/` (tests expect to find model and audio files there)
4. Sets `LD_LIBRARY_PATH` to the Linux x86_64 ORT library directory
5. Executes each test binary in order

```bash
# From the repo root:
./scripts/run-core-tests.sh
```

Test binaries are located under `core/build/` (main tests) and sub-directory build outputs such as `core/bin-tokenizer/build/` and `core/moonshine-utils/build/`.

Sources: [scripts/run-core-tests.sh:1-31]()

---

## Include Directories

The `moonshine` target's private include directories are:

| Path | Contents |
|---|---|
| `core/moonshine-utils/` | General utility headers |
| `core/ort-utils/` | ORT session and tensor wrapper headers |
| `core/bin-tokenizer/` | Tokenizer headers |
| `core/third-party/onnxruntime/include/` | ONNX Runtime C API headers |
| `core/third-party/utf-8/` | UTF-8 string handling |

Sources: [core/CMakeLists.txt:88-94]()

---

## Compiler Flags

On non-Windows platforms, the build enables strict warnings: `-Wall -Wextra -pedantic -Werror`. These are applied globally via `add_compile_options`. A commented-out AddressSanitizer block exists in `core/CMakeLists.txt` for Linux-only memory debugging when needed.

Sources: [core/CMakeLists.txt:15-23]()

---

# Page: Python Package Build

# Python Package Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [build.gradle.kts](build.gradle.kts)
- [core/CMakeLists.txt](core/CMakeLists.txt)
- [examples/android/Transcriber/gradle/libs.versions.toml](examples/android/Transcriber/gradle/libs.versions.toml)
- [python/pyproject.toml](python/pyproject.toml)
- [python/setup.py](python/setup.py)
- [scripts/build-pip-docker.sh](scripts/build-pip-docker.sh)
- [scripts/build-pip.sh](scripts/build-pip.sh)

</details>



## Purpose and Scope

This page documents how the `moonshine-voice` Python package is built from source into distributable wheel files. It covers the `build-pip.sh` script, CMake compilation of the C++ core, ONNX Runtime bundling, platform detection, `auditwheel` post-processing for manylinux compatibility, and the Docker-based cross-architecture Linux build pipeline.

For information on the C++ core that gets compiled as part of this process, see [Building the C++ Core](#10.1). For information on using the installed Python package, see [Python API](#4).

---

## Overview

The `moonshine-voice` wheel is a platform-specific binary package. It bundles:

- The compiled `libmoonshine` shared library
- The appropriate ONNX Runtime shared library for the target platform
- Pure Python source files and assets

Building is coordinated by `scripts/build-pip.sh`, with a Docker wrapper at `scripts/build-pip-docker.sh` for producing Linux manylinux-compatible wheels.

**Build pipeline overview:**

```mermaid
flowchart TD
    A["scripts/build-pip.sh"] --> B["CMake: compile libmoonshine"]
    B --> C["Copy libmoonshine.* to\npython/src/moonshine_voice/"]
    A --> D["Platform detection"]
    D --> E["Copy ONNX Runtime lib to\npython/src/moonshine_voice/"]
    E --> F["uv venv + install build-requirements.txt"]
    F --> G["setup.py bdist_wheel"]
    G --> H{"Linux?"}
    H -- "yes" --> I["auditwheel repair\n--plat manylinux_2_34_<arch>"]
    H -- "no" --> J["dist/*.whl ready"]
    I --> J
    J --> K{"upload arg?"}
    K -- "yes" --> L["twine upload dist/*"]
    K -- "no" --> M["Done"]
```

Sources: [scripts/build-pip.sh:1-74]()

---

## Step 1: C++ Core Compilation

The script begins by cleaning and rebuilding the C++ core using CMake.

[scripts/build-pip.sh:7-13]()

```
CORE_BUILD_DIR=${CORE_DIR}/build
rm -rf ${CORE_BUILD_DIR}
mkdir -p ${CORE_BUILD_DIR}
cd ${CORE_BUILD_DIR}
cmake ..
cmake --build . --config Release
```

This produces `libmoonshine.so` (Linux), `libmoonshine.dylib` (macOS), or `libmoonshine.dll` (Windows) in `core/build/`. The compiled artifact is then copied into the Python package source tree:

[scripts/build-pip.sh:15]()

```
cp ${CORE_BUILD_DIR}/libmoonshine.* ${PYTHON_DIR}/src/moonshine_voice/
```

The `CMakeLists.txt` at `core/CMakeLists.txt` controls the build. For non-iOS, non-Swift, non-Windows targets it produces a shared library via the `SHARED` branch [core/CMakeLists.txt:62-70]().

Sources: [scripts/build-pip.sh:7-15](), [core/CMakeLists.txt:62-70]()

---

## Step 2: ONNX Runtime Library Bundling

After compilation, the appropriate pre-built ONNX Runtime library is copied from `core/third-party/onnxruntime/lib/` into the package directory alongside `libmoonshine`.

**Platform-to-library mapping:**

| `$OSTYPE` / CPU Info | Source Path | Library Pattern |
|---|---|---|
| `darwin*` | `lib/macos/arm64/` | `libonnxruntime*.dylib` |
| Raspberry Pi (`/proc/cpuinfo` has `BCM2`) | `lib/linux/aarch64/` | `libonnxruntime*.so*` |
| `linux-gnu*` (x86_64) | `lib/linux/x86_64/` | `libonnxruntime*.so*` |
| `msys*` (Windows) | `lib/windows/x86_64/` | `libonnxruntime*.dll` |

[scripts/build-pip.sh:17-28]()

Both `libmoonshine` and `libonnxruntime` land in `python/src/moonshine_voice/`. The `pyproject.toml` package-data glob `"moonshine_voice" = ["*.dylib", "*.so", "*.dll", ...]` ensures these files are included when the wheel is assembled [python/pyproject.toml:48-49]().

Sources: [scripts/build-pip.sh:17-28](), [python/pyproject.toml:48-49]()

---

## Step 3: Virtual Environment and Build Requirements

The script uses `uv` to create a fresh virtual environment and install build dependencies declared in `python/build-requirements.txt`.

[scripts/build-pip.sh:32-35]()

```
uv venv
source .venv/bin/activate
uv pip install -r build-requirements.txt
```

This installs tools including `setuptools`, `wheel`, and `twine`.

Sources: [scripts/build-pip.sh:32-35]()

---

## Step 4: Platform Tag Detection

The script resolves a `PLAT_NAME` string used when naming the final wheel. This tag embeds the target OS, minimum OS version, and CPU architecture.

**Platform tag resolution:**

| Condition | `PLAT_NAME` |
|---|---|
| macOS + arm64 | `macosx_11_0_arm64` |
| macOS + x86_64 | `macosx_10_9_x86_64` |
| Raspberry Pi | `manylinux_2_17_aarch64` |
| Linux x86_64 | `manylinux_2_17_x86_64` |
| Linux other arch | `manylinux_2_17_<uname -m>` |
| Windows (msys) | `win_amd64` |

[scripts/build-pip.sh:38-60]()

Sources: [scripts/build-pip.sh:38-60]()

---

## Step 5: Wheel Assembly

Wheel building uses `setup.py bdist_wheel` via `uv run` [scripts/build-pip.sh:65]().

Two custom classes in `python/setup.py` control the wheel format:

**`BinaryDistribution`** — overrides `has_ext_modules()` to return `True`, forcing setuptools to treat the package as platform-specific even though there are no compiled extension modules declared in `setup.py` itself [python/setup.py:9-11]().

**`PlatformWheel`** — subclass of `bdist_wheel` that:
- Sets `root_is_pure = False` to prevent a pure-Python wheel
- Overrides `get_tag()` to return `("py3", "none", plat)` — this produces a wheel tagged as Python 3 compatible, ABI-independent, but platform-specific [python/setup.py:14-23]()

The resulting wheel filename follows the pattern:
```
moonshine_voice-<version>-py3-none-<plat_name>.whl
```

Sources: [python/setup.py:9-23](), [scripts/build-pip.sh:64-65]()

---

## Step 6: auditwheel Repair (Linux Only)

On Linux, the raw wheel produced by `bdist_wheel` will be tagged as `linux_x86_64` or `linux_aarch64`, which is not accepted by PyPI. `auditwheel repair` re-tags it and copies all necessary shared library dependencies into the wheel's `.libs/` directory.

[scripts/build-pip.sh:66-69]()

```bash
auditwheel repair dist/moonshine_voice-*.whl -w dist/ --plat "manylinux_2_34_${ARCH}"
rm -rf dist/moonshine_voice-*-linux_*.whl
```

The `--plat manylinux_2_34_<arch>` flag targets a minimum glibc version of 2.34, which provides compatibility across a wide range of Linux distributions while not requiring the very old 2.17 baseline. The original `linux_*` tagged wheel is deleted after repair.

The `patchelf` tool (installed in the Docker image) is a dependency of `auditwheel`.

Sources: [scripts/build-pip.sh:66-69](), [Dockerfile:11]()

---

## Step 7: Optional PyPI Upload

Passing `upload` as the first argument to `build-pip.sh` triggers `twine upload dist/*` to publish to PyPI [scripts/build-pip.sh:72-74](). Credentials are read from `~/.pypirc`.

---

## Docker-Based Cross-Architecture Linux Builds

`scripts/build-pip-docker.sh` automates building and uploading Linux wheels for both `amd64` and `arm64` architectures without requiring access to native hardware.

**Docker build pipeline:**

```mermaid
flowchart TD
    BDS["scripts/build-pip-docker.sh"] --> D1["docker build --platform linux/amd64\n-t moonshine-ubuntu-amd64"]
    BDS --> D2["docker build --platform linux/arm64\n-t moonshine-ubuntu-arm64"]
    D1 --> R1["docker run moonshine-ubuntu-amd64\nscripts/build-pip.sh upload"]
    D2 --> R2["docker run moonshine-ubuntu-arm64\nscripts/build-pip.sh upload"]
    R1 --> P["PyPI"]
    R2 --> P
```

[scripts/build-pip-docker.sh:1-13]()

The repo root is bind-mounted into the container at `/home/user/moonshine` so that source files and pre-built ONNX Runtime libraries are available [scripts/build-pip-docker.sh:9-13]().

### Dockerfile

The `Dockerfile` defines the build environment [Dockerfile:1-39]():

| Component | Detail |
|---|---|
| Base image | `python:3.12-slim-bookworm` |
| System packages | `cmake`, `build-essential`, `patchelf` |
| Python tooling | `uv` (from `ghcr.io/astral-sh/uv:latest`) |
| Working directory | `/home/user/moonshine` |
| User | Non-root `user` |
| PyPI credentials | `.pypirc` copied from build context to `/home/user/.pypirc` |

`patchelf` is required by `auditwheel` on Linux to rewrite shared library RPATH entries.

Sources: [Dockerfile:1-39](), [scripts/build-pip-docker.sh:1-13]()

---

## Package Metadata

The `python/pyproject.toml` and `python/setup.py` define the package identity.

| Field | Value |
|---|---|
| Package name | `moonshine-voice` |
| Version | `0.0.49` |
| Python requirement | `>=3.8` |
| Build backend | `setuptools.build_meta` |
| Package root | `python/src/` |
| Bundled file globs | `*.dylib`, `*.so`, `*.dll`, `assets/**/*` |
| Runtime dependencies | `numpy`, `sounddevice`, `requests`, `tqdm`, `filelock`, `platformdirs` |

[python/pyproject.toml:1-50](), [python/setup.py:47-91]()

Sources: [python/pyproject.toml:1-50](), [python/setup.py:47-91]()

---

## File and Entity Map

The diagram below maps the key code entities involved in the build to their file locations.

```mermaid
flowchart LR
    subgraph "scripts/"
        BPS["build-pip.sh"]
        BPDS["build-pip-docker.sh"]
    end
    subgraph "python/"
        PT["pyproject.toml"]
        SP["setup.py"]
        subgraph "src/moonshine_voice/"
            LM["libmoonshine.*"]
            ORT["libonnxruntime.*"]
            PY["*.py source files"]
        end
    end
    subgraph "core/"
        CM["CMakeLists.txt"]
        CB["build/libmoonshine.*"]
    end
    subgraph "Dockerfile"
        DF["python:3.12-slim-bookworm\ncmake + build-essential + patchelf + uv"]
    end

    BPS --> CM
    CM --> CB
    CB --> LM
    BPS --> ORT
    BPS --> SP
    SP --> BD["BinaryDistribution"]
    SP --> PW["PlatformWheel"]
    PW --> WHL["dist/moonshine_voice-py3-none-<plat>.whl"]
    BPDS --> DF
    DF --> BPS
```

Sources: [scripts/build-pip.sh:1-74](), [scripts/build-pip-docker.sh:1-13](), [python/setup.py:1-91](), [python/pyproject.toml:1-50](), [Dockerfile:1-39](), [core/CMakeLists.txt:62-70]()

---

# Page: Swift Package Distribution

# Swift Package Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.gradle.kts](build.gradle.kts)
- [core/CMakeLists.txt](core/CMakeLists.txt)
- [examples/android/Transcriber/gradle/libs.versions.toml](examples/android/Transcriber/gradle/libs.versions.toml)
- [examples/macos/BasicTranscription/Package.swift](examples/macos/BasicTranscription/Package.swift)
- [python/pyproject.toml](python/pyproject.toml)
- [python/setup.py](python/setup.py)
- [scripts/publish-swift.sh](scripts/publish-swift.sh)

</details>



This page covers the automated pipeline that packages and publishes the Moonshine Swift package as a binary XCFramework via Swift Package Manager (SPM). It explains how the XCFramework is assembled, checksummed, uploaded to a GitHub Release, and how the `Package.swift` manifest is patched to point consumers at the correct artifact.

For information on using the Swift API from a consumer perspective, see the Swift API overview at [5](). For details on adding `moonshine-swift` as an SPM dependency in your own project, see [5.3]().

---

## Pipeline Overview

The Swift distribution pipeline transforms the built C++ core into a binary XCFramework that Apple platforms can consume via SPM. The process is driven by two scripts:

1. `scripts/build-swift.sh` — Compiles the framework for each Apple target and assembles the XCFramework bundle. (This step is a prerequisite; its output is verified before publishing.)
2. `scripts/publish-swift.sh` — Checksums, patches the remote `Package.swift`, pushes to the `moonshine-swift` repository, and creates a GitHub Release.

**Pipeline diagram: publish-swift.sh stages**

```mermaid
flowchart TD
    A["build-swift.sh\n(prerequisite)"] --> B["swift/Moonshine.xcframework\n(on disk)"]
    B --> C["publish-swift.sh:\nclone moonshine-ai/moonshine-swift"]
    C --> D["copy swift/* to cloned repo"]
    D --> E["zip Moonshine.xcframework\n-> Moonshine.xcframework.zip"]
    E --> F["swift package compute-checksum\n-> CHECKSUM"]
    F --> G["cp Package.swift.remote Package.swift\npatch checksum and URL"]
    G --> H["git add / commit / push main"]
    H --> I["git tag vVERSION && push --tags"]
    I --> J["gh release create vVERSION\nupload Moonshine.xcframework.zip"]
```

Sources: [scripts/publish-swift.sh:1-43]()

---

## XCFramework Construction

Before `publish-swift.sh` runs, the XCFramework must already exist at `swift/Moonshine.xcframework`. This is the output of `build-swift.sh` (not shown in the provided files, but referenced at [scripts/publish-swift.sh:8-12]()).

### Static Framework Build (CMakeLists.txt)

When CMake is configured with `IOS` or `MOONSHINE_BUILD_SWIFT`, `libmoonshine` is compiled as a **static** framework. This is required because iOS prohibits embedding dynamic frameworks that are not signed by Apple.

Key CMake behaviors under `MOONSHINE_BUILD_SWIFT`:

| Property | Value |
|---|---|
| Library type | `STATIC` |
| `FRAMEWORK` | `TRUE` |
| `FRAMEWORK_VERSION` | `A` |
| `MACOSX_FRAMEWORK_IDENTIFIER` | `ai.moonshine.voice` |
| `PUBLIC_HEADER` | `moonshine-c-api.h` |

Sources: [core/CMakeLists.txt:62-70](), [core/CMakeLists.txt:96-115]()

### Static Library Merging

Because static frameworks do not automatically pull in their transitive dependencies, a post-build step merges all dependency archives into a single binary using `libtool`:

```
libtool -static -o moonshine.merged
    <moonshine-utils>
    <onnxruntime static lib>
    <ort-utils>
    <bin-tokenizer>
    <moonshine>
```

The merged output replaces the original `moonshine` binary inside the framework bundle. This means the distributed XCFramework is fully self-contained.

Sources: [core/CMakeLists.txt:126-141]()

### Info.plist Patching and Code Signing

After the merge step, another post-build command:

- Adds `CFBundleName`, `CFBundleVersion`, and `CFBundleShortVersionString` entries required by iOS.
- Removes the legacy `CFBundleSignature` key.
- Converts `Info.plist` to binary format using `plutil -convert binary1`.
- Re-signs the framework with `codesign --force --sign -`.

Sources: [core/CMakeLists.txt:142-155]()

---

## publish-swift.sh Walkthrough

**Diagram: file and repository flow**

```mermaid
flowchart LR
    subgraph "moonshine repo (local)"
        xcfw["swift/Moonshine.xcframework"]
        swiftdir["swift/*\n(Sources, Tests, Package.swift.remote)"]
    end
    subgraph "publish-swift.sh"
        zip["Moonshine.xcframework.zip"]
        checksum["CHECKSUM\n(swift package compute-checksum)"]
        patchedpkg["Package.swift\n(URL + checksum patched)"]
    end
    subgraph "moonshine-swift repo (GitHub)"
        main["main branch\n(Package.swift, Sources, Tests)"]
        release["GitHub Release vVERSION\n(Moonshine.xcframework.zip)"]
    end

    xcfw --> zip
    swiftdir --> patchedpkg
    zip --> checksum
    checksum --> patchedpkg
    patchedpkg --> main
    zip --> release
```

Sources: [scripts/publish-swift.sh:1-43]()

### Step-by-step

**1. Prerequisite check**

The script exits immediately if `swift/Moonshine.xcframework` does not exist, instructing the operator to run `build-swift.sh` first.

[scripts/publish-swift.sh:8-12]()

**2. Clone the distribution repository**

```
gh repo clone moonshine-ai/moonshine-swift $TMP_DIR
```

`moonshine-ai/moonshine-swift` is the public-facing SPM repository that consumers point their `Package.swift` at. It is separate from the main `moonshine-ai/moonshine` monorepo.

[scripts/publish-swift.sh:15]()

**3. Copy Swift package contents**

```
cp -R -P swift/* $TMP_DIR/
cp swift/.gitignore $TMP_DIR/
```

The `swift/` directory in the main repo contains `Sources/`, `Tests/`, `Package.swift.remote`, and the `.xcframework` bundle.

[scripts/publish-swift.sh:16-17]()

**4. Zip the XCFramework**

```
zip -r Moonshine.xcframework.zip Moonshine.xcframework
```

The zip is the binary artifact attached to the GitHub Release and downloaded by SPM when consumers resolve the package.

[scripts/publish-swift.sh:24]()

**5. Compute the SHA-256 checksum**

```
CHECKSUM=$(swift package compute-checksum Moonshine.xcframework.zip)
```

SPM requires a SHA-256 checksum for all binary targets declared with a remote URL. This checksum is embedded in `Package.swift` so SPM can verify the downloaded artifact has not been tampered with.

[scripts/publish-swift.sh:27]()

**6. Patch Package.swift from the remote template**

```
cp Package.swift.remote Package.swift
sed -i '' "s/checksum: \".*\"/checksum: \"$CHECKSUM\"/" Package.swift
sed -i '' "s|\"https://github.com/.*\"|\"https://...$VERSION/Moonshine.xcframework.zip\"|" Package.swift
```

`Package.swift.remote` is a template that contains placeholder values for the `checksum` and the download `url` of the binary target. The `sed` commands substitute in the freshly computed checksum and the release-versioned URL.

[scripts/publish-swift.sh:30-32]()

**7. Commit, tag, and push**

```
git add Package.swift Sources Tests .gitignore
git commit -a -m "Release v$VERSION"
git push origin main
git tag v$VERSION && git push --tags
```

[scripts/publish-swift.sh:36-40]()

**8. Create the GitHub Release**

```
gh release create v$VERSION Moonshine.xcframework.zip \
    --repo moonshine-ai/moonshine-swift \
    --title v$VERSION \
    --notes v$VERSION
```

The `gh` CLI creates a release on the `moonshine-swift` repo and uploads the zip as a release asset. SPM fetches this URL when resolving the binary target.

[scripts/publish-swift.sh:42-45]()

---

## Package.swift.remote Structure

The `Package.swift.remote` template (located in `swift/`) is the manifest that ends up in the `moonshine-swift` distribution repo as `Package.swift`. It declares a binary target pointing to the remote XCFramework zip. After patching, its binary target declaration looks like:

```
.binaryTarget(
    name: "Moonshine",
    url: "https://github.com/moonshine-ai/moonshine-swift/releases/download/vX.Y.Z/Moonshine.xcframework.zip",
    checksum: "<sha256>"
)
```

The `url` and `checksum` fields are the two values replaced by `sed` in the publish script.

Sources: [scripts/publish-swift.sh:31-32]()

---

## Version Management

The version string `0.0.49` appears in several coordinated locations. A version bump requires updating all of them consistently (typically via `update-version.sh`, described in page [10]()):

| File | Role |
|---|---|
| `scripts/publish-swift.sh` `VERSION` variable | Controls the git tag and release name |
| `core/CMakeLists.txt` `MOONSHINE_VERSION` | Embedded in the framework bundle's `Info.plist` |
| `examples/macos/BasicTranscription/Package.swift` `from:` | Consumer version pin |
| `build.gradle.kts` `coordinates(...)` | Android package version (parallel release) |
| `python/pyproject.toml` `version` | Python package version (parallel release) |

Sources: [scripts/publish-swift.sh:3](), [core/CMakeLists.txt:7](), [examples/macos/BasicTranscription/Package.swift:10](), [build.gradle.kts:58](), [python/pyproject.toml:6]()

---

## Consumer Integration

### Pinning via SPM

A consumer's `Package.swift` adds the `moonshine-swift` dependency with a version lower bound:

```swift
.package(url: "https://github.com/moonshine-ai/moonshine-swift.git", from: "0.0.49")
```

SPM resolves this against the tags on the `moonshine-swift` repository, downloads the matching `Moonshine.xcframework.zip` from the GitHub Release, verifies its SHA-256 checksum, and extracts the XCFramework into the local package cache.

Sources: [examples/macos/BasicTranscription/Package.swift:10]()

### Local Development Override

To test with a locally built XCFramework without going through a release, the dependency declaration can be replaced with a path reference:

```swift
.package(path: "../../../swift")
```

This points SPM at the `swift/` directory in the main monorepo, which contains a local `Package.swift` (not the `.remote` variant) that references the framework bundle on disk.

Sources: [examples/macos/BasicTranscription/Package.swift:8-9](), [examples/macos/BasicTranscription/Package.swift:15-18]()

---

## Dependency and Repository Relationship

```mermaid
flowchart TD
    monorepo["moonshine-ai/moonshine\n(main repo)"]
    swiftdir["swift/\n(Package.swift.remote, Sources/, xcframework)"]
    buildsh["scripts/build-swift.sh"]
    publishsh["scripts/publish-swift.sh"]
    swiftrepo["moonshine-ai/moonshine-swift\n(SPM distribution repo)"]
    ghrelease["GitHub Release\nMoonshine.xcframework.zip"]
    consumer["Consumer Package.swift\n.package(url: moonshine-swift, from: VERSION)"]
    spm["SPM resolver\n(downloads + verifies checksum)"]

    monorepo --> swiftdir
    monorepo --> buildsh
    monorepo --> publishsh
    buildsh --> swiftdir
    publishsh --> swiftrepo
    publishsh --> ghrelease
    swiftrepo --> consumer
    ghrelease --> spm
    consumer --> spm
```

Sources: [scripts/publish-swift.sh:1-43](), [examples/macos/BasicTranscription/Package.swift:1-22]()

---

# Page: Binary Releases

# Binary Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/gemma-embedding-model.cpp](core/gemma-embedding-model.cpp)
- [examples/raspberry-pi/my-dalek/README.md](examples/raspberry-pi/my-dalek/README.md)
- [examples/raspberry-pi/my-dalek/my-dalek.py](examples/raspberry-pi/my-dalek/my-dalek.py)
- [scripts/build-all-platforms.sh](scripts/build-all-platforms.sh)
- [scripts/publish-android.sh](scripts/publish-android.sh)
- [scripts/publish-binary.bat](scripts/publish-binary.bat)
- [scripts/publish-binary.sh](scripts/publish-binary.sh)

</details>



This page covers the binary release pipeline for Moonshine Voice's native C/C++ library: how platform-specific artifacts are packaged and uploaded to GitHub Releases via `publish-binary.sh` and `publish-binary.bat`. This covers the C++ library distribution only. For the Python wheel build pipeline, see [10.2](#10.2). For the Swift XCFramework distribution, see [10.3](#10.3).

---

## Purpose

The binary release process compiles `libmoonshine` from source on each target platform and packages the resulting static or shared libraries together with the public C and C++ headers into a platform-labeled tarball. These tarballs are uploaded to a versioned GitHub Release so that C/C++ consumers can integrate Moonshine Voice without building from source.

---

## Scripts

| Script | Platform | Location |
|---|---|---|
| `publish-binary.sh` | macOS, Linux x86\_64, Linux arm64, Raspberry Pi | `scripts/publish-binary.sh` |
| `publish-binary.bat` | Windows x86\_64 | `scripts/publish-binary.bat` |

Both scripts share the same logical structure: build → assemble → archive → upload.

Sources: [scripts/publish-binary.sh:1-84](), [scripts/publish-binary.bat:1-70]()

---

## Platform Detection

`publish-binary.sh` detects the current platform at runtime and assigns a `PLATFORM` string used in artifact naming.

**Platform detection logic (`publish-binary.sh`):**

| `$OSTYPE` / `uname -m` | `/proc/cpuinfo` match | Assigned `PLATFORM` |
|---|---|---|
| `darwin*` | — | `macos` |
| `linux-gnu*` | `Raspberry Pi` or `BCM2` | `rpi-arm64` |
| `linux-gnu*`, `x86_64` | — | `linux-x86_64` |
| `linux-gnu*`, other arch | — | `linux-arm64` |
| `msys*` | — | Exits with error (use `.bat`) |

`publish-binary.bat` always uses `windows-x86_64` as the platform string, with no detection logic.

Sources: [scripts/publish-binary.sh:12-29](), [scripts/publish-binary.bat:33]()

---

## Build Step

After platform detection, each script cleans and rebuilds `libmoonshine` via CMake.

On **macOS**, the Swift framework target is included:

```
cmake .. -DMOONSHINE_BUILD_SWIFT=YES
```

On all other platforms (including Linux, RPi):

```
cmake ..
```

On **Windows**, the build targets the `Release` configuration explicitly:

```
cmake --build . --config Release
```

The build directory is always `core/build/`, and it is wiped before each run.

Sources: [scripts/publish-binary.sh:31-40](), [scripts/publish-binary.bat:21-26]()

---

## Artifact Assembly

After the build, both scripts assemble the release artifact in a temporary directory with a consistent layout:

```
moonshine-voice-{PLATFORM}/
├── include/
│   ├── moonshine-c-api.h
│   └── moonshine-cpp.h
└── lib/
    └── <platform-specific libraries>
```

### Headers

Both scripts copy the same two public headers from `core/`:

- `core/moonshine-c-api.h` — C API for transcription, streaming, and intent recognition
- `core/moonshine-cpp.h` — C++ wrapper classes

### Libraries by Platform

| Platform | Library File(s) Copied | Source Path |
|---|---|---|
| `macos` | `libmoonshine.a` (static) | `core/build/moonshine.framework/Versions/A/moonshine` |
| `linux-x86_64` | `libmoonshine.so` (shared) | `core/build/libmoonshine.so` |
| `linux-arm64` | `libmoonshine.so` (shared) | `core/build/libmoonshine.so` |
| `rpi-arm64` | `libmoonshine.so` (shared) | `core/build/libmoonshine.so` |
| `windows-x86_64` | `moonshine.lib`, `bin-tokenizer.lib`, `ort-utils.lib`, `moonshine-utils.lib`, `onnxruntime.lib`, `onnxruntime.dll` | Various `build/Release/` paths |

Windows bundles more libraries because the component static libs are not merged into a single archive. It also includes `onnxruntime.dll` because the ONNX Runtime shared library must be co-located with the binary at runtime.

Sources: [scripts/publish-binary.sh:42-57](), [scripts/publish-binary.bat:29-49]()

---

## Tarball Naming and Creation

The folder and tarball are named using the pattern:

```
moonshine-voice-{PLATFORM}.tar.gz
```

Examples:
- `moonshine-voice-macos.tar.gz`
- `moonshine-voice-linux-x86_64.tar.gz`
- `moonshine-voice-rpi-arm64.tar.gz`
- `moonshine-voice-windows-x86_64.tar.gz`

The tarball is also copied to the repository root for local reference.

Sources: [scripts/publish-binary.sh:59-62](), [scripts/publish-binary.bat:51-54]()

---

## GitHub Release Upload

Both scripts use the `gh` CLI to manage versioned GitHub Releases.

**Version management:** The `VERSION` variable is hardcoded at the top of each script (e.g., `VERSION=0.0.49`). Both `publish-binary.sh` and `publish-binary.bat` must be kept in sync with each other and with the rest of the release scripts.

**Release creation logic:**

1. Check if release `v$VERSION` exists via `gh release view`.
2. If it does not exist, create it with `gh release create`.
3. Upload the tarball with `gh release upload --clobber` (overwrites any existing asset with the same name).

The `--clobber` flag allows re-running the script for a given version without manually deleting existing assets.

> **Note:** In `publish-binary.sh`, the actual `gh release upload` for the main tarball is commented out ([scripts/publish-binary.sh:71]()). Only the example tarballs are actively uploaded in the shell script. The Windows `.bat` script does upload the main tarball ([scripts/publish-binary.bat:64]()).

Sources: [scripts/publish-binary.sh:66-71](), [scripts/publish-binary.bat:58-64]()

---

## Example Archive Upload (Shell Script Only)

After the main library tarball, `publish-binary.sh` also packages and uploads example code. It iterates over every subdirectory in `examples/` and creates a per-directory archive:

```
{example-dir-name}-examples.tar.gz
```

Each archive is uploaded to the same GitHub Release and deleted from disk after upload.

Sources: [scripts/publish-binary.sh:73-84]()

---

## End-to-End Pipeline Diagram

**Title: publish-binary.sh / publish-binary.bat flow**

```mermaid
flowchart TD
    A["Start: publish-binary.sh / publish-binary.bat"] --> B["Detect PLATFORM\n(macos / linux-x86_64 / linux-arm64 / rpi-arm64 / windows-x86_64)"]
    B --> C["Clean core/build/\nRun cmake + make"]
    C --> D["Create TMP_DIR/moonshine-voice-PLATFORM/"]
    D --> E["Copy headers\nmoonshine-c-api.h\nmoonshine-cpp.h\n→ include/"]
    E --> F{"Platform?"}
    F -->|"macos"| G["Copy moonshine.framework/.../moonshine\n→ lib/libmoonshine.a"]
    F -->|"linux / rpi"| H["Copy libmoonshine.so\n→ lib/libmoonshine.so"]
    F -->|"windows"| I["Copy moonshine.lib\nbin-tokenizer.lib\nort-utils.lib\nmoonshine-utils.lib\nonnxruntime.lib\nonnxruntime.dll\n→ lib/"]
    G --> J["tar -czvf moonshine-voice-PLATFORM.tar.gz"]
    H --> J
    I --> J
    J --> K["gh release view v$VERSION"]
    K -->|"not found"| L["gh release create v$VERSION"]
    K -->|"found"| M["gh release upload --clobber"]
    L --> M
    M --> N["Upload examples/*/\n(shell only)"]
```

Sources: [scripts/publish-binary.sh:1-84](), [scripts/publish-binary.bat:1-70]()

---

## Multi-Platform Orchestration

`build-all-platforms.sh` coordinates the full cross-platform release by running `publish-binary.sh` locally and via SSH on remote cloud hosts.

**Title: build-all-platforms.sh binary release orchestration**

```mermaid
sequenceDiagram
    participant Local as "Local macOS\n(build-all-platforms.sh)"
    participant LinuxHost as "LINUX_CLOUD_HOST\n(linux-x86_64)"
    participant RPiHost as "RPI_CLOUD_HOST\n(rpi-arm64)"
    participant WinHost as "WINDOWS_CLOUD_HOST\n(windows-x86_64)"
    participant GHRelease as "GitHub Release\nv$VERSION"

    Local->>Local: "scripts/publish-binary.sh upload\n(macos)"
    Local->>GHRelease: "moonshine-voice-macos.tar.gz"

    Local->>LinuxHost: "ssh: git pull + publish-binary.sh upload"
    LinuxHost->>GHRelease: "moonshine-voice-linux-x86_64.tar.gz"

    Local->>RPiHost: "ssh -p $RPI_CLOUD_PORT: git pull + publish-binary.sh upload"
    RPiHost->>GHRelease: "moonshine-voice-rpi-arm64.tar.gz"

    Local->>WinHost: "ssh: git pull + publish-binary.bat upload"
    WinHost->>GHRelease: "moonshine-voice-windows-x86_64.tar.gz"
```

Sources: [scripts/build-all-platforms.sh:21-37]()

Remote host addresses are read from a `.env` file at the repository root: `LINUX_CLOUD_HOST`, `RPI_CLOUD_HOST`, `RPI_CLOUD_PORT`, `WINDOWS_CLOUD_HOST`, and `WINDOWS_CLOUD_USER`.

Sources: [scripts/build-all-platforms.sh:6-10]()

---

## Release Artifact Structure Summary

**Title: Release artifact contents by platform**

```mermaid
graph TD
    subgraph "moonshine-voice-macos.tar.gz"
        MA_INC["include/\nmoonshine-c-api.h\nmoonshine-cpp.h"]
        MA_LIB["lib/\nlibmoonshine.a (static)"]
    end

    subgraph "moonshine-voice-linux-x86_64.tar.gz"
        LX_INC["include/\nmoonshine-c-api.h\nmoonshine-cpp.h"]
        LX_LIB["lib/\nlibmoonshine.so (shared)"]
    end

    subgraph "moonshine-voice-windows-x86_64.tar.gz"
        WN_INC["include/\nmoonshine-c-api.h\nmoonshine-cpp.h"]
        WN_LIB["lib/\nmoonshine.lib\nbin-tokenizer.lib\nort-utils.lib\nmoonshine-utils.lib\nonnxruntime.lib\nonnxruntime.dll"]
    end
```

Sources: [scripts/publish-binary.sh:42-57](), [scripts/publish-binary.bat:34-49]()

---

## Version Synchronization

The `VERSION` string is declared at the top of both scripts and must be updated manually for each release:

- `publish-binary.sh` [scripts/publish-binary.sh:3]()
- `publish-binary.bat` [scripts/publish-binary.bat:4]()

For broader version management across all release scripts (pip, Swift, Android, binary), see [10](#10).

---

# Page: Examples

# Demo Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



**Purpose and Scope**: This document provides an overview of the three demonstration applications included with Moonshine that showcase different deployment scenarios: browser-based inference, command-line live captioning, and web-based real-time streaming. Each demo implements real-time speech recognition using different technologies and is optimized for specific use cases.

For details on the underlying ONNX models used by these demos, see [ONNX Package (useful-moonshine-onnx)](#6). For information about model selection and performance characteristics, see [Model Variants](#3) and [Performance Characteristics](#8.3).

## Overview of Demo Applications

The Moonshine repository includes three demonstration applications that illustrate how to integrate Moonshine ASR into different deployment contexts. All three demos use the ONNX Runtime backend for efficient inference.

| Demo Application | Primary Technologies | Deployment Target | Key Features |
|-----------------|---------------------|-------------------|--------------|
| **moonshine-web** | `onnxruntime-web`, Vite, JavaScript | Web Browser (client-side) | Client-side inference, no server required, cross-platform |
| **live_captions.py** | `silero-vad`, `sounddevice`, Python | Command-line (local machine) | Real-time microphone capture, console output, minimal dependencies |
| **live_captions_web.py** | FastRTC, Gradio, Python | Web Server (WebRTC streaming) | Real-time web UI, Python-based server, WebRTC streaming |

Sources: [demo/README.md:1-220]()

### Demo Application Architecture

```mermaid
graph TB
    subgraph WebBrowserDemo["moonshine-web (Browser Demo)"]
        Browser["Web Browser"]
        MoonshineJS["moonshine.js"]
        OnnxWeb["onnxruntime-web"]
        Vite["Vite Build System"]
    end
    
    subgraph CLIDemo["live_captions.py (CLI Demo)"]
        CLI["Command Line Interface"]
        SoundDevice["sounddevice<br/>(Audio Capture)"]
        SileroVAD["silero-vad<br/>(Voice Activity Detection)"]
        MoonshineOnnxCLI["MoonshineOnnxModel"]
    end
    
    subgraph WebRTCDemo["live_captions_web.py (WebRTC Demo)"]
        GradioUI["Gradio Interface"]
        FastRTC["FastRTC<br/>(WebRTC Handler)"]
        MoonshineOnnxWeb["MoonshineOnnxModel"]
    end
    
    subgraph SharedBackend["Shared ONNX Backend"]
        PreprocessONNX["preprocess.onnx"]
        EncodeONNX["encode.onnx"]
        DecodeUncached["uncached_decode.onnx"]
        DecodeCached["cached_decode.onnx"]
        Tokenizer["tokenizer.json"]
    end
    
    Browser --> MoonshineJS
    MoonshineJS --> OnnxWeb
    OnnxWeb --> PreprocessONNX
    OnnxWeb --> EncodeONNX
    OnnxWeb --> DecodeUncached
    
    CLI --> SoundDevice
    SoundDevice --> SileroVAD
    SileroVAD --> MoonshineOnnxCLI
    MoonshineOnnxCLI --> PreprocessONNX
    MoonshineOnnxCLI --> EncodeONNX
    MoonshineOnnxCLI --> DecodeCached
    
    GradioUI --> FastRTC
    FastRTC --> MoonshineOnnxWeb
    MoonshineOnnxWeb --> PreprocessONNX
    MoonshineOnnxWeb --> EncodeONNX
    MoonshineOnnxWeb --> DecodeCached
    
    DecodeUncached --> Tokenizer
    DecodeCached --> Tokenizer
```

Sources: [demo/README.md:22-220](), [demo/moonshine-web/](), [demo/moonshine-onnx/live_captions.py](), [demo/moonshine-onnx/live_captions_web.py]()

## Real-Time Processing Architecture

All three demos implement a common real-time processing pattern, though with different implementations based on their deployment context. The architecture balances responsiveness with accuracy through dual-path transcription: fast partial updates for live feedback and complete segment processing for final results.

### Real-Time Processing Flow with Code Entities

```mermaid
sequenceDiagram
    participant AudioInput["Audio Input<br/>(Microphone/WebRTC)"]
    participant VAD["Voice Activity Detector<br/>(silero-vad/client-side)"]
    participant Buffer["Audio Buffer<br/>(16kHz samples)"]
    participant Model["MoonshineOnnxModel<br/>.generate()"]
    participant Tokenizer["Tokenizer<br/>(tokenizer.json)"]
    participant UI["Output Interface<br/>(Console/Gradio/Browser)"]
    
    Note over AudioInput,UI: Continuous Audio Stream Processing
    
    loop Continuous Capture
        AudioInput->>Buffer: Audio chunks (16kHz)
        Buffer->>VAD: Check for speech activity
        
        alt Speech Detected
            VAD->>Buffer: Mark speech segment
            
            alt Elapsed Time >= MIN_REFRESH_SECS
                Note over Buffer: Fast Refresh Path (Truncated)
                Buffer->>Model: Truncated audio segment<br/>load_audio() -> generate()
                Model->>Tokenizer: Token sequence
                Tokenizer->>UI: Partial transcription<br/>(may have errors)
            end
            
            alt Pause Detected OR Segment > MAX_SPEECH_SECS
                Note over Buffer: Complete Segment Path
                Buffer->>Model: Complete speech segment<br/>load_audio() -> generate()
                Model->>Tokenizer: Token sequence
                Tokenizer->>UI: Complete transcription<br/>(cached for final output)
            end
        else No Speech
            Note over VAD,Buffer: Continue buffering
        end
    end
    
    Note over Model: Model processes at 5x-15x<br/>faster than audio duration
```

Sources: [demo/moonshine-onnx/live_captions.py](), [demo/README.md:164-186]()

### Configuration Parameters

The demos expose several configuration parameters that control the real-time processing behavior:

| Parameter | Purpose | Default Value | Adjustment Guidelines |
|-----------|---------|---------------|---------------------|
| `MIN_REFRESH_SECS` | Minimum time between partial transcriptions | 0.2s | Increase on slower processors; decrease for more responsive updates |
| `MAX_SPEECH_SECS` | Maximum speech segment duration before forced transcription | Varies by demo | Decrease on slower processors to avoid long inference times |
| `model_name` | Model variant to use | `moonshine/base` | Use `moonshine/tiny` (27M params) for faster processing on resource-constrained devices |

Sources: [demo/README.md:174-182]()

## Model Selection for Demos

The demos support both `moonshine/tiny` and `moonshine/base` models. Selection depends on the target hardware and latency requirements:

**Moonshine Tiny (27M parameters)**:
- Use for: Raspberry Pi, slower processors, browser deployment with limited resources
- Real-time factor: Higher (15x+ on many devices)
- Trade-off: Slightly higher WER (12.66% vs 10.07%)

**Moonshine Base (62M parameters)**:
- Use for: Desktop/laptop computers, server deployments
- Real-time factor: Still high (5x-10x on typical hardware)
- Trade-off: Better accuracy but requires more compute

Example command to select model in CLI demo:

```bash
python3 moonshine/demo/moonshine-onnx/live_captions.py --model_name moonshine/tiny
```

Sources: [demo/README.md:112-180]()

## Performance Characteristics

The demos report several performance metrics on exit that help assess system performance:

```
             model_name :  moonshine/base
       MIN_REFRESH_SECS :  0.2s

      number inferences :  25
    mean inference time :  0.14s
  model realtime factor :  27.82x
```

**Key Metrics**:
- **Number of inferences**: Total transcription operations performed
- **Mean inference time**: Average time per transcription (varies with speech segment length)
- **Model realtime factor**: How many times faster than real-time the model processes audio

The real-time factor directly enables the dual-path transcription strategy. With factors of 5x-15x, the model can transcribe speech segments multiple times (partial + final) while still maintaining real-time responsiveness.

Sources: [demo/README.md:119-162]()

## Speech Truncation and Hallucination

An important consideration for real-time demos is that partial transcriptions (from the fast refresh path) involve truncated speech segments. These truncations occur by design to provide responsive live feedback, but come with a trade-off:

**Truncated Speech Behavior**:
- Partial words or incomplete phrases may produce unpredictable transcriptions
- The model may exhibit hallucination on these truncated segments
- Final transcriptions (from complete segments with pauses) provide the best accuracy

**Cached Captions**: The demos maintain a cache of complete segment transcriptions. On exit (Ctrl+C), the cached captions are printed, showing the highest-quality output without truncation artifacts.

Sources: [demo/README.md:170-172]()

## Demo Application Pages

Detailed documentation for each demo application is available in the following pages:

- [Web Browser Demo (moonshine-web)](#9.1) - Client-side inference using `onnxruntime-web`
- [Command-Line Live Captions (live_captions.py)](#9.2) - CLI demo with `silero-vad` and `sounddevice`
- [WebRTC Live Captions (live_captions_web.py)](#9.3) - Web UI using FastRTC and Gradio
- [Voice Activity Detection](#9.4) - Role of `silero-vad` in speech segmentation
- [Performance Tuning for Demos](#9.5) - Adjusting parameters for different hardware

---

# Page: Python Examples

# Command-Line Live Captions (live_captions.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/c++/README.md](examples/c++/README.md)
- [examples/python/basic_transcription.py](examples/python/basic_transcription.py)
- [examples/python/intent_recognition.py](examples/python/intent_recognition.py)
- [examples/python/mic_transcription.py](examples/python/mic_transcription.py)
- [examples/windows/cli-transcriber/README.md](examples/windows/cli-transcriber/README.md)
- [examples/windows/cli-transcriber/download-lib.bat](examples/windows/cli-transcriber/download-lib.bat)
- [python/getting-started-with-moonshine-voice.ipynb](python/getting-started-with-moonshine-voice.ipynb)
- [python/src/moonshine_voice/intent_recognizer.py](python/src/moonshine_voice/intent_recognizer.py)
- [python/src/moonshine_voice/mic_transcriber.py](python/src/moonshine_voice/mic_transcriber.py)
- [scripts/convert_tokenizer.py](scripts/convert_tokenizer.py)
- [scripts/run-core-tests.bat](scripts/run-core-tests.bat)
- [test-assets/intent.wav](test-assets/intent.wav)

</details>



## Purpose

This page documents the command-line live captioning demo application (`live_captions.py`), which demonstrates real-time speech-to-text transcription from microphone input using the Moonshine ONNX model. The demo integrates voice activity detection (VAD) to segment speech, implements a dual-path transcription strategy for responsive live updates, and displays scrolling captions in the terminal.

For browser-based deployment, see [Web Browser Demo (moonshine-web)](#9.1). For server-side WebRTC streaming, see [WebRTC Live Captions](#9.3). For detailed VAD concepts, see [Voice Activity Detection](#9.4). For tuning performance parameters, see [Performance Tuning for Demos](#9.5).

## System Architecture

The live captions demo implements a real-time audio processing pipeline that captures microphone input, detects speech activity, performs incremental transcription, and displays results as scrolling captions.

```mermaid
graph TB
    subgraph "Audio Input Layer"
        MIC["Microphone Hardware"]
        SD["sounddevice<br/>Audio Stream<br/>16kHz, mono"]
    end
    
    subgraph "Processing Pipeline"
        VAD["silero-vad<br/>Voice Activity<br/>Detection"]
        BUF["Audio Buffer<br/>Accumulates speech<br/>segments"]
        
        subgraph "Transcription Logic"
            REFRESH["Refresh Path<br/>MIN_REFRESH_SECS<br/>Truncated segments"]
            TIMEOUT["Timeout Path<br/>MAX_SPEECH_SECS<br/>Complete segments"]
            PAUSE["Pause Detection<br/>Segment boundary<br/>Complete segments"]
        end
        
        MODEL["MoonshineOnnxModel<br/>moonshine/base or<br/>moonshine/tiny"]
    end
    
    subgraph "Output Layer"
        LIVE["Live Captions<br/>Scrolling terminal<br/>output"]
        CACHE["Caption Cache<br/>Paused segments<br/>stored"]
        FINAL["Final Output<br/>Cached captions<br/>on exit"]
    end
    
    MIC --> SD
    SD --> VAD
    VAD --> BUF
    
    BUF --> REFRESH
    BUF --> TIMEOUT
    BUF --> PAUSE
    
    REFRESH --> MODEL
    TIMEOUT --> MODEL
    PAUSE --> MODEL
    
    MODEL --> LIVE
    PAUSE --> CACHE
    CACHE --> FINAL
```

**Sources:** [demo/README.md:56-186]()

## Dependencies and Requirements

The live captions demo requires specific Python packages beyond the base `useful-moonshine-onnx` installation:

| Dependency | Purpose | Notes |
|------------|---------|-------|
| `useful-moonshine-onnx` | Core Moonshine ONNX inference | Provides `MoonshineOnnxModel` class |
| `silero_vad` | Voice activity detection | Introduces `torch` dependency |
| `sounddevice` | Audio I/O from microphone | Requires `portaudio19-dev` on Ubuntu |
| `numba` | JIT compilation acceleration | Must be installed before other deps |

**Sources:** [demo/moonshine-onnx/requirements.txt:1-4](), [demo/README.md:83-102]()

### Platform-Specific Setup

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install -y portaudio19-dev
```

The `portaudio19-dev` package is required for `sounddevice` to access audio hardware on Linux systems.

**Installation sequence:**
```bash
# Install numba first to avoid llvmlite build failures
uv pip install numba

# Install demo requirements
uv pip install -r moonshine/demo/moonshine-onnx/requirements.txt
```

**Tested platforms:**
- macOS 14.1 on MacBook Pro M3
- Ubuntu 22.04 and 24.04 VMs on MacBook Pro M2
- Debian 12.8 (64-bit) on Raspberry Pi 5

**Sources:** [demo/README.md:62-102]()

## Running the Demo

### Basic Execution

```bash
python3 moonshine/demo/moonshine-onnx/live_captions.py
```

By default, this loads the `moonshine/base` ONNX model and begins capturing from the system's default microphone.

### Command-Line Options

| Option | Values | Default | Description |
|--------|--------|---------|-------------|
| `--model_name` | `moonshine/base`, `moonshine/tiny` | `moonshine/base` | Selects model variant |

Example with tiny model:
```bash
python3 moonshine/demo/moonshine-onnx/live_captions.py --model_name moonshine/tiny
```

### Runtime Behavior

1. Script loads the specified Moonshine ONNX model
2. Opens audio stream from default microphone
3. Displays message: "Press Ctrl+C to quit live captions."
4. Shows scrolling captions as speech is detected
5. Press `Ctrl+C` to exit and display final metrics and cached captions

**Example output:**
```console
Loading Moonshine model 'moonshine/base' (ONNX runtime) ...
Press Ctrl+C to quit live captions.

hine base model being used to generate live captions while someone is speaking. ^C

             model_name :  moonshine/base
       MIN_REFRESH_SECS :  0.2s

      number inferences :  25
    mean inference time :  0.14s
  model realtime factor :  27.82x

Cached captions.
This is an example of the Moonshine base model being used to generate live captions while someone is speaking.
```

**Sources:** [demo/README.md:104-137]()

## Core Components and Data Flow

### Real-Time Processing Pipeline

The demo implements three parallel transcription paths to balance responsiveness with accuracy:

```mermaid
sequenceDiagram
    participant MIC as sounddevice<br/>audio_callback
    participant VAD as silero_vad<br/>speech detector
    participant BUF as audio_buffer<br/>np.ndarray
    participant LOGIC as Transcription<br/>Logic
    participant MODEL as MoonshineOnnxModel<br/>generate()
    participant OUT as Terminal<br/>Output
    
    Note over MIC,OUT: Continuous Audio Stream (16kHz mono)
    
    loop Every audio chunk
        MIC->>BUF: Append audio samples
        BUF->>VAD: Check speech activity
        
        alt Speech detected
            VAD->>BUF: Mark as speech
            
            alt Time since last ≥ MIN_REFRESH_SECS
                Note over LOGIC: Refresh Path (Fast)
                BUF->>LOGIC: Truncated segment
                LOGIC->>MODEL: Transcribe partial audio
                MODEL->>OUT: Display live caption<br/>(may contain errors)
            end
            
            alt Speech duration ≥ MAX_SPEECH_SECS
                Note over LOGIC: Timeout Path
                BUF->>LOGIC: Complete segment
                LOGIC->>MODEL: Transcribe full audio
                MODEL->>OUT: Display caption
                BUF->>BUF: Clear buffer
            end
            
        else Pause detected after speech
            Note over LOGIC: Pause Path (Accurate)
            BUF->>LOGIC: Complete speech segment
            LOGIC->>MODEL: Transcribe complete audio
            MODEL->>OUT: Display caption
            MODEL->>OUT: Cache caption
            BUF->>BUF: Clear buffer
        end
    end
    
    Note over OUT: On Ctrl+C: Display metrics<br/>and cached captions
```

**Sources:** [demo/README.md:60-61](), [demo/README.md:168-169]()

### Voice Activity Detection Integration

The `silero-vad` package provides speech detection to segment the continuous audio stream into discrete speech regions:

```mermaid
graph LR
    subgraph "VAD Processing"
        AUDIO["Audio Chunks<br/>512 samples<br/>@ 16kHz"]
        VAD_MODEL["silero-vad<br/>Model"]
        PROB["Speech<br/>Probability<br/>0.0 to 1.0"]
        THRESH["Threshold<br/>Comparison"]
        STATE["Speech State<br/>Active/Inactive"]
    end
    
    AUDIO --> VAD_MODEL
    VAD_MODEL --> PROB
    PROB --> THRESH
    THRESH --> STATE
    
    STATE --> |"Active"| ACCUMULATE["Accumulate in<br/>buffer"]
    STATE --> |"Inactive after speech"| TRIGGER["Trigger pause<br/>transcription"]
```

The VAD enables:
- **Speech segmentation**: Identifies start/end of speech regions
- **Pause detection**: Triggers transcription when speaker pauses
- **Noise filtering**: Prevents transcription of non-speech audio

**Sources:** [demo/README.md:60-61]()

### Audio Buffer Management

The script maintains an audio buffer that accumulates samples between transcription events:

| Buffer Operation | Trigger Condition | Action |
|------------------|-------------------|--------|
| **Accumulate** | Speech detected by VAD | Append audio samples |
| **Refresh transcription** | Time ≥ MIN_REFRESH_SECS | Transcribe buffer (keep buffered) |
| **Timeout transcription** | Duration ≥ MAX_SPEECH_SECS | Transcribe and clear buffer |
| **Pause transcription** | VAD detects pause | Transcribe, cache, and clear buffer |

The buffer strategy enables frequent UI updates (refresh path) while preserving complete segments (pause path) for accurate final transcripts.

**Sources:** [demo/README.md:168-169]()

## Configuration Parameters

### MIN_REFRESH_SECS

Controls the minimum time interval between live caption updates.

**Default value:** 0.2 seconds

**Behavior:**
- Determines how frequently truncated segments are sent to the model
- Lower values = more responsive captions (may show partial words)
- Higher values = less frequent updates (smoother but slower)

**Performance constraint:** If model inference time exceeds `MIN_REFRESH_SECS`, the parameter becomes ineffective and the actual refresh rate is limited by inference speed.

**Tuning guidance:**
- Fast hardware (M1/M2/M3, modern x86): 0.1-0.2s with `base` model
- Slower hardware (Raspberry Pi, older CPUs): 0.5-1.0s or use `tiny` model
- Ultra-responsive (powerful hardware): 0.05-0.1s with `tiny` model

**Sources:** [demo/README.md:128](), [demo/README.md:182]()

### MAX_SPEECH_SECS

Sets the maximum duration of continuous speech before forcing a transcription.

**Purpose:**
- Prevents the audio buffer from growing indefinitely
- Controls maximum inference time (longer segments = slower inference)
- Balances memory usage with transcription quality

**Trade-offs:**
- Lower values: Faster inference, more frequent segmentation
- Higher values: Better handling of long continuous speech

**Sources:** [demo/README.md:182]()

### Model Selection

| Model | Parameters | Inference Speed | Use Case |
|-------|-----------|----------------|----------|
| `moonshine/base` | 62M | ~0.14s (M2) | Default, better accuracy |
| `moonshine/tiny` | 27M | Faster | Slower processors, lower latency |

**Selection command:**
```bash
# For slower processors or lower latency requirements
python3 ./moonshine/demo/moonshine-onnx/live_captions.py --model_name moonshine/tiny
```

**Sources:** [demo/README.md:112](), [demo/README.md:176-179]()

## Performance Metrics

The demo displays comprehensive performance metrics on exit:

```mermaid
graph TD
    subgraph "Metrics Collection"
        INFER["number inferences<br/>Count of model.generate() calls"]
        TIME["mean inference time<br/>Average transcription latency"]
        RTF["model realtime factor<br/>Audio duration ÷ inference time"]
    end
    
    subgraph "Performance Interpretation"
        RTF --> FAST["RTF > 1.0<br/>Faster than realtime"]
        RTF --> SLOW["RTF < 1.0<br/>Slower than realtime"]
        
        FAST --> VIABLE["Viable for<br/>live captions"]
        SLOW --> NOT_VIABLE["Not viable<br/>without optimization"]
    end
```

**Example metrics output:**
```
number inferences :  25
mean inference time :  0.14s
model realtime factor :  27.82x
```

**Interpretation:**
- **27.82x real-time factor**: Model processes audio 27.82× faster than audio duration
- Enables responsive live captions with MIN_REFRESH_SECS = 0.2s
- Higher RTF allows more aggressive MIN_REFRESH_SECS values

**Variability factors:**
- Speaking style (pauses create shorter segments → faster inference)
- Audio segment length (shorter segments infer faster due to variable-length processing)
- Hardware capabilities
- Model selection (tiny vs base)

**Sources:** [demo/README.md:130-136](), [demo/README.md:184-186]()

## Caption Display and Caching Strategy

### Scrolling Live Captions

The script displays transcriptions as they're generated, creating a scrolling caption effect in the terminal. These live captions may contain:
- Partial transcriptions from truncated audio (refresh path)
- Complete segment transcriptions (timeout/pause paths)
- Transcription errors from incomplete words

### Cached Captions

When VAD detects a pause after speech:
1. Complete speech segment is transcribed
2. Transcription is stored in cache
3. On script exit (`Ctrl+C`), cached captions are printed

**Cached captions provide:**
- Higher accuracy (complete speech segments)
- No truncated words
- Best representation of spoken content

**Example:**
```
Live captions during runtime:
hine base model being used to generate live captions while someone is speaking.

Cached captions on exit:
This is an example of the Moonshine base model being used to generate live captions while someone is speaking.
```

**Sources:** [demo/README.md:168-172]()

## Known Behaviors and Considerations

### Speech Truncation and Hallucination

**Cause:** The refresh path intentionally truncates speech to achieve frequent updates. Truncated audio contains partial words, which leads to unpredictable transcriptions.

**Manifestations:**
- Missing words at segment boundaries
- Incorrect transcriptions of partial words
- "Hallucinated" words that don't match speech

**Mitigation:**
- Cached captions (pause-based) provide accurate transcriptions
- Review final cached output for ground truth
- Adjust MIN_REFRESH_SECS to reduce truncation frequency

**Sources:** [demo/README.md:170-172]()

### Hardware-Specific Tuning

**Slower processors (Raspberry Pi, older CPUs):**
```bash
# Use tiny model
python3 ./moonshine/demo/moonshine-onnx/live_captions.py --model_name moonshine/tiny

# Consider adjusting (in script code):
# - Increase MIN_REFRESH_SECS (0.5-1.0s)
# - Decrease MAX_SPEECH_SECS (limit inference time)
```

**Faster processors (M1/M2/M3, modern x86):**
```bash
# Use base model with aggressive refresh
# Consider adjusting (in script code):
# - Decrease MIN_REFRESH_SECS (0.1s or lower)
```

**Sources:** [demo/README.md:174-182]()

### Comparative Performance

**Moonshine base vs Faster-Whisper base (Ubuntu 24.04 VM, M2):**

| Metric | Moonshine | Faster-Whisper | Speedup |
|--------|-----------|----------------|---------|
| MIN_REFRESH_SECS | 0.2s | 1.2s | — |
| Mean inference time | 0.14s | 1.02s | 7.3× |
| Real-time factor | 27.82× | 4.82× | 5.8× |

Moonshine enables significantly more responsive live captions due to faster inference.

**Sources:** [demo/README.md:139-162]()

## Script Customization

The demo script serves as a reference implementation that can be customized:

**Common modifications:**
- Adjust display format (console vs GUI)
- Modify VAD sensitivity
- Add post-processing (punctuation, formatting)
- Implement audio recording/logging
- Integrate with other applications

**Key integration points:**
- `MoonshineOnnxModel` instance for transcription
- `silero-vad` for speech detection
- `sounddevice` callbacks for audio capture
- Buffer management logic for segment handling

**Sources:** [demo/README.md:166-167]()

---

# Page: Swift Examples

# Swift Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ios/Transcriber/Transcriber.xcodeproj/project.pbxproj](examples/ios/Transcriber/Transcriber.xcodeproj/project.pbxproj)
- [examples/ios/Transcriber/Transcriber/ContentView.swift](examples/ios/Transcriber/Transcriber/ContentView.swift)
- [examples/ios/Transcriber/Transcriber/TranscriberApp.swift](examples/ios/Transcriber/Transcriber/TranscriberApp.swift)
- [examples/ios/Transcriber/models/base-en/decoder_model_merged.ort](examples/ios/Transcriber/models/base-en/decoder_model_merged.ort)
- [examples/ios/Transcriber/models/base-en/encoder_model.ort](examples/ios/Transcriber/models/base-en/encoder_model.ort)
- [examples/ios/Transcriber/models/base-en/tokenizer.bin](examples/ios/Transcriber/models/base-en/tokenizer.bin)
- [examples/macos/BasicTranscription/BasicTranscription.xcodeproj/project.pbxproj](examples/macos/BasicTranscription/BasicTranscription.xcodeproj/project.pbxproj)
- [examples/macos/BasicTranscription/README.md](examples/macos/BasicTranscription/README.md)
- [examples/macos/BasicTranscription/Sources/BasicTranscription/main.swift](examples/macos/BasicTranscription/Sources/BasicTranscription/main.swift)
- [examples/macos/MicTranscription/MicTranscription.xcodeproj/project.pbxproj](examples/macos/MicTranscription/MicTranscription.xcodeproj/project.pbxproj)
- [examples/macos/MicTranscription/Package.swift](examples/macos/MicTranscription/Package.swift)
- [examples/macos/MicTranscription/README.md](examples/macos/MicTranscription/README.md)
- [examples/windows/cli-transcriber/cli-transcriber.cpp](examples/windows/cli-transcriber/cli-transcriber.cpp)

</details>



This page describes the Swift example applications included in the repository. Each example targets a different platform and use case, demonstrating how to integrate the `MoonshineVoice` Swift package for on-device transcription. For documentation on the underlying Swift API classes used by these examples, see [Swift API](#5), [Transcriber and Stream](#5.1), and [MicTranscriber](#5.2). For setup instructions, see [Swift Package Integration](#5.3).

---

## Overview

| Example | Platform | Build System | Primary API Used | Demonstrates |
|---|---|---|---|---|
| `BasicTranscription` | macOS | SPM / Xcode | `Transcriber` | Non-streaming and streaming transcription from WAV files |
| `MicTranscription` | macOS | SPM / Xcode | `MicTranscriber` | Live microphone capture and streaming transcription |
| `Transcriber` (iOS app) | iOS | Xcode | `MicTranscriber`, SwiftUI | Full iOS app with recording UI and live transcription display |

All examples pull the `Moonshine` product from the `moonshine-swift` SPM package at `https://github.com/moonshine-ai/moonshine-swift.git`, version `>= 0.0.49`.

---

## macOS BasicTranscription

**Location:** `examples/macos/BasicTranscription/`

This command-line tool demonstrates both non-streaming (batch) and streaming transcription modes using the `Transcriber` class. It mirrors the functionality of the Python `basic_transcription.py` script.

### Project Structure

```
BasicTranscription/
├── Sources/BasicTranscription/
│   └── main.swift
├── Package.swift              (SPM manifest, if present)
└── BasicTranscription.xcodeproj/
```

The Xcode project declares a remote SPM dependency on `moonshine-swift` and links the `Moonshine` framework product.

Sources: [examples/macos/BasicTranscription/Sources/BasicTranscription/main.swift:1-217](), [examples/macos/BasicTranscription/BasicTranscription.xcodeproj/project.pbxproj:302-318]()

### What It Demonstrates

**Non-streaming transcription (`transcribeWithoutStreaming`):**

The function `transcribeWithoutStreaming` [examples/macos/BasicTranscription/Sources/BasicTranscription/main.swift:5-23]() calls `Transcriber.transcribeWithoutStreaming(audioData:sampleRate:flags:)` and iterates over the returned `transcript.lines`, printing each line's start time, end time, and text.

**Streaming transcription with event listener:**

The function `transcribeWithStreaming` [examples/macos/BasicTranscription/Sources/BasicTranscription/main.swift:26-73]() defines a local class `TestListener` that conforms to the `TranscriptEventListener` protocol. It handles three events:

| Method | Trigger |
|---|---|
| `onLineStarted(_:)` | A new speech segment begins |
| `onLineTextChanged(_:)` | In-progress text updates |
| `onLineCompleted(_:)` | A segment is finalized |

Audio is fed in 100 ms chunks using `Transcriber.addAudio(_:sampleRate:)` in a loop.

**Command-line argument parsing:**

The `Arguments` struct [examples/macos/BasicTranscription/Sources/BasicTranscription/main.swift:77-81]() and `parseArguments()` function accept `--language`/`-l` and `--model-arch`/`-m`. The `ModelArch` enum values supported are `.tiny`, `.base`, `.tinyStreaming`, `.baseStreaming`, `.smallStreaming`, `.mediumStreaming` [examples/macos/BasicTranscription/Sources/BasicTranscription/main.swift:103-116]().

**Model and asset resolution:**

Model files are resolved from the framework bundle at runtime [examples/macos/BasicTranscription/Sources/BasicTranscription/main.swift:150-162]():

```
<framework bundle>/Resources/test-assets/tiny-en/
```

The default audio input is `test-assets/two_cities.wav`.

### Streaming Flow Diagram

**BasicTranscription streaming pipeline**

```mermaid
sequenceDiagram
    participant "main()" as main
    participant "Transcriber" as TR
    participant "TestListener" as TL
    main->>TR: "addListener(TestListener)"
    main->>TR: "start()"
    loop "100ms chunks"
        main->>TR: "addAudio(chunk, sampleRate)"
        TR-->>TL: "onLineStarted / onLineTextChanged / onLineCompleted"
    end
    main->>TR: "stop()"
```

Sources: [examples/macos/BasicTranscription/Sources/BasicTranscription/main.swift:26-73]()

### Building and Running

The project can be built two ways:

- **Swift Package Manager:** `swift build` in the `examples/macos/BasicTranscription/` directory.
- **Xcode:** Open `BasicTranscription.xcodeproj`, select the `BasicTranscription` scheme, and build (`⌘R`).

```
swift run BasicTranscription                              # uses bundled test file
swift run BasicTranscription path/to/audio.wav            # specific file
swift run BasicTranscription --language en --model-arch tiny path/to/audio.wav
```

Sources: [examples/macos/BasicTranscription/README.md:14-52]()

---

## macOS MicTranscription

**Location:** `examples/macos/MicTranscription/`

This command-line tool demonstrates real-time microphone transcription using `MicTranscriber`.

### Project Structure

```
MicTranscription/
├── Sources/MicTranscription/
│   └── main.swift
├── Package.swift
└── MicTranscription.xcodeproj/
```

The `Package.swift` manifest [examples/macos/MicTranscription/Package.swift:1-22]() declares:
- Platform: `.macOS(.v13)` minimum
- SPM dependency: `moonshine-swift` at `>= 0.0.49`
- Product dependency: `.product(name: "Moonshine", package: "moonshine-swift")`

A commented-out alternative allows switching to a locally-built copy of the Swift package by replacing the remote dependency with `.package(path: "../../../swift")`. This pattern is documented further in [Swift Package Integration](#5.3).

### Building and Running

Same two paths as `BasicTranscription`:

```
swift build          # in examples/macos/MicTranscription/
swift run MicTranscription
```

Or open `MicTranscription.xcodeproj` in Xcode.

Sources: [examples/macos/MicTranscription/Package.swift:1-22](), [examples/macos/MicTranscription/MicTranscription.xcodeproj/project.pbxproj:298-315]()

---

## iOS Transcriber App

**Location:** `examples/ios/Transcriber/`

This is a full SwiftUI iOS application targeting iOS 18.4. It demonstrates live microphone transcription with a scrolling transcript display and a recording toggle button.

### Project Structure

```
Transcriber/
├── Transcriber/
│   ├── TranscriberApp.swift       (@main app entry point)
│   ├── ContentView.swift          (SwiftUI view)
│   └── ...
├── TranscriberTests/
├── TranscriberUITests/
├── models/
│   └── base-en/
│       ├── encoder_model.ort
│       ├── decoder_model_merged.ort
│       └── tokenizer.bin
└── Transcriber.xcodeproj/
```

The `models/` directory is bundled as a resource in the app target [examples/ios/Transcriber/Transcriber.xcodeproj/project.pbxproj:11-12](), making the model files available at runtime inside the app bundle.

Sources: [examples/ios/Transcriber/Transcriber.xcodeproj/project.pbxproj:1-597]()

### Key Classes

| Class/Type | File | Role |
|---|---|---|
| `TranscriberApp` | `TranscriberApp.swift` | `@main` App entry point; owns `MicTranscriber` and `@State` arrays |
| `ContentView` | `ContentView.swift` | SwiftUI view displaying `[TranscriptLine]` and the mic toggle button |
| `MicTranscriber` | (from `MoonshineVoice` package) | Handles microphone capture and event emission |
| `TranscriptLine` | (from `MoonshineVoice` package) | Individual transcript segment; has `.lineId`, `.text`, `.startTime` |

### Application Flow

**iOS Transcriber app data flow**

```mermaid
flowchart TD
    A["TranscriberApp (@main)"] -->|"initializes"| B["MicTranscriber\n(modelPath: /models/base-en/, modelArch: .base)"]
    A -->|"owns @State"| C["messages: [TranscriptLine]"]
    A -->|"owns @State"| D["isRecording: Bool"]
    D -->|"onChange"| E["handleRecordingChanged()"]
    E -->|"true"| F["MicTranscriber.start()"]
    E -->|"false"| G["MicTranscriber.stop()"]
    B -->|"addListener closure"| H["LineStarted event"]
    B -->|"addListener closure"| I["LineTextChanged event"]
    B -->|"addListener closure"| J["LineCompleted event"]
    H -->|"addNewMessage(event.line)"| C
    I -->|"updateLatestMessage(event.line)"| C
    J -->|"updateLatestMessage or removeLast"| C
    C -->|"@Binding"| K["ContentView"]
    D -->|"@Binding"| K
    K -->|"ForEach messages"| L["Text(message.text)"]
    K -->|"Button tap"| D
```

Sources: [examples/ios/Transcriber/Transcriber/TranscriberApp.swift:1-91](), [examples/ios/Transcriber/Transcriber/ContentView.swift:1-71]()

### TranscriberApp Initialization

`TranscriberApp` [examples/ios/Transcriber/Transcriber/TranscriberApp.swift:13-90]() initializes `MicTranscriber` inside a `.task` modifier at app launch. The initialization sequence is:

1. Retrieve the framework bundle via `Transcriber.frameworkBundle`.
2. Resolve the model path: `<resourcePath>/models/base-en/`.
3. Create `MicTranscriber(modelPath:modelArch:)` with `ModelArch.base`.
4. Register a closure-based listener using `transcriber.addListener { event in ... }`.

The listener inspects event type and updates `messages: [TranscriptLine]` accordingly:

- `LineStarted` → `messages.append(event.line)` (adds a new row)
- `LineTextChanged` → `messages[messages.count - 1] = event.line` (updates current row in-place)
- `LineCompleted` → remove the last entry if text is empty, otherwise update it

Sources: [examples/ios/Transcriber/Transcriber/TranscriberApp.swift:22-64]()

### ContentView

`ContentView` [examples/ios/Transcriber/Transcriber/ContentView.swift:12-71]() accepts two `@Binding` values: `isRecording: Bool` and `messages: [TranscriptLine]`. Its layout:

- A `ScrollView` containing a `VStack` of `Text` views, one per `TranscriptLine` identified by `lineId`.
- Auto-scrolls to `"bottom"` whenever `messages.count` or `messages.last?.text` changes.
- A `Button` at the bottom toggles `isRecording`; the icon switches between `"mic"` and `"mic.fill"`.

### iOS App Permissions

The `Info.plist` key `NSMicrophoneUsageDescription` is set to `"This app uses the microphone to transcribe your speech in real-time."` [examples/ios/Transcriber/Transcriber.xcodeproj/project.pbxproj:421](), which is required by iOS for microphone access. The deployment target is iOS 18.4.

Sources: [examples/ios/Transcriber/Transcriber.xcodeproj/project.pbxproj:338-421]()

---

## Cross-Example API Usage Summary

**API usage across Swift examples**

```mermaid
flowchart LR
    subgraph "macOS BasicTranscription"
        BT_main["main.swift"]
        BT_TR["Transcriber"]
        BT_WO["transcribeWithoutStreaming()"]
        BT_ST["start() / addAudio() / stop()"]
        BT_LS["TestListener\n(TranscriptEventListener)"]
        BT_main --> BT_TR
        BT_TR --> BT_WO
        BT_TR --> BT_ST
        BT_ST --> BT_LS
    end

    subgraph "macOS MicTranscription"
        MT_main["main.swift"]
        MT_MT["MicTranscriber"]
        MT_main --> MT_MT
    end

    subgraph "iOS Transcriber"
        IOS_App["TranscriberApp"]
        IOS_CV["ContentView"]
        IOS_MT["MicTranscriber"]
        IOS_TL["TranscriptLine[]"]
        IOS_App --> IOS_MT
        IOS_App --> IOS_TL
        IOS_TL --> IOS_CV
    end

    MV["MoonshineVoice\n(moonshine-swift SPM package)"]
    BT_TR --- MV
    MT_MT --- MV
    IOS_MT --- MV
```

Sources: [examples/macos/BasicTranscription/Sources/BasicTranscription/main.swift:1-217](), [examples/macos/MicTranscription/Package.swift:1-22](), [examples/ios/Transcriber/Transcriber/TranscriberApp.swift:1-91]()

---

## Common Patterns

### Listener Registration

Both `BasicTranscription` and the iOS `Transcriber` app register listeners before calling `start()`. `BasicTranscription` uses a concrete class conforming to `TranscriptEventListener` [examples/macos/BasicTranscription/Sources/BasicTranscription/main.swift:32-53](). The iOS app uses the closure overload of `addListener` [examples/ios/Transcriber/Transcriber/TranscriberApp.swift:40-53]().

### Model Path Resolution

Both examples resolve model files from the framework bundle at runtime rather than hard-coding absolute paths:

```swift
Transcriber.frameworkBundle?.resourcePath
```

`BasicTranscription` appends `/test-assets/tiny-en` [examples/macos/BasicTranscription/Sources/BasicTranscription/main.swift:160-162](); the iOS app appends `/models/base-en/` [examples/ios/Transcriber/Transcriber/TranscriberApp.swift:32-33]().

### Local Package Development Override

Both `MicTranscription/Package.swift` and the Xcode project files contain commented-out lines for substituting the published SPM package with a local path build:

```swift
// .package(path: "../../../swift")
```

[examples/macos/MicTranscription/Package.swift:9]()

This pattern enables testing against local changes to the `swift/` package directory without publishing a new release. See [Swift Package Integration](#5.3) for the full workflow.

---

# Page: C++ Examples

# C++ Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [examples/c++/transcriber.cpp](examples/c++/transcriber.cpp)
- [examples/macos/BasicTranscription/README.md](examples/macos/BasicTranscription/README.md)
- [examples/macos/BasicTranscription/Sources/BasicTranscription/main.swift](examples/macos/BasicTranscription/Sources/BasicTranscription/main.swift)
- [examples/macos/MicTranscription/README.md](examples/macos/MicTranscription/README.md)
- [examples/windows/cli-transcriber/cli-transcriber.cpp](examples/windows/cli-transcriber/cli-transcriber.cpp)

</details>



This page covers the two C++ example programs included in the Moonshine repository: a cross-platform WAV file transcriber and a Windows-specific live microphone transcriber. Both examples demonstrate direct use of the `moonshine::` C++ API defined in `moonshine-cpp.h`.

For the C++ API reference itself, see [C++ Transcriber and Stream](#7.1). For building the C++ core library that these examples link against, see [Building the C++ Core](#10.1). For Python equivalents of these patterns, see [Python Examples](#11.1).

---

## Examples at a Glance

| Example | Path | Platform | Input | Key Classes |
|---|---|---|---|---|
| WAV file transcriber | `examples/c++/transcriber.cpp` | Cross-platform | WAV file | `AudioProducer`, `PrintLinesListener` |
| Windows CLI transcriber | `examples/windows/cli-transcriber/cli-transcriber.cpp` | Windows only | WASAPI microphone | `MicrophoneCapture`, `TranscriptionListener` |

---

## WAV File Transcriber

**Path:** `examples/c++/transcriber.cpp`

This example reads a 16-bit PCM WAV file, feeds it to a `moonshine::Transcriber` in small chunks, and prints transcript events to stdout. It mirrors what the Python `basic_transcription.py` script does.

### Class Structure

**WAV File Transcriber component diagram:**

```mermaid
flowchart TD
    main["main()"]
    AP["AudioProducer\n(loads WAV, yields chunks)"]
    TR["moonshine::Transcriber\n(model_path, model_arch)"]
    PL["PrintLinesListener\n: moonshine::TranscriptEventListener"]
    LS["onLineStarted\nonLineTextChanged\nonLineCompleted"]

    main --> AP
    main --> TR
    main --> PL
    PL --> LS
    TR -->|"addListener(&listener)"| PL
    TR -->|"start()"| TR
    AP -->|"getNextAudio(chunk)"| main
    main -->|"addAudio(chunk, sample_rate)"| TR
    main -->|"updateTranscription()"| TR
    main -->|"stop()"| TR
```

Sources: [examples/c++/transcriber.cpp:1-92]()

### `AudioProducer`

Defined at [examples/c++/transcriber.cpp:8-35](), `AudioProducer` is a self-contained WAV parser and chunk iterator.

- Constructor accepts a `wav_path` string and an optional `chunk_duration_seconds` (default `0.0214f` seconds, approximately 21 ms at 16 kHz).
- `loadWavData()` ([examples/c++/transcriber.cpp:94-194]()) manually reads the RIFF/WAVE format. It only supports **16-bit PCM** WAV files; other formats throw `std::runtime_error`.
- `getNextAudio(std::vector<float> &out)` advances an internal cursor and fills `out` with the next chunk. Returns `false` when the file is exhausted.
- Samples are normalized from `int16_t` to `float` by dividing by `32768.0f`.

### `PrintLinesListener`

Defined at [examples/c++/transcriber.cpp:37-48](), `PrintLinesListener` extends `moonshine::TranscriptEventListener` and prints each event:

| Method | Output |
|---|---|
| `onLineStarted` | `"Line started: <text>"` |
| `onLineTextChanged` | `"Line text changed: <text>"` |
| `onLineCompleted` | `"Line completed: <text>"` |

`onError` is not overridden; the base class no-op applies.

### Main Loop

[examples/c++/transcriber.cpp:51-92]()

The `main()` function accepts four optional command-line flags:

| Flag | Default | Description |
|---|---|---|
| `-m` / `--model-path` | `../../test-assets/tiny-en` | Path to model directory |
| `-a` / `--model-arch` | `0` (TINY) | Integer-cast `moonshine::ModelArch` enum value |
| `-w` / `--wav-path` | `../../test-assets/two_cities.wav` | Input WAV file |
| `-t` / `--transcription-interval` | `0.481` | Seconds between `updateTranscription()` calls |

The loop calls `transcriber.updateTranscription()` once every `transcription_interval_seconds` worth of samples rather than after every chunk. This controls transcription frequency independently of audio chunk size.

**Audio processing loop flow:**

```mermaid
flowchart LR
    A["getNextAudio(chunk)"] --> B["addAudio(chunk, sample_rate)"]
    B --> C{"samples_since_last_transcription\n>= threshold?"}
    C -- "No" --> A
    C -- "Yes" --> D["updateTranscription()"]
    D --> E["reset counter"]
    E --> A
    A -- "returns false" --> F["transcriber.stop()"]
```

Sources: [examples/c++/transcriber.cpp:77-91]()

---

## Windows CLI Transcriber (WASAPI)

**Path:** `examples/windows/cli-transcriber/cli-transcriber.cpp`

This example captures live microphone audio on Windows using the WASAPI (Windows Audio Session API) and streams it into `moonshine::Transcriber` in real time. It is a Windows-only program due to its dependency on `mmdeviceapi.h`, `audioclient.h`, and `ole32.lib`.

### Class Structure

**Windows CLI Transcriber component diagram:**

```mermaid
flowchart TD
    main2["main()"]
    CI["COMInitializer\n(RAII COM init/uninit)"]
    MC["MicrophoneCapture\n(WASAPI capture)"]
    TR2["moonshine::Transcriber\n(model_path, model_arch)"]
    TL["TranscriptionListener\n: moonshine::TranscriptEventListener"]
    CL["CaptureLoop()\n(background thread)"]
    CB["audio_callback_\n(lambda -> addAudio)"]

    main2 --> CI
    main2 --> MC
    main2 --> TR2
    main2 --> TL
    TR2 -->|"addListener(&listener)"| TL
    TR2 -->|"start()"| TR2
    MC -->|"SetAudioCallback(lambda)"| CB
    MC -->|"Start()"| CL
    CL -->|"calls"| CB
    CB -->|"transcriber.addAudio(audio, rate)"| TR2
```

Sources: [examples/windows/cli-transcriber/cli-transcriber.cpp:1-401]()

### `COMInitializer`

[examples/windows/cli-transcriber/cli-transcriber.cpp:21-30]()

A simple RAII wrapper that calls `CoInitializeEx(nullptr, COINIT_MULTITHREADED)` in its constructor and `CoUninitialize()` in its destructor. Required before any WASAPI calls.

### `TranscriptionListener`

[examples/windows/cli-transcriber/cli-transcriber.cpp:33-65]()

Extends `moonshine::TranscriptEventListener`. Unlike `PrintLinesListener` in the WAV example, this listener is designed for live terminal output:

- Uses a `std::mutex` (`output_mutex_`) to prevent interleaved output from the capture thread.
- `onLineTextChanged` overwrites the current terminal line using `\r` and whitespace padding, giving an in-place "live update" effect.
- `onLineCompleted` commits the final text with `std::endl`.
- `onError` writes to `std::cerr`.
- Tracks `last_line_length_` to correctly erase the previous line before printing a new one.

### `MicrophoneCapture`

[examples/windows/cli-transcriber/cli-transcriber.cpp:68-317]()

Encapsulates the full WASAPI capture pipeline.

**Initialization sequence (`Initialize()`):**

```mermaid
sequenceDiagram
    participant main as "main()"
    participant mic as "MicrophoneCapture"
    participant wasapi as "WASAPI (Windows)"

    main->>mic: "Initialize()"
    mic->>wasapi: "CoCreateInstance(MMDeviceEnumerator)"
    mic->>wasapi: "GetDefaultAudioEndpoint(eCapture)"
    mic->>wasapi: "device->Activate(IAudioClient)"
    mic->>wasapi: "audio_client->GetMixFormat()"
    mic->>wasapi: "audio_client->Initialize(desired 16kHz/float32/mono)"
    alt "AUDCLNT_E_UNSUPPORTED_FORMAT"
        mic->>wasapi: "audio_client->Initialize(native format)"
        mic->>mic: "store actual_sample_rate_, actual_channels_"
    end
    mic->>wasapi: "audio_client->GetService(IAudioCaptureClient)"
    mic->>wasapi: "audio_client->GetBufferSize()"
```

Sources: [examples/windows/cli-transcriber/cli-transcriber.cpp:92-187]()

The capture targets 16 kHz, 32-bit float, mono. If the device does not support this format directly, it falls back to the device's native mix format and stores `actual_sample_rate_` and `actual_channels_` for conversion in `CaptureLoop`.

**Audio format conversion in `CaptureLoop()`:**

| Condition | Action |
|---|---|
| Format matches (16 kHz, mono) | Direct `reinterpret_cast<float*>` copy |
| Multi-channel | Average channels to mono per frame |
| Sample rate differs | Simple decimation (ratio-based index mapping) |

> **Note:** The decimation-based resampling is intentionally basic. The code comments acknowledge this and recommend a proper resampling library for production use.

`CaptureLoop` runs in a `std::thread` and calls the registered `audio_callback_` with each captured buffer. The capture thread sleeps for half the buffer duration between polls to avoid busy-waiting.

### Main Function

[examples/windows/cli-transcriber/cli-transcriber.cpp:319-401]()

Accepts two optional flags:

| Flag | Default | Description |
|---|---|---|
| `-m` / `--model-path` | `../../../test-assets/tiny-en` | Path to model directory |
| `-a` / `--model-arch` | `0` (TINY) | Integer-cast `moonshine::ModelArch` enum |

The audio callback is a lambda that calls `transcriber.addAudio(audio_data, sample_rate)` and catches `moonshine::MoonshineException`. Because streaming transcription is event-driven, there is no explicit `updateTranscription()` call; the Transcriber handles this internally when audio is fed. The process runs until Ctrl+C terminates it; destructors clean up WASAPI resources.

---

## Comparison of the Two Examples

| Aspect | `transcriber.cpp` | `cli-transcriber.cpp` |
|---|---|---|
| Platform | Cross-platform | Windows only |
| Audio source | WAV file | WASAPI microphone |
| Transcription trigger | Explicit `updateTranscription()` on interval | Implicit (stream-driven via `addAudio`) |
| Threading | Single-threaded | Capture thread + main thread |
| Listener output style | Simple `std::cout` per event | In-place terminal line with mutex |
| Error handling | Minimal | `onError` + `MoonshineException` catch |
| COM/OS initialization | None | `COMInitializer` RAII wrapper |

---

## Key API Surface Used

Both examples use only the public C++ API from `moonshine-cpp.h`:

- `moonshine::Transcriber` — constructed with `(model_path, model_arch)` or `(model_path, model_arch, vad_threshold)`
- `moonshine::TranscriptEventListener` — abstract base with virtual `onLineStarted`, `onLineTextChanged`, `onLineCompleted`, `onError`
- `moonshine::LineStarted`, `moonshine::LineTextChanged`, `moonshine::LineCompleted`, `moonshine::Error` — event types carrying a `line` field
- `moonshine::MoonshineException` — exception type thrown by the library
- `moonshine::ModelArch` — enum (`TINY`, `BASE`, `TINY_STREAMING`, `BASE_STREAMING`, `SMALL_STREAMING`, `MEDIUM_STREAMING`)
- `Transcriber::addListener`, `start`, `stop`, `addAudio`, `updateTranscription`

Sources: [examples/c++/transcriber.cpp:1-93](), [examples/windows/cli-transcriber/cli-transcriber.cpp:1-401]()

---

# Page: Raspberry Pi: My Dalek

# Raspberry Pi: My Dalek

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/gemma-embedding-model.cpp](core/gemma-embedding-model.cpp)
- [examples/raspberry-pi/my-dalek/README.md](examples/raspberry-pi/my-dalek/README.md)
- [examples/raspberry-pi/my-dalek/my-dalek.py](examples/raspberry-pi/my-dalek/my-dalek.py)
- [scripts/build-all-platforms.sh](scripts/build-all-platforms.sh)

</details>



This page documents the `my-dalek.py` example, located at [examples/raspberry-pi/my-dalek/my-dalek.py](), which demonstrates how to build a voice-controlled robot command interface on a Raspberry Pi using `MicTranscriber` and `IntentRecognizer`. The example uses semantic (fuzzy) natural language matching rather than exact keyword detection, so it responds to paraphrases of registered commands.

This page covers the example's design, component wiring, and intent registration patterns. For the underlying `MicTranscriber` API, see [4.2](#4.2). For the `IntentRecognizer` API, see [4.5](#4.5). For the event system that connects them, see [4.4](#4.4).

---

## Overview

The example listens on a USB microphone, transcribes speech in real time, and matches completed utterances against a set of registered robot command phrases. When a match is found above a configurable similarity threshold, a Python callback is invoked. The physical robot control (GPIO, motor drivers) is left as an application-level concern; the example prints to stdout in place of hardware calls.

**Key design points:**

- All processing runs on-device; no network calls are made after model download.
- The embedding model (`embeddinggemma-300m`, quantized to `q4` by default) enables semantic matching: "Go ahead" triggers `move forward` even though those words differ.
- `IntentRecognizer` is wired as a `TranscriptEventListener` directly onto `MicTranscriber`, so no custom listener loop is needed for the matching logic.

---

## Installation

The example is self-contained. The README at [examples/raspberry-pi/my-dalek/README.md]() covers three installation paths:

| Method | Command |
|---|---|
| Direct pip | `pip install moonshine-voice` |
| Override system packages | `pip install --break-system-packages moonshine-voice` |
| Virtual environment (uv) | `uv venv && source .venv/bin/activate && uv pip install moonshine-voice` |

A USB microphone must be connected before running. The script uses `sounddevice` (via `MicTranscriber`) to capture audio from the default input device.

---

## Component Architecture

**Diagram: Runtime object graph**

```mermaid
flowchart TD
    MIC["MicTranscriber\n(model_path, model_arch)"]
    TP["TranscriptPrinter\n(TranscriptEventListener)"]
    IR["IntentRecognizer\n(embedding_model_path,\nembedding_model_arch,\nmodel_variant=q4,\nthreshold=0.6)"]
    CB_FWD["on_move_forward(trigger, utterance, similarity)"]
    CB_BWD["on_move_backward(...)"]
    CB_LEFT["on_turn_left(...)"]
    CB_RIGHT["on_turn_right(...)"]
    CB_EXT["on_exterminate(...)"]

    MIC -->|"add_listener"| TP
    MIC -->|"add_listener"| IR
    IR -->|"register_intent: move forward"| CB_FWD
    IR -->|"register_intent: move backward"| CB_BWD
    IR -->|"register_intent: turn left"| CB_LEFT
    IR -->|"register_intent: turn right"| CB_RIGHT
    IR -->|"register_intent: exterminate"| CB_EXT
    IR -->|"register_intent: kill all humans"| CB_EXT
```

Sources: [examples/raspberry-pi/my-dalek/my-dalek.py:117-123]()

---

## Audio-to-Action Pipeline

**Diagram: Data flow from microphone to callback**

```mermaid
sequenceDiagram
    participant MIC as "sounddevice\n(microphone)"
    participant MT as "MicTranscriber"
    participant VAD as "VAD (internal)"
    participant ASR as "StreamingModel (internal)"
    participant TP as "TranscriptPrinter"
    participant IR as "IntentRecognizer"
    participant CB as "intent callback\n(e.g. on_move_forward)"

    MIC->>MT: "raw PCM audio"
    MT->>VAD: "audio chunks"
    VAD->>ASR: "speech segments"
    ASR->>TP: "on_line_text_changed / on_line_completed"
    ASR->>IR: "on_line_completed (utterance text)"
    IR->>IR: "get_query_embeddings(utterance)\ncompare cosine similarity\nto registered trigger embeddings"
    IR->>CB: "if similarity >= threshold:\ncall registered handler"
```

Sources: [examples/raspberry-pi/my-dalek/my-dalek.py:117-146](), [examples/raspberry-pi/my-dalek/README.md:1-84]()

---

## Model Loading

Two models are loaded at startup:

| Model Role | Function | Default Value |
|---|---|---|
| Speech-to-text | `get_model_for_language("en", args.model_arch)` | Auto-selected English model |
| Semantic embedding | `get_embedding_model(args.embedding_model, quantization)` | `embeddinggemma-300m`, `q4` |

See [examples/raspberry-pi/my-dalek/my-dalek.py:69-79]() for the loading sequence.

The `q4` quantization is chosen deliberately to keep memory and compute requirements low enough for Raspberry Pi hardware. For more on embedding model quantization variants, see [8.4](#8.4).

---

## Registered Intents

[examples/raspberry-pi/my-dalek/my-dalek.py:104-113]() registers six trigger phrases mapped to five callbacks:

| Trigger phrase | Callback |
|---|---|
| `"move forward"` | `on_move_forward` |
| `"move backward"` | `on_move_backward` |
| `"turn left"` | `on_turn_left` |
| `"turn right"` | `on_turn_right` |
| `"kill all humans"` | `on_exterminate` |
| `"exterminate"` | `on_exterminate` |

Because matching is semantic, variants like "Go ahead", "Move forward", "Advance", or "Proceed" all trigger `on_move_forward`. The similarity score passed to each callback reflects how close the utterance was to the trigger phrase.

Each callback has the signature:

```
(trigger: str, utterance: str, similarity: float) -> None
```

- `trigger`: the registered phrase that was matched
- `utterance`: the actual transcribed text
- `similarity`: cosine similarity score, 0.0–1.0

---

## TranscriptPrinter Listener

The `TranscriptPrinter` class [examples/raspberry-pi/my-dalek/my-dalek.py:44-65]() implements `TranscriptEventListener` and provides terminal feedback:

| Event | Behaviour |
|---|---|
| `on_line_started` | Resets the character counter |
| `on_line_text_changed` | Overwrites the current terminal line with the partial transcript |
| `on_line_completed` | Writes the final text and emits a newline |

It uses `\r` and trailing spaces to handle corrections where the updated text is shorter than the previous version, giving a smooth in-place update experience.

---

## Command-Line Arguments

[examples/raspberry-pi/my-dalek/my-dalek.py:15-36]() exposes three arguments:

| Argument | Type | Default | Description |
|---|---|---|---|
| `--model-arch` | `int` | `None` | Override the transcription model architecture |
| `--embedding-model` | `str` | `"embeddinggemma-300m"` | Embedding model name |
| `--threshold` | `float` | `0.6` | Minimum similarity score to trigger an intent |

Lowering `--threshold` increases recall (more matches) at the cost of false positives. Raising it increases precision.

---

## Lifecycle and Cleanup

[examples/raspberry-pi/my-dalek/my-dalek.py:136-146]() shows the standard startup/shutdown pattern:

1. `transcriber.start()` begins microphone capture and inference.
2. The main thread sleeps in a `while True` loop, yielding control entirely to the listener callbacks.
3. On `KeyboardInterrupt`, the `finally` block calls:
   - `intent_recognizer.close()` — releases the embedding model
   - `transcriber.stop()` — stops microphone capture
   - `transcriber.close()` — frees the transcription model

---

## Extending to Real GPIO

The example prints to stdout where hardware control calls would go. To extend it for actual robot control, replace the body of each callback with GPIO or serial commands. For example, `on_move_forward` would call your motor driver library instead of `print(...)`. The Moonshine pipeline code does not need to change.

For a reference on how the `IntentRecognizer` processes embeddings internally, see [9.4](#9.4). For the full `IntentRecognizer` Python API, see [4.5](#4.5).

---

# Page: Benchmarking and Evaluation

# Benchmarking Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/online-clusterer-test.cpp](core/online-clusterer-test.cpp)
- [core/online-clusterer.cpp](core/online-clusterer.cpp)
- [core/online-clusterer.h](core/online-clusterer.h)
- [python/README.md](python/README.md)
- [python/src/moonshine_voice/__init__.py](python/src/moonshine_voice/__init__.py)
- [python/src/moonshine_voice/download.py](python/src/moonshine_voice/download.py)
- [python/src/moonshine_voice/requirements.txt](python/src/moonshine_voice/requirements.txt)
- [scripts/eval-model-accuracy.py](scripts/eval-model-accuracy.py)
- [scripts/eval-speaker-id.py](scripts/eval-speaker-id.py)
- [scripts/run-benchmarks.py](scripts/run-benchmarks.py)

</details>



## Purpose and Scope

This document describes the benchmarking functionality provided by the `useful-moonshine` package for measuring transcription performance. The `benchmark()` function enables users to measure how quickly a Moonshine model can transcribe audio segments, which is essential for evaluating hardware suitability, comparing model variants, and optimizing deployment configurations.

For general transcription usage, see [Transcription API](#5.1). For loading and managing models, see [Model Loading and Management](#5.2). For audio preprocessing requirements, see [Audio Loading and Preprocessing](#5.3).

**Sources:** [moonshine/__init__.py:1-13](), [moonshine/transcribe.py:49-76]()

## Overview

The benchmarking functionality is exposed through the `benchmark()` function in the `moonshine` module. It provides standardized performance measurements by executing multiple transcription runs with warm-up phases to eliminate cold-start overhead and generate consistent, representative timing data.

```python
moonshine.benchmark(audio, model="moonshine/base")
```

The function accepts the same inputs as `transcribe()` but instead of returning the transcribed text, it prints performance metrics to the console, including the time required to transcribe the audio segment.

**Sources:** [moonshine/transcribe.py:49-56](), [moonshine/__init__.py:9]()

## Benchmark Function Signature

```mermaid
graph TB
    subgraph "benchmark() Parameters"
        AUDIO["audio<br/>Audio input (file path, numpy array,<br/>or Keras tensor)"]
        MODEL["model='moonshine/base'<br/>Model name string or<br/>Moonshine instance"]
    end
    
    subgraph "Internal Processing"
        LOAD_MODEL["load_model()<br/>if model is string"]
        LOAD_AUDIO["load_audio()<br/>Convert to Keras tensor"]
        ASSERT_SIZE["assert_audio_size()<br/>Validate 0.1s-64s range"]
    end
    
    subgraph "Benchmark Execution"
        WARMUP["Warm-up Phase<br/>4 iterations"]
        MEASURE["Measurement Phase<br/>8 iterations with timing"]
        CALC["Calculate average time<br/>Convert to milliseconds"]
    end
    
    subgraph "Output"
        PRINT["Print to console:<br/>'Time to transcribe Xs of speech is Yms'"]
    end
    
    AUDIO --> LOAD_AUDIO
    MODEL --> LOAD_MODEL
    
    LOAD_MODEL --> ASSERT_SIZE
    LOAD_AUDIO --> ASSERT_SIZE
    
    ASSERT_SIZE --> WARMUP
    WARMUP --> MEASURE
    MEASURE --> CALC
    CALC --> PRINT
```

**Sources:** [moonshine/transcribe.py:49-76]()

## Execution Flow

The benchmark execution follows a two-phase approach to ensure accurate and stable measurements:

### Input Validation and Loading

The function first validates and prepares the inputs identically to the `transcribe()` function:

1. **Model Loading**: If `model` is a string (e.g., `"moonshine/base"`), it is loaded using `load_model()` [moonshine/transcribe.py:52-53](). If already a `Moonshine` instance, it is used directly.

2. **Audio Loading**: The audio input is converted to a Keras tensor via `load_audio()` [moonshine/transcribe.py:58](), which handles file paths, numpy arrays, or pre-loaded tensors.

3. **Size Validation**: The `assert_audio_size()` function validates that the audio is between 0.1 and 64 seconds and returns the duration in seconds [moonshine/transcribe.py:59]().

**Sources:** [moonshine/transcribe.py:52-59]()

### Warm-up Phase

The warm-up phase executes 4 iterations of `model.generate()` without timing measurements:

```python
print("Warming up...")
for _ in range(4):
    _ = model.generate(audio)
```

This phase is critical for several reasons:

| Purpose | Description |
|---------|-------------|
| **JIT Compilation** | Keras/TensorFlow/JAX backends perform just-in-time compilation on first execution |
| **Memory Allocation** | Pre-allocates memory buffers and caches used during inference |
| **Cache Warming** | Populates CPU/GPU caches with model weights and intermediate activations |
| **Stable Measurements** | Eliminates cold-start overhead from timing measurements |

The warm-up ensures that subsequent timed iterations measure steady-state performance rather than initialization costs.

**Sources:** [moonshine/transcribe.py:61-63]()

### Measurement Phase

After warm-up, the function executes 8 timed iterations:

```python
print("Benchmarking...")
N = 8
start_time = time.time_ns()
for _ in range(N):
    _ = model.generate(audio)
end_time = time.time_ns()
```

The timing uses `time.time_ns()` for nanosecond precision. The total elapsed time is then averaged over the 8 iterations and converted to milliseconds:

```python
elapsed_time = (end_time - start_time) / N
elapsed_time /= 1e6  # Convert nanoseconds to milliseconds
```

The iteration count of 8 provides a balance between measurement stability (reducing variance from system noise) and execution time (completing quickly enough for interactive use).

**Sources:** [moonshine/transcribe.py:65-73]()

## Output and Metrics

The benchmark prints a single summary line to the console:

```
Time to transcribe {num_seconds:.2f}s of speech is {elapsed_time:.2f}ms
```

This output provides the **real-time factor** (RTF), which can be calculated as:

```
RTF = elapsed_time_ms / (audio_duration_s * 1000)
```

For example, if a 10-second audio segment takes 500ms to transcribe:
- RTF = 500 / (10 * 1000) = 0.05
- The model processes audio **20x faster** than real-time

Typical performance characteristics:

| Hardware | Model | RTF | Speed vs Real-time |
|----------|-------|-----|-------------------|
| Modern CPU | tiny | 0.05-0.10 | 10x-20x faster |
| Modern CPU | base | 0.10-0.15 | 6.5x-10x faster |
| Raspberry Pi 5 | tiny | 0.15-0.25 | 4x-6.5x faster |
| Raspberry Pi 5 | base | 0.30-0.50 | 2x-3.3x faster |

**Sources:** [moonshine/transcribe.py:75-76](), [model-card.md:43-44]()

## Code Entity Relationships

```mermaid
graph TB
    subgraph "moonshine/__init__.py"
        INIT_BENCHMARK["benchmark<br/>(exported function)"]
    end
    
    subgraph "moonshine/transcribe.py"
        BENCHMARK_FUNC["benchmark(audio, model)<br/>Lines 49-76"]
        LOAD_AUDIO_FUNC["load_audio(audio, return_numpy)<br/>Lines 9-17"]
        ASSERT_FUNC["assert_audio_size(audio)<br/>Lines 20-26"]
        LOAD_MODEL_IMPORT["load_model<br/>(imported from model.py)"]
        MOONSHINE_IMPORT["Moonshine<br/>(imported from model.py)"]
    end
    
    subgraph "moonshine/model.py"
        LOAD_MODEL_DEF["load_model(name)"]
        MOONSHINE_CLASS["Moonshine class"]
        GENERATE_METHOD["Moonshine.generate(audio)"]
    end
    
    subgraph "External Libraries"
        TIME_MODULE["time.time_ns()"]
        KERAS_OPS["keras.ops"]
    end
    
    INIT_BENCHMARK --> BENCHMARK_FUNC
    
    BENCHMARK_FUNC --> LOAD_MODEL_IMPORT
    BENCHMARK_FUNC --> MOONSHINE_IMPORT
    BENCHMARK_FUNC --> LOAD_AUDIO_FUNC
    BENCHMARK_FUNC --> ASSERT_FUNC
    BENCHMARK_FUNC --> TIME_MODULE
    
    LOAD_MODEL_IMPORT --> LOAD_MODEL_DEF
    MOONSHINE_IMPORT --> MOONSHINE_CLASS
    
    BENCHMARK_FUNC --> GENERATE_METHOD
    GENERATE_METHOD -.->|"called 12 times<br/>(4 warmup + 8 timed)"| BENCHMARK_FUNC
    
    LOAD_AUDIO_FUNC --> KERAS_OPS
    ASSERT_FUNC --> KERAS_OPS
```

**Sources:** [moonshine/__init__.py:6-12](), [moonshine/transcribe.py:1-6,49-76]()

## Usage Examples

### Basic Benchmarking

```python
import moonshine

# Benchmark with default base model
moonshine.benchmark("path/to/audio.wav")

# Benchmark with tiny model for comparison
moonshine.benchmark("path/to/audio.wav", model="moonshine/tiny")
```

### Pre-loaded Model Benchmarking

```python
import moonshine

# Load model once for multiple benchmarks
model = moonshine.load_model("moonshine/base")

# Benchmark multiple audio files with same model
moonshine.benchmark("audio1.wav", model=model)
moonshine.benchmark("audio2.wav", model=model)
moonshine.benchmark("audio3.wav", model=model)
```

### Using In-Memory Audio

```python
import moonshine
import numpy as np

# Generate or load audio as numpy array
audio = np.random.randn(16000 * 5)  # 5 seconds of random audio

# Benchmark with numpy array input
moonshine.benchmark(audio, model="moonshine/tiny")
```

**Sources:** [moonshine/transcribe.py:49-76]()

## Performance Considerations

### Audio Segment Duration

The benchmark is constrained by the same audio duration limits as `transcribe()`:

- **Minimum**: 0.1 seconds (1,600 samples at 16kHz)
- **Maximum**: 64 seconds (1,024,000 samples at 16kHz)

Shorter segments may show higher variance due to fixed overhead costs, while longer segments better represent steady-state performance.

### Model Selection Impact

The choice between `tiny` (27M parameters) and `base` (62M parameters) significantly affects performance:

```mermaid
graph LR
    subgraph "Model Size vs Speed Tradeoff"
        TINY["moonshine/tiny<br/>27M parameters<br/>Faster inference<br/>Lower accuracy (WER 12.66%)"]
        BASE["moonshine/base<br/>62M parameters<br/>Slower inference<br/>Higher accuracy (WER 10.07%)"]
    end
    
    subgraph "Use Cases"
        REALTIME["Real-time Applications<br/>Low-power devices<br/>High throughput"]
        ACCURACY["Accuracy-critical Applications<br/>Post-processing workflows<br/>Archival transcription"]
    end
    
    TINY --> REALTIME
    BASE --> ACCURACY
```

**Sources:** [moonshine/transcribe.py:59](), [model-card.md:9-14]()

### Hardware Variability

Benchmark results vary significantly across hardware:

| Factor | Impact on Performance |
|--------|----------------------|
| **CPU Architecture** | Modern x86-64 CPUs (AVX2/AVX-512) outperform older architectures |
| **Memory Bandwidth** | ONNX runtime benefits from faster RAM, especially for larger models |
| **Thermal Throttling** | Extended benchmarks on mobile devices may show degraded performance |
| **Background Load** | System load affects consistency; run benchmarks on idle systems |

### Iteration Count Rationale

The fixed iteration counts are chosen based on practical considerations:

- **Warm-up (4 iterations)**: Sufficient for most backends to complete JIT compilation and cache warming
- **Measurement (8 iterations)**: Provides stable averages while completing quickly enough for interactive use

For more rigorous performance analysis, users can modify the code to increase iteration counts or add statistical analysis (standard deviation, percentiles).

**Sources:** [moonshine/transcribe.py:62,66]()

## Benchmark Output Interpretation

```mermaid
sequenceDiagram
    participant User
    participant benchmark
    participant load_model
    participant load_audio
    participant Moonshine
    participant Console
    
    User->>benchmark: Call benchmark(audio, model)
    benchmark->>load_model: Load model if string
    load_model-->>benchmark: Moonshine instance
    benchmark->>load_audio: Convert audio to tensor
    load_audio-->>benchmark: Keras tensor [1, samples]
    
    Note over benchmark,Console: Warm-up Phase
    Console->>User: Print "Warming up..."
    loop 4 times
        benchmark->>Moonshine: generate(audio)
        Moonshine-->>benchmark: tokens (discarded)
    end
    
    Note over benchmark,Console: Measurement Phase
    Console->>User: Print "Benchmarking..."
    benchmark->>benchmark: start_time = time.time_ns()
    loop 8 times
        benchmark->>Moonshine: generate(audio)
        Moonshine-->>benchmark: tokens (discarded)
    end
    benchmark->>benchmark: end_time = time.time_ns()
    
    Note over benchmark: Calculate average time
    benchmark->>benchmark: elapsed = (end - start) / 8 / 1e6
    benchmark->>Console: Print results
    Console->>User: "Time to transcribe Xs of speech is Yms"
```

**Sources:** [moonshine/transcribe.py:49-76]()

## Integration with Other Components

The `benchmark()` function integrates with several other components of the `useful-moonshine` package:

| Component | Role in Benchmarking | Reference |
|-----------|---------------------|-----------|
| `load_model()` | Loads model instances from model names | [Model Loading and Management](#5.2) |
| `load_audio()` | Converts various audio inputs to Keras tensors | [Audio Loading and Preprocessing](#5.3) |
| `assert_audio_size()` | Validates audio duration constraints | [Audio Loading and Preprocessing](#5.3) |
| `Moonshine.generate()` | Performs actual transcription inference | [Encoder Architecture](#7.2), [Decoder Architecture](#7.3) |
| `time.time_ns()` | Provides nanosecond-precision timing | Python standard library |

The benchmark function does **not** use the tokenizer or decode the output tokens, as it only measures inference speed, not text decoding overhead.

**Sources:** [moonshine/transcribe.py:1-6,49-76]()

---

# Page: Licensing

# Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page describes the licensing terms that apply to the Moonshine Voice codebase and its models. It covers which license applies to each component, the terms for non-commercial and commercial use, attribution requirements, and per-model licensing distinctions. For information on downloading models, see [Model Management](#4.6).

---

## Component Licensing Summary

The repository is split into three distinct licensing categories:

| Component | License |
|---|---|
| Source code (excluding `core/third-party`) | MIT License |
| English-language models | MIT License |
| Non-English-language models | Moonshine Community License |
| `core/third-party` source | Per-project open source licenses |

Sources: [LICENSE:1-8](), [README.md:762-766]()

---

## MIT License (Code and English Models)

The following are released under the standard MIT License:

- All source code in the repository except the contents of `core/third-party/`
- All English-language model files (ONNX/ORT weights and tokenizer)

Copyright is held by **Useful Sensors, Inc. (dba Moonshine AI)**.

The MIT License grants permission to use, copy, modify, merge, publish, distribute, sublicense, and sell copies of the software without restriction, subject to including the copyright notice in all copies.

Sources: [LICENSE:10-33](), [README.md:762-764]()

---

## Moonshine Community License (Non-English Models)

Models for all non-English languages (Arabic, Japanese, Korean, Mandarin, Spanish, Ukrainian, Vietnamese) are released under the **Moonshine AI Community License Agreement** (last updated June 15, 2025). This license has three tiers based on use type and revenue.

### License Tiers

The diagram below maps the three license tiers to the conditions that apply to each:

**Moonshine Community License Decision Flow**

```mermaid
flowchart TD
    A["Using Moonshine AI Materials"] --> B{"Primary purpose?"}
    B --> C["Research or Non-Commercial\n(personal, hobbyist, evaluation)"]
    B --> D["Commercial Purpose\n(product, service, internal business ops)"]
    C --> E["Section II: Research &\nNon-Commercial License\nFree, no registration required"]
    D --> F{"Annual revenue\nof You + Affiliates?"}
    F --> G["Under USD $1,000,000"]
    F --> H["USD $1,000,000 or more"]
    G --> I["Section III: Commercial License\nFree, must register at\nmoonshine.ai/community-license"]
    H --> J["License automatically terminates\nMust obtain enterprise license\nfrom moonshine.ai/enterprise"]
```

Sources: [LICENSE:36-106]()

### Definitions

| Term | Meaning |
|---|---|
| **Research Purpose** | Academic or scientific advancement; not primarily intended for commercial advantage |
| **Non-Commercial Purpose** | Personal/hobbyist use, evaluation, or testing; not primarily for commercial advantage |
| **Commercial Purpose** | Creating/modifying/distributing products or services, including hosted services, APIs, and internal business operations |
| **Derivative Works** | Any derivative work of the Moonshine AI Materials including fine-tuned and LoRA models; does _not_ include model outputs |
| **Affiliate** | Any entity under >50% common ownership or control |

Sources: [LICENSE:186-212]()

---

## Per-Model Licensing Reference

The following table maps each model variant to its applicable license. For the full list of model variants and architectures, see [Model Variants](#8).

| Language | Architecture | License |
|---|---|---|
| English | Tiny | MIT |
| English | Tiny Streaming | MIT |
| English | Base | MIT |
| English | Small Streaming | MIT |
| English | Medium Streaming | MIT |
| Arabic | Base | Moonshine Community License |
| Japanese | Base | Moonshine Community License |
| Korean | Tiny | Moonshine Community License |
| Mandarin | Base | Moonshine Community License |
| Spanish | Base | Moonshine Community License |
| Ukrainian | Base | Moonshine Community License |
| Vietnamese | Base | Moonshine Community License |

Sources: [README.md:762-765](), [LICENSE:1-8]()

---

## License Structure in the Repository

The diagram below shows which paths in the repository are covered by which license, mapping directly to file system locations.

**Repository Path to License Mapping**

```mermaid
graph TD
    root["moonshine/ (repo root)"]
    root --> code["Source code\npython/, swift/, android/,\ncore/ (excl. third-party)"]
    root --> third_party["core/third-party/\n(per-subfolder LICENSE files)"]
    root --> models_en["English model files\n(encoder_model.ort,\ndecoder_model_merged.ort,\ntokenizer.bin)"]
    root --> models_nonen["Non-English model files\n(Arabic, Japanese, Korean,\nMandarin, Spanish, Ukrainian,\nVietnamese)"]
    root --> LICENSE_file["LICENSE\n(this file contains both\nSection 1 MIT and\nSection 2 Community)"]

    code -->|"Section 1"| mit["MIT License\nCopyright 2025\nUseful Sensors, Inc.\n(dba Moonshine AI)"]
    models_en -->|"Section 1"| mit
    models_nonen -->|"Section 2"| community["Moonshine Community License"]
    third_party --> third_party_lic["Individual project licenses\n(see each subfolder)"]
```

Sources: [LICENSE:1-8](), [README.md:762-766]()

---

## Commercial Use Requirements

If you use non-English models for a **Commercial Purpose** with annual revenue under $1,000,000:

1. **Register** at `https://moonshine.ai/community-license`
2. Follow the **distribution and attribution** requirements (see below)

If annual revenue exceeds $1,000,000 at any time (individually or in aggregate with affiliates), all licenses under this Agreement terminate automatically. An enterprise license must be requested from `https://moonshine.ai/enterprise`.

Sources: [LICENSE:83-106]()

---

## Attribution Requirements

When distributing or making available the Moonshine AI Materials or any Derivative Works, you must:

1. Provide a copy of the Moonshine AI Community License Agreement to the third party.
2. Include the following notice in a `Notice` text file:

   ```
   This Moonshine AI Model is licensed under the Moonshine AI Community License,
   Copyright © Moonshine AI Ltd. All Rights Reserved
   ```

3. Prominently display **"Powered by Moonshine AI"** on a related website, user interface, blog post, about page, or product documentation.

Sources: [LICENSE:110-124]()

---

## Key Restrictions

| Restriction | Detail |
|---|---|
| No trademark use | You may not use Moonshine AI's name or marks beyond what Section IV(a) requires |
| No training competing foundational models | You may not use Materials or outputs to create or improve any foundational generative AI model (excluding the Models or Derivative Works themselves) |
| Compliance with AUP | Use must adhere to the Moonshine AI Acceptable Use Policy at `moonshine.ai/use-policy` |
| Trade Control Laws | Use must comply with applicable U.S. and non-U.S. export control and trade sanctions laws |

Sources: [LICENSE:124-135]()

---

## Third-Party Code Licenses

The `core/third-party/` directory contains vendored open source libraries, each governed by their own license. Per the `LICENSE` file, each subfolder contains a `LICENSE` file from the originating project. Refer to those individual files for their specific terms.

Notable third-party dependencies acknowledged in `README.md` include:

- **ONNX Runtime** — Microsoft (MIT License)
- **Silero VAD** — Alexander Veysov
- **DocTest** — Viktor Kirilov
- **UTF8 CPP** — Nemanja Trifunovic

Sources: [LICENSE:1-4](), [README.md:749-758](), [README.md:766]()

---

## Warranty and Liability Disclaimers

Both the MIT License and the Moonshine Community License include standard disclaimer language:

- All materials are provided **"AS IS"** without any warranty of title, non-infringement, merchantability, or fitness for purpose.
- Moonshine AI and its affiliates are **not liable** for any lost profits or direct, indirect, special, consequential, incidental, exemplary, or punitive damages arising from this Agreement.
- The Agreement is **governed by the laws of California, USA**.

Sources: [LICENSE:159-185]()