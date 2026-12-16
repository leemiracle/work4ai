# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model-card.md](model-card.md)
- [moonshine/__init__.py](moonshine/__init__.py)

</details>



Moonshine is a family of speech-to-text models optimized for fast and accurate automatic speech recognition (ASR) on resource-constrained devices. This document introduces the Moonshine system, explaining its purpose, architecture, and core components. For detailed installation instructions, see [Installation Guide](#1.1), and for specifics on model variants, see [Model Types and Capabilities](#1.2).

## Purpose and Key Features

Moonshine enables real-time, on-device speech recognition with high accuracy while maintaining minimal resource requirements. The system is built specifically for applications like live transcription and voice command recognition where both speed and accuracy are critical.

Key advantages include:
- Processing speed ~5× faster than similar-sized Whisper models for shorter audio segments
- Compute requirements that scale with input audio length (unlike Whisper which processes everything in 30-second chunks)
- Better word-error rates (WER) than similarly-sized Whisper models on standard benchmarks
- Support for deployment on resource-constrained devices

Sources: [README.md:8-45]()

## System Architecture Overview

Moonshine follows an encoder-decoder architecture for converting speech audio to text transcriptions.

**Diagram: Moonshine Core Processing Pipeline**
```mermaid
graph TD
    Audio["Audio Input"] --> Preproc["AudioPreprocessor"]
    Preproc --> Enc["Encoder"]
    Enc --> Dec["Decoder"]
    Dec --> Tokens["Token Output"]
    Tokens --> Tokenizer["Tokenizer"]
    Tokenizer --> Text["Transcribed Text"]
    
    subgraph "Core Processing Pipeline"
        Preproc
        Enc
        Dec
        Tokens
    end
```

Sources: [README.md:8-45](), [model-card.md:8-24]()

The core processing pipeline consists of these sequential components:
1. **Audio Preprocessing**: Converts raw audio into feature representations suitable for model processing
2. **Encoder**: Transforms audio features into latent representations
3. **Decoder**: Generates token outputs from the encoded representations
4. **Tokenization**: Converts model output tokens into readable text

## Implementation Paths

Moonshine offers two primary implementation paths to accommodate different deployment scenarios:

**Diagram: Moonshine Implementation Options**
```mermaid
graph TD
    subgraph "Moonshine Models"
        Tiny["moonshine/tiny (~190MB)"]
        Base["moonshine/base (~400MB)"]
    end
    
    subgraph "Implementation Paths"
        Keras["Keras Implementation"]
        ONNX["ONNX Implementation"]
        
        Keras --> PyTorch["PyTorch Backend<br>(KERAS_BACKEND=torch)"]
        Keras --> TensorFlow["TensorFlow Backend<br>(KERAS_BACKEND=tensorflow)"]
        Keras --> JAX["JAX Backend<br>(KERAS_BACKEND=jax)"]
    end
    
    subgraph "Python Packages"
        UM["useful-moonshine"]
        UMO["useful-moonshine-onnx"]
    end
    
    Tiny --> Keras & ONNX
    Base --> Keras & ONNX
    Keras --> UM
    ONNX --> UMO
```

Sources: [README.md:62-121]()

### Keras-based Implementation
- Available through the `useful-moonshine` package
- Supports multiple backends:
  - PyTorch (default)
  - TensorFlow
  - JAX
- Backend selection controlled via the `KERAS_BACKEND` environment variable
- Suitable for research, development, and server deployments

### ONNX-based Implementation
- Available through the `useful-moonshine-onnx` package
- Optimized for resource-constrained devices and minimal dependencies
- Ideal for embedded systems, SBCs (like Raspberry Pi), and browser applications

## Core API Components

Both implementation paths expose similar APIs for transcription and benchmarking:

**Diagram: Moonshine API Components**
```mermaid
graph TD
    subgraph "moonshine Package API"
        T["transcribe()"]
        B["benchmark()"]
        LM["load_model()"]
        LT["load_tokenizer()"]
        LA["load_audio()"]
        MC["Moonshine Class"]
    end
    
    subgraph "moonshine_onnx Package API"
        TO["transcribe()"]
        BO["benchmark()"]
    end
    
    Audio["Audio Files"] --> T & TO
    T & TO --> Text["Transcribed Text"]
    
    T --> LM & LA & LT
    TO --> LA
```

Sources: [moonshine/__init__.py:1-12](), [README.md:122-132]()

### Key Functions

| Function | Purpose |
|----------|---------|
| `transcribe` | Converts audio file to text transcription |
| `benchmark` | Evaluates model performance |
| `load_model` | Loads a Moonshine model |
| `load_tokenizer` | Loads the tokenizer for token-to-text conversion |
| `load_audio` | Utility for loading audio files |

### Basic Usage Example

```python
# Using Keras-based implementation
import moonshine
text = moonshine.transcribe(moonshine.ASSETS_DIR / 'beckett.wav', 'moonshine/tiny')
# Returns: ['Ever tried ever failed, no matter try again, fail again, fail better.']

# Using ONNX-based implementation
import moonshine_onnx
text = moonshine_onnx.transcribe('audio.wav', 'moonshine/tiny')
```

## Demo Applications

The Moonshine ecosystem includes multiple demo applications showcasing different use cases:

**Diagram: Moonshine Demo Applications**
```mermaid
graph TD
    subgraph "Core Models"
        KM["Moonshine Keras Models"]
        OM["Moonshine ONNX Models"]
        
        KM --> |"convert_to_onnx.py"| OM
    end
    
    subgraph "Python Packages"
        UP["useful-moonshine"]
        UPO["useful-moonshine-onnx"]
        
        UP --> KM
        UPO --> OM
    end
    
    subgraph "Demo Applications"
        LC["Live Captions<br>(Microphone Input)"]
        WD["Web Browser Demo<br>(ONNX Runtime Web)"]
        WR["WebRTC Demo<br>(Stream Processing)"]
    end
    
    UPO --> LC & WD & WR
    UP --> LC
```

Sources: [README.md:135-146]()

1. **Live Captions Demo**: Provides real-time transcription from microphone input
2. **Web Browser Demo**: Demonstrates in-browser transcription using ONNX runtime web
3. **WebRTC Demo**: Shows live captioning of WebRTC streams

## Integration Options

Moonshine can be integrated with external frameworks for additional deployment options:

**Diagram: Integration Paths**
```mermaid
graph TD
    subgraph "Moonshine Core"
        MM["Moonshine Models"]
    end
    
    subgraph "Integration Options"
        HF["HuggingFace Transformers"]
        CT["CTranslate2 (Experimental)"]
        WB["Web Browsers<br>(via ONNX Runtime Web)"]
    end
    
    MM --> HF
    MM --> CT
    MM --> WB
    
    HF --> HFU["transformers.MoonshineForConditionalGeneration"]
    CT --> CTP["CTranslate2 Pipeline"]
    WB --> WBA["Web Applications"]
```

Sources: [README.md:147-172]()

### HuggingFace Transformers Integration
Models are available on HuggingFace Hub and can be used with the standard Transformers API:

```python
from transformers import AutoProcessor, MoonshineForConditionalGeneration

processor = AutoProcessor.from_pretrained("UsefulSensors/moonshine-tiny")
model = MoonshineForConditionalGeneration.from_pretrained("UsefulSensors/moonshine-tiny")

# Process audio and generate transcription
inputs = processor(audio_array, return_tensors="pt")
generated_ids = model.generate(**inputs)
transcription = processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
```

### Browser-based Applications
Moonshine models can run directly in web browsers using ONNX Runtime Web, as demonstrated in the included web demo.

### CTranslate2 Support (Experimental)
An experimental integration with CTranslate2 is available for optimized inference, though currently requires a custom branch.

## Performance Characteristics

Moonshine models offer significant performance advantages over similarly-sized models:

| Model Size | Parameters | Disk Size | Performance Characteristics |
|------------|------------|-----------|----------------------------|
| Tiny       | 27 million | ~190MB    | 5× faster than Whisper tiny.en with better WER |
| Base       | 61 million | ~400MB    | Better WER than Whisper base.en with faster processing |

Sources: [README.md:8-45](), [model-card.md:8-24]()

For detailed performance benchmarks and comparisons, see [Performance and Benchmarking](#6).

---

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [moonshine/assets/tokenizer.json](moonshine/assets/tokenizer.json)
- [moonshine/version.py](moonshine/version.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This guide provides detailed instructions for installing and configuring Moonshine, a family of speech-to-text models optimized for fast and accurate automatic speech recognition. Moonshine offers two installation options to accommodate different use cases and environments: a Keras-based implementation (with support for PyTorch, TensorFlow, and JAX backends) and an ONNX-based implementation optimized for resource-constrained devices.

For information about the different model types and their capabilities, see [Model Types and Capabilities](#1.2).

## Installation Options

Moonshine provides two primary installation options, each tailored to different environments and requirements:

```mermaid
flowchart TD
    subgraph "Installation Options"
        direction TB
        
        Start["Start Installation"] --> VE["Create Virtual Environment"]
        VE --> Decision{"Choose Implementation"}
        
        Decision -->|"Option 1"| Keras["Keras-based Implementation"]
        Decision -->|"Option 2"| ONNX["ONNX-based Implementation"]
        
        Keras --> BackendChoice{"Choose Backend"}
        BackendChoice -->|"Default"| PT["PyTorch Backend"]
        BackendChoice -->|"Option"| TF["TensorFlow Backend"]
        BackendChoice -->|"Option"| JAX["JAX Backend"]
        
        PT --> EnvPT["Set KERAS_BACKEND=torch"]
        TF --> EnvTF["Set KERAS_BACKEND=tensorflow"]
        JAX --> EnvJAX["Set KERAS_BACKEND=jax"]
        
        EnvPT & EnvTF & EnvJAX --> UseKeras["Use moonshine package"]
        ONNX --> UseONNX["Use moonshine_onnx package"]
        
        UseKeras & UseONNX --> Test["Verify Installation"]
        
        class PT,TF,JAX,ONNX emphasis;
    end
```

Sources: [README.md:48-61](), [README.md:62-121]()

## Prerequisites

Before installing Moonshine, ensure you have:

- Python 3.8 or higher installed
- Ability to create and manage virtual environments
- Sufficient disk space (~200MB for tiny model, ~400MB for base model, plus dependencies)

Sources: [setup.py:20](), [README.md:45-46]()

## Installation Steps

### 1. Create a Virtual Environment

First, create and activate a virtual environment to isolate the Moonshine installation:

```bash
# Using venv (standard Python library)
python -m venv env_moonshine
source env_moonshine/bin/activate  # On Windows: env_moonshine\Scripts\activate

# Or using uv (recommended in the documentation)
uv venv env_moonshine
source env_moonshine/bin/activate
```

Sources: [README.md:73-82]()

### 2. Choose Your Installation Option

#### Option A: Install Moonshine with Keras

The Keras-based implementation supports multiple backends, providing flexibility for different computing environments.

##### PyTorch Backend (Default)

```bash
pip install useful-moonshine@git+https://github.com/usefulsensors/moonshine.git
export KERAS_BACKEND=torch  # On Windows: set KERAS_BACKEND=torch
```

##### TensorFlow Backend

```bash
pip install useful-moonshine[tensorflow]@git+https://github.com/usefulsensors/moonshine.git
export KERAS_BACKEND=tensorflow  # On Windows: set KERAS_BACKEND=tensorflow
```

##### JAX Backend

```bash
pip install useful-moonshine[jax]@git+https://github.com/usefulsensors/moonshine.git
export KERAS_BACKEND=jax  # On Windows: set KERAS_BACKEND=jax

# For JAX with CUDA support
pip install useful-moonshine[jax-cuda]@git+https://github.com/usefulsensors/moonshine.git
export KERAS_BACKEND=jax
```

Sources: [README.md:84-111](), [setup.py:31-35]()

#### Option B: Install Moonshine with ONNX

The ONNX implementation is optimized for resource-constrained devices like Raspberry Pi and other SBCs (Single Board Computers).

```bash
pip install useful-moonshine-onnx@git+https://git@github.com/usefulsensors/moonshine.git#subdirectory=moonshine-onnx
```

Sources: [README.md:113-120]()

## Dependencies

The Moonshine installation manages dependencies automatically. Here are the core dependencies that will be installed:

### Keras-based Installation Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| numba | Latest | Just-in-time compilation for performance optimization |
| tokenizers | ≥0.19.0 | Processing text tokens |
| einops | 0.8.0 | Einstein notation operations for tensors |
| librosa | ≥0.9.0 | Audio processing |
| torch | ≥2.4.0 | PyTorch deep learning framework |
| keras | 3.6.0 | High-level neural networks API |

Additional backend-specific dependencies:
- TensorFlow backend: `tensorflow==2.17.0`
- JAX backend: `jax==0.4.34`
- JAX CUDA: `jax[cuda12]`

Sources: [requirements.txt:1-6](), [setup.py:32-34]()

## Package Architecture

The following diagram illustrates the relationship between the installed packages and the underlying model components:

```mermaid
graph TD
    subgraph "Moonshine Package Structure"
        direction TB
        
        subgraph "useful-moonshine Package"
            KM["moonshine.MoonshineModel"]
            MS["moonshine.__init__.py"]
            TR["moonshine.transcribe()"]
            BM["moonshine.benchmark()"]
            
            MS --> TR
            MS --> BM
            TR --> KM
        end
        
        subgraph "useful-moonshine-onnx Package"
            OMR["moonshine_onnx.MoonshineOnnxModel"]
            TRO["moonshine_onnx.transcribe()"]
            BMO["moonshine_onnx.benchmark()"]
            
            TRO --> OMR
            BMO --> OMR
        end
        
        subgraph "Model Files"
            TM["moonshine/tiny"]
            BM["moonshine/base"]
        end
        
        KM --> TM
        KM --> BM
        OMR --> TM
        OMR --> BM
    end
```

Sources: [README.md:124-131]()

## Verifying Your Installation

Once you've installed Moonshine, you can verify that it's working correctly by running the following test:

```python
# For Keras-based installation
import moonshine
moonshine.transcribe(moonshine.ASSETS_DIR / 'beckett.wav', 'moonshine/tiny')
# Expected output: ['Ever tried ever failed, no matter try again, fail again, fail better.']

# For ONNX-based installation
import moonshine_onnx
moonshine_onnx.transcribe(moonshine_onnx.ASSETS_DIR / 'beckett.wav', 'moonshine/tiny')
# Expected output: ['Ever tried ever failed, no matter try again, fail again, fail better.']
```

This simple test transcribes an included sample audio file to verify that the installation is working correctly.

Sources: [README.md:122-131]()

## Installation Workflow

The following diagram outlines the complete installation workflow for Moonshine:

```mermaid
flowchart TD
    subgraph "Moonshine Installation Workflow"
        direction TB
        
        Start["Begin Installation"] --> Prereq["Check Prerequisites\n- Python ≥3.8\n- Disk Space"]
        Prereq --> CreateEnv["Create Virtual Environment"]
        CreateEnv --> ChooseImpl{"Choose Implementation"}
        
        ChooseImpl -->|"For standard environments"| Keras["Install useful-moonshine"]
        ChooseImpl -->|"For resource-constrained devices"| ONNX["Install useful-moonshine-onnx"]
        
        Keras --> ChooseBackend{"Choose Backend"}
        ChooseBackend -->|"Default"| PyTorch["Install with PyTorch backend"]
        ChooseBackend -->|"Option"| TensorFlow["Install with TensorFlow backend"]
        ChooseBackend -->|"Option"| JAX["Install with JAX backend"]
        
        PyTorch --> SetPT["export KERAS_BACKEND=torch"]
        TensorFlow --> SetTF["export KERAS_BACKEND=tensorflow"]
        JAX --> SetJAX["export KERAS_BACKEND=jax"]
        
        SetPT & SetTF & SetJAX --> TestKeras["Test keras-based installation:\nimport moonshine\nmoonshine.transcribe(...)"]
        ONNX --> TestONNX["Test ONNX installation:\nimport moonshine_onnx\nmoonshine_onnx.transcribe(...)"]
        
        TestKeras & TestONNX --> Complete["Installation Complete"]
    end
```

Sources: [README.md:62-131]()

## Common Issues and Troubleshooting

### PyTorch Backend Warning

When using the PyTorch backend, you might see the following warning:

```
UserWarning: You are using a softmax over axis 3 of a tensor of shape torch.Size([1, 8, 1, 1])
```

This is a benign warning that occurs during the first token in the decoding loop when the attention score matrix's shape is 1x1. You can safely ignore it or run with `python -W ignore` to suppress the warning.

Sources: [README.md:193-196]()

### Environment Variables Not Persisting

If you're setting the `KERAS_BACKEND` environment variable and it's not persisting between terminal sessions, you may want to add it to your shell profile:

- For bash: Add the export command to your `~/.bashrc` or `~/.bash_profile`
- For zsh: Add to `~/.zshrc`
- For Windows: Add as a system environment variable through the System Properties dialog

## Next Steps

After successfully installing Moonshine, you can:

1. Learn about the API usage in the [API Reference](#4)
2. Try out the demo applications such as the [Live Captioning Demo](#5.1)
3. Explore [model types and capabilities](#1.2) to understand which model best fits your needs

For more advanced usage patterns and integration options, refer to the [Integration with External Frameworks](#7) section.

Sources: [README.md:54-60]()

---

# Page: Model Types and Capabilities

# Model Types and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the different Moonshine model variants, their sizes, performance characteristics, and intended use cases. It provides technical details to help developers choose the most appropriate model for their specific application needs. For information about installation options, see [Installation Guide](#1.1). For details on the underlying architecture, see [Core Architecture](#2).

## Moonshine Model Variants

Moonshine currently offers two primary model variants, each optimized for different trade-offs between size, speed, and accuracy.

| Model | Size | Target Use Cases |
|-------|------|-----------------|
| `moonshine/tiny` | ~190MB | Resource-constrained devices, real-time applications with low latency requirements |
| `moonshine/base` | ~400MB | Applications requiring higher accuracy while still maintaining reasonable performance |

Both models support English language only in the current release.

Sources: [README.md:44-45]()

## Model Architecture Overview

```mermaid
graph TD
    subgraph "Moonshine Model Family"
        tiny["moonshine/tiny\n~190MB"]
        base["moonshine/base\n~400MB"]
    end
    
    subgraph "Internal Structure"
        audio["Audio Input"] --> preproc["AudioPreprocessor"]
        preproc --> encoder["Encoder Model"]
        encoder --> decoder["Decoder Model"]
        decoder --> tokens["Token Output"]
        tokens --> text["Transcribed Text"]
    end
    
    tiny --> internal_tiny["Internal Architecture"]
    base --> internal_base["Internal Architecture"]
    
    internal_tiny -.-> preproc
    internal_base -.-> preproc
    
    subgraph "Common Characteristics"
        char1["English language support"]
        char2["Optimized for shorter audio segments"]
        char3["Compute scales with audio length"]
    end
```

Both model variants share the same underlying encoder-decoder architecture but differ in parameter count and layer dimensions, which affects their size, speed, and accuracy characteristics.

Sources: [README.md:43-45]()

## Performance Characteristics

### Word Error Rate (WER)

Moonshine models achieve word error rates (WER) that are better than similarly-sized Whisper models from OpenAI across a variety of benchmark datasets:

#### Tiny Model WER Comparison

| Dataset | Moonshine/tiny | Whisper tiny.en |
|---------|---------------|-----------------|
| Average | **12.66** | 12.81 |
| AMI | 22.77 | 24.24 |
| Earnings22 | 21.25 | 19.12 |
| Gigaspeech | 14.41 | 14.08 |
| LS Clean | 4.52 | 5.66 |
| LS Other | 11.71 | 15.45 |
| SPGISpeech | 7.70 | 5.93 |
| Tedlium | 5.64 | 5.97 |
| Voxpopuli | 13.27 | 12.00 |

#### Base Model WER Comparison

| Dataset | Moonshine/base | Whisper base.en |
|---------|---------------|-----------------|
| Average | **10.07** | 10.32 |
| AMI | 17.79 | 21.13 |
| Earnings22 | 17.65 | 15.09 |
| Gigaspeech | 12.19 | 12.83 |
| LS Clean | 3.23 | 4.25 |
| LS Other | 8.18 | 10.35 |
| SPGISpeech | 5.46 | 4.26 |
| Tedlium | 5.22 | 4.87 |
| Voxpopuli | 10.81 | 9.76 |

Sources: [README.md:9-41]()

### Processing Efficiency

A key differentiator of Moonshine models is that their compute requirements scale with the length of input audio, unlike Whisper models that process everything in fixed 30-second chunks. This characteristic provides significant performance benefits:

- 10-second audio segments are processed approximately 5x faster than with Whisper while maintaining comparable or better WER
- Shorter audio clips are processed more quickly, making the models ideal for real-time applications
- The adaptive processing approach is more efficient for voice command recognition and live transcription scenarios

Sources: [README.md:43-45]()

## Deployment Options and Runtime Comparison

```mermaid
graph TD
    subgraph "Moonshine Models"
        tiny["moonshine/tiny\n~190MB"]
        base["moonshine/base\n~400MB"]
    end
    
    subgraph "Deployment Paths"
        keras["Keras-based Deployment"]
        onnx["ONNX-based Deployment"]
        hf["HuggingFace Transformers"]
        ct["CTranslate2 (experimental)"]
    end
    
    subgraph "Keras Backends"
        torch["PyTorch Backend"]
        tf["TensorFlow Backend"]
        jax["JAX Backend"]
    end
    
    tiny --> keras
    tiny --> onnx
    tiny --> hf
    tiny --> ct
    
    base --> keras
    base --> onnx
    base --> hf
    base --> ct
    
    keras --> torch
    keras --> tf
    keras --> jax
    
    subgraph "Target Environments"
        server["Server Environments"]
        desktop["Desktop Applications"]
        mobile["Mobile Devices"]
        web["Web Browsers"]
        sbc["Single Board Computers\n(e.g., Raspberry Pi)"]
    end
    
    torch --> server
    torch --> desktop
    tf --> server
    tf --> desktop
    jax --> server
    jax --> desktop
    
    onnx --> server
    onnx --> desktop
    onnx --> mobile
    onnx --> web
    onnx --> sbc
```

Moonshine models can be deployed through multiple runtime environments, each offering different advantages:

1. **Keras-based Deployment**
   - Supports PyTorch, TensorFlow, and JAX backends
   - Best for development environments and integration with existing ML workflows
   - Accessed through the `useful-moonshine` package

2. **ONNX-based Deployment**
   - Optimized for resource-constrained environments
   - Preferable for deployment on devices like Raspberry Pi
   - Runs in web browsers through ONNX Runtime Web
   - Accessed through the `useful-moonshine-onnx` package

3. **HuggingFace Transformers**
   - Integration with the popular transformers ecosystem
   - Models available as `UsefulSensors/moonshine-tiny` and `UsefulSensors/moonshine-base`

4. **CTranslate2 (Experimental)**
   - Optimized for inference speed
   - Currently available in an experimental branch

Sources: [README.md:62-69](), [README.md:147-171]()

## Use Cases and Applications

Moonshine models are particularly well-suited for:

1. **Live Transcription**
   - Real-time captioning of speech
   - Video conferencing applications
   - Meeting transcription

2. **Voice Command Recognition**
   - Smart home devices
   - Voice-activated controls
   - Assistive technology

3. **Edge and Embedded Deployment**
   - On-device processing without internet connectivity
   - Privacy-preserving speech recognition
   - IoT devices with limited computational resources

4. **Browser-based Applications**
   - Web applications requiring speech-to-text functionality
   - Client-side processing without server dependencies

Sources: [README.md:7-9](), [README.md:137-146]()

## Model Selection Guidelines

When choosing between the available Moonshine models, consider these factors:

| Consideration | Recommendation |
|---------------|----------------|
| **Device Constraints** | For highly resource-constrained devices (mobile, SBCs), use `moonshine/tiny` with ONNX runtime |
| **Accuracy Requirements** | When higher accuracy is needed and resources permit, use `moonshine/base` |
| **Real-time Requirements** | Both models support real-time applications, but `moonshine/tiny` offers lower latency |
| **Deployment Environment** | For browser deployment, use ONNX runtime. For server deployment, any runtime is suitable |
| **Audio Length** | Both models scale efficiently with audio length, unlike fixed-chunk models |

### Performance-Size Trade-off

The primary trade-off to consider is between model size and accuracy:

- `moonshine/tiny` (190MB): Smaller footprint with 12.66% average WER
- `moonshine/base` (400MB): Approximately 2x larger with 10.07% average WER (20% relative improvement)

For many applications, the tiny model provides sufficient accuracy while maximizing deployment flexibility, particularly on edge devices.

## API Usage Example

Both model variants can be used with the same API. Here's a basic example of transcribing audio:

With Keras backend:
```python
import moonshine
transcription = moonshine.transcribe("path/to/audio.wav", "moonshine/tiny")
```

With ONNX runtime:
```python
import moonshine_onnx
transcription = moonshine_onnx.transcribe("path/to/audio.wav", "moonshine/tiny")
```

For most applications, the model can be referenced simply as `"moonshine/tiny"` or `"moonshine/base"`, and the appropriate model files will be automatically downloaded if not already present.

Sources: [README.md:124-131]()

## Summary

Moonshine offers two model variants optimized for speech recognition tasks with different size-performance characteristics. The `tiny` model (190MB) provides excellent performance for resource-constrained environments, while the `base` model (400MB) offers enhanced accuracy for applications where resources permit. Both models feature compute requirements that scale with audio length, making them particularly well-suited for real-time applications and shorter audio segments.

The flexible deployment options through Keras, ONNX, HuggingFace, and CTranslate2 allow developers to choose the most appropriate runtime for their specific use case, ranging from browser-based applications to server deployments.

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model-card.md](model-card.md)
- [moonshine/__init__.py](moonshine/__init__.py)
- [moonshine/assets/beckett.wav](moonshine/assets/beckett.wav)
- [moonshine/model.py](moonshine/model.py)

</details>



## Purpose and Scope

This document outlines the core architecture of the Moonshine speech-to-text system, focusing on the fundamental components and interactions that enable audio transcription. It covers the structural design of the model pipeline, from audio input to text output, detailing the encoder-decoder architecture, key classes, and data flow patterns.

For installation instructions, see [Installation Guide](#1.1). For ONNX-specific implementation details, see [ONNX Implementation](#3). For usage examples and API documentation, see [API Reference](#4).

## System Overview

Moonshine is a lightweight speech recognition system designed around an encoder-decoder architecture. The system transforms raw audio into text through a three-stage pipeline: audio preprocessing, encoding, and decoding.

```mermaid
flowchart LR
    A["Audio Input"] --> P["AudioPreprocessor"]
    P --> E["Encoder"]
    E --> AF["Audio Features"]
    AF --> D["Decoder"]
    D --> T["Text Tokens"]
    T --> TO["Text Output"]
    
    subgraph "Core Moonshine Pipeline"
        P
        E
        AF
        D
    end
```

Sources: [moonshine/model.py:5-633]()

## Component Architecture

The Moonshine model consists of three primary components that work together to process audio and generate transcriptions:

```mermaid
classDiagram
    class Moonshine {
        preprocessor: AudioPreprocessor
        encoder: Encoder
        decoder: Decoder
        generate(audio, max_len)
    }
    
    class AudioPreprocessor {
        preprocess: Model
        __call__(inputs)
    }
    
    class Encoder {
        encoder: Model
        __call__(x, seq_len)
    }
    
    class Decoder {
        embedding_layer: ReversibleEmbedding
        decoder_layers: [DecoderLayer]
        post_norm: LayerNormalization
        uncached_call(inputs, context, seq_len)
        cached_call(inputs, context, seq_len, cache)
    }
    
    Moonshine --> AudioPreprocessor
    Moonshine --> Encoder
    Moonshine --> Decoder
```

Sources: [moonshine/model.py:578-633]()

### Moonshine Class

The `Moonshine` class serves as the main entry point for model operations. It integrates the three core components and provides the primary interface for generating transcriptions from audio.

Key attributes:
- `preprocessor`: Handles audio preprocessing
- `encoder`: Encodes preprocessed audio into features
- `decoder`: Converts audio features to text tokens

Key method:
- `generate(audio, max_len)`: Processes audio through the entire pipeline and returns tokens

Sources: [moonshine/model.py:578-633]()

## Audio Preprocessing

The `AudioPreprocessor` transforms raw audio waveforms into features suitable for the encoder. It applies a series of convolutional layers to extract meaningful representations from the audio signal.

```mermaid
flowchart LR
    A["Audio Input [None, 1]"] --> C1["Conv1D
    (dim, kernel=127, stride=64)"]
    C1 --> T1["Tanh"]
    T1 --> GN["GroupNormalization"]
    GN --> C2["Conv1D
    (2*dim, kernel=7, stride=3)"]
    C2 --> G1["GELU"]
    G1 --> C3["Conv1D
    (dim, kernel=3, stride=2)"]
    C3 --> G2["GELU"]
    G2 --> O["Output [None, dim]"]
```

Sources: [moonshine/model.py:6-32]()

The audio preprocessing architecture applies downsampling and feature extraction through:
1. Initial 1D convolution with a large kernel (127) and stride (64)
2. Tanh activation and group normalization
3. Two additional convolutional layers with GELU activations
4. Progressive reduction in temporal dimension while increasing feature dimension

## Encoder Architecture

The encoder transforms preprocessed audio features into a contextual representation that captures the semantic content of the speech.

```mermaid
flowchart TB
    subgraph "Encoder"
        Input["Preprocessed Audio"] --> Layers["Encoder Layers (x n_layers)"]
        Layers --> FN["Final LayerNorm"]
        FN --> Output["Encoded Features"]
        
        subgraph "Encoder Layer"
            In["Input"] --> N1["LayerNorm"]
            N1 --> A["Multi-Head Attention with RoPE"]
            A --> Add1["Add (Residual)"]
            Add1 --> N2["LayerNorm"]
            N2 --> FF["Feed-Forward Network"]
            FF --> Add2["Add (Residual)"]
            Add2 --> Out["Output"]
        end
    end
```

Sources: [moonshine/model.py:205-237]()

Key components of the encoder:
- **Rotary Position Embedding (RoPE)**: Provides positional information to the self-attention mechanism
- **Multiple encoder layers**: Each containing self-attention and feed-forward blocks
- **Residual connections**: Help maintain gradient flow during training
- **Layer normalization**: Stabilizes the learning process

## Decoder Architecture

The decoder converts the encoded audio features into text tokens using a sequence-to-sequence approach. It employs a cross-attention mechanism to attend to the encoded audio features.

```mermaid
flowchart TB
    subgraph "Decoder"
        Input["Token Input"] --> Embed["Token Embedding"]
        Embed --> Layers["Decoder Layers (x n_layers)"]
        EncFeatures["Encoder Features"] --> Layers
        Layers --> PostNorm["Final LayerNorm"]
        PostNorm --> Rev["Reversible Embedding"]
        Rev --> Logits["Token Logits"]
        
        subgraph "Decoder Layer"
            In["Input"] --> N1["LayerNorm 1"]
            N1 --> A1["Causal Self-Attention with RoPE"]
            A1 --> Add1["Add (Residual)"]
            Add1 --> N2["LayerNorm 2"]
            N2 --> A2["Cross-Attention with Encoder"]
            EncFeat["Encoder Features"] --> A2
            A2 --> Add2["Add (Residual)"]
            Add2 --> N3["LayerNorm 3"]
            N3 --> FF["Feed-Forward Network"]
            FF --> Add3["Add (Residual)"]
            Add3 --> Out["Output"]
        end
    end
```

Sources: [moonshine/model.py:348-577]()

Key components of the decoder:
- **Embedding layer**: Converts token indices to vectors
- **Causal self-attention**: Ensures autoregressive behavior (tokens can only attend to previous tokens)
- **Cross-attention**: Allows the decoder to attend to relevant parts of the audio encoding
- **Cache mechanism**: Enables efficient inference by caching keys and values from previous steps
- **Reversible embedding**: Uses the same weight matrix for both embedding and output projection (weight tying)

## Inference Process

The inference process demonstrates how all components work together to generate text from audio:

```mermaid
sequenceDiagram
    participant Audio as Audio Input
    participant Preprocessor as AudioPreprocessor
    participant Encoder as Encoder
    participant Decoder as Decoder
    participant Output as Text Output
    
    Audio->>Preprocessor: Raw audio
    Preprocessor->>Encoder: Preprocessed features
    Encoder->>Decoder: Encoded audio features
    Note over Decoder: Initialize with <BOS> token
    
    loop Until <EOS> or max_len
        Decoder->>Decoder: Generate next token
        Decoder->>Decoder: Update cache
    end
    
    Decoder->>Output: Token sequence
```

Sources: [moonshine/model.py:610-633]()

The inference workflow:
1. Raw audio is processed through the `AudioPreprocessor`
2. Preprocessed audio is encoded by the `Encoder`
3. The `Decoder` starts with a beginning-of-sequence (BOS) token
4. The decoder generates tokens autoregressively, using previously generated tokens and encoder output
5. Generation continues until an end-of-sequence (EOS) token is predicted or max length is reached

## Model Variants

Moonshine comes in two primary model variants with different parameter sizes and capabilities:

| Model | Parameters | Dimensions | Encoder Layers | Decoder Layers |
|-------|------------|------------|----------------|----------------|
| tiny  | 27M        | 288        | 6              | 6              |
| base  | 61M        | 416        | 8              | 8              |

Sources: [moonshine/model.py:647-656](), [model-card.md:9-14]()

## Attention Mechanisms

Moonshine implements several specialized attention mechanisms:

```mermaid
classDiagram
    class MHAWithRope {
        call(query, value, key, rot_pos_emb)
    }
    
    class MHACausalWithRope {
        call(query, value, key, rot_pos_emb, value_cache, key_cache)
        _compute_causal_mask()
    }
    
    class MHAPrecomputedKV {
        call(query, value, key, key_cache, value_cache)
    }
    
    class RotaryEmbedding {
        inv_freq
        call(t)
    }
    
    MHAWithRope --> RotaryEmbedding : uses
    MHACausalWithRope --> RotaryEmbedding : uses
```

Sources: [moonshine/model.py:59-345]()

Key attention components:
- **MHAWithRope**: Multi-head attention with Rotary Position Embedding (RoPE) for the encoder
- **MHACausalWithRope**: Causal multi-head attention with RoPE for the decoder's self-attention
- **MHAPrecomputedKV**: Cross-attention mechanism for the decoder to attend to encoder outputs
- **RotaryEmbedding**: Implementation of RoPE that encodes relative positions directly in the attention space

## Feed-Forward Networks

Moonshine utilizes two types of feed-forward networks:

```mermaid
flowchart LR
    subgraph "FFLinearGelu"
        IL["Input"] --> D1["Dense (dim*ff_mult)"]
        D1 --> G["GELU"]
        G --> D2["Dense (dim)"]
        D2 --> OL["Output"]
    end
    
    subgraph "FFSwiGLU"
        IS["Input"] --> DS["Dense (dim*ff_mult*2)"]
        DS --> Split["Split"]
        Split --> V["Value Path"]
        Split --> Ga["Gate Path"]
        Ga --> Si["SiLU"]
        V --> Mult["Multiply"]
        Si --> Mult
        Mult --> DO["Dense (dim)"]
        DO --> OS["Output"]
    end
```

Sources: [moonshine/model.py:82-121]()

The two feed-forward network implementations:
- **FFLinearGelu**: Traditional feed-forward network with GELU activation
- **FFSwiGLU**: SwiGLU variant with gating mechanism for improved performance

## Model Initialization and Loading

```mermaid
flowchart TD
    Start["load_model()"] --> Check["Check model_name"]
    Check --> |"moonshine/base"| Create1["Create Moonshine(416, 416, 8, 8, 8)"]
    Check --> |"moonshine/tiny"| Create2["Create Moonshine(288, 288, 8, 6, 6)"]
    Create1 --> GetWeights1["Download weights from HuggingFace"]
    Create2 --> GetWeights2["Download weights from HuggingFace"]
    GetWeights1 --> Load1["model._load_weights()"]
    GetWeights2 --> Load2["model._load_weights()"]
    Load1 --> Return1["Return model"]
    Load2 --> Return2["Return model"]
```

Sources: [moonshine/model.py:636-656]()

The model loading process:
1. The `load_model` function takes a model name parameter
2. Based on the model name, it creates a `Moonshine` instance with appropriate parameters
3. Model weights are downloaded from HuggingFace Hub
4. Weights are loaded into the preprocessor, encoder, and decoder components
5. The configured model is returned, ready for inference

## Data Flow

The complete data flow through the Moonshine system during inference:

```mermaid
flowchart LR
    Audio["Audio Input
    [batch, samples, 1]"] --> Preproc["AudioPreprocessor"]
    Preproc --> EncInput["Preprocessed Audio
    [batch, seq_len, dim]"]
    EncInput --> Encoder["Encoder"]
    Encoder --> EncOutput["Audio Features
    [batch, enc_seq_len, dim]"]
    Token["Initial Token [1]"] --> Dec1["Decoder (Uncached)"]
    EncOutput --> Dec1
    Dec1 --> Token1["Token 1"]
    Token1 --> Dec2["Decoder (Cached)"]
    EncOutput --> Dec2
    Dec1 --> |"Cache"| Dec2
    Dec2 --> Token2["Token 2"]
    Token2 --> DecN["Decoder (Cached)..."]
    EncOutput --> DecN
    Dec2 --> |"Cache"| DecN
    DecN --> TokenN["Token N"]
    TokenN --> |"Until EOS (2) or max_len"| Tokens["Final Token Sequence"]
```

Sources: [moonshine/model.py:610-633]()

The key flow steps during inference:
1. Audio is preprocessed by downsampling and feature extraction
2. The encoder processes the audio features into a context-rich representation
3. The decoder begins with a start token and generates the first output token
4. Subsequent tokens are generated using cached computations from previous steps
5. Generation continues until an end token is produced or maximum length is reached

---

# Page: Audio Preprocessing

# Audio Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moonshine/assets/beckett.wav](moonshine/assets/beckett.wav)
- [moonshine/model.py](moonshine/model.py)
- [moonshine/transcribe.py](moonshine/transcribe.py)

</details>



This page documents the audio preprocessing components in the Moonshine speech-to-text system. Audio preprocessing transforms raw audio signals into feature representations suitable for the encoder-decoder model architecture. For information about the encoder-decoder architecture itself, see [Encoder-Decoder Architecture](#2.2).

## Overview of Audio Preprocessing Pipeline

The Moonshine system processes audio through a sequence of operations before passing it to the encoder:

```mermaid
flowchart LR
    subgraph "Audio Preprocessing Pipeline"
        A["Audio Input"] --> B["load_audio()"]
        B --> C["assert_audio_size()"]
        C --> D["AudioPreprocessor"]
        D --> E["Processed Features"]
    end
    
    E --> F["Encoder"]
    
    subgraph "Implementation Components"
        AA["transcribe.py: load_audio()"] -.-> B
        BB["transcribe.py: assert_audio_size()"] -.-> C
        CC["model.py: AudioPreprocessor"] -.-> D
    end
```

**Audio Preprocessing Flow Diagram**

Sources: [moonshine/transcribe.py:9-17](), [moonshine/transcribe.py:20-26](), [moonshine/model.py:6-32]()

## Audio Loading and Validation

Before processing, audio must be loaded into the correct format and validated:

### Audio Loading

The `load_audio` function handles loading audio from different input types:

```mermaid
flowchart TD
    A["load_audio()"] --> B{"Is input a file path?"}
    B -->|"Yes"| C["Load with librosa (sr=16kHz)"]
    B -->|"No"| D["Use provided tensor"]
    C --> E["Add batch dimension"]
    D --> F["Return audio tensor"]
    E --> F
```

**Audio Loading Process Diagram**

Sources: [moonshine/transcribe.py:9-17]()

Key implementation details:
- Accepts file paths or pre-loaded audio tensors
- Uses librosa to load audio files at 16kHz sample rate
- Ensures the tensor has the correct batch dimension format
- Returns a tensor with shape `[batch, samples]`

### Audio Validation

The `assert_audio_size` function validates that the audio meets Moonshine's requirements:

```mermaid
flowchart LR
    A["assert_audio_size()"] --> B["Check tensor shape"]
    B --> C["Calculate duration"]
    C --> D{"0.1s < duration < 64s?"}
    D -->|"Yes"| E["Return duration"]
    D -->|"No"| F["Raise assertion error"]
```

**Audio Validation Process Diagram**

Sources: [moonshine/transcribe.py:20-26]()

Validation constraints:
- Audio must have shape `[batch, samples]`
- Duration must be between 0.1 and 64 seconds
- Audio longer than 64 seconds must be segmented before processing

## AudioPreprocessor Architecture

The `AudioPreprocessor` class implements a neural network for feature extraction:

```mermaid
flowchart LR
    subgraph "AudioPreprocessor"
        A["Input [batch, samples, 1]"] --> B["Conv1D (kernel=127, stride=64)"]
        B --> C["tanh"]
        C --> D["GroupNorm"]
        D --> E["Conv1D (kernel=7, stride=3)"]
        E --> F["GELU"]
        F --> G["Conv1D (kernel=3, stride=2)"]
        G --> H["GELU"]
        H --> I["Output [batch, frames, dim]"]
    end
```

**AudioPreprocessor Network Architecture Diagram**

Sources: [moonshine/model.py:6-32]()

| Layer | Parameters | Function |
|-------|------------|----------|
| Conv1D | filters=dim, kernel_size=127, stride=64, no bias | Initial feature extraction |
| Activation | tanh | Non-linearity |
| GroupNormalization | groups=1, epsilon=1e-5 | Normalization |
| Conv1D | filters=2*dim, kernel_size=7, stride=3 | Feature processing |
| Activation | gelu | Non-linearity |
| Conv1D | filters=dim, kernel_size=3, stride=2 | Feature reduction |
| Activation | gelu | Final non-linearity |

Sources: [moonshine/model.py:6-32]()

### Feature Extraction and Downsampling

The AudioPreprocessor performs significant downsampling of the input audio:

1. The first convolution with stride 64 reduces the sequence length by 64x
2. The second convolution with stride 3 reduces it further by 3x
3. The third convolution with stride 2 reduces it by another 2x

This results in a total reduction of 64 × 3 × 2 = 384x. For example, one second of audio at 16kHz (16,000 samples) becomes approximately 41-42 frames.

Sources: [moonshine/model.py:6-32]()

## Integration with the Speech-to-Text Pipeline

The AudioPreprocessor is integrated into the overall Moonshine system as follows:

```mermaid
flowchart TD
    subgraph "transcribe() function"
        A["Audio Input"] --> B["load_audio()"]
        B --> C["assert_audio_size()"]
        C --> D["model.generate()"]
        D --> E["Text Output"]
    end
    
    subgraph "generate() method"
        F["Audio"] --> G["AudioPreprocessor"]
        G --> H["Encoder"]
        H --> I["Decoder"]
        I --> J["Tokens"]
    end
    
    C -.-> F
    D -.-> J
```

**Integration in the Speech-to-Text Pipeline Diagram**

Sources: [moonshine/transcribe.py:29-40](), [moonshine/model.py:610-633]()

In the `generate` method of the `Moonshine` class, the audio preprocessing steps are:

1. Calculate maximum output length (defaults to 6 tokens per second of audio)
2. Process audio through the AudioPreprocessor
3. Pass the preprocessed features to the encoder
4. Generate tokens using the decoder
5. Convert tokens to text using the tokenizer

Sources: [moonshine/model.py:610-633](), [moonshine/transcribe.py:29-40]()

## Technical Implementation Details

### AudioPreprocessor Implementation

The `AudioPreprocessor` is implemented as a Keras Sequential model with the following structure:

```python
preprocess = keras.Sequential(
    [conv1, tanh, group_norm, conv2, gelu1, conv3, gelu2]
)
```

This structure allows for efficient forward pass computation and weight loading.

Sources: [moonshine/model.py:6-32]()

### Dimension Parameters

The dimensionality of the AudioPreprocessor depends on the model size:

| Model | Input Dimension | Output Dimension |
|-------|----------------|------------------|
| moonshine/tiny | [batch, samples, 1] | [batch, samples/384, 288] |
| moonshine/base | [batch, samples, 1] | [batch, samples/384, 416] |

Sources: [moonshine/model.py:648-656]()

## Performance Considerations

The audio preprocessing has significant implications for model performance:

1. **Memory usage**: The preprocessing step reduces the sequence length by 384x, greatly reducing memory requirements for the encoder.

2. **Computation efficiency**: The convolutional architecture allows for efficient parallel computation on GPUs.

3. **Timing constraints**: The model supports audio segments between 0.1 and 64 seconds. Longer audio must be pre-segmented.

Sources: [moonshine/transcribe.py:20-26](), [moonshine/model.py:6-32]()

---

# Page: Encoder-Decoder Architecture

# Encoder-Decoder Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moonshine/assets/beckett.wav](moonshine/assets/beckett.wav)
- [moonshine/model.py](moonshine/model.py)

</details>



## Purpose and Scope

This document details the encoder-decoder architecture implemented in the Moonshine speech-to-text system. It explains how audio inputs are transformed into text through a series of specialized neural network components. For information about audio preprocessing specifically, see [Audio Preprocessing](#2.1). For details about the tokenization system, see [Tokenization System](#2.3).

## High-Level Architecture Overview

The Moonshine model implements a sequence-to-sequence architecture that consists of three main components:

1. **Audio Preprocessor**: Transforms raw audio into feature representations
2. **Encoder**: Processes audio features to extract contextual representations
3. **Decoder**: Generates text tokens based on the encoded audio representations

### Architectural Flow Diagram

```mermaid
flowchart TD
    subgraph "Moonshine Architecture"
        Audio["Audio Input"] --> Preprocessor["AudioPreprocessor"]
        Preprocessor --> Encoder["Encoder"]
        Encoder --> EncoderOutput["Audio Features"]
        EncoderOutput --> Decoder["Decoder"]
        Decoder --> Tokens["Output Tokens"]
    end
    
    subgraph "Implementation Classes"
        AP["AudioPreprocessor class"]
        EN["Encoder class"]
        DE["Decoder class"]
        MS["Moonshine class"]
    end
    
    Preprocessor -.-> AP
    Encoder -.-> EN
    Decoder -.-> DE
    MS -.-> AP
    MS -.-> EN
    MS -.-> DE
```

Sources: [moonshine/model.py:578-633](), [moonshine/model.py:6-32](), [moonshine/model.py:205-237](), [moonshine/model.py:487-577]()

## Audio Preprocessor

The audio preprocessor transforms raw audio waveforms into a representation suitable for the encoder. It uses a series of convolutional layers to downsample and extract features from the audio signal.

```mermaid
flowchart LR
    subgraph "AudioPreprocessor"
        direction TB
        input["Raw Audio Input"] --> conv1["Conv1D(dim, kernel=127, stride=64)"]
        conv1 --> tanh["Tanh Activation"]
        tanh --> norm["GroupNormalization"]
        norm --> conv2["Conv1D(2*dim, kernel=7, stride=3)"]
        conv2 --> gelu1["GELU Activation"]
        gelu1 --> conv3["Conv1D(dim, kernel=3, stride=2)"]
        conv3 --> gelu2["GELU Activation"]
        gelu2 --> output["Audio Features"]
    end
```

Sources: [moonshine/model.py:6-32]()

The audio preprocessor applies substantial downsampling to the input audio:
- First convolution: stride of 64
- Second convolution: stride of 3
- Third convolution: stride of 2

This reduces the sequence length significantly, allowing the encoder to process longer audio segments efficiently.

## Encoder Architecture

The encoder transforms preprocessed audio features into a high-dimensional representation that captures the semantic content of the speech. It consists of multiple encoder layers, each employing attention mechanisms with rotary positional embeddings.

### Encoder Structure

```mermaid
flowchart TD
    subgraph "Encoder"
        AudioFeatures["Preprocessed Audio Features"] --> EncoderLayers["Multiple Encoder Layers"]
        EncoderLayers --> FinalNorm["Final LayerNorm"]
        FinalNorm --> EncodedFeatures["Encoded Features"]
    end
    
    subgraph "EncoderLayer Structure"
        input["Layer Input"] --> norm1["LayerNorm"]
        norm1 --> attn["Self-Attention with RoPE"]
        attn --> residual1["Residual Connection"]
        residual1 --> norm2["LayerNorm"]
        norm2 --> ff["Feed Forward Network"]
        ff --> residual2["Residual Connection"]
        residual2 --> output["Layer Output"]
    end
    
    EncoderLayers -.-> EncoderLayer
```

Sources: [moonshine/model.py:205-237](), [moonshine/model.py:124-161]()

### Encoder Components

1. **Rotary Positional Embedding (RoPE)**: Encodes positional information directly into the attention mechanism, allowing the model to understand sequence order.

2. **Self-Attention with RoPE**: Each position in the sequence attends to all positions, with rotary positional embeddings providing sequence ordering.

3. **Feed-Forward Network**: Either a standard feedforward network with GELU activation or a SwiGLU variant, depending on the configuration.

The encoder takes a sequence of audio features and outputs a sequence of encoded representations of the same length. The representations contain the semantic information needed by the decoder to generate text.

## Decoder Architecture

The decoder generates text tokens autoregressively by attending to both previously generated tokens and the encoded audio features from the encoder.

### Decoder Structure

```mermaid
flowchart TD
    subgraph "Decoder"
        Tokens["Input Tokens"] --> Embedding["Token Embedding"]
        Embedding --> DecoderLayers["Multiple Decoder Layers"]
        DecoderLayers --> FinalNorm["Final LayerNorm"]
        FinalNorm --> Projection["Linear Projection"]
        Projection --> Logits["Output Logits"]
    end
    
    subgraph "DecoderLayer Structure"
        input["Layer Input"] --> norm1["LayerNorm"]
        norm1 --> self_attn["Causal Self-Attention with RoPE"]
        self_attn --> residual1["Residual Connection"]
        residual1 --> norm2["LayerNorm"]
        norm2 --> cross_attn["Cross-Attention to Encoder Outputs"]
        cross_attn --> residual2["Residual Connection"]
        residual2 --> norm3["LayerNorm"]
        norm3 --> ff["Feed Forward Network"]
        ff --> residual3["Residual Connection"]
        residual3 --> output["Layer Output"]
    end
    
    DecoderLayers -.-> DecoderLayer
    EncoderOutput["Encoder Outputs"] --> cross_attn
```

Sources: [moonshine/model.py:487-577](), [moonshine/model.py:348-466]()

### Decoder Components

1. **Token Embedding**: Converts token IDs to vector representations.

2. **Causal Self-Attention with RoPE**: Allows each position to attend only to previous positions, with rotary positional embeddings for sequence ordering.

3. **Cross-Attention**: Allows the decoder to attend to the encoder outputs, connecting the audio features to text generation.

4. **Feed-Forward Network**: Either a standard feedforward network with GELU activation or a SwiGLU variant (more commonly used in the decoder).

5. **ReversibleEmbedding**: A special embedding layer that can also project in the reverse direction, allowing the same weights to be used for both embedding and final linear projection.

The decoder implements two key execution modes:
- **Uncached**: For processing the first token where no previous context exists
- **Cached**: For efficient processing of subsequent tokens by reusing computed keys and values

Sources: [moonshine/model.py:469-477](), [moonshine/model.py:501-526](), [moonshine/model.py:528-572]()

## Text Generation Process

The generation process in Moonshine follows an autoregressive approach, where tokens are generated one by one.

```mermaid
sequenceDiagram
    participant Audio as "Audio Input"
    participant Preproc as "AudioPreprocessor"
    participant Enc as "Encoder"
    participant Dec as "Decoder"
    participant Output as "Output Tokens"
    
    Audio->>Preproc: Raw audio waveform
    Preproc->>Enc: Preprocessed audio features
    Enc->>Dec: Encoded audio features
    
    Note over Dec: Initialize with start token (1)
    
    loop Until EOS token (2) or max length
        Dec->>Dec: Generate logits for next token
        Dec->>Output: Append new token
        Note over Dec: Update cache for efficient processing
    end
```

Sources: [moonshine/model.py:610-633]()

The generation process:

1. Audio is preprocessed and encoded once.
2. The decoder starts with a start token (ID 1).
3. The decoder generates logits for the next token.
4. The token with the highest probability is selected.
5. If the token is the end-of-sequence token (ID 2), generation stops.
6. Otherwise, the token is added to the output and steps 3-5 are repeated.
7. Generation also stops if the maximum length is reached.

The model uses caching for efficiency, storing the key and value states from previous positions so they don't need to be recomputed.

## Implementation Details

### Model Variants

Moonshine provides two model sizes with different parameter counts:

| Model | Hidden Dimension | Encoder Layers | Decoder Layers | Approximate Size |
|-------|------------------|----------------|----------------|------------------|
| tiny  | 288              | 6              | 6              | ~190MB           |
| base  | 416              | 8              | 8              | ~400MB           |

Sources: [moonshine/model.py:647-656]()

### Attention Mechanism

The attention mechanisms in both encoder and decoder use rotary positional embeddings (RoPE) to incorporate positional information. This approach embeds position directly in the attention computation rather than using separate positional embeddings.

The key functions for RoPE implementation are:
- `rotate_half`: Performs the rotation operation on half the dimensions
- `apply_rotary_pos_emb`: Applies the rotary embeddings to the queries and keys

Sources: [moonshine/model.py:35-56](), [moonshine/model.py:164-193]()

### Feed-Forward Networks

The model supports two types of feed-forward networks:
1. **FFLinearGelu**: Standard feed-forward network with GELU activation
2. **FFSwiGLU**: SwiGLU variant that uses a gating mechanism for better performance

The decoder typically uses SwiGLU while the encoder uses the standard GELU by default.

Sources: [moonshine/model.py:82-121]()

### Caching Mechanism

The decoder implements an optimized caching mechanism to store key and value tensors from previous timesteps:
- For the first token, the `uncached_call` method is used
- For subsequent tokens, the `cached_call` method reuses previously computed keys and values

This caching significantly improves generation speed for longer sequences.

Sources: [moonshine/model.py:371-466]()

---

# Page: Tokenization System

# Tokenization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moonshine/assets/tokenizer.json](moonshine/assets/tokenizer.json)
- [moonshine/transcribe.py](moonshine/transcribe.py)
- [moonshine/version.py](moonshine/version.py)
- [requirements.txt](requirements.txt)

</details>



The Tokenization System is a critical component in the Moonshine speech-to-text pipeline responsible for converting numerical token sequences output by the model's decoder into human-readable text. This page documents the tokenizer's architecture, implementation, and role within the wider Moonshine system.

## Overview

The Moonshine Tokenization System provides a bidirectional mapping between text and token IDs, with the primary function in this speech recognition context being the decoding of model outputs into text transcriptions. The system is based on the Hugging Face `tokenizers` library and uses a predefined vocabulary stored in a JSON configuration file.

```mermaid
graph TD
    subgraph "Moonshine Processing Pipeline"
        Audio["Audio Input"] --> Preproc["Audio Preprocessing"]
        Preproc --> Enc["Encoder"]
        Enc --> Dec["Decoder"]
        Dec --> TokenIDs["Token IDs"]
        TokenIDs --> Tokenizer["Tokenizer.decode_batch()"]
        Tokenizer --> Text["Transcribed Text"]
    end
```

Sources: [moonshine/transcribe.py:39-40]()

## Tokenizer Implementation

Moonshine uses the Hugging Face `tokenizers` library (version 0.19.0 or higher) to handle tokenization operations. The tokenizer is initialized from a configuration file stored in the assets directory.

```mermaid
graph LR
    subgraph "Tokenizer Loading Process"
        LoadFunc["load_tokenizer()"] --> TokenizerFile["tokenizer.json"]
        TokenizerFile --> TokenizerObj["Tokenizer Object"]
        TokenizerObj --> DecodeMethod["decode_batch() method"]
    end
```

The implementation is straightforward, with the tokenizer being loaded once and then used to decode token sequences:

```python
def load_tokenizer():
    tokenizer_file = ASSETS_DIR / "tokenizer.json"
    tokenizer = tokenizers.Tokenizer.from_file(str(tokenizer_file))
    return tokenizer
```

Sources: [moonshine/transcribe.py:43-46]()

## Vocabulary Structure

The Moonshine tokenizer vocabulary consists of regular tokens for text representation and special tokens for specific functions. The vocabulary is defined in the `tokenizer.json` file.

### Special Tokens

The tokenizer includes several categories of special tokens:

| Token Type | Examples | Function |
|------------|----------|----------|
| Control Tokens | `<unk>`, `<s>`, `</s>` | Handling unknown tokens, start/end of sequence |
| Timestamp Tokens | `<<ST_0>>` to `<<ST_445>>` | Representing timing information in the audio |

These special tokens are critical for proper functioning of the speech recognition system, enabling accurate transcription and timing information.

```mermaid
graph TD
    subgraph "Tokenizer Vocabulary Structure"
        VocabFile["tokenizer.json"]
        
        VocabFile --> RegularTokens["Regular Text Tokens"]
        VocabFile --> SpecialTokens["Special Tokens"]
        
        SpecialTokens --> ControlTokens["Control Tokens<br>(&lt;unk&gt;, &lt;s&gt;, &lt;/s&gt;)"]
        SpecialTokens --> TimestampTokens["Timestamp Tokens<br>(&lt;&lt;ST_0&gt;&gt; to &lt;&lt;ST_445&gt;&gt;)"]
    end
```

Sources: [moonshine/assets/tokenizer.json:4-4013]()

## Integration in the Transcription Pipeline

The tokenizer is a key element in the transcription process, converting the numerical token outputs from the model's decoder into human-readable text.

```mermaid
flowchart LR
    subgraph "Transcription Function Flow"
        Audio["Audio"] --> LoadAudio["load_audio()"]
        LoadAudio --> ValidateSize["assert_audio_size()"]
        ValidateSize --> ModelGenerate["model.generate()"]
        ModelGenerate --> TokenIDs["Token IDs"]
        TokenIDs --> LoadTokenizer["load_tokenizer()"]
        LoadTokenizer --> Decode["tokenizer.decode_batch()"]
        Decode --> TranscribedText["Transcribed Text"]
    end
```

Within the transcription process:

1. Audio is loaded and validated
2. The model processes the audio and generates token IDs
3. The tokenizer decodes these tokens into text

This is implemented in the `transcribe` function:

```python
def transcribe(audio, model="moonshine/base"):
    # Model loading and validation...
    audio = load_audio(audio)
    assert_audio_size(audio)
    
    tokens = model.generate(audio)
    return load_tokenizer().decode_batch(tokens)
```

Sources: [moonshine/transcribe.py:29-40]()

## Timestamp Tokens

A notable feature of the Moonshine tokenizer is its extensive collection of timestamp tokens (`<<ST_0>>` through `<<ST_445>>`). These allow the model to associate text with specific time points in the audio, which is essential for applications like live captioning.

```mermaid
graph TD
    subgraph "Timestamp Token System"
        AudioStream["Audio Stream"] --> |"Processing"| TokenStream["Token Stream"]
        TokenStream --> |"Contains"| RegularTokens["Text Tokens"]
        TokenStream --> |"Contains"| TimestampTokens["Timestamp Tokens"]
        
        TimestampTokens --> |"Maps to"| TimePoints["Time Points in Audio"]
        
        RegularTokens --> |"Decoded to"| Text["Displayed Text"]
        TimestampTokens --> |"Controls"| Timing["Display Timing"]
    end
```

The timestamp tokens have IDs starting from 32000, as shown in the tokenizer configuration, and allow precise synchronization between transcribed text and the original audio.

Sources: [moonshine/assets/tokenizer.json:34-4013]()

## Using the Tokenizer

The tokenizer is typically used implicitly through the `transcribe` function, which handles the entire process from audio to text. However, if needed, the tokenizer can be accessed directly:

```python
# Example of direct tokenizer usage
from moonshine.transcribe import load_tokenizer

# Get the tokenizer
tokenizer = load_tokenizer()

# Decode token IDs to text
text = tokenizer.decode_batch([[1, 100, 200, 2]])
```

The tokenizer is initialized from a JSON configuration file, making it consistent across all Moonshine implementations, including both Keras-based and ONNX-based versions.

Sources: [moonshine/transcribe.py:43-46]()

## Relationship to Other Components

The tokenization system functions as the final step in the speech-to-text pipeline, converting the model's numerical output into human-readable text. It works in conjunction with the encoder-decoder architecture described in [Encoder-Decoder Architecture](#2.2).

```mermaid
graph TD
    subgraph "Moonshine Component Interactions"
        Audio["Audio Input"] --> AudioPreproc["Audio Preprocessor"]
        AudioPreproc --> Encoder["Encoder"]
        Encoder --> Decoder["Decoder"]
        Decoder --> Tokens["Token IDs"]
        Tokens --> Tokenizer["Tokenizer"]
        Tokenizer --> Text["Transcribed Text"]
        
        Direction["Left to Right: Data Flow"]
    end
```

The tokenizer's role is specifically to handle the transition from the model's internal token representation to the final text output that applications consume.

Sources: [moonshine/transcribe.py:29-40]()

## Technical Requirements

The tokenization system requires the `tokenizers` library version 0.19.0 or higher, as specified in the project's requirements file.

Sources: [requirements.txt:2]()

---

# Page: ONNX Implementation

# ONNX Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [moonshine-onnx/src/model.py](moonshine-onnx/src/model.py)

</details>



This page documents the ONNX implementation of the Moonshine speech-to-text system. The ONNX (Open Neural Network Exchange) implementation is specifically designed for deployment on resource-constrained devices and environments where the full Keras-based models may be impractical. For information about the Keras implementation, see [Core Architecture](#2).

## Purpose and Benefits

The ONNX implementation provides a lightweight, cross-platform solution for running Moonshine models with minimal dependencies. Key benefits include:

- **Reduced resource requirements**: Optimized for devices with limited computational power
- **Cross-platform compatibility**: Runs on a wide range of hardware and operating systems
- **Simplified deployment**: Fewer dependencies compared to the Keras-based implementation
- **Browser compatibility**: Can be used in web applications via ONNX Runtime Web

```mermaid
graph TD
    subgraph "Moonshine Model Options"
        K["Keras Models"]
        O["ONNX Models"]
    end
    
    subgraph "Usage Environments"
        D["Desktop/Server"]
        R["Resource-constrained Devices"]
        W["Web Browsers"]
        M["Mobile Devices"]
    end
    
    K --> D
    O --> D
    O --> R
    O --> W
    O --> M
```

Sources: [README.md:62-121]()

## Model Structure

The Moonshine ONNX implementation consists of two separate ONNX models that work together:

1. **Encoder Model**: Processes audio input to create hidden state representations
2. **Decoder Model**: Generates text tokens from the encoder's hidden states

Both models are packaged and accessible through the `MoonshineOnnxModel` class, which provides a unified interface for transcription.

```mermaid
graph TD
    subgraph "MoonshineOnnxModel Architecture"
        MOM["MoonshineOnnxModel"]
        EM["encoder: ONNX InferenceSession"]
        DM["decoder: ONNX InferenceSession"]
        G["generate() method"]
        
        MOM --> EM
        MOM --> DM
        MOM --> G
        
        EM --> |"processes"| A["Audio Input"]
        DM --> |"generates"| T["Text Tokens"]
        
        subgraph "Model Configuration"
            C1["num_layers"]
            C2["num_key_value_heads"]
            C3["head_dim"]
            C4["decoder_start_token_id = 1"]
            C5["eos_token_id = 2"]
        end
        
        MOM --> C1
        MOM --> C2
        MOM --> C3
        MOM --> C4
        MOM --> C5
    end
```

Sources: [moonshine-onnx/src/model.py:15-47]()

The `MoonshineOnnxModel` class automatically configures itself based on the selected model size:

| Model Type | Layers | Key-Value Heads | Head Dimension |
|------------|--------|-----------------|----------------|
| tiny       | 6      | 8               | 36             |
| base       | 8      | 8               | 52             |

Sources: [moonshine-onnx/src/model.py:34-43]()

## Installation and Setup

To use the Moonshine ONNX implementation, you need to install the `useful-moonshine-onnx` package:

```
pip install useful-moonshine-onnx@git+https://git@github.com/usefulsensors/moonshine.git#subdirectory=moonshine-onnx
```

This package has minimal dependencies, making it suitable for resource-constrained environments. Once installed, you can use it to transcribe audio:

```python
import moonshine_onnx
moonshine_onnx.transcribe("path/to/audio.wav", "moonshine/tiny")
```

Sources: [README.md:113-121](), [README.md:127-131]()

## Inference Process

The inference process in the ONNX implementation follows a sequence of steps orchestrated by the `generate` method:

```mermaid
graph TD
    A["Audio Input [1, num_samples]"] --> E["Encoder Model"]
    E --> H["Hidden States"]
    H --> D["Decoder Model"]
    
    subgraph "Autoregressive Decoding Loop"
        I["Initialize with Start Token (1)"]
        L["Loop until max_len or EOS token"]
        P["Predict Next Token"]
        U["Update Key-Value Cache"]
        
        I --> L
        L --> P
        P --> |"Token != EOS"| U
        U --> L
        P --> |"Token == EOS"| END["End Generation"]
    end
    
    D --> I
    
    END --> R["Return Token Sequence"]
```

Sources: [moonshine-onnx/src/model.py:52-93]()

The inference process takes the following steps:

1. The encoder processes the audio input to produce hidden states
2. The decoder is initialized with a start token (ID = 1)
3. In a loop, the decoder predicts the next token using the encoder's hidden states and previously generated tokens
4. If the end-of-sequence token (ID = 2) is generated or the maximum length is reached, generation stops
5. Key-value caches are maintained for efficient inference

### Key-Value Caching

The ONNX implementation uses key-value caching to speed up the autoregressive decoding process. This approach stores the attention keys and values from previous decoding steps to avoid recomputing them.

```mermaid
graph TD
    subgraph "Key-Value Cache Structure"
        KVC["past_key_values dictionary"]
        
        subgraph "For each layer (0 to num_layers-1)"
            L["Layer i"]
            
            subgraph "For each attention type"
                DK["decoder.key"]
                DV["decoder.value"]
                EK["encoder.key"]
                EV["encoder.value"]
            end
            
            L --> DK
            L --> DV
            L --> EK
            L --> EV
        end
        
        KVC --> L
    end
    
    P["Prediction Step"] --> |"Updates"| KVC
    KVC --> |"Feeds into"| P
```

Sources: [moonshine-onnx/src/model.py:62-69](), [moonshine-onnx/src/model.py:89-91]()

## Model Loading

The ONNX models can be loaded in two ways:

1. **From local files**: Providing a directory containing the encoder and decoder ONNX files
2. **From Hugging Face Hub**: Automatically downloading the models if a model name is provided

```mermaid
flowchart TD
    subgraph "MoonshineOnnxModel Initialization"
        I["__init__(models_dir, model_name, model_precision)"]
        
        C{"models_dir is None?"}
        
        L["Load from Local Files"]
        H["Load from HuggingFace Hub"]
        
        I --> C
        C -->|"No"| L
        C -->|"Yes"| H
        
        L --> S["Create ONNX InferenceSession objects"]
        H --> S
        
        S --> CF["Configure model parameters based on model_name"]
    end
```

Sources: [moonshine-onnx/src/model.py:16-47](), [moonshine-onnx/src/model.py:1-12]()

## Usage Example

Here's a basic example of how to use the ONNX implementation for transcription:

```python
import numpy as np
import moonshine_onnx
from moonshine_onnx.model import MoonshineOnnxModel

# Load the model
model = MoonshineOnnxModel(model_name="moonshine/tiny")

# Load audio (assuming it's a 16kHz mono numpy array)
audio = np.load("audio.npy")  # Shape should be [1, num_samples]

# Generate tokens
tokens = model.generate(audio)

# Convert tokens to text
# (This would typically be done with a tokenizer, but simplified here)
```

For most use cases, the higher-level `moonshine_onnx.transcribe()` function is recommended as it handles audio loading and tokenization.

Sources: [README.md:127-131]()

## Performance Considerations

The ONNX implementation offers several performance advantages:

1. **Adaptive processing time**: Processing time scales with audio length, unlike fixed-chunk approaches
2. **Model size options**: Choose between "tiny" (~190MB) and "base" (~400MB) depending on resource constraints
3. **Key-value caching**: Efficient auto-regressive decoding through caching of previous computation
4. **Cross-platform optimization**: ONNX Runtime applies platform-specific optimizations

For resource-constrained devices like single-board computers (e.g., Raspberry Pi), the ONNX implementation is particularly recommended over the Keras-based alternatives.

Sources: [README.md:43-45]()

## Related Pages

- For information about converting Keras models to ONNX format, see [Model Conversion](#3.2)
- For API documentation of the ONNX implementation, see [ONNX API](#4.2)
- For examples of using the ONNX implementation in demos, see [Demo Applications](#5)

---

# Page: ONNX Model Structure

# ONNX Model Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moonshine-onnx/src/model.py](moonshine-onnx/src/model.py)
- [moonshine/tools/convert_to_onnx.py](moonshine/tools/convert_to_onnx.py)

</details>



This document details the internal structure of the ONNX model implementation in the Moonshine system. It focuses on how the speech-to-text model is organized when using the ONNX runtime. For information about converting models to ONNX format, see [Model Conversion](#3.2).

## Overview

The Moonshine ONNX implementation divides the speech recognition model into two primary components: an encoder for processing audio and a decoder for generating text. This separation enables efficient inference and optimal use of computational resources.

```mermaid
graph TD
    subgraph "Moonshine ONNX Model Structure"
        A["Audio Input"] --> E["encoder_model.onnx"]
        E --> HS["Hidden State"]
        HS --> D["decoder_model_merged.onnx"]
        ST["Start Token"] --> D
        D --> T["Generated Tokens"]
        KV["Key-Value Cache"] <--> D
    end
```

Sources: [moonshine-onnx/src/model.py:15-47](), [moonshine-onnx/src/model.py:52-93]()

## Model Components

The ONNX implementation consists of two core model files:

| Component | Filename | Purpose |
|-----------|----------|---------|
| Encoder | `encoder_model.onnx` | Processes audio input into hidden representations |
| Decoder | `decoder_model_merged.onnx` | Generates text tokens from encoded representations |

These components are loaded and managed by the `MoonshineOnnxModel` class, which provides a unified interface for the entire speech-to-text process.

```mermaid
classDiagram
    class MoonshineOnnxModel {
        +encoder: InferenceSession
        +decoder: InferenceSession
        +num_layers: int
        +num_key_value_heads: int
        +head_dim: int
        +decoder_start_token_id: int
        +eos_token_id: int
        +__init__(models_dir, model_name, model_precision)
        +generate(audio, max_len)
        -_load_weights_from_hf_hub(model_name, model_precision)
    }
```

Sources: [moonshine-onnx/src/model.py:15-47]()

## Model Loading and Initialization

The `MoonshineOnnxModel` can be initialized in two ways:

1. From a local directory containing the ONNX model files
2. By downloading model files from the Hugging Face Hub

```mermaid
flowchart TD
    Start["Initialize MoonshineOnnxModel"] --> CheckDir{"models_dir\nprovided?"}
    CheckDir -->|Yes| LoadLocal["Load encoder and decoder\nfrom local directory"]
    CheckDir -->|No| LoadHF["Download models from\nHugging Face Hub"]
    LoadLocal --> InitSessions["Initialize ONNX\nInference Sessions"]
    LoadHF --> InitSessions
    InitSessions --> SetParams["Set model parameters\nbased on model type"]
    SetParams --> Ready["Model ready for inference"]
```

Sources: [moonshine-onnx/src/model.py:16-47](), [moonshine-onnx/src/model.py:1-12](), [moonshine-onnx/src/model.py:48-50]()

## Model Variants and Parameters

Moonshine offers two model variants with different parameter configurations:

| Parameter | Tiny Model | Base Model |
|-----------|------------|------------|
| Number of layers | 6 | 8 |
| Number of key-value heads | 8 | 8 |
| Head dimension | 36 | 52 |

These parameters affect both the model size and performance. The model type is automatically detected during initialization and the appropriate parameters are set.

Sources: [moonshine-onnx/src/model.py:34-43]()

## Inference Process: The Generate Method

The `generate` method is the main interface for performing inference. It processes audio input and produces a sequence of tokens that can be converted to text.

```mermaid
sequenceDiagram
    participant A as "Audio Input"
    participant E as "Encoder"
    participant D as "Decoder"
    participant T as "Generated Tokens"
    
    A->>E: Process audio (shape [1, num_audio_samples])
    E->>D: last_hidden_state
    
    Note over D: Initialize past_key_values with zeros
    Note over D: Start with decoder_start_token_id
    
    loop Until max_len or EOS token
        D->>D: Process current token with encoder states
        D->>T: Add next predicted token
        
        alt if not EOS token
            D->>D: Update past_key_values cache
            D->>D: Set input_ids to next token
        else if EOS token
            D->>T: Finish generation
        end
    end
```

The inference process includes:

1. Running the audio through the encoder to get hidden states
2. Initializing an empty key-value cache for the decoder
3. Starting generation with a special start token (token ID: 1)
4. Iteratively generating new tokens until:
   - The maximum length is reached (by default, estimated as 6 tokens per second of audio)
   - An end-of-sequence token is generated (token ID: 2)
5. For each iteration after the first, using the cached key-value pairs for efficiency

Sources: [moonshine-onnx/src/model.py:52-93]()

## Key-Value Caching Mechanism

A key optimization in the ONNX model is the key-value caching mechanism. This allows the model to avoid recomputing attention values for previously processed tokens.

```mermaid
graph TD
    subgraph "Key-Value Cache Structure"
        KV["past_key_values"] --> L1["Layer 0...num_layers-1"]
        L1 --> AT1["Attention Types:\ndecoder, encoder"]
        AT1 --> KVP["Pairs: key, value"]
        KVP --> DS["Dimensions:\n[batch, num_kv_heads, seq_len, head_dim]"]
    end
```

During initialization, the cache is filled with zeros. After each decoding step, the cache is updated with new key-value pairs, significantly speeding up the generation process.

Sources: [moonshine-onnx/src/model.py:62-69](), [moonshine-onnx/src/model.py:89-91]()

## Relationship to Original Model Structure

The ONNX model structure reflects the underlying architecture of the Keras-based model but is optimized for inference:

```mermaid
graph LR
    subgraph "Original Keras Model"
        KP["Preprocessor"]
        KE["Encoder"]
        KD["Decoder"]
        KP --> KE --> KD
    end
    
    subgraph "ONNX Model"
        OE["encoder_model.onnx"]
        OD["decoder_model_merged.onnx"]
        OE --> OD
    end
    
    KP --> |"Convert"| OE
    KE --> |"Convert"| OE
    KD --> |"Convert"| OD
```

The conversion process handles the transformation from the multi-component Keras model to the simplified two-component ONNX structure, optimizing for inference performance.

Sources: [moonshine/tools/convert_to_onnx.py:7-16](), [moonshine/tools/convert_to_onnx.py:33-70]()

## Technical Specifications and Constants

The ONNX model includes several important constants:

- `decoder_start_token_id`: 1 (used to begin generation)
- `eos_token_id`: 2 (marks the end of generation)

These token IDs are consistent across all model variants and are essential for proper token sequence generation.

Sources: [moonshine-onnx/src/model.py:45-46]()

## Integration with ONNX Runtime

The model uses ONNX Runtime for efficient inference across different platforms:

```mermaid
graph TD
    subgraph "Integration with ONNX Runtime"
        OM["MoonshineOnnxModel"] --> ORT["onnxruntime.InferenceSession"]
        ORT --> ERTS["Encoder Session"]
        ORT --> DRTS["Decoder Session"]
        ERTS --> RUN["Run Inference"]
        DRTS --> RUN
    end
```

This integration allows the model to leverage platform-specific optimizations provided by ONNX Runtime, ensuring efficient execution on various hardware configurations.

Sources: [moonshine-onnx/src/model.py:17-32](), [moonshine-onnx/src/model.py:60-81]()

## Conclusion

The ONNX model structure in Moonshine is designed for efficiency and ease of deployment. By separating the encoder and decoder components and implementing an effective caching mechanism, the model achieves optimal performance across different platforms while maintaining the quality of speech recognition.

---

# Page: Model Conversion

# Model Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moonshine/tools/convert_to_onnx.py](moonshine/tools/convert_to_onnx.py)

</details>



## Purpose and Scope

This document explains how to convert Moonshine Keras models to ONNX format. The conversion is a critical step in the Moonshine deployment pipeline, enabling models to run efficiently on resource-constrained devices and in browser environments. For information about the structure of the resulting ONNX models, see [ONNX Model Structure](#3.1).

## Overview of Model Conversion

The Moonshine system provides a dedicated tool for converting Keras-based models to ONNX format. This conversion is necessary to leverage the performance benefits and cross-platform compatibility of ONNX runtime in deployment scenarios.

```mermaid
flowchart LR
    KM["Keras Model"]
    OE["ONNX Exporter"]
    OM["ONNX Models"]
    
    subgraph "Conversion Process"
        KM -- "convert_to_onnx.py" --> OE
        OE --> OM
    end
    
    subgraph "ONNX Components"
        PP["preprocess.onnx"]
        EN["encode.onnx"]
        UD["uncached_decode.onnx"]
        CD["cached_decode.onnx"]
    end
    
    OM --> PP
    OM --> EN
    OM --> UD
    OM --> CD
```

Sources: [moonshine/tools/convert_to_onnx.py:1-74]()

## Conversion Architecture

The conversion process decomposes the unified Keras model into separate ONNX models for each functional component. This decomposition allows for more efficient execution and easier optimization in the ONNX runtime environment.

```mermaid
flowchart TD
    subgraph "Keras Model Components"
        KP["model.preprocessor.preprocess"]
        KE["model.encoder.encoder"]
        KU["model.decoder.uncached_call"]
        KC["model.decoder.cached_call"]
    end
    
    subgraph "Conversion Process"
        CT["convert_and_store()"]
    end
    
    subgraph "ONNX Models"
        OP["preprocess.onnx"]
        OE["encode.onnx"]
        OU["uncached_decode.onnx"]
        OC["cached_decode.onnx"]
    end
    
    KP --> CT --> OP
    KE --> CT --> OE
    KU --> CT --> OU
    KC --> CT --> OC
```

Sources: [moonshine/tools/convert_to_onnx.py:7-15](), [moonshine/tools/convert_to_onnx.py:33-70]()

## Conversion Tool

The conversion process is implemented in the `convert_to_onnx.py` script, which uses the `tf2onnx` library to convert Keras models to ONNX format. The script takes two command-line arguments:

1. The name of the Moonshine model to convert (e.g., "moonshine/tiny")
2. The output directory where the ONNX models will be saved

The script requires TensorFlow as the Keras backend during conversion.

Sources: [moonshine/tools/convert_to_onnx.py:18-74]()

## Component-Specific Conversion Details

### Preprocessor Conversion

The preprocessor component is converted with a single input signature:
- A tensor of shape `[None, None]` with float32 data type

This represents variable-sized audio input.

Sources: [moonshine/tools/convert_to_onnx.py:33-37]()

### Encoder Conversion

The encoder component is converted with the following input signatures:
- A tensor of shape `[None, None, model.dim]` with float32 data type (processed audio features)
- A tensor of shape `[1]` with int32 data type (sequence length)

The encoder processes the audio features into an embedding space.

Sources: [moonshine/tools/convert_to_onnx.py:41-48]()

### Decoder Conversion

Two decoder functions are converted:

1. **Uncached Decoder**: Used for the first decoding step
   - Input tensor of shape `[None, None]` with int32 data type (token IDs)
   - Context tensor of shape `[None, None, model.dim]` with float32 data type (encoder outputs)
   - Sequence length tensor of shape `[1]` with int32 data type

2. **Cached Decoder**: Used for subsequent decoding steps with cache for efficiency
   - Same inputs as uncached decoder
   - Additional cache tensors for attention state

Sources: [moonshine/tools/convert_to_onnx.py:50-70]()

## Input Signature Specifications

The following table summarizes the input signatures used for each component:

| Component | Input Signatures | Description |
|-----------|------------------|-------------|
| Preprocessor | `[None, None]` (float32) | Variable-sized audio input |
| Encoder | `[None, None, model.dim]` (float32), `[1]` (int32) | Processed audio features and sequence length |
| Uncached Decoder | `[None, None]` (int32), `[None, None, model.dim]` (float32), `[1]` (int32) | Token IDs, encoder context, and sequence length |
| Cached Decoder | Same as uncached + cache tensors | Includes additional tensors for attention cache |

Sources: [moonshine/tools/convert_to_onnx.py:33-70]()

## Conversion Process Details

```mermaid
sequenceDiagram
    participant User
    participant Script as "convert_to_onnx.py"
    participant Moonshine as "moonshine"
    participant TF2ONNX as "tf2onnx"
    participant ONNX as "onnx"
    participant FS as "File System"
    
    User->>Script: Execute with model name and output dir
    Script->>Script: Verify TensorFlow backend
    Script->>Moonshine: Load model(model_name)
    Moonshine-->>Script: Return Keras model
    Script->>FS: Create output directory
    
    Script->>TF2ONNX: from_keras(preprocessor, input_signature)
    TF2ONNX-->>Script: Return ONNX model
    Script->>ONNX: save_model(preprocess.onnx)
    
    Script->>TF2ONNX: from_keras(encoder, input_signature)
    TF2ONNX-->>Script: Return ONNX model
    Script->>ONNX: save_model(encode.onnx)
    
    Script->>TF2ONNX: from_keras(uncached_decoder, input_signature)
    TF2ONNX-->>Script: Return ONNX model
    Script->>ONNX: save_model(uncached_decode.onnx)
    
    Script->>TF2ONNX: from_keras(cached_decoder, input_signature)
    TF2ONNX-->>Script: Return ONNX model
    Script->>ONNX: save_model(cached_decode.onnx)
    
    Script-->>User: Conversion complete
```

Sources: [moonshine/tools/convert_to_onnx.py:7-15](), [moonshine/tools/convert_to_onnx.py:18-74]()

## Using the Conversion Tool

To convert a Moonshine model to ONNX format, run the following command:

```bash
python -m moonshine.tools.convert_to_onnx <model_name> <output_directory>
```

For example:

```bash
python -m moonshine.tools.convert_to_onnx moonshine/tiny ./moonshine_tiny_onnx
```

This will create four ONNX model files in the specified output directory:
- `preprocess.onnx`
- `encode.onnx`
- `uncached_decode.onnx`
- `cached_decode.onnx`

Sources: [moonshine/tools/convert_to_onnx.py:18-31]()

## Requirements and Considerations

1. **TensorFlow Backend**: The conversion script requires TensorFlow as the Keras backend and will assert this requirement.

2. **Dependencies**: The script requires the following dependencies:
   - `tf2onnx` for conversion
   - `onnx` for saving the models
   - `tensorflow` as the Keras backend

3. **Model Compatibility**: The conversion process is designed for Moonshine models and assumes the specific architecture of these models.

4. **External Storage**: The conversion process does not support external storage for ONNX models and will assert this requirement.

Sources: [moonshine/tools/convert_to_onnx.py:14](), [moonshine/tools/convert_to_onnx.py:22-24]()

## Integration with the Moonshine Ecosystem

After conversion, the ONNX models can be used with the `useful-moonshine-onnx` package for deployment on various platforms, including resource-constrained devices and web browsers.

```mermaid
flowchart TB
    subgraph "Conversion Process"
        KB["Keras-based Model"]
        CT["convert_to_onnx.py"]
        OM["ONNX Models"]
        
        KB --> CT --> OM
    end
    
    subgraph "Deployment Options"
        UMO["useful-moonshine-onnx"]
        WD["Web Demo"]
        LC["Live Captions"]
        WR["WebRTC Demo"]
        
        OM --> UMO
        UMO --> WD
        UMO --> LC
        UMO --> WR
    end
```

The converted ONNX models work with the ONNX runtime, which provides optimized execution across different platforms and devices.

Sources: [moonshine/tools/convert_to_onnx.py:1-74]()

## Summary

The model conversion process is a crucial step in deploying Moonshine models to various platforms. By converting Keras models to ONNX format, the system achieves:

1. Better cross-platform compatibility
2. Improved performance on resource-constrained devices
3. The ability to run models in web browsers
4. A decomposed architecture that allows for more efficient execution

The conversion tool provided in the Moonshine codebase makes this process straightforward, requiring only the model name and an output directory.

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model-card.md](model-card.md)
- [moonshine/__init__.py](moonshine/__init__.py)
- [moonshine/transcribe.py](moonshine/transcribe.py)

</details>



This page documents the main APIs provided by the Moonshine system for speech-to-text transcription. It covers both the Keras-based implementation and the ONNX-based implementation. For an overview of the system architecture, see [Core Architecture](#2) and for information about model types, see [Model Types and Capabilities](#1.2).

## API Overview

Moonshine provides two main API implementations:
1. **Keras-based API** - For flexible deployment with multiple backend options (PyTorch, TensorFlow, JAX)
2. **ONNX-based API** - For efficient deployment on resource-constrained devices

Both APIs share a similar interface pattern, with the primary functionality centered around transcribing audio to text.

```mermaid
graph TD
    subgraph "Moonshine API Structure"
        subgraph "Keras API"
            KT["transcribe()"]
            KB["benchmark()"]
            KL["load_model()"]
            KLA["load_audio()"]
            KLT["load_tokenizer()"]
            
            KL --> KM["Moonshine class"]
            KT --> KL
            KT --> KLA
            KT --> KLT
            KB --> KL
            KB --> KLA
        end
        
        subgraph "ONNX API"
            OT["transcribe()"]
            OB["benchmark()"]
            OL["load_model()"]
            OLA["load_audio()"]
            OLT["load_tokenizer()"]
            
            OL --> OM["MoonshineOnnxModel class"]
            OT --> OL
            OT --> OLA
            OT --> OLT
            OB --> OL
            OB --> OLA
        end
        
        Audio["Audio Input"] --> KLA
        Audio --> OLA
        KT --> TextK["Transcribed Text"]
        OT --> TextO["Transcribed Text"]
    end
```

Sources: [moonshine/__init__.py:6-12](), [moonshine/transcribe.py:29-46]()

## Keras-based API

The Keras-based API provides the core functionality of the Moonshine system, supporting multiple backend options through Keras.

### Main Functions

#### `transcribe(audio, model="moonshine/base")`

Transcribes audio into text using the specified Moonshine model.

Parameters:
- `audio`: Path to an audio file or audio tensor of shape `[batch, samples]`
- `model`: A Moonshine model instance or a model name string (defaults to "moonshine/base")

Returns:
- A string containing the transcribed text

```mermaid
graph TD
    Audio["Audio Input"] --> LoadAudio["load_audio()"]
    LoadAudio --> ValidateAudio["assert_audio_size()"]
    ValidateAudio --> Model["Moonshine.generate()"]
    Model --> Tokens["Token IDs"]
    Tokens --> Tokenizer["load_tokenizer().decode_batch()"]
    Tokenizer --> Text["Transcribed Text"]
```

Sources: [moonshine/transcribe.py:29-40]()

#### `benchmark(audio, model="moonshine/base")`

Benchmarks the transcription speed of a Moonshine model on the given audio.

Parameters:
- `audio`: Path to an audio file or audio tensor of shape `[batch, samples]`
- `model`: A Moonshine model instance or a model name string (defaults to "moonshine/base")

Returns:
- None (prints benchmark results to console)

The benchmark function performs the following steps:
1. Loads the specified model
2. Loads and validates the audio
3. Performs a warm-up phase (4 iterations)
4. Measures the average inference time over 8 iterations
5. Prints the results, including the real-time factor (processing time / audio duration)

Sources: [moonshine/transcribe.py:49-75]()

#### `load_model(model_name)`

Loads a Moonshine model by name.

Parameters:
- `model_name`: String identifier for the model (e.g., "moonshine/tiny", "moonshine/base")

Returns:
- A `Moonshine` model instance

Sources: [moonshine/__init__.py:6]()

### Utility Functions

#### `load_audio(audio, return_numpy=False)`

Loads audio from a file path or processes an existing audio tensor.

Parameters:
- `audio`: Path to an audio file or an existing audio tensor
- `return_numpy`: If True, returns a NumPy array; otherwise, returns a Keras tensor

Returns:
- Audio tensor of shape `[batch, samples]` at 16kHz sampling rate

Sources: [moonshine/transcribe.py:9-17]()

#### `assert_audio_size(audio)`

Validates that the audio has the correct shape and duration.

Parameters:
- `audio`: Audio tensor of shape `[batch, samples]`

Returns:
- The duration of the audio in seconds

Raises:
- `AssertionError`: If audio shape is incorrect or duration is outside the supported range (0.1s to 64s)

Sources: [moonshine/transcribe.py:20-26]()

#### `load_tokenizer()`

Loads the tokenizer used for decoding model outputs.

Returns:
- A `tokenizers.Tokenizer` instance configured for Moonshine

Sources: [moonshine/transcribe.py:43-46]()

### The `Moonshine` Class

The `Moonshine` class represents a loaded speech-to-text model.

Key methods:
- `generate(audio)`: Processes audio input and returns token IDs

Sources: [moonshine/__init__.py:6]()

## ONNX-based API

The ONNX-based API provides similar functionality to the Keras-based API but is optimized for deployment on resource-constrained devices using the ONNX runtime.

The ONNX API follows a similar pattern to the Keras API, with functions like:
- `transcribe(audio, model="moonshine/base")`
- `benchmark(audio, model="moonshine/base")`
- `load_model(model_name)`
- `load_audio(audio, return_numpy=True)`
- `load_tokenizer()`

The main difference is in the underlying implementation, which uses ONNX runtime for inference instead of Keras.

```mermaid
graph TD
    subgraph "Transcription Process"
        Audio["Audio Input"] --> LoadAudio["load_audio()"]
        LoadAudio --> ValidateSize["assert_audio_size()"]
        ValidateSize --> LoadModel["load_model() or use provided model"]
        LoadModel --> Generate["model.generate()"]
        Generate --> Tokens["Token IDs"]
        Tokens --> LoadTokenizer["load_tokenizer()"]
        LoadTokenizer --> Decode["decode_batch()"]
        Decode --> Text["Transcribed Text"]
    end
    
    subgraph "Model Components"
        M["MoonshineOnnxModel"] --> E["Encoder ONNX Model"]
        M --> D["Decoder ONNX Model"]
        Generate --> E
        E --> D
    end
```

The ONNX implementation uses a class called `MoonshineOnnxModel` that encapsulates the encoder and decoder ONNX models and provides methods for inference.

For detailed information about the ONNX implementation, see [ONNX Implementation](#3) and [ONNX API](#4.2).

## Usage Examples

### Basic Transcription

```python
import moonshine

# Transcribe from an audio file
text = moonshine.transcribe("audio.wav")
print(text)

# Load a specific model
model = moonshine.load_model("moonshine/tiny")
text = moonshine.transcribe("audio.wav", model=model)
print(text)
```

### Benchmarking

```python
import moonshine

# Benchmark the default model on an audio file
moonshine.benchmark("audio.wav")

# Benchmark a specific model
model = moonshine.load_model("moonshine/tiny")
moonshine.benchmark("audio.wav", model=model)
```

### Using the ONNX API

```python
import moonshine_onnx

# Transcribe using the ONNX implementation
text = moonshine_onnx.transcribe("audio.wav")
print(text)

# Benchmark the ONNX implementation
moonshine_onnx.benchmark("audio.wav")
```

## API Compatibility Table

| Feature | Keras API | ONNX API |
|---------|-----------|----------|
| Supported Models | tiny, base | tiny, base |
| Audio Input Formats | File path, tensor | File path, NumPy array |
| Backend Options | PyTorch, TensorFlow, JAX | ONNX Runtime |
| Memory Footprint | Higher | Lower |
| Inference Speed | Backend-dependent | Optimized for inference |
| Platform Support | All platforms with Python | All platforms with ONNX Runtime |

Sources: [moonshine/__init__.py:6-12](), [moonshine/transcribe.py:1-75]()

---

# Page: Keras API

# Keras API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model-card.md](model-card.md)
- [moonshine/__init__.py](moonshine/__init__.py)
- [moonshine/transcribe.py](moonshine/transcribe.py)

</details>



This page documents the Keras-based implementation of Moonshine, which provides the primary Python interface for loading and using Moonshine speech-to-text models. For information about the ONNX-based implementation, see [ONNX API](#4.2).

The Keras API allows you to work with Moonshine models using any of the supported Keras backends (PyTorch, TensorFlow, or JAX), providing flexibility while maintaining a consistent interface for transcription tasks.

## Core Components

The Moonshine Keras API consists of several key functions and classes that handle model loading, audio processing, and transcription.

```mermaid
graph TD
    subgraph "Moonshine Keras API"
        M["Moonshine Class"] -- "Primary model class" --> G["generate()"]
        LM["load_model()"] -- "Factory function" --> M
        
        subgraph "Audio Processing"
            LA["load_audio()"] -- "Prepares audio input" --> AAS["assert_audio_size()"]
        end
        
        subgraph "Transcription Functions"
            T["transcribe()"] -- "Main API function" --> LA
            T --> LM
            T --> LT["load_tokenizer()"]
            
            B["benchmark()"] -- "Performance testing" --> LA
            B --> LM
        end
        
        G -- "Produces token IDs" --> LT
        LT -- "Converts tokens to text" --> Output["Text Output"]
    end

    Audio["Audio Input"] --> LA
    T --> Output
```

Sources: [moonshine/transcribe.py:1-76](), [moonshine/__init__.py:1-12]()

### Moonshine Class

The `Moonshine` class is the core model class that encapsulates the encoder-decoder architecture for speech recognition. The class provides:

- A `generate` method that processes audio input and produces token outputs
- Handling of model state across encoder and decoder phases

Sources: [moonshine/__init__.py:6](), [moonshine/transcribe.py:39]()

### Model Loading

```python
load_model(model_name)
```

The `load_model` function loads a Moonshine model by name. It accepts model identifiers like "moonshine/tiny" or "moonshine/base".

Sources: [moonshine/__init__.py:6](), [moonshine/transcribe.py:31-32]()

### Audio Processing

The API provides two key functions for handling audio input:

1. **`load_audio(audio, return_numpy=False)`**: Loads audio from a file path or processes an existing audio tensor
   - Accepts file paths or audio tensors
   - Supports loading audio files using librosa (sampled at 16kHz)
   - Returns a tensor with shape [batch, samples]

2. **`assert_audio_size(audio)`**: Validates that the audio input meets the requirements
   - Ensures audio has the correct shape [batch, samples]
   - Verifies audio length is between 0.1 and 64 seconds
   - Returns the audio duration in seconds

Sources: [moonshine/transcribe.py:9-26](), [moonshine/__init__.py:11]()

### Transcription and Benchmarking

```mermaid
flowchart TD
    Start["Start transcription"] --> LA["load_audio()"]
    LA --> AAS["assert_audio_size()"]
    AAS --> LoadM{"Is model a string?"}
    LoadM -->|"Yes"| LM["load_model()"]
    LoadM -->|"No"| G["model.generate()"]
    LM --> G
    G --> LT["load_tokenizer()"]
    LT --> Decode["tokenizer.decode_batch()"]
    Decode --> Result["Return transcribed text"]
```

The API provides two main functions for transcription tasks:

1. **`transcribe(audio, model="moonshine/base")`**:
   - Main function for transcribing audio to text
   - Accepts audio input (file path or tensor) and a model name/instance
   - Handles the complete pipeline: loading audio, validating size, generating tokens, and decoding to text
   - Returns the transcribed text

2. **`benchmark(audio, model="moonshine/base")`**:
   - Measures the performance of the transcription process
   - Runs multiple warm-up passes followed by timed inference passes
   - Reports the average time to transcribe the audio segment
   - Useful for comparing performance across different backends or hardware

3. **`load_tokenizer()`**:
   - Loads the tokenizer used to decode the model's output tokens into text
   - Uses the HuggingFace tokenizers library

Sources: [moonshine/transcribe.py:29-76](), [moonshine/__init__.py:7-11]()

## Usage Examples

### Basic Transcription

```python
import moonshine

# Transcribe from an audio file
text = moonshine.transcribe("audio_file.wav")

# Or with a specific model
text = moonshine.transcribe("audio_file.wav", model="moonshine/tiny")
```

### Using a Pre-loaded Model

```python
import moonshine

# Load the model once
model = moonshine.load_model("moonshine/base")

# Use it for multiple transcriptions
text1 = moonshine.transcribe("audio_file1.wav", model=model)
text2 = moonshine.transcribe("audio_file2.wav", model=model)
```

### Performance Benchmarking

```python
import moonshine

# Benchmark transcription performance
moonshine.benchmark("audio_file.wav", model="moonshine/tiny")
# Output: Time to transcribe X.XX seconds of speech is Y.YY ms
```

Sources: [moonshine/transcribe.py:29-76]()

## Backend Configuration

The Moonshine Keras API can use different backends (PyTorch, TensorFlow, or JAX) through Keras. The backend is configured using the `KERAS_BACKEND` environment variable.

```mermaid
flowchart TD
    subgraph "Keras Backend Configuration"
        Start["Import moonshine"] --> Check["Check KERAS_BACKEND environment variable"]
        Check --> B{"Which backend?"}
        B -->|"KERAS_BACKEND=torch"| PT["PyTorch Backend"]
        B -->|"KERAS_BACKEND=tensorflow"| TF["TensorFlow Backend"]
        B -->|"KERAS_BACKEND=jax"| JAX["JAX Backend"]
        PT & TF & JAX --> M["Moonshine model loads with selected backend"]
        M --> API["API functions work consistently across backends"]
    end
```

### Setting the Backend

```python
# Set before importing keras or moonshine
import os
os.environ["KERAS_BACKEND"] = "torch"  # Options: "torch", "tensorflow", "jax"

import moonshine
```

Each backend has different installation requirements:

- PyTorch backend: `pip install "useful-moonshine"`
- TensorFlow backend: `pip install "useful-moonshine[tensorflow]"`
- JAX backend: `pip install "useful-moonshine[jax]"`

Sources: Based on system architecture diagrams

## Model Capabilities

The Keras API supports two model sizes with different capabilities:

| Model | Parameters | Memory Usage | Best For |
|-------|------------|-------------|----------|
| moonshine/tiny | 27M | ~190MB | Resource-constrained environments, real-time applications |
| moonshine/base | 61M | ~400MB | Higher accuracy with more computational resources |

Both models support English transcription and are designed for audio segments between 0.1 and 64 seconds in length.

Sources: [model-card.md:9-15](), [moonshine/transcribe.py:22-25]()

## Integration with the Moonshine Ecosystem

The Keras API serves as the foundation for the Moonshine ecosystem and can be integrated with other components:

```mermaid
graph TD
    subgraph "Moonshine Keras API Usage"
        KA["Keras API"] -- "Core implementation" --> DU["Direct Usage"]
        KA -- "Convert to ONNX" --> OX["ONNX Implementation"]
        KA -- "Integration" --> HF["HuggingFace Transformers"]
        KA -- "Integration" --> CT["CTranslate2 (Experimental)"]
    end
    
    DU -- "Python applications" --> APP1["Transcription services"]
    DU -- "Python applications" --> APP2["Live captioning"]
    
    OX -- "Web/mobile deployment" --> WEB["Browser demos"]
    OX -- "Web/mobile deployment" --> MOB["Mobile applications"]
    
    HF -- "ML pipelines" --> ML["Enhanced ML workflows"]
    CT -- "Optimization" --> OPT["Further optimized applications"]
```

To integrate with external frameworks or convert to ONNX format, see [Integration with External Frameworks](#7) and [Model Conversion](#3.2).

Sources: Based on system architecture diagrams

## Performance Considerations

When using the Keras API, consider the following performance factors:

1. **Backend Selection**: Different backends (PyTorch, TensorFlow, JAX) may perform differently depending on your hardware.

2. **Model Size**: The tiny model is faster but less accurate than the base model.

3. **Batch Processing**: Processing multiple audio segments at once can be more efficient than processing them individually.

4. **Hardware Acceleration**: GPU acceleration can significantly improve performance, especially for the base model.

5. **Memory Usage**: The model remains in memory between calls, so reusing a loaded model is more efficient than loading it for each transcription.

For detailed performance benchmarks, see [Performance and Benchmarking](#6).

Sources: [moonshine/transcribe.py:49-76]()

---

# Page: ONNX API

# ONNX API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moonshine-onnx/src/__init__.py](moonshine-onnx/src/__init__.py)
- [moonshine-onnx/src/model.py](moonshine-onnx/src/model.py)
- [moonshine-onnx/src/transcribe.py](moonshine-onnx/src/transcribe.py)

</details>



This document provides detailed documentation for the ONNX-based API of the Moonshine speech-to-text system. The ONNX implementation offers optimized performance for deployment on various devices, especially resource-constrained environments. For information about the Keras-based implementation, see [Keras API](#4.1).

## Overview

The Moonshine ONNX API provides a streamlined interface for loading, running, and benchmarking ONNX-optimized speech recognition models. It offers similar functionality to the Keras implementation but with platform-specific optimizations and a simplified API.

```mermaid
graph TD
    subgraph "Moonshine ONNX API Structure"
        M["MoonshineOnnxModel"] --> |"Core functionality"| G["generate()"]
        T["transcribe()"] --> |"Uses"| M
        T --> |"Uses"| LA["load_audio()"]
        T --> |"Uses"| LT["load_tokenizer()"]
        B["benchmark()"] --> |"Uses"| M
        B --> |"Uses"| LA
    end

    Audio["Audio Input"] --> LA
    LA --> T
    T --> Text["Transcribed Text"]
```

Sources: [moonshine-onnx/src/__init__.py:6-12](), [moonshine-onnx/src/transcribe.py:25-41]()

## Core Components

### MoonshineOnnxModel

The `MoonshineOnnxModel` class is the central component of the ONNX API, managing the encoder-decoder model and providing inference capabilities.

```mermaid
classDiagram
    class MoonshineOnnxModel {
        +encoder: ONNXInferenceSession
        +decoder: ONNXInferenceSession
        +num_layers: int
        +num_key_value_heads: int
        +head_dim: int
        +decoder_start_token_id: int
        +eos_token_id: int
        +__init__(models_dir, model_name, model_precision)
        +_load_weights_from_hf_hub(model_name, model_precision)
        +generate(audio, max_len)
    }
```

#### Initialization

The model can be initialized in two ways:
1. From a local directory containing ONNX model files
2. From Hugging Face Hub by specifying a model name

```python
# From local directory
model = MoonshineOnnxModel(models_dir="/path/to/models")

# From Hugging Face Hub
model = MoonshineOnnxModel(model_name="moonshine/tiny")
```

Sources: [moonshine-onnx/src/model.py:15-47]()

#### Supported Models

| Model Name | Layers | Key-Value Heads | Head Dimension | Approximate Size |
|------------|--------|-----------------|----------------|------------------|
| tiny       | 6      | 8               | 36             | ~190MB           |
| base       | 8      | 8               | 52             | ~400MB           |

Sources: [moonshine-onnx/src/model.py:34-43]()

### API Functions

#### transcribe()

The main function for converting audio to text.

```python
text = transcribe(audio, model="moonshine/base")
```

Parameters:
- `audio`: Path to audio file or numpy array of shape `[batch, samples]`
- `model`: Model name string or `MoonshineOnnxModel` instance

Returns:
- Transcribed text as a string

Sources: [moonshine-onnx/src/transcribe.py:25-35]()

#### benchmark()

Evaluates the performance of the model on a given audio input.

```python
benchmark(audio, model="moonshine/base")
```

Parameters:
- `audio`: Path to audio file or numpy array
- `model`: Model name string or `MoonshineOnnxModel` instance

Outputs performance metrics including transcription time and real-time factor.

Sources: [moonshine-onnx/src/transcribe.py:44-71]()

#### Utility Functions

- `load_audio()`: Loads audio from file or converts numpy array to the required format
- `load_tokenizer()`: Loads the tokenizer for converting tokens to text
- `assert_audio_size()`: Validates audio input size and returns the duration in seconds

Sources: [moonshine-onnx/src/transcribe.py:8-23](), [moonshine-onnx/src/transcribe.py:38-41]()

## Inference Pipeline

The following diagram illustrates the inference pipeline when using the ONNX API:

```mermaid
graph TD
    subgraph "ONNX Inference Pipeline"
        A["Audio Input"] --> LA["load_audio()"]
        LA --> AAS["assert_audio_size()"]
        AAS --> MODEL["MoonshineOnnxModel"]
        MODEL --> |"encode()"| ENC["Encoder InferenceSession"]
        ENC --> |"last_hidden_state"| DEC["Decoder InferenceSession"]
        DEC --> |"generate() loop"| TOK["Tokens"]
        TOK --> DETOK["load_tokenizer().decode_batch()"]
        DETOK --> TXT["Transcribed Text"]
    end

    subgraph "Key Components"
        direction LR
        KVC["Key-Value Cache"] --> DEC
    end
```

Sources: [moonshine-onnx/src/model.py:52-93](), [moonshine-onnx/src/transcribe.py:25-35]()

## Implementation Details

### The generate() Method

The `generate()` method in `MoonshineOnnxModel` performs the following steps:

1. Runs the encoder to convert audio features to hidden states
2. Initializes key-value caches with zeros
3. Starts with a decoder start token
4. Iteratively predicts the next token using the decoder
5. Updates key-value caches for efficient inference
6. Stops when reaching EOS token or maximum length

```mermaid
sequenceDiagram
    participant Audio as "Audio Input"
    participant Encoder as "Encoder Model"
    participant Decoder as "Decoder Model"
    participant Cache as "Key-Value Cache"
    participant Output as "Token Output"

    Audio->>Encoder: input_values
    Encoder->>Decoder: last_hidden_state
    
    loop Until EOS token or max_len
        Note over Cache: Initialize or update
        Decoder->>Decoder: Process with cached KV
        Decoder->>Output: Generate next token
        Output->>Decoder: Feed next token
        Decoder->>Cache: Update key-value cache
    end
```

Key implementation details:

1. Key-value caching mechanism for efficient autoregressive decoding
2. Separate paths for first token prediction and subsequent tokens
3. Audio length-based dynamic maximum output length calculation

Sources: [moonshine-onnx/src/model.py:52-93]()

### Model Loading

The models are either loaded from a local directory or downloaded from Hugging Face Hub:

```mermaid
graph TD
    subgraph "Model Loading Process"
        INIT["__init__()"] --> CHECK{"models_dir is None?"}
        CHECK -->|"Yes"| HF["Load from HF Hub"]
        CHECK -->|"No"| LOCAL["Load from local directory"]
        
        HF --> |"_get_onnx_weights()"| FILES["Get encoder and decoder files"]
        LOCAL --> FILES
        
        FILES --> ORT["Create ONNX InferenceSession"]
    end
```

Sources: [moonshine-onnx/src/model.py:15-50]()

## Usage Examples

### Basic Transcription

```python
from moonshine_onnx import transcribe

# Transcribe audio file
text = transcribe("audio_file.wav")

# Using a specific model
text = transcribe("audio_file.wav", model="moonshine/tiny")
```

### Custom Model Loading and Transcription

```python
from moonshine_onnx import MoonshineOnnxModel, transcribe

# Load model explicitly
model = MoonshineOnnxModel(model_name="moonshine/base")

# Use the loaded model for transcription
text = transcribe("audio_file.wav", model=model)
```

### Performance Benchmarking

```python
from moonshine_onnx import benchmark

# Benchmark the model on an audio file
benchmark("audio_file.wav")

# Benchmark with a specific model
benchmark("audio_file.wav", model="moonshine/tiny")
```

## Audio Input Requirements

The ONNX API requires audio input to be:
- Sampled at 16kHz
- Between 0.1 and 64 seconds in duration
- Provided as either a file path or a numpy array of shape `[1, num_samples]`

Sources: [moonshine-onnx/src/transcribe.py:8-22]()

## Integration with the Broader System

The ONNX API is designed to be a drop-in replacement for the Keras API in deployment scenarios, especially where performance and resource constraints are important considerations.

```mermaid
graph TD
    subgraph "Moonshine ONNX in System Context"
        KM["Keras Models"] -->|"convert_to_onnx.py"| OM["ONNX Models"]
        OM --> |"Used by"| MAPI["MoonshineOnnxModel"]
        MAPI --> |"Exposed via"| PKG["useful-moonshine-onnx package"]
        PKG --> |"Used by"| APP["Applications"]
    end
    
    subgraph "Applications"
        LC["Live Captions"]
        WD["Web Demo"]
        WR["WebRTC Demo"]
    end
    
    APP --- LC
    APP --- WD
    APP --- WR
```

For more information about model conversion from Keras to ONNX, see [Model Conversion](#3.2).

---

# Page: Demo Applications

# Demo Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/README.md](demo/README.md)

</details>



## Introduction and Purpose

This page documents the demonstration applications provided within the Moonshine repository. These demos showcase the capabilities of the Moonshine speech recognition models in different deployment scenarios and provide practical examples for integrating Moonshine into various applications. The demos illustrate how to use Moonshine for live speech transcription in different environments, from browser-based applications to microphone input processing and WebRTC streams.

For information about the core system architecture, see [Core Architecture](#2). For API reference details, see [API Reference](#4).

## Overview of Available Demos

Moonshine provides three main demo applications, each targeting a different use case:

```mermaid
graph TD
    subgraph "Moonshine Demo Applications"
        WBD["Web Browser Demo<br>(JavaScript/ONNX)"]
        LCD["Live Captioning Demo<br>(Python/Microphone)"]
        WRD["WebRTC Demo<br>(Python/FastRTC)"]
    end
    
    subgraph "Core Components"
        OM["Moonshine ONNX Models"]
        VAD["Voice Activity Detection<br>(silero-vad)"]
        TOK["Tokenization"]
    end
    
    WBD -->|"Uses"| OM
    WBD -->|"Uses custom JS"| TOK
    
    LCD -->|"Uses"| OM
    LCD -->|"Uses"| VAD
    LCD -->|"Uses"| TOK
    
    WRD -->|"Uses"| OM
    WRD -->|"Uses"| VAD
    WRD -->|"Uses"| TOK
    WRD -->|"Uses FastRTC"| WRTC["WebRTC<br>Audio Streaming"]
    
    AUDIO["Audio Input Sources"] -->|"Browser Mic"| WBD
    AUDIO -->|"System Mic"| LCD
    AUDIO -->|"WebRTC Stream"| WRD
```

The following table summarizes the key characteristics of each demo:

| Demo | Implementation | Dependencies | Use Case | File Location |
|------|---------------|-------------|----------|---------------|
| Web Browser Demo | JavaScript | onnxruntime-web, llama-tokenizer-js | Client-side transcription in web browsers | `demo/moonshine-web/` |
| Live Captioning Demo | Python | useful-moonshine-onnx, silero-vad | Real-time captioning from microphone input | `demo/moonshine-onnx/live_captions.py` |
| WebRTC Demo | Python | useful-moonshine-onnx, FastRTC, Gradio | Live captioning of WebRTC audio streams | `demo/moonshine-onnx/live_captions_web.py` |

Sources: [demo/README.md:1-21]()

## Web Browser Demo

The Web Browser Demo showcases how to run Moonshine models directly in a web browser using WebAssembly through the ONNX Runtime Web package.

### Installation and Setup

The web demo is implemented as a Node.js project located in the `moonshine-web` directory. To set up the demo:

1. Install Node.js if not already installed
2. Clone the repository and navigate to the demo directory
3. Install dependencies using npm
4. Download the ONNX models

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Navigate to demo/moonshine-web"]
    B --> C["Install Dependencies<br>(npm install)"]
    C --> D["Download Models<br>(npm run get-models)"]
    D --> E["Run Development Server<br>(npm run dev)"]
```

Sources: [demo/README.md:22-54]()

### Key Components

The web demo consists of several key components working together to provide in-browser speech recognition:

```mermaid
graph TD
    subgraph "Web Demo Architecture"
        MS["moonshine.js<br>Core Implementation"]
        ONNX["onnxruntime-web<br>WebAssembly Engine"]
        TOK["llama-tokenizer-js<br>Text Tokenization"]
        UI["Web UI<br>User Interface"]
        
        AUDIO["Browser Audio API"] -->|"Audio Data"| MS
        MS -->|"Uses"| ONNX
        MS -->|"Uses"| TOK
        MS -->|"Text Output"| UI
    end
    
    subgraph "Model Files"
        TINY["Moonshine Tiny<br>(ONNX Format)"]
        BASE["Moonshine Base<br>(ONNX Format)"]
    end
    
    MS -->|"Loads"| TINY
    MS -->|"Loads"| BASE
```

The core functionality is implemented in `moonshine.js`, which handles loading the models, processing audio input, and generating text transcriptions. The demo allows users to select between the Tiny and Base models.

Sources: [demo/README.md:22-54]()

## Live Captioning Demo

The Live Captioning Demo demonstrates real-time speech recognition from microphone input using Moonshine's ONNX models with voice activity detection.

### Installation and Requirements

This demo requires additional dependencies beyond the core Moonshine ONNX package:

1. Python environment with `numba` installed
2. Additional dependencies from `demo/moonshine-onnx/requirements.txt`
3. On Ubuntu systems, PortAudio is required for microphone access

```mermaid
flowchart TD
    A["Setup Python Environment"] --> B["Install numba<br>(uv pip install numba)"]
    B --> C["Install Dependencies<br>(uv pip install -r moonshine/demo/moonshine-onnx/requirements.txt)"]
    
    subgraph "Platform-Specific Setup"
        D["Ubuntu: Install PortAudio<br>(sudo apt install portaudio19-dev)"]
    end
    
    C --> E["Check Microphone<br>Connection and Volume"]
    E --> F["Run Demo Script<br>(python3 moonshine/demo/moonshine-onnx/live_captions.py)"]
```

Sources: [demo/README.md:56-104]()

### Implementation Details

The Live Captioning Demo works by capturing audio from the microphone, detecting speech segments using Silero VAD (Voice Activity Detection), and then processing these segments using Moonshine ONNX models:

```mermaid
graph LR
    subgraph "Live Captioning Pipeline"
        MIC["Microphone Input"] --> VAD["silero-vad<br>Voice Activity Detection"]
        VAD -->|"Speech Detected"| BUF["Audio Buffer"]
        BUF --> ONNX["MoonshineOnnxModel<br>Speech Processing"]
        ONNX --> TXT["Text Output<br>Terminal Display"]
    end
    
    subgraph "Configuration Parameters"
        P1["MIN_REFRESH_SECS<br>Caption Update Frequency"]
        P2["MAX_SPEECH_SECS<br>Maximum Speech Segment"]
    end
    
    P1 -->|"Controls"| ONNX
    P2 -->|"Controls"| BUF
```

The script provides real-time feedback by continuously updating captions in the terminal as speech is detected and processed.

Sources: [demo/README.md:105-137]()

### Performance Considerations

Several factors affect the performance of the Live Captioning Demo:

1. **Processing Speed**: On slower processors, the Tiny model is recommended over the Base model
2. **Refresh Rate**: The `MIN_REFRESH_SECS` parameter controls how frequently captions are updated
3. **Speech Segment Size**: The `MAX_SPEECH_SECS` parameter limits the maximum length of speech segments
4. **Speech Patterns**: Speech with more frequent pauses results in shorter segments and faster inference times

Performance metrics are displayed when exiting the demo, showing:
- Number of inferences performed
- Mean inference time
- Model real-time factor (how much faster than real-time the model processes speech)

Sources: [demo/README.md:165-186]()

## WebRTC Demo

The WebRTC Demo showcases how to integrate Moonshine with real-time audio streaming via WebRTC, providing a web interface for live captioning of streamed audio.

### Implementation and Setup

This demo combines Moonshine ONNX models with FastRTC for WebRTC communication and Gradio for creating the web interface:

```mermaid
graph TD
    subgraph "WebRTC Demo Architecture"
        FRTC["FastRTC<br>WebRTC Communication"]
        GRAD["Gradio<br>Web UI Framework"]
        ONNX["MoonshineOnnxModel<br>Speech Recognition"]
        VAD["Voice Activity Detection"]
        
        FRTC -->|"Audio Stream"| VAD
        VAD -->|"Speech Segments"| ONNX
        ONNX -->|"Text Transcription"| GRAD
    end
    
    CLIENT["Web Browser Client"] -->|"WebRTC Audio"| FRTC
    GRAD -->|"UI Updates"| CLIENT
```

To set up and run the WebRTC demo:

1. Install the required dependencies: `uv pip install -r moonshine/demo/moonshine-onnx/requirements.txt`
2. Run the script: `python moonshine/demo/moonshine-onnx/live_captions_web.py`
3. Open the Gradio interface URL displayed in the terminal

The demo provides a web interface where users can start/stop audio streaming and see live transcriptions of their speech.

Sources: [demo/README.md:188-204]()

## Comparing Demo Performance

The demos demonstrate significant performance advantages of Moonshine over comparable models. For example, when running the Live Captioning Demo on an Ubuntu 24.04 VM:

| Model | Mean Inference Time | Real-time Factor |
|-------|---------------------|------------------|
| Moonshine Base | 0.14s | 27.82x |
| Faster-Whisper Base | 1.02s | 4.82x |

This comparison shows that Moonshine models can run approximately 7 times faster than comparable models, making them more suitable for real-time applications.

Sources: [demo/README.md:138-162]()

## Common Features and Limitations

### Features
- All demos use the ONNX implementations of Moonshine models
- Voice activity detection is used to identify speech segments
- Real-time transcription with configurable update frequencies
- Support for both Tiny and Base model variants

### Limitations
- Speech truncation can lead to occasional hallucinations in live captioning
- Performance varies based on hardware capabilities
- Accuracy may be affected by background noise and microphone quality

Sources: [demo/README.md:165-186]()

---

# Page: Live Captioning Demo

# Live Captioning Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/README.md](demo/README.md)
- [demo/moonshine-onnx/live_captions.py](demo/moonshine-onnx/live_captions.py)

</details>



The Live Captioning Demo showcases Moonshine's real-time speech recognition capabilities using microphone input. This demo application demonstrates how to use the ONNX-based implementation of Moonshine models to transcribe speech on-the-fly, creating a "live captioning" experience in a terminal. It combines voice activity detection to identify speech segments with the Moonshine transcription model to convert those segments into text.

For information about the web browser implementation, see [Web Browser Demo](#5.2), and for details on the WebRTC version, see [WebRTC Demo](#5.3).

## System Architecture

### Live Captioning System Flow
```mermaid
flowchart TD
    subgraph "Audio Input"
        Mic["Microphone"] --> Stream["InputStream"]
        Stream --> Queue["Audio Queue"]
    end
    
    subgraph "Speech Detection"
        Queue --> VADIter["VADIterator"]
        SileroVAD["Silero VAD Model"] --> VADIter
        VADIter --> |"Speech Detected"| Buffer["Speech Buffer"]
        VADIter --> |"No Speech"| Discard["Discard"]
    end
    
    subgraph "Transcription"
        Buffer --> Transcriber["Transcriber Class"]
        Transcriber --> MoonshineModel["MoonshineOnnxModel"]
        Transcriber --> Tokenizer["Tokenizer"]
        MoonshineModel --> |"Tokens"| Tokenizer
    end
    
    subgraph "Output"
        Tokenizer --> |"Text"| CaptionCache["Caption Cache"]
        CaptionCache --> Terminal["Terminal Output"]
    end
    
    Timer["Refresh Timer"] -.-> |"Trigger updates"| Transcriber
```

Sources: [demo/moonshine-onnx/live_captions.py]()

### Component Interaction Details
```mermaid
sequenceDiagram
    participant Mic as "Microphone"
    participant VAD as "Silero VAD"
    participant Buffer as "Speech Buffer"
    participant Model as "MoonshineOnnxModel"
    participant Display as "Console Display"
    
    Mic->>VAD: Audio chunks (512 samples)
    Note over VAD: Detect speech segments
    
    loop While speech is detected
        VAD->>Buffer: Add audio chunk
        alt Every MIN_REFRESH_SECS (0.2s)
            Buffer->>Model: Current speech buffer
            Model->>Display: Update transcription
        end
        
        alt Speech exceeds MAX_SPEECH_SECS (15s)
            Buffer->>Model: Complete speech segment
            Model->>Display: Final transcription
            Note over Buffer: Clear buffer
        end
    end
    
    VAD->>VAD: Speech end detected
    Buffer->>Model: Complete speech segment
    Model->>Display: Final transcription
```

Sources: [demo/moonshine-onnx/live_captions.py:131-167]()

## Installation

To run the Live Captioning Demo, you need to set up a proper environment with the required dependencies.

### Prerequisites

1. Python environment (tested with Python 3.8+)
2. A working microphone
3. For Ubuntu/Debian systems: PortAudio library

### Setup Steps

1. **Create a virtual environment** as described in the main README
2. **Install the required packages**:
   ```
   uv pip install numba
   uv pip install -r moonshine/demo/moonshine-onnx/requirements.txt
   ```
3. **Ubuntu/Debian specific**: Install PortAudio for microphone access
   ```
   sudo apt update
   sudo apt install -y portaudio19-dev
   ```

Sources: [demo/README.md:70-102]()

## Key Components

### Audio Input Processing

The demo captures audio using the `sounddevice` library's `InputStream`, which continuously reads microphone data in fixed-size chunks:

- **Chunk size**: 512 samples (required by Silero VAD)
- **Sampling rate**: 16,000 Hz (fixed, required by Moonshine models)
- **Audio format**: Single-channel float32 data

Audio chunks are placed in a queue for processing by the voice activity detection system.

```python
stream = InputStream(
    samplerate=SAMPLING_RATE,
    channels=1,
    blocksize=CHUNK_SIZE,
    dtype=np.float32,
    callback=create_input_callback(q),
)
```

Sources: [demo/moonshine-onnx/live_captions.py:117-123]()

### Voice Activity Detection

The demo uses Silero VAD (Voice Activity Detection) to identify speech segments in the audio stream:

| Component | Purpose |
|-----------|---------|
| `VADIterator` | Processes audio chunks to detect speech start/end |
| `lookback_size` | Stores recent audio (5 chunks) to capture start of speech |
| `speech_dict` | Returns events like {"start": ...} or {"end": ...} |

The VAD system helps to:
1. Only process audio containing speech, saving computation
2. Determine when to start and stop recording
3. Ensure only complete speech segments are processed when possible

Sources: [demo/moonshine-onnx/live_captions.py:107-114](), [demo/moonshine-onnx/live_captions.py:146-154]()

### Transcriber Component

The `Transcriber` class encapsulates the Moonshine ONNX model and handles speech-to-text conversion:

```mermaid
classDiagram
    class Transcriber {
        +model: MoonshineOnnxModel
        +tokenizer: Tokenizer
        +rate: int
        +inference_secs: float
        +number_inferences: int
        +speech_secs: float
        +__call__(speech): string
    }
    
    Transcriber --> MoonshineOnnxModel: uses
    Transcriber --> Tokenizer: uses
```

The Transcriber:
1. Loads the specified Moonshine model (base or tiny) as an ONNX model
2. Loads the appropriate tokenizer
3. Performs a warmup inference to initialize the model
4. Tracks performance metrics (inference time, real-time factor)

Sources: [demo/moonshine-onnx/live_captions.py:25-48]()

### Caption Management

The demo implements a sophisticated caption display system:

1. **Caption caching**: Previous speech segments are stored in `caption_cache`
2. **Live updating**: Text is refreshed in-place using terminal carriage returns
3. **Continuous display**: Previous captions are prepended to create continuous context
4. **Adaptive sizing**: Text is truncated to maintain `MAX_LINE_LENGTH` (80 characters)

```python
def print_captions(text):
    """Prints right justified on same line, prepending cached captions."""
    if len(text) < MAX_LINE_LENGTH:
        for caption in caption_cache[::-1]:
            text = caption + " " + text
            if len(text) > MAX_LINE_LENGTH:
                break
    # ... formatting and display logic
```

Sources: [demo/moonshine-onnx/live_captions.py:71-82]()

## Running the Demo

To run the Live Captioning Demo:

1. Ensure your microphone is connected and not muted
2. Run the script:
   ```
   python3 moonshine/demo/moonshine-onnx/live_captions.py
   ```
3. Optional: Specify a different model with `--model_name`:
   ```
   python3 moonshine/demo/moonshine-onnx/live_captions.py --model_name moonshine/tiny
   ```

Available model options:
- `moonshine/base` (default, better quality but slower)
- `moonshine/tiny` (faster but less accurate)

The demo will display transcriptions in real-time as you speak. Press Ctrl+C to exit and see final statistics.

Sources: [demo/README.md:104-114]()

## Performance Considerations

### Performance Metrics

The demo tracks and displays several performance metrics on exit:

| Metric | Description |
|--------|-------------|
| Number of inferences | Total model inference calls |
| Mean inference time | Average time per inference call |
| Model real-time factor | Ratio of speech duration to processing time |

Higher real-time factor values indicate faster processing. For example, a real-time factor of 27.82x means the model processes speech 27.82 times faster than real-time.

### Speech Handling Constraints

Several parameters control the behavior of speech processing:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `MAX_SPEECH_SECS` | 15s | Maximum length of speech segment to process |
| `MIN_REFRESH_SECS` | 0.2s | Minimum time between caption updates |
| `CHUNK_SIZE` | 512 | Audio chunk size (samples) |

These can be adjusted to balance responsiveness, accuracy, and performance:
- Shorter `MAX_SPEECH_SECS` improves performance on slower devices
- Longer `MIN_REFRESH_SECS` reduces update frequency but may improve performance

Sources: [demo/moonshine-onnx/live_captions.py:17-22](), [demo/README.md:166-186]()

### Hallucination and Truncation

The demo may occasionally produce "hallucinated" text due to:

1. **Speech truncation**: When update refreshes occur before speech is complete
2. **Partial words**: The model may make incorrect predictions with incomplete words
3. **Context limitations**: The model only sees the current speech segment

The cached captions displayed on exit typically show the most accurate transcription, as they are based on complete speech segments.

Sources: [demo/README.md:166-173]()

## Customization Options

The Live Captioning Demo can be customized in several ways:

### Model Selection

Choose between different Moonshine models:
```
python3 ./moonshine/demo/moonshine-onnx/live_captions.py --model_name moonshine/tiny
```

### Parameter Tuning

Modify these constants in the script to adjust behavior:
- `MAX_SPEECH_SECS`: Maximum speech segment length to process
- `MIN_REFRESH_SECS`: Update frequency for live captions
- `MAX_LINE_LENGTH`: Width of displayed captions
- `LOOKBACK_CHUNKS`: Number of audio chunks to keep for context

### VAD Sensitivity

Adjust the Silero VAD parameters to change speech detection sensitivity:
- `threshold`: Confidence threshold for speech detection (default: 0.5)
- `min_silence_duration_ms`: Minimum silence to mark speech end (default: 300ms)

Sources: [demo/moonshine-onnx/live_captions.py:107-114](), [demo/README.md:174-186]()

## Comparison with Other Models

The Moonshine models offer significantly better performance compared to alternatives. For example, when compared to Faster-Whisper base model on the same hardware:

| Model | Mean Inference Time | Real-time Factor |
|-------|---------------------|-----------------|
| Moonshine base | 0.14s | 27.82x |
| Faster-Whisper base | 1.02s | 4.82x |

This performance advantage makes Moonshine particularly well-suited for real-time applications on resource-constrained devices.

Sources: [demo/README.md:138-162]()

---

# Page: Web Browser Demo

# Web Browser Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/README.md](demo/README.md)
- [demo/moonshine-web/downloader.js](demo/moonshine-web/downloader.js)
- [demo/moonshine-web/src/moonshine.js](demo/moonshine-web/src/moonshine.js)

</details>



This document describes the Moonshine web browser demo, which demonstrates how to run Moonshine speech-to-text models directly in a web browser using ONNX Runtime Web. While the [Live Captioning Demo](#5.1) and [WebRTC Demo](#5.3) require Python backends, this demo executes entirely client-side in the browser.

## Overview

The web browser demo showcases the capability to run Moonshine ONNX models completely in a user's browser without requiring server-side processing. This enables speech recognition directly on the user's device, providing privacy benefits and reducing infrastructure costs.

The demo is available as a Node.js project and can also be tried without installation on the project's [HuggingFace space](https://huggingface.co/spaces/UsefulSensors/moonshine-web).

```mermaid
flowchart TD
    subgraph "Web Browser Demo"
        direction TB
        AudioInput["Audio Input"] --> MoonshineJS["moonshine.js"]
        MoonshineJS --> ORT["onnxruntime-web"]
        MoonshineJS --> Tokenizer["llama-tokenizer-js"]
        ORT --> ONNXModels["Moonshine ONNX Models"]
        ONNXModels --> ORT
        ORT --> MoonshineJS
        Tokenizer --> MoonshineJS
        MoonshineJS --> TextOutput["Transcribed Text"]
    end
```

Sources: [demo/README.md:22-25](). [demo/moonshine-web/src/moonshine.js:1-3]().

## Architecture

The web browser demo consists of several key components that work together to provide speech recognition in the browser:

### Key Components

1. **moonshine.js**: The core JavaScript implementation that orchestrates the entire transcription process
2. **ONNX Runtime Web**: Execution framework for running ONNX models in the browser
3. **ONNX Models**: Four separate model components for the speech recognition pipeline
4. **Llama Tokenizer JS**: JavaScript implementation for tokenizing and detokenizing text

```mermaid
classDiagram
    class "Moonshine" {
        -model_name: string
        -model: Object
        +constructor(model_name)
        +loadModel()
        +generate(audio)
    }
    
    class "ONNX Models" {
        preprocess.ort
        encode.ort
        uncached_decode.ort
        cached_decode.ort
    }
    
    class "onnxruntime-web" {
        +InferenceSession.create()
        +Tensor
    }
    
    class "llama-tokenizer-js" {
        +decode()
    }
    
    "Moonshine" --> "ONNX Models" : loads
    "Moonshine" --> "onnxruntime-web" : uses
    "Moonshine" --> "llama-tokenizer-js" : uses for decoding
```

Sources: [demo/moonshine-web/src/moonshine.js:8-97]().

### Model Pipeline

The Moonshine web implementation uses a multi-stage pipeline similar to the core Moonshine architecture, but optimized for browser execution:

```mermaid
flowchart TD
    A["Audio Input"] --> B["Preprocess Model"]
    B --> C["Encode Model"]
    C --> D["Uncached Decode Model\n(First Token)"]
    D --> E["Cached Decode Model\n(Subsequent Tokens)"]
    E -->|"Not EOS"| E
    E -->|"EOS Token"| F["llama-tokenizer-js"]
    F --> G["Transcribed Text"]
```

Sources: [demo/moonshine-web/src/moonshine.js:42-92]().

## Installation and Setup

To run the web browser demo locally, follow these steps:

### Prerequisites

- Node.js (or another JavaScript toolkit like Bun)
- Git

### Installation Steps

1. **Clone the repository**:
   ```
   git clone git@github.com:usefulsensors/moonshine.git
   cd moonshine/demo/moonshine-web
   ```

2. **Install dependencies**:
   ```
   npm install
   ```

3. **Download ONNX models**:
   ```
   npm run get-models
   ```
   This downloads the Moonshine Tiny and Base ONNX models to `public/moonshine/tiny` and `public/moonshine/base`.

4. **Start the development server**:
   ```
   npm run dev
   ```

Sources: [demo/README.md:26-54]().

## Implementation Details

### Model Loading

The Moonshine web implementation loads four separate ONNX models that represent different stages of the speech recognition pipeline:

1. **preprocess.ort**: Handles audio preprocessing
2. **encode.ort**: Encodes preprocessed audio features
3. **uncached_decode.ort**: Initial decoding step for the first token
4. **cached_decode.ort**: Subsequent decoding steps with cached state

The models are loaded asynchronously when the `loadModel()` method is called:

```mermaid
sequenceDiagram
    participant App
    participant Moonshine
    participant ONNX as onnxruntime-web
    
    App->>Moonshine: new Moonshine("tiny")
    App->>Moonshine: loadModel()
    Moonshine->>ONNX: InferenceSession.create("preprocess.ort")
    ONNX-->>Moonshine: preprocess session
    Moonshine->>ONNX: InferenceSession.create("encode.ort")
    ONNX-->>Moonshine: encode session
    Moonshine->>ONNX: InferenceSession.create("uncached_decode.ort")
    ONNX-->>Moonshine: uncached_decode session
    Moonshine->>ONNX: InferenceSession.create("cached_decode.ort")
    ONNX-->>Moonshine: cached_decode session
    Moonshine-->>App: models loaded
```

Sources: [demo/moonshine-web/src/moonshine.js:19-40]().

### Inference Process

The `generate()` method implements the speech-to-text inference:

1. **Preprocessing**: Converts raw audio to features suitable for the model
2. **Encoding**: Processes audio features to create a context representation
3. **Initial decoding**: Generates the first token using uncached decoding
4. **Iterative decoding**: Generates subsequent tokens using cached decoding until an end-of-sequence token (2) is produced or maximum length is reached
5. **Text generation**: Converts the sequence of tokens to text using the llama tokenizer

The function automatically calculates a reasonable maximum output length based on the audio duration (approximately 6 tokens per second of audio).

Sources: [demo/moonshine-web/src/moonshine.js:42-96]().

## Model Downloader

The demo includes a helper script (`downloader.js`) that automatically downloads the required ONNX models from HuggingFace:

```mermaid
flowchart TD
    Start["npm run get-models"] --> Downloader["downloader.js"]
    Downloader --> HF["HuggingFace Hub API"]
    HF --> Models["UsefulSensors/moonshine repository"]
    Models --> Files["ONNX model files"]
    Files --> Local["Local storage\n(public/moonshine/...)"]
```

The downloader fetches both the tiny and base model variants, each consisting of four ONNX files:
- preprocess.ort
- encode.ort
- uncached_decode.ort
- cached_decode.ort

Sources: [demo/moonshine-web/downloader.js:1-36]().

## Usage Example

To use the Moonshine class in a web application:

1. **Create a Moonshine instance**:
   ```javascript
   const moonshine = new Moonshine("tiny"); // or "base" for the larger model
   ```

2. **Load the models**:
   ```javascript
   await moonshine.loadModel();
   ```

3. **Process audio**:
   ```javascript
   // Assuming audio is a Float32Array of audio samples at 16kHz
   const transcript = await moonshine.generate(audio);
   console.log(transcript);
   ```

## Performance Considerations

### Model Selection

- **tiny**: Smaller model (~190MB total) with faster inference, suitable for devices with limited resources
- **base**: Larger model (~400MB total) with better accuracy but slower inference

### Browser Compatibility

The demo uses WebAssembly through ONNX Runtime Web, which is supported in all modern browsers. By default, the demo is configured to use WASM and CPU execution providers, though WebGPU and WebGL are commented options in the code.

Sources: [demo/moonshine-web/src/moonshine.js:21-22]().

### Resource Usage

Processing speech in the browser can be resource-intensive. Consider:

- Total model size (tiny: ~190MB, base: ~400MB) must be downloaded and stored in browser memory
- Inference requires significant CPU usage, especially for the base model
- Some older or less powerful devices may struggle with real-time transcription

## Integration with Other Applications

The `moonshine.js` script is designed to be self-contained and can be integrated into other web applications. The key requirements are:

1. Including dependencies:
   - onnxruntime-web
   - llama-tokenizer-js

2. Making the ONNX model files available to the application

3. Providing audio input in the correct format (Float32Array at 16kHz sample rate)

Sources: [demo/README.md:25-25]().

---

# Page: WebRTC Demo

# WebRTC Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/README.md](demo/README.md)
- [demo/moonshine-onnx/default-favicon.ico](demo/moonshine-onnx/default-favicon.ico)
- [demo/moonshine-onnx/live_captions_web.py](demo/moonshine-onnx/live_captions_web.py)

</details>



This page documents the WebRTC demo application that enables real-time speech transcription from WebRTC audio streams using the Moonshine ONNX model. The demo provides a browser-based interface that transcribes speech from a microphone input in real-time, leveraging FastRTC for WebRTC communication and Gradio for the user interface. For information about other demo applications, see [Live Captioning Demo](#5.1) and [Web Browser Demo](#5.2).

## Overview and Purpose

The WebRTC demo showcases how to build real-time web applications with Moonshine entirely in Python. It demonstrates the integration of Moonshine's speech-to-text capabilities with WebRTC technology, enabling developers to create applications that can process and transcribe audio streams in real-time.

```mermaid
graph TD
    subgraph "WebRTC Demo Architecture"
        A["Browser Client"] -->|"WebRTC Audio Stream"| B["FastRTC"]
        B -->|"Audio Processing"| C["MoonshineOnnxModel"]
        C -->|"Transcription"| D["Tokenizer"]
        D -->|"Text Output"| E["Gradio UI"]
        E -->|"Display"| A
    end
```

Sources: [demo/README.md:188-206](), [demo/moonshine-onnx/live_captions_web.py:1-57]()

## Key Components

### FastRTC Integration

The demo uses FastRTC, a Python library that simplifies WebRTC communication. FastRTC handles the audio streaming from the client's browser to the server where the Moonshine model runs.

```mermaid
graph TD
    subgraph "FastRTC Integration"
        A["Browser"] -->|"Audio"| B["Stream Class"]
        B -->|"ReplyOnPause"| C["STT Function"]
        C -->|"Process Audio"| D["Moonshine Model"]
        D -->|"Return Transcription"| B
        B -->|"Display Results"| A
    end
```

Sources: [demo/moonshine-onnx/live_captions_web.py:1-2](), [demo/moonshine-onnx/live_captions_web.py:34-54]()

### Moonshine ONNX Model Integration

The demo uses the ONNX version of the Moonshine model, which is optimized for efficient inference. The model is loaded using a caching mechanism (`lru_cache`) to avoid reloading the model for each transcription request.

```mermaid
flowchart TD
    subgraph "Moonshine Model Integration"
        A["load_moonshine()"] -->|"@lru_cache"| B["MoonshineOnnxModel"]
        C["STT Function"] -->|"Call"| A
        C -->|"Process Audio"| D["audio_to_float32()"]
        D -->|"Format Audio"| E["Reshape Audio"]
        E -->|"Feed to Model"| F["moonshine.generate()"]
        F -->|"Get Tokens"| G["tokenizer.decode_batch()"]
        G -->|"Return Text"| H["AdditionalOutputs"]
    end
```

Sources: [demo/moonshine-onnx/live_captions_web.py:10-14](), [demo/moonshine-onnx/live_captions_web.py:20-31]()

## Implementation Details

### Speech-to-Text Function

The core functionality is implemented in the `stt` function, which:
1. Loads the Moonshine model (cached)
2. Processes the incoming audio data
3. Generates token predictions using the model
4. Decodes the tokens into text
5. Returns the text as part of an `AdditionalOutputs` object

| Component | Description |
| --- | --- |
| `load_moonshine` | Caches and loads the Moonshine ONNX model |
| `stt` | Processes audio and generates transcription |
| `audio_to_float32` | Converts int16 audio to float32 format |
| `tokenizer.decode_batch` | Converts token IDs to text |

Sources: [demo/moonshine-onnx/live_captions_web.py:10-31]()

### FastRTC Stream Configuration

The demo uses FastRTC's `Stream` class with the `ReplyOnPause` handler to process audio when pauses in speech are detected. This ensures efficient processing by only transcribing complete speech segments.

```mermaid
classDiagram
    class Stream {
        +ReplyOnPause stt_handler
        +modality "audio"
        +mode "send"
        +ui_args object
        +additional_inputs list
        +additional_outputs list
        +additional_outputs_handler function
    }
    
    class ReplyOnPause {
        +stt function
        +input_sample_rate 16000
    }
    
    Stream --> ReplyOnPause : uses
```

Sources: [demo/moonshine-onnx/live_captions_web.py:34-54]()

### Gradio UI Integration

The demo uses Gradio to create a simple web interface. The UI includes:
- A model selection dropdown (base or tiny)
- A textbox for displaying transcriptions
- A button for starting/stopping audio capture

The UI is configured to concatenate new transcriptions with previous ones, creating a continuous transcript.

Sources: [demo/moonshine-onnx/live_captions_web.py:38-53](), [demo/moonshine-onnx/live_captions_web.py:56-57]()

## Data Flow

The following diagram illustrates the data flow through the WebRTC demo application:

```mermaid
sequenceDiagram
    participant Browser
    participant FastRTC as "FastRTC Stream"
    participant STT as "STT Function"
    participant Model as "MoonshineOnnxModel"
    participant Tokenizer
    participant UI as "Gradio UI"
    
    Browser->>FastRTC: Send audio stream
    FastRTC->>FastRTC: Detect speech pause
    FastRTC->>STT: Call with audio data
    STT->>Model: Load model (cached)
    STT->>STT: Process audio
    STT->>Model: Generate tokens
    Model->>STT: Return tokens
    STT->>Tokenizer: Decode tokens
    Tokenizer->>STT: Return text
    STT->>FastRTC: Return as AdditionalOutputs
    FastRTC->>UI: Update text display
    UI->>Browser: Show transcription
```

Sources: [demo/moonshine-onnx/live_captions_web.py:1-57]()

## Running the Demo

To run the WebRTC demo:

1. Install the required dependencies:
   ```
   uv pip install -r moonshine/demo/moonshine-onnx/requirements.txt
   ```

2. Run the script:
   ```
   python moonshine/demo/moonshine-onnx/live_captions_web.py
   ```

3. Navigate to the Gradio UI in your browser using the URL provided (typically http://127.0.0.1:7860)

4. Select the model (base or tiny) and start speaking

The UI will display the transcribed text in real-time, with new transcriptions being appended to the existing text.

Sources: [demo/README.md:190-204]()

## Technical Notes

- The demo uses the ONNX runtime for efficient model inference
- Audio is processed at a sample rate of 16kHz
- The UI automatically concatenates new transcriptions with previous ones
- The demo supports both the tiny (~190MB) and base (~400MB) Moonshine models

Sources: [demo/moonshine-onnx/live_captions_web.py:34-54]()

---

# Page: Performance and Benchmarking

# Performance and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [moonshine-onnx/src/__init__.py](moonshine-onnx/src/__init__.py)
- [moonshine-onnx/src/transcribe.py](moonshine-onnx/src/transcribe.py)
- [moonshine/transcribe.py](moonshine/transcribe.py)

</details>



This document covers the performance characteristics of Moonshine speech-to-text models and how to benchmark them on your hardware. It focuses on the tools available for measuring Moonshine's performance, expected performance across different model variants, and how to interpret the results.

## Built-in Benchmarking Tools

Moonshine provides built-in benchmarking utilities for both the Keras and ONNX implementations, allowing users to easily measure performance on their specific hardware.

```mermaid
flowchart TD
    A["Audio Input"] --> B["Load Audio"]
    B --> C["Assert Audio Size"]
    C --> D["Warm-up Phase\n(4 iterations)"]
    D --> E["Benchmarking Phase\n(8 iterations)"]
    E --> F["Calculate & Report\nAverage Time"]
    
    subgraph "benchmark() Flow"
        B
        C
        D
        E
        F
    end
```

Sources: [moonshine/transcribe.py:49-76](), [moonshine-onnx/src/transcribe.py:44-70]()

### Using the Benchmark Function

The `benchmark` function provides a standardized way to measure Moonshine's performance on a given audio sample:

```python
# For Keras implementation
import moonshine
moonshine.benchmark('path/to/audio.wav', 'moonshine/tiny')

# For ONNX implementation
import moonshine_onnx
moonshine_onnx.benchmark('path/to/audio.wav', 'moonshine/tiny')
```

The function performs the following steps:
1. Loads the specified audio file
2. Verifies audio duration is within supported limits (0.1s to 64s)
3. Runs a warm-up phase (4 iterations) to eliminate initialization overhead
4. Performs 8 benchmark iterations
5. Reports the average processing time in milliseconds

Sources: [moonshine/transcribe.py:49-76](), [moonshine-onnx/src/transcribe.py:44-70]()

## Performance Characteristics

Moonshine was designed with a focus on performance, particularly for real-time applications. One of its key differentiators is that processing time scales linearly with audio length.

```mermaid
graph LR
    subgraph "Processing Time vs Audio Length"
        direction LR
        A["Audio Length (seconds)"] --> |"Scales with"| B["Processing Time (ms)"]
    end
    
    subgraph "Real-time Factor"
        direction LR
        C["Processing Time"] --> |"divided by"| D["Audio Length"]
        D --> E["RTF = Processing Time / Audio Length"]
    end
    
    B -.-> C
```

Sources: [README.md:43-45]()

### Comparison with Whisper

According to benchmark data, Moonshine processes 10-second audio segments approximately 5x faster than Whisper while maintaining similar or better Word Error Rates (WER). This performance advantage is particularly significant for real-time applications like live transcription.

```mermaid
gantt
    title "Processing 10s Audio: Moonshine vs Whisper (Illustrative)"
    dateFormat X
    axisFormat %d
    
    section Moonshine
    Processing Time      :a1, 0, 20
    
    section Whisper
    Processing Time      :a2, 0, 100
```

Sources: [README.md:43-45]()

### Real-time Factor (RTF)

The Real-time Factor is a critical metric for speech recognition systems:

RTF = Processing time / Audio duration

- RTF < 1: Faster than real-time (desirable for real-time applications)
- RTF = 1: Real-time processing
- RTF > 1: Slower than real-time

Moonshine's architecture enables very low RTF values, especially for shorter audio segments, making it ideal for live captioning and voice command applications.

## Model Sizes and Resource Utilization

Moonshine comes in two model sizes, each with different performance and resource characteristics:

| Model | Size | Relative Speed | Primary Use Cases |
|-------|------|----------------|-------------------|
| Moonshine Tiny | ~190MB | Faster | Resource-constrained devices, real-time applications |
| Moonshine Base | ~400MB | Slower but more accurate | Higher accuracy needs, more powerful hardware |

Sources: [README.md:45]()

## Implementation-Specific Performance

```mermaid
flowchart TD
    A["Moonshine Model"] --> B["Keras Implementation"]
    A --> C["ONNX Implementation"]
    
    B --> D["PyTorch Backend"]
    B --> E["TensorFlow Backend"]
    B --> F["JAX Backend"]
    
    C --> G["Standard Devices"]
    C --> H["Resource-constrained\nDevices (e.g., Raspberry Pi)"]
    
    subgraph "Performance Characteristics"
        B
        C
        D
        E
        F
        G
        H
    end
```

Sources: [README.md:62-70](), [README.md:113-120]()

### Keras vs ONNX Implementation

Moonshine offers two implementation options with different performance characteristics:

1. **Keras Implementation**: 
   - Multiple backend options (PyTorch, TensorFlow, JAX)
   - Generally better for systems with GPU acceleration
   - More suitable for development and integration with existing ML pipelines

2. **ONNX Implementation**:
   - Optimized for deployment on resource-constrained devices
   - Minimal dependencies
   - Better performance on CPUs and edge devices
   - Ideal for embedded systems and SBCs like Raspberry Pi

Sources: [README.md:62-70](), [README.md:113-120]()

## Benchmarking Methodology

The built-in benchmarking tool uses a standardized methodology to provide consistent measurements:

```mermaid
sequenceDiagram
    participant User
    participant Benchmark as "benchmark() function"
    participant Model as "Moonshine Model"
    
    User->>Benchmark: Call with audio and model
    Benchmark->>Benchmark: Load audio
    Benchmark->>Benchmark: Validate audio size
    
    Benchmark->>Model: Run 4 warm-up iterations
    loop 8 times
        Benchmark->>+Model: generate()
        Model-->>-Benchmark: tokens
    end
    
    Benchmark->>Benchmark: Calculate average time
    Benchmark->>User: Report results
```

Sources: [moonshine/transcribe.py:49-76](), [moonshine-onnx/src/transcribe.py:44-70]()

### Interpreting Benchmark Results

When running the benchmark, you'll receive output like:

```
Warming up...
Benchmarking...
Time to transcribe 5.34s of speech is 352.67ms
```

This can be interpreted as:
- The model took an average of 352.67ms to process 5.34 seconds of audio
- The real-time factor (RTF) is 352.67ms / 5340ms = 0.066, meaning the system is processing audio at about 15x real-time speed

Lower processing times and RTF values indicate better performance for real-time applications.

## Performance Optimization Tips

To get the best performance from Moonshine:

1. **Choose the appropriate model size**:
   - Use Tiny (~190MB) for speed-critical applications
   - Use Base (~400MB) when accuracy is more important than speed

2. **Select the right implementation**:
   - Use ONNX for deployment on resource-constrained devices
   - Use Keras with an appropriate backend for development and more powerful hardware

3. **Consider audio length**:
   - Keep audio segments short for faster processing
   - The system supports segments between 0.1s and 64s
   - For longer content, split into smaller segments

4. **Hardware considerations**:
   - GPU acceleration can significantly improve performance for the Keras implementation
   - For ONNX, CPU optimization is usually sufficient for real-time performance with smaller models

Sources: [moonshine/transcribe.py:22-26](), [moonshine-onnx/src/transcribe.py:16-22]()

## Conclusion

Moonshine's performance characteristics make it particularly well-suited for real-time speech recognition applications. The built-in benchmarking tools allow you to measure performance on your specific hardware, helping you choose the right model size and implementation for your needs.

For information about integrating Moonshine with external frameworks that might offer different performance profiles, see [Integration with External Frameworks](#7).

---

# Page: Integration with External Frameworks

# Integration with External Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains how to integrate Moonshine speech-to-text models with external machine learning frameworks. Moonshine provides several integration paths to fit different deployment scenarios and leverage existing ecosystems. For information about the core Moonshine API, see [API Reference](#4), and for details about the ONNX implementation, see [ONNX Implementation](#3).

## Integration Overview

Moonshine supports integration with several external frameworks, allowing you to leverage existing ecosystems and deployment tools. The current integration options include:

- HuggingFace Transformers (fully supported)
- CTranslate2 (experimental, pending PR merge)
- Web browser integration (via ONNX Runtime Web)

Planned future integrations include:
- MLX support
- HuggingFace transformers.js

```mermaid
flowchart LR
    subgraph "Moonshine Models"
        tiny["moonshine/tiny (190MB)"]
        base["moonshine/base (400MB)"]
    end

    subgraph "Integration Pathways"
        hf["HuggingFace Transformers"]
        ct["CTranslate2 (Experimental)"]
        onnx["ONNX Runtime"]
        web["Web Browser (via ONNX)"]
    end

    tiny --> hf
    base --> hf
    tiny --> ct
    base --> ct
    tiny --> onnx
    base --> onnx
    onnx --> web

    subgraph "Deployment Targets"
        server["Server Environments"]
        edge["Edge Devices"]
        browser["Web Browsers"]
    end

    hf --> server
    ct --> server
    ct --> edge
    onnx --> edge
    web --> browser
```

Sources: [README.md:147-189]()

## HuggingFace Transformers Integration

Moonshine models are available on the HuggingFace Hub and can be used with the standard HuggingFace Transformers API. This integration provides a familiar interface for those already working with the Transformers ecosystem.

### Available Models

The following Moonshine models are available on HuggingFace Hub:

| Model Name | HuggingFace Hub ID | Size |
|------------|-------------------|------|
| Moonshine Tiny | UsefulSensors/moonshine-tiny | ~190MB |
| Moonshine Base | UsefulSensors/moonshine-base | ~400MB |

### Usage Example

Using Moonshine with HuggingFace Transformers is straightforward, following the standard Transformers pattern:

1. Import the required components
2. Load the processor and model
3. Process audio and generate transcriptions

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Processor as "AutoProcessor"
    participant Model as "MoonshineForConditionalGeneration"
    participant Audio as "Audio Data"
    
    App->>Processor: from_pretrained("UsefulSensors/moonshine-tiny")
    App->>Model: from_pretrained("UsefulSensors/moonshine-tiny")
    App->>Audio: Load audio data
    App->>Processor: processor(audio_array, return_tensors="pt")
    Processor-->>App: inputs
    App->>Model: model.generate(**inputs)
    Model-->>App: generated_ids
    App->>Processor: processor.batch_decode(generated_ids)
    Processor-->>App: transcription
```

Sources: [README.md:151-172]()

### Implementation Details

To use Moonshine with HuggingFace Transformers, you need to:

```python
import torch
from transformers import AutoProcessor, MoonshineForConditionalGeneration
from datasets import load_dataset

processor = AutoProcessor.from_pretrained("UsefulSensors/moonshine-tiny")
model = MoonshineForConditionalGeneration.from_pretrained("UsefulSensors/moonshine-tiny")

# Load audio data (example using HF datasets)
ds = load_dataset("hf-internal-testing/librispeech_asr_dummy", "clean", split="validation")
audio_array = ds[0]["audio"]["array"]

# Process audio and generate transcription
inputs = processor(audio_array, return_tensors="pt")
generated_ids = model.generate(**inputs)
transcription = processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
print(transcription)
```

Sources: [README.md:155-172]()

## CTranslate2 Integration (Experimental)

CTranslate2 is a C++ inference engine for Transformer models that focuses on efficiency. Moonshine's integration with CTranslate2 is currently experimental but offers potential performance benefits for deployment.

### Current Status

The CTranslate2 integration is complete but depends on a pull request being merged into the main CTranslate2 repository. Until then, you can use the experimental branch to test this integration.

```mermaid
flowchart TD
    subgraph "CTranslate2 Integration Status"
        moonshine["Moonshine Models"]
        files["CTranslate2 Model Files<br>(on HuggingFace Hub)"]
        pr["Pull Request<br>#1808"]
        branch["Experimental Branch"]
        usage["Usage via<br>Example Script"]
    end
    
    moonshine --> files
    files --> pr
    pr -.- branch
    branch --> usage
    
    subgraph "File Locations"
        hfFiles["huggingface.co/UsefulSensors/moonshine<br>/tree/main/ctranslate2"]
        expBranch["github.com/njeffrie/CTranslate2/tree/master"]
    end
    
    files -.- hfFiles
    branch -.- expBranch
```

Sources: [README.md:147-149]()

### Using CTranslate2 with Moonshine

To use Moonshine with CTranslate2:

1. The model files are available at: huggingface.co/UsefulSensors/moonshine/tree/main/ctranslate2
2. You'll need to use the experimental branch: github.com/njeffrie/CTranslate2/tree/master
3. An example script is available in the PR comments: github.com/OpenNMT/CTranslate2/pull/1808#issuecomment-2439725339

Once the PR is merged, CTranslate2 integration will be available in the main CTranslate2 repository.

Sources: [README.md:147-149]()

## Web Browser Integration via ONNX

Moonshine models can run directly in web browsers using the ONNX Runtime Web. This enables in-browser speech recognition without server dependency.

### Web Demo

The Moonshine repository includes a web demo that showcases browser-based transcription:

```mermaid
flowchart TD
    subgraph "Browser Integration Components"
        audio["Audio Input"]
        js["moonshine.js"]
        ort["onnxruntime-web"]
        tokenizer["llama-tokenizer-js"]
        model["ONNX Model Files"]
        output["Transcription Output"]
    end
    
    audio --> js
    js --> ort
    js --> tokenizer
    model --> ort
    ort --> output
    tokenizer --> output
```

Sources: [README.md:143-146]()

### Implementation Details

The web browser integration:

1. Uses ONNX Runtime Web to execute the Moonshine ONNX models
2. Requires special JavaScript tokenizer implementation (llama-tokenizer-js)
3. Processes audio directly in the browser
4. Generates transcriptions without server-side processing

You can try a live demo at the HuggingFace space: huggingface.co/spaces/UsefulSensors/moonshine-web

The source code for this demo is available in the repository at `/demo/moonshine-web/` and serves as a starting point for building web-based applications with Moonshine.

Sources: [README.md:143-146]()

## Planned Future Integrations

Moonshine has several planned integrations on its roadmap:

### MLX Support

MLX is Apple's machine learning framework optimized for Apple Silicon. Integration with MLX would enable efficient execution of Moonshine models on Apple devices.

### HuggingFace Transformers.js

Support for HuggingFace's Transformers.js would provide an alternative path for running Moonshine models in web browsers, potentially with a more familiar API for developers accustomed to the Transformers ecosystem.

Sources: [README.md:183-189]()

## Integration Architecture

The integration architecture of Moonshine follows a modular design that allows for flexible deployment options across different frameworks:

```mermaid
graph TD
    subgraph "Core Moonshine Implementations"
        keras["Keras Models<br>(PyTorch/TensorFlow/JAX backends)"]
        onnx["ONNX Models"]
        
        keras --> |convert_to_onnx.py| onnx
    end
    
    subgraph "External Frameworks"
        hft["HuggingFace Transformers"]
        ct2["CTranslate2"]
        ortw["ONNX Runtime Web"]
        mlx["MLX (Planned)"]
        tfjs["Transformers.js (Planned)"]
    end
    
    keras --> hft
    keras --> ct2
    keras --> mlx
    onnx --> ortw
    hft --> tfjs
    
    subgraph "Application Types"
        server["Server Applications"]
        edge["Edge Device Applications"]
        browser["Browser Applications"]
    end
    
    hft --> server
    ct2 --> server
    ct2 --> edge
    ortw --> browser
    mlx --> edge
    tfjs --> browser
```

Sources: [README.md:62-121](), [README.md:147-189]()

## Performance Considerations

When choosing an integration path, consider the following performance factors:

| Integration | Strengths | Limitations | Ideal Use Cases |
|-------------|-----------|-------------|----------------|
| HuggingFace Transformers | Familiar API, full feature set | Larger memory footprint | Server environments, research |
| CTranslate2 | Optimized inference, reduced memory | Experimental status | Production server deployments, edge devices |
| ONNX Runtime | Cross-platform, optimized | Requires ONNX conversion | Resource-constrained devices |
| ONNX Runtime Web | In-browser execution | Browser performance limitations | Web applications, no-server setups |
| MLX (planned) | Apple Silicon optimization | Apple devices only | macOS/iOS applications |

All Moonshine integration paths benefit from its key optimization of scaling compute with audio length, unlike Whisper models that process fixed 30-second chunks.

Sources: [README.md:43-45]()

## Troubleshooting and Common Issues

When integrating Moonshine with external frameworks, you might encounter specific issues:

### HuggingFace Transformers

When using PyTorch with HuggingFace Transformers, you might see this warning:
```
UserWarning: You are using a softmax over axis 3 of a tensor of shape torch.Size([1, 8, 1, 1])
```

This is a benign warning arising from Keras. For the first token in the decoding loop, the attention score matrix's shape is 1x1, which triggers this warning. You can safely ignore it, or run with `python -W ignore` to suppress the warning.

Sources: [README.md:195-196]()