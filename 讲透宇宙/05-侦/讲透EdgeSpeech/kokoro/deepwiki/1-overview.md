<!-- source: DeepWiki mcp.deepwiki.com · repo hexgrad/kokoro · page 1 Overview · fetched 2026-11-25 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [kokoro/__init__.py](kokoro/__init__.py)

</details>



This document provides a high-level introduction to the kokoro text-to-speech (TTS) system, its dual Python/JavaScript implementation architecture, and core capabilities. For detailed API usage, see [Python API](#3.1) and [JavaScript Integration](#3.3). For deployment-specific information, see [Deployment](#5).

## Purpose and Scope

Kokoro is an open-weight text-to-speech inference library built around the 82-million parameter Kokoro-82M model. The system provides both Python and JavaScript implementations, enabling deployment across diverse environments from command-line tools to web browsers. The library supports multiple languages and offers both programmatic APIs and demo applications.

**Core System Components:**

| Component | Python Implementation | JavaScript Implementation | Purpose |
|-----------|----------------------|---------------------------|---------|
| Main Pipeline | `KPipeline` class | `KokoroTTS` class | Text processing and orchestration |
| Neural Model | `KModel` class | Integrated inference | Neural TTS synthesis |
| Audio Processing | `istftnet.py` modules | ONNX-based processing | Waveform generation |
| Text Processing | `misaki` + `espeak-ng` | `phonemize.js` | G2P conversion and chunking |

Sources: [kokoro/__init__.py:22-24](), [README.md:1-6]()

## System Architecture

The kokoro system implements a dual-platform architecture with shared functionality across Python and JavaScript environments:

**Dual Implementation Architecture**
```mermaid
graph TB
    subgraph "Python Implementation"
        INIT["kokoro.__init__.py<br/>Package Entry Point"]
        KPIPE["KPipeline<br/>pipeline.py"]
        KMODEL["KModel<br/>model.py"]
        ISTFT["istftnet.py<br/>Audio Synthesis"]
        CLI["__main__.py<br/>CLI Interface"]
    end
    
    subgraph "JavaScript Implementation"
        KOKOROJS["KokoroTTS<br/>kokoro.js"]
        VOICESJS["voices.js<br/>Voice Management"]
        SPLITTERJS["splitter.js<br/>Text Processing"]
        PHONEMIZEJS["phonemize.js<br/>G2P Conversion"]
    end
    
    subgraph "Shared Resources"
        HFHUB["HuggingFace Hub<br/>Models & Voices"]
        MISAKI["misaki Library<br/>G2P Processing"]
        ESPEAK["espeak-ng<br/>Fallback G2P"]
    end
    
    subgraph "Demo Applications"
        PYDEMO["demo/app.py<br/>Gradio Interface"]
        JSDEMO["kokoro.js/demo<br/>React Application"]
    end
    
    INIT --> KPIPE
    INIT --> KMODEL
    KPIPE --> KMODEL
    KMODEL --> ISTFT
    
    KOKOROJS --> VOICESJS
    KOKOROJS --> SPLITTERJS
    KOKOROJS --> PHONEMIZEJS
    
    HFHUB --> KPIPE
    HFHUB --> KOKOROJS
    MISAKI --> KPIPE
    ESPEAK --> KPIPE
    
    KPIPE --> PYDEMO
    KMODEL --> PYDEMO
    KOKOROJS --> JSDEMO
    
    CLI --> KPIPE
```

Sources: [kokoro/__init__.py:1-24](), [README.md:3-5]()

## Core Processing Pipeline

The TTS processing pipeline transforms input text through multiple stages to generate audio output:

**Text-to-Speech Processing Flow**
```mermaid
flowchart TD
    INPUT["Input Text"]
    
    subgraph "KPipeline Processing"
        SPLIT["Text Splitting<br/>split_pattern regex"]
        G2P["G2P Conversion<br/>misaki/espeak-ng"]
        VOICE["Voice Loading<br/>HuggingFace Hub"]
        CHUNK["Text Chunking"]
    end
    
    subgraph "KModel Neural Synthesis"
        BERT["CustomAlbert<br/>Text Encoding"]
        PROSODY["ProsodyPredictor<br/>Duration/F0/Energy"]
        TEXENC["TextEncoder<br/>Feature Processing"]
        DECODER["Decoder<br/>Mel Spectrogram"]
    end
    
    subgraph "Audio Generation"
        GENERATOR["Generator<br/>istftnet.py"]
        STFT["CustomSTFT<br/>Spectral Processing"]
        OUTPUT["Audio Waveform<br/>24kHz PCM"]
    end
    
    INPUT --> SPLIT
    SPLIT --> G2P
    G2P --> VOICE
    VOICE --> CHUNK
    CHUNK --> BERT
    
    BERT --> PROSODY
    BERT --> TEXENC
    PROSODY --> DECODER
    TEXENC --> DECODER
    
    DECODER --> GENERATOR
    GENERATOR --> STFT
    STFT --> OUTPUT
```

Sources: [README.md:16-25](), [kokoro/__init__.py:22-23]()

## Language Support and Voice System

Kokoro supports multiple languages through configurable language codes and voice selection:

| Language Code | Language | Example Voice | G2P Backend |
|---------------|----------|---------------|-------------|
| `'a'` | American English | `af_heart` | misaki |
| `'b'` | British English | Various | misaki |
| `'e'` | Spanish (es) | Various | misaki |
| `'f'` | French (fr-fr) | Various | misaki |
| `'h'` | Hindi (hi) | Various | espeak-ng |
| `'i'` | Italian (it) | Various | misaki |
| `'j'` | Japanese | Various | misaki[ja] |
| `'p'` | Brazilian Portuguese (pt-br) | Various | misaki |
| `'z'` | Mandarin Chinese | Various | misaki[zh] |

Sources: [README.md:41-48]()

## Installation and Deployment Options

The system supports multiple installation and deployment patterns:

**Deployment Target Matrix**
```mermaid
graph LR
    subgraph "Python Ecosystem"
        PYPI["PyPI Package<br/>pip install kokoro"]
        CONDA["Conda Environment<br/>environment.yml"]
        CLI_USAGE["Command Line<br/>python -m kokoro"]
    end
    
    subgraph "JavaScript Ecosystem"
        NPM["NPM Package<br/>kokoro-js"]
        BROWSER["Browser Environment<br/>ONNX.js Runtime"]
        NODE["Node.js Environment"]
    end
    
    subgraph "Demo Deployments"
        GRADIO["Gradio Web App<br/>demo/app.py"]
        REACT["React Demo<br/>kokoro.js/demo"]
        COLAB["Google Colab<br/>Notebook Integration"]
        HF_SPACES["HuggingFace Spaces"]
    end
    
    PYPI --> CLI_USAGE
    PYPI --> GRADIO
    PYPI --> COLAB
    CONDA --> PYPI
    
    NPM --> BROWSER
    NPM --> NODE
    NPM --> REACT
    
    GRADIO --> HF_SPACES
    REACT --> HF_SPACES
```

Sources: [README.md:3](), [README.md:89-96](), [README.md:106-119]()

## Basic Usage Examples

### Python Quick Start
```python
from kokoro import KPipeline
pipeline = KPipeline(lang_code='a')
generator = pipeline(text, voice='af_heart')
for i, (gs, ps, audio) in enumerate(generator):
    # gs = graphemes, ps = phonemes, audio = waveform
    pass
```

### Command Line Interface
```bash
python -m kokoro --text "Hello world" --voice af_heart --output hello.wav
```

The system returns generators that yield tuples of `(graphemes, phonemes, audio_waveform)` for each processed text segment.

Sources: [README.md:12-25](), [kokoro/__init__.py:22-24]()

## System Requirements

**Dependencies:**
- Python 3.9+ with PyTorch and Transformers
- `espeak-ng` for fallback G2P processing
- `misaki` library for primary G2P conversion
- `soundfile` for audio I/O operations
- HuggingFace Hub for model and voice downloads

**Hardware:**
- CPU inference supported on all platforms
- GPU acceleration via CUDA (NVIDIA) or MPS (Apple Silicon)
- Minimum 2GB RAM for model loading
- Network connectivity for initial model downloads

Sources: [README.md:10-11](), [README.md:98-104](), [README.md:106-119]()

---

