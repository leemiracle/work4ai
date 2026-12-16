<!-- source: DeepWiki mcp.deepwiki.com · repo moonshine-ai/moonshine · page 3 Getting Started · fetched 2026-11-19 -->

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

