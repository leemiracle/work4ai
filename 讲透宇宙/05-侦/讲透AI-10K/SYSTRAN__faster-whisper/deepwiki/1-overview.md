<!-- source: DeepWiki mcp.deepwiki.com · repo SYSTRAN/faster-whisper · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [faster_whisper/__init__.py](faster_whisper/__init__.py)
- [faster_whisper/version.py](faster_whisper/version.py)

</details>



This document provides an introduction to **faster-whisper**, including its purpose, architecture, key features, and performance characteristics. For installation instructions, see [Installation](#2). For detailed architecture information, see [Architecture Overview](#3). For usage examples, see [Usage Guide](#8).

## What is faster-whisper

**faster-whisper** is a reimplementation of OpenAI's Whisper automatic speech recognition (ASR) model using [CTranslate2](https://github.com/OpenNMT/CTranslate2/), a fast inference engine for Transformer models. The implementation achieves up to 4x faster transcription speed compared to the original `openai/whisper` implementation while maintaining the same accuracy and using less memory.

The library provides two primary transcription interfaces:
- **`WhisperModel`**: Standard sequential transcription with quality-focused features
- **`BatchedInferencePipeline`**: Parallel batch processing for 3-5x additional speedup

Sources: [README.md:1-8](), [faster_whisper/__init__.py:1-14]()

## Public API Surface

The library exposes a minimal, focused API through its main module. All core functionality is accessible through the following exports:

```mermaid
graph TB
    subgraph "faster_whisper Package"
        INIT["__init__.py<br/>Public API"]
    end
    
    subgraph "Core Classes"
        WM["WhisperModel<br/>Standard transcription"]
        BIP["BatchedInferencePipeline<br/>Batched transcription"]
    end
    
    subgraph "Utility Functions"
        AVAIL["available_models()<br/>List pre-converted models"]
        DOWNLOAD["download_model()<br/>Fetch from Hugging Face"]
        DECODE["decode_audio()<br/>Audio preprocessing"]
        FORMAT["format_timestamp()<br/>Time formatting"]
    end
    
    subgraph "Metadata"
        VER["__version__<br/>Package version"]
    end
    
    INIT --> WM
    INIT --> BIP
    INIT --> AVAIL
    INIT --> DOWNLOAD
    INIT --> DECODE
    INIT --> FORMAT
    INIT --> VER
    
    style INIT fill:#f9f9f9
    style WM fill:#e8e8e8
    style BIP fill:#e8e8e8
```

**Public API Exports**

| Export | Type | Purpose |
|--------|------|---------|
| `WhisperModel` | Class | Main transcription interface for sequential processing |
| `BatchedInferencePipeline` | Class | High-throughput batched transcription interface |
| `available_models()` | Function | Returns list of 13+ pre-converted model variants |
| `download_model()` | Function | Downloads and caches models from Hugging Face Hub |
| `decode_audio()` | Function | Converts audio files to numpy arrays via PyAV |
| `format_timestamp()` | Function | Formats seconds as SRT-style timestamps |
| `__version__` | String | Current package version (e.g., "1.2.1") |

Sources: [faster_whisper/__init__.py:1-14](), [faster_whisper/version.py:1-4]()

## Key Features

**Performance Optimizations**
- **4x faster transcription** than `openai/whisper` using CTranslate2 inference engine
- **Additional 3-5x speedup** via `BatchedInferencePipeline` for parallel processing
- **8-bit quantization** support (`int8`) for 35% memory reduction with minimal quality loss
- **Float16 precision** for GPU acceleration

**Audio Processing**
- **No FFmpeg installation required** - audio decoding handled by bundled PyAV library
- **100+ audio format support** (MP3, WAV, FLAC, M4A, OGG, etc.)
- **Voice Activity Detection (VAD)** via Silero VAD v6 model removes silence, reducing processing time by ~50%
- **Stereo diarization** support for left/right channel separation

**Transcription Features**
- **Word-level timestamps** with cross-attention alignment
- **Language auto-detection** across 99 languages
- **Hotwords and prefix** support for biasing transcription
- **Beam search decoding** with configurable beam size
- **Temperature fallback** in standard mode for quality assurance

**Model Support**
- **13+ pre-converted models**: tiny, base, small, medium, large-v1/v2/v3, turbo
- **Distil-Whisper variants** for faster inference with minimal quality loss
- **Custom model support** via local paths or Hugging Face repository IDs
- **Automatic model caching** in `~/.cache/huggingface/hub`

Sources: [README.md:5-8](), [README.md:57-62](), [README.md:191-217](), [README.md:255-260]()

## System Architecture Components

The following diagram maps the primary system components to their code locations:

```mermaid
graph TB
    subgraph "Entry Points"
        API["faster_whisper/__init__.py<br/>Module Exports"]
    end
    
    subgraph "Core Transcription [transcribe.py]"
        WM_CLASS["WhisperModel class<br/>__init__(), transcribe()"]
        BIP_CLASS["BatchedInferencePipeline class<br/>__init__(), transcribe()"]
        SEG["Segment dataclass<br/>start, end, text"]
        WORD["Word dataclass<br/>start, end, word"]
        INFO["TranscriptionInfo dataclass<br/>language, duration"]
    end
    
    subgraph "Audio Pipeline"
        AUDIO_MOD["audio.py<br/>decode_audio()"]
        VAD_MOD["vad.py<br/>VadOptions, get_speech_timestamps()"]
        FE_MOD["feature_extractor.py<br/>FeatureExtractor class"]
    end
    
    subgraph "Text Processing"
        TOK_MOD["tokenizer.py<br/>Tokenizer class"]
    end
    
    subgraph "Model Management"
        UTILS_MOD["utils.py<br/>download_model()<br/>available_models()<br/>format_timestamp()"]
    end
    
    subgraph "External Engines"
        CT2["ctranslate2 library<br/>Model, Generator"]
        ONNX["onnxruntime library<br/>InferenceSession"]
        PYAV["av library<br/>AudioResampler"]
    end
    
    API --> WM_CLASS
    API --> BIP_CLASS
    API --> AUDIO_MOD
    API --> UTILS_MOD
    
    WM_CLASS --> AUDIO_MOD
    WM_CLASS --> VAD_MOD
    WM_CLASS --> FE_MOD
    WM_CLASS --> TOK_MOD
    WM_CLASS --> CT2
    
    BIP_CLASS --> AUDIO_MOD
    BIP_CLASS --> VAD_MOD
    BIP_CLASS --> FE_MOD
    BIP_CLASS --> TOK_MOD
    BIP_CLASS --> CT2
    
    WM_CLASS --> SEG
    WM_CLASS --> WORD
    WM_CLASS --> INFO
    BIP_CLASS --> SEG
    BIP_CLASS --> INFO
    
    VAD_MOD --> ONNX
    AUDIO_MOD --> PYAV
    FE_MOD --> CT2
    TOK_MOD --> CT2
    
    UTILS_MOD -.downloads.-> CT2
```

**Core Module Responsibilities**

| Module | Primary Classes/Functions | Responsibility |
|--------|---------------------------|----------------|
| `transcribe.py` | `WhisperModel`, `BatchedInferencePipeline`, `Segment`, `Word`, `TranscriptionInfo` | Orchestrates transcription pipeline, manages CTranslate2 model, implements decoding strategies |
| `audio.py` | `decode_audio()` | Decodes audio files to 16kHz mono float32 numpy arrays using PyAV |
| `vad.py` | `VadOptions`, `get_speech_timestamps()`, `collect_chunks()` | Implements Silero VAD v6 for speech/silence detection via ONNX Runtime |
| `feature_extractor.py` | `FeatureExtractor` | Converts audio arrays to log-Mel spectrograms using STFT and Mel filter banks |
| `tokenizer.py` | `Tokenizer` | Wraps CTranslate2 tokenizer, handles encoding/decoding, language/task tokens |
| `utils.py` | `download_model()`, `available_models()`, `format_timestamp()` | Model discovery, Hugging Face Hub integration, utility functions |

Sources: [faster_whisper/__init__.py:1-14]()

## Performance Characteristics

The following benchmarks demonstrate faster-whisper's performance across different configurations. All tests transcribe a 13-minute audio file.

### GPU Performance (NVIDIA RTX 3070 Ti, CUDA 12.4)

**Large-v2 Model**

| Configuration | Precision | Beam Size | Time | VRAM Usage | Speedup vs Baseline |
|--------------|-----------|-----------|------|------------|---------------------|
| openai/whisper | fp16 | 5 | 2m23s | 4708MB | 1.0x (baseline) |
| whisper.cpp | fp16 | 5 | 1m05s | 4127MB | 2.2x |
| transformers | fp16 | 5 | 1m52s | 4960MB | 1.3x |
| **faster-whisper** | **fp16** | **5** | **1m03s** | **4525MB** | **2.3x** |
| **faster-whisper** (batched) | **fp16** | **5** | **17s** | **6090MB** | **8.4x** |
| **faster-whisper** | **int8** | **5** | **59s** | **2926MB** | **2.4x** |
| **faster-whisper** (batched) | **int8** | **5** | **16s** | **4500MB** | **8.9x** |

**Distil-Large-v3 Model**

| Configuration | Precision | Batch Size | Time | YT Commons WER |
|--------------|-----------|------------|------|----------------|
| transformers (SDPA) | fp16 | 16 | 46m12s | 14.801 |
| **faster-whisper** | **fp16** | **16** | **25m50s** | **13.527** |

Batched processing provides **1.8x speedup** and **8.6% better WER** compared to transformers implementation.

### CPU Performance (Intel Core i7-12700K, 8 threads)

**Small Model**

| Configuration | Precision | Beam Size | Time | RAM Usage | Speedup vs Baseline |
|--------------|-----------|-----------|------|-----------|---------------------|
| openai/whisper | fp32 | 5 | 6m58s | 2335MB | 1.0x (baseline) |
| whisper.cpp | fp32 | 5 | 2m05s | 1049MB | 3.4x |
| whisper.cpp (OpenVINO) | fp32 | 5 | 1m45s | 1642MB | 4.0x |
| **faster-whisper** | **fp32** | **5** | **2m37s** | **2257MB** | **2.7x** |
| **faster-whisper** (batched) | **fp32** | **5** | **1m06s** | **4230MB** | **6.3x** |
| **faster-whisper** | **int8** | **5** | **1m42s** | **1477MB** | **4.1x** |
| **faster-whisper** (batched) | **int8** | **5** | **51s** | **3608MB** | **8.2x** |

Sources: [README.md:9-55]()

## Supported Model Variants

The library supports automatic downloading of pre-converted CTranslate2 models from the Hugging Face Hub:

**Available Model Sizes**

| Model ID | Parameters | Relative Speed | Use Case |
|----------|-----------|----------------|----------|
| `tiny` | 39M | Fastest | Real-time applications, embedded devices |
| `tiny.en` | 39M | Fastest | English-only, optimized for speed |
| `base` | 74M | Very Fast | Lightweight applications |
| `base.en` | 74M | Very Fast | English-only, balanced |
| `small` | 244M | Fast | General purpose |
| `small.en` | 244M | Fast | English-only, quality-focused |
| `medium` | 769M | Moderate | High accuracy requirements |
| `medium.en` | 769M | Moderate | English-only, high accuracy |
| `large-v1` | 1550M | Slow | Maximum accuracy |
| `large-v2` | 1550M | Slow | Improved multilingual support |
| `large-v3` | 1550M | Slow | Latest improvements, best accuracy |
| `large-v3-turbo` | 809M | Fast | Distilled variant, 40% smaller, minimal quality loss |
| `distil-large-v3` | 756M | Fast | Distil-Whisper variant, optimized for faster-whisper |

**Model Loading**

Models can be loaded via:
1. **Size string**: `WhisperModel("large-v3")` - automatically maps to `Systran/faster-whisper-large-v3`
2. **Repository ID**: `WhisperModel("Systran/faster-whisper-large-v3")` - explicit Hugging Face repository
3. **Local path**: `WhisperModel("/path/to/converted/model")` - custom or fine-tuned models

Sources: [README.md:255-260](), [README.md:171-189]()

## System Dependencies

faster-whisper relies on the following external libraries:

**Critical Dependencies**

| Library | Version | Purpose |
|---------|---------|---------|
| `ctranslate2` | >=4.0, <5 | Fast Transformer inference engine with CUDA support |
| `av` (PyAV) | >=11 | Audio decoding via bundled FFmpeg libraries |
| `onnxruntime` | >=1.14, <2 | VAD model inference (Silero VAD v6) |
| `tokenizers` | >=0.13, <1 | Rust-backed BPE tokenizer |
| `huggingface_hub` | >=0.23 | Model downloading and caching |

**GPU Requirements (Optional)**

| Component | Version | Purpose |
|-----------|---------|---------|
| CUDA | 12.x | GPU acceleration |
| cuBLAS | 12.x | Optimized matrix operations |
| cuDNN | 9.x | Deep learning primitives |

**Note**: For CUDA 11, downgrade to `ctranslate2==3.24.0`. The library automatically falls back to CPU mode if GPU libraries are unavailable.

Sources: [README.md:57-98]()

## Usage Pattern

The typical usage follows this pattern:

```mermaid
flowchart LR
    START["Import Library"] --> INIT["Initialize WhisperModel<br/>or BatchedInferencePipeline"]
    INIT --> TRANSCRIBE["Call transcribe() method<br/>with audio file path"]
    TRANSCRIBE --> ITERATE["Iterate over segments<br/>generator"]
    ITERATE --> PROCESS["Process Segment objects<br/>extract text, timestamps"]
    
    START -.example.-> CODE1["from faster_whisper import WhisperModel"]
    INIT -.example.-> CODE2["model = WhisperModel('large-v3', device='cuda')"]
    TRANSCRIBE -.example.-> CODE3["segments, info = model.transcribe('audio.mp3')"]
    ITERATE -.example.-> CODE4["for segment in segments:"]
    PROCESS -.example.-> CODE5["print(segment.text, segment.start, segment.end)"]
```

**Minimal Example**

```python
from faster_whisper import WhisperModel

model = WhisperModel("large-v3", device="cuda", compute_type="float16")
segments, info = model.transcribe("audio.mp3", beam_size=5)

for segment in segments:
    print(f"[{segment.start:.2f}s -> {segment.end:.2f}s] {segment.text}")
```

**Important**: The `segments` return value is a generator. Transcription only begins when iterating over segments. To run the complete transcription immediately, convert to a list: `segments = list(segments)`.

Sources: [README.md:125-155]()

## Comparison with openai/whisper

| Aspect | openai/whisper | faster-whisper |
|--------|----------------|----------------|
| **Inference Engine** | PyTorch | CTranslate2 (optimized C++/CUDA kernels) |
| **Speed (GPU, fp16)** | Baseline | 2-4x faster |
| **Speed (GPU, batched)** | N/A | 8-10x faster |
| **Memory Usage** | Baseline | 20-40% lower with int8 quantization |
| **FFmpeg Requirement** | System installation required | Bundled in PyAV (no system dependency) |
| **Default Beam Size** | 1 | 5 |
| **Batched Processing** | Not available | `BatchedInferencePipeline` class |
| **VAD Integration** | Not included | Built-in Silero VAD v6 |
| **Word Timestamps** | Via attention weights | Via cross-attention alignment |
| **Model Format** | PyTorch `.pt` files | CTranslate2 binary format |
| **Model Conversion** | N/A | Required via `ct2-transformers-converter` |

**Key Differences**:
1. **Performance**: CTranslate2 uses optimized kernels (int8/fp16) vs PyTorch's standard operations
2. **Memory Efficiency**: 8-bit quantization reduces VRAM by ~35% with <2% accuracy loss
3. **Batching**: `BatchedInferencePipeline` processes multiple audio segments in parallel
4. **Deployment**: No system FFmpeg dependency simplifies containerization and cross-platform deployment

Sources: [README.md:5-8](), [README.md:287-298]()

---

