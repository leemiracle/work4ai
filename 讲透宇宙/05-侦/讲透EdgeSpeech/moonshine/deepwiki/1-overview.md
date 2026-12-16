<!-- source: DeepWiki mcp.deepwiki.com · repo usefulsensors/moonshine · page 1 Overview · fetched 2026-11-25 -->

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

