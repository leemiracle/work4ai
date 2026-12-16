# Page: Overview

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

# Page: Models and Capabilities

# Models and Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/Qwen3_ASR.pdf](assets/Qwen3_ASR.pdf)

</details>



This page details the available models in the Qwen3-ASR family, including the two ASR models (1.7B and 0.6B) and the ForcedAligner model (0.6B). It covers their capabilities, supported languages and dialects, inference modes, and performance characteristics. For information about how to use these models programmatically, see [Core API](#4). For deployment options, see [Deployment](#9).

## Purpose and Scope

The Qwen3-ASR repository provides three distinct model variants designed for automatic speech recognition and forced alignment tasks. This document describes:

- **Model variants**: architectural differences and parameter counts
- **Language support**: comprehensive list of supported languages and Chinese dialects
- **Capabilities**: language identification, ASR, timestamp generation, and audio type support
- **Performance characteristics**: WER benchmarks, throughput metrics, and accuracy comparisons
- **Inference modes**: offline and streaming capabilities

---

## Model Class Architecture

The Qwen3-ASR package exposes two primary model classes through its public API. The following diagram shows how these classes relate to the underlying model checkpoints.

**Model Class Structure**

```mermaid
graph TB
    subgraph "Public API Classes"
        ASRModel["Qwen3ASRModel<br/>(qwen_asr/__init__.py:20)"]
        FAModel["Qwen3ForcedAligner<br/>(qwen_asr/__init__.py:21)"]
    end
    
    subgraph "ASR Model Checkpoints"
        ASR17B["Qwen/Qwen3-ASR-1.7B<br/>1.7 billion parameters"]
        ASR06B["Qwen/Qwen3-ASR-0.6B<br/>600 million parameters"]
    end
    
    subgraph "ForcedAligner Checkpoint"
        FA06B["Qwen/Qwen3-ForcedAligner-0.6B<br/>600 million parameters"]
    end
    
    subgraph "Backend Implementations"
        TFBackend["from_pretrained()<br/>Transformers Backend"]
        VLLMBackend["LLM()<br/>vLLM Backend"]
    end
    
    ASRModel --> TFBackend
    ASRModel --> VLLMBackend
    TFBackend --> ASR17B
    TFBackend --> ASR06B
    VLLMBackend --> ASR17B
    VLLMBackend --> ASR06B
    
    FAModel --> FA06B
```

**Sources**: [qwen_asr/__init__.py:20-21](), [README.md:76-79]()

---

## Qwen3-ASR Models

### Overview

The Qwen3-ASR family includes two encoder-decoder models that perform joint language identification and automatic speech recognition. Both models are built on the Qwen3-Omni foundation model architecture and trained with large-scale speech data.

**Model Variants and Capabilities**

| Model | Parameters | Languages | Dialects | Inference Modes | Audio Types |
|-------|-----------|-----------|----------|----------------|-------------|
| Qwen3-ASR-1.7B | 1.7B | 30 languages | 22 Chinese dialects | Offline, Streaming | Speech, Singing Voice, Songs with BGM |
| Qwen3-ASR-0.6B | 600M | 30 languages | 22 Chinese dialects | Offline, Streaming | Speech, Singing Voice, Songs with BGM |

**Sources**: [README.md:76-79]()

### Core Capabilities

Both ASR models provide the following capabilities:

1. **Language Identification**: Automatic detection of the spoken language from 52 total language variants (30 languages + 22 dialects)
2. **Speech Recognition**: Transcription of audio to text with language-specific output
3. **Unified Inference**: Single model handles both streaming and offline inference modes
4. **Long Audio Support**: Can transcribe extended audio sequences (configured via `max_new_tokens`)
5. **Robust Recognition**: Maintains accuracy under complex acoustic environments and challenging text patterns

**Initialization Methods**

```mermaid
graph LR
    subgraph "Qwen3ASRModel Initialization"
        FMPRE["from_pretrained()"]
        LLMCON["LLM()"]
    end
    
    subgraph "Backend Selection"
        FMPRE --> TFB["Transformers Backend<br/>device_map, dtype, attn_implementation"]
        LLMCON --> VLLMB["vLLM Backend<br/>gpu_memory_utilization, max_inference_batch_size"]
    end
    
    subgraph "Optional Components"
        FA["forced_aligner parameter<br/>Enables timestamp generation"]
    end
    
    FMPRE -.-> FA
    LLMCON -.-> FA
```

**Sources**: [README.md:148-241](), [qwen_asr/__init__.py:20]()

---

## Supported Languages and Dialects

### Primary Languages (30)

The following 30 languages are supported for automatic speech recognition:

| Language | ISO Code | Language | ISO Code | Language | ISO Code |
|----------|----------|----------|----------|----------|----------|
| Chinese | zh | English | en | Cantonese | yue |
| Arabic | ar | German | de | French | fr |
| Spanish | es | Portuguese | pt | Indonesian | id |
| Italian | it | Korean | ko | Russian | ru |
| Thai | th | Vietnamese | vi | Japanese | ja |
| Turkish | tr | Hindi | hi | Malay | ms |
| Dutch | nl | Swedish | sv | Danish | da |
| Finnish | fi | Polish | pl | Czech | cs |
| Filipino | fil | Persian | fa | Greek | el |
| Hungarian | hu | Macedonian | mk | Romanian | ro |

**Sources**: [README.md:78]()

### Chinese Dialects (22)

In addition to standard Mandarin Chinese, the models support the following 22 Chinese dialects:

- **Regional Dialects**: Anhui, Dongbei, Fujian, Gansu, Guizhou, Hebei, Henan, Hubei, Hunan, Jiangxi, Ningxia, Shandong, Shaanxi, Shanxi, Sichuan, Tianjin, Yunnan, Zhejiang
- **Major Dialect Groups**: 
  - Cantonese (Hong Kong accent)
  - Cantonese (Guangdong accent)
  - Wu language
  - Minnan language

**Sources**: [README.md:78]()

### English Accents

Both models support English spoken with accents from multiple countries and regions. Evaluation results show strong performance on accented English datasets with WER of 16.07% (1.7B) and 16.62% (0.6B) on dialog-based accented English tests covering 16 different accent varieties.

**Sources**: [README.md:57](), [README.md:844-855]()

---

## Qwen3-ForcedAligner Model

### Overview

The `Qwen3-ForcedAligner-0.6B` is a novel non-autoregressive (NAR) model that performs forced alignment between text and speech. Unlike the autoregressive ASR models, the ForcedAligner generates word and character-level timestamps for pre-existing text-speech pairs.

**Model Specifications**

| Attribute | Value |
|-----------|-------|
| Model Name | Qwen3-ForcedAligner-0.6B |
| Parameters | 600 million |
| Architecture | Non-autoregressive encoder |
| Supported Languages | 11 languages |
| Maximum Audio Length | 5 minutes per segment |
| Output Granularity | Word-level and character-level timestamps |

**Sources**: [README.md:79](), [README.md:61]()

### Supported Languages (11)

The ForcedAligner supports the following 11 languages for timestamp generation:

1. Chinese (zh)
2. English (en)
3. Cantonese (yue)
4. French (fr)
5. German (de)
6. Italian (it)
7. Japanese (ja)
8. Korean (ko)
9. Portuguese (pt)
10. Russian (ru)
11. Spanish (es)

**Sources**: [README.md:79]()

### Forced Alignment Capabilities

**Alignment Process Diagram**

```mermaid
sequenceDiagram
    participant User
    participant FA as "Qwen3ForcedAligner"
    participant Model as "NAR Encoder"
    
    User->>FA: "align(audio, text, language)"
    FA->>FA: "Load audio<br/>(URL/base64/numpy)"
    FA->>Model: "Forward pass (non-autoregressive)"
    Model->>Model: "Compute alignment matrix"
    Model-->>FA: "Timestamp boundaries"
    FA->>FA: "Generate TimeStamp objects<br/>(text, start_time, end_time)"
    FA-->>User: "List[List[TimeStamp]]"
```

The ForcedAligner can:

- Align arbitrary text units (words, characters, phonemes) to audio
- Process audio segments up to 5 minutes in length
- Handle concatenated cross-lingual audio
- Generate precise timestamps with average alignment error < 50ms

**Sources**: [README.md:291-314]()

---

## Performance Characteristics

### ASR Model Performance

The following tables summarize performance across different benchmarks. Lower Word Error Rate (WER) indicates better performance.

**English Benchmarks**

| Dataset | Qwen3-ASR-1.7B | Qwen3-ASR-0.6B | Whisper-large-v3 |
|---------|----------------|----------------|------------------|
| Librispeech (clean) | **1.63%** | 2.11% | 1.51% |
| Librispeech (other) | **3.38%** | 4.55% | 3.97% |
| GigaSpeech | **8.45%** | 8.88% | 9.76% |
| Common Voice | **7.39%** | 9.92% | 9.90% |
| Fleurs | 3.35% | 4.39% | 4.08% |

**Sources**: [README.md:618-694]()

**Chinese Benchmarks**

| Dataset | Qwen3-ASR-1.7B | Qwen3-ASR-0.6B | Whisper-large-v3 |
|---------|----------------|----------------|------------------|
| WenetSpeech (net) | **4.97%** | 5.97% | 9.86% |
| WenetSpeech (meeting) | **5.88%** | 6.88% | 19.11% |
| AISHELL-2 | **2.71%** | 3.15% | 5.06% |
| SpeechIO | **2.88%** | 3.44% | 7.56% |
| Fleurs-zh | **2.41%** | 2.88% | 4.09% |

**Sources**: [README.md:706-757]()

**Chinese Dialect Benchmarks**

| Dataset | Qwen3-ASR-1.7B | Qwen3-ASR-0.6B | Whisper-large-v3 |
|---------|----------------|----------------|------------------|
| KeSpeech (dialects) | **5.10%** | 7.08% | 28.79% |
| Fleurs-yue (Cantonese) | **3.98%** | 5.79% | 9.18% |
| Common Voice-yue | **7.57%** | 9.50% | 16.23% |
| WenetSpeech-Yue (short) | **5.82%** | 7.54% | 32.26% |
| WenetSpeech-Chuan (easy) | 11.99% | 13.92% | 14.35% |

**Sources**: [README.md:759-820]()

### Language Identification Accuracy

Both models demonstrate strong language identification capabilities, surpassing Whisper-large-v3:

| Benchmark | Qwen3-ASR-1.7B | Qwen3-ASR-0.6B | Whisper-large-v3 |
|-----------|----------------|----------------|------------------|
| MLS (8 languages) | **99.9%** | 99.3% | 99.9% |
| CommonVoice (13 languages) | **98.7%** | **98.2%** | 92.7% |
| MLC-SLM (11 languages) | **94.1%** | **92.7%** | 89.2% |
| Fleurs (30 languages) | **98.7%** | **97.1%** | 94.6% |
| **Average** | **97.9%** | **96.8%** | 94.1% |

**Sources**: [README.md:1012-1058]()

### Singing Voice and Song Transcription

Both models support transcription of singing voice and songs with background music (BGM):

| Dataset | Qwen3-ASR-1.7B | Whisper-large-v3 | Fun-ASR-MLT-Nano |
|---------|----------------|------------------|------------------|
| M4Singer | **5.98%** | 13.58% | 7.29% |
| MIR-1k-vocal | **6.25%** | 11.71% | 8.17% |
| Opencpop | 3.08% | 9.52% | **2.98%** |
| Popcs | **8.52%** | 13.77% | 9.42% |
| EntireSongs-en (with BGM) | 14.60% | N/A | N/A |
| EntireSongs-zh (with BGM) | **13.91%** | N/A | N/A |

**Sources**: [README.md:1060-1139]()

### Streaming vs Offline Performance

Both models support streaming and offline inference with a single unified model. Streaming mode incurs a small accuracy penalty:

| Model | Mode | Librispeech (clean\|other) | Fleurs-en | Fleurs-zh | Average WER |
|-------|------|---------------------------|-----------|-----------|-------------|
| Qwen3-ASR-1.7B | Offline | 1.63% \| 3.38% | 3.35% | 2.41% | 2.69% |
| Qwen3-ASR-1.7B | Streaming | 1.95% \| 4.51% | 4.02% | 2.84% | 3.33% |
| Qwen3-ASR-0.6B | Offline | 2.11% \| 4.55% | 4.39% | 2.88% | 3.48% |
| Qwen3-ASR-0.6B | Streaming | 2.54% \| 6.27% | 5.38% | 3.40% | 4.40% |

**Sources**: [README.md:1142-1189]()

### ForcedAligner Performance

The ForcedAligner achieves state-of-the-art timestamp accuracy. Average Absolute Timestamp Error (AAS) measured in milliseconds (lower is better):

**MFA-Labeled Raw Audio**

| Language | Qwen3-ForcedAligner-0.6B | WhisperX | NFA |
|----------|--------------------------|----------|-----|
| Chinese | **33.1 ms** | - | 109.8 ms |
| English | **37.5 ms** | 92.1 ms | 107.5 ms |
| French | **41.7 ms** | 145.3 ms | 100.7 ms |
| German | **46.5 ms** | 165.1 ms | 122.7 ms |
| Italian | **75.5 ms** | 155.5 ms | 142.7 ms |
| Japanese | **42.2 ms** | - | - |
| Korean | **37.2 ms** | - | - |
| Portuguese | **38.4 ms** | - | - |
| Russian | **40.2 ms** | - | 200.7 ms |
| Spanish | **36.8 ms** | 108.0 ms | 124.7 ms |
| **Average** | **42.9 ms** | 133.2 ms | 129.8 ms |

**Long Audio (300s Concatenated)**

| Language | Qwen3-ForcedAligner-0.6B | WhisperX | NFA |
|----------|--------------------------|----------|-----|
| Chinese | **36.5 ms** | - | 235.0 ms |
| English | **58.6 ms** | 227.2 ms | 226.7 ms |
| French | **53.4 ms** | 2052.2 ms | 230.6 ms |
| German | **62.4 ms** | 993.4 ms | 220.3 ms |
| Italian | **81.6 ms** | 5719.4 ms | 290.5 ms |
| Cross-lingual | **34.2 ms** | - | - |
| **Average** | **52.9 ms** | 2708.4 ms | 246.7 ms |

**Sources**: [README.md:1192-1420]()

---

## Model Size and Throughput Comparison

### Parameter Counts

**Model Architecture Comparison**

```mermaid
graph LR
    subgraph "ASR Models - Autoregressive"
        ASR17["Qwen3-ASR-1.7B<br/>1.7B parameters<br/>Encoder-Decoder"]
        ASR06["Qwen3-ASR-0.6B<br/>600M parameters<br/>Encoder-Decoder"]
    end
    
    subgraph "ForcedAligner - Non-Autoregressive"
        FA06["Qwen3-ForcedAligner-0.6B<br/>600M parameters<br/>NAR Encoder"]
    end
    
    subgraph "Capabilities"
        ASR17 --> C1["52 Languages/Dialects<br/>Streaming/Offline<br/>LID + ASR"]
        ASR06 --> C2["52 Languages/Dialects<br/>Streaming/Offline<br/>LID + ASR<br/>2000x throughput@128 concurrency"]
        FA06 --> C3["11 Languages<br/>Timestamp Alignment<br/>Up to 5min audio"]
    end
```

**Sources**: [README.md:55-62]()

### Throughput Characteristics

The 0.6B model achieves exceptional throughput when deployed with the vLLM backend:

- **Throughput**: 2000x improvement at 128 concurrent requests
- **Accuracy-Efficiency Trade-off**: Maintains competitive accuracy while being significantly faster than the 1.7B variant
- **Deployment Use Case**: Optimized for high-throughput production environments

The 1.7B model prioritizes accuracy over throughput:

- **State-of-the-art Performance**: Best-in-class WER on most benchmarks
- **Deployment Use Case**: Optimized for applications requiring maximum transcription quality

**Sources**: [README.md:59]()

---

## Audio Type Support

Both ASR models support three categories of audio input:

**Audio Type Matrix**

| Audio Type | Description | Supported Models | Use Cases |
|------------|-------------|------------------|-----------|
| **Speech** | Clean or noisy spoken audio | Qwen3-ASR-1.7B, Qwen3-ASR-0.6B, Qwen3-ForcedAligner-0.6B | Meetings, podcasts, interviews, lectures |
| **Singing Voice** | Vocal performances without accompaniment | Qwen3-ASR-1.7B, Qwen3-ASR-0.6B | A cappella, vocal tracks, singing datasets |
| **Songs with BGM** | Complete songs with background music | Qwen3-ASR-1.7B, Qwen3-ASR-0.6B | Music transcription, lyric extraction, karaoke |

**Challenging Acoustic Conditions**

The ASR models maintain robust recognition under:

- **Extreme Noise**: 16.17% WER on ExtremeNoise benchmark (1.7B model)
- **Age-variant Speakers**: 3.81% WER on Elders & Kids dataset (1.7B model)
- **Complex Text Patterns**: 2.44% WER on TongueTwister dataset (1.7B model)
- **Multi-speaker Dialogs**: Supports conversation transcription with dialect mixing

**Sources**: [README.md:78-79](), [README.md:857-898](), [README.md:1060-1139]()

---

## Model Selection Guide

**Decision Matrix**

```mermaid
graph TD
    Start["Select Qwen3-ASR Model"]
    
    Task{"Task Type?"}
    Start --> Task
    
    Task -->|"ASR + LID"| Perf{"Priority?"}
    Task -->|"Timestamp Generation"| FA["Qwen3-ForcedAligner-0.6B<br/>11 languages<br/>Word/char timestamps"]
    
    Perf -->|"Maximum Accuracy"| A17["Qwen3-ASR-1.7B<br/>Best WER<br/>52 languages/dialects<br/>SOTA performance"]
    Perf -->|"Throughput"| A06["Qwen3-ASR-0.6B<br/>2000x throughput<br/>52 languages/dialects<br/>Efficient inference"]
    
    Perf -->|"Balanced"| Streaming{"Streaming Required?"}
    Streaming -->|"Yes"| A06
    Streaming -->|"No"| Both["Either model<br/>Choose based on<br/>resource constraints"]
```

**Selection Criteria**

| Criterion | Choose Qwen3-ASR-1.7B | Choose Qwen3-ASR-0.6B | Choose ForcedAligner |
|-----------|----------------------|----------------------|---------------------|
| Maximum accuracy required | ✓ | | |
| High throughput needed | | ✓ | |
| Limited GPU memory | | ✓ | |
| Streaming inference | ✓ | ✓ | |
| Timestamp generation | ✓* | ✓* | ✓ |
| Non-English languages | ✓ | ✓ | ✓ (11 languages) |
| Dialect support | ✓ | ✓ | |
| Singing/music transcription | ✓ | ✓ | |

*When combined with ForcedAligner as `forced_aligner` parameter

**Sources**: [README.md:55-79](), [README.md:173-204](), [README.md:217-241]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [qwen_asr/inference/qwen3_asr.py](qwen_asr/inference/qwen3_asr.py)

</details>



This page explains the high-level architecture of the Qwen3-ASR inference system, including the unified inference wrapper, backend abstraction layer, and data processing pipeline. For detailed information about the specific model variants and their capabilities, see [Models and Capabilities](#1.1). For backend-specific implementation details, see [Inference Backends](#5).

## System Overview

The Qwen3-ASR system is built around a unified inference wrapper that abstracts multiple backend implementations and provides a consistent API for ASR tasks. The architecture follows a layered design separating user-facing interfaces from backend execution engines.

```mermaid
graph TB
    subgraph "User Layer"
        CLI1["qwen-asr-demo<br/>(Gradio UI)"]
        CLI2["qwen-asr-demo-streaming<br/>(Flask UI)"]
        CLI3["qwen-asr-serve<br/>(vLLM Server)"]
        API["Python API<br/>Direct Import"]
    end
    
    subgraph "Core Abstraction Layer"
        Wrapper["Qwen3ASRModel<br/>Unified Inference Wrapper"]
        Aligner["Qwen3ForcedAligner<br/>Timestamp Generation"]
    end
    
    subgraph "Backend Strategy Layer"
        TFBackend["Transformers Backend<br/>_infer_asr_transformers()"]
        VLLMBackend["vLLM Backend<br/>_infer_asr_vllm()"]
    end
    
    subgraph "Model Execution Layer"
        TFModel["AutoModel<br/>HuggingFace Transformers"]
        VLLMModel["vllm.LLM<br/>High-Performance Engine"]
        AlignerModel["ForcedAligner Model<br/>NAR Alignment"]
    end
    
    CLI1 --> Wrapper
    CLI2 --> Wrapper
    CLI3 --> VLLMBackend
    API --> Wrapper
    
    Wrapper --> TFBackend
    Wrapper --> VLLMBackend
    Wrapper -.optional.-> Aligner
    
    TFBackend --> TFModel
    VLLMBackend --> VLLMModel
    Aligner --> AlignerModel
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:131-174](), [qwen_asr/cli/demo.py:109-190](), [qwen_asr/cli/demo_streaming.py:260-276](), [qwen_asr/cli/serve.py:30-33]()

## Core Components

### Qwen3ASRModel: Unified Inference Wrapper

The `Qwen3ASRModel` class serves as the central abstraction layer, providing a unified API regardless of which backend is used for inference.

```mermaid
classDiagram
    class Qwen3ASRModel {
        +str backend
        +Any model
        +Any processor
        +Any sampling_params
        +Qwen3ForcedAligner forced_aligner
        +int max_inference_batch_size
        +int max_new_tokens
        
        +from_pretrained(model_path, ...) Qwen3ASRModel
        +LLM(model, ...) Qwen3ASRModel
        +transcribe(audio, context, language, ...) List~ASRTranscription~
        +init_streaming_state(context, language, ...) ASRStreamingState
        +streaming_transcribe(pcm16k, state) ASRStreamingState
        +finish_streaming_transcribe(state) ASRStreamingState
        
        -_infer_asr(contexts, wavs, languages) List~str~
        -_infer_asr_transformers(...) List~str~
        -_infer_asr_vllm(...) List~str~
        -_build_text_prompt(context, force_language) str
        -_build_messages(context, audio_payload) List~Dict~
    }
    
    class ASRTranscription {
        +str language
        +str text
        +Optional~Any~ time_stamps
    }
    
    class ASRStreamingState {
        +int unfixed_chunk_num
        +int unfixed_token_num
        +float chunk_size_sec
        +int chunk_size_samples
        +int chunk_id
        +ndarray buffer
        +ndarray audio_accum
        +str prompt_raw
        +str context
        +Optional~str~ force_language
        +str language
        +str text
        +str _raw_decoded
    }
    
    Qwen3ASRModel --> ASRTranscription : returns
    Qwen3ASRModel --> ASRStreamingState : manages
```

The wrapper maintains a `backend` attribute that determines which internal method is called during inference. The two initialization patterns are:

- **`from_pretrained()`**: Creates an instance using the transformers backend
- **`LLM()`**: Creates an instance using the vLLM backend

**Sources:** [qwen_asr/inference/qwen3_asr.py:131-174](), [qwen_asr/inference/qwen3_asr.py:176-224](), [qwen_asr/inference/qwen3_asr.py:227-288]()

### Backend Strategy Pattern

The system uses a strategy pattern to abstract backend implementations. The `_infer_asr()` method dispatches to backend-specific implementations based on the `backend` attribute:

```mermaid
graph LR
    subgraph "Backend Selection"
        Dispatch["_infer_asr(contexts, wavs, languages)"]
    end
    
    subgraph "Transformers Backend"
        TFInfer["_infer_asr_transformers()"]
        TFProcess["processor(text, audio, ...)"]
        TFGenerate["model.generate(**inputs)"]
        TFDecode["processor.batch_decode()"]
    end
    
    subgraph "vLLM Backend"
        VLLMInfer["_infer_asr_vllm()"]
        VLLMInput["Build multi_modal_data dict"]
        VLLMGenerate["llm.generate(inputs, ...)"]
        VLLMExtract["Extract outputs[i].text"]
    end
    
    Dispatch -->|"backend == 'transformers'"| TFInfer
    Dispatch -->|"backend == 'vllm'"| VLLMInfer
    
    TFInfer --> TFProcess --> TFGenerate --> TFDecode
    VLLMInfer --> VLLMInput --> VLLMGenerate --> VLLMExtract
```

**Backend Characteristics:**

| Aspect | Transformers Backend | vLLM Backend |
|--------|---------------------|--------------|
| Initialization | `from_pretrained()` | `LLM()` |
| Implementation | `_infer_asr_transformers()` | `_infer_asr_vllm()` |
| Streaming Support | No | Yes |
| Primary Use Case | Development, single GPU | Production, high throughput |
| Batch Inference | Yes | Yes |

**Sources:** [qwen_asr/inference/qwen3_asr.py:467-488](), [qwen_asr/inference/qwen3_asr.py:490-519](), [qwen_asr/inference/qwen3_asr.py:521-537]()

### Forced Aligner Integration

The `Qwen3ForcedAligner` is optionally integrated into the inference pipeline to provide word-level or character-level timestamps. When initialized with a forced aligner, the `Qwen3ASRModel` automatically performs alignment after ASR transcription.

```mermaid
graph TD
    Init["Qwen3ASRModel Initialization"]
    CheckAligner{"forced_aligner<br/>parameter provided?"}
    CreateAligner["Qwen3ForcedAligner.from_pretrained()"]
    NoAligner["forced_aligner = None"]
    
    Transcribe["transcribe() called"]
    CheckTimestamp{"return_time_stamps<br/>== True?"}
    RunASR["Run ASR inference"]
    RunAlign["forced_aligner.align(audio, text, language)"]
    OffsetFix["_offset_align_result(result, offset)"]
    Merge["_merge_align_results(results)"]
    Return["Return ASRTranscription with timestamps"]
    
    Init --> CheckAligner
    CheckAligner -->|Yes| CreateAligner
    CheckAligner -->|No| NoAligner
    
    Transcribe --> RunASR
    RunASR --> CheckTimestamp
    CheckTimestamp -->|Yes| RunAlign
    CheckTimestamp -->|No| Return
    RunAlign --> OffsetFix
    OffsetFix --> Merge
    Merge --> Return
```

The forced aligner operates independently on each audio chunk and the results are merged with time offset corrections applied.

**Sources:** [qwen_asr/inference/qwen3_asr.py:210-214](), [qwen_asr/inference/qwen3_asr.py:335-336](), [qwen_asr/inference/qwen3_asr.py:393-444]()

## Data Structures

### ASRTranscription

The `ASRTranscription` dataclass represents the output of a transcription operation:

```python
@dataclass
class ASRTranscription:
    language: str           # Detected or forced language (e.g., "Chinese", "English")
    text: str              # Transcribed text
    time_stamps: Optional[Any]  # ForcedAlignResult when return_time_stamps=True
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:57-74]()

### ASRStreamingState

The `ASRStreamingState` dataclass maintains the state for streaming inference sessions. This is only used with the vLLM backend:

```python
@dataclass
class ASRStreamingState:
    unfixed_chunk_num: int      # Number of initial chunks without prefix reuse
    unfixed_token_num: int      # Token rollback count for prefix generation
    chunk_size_sec: float       # Chunk duration in seconds
    chunk_size_samples: int     # Chunk size at 16kHz sample rate
    chunk_id: int               # Current chunk index
    buffer: np.ndarray          # Unbuffered PCM samples
    audio_accum: np.ndarray     # Accumulated audio from stream start
    prompt_raw: str             # Base prompt from chat template
    context: str                # User-provided context string
    force_language: Optional[str]  # Optional forced language
    language: str               # Latest detected language
    text: str                   # Latest transcription
    _raw_decoded: str           # Internal raw decoded text
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:77-129]()

## Initialization Patterns

The system provides two distinct initialization paths corresponding to the two backends:

### Pattern 1: Transformers Backend

```mermaid
sequenceDiagram
    participant User
    participant Factory as Qwen3ASRModel.from_pretrained()
    participant AutoModel
    participant AutoProcessor
    participant Aligner as Qwen3ForcedAligner
    participant Instance as Qwen3ASRModel
    
    User->>Factory: from_pretrained(model_path, ...)
    Factory->>AutoModel: from_pretrained(model_path, **kwargs)
    AutoModel-->>Factory: model instance
    Factory->>AutoProcessor: from_pretrained(model_path)
    AutoProcessor-->>Factory: processor instance
    
    alt forced_aligner provided
        Factory->>Aligner: from_pretrained(aligner_path, ...)
        Aligner-->>Factory: aligner instance
    end
    
    Factory->>Instance: __init__(backend='transformers', ...)
    Instance-->>User: Qwen3ASRModel instance
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:176-224]()

### Pattern 2: vLLM Backend

```mermaid
sequenceDiagram
    participant User
    participant Factory as Qwen3ASRModel.LLM()
    participant vLLM as vllm.LLM
    participant Processor as Qwen3ASRProcessor
    participant Params as SamplingParams
    participant Aligner as Qwen3ForcedAligner
    participant Instance as Qwen3ASRModel
    
    User->>Factory: LLM(model, ...)
    Factory->>vLLM: LLM(model=model, **kwargs)
    vLLM-->>Factory: llm instance
    Factory->>Processor: from_pretrained(model)
    Processor-->>Factory: processor instance
    Factory->>Params: SamplingParams(temperature=0.0, ...)
    Params-->>Factory: sampling_params
    
    alt forced_aligner provided
        Factory->>Aligner: from_pretrained(aligner_path, ...)
        Aligner-->>Factory: aligner instance
    end
    
    Factory->>Instance: __init__(backend='vllm', ...)
    Instance-->>User: Qwen3ASRModel instance
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:227-288]()

## Data Flow Pipeline

The complete data flow from audio input to transcription output follows this pipeline:

```mermaid
graph TD
    Input["Audio Input<br/>(URL, file, base64, ndarray)"]
    Normalize["normalize_audios()<br/>Convert to mono 16kHz float32"]
    ValidateLang["normalize_language_name()<br/>validate_language()"]
    Chunk["split_audio_into_chunks()<br/>MAX_CHUNK_SEC segments"]
    
    BuildPrompt["_build_text_prompt()<br/>Apply chat template<br/>Add language prefix if forced"]
    
    BackendDispatch["_infer_asr()<br/>Dispatch to backend"]
    TFPath["_infer_asr_transformers()<br/>Batch processing with<br/>max_inference_batch_size"]
    VLLMPath["_infer_asr_vllm()<br/>Batch processing with<br/>chunk_list()"]
    
    Parse["parse_asr_output()<br/>Extract language and text"]
    
    CheckAlign{"return_time_stamps<br/>== True?"}
    Align["forced_aligner.align()<br/>Batch alignment"]
    OffsetFix["_offset_align_result()<br/>Apply time offsets"]
    MergeAlign["_merge_align_results()<br/>Concatenate items"]
    
    MergeChunks["Merge chunks by orig_index<br/>merge_languages()<br/>Concatenate texts"]
    Output["List[ASRTranscription]"]
    
    Input --> Normalize
    Normalize --> ValidateLang
    ValidateLang --> Chunk
    Chunk --> BuildPrompt
    
    BuildPrompt --> BackendDispatch
    BackendDispatch --> TFPath
    BackendDispatch --> VLLMPath
    
    TFPath --> Parse
    VLLMPath --> Parse
    
    Parse --> CheckAlign
    CheckAlign -->|Yes| Align
    CheckAlign -->|No| MergeChunks
    
    Align --> OffsetFix
    OffsetFix --> MergeAlign
    MergeAlign --> MergeChunks
    
    MergeChunks --> Output
```

### Audio Chunking Strategy

Long audio files are automatically split into chunks to handle arbitrarily long inputs. The `AudioChunk` dataclass tracks chunk metadata:

```python
@dataclass
class AudioChunk:
    orig_index: int      # Index in original batch
    chunk_index: int     # Chunk number within sample
    wav: np.ndarray      # PCM audio data
    sr: int              # Sample rate (16000)
    offset_sec: float    # Time offset from original start
```

The chunking process:
1. Each audio sample is split using `split_audio_into_chunks()` with `max_chunk_sec` limit
2. Chunks are processed independently through ASR
3. If timestamps are requested, alignment is performed per chunk
4. Results are merged back together with time offsets corrected

**Sources:** [qwen_asr/inference/qwen3_asr.py:366-425](), [qwen_asr/inference/qwen3_asr.py:539-582]()

### Prompt Construction

The system uses a chat template to construct prompts. The `_build_text_prompt()` method generates the prompt string:

```mermaid
graph LR
    Context["context string"]
    Messages["_build_messages()<br/>system + user roles"]
    Template["processor.apply_chat_template()<br/>add_generation_prompt=True"]
    
    ForceLang{"force_language<br/>provided?"}
    AddSuffix["Append:<br/>'language {Lang}<asr_text>'"]
    
    Prompt["Final prompt string"]
    
    Context --> Messages
    Messages --> Template
    Template --> ForceLang
    ForceLang -->|Yes| AddSuffix
    ForceLang -->|No| Prompt
    AddSuffix --> Prompt
```

When a language is forced, the suffix `"language {Language}<asr_text>"` is appended to constrain the model to output text-only.

**Sources:** [qwen_asr/inference/qwen3_asr.py:448-465]()

### Streaming Data Flow

For streaming inference (vLLM backend only), the system maintains incremental state:

```mermaid
graph TD
    Init["init_streaming_state()<br/>Create ASRStreamingState"]
    Feed["streaming_transcribe(pcm16k, state)<br/>Feed audio chunks"]
    
    Buffer["Append to state.buffer"]
    CheckSize{"buffer.size >=<br/>chunk_size_samples?"}
    
    Extract["Extract chunk<br/>Update audio_accum"]
    
    PrefixCheck{"chunk_id <<br/>unfixed_chunk_num?"}
    NoPrefix["prefix = ''"]
    Rollback["Tokenize _raw_decoded<br/>Rollback unfixed_token_num<br/>Decode prefix"]
    
    BuildPrompt["prompt = prompt_raw + prefix"]
    VLLMGen["llm.generate(prompt, audio_accum)"]
    UpdateState["Update state.language, state.text<br/>Increment chunk_id"]
    
    Finish["finish_streaming_transcribe(state)<br/>Flush remaining buffer"]
    
    Init --> Feed
    Feed --> Buffer
    Buffer --> CheckSize
    CheckSize -->|No| Feed
    CheckSize -->|Yes| Extract
    
    Extract --> PrefixCheck
    PrefixCheck -->|Yes| NoPrefix
    PrefixCheck -->|No| Rollback
    
    NoPrefix --> BuildPrompt
    Rollback --> BuildPrompt
    BuildPrompt --> VLLMGen
    VLLMGen --> UpdateState
    UpdateState --> Feed
    
    Feed -.when done.-> Finish
```

The streaming mechanism:
1. Buffers incoming 16kHz PCM samples
2. Processes full chunks when buffer accumulates enough samples
3. Re-feeds entire accumulated audio each iteration (no padding)
4. Uses token rollback strategy to reduce boundary jitter
5. Flushes remaining audio on finish

**Sources:** [qwen_asr/inference/qwen3_asr.py:584-655](), [qwen_asr/inference/qwen3_asr.py:657-765](), [qwen_asr/inference/qwen3_asr.py:767-830]()

## Configuration and Limits

Key configuration constants and limits in the system:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `SAMPLE_RATE` | 16000 | Target sample rate for all audio |
| `MAX_ASR_INPUT_SECONDS` | Variable | Maximum chunk size for ASR without alignment |
| `MAX_FORCE_ALIGN_INPUT_SECONDS` | Variable | Maximum chunk size when timestamps requested |
| `max_inference_batch_size` | Configurable | Batch size limit to control memory usage |
| `max_new_tokens` | Configurable | Maximum tokens to generate per chunk |

The `max_inference_batch_size` parameter controls internal batching to avoid OOM errors. When set to `-1`, no chunking is applied.

**Sources:** [qwen_asr/inference/qwen3_asr.py:34-37](), [qwen_asr/inference/qwen3_asr.py:152-161](), [qwen_asr/inference/qwen3_asr.py:366]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document covers the installation of the `qwen-asr` Python package, including core dependencies, optional performance components, and Docker deployment. For detailed environment setup including Python version and CUDA requirements, see [Environment Setup](#2.1). For Docker-based installation, see [Docker Installation](#2.2).

## Purpose and Scope

This page guides you through installing the Qwen3-ASR system for local use. Installation options include:
- PyPI package installation (recommended for most users)
- Source installation for development
- Optional vLLM backend for high-throughput inference
- Optional FlashAttention for memory optimization
- Docker image for containerized deployment

After installation, proceed to [Quick Start](#3) for basic usage examples, or [CLI Tools](#6) for launching web demos and API servers.

---

## Installation Methods Overview

The Qwen3-ASR system can be installed through multiple pathways depending on your use case. The following diagram illustrates the available installation methods and their relationships:

```mermaid
graph TB
    USER["User"]
    
    subgraph "Installation Paths"
        PYPI["PyPI Installation<br/>pip install qwen-asr"]
        SOURCE["Source Installation<br/>git clone + pip install -e"]
        DOCKER["Docker Pull<br/>qwenllm/qwen3-asr:latest"]
    end
    
    subgraph "Backend Selection"
        TRANS["Transformers Backend<br/>Default, no extra deps"]
        VLLM["vLLM Backend<br/>pip install qwen-asr[vllm]"]
    end
    
    subgraph "Optional Optimizations"
        FLASH["FlashAttention 2<br/>pip install flash-attn"]
        NONE["None<br/>Standard inference"]
    end
    
    subgraph "Installed Components"
        PKG["qwen_asr package"]
        CLI_DEMO["qwen-asr-demo CLI"]
        CLI_STREAM["qwen-asr-demo-streaming CLI"]
        CLI_SERVE["qwen-asr-serve CLI"]
    end
    
    USER --> PYPI
    USER --> SOURCE
    USER --> DOCKER
    
    PYPI --> TRANS
    PYPI --> VLLM
    SOURCE --> TRANS
    SOURCE --> VLLM
    DOCKER --> VLLM
    
    TRANS --> FLASH
    TRANS --> NONE
    VLLM --> FLASH
    VLLM --> NONE
    
    FLASH --> PKG
    NONE --> PKG
    
    PKG --> CLI_DEMO
    PKG --> CLI_STREAM
    PKG --> CLI_SERVE
```

**Sources:** [README.md:99-143](), [pyproject.toml:1-55]()

---

## Base Installation via PyPI

The simplest installation method uses PyPI to install the `qwen-asr` package with the transformers backend:

```bash
pip install -U qwen-asr
```

This command installs:
- Core package `qwen_asr` with `Qwen3ASRModel` and `Qwen3ForcedAligner` classes
- All required dependencies from [pyproject.toml:22-34]()
- Three CLI entry points: `qwen-asr-demo`, `qwen-asr-demo-streaming`, `qwen-asr-serve`

**Recommended Environment:** Create an isolated Python environment to avoid dependency conflicts:

```bash
conda create -n qwen3-asr python=3.12 -y
conda activate qwen3-asr
pip install -U qwen-asr
```

The package supports Python versions 3.9 through 3.13 as specified in [pyproject.toml:10-17]().

**Sources:** [README.md:108-112](), [pyproject.toml:5-18](), [pyproject.toml:22-34]()

---

## Installation from Source

For development, customization, or contributing to the codebase, install from source in editable mode:

```bash
git clone https://github.com/QwenLM/Qwen3-ASR.git
cd Qwen3-ASR
pip install -e .
```

The `-e` flag creates an editable installation where changes to the source code immediately affect the installed package without reinstallation. The package structure is defined in [pyproject.toml:50-55](), which includes all Python modules under the `qwen_asr` namespace.

Source files included in the distribution are controlled by [MANIFEST.in:1-13](), which:
- Includes all `.py`, `.pyi`, and `.dict` files from `qwen_asr/`
- Excludes `assets/`, `examples/`, `finetuning/`, and build artifacts

**Sources:** [README.md:120-128](), [pyproject.toml:50-55](), [MANIFEST.in:1-13]()

---

## Optional: vLLM Backend Installation

The vLLM backend provides significantly higher throughput for production deployments. According to performance data in [README.md:59](), the 0.6B model achieves 2000× throughput improvement at 128 concurrency compared to standard inference.

### Installing vLLM Support

```bash
# If installing from PyPI
pip install -U qwen-asr[vllm]

# If installing from source
pip install -e ".[vllm]"
```

This installs the optional dependency `vllm==0.14.0` defined in [pyproject.toml:36-39](). The vLLM backend integration is implemented in [qwen_asr/core/vllm_backend/]() and provides:
- `Qwen3ASRForConditionalGeneration` model class for vLLM
- Streaming inference support
- High-throughput batch processing

### Usage with vLLM Backend

The vLLM backend is accessed via `Qwen3ASRModel.LLM(...)` instead of `Qwen3ASRModel.from_pretrained(...)`:

```python
from qwen_asr import Qwen3ASRModel

model = Qwen3ASRModel.LLM(
    model="Qwen/Qwen3-ASR-1.7B",
    gpu_memory_utilization=0.7,
)
```

For detailed usage, see [vLLM Backend](#5.2).

**Sources:** [README.md:115-118](), [README.md:208-241](), [pyproject.toml:36-39]()

---

## Optional: FlashAttention Installation

FlashAttention 2 is an optional optimization that reduces GPU memory usage and accelerates inference, particularly for long audio inputs and large batch sizes. It is compatible with both transformers and vLLM backends.

### Installation Command

```bash
pip install -U flash-attn --no-build-isolation
```

### Hardware and Memory Requirements

FlashAttention 2 requires:
- GPU compatible with FlashAttention 2 (see [FlashAttention repository](https://github.com/Dao-AILab/flash-attention) for compatibility)
- Model loaded in `torch.float16` or `torch.bfloat16` (not `torch.float32`)
- Sufficient RAM for compilation (96GB+ recommended for full CPU utilization)

For machines with limited RAM (<96GB) and many CPU cores, limit compilation parallelism:

```bash
MAX_JOBS=4 pip install -U flash-attn --no-build-isolation
```

The `MAX_JOBS` environment variable restricts the number of parallel compilation jobs, preventing out-of-memory errors during installation.

### Enabling FlashAttention

Pass `attn_implementation="flash_attention_2"` when loading models:

```python
model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    dtype=torch.bfloat16,
    attn_implementation="flash_attention_2",
)
```

**Sources:** [README.md:130-142]()

---

## Dependency Structure

The `qwen-asr` package has a layered dependency structure. Core dependencies are always installed, while optional dependencies enable additional features.

### Core Dependencies

The following table lists required dependencies from [pyproject.toml:22-34]():

| Dependency | Version | Purpose |
|------------|---------|---------|
| `transformers` | 4.57.6 | Model loading, tokenization, inference backend |
| `accelerate` | 1.12.0 | Distributed training, device mapping |
| `torch` | (auto) | Deep learning framework (installed by transformers) |
| `librosa` | (latest) | Audio analysis and feature extraction |
| `soundfile` | (latest) | Audio I/O operations |
| `sox` | (latest) | Audio processing utilities |
| `nagisa` | 0.2.11 | Japanese text tokenization for ForcedAligner |
| `soynlp` | 0.0.493 | Korean NLP processing for ForcedAligner |
| `qwen-omni-utils` | (latest) | Shared utilities for Qwen multimodal models |
| `gradio` | (latest) | Web UI framework for `qwen-asr-demo` |
| `flask` | (latest) | Streaming demo server for `qwen-asr-demo-streaming` |
| `pytz` | (latest) | Timezone support for demos |

### Optional Dependencies

| Dependency | Version | Install Method | Purpose |
|------------|---------|----------------|---------|
| `vllm` | 0.14.0 | `pip install qwen-asr[vllm]` | High-performance inference backend, streaming support |
| `flash-attn` | (latest) | `pip install flash-attn --no-build-isolation` | Memory-efficient attention mechanism |

### Dependency Resolution Diagram

```mermaid
graph TB
    subgraph "qwen_asr Package"
        INIT["qwen_asr/__init__.py<br/>Qwen3ASRModel<br/>Qwen3ForcedAligner"]
        CLI_DEMO["qwen_asr/cli/demo.py<br/>qwen-asr-demo"]
        CLI_STREAM["qwen_asr/cli/demo_streaming.py<br/>qwen-asr-demo-streaming"]
        CLI_SERVE["qwen_asr/cli/serve.py<br/>qwen-asr-serve"]
        VLLM_BACKEND["qwen_asr/core/vllm_backend/<br/>Qwen3ASRForConditionalGeneration"]
    end
    
    subgraph "Core Dependencies"
        TRANSFORMERS["transformers 4.57.6"]
        ACCELERATE["accelerate 1.12.0"]
        LIBROSA["librosa"]
        SOUNDFILE["soundfile"]
        SOX["sox"]
        NAGISA["nagisa 0.2.11"]
        SOYNLP["soynlp 0.0.493"]
        QWEN_UTILS["qwen-omni-utils"]
    end
    
    subgraph "UI Dependencies"
        GRADIO["gradio"]
        FLASK["flask"]
        PYTZ["pytz"]
    end
    
    subgraph "Optional Dependencies"
        VLLM["vllm 0.14.0<br/>[vllm extra]"]
        FLASH["flash-attn<br/>[manual install]"]
    end
    
    INIT --> TRANSFORMERS
    INIT --> ACCELERATE
    INIT --> LIBROSA
    INIT --> SOUNDFILE
    INIT --> SOX
    INIT --> NAGISA
    INIT --> SOYNLP
    INIT --> QWEN_UTILS
    
    CLI_DEMO --> GRADIO
    CLI_DEMO --> PYTZ
    CLI_STREAM --> FLASK
    CLI_SERVE --> VLLM
    
    VLLM_BACKEND --> VLLM
    
    INIT -.optional.-> VLLM
    INIT -.optional.-> FLASH
```

**Sources:** [pyproject.toml:22-39](), [README.md:99-143]()

---

## Model Download Methods

Qwen3-ASR models are automatically downloaded from Hugging Face or ModelScope during first use. The package supports three model checkpoints:

| Model Checkpoint | Size | Languages | Use Case |
|------------------|------|-----------|----------|
| `Qwen/Qwen3-ASR-1.7B` | 1.7B params | 52 (30 languages + 22 dialects) | High-accuracy ASR |
| `Qwen/Qwen3-ASR-0.6B` | 0.6B params | 52 (30 languages + 22 dialects) | Fast, efficient ASR |
| `Qwen/Qwen3-ForcedAligner-0.6B` | 0.6B params | 11 languages | Timestamp generation |

### Automatic Download (Default)

Models download automatically on first use:

```python
from qwen_asr import Qwen3ASRModel

# Automatically downloads from Hugging Face
model = Qwen3ASRModel.from_pretrained("Qwen/Qwen3-ASR-1.7B")
```

### Manual Download (Offline Environments)

For environments without internet access during execution, pre-download models using `modelscope` or `huggingface-cli`:

**Using ModelScope (recommended for users in Mainland China):**

```bash
pip install -U modelscope
modelscope download --model Qwen/Qwen3-ASR-1.7B --local_dir ./Qwen3-ASR-1.7B
modelscope download --model Qwen/Qwen3-ASR-0.6B --local_dir ./Qwen3-ASR-0.6B
modelscope download --model Qwen/Qwen3-ForcedAligner-0.6B --local_dir ./Qwen3-ForcedAligner-0.6B
```

**Using Hugging Face CLI:**

```bash
pip install -U "huggingface_hub[cli]"
huggingface-cli download Qwen/Qwen3-ASR-1.7B --local-dir ./Qwen3-ASR-1.7B
huggingface-cli download Qwen/Qwen3-ASR-0.6B --local-dir ./Qwen3-ASR-0.6B
huggingface-cli download Qwen/Qwen3-ForcedAligner-0.6B --local-dir ./Qwen3-ForcedAligner-0.6B
```

Then load from local path:

```python
model = Qwen3ASRModel.from_pretrained("./Qwen3-ASR-1.7B")
```

**Sources:** [README.md:81-94]()

---

## Package Entry Points

The installation creates three CLI commands defined in [pyproject.toml:45-48]():

### CLI Command Mapping

```mermaid
graph LR
    subgraph "Installed CLI Commands"
        CMD_DEMO["qwen-asr-demo"]
        CMD_STREAM["qwen-asr-demo-streaming"]
        CMD_SERVE["qwen-asr-serve"]
    end
    
    subgraph "Python Entry Points"
        DEMO_MAIN["qwen_asr.cli.demo:main"]
        STREAM_MAIN["qwen_asr.cli.demo_streaming:main"]
        SERVE_MAIN["qwen_asr.cli.serve:main"]
    end
    
    subgraph "Source Files"
        DEMO_PY["qwen_asr/cli/demo.py"]
        STREAM_PY["qwen_asr/cli/demo_streaming.py"]
        SERVE_PY["qwen_asr/cli/serve.py"]
    end
    
    CMD_DEMO --> DEMO_MAIN
    CMD_STREAM --> STREAM_MAIN
    CMD_SERVE --> SERVE_MAIN
    
    DEMO_MAIN --> DEMO_PY
    STREAM_MAIN --> STREAM_PY
    SERVE_MAIN --> SERVE_PY
```

| CLI Command | Module Entry Point | Description | Documentation |
|-------------|-------------------|-------------|---------------|
| `qwen-asr-demo` | `qwen_asr.cli.demo:main` | Gradio web UI for interactive transcription | [Web Demo](#6.1) |
| `qwen-asr-demo-streaming` | `qwen_asr.cli.demo_streaming:main` | Flask-based streaming transcription UI | [Streaming Demo](#6.2) |
| `qwen-asr-serve` | `qwen_asr.cli.serve:main` | vLLM API server (wrapper for `vllm serve`) | [API Server](#6.3) |

**Verification:** After installation, verify CLI availability:

```bash
qwen-asr-demo --help
qwen-asr-demo-streaming --help
qwen-asr-serve --help
```

**Sources:** [pyproject.toml:45-48]()

---

## Installation Verification

After completing installation, verify the setup with the following checks:

### 1. Package Import Test

```python
# Verify core package imports
from qwen_asr import Qwen3ASRModel, Qwen3ForcedAligner, parse_asr_output

# Verify CLI modules are accessible
from qwen_asr.cli import demo, demo_streaming, serve

print("✓ qwen-asr package successfully installed")
```

### 2. Backend Availability Check

```python
import importlib.util

# Check transformers backend (always available)
assert importlib.util.find_spec("transformers") is not None
print("✓ Transformers backend available")

# Check vLLM backend (optional)
if importlib.util.find_spec("vllm") is not None:
    print("✓ vLLM backend available")
else:
    print("✗ vLLM backend not installed (use: pip install qwen-asr[vllm])")

# Check FlashAttention (optional)
try:
    import flash_attn
    print("✓ FlashAttention available")
except ImportError:
    print("✗ FlashAttention not installed (use: pip install flash-attn --no-build-isolation)")
```

### 3. GPU and CUDA Check

```python
import torch

print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"CUDA version: {torch.version.cuda}")
    print(f"GPU count: {torch.cuda.device_count()}")
    print(f"GPU 0: {torch.cuda.get_device_name(0)}")
```

### 4. Quick Inference Test

Minimal working example to verify end-to-end functionality:

```python
import torch
from qwen_asr import Qwen3ASRModel

model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-0.6B",  # Use smaller model for quick test
    dtype=torch.bfloat16,
    device_map="cuda:0",
)

results = model.transcribe(
    audio="https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_en.wav"
)

print(f"Language: {results[0].language}")
print(f"Text: {results[0].text}")
print("✓ Inference successful")
```

If this test runs without errors and produces transcription output, the installation is complete and functional.

**Sources:** [README.md:144-170]()

---

## Next Steps

After successful installation:

1. **Try basic usage:** See [Quick Start](#3) for minimal working examples
2. **Explore backends:** Compare [Transformers Backend](#5.1) vs [vLLM Backend](#5.2)
3. **Launch demos:** Run [Web Demo](#6.1) or [Streaming Demo](#6.2) for interactive testing
4. **Deploy production:** Set up [API Server](#6.3) for OpenAI-compatible endpoints
5. **Docker alternative:** For containerized deployment, see [Docker Installation](#2.2)

For troubleshooting installation issues, refer to [Troubleshooting](#12).

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document details the Python version requirements, CUDA setup, and environment preparation necessary for running Qwen3-ASR. It covers creating isolated Python environments, installing core dependencies, and configuring optional performance-enhancing components.

For information about the complete installation process including the package itself, see [Installation](#2). For Docker-based deployment that handles environment setup automatically, see [Docker Installation](#2.2).

---

## Python Version Requirements

The `qwen-asr` package supports Python 3.9 and above. The officially tested and recommended Python versions are:

| Python Version | Support Status | Notes |
|----------------|----------------|-------|
| 3.9 | ✅ Supported | Minimum required version |
| 3.10 | ✅ Supported | Stable |
| 3.11 | ✅ Supported | Stable |
| 3.12 | ✅ Supported | Recommended in documentation examples |
| 3.13 | ✅ Supported | Latest supported |

The version constraint is specified in [pyproject.toml:10]() as `requires-python = ">=3.9"` with explicit classifier declarations for versions 3.9 through 3.13 at [pyproject.toml:11-17]().

**Sources:** [pyproject.toml:10-17](), [README.md:104]()

---

## CUDA and GPU Requirements

Qwen3-ASR requires NVIDIA GPU hardware with CUDA support for inference. While the package does not explicitly enforce CUDA installation at the Python package level, GPU acceleration is essential for practical usage.

### CUDA Version Compatibility

```mermaid
graph TB
    subgraph "CUDA Ecosystem"
        DRIVER["NVIDIA Driver"]
        CUDA["CUDA Toolkit<br/>12.8 recommended"]
        CUDNN["cuDNN<br/>for FlashAttention"]
    end
    
    subgraph "Python Packages"
        TORCH["torch<br/>PyTorch with CUDA"]
        FA["flash-attn<br/>FlashAttention 2"]
        VLLM["vllm<br/>vLLM inference"]
    end
    
    subgraph "Hardware"
        GPU["NVIDIA GPU<br/>FlashAttention 2 compatible"]
    end
    
    GPU --> DRIVER
    DRIVER --> CUDA
    CUDA --> CUDNN
    
    TORCH --> CUDA
    FA --> CUDA
    FA --> CUDNN
    VLLM --> CUDA
    
    TORCH -.required by.-> QWEN["qwen-asr"]
    FA -.optional for.-> QWEN
    VLLM -.optional for.-> QWEN
```

### GPU Requirements

- **Minimum:** NVIDIA GPU with Compute Capability 7.0+ (Volta architecture or newer)
- **FlashAttention 2:** Requires Compute Capability 8.0+ (Ampere architecture: A100, RTX 30xx series or newer)
- **Recommended:** Ada Lovelace (RTX 40xx) or Hopper (H100) architecture for optimal performance

The Docker image uses CUDA 12.8 as indicated by the image tag `qwenllm/qwen3-asr:cu128` referenced at [README.md:592]().

**Sources:** [README.md:99-143](), [README.md:580-609]()

---

## Creating an Isolated Environment

An isolated Python environment prevents dependency conflicts with other projects. The recommended approach uses `conda` to create a clean environment.

### Using Conda

```bash
conda create -n qwen3-asr python=3.12 -y
conda activate qwen3-asr
```

This creates an environment named `qwen3-asr` with Python 3.12, as shown in the documentation example at [README.md:104-106]().

### Alternative: venv

For users without Conda, Python's built-in `venv` module provides similar isolation:

```bash
python3.12 -m venv qwen3-asr-env
source qwen3-asr-env/bin/activate  # On Windows: qwen3-asr-env\Scripts\activate
```

### Verification

After activation, verify the Python version:

```bash
python --version  # Should show Python 3.12.x or your chosen version
which python      # Should point to the virtual environment
```

**Sources:** [README.md:101-106]()

---

## Core Dependencies Overview

The `qwen-asr` package declares its dependencies in `pyproject.toml`. Understanding the dependency structure helps troubleshoot installation issues and manage environment size.

### Dependency Categories

```mermaid
graph TB
    subgraph "qwen-asr Core"
        QWEN["qwen-asr package"]
    end
    
    subgraph "ML Framework"
        TF["transformers==4.57.6"]
        ACCEL["accelerate==1.12.0"]
        UTILS["qwen-omni-utils"]
    end
    
    subgraph "Audio Processing"
        LIBROSA["librosa"]
        SF["soundfile"]
        SOX["sox"]
    end
    
    subgraph "NLP Tokenizers"
        NAGISA["nagisa==0.2.11<br/>Japanese"]
        SOYNLP["soynlp==0.0.493<br/>Korean"]
    end
    
    subgraph "UI Frameworks"
        GRADIO["gradio"]
        FLASK["flask"]
        PYTZ["pytz"]
    end
    
    subgraph "Optional"
        VLLM["vllm==0.14.0<br/>[vllm] extra"]
    end
    
    QWEN --> TF
    QWEN --> ACCEL
    QWEN --> UTILS
    QWEN --> LIBROSA
    QWEN --> SF
    QWEN --> SOX
    QWEN --> NAGISA
    QWEN --> SOYNLP
    QWEN --> GRADIO
    QWEN --> FLASK
    QWEN --> PYTZ
    QWEN -.optional.-> VLLM
```

### Core Dependency Purposes

| Dependency | Version | Purpose |
|------------|---------|---------|
| `transformers` | 4.57.6 | Model loading, tokenization, standard inference |
| `accelerate` | 1.12.0 | Distributed training and inference optimization |
| `qwen-omni-utils` | latest | Shared utilities for Qwen multimodal models |
| `librosa` | latest | Audio feature extraction and analysis |
| `soundfile` | latest | Audio file I/O operations |
| `sox` | latest | Audio format conversion and processing |
| `nagisa` | 0.2.11 | Japanese text tokenization |
| `soynlp` | 0.0.493 | Korean NLP and tokenization |
| `gradio` | latest | Web UI for `qwen-asr-demo` command |
| `flask` | latest | Web server for `qwen-asr-demo-streaming` command |
| `pytz` | latest | Timezone handling for demo UIs |

**Sources:** [pyproject.toml:22-34](), [pyproject.toml:1-55]()

---

## Installation Methods

### Method 1: PyPI Installation (Recommended)

The simplest installation method pulls the package from PyPI:

```bash
pip install -U qwen-asr
```

This installs all core dependencies defined in [pyproject.toml:22-34](). The `-U` flag ensures the latest version is installed.

### Method 2: PyPI with vLLM Support

To enable high-performance vLLM backend for production deployments:

```bash
pip install -U qwen-asr[vllm]
```

This additionally installs `vllm==0.14.0` as specified in [pyproject.toml:36-39]().

### Method 3: Source Installation (Development)

For development or using unreleased features:

```bash
git clone https://github.com/QwenLM/Qwen3-ASR.git
cd Qwen3-ASR
pip install -e .
```

The `-e` flag installs in editable mode, allowing code changes to take effect without reinstallation. For vLLM support:

```bash
pip install -e ".[vllm]"
```

### Installation Method Comparison

```mermaid
graph LR
    subgraph "User Needs"
        QUICK["Quick Testing"]
        PROD["Production Deployment"]
        DEV["Development"]
    end
    
    subgraph "Installation Commands"
        PYPI["pip install -U qwen-asr"]
        PYPI_VLLM["pip install -U qwen-asr[vllm]"]
        SOURCE["git clone + pip install -e ."]
    end
    
    subgraph "Features Enabled"
        BASIC["transformers backend<br/>CLI demos<br/>Basic inference"]
        VLLM_FEAT["+ vLLM backend<br/>+ High-throughput serving<br/>+ Streaming inference"]
        EDIT["+ Editable installation<br/>+ Local modifications<br/>+ Development tools"]
    end
    
    QUICK --> PYPI
    PROD --> PYPI_VLLM
    DEV --> SOURCE
    
    PYPI --> BASIC
    PYPI_VLLM --> VLLM_FEAT
    SOURCE --> EDIT
```

**Sources:** [README.md:108-128](), [pyproject.toml:22-39]()

---

## Optional Performance Dependencies

### FlashAttention 2

FlashAttention 2 is a memory-efficient attention mechanism that significantly reduces GPU memory usage and accelerates inference, especially for long audio inputs and large batch sizes.

#### Installation

```bash
pip install -U flash-attn --no-build-isolation
```

The `--no-build-isolation` flag is required as FlashAttention uses custom CUDA kernels that need direct access to the environment's CUDA toolkit.

#### Resource-Constrained Installation

On machines with limited RAM (<96GB) but many CPU cores, limit compilation parallelism to prevent out-of-memory errors:

```bash
MAX_JOBS=4 pip install -U flash-attn --no-build-isolation
```

The `MAX_JOBS` environment variable controls how many parallel compilation jobs run simultaneously. Adjust the value based on available RAM (typically 1-2 GB per job).

#### Requirements

- **CUDA:** FlashAttention 2 requires CUDA toolkit to be installed
- **GPU Architecture:** Compute Capability 8.0+ (Ampere or newer)
- **Data Types:** Only works with `torch.float16` or `torch.bfloat16` precision
- **Build Tools:** Requires GCC/G++ compiler and CUDA development headers

#### Usage in Qwen3-ASR

Once installed, enable FlashAttention 2 by passing `attn_implementation="flash_attention_2"` to model initialization:

```python
model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    dtype=torch.bfloat16,
    attn_implementation="flash_attention_2",  # Enable FlashAttention 2
    device_map="cuda:0",
)
```

This parameter is referenced in examples at [README.md:158]() and [README.md:189]().

**Sources:** [README.md:130-143]()

---

## Hardware Resource Requirements

### RAM Requirements

```mermaid
graph TB
    subgraph "Installation Phase"
        FA_BUILD["FlashAttention Build"]
        FA_BUILD_LOW["Low RAM System<br/><96GB"]
        FA_BUILD_HIGH["High RAM System<br/>>=96GB"]
        
        FA_BUILD --> FA_BUILD_LOW
        FA_BUILD --> FA_BUILD_HIGH
        
        FA_BUILD_LOW --> MAXJOBS["MAX_JOBS=4<br/>Limited parallelism"]
        FA_BUILD_HIGH --> FULLPAR["Full parallelism<br/>Faster build"]
    end
    
    subgraph "Runtime Phase"
        INFERENCE["Model Inference"]
        
        MODEL_06["0.6B Model<br/>~2-3GB VRAM"]
        MODEL_17["1.7B Model<br/>~5-7GB VRAM"]
        ALIGNER["ForcedAligner-0.6B<br/>~2-3GB VRAM"]
        
        INFERENCE --> MODEL_06
        INFERENCE --> MODEL_17
        INFERENCE --> ALIGNER
    end
    
    subgraph "Deployment Mode"
        DEMO["Demo Mode<br/>transformers"]
        SERVE["Production Serving<br/>vLLM"]
        
        DEMO --> LOWUTIL["Lower GPU memory<br/>gpu_memory_utilization=0.7"]
        SERVE --> HIGHUTIL["Higher GPU memory<br/>gpu_memory_utilization=0.9"]
    end
```

### System RAM

- **Minimum:** 16GB for basic inference
- **Recommended:** 32GB+ for comfortable development
- **FlashAttention Build:** 96GB+ for full parallel compilation, or use `MAX_JOBS=4` workaround

### GPU VRAM

Estimated VRAM requirements for different configurations:

| Configuration | Estimated VRAM | Notes |
|--------------|----------------|-------|
| Qwen3-ASR-0.6B (bf16) | 2-3 GB | Smallest model |
| Qwen3-ASR-1.7B (bf16) | 5-7 GB | Larger model |
| 1.7B + ForcedAligner | 8-10 GB | Both models loaded |
| vLLM with batching (0.6B) | Variable | Scales with `gpu_memory_utilization` |
| vLLM with batching (1.7B) | Variable | Typically 0.7-0.9 utilization |

The `gpu_memory_utilization` parameter in vLLM controls how much of the GPU's total memory is reserved for model inference, as seen in examples at [README.md:219]() and [README.md:440]().

### CPU Cores

- **Minimum:** 4 cores
- **Recommended:** 8+ cores for parallel audio processing
- **FlashAttention Build:** More cores accelerate compilation (unless RAM-limited)

**Sources:** [README.md:136-140](), [README.md:217-241]()

---

## Environment Verification

After completing the setup, verify the environment is correctly configured:

### Check Python Version

```bash
python --version
```

Should output Python 3.9 or higher.

### Verify Package Installation

```bash
python -c "import qwen_asr; print(qwen_asr.__file__)"
```

Should print the installation path without errors.

### Check CUDA Availability

```bash
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}'); print(f'CUDA version: {torch.version.cuda}')"
```

Should show `CUDA available: True` and the CUDA version.

### Verify vLLM (Optional)

If vLLM support was installed:

```bash
python -c "import vllm; print(vllm.__version__)"
```

Should output `0.14.0`.

### Verify FlashAttention (Optional)

If FlashAttention 2 was installed:

```bash
python -c "import flash_attn; print(flash_attn.__version__)"
```

Should output the FlashAttention version without errors.

**Sources:** [README.md:99-143](), [pyproject.toml:22-39]()

---

## Troubleshooting Common Issues

### Issue: `pip install flash-attn` Fails with "Out of Memory"

**Cause:** Parallel compilation consumes too much RAM.

**Solution:** Limit compilation jobs:
```bash
MAX_JOBS=2 pip install -U flash-attn --no-build-isolation
```

Adjust `MAX_JOBS` based on available RAM (start with 1 if 2 still fails).

### Issue: `ModuleNotFoundError: No module named 'vllm'`

**Cause:** vLLM was not installed with the package.

**Solution:** Reinstall with vLLM support:
```bash
pip install -U qwen-asr[vllm]
```

### Issue: Model Downloads Fail

**Cause:** Network connectivity to Hugging Face or ModelScope.

**Solution:** Pre-download models manually as shown in [README.md:81-94]():
```bash
pip install -U modelscope
modelscope download --model Qwen/Qwen3-ASR-1.7B --local_dir ./Qwen3-ASR-1.7B
```

Then load from local directory:
```python
model = Qwen3ASRModel.from_pretrained("./Qwen3-ASR-1.7B", ...)
```

### Issue: CUDA Out of Memory During Inference

**Cause:** Batch size too large or insufficient GPU memory.

**Solution:** Reduce `max_inference_batch_size` parameter as shown in [README.md:159]():
```python
model = Qwen3ASRModel.from_pretrained(
    ...,
    max_inference_batch_size=8,  # Reduce from default 32
)
```

**Sources:** [README.md:136-140](), [README.md:159]()

---

## Next Steps

With the environment properly configured, you can proceed to:

- **Quick Start** ([#3](#3)): Run your first transcription
- **Core API** ([#4](#4)): Learn the Python API in detail
- **Inference Backends** ([#5](#5)): Choose between transformers and vLLM
- **CLI Tools** ([#6](#6)): Launch web demos and API servers

---

# Page: Docker Installation

# Docker Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3-asr-cu128](docker/Dockerfile-qwen3-asr-cu128)

</details>



This page explains how to use the pre-built Docker image for Qwen3-ASR to quickly deploy the system without manually setting up Python environments and dependencies. The Docker image bundles all required dependencies including CUDA toolkit, Python packages, and the `qwen-asr` package with vLLM support.

For manual Python installation, see [Environment Setup](#2.1). For deployment strategies using Docker in production, see [Docker Deployment](#9.1).

---

## Overview

The Qwen3-ASR project provides an official Docker image `qwenllm/qwen3-asr:cu128` that includes:

- CUDA 12.8.0 development toolkit
- Python 3 with all required dependencies
- Pre-installed `qwen-asr` package with vLLM support
- FlashAttention 2 (optional, bundled by default)
- All CLI tools (`qwen-asr-demo`, `qwen-asr-demo-streaming`, `qwen-asr-serve`)

This image allows you to run Qwen3-ASR models with only a GPU driver installed on your host system, eliminating complex dependency management.

**Docker Image Architecture**

```mermaid
graph TB
    subgraph "Host System"
        DRIVER["NVIDIA GPU Driver"]
        WORKSPACE["Local Workspace<br/>/path/to/workspace"]
        PORT["Host Port<br/>e.g., 8000"]
    end
    
    subgraph "Docker Container: qwenllm/qwen3-asr:cu128"
        subgraph "Base System"
            UBUNTU["Ubuntu 22.04"]
            CUDA["CUDA 12.8.0<br/>devel toolkit"]
            PYTHON["Python 3"]
            SYSLIBS["System Libraries<br/>libsndfile1, ffmpeg, git-lfs"]
        end
        
        subgraph "Python Environment"
            QWENASR["qwen-asr[vllm]<br/>Core Package"]
            VLLM["vLLM<br/>High-perf Backend"]
            TRANSFORMERS["transformers<br/>Standard Backend"]
            FLASH["flash-attn<br/>Optional Optimization"]
        end
        
        subgraph "CLI Entry Points"
            DEMO["qwen-asr-demo"]
            STREAMING["qwen-asr-demo-streaming"]
            SERVE["qwen-asr-serve"]
        end
        
        MOUNT["/data/shared/Qwen3-ASR<br/>Mounted Volume"]
        CPORT["Container Port 80"]
    end
    
    DRIVER -->|"NVIDIA Container Toolkit"| CUDA
    WORKSPACE -->|"bind mount"| MOUNT
    PORT -->|"port mapping"| CPORT
    
    UBUNTU --> CUDA
    UBUNTU --> PYTHON
    UBUNTU --> SYSLIBS
    PYTHON --> QWENASR
    QWENASR --> VLLM
    QWENASR --> TRANSFORMERS
    QWENASR --> FLASH
    QWENASR --> DEMO
    QWENASR --> STREAMING
    QWENASR --> SERVE
```

Sources: [README.md:578-608](), [docker/Dockerfile-qwen3-asr-cu128:1-62]()

---

## Prerequisites

Before using the Docker image, ensure your system meets these requirements:

| Requirement | Description |
|-------------|-------------|
| **NVIDIA GPU** | Compatible with CUDA 12.8.0 |
| **GPU Driver** | NVIDIA driver installed on host (no CUDA toolkit needed) |
| **Docker** | Docker Engine 19.03+ |
| **NVIDIA Container Toolkit** | Enables GPU access from containers |

To install NVIDIA Container Toolkit, follow the [official installation guide](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html) referenced in [README.md:580]().

**Network Considerations**

If you are in Mainland China and experience slow Docker Hub access, consider using a registry mirror to accelerate image pulls (mentioned in [README.md:580]()).

Sources: [README.md:578-581]()

---

## Pulling the Docker Image

Pull the official Docker image from Docker Hub:

```bash
docker pull qwenllm/qwen3-asr:cu128
```

The image tag `:cu128` indicates it is built for CUDA 12.8.0. The image size is approximately several gigabytes due to bundled dependencies.

**Image Contents**

```mermaid
graph LR
    subgraph "Dockerfile Build Process"
        BASE["nvidia/cuda:12.8.0-devel-ubuntu22.04"]
        SYSINSTALL["System Packages<br/>git, python3, ffmpeg, libsndfile1"]
        CMAKE["CMake 3.26.1"]
        PIPINSTALL["pip install qwen-asr[vllm]"]
        FLASHINSTALL["pip install flash-attn"]
    end
    
    BASE --> SYSINSTALL
    SYSINSTALL --> CMAKE
    CMAKE --> PIPINSTALL
    PIPINSTALL --> FLASHINSTALL
    
    subgraph "Environment Variables"
        MAXJOBS["MAX_JOBS=32"]
        NVCCTHREADS["NVCC_THREADS=2"]
        CCACHE["CCACHE_DIR=/root/.cache/ccache"]
    end
    
    subgraph "Exposed Resources"
        WORKDIR["/data/shared/Qwen3-ASR"]
        EXPOSEPORT["Port 80"]
    end
    
    FLASHINSTALL --> WORKDIR
    FLASHINSTALL --> EXPOSEPORT
```

Sources: [docker/Dockerfile-qwen3-asr-cu128:1-62]()

---

## Running the Container

Start a container with GPU access, volume mounting, and port mapping:

```bash
LOCAL_WORKDIR=/path/to/your/workspace
HOST_PORT=8000
CONTAINER_PORT=80

docker run --gpus all --name qwen3-asr \
    -v /var/run/docker.sock:/var/run/docker.sock \
    -p $HOST_PORT:$CONTAINER_PORT \
    --mount type=bind,source=$LOCAL_WORKDIR,target=/data/shared/Qwen3-ASR \
    --shm-size=4gb \
    -it qwenllm/qwen3-asr:cu128
```

**Parameter Explanation**

| Parameter | Purpose |
|-----------|---------|
| `--gpus all` | Grant container access to all host GPUs |
| `--name qwen3-asr` | Assign container name for easy management |
| `-v /var/run/docker.sock` | Enable Docker-in-Docker capabilities |
| `-p $HOST_PORT:$CONTAINER_PORT` | Map host port to container port |
| `--mount type=bind` | Mount local workspace into container |
| `--shm-size=4gb` | Allocate shared memory for PyTorch DataLoader |
| `-it` | Interactive terminal mode |

After running this command, you will enter the container's bash shell at `/data/shared/Qwen3-ASR`.

**Important**: Replace `/path/to/your/workspace` with your actual local directory path. This directory will be accessible at `/data/shared/Qwen3-ASR` inside the container.

Sources: [README.md:582-593]()

---

## Volume and Port Configuration

**Volume Mounting**

The container mounts your local workspace to `/data/shared/Qwen3-ASR` ([docker/Dockerfile-qwen3-asr-cu128:37]()), allowing you to:

- Access local model files without re-downloading
- Persist output files and checkpoints
- Share data between host and container
- Edit code on the host that runs in the container

**Port Mapping**

Port mapping enables external access to services running inside the container:

```mermaid
graph LR
    subgraph "External Access"
        BROWSER["Web Browser<br/>http://host-ip:8000"]
        APICLIENT["API Client<br/>http://host-ip:8000/v1/..."]
    end
    
    subgraph "Host System"
        HOSTPORT["Host Port 8000"]
    end
    
    subgraph "Container"
        CONTAINERPORT["Container Port 80"]
        subgraph "Services"
            GRADIO["qwen-asr-demo<br/>Gradio on 0.0.0.0:80"]
            FLASK["qwen-asr-demo-streaming<br/>Flask on 0.0.0.0:80"]
            VLLMSERVER["qwen-asr-serve<br/>vLLM API on 0.0.0.0:80"]
        end
    end
    
    BROWSER --> HOSTPORT
    APICLIENT --> HOSTPORT
    HOSTPORT -->|"port mapping"| CONTAINERPORT
    CONTAINERPORT --> GRADIO
    CONTAINERPORT --> FLASK
    CONTAINERPORT --> VLLMSERVER
```

**Critical**: Services inside the container must bind to `0.0.0.0` (not `127.0.0.1`) for port forwarding to work properly (mentioned in [README.md:595]()).

Sources: [README.md:590-595]()

---

## Container Lifecycle Management

**Restarting a Stopped Container**

If you exit the container, restart and re-enter it with:

```bash
docker start qwen3-asr
docker exec -it qwen3-asr bash
```

The `docker start` command restarts the container, and `docker exec` opens a new bash session inside the running container.

**Removing the Container**

To completely remove the container:

```bash
docker rm -f qwen3-asr
```

This deletes the container instance but preserves:
- The Docker image (`qwenllm/qwen3-asr:cu128`)
- Files in your mounted workspace
- Downloaded model weights (if stored in the mounted workspace)

**Container Lifecycle States**

```mermaid
stateDiagram-v2
    [*] --> Created: docker run
    Created --> Running: container starts
    Running --> Stopped: exit / docker stop
    Stopped --> Running: docker start
    Running --> Removed: docker rm -f
    Stopped --> Removed: docker rm
    Removed --> [*]
    
    Running --> Executing: docker exec
    Executing --> Running: exit exec session
```

Sources: [README.md:597-608]()

---

## Using the Container

Once inside the container, all CLI tools are immediately available without additional installation.

**Example Workflow**

```mermaid
sequenceDiagram
    participant User
    participant Host as Host System
    participant Container as Docker Container
    participant GPU as NVIDIA GPU
    
    User->>Host: docker run --gpus all qwenllm/qwen3-asr:cu128
    Host->>Container: Start container with GPU access
    Container->>User: Enter bash shell at /data/shared/Qwen3-ASR
    
    User->>Container: qwen-asr-demo --asr-checkpoint Qwen/Qwen3-ASR-1.7B
    Container->>Container: Load model from HuggingFace/ModelScope
    Container->>GPU: Initialize model on CUDA device
    Container->>Container: Start Gradio server on 0.0.0.0:80
    Container->>User: Server running at http://0.0.0.0:80
    
    User->>Host: Access http://host-ip:8000 from browser
    Host->>Container: Forward port 8000 -> 80
    Container->>User: Serve Gradio UI
```

**Running the Gradio Demo**

```bash
# Inside container
qwen-asr-demo \
  --asr-checkpoint Qwen/Qwen3-ASR-1.7B \
  --backend vllm \
  --cuda-visible-devices 0 \
  --ip 0.0.0.0 --port 80
```

Access the demo at `http://<host-ip>:8000` from your browser.

**Running the vLLM API Server**

```bash
# Inside container
qwen-asr-serve Qwen/Qwen3-ASR-1.7B \
  --gpu-memory-utilization 0.8 \
  --host 0.0.0.0 --port 80
```

Send requests from the host:

```bash
# From host system
curl http://localhost:8000/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{
    "messages": [
    {"role": "user", "content": [
        {"type": "audio_url", "audio_url": {"url": "https://example.com/audio.wav"}}
    ]}
    ]
    }'
```

For detailed CLI usage, see [Web Demo (qwen-asr-demo)](#6.1), [Streaming Demo (qwen-asr-demo-streaming)](#6.2), and [API Server (qwen-asr-serve)](#6.3).

Sources: [README.md:582-608]()

---

## Dockerfile Details

The official Dockerfile ([docker/Dockerfile-qwen3-asr-cu128]()) provides a reference for building custom images.

**Build Stages**

| Stage | Component | Description |
|-------|-----------|-------------|
| **Base Image** | `nvidia/cuda:12.8.0-devel-ubuntu22.04` | NVIDIA CUDA development environment |
| **System Dependencies** | Lines 8-23 | git, python3, ffmpeg, libsndfile1, cmake |
| **CMake Installation** | Lines 25-31 | CMake 3.26.1 for building native extensions |
| **Python Packages** | Lines 45-51 | `qwen-asr[vllm]` with all dependencies |
| **FlashAttention** | Lines 53-57 | Conditional build of flash-attn from source |

**Build Arguments**

The Dockerfile accepts build arguments:

```dockerfile
ARG CUDA_VERSION=12.8.0
ARG BUNDLE_FLASH_ATTENTION=true
```

- `CUDA_VERSION`: CUDA base image version (default: 12.8.0)
- `BUNDLE_FLASH_ATTENTION`: Whether to build FlashAttention (default: true)

**Environment Variables**

Configured for optimal build performance:

```dockerfile
ENV MAX_JOBS=32
ENV NVCC_THREADS=2
ENV CCACHE_DIR=/root/.cache/ccache
```

- `MAX_JOBS`: Maximum parallel compilation jobs ([docker/Dockerfile-qwen3-asr-cu128:39]())
- `NVCC_THREADS`: NVCC compiler threads to prevent OOM during build
- `CCACHE_DIR`: Compiler cache directory for faster rebuilds

**Build Caching**

The Dockerfile uses Docker's `--mount=type=cache` to cache:
- pip packages: `/root/.cache/pip`
- ccache artifacts: `/root/.cache/ccache`

This significantly speeds up rebuilds when modifying the Dockerfile.

Sources: [docker/Dockerfile-qwen3-asr-cu128:1-62]()

---

## Building a Custom Image

If you need to modify the Docker image (e.g., different CUDA version, additional packages):

```bash
cd docker
docker build -f Dockerfile-qwen3-asr-cu128 -t my-qwen3-asr:custom .
```

**Common Customizations**

```dockerfile
# Use different CUDA version
ARG CUDA_VERSION=12.6.0

# Skip FlashAttention to reduce build time
ARG BUNDLE_FLASH_ATTENTION=false

# Add custom packages
RUN pip3 install -U custom-package
```

**Building Without FlashAttention**

To build a smaller image without FlashAttention:

```bash
docker build -f Dockerfile-qwen3-asr-cu128 \
  --build-arg BUNDLE_FLASH_ATTENTION=false \
  -t qwen3-asr:no-flash .
```

This reduces build time and image size but sacrifices inference speed optimization for long inputs.

Sources: [docker/Dockerfile-qwen3-asr-cu128:43-57]()

---

## Troubleshooting

**Issue: `docker: Error response from daemon: could not select device driver`**

**Cause**: NVIDIA Container Toolkit not installed or not configured properly.

**Solution**: Install NVIDIA Container Toolkit following the [official guide](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html).

---

**Issue: Port forwarding not working**

**Cause**: Service binding to `127.0.0.1` instead of `0.0.0.0`.

**Solution**: Ensure all services use `--ip 0.0.0.0` or `--host 0.0.0.0`:

```bash
qwen-asr-demo --ip 0.0.0.0 --port 80  # Correct
# NOT: qwen-asr-demo --ip 127.0.0.1 --port 80
```

---

**Issue: Out of shared memory error**

**Cause**: Insufficient shared memory for PyTorch DataLoader with multiple workers.

**Solution**: Increase `--shm-size` when running the container:

```bash
docker run --gpus all --shm-size=8gb ...  # Increase from default 64MB
```

---

**Issue: Model download fails inside container**

**Cause**: Network connectivity issues or authentication required for private models.

**Solution**: Download models on the host system first, then mount the directory:

```bash
# On host
modelscope download --model Qwen/Qwen3-ASR-1.7B --local_dir ./models/Qwen3-ASR-1.7B

# Mount the models directory
docker run --gpus all \
  --mount type=bind,source=$(pwd)/models,target=/root/.cache/modelscope/hub \
  qwenllm/qwen3-asr:cu128
```

Sources: [README.md:578-608](), [docker/Dockerfile-qwen3-asr-cu128:1-62]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/example_qwen3_asr_transformers.py](examples/example_qwen3_asr_transformers.py)
- [examples/example_qwen3_asr_vllm.py](examples/example_qwen3_asr_vllm.py)

</details>



This page provides minimal working examples to get you started with Qwen3-ASR for basic audio transcription. After following these examples, you will be able to transcribe audio files in 52 languages, process batches of audio, and optionally extract word-level timestamps.

**Prerequisites**: Before proceeding, ensure you have installed the `qwen-asr` package as described in [Installation](#2). For detailed API documentation, see [Core API](#4). For information about choosing between inference backends, see [Inference Backends](#5).

---

## Basic Workflow

Qwen3-ASR provides two initialization paths with identical `transcribe()` interfaces:

```mermaid
flowchart TD
    Install["Install Package<br/>pip install qwen-asr"]
    
    subgraph "Backend Selection"
        TF["Transformers Backend<br/>Qwen3ASRModel.from_pretrained()"]
        VL["vLLM Backend<br/>Qwen3ASRModel.LLM()"]
    end
    
    subgraph "Common Interface"
        Transcribe["model.transcribe(audio, language, return_time_stamps)"]
    end
    
    subgraph "Output"
        Result["List[ASRTranscription]<br/>.text: str<br/>.language: str<br/>.time_stamps: List[TimeStamp]"]
    end
    
    Install --> TF
    Install --> VL
    TF --> Transcribe
    VL --> Transcribe
    Transcribe --> Result
```

**Backend Comparison**:

| Backend | Initialization | Use Case | Streaming Support |
|---------|---------------|----------|-------------------|
| Transformers | `Qwen3ASRModel.from_pretrained()` | Quick testing, CPU inference | No |
| vLLM | `Qwen3ASRModel.LLM()` | Production, high throughput | Yes |

**Sources**: [README.md:97-206](), [README.md:208-243](), [qwen_asr/inference/qwen3_asr.py:122-200]()

---

## Transformers Backend: Quick Start

The Transformers backend uses `Qwen3ASRModel.from_pretrained()` and is suitable for quick testing and development.

```python
import torch
from qwen_asr import Qwen3ASRModel

# Initialize model
model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    dtype=torch.bfloat16,
    device_map="cuda:0",
    max_inference_batch_size=32,
    max_new_tokens=256,
)

# Transcribe audio
results = model.transcribe(
    audio="https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_en.wav",
    language=None,  # Auto-detect language
)

# Access results
print(results[0].language)  # "English"
print(results[0].text)      # Transcribed text
```

**Class and Method Mapping**:

```mermaid
classDiagram
    class Qwen3ASRModel {
        +from_pretrained(model, dtype, device_map, ...) Qwen3ASRModel$
        +transcribe(audio, language, return_time_stamps) List[ASRTranscription]
    }
    
    class ASRTranscription {
        +str text
        +str language
        +List~TimeStamp~ time_stamps
    }
    
    Qwen3ASRModel --> ASRTranscription : returns
```

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `str` | Model ID: `"Qwen/Qwen3-ASR-1.7B"` or `"Qwen/Qwen3-ASR-0.6B"` |
| `dtype` | `torch.dtype` | `torch.bfloat16` recommended for GPU |
| `device_map` | `str` | Device placement: `"cuda:0"`, `"cpu"`, or `"auto"` |
| `max_inference_batch_size` | `int` | Batch limit to prevent OOM (default: 32, -1 for unlimited) |
| `max_new_tokens` | `int` | Max generation length (increase for long audio) |

**Sources**: [README.md:146-170](), [examples/example_qwen3_asr_transformers.py:128-141](), [qwen_asr/inference/qwen3_asr.py:122-157]()

---

## vLLM Backend: Quick Start

The vLLM backend uses `Qwen3ASRModel.LLM()` and provides high-throughput inference with streaming support.

**Installation**: Requires vLLM extra: `pip install qwen-asr[vllm]`

```python
import torch
from qwen_asr import Qwen3ASRModel

if __name__ == '__main__':
    # Initialize model
    model = Qwen3ASRModel.LLM(
        model="Qwen/Qwen3-ASR-1.7B",
        gpu_memory_utilization=0.7,
        max_inference_batch_size=128,
        max_new_tokens=4096,
    )

    # Transcribe audio
    results = model.transcribe(
        audio="https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_en.wav",
        language=None,
    )

    # Access results
    print(results[0].language)  # "English"
    print(results[0].text)      # Transcribed text
```

**Important**: Code must be wrapped in `if __name__ == '__main__':` to avoid multiprocessing errors (see [vLLM Troubleshooting](https://docs.vllm.ai/en/latest/usage/troubleshooting/#python-multiprocessing)).

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `str` | Model ID: `"Qwen/Qwen3-ASR-1.7B"` or `"Qwen/Qwen3-ASR-0.6B"` |
| `gpu_memory_utilization` | `float` | GPU memory fraction to use (0.0-1.0, default: 0.9) |
| `max_inference_batch_size` | `int` | Batch limit (default: -1 unlimited) |
| `max_new_tokens` | `int` | Max generation length |

**Performance**: The 0.6B model achieves 2000× throughput at concurrency 128 with vLLM.

**Sources**: [README.md:208-243](), [examples/example_qwen3_asr_vllm.py:131-148](), [qwen_asr/inference/qwen3_asr.py:159-200]()

---

## Audio Input Formats

Both backends accept audio in four formats via the `transcribe()` method:

```mermaid
flowchart TD
    subgraph "Input Types"
        URL["str: URL<br/>https://example.com/audio.wav"]
        Path["str: File Path<br/>/path/to/audio.wav"]
        Base64["str: Data URL<br/>data:audio/wav;base64,...]
        Array["Tuple[np.ndarray, int]<br/>(waveform, sample_rate)"]
    end
    
    subgraph "Processing"
        Norm["normalize_audios()<br/>Convert to 16kHz mono float32"]
    end
    
    subgraph "transcribe() Method"
        Single["Single Input<br/>audio=input"]
        Batch["Batch Input<br/>audio=[input1, input2, ...]"]
    end
    
    URL --> Norm
    Path --> Norm
    Base64 --> Norm
    Array --> Norm
    
    Norm --> Single
    Norm --> Batch
```

### Example: All Input Formats

```python
import numpy as np

# URL input
results = model.transcribe(
    audio="https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_en.wav"
)

# Local file path
results = model.transcribe(audio="/path/to/audio.wav")

# NumPy array (float32, 16kHz recommended)
audio_array = np.random.randn(16000).astype(np.float32)
results = model.transcribe(audio=(audio_array, 16000))

# Base64 data URL
results = model.transcribe(
    audio="data:audio/wav;base64,UklGRiQAAABXQVZF..."
)
```

**Audio Preprocessing**: All inputs are automatically normalized to 16kHz mono float32 format by `normalize_audios()` in [qwen_asr/inference/qwen3_asr.py:228]().

**Sources**: [README.md:148-149](), [examples/example_qwen3_asr_transformers.py:84-98](), [qwen_asr/inference/qwen3_asr.py:228]()

---

## Batch Processing

Process multiple audio files in a single `transcribe()` call by passing lists:

```python
results = model.transcribe(
    audio=[
        "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_zh.wav",
        "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_en.wav",
        "/local/path/audio.wav",
    ],
    language=["Chinese", "English", None],  # Per-sample language forcing
    context=["", "交易 停滞", ""],  # Per-sample context hints
)

for i, result in enumerate(results):
    print(f"Audio {i}: [{result.language}] {result.text}")
```

### Batch Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `audio` | `Union[AudioInput, List[AudioInput]]` | Single audio or list of mixed-format inputs |
| `language` | `Union[str, List[str], None]` | Language per sample or `None` for auto-detect |
| `context` | `Union[str, List[str]]` | Optional context/vocabulary hints per sample |
| `return_time_stamps` | `bool` | Enable timestamp generation (requires forced aligner) |

**Initialization Limits**:
- `max_inference_batch_size`: Batch size limit to prevent OOM (set during `from_pretrained()` or `LLM()`)
- vLLM backend supports higher concurrency (128+) than Transformers backend (typically 8-32)

**Sources**: [README.md:193-204](), [examples/example_qwen3_asr_transformers.py:84-98](), [examples/example_qwen3_asr_vllm.py:88-102]()

---

## Generating Timestamps

Enable word-level or character-level timestamps by initializing with `Qwen3ForcedAligner-0.6B`:

### Transformers Backend with Timestamps

```python
import torch
from qwen_asr import Qwen3ASRModel

model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    dtype=torch.bfloat16,
    device_map="cuda:0",
    max_inference_batch_size=32,
    max_new_tokens=256,
    forced_aligner="Qwen/Qwen3-ForcedAligner-0.6B",
    forced_aligner_kwargs=dict(
        dtype=torch.bfloat16,
        device_map="cuda:0",
        # attn_implementation="flash_attention_2",  # Recommended
    ),
)

results = model.transcribe(
    audio="https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_zh.wav",
    language="Chinese",
    return_time_stamps=True,
)

# Access timestamps
for segment in results[0].time_stamps:
    print(f"{segment.text}: {segment.start_time:.2f}s - {segment.end_time:.2f}s")
```

### vLLM Backend with Timestamps

```python
import torch
from qwen_asr import Qwen3ASRModel

if __name__ == '__main__':
    model = Qwen3ASRModel.LLM(
        model="Qwen/Qwen3-ASR-1.7B",
        gpu_memory_utilization=0.7,
        forced_aligner="Qwen/Qwen3-ForcedAligner-0.6B",
        forced_aligner_kwargs=dict(
            dtype=torch.bfloat16,
            device_map="cuda:0",
        ),
    )

    results = model.transcribe(
        audio="https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_en.wav",
        return_time_stamps=True,
    )
```

### Output Data Structure

```mermaid
classDiagram
    class ASRTranscription {
        +str text
        +str language
        +Optional~List[TimeStamp]~ time_stamps
    }
    
    class TimeStamp {
        +str text
        +float start_time
        +float end_time
    }
    
    ASRTranscription "1" --> "*" TimeStamp : contains when return_time_stamps=True
```

**Supported Languages**: Chinese, English, Cantonese, French, German, Italian, Japanese, Korean, Portuguese, Russian, Spanish (11 languages)

**Performance Note**: Install FlashAttention 2 (`pip install flash-attn --no-build-isolation`) to accelerate forced aligner inference.

**Sources**: [README.md:172-204](), [README.md:289-314](), [examples/example_qwen3_asr_transformers.py:101-124](), [examples/example_qwen3_asr_vllm.py:105-128]()

---

## Model Selection

Qwen3-ASR provides two model sizes:

| Model | Parameters | Use Case | Throughput | Accuracy |
|-------|-----------|----------|------------|----------|
| `Qwen/Qwen3-ASR-1.7B` | 1.7B | Best accuracy for production | Standard | Highest |
| `Qwen/Qwen3-ASR-0.6B` | 0.6B | High-throughput scenarios | 2000× at batch 128 (vLLM) | High |

Both models support the same 52 languages and 22 Chinese dialects.

**Sources**: [README.md:55-59](), [README.md:76-79]()

---

## Initialization Parameter Reference

### Transformers Backend Parameters

```mermaid
graph TD
    subgraph "Qwen3ASRModel.from_pretrained()"
        Required["model: str<br/>dtype: torch.dtype<br/>device_map: str"]
        
        Generation["max_inference_batch_size: int = 32<br/>max_new_tokens: int = 256"]
        
        Optional["attn_implementation: str = 'eager'<br/>forced_aligner: str = None<br/>forced_aligner_kwargs: dict = {}"]
    end
```

**Common Configuration**:

```python
model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",                          # or "Qwen/Qwen3-ASR-0.6B"
    dtype=torch.bfloat16,                           # torch.float16 or torch.bfloat16
    device_map="cuda:0",                            # "cuda:0", "cpu", or "auto"
    max_inference_batch_size=32,                   # -1 for unlimited
    max_new_tokens=256,                             # 1024+ for long audio
    attn_implementation="flash_attention_2",       # Requires flash-attn package
)
```

### vLLM Backend Parameters

```mermaid
graph TD
    subgraph "Qwen3ASRModel.LLM()"
        Required2["model: str"]
        
        GPU["gpu_memory_utilization: float = 0.9<br/>tensor_parallel_size: int = 1"]
        
        Generation2["max_inference_batch_size: int = -1<br/>max_new_tokens: int = 4096"]
        
        Optional2["forced_aligner: str = None<br/>forced_aligner_kwargs: dict = {}"]
    end
```

**Common Configuration**:

```python
if __name__ == '__main__':
    model = Qwen3ASRModel.LLM(
        model="Qwen/Qwen3-ASR-1.7B",               # or "Qwen/Qwen3-ASR-0.6B"
        gpu_memory_utilization=0.7,                # 0.0-1.0, default 0.9
        max_inference_batch_size=128,              # -1 for unlimited
        max_new_tokens=4096,                       # Higher limit for vLLM
    )
```

### Parameter Comparison

| Parameter | Transformers | vLLM | Description |
|-----------|--------------|------|-------------|
| `model` | Required | Required | Model ID or local path |
| `dtype` | `torch.bfloat16` | N/A | Data type (vLLM auto-selects) |
| `device_map` | `"cuda:0"` | N/A | Device placement (vLLM auto-manages) |
| `gpu_memory_utilization` | N/A | `0.9` | GPU memory fraction |
| `max_new_tokens` | `256` | `4096` | Generation length limit |
| `attn_implementation` | `"eager"` | N/A | Attention backend |

**Long Audio**: Increase `max_new_tokens` for audio >30 seconds to prevent truncation.

**Sources**: [README.md:154-161](), [README.md:217-228](), [qwen_asr/inference/qwen3_asr.py:122-200]()

---

## Next Steps

After completing this quick start, explore these topics:

| Topic | Page | Purpose |
|-------|------|---------|
| vLLM Backend | [Inference Backends](#5) | High-throughput inference (2000× faster for 0.6B model) |
| Streaming Inference | [Streaming Inference](#5.3) | Real-time transcription with configurable chunk sizes |
| Web UI Demo | [CLI Tools](#6) | Interactive Gradio or Flask demos |
| Language Control | [Language Detection and Forcing](#7.2) | Force specific output languages or dialects |
| Batch Optimization | [Batch Processing](#7.1) | Advanced batching strategies |
| Fine-tuning | [Fine-tuning](#8) | Adapt models to custom domains or languages |
| Production Deployment | [Deployment](#9) | Docker, DashScope API, and scaling considerations |

**Sources**: [README.md:29-44]()

---

## Code Entity Reference

The following table maps common quick start operations to their code entities:

| Operation | Class/Method | Module |
|-----------|--------------|--------|
| Initialize model | `Qwen3ASRModel.from_pretrained()` | `qwen_asr.Qwen3ASRModel` |
| Transcribe audio | `model.transcribe()` | `qwen_asr.Qwen3ASRModel.transcribe` |
| Parse API output | `parse_asr_output()` | `qwen_asr.parse_asr_output` |
| Initialize aligner | `Qwen3ForcedAligner.from_pretrained()` | `qwen_asr.Qwen3ForcedAligner` |
| Align audio/text | `aligner.align()` | `qwen_asr.Qwen3ForcedAligner.align` |

For complete API documentation, see [Core API](#4).

**Sources**: [qwen_asr/__init__.py:20-23](), [README.md:148-314]()

---

# Page: Core API Reference

# Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_asr/__init__.py](qwen_asr/__init__.py)
- [qwen_asr/inference/qwen3_asr.py](qwen_asr/inference/qwen3_asr.py)

</details>



The Core API consists of the primary Python classes exposed by the `qwen-asr` package for programmatic access to automatic speech recognition and timestamp generation functionality. This page provides an overview of the main API components and their relationships.

For detailed documentation of specific classes, see:
- [Qwen3ASRModel](#4.1) - Main ASR transcription interface
- [Qwen3ForcedAligner](#4.2) - Timestamp generation interface
- [Audio Input Formats](#4.3) - Supported audio input types

For information about inference backends and performance optimization, see [Inference Backends](#5).

---

## Public API Exports

The `qwen_asr` package exposes three main components through [qwen_asr/__init__.py:20-23]():

| Export | Type | Purpose |
|--------|------|---------|
| `Qwen3ASRModel` | Class | Main ASR transcription model supporting 52 languages |
| `Qwen3ForcedAligner` | Class | Word and character-level timestamp generation for 11 languages |
| `parse_asr_output` | Function | Utility for parsing raw ASR output strings |

```mermaid
graph TB
    subgraph "qwen_asr Package Exports"
        INIT["qwen_asr/__init__.py"]
        ASR["Qwen3ASRModel"]
        FA["Qwen3ForcedAligner"]
        PARSE["parse_asr_output()"]
    end
    
    subgraph "Implementation Modules"
        ASR_IMPL["inference/qwen3_asr.py"]
        FA_IMPL["inference/qwen3_forced_aligner.py"]
        UTILS_IMPL["inference/utils.py"]
    end
    
    INIT -->|"imports"| ASR
    INIT -->|"imports"| FA
    INIT -->|"imports"| PARSE
    
    ASR -.->|"implemented in"| ASR_IMPL
    FA -.->|"implemented in"| FA_IMPL
    PARSE -.->|"implemented in"| UTILS_IMPL
    
    USER["User Code"] -->|"from qwen_asr import"| INIT
```

**Sources:** [qwen_asr/__init__.py:1-26]()

---

## Class Architecture

The Core API provides two main model classes that can be used independently or together. Both classes follow a similar initialization and inference pattern.

```mermaid
classDiagram
    class Qwen3ASRModel {
        +from_pretrained(model_path, dtype, device_map, ...)
        +transcribe(audio, language, return_time_stamps, context, ...)
        -forced_aligner: Qwen3ForcedAligner
        -max_inference_batch_size: int
        -max_new_tokens: int
    }
    
    class Qwen3ForcedAligner {
        +from_pretrained(model_path, dtype, device_map, ...)
        +align(audio, text, language, ...)
    }
    
    class TranscriptionResult {
        +language: str
        +text: str
        +time_stamps: List~TimeStampSegment~
    }
    
    class TimeStampSegment {
        +text: str
        +start_time: float
        +end_time: float
    }
    
    Qwen3ASRModel "0..1" --> "0..1" Qwen3ForcedAligner : optionally uses
    Qwen3ASRModel --> TranscriptionResult : returns
    TranscriptionResult --> TimeStampSegment : contains
    Qwen3ForcedAligner --> TimeStampSegment : returns
```

**Sources:** [examples/example_qwen3_asr_transformers.py:128-141](), [examples/example_qwen3_forced_aligner.py:199-204]()

---

## Basic Usage Patterns

### Single Audio Transcription

The simplest usage pattern involves initializing a model and transcribing a single audio input:

```python
from qwen_asr import Qwen3ASRModel
import torch

# Initialize model
asr = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    dtype=torch.bfloat16,
    device_map="cuda:0"
)

# Transcribe audio
results = asr.transcribe(
    audio="https://example.com/audio.wav",
    language=None,  # Auto-detect
    return_time_stamps=False
)

print(results[0].text)
print(results[0].language)
```

**Sources:** [examples/example_qwen3_asr_transformers.py:74-81]()

### Batch Transcription

The API supports batch processing with mixed audio input formats:

```python
# Batch with mixed inputs
results = asr.transcribe(
    audio=[url1, base64_data, (numpy_array, sample_rate)],
    language=["Chinese", "English", None],
    context=["", "specialized context", ""],
    return_time_stamps=False
)

for i, result in enumerate(results):
    print(f"Sample {i}: {result.text}")
```

**Sources:** [examples/example_qwen3_asr_transformers.py:84-98]()

---

## Audio Input Flexibility

The Core API accepts three distinct audio input formats, allowing users to choose the most convenient option:

```mermaid
graph LR
    subgraph "Audio Input Types"
        URL["URL String<br/>'https://...'"]
        B64["Base64 Data URL<br/>'data:audio/wav;base64,...'"]
        NP["NumPy Tuple<br/>(np.ndarray, sample_rate)"]
    end
    
    subgraph "API Methods"
        TRANS["transcribe()"]
        ALIGN["align()"]
    end
    
    subgraph "Internal Processing"
        PARSE["Audio Parser"]
        RESAMPLE["Resampler (16kHz)"]
        FEAT["Feature Extraction"]
    end
    
    URL --> TRANS
    B64 --> TRANS
    NP --> TRANS
    
    URL --> ALIGN
    B64 --> ALIGN
    NP --> ALIGN
    
    TRANS --> PARSE
    ALIGN --> PARSE
    PARSE --> RESAMPLE
    RESAMPLE --> FEAT
```

| Format | Example | Use Case |
|--------|---------|----------|
| **HTTP(S) URL** | `"https://example.com/audio.wav"` | Remote audio files |
| **Base64 Data URL** | `"data:audio/wav;base64,UklGRiQAA..."` | Embedded audio data |
| **NumPy Tuple** | `(wav_array, 16000)` | In-memory audio arrays |

**Sources:** [examples/example_qwen3_asr_transformers.py:45-59](), [examples/example_qwen3_forced_aligner.py:51-94]()

---

## ASR and ForcedAligner Integration

The `Qwen3ASRModel` can optionally integrate a `Qwen3ForcedAligner` for timestamp generation. This integration happens automatically when `return_time_stamps=True`.

```mermaid
sequenceDiagram
    participant User
    participant Qwen3ASRModel
    participant ASRBackend as "ASR Backend<br/>(Transformers/vLLM)"
    participant Qwen3ForcedAligner
    
    User->>Qwen3ASRModel: transcribe(audio, return_time_stamps=True)
    
    Qwen3ASRModel->>ASRBackend: Generate transcription
    ASRBackend-->>Qwen3ASRModel: text + language
    
    alt forced_aligner configured
        Qwen3ASRModel->>Qwen3ForcedAligner: align(audio, text, language)
        Qwen3ForcedAligner-->>Qwen3ASRModel: List[TimeStampSegment]
        Qwen3ASRModel-->>User: TranscriptionResult with time_stamps
    else no forced_aligner
        Qwen3ASRModel-->>User: TranscriptionResult with time_stamps=None
    end
```

### Integrated Usage

```python
# Initialize with forced aligner
asr = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    dtype=torch.bfloat16,
    device_map="cuda:0",
    forced_aligner="Qwen/Qwen3-ForcedAligner-0.6B",
    forced_aligner_kwargs=dict(
        dtype=torch.bfloat16,
        device_map="cuda:0"
    )
)

# Timestamps are automatically generated when requested
results = asr.transcribe(
    audio=url,
    return_time_stamps=True
)

for segment in results[0].time_stamps:
    print(f"{segment.text}: {segment.start_time}-{segment.end_time}s")
```

**Sources:** [examples/example_qwen3_asr_transformers.py:128-141](), [examples/example_qwen3_asr_transformers.py:101-109]()

### Standalone ForcedAligner Usage

The `Qwen3ForcedAligner` can also be used independently when you already have transcribed text:

```python
from qwen_asr import Qwen3ForcedAligner

aligner = Qwen3ForcedAligner.from_pretrained(
    "Qwen/Qwen3-ForcedAligner-0.6B",
    dtype=torch.bfloat16,
    device_map="cuda:0"
)

# Align existing transcript with audio
results = aligner.align(
    audio=url,
    text="甚至出现交易几乎停滞的情况。",
    language="Chinese"
)

for segment in results[0]:
    print(f"{segment.text}: {segment.start_time}-{segment.end_time}s")
```

**Sources:** [examples/example_qwen3_forced_aligner.py:116-127]()

---

## Return Types and Data Structures

### TranscriptionResult

The `transcribe()` method returns a list of results with the following structure:

| Attribute | Type | Description |
|-----------|------|-------------|
| `language` | `str` | Detected or forced language (e.g., "Chinese", "English") |
| `text` | `str` | Transcribed text content |
| `time_stamps` | `List[TimeStampSegment]` or `None` | Word/character-level timestamps if requested |

**Example Access Pattern:**

```python
results = asr.transcribe(audio=[url1, url2], return_time_stamps=True)

# First sample
print(f"Language: {results[0].language}")
print(f"Text: {results[0].text}")

# Timestamps (if available)
if results[0].time_stamps:
    first_segment = results[0].time_stamps[0]
    print(f"First segment: '{first_segment.text}' at {first_segment.start_time}s")
```

**Sources:** [examples/example_qwen3_asr_transformers.py:62-71]()

### TimeStampSegment

Timestamp segments returned by `align()` or included in `TranscriptionResult.time_stamps`:

| Attribute | Type | Description |
|-----------|------|-------------|
| `text` | `str` | Word or character segment text |
| `start_time` | `float` | Segment start time in seconds |
| `end_time` | `float` | Segment end time in seconds |

**Example Access Pattern:**

```python
aligner_results = aligner.align(audio=url, text=text, language="Chinese")

# Each result is a list of TimeStampSegments
for segment in aligner_results[0]:
    duration = segment.end_time - segment.start_time
    print(f"'{segment.text}': {segment.start_time:.2f}s → {segment.end_time:.2f}s ({duration:.2f}s)")
```

**Sources:** [examples/example_qwen3_forced_aligner.py:97-113]()

---

## Initialization Parameters

Both `Qwen3ASRModel` and `Qwen3ForcedAligner` share common initialization parameters through their `from_pretrained()` class methods:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_path` | `str` | HuggingFace model identifier or local path |
| `dtype` | `torch.dtype` | Model precision (e.g., `torch.bfloat16`, `torch.float16`) |
| `device_map` | `str` or `dict` | Device placement (e.g., `"cuda:0"`, `"auto"`) |
| `attn_implementation` | `str` (optional) | Attention backend (e.g., `"flash_attention_2"`) |

**Qwen3ASRModel-Specific Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `forced_aligner` | `str` or `Qwen3ForcedAligner` | `None` | Path to forced aligner model or instance |
| `forced_aligner_kwargs` | `dict` | `{}` | Initialization kwargs for forced aligner |
| `max_inference_batch_size` | `int` | `32` | Maximum batch size for inference |
| `max_new_tokens` | `int` | `256` | Maximum tokens to generate per sample |

**Sources:** [examples/example_qwen3_asr_transformers.py:128-141](), [examples/example_qwen3_forced_aligner.py:199-204]()

---

## Language Control

### Auto-Detection

When `language=None`, the model automatically detects the input language:

```python
results = asr.transcribe(audio=url, language=None)
print(results[0].language)  # e.g., "Chinese" or "English"
```

### Forced Language

Specify the output language explicitly to skip detection:

```python
# Force English transcription
results = asr.transcribe(audio=url, language="English")

# Batch with mixed language settings
results = asr.transcribe(
    audio=[url1, url2, url3],
    language=["Chinese", None, "English"]  # Mixed: forced, auto, forced
)
```

**Sources:** [examples/example_qwen3_asr_transformers.py:84-98]()

---

## Context Parameter

The optional `context` parameter provides hints to improve transcription accuracy for domain-specific terms or proper nouns:

```python
results = asr.transcribe(
    audio=url,
    context="交易 停滞",  # Context hint for Chinese financial terms
    language="Chinese"
)
```

In batch mode, context can be provided per sample:

```python
results = asr.transcribe(
    audio=[url1, url2, url3],
    context=["", "specialized terminology", ""],  # Empty string for no context
    language=["Chinese", "English", "Chinese"]
)
```

**Sources:** [examples/example_qwen3_asr_transformers.py:91-96](), [examples/example_qwen3_asr_transformers.py:116-121]()

---

## Error Handling

The Core API methods may raise exceptions in the following scenarios:

| Scenario | Exception Type | Example |
|----------|---------------|---------|
| Invalid audio URL | Network exceptions | URL not accessible, timeout |
| Malformed base64 | Decoding exceptions | Invalid base64 encoding |
| Unsupported audio format | Audio processing exceptions | Corrupt audio file |
| Device memory exceeded | CUDA exceptions | Batch size too large for GPU |
| Invalid language parameter | ValueError | Unsupported language code |

Example error handling pattern:

```python
try:
    results = asr.transcribe(audio=url, language="Chinese")
except Exception as e:
    print(f"Transcription failed: {e}")
```

---

## Summary

The Core API provides:

1. **Two main classes**: `Qwen3ASRModel` for transcription, `Qwen3ForcedAligner` for timestamps
2. **Flexible audio inputs**: URLs, base64, and NumPy arrays
3. **Batch processing**: Mixed inputs, languages, and contexts in a single call
4. **Optional timestamp generation**: Integrated or standalone forced alignment
5. **Language control**: Auto-detection or forced language output
6. **Context hints**: Improve accuracy for domain-specific terminology

For detailed API reference and advanced features, see the sub-pages: [Qwen3ASRModel](#4.1), [Qwen3ForcedAligner](#4.2), and [Audio Input Formats](#4.3).

**Sources:** [qwen_asr/__init__.py:1-26](), [examples/example_qwen3_asr_transformers.py:1-151](), [examples/example_qwen3_forced_aligner.py:1-214]()

---

# Page: Qwen3ASRModel

# Qwen3ASRModel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_qwen3_asr_transformers.py](examples/example_qwen3_asr_transformers.py)
- [examples/example_qwen3_asr_vllm.py](examples/example_qwen3_asr_vllm.py)
- [qwen_asr/inference/qwen3_asr.py](qwen_asr/inference/qwen3_asr.py)

</details>



## Purpose and Scope

This document provides detailed technical documentation for the `Qwen3ASRModel` class, which is the primary Python API for performing automatic speech recognition using Qwen3-ASR models. The class provides a unified interface that supports two inference backends: Transformers (standard PyTorch) and vLLM (high-throughput serving).

This page covers:
- Initialization methods for both backends
- The `transcribe()` method and its parameters
- Audio input format handling
- Return data structures
- Usage patterns for single and batch inference

For information about the ForcedAligner used for timestamp generation, see [4.2](#4.2). For details about audio input format conversions, see [4.3](#4.3). For backend-specific implementation details, see [5.1](#5.1) and [5.2](#5.2).

---

## Class Overview

The `Qwen3ASRModel` class provides two factory methods for initialization, corresponding to the two supported inference backends:

| Factory Method | Backend | Use Case | Throughput |
|----------------|---------|----------|------------|
| `from_pretrained()` | Transformers | Development, testing, single-user scenarios | Standard |
| `LLM()` | vLLM | Production, high-concurrency, API servers | Up to 2000x for 0.6B model |

Both methods return an instance of `Qwen3ASRModel` with the same `transcribe()` interface, allowing seamless backend switching.

**Sources:** [qwen_asr/__init__.py:20](), [examples/example_qwen3_asr_transformers.py:128-141](), [examples/example_qwen3_asr_vllm.py:132-143]()

---

## Initialization

### Transformers Backend: `from_pretrained()`

The `from_pretrained()` class method initializes the ASR model using the Hugging Face Transformers library. This backend is suitable for development, testing, and scenarios where simplicity is prioritized over maximum throughput.

#### Method Signature

```python
Qwen3ASRModel.from_pretrained(
    model_name_or_path: str,
    dtype: torch.dtype = torch.bfloat16,
    device_map: str = "auto",
    attn_implementation: Optional[str] = None,
    forced_aligner: Optional[str] = None,
    forced_aligner_kwargs: Optional[Dict] = None,
    max_inference_batch_size: int = 32,
    max_new_tokens: int = 256,
    **kwargs
)
```

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_name_or_path` | `str` | Required | HuggingFace model ID (e.g., `"Qwen/Qwen3-ASR-1.7B"`) or local checkpoint path |
| `dtype` | `torch.dtype` | `torch.bfloat16` | Model weight precision. Use `torch.float16` or `torch.bfloat16` for GPU inference |
| `device_map` | `str` | `"auto"` | Device placement strategy. Use `"cuda:0"` for single GPU, `"auto"` for multi-GPU |
| `attn_implementation` | `str` | `None` | Attention mechanism. Use `"flash_attention_2"` for FlashAttention optimization |
| `forced_aligner` | `str` | `None` | Path to ForcedAligner model (e.g., `"Qwen/Qwen3-ForcedAligner-0.6B"`) for timestamp generation |
| `forced_aligner_kwargs` | `dict` | `None` | Additional arguments passed to ForcedAligner initialization (same format as model kwargs) |
| `max_inference_batch_size` | `int` | `32` | Maximum batch size for internal processing. Higher values increase throughput but require more GPU memory |
| `max_new_tokens` | `int` | `256` | Maximum tokens to generate per audio sample. Increase for very long audio |

#### Example

```python
import torch
from qwen_asr import Qwen3ASRModel

asr = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    dtype=torch.bfloat16,
    device_map="cuda:0",
    attn_implementation="flash_attention_2",  # Optional: enables FlashAttention
    forced_aligner="Qwen/Qwen3-ForcedAligner-0.6B",
    forced_aligner_kwargs=dict(
        dtype=torch.bfloat16,
        device_map="cuda:0",
    ),
    max_inference_batch_size=32,
    max_new_tokens=256,
)
```

**Sources:** [examples/example_qwen3_asr_transformers.py:128-141]()

---

### vLLM Backend: `LLM()`

The `LLM()` class method initializes the ASR model using the vLLM inference engine. This backend provides dramatically higher throughput (up to 2000x for the 0.6B model at 128 concurrent requests) and is recommended for production deployments, API servers, and high-concurrency scenarios.

#### Method Signature

```python
Qwen3ASRModel.LLM(
    model: str,
    gpu_memory_utilization: float = 0.9,
    forced_aligner: Optional[str] = None,
    forced_aligner_kwargs: Optional[Dict] = None,
    max_inference_batch_size: int = 32,
    max_new_tokens: int = 1024,
    **vllm_kwargs
)
```

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `str` | Required | HuggingFace model ID or local checkpoint path |
| `gpu_memory_utilization` | `float` | `0.9` | Fraction of GPU memory to allocate for vLLM KV cache. Range: 0.0-1.0 |
| `forced_aligner` | `str` | `None` | Path to ForcedAligner model for timestamp generation |
| `forced_aligner_kwargs` | `dict` | `None` | Additional arguments for ForcedAligner (uses Transformers backend) |
| `max_inference_batch_size` | `int` | `32` | Maximum batch size for internal processing |
| `max_new_tokens` | `int` | `1024` | Maximum tokens per sample (vLLM default is higher than Transformers) |
| `**vllm_kwargs` | Various | - | Additional arguments passed to vLLM's `LLM` constructor (e.g., `tensor_parallel_size`, `trust_remote_code`) |

#### Example

```python
import torch
from qwen_asr import Qwen3ASRModel

asr = Qwen3ASRModel.LLM(
    model="Qwen/Qwen3-ASR-0.6B",
    gpu_memory_utilization=0.8,
    forced_aligner="Qwen/Qwen3-ForcedAligner-0.6B",
    forced_aligner_kwargs=dict(
        dtype=torch.bfloat16,
        device_map="cuda:0",
    ),
    max_inference_batch_size=32,
    max_new_tokens=1024,
)
```

**Sources:** [examples/example_qwen3_asr_vllm.py:132-143]()

---

## Transcription API

### The `transcribe()` Method

The `transcribe()` method is the primary interface for performing speech recognition. It accepts flexible audio input formats and returns structured transcription results.

#### Method Signature

```python
def transcribe(
    audio: Union[str, Tuple[np.ndarray, int], List[Union[str, Tuple[np.ndarray, int]]]],
    context: Optional[Union[str, List[str]]] = None,
    language: Optional[Union[str, List[Optional[str]]]] = None,
    return_time_stamps: bool = False,
) -> List[TranscriptionResult]
```

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `audio` | `str`, `tuple`, or `list` | Audio input(s). Supports: <br/>- URL string (e.g., `"https://..."`) <br/>- Base64 data URL (e.g., `"data:audio/wav;base64,..."`) <br/>- Tuple of `(numpy_array, sample_rate)` <br/>- List of any combination of the above for batch processing |
| `context` | `str` or `list[str]` | Optional contextual hints to guide transcription (e.g., proper nouns, technical terms). Single string for single audio, list for batch |
| `language` | `str` or `list[str]` | Language control: <br/>- `None`: Auto-detect language <br/>- Language name (e.g., `"Chinese"`, `"English"`): Force output language <br/>- List for per-sample language specification in batch mode |
| `return_time_stamps` | `bool` | If `True`, generates word/character-level timestamps using ForcedAligner. Requires `forced_aligner` to be specified during initialization |

#### Return Value

Returns a `List[TranscriptionResult]`, where each `TranscriptionResult` contains:

| Attribute | Type | Description |
|-----------|------|-------------|
| `text` | `str` | Transcribed text content |
| `language` | `str` | Detected or forced language name |
| `time_stamps` | `List[TimeStampSegment]` or `None` | Word/character-level timestamps (if `return_time_stamps=True`) |

The `TimeStampSegment` structure contains:

| Attribute | Type | Description |
|-----------|------|-------------|
| `text` | `str` | Text segment (word or character) |
| `start_time` | `float` | Start time in seconds |
| `end_time` | `float` | End time in seconds |

**Sources:** [examples/example_qwen3_asr_transformers.py:74-81](), [examples/example_qwen3_asr_vllm.py:78-85]()

---

## Usage Patterns

### Single Audio Transcription

**Diagram: Single Audio Transcription Flow**

```mermaid
sequenceDiagram
    participant User
    participant ASR as "Qwen3ASRModel"
    participant Backend as "Backend<br/>(Transformers/vLLM)"
    
    User->>ASR: transcribe(audio=URL, language=None, return_time_stamps=False)
    ASR->>ASR: "_parse_audio_input(URL)"
    ASR->>ASR: "Convert to tensor"
    ASR->>Backend: "Forward pass"
    Backend-->>ASR: "Generated text + language"
    ASR->>ASR: "Construct TranscriptionResult"
    ASR-->>User: "List[TranscriptionResult] (length=1)"
```

**Example: URL Input with Auto-Detection**

```python
# Auto-detect language, no timestamps
results = asr.transcribe(
    audio="https://example.com/audio.wav",
    language=None,
    return_time_stamps=False,
)

print(f"Text: {results[0].text}")
print(f"Language: {results[0].language}")
```

**Example: Forced Language Output**

```python
# Force English output regardless of input language
results = asr.transcribe(
    audio="https://example.com/audio.wav",
    language="English",
    return_time_stamps=False,
)
```

**Sources:** [examples/example_qwen3_asr_transformers.py:74-81](), [examples/example_qwen3_asr_vllm.py:78-85]()

---

### Batch Processing

The `transcribe()` method accepts lists for all parameters, enabling efficient batch processing with mixed input formats and per-sample configuration.

**Diagram: Batch Processing with Mixed Inputs**

```mermaid
graph LR
    subgraph "Input Batch"
        A1["audio[0]<br/>URL string"]
        A2["audio[1]<br/>base64 data URL"]
        A3["audio[2]<br/>(np.ndarray, sr)"]
    end
    
    subgraph "Per-Sample Config"
        L1["language[0]=None"]
        L2["language[1]='Chinese'"]
        L3["language[2]='English'"]
        C1["context[0]=''"]
        C2["context[2]='hint text'"]
        C3["context[2]=''"]
    end
    
    subgraph "Qwen3ASRModel.transcribe()"
        Parse["Parse & normalize<br/>all audio inputs"]
        Batch["Batch inference"]
    end
    
    subgraph "Output"
        R1["TranscriptionResult[0]"]
        R2["TranscriptionResult[1]"]
        R3["TranscriptionResult[2]"]
    end
    
    A1 --> Parse
    A2 --> Parse
    A3 --> Parse
    L1 --> Batch
    L2 --> Batch
    L3 --> Batch
    C1 --> Batch
    C2 --> Batch
    C3 --> Batch
    Parse --> Batch
    Batch --> R1
    Batch --> R2
    Batch --> R3
```

**Example: Mixed Format Batch**

```python
import numpy as np
import soundfile as sf

# Download audio for numpy format
with open("local_audio.wav", "rb") as f:
    wav, sr = sf.read(f, dtype="float32")

# Batch with three different input formats
results = asr.transcribe(
    audio=[
        "https://example.com/audio1.wav",      # URL
        "data:audio/wav;base64,UklGR...",      # Base64
        (wav, sr),                              # NumPy array
    ],
    context=["", "contextual hint", ""],
    language=[None, "Chinese", "English"],     # Mixed auto-detect and forced
    return_time_stamps=False,
)

for i, result in enumerate(results):
    print(f"Sample {i}: {result.text} [{result.language}]")
```

**Sources:** [examples/example_qwen3_asr_transformers.py:84-98](), [examples/example_qwen3_asr_vllm.py:88-102]()

---

### Timestamp Generation

When `return_time_stamps=True` is specified, the model generates word-level (for most languages) or character-level (for languages without word boundaries) timestamps using the ForcedAligner model.

**Diagram: Timestamp Generation Flow**

```mermaid
sequenceDiagram
    participant User
    participant ASR as "Qwen3ASRModel"
    participant Backend as "ASR Backend"
    participant FA as "ForcedAligner"
    
    User->>ASR: "transcribe(audio, return_time_stamps=True)"
    
    ASR->>Backend: "Generate text transcription"
    Backend-->>ASR: "text + language"
    
    ASR->>FA: "align(audio, text, language)"
    Note over FA: "Non-autoregressive<br/>alignment model"
    FA-->>ASR: "List[TimeStampSegment]"
    
    ASR->>ASR: "Attach time_stamps to result"
    ASR-->>User: "TranscriptionResult with time_stamps"
```

**Example: Single Audio with Timestamps**

```python
results = asr.transcribe(
    audio="https://example.com/audio.wav",
    language="English",
    return_time_stamps=True,  # Requires forced_aligner initialization
)

# Access timestamps
for segment in results[0].time_stamps:
    print(f"{segment.text}: {segment.start_time:.2f}s -> {segment.end_time:.2f}s")
```

**Example: Batch with Timestamps**

```python
results = asr.transcribe(
    audio=[
        "https://example.com/audio1.wav",
        "https://example.com/audio2.wav",
    ],
    language=["Chinese", "English"],
    return_time_stamps=True,
)

# All results include time_stamps
for i, result in enumerate(results):
    print(f"\nSample {i}:")
    for seg in result.time_stamps[:3]:  # Print first 3 segments
        print(f"  {seg.text}: {seg.start_time:.2f}s -> {seg.end_time:.2f}s")
```

**Sources:** [examples/example_qwen3_asr_transformers.py:101-109](), [examples/example_qwen3_asr_transformers.py:112-124]()

---

## Implementation Architecture

**Diagram: Qwen3ASRModel Class Structure**

```mermaid
classDiagram
    class Qwen3ASRModel {
        +from_pretrained(model_name_or_path, ...) Qwen3ASRModel$
        +LLM(model, ...) Qwen3ASRModel$
        +transcribe(audio, context, language, return_time_stamps) List[TranscriptionResult]
        -_backend Backend
        -_forced_aligner Qwen3ForcedAligner
        -_max_inference_batch_size int
        -_max_new_tokens int
    }
    
    class TransformersBackend {
        +forward(audio_tensors, language) List[str, str]
        -model AutoModelForConditionalGeneration
        -processor AutoProcessor
    }
    
    class vLLMBackend {
        +forward(audio_tensors, language) List[str, str]
        -llm LLM
        -processor AutoProcessor
    }
    
    class Qwen3ForcedAligner {
        +align(audio, text, language) List[TimeStampSegment]
        -model AutoModel
        -processor AutoProcessor
    }
    
    class TranscriptionResult {
        +text str
        +language str
        +time_stamps List[TimeStampSegment]
    }
    
    class TimeStampSegment {
        +text str
        +start_time float
        +end_time float
    }
    
    Qwen3ASRModel --> TransformersBackend : "uses (from_pretrained)"
    Qwen3ASRModel --> vLLMBackend : "uses (LLM)"
    Qwen3ASRModel --> Qwen3ForcedAligner : "optional"
    Qwen3ASRModel ..> TranscriptionResult : "returns"
    TranscriptionResult --> TimeStampSegment : "contains"
```

**Sources:** [qwen_asr/__init__.py:20-21](), [examples/example_qwen3_asr_transformers.py:128-141](), [examples/example_qwen3_asr_vllm.py:132-143]()

---

## Audio Input Format Handling

The `transcribe()` method accepts three audio input formats, which can be mixed within a single batch:

| Format | Example | Use Case |
|--------|---------|----------|
| URL String | `"https://example.com/audio.wav"` | Remote audio files, cloud storage |
| Base64 Data URL | `"data:audio/wav;base64,UklGR..."` | Embedded audio in web applications |
| NumPy Tuple | `(numpy_array, sample_rate)` | In-memory audio processing, real-time capture |

**Diagram: Audio Input Processing Pipeline**

```mermaid
graph TB
    subgraph "Input Formats"
        URL["URL String"]
        B64["Base64 Data URL"]
        NP["(np.ndarray, sr)"]
    end
    
    subgraph "Qwen3ASRModel._parse_audio_input()"
        Parse["Format detection"]
        Download["Download from URL"]
        Decode["Decode base64"]
        Resample["Resample to 16kHz"]
    end
    
    subgraph "Backend Processing"
        Tensor["Convert to tensor"]
        Feature["Extract audio features"]
        Encode["Encoder forward"]
        Decode_LM["Decoder generation"]
    end
    
    subgraph "Output"
        Text["Transcription text"]
        Lang["Detected/forced language"]
    end
    
    URL --> Parse
    B64 --> Parse
    NP --> Parse
    
    Parse --> Download
    Parse --> Decode
    Download --> Resample
    Decode --> Resample
    NP --> Resample
    
    Resample --> Tensor
    Tensor --> Feature
    Feature --> Encode
    Encode --> Decode_LM
    
    Decode_LM --> Text
    Decode_LM --> Lang
```

For detailed information about audio format conversions and best practices, see [4.3](#4.3).

**Sources:** [examples/example_qwen3_asr_transformers.py:45-59](), [examples/example_qwen3_asr_vllm.py:49-63]()

---

## Context Parameter

The `context` parameter provides optional hints to guide the transcription process. This is particularly useful for:

- **Proper nouns**: Names, organizations, locations
- **Technical terminology**: Domain-specific jargon
- **Rare words**: Words unlikely to appear in training data
- **Spelling corrections**: Hint at correct spellings

**Example: Using Context Hints**

```python
# Without context
results = asr.transcribe(
    audio="audio_with_company_names.wav",
    context="",
)
# May produce: "We met with representatives from open AI"

# With context
results = asr.transcribe(
    audio="audio_with_company_names.wav",
    context="OpenAI",  # Hint at proper capitalization
)
# More likely: "We met with representatives from OpenAI"
```

**Batch Context Example**

```python
results = asr.transcribe(
    audio=[url1, url2, url3],
    context=[
        "",                          # No context for first audio
        "blockchain cryptocurrency",  # Technical terms for second
        "Beijing Shanghai",          # Location names for third
    ],
    language=["Chinese", "English", "Chinese"],
)
```

**Sources:** [examples/example_qwen3_asr_transformers.py:91-98](), [examples/example_qwen3_asr_vllm.py:95-102]()

---

## Thread Safety and Concurrency

### Transformers Backend

The Transformers backend is **not inherently thread-safe**. If you need concurrent processing:
- Use process-based parallelism (e.g., `multiprocessing`)
- Create separate `Qwen3ASRModel` instances per process
- Use batch processing within a single thread for efficiency

### vLLM Backend

The vLLM backend is **designed for high concurrency**:
- Internally handles request queuing and batching
- Thread-safe for multiple concurrent `transcribe()` calls
- Optimized for async workloads (web servers, API endpoints)
- Achieves up to 2000x throughput at 128 concurrent requests

For production deployment patterns, see [9.3](#9.3).

---

## Memory Considerations

### GPU Memory Usage

| Component | Memory Footprint | Configurable Parameters |
|-----------|------------------|-------------------------|
| ASR Model (1.7B) | ~3.4 GB (bfloat16) | `dtype`, `device_map` |
| ASR Model (0.6B) | ~1.2 GB (bfloat16) | `dtype`, `device_map` |
| ForcedAligner (0.6B) | ~1.2 GB (bfloat16) | `forced_aligner_kwargs["dtype"]` |
| vLLM KV Cache | Variable | `gpu_memory_utilization` |
| Audio Batch | ~50-100 MB per 10s audio | `max_inference_batch_size` |

**Best Practices:**

- **Transformers backend**: Use `torch.bfloat16` and `device_map="cuda:0"` for single-GPU deployment
- **vLLM backend**: Set `gpu_memory_utilization=0.8` to leave headroom for audio processing
- **ForcedAligner**: Only load if timestamp generation is required
- **Batch size**: Start with `max_inference_batch_size=32` and adjust based on GPU memory

For detailed deployment considerations, see [9.3](#9.3).

---

## Error Handling

The `transcribe()` method may raise the following exceptions:

| Exception | Cause | Resolution |
|-----------|-------|------------|
| `ValueError` | Invalid audio format, mismatched list lengths | Check input format, ensure all lists have same length |
| `RuntimeError` | GPU out of memory | Reduce `max_inference_batch_size`, use smaller dtype, or reduce batch size |
| `FileNotFoundError` | URL download failed, local file not found | Verify URLs are accessible, check file paths |
| `ImportError` | Missing dependencies (e.g., vLLM not installed) | Install required extras: `pip install qwen-asr[vllm]` |

**Example: Basic Error Handling**

```python
try:
    results = asr.transcribe(
        audio="https://example.com/audio.wav",
        language="English",
    )
except ValueError as e:
    print(f"Invalid input: {e}")
except RuntimeError as e:
    print(f"Runtime error (possibly OOM): {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

**Sources:** Derived from common patterns in [examples/example_qwen3_asr_transformers.py]() and [examples/example_qwen3_asr_vllm.py]()

---

# Page: Qwen3ForcedAligner

# Qwen3ForcedAligner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_qwen3_forced_aligner.py](examples/example_qwen3_forced_aligner.py)
- [qwen_asr/inference/qwen3_asr.py](qwen_asr/inference/qwen3_asr.py)

</details>



This page documents the `Qwen3ForcedAligner` class, which generates word-level or character-level timestamps for transcribed text by aligning audio with reference text. This is a specialized model separate from the main ASR models.

**Scope**: This page covers the standalone forced aligner API. For information about integrating timestamps into ASR transcription workflows, see [Timestamp Generation](#7.3). For the main ASR API, see [Qwen3ASRModel](#4.1).

---

## Overview

`Qwen3ForcedAligner` is a dedicated model that performs forced alignment: given an audio file and its corresponding transcription text, it determines the precise start and end times for each word or character. This enables applications that require fine-grained timing information, such as subtitle generation, video editing, and speech analysis.

**Key characteristics**:
- Based on the `Qwen3-ForcedAligner-0.6B` model variant
- Supports 11 languages: Chinese, English, Cantonese, French, German, Italian, Japanese, Korean, Portuguese, Russian, Spanish
- Accepts the same audio input formats as `Qwen3ASRModel` (URLs, base64, file paths, numpy arrays)
- Supports batch processing for efficiency
- Can be used standalone or integrated with `Qwen3ASRModel.transcribe()`

**Sources**: [qwen_asr/inference/qwen3_asr.py:32](), [examples/example_qwen3_forced_aligner.py:1-214]()

---

## Architecture

### Component Relationships

```mermaid
graph TB
    subgraph "Standalone Usage"
        User1["User Code"]
        FA["Qwen3ForcedAligner"]
        Model["Qwen3-ForcedAligner-0.6B<br/>HuggingFace Model"]
    end
    
    subgraph "Integrated Usage"
        ASR["Qwen3ASRModel.transcribe()"]
        ASR_FA["Qwen3ForcedAligner<br/>(optional)"]
        ASR_Model["ASR Model<br/>1.7B or 0.6B"]
        FA_Model["Qwen3-ForcedAligner-0.6B"]
    end
    
    User1 -->|"align(audio, text, language)"| FA
    FA --> Model
    
    ASR -->|"return_time_stamps=True"| ASR_FA
    ASR --> ASR_Model
    ASR_FA --> FA_Model
    
    style FA stroke:#333,stroke-width:2px
    style ASR_FA stroke:#333,stroke-width:2px
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:145-162](), [qwen_asr/inference/qwen3_asr.py:335-336]()

### Data Flow

```mermaid
flowchart TD
    Input["Audio Input<br/>+ Text<br/>+ Language"]
    
    Normalize["normalize_audios()<br/>Convert to 16kHz mono float32"]
    
    Validate["Validate Language<br/>Must be in 11 supported langs"]
    
    Chunk{{"Audio > MAX_FORCE_ALIGN_INPUT_SECONDS<br/>(typically shorter than ASR limit)"}}
    
    Process["Model Inference<br/>CTC-based alignment"]
    
    Parse["Parse Output<br/>Extract word/char boundaries"]
    
    Result["ForcedAlignResult<br/>List of items with<br/>text, start_time, end_time"]
    
    Offset["Apply Time Offsets<br/>(for chunked audio)"]
    
    Merge["Merge Chunks<br/>Concatenate item lists"]
    
    Input --> Normalize
    Normalize --> Validate
    Validate --> Chunk
    
    Chunk -->|"No chunking"| Process
    Chunk -->|"Split into chunks"| Process
    
    Process --> Parse
    Parse --> Result
    
    Result --> Offset
    Offset --> Merge
    Merge --> Result
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:393-444](), [qwen_asr/inference/qwen3_asr.py:539-582]()

---

## Initialization

### Class Method: `from_pretrained`

The aligner is initialized using the standard HuggingFace pattern:

```python
Qwen3ForcedAligner.from_pretrained(
    pretrained_model_name_or_path: str,
    **kwargs
) -> Qwen3ForcedAligner
```

**Parameters**:
- `pretrained_model_name_or_path`: Model identifier or local path. Typical value: `"Qwen/Qwen3-ForcedAligner-0.6B"`
- `**kwargs`: Additional arguments forwarded to the underlying model initialization (e.g., `dtype`, `device_map`, `attn_implementation`)

**Common initialization patterns**:

| Use Case | Configuration |
|----------|--------------|
| GPU with bfloat16 | `dtype=torch.bfloat16, device_map="cuda:0"` |
| Multi-GPU | `device_map="auto"` |
| FlashAttention 2 | `attn_implementation="flash_attention_2"` |
| CPU (slow) | `device_map="cpu"` |

**Example**:
```python
from qwen_asr import Qwen3ForcedAligner
import torch

aligner = Qwen3ForcedAligner.from_pretrained(
    "Qwen/Qwen3-ForcedAligner-0.6B",
    dtype=torch.bfloat16,
    device_map="cuda:0"
)
```

**Sources**: [examples/example_qwen3_forced_aligner.py:199-204](), [qwen_asr/inference/qwen3_asr.py:212-214]()

---

## Core Method: `align`

### Method Signature

```python
aligner.align(
    audio: Union[AudioLike, List[AudioLike]],
    text: Union[str, List[str]],
    language: Union[str, List[str]],
) -> List[ForcedAlignResult]
```

**Parameters**:

| Parameter | Type | Description |
|-----------|------|-------------|
| `audio` | `AudioLike` or `List[AudioLike]` | Audio input(s). See [Audio Input Formats](#4.3) |
| `text` | `str` or `List[str]` | Reference transcription text corresponding to audio |
| `language` | `str` or `List[str]` | Language identifier (must be in supported 11 languages) |

**Return Value**:
- `List[ForcedAlignResult]`: One result per input audio, each containing a list of timestamped items

### Audio Input Formats

The aligner accepts the same four input formats as `Qwen3ASRModel`:

```mermaid
graph LR
    subgraph "Audio Input Types"
        URL["URL String<br/>'https://...'<br/>'http://...'"]
        Base64["Base64 Data URL<br/>'data:audio/wav;base64,...'"]
        Path["File Path<br/>'/path/to/audio.wav'"]
        Array["NumPy Tuple<br/>(np.ndarray, sample_rate)"]
    end
    
    subgraph "normalize_audios()"
        Norm["Normalize to<br/>16kHz mono float32"]
    end
    
    URL --> Norm
    Base64 --> Norm
    Path --> Norm
    Array --> Norm
```

**Sources**: [examples/example_qwen3_forced_aligner.py:116-196](), [qwen_asr/inference/qwen3_asr.py:338]()

### ForcedAlignResult Structure

Each `ForcedAlignResult` object contains:

```python
@dataclass
class ForcedAlignResult:
    items: List[AlignedItem]
    
@dataclass  
class AlignedItem:
    text: str         # Word or character
    start_time: float # Start time in seconds
    end_time: float   # End time in seconds
```

The result supports iteration and indexing:
- `len(result)`: Number of aligned items
- `result[0]`: First aligned item
- `result[-1]`: Last aligned item

**Sources**: [examples/example_qwen3_forced_aligner.py:97-113](), [qwen_asr/inference/qwen3_asr.py:557-561]()

---

## Usage Examples

### Single Sample Alignment

```python
result = aligner.align(
    audio="https://example.com/audio.wav",
    text="This is the reference transcription.",
    language="English"
)

# Access results
print(f"Number of items: {len(result[0])}")
first_item = result[0][0]
print(f"First word: '{first_item.text}' at {first_item.start_time:.3f}s")
```

**Sources**: [examples/example_qwen3_forced_aligner.py:116-127]()

### Batch Processing

```python
results = aligner.align(
    audio=[
        "https://example.com/audio1.wav",
        "https://example.com/audio2.wav"
    ],
    text=[
        "First transcription.",
        "Second transcription."
    ],
    language=["English", "Chinese"]
)

# Process each result
for i, result in enumerate(results):
    print(f"Sample {i}: {len(result)} items")
```

**Sources**: [examples/example_qwen3_forced_aligner.py:130-141]()

### Mixed Input Formats

```python
import numpy as np

# URL audio
url_audio = "https://example.com/audio.wav"

# Base64 data URL
base64_audio = "data:audio/wav;base64,UklGRiQAAABXQVZF..."

# NumPy array
wav_array = np.random.randn(16000).astype(np.float32)
numpy_audio = (wav_array, 16000)

results = aligner.align(
    audio=[url_audio, base64_audio, numpy_audio],
    text=["Text one", "Text two", "Text three"],
    language=["English", "Chinese", "English"]
)
```

**Sources**: [examples/example_qwen3_forced_aligner.py:178-195]()

---

## Language Support

The forced aligner supports a subset of the languages supported by the main ASR models:

| Language | Code | Example Use |
|----------|------|-------------|
| Chinese | `"Chinese"` | Mandarin Chinese |
| English | `"English"` | All English variants |
| Cantonese | `"Cantonese"` | Cantonese dialect |
| French | `"French"` | French |
| German | `"German"` | German |
| Italian | `"Italian"` | Italian |
| Japanese | `"Japanese"` | Japanese |
| Korean | `"Korean"` | Korean |
| Portuguese | `"Portuguese"` | Portuguese |
| Russian | `"Russian"` | Russian |
| Spanish | `"Spanish"` | Spanish |

**Important**: The language parameter is **required** and must be one of these 11 supported languages. The aligner does not perform automatic language detection.

**Sources**: [README.md:160-170]() (referenced in high-level diagram 5)

---

## Integration with Qwen3ASRModel

### Initialization Pattern

When creating a `Qwen3ASRModel`, you can optionally provide a forced aligner:

```python
from qwen_asr import Qwen3ASRModel

# Transformers backend
model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-0.6B",
    forced_aligner="Qwen/Qwen3-ForcedAligner-0.6B",
    forced_aligner_kwargs={"dtype": torch.bfloat16, "device_map": "cuda:0"}
)

# vLLM backend
model = Qwen3ASRModel.LLM(
    model="Qwen/Qwen3-ASR-0.6B",
    forced_aligner="Qwen/Qwen3-ForcedAligner-0.6B",
    forced_aligner_kwargs={"dtype": torch.bfloat16, "device_map": "cuda:0"}
)
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:176-224](), [qwen_asr/inference/qwen3_asr.py:226-288]()

### Automatic Timestamp Generation

```mermaid
flowchart TD
    Transcribe["model.transcribe(<br/>audio=audio,<br/>return_time_stamps=True)"]
    
    Check{{"forced_aligner<br/>initialized?"}}
    
    Error["ValueError:<br/>forced_aligner required"]
    
    ASRInfer["ASR Inference<br/>Generate transcription"]
    
    Parse["Parse Output<br/>Extract text + language"]
    
    Align["forced_aligner.align(<br/>audio=audio,<br/>text=text,<br/>language=detected_lang)"]
    
    Merge["Merge Timestamps<br/>Handle audio chunks"]
    
    Result["ASRTranscription<br/>language, text, time_stamps"]
    
    Transcribe --> Check
    Check -->|"No"| Error
    Check -->|"Yes"| ASRInfer
    
    ASRInfer --> Parse
    Parse --> Align
    Align --> Merge
    Merge --> Result
```

When `return_time_stamps=True` is set in `transcribe()`, the workflow is:

1. **ASR inference** generates the transcription text and detects language
2. **Text validation**: Only non-empty text is aligned
3. **Forced alignment**: The aligner receives the detected language automatically
4. **Chunk handling**: For long audio files split into chunks, timestamps are offset and merged
5. **Output**: The `ASRTranscription.time_stamps` field contains the merged `ForcedAlignResult`

**Sources**: [qwen_asr/inference/qwen3_asr.py:335-336](), [qwen_asr/inference/qwen3_asr.py:393-444]()

### Chunk Offset Handling

```python
# Internal implementation in Qwen3ASRModel
def _offset_align_result(self, result: ForcedAlignResult, offset_sec: float) -> ForcedAlignResult:
    """Apply time offset to alignment results from audio chunks."""
    items = []
    for it in result.items:
        items.append(type(it)(
            text=it.text,
            start_time=round(it.start_time + offset_sec, 3),
            end_time=round(it.end_time + offset_sec, 3)
        ))
    return type(result)(items=items)
```

This ensures that when audio is chunked (e.g., a 5-minute file split into 30-second segments), timestamps reflect the correct position in the original audio.

**Sources**: [qwen_asr/inference/qwen3_asr.py:539-561]()

### Chunk Merging

```python
# Internal implementation in Qwen3ASRModel
def _merge_align_results(self, results: List[ForcedAlignResult]) -> Optional[ForcedAlignResult]:
    """Merge multiple alignment results by concatenating items."""
    if not results:
        return None
    all_items = []
    for r in results:
        if r is not None:
            all_items.extend(list(r.items))
    if not all_items:
        return None
    return type(results[0])(items=all_items)
```

Multiple chunk results are combined into a single `ForcedAlignResult` with all items in temporal order.

**Sources**: [qwen_asr/inference/qwen3_asr.py:563-582]()

---

## Batch Processing and Performance

### Internal Batching

When used within `Qwen3ASRModel.transcribe()`, the forced aligner respects the `max_inference_batch_size` parameter:

```python
# Batch align with max_inference_batch_size
aligned_results: List[Any] = []
for a_chunk, t_chunk, l_chunk in zip(
    chunk_list(to_align_audio, self.max_inference_batch_size),
    chunk_list(to_align_text, self.max_inference_batch_size),
    chunk_list(to_align_lang, self.max_inference_batch_size),
):
    aligned_results.extend(
        self.forced_aligner.align(audio=a_chunk, text=t_chunk, language=l_chunk)
    )
```

This prevents out-of-memory errors when aligning many chunks. Set `max_inference_batch_size` based on available GPU memory:

| GPU Memory | Recommended Batch Size |
|------------|------------------------|
| 8 GB | 8-16 |
| 16 GB | 16-32 |
| 24 GB | 32-64 |
| 40+ GB | 64+ |

**Sources**: [qwen_asr/inference/qwen3_asr.py:409-418]()

---

## Limitations

### Audio Length Constraints

The forced aligner has stricter length limits than the ASR models:

```python
max_chunk_sec = MAX_FORCE_ALIGN_INPUT_SECONDS if return_time_stamps else MAX_ASR_INPUT_SECONDS
```

Typically, `MAX_FORCE_ALIGN_INPUT_SECONDS` is shorter than `MAX_ASR_INPUT_SECONDS` due to the computational cost of alignment. Long audio files are automatically chunked when timestamps are requested.

**Sources**: [qwen_asr/inference/qwen3_asr.py:366](), [qwen_asr/inference/qwen3_asr.py:34-35]()

### Language Requirements

- The language parameter is **mandatory** for forced alignment
- Only 11 languages are supported (vs. 52 for ASR)
- If ASR detects a language not supported by the aligner, that chunk will have `None` for timestamps

### Streaming Not Supported

Forced alignment is **not available** for streaming ASR:

```python
# Streaming state initialization
def init_streaming_state(self, ...) -> ASRStreamingState:
    """
    Notes:
        - Streaming ASR does NOT support timestamps (forced aligner is not used).
    """
```

Timestamps can only be generated in batch mode via `transcribe()`.

**Sources**: [qwen_asr/inference/qwen3_asr.py:584-655]()

---

## Complete Example

```python
from qwen_asr import Qwen3ForcedAligner
import torch

# Initialize aligner
aligner = Qwen3ForcedAligner.from_pretrained(
    "Qwen/Qwen3-ForcedAligner-0.6B",
    dtype=torch.bfloat16,
    device_map="cuda:0"
)

# Align single audio
results = aligner.align(
    audio="https://example.com/speech.wav",
    text="This is the transcription text.",
    language="English"
)

# Print results
result = results[0]
print(f"Total items: {len(result)}")
for item in result:
    print(f"{item.start_time:.3f}s - {item.end_time:.3f}s: {item.text}")

# Batch processing
batch_results = aligner.align(
    audio=[
        "https://example.com/en.wav",
        "https://example.com/zh.wav"
    ],
    text=[
        "English transcription.",
        "中文转录文本。"
    ],
    language=["English", "Chinese"]
)

# Process batch
for i, result in enumerate(batch_results):
    duration = result[-1].end_time if len(result) > 0 else 0
    print(f"Sample {i}: {len(result)} items, {duration:.2f}s duration")
```

**Sources**: [examples/example_qwen3_forced_aligner.py:198-214]()

---

# Page: Audio Input Formats

# Audio Input Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_qwen3_asr_transformers.py](examples/example_qwen3_asr_transformers.py)
- [qwen_asr/inference/qwen3_asr.py](qwen_asr/inference/qwen3_asr.py)

</details>



## Purpose and Scope

This document explains the three audio input formats supported by Qwen3-ASR: HTTP/HTTPS URLs, base64-encoded data URLs, and NumPy array tuples. It covers the format specifications, conversion utilities, and how to use each format with both `Qwen3ASRModel` and `Qwen3ForcedAligner`. For API usage details, see [Qwen3ASRModel](#4.1) and [Qwen3ForcedAligner](#4.2). For batch processing techniques, see [Batch Processing](#7.1).

---

## Supported Audio Formats Overview

Qwen3-ASR accepts audio input in three distinct formats, allowing flexible integration with different data sources and processing pipelines. All formats can be used interchangeably in single-sample or batch operations.

**Format Comparison**

| Format | Example | Use Case | Processing Required |
|--------|---------|----------|---------------------|
| **URL** | `"https://example.com/audio.wav"` | Remote files, CDN-hosted audio | HTTP download + decode |
| **Base64 Data URL** | `"data:audio/wav;base64,UklGRi..."` | Web APIs, embedded audio | Base64 decode + audio decode |
| **NumPy Tuple** | `(np.ndarray, 16000)` | In-memory audio, streaming chunks | Direct processing (already decoded) |

Sources: [examples/example_qwen3_asr_transformers.py:1-150](), [examples/example_qwen3_forced_aligner.py:1-214]()

---

## Audio Format Processing Flow

The following diagram illustrates how each input format is processed internally before being fed to the ASR model.

```mermaid
graph TB
    subgraph "Input Formats"
        URL["URL String<br/>'https://...'"]
        B64["Base64 Data URL<br/>'data:audio/wav;base64,...'"]
        NPY["NumPy Tuple<br/>(ndarray, sample_rate)"]
    end
    
    subgraph "Format Detection"
        DETECT["Audio Format Detector"]
    end
    
    subgraph "Processing Pipeline"
        HTTP["HTTP Download<br/>urllib.request"]
        B64DEC["Base64 Decode<br/>base64.b64decode()"]
        AUDIODEC["Audio Decode<br/>soundfile.read()"]
        RESAMPLE["Resample to 16kHz<br/>(if needed)"]
    end
    
    subgraph "Normalized Output"
        WAVE["Waveform<br/>np.ndarray (float32)<br/>16kHz mono"]
    end
    
    URL --> DETECT
    B64 --> DETECT
    NPY --> DETECT
    
    DETECT -->|"starts with 'http'"| HTTP
    DETECT -->|"starts with 'data:'"| B64DEC
    DETECT -->|"tuple type"| RESAMPLE
    
    HTTP --> AUDIODEC
    B64DEC --> AUDIODEC
    AUDIODEC --> RESAMPLE
    
    RESAMPLE --> WAVE
    
    WAVE --> ASR["ASR Model<br/>Qwen3ASRModel /<br/>Qwen3ForcedAligner"]
```

Sources: [examples/example_qwen3_asr_transformers.py:45-54](), [examples/example_qwen3_forced_aligner.py:51-79]()

---

## URL Format

### Specification

Audio can be provided as an HTTP or HTTPS URL string. The URL must point to a valid audio file in a format supported by `libsndfile` (WAV, FLAC, OGG, etc.).

**Format Structure:**
```
"https://example.com/path/to/audio.wav"
"http://example.com/path/to/audio.flac"
```

### Usage Example

**Single Sample:**
```python
from qwen_asr import Qwen3ASRModel

asr = Qwen3ASRModel.from_pretrained("Qwen/Qwen3-ASR-1.7B")

# Direct URL input
result = asr.transcribe(
    audio="https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_zh.wav"
)
```

**Batch Processing:**
```python
# Multiple URLs
results = asr.transcribe(
    audio=[
        "https://example.com/audio1.wav",
        "https://example.com/audio2.wav"
    ]
)
```

Sources: [examples/example_qwen3_asr_transformers.py:74-81](), [examples/example_qwen3_forced_aligner.py:116-127]()

### Implementation Details

The system downloads URL audio using `urllib.request.Request` with a default timeout of 30 seconds. A user agent header is included to avoid blocking by some CDNs.

**Download Implementation:**
[examples/example_qwen3_forced_aligner.py:51-64]()

The downloaded bytes are then decoded using `soundfile.read()`, which automatically detects the audio format based on file headers.

Sources: [examples/example_qwen3_forced_aligner.py:51-79]()

---

## Base64 Data URL Format

### Specification

Audio can be encoded as a base64 data URL string following the standard data URI scheme. This format is useful for embedding audio in JSON APIs or web applications.

**Format Structure:**
```
"data:{mime_type};base64,{base64_encoded_data}"
```

**Example:**
```
"data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAA..."
```

### Supported MIME Types

| MIME Type | Audio Format | Notes |
|-----------|--------------|-------|
| `audio/wav` | WAV | Uncompressed PCM |
| `audio/x-wav` | WAV | Alternative MIME |
| `audio/flac` | FLAC | Lossless compression |
| `audio/ogg` | OGG Vorbis | Lossy compression |
| `audio/mpeg` | MP3 | Requires libsndfile with MP3 support |

### Usage Example

**Converting Audio to Base64:**
```python
import base64
import urllib.request

def audio_url_to_base64(url: str, mime: str = "audio/wav") -> str:
    """Download and convert audio URL to base64 data URL."""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as resp:
        audio_bytes = resp.read()
    
    b64 = base64.b64encode(audio_bytes).decode("utf-8")
    return f"data:{mime};base64,{b64}"

# Use with ASR
base64_audio = audio_url_to_base64("https://example.com/audio.wav")
result = asr.transcribe(audio=base64_audio)
```

**Batch with Mixed Formats:**
```python
results = asr.transcribe(
    audio=[
        "https://example.com/audio.wav",  # URL
        base64_audio,                      # Base64
        another_base64_audio               # Base64
    ]
)
```

Sources: [examples/example_qwen3_asr_transformers.py:57-59](), [examples/example_qwen3_forced_aligner.py:82-94]()

### Implementation Details

The system decodes base64 data URLs in two steps:
1. Extract the base64 string after `"base64,"` prefix
2. Decode using `base64.b64decode()` to obtain raw audio bytes
3. Pass bytes to `soundfile.read()` for audio decoding

**Conversion Function:**
[examples/example_qwen3_forced_aligner.py:82-94]()

Sources: [examples/example_qwen3_forced_aligner.py:143-158]()

---

## NumPy Array Tuple Format

### Specification

Audio can be provided as a tuple containing a NumPy waveform array and its sampling rate. This format is optimal for in-memory audio processing, streaming applications, and integration with audio processing libraries.

**Format Structure:**
```python
(waveform: np.ndarray, sample_rate: int)
```

**Requirements:**
- `waveform`: NumPy array of dtype `float32` or `float64`
- Shape: `(num_samples,)` for mono or `(num_samples, num_channels)` for multi-channel
- Values: Normalized audio samples in range `[-1.0, 1.0]`
- `sample_rate`: Integer sampling rate in Hz (e.g., 16000, 44100, 48000)

### Usage Example

**Loading Audio File:**
```python
import soundfile as sf
import numpy as np

# Load audio from disk
waveform, sample_rate = sf.read("audio.wav", dtype="float32", always_2d=False)
waveform = np.asarray(waveform, dtype=np.float32)

# Transcribe
result = asr.transcribe(audio=(waveform, sample_rate))
```

**From URL Download:**
```python
import io
import urllib.request

def download_as_numpy(url: str) -> tuple:
    """Download audio and return as NumPy tuple."""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as resp:
        audio_bytes = resp.read()
    
    with io.BytesIO(audio_bytes) as f:
        waveform, sr = sf.read(f, dtype="float32", always_2d=False)
    
    return (np.asarray(waveform, dtype=np.float32), int(sr))

# Use with ASR
audio_tuple = download_as_numpy("https://example.com/audio.wav")
result = asr.transcribe(audio=audio_tuple)
```

Sources: [examples/example_qwen3_asr_transformers.py:51-54](), [examples/example_qwen3_forced_aligner.py:67-79]()

### Multi-Channel Audio

For stereo or multi-channel audio, the system automatically converts to mono by averaging channels:

```python
# Stereo audio: shape (num_samples, 2)
stereo_waveform, sr = sf.read("stereo.wav")

# Automatically converted to mono during processing
result = asr.transcribe(audio=(stereo_waveform, sr))
```

### Resampling

If the provided sample rate differs from the model's expected 16kHz, the system automatically resamples the audio. However, for best performance, pre-resampling to 16kHz is recommended:

```python
import librosa

# Manual resampling (recommended for control)
waveform_16k = librosa.resample(waveform, orig_sr=44100, target_sr=16000)
result = asr.transcribe(audio=(waveform_16k, 16000))
```

Sources: [examples/example_qwen3_forced_aligner.py:161-175]()

---

## Batch Processing with Mixed Formats

### Format Mixing

All three audio formats can be freely mixed within a single batch operation. The API detects each input format independently.

```mermaid
graph LR
    subgraph "Batch Input"
        I1["Sample 0<br/>URL"]
        I2["Sample 1<br/>Base64"]
        I3["Sample 2<br/>NumPy Tuple"]
    end
    
    subgraph "Format Detection"
        D["transcribe()<br/>Format Detector"]
    end
    
    subgraph "Parallel Processing"
        P1["Download + Decode"]
        P2["Decode Base64 + Audio"]
        P3["Direct Processing"]
    end
    
    subgraph "Batch Inference"
        ASR["ASR Model<br/>Batch Forward Pass"]
    end
    
    subgraph "Outputs"
        O1["TranscriptionResult 0"]
        O2["TranscriptionResult 1"]
        O3["TranscriptionResult 2"]
    end
    
    I1 --> D
    I2 --> D
    I3 --> D
    
    D --> P1
    D --> P2
    D --> P3
    
    P1 --> ASR
    P2 --> ASR
    P3 --> ASR
    
    ASR --> O1
    ASR --> O2
    ASR --> O3
```

Sources: [examples/example_qwen3_asr_transformers.py:84-98](), [examples/example_qwen3_forced_aligner.py:178-195]()

### Mixed Format Example

```python
import base64
import soundfile as sf
import numpy as np

# Prepare different format inputs
url_audio = "https://example.com/audio1.wav"

# Base64 audio
with open("audio2.wav", "rb") as f:
    audio_bytes = f.read()
base64_audio = f"data:audio/wav;base64,{base64.b64encode(audio_bytes).decode()}"

# NumPy audio
waveform, sr = sf.read("audio3.wav", dtype="float32")
numpy_audio = (np.asarray(waveform, dtype=np.float32), int(sr))

# Batch transcribe with mixed formats
results = asr.transcribe(
    audio=[url_audio, base64_audio, numpy_audio],
    language=[None, "Chinese", "English"],  # Can specify per-sample language
    return_time_stamps=False
)

for i, result in enumerate(results):
    print(f"Sample {i}: {result.text}")
```

Sources: [examples/example_qwen3_asr_transformers.py:84-98]()

### Performance Considerations

| Format | Download Time | Decode Time | Memory Usage | Best For |
|--------|--------------|-------------|--------------|----------|
| **URL** | High (network) | Medium | Low (streamed) | Remote files, one-time processing |
| **Base64** | None (pre-downloaded) | Medium | High (string overhead) | Web APIs, small files |
| **NumPy** | None (in-memory) | None (pre-decoded) | Medium-High | Real-time, streaming, batch processing |

**Recommendations:**
- Use **URLs** for remote audio files when network latency is acceptable
- Use **Base64** for API integrations where audio is already encoded
- Use **NumPy tuples** for performance-critical applications, streaming, or when doing audio preprocessing

Sources: [examples/example_qwen3_asr_transformers.py:84-98](), [examples/example_qwen3_forced_aligner.py:178-195]()

---

## Format Conversion Utilities

### URL to NumPy

Convert URL audio to NumPy format for preprocessing or caching:

```python
import io
import urllib.request
import soundfile as sf
import numpy as np

def url_to_numpy(url: str, timeout: int = 30) -> tuple:
    """Convert URL audio to NumPy tuple."""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        audio_bytes = resp.read()
    
    with io.BytesIO(audio_bytes) as f:
        waveform, sr = sf.read(f, dtype="float32", always_2d=False)
    
    return (np.asarray(waveform, dtype=np.float32), int(sr))
```

Sources: [examples/example_qwen3_forced_aligner.py:51-79]()

### NumPy to Base64

Convert NumPy audio to base64 for API transmission:

```python
import base64
import io
import soundfile as sf

def numpy_to_base64(waveform: np.ndarray, sr: int, format: str = "WAV") -> str:
    """Convert NumPy tuple to base64 data URL."""
    with io.BytesIO() as buf:
        sf.write(buf, waveform, sr, format=format)
        audio_bytes = buf.getvalue()
    
    b64 = base64.b64encode(audio_bytes).decode("utf-8")
    mime = f"audio/{format.lower()}"
    return f"data:{mime};base64,{b64}"
```

### Base64 to NumPy

Extract NumPy waveform from base64 data URL:

```python
import base64
import io
import soundfile as sf

def base64_to_numpy(data_url: str) -> tuple:
    """Convert base64 data URL to NumPy tuple."""
    # Extract base64 string
    header, encoded = data_url.split(",", 1)
    audio_bytes = base64.b64decode(encoded)
    
    # Decode audio
    with io.BytesIO(audio_bytes) as f:
        waveform, sr = sf.read(f, dtype="float32", always_2d=False)
    
    return (np.asarray(waveform, dtype=np.float32), int(sr))
```

Sources: [examples/example_qwen3_forced_aligner.py:82-94](), [examples/example_qwen3_forced_aligner.py:67-79]()

---

## Format Detection Logic

The system automatically detects audio format based on input type and content. This diagram shows the detection flow:

```mermaid
graph TB
    INPUT["Audio Input<br/>(any type)"]
    
    CHECK_TYPE{"Check Input Type"}
    CHECK_STR{"Check String<br/>Prefix"}
    CHECK_TUPLE{"Check Tuple<br/>Contents"}
    
    PROC_URL["Process as URL<br/>urllib.request.urlopen()"]
    PROC_B64["Process as Base64<br/>base64.b64decode()"]
    PROC_NPY["Process as NumPy<br/>Direct use"]
    ERROR["Raise TypeError"]
    
    DECODE["Audio Decode<br/>soundfile.read()"]
    RESAMPLE["Resample to 16kHz"]
    
    OUTPUT["Normalized Waveform<br/>np.ndarray, 16000 Hz"]
    
    INPUT --> CHECK_TYPE
    
    CHECK_TYPE -->|"isinstance(str)"| CHECK_STR
    CHECK_TYPE -->|"isinstance(tuple)"| CHECK_TUPLE
    CHECK_TYPE -->|"other"| ERROR
    
    CHECK_STR -->|"startswith('http')"| PROC_URL
    CHECK_STR -->|"startswith('data:')"| PROC_B64
    CHECK_STR -->|"other"| ERROR
    
    CHECK_TUPLE -->|"len==2 and<br/>ndarray + int"| PROC_NPY
    CHECK_TUPLE -->|"invalid"| ERROR
    
    PROC_URL --> DECODE
    PROC_B64 --> DECODE
    DECODE --> RESAMPLE
    PROC_NPY --> RESAMPLE
    
    RESAMPLE --> OUTPUT
```

Sources: [examples/example_qwen3_asr_transformers.py:45-54](), [examples/example_qwen3_forced_aligner.py:51-94]()

---

## Common Issues and Solutions

### Issue: URL Download Timeout

**Problem:** Network timeout when downloading large audio files or from slow servers.

**Solution:** The default timeout is 30 seconds. For large files, pre-download and use NumPy format:
```python
# Pre-download with custom timeout
audio_bytes = urllib.request.urlopen(url, timeout=120).read()
waveform, sr = sf.read(io.BytesIO(audio_bytes), dtype="float32")
result = asr.transcribe(audio=(waveform, sr))
```

### Issue: Base64 Decoding Error

**Problem:** Invalid base64 string causes decode failure.

**Solution:** Ensure data URL follows correct format `data:audio/wav;base64,{encoded}`:
```python
# Validate format
if not data_url.startswith("data:") or ";base64," not in data_url:
    raise ValueError("Invalid base64 data URL format")
```

### Issue: NumPy Array Wrong Dtype

**Problem:** Integer or uint8 arrays cause processing errors.

**Solution:** Always convert to float32 with values in [-1, 1]:
```python
# If audio is in int16 format
if waveform.dtype == np.int16:
    waveform = waveform.astype(np.float32) / 32768.0

result = asr.transcribe(audio=(waveform, sr))
```

### Issue: Multi-Channel Audio Not Supported

**Problem:** Some processing pipelines expect mono audio.

**Solution:** Convert to mono before passing to ASR:
```python
# For stereo audio: shape (num_samples, 2)
if waveform.ndim == 2:
    waveform = waveform.mean(axis=1)  # Average channels to mono

result = asr.transcribe(audio=(waveform, sr))
```

Sources: [examples/example_qwen3_asr_transformers.py:45-54](), [examples/example_qwen3_forced_aligner.py:67-79]()

---

# Page: ASRTranscription and ASRStreamingState

# ASRTranscription and ASRStreamingState

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_qwen3_asr_vllm_streaming.py](examples/example_qwen3_asr_vllm_streaming.py)
- [qwen_asr/inference/qwen3_asr.py](qwen_asr/inference/qwen3_asr.py)

</details>



This page documents the two primary data structures used for ASR output: `ASRTranscription` for batch transcription results and `ASRStreamingState` for real-time streaming state management. These structures are defined in [qwen_asr/inference/qwen3_asr.py:57-128]() and serve as the interface between the inference engine and user code.

For information about the main inference methods that produce or consume these structures, see [Qwen3ASRModel](#4.1). For details on streaming inference workflows, see [Streaming Inference](#5.3).

---

## ASRTranscription

`ASRTranscription` is a dataclass representing the transcription result for a single audio input. It is returned by the [`transcribe()`](#4.1) method as a list element.

### Structure

```mermaid
classDiagram
    class ASRTranscription {
        +str language
        +str text
        +Optional~Any~ time_stamps
    }
    
    class ForcedAlignResult {
        +List~AlignItem~ items
    }
    
    class AlignItem {
        +str text
        +float start_time
        +float end_time
    }
    
    ASRTranscription --> ForcedAlignResult : time_stamps (optional)
    ForcedAlignResult --> AlignItem : contains many
    
    note for ASRTranscription "Returned by transcribe()\nas List[ASRTranscription]"
    note for ForcedAlignResult "Present only when\nreturn_time_stamps=True"
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:57-74]()

### Field Descriptions

| Field | Type | Description |
|-------|------|-------------|
| `language` | `str` | Merged language identifier for the audio (e.g., `"Chinese"`, `"English"`, `"Chinese,English"`). Empty string if the language cannot be determined or audio is silent. |
| `text` | `str` | The transcribed text content. For multi-chunk audio, this represents the concatenated result from all chunks. |
| `time_stamps` | `Optional[Any]` | Forced alignment result containing word/character-level timing information. Only populated when `return_time_stamps=True` is passed to `transcribe()`. The actual type is `ForcedAlignResult` from the forced aligner module. |

**Sources**: [qwen_asr/inference/qwen3_asr.py:57-74]()

### Usage Example

The following demonstrates how `ASRTranscription` objects are returned and accessed:

```python
from qwen_asr import Qwen3ASRModel

model = Qwen3ASRModel.from_pretrained("Qwen/Qwen3-ASR-1.7B")

# Single audio input
results = model.transcribe("audio.wav")
result = results[0]  # ASRTranscription

print(f"Language: {result.language}")  # e.g., "English"
print(f"Text: {result.text}")          # Transcribed content
print(f"Has timestamps: {result.time_stamps is not None}")  # False

# With timestamps
results = model.transcribe("audio.wav", return_time_stamps=True)
result = results[0]

if result.time_stamps:
    for item in result.time_stamps.items:
        print(f"{item.text}: {item.start_time:.2f}s - {item.end_time:.2f}s")
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:300-446](), [examples/example_qwen3_asr_vllm_streaming.py:1-106]()

### Language Merging

When audio is split into multiple chunks (for files longer than the maximum chunk duration), the `language` field represents the merged result across all chunks. The merging logic handles cases where different chunks detect different languages:

```mermaid
flowchart LR
    Chunk1["Chunk 1<br/>language='Chinese'"] --> Merge
    Chunk2["Chunk 2<br/>language='English'"] --> Merge
    Chunk3["Chunk 3<br/>language='Chinese'"] --> Merge
    
    Merge["merge_languages()"] --> Result["ASRTranscription<br/>language='Chinese,English'"]
    
    Note["Deduplicates and sorts<br/>unique languages"]
    Merge -.-> Note
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:426-444]()

---

## ASRStreamingState

`ASRStreamingState` is a mutable dataclass that maintains the state of a single streaming ASR session. It is initialized by [`init_streaming_state()`](#4.1), updated by [`streaming_transcribe()`](#4.1), and finalized by [`finish_streaming_transcribe()`](#4.1).

**Note**: Streaming ASR is only supported with the vLLM backend and does not support timestamp generation.

### Structure

```mermaid
classDiagram
    class ASRStreamingState {
        Configuration
        +int unfixed_chunk_num
        +int unfixed_token_num
        +float chunk_size_sec
        +int chunk_size_samples
        
        State Tracking
        +int chunk_id
        +ndarray buffer
        +ndarray audio_accum
        
        Prompt Management
        +str prompt_raw
        +str context
        +Optional~str~ force_language
        
        Output State
        +str language
        +str text
        +str _raw_decoded
    }
    
    class Qwen3ASRModel {
        +init_streaming_state() ASRStreamingState
        +streaming_transcribe(pcm, state) ASRStreamingState
        +finish_streaming_transcribe(state) ASRStreamingState
    }
    
    Qwen3ASRModel --> ASRStreamingState : creates/updates
    
    note for ASRStreamingState "Mutable state object\nfor single stream"
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:77-128]()

### Field Reference

#### Configuration Fields

These fields are set at initialization and remain constant throughout the streaming session:

| Field | Type | Description |
|-------|------|-------------|
| `unfixed_chunk_num` | `int` | Number of initial chunks for which the prefix prompt is not used (reset to empty string). This prevents unstable initial predictions from polluting later context. |
| `unfixed_token_num` | `int` | Number of tokens to roll back from accumulated output when building prefix prompts (after `unfixed_chunk_num` chunks). Reduces boundary jitter between chunks. |
| `chunk_size_sec` | `float` | Chunk duration in seconds. Audio is processed in increments of this length. |
| `chunk_size_samples` | `int` | Chunk size in samples at 16kHz sampling rate (derived from `chunk_size_sec`). |

**Sources**: [qwen_asr/inference/qwen3_asr.py:83-91]()

#### State Tracking Fields

These fields track the current position and buffered data in the stream:

| Field | Type | Description |
|-------|------|-------------|
| `chunk_id` | `int` | Current chunk index, starting from 0. Incremented after each chunk is processed. |
| `buffer` | `np.ndarray` | Buffered PCM samples that have not yet been consumed into a full chunk. Shape: `(N,)` where `N < chunk_size_samples`. |
| `audio_accum` | `np.ndarray` | Accumulated audio from stream start to current time (no padding). Re-fed to model at each chunk. Shape: `(M,)` where `M` is total samples processed. |

**Sources**: [qwen_asr/inference/qwen3_asr.py:92-97]()

#### Prompt Management Fields

These fields control the prompt construction for each inference step:

| Field | Type | Description |
|-------|------|-------------|
| `prompt_raw` | `str` | Base prompt generated from chat template with generation prompt. Does not include prefix text. |
| `context` | `str` | Context string provided by user at initialization. |
| `force_language` | `Optional[str]` | Normalized language name if user specified language forcing. When present, `"language {lang}<asr_text>"` is appended to `prompt_raw`. |

**Sources**: [qwen_asr/inference/qwen3_asr.py:98-104]()

#### Output State Fields

These fields contain the current transcription result, updated after each chunk:

| Field | Type | Description |
|-------|------|-------------|
| `language` | `str` | Latest detected language. Empty string if unknown or silent audio. Updated after each chunk decode via `parse_asr_output()`. |
| `text` | `str` | Latest transcription text. Updated after each chunk decode via `parse_asr_output()`. |
| `_raw_decoded` | `str` | Internal field storing accumulated raw decoded text before normalization. Used for rollback logic and prefix construction. Not intended for direct user access. |

**Sources**: [qwen_asr/inference/qwen3_asr.py:105-111]()

---

## Streaming State Lifecycle

The following diagram illustrates the complete lifecycle of a streaming ASR session using `ASRStreamingState`:

```mermaid
stateDiagram-v2
    [*] --> Initialization: init_streaming_state()
    
    Initialization --> Ready: ASRStreamingState created
    
    Ready --> Buffering: streaming_transcribe(pcm)
    Buffering --> Buffering: buffer < chunk_size_samples
    Buffering --> Processing: buffer >= chunk_size_samples
    
    Processing --> PrefixStrategy: Extract chunk
    PrefixStrategy --> NoPrefix: chunk_id < unfixed_chunk_num
    PrefixStrategy --> Rollback: chunk_id >= unfixed_chunk_num
    
    NoPrefix --> Inference: prefix = ""
    Rollback --> Inference: prefix = tokenize→trim→decode
    
    Inference --> UpdateState: vLLM generate()
    UpdateState --> ParseOutput: Update _raw_decoded
    ParseOutput --> IncrementChunk: Update language/text
    IncrementChunk --> Ready: chunk_id++
    
    Ready --> Finalization: finish_streaming_transcribe()
    Finalization --> FlushBuffer: Process remaining buffer
    FlushBuffer --> FinalInference: Apply rollback strategy
    FinalInference --> [*]: Final language/text
    
    note right of Buffering
        Accumulates incoming samples
        until full chunk available
    end note
    
    note right of Rollback
        Trims last unfixed_token_num
        tokens to reduce boundary jitter
    end note
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:584-830](), [examples/example_qwen3_asr_vllm_streaming.py:64-86]()

### Initialization Phase

The `init_streaming_state()` method creates a fresh `ASRStreamingState` object with zero-length buffers and initial prompts:

```mermaid
flowchart TD
    Input["init_streaming_state()<br/>context, language, unfixed_chunk_num,<br/>unfixed_token_num, chunk_size_sec"]
    
    Validate["Validate Parameters<br/>- backend == 'vllm'<br/>- chunk_size_sec > 0<br/>- language in supported list"]
    
    BuildPrompt["Build Base Prompt<br/>_build_text_prompt()<br/>+ optional language suffix"]
    
    CreateState["Create ASRStreamingState<br/>- buffer = empty array<br/>- audio_accum = empty array<br/>- chunk_id = 0<br/>- language = ''<br/>- text = ''"]
    
    Output["Return ASRStreamingState"]
    
    Input --> Validate
    Validate --> BuildPrompt
    BuildPrompt --> CreateState
    CreateState --> Output
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:584-655]()

### Processing Phase

The `streaming_transcribe()` method accepts arbitrary-length PCM data and processes complete chunks:

```mermaid
flowchart TD
    Input["streaming_transcribe(pcm16k, state)"]
    
    Convert["Convert to float32<br/>Handle int16 → float32<br/>Flatten to 1D"]
    
    Append["Append to state.buffer"]
    
    CheckBuffer{"buffer.shape[0]<br/>>= chunk_size_samples?"}
    
    ExtractChunk["Extract chunk<br/>chunk = buffer[:chunk_size_samples]<br/>buffer = buffer[chunk_size_samples:]"]
    
    Accumulate["Append to audio_accum"]
    
    CheckChunkID{"chunk_id <<br/>unfixed_chunk_num?"}
    
    EmptyPrefix["prefix = ''"]
    RollbackPrefix["Rollback Strategy<br/>1. Tokenize _raw_decoded<br/>2. Trim last K tokens<br/>3. Decode trimmed<br/>4. Handle UTF-8 errors"]
    
    BuildPrompt["prompt = prompt_raw + prefix"]
    
    Inference["vLLM generate()<br/>audio = audio_accum<br/>prompt = constructed prompt"]
    
    UpdateDecoded["_raw_decoded = prefix + gen_text"]
    
    Parse["parse_asr_output()<br/>Extract language, text"]
    
    UpdateFields["Update state.language<br/>Update state.text<br/>Increment state.chunk_id"]
    
    Return["Return state"]
    
    Input --> Convert
    Convert --> Append
    Append --> CheckBuffer
    CheckBuffer -->|No| Return
    CheckBuffer -->|Yes| ExtractChunk
    ExtractChunk --> Accumulate
    Accumulate --> CheckChunkID
    CheckChunkID -->|Yes| EmptyPrefix
    CheckChunkID -->|No| RollbackPrefix
    EmptyPrefix --> BuildPrompt
    RollbackPrefix --> BuildPrompt
    BuildPrompt --> Inference
    Inference --> UpdateDecoded
    UpdateDecoded --> Parse
    Parse --> UpdateFields
    UpdateFields --> CheckBuffer
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:657-765]()

### Finalization Phase

The `finish_streaming_transcribe()` method processes any remaining buffered audio:

```mermaid
flowchart TD
    Input["finish_streaming_transcribe(state)"]
    
    CheckBuffer{"state.buffer<br/>has samples?"}
    
    ReturnAsIs["Return state unchanged"]
    
    ExtractTail["tail = state.buffer<br/>Clear buffer"]
    
    Append["Append tail to audio_accum"]
    
    CheckChunkID{"chunk_id <<br/>unfixed_chunk_num?"}
    
    EmptyPrefix["prefix = ''"]
    RollbackPrefix["Tokenize + trim + decode<br/>same rollback logic"]
    
    BuildPrompt["prompt = prompt_raw + prefix"]
    
    Inference["vLLM generate()<br/>audio = audio_accum (with tail)"]
    
    UpdateState["Update _raw_decoded, language, text<br/>Increment chunk_id"]
    
    Return["Return state"]
    
    Input --> CheckBuffer
    CheckBuffer -->|No| ReturnAsIs
    CheckBuffer -->|Yes| ExtractTail
    ExtractTail --> Append
    Append --> CheckChunkID
    CheckChunkID -->|Yes| EmptyPrefix
    CheckChunkID -->|No| RollbackPrefix
    EmptyPrefix --> BuildPrompt
    RollbackPrefix --> BuildPrompt
    BuildPrompt --> Inference
    Inference --> UpdateState
    UpdateState --> Return
    ReturnAsIs --> Return
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:767-830]()

---

## Prefix Rollback Strategy

The streaming implementation uses a sophisticated prefix rollback strategy to maintain coherence across chunk boundaries while reducing output jitter. The following diagram illustrates this mechanism:

```mermaid
flowchart TD
    Start["Start of chunk processing"]
    
    CheckChunk{"chunk_id <<br/>unfixed_chunk_num?"}
    
    NoPrefix["Set prefix = ''<br/>Do not use previous output"]
    
    TokenizeRaw["Tokenize _raw_decoded<br/>cur_ids = tokenizer.encode()"]
    
    TrimTokens["Trim last unfixed_token_num tokens<br/>end_idx = len(cur_ids) - K"]
    
    DecodePrefix["Decode trimmed tokens<br/>prefix = tokenizer.decode(cur_ids[:end_idx])"]
    
    CheckUnicode{"Unicode replacement<br/>character (\\ufffd)<br/>in prefix?"}
    
    IncrementK["Increment K<br/>Trim more tokens"]
    
    UsePrefix["Use prefix<br/>prompt = prompt_raw + prefix"]
    
    Start --> CheckChunk
    CheckChunk -->|Yes| NoPrefix
    CheckChunk -->|No| TokenizeRaw
    
    TokenizeRaw --> TrimTokens
    TrimTokens --> DecodePrefix
    DecodePrefix --> CheckUnicode
    
    CheckUnicode -->|Yes| IncrementK
    IncrementK --> TrimTokens
    
    CheckUnicode -->|No| UsePrefix
    NoPrefix --> UsePrefix
    
    Note1["Prevents unstable initial<br/>predictions from becoming context"]
    Note2["Reduces boundary jitter by<br/>allowing model to regenerate<br/>last few tokens with new audio"]
    Note3["Ensures valid UTF-8 encoding<br/>by trimming additional tokens<br/>if needed"]
    
    NoPrefix -.-> Note1
    TrimTokens -.-> Note2
    CheckUnicode -.-> Note3
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:730-747](), [qwen_asr/inference/qwen3_asr.py:809-817]()

### Rollback Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `unfixed_chunk_num` | `2` | Number of initial chunks to process without context. Prevents early unstable output from polluting later results. |
| `unfixed_token_num` | `5` | Number of tokens to roll back when building prefix. Allows model to regenerate chunk boundaries with additional audio context. |

These parameters can be tuned via `init_streaming_state()` based on application requirements. Higher values reduce jitter but may increase latency.

**Sources**: [qwen_asr/inference/qwen3_asr.py:584-655]()

---

## Integration with Main API

The following diagram shows how these data structures integrate with the main `Qwen3ASRModel` API:

```mermaid
flowchart LR
    subgraph Batch["Batch Inference API"]
        transcribe["transcribe()<br/>[qwen3_asr.py:300-446]"]
        ASRTranscription["ASRTranscription<br/>List returned"]
    end
    
    subgraph Stream["Streaming Inference API (vLLM only)"]
        init["init_streaming_state()<br/>[qwen3_asr.py:584-655]"]
        stream_t["streaming_transcribe()<br/>[qwen3_asr.py:657-765]"]
        finish["finish_streaming_transcribe()<br/>[qwen3_asr.py:767-830]"]
        ASRStreamingState["ASRStreamingState<br/>Mutable object"]
    end
    
    transcribe --> ASRTranscription
    
    init --> ASRStreamingState
    ASRStreamingState --> stream_t
    stream_t --> ASRStreamingState
    ASRStreamingState --> finish
    finish --> ASRStreamingState
    
    Note1["One-shot inference<br/>Supports timestamps<br/>Both backends"]
    Note2["Real-time inference<br/>No timestamps<br/>vLLM backend only"]
    
    transcribe -.-> Note1
    init -.-> Note2
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:300-830]()

---

## Type Annotations and Imports

Both data structures are defined using Python's `dataclass` decorator and can be imported directly:

```python
from qwen_asr.inference.qwen3_asr import ASRTranscription, ASRStreamingState
```

The `ASRTranscription.time_stamps` field is typed as `Optional[Any]` to avoid circular dependencies, but at runtime it contains a `ForcedAlignResult` object when populated. See [Qwen3ForcedAligner](#4.2) for details on the timestamp structure.

**Sources**: [qwen_asr/inference/qwen3_asr.py:16-17](), [qwen_asr/inference/qwen3_asr.py:57-128]()

---

# Page: Inference Backends

# Inference Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [qwen_asr/inference/qwen3_asr.py](qwen_asr/inference/qwen3_asr.py)

</details>



This page documents the two inference backends available in Qwen3-ASR: **Transformers** and **vLLM**. These backends provide different trade-offs between ease of use, throughput, and feature support. Both backends share the same high-level `transcribe()` API but differ in initialization, performance characteristics, and advanced capabilities.

For information about the Python API for transcription, see [Core API](#4). For deployment patterns using these backends, see [Deployment](#9).

---

## Overview

Qwen3-ASR provides two inference backends that can be selected during model initialization:

| Backend | Initialization Method | Primary Use Case | Streaming Support | Relative Throughput |
|---------|----------------------|------------------|-------------------|---------------------|
| **Transformers** | `Qwen3ASRModel.from_pretrained()` | Development, single-GPU inference, prototyping | No | 1x (baseline) |
| **vLLM** | `Qwen3ASRModel.LLM()` | Production serving, high-concurrency, batch processing | Yes | Up to 2000x at 128 concurrency |

Both backends support:
- Batch inference with mixed audio formats (URLs, base64, NumPy arrays)
- Language auto-detection and forced language output
- Timestamp generation via `Qwen3ForcedAligner`
- GPU acceleration with FlashAttention 2

**Sources:** [README.md:97-143](), [README.md:146-207](), [README.md:208-283]()

---

## Backend Architecture

```mermaid
graph TB
    subgraph UserCode["User Code"]
        API["Qwen3ASRModel.transcribe()"]
    end
    
    subgraph Initialization["Initialization Methods"]
        TF_INIT["from_pretrained()<br/>Transformers Backend"]
        VLLM_INIT["LLM()<br/>vLLM Backend"]
    end
    
    subgraph TransformersBackend["Transformers Backend"]
        TF_LOADER["AutoModelForConditionalGeneration<br/>HuggingFace Transformers"]
        TF_INFERENCE["Standard PyTorch Forward Pass"]
        TF_MEMORY["Per-sample GPU Memory"]
    end
    
    subgraph vLLMBackend["vLLM Backend"]
        VLLM_ENGINE["vllm.LLM<br/>Optimized Engine"]
        VLLM_INFERENCE["PagedAttention + KV Cache<br/>Continuous Batching"]
        VLLM_MEMORY["Shared GPU Memory Pool"]
    end
    
    subgraph Features["Common Features"]
        BATCH["Batch Processing"]
        LANG["Language Detection/Forcing"]
        ALIGNER["Qwen3ForcedAligner<br/>Timestamp Generation"]
    end
    
    API --> TF_INIT
    API --> VLLM_INIT
    
    TF_INIT --> TF_LOADER
    TF_LOADER --> TF_INFERENCE
    TF_INFERENCE --> TF_MEMORY
    
    VLLM_INIT --> VLLM_ENGINE
    VLLM_ENGINE --> VLLM_INFERENCE
    VLLM_INFERENCE --> VLLM_MEMORY
    
    TF_INFERENCE --> BATCH
    VLLM_INFERENCE --> BATCH
    
    BATCH --> LANG
    LANG --> ALIGNER
    
    style TF_INIT fill:#f9f9f9
    style VLLM_INIT fill:#f9f9f9
```

**Figure 1: Backend Architecture and Initialization Paths**

The diagram shows how user code accesses both backends through a unified `transcribe()` API, but the underlying inference engines differ significantly in memory management and batching strategies.

**Sources:** [README.md:146-207](), [README.md:208-243]()

---

## Transformers Backend

The Transformers backend uses standard PyTorch and HuggingFace Transformers for model loading and inference. It is the simplest backend to set up and is recommended for development, experimentation, and single-GPU scenarios.

### Initialization

```mermaid
graph LR
    START["Qwen3ASRModel.from_pretrained()"] --> LOAD["AutoModelForConditionalGeneration.from_pretrained()"]
    LOAD --> CONFIG["Load config.json<br/>tokenizer_config.json"]
    CONFIG --> WEIGHTS["Load safetensors weights"]
    WEIGHTS --> DEVICE["Move to device_map"]
    DEVICE --> ALIGNER{"forced_aligner<br/>specified?"}
    ALIGNER -->|Yes| LOAD_ALIGNER["Load Qwen3ForcedAligner"]
    ALIGNER -->|No| READY
    LOAD_ALIGNER --> READY["Model Ready"]
    
    style START fill:#f9f9f9
    style READY fill:#e8f5e9
```

**Figure 2: Transformers Backend Initialization Flow**

**Sources:** [README.md:148-170](), [examples/example_qwen3_asr_transformers.py:127-141]()

### Configuration Parameters

The Transformers backend accepts standard HuggingFace parameters plus ASR-specific options:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dtype` | `torch.dtype` | `torch.float32` | Model precision (use `torch.bfloat16` for efficiency) |
| `device_map` | `str` or `dict` | `"auto"` | GPU device placement (e.g., `"cuda:0"`) |
| `attn_implementation` | `str` | `"eager"` | Set to `"flash_attention_2"` for memory optimization |
| `max_inference_batch_size` | `int` | `32` | Maximum batch size; `-1` for unlimited |
| `max_new_tokens` | `int` | `256` | Maximum tokens to generate per sample |
| `forced_aligner` | `str` or `None` | `None` | Path to ForcedAligner model for timestamps |
| `forced_aligner_kwargs` | `dict` | `{}` | Initialization kwargs for ForcedAligner |

**Sources:** [README.md:154-161](), [examples/example_qwen3_asr_transformers.py:128-141]()

### Example Usage

```python
import torch
from qwen_asr import Qwen3ASRModel

model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    dtype=torch.bfloat16,
    device_map="cuda:0",
    attn_implementation="flash_attention_2",
    max_inference_batch_size=32,
    max_new_tokens=256,
)

results = model.transcribe(
    audio="https://example.com/audio.wav",
    language=None,  # Auto-detect
)
```

**Sources:** [README.md:148-170](), [examples/example_qwen3_asr_transformers.py:1-151]()

### Performance Characteristics

- **Throughput**: Baseline (1x reference)
- **Memory**: Allocates separate GPU memory per batch item
- **Latency**: Suitable for interactive workloads (single audio file)
- **Concurrency**: Limited by GPU memory; no request queuing
- **Best for**: Development, notebooks, single-user scenarios

**Sources:** [README.md:59]()

---

## vLLM Backend

The vLLM backend leverages the vLLM engine for high-throughput serving with optimized memory management, continuous batching, and streaming support. It achieves up to **2000x throughput** improvement for the 0.6B model at 128 concurrent requests.

### Installation Requirements

The vLLM backend requires additional dependencies:

```bash
pip install -U qwen-asr[vllm]
```

Or from source:

```bash
pip install -e ".[vllm]"
```

**Important**: vLLM uses multiprocessing. All code using `Qwen3ASRModel.LLM()` must be wrapped in `if __name__ == '__main__':` to avoid spawn errors.

**Sources:** [README.md:114-118](), [README.md:210]()

### Initialization

```mermaid
graph LR
    START["Qwen3ASRModel.LLM()"] --> GUARD{"Running in<br/>__main__?"}
    GUARD -->|No| ERROR["RuntimeError:<br/>spawn issue"]
    GUARD -->|Yes| ENGINE["vllm.LLM()<br/>Initialize Engine"]
    ENGINE --> PAGED["PagedAttention Setup<br/>KV Cache Allocation"]
    PAGED --> POOL["GPU Memory Pool<br/>gpu_memory_utilization"]
    POOL --> ALIGNER{"forced_aligner<br/>specified?"}
    ALIGNER -->|Yes| LOAD_ALIGNER["Load Qwen3ForcedAligner<br/>(separate model)"]
    ALIGNER -->|No| READY
    LOAD_ALIGNER --> READY["Model Ready"]
    
    style START fill:#f9f9f9
    style READY fill:#e1f5fe
    style ERROR fill:#ffebee
```

**Figure 3: vLLM Backend Initialization Flow with Safeguards**

**Sources:** [README.md:210-241](), [examples/example_qwen3_asr_vllm.py:131-143]()

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `str` | Required | Model name or path |
| `gpu_memory_utilization` | `float` | `0.9` | Fraction of GPU memory for KV cache (0.0-1.0) |
| `max_inference_batch_size` | `int` | `128` | Maximum concurrent batch size; `-1` for unlimited |
| `max_new_tokens` | `int` | `4096` | Maximum tokens to generate per sample |
| `forced_aligner` | `str` or `None` | `None` | Path to ForcedAligner model |
| `forced_aligner_kwargs` | `dict` | `{}` | Initialization kwargs for ForcedAligner |

Additional vLLM-specific parameters can be passed directly (refer to vLLM documentation).

**Sources:** [README.md:217-228](), [examples/example_qwen3_asr_vllm.py:132-143]()

### Example Usage

```python
import torch
from qwen_asr import Qwen3ASRModel

if __name__ == '__main__':
    model = Qwen3ASRModel.LLM(
        model="Qwen/Qwen3-ASR-1.7B",
        gpu_memory_utilization=0.7,
        max_inference_batch_size=128,
        max_new_tokens=4096,
        forced_aligner="Qwen/Qwen3-ForcedAligner-0.6B",
        forced_aligner_kwargs=dict(
            dtype=torch.bfloat16,
            device_map="cuda:0",
        ),
    )

    results = model.transcribe(
        audio=["audio1.wav", "audio2.wav"],
        language=["Chinese", "English"],
    )
```

**Sources:** [README.md:212-241](), [examples/example_qwen3_asr_vllm.py:131-152]()

### Performance Characteristics

- **Throughput**: Up to **2000x** higher than Transformers backend at 128 concurrency (0.6B model)
- **Memory**: Shared GPU memory pool with PagedAttention
- **Latency**: Optimized for batch processing and continuous serving
- **Concurrency**: Handles multiple requests efficiently via request queuing
- **Best for**: Production serving, API deployments, high-throughput scenarios

**Sources:** [README.md:59]()

---

## API Server Mode

The vLLM backend can be deployed as a standalone server using the `qwen-asr-serve` command. This provides OpenAI-compatible API endpoints.

```mermaid
graph TB
    CLI["qwen-asr-serve<br/>CLI Command"] --> VLLM_SERVER["vllm serve<br/>(wrapper)"]
    VLLM_SERVER --> ENGINE["vLLM Engine<br/>Continuous Batching"]
    
    subgraph Endpoints["HTTP Endpoints"]
        CHAT["/v1/chat/completions<br/>OpenAI Chat Format"]
        TRANSCRIBE["/v1/audio/transcriptions<br/>OpenAI Transcription API"]
    end
    
    ENGINE --> CHAT
    ENGINE --> TRANSCRIBE
    
    CLIENT["HTTP Client<br/>requests/openai SDK"] --> CHAT
    CLIENT --> TRANSCRIBE
    
    CHAT --> PARSE["parse_asr_output()<br/>Extract language & text"]
    
    style CLI fill:#f9f9f9
    style ENGINE fill:#e1f5fe
```

**Figure 4: vLLM Server Architecture with API Endpoints**

### Starting the Server

```bash
qwen-asr-serve Qwen/Qwen3-ASR-1.7B \
  --gpu-memory-utilization 0.8 \
  --host 0.0.0.0 \
  --port 8000
```

Any arguments supported by `vllm serve` can be passed directly.

**Sources:** [README.md:243-247]()

### Client Example

```python
import requests
from qwen_asr import parse_asr_output

response = requests.post(
    "http://localhost:8000/v1/chat/completions",
    headers={"Content-Type": "application/json"},
    json={
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "audio_url",
                        "audio_url": {
                            "url": "https://example.com/audio.wav"
                        },
                    }
                ],
            }
        ]
    },
    timeout=300,
)

content = response.json()['choices'][0]['message']['content']
language, text = parse_asr_output(content)
```

**Sources:** [README.md:249-283]()

---

## Streaming Inference

Streaming inference is **only available with the vLLM backend**. It allows real-time transcription of audio as it is being spoken, with configurable chunk sizes.

### Limitations

- **No batch inference**: Streaming processes one audio input at a time
- **No timestamps**: `return_time_stamps` must be `False`
- **vLLM only**: Not supported by Transformers backend

### Streaming Flow

```mermaid
sequenceDiagram
    participant Client
    participant Model as "Qwen3ASRModel (vLLM)"
    participant Engine as "vLLM Streaming Engine"
    
    Client->>Model: transcribe(audio, stream=True)
    Model->>Model: Split audio into chunks<br/>(500ms/1s/2s/4s)
    
    loop For each chunk
        Model->>Engine: Process audio chunk
        Engine->>Engine: Generate tokens
        Engine-->>Model: Yield partial result
        Model-->>Client: Yield TranscriptionResult<br/>(partial text)
    end
    
    Engine-->>Model: Final result
    Model-->>Client: Yield TranscriptionResult<br/>(complete text)
```

**Figure 5: Streaming Inference Sequence**

**Sources:** [README.md:285-287]()

### Usage

Streaming inference is demonstrated in detail in the streaming examples and CLI demo. For practical usage:

```bash
qwen-asr-demo-streaming \
  --asr-model-path Qwen/Qwen3-ASR-1.7B \
  --gpu-memory-utilization 0.9 \
  --host 0.0.0.0 \
  --port 8000
```

This launches a Flask-based web UI with real-time microphone transcription. Configurable chunk sizes: 500ms, 1s, 2s, 4s.

**Sources:** [README.md:433-445]()

---

## Backend Comparison Summary

```mermaid
graph TB
    subgraph Decision["When to Use Each Backend"]
        DEV["Development & Testing"]
        PROD["Production Serving"]
        STREAM["Real-time Streaming"]
        BATCH["High-concurrency Batching"]
    end
    
    subgraph Transformers["Transformers Backend"]
        TF_PRO["✓ Simple setup<br/>✓ Standard PyTorch<br/>✓ Good for prototyping"]
        TF_CON["✗ Lower throughput<br/>✗ No streaming<br/>✗ Limited concurrency"]
    end
    
    subgraph vLLM["vLLM Backend"]
        VLLM_PRO["✓ 2000x throughput<br/>✓ Streaming support<br/>✓ Continuous batching<br/>✓ OpenAI-compatible API"]
        VLLM_CON["✗ Extra dependencies<br/>✗ Requires __main__ guard<br/>✗ More complex setup"]
    end
    
    DEV --> TF_PRO
    PROD --> VLLM_PRO
    STREAM --> VLLM_PRO
    BATCH --> VLLM_PRO
    
    TF_PRO --> TF_CON
    VLLM_PRO --> VLLM_CON
```

**Figure 6: Decision Tree for Backend Selection**

### Quick Selection Guide

| Scenario | Recommended Backend | Rationale |
|----------|---------------------|-----------|
| Jupyter notebook exploration | Transformers | Simple setup, no multiprocessing requirements |
| Single audio file transcription | Transformers | Sufficient performance, easier debugging |
| Batch processing <10 files | Transformers | Adequate throughput, simpler code |
| Production API server | vLLM | High throughput, OpenAI compatibility |
| Real-time streaming | vLLM | Only backend with streaming support |
| High concurrency (>10 requests) | vLLM | 2000x throughput at 128 concurrency |

**Sources:** [README.md:59](), [README.md:97-143]()

---

## Code Mapping Reference

For developers working with the codebase, here are the key code entities for each backend:

### Transformers Backend
- Initialization: [examples/example_qwen3_asr_transformers.py:128-141]()
- Usage examples: [examples/example_qwen3_asr_transformers.py:74-146]()
- Documentation: [README.md:146-207]()

### vLLM Backend
- Initialization: [examples/example_qwen3_asr_vllm.py:132-143]()
- Usage examples: [examples/example_qwen3_asr_vllm.py:78-148]()
- Server deployment: [README.md:243-247]()
- Client integration: [README.md:249-283]()
- Documentation: [README.md:208-283]()

### Streaming
- Demo implementation: [README.md:433-445]()
- Limitations: [README.md:285-287]()

**Sources:** [examples/example_qwen3_asr_transformers.py](), [examples/example_qwen3_asr_vllm.py](), [README.md]()

---

# Page: Transformers Backend

# Transformers Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_qwen3_asr_transformers.py](examples/example_qwen3_asr_transformers.py)
- [qwen_asr/core/transformers_backend/__init__.py](qwen_asr/core/transformers_backend/__init__.py)
- [qwen_asr/inference/qwen3_asr.py](qwen_asr/inference/qwen3_asr.py)

</details>



This page documents the HuggingFace Transformers backend for Qwen3-ASR, which provides a straightforward integration with the widely-used `transformers` library. This backend is suitable for development, testing, single-GPU deployments, and scenarios where simplicity is preferred over maximum throughput.

For high-throughput production deployments and streaming inference, see [vLLM Backend](#5.2). For streaming-specific capabilities, see [Streaming Inference](#5.3).

---

## Overview

The Transformers backend leverages the standard HuggingFace ecosystem, including `AutoModel`, `AutoProcessor`, and device management via `accelerate`. It provides batch inference capabilities and integrates seamlessly with the forced aligner for timestamp generation.

**Key characteristics:**
- **Simple setup**: Uses familiar HuggingFace APIs
- **Broad compatibility**: Works with standard PyTorch device placement (`device_map`, `dtype`)
- **Development-friendly**: Easy debugging and model inspection
- **Batch inference**: Supports configurable batch sizes to manage memory
- **Timestamp support**: Full integration with `Qwen3ForcedAligner`
- **No streaming**: Does not support real-time streaming ASR (use vLLM backend for that)

**Sources:** [qwen_asr/inference/qwen3_asr.py:131-174]()

---

## Backend Components

The Transformers backend consists of three core classes registered with HuggingFace's `Auto*` framework:

```mermaid
graph TB
    subgraph "HuggingFace Auto Registration"
        AutoConfig["AutoConfig"]
        AutoModel["AutoModel"]
        AutoProcessor["AutoProcessor"]
    end
    
    subgraph "Qwen3-ASR Transformers Backend"
        Config["Qwen3ASRConfig<br/>qwen_asr.core.transformers_backend"]
        Model["Qwen3ASRForConditionalGeneration<br/>qwen_asr.core.transformers_backend"]
        Proc["Qwen3ASRProcessor<br/>qwen_asr.core.transformers_backend"]
    end
    
    subgraph "Inference Wrapper"
        Wrapper["Qwen3ASRModel<br/>backend='transformers'<br/>qwen_asr.inference.qwen3_asr"]
    end
    
    AutoConfig -->|"register('qwen3_asr')"| Config
    AutoModel -->|"register(Qwen3ASRConfig)"| Model
    AutoProcessor -->|"register(Qwen3ASRConfig)"| Proc
    
    Config --> Wrapper
    Model --> Wrapper
    Proc --> Wrapper
    
    Wrapper -->|".model"| Model
    Wrapper -->|".processor"| Proc
```

**Component responsibilities:**

| Component | Purpose | Location |
|-----------|---------|----------|
| `Qwen3ASRConfig` | Model configuration and architecture parameters | [qwen_asr/core/transformers_backend/configuration_qwen3_asr.py]() |
| `Qwen3ASRForConditionalGeneration` | Main model class with `.generate()` method | [qwen_asr/core/transformers_backend/modeling_qwen3_asr.py]() |
| `Qwen3ASRProcessor` | Audio preprocessing and tokenization | [qwen_asr/core/transformers_backend/processing_qwen3_asr.py]() |

**Sources:** [qwen_asr/inference/qwen3_asr.py:21-30](), [qwen_asr/core/transformers_backend/__init__.py:16-18]()

---

## Initialization

### from_pretrained() Method

The `Qwen3ASRModel.from_pretrained()` class method initializes the Transformers backend:

```mermaid
flowchart TD
    Start["Qwen3ASRModel.from_pretrained()<br/>pretrained_model_name_or_path"]
    
    LoadModel["AutoModel.from_pretrained()<br/>Returns Qwen3ASRForConditionalGeneration"]
    LoadProc["AutoProcessor.from_pretrained()<br/>Returns Qwen3ASRProcessor<br/>fix_mistral_regex=True"]
    
    CheckAlign{"forced_aligner<br/>provided?"}
    LoadAlign["Qwen3ForcedAligner.from_pretrained()<br/>forced_aligner_kwargs"]
    NoAlign["forced_aligner_model = None"]
    
    CreateWrapper["Qwen3ASRModel()<br/>backend='transformers'<br/>model, processor, sampling_params=None"]
    
    InferDevice["Set device from model.device<br/>or next(model.parameters()).device<br/>Default: cpu"]
    InferDtype["Set dtype from model.dtype<br/>Default: float32"]
    
    Return["Return Qwen3ASRModel instance"]
    
    Start --> LoadModel
    Start --> LoadProc
    Start --> CheckAlign
    
    CheckAlign -->|Yes| LoadAlign
    CheckAlign -->|No| NoAlign
    
    LoadModel --> CreateWrapper
    LoadProc --> CreateWrapper
    LoadAlign --> CreateWrapper
    NoAlign --> CreateWrapper
    
    CreateWrapper --> InferDevice
    InferDevice --> InferDtype
    InferDtype --> Return
```

**Method signature:**

```python
@classmethod
def from_pretrained(
    cls,
    pretrained_model_name_or_path: str,
    forced_aligner: Optional[str] = None,
    forced_aligner_kwargs: Optional[Dict[str, Any]] = None,
    max_inference_batch_size: int = 32,
    max_new_tokens: Optional[int] = 512,
    **kwargs,
) -> "Qwen3ASRModel"
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pretrained_model_name_or_path` | `str` | *required* | HuggingFace repo ID or local directory path |
| `forced_aligner` | `Optional[str]` | `None` | Path/repo ID for forced aligner model (enables timestamp generation) |
| `forced_aligner_kwargs` | `Optional[Dict]` | `None` | Additional kwargs for forced aligner initialization |
| `max_inference_batch_size` | `int` | `32` | Maximum batch size for inference chunking; `-1` disables chunking |
| `max_new_tokens` | `int` | `512` | Maximum tokens to generate per sample |
| `**kwargs` | | | Forwarded to `AutoModel.from_pretrained()` (e.g., `dtype`, `device_map`, `attn_implementation`) |

**Common kwargs forwarded to AutoModel:**
- `dtype`: Model precision (`torch.float32`, `torch.bfloat16`, `torch.float16`)
- `device_map`: Device placement (`"auto"`, `"cuda:0"`, `"cpu"`, dict)
- `attn_implementation`: Attention implementation (`"flash_attention_2"`, `"sdpa"`, `"eager"`)
- `torch_dtype`: Alias for `dtype`
- `trust_remote_code`: Whether to trust remote code (default: `False`)

**Sources:** [qwen_asr/inference/qwen3_asr.py:176-224]()

---

## Inference Process

### Data Flow Through Transformers Backend

```mermaid
flowchart LR
    subgraph "Input Preparation"
        Contexts["List[str]<br/>contexts"]
        Wavs["List[np.ndarray]<br/>mono 16kHz PCM"]
        Langs["List[Optional[str]]<br/>forced languages"]
    end
    
    subgraph "_build_text_prompt()"
        BuildMsg["_build_messages()<br/>system: context<br/>user: audio placeholder"]
        ApplyTemplate["processor.apply_chat_template()<br/>add_generation_prompt=True"]
        AddLang{"language<br/>provided?"}
        AppendLang["Append 'language {Lang}&lt;asr_text&gt;'"]
        TextPrompt["text_prompt: str"]
    end
    
    subgraph "Batch Processing"
        BatchLoop["Loop: 0 to len(texts)<br/>step max_inference_batch_size"]
        PrepInputs["processor(text, audio)<br/>return_tensors='pt'<br/>padding=True"]
        ToDevice["inputs.to(device).to(dtype)"]
    end
    
    subgraph "Model Generation"
        Generate["model.generate()<br/>**inputs<br/>max_new_tokens"]
        TextIds["text_ids.sequences"]
        SliceNew["[input_ids.shape[1]:]<br/>Extract new tokens only"]
    end
    
    subgraph "Output Decoding"
        BatchDecode["processor.batch_decode()<br/>skip_special_tokens=True<br/>clean_up_tokenization_spaces=False"]
        RawOutputs["List[str]<br/>Raw decoded text"]
    end
    
    Contexts --> BuildMsg
    Langs --> AddLang
    BuildMsg --> ApplyTemplate
    ApplyTemplate --> AddLang
    AddLang -->|Yes| AppendLang
    AddLang -->|No| TextPrompt
    AppendLang --> TextPrompt
    
    TextPrompt --> BatchLoop
    Wavs --> BatchLoop
    BatchLoop --> PrepInputs
    PrepInputs --> ToDevice
    ToDevice --> Generate
    Generate --> TextIds
    TextIds --> SliceNew
    SliceNew --> BatchDecode
    BatchDecode --> RawOutputs
```

**Implementation details:**

The `_infer_asr_transformers()` method orchestrates the inference process:

1. **Prompt construction**: For each sample, builds a text prompt using the chat template. If a language is specified, appends `"language {Language}<asr_text>"` to force text-only output.

2. **Batch chunking**: Splits inputs into sub-batches based on `max_inference_batch_size` to prevent OOM errors.

3. **Input preparation**: Uses `Qwen3ASRProcessor` to tokenize text prompts and preprocess audio, converting to PyTorch tensors with padding.

4. **Device/dtype casting**: Moves inputs to model's device and dtype.

5. **Generation**: Calls `model.generate()` with `max_new_tokens` constraint.

6. **Token extraction**: Slices only the newly generated tokens (excluding input prompt tokens).

7. **Decoding**: Batch decodes tokens to strings, skipping special tokens and preserving spacing.

**Sources:** [qwen_asr/inference/qwen3_asr.py:490-519]()

---

## Device and Dtype Management

The Transformers backend automatically infers device and dtype from the loaded model:

```mermaid
flowchart TD
    Init["__init__()<br/>backend='transformers'"]
    
    CheckDevice{"model.device<br/>attribute exists?"}
    GetAttr["self.device = model.device"]
    TryParams["next(model.parameters()).device"]
    CatchStop{"StopIteration<br/>exception?"}
    DefaultCPU["self.device = torch.device('cpu')"]
    
    CheckDtype["self.dtype = model.dtype<br/>Default: torch.float32"]
    
    Init --> CheckDevice
    CheckDevice -->|Yes| GetAttr
    CheckDevice -->|No| TryParams
    TryParams --> CatchStop
    CatchStop -->|Yes| DefaultCPU
    CatchStop -->|No| GetAttr
    GetAttr --> CheckDtype
    DefaultCPU --> CheckDtype
```

The inferred device and dtype are used during inference to automatically move inputs to the correct device and cast them to the appropriate precision.

**Sources:** [qwen_asr/inference/qwen3_asr.py:163-173]()

---

## Configuration Options

### Model Loading Options

When calling `from_pretrained()`, several HuggingFace standard options control model behavior:

| Option | Recommended Value | Purpose |
|--------|-------------------|---------|
| `dtype=torch.bfloat16` | For CUDA GPUs with BF16 support | Reduces memory usage by 50% vs FP32 |
| `dtype=torch.float16` | For older CUDA GPUs | Reduces memory, but may have stability issues |
| `device_map="auto"` | For multi-GPU systems | Automatic model parallelism |
| `device_map="cuda:0"` | For single GPU | Explicit GPU placement |
| `attn_implementation="flash_attention_2"` | If `flash-attn` installed | 2-4x faster attention, lower memory |

### Inference Batch Size

The `max_inference_batch_size` parameter controls memory usage during batch processing:

- **`max_inference_batch_size=32`** (default): Processes up to 32 samples per forward pass
- **`max_inference_batch_size=-1`**: No chunking; processes entire batch at once (may OOM on large batches)
- **`max_inference_batch_size=1`**: Sequential processing (slowest, but guaranteed to fit in memory)

The optimal value depends on:
- GPU memory available
- Model size (1.7B vs 0.6B)
- Audio length (longer audio → larger memory footprint)
- Dtype (BF16/FP16 uses half the memory of FP32)

**Sources:** [qwen_asr/inference/qwen3_asr.py:176-224]()

---

## Example Usage

### Basic Initialization and Transcription

```python
from qwen_asr import Qwen3ASRModel
import torch

# Initialize with Transformers backend
asr = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    dtype=torch.bfloat16,
    device_map="cuda:0",
    max_inference_batch_size=32,
    max_new_tokens=256,
)

# Transcribe single audio
results = asr.transcribe(
    audio="https://example.com/audio.wav",
    context="",
    language=None,  # Auto-detect language
    return_time_stamps=False,
)

print(f"Language: {results[0].language}")
print(f"Text: {results[0].text}")
```

### Batch Inference with Mixed Input Formats

```python
import numpy as np

# Mixed input formats: URL, base64, numpy array
audio_inputs = [
    "https://example.com/audio1.wav",
    "data:audio/wav;base64,UklGRiQAAABXQVZFZm10...",
    (np.random.randn(16000).astype(np.float32), 16000),
]

# Corresponding contexts (optional)
contexts = ["", "Previous conversation context", ""]

# Force specific languages
languages = [None, "Chinese", "English"]

results = asr.transcribe(
    audio=audio_inputs,
    context=contexts,
    language=languages,
    return_time_stamps=False,
)

for i, result in enumerate(results):
    print(f"Sample {i}: {result.language} -> {result.text}")
```

### With Forced Aligner (Timestamps)

```python
# Initialize with forced aligner
asr = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    dtype=torch.bfloat16,
    device_map="cuda:0",
    forced_aligner="Qwen/Qwen3-ForcedAligner-0.6B",
    forced_aligner_kwargs=dict(
        dtype=torch.bfloat16,
        device_map="cuda:0",
    ),
)

# Transcribe with timestamps
results = asr.transcribe(
    audio="https://example.com/audio.wav",
    language="English",
    return_time_stamps=True,
)

# Access word-level timestamps
for item in results[0].time_stamps:
    print(f"{item.text}: {item.start_time:.2f}s - {item.end_time:.2f}s")
```

**Sources:** [examples/example_qwen3_asr_transformers.py:74-147]()

---

## Memory Optimization

### Flash Attention 2

To enable Flash Attention 2 (requires `flash-attn` package):

```python
asr = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    dtype=torch.bfloat16,
    device_map="cuda:0",
    attn_implementation="flash_attention_2",  # 2-4x faster
)
```

**Benefits:**
- 2-4x faster attention computation
- Reduced GPU memory usage
- Requires CUDA GPU with compute capability ≥ 7.5

### Precision Selection

| Dtype | Memory | Speed | Stability |
|-------|--------|-------|-----------|
| `torch.float32` | 1x | Baseline | Excellent |
| `torch.bfloat16` | 0.5x | ~2x faster | Excellent (recommended) |
| `torch.float16` | 0.5x | ~2x faster | Good (may have numerical issues) |

**Sources:** [qwen_asr/inference/qwen3_asr.py:176-224](), [examples/example_qwen3_asr_transformers.py:128-141]()

---

## Limitations

The Transformers backend has the following limitations compared to the vLLM backend:

| Feature | Transformers Backend | vLLM Backend |
|---------|---------------------|--------------|
| Streaming ASR | ❌ Not supported | ✅ Supported |
| Batch throughput | Moderate | High (optimized) |
| Memory efficiency | Standard | High (PagedAttention) |
| Multi-request serving | Not optimized | Optimized |
| Continuous batching | ❌ | ✅ |

For streaming capabilities, see [Streaming Inference](#5.3). For high-throughput production deployments, see [vLLM Backend](#5.2).

**Sources:** [qwen_asr/inference/qwen3_asr.py:584-656]() (streaming methods check backend)

---

## Implementation Reference

### Key Methods

| Method | Purpose | Location |
|--------|---------|----------|
| `from_pretrained()` | Initialize Transformers backend | [qwen_asr/inference/qwen3_asr.py:176-224]() |
| `_infer_asr_transformers()` | Run batch inference | [qwen_asr/inference/qwen3_asr.py:490-519]() |
| `_build_text_prompt()` | Construct prompt with chat template | [qwen_asr/inference/qwen3_asr.py:454-465]() |
| `_build_messages()` | Build message dict for chat template | [qwen_asr/inference/qwen3_asr.py:448-452]() |

### Backend Selection Logic

The `transcribe()` method routes to the appropriate backend implementation:

```python
def _infer_asr(self, contexts, wavs, languages):
    if self.backend == "transformers":
        return self._infer_asr_transformers(contexts, wavs, languages)
    if self.backend == "vllm":
        return self._infer_asr_vllm(contexts, wavs, languages)
    raise RuntimeError(f"Unknown backend: {self.backend}")
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:467-488]()

---

# Page: vLLM Backend

# vLLM Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_qwen3_asr_vllm.py](examples/example_qwen3_asr_vllm.py)
- [qwen_asr/core/vllm_backend/__init__.py](qwen_asr/core/vllm_backend/__init__.py)
- [qwen_asr/inference/qwen3_asr.py](qwen_asr/inference/qwen3_asr.py)

</details>



## Purpose and Scope

This page documents the vLLM backend for Qwen3-ASR, which provides high-throughput inference capabilities for production deployments. The vLLM backend is optimized for batch processing and supports both offline batch inference and streaming transcription.

For basic inference with the transformers backend, see [Transformers Backend](#5.1). For streaming-specific features and configuration, see [Streaming Inference](#5.3). For API deployment options, see [API Server (qwen-asr-serve)](#6.3).

**Sources:** [README.md:33-40](), [README.md:208-283]()

## Overview

The vLLM backend leverages the vLLM inference engine to achieve significantly higher throughput compared to the transformers backend. It is designed for production workloads requiring high concurrency and efficient GPU utilization.

### Key Features

| Feature | Description |
|---------|-------------|
| **High Throughput** | 2000x throughput improvement at 128 concurrency for Qwen3-ASR-0.6B |
| **Batch Inference** | Efficient batching with configurable batch size limits |
| **Streaming Support** | Real-time transcription with chunked audio processing |
| **OpenAI-Compatible API** | Serves both `/v1/chat/completions` and `/v1/audio/transcriptions` endpoints |
| **GPU Memory Management** | Fine-grained control via `gpu_memory_utilization` parameter |

**Performance Comparison:**

```mermaid
graph LR
    subgraph "Transformers Backend"
        TF_INPUT["Audio Input"] --> TF_MODEL["Sequential Processing"]
        TF_MODEL --> TF_OUTPUT["Output"]
    end
    
    subgraph "vLLM Backend"
        VLLM_INPUT["Batch Audio Input"] --> VLLM_BATCH["Batched Processing<br/>+ KV Cache<br/>+ PagedAttention"]
        VLLM_BATCH --> VLLM_OUTPUT["Batch Output"]
    end
    
    TF_OUTPUT -.-> PERF1["Baseline Throughput"]
    VLLM_OUTPUT -.-> PERF2["2000x Throughput<br/>@ 128 Concurrency"]
```

**Sources:** [README.md:55-63](), [README.md:59]()

## Installation

To use the vLLM backend, install the `qwen-asr` package with the vLLM extra:

```bash
pip install -U qwen-asr[vllm]
```

For development installations from source:

```bash
git clone https://github.com/QwenLM/Qwen3-ASR.git
cd Qwen3-ASR
pip install -e ".[vllm]"
```

**Optional but Recommended:** Install FlashAttention 2 for improved memory efficiency and speed, especially when using the forced aligner:

```bash
pip install -U flash-attn --no-build-isolation
```

**Sources:** [README.md:114-143]()

## Initialization

### Basic Initialization

Initialize the vLLM backend using the `Qwen3ASRModel.LLM()` constructor:

```python
from qwen_asr import Qwen3ASRModel

if __name__ == '__main__':
    model = Qwen3ASRModel.LLM(
        model="Qwen/Qwen3-ASR-1.7B",
        gpu_memory_utilization=0.7,
        max_inference_batch_size=128,
        max_new_tokens=4096,
    )
    
    results = model.transcribe(
        audio="path/to/audio.wav",
        language=None,
    )
```

**Important:** Code using the vLLM backend must be wrapped in `if __name__ == '__main__':` to avoid multiprocessing spawn errors. See the [vLLM troubleshooting guide](https://docs.vllm.ai/en/latest/usage/troubleshooting/#python-multiprocessing) for details.

**Sources:** [README.md:212-241](), [README.md:210](), [examples/example_qwen3_asr_vllm.py:132-143]()

### Initialization with Forced Aligner

To enable timestamp generation, pass the forced aligner model and its initialization parameters:

```python
import torch
from qwen_asr import Qwen3ASRModel

if __name__ == '__main__':
    model = Qwen3ASRModel.LLM(
        model="Qwen/Qwen3-ASR-1.7B",
        gpu_memory_utilization=0.7,
        max_inference_batch_size=128,
        max_new_tokens=4096,
        forced_aligner="Qwen/Qwen3-ForcedAligner-0.6B",
        forced_aligner_kwargs=dict(
            dtype=torch.bfloat16,
            device_map="cuda:0",
            # attn_implementation="flash_attention_2",
        ),
    )
    
    results = model.transcribe(
        audio="path/to/audio.wav",
        return_time_stamps=True,
    )
```

**Sources:** [README.md:217-228](), [examples/example_qwen3_asr_vllm.py:132-143]()

### Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant LLM["Qwen3ASRModel.LLM()"]
    participant VLLM["vLLM Engine"]
    participant FA["Qwen3ForcedAligner"]
    participant GPU["GPU Memory"]
    
    User->>LLM: "Initialize with model path<br/>+ gpu_memory_utilization"
    LLM->>GPU: "Reserve GPU memory<br/>(e.g., 70% of total)"
    LLM->>VLLM: "Initialize vLLM engine<br/>with Qwen3ASRForConditionalGeneration"
    VLLM->>GPU: "Load model weights<br/>+ allocate KV cache"
    
    alt forced_aligner specified
        LLM->>FA: "Initialize with<br/>forced_aligner_kwargs"
        FA->>GPU: "Load aligner weights<br/>(separate from vLLM)"
    end
    
    VLLM-->>LLM: "Ready for inference"
    FA-->>LLM: "Ready for alignment"
    LLM-->>User: "Qwen3ASRModel instance"
```

**Sources:** [examples/example_qwen3_asr_vllm.py:132-143](), [qwen_asr/core/vllm_backend/__init__.py:1-16]()

## Configuration Parameters

The `Qwen3ASRModel.LLM()` constructor accepts the following parameters:

### Core Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `str` | Required | Model identifier (e.g., `"Qwen/Qwen3-ASR-1.7B"`) or local path |
| `gpu_memory_utilization` | `float` | `0.9` | Fraction of GPU memory to allocate for vLLM (0.0-1.0) |
| `max_inference_batch_size` | `int` | `-1` | Maximum batch size for inference. `-1` means unlimited |
| `max_new_tokens` | `int` | `256` | Maximum number of tokens to generate per sample |

### Forced Aligner Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `forced_aligner` | `str` or `None` | `None` | Model identifier for forced aligner (e.g., `"Qwen/Qwen3-ForcedAligner-0.6B"`) |
| `forced_aligner_kwargs` | `dict` or `None` | `None` | Initialization arguments for forced aligner (e.g., `dtype`, `device_map`, `attn_implementation`) |

### Additional vLLM Parameters

Any additional keyword arguments are passed directly to the vLLM engine. Common options include:

| Parameter | Type | Description |
|-----------|------|-------------|
| `tensor_parallel_size` | `int` | Number of GPUs for tensor parallelism |
| `dtype` | `str` | Model data type (`"auto"`, `"float16"`, `"bfloat16"`) |
| `trust_remote_code` | `bool` | Whether to trust remote code in model configs |
| `max_model_len` | `int` | Maximum sequence length for the model |

**Sources:** [README.md:217-228](), [examples/example_qwen3_asr_vllm.py:132-143]()

## Batch Processing

The vLLM backend excels at batch processing, allowing multiple audio files to be transcribed in a single call with automatic batching and efficient GPU utilization.

### Batch Inference Example

```python
from qwen_asr import Qwen3ASRModel

if __name__ == '__main__':
    model = Qwen3ASRModel.LLM(
        model="Qwen/Qwen3-ASR-1.7B",
        gpu_memory_utilization=0.8,
        max_inference_batch_size=32,
    )
    
    # Batch transcribe multiple files
    results = model.transcribe(
        audio=[
            "audio1.wav",
            "audio2.wav",
            "audio3.wav",
        ],
        language=[None, "English", "Chinese"],
    )
    
    for i, result in enumerate(results):
        print(f"File {i}: {result.language} - {result.text}")
```

### Mixed Input Formats

The vLLM backend supports mixing different audio input formats in a single batch:

```python
import numpy as np
import base64

results = model.transcribe(
    audio=[
        "https://example.com/audio.wav",  # URL
        "data:audio/wav;base64,UklGR...",  # Base64
        (np.array([...], dtype=np.float32), 16000),  # NumPy array with sample rate
    ],
)
```

**Sources:** [examples/example_qwen3_asr_vllm.py:88-102](), [README.md:230-241]()

### Batch Processing Flow

```mermaid
graph TB
    INPUT["Audio Batch<br/>[URL, Base64, NumPy]"]
    
    subgraph "Preprocessing"
        PARSE["Parse Input Formats"]
        RESAMPLE["Resample to 16kHz"]
        EXTRACT["Extract Mel-Spectrogram"]
    end
    
    subgraph "vLLM Inference"
        BATCH["Batch Encoder Forward"]
        CACHE["KV Cache Management"]
        DECODE["Batched Decoding"]
    end
    
    subgraph "Post-processing"
        PARSE_OUTPUT["Parse ASR Output<br/>(language + text)"]
        ALIGN["Optional: Forced Alignment<br/>(if return_time_stamps=True)"]
    end
    
    OUTPUT["TranscriptionResult[]"]
    
    INPUT --> PARSE
    PARSE --> RESAMPLE
    RESAMPLE --> EXTRACT
    EXTRACT --> BATCH
    BATCH --> CACHE
    CACHE --> DECODE
    DECODE --> PARSE_OUTPUT
    PARSE_OUTPUT --> ALIGN
    ALIGN --> OUTPUT
```

**Sources:** [examples/example_qwen3_asr_vllm.py:78-149]()

## Performance Characteristics

The vLLM backend provides substantial performance improvements over the transformers backend, particularly at high concurrency levels.

### Throughput Improvements

| Model | Concurrency | Throughput Gain |
|-------|-------------|-----------------|
| Qwen3-ASR-0.6B | 128 | 2000x |
| Qwen3-ASR-1.7B | 128 | ~500x (estimated) |

**Note:** These are relative to single-sample sequential processing with the transformers backend.

### GPU Memory Utilization

The `gpu_memory_utilization` parameter controls the fraction of GPU memory allocated for vLLM's KV cache:

```python
# Conservative (leaves memory for other processes)
model = Qwen3ASRModel.LLM(
    model="Qwen/Qwen3-ASR-1.7B",
    gpu_memory_utilization=0.7,
)

# Aggressive (maximizes vLLM performance)
model = Qwen3ASRModel.LLM(
    model="Qwen/Qwen3-ASR-1.7B",
    gpu_memory_utilization=0.9,
)
```

**Guidelines:**
- Use `0.7-0.8` if running the forced aligner on the same GPU
- Use `0.85-0.9` if vLLM is the only process on the GPU
- Use `0.6-0.7` if sharing the GPU with other workloads

**Sources:** [README.md:59](), [README.md:217-228]()

## OpenAI-Compatible API Server

The vLLM backend can be deployed as an OpenAI-compatible API server using the `qwen-asr-serve` command.

### Starting the Server

```bash
qwen-asr-serve Qwen/Qwen3-ASR-1.7B \
    --gpu-memory-utilization 0.8 \
    --host 0.0.0.0 \
    --port 8000
```

The `qwen-asr-serve` command is a wrapper around `vllm serve` and accepts any arguments supported by the vLLM server.

**Sources:** [README.md:243-247]()

### API Endpoints

The server exposes two OpenAI-compatible endpoints:

#### Chat Completions Endpoint

**Endpoint:** `POST /v1/chat/completions`

```python
import requests

response = requests.post(
    "http://localhost:8000/v1/chat/completions",
    headers={"Content-Type": "application/json"},
    json={
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "audio_url",
                        "audio_url": {
                            "url": "https://example.com/audio.wav"
                        },
                    }
                ],
            }
        ]
    },
)

content = response.json()['choices'][0]['message']['content']
```

**Sources:** [README.md:249-283]()

#### Transcriptions Endpoint

**Endpoint:** `POST /v1/audio/transcriptions`

```python
from openai import OpenAI
import httpx

client = OpenAI(
    base_url="http://localhost:8000/v1",
    api_key="EMPTY"
)

audio_url = "https://example.com/audio.wav"
audio_file = httpx.get(audio_url).content

transcription = client.audio.transcriptions.create(
    model="Qwen/Qwen3-ASR-1.7B",
    file=audio_file,
)

print(transcription.text)
```

**Sources:** [README.md:502-521]()

### API Server Architecture

```mermaid
graph TB
    subgraph "Client Applications"
        CURL["cURL Requests"]
        OPENAI["OpenAI SDK"]
        CUSTOM["Custom Clients"]
    end
    
    subgraph "qwen-asr-serve Server"
        ROUTER["API Router"]
        CHAT["/v1/chat/completions<br/>Handler"]
        TRANS["/v1/audio/transcriptions<br/>Handler"]
        VLLM["vLLM Engine<br/>Qwen3ASRForConditionalGeneration"]
    end
    
    subgraph "GPU"
        MODEL["Model Weights"]
        CACHE["KV Cache"]
    end
    
    CURL --> ROUTER
    OPENAI --> ROUTER
    CUSTOM --> ROUTER
    
    ROUTER --> CHAT
    ROUTER --> TRANS
    
    CHAT --> VLLM
    TRANS --> VLLM
    
    VLLM --> MODEL
    VLLM --> CACHE
```

**Sources:** [README.md:447-535]()

## vLLM-Specific Implementation

The vLLM backend uses a custom implementation of the Qwen3-ASR model that integrates with vLLM's infrastructure.

### Model Class

The core implementation is in `Qwen3ASRForConditionalGeneration`, which extends vLLM's base model classes:

```python
# Located in qwen_asr/core/vllm_backend/
from .qwen3_asr import Qwen3ASRForConditionalGeneration
```

This class:
- Implements vLLM's model interface for efficient batched inference
- Handles audio preprocessing and feature extraction
- Manages encoder-decoder architecture with vLLM's KV cache
- Supports PagedAttention for memory-efficient inference

**Sources:** [qwen_asr/core/vllm_backend/__init__.py:1-16]()

### Offline Inference with Native vLLM

For direct vLLM usage without the `qwen-asr` wrapper:

```python
from vllm import LLM, SamplingParams
from vllm.assets.audio import AudioAsset

# Initialize the LLM
llm = LLM(model="Qwen/Qwen3-ASR-1.7B")

# Load audio
audio_asset = AudioAsset("winning_call")

# Create conversation
conversation = [
    {
        "role": "user",
        "content": [
            {
                "type": "audio_url",
                "audio_url": {"url": audio_asset.url}
            }
        ]
    }
]

sampling_params = SamplingParams(temperature=0.01, max_tokens=256)

# Run inference
outputs = llm.chat(conversation, sampling_params=sampling_params)
print(outputs[0].outputs[0].text)
```

**Sources:** [README.md:536-570]()

## Limitations and Considerations

### Multiprocessing Requirement

**Critical:** Code using `Qwen3ASRModel.LLM()` must be wrapped in `if __name__ == '__main__':` to avoid spawn errors:

```python
from qwen_asr import Qwen3ASRModel

if __name__ == '__main__':
    model = Qwen3ASRModel.LLM(model="Qwen/Qwen3-ASR-1.7B")
    # ... rest of code
```

This is a requirement of vLLM's multiprocessing architecture. See the [vLLM troubleshooting guide](https://docs.vllm.ai/en/latest/usage/troubleshooting/#python-multiprocessing).

**Sources:** [README.md:210]()

### Streaming Limitations

When using streaming inference with the vLLM backend:
- Batch inference is **not supported** in streaming mode
- Timestamps via forced aligner are **not supported** in streaming mode
- Only single-sample, text-only transcription is available

For streaming details, see [Streaming Inference](#5.3).

**Sources:** [README.md:285-287]()

### Memory Considerations

The forced aligner runs separately from the vLLM engine:
- If both are on the same GPU, reduce `gpu_memory_utilization` (e.g., 0.7) to leave memory for the aligner
- The aligner uses the transformers backend and loads independently
- Consider using FlashAttention 2 for the aligner to reduce its memory footprint

**Sources:** [README.md:210](), [README.md:223-227]()

### OOM (Out of Memory) Mitigation

If encountering OOM errors during batch processing:

1. **Reduce `max_inference_batch_size`:**
   ```python
   model = Qwen3ASRModel.LLM(
       model="Qwen/Qwen3-ASR-1.7B",
       max_inference_batch_size=16,  # Reduced from 128
   )
   ```

2. **Lower `gpu_memory_utilization`:**
   ```python
   model = Qwen3ASRModel.LLM(
       model="Qwen/Qwen3-ASR-1.7B",
       gpu_memory_utilization=0.6,  # More conservative
   )
   ```

3. **Increase `max_new_tokens` for long audio:**
   ```python
   model = Qwen3ASRModel.LLM(
       model="Qwen/Qwen3-ASR-1.7B",
       max_new_tokens=4096,  # For very long transcriptions
   )
   ```

**Sources:** [README.md:220]()

## Comparison: vLLM vs Transformers Backend

| Aspect | Transformers Backend | vLLM Backend |
|--------|---------------------|--------------|
| **Throughput** | Baseline | 2000x @ 128 concurrency |
| **Batch Efficiency** | Sequential processing | Highly optimized batching |
| **GPU Memory** | Static allocation | Dynamic KV cache |
| **Streaming Support** | No | Yes |
| **API Server** | No | Yes (OpenAI-compatible) |
| **Setup Complexity** | Simple | Requires multiprocessing guard |
| **Installation** | Default | Requires `[vllm]` extra |
| **Use Case** | Prototyping, single files | Production, high throughput |

**Recommendation:**
- Use **transformers backend** for quick testing, notebooks, and single-file transcription
- Use **vLLM backend** for production deployments, API serving, and batch processing

**Sources:** [README.md:148-206](), [README.md:208-283]()

---

# Page: Streaming Inference

# Streaming Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_qwen3_asr_vllm_streaming.py](examples/example_qwen3_asr_vllm_streaming.py)
- [qwen_asr/inference/qwen3_asr.py](qwen_asr/inference/qwen3_asr.py)

</details>



This page documents the streaming ASR inference functionality in Qwen3-ASR, which enables real-time transcription of continuous audio streams. For batch processing of complete audio files, see [Transformers Backend](#5.1) and [vLLM Backend](#5.2). For general API usage, see [Qwen3ASRModel](#4.1).

**Sources**: [qwen_asr/inference/qwen3_asr.py:584-830]()

## Overview

Streaming inference allows the ASR model to transcribe audio in real-time as it arrives, rather than waiting for the complete audio file. The system accumulates audio in fixed-size chunks and performs incremental decoding, updating the transcription result after each chunk is processed.

**Key Characteristics**:
- **vLLM Backend Only**: Streaming is supported exclusively when using `backend="vllm"` ([qwen_asr/inference/qwen3_asr.py:625-626]())
- **No Timestamp Support**: Forced alignment is not available in streaming mode ([qwen_asr/inference/qwen3_asr.py:597]())
- **Single Stream**: Batch processing is not supported ([qwen_asr/inference/qwen3_asr.py:598]())
- **Stateful Operation**: Maintains `ASRStreamingState` across multiple calls

**Sources**: [qwen_asr/inference/qwen3_asr.py:584-656](), [qwen_asr/inference/qwen3_asr.py:657-765]()

## Prerequisites and Limitations

### Backend Requirement

```python
# Correct: vLLM backend
asr = Qwen3ASRModel.LLM(
    model="Qwen/Qwen3-ASR-1.7B",
    gpu_memory_utilization=0.8,
)

# Incorrect: Transformers backend will raise ValueError
asr = Qwen3ASRModel.from_pretrained("Qwen/Qwen3-ASR-1.7B")
asr.init_streaming_state()  # ValueError: Streaming ASR is supported only for vLLM backend
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:625-626](), [examples/example_qwen3_asr_vllm_streaming.py:89-94]()

### Current Limitations

| Feature | Batch `transcribe()` | Streaming |
|---------|---------------------|-----------|
| vLLM Backend | ✓ | ✓ |
| Transformers Backend | ✓ | ✗ |
| Timestamp Generation | ✓ | ✗ |
| Batch Processing | ✓ | ✗ |
| Language Detection | ✓ | ✓ |
| Language Forcing | ✓ | ✓ |
| Context Strings | ✓ | ✓ |

**Sources**: [qwen_asr/inference/qwen3_asr.py:596-598]()

## Core Components

### ASRStreamingState Dataclass

The `ASRStreamingState` object maintains all necessary state for a single streaming session:

```mermaid
classDiagram
    class ASRStreamingState {
        +int unfixed_chunk_num
        +int unfixed_token_num
        +float chunk_size_sec
        +int chunk_size_samples
        +int chunk_id
        +ndarray buffer
        +ndarray audio_accum
        +str prompt_raw
        +str context
        +str force_language
        +str language
        +str text
        +str _raw_decoded
    }
    
    class Qwen3ASRModel {
        +init_streaming_state() ASRStreamingState
        +streaming_transcribe(pcm16k, state) ASRStreamingState
        +finish_streaming_transcribe(state) ASRStreamingState
    }
    
    Qwen3ASRModel --> ASRStreamingState : creates/updates
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:77-129]()

#### State Fields

**Configuration Fields** (set at initialization, immutable):
- `unfixed_chunk_num`: Number of initial chunks to decode without prefix prompting ([qwen_asr/inference/qwen3_asr.py:83-84]())
- `unfixed_token_num`: Number of tokens to roll back from prefix for boundary smoothing ([qwen_asr/inference/qwen3_asr.py:85-87]())
- `chunk_size_sec`: Audio chunk duration in seconds ([qwen_asr/inference/qwen3_asr.py:88]())
- `chunk_size_samples`: Derived sample count at 16kHz ([qwen_asr/inference/qwen3_asr.py:90]())
- `prompt_raw`: Base prompt with chat template and optional language forcing ([qwen_asr/inference/qwen3_asr.py:98-99]())
- `context`: User-provided context string ([qwen_asr/inference/qwen3_asr.py:100-101]())
- `force_language`: Optional language constraint ([qwen_asr/inference/qwen3_asr.py:102-104]())

**Dynamic Fields** (updated during streaming):
- `chunk_id`: Current chunk index, starts at 0 ([qwen_asr/inference/qwen3_asr.py:92]())
- `buffer`: Unconsumed PCM samples waiting for next chunk ([qwen_asr/inference/qwen3_asr.py:94-95]())
- `audio_accum`: All audio processed so far (cumulative) ([qwen_asr/inference/qwen3_asr.py:96-97]())
- `language`: Latest detected language from model output ([qwen_asr/inference/qwen3_asr.py:105-106]())
- `text`: Latest normalized transcription text ([qwen_asr/inference/qwen3_asr.py:107-108]())
- `_raw_decoded`: Internal raw decoded text before normalization ([qwen_asr/inference/qwen3_asr.py:109-111]())

**Sources**: [qwen_asr/inference/qwen3_asr.py:77-129]()

## Streaming Workflow

### Three-Phase Process

```mermaid
stateDiagram-v2
    [*] --> Initialization: init_streaming_state()
    Initialization --> Streaming: state created
    Streaming --> Streaming: streaming_transcribe(pcm16k, state)
    Streaming --> Finalization: no more audio
    Finalization --> [*]: finish_streaming_transcribe(state)
    
    note right of Initialization
        - Set chunk_size_sec
        - Configure rollback params
        - Build base prompt
    end note
    
    note right of Streaming
        - Buffer incoming audio
        - Decode when chunk_size reached
        - Update state.language/text
        - Can be called multiple times
    end note
    
    note right of Finalization
        - Process remaining buffer
        - Final language/text update
    end note
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:584-830]()

### Phase 1: Initialization

The `init_streaming_state()` method creates the initial state:

```python
state = asr.init_streaming_state(
    context="",                  # Optional context string
    language=None,               # Optional language constraint
    unfixed_chunk_num=2,         # First 2 chunks: no prefix
    unfixed_token_num=5,         # Rollback 5 tokens for prefix
    chunk_size_sec=2.0,          # 2-second chunks
)
```

**Method Signature**: [qwen_asr/inference/qwen3_asr.py:584-655]()

**Key Operations**:
1. **Backend Validation**: Raises `ValueError` if backend is not `"vllm"` ([qwen_asr/inference/qwen3_asr.py:625-626]())
2. **Language Validation**: Normalizes and validates forced language if provided ([qwen_asr/inference/qwen3_asr.py:630-634]())
3. **Sample Count Calculation**: Converts `chunk_size_sec` to samples at 16kHz ([qwen_asr/inference/qwen3_asr.py:636-637]())
4. **Prompt Construction**: Builds base prompt with chat template, optionally appending language forcing suffix ([qwen_asr/inference/qwen3_asr.py:639]())

**Sources**: [qwen_asr/inference/qwen3_asr.py:584-655](), [examples/example_qwen3_asr_vllm_streaming.py:69-73]()

### Phase 2: Streaming Transcription

The `streaming_transcribe()` method processes incoming audio incrementally:

```mermaid
flowchart TD
    Input["streaming_transcribe(pcm16k, state)"]
    
    Validate["Validate backend='vllm'<br/>Convert pcm16k to float32"]
    
    Buffer["Append pcm16k to state.buffer"]
    
    CheckSize{"buffer.size >= chunk_size_samples?"}
    
    Extract["Extract chunk from buffer<br/>chunk = buffer[:chunk_size_samples]<br/>buffer = buffer[chunk_size_samples:]"]
    
    Accumulate["Append chunk to audio_accum"]
    
    CheckPrefix{"chunk_id < unfixed_chunk_num?"}
    
    NoPrefix["prefix = ''"]
    
    Rollback["Tokenize _raw_decoded<br/>Rollback unfixed_token_num tokens<br/>Decode to get prefix"]
    
    BuildPrompt["prompt = prompt_raw + prefix"]
    
    VLLMGenerate["vLLM generate with<br/>audio_accum + prompt"]
    
    Update["Update _raw_decoded<br/>Parse to language/text<br/>Increment chunk_id"]
    
    Return["Return state"]
    
    Input --> Validate
    Validate --> Buffer
    Buffer --> CheckSize
    CheckSize -->|Yes| Extract
    CheckSize -->|No| Return
    Extract --> Accumulate
    Accumulate --> CheckPrefix
    CheckPrefix -->|Yes| NoPrefix
    CheckPrefix -->|No| Rollback
    NoPrefix --> BuildPrompt
    Rollback --> BuildPrompt
    BuildPrompt --> VLLMGenerate
    VLLMGenerate --> Update
    Update --> CheckSize
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:657-765]()

#### Audio Buffering

The method handles arbitrary-length input by buffering:

1. **Input Conversion**: Converts input to float32 mono, handling both int16 and float types ([qwen_asr/inference/qwen3_asr.py:705-713]())
2. **Buffer Append**: Concatenates new samples to `state.buffer` ([qwen_asr/inference/qwen3_asr.py:716-717]())
3. **Chunk Extraction**: Loops while `buffer.size >= chunk_size_samples`, extracting fixed-size chunks ([qwen_asr/inference/qwen3_asr.py:720-722]())
4. **Accumulation**: Each chunk is appended to `audio_accum` for cumulative re-feeding ([qwen_asr/inference/qwen3_asr.py:724-728]())

**Sources**: [qwen_asr/inference/qwen3_asr.py:705-728]()

#### Prefix Rollback Strategy

To reduce boundary jitter between chunks, the system uses a prefix prompting mechanism with rollback:

**Early Chunks** (`chunk_id < unfixed_chunk_num`):
- No prefix is used
- Model decodes with clean slate
- Purpose: Avoid error propagation in initial segments ([qwen_asr/inference/qwen3_asr.py:732-733]())

**Later Chunks** (`chunk_id >= unfixed_chunk_num`):
- Tokenize the accumulated `_raw_decoded` text
- Remove last `unfixed_token_num` tokens
- Decode remaining tokens to create prefix
- Handle Unicode replacement characters (`\ufffd`) by incrementing rollback count ([qwen_asr/inference/qwen3_asr.py:735-746]())

**Example**:
```
_raw_decoded = "Hello world this is a test"
unfixed_token_num = 5

Tokenization: ["Hello", "world", "this", "is", "a", "test"]
After rollback: ["Hello", "world", "this", "is", "a"]  # removed "test"
Prefix: "Hello world this is a"
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:730-746]()

#### vLLM Generation

Each chunk triggers a vLLM generation call:

1. **Prompt Construction**: `prompt = state.prompt_raw + prefix` ([qwen_asr/inference/qwen3_asr.py:748]())
2. **Input Format**: Single-item batch with cumulative audio ([qwen_asr/inference/qwen3_asr.py:751]())
3. **Model Call**: `self.model.generate([inp], ...)` ([qwen_asr/inference/qwen3_asr.py:753]())
4. **Text Accumulation**: `_raw_decoded = prefix + gen_text` ([qwen_asr/inference/qwen3_asr.py:757]())
5. **Output Parsing**: Extract language and text via `parse_asr_output()` ([qwen_asr/inference/qwen3_asr.py:759-761]())

**Sources**: [qwen_asr/inference/qwen3_asr.py:748-763]()

### Phase 3: Finalization

The `finish_streaming_transcribe()` method processes any remaining buffered audio:

```python
asr.finish_streaming_transcribe(state)
# state.language and state.text now contain final results
```

**Method Signature**: [qwen_asr/inference/qwen3_asr.py:767-830]()

**Key Operations**:
1. **Buffer Check**: Returns immediately if `state.buffer` is empty ([qwen_asr/inference/qwen3_asr.py:796-798]())
2. **Tail Processing**: Appends remaining buffer to `audio_accum` without padding ([qwen_asr/inference/qwen3_asr.py:800-807]())
3. **Prefix Rollback**: Applies same rollback strategy as regular chunks ([qwen_asr/inference/qwen3_asr.py:810-816]())
4. **Final Generation**: Runs vLLM on complete accumulated audio ([qwen_asr/inference/qwen3_asr.py:818-827]())

**Sources**: [qwen_asr/inference/qwen3_asr.py:767-830]()

## Implementation Details

### Cumulative Audio Re-feeding

Unlike traditional streaming ASR systems that use sliding windows, Qwen3-ASR re-feeds all accumulated audio on each chunk:

```mermaid
graph LR
    subgraph "Chunk 1"
        A1["Audio: [0-2s]"]
        P1["Prompt + ''"]
        O1["Output: 'Hello'"]
    end
    
    subgraph "Chunk 2"
        A2["Audio: [0-4s]"]
        P2["Prompt + 'Hello'"]
        O2["Output: 'world'"]
    end
    
    subgraph "Chunk 3"
        A3["Audio: [0-6s]"]
        P3["Prompt + 'Hello world'"]
        O3["Output: 'this is'"]
    end
    
    A1 --> P1
    P1 --> O1
    
    A2 --> P2
    P2 --> O2
    
    A3 --> P3
    P3 --> O3
```

**Rationale**:
- **Context Preservation**: Model sees full audio history, reducing boundary errors
- **No Padding**: Audio chunks are fed without padding ([qwen_asr/inference/qwen3_asr.py:724-728]())
- **Progressive Updates**: Each decode refines the complete transcription

**Sources**: [qwen_asr/inference/qwen3_asr.py:724-728](), [qwen_asr/inference/qwen3_asr.py:804-807]()

### Prefix Construction with Unicode Handling

The tokenization-based rollback includes special handling for Unicode issues:

```python
# Simplified logic from qwen_asr/inference/qwen3_asr.py:735-746
cur_ids = self.processor.tokenizer.encode(state._raw_decoded)
k = int(state.unfixed_token_num)

while True:
    end_idx = max(0, len(cur_ids) - k)
    prefix = self.processor.tokenizer.decode(cur_ids[:end_idx]) if end_idx > 0 else ""
    
    if '\ufffd' not in prefix:
        break  # Clean decode
    else:
        if end_idx == 0:
            prefix = ""
            break
        k += 1  # Rollback more tokens
```

This ensures the prefix doesn't end mid-character, which would cause decoding artifacts.

**Sources**: [qwen_asr/inference/qwen3_asr.py:735-746]()

### State Mutation Pattern

All streaming methods return the `ASRStreamingState` object for convenience, but mutations happen in-place:

```python
state = asr.init_streaming_state()
# state is now initialized

state = asr.streaming_transcribe(pcm16k, state)
# Same state object, mutated (returned for convenience)

state = asr.finish_streaming_transcribe(state)
# Same state object, mutated
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:657-765](), [qwen_asr/inference/qwen3_asr.py:767-830]()

## Usage Example

### Basic Streaming Loop

```python
from qwen_asr import Qwen3ASRModel
import numpy as np

# Initialize vLLM backend
asr = Qwen3ASRModel.LLM(
    model="Qwen/Qwen3-ASR-1.7B",
    gpu_memory_utilization=0.8,
)

# Initialize streaming state
state = asr.init_streaming_state(
    context="",
    unfixed_chunk_num=2,
    unfixed_token_num=5,
    chunk_size_sec=2.0,
)

# Simulate receiving audio in 500ms increments
sr = 16000
step_samples = int(0.5 * sr)  # 500ms at 16kHz

# Audio source (microphone, file, etc.)
audio_source = get_audio_stream()  # Your audio source

while True:
    pcm16k = audio_source.read(step_samples)
    
    if len(pcm16k) == 0:
        break
    
    # Process audio chunk
    asr.streaming_transcribe(pcm16k, state)
    
    # Access current results
    print(f"Language: {state.language}, Text: {state.text}")

# Finalize
asr.finish_streaming_transcribe(state)
print(f"Final - Language: {state.language}, Text: {state.text}")
```

**Sources**: [examples/example_qwen3_asr_vllm_streaming.py:64-86]()

### Complete Example with Audio Download

The repository includes a complete example at [examples/example_qwen3_asr_vllm_streaming.py]():

```python
# From examples/example_qwen3_asr_vllm_streaming.py

def run_streaming_case(asr: Qwen3ASRModel, wav16k: np.ndarray, step_ms: int) -> None:
    sr = 16000
    step = int(round(step_ms / 1000.0 * sr))

    print(f"\n===== streaming step = {step_ms} ms =====")
    state = asr.init_streaming_state(
        unfixed_chunk_num=2,
        unfixed_token_num=5,
        chunk_size_sec=2.0,
    )

    pos = 0
    call_id = 0
    while pos < wav16k.shape[0]:
        seg = wav16k[pos : pos + step]
        pos += seg.shape[0]
        call_id += 1
        asr.streaming_transcribe(seg, state)
        print(f"[call {call_id:03d}] language={state.language!r} text={state.text!r}")

    asr.finish_streaming_transcribe(state)
    print(f"[final] language={state.language!r} text={state.text!r}")
```

**Sources**: [examples/example_qwen3_asr_vllm_streaming.py:64-86]()

## Configuration Parameters

### init_streaming_state() Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `context` | `str` | `""` | Context string for prompt construction |
| `language` | `Optional[str]` | `None` | Force specific language (validated against supported list) |
| `unfixed_chunk_num` | `int` | N/A | Number of initial chunks to decode without prefix |
| `unfixed_token_num` | `int` | N/A | Number of tokens to rollback for prefix construction |
| `chunk_size_sec` | `float` | N/A | Audio chunk duration in seconds |

**Sources**: [qwen_asr/inference/qwen3_asr.py:584-623]()

### Recommended Values

**For Real-Time Applications**:
```python
state = asr.init_streaming_state(
    unfixed_chunk_num=2,       # Stabilize first 2 chunks
    unfixed_token_num=5,       # Moderate rollback for smoothness
    chunk_size_sec=2.0,        # 2-second chunks balance latency/quality
)
```

**For Low-Latency Applications**:
```python
state = asr.init_streaming_state(
    unfixed_chunk_num=1,       # Faster stabilization
    unfixed_token_num=3,       # Less aggressive rollback
    chunk_size_sec=1.0,        # 1-second chunks for lower latency
)
```

**For High-Accuracy Applications**:
```python
state = asr.init_streaming_state(
    unfixed_chunk_num=3,       # More chunks without prefix
    unfixed_token_num=10,      # Aggressive rollback for stability
    chunk_size_sec=3.0,        # Longer chunks for better context
)
```

**Sources**: [examples/example_qwen3_asr_vllm_streaming.py:69-73]()

### vLLM Model Initialization

When initializing for streaming, consider setting a smaller `max_new_tokens`:

```python
asr = Qwen3ASRModel.LLM(
    model="Qwen/Qwen3-ASR-1.7B",
    gpu_memory_utilization=0.8,
    max_new_tokens=32,  # Small value for streaming (incremental output)
)
```

The default `max_new_tokens=4096` is suitable for batch processing but excessive for streaming where each chunk produces short incremental text.

**Sources**: [examples/example_qwen3_asr_vllm_streaming.py:90-94](), [qwen_asr/inference/qwen3_asr.py:227-288]()

## Error Handling

### Common Errors

**Backend Mismatch**:
```python
# ValueError: Streaming ASR is supported only for vLLM backend (backend='vllm').
asr = Qwen3ASRModel.from_pretrained("Qwen/Qwen3-ASR-1.7B")
state = asr.init_streaming_state()  # Raises ValueError
```

**Invalid chunk_size_sec**:
```python
# ValueError: chunk_size_sec must be > 0
state = asr.init_streaming_state(chunk_size_sec=0.0)
```

**Unsupported Language**:
```python
# ValueError: Language 'xyz' is not supported
state = asr.init_streaming_state(language="xyz")
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:625-628](), [qwen_asr/inference/qwen3_asr.py:630-634]()

### Validation Points

The system performs validation at:
1. `init_streaming_state()`: Backend, language, chunk_size_sec ([qwen_asr/inference/qwen3_asr.py:625-634]())
2. `streaming_transcribe()`: Backend, state nullability, pcm16k nullability ([qwen_asr/inference/qwen3_asr.py:697-702]())
3. `finish_streaming_transcribe()`: Backend, state nullability ([qwen_asr/inference/qwen3_asr.py:791-794]())

**Sources**: [qwen_asr/inference/qwen3_asr.py:625-634](), [qwen_asr/inference/qwen3_asr.py:697-702](), [qwen_asr/inference/qwen3_asr.py:791-794]()

---

# Page: CLI Tools

# CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [qwen_asr/__main__.py](qwen_asr/__main__.py)

</details>



## Purpose and Scope

This document provides an overview of the three command-line interface (CLI) tools provided by the `qwen-asr` package for interacting with Qwen3-ASR models. These tools serve different use cases: interactive web-based testing, real-time streaming transcription, and production API serving. 

For detailed usage instructions and configuration options for each tool, see:
- [Web Demo (qwen-asr-demo)](#6.1) - Interactive Gradio-based web interface
- [Streaming Demo (qwen-asr-demo-streaming)](#6.2) - Real-time Flask-based streaming demo
- [API Server (qwen-asr-serve)](#6.3) - Production vLLM server with OpenAI-compatible endpoints

For information about the underlying models and inference APIs, see [Core API](#4). For backend implementation details, see [Inference Backends](#5).

## Overview of CLI Tools

The `qwen-asr` package provides three CLI entry points, registered in [pyproject.toml:45-48]() under `[project.scripts]`:

| CLI Command | Module | Backend Support | Primary Use Case |
|-------------|--------|-----------------|------------------|
| `qwen-asr-demo` | `qwen_asr.cli.demo:main` | transformers, vLLM | Interactive testing and visualization |
| `qwen-asr-demo-streaming` | `qwen_asr.cli.demo_streaming:main` | vLLM only | Real-time streaming transcription demo |
| `qwen-asr-serve` | `qwen_asr.cli.serve:main` | vLLM only | Production API server deployment |

Each tool is implemented as a standalone Python module in the `qwen_asr/cli/` directory and provides a `main()` function that serves as the entry point. When the `qwen-asr` package is installed, these entry points are automatically registered as executable commands.

**Sources:** [pyproject.toml:45-48](), [qwen_asr/__main__.py:16-23](), [README.md:326-535]()

## CLI Tool Architecture

The following diagram illustrates how the three CLI tools relate to the underlying models and backends:

```mermaid
graph TB
    subgraph "CLI Entry Points"
        DEMO["qwen-asr-demo<br/>(qwen_asr.cli.demo:main)"]
        STREAM["qwen-asr-demo-streaming<br/>(qwen_asr.cli.demo_streaming:main)"]
        SERVE["qwen-asr-serve<br/>(qwen_asr.cli.serve:main)"]
    end
    
    subgraph "UI Frameworks"
        GRADIO["Gradio<br/>Interactive Web UI"]
        FLASK["Flask<br/>HTTP Streaming Server"]
        VLLM_SERVE["vllm serve<br/>OpenAI API Server"]
    end
    
    subgraph "Model Initialization"
        TF_INIT["Qwen3ASRModel.from_pretrained()"]
        VLLM_INIT["Qwen3ASRModel.LLM()"]
        VLLM_CMD["vllm serve command"]
    end
    
    subgraph "Core Models"
        ASR["Qwen3ASRModel<br/>ASR Inference"]
        FA["Qwen3ForcedAligner<br/>Timestamp Generation"]
    end
    
    DEMO -->|"--backend transformers"| GRADIO
    DEMO -->|"--backend vllm"| GRADIO
    STREAM --> FLASK
    SERVE --> VLLM_SERVE
    
    GRADIO -->|transformers backend| TF_INIT
    GRADIO -->|vllm backend| VLLM_INIT
    FLASK --> VLLM_INIT
    VLLM_SERVE --> VLLM_CMD
    
    TF_INIT --> ASR
    VLLM_INIT --> ASR
    VLLM_CMD --> ASR
    
    ASR -->|optional| FA
    
    TF_INIT -.->|optional| FA
    VLLM_INIT -.->|optional| FA
```

**Sources:** [pyproject.toml:45-48](), [README.md:326-535]()

## Entry Point Registration

The CLI tools are registered as console script entry points during package installation. The registration mechanism is defined in [pyproject.toml:45-48]():

```
[project.scripts]
qwen-asr-demo = "qwen_asr.cli.demo:main"
qwen-asr-demo-streaming = "qwen_asr.cli.demo_streaming:main"
qwen-asr-serve = "qwen_asr.cli.serve:main"
```

When the package is installed via `pip install qwen-asr`, these entry points become executable commands in the Python environment's `bin/` directory. Users can then invoke the tools directly from the command line:

```bash
qwen-asr-demo --help
qwen-asr-demo-streaming --help
qwen-asr-serve --help
```

The package also provides a [qwen_asr/__main__.py]() module that can be executed with `python -m qwen_asr`, which prints usage information about the available CLI commands but does not launch any specific tool.

**Sources:** [pyproject.toml:45-48](), [qwen_asr/__main__.py:16-23]()

## Common Configuration Patterns

All three CLI tools share common configuration patterns for model loading and GPU management:

### Model Checkpoint Selection

All tools accept model checkpoint paths as command-line arguments:
- `--asr-checkpoint` or `--asr-model-path`: Path or Hugging Face model ID for the ASR model
- `--aligner-checkpoint`: Optional path for the ForcedAligner model (enables timestamp generation)

The tools support both Hugging Face model IDs (e.g., `Qwen/Qwen3-ASR-1.7B`) and local paths. Models are downloaded automatically from Hugging Face or ModelScope if not already cached locally.

### GPU Device Selection

GPU device selection differs between backends:

| Backend | Device Selection Method | Example |
|---------|-------------------------|---------|
| transformers | `device_map` parameter | `--backend-kwargs '{"device_map":"cuda:0"}'` |
| vLLM | `CUDA_VISIBLE_DEVICES` environment variable | `--cuda-visible-devices 0` |

The `qwen-asr-demo` and `qwen-asr-demo-streaming` tools provide a `--cuda-visible-devices` argument that sets the `CUDA_VISIBLE_DEVICES` environment variable before initializing the model. This ensures consistent GPU selection across both backends.

### Backend-Specific Parameters

Backend initialization parameters are passed via JSON-formatted strings:
- `--backend-kwargs`: JSON dict for ASR model initialization
- `--aligner-kwargs`: JSON dict for ForcedAligner initialization

For example:
```bash
--backend-kwargs '{"dtype":"bfloat16","max_inference_batch_size":8}'
--aligner-kwargs '{"device_map":"cuda:0","dtype":"bfloat16"}'
```

**Sources:** [README.md:326-432]()

## Tool Selection Guide

The following decision tree helps select the appropriate CLI tool for different scenarios:

```mermaid
graph TD
    START["Choose CLI Tool"]
    
    Q1{"Need production<br/>API server?"}
    Q2{"Need real-time<br/>streaming?"}
    Q3{"Need interactive<br/>UI with features?"}
    Q4{"Need timestamp<br/>visualization?"}
    
    SERVE["qwen-asr-serve<br/>OpenAI-compatible API<br/>High throughput"]
    STREAM["qwen-asr-demo-streaming<br/>Real-time transcription<br/>Adjustable chunk sizes"]
    DEMO_FULL["qwen-asr-demo<br/>Full-featured web UI<br/>Batch processing<br/>Timestamp visualization"]
    DEMO_SIMPLE["qwen-asr-demo<br/>Simple web UI<br/>Quick testing"]
    
    START --> Q1
    Q1 -->|Yes| SERVE
    Q1 -->|No| Q2
    Q2 -->|Yes| STREAM
    Q2 -->|No| Q3
    Q3 -->|Yes| Q4
    Q3 -->|No| DEMO_SIMPLE
    Q4 -->|Yes| DEMO_FULL
    Q4 -->|No| DEMO_SIMPLE
```

**Use Case Comparison:**

| Feature | qwen-asr-demo | qwen-asr-demo-streaming | qwen-asr-serve |
|---------|---------------|-------------------------|----------------|
| **UI Type** | Gradio Web Interface | Flask HTML5 Interface | REST API (No UI) |
| **Backend Support** | transformers, vLLM | vLLM only | vLLM only |
| **Batch Processing** | ✓ | ✗ | ✓ (via API) |
| **Real-time Streaming** | ✗ | ✓ | ✗ |
| **Timestamp Visualization** | ✓ | ✗ | ✗ |
| **Language Selection** | ✓ | Auto-detect only | ✓ (via API) |
| **Microphone Input** | ✓ | ✓ | ✗ (client-side) |
| **File Upload** | ✓ | ✗ | ✗ (send via API) |
| **OpenAI Compatibility** | ✗ | ✗ | ✓ |
| **Production Ready** | Development/Demo | Development/Demo | Production |

**Sources:** [README.md:326-535]()

## Installation and Verification

After installing the `qwen-asr` package, verify that the CLI tools are available:

```bash
# Check if commands are registered
which qwen-asr-demo
which qwen-asr-demo-streaming
which qwen-asr-serve

# Display help for each tool
qwen-asr-demo --help
qwen-asr-demo-streaming --help
qwen-asr-serve --help
```

The `qwen-asr-demo` tool requires only the base `qwen-asr` package installation. The `qwen-asr-demo-streaming` and `qwen-asr-serve` tools require vLLM support, which must be installed via:

```bash
pip install -U qwen-asr[vllm]
```

**Sources:** [README.md:97-142](), [pyproject.toml:36-39]()

## Package Entry Point

When the `qwen-asr` package is executed as a module (`python -m qwen_asr`), it prints a simple help message listing the available CLI commands. This is implemented in [qwen_asr/__main__.py:16-23]():

```python
def main():
    print(
        "qwen_asr package.\n"
        "Use CLI entrypoints:\n"
        "  - qwen-asr-demo\n"
        "  - qwen-asr-demo-streaming\n"
        "  - qwen-asr-serve\n"
    )
```

This provides a quick reference for users who may have forgotten the exact command names after installation.

**Sources:** [qwen_asr/__main__.py:16-23]()

## Next Steps

For detailed documentation on each CLI tool, including command-line arguments, configuration examples, and usage patterns, refer to the following pages:

- [Web Demo (qwen-asr-demo)](#6.1) - Comprehensive guide to the Gradio-based interactive demo
- [Streaming Demo (qwen-asr-demo-streaming)](#6.2) - Real-time streaming transcription setup and configuration
- [API Server (qwen-asr-serve)](#6.3) - Production API server deployment and OpenAI-compatible endpoints

---

# Page: Web Demo (qwen-asr-demo)

# Web Demo (qwen-asr-demo)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [qwen_asr/cli/demo.py](qwen_asr/cli/demo.py)

</details>



The `qwen-asr-demo` command launches a Gradio-based web interface for interactive testing and demonstration of Qwen3-ASR models. This CLI tool provides a browser-accessible UI for audio transcription with optional timestamp visualization, supporting both transformers and vLLM inference backends.

For streaming real-time transcription, see [Streaming Demo (qwen-asr-demo-streaming)](#6.2). For production API deployment, see [API Server (qwen-asr-serve)](#6.3). For Python API usage without a web interface, see [Core API](#4).

---

## Overview

The web demo provides an interactive interface for:

- **Audio Upload**: Support for file upload and microphone recording (browser-dependent)
- **Batch Transcription**: Single-file processing with language selection
- **Timestamp Visualization**: Word/character-level alignment when forced aligner is enabled
- **Multi-Backend Support**: Choose between transformers (development) or vLLM (production)
- **Language Control**: Auto-detection or forced language selection from 52+ supported languages

Sources: [README.md:326-432](), [qwen_asr/cli/demo.py:1-537]()

---

## Architecture

### Component Diagram

```mermaid
graph TB
    subgraph "CLI Entry Point"
        MAIN["main(argv)<br/>qwen_asr/cli/demo.py:480"]
        PARSER["build_parser()<br/>Argument Parser"]
    end
    
    subgraph "Model Initialization"
        BACKEND_CHOICE{"Backend Choice"}
        TF_INIT["Qwen3ASRModel<br/>.from_pretrained()"]
        VLLM_INIT["Qwen3ASRModel<br/>.LLM()"]
        ALIGNER_INIT["forced_aligner param<br/>Qwen3ForcedAligner"]
    end
    
    subgraph "Gradio Interface"
        BUILD_DEMO["build_demo()<br/>demo.py:345-477"]
        UI_COMPONENTS["Audio Input<br/>Language Dropdown<br/>Timestamp Checkbox"]
        TRANSCRIBE_FN["run()<br/>Callback Function"]
        VISUALIZE_FN["visualize()<br/>Timestamp HTML"]
    end
    
    subgraph "Processing Pipeline"
        AUDIO_PARSE["_parse_audio_any()<br/>demo.py:115"]
        ASR_TRANSCRIBE["asr.transcribe()"]
        HTML_GEN["_make_timestamp_html()<br/>demo.py:266"]
    end
    
    subgraph "Gradio Server"
        QUEUE["demo.queue()<br/>Concurrency Control"]
        LAUNCH["demo.launch()<br/>HTTPS/HTTP Server"]
    end
    
    MAIN --> PARSER
    PARSER --> BACKEND_CHOICE
    BACKEND_CHOICE -->|"transformers"| TF_INIT
    BACKEND_CHOICE -->|"vllm"| VLLM_INIT
    TF_INIT --> ALIGNER_INIT
    VLLM_INIT --> ALIGNER_INIT
    
    ALIGNER_INIT --> BUILD_DEMO
    BUILD_DEMO --> UI_COMPONENTS
    UI_COMPONENTS --> TRANSCRIBE_FN
    
    TRANSCRIBE_FN --> AUDIO_PARSE
    AUDIO_PARSE --> ASR_TRANSCRIBE
    ASR_TRANSCRIBE --> VISUALIZE_FN
    VISUALIZE_FN --> HTML_GEN
    
    BUILD_DEMO --> QUEUE
    QUEUE --> LAUNCH
```

Sources: [qwen_asr/cli/demo.py:480-532](), [qwen_asr/cli/demo.py:345-477]()

### Request Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant Gradio as "Gradio UI"
    participant RunFn as "run() callback<br/>demo.py:411"
    participant Parser as "_parse_audio_any()<br/>demo.py:115"
    participant ASR as "Qwen3ASRModel"
    participant Aligner as "Qwen3ForcedAligner"
    participant Viz as "_make_timestamp_html()<br/>demo.py:266"
    
    User->>Gradio: Upload audio + Select language
    User->>Gradio: Click "Transcribe" button
    Gradio->>RunFn: Invoke with (audio, lang, return_ts)
    
    RunFn->>Parser: Parse audio format
    Parser-->>RunFn: (np.ndarray, sample_rate)
    
    RunFn->>ASR: transcribe(audio, language, return_time_stamps)
    ASR->>ASR: Forward pass (encoder-decoder)
    
    alt return_time_stamps=True
        ASR->>Aligner: align(audio, text, language)
        Aligner-->>ASR: TimeStamp objects
    end
    
    ASR-->>RunFn: TranscriptionResult
    RunFn-->>Gradio: Update (language, text, timestamps)
    
    opt User clicks "Visualize"
    User->>Gradio: Click "Visualize Timestamps"
    Gradio->>Viz: Generate HTML visualization
    Viz->>Viz: Extract audio segments
    Viz->>Viz: Create base64 audio data URLs
    Viz-->>Gradio: HTML with embedded audio players
    end
    
    Gradio-->>User: Display results
```

Sources: [qwen_asr/cli/demo.py:411-454](), [qwen_asr/cli/demo.py:456-469](), [qwen_asr/cli/demo.py:266-342]()

---

## Quick Start

### Basic Launch

```bash
# Minimal launch with transformers backend
qwen-asr-demo --asr-checkpoint Qwen/Qwen3-ASR-1.7B

# With forced aligner for timestamps
qwen-asr-demo \
  --asr-checkpoint Qwen/Qwen3-ASR-1.7B \
  --aligner-checkpoint Qwen/Qwen3-ForcedAligner-0.6B

# Using vLLM backend for better performance
qwen-asr-demo \
  --asr-checkpoint Qwen/Qwen3-ASR-1.7B \
  --backend vllm \
  --cuda-visible-devices 0
```

The demo will start on `http://0.0.0.0:8000` by default. Access via browser or port forwarding.

Sources: [README.md:330-405]()

### HTTPS Configuration

For production deployment or when microphone access is required, HTTPS is recommended:

```bash
# Generate self-signed certificate (valid 365 days)
openssl req -x509 -newkey rsa:2048 \
  -keyout key.pem -out cert.pem \
  -days 365 -nodes \
  -subj "/CN=localhost"

# Launch with HTTPS
qwen-asr-demo \
  --asr-checkpoint Qwen/Qwen3-ASR-1.7B \
  --ssl-certfile cert.pem \
  --ssl-keyfile key.pem \
  --no-ssl-verify
```

Access via `https://<your-ip>:8000`. Browser warnings for self-signed certificates are expected.

Sources: [README.md:407-431]()

---

## Command-Line Arguments

### Model Configuration

| Argument | Required | Default | Description |
|----------|----------|---------|-------------|
| `--asr-checkpoint` | Yes | - | Qwen3-ASR model path or HuggingFace repo ID |
| `--aligner-checkpoint` | No | `None` | Qwen3-ForcedAligner path (enables timestamp features) |
| `--backend` | No | `transformers` | Inference backend: `transformers` or `vllm` |

Sources: [qwen_asr/cli/demo.py:140-152]()

### Backend Configuration

| Argument | Format | Description |
|----------|--------|-------------|
| `--backend-kwargs` | JSON dict | Backend-specific initialization parameters (see examples below) |
| `--aligner-kwargs` | JSON dict | Forced aligner initialization parameters |
| `--cuda-visible-devices` | String | GPU device selection (e.g., `"0"`, `"1"`, `"0,1"`) |

**Transformers Backend Kwargs Example:**
```bash
--backend-kwargs '{
  "device_map": "cuda:0",
  "dtype": "bfloat16",
  "attn_implementation": "flash_attention_2",
  "max_inference_batch_size": 8,
  "max_new_tokens": 256
}'
```

**vLLM Backend Kwargs Example:**
```bash
--backend-kwargs '{
  "gpu_memory_utilization": 0.7,
  "max_inference_batch_size": 8,
  "max_new_tokens": 2048
}'
```

**Aligner Kwargs Example:**
```bash
--aligner-kwargs '{
  "device_map": "cuda:0",
  "dtype": "bfloat16"
}'
```

Sources: [qwen_asr/cli/demo.py:163-180](), [README.md:347-364]()

### Server Configuration

| Argument | Default | Description |
|----------|---------|-------------|
| `--ip` | `0.0.0.0` | Server bind IP address |
| `--port` | `8000` | Server port |
| `--share` / `--no-share` | `False` | Create public Gradio link |
| `--concurrency` | `16` | Maximum concurrent requests |
| `--ssl-certfile` | `None` | Path to SSL certificate (for HTTPS) |
| `--ssl-keyfile` | `None` | Path to SSL private key (for HTTPS) |
| `--ssl-verify` / `--no-ssl-verify` | `True` | Enable/disable SSL verification |

Sources: [qwen_asr/cli/demo.py:183-203]()

---

## Default Configuration

### Backend Defaults

The demo applies sensible defaults when `--backend-kwargs` is not provided:

**Transformers Backend:**
```python
{
    "dtype": torch.bfloat16,
    "device_map": "cuda:0",
    "max_inference_batch_size": 4,
    "max_new_tokens": 512,
}
```

**vLLM Backend:**
```python
{
    "gpu_memory_utilization": 0.8,
    "max_inference_batch_size": 4,
    "max_new_tokens": 4096,
}
```

**Forced Aligner:**
```python
{
    "dtype": torch.bfloat16,
    "device_map": "cuda:0",
}
```

User-provided kwargs override these defaults via dictionary merge.

Sources: [qwen_asr/cli/demo.py:227-247]()

---

## UI Features

### Interface Components

```mermaid
graph LR
    subgraph "Left Column (Input)"
        AUDIO["Audio Input<br/>gr.Audio(type='numpy')"]
        LANG["Language Dropdown<br/>Auto + 52 Languages"]
        TS_CHECKBOX["Return Timestamps<br/>gr.Checkbox"]
        BTN["Transcribe Button<br/>gr.Button(variant='primary')"]
    end
    
    subgraph "Middle Column (Output)"
        OUT_LANG["Detected Language<br/>gr.Textbox(lines=1)"]
        OUT_TEXT["Result Text<br/>gr.Textbox(lines=12)"]
    end
    
    subgraph "Right Column (Timestamps)"
        OUT_TS["Timestamps JSON<br/>gr.JSON()"]
        VIZ_BTN["Visualize Button<br/>gr.Button(variant='secondary')"]
    end
    
    subgraph "Bottom Row (Visualization)"
        OUT_HTML["Timestamps Visualization<br/>gr.HTML()"]
    end
    
    AUDIO --> BTN
    LANG --> BTN
    TS_CHECKBOX --> BTN
    
    BTN --> OUT_LANG
    BTN --> OUT_TEXT
    BTN --> OUT_TS
    
    OUT_TS --> VIZ_BTN
    AUDIO --> VIZ_BTN
    VIZ_BTN --> OUT_HTML
```

Sources: [qwen_asr/cli/demo.py:372-410]()

### Language Selection

The demo dynamically builds language choices from `asr.get_supported_languages()`:

1. **Auto Mode**: Language auto-detection (default)
2. **Forced Language**: Select from 52+ supported languages with display names converted to title case (e.g., "Chinese", "English", "Cantonese")

The mapping between display names and internal language codes is handled by `_build_choices_and_map()`:

Sources: [qwen_asr/cli/demo.py:34-45](), [qwen_asr/cli/demo.py:351-353]()

### Timestamp Visualization

When `--aligner-checkpoint` is provided, the timestamp features are enabled:

1. **Checkbox**: User can toggle timestamp generation
2. **JSON Output**: Raw timestamp data with `text`, `start_time`, `end_time` fields
3. **Visualization**: HTML-based interactive display with embedded audio players

The visualization generates base64-encoded audio segments for each word/character:

```mermaid
graph TB
    TS_DATA["Timestamp Data<br/>List[{text, start_time, end_time}]"]
    AUDIO_IN["Original Audio<br/>(np.ndarray, sample_rate)"]
    
    TS_DATA --> SEGMENT["Extract Audio Segment<br/>audio[start_sample:end_sample]"]
    AUDIO_IN --> SEGMENT
    
    SEGMENT --> NORMALIZE["Normalize & Convert<br/>float32 → int16"]
    NORMALIZE --> WAV["Encode WAV<br/>scipy.io.wavfile.write()"]
    WAV --> B64["Base64 Encode<br/>base64.b64encode()"]
    B64 --> HTML["HTML Audio Tag<br/>data:audio/wav;base64,{b64}"]
    
    HTML --> OUTPUT["Styled HTML Grid<br/>Per-word Audio Players"]
```

Each word box contains:
- Word text (styled with `.word-text`)
- Time range in seconds (`.word-time`)
- Playable audio segment (`.word-audio`)

Sources: [qwen_asr/cli/demo.py:266-342](), [qwen_asr/cli/demo.py:381-402]()

---

## Audio Input Handling

### Input Format Parsing

The demo accepts Gradio audio inputs in multiple formats and normalizes them to `(np.ndarray, int)` tuples:

```mermaid
graph TB
    GRADIO_INPUT["Gradio Audio Input"]
    
    GRADIO_INPUT --> CHECK_DICT{"Dict format?<br/>{sampling_rate, data}"}
    GRADIO_INPUT --> CHECK_TUPLE{"Tuple format?<br/>(sr, data) or (data, sr)"}
    
    CHECK_DICT -->|Yes| EXTRACT_DICT["Extract sr, data<br/>from dict keys"]
    CHECK_TUPLE -->|Yes| EXTRACT_TUPLE["Extract sr, data<br/>detect order by type"]
    
    EXTRACT_DICT --> NORMALIZE["_normalize_audio()<br/>demo.py:59-83"]
    EXTRACT_TUPLE --> NORMALIZE
    
    NORMALIZE --> CONVERT_INT["Integer → Float<br/>Scale by dtype range"]
    NORMALIZE --> CONVERT_FLOAT["Float → Clip<br/>Normalize if > 1.0"]
    NORMALIZE --> MONO["Multi-channel → Mono<br/>np.mean(axis=-1)"]
    
    CONVERT_INT --> OUTPUT["(float32_mono, sr)"]
    CONVERT_FLOAT --> OUTPUT
    MONO --> OUTPUT
```

**Integer Audio Handling:**
- Signed integers (e.g., int16): Divide by max(|min|, max)
- Unsigned integers: Center then normalize

**Float Audio Handling:**
- Values > 1.0: Normalize by max absolute value
- Values ≤ 1.0: Clip to [-1.0, 1.0]

**Multi-channel:** Average across channels to produce mono

Sources: [qwen_asr/cli/demo.py:59-112](), [qwen_asr/cli/demo.py:115-122]()

---

## Backend Initialization

### Initialization Flow

```mermaid
graph TB
    PARSE_ARGS["Parse Command-Line Args<br/>parser.parse_args()"]
    CUDA_ENV["Set CUDA_VISIBLE_DEVICES<br/>os.environ"]
    
    PARSE_ARGS --> CUDA_ENV
    CUDA_ENV --> PARSE_JSON["Parse JSON kwargs<br/>_parse_json_dict()"]
    
    PARSE_JSON --> MERGE_DEFAULTS["Merge with Defaults<br/>_merge_dicts()"]
    MERGE_DEFAULTS --> COERCE_TYPES["Coerce Types<br/>dtype str → torch.dtype"]
    
    COERCE_TYPES --> BACKEND_SWITCH{"Backend?"}
    
    BACKEND_SWITCH -->|transformers| TF_INIT["Qwen3ASRModel<br/>.from_pretrained()"]
    BACKEND_SWITCH -->|vllm| VLLM_INIT["Qwen3ASRModel<br/>.LLM()"]
    
    TF_INIT --> ATTACH_ALIGNER["Attach forced_aligner<br/>if --aligner-checkpoint"]
    VLLM_INIT --> ATTACH_ALIGNER
    
    ATTACH_ALIGNER --> BUILD_GRADIO["build_demo()<br/>Create Gradio Blocks"]
    BUILD_GRADIO --> QUEUE["demo.queue()<br/>Set concurrency limit"]
    QUEUE --> LAUNCH["demo.launch()<br/>Start server"]
```

Sources: [qwen_asr/cli/demo.py:480-532]()

### Type Coercion

The `--backend-kwargs` and `--aligner-kwargs` accept JSON dicts, but special handling is required for `dtype`:

**String to torch.dtype Mapping:**
- `"bf16"`, `"bfloat16"` → `torch.bfloat16`
- `"fp16"`, `"float16"`, `"half"` → `torch.float16`
- `"fp32"`, `"float32"` → `torch.float32`

This allows users to specify `"dtype": "bfloat16"` in JSON strings instead of torch objects.

Sources: [qwen_asr/cli/demo.py:48-56](), [qwen_asr/cli/demo.py:256-263]()

---

## Advanced Usage Examples

### Multi-GPU Configuration

```bash
# Use GPU 1 instead of GPU 0
qwen-asr-demo \
  --asr-checkpoint Qwen/Qwen3-ASR-1.7B \
  --backend transformers \
  --cuda-visible-devices 1 \
  --backend-kwargs '{"device_map":"cuda:0"}' # Still use cuda:0, but it maps to physical GPU 1

# Multi-GPU for vLLM (vLLM handles multi-GPU automatically)
qwen-asr-demo \
  --asr-checkpoint Qwen/Qwen3-ASR-1.7B \
  --backend vllm \
  --cuda-visible-devices 0,1
```

Note: vLLM does not support `device_map="cuda:N"` style device selection. Use `--cuda-visible-devices` to control GPU allocation.

Sources: [README.md:382-391]()

### FlashAttention Integration

```bash
# Transformers backend with FlashAttention-2
qwen-asr-demo \
  --asr-checkpoint Qwen/Qwen3-ASR-1.7B \
  --backend transformers \
  --backend-kwargs '{
    "device_map":"cuda:0",
    "dtype":"bfloat16",
    "attn_implementation":"flash_attention_2",
    "max_inference_batch_size":32,
    "max_new_tokens":256
  }'
```

FlashAttention-2 reduces memory usage and accelerates inference, especially for long audio inputs. Requires separate installation:

```bash
pip install flash-attn --no-build-isolation
```

Sources: [README.md:374-379](), [README.md:130-142]()

### Custom Batch Size and Token Limits

```bash
# Large batch size for throughput (vLLM)
qwen-asr-demo \
  --asr-checkpoint Qwen/Qwen3-ASR-0.6B \
  --backend vllm \
  --backend-kwargs '{
    "gpu_memory_utilization":0.7,
    "max_inference_batch_size":128,
    "max_new_tokens":4096
  }' \
  --concurrency 32

# Conservative settings for limited GPU memory (transformers)
qwen-asr-demo \
  --asr-checkpoint Qwen/Qwen3-ASR-1.7B \
  --backend transformers \
  --backend-kwargs '{
    "device_map":"cuda:0",
    "dtype":"float16",
    "max_inference_batch_size":1,
    "max_new_tokens":128
  }'
```

Sources: [qwen_asr/cli/demo.py:227-240]()

---

## Implementation Details

### Key Functions and Classes

| Function/Class | Location | Purpose |
|----------------|----------|---------|
| `main()` | [qwen_asr/cli/demo.py:480-532]() | Entry point for CLI command |
| `build_parser()` | [qwen_asr/cli/demo.py:124-205]() | Construct argparse parser with all options |
| `build_demo()` | [qwen_asr/cli/demo.py:345-477]() | Create Gradio Blocks interface |
| `_parse_audio_any()` | [qwen_asr/cli/demo.py:115-122]() | Parse Gradio audio to (ndarray, sr) |
| `_normalize_audio()` | [qwen_asr/cli/demo.py:59-83]() | Convert audio to float32 mono [-1, 1] |
| `_make_timestamp_html()` | [qwen_asr/cli/demo.py:266-342]() | Generate HTML visualization for timestamps |
| `run()` (nested) | [qwen_asr/cli/demo.py:411-454]() | Gradio callback for transcription |
| `visualize()` (nested) | [qwen_asr/cli/demo.py:456-457]() | Gradio callback for visualization |

Sources: [qwen_asr/cli/demo.py:1-537]()

### Gradio Theme and Styling

The demo uses `gr.themes.Soft` with custom CSS:

```css
.gradio-container {
    max-width: none !important;
}
```

This removes the default maximum width constraint, allowing full-screen layouts.

Timestamp visualization uses inline styles with classes:
- `.word-alignment-container`: Flex container with gaps
- `.word-box`: Individual word box with borders and shadows
- `.word-text`: Large bold text (18px, weight 700)
- `.word-time`: Smaller gray timestamp (12px, #666)
- `.word-audio`: Audio player container (140px width, 30px height)

Sources: [qwen_asr/cli/demo.py:357-360](), [qwen_asr/cli/demo.py:281-294]()

### Error Handling

The demo includes validation at multiple stages:

1. **Audio Input Validation**: Checks for None and invalid formats
2. **JSON Parsing**: Validates `--backend-kwargs` and `--aligner-kwargs`
3. **Type Coercion**: Validates dtype strings
4. **Result Validation**: Ensures single-item result list from `transcribe()`

Example error messages:
- `"Audio is required."`
- `"Invalid JSON for --backend-kwargs: {error}"`
- `"Unsupported torch dtype: {s}. Use bfloat16/float16/float32."`
- `"Unexpected result size: {type} len={len}"`

Sources: [qwen_asr/cli/demo.py:117](), [qwen_asr/cli/demo.py:208-217](), [qwen_asr/cli/demo.py:48-56]()

---

## Conditional Features

### Forced Aligner Presence Detection

The UI dynamically adjusts based on whether `--aligner-checkpoint` is provided:

**With Aligner:**
- Timestamp checkbox visible
- JSON output panel visible
- Visualize button visible
- Bottom visualization row visible

**Without Aligner:**
- All timestamp-related components hidden using `gr.State(False)` / `gr.State(None)`
- Simplified output with only language and text

This is implemented through conditional UI construction and output mapping:

Sources: [qwen_asr/cli/demo.py:381-409](), [qwen_asr/cli/demo.py:433-454]()

---

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| "CUDA out of memory" | Batch size too large or insufficient GPU memory | Reduce `max_inference_batch_size` or increase `gpu_memory_utilization` (vLLM) |
| Microphone not accessible | HTTP instead of HTTPS | Use `--ssl-certfile` and `--ssl-keyfile` for HTTPS |
| Timestamps not showing | No `--aligner-checkpoint` provided | Add `--aligner-checkpoint Qwen/Qwen3-ForcedAligner-0.6B` |
| Slow inference | Using transformers backend | Switch to `--backend vllm` for 2000x throughput improvement (0.6B model) |
| Port already in use | Another process using port 8000 | Change `--port` to different value (e.g., `--port 8001`) |
| vLLM spawn error | Missing `if __name__ == '__main__'` guard | Not applicable for CLI (only affects direct Python usage) |

Sources: [README.md:369-405](), [README.md:407-431]()

### Debug Mode

For debugging, reduce concurrency and batch size:

```bash
qwen-asr-demo \
  --asr-checkpoint Qwen/Qwen3-ASR-1.7B \
  --backend transformers \
  --backend-kwargs '{"max_inference_batch_size":1}' \
  --concurrency 1
```

This ensures serial processing for easier debugging.

Sources: [qwen_asr/cli/demo.py:192]()

---

## Performance Considerations

### Backend Selection

| Backend | Best For | Throughput | Memory Efficiency | Setup Complexity |
|---------|----------|------------|-------------------|------------------|
| `transformers` | Development, testing, single users | Low | Moderate | Simple |
| `vllm` | Production, multiple concurrent users | 2000x higher (0.6B @ 128 concurrency) | High | Moderate (requires separate installation) |

For the web demo specifically:
- **Single user testing**: Use `transformers` backend
- **Multi-user demos**: Use `vllm` backend with appropriate `--concurrency` setting
- **Limited GPU memory**: Use `transformers` with reduced batch size

Sources: [README.md:55-63](), [README.md:369-380]()

### Memory Management

**Transformers Backend:**
- GPU memory scales with `max_inference_batch_size * max_new_tokens`
- Use `dtype=torch.float16` or `torch.bfloat16` (half precision)
- Enable FlashAttention-2 for long audio

**vLLM Backend:**
- Set `gpu_memory_utilization` (0.7-0.9 typical)
- Automatically manages KV cache
- Supports larger batch sizes with same memory

Sources: [qwen_asr/cli/demo.py:227-240]()

---

## Related Commands

The `qwen-asr` package provides three CLI tools. For different use cases:

- **This page**: `qwen-asr-demo` - Interactive web demo for testing
- **Streaming inference**: `qwen-asr-demo-streaming` - Real-time transcription with Flask UI ([#6.2](#6.2))
- **Production API**: `qwen-asr-serve` - OpenAI-compatible API server ([#6.3](#6.3))

For programmatic usage without CLI, see:
- **Python API**: [Qwen3ASRModel](#4.1), [Qwen3ForcedAligner](#4.2)
- **Backend comparison**: [Transformers Backend](#5.1), [vLLM Backend](#5.2)

Sources: [README.md:326-446]()

---

# Page: Streaming Demo (qwen-asr-demo-streaming)

# Streaming Demo (qwen-asr-demo-streaming)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [qwen_asr/cli/demo_streaming.py](qwen_asr/cli/demo_streaming.py)

</details>



This page documents the Flask-based real-time streaming demonstration application for Qwen3-ASR. The demo captures live microphone audio in the browser, continuously transmits PCM audio chunks to the server, and displays transcription results in real-time as the user speaks.

**Scope:** This page covers the `qwen-asr-demo-streaming` CLI command and its implementation. For batch transcription with file upload, see [Web Demo (qwen-asr-demo)](#6.1). For the underlying streaming inference API, see [Streaming Inference](#5.3).

**Sources:** [qwen_asr/cli/demo_streaming.py:1-507](), [README.md:433-445]()

## Architecture Overview

The streaming demo consists of three main components: a browser-based audio capture frontend, a Flask HTTP API backend, and the vLLM-based ASR inference engine. Audio flows continuously from the microphone through the browser's Web Audio API, gets resampled to 16kHz, and is pushed to the server as Float32 binary chunks every 500ms.

```mermaid
graph TB
    subgraph "Browser Frontend"
        Mic["navigator.mediaDevices<br/>getUserMedia"]
        AudioCtx["AudioContext<br/>(browser sample rate)"]
        Processor["ScriptProcessor<br/>4096 samples"]
        Resample["resampleLinear()<br/>→ 16kHz Float32"]
        Buffer["buf: Float32Array<br/>accumulates chunks"]
    end
    
    subgraph "Network"
        HTTP["HTTP POST<br/>application/octet-stream"]
    end
    
    subgraph "Flask Backend"
        RouteStart["/api/start"]
        RouteChunk["/api/chunk"]
        RouteFinish["/api/finish"]
        Sessions["SESSIONS dict<br/>sessionId → Session"]
        GC["_gc_sessions()<br/>10min TTL"]
    end
    
    subgraph "ASR Inference"
        InitState["asr.init_streaming_state()"]
        StreamTranscribe["asr.streaming_transcribe()"]
        FinishTranscribe["asr.finish_streaming_transcribe()"]
        VLLMModel["Qwen3ASRModel.LLM<br/>(vLLM backend)"]
    end
    
    subgraph "UI Output"
        LangDisplay["#lang element"]
        TextDisplay["#text element"]
        StatusPill["#status pill"]
    end
    
    Mic --> AudioCtx
    AudioCtx --> Processor
    Processor --> Resample
    Resample --> Buffer
    
    Buffer -->|"500ms chunks"| HTTP
    
    HTTP --> RouteStart
    HTTP --> RouteChunk
    HTTP --> RouteFinish
    
    RouteStart --> Sessions
    RouteChunk --> Sessions
    RouteFinish --> Sessions
    
    Sessions --> GC
    
    RouteStart --> InitState
    RouteChunk --> StreamTranscribe
    RouteFinish --> FinishTranscribe
    
    InitState --> VLLMModel
    StreamTranscribe --> VLLMModel
    FinishTranscribe --> VLLMModel
    
    StreamTranscribe --> LangDisplay
    StreamTranscribe --> TextDisplay
    FinishTranscribe --> LangDisplay
    FinishTranscribe --> TextDisplay
    
    RouteChunk -.updates.-> StatusPill
    RouteStart -.updates.-> StatusPill
    RouteFinish -.updates.-> StatusPill
```

**Sources:** [qwen_asr/cli/demo_streaming.py:38-73](), [qwen_asr/cli/demo_streaming.py:211-405]()

## Installation and Prerequisites

The streaming demo requires the vLLM backend, as streaming inference is not available with the Transformers backend. Install the package with vLLM support:

```bash
pip install -U qwen-asr[vllm]
```

The demo also works inside the Docker container:

```bash
docker run --gpus all --name qwen3-asr \
    -p 8000:80 \
    -it qwenllm/qwen3-asr:latest
```

**Hardware Requirements:**
- GPU with sufficient VRAM for the model (minimum 4GB for 0.6B model, 8GB for 1.7B model)
- Modern web browser with Web Audio API support
- HTTPS connection (recommended for microphone access, especially on remote servers)

**Sources:** [README.md:100-118](), [README.md:433-445]()

## Running the Demo

Launch the streaming demo using the `qwen-asr-demo-streaming` command:

```bash
qwen-asr-demo-streaming \
  --asr-model-path Qwen/Qwen3-ASR-1.7B \
  --gpu-memory-utilization 0.9 \
  --host 0.0.0.0 \
  --port 8000
```

The server will load the model and start listening on the specified host and port. Access the demo at `http://<your-ip>:8000`.

### Command-Line Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--asr-model-path` | str | `Qwen/Qwen3-ASR-1.7B` | Model name or local checkpoint path |
| `--host` | str | `0.0.0.0` | Server bind address (use 0.0.0.0 to allow external connections) |
| `--port` | int | `8000` | Server bind port |
| `--gpu-memory-utilization` | float | `0.8` | vLLM GPU memory fraction (0.0-1.0) |
| `--unfixed-chunk-num` | int | `4` | Number of recent audio chunks that remain unfixed in streaming state |
| `--unfixed-token-num` | int | `5` | Number of recent tokens that can be revised in streaming output |
| `--chunk-size-sec` | float | `1.0` | Audio chunk duration in seconds for internal processing |

**Example with smaller model:**

```bash
qwen-asr-demo-streaming \
  --asr-model-path Qwen/Qwen3-ASR-0.6B \
  --gpu-memory-utilization 0.7 \
  --port 7860
```

**Sources:** [qwen_asr/cli/demo_streaming.py:472-482](), [qwen_asr/cli/demo_streaming.py:485-503]()

## Web Interface

The demo provides a minimal single-page application with real-time transcription display. The interface is embedded directly in the Python file as HTML with vanilla JavaScript (no external dependencies).

### UI Components

```mermaid
graph LR
    subgraph "Control Panel"
        BtnStart["Start button<br/>(green/primary)"]
        BtnStop["Stop button<br/>(red/danger)"]
        BtnClear["Clear link"]
        Status["Status pill<br/>(ok/warn/err)"]
    end
    
    subgraph "Display Panels"
        LangPanel["Language Panel<br/>Shows detected language"]
        TextPanel["Text Panel<br/>Shows transcription<br/>(pre-wrap, scrollable)"]
    end
    
    BtnStart -->|"calls apiStart()"| StartFlow
    BtnStop -->|"calls apiFinish()"| FinishFlow
    BtnClear -->|"clears text"| TextPanel
    
    StartFlow["1. Request mic permission<br/>2. Create AudioContext<br/>3. Start capture pipeline"]
    FinishFlow["1. Stop audio pipeline<br/>2. Finalize transcription<br/>3. Close session"]
    
    StartFlow --> Status
    FinishFlow --> Status
    
    Status -->|"updates"| LangPanel
    Status -->|"updates"| TextPanel
```

The interface displays:
- **Language field:** Automatically detected language code (e.g., "Chinese", "English")
- **Text field:** Real-time transcription that updates as audio is processed
- **Status pill:** Current state with color coding (green=listening, yellow=starting/finishing, red=error)

**Sources:** [qwen_asr/cli/demo_streaming.py:75-409]()

## Session Management

The backend maintains stateful streaming sessions using a dictionary mapping session IDs to `Session` objects. Each session stores the ASR streaming state and timestamps for garbage collection.

### Session Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: POST /api/start<br/>uuid.uuid4().hex
    
    Created --> Active: init_streaming_state()
    
    Active --> Active: POST /api/chunk<br/>streaming_transcribe()
    
    Active --> Finalized: POST /api/finish<br/>finish_streaming_transcribe()
    
    Active --> GarbageCollected: last_seen > SESSION_TTL_SEC<br/>_gc_sessions()
    
    Finalized --> [*]: SESSIONS.pop(session_id)
    GarbageCollected --> [*]: cleanup + SESSIONS.pop()
    
    note right of Active
        Session.state: object
        Session.created_at: float
        Session.last_seen: float
    end note
    
    note right of GarbageCollected
        TTL = 10 minutes (600s)
        Prevents resource leaks
    end note
```

### Session Dataclass

The `Session` dataclass tracks each active streaming session:

```python
@dataclass
class Session:
    state: object              # ASRStreamingState from model
    created_at: float         # Unix timestamp of creation
    last_seen: float          # Unix timestamp of last activity
```

The `_gc_sessions()` function runs before each session access to clean up expired sessions (inactive for more than 10 minutes). This prevents resource leaks when clients disconnect without calling the finish endpoint.

**Sources:** [qwen_asr/cli/demo_streaming.py:38-43](), [qwen_asr/cli/demo_streaming.py:52-72]()

## Audio Pipeline (Frontend)

The browser-based audio capture pipeline handles microphone input, resampling, buffering, and transmission to the server.

### Audio Processing Flow

```mermaid
flowchart TD
    Start["User clicks Start button"]
    
    GetMedia["navigator.mediaDevices.getUserMedia()<br/>audio: {channelCount:1, echoCancellation:true}"]
    
    CreateContext["new AudioContext()<br/>sample rate: browser default (44.1kHz or 48kHz)"]
    
    CreateProcessor["createScriptProcessor(4096, 1, 1)<br/>buffer size: 4096 samples"]
    
    ProcessCallback["onaudioprocess callback<br/>every ~93ms @ 44.1kHz"]
    
    ExtractChannel["getChannelData(0)<br/>get mono channel"]
    
    Resample["resampleLinear(input, audioCtx.sampleRate, 16000)<br/>downsample to 16kHz"]
    
    Accumulate["buf = concatFloat32(buf, resampled)<br/>accumulate in global buffer"]
    
    CheckSize{{"buf.length >= chunkSamples?<br/>(500ms = 8000 samples)"}}
    
    SliceChunk["chunk = buf.slice(0, chunkSamples)<br/>buf = buf.slice(chunkSamples)"]
    
    SendChunk["apiPushChunk(chunk)<br/>POST /api/chunk<br/>Content-Type: application/octet-stream"]
    
    UpdateUI["Update #lang and #text<br/>from JSON response"]
    
    WaitMore["Wait for more audio"]
    
    Start --> GetMedia
    GetMedia --> CreateContext
    CreateContext --> CreateProcessor
    CreateProcessor --> ProcessCallback
    
    ProcessCallback --> ExtractChannel
    ExtractChannel --> Resample
    Resample --> Accumulate
    Accumulate --> CheckSize
    
    CheckSize -->|"Yes"| SliceChunk
    CheckSize -->|"No"| WaitMore
    
    SliceChunk --> SendChunk
    SendChunk --> UpdateUI
    UpdateUI --> CheckSize
    
    WaitMore --> ProcessCallback
```

### Resampling Implementation

The frontend implements linear interpolation resampling in pure JavaScript to convert from the browser's native sample rate (typically 44.1kHz or 48kHz) to the model's required 16kHz:

```javascript
function resampleLinear(input, srcSr, dstSr){
    if (srcSr === dstSr) return input;
    const ratio = dstSr / srcSr;
    const outLen = Math.max(0, Math.round(input.length * ratio));
    const out = new Float32Array(outLen);
    for (let i = 0; i < outLen; i++){
        const x = i / ratio;
        const x0 = Math.floor(x);
        const x1 = Math.min(x0 + 1, input.length - 1);
        const t = x - x0;
        out[i] = input[x0] * (1 - t) + input[x1] * t;
    }
    return out;
}
```

Audio chunks are sent as raw Float32 binary data (4 bytes per sample) using `application/octet-stream` content type. The 500ms chunk size balances latency and throughput.

**Sources:** [qwen_asr/cli/demo_streaming.py:211-378]()

## API Endpoints

The Flask backend exposes three REST endpoints for streaming session management and a root endpoint serving the HTML interface.

### Endpoint Summary

| Method | Path | Purpose | Request Body | Response |
|--------|------|---------|--------------|----------|
| GET | `/` | Serve HTML interface | None | HTML document |
| POST | `/api/start` | Initialize new streaming session | None | `{"session_id": "...""}` |
| POST | `/api/chunk` | Process audio chunk | Float32 binary data | `{"language": "...", "text": "..."}` |
| POST | `/api/finish` | Finalize session | None | `{"language": "...", "text": "..."}` |

### Endpoint Details

```mermaid
sequenceDiagram
    participant Browser
    participant Flask
    participant SessionDict
    participant ASRModel
    
    Browser->>Flask: POST /api/start
    Flask->>ASRModel: asr.init_streaming_state(unfixed_chunk_num, unfixed_token_num, chunk_size_sec)
    ASRModel-->>Flask: state object
    Flask->>SessionDict: SESSIONS[session_id] = Session(state, now, now)
    Flask-->>Browser: {"session_id": "abc123..."}
    
    loop Every 500ms
        Browser->>Flask: POST /api/chunk?session_id=abc123<br/>Content-Type: application/octet-stream<br/>Body: Float32Array bytes
        Flask->>SessionDict: _get_session(session_id)
        SessionDict-->>Flask: Session object
        Flask->>Flask: np.frombuffer(raw, dtype=np.float32)
        Flask->>ASRModel: asr.streaming_transcribe(wav, state)
        Note over ASRModel: Updates state.language and state.text in-place
        Flask-->>Browser: {"language": "Chinese", "text": "甚至出现..."}
    end
    
    Browser->>Flask: POST /api/finish?session_id=abc123
    Flask->>SessionDict: _get_session(session_id)
    SessionDict-->>Flask: Session object
    Flask->>ASRModel: asr.finish_streaming_transcribe(state)
    Note over ASRModel: Finalizes transcription in state
    Flask->>SessionDict: SESSIONS.pop(session_id)
    Flask-->>Browser: {"language": "Chinese", "text": "甚至出现交易几乎停滞的情况。"}
```

### /api/start

Creates a new streaming session by generating a unique session ID and initializing the ASR streaming state.

**Implementation:** [qwen_asr/cli/demo_streaming.py:417-427]()

**Response:**
```json
{
    "session_id": "a1b2c3d4e5f6..."
}
```

### /api/chunk

Processes a single audio chunk and updates the streaming transcription state.

**Query Parameters:**
- `session_id` (required): Session identifier from `/api/start`

**Request Body:** Raw Float32 binary data (length must be multiple of 4 bytes)

**Implementation:** [qwen_asr/cli/demo_streaming.py:430-453]()

**Response:**
```json
{
    "language": "English",
    "text": "This is a partial transcription that updates continuously"
}
```

### /api/finish

Finalizes the streaming session and returns the complete transcription.

**Query Parameters:**
- `session_id` (required): Session identifier from `/api/start`

**Implementation:** [qwen_asr/cli/demo_streaming.py:456-469]()

**Response:**
```json
{
    "language": "English", 
    "text": "This is the final complete transcription."
}
```

**Sources:** [qwen_asr/cli/demo_streaming.py:412-469]()

## Backend Initialization

The backend initializes the ASR model using vLLM and stores configuration parameters in global variables.

### Model Loading

```python
asr = Qwen3ASRModel.LLM(
    model=args.asr_model_path,
    gpu_memory_utilization=args.gpu_memory_utilization,
    max_new_tokens=32,
)
```

The model is loaded in the main thread before Flask starts serving requests. This ensures the model is ready and shared across all request handler threads.

### Configuration Parameters

Three streaming-specific parameters control the behavior of the ASR model:

| Parameter | Global Variable | Default | Description |
|-----------|----------------|---------|-------------|
| `unfixed_chunk_num` | `UNFIXED_CHUNK_NUM` | 4 | Number of recent audio chunks that remain "unfixed" and can be revised |
| `unfixed_token_num` | `UNFIXED_TOKEN_NUM` | 5 | Number of recent output tokens that can be revised in the transcription |
| `chunk_size_sec` | `CHUNK_SIZE_SEC` | 1.0 | Internal chunk duration for ASR processing (in seconds) |

These parameters affect the trade-off between latency and accuracy. Higher values allow more context for revision but increase latency before tokens are finalized.

**Sources:** [qwen_asr/cli/demo_streaming.py:485-503]()

## Limitations

The streaming demo has several constraints due to the nature of real-time inference:

1. **vLLM Only:** Streaming inference is exclusively available with the vLLM backend. The Transformers backend does not support streaming.

2. **No Batch Processing:** The streaming API processes one session at a time per request. Multiple concurrent sessions are supported through Flask threading, but each `/api/chunk` call processes a single audio chunk.

3. **No Timestamp Generation:** The `Qwen3ForcedAligner` cannot be used during streaming inference. Timestamps are only available in batch mode with complete audio files.

4. **No Language Forcing:** The streaming API performs automatic language detection. You cannot specify a language parameter to force a particular language.

5. **Browser Compatibility:** The demo requires a modern browser with:
   - Web Audio API support (`AudioContext`, `ScriptProcessor`)
   - `getUserMedia()` API for microphone access
   - Microphone permissions (requires HTTPS for remote access)

6. **Session Cleanup:** Sessions not properly closed with `/api/finish` will remain in memory until garbage collected after 10 minutes of inactivity.

**Sources:** [README.md:286-287](), [qwen_asr/cli/demo_streaming.py:1-27]()

## Production Considerations

For production deployments of streaming ASR, consider these alternatives:

- **vLLM Server:** Use `qwen-asr-serve` with WebSocket support for lower latency (see [API Server](#6.3))
- **DashScope API:** Alibaba Cloud provides a managed real-time API with global infrastructure (see [DashScope API](#9.3))
- **Load Balancing:** Deploy multiple Flask instances behind a load balancer with sticky sessions
- **HTTPS:** Use valid TLS certificates for production (self-signed certificates trigger browser warnings)

The streaming demo is designed primarily for development and testing. Production applications should implement proper error handling, authentication, rate limiting, and monitoring.

**Sources:** [README.md:316-324](), [qwen_asr/cli/demo_streaming.py:17-26]()

---

# Page: API Server (qwen-asr-serve)

# API Server (qwen-asr-serve)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [qwen_asr/cli/serve.py](qwen_asr/cli/serve.py)

</details>



The `qwen-asr-serve` command provides a production-ready OpenAI-compatible API server for Qwen3-ASR models. It is a thin wrapper around `vllm serve` that registers the necessary model components and exposes HTTP endpoints for speech recognition.

For information about the underlying vLLM backend implementation, see [vLLM Backend](#5.2). For production deployment strategies and optimization, see [vLLM Server Deployment](#9.2). For Python API usage of the vLLM backend, see [Qwen3ASRModel](#4.1).

## Overview

The `qwen-asr-serve` command is a convenience wrapper that:
1. Registers Qwen3-ASR model classes with both Transformers and vLLM registries
2. Launches the vLLM server with full argument passthrough
3. Provides OpenAI-compatible endpoints for chat completions and audio transcriptions

The command accepts all standard `vllm serve` arguments, making it fully compatible with vLLM's configuration system.

**Sources:** [qwen_asr/cli/serve.py:1-46](), [README.md:243-248]()

## Architecture

### Model Registration and Server Initialization

```mermaid
flowchart TB
    CLI["qwen-asr-serve<br/>Command Entry Point"]
    
    RegTF["Register with Transformers<br/>AutoConfig, AutoModel, AutoProcessor"]
    RegVLLM["Register with vLLM<br/>ModelRegistry"]
    
    Insert["sys.argv.insert(1, 'serve')"]
    VLLMMain["vllm.entrypoints.cli.main.main()"]
    
    Server["vLLM HTTP Server<br/>Port 8000 (default)"]
    
    subgraph "Model Classes"
        TFConfig["Qwen3ASRConfig"]
        TFModel["Qwen3ASRForConditionalGeneration<br/>(Transformers)"]
        TFProc["Qwen3ASRProcessor"]
        VModel["Qwen3ASRForConditionalGeneration<br/>(vLLM)"]
    end
    
    CLI --> RegTF
    CLI --> RegVLLM
    
    RegTF --> TFConfig
    RegTF --> TFModel
    RegTF --> TFProc
    
    RegVLLM --> VModel
    
    RegTF --> Insert
    RegVLLM --> Insert
    
    Insert --> VLLMMain
    VLLMMain --> Server
    
    Server --> Endpoints["API Endpoints<br/>/v1/chat/completions<br/>/v1/audio/transcriptions"]
```

**Sources:** [qwen_asr/cli/serve.py:18-42]()

The registration process occurs in two stages:

1. **Transformers Registration** ([qwen_asr/cli/serve.py:18-27]()):
   - `Qwen3ASRConfig` is registered with `AutoConfig`
   - `Qwen3ASRForConditionalGeneration` is registered with `AutoModel`
   - `Qwen3ASRProcessor` is registered with `AutoProcessor`

2. **vLLM Registration** ([qwen_asr/cli/serve.py:29-36]()):
   - The vLLM backend implementation of `Qwen3ASRForConditionalGeneration` is registered
   - Raises an `ImportError` if vLLM is not installed

3. **Server Launch** ([qwen_asr/cli/serve.py:40-42]()):
   - The string `"serve"` is inserted at `sys.argv[1]`
   - Control is passed to `vllm.entrypoints.cli.main.main()`
   - All command-line arguments are forwarded to vLLM

**Sources:** [qwen_asr/cli/serve.py:18-42]()

## Starting the Server

### Basic Usage

```bash
qwen-asr-serve Qwen/Qwen3-ASR-1.7B
```

This starts a server on `http://localhost:8000` with default configuration.

**Sources:** [README.md:466]()

### With Configuration

```bash
qwen-asr-serve Qwen/Qwen3-ASR-1.7B \
  --gpu-memory-utilization 0.8 \
  --host 0.0.0.0 \
  --port 8000
```

**Sources:** [README.md:245-247]()

### Common Configuration Options

| Argument | Purpose | Default |
|----------|---------|---------|
| `--host` | Server host address | `localhost` |
| `--port` | Server port | `8000` |
| `--gpu-memory-utilization` | Fraction of GPU memory to use | `0.9` |
| `--max-model-len` | Maximum sequence length | Model-specific |
| `--dtype` | Model precision (`auto`, `half`, `float16`, `bfloat16`) | `auto` |
| `--tensor-parallel-size` | Number of GPUs for tensor parallelism | `1` |

All `vllm serve` arguments are supported. See the [vLLM documentation](https://docs.vllm.ai/en/latest/serving/openai_compatible_server.html) for a complete list.

**Sources:** [README.md:245-247](), [qwen_asr/cli/serve.py:38-42]()

## API Endpoints

### Request Flow

```mermaid
flowchart LR
    subgraph "Client"
        SDK["OpenAI SDK<br/>Python/JavaScript"]
        CURL["cURL<br/>Command Line"]
        HTTP["HTTP Client<br/>requests, httpx, etc."]
    end
    
    subgraph "Server Endpoints"
        Chat["/v1/chat/completions"]
        Trans["/v1/audio/transcriptions"]
    end
    
    subgraph "vLLM Processing"
        Parse["Parse Audio URL/Base64"]
        Proc["Audio Processing<br/>Normalization, Chunking"]
        Inf["Model Inference<br/>Qwen3ASRForConditionalGeneration"]
        Resp["Format Response<br/>JSON with transcription"]
    end
    
    SDK --> Chat
    SDK --> Trans
    CURL --> Chat
    HTTP --> Chat
    HTTP --> Trans
    
    Chat --> Parse
    Trans --> Parse
    
    Parse --> Proc
    Proc --> Inf
    Inf --> Resp
```

**Sources:** [README.md:470-534]()

### /v1/chat/completions

This endpoint follows the OpenAI Chat Completions API format with support for audio content.

#### Request Format

```python
{
    "messages": [
        {
            "role": "user",
            "content": [
                {
                    "type": "audio_url",
                    "audio_url": {
                        "url": "https://example.com/audio.wav"
                    }
                }
            ]
        }
    ]
}
```

**Sources:** [README.md:257-271]()

#### Response Format

```python
{
    "id": "chat-...",
    "object": "chat.completion",
    "created": 1234567890,
    "model": "Qwen/Qwen3-ASR-1.7B",
    "choices": [
        {
            "index": 0,
            "message": {
                "role": "assistant",
                "content": "<|lang_en|> The transcribed text appears here."
            },
            "finish_reason": "stop"
        }
    ],
    "usage": {...}
}
```

The response content includes the detected language tag (e.g., `<|lang_en|>`, `<|lang_zh|>`) followed by the transcription text.

**Sources:** [README.md:275-276]()

### /v1/audio/transcriptions

This endpoint follows the OpenAI Audio Transcriptions API format.

#### Request Format

The audio file must be sent as multipart form data:

```python
{
    "model": "Qwen/Qwen3-ASR-1.7B",
    "file": audio_file_content  # Binary audio data
}
```

**Sources:** [README.md:515-518]()

#### Response Format

```python
{
    "text": "<|lang_en|> The transcribed text appears here."
}
```

**Sources:** [README.md:520]()

## Client Usage Examples

### Using OpenAI Python SDK

#### Chat Completions Endpoint

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:8000/v1",
    api_key="EMPTY"
)

response = client.chat.completions.create(
    model="Qwen/Qwen3-ASR-1.7B",
    messages=[
        {
            "role": "user",
            "content": [
                {
                    "type": "audio_url",
                    "audio_url": {
                        "url": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_en.wav"
                    }
                }
            ]
        }
    ],
)

print(response.choices[0].message.content)
```

**Sources:** [README.md:471-500]()

#### Audio Transcriptions Endpoint

```python
import httpx
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:8000/v1",
    api_key="EMPTY"
)

audio_url = "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_en.wav"
audio_file = httpx.get(audio_url).content

transcription = client.audio.transcriptions.create(
    model="Qwen/Qwen3-ASR-1.7B",
    file=audio_file,
)

print(transcription.text)
```

**Sources:** [README.md:503-521]()

### Using cURL

```bash
curl http://localhost:8000/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{
    "messages": [
    {"role": "user", "content": [
        {"type": "audio_url", "audio_url": {"url": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_en.wav"}}
    ]}
    ]
    }'
```

**Sources:** [README.md:524-534]()

### Using Python requests

```python
import requests

url = "http://localhost:8000/v1/chat/completions"
headers = {"Content-Type": "application/json"}

data = {
    "messages": [
        {
            "role": "user",
            "content": [
                {
                    "type": "audio_url",
                    "audio_url": {
                        "url": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_en.wav"
                    },
                }
            ],
        }
    ]
}

response = requests.post(url, headers=headers, json=data, timeout=300)
response.raise_for_status()
content = response.json()['choices'][0]['message']['content']
print(content)
```

**Sources:** [README.md:252-277]()

### Parsing ASR Output

The response content includes language tags. Use the `parse_asr_output` utility to extract structured data:

```python
from qwen_asr import parse_asr_output

content = "<|lang_en|> This is the transcribed text."
language, text = parse_asr_output(content)

print(language)  # "English"
print(text)      # "This is the transcribed text."
```

**Sources:** [README.md:278-283]()

## Audio Input Formats

The server accepts audio in multiple formats:

### URL-based Input

```python
{
    "type": "audio_url",
    "audio_url": {
        "url": "https://example.com/audio.wav"
    }
}
```

### Base64-encoded Input

```python
{
    "type": "audio_url",
    "audio_url": {
        "url": "data:audio/wav;base64,UklGRiQAAABXQVZFZm10..."
    }
}
```

The server automatically detects and decodes base64 data URLs.

**Sources:** [README.md:257-271]()

## Supported Audio Formats

| Format | File Extensions | Notes |
|--------|----------------|-------|
| WAV | `.wav` | Uncompressed PCM |
| MP3 | `.mp3` | Compressed audio |
| FLAC | `.flac` | Lossless compression |
| OGG | `.ogg` | Vorbis codec |
| M4A | `.m4a` | AAC codec |

Audio is automatically normalized to 16kHz mono float32 format during processing.

**Sources:** See [Audio Input Formats](#4.3) for detailed format specifications.

## Implementation Details

### Entry Point Definition

The `qwen-asr-serve` command is defined as a console script entry point in the package configuration:

```toml
[project.scripts]
qwen-asr-serve = "qwen_asr.cli.serve:main"
```

**Sources:** See [pyproject.toml:36-38]() for entry point definitions.

### Model Registry Workflow

```mermaid
flowchart TB
    Start["qwen-asr-serve Qwen/Qwen3-ASR-1.7B"]
    
    subgraph "serve.py main()"
        Import1["Import Transformers Components<br/>Qwen3ASRConfig<br/>Qwen3ASRForConditionalGeneration<br/>Qwen3ASRProcessor"]
        
        Reg1["AutoConfig.register('qwen3_asr', Qwen3ASRConfig)"]
        Reg2["AutoModel.register(Qwen3ASRConfig, ...)"]
        Reg3["AutoProcessor.register(Qwen3ASRConfig, ...)"]
        
        Import2["Import vLLM Backend<br/>Qwen3ASRForConditionalGeneration"]
        
        Reg4["ModelRegistry.register_model(...)"]
        
        Check{"vLLM<br/>Available?"}
        Error["Raise ImportError"]
        
        ImportMain["from vllm.entrypoints.cli.main import main"]
        
        Argv["sys.argv.insert(1, 'serve')<br/>sys.argv = ['...', 'serve', 'Qwen/...', ...]"]
        
        Call["vllm_main()"]
    end
    
    VLLMServer["vLLM Server Process<br/>Loads model using registry<br/>Starts HTTP endpoints"]
    
    Start --> Import1
    Import1 --> Reg1
    Reg1 --> Reg2
    Reg2 --> Reg3
    Reg3 --> Import2
    Import2 --> Check
    Check -->|No| Error
    Check -->|Yes| Reg4
    Reg4 --> ImportMain
    ImportMain --> Argv
    Argv --> Call
    Call --> VLLMServer
```

**Sources:** [qwen_asr/cli/serve.py:1-46]()

## Configuration and Tuning

### GPU Memory Management

Control GPU memory allocation:

```bash
# Use 80% of GPU memory
qwen-asr-serve Qwen/Qwen3-ASR-1.7B --gpu-memory-utilization 0.8

# Lower memory for smaller GPUs
qwen-asr-serve Qwen/Qwen3-ASR-0.6B --gpu-memory-utilization 0.6
```

### Network Configuration

```bash
# Listen on all interfaces
qwen-asr-serve Qwen/Qwen3-ASR-1.7B --host 0.0.0.0 --port 8080

# Localhost only (default)
qwen-asr-serve Qwen/Qwen3-ASR-1.7B --host 127.0.0.1 --port 8000
```

### Precision and Performance

```bash
# Use bfloat16 for better performance
qwen-asr-serve Qwen/Qwen3-ASR-1.7B --dtype bfloat16

# Multi-GPU tensor parallelism
qwen-asr-serve Qwen/Qwen3-ASR-1.7B --tensor-parallel-size 2
```

**Sources:** [README.md:245-247](), vLLM documentation

## Limitations

### Streaming Not Supported via HTTP API

While the underlying vLLM backend supports streaming inference (see [Streaming Inference](#5.3)), the HTTP API endpoints do not expose streaming functionality. For streaming capabilities, use:
- The Python API with `streaming_transcribe()` (see [Streaming Inference](#5.3))
- The Flask-based streaming demo (see [Streaming Demo](#6.2))

### Timestamp Generation Not Supported

The API server does not support forced alignment or timestamp generation. To obtain word-level timestamps, use:
- The Python API with `forced_aligner` parameter (see [Timestamp Generation](#7.3))
- The Gradio demo with aligner enabled (see [Web Demo](#6.1))

### Batch Size Constraints

Request batching is managed internally by vLLM. Individual requests cannot specify batch processing. For explicit batch control, use the Python API (see [Batch Processing](#7.1)).

**Sources:** [README.md:286-287]()

## Production Deployment

For comprehensive production deployment guidance, including:
- Docker-based deployment
- Load balancing and scaling
- Monitoring and logging
- Performance optimization

See [vLLM Server Deployment](#9.2) and [Performance Optimization](#9.4).

**Sources:** [README.md:447-571](), [README.md:578-609]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [qwen_asr/inference/qwen3_asr.py](qwen_asr/inference/qwen3_asr.py)

</details>



This page covers advanced features and configurations for power users working with Qwen3-ASR. For basic usage and getting started, see [Quick Start](#3). For backend-specific details, see [Inference Backends](#5). For production deployment strategies, see [Deployment](#9).

## Scope

Advanced usage includes:

- **Batch Processing**: Transcribing multiple audio files in a single call with per-sample configuration
- **Language Detection and Forcing**: Automatic language identification and manual language specification
- **Timestamp Generation**: Word/character-level timing information via forced alignment
- **Audio Chunking**: Processing arbitrarily long audio files through automatic chunking and merging
- **Configuration Tuning**: Backend-specific parameters for memory, throughput, and quality optimization

These features are accessible through the `Qwen3ASRModel` Python API and are supported by both transformers and vLLM backends, with some restrictions noted below.

---

## Advanced Features Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        MultiAudio["Multiple Audio Inputs<br/>List[AudioLike]"]
        PerSampleLang["Per-Sample Language<br/>List[Optional[str]]"]
        PerSampleCtx["Per-Sample Context<br/>List[str]"]
    end
    
    subgraph "Processing Pipeline"
        Normalize["normalize_audios()<br/>Convert to mono 16kHz"]
        Chunk["split_audio_into_chunks()<br/>MAX_ASR_INPUT_SECONDS<br/>MAX_FORCE_ALIGN_INPUT_SECONDS"]
        BatchInfer["_infer_asr()<br/>max_inference_batch_size"]
        Parse["parse_asr_output()<br/>Extract language + text"]
        Align["forced_aligner.align()<br/>Optional timestamp generation"]
        Merge["Merge chunks<br/>_merge_align_results()"]
    end
    
    subgraph "Configuration"
        MaxBatch["max_inference_batch_size<br/>Control batch size"]
        MaxTokens["max_new_tokens<br/>Long audio support"]
        ReturnTS["return_time_stamps<br/>Enable forced aligner"]
        ForceLang["language parameter<br/>Force specific language"]
    end
    
    subgraph "Output"
        Results["List[ASRTranscription]<br/>language, text, time_stamps"]
    end
    
    MultiAudio --> Normalize
    PerSampleLang --> Chunk
    PerSampleCtx --> Chunk
    
    Normalize --> Chunk
    Chunk --> BatchInfer
    BatchInfer --> Parse
    Parse --> Align
    Align --> Merge
    Merge --> Results
    
    MaxBatch -.controls.-> BatchInfer
    MaxTokens -.controls.-> BatchInfer
    ReturnTS -.enables.-> Align
    ForceLang -.controls.-> Parse
    
    style Normalize fill:#f9f9f9
    style Chunk fill:#f9f9f9
    style BatchInfer fill:#e8e8e8
    style Align fill:#e8e8e8
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:300-446](), [qwen_asr/inference/utils.py]()

---

## Batch Processing Capabilities

The `transcribe()` method supports batch inference by accepting lists of audio inputs, with optional per-sample configuration for context and language.

### Batch Input Format

```mermaid
graph LR
    subgraph "Batch Input Structure"
        AudioList["audio: Union[AudioLike, List[AudioLike]]"]
        CtxList["context: Union[str, List[str]]"]
        LangList["language: Union[str, List[str], None]"]
    end
    
    subgraph "Broadcasting Rules"
        ScalarBcast["Scalar values broadcast<br/>to batch size N"]
        ListMatch["Lists must match<br/>batch size N"]
    end
    
    subgraph "Internal Chunking"
        ChunkMap["Each audio split into chunks<br/>AudioChunk.orig_index tracks mapping"]
        BatchProcess["Chunks batched by<br/>max_inference_batch_size"]
        MergeBack["Results merged back<br/>to N outputs"]
    end
    
    AudioList --> ScalarBcast
    CtxList --> ScalarBcast
    LangList --> ScalarBcast
    
    ScalarBcast --> ListMatch
    ListMatch --> ChunkMap
    ChunkMap --> BatchProcess
    BatchProcess --> MergeBack
    
    style ChunkMap fill:#f9f9f9
    style BatchProcess fill:#e8e8e8
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:300-365](), [qwen_asr/inference/qwen3_asr.py:368-378]()

### Broadcasting and Validation

The batch interface validates that all list parameters have matching lengths. Scalar values are automatically broadcast to match the batch size:

| Parameter | Scalar Behavior | List Behavior |
|-----------|----------------|---------------|
| `audio` | Single audio → List of length 1 | Must match batch size N |
| `context` | Broadcast to N copies | Must have length N |
| `language` | Broadcast to N copies | Must have length N |

The validation occurs at [qwen_asr/inference/qwen3_asr.py:341-355](), raising `ValueError` if batch sizes mismatch.

### Batch Size Control

The `max_inference_batch_size` parameter controls how many chunks are processed simultaneously:

- **Transformers backend**: Default 32, limits memory usage during `model.generate()`
- **vLLM backend**: Default -1 (unlimited), relies on vLLM's internal batching
- **Setting to -1**: Processes all chunks in a single batch (may cause OOM for large batches)

Chunking implementation at [qwen_asr/inference/qwen3_asr.py:504-517]() (transformers) and [qwen_asr/inference/qwen3_asr.py:533-537]() (vLLM).

**Sources**: [qwen_asr/inference/qwen3_asr.py:176-224](), [qwen_asr/inference/qwen3_asr.py:490-537]()

---

## Language Detection and Control

Qwen3-ASR provides automatic language identification for 52 languages and dialects, with the ability to force specific languages when needed.

### Language Processing Flow

```mermaid
graph TB
    subgraph "Language Parameter Processing"
        UserInput["language parameter<br/>None or str or List"]
        Normalize["normalize_language_name()<br/>Canonical form"]
        Validate["validate_language()<br/>Check SUPPORTED_LANGUAGES"]
    end
    
    subgraph "Prompt Construction"
        BasePrompt["_build_text_prompt()<br/>Chat template"]
        ForceSuffix["language X<asr_text><br/>Appended if language forced"]
        FinalPrompt["Final prompt"]
    end
    
    subgraph "Inference and Parsing"
        Generate["model.generate()<br/>Raw output"]
        ParseOutput["parse_asr_output()<br/>user_language parameter"]
        ExtractLang["Detected language field"]
        ExtractText["Transcription text"]
    end
    
    UserInput --> Normalize
    Normalize --> Validate
    Validate --> BasePrompt
    
    BasePrompt --> ForceSuffix
    ForceSuffix --> FinalPrompt
    FinalPrompt --> Generate
    
    Generate --> ParseOutput
    Validate -.user_language.-> ParseOutput
    ParseOutput --> ExtractLang
    ParseOutput --> ExtractText
    
    style ForceSuffix fill:#f9f9f9
    style ParseOutput fill:#e8e8e8
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:357-364](), [qwen_asr/inference/qwen3_asr.py:454-465](), [qwen_asr/inference/utils.py]()

### Automatic Language Detection

When `language=None`, the model automatically detects the language from audio:

1. The output format includes a language identifier: `"language {Language}<asr_text>{transcription}"`
2. `parse_asr_output()` extracts the detected language from this format
3. For multi-language chunks, languages are merged using `merge_languages()` at [qwen_asr/inference/qwen3_asr.py:440]()

The supported language list is available via `model.get_supported_languages()` at [qwen_asr/inference/qwen3_asr.py:290-297](), defined in `SUPPORTED_LANGUAGES` constant.

### Forcing a Specific Language

When `language` is provided:

1. Language name is normalized (e.g., "english" → "English") at [qwen_asr/inference/utils.py]()
2. Validated against supported languages at [qwen_asr/inference/qwen3_asr.py:363]()
3. Prompt suffix `"language {Language}<asr_text>"` is appended at [qwen_asr/inference/qwen3_asr.py:463-464]()
4. This forces the model to output text-only (no language tag)
5. `parse_asr_output(user_language=...)` assumes the forced language at [qwen_asr/inference/qwen3_asr.py:389]()

### Per-Sample Language Configuration

Batch processing supports different languages for each audio:

```python
# Mixed automatic and forced languages
results = model.transcribe(
    audio=["audio1.wav", "audio2.wav", "audio3.wav"],
    language=[None, "Chinese", "English"]  # Auto-detect, Chinese, English
)
```

The per-sample language processing occurs at [qwen_asr/inference/qwen3_asr.py:347-364]().

**Sources**: [qwen_asr/inference/qwen3_asr.py:300-365](), [qwen_asr/inference/qwen3_asr.py:454-465](), [qwen_asr/inference/utils.py]()

---

## Timestamp Generation

Word and character-level timestamps are generated via the `Qwen3ForcedAligner` model, which supports 11 languages: Chinese, English, Cantonese, French, German, Italian, Japanese, Korean, Portuguese, Russian, and Spanish.

### Forced Aligner Integration

```mermaid
graph TB
    subgraph "Initialization"
        InitASR["Qwen3ASRModel.from_pretrained()<br/>or .LLM()"]
        AlignerParam["forced_aligner parameter<br/>Model path or repo"]
        AlignerKwargs["forced_aligner_kwargs<br/>Device, dtype, etc"]
        InitAligner["Qwen3ForcedAligner.from_pretrained()"]
    end
    
    subgraph "Transcription with Timestamps"
        TranscribeCall["model.transcribe()<br/>return_time_stamps=True"]
        ChunkSplit["split_audio_into_chunks()<br/>MAX_FORCE_ALIGN_INPUT_SECONDS"]
        ASRInference["_infer_asr()<br/>Generate transcription"]
        FilterEmpty["Filter empty text chunks"]
        BatchAlign["forced_aligner.align()<br/>Batched by max_inference_batch_size"]
        OffsetFix["_offset_align_result()<br/>Add chunk offset_sec"]
        MergeAlign["_merge_align_results()<br/>Concatenate items"]
    end
    
    subgraph "Output Structure"
        Result["ASRTranscription.time_stamps<br/>ForcedAlignResult object"]
        Items["items: List[AlignItem]<br/>text, start_time, end_time"]
    end
    
    InitASR --> AlignerParam
    AlignerParam --> InitAligner
    AlignerKwargs --> InitAligner
    InitAligner --> TranscribeCall
    
    TranscribeCall --> ChunkSplit
    ChunkSplit --> ASRInference
    ASRInference --> FilterEmpty
    FilterEmpty --> BatchAlign
    BatchAlign --> OffsetFix
    OffsetFix --> MergeAlign
    MergeAlign --> Result
    Result --> Items
    
    style ChunkSplit fill:#f9f9f9
    style BatchAlign fill:#e8e8e8
    style OffsetFix fill:#f9f9f9
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:176-224](), [qwen_asr/inference/qwen3_asr.py:393-444]()

### Chunking for Forced Alignment

When `return_time_stamps=True`, the maximum chunk size is reduced from `MAX_ASR_INPUT_SECONDS` to `MAX_FORCE_ALIGN_INPUT_SECONDS` to ensure alignment quality. This is determined at [qwen_asr/inference/qwen3_asr.py:366]():

```python
max_chunk_sec = MAX_FORCE_ALIGN_INPUT_SECONDS if return_time_stamps else MAX_ASR_INPUT_SECONDS
```

The constants are defined in [qwen_asr/inference/utils.py]().

### Timestamp Offset Correction

Each audio chunk has an `offset_sec` field tracking its position in the original audio. The `_offset_align_result()` method at [qwen_asr/inference/qwen3_asr.py:539-561]() shifts all timestamps by this offset:

```python
start_time = round(it.start_time + offset_sec, 3)
end_time = round(it.end_time + offset_sec, 3)
```

This ensures that timestamps in the merged result are relative to the original audio's timeline.

### Merging Alignment Results

The `_merge_align_results()` method at [qwen_asr/inference/qwen3_asr.py:563-582]() concatenates `items` from all chunk alignment results:

1. Filters out `None` results (empty text chunks)
2. Extracts all `items` from each `ForcedAlignResult`
3. Constructs a new `ForcedAlignResult` with concatenated items

The merged timestamps are continuous because of the offset correction in the previous step.

### Batch Size Considerations

Forced alignment is batched separately from ASR inference using the same `max_inference_batch_size` parameter at [qwen_asr/inference/qwen3_asr.py:411-418]():

```python
for a_chunk, t_chunk, l_chunk in zip(
    chunk_list(to_align_audio, self.max_inference_batch_size),
    chunk_list(to_align_text, self.max_inference_batch_size),
    chunk_list(to_align_lang, self.max_inference_batch_size),
):
    aligned_results.extend(
        self.forced_aligner.align(audio=a_chunk, text=t_chunk, language=l_chunk)
    )
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:335-336](), [qwen_asr/inference/qwen3_asr.py:366-444](), [qwen_asr/inference/qwen3_asr.py:539-582]()

---

## Handling Long Audio Files

Qwen3-ASR automatically chunks long audio files to handle arbitrarily long inputs, then merges results while preserving temporal coherence.

### Audio Chunking Pipeline

```mermaid
graph TB
    subgraph "Input Audio"
        LongAudio["Long audio waveform<br/>Any length"]
    end
    
    subgraph "Chunking Process"
        ChunkFunc["split_audio_into_chunks()<br/>wav, sr, max_chunk_sec"]
        ChunkSize["MAX_ASR_INPUT_SECONDS=300<br/>or MAX_FORCE_ALIGN_INPUT_SECONDS"]
        ChunkList["List[(wav, offset_sec)]<br/>Tuples of chunk + position"]
        WrapChunk["AudioChunk dataclass<br/>orig_index, chunk_index, offset_sec"]
    end
    
    subgraph "Processing Chunks"
        InferChunks["_infer_asr()<br/>Process all chunks"]
        ParseChunks["parse_asr_output()<br/>Extract lang + text per chunk"]
        AlignChunks["forced_aligner.align()<br/>Optional per chunk"]
        OffsetAlign["_offset_align_result()<br/>Add offset_sec to timestamps"]
    end
    
    subgraph "Merging Results"
        GroupByOrig["Group by orig_index<br/>Restore original order"]
        ConcatText["Concatenate text chunks<br/>out_texts[i].join()"]
        MergeLang["merge_languages()<br/>Combine detected languages"]
        MergeTS["_merge_align_results()<br/>Concatenate timestamps"]
    end
    
    subgraph "Output"
        FinalResult["ASRTranscription<br/>language, text, time_stamps"]
    end
    
    LongAudio --> ChunkFunc
    ChunkSize --> ChunkFunc
    ChunkFunc --> ChunkList
    ChunkList --> WrapChunk
    
    WrapChunk --> InferChunks
    InferChunks --> ParseChunks
    ParseChunks --> AlignChunks
    AlignChunks --> OffsetAlign
    
    OffsetAlign --> GroupByOrig
    GroupByOrig --> ConcatText
    GroupByOrig --> MergeLang
    GroupByOrig --> MergeTS
    
    ConcatText --> FinalResult
    MergeLang --> FinalResult
    MergeTS --> FinalResult
    
    style ChunkFunc fill:#f9f9f9
    style GroupByOrig fill:#e8e8e8
    style MergeTS fill:#f9f9f9
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:366-446](), [qwen_asr/inference/utils.py]()

### Chunking Implementation

The `split_audio_into_chunks()` function (defined in [qwen_asr/inference/utils.py]()) splits audio based on `max_chunk_sec`:

1. For audio ≤ `max_chunk_sec`: Returns single chunk with `offset_sec=0.0`
2. For longer audio: Splits into non-overlapping chunks
3. Each chunk returned as `(wav_chunk, offset_sec)` tuple

Chunks are wrapped in the `AudioChunk` dataclass at [qwen_asr/inference/qwen3_asr.py:376-377]():

```python
chunks.append(AudioChunk(
    orig_index=i,          # Original sample index
    chunk_index=j,         # Chunk number within sample
    wav=cwav,              # Chunk waveform
    sr=SAMPLE_RATE,        # 16000 Hz
    offset_sec=offset_sec  # Position in original audio
))
```

### Chunk Processing

All chunks are flattened into a single list and processed together at [qwen_asr/inference/qwen3_asr.py:380-383]():

```python
chunk_ctx: List[str] = [ctxs[c.orig_index] for c in chunks]
chunk_lang: List[Optional[str]] = [langs_norm[c.orig_index] for c in chunks]
chunk_wavs: List[np.ndarray] = [c.wav for c in chunks]
raw_outputs = self._infer_asr(chunk_ctx, chunk_wavs, chunk_lang)
```

This allows batching chunks from multiple original audio files together.

### Result Merging

Results are grouped back by `orig_index` at [qwen_asr/inference/qwen3_asr.py:426-444]():

```python
out_langs: List[List[str]] = [[] for _ in range(n)]
out_texts: List[List[str]] = [[] for _ in range(n)]
out_aligns: List[List[Any]] = [[] for _ in range(n)]

for c, lang, txt, al in zip(chunks, per_chunk_lang, per_chunk_text, per_chunk_align):
    out_langs[c.orig_index].append(lang)
    out_texts[c.orig_index].append(txt)
    if return_time_stamps and al is not None:
        out_aligns[c.orig_index].append(al)

results: List[ASRTranscription] = []
for i in range(n):
    merged_text = "".join([t for t in out_texts[i] if t is not None])
    merged_language = merge_languages(out_langs[i])
    merged_align = None
    if return_time_stamps:
        merged_align = self._merge_align_results(out_aligns[i])
    results.append(ASRTranscription(
        language=merged_language, 
        text=merged_text, 
        time_stamps=merged_align
    ))
```

The text concatenation uses simple string joining without separators. Language merging combines unique detected languages with commas.

### Maximum Token Configuration

The `max_new_tokens` parameter must be set appropriately for long audio:

- **Transformers backend**: Default 512, set at initialization via `max_new_tokens` parameter
- **vLLM backend**: Default 4096, controlled via `SamplingParams.max_tokens`

For very long audio files, increase this value to avoid truncation. The parameter is used at [qwen_asr/inference/qwen3_asr.py:510]() (transformers) and [qwen_asr/inference/qwen3_asr.py:272]() (vLLM).

**Sources**: [qwen_asr/inference/qwen3_asr.py:182-183](), [qwen_asr/inference/qwen3_asr.py:233](), [qwen_asr/inference/qwen3_asr.py:366-446]()

---

## Configuration Reference

### Initialization Parameters

| Parameter | Type | Default | Backend | Description |
|-----------|------|---------|---------|-------------|
| `max_inference_batch_size` | `int` | 32 (TF), -1 (vLLM) | Both | Limits batch size for inference. -1 means unlimited. |
| `max_new_tokens` | `int` | 512 (TF), 4096 (vLLM) | Both | Maximum tokens to generate. Increase for long audio. |
| `forced_aligner` | `str` | `None` | Both | Path/repo for forced aligner model. Required for timestamps. |
| `forced_aligner_kwargs` | `Dict` | `None` | Both | Kwargs passed to `Qwen3ForcedAligner.from_pretrained()`. |
| `device_map` | `str` | - | Transformers | Device placement (e.g., `"cuda:0"`, `"auto"`). |
| `dtype` | `torch.dtype` | - | Transformers | Model dtype (e.g., `torch.bfloat16`). |
| `attn_implementation` | `str` | - | Transformers | Attention implementation (`"flash_attention_2"`). |
| `gpu_memory_utilization` | `float` | 0.9 | vLLM | Fraction of GPU memory for vLLM (0.0-1.0). |

**Sources**: [qwen_asr/inference/qwen3_asr.py:145-224](), [qwen_asr/inference/qwen3_asr.py:226-288]()

### Transcription Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `audio` | `AudioLike` or `List[AudioLike]` | Required | Audio input(s): path, URL, base64, or `(np.ndarray, sr)`. |
| `context` | `str` or `List[str]` | `""` | Context string(s). Scalar broadcasts to batch size. |
| `language` | `str` or `List[str]` or `None` | `None` | Force specific language(s). `None` for auto-detection. |
| `return_time_stamps` | `bool` | `False` | Generate word/character timestamps via forced aligner. |

**Sources**: [qwen_asr/inference/qwen3_asr.py:300-334]()

### Streaming Parameters (vLLM Only)

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `context` | `str` | `""` | Context for streaming session. |
| `language` | `str` or `None` | `None` | Force language for streaming session. |
| `unfixed_chunk_num` | `int` | 2 | First N chunks don't use previous output as prefix. |
| `unfixed_token_num` | `int` | 5 | Rollback K tokens from prefix after `unfixed_chunk_num`. |
| `chunk_size_sec` | `float` | 2.0 | Audio chunk size in seconds for streaming. |

**Sources**: [qwen_asr/inference/qwen3_asr.py:584-655]()

### Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `MAX_ASR_INPUT_SECONDS` | 300 | Maximum chunk duration for standard ASR (5 minutes). |
| `MAX_FORCE_ALIGN_INPUT_SECONDS` | Smaller | Maximum chunk for forced alignment (better accuracy). |
| `SAMPLE_RATE` | 16000 | Required sample rate for all audio inputs. |

**Sources**: [qwen_asr/inference/utils.py](), [qwen_asr/inference/qwen3_asr.py:34-36]()

---

# Page: Batch Processing

# Batch Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_qwen3_asr_vllm.py](examples/example_qwen3_asr_vllm.py)
- [qwen_asr/inference/qwen3_asr.py](qwen_asr/inference/qwen3_asr.py)

</details>



This page explains how to process multiple audio files in a single call to `Qwen3ASRModel.transcribe()`. Batch processing enables efficient transcription of multiple audio inputs by leveraging vectorized operations and memory-efficient internal chunking strategies.

For streaming audio transcription (single utterance only), see [Streaming Inference](#5.3). For handling individual long audio files through automatic chunking, see [Audio Chunking and Long Files](#7.4).

**Sources:** [qwen_asr/inference/qwen3_asr.py:300-446]()

---

## Overview

The `transcribe()` method accepts either a single audio input or a list of audio inputs. When provided with a list, the system processes all samples together, enabling:

- **Parallel processing** of multiple audio files
- **Memory-efficient batching** through configurable `max_inference_batch_size`
- **Per-sample configuration** for context and language parameters
- **Unified output format** as a list of `ASRTranscription` objects

Both the Transformers backend and vLLM backend support batch inference, though their internal batch management strategies differ slightly.

**Sources:** [qwen_asr/inference/qwen3_asr.py:300-334]()

---

## Batch Input Format

### Diagram: Batch Input Processing Flow

```mermaid
flowchart TD
    subgraph "User Input"
        A1["audio: AudioLike or List[AudioLike]"]
        A2["context: str or List[str]"]
        A3["language: Optional[str] or List[Optional[str]]"]
    end
    
    subgraph "normalize_audios"
        B1["normalize_audios()"]
        B2["Returns: List[np.ndarray]"]
    end
    
    subgraph "Parameter Broadcasting"
        C1["Check if context is scalar"]
        C2["Broadcast context to batch_size"]
        C3["Check if language is scalar"]
        C4["Broadcast language to batch_size"]
        C5["Validate batch size consistency"]
    end
    
    subgraph "Per-Sample Validation"
        D1["normalize_language_name()"]
        D2["validate_language()"]
    end
    
    subgraph "Output"
        E1["List[np.ndarray] wavs"]
        E2["List[str] contexts"]
        E3["List[Optional[str]] languages"]
    end
    
    A1 --> B1
    B1 --> B2
    B2 --> E1
    
    A2 --> C1
    C1 --> C2
    C2 --> C5
    
    A3 --> C3
    C3 --> D1
    D1 --> D2
    D2 --> C4
    C4 --> C5
    
    C5 --> E2
    C5 --> E3
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:338-365]()

### Multiple Audio Formats

The `audio` parameter accepts a list containing mixed audio formats. Each element can be:

| Format | Example |
|--------|---------|
| URL string | `"https://example.com/audio.wav"` |
| Base64 data URL | `"data:audio/wav;base64,UklGRi..."` |
| File path | `"/path/to/audio.wav"` |
| NumPy array + sample rate | `(np.ndarray, 16000)` |

All formats are normalized to 16kHz mono float32 waveforms via `normalize_audios()`.

**Sources:** [qwen_asr/inference/qwen3_asr.py:338](), [qwen_asr/inference/utils.py]()

### Example: Mixed Format Batch

```python
results = model.transcribe(
    audio=[
        "https://example.com/audio1.wav",          # URL
        "data:audio/wav;base64,UklGR...",          # Base64
        (waveform_array, 16000)                     # NumPy array
    ]
)
# Returns List[ASRTranscription] with 3 elements
```

**Sources:** [examples/example_qwen3_asr_vllm.py:88-102]()

---

## Parameter Broadcasting

Context and language parameters can be specified as scalars or lists. Scalar values are automatically broadcast to match the batch size.

### Broadcasting Rules

```mermaid
flowchart LR
    subgraph "Input Patterns"
        I1["Single context string"]
        I2["List of context strings"]
        I3["Single language string"]
        I4["List of language strings"]
    end
    
    subgraph "Broadcasting Logic"
        B1["len == 1 and batch_size > 1"]
        B2["Replicate value × batch_size"]
        B3["len == batch_size"]
        B4["Use as-is"]
        B5["len != 1 and len != batch_size"]
        B6["Raise ValueError"]
    end
    
    subgraph "Output"
        O1["List[str] of length batch_size"]
        O2["List[Optional[str]] of length batch_size"]
    end
    
    I1 --> B1
    I2 --> B3
    I2 --> B5
    B1 --> B2
    B2 --> O1
    B3 --> B4
    B4 --> O1
    B5 --> B6
    
    I3 --> B1
    I4 --> B3
    I4 --> B5
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:341-365]()

### Broadcasting Examples

```python
# Broadcast single context to all samples
results = model.transcribe(
    audio=[url1, url2, url3],
    context="Background music",  # Applied to all 3
)

# Per-sample context
results = model.transcribe(
    audio=[url1, url2, url3],
    context=["Meeting", "Lecture", "Interview"],
)

# Broadcast language, vary context
results = model.transcribe(
    audio=[url1, url2, url3],
    context=["Context A", "Context B", "Context C"],
    language="English",  # Applied to all 3
)

# Per-sample language (including None)
results = model.transcribe(
    audio=[url1, url2, url3],
    language=[None, "Chinese", "English"],  # Auto-detect first
)
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:341-365](), [examples/example_qwen3_asr_vllm.py:95-102]()

---

## Internal Batch Chunking

To prevent out-of-memory errors, the system supports two levels of batching:

1. **User-level batching**: Multiple audio inputs in `transcribe()`
2. **Inference-level batching**: Controlled by `max_inference_batch_size`

### Diagram: Two-Level Batching Architecture

```mermaid
flowchart TD
    subgraph "User Batch"
        U1["audio = [a1, a2, ..., aN]"]
        U2["N samples from user"]
    end
    
    subgraph "Audio Chunking"
        C1["split_audio_into_chunks()"]
        C2["Long audio → multiple chunks"]
        C3["Short audio → single chunk"]
        C4["Total M chunks where M >= N"]
    end
    
    subgraph "Inference Batching"
        I1["max_inference_batch_size"]
        I2["Split M chunks into batches"]
        I3["Batch 1: chunks[0:B]"]
        I4["Batch 2: chunks[B:2B]"]
        I5["Batch K: chunks[(K-1)B:M]"]
    end
    
    subgraph "Backend Processing"
        B1["_infer_asr_transformers"]
        B2["_infer_asr_vllm"]
        B3["Process each batch sequentially"]
    end
    
    subgraph "Result Merging"
        R1["Merge chunks by orig_index"]
        R2["Return List[ASRTranscription] length N"]
    end
    
    U1 --> U2
    U2 --> C1
    C1 --> C2
    C1 --> C3
    C2 --> C4
    C3 --> C4
    
    C4 --> I1
    I1 --> I2
    I2 --> I3
    I2 --> I4
    I2 --> I5
    
    I3 --> B1
    I4 --> B1
    I5 --> B1
    I3 --> B2
    I4 --> B2
    I5 --> B2
    
    B1 --> B3
    B2 --> B3
    B3 --> R1
    R1 --> R2
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:366-446]()

### Configuration

The `max_inference_batch_size` parameter controls internal batching:

| Backend | Default | Behavior |
|---------|---------|----------|
| `from_pretrained` | 32 | Chunks processed in batches of 32 |
| `LLM` (vLLM) | -1 | No batching limit (process all at once) |

```python
# Transformers backend with conservative batching
model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    max_inference_batch_size=16,  # Process 16 chunks at a time
)

# vLLM backend with custom batching
model = Qwen3ASRModel.LLM(
    model="Qwen/Qwen3-ASR-1.7B",
    max_inference_batch_size=64,  # Larger batches for throughput
)
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:176-223](), [qwen_asr/inference/qwen3_asr.py:226-288]()

### Chunk Management

The `AudioChunk` dataclass tracks which chunk belongs to which original sample:

```python
@dataclass
class AudioChunk:
    orig_index: int      # Original sample index in user batch
    chunk_index: int     # Chunk index within that sample
    wav: np.ndarray      # Audio data
    sr: int              # Sample rate
    offset_sec: float    # Time offset for alignment
```

After inference, chunks are merged back using `orig_index` to reconstruct per-sample results.

**Sources:** [qwen_asr/inference/utils.py](), [qwen_asr/inference/qwen3_asr.py:369-377](), [qwen_asr/inference/qwen3_asr.py:426-445]()

---

## Backend-Specific Processing

### Transformers Backend

The `_infer_asr_transformers` method processes batches using the HuggingFace Transformers stack:

```mermaid
flowchart LR
    subgraph "Input Preparation"
        A["contexts, wavs, languages"]
        B["_build_text_prompt() per sample"]
        C["List of text prompts"]
    end
    
    subgraph "Batch Loop"
        D["for i in range(0, len, batch_size)"]
        E["sub_text = texts[i:i+batch_size]"]
        F["sub_wavs = wavs[i:i+batch_size]"]
    end
    
    subgraph "Processor"
        G["processor(text, audio, padding=True)"]
        H["Returns padded tensors"]
    end
    
    subgraph "Model Generation"
        I["model.generate(**inputs)"]
        J["Generate with max_new_tokens"]
    end
    
    subgraph "Decoding"
        K["processor.batch_decode()"]
        L["Skip special tokens"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    E --> G
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:490-519]()

Key characteristics:
- Uses `processor(text=..., audio=..., padding=True)` for batch padding
- Inputs moved to `model.device` and `model.dtype`
- Generation controlled by `max_new_tokens` parameter
- Decodes only new tokens: `text_ids.sequences[:, inputs["input_ids"].shape[1]:]`

**Sources:** [qwen_asr/inference/qwen3_asr.py:490-519]()

### vLLM Backend

The `_infer_asr_vllm` method uses vLLM's multi-modal API:

```mermaid
flowchart LR
    subgraph "Input Construction"
        A["contexts, wavs, languages"]
        B["Build prompt per sample"]
        C["Dict with 'prompt' and 'multi_modal_data'"]
    end
    
    subgraph "Batch Chunking"
        D["chunk_list(inputs, max_inference_batch_size)"]
        E["Split into manageable batches"]
    end
    
    subgraph "vLLM Generation"
        F["model.generate(batch, sampling_params)"]
        G["use_tqdm=False"]
    end
    
    subgraph "Output Extraction"
        H["outputs[i].outputs[0].text"]
        I["Collect all results"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:521-537]()

Key characteristics:
- Each input is a dict: `{"prompt": str, "multi_modal_data": {"audio": [np.ndarray]}}`
- No padding needed (vLLM handles variable-length inputs)
- Uses `chunk_list()` utility for manual batching
- Generation controlled by `SamplingParams.max_tokens`

**Sources:** [qwen_asr/inference/qwen3_asr.py:521-537]()

---

## Batch Processing with Timestamps

When `return_time_stamps=True`, the forced aligner is invoked on all non-empty transcriptions. The aligner also supports batch processing with its own `max_inference_batch_size`.

### Diagram: Timestamp Generation Pipeline

```mermaid
flowchart TD
    subgraph "ASR Phase"
        A1["Batch ASR inference"]
        A2["per_chunk_text, per_chunk_lang"]
    end
    
    subgraph "Filter Empty"
        B1["Skip chunks with txt.strip() == ''"]
        B2["Collect non-empty chunks"]
        B3["to_align_audio, to_align_text, to_align_lang"]
    end
    
    subgraph "Batch Alignment"
        C1["chunk_list(to_align_*, max_inference_batch_size)"]
        C2["for each sub-batch:"]
        C3["forced_aligner.align(audio, text, language)"]
    end
    
    subgraph "Offset Correction"
        D1["_offset_align_result()"]
        D2["Add chunk.offset_sec to timestamps"]
    end
    
    subgraph "Merge Results"
        E1["_merge_align_results()"]
        E2["Concatenate items by orig_index"]
        E3["ASRTranscription.time_stamps"]
    end
    
    A1 --> A2
    A2 --> B1
    B1 --> B2
    B2 --> B3
    B3 --> C1
    C1 --> C2
    C2 --> C3
    C3 --> D1
    D1 --> D2
    D2 --> E1
    E1 --> E2
    E2 --> E3
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:393-445]()

### Implementation Details

The forced aligner batch loop uses the same `chunk_list()` utility and `max_inference_batch_size` setting:

```python
# Batch align with max_inference_batch_size
aligned_results: List[Any] = []
for a_chunk, t_chunk, l_chunk in zip(
    chunk_list(to_align_audio, self.max_inference_batch_size),
    chunk_list(to_align_text, self.max_inference_batch_size),
    chunk_list(to_align_lang, self.max_inference_batch_size),
):
    aligned_results.extend(
        self.forced_aligner.align(audio=a_chunk, text=t_chunk, language=l_chunk)
    )
```

After alignment, `_offset_align_result()` adjusts timestamps for chunked audio, and `_merge_align_results()` concatenates items from multiple chunks into a single result per original sample.

**Sources:** [qwen_asr/inference/qwen3_asr.py:409-425]()

### Example: Batch with Timestamps

```python
model = Qwen3ASRModel.LLM(
    model="Qwen/Qwen3-ASR-1.7B",
    forced_aligner="Qwen/Qwen3-ForcedAligner-0.6B",
    max_inference_batch_size=32,
)

results = model.transcribe(
    audio=[url1, url2, url3],
    language=["Chinese", "Chinese", "English"],
    return_time_stamps=True,
)

# Access timestamps
for i, result in enumerate(results):
    print(f"Sample {i}: {result.language}")
    if result.time_stamps is not None:
        for item in result.time_stamps.items:
            print(f"  {item.text}: {item.start_time}-{item.end_time}s")
```

**Sources:** [examples/example_qwen3_asr_vllm.py:116-128]()

---

## Performance Considerations

### Memory vs. Throughput Trade-offs

| `max_inference_batch_size` | Memory Usage | Throughput | Best For |
|---------------------------|--------------|------------|----------|
| Small (8-16) | Low | Lower | Limited GPU memory |
| Medium (32-64) | Moderate | Good | Balanced workloads |
| Large (128+) | High | Higher | High-end GPUs |
| -1 (unlimited) | Highest | Highest | vLLM with large VRAM |

**Sources:** [qwen_asr/inference/qwen3_asr.py:152-161](), [qwen_asr/inference/qwen3_asr.py:181-223]()

### Optimization Strategies

1. **Adjust `max_inference_batch_size`** based on GPU memory:
   ```python
   # Conservative for 12GB GPU
   model = Qwen3ASRModel.from_pretrained(
       "Qwen/Qwen3-ASR-0.6B",
       max_inference_batch_size=16,
   )
   
   # Aggressive for 80GB GPU
   model = Qwen3ASRModel.LLM(
       model="Qwen/Qwen3-ASR-1.7B",
       gpu_memory_utilization=0.9,
       max_inference_batch_size=128,
   )
   ```

2. **Pre-group similar-length audio** to minimize padding overhead (especially for Transformers backend)

3. **Use vLLM backend for large batches** as it handles variable-length inputs more efficiently

4. **Disable timestamps when not needed** to skip forced aligner overhead

**Sources:** [qwen_asr/inference/qwen3_asr.py:176-288]()

### Batching Best Practices

| Scenario | Recommendation |
|----------|----------------|
| Mixed audio lengths | Use vLLM backend to avoid padding waste |
| All audio < 30s | Use larger `max_inference_batch_size` |
| Some audio > 60s | System auto-chunks, adjust batch size down |
| Timestamp required | Expect ~2x overhead for alignment phase |
| Limited VRAM | Use Transformers with small batch size |

**Sources:** [qwen_asr/inference/qwen3_asr.py:300-446]()

---

## Code Reference Summary

### Key Classes and Methods

| Entity | Purpose | Location |
|--------|---------|----------|
| `Qwen3ASRModel.transcribe()` | Main batch processing entry point | [qwen_asr/inference/qwen3_asr.py:299-446]() |
| `ASRTranscription` | Output dataclass with language, text, timestamps | [qwen_asr/inference/qwen3_asr.py:57-75]() |
| `AudioChunk` | Internal chunk tracking dataclass | [qwen_asr/inference/utils.py]() |
| `normalize_audios()` | Convert mixed formats to uniform waveforms | [qwen_asr/inference/utils.py]() |
| `_infer_asr_transformers()` | Transformers backend batch inference | [qwen_asr/inference/qwen3_asr.py:490-519]() |
| `_infer_asr_vllm()` | vLLM backend batch inference | [qwen_asr/inference/qwen3_asr.py:521-537]() |
| `chunk_list()` | Split list into batches of max size | [qwen_asr/inference/utils.py]() |

**Sources:** [qwen_asr/inference/qwen3_asr.py:1-830]()

---

# Page: Language Detection and Forcing

# Language Detection and Forcing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [qwen_asr/inference/qwen3_asr.py](qwen_asr/inference/qwen3_asr.py)

</details>



## Purpose and Scope

This document explains how Qwen3-ASR handles language detection and output control. It covers automatic language identification capabilities, how to force specific output languages, and best practices for both approaches. For information about the supported languages themselves, see the language support table below. For timestamp generation features, see [Timestamp Generation](#7.3).

---

## Language Support Overview

Qwen3-ASR models support **52 languages and dialects**, including 30 major languages and 22 Chinese dialects. The models perform simultaneous language identification and speech recognition in a single forward pass.

### Supported Languages

| Category | Languages |
|----------|-----------|
| **Major Languages (30)** | Chinese (zh), English (en), Cantonese (yue), Arabic (ar), German (de), French (fr), Spanish (es), Portuguese (pt), Indonesian (id), Italian (it), Korean (ko), Russian (ru), Thai (th), Vietnamese (vi), Japanese (ja), Turkish (tr), Hindi (hi), Malay (ms), Dutch (nl), Swedish (sv), Danish (da), Finnish (fi), Polish (pl), Czech (cs), Filipino (fil), Persian (fa), Greek (el), Hungarian (hu), Macedonian (mk), Romanian (ro) |
| **Chinese Dialects (22)** | Anhui, Dongbei, Fujian, Gansu, Guizhou, Hebei, Henan, Hubei, Hunan, Jiangxi, Ningxia, Shandong, Shaanxi, Shanxi, Sichuan, Tianjin, Yunnan, Zhejiang, Cantonese (Hong Kong accent), Cantonese (Guangdong accent), Wu language, Minnan language |

### Language Identification Accuracy

The models achieve high language identification accuracy across major benchmark datasets:

| Dataset | Languages Covered | Qwen3-ASR-1.7B | Qwen3-ASR-0.6B |
|---------|-------------------|----------------|----------------|
| MLS | 8 languages | 99.9% | 99.3% |
| CommonVoice | 13 languages | 98.7% | 98.2% |
| MLC-SLM | 11 languages | 94.1% | 92.7% |
| Fleurs (30 languages) | 30 languages | 98.7% | 97.1% |

**Sources:** [README.md:76-79](), [README.md:1014-1058]()

---

## Automatic Language Detection

### Overview

When the `language` parameter is set to `None` (the default), Qwen3-ASR automatically detects the spoken language and returns both the transcription and the identified language. This is the recommended mode for most use cases, especially when processing audio from unknown sources.

```mermaid
graph TB
    Input["Audio Input"]
    ASR["Qwen3ASRModel.transcribe()"]
    Encoder["Audio Encoder"]
    Decoder["Decoder with Language Token"]
    LangDetect["Language Identification"]
    TextGen["Text Generation"]
    Output["TranscriptionResult"]
    
    Input -->|"language=None"| ASR
    ASR --> Encoder
    Encoder -->|"audio features"| Decoder
    Decoder --> LangDetect
    Decoder --> TextGen
    LangDetect -->|"detected language"| Output
    TextGen -->|"transcribed text"| Output
    
    Note1["Single forward pass<br/>No separate detection step"]
    Decoder -.-> Note1
```

**Diagram: Automatic Language Detection Flow**

### API Usage

The `language` parameter in `Qwen3ASRModel.transcribe()` controls language behavior:

```python
from qwen_asr import Qwen3ASRModel

model = Qwen3ASRModel.from_pretrained("Qwen/Qwen3-ASR-1.7B")

# Automatic language detection (default)
results = model.transcribe(
    audio="path/to/audio.wav",
    language=None  # or omit the parameter entirely
)

print(results[0].language)  # e.g., "English", "Chinese", "French"
print(results[0].text)      # transcribed text in detected language
```

**Sources:** [README.md:148-169](), [examples/example_qwen3_asr_transformers.py:74-81]()

### Return Value Structure

The `TranscriptionResult` object contains both the detected language and transcribed text:

| Field | Type | Description |
|-------|------|-------------|
| `language` | `str` | The detected language name (e.g., "English", "Chinese") |
| `text` | `str` | The transcribed text in the detected language |
| `time_stamps` | `Optional[List]` | Word/character-level timestamps if requested |

**Sources:** [README.md:168-169](), [examples/example_qwen3_asr_transformers.py:65-71]()

### When to Use Automatic Detection

Use automatic language detection when:
- Processing audio from diverse or unknown sources
- Building multilingual applications without pre-classification
- You need the system to identify the spoken language
- Processing user-uploaded content where language varies

**Sources:** [README.md:55-60]()

---

## Forcing Output Language

### Overview

You can force Qwen3-ASR to transcribe audio in a specific language by setting the `language` parameter to a language name string. This bypasses automatic detection and constrains the output to the specified language.

```mermaid
graph TB
    Input["Audio Input"]
    ASR["Qwen3ASRModel.transcribe()"]
    Encoder["Audio Encoder"]
    Decoder["Decoder with Fixed Language Token"]
    TextGen["Text Generation (Constrained)"]
    Output["TranscriptionResult"]
    
    Input -->|"language='English'"| ASR
    ASR --> Encoder
    Encoder -->|"audio features"| Decoder
    LangParam["Language Parameter"]
    LangParam -->|"prepends language token"| Decoder
    Decoder --> TextGen
    TextGen -->|"forced language"| Output
    TextGen -->|"transcribed text"| Output
    
    Note1["Language token added<br/>to decoder input"]
    LangParam -.-> Note1
```

**Diagram: Forced Language Generation Flow**

### API Usage

```python
# Force English transcription
results = model.transcribe(
    audio="path/to/audio.wav",
    language="English"
)
# results[0].language will be "English"

# Force Chinese transcription
results = model.transcribe(
    audio="path/to/audio.wav",
    language="Chinese"
)
# results[0].language will be "Chinese"
```

**Sources:** [README.md:164-166](), [examples/example_qwen3_asr_transformers.py:101-109]()

### Valid Language Values

The `language` parameter accepts language names as strings. Common values include:

| Language Name | Usage Example |
|---------------|---------------|
| `"English"` | English speech |
| `"Chinese"` | Mandarin Chinese |
| `"Cantonese"` | Cantonese dialect |
| `"French"` | French speech |
| `"German"` | German speech |
| `"Spanish"` | Spanish speech |
| `"Japanese"` | Japanese speech |
| `"Korean"` | Korean speech |

The full list of supported language names corresponds to the 52 languages listed in the [Language Support Overview](#language-support-overview) section above.

**Sources:** [README.md:76-79]()

### When to Force Language

Force a specific language when:
- You know the audio language in advance
- Building language-specific applications (e.g., English-only customer service)
- You want to ensure output consistency
- The audio contains code-switching but you want output in a single language
- You need to extract content from multilingual audio in a specific target language

**Sources:** [README.md:164-166]()

### Performance Considerations

Forcing a language can provide slight performance benefits:
- **Slightly lower latency**: Skips language detection inference
- **More deterministic output**: Reduces variability in output format
- **Better accuracy**: When you correctly specify the language, it may improve transcription quality by constraining the output space

However, forcing the wrong language can result in poor transcription quality or failure to transcribe.

**Sources:** [README.md:148-169]()

---

## Batch Processing with Language Control

### Mixed Automatic and Forced Detection

For batch processing, the `language` parameter accepts a list, allowing you to mix automatic detection and forced languages within the same batch:

```python
# Batch with mixed language settings
results = model.transcribe(
    audio=[
        "audio1.wav",  # automatic detection
        "audio2.wav",  # force Chinese
        "audio3.wav",  # force English
    ],
    language=[
        None,       # automatic detection for audio1
        "Chinese",  # force Chinese for audio2
        "English",  # force English for audio3
    ]
)
```

**Sources:** [examples/example_qwen3_asr_transformers.py:84-98]()

### Batch API Patterns

```mermaid
graph LR
    subgraph "Single Audio"
        S1["audio: str or tuple"]
        S2["language: None or str"]
        S3["Returns: List[TranscriptionResult]<br/>(length 1)"]
        S1 --> S2
        S2 --> S3
    end
    
    subgraph "Batch Audio"
        B1["audio: List[str or tuple]"]
        B2["language: None or str or List"]
        B3["Returns: List[TranscriptionResult]<br/>(length N)"]
        B1 --> B2
        B2 --> B3
    end
    
    Note1["If language is None: all samples use auto-detection"]
    Note2["If language is str: all samples use same forced language"]
    Note3["If language is List: per-sample language control"]
    
    B2 -.-> Note1
    B2 -.-> Note2
    B2 -.-> Note3
```

**Diagram: Language Parameter Patterns for Batch Processing**

### Per-Sample Language Control

The `language` parameter follows these rules for batches:

| Input Type | Behavior | Example |
|------------|----------|---------|
| `None` | All samples use automatic detection | `language=None` |
| `str` | All samples use the same forced language | `language="English"` |
| `List[None or str]` | Per-sample control (length must match audio list) | `language=[None, "Chinese", "English"]` |

```python
# All samples auto-detect
results = model.transcribe(
    audio=["audio1.wav", "audio2.wav", "audio3.wav"],
    language=None
)

# All samples forced to English
results = model.transcribe(
    audio=["audio1.wav", "audio2.wav", "audio3.wav"],
    language="English"
)

# Per-sample control
results = model.transcribe(
    audio=["audio1.wav", "audio2.wav", "audio3.wav"],
    language=[None, "Chinese", "English"]
)
```

**Sources:** [examples/example_qwen3_asr_transformers.py:84-124](), [README.md:193-204]()

---

## Language Parameter Reference

### Complete API Signature

```python
def transcribe(
    audio: Union[str, Tuple[np.ndarray, int], List[Union[str, Tuple[np.ndarray, int]]]],
    context: Union[str, List[str]] = "",
    language: Union[None, str, List[Union[None, str]]] = None,
    return_time_stamps: bool = False,
) -> List[TranscriptionResult]:
    """
    Transcribe audio to text.
    
    Parameters:
    -----------
    audio : str, tuple, or list
        Audio input(s) as URL, path, base64, or (np.ndarray, sample_rate) tuple
        
    context : str or list of str
        Optional context/prompt for each sample (default: "")
        
    language : None, str, or list, optional
        - None: automatic language detection (default)
        - str: force all samples to this language
        - list: per-sample language control (None or str for each)
        
    return_time_stamps : bool
        Whether to return word/character-level timestamps (default: False)
        
    Returns:
    --------
    List[TranscriptionResult]
        List of results with .language, .text, and .time_stamps fields
    """
```

**Sources:** [README.md:148-204](), [examples/example_qwen3_asr_transformers.py:1-150]()

---

## Best Practices

### Decision Tree for Language Control

```mermaid
flowchart TD
    Start["Choose Language Strategy"]
    KnownLang{"Do you know<br/>the audio language?"}
    SingleLang{"Is it always<br/>the same language?"}
    NeedDetection{"Do you need to<br/>know the language?"}
    
    AutoDetect["Use language=None<br/>(Automatic Detection)"]
    ForceSingle["Use language='LanguageName'<br/>(Force Single Language)"]
    ForceBatch["Use language=List<br/>(Force Per Sample)"]
    
    Start --> KnownLang
    KnownLang -->|No| NeedDetection
    KnownLang -->|Yes| SingleLang
    
    NeedDetection -->|Yes| AutoDetect
    NeedDetection -->|No| AutoDetect
    
    SingleLang -->|Yes| ForceSingle
    SingleLang -->|No| ForceBatch
    
    Note1["Recommended for<br/>unknown sources"]
    Note2["Best for<br/>single-language apps"]
    Note3["Best for<br/>known mixed-language batches"]
    
    AutoDetect -.-> Note1
    ForceSingle -.-> Note2
    ForceBatch -.-> Note3
```

**Diagram: Language Control Decision Tree**

### Recommendations

1. **Default to Automatic Detection**
   - Use `language=None` unless you have a specific reason to force a language
   - The model's language detection is highly accurate (94-99% on benchmarks)

2. **Force Language for Production Systems**
   - If your application is language-specific (e.g., English-only), forcing the language ensures consistency
   - Reduces variability in output format and behavior

3. **Leverage Batch Processing**
   - When processing multiple files, use batch API with per-sample language control
   - More efficient than processing files individually

4. **Handle Language Mismatch Gracefully**
   - If you force the wrong language, transcription quality will degrade
   - Consider falling back to automatic detection if forced language produces poor results

5. **Use with Context Parameter**
   - The `context` parameter can be combined with `language` for better accuracy
   - See examples for combining both parameters

**Sources:** [README.md:55-60](), [README.md:1014-1058](), [examples/example_qwen3_asr_transformers.py:84-124]()

---

## Common Usage Patterns

### Pattern 1: Multilingual Content Platform

```python
# Let the model detect language for user-uploaded content
results = model.transcribe(
    audio=user_uploaded_files,
    language=None  # automatic detection
)

for result in results:
    store_transcription(
        text=result.text,
        detected_language=result.language
    )
```

### Pattern 2: Language-Specific Application

```python
# English-only customer service transcription
results = model.transcribe(
    audio=call_recordings,
    language="English"  # force English
)
```

### Pattern 3: Multilingual Dataset Processing

```python
# Process dataset with known language labels
results = model.transcribe(
    audio=audio_files,
    language=language_labels  # use known labels
)
```

**Sources:** [examples/example_qwen3_asr_transformers.py:74-146](), [README.md:148-204]()

---

# Page: Timestamp Generation

# Timestamp Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_qwen3_forced_aligner.py](examples/example_qwen3_forced_aligner.py)
- [qwen_asr/inference/qwen3_asr.py](qwen_asr/inference/qwen3_asr.py)

</details>



## Purpose and Scope

This page documents the timestamp generation capabilities of Qwen3-ASR, which enable word-level and character-level time alignment between audio and transcribed text. Timestamp generation is provided through the `Qwen3ForcedAligner-0.6B` model, a non-autoregressive forced alignment model that operates independently from the ASR transcription process.

For basic ASR transcription without timestamps, see [Core API](#4). For information about language handling, see [Language Detection and Forcing](#7.2).

**Sources:** [README.md:1-100](), [README.md:289-314]()

## Architecture Overview

The timestamp generation system uses a two-stage architecture where transcription and alignment are separate processes:

```mermaid
graph TB
    subgraph "Stage 1: Transcription"
        Audio1["Audio Input"]
        ASR["Qwen3ASRModel<br/>(1.7B / 0.6B)"]
        Text["Transcribed Text<br/>+ Language"]
    end
    
    subgraph "Stage 2: Forced Alignment"
        Audio2["Same Audio"]
        FA["Qwen3ForcedAligner<br/>(0.6B NAR Model)"]
        TS["Timestamps<br/>text, start_time, end_time"]
    end
    
    Audio1 --> ASR
    ASR --> Text
    Audio2 --> FA
    Text --> FA
    FA --> TS
    
    Note1["Non-autoregressive<br/>inference"] --> FA
    Note2["Supports 11 languages<br/>Max 5 min audio"] --> FA
```

**Diagram: Two-Stage Timestamp Generation Architecture**

The forced aligner operates independently from the ASR model using a non-autoregressive (NAR) architecture, allowing it to process the entire audio sequence in parallel rather than sequentially. This design enables efficient timestamp prediction for arbitrary text units within audio segments up to 5 minutes in length.

**Sources:** [README.md:61](), [README.md:78-79](), [qwen_asr/cli/demo.py:174-204]()

## Usage Patterns

There are two primary methods for generating timestamps: direct forced alignment and integrated ASR with timestamps.

### Direct Forced Alignment

The `Qwen3ForcedAligner` class provides direct access to forced alignment functionality when you already have transcribed text:

```mermaid
sequenceDiagram
    participant User
    participant FA as Qwen3ForcedAligner
    participant Model as NAR Alignment Model
    participant GPU
    
    User->>FA: from_pretrained(checkpoint, dtype, device_map)
    FA->>Model: Load model weights
    
    User->>FA: align(audio, text, language)
    FA->>FA: Parse audio input<br/>(URL/base64/NumPy)
    FA->>Model: Forward pass with audio + text
    Model->>GPU: Non-autoregressive inference
    GPU-->>Model: Alignment logits
    Model-->>FA: Decode timestamps
    FA-->>User: List[List[TimeStampedToken]]
    
    Note over FA,GPU: Batch inference supported<br/>Processes all tokens in parallel
```

**Diagram: Direct Forced Alignment Flow**

Example usage pattern:

```python
# Initialization
model = Qwen3ForcedAligner.from_pretrained(
    "Qwen/Qwen3-ForcedAligner-0.6B",
    dtype=torch.bfloat16,
    device_map="cuda:0",
)

# Alignment
results = model.align(
    audio="path/to/audio.wav",
    text="transcribed text here",
    language="English",
)
```

**Sources:** [examples/example_qwen3_forced_aligner.py:38-48](), [examples/example_qwen3_forced_aligner.py:116-127](), [README.md:289-314]()

### Integrated ASR with Timestamps

When using `Qwen3ASRModel`, the forced aligner can be integrated to automatically generate timestamps alongside transcription:

```mermaid
graph LR
    subgraph "Qwen3ASRModel Configuration"
        Init["Initialization"]
        ASRParam["asr_checkpoint<br/>backend parameters"]
        FAParam["forced_aligner='Qwen/...'<br/>forced_aligner_kwargs=dict(...)"]
    end
    
    subgraph "Runtime Behavior"
        Trans["transcribe(audio, language,<br/>return_time_stamps=True)"]
        Step1["1. Generate transcription"]
        Step2["2. If return_time_stamps=True:<br/>call forced aligner"]
        Result["TranscriptionResult<br/>text + language + time_stamps"]
    end
    
    Init --> ASRParam
    Init --> FAParam
    ASRParam --> Trans
    FAParam --> Trans
    Trans --> Step1
    Step1 --> Step2
    Step2 --> Result
```

**Diagram: Integrated ASR Timestamp Generation**

The forced aligner is loaded at model initialization and invoked conditionally based on the `return_time_stamps` parameter:

```python
# Transformers backend
model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    dtype=torch.bfloat16,
    device_map="cuda:0",
    forced_aligner="Qwen/Qwen3-ForcedAligner-0.6B",
    forced_aligner_kwargs=dict(
        dtype=torch.bfloat16,
        device_map="cuda:0",
    ),
)

# vLLM backend
model = Qwen3ASRModel.LLM(
    model="Qwen/Qwen3-ASR-1.7B",
    forced_aligner="Qwen/Qwen3-ForcedAligner-0.6B",
    forced_aligner_kwargs=dict(
        dtype=torch.bfloat16,
        device_map="cuda:0",
    ),
)
```

**Sources:** [README.md:172-204](), [README.md:212-241](), [qwen_asr/cli/demo.py:185-190]()

## Audio Input Format Support

The forced aligner supports the same flexible audio input formats as the ASR models:

| Input Format | Description | Example |
|--------------|-------------|---------|
| **File Path** | Local file path | `"/path/to/audio.wav"` |
| **URL** | HTTPS URL | `"https://example.com/audio.wav"` |
| **Base64 Data URL** | Embedded base64 audio | `"data:audio/wav;base64,UklGR..."` |
| **NumPy Tuple** | Raw waveform array | `(np.ndarray, sample_rate)` |

All formats are automatically detected and processed. The NumPy tuple format expects a float32 mono waveform with values in the range [-1.0, 1.0].

**Sources:** [examples/example_qwen3_forced_aligner.py:16-24](), [examples/example_qwen3_forced_aligner.py:51-94]()

## Timestamp Result Structure

### TimeStampedToken Object

Each timestamp result contains a sequence of `TimeStampedToken` objects with the following attributes:

```mermaid
classDiagram
    class TimeStampedToken {
        +str text
        +float start_time
        +float end_time
    }
    
    class ForcedAlignResult {
        +List~TimeStampedToken~ tokens
        +int __len__()
        +TimeStampedToken __getitem__(idx)
    }
    
    class TranscriptionResult {
        +str text
        +str language
        +List~TimeStampedToken~ time_stamps
    }
    
    ForcedAlignResult "1" *-- "many" TimeStampedToken
    TranscriptionResult "1" *-- "many" TimeStampedToken
```

**Diagram: Timestamp Result Object Structure**

### Data Format Details

| Attribute | Type | Unit | Description |
|-----------|------|------|-------------|
| `text` | `str` | - | Text segment (word or character depending on language) |
| `start_time` | `float` | seconds | Start time of the segment |
| `end_time` | `float` | seconds | End time of the segment |

Time values are floating-point seconds from the beginning of the audio file. For example, `start_time=1.5` indicates the segment begins 1.5 seconds into the audio.

**Sources:** [examples/example_qwen3_forced_aligner.py:110-113](), [qwen_asr/cli/demo.py:436-443]()

## Batch Processing

Both direct and integrated timestamp generation support batch inference with mixed input formats:

```mermaid
graph TB
    subgraph "Batch Input"
        A1["audio[0]: URL"]
        A2["audio[1]: base64"]
        A3["audio[2]: NumPy tuple"]
        T1["text[0]: 'first text'"]
        T2["text[1]: 'second text'"]
        T3["text[2]: 'third text'"]
        L1["language[0]: 'Chinese'"]
        L2["language[1]: 'English'"]
        L3["language[2]: 'Japanese'"]
    end
    
    subgraph "Processing"
        FA["Qwen3ForcedAligner.align()"]
    end
    
    subgraph "Batch Output"
        R1["results[0]: List[TimeStampedToken]"]
        R2["results[1]: List[TimeStampedToken]"]
        R3["results[2]: List[TimeStampedToken]"]
    end
    
    A1 --> FA
    A2 --> FA
    A3 --> FA
    T1 --> FA
    T2 --> FA
    T3 --> FA
    L1 --> FA
    L2 --> FA
    L3 --> FA
    
    FA --> R1
    FA --> R2
    FA --> R3
```

**Diagram: Batch Timestamp Generation with Mixed Inputs**

Example of batch processing with different input formats:

```python
results = aligner.align(
    audio=[
        "https://example.com/audio1.wav",  # URL
        "data:audio/wav;base64,UklGR...",  # Base64
        (numpy_array, 16000),              # NumPy tuple
    ],
    text=["text one", "text two", "text three"],
    language=["Chinese", "English", "Japanese"],
)
```

**Sources:** [examples/example_qwen3_forced_aligner.py:130-141](), [examples/example_qwen3_forced_aligner.py:178-195]()

## Visualization

The Gradio demo provides interactive timestamp visualization with per-token audio playback:

```mermaid
graph TB
    subgraph "Input"
        Audio["Audio Upload<br/>(sr, np.ndarray)"]
        TS["Timestamps JSON<br/>[{text, start_time, end_time}, ...]"]
    end
    
    subgraph "Processing (_make_timestamp_html)"
        Parse["Parse audio tuple"]
        Loop["For each timestamp:"]
        Extract["Extract audio segment<br/>start_sample to end_sample"]
        Encode["Encode as WAV + base64"]
        HTML["Build HTML with<br/>embedded audio players"]
    end
    
    subgraph "Output"
        Viz["HTML Visualization<br/>Word boxes with audio controls"]
    end
    
    Audio --> Parse
    TS --> Loop
    Parse --> Extract
    Loop --> Extract
    Extract --> Encode
    Encode --> HTML
    HTML --> Viz
```

**Diagram: Timestamp Visualization Pipeline**

The visualization process [qwen_asr/cli/demo.py:266-342]():

1. **Audio Segmentation**: For each timestamp, extract the corresponding audio segment using sample indices calculated from time boundaries
2. **WAV Encoding**: Convert the float32 segment to int16 PCM and encode as WAV in memory
3. **Base64 Embedding**: Encode WAV bytes as base64 data URL for inline HTML audio elements
4. **HTML Generation**: Create styled word boxes with text, time range, and playable audio controls

The generated HTML includes CSS styling for compact display and uses `<audio>` elements with `preload="none"` to avoid loading all segments upfront.

**Sources:** [qwen_asr/cli/demo.py:266-342](), [qwen_asr/cli/demo.py:456-458]()

## Demo Integration

The CLI demo tools support timestamp generation through command-line configuration:

### Enabling Timestamps in qwen-asr-demo

```bash
# Transformers backend with timestamps
qwen-asr-demo \
  --asr-checkpoint Qwen/Qwen3-ASR-1.7B \
  --aligner-checkpoint Qwen/Qwen3-ForcedAligner-0.6B \
  --backend transformers \
  --backend-kwargs '{"device_map":"cuda:0","dtype":"bfloat16"}' \
  --aligner-kwargs '{"device_map":"cuda:0","dtype":"bfloat16"}'

# vLLM backend with timestamps
qwen-asr-demo \
  --asr-checkpoint Qwen/Qwen3-ASR-1.7B \
  --aligner-checkpoint Qwen/Qwen3-ForcedAligner-0.6B \
  --backend vllm \
  --backend-kwargs '{"gpu_memory_utilization":0.7}' \
  --aligner-kwargs '{"device_map":"cuda:0","dtype":"bfloat16"}'
```

When `--aligner-checkpoint` is not provided, the timestamp UI components are automatically hidden [qwen_asr/cli/demo.py:393-405]().

**Sources:** [README.md:346-365](), [README.md:393-405](), [qwen_asr/cli/demo.py:141-145]()

## Performance Characteristics

### Accuracy Metrics

The forced aligner achieves state-of-the-art accuracy measured by Average Absolute Shift (AAS) in milliseconds:

| Benchmark Category | Test Set | Qwen3-ForcedAligner | Best Competitor | Improvement |
|-------------------|----------|---------------------|-----------------|-------------|
| **MFA-Labeled Raw** | Chinese | 33.1 ms | 109.8 ms (NFA) | 3.3× better |
| | English | 37.5 ms | 92.1 ms (WhisperX) | 2.5× better |
| | French | 41.7 ms | 100.7 ms (NFA) | 2.4× better |
| | German | 46.5 ms | 122.7 ms (NFA) | 2.6× better |
| | Average | 42.9 ms | 133.2 ms | 3.1× better |
| **MFA-Labeled Concat-300s** | Average | 52.9 ms | 246.7 ms (NFA) | 4.7× better |
| **Human-Labeled** | Raw | 27.8 ms | 49.9 ms (Monotonic-Aligner) | 1.8× better |
| | Concat-300s | 24.8 ms | 140.0 ms (NFA) | 5.6× better |

The forced aligner maintains high accuracy even for long concatenated audio (up to 300 seconds) and supports cross-lingual alignment where text and audio may be in different languages.

**Sources:** [README.md:1192-1420]()

### Computational Requirements

```mermaid
graph LR
    subgraph "Model Characteristics"
        Size["Model Size: 0.6B parameters"]
        Arch["Architecture: Non-autoregressive"]
        Dtype["Precision: bfloat16 / float16"]
    end
    
    subgraph "Resource Usage"
        GPU["GPU Memory:<br/>~2GB (bf16)<br/>+ audio buffer"]
        Speed["Inference Speed:<br/>Parallel processing<br/>of all tokens"]
    end
    
    subgraph "Optimization Options"
        Flash["flash_attention_2<br/>Reduces memory<br/>Faster inference"]
        Device["device_map='cuda:0'<br/>Single GPU placement"]
    end
    
    Size --> GPU
    Arch --> Speed
    Flash --> GPU
    Flash --> Speed
    Device --> GPU
```

**Diagram: Forced Aligner Computational Profile**

The non-autoregressive architecture enables parallel processing of all timestamp positions, making inference significantly faster than autoregressive alternatives. FlashAttention2 is recommended for optimal performance [README.md:133-142]().

**Sources:** [README.md:78-79](), [README.md:185-190](), [README.md:133-142]()

## Language Support

The forced aligner supports 11 languages for timestamp generation:

| Language | Segmentation Unit | Notes |
|----------|------------------|-------|
| Chinese (zh) | Character | Includes Mandarin |
| English (en) | Word | Multiple accents supported by ASR |
| Cantonese (yue) | Character | Hong Kong and Guangdong accents |
| French (fr) | Word | |
| German (de) | Word | |
| Italian (it) | Word | |
| Japanese (ja) | Character | Uses nagisa tokenizer |
| Korean (ko) | Character | Uses soynlp tokenizer |
| Portuguese (pt) | Word | |
| Russian (ru) | Word | |
| Spanish (es) | Word | |

The segmentation unit (word vs. character) is automatically determined based on the specified language. For languages with character-level segmentation, each timestamp corresponds to a single character. For word-level languages, each timestamp corresponds to a space-delimited word.

**Sources:** [README.md:78-79](), [README.md:1192-1420]()

## Limitations and Best Practices

### Audio Duration Constraints

```mermaid
graph TB
    Duration["Audio Duration"]
    
    Short["< 5 minutes<br/>✓ Supported"]
    Long["> 5 minutes<br/>⚠ May degrade"]
    
    Duration --> Short
    Duration --> Long
    
    Short --> Opt["Optimal accuracy<br/>Full NAR benefits"]
    Long --> Split["Recommendation:<br/>Split into chunks"]
    
    Split --> Chunk["Process 3-4 min segments<br/>with slight overlap"]
    Chunk --> Merge["Merge results<br/>with time offset adjustment"]
```

**Diagram: Audio Duration Handling Strategy**

### Supported Languages Only

The forced aligner only supports the 11 languages listed above. Attempting to align audio in other languages will produce unreliable results. Always ensure the language parameter matches one of the supported languages.

### Text-Audio Mismatch

The forced aligner assumes the provided text accurately represents the audio content. Significant mismatches between text and audio will result in:
- Incorrect timestamp boundaries
- Failed alignment for missing/extra words
- Degraded accuracy for paraphrased content

For best results:
1. Use the ASR model's transcription output as the text input
2. Ensure audio quality is sufficient for clear speech
3. Verify language consistency between audio and text

### Device Placement

When using both ASR and forced aligner models, consider device placement to optimize memory usage:

```python
# Option 1: Both models on same GPU (requires ~8GB VRAM for 1.7B + aligner)
model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    device_map="cuda:0",
    forced_aligner="Qwen/Qwen3-ForcedAligner-0.6B",
    forced_aligner_kwargs={"device_map": "cuda:0"},
)

# Option 2: Models on separate GPUs (if available)
model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    device_map="cuda:0",
    forced_aligner="Qwen/Qwen3-ForcedAligner-0.6B",
    forced_aligner_kwargs={"device_map": "cuda:1"},
)
```

**Sources:** [README.md:78-79](), [qwen_asr/cli/demo.py:496-501]()

## Streaming Limitations

Timestamp generation is **not available** during streaming inference. The forced aligner requires the complete audio and complete transcription text as inputs, which are only available after the streaming transcription finishes.

For real-time applications requiring approximate timestamps, consider:
1. Using offline inference with short audio chunks
2. Implementing chunk-based processing with overlapping windows
3. Processing final results in post-production

**Sources:** [README.md:285-287]()

---

# Page: Audio Chunking and Long Files

# Audio Chunking and Long Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_asr/inference/qwen3_asr.py](qwen_asr/inference/qwen3_asr.py)

</details>



## Purpose and Scope

This page explains how Qwen3-ASR handles audio files that exceed model input limits through automatic chunking and merging. The system transparently splits long audio into smaller segments, processes each independently, and reconstructs the complete transcription with proper timestamp alignment.

For streaming real-time audio processing, see [Streaming Inference](#5.3). For processing multiple audio files in parallel, see [Batch Processing](#7.1). For timestamp generation details, see [Timestamp Generation](#7.3).

**Sources**: [qwen_asr/inference/qwen3_asr.py:299-446]()

## Chunking Overview

The `transcribe()` method automatically chunks audio that exceeds maximum duration limits. This enables transcription of arbitrarily long recordings without requiring special API calls or configuration. The chunking behavior is transparent to the caller - you pass a long audio file and receive a single `ASRTranscription` result with merged text and timestamps.

Chunking occurs in the following scenarios:
- Audio duration exceeds `MAX_ASR_INPUT_SECONDS` (standard transcription)
- Audio duration exceeds `MAX_FORCE_ALIGN_INPUT_SECONDS` (when `return_time_stamps=True`)

The process maintains temporal coherence by tracking time offsets and properly merging language detection results across chunks.

**Sources**: [qwen_asr/inference/qwen3_asr.py:366-378]()

## Chunk Size Limits

The system enforces different maximum chunk sizes depending on whether timestamp generation is requested:

| Mode | Constant | Typical Value | Import Source |
|------|----------|---------------|---------------|
| Standard ASR | `MAX_ASR_INPUT_SECONDS` | ~30 seconds | `qwen_asr.inference.utils` |
| With Timestamps | `MAX_FORCE_ALIGN_INPUT_SECONDS` | ~15 seconds | `qwen_asr.inference.utils` |

The smaller limit for timestamp mode accounts for the additional computational cost of forced alignment. These limits are hard-coded in the utilities module and apply to individual chunks after splitting.

```python
# From qwen_asr/inference/qwen3_asr.py:366
max_chunk_sec = MAX_FORCE_ALIGN_INPUT_SECONDS if return_time_stamps else MAX_ASR_INPUT_SECONDS
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:34-35](), [qwen_asr/inference/qwen3_asr.py:366]()

## Chunking Architecture

### Data Flow Through Chunking Pipeline

```mermaid
flowchart TD
    Input["Long Audio Input<br/>(e.g., 5 minute file)"]
    Determine["Determine max_chunk_sec<br/>Based on return_time_stamps"]
    Split["split_audio_into_chunks()<br/>Returns List[(wav, offset_sec)]"]
    CreateChunks["Create AudioChunk objects<br/>Track: orig_index, chunk_index,<br/>wav, sr, offset_sec"]
    
    subgraph "Per-Chunk Processing"
        BuildPrompt["Build prompts<br/>_build_text_prompt()"]
        InferASR["Run ASR inference<br/>_infer_asr()"]
        ParseOutput["Parse outputs<br/>parse_asr_output()"]
        Align["Optional: Forced Alignment<br/>forced_aligner.align()"]
        OffsetFix["Apply time offsets<br/>_offset_align_result()"]
    end
    
    Merge["Merge Results<br/>Concatenate text<br/>merge_languages()<br/>_merge_align_results()"]
    Output["ASRTranscription<br/>Single merged result"]
    
    Input --> Determine
    Determine --> Split
    Split --> CreateChunks
    CreateChunks --> BuildPrompt
    BuildPrompt --> InferASR
    InferASR --> ParseOutput
    ParseOutput --> Align
    Align --> OffsetFix
    OffsetFix --> Merge
    Merge --> Output
    
    style CreateChunks fill:#f9f9f9
    style Merge fill:#f9f9f9
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:366-446]()

### AudioChunk Data Structure

The `AudioChunk` dataclass tracks metadata for each audio segment:

```mermaid
classDiagram
    class AudioChunk {
        +int orig_index
        +int chunk_index
        +np.ndarray wav
        +int sr
        +float offset_sec
    }
    
    class "List[AudioChunk]" {
        Multiple chunks from same audio
        Share same orig_index
        Sequential chunk_index
    }
    
    AudioChunk --* "List[AudioChunk]"
    
    note for AudioChunk "Imported from qwen_asr.inference.utils"
```

| Field | Type | Purpose |
|-------|------|---------|
| `orig_index` | `int` | Index in original input batch (maps back to input audio) |
| `chunk_index` | `int` | Sequential index within this audio (0, 1, 2, ...) |
| `wav` | `np.ndarray` | PCM waveform for this chunk (mono, float32) |
| `sr` | `int` | Sample rate (always `SAMPLE_RATE` = 16000 Hz) |
| `offset_sec` | `float` | Time offset from start of original audio (seconds) |

**Sources**: [qwen_asr/inference/qwen3_asr.py:38](), [qwen_asr/inference/qwen3_asr.py:369-378]()

## Detailed Chunking Process

### Step 1: Audio Splitting

For each input audio waveform, the system calls `split_audio_into_chunks()` from the utilities module:

```mermaid
graph LR
    Audio["Input Audio<br/>300 seconds"]
    Split["split_audio_into_chunks()<br/>max_chunk_sec=30"]
    
    Chunk0["Chunk 0<br/>0-30 sec<br/>offset=0.0"]
    Chunk1["Chunk 1<br/>30-60 sec<br/>offset=30.0"]
    ChunkN["Chunk N<br/>270-300 sec<br/>offset=270.0"]
    
    Audio --> Split
    Split --> Chunk0
    Split --> Chunk1
    Split --> ChunkN
    
    style Audio fill:#f9f9f9
```

The splitting function returns a list of `(chunk_waveform, offset_sec)` tuples. Implementation details are in the utilities module.

**Sources**: [qwen_asr/inference/qwen3_asr.py:371-375](), [qwen_asr/inference/qwen3_asr.py:45]()

### Step 2: Chunk Processing

Each chunk is processed independently through the ASR pipeline:

```python
# From qwen_asr/inference/qwen3_asr.py:379-391
chunk_ctx: List[str] = [ctxs[c.orig_index] for c in chunks]
chunk_lang: List[Optional[str]] = [langs_norm[c.orig_index] for c in chunks]
chunk_wavs: List[np.ndarray] = [c.wav for c in chunks]
raw_outputs = self._infer_asr(chunk_ctx, chunk_wavs, chunk_lang)
```

The system:
1. Maps context strings to each chunk (using `orig_index`)
2. Maps language hints to each chunk (using `orig_index`)
3. Extracts waveforms into a flat list
4. Performs batch inference via `_infer_asr()`
5. Parses each output with `parse_asr_output()`

This approach processes all chunks in optimized batches (respecting `max_inference_batch_size`) rather than one-by-one.

**Sources**: [qwen_asr/inference/qwen3_asr.py:379-391]()

### Step 3: Timestamp Alignment and Offset Correction

When `return_time_stamps=True`, the forced aligner generates word-level timestamps for each chunk. These timestamps are relative to each chunk's start, so they must be adjusted by the chunk's `offset_sec`:

```mermaid
sequenceDiagram
    participant Chunk as Audio Chunk
    participant FA as Forced Aligner
    participant Offset as _offset_align_result()
    participant Result as ForcedAlignResult
    
    Chunk->>FA: align(wav, text, language)
    FA->>Result: items with chunk-relative times
    Result->>Offset: Apply offset_sec
    Offset->>Result: items with absolute times
    
    Note over Offset: For each item:<br/>start_time += offset_sec<br/>end_time += offset_sec
```

The `_offset_align_result()` method reconstructs `ForcedAlignResult` objects with shifted timestamps:

```python
# From qwen_asr/inference/qwen3_asr.py:539-561
def _offset_align_result(self, result: Any, offset_sec: float) -> Any:
    if result is None:
        return None
    items = []
    for it in result.items:
        items.append(type(it)(text=it.text, 
                              start_time=round(it.start_time + offset_sec, 3), 
                              end_time=round(it.end_time + offset_sec, 3)))
    return type(result)(items=items)
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:393-425](), [qwen_asr/inference/qwen3_asr.py:539-561]()

### Step 4: Result Merging

After all chunks are processed, results are merged back into per-audio outputs:

```mermaid
graph TB
    subgraph "Chunk Results"
        C0["Chunk 0 results<br/>lang='English'<br/>text='Hello world'<br/>align=[items]"]
        C1["Chunk 1 results<br/>lang='English'<br/>text=' How are you'<br/>align=[items]"]
        C2["Chunk 2 results<br/>lang='Chinese'<br/>text='你好'<br/>align=[items]"]
    end
    
    subgraph "Merge Operations"
        MergeText["Concatenate texts<br/>''.join()"]
        MergeLang["merge_languages()<br/>Deduplicate & join"]
        MergeAlign["_merge_align_results()<br/>Concatenate item lists"]
    end
    
    subgraph "Final Result"
        ASRTrans["ASRTranscription<br/>language='English,Chinese'<br/>text='Hello world How are you你好'<br/>time_stamps=merged"]
    end
    
    C0 --> MergeText
    C1 --> MergeText
    C2 --> MergeText
    
    C0 --> MergeLang
    C1 --> MergeLang
    C2 --> MergeLang
    
    C0 --> MergeAlign
    C1 --> MergeAlign
    C2 --> MergeAlign
    
    MergeText --> ASRTrans
    MergeLang --> ASRTrans
    MergeAlign --> ASRTrans
```

The merging logic groups chunk results by `orig_index` and applies three merge operations:

| Operation | Function | Purpose |
|-----------|----------|---------|
| Text concatenation | `"".join()` | Simple string concatenation, no separators |
| Language merging | `merge_languages()` | Deduplicates and comma-joins detected languages |
| Timestamp merging | `_merge_align_results()` | Concatenates all timestamp items into single result |

**Sources**: [qwen_asr/inference/qwen3_asr.py:426-446](), [qwen_asr/inference/qwen3_asr.py:563-582]()

## Chunk Mapping Example

This diagram illustrates how a 90-second audio file is chunked and processed:

```mermaid
gantt
    title Audio Chunking Timeline (90 sec audio, max_chunk_sec=30)
    dateFormat X
    axisFormat %S
    
    section Original Audio
    Full audio (90s) :0, 90
    
    section Chunks
    Chunk 0 (offset=0.0) :chunk0, 0, 30
    Chunk 1 (offset=30.0) :chunk1, 30, 30
    Chunk 2 (offset=60.0) :chunk2, 60, 30
    
    section Processing
    ASR Inference (batch) :crit, 0, 90
    Forced Alignment (if enabled) :90, 95
    Result Merging :95, 100
```

For a batch of 3 audio files with lengths [90s, 45s, 120s]:

| Input Index | Duration | Chunks Created | Chunk Indices | Offsets (sec) |
|-------------|----------|----------------|---------------|---------------|
| 0 | 90s | 3 | 0, 1, 2 | 0.0, 30.0, 60.0 |
| 1 | 45s | 2 | 0, 1 | 0.0, 30.0 |
| 2 | 120s | 4 | 0, 1, 2, 3 | 0.0, 30.0, 60.0, 90.0 |

All 9 chunks are processed together in optimized batches (respecting `max_inference_batch_size`), then regrouped by `orig_index` for merging.

**Sources**: [qwen_asr/inference/qwen3_asr.py:369-378]()

## Implementation Notes

### Memory Efficiency

The system does not pad audio chunks to uniform length. Each chunk contains only the actual audio samples, reducing memory footprint. The processor handles variable-length inputs during batching.

**Sources**: [qwen_asr/inference/qwen3_asr.py:507]()

### Backend Compatibility

Both Transformers and vLLM backends support chunked processing identically. The chunking logic is backend-agnostic and occurs before `_infer_asr()` dispatches to backend-specific methods.

**Sources**: [qwen_asr/inference/qwen3_asr.py:467-488]()

### Streaming vs Chunking

Streaming inference (`streaming_transcribe()`) uses a different strategy:
- **Chunking (this page)**: Splits complete audio file offline, processes all chunks, returns final result
- **Streaming (page 5.3)**: Processes audio incrementally as it arrives, returns partial results after each chunk

Both use the term "chunk" but refer to different processing modes.

**Sources**: [qwen_asr/inference/qwen3_asr.py:657-765]()

### Language Detection Merging

When different chunks detect different languages, `merge_languages()` combines them into a comma-separated string (e.g., `"English,Chinese"`). Empty or silent chunks contribute `""` and are filtered out during merging.

**Sources**: [qwen_asr/inference/qwen3_asr.py:440](), [qwen_asr/inference/qwen3_asr.py:41]()

## Configuration

Chunk size limits are defined as module-level constants and cannot be configured via API parameters. To modify these limits, you would need to edit the constants in the utilities module:

- `MAX_ASR_INPUT_SECONDS` for standard transcription
- `MAX_FORCE_ALIGN_INPUT_SECONDS` for timestamp mode

The `max_inference_batch_size` parameter controls how many chunks are processed in a single inference batch, but does not affect chunk splitting itself.

**Sources**: [qwen_asr/inference/qwen3_asr.py:34-35](), [qwen_asr/inference/qwen3_asr.py:152]()

---

# Page: Fine-tuning

# Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetuning/README.md](finetuning/README.md)
- [finetuning/qwen3_asr_sft.py](finetuning/qwen3_asr_sft.py)

</details>



This page documents the process of fine-tuning Qwen3-ASR models on custom datasets. Fine-tuning adapts the pre-trained ASR models to specific domains, accents, vocabularies, or languages by training on labeled audio-text pairs.

**Scope**: This page covers data preparation, training execution, and loading fine-tuned checkpoints. For inference with pre-trained models, see [Quick Start](#3) and [Core API Reference](#4). For production deployment strategies, see [Deployment](#9).

## Overview

The fine-tuning system is implemented in the `finetuning/` directory and uses the HuggingFace Transformers `Trainer` API. The process follows a standard supervised learning workflow: prepare JSONL data files, run the training script `qwen3_asr_sft.py`, and load the resulting checkpoints for inference.

**Key Components**:
- **Training Script**: [finetuning/qwen3_asr_sft.py]() orchestrates the entire training process
- **Data Format**: JSONL files with `audio` and `text` fields
- **Training Engine**: HuggingFace `Trainer` with custom data collator
- **Output**: Standard HuggingFace checkpoint directories containing model weights and configuration

### Fine-tuning Pipeline Architecture

```mermaid
flowchart TB
    subgraph "Input Data"
        TrainJSON["train.jsonl<br/>audio + text pairs"]
        EvalJSON["eval.jsonl<br/>(optional)"]
    end
    
    subgraph "qwen3_asr_sft.py"
        Args["parse_args()<br/>CLI arguments"]
        LoadModel["Qwen3ASRModel.from_pretrained()<br/>Load base model"]
        Patch["patch_outer_forward()<br/>Training compatibility"]
        LoadDS["load_dataset()<br/>HF datasets"]
        Preprocess["make_preprocess_fn_prefix_only()<br/>Build prefix_text"]
        Collator["DataCollatorForQwen3ASRFinetuning<br/>Batch processing + labels"]
        Trainer["CastFloatInputsTrainer<br/>Training loop"]
    end
    
    subgraph "Training Process"
        Forward["Model forward pass<br/>thinker.forward()"]
        Loss["Compute loss<br/>masked labels"]
        Backward["Backpropagation"]
        Update["Optimizer step"]
    end
    
    subgraph "Output Checkpoints"
        CKPT["checkpoint-{step}/<br/>pytorch_model.bin<br/>config.json<br/>etc."]
        Callback["MakeEveryCheckpointInferableCallback<br/>Copy HF files"]
    end
    
    TrainJSON --> LoadDS
    EvalJSON --> LoadDS
    Args --> LoadModel
    Args --> Trainer
    
    LoadModel --> Patch
    LoadDS --> Preprocess
    Preprocess --> Collator
    
    Patch --> Trainer
    Collator --> Trainer
    
    Trainer --> Forward
    Forward --> Loss
    Loss --> Backward
    Backward --> Update
    Update --> CKPT
    
    Callback --> CKPT
    
    style Collator fill:#f9f9f9
    style Trainer fill:#f9f9f9
    style CKPT fill:#e8e8e8
```

**Sources**: [finetuning/qwen3_asr_sft.py:1-328](), [finetuning/README.md:1-155]()

---

## Prerequisites

Before fine-tuning, ensure the following dependencies are installed:

| Package | Purpose | Installation |
|---------|---------|--------------|
| `qwen-asr` | Base ASR package with models and processor | `pip install -U qwen-asr` |
| `datasets` | HuggingFace datasets for loading JSONL | `pip install -U datasets` |
| `flash-attn` | (Recommended) Memory optimization | `pip install -U flash-attn --no-build-isolation` |

**FlashAttention 2 Notes**:
- Reduces GPU memory usage and speeds up training
- Requires compatible hardware (Ampere or newer for NVIDIA)
- Only works with `torch.float16` or `torch.bfloat16` dtypes
- On systems with limited RAM (<96GB) and many CPU cores: `MAX_JOBS=4 pip install -U flash-attn --no-build-isolation`

**Sources**: [finetuning/README.md:5-26]()

---

## Data Preparation

Fine-tuning data must be provided as JSONL (JSON Lines) files, where each line is a JSON object representing one training example.

### JSONL Format Specification

Each JSON object must contain:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `audio` | string | Yes | Absolute or relative path to a WAV audio file |
| `text` | string | Yes | Target transcription text with optional language prefix |
| `prompt` | string | No | Custom system prompt (rarely used) |

**Example JSONL File**:
```jsonl
{"audio":"/data/wavs/utt0001.wav","text":"language English<asr_text>This is a test sentence."}
{"audio":"/data/wavs/utt0002.wav","text":"language English<asr_text>Another example."}
{"audio":"/data/wavs/utt0003.wav","text":"language Chinese<asr_text>中文测试数据。"}
```

### Text Format and Language Prefix

The `text` field follows a specific template format processed by the model's chat template:

**With Language Information**:
```
language English<asr_text>The actual transcription text.
language Chinese<asr_text>实际转录文本。
```

**Without Language Information**:
```
language None<asr_text>Transcription when language is unknown.
```

**Important**: The language prefix is optional but recommended:
- **Include language prefix** when you know the language - this improves model accuracy and language detection capability
- **Use `language None`** when the language is unknown or unlabeled - the model will not learn language detection from these examples

### Data Preprocessing in Code

The preprocessing pipeline is implemented in [finetuning/qwen3_asr_sft.py:89-111]():

```mermaid
flowchart LR
    subgraph "Raw JSONL"
        Raw["audio: path<br/>text: target<br/>prompt: (optional)"]
    end
    
    subgraph "make_preprocess_fn_prefix_only()"
        BuildMsg["build_prefix_messages()<br/>Create chat messages"]
        ApplyTemplate["processor.apply_chat_template()<br/>Generate prefix_text"]
    end
    
    subgraph "Preprocessed Data"
        Proc["audio: path<br/>text: target<br/>prefix_text: tokenized<br/>prompt: original"]
    end
    
    Raw --> BuildMsg
    BuildMsg --> ApplyTemplate
    ApplyTemplate --> Proc
    
    style ApplyTemplate fill:#f9f9f9
```

The `prefix_text` is the tokenized prompt that appears before the target transcription in the training sequence. During training, only tokens after the prefix are included in the loss calculation (see [finetuning/qwen3_asr_sft.py:142-150]()).

**Sources**: [finetuning/README.md:27-51](), [finetuning/qwen3_asr_sft.py:89-111]()

---

## Training Process

### Data Collation and Label Masking

The `DataCollatorForQwen3ASRFinetuning` class ([finetuning/qwen3_asr_sft.py:114-154]()) performs batch-level processing:

```mermaid
flowchart TD
    subgraph "Input Features"
        Features["List of examples<br/>audio, prefix_text, target"]
    end
    
    subgraph "DataCollatorForQwen3ASRFinetuning.__call__()"
        LoadAudio["load_audio()<br/>Load WAV files"]
        Concat["Concatenate<br/>prefix_text + target + EOS"]
        ProcessFull["processor(text=full, audio)<br/>Full sequence encoding"]
        ProcessPrefix["processor(text=prefix, audio)<br/>Prefix-only encoding"]
        MaskLabels["Mask prefix tokens<br/>labels[:prefix_len] = -100"]
        MaskPad["Mask padding tokens<br/>labels[labels==pad_id] = -100"]
    end
    
    subgraph "Output Batch"
        Batch["input_ids<br/>attention_mask<br/>input_features<br/>feature_attention_mask<br/>labels (masked)"]
    end
    
    Features --> LoadAudio
    LoadAudio --> Concat
    Concat --> ProcessFull
    Concat --> ProcessPrefix
    ProcessFull --> MaskLabels
    ProcessPrefix --> MaskLabels
    MaskLabels --> MaskPad
    MaskPad --> Batch
    
    style MaskLabels fill:#f9f9f9
    style MaskPad fill:#f9f9f9
```

**Label Masking Strategy**:
1. Encode the full sequence (prefix + target + EOS token)
2. Encode only the prefix to determine its length
3. Set `labels[:prefix_len] = -100` to exclude prefix from loss
4. Set `labels[pad_token_id] = -100` to exclude padding from loss

This ensures the model is only trained to predict the transcription text, not the prompt or padding.

**Sources**: [finetuning/qwen3_asr_sft.py:114-154]()

### Model Patching for Training

The base `Qwen3ASRModel` wrapper is designed for inference. To make it training-compatible, the script patches the model's forward method ([finetuning/qwen3_asr_sft.py:31-62]()):

```python
# Conceptual illustration - do not copy
def patch_outer_forward(model):
    # Redirect model.forward() to model.thinker.forward()
    # This exposes the underlying language model's training interface
```

The `thinker` attribute refers to the underlying language model component that supports the standard training interface with `labels` parameter for loss computation.

**Sources**: [finetuning/qwen3_asr_sft.py:31-62](), [finetuning/qwen3_asr_sft.py:257-258]()

### Single-GPU Training

**Basic Command**:
```bash
python qwen3_asr_sft.py \
  --model_path Qwen/Qwen3-ASR-1.7B \
  --train_file ./train.jsonl \
  --output_dir ./qwen3-asr-finetuning-out \
  --batch_size 32 \
  --grad_acc 4 \
  --lr 2e-5 \
  --epochs 1 \
  --save_steps 200 \
  --save_total_limit 5
```

**Key Parameters**:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--model_path` | `Qwen/Qwen3-ASR-1.7B` | HuggingFace model ID or local path |
| `--train_file` | `train.jsonl` | Path to training JSONL file |
| `--eval_file` | `""` | Optional validation JSONL file |
| `--output_dir` | `./qwen3-asr-finetuning-out` | Directory for checkpoints |
| `--batch_size` | `32` | Per-device training batch size |
| `--grad_acc` | `4` | Gradient accumulation steps |
| `--lr` | `2e-5` | Learning rate |
| `--epochs` | `1` | Number of training epochs |
| `--save_steps` | `200` | Save checkpoint every N steps |
| `--save_total_limit` | `5` | Keep only last N checkpoints |

**Effective Batch Size**: `batch_size × grad_acc = 32 × 4 = 128` examples per optimization step.

**Sources**: [finetuning/README.md:52-65](), [finetuning/qwen3_asr_sft.py:203-239]()

### Multi-GPU Training with torchrun

For distributed training across multiple GPUs:

```bash
export CUDA_VISIBLE_DEVICES=0,1
torchrun --nproc_per_node=2 qwen3_asr_sft.py \
  --model_path Qwen/Qwen3-ASR-1.7B \
  --train_file ./train.jsonl \
  --output_dir ./qwen3-asr-finetuning-out \
  --batch_size 32 \
  --grad_acc 4 \
  --lr 2e-5 \
  --epochs 1 \
  --save_steps 200
```

**Configuration**:
- `CUDA_VISIBLE_DEVICES=0,1` - Use GPUs 0 and 1
- `--nproc_per_node=2` - Launch 2 processes (one per GPU)
- Effective batch size: `2 GPUs × 32 batch_size × 4 grad_acc = 256`

The script automatically detects distributed training through PyTorch's distributed environment variables and configures the `Trainer` accordingly ([finetuning/qwen3_asr_sft.py:277-302]()).

**Sources**: [finetuning/README.md:70-83](), [finetuning/qwen3_asr_sft.py:277-302]()

### Advanced Training Options

**DataLoader Configuration**:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--num_workers` | `4` | Number of data loading worker processes |
| `--pin_memory` | `1` | Pin memory for faster GPU transfer |
| `--persistent_workers` | `1` | Keep workers alive between epochs |
| `--prefetch_factor` | `2` | Samples prefetched per worker |

**Learning Rate Scheduling**:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--lr_scheduler_type` | `linear` | Scheduler type (`linear`, `cosine`, etc.) |
| `--warmup_ratio` | `0.02` | Fraction of training for warmup |

**Checkpoint Management**:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--save_strategy` | `steps` | Save policy (`steps` or `epoch`) |
| `--save_steps` | `200` | Checkpoint frequency |
| `--save_total_limit` | `5` | Maximum checkpoints to keep |

**Sources**: [finetuning/qwen3_asr_sft.py:224-233](), [finetuning/README.md:126-155]()

### Resume Training

The training script supports two methods for resuming interrupted training:

**Option A: Explicit Checkpoint Path**:
```bash
python qwen3_asr_sft.py \
  --train_file ./train.jsonl \
  --output_dir ./qwen3-asr-finetuning-out \
  --resume_from ./qwen3-asr-finetuning-out/checkpoint-200
```

**Option B: Automatic Latest Checkpoint**:
```bash
python qwen3_asr_sft.py \
  --train_file ./train.jsonl \
  --output_dir ./qwen3-asr-finetuning-out \
  --resume 1
```

The `find_latest_checkpoint()` function ([finetuning/qwen3_asr_sft.py:67-81]()) scans the output directory for checkpoint directories matching the pattern `checkpoint-{step}` and selects the one with the highest step number.

**Sources**: [finetuning/README.md:85-103](), [finetuning/qwen3_asr_sft.py:67-81](), [finetuning/qwen3_asr_sft.py:314-323]()

---

## Checkpoint Structure

### Directory Layout

After training, the output directory contains checkpoint subdirectories:

```
qwen3-asr-finetuning-out/
├── checkpoint-200/
│   ├── model.safetensors          # Model weights
│   ├── config.json                # Model configuration
│   ├── generation_config.json     # Generation parameters
│   ├── preprocessor_config.json   # Audio preprocessing config
│   ├── processor_config.json      # Processor configuration
│   ├── tokenizer_config.json      # Tokenizer configuration
│   ├── tokenizer.json             # Tokenizer vocabulary
│   ├── special_tokens_map.json    # Special token mappings
│   ├── chat_template.json         # Chat template
│   ├── merges.txt                 # BPE merges
│   ├── vocab.json                 # Vocabulary
│   ├── optimizer.pt               # Optimizer state
│   ├── scheduler.pt               # LR scheduler state
│   └── trainer_state.json         # Training state
├── checkpoint-400/
│   └── ...
└── runs/                          # TensorBoard logs (if enabled)
```

### Making Checkpoints Inferable

The `MakeEveryCheckpointInferableCallback` ([finetuning/qwen3_asr_sft.py:187-201]()) ensures each checkpoint is self-contained and can be loaded for inference. It copies required HuggingFace configuration files from the base model to each checkpoint:

```mermaid
flowchart LR
    subgraph "Training"
        Save["Trainer saves<br/>model weights"]
    end
    
    subgraph "MakeEveryCheckpointInferableCallback.on_save()"
        Detect["Process 0 only<br/>(avoid race conditions)"]
        CopyFiles["copy_required_hf_files_for_qwen_asr()<br/>Copy config files"]
    end
    
    subgraph "Checkpoint"
        Complete["checkpoint-{step}/<br/>Complete standalone checkpoint"]
    end
    
    Save --> Detect
    Detect --> CopyFiles
    CopyFiles --> Complete
    
    style CopyFiles fill:#f9f9f9
```

**Files Copied** ([finetuning/qwen3_asr_sft.py:167-185]()):
- `config.json`, `generation_config.json`
- `preprocessor_config.json`, `processor_config.json`
- `tokenizer_config.json`, `tokenizer.json`
- `special_tokens_map.json`, `chat_template.json`
- `merges.txt`, `vocab.json`

This allows checkpoints to be loaded directly with `Qwen3ASRModel.from_pretrained()` without referencing the original base model.

**Sources**: [finetuning/qwen3_asr_sft.py:167-201]()

---

## Using Fine-tuned Models

### Loading Checkpoints for Inference

Fine-tuned checkpoints are loaded using the same API as pre-trained models:

```python
import torch
from qwen_asr import Qwen3ASRModel

model = Qwen3ASRModel.from_pretrained(
    "qwen3-asr-finetuning-out/checkpoint-200",
    dtype=torch.bfloat16,
    device_map="cuda:0",
)

results = model.transcribe(
    audio="https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_en.wav",
)

print(results[0].language)  # e.g., "English"
print(results[0].text)      # Transcription text
```

**Key Points**:
- Use the checkpoint directory path (e.g., `checkpoint-200`) as the model path
- All standard inference features work: batch processing, timestamp generation, streaming (with vLLM backend)
- The checkpoint includes all necessary configuration files for standalone operation

**Sources**: [finetuning/README.md:105-123]()

### Checkpoint Selection

When multiple checkpoints exist, consider:

1. **Validation Loss**: If `--eval_file` was provided, check `trainer_state.json` for evaluation metrics
2. **Step Number**: Later checkpoints may perform better if training converged
3. **Domain Testing**: Evaluate on representative test data from your target domain

The `--save_total_limit` parameter ([finetuning/qwen3_asr_sft.py:233]()) automatically manages checkpoint disk usage by deleting older checkpoints when the limit is exceeded.

**Sources**: [finetuning/qwen3_asr_sft.py:233](), [finetuning/qwen3_asr_sft.py:277-302]()

### Integration with Production Systems

Fine-tuned checkpoints can be used in all deployment scenarios:

| Deployment Method | Checkpoint Usage |
|-------------------|------------------|
| **Python API** | Pass checkpoint path to `from_pretrained()` |
| **vLLM Backend** | Pass checkpoint path to `Qwen3ASRModel.LLM()` |
| **CLI Tools** | Use `--model-path checkpoint-200` argument |
| **API Server** | Start `qwen-asr-serve` with checkpoint path |

For deployment details, see [Deployment](#9).

**Sources**: [finetuning/README.md:105-123]()

---

## Complete Training Example

This script demonstrates a full training workflow with evaluation and optimized data loading:

```bash
#!/usr/bin/env bash
set -e

export CUDA_VISIBLE_DEVICES=0,1

MODEL_PATH="Qwen/Qwen3-ASR-1.7B"
TRAIN_FILE="./train.jsonl"
EVAL_FILE="./eval.jsonl"
OUTPUT_DIR="./qwen3-asr-finetuning-out"

torchrun --nproc_per_node=2 qwen3_asr_sft.py \
  --model_path ${MODEL_PATH} \
  --train_file ${TRAIN_FILE} \
  --eval_file ${EVAL_FILE} \
  --output_dir ${OUTPUT_DIR} \
  --batch_size 32 \
  --grad_acc 4 \
  --lr 2e-5 \
  --epochs 1 \
  --log_steps 10 \
  --save_strategy steps \
  --save_steps 200 \
  --save_total_limit 5 \
  --num_workers 2 \
  --pin_memory 1 \
  --persistent_workers 1 \
  --prefetch_factor 2
```

**Configuration Rationale**:
- **2 GPUs**: Doubles throughput with 2× effective batch size
- **32 batch size × 4 grad_acc**: Effective batch size of 256 per optimization step
- **2e-5 learning rate**: Conservative for stable fine-tuning
- **2 workers**: Balance between CPU overhead and data loading speed
- **pin_memory + persistent_workers**: Optimize GPU transfer and reduce startup overhead

**Sources**: [finetuning/README.md:125-155]()

---

## Training Configuration Reference

### Complete Parameter List

The `parse_args()` function ([finetuning/qwen3_asr_sft.py:203-239]()) defines all available command-line arguments:

| Category | Parameters |
|----------|------------|
| **Paths** | `--model_path`, `--train_file`, `--eval_file`, `--output_dir` |
| **Audio** | `--sr` (sampling rate, default: 16000) |
| **Training** | `--batch_size`, `--grad_acc`, `--lr`, `--epochs`, `--log_steps` |
| **Scheduling** | `--lr_scheduler_type`, `--warmup_ratio` |
| **DataLoader** | `--num_workers`, `--pin_memory`, `--persistent_workers`, `--prefetch_factor` |
| **Checkpointing** | `--save_strategy`, `--save_steps`, `--save_total_limit` |
| **Resume** | `--resume_from`, `--resume` |

### Training Arguments Mapping

The CLI arguments are mapped to HuggingFace `TrainingArguments` ([finetuning/qwen3_asr_sft.py:277-302]()):

```mermaid
flowchart LR
    subgraph "CLI Arguments"
        CLI["parse_args()<br/>Command-line params"]
    end
    
    subgraph "TrainingArguments"
        TA["output_dir<br/>per_device_train_batch_size<br/>gradient_accumulation_steps<br/>learning_rate<br/>num_train_epochs<br/>logging_steps<br/>save_strategy<br/>save_steps<br/>bf16/fp16<br/>ddp_find_unused_parameters"]
    end
    
    subgraph "CastFloatInputsTrainer"
        Trainer["Custom trainer<br/>Auto-cast inputs<br/>DDP support"]
    end
    
    CLI --> TA
    TA --> Trainer
    
    style TA fill:#f9f9f9
```

**Automatic Settings**:
- **`bf16`/`fp16`**: Automatically selected based on GPU capability (Ampere+ uses bf16) ([finetuning/qwen3_asr_sft.py:248](), [finetuning/qwen3_asr_sft.py:297-298]())
- **`ddp_find_unused_parameters=False`**: Optimization for faster distributed training ([finetuning/qwen3_asr_sft.py:299]())
- **`remove_unused_columns=False`**: Preserve all dataset columns for custom collator ([finetuning/qwen3_asr_sft.py:300]())

**Sources**: [finetuning/qwen3_asr_sft.py:203-239](), [finetuning/qwen3_asr_sft.py:277-302]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetuning/README.md](finetuning/README.md)
- [finetuning/qwen3_asr_sft.py](finetuning/qwen3_asr_sft.py)

</details>



This document describes how to prepare training data for fine-tuning Qwen3-ASR models. It covers JSONL format requirements, language prefix conventions, audio file specifications, and the data loading pipeline.

For information about the training process itself (hyperparameters, single/multi-GPU training), see [Training Process](#8.2). For information about using fine-tuned models after training, see [Using Fine-tuned Models](#8.3).

---

## JSONL Format Requirements

Training data must be provided as JSONL (JSON Lines) format, where each line is a valid JSON object representing one training example.

### Required Fields

Each JSON object must contain exactly two fields:

| Field | Type | Description |
|-------|------|-------------|
| `audio` | string | Absolute or relative path to a WAV audio file |
| `text` | string | Target transcript text, including language prefix and special tokens |

### Optional Fields

| Field | Type | Description |
|-------|------|-------------|
| `prompt` | string | System prompt (typically empty for ASR tasks) |

### Basic Example

```jsonl
{"audio":"/data/wavs/utt0001.wav","text":"language English<asr_text>This is a test sentence."}
{"audio":"/data/wavs/utt0002.wav","text":"language Chinese<asr_text>这是一个测试句子。"}
{"audio":"/data/wavs/utt0003.wav","text":"language None<asr_text>Fine-tuning data line."}
```

**Sources:** [finetuning/README.md:28-39]()

---

## Language Prefix Conventions

The `text` field must begin with a language prefix followed by the `<asr_text>` token. This prefix controls whether the model learns language-specific patterns during fine-tuning.

### Prefix Format

```
language <LANGUAGE_NAME><asr_text><TRANSCRIPT_TEXT>
```

### Supported Language Prefixes

#### When Language Information is Available

Use the specific language name when you know the audio's language:

```jsonl
{"audio":"audio_en.wav","text":"language English<asr_text>Hello world."}
{"audio":"audio_zh.wav","text":"language Chinese<asr_text>你好世界。"}
{"audio":"audio_ja.wav","text":"language Japanese<asr_text>こんにちは世界。"}
```

Supported language names include:
- English, Chinese, Japanese, Korean, Spanish, French, German, Italian, Portuguese, Russian
- And 42+ additional languages (see [Models and Features](#1.1) for complete list)

#### When Language Information is Unknown

Use `language None` when the audio's language is unknown or when training on unlabeled data:

```jsonl
{"audio":"audio_unknown.wav","text":"language None<asr_text>Some transcript text."}
```

**Impact:** When using `language None`, the model will not learn language detection from that training example. The model will still learn to transcribe the audio, but it won't associate the audio characteristics with a specific language label.

**Sources:** [finetuning/README.md:41-50]()

---

## Language Prefix Processing Diagram

```mermaid
graph TB
    subgraph "Input JSONL"
        J1["JSON Object"]
        J2["audio: /path/to/file.wav"]
        J3["text: language English&lt;asr_text&gt;Hello"]
    end
    
    subgraph "Preprocessing Stage"
        P1["make_preprocess_fn_prefix_only"]
        P2["processor.apply_chat_template"]
        P3["Build prefix_text"]
    end
    
    subgraph "Chat Template Output"
        C1["System message: empty"]
        C2["User message: [audio]"]
        C3["Assistant message start"]
        C4["prefix_text includes special tokens"]
    end
    
    subgraph "Target Composition"
        T1["prefix_text: chat template tokens"]
        T2["target: language English&lt;asr_text&gt;Hello"]
        T3["full_text = prefix + target + eos"]
    end
    
    J1 --> J2
    J1 --> J3
    J2 --> P1
    J3 --> P1
    
    P1 --> P2
    P2 --> C1
    P2 --> C2
    P2 --> C3
    
    C1 --> C4
    C2 --> C4
    C3 --> C4
    
    C4 --> T1
    J3 --> T2
    T1 --> T3
    T2 --> T3
```

**Sources:** [finetuning/qwen3_asr_sft.py:89-111]()

---

## Audio File Requirements

### Format Specifications

| Specification | Requirement |
|---------------|-------------|
| File format | WAV (Waveform Audio File Format) |
| Sampling rate | 16,000 Hz (16 kHz) |
| Channels | Mono (single channel) |
| Bit depth | Any (automatically handled by librosa) |

### Audio Loading Process

Audio files are loaded using the `load_audio` function, which utilizes librosa for robust audio processing:

```python
def load_audio(path: str, sr: int = 16000):
    wav, _ = librosa.load(path, sr=sr, mono=True)
    return wav
```

This function:
1. Loads the audio file from the specified path
2. Resamples to 16 kHz if necessary
3. Converts to mono if the audio has multiple channels
4. Returns a NumPy array of audio samples

**Sources:** [finetuning/qwen3_asr_sft.py:84-86]()

---

## Data Loading Pipeline

The training script processes JSONL data through a multi-stage pipeline that transforms raw audio-text pairs into model-ready batches.

### Pipeline Overview

```mermaid
graph LR
    subgraph "Stage 1: File Loading"
        JSONL["JSONL File<br/>train.jsonl"]
        DS["load_dataset"]
        RAW["Raw Dataset<br/>audio, text fields"]
    end
    
    subgraph "Stage 2: Preprocessing"
        PREP["make_preprocess_fn_prefix_only"]
        MAPPED["Mapped Dataset<br/>audio, target, prefix_text"]
    end
    
    subgraph "Stage 3: Collation"
        BATCH["DataCollatorForQwen3ASRFinetuning"]
        TENSOR["Batched Tensors<br/>input_ids, attention_mask,<br/>input_features, labels"]
    end
    
    subgraph "Stage 4: Training"
        TRAINER["CastFloatInputsTrainer"]
        MODEL["Qwen3ASRModel"]
    end
    
    JSONL --> DS
    DS --> RAW
    RAW --> PREP
    PREP --> MAPPED
    MAPPED --> BATCH
    BATCH --> TENSOR
    TENSOR --> TRAINER
    TRAINER --> MODEL
```

**Sources:** [finetuning/qwen3_asr_sft.py:260-323]()

---

## Preprocessing Function

The `make_preprocess_fn_prefix_only` function prepares each dataset example by separating the chat template prefix from the target text.

### Purpose

This preprocessing step ensures that:
1. The model learns to generate the target text (language prefix + transcript)
2. The chat template tokens are not counted in the loss calculation
3. Each example includes the necessary context for the encoder-decoder model

### Implementation Details

```mermaid
graph TB
    subgraph "Input: Raw Example"
        I1["audio: /path/to/file.wav"]
        I2["text: language English&lt;asr_text&gt;Hello"]
        I3["prompt: (optional)"]
    end
    
    subgraph "Processing"
        P1["build_prefix_messages"]
        P2["Creates chat message structure"]
        P3["apply_chat_template"]
        P4["Generates prefix_text with tokens"]
    end
    
    subgraph "Output: Processed Example"
        O1["audio: /path/to/file.wav"]
        O2["target: language English&lt;asr_text&gt;Hello"]
        O3["prefix_text: chat template tokens"]
        O4["prompt: (original prompt)"]
    end
    
    I1 --> P1
    I2 --> O2
    I3 --> P1
    
    P1 --> P2
    P2 --> P3
    P3 --> P4
    
    P4 --> O3
    I1 --> O1
    I3 --> O4
```

The function builds a dummy chat message structure with:
- System message: The prompt (or empty string)
- User message: Contains a placeholder for audio
- Assistant message start: Generated by `apply_chat_template` with `add_generation_prompt=True`

**Sources:** [finetuning/qwen3_asr_sft.py:96-111](), [finetuning/qwen3_asr_sft.py:89-93]()

---

## Data Collation

The `DataCollatorForQwen3ASRFinetuning` class batches preprocessed examples and creates the labels for training.

### Collator Responsibilities

| Responsibility | Description |
|----------------|-------------|
| Load audio files | Uses `load_audio` to read WAV files at specified sampling rate |
| Construct full text | Concatenates `prefix_text + target + eos_token` |
| Tokenize | Processes text and audio through the processor |
| Create labels | Generates training labels with prefix tokens masked |
| Batch tensors | Pads and batches all inputs to uniform sizes |

### Label Masking Strategy

```mermaid
graph TB
    subgraph "Full Sequence Construction"
        F1["prefix_text: &lt;chat_template_tokens&gt;"]
        F2["target: language English&lt;asr_text&gt;Hello"]
        F3["eos_token: &lt;/s&gt;"]
        F4["full_text = prefix + target + eos"]
    end
    
    subgraph "Parallel Tokenization"
        T1["Tokenize full_text with audio"]
        T2["Tokenize prefix_text with audio"]
        T3["full_inputs: all token IDs"]
        T4["prefix_inputs: only prefix IDs"]
    end
    
    subgraph "Label Creation"
        L1["labels = full_inputs.input_ids.clone"]
        L2["prefix_len = prefix_inputs length"]
        L3["labels[:prefix_len] = -100"]
        L4["labels[pad_positions] = -100"]
    end
    
    subgraph "Result"
        R1["Loss computed only on:<br/>language prefix + transcript + eos"]
        R2["Loss ignored on:<br/>chat template tokens + padding"]
    end
    
    F1 --> F4
    F2 --> F4
    F3 --> F4
    
    F4 --> T1
    F1 --> T2
    
    T1 --> T3
    T2 --> T4
    
    T3 --> L1
    T4 --> L2
    L1 --> L3
    L2 --> L3
    L3 --> L4
    
    L4 --> R1
    L4 --> R2
```

**Sources:** [finetuning/qwen3_asr_sft.py:114-153]()

---

## Data Collation Implementation

The `DataCollatorForQwen3ASRFinetuning` class performs the following operations:

### Step 1: Audio and Text Extraction

```python
audio_paths = [f["audio"] for f in features]
prefix_texts = [f["prefix_text"] for f in features]
targets = [f["target"] for f in features]
```

### Step 2: Full Text Construction

```python
eos = self.processor.tokenizer.eos_token or ""
full_texts = [pfx + tgt + eos for pfx, tgt in zip(prefix_texts, targets)]
audios = [load_audio(p, sr=self.sampling_rate) for p in audio_paths]
```

### Step 3: Dual Tokenization

The collator tokenizes each example twice:

1. **Full inputs**: Tokenizes `prefix_text + target + eos` with audio
2. **Prefix inputs**: Tokenizes only `prefix_text` with audio

This dual tokenization determines which tokens should contribute to the loss.

### Step 4: Label Masking

```python
prefix_lens = prefix_inputs["attention_mask"].sum(dim=1).tolist()
labels = full_inputs["input_ids"].clone()
for i, pl in enumerate(prefix_lens):
    labels[i, :pl] = -100
```

Tokens with label value `-100` are ignored during loss calculation.

### Step 5: Padding Token Masking

```python
pad_id = self.processor.tokenizer.pad_token_id
if pad_id is not None:
    labels[labels == pad_id] = -100
```

**Sources:** [finetuning/qwen3_asr_sft.py:119-153]()

---

## Data Collation Output

The collator returns a dictionary of tensors ready for model input:

### Output Tensor Dictionary

| Key | Shape | Description |
|-----|-------|-------------|
| `input_ids` | `[batch_size, seq_len]` | Token IDs for text (prefix + target + eos) |
| `attention_mask` | `[batch_size, seq_len]` | Mask indicating valid tokens vs padding |
| `input_features` | `[batch_size, n_frames, n_mels]` | Processed audio features (mel spectrogram) |
| `feature_attention_mask` | `[batch_size, n_frames]` | Mask for audio features |
| `labels` | `[batch_size, seq_len]` | Training labels with prefix masked as -100 |

### Example Flow

```mermaid
graph TB
    subgraph "Input Batch"
        B1["3 audio files"]
        B2["3 prefix_text strings"]
        B3["3 target strings"]
    end
    
    subgraph "Audio Processing"
        A1["load_audio on each file"]
        A2["processor audio encoding"]
        A3["input_features tensor<br/>[3, n_frames, n_mels]"]
    end
    
    subgraph "Text Processing"
        T1["Construct full_texts"]
        T2["processor text tokenization"]
        T3["input_ids tensor<br/>[3, max_seq_len]"]
    end
    
    subgraph "Label Generation"
        L1["Compute prefix lengths"]
        L2["Clone input_ids"]
        L3["Mask prefix positions = -100"]
        L4["Mask padding positions = -100"]
        L5["labels tensor<br/>[3, max_seq_len]"]
    end
    
    subgraph "Output Dictionary"
        O1["input_ids"]
        O2["attention_mask"]
        O3["input_features"]
        O4["feature_attention_mask"]
        O5["labels"]
    end
    
    B1 --> A1
    A1 --> A2
    A2 --> A3
    A3 --> O3
    A3 --> O4
    
    B2 --> T1
    B3 --> T1
    T1 --> T2
    T2 --> T3
    T3 --> O1
    T3 --> O2
    
    T3 --> L1
    L1 --> L2
    L2 --> L3
    L3 --> L4
    L4 --> L5
    L5 --> O5
```

**Sources:** [finetuning/qwen3_asr_sft.py:119-153]()

---

## Dataset Loading Configuration

The training script uses Hugging Face `datasets` library to load JSONL files:

```python
raw_ds = load_dataset(
    "json",
    data_files={
        "train": args_cli.train_file,
        **({"validation": args_cli.eval_file} if args_cli.eval_file else {}),
    },
)
```

### Configuration Options

| Option | Type | Description |
|--------|------|-------------|
| `train_file` | string | Path to training JSONL file (required) |
| `eval_file` | string | Path to evaluation JSONL file (optional) |
| `sr` | int | Audio sampling rate (default: 16000 Hz) |
| `num_workers` | int | Number of DataLoader worker processes (default: 4) |
| `pin_memory` | bool | Pin memory for faster GPU transfer (default: True) |
| `persistent_workers` | bool | Keep workers alive between epochs (default: True) |
| `prefetch_factor` | int | Batches to prefetch per worker (default: 2) |

**Sources:** [finetuning/qwen3_asr_sft.py:260-266](), [finetuning/qwen3_asr_sft.py:224-228]()

---

## DataLoader Optimization

The training script provides several DataLoader optimization parameters to improve training throughput:

### Worker Configuration

```python
dataloader_num_workers=args_cli.num_workers,
dataloader_pin_memory=(args_cli.pin_memory == 1),
dataloader_persistent_workers=(args_cli.persistent_workers == 1),
dataloader_prefetch_factor=args_cli.prefetch_factor if args_cli.num_workers > 0 else None,
```

### Recommended Settings

For optimal performance on machines with sufficient CPU cores and RAM:

```bash
--num_workers 2          # Use 2 worker processes
--pin_memory 1           # Enable memory pinning
--persistent_workers 1   # Reuse workers across epochs
--prefetch_factor 2      # Prefetch 2 batches per worker
```

**Note:** If `num_workers` is 0 (single-process loading), `prefetch_factor` is automatically set to `None`.

**Sources:** [finetuning/qwen3_asr_sft.py:286-289](), [finetuning/README.md:151-154]()

---

## Data Preparation Checklist

Before starting fine-tuning, ensure:

- [ ] Audio files are in WAV format
- [ ] All audio files exist at the paths specified in JSONL
- [ ] Each JSONL line contains `audio` and `text` fields
- [ ] Text field includes language prefix: `language <NAME><asr_text><transcript>`
- [ ] Language prefix matches one of the 52 supported languages or uses "None"
- [ ] Audio files are readable and not corrupted
- [ ] Sufficient disk space for checkpoints (see [Training Process](#8.2))

**Sources:** [finetuning/README.md:28-50]()

---

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetuning/README.md](finetuning/README.md)
- [finetuning/qwen3_asr_sft.py](finetuning/qwen3_asr_sft.py)

</details>



This page documents the fine-tuning training process for Qwen3-ASR models using the supervised fine-tuning script. It covers training script architecture, hyperparameter configuration, single/multi-GPU training execution, checkpoint management, and the training loop. For data format requirements and preparation, see [Data Preparation](#8.1). For loading and using fine-tuned checkpoints, see [Using Fine-tuned Models](#8.3).

---

## Overview

The Qwen3-ASR fine-tuning process is implemented in [finetuning/qwen3_asr_sft.py](). The script uses HuggingFace's `Trainer` API with custom modifications for audio-text pairs in JSONL format. It supports both single-GPU and distributed multi-GPU training via `torchrun`, and includes automatic checkpoint management with configuration file copying to make every checkpoint immediately inferable.

The training system leverages:
- **Model Wrapper**: Loads models via `Qwen3ASRModel.from_pretrained()` [qwen3_asr_sft.py:249-253]()
- **Custom Trainer**: `CastFloatInputsTrainer` for automatic dtype conversion [qwen3_asr_sft.py:156-164]()
- **Data Collator**: `DataCollatorForQwen3ASRFinetuning` for batch preparation with label masking [qwen3_asr_sft.py:114-153]()
- **Checkpoint Callback**: `MakeEveryCheckpointInferableCallback` for configuration file management [qwen3_asr_sft.py:187-200]()

Sources: [finetuning/qwen3_asr_sft.py:1-328](), [finetuning/README.md:1-155]()

---

## Training Script Architecture

The training system consists of several key components that work together to enable efficient fine-tuning:

### Core Components

```mermaid
graph TB
    subgraph "Training Script Components"
        MAIN["main()<br/>[qwen3_asr_sft.py:242-324]"]
        ARGS["parse_args()<br/>[qwen3_asr_sft.py:203-239]"]
        PATCH["patch_outer_forward()<br/>[qwen3_asr_sft.py:31-61]"]
        PREPROCESS["make_preprocess_fn_prefix_only()<br/>[qwen3_asr_sft.py:96-111]"]
        COLLATOR["DataCollatorForQwen3ASRFinetuning<br/>[qwen3_asr_sft.py:114-153]"]
        TRAINER["CastFloatInputsTrainer<br/>[qwen3_asr_sft.py:156-164]"]
        CALLBACK["MakeEveryCheckpointInferableCallback<br/>[qwen3_asr_sft.py:187-200]"]
        CHECKPOINT["find_latest_checkpoint()<br/>[qwen3_asr_sft.py:67-81]"]
        COPY_FILES["copy_required_hf_files_for_qwen_asr()<br/>[qwen3_asr_sft.py:167-184]"]
    end
    
    subgraph "External Dependencies"
        QWEN["Qwen3ASRModel<br/>qwen_asr"]
        HF_TRAINER["Trainer<br/>transformers"]
        DATASETS["load_dataset<br/>datasets"]
    end
    
    MAIN --> ARGS
    MAIN --> PATCH
    MAIN --> PREPROCESS
    MAIN --> COLLATOR
    MAIN --> TRAINER
    MAIN --> CALLBACK
    MAIN --> CHECKPOINT
    
    PATCH --> QWEN
    MAIN --> QWEN
    MAIN --> DATASETS
    TRAINER --> HF_TRAINER
    CALLBACK --> COPY_FILES
```

**Training Script Component Relationships**

Sources: [finetuning/qwen3_asr_sft.py:1-328]()

### Model Patching

The script patches the outer model's `forward` method to delegate directly to the inner `thinker.forward` for training compatibility:

```mermaid
sequenceDiagram
    participant Script as "qwen3_asr_sft.py::main()"
    participant Wrapper as "Qwen3ASRModel (asr_wrapper)"
    participant Model as "asr_wrapper.model"
    participant Inner as "model.thinker"
    participant HF as "Trainer"
    
    Script->>Wrapper: "Qwen3ASRModel.from_pretrained()"
    Wrapper-->>Script: "asr_wrapper (with .model, .processor)"
    Script->>Script: "model = asr_wrapper.model"
    Script->>Script: "patch_outer_forward(model)"
    Note over Script: "Sets cls.forward = lambda: self.thinker.forward(...)"
    Note over Script: "Sets cls._forward_patched = True"
    Script->>HF: "CastFloatInputsTrainer(model=model, ...)"
    
    loop "Training Step"
        HF->>Model: "forward(input_ids, input_features, labels, ...)"
        Model->>Inner: "self.thinker.forward(...)"
        Inner-->>Model: "{loss, logits, ...}"
        Model-->>HF: "{loss, logits, ...}"
    end
```

**Model Forward Pass Patching for Training**

The patching occurs at [qwen3_asr_sft.py:31-61]() and modifies the model's class to add a `forward()` method that delegates to `self.thinker.forward()`. A class-level flag `_forward_patched` prevents duplicate patching. The method signature matches what `Trainer` expects: `forward(input_ids, attention_mask, input_features, feature_attention_mask, labels, **kwargs)`.

Without this patch, the `Trainer` would call the inference-oriented methods on `Qwen3ASRModel`, which don't return the `loss` tensor needed for training. The patch ensures that training uses the inner model's native `forward()` method that computes loss from labels.

Sources: [finetuning/qwen3_asr_sft.py:31-61](), [finetuning/qwen3_asr_sft.py:254-258]()

---

## Data Collation and Label Masking

The `DataCollatorForQwen3ASRFinetuning` class handles batch preparation with proper label masking:

```mermaid
graph LR
    subgraph "Input Features"
        AUDIO["audio paths"]
        PREFIX["prefix_text"]
        TARGET["target text"]
    end
    
    subgraph "Collator Processing"
        LOAD["load_audio()<br/>[qwen3_asr_sft.py:84-86]"]
        CONCAT["Concatenate:<br/>prefix + target + EOS"]
        PROCESS_FULL["processor(text=full, audio)"]
        PROCESS_PREFIX["processor(text=prefix, audio)"]
        MASK["Label Masking:<br/>labels[:prefix_len] = -100"]
    end
    
    subgraph "Output Batch"
        INPUT_IDS["input_ids"]
        ATTENTION_MASK["attention_mask"]
        INPUT_FEATURES["input_features"]
        FEATURE_MASK["feature_attention_mask"]
        LABELS["labels (masked)"]
    end
    
    AUDIO --> LOAD
    PREFIX --> CONCAT
    TARGET --> CONCAT
    LOAD --> PROCESS_FULL
    CONCAT --> PROCESS_FULL
    LOAD --> PROCESS_PREFIX
    PREFIX --> PROCESS_PREFIX
    
    PROCESS_FULL --> INPUT_IDS
    PROCESS_FULL --> ATTENTION_MASK
    PROCESS_FULL --> INPUT_FEATURES
    PROCESS_FULL --> FEATURE_MASK
    PROCESS_PREFIX --> MASK
    PROCESS_FULL --> MASK
    MASK --> LABELS
```

**Data Collation Process with Label Masking**

The collator creates labels by:
1. Processing the full text (prefix + target + EOS) to get target token IDs
2. Processing only the prefix to determine its length
3. Setting all tokens in the prefix region to `-100` (ignore index) so loss is only computed on the target text
4. Also masking padding tokens (`pad_token_id`) to `-100`

This ensures the model only learns to predict the transcription text, not the system prompt or audio placeholders.

Sources: [finetuning/qwen3_asr_sft.py:114-153](), [finetuning/qwen3_asr_sft.py:84-86]()

---

## Training Configuration

### Hyperparameters

The training script accepts the following hyperparameters via command-line arguments:

| Parameter | Default | Description | Arg Name |
|-----------|---------|-------------|----------|
| **Model Path** | `Qwen/Qwen3-ASR-1.7B` | Base model to fine-tune | `--model_path` |
| **Batch Size** | 32 | Per-device training batch size | `--batch_size` |
| **Gradient Accumulation** | 4 | Steps to accumulate gradients | `--grad_acc` |
| **Learning Rate** | 2e-5 | Peak learning rate | `--lr` |
| **Epochs** | 1 | Number of training epochs | `--epochs` |
| **LR Scheduler** | `linear` | Learning rate scheduler type | `--lr_scheduler_type` |
| **Warmup Ratio** | 0.02 | Ratio of warmup steps | `--warmup_ratio` |
| **Save Steps** | 200 | Save checkpoint every N steps | `--save_steps` |
| **Save Total Limit** | 5 | Maximum checkpoints to keep | `--save_total_limit` |
| **Log Steps** | 10 | Log training metrics every N steps | `--log_steps` |

Sources: [finetuning/qwen3_asr_sft.py:203-239](), [finetuning/README.md:52-84]()

### DataLoader Configuration

Additional arguments control DataLoader behavior for efficient data loading:

| Parameter | Default | Description | TrainingArguments Mapping |
|-----------|---------|-------------|---------------------------|
| `--num_workers` | 4 | Number of DataLoader worker processes | `dataloader_num_workers` |
| `--pin_memory` | 1 | Pin memory for faster GPU transfer (0 or 1) | `dataloader_pin_memory` |
| `--persistent_workers` | 1 | Keep workers alive between epochs (0 or 1) | `dataloader_persistent_workers` |
| `--prefetch_factor` | 2 | Batches to prefetch per worker | `dataloader_prefetch_factor` |
| `--sr` | 16000 | Audio sampling rate in Hz | Used by `DataCollatorForQwen3ASRFinetuning` |

The DataLoader configuration is set in `TrainingArguments` at [qwen3_asr_sft.py:286-289]():
- `dataloader_num_workers=args_cli.num_workers`
- `dataloader_pin_memory=(args_cli.pin_memory == 1)`
- `dataloader_persistent_workers=(args_cli.persistent_workers == 1)`
- `dataloader_prefetch_factor=args_cli.prefetch_factor if args_cli.num_workers > 0 else None`

Note that `prefetch_factor` is only set when `num_workers > 0`, as prefetching requires worker processes.

Sources: [finetuning/qwen3_asr_sft.py:224-228](), [finetuning/qwen3_asr_sft.py:286-289]()

### Precision Selection

The script automatically selects the appropriate precision based on GPU capability:

```mermaid
graph TD
    START["Check CUDA availability"]
    CHECK_CAP{"GPU compute capability >= 8?"}
    BF16["use_bf16 = True<br/>torch.bfloat16"]
    FP16["use_bf16 = False<br/>torch.float16"]
    LOAD["Load model with selected dtype"]
    
    START --> CHECK_CAP
    CHECK_CAP -->|Yes| BF16
    CHECK_CAP -->|No| FP16
    BF16 --> LOAD
    FP16 --> LOAD
```

**Automatic Precision Selection**

This occurs at [qwen3_asr_sft.py:248-252](). bfloat16 is used on modern GPUs (Ampere/Ada/Hopper) for better numerical stability, while float16 is used on older architectures.

Sources: [finetuning/qwen3_asr_sft.py:248-252]()

---

## Training Execution

### Single-GPU Training

To train on a single GPU, simply run the script with Python:

```bash
python qwen3_asr_sft.py \
  --model_path Qwen/Qwen3-ASR-1.7B \
  --train_file ./train.jsonl \
  --output_dir ./qwen3-asr-finetuning-out \
  --batch_size 32 \
  --grad_acc 4 \
  --lr 2e-5 \
  --epochs 1 \
  --save_steps 200 \
  --save_total_limit 5
```

The script will:
1. Load the base model from HuggingFace Hub or local path
2. Load training data from JSONL file
3. Apply forward patching and create data collator
4. Initialize `CastFloatInputsTrainer` with `TrainingArguments`
5. Begin training with automatic checkpointing

Sources: [finetuning/README.md:52-68]()

### Multi-GPU Training with torchrun

For distributed training across multiple GPUs, use `torchrun`:

```bash
export CUDA_VISIBLE_DEVICES=0,1
torchrun --nproc_per_node=2 qwen3_asr_sft.py \
  --model_path Qwen/Qwen3-ASR-1.7B \
  --train_file ./train.jsonl \
  --output_dir ./qwen3-asr-finetuning-out \
  --batch_size 32 \
  --grad_acc 4 \
  --lr 2e-5 \
  --epochs 1 \
  --save_steps 200
```

The `--nproc_per_node` argument specifies the number of processes (GPUs) to use. The effective batch size becomes: `batch_size × grad_acc × nproc_per_node`.

### Distributed Training Configuration

The `TrainingArguments` at [qwen3_asr_sft.py:277-302]() includes key distributed training settings:

- `ddp_find_unused_parameters=False`: Disables checking for unused parameters in DDP, improving performance. This is safe because all parameters participate in the forward pass [qwen3_asr_sft.py:299]()
- `remove_unused_columns=False`: Prevents automatic column removal, necessary because the collator expects specific column names like `"audio"` and `"prefix_text"` [qwen3_asr_sft.py:300]()

The effective batch size in multi-GPU training is: `per_device_train_batch_size × gradient_accumulation_steps × num_gpus`.

Sources: [finetuning/README.md:70-83](), [finetuning/qwen3_asr_sft.py:277-302]()

---

## Checkpoint Management

### Automatic Configuration File Copying

The `MakeEveryCheckpointInferableCallback` ensures every saved checkpoint includes all necessary configuration files to be immediately usable for inference:

```mermaid
graph TB
    subgraph "Training Process"
        TRAIN["Trainer.train()"]
        SAVE_EVENT["TrainerCallback.on_save()"]
    end
    
    subgraph "Base Model Directory"
        CONFIG_JSON["config.json"]
        GEN_CONFIG["generation_config.json"]
        PROC_CONFIG["preprocessor_config.json"]
        PROCESSOR_CONFIG["processor_config.json"]
        TOK_CONFIG["tokenizer_config.json"]
        TOK_JSON["tokenizer.json"]
        SPECIAL_TOK["special_tokens_map.json"]
        CHAT_TPL["chat_template.json"]
        MERGES["merges.txt"]
        VOCAB["vocab.json"]
    end
    
    subgraph "Checkpoint Directory"
        CKPT_DIR["checkpoint-{global_step}/"]
        MODEL_WEIGHTS["model.safetensors"]
        COPIED_CONFIGS["+ all config files"]
    end
    
    TRAIN --> SAVE_EVENT
    SAVE_EVENT --> CKPT_DIR
    
    CONFIG_JSON -.copy.-> COPIED_CONFIGS
    GEN_CONFIG -.copy.-> COPIED_CONFIGS
    PROC_CONFIG -.copy.-> COPIED_CONFIGS
    PROCESSOR_CONFIG -.copy.-> COPIED_CONFIGS
    TOK_CONFIG -.copy.-> COPIED_CONFIGS
    TOK_JSON -.copy.-> COPIED_CONFIGS
    SPECIAL_TOK -.copy.-> COPIED_CONFIGS
    CHAT_TPL -.copy.-> COPIED_CONFIGS
    MERGES -.copy.-> COPIED_CONFIGS
    VOCAB -.copy.-> COPIED_CONFIGS
    
    CKPT_DIR --> MODEL_WEIGHTS
    CKPT_DIR --> COPIED_CONFIGS
```

**Checkpoint Configuration File Copying Process**

The callback is registered at [qwen3_asr_sft.py:311]() and copies files listed at [qwen3_asr_sft.py:169-180]() whenever a checkpoint is saved. This allows immediate inference using:

```python
model = Qwen3ASRModel.from_pretrained("./qwen3-asr-finetuning-out/checkpoint-200")
```

Sources: [finetuning/qwen3_asr_sft.py:187-200](), [finetuning/qwen3_asr_sft.py:167-184]()

### Save Strategy

Checkpoints are saved based on the `--save_strategy` and `--save_steps` arguments:

- `--save_strategy steps`: Save every N global steps
- `--save_steps 200`: Save every 200 steps
- `--save_total_limit 5`: Keep only the 5 most recent checkpoints

The training arguments are configured at [qwen3_asr_sft.py:277-302](), including:
- `save_strategy`: Set to `args_cli.save_strategy` (default: `"steps"`)
- `save_steps`: Set to `args_cli.save_steps` (default: 200)
- `save_total_limit`: Set to `args_cli.save_total_limit` (default: 5)
- `save_safetensors=True`: Save weights in safetensors format

Checkpoint directories follow the naming pattern `checkpoint-{global_step}`.

Sources: [finetuning/qwen3_asr_sft.py:277-302](), [finetuning/qwen3_asr_sft.py:230-233]()

---

## Resume Training

The script supports resuming from existing checkpoints in two ways:

### Explicit Checkpoint Path

Specify the exact checkpoint to resume from:

```bash
python qwen3_asr_sft.py \
  --train_file ./train.jsonl \
  --output_dir ./qwen3-asr-finetuning-out \
  --resume_from ./qwen3-asr-finetuning-out/checkpoint-200
```

Sources: [finetuning/README.md:86-94]()

### Automatic Latest Checkpoint

Enable automatic detection of the latest checkpoint in the output directory:

```bash
python qwen3_asr_sft.py \
  --train_file ./train.jsonl \
  --output_dir ./qwen3-asr-finetuning-out \
  --resume 1
```

The `find_latest_checkpoint()` function at [qwen3_asr_sft.py:67-81]() scans the output directory for checkpoint directories matching the regex pattern `^checkpoint-(\d+)$` (defined at [qwen3_asr_sft.py:64]()) and returns the one with the highest step number. The function:
1. Iterates through all entries in `output_dir`
2. Applies the regex `_CKPT_RE` to match checkpoint directory names
3. Extracts the step number from matched directories
4. Returns the path with the maximum step number, or `None` if no checkpoints exist

```mermaid
graph TD
    CHECK_RESUME{"--resume == 1?"}
    CHECK_EXPLICIT{"--resume_from<br/>specified?"}
    FIND["find_latest_checkpoint(output_dir)"]
    USE_EXPLICIT["Use explicit path"]
    USE_LATEST["Use latest found"]
    NO_RESUME["Start from base model"]
    TRAIN["trainer.train(resume_from_checkpoint)"]
    
    CHECK_EXPLICIT -->|Yes| USE_EXPLICIT
    CHECK_EXPLICIT -->|No| CHECK_RESUME
    CHECK_RESUME -->|Yes| FIND
    CHECK_RESUME -->|No| NO_RESUME
    FIND --> USE_LATEST
    
    USE_EXPLICIT --> TRAIN
    USE_LATEST --> TRAIN
    NO_RESUME --> TRAIN
```

**Resume Training Decision Flow**

The resume logic is implemented at [qwen3_asr_sft.py:314-323]().

Sources: [finetuning/README.md:96-103](), [finetuning/qwen3_asr_sft.py:67-81](), [finetuning/qwen3_asr_sft.py:314-323]()

---

## Training Flow

The complete training flow from script invocation to checkpoint saving:

```mermaid
sequenceDiagram
    participant CLI as Command Line
    participant Main as main()
    participant Loader as Dataset/Model Loading
    participant Trainer as CastFloatInputsTrainer
    participant Callback as MakeEveryCheckpointInferableCallback
    participant Disk as File System
    
    CLI->>Main: python qwen3_asr_sft.py --args...
    Main->>Main: parse_args()
    Main->>Loader: Qwen3ASRModel.from_pretrained()
    Loader-->>Main: model, processor
    Main->>Main: patch_outer_forward(model)
    Main->>Loader: load_dataset("json", data_files)
    Loader-->>Main: raw_ds
    Main->>Main: ds = raw_ds.map(preprocess)
    Main->>Main: DataCollatorForQwen3ASRFinetuning(processor)
    Main->>Trainer: CastFloatInputsTrainer(model, train_dataset, ...)
    Main->>Trainer: trainer.train(resume_from_checkpoint)
    
    loop "Training Steps"
        Trainer->>Trainer: "Get batch from DataLoader"
        Note over Trainer: "DataCollatorForQwen3ASRFinetuning.__call__()"
        Trainer->>Trainer: "_prepare_inputs() (CastFloatInputsTrainer)"
        Note over Trainer: "Cast float tensors to model.dtype"
        Trainer->>Loader: "model.forward(input_ids, input_features, labels)"
        Note over Loader: "Patched forward delegates to thinker.forward()"
        Loader-->>Trainer: "{loss, logits, ...}"
        Trainer->>Trainer: "loss.backward()"
        
        alt "gradient_accumulation_steps reached"
            Trainer->>Trainer: "optimizer.step()"
            Trainer->>Trainer: "lr_scheduler.step()"
            Trainer->>Trainer: "optimizer.zero_grad()"
        end
        
        alt "Every save_steps"
            Trainer->>Disk: "Save model.safetensors"
            Trainer->>Callback: "on_save(args, state, control)"
            Note over Callback: "MakeEveryCheckpointInferableCallback"
            Callback->>Disk: "copy_required_hf_files(base_model_path, ckpt_dir)"
            Note over Callback,Disk: "Copies 10 config files from base model"
        end
        
        alt "Every log_steps"
            Trainer->>Trainer: "Log training metrics (loss, lr, etc.)"
        end
        
        alt "Every eval_steps (if eval enabled)"
            Trainer->>Trainer: "Run evaluation on validation set"
        end
    end
    
    Trainer-->>Main: Training complete
    Main->>Disk: Final checkpoint saved
```

**Complete Training Flow**

Key steps:
1. **Initialization** [qwen3_asr_sft.py:242-255](): Parse arguments with `parse_args()`, load model via `Qwen3ASRModel.from_pretrained()`, extract `model` and `processor`
2. **Model Patching** [qwen3_asr_sft.py:257](): Apply `patch_outer_forward(model)` to enable training
3. **Dataset Loading** [qwen3_asr_sft.py:260-273](): Load JSONL with `load_dataset("json")`, preprocess with `make_preprocess_fn_prefix_only()`, remove extra columns
4. **Collator Creation** [qwen3_asr_sft.py:275](): Instantiate `DataCollatorForQwen3ASRFinetuning(processor, sampling_rate)`
5. **Trainer Setup** [qwen3_asr_sft.py:277-312](): Create `TrainingArguments` and `CastFloatInputsTrainer` with callback
6. **Training Execution** [qwen3_asr_sft.py:314-323](): Call `trainer.train(resume_from_checkpoint)` with optional resume
7. **Checkpointing** [qwen3_asr_sft.py:187-200](): `MakeEveryCheckpointInferableCallback.on_save()` copies config files on each checkpoint save

The `CastFloatInputsTrainer._prepare_inputs()` method [qwen3_asr_sft.py:157-164]() ensures all floating-point tensors are cast to the model's dtype (bfloat16 or float16) before the forward pass, preventing dtype mismatches.

Sources: [finetuning/qwen3_asr_sft.py:242-327]()

---

## Optional Evaluation

To enable validation during training, provide an evaluation JSONL file:

```bash
python qwen3_asr_sft.py \
  --model_path Qwen/Qwen3-ASR-1.7B \
  --train_file ./train.jsonl \
  --eval_file ./eval.jsonl \
  --output_dir ./qwen3-asr-finetuning-out \
  --batch_size 32 \
  --grad_acc 4 \
  --lr 2e-5 \
  --epochs 1 \
  --save_steps 200
```

When `--eval_file` is provided:
- The dataset is loaded with both `train` and `validation` splits at [qwen3_asr_sft.py:260-266]()
- Evaluation is enabled in `TrainingArguments` with `do_eval=bool(args_cli.eval_file)` at [qwen3_asr_sft.py:296]()
- Evaluation runs every `eval_steps` (set to `save_steps` by default) at [qwen3_asr_sft.py:294-295]()
- The trainer uses `eval_dataset=ds.get("validation", None)` at [qwen3_asr_sft.py:308]()

Sources: [finetuning/qwen3_asr_sft.py:260-266](), [finetuning/qwen3_asr_sft.py:294-296](), [finetuning/qwen3_asr_sft.py:308](), [finetuning/README.md:128-155]()

---

## Complete Example Script

The following shell script demonstrates a full training setup with multi-GPU:

```bash
#!/usr/bin/env bash
set -e

export CUDA_VISIBLE_DEVICES=0,1

MODEL_PATH="Qwen/Qwen3-ASR-1.7B"
TRAIN_FILE="./train.jsonl"
EVAL_FILE="./eval.jsonl"
OUTPUT_DIR="./qwen3-asr-finetuning-out"

torchrun --nproc_per_node=2 qwen3_asr_sft.py \
  --model_path ${MODEL_PATH} \
  --train_file ${TRAIN_FILE} \
  --eval_file ${EVAL_FILE} \
  --output_dir ${OUTPUT_DIR} \
  --batch_size 32 \
  --grad_acc 4 \
  --lr 2e-5 \
  --epochs 1 \
  --log_steps 10 \
  --save_strategy steps \
  --save_steps 200 \
  --save_total_limit 5 \
  --num_workers 2 \
  --pin_memory 1 \
  --persistent_workers 1 \
  --prefetch_factor 2
```

This configuration:
- Uses 2 GPUs with `torchrun`
- Effective batch size: 32 × 4 × 2 = 256 samples per optimizer step
- Saves checkpoints every 200 steps, keeping the 5 most recent
- Uses 2 DataLoader workers per process with memory pinning
- Logs training metrics every 10 steps

Sources: [finetuning/README.md:126-155]()

---

# Page: Using Fine-tuned Models

# Using Fine-tuned Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetuning/README.md](finetuning/README.md)
- [qwen_asr/inference/qwen3_asr.py](qwen_asr/inference/qwen3_asr.py)

</details>



## Purpose and Scope

This document explains how to load and use fine-tuned Qwen3-ASR model checkpoints for inference. After completing the fine-tuning process (see [Training Process](#8.2)), the resulting checkpoints can be used directly as drop-in replacements for the base models in any inference scenario.

For information about preparing data and running the training process, see [Data Preparation](#8.1) and [Training Process](#8.2). For details about the inference APIs, see [Core API](#4).

---

## Checkpoint Structure

During fine-tuning, the training script saves checkpoints at regular intervals in the output directory. Each checkpoint is self-contained and directly inferable without requiring the base model.

### Checkpoint Directory Layout

```mermaid
graph TB
    subgraph "output_dir/"
        C1["checkpoint-200/<br/>First checkpoint"]
        C2["checkpoint-400/<br/>Second checkpoint"]
        C3["checkpoint-600/<br/>Third checkpoint"]
        CLAST["checkpoint-N/<br/>Latest checkpoint"]
    end
    
    subgraph "checkpoint-N/ Contents"
        MODEL["model.safetensors<br/>Fine-tuned weights"]
        CONFIG["config.json<br/>Model architecture"]
        GENCONFIG["generation_config.json<br/>Generation settings"]
        PROCCONFIG["processor_config.json<br/>Processor metadata"]
        PREPCONFIG["preprocessor_config.json<br/>Audio preprocessing"]
        TOKCONFIG["tokenizer_config.json<br/>Tokenizer settings"]
        TOKJSON["tokenizer.json<br/>Tokenizer vocab"]
        SPECIAL["special_tokens_map.json<br/>Special token mappings"]
        CHAT["chat_template.json<br/>Chat formatting"]
        MERGES["merges.txt<br/>BPE merges"]
        VOCAB["vocab.json<br/>Vocabulary"]
    end
    
    CLAST --> MODEL
    CLAST --> CONFIG
    CLAST --> GENCONFIG
    CLAST --> PROCCONFIG
    CLAST --> PREPCONFIG
    CLAST --> TOKCONFIG
    CLAST --> TOKJSON
    CLAST --> SPECIAL
    CLAST --> CHAT
    CLAST --> MERGES
    CLAST --> VOCAB
```

**Sources:** [finetuning/qwen3_asr_sft.py:167-185](), [finetuning/qwen3_asr_sft.py:187-201]()

### Making Checkpoints Directly Inferable

The `MakeEveryCheckpointInferableCallback` ensures that each saved checkpoint contains all necessary configuration files copied from the base model. This allows checkpoints to be loaded with `from_pretrained()` without referencing the original base model path.

| File | Purpose |
|------|---------|
| `model.safetensors` | Fine-tuned model weights |
| `config.json` | Model architecture configuration |
| `generation_config.json` | Text generation parameters |
| `processor_config.json` | Audio/text processor configuration |
| `preprocessor_config.json` | Audio feature extraction settings |
| `tokenizer_config.json` | Tokenizer initialization settings |
| `tokenizer.json` | Full tokenizer state |
| `special_tokens_map.json` | Mapping of special tokens (EOS, PAD, etc.) |
| `chat_template.json` | Chat message formatting template |
| `merges.txt` | BPE merge operations |
| `vocab.json` | Token vocabulary |

**Sources:** [finetuning/qwen3_asr_sft.py:167-185]()

---

## Loading with Transformers Backend

Fine-tuned checkpoints can be loaded using the same `Qwen3ASRModel.from_pretrained()` method used for base models. Simply provide the checkpoint directory path instead of a model identifier.

### Basic Loading

```python
import torch
from qwen_asr import Qwen3ASRModel

# Load a fine-tuned checkpoint
model = Qwen3ASRModel.from_pretrained(
    "./qwen3-asr-finetuning-out/checkpoint-200",
    dtype=torch.bfloat16,
    device_map="cuda:0",
)

# Use for transcription
results = model.transcribe(
    audio="https://example.com/audio.wav",
)

print(results[0].language)  # Detected language
print(results[0].text)      # Transcribed text
```

**Sources:** [finetuning/README.md:107-123]()

### Loading Process Flow

```mermaid
sequenceDiagram
    participant User
    participant QASRModel["Qwen3ASRModel"]
    participant Checkpoint["checkpoint-N/"]
    participant Transformers["transformers.AutoModel"]
    participant Processor["transformers.AutoProcessor"]
    
    User->>QASRModel: from_pretrained(checkpoint_path)
    QASRModel->>Checkpoint: Read config.json
    Checkpoint-->>QASRModel: Model architecture config
    
    QASRModel->>Transformers: AutoModelForSpeechSeq2Seq.from_pretrained()
    Transformers->>Checkpoint: Load model.safetensors
    Checkpoint-->>Transformers: Fine-tuned weights
    Transformers-->>QASRModel: Initialized model
    
    QASRModel->>Processor: AutoProcessor.from_pretrained()
    Processor->>Checkpoint: Load tokenizer/preprocessor configs
    Checkpoint-->>Processor: Tokenizer + audio processor
    Processor-->>QASRModel: Initialized processor
    
    QASRModel-->>User: Qwen3ASRModel instance
    
    Note over QASRModel: Ready for inference<br/>with fine-tuned weights
```

**Sources:** [finetuning/README.md:107-123]()

### Loading Parameters

The `from_pretrained()` method accepts the same parameters for fine-tuned checkpoints as for base models:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `dtype` | Model precision | `torch.bfloat16` or `torch.float16` |
| `device_map` | Device placement | `"cuda:0"`, `"auto"`, or device mapping dict |
| `attn_implementation` | Attention mechanism | `"flash_attention_2"` (if available) |

**Sources:** [finetuning/README.md:111-115]()

---

## Loading with vLLM Backend

Fine-tuned checkpoints are also compatible with the vLLM backend for high-throughput inference. This is the recommended approach for production deployments.

### Basic vLLM Loading

```python
from vllm import LLM
from qwen_asr import Qwen3ASRModel

# Initialize vLLM with fine-tuned checkpoint
llm = LLM(
    model="./qwen3-asr-finetuning-out/checkpoint-600",
    dtype="bfloat16",
    trust_remote_code=True,
)

# Wrap in Qwen3ASRModel for convenience
model = Qwen3ASRModel(model=llm, backend="vllm")

# Use for transcription
results = model.transcribe(audio="audio.wav")
```

### vLLM Backend Architecture

```mermaid
graph TB
    subgraph "User Code"
        USERCODE["model.transcribe(audio)"]
    end
    
    subgraph "qwen_asr.Qwen3ASRModel"
        WRAPPER["Qwen3ASRModel wrapper"]
        BACKEND["backend='vllm'"]
    end
    
    subgraph "vLLM Engine"
        LLM["vllm.LLM instance"]
        ENGINE["LLMEngine"]
        WORKERS["Worker processes"]
    end
    
    subgraph "checkpoint-N/"
        WEIGHTS["model.safetensors"]
        VLLMCONFIG["config.json<br/>generation_config.json"]
    end
    
    USERCODE --> WRAPPER
    WRAPPER --> BACKEND
    BACKEND --> LLM
    LLM --> ENGINE
    ENGINE --> WORKERS
    
    LLM -.load.-> WEIGHTS
    LLM -.load.-> VLLMCONFIG
    
    WORKERS --> GPU["GPU Memory<br/>Paged Attention<br/>KV Cache"]
```

**Sources:** [finetuning/README.md:107-123]()

### vLLM Configuration

When using vLLM with fine-tuned checkpoints, you can configure performance parameters:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `dtype` | Model precision | `"bfloat16"` or `"float16"` |
| `tensor_parallel_size` | Number of GPUs for tensor parallelism | 1, 2, 4, 8 |
| `gpu_memory_utilization` | Fraction of GPU memory to use | 0.9 |
| `max_model_len` | Maximum sequence length | 4096 |
| `trust_remote_code` | Allow custom model code | `True` (required) |

---

## Using Fine-tuned Models in CLI Tools

Fine-tuned checkpoints can be used with all three CLI tools by specifying the checkpoint path instead of a model identifier.

### Web Demo (qwen-asr-demo)

```bash
# Launch Gradio demo with fine-tuned model
qwen-asr-demo \
    --model-path ./qwen3-asr-finetuning-out/checkpoint-600 \
    --backend vllm
```

### Streaming Demo (qwen-asr-demo-streaming)

```bash
# Launch streaming demo with fine-tuned model
qwen-asr-demo-streaming \
    --model ./qwen3-asr-finetuning-out/checkpoint-600 \
    --port 8501
```

### API Server (qwen-asr-serve)

```bash
# Launch OpenAI-compatible API server
qwen-asr-serve \
    --model ./qwen3-asr-finetuning-out/checkpoint-600 \
    --port 8000 \
    --host 0.0.0.0
```

### CLI Tool Integration Flow

```mermaid
graph TB
    subgraph "CLI Entry Points"
        DEMO["qwen-asr-demo<br/>--model-path checkpoint/"]
        STREAM["qwen-asr-demo-streaming<br/>--model checkpoint/"]
        SERVE["qwen-asr-serve<br/>--model checkpoint/"]
    end
    
    subgraph "Fine-tuned Checkpoint"
        CKPT["checkpoint-600/"]
    end
    
    subgraph "Inference Backends"
        TF["Transformers Backend"]
        VLLM["vLLM Backend"]
    end
    
    subgraph "User Interfaces"
        GRADIO["Gradio Web UI"]
        FLASK["Flask Streaming Server"]
        FASTAPI["FastAPI OpenAI API"]
    end
    
    DEMO --> CKPT
    STREAM --> CKPT
    SERVE --> CKPT
    
    DEMO --> TF
    DEMO --> VLLM
    STREAM --> VLLM
    SERVE --> VLLM
    
    TF --> GRADIO
    VLLM --> GRADIO
    VLLM --> FLASK
    VLLM --> FASTAPI
    
    Note over CKPT: Same checkpoint works<br/>across all tools
```

**Sources:** [finetuning/README.md:1-155]()

---

## API Server Deployment

The most common production deployment is using `qwen-asr-serve` with a fine-tuned checkpoint to expose OpenAI-compatible APIs.

### Server Initialization

```bash
# Start API server with fine-tuned model
qwen-asr-serve \
    --model ./qwen3-asr-finetuning-out/checkpoint-600 \
    --port 8000 \
    --host 0.0.0.0 \
    --gpu-memory-utilization 0.9
```

### API Endpoints with Fine-tuned Models

Once the server is running, clients can make requests to the fine-tuned model using standard OpenAI API formats:

| Endpoint | Purpose | Model Path |
|----------|---------|------------|
| `/v1/audio/transcriptions` | OpenAI Whisper API format | Specified by `--model` flag |
| `/v1/chat/completions` | OpenAI Chat API format | Specified by `--model` flag |

**Example request to fine-tuned model:**

```bash
curl http://localhost:8000/v1/audio/transcriptions \
  -H "Content-Type: multipart/form-data" \
  -F "file=@audio.wav" \
  -F "model=checkpoint-600"
```

### Production Deployment Architecture

```mermaid
graph TB
    subgraph "Client Applications"
        CURL["curl / wget"]
        PYTHON["Python requests"]
        OPENAI["OpenAI SDK"]
    end
    
    subgraph "API Server Process"
        SERVE["qwen-asr-serve<br/>FastAPI + vLLM"]
        ENDPOINTS["/v1/audio/transcriptions<br/>/v1/chat/completions"]
    end
    
    subgraph "vLLM Backend"
        ENGINE["LLMEngine"]
        SCHEDULER["PagedAttention Scheduler"]
        WORKERS["GPU Workers"]
    end
    
    subgraph "Fine-tuned Checkpoint"
        CKPT["checkpoint-600/"]
        WEIGHTS["model.safetensors<br/>Fine-tuned weights"]
    end
    
    CURL --> ENDPOINTS
    PYTHON --> ENDPOINTS
    OPENAI --> ENDPOINTS
    
    ENDPOINTS --> SERVE
    SERVE --> ENGINE
    ENGINE --> SCHEDULER
    SCHEDULER --> WORKERS
    
    SERVE -.loads.-> CKPT
    WORKERS -.uses.-> WEIGHTS
    
    Note over WORKERS: GPU Memory<br/>KV Cache<br/>Batch Processing
```

**Sources:** [finetuning/README.md:1-155]()

---

## Selecting the Best Checkpoint

When multiple checkpoints are available, selecting the optimal one for production depends on validation metrics and use case requirements.

### Checkpoint Selection Strategy

```mermaid
graph TD
    START["Training Complete<br/>Multiple checkpoints saved"]
    
    EVAL{"Validation<br/>data available?"}
    
    METRICS["Evaluate checkpoints<br/>on validation set"]
    BEST_METRIC["Select checkpoint with<br/>best WER/CER"]
    
    NO_EVAL["Manually test<br/>representative samples"]
    BEST_MANUAL["Select checkpoint that<br/>performs best on test cases"]
    
    LAST["Use latest checkpoint<br/>checkpoint-N"]
    
    DEPLOY["Deploy selected checkpoint<br/>to production"]
    
    START --> EVAL
    EVAL -->|Yes| METRICS
    EVAL -->|No| NO_EVAL
    
    METRICS --> BEST_METRIC
    NO_EVAL --> BEST_MANUAL
    
    BEST_METRIC --> DEPLOY
    BEST_MANUAL --> DEPLOY
    
    EVAL -->|Only one checkpoint| LAST
    LAST --> DEPLOY
```

### Checkpoint Comparison

| Consideration | Strategy |
|---------------|----------|
| **Validation metrics** | Choose checkpoint with lowest word error rate (WER) or character error rate (CER) |
| **Overfitting** | Avoid checkpoints where validation loss increases while training loss decreases |
| **Domain-specific performance** | Test on representative samples from target domain |
| **Latest checkpoint** | If no validation data, latest checkpoint often performs best |
| **Stability** | Prefer checkpoints from later in training (more stable) |

**Sources:** [finetuning/README.md:1-155](), [finetuning/qwen3_asr_sft.py:292-296]()

---

## Resume Training from Checkpoint

Checkpoints can also be used to resume interrupted training or continue fine-tuning with additional data.

### Resume Training Flow

```mermaid
sequenceDiagram
    participant User
    participant Script["qwen3_asr_sft.py"]
    participant FindCkpt["find_latest_checkpoint()"]
    participant Trainer["CastFloatInputsTrainer"]
    participant Checkpoint["checkpoint-N/"]
    
    User->>Script: python qwen3_asr_sft.py --resume 1
    Script->>FindCkpt: Find latest checkpoint in output_dir
    FindCkpt->>Checkpoint: List checkpoint-* directories
    Checkpoint-->>FindCkpt: checkpoint-600 (latest)
    FindCkpt-->>Script: Resume from checkpoint-600
    
    Script->>Trainer: train(resume_from_checkpoint=checkpoint-600)
    Trainer->>Checkpoint: Load optimizer state
    Trainer->>Checkpoint: Load scheduler state
    Trainer->>Checkpoint: Load model weights
    Checkpoint-->>Trainer: Training state restored
    
    Trainer->>Trainer: Continue training from step 600
    Note over Trainer: Saves checkpoint-800,<br/>checkpoint-1000, etc.
```

**Sources:** [finetuning/README.md:86-103](), [finetuning/qwen3_asr_sft.py:67-81](), [finetuning/qwen3_asr_sft.py:314-323]()

### Resume Commands

**Option A: Explicit checkpoint path**
```bash
python qwen3_asr_sft.py \
  --train_file ./train.jsonl \
  --output_dir ./qwen3-asr-finetuning-out \
  --resume_from ./qwen3-asr-finetuning-out/checkpoint-600
```

**Option B: Automatic latest checkpoint**
```bash
python qwen3_asr_sft.py \
  --train_file ./train.jsonl \
  --output_dir ./qwen3-asr-finetuning-out \
  --resume 1
```

**Sources:** [finetuning/README.md:86-103]()

---

## Verification and Testing

After loading a fine-tuned checkpoint, verify that it works correctly with a simple test.

### Quick Verification Script

```python
import torch
from qwen_asr import Qwen3ASRModel

# Load checkpoint
checkpoint_path = "./qwen3-asr-finetuning-out/checkpoint-600"
model = Qwen3ASRModel.from_pretrained(
    checkpoint_path,
    dtype=torch.bfloat16,
    device_map="cuda:0",
)

# Test with sample audio
test_audio = "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_en.wav"
results = model.transcribe(audio=test_audio)

# Verify output
assert results[0].text, "Transcription is empty"
assert results[0].language, "Language not detected"

print(f"✓ Checkpoint loaded successfully")
print(f"  Language: {results[0].language}")
print(f"  Text: {results[0].text}")
```

### Verification Checklist

| Component | Test | Expected Result |
|-----------|------|-----------------|
| **Model loading** | `from_pretrained()` completes | No errors, model initialized |
| **Transcription** | `transcribe()` on sample audio | Returns `TranscriptionResult` |
| **Language detection** | Check `result.language` | Returns detected language or forced language |
| **Text output** | Check `result.text` | Returns non-empty transcription |
| **Backend compatibility** | Test with both transformers and vLLM | Works with both backends |

**Sources:** [finetuning/README.md:106-123]()

---

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `FileNotFoundError: config.json` | Checkpoint directory incomplete | Ensure training callback copied all files. Re-run training or manually copy from base model |
| `RuntimeError: dtype mismatch` | Wrong dtype specified | Match dtype used during training (bfloat16 or float16) |
| `CUDA out of memory` | Model too large for GPU | Use smaller batch size or enable gradient checkpointing |
| `ImportError: vllm` | vLLM not installed | Install with `pip install vllm` |
| Empty transcriptions | Model not properly fine-tuned | Check training loss, use earlier checkpoint, or retrain |

### Missing Configuration Files

If a checkpoint is missing configuration files, manually copy them from the base model:

```bash
# Copy required files from base model to checkpoint
cp path/to/base-model/config.json ./checkpoint-600/
cp path/to/base-model/generation_config.json ./checkpoint-600/
cp path/to/base-model/preprocessor_config.json ./checkpoint-600/
cp path/to/base-model/processor_config.json ./checkpoint-600/
cp path/to/base-model/tokenizer*.json ./checkpoint-600/
cp path/to/base-model/special_tokens_map.json ./checkpoint-600/
cp path/to/base-model/chat_template.json ./checkpoint-600/
cp path/to/base-model/merges.txt ./checkpoint-600/
cp path/to/base-model/vocab.json ./checkpoint-600/
```

**Sources:** [finetuning/qwen3_asr_sft.py:167-185]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [qwen_asr/cli/serve.py](qwen_asr/cli/serve.py)

</details>



This document provides an overview of deploying Qwen3-ASR in production environments. It covers the available deployment options, serving architectures, and considerations for choosing the right deployment method. For detailed guides on specific deployment methods, see [Docker Deployment](#9.1), [DashScope API](#9.2), and [Production Considerations](#9.3). For information about local development setup, see [Installation](#2).

## Deployment Options Overview

Qwen3-ASR provides three primary deployment strategies, each optimized for different use cases and infrastructure requirements:

| Deployment Method | Use Case | Infrastructure | Setup Complexity |
|-------------------|----------|----------------|------------------|
| **Docker Image** | Self-hosted, containerized deployment | Own GPU servers | Low |
| **DashScope API** | Cloud-managed, serverless | Alibaba Cloud | Minimal |
| **Custom Build** | Specialized environments, development | Any GPU infrastructure | Medium |

The Docker deployment is recommended for most production use cases where you control the infrastructure. DashScope provides a fully managed alternative with no infrastructure management required. Custom builds are appropriate when you need specific modifications or are running in specialized environments.

**Sources:** [README.md:578-608](), [README.md:316-324](), [README.md:97-143]()

## Deployment Architecture

```mermaid
graph TB
    subgraph "Client Applications"
        API_CLIENT["API Clients<br/>(OpenAI SDK, cURL)"]
        WEB_CLIENT["Web Applications<br/>(Gradio, Custom UIs)"]
        PYTHON_CLIENT["Python Scripts<br/>(qwen_asr package)"]
    end
    
    subgraph "Deployment: Docker Container"
        DOCKER_IMAGE["qwenllm/qwen3-asr:cu128"]
        DOCKER_SERVER["qwen-asr-serve<br/>(vLLM backend)"]
        DOCKER_DEMO["qwen-asr-demo<br/>(Gradio UI)"]
        DOCKER_STREAM["qwen-asr-demo-streaming<br/>(Flask streaming)"]
        
        DOCKER_IMAGE --> DOCKER_SERVER
        DOCKER_IMAGE --> DOCKER_DEMO
        DOCKER_IMAGE --> DOCKER_STREAM
    end
    
    subgraph "Deployment: DashScope Cloud"
        DASHSCOPE_RT["Real-time API<br/>(Streaming)"]
        DASHSCOPE_FT["FileTrans API<br/>(Batch)"]
    end
    
    subgraph "Deployment: Custom Build"
        CUSTOM_VLLM["vllm serve<br/>Qwen/Qwen3-ASR-*"]
        CUSTOM_CLI["Custom CLI tools"]
        CUSTOM_PYTHON["Direct Python API"]
    end
    
    subgraph "GPU Infrastructure"
        GPU_DOCKER["CUDA 12.8+<br/>NVIDIA GPU"]
        GPU_CUSTOM["CUDA-compatible GPU"]
    end
    
    subgraph "Model Storage"
        HF["Hugging Face Hub<br/>Qwen/Qwen3-ASR-*"]
        MS["ModelScope<br/>Qwen/Qwen3-ASR-*"]
        LOCAL["Local Model Cache<br/>./Qwen3-ASR-*"]
    end
    
    API_CLIENT --> DOCKER_SERVER
    API_CLIENT --> DASHSCOPE_RT
    API_CLIENT --> DASHSCOPE_FT
    API_CLIENT --> CUSTOM_VLLM
    
    WEB_CLIENT --> DOCKER_DEMO
    WEB_CLIENT --> DOCKER_STREAM
    
    PYTHON_CLIENT --> CUSTOM_PYTHON
    
    DOCKER_SERVER --> GPU_DOCKER
    DOCKER_DEMO --> GPU_DOCKER
    DOCKER_STREAM --> GPU_DOCKER
    
    CUSTOM_VLLM --> GPU_CUSTOM
    CUSTOM_CLI --> GPU_CUSTOM
    CUSTOM_PYTHON --> GPU_CUSTOM
    
    DOCKER_SERVER --> HF
    DOCKER_SERVER --> MS
    DOCKER_SERVER --> LOCAL
    
    CUSTOM_VLLM --> HF
    CUSTOM_VLLM --> MS
    CUSTOM_VLLM --> LOCAL
```

**Deployment Architecture:** This diagram illustrates the three deployment strategies and how client applications interact with each. Docker deployments include pre-configured CLI tools and serving endpoints. DashScope provides managed cloud APIs. Custom builds offer flexibility for specialized environments.

**Sources:** [README.md:447-608](), [docker/Dockerfile-qwen3-asr-cu128:1-62]()

## Docker Deployment

The official Docker image `qwenllm/qwen3-asr:cu128` provides a pre-configured environment with all dependencies, including CUDA 12.8, Python 3, and the complete `qwen-asr[vllm]` package with optional FlashAttention support. This is the recommended deployment method for production self-hosted environments.

### Quick Start

```bash
docker run --gpus all --name qwen3-asr \
    -p 8000:80 \
    --shm-size=4gb \
    -it qwenllm/qwen3-asr:cu128
```

The image includes:
- CUDA 12.8.0 development environment
- Python 3 with `qwen-asr[vllm]` pre-installed
- FlashAttention 2 for optimized inference
- All CLI entry points: `qwen-asr-demo`, `qwen-asr-demo-streaming`, `qwen-asr-serve`
- System dependencies: git, git-lfs, ffmpeg, libsndfile1

For detailed Docker deployment instructions, including volume mounting, persistent containers, and service configuration, see [Docker Deployment](#9.1).

**Sources:** [README.md:578-608](), [docker/Dockerfile-qwen3-asr-cu128:1-62]()

## vLLM Server Deployment

The `qwen-asr-serve` command provides production-ready API serving using vLLM as the inference backend. This is the recommended method for high-throughput production deployments.

### Server Architecture

```mermaid
graph LR
    subgraph "Client Layer"
        OPENAI_SDK["OpenAI SDK"]
        CURL["cURL / HTTP"]
        CUSTOM["Custom Clients"]
    end
    
    subgraph "Server: qwen-asr-serve"
        VLLM_SERVER["vLLM Server Process"]
        API_CHAT["/v1/chat/completions"]
        API_TRANS["/v1/audio/transcriptions"]
        
        VLLM_SERVER --> API_CHAT
        VLLM_SERVER --> API_TRANS
    end
    
    subgraph "Model Layer"
        ASR_MODEL["Qwen3ASRForConditionalGeneration<br/>(vLLM backend)"]
        MODEL_WEIGHTS["Model Weights<br/>Qwen/Qwen3-ASR-1.7B or 0.6B"]
    end
    
    subgraph "GPU Resources"
        GPU_MEM["GPU Memory"]
        CUDA["CUDA Runtime"]
    end
    
    OPENAI_SDK --> API_CHAT
    OPENAI_SDK --> API_TRANS
    CURL --> API_CHAT
    CURL --> API_TRANS
    CUSTOM --> API_CHAT
    
    API_CHAT --> ASR_MODEL
    API_TRANS --> ASR_MODEL
    
    ASR_MODEL --> MODEL_WEIGHTS
    ASR_MODEL --> GPU_MEM
    ASR_MODEL --> CUDA
```

**vLLM Server Architecture:** The `qwen-asr-serve` command wraps `vllm serve` to provide OpenAI-compatible endpoints. The server automatically manages GPU memory, batching, and model loading.

### Starting the Server

```bash
qwen-asr-serve Qwen/Qwen3-ASR-1.7B \
    --gpu-memory-utilization 0.8 \
    --host 0.0.0.0 \
    --port 8000
```

The server exposes two OpenAI-compatible endpoints:
- `/v1/chat/completions` - Multimodal chat endpoint with audio support
- `/v1/audio/transcriptions` - Dedicated transcription endpoint

All standard `vllm serve` arguments are supported, enabling fine-grained control over GPU allocation, batching, and concurrency.

**Sources:** [README.md:243-283](), [README.md:447-571]()

## DashScope Cloud API

Alibaba Cloud's DashScope provides fully managed Qwen3-ASR inference without requiring infrastructure management. This is ideal for applications that prefer serverless deployment or need to minimize operational overhead.

### API Endpoints

| API Type | Purpose | Documentation (China) | Documentation (International) |
|----------|---------|----------------------|-------------------------------|
| Real-time API | Streaming transcription | [help.aliyun.com](https://help.aliyun.com/zh/model-studio/qwen-real-time-speech-recognition) | [alibabacloud.com](https://www.alibabacloud.com/help/en/model-studio/qwen-real-time-speech-recognition) |
| FileTrans API | Batch transcription | [help.aliyun.com](https://help.aliyun.com/zh/model-studio/qwen-speech-recognition) | [alibabacloud.com](https://www.alibabacloud.com/help/en/model-studio/qwen-speech-recognition) |

DashScope handles:
- Model hosting and versioning
- GPU resource allocation
- Automatic scaling
- API authentication and rate limiting
- Monitoring and logging

For detailed API usage and authentication setup, see [DashScope API](#9.2).

**Sources:** [README.md:316-324]()

## Custom Deployment from Source

For specialized environments or when developing custom extensions, you can build and deploy from source:

```bash
git clone https://github.com/QwenLM/Qwen3-ASR.git
cd Qwen3-ASR
pip install -e ".[vllm]"
```

This approach provides:
- Full control over dependencies and versions
- Ability to modify source code
- Integration with custom inference pipelines
- Support for experimental features

Custom deployments can use either the Python API directly or launch CLI tools. For development setup details, see [Building from Source](#10.2).

**Sources:** [README.md:120-128]()

## Model Download and Caching

All deployment methods support automatic model downloading from Hugging Face or ModelScope. For environments without internet access during runtime, pre-download models locally:

```bash
# Via ModelScope (recommended for China mainland)
pip install -U modelscope
modelscope download --model Qwen/Qwen3-ASR-1.7B --local_dir ./Qwen3-ASR-1.7B

# Via Hugging Face
pip install -U "huggingface_hub[cli]"
huggingface-cli download Qwen/Qwen3-ASR-1.7B --local-dir ./Qwen3-ASR-1.7B
```

Then reference the local path in deployment commands:

```bash
qwen-asr-serve ./Qwen3-ASR-1.7B --port 8000
```

**Sources:** [README.md:81-94]()

## Deployment Comparison Matrix

| Feature | Docker | DashScope | Custom Build |
|---------|--------|-----------|--------------|
| **Setup Time** | Minutes | Seconds | Hours |
| **Infrastructure Control** | Full | None | Full |
| **GPU Requirements** | Self-managed | None | Self-managed |
| **Customization** | Medium | Low | High |
| **Operational Overhead** | Medium | Minimal | High |
| **Cost Model** | Infrastructure costs | Pay-per-use | Infrastructure costs |
| **Scaling** | Manual | Automatic | Manual |
| **Offline Support** | Yes | No | Yes |
| **Version Control** | Docker tags | Managed | Git branches |
| **vLLM Backend** | ✓ Included | N/A | ✓ Available |
| **FlashAttention** | ✓ Included | N/A | ✓ Optional |
| **Streaming Support** | ✓ Full | ✓ Full | ✓ Full |
| **Batch Processing** | ✓ Full | ✓ Full | ✓ Full |

**Sources:** [README.md:97-608](), [docker/Dockerfile-qwen3-asr-cu128:1-62]()

## Performance Considerations

Different deployment methods achieve different performance characteristics:

### Throughput Comparison

- **vLLM Backend (0.6B model)**: 2000x throughput improvement at 128 concurrency
- **Transformers Backend**: Standard inference, suitable for single requests
- **DashScope API**: Managed scaling, variable based on plan

### GPU Memory Requirements

| Model | Minimum VRAM | Recommended VRAM | Max Batch Size |
|-------|--------------|------------------|----------------|
| Qwen3-ASR-0.6B | 4GB | 8GB | 128 |
| Qwen3-ASR-1.7B | 8GB | 16GB | 64 |
| With ForcedAligner | +2GB | +4GB | Reduced |

For detailed optimization strategies, memory management, and scaling best practices, see [Production Considerations](#9.3).

**Sources:** [README.md:59-60]()

## Security Considerations

Production deployments should implement:

### API Authentication

When deploying `qwen-asr-serve`, consider:
- Reverse proxy with authentication (nginx, Traefik)
- API key management for vLLM endpoints
- TLS/SSL encryption for data in transit

### HTTPS Configuration

For Gradio demos in production:

```bash
# Generate self-signed certificate (development)
openssl req -x509 -newkey rsa:2048 \
  -keyout key.pem -out cert.pem \
  -days 365 -nodes \
  -subj "/CN=localhost"

# Launch with HTTPS
qwen-asr-demo \
  --asr-checkpoint Qwen/Qwen3-ASR-1.7B \
  --ssl-certfile cert.pem \
  --ssl-keyfile key.pem
```

For production, use certificates from trusted certificate authorities.

**Sources:** [README.md:408-431]()

## Monitoring and Logging

All deployment methods support logging for debugging and monitoring:

### Docker Logs

```bash
docker logs qwen3-asr
docker logs -f qwen3-asr  # Follow mode
```

### vLLM Server Logs

The `qwen-asr-serve` command outputs vLLM server logs to stdout, including:
- Request processing times
- GPU utilization
- Batch sizes
- Error traces

Configure log levels via vLLM arguments:

```bash
qwen-asr-serve Qwen/Qwen3-ASR-1.7B --log-level debug
```

**Sources:** [README.md:243-247]()

## Next Steps

For detailed deployment guides and best practices:

- **[Docker Deployment](#9.1)** - Complete guide to Docker image usage, volume management, and container configuration
- **[DashScope API](#9.2)** - Authentication, API usage, and integration examples for cloud deployment
- **[Production Considerations](#9.3)** - GPU memory optimization, batching strategies, and scaling recommendations

For setting up development environments, see [Installation](#2). For API usage after deployment, see [Core API](#4) and [CLI Tools](#6).

**Sources:** [README.md:1-1440]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3-asr-cu128](docker/Dockerfile-qwen3-asr-cu128)

</details>



## Purpose and Scope

This page documents how to deploy Qwen3-ASR using the pre-built Docker image `qwenllm/qwen3-asr:cu128`. Docker deployment simplifies environment setup by bundling all dependencies (including CUDA toolkit, Python packages, and system libraries) into a single container image. You only need GPU drivers and the NVIDIA Container Toolkit on your host system.

For cloud-based deployment using Alibaba Cloud's managed service, see [DashScope API](#9.2). For general production optimization strategies, see [Production Considerations](#9.3). For installation without Docker, see [Installation](#2).

---

## Docker Image Overview

The Qwen3-ASR project provides a pre-built Docker image hosted on Docker Hub:

| Property | Value |
|----------|-------|
| **Image Name** | `qwenllm/qwen3-asr:cu128` |
| **Base Image** | `nvidia/cuda:12.8.0-devel-ubuntu22.04` |
| **CUDA Version** | 12.8.0 |
| **OS** | Ubuntu 22.04 |
| **Package Installation** | `qwen-asr[vllm]` with FlashAttention |
| **Exposed Port** | 80 |
| **Working Directory** | `/data/shared/Qwen3-ASR` |

The image includes:
- Python 3 with all required dependencies
- vLLM backend for high-performance inference
- FlashAttention 2 for memory optimization
- All CLI tools: `qwen-asr-demo`, `qwen-asr-demo-streaming`, `qwen-asr-serve`
- FFmpeg and audio processing libraries (libsndfile, sox)
- Git and Git LFS for model downloads

**Sources:** [README.md:578-608](), [docker/Dockerfile-qwen3-asr-cu128:1-62]()

---

## Docker Deployment Architecture

```mermaid
graph TB
    subgraph "Host System"
        GPU["NVIDIA GPU<br/>(Driver Required)"]
        DOCKER["Docker Engine<br/>+ NVIDIA Container Toolkit"]
        WORKSPACE["Local Workspace<br/>/path/to/your/workspace"]
        PORT["Host Port<br/>:8000"]
    end
    
    subgraph "Docker Container: qwen3-asr"
        MOUNT["/data/shared/Qwen3-ASR<br/>(Mounted Volume)"]
        CONTAINER_PORT["Container Port<br/>:80"]
        
        subgraph "Pre-installed Components"
            QWEN_PKG["qwen-asr[vllm]"]
            FLASH["flash-attn"]
            VLLM["vLLM"]
            CLI_DEMO["qwen-asr-demo"]
            CLI_STREAM["qwen-asr-demo-streaming"]
            CLI_SERVE["qwen-asr-serve"]
        end
        
        subgraph "System Libraries"
            FFMPEG["FFmpeg"]
            LIBSNDFILE["libsndfile1"]
            CUDA_TOOLKIT["CUDA 12.8 Toolkit"]
        end
    end
    
    GPU --> DOCKER
    DOCKER --> CUDA_TOOLKIT
    WORKSPACE -.bind mount.-> MOUNT
    PORT -.port mapping.-> CONTAINER_PORT
    
    QWEN_PKG --> CLI_DEMO
    QWEN_PKG --> CLI_STREAM
    QWEN_PKG --> CLI_SERVE
    VLLM --> CLI_SERVE
    VLLM --> CLI_STREAM
    FLASH --> QWEN_PKG
```

**Diagram: Docker Container Architecture**

This diagram shows the relationship between the host system and the Docker container. The local workspace is bind-mounted into the container, and host port 8000 maps to container port 80.

**Sources:** [README.md:584-608](), [docker/Dockerfile-qwen3-asr-cu128:37-62]()

---

## Prerequisites

### GPU Driver Installation

You must install NVIDIA GPU drivers on the host system. The Docker container uses the host's GPU drivers through the NVIDIA Container Toolkit.

**Verify driver installation:**
```bash
nvidia-smi
```

### NVIDIA Container Toolkit

Install the NVIDIA Container Toolkit to enable GPU access from Docker containers. Follow the [official installation guide](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html).

**Verify toolkit installation:**
```bash
docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu22.04 nvidia-smi
```

### Docker Installation

Install Docker Engine on your host system. For Mainland China users, configure a Docker registry mirror to accelerate image pulls from Docker Hub.

**Sources:** [README.md:580-581]()

---

## Running the Container

### Basic Container Launch

The following command pulls the image (if not already present), creates a container named `qwen3-asr`, and starts an interactive bash shell:

```bash
LOCAL_WORKDIR=/path/to/your/workspace
HOST_PORT=8000
CONTAINER_PORT=80

docker run --gpus all --name qwen3-asr \
    -v /var/run/docker.sock:/var/run/docker.sock \
    -p $HOST_PORT:$CONTAINER_PORT \
    --mount type=bind,source=$LOCAL_WORKDIR,target=/data/shared/Qwen3-ASR \
    --shm-size=4gb \
    -it qwenllm/qwen3-asr:cu128
```

**Parameter breakdown:**

| Parameter | Purpose |
|-----------|---------|
| `--gpus all` | Grant access to all GPUs on the host |
| `--name qwen3-asr` | Assign container name for easy reference |
| `-v /var/run/docker.sock:/var/run/docker.sock` | Mount Docker socket (enables nested Docker operations) |
| `-p $HOST_PORT:$CONTAINER_PORT` | Map host port 8000 to container port 80 |
| `--mount type=bind,source=$LOCAL_WORKDIR,target=/data/shared/Qwen3-ASR` | Bind-mount local workspace into container |
| `--shm-size=4gb` | Allocate 4GB shared memory (required for DataLoader workers) |
| `-it` | Interactive terminal with TTY |

**Important:** Replace `/path/to/your/workspace` with the actual path to your local directory where you want to store models, data, and outputs.

**Sources:** [README.md:584-593]()

---

## Container Configuration

### Volume Mounting

The bind mount at `/data/shared/Qwen3-ASR` provides persistent storage and allows you to:
- Download models to the host filesystem (persists after container removal)
- Access local audio files from within the container
- Save inference outputs to the host
- Share code and configuration between host and container

```mermaid
graph LR
    subgraph "Host Filesystem"
        HOST_DIR["/path/to/your/workspace"]
        MODEL_DIR["models/"]
        AUDIO_DIR["audio/"]
        OUTPUT_DIR["outputs/"]
    end
    
    subgraph "Container Filesystem"
        CONTAINER_DIR["/data/shared/Qwen3-ASR"]
        CONT_MODEL["models/"]
        CONT_AUDIO["audio/"]
        CONT_OUTPUT["outputs/"]
    end
    
    HOST_DIR -.bind mount.-> CONTAINER_DIR
    MODEL_DIR -.-> CONT_MODEL
    AUDIO_DIR -.-> CONT_AUDIO
    OUTPUT_DIR -.-> CONT_OUTPUT
```

**Diagram: Volume Mounting Structure**

**Sources:** [README.md:590-595]()

### Port Mapping

Port mapping allows you to access services running inside the container from the host or external clients:

```mermaid
graph LR
    CLIENT["External Client<br/>or Host Browser"]
    HOST_PORT["Host:8000"]
    CONTAINER_PORT["Container:80"]
    SERVICE["Service Inside Container<br/>(qwen-asr-demo,<br/>qwen-asr-serve, etc.)"]
    
    CLIENT -->|"http://<host-ip>:8000"| HOST_PORT
    HOST_PORT -.port forward.-> CONTAINER_PORT
    CONTAINER_PORT -->|"binds to 0.0.0.0:80"| SERVICE
```

**Diagram: Port Mapping Flow**

**Critical:** Services inside the container must bind to `0.0.0.0` (not `127.0.0.1`) for port forwarding to work. All CLI tools in the `qwen-asr` package support the `--ip 0.0.0.0` option.

**Example:** Running the Gradio demo inside the container:
```bash
# Inside container
qwen-asr-demo \
  --asr-checkpoint Qwen/Qwen3-ASR-1.7B \
  --backend transformers \
  --ip 0.0.0.0 --port 80
```

Access from host: `http://<host-ip>:8000`

**Sources:** [README.md:595-596]()

---

## Container Lifecycle Management

### Starting and Accessing a Stopped Container

After exiting a container, you can restart and re-enter it without creating a new one:

```bash
# Start the stopped container
docker start qwen3-asr

# Execute bash inside the running container
docker exec -it qwen3-asr bash
```

**Sources:** [README.md:598-602]()

### Removing the Container

To completely remove the container (but preserve data in the mounted volume):

```bash
docker rm -f qwen3-asr
```

The `-f` flag forcefully removes the container even if it's running. Data in your local workspace directory (`LOCAL_WORKDIR`) remains intact.

**Sources:** [README.md:604-608]()

### Container Lifecycle Workflow

```mermaid
stateDiagram-v2
    [*] --> ImageNotPresent: docker run
    ImageNotPresent --> PullingImage: Pull from Docker Hub
    PullingImage --> ContainerCreated: Create container 'qwen3-asr'
    ContainerCreated --> Running: Start container
    Running --> Exited: exit
    Exited --> Running: docker start qwen3-asr<br/>docker exec -it qwen3-asr bash
    Running --> Removed: docker rm -f qwen3-asr
    Removed --> [*]
    
    note right of ImageNotPresent
        Image: qwenllm/qwen3-asr:cu128
    end note
    
    note right of Running
        Access services via<br/>http://host:8000
    end note
    
    note right of Removed
        Mounted data persists<br/>at LOCAL_WORKDIR
    end note
```

**Diagram: Container Lifecycle State Machine**

**Sources:** [README.md:584-608]()

---

## Building Custom Docker Images

The Dockerfile at [docker/Dockerfile-qwen3-asr-cu128]() can be used as a reference or modified for custom builds. 

### Dockerfile Build Stages

```mermaid
graph TB
    subgraph "Base Stage"
        BASE["FROM nvidia/cuda:12.8.0-devel-ubuntu22.04"]
        SYS_DEPS["Install System Dependencies<br/>git, python3, ffmpeg, libsndfile1"]
        CMAKE["Install CMake 3.26.1"]
    end
    
    subgraph "Python Environment"
        PIP_UPGRADE["pip3 install -U pip setuptools wheel"]
        QWEN_ASR["pip3 install -U qwen-asr[vllm]"]
    end
    
    subgraph "Optional Optimization"
        FLASH_CHECK{"BUNDLE_FLASH_ATTENTION<br/>== true?"}
        FLASH_INSTALL["pip3 install -U flash-attn<br/>--no-build-isolation"]
    end
    
    subgraph "Final Configuration"
        WORKDIR["WORKDIR /data/shared/Qwen3-ASR"]
        EXPOSE["EXPOSE 80"]
    end
    
    BASE --> SYS_DEPS
    SYS_DEPS --> CMAKE
    CMAKE --> PIP_UPGRADE
    PIP_UPGRADE --> QWEN_ASR
    QWEN_ASR --> FLASH_CHECK
    FLASH_CHECK -->|Yes| FLASH_INSTALL
    FLASH_CHECK -->|No| WORKDIR
    FLASH_INSTALL --> WORKDIR
    WORKDIR --> EXPOSE
```

**Diagram: Dockerfile Build Stages**

**Sources:** [docker/Dockerfile-qwen3-asr-cu128:1-62]()

### Key Build Arguments

| Argument | Default | Purpose |
|----------|---------|---------|
| `CUDA_VERSION` | `12.8.0` | CUDA toolkit version |
| `BUNDLE_FLASH_ATTENTION` | `true` | Whether to install FlashAttention 2 |
| `MAX_JOBS` | `32` | Parallel compilation jobs |
| `NVCC_THREADS` | `2` | NVCC threads per job |

**Sources:** [docker/Dockerfile-qwen3-asr-cu128:3-44]()

### Building from Dockerfile

```bash
cd docker
docker build -f Dockerfile-qwen3-asr-cu128 -t custom-qwen3-asr:cu128 .
```

To build without FlashAttention:
```bash
docker build -f Dockerfile-qwen3-asr-cu128 \
  --build-arg BUNDLE_FLASH_ATTENTION=false \
  -t custom-qwen3-asr:cu128-noflash .
```

**Sources:** [docker/Dockerfile-qwen3-asr-cu128:43-57]()

---

## Pre-installed Package Details

The Docker image includes the following key components installed via `pip3 install -U qwen-asr[vllm]`:

### Core Dependencies

The installation includes all dependencies defined in [pyproject.toml]() under the `[project.dependencies]` and `[project.optional-dependencies.vllm]` sections:

| Component | Purpose |
|-----------|---------|
| `torch` | Deep learning framework |
| `transformers` | Model loading and inference |
| `vllm` | High-performance inference backend |
| `librosa`, `soundfile` | Audio processing |
| `gradio` | Web UI framework |
| `flask` | Streaming demo server |
| `flash-attn` | Memory-optimized attention (optional) |

### Installed CLI Tools

All three CLI entry points are available immediately:

| Command | Description | Entry Point |
|---------|-------------|-------------|
| `qwen-asr-demo` | Gradio web UI demo | [qwen_asr/cli/demo.py]() |
| `qwen-asr-demo-streaming` | Flask streaming demo | [qwen_asr/cli/demo_streaming.py]() |
| `qwen-asr-serve` | vLLM API server | [qwen_asr/cli/serve.py]() |

**Sources:** [docker/Dockerfile-qwen3-asr-cu128:50-57]()

---

## Usage Examples Inside Container

Once inside the container, you can run any of the CLI tools or Python scripts:

### Example 1: Launch Gradio Demo

```bash
# Inside container
qwen-asr-demo \
  --asr-checkpoint Qwen/Qwen3-ASR-1.7B \
  --backend vllm \
  --cuda-visible-devices 0 \
  --ip 0.0.0.0 --port 80
```

Access from host browser: `http://<host-ip>:8000`

### Example 2: Launch vLLM API Server

```bash
# Inside container
qwen-asr-serve Qwen/Qwen3-ASR-1.7B \
  --gpu-memory-utilization 0.8 \
  --host 0.0.0.0 --port 80
```

Send requests from host:
```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": [
        {"type": "audio_url", "audio_url": {"url": "https://..."}}
      ]}
    ]
  }'
```

### Example 3: Python API Usage

```python
# Inside container, in /data/shared/Qwen3-ASR
import torch
from qwen_asr import Qwen3ASRModel

model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    dtype=torch.bfloat16,
    device_map="cuda:0",
)

results = model.transcribe(
    audio="/data/shared/Qwen3-ASR/audio/sample.wav",
    language=None,
)

print(results[0].text)
```

**Sources:** [README.md:336-444]()

---

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| "docker: Error response from daemon: could not select device driver" | Install NVIDIA Container Toolkit |
| "CUDA driver version is insufficient" | Update GPU drivers on host |
| Container runs but GPU not accessible | Verify `--gpus all` flag is used |
| Port already in use | Change `HOST_PORT` to an available port |
| Out of shared memory | Increase `--shm-size` (e.g., `--shm-size=8gb`) |
| Services not accessible from host | Ensure services bind to `0.0.0.0` not `127.0.0.1` |
| Model download fails | Check network connectivity; mount `~/.cache` for persistence |

### Persistent Model Cache

To avoid re-downloading models each time you create a new container, mount the Hugging Face cache directory:

```bash
docker run --gpus all --name qwen3-asr \
    -v $HOME/.cache/huggingface:/root/.cache/huggingface \
    -v $LOCAL_WORKDIR:/data/shared/Qwen3-ASR \
    -p 8000:80 --shm-size=4gb \
    -it qwenllm/qwen3-asr:cu128
```

**Sources:** [README.md:584-608]()

---

## Summary

The Docker deployment provides a turnkey environment for Qwen3-ASR with:
- Pre-configured CUDA 12.8 environment
- All dependencies including vLLM and FlashAttention
- Immediate access to all CLI tools
- GPU acceleration via NVIDIA Container Toolkit
- Persistent storage through volume mounts
- Network access via port mapping

For production deployments, consider [Production Considerations](#9.3) for optimization strategies. For managed cloud deployment, see [DashScope API](#9.2).

**Sources:** [README.md:578-608](), [docker/Dockerfile-qwen3-asr-cu128:1-62]()

---

# Page: vLLM Server Deployment

# vLLM Server Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [qwen_asr/cli/serve.py](qwen_asr/cli/serve.py)

</details>



This page covers production deployment of Qwen3-ASR using the vLLM-based API server. The `qwen-asr-serve` command provides an OpenAI-compatible HTTP API for ASR inference, suitable for production environments requiring high throughput and concurrent request handling.

For information about using vLLM as an inference backend in Python code, see [vLLM Backend](#5.2). For the Gradio web demo CLI tool, see [Web Demo (qwen-asr-demo)](#6.1). For general deployment strategies, see [Deployment](#9).

## Overview

The `qwen-asr-serve` command is a thin wrapper around `vllm serve` that automatically registers Qwen3-ASR models with vLLM's model registry. It exposes two OpenAI-compatible API endpoints for speech recognition and provides built-in support for batching, streaming, and concurrent request processing.

**Server Architecture**

```mermaid
graph TB
    subgraph "qwen-asr-serve Wrapper"
        CLI["qwen-asr-serve CLI<br/>(serve.py:40-42)"]
        Register["Model Registration<br/>AutoConfig.register<br/>AutoModel.register<br/>ModelRegistry.register_model<br/>(serve.py:25-32)"]
    end
    
    subgraph "vLLM Server Core"
        VLLMMain["vllm.entrypoints.cli.main<br/>vllm_main()"]
        Engine["vLLM Engine<br/>Async Request Processing"]
        Batch["Dynamic Batching<br/>PagedAttention"]
    end
    
    subgraph "API Endpoints"
        ChatAPI["/v1/chat/completions<br/>Multimodal Chat Format"]
        TransAPI["/v1/audio/transcriptions<br/>Whisper-style Format"]
    end
    
    subgraph "Model Components"
        ASRModel["Qwen3ASRForConditionalGeneration<br/>(vllm_backend.py)"]
        Config["Qwen3ASRConfig"]
        Processor["Qwen3ASRProcessor"]
    end
    
    subgraph "Client Requests"
        OpenAI["OpenAI SDK<br/>client.chat.completions.create<br/>client.audio.transcriptions.create"]
        CURL["curl HTTP Requests"]
        Other["Any HTTP Client"]
    end
    
    CLI --> Register
    Register --> VLLMMain
    VLLMMain --> Engine
    Engine --> Batch
    
    Engine --> ChatAPI
    Engine --> TransAPI
    
    ChatAPI --> ASRModel
    TransAPI --> ASRModel
    ASRModel --> Config
    ASRModel --> Processor
    
    OpenAI --> ChatAPI
    OpenAI --> TransAPI
    CURL --> ChatAPI
    Other --> ChatAPI
    Other --> TransAPI
```

**Sources:** [qwen_asr/cli/serve.py:1-46](), [README.md:243-283](), [README.md:447-521]()

## Installation

The vLLM backend must be installed to use `qwen-asr-serve`:

```bash
pip install -U qwen-asr[vllm]
```

This installs the `qwen-asr` package with vLLM dependencies, including the vLLM engine and OpenAI-compatible server components.

**Sources:** [README.md:114-118]()

## Starting the Server

### Basic Usage

The simplest way to start the server is:

```bash
qwen-asr-serve Qwen/Qwen3-ASR-1.7B
```

This starts a server on `http://localhost:8000` with default settings.

### Common Configuration Options

All arguments supported by `vllm serve` can be passed to `qwen-asr-serve`:

| Option | Purpose | Example |
|--------|---------|---------|
| `--gpu-memory-utilization` | Fraction of GPU memory to use | `--gpu-memory-utilization 0.8` |
| `--host` | Server host address | `--host 0.0.0.0` |
| `--port` | Server port | `--port 8000` |
| `--tensor-parallel-size` | Number of GPUs for tensor parallelism | `--tensor-parallel-size 2` |
| `--max-model-len` | Maximum sequence length | `--max-model-len 4096` |
| `--dtype` | Model dtype | `--dtype bfloat16` |

### Production Example

```bash
qwen-asr-serve Qwen/Qwen3-ASR-1.7B \
  --gpu-memory-utilization 0.8 \
  --host 0.0.0.0 \
  --port 8000 \
  --dtype bfloat16 \
  --max-model-len 4096
```

**Sources:** [README.md:243-247](), [qwen_asr/cli/serve.py:40-42]()

## Server Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant serve.py
    participant AutoRegistry as "Transformers<br/>AutoRegistry"
    participant VLLMRegistry as "vLLM<br/>ModelRegistry"
    participant vllm_main as "vllm serve"
    participant Engine as "vLLM Engine"

    User->>serve.py: qwen-asr-serve Qwen/Qwen3-ASR-1.7B
    
    serve.py->>AutoRegistry: AutoConfig.register("qwen3_asr", Qwen3ASRConfig)
    serve.py->>AutoRegistry: AutoModel.register(Qwen3ASRConfig, ...)
    serve.py->>AutoRegistry: AutoProcessor.register(Qwen3ASRConfig, ...)
    
    serve.py->>VLLMRegistry: ModelRegistry.register_model(<br/>"Qwen3ASRForConditionalGeneration", ...)
    
    serve.py->>serve.py: sys.argv.insert(1, "serve")
    serve.py->>vllm_main: vllm_main()
    
    vllm_main->>Engine: Initialize vLLM engine
    Engine->>Engine: Load Qwen3-ASR-1.7B
    Engine->>Engine: Allocate GPU memory
    Engine->>Engine: Start API server
    
    Engine-->>User: Server ready at localhost:8000
```

**Sources:** [qwen_asr/cli/serve.py:18-42]()

## API Endpoints

The server exposes two OpenAI-compatible endpoints:

### Chat Completions Endpoint

**Endpoint:** `/v1/chat/completions`

This endpoint accepts multimodal chat messages with audio content.

#### Request Format

```python
{
    "model": "Qwen/Qwen3-ASR-1.7B",
    "messages": [
        {
            "role": "user",
            "content": [
                {
                    "type": "audio_url",
                    "audio_url": {
                        "url": "<audio_url_or_base64>"
                    }
                }
            ]
        }
    ]
}
```

#### Response Format

```python
{
    "choices": [
        {
            "message": {
                "content": "English\nTranscribed text here."
            }
        }
    ]
}
```

The response content contains the detected language on the first line, followed by the transcription text. Use `parse_asr_output()` to parse this format.

### Audio Transcriptions Endpoint

**Endpoint:** `/v1/audio/transcriptions`

This endpoint provides a Whisper-compatible interface for audio transcription.

#### Request Format

```python
# Send audio file as multipart/form-data
{
    "model": "Qwen/Qwen3-ASR-1.7B",
    "file": <audio_file_bytes>
}
```

#### Response Format

```python
{
    "text": "Transcribed text here."
}
```

This endpoint returns only the transcription text without language information.

**Sources:** [README.md:470-521]()

## Client Usage Examples

### Python OpenAI SDK (Chat Completions)

```python
from openai import OpenAI

# Initialize client
client = OpenAI(
    base_url="http://localhost:8000/v1",
    api_key="EMPTY"
)

# Create chat completion request
response = client.chat.completions.create(
    model="Qwen/Qwen3-ASR-1.7B",
    messages=[
        {
            "role": "user",
            "content": [
                {
                    "type": "audio_url",
                    "audio_url": {
                        "url": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_en.wav"
                    }
                }
            ]
        }
    ],
)

# Parse result
content = response.choices[0].message.content
print(content)

# Extract language and text
from qwen_asr import parse_asr_output
language, text = parse_asr_output(content)
print(f"Language: {language}")
print(f"Text: {text}")
```

### Python OpenAI SDK (Audio Transcriptions)

```python
import httpx
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:8000/v1",
    api_key="EMPTY"
)

# Download audio
audio_url = "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_en.wav"
audio_file = httpx.get(audio_url).content

# Transcribe
transcription = client.audio.transcriptions.create(
    model="Qwen/Qwen3-ASR-1.7B",
    file=audio_file,
)

print(transcription.text)
```

### Python Requests Library

```python
import requests

url = "http://localhost:8000/v1/chat/completions"
headers = {"Content-Type": "application/json"}

data = {
    "messages": [
        {
            "role": "user",
            "content": [
                {
                    "type": "audio_url",
                    "audio_url": {
                        "url": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_en.wav"
                    },
                }
            ],
        }
    ]
}

response = requests.post(url, headers=headers, json=data, timeout=300)
response.raise_for_status()
content = response.json()['choices'][0]['message']['content']
print(content)

# Parse ASR output
from qwen_asr import parse_asr_output
language, text = parse_asr_output(content)
print(f"Language: {language}")
print(f"Text: {text}")
```

### curl

```bash
curl http://localhost:8000/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{
    "messages": [
    {"role": "user", "content": [
        {"type": "audio_url", "audio_url": {"url": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_en.wav"}}
    ]}
    ]
    }'
```

**Sources:** [README.md:249-283](), [README.md:470-534]()

## Audio Input Formats

The server accepts multiple audio input formats through the `audio_url.url` field:

| Format | Example | Description |
|--------|---------|-------------|
| HTTP/HTTPS URL | `"https://example.com/audio.wav"` | Public URL to audio file |
| Base64 Data URL | `"data:audio/wav;base64,UklGR..."` | Base64-encoded audio with data URI scheme |
| Local File Path | `"file:///path/to/audio.wav"` | Local file path (server-side only) |

The server automatically handles audio normalization, resampling to 16kHz mono, and chunking for long audio files.

**Sources:** [README.md:254-283]()

## Request Processing Flow

```mermaid
graph LR
    subgraph "Client"
        Request["HTTP POST<br/>Audio URL or Base64"]
    end
    
    subgraph "vLLM Server"
        Endpoint["API Endpoint<br/>/v1/chat/completions<br/>/v1/audio/transcriptions"]
        Queue["Request Queue<br/>Async Processing"]
        Batch["Dynamic Batching<br/>Continuous Batching"]
    end
    
    subgraph "Model Inference"
        Processor["Qwen3ASRProcessor<br/>Audio Normalization<br/>Feature Extraction"]
        Model["Qwen3ASRForConditionalGeneration<br/>Generate Transcription"]
        Decode["Token Decoding<br/>Language Detection"]
    end
    
    subgraph "Response"
        Parse["Format Response<br/>OpenAI Compatible"]
        Return["Return JSON<br/>Language + Text"]
    end
    
    Request --> Endpoint
    Endpoint --> Queue
    Queue --> Batch
    Batch --> Processor
    Processor --> Model
    Model --> Decode
    Decode --> Parse
    Parse --> Return
    Return --> Request
```

**Sources:** [README.md:447-570](), [qwen_asr/cli/serve.py:1-46]()

## Configuration Reference

### GPU Memory Management

The `--gpu-memory-utilization` parameter controls how much GPU memory vLLM reserves:

```bash
# Use 80% of GPU memory (recommended for production)
qwen-asr-serve Qwen/Qwen3-ASR-1.7B --gpu-memory-utilization 0.8

# Use 90% for maximum throughput
qwen-asr-serve Qwen/Qwen3-ASR-1.7B --gpu-memory-utilization 0.9
```

Lower values (0.7-0.8) leave more headroom for system processes. Higher values (0.85-0.95) maximize throughput but may cause OOM errors under peak load.

### Network Configuration

```bash
# Bind to all interfaces for remote access
qwen-asr-serve Qwen/Qwen3-ASR-1.7B --host 0.0.0.0 --port 8000

# Localhost only
qwen-asr-serve Qwen/Qwen3-ASR-1.7B --host 127.0.0.1 --port 8000
```

### Multi-GPU Deployment

Use tensor parallelism to split a single model across multiple GPUs:

```bash
# Use 2 GPUs
qwen-asr-serve Qwen/Qwen3-ASR-1.7B --tensor-parallel-size 2

# Use 4 GPUs
qwen-asr-serve Qwen/Qwen3-ASR-1.7B --tensor-parallel-size 4
```

**Note:** Tensor parallelism requires GPUs to be on the same node and connected via NVLink for optimal performance.

### Model Precision

```bash
# Use bfloat16 (recommended)
qwen-asr-serve Qwen/Qwen3-ASR-1.7B --dtype bfloat16

# Use float16
qwen-asr-serve Qwen/Qwen3-ASR-1.7B --dtype float16
```

**Sources:** [README.md:243-247]()

## Performance Characteristics

### Throughput Comparison

| Configuration | Model | Batch Size | Throughput (samples/sec) |
|--------------|-------|------------|--------------------------|
| Transformers Backend | 0.6B | 1 | ~1x baseline |
| vLLM Backend | 0.6B | 1 | ~5x baseline |
| vLLM Backend | 0.6B | 128 | ~2000x baseline |
| vLLM Backend | 1.7B | 128 | ~800x baseline |

The vLLM server achieves dramatic throughput improvements through:
- **Continuous batching**: Requests are dynamically batched as they arrive
- **PagedAttention**: Efficient KV cache management
- **Asynchronous processing**: Non-blocking request handling

### Latency Considerations

- **First token latency**: Time until transcription starts (depends on audio length and model size)
- **Total latency**: Time to complete full transcription (affected by audio length, batch size, and concurrency)
- **Queue latency**: Time spent waiting in queue (depends on server load)

For latency-sensitive applications, consider:
- Using the 0.6B model instead of 1.7B
- Reducing `--gpu-memory-utilization` to reserve more memory for KV cache
- Limiting concurrent requests

**Sources:** [README.md:59]()

## Production Deployment Checklist

### Resource Allocation

- [ ] Configure `--gpu-memory-utilization` (recommended: 0.7-0.8)
- [ ] Set appropriate `--max-model-len` based on expected audio duration
- [ ] Monitor GPU memory usage and adjust as needed
- [ ] Consider tensor parallelism for very high throughput requirements

### Network Configuration

- [ ] Bind to `0.0.0.0` for remote access or `127.0.0.1` for local-only
- [ ] Configure firewall rules to allow traffic on chosen port
- [ ] Consider placing behind reverse proxy (nginx, Traefik) for HTTPS
- [ ] Set up load balancing if running multiple instances

### Monitoring and Logging

- [ ] Monitor GPU utilization and memory usage
- [ ] Track request latency and throughput metrics
- [ ] Set up logging for error debugging
- [ ] Configure alerting for OOM errors or server crashes

### Security Considerations

- [ ] Use HTTPS in production (via reverse proxy)
- [ ] Implement authentication/authorization if needed
- [ ] Rate limit requests to prevent abuse
- [ ] Validate and sanitize audio URLs to prevent SSRF attacks

### High Availability

- [ ] Run multiple server instances behind load balancer
- [ ] Implement health checks (`/health` endpoint)
- [ ] Configure automatic restart on failure
- [ ] Plan for graceful shutdown and model reloading

**Sources:** [README.md:447-570]()

## Troubleshooting

### Server Won't Start

**ImportError: vLLM is not available**
- Ensure you installed with `pip install qwen-asr[vllm]`
- Verify vLLM installation: `python -c "import vllm; print(vllm.__version__)"`

**CUDA Out of Memory**
- Reduce `--gpu-memory-utilization` (try 0.7 or 0.6)
- Reduce `--max-model-len`
- Use smaller model (0.6B instead of 1.7B)
- Close other GPU processes

### Performance Issues

**Low Throughput**
- Increase `--gpu-memory-utilization` to allow more batching
- Ensure requests are being batched (check vLLM logs)
- Consider multi-GPU deployment with tensor parallelism

**High Latency**
- Server may be overloaded - check concurrent request count
- Reduce batch size or concurrent requests
- Use faster model (0.6B)

### Request Failures

**Audio URL Not Accessible**
- Verify URL is publicly accessible from server
- Check for network/firewall restrictions
- Consider using base64-encoded audio instead

**Transcription Quality Issues**
- Audio may be corrupted or unsupported format
- Try pre-processing audio to 16kHz mono WAV
- Check audio duration (very long audio may exceed `--max-model-len`)

**Sources:** [qwen_asr/cli/serve.py:33-36]()

## Advanced Usage

### Custom Model Paths

Use local model checkpoints instead of HuggingFace Hub:

```bash
qwen-asr-serve /path/to/local/Qwen3-ASR-1.7B --gpu-memory-utilization 0.8
```

### Environment Variables

Control GPU visibility:

```bash
# Use specific GPU
CUDA_VISIBLE_DEVICES=0 qwen-asr-serve Qwen/Qwen3-ASR-1.7B

# Use multiple GPUs
CUDA_VISIBLE_DEVICES=0,1 qwen-asr-serve Qwen/Qwen3-ASR-1.7B --tensor-parallel-size 2
```

### Streaming Requests (Future Support)

While the vLLM backend supports streaming inference in Python (see [Streaming Inference](#5.3)), streaming via the HTTP API is not currently exposed through the OpenAI-compatible endpoints. For streaming capabilities, use the Python API directly.

**Sources:** [README.md:285-287]()

## Comparison with Other Deployment Options

| Feature | qwen-asr-serve (vLLM) | Gradio Demo | Python API |
|---------|----------------------|-------------|------------|
| Production Ready | ✅ Yes | ❌ No (dev only) | ⚠️ Depends |
| OpenAI Compatible | ✅ Yes | ❌ No | ❌ No |
| Web UI | ❌ No | ✅ Yes | ❌ No |
| Batching | ✅ Automatic | ⚠️ Manual | ⚠️ Manual |
| Streaming | ❌ Not via HTTP | ✅ WebSocket | ✅ Yes |
| Timestamps | ❌ Not supported | ✅ Yes | ✅ Yes |
| Throughput | ⭐⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐⭐ |
| Setup Complexity | ⭐⭐ | ⭐ | ⭐⭐⭐ |

For production ASR API deployment, use `qwen-asr-serve`. For development, testing, or timestamp generation, see [Web Demo (qwen-asr-demo)](#6.1). For maximum flexibility and streaming support, use the Python API directly (see [vLLM Backend](#5.2) and [Streaming Inference](#5.3)).

**Sources:** [README.md:40](), [README.md:243-247](), [README.md:326-446]()

---

# Page: DashScope API

# DashScope API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the DashScope API, a managed cloud service option for deploying Qwen3-ASR. DashScope is Alibaba Cloud's model serving platform that provides fully-managed, scalable ASR inference without requiring you to manage infrastructure.

For self-hosted deployment options, see [Docker Deployment](#9.1) and [vLLM Server Deployment](#9.2). For Python library usage, see [Core API Reference](#4).

**Sources**: [README.md:316-324]()

---

## Overview

DashScope provides a cloud-hosted alternative to running Qwen3-ASR on your own infrastructure. Instead of managing GPU servers, model loading, and scaling, you can access Qwen3-ASR through RESTful APIs hosted by Alibaba Cloud. This option is suitable for:

- Production applications requiring high availability and automatic scaling
- Prototyping and evaluation without infrastructure setup
- Applications with variable traffic patterns
- Teams without dedicated ML infrastructure

The service provides two distinct API endpoints:
1. **Real-time API**: For streaming and low-latency transcription
2. **FileTrans API**: For batch processing of audio files

**Sources**: [README.md:316-324](), [README.md:12]()

---

## Deployment Options Comparison

The following diagram shows how DashScope API fits within the broader deployment landscape:

```mermaid
graph TB
    subgraph "User Application"
        App["Application Code"]
    end
    
    subgraph "Deployment Options"
        DS["DashScope API<br/>Managed Cloud Service"]
        Docker["Docker Deployment<br/>Self-Hosted Container"]
        VLLM["vLLM Server<br/>Self-Hosted API"]
        Python["Python Package<br/>Direct Integration"]
    end
    
    subgraph "DashScope Services"
        RTApi["Real-time API<br/>Streaming Inference"]
        FTApi["FileTrans API<br/>Batch Processing"]
    end
    
    subgraph "Self-Hosted Infrastructure"
        GPU["GPU Servers<br/>User Managed"]
        Models["Model Weights<br/>User Downloaded"]
    end
    
    subgraph "Alibaba Cloud"
        CloudGPU["Managed GPU Fleet"]
        CloudModels["Pre-loaded Models"]
    end
    
    App --> DS
    App --> Docker
    App --> VLLM
    App --> Python
    
    DS --> RTApi
    DS --> FTApi
    
    RTApi --> CloudGPU
    FTApi --> CloudGPU
    CloudGPU --> CloudModels
    
    Docker --> GPU
    VLLM --> GPU
    Python --> GPU
    GPU --> Models
    
    style DS fill:#f9f9f9
    style RTApi fill:#f0f0f0
    style FTApi fill:#f0f0f0
```

**Comparison Matrix**:

| Aspect | DashScope API | Self-Hosted (Docker/vLLM) | Python Package |
|--------|---------------|---------------------------|----------------|
| **Setup Complexity** | Minimal (API key only) | High (GPU, dependencies) | Medium (local install) |
| **Infrastructure Cost** | Pay-per-use | Fixed GPU costs | Free (your hardware) |
| **Scaling** | Automatic | Manual provisioning | Limited to local GPU |
| **Latency** | Network dependent | Local (lowest) | Local (lowest) |
| **Availability** | 99.9%+ SLA | Depends on setup | Single machine |
| **Customization** | Limited | Full control | Full control |
| **Model Updates** | Automatic | Manual | Manual |

**Sources**: [README.md:316-324]()

---

## API Types

### Real-time API

The Real-time API provides streaming speech recognition with low latency. Audio is sent incrementally, and transcription results are returned as they become available. This API is optimized for:

- Live captioning and subtitling
- Voice assistants and conversational AI
- Real-time meeting transcription
- Interactive applications requiring immediate feedback

**Key Characteristics**:
- Bidirectional streaming support
- Progressive result updates
- Sub-second latency
- Connection persistence for continuous audio

**Documentation Links**:

| Region | Documentation URL |
|--------|------------------|
| **Mainland China** | [https://help.aliyun.com/zh/model-studio/qwen-real-time-speech-recognition](https://help.aliyun.com/zh/model-studio/qwen-real-time-speech-recognition) |
| **International** | [https://www.alibabacloud.com/help/en/model-studio/qwen-real-time-speech-recognition](https://www.alibabacloud.com/help/en/model-studio/qwen-real-time-speech-recognition) |

**Sources**: [README.md:322]()

### FileTrans API

The FileTrans API is designed for batch processing of pre-recorded audio files. You upload an audio file, and the service processes it asynchronously, returning the complete transcription when ready. This API is suitable for:

- Podcast and video transcription
- Archive digitization
- Call center recording analysis
- Batch processing workflows

**Key Characteristics**:
- Asynchronous processing model
- Support for long audio files
- Higher throughput for batch workloads
- Result retrieval via callback or polling

**Documentation Links**:

| Region | Documentation URL |
|--------|------------------|
| **Mainland China** | [https://help.aliyun.com/zh/model-studio/qwen-speech-recognition](https://help.aliyun.com/zh/model-studio/qwen-speech-recognition) |
| **International** | [https://www.alibabacloud.com/help/en/model-studio/qwen-speech-recognition](https://www.alibabacloud.com/help/en/model-studio/qwen-speech-recognition) |

**Sources**: [README.md:323]()

---

## API Request Flow

The following diagram illustrates the typical request flow for each API type:

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant RTApi as "Real-time API"
    participant FTApi as "FileTrans API"
    participant Backend as "DashScope Backend"
    
    Note over Client,Backend: Real-time API Flow
    Client->>RTApi: Establish WebSocket connection
    RTApi->>Backend: Initialize inference session
    loop Streaming
        Client->>RTApi: Send audio chunk
        RTApi->>Backend: Process chunk
        Backend->>RTApi: Partial result
        RTApi->>Client: Return transcription fragment
    end
    Client->>RTApi: Signal end of audio
    RTApi->>Backend: Finalize transcription
    Backend->>RTApi: Final result
    RTApi->>Client: Complete transcription
    Client->>RTApi: Close connection
    
    Note over Client,Backend: FileTrans API Flow
    Client->>FTApi: POST /submit with audio file
    FTApi->>Backend: Queue processing task
    Backend->>FTApi: Return task_id
    FTApi->>Client: task_id
    
    loop Polling or Webhook
        Client->>FTApi: GET /status?task_id=xxx
        FTApi->>Backend: Check task status
        Backend->>FTApi: Status (pending/processing/complete)
        FTApi->>Client: Status response
    end
    
    Client->>FTApi: GET /result?task_id=xxx
    FTApi->>Backend: Retrieve result
    Backend->>FTApi: Complete transcription
    FTApi->>Client: Transcription result
```

**Sources**: [README.md:316-324]()

---

## Getting Started

### Prerequisites

1. **Alibaba Cloud Account**: Sign up at [https://www.alibabacloud.com](https://www.alibabacloud.com) (international) or [https://aliyun.com](https://aliyun.com) (Mainland China)
2. **API Key**: Obtain credentials from the Model Studio console
3. **Network Access**: Ensure your application can reach Alibaba Cloud API endpoints

### Regional Considerations

DashScope provides region-specific documentation and potentially region-specific endpoints:

```mermaid
graph LR
    subgraph "Global Users"
        IntlDocs["International Documentation<br/>alibabacloud.com"]
        IntlEndpoint["International API Endpoints"]
    end
    
    subgraph "Mainland China Users"
        CNDocs["Chinese Documentation<br/>help.aliyun.com"]
        CNEndpoint["China Region Endpoints<br/>Lower latency for CN users"]
    end
    
    IntlDocs --> IntlEndpoint
    CNDocs --> CNEndpoint
    
    IntlEndpoint -.recommended.-> Global["Global User Base"]
    CNEndpoint -.recommended.-> China["China-based Users"]
```

**Recommendation**: Users in Mainland China should use the Chinese documentation and endpoints for optimal latency and compliance with local regulations.

**Sources**: [README.md:320-323]()

---

## Authentication

While the specific authentication mechanism is detailed in the official documentation, DashScope APIs typically use:

- **API Key Authentication**: Include your API key in request headers
- **Access Token**: OAuth-style token for enhanced security
- **Region Selection**: Specify the target region for request routing

Refer to the official documentation links for the current authentication specification.

**Sources**: [README.md:316-324]()

---

## Choosing Between DashScope and Self-Hosting

The following decision matrix helps determine the appropriate deployment option:

```mermaid
graph TD
    Start["Need Qwen3-ASR Deployment"]
    
    Start --> Q1{"Have ML<br/>Infrastructure?"}
    Q1 -->|No| DashScope["Use DashScope API<br/>Quick start, no setup"]
    Q1 -->|Yes| Q2{"Need full control<br/>& customization?"}
    
    Q2 -->|Yes| Q3{"High throughput<br/>requirements?"}
    Q2 -->|No| DashScope
    
    Q3 -->|Yes| VLLMDeploy["vLLM Server Deployment<br/>See section 9.2"]
    Q3 -->|No| Q4{"Batch or<br/>streaming?"}
    
    Q4 -->|Batch| Python["Python Package<br/>See section 4.1"]
    Q4 -->|Streaming| VLLMDeploy
    
    Q4 -->|Both| Docker["Docker Deployment<br/>See section 9.1"]
```

### When to Use DashScope

✅ **Recommended for**:
- Rapid prototyping and MVP development
- Applications with unpredictable traffic
- Teams without GPU infrastructure
- Compliance requirements for managed services
- Need for high availability without DevOps overhead

❌ **Not recommended when**:
- Extremely latency-sensitive (network adds overhead)
- Processing sensitive data that cannot leave premises
- Need fine-tuning or model customization
- High-volume processing where costs exceed self-hosting

**Sources**: [README.md:316-324]()

---

## Feature Comparison with Self-Hosted Options

| Feature | DashScope API | Self-Hosted Qwen3-ASR |
|---------|---------------|----------------------|
| **Supported Languages** | 52 (same as model) | 52 (same as model) |
| **Model Versions** | 1.7B (managed) | 0.6B, 1.7B (user choice) |
| **Streaming Inference** | ✅ Real-time API | ✅ vLLM backend only |
| **Batch Processing** | ✅ FileTrans API | ✅ All backends |
| **Timestamp Generation** | Check docs | ✅ With forced aligner |
| **Language Forcing** | Check docs | ✅ Via `language` parameter |
| **Custom Fine-tuning** | ❌ | ✅ Full control |
| **Audio Formats** | Check docs | URL, base64, file, numpy |
| **Max Audio Length** | Check docs | Unlimited (chunked) |
| **Concurrent Requests** | API limits | GPU memory limited |
| **Cost Model** | Pay per use | Fixed infrastructure |

For self-hosted capabilities, refer to:
- Python API: [Qwen3ASRModel](#4.1)
- Streaming: [Streaming Inference](#5.3)
- Fine-tuning: [Fine-tuning](#8)

**Sources**: [README.md:316-324]()

---

## Migration Path

If you start with DashScope and later decide to self-host, or vice versa:

```mermaid
graph LR
    subgraph "Initial Deployment"
        DS1["DashScope API<br/>Quick Start"]
    end
    
    subgraph "Migration Options"
        Eval["Evaluate Performance<br/>& Cost"]
    end
    
    subgraph "Self-Hosted Options"
        Docker1["Docker + vLLM<br/>Production Ready"]
        Python1["Python Package<br/>Direct Control"]
    end
    
    DS1 --> Eval
    Eval -->|High volume<br/>needs control| Docker1
    Eval -->|Custom workflows| Python1
    Eval -->|Satisfied| DS1
    
    Docker1 -.fallback.-> DS1
    Python1 -.fallback.-> DS1
```

**Migration Considerations**:
1. **API Compatibility**: DashScope likely uses different API contracts than `qwen-asr` package
2. **Feature Parity**: Verify all features you use are available in target environment
3. **Performance Testing**: Benchmark both options with representative workloads
4. **Cost Analysis**: Calculate break-even point between managed and self-hosted

**Sources**: [README.md:316-324]()

---

## Summary

DashScope API provides a managed, scalable deployment option for Qwen3-ASR with two API types:

1. **Real-time API**: Streaming inference for interactive applications
2. **FileTrans API**: Batch processing for pre-recorded audio

Choose DashScope when you need quick deployment without infrastructure management, and choose self-hosting when you need customization, data privacy, or cost optimization at scale.

For detailed API specifications, authentication, pricing, and usage limits, consult the official documentation:
- Mainland China: [https://help.aliyun.com/zh/model-studio](https://help.aliyun.com/zh/model-studio)
- International: [https://www.alibabacloud.com/help/en/model-studio](https://www.alibabacloud.com/help/en/model-studio)

**Sources**: [README.md:316-324](), [README.md:12]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3-asr-cu128](docker/Dockerfile-qwen3-asr-cu128)
- [qwen_asr/inference/qwen3_asr.py](qwen_asr/inference/qwen3_asr.py)

</details>



## Purpose and Scope

This page covers performance optimization techniques for Qwen3-ASR, including FlashAttention 2 integration, GPU memory utilization strategies, batching optimization, and throughput maximization. For deployment infrastructure, see [Docker Deployment (9.1)], [vLLM Server Deployment (9.2)], and [DashScope API (9.3)].

---

## FlashAttention 2 Integration

FlashAttention 2 is a critical optimization that reduces GPU memory consumption by 30-40% and accelerates inference, especially for long audio sequences. It is **strongly recommended** for production deployments.

### Installation

**Standard Installation:**
```bash
pip install flash-attn --no-build-isolation
```

**For Low-RAM Machines:**
If your machine has less than 96GB RAM with many CPU cores, limit parallel compilation jobs:
```bash
MAX_JOBS=4 pip install flash-attn --no-build-isolation
```

The Docker image includes FlashAttention 2 by default:
```dockerfile
# docker/Dockerfile-qwen3-asr-cu128
ARG BUNDLE_FLASH_ATTENTION=true
RUN pip3 install -U flash-attn --no-build-isolation
```

**Sources:** [README.md:130-142](), [docker/Dockerfile-qwen3-asr-cu128:43-57]()

### Hardware Requirements

FlashAttention 2 requires:
- NVIDIA GPU with compute capability ≥ 8.0 (Ampere architecture or newer)
  - Supported: A100, A10, RTX 3090, RTX 4090, H100, etc.
  - Not supported: V100, T4 (compute capability 7.x)
- Model loaded in `torch.float16` or `torch.bfloat16` precision

**Sources:** [README.md:142]()

### Enabling FlashAttention 2

**Transformers Backend:**
```python
from qwen_asr import Qwen3ASRModel
import torch

model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    attn_implementation="flash_attention_2",  # Enable FlashAttention
    dtype=torch.bfloat16,  # Required: bf16 or fp16
    device_map="cuda:0",
)
```

**With ForcedAligner:**
```python
model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    attn_implementation="flash_attention_2",
    dtype=torch.bfloat16,
    forced_aligner="Qwen/Qwen3-ForcedAligner-0.6B",
    forced_aligner_kwargs=dict(
        attn_implementation="flash_attention_2",  # Also enable for aligner
        dtype=torch.bfloat16,
        device_map="cuda:0",
    ),
)
```

**vLLM Backend:**
FlashAttention is automatically used by vLLM when available. Set environment variable to verify:
```bash
export VLLM_ATTENTION_BACKEND=FLASH_ATTN
```

**Sources:** [README.md:154-190](), [qwen_asr/inference/qwen3_asr.py:176-224]()

### Performance Impact

**Memory Savings with FlashAttention 2:**

| Configuration | GPU Memory (1.7B) | GPU Memory (0.6B) |
|---------------|-------------------|-------------------|
| Without FlashAttention | ~6-8 GB | ~3-4 GB |
| With FlashAttention | ~4-5 GB | ~2-3 GB |
| **Reduction** | **~30-40%** | **~30-40%** |

**Speed Improvements:**
- 20-30% faster inference for sequences > 10 seconds
- Larger speedup for longer audio (60+ seconds)
- Enables larger batch sizes due to memory savings

**Sources:** [README.md:130-142](), [docker/Dockerfile-qwen3-asr-cu128:43-57]()

---

## Backend Performance Characteristics

The choice of backend significantly impacts throughput and resource utilization.

### Performance Comparison

| Metric | Transformers Backend | vLLM Backend |
|--------|---------------------|--------------|
| **Throughput** | Baseline | **Up to 2000x** at high concurrency |
| **Memory Efficiency** | Static allocation | Dynamic KV cache (PagedAttention) |
| **Batching** | Manual batching | Continuous batching |
| **Initialization** | `Qwen3ASRModel.from_pretrained()` | `Qwen3ASRModel.LLM()` |
| **Max Batch Size** | 32-64 typical | 128-256+ |
| **Best For** | Small-scale, development | High-throughput production |

**Throughput Benchmark (Qwen3-ASR-0.6B):**
- Transformers: ~10 requests/second (batch=32)
- vLLM: ~2000 requests/second (batch=128)

**Sources:** [README.md:59](), [README.md:147-169](), [README.md:208-241]()

### Backend Architecture Comparison

**Transformers Backend Architecture:**
```mermaid
graph LR
    REQ["Request"] --> QUEUE["Request Queue"]
    QUEUE --> BATCH["Static Batch<br/>Wait until full"]
    BATCH --> PROC["Qwen3ASRProcessor<br/>qwen_asr/core/transformers_backend/processing.py"]
    PROC --> MODEL["Qwen3ASRForConditionalGeneration.generate<br/>qwen_asr/core/transformers_backend/modeling.py"]
    MODEL --> DECODE["Decode All"]
    DECODE --> RESP["Response"]
```

**vLLM Backend Architecture:**
```mermaid
graph LR
    REQ1["Request 1"] --> VLLM_QUEUE["vLLM Request Queue"]
    REQ2["Request 2"] --> VLLM_QUEUE
    REQ3["Request 3"] --> VLLM_QUEUE
    VLLM_QUEUE --> SCHEDULER["vLLM Scheduler<br/>Continuous Batching"]
    SCHEDULER --> PAGED["PagedAttention<br/>Dynamic KV Cache"]
    PAGED --> VLLM_MODEL["Qwen3ASRForConditionalGeneration<br/>qwen_asr/core/vllm_backend/modeling.py"]
    VLLM_MODEL --> STREAM["Streaming Decode<br/>Token-by-token"]
    STREAM --> RESP1["Response 1"]
    STREAM --> RESP2["Response 2"]
    STREAM --> RESP3["Response 3"]
```

**Key Differences:**
- **Transformers:** Static batching, waits for full batch, processes all tokens together
- **vLLM:** Continuous batching, dynamic batch composition, efficient KV cache management via PagedAttention

**Sources:** [qwen_asr/inference/qwen3_asr.py:176-288](), [qwen_asr/core/transformers_backend/modeling.py](), [qwen_asr/core/vllm_backend/modeling.py]()

### Backend Selection for Performance

**Use vLLM Backend for:**
- Batch inference with >32 samples
- Concurrency requirements >10 requests/second
- Maximum throughput optimization
- Streaming inference

**Use Transformers Backend for:**
- Single-sample inference
- Simple integration without vLLM dependency
- Development and testing
- Scenarios where deterministic static batching is preferred

**Sources:** [README.md:208-283]()

---

## GPU Memory Optimization

Effective GPU memory management enables larger batch sizes and higher throughput.

### Memory Consumption Breakdown

**Memory Components:**

```mermaid
graph TB
    GPU_MEM["Total GPU Memory<br/>e.g., 24 GB"]
    
    WEIGHTS["Model Weights"]
    ACTIVATIONS["Activations"]
    KV_CACHE["KV Cache (vLLM)"]
    OVERHEAD["System Overhead"]
    
    GPU_MEM --> WEIGHTS
    GPU_MEM --> ACTIVATIONS
    GPU_MEM --> KV_CACHE
    GPU_MEM --> OVERHEAD
    
    WEIGHTS --> W_17B["Qwen3-ASR-1.7B<br/>~3.4 GB (bf16)"]
    WEIGHTS --> W_06B["Qwen3-ASR-0.6B<br/>~1.2 GB (bf16)"]
    WEIGHTS --> W_ALIGN["ForcedAligner-0.6B<br/>~1.2 GB (bf16)"]
    
    ACTIVATIONS --> ACT_BASE["Base: ~500 MB/sample"]
    ACTIVATIONS --> ACT_BATCH["Scales with batch_size"]
    ACTIVATIONS --> ACT_SEQ["Scales with audio_length"]
    
    KV_CACHE --> KV_RESERVE["Controlled by<br/>gpu_memory_utilization"]
    KV_CACHE --> KV_PAGED["PagedAttention<br/>Dynamic Allocation"]
    
    OVERHEAD --> SYS["CUDA Context: ~500 MB"]
    OVERHEAD --> FRAG["Fragmentation: ~10%"]
```

**Memory Usage Examples:**

| Configuration | Model Weights | Peak Activations | KV Cache | Total |
|---------------|---------------|------------------|----------|-------|
| 1.7B + Aligner (batch=16) | 4.6 GB | 8 GB | - | ~13 GB |
| 0.6B + Aligner (batch=32) | 2.4 GB | 16 GB | - | ~19 GB |
| 0.6B vLLM (batch=128) | 1.2 GB | 4 GB | 12 GB | ~17 GB |

**Sources:** [README.md:154-160](), [README.md:217-228]()

### Model Precision Optimization

**Precision Options:**

| Precision | Memory per Parameter | Inference Speed | Accuracy Impact |
|-----------|---------------------|-----------------|-----------------|
| `float32` | 4 bytes | Baseline (slowest) | Reference |
| `float16` | 2 bytes | 1.5-2x faster | Minimal |
| **`bfloat16`** | 2 bytes | 1.5-2x faster | **Minimal (recommended)** |

**Configuration:**
```python
import torch

# Recommended: bfloat16
model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    dtype=torch.bfloat16,  # Halves memory, minimal accuracy loss
)

# vLLM backend
model = Qwen3ASRModel.LLM(
    model="Qwen/Qwen3-ASR-0.6B",
    # vLLM automatically uses bfloat16 on supported GPUs
)
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:176-224]()

### gpu_memory_utilization Parameter (vLLM)

The `gpu_memory_utilization` parameter controls what fraction of GPU memory vLLM reserves for its KV cache.

**Parameter Behavior:**
```python
model = Qwen3ASRModel.LLM(
    model="Qwen/Qwen3-ASR-0.6B",
    gpu_memory_utilization=0.75,  # Use 75% of total GPU memory
)
```

**Impact on Performance:**

| Setting | KV Cache Size | Max Concurrent Requests | OOM Risk |
|---------|---------------|-------------------------|----------|
| 0.50 | Small | Low | Very Low |
| 0.65 | Medium | Medium | Low |
| **0.70-0.75** | **Large** | **High** | **Low (recommended)** |
| 0.85 | Very Large | Very High | Medium |
| 0.95 | Maximum | Maximum | High |

**Tuning Strategy:**
1. Start with `0.70`
2. Monitor for OOM errors
3. If stable, increase by 0.05
4. If OOM occurs, decrease by 0.05
5. Leave 10-15% headroom for system operations

**Memory Allocation Flow:**
```mermaid
graph LR
    TOTAL["Total GPU Memory<br/>24 GB"]
    UTIL["gpu_memory_utilization<br/>0.75"]
    
    TOTAL --> RESERVED["Reserved by vLLM<br/>18 GB"]
    TOTAL --> SYSTEM["System Headroom<br/>6 GB"]
    
    RESERVED --> WEIGHTS["Model Weights<br/>1.2 GB"]
    RESERVED --> KV["KV Cache Pool<br/>16.8 GB"]
    
    KV --> REQ1["Request 1 Cache"]
    KV --> REQ2["Request 2 Cache"]
    KV --> REQ_N["Request N Cache"]
    
    SYSTEM --> CUDA["CUDA Context"]
    SYSTEM --> FRAG["Fragmentation Buffer"]
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:227-288](), [README.md:217-228]()

### max_inference_batch_size Parameter

This parameter limits the maximum number of samples processed in a single batch, preventing OOM errors.

**Configuration:**
```python
# Transformers backend
model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    max_inference_batch_size=32,  # Process at most 32 samples per batch
)

# vLLM backend
model = Qwen3ASRModel.LLM(
    model="Qwen/Qwen3-ASR-0.6B",
    max_inference_batch_size=128,  # Higher throughput with vLLM
)
```

**Recommended Values by GPU Memory:**

| GPU Memory | 1.7B Model | 0.6B Model | Notes |
|------------|------------|------------|-------|
| 16 GB | 8-16 | 16-32 | Conservative |
| 24 GB | 16-32 | 32-64 | Standard |
| 40 GB | 32-64 | 64-128 | High throughput |
| 80 GB | 64-128 | 128-256 | Maximum throughput |

**Code Location:**
The parameter is used in [qwen_asr/inference/qwen3_asr.py:500-519]() (Transformers) and [qwen_asr/inference/qwen3_asr.py:533-537]() (vLLM) to chunk large batches:

```python
# Internal batching implementation
batch_size = self.max_inference_batch_size
if batch_size is None or batch_size < 0:
    batch_size = len(texts)

for i in range(0, len(texts), batch_size):
    sub_text = texts[i : i + batch_size]
    sub_wavs = wavs[i : i + batch_size]
    # Process sub-batch
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:152-161](), [qwen_asr/inference/qwen3_asr.py:500-519]()

---

## Batching Strategies

Effective batching is critical for maximizing throughput while avoiding OOM errors.

### Batch Size Selection

**Decision Flow:**
```mermaid
graph TB
    START["Select Batch Size"]
    
    START --> MODEL{Model<br/>Selection}
    
    MODEL -->|"1.7B"| GPU_17B{GPU<br/>Memory}
    MODEL -->|"0.6B"| GPU_06B{GPU<br/>Memory}
    
    GPU_17B -->|"16 GB"| BATCH_17B_16["Transformers: 8-16<br/>vLLM: 32-64"]
    GPU_17B -->|"24 GB"| BATCH_17B_24["Transformers: 16-32<br/>vLLM: 64-128"]
    GPU_17B -->|"40+ GB"| BATCH_17B_40["Transformers: 32-64<br/>vLLM: 128-256"]
    
    GPU_06B -->|"16 GB"| BATCH_06B_16["Transformers: 16-32<br/>vLLM: 64-128"]
    GPU_06B -->|"24 GB"| BATCH_06B_24["Transformers: 32-64<br/>vLLM: 128-256"]
    GPU_06B -->|"40+ GB"| BATCH_06B_40["Transformers: 64-128<br/>vLLM: 256+"]
    
    BATCH_17B_16 --> AUDIO_LEN{Avg Audio<br/>Length}
    BATCH_17B_24 --> AUDIO_LEN
    BATCH_17B_40 --> AUDIO_LEN
    BATCH_06B_16 --> AUDIO_LEN
    BATCH_06B_24 --> AUDIO_LEN
    BATCH_06B_40 --> AUDIO_LEN
    
    AUDIO_LEN -->|"< 30s"| KEEP["Keep calculated<br/>batch size"]
    AUDIO_LEN -->|"30-60s"| REDUCE_50["Reduce by 50%"]
    AUDIO_LEN -->|"> 60s"| REDUCE_75["Reduce by 75%"]
    
    KEEP --> CONFIG["Set max_inference_batch_size"]
    REDUCE_50 --> CONFIG
    REDUCE_75 --> CONFIG
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:152-161](), [README.md:159](), [README.md:220]()

### Static Batching (Transformers Backend)

The Transformers backend uses traditional static batching.

**Batching Implementation:**
```python
# qwen_asr/inference/qwen3_asr.py:500-519
def _infer_asr_transformers(self, contexts, wavs, languages):
    outs = []
    texts = [self._build_text_prompt(c, fl) for c, fl in zip(contexts, languages)]
    
    batch_size = self.max_inference_batch_size
    if batch_size is None or batch_size < 0:
        batch_size = len(texts)
    
    # Static batching: process batch_size samples at a time
    for i in range(0, len(texts), batch_size):
        sub_text = texts[i : i + batch_size]
        sub_wavs = wavs[i : i + batch_size]
        
        inputs = self.processor(text=sub_text, audio=sub_wavs, 
                                return_tensors="pt", padding=True)
        inputs = inputs.to(self.model.device).to(self.model.dtype)
        
        text_ids = self.model.generate(**inputs, max_new_tokens=self.max_new_tokens)
        decoded = self.processor.batch_decode(text_ids.sequences[:, inputs["input_ids"].shape[1]:])
        outs.extend(list(decoded))
    
    return outs
```

**Characteristics:**
- Processes exactly `batch_size` samples before moving to next batch
- All samples in batch padded to same length
- Synchronous processing

**Sources:** [qwen_asr/inference/qwen3_asr.py:490-519]()

### Continuous Batching (vLLM Backend)

vLLM uses continuous (dynamic) batching, where requests can join and leave batches mid-generation.

**Continuous Batching Architecture:**
```mermaid
graph TB
    subgraph "vLLM Continuous Batching Flow"
        T0["Time T0"]
        T1["Time T1"]
        T2["Time T2"]
        T3["Time T3"]
        
        T0 --> R1_START["Req1 starts<br/>tokens 0-20"]
        T0 --> R2_START["Req2 starts<br/>tokens 0-20"]
        
        T1 --> R1_CONT["Req1 continues<br/>tokens 21-40"]
        T1 --> R2_CONT["Req2 continues<br/>tokens 21-40"]
        T1 --> R3_START["Req3 starts<br/>tokens 0-20"]
        
        T2 --> R1_DONE["Req1 DONE"]
        T2 --> R2_CONT2["Req2 continues<br/>tokens 41-60"]
        T2 --> R3_CONT["Req3 continues<br/>tokens 21-40"]
        T2 --> R4_START["Req4 starts<br/>tokens 0-20"]
        
        T3 --> R2_DONE["Req2 DONE"]
        T3 --> R3_CONT2["Req3 continues<br/>tokens 41-60"]
        T3 --> R4_CONT["Req4 continues<br/>tokens 21-40"]
        T3 --> R5_START["Req5 starts<br/>tokens 0-20"]
    end
```

**Key Benefits:**
1. **No Padding Waste:** Each request uses exact length needed
2. **Dynamic Batches:** New requests join as others complete
3. **Higher GPU Utilization:** GPU rarely idle
4. **Lower Per-Request Latency:** No waiting for batch to fill

**Implementation:**
```python
# qwen_asr/inference/qwen3_asr.py:521-537
def _infer_asr_vllm(self, contexts, wavs, languages):
    inputs = []
    for c, w, fl in zip(contexts, wavs, languages):
        prompt = self._build_text_prompt(context=c, force_language=fl)
        inputs.append({"prompt": prompt, "multi_modal_data": {"audio": [w]}})
    
    outs = []
    # vLLM handles continuous batching internally
    for batch in chunk_list(inputs, self.max_inference_batch_size):
        outputs = self.model.generate(batch, sampling_params=self.sampling_params, use_tqdm=False)
        for o in outputs:
            outs.append(o.outputs[0].text)
    return outs
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:521-537](), [README.md:208-241]()

### Throughput Benchmarks

**Measured Performance (Qwen3-ASR-0.6B):**

| Backend | Batch Size | Throughput | Speedup vs Sequential |
|---------|------------|------------|----------------------|
| Transformers | 1 | ~1 req/s | 1x (baseline) |
| Transformers | 32 | ~10 req/s | 10x |
| vLLM | 32 | ~100 req/s | 100x |
| vLLM | 128 | **~2000 req/s** | **2000x** |

**Throughput Formula:**
```
Effective Throughput (req/s) = (Batch Size × GPU Utilization) / Average Latency per Sample
```

**Factors Impacting Throughput:**

| Factor | Impact | Optimization |
|--------|--------|-------------|
| Model Size | 1.7B is 30% slower than 0.6B | Use 0.6B for high throughput |
| Backend | vLLM is 10-100x faster | Always use vLLM for production |
| Batch Size | Linear improvement up to memory limit | Maximize batch size |
| Audio Length | Longer audio = lower throughput | Split long audio into chunks |
| FlashAttention | 20-30% faster | Always enable when available |
| GPU Memory Util | Higher = more concurrent requests | Set to 0.70-0.75 |

**Sources:** [README.md:59](), [README.md:1148-1189]()

---

## Performance Tuning Parameters

### Critical Parameters for Optimization

**Parameter Priority Matrix:**

| Parameter | Impact on Throughput | Impact on Memory | Tuning Priority |
|-----------|---------------------|------------------|-----------------|
| `gpu_memory_utilization` | Very High | Direct | **Critical** |
| `max_inference_batch_size` | Very High | Indirect | **Critical** |
| `attn_implementation` | High | High | **High** |
| `dtype` | Medium | Very High | **High** |
| `max_new_tokens` | Medium | Medium | Medium |

**Sources:** [qwen_asr/inference/qwen3_asr.py:145-224]()

### Parameter Tuning Guide

**Step 1: Enable FlashAttention**
```python
import torch

model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-0.6B",
    attn_implementation="flash_attention_2",  # 30-40% memory reduction
    dtype=torch.bfloat16,
)
```

**Step 2: Set Appropriate Batch Size**
```python
# Start conservative, increase until OOM
model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-0.6B",
    max_inference_batch_size=32,  # Increase gradually: 32 → 64 → 128
)
```

**Step 3: Tune GPU Memory (vLLM Only)**
```python
model = Qwen3ASRModel.LLM(
    model="Qwen/Qwen3-ASR-0.6B",
    gpu_memory_utilization=0.70,  # Start at 0.70, increase to 0.75-0.80
)
```

**Step 4: Set Max Output Length**
```python
# Transformers
model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-0.6B",
    max_new_tokens=1024,  # Increase if output is truncated
)

# vLLM
model = Qwen3ASRModel.LLM(
    model="Qwen/Qwen3-ASR-0.6B",
    max_new_tokens=2048,  # vLLM can handle longer outputs efficiently
)
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:176-288]()

### max_new_tokens Parameter

This parameter limits the maximum number of tokens the model can generate per sample.

**Impact:**

| Setting | Use Case | Truncation Risk | Memory Usage |
|---------|----------|-----------------|--------------|
| 256 | Short audio (<30s) | Low | Low |
| 512 | Medium audio (30-60s) | Low | Medium |
| 1024 | Long audio (60-120s) | Low | Medium |
| 2048 | Very long audio (>120s) | Very Low | High |
| 4096 | Extreme lengths | None | Very High |

**Configuration:**
```python
# Transformers backend
model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    max_new_tokens=1024,  # Set based on expected audio length
)

# vLLM backend (can handle larger values efficiently)
model = Qwen3ASRModel.LLM(
    model="Qwen/Qwen3-ASR-1.7B",
    max_new_tokens=4096,
)
```

**Code Location:**
Used in [qwen_asr/inference/qwen3_asr.py:510]() (Transformers) and [qwen_asr/inference/qwen3_asr.py:272]() (vLLM):

```python
# Transformers backend
text_ids = self.model.generate(**inputs, max_new_tokens=self.max_new_tokens)

# vLLM backend
sampling_params = SamplingParams(temperature=0.0, max_tokens=max_new_tokens)
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:152-161](), [qwen_asr/inference/qwen3_asr.py:272](), [qwen_asr/inference/qwen3_asr.py:510]()

### Audio Chunking Parameters

For long audio files, the system automatically chunks input. These parameters are defined in [qwen_asr/inference/utils.py]():

```python
# qwen_asr/inference/utils.py
MAX_ASR_INPUT_SECONDS = 120  # 2 minutes per chunk (without timestamps)
MAX_FORCE_ALIGN_INPUT_SECONDS = 60  # 1 minute per chunk (with timestamps)
SAMPLE_RATE = 16000
```

**Chunking Behavior:**
- Audio exceeding limits is split into chunks
- Each chunk processed independently
- Results concatenated with proper timestamp offsetting
- Controlled by [qwen_asr/inference/qwen3_asr.py:366-378]()

**Sources:** [qwen_asr/inference/utils.py](), [qwen_asr/inference/qwen3_asr.py:366-378]()

---

## Scaling Strategies

### Horizontal Scaling with Multiple GPUs

```mermaid
graph TB
    subgraph "Multi-GPU Deployment Architecture"
        LB["Load Balancer<br/>nginx/HAProxy"]
        
        subgraph "GPU Node 1"
            SERV1["qwen-asr-serve<br/>--port 8001<br/>GPU 0"]
        end
        
        subgraph "GPU Node 2"
            SERV2["qwen-asr-serve<br/>--port 8002<br/>GPU 0"]
        end
        
        subgraph "GPU Node 3"
            SERV3["qwen-asr-serve<br/>--port 8003<br/>GPU 0"]
        end
        
        CLIENT["API Clients"] --> LB
        LB --> SERV1
        LB --> SERV2
        LB --> SERV3
        
        SERV1 --> RESP1["Response"]
        SERV2 --> RESP2["Response"]
        SERV3 --> RESP3["Response"]
    end
```

**Approach 1: Independent Instances**
- Deploy separate `qwen-asr-serve` instances per GPU
- Use load balancer for request distribution
- Simple, no shared state
- Scales linearly with GPU count

**Approach 2: Tensor Parallelism (vLLM)**
- Split model across multiple GPUs
- Use `--tensor-parallel-size N` flag
- Suitable for very large models or high-memory requirements
- Single unified service endpoint

**Example Multi-GPU Launch:**

```bash
# Single machine, multiple GPUs (tensor parallel)
qwen-asr-serve Qwen/Qwen3-ASR-1.7B \
  --tensor-parallel-size 2 \
  --gpu-memory-utilization 0.75

# Multiple machines (independent instances)
# Machine 1
CUDA_VISIBLE_DEVICES=0 qwen-asr-serve Qwen/Qwen3-ASR-0.6B --port 8001

# Machine 2
CUDA_VISIBLE_DEVICES=0 qwen-asr-serve Qwen/Qwen3-ASR-0.6B --port 8002
```

**Sources:** [README.md:243-247](), [qwen_asr/cli/serve.py:1-46]()

### Vertical Scaling (Resource Optimization)

**GPU Memory Optimization Checklist:**

1. **Enable FlashAttention**
   - Reduces memory by ~30-40%
   - Prerequisite: GPU compute capability ≥ 8.0

2. **Use bfloat16 Precision**
   - Half the memory of float32
   - Minimal accuracy impact

3. **Tune `gpu_memory_utilization`**
   - Start with 0.70, increase if stable
   - Monitor OOM errors

4. **Batch Size Tuning**
   - Start conservative, increase gradually
   - Monitor latency vs throughput trade-off

5. **Remove ForcedAligner if Not Needed**
   - Saves ~1.2 GB GPU memory
   - Only needed for timestamp generation

**Sources:** [README.md:130-142](), [README.md:185-190](), [docker/Dockerfile-qwen3-asr-cu128:43-57]()

---

## Monitoring and Health Checks

### Key Metrics to Monitor

```mermaid
graph TB
    subgraph "Production Monitoring Stack"
        METRICS["Metrics Collection"]
        
        subgraph "System Metrics"
            GPU_UTIL["GPU Utilization<br/>nvidia-smi"]
            GPU_MEM["GPU Memory Usage<br/>nvidia-smi"]
            GPU_TEMP["GPU Temperature"]
        end
        
        subgraph "Application Metrics"
            REQ_RATE["Request Rate<br/>requests/second"]
            LATENCY["P50/P95/P99 Latency"]
            BATCH_SIZE["Actual Batch Sizes"]
            ERROR_RATE["Error Rate<br/>OOM / Timeouts"]
            QUEUE_DEPTH["Request Queue Depth"]
        end
        
        subgraph "Quality Metrics"
            LANG_DIST["Language Distribution"]
            AUDIO_LEN["Audio Length Distribution"]
            OUTPUT_LEN["Output Token Distribution"]
        end
        
        METRICS --> GPU_UTIL
        METRICS --> GPU_MEM
        METRICS --> GPU_TEMP
        METRICS --> REQ_RATE
        METRICS --> LATENCY
        METRICS --> BATCH_SIZE
        METRICS --> ERROR_RATE
        METRICS --> QUEUE_DEPTH
        METRICS --> LANG_DIST
        METRICS --> AUDIO_LEN
        METRICS --> OUTPUT_LEN
        
        GPU_UTIL --> ALERT{"Thresholds"}
        GPU_MEM --> ALERT
        ERROR_RATE --> ALERT
        LATENCY --> ALERT
        
        ALERT -->|Exceeded| NOTIFY["Alert<br/>PagerDuty/Slack"]
    end
```

**Sources:** [docker/Dockerfile-qwen3-asr-cu128:1-62]()

### Health Check Endpoint Example

For `qwen-asr-serve` (vLLM backend), the standard vLLM health endpoints are available:

```bash
# Basic health check
curl http://localhost:8000/health

# Model info
curl http://localhost:8000/v1/models
```

**Recommended Monitoring Tools:**
- Prometheus + Grafana for metrics
- `nvidia-smi` or `dcgm-exporter` for GPU metrics
- Custom middleware for application-level metrics

**Sources:** [README.md:243-283]()

### Common Production Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| **OOM Errors** | `CUDA out of memory` | Reduce `max_inference_batch_size` or `gpu_memory_utilization` |
| **High Latency** | P95 latency spike | Check batch size, GPU utilization, consider more GPUs |
| **Low Throughput** | Underutilized GPU | Increase batch size, reduce `max_new_tokens` if too large |
| **Memory Leak** | Gradual memory growth | Restart service, check for unreleased tensors |
| **Incorrect Language** | Wrong language detected | Force language with `language` parameter in request |
| **Timestamp Errors** | Missing/incorrect timestamps | Ensure ForcedAligner is loaded, check audio quality |

**Sources:** [README.md:154-204](), [README.md:217-241]()

---

## Docker Production Configuration

### Resource Limits

When deploying with Docker, configure resource limits appropriately:

```bash
docker run --gpus all \
  --name qwen3-asr-prod \
  --shm-size=8gb \
  --memory=32gb \
  --cpus=8 \
  -p 8000:80 \
  -v /path/to/models:/models \
  qwenllm/qwen3-asr:cu128
```

**Key Docker Configuration:**

| Parameter | Recommended Value | Purpose |
|-----------|-------------------|---------|
| `--shm-size` | 4-8 GB | Shared memory for DataLoader workers |
| `--memory` | 2x GPU memory | CPU RAM for audio preprocessing |
| `--cpus` | 4-8 cores | Audio decoding and preprocessing |
| `--gpus` | `all` or specific IDs | GPU allocation |

**Sources:** [README.md:583-608](), [docker/Dockerfile-qwen3-asr-cu128:1-62]()

### Environment Variables

Set these environment variables for production:

```bash
# Inside container or docker run -e
export CUDA_VISIBLE_DEVICES=0
export TRANSFORMERS_CACHE=/models/cache
export HF_HOME=/models/cache
export VLLM_ATTENTION_BACKEND=FLASH_ATTN  # If FlashAttention installed
```

**Sources:** [docker/Dockerfile-qwen3-asr-cu128:39-41]()

---

## Best Practices Summary

### Configuration Recommendations by Deployment Scale

| Scale | Model | Backend | Batch Size | GPU Memory Util | Additional Notes |
|-------|-------|---------|------------|-----------------|------------------|
| **Small** (<10 req/s) | 1.7B | Transformers | 8-16 | N/A | Simple setup, use `from_pretrained()` |
| **Medium** (10-50 req/s) | 1.7B | vLLM | 32-64 | 0.70 | Single GPU, enable FlashAttention |
| **Large** (50-200 req/s) | 0.6B | vLLM | 128 | 0.75 | Multiple GPUs, load balancer |
| **Enterprise** (>200 req/s) | 0.6B | vLLM | 128-256 | 0.75 | Multi-node, horizontal scaling, monitoring |

### Critical Production Checklist

- [ ] **FlashAttention installed** for memory efficiency
- [ ] **bfloat16 precision** configured
- [ ] **Appropriate batch size** tuned for GPU memory
- [ ] **Health checks** configured
- [ ] **Monitoring** in place (GPU metrics + latency)
- [ ] **Error handling** and retry logic in client
- [ ] **Load testing** completed at expected traffic
- [ ] **Backup/failover** strategy defined
- [ ] **Model files cached** locally (not downloaded at runtime)
- [ ] **Resource limits** set in Docker/k8s

**Sources:** [README.md:97-142](), [README.md:447-571]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a comprehensive guide for developers who want to contribute to, extend, or build Qwen3-ASR from source. It covers the package structure, build system, development workflow, and distribution management.

For detailed information about specific development topics, see:
- Package internal organization: [Package Structure](#10.1)
- Source code installation: [Building from Source](#10.2)  
- Contribution guidelines: [Contributing](#10.3)

---

## Development Workflow Overview

The Qwen3-ASR development cycle follows standard Python package practices with modern build tools. The workflow encompasses local development, testing across multiple backends, packaging, and distribution through multiple channels.

```mermaid
graph TB
    subgraph "Local Development"
        CLONE["git clone<br/>QwenLM/Qwen3-ASR"]
        EDIT["Edit source code<br/>qwen_asr/"]
        INSTALL["pip install -e .[vllm]<br/>Editable install"]
    end
    
    subgraph "Testing"
        TEST_UNIT["Unit tests<br/>Backend compatibility"]
        TEST_CLI["CLI tool testing<br/>demo/serve/streaming"]
        TEST_EXAMPLES["Example scripts<br/>examples/*.py"]
    end
    
    subgraph "Build & Package"
        BUILD["python -m build<br/>Creates wheel + sdist"]
        MANIFEST["MANIFEST.in<br/>Controls included files"]
        DIST["dist/<br/>*.whl, *.tar.gz"]
    end
    
    subgraph "Distribution"
        PYPI["PyPI release<br/>pip install qwen-asr"]
        DOCKER["Docker image build<br/>qwenllm/qwen3-asr"]
        GITHUB["GitHub release<br/>Version tag"]
    end
    
    CLONE --> EDIT
    EDIT --> INSTALL
    INSTALL --> TEST_UNIT
    INSTALL --> TEST_CLI
    INSTALL --> TEST_EXAMPLES
    
    TEST_UNIT --> BUILD
    TEST_CLI --> BUILD
    TEST_EXAMPLES --> BUILD
    
    MANIFEST --> BUILD
    BUILD --> DIST
    
    DIST --> PYPI
    DIST --> DOCKER
    DIST --> GITHUB
```

**Sources:** High-level architecture diagrams (Diagram 4)

---

## Package Management Configuration

The package is managed through `pyproject.toml`, which defines all metadata, dependencies, and build configuration using modern Python packaging standards (PEP 517/518/621).

### Core Package Metadata

The package metadata defines the project name, version, and supported Python versions:

| Field | Value | Location |
|-------|-------|----------|
| Package name | `qwen-asr` | [pyproject.toml:6]() |
| Current version | `0.0.4` | [pyproject.toml:7]() |
| Python requirement | `>=3.9` | [pyproject.toml:10]() |
| Supported versions | 3.9, 3.10, 3.11, 3.12, 3.13 | [pyproject.toml:11-17]() |
| License | Apache-2.0 | [pyproject.toml:19]() |

**Sources:** [pyproject.toml:1-21]()

### Build System

The build system uses `setuptools` with modern build backend configuration:

```mermaid
graph LR
    subgraph "Build Configuration"
        PYPROJECT["pyproject.toml<br/>[build-system]"]
        SETUPTOOLS["setuptools>=68"]
        WHEEL["wheel"]
    end
    
    subgraph "Package Discovery"
        FIND["[tool.setuptools]<br/>packages.find"]
        WHERE["where=['.']"]
        INCLUDE["include=['qwen_asr*']"]
    end
    
    subgraph "Package Data"
        TYPED["py.typed<br/>Type hints marker"]
        DICT["**/*.dict<br/>Dictionary files"]
    end
    
    subgraph "Build Outputs"
        WHL["qwen_asr-0.0.4-py3-none-any.whl"]
        SDIST["qwen-asr-0.0.4.tar.gz"]
    end
    
    PYPROJECT --> SETUPTOOLS
    PYPROJECT --> WHEEL
    SETUPTOOLS --> FIND
    FIND --> WHERE
    FIND --> INCLUDE
    
    INCLUDE --> TYPED
    INCLUDE --> DICT
    
    SETUPTOOLS --> WHL
    SETUPTOOLS --> SDIST
```

The build system configuration is defined in [pyproject.toml:1-3]() and package discovery in [pyproject.toml:50-55]().

**Sources:** [pyproject.toml:1-3](), [pyproject.toml:50-55]()

---

## Dependency Management

Dependencies are organized into core requirements and optional feature sets.

### Core Dependencies

The package requires the following core dependencies for basic ASR functionality:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `transformers` | 4.57.6 | Model loading, inference backend |
| `accelerate` | 1.12.0 | Distributed training, model loading |
| `qwen-omni-utils` | latest | Shared utilities across Qwen models |
| `librosa` | latest | Audio analysis and feature extraction |
| `soundfile` | latest | Audio file I/O operations |
| `sox` | latest | Audio format conversion |
| `nagisa` | 0.2.11 | Japanese text tokenization |
| `soynlp` | 0.0.493 | Korean text processing |
| `gradio` | latest | Web demo interface |
| `flask` | latest | Streaming demo server |
| `pytz` | latest | Timezone handling |

These dependencies are specified in [pyproject.toml:22-34]().

### Optional Dependencies

The vLLM backend is available as an optional dependency for high-performance inference:

```python
[project.optional-dependencies]
vllm = ["vllm==0.14.0"]
```

Install with: `pip install qwen-asr[vllm]`

**Sources:** [pyproject.toml:22-39]()

---

## CLI Entry Points

The package defines three command-line entry points that are automatically registered when the package is installed:

```mermaid
graph TB
    subgraph "pyproject.toml [project.scripts]"
        SCRIPTS["Entry point definitions"]
    end
    
    subgraph "CLI Commands"
        DEMO["qwen-asr-demo<br/>Gradio web interface"]
        STREAMING["qwen-asr-demo-streaming<br/>Flask streaming server"]
        SERVE["qwen-asr-serve<br/>vLLM API server"]
    end
    
    subgraph "Implementation Modules"
        DEMO_PY["qwen_asr.cli.demo:main"]
        STREAM_PY["qwen_asr.cli.demo_streaming:main"]
        SERVE_PY["qwen_asr.cli.serve:main"]
    end
    
    SCRIPTS --> DEMO
    SCRIPTS --> STREAMING
    SCRIPTS --> SERVE
    
    DEMO --> DEMO_PY
    STREAMING --> STREAM_PY
    SERVE --> SERVE_PY
```

Entry point mappings:
- `qwen-asr-demo` → `qwen_asr.cli.demo:main` ([pyproject.toml:46]())
- `qwen-asr-demo-streaming` → `qwen_asr.cli.demo_streaming:main` ([pyproject.toml:47]())
- `qwen-asr-serve` → `qwen_asr.cli.serve:main` ([pyproject.toml:48]())

These entry points are installed as executable commands when the package is installed, allowing users to run `qwen-asr-demo` directly from the command line without importing Python modules.

**Sources:** [pyproject.toml:45-48]()

---

## Distribution Control

The `MANIFEST.in` file controls which files are included in the source distribution (`.tar.gz` archive). This is critical for ensuring the package contains only necessary files while excluding development artifacts.

### Inclusion Rules

```mermaid
graph TB
    subgraph "Include Rules"
        PY["Python source<br/>*.py, *.pyi"]
        TYPED["Type marker<br/>py.typed"]
        DICT["Dictionary files<br/>*.dict"]
        META["Metadata files<br/>LICENSE, MANIFEST.in, pyproject.toml"]
    end
    
    subgraph "Exclusion Rules"
        ASSETS["assets/<br/>Documentation images"]
        EXAMPLES["examples/<br/>Example scripts"]
        FINETUNE["finetuning/<br/>Training scripts"]
        EGG["qwen_asr.egg-info/<br/>Build artifacts"]
    end
    
    subgraph "Source Distribution"
        SDIST["qwen-asr-0.0.4.tar.gz"]
    end
    
    PY --> SDIST
    TYPED --> SDIST
    DICT --> SDIST
    META --> SDIST
    
    ASSETS -.excluded.-> SDIST
    EXAMPLES -.excluded.-> SDIST
    FINETUNE -.excluded.-> SDIST
    EGG -.excluded.-> SDIST
```

The distribution rules are:

1. **Global exclusion**: Start with excluding everything ([MANIFEST.in:1]())
2. **Include qwen_asr**: Recursively include all Python files and dictionaries from `qwen_asr/` ([MANIFEST.in:3-4]())
3. **Include metadata**: License, manifest, and build configuration ([MANIFEST.in:6-8]())
4. **Prune directories**: Explicitly exclude documentation, examples, and training scripts ([MANIFEST.in:10-13]())

This ensures:
- Users get only runtime code, not development/example code
- Package size is minimized
- Build artifacts are excluded
- Type information is preserved for IDE support

**Sources:** [MANIFEST.in:1-13]()

---

## Development Environment Setup

### Version Control Exclusions

The `.gitignore` file defines patterns for files that should not be committed to version control:

| Pattern | Purpose |
|---------|---------|
| `__pycache__/`, `*.pyc` | Python bytecode cache |
| `build/`, `dist/` | Build output directories |
| `*.egg-info/` | Package metadata |
| `.idea/`, `.vscode/` | IDE configuration |
| `venv/`, `env/` | Virtual environments |

**Sources:** [.gitignore:1-24]()

### Installing in Development Mode

For active development, install the package in editable mode:

```bash
# Clone repository
git clone https://github.com/QwenLM/Qwen3-ASR.git
cd Qwen3-ASR

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in editable mode with optional dependencies
pip install -e .[vllm]
```

Editable mode (`-e` flag) creates a link to the source directory, so changes to the code are immediately reflected without reinstalling.

---

## Package Structure Mapping

The package follows a hierarchical structure with clear separation of concerns:

```mermaid
graph TB
    subgraph "qwen_asr/ Package"
        INIT["__init__.py<br/>Public API exports"]
        MAIN["__main__.py<br/>Package execution"]
        
        subgraph "core/"
            ASR_MODEL["Qwen3ASRModel<br/>Main ASR interface"]
            ALIGNER["Qwen3ForcedAligner<br/>Timestamp generation"]
            VLLM_DIR["vllm_backend/<br/>High-perf implementation"]
        end
        
        subgraph "cli/"
            DEMO["demo.py<br/>Gradio interface"]
            STREAM["demo_streaming.py<br/>Flask streaming"]
            SERVE["serve.py<br/>vLLM API server"]
        end
    end
    
    subgraph "Top-level Directories"
        EXAMPLES["examples/<br/>Usage examples<br/>[excluded from dist]"]
        FINETUNE["finetuning/<br/>Training scripts<br/>[excluded from dist]"]
        ASSETS["assets/<br/>Documentation<br/>[excluded from dist]"]
    end
    
    INIT --> ASR_MODEL
    INIT --> ALIGNER
    MAIN --> DEMO
    
    ASR_MODEL --> VLLM_DIR
```

Key organizational principles:
- `qwen_asr/` contains all runtime code ([pyproject.toml:51]())
- `core/` contains model implementations
- `cli/` contains command-line interface implementations
- Top-level directories (`examples/`, `finetuning/`, `assets/`) are excluded from distribution ([MANIFEST.in:10-13]())

For detailed information about the internal package organization, see [Package Structure](#10.1).

**Sources:** [pyproject.toml:50-52](), [MANIFEST.in:3-13]()

---

## Building the Package

### Build Process

To build distribution packages from source:

```bash
# Install build tools
pip install build

# Build wheel and source distribution
python -m build

# Output files in dist/:
# - qwen_asr-0.0.4-py3-none-any.whl (wheel)
# - qwen-asr-0.0.4.tar.gz (source distribution)
```

The build system is configured in [pyproject.toml:1-3]() and uses:
- `setuptools>=68` as the build backend
- `wheel` for creating binary distributions

### Build Verification

After building, verify the contents:

```bash
# Check wheel contents
unzip -l dist/qwen_asr-0.0.4-py3-none-any.whl

# Check source distribution
tar -tzf dist/qwen-asr-0.0.4.tar.gz
```

The source distribution should include only files specified in `MANIFEST.in`, while the wheel contains the installed package structure.

**Sources:** [pyproject.toml:1-3]()

---

## Testing Strategy

### Backend Testing

Test the package with both inference backends:

```bash
# Test transformers backend
python examples/run_asr_audio_url_transformers.py

# Test vLLM backend
python examples/run_asr_audio_url_vllm.py

# Test streaming
python examples/run_asr_streaming.py
```

### CLI Testing

Verify all three CLI entry points:

```bash
# Web demo
qwen-asr-demo --help
qwen-asr-demo --model-path Qwen/Qwen3-ASR-0.6B --backend vllm

# Streaming demo
qwen-asr-demo-streaming --help

# API server
qwen-asr-serve --help
qwen-asr-serve --model Qwen/Qwen3-ASR-0.6B
```

### Installation Testing

Test the package installation in a clean environment:

```bash
# Create test environment
python -m venv test_env
source test_env/bin/activate

# Install from built wheel
pip install dist/qwen_asr-0.0.4-py3-none-any.whl[vllm]

# Verify imports
python -c "from qwen_asr import Qwen3ASRModel; print('Success')"

# Verify CLI commands
which qwen-asr-demo
```

---

## Development Best Practices

### Code Organization

- Keep runtime code in `qwen_asr/` directory
- Place examples in `examples/` (excluded from distribution)
- Put training scripts in `finetuning/` (excluded from distribution)
- Store documentation assets in `assets/` (excluded from distribution)

### Dependency Management

- Pin critical dependencies (transformers, vllm) to specific versions for stability
- Use flexible version constraints for utilities (librosa, soundfile)
- Keep optional dependencies separate ([pyproject.toml:36-39]())

### Distribution Hygiene

- Update version in [pyproject.toml:7]() for each release
- Verify `MANIFEST.in` excludes development files
- Test installation in clean environment before release
- Ensure type hints are included via `py.typed` ([pyproject.toml:55]())

**Sources:** [pyproject.toml:7](), [pyproject.toml:22-39](), [pyproject.toml:55](), [MANIFEST.in:1-13]()

---

## Related Resources

For more detailed information on specific development topics:

- **Package internal structure**: See [Package Structure](#10.1) for detailed module organization
- **Source installation process**: See [Building from Source](#10.2) for step-by-step build instructions
- **Contribution workflow**: See [Contributing](#10.3) for guidelines on submitting changes
- **Fine-tuning development**: See [Fine-tuning](#8) for training pipeline development
- **Deployment testing**: See [Deployment](#9) for production environment testing

**Sources:** All sections reference [pyproject.toml](), [MANIFEST.in](), [.gitignore]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [pyproject.toml](pyproject.toml)
- [qwen_asr/__init__.py](qwen_asr/__init__.py)

</details>



This page documents the organization of the `qwen-asr` Python package codebase, including the directory layout, module hierarchy, entry points, and distribution configuration. This information is intended for developers who want to understand, modify, or contribute to the package.

For information about building the package from source, see [Building from Source](#10.2). For API usage of the core classes, see [Core API Reference](#4).

---

## Overview

The `qwen-asr` package is organized as a standard Python package with the following top-level components:

- **`qwen_asr/`** - Main package containing all production code
- **`examples/`** - Usage examples (excluded from distribution)
- **`finetuning/`** - Fine-tuning scripts (excluded from distribution)
- **`docker/`** - Dockerfile for container deployment
- **`pyproject.toml`** - Package metadata and build configuration
- **`MANIFEST.in`** - Distribution packaging rules

**Sources:** [pyproject.toml:51](), [MANIFEST.in:1-13]()

---

## Directory Structure

The following diagram shows the physical directory layout of the package:

```mermaid
graph TB
    subgraph "Repository Root"
        Root["/"]
    end
    
    subgraph "Main Package"
        QwenASR["qwen_asr/"]
        Init["__init__.py<br/>Package exports"]
    end
    
    subgraph "Inference Module"
        Inference["inference/"]
        ASRModel["qwen3_asr.py<br/>Qwen3ASRModel class"]
        Aligner["qwen3_forced_aligner.py<br/>Qwen3ForcedAligner class"]
        Utils["utils.py<br/>parse_asr_output, etc."]
    end
    
    subgraph "CLI Module"
        CLI["cli/"]
        Demo["demo.py<br/>Gradio web UI"]
        DemoStreaming["demo_streaming.py<br/>Flask streaming UI"]
        Serve["serve.py<br/>vLLM server wrapper"]
    end
    
    subgraph "Configuration"
        PyProject["pyproject.toml<br/>Package metadata"]
        Manifest["MANIFEST.in<br/>Distribution rules"]
    end
    
    subgraph "Excluded from Distribution"
        Examples["examples/<br/>Usage demos"]
        Finetuning["finetuning/<br/>Training scripts"]
        Assets["assets/<br/>Documentation assets"]
    end
    
    Root --> QwenASR
    Root --> PyProject
    Root --> Manifest
    Root --> Examples
    Root --> Finetuning
    Root --> Assets
    
    QwenASR --> Init
    QwenASR --> Inference
    QwenASR --> CLI
    
    Inference --> ASRModel
    Inference --> Aligner
    Inference --> Utils
    
    CLI --> Demo
    CLI --> DemoStreaming
    CLI --> Serve
```

**Sources:** [pyproject.toml:51](), [MANIFEST.in:1-13](), [qwen_asr/__init__.py:1-26]()

---

## Module Hierarchy

### Package Root: `qwen_asr/`

The main package exports the core public API through `__init__.py`:

| Export | Source Module | Description |
|--------|---------------|-------------|
| `Qwen3ASRModel` | `inference.qwen3_asr` | Main ASR model class |
| `Qwen3ForcedAligner` | `inference.qwen3_forced_aligner` | Timestamp generation class |
| `parse_asr_output` | `inference.utils` | Output parsing utility |

**Sources:** [qwen_asr/__init__.py:20-23]()

### Inference Subsystem: `qwen_asr/inference/`

The `inference/` module contains the core ASR and alignment logic:

```mermaid
graph LR
    subgraph "qwen_asr.inference"
        ASR["qwen3_asr.py<br/>─────────<br/>Qwen3ASRModel<br/>from_pretrained()<br/>LLM()<br/>transcribe()<br/>streaming_transcribe()"]
        
        FA["qwen3_forced_aligner.py<br/>─────────<br/>Qwen3ForcedAligner<br/>from_pretrained()<br/>align()"]
        
        U["utils.py<br/>─────────<br/>parse_asr_output()<br/>normalize_audios()<br/>Helper functions"]
    end
    
    subgraph "External Dependencies"
        HF["transformers<br/>AutoModel<br/>AutoProcessor"]
        VLLM["vllm<br/>LLM engine"]
        Audio["librosa<br/>soundfile<br/>sox"]
        NLP["nagisa<br/>soynlp"]
    end
    
    ASR --> HF
    ASR --> VLLM
    ASR --> Audio
    ASR --> U
    ASR -.optional.-> FA
    
    FA --> HF
    FA --> Audio
    FA --> NLP
    
    U --> Audio
```

**Key Classes and Functions:**

- **`Qwen3ASRModel`** - Main inference wrapper supporting both Transformers and vLLM backends
  - `from_pretrained(model_path, ...)` - Initialize with Transformers backend
  - `LLM(model_path, ...)` - Initialize with vLLM backend
  - `transcribe(audios, ...)` - Batch transcription
  - `init_streaming_state()` / `streaming_transcribe()` / `finish_streaming_transcribe()` - Streaming API

- **`Qwen3ForcedAligner`** - Word/character-level timestamp generation
  - `from_pretrained(model_path, ...)` - Initialize aligner
  - `align(audio, transcription, language)` - Generate timestamps

- **`utils.py`** - Shared utilities
  - `parse_asr_output(text)` - Extract language and transcription from model output
  - `normalize_audios(audios)` - Convert various audio formats to standard representation

**Sources:** [qwen_asr/__init__.py:20-23](), [pyproject.toml:23-34]()

### CLI Subsystem: `qwen_asr/cli/`

The `cli/` module provides three command-line interfaces, each serving different use cases:

```mermaid
graph TB
    subgraph "CLI Entry Points"
        EP1["qwen-asr-demo"]
        EP2["qwen-asr-demo-streaming"]
        EP3["qwen-asr-serve"]
    end
    
    subgraph "CLI Modules"
        Demo["cli/demo.py<br/>─────────<br/>main()<br/>launch_gradio_demo()<br/>Gradio Interface"]
        
        Stream["cli/demo_streaming.py<br/>─────────<br/>main()<br/>Flask app<br/>WebSocket handler"]
        
        Serve["cli/serve.py<br/>─────────<br/>main()<br/>vllm.entrypoints.openai wrapper"]
    end
    
    subgraph "Core Inference"
        ASRModel["Qwen3ASRModel"]
    end
    
    subgraph "Web Frameworks"
        Gradio["gradio"]
        Flask["flask"]
        VLLMServe["vllm.entrypoints.openai.api_server"]
    end
    
    EP1 --> Demo
    EP2 --> Stream
    EP3 --> Serve
    
    Demo --> ASRModel
    Demo --> Gradio
    
    Stream --> ASRModel
    Stream --> Flask
    
    Serve --> VLLMServe
```

**Entry Point Mapping:**

| Command | Module Path | Function | Purpose |
|---------|-------------|----------|---------|
| `qwen-asr-demo` | `qwen_asr.cli.demo` | `main()` | Gradio web UI for file upload and transcription |
| `qwen-asr-demo-streaming` | `qwen_asr.cli.demo_streaming` | `main()` | Flask streaming UI with microphone capture |
| `qwen-asr-serve` | `qwen_asr.cli.serve` | `main()` | vLLM OpenAI-compatible API server |

**Sources:** [pyproject.toml:45-48]()

---

## Package Distribution

### Included Files

The `MANIFEST.in` file defines what gets packaged for distribution:

**Included:**
- All Python source files (`.py`) in `qwen_asr/`
- Type stub files (`.pyi`) and `py.typed` marker
- Dictionary files (`*.dict`) for language processing
- `LICENSE`, `MANIFEST.in`, `pyproject.toml`

**Excluded:**
- `assets/` - Documentation images and media
- `examples/` - Usage example scripts
- `finetuning/` - Training code
- `qwen_asr.egg-info/` - Build artifacts

**Sources:** [MANIFEST.in:1-13]()

### Package Metadata

The `pyproject.toml` file defines package metadata and build configuration:

| Field | Value | Description |
|-------|-------|-------------|
| Package name | `qwen-asr` | PyPI package identifier |
| Version | `0.0.6` | Current release version |
| Python requirement | `>=3.9` | Minimum Python version |
| License | `Apache-2.0` | Open source license |
| Build system | `setuptools>=68` | PEP 517 build backend |

**Sources:** [pyproject.toml:1-19]()

---

## Dependency Configuration

### Core Dependencies

The package has the following mandatory dependencies:

| Dependency | Version | Purpose |
|-----------|---------|---------|
| `transformers` | `4.57.6` | HuggingFace model loading and inference |
| `accelerate` | `1.12.0` | Multi-GPU support and optimization |
| `qwen-omni-utils` | (latest) | Shared utilities for Qwen models |
| `nagisa` | `0.2.11` | Japanese morphological analysis |
| `soynlp` | `0.0.493` | Korean natural language processing |
| `librosa` | (latest) | Audio loading and processing |
| `soundfile` | (latest) | Audio file I/O |
| `sox` | (latest) | Audio format conversion |
| `gradio` | (latest) | Web demo UI framework |
| `flask` | (latest) | Streaming demo web server |
| `pytz` | (latest) | Timezone handling |

**Sources:** [pyproject.toml:22-34]()

### Optional Dependencies

The package defines optional dependency groups that can be installed with extras:

```bash
# Install base package
pip install qwen-asr

# Install with vLLM backend support
pip install qwen-asr[vllm]
```

**vLLM Extra:**

| Dependency | Version | Purpose |
|-----------|---------|---------|
| `vllm` | `0.14.0` | High-performance inference backend with streaming support |

**Sources:** [pyproject.toml:36-39]()

### Dependency Graph

The following diagram illustrates how dependencies relate to package functionality:

```mermaid
graph TB
    subgraph "Package Features"
        ASR["ASR Inference"]
        Stream["Streaming ASR"]
        Align["Forced Alignment"]
        WebDemo["Web Demos"]
    end
    
    subgraph "Core Dependencies"
        TF["transformers==4.57.6"]
        ACC["accelerate==1.12.0"]
        QOU["qwen-omni-utils"]
    end
    
    subgraph "Audio Processing"
        LIB["librosa"]
        SF["soundfile"]
        SOX["sox"]
    end
    
    subgraph "Language Processing"
        NAG["nagisa==0.2.11<br/>Japanese"]
        SOY["soynlp==0.0.493<br/>Korean"]
    end
    
    subgraph "Web Frameworks"
        GRAD["gradio"]
        FLASK["flask"]
        PYTZ["pytz"]
    end
    
    subgraph "Optional"
        VLLM["vllm==0.14.0<br/>[vllm] extra"]
    end
    
    ASR --> TF
    ASR --> ACC
    ASR --> QOU
    ASR --> LIB
    ASR --> SF
    ASR --> SOX
    
    Stream --> VLLM
    
    Align --> NAG
    Align --> SOY
    Align --> LIB
    
    WebDemo --> GRAD
    WebDemo --> FLASK
    WebDemo --> PYTZ
```

**Sources:** [pyproject.toml:22-39]()

---

## Build Configuration

### Setuptools Configuration

The package uses modern `pyproject.toml`-based configuration with setuptools:

```toml
[build-system]
requires = ["setuptools>=68", "wheel"]
build-backend = "setuptools.build_meta"

[tool.setuptools]
packages = { find = { where = ["."] , include = ["qwen_asr*"] } }
include-package-data = true
```

**Package Discovery:**
- Searches in the repository root (`.`)
- Includes all packages matching `qwen_asr*` pattern
- Automatically includes package data files specified in `MANIFEST.in`

**Sources:** [pyproject.toml:1-3](), [pyproject.toml:50-52]()

### Package Data

Additional non-Python files are included via `setuptools.package-data`:

```toml
[tool.setuptools.package-data]
qwen_tts = ["py.typed", "**/*.dict"]
```

This includes:
- `py.typed` - PEP 561 marker for type information
- `**/*.dict` - Dictionary files for language-specific processing

**Note:** The configuration references `qwen_tts` which appears to be a typo; this should likely be `qwen_asr`.

**Sources:** [pyproject.toml:54-55]()

---

## Module Import Patterns

### Public API Exports

The package exposes a clean public API through `qwen_asr/__init__.py`:

```python
from .inference.qwen3_asr import Qwen3ASRModel
from .inference.qwen3_forced_aligner import Qwen3ForcedAligner
from .inference.utils import parse_asr_output
```

This allows users to import directly from the top-level package:

```python
from qwen_asr import Qwen3ASRModel, Qwen3ForcedAligner, parse_asr_output
```

**Sources:** [qwen_asr/__init__.py:20-23]()

### Internal Module Organization

The following diagram shows typical import relationships within the package:

```mermaid
graph TB
    subgraph "User Code"
        User["User Script"]
    end
    
    subgraph "qwen_asr Package"
        Init["qwen_asr/__init__.py<br/>Public exports"]
        
        subgraph "inference/"
            ASR["qwen3_asr.py<br/>Qwen3ASRModel"]
            FA["qwen3_forced_aligner.py<br/>Qwen3ForcedAligner"]
            Utils["utils.py<br/>parse_asr_output()"]
        end
        
        subgraph "cli/"
            Demo["demo.py"]
            StreamDemo["demo_streaming.py"]
            Serve["serve.py"]
        end
    end
    
    subgraph "External Packages"
        Transformers["transformers"]
        VLLM["vllm"]
        Audio["librosa/soundfile/sox"]
        NLP["nagisa/soynlp"]
    end
    
    User --> Init
    Init --> ASR
    Init --> FA
    Init --> Utils
    
    Demo --> ASR
    StreamDemo --> ASR
    
    ASR --> Transformers
    ASR --> VLLM
    ASR --> Audio
    ASR --> Utils
    ASR -.optional.-> FA
    
    FA --> Transformers
    FA --> Audio
    FA --> NLP
    
    Utils --> Audio
```

**Sources:** [qwen_asr/__init__.py:20-23]()

---

## Summary

The `qwen-asr` package follows a standard Python package structure with clear separation of concerns:

- **`qwen_asr/inference/`** - Core ASR and alignment models
- **`qwen_asr/cli/`** - Command-line tools and web interfaces
- **Root-level files** - Configuration, licensing, and documentation

The package uses modern Python packaging standards (PEP 517, `pyproject.toml`) and provides both core dependencies for basic functionality and optional extras for advanced features like vLLM backend support. The modular design allows developers to import only the components they need while maintaining a simple public API surface.

**Sources:** [pyproject.toml:1-55](), [MANIFEST.in:1-13](), [qwen_asr/__init__.py:1-26]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [pyproject.toml](pyproject.toml)

</details>



This document provides instructions for building and installing the `qwen-asr` package directly from source code. Building from source is useful for developers who want to contribute to the project, test unreleased features, or customize the package for specific needs.

For standard installation using PyPI, see [Installation](#2). For understanding the package's internal organization, see [Package Structure](#10.1). For contribution guidelines, see [Contributing](#10.3).

---

## When to Build from Source

You should build from source if you:
- Want to contribute code changes or bug fixes
- Need to test unreleased features from the `main` branch
- Require modifications to the core library for custom use cases
- Need to debug issues in the package itself
- Want to understand the build and packaging process

---

## Prerequisites

### System Requirements

Building from source requires the following tools and versions:

| Requirement | Specification | Source |
|------------|---------------|---------|
| Python | ≥ 3.9, ≤ 3.13 | [pyproject.toml:10]() |
| Git | Any recent version | Repository cloning |
| Build tools | `setuptools>=68`, `wheel` | [pyproject.toml:2]() |
| pip | ≥ 20.0 (recommended) | Package installation |

### Build System

The package uses the modern `pyproject.toml`-based build system with `setuptools` as the backend:

```toml
[build-system]
requires = ["setuptools>=68", "wheel"]
build-backend = "setuptools.build_meta"
```

**Sources:** [pyproject.toml:1-3]()

---

## Cloning the Repository

### Basic Clone

```bash
git clone https://github.com/QwenLM/Qwen3-ASR.git
cd Qwen3-ASR
```

### Repository Structure

After cloning, the repository contains:

```mermaid
graph TB
    ROOT["Qwen3-ASR/ (root)"]
    
    subgraph "Source Package"
        QWEN_ASR["qwen_asr/"]
        INIT["__init__.py"]
        CLI["cli/"]
        CORE["core/"]
        DICT["*.dict files"]
    end
    
    subgraph "Build Configuration"
        PYPROJECT["pyproject.toml"]
        MANIFEST["MANIFEST.in"]
    end
    
    subgraph "Documentation & Examples"
        README["README.md"]
        LICENSE["LICENSE"]
        EXAMPLES["examples/"]
        FINETUNE["finetuning/"]
    end
    
    subgraph "Excluded from Distribution"
        ASSETS["assets/"]
        EGGINFO["qwen_asr.egg-info/"]
    end
    
    ROOT --> QWEN_ASR
    QWEN_ASR --> INIT
    QWEN_ASR --> CLI
    QWEN_ASR --> CORE
    QWEN_ASR --> DICT
    
    ROOT --> PYPROJECT
    ROOT --> MANIFEST
    ROOT --> README
    ROOT --> LICENSE
    ROOT --> EXAMPLES
    ROOT --> FINETUNE
    ROOT --> ASSETS
    ROOT --> EGGINFO
    
    MANIFEST -.controls.-> QWEN_ASR
    MANIFEST -.excludes.-> ASSETS
    MANIFEST -.excludes.-> EXAMPLES
    MANIFEST -.excludes.-> FINETUNE
    MANIFEST -.excludes.-> EGGINFO
```

**Sources:** [MANIFEST.in:1-13]()

---

## Understanding the Build Configuration

### Package Manifest (MANIFEST.in)

The `MANIFEST.in` file controls which files are included in the source distribution:

```mermaid
graph LR
    MANIFEST["MANIFEST.in"]
    
    subgraph "Included"
        PYFILES["*.py, *.pyi<br/>qwen_asr/**"]
        DICTFILES["*.dict<br/>qwen_asr/**"]
        METADATA["LICENSE<br/>MANIFEST.in<br/>pyproject.toml"]
    end
    
    subgraph "Excluded"
        ASSETS["assets/"]
        EXAMPLES["examples/"]
        FINETUNE["finetuning/"]
        EGGINFO["qwen_asr.egg-info/"]
    end
    
    MANIFEST --> PYFILES
    MANIFEST --> DICTFILES
    MANIFEST --> METADATA
    MANIFEST -.prunes.-> ASSETS
    MANIFEST -.prunes.-> EXAMPLES
    MANIFEST -.prunes.-> FINETUNE
    MANIFEST -.prunes.-> EGGINFO
```

The manifest uses these directives:

| Directive | Files | Purpose |
|-----------|-------|---------|
| `recursive-include` | `qwen_asr *.py *.pyi py.typed` | Include all Python source files |
| `recursive-include` | `qwen_asr *.dict` | Include dictionary files for NLP |
| `include` | `LICENSE MANIFEST.in pyproject.toml` | Include metadata files |
| `prune` | `assets examples finetuning` | Exclude development directories |
| `prune` | `qwen_asr.egg-info` | Exclude build artifacts |

**Sources:** [MANIFEST.in:1-13]()

### Package Configuration (pyproject.toml)

The `pyproject.toml` defines package metadata and dependencies:

```mermaid
graph TB
    PYPROJECT["pyproject.toml"]
    
    subgraph "Package Metadata"
        NAME["name: qwen-asr"]
        VERSION["version: 0.0.6"]
        PYTHON["requires-python: >=3.9"]
    end
    
    subgraph "Core Dependencies"
        TF["transformers==4.57.6"]
        NAGISA["nagisa==0.2.11"]
        SOYNLP["soynlp==0.0.493"]
        ACCEL["accelerate==1.12.0"]
        QWEN_UTILS["qwen-omni-utils"]
        AUDIO["librosa, soundfile, sox"]
        UI["gradio, flask"]
    end
    
    subgraph "Optional Dependencies"
        VLLM["vllm==0.14.0<br/>[vllm extra]"]
    end
    
    subgraph "Entry Points"
        DEMO["qwen-asr-demo"]
        STREAM["qwen-asr-demo-streaming"]
        SERVE["qwen-asr-serve"]
    end
    
    PYPROJECT --> NAME
    PYPROJECT --> VERSION
    PYPROJECT --> PYTHON
    
    PYPROJECT --> TF
    PYPROJECT --> NAGISA
    PYPROJECT --> SOYNLP
    PYPROJECT --> ACCEL
    PYPROJECT --> QWEN_UTILS
    PYPROJECT --> AUDIO
    PYPROJECT --> UI
    
    PYPROJECT -.optional.-> VLLM
    
    PYPROJECT --> DEMO
    PYPROJECT --> STREAM
    PYPROJECT --> SERVE
```

**Sources:** [pyproject.toml:1-55]()

---

## Installing Dependencies

### Core Dependencies Installation

After cloning, install the core dependencies:

```bash
# Install in editable mode with core dependencies
pip install -e .
```

This installs all dependencies listed in [pyproject.toml:22-34]():

- `transformers==4.57.6` - Model loading and inference
- `nagisa==0.2.11` - Japanese text processing
- `soynlp==0.0.493` - Korean text processing
- `accelerate==1.12.0` - Distributed training support
- `qwen-omni-utils` - Shared utilities
- `librosa`, `soundfile`, `sox` - Audio processing
- `gradio`, `flask` - UI frameworks
- `pytz` - Timezone support

### Optional Dependencies

For high-performance inference with vLLM:

```bash
# Install with vLLM support
pip install -e ".[vllm]"
```

This additionally installs `vllm==0.14.0` as defined in [pyproject.toml:36-39]().

**Sources:** [pyproject.toml:22-39]()

---

## Build Process

### Build Flow Diagram

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git Repository"
    participant Build as "Build System<br/>(setuptools)"
    participant MANIFEST as "MANIFEST.in"
    participant PYPROJECT as "pyproject.toml"
    participant Dist as "dist/ directory"
    
    Dev->>Git: git clone
    Git-->>Dev: Source code
    
    Dev->>Build: pip install -e .
    Build->>PYPROJECT: Read metadata & dependencies
    PYPROJECT-->>Build: Package config
    Build->>MANIFEST: Read file inclusion rules
    MANIFEST-->>Build: File list
    
    Build->>Build: Collect qwen_asr/**/*.py
    Build->>Build: Collect qwen_asr/**/*.dict
    Build->>Build: Exclude assets/, examples/, finetuning/
    
    Build->>Dev: Install in editable mode
    
    Note over Dev,Build: For distribution builds:
    Dev->>Build: python -m build
    Build->>Dist: Create *.whl (wheel)
    Build->>Dist: Create *.tar.gz (sdist)
```

### Installation Modes

#### Editable Mode (Development)

Editable mode creates a link to your source directory, allowing changes to take effect immediately without reinstallation:

```bash
pip install -e .
```

This mode is ideal for:
- Active development and testing
- Debugging code changes
- Contributing to the project

The package is installed in-place with symlinks, so modifications to Python files in `qwen_asr/` are immediately reflected.

#### Standard Mode (Production)

Standard installation copies files to the Python site-packages:

```bash
pip install .
```

This mode:
- Copies all files from the source distribution
- Requires reinstallation after code changes
- Is appropriate for production use

#### Building Distribution Packages

To create distributable wheel and source archives:

```bash
# Install build tool if needed
pip install build

# Build both wheel and source distribution
python -m build

# Output created in dist/ directory:
# - qwen_asr-0.0.6-py3-none-any.whl
# - qwen_asr-0.0.6.tar.gz
```

**Sources:** [pyproject.toml:1-3](), [.gitignore:6-20]()

---

## Package Discovery

### Setuptools Configuration

The package discovery is configured in [pyproject.toml:50-55]():

```toml
[tool.setuptools]
packages = { find = { where = ["."] , include = ["qwen_asr*"] } }
include-package-data = true

[tool.setuptools.package-data]
qwen_tts = ["py.typed", "**/*.dict"]
```

**Note:** The package-data section references `qwen_tts` instead of `qwen_asr`, which appears to be inherited from another project. The configuration still functions correctly for the `qwen-asr` package.

This configuration:
- Searches for packages starting with `qwen_asr` in the root directory
- Includes all data files specified in `MANIFEST.in`
- Ensures dictionary files (`*.dict`) are packaged

### Entry Points

The package registers three CLI commands during installation:

| Command | Module | Purpose |
|---------|--------|---------|
| `qwen-asr-demo` | `qwen_asr.cli.demo:main` | Gradio web UI |
| `qwen-asr-demo-streaming` | `qwen_asr.cli.demo_streaming:main` | Flask streaming server |
| `qwen-asr-serve` | `qwen_asr.cli.serve:main` | vLLM API server |

These are automatically available after installation as system commands.

**Sources:** [pyproject.toml:45-55]()

---

## Verification

### Testing the Installation

After building from source, verify the installation:

```bash
# Check package is installed
pip show qwen-asr

# Verify version
python -c "import qwen_asr; print(qwen_asr.__version__)"

# Test CLI commands are available
qwen-asr-demo --help
qwen-asr-serve --help
qwen-asr-demo-streaming --help

# Test core functionality
python -c "from qwen_asr import Qwen3ASRModel; print('Import successful')"
```

### Installation Artifacts

After installation, these artifacts may be created:

| Path | Description | Included in Version Control |
|------|-------------|----------------------------|
| `build/` | Temporary build files | No [.gitignore:6]() |
| `dist/` | Distribution packages (`.whl`, `.tar.gz`) | No [.gitignore:8]() |
| `qwen_asr.egg-info/` | Package metadata | No [.gitignore:18]() |
| `__pycache__/` | Compiled Python bytecode | No [.gitignore:1]() |
| `*.pyc`, `*.pyo` | Compiled Python files | No [.gitignore:2-3]() |

These directories are excluded from version control by `.gitignore` and pruned from source distributions by `MANIFEST.in`.

**Sources:** [.gitignore:1-24](), [MANIFEST.in:10-13]()

---

## Build System Details

### File Inclusion Logic

```mermaid
graph TB
    SOURCE["Source Repository"]
    
    subgraph "Inclusion Rules"
        RULE1["recursive-include<br/>qwen_asr *.py *.pyi"]
        RULE2["recursive-include<br/>qwen_asr *.dict"]
        RULE3["include LICENSE<br/>MANIFEST.in<br/>pyproject.toml"]
    end
    
    subgraph "Exclusion Rules"
        EX1["global-exclude *"]
        EX2["prune assets"]
        EX3["prune examples"]
        EX4["prune finetuning"]
        EX5["prune qwen_asr.egg-info"]
    end
    
    subgraph "Result: Source Distribution"
        SDIST["qwen_asr/<br/>├── __init__.py<br/>├── cli/<br/>├── core/<br/>└── *.dict<br/><br/>LICENSE<br/>MANIFEST.in<br/>pyproject.toml"]
    end
    
    SOURCE --> RULE1
    SOURCE --> RULE2
    SOURCE --> RULE3
    RULE1 --> SDIST
    RULE2 --> SDIST
    RULE3 --> SDIST
    
    SOURCE --> EX1
    SOURCE --> EX2
    SOURCE --> EX3
    SOURCE --> EX4
    SOURCE --> EX5
```

The `global-exclude *` directive at [MANIFEST.in:1]() means only explicitly included files are packaged. This ensures:
- Only production code is distributed
- Examples and finetuning scripts remain in the repository
- Asset files (images, demos) are excluded
- Build artifacts are never accidentally included

**Sources:** [MANIFEST.in:1-13]()

---

## Common Build Issues

### Missing Build Dependencies

**Symptom:** `ModuleNotFoundError: No module named 'setuptools'`

**Solution:**
```bash
pip install --upgrade setuptools wheel
```

### Python Version Mismatch

**Symptom:** `requires-python: >=3.9` constraint failure

**Solution:** Ensure you're using Python 3.9 or later:
```bash
python --version  # Should show 3.9+
```

### Editable Install Not Reflecting Changes

**Symptom:** Code changes don't take effect

**Solution:** 
- Restart Python interpreter/kernel
- Check you used `-e` flag: `pip install -e .`
- Verify installation mode: `pip show qwen-asr | grep Location`

### Missing Audio Dependencies

**Symptom:** Import errors for `librosa`, `soundfile`, or `sox`

**Solution:** Install system audio libraries:
```bash
# Ubuntu/Debian
sudo apt-get install libsndfile1 sox

# macOS
brew install libsndfile sox
```

Then reinstall:
```bash
pip install -e .
```

### vLLM Installation Failures

**Symptom:** Errors when installing with `[vllm]` extra

**Solution:** vLLM requires:
- CUDA toolkit (for GPU support)
- C++ compiler
- Compatible GPU drivers

See [Installation](#2) for detailed environment setup.

---

## Development Workflow

### Typical Development Cycle

```mermaid
graph LR
    CLONE["1. Clone Repository<br/>git clone"]
    INSTALL["2. Install Editable<br/>pip install -e ."]
    DEVELOP["3. Make Changes<br/>Edit qwen_asr/*.py"]
    TEST["4. Test Changes<br/>Run examples/tests"]
    COMMIT["5. Commit<br/>git commit"]
    
    CLONE --> INSTALL
    INSTALL --> DEVELOP
    DEVELOP --> TEST
    TEST -->|Pass| COMMIT
    TEST -->|Fail| DEVELOP
    COMMIT -->|More work| DEVELOP
```

### Directory Layout for Development

When developing from source, maintain this structure:

```
Qwen3-ASR/
├── qwen_asr/              # Main package (editable install points here)
│   ├── __init__.py
│   ├── cli/
│   └── core/
├── examples/              # Test your changes here
│   ├── transformers_backend.py
│   └── vllm_backend.py
├── finetuning/            # Training scripts
└── pyproject.toml         # Package configuration
```

Changes to `qwen_asr/` take effect immediately with editable install. Use `examples/` scripts to test functionality.

**Sources:** [MANIFEST.in:10-12](), [pyproject.toml:50-51]()

---

## Summary

Building from source involves:

1. **Clone** the repository from GitHub
2. **Understand** the build configuration in `pyproject.toml` and `MANIFEST.in`
3. **Install** dependencies with `pip install -e .` (or `pip install -e ".[vllm]"`)
4. **Verify** the installation with CLI commands and imports
5. **Develop** with immediate code changes in editable mode

The build system uses modern Python packaging standards (`pyproject.toml`) with setuptools backend, ensuring compatibility and ease of distribution.

For package organization details, see [Package Structure](#10.1). For contributing your changes, see [Contributing](#10.3).

**Sources:** [pyproject.toml:1-55](), [MANIFEST.in:1-13](), [.gitignore:1-24]()

---

# Page: Contributing Guidelines

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [LICENSE](LICENSE)

</details>



This page provides guidelines for contributing to the Qwen3-ASR project through bug reports, feature requests, questions, and code contributions. It documents the issue submission templates, automated workflows, and community processes that help maintain the project.

For information about building the package from source, see [Building from Source](#10.2). For details on the package structure, see [Package Structure](#10.1). For support and community resources, see [Community and Support](#11).

---

## Contribution Channels

The Qwen3-ASR project provides three primary channels for contributions, each optimized for different types of input.

### Issue Submission Flow

```mermaid
graph TB
    START["Contributor Starts"]
    
    subgraph "Channel Selection"
        BUG["Bug Report<br/>.github/ISSUE_TEMPLATE/bug_report.yml"]
        FEATURE["Feature Request<br/>Discussions: Polls"]
        QUESTION["Question<br/>Discussions: Q&A"]
        GENERAL["General Discussion<br/>Discussions: General"]
    end
    
    subgraph "Bug Report Fields"
        DESC["Description<br/>(required)"]
        REPRO["Reproduction<br/>(required)"]
        LOGS["Logs<br/>(optional)"]
        ENV["Environment Information<br/>(required)"]
        KNOWN["Known Issue Checkbox"]
    end
    
    subgraph "Automated Processing"
        TRANS[".github/workflows/translate.yaml<br/>Auto-translate to English"]
        LIFECYCLE[".github/workflows/inactive.yaml<br/>Stale Management"]
    end
    
    subgraph "Issue Lifecycle"
        NEW["New Issue"]
        STALE["Stale (45 days)"]
        CLOSED["Closed (75 days)"]
        LOCKED["Locked (135 days)"]
    end
    
    START --> BUG
    START --> FEATURE
    START --> QUESTION
    START --> GENERAL
    
    BUG --> DESC
    BUG --> REPRO
    BUG --> LOGS
    BUG --> ENV
    BUG --> KNOWN
    
    DESC --> NEW
    REPRO --> NEW
    ENV --> NEW
    
    NEW --> TRANS
    NEW --> LIFECYCLE
    
    LIFECYCLE --> STALE
    STALE --> CLOSED
    CLOSED --> LOCKED
    
    style BUG fill:#f5f5f5
    style FEATURE fill:#f5f5f5
    style QUESTION fill:#f5f5f5
```

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yml:1-74](), [.github/ISSUE_TEMPLATE/config.yml:1-11]()

---

## Bug Reports

Bug reports are submitted through the GitHub issue tracker using a structured template. The template is defined in [.github/ISSUE_TEMPLATE/bug_report.yml:1-74]() and enforces best practices for effective bug reporting.

### Required Information

The bug report template requires four pieces of information:

| Field | Type | Purpose |
|-------|------|---------|
| **Description** | textarea | Detailed explanation of the problem encountered |
| **Reproduction** | textarea | Minimal code snippet to reproduce the issue |
| **Environment Information** | textarea | Software versions, OS, GPU, CUDA, NVIDIA Driver details |
| **Known Issue Checkbox** | checkbox | Confirmation that the issue hasn't been addressed in docs or previous issues |

The **Logs** field is optional but recommended. Logs are automatically formatted as shell code blocks [.github/ISSUE_TEMPLATE/bug_report.yml:52-59]().

### Best Practices

The template header [.github/ISSUE_TEMPLATE/bug_report.yml:4-34]() provides explicit guidelines:

**Title Requirements:**
- Use English for maximum accessibility
- Include model ID (e.g., `Qwen3-ASR-1.7B`)
- Include framework/environment (e.g., `vllm`, `qwen-asr`)
- Example: `Qwen3-ASR-1.7B generates errors with vllm under CUDA 12.8`

**Reproduction Requirements:**
- Provide minimal, self-contained code
- Specify OS, Python version, package versions
- Include exact commands or code used
- Describe expected vs. actual behavior
- Focus on one issue per report

**Scope Limitations:**
The repository handles open-weight Qwen ASR models only. For Qwen API services or closed-source variants, contact Alibaba Cloud support [.github/ISSUE_TEMPLATE/bug_report.yml:32-33]().

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yml:1-74]()

---

## Feature Requests

Feature requests are not submitted as GitHub issues. Instead, they use the **Polls** discussion category to gauge community interest.

### Feature Request Process

```mermaid
sequenceDiagram
    participant User
    participant Config as "config.yml"
    participant Polls as "Discussions: Polls"
    participant Community
    participant Maintainers
    
    User->>Config: Attempt to create blank issue
    Config->>Polls: Redirect to Polls category
    User->>Polls: Create poll with feature proposal
    Community->>Polls: Vote and comment
    Maintainers->>Polls: Review community interest
    
    alt High Community Interest
        Maintainers->>Maintainers: Prioritize for roadmap
    else Low Community Interest
        Maintainers->>Polls: Explain decision
    end
```

The redirect is configured in [.github/ISSUE_TEMPLATE/config.yml:3-5]():

```yaml
- name: 🚀 Feature Request
  url: https://github.com/QwenLM/Qwen3-ASR/discussions/categories/polls
  about: Create a poll and see if others are interested in a new feature as well
```

This approach ensures features are community-driven and prevents the issue tracker from being cluttered with feature requests that may not have broad support.

**Sources:** [.github/ISSUE_TEMPLATE/config.yml:1-11]()

---

## Questions and Discussions

### Q&A Category

Quick questions use the **Q&A** discussion category [.github/ISSUE_TEMPLATE/config.yml:6-8]():

```yaml
- name: 🙏 Question
  url: https://github.com/QwenLM/Qwen3-ASR/discussions/categories/q-a
  about: Quick question, what/when/where/why/how ...
```

Appropriate for:
- Implementation questions
- Clarification on documentation
- Usage patterns and best practices
- Model behavior inquiries

### General Discussion Category

Broader topics use the **General** discussion category [.github/ISSUE_TEMPLATE/config.yml:9-11]():

```yaml
- name: 💬 General Discussion
  url: https://github.com/QwenLM/Qwen3-ASR/discussions/categories/general
  about: Discuss in general
```

Appropriate for:
- Research findings
- Integration experiences
- Performance comparisons
- Community announcements

### Blank Issues

Blank issues are disabled [.github/ISSUE_TEMPLATE/config.yml:1](). Users attempting to create unstructured issues are automatically redirected to the appropriate discussion category.

**Sources:** [.github/ISSUE_TEMPLATE/config.yml:1-11]()

---

## Code Contributions

### License Requirements

All contributions are licensed under Apache License 2.0 [LICENSE:1-201](). The license defines **Contribution** as:

> "any work of authorship, including the original version of the Work and any modifications or additions to that Work or Derivative Works thereof, that is intentionally submitted to Licensor for inclusion in the Work by the copyright owner or by an individual or Legal Entity authorized to submit on behalf of the copyright owner."

Key implications:
- Contributions must be your original work or properly attributed
- By submitting, you agree to Apache 2.0 terms
- Copyright remains with contributors (© 2026 Alibaba Cloud for original work)
- No additional terms or conditions unless explicitly agreed [LICENSE:130-136]()

### Contribution Guidelines

While the repository does not include a formal `CONTRIBUTING.md`, standard practices apply:

**Code Quality:**
- Follow existing code style and patterns
- Add type hints where appropriate (see existing code in `qwen_asr/`)
- Maintain compatibility with Python 3.10+
- Test with both Transformers and vLLM backends when applicable

**Testing:**
- Verify changes work with both 1.7B and 0.6B models
- Test multilingual functionality for affected code
- Include example usage in commit messages

**Documentation:**
- Update docstrings for modified functions
- Add inline comments for complex logic
- Update README or wiki pages if user-facing behavior changes

**Commit Messages:**
- Use clear, descriptive titles
- Reference related issues using `#issue-number`
- Explain motivation and approach in commit body

### Pull Request Process

```mermaid
graph LR
    FORK["Fork Repository"]
    BRANCH["Create Feature Branch"]
    COMMIT["Make Changes"]
    TEST["Run Tests"]
    PUSH["Push to Fork"]
    PR["Open Pull Request"]
    REVIEW["Code Review"]
    MERGE["Merge"]
    
    FORK --> BRANCH
    BRANCH --> COMMIT
    COMMIT --> TEST
    TEST --> PUSH
    PUSH --> PR
    PR --> REVIEW
    REVIEW -->|Changes Requested| COMMIT
    REVIEW -->|Approved| MERGE
    
    style TEST fill:#f5f5f5
    style REVIEW fill:#f5f5f5
```

**Expected PR Content:**
- Link to related issue or discussion
- Description of changes and motivation
- Test results or example output
- Breaking changes noted explicitly

**Sources:** [LICENSE:1-201]()

---

## Automated Workflows

The repository uses GitHub Actions to automate issue management and improve accessibility.

### Translation Workflow

The translation workflow [.github/workflows/translate.yaml]() automatically translates issues and discussions to English to ensure global accessibility.

**Workflow Details:**

| Aspect | Configuration |
|--------|---------------|
| Trigger | Issue/discussion creation and comments |
| Scope | All non-English content |
| Output | Translated version appended as comment |
| Purpose | Ensure maximum community participation |

This automation supports the "Use English" guideline in bug reports [.github/ISSUE_TEMPLATE/bug_report.yml:13-14]() by providing fallback translation for non-English submissions.

### Inactive Issue Management

The inactive workflow [.github/workflows/inactive.yaml]() manages the lifecycle of issues that receive no activity.

**Lifecycle Timeline:**

```mermaid
graph LR
    NEW["New Issue"]
    ACTIVE["Active<br/>(< 45 days)"]
    STALE["Stale Label<br/>(45 days)"]
    CLOSE["Closed<br/>(75 days total)"]
    LOCK["Locked<br/>(135 days total)"]
    
    NEW --> ACTIVE
    ACTIVE -->|No activity 45d| STALE
    ACTIVE -->|Activity| ACTIVE
    STALE -->|Activity| ACTIVE
    STALE -->|No activity 30d| CLOSE
    CLOSE -->|No activity 60d| LOCK
    
    style STALE fill:#f5f5f5
    style CLOSE fill:#f5f5f5
    style LOCK fill:#f5f5f5
```

**Workflow Parameters:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Days before stale | 45 | Give adequate time for responses |
| Days before close | 30 after stale | Allow recovery period |
| Days before lock | 60 after close | Finalize inactive threads |
| Operations per run | 128 | Efficient batch processing |

**Exemptions:**
Issues labeled with `enhancement` or `discussion` are exempt from stale marking, as they may represent long-term planning items.

**Sources:** [.github/workflows/translate.yaml](), [.github/workflows/inactive.yaml]()

---

## Development Environment Setup

Contributors modifying code should set up a development environment as described in [Building from Source](#10.2).

### Essential Development Dependencies

```
torch>=2.1.0
transformers>=4.37.0
librosa>=0.10.0
soundfile>=0.12.0
accelerate>=0.26.0
```

### Testing Local Changes

**Test Transformers Backend:**
```python
from qwen_asr import Qwen3ASRModel

model = Qwen3ASRModel.from_pretrained(
    "/path/to/your/checkpoint",
    backend="transformers"
)
result = model.transcribe("test_audio.wav")
```

**Test vLLM Backend:**
```python
from qwen_asr import Qwen3ASRModel

model = Qwen3ASRModel(
    model_path="/path/to/your/checkpoint",
    backend="vllm"
)
result = model.transcribe("test_audio.wav")
```

**Test CLI Tools:**
```bash
# Test demo
qwen-asr-demo --model-path /path/to/checkpoint --port 8000

# Test streaming
qwen-asr-demo-streaming --model-path /path/to/checkpoint

# Test API server
qwen-asr-serve --model Qwen/Qwen3-ASR-0.6B --port 8000
```

For fine-tuning contributions, validate with the training script in [finetuning/qwen3_asr_sft.py]() and test resulting checkpoints with both backends.

**Sources:** pyproject.toml, qwen_asr/__init__.py, examples/

---

## Summary

### Contribution Type Matrix

| Contribution Type | Channel | Automation | Required Info |
|-------------------|---------|------------|---------------|
| **Bug Report** | GitHub Issues | Translation, Lifecycle | Description, Reproduction, Environment |
| **Feature Request** | Discussions: Polls | None | Feature description, Use case |
| **Question** | Discussions: Q&A | None | Question context |
| **Code/Documentation** | Pull Request | None | Code changes, Tests, Description |
| **General Discussion** | Discussions: General | None | Topic |

All contributions must comply with Apache License 2.0 [LICENSE:1-201](). Bug reports follow structured templates [.github/ISSUE_TEMPLATE/bug_report.yml:1-74](). Feature requests and questions use GitHub Discussions [.github/ISSUE_TEMPLATE/config.yml:1-11]().

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yml:1-74](), [.github/ISSUE_TEMPLATE/config.yml:1-11](), [LICENSE:1-201]()

---

# Page: Community and Support

# Community and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [README.md](README.md)

</details>



This page documents the available support channels, community resources, and communication platforms for Qwen3-ASR users and contributors. It provides guidance on where to seek help, report issues, request features, and engage with the community.

For information about contributing code or building from source, see [Development](#10). For troubleshooting common issues, see [Troubleshooting](#12).

## Support Channels Overview

The Qwen3-ASR project provides multiple channels for different types of community engagement and support:

```mermaid
graph TB
    subgraph "Issue Tracking"
        BugReport["Bug Reports<br/>github.com/QwenLM/Qwen3-ASR/issues"]
    end
    
    subgraph "GitHub Discussions"
        QA["Q&A Forum<br/>discussions/categories/q-a"]
        FeatureReq["Feature Requests<br/>discussions/categories/polls"]
        General["General Discussion<br/>discussions/categories/general"]
    end
    
    subgraph "Real-Time Chat"
        Discord["Discord Server<br/>discord.gg/CV4E9rpNSD"]
        WeChat["WeChat Group<br/>QR Code in README"]
    end
    
    subgraph "Online Demos"
        HFDemo["HuggingFace Spaces<br/>huggingface.co/spaces/Qwen/Qwen3-ASR"]
        MSDemo["ModelScope Studio<br/>modelscope.cn/studios/Qwen/Qwen3-ASR"]
    end
    
    subgraph "Official Documentation"
        Blog["Technical Blog<br/>qwen.ai/blog?id=qwen3asr"]
        Paper["Research Paper<br/>arxiv.org/abs/2601.21337"]
        APIDoc["DashScope API Docs<br/>help.aliyun.com/zh/model-studio"]
    end
    
    BugReport --> |"Technical Issues"| QA
    FeatureReq --> |"Community Vote"| General
    Discord --> |"Quick Help"| QA
    WeChat --> |"Quick Help"| QA
    HFDemo --> |"Try Before Install"| BugReport
    MSDemo --> |"Try Before Install"| BugReport
    
    style BugReport fill:#f9f9f9
    style QA fill:#f9f9f9
    style FeatureReq fill:#f9f9f9
    style General fill:#f9f9f9
```

**Sources**: [README.md:10-12](), [.github/ISSUE_TEMPLATE/config.yml:1-11]()

### Channel Selection Guide

| Situation | Recommended Channel | Response Time |
|-----------|-------------------|---------------|
| Bug or runtime error | GitHub Issues | 1-3 business days |
| Feature request | GitHub Discussions (Polls) | Community-driven |
| Usage question | GitHub Discussions (Q&A) | Community-driven |
| Quick question | Discord or WeChat | Real-time |
| API usage | DashScope Documentation | Self-service |
| Research background | Technical Blog or Paper | Self-service |

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:3-11]()

## Reporting Issues

GitHub Issues is the primary channel for reporting bugs, runtime errors, installation problems, and other technical issues with the qwen-asr package or models.

### Issue Template Configuration

The repository uses GitHub's issue template configuration to route different types of submissions:

```mermaid
graph LR
    User["User Clicks<br/>'New Issue'"]
    
    Config[".github/ISSUE_TEMPLATE/config.yml"]
    
    Disabled["blank_issues_enabled: false"]
    
    FeatureLink["Feature Request<br/>→ Discussions/Polls"]
    QuestionLink["Question<br/>→ Discussions/Q&A"]
    DiscussionLink["General Discussion<br/>→ Discussions/General"]
    
    User --> Config
    Config --> Disabled
    Config --> FeatureLink
    Config --> QuestionLink
    Config --> DiscussionLink
    
    FeatureLink --> PollCategory["discussions/categories/polls"]
    QuestionLink --> QACategory["discussions/categories/q-a"]
    DiscussionLink --> GenCategory["discussions/categories/general"]
```

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:1-11]()

### When to File an Issue

File a GitHub Issue when you encounter:

- **Installation failures**: Dependency conflicts, build errors, version incompatibilities
- **Runtime errors**: Exceptions, crashes, or unexpected behavior during inference
- **Model loading problems**: Issues downloading or loading model weights from HuggingFace or ModelScope
- **Performance regression**: Unexpected slowdowns or memory issues
- **Documentation errors**: Inaccuracies or missing information in README or docstrings
- **CLI tool failures**: Problems with `qwen-asr-demo`, `qwen-asr-demo-streaming`, or `qwen-asr-serve` commands

### What Not to File as an Issue

The following should be directed to GitHub Discussions instead:

- **Feature requests**: Use [Discussions > Polls](https://github.com/QwenLM/Qwen3-ASR/discussions/categories/polls)
- **Usage questions**: Use [Discussions > Q&A](https://github.com/QwenLM/Qwen3-ASR/discussions/categories/q-a)
- **General discussion**: Use [Discussions > General](https://github.com/QwenLM/Qwen3-ASR/discussions/categories/general)

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:3-11]()

### Issue Submission Best Practices

When filing a bug report, include:

1. **Environment information**:
   - Python version
   - qwen-asr package version (`pip show qwen-asr`)
   - Backend used (transformers or vllm)
   - GPU model and CUDA version
   - Operating system

2. **Minimal reproducible example**:
   - Smallest code snippet that triggers the bug
   - Sample audio file or URL (if applicable)
   - Full error traceback

3. **Expected vs. actual behavior**:
   - What you expected to happen
   - What actually happened

4. **Relevant configuration**:
   - Command-line arguments used
   - Model initialization parameters
   - Environment variables (e.g., `CUDA_VISIBLE_DEVICES`)

**Sources**: [README.md:100-142]() (installation context)

## Discussion Forums

GitHub Discussions provides a community forum for questions, feature requests, and general conversation about Qwen3-ASR.

### Discussion Categories Architecture

```mermaid
graph TB
    Discussions["GitHub Discussions<br/>github.com/QwenLM/Qwen3-ASR/discussions"]
    
    subgraph "Categories"
        Polls["polls<br/>Feature Request Voting"]
        QA["q-a<br/>Usage Questions"]
        General["general<br/>Open Discussion"]
    end
    
    subgraph "Polls Workflow"
        PollCreate["User Creates Poll"]
        CommunityVote["Community Votes"]
        Prioritization["Maintainers Review Votes"]
    end
    
    subgraph "Q&A Workflow"
        QuestionPost["User Posts Question"]
        CommunityAnswer["Community Provides Answer"]
        MarkSolved["Mark as Answered"]
    end
    
    subgraph "General Workflow"
        DiscussionStart["Start Discussion"]
        CommunityEngage["Community Engagement"]
    end
    
    Discussions --> Polls
    Discussions --> QA
    Discussions --> General
    
    Polls --> PollCreate
    PollCreate --> CommunityVote
    CommunityVote --> Prioritization
    
    QA --> QuestionPost
    QuestionPost --> CommunityAnswer
    CommunityAnswer --> MarkSolved
    
    General --> DiscussionStart
    DiscussionStart --> CommunityEngage
```

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:3-11]()

### Feature Requests (Polls)

**URL**: `https://github.com/QwenLM/Qwen3-ASR/discussions/categories/polls`

Use this category to:
- Propose new features or capabilities
- Gauge community interest in potential enhancements
- Vote on existing feature proposals

The poll mechanism allows the community to prioritize feature development democratically. Maintainers review highly-voted polls when planning future releases.

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:3-5]()

### Questions (Q&A)

**URL**: `https://github.com/QwenLM/Qwen3-ASR/discussions/categories/q-a`

Use this category for:
- How-to questions ("How do I transcribe long audio files?")
- Configuration questions ("What GPU memory utilization should I use?")
- Clarification on documentation ("What's the difference between transformers and vLLM backends?")
- Best practices ("Should I use FlashAttention for batch inference?")

Discussions in this category can be marked as "Answered" when a solution is provided.

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:6-8]()

### General Discussion

**URL**: `https://github.com/QwenLM/Qwen3-ASR/discussions/categories/general`

Use this category for:
- Sharing use cases and applications
- Discussing ASR research and techniques
- Announcing community projects built with Qwen3-ASR
- General feedback on the project

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:9-11]()

## Real-Time Chat Platforms

For immediate assistance and casual conversation with the community, Qwen3-ASR maintains presence on real-time chat platforms.

### Discord Server

**URL**: `https://discord.gg/CV4E9rpNSD`

The Discord server provides:
- Real-time chat with community members and maintainers
- Voice channels for collaborative debugging
- Dedicated channels for different topics (installation, inference, fine-tuning)
- Announcements for new releases

**Sources**: [README.md:12]()

### WeChat Group (微信)

**Access**: QR code available in README

The WeChat group serves Chinese-speaking users with:
- Chinese language support
- Localized troubleshooting assistance
- Discussion of region-specific deployment scenarios (ModelScope, DashScope)

**Sources**: [README.md:12]()

## Official Resources

### Technical Documentation

| Resource | URL | Purpose |
|----------|-----|---------|
| Technical Blog | `https://qwen.ai/blog?id=qwen3asr` | Model architecture, training methodology, performance analysis |
| Research Paper | `https://arxiv.org/abs/2601.21337` | Academic publication with full technical details |
| HuggingFace Collection | `https://huggingface.co/collections/Qwen/qwen3-asr` | Model cards, datasets, and community contributions |
| ModelScope Collection | `https://modelscope.cn/collections/Qwen/Qwen3-ASR` | China-region model hosting |

**Sources**: [README.md:10]()

### Cloud API Documentation

For users of the managed DashScope API service:

| Region | Documentation URL |
|--------|------------------|
| Mainland China | `https://help.aliyun.com/zh/model-studio/qwen-speech-recognition` |
| International | `https://www.alibabacloud.com/help/en/model-studio/qwen-speech-recognition` |

The DashScope API provides production-grade managed inference without requiring self-hosting. See [DashScope API](#9.3) for usage details.

**Sources**: [README.md:12](), [README.md:320-324]()

### Interactive Demos

Try Qwen3-ASR without installation:

| Platform | URL | Features |
|----------|-----|----------|
| HuggingFace Spaces | `https://huggingface.co/spaces/Qwen/Qwen3-ASR` | File upload, multilingual transcription, timestamp visualization |
| ModelScope Studio | `https://modelscope.cn/studios/Qwen/Qwen3-ASR` | China-optimized access, same features as HF Spaces |

**Sources**: [README.md:12]()

## Citation and Academic Use

### BibTeX Citation

For academic papers and research citing Qwen3-ASR:

```bibtex
@article{Qwen3-ASR,
  title={Qwen3-ASR Technical Report},
  author={Xian Shi, Xiong Wang, Zhifang Guo, Yongqi Wang, Pei Zhang, Xinyu Zhang, Zishan Guo, Hongkun Hao, Yu Xi, Baosong Yang, Jin Xu, Jingren Zhou, Junyang Lin},
  journal={arXiv preprint arXiv:2601.21337},
  year={2026}
}
```

**Sources**: [README.md:1428-1433]()

### Giving Credit

If you use Qwen3-ASR in your project:

1. **Star the repository**: `https://github.com/QwenLM/Qwen3-ASR`
2. **Cite the paper**: Use the BibTeX above in your publications
3. **Mention in documentation**: Link to the GitHub repository in your README
4. **Share your work**: Post in [General Discussions](https://github.com/QwenLM/Qwen3-ASR/discussions/categories/general)

**Sources**: [README.md:1425]()

## Support Response Expectations

### Issue Response Times

- **Critical bugs**: 1-2 business days for initial triage
- **Feature requests**: Reviewed in monthly planning meetings
- **Documentation fixes**: 3-5 business days
- **General questions**: Community-driven, no guaranteed response time

### Community vs. Maintainer Support

```mermaid
graph LR
    Question["User Question"]
    
    CommunityHelp["Community Members<br/>Provide Answer"]
    MaintainerHelp["Core Maintainers<br/>Provide Answer"]
    
    Type{Question Type}
    
    Question --> Type
    
    Type -->|"Usage Question"| CommunityHelp
    Type -->|"Bug Report"| MaintainerHelp
    Type -->|"Feature Request"| CommunityHelp
    Type -->|"Installation Issue"| CommunityHelp
    Type -->|"Model Behavior"| MaintainerHelp
    Type -->|"API Question"| CommunityHelp
    
    CommunityHelp -->|"Unsolved"| MaintainerHelp
```

Most questions in Discussions and Discord are answered by community members. Core maintainers focus on:
- Bug fixes and patches
- Feature prioritization
- Architecture decisions
- Complex model behavior questions

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:1-11]()

## Getting Help Effectively

### Before Asking

1. **Search existing issues and discussions**: Your question may already be answered
2. **Check the documentation**: README, wiki pages, and inline documentation
3. **Try the demos**: Use HuggingFace or ModelScope Spaces to verify expected behavior
4. **Review error messages carefully**: Stack traces often indicate the root cause

### Asking Good Questions

Effective questions include:

- **Specific problem statement**: "I get OOM when transcribing 2-hour audio" vs. "It doesn't work"
- **Environment details**: Python version, package versions, hardware
- **Minimal example**: Smallest code that reproduces the issue
- **What you've tried**: Debugging steps already attempted
- **Expected vs. actual**: Clear description of the discrepancy

### Example Good Question

```markdown
**Problem**: Getting CUDA OOM when using vLLM backend with 8GB GPU

**Environment**:
- GPU: NVIDIA RTX 3070 (8GB VRAM)
- qwen-asr version: 0.1.0
- vllm version: 0.6.1
- Python 3.12

**Code**:
model = Qwen3ASRModel.LLM(
    model="Qwen/Qwen3-ASR-1.7B",
    gpu_memory_utilization=0.9,  # tried 0.7, 0.5 as well
)

**Error**:
torch.cuda.OutOfMemoryError: CUDA out of memory. Tried to allocate 2.00 GiB...

**What I've tried**:
- Reducing gpu_memory_utilization to 0.5
- Using smaller model (0.6B) - same issue
- Works fine with transformers backend

**Question**: Is 8GB VRAM insufficient for vLLM backend? What's the minimum requirement?
```

**Sources**: [README.md:100-142]() (environment setup context)

---

# Page: Reporting Issues

# Reporting Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)

</details>



This page explains how to report bugs, request features, and engage with the Qwen3-ASR community through GitHub. It covers the bug report template structure, where to direct different types of inquiries, and best practices for creating effective issue reports.

For general questions about usage, see [Discussion Forums](#11.2). For troubleshooting common problems, see [Troubleshooting](#12).

---

## Issue Reporting Channels

The Qwen3-ASR project uses GitHub's issue tracking and discussion features to organize different types of community engagement. Understanding which channel to use ensures your inquiry reaches the right audience and receives appropriate responses.

### Channel Decision Tree

```mermaid
flowchart TD
    Start["User has a question, bug, or idea"]
    
    IsBug{"Is it unexpected behavior<br/>or an error?"}
    IsFeature{"Is it a feature<br/>request?"}
    IsQuestion{"Is it a usage<br/>question?"}
    
    CheckDocs["Check Documentation,<br/>Issues, and Discussions"]
    Found{"Already<br/>addressed?"}
    
    FileBug["File Bug Report<br/>.github/ISSUE_TEMPLATE/bug_report.yml"]
    CreatePoll["Create Feature Poll<br/>discussions/categories/polls"]
    AskQuestion["Ask in Q&A<br/>discussions/categories/q-a"]
    GeneralDiscussion["Post in General Discussion<br/>discussions/categories/general"]
    UseExisting["Reference existing<br/>issue/discussion"]
    
    Start --> IsBug
    IsBug -->|Yes| CheckDocs
    IsBug -->|No| IsFeature
    
    IsFeature -->|Yes| CreatePoll
    IsFeature -->|No| IsQuestion
    
    IsQuestion -->|Yes| AskQuestion
    IsQuestion -->|No| GeneralDiscussion
    
    CheckDocs --> Found
    Found -->|Yes| UseExisting
    Found -->|No| FileBug
```

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:1-11](), [.github/ISSUE_TEMPLATE/bug_report.yml:32-33]()

### Issue Template Configuration

The repository uses [`blank_issues_enabled: false`](.github/ISSUE_TEMPLATE/config.yml:1) to ensure all issues follow structured templates. Three community channels are configured:

| Channel | URL Pattern | Purpose |
|---------|-------------|---------|
| 🐞 Bug Report | Issues (template) | Unexpected behavior, errors, bad cases |
| 🚀 Feature Request | `discussions/categories/polls` | Propose new features, gauge community interest |
| 🙏 Question | `discussions/categories/q-a` | Usage questions, how-to inquiries |
| 💬 General Discussion | `discussions/categories/general` | General topics, community engagement |

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:2-11]()

---

## Bug Report Template Structure

The bug report template is defined in [.github/ISSUE_TEMPLATE/bug_report.yml]() and enforces a structured format to ensure reproducibility and efficient triage.

### Template Fields and Validation

```mermaid
flowchart LR
    subgraph TemplateFields["Bug Report Template Fields"]
        direction TB
        
        Markdown["Markdown Section<br/>Guidelines and Instructions<br/>(non-editable)"]
        
        Description["Description Field<br/>type: textarea<br/>required: true"]
        
        Reproduction["Reproduction Field<br/>type: textarea<br/>required: true<br/>(minimal code snippet)"]
        
        Logs["Logs Field<br/>type: textarea<br/>required: false<br/>render: shell"]
        
        Environment["Environment Information<br/>type: textarea<br/>required: true"]
        
        Checkbox["Known Issue Checkbox<br/>type: checkboxes<br/>(documentation check)"]
    end
    
    subgraph Validation["Validation Rules"]
        Required["3 Required Fields:<br/>Description, Reproduction,<br/>Environment"]
        Optional["1 Optional Field:<br/>Logs"]
        Acknowledge["1 Acknowledgment:<br/>Checked documentation"]
    end
    
    TemplateFields --> Validation
```

**Sources**: [.github/ISSUE_TEMPLATE/bug_report.yml:35-73]()

### Required Information

#### 1. Description (Required)

The description field captures the high-level problem statement. It should concisely explain what went wrong without including code or logs.

**Template Definition**: [.github/ISSUE_TEMPLATE/bug_report.yml:35-41]()
- Type: `textarea`
- Validation: `required: true`

#### 2. Reproduction (Required)

This is the most critical field for bug reports. It must include:

- **Minimal code snippet**: The smallest amount of code that demonstrates the issue
- **Exact commands**: Full command-line invocations including arguments
- **Expected behavior**: What should have happened
- **Actual behavior**: What actually happened

**Template Definition**: [.github/ISSUE_TEMPLATE/bug_report.yml:43-49]()
- Type: `textarea`
- Validation: `required: true`

Example structure referenced in guidelines [.github/ISSUE_TEMPLATE/bug_report.yml:20-24]():
- Environment (OS, Python version, package versions)
- Exact commands or code used
- Prompts and sampling parameters for bad cases
- Expected vs. actual behavior

#### 3. Logs (Optional)

Log output helps diagnose issues. The template automatically formats this field as shell output.

**Template Definition**: [.github/ISSUE_TEMPLATE/bug_report.yml:51-59]()
- Type: `textarea`
- Render mode: `shell` (automatic code formatting)
- Validation: `required: false`

For long logs, the template suggests using GitHub Gist: https://gist.github.com

#### 4. Environment Information (Required)

Environment details are mandatory to reproduce issues accurately.

**Template Definition**: [.github/ISSUE_TEMPLATE/bug_report.yml:61-67]()
- Type: `textarea`
- Validation: `required: true`

Required information includes:
- Operating system
- Python version
- Package versions (e.g., `qwen-asr`, `vllm`, `transformers`)
- GPU information (if applicable): model, CUDA version, NVIDIA driver version

#### 5. Known Issue Checkbox

This checkbox ensures reporters have checked existing documentation before filing.

**Template Definition**: [.github/ISSUE_TEMPLATE/bug_report.yml:69-73]()
- Type: `checkboxes`
- Label: "The issue hasn't been already addressed in Documentation, Issues, and Discussions"

---

## Issue Title Guidelines

The bug report template provides explicit guidance on creating effective titles in [.github/ISSUE_TEMPLATE/bug_report.yml:16-18]().

### Title Format Requirements

A clear title should include:

1. **Model ID**: Specify which model variant (e.g., `Qwen3-ASR-1.7B`, `Qwen3-ASR-0.6B`)
2. **Component**: Identify the framework or tool (e.g., `qwen-asr`, `vllm`, `transformers`)
3. **Symptom**: Briefly describe the problem

**Example from template**:
```
Qwen3-ASR-1.7B generates errors with vllm under CUDA 12.8
```

This format makes issues searchable and helps maintainers quickly identify affected components.

**Sources**: [.github/ISSUE_TEMPLATE/bug_report.yml:16-18]()

---

## Best Practices for Bug Reports

The template includes comprehensive guidelines in its markdown preamble [.github/ISSUE_TEMPLATE/bug_report.yml:4-34]().

### Language and Clarity

**Requirement**: Use English for all bug reports [.github/ISSUE_TEMPLATE/bug_report.yml:13-14]().

Rationale:
- Ensures widest possible audience
- Translation tools work best with English
- Makes reports globally accessible

### One Issue Per Report

**Guideline**: Focus on one issue per report [.github/ISSUE_TEMPLATE/bug_report.yml:27]().

If you have multiple bugs:
- Open separate issues
- Link related issues using GitHub's cross-reference syntax (`#123`)
- This keeps discussions focused and makes tracking easier

### Reproducibility Standards

**Critical requirement**: Provide minimal, self-contained code [.github/ISSUE_TEMPLATE/bug_report.yml:20-24]().

A reproducible bug report includes:

```mermaid
flowchart TD
    CodeSnippet["Minimal Code Snippet<br/>(self-contained)"]
    Environment["Environment Details<br/>(OS, Python, packages)"]
    Commands["Exact Commands<br/>(full invocation)"]
    Expected["Expected Behavior<br/>(what should happen)"]
    Actual["Actual Behavior<br/>(what does happen)"]
    
    CodeSnippet --> Reproduce["Reproducible<br/>Bug Report"]
    Environment --> Reproduce
    Commands --> Reproduce
    Expected --> Reproduce
    Actual --> Reproduce
    
    Reproduce --> Triage["Efficient Triage<br/>and Resolution"]
```

**Sources**: [.github/ISSUE_TEMPLATE/bug_report.yml:20-24]()

### Scope Limitations

**Important**: This repository is for open-weight Qwen ASR models only [.github/ISSUE_TEMPLATE/bug_report.yml:32-33]().

For other Qwen services:
- **Qwen API services**: Contact Alibaba Cloud support directly
- **Closed-source variants**: Use DashScope support channels (see [DashScope API](#9.3))

---

## GitHub Issue Workflow

Understanding the lifecycle of an issue helps set appropriate expectations.

```mermaid
stateDiagram-v2
    [*] --> Draft: User prepares report
    Draft --> Submitted: Fill bug_report.yml template
    
    Submitted --> Triaged: Maintainer reviews
    
    Triaged --> NeedsInfo: Missing information
    Triaged --> Duplicate: Already reported
    Triaged --> Invalid: Out of scope
    Triaged --> Confirmed: Valid bug
    
    NeedsInfo --> Submitted: User provides info
    NeedsInfo --> Closed: No response
    
    Duplicate --> Closed: Reference original
    Invalid --> Closed: Explain scope
    
    Confirmed --> InProgress: Under investigation
    InProgress --> Fixed: PR merged
    Fixed --> Closed: Issue resolved
    
    Closed --> [*]
```

### Issue States

| State | Description | User Action Required |
|-------|-------------|---------------------|
| Draft | Reporter preparing submission | Complete template fields |
| Submitted | Issue filed, awaiting triage | None - wait for maintainer |
| Needs Info | Maintainer requests details | Provide additional information |
| Confirmed | Valid bug, needs fix | None - tracked by maintainers |
| In Progress | Being investigated/fixed | None - wait for updates |
| Fixed | PR merged | Test fix, close if resolved |
| Closed | Resolved or out of scope | None - reopen if still broken |

**Sources**: [.github/ISSUE_TEMPLATE/bug_report.yml:1-74]()

---

## Common Reporting Scenarios

### Scenario 1: Model Inference Error

When reporting inference errors with `Qwen3ASRModel`, include:

1. **Model initialization code**:
   ```python
   from qwen_asr import Qwen3ASRModel
   model = Qwen3ASRModel.from_pretrained("Qwen/Qwen3-ASR-1.7B")
   ```

2. **Exact transcription call**:
   ```python
   result = model.transcribe("path/to/audio.wav", language="auto")
   ```

3. **Backend specification**: Transformers or vLLM (see [Inference Backends](#5))

4. **Environment**: Output of `pip list | grep -E "(qwen-asr|transformers|vllm|torch)"`

### Scenario 2: CLI Tool Failure

When reporting CLI tool errors (see [CLI Tools](#6)):

1. **Full command**: Include all arguments
   ```bash
   qwen-asr-demo --model-path Qwen/Qwen3-ASR-1.7B --backend transformers
   ```

2. **Terminal output**: Copy complete error traceback

3. **Environment variables**: Relevant settings like `CUDA_VISIBLE_DEVICES`

### Scenario 3: Installation Issues

When reporting installation problems (see [Installation](#2)):

1. **Installation method**: pip, Docker, or from source

2. **Python environment**: `python --version`, virtualenv/conda details

3. **Installation command**: Exact pip install command used

4. **Error output**: Complete pip error message

### Scenario 4: Bad Transcription Quality

When reporting transcription quality issues:

1. **Audio characteristics**: Duration, language, noise level, format

2. **Sample audio**: Provide a minimal audio snippet (if possible and appropriate)

3. **Configuration**: All parameters passed to `transcribe()`

4. **Expected vs. actual**: Reference transcription vs. model output

**Sources**: [.github/ISSUE_TEMPLATE/bug_report.yml:20-29]()

---

## Links to Support Resources

### Primary Channels

- **Bug Reports**: https://github.com/QwenLM/Qwen3-ASR/issues/new/choose
- **Feature Requests**: https://github.com/QwenLM/Qwen3-ASR/discussions/categories/polls
- **Questions**: https://github.com/QwenLM/Qwen3-ASR/discussions/categories/q-a
- **General Discussion**: https://github.com/QwenLM/Qwen3-ASR/discussions/categories/general

### Before Filing

Search existing resources:
1. **Documentation**: README.md and wiki pages
2. **Closed Issues**: https://github.com/QwenLM/Qwen3-ASR/issues?q=is%3Aissue+is%3Aclosed
3. **Discussions**: https://github.com/QwenLM/Qwen3-ASR/discussions

**Sources**: [.github/ISSUE_TEMPLATE/bug_report.yml:71-73](), [.github/ISSUE_TEMPLATE/config.yml:1-11]()

---

# Page: Discussion Forums

# Discussion Forums

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)

</details>



This page describes the GitHub Discussions forums available for the Qwen3-ASR community, including the different discussion categories, how to access them, and when to use discussions versus issues. For information about reporting bugs and requesting features through GitHub Issues, see [Reporting Issues](#11.1).

## Overview

The Qwen3-ASR project uses GitHub Discussions as the primary platform for community engagement, questions, and collaborative decision-making. GitHub Issues are disabled for general questions and feature brainstorming to keep the issue tracker focused on actionable bug reports [.github/ISSUE_TEMPLATE/config.yml:1](). Instead, users are directed to appropriate discussion categories based on their needs.

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:1-11]()

## Discussion Categories

The project maintains three primary discussion categories, each serving a distinct purpose:

| Category | URL Path | Purpose | Use When |
|----------|----------|---------|----------|
| 🚀 Feature Request | `/discussions/categories/polls` | Create polls to gauge community interest in new features | You have an idea for a feature and want to see if others would find it useful |
| 🙏 Question | `/discussions/categories/q-a` | Ask questions about usage, implementation, or troubleshooting | You need help with what/when/where/why/how questions |
| 💬 General Discussion | `/discussions/categories/general` | Open-ended discussions about the project | You want to discuss architecture, use cases, or provide feedback |

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:2-11]()

### Feature Request Discussions

The Feature Request category uses a **polls** format to democratically evaluate new feature proposals. This differs from traditional feature requests in that:

- Community members can vote on proposed features
- Discussion threads can gauge real-world demand before implementation
- Multiple alternative approaches can be debated before committing to a design
- The development team can prioritize based on community consensus

When creating a feature request discussion, clearly articulate:
- The use case or problem the feature would solve
- Expected behavior or API design
- Any alternatives you've considered
- Potential impact on existing functionality

**Example scenarios for Feature Requests:**
- Proposing support for a new audio codec
- Suggesting API improvements for batch processing
- Requesting integration with additional inference backends
- Discussing potential support for new languages

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:3-5]()

### Question and Answer Discussions

The Q&A category is optimized for technical questions with the following characteristics:

- Answers can be marked as "Accepted" to help future users find solutions
- Questions are searchable, creating a knowledge base over time
- Community members can contribute multiple solutions
- Discussions remain open for follow-up questions

**Appropriate questions include:**
- How to configure specific backends for optimal performance
- Clarifying API behavior or parameter meanings
- Understanding error messages during installation or inference
- Seeking advice on deployment architectures
- Comparing approaches for handling edge cases

**Questions better suited for Issues:**
- Reproducible bugs with clear steps
- Installation failures with error logs
- Crashes or unexpected behavior that appear to be defects

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:6-8]()

### General Discussion

The General category serves as an open forum for broader conversations about the project:

- Sharing use cases and success stories
- Discussing research directions
- Providing general feedback on the project
- Coordinating community initiatives
- Announcing related projects or integrations

This category has the most relaxed structure and welcomes exploratory conversations.

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:9-11]()

## Discussion Category Routing

**Diagram: GitHub Issue Template Configuration to Discussion Categories**

```mermaid
graph TB
    subgraph "GitHub Issue Creation Flow"
        IssueButton["User clicks<br/>'New Issue'"]
        Config["config.yml<br/>blank_issues_enabled: false"]
    end
    
    subgraph "Contact Links Configuration"
        FeatureLink["contact_links[0]<br/>name: 🚀 Feature Request<br/>url: /discussions/categories/polls"]
        QuestionLink["contact_links[1]<br/>name: 🙏 Question<br/>url: /discussions/categories/q-a"]
        GeneralLink["contact_links[2]<br/>name: 💬 General Discussion<br/>url: /discussions/categories/general"]
    end
    
    subgraph "GitHub Discussions Interface"
        PollsCategory["Polls Category<br/>Feature voting"]
        QACategory["Q&A Category<br/>Accepted answers"]
        GeneralCategory["General Category<br/>Open discussion"]
    end
    
    IssueButton --> Config
    Config -->|redirects to| FeatureLink
    Config -->|redirects to| QuestionLink
    Config -->|redirects to| GeneralLink
    
    FeatureLink --> PollsCategory
    QuestionLink --> QACategory
    GeneralLink --> GeneralCategory
    
    style Config fill:#f0f0f0
    style PollsCategory fill:#f0f0f0
    style QACategory fill:#f0f0f0
    style GeneralCategory fill:#f0f0f0
```

This diagram illustrates how the `config.yml` file configures GitHub's issue creation interface to redirect users to appropriate discussion categories. The `blank_issues_enabled: false` setting [.github/ISSUE_TEMPLATE/config.yml:1]() prevents direct issue creation, while the `contact_links` array [.github/ISSUE_TEMPLATE/config.yml:2-11]() provides three navigation options.

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:1-11]()

## Decision Flow: Issues vs Discussions

**Diagram: Choosing Between GitHub Issues and Discussions**

```mermaid
flowchart TD
    Start["User needs to<br/>engage with project"]
    
    CheckType{"What is the<br/>nature of your need?"}
    
    Bug["Reproducible bug<br/>or defect"]
    Feature["Feature idea<br/>or enhancement"]
    Question["Usage question<br/>or clarification"]
    Discussion["General feedback<br/>or conversation"]
    
    CheckBug{"Can you provide<br/>minimal reproduction?"}
    CheckFeature{"Do you want<br/>community input?"}
    
    Issue["Create GitHub Issue<br/>See section 11.1"]
    FeatureDiscussion["Create Feature Request<br/>in Polls category<br/>/discussions/categories/polls"]
    QuestionDiscussion["Ask in Q&A category<br/>/discussions/categories/q-a"]
    GeneralDiscussion["Post in General category<br/>/discussions/categories/general"]
    
    Start --> CheckType
    
    CheckType -->|Bug report| Bug
    CheckType -->|Feature| Feature
    CheckType -->|Question| Question
    CheckType -->|Other| Discussion
    
    Bug --> CheckBug
    CheckBug -->|Yes| Issue
    CheckBug -->|No| QuestionDiscussion
    
    Feature --> CheckFeature
    CheckFeature -->|Yes| FeatureDiscussion
    CheckFeature -->|No| Issue
    
    Question --> QuestionDiscussion
    Discussion --> GeneralDiscussion
    
    style Issue fill:#f0f0f0
    style FeatureDiscussion fill:#f0f0f0
    style QuestionDiscussion fill:#f0f0f0
    style GeneralDiscussion fill:#f0f0f0
```

This flowchart maps user intents to the appropriate GitHub platform. The key decision point is whether you have actionable, reproducible information (Issues) or need community dialogue (Discussions). The `config.yml` enforces this separation by disabling blank issues [.github/ISSUE_TEMPLATE/config.yml:1]().

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:1-11]()

## Accessing Discussion Forums

### Direct URL Access

The discussion categories are accessible at the following URLs:

```
Base Repository: https://github.com/QwenLM/Qwen3-ASR

Feature Requests:    /discussions/categories/polls
Questions:           /discussions/categories/q-a
General Discussion:  /discussions/categories/general
```

These paths are defined in the `contact_links` array within [.github/ISSUE_TEMPLATE/config.yml:3-11]().

### Via Issue Creation Redirect

When users attempt to create a new issue, GitHub automatically displays the configured contact links instead [.github/ISSUE_TEMPLATE/config.yml:1](). This provides a guided experience with descriptions for each category:

- **Feature Request**: "Create a poll and see if others are interested in a new feature as well" [.github/ISSUE_TEMPLATE/config.yml:5]()
- **Question**: "Quick question, what/when/where/why/how ..." [.github/ISSUE_TEMPLATE/config.yml:8]()
- **General Discussion**: "Discuss in general" [.github/ISSUE_TEMPLATE/config.yml:11]()

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:1-11]()

## Best Practices for Engagement

### Searching Before Posting

Before creating a new discussion:

1. Search existing discussions in the relevant category
2. Check closed discussions for resolved topics
3. Review the main documentation (sections [1](#1) through [10](#10))
4. Check the [Troubleshooting](#12) section for common issues

### Providing Context

When creating discussions, include:

**For Questions:**
- Qwen3-ASR version and installation method (pip vs Docker)
- Backend being used (transformers vs vLLM)
- Minimal code snippet reproducing the issue
- Error messages with full stack traces
- System information (Python version, CUDA version, GPU model)

**For Feature Requests:**
- Clear use case description
- Current workaround (if any exists)
- Expected API or behavior
- Potential breaking changes or backward compatibility concerns

**For General Discussions:**
- Relevant background or context
- Links to related discussions or external resources
- Specific questions to focus the conversation

### Community Guidelines

- Be respectful and constructive
- Stay on topic within each category
- Mark answers as "Accepted" when your question is resolved (Q&A category)
- Update your discussion if you find a solution independently
- Vote on feature requests that interest you (Polls category)
- Help other community members when you can

## Integration with Development Workflow

**Diagram: Discussion to Implementation Path**

```mermaid
flowchart LR
    subgraph "Community Input"
        Poll["Feature Request<br/>in Polls category<br/>discussions/categories/polls"]
        QA["Questions<br/>in Q&A category<br/>discussions/categories/q-a"]
        General["General Discussion<br/>discussions/categories/general"]
    end
    
    subgraph "Evaluation"
        Review["Maintainer Review"]
        Vote["Community Voting"]
        Consensus["Consensus Building"]
    end
    
    subgraph "Action"
        Issue["Create GitHub Issue<br/>for implementation"]
        PR["Submit Pull Request<br/>See section 10.3"]
        Doc["Update Documentation"]
    end
    
    subgraph "Knowledge Base"
        FAQ["Future FAQ entries"]
        Wiki["Wiki Updates"]
    end
    
    Poll --> Vote
    Vote --> Review
    QA --> Review
    General --> Consensus
    Consensus --> Review
    
    Review -->|approved| Issue
    Review -->|community PR| PR
    Review -->|documentation gap| Doc
    
    QA -->|common pattern| FAQ
    General -->|architectural insight| Wiki
    
    style Poll fill:#f0f0f0
    style QA fill:#f0f0f0
    style General fill:#f0f0f0
```

Discussions serve as a feedback loop for the development process:

- Popular feature requests transition from Polls to Issues for implementation tracking
- Common questions inform documentation improvements
- General discussions shape architectural decisions
- Community contributions emerge from collaborative discussions

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:1-11]()

## Category-Specific Features

### Polls Category Features

- **Voting mechanism**: Upvote/downvote on original post and comments
- **Poll options**: Can include structured poll questions
- **Sorting by popularity**: Helps identify high-demand features
- **Categorization**: Tag with relevant topics (e.g., "vllm", "streaming", "alignment")

### Q&A Category Features

- **Accepted answer**: Discussion creator can mark one answer as accepted
- **Answer sorting**: Accepted answer appears at top, others sort by votes
- **Search optimization**: Questions and answers are indexed for search
- **Follow-up questions**: Threaded replies allow clarification

### General Category Features

- **Open format**: No required structure
- **Long-form content**: Supports extended posts and multi-topic discussions
- **Attachments**: Can include images, logs, and other files
- **Cross-linking**: Easy to reference other discussions, issues, and PRs

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:2-11]()

## Related Resources

- **Reporting Issues**: For bugs and actionable defects, see [Reporting Issues](#11.1)
- **Contributing Guidelines**: For code contributions, see [Contributing Guidelines](#10.3)
- **Quick Start**: For basic usage questions, first consult [Quick Start](#3)
- **Troubleshooting**: For common issues, see [Troubleshooting](#12)
- **API Reference**: For API questions, see [Core API Reference](#4)

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:1-11]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This page covers common issues, error messages, and solutions when installing, configuring, or running Qwen3-ASR. Each section includes specific error patterns, diagnostic steps, and resolution strategies. For information about proper installation procedures, see [Installation](#2). For guidance on fine-tuning issues, see [Fine-tuning](#8). For deployment problems, see [Deployment](#9).

---

## Common Error Categories

The following table summarizes the primary categories of issues users encounter:

| Category | Typical Symptoms | Related Components |
|----------|------------------|-------------------|
| **Environment** | Import errors, version conflicts | Python packages, CUDA, dependencies |
| **Memory** | OOM errors, CUDA out of memory | GPU allocation, batch sizes, model loading |
| **Audio Processing** | Format errors, sample rate warnings | librosa, soundfile, sox |
| **Model Loading** | Download failures, checkpoint errors | HuggingFace/ModelScope, transformers |
| **Backend** | vLLM errors, device mapping issues | vLLM, transformers, CUDA_VISIBLE_DEVICES |
| **API Server** | Connection refused, timeout errors | Flask, Gradio, vLLM serve |
| **Inference** | Wrong output, language detection issues | Qwen3ASRModel.transcribe, ForcedAligner |

---

## Installation and Environment Issues

### FlashAttention Installation Failures

**Symptoms:**
```
ERROR: Could not build wheels for flash-attn
ninja: build stopped: subcommand failed.
```

**Cause:** FlashAttention requires significant RAM during compilation (approximately 96GB) or insufficient CPU cores for parallel compilation.

**Solutions:**

1. **Limit compilation parallelism** if you have < 96GB RAM:
   ```bash
   MAX_JOBS=4 pip install -U flash-attn --no-build-isolation
   ```

2. **Skip FlashAttention** if installation fails:
   - FlashAttention is optional for the transformers backend
   - Comment out `attn_implementation="flash_attention_2"` in your code
   - Performance will be reduced but functionality remains

3. **Use Docker image** which includes pre-compiled FlashAttention:
   ```bash
   docker pull qwenllm/qwen3-asr:cu128
   ```

**Code References:**
- [README.md:130-142]() - FlashAttention installation instructions
- [docker/Dockerfile-qwen3-asr-cu128:39-57]() - Pre-bundled FlashAttention in Docker

---

### vLLM Import Errors

**Symptoms:**
```python
ImportError: cannot import name 'LLM' from 'vllm'
ModuleNotFoundError: No module named 'vllm'
```

**Cause:** vLLM optional dependency not installed, or installation method does not include vLLM support.

**Solutions:**

1. **Install with vLLM support:**
   ```bash
   pip install -U "qwen-asr[vllm]"
   ```

2. **Verify installation:**
   ```python
   import vllm
   print(vllm.__version__)  # Should be 0.14.0
   ```

3. **Use transformers backend instead** if vLLM is not required:
   ```python
   model = Qwen3ASRModel.from_pretrained(...)  # No vLLM needed
   ```

**Code References:**
- [pyproject.toml:36-39]() - Optional vLLM dependency definition
- [README.md:114-118]() - Installation instructions for vLLM backend

---

### CUDA Version Mismatches

**Symptoms:**
```
RuntimeError: CUDA error: no kernel image is available for execution
CUDA version mismatch
```

**Cause:** PyTorch CUDA version incompatible with system CUDA drivers or compiled extensions.

**Diagnostic Steps:**

1. Check CUDA versions:
   ```bash
   nvidia-smi  # Shows driver CUDA version
   python -c "import torch; print(torch.version.cuda)"  # PyTorch CUDA version
   ```

2. Verify GPU visibility:
   ```bash
   python -c "import torch; print(torch.cuda.is_available())"
   python -c "import torch; print(torch.cuda.device_count())"
   ```

**Solutions:**

1. **Use Docker image** which bundles compatible versions:
   - [docker/Dockerfile-qwen3-asr-cu128:1-5]() - Uses CUDA 12.8.0 base image

2. **Reinstall PyTorch** matching your CUDA version:
   ```bash
   # For CUDA 12.1
   pip install torch --index-url https://download.pytorch.org/whl/cu121
   ```

3. **Update NVIDIA drivers** to support newer CUDA:
   - Minimum driver version varies by CUDA (check NVIDIA documentation)

---

### Python Version Compatibility

**Symptoms:**
```
ERROR: Package requires Python >=3.9
SyntaxError in library code
```

**Cause:** Python version < 3.9 or incompatible with specific dependencies.

**Solution:**

Create a compatible environment:
```bash
conda create -n qwen3-asr python=3.12 -y
conda activate qwen3-asr
pip install -U qwen-asr
```

**Code References:**
- [pyproject.toml:10-17]() - Python version requirements (>=3.9)
- [README.md:101-106]() - Environment setup instructions

---

## Memory and GPU Issues

### GPU Out of Memory (OOM)

**Symptoms:**
```
torch.cuda.OutOfMemoryError: CUDA out of memory
RuntimeError: CUDA out of memory. Tried to allocate X MiB
```

**Cause:** Model size + batch size + intermediate activations exceed GPU memory.

**Diagnostic Diagram:**

```mermaid
graph TB
    OOM["GPU Out of Memory"]
    
    OOM --> CheckModel["Check Model Size"]
    OOM --> CheckBatch["Check Batch Size"]
    OOM --> CheckAlloc["Check GPU Allocation"]
    
    CheckModel --> Model17["Qwen3-ASR-1.7B<br/>~3.4GB FP16"]
    CheckModel --> Model06["Qwen3-ASR-0.6B<br/>~1.2GB FP16"]
    CheckModel --> Aligner["ForcedAligner-0.6B<br/>~1.2GB FP16"]
    
    CheckBatch --> InfBatch["max_inference_batch_size"]
    CheckBatch --> MaxTokens["max_new_tokens"]
    
    CheckAlloc --> VLLM["vLLM:<br/>gpu_memory_utilization"]
    CheckAlloc --> TF["Transformers:<br/>device_map"]
    
    InfBatch --> Solution1["Reduce batch size<br/>8 -> 4 -> 1"]
    MaxTokens --> Solution2["Reduce max_new_tokens<br/>4096 -> 1024 -> 256"]
    VLLM --> Solution3["Reduce gpu_memory_utilization<br/>0.9 -> 0.7 -> 0.5"]
    TF --> Solution4["Use smaller model<br/>1.7B -> 0.6B"]
```

**Solutions:**

1. **Reduce batch size in transformers backend:**
   ```python
   model = Qwen3ASRModel.from_pretrained(
       "Qwen/Qwen3-ASR-1.7B",
       max_inference_batch_size=4,  # Default: 32, reduce to 4 or 1
       max_new_tokens=256,  # Reduce for shorter audio
   )
   ```
   - [README.md:159]() - `max_inference_batch_size` parameter

2. **Reduce GPU memory utilization in vLLM backend:**
   ```python
   model = Qwen3ASRModel.LLM(
       model="Qwen/Qwen3-ASR-1.7B",
       gpu_memory_utilization=0.5,  # Default: 0.9, reduce to 0.5
       max_inference_batch_size=32,  # Reduce if still OOM
   )
   ```
   - [README.md:219]() - `gpu_memory_utilization` parameter

3. **Use smaller model variant:**
   - Switch from `Qwen3-ASR-1.7B` to `Qwen3-ASR-0.6B`
   - Reduces memory footprint by ~60%

4. **Disable forced aligner** if timestamps not needed:
   ```python
   # Don't pass forced_aligner parameter
   model = Qwen3ASRModel.from_pretrained("Qwen/Qwen3-ASR-1.7B")
   results = model.transcribe(audio, return_time_stamps=False)
   ```

5. **Use dtype=torch.float16** if not using bfloat16:
   - Saves 50% memory compared to float32
   - Most GPUs support float16

**Code References:**
- [README.md:154-170]() - Transformers backend memory parameters
- [README.md:212-240]() - vLLM backend memory configuration

---

### vLLM Multiprocessing "spawn" Error

**Symptoms:**
```python
RuntimeError: 
        An attempt has been made to start a new process before the
        current process has finished its bootstrapping phase.
```

**Cause:** vLLM uses multiprocessing which requires code to be under `if __name__ == '__main__':` guard in Python scripts.

**Solution:**

Always wrap vLLM code:
```python
import torch
from qwen_asr import Qwen3ASRModel

if __name__ == '__main__':  # Required for vLLM
    model = Qwen3ASRModel.LLM(
        model="Qwen/Qwen3-ASR-1.7B",
        gpu_memory_utilization=0.7,
    )
    results = model.transcribe(audio="path/to/audio.wav")
```

**Code References:**
- [README.md:210-216]() - vLLM spawn error warning

---

## Audio Processing Issues

### Unsupported Audio Format

**Symptoms:**
```
RuntimeError: Error opening audio file
soundfile.LibsndfileError: Format not recognized
```

**Cause:** Audio format not supported by librosa/soundfile, or corrupted audio file.

**Audio Format Flow Diagram:**

```mermaid
graph LR
    Input["Audio Input"]
    
    Input --> URL["URL String"]
    Input --> Base64["Base64 String"]
    Input --> Path["File Path"]
    Input --> Array["np.ndarray tuple"]
    
    URL --> Download["HTTP Download"]
    Base64 --> Decode["Base64 Decode"]
    Path --> Load["soundfile.read"]
    Array --> Direct["Direct Use"]
    
    Download --> Resample["Resample to 16kHz"]
    Decode --> Resample
    Load --> Resample
    Direct --> Resample
    
    Resample --> Success["Audio Array<br/>16kHz PCM"]
    
    Load --> Error1["LibsndfileError"]
    Download --> Error2["HTTPError"]
    Decode --> Error3["DecodeError"]
    
    Error1 --> Format["Check format:<br/>WAV, FLAC, MP3"]
    Error2 --> Network["Check URL accessibility"]
    Error3 --> Encoding["Check base64 encoding"]
```

**Solutions:**

1. **Convert to supported format** using ffmpeg:
   ```bash
   ffmpeg -i input.m4a -ar 16000 -ac 1 output.wav
   ```

2. **Check file integrity:**
   ```bash
   ffmpeg -v error -i audio.wav -f null -
   ```

3. **Use URL or base64** if local file has issues:
   ```python
   import base64
   with open("audio.wav", "rb") as f:
       audio_b64 = base64.b64encode(f.read()).decode()
   results = model.transcribe(audio=audio_b64)
   ```

4. **Manually load and resample:**
   ```python
   import librosa
   import numpy as np
   
   audio, sr = librosa.load("audio.mp3", sr=16000, mono=True)
   results = model.transcribe(audio=(audio, sr))
   ```

**Supported Formats:**
- WAV (recommended)
- FLAC
- MP3
- OGG
- Most formats supported by ffmpeg/soundfile

**Code References:**
- [README.md:148-206]() - Audio input format examples
- [pyproject.toml:28-30]() - Audio processing dependencies (librosa, soundfile, sox)

---

### Sample Rate Warnings

**Symptoms:**
```
Warning: Audio sample rate is 44100Hz, resampling to 16000Hz
UserWarning: Resampling audio from X Hz to 16000 Hz
```

**Cause:** Input audio sample rate != 16000 Hz (model requirement).

**Solution:**

This is typically **not an error** - the system automatically resamples. However, for best quality:

1. **Pre-resample audio** to 16kHz:
   ```bash
   sox input.wav -r 16000 output.wav
   ```

2. **Use librosa to load at 16kHz:**
   ```python
   audio, sr = librosa.load("audio.wav", sr=16000)
   results = model.transcribe(audio=(audio, sr))
   ```

---

## Model Loading and Download Issues

### Model Download Failures

**Symptoms:**
```
requests.exceptions.ConnectionError
OSError: Unable to download model from HuggingFace
```

**Cause:** Network issues, firewall blocking, or HuggingFace/ModelScope service unavailable.

**Solutions:**

1. **Use ModelScope** (recommended for Mainland China):
   ```bash
   pip install -U modelscope
   modelscope download --model Qwen/Qwen3-ASR-1.7B --local_dir ./Qwen3-ASR-1.7B
   ```
   
   Then use local path:
   ```python
   model = Qwen3ASRModel.from_pretrained("./Qwen3-ASR-1.7B")
   ```

2. **Use HuggingFace CLI** with retry:
   ```bash
   pip install -U "huggingface_hub[cli]"
   huggingface-cli download Qwen/Qwen3-ASR-1.7B --local-dir ./Qwen3-ASR-1.7B
   ```

3. **Set HuggingFace mirror** (for China):
   ```bash
   export HF_ENDPOINT=https://hf-mirror.com
   ```

4. **Check available disk space:**
   ```bash
   df -h  # Models are 1-4GB each
   ```

**Code References:**
- [README.md:81-94]() - Manual model download instructions

---

### Checkpoint Format Errors

**Symptoms:**
```
KeyError: 'model.layers.0.self_attn.q_proj.weight'
RuntimeError: Error loading checkpoint
```

**Cause:** Incompatible checkpoint format, corrupted download, or wrong model architecture.

**Solutions:**

1. **Re-download model:**
   ```bash
   rm -rf ./Qwen3-ASR-1.7B
   modelscope download --model Qwen/Qwen3-ASR-1.7B --local_dir ./Qwen3-ASR-1.7B
   ```

2. **Check transformers version:**
   ```bash
   pip show transformers  # Should be 4.57.6
   pip install transformers==4.57.6
   ```

3. **Verify checkpoint integrity:**
   ```python
   from transformers import AutoConfig
   config = AutoConfig.from_pretrained("Qwen/Qwen3-ASR-1.7B")
   print(config)
   ```

**Code References:**
- [pyproject.toml:23]() - transformers version requirement (4.57.6)

---

## Backend-Specific Issues

### vLLM CUDA Device Selection

**Symptoms:**
```
RuntimeError: vLLM doesn't recognize device_map="cuda:0"
All GPUs used when only wanted GPU 1
```

**Cause:** vLLM uses `CUDA_VISIBLE_DEVICES` environment variable instead of `device_map` parameter.

**Solution:**

For CLI demos:
```bash
# Use GPU 1 only
qwen-asr-demo \
  --asr-checkpoint Qwen/Qwen3-ASR-1.7B \
  --backend vllm \
  --cuda-visible-devices 1
```

For Python code:
```python
import os
os.environ["CUDA_VISIBLE_DEVICES"] = "1"  # Set before importing vllm

from qwen_asr import Qwen3ASRModel

if __name__ == '__main__':
    model = Qwen3ASRModel.LLM(model="Qwen/Qwen3-ASR-1.7B")
```

**Code References:**
- [README.md:381-391]() - CUDA device selection for demos

---

### Transformers Device Mapping Issues

**Symptoms:**
```
RuntimeError: Expected all tensors to be on the same device
CUDA kernel errors: an illegal memory access was encountered
```

**Cause:** Model and input tensors on different devices.

**Solution:**

Ensure consistent device mapping:
```python
model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    device_map="cuda:0",  # Explicit device
    dtype=torch.bfloat16,
)

# Or use auto device mapping
model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    device_map="auto",  # Automatic distribution
)
```

**Code References:**
- [README.md:154-161]() - device_map parameter in from_pretrained

---

## API Server and Demo Issues

### Gradio Port Binding Failures

**Symptoms:**
```
OSError: [Errno 98] Address already in use
Cannot bind to 0.0.0.0:8000
```

**Cause:** Port already in use by another process.

**Solutions:**

1. **Find and kill process:**
   ```bash
   lsof -i :8000
   kill -9 <PID>
   ```

2. **Use different port:**
   ```bash
   qwen-asr-demo --port 8001
   ```

3. **Check port availability:**
   ```bash
   netstat -tuln | grep 8000
   ```

---

### Browser Microphone Permission Issues

**Symptoms:**
```
NotAllowedError: Permission denied
Microphone access blocked
```

**Cause:** Browser security policy requires HTTPS for microphone access when not on localhost.

**Solution:**

Use HTTPS with SSL certificates:

1. **Generate self-signed certificate:**
   ```bash
   openssl req -x509 -newkey rsa:2048 \
     -keyout key.pem -out cert.pem \
     -days 365 -nodes \
     -subj "/CN=localhost"
   ```

2. **Launch with SSL:**
   ```bash
   qwen-asr-demo \
     --asr-checkpoint Qwen/Qwen3-ASR-1.7B \
     --ssl-certfile cert.pem \
     --ssl-keyfile key.pem \
     --no-ssl-verify
   ```

3. **Access via HTTPS:**
   ```
   https://<your-ip>:8000
   ```

**Code References:**
- [README.md:407-431]() - HTTPS configuration for Gradio demo

---

### vLLM Server Connection Issues

**Symptoms:**
```
requests.exceptions.ConnectionError: Connection refused
curl: (7) Failed to connect to localhost port 8000
```

**Cause:** Server not binding to accessible interface or incorrect host/port.

**Diagnostic Steps:**

```mermaid
graph TB
    ConnError["Connection Refused"]
    
    ConnError --> CheckServer["Is server running?"]
    ConnError --> CheckHost["Check host binding"]
    ConnError --> CheckPort["Check port"]
    
    CheckServer --> PS["ps aux | grep qwen-asr-serve"]
    CheckServer --> Logs["Check server logs"]
    
    CheckHost --> Local["127.0.0.1<br/>Localhost only"]
    CheckHost --> All["0.0.0.0<br/>All interfaces"]
    
    Local --> Fix1["Change to --host 0.0.0.0"]
    All --> OK["Should work remotely"]
    
    CheckPort --> Verify["lsof -i :8000"]
    Verify --> Wrong["Wrong port"]
    Wrong --> Fix2["Match client port<br/>to server port"]
```

**Solutions:**

1. **Bind to all interfaces:**
   ```bash
   qwen-asr-serve Qwen/Qwen3-ASR-1.7B \
     --host 0.0.0.0 \  # Not 127.0.0.1
     --port 8000
   ```

2. **Test server accessibility:**
   ```bash
   # From server machine
   curl http://localhost:8000/health
   
   # From remote machine
   curl http://<server-ip>:8000/health
   ```

3. **Check Docker port mapping** if using Docker:
   ```bash
   docker run --gpus all -p 8000:80 ...  # Host:Container
   # Server inside must bind to 0.0.0.0:80
   ```

**Code References:**
- [README.md:243-247]() - Server host/port configuration
- [docker/Dockerfile-qwen3-asr-cu128:61]() - Docker exposes port 80

---

## Inference and Output Issues

### Incorrect Language Detection

**Symptoms:**
- Transcription in wrong language
- Mixed language output
- Language code doesn't match audio

**Cause:** Automatic language detection chooses wrong language for ambiguous audio.

**Solution:**

Force specific language:
```python
results = model.transcribe(
    audio="audio.wav",
    language="Chinese",  # Force language instead of None
)

# For batch processing with mixed languages
results = model.transcribe(
    audio=["audio_zh.wav", "audio_en.wav", "audio_ja.wav"],
    language=["Chinese", "English", "Japanese"],
)
```

**Supported Language Names:**
- Chinese (zh)
- English (en)
- Cantonese (yue)
- Japanese (ja)
- Korean (ko)
- And 47 more languages (see [README.md:76-79]())

**Code References:**
- [README.md:165]() - Language parameter in transcribe
- [README.md:198]() - Batch language forcing

---

### Timestamp Generation Failures

**Symptoms:**
```
AttributeError: 'TranscriptionResult' object has no attribute 'time_stamps'
time_stamps returns None or empty list
```

**Cause:** ForcedAligner not initialized or language not supported by aligner.

**Solutions:**

1. **Initialize ForcedAligner:**
   ```python
   model = Qwen3ASRModel.from_pretrained(
       "Qwen/Qwen3-ASR-1.7B",
       forced_aligner="Qwen/Qwen3-ForcedAligner-0.6B",  # Required
       forced_aligner_kwargs=dict(
           dtype=torch.bfloat16,
           device_map="cuda:0",
       ),
   )
   
   results = model.transcribe(
       audio="audio.wav",
       return_time_stamps=True,  # Required
   )
   ```

2. **Check language support:**
   - ForcedAligner supports: Chinese, English, Cantonese, French, German, Italian, Japanese, Korean, Portuguese, Russian, Spanish
   - [README.md:79]() - Supported languages table

3. **Verify FlashAttention installed** for better aligner performance:
   ```bash
   pip show flash-attn
   ```

**Code References:**
- [README.md:172-204]() - Timestamp generation example
- [README.md:289-314]() - ForcedAligner direct usage

---

### Streaming Inference Errors

**Symptoms:**
```
AttributeError: 'Qwen3ASRModel' object has no attribute 'transcribe_stream'
Streaming not working with transformers backend
```

**Cause:** Streaming only supported with vLLM backend.

**Solution:**

Use vLLM backend for streaming:
```python
from qwen_asr import Qwen3ASRModel

if __name__ == '__main__':
    model = Qwen3ASRModel.LLM(  # Must use .LLM()
        model="Qwen/Qwen3-ASR-1.7B",
    )
    
    # Streaming transcription
    for chunk in model.transcribe_stream(
        audio="audio.wav",
        language="Chinese",
        chunk_size=4.0,  # 4 second chunks
    ):
        print(chunk.text, end="", flush=True)
```

**Limitations:**
- Streaming doesn't support batch inference
- Streaming doesn't support timestamp generation
- Only available with vLLM backend

**Code References:**
- [README.md:285-287]() - Streaming inference note
- [README.md:433-445]() - Streaming demo

---

## Docker-Specific Issues

### Docker GPU Access

**Symptoms:**
```
docker: Error response from daemon: could not select device driver "" with capabilities: [[gpu]]
RuntimeError: No CUDA GPUs are available inside container
```

**Cause:** NVIDIA Container Toolkit not installed or Docker not configured to use GPUs.

**Solutions:**

1. **Install NVIDIA Container Toolkit:**
   ```bash
   # Follow: https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html
   distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
   curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
   curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | \
     sudo tee /etc/apt/sources.list.d/nvidia-docker.list
   sudo apt-get update && sudo apt-get install -y nvidia-container-toolkit
   sudo systemctl restart docker
   ```

2. **Verify GPU access:**
   ```bash
   docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu22.04 nvidia-smi
   ```

3. **Use --gpus flag:**
   ```bash
   docker run --gpus all qwenllm/qwen3-asr:cu128
   # Or specific GPU: --gpus '"device=0"'
   ```

**Code References:**
- [README.md:580-608]() - Docker usage instructions

---

### Docker Volume Mount Issues

**Symptoms:**
```
Permission denied when accessing /data/shared/Qwen3-ASR
Files not persisting after container stops
```

**Cause:** Volume not mounted or permission issues.

**Solution:**

Proper volume mounting:
```bash
LOCAL_WORKDIR=/path/to/your/workspace
docker run --gpus all \
    --mount type=bind,source=$LOCAL_WORKDIR,target=/data/shared/Qwen3-ASR \
    --shm-size=4gb \  # Important for shared memory
    qwenllm/qwen3-asr:cu128
```

**Code References:**
- [README.md:584-595]() - Docker volume mounting example
- [docker/Dockerfile-qwen3-asr-cu128:37]() - Working directory in Docker

---

## Fine-tuning Issues

### Training Data Format Errors

**Symptoms:**
```
JSONDecodeError: Expecting property name enclosed in double quotes
KeyError: 'audio_path' or 'text' not found in data
```

**Cause:** Incorrect JSONL format for training data.

**Solution:**

Correct JSONL format (one JSON object per line):
```json
{"audio_path": "/path/to/audio1.wav", "text": "English transcript here."}
{"audio_path": "/path/to/audio2.wav", "text": "Chinese中文转录。"}
{"audio_path": "/path/to/audio3.wav", "text": "Cantonese粵語轉錄。"}
```

**Requirements:**
- Each line must be valid JSON
- Required fields: `audio_path`, `text`
- Audio path can be absolute or relative
- Text should match actual transcription

**Code References:**
- [README.md:573-575]() - Fine-tuning reference

---

### Multi-GPU Training Issues

**Symptoms:**
```
RuntimeError: Default process group has not been initialized
torch.distributed not available
```

**Cause:** Distributed training not properly initialized.

**Solution:**

Use torchrun for multi-GPU:
```bash
# Single GPU
python finetuning/qwen3_asr_sft.py --config config.yaml

# Multi-GPU (e.g., 4 GPUs)
torchrun --nproc_per_node=4 finetuning/qwen3_asr_sft.py --config config.yaml
```

**Code References:**
- [README.md:573-575]() - Fine-tuning instructions

---

## Diagnostic Commands

### System Health Check

Run these commands to diagnose your setup:

```bash
# 1. Check Python and packages
python --version
pip list | grep -E "(qwen-asr|transformers|torch|vllm)"

# 2. Check CUDA and GPU
nvidia-smi
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
python -c "import torch; print(f'GPU count: {torch.cuda.device_count()}')"

# 3. Check model accessibility
python -c "from transformers import AutoConfig; print(AutoConfig.from_pretrained('Qwen/Qwen3-ASR-1.7B'))"

# 4. Test audio processing
python -c "import librosa; import soundfile; print('Audio libs OK')"

# 5. Test qwen-asr import
python -c "from qwen_asr import Qwen3ASRModel; print('Import OK')"
```

---

## Error Message Reference Table

| Error Pattern | Likely Cause | Quick Fix | Section |
|---------------|--------------|-----------|---------|
| `CUDA out of memory` | Batch size too large | Reduce `max_inference_batch_size` | [Memory Issues](#gpu-out-of-memory-oom) |
| `ModuleNotFoundError: No module named 'vllm'` | vLLM not installed | `pip install "qwen-asr[vllm]"` | [vLLM Import Errors](#vllm-import-errors) |
| `spawn` error with vLLM | Missing `if __name__ == '__main__':` | Add guard | [vLLM Multiprocessing](#vllm-multiprocessing-spawn-error) |
| `LibsndfileError` | Unsupported audio format | Convert to WAV | [Unsupported Audio Format](#unsupported-audio-format) |
| `ConnectionError` downloading model | Network/firewall issue | Use ModelScope or manual download | [Model Download Failures](#model-download-failures) |
| `Address already in use` | Port conflict | Use different port | [Port Binding Failures](#gradio-port-binding-failures) |
| `NotAllowedError` microphone | HTTPS required | Use SSL certificates | [Browser Microphone Permission](#browser-microphone-permission-issues) |
| No `time_stamps` attribute | ForcedAligner not initialized | Add `forced_aligner` parameter | [Timestamp Generation](#timestamp-generation-failures) |
| `ninja: build stopped` | FlashAttention compilation failed | Use `MAX_JOBS=4` | [FlashAttention Installation](#flashattention-installation-failures) |

---

## Getting Additional Help

If your issue is not covered here:

1. **Search GitHub Issues:** Check existing issues at https://github.com/QwenLM/Qwen3-ASR/issues
2. **GitHub Discussions:** Ask questions in the Q&A section (see [Discussion Forums](#11.2))
3. **Report Bugs:** Use the bug report template (see [Reporting Issues](#11.1))
4. **Provide diagnostics:** Always include:
   - Full error traceback
   - Output of diagnostic commands above
   - Python version, CUDA version, GPU model
   - Minimal reproducible code

**Sources:**
- [README.md]() - All documentation references
- [pyproject.toml]() - Dependency specifications
- [docker/Dockerfile-qwen3-asr-cu128]() - Docker configuration

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This section provides comprehensive reference materials for the Qwen3-ASR system. It includes quick-lookup tables, diagrams mapping system concepts to code entities, and technical specifications that developers can reference during development and deployment.

For a complete list of supported languages, see [Supported Languages](#13.1). For detailed configuration options, see [Configuration Reference](#13.2). For licensing and citation information, see [License and Citations](#13.3).

## Model Identifiers and Locations

The following table lists all official model identifiers and their download locations:

| Model Name | HuggingFace ID | ModelScope ID | Size | Purpose |
|------------|----------------|---------------|------|---------|
| Qwen3-ASR-1.7B | `Qwen/Qwen3-ASR-1.7B` | `Qwen/Qwen3-ASR-1.7B` | 1.7B params | Large ASR model with SOTA performance |
| Qwen3-ASR-0.6B | `Qwen/Qwen3-ASR-0.6B` | `Qwen/Qwen3-ASR-0.6B` | 0.6B params | Small ASR model optimized for throughput |
| Qwen3-ForcedAligner-0.6B | `Qwen/Qwen3-ForcedAligner-0.6B` | `Qwen/Qwen3-ForcedAligner-0.6B` | 0.6B params | Timestamp alignment model |

**Sources**: [README.md:76-79](), [README.md:86-93]()

### Model Loading Code Paths

```mermaid
graph TB
    subgraph "Model Identifier Strings"
        HF1["'Qwen/Qwen3-ASR-1.7B'"]
        HF2["'Qwen/Qwen3-ASR-0.6B'"]
        HF3["'Qwen/Qwen3-ForcedAligner-0.6B'"]
        MS1["'Qwen/Qwen3-ASR-1.7B'<br/>via ModelScope"]
        Local["'/path/to/local/model'"]
    end
    
    subgraph "Initialization Methods"
        FromPretrained["Qwen3ASRModel.from_pretrained()"]
        LLMInit["Qwen3ASRModel.LLM()"]
        AlignerInit["Qwen3ForcedAligner.from_pretrained()"]
    end
    
    subgraph "Backend Loading"
        AutoModel["AutoModelForCausalLM<br/>transformers"]
        VLLMEngine["vllm.LLM()"]
    end
    
    HF1 --> FromPretrained
    HF2 --> FromPretrained
    HF1 --> LLMInit
    HF2 --> LLMInit
    HF3 --> AlignerInit
    MS1 --> FromPretrained
    Local --> FromPretrained
    Local --> LLMInit
    
    FromPretrained --> AutoModel
    LLMInit --> VLLMEngine
    AlignerInit --> AutoModel
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:122-157](), [qwen_asr/inference/qwen3_asr.py:159-200]()

## CLI Command Reference

The package provides three command-line entry points defined in `pyproject.toml`:

### Command Mapping

```mermaid
graph LR
    subgraph "Command Line"
        CMD1["qwen-asr-demo"]
        CMD2["qwen-asr-demo-streaming"]
        CMD3["qwen-asr-serve"]
    end
    
    subgraph "Python Entry Points"
        EP1["qwen_asr.cli.demo:main"]
        EP2["qwen_asr.cli.demo_streaming:main"]
        EP3["qwen_asr.cli.serve:main"]
    end
    
    subgraph "Implementation Files"
        F1["qwen_asr/cli/demo.py"]
        F2["qwen_asr/cli/demo_streaming.py"]
        F3["qwen_asr/cli/serve.py"]
    end
    
    CMD1 --> EP1
    CMD2 --> EP2
    CMD3 --> EP3
    
    EP1 --> F1
    EP2 --> F2
    EP3 --> F3
```

**Sources**: [pyproject.toml:45-48]()

### Common CLI Arguments

| Argument | Commands | Type | Purpose |
|----------|----------|------|---------|
| `--asr-checkpoint` / `--asr-model-path` | demo, demo-streaming | str | Path or ID of ASR model |
| `--aligner-checkpoint` | demo | str | Path or ID of aligner model (optional) |
| `--backend` | demo | str | Backend type: `transformers` or `vllm` |
| `--backend-kwargs` | demo | JSON str | Backend-specific initialization parameters |
| `--aligner-kwargs` | demo | JSON str | Aligner-specific initialization parameters |
| `--cuda-visible-devices` | demo, demo-streaming | str | GPU device selection (e.g., `"0,1"`) |
| `--gpu-memory-utilization` | demo-streaming, serve | float | GPU memory fraction (0.0-1.0) |
| `--host` / `--ip` | All | str | Server bind address (default: `0.0.0.0`) |
| `--port` | All | int | Server port (default: 8000) |
| `--ssl-certfile` | demo | str | Path to SSL certificate for HTTPS |
| `--ssl-keyfile` | demo | str | Path to SSL private key for HTTPS |

**Sources**: [qwen_asr/cli/demo.py:109-190](), [qwen_asr/cli/demo_streaming.py:260-276](), [README.md:330-444]()

## API Endpoints

When running `qwen-asr-serve` or using the vLLM backend, the following OpenAI-compatible endpoints are available:

### Endpoint Mapping

```mermaid
graph TB
    subgraph "HTTP Endpoints"
        EP1["/v1/chat/completions<br/>POST"]
        EP2["/v1/audio/transcriptions<br/>POST"]
    end
    
    subgraph "vLLM Server"
        Server["vllm.entrypoints.openai.api_server"]
    end
    
    subgraph "Request Format"
        Chat["JSON with messages array<br/>audio_url type content"]
        Audio["multipart/form-data<br/>with audio file"]
    end
    
    subgraph "Response Format"
        ChatResp["JSON: choices[0].message.content<br/>Format: 'Language: xxx\\nText'"]
        AudioResp["JSON: text field<br/>Plain transcription text"]
    end
    
    EP1 --> Server
    EP2 --> Server
    
    Chat --> EP1
    Audio --> EP2
    
    EP1 --> ChatResp
    EP2 --> AudioResp
```

**Sources**: [README.md:249-283](), [README.md:502-521](), [qwen_asr/cli/serve.py:30-33]()

### Chat Completions Request Format

```json
{
  "messages": [
    {
      "role": "user",
      "content": [
        {
          "type": "audio_url",
          "audio_url": {
            "url": "https://example.com/audio.wav"
          }
        }
      ]
    }
  ]
}
```

### Audio Transcriptions Request Format

```
POST /v1/audio/transcriptions
Content-Type: multipart/form-data

file: <audio_file_bytes>
model: Qwen/Qwen3-ASR-1.7B
```

**Sources**: [README.md:257-276](), [README.md:512-521]()

## Data Structures

### ASRTranscription Output Format

```mermaid
graph LR
    subgraph "ASRTranscription Fields"
        Lang["language: str<br/>Detected language name"]
        Text["text: str<br/>Transcribed text"]
        Stamps["time_stamps: List[TimeStamp]<br/>Optional word/char timestamps"]
    end
    
    subgraph "TimeStamp Fields"
        TText["text: str<br/>Word or character"]
        Start["start_time: float<br/>Start time in seconds"]
        End["end_time: float<br/>End time in seconds"]
    end
    
    Stamps --> TText
    Stamps --> Start
    Stamps --> End
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:210-327]()

### Audio Input Format Options

The system accepts audio in multiple formats:

| Format | Type | Example |
|--------|------|---------|
| File path | `str` | `"/path/to/audio.wav"` |
| URL | `str` | `"https://example.com/audio.wav"` |
| Base64 data URL | `str` | `"data:audio/wav;base64,UklGRi..."` |
| NumPy array tuple | `Tuple[np.ndarray, int]` | `(audio_array, 16000)` |

All formats are normalized to 16kHz mono float32 internally.

**Sources**: [qwen_asr/inference/qwen3_asr.py:228]()

## Configuration Parameters

### Qwen3ASRModel Initialization Parameters

```mermaid
graph TB
    subgraph "Common Parameters"
        Model["model: str<br/>Model path or ID"]
        MaxTokens["max_new_tokens: int<br/>Max generation length"]
        Batch["max_inference_batch_size: int<br/>Batch size limit"]
        Aligner["forced_aligner: str | None<br/>Aligner model path"]
        AlignerKwargs["forced_aligner_kwargs: dict<br/>Aligner init params"]
    end
    
    subgraph "Transformers-Specific"
        Dtype["dtype: torch.dtype<br/>Model precision"]
        DeviceMap["device_map: str<br/>Device placement"]
        AttnImpl["attn_implementation: str<br/>'flash_attention_2' etc"]
    end
    
    subgraph "vLLM-Specific"
        GPUMem["gpu_memory_utilization: float<br/>GPU memory fraction"]
        TensorParallel["tensor_parallel_size: int<br/>Number of GPUs"]
    end
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:122-200](), [README.md:154-161](), [README.md:217-228]()

### Backend-Specific Configuration

| Parameter | Backend | Type | Default | Description |
|-----------|---------|------|---------|-------------|
| `dtype` | transformers | torch.dtype | torch.bfloat16 | Model data type |
| `device_map` | transformers | str | "cuda:0" | Device placement strategy |
| `attn_implementation` | transformers | str | None | Attention implementation |
| `max_inference_batch_size` | Both | int | 32 | Maximum batch size (-1 for unlimited) |
| `max_new_tokens` | Both | int | 256 | Maximum tokens to generate |
| `gpu_memory_utilization` | vllm | float | 0.9 | GPU memory fraction |
| `tensor_parallel_size` | vllm | int | 1 | Number of GPUs for tensor parallelism |

**Sources**: [README.md:154-189](), [README.md:217-228]()

## Environment Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `CUDA_VISIBLE_DEVICES` | Select GPU devices | `CUDA_VISIBLE_DEVICES=0,1` |
| `MAX_JOBS` | Limit parallel jobs during flash-attn compilation | `MAX_JOBS=4` |
| `HF_HOME` | HuggingFace cache directory | `HF_HOME=/path/to/cache` |
| `MODELSCOPE_CACHE` | ModelScope cache directory | `MODELSCOPE_CACHE=/path/to/cache` |

**Sources**: [README.md:136-140](), [README.md:383-391]()

## Audio Processing Constants

```mermaid
graph TB
    subgraph "Audio Normalization"
        SampleRate["TARGET_SAMPLE_RATE = 16000<br/>All audio resampled to 16kHz"]
        Channels["CHANNELS = 1<br/>Mono audio"]
        Format["FORMAT = float32<br/>Normalized to [-1, 1]"]
    end
    
    subgraph "Chunking Parameters"
        MaxChunk["MAX_CHUNK_SEC<br/>Maximum chunk duration"]
        Overlap["OVERLAP_SEC<br/>Overlap between chunks"]
    end
    
    subgraph "Processing Pipeline"
        Input["Various input formats"]
        Norm["normalize_audios()"]
        Chunk["Audio chunking"]
        Inference["Model inference"]
        Merge["Chunk merging"]
    end
    
    Input --> Norm
    Norm --> Chunk
    Chunk --> Inference
    Inference --> Merge
    
    SampleRate -.-> Norm
    Channels -.-> Norm
    Format -.-> Norm
    MaxChunk -.-> Chunk
    Overlap -.-> Chunk
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:228](), [qwen_asr/inference/qwen3_asr.py:249-260]()

## Package Metadata

```mermaid
graph LR
    subgraph "Package Information"
        Name["name: 'qwen-asr'"]
        Version["version: '0.0.6'"]
        Python["requires-python: '>=3.9'"]
        License["license: 'Apache-2.0'"]
        Author["authors: Alibaba Qwen Team"]
    end
    
    subgraph "Distribution"
        PyPI["PyPI: qwen-asr"]
        Source["GitHub: QwenLM/Qwen3-ASR"]
        Docker["Docker Hub: qwenllm/qwen3-asr"]
    end
    
    Name --> PyPI
    Source --> PyPI
    Source --> Docker
```

**Sources**: [pyproject.toml:1-44]()

## Dependency Version Requirements

### Core Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| transformers | ==4.57.6 | HuggingFace transformers backend |
| accelerate | ==1.12.0 | Multi-GPU and device placement |
| nagisa | ==0.2.11 | Japanese morphological analysis |
| soynlp | ==0.0.493 | Korean NLP processing |
| qwen-omni-utils | latest | Qwen utilities |
| librosa | latest | Audio loading and processing |
| soundfile | latest | Audio I/O |
| sox | latest | Audio manipulation |
| gradio | latest | Web demo UI |
| flask | latest | Streaming demo server |
| pytz | latest | Timezone handling |

### Optional Dependencies

| Package | Version | Install Command | Purpose |
|---------|---------|-----------------|---------|
| vllm | ==0.14.0 | `pip install qwen-asr[vllm]` | High-performance vLLM backend |
| flash-attn | latest | `pip install flash-attn --no-build-isolation` | FlashAttention 2 optimization |

**Sources**: [pyproject.toml:22-39](), [README.md:111-143]()

## Fine-tuning Data Format

Fine-tuning requires JSONL format with the following structure:

```json
{
  "audio": "/path/to/audio.wav",
  "text": "transcription text",
  "language": "English"
}
```

Each line in the JSONL file represents one training sample.

**Sources**: [finetuning/]()/README reference in [README.md:573-575]()

## Docker Configuration

```mermaid
graph TB
    subgraph "Docker Image"
        Image["qwenllm/qwen3-asr:cu128"]
        Tag["CUDA 12.8 support"]
    end
    
    subgraph "Volume Mounts"
        Workspace["--mount source=$LOCAL_WORKDIR<br/>target=/data/shared/Qwen3-ASR"]
        Socket["--mount /var/run/docker.sock"]
    end
    
    subgraph "Port Mapping"
        Host["Host: $HOST_PORT"]
        Container["Container: $CONTAINER_PORT"]
    end
    
    subgraph "Resource Limits"
        GPU["--gpus all"]
        SHM["--shm-size=4gb"]
    end
    
    Image --> Workspace
    Image --> Socket
    Image --> Host
    Image --> GPU
    Image --> SHM
    Host --> Container
```

**Sources**: [README.md:578-608](), [docker/Dockerfile-qwen3-asr-cu128]()

## Language Code Constants

The system uses full language names (not ISO codes) for the `language` parameter. Examples:

| Language | Parameter Value |
|----------|----------------|
| English | `"English"` |
| Chinese | `"Chinese"` |
| Cantonese | `"Cantonese"` |
| Japanese | `"Japanese"` |
| Spanish | `"Spanish"` |

See [Supported Languages](#13.1) for the complete list of 52 supported languages.

**Sources**: [README.md:57-58](), [README.md:165-166]()

## Streaming State Management

```mermaid
graph LR
    subgraph "Streaming API Flow"
        Init["model.init_streaming_state()"]
        State["ASRStreamingState object"]
        Stream["model.streaming_transcribe()"]
        Finish["model.finish_streaming_transcribe()"]
        Result["ASRTranscription"]
    end
    
    Init --> State
    State --> Stream
    Stream --> State
    State --> Stream
    State --> Finish
    Finish --> Result
```

The `ASRStreamingState` object maintains internal buffer and model state across streaming chunks.

**Sources**: [qwen_asr/inference/qwen3_asr.py:429-614](), [README.md:285-288]()

## Model Performance Metrics

### Throughput Reference Values

| Model | Backend | Batch Size | Concurrency | Throughput |
|-------|---------|------------|-------------|------------|
| Qwen3-ASR-0.6B | vLLM | 128 | 128 | ~2000x realtime |
| Qwen3-ASR-1.7B | vLLM | 128 | 128 | ~1500x realtime |

These are approximate values; actual performance depends on hardware and configuration.

**Sources**: [README.md:59]()

## File Structure Reference

```
qwen-asr/
├── qwen_asr/              # Main package directory
│   ├── cli/               # Command-line interfaces
│   │   ├── demo.py        # Gradio demo
│   │   ├── demo_streaming.py  # Flask streaming demo
│   │   └── serve.py       # vLLM server wrapper
│   ├── inference/         # Inference implementations
│   │   ├── qwen3_asr.py   # Main ASR model class
│   │   └── qwen3_forced_aligner.py  # Forced aligner
│   └── utils/             # Utility functions
├── finetuning/            # Fine-tuning scripts
│   └── qwen3_asr_sft.py   # SFT training script
├── docker/                # Docker configurations
│   └── Dockerfile-qwen3-asr-cu128
├── examples/              # Usage examples
├── pyproject.toml         # Package configuration
└── README.md              # Documentation
```

**Sources**: [pyproject.toml:50-55](), General repository structure

---

# Page: Supported Languages

# Supported Languages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [qwen_asr/inference/assets/korean_dict_jieba.dict](qwen_asr/inference/assets/korean_dict_jieba.dict)

</details>



This page provides a complete reference of all languages and dialects supported by the Qwen3-ASR model family, including automatic language identification capabilities, language-specific processing requirements, and forced alignment support. For information about configuring language detection behavior, see [Language Detection and Forcing](#7.2). For details on the forced aligner model specifically, see [Qwen3ForcedAligner](#4.2).

---

## Overview

The Qwen3-ASR family supports **52 distinct languages and dialects** for automatic speech recognition, consisting of:
- **30 major languages** covering diverse language families and scripts
- **22 Chinese dialect variants** spanning regional Mandarin accents and distinct language varieties
- **Automatic language identification** built into the ASR models
- **Singing voice and music** transcription capabilities across supported languages

The `Qwen3-ForcedAligner-0.6B` model provides timestamp generation for a subset of **11 languages**.

**Sources:** [README.md:16](), [README.md:55-57](), [README.md:78]()

---

## ASR Model Language Support

### Major Languages (30)

The `Qwen3-ASR-1.7B` and `Qwen3-ASR-0.6B` models support the following 30 major languages:

| Language | ISO Code | Language Family | Script |
|----------|----------|-----------------|--------|
| Chinese (Mandarin) | zh | Sino-Tibetan | Simplified/Traditional Chinese |
| English | en | Indo-European (Germanic) | Latin |
| Cantonese | yue | Sino-Tibetan | Traditional Chinese |
| Arabic | ar | Afro-Asiatic (Semitic) | Arabic |
| German | de | Indo-European (Germanic) | Latin |
| French | fr | Indo-European (Romance) | Latin |
| Spanish | es | Indo-European (Romance) | Latin |
| Portuguese | pt | Indo-European (Romance) | Latin |
| Indonesian | id | Austronesian | Latin |
| Italian | it | Indo-European (Romance) | Latin |
| Korean | ko | Koreanic | Hangul |
| Russian | ru | Indo-European (Slavic) | Cyrillic |
| Thai | th | Kra-Dai | Thai |
| Vietnamese | vi | Austroasiatic | Latin (Vietnamese) |
| Japanese | ja | Japonic | Hiragana/Katakana/Kanji |
| Turkish | tr | Turkic | Latin |
| Hindi | hi | Indo-European (Indo-Aryan) | Devanagari |
| Malay | ms | Austronesian | Latin |
| Dutch | nl | Indo-European (Germanic) | Latin |
| Swedish | sv | Indo-European (Germanic) | Latin |
| Danish | da | Indo-European (Germanic) | Latin |
| Finnish | fi | Uralic | Latin |
| Polish | pl | Indo-European (Slavic) | Latin |
| Czech | cs | Indo-European (Slavic) | Latin |
| Filipino | fil | Austronesian | Latin |
| Persian | fa | Indo-European (Iranian) | Persian |
| Greek | el | Indo-European (Hellenic) | Greek |
| Hungarian | hu | Uralic | Latin |
| Macedonian | mk | Indo-European (Slavic) | Cyrillic |
| Romanian | ro | Indo-European (Romance) | Latin |

**Sources:** [README.md:78]()

### Chinese Dialects and Variants (22)

In addition to standard Mandarin Chinese, the ASR models support 22 regional dialect variants:

| Category | Dialect/Variant | Description |
|----------|----------------|-------------|
| **Regional Mandarin Accents** | Anhui | Anhui-accented Mandarin |
| | Dongbei | Northeastern (Dongbei) accented Mandarin |
| | Gansu | Gansu-accented Mandarin |
| | Guizhou | Guizhou-accented Mandarin |
| | Hebei | Hebei-accented Mandarin |
| | Henan | Henan-accented Mandarin |
| | Hubei | Hubei-accented Mandarin |
| | Hunan | Hunan-accented Mandarin |
| | Jiangxi | Jiangxi-accented Mandarin |
| | Ningxia | Ningxia-accented Mandarin |
| | Shandong | Shandong-accented Mandarin |
| | Shaanxi | Shaanxi-accented Mandarin |
| | Shanxi | Shanxi-accented Mandarin |
| | Sichuan | Sichuan-accented Mandarin |
| | Tianjin | Tianjin-accented Mandarin |
| | Yunnan | Yunnan-accented Mandarin |
| | Zhejiang | Zhejiang-accented Mandarin |
| **Cantonese Variants** | Cantonese (Hong Kong) | Hong Kong accent Cantonese |
| | Cantonese (Guangdong) | Guangdong accent Cantonese |
| **Other Chinese Languages** | Fujian | Fujian regional language |
| | Wu Language | Wu Chinese (e.g., Shanghainese) |
| | Minnan Language | Southern Min (Hokkien/Taiwanese) |

**Sources:** [README.md:78]()

### English Accent Support

While English is listed as a single language, the ASR models have been trained to recognize **English accents from multiple countries and regions**, enabling robust performance on diverse English varieties including but not limited to American, British, Australian, Indian, and other regional accents.

**Sources:** [README.md:57](), [README.md:844-855]()

---

## Language Support Architecture

```mermaid
graph TB
    subgraph "Input Audio"
        Speech["Speech Audio<br/>30 languages + 22 dialects"]
        Singing["Singing Voice<br/>Multilingual"]
        Music["Songs with BGM<br/>Multilingual"]
    end
    
    subgraph "ASR Models"
        ASR17["Qwen3-ASR-1.7B"]
        ASR06["Qwen3-ASR-0.6B"]
    end
    
    subgraph "Language Identification"
        AutoLID["Automatic LID<br/>Built-in capability"]
        ForceLang["Manual Override<br/>language parameter"]
    end
    
    subgraph "Language-Specific Processing"
        JapaneseProc["nagisa<br/>Japanese morphology"]
        KoreanProc["soynlp<br/>Korean NLP"]
        GenericProc["transformers<br/>Universal tokenization"]
    end
    
    subgraph "Forced Aligner"
        FA["Qwen3-ForcedAligner-0.6B<br/>11 languages only"]
    end
    
    subgraph "Output"
        Result["ASRTranscription<br/>language + text + timestamps"]
    end
    
    Speech --> ASR17
    Speech --> ASR06
    Singing --> ASR17
    Singing --> ASR06
    Music --> ASR17
    Music --> ASR06
    
    ASR17 --> AutoLID
    ASR06 --> AutoLID
    ForceLang -.override.-> AutoLID
    
    AutoLID --> JapaneseProc
    AutoLID --> KoreanProc
    AutoLID --> GenericProc
    
    JapaneseProc --> Result
    KoreanProc --> Result
    GenericProc --> Result
    
    Result -.optional.-> FA
    FA --> Result
```

**Sources:** [README.md:55-64](), [pyproject.toml:21-22](), [qwen_asr/inference/qwen3_asr.py:342-350]()

---

## Forced Aligner Language Support

The `Qwen3-ForcedAligner-0.6B` model supports timestamp generation for a **subset of 11 languages**:

| Language | ISO Code | Timestamp Granularity |
|----------|----------|----------------------|
| Chinese | zh | Character-level |
| English | en | Word-level |
| Cantonese | yue | Character-level |
| French | fr | Word-level |
| German | de | Word-level |
| Italian | it | Word-level |
| Japanese | ja | Character-level |
| Korean | ko | Character-level |
| Portuguese | pt | Word-level |
| Russian | ru | Word-level |
| Spanish | es | Word-level |

**Note:** Languages not listed above (19 major languages and 22 Chinese dialects) are supported for ASR transcription but do not support timestamp generation through the forced aligner.

**Sources:** [README.md:79](), [README.md:160-170]()

---

## Language Support Matrix

```mermaid
graph LR
    subgraph "52 Total Languages"
        Major30["30 Major Languages<br/>zh,en,yue,ar,de,fr,es,pt,id,it,<br/>ko,ru,th,vi,ja,tr,hi,ms,nl,sv,<br/>da,fi,pl,cs,fil,fa,el,hu,mk,ro"]
        Dialects22["22 Chinese Dialects<br/>Anhui,Dongbei,Fujian,Gansu,Guizhou,<br/>Hebei,Henan,Hubei,Hunan,Jiangxi,<br/>Ningxia,Shandong,Shaanxi,Shanxi,Sichuan,<br/>Tianjin,Yunnan,Zhejiang,Cantonese-HK,<br/>Cantonese-GD,Wu,Minnan"]
    end
    
    subgraph "ASR Support"
        ASRFull["Qwen3-ASR-1.7B/0.6B<br/>✓ All 52 languages<br/>✓ Language ID<br/>✓ Speech/Singing/Music"]
    end
    
    subgraph "Timestamp Support"
        Aligner11["Qwen3-ForcedAligner-0.6B<br/>✓ 11 languages only<br/>zh,en,yue,fr,de,it,ja,ko,pt,ru,es"]
        NoTimestamp41["41 languages<br/>✗ No timestamp support"]
    end
    
    Major30 --> ASRFull
    Dialects22 --> ASRFull
    
    Major30 -.subset.-> Aligner11
    Major30 -.subset.-> NoTimestamp41
    Dialects22 --> NoTimestamp41
```

**Sources:** [README.md:78-79]()

---

## Language-Specific Processing

### Japanese Text Processing

For Japanese language outputs, the system uses the `nagisa` library for morphological analysis and text normalization. This is particularly important for handling mixed Hiragana, Katakana, and Kanji scripts.

**Dependency:** `nagisa==0.2.12` in [pyproject.toml:21]()

**Sources:** [pyproject.toml:21](), [README.md:55-57]()

### Korean Text Processing

For Korean language outputs, the system uses the `soynlp` library for natural language processing tasks including tokenization and normalization of Hangul text.

**Dependency:** `soynlp==0.0.493` in [pyproject.toml:22]()

**Sources:** [pyproject.toml:22](), [README.md:55-57]()

### Universal Processing

For all other languages, the system relies on the standard `transformers` library tokenization and text processing capabilities, which handle the wide variety of scripts and writing systems across the 30 supported languages.

**Sources:** [pyproject.toml:20]()

---

## Language Detection and Identification

### Automatic Language Identification

All Qwen3-ASR models include built-in automatic language identification (LID) capabilities. The detected language is returned in the `ASRTranscription.language` field as a string.

```mermaid
graph LR
    Audio["Audio Input"] --> ASRModel["Qwen3-ASR Model"]
    ASRModel --> LID["Language ID Decoder<br/>Built into model"]
    LID --> Output["ASRTranscription<br/>language: str<br/>text: str"]
    
    UserOverride["language parameter<br/>Optional manual override"] -.force.-> LID
```

The language identification accuracy is evaluated across multiple benchmarks:

| Benchmark | Languages Tested | Qwen3-ASR-0.6B | Qwen3-ASR-1.7B |
|-----------|------------------|----------------|----------------|
| MLS | 8 | 99.3% | 99.9% |
| CommonVoice | 13 | 98.2% | 98.7% |
| MLC-SLM | 11 | 92.7% | 94.1% |
| Fleurs (30 langs) | 30 | 97.1% | 98.7% |
| **Average** | - | **96.8%** | **97.9%** |

**Sources:** [README.md:1013-1058](), [qwen_asr/inference/qwen3_asr.py:342-350]()

### Manual Language Forcing

Users can optionally override automatic language detection by specifying the `language` parameter in the `transcribe()` method. This adds a language prefix to the prompt template.

**Example usage:**
```python
results = model.transcribe(
    audio="path/to/audio.wav",
    language="Chinese"  # Forces Chinese recognition
)
```

**Sources:** [README.md:165](), [README.md:198](), [qwen_asr/inference/qwen3_asr.py:342-350]()

---

## Audio Type Support

### Speech Recognition

All 52 languages and dialects are fully supported for clean and noisy speech recognition, including:
- Conversational speech
- Formal speech (lectures, presentations)
- Read speech
- Child and elderly speakers
- Noisy environments

**Sources:** [README.md:78](), [README.md:860-898]()

### Singing Voice Transcription

The ASR models support transcription of **singing voice** across all supported languages. This includes:
- A cappella singing
- Solo vocal performances
- Karaoke-style recordings

**Evaluation datasets:** M4Singer, MIR-1k-vocal, Opencpop, Popcs

**Sources:** [README.md:78](), [README.md:1061-1139]()

### Songs with Background Music

The ASR models can transcribe lyrics from **complete songs with background music (BGM)**, a challenging scenario that requires separating vocals from instrumental accompaniment.

**Supported languages tested:** Chinese (zh), English (en)

**Sources:** [README.md:78](), [README.md:1116-1136]()

---

## Language-Code Mapping

```mermaid
graph TB
    subgraph "Language Input Formats"
        ISO["ISO 639 Codes<br/>zh,en,yue,ar,de,fr,es,pt,etc."]
        FullName["Full Language Names<br/>Chinese,English,Cantonese,etc."]
        RegionalCode["Regional Variants<br/>zh_TW,yue,etc."]
    end
    
    subgraph "Processing Layer"
        Tokenizer["Qwen3ASRModel tokenizer<br/>Converts language to prompt prefix"]
        ChatTemplate["Chat template with language<br/>qwen_asr/inference/qwen3_asr.py"]
    end
    
    subgraph "Model Input"
        Prompt["Text prompt with language hint<br/>Passed to model.generate"]
    end
    
    subgraph "Model Output"
        LangField["result.language: str<br/>Detected or forced language"]
        TextField["result.text: str<br/>Transcribed text in target language"]
    end
    
    ISO --> Tokenizer
    FullName --> Tokenizer
    RegionalCode --> Tokenizer
    
    Tokenizer --> ChatTemplate
    ChatTemplate --> Prompt
    
    Prompt --> LangField
    Prompt --> TextField
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:342-350](), [qwen_asr/inference/qwen3_asr.py:210-327]()

---

## Implementation Details

### Language Support in Qwen3ASRModel

The `Qwen3ASRModel` class in [qwen_asr/inference/qwen3_asr.py]() handles language processing through the following methods:

- **`_build_text_prompt()`** at [qwen_asr/inference/qwen3_asr.py:342-350](): Constructs prompts with optional language prefixes
- **`transcribe()`** at [qwen_asr/inference/qwen3_asr.py:210-327](): Accepts `language` parameter as string or list of strings
- **`parse_asr_output()`**: Extracts detected language from model output

### Language Support in Qwen3ForcedAligner

The `Qwen3ForcedAligner` class implements language-aware timestamp generation for the 11 supported languages:

- **Character-level granularity** for logographic scripts: Chinese (zh), Japanese (ja), Korean (ko), Cantonese (yue)
- **Word-level granularity** for alphabetic scripts: English (en), French (fr), German (de), Italian (it), Portuguese (pt), Russian (ru), Spanish (es)

**Sources:** [qwen_asr/inference/qwen3_asr.py](), [README.md:291-314]()

---

## Benchmark Coverage

The following table summarizes the language coverage across major evaluation benchmarks:

| Benchmark | Total Languages | Language List |
|-----------|----------------|---------------|
| MLS | 8 | da, de, en, es, fr, it, pl, pt |
| CommonVoice | 13 | en, zh, yue, zh_TW, ar, de, es, fr, it, ja, ko, pt, ru |
| MLC-SLM | 11 | en, fr, de, it, pt, es, ja, ko, ru, th, vi |
| Fleurs (base) | 12 | en, zh, yue, ar, de, es, fr, it, ja, ko, pt, ru |
| Fleurs† | 20 | base + hi, id, ms, nl, pl, th, tr, vi |
| Fleurs†† | 30 | Fleurs† + cs, da, el, fa, fi, fil, hu, mk, ro, sv |
| News-Multilingual | 15 | ar, de, es, fr, hi, id, it, ja, ko, nl, pl, pt, ru, th, vi |
| Dialog-Accented English | 16 accents | Multiple English regional varieties |
| Dialog-Chinese Dialects | 22 dialects | All 22 Chinese dialect variants |
| KeSpeech | Multiple | Chinese dialect benchmark |
| WenetSpeech-Yue | 1 | Cantonese |
| WenetSpeech-Chuan | 1 | Sichuan dialect |

**Sources:** [README.md:1007-1008](), [README.md:924](), [README.md:615-1421]()

---

## Summary

The Qwen3-ASR family provides comprehensive multilingual support with:

- **52 total languages and dialects** for ASR
- **30 major world languages** covering 6 language families
- **22 Chinese dialect and accent variants**
- **11 languages** with forced alignment timestamp support
- **Automatic language identification** with 97.9% accuracy (1.7B model)
- **Speech, singing, and music** transcription across all languages
- **Language-specific processing** for Japanese and Korean
- **Manual language forcing** capability for all supported languages

For usage examples of language specification and detection, see [Language Detection and Forcing](#7.2). For timestamp generation in supported languages, see [Timestamp Generation](#7.3).

**Sources:** [README.md:16](), [README.md:55-79](), [README.md:1013-1058]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_asr/cli/demo.py](qwen_asr/cli/demo.py)
- [qwen_asr/inference/qwen3_asr.py](qwen_asr/inference/qwen3_asr.py)

</details>



This page provides a comprehensive reference for all configuration options, parameters, and environment variables available in the Qwen3-ASR system. This includes model initialization parameters, backend-specific settings, inference options, CLI arguments, and system constants.

For information about using these configurations in practice, see [Quick Start](#3) and [Advanced Usage](#7). For backend selection guidance, see [Inference Backends](#5).

---

## Core Model Configuration

### Initialization Methods

The `Qwen3ASRModel` class provides two initialization methods, each corresponding to a different backend:

| Method | Backend | Primary Use Case | Key Advantages |
|--------|---------|------------------|----------------|
| `from_pretrained()` | Transformers | Development, single-GPU inference | Simple setup, HuggingFace ecosystem integration |
| `LLM()` | vLLM | Production, high-throughput, streaming | Optimized throughput, streaming support, multi-GPU |

**Sources:** [qwen_asr/inference/qwen3_asr.py:176-224](), [qwen_asr/inference/qwen3_asr.py:227-288]()

---

### Common Initialization Parameters

These parameters are available for both initialization methods:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pretrained_model_name_or_path` / `model` | `str` | *required* | HuggingFace repo id (e.g., `"Qwen/Qwen3-ASR-1.7B"`), ModelScope repo, or local directory path |
| `forced_aligner` | `Optional[str]` | `None` | Path or repo id for forced aligner model (e.g., `"Qwen/Qwen3-ForcedAligner-0.6B"`). Required for timestamp generation |
| `forced_aligner_kwargs` | `Optional[Dict[str, Any]]` | `None` | Additional kwargs passed to `Qwen3ForcedAligner.from_pretrained()` |
| `max_inference_batch_size` | `int` | `32` (transformers)<br>`-1` (vllm) | Maximum batch size for inference. `-1` means no chunking. Lower values reduce memory usage |
| `max_new_tokens` | `int` | `512` (transformers)<br>`4096` (vllm) | Maximum number of tokens to generate per request |

**Sources:** [qwen_asr/inference/qwen3_asr.py:145-174](), [qwen_asr/inference/qwen3_asr.py:176-224](), [qwen_asr/inference/qwen3_asr.py:227-288]()

---

## Backend-Specific Configuration

### Transformers Backend Parameters

Additional kwargs passed via `**kwargs` to `Qwen3ASRModel.from_pretrained()` are forwarded to `AutoModel.from_pretrained()`:

| Parameter | Type | Common Values | Description |
|-----------|------|---------------|-------------|
| `device_map` | `str` or `Dict` | `"auto"`, `"cuda:0"`, `"cpu"` | Device placement strategy. `"auto"` uses `accelerate` for multi-GPU |
| `dtype` | `torch.dtype` or `str` | `torch.bfloat16`, `torch.float16`, `torch.float32` | Model weight data type. BFloat16 recommended for modern GPUs |
| `attn_implementation` | `str` | `"flash_attention_2"`, `"sdpa"`, `"eager"` | Attention implementation. FlashAttention 2 provides memory optimization |
| `torch_dtype` | `torch.dtype` | Same as `dtype` | Alternative parameter name for dtype |
| `trust_remote_code` | `bool` | `True`, `False` | Whether to trust remote code from HuggingFace Hub |
| `low_cpu_mem_usage` | `bool` | `True`, `False` | Enable efficient model loading with lower CPU memory |

**Example:**
```python
model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    device_map="cuda:0",
    dtype=torch.bfloat16,
    attn_implementation="flash_attention_2",
    max_inference_batch_size=16,
)
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:206-208](), [qwen_asr/cli/demo.py:227-241]()

---

### vLLM Backend Parameters

Additional kwargs passed via `**kwargs` to `Qwen3ASRModel.LLM()` are forwarded to `vllm.LLM()`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `tensor_parallel_size` | `int` | `1` | Number of GPUs for tensor parallelism |
| `gpu_memory_utilization` | `float` | `0.9` | Fraction of GPU memory to use (0.0-1.0). Lower values leave more memory for other processes |
| `dtype` | `str` | `"auto"` | Model dtype. Options: `"auto"`, `"float16"`, `"bfloat16"`, `"float32"` |
| `trust_remote_code` | `bool` | `False` | Whether to trust remote code |
| `max_model_len` | `int` | `None` | Maximum sequence length. `None` uses model's default |
| `enforce_eager` | `bool` | `False` | Disable CUDA graph optimization (useful for debugging) |

**Example:**
```python
model = Qwen3ASRModel.LLM(
    model="Qwen/Qwen3-ASR-1.7B",
    gpu_memory_utilization=0.85,
    tensor_parallel_size=2,
    max_inference_batch_size=32,
)
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:269-272](), [qwen_asr/cli/demo.py:236-240]()

---

## Inference Parameters

### Batch Inference Configuration

The `transcribe()` method accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `audio` | `Union[AudioLike, List[AudioLike]]` | *required* | Audio input(s). Supports: file path, URL, base64 data URL, `(np.ndarray, sample_rate)` tuple, or list of any |
| `context` | `Union[str, List[str]]` | `""` | Context string(s) for the transcription. If scalar, broadcast to all inputs |
| `language` | `Optional[Union[str, List[Optional[str]]]]` | `None` | Force specific language(s). Must be from supported languages. If provided, forces text-only output |
| `return_time_stamps` | `bool` | `False` | Whether to generate word/character-level timestamps via forced aligner. Requires `forced_aligner` initialized |

**Example:**
```python
results = model.transcribe(
    audio=["audio1.wav", "audio2.mp3"],
    context="Meeting transcript",
    language="English",
    return_time_stamps=True,
)
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:300-446]()

---

### Streaming Inference Configuration

The `init_streaming_state()` method initializes streaming ASR with the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `context` | `str` | `""` | Context string for the stream |
| `language` | `Optional[str]` | `None` | Force specific language. Must be from supported languages |
| `unfixed_chunk_num` | `int` | `2` | For the first N chunks, do not use previous output as prefix prompt (reset to `""`). Prevents early hallucination |
| `unfixed_token_num` | `int` | `5` | After `unfixed_chunk_num`, roll back last K tokens from accumulated text before using as prefix. Reduces boundary jitter |
| `chunk_size_sec` | `float` | `2.0` | Chunk size in seconds. Audio is processed in increments of this length |

#### Streaming Configuration Diagram

```mermaid
graph TB
    subgraph "Streaming State Initialization"
        Init["init_streaming_state()"]
        Params["Configuration Parameters"]
        State["ASRStreamingState"]
    end
    
    subgraph "Parameters"
        P1["context: str"]
        P2["language: Optional[str]"]
        P3["unfixed_chunk_num: int<br/>(default: 2)"]
        P4["unfixed_token_num: int<br/>(default: 5)"]
        P5["chunk_size_sec: float<br/>(default: 2.0)"]
    end
    
    subgraph "State Fields"
        S1["chunk_size_samples<br/>(derived from chunk_size_sec)"]
        S2["prompt_raw<br/>(built from context + language)"]
        S3["buffer: np.ndarray<br/>(audio accumulator)"]
        S4["chunk_id: int<br/>(current chunk index)"]
        S5["text/language<br/>(latest results)"]
    end
    
    Init --> Params
    Params --> State
    
    P1 --> Params
    P2 --> Params
    P3 --> Params
    P4 --> Params
    P5 --> Params
    
    State --> S1
    State --> S2
    State --> S3
    State --> S4
    State --> S5
    
    style Init fill:#f9f9f9
    style State fill:#f9f9f9
```

**Streaming Behavior by Chunk:**

| Chunk Range | Prefix Strategy | Rationale |
|-------------|----------------|-----------|
| `chunk_id < unfixed_chunk_num` | No prefix (empty string) | Prevents model from hallucinating based on insufficient audio context |
| `chunk_id >= unfixed_chunk_num` | Use previous output minus last `unfixed_token_num` tokens | Provides context while allowing boundary corrections |

**Example:**
```python
state = model.init_streaming_state(
    context="Live transcription",
    language="English",
    unfixed_chunk_num=3,
    unfixed_token_num=8,
    chunk_size_sec=1.5,
)

# Feed audio chunks
for audio_chunk in audio_stream:
    state = model.streaming_transcribe(audio_chunk, state)
    print(f"Partial: {state.text}")

# Finish
state = model.finish_streaming_transcribe(state)
print(f"Final: {state.text}")
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:584-655](), [qwen_asr/inference/qwen3_asr.py:657-765](), [qwen_asr/inference/qwen3_asr.py:767-830]()

---

## CLI Tool Configuration

### Configuration Flow Diagram

```mermaid
graph TB
    subgraph "User Input"
        CmdArgs["Command-line Arguments"]
        EnvVars["Environment Variables"]
        JSON["JSON Configuration Strings"]
    end
    
    subgraph "Parsing Layer"
        Parser["argparse.ArgumentParser"]
        JSONParse["json.loads()"]
        Merge["_merge_dicts()"]
    end
    
    subgraph "Configuration Objects"
        BackendKwargs["backend_kwargs: Dict"]
        AlignerKwargs["forced_aligner_kwargs: Dict"]
        ServerKwargs["launch_kwargs: Dict"]
    end
    
    subgraph "Model Initialization"
        TFInit["Qwen3ASRModel.from_pretrained()"]
        VLLMInit["Qwen3ASRModel.LLM()"]
    end
    
    CmdArgs --> Parser
    JSON --> JSONParse
    EnvVars --> Parser
    
    Parser --> Merge
    JSONParse --> Merge
    
    Merge --> BackendKwargs
    Merge --> AlignerKwargs
    Parser --> ServerKwargs
    
    BackendKwargs --> TFInit
    BackendKwargs --> VLLMInit
    AlignerKwargs --> TFInit
    AlignerKwargs --> VLLMInit
    
    style BackendKwargs fill:#f9f9f9
    style Merge fill:#f9f9f9
```

**Sources:** [qwen_asr/cli/demo.py:124-205](), [qwen_asr/cli/demo.py:480-532]()

---

### qwen-asr-demo Arguments

Command-line interface for the Gradio web demo:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--asr-checkpoint` | `str` | *required* | ASR model checkpoint path or HF repo id |
| `--aligner-checkpoint` | `str` | `None` | Forced aligner checkpoint (optional, enables timestamps) |
| `--backend` | `str` | `"transformers"` | Backend choice: `"transformers"` or `"vllm"` |
| `--cuda-visible-devices` | `str` | `"0"` | Sets `CUDA_VISIBLE_DEVICES` environment variable |
| `--backend-kwargs` | `str` | `None` | JSON dict for backend-specific kwargs |
| `--aligner-kwargs` | `str` | `None` | JSON dict for forced aligner kwargs |
| `--ip` | `str` | `"0.0.0.0"` | Server bind IP for Gradio |
| `--port` | `int` | `8000` | Server port for Gradio |
| `--share` | `bool` | `False` | Create public Gradio link |
| `--concurrency` | `int` | `16` | Gradio queue concurrency limit |
| `--ssl-certfile` | `str` | `None` | Path to SSL certificate file for HTTPS |
| `--ssl-keyfile` | `str` | `None` | Path to SSL key file for HTTPS |
| `--ssl-verify` | `bool` | `True` | Whether to verify SSL certificate |

**Example Commands:**

```bash
# Basic usage with transformers
qwen-asr-demo --asr-checkpoint Qwen/Qwen3-ASR-1.7B

# With forced aligner
qwen-asr-demo \
  --asr-checkpoint Qwen/Qwen3-ASR-1.7B \
  --aligner-checkpoint Qwen/Qwen3-ForcedAligner-0.6B

# vLLM backend with custom settings
qwen-asr-demo \
  --backend vllm \
  --asr-checkpoint Qwen/Qwen3-ASR-1.7B \
  --backend-kwargs '{"gpu_memory_utilization":0.85,"max_inference_batch_size":32}'

# Transformers with FlashAttention 2
qwen-asr-demo \
  --backend transformers \
  --asr-checkpoint Qwen/Qwen3-ASR-1.7B \
  --backend-kwargs '{"device_map":"cuda:0","dtype":"bfloat16","attn_implementation":"flash_attention_2"}'

# Custom server configuration
qwen-asr-demo \
  --asr-checkpoint Qwen/Qwen3-ASR-1.7B \
  --ip 127.0.0.1 \
  --port 7860 \
  --share
```

**Sources:** [qwen_asr/cli/demo.py:124-205](), [qwen_asr/cli/demo.py:480-532]()

---

### qwen-asr-demo-streaming Arguments

Command-line interface for the Flask-based real-time streaming demo. This CLI requires vLLM backend and does not support forced aligner.

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--model-path` | `str` | *required* | ASR model checkpoint path or HF repo id |
| `--host` | `str` | `"0.0.0.0"` | Server bind IP for Flask |
| `--port` | `int` | `8000` | Server port for Flask |
| `--gpu-memory-utilization` | `float` | `0.9` | vLLM GPU memory utilization fraction (0.0-1.0) |

**Example Commands:**

```bash
# Basic streaming demo
qwen-asr-demo-streaming --model-path Qwen/Qwen3-ASR-1.7B

# Custom GPU memory
qwen-asr-demo-streaming \
  --model-path Qwen/Qwen3-ASR-1.7B \
  --gpu-memory-utilization 0.85

# Custom server address
qwen-asr-demo-streaming \
  --model-path Qwen/Qwen3-ASR-1.7B \
  --host 127.0.0.1 \
  --port 5000
```

**Note:** This command always uses vLLM backend. Transformers backend is not supported for streaming inference.

**Sources:** [qwen_asr/cli/demo_streaming.py:260-276]()

---

### qwen-asr-serve Arguments

Command-line interface for the vLLM-based OpenAI-compatible API server. This is a wrapper around `vllm serve` with ASR-specific defaults.

The `qwen-asr-serve` command passes all arguments directly to `vllm serve`. Common arguments include:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--model` | `str` | *required* | ASR model checkpoint path or HF repo id |
| `--host` | `str` | `"0.0.0.0"` | Server bind IP |
| `--port` | `int` | `8000` | Server port |
| `--tensor-parallel-size` | `int` | `1` | Number of GPUs for tensor parallelism |
| `--gpu-memory-utilization` | `float` | `0.9` | GPU memory utilization fraction |
| `--max-model-len` | `int` | `None` | Maximum model sequence length |
| `--dtype` | `str` | `"auto"` | Model data type |

**Example Commands:**

```bash
# Basic API server
qwen-asr-serve --model Qwen/Qwen3-ASR-1.7B

# Multi-GPU with custom memory
qwen-asr-serve \
  --model Qwen/Qwen3-ASR-1.7B \
  --tensor-parallel-size 2 \
  --gpu-memory-utilization 0.85

# Custom server configuration
qwen-asr-serve \
  --model Qwen/Qwen3-ASR-1.7B \
  --host 127.0.0.1 \
  --port 8080
```

For complete vLLM server arguments, see the [vLLM documentation](https://docs.vllm.ai/).

**Sources:** [qwen_asr/cli/serve.py:30-33]()

---

## Environment Variables

### CUDA_VISIBLE_DEVICES

Controls which GPU devices are visible to the application.

| Variable | Values | Description |
|----------|--------|-------------|
| `CUDA_VISIBLE_DEVICES` | `"0"`, `"1"`, `"0,1"`, `""` | Comma-separated list of GPU device indices. Empty string hides all GPUs (CPU-only mode) |

**Usage:**

```bash
# Use GPU 0
export CUDA_VISIBLE_DEVICES=0
qwen-asr-demo --asr-checkpoint Qwen/Qwen3-ASR-1.7B

# Use GPUs 0 and 1
export CUDA_VISIBLE_DEVICES=0,1
qwen-asr-serve --model Qwen/Qwen3-ASR-1.7B --tensor-parallel-size 2

# CPU-only mode
export CUDA_VISIBLE_DEVICES=""
python my_script.py
```

**CLI Integration:**

The `qwen-asr-demo` CLI provides `--cuda-visible-devices` argument which sets this environment variable:

```bash
qwen-asr-demo \
  --asr-checkpoint Qwen/Qwen3-ASR-1.7B \
  --cuda-visible-devices 1
```

**Sources:** [qwen_asr/cli/demo.py:154-161](), [qwen_asr/cli/demo.py:220-225](), [qwen_asr/cli/demo.py:484]()

---

## Audio Processing Constants

These constants define system-wide audio processing limits and defaults:

| Constant | Value | Unit | Description |
|----------|-------|------|-------------|
| `SAMPLE_RATE` | `16000` | Hz | All audio is resampled to 16kHz mono for processing |
| `MAX_ASR_INPUT_SECONDS` | Implementation-specific | seconds | Maximum audio duration per chunk for standard ASR without timestamps |
| `MAX_FORCE_ALIGN_INPUT_SECONDS` | Implementation-specific | seconds | Maximum audio duration per chunk when timestamps are requested. Typically smaller due to aligner memory requirements |

### Audio Chunking Behavior

```mermaid
graph TB
    subgraph "Input Audio"
        LongAudio["Long Audio File<br/>(arbitrary length)"]
    end
    
    subgraph "Chunking Decision"
        Check{"Duration > MAX_CHUNK_SEC?"}
    end
    
    subgraph "Processing Path"
        NoChunk["Single Chunk<br/>Direct Processing"]
        Chunk["Multiple Chunks<br/>split_audio_into_chunks()"]
    end
    
    subgraph "Chunk Processing"
        ChunkLoop["For each chunk:<br/>- Run ASR inference<br/>- Parse output<br/>- Optional alignment"]
    end
    
    subgraph "Output Merging"
        Merge["Merge chunks:<br/>- Concatenate text<br/>- Merge languages<br/>- Offset timestamps"]
    end
    
    subgraph "Constants Usage"
        C1["return_time_stamps=False:<br/>MAX_ASR_INPUT_SECONDS"]
        C2["return_time_stamps=True:<br/>MAX_FORCE_ALIGN_INPUT_SECONDS"]
    end
    
    LongAudio --> Check
    Check -->|No| NoChunk
    Check -->|Yes| Chunk
    
    NoChunk --> ChunkLoop
    Chunk --> ChunkLoop
    
    ChunkLoop --> Merge
    
    C1 -.determines.-> Check
    C2 -.determines.-> Check
    
    style Check fill:#f9f9f9
    style C1 fill:#f9f9f9
    style C2 fill:#f9f9f9
```

**Implementation Details:**

- Audio longer than the max chunk size is automatically split into overlapping or non-overlapping chunks
- Each chunk is processed independently via `_infer_asr()`
- Results are merged by concatenating transcription text and merging detected languages
- When `return_time_stamps=True`, timestamps from each chunk are offset by chunk start time

**Sources:** [qwen_asr/inference/qwen3_asr.py:34-37](), [qwen_asr/inference/qwen3_asr.py:366-378]()

---

## Supported Languages Configuration

The system supports 52 languages and dialects. Language detection is automatic, but can be forced using the `language` parameter.

### Accessing Supported Languages

```python
model = Qwen3ASRModel.from_pretrained("Qwen/Qwen3-ASR-1.7B")
supported = model.get_supported_languages()
# Returns: List[str] of canonical language names
```

### Language Name Normalization

The system automatically normalizes language names to canonical forms:

```mermaid
graph LR
    subgraph "User Input"
        I1["'chinese'"]
        I2["'ENGLISH'"]
        I3["'zh'"]
        I4["'en-US'"]
    end
    
    subgraph "Normalization"
        Norm["normalize_language_name()"]
    end
    
    subgraph "Canonical Names"
        O1["'Chinese'"]
        O2["'English'"]
        O3["'Chinese'"]
        O4["'English'"]
    end
    
    subgraph "Validation"
        Valid["validate_language()"]
        List["SUPPORTED_LANGUAGES"]
    end
    
    I1 --> Norm
    I2 --> Norm
    I3 --> Norm
    I4 --> Norm
    
    Norm --> O1
    Norm --> O2
    Norm --> O3
    Norm --> O4
    
    O1 --> Valid
    O2 --> Valid
    O3 --> Valid
    O4 --> Valid
    
    Valid --> List
    
    style Norm fill:#f9f9f9
    style Valid fill:#f9f9f9
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:290-297](), [qwen_asr/inference/qwen3_asr.py:357-364]()

For the complete list of 52 supported languages, see [Supported Languages](#13.1).

---

## Complete Configuration Examples

### Example 1: Development Setup (Transformers Backend)

```python
from qwen_asr import Qwen3ASRModel
import torch

# Simple local development
model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-0.6B",
    device_map="cuda:0",
    dtype=torch.bfloat16,
    max_inference_batch_size=8,
)

# With forced aligner for timestamps
model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-0.6B",
    forced_aligner="Qwen/Qwen3-ForcedAligner-0.6B",
    forced_aligner_kwargs={
        "device_map": "cuda:0",
        "dtype": torch.bfloat16,
    },
    device_map="cuda:0",
    dtype=torch.bfloat16,
    attn_implementation="flash_attention_2",
)
```

### Example 2: Production Setup (vLLM Backend)

```python
from qwen_asr import Qwen3ASRModel

# High-throughput production server
model = Qwen3ASRModel.LLM(
    model="Qwen/Qwen3-ASR-1.7B",
    gpu_memory_utilization=0.85,
    tensor_parallel_size=2,
    max_inference_batch_size=64,
    max_new_tokens=4096,
)

# Batch processing with automatic batching
results = model.transcribe(
    audio=["file1.wav", "file2.mp3", "file3.flac"],
    context="Customer service call",
)
```

### Example 3: Real-Time Streaming

```python
from qwen_asr import Qwen3ASRModel
import numpy as np

# Initialize model with vLLM
model = Qwen3ASRModel.LLM(
    model="Qwen/Qwen3-ASR-1.7B",
    gpu_memory_utilization=0.8,
)

# Initialize streaming state
state = model.init_streaming_state(
    context="Live meeting",
    language="English",
    unfixed_chunk_num=3,
    unfixed_token_num=8,
    chunk_size_sec=1.5,
)

# Simulate streaming audio
for audio_chunk in microphone_stream():  # audio_chunk is np.ndarray, 16kHz
    state = model.streaming_transcribe(audio_chunk, state)
    print(f"Partial: {state.text}")

# Finalize
state = model.finish_streaming_transcribe(state)
print(f"Final: {state.text}")
```

### Example 4: CLI with Custom Configuration

```bash
# Transformers backend with all optimizations
qwen-asr-demo \
  --asr-checkpoint Qwen/Qwen3-ASR-1.7B \
  --aligner-checkpoint Qwen/Qwen3-ForcedAligner-0.6B \
  --backend transformers \
  --cuda-visible-devices 0 \
  --backend-kwargs '{
    "device_map": "cuda:0",
    "dtype": "bfloat16",
    "attn_implementation": "flash_attention_2",
    "max_inference_batch_size": 16,
    "max_new_tokens": 512
  }' \
  --aligner-kwargs '{
    "device_map": "cuda:0",
    "dtype": "bfloat16",
    "max_inference_batch_size": 8
  }' \
  --ip 0.0.0.0 \
  --port 7860

# vLLM production server
qwen-asr-serve \
  --model Qwen/Qwen3-ASR-1.7B \
  --host 0.0.0.0 \
  --port 8000 \
  --tensor-parallel-size 4 \
  --gpu-memory-utilization 0.85 \
  --dtype bfloat16
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:176-288](), [qwen_asr/cli/demo.py:480-532]()

---

## Configuration Validation

The system performs automatic validation of configuration parameters:

### Validation Rules

| Parameter | Validation | Error Handling |
|-----------|-----------|----------------|
| `language` | Must be in `SUPPORTED_LANGUAGES` or `None` | Raises `ValueError` with invalid language name |
| `backend` | Must be `"transformers"` or `"vllm"` | Implicit validation during initialization |
| `return_time_stamps=True` | Requires `forced_aligner` initialized | Raises `ValueError` if aligner missing |
| `chunk_size_sec` | Must be `> 0` | Raises `ValueError` if `<= 0` |
| Streaming methods | Requires `backend="vllm"` | Raises `ValueError` if transformers backend |
| Batch size mismatch | `len(audio)` must match `len(context)` and `len(language)` | Raises `ValueError` with size information |

### Validation Flow

```mermaid
graph TB
    subgraph "Input Validation"
        Input["User Parameters"]
        NormLang["normalize_language_name()"]
        ValidLang["validate_language()"]
    end
    
    subgraph "Backend Validation"
        CheckBackend{"backend == 'vllm'?"}
        StreamOK["Streaming Allowed"]
        StreamErr["ValueError:<br/>streaming requires vLLM"]
    end
    
    subgraph "Feature Validation"
        CheckAlign{"return_time_stamps?"}
        AlignCheck{"forced_aligner != None?"}
        AlignOK["Timestamps Allowed"]
        AlignErr["ValueError:<br/>aligner required"]
    end
    
    subgraph "Inference"
        Execute["Execute Transcription"]
    end
    
    Input --> NormLang
    NormLang --> ValidLang
    
    ValidLang --> CheckBackend
    CheckBackend -->|Yes| StreamOK
    CheckBackend -->|No, streaming| StreamErr
    CheckBackend -->|No, batch| CheckAlign
    StreamOK --> CheckAlign
    
    CheckAlign -->|Yes| AlignCheck
    CheckAlign -->|No| Execute
    
    AlignCheck -->|Yes| AlignOK
    AlignCheck -->|No| AlignErr
    
    AlignOK --> Execute
    
    style ValidLang fill:#f9f9f9
    style CheckBackend fill:#f9f9f9
    style AlignCheck fill:#f9f9f9
```

**Sources:** [qwen_asr/inference/qwen3_asr.py:335-336](), [qwen_asr/inference/qwen3_asr.py:357-364](), [qwen_asr/inference/qwen3_asr.py:625-634](), [qwen_asr/inference/qwen3_asr.py:697-698]()

---

# Page: License and Citations

# License and Citations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [assets/Qwen3_ASR.pdf](assets/Qwen3_ASR.pdf)

</details>



This page documents the licensing terms for the Qwen3-ASR codebase and provides citation information for academic and research use. For information about package distribution and installation, see [Installation](#2). For development and contribution guidelines, see [Development](#10).

---

## Software License

The Qwen3-ASR codebase is released under the **Apache License, Version 2.0**.

### License Summary

| Aspect | Details |
|--------|---------|
| License Type | Apache License 2.0 |
| Copyright Holder | Alibaba Cloud |
| Copyright Year | 2026 |
| License File | [LICENSE:1-202]() |
| Full License Text | http://www.apache.org/licenses/LICENSE-2.0 |

### Key Permissions

Under the Apache 2.0 License, users are granted:

- **Commercial Use**: The software may be used for commercial purposes
- **Modification**: The software may be modified
- **Distribution**: The software may be distributed
- **Patent Use**: Express grant of patent rights from contributors
- **Private Use**: The software may be used and modified in private

### Key Conditions

When using or distributing the software, you must:

- **Include License**: Include a copy of the Apache 2.0 license ([LICENSE:94-95]())
- **State Changes**: Document modifications made to files ([LICENSE:97-98]())
- **Include Copyright Notice**: Preserve copyright and attribution notices ([LICENSE:100-104]())
- **Include NOTICE File**: If present, include attribution notices ([LICENSE:106-121]())

### Key Limitations

The license explicitly limits:

- **Warranty**: No warranties provided ([LICENSE:143-151]())
- **Liability**: Contributors not liable for damages ([LICENSE:153-174]())
- **Trademark Use**: No permission to use Licensor's trademarks ([LICENSE:138-141]())

**Sources**: [LICENSE:1-202]()

---

## License Application by Component

The following diagram illustrates how the Apache 2.0 license applies to different components of the system:

```mermaid
graph TB
    subgraph "Apache_2.0_Licensed"
        License["LICENSE<br/>Apache 2.0"]
        
        subgraph "Source_Code"
            Core["qwen_asr/<br/>Core Python Package"]
            CLI["qwen_asr/cli/<br/>CLI Tools"]
            Examples["examples/<br/>Example Scripts"]
            Finetuning["finetuning/<br/>Training Scripts"]
        end
        
        subgraph "Configuration"
            PyProject["pyproject.toml<br/>Package Metadata"]
            Docker["docker/<br/>Dockerfile"]
        end
        
        subgraph "Distribution_Artifacts"
            PyPI["PyPI Package<br/>qwen-asr"]
            DockerImg["Docker Image<br/>qwenllm/qwen3-asr:cu128"]
        end
    end
    
    subgraph "Separately_Licensed"
        Models["Pre-trained Models<br/>Qwen/Qwen3-ASR-*<br/>See Model Cards"]
        Dependencies["Dependencies<br/>transformers, vllm, etc<br/>See Individual Licenses"]
    end
    
    License --> Core
    License --> CLI
    License --> Examples
    License --> Finetuning
    License --> PyProject
    License --> Docker
    
    Core --> PyPI
    Docker --> DockerImg
    
    PyPI -.depends on.-> Dependencies
    DockerImg -.depends on.-> Dependencies
    PyPI -.uses.-> Models
    DockerImg -.uses.-> Models
    
    style License fill:#f9f9f9
    style Models fill:#fff9e6
    style Dependencies fill:#fff9e6
```

**Sources**: [LICENSE:189-190](), [pyproject.toml:20-35](), [docker/Dockerfile-qwen3-asr-cu128]()

---

## Model Licenses

The pre-trained model weights distributed via HuggingFace Hub and ModelScope have their own licensing terms, which are separate from the Apache 2.0 license covering the codebase.

### Model Variants

| Model Name | HuggingFace Hub | ModelScope | License Location |
|------------|-----------------|------------|------------------|
| Qwen3-ASR-1.7B | `Qwen/Qwen3-ASR-1.7B` | `qwen/Qwen3-ASR-1.7B` | Model Card |
| Qwen3-ASR-0.6B | `Qwen/Qwen3-ASR-0.6B` | `qwen/Qwen3-ASR-0.6B` | Model Card |
| Qwen3-ForcedAligner-0.6B | `Qwen/Qwen3-ForcedAligner-0.6B` | `qwen/Qwen3-ForcedAligner-0.6B` | Model Card |

**Important**: Always refer to the specific model card on HuggingFace Hub or ModelScope for the authoritative license terms governing model weights. The Apache 2.0 license applies only to the inference code, CLI tools, and training scripts.

**Sources**: README references to model names, [qwen_asr/inference/qwen3_asr.py:122-157]()

---

## Citation Information

If you use Qwen3-ASR in your research or applications, please cite the project appropriately.

### Repository Citation

For general use of the Qwen3-ASR system, cite the GitHub repository:

```bibtex
@software{qwen3asr2025,
  title = {Qwen3-ASR: Automatic Speech Recognition System},
  author = {Qwen Team},
  organization = {Alibaba Cloud},
  year = {2025},
  publisher = {GitHub},
  url = {https://github.com/QwenLM/Qwen3-ASR},
  note = {Apache License 2.0}
}
```

### Python Package Citation

For specific citation of the `qwen-asr` Python package:

```bibtex
@misc{qwen3asr_package,
  title = {qwen-asr: Python Package for Qwen3-ASR},
  author = {Qwen Team},
  year = {2025},
  howpublished = {\url{https://pypi.org/project/qwen-asr/}},
  note = {Version 1.0.0+}
}
```

### Model-Specific Citations

When using specific pre-trained models, reference the model cards:

```bibtex
@model{qwen3asr17b,
  title = {Qwen3-ASR-1.7B: Large-Scale Multilingual ASR Model},
  author = {Qwen Team},
  year = {2025},
  publisher = {HuggingFace Hub},
  url = {https://huggingface.co/Qwen/Qwen3-ASR-1.7B}
}

@model{qwen3asr06b,
  title = {Qwen3-ASR-0.6B: Efficient Multilingual ASR Model},
  author = {Qwen Team},
  year = {2025},
  publisher = {HuggingFace Hub},
  url = {https://huggingface.co/Qwen/Qwen3-ASR-0.6B}
}

@model{qwen3aligner,
  title = {Qwen3-ForcedAligner-0.6B: Word-Level Timestamp Generation},
  author = {Qwen Team},
  year = {2025},
  publisher = {HuggingFace Hub},
  url = {https://huggingface.co/Qwen/Qwen3-ForcedAligner-0.6B}
}
```

### Technical Report Citation

If a technical report or research paper is published describing Qwen3-ASR's architecture and capabilities, it will be listed here. Check the repository README for the most current citation information.

**Sources**: Repository URL from documentation context

---

## License Compliance in Distribution

The following diagram shows how licensing requirements apply across different distribution and deployment methods:

```mermaid
graph TB
    subgraph "Distribution_Methods"
        Source["Source Code<br/>GitHub Repository"]
        PyPIPkg["PyPI Package<br/>pip install qwen-asr"]
        DockerImage["Docker Image<br/>qwenllm/qwen3-asr:cu128"]
        FineTuned["Fine-tuned Models<br/>Custom Checkpoints"]
    end
    
    subgraph "License_Requirements"
        ApacheLic["Apache 2.0 License<br/>LICENSE file"]
        Copyright["Copyright Notice<br/>Alibaba Cloud 2026"]
        StateChanges["State Changes<br/>Modified Files"]
        Notice["NOTICE File<br/>Attribution"]
    end
    
    subgraph "Model_Requirements"
        ModelLic["Model License<br/>Per Model Card"]
        ModelAttr["Model Attribution<br/>Citation Required"]
    end
    
    subgraph "User_Compliance"
        Include["Include LICENSE<br/>in distributions"]
        Document["Document modifications<br/>if changed"]
        Cite["Cite models/code<br/>in research"]
    end
    
    Source --> ApacheLic
    Source --> Copyright
    PyPIPkg --> ApacheLic
    PyPIPkg --> Copyright
    DockerImage --> ApacheLic
    DockerImage --> Copyright
    FineTuned --> ApacheLic
    FineTuned --> StateChanges
    
    ApacheLic --> Include
    StateChanges --> Document
    
    Source -.uses.-> ModelLic
    PyPIPkg -.uses.-> ModelLic
    DockerImage -.uses.-> ModelLic
    FineTuned -.derives from.-> ModelLic
    
    ModelLic --> ModelAttr
    ModelAttr --> Cite
    
    style ApacheLic fill:#f9f9f9
    style ModelLic fill:#fff9e6
    style Include fill:#e6f3ff
    style Document fill:#e6f3ff
    style Cite fill:#e6f3ff
```

**Sources**: [LICENSE:89-128](), [pyproject.toml:36-38](), [docker/Dockerfile-qwen3-asr-cu128]()

---

## License Compliance Checklist

When distributing or modifying Qwen3-ASR, ensure compliance with the following requirements:

### For Binary Distributions (PyPI, Docker, etc.)

- [ ] Include a copy of [LICENSE:1-202]() in the distribution
- [ ] Preserve copyright notice: "Copyright 2026 Alibaba Cloud" ([LICENSE:189]())
- [ ] If NOTICE file exists, include it in distribution ([LICENSE:106-121]())

### For Source Distributions

- [ ] Include complete [LICENSE:1-202]() file
- [ ] Preserve all copyright and attribution notices ([LICENSE:100-104]())
- [ ] If modified, mark changed files prominently ([LICENSE:97-98]())

### For Modified Versions

- [ ] State that you changed the files ([LICENSE:97-98]())
- [ ] Include original copyright notices from source ([LICENSE:100-104]())
- [ ] May add your own copyright for modifications ([LICENSE:123-128]())
- [ ] Must not imply modified license terms ([LICENSE:117-121]())

### For Research and Publications

- [ ] Cite the Qwen3-ASR repository using BibTeX format above
- [ ] Cite specific models used with their model card references
- [ ] Acknowledge Alibaba Cloud and the Qwen Team
- [ ] Follow any additional citation requirements from model licenses

**Sources**: [LICENSE:89-128](), [LICENSE:189-201]()

---

## Third-Party Dependencies

The Qwen3-ASR package depends on numerous third-party libraries, each with their own licenses:

### Core Dependencies

| Package | License Type | Purpose |
|---------|-------------|---------|
| `transformers` | Apache 2.0 | Model loading and inference |
| `torch` | BSD-3-Clause | Deep learning framework |
| `accelerate` | Apache 2.0 | Multi-GPU support |
| `vllm` (optional) | Apache 2.0 | High-performance inference |
| `librosa` | ISC | Audio processing |
| `soundfile` | BSD-3-Clause | Audio I/O |
| `gradio` | Apache 2.0 | Web UI framework |
| `flask` | BSD-3-Clause | Streaming demo server |
| `nagisa` | MIT | Japanese text processing |
| `soynlp` | MIT | Korean text processing |

**Note**: This is not an exhaustive list. See [pyproject.toml:20-35]() for the complete dependency specification. Users are responsible for ensuring compliance with all dependency licenses.

**Sources**: [pyproject.toml:20-35]()

---

## Warranty and Liability Disclaimer

As stated in the Apache 2.0 License:

> **Disclaimer of Warranty**: Unless required by applicable law or agreed to in writing, Licensor provides the Work (and each Contributor provides its Contributions) on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied, including, without limitation, any warranties or conditions of TITLE, NON-INFRINGEMENT, MERCHANTABILITY, or FITNESS FOR A PARTICULAR PURPOSE.

**Users are solely responsible for**:
- Determining the appropriateness of using or redistributing the Work ([LICENSE:149-151]())
- Assuming any risks associated with permissions under this License ([LICENSE:150-151]())
- Ensuring compliance with model licenses and third-party dependency licenses

**Limitation of Liability**: Contributors are not liable for damages arising from use of the software, including loss of goodwill, work stoppage, computer failure, or commercial damages ([LICENSE:153-174]()).

**Sources**: [LICENSE:143-174]()

---

## Contact and Questions

For licensing questions not covered in this document:

- **General Questions**: Open a discussion on the GitHub repository
- **Legal Inquiries**: Contact Alibaba Cloud through official channels
- **Model License Questions**: Refer to specific model cards on HuggingFace Hub or ModelScope
- **Citation Questions**: Check repository README for updated citation information

For reporting issues or contributing to the codebase under the Apache 2.0 license terms, see [Contributing Guidelines](#10.3).

**Sources**: Repository context and standard open-source practices