<!-- source: DeepWiki mcp.deepwiki.com · repo resemble-ai/chatterbox · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example_for_mac.py](example_for_mac.py)
- [example_tts.py](example_tts.py)
- [pyproject.toml](pyproject.toml)

</details>



This document provides an introduction to installing and using the Chatterbox TTS family of models. It covers system requirements, installation procedures, basic usage patterns, and guidance on selecting the appropriate model variant for your use case.

For detailed installation instructions and dependency management, see [Installation and Setup](#2.1). For comprehensive code examples and usage patterns, see [Quick Start Examples](#2.2). For interactive web-based interfaces, see [Web Interface Applications](#2.3).

## Purpose and Scope

This page covers the essential steps to begin using Chatterbox TTS models, including:

- Installing the `chatterbox-tts` package via pip or from source.
- Understanding the model variants and their capabilities.
- Executing basic text-to-speech generation with each model.
- Configuring device placement (CPU/CUDA/MPS).
- Loading reference audio for voice cloning.

## System Requirements

The Chatterbox TTS models require the following environment:

| Component | Requirement | Notes |
|-----------|-------------|-------|
| **Python Version** | 3.10+ | Support for Python 3.10 to 3.13 [pyproject.toml:6-14]() |
| **Operating System** | Linux / macOS | macOS supported via MPS [example_for_mac.py:6-15]() |
| **PyTorch** | 2.6.0+ | Version 2.6.0 for Python < 3.14 [pyproject.toml:18-19]() |
| **GPU (Recommended)** | CUDA or MPS | Automatic detection in [example_tts.py:8-13]() |
| **VRAM** | 4GB+ | Varies by model size and sequence length |

Sources: [pyproject.toml:1-32](), [example_tts.py:8-13](), [example_for_mac.py:5-15]()

## Installation Methods

### Installation via pip

The simplest method to install Chatterbox TTS:

```bash
pip install chatterbox-tts
```

This installs the package with all required dependencies, including `s3tokenizer`, `resemble-perth`, and `gradio` [pyproject.toml:11-32]().

### Installation from Source

For development or to modify the codebase:

```bash
git clone https://github.com/resemble-ai/chatterbox.git
cd chatterbox
pip install -e .
```

The `-e` flag installs in editable mode, allowing code modifications without reinstallation.

**Installation Workflow**

```mermaid
flowchart TD
    Start["Installation Decision"]
    PipInstall["pip install chatterbox-tts"]
    SourceInstall["Clone GitHub Repository"]
    
    Start -->|"Standard Usage"| PipInstall
    Start -->|"Development/Modification"| SourceInstall
    
    PipInstall --> DepInstall["Install Dependencies from pyproject.toml"]
    SourceInstall --> EditableInstall["pip install -e ."]
    EditableInstall --> DepInstall
    
    DepInstall --> PyTorch["torch>=2.6.0<br/>torchaudio>=2.6.0"]
    DepInstall --> HF["transformers==5.2.0<br/>diffusers==0.29.0"]
    DepInstall --> Audio["librosa==0.11.0<br/>s3tokenizer"]
    DepInstall --> Watermark["resemble-perth (GitHub)"]
    DepInstall --> Web["gradio==6.8.0"]
    
    PyTorch --> Ready["Environment Ready"]
    HF --> Ready
    Audio --> Ready
    Watermark --> Ready
    Web --> Ready
    
    Ready --> Import["from chatterbox.tts import ChatterboxTTS<br/>from chatterbox.mtl_tts import ChatterboxMultilingualTTS"]
```

Sources: [pyproject.toml:11-32](), [example_tts.py:4-5]()

## Model Variant Selection

Chatterbox provides variants optimized for different use cases:

| Model Class | Parameters | Languages | Key Capabilities | Primary Use Case |
|-------------|-----------|-----------|------------------|------------------|
| `ChatterboxTurboTTS` | 350M | English | Paralinguistic tags, low-latency | Voice agents |
| `ChatterboxMultilingualTTS` | 500M | 23+ | Multi-language support [example_tts.py:24-25]() | Global applications |
| `ChatterboxTTS` | 500M | English | CFG and exaggeration tuning [example_for_mac.py:25-26]() | Narration, creative workflows |

**Model Selection Decision Tree**

```mermaid
flowchart TD
    Start["Select Model Variant"]
    
    LangCheck{"Multiple<br/>Languages<br/>Needed?"}
    LatencyCheck{"Low Latency<br/>Required?"}
    ControlCheck{"Need Creative<br/>Controls?"}
    
    Start --> LangCheck
    
    LangCheck -->|"Yes<br/>(23+ langs)"| Multi["ChatterboxMultilingualTTS<br/>from chatterbox.mtl_tts"]
    
    LangCheck -->|"No"| LatencyCheck
    
    LatencyCheck -->|"Yes"| Turbo["ChatterboxTurboTTS<br/>from chatterbox.tts_turbo"]
    
    LatencyCheck -->|"No"| ControlCheck
    
    ControlCheck -->|"Yes<br/>(CFG/exaggeration)"| Original["ChatterboxTTS<br/>from chatterbox.tts"]
    
    ControlCheck -->|"No"| Original
    
    Multi --> Features1["Features:<br/>- language_id parameter<br/>- 23 languages"]
    Original --> Features2["Features:<br/>- cfg_weight<br/>- exaggeration"]
```

Sources: [example_tts.py:4-5](), [example_tts.py:23-26](), [example_for_mac.py:21-27]()

## Basic Usage Pattern

All model variants follow a consistent API pattern:

```mermaid
flowchart LR
    Import["Import Model Class<br/>(ChatterboxTTS or<br/>ChatterboxMultilingualTTS)"]
    
    Load["model = ModelClass.from_pretrained(device=device)"]
    
    Prepare["Prepare Inputs:<br/>- text (str)<br/>- audio_prompt_path (optional)<br/>- language_id (MTL only)"]
    
    Generate["wav = model.generate(text, ...)"]
    
    Save["torchaudio.save('output.wav', wav, model.sr)"]
    
    Import --> Load
    Load --> Prepare
    Prepare --> Generate
    Generate --> Save
```

### Common Parameters

The `generate()` method typically accepts these parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `text` | str | Required | Input text to synthesize [example_tts.py:20]() |
| `audio_prompt_path` | str | None | Path to reference audio for voice cloning [example_tts.py:32]() |
| `language_id` | str | None | ISO code (e.g., "fr", "zh") for MTL model [example_tts.py:25]() |
| `cfg_weight` | float | 0.5 | Classifier-free guidance weight [example_for_mac.py:26]() |
| `exaggeration` | float | 2.0 | Expressiveness control [example_for_mac.py:25]() |

Sources: [example_tts.py:17-36](), [example_for_mac.py:17-28]()

## First Synthesis Examples

### Standard English TTS

```python
import torchaudio as ta
from chatterbox.tts import ChatterboxTTS

# Load model (automatically detects device)
model = ChatterboxTTS.from_pretrained(device="cuda")

text = "Ezreal and Jinx teamed up for an epic late-game pentakill."
wav = model.generate(text)

# Save output using model's native sample rate
ta.save("test-1.wav", wav, model.sr)
```

Sources: [example_tts.py:17-21]()

### Multilingual TTS

```python
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

model = ChatterboxMultilingualTTS.from_pretrained(device="cuda")
text = "Bonjour, comment ça va?"

# Specify language_id for non-English text
wav = model.generate(text, language_id="fr")
```

Sources: [example_tts.py:23-26]()

### Voice Cloning

To synthesize with a specific voice, provide a reference audio file:

```python
wav = model.generate(
    "This text will be spoken in the target voice.",
    audio_prompt_path="path/to/reference.wav"
)
```

Sources: [example_tts.py:29-33]()

## Next Steps

- **[Installation and Setup](#2.1)**: Detailed dependency management and device setup.
- **[Quick Start Examples](#2.2)**: Comprehensive scripts for all three model variants.
- **[Web Interface Applications](#2.3)**: Using the Gradio apps for interactive generation.

Sources: [example_tts.py:1-36](), [example_for_mac.py:1-29]()

---

