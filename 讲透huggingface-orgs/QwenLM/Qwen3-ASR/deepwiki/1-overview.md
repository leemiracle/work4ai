<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-ASR · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [qwen_asr/__init__.py](qwen_asr/__init__.py)

</details>



This page introduces Qwen3-ASR, its purpose, model variants, key capabilities, and high-level system architecture. For detailed API documentation, see [Core API Reference](#4). For installation instructions, see [Installation](#2). For usage examples, see [Quick Start](#3).

## Purpose and Scope

Qwen3-ASR is an open-source automatic speech recognition (ASR) system that provides multilingual transcription capabilities through pretrained models and a unified inference framework. The system is distributed as a Python package (`qwen-asr`) and supports both batch and streaming inference modes with optional word-level timestamp generation.

**Sources:** [README.md:1-16](), [pyproject.toml:6-8]()

## What is Qwen3-ASR

Qwen3-ASR is a family of speech recognition models developed by Alibaba Qwen Team, released under the Apache 2.0 license. The system provides:

- **Speech Recognition Models:** Two autoregressive ASR models (1.7B and 0.6B parameters) that perform language identification and transcription
- **Forced Alignment Model:** A non-autoregressive model (0.6B parameters) that generates word-level timestamps
- **Inference Framework:** A unified Python API (`Qwen3ASRModel`) that abstracts two backend implementations (HuggingFace Transformers and vLLM)
- **CLI Tools:** Three command-line utilities for web demos and API serving

The models are built on the Qwen3-Omni foundation model architecture and trained on large-scale speech data.

**Sources:** [README.md:16-17](), [README.md:55-63](), [pyproject.toml:19-20](), [qwen_asr/__init__.py:20-21]()

## Model Family

The Qwen3-ASR family consists of three pretrained models available on HuggingFace Hub and ModelScope:

| Model | Parameters | Purpose | Inference Mode | Audio Types |
|-------|-----------|---------|----------------|-------------|
| `Qwen/Qwen3-ASR-1.7B` | 1.7B | Language identification + ASR | Autoregressive (offline/streaming) | Speech, Singing, Songs with BGM |
| `Qwen/Qwen3-ASR-0.6B` | 0.6B | Language identification + ASR | Autoregressive (offline/streaming) | Speech, Singing, Songs with BGM |
| `Qwen/Qwen3-ForcedAligner-0.6B` | 0.6B | Word-level timestamp alignment | Non-autoregressive | Speech |

### Language Support

The ASR models support **52 languages and dialects:**

- **30 major languages:** Chinese (zh), English (en), Cantonese (yue), Arabic (ar), German (de), French (fr), Spanish (es), Portuguese (pt), Indonesian (id), Italian (it), Korean (ko), Russian (ru), Thai (th), Vietnamese (vi), Japanese (ja), Turkish (tr), Hindi (hi), Malay (ms), Dutch (nl), Swedish (sv), Danish (da), Finnish (fi), Polish (pl), Czech (cs), Filipino (fil), Persian (fa), Greek (el), Hungarian (hu), Macedonian (mk), Romanian (ro)

- **22 Chinese dialects:** Anhui, Dongbei, Fujian, Gansu, Guizhou, Hebei, Henan, Hubei, Hunan, Jiangxi, Ningxia, Shandong, Shaanxi, Shanxi, Sichuan, Tianjin, Yunnan, Zhejiang, Cantonese (Hong Kong accent), Cantonese (Guangdong accent), Wu language, Minnan language

The forced aligner supports **11 languages:** Chinese, English, Cantonese, French, German, Italian, Japanese, Korean, Portuguese, Russian, Spanish.

**Sources:** [README.md:72-79](), [README.md:57]()

## Key Features

### All-in-One Speech Recognition

The ASR models perform automatic language identification alongside transcription, eliminating the need for separate language detection systems. Users can either let the model automatically detect the language or specify it explicitly via the `language` parameter.

**Sources:** [README.md:57]()

### Dual Backend Support

```mermaid
graph TB
    subgraph "User Code"
        UserCode["Python Script<br/>CLI Tool"]
    end
    
    subgraph "qwen_asr Package"
        ASRModel["Qwen3ASRModel<br/>(qwen_asr/inference/qwen3_asr.py)"]
        Aligner["Qwen3ForcedAligner<br/>(qwen_asr/inference/qwen3_forced_aligner.py)"]
    end
    
    subgraph "Backend Selection"
        FromPretrained["from_pretrained()<br/>Transformers Backend"]
        LLM["LLM()<br/>vLLM Backend"]
    end
    
    subgraph "Backend Engines"
        TF["transformers<br/>+ accelerate"]
        VE["vllm==0.14.0<br/>High Throughput"]
    end
    
    subgraph "Capabilities"
        Batch["Batch Inference<br/>transcribe()"]
        Stream["Streaming Inference<br/>streaming_transcribe()"]
    end
    
    UserCode --> ASRModel
    UserCode --> Aligner
    
    ASRModel --> FromPretrained
    ASRModel --> LLM
    
    FromPretrained --> TF
    LLM --> VE
    
    TF --> Batch
    VE --> Batch
    VE --> Stream
    
    Stream -.only vLLM.-> VE
```

**Diagram: Backend Architecture and Code Entities**

The system provides two initialization paths:

1. **Transformers Backend:** `Qwen3ASRModel.from_pretrained()` uses HuggingFace's standard `transformers` library with `accelerate` for device management. Suitable for quick prototyping and single-GPU inference.

2. **vLLM Backend:** `Qwen3ASRModel.LLM()` uses vLLM version 0.14.0 for optimized throughput and memory efficiency. Required for streaming inference and production deployments with high concurrency.

**Sources:** [pyproject.toml:23-26](), [pyproject.toml:37-39](), [README.md:148-206]()

### Streaming and Offline Unified Model

Both ASR models support streaming and offline inference modes **using the same model weights**, achieving unified inference without requiring separate model variants. Streaming inference is only available with the vLLM backend.

**Sources:** [README.md:59](), [README.md:285-287]()

### Forced Alignment Integration

The `Qwen3ForcedAligner` model can be optionally integrated during initialization to provide word-level or character-level timestamps. The aligner is initialized separately and passed to the ASR model via the `forced_aligner` parameter.

**Sources:** [README.md:172-204](), [README.md:289-314]()

### Comprehensive Inference Toolkit

```mermaid
graph LR
    subgraph "CLI Entry Points"
        Demo["qwen-asr-demo<br/>(qwen_asr/cli/demo.py)"]
        StreamDemo["qwen-asr-demo-streaming<br/>(qwen_asr/cli/demo_streaming.py)"]
        Serve["qwen-asr-serve<br/>(qwen_asr/cli/serve.py)"]
    end
    
    subgraph "Python API"
        API["from qwen_asr import Qwen3ASRModel"]
    end
    
    subgraph "Use Cases"
        Testing["Interactive Testing<br/>Gradio Web UI"]
        Realtime["Real-time Streaming<br/>Microphone Input"]
        Production["Production API<br/>OpenAI-compatible"]
        Custom["Custom Integration"]
    end
    
    Demo --> Testing
    StreamDemo --> Realtime
    Serve --> Production
    API --> Custom
```

**Diagram: Distribution Methods and CLI Tools**

The package includes three CLI tools defined in [pyproject.toml:45-48]():

- **`qwen-asr-demo`:** Gradio-based web interface with file upload and timestamp visualization
- **`qwen-asr-demo-streaming`:** Flask-based streaming demo with browser microphone capture
- **`qwen-asr-serve`:** vLLM server wrapper providing OpenAI-compatible API endpoints

**Sources:** [pyproject.toml:45-48](), [README.md:63]()

## System Architecture

### Core Components

```mermaid
graph TB
    subgraph "Audio Input Formats"
        URL["URL String"]
        Base64["Base64 Data URL"]
        FilePath["File Path"]
        Array["(np.ndarray, sample_rate)"]
    end
    
    subgraph "Inference Layer (qwen_asr/inference/)"
        ASR["Qwen3ASRModel<br/>qwen3_asr.py:100-200"]
        FA["Qwen3ForcedAligner<br/>qwen3_forced_aligner.py"]
    end
    
    subgraph "Output Structures"
        Result["ASRTranscription<br/>language: str<br/>text: str<br/>time_stamps: List"]
        StreamState["ASRStreamingState<br/>Manages streaming context"]
    end
    
    subgraph "Audio Processing"
        LibAudio["librosa<br/>soundfile<br/>sox"]
        LangProc["nagisa (Japanese)<br/>soynlp (Korean)"]
    end
    
    URL --> ASR
    Base64 --> ASR
    FilePath --> ASR
    Array --> ASR
    
    ASR --> LibAudio
    ASR --> LangProc
    ASR -.optional.-> FA
    
    ASR --> Result
    ASR --> StreamState
```

**Diagram: Core Components and Data Structures**

The `Qwen3ASRModel` class serves as the unified inference wrapper, handling:

- **Audio normalization** to 16kHz mono float32 format using librosa, soundfile, and sox
- **Audio chunking** for long files (configurable via `MAX_CHUNK_SEC`)
- **Backend routing** to either Transformers or vLLM
- **Language-specific processing** via nagisa for Japanese morphology and soynlp for Korean NLP
- **Output parsing** and optional forced alignment integration

The system returns structured `ASRTranscription` objects containing the detected language, transcribed text, and optional word-level timestamps.

**Sources:** [pyproject.toml:22-34](), [qwen_asr/__init__.py:20-23](), [README.md:148-206]()

### Data Flow Pipeline

The inference pipeline follows these steps:

1. **Input Normalization:** Audio from any format (URL, base64, file path, numpy array) is normalized to 16kHz mono float32
2. **Chunking:** Long audio files are split into chunks (default max length configurable)
3. **Prompt Construction:** Text prompts are built using the model's chat template, optionally including language prefixes
4. **Backend Inference:** Either `transformers.model.generate()` or `vllm.llm.generate()` produces text output
5. **Output Parsing:** The generated text is parsed to extract language and transcription
6. **Optional Alignment:** If a forced aligner is configured, word-level timestamps are generated
7. **Chunk Merging:** Results from multiple chunks are concatenated

**Sources:** [README.md:210-327]() (conceptual flow described in README examples)

## Distribution and Access

### PyPI Package

The system is distributed as the `qwen-asr` package on PyPI with version 0.0.6:

```bash
# Base installation with transformers backend
pip install -U qwen-asr

# Installation with vLLM backend support
pip install -U qwen-asr[vllm]
```

**Sources:** [pyproject.toml:6-7](), [pyproject.toml:36-39](), [README.md:108-118]()

### Docker Image

A pre-built Docker image `qwenllm/qwen3-asr:cu128` is available with CUDA 12.8 support and all dependencies pre-installed. The image includes the `qwen-asr` package and can run all CLI tools without additional setup.

**Sources:** [README.md:578-608]()

### Model Weights

Model weights can be loaded automatically from:
- **HuggingFace Hub:** `Qwen/Qwen3-ASR-1.7B`, `Qwen/Qwen3-ASR-0.6B`, `Qwen/Qwen3-ForcedAligner-0.6B`
- **ModelScope:** `Qwen/Qwen3-ASR-*` (recommended for users in Mainland China)
- **Local paths:** Downloaded model directories

The package handles automatic weight downloading during model initialization, or weights can be pre-downloaded using `huggingface-cli` or `modelscope` commands.

**Sources:** [README.md:81-94]()

### Cloud API

For users who prefer managed services, Alibaba Cloud DashScope provides hosted API access to Qwen3-ASR through both real-time streaming and file transcription endpoints.

**Sources:** [README.md:316-324]()

## Performance Characteristics

The Qwen3-ASR-1.7B model achieves state-of-the-art performance among open-source ASR models on standard benchmarks, while the 0.6B model provides an accuracy-efficiency tradeoff with significantly higher throughput (up to 2000x at concurrency 128). The forced aligner outperforms existing E2E forced alignment models in timestamp accuracy.

Detailed benchmark results comparing Qwen3-ASR to GPT-4o, Gemini-2.5-Pro, Doubao-ASR, Whisper-large-v3, and Fun-ASR-MLT-Nano are available in [README.md:611-1421]().

**Sources:** [README.md:59-61](), [README.md:611-1421]()

---

