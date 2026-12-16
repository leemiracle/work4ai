<!-- source: DeepWiki mcp.deepwiki.com · repo KittenML/KittenTTS · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example.py](example.py)
- [requirements.txt](requirements.txt)

</details>



This document provides an overview of how to install and begin using KittenTTS, covering the essential steps from installation through basic audio generation. KittenTTS is an ultra-lightweight text-to-speech library built on ONNX, offering models ranging from 15M to 80M parameters that run efficiently on CPU. [README.md:1-18]()

For detailed installation instructions, see [Installation](#2.1). For comprehensive usage examples, see [Basic Usage](#2.2). For complete voice documentation, see [Voice Options](#2.3).

## Quick Start Overview

KittenTTS follows a simple three-step workflow: install the package, instantiate the `KittenTTS` class, and generate audio. The system automatically handles model downloading from Hugging Face Hub via `download_from_huggingface()` and local caching for subsequent use. [README.md:63-86](), [example.py:1-27]()

### User Workflow: Installation to Audio
```mermaid
flowchart TD
    A["pip install .whl"] --> B["KittenTTS('model_name')"]
    B --> C["model.generate(text, voice)"]
    C --> D["24kHz numpy.ndarray"]
    
    subgraph "Internal Model Acquisition"
    B -.-> E["download_from_huggingface()"]
    E --> F["Local cache_dir"]
    F -.-> B
    end
```
Sources: [README.md:70-86](), [example.py:5-9]()

## Installation Overview

KittenTTS requires Python 3.8 or later and can be installed via a pre-built wheel or from source. The installation includes a suite of dependencies for text normalization, phonemization, and neural inference. [README.md:65-74](), [requirements.txt:1-9]()

| Method | Command |
|-------------------|---------|
| **Release Wheel** | `pip install https://github.com/KittenML/KittenTTS/releases/download/0.8.1/kittentts-0.8.1-py3-none-any.whl` |
| **Requirements** | `pip install -r requirements.txt` |

The library depends on `onnxruntime` for execution, `misaki` and `espeakng_loader` for phonemization, and `huggingface_hub` for model management. [requirements.txt:1-9]()

Sources: [README.md:70-74](), [requirements.txt:1-9]()

## Basic Usage Pattern

The core interaction pattern involves instantiating the `KittenTTS` class with a model identifier (e.g., `KittenML/kitten-tts-mini-0.8`), then calling `generate()` or `generate_to_file()`. [README.md:78-100](), [example.py:6-22]()

```python
from kittentts import KittenTTS
model = KittenTTS("KittenML/kitten-tts-nano-0.8")
audio = model.generate("Hello world", voice="Bella", speed=1.0)
```

### API Interaction Sequence
```mermaid
sequenceDiagram
    participant User
    participant Main as "KittenTTS Class"
    participant DL as "download_from_huggingface"
    participant Engine as "KittenTTS_1_Onnx"
    
    User->>Main: "__init__(model_name)"
    Main->>DL: "fetch config.json & .onnx"
    DL-->>Main: "Model assets"
    Main->>Engine: "load_onnx_session()"
    
    User->>Main: "generate(text, voice, speed)"
    Main->>Engine: "generate_single_chunk(tokens, voice_index)"
    Engine-->>Main: "audio samples"
    Main-->>User: "numpy array (24000 Hz)"
```
Sources: [README.md:78-86](), [example.py:1-27]()

## Voice Selection

KittenTTS includes 8 built-in voices. Users can query available options via the `available_voices` property. [README.md:39](), [README.md:97-99]()

| Voice Name | Internal Identifier Example |
|------------|-----------------------------|
| **Bella** | `expr-voice-2-f` |
| **Jasper** | `expr-voice-2-m` |
| **Luna** | `expr-voice-3-f` |
| **Bruno** | `expr-voice-3-m` |
| **Rosie** | `expr-voice-4-f` |
| **Hugo** | `expr-voice-4-m` |
| **Kiki** | `expr-voice-5-f` |
| **Leo** | `expr-voice-5-m` |

Voices are selected by passing the name string to the `voice` parameter in generation methods. [README.md:113-122](), [example.py:18-22]()

Sources: [README.md:39](), [README.md:97-99](), [example.py:17-18]()

## System Requirements

KittenTTS is optimized for CPU-only environments across Linux, macOS, and Windows. [README.md:141-148]()

| Category | Requirement |
|----------|-------------|
| **OS** | Linux, macOS, Windows |
| **Python** | 3.8+ |
| **Hardware** | CPU (No GPU required) |
| **Storage** | 25MB - 80MB (depending on model) |

The library uses `onnxruntime` to ensure cross-platform compatibility and efficient execution on standard hardware. [README.md:16-17](), [requirements.txt:5]()

Sources: [README.md:141-148](), [README.md:46-51]()

## Audio Output

The standard output for `generate()` is a `numpy.ndarray` of audio samples at a **24,000 Hz** sample rate. [README.md:42](), [README.md:115](). For direct file persistence, `generate_to_file()` uses the `soundfile` library to write the array to disk. [README.md:124-135]()

```python
import soundfile as sf
# Standard 24kHz write
sf.write("output.wav", audio, 24000)
```

Sources: [README.md:84-86](), [example.py:25-26]()

---

