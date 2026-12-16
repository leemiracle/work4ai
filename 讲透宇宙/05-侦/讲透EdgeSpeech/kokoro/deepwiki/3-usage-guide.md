<!-- source: DeepWiki mcp.deepwiki.com · repo hexgrad/kokoro · page 3 Usage Guide · fetched 2026-11-25 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/phoneme_example.py](examples/phoneme_example.py)
- [kokoro/pipeline.py](kokoro/pipeline.py)

</details>



This document provides comprehensive guidance on using kokoro for text-to-speech synthesis across different platforms and environments. It covers installation, basic setup, core concepts, and common usage patterns for both Python and JavaScript implementations.

For detailed API documentation, see [Python API](#3.1), [Command Line Interface](#3.2), and [JavaScript Integration](#3.3). For voice and language-specific information, see [Languages and Voices](#4). For deployment considerations, see [Deployment](#5).

## Installation and Setup

### Python Installation

Install kokoro via pip with the minimum required dependencies:

```bash
pip install kokoro>=0.9.4 soundfile
```

Install language-specific dependencies for enhanced functionality:

```bash
# For Japanese support
pip install misaki[ja]

# For Chinese support  
pip install misaki[zh]

# For English with transformer-based G2P
pip install misaki[en]
```

Install espeak-ng for fallback G2P processing:

```bash
# Ubuntu/Debian
apt-get install espeak-ng

# macOS
brew install espeak

# Windows: Download from espeak-ng releases
```

### JavaScript Installation

```bash
npm install kokoro-js
```

**Sources:** [README.md:10-11](), [README.md:32-48](), [README.md:89-96]()

## Core Architecture

### Text-to-Speech Pipeline Flow

```mermaid
flowchart TD
    subgraph "User Input"
        TEXT["Input Text"]
        VOICE["Voice Selection"]
        LANG["Language Code"]
    end
    
    subgraph "KPipeline Processing"
        PIPELINE["KPipeline.__call__()"]
        G2P["G2P Conversion"]
        CHUNK["Text Chunking"]
        TOKENS["Token Processing"]
    end
    
    subgraph "KModel Synthesis"
        MODEL["KModel.__call__()"]
        INFERENCE["Neural Inference"]
        AUDIO_GEN["Audio Generation"]
    end
    
    subgraph "Output"
        RESULT["KPipeline.Result"]
        AUDIO["Audio Tensor"]
        PHONEMES["Phonemes"]
        TIMESTAMPS["Timestamps"]
    end
    
    TEXT --> PIPELINE
    VOICE --> PIPELINE
    LANG --> PIPELINE
    
    PIPELINE --> G2P
    G2P --> CHUNK
    CHUNK --> TOKENS
    
    TOKENS --> MODEL
    MODEL --> INFERENCE
    INFERENCE --> AUDIO_GEN
    
    AUDIO_GEN --> RESULT
    RESULT --> AUDIO
    RESULT --> PHONEMES
    RESULT --> TIMESTAMPS
```

**Sources:** [kokoro/pipeline.py:361-443](), [kokoro/pipeline.py:244-293]()

### Language and Voice Management

```mermaid
graph TD
    subgraph "Language Configuration"
        LANG_CODE["lang_code parameter"]
        ALIASES["ALIASES mapping"]
        LANG_CODES["LANG_CODES mapping"]
    end
    
    subgraph "G2P Processing"
        EN_G2P["en.G2P (a,b)"]
        JA_G2P["ja.JAG2P (j)"]
        ZH_G2P["zh.ZHG2P (z)"]
        ESPEAK_G2P["espeak.EspeakG2P (e,f,h,i,p)"]
    end
    
    subgraph "Voice Loading"
        HF_HUB["HuggingFace Hub"]
        VOICE_CACHE["pipeline.voices cache"]
        LOAD_VOICE["load_voice() method"]
        VOICE_TENSOR["torch.FloatTensor"]
    end
    
    LANG_CODE --> ALIASES
    ALIASES --> LANG_CODES
    
    LANG_CODES --> EN_G2P
    LANG_CODES --> JA_G2P
    LANG_CODES --> ZH_G2P
    LANG_CODES --> ESPEAK_G2P
    
    HF_HUB --> LOAD_VOICE
    LOAD_VOICE --> VOICE_CACHE
    VOICE_CACHE --> VOICE_TENSOR
```

**Sources:** [kokoro/pipeline.py:11-40](), [kokoro/pipeline.py:146-178](), [kokoro/pipeline.py:116-144]()

## Basic Usage Patterns

### Simple Text-to-Speech

The most basic usage involves creating a `KPipeline` instance and calling it with text and a voice:

```python
from kokoro import KPipeline

# Initialize pipeline for American English
pipeline = KPipeline(lang_code='a')

# Generate speech
for result in pipeline("Hello, world!", voice='af_heart'):
    # result.audio contains the generated audio tensor
    # result.phonemes contains the phoneme representation
    # result.graphemes contains the processed text
    pass
```

### Language-Specific Usage

Different language codes require different initialization patterns:

| Language Code | Language | G2P Backend | Installation |
|---------------|----------|-------------|--------------|
| `'a'` | American English | `en.G2P` | `pip install misaki[en]` |
| `'b'` | British English | `en.G2P` | `pip install misaki[en]` |
| `'j'` | Japanese | `ja.JAG2P` | `pip install misaki[ja]` |
| `'z'` | Mandarin Chinese | `zh.ZHG2P` | `pip install misaki[zh]` |
| `'e','f','h','i','p'` | Spanish, French, Hindi, Italian, Portuguese | `espeak.EspeakG2P` | `apt-get install espeak-ng` |

**Sources:** [kokoro/pipeline.py:23-40](), [README.md:41-48]()

### Voice Loading and Management

```python
# Single voice
pipeline(text, voice='af_heart')

# Multiple voices (averaged)
pipeline(text, voice='af_heart,af_bella')

# Direct tensor loading
voice_tensor = torch.load('path/to/voice.pt', weights_only=True)
pipeline(text, voice=voice_tensor)
```

The `load_voice()` method handles lazy downloading from HuggingFace Hub and caching:

**Sources:** [kokoro/pipeline.py:167-178](), [README.md:74-79]()

## Advanced Usage Patterns

### Text Chunking and Processing

For long texts, `KPipeline` automatically handles chunking based on language-specific rules:

```python
# Automatic chunking with custom split pattern
generator = pipeline(
    long_text, 
    voice='af_heart',
    split_pattern=r'\n+'  # Split on newlines
)

for i, result in enumerate(generator):
    print(f"Chunk {i}: {result.graphemes[:50]}...")
    # Save each chunk separately
    save_audio(result.audio, f'chunk_{i}.wav')
```

**Sources:** [kokoro/pipeline.py:361-443](), [kokoro/pipeline.py:184-231]()

### Direct Phoneme Generation

For precise control, you can generate speech directly from phonemes:

```python
# Pre-processed phonemes
phonemes = "hˌW ɑɹ ju tədˈA? ˌI ɐm dˈuɪŋ"

# Generate from phonemes
for result in pipeline.generate_from_tokens(
    tokens=phonemes,
    voice='af_heart',
    speed=1.0
):
    # result.audio contains the generated speech
    pass
```

**Sources:** [examples/phoneme_example.py:25-38](), [kokoro/pipeline.py:244-293]()

### Model Sharing and Device Management

```python
# Create shared model instance
model = KModel(repo_id='hexgrad/Kokoro-82M').to('cuda').eval()

# Share across multiple pipelines
en_pipeline = KPipeline(lang_code='a', model=model)
es_pipeline = KPipeline(lang_code='e', model=model)

# Device-specific initialization
pipeline = KPipeline(lang_code='a', device='cuda')  # Force CUDA
pipeline = KPipeline(lang_code='a', device='cpu')   # Force CPU
```

**Sources:** [kokoro/pipeline.py:64-115](), [kokoro/pipeline.py:92-114]()

### Speed Control and Customization

```python
# Static speed
pipeline(text, voice='af_heart', speed=1.2)

# Dynamic speed based on text length
def adaptive_speed(phoneme_length):
    return 1.0 if phoneme_length < 100 else 0.8

pipeline(text, voice='af_heart', speed=adaptive_speed)
```

**Sources:** [kokoro/pipeline.py:234-242](), [README.md:70-73]()

## Platform-Specific Considerations

### macOS Apple Silicon GPU Acceleration

Enable MPS (Metal Performance Shaders) acceleration:

```bash
PYTORCH_ENABLE_MPS_FALLBACK=1 python your_script.py
```

The pipeline automatically detects MPS availability when this environment variable is set.

**Sources:** [README.md:98-104](), [kokoro/pipeline.py:99-105]()

### Windows espeak-ng Installation

For Windows systems, manual installation of espeak-ng is required for fallback G2P processing. Download the MSI installer from the espeak-ng releases page.

**Sources:** [README.md:89-96]()

### Conda Environment Setup

For dependency management issues, use the provided conda environment:

```yaml
name: kokoro
channels:
  - defaults
dependencies:
  - python==3.9       
  - libstdcxx~=12.4.0
  - pip:
      - kokoro>=0.3.1
      - soundfile
      - misaki[en]
```

**Sources:** [README.md:106-119]()

### Result Processing and Compatibility

The `KPipeline.Result` class provides both modern property access and backward compatibility:

```python
for result in pipeline(text, voice='af_heart'):
    # Modern access
    audio = result.audio
    phonemes = result.phonemes
    graphemes = result.graphemes
    
    # Backward compatible tuple unpacking
    gs, ps, audio = result
    
    # Indexing access
    audio = result[2]
```

**Sources:** [kokoro/pipeline.py:332-359]()

---

