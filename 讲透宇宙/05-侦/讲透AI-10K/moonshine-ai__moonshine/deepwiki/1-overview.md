<!-- source: DeepWiki mcp.deepwiki.com · repo moonshine-ai/moonshine · page 1 Overview · fetched 2026-11-19 -->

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

