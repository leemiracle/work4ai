# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chatterbox-Turbo.jpg](Chatterbox-Turbo.jpg)
- [README.md](README.md)
- [src/chatterbox/__init__.py](src/chatterbox/__init__.py)

</details>



## Purpose and Scope

This document provides an introduction to the Chatterbox TTS family, a set of three open-source text-to-speech models developed by Resemble AI. It describes the three model variants, their key features, and the shared architectural components that power them. For detailed installation instructions, see **Getting Started**. For model-specific documentation, see **Model Variants**. For deep dives into the T3 and S3Gen architectures, see sections **T3 Model Architecture** and **S3Gen Model Architecture**.

Sources: [README.md:4-21](), [README.md:160-169]()

## The Chatterbox TTS Family

Chatterbox consists of three model variants, each optimized for different use cases while sharing a common underlying architecture. All models provide zero-shot voice cloning using reference audio prompts.

| Model | Class Name | Parameters | Languages | Key Features | Primary Use Case |
|-------|-----------|------------|-----------|--------------|------------------|
| **Chatterbox-Turbo** | `ChatterboxTurboTTS` | 350M | English | Paralinguistic tags (`[laugh]`, `[cough]`, etc.)<br/>1-step decoder<br/>Lower VRAM requirements | Low-latency voice agents<br/>Production deployments |
| **Chatterbox-Multilingual** | `ChatterboxMultilingualTTS` | 500M | 23+ | Zero-shot cloning across languages<br/>Language-specific preprocessing | Global applications<br/>Localization |
| **Chatterbox** (Original) | `ChatterboxTTS` | 500M | English | CFG and exaggeration tuning<br/>Creative control parameters | General TTS<br/>Expressive/dramatic speech |

Sources: [README.md:23-31](), [src/chatterbox/__init__.py:9-11]()

### Supported Languages (Multilingual Model)

The `ChatterboxMultilingualTTS` model supports 23 languages: Arabic (ar), Danish (da), German (de), Greek (el), English (en), Spanish (es), Finnish (fi), French (fr), Hebrew (he), Hindi (hi), Italian (it), Japanese (ja), Korean (ko), Malay (ms), Dutch (nl), Norwegian (no), Polish (pl), Portuguese (pt), Russian (ru), Swedish (sv), Swahili (sw), Turkish (tr), Chinese (zh).

Sources: [README.md:103-104](), [src/chatterbox/__init__.py:11-11]()

## System Architecture

### Model Variant APIs and Shared Components

The following diagram shows how the three model variants relate to shared core components and specific text processing logic.

**Diagram: Model Hierarchy and Code Entity Association**
```mermaid
graph TB
    subgraph "Public API Layer"
        TurboAPI["ChatterboxTurboTTS<br/>(chatterbox.tts_turbo)"]
        MultiAPI["ChatterboxMultilingualTTS<br/>(chatterbox.mtl_tts)"]
        OriginalAPI["ChatterboxTTS<br/>(chatterbox.tts)"]
        VCAPI["ChatterboxVC<br/>(chatterbox.vc)"]
    end
    
    subgraph "Core Model Components"
        T3Model["T3<br/>(chatterbox.model.t3_model)"]
        S3GenModel["S3Gen<br/>(chatterbox.model.s3gen)"]
        VoiceEnc["VoiceEncoder<br/>(chatterbox.model.campplus)"]
    end
    
    subgraph "Text Processing"
        EnTok["EnTokenizer<br/>(chatterbox.text_process.en_tokenizer)"]
        MTLTok["MTLTokenizer<br/>(chatterbox.text_process.tokenizer)"]
    end
    
    subgraph "Audio Processing"
        S3Tok["S3Tokenizer<br/>(chatterbox.model.s3tokenizer)"]
    end
    
    TurboAPI --> T3Model
    TurboAPI --> S3GenModel
    TurboAPI --> VoiceEnc
    TurboAPI --> EnTok
    
    MultiAPI --> T3Model
    MultiAPI --> S3GenModel
    MultiAPI --> VoiceEnc
    MultiAPI --> MTLTok
    
    OriginalAPI --> T3Model
    OriginalAPI --> S3GenModel
    OriginalAPI --> VoiceEnc
    OriginalAPI --> EnTok

    VCAPI --> S3GenModel
    VCAPI --> VoiceEnc
    
    S3GenModel --> S3Tok
```

All three model variants share core components but differ in configuration. `T3` handles text-to-speech-token conversion, `S3Gen` (via `S3Token2Wav` logic) handles speech-token-to-audio conversion, and `VoiceEncoder` extracts speaker embeddings from reference audio.

Sources: [README.md:13-31](), [src/chatterbox/__init__.py:9-11]()

### Two-Stage Generation Pipeline

Chatterbox uses a two-stage architecture for audio synthesis, bridging discrete tokens and continuous waveforms.

**Diagram: Data Flow and Component Interaction**
```mermaid
flowchart LR
    subgraph "Input"
        TextInput["Text Input"]
        RefAudio["Reference Audio<br/>(10s recommended)"]
    end
    
    subgraph "Stage 1: T3 Model"
        TextProc["Text Processing<br/>EnTokenizer / MTLTokenizer"]
        SpeakerEmb["VoiceEncoder<br/>extract speaker_emb"]
        T3["T3 Model<br/>Text Tokens → Speech Tokens"]
    end
    
    subgraph "Stage 2: S3Gen Model"
        S3Tokenizer["S3Tokenizer<br/>extract ref tokens"]
        FlowMatching["CausalMaskedDiffWithXvec<br/>Flow Matching<br/>Tokens → Mels"]
        Vocoder["HiFTGenerator<br/>Mel → Waveform"]
    end
    
    subgraph "Post-Processing"
        Watermark["PerTh Watermarking"]
    end
    
    subgraph "Output"
        AudioOut["Audio Output<br/>24kHz WAV"]
    end
    
    TextInput --> TextProc
    TextProc --> T3
    RefAudio --> SpeakerEmb
    SpeakerEmb --> T3
    
    T3 --> |"Speech Tokens (25Hz)"| FlowMatching
    RefAudio --> S3Tokenizer
    S3Tokenizer --> FlowMatching
    
    FlowMatching --> Vocoder
    Vocoder --> Watermark
    Watermark --> AudioOut
```

**Stage 1 (T3)**: Text is tokenized and combined with a `speaker_emb` (extracted from reference audio via `VoiceEncoder`) to generate discrete speech tokens at a 25Hz frame rate.

**Stage 2 (S3Gen)**: Speech tokens are converted to mel-spectrograms using flow matching (via `CausalMaskedDiffWithXvec`), then vocoded to 24kHz audio waveforms using `HiFTGenerator`.

Sources: [README.md:15-17](), [README.md:61-68](), [README.md:117-120]()

### Sample Rate Handling

The pipeline processes audio at specific internal sample rates:
- **16kHz (`S3_SR`)**: Used for the `VoiceEncoder` and `S3Tokenizer` (speech token extraction).
- **24kHz (`S3GEN_SR`)**: Used for the final audio output and the `HiFTGenerator` vocoder.

The T3 model produces speech tokens at 25Hz, which are upsampled to 50Hz in S3Gen to match the mel-spectrogram frame rate.

Sources: [README.md:67-68](), [README.md:83-90]()

## Key Features

### Zero-Shot Voice Cloning

All models support zero-shot voice cloning using a reference audio prompt (provided via `audio_prompt_path`). A 10-second reference clip is recommended to extract high-quality speaker embeddings.

Sources: [README.md:65](), [README.md:97-98]()

### Paralinguistic Tags (Turbo Only)

`ChatterboxTurboTTS` natively supports paralinguistic tags embedded in text, such as `[laugh]`, `[chuckle]`, and `[cough]`. These allow for non-speech vocalizations to be synthesized directly from the text input.

Sources: [README.md:17](), [README.md:62]()

### Built-in Watermarking

All models automatically embed imperceptible neural watermarks using Resemble AI's **PerTh** (Perceptual Threshold) watermarking system. This ensures responsible AI usage by allowing the origin of the audio to be identified even after compression or editing.

Sources: [README.md:117-125]()

## Configuration Differences

The model variants differ primarily in their parameter count and inference efficiency:

| Configuration | Turbo | Multilingual | Original |
|---------------|-------|--------------|----------|
| **Parameter Count** | 350M | 500M | 500M |
| **Decoder Steps** | 1 (Distilled) | 10 | 10 |
| **Language Support** | English | 23+ Languages | English |
| **Primary Tokenizer**| `EnTokenizer` | `MTLTokenizer` | `EnTokenizer` |

The `ChatterboxTurboTTS` model utilizes a distilled speech-token-to-mel decoder, reducing the required diffusion steps from 10 down to 1 for ultra-low latency.

Sources: [README.md:15](), [README.md:23-31]()

## Repository Structure

| Directory/File | Purpose |
|----------------|---------|
| `src/chatterbox/` | Main package containing model implementations. |
| `src/chatterbox/model/` | Core architectures including `T3`, `S3Gen`, and `VoiceEncoder`. |
| `src/chatterbox/text_process/` | Tokenization and language-specific normalization logic. |
| `src/chatterbox/tts_turbo.py` | Implementation of the `ChatterboxTurboTTS` class. |
| `src/chatterbox/mtl_tts.py` | Implementation of the `ChatterboxMultilingualTTS` class. |
| `src/chatterbox/tts.py` | Implementation of the original `ChatterboxTTS` class. |
| `src/chatterbox/vc.py` | Implementation of the `ChatterboxVC` voice conversion class. |

Sources: [src/chatterbox/__init__.py:1-11](), [README.md:56-101]()

---

# Page: Getting Started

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/install_check.yml](.github/workflows/install_check.yml)
- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)

</details>



This page covers the installation and initial setup of the Chatterbox TTS system, including dependency management, device configuration, and model loading procedures.

## Installation Methods

Chatterbox TTS supports two primary installation methods: package installation via PyPI and development installation from source.

### PyPI Installation

The simplest installation method uses the published package:

```bash
pip install chatterbox-tts
```

This installs version 0.1.7 [pyproject.toml:3-3]() with all required dependencies automatically managed.

### Source Installation

For development or customization, install from the GitHub repository:

```bash
git clone https://github.com/resemble-ai/chatterbox.git
cd chatterbox
pip install -e .
```

The standard installation process is verified via GitHub Actions on Ubuntu environments using Python 3.10 [.github/workflows/install_check.yml:16-23]().

**Installation Flow**
```mermaid
graph TB
    subgraph InstallSources["Installation Sources"]
        PyPI["PyPI Package<br/>chatterbox-tts v0.1.7"]
        GitHub["GitHub Repository<br/>resemble-ai/chatterbox"]
    end
    
    subgraph InstallMethods["Installation Methods"]
        PipInstall["pip install chatterbox-tts"]
        SourceInstall["pip install -e ."]
    end
    
    subgraph DepResolution["Dependency Resolution"]
        PyprojectToml["pyproject.toml"]
        CoreDeps["Core Dependencies<br/>torch==2.6.0<br/>torchaudio==2.6.0<br/>transformers==5.2.0"]
        MLDeps["ML Dependencies<br/>diffusers==0.29.0<br/>safetensors==0.5.3<br/>conformer==0.3.2"]
        AudioDeps["Audio Dependencies<br/>librosa==0.11.0<br/>resemble-perth<br/>pyloudnorm"]
        LangDeps["Language Dependencies<br/>s3tokenizer<br/>spacy-pkuseg<br/>pykakasi==2.3.0"]
        ConfigDeps["Configuration<br/>omegaconf<br/>gradio==6.8.0"]
    end
    
    PyPI --> PipInstall
    GitHub --> SourceInstall
    
    PipInstall --> PyprojectToml
    SourceInstall --> PyprojectToml
    
    PyprojectToml --> CoreDeps
    PyprojectToml --> MLDeps
    PyprojectToml --> AudioDeps
    PyprojectToml --> LangDeps
    PyprojectToml --> ConfigDeps
```

Sources: [pyproject.toml:1-32](), [.github/workflows/install_check.yml:1-24]()

## Dependencies and Requirements

The system requires Python 3.10 or higher [pyproject.toml:6-6](). Dependencies are managed with specific version constraints to ensure cross-platform compatibility, particularly for NumPy and PyTorch across different Python versions.

### Core Dependencies

| Category | Package | Version | Purpose |
|----------|---------|---------|---------|
| Runtime | numpy | >=1.24.0 | Numerical operations (v2.0.0+ for Python 3.13+) [pyproject.toml:13-14]() |
| Framework | torch | 2.6.0 | Core PyTorch framework (v2.9.0+ for Python 3.14+) [pyproject.toml:18-19]() |
| Audio | torchaudio | 2.6.0 | Audio processing backend [pyproject.toml:20-21]() |
| ML Models | transformers | 5.2.0 | Hugging Face model support [pyproject.toml:22-22]() |
| Diffusion | diffusers | 0.29.0 | Diffusion model implementation [pyproject.toml:23-23]() |
| Watermarking| resemble-perth| @master | Audio watermarking from GitHub [pyproject.toml:24-24]() |

### Specialized Dependencies

| Category | Package | Version | Purpose |
|----------|---------|---------|---------|
| Tokenization | s3tokenizer | - | Speech tokenization [pyproject.toml:16-16]() |
| Audio | librosa | 0.11.0 | Audio analysis [pyproject.toml:15-15]() |
| Architecture | conformer | 0.3.2 | Conformer encoder architecture [pyproject.toml:25-25]() |
| Text (CN) | spacy-pkuseg| - | Chinese text segmentation [pyproject.toml:27-27]() |
| Text (JP) | pykakasi | 2.3.0 | Japanese text processing [pyproject.toml:28-28]() |
| UI | gradio | 6.8.0 | Web interface framework [pyproject.toml:29-29]() |

Sources: [pyproject.toml:11-32]()

## Device Configuration

Chatterbox TTS utilizes PyTorch for device management, supporting CUDA, MPS (Metal Performance Shaders), and CPU backends.

**Device Detection and Model Loading**
```mermaid
graph TD
    subgraph DeviceDetect["Device Detection"]
        CUDACheck["torch.cuda.is_available()"]
        MPSCheck["torch.backends.mps.is_available()"]
        CPUFallback["CPU Fallback"]
    end
    
    subgraph DeviceConfig["Device Configuration"]
        CUDAConfig["device='cuda'"]
        MPSConfig["device='mps'"]
        CPUConfig["device='cpu'"]
    end
    
    subgraph ModelLoad["Model Loading API"]
        TurboLoad["ChatterboxTurboTTS.from_pretrained()"]
        ChatterboxLoad["ChatterboxTTS.from_pretrained()"]
        MTLLoad["ChatterboxMultilingualTTS.from_pretrained()"]
        VCLoad["ChatterboxVC.from_pretrained()"]
    end
    
    CUDACheck --> CUDAConfig
    MPSCheck --> MPSConfig
    CPUFallback --> CPUConfig
    
    CUDAConfig --> TurboLoad
    MPSConfig --> TurboLoad
    CPUConfig --> TurboLoad
    
    CUDAConfig --> ChatterboxLoad
    MPSConfig --> ChatterboxLoad
    CPUConfig --> ChatterboxLoad
    
    CUDAConfig --> MTLLoad
    MPSConfig --> MTLLoad
    CPUConfig --> MTLLoad

    CUDAConfig --> VCLoad
    MPSConfig --> VCLoad
    CPUConfig --> VCLoad
```

### Compute Backends

1.  **CUDA**: Primary target for NVIDIA GPUs. Recommended for production and high-throughput inference.
2.  **MPS**: Optimized for Apple Silicon (M1/M2/M3/M4) Macs.
3.  **CPU**: Universal fallback for environments without dedicated hardware acceleration.

Sources: [pyproject.toml:18-21](), [.github/workflows/install_check.yml:11-11]()

## Model Initialization

The codebase organizes models into specific classes that inherit from a common loading pattern.

**Model Class Association**
```mermaid
graph TB
    subgraph ModelClasses["Model Classes"]
        TurboTTS["ChatterboxTurboTTS<br/>(Turbo variant)"]
        OriginalTTS["ChatterboxTTS<br/>(Original variant)"]
        MultiTTS["ChatterboxMultilingualTTS<br/>(Multilingual variant)"]
        VCModel["ChatterboxVC<br/>(Voice Conversion)"]
    end
    
    subgraph CoreComponents["Core Code Entities"]
        T3["T3 Model<br/>(Text-to-Token)"]
        S3Gen["S3Gen Model<br/>(Token-to-Audio)"]
        VoiceEnc["VoiceEncoder<br/>(Speaker Embedding)"]
        Tokenizer["Tokenizer<br/>(EnTokenizer/MTLTokenizer)"]
    end
    
    TurboTTS --> T3
    TurboTTS --> S3Gen
    TurboTTS --> VoiceEnc
    TurboTTS --> Tokenizer
    
    OriginalTTS --> T3
    OriginalTTS --> S3Gen
    OriginalTTS --> VoiceEnc
    OriginalTTS --> Tokenizer
    
    MultiTTS --> T3
    MultiTTS --> S3Gen
    MultiTTS --> VoiceEnc
    MultiTTS --> Tokenizer

    VCModel --> T3
    VCModel --> S3Gen
    VCModel --> VoiceEnc
```

### Loading Procedures

All variants utilize the `from_pretrained` method to initialize weights and configurations.

*   **ChatterboxTurboTTS**: Optimized for low latency.
*   **ChatterboxTTS**: Standard English model with creative controls.
*   **ChatterboxMultilingualTTS**: Supports 23+ languages.
*   **ChatterboxVC**: Specialized for zero-shot voice conversion.

Sources: [pyproject.toml:1-5]()

## Installation Verification

After installation, verify the environment by checking the installed packages:

```bash
pip list | grep chatterbox
pip list | grep torch
```

Ensure that the build artifacts are correctly ignored by the version control system, including `build/`, `dist/`, and `*.egg-info/` [.gitignore:16-28](). Generated audio samples (`*.wav`) and checkpoints are also excluded to maintain a clean development environment [.gitignore:44-48]().

Sources: [.gitignore:1-49]()

---

# Page: Quick Start Examples

# Quick Start Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example_for_mac.py](example_for_mac.py)
- [example_tts.py](example_tts.py)
- [example_tts_turbo.py](example_tts_turbo.py)
- [example_vc.py](example_vc.py)
- [gradio_tts_turbo_app.py](gradio_tts_turbo_app.py)
- [src/chatterbox/models/s3gen/utils/intmeanflow.py](src/chatterbox/models/s3gen/utils/intmeanflow.py)

</details>



This document provides simple Python script examples demonstrating basic usage of all three Chatterbox TTS model variants and the Voice Conversion (VC) model. Each model has different optimization goals and features:

- **ChatterboxTurboTTS**: 350M parameters, optimized for low latency, supports paralinguistic tags.
- **ChatterboxTTS (Original)**: 500M parameters, English-only, supports CFG and exaggeration tuning.
- **ChatterboxMultilingualTTS**: 500M parameters, supports 23+ languages with zero-shot voice cloning.
- **ChatterboxVC**: Specialized for converting the speaker identity of an existing audio file to a target voice.

For interactive web interfaces, see page 2.3. For detailed API documentation of each variant, see pages 3.1, 3.2, 3.3, and 3.4.

Sources: [example_tts.py:4-5](), [example_tts_turbo.py:3-3](), [example_vc.py:4-4]()

## ChatterboxTurboTTS Example

`ChatterboxTurboTTS` is optimized for low-latency applications and supports paralinguistic tags for adding non-verbal sounds like `[laugh]`, `[chuckle]`, and `[cough]`. The complete example is shown in [example_tts_turbo.py:1-15]().

### Model Loading

The Turbo model is loaded using the `ChatterboxTurboTTS.from_pretrained()` class method:

```python
from chatterbox.tts_turbo import ChatterboxTurboTTS
model = ChatterboxTurboTTS.from_pretrained(device="cuda")
```

### Text with Paralinguistic Tags

Paralinguistic tags are embedded directly in the text string using square bracket notation. These are processed by the underlying `T3` model to influence the generated speech tokens.

```python
text = "Oh, that's hilarious! [chuckle] Um anyway, we do have a new model in store."
wav = model.generate(text)
```

The available tags include `[clear throat]`, `[sigh]`, `[shush]`, `[cough]`, `[groan]`, `[sniff]`, `[gasp]`, `[chuckle]`, and `[laugh]`.

### Audio Output

Generated audio is saved using `torchaudio.save()`:

```python
import torchaudio as ta
ta.save("test-turbo.wav", wav, model.sr)
```

The `model.sr` attribute provides the correct sample rate (24kHz for all Chatterbox models).

Sources: [example_tts_turbo.py:1-14](), [gradio_tts_turbo_app.py:9-12](), [gradio_tts_turbo_app.py:79-80]()

## ChatterboxTTS (Original) Example

The original `ChatterboxTTS` model provides 500M parameter English-only synthesis with creative controls such as `exaggeration` and `cfg_weight`.

### Model Loading and Generation

```python
from chatterbox.tts import ChatterboxTTS
model = ChatterboxTTS.from_pretrained(device="cuda")

text = "Ezreal and Jinx teamed up with Ahri, Yasuo, and Teemo to take down the enemy's Nexus."
wav = model.generate(text)
```

### Advanced Creative Controls

On platforms like macOS (MPS), you can use specific tuning parameters to influence the prosody:

```python
wav = model.generate(
    text, 
    audio_prompt_path="reference.wav",
    exaggeration=2.0,
    cfg_weight=0.5
)
```

Sources: [example_tts.py:17-21](), [example_for_mac.py:17-28]()

## ChatterboxMultilingualTTS Example

`ChatterboxMultilingualTTS` supports 23+ languages with zero-shot voice cloning.

### Language-Specific Generation

Each generation call requires a `language_id` parameter specifying the target language:

```python
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
multilingual_model = ChatterboxMultilingualTTS.from_pretrained(device="cuda")

french_text = "Bonjour, comment ça va? Ceci est le modèle multilingue Chatterbox."
wav_french = multilingual_model.generate(french_text, language_id="fr")
```

### Supported Language Codes

The model supports identifiers such as: `ar`, `da`, `de`, `el`, `en`, `es`, `fi`, `fr`, `he`, `hi`, `it`, `ja`, `ko`, `ms`, `nl`, `no`, `pl`, `pt`, `ru`, `sv`, `sw`, `tr`, `zh`.

Sources: [example_tts.py:23-26]()

## Voice Conversion (VC) Example

`ChatterboxVC` converts the voice in an existing audio file to match a target speaker's voice.

```python
from chatterbox.vc import ChatterboxVC

model = ChatterboxVC.from_pretrained(device="cuda")
wav = model.generate(
    audio="source_speech.wav",
    target_voice_path="target_speaker.wav",
)
import torchaudio as ta
ta.save("converted.wav", wav, model.sr)
```

Sources: [example_vc.py:1-24]()

## Device Selection

Example scripts demonstrate automatic device detection for CUDA, MPS (Apple Silicon), and CPU:

```python
import torch

if torch.cuda.is_available():
    device = "cuda"
elif torch.backends.mps.is_available():
    device = "mps"
else:
    device = "cpu"

model = ChatterboxTTS.from_pretrained(device=device)
```

Sources: [example_tts.py:8-17](), [example_vc.py:7-19]()

## Implementation Architecture Diagrams

### ChatterboxTurboTTS Inference Flow

This diagram maps the high-level "Natural Language" input to the specific code entities involved in the Turbo inference path.

```mermaid
flowchart TD
    Input["'Hello [laugh]' (String)"] --> Script["example_tts_turbo.py"]
    Script --> Class["ChatterboxTurboTTS"]
    Class -- "from_pretrained()" --> Load["_load_model_from_hf()"]
    Class -- "generate()" --> T3["T3 Model (Token-to-Token)"]
    T3 -- "Inference with Tags" --> S3Gen["S3Gen Model (Speech-to-Wave)"]
    S3Gen --> Waveform["torch.Tensor (24kHz)"]
    Waveform --> TASave["torchaudio.save()"]
```

Sources: [example_tts_turbo.py:3-14](), [gradio_tts_turbo_app.py:5-111]()

### ChatterboxVC Conversion Flow

This diagram associates the Voice Conversion process with the code entities defined in `chatterbox.vc`.

```mermaid
flowchart LR
    SrcAudio["'source.wav' (File)"] --> VCGen["ChatterboxVC.generate()"]
    TgtAudio["'target.wav' (File)"] --> VCGen
    VCGen --> VEncoder["VoiceEncoder (Speaker Embedding)"]
    VCGen --> VCPipeline["VC Pipeline Logic"]
    VCPipeline --> Output["Converted Waveform"]
```

Sources: [example_vc.py:4-23]()

## Code Entity Mapping

The following table maps system requirements to the primary code entities used in the quick start examples.

| Functionality | Class | Method | Module Path |
|---------------|-------|--------|-------------|
| Standard TTS | `ChatterboxTTS` | `generate()` | `chatterbox.tts` |
| Low-Latency TTS | `ChatterboxTurboTTS` | `generate()` | `chatterbox.tts_turbo` |
| Multilingual TTS | `ChatterboxMultilingualTTS` | `generate(language_id=...)` | `chatterbox.mtl_tts` |
| Voice Conversion | `ChatterboxVC` | `generate(audio=...)` | `chatterbox.vc` |
| Speaker Cloning | All TTS Classes | `generate(audio_prompt_path=...)` | (Varies by model) |

Sources: [example_tts.py:4-5](), [example_tts_turbo.py:3-3](), [example_vc.py:4-4](), [example_for_mac.py:3-3]()

---

# Page: Web Interface Applications

# Web Interface Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chatterbox-Multilingual.png](Chatterbox-Multilingual.png)
- [example_tts_turbo.py](example_tts_turbo.py)
- [gradio_tts_app.py](gradio_tts_app.py)
- [gradio_tts_turbo_app.py](gradio_tts_turbo_app.py)
- [gradio_vc_app.py](gradio_vc_app.py)
- [multilingual_app.py](multilingual_app.py)
- [src/chatterbox/models/s3gen/__init__.py](src/chatterbox/models/s3gen/__init__.py)
- [src/chatterbox/models/s3gen/utils/intmeanflow.py](src/chatterbox/models/s3gen/utils/intmeanflow.py)

</details>



This document covers the Gradio-based web applications that provide interactive user interfaces for the Chatterbox TTS system. These applications offer browser-based access to text-to-speech synthesis, multilingual TTS, turbo inference with paralinguistic controls, and voice conversion capabilities.

## Overview

The Chatterbox system provides four distinct web applications built with the Gradio framework:

| Application | File | Primary Class | Key Features |
|-------------|------|---------------|--------------|
| **English TTS** | `gradio_tts_app.py` | `ChatterboxTTS` | Standard English synthesis with CFG and exaggeration controls. |
| **Turbo TTS** | `gradio_tts_turbo_app.py` | `ChatterboxTurboTTS` | Low-latency inference with paralinguistic event tags (e.g., `[chuckle]`). |
| **Multilingual TTS** | `multilingual_app.py` | `ChatterboxMultilingualTTS` | Support for 23+ languages with language-specific presets. |
| **Voice Conversion** | `gradio_vc_app.py` | `ChatterboxVC` | Audio-to-audio conversion preserving source prosody in a target voice. |

Sources: [gradio_tts_app.py:1-94](), [gradio_tts_turbo_app.py:1-187](), [multilingual_app.py:1-106](), [gradio_vc_app.py:1-28]()

## Application Architecture

### Web Application Structure

The following diagram maps the high-level web interfaces to their corresponding core model classes and the Gradio framework components.

```mermaid
graph TB
    subgraph "Web Applications"
        EnglishApp["gradio_tts_app.py<br/>Standard Interface"]
        TurboApp["gradio_tts_turbo_app.py<br/>Turbo Interface"]
        MultiApp["multilingual_app.py<br/>Multilingual Interface"] 
        VCApp["gradio_vc_app.py<br/>Voice Conversion Interface"]
    end
    
    subgraph "Core Entity Space"
        ChatterboxTTS["ChatterboxTTS<br/>from_pretrained()"]
        ChatterboxTurbo["ChatterboxTurboTTS<br/>from_pretrained()"]
        ChatterboxMTL["ChatterboxMultilingualTTS<br/>from_pretrained()"]
        ChatterboxVC["ChatterboxVC<br/>from_pretrained()"]
    end
    
    subgraph "Gradio Framework"
        GrBlocks["gr.Blocks()<br/>Layout Manager"]
        GrInterface["gr.Interface()<br/>Simple Layout"]
        GrComponents["gr.Textbox, gr.Audio<br/>gr.Slider, gr.Button"]
    end
    
    EnglishApp --> ChatterboxTTS
    TurboApp --> ChatterboxTurbo
    MultiApp --> ChatterboxMTL
    VCApp --> ChatterboxVC
    
    EnglishApp --> GrBlocks
    TurboApp --> GrBlocks
    MultiApp --> GrBlocks
    VCApp --> GrInterface
    
    GrBlocks --> GrComponents
    GrInterface --> GrComponents
```

Sources: [gradio_tts_app.py:20-21](), [gradio_tts_turbo_app.py:79-80](), [multilingual_app.py:143-146](), [gradio_vc_app.py:9-17]()

### Data Flow and Generation

This diagram illustrates the flow from user input through the Gradio `generate` wrappers to the underlying model `generate` methods.

```mermaid
graph LR
    subgraph "User Input Components"
        TextInput["gr.Textbox<br/>text"]
        AudioInput["gr.Audio<br/>ref_wav"]
        Tags["gr.Button<br/>EVENT_TAGS"]
    end
    
    subgraph "Application Logic"
        GenerateFunc["generate()<br/>gradio_tts_turbo_app.py:83"]
        SetSeed["set_seed()<br/>gradio_tts_app.py:11"]
        ModelState["gr.State<br/>model_state"]
    end
    
    subgraph "Model Execution"
        ModelGenerate["model.generate()<br/>ChatterboxTurboTTS.generate()"]
        AudioOutput["(model.sr, wav.numpy())"]
    end
    
    TextInput --> GenerateFunc
    AudioInput --> GenerateFunc
    Tags -.->|JS Injection| TextInput
    
    GenerateFunc --> SetSeed
    ModelState --> GenerateFunc
    GenerateFunc --> ModelGenerate
    ModelGenerate --> AudioOutput
```

Sources: [gradio_tts_turbo_app.py:83-111](), [gradio_tts_app.py:24-41](), [gradio_vc_app.py:10-14]()

## English TTS Application

The English TTS application (`gradio_tts_app.py`) uses the `ChatterboxTTS` class. It is designed for high-quality English synthesis with creative controls like `exaggeration` [gradio_tts_app.py:55]() and `cfg_weight` [gradio_tts_app.py:56]().

- **State Management**: Uses `gr.State(None)` to cache the model instance across user interactions [gradio_tts_app.py:45]().
- **Sampling Options**: Exposes both `min_p` (newer sampler) and `top_p` (original sampler) controls [gradio_tts_app.py:61-62]().
- **Reference Audio**: Supports zero-shot cloning via `ref_wav` upload or microphone input [gradio_tts_app.py:54]().

Sources: [gradio_tts_app.py:44-87]()

## Turbo TTS Application

The Turbo application (`gradio_tts_turbo_app.py`) utilizes `ChatterboxTurboTTS` for faster inference and supports paralinguistic event tags.

### Paralinguistic Tag Interface
The UI includes a set of interactive buttons for `EVENT_TAGS` such as `[chuckle]`, `[sigh]`, and `[gasp]` [gradio_tts_turbo_app.py:9-12](). 
- **JS Injection**: A custom JavaScript snippet `INSERT_TAG_JS` handles inserting these tags at the current cursor position in the text area [gradio_tts_turbo_app.py:48-66]().
- **Styling**: Custom CSS is applied to create a "tag-container" for better visual organization of the event buttons [gradio_tts_turbo_app.py:17-46]().

### Generation Parameters
In addition to standard parameters, the Turbo app includes:
- **Loudness Normalization**: A `norm_loudness` checkbox that targets -27 LUFS [gradio_tts_turbo_app.py:161]().
- **Top K**: A slider for `top_k` sampling [gradio_tts_turbo_app.py:158]().

Sources: [gradio_tts_turbo_app.py:114-181]()

## Multilingual TTS Application

The multilingual application (`multilingual_app.py`) provides a 23-language interface using `ChatterboxMultilingualTTS`.

### Language Presets
The app features a `LANGUAGE_CONFIG` dictionary containing optimized reference audio and example text for languages ranging from Arabic (`ar`) to Chinese (`zh`) [multilingual_app.py:13-106]().
- **Dynamic UI**: When a user selects a language from the dropdown, the `on_language_change` callback automatically updates the text and reference audio components [multilingual_app.py:296-301]().
- **Supported Languages**: Displays a formatted list of all supported codes and names [multilingual_app.py:117-133]().

### Global Model Instance
Unlike the English app's session state, the multilingual app uses a global `MODEL` variable [multilingual_app.py:11]() and a `get_or_load_model()` helper to ensure the model is initialized only once at startup [multilingual_app.py:136-150]().

Sources: [multilingual_app.py:239-318]()

## Voice Conversion Application

The voice conversion app (`gradio_vc_app.py`) provides a simplified audio-to-audio interface.

- **Implementation**: Built using `gr.Interface` for a streamlined input-output mapping [gradio_vc_app.py:17-24]().
- **Functionality**: Takes an "Input audio file" and a "Target voice audio file" [gradio_vc_app.py:20-21]().
- **Logic**: The `generate` function calls `model.generate(audio, target_voice_path=target_voice_path)` to perform the conversion [gradio_vc_app.py:11-13]().

Sources: [gradio_vc_app.py:1-28]()

## Common Implementation Details

### Device Setup
All applications detect the available hardware at startup:
```python
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
```
Sources: [gradio_tts_app.py:8](), [gradio_tts_turbo_app.py:7](), [multilingual_app.py:7](), [gradio_vc_app.py:6]()

### Reproducibility
The `set_seed` function is standard across the TTS apps, ensuring consistent results by seeding `torch`, `numpy`, and `random` [gradio_tts_app.py:11-16](), [gradio_tts_turbo_app.py:69-75]().

### Audio Output
Generation functions across all apps return a tuple of `(sample_rate, waveform)` which Gradio interprets to render the audio player [gradio_tts_app.py:41](), [gradio_tts_turbo_app.py:111](), [gradio_vc_app.py:14]().

---

# Page: Model Variants

# Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chatterbox-Turbo.jpg](Chatterbox-Turbo.jpg)
- [README.md](README.md)
- [src/chatterbox/__init__.py](src/chatterbox/__init__.py)

</details>



The Chatterbox TTS family consists of three distinct text-to-speech model variants and a dedicated voice conversion model. Each is optimized for specific use cases while sharing core architectural components like the T3 (Token-to-Token) and S3Gen subsystems.

## Variant Overview

The model variants differ in parameter count, language support, and optimization focus:

| Variant | Parameters | Languages | Primary Optimization | Key Differentiators |
|---------|-----------|-----------|---------------------|-------------------|
| **ChatterboxTurboTTS** | 350M | English | Low-latency inference | Paralinguistic tags, 1-step decoder, reduced VRAM |
| **ChatterboxMultilingualTTS** | 500M | 23+ languages | Global coverage | Cross-lingual transfer, language-specific processing |
| **ChatterboxTTS (Original)** | 500M | English | Expressive control | CFG tuning, exaggeration control |
| **ChatterboxVC** | N/A | Voice-agnostic | Voice conversion | Converts existing audio to target speaker |

All variants produce 24kHz output audio and integrate PerTh watermarking for responsible AI deployment.

**Sources:** [README.md:13-31](), [src/chatterbox/__init__.py:9-11]()

## Architecture Comparison

While all variants share the T3 and S3Gen subsystems, they utilize different configurations and tokenization strategies.

### System Mapping: Text to Code Entities

The following diagram bridges the high-level system names with the specific Python classes and configuration types found in the codebase.

```mermaid
graph TB
    subgraph Turbo["ChatterboxTurboTTS (350M)"]
        TurboT3["T3 Model<br/>english_only config"]
        TurboS3["S3Gen<br/>1-step MeanFlow"]
        TurboTok["EnTokenizer<br/>vocab_size: 704"]
    end
    
    subgraph Multi["ChatterboxMultilingualTTS (500M)"]
        MultiT3["T3 Model<br/>multilingual config"]
        MultiS3["S3Gen<br/>10-step CFM"]
        MultiTok["MTLTokenizer<br/>vocab_size: 2454"]
    end
    
    subgraph VC["ChatterboxVC"]
        VCS3["S3Gen<br/>Voice Conversion Path"]
        VCTok["S3Tokenizer<br/>Audio to Tokens"]
    end
    
    subgraph Shared["Shared Components"]
        VE["VoiceEncoder<br/>CAMPPlus<br/>256-dim speaker_emb"]
        Perth["PerthImplicitWatermarker"]
    end
    
    TurboTok --> TurboT3
    MultiTok --> MultiT3
    MultiT3 --> MultiS3
    TurboT3 --> TurboS3
    VCTok --> VCS3
    
    VE --> TurboT3
    VE --> MultiT3
    VE --> VCS3
    
    TurboS3 --> Perth
    MultiS3 --> Perth
    VCS3 --> Perth
```

**Sources:** [src/chatterbox/tts.py:106-127](), [src/chatterbox/mtl_tts.py:22-35](), [src/chatterbox/vc.py:16-25]()

## Key Architectural Differences

### S3Gen Decoder Optimization
The most significant performance difference lies in the `S3Gen` decoder implementation used by the Turbo variant compared to the standard models.

| Aspect | Turbo | Multilingual / Original |
|--------|-------|----------------------|
| Inference steps | 1 | 10 |
| Decoder type | Distilled 1-step | Standard CFM |
| Latency | ~10x faster | Standard |
| VRAM usage | Lower | Higher |

The 1-step decoder in Turbo was achieved through knowledge distillation, reducing generation from 10 steps to just one while retaining high-fidelity output.

**Sources:** [README.md:15-17]()

### Text Processing Pipeline

The text processing logic varies significantly between the English-only models and the multilingual model.

```mermaid
flowchart LR
    subgraph Input
        Text["Raw Text String"]
    end
    
    subgraph TurboPath["ChatterboxTurboTTS"]
        TurboTok["EnTokenizer"]
        TurboTag["Paralinguistic Tags<br/>[laugh], [cough]"]
    end
    
    subgraph MultiPath["ChatterboxMultilingualTTS"]
        MultiPre["MTL Language<br/>Preprocessing"]
        MultiTok["MTLTokenizer"]
    end
    
    subgraph T3Stage["T3 Model Forward"]
        T3["src/chatterbox/models/t3/model.py"]
    end
    
    Text --> TurboTok
    TurboTok --> TurboTag
    TurboTag --> T3
    
    Text --> MultiPre
    MultiPre --> MultiTok
    MultiTok --> T3
```

**Sources:** [src/chatterbox/tts.py:22-61](), [src/chatterbox/mtl_tts.py:37-64]()

## Use Case Selection Guide

### [ChatterboxTurboTTS](#3.1)
**Ideal for:** Low-latency voice agents, production environments, and real-time conversational AI.
- **Key Feature:** Native support for paralinguistic tags like `[laugh]`, `[cough]`, and `[chuckle]`.
- **Efficiency:** 350M parameters and 1-step inference for minimal compute overhead.

### [ChatterboxMultilingualTTS](#3.2)
**Ideal for:** Global localization and cross-lingual voice cloning.
- **Key Feature:** Supports 23+ languages including Chinese, Japanese, Korean, Russian, and Arabic.
- **Processing:** Includes language-specific text normalization (e.g., Jamo for Korean, Hiragana for Japanese).

### [ChatterboxTTS (Original)](#3.3)
**Ideal for:** Creative workflows requiring high expressiveness and manual tuning.
- **Key Feature:** Full control over `cfg_weight` and `exaggeration` parameters.
- **Tuning:** Best for dramatic or emotional speech where pacing needs manual adjustment.

### [ChatterboxVC (Voice Conversion)](#3.4)
**Ideal for:** Changing the speaker identity of existing audio recordings.
- **Key Feature:** Decouples content from identity without requiring text transcription.
- **API:** Uses `set_target_voice` to define the target speaker and `generate` to transform source audio.

**Sources:** [README.md:27-31](), [README.md:103-104](), [src/chatterbox/vc.py:35-50]()

## Generation Parameter Comparison

| Parameter | Turbo | Multilingual | Original | Purpose |
|-----------|-------|--------------|----------|---------|
| `temperature` | ✓ | ✓ | ✓ | Sampling randomness |
| `cfg_weight` | ✗ | ✓ | ✓ | Classifier-free guidance strength |
| `exaggeration` | ✗ | ✓ | ✓ | Emotional intensity control |
| `language_id` | ✗ | ✓ | ✗ | Target language code |
| Paralinguistic tags | ✓ | ✗ | ✗ | In-text expression markers |

**Sources:** [src/chatterbox/tts.py:208-218](), [src/chatterbox/mtl_tts.py:100-110]()

## Responsible AI Integration

All API classes integrate the PerTh watermarking system via `perth.PerthImplicitWatermarker()`. This watermarker is applied to the final waveform before it is returned to the user, ensuring all generated content is traceable.

**Sources:** [src/chatterbox/tts.py:126](), [src/chatterbox/tts.py:271]()

---

# Page: ChatterboxTurboTTS

# ChatterboxTurboTTS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chatterbox-Turbo.jpg](Chatterbox-Turbo.jpg)
- [README.md](README.md)
- [example_tts_turbo.py](example_tts_turbo.py)
- [gradio_tts_turbo_app.py](gradio_tts_turbo_app.py)
- [src/chatterbox/models/s3gen/utils/intmeanflow.py](src/chatterbox/models/s3gen/utils/intmeanflow.py)
- [src/chatterbox/tts_turbo.py](src/chatterbox/tts_turbo.py)

</details>



## Purpose and Scope

This document covers the **ChatterboxTurboTTS** model, the most efficient variant in the Chatterbox TTS family. ChatterboxTurboTTS is a 350M parameter model optimized for low-latency speech synthesis with native support for paralinguistic tags. This page documents its architecture, API interface, generation parameters, and usage patterns.

For detailed information about the underlying T3 text-to-token model, see [T3 Model Architecture](). For the S3Gen token-to-audio model, see [S3Gen Model Architecture](). For other model variants, see [ChatterboxMultilingualTTS]() and [ChatterboxTTS (Original)]().

**Sources:** [README.md:13-17](), [src/chatterbox/tts_turbo.py:110-130]()

---

## Model Overview

ChatterboxTurboTTS is designed specifically for production environments requiring fast inference with minimal computational resources. The model achieves high-quality speech synthesis through three key optimizations:

| Feature | Specification | Comparison to Original |
|---------|--------------|------------------------|
| **Parameters** | 350M | 30% reduction (500M → 350M) |
| **Decoder Steps** | 1-step | 90% reduction (10 steps → 1 step) |
| **Language Support** | English only | Focused optimization |
| **Paralinguistic Tags** | Native support | 9 built-in tags |
| **VRAM Usage** | Lower | Reduced memory footprint |
| **Primary Use Case** | Voice agents, production | Real-time applications |

**Sources:** [README.md:15-31]()

---

## Architecture and Optimizations

### High-Level Architecture

ChatterboxTurboTTS shares the two-stage pipeline architecture with other Chatterbox models but applies specific optimizations at each stage.

```mermaid
graph TB
    subgraph "Input Processing"
        Text["Text Input<br/>(with optional paralinguistic tags)"]
        RefAudio["Reference Audio<br/>(10s prompt for voice cloning)"]
    end
    
    subgraph "ChatterboxTurboTTS Class"
        API["ChatterboxTurboTTS<br/>from_pretrained()"]
        GenMethod["generate() method"]
    end
    
    subgraph "Text Processing"
        PuncNorm["punc_norm<br/>Text Normalization"]
        EnTok["AutoTokenizer<br/>vocab_size: 50276"]
    end
    
    subgraph "Voice Conditioning"
        VoiceEnc["VoiceEncoder<br/>LSTM-based<br/>speaker_emb [256]"]
        S3Tok["S3Tokenizer<br/>speech_tokens [6563]"]
    end
    
    subgraph "T3 Stage"
        T3["T3 Model (Turbo Config)<br/>GPT2_medium backbone<br/>Text → Speech Tokens"]
    end
    
    subgraph "S3Gen Stage (1-Step Decoder)"
        S3Gen["S3Gen (meanflow=True)<br/>1-step flow matching<br/>Speech Tokens → Audio"]
    end
    
    subgraph "Post-Processing"
        Perth["PerthImplicitWatermarker<br/>Neural watermarking"]
        Output["Audio Output<br/>24kHz WAV"]
    end
    
    Text --> API
    RefAudio --> API
    API --> GenMethod
    
    GenMethod --> PuncNorm
    PuncNorm --> EnTok
    EnTok --> T3
    
    RefAudio --> VoiceEnc
    RefAudio --> S3Tok
    
    VoiceEnc --> T3
    S3Tok --> S3Gen
    
    T3 --> S3Gen
    S3Gen --> Perth
    Perth --> Output
```

**Diagram: ChatterboxTurboTTS Pipeline Architecture**

**Sources:** [src/chatterbox/tts_turbo.py:110-183](), [src/chatterbox/tts_turbo.py:29-65](), [README.md:15-17]()

### Turbo-Specific Optimizations

The "Turbo" designation reflects architectural optimizations across the pipeline:

#### 1. Streamlined Backbone
The T3 model for Turbo utilizes a `GPT2_medium` configuration for the Llama backbone [src/chatterbox/tts_turbo.py:150](). It operates with a text vocabulary size of 50,276 [src/chatterbox/tts_turbo.py:149]() and a speech token vocabulary of 6,563 [src/chatterbox/tts_turbo.py:151]().

#### 2. 1-Step "MeanFlow" Decoder
The S3Gen stage uses a distilled `meanflow` variant [src/chatterbox/tts_turbo.py:165](). This architecture employs a specialized time mixer initialized diagonally to map tokens to waveforms efficiently [src/chatterbox/models/s3gen/utils/intmeanflow.py:5-16](). This reduces the generation process from 10 steps to just one [README.md:15]().

#### 3. Efficient Conditioning
Turbo disables `use_perceiver_resampler` and `emotion_adv` in its `T3Config` to minimize compute overhead [src/chatterbox/tts_turbo.py:154-155]().

**Sources:** [src/chatterbox/tts_turbo.py:148-170](), [README.md:15-16](), [src/chatterbox/models/s3gen/utils/intmeanflow.py:5-16]()

---

## Paralinguistic Tags

ChatterboxTurboTTS natively supports paralinguistic tags that insert non-speech vocalizations. These are processed as part of the text sequence and influence the T3 model's autoregressive generation.

### Supported Tags

| Tag | Description |
|-----|-------------|
| `[clear throat]` | Throat clearing sound |
| `[sigh]` | Sighing |
| `[shush]` | Shushing sound |
| `[cough]` | Coughing |
| `[groan]` | Groaning |
| `[sniff]` | Sniffing |
| `[gasp]` | Gasping |
| `[chuckle]` | Light laughter |
| `[laugh]` | Full laughter |

**Sources:** [gradio_tts_turbo_app.py:9-12](), [README.md:17]()

### Implementation in Code
The `punc_norm` function handles basic cleanup of input text, such as normalizing ellipses and quotes, before it is passed to the `AutoTokenizer` [src/chatterbox/tts_turbo.py:29-65]().

---

## API Interface

### Class Structure

```mermaid
graph TB
    subgraph "ChatterboxTurboTTS Class"
        Class["ChatterboxTurboTTS"]
        FromPretrained["from_pretrained(device)"]
        Generate["generate(text, audio_prompt_path, ... )"]
    end
    
    subgraph "Core Components"
        T3Comp["self.t3: T3"]
        S3GenComp["self.s3gen: S3Gen"]
        VEComp["self.ve: VoiceEncoder"]
        TokComp["self.tokenizer: EnTokenizer"]
        WMComp["self.watermarker: PerthImplicitWatermarker"]
    end
    
    subgraph "Data Structures"
        Conds["Conditionals Class"]
        T3Cond["T3Cond (speaker_emb, etc)"]
    end
    
    Class --> FromPretrained
    Class --> Generate
    
    FromPretrained --> T3Comp
    FromPretrained --> S3GenComp
    FromPretrained --> VEComp
    FromPretrained --> TokComp
    
    Generate --> T3Comp
    Generate --> S3GenComp
    
    Conds --> T3Cond
```

**Diagram: ChatterboxTurboTTS Class Structure and API**

**Sources:** [src/chatterbox/tts_turbo.py:110-130](), [src/chatterbox/tts_turbo.py:68-108]()

### Initialization

The `from_pretrained()` method downloads model weights from the `ResembleAI/chatterbox-turbo` repository [src/chatterbox/tts_turbo.py:26](). It initializes the `VoiceEncoder`, `T3`, and `S3Gen` components with the optimized Turbo parameters [src/chatterbox/tts_turbo.py:142-170]().

```python
from chatterbox.tts_turbo import ChatterboxTurboTTS

# Load model on CUDA
model = ChatterboxTurboTTS.from_pretrained(device="cuda")
```

**Sources:** [src/chatterbox/tts_turbo.py:186-202](), [example_tts_turbo.py:6]()

### Generation Parameters

The `generate` method supports several sampling and post-processing parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `text` | str | - | Input text (supports paralinguistic tags) |
| `audio_prompt_path`| str | None | Path to reference audio for voice cloning |
| `temperature` | float | 0.8 | Controls randomness in T3 sampling |
| `top_p` | float | 0.95 | Nucleus sampling threshold |
| `top_k` | int | 1000 | Limits sampling to top K tokens |
| `repetition_penalty`| float | 1.2 | Penalizes repeated tokens |
| `norm_loudness` | bool | True | Normalizes output to -27 LUFS [src/chatterbox/tts_turbo.py:204-215]() |

**Sources:** [src/chatterbox/tts_turbo.py:233-242](), [gradio_tts_turbo_app.py:101-110]()

---

## Usage Examples

### Basic Generation with Tags

```python
import torchaudio as ta
from chatterbox.tts_turbo import ChatterboxTurboTTS

model = ChatterboxTurboTTS.from_pretrained(device="cuda")

text = "Hi there [chuckle], I'm calling about the billing issue."
# Uses default internal voice if audio_prompt_path is omitted
wav = model.generate(text)

ta.save("output.wav", wav, model.sr)
```

**Sources:** [example_tts_turbo.py:1-14](), [src/chatterbox/tts_turbo.py:233]()

### Voice Cloning

To clone a voice, provide a reference clip (minimum 5 seconds recommended) [src/chatterbox/tts_turbo.py:221]().

```python
wav = model.generate(
    text="This is a cloned voice.",
    audio_prompt_path="path/to/reference.wav"
)
```

**Sources:** [src/chatterbox/tts_turbo.py:221](), [README.md:65]()

---

## Inference Pipeline Detail

### Complete Data Flow

```mermaid
flowchart TB
    subgraph "Pre-Processing"
        Punc["punc_norm()"]
        Tok["AutoTokenizer.encode()"]
    end
    
    subgraph "Conditioning"
        VE["VoiceEncoder.encode()"]
        S3T["S3Tokenizer.tokenize()"]
        Conds["prepare_conditionals()"]
    end
    
    subgraph "Model Execution"
        T3M["T3.generate_turbo()"]
        S3M["S3Gen.generate() (1-step)"]
    end
    
    subgraph "Post-Processing"
        WM["PerthImplicitWatermarker"]
        Loud["norm_loudness()"]
    end
    
    Punc --> Tok
    VE --> Conds
    S3T --> Conds
    
    Tok --> T3M
    Conds --> T3M
    
    T3M --> S3M
    S3M --> WM
    WM --> Loud
```

**Diagram: Complete Inference Pipeline with Method Calls**

**Sources:** [src/chatterbox/tts_turbo.py:233-294](), [src/chatterbox/tts_turbo.py:217-231]()

### Key Constants
- `ENC_COND_LEN`: 15 seconds of S3 tokens for encoder conditioning [src/chatterbox/tts_turbo.py:111]().
- `DEC_COND_LEN`: 10 seconds of S3GEN samples for decoder conditioning [src/chatterbox/tts_turbo.py:112]().
- `S3GEN_SR`: 24,000 Hz output sample rate [src/chatterbox/tts_turbo.py:17]().

**Sources:** [src/chatterbox/tts_turbo.py:111-112](), [src/chatterbox/tts_turbo.py:123]()

---

# Page: ChatterboxMultilingualTTS

# ChatterboxMultilingualTTS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chatterbox-Multilingual.png](Chatterbox-Multilingual.png)
- [multilingual_app.py](multilingual_app.py)
- [src/chatterbox/mtl_tts.py](src/chatterbox/mtl_tts.py)

</details>



## Purpose and Scope

The `ChatterboxMultilingualTTS` class is the primary interface for the multilingual variant of the Chatterbox text-to-speech system. It supports 23+ languages with zero-shot voice cloning capabilities, utilizing specialized language-specific text processing pipelines and a 2454-token vocabulary. The model is designed to handle diverse writing systems—including logographic (Chinese), syllabic (Korean), and abjad (Arabic/Hebrew) scripts—by normalizing them into a unified token space for the T3 transformer.

For information about the English-only variant, see [ChatterboxTTS (Original)](#3.3). For the low-latency variant with paralinguistic tags, see [ChatterboxTurboTTS](#3.1). For details on the underlying T3 and S3Gen architectures shared across all variants, see [T3 Model Architecture](#4) and [S3Gen Model Architecture](#5).

**Sources:** [src/chatterbox/mtl_tts.py:133-156](), [src/chatterbox/mtl_tts.py:23-48]()

---

## Supported Languages

The multilingual model supports 23 languages identified by ISO 639-1 codes. Each language receives specialized text preprocessing tailored to its phonological and orthographic requirements.

| Language | Code | Special Processing |
|----------|------|-------------------|
| Arabic | `ar` | Standard processing |
| Chinese | `zh` | Cangjie encoding, pkuseg segmentation |
| Danish | `da` | Standard processing |
| Dutch | `nl` | Standard processing |
| English | `en` | Standard processing |
| Finnish | `fi` | Standard processing |
| French | `fr` | Standard processing |
| German | `de` | Standard processing |
| Greek | `el` | Standard processing |
| Hebrew | `he` | Diacritic insertion (dicta_onnx) |
| Hindi | `hi` | Standard processing |
| Italian | `it` | Standard processing |
| Japanese | `ja` | Hiragana normalization (pykakasi) |
| Korean | `ko` | Jamo decomposition |
| Malay | `ms` | Standard processing |
| Norwegian | `no` | Standard processing |
| Polish | `pl` | Standard processing |
| Portuguese | `pt` | Standard processing |
| Russian | `ru` | Stress mark insertion |
| Spanish | `es` | Standard processing |
| Swahili | `sw` | Standard processing |
| Swedish | `sv` | Standard processing |
| Turkish | `tr` | Standard processing |

The language identifiers are stored in the `SUPPORTED_LANGUAGES` dictionary.

**Sources:** [src/chatterbox/mtl_tts.py:23-48]()

---

## Architecture Overview

### Component Diagram

The following diagram illustrates the relationship between the `ChatterboxMultilingualTTS` class and its internal code entities.

```mermaid
graph TB
    subgraph CMTTS_Class["ChatterboxMultilingualTTS (mtl_tts.py)"]
        MTL["ChatterboxMultilingualTTS"]
        CondData["Conditionals Dataclass"]
        Watermark["perth.PerthImplicitWatermarker"]
    end
    
    subgraph Core_Models["Core Code Entities"]
        T3Mtl["T3 (t3.py)<br/>Config: T3Config.multilingual()"]
        S3G["S3Gen (s3gen.py)"]
        VEnc["VoiceEncoder (voice_encoder.py)"]
    end
    
    subgraph Text_Stack["Text Processing (tokenizer.py)"]
        MTLTok["MTLTokenizer"]
        PNorm["punc_norm()"]
        
        subgraph Specialized_Processors["Language Processors"]
            CJ["ChineseCangjieConverter"]
            HK["hiragana_normalize"]
            HD["add_hebrew_diacritics"]
            KN["korean_normalize"]
            RS["add_russian_stress"]
        end
    end
    
    MTL --> T3Mtl
    MTL --> S3G
    MTL --> VEnc
    MTL --> MTLTok
    MTL --> Watermark
    
    MTLTok --> PNorm
    MTLTok --> Specialized_Processors
    
    T3Mtl -.->|"Generates Tokens"| S3G
    S3G -.->|"Generates Audio"| Watermark
```

**Sources:** [src/chatterbox/mtl_tts.py:133-156](), [src/chatterbox/mtl_tts.py:172-194]()

---

## Class Initialization and Model Loading

### ChatterboxMultilingualTTS Constructor

The `ChatterboxMultilingualTTS` class [src/chatterbox/mtl_tts.py:139-156]() initializes with the following components:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `t3` | `T3` | The text-to-speech-token transformer model. |
| `s3gen` | `S3Gen` | The speech-token-to-waveform generator. |
| `ve` | `VoiceEncoder` | Extracts speaker embeddings from reference audio. |
| `tokenizer` | `MTLTokenizer` | Handles multilingual text normalization and encoding. |
| `device` | `str` | The compute device (e.g., "cuda", "cpu", "mps"). |
| `conds` | `Conditionals` | Optional pre-computed conditioning tensors. |

### Loading from Pretrained Weights

The `from_pretrained()` method [src/chatterbox/mtl_tts.py:202-220]() automates the download and setup of the multilingual pipeline.

```mermaid
flowchart TD
    Start["ChatterboxMultilingualTTS.from_pretrained(device)"]
    Snap["snapshot_download(repo_id='ResembleAI/chatterbox')"]
    Local["from_local(ckpt_dir, device)"]
    
    LoadVE["VoiceEncoder.load_state_dict('ve.pt')"]
    LoadT3["T3(T3Config.multilingual())<br/>load_safetensors('t3_mtl23ls_v2.safetensors')"]
    LoadS3["S3Gen.load_state_dict('s3gen.pt')"]
    LoadTok["MTLTokenizer('grapheme_mtl_merged_expanded_v1.json')"]
    
    Init["Initialize Class Instance"]
    
    Start --> Snap
    Snap --> Local
    Local --> LoadVE
    Local --> LoadT3
    Local --> LoadS3
    Local --> LoadTok
    LoadTok --> Init
```

**Sources:** [src/chatterbox/mtl_tts.py:163-199](), [src/chatterbox/mtl_tts.py:202-220]()

---

## Multilingual Text Processing Pipeline

### Text Normalization Flow

Before tokenization, input text is cleaned and normalized via `punc_norm()` [src/chatterbox/mtl_tts.py:51-90]() and then passed through `MTLTokenizer.preprocess_text()`.

1. **Punctuation Normalization**: `punc_norm` capitalizes the first letter, removes multiple spaces, replaces uncommon ellipsis/dashes with standard commas/hyphens, and ensures the sentence ends with punctuation [src/chatterbox/mtl_tts.py:59-89]().
2. **Language Prepending**: The `language_id` is prepended to the text (e.g., `[en]Hello`).
3. **Space Replacement**: Spaces are replaced with a special `[SPACE]` token.
4. **Special Processing**:
    - **Chinese (`zh`)**: Uses `ChineseCangjieConverter` to map characters to Cangjie components [src/chatterbox/mtl_tts.py:216]().
    - **Japanese (`ja`)**: Uses `hiragana_normalize` to convert Kanji to Hiragana via `pykakasi`.
    - **Korean (`ko`)**: Uses `korean_normalize` to decompose syllables into Jamo.
    - **Hebrew (`he`)**: Adds nikud marks via `add_hebrew_diacritics`.
    - **Russian (`ru`)**: Adds stress marks via `add_russian_stress`.

**Sources:** [src/chatterbox/mtl_tts.py:51-90](), [src/chatterbox/mtl_tts.py:268-275]()

---

## Conditioning and Generation

### Conditionals Dataclass

The `Conditionals` dataclass [src/chatterbox/mtl_tts.py:93-132]() stores tensors required for both stages of the pipeline:
- **T3 Conditionals**: `speaker_emb`, `cond_prompt_speech_tokens`, `emotion_adv`.
- **S3Gen Conditionals**: Reference features (`prompt_feat`), prompt tokens, and embeddings.

### Generation Pipeline

The `generate()` method [src/chatterbox/mtl_tts.py:233-301]() executes the full inference path.

```mermaid
sequenceDiagram
    participant API as generate()
    participant T3 as T3 Model
    participant S3 as S3Gen Model
    participant W as Watermarker
    
    API->>API: punc_norm(text)
    API->>API: tokenizer.text_to_tokens(text, language_id)
    API->>T3: inference(tokens, T3Cond, sampling_params)
    T3-->>API: speech_tokens
    API->>API: drop_invalid_tokens(speech_tokens)
    API->>S3: inference(speech_tokens, ref_dict)
    S3-->>API: raw_audio
    API->>W: apply_watermark(raw_audio)
    W-->>API: watermarked_audio
```

**Key Inference Steps:**
- **Sampling**: Supports `temperature`, `top_p`, `min_p`, and `repetition_penalty` [src/chatterbox/mtl_tts.py:277-287]().
- **CFG**: Uses Classifier-Free Guidance by duplicating input tokens and applying `cfg_weight` [src/chatterbox/mtl_tts.py:270]().
- **Truncation**: Reference audio is truncated to `ENC_COND_LEN` (6s) for the encoder and `DEC_COND_LEN` (10s) for the decoder [src/chatterbox/mtl_tts.py:136-137]().

**Sources:** [src/chatterbox/mtl_tts.py:93-132](), [src/chatterbox/mtl_tts.py:233-301]()

---

## Web Interface

The `multilingual_app.py` script [multilingual_app.py:1-318]() provides a Gradio-based UI for interacting with the model. It includes a `LANGUAGE_CONFIG` dictionary [multilingual_app.py:13-106]() containing default audio prompts and text samples for all 23 languages to demonstrate the model's capabilities across different scripts.

**Sources:** [multilingual_app.py:1-318]()

---

# Page: ChatterboxTTS (Original)

# ChatterboxTTS (Original)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio_tts_app.py](gradio_tts_app.py)
- [src/chatterbox/tts.py](src/chatterbox/tts.py)

</details>



## Purpose and Scope

This document covers the **ChatterboxTTS (Original)** model variant, the foundational 500-million parameter English-only text-to-speech model. This model provides fine-grained creative control through two key parameters: **CFG (Classifier-Free Guidance) weight** for pacing control and **exaggeration** for prosodic intensity.

For the optimized low-latency variant with paralinguistic tags, see [ChatterboxTurboTTS](3.1). For multilingual support across 23+ languages, see [ChatterboxMultilingualTTS](3.2). For details on the underlying T3 model architecture, see [T3 Model Architecture](4). For the S3Gen speech synthesis stage, see [S3Gen Model Architecture](5).

**Sources:** [src/chatterbox/tts.py:106-273]()

---

## Model Overview

ChatterboxTTS is the original model in the Chatterbox family, designed for general-purpose zero-shot voice cloning with creative control. Unlike ChatterboxTurboTTS's focus on latency or ChatterboxMultilingualTTS's language breadth, this model prioritizes expressive control through adjustable CFG and exaggeration parameters.

### Key Characteristics

| Attribute | Value |
|-----------|-------|
| **Parameters** | 500M |
| **Languages** | English only |
| **Tokenizer** | `EnTokenizer` (704 vocabulary) |
| **Sample Rate** | 24kHz output |
| **Reference Audio Length** | 10 seconds (recommended) |
| **Primary Use Cases** | Narration, creative content, general TTS with fine control |

**Sources:** [src/chatterbox/tts.py:106-127](), [src/chatterbox/tts.py:119-119]()

---

## Architecture and Components

```mermaid
graph TB
    subgraph "ChatterboxTTS Class"
        TTS["ChatterboxTTS<br/>(tts.py)"]
        TTS_Methods["Methods:<br/>- from_pretrained()<br/>- from_local()<br/>- prepare_conditionals()<br/>- generate()"]
    end
    
    subgraph "Core Models"
        T3Model["T3 Model<br/>(models/t3.py)"]
        S3GenModel["S3Gen Model<br/>(models/s3gen.py)"]
        VEModel["VoiceEncoder<br/>(models/voice_encoder.py)"]
        Tokenizer["EnTokenizer<br/>(models/tokenizers.py)"]
    end
    
    subgraph "Conditionals Container"
        CondsClass["Conditionals dataclass<br/>(tts.py:64-104)"]
        T3CondField["t3: T3Cond<br/>(models/t3/modules/cond_enc.py)"]
        GenCondField["gen: dict<br/>(S3Gen inputs)"]
    end
    
    subgraph "Supporting Components"
        S3Tok["S3Tokenizer<br/>(models/s3tokenizer.py)"]
        Perth["PerthImplicitWatermarker<br/>(perth library)"]
        PuncNorm["punc_norm()<br/>(tts.py:22-61)"]
    end
    
    TTS --> T3Model
    TTS --> S3GenModel
    TTS --> VEModel
    TTS --> Tokenizer
    TTS --> CondsClass
    TTS --> Perth
    TTS --> PuncNorm
    
    CondsClass --> T3CondField
    CondsClass --> GenCondField
    
    S3GenModel --> S3Tok
```

**ChatterboxTTS Component Architecture:** The `ChatterboxTTS` class orchestrates four core models (`T3`, `S3Gen`, `VoiceEncoder`, `EnTokenizer`) and manages conditioning through the `Conditionals` dataclass. All generated audio is watermarked via `PerthImplicitWatermarker`.

**Sources:** [src/chatterbox/tts.py:106-127](), [src/chatterbox/tts.py:64-104](), [src/chatterbox/tts.py:11-16]()

---

## ChatterboxTTS Class API

### Class Definition

The `ChatterboxTTS` class is defined at [src/chatterbox/tts.py:106-273]() and serves as the primary interface for the original model variant.

```python
class ChatterboxTTS:
    ENC_COND_LEN = 6 * S3_SR      # 6 seconds at 16kHz for T3 conditioning
    DEC_COND_LEN = 10 * S3GEN_SR   # 10 seconds at 24kHz for S3Gen conditioning
```

### Initialization Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `t3` | `T3` | Text-to-speech-token transformer model |
| `s3gen` | `S3Gen` | Speech-token-to-audio synthesis model |
| `ve` | `VoiceEncoder` | Speaker embedding extractor |
| `tokenizer` | `EnTokenizer` | English text tokenizer |
| `device` | `str` | Device placement: `"cuda"`, `"cpu"`, or `"mps"` |
| `conds` | `Conditionals` | Optional pre-computed conditionals |

**Sources:** [src/chatterbox/tts.py:110-126]()

### Loading Methods

#### `from_pretrained(device)`

Downloads and loads the model from Hugging Face Hub repository `ResembleAI/chatterbox`.

**Implementation:** [src/chatterbox/tts.py:168-180]()

#### `from_local(ckpt_dir, device)`

Loads model from a local checkpoint directory. It specifically loads `ve.safetensors`, `t3_cfg.safetensors`, `s3gen.safetensors`, and `tokenizer.json`.

**Implementation:** [src/chatterbox/tts.py:129-165]()

---

## Key Features: CFG and Exaggeration

### CFG Weight (Classifier-Free Guidance)

The `cfg_weight` parameter controls the strength of conditioning guidance during T3 inference, affecting pacing and adherence to the reference voice.

**Implementation:** CFG is implemented by duplicating the text tokens batch [src/chatterbox/tts.py:237-238]() and passing `cfg_weight` to `T3.inference()`.

**Sources:** [src/chatterbox/tts.py:237-238](), [src/chatterbox/tts.py:246-255]()

### Exaggeration

The `exaggeration` parameter controls prosodic intensity and expressiveness by scaling the `emotion_adv` conditioning signal passed to T3.

**Implementation:** The exaggeration value is stored in `T3Cond.emotion_adv` as a tensor [src/chatterbox/tts.py:204]() and can be updated dynamically during generation if a new `audio_prompt_path` is provided [src/chatterbox/tts.py:219-222]().

**Sources:** [src/chatterbox/tts.py:182-206](), [src/chatterbox/tts.py:219-222]()

---

## Inference Pipeline

```mermaid
flowchart TB
    subgraph "Input Processing"
        Input["User Input:<br/>text, audio_prompt_path<br/>exaggeration, cfg_weight"]
        PrepConds["prepare_conditionals()<br/>(tts.py:182)"]
        TextNorm["punc_norm()<br/>(tts.py:22)"]
    end
    
    subgraph "Conditionals Preparation"
        VEEmbed["VoiceEncoder.embeds_from_wavs()<br/>(voice_encoder.py)"]
        S3TokenizeRef["S3Tokenizer.forward()<br/>(s3tokenizer.py)"]
        S3GenEmbed["S3Gen.embed_ref()<br/>(s3gen.py)"]
        CondsCreate["Create Conditionals dataclass<br/>(tts.py:64)"]
    end
    
    subgraph "T3 Stage"
        T3Inf["T3.inference()<br/>(t3.py)"]
        T3Out["Output:<br/>speech_tokens"]
    end
    
    subgraph "S3Gen Stage"
        DropInvalid["drop_invalid_tokens()<br/>(s3tokenizer.py)"]
        S3GenInf["S3Gen.inference()<br/>(s3gen.py)"]
        WavOut["Waveform (24kHz)"]
    end
    
    subgraph "Post-Processing"
        Watermark["PerthImplicitWatermarker<br/>.apply_watermark()"]
    end
    
    Input --> PrepConds
    Input --> TextNorm
    
    PrepConds --> VEEmbed
    PrepConds --> S3TokenizeRef
    PrepConds --> S3GenEmbed
    VEEmbed --> CondsCreate
    S3TokenizeRef --> CondsCreate
    S3GenEmbed --> CondsCreate
    
    TextNorm --> T3Inf
    CondsCreate --> T3Inf
    T3Inf --> T3Out
    
    T3Out --> DropInvalid
    DropInvalid --> S3GenInf
    CondsCreate --> S3GenInf
    S3GenInf --> WavOut
    
    WavOut --> Watermark
```

**ChatterboxTTS Generation Pipeline:** Complete data flow from text and reference audio through conditioning preparation, T3 speech token generation, S3Gen synthesis, and watermarking.

**Sources:** [src/chatterbox/tts.py:208-272](), [src/chatterbox/tts.py:182-206](), [src/chatterbox/tts.py:22-61]()

---

## Conditionals Preparation

The `Conditionals` dataclass [src/chatterbox/tts.py:64-104]() encapsulates all conditioning information required by T3 and S3Gen models.

### Preparation Process

The `prepare_conditionals()` method [src/chatterbox/tts.py:182-206]() performs the following steps:

1. **Load Reference Audio**: Uses `librosa.load()` to load audio at 24kHz [src/chatterbox/tts.py:184]().
2. **Resampling**: Resamples to 16kHz for `VoiceEncoder` and `S3Tokenizer` [src/chatterbox/tts.py:186]().
3. **Truncation**: 
   - T3 conditioning: 6 seconds (`ENC_COND_LEN`) [src/chatterbox/tts.py:194]().
   - S3Gen conditioning: 10 seconds (`DEC_COND_LEN`) [src/chatterbox/tts.py:188]().
4. **Extract Embeddings**:
   - `VoiceEncoder.embeds_from_wavs()` [src/chatterbox/tts.py:198]().
   - `S3Tokenizer.forward()` for T3 prompt tokens [src/chatterbox/tts.py:194]().
   - `S3Gen.embed_ref()` for synthesis features [src/chatterbox/tts.py:189]().
5. **Assemble**: Creates `T3Cond` with `emotion_adv` scaled by `exaggeration` [src/chatterbox/tts.py:201-205]().

**Sources:** [src/chatterbox/tts.py:182-206](), [src/chatterbox/tts.py:107-108]()

---

## Text Processing

### Punctuation Normalization

The `punc_norm()` function [src/chatterbox/tts.py:22-61]() preprocesses input text before tokenization. It replaces sequences like `...` with `, `, handles smart quotes, and ensures the text ends with a valid sentence terminator.

**Sources:** [src/chatterbox/tts.py:22-61]()

---

## Generation Parameters

The `generate()` method [src/chatterbox/tts.py:208-272]() exposes fine-grained control over the synthesis process.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `text` | `str` | Required | Text to synthesize |
| `audio_prompt_path` | `str` | `None` | Path to reference audio |
| `exaggeration` | `float` | `0.5` | Prosodic intensity scalar |
| `cfg_weight` | `float` | `0.5` | CFG strength for pacing |
| `temperature` | `float` | `0.8` | Sampling temperature |
| `repetition_penalty` | `float` | `1.2` | Penalizes token repetition |
| `min_p` | `float` | `0.05` | Min-p sampling threshold |

**Sources:** [src/chatterbox/tts.py:208-272](), [gradio_tts_app.py:24-41]()

---

## Gradio Web Interface

The `gradio_tts_app.py` script [gradio_tts_app.py:1-94]() provides an interactive web interface for ChatterboxTTS.

### Interface Logic

The app uses `gr.State` to load the model once per session [gradio_tts_app.py:45](). It exposes sliders for `exaggeration`, `cfg_weight`, and sampling parameters like `min_p` and `top_p` [gradio_tts_app.py:55-63]().

**Sources:** [gradio_tts_app.py:44-93]()

---

## Watermarking

All ChatterboxTTS outputs include neural watermarks via the `perth` library [src/chatterbox/tts.py:126](). Watermarking occurs after S3Gen synthesis [src/chatterbox/tts.py:271]():

```python
wav = self.watermarker.apply_watermark(wav, sample_rate=self.sr)
```

**Sources:** [src/chatterbox/tts.py:126](), [src/chatterbox/tts.py:271]()

---

# Page: ChatterboxVC (Voice Conversion)

# ChatterboxVC (Voice Conversion)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example_vc.py](example_vc.py)
- [gradio_vc_app.py](gradio_vc_app.py)
- [src/chatterbox/models/s3gen/__init__.py](src/chatterbox/models/s3gen/__init__.py)
- [src/chatterbox/vc.py](src/chatterbox/vc.py)

</details>



The `ChatterboxVC` model provides a voice conversion (VC) capability within the Chatterbox ecosystem. Unlike the Text-to-Speech (TTS) variants which synthesize speech from text tokens via the `T3` model, `ChatterboxVC` operates directly on existing audio. It extracts linguistic and acoustic content from a source audio file and re-synthesizes it using the characteristics of a target voice.

### Architectural Overview

`ChatterboxVC` leverages the `S3Gen` architecture as its backbone. While the TTS pipeline uses a transformer (`T3`) to predict speech tokens from text, the VC pipeline bypasses text entirely by using an `S3Tokenizer` to extract speech tokens directly from source audio. These tokens are then passed to the `S3Gen` decoder to generate the final waveform in the target voice.

**Voice Conversion Workflow**

```mermaid
graph TD
    subgraph "Source Audio Processing"
        A["Source Audio (.wav)"] --> B["librosa.load (S3_SR)"]
        B --> C["S3Tokenizer"]
        C --> D["Speech Tokens"]
    end

    subgraph "Target Voice Conditioning"
        E["Target Audio (.wav)"] --> F["librosa.load (S3GEN_SR)"]
        F --> G["s3gen.embed_ref"]
        G --> H["ref_dict (Conditioning)"]
    end

    subgraph "Synthesis"
        D --> I["S3Gen.inference"]
        H --> I
        I --> J["Raw Waveform"]
        J --> K["PerthImplicitWatermarker"]
        K --> L["Output Audio"]
    end
```
**Sources:** `[src/chatterbox/vc.py:83-104]()`, `[src/chatterbox/vc.py:16-29]()`

### Key Components and API

The `ChatterboxVC` class encapsulates the loading and inference logic for the voice conversion task.

#### Class Constants
- `ENC_COND_LEN`: Set to 6 seconds of audio at the `S3_SR` sample rate `[src/chatterbox/vc.py:17-17]()`.
- `DEC_COND_LEN`: Set to 10 seconds of audio at the `S3GEN_SR` sample rate `[src/chatterbox/vc.py:18-18]()`.

#### Model Initialization
The model can be initialized from local checkpoints or via the HuggingFace Hub:
- `from_pretrained(device)`: Downloads `s3gen.safetensors` and `conds.pt` from the `ResembleAI/chatterbox` repository `[src/chatterbox/vc.py:62-74]()`.
- `from_local(ckpt_dir, device)`: Loads the `S3Gen` state dictionary and optional default voice conditionals (`conds.pt`) from a local directory `[src/chatterbox/vc.py:39-59]()`.

#### `set_target_voice(wav_fpath)`
This method prepares the target speaker embedding. It loads the reference audio, truncates it to the `DEC_COND_LEN`, and uses `s3gen.embed_ref` to generate a `ref_dict` containing the speaker's acoustic features `[src/chatterbox/vc.py:76-81]()`.

#### `generate(audio, target_voice_path=None)`
The primary entry point for conversion.
1. **Conditioning**: If a `target_voice_path` is provided, it updates the internal `ref_dict`. Otherwise, it uses the existing target voice `[src/chatterbox/vc.py:88-91]()`.
2. **Tokenization**: The source audio is loaded at 16kHz (`S3_SR`) and passed through `self.s3gen.tokenizer` to produce discrete speech tokens `[src/chatterbox/vc.py:94-97]()`.
3. **Inference**: These tokens, along with the `ref_dict`, are passed to `s3gen.inference` to reconstruct the speech in the target voice `[src/chatterbox/vc.py:98-101]()`.
4. **Watermarking**: An implicit watermark is applied via `perth.PerthImplicitWatermarker` before returning the tensor `[src/chatterbox/vc.py:103-104]()`.

### System Entity Mapping

The following diagram maps the high-level voice conversion concepts to specific classes and functions within the codebase.

**Code Entity Mapping**

```mermaid
graph LR
    subgraph "chatterbox.vc.ChatterboxVC"
        VC_GEN["generate()"]
        VC_SET["set_target_voice()"]
    end

    subgraph "chatterbox.models.s3gen.S3Gen"
        S3_TOK["tokenizer"]
        S3_INF["inference()"]
        S3_EMB["embed_ref()"]
    end

    subgraph "External Dependencies"
        LIB["librosa"]
        HUG["huggingface_hub"]
        PER["perth.PerthImplicitWatermarker"]
    end

    VC_SET -->|uses| S3_EMB
    VC_GEN -->|calls| S3_TOK
    VC_GEN -->|calls| S3_INF
    VC_GEN -->|calls| PER
    VC_SET -->|uses| LIB
```
**Sources:** `[src/chatterbox/vc.py:16-104]()`, `[src/chatterbox/models/s3gen/__init__.py:1-2]()`

### Comparison: VC vs. TTS

While both pipelines share the `S3Gen` decoder, their inputs and data flows differ significantly:

| Feature | ChatterboxTTS (3.1-3.3) | ChatterboxVC (3.4) |
| :--- | :--- | :--- |
| **Input Type** | Text (String) | Audio (WAV/MP3) |
| **Primary Model** | `T3` (Token-to-Token) | `S3Tokenizer` |
| **Intermediate Rep.** | Predicted Speech Tokens | Extracted Speech Tokens |
| **Conditioning** | Speaker Embeddings + Text | Speaker Embeddings (`ref_dict`) |
| **Output** | Waveform in Target Voice | Waveform in Target Voice |

**Sources:** `[src/chatterbox/vc.py:97-101]()`, `[example_vc.py:19-24]()`

### Implementation Example

The model is designed for ease of use, requiring only a few lines to perform zero-shot voice conversion.

```python
from chatterbox.vc import ChatterboxVC
import torchaudio as ta

# Load model
model = ChatterboxVC.from_pretrained("cuda")

# Convert audio
wav = model.generate(
    audio="source_speech.wav",
    target_voice_path="target_speaker_reference.wav"
)

# Save result
ta.save("converted.wav", wav, model.sr)
```
**Sources:** `[example_vc.py:1-24]()`, `[gradio_vc_app.py:9-14]()`

---

# Page: T3 Model Architecture

# T3 Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chatterbox/models/t3/modules/t3_config.py](src/chatterbox/models/t3/modules/t3_config.py)
- [src/chatterbox/models/t3/t3.py](src/chatterbox/models/t3/t3.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the T3 (Token-to-Token) model, which is the core component responsible for converting text tokens into speech tokens in the Chatterbox TTS system. T3 takes normalized text tokens and conditioning information (speaker embeddings, reference speech tokens) as input and generates a sequence of discrete speech tokens that represent the target utterance.

For detailed information about specific aspects of T3:
- Component-level architecture and forward pass logic: see [T3 Model Overview and Components](#4.1)
- Configuration parameters and hyperparameters: see [T3 Configuration and Hyperparameters](#4.2)
- Inference algorithms and generation strategies: see [T3 Inference and Generation](#4.3)
- Text tokenization and preprocessing: see [Text Processing and Tokenization](#6)
- The downstream S3Gen model that converts speech tokens to audio: see [S3Gen Model Architecture](#5)

**Sources:** [src/chatterbox/models/t3/t3.py:1-49]() , [src/chatterbox/models/t3/modules/t3_config.py:1-42]()

---

## Overview

The T3 model is an autoregressive language model that operates in two discrete token spaces: text tokens and speech tokens. Unlike end-to-end TTS models that directly produce audio, T3 generates an intermediate speech token representation that is subsequently converted to audio waveforms by the S3Gen model.

### Key Characteristics

| Property | Value |
|----------|-------|
| Model Type | Autoregressive Transformer |
| Backbone Architecture | LLaMA or GPT-2 |
| Primary Task | Text Token Sequence → Speech Token Sequence |
| Model Size | 350M - 520M parameters (depending on backbone) |
| Context Window | Text: 2048 tokens, Speech: 4096 tokens |
| Speech Token Rate | 25 Hz (25 tokens per second) |

The T3 model uses pre-trained transformer architectures (LLaMA or GPT-2) as backbones and extends them with:
1. Custom embedding layers for text and speech tokens.
2. A conditioning encoder (`T3CondEnc`) that processes speaker embeddings and reference speech.
3. Separate logit projection heads for text and speech tokens.
4. Position embeddings (learned or relative, depending on backbone).

**Sources:** [src/chatterbox/models/t3/t3.py:40-88]() , [src/chatterbox/models/t3/modules/t3_config.py:4-41]()

---

## T3 Architecture Components

The following diagram illustrates the main components of the T3 model and how they interact during the forward pass:

```mermaid
graph TB
    subgraph Input["Input Data"]
        TextTok["text_tokens<br/>(B, len_text)"]
        SpeechTok["speech_tokens<br/>(B, len_speech)"]
        CondData["T3Cond<br/>speaker_emb<br/>speech_tokens<br/>emotion_adv"]
    end
    
    subgraph Embeddings["Embedding Layers"]
        TextEmb["text_emb<br/>nn.Embedding<br/>(704/2454, dim)"]
        SpeechEmb["speech_emb<br/>nn.Embedding<br/>(8194, dim)"]
        TextPosEmb["text_pos_emb<br/>LearnedPositionEmbeddings"]
        SpeechPosEmb["speech_pos_emb<br/>LearnedPositionEmbeddings"]
    end
    
    subgraph Conditioning["Conditioning Module"]
        CondEnc["T3CondEnc<br/>Processes speaker/reference"]
    end
    
    subgraph Backbone["Transformer Backbone"]
        Tfmr["tfmr<br/>LlamaModel or GPT2Model<br/>(dim=hidden_size)"]
    end
    
    subgraph Projection["Logit Projection Heads"]
        TextHead["text_head<br/>Linear(dim, 704/2454)"]
        SpeechHead["speech_head<br/>Linear(dim, 8194)"]
    end
    
    subgraph Output["Output"]
        TextLogits["text_logits<br/>(B, len_text, vocab_text)"]
        SpeechLogits["speech_logits<br/>(B, len_speech, vocab_speech)"]
    end
    
    TextTok --> TextEmb
    SpeechTok --> SpeechEmb
    CondData --> CondEnc
    
    TextEmb --> TextPosEmb
    SpeechTok --> SpeechEmb
    
    TextPosEmb --> Concat["Concatenate<br/>cond + text + speech"]
    SpeechEmb --> SpeechPosEmb
    SpeechPosEmb --> Concat
    CondEnc --> Concat
    
    Concat --> Tfmr
    
    Tfmr --> Split["Split hidden states<br/>by segment"]
    
    Split --> TextHead
    Split --> SpeechHead
    
    TextHead --> TextLogits
    SpeechHead --> SpeechLogits
```

**Sources:** [src/chatterbox/models/t3/t3.py:50-88]() , [src/chatterbox/models/t3/t3.py:103-131]() , [src/chatterbox/models/t3/t3.py:133-188]()

---

## Token Vocabulary and Special Tokens

T3 operates with two distinct vocabularies for text and speech tokens. The vocabulary sizes differ between English-only and multilingual configurations.

### Vocabulary Sizes

| Model Configuration | Text Vocabulary | Speech Vocabulary |
|---------------------|-----------------|-------------------|
| English-only | 704 | 8194 |
| Multilingual | 2454 | 8194 |

### Special Tokens

The model uses special tokens to mark sequence boundaries:

| Token Type | Token ID | Purpose |
|------------|----------|---------|
| `start_text_token` | 255 | Marks the beginning of text sequence |
| `stop_text_token` | 0 | Marks the end of text sequence |
| `start_speech_token` | 6561 | Marks the beginning of speech sequence |
| `stop_speech_token` | 6562 | Marks the end of speech sequence (EOS) |

The text sequence is always enclosed with BOT (Beginning-of-Text) and EOT (End-of-Text) tokens. During inference, the model autoregressively generates speech tokens starting from `start_speech_token` and stops when it produces `stop_speech_token`.

**Sources:** [src/chatterbox/models/t3/modules/t3_config.py:5-14]() , [src/chatterbox/models/t3/t3.py:34-37]()

---

## Forward Pass Data Flow

The following diagram illustrates how data flows through the T3 model during a forward pass:

```mermaid
flowchart LR
    subgraph Inputs
        Text["text_tokens<br/>(B, T_text)"]
        Speech["speech_tokens<br/>(B, T_speech)"]
        Cond["T3Cond<br/>conditioning data"]
    end
    
    subgraph PrepareEmbeds["prepare_input_embeds()"]
        PrepCond["prepare_conditioning()<br/>→ cond_emb (B, L_cond, dim)"]
        EmbedText["text_emb()<br/>→ text_emb (B, T_text, dim)"]
        EmbedSpeech["speech_emb()<br/>→ speech_emb (B, T_speech, dim)"]
        AddPos["Add position embeddings<br/>(if learned)"]
        ConcatAll["Concatenate along sequence:<br/>[cond | text | speech]"]
    end
    
    subgraph Transformer["Transformer Backbone"]
        TfmrFwd["tfmr.forward()<br/>inputs_embeds → hidden_states<br/>(B, L_cond+T_text+T_speech, dim)"]
    end
    
    subgraph PostProcess["Post-Processing"]
        SpliceText["Splice text segment<br/>from hidden_states"]
        SpliceSpeech["Splice speech segment<br/>from hidden_states"]
        ProjText["text_head()<br/>→ text_logits"]
        ProjSpeech["speech_head()<br/>→ speech_logits"]
    end
    
    subgraph Outputs
        OutText["text_logits<br/>(B, T_text, V_text)"]
        OutSpeech["speech_logits<br/>(B, T_speech, V_speech)"]
    end
    
    Text --> PrepCond
    Speech --> PrepCond
    Cond --> PrepCond
    
    PrepCond --> EmbedText
    EmbedText --> EmbedSpeech
    EmbedSpeech --> AddPos
    AddPos --> ConcatAll
    
    ConcatAll --> TfmrFwd
    
    TfmrFwd --> SpliceText
    TfmrFwd --> SpliceSpeech
    
    SpliceText --> ProjText
    SpliceSpeech --> ProjSpeech
    
    ProjText --> OutText
    ProjSpeech --> OutSpeech
```

The key insight is that T3 processes conditioning, text, and speech tokens as a single concatenated sequence through the transformer. The model then splits the output hidden states back into text and speech segments based on sequence lengths before projecting to vocabulary logits.

**Sources:** [src/chatterbox/models/t3/t3.py:103-131]() , [src/chatterbox/models/t3/t3.py:133-188]()

---

## Transformer Backbone Selection

The T3 model supports two transformer architectures as backbones, selected via the `llama_config_name` parameter:

```mermaid
graph LR
    subgraph T3Model["T3 Model"]
        ConfigName["llama_config_name<br/>e.g. 'Llama_520M'"]
    end
    
    subgraph Selection["Backbone Selection"]
        CheckType{"model_type?"}
    end
    
    subgraph Llama["LLaMA Path"]
        LlamaCfg["LlamaConfig"]
        LlamaModel["LlamaModel<br/>Rotary Position Embeddings"]
    end
    
    subgraph GPT2["GPT-2 Path"]
        GPT2Cfg["GPT2Config"]
        GPT2Model["GPT2Model<br/>Absolute Position Embeddings"]
    end
    
    ConfigName --> CheckType
    CheckType -->|"gpt2"| GPT2Cfg
    CheckType -->|"llama"| LlamaCfg
    
    GPT2Cfg --> GPT2Model
    LlamaCfg --> LlamaModel
    
    GPT2Model --> BackboneOut["self.tfmr"]
    LlamaModel --> BackboneOut
```

### Backbone Differences

| Aspect | LLaMA | GPT-2 |
|--------|-------|-------|
| Position Encoding | RoPE (Rotary) | Absolute |
| Custom Position Embeddings | Added on top of RoPE | Replaces default |
| Speech Head Bias | `bias=False` | `bias=True` |
| CFG Zero Conditioning | Applied manually | Not applied |

The choice of backbone affects how position embeddings are handled. LLaMA uses relative position embeddings (RoPE) built into the attention mechanism, so custom learned position embeddings are added on top. GPT-2 uses absolute position embeddings that are replaced entirely by the custom `LearnedPositionEmbeddings`.

**Sources:** [src/chatterbox/models/t3/t3.py:56-86]()

---

## Model Configurations: English vs Multilingual

The T3 model supports two primary configurations optimized for different use cases:

### Configuration Comparison

| Parameter | English-only | Multilingual |
|-----------|--------------|--------------|
| Text Vocabulary Size | 704 | 2454 |
| Speech Vocabulary Size | 8194 | 8194 |
| Max Text Tokens | 2048 | 2048 |
| Max Speech Tokens | 4096 | 4096 |
| Tokenizer | `EnTokenizer` | `MTLTokenizer` |
| Alignment Analysis | Disabled | `AlignmentStreamAnalyzer` |

### Configuration Detection

The configuration automatically detects whether it is multilingual based on vocabulary size:

```python
@property
def is_multilingual(self):
    return self.text_tokens_dict_size == 2454
```

During inference, multilingual models enable the `AlignmentStreamAnalyzer` to perform cross-attention analysis between generated speech tokens and input text tokens. This helps prevent common multilingual generation issues like token repetition and misalignment.

### Creating Configurations

Two factory methods create the appropriate configuration:

- `T3Config.english_only()` - Creates configuration with 704 text tokens.
- `T3Config.multilingual()` - Creates configuration with 2454 text tokens.

**Sources:** [src/chatterbox/models/t3/modules/t3_config.py:29-41]() , [src/chatterbox/models/t3/t3.py:279-288]()

---

## Conditioning Encoder

The `T3CondEnc` module processes all conditioning information before it is fed to the transformer backbone. Conditioning provides speaker identity and reference speech context.

### Conditioning Data Structure

The `T3Cond` dataclass contains:

| Field | Type | Purpose |
|-------|------|---------|
| `speaker_emb` | Tensor (B, 256) | Speaker embedding from VoiceEncoder |
| `cond_prompt_speech_tokens` | Tensor (B, L) | Reference speech tokens (16kHz, 25Hz) |
| `emotion_adv` | Tensor (B, 8) | Emotion adversarial features (optional) |

### Conditioning Flow

```mermaid
flowchart TB
    subgraph CondInput["T3Cond Input"]
        SpeakerEmb["speaker_emb<br/>(B, 256)"]
        RefTokens["cond_prompt_speech_tokens<br/>(B, prompt_len)"]
        Emotion["emotion_adv<br/>(B, 8)"]
    end
    
    subgraph PrepCond["prepare_conditioning()"]
        EmbedRef["Embed reference tokens<br/>speech_emb()"]
        AddPosRef["Add position embeddings<br/>(if Llama)"]
        PassToEnc["Pass to T3CondEnc"]
    end
    
    subgraph CondEnc["T3CondEnc"]
        Process["Process speaker_emb<br/>Combine with ref tokens<br/>Apply resampler (optional)"]
    end
    
    subgraph Output["Output"]
        CondEmb["cond_emb<br/>(B, len_cond, dim)"]
    end
    
    SpeakerEmb --> PassToEnc
    RefTokens --> EmbedRef
    Emotion --> PassToEnc
    
    EmbedRef --> AddPosRef
    AddPosRef --> PassToEnc
    
    PassToEnc --> Process
    Process --> CondEmb
```

The conditioning encoder outputs a fixed-length embedding sequence that is prepended to the text and speech token embeddings before being fed to the transformer.

**Sources:** [src/chatterbox/models/t3/t3.py:93-101]() , [src/chatterbox/models/t3/modules/t3_config.py:20-23]()

---

## Inference Overview

The T3 model provides two inference methods for different use cases:

### Inference Method Comparison

| Method | Use Case | CFG Support | Alignment Analysis | Speed Optimization |
|--------|----------|-------------|--------------------|--------------------|
| `inference()` | Standard generation, multilingual | Yes (0.5) | Yes (multilingual only) | KV caching |
| `inference_turbo()` | Low-latency, English-only | No | No | Minimal overhead |

### Standard Inference (`inference()`)

The standard inference method implements:
- Classifier-Free Guidance (CFG) with configurable weight.
- `AlignmentStreamAnalyzer` for multilingual models to prevent misalignment.
- Custom sampling with temperature, top-p, min-p, and repetition penalty.
- KV cache for efficient autoregressive generation.

This method is used by `ChatterboxTTS` and `ChatterboxMultilingualTTS`.

### Turbo Inference (`inference_turbo()`)

The turbo inference method provides:
- Simplified generation without CFG overhead.
- Direct transformer forward passes without HuggingFace backend wrapper.
- Optimized for single-speaker, English-only scenarios.

This method is used by `ChatterboxTurboTTS`.

For detailed documentation of inference algorithms and generation strategies, see [T3 Inference and Generation](#4.3).

**Sources:** [src/chatterbox/models/t3/t3.py:226-412]() , [src/chatterbox/models/t3/t3.py:414-490]()

---

## Key Classes and File Structure

The T3 implementation is organized across multiple files:

| Class/Module | File Path | Purpose |
|--------------|-----------|---------|
| `T3` | [src/chatterbox/models/t3/t3.py:40-491]() | Main model implementation |
| `T3Config` | [src/chatterbox/models/t3/modules/t3_config.py:4-42]() | Configuration dataclass |
| `T3CondEnc` | [src/chatterbox/models/t3/t3.py:23]() | Conditioning encoder module |
| `T3Cond` | [src/chatterbox/models/t3/t3.py:23]() | Conditioning data structure |
| `LearnedPositionEmbeddings` | [src/chatterbox/models/t3/t3.py:21]() | Custom position embeddings |
| `T3HuggingfaceBackend` | [src/chatterbox/models/t3/t3.py:26]() | HF-compatible inference wrapper |
| `AlignmentStreamAnalyzer` | [src/chatterbox/models/t3/t3.py:27]() | Multilingual alignment analysis |

### Core Method Summary

| Method | Purpose |
|--------|---------|
| `forward()` | Training forward pass, computes logits for all positions. |
| `loss()` | Computes cross-entropy loss for training. |
| `inference()` | Standard autoregressive generation with CFG. |
| `inference_turbo()` | Optimized generation for low latency. |
| `prepare_conditioning()` | Processes T3Cond into conditioning embeddings. |
| `prepare_input_embeds()` | Creates concatenated input embeddings. |

**Sources:** [src/chatterbox/models/t3/t3.py:1-491]() , [src/chatterbox/models/t3/modules/t3_config.py:1-42]()

---

# Page: T3 Model Overview and Components

# T3 Model Overview and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chatterbox/models/t3/__init__.py](src/chatterbox/models/t3/__init__.py)
- [src/chatterbox/models/t3/modules/cond_enc.py](src/chatterbox/models/t3/modules/cond_enc.py)
- [src/chatterbox/models/t3/modules/learned_pos_emb.py](src/chatterbox/models/t3/modules/learned_pos_emb.py)
- [src/chatterbox/models/t3/modules/perceiver.py](src/chatterbox/models/t3/modules/perceiver.py)
- [src/chatterbox/models/t3/t3.py](src/chatterbox/models/t3/t3.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the T3 (Token-to-Token) model architecture and its core components. The T3 model is the first stage in the Chatterbox TTS pipeline, responsible for converting text tokens into speech tokens using a transformer-based architecture with conditioning.

For information about T3 configuration and hyperparameters, see [4.2](). For details on T3 inference methods and generation strategies, see [4.3](). For the downstream model that converts speech tokens to audio waveforms, see [5]().

**Sources:** [src/chatterbox/models/t3/t3.py:1-491](), [src/chatterbox/tts.py:1-273]()

## T3 Architecture Overview

The T3 model is a conditional autoregressive transformer that generates speech tokens conditioned on text tokens and speaker characteristics. It uses pre-trained transformer backbones (Llama or GPT-2) as its core architecture and extends them with custom conditioning, embedding, and projection layers.

**Key Design Principles:**
- Text and speech tokens flow through the same transformer backbone sequentially.
- Conditioning information (speaker embeddings, prompt tokens, emotion) is prepended to the input sequence.
- Custom embedding layers handle text and speech tokens separately.
- Relative positional encoding is assumed, though learned absolute position embeddings are supported via `LearnedPositionEmbeddings` [src/chatterbox/models/t3/modules/learned_pos_emb.py:7-13]().
- Output projection heads convert hidden states back to text and speech token logits.

### T3 Model Architecture Diagram

```mermaid
graph TB
    subgraph Inputs["Input Stage"]
        TextTok["text_tokens<br/>(B, len_text)"]
        SpeechTok["speech_tokens<br/>(B, len_speech)"]
        T3CondIn["t3_cond: T3Cond<br/>speaker_emb<br/>cond_prompt_speech_tokens<br/>emotion_adv"]
    end
    
    subgraph ConditioningModule["Conditioning Module"]
        T3CondEnc["T3CondEnc<br/>prepare_conditioning()"]
        CondEmb["cond_emb<br/>(B, len_cond, dim)"]
    end
    
    subgraph EmbeddingLayers["Embedding Layers"]
        TextEmb["text_emb: nn.Embedding<br/>(text_tokens_dict_size, dim)"]
        SpeechEmb["speech_emb: nn.Embedding<br/>(speech_tokens_dict_size, dim)"]
        TextPosEmb["text_pos_emb<br/>LearnedPositionEmbeddings"]
        SpeechPosEmb["speech_pos_emb<br/>LearnedPositionEmbeddings"]
    end
    
    subgraph TransformerCore["Transformer Backbone"]
        TfmrSelect{{"llama_config_name"}}
        LlamaModel["LlamaModel<br/>(self.tfmr)"]
        GPT2Model["GPT2Model<br/>(self.tfmr)"]
        HiddenStates["hidden_states<br/>(B, seq, dim)"]
    end
    
    subgraph ProjectionHeads["Projection Heads"]
        TextHead["text_head: nn.Linear<br/>(dim → text_tokens_dict_size)"]
        SpeechHead["speech_head: nn.Linear<br/>(dim → speech_tokens_dict_size)"]
    end
    
    subgraph Outputs["Output Stage"]
        TextLogits["text_logits<br/>(B, len_text, text_vocab)"]
        SpeechLogits["speech_logits<br/>(B, len_speech, speech_vocab)"]
    end
    
    T3CondIn --> T3CondEnc
    T3CondEnc --> CondEmb
    
    TextTok --> TextEmb
    SpeechTok --> SpeechEmb
    TextEmb --> TextPosEmb
    SpeechTok --> SpeechPosEmb
    
    CondEmb --> Concat["torch.cat<br/>(cond, text, speech)"]
    TextPosEmb --> Concat
    SpeechPosEmb --> Concat
    
    Concat --> TfmrSelect
    TfmrSelect -->|"is_gpt=False"| LlamaModel
    TfmrSelect -->|"is_gpt=True"| GPT2Model
    LlamaModel --> HiddenStates
    GPT2Model --> HiddenStates
    
    HiddenStates --> Splice["Splice text/speech<br/>hidden states"]
    Splice --> TextHead
    Splice --> SpeechHead
    
    TextHead --> TextLogits
    SpeechHead --> SpeechLogits
```

**Sources:** [src/chatterbox/models/t3/t3.py:40-88](), [src/chatterbox/models/t3/t3.py:103-131](), [src/chatterbox/models/t3/t3.py:133-188]()

## Core Components

### T3 Class

The `T3` class is defined in [src/chatterbox/models/t3/t3.py:40-491]() and inherits from `nn.Module`. It encapsulates all components needed for text-to-speech token generation.

**Class Definition:**

| Component | Type | Purpose |
|-----------|------|---------|
| `hp` | `T3Config` | Hyperparameters and configuration |
| `tfmr` | `LlamaModel` or `GPT2Model` | Transformer backbone |
| `cfg` | `LlamaConfig` or `GPT2Config` | Transformer configuration |
| `cond_enc` | `T3CondEnc` | Conditioning encoder |
| `text_emb` | `nn.Embedding` | Text token embeddings |
| `speech_emb` | `nn.Embedding` | Speech token embeddings |
| `text_pos_emb` | `LearnedPositionEmbeddings` | Optional text position embeddings |
| `speech_pos_emb` | `LearnedPositionEmbeddings` | Optional speech position embeddings |
| `text_head` | `nn.Linear` | Text logit projection |
| `speech_head` | `nn.Linear` | Speech logit projection |

**Sources:** [src/chatterbox/models/t3/t3.py:50-88]()

### Transformer Backbone

The T3 model uses pre-trained transformer architectures as its backbone, selected via the `llama_config_name` hyperparameter from the `LLAMA_CONFIGS` dictionary.

**Backbone Initialization:**

```mermaid
graph LR
    Config["llama_config_name<br/>from T3Config"]
    LookupDict["LLAMA_CONFIGS<br/>dictionary"]
    ModelType{{"model_type"}}
    
    Config --> LookupDict
    LookupDict --> ConfigDict["config_dict"]
    ConfigDict --> ModelType
    
    ModelType -->|"'gpt2'"| GPT2["GPT2Config<br/>GPT2Model<br/>self.is_gpt=True"]
    ModelType -->|"other"| Llama["LlamaConfig<br/>LlamaModel<br/>self.is_gpt=False"]
    
    GPT2 --> TfmrAttr["self.tfmr"]
    Llama --> TfmrAttr
```

The `is_gpt` flag [src/chatterbox/models/t3/t3.py:57]() is used throughout the code to handle architecture-specific differences, particularly for conditional text embeddings during CFG [src/chatterbox/models/t3/t3.py:114-115]() and bias handling in the speech head [src/chatterbox/models/t3/t3.py:86]().

**Sources:** [src/chatterbox/models/t3/t3.py:56-66]()

### Conditioning Encoder (T3CondEnc)

The conditioning encoder processes speaker and emotion information before it's fed into the transformer. It's instantiated as `self.cond_enc` [src/chatterbox/models/t3/t3.py:70]() and takes `T3Cond` objects [src/chatterbox/models/t3/modules/cond_enc.py:12-39]() as input.

**Conditioning Components:**
- **Speaker Embedding**: Projected via `spkr_enc` (Linear) [src/chatterbox/models/t3/modules/cond_enc.py:50]().
- **Emotion Adversarial**: Optional projection via `emotion_adv_fc` [src/chatterbox/models/t3/modules/cond_enc.py:57]().
- **Perceiver Resampler**: Optional module to process prompt speech embeddings [src/chatterbox/models/t3/modules/cond_enc.py:61-62]().

**Conditioning Flow:**

```mermaid
graph TB
    T3CondInput["T3Cond dataclass<br/>speaker_emb: (B, 256)<br/>cond_prompt_speech_tokens: (B, plen)<br/>emotion_adv: (B, 1, 1)"]
    
    PrepareConditioning["T3.prepare_conditioning()<br/>Line 93-101"]
    
    EmbedTokens["Embed cond_prompt_speech_tokens<br/>using T3.speech_emb()"]
    AddPosEmb["Add T3.speech_pos_emb<br/>(if not GPT)"]
    
    T3CondEncCall["T3CondEnc.forward()<br/>src/chatterbox/models/t3/modules/cond_enc.py:64"]
    
    subgraph T3CondEncInternal["T3CondEnc Internal"]
        SpkrProj["spkr_enc(speaker_emb)"]
        PerceiverBlock["perceiver(prompt_emb)<br/>(Optional)"]
        EmoProj["emotion_adv_fc(emotion_adv)<br/>(Optional)"]
    end
    
    CondEmb["cond_embeds<br/>(B, len_cond, dim)"]
    
    T3CondInput --> PrepareConditioning
    PrepareConditioning --> EmbedTokens
    EmbedTokens --> AddPosEmb
    AddPosEmb --> T3CondEncCall
    T3CondEncCall --> SpkrProj
    T3CondEncCall --> PerceiverBlock
    T3CondEncCall --> EmoProj
    SpkrProj --> CondEmb
    PerceiverBlock --> CondEmb
    EmoProj --> CondEmb
```

**Sources:** [src/chatterbox/models/t3/t3.py:93-101](), [src/chatterbox/models/t3/modules/cond_enc.py:41-98]()

### Embedding Layers

T3 maintains separate embedding layers for text and speech tokens, allowing each modality to have its own learned representations.

**Embedding Architecture:**

| Layer | Initialization | Vocabulary Size | Embedding Dimension |
|-------|----------------|-----------------|---------------------|
| `text_emb` | `nn.Embedding(hp.text_tokens_dict_size, self.dim)` | 704 (English) / 2454 (Multilingual) | `self.cfg.hidden_size` |
| `speech_emb` | `nn.Embedding(hp.speech_tokens_dict_size, self.dim)` | 8194 | `self.cfg.hidden_size` |

Both embedding layers are initialized at [src/chatterbox/models/t3/t3.py:71-72](). The vocabulary sizes come from `T3Config`.

**Sources:** [src/chatterbox/models/t3/t3.py:71-72](), [src/chatterbox/models/t3/t3.py:113](), [src/chatterbox/models/t3/t3.py:117]()

### Position Embeddings

T3 optionally uses learned position embeddings via the `LearnedPositionEmbeddings` class [src/chatterbox/models/t3/modules/learned_pos_emb.py:7-13](). These are separate for text and speech tokens.

**Maximum Sequence Lengths:**
- Text: `hp.max_text_tokens + 2` (includes BOT/EOT tokens) [src/chatterbox/models/t3/t3.py:78]().
- Speech: `hp.max_speech_tokens + 2 + 2` (includes BOS/EOS and buffer) [src/chatterbox/models/t3/t3.py:81]().

When enabled, they are added to the token embeddings in `prepare_input_embeds` [src/chatterbox/models/t3/t3.py:119-120]():
```python
text_emb = text_emb + self.text_pos_emb(text_tokens)
speech_emb = speech_emb + self.speech_pos_emb(speech_tokens)
```

**Sources:** [src/chatterbox/models/t3/t3.py:75-82](), [src/chatterbox/models/t3/modules/learned_pos_emb.py:14-20]()

### Logit Projection Heads

The projection heads convert the transformer's hidden states back to vocabulary logits.

**Head Architecture:**

```mermaid
graph LR
    HiddenStates["hidden_states<br/>(B, seq, dim)"]
    
    Splice["Splice operation<br/>(T3.forward lines 171-176)"]
    
    TextLatents["text_latents<br/>(B, len_text, dim)"]
    SpeechLatents["speech_latents<br/>(B, len_speech, dim)"]
    
    TextHeadLayer["text_head: nn.Linear<br/>(dim, text_vocab)<br/>bias=False"]
    SpeechHeadLayer["speech_head: nn.Linear<br/>(dim, speech_vocab)<br/>bias=is_gpt"]
    
    TextLogits["text_logits<br/>(B, len_text, text_vocab)"]
    SpeechLogits["speech_logits<br/>(B, len_speech, speech_vocab)"]
    
    HiddenStates --> Splice
    Splice --> TextLatents
    Splice --> SpeechLatents
    
    TextLatents --> TextHeadLayer
    SpeechLatents --> SpeechHeadLayer
    
    TextHeadLayer --> TextLogits
    SpeechHeadLayer --> SpeechLogits
```

**Sources:** [src/chatterbox/models/t3/t3.py:85-86](), [src/chatterbox/models/t3/t3.py:164-180]()

## Forward Pass Flow

The `forward` method [src/chatterbox/models/t3/t3.py:133-188]() implements the training-time logic for the T3 model.

### Forward Pass Pipeline

```mermaid
graph TB
    Input["Input Tensors<br/>text_tokens, speech_tokens<br/>t3_cond"]
    
    Validate["Validate BOT/EOT tokens<br/>_ensure_BOT_EOT()"]
    
    PrepareEmbeds["T3.prepare_input_embeds()<br/>Lines 103-131"]
    
    subgraph PrepareEmbeds_Details["prepare_input_embeds Details"]
        PrepCond["prepare_conditioning()<br/>→ cond_emb"]
        EmbedText["text_emb(text_tokens)<br/>→ text_emb"]
        EmbedSpeech["speech_emb(speech_tokens)<br/>→ speech_emb"]
        AddPos["Add position embeddings<br/>(if enabled)"]
        ConcatAll["torch.stack / cat<br/>→ embeds"]
    end
    
    TfmrForward["self.tfmr.forward()<br/>inputs_embeds=embeds<br/>use_cache=(not training)"]
    
    ExtractHidden["Extract hidden_states<br/>from final layer"]
    
    Splice["Splice text/speech portions<br/>Using len_cond, token_lens"]
    
    ProjectHeads["Project to logits<br/>text_head & speech_head"]
    
    Return["Return AttrDict<br/>text_logits, speech_logits<br/>text_latents, speech_latents"]
    
    Input --> Validate
    Validate --> PrepareEmbeds
    
    PrepareEmbeds --> PrepCond
    PrepCond --> EmbedText
    EmbedText --> EmbedSpeech
    EmbedSpeech --> AddPos
    AddPos --> ConcatAll
    
    ConcatAll --> TfmrForward
    TfmrForward --> ExtractHidden
    ExtractHidden --> Splice
    Splice --> ProjectHeads
    ProjectHeads --> Return
```

**Sources:** [src/chatterbox/models/t3/t3.py:133-188](), [src/chatterbox/models/t3/t3.py:103-131]()

### Hidden State Splicing Logic

Because the transformer processes a single concatenated sequence, the output hidden states must be sliced to retrieve the text and speech components. This is performed using the conditioning length and the provided token lengths for each batch item [src/chatterbox/models/t3/t3.py:171-176]().

```python
for i in range(B):
    text_end = len_cond + ttl[i].item()
    speech_start = len_cond + text_tokens.size(1)
    speech_end = speech_start + stl[i].item()
    text_latents[i, :ttl[i]] = hidden_states[i, len_cond:text_end]
    speech_latents[i, :stl[i]] = hidden_states[i, speech_start:speech_end]
```

**Sources:** [src/chatterbox/models/t3/t3.py:171-176]()

## Code Entity Reference

### Key Modules and Classes

| Entity | File Path | Role |
|--------|-----------|------|
| `T3` | [src/chatterbox/models/t3/t3.py:40]() | Main model class containing the transformer and heads. |
| `T3Cond` | [src/chatterbox/models/t3/modules/cond_enc.py:12]() | Data container for speaker, prompt, and emotion data. |
| `T3CondEnc` | [src/chatterbox/models/t3/modules/cond_enc.py:41]() | Projects conditioning data into the transformer embedding space. |
| `LearnedPositionEmbeddings` | [src/chatterbox/models/t3/modules/learned_pos_emb.py:7]() | Custom learned position embeddings for text/speech tokens. |
| `Perceiver` | [src/chatterbox/models/t3/modules/perceiver.py:173]() | Optional resampler for prompt speech embeddings. |

### Method Call Hierarchy

| Method | Line Reference | Calls |
|--------|----------------|-------|
| `T3.forward` | [133-188]() | `prepare_input_embeds`, `tfmr.forward`, `text_head`, `speech_head` |
| `T3.prepare_input_embeds` | [103-131]() | `prepare_conditioning`, `text_emb`, `speech_emb`, `text_pos_emb`, `speech_pos_emb` |
| `T3.prepare_conditioning` | [93-101]() | `speech_emb`, `speech_pos_emb`, `cond_enc.forward` |
| `T3CondEnc.forward` | [64-97]() | `spkr_enc`, `perceiver`, `emotion_adv_fc` |

**Sources:** [src/chatterbox/models/t3/t3.py:40-491](), [src/chatterbox/models/t3/modules/cond_enc.py:41-98]()

---

# Page: T3 Configuration and Hyperparameters

# T3 Configuration and Hyperparameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chatterbox/models/t3/llama_configs.py](src/chatterbox/models/t3/llama_configs.py)
- [src/chatterbox/models/t3/modules/t3_config.py](src/chatterbox/models/t3/modules/t3_config.py)

</details>



This document covers the configuration and hyperparameters of the T3 (Text-to-Speech Token) model, which serves as the first stage in the Chatterbox TTS pipeline. The T3 model converts input text into speech tokens using a transformer backbone with specialized conditioning mechanisms.

For information about the T3 model architecture and components, see [4.1](). For details about T3 inference and generation methods, see [4.3](). For details about the S3Gen model that processes T3's output tokens, see [5]().

## Configuration Overview

The T3 model configuration is managed through the `T3Config` class, which defines all parameters necessary for model initialization and operation. The configuration supports both English-only and multilingual variants with different tokenization schemes.

**T3Config Class Architecture**
```mermaid
graph TD
    T3Config["T3Config"] --> TextTokens["Text Token Configuration"]
    T3Config --> SpeechTokens["Speech Token Configuration"] 
    T3Config --> LlamaBackbone["Llama Backbone Configuration"]
    T3Config --> ConditioningConfig["Conditioning Configuration"]
    
    TextTokens --> StartTextToken["start_text_token: 255"]
    TextTokens --> StopTextToken["stop_text_token: 0"]
    TextTokens --> TextDictSize["text_tokens_dict_size"]
    TextTokens --> MaxTextTokens["max_text_tokens: 2048"]
    
    SpeechTokens --> StartSpeechToken["start_speech_token: 6561"]
    SpeechTokens --> StopSpeechToken["stop_speech_token: 6562"] 
    SpeechTokens --> SpeechDictSize["speech_tokens_dict_size: 8194"]
    SpeechTokens --> MaxSpeechTokens["max_speech_tokens: 4096"]
    
    LlamaBackbone --> ConfigName["llama_config_name: Llama_520M"]
    LlamaBackbone --> PosEmb["input_pos_emb: learned"]
    LlamaBackbone --> Channels["n_channels (from LLAMA_CONFIGS)"]
    
    ConditioningConfig --> EncoderType["encoder_type: voice_encoder"]
    ConditioningConfig --> SpeakerEmbedSize["speaker_embed_size: 256"]
    ConditioningConfig --> PerceiverResampler["use_perceiver_resampler: True"]
    ConditioningConfig --> EmotionAdv["emotion_adv: True"]
    ConditioningConfig --> SpeechCondPromptLen["speech_cond_prompt_len: 150"]
```

Sources: [src/chatterbox/models/t3/modules/t3_config.py:4-24]()

## Text and Speech Token Configuration

The T3 model processes two types of tokens: text tokens and speech tokens. Each type has specific vocabulary sizes and sequence length limits.

| Parameter | Text Tokens | Speech Tokens | Purpose |
|-----------|-------------|---------------|---------|
| Start Token | 255 | 6561 | Sequence start marker |
| Stop Token | 0 | 6562 | Sequence end marker |
| Dictionary Size | 704 / 2454 | 8194 | Vocabulary size |
| Max Sequence Length | 2048 | 4096 | Maximum tokens per sequence |

Sources: [src/chatterbox/models/t3/modules/t3_config.py:6-14]()

## Language-specific Configuration

The T3 configuration supports two primary language configurations determined by the text token dictionary size. The `is_multilingual` property automatically determines the language mode based on whether the `text_tokens_dict_size` is 2454.

**T3Config Factory Methods and Language Detection**
```mermaid
graph LR
    FactoryMethods["T3Config Factory Methods"] --> EnglishOnly["T3Config.english_only()"]
    FactoryMethods --> Multilingual["T3Config.multilingual()"]
    
    EnglishOnly --> TextDictSize704["text_tokens_dict_size = 704"]
    Multilingual --> TextDictSize2454["text_tokens_dict_size = 2454"]
    
    TextDictSize704 --> IsMultilingualFalse["is_multilingual property = False"]
    TextDictSize2454 --> IsMultilingualTrue["is_multilingual property = True"]
```

Sources: [src/chatterbox/models/t3/modules/t3_config.py:30-41]()

## Model Backbone Definitions

Chatterbox defines its transformer backbones in `llama_configs.py`. While the primary model is based on Llama architecture, the system maintains configurations for both Llama and GPT2 backbones.

### LLAMA_520M_CONFIG_DICT
This is the default backbone for the standard T3 model. Despite the "520M" naming convention in the config key, the internal parameters define a deep transformer:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `hidden_size` | 1024 | Embedding and hidden layer dimension |
| `intermediate_size` | 4096 | MLP intermediate dimension |
| `num_hidden_layers` | 30 | Total transformer layers |
| `num_attention_heads` | 16 | Heads for Multi-Head Attention |
| `rope_theta` | 500000.0 | Frequency base for RoPE |
| `rope_scaling` | factor: 8.0 | Scaling for long-context support |

Sources: [src/chatterbox/models/t3/llama_configs.py:1-33]()

### GPT2_MEDIUM_CONFIG
An alternative configuration for GPT2-style backbones:
- **Layers**: 24 layers [src/chatterbox/models/t3/llama_configs.py:51]()
- **Hidden Size**: 1024 [src/chatterbox/models/t3/llama_configs.py:48-49]()
- **Attention Heads**: 16 [src/chatterbox/models/t3/llama_configs.py:50]()
- **Context Window**: 8196 tokens [src/chatterbox/models/t3/llama_configs.py:47]()

## Model Architecture Hyperparameters

The `T3Config` class links these backbone definitions to the T3 logic.

### Backbone Integration

| Configuration Parameter | Value | Purpose |
|------------------------|-------|---------|
| `llama_config_name` | "Llama_520M" | Selects the backbone dictionary from `LLAMA_CONFIGS` |
| `input_pos_emb` | "learned" | Specifies that positional embeddings are learned parameters |
| `n_channels` | 1024 | Dynamically retrieved from the backbone's `hidden_size` |

The `n_channels` property ensures that the T3 model's custom input layers (text/speech embeddings) match the backbone's expected input dimension.

Sources: [src/chatterbox/models/t3/modules/t3_config.py:16-17, 25-27](), [src/chatterbox/models/t3/llama_configs.py:7, 71]()

### Conditioning Hyperparameters

The T3 model uses several parameters to control how speaker and prosodic information is integrated:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `encoder_type` | "voice_encoder" | Specifies the use of the `VoiceEncoder` for speaker embeddings |
| `speaker_embed_size` | 256 | The expected dimension of the speaker vector (x-vector) |
| `use_perceiver_resampler` | True | Enables a Perceiver-based resampler to process conditioning inputs |
| `emotion_adv` | True | Enables advanced emotion conditioning features |
| `speech_cond_prompt_len` | 150 | Number of speech tokens used as a prefix for voice cloning |

Sources: [src/chatterbox/models/t3/modules/t3_config.py:18-23]()

## Hyperparameter Summary Table

| Category | Parameter | English-Only | Multilingual |
| :--- | :--- | :--- | :--- |
| **Vocab** | `text_tokens_dict_size` | 704 | 2454 |
| **Vocab** | `speech_tokens_dict_size` | 8194 | 8194 |
| **Limits** | `max_text_tokens` | 2048 | 2048 |
| **Limits** | `max_speech_tokens` | 4096 | 4096 |
| **Backbone** | `hidden_size` | 1024 | 1024 |
| **Backbone** | `num_hidden_layers` | 30 | 30 |
| **Conditioning** | `speaker_embed_size` | 256 | 256 |
| **Conditioning** | `speech_cond_prompt_len` | 150 | 150 |

Sources: [src/chatterbox/models/t3/modules/t3_config.py:4-24](), [src/chatterbox/models/t3/llama_configs.py:1-33]()

## Configuration Data Flow

The following diagram illustrates how `T3Config` values propagate through the system to initialize the transformer backbone defined in `LLAMA_CONFIGS`.

**Configuration to Backbone Data Flow**
```mermaid
graph TD
    T3C["T3Config Instance"] -- "llama_config_name" --> LLookup["LLAMA_CONFIGS Lookup"]
    LLookup -- "Llama_520M_CONFIG_DICT" --> ModelInit["T3 Model Backbone Init"]
    
    T3C -- "text_tokens_dict_size" --> TextEmbed["Text Embedding Layer"]
    T3C -- "speech_tokens_dict_size" --> SpeechEmbed["Speech Embedding Layer"]
    
    LlamaDict["LLAMA_520M_CONFIG_DICT"] -- "hidden_size (1024)" --> HiddenDim["Model Hidden Dimension"]
    HiddenDim --> TextEmbed
    HiddenDim --> SpeechEmbed
    HiddenDim --> TransLayers["Transformer Layers (30)"]
    
    T3C -- "speaker_embed_size (256)" --> CondEnc["Conditioning Encoder"]
    CondEnc -- "Projects to 1024" --> TransLayers
```

Sources: [src/chatterbox/models/t3/modules/t3_config.py:16-27](), [src/chatterbox/models/t3/llama_configs.py:7, 70-71]()

---

# Page: T3 Inference and Generation

# T3 Inference and Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chatterbox/models/t3/inference/alignment_stream_analyzer.py](src/chatterbox/models/t3/inference/alignment_stream_analyzer.py)
- [src/chatterbox/models/t3/inference/t3_hf_backend.py](src/chatterbox/models/t3/inference/t3_hf_backend.py)
- [src/chatterbox/models/t3/t3.py](src/chatterbox/models/t3/t3.py)

</details>



This document details the inference mechanisms of the Token-to-Token (T3) model, focusing on the implementation of Classifier-Free Guidance (CFG), sampling strategies, real-time alignment analysis, and the HuggingFace backend adapter. The T3 model serves as the autoregressive core of the Chatterbox TTS pipeline, predicting discrete speech tokens from text and conditioning features.

## T3 Inference Overview

The T3 model performs autoregressive generation by concatenating conditioning embeddings, text embeddings, and speech embeddings into a single sequence for the transformer backbone.

### Input Embedding Pipeline

During inference, the model constructs the input sequence by stacking and concatenating three distinct embedding types:
1.  **Conditioning Embeddings**: Generated by `T3CondEnc` from speaker, emotion, and style features [src/chatterbox/models/t3/t3.py:112]().
2.  **Text Embeddings**: Derived from `text_tokens` and added to `text_pos_emb` [src/chatterbox/models/t3/t3.py:113-119]().
3.  **Speech Embeddings**: Autoregressively generated speech tokens, added to `speech_pos_emb` [src/chatterbox/models/t3/t3.py:117-120]().

```mermaid
graph TD
    subgraph "Input Construction [T3.prepare_input_embeds]"
        T3Cond["T3Cond Object"] --> CondEnc["T3CondEnc.forward"]
        CondEnc --> CondEmb["Conditioning Embeds (B, L_cond, D)"]
        
        TextTokens["text_tokens"] --> TextEmbLayer["T3.text_emb (nn.Embedding)"]
        TextEmbLayer --> TextPos["T3.text_pos_emb (LearnedPositionEmbeddings)"]
        TextPos --> TextEmb["Text Embeds (B, L_text, D)"]
        
        SpeechTokens["speech_tokens"] --> SpeechEmbLayer["T3.speech_emb (nn.Embedding)"]
        SpeechEmbLayer --> SpeechPos["T3.speech_pos_emb (LearnedPositionEmbeddings)"]
        SpeechPos --> SpeechEmb["Speech Embeds (B, L_speech, D)"]
        
        CondEmb --> Concat["torch.cat"]
        TextEmb --> Concat
        SpeechEmb --> Concat
        Concat --> FinalEmbeds["Final Embeddings (B, L_total, D)"]
    end
```

Sources: [src/chatterbox/models/t3/t3.py:93-131]()

## Classifier-Free Guidance (CFG) Implementation

T3 supports Classifier-Free Guidance to improve the adherence of the generated speech to the input text and conditioning.

### CFG Logic in T3
When `cfg_weight > 0.0`, the model performs a dual forward pass or processes a batch where one element represents the "unconditioned" state. In the `prepare_input_embeds` method, the unconditioned path is created by zeroing out the text embeddings for the second element in the batch:
`text_emb[1].zero_()` [src/chatterbox/models/t3/t3.py:114-115]().

The final logits are calculated by extrapolating from the unconditioned logits towards the conditioned logits:
`final_logits = uncond_logits + (cond_logits - uncond_logits) * cfg_weight`.

Sources: [src/chatterbox/models/t3/t3.py:103-131]()

## AlignmentStreamAnalyzer

The `AlignmentStreamAnalyzer` provides real-time monitoring of the text-speech alignment by tapping into the transformer's self-attention heads. This is critical for detecting hallucinations and ensuring the model doesn't terminate prematurely.

### Attention Head Monitoring
The analyzer monitors specific "aligned" heads in the Llama architecture that historically carry strong monotonic alignment signals [src/chatterbox/models/t3/inference/alignment_stream_analyzer.py:13]().

```mermaid
graph TB
    subgraph "Llama Backbone [T3.tfmr]"
        L9["Layer 9"]
        L12["Layer 12"]
        L13["Layer 13"]
    end
    
    subgraph "AlignmentStreamAnalyzer Hooks"
        Spy["_add_attention_spy"]
        Hook["attention_forward_hook"]
    end
    
    L9 -- "Head 2" --> Hook
    L12 -- "Head 15" --> Hook
    L13 -- "Head 11" --> Hook
    
    Hook --> Step["step() Method"]
    Step --> Result["AlignmentAnalysisResult"]
```

### Detection Heuristics
- **False Start**: Detected if attention activations are off-diagonal or missing in the first few tokens [src/chatterbox/models/t3/inference/alignment_stream_analyzer.py:124]().
- **Long Tail**: Detected when high attention persists on the final text tokens for too many speech frames (approx > 200ms) [src/chatterbox/models/t3/inference/alignment_stream_analyzer.py:139]().
- **Repetition**: Monitors both the alignment matrix for backward jumps and the `generated_tokens` list for identical consecutive IDs [src/chatterbox/models/t3/inference/alignment_stream_analyzer.py:141-164]().

Sources: [src/chatterbox/models/t3/inference/alignment_stream_analyzer.py:13-164]()

## HuggingFace Backend Adapter

The `T3HuggingfaceBackend` class allows the T3 model to leverage the standard HuggingFace `GenerationMixin`. This enables the use of complex sampling strategies like Top-P, Top-K, and Min-P with minimal custom code.

### Key Overrides
- **`prepare_inputs_for_generation`**: Customizes how inputs are fed into the model during the autoregressive loop. It handles the application of the custom `speech_enc` (embedding layer) and ensures conditioning is prefixed correctly when using KV-caching [src/chatterbox/models/t3/inference/t3_hf_backend.py:36-70]().
- **`forward`**: Wraps the backbone transformer call and applies the `speech_head` (linear projection) to the final hidden states to produce speech token logits [src/chatterbox/models/t3/inference/t3_hf_backend.py:73-116]().

```mermaid
graph LR
    HF_Gen["HF .generate()"] --> Prep["prepare_inputs_for_generation"]
    Prep --> SpeechEnc["speech_enc (nn.Embedding)"]
    SpeechEnc --> ModelFwd["T3HuggingfaceBackend.forward"]
    ModelFwd --> Llama["LlamaModel"]
    Llama --> SpeechHead["speech_head (nn.Linear)"]
    SpeechHead --> Logits["Speech Logits"]
    Logits --> HF_Gen
```

Sources: [src/chatterbox/models/t3/inference/t3_hf_backend.py:9-116]()

## Sampling Strategies

T3 utilizes a suite of logits processors and warpers from the Transformers library to control the diversity and quality of generated speech tokens. These are configured via the `T3Config` and applied during the generation loop:

| Processor/Warper | Function |
| :--- | :--- |
| `TemperatureLogitsWarper` | Adjusts the "sharpness" of the probability distribution. |
| `TopKLogitsWarper` | Restricts sampling to the top K most likely tokens. |
| `TopPLogitsWarper` | Nucleus sampling; restricts to tokens making up the top P probability mass. |
| `MinPLogitsWarper` | Filters tokens with probability lower than a percentage of the max probability. |
| `RepetitionPenaltyLogitsProcessor` | Penalizes tokens that have recently appeared to prevent loops. |

Sources: [src/chatterbox/models/t3/t3.py:13-20]()

---

# Page: S3Gen Model Architecture

# S3Gen Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chatterbox/models/__init__.py](src/chatterbox/models/__init__.py)
- [src/chatterbox/models/s3gen/configs.py](src/chatterbox/models/s3gen/configs.py)
- [src/chatterbox/models/s3gen/s3gen.py](src/chatterbox/models/s3gen/s3gen.py)
- [src/chatterbox/models/utils.py](src/chatterbox/models/utils.py)

</details>



The S3Gen model architecture implements a two-stage speech synthesis pipeline that converts S3 speech tokens into high-quality audio waveforms. This system is the core synthesis engine for both text-to-speech and voice conversion in ChatterboxTTS, operating at a 24kHz sample rate with support for streaming inference.

The architecture consists of two main components: conditional flow matching for token-to-mel conversion (`S3Token2Mel`) and neural vocoding for mel-to-waveform synthesis (`S3Token2Wav`). The system integrates multiple neural models including speaker encoders, conformer encoders, and conditional decoders.

For high-level pipeline and sample rate details, see [S3Gen Overview and Pipeline](#5.1). For flow matching implementation details, see [Flow Matching and Diffusion](#5.2). For decoder architecture specifics, see [CausalMaskedDiffWithXvec Decoder](#5.3).

## System Architecture Overview

S3Gen Architecture with Code Entity Mapping

```mermaid
graph TB
    subgraph "S3Gen Pipeline Classes"
        S3Token2Mel["S3Token2Mel<br/>s3gen.py:47-210"]
        S3Token2Wav["S3Token2Wav<br/>s3gen.py:212-306<br/>extends S3Token2Mel"]
    end
    
    subgraph "Input Processing"
        speech_tokens["speech_tokens: torch.LongTensor<br/>[B, T] S3 tokens"]
        ref_wav["ref_wav: torch.Tensor<br/>[B, samples] reference audio"]
        ref_sr["ref_sr: int<br/>reference sample rate"]
    end
    
    subgraph "Neural Components"
        S3Tokenizer_comp["self.tokenizer<br/>S3Tokenizer('speech_tokenizer_v2_25hz')"]
        CAMPPlus_comp["self.speaker_encoder<br/>CAMPPlus()"]
        UpsampleConformerEncoder_comp["encoder<br/>UpsampleConformerEncoder()"]
        ConditionalDecoder_comp["estimator<br/>ConditionalDecoder()"]
        CausalConditionalCFM_comp["decoder<br/>CausalConditionalCFM()"]
        CausalMaskedDiffWithXvec_comp["self.flow<br/>CausalMaskedDiffWithXvec()"]
        HiFTGenerator_comp["self.mel2wav<br/>HiFTGenerator()"]
    end
    
    subgraph "Output Tensors"
        output_mels["output_mels<br/>[B, 80, T*2] mel spectrograms"]
        output_wavs["output_wavs<br/>[B, samples] @ S3GEN_SR=24000"]
    end
    
    speech_tokens --> S3Token2Mel
    ref_wav --> S3Token2Mel
    ref_sr --> S3Token2Mel
    
    S3Token2Mel --> S3Tokenizer_comp
    S3Token2Mel --> CAMPPlus_comp
    S3Token2Mel --> UpsampleConformerEncoder_comp
    S3Token2Mel --> ConditionalDecoder_comp
    S3Token2Mel --> CausalConditionalCFM_comp
    S3Token2Mel --> CausalMaskedDiffWithXvec_comp
    
    S3Token2Mel --> output_mels
    S3Token2Wav --> HiFTGenerator_comp
    S3Token2Wav --> output_wavs
```

Key Method Signatures

```mermaid
graph LR
    subgraph "S3Token2Mel Methods"
        embed_ref["embed_ref(ref_wav, ref_sr)<br/>→ dict[str, torch.Tensor]"]
        forward_mel["forward(speech_tokens, ref_wav, ref_sr)<br/>→ torch.Tensor"]
    end
    
    subgraph "S3Token2Wav Methods"
        forward_wav["forward(speech_tokens, ref_wav, ref_sr)<br/>→ torch.Tensor"]
        inference["inference(speech_tokens, ref_wav, ref_sr)<br/>→ tuple[torch.Tensor, torch.Tensor]"]
        flow_inference["flow_inference(...)<br/>→ torch.Tensor"]
        hift_inference["hift_inference(speech_feat)<br/>→ tuple[torch.Tensor, torch.Tensor]"]
    end
    
    embed_ref --> forward_mel
    forward_mel --> forward_wav
    forward_wav --> inference
    inference --> flow_inference
    inference --> hift_inference
```

**Sources:** [src/chatterbox/models/s3gen/s3gen.py:47-306](), [src/chatterbox/models/s3gen/const.py:1-2]()

## Core Classes

### S3Token2Mel Class

The `S3Token2Mel` class implements conditional flow matching to convert S3 speech tokens to mel-spectrograms [src/chatterbox/models/s3gen/s3gen.py:47-49](). This class serves as the base for the complete synthesis pipeline.

| Component Instance | Class/Function | Configuration Details |
|-------------------|----------------|----------------------|
| `self.tokenizer` | `S3Tokenizer` | `"speech_tokenizer_v2_25hz"` model [src/chatterbox/models/s3gen/s3gen.py:55-55]() |
| `self.mel_extractor` | `mel_spectrogram` | Function for 24kHz mel extraction [src/chatterbox/models/s3gen/s3gen.py:56-56]() |
| `self.speaker_encoder` | `CAMPPlus` | Speaker embedding model with `memory_efficient=False` [src/chatterbox/models/s3gen/s3gen.py:57-61]() |
| `encoder` | `UpsampleConformerEncoder` | `output_size=512, attention_heads=8, num_blocks=6` [src/chatterbox/models/s3gen/s3gen.py:64-79]() |
| `estimator` | `ConditionalDecoder` | `in_channels=320, out_channels=80, n_blocks=4, num_mid_blocks=12` [src/chatterbox/models/s3gen/s3gen.py:81-93]() |
| `decoder` | `CausalConditionalCFM` | `spk_emb_dim=80, cfm_params=CFM_PARAMS` [src/chatterbox/models/s3gen/s3gen.py:95-99]() |
| `self.flow` | `CausalMaskedDiffWithXvec` | Combines encoder and CFM decoder [src/chatterbox/models/s3gen/s3gen.py:101-104]() |

S3Token2Mel.forward() Execution Flow

```mermaid
graph TB
    subgraph "forward() Method Flow"
        forward_start["forward(speech_tokens, ref_wav, ref_sr)"]
        
        ref_check["ref_dict is None?"]
        embed_ref_call["self.embed_ref(ref_wav, ref_sr)"]
        ref_dict_cast["Cast ref_dict tensors to device"]
        
        reshape_tokens["speech_tokens.unsqueeze(0) if needed"]
        token_lens["speech_token_lens = torch.LongTensor([tokens.size(1)])"]
        
        flow_inference["self.flow.inference(<br/>token=speech_tokens,<br/>token_len=speech_token_lens,<br/>**ref_dict)"]
        
        return_mels["return output_mels"]
    end
    
    forward_start --> ref_check
    ref_check -->|Yes| embed_ref_call
    ref_check -->|No| ref_dict_cast
    embed_ref_call --> reshape_tokens
    ref_dict_cast --> reshape_tokens
    reshape_tokens --> token_lens
    token_lens --> flow_inference
    flow_inference --> return_mels
```

**Sources:** [src/chatterbox/models/s3gen/s3gen.py:47-210](), [src/chatterbox/models/s3gen/configs.py:3-10]()

### S3Token2Wav Class

The `S3Token2Wav` class extends `S3Token2Mel` by adding a neural vocoder stage to produce final audio waveforms [src/chatterbox/models/s3gen/s3gen.py:212-214](). This class implements the complete token-to-waveform pipeline.

| Additional Component | Class/Function | Purpose |
|--------------------|----------------|---------|
| `f0_predictor` | `ConvRNNF0Predictor` | F0 contour prediction [src/chatterbox/models/s3gen/s3gen.py:221-221]() |
| `self.mel2wav` | `HiFTGenerator` | Neural source-filter vocoder [src/chatterbox/models/s3gen/s3gen.py:222-226]() |
| `self.trim_fade` | `torch.Tensor` | Fade-in buffer for artifact reduction [src/chatterbox/models/s3gen/s3gen.py:233-237]() |

S3Token2Wav Architecture

```mermaid
graph TB
    subgraph "S3Token2Wav Architecture"
        PARENT["S3Token2Mel<br/>Inherits CFM Pipeline"]
        F0PRED["ConvRNNF0Predictor<br/>F0 Prediction"]
        HIFT["HiFTGenerator<br/>Neural Source Filter"]
        FADE["trim_fade Buffer<br/>Artifact Reduction"]
    end
    
    subgraph "Forward Pass Flow"
        TOKENS["speech_tokens"]
        SUPER["super().forward()<br/>Get Mel Spectrograms"]
        VOCODER["mel2wav.inference()<br/>HiFT Generation"]
        TRIM["Fade In Processing<br/>output_wavs *= trim_fade"]
        WAVEFORM["output_wavs<br/>[B, samples] @ 24kHz"]
    end
    
    TOKENS --> SUPER
    SUPER --> VOCODER
    VOCODER --> TRIM
    TRIM --> WAVEFORM
    
    PARENT --> SUPER
    F0PRED --> HIFT
    HIFT --> VOCODER
    FADE --> TRIM
```

**Sources:** [src/chatterbox/models/s3gen/s3gen.py:212-306]()

## Data Flow and Sample Rate Management

The S3Gen pipeline manages multiple sample rates and tensor formats throughout the processing chain.

| Processing Stage | Input Format | Sample Rate Constants | Output Format |
|-----------------|-------------|----------------------|---------------|
| Reference Input | `ref_wav: torch.Tensor` | Variable → `S3_SR=16000` / `S3GEN_SR=24000` | Multi-rate tensors |
| Speaker Encoding | 16kHz audio | `S3_SR` | `ref_x_vector: torch.Tensor` |
| Speech Tokenization | 16kHz audio | `S3_SR` | `ref_speech_tokens: torch.LongTensor` |
| Mel Extraction | 24kHz audio | `S3GEN_SR` | `ref_mels_24: torch.Tensor` |
| Flow Matching | Tokens + embeddings | Token rate (25Hz) | Mel spectrograms (50Hz) |
| Vocoding | Mel spectrograms | `S3GEN_SR` equivalent | `output_wavs @ S3GEN_SR` |

Sample Rate Processing with get_resampler()

```mermaid
graph TB
    subgraph "embed_ref() Sample Rate Handling"
        ref_wav_input["ref_wav: torch.Tensor<br/>@ ref_sr"]
        
        get_resampler_16["get_resampler(ref_sr, S3_SR, device)<br/>→ ta.transforms.Resample"]
        get_resampler_24["get_resampler(ref_sr, S3GEN_SR, device)<br/>→ ta.transforms.Resample"]
        
        ref_wav_16["ref_wav_16<br/>@ S3_SR = 16000"]
        ref_wav_24["ref_wav_24<br/>@ S3GEN_SR = 24000"]
        
        speaker_inference["self.speaker_encoder.inference(ref_wav_16)<br/>→ ref_x_vector"]
        tokenizer_call["self.tokenizer(ref_wav_16)<br/>→ ref_speech_tokens, ref_speech_token_lens"]
        mel_extract["self.mel_extractor(ref_wav_24)<br/>→ ref_mels_24"]
    end
    
    ref_wav_input --> get_resampler_16
    ref_wav_input --> get_resampler_24
    
    get_resampler_16 --> ref_wav_16
    get_resampler_24 --> ref_wav_24
    
    ref_wav_16 --> speaker_inference
    ref_wav_16 --> tokenizer_call
    ref_wav_24 --> mel_extract
```

**Sources:** [src/chatterbox/models/s3gen/const.py:1-2](), [src/chatterbox/models/s3gen/s3gen.py:42-44](), [src/chatterbox/models/s3gen/s3gen.py:127-157]()

## Reference Embedding Pipeline

The `embed_ref()` method processes reference audio to extract representations required for conditional synthesis [src/chatterbox/models/s3gen/s3gen.py:118-124](). It returns a dictionary containing all necessary conditioning information.

Reference Dictionary Schema

| Key | Type | Shape | Description |
|-----|------|-------|-------------|
| `prompt_token` | `torch.LongTensor` | `[B, T_token]` | Speech tokens from reference audio |
| `prompt_token_len` | `torch.LongTensor` | `[B]` | Length of speech tokens |
| `prompt_feat` | `torch.Tensor` | `[B, T_mel, 80]` | Mel-spectrogram features |
| `prompt_feat_len` | `torch.Tensor` or `None` | `[B]` | Length of mel features |
| `embedding` | `torch.Tensor` | `[B, spk_emb_dim]` | Speaker x-vector embedding |

**Sources:** [src/chatterbox/models/s3gen/s3gen.py:165-171]()

## Inference Methods and Streaming Support

The `S3Token2Wav` class provides multiple inference interfaces to support different use cases, including streaming and modular processing.

### Method Signatures and Purpose

| Method | Signature | Returns | Purpose |
|--------|-----------|---------|---------|
| `forward()` | `forward(...)` | `torch.Tensor` | Training/general forward pass with fade processing [src/chatterbox/models/s3gen/s3gen.py:238-251]() |
| `inference()` | `inference(...)` | `tuple[torch.Tensor, torch.Tensor]` | Complete inference pipeline returning waveforms + sources [src/chatterbox/models/s3gen/s3gen.py:253-279]() |
| `flow_inference()` | `flow_inference(...)` | `torch.Tensor` | CFM-only inference returning mel spectrograms [src/chatterbox/models/s3gen/s3gen.py:281-294]() |
| `hift_inference()` | `hift_inference(...)` | `tuple[torch.Tensor, torch.Tensor]` | Vocoder-only inference for mel-to-waveform [src/chatterbox/models/s3gen/s3gen.py:296-306]() |

### Streaming Support with finalize Parameter

The `finalize` parameter controls streaming behavior throughout the pipeline. When `finalize=False`, the system ignores the last 3 tokens to enable real-time processing without edge artifacts [src/chatterbox/models/s3gen/s3gen.py:182-184]().

### Artifact Reduction with trim_fade

The system applies fade-in processing to reduce audio artifacts, particularly "spillover" from reference clips, by using a 20ms cosine fade-in buffer [src/chatterbox/models/s3gen/s3gen.py:233-237]().

**Sources:** [src/chatterbox/models/s3gen/s3gen.py:233-306]()

---

# Page: S3Gen Overview and Pipeline

# S3Gen Overview and Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chatterbox/models/__init__.py](src/chatterbox/models/__init__.py)
- [src/chatterbox/models/s3gen/configs.py](src/chatterbox/models/s3gen/configs.py)
- [src/chatterbox/models/s3gen/const.py](src/chatterbox/models/s3gen/const.py)
- [src/chatterbox/models/s3gen/hifigan.py](src/chatterbox/models/s3gen/hifigan.py)
- [src/chatterbox/models/s3gen/s3gen.py](src/chatterbox/models/s3gen/s3gen.py)
- [src/chatterbox/models/s3gen/xvector.py](src/chatterbox/models/s3gen/xvector.py)
- [src/chatterbox/models/utils.py](src/chatterbox/models/utils.py)

</details>



S3Gen is the second major stage in the Chatterbox TTS pipeline, responsible for converting speech tokens (generated by the T3 model) into high-quality audio waveforms. The S3Gen model implements a two-stage architecture: first converting speech tokens to mel-spectrograms using flow matching, then synthesizing audio waveforms using a neural vocoder.

This page provides an overview of the S3Gen architecture, its role in the TTS pipeline, and the critical sample rate transformations that occur during processing. For detailed information about the flow matching implementation, see page 5.2. For the decoder architecture details, see page 5.3.

## S3Gen Position in TTS Pipeline

S3Gen operates as the second stage in the complete TTS pipeline, taking speech tokens from T3 and converting them to audio.

**Complete Pipeline Flow:**

```mermaid
graph LR
    TextInput["Text Input"] --> T3["T3 Model"]
    RefAudio["Reference Audio"] --> VoiceEnc["VoiceEncoder<br/>16kHz"]
    RefAudio --> S3Tok["S3Tokenizer<br/>16kHz"]
    RefAudio --> MelExt["Mel Extraction<br/>24kHz"]
    
    VoiceEnc --> T3
    S3Tok --> S3Gen
    
    T3 --> SpeechTokens["Speech Tokens<br/>25Hz rate"]
    SpeechTokens --> S3Gen["S3Gen Model"]
    MelExt --> S3Gen
    
    S3Gen --> Audio["Audio Output<br/>24kHz SR"]
```

Sources: [src/chatterbox/models/s3gen/s3gen.py:47-105](), [src/chatterbox/models/s3gen/s3gen.py:232-260]()

## Two-Stage Architecture

S3Gen is implemented as two primary classes that build on each other: `S3Token2Mel` and `S3Gen` (which inherits from `S3Token2Mel`).

### S3Token2Mel Class

The `S3Token2Mel` class implements the first stage: converting speech tokens to mel-spectrograms using conditional flow matching.

**Core Components:**

| Component | Class | Purpose |
|-----------|-------|---------|
| Tokenizer | `S3Tokenizer` | Tokenizes reference audio at 16kHz [src/chatterbox/models/s3gen/s3gen.py:55]() |
| Speaker Encoder | `CAMPPlus` | Extracts speaker embeddings from 16kHz audio [src/chatterbox/models/s3gen/s3gen.py:57-61]() |
| Flow Encoder | `UpsampleConformerEncoder` | Upsamples tokens from 25Hz to 50Hz [src/chatterbox/models/s3gen/s3gen.py:64-79]() |
| Flow Decoder | `CausalConditionalCFM` | Generates mel-spectrograms using flow matching [src/chatterbox/models/s3gen/s3gen.py:95-99]() |
| Estimator | `ConditionalDecoder` | Predicts flow velocity [src/chatterbox/models/s3gen/s3gen.py:81-93]() |

**Architecture Diagram:**

```mermaid
graph TB
    subgraph "S3Token2Mel Components"
        ST["Speech Tokens<br/>[B, T]<br/>25Hz rate"] --> Encoder["UpsampleConformerEncoder<br/>512-dim output<br/>upsamples 2x"]
        RefTokens["Reference Tokens<br/>25Hz"] --> Encoder
        
        Encoder --> UpTokens["Upsampled Features<br/>[B, 2T, 512]<br/>50Hz rate"]
        
        UpTokens --> CFM["CausalConditionalCFM"]
        RefMels["Reference Mels<br/>24kHz @ 50Hz"] --> CFM
        SpeakerEmb["Speaker Embedding<br/>80-dim"] --> CFM
        
        CFM --> FlowDecoder["CausalMaskedDiffWithXvec"]
        FlowDecoder --> Estimator["ConditionalDecoder<br/>4 blocks, 12 mid-blocks"]
        Estimator --> Mels["Output Mel-Spectrograms<br/>[B, 80, 2T]<br/>50Hz frame rate"]
    end
```

Sources: [src/chatterbox/models/s3gen/s3gen.py:47-105](), [src/chatterbox/models/s3gen/s3gen.py:173-229]()

### S3Gen Class

The `S3Gen` class extends `S3Token2Mel` by adding a neural vocoder to convert mel-spectrograms to audio waveforms.

**Additional Components:**

| Component | Class | Purpose |
|-----------|-------|---------|
| F0 Predictor | `ConvRNNF0Predictor` | Predicts fundamental frequency from mels [src/chatterbox/models/s3gen/s3gen.py:246]() |
| Vocoder | `HiFTGenerator` | Converts mel-spectrograms to 24kHz audio waveforms [src/chatterbox/models/s3gen/s3gen.py:247]() |

**Complete S3Gen Pipeline:**

```mermaid
graph TB
    SpeechTokens["Speech Tokens<br/>25Hz"] --> S3Token2Mel["S3Token2Mel<br/>Flow Matching Stage"]
    RefAudio["Reference Audio"] --> S3Token2Mel
    
    S3Token2Mel --> Mels["Mel-Spectrograms<br/>80 bins @ 50Hz"]
    
    Mels --> HiFT["HiFTGenerator<br/>Neural Vocoder"]
    Mels --> F0Pred["ConvRNNF0Predictor"]
    F0Pred --> HiFT
    
    HiFT --> Waveform["Audio Waveform<br/>24kHz"]
    Waveform --> TrimFade["Trim & Fade<br/>20ms at start"]
    TrimFade --> FinalAudio["Final Audio Output"]
```

Sources: [src/chatterbox/models/s3gen/s3gen.py:232-299]()

## Sample Rate Handling

S3Gen processes audio at multiple sample rates depending on the operation. Understanding these transformations is critical for proper usage.

### Sample Rate Constants

```python
# From src/chatterbox/models/s3tokenizer/__init__.py
S3_SR = 16000  # Sample rate for S3 tokenization and speaker encoding

# From src/chatterbox/models/s3gen/const.py
S3GEN_SR = 24000  # Sample rate for mel extraction and audio output
```

### Frame Rate Specifications

| Signal Type | Sample Rate | Frame Rate | Notes |
|-------------|-------------|------------|-------|
| Reference Audio (Input) | Arbitrary | N/A | Resampled internally [src/chatterbox/models/s3gen/s3gen.py:140]() |
| S3 Tokenization | 16kHz | 25Hz | One token per 40ms [src/chatterbox/models/s3gen/s3gen.py:155]() |
| Speaker Embedding | 16kHz | N/A | Single vector per clip [src/chatterbox/models/s3gen/s3gen.py:152]() |
| Mel-Spectrograms | 24kHz | 50Hz | Hop size = 480 samples [src/chatterbox/models/s3gen/s3gen.py:143]() |
| Output Audio | 24kHz | N/A | Continuous waveform [src/chatterbox/models/s3gen/const.py:1]() |

### Sample Rate Transformation Flow

The reference audio undergoes parallel processing at different sample rates:

```mermaid
graph TB
    RefAudio["Reference Audio<br/>Arbitrary SR"] --> Branch{Resample}
    
    Branch -->|to 16kHz| Path16["16kHz Processing"]
    Branch -->|to 24kHz| Path24["24kHz Processing"]
    
    subgraph "16kHz Path (S3_SR)"
        Path16 --> VoiceEnc["CAMPPlus<br/>Speaker Encoder"]
        Path16 --> S3Tok["S3Tokenizer<br/>25Hz tokens"]
        
        VoiceEnc --> SpkEmb["Speaker Embedding<br/>80-dim vector"]
        S3Tok --> RefTokens["Reference Tokens<br/>25Hz rate"]
    end
    
    subgraph "24kHz Path (S3GEN_SR)"
        Path24 --> MelExtract["mel_spectrogram<br/>n_fft=1920, hop=480"]
        MelExtract --> RefMels["Reference Mels<br/>[B, 80, T_mel]<br/>50Hz rate"]
    end
    
    SpkEmb --> CondDict["Conditioning Dictionary"]
    RefTokens --> CondDict
    RefMels --> CondDict
```

**Key Constraint:** The mel length must equal exactly 2× the token length due to the frame rate ratio (50Hz mels vs 25Hz tokens). The code enforces this constraint:

```python
# From src/chatterbox/models/s3gen/s3gen.py:158-163
if ref_mels_24.shape[1] != 2 * ref_speech_tokens.shape[1]:
    logging.warning("Reference mel length is not equal to 2 * reference token length.")
    ref_speech_tokens = ref_speech_tokens[:, :ref_mels_24.shape[1] // 2]
```

Sources: [src/chatterbox/models/s3gen/s3gen.py:118-171](), [src/chatterbox/models/s3gen/const.py:1](), [src/chatterbox/models/s3gen/configs.py:3-10]()

## Reference Audio Processing

The `embed_ref` method processes reference audio to extract conditioning information needed by both the flow matching stage and vocoder. This method handles all sample rate conversions and feature extraction.

### embed_ref Method Flow

```mermaid
graph TB
    RefWav["Reference Waveform<br/>Arbitrary SR"] --> DeviceCheck["Device & Dtype<br/>Conversion"]
    
    DeviceCheck --> Resample16["Resample to 16kHz<br/>get_resampler()"]
    DeviceCheck --> Resample24["Resample to 24kHz<br/>get_resampler()"]
    
    subgraph "16kHz Processing"
        Resample16 --> VE["CAMPPlus.inference()<br/>Speaker Encoder"]
        Resample16 --> ST["S3Tokenizer()<br/>Speech Tokenizer"]
        
        VE --> SpkVec["embedding<br/>80-dim speaker vector"]
        ST --> PromptTok["prompt_token<br/>prompt_token_len"]
    end
    
    subgraph "24kHz Processing"
        Resample24 --> MelExt["mel_spectrogram()<br/>80 bins, 480 hop"]
        MelExt --> PromptFeat["prompt_feat<br/>prompt_feat_len"]
    end
    
    SpkVec --> OutputDict["Reference Dictionary"]
    PromptTok --> OutputDict
    PromptFeat --> OutputDict
```

### Output Dictionary Structure

The `embed_ref` method returns a dictionary containing all conditioning information:

| Key | Type | Shape | Description |
|-----|------|-------|-------------|
| `embedding` | `torch.Tensor` | `[B, 80]` | Speaker embedding from CAMPPlus [src/chatterbox/models/s3gen/s3gen.py:170]() |
| `prompt_token` | `torch.LongTensor` | `[B, T]` | S3 tokens from reference audio (25Hz) [src/chatterbox/models/s3gen/s3gen.py:166]() |
| `prompt_token_len` | `torch.LongTensor` | `[B]` | Length of prompt tokens [src/chatterbox/models/s3gen/s3gen.py:167]() |
| `prompt_feat` | `torch.Tensor` | `[B, 2T, 80]` | Mel-spectrograms from reference audio (50Hz) [src/chatterbox/models/s3gen/s3gen.py:168]() |
| `prompt_feat_len` | `torch.Tensor` or `None` | `[B]` or `None` | Length of prompt features [src/chatterbox/models/s3gen/s3gen.py:169]() |

Sources: [src/chatterbox/models/s3gen/s3gen.py:118-171]()

## Inference Methods

The `S3Gen` class provides multiple inference methods for different use cases.

### Main Inference Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `forward()` | Training and synchronous inference | Waveforms (with optional mel-only mode) [src/chatterbox/models/s3gen/s3gen.py:261]() |
| `inference()` | Complete inference pipeline | Waveforms and source signals [src/chatterbox/models/s3gen/s3gen.py:300]() |
| `flow_inference()` | Token-to-mel stage only | Mel-spectrograms [src/chatterbox/models/s3gen/s3gen.py:329]() |
| `hift_inference()` | Mel-to-waveform stage only | Waveforms and source signals [src/chatterbox/models/s3gen/s3gen.py:363]() |
| `embed_ref()` | Reference audio preprocessing | Conditioning dictionary [src/chatterbox/models/s3gen/s3gen.py:118]() |

### Complete Inference Pipeline

```mermaid
graph TB
    subgraph "Input"
        ST["speech_tokens<br/>[B, T]"]
        RefWav["ref_wav / ref_dict"]
    end
    
    subgraph "Reference Processing"
        RefWav --> EmbedRef["embed_ref()<br/>if ref_wav provided"]
        EmbedRef --> RefDict["ref_dict<br/>conditioning info"]
    end
    
    subgraph "Flow Inference (Token to Mel)"
        ST --> FlowInf["flow_inference()"]
        RefDict --> FlowInf
        FlowInf --> Mels["output_mels<br/>[B, 80, 2T]"]
    end
    
    subgraph "HiFT Inference (Mel to Wav)"
        Mels --> HiFTInf["hift_inference()"]
        HiFTInf --> Wav["output_wavs<br/>[B, L_wav]"]
        HiFTInf --> Source["output_sources"]
    end
    
    subgraph "Post-processing"
        Wav --> TrimFade["Apply trim_fade<br/>20ms fade-in"]
        TrimFade --> FinalWav["Final Waveform"]
    end
```

Sources: [src/chatterbox/models/s3gen/s3gen.py:261-298](), [src/chatterbox/models/s3gen/s3gen.py:300-328](), [src/chatterbox/models/s3gen/s3gen.py:329-362]()

## HiFT Generator Architecture

The `HiFTGenerator` implements a Neural Source Filter + ISTFTNet architecture, combining HiFiGAN upsampling with neural source filtering and inverse STFT synthesis.

### Core Components

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `SourceModuleHnNSF` | Neural source generation | Harmonic + noise synthesis [src/chatterbox/models/s3gen/hifigan.py:214]() |
| `SineGen` | Sine wave generation | Multi-harmonic synthesis [src/chatterbox/models/s3gen/hifigan.py:169]() |
| `ResBlock` | Residual processing | Snake activation functions [src/chatterbox/models/s3gen/hifigan.py:106]() |
| `Snake` | Periodic activation | Trainable sine-based nonlinearity [src/chatterbox/models/s3gen/hifigan.py:34]() |

### Generator Pipeline

```mermaid
graph TD
    subgraph "Input Processing"
        MelFeat["Mel Features<br/>[B, 80, T]"] --> ConvPre["Pre-convolution<br/>80 → 512 channels"]
    end
    
    subgraph "F0 to Source"
        MelFeat --> F0Predictor["F0 Predictor"]
        F0Predictor --> F0Values["F0 Values"]
        F0Values --> F0Upsample["F0 Upsampling"]
        F0Upsample --> SourceModule["SourceModuleHnNSF"]
        SourceModule --> SourceSignal["Neural Source Signal"]
    end
    
    subgraph "Upsampling Path"
        ConvPre --> Up1["ConvTranspose1d<br/>512 → 256"]
        Up1 --> Up2["ConvTranspose1d<br/>256 → 128"]
    end
    
    subgraph "Source Processing Path"
        SourceSignal --> STFT["STFT Analysis"]
        STFT --> SourceDown1["Source Down 1"]
        SourceDown1 --> SourceRes1["Source ResBlock 1"]
        SourceRes1 --> SourceDown2["Source Down 2"]
        SourceDown2 --> SourceRes2["Source ResBlock 2"]
    end
    
    subgraph "Feature Fusion"
        Up1 --> Fusion1["Fusion Point 1"]
        SourceRes1 --> Fusion1
        Fusion1 --> ResBlocks1["ResBlocks 1"]
        
        Up2 --> Fusion2["Fusion Point 2"]
        SourceRes2 --> Fusion2
        Fusion2 --> ResBlocks2["ResBlocks 2"]
    end
    
    subgraph "Output Generation"
        ResBlocks2 --> ConvPost["Post-convolution"]
        ConvPost --> MagPhase["Magnitude + Phase"]
        MagPhase --> ISTFT["Inverse STFT"]
        ISTFT --> AudioOut["Audio Waveform"]
    end
```

Sources: [src/chatterbox/models/s3gen/hifigan.py:286-475]()

## Neural Source Filter Components

The neural source filter generates excitation signals that drive the vocoder, providing more natural-sounding synthesis compared to traditional approaches.

### SineGen Module

The `SineGen` class generates harmonic sine waves with noise components for voiced and unvoiced speech segments.

**Key Parameters:**
- `harmonic_num`: Number of harmonic overtones [src/chatterbox/models/s3gen/hifigan.py:191]()
- `sine_amp`: Amplitude of sine waveforms [src/chatterbox/models/s3gen/hifigan.py:189]()
- `noise_std`: Standard deviation of Gaussian noise [src/chatterbox/models/s3gen/hifigan.py:190]()
- `voiced_threshold`: F0 threshold for voiced/unvoiced classification [src/chatterbox/models/s3gen/hifigan.py:193]()

### SourceModuleHnNSF

The `SourceModuleHnNSF` combines multiple harmonic components into a single excitation signal using:
- Linear combination of harmonic sine waves [src/chatterbox/models/s3gen/hifigan.py:255]()
- Tanh activation for nonlinear processing [src/chatterbox/models/s3gen/hifigan.py:277]()
- Separate noise generation for unvoiced regions [src/chatterbox/models/s3gen/hifigan.py:269]()

Sources: [src/chatterbox/models/s3gen/hifigan.py:169-284]()

## ISTFT-Based Synthesis

The final audio generation uses Inverse Short-Time Fourier Transform (ISTFT) synthesis, converting magnitude and phase spectrograms back to time-domain audio.

### Process Flow

1. **Magnitude/Phase Prediction**: The network outputs both magnitude and phase components [src/chatterbox/models/s3gen/hifigan.py:428-429]()
2. **Complex Reconstruction**: Magnitude and phase are combined into complex spectrograms [src/chatterbox/models/s3gen/hifigan.py:433-434]()
3. **ISTFT Synthesis**: Complex spectrograms are converted to audio using PyTorch's `torch.istft` [src/chatterbox/models/s3gen/hifigan.py:436]()
4. **Audio Limiting**: Final waveform is clipped to prevent audio artifacts [src/chatterbox/models/s3gen/hifigan.py:441]()

The ISTFT parameters are defined in the `HiFTGenerator` initialization [src/chatterbox/models/s3gen/hifigan.py:328-331]().

Sources: [src/chatterbox/models/s3gen/hifigan.py:396-444]()

---

# Page: Flow Matching and Diffusion

# Flow Matching and Diffusion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example_tts_turbo.py](example_tts_turbo.py)
- [gradio_tts_turbo_app.py](gradio_tts_turbo_app.py)
- [src/chatterbox/models/s3gen/flow_matching.py](src/chatterbox/models/s3gen/flow_matching.py)
- [src/chatterbox/models/s3gen/matcha/flow_matching.py](src/chatterbox/models/s3gen/matcha/flow_matching.py)
- [src/chatterbox/models/s3gen/utils/intmeanflow.py](src/chatterbox/models/s3gen/utils/intmeanflow.py)
- [src/chatterbox/models/s3gen/utils/mask.py](src/chatterbox/models/s3gen/utils/mask.py)

</details>



## Purpose and Scope

This document details the flow matching implementation used in S3Gen to generate mel-spectrograms from speech tokens. Flow matching is a generative modeling technique that learns to transform simple noise distributions into complex target distributions through ordinary differential equations (ODEs). The implementation provides both training loss computation and inference-time generation with classifier-free guidance (CFG).

Chatterbox uses a conditional flow matching approach where the velocity field is conditioned on encoder outputs, speaker embeddings, and optional context. It also includes support for a "MeanFlow" (intmeanflow) variant used in the Turbo model for accelerated inference.

For the broader S3Gen architecture and pipeline, see [S3Gen Overview and Pipeline](5.1). For details on the decoder architecture that uses this flow matching system, see [CausalMaskedDiffWithXvec Decoder](5.3).

## Flow Matching Fundamentals

Flow matching learns a vector field that defines trajectories from noise to data. Unlike discrete-step diffusion models, flow matching uses continuous-time ODEs and can be solved with standard ODE solvers. The core idea is to learn a velocity field $v_\theta(x_t, t)$ such that:

$$\frac{dx_t}{dt} = v_\theta(x_t, t, \mu)$$

where $x_t$ interpolates between noise $x_0 \sim \mathcal{N}(0, I)$ at $t=0$ and data $x_1$ at $t=1$, conditioned on encoder output $\mu$.

The interpolation used in Chatterbox is:
$$x_t = (1 - (1 - \sigma_{min}) \cdot t) \cdot z + t \cdot x_1$$

where $z$ is Gaussian noise and $\sigma_{min}$ prevents the path from collapsing to a point at $t=1$ [src/chatterbox/models/s3gen/matcha/flow_matching.py:109-110]().

Sources: [src/chatterbox/models/s3gen/flow_matching.py:147-186](), [src/chatterbox/models/s3gen/matcha/flow_matching.py:84-116]()

## Class Hierarchy and Code Entities

The flow matching logic is structured as a hierarchy of classes, building from a base implementation to a causal version used in the TTS pipeline.

```mermaid
graph TB
    subgraph "Natural Language Space"
        BaseFlow["Base Flow Matching"]
        CondFlow["Conditional Flow Matching"]
        CausalFlow["Causal Flow Matching"]
    end

    subgraph "Code Entity Space"
        BASECFM["class BASECFM<br/>src/chatterbox/models/s3gen/matcha/flow_matching.py"]
        ConditionalCFM["class ConditionalCFM<br/>src/chatterbox/models/s3gen/flow_matching.py"]
        CausalConditionalCFM["class CausalConditionalCFM<br/>src/chatterbox/models/s3gen/flow_matching.py"]
        
        BASECFM -- "Inherited by" --> ConditionalCFM
        ConditionalCFM -- "Inherited by" --> CausalConditionalCFM
        
        Estimator["self.estimator<br/>(Neural Network Decoder)"]
        Solver["self.solve_euler()<br/>(ODE Solver)"]
        
        ConditionalCFM --> Estimator
        ConditionalCFM --> Solver
    end

    BaseFlow -.-> BASECFM
    CondFlow -.-> ConditionalCFM
    CausalFlow -.-> CausalConditionalCFM
```

**Diagram: Flow Matching Class Hierarchy and Code Mapping**

1.  **`BASECFM`**: Defined in `matcha.flow_matching`, it provides the basic `compute_loss` and a simple `solve_euler` implementation [src/chatterbox/models/s3gen/matcha/flow_matching.py:9-82]().
2.  **`ConditionalCFM`**: Extends the base class to include configuration for `training_cfg_rate` and `inference_cfg_rate` [src/chatterbox/models/s3gen/flow_matching.py:26-40]().
3.  **`CausalConditionalCFM`**: The primary implementation used in S3Gen, adding support for "MeanFlow" (intmeanflow) and handling `noised_mels` during training [src/chatterbox/models/s3gen/flow_matching.py:189-247]().

Sources: [src/chatterbox/models/s3gen/flow_matching.py:26-40](), [src/chatterbox/models/s3gen/flow_matching.py:189-194](), [src/chatterbox/models/s3gen/matcha/flow_matching.py:9-82]()

## Training Process and Loss

The `compute_loss` method calculates the Conditional Flow Matching loss.

```mermaid
graph LR
    [x1] -- "Target Mel" --> Interp
    [z] -- "Noise" --> Interp
    [t] -- "Timestep" --> Interp
    
    Interp["y = (1-(1-σ)t)z + tx1"] --> Estimator
    
    [mu] -- "Encoder Output" --> CFG_Drop["CFG Dropout<br/>(training_cfg_rate)"]
    CFG_Drop --> Estimator["estimator.forward()"]
    
    Estimator -- "Prediction" --> MSE["MSE Loss"]
    [u] -- "Target Velocity<br/>x1 - (1-σ)z" --> MSE
```

**Diagram: Flow Matching Loss Computation**

During training, the model predicts the velocity field $u$. A key feature is the `training_cfg_rate` (default 0.2), which randomly zeros out conditioning inputs (`mu`, `spks`, `cond`) to enable classifier-free guidance during inference [src/chatterbox/models/s3gen/flow_matching.py:178-182]().

Sources: [src/chatterbox/models/s3gen/flow_matching.py:147-186](), [src/chatterbox/models/s3gen/configs.py:3-10]()

## Inference and Euler Solver

Inference is performed by solving the ODE using the Euler method. The `solve_euler` implementation in `ConditionalCFM` is optimized for Classifier-Free Guidance (CFG).

### CFG Batched Inference
To compute CFG, the batch is duplicated (size `2 * B`). The first half receives full conditioning, while the second half receives zeroed-out conditioning [src/chatterbox/models/s3gen/flow_matching.py:127-133](). The results are then combined:
`dxdt = (1.0 + cfg_rate) * cond_dxdt - cfg_rate * uncond_dxdt` [src/chatterbox/models/s3gen/flow_matching.py:139]().

### Time Scheduling
If `t_scheduler` is set to `'cosine'`, the time span is transformed to $1 - \cos(t \cdot 0.5 \cdot \pi)$, which shifts the density of steps [src/chatterbox/models/s3gen/flow_matching.py:74-75]().

Sources: [src/chatterbox/models/s3gen/flow_matching.py:78-145](), [src/chatterbox/models/s3gen/flow_matching.py:74-75]()

## Turbo Model: MeanFlow (intmeanflow)

The Chatterbox Turbo model utilizes a variant called **MeanFlow** (integrated mean flow). This variant is designed for extremely low-step inference (often 1-2 steps).

### Implementation Details
- **`basic_euler`**: A simplified solver used when `meanflow=True`. It bypasses the CFG duplication logic for speed [src/chatterbox/models/s3gen/flow_matching.py:235-246]().
- **`get_intmeanflow_time_mixer`**: A utility used to initialize time-mixing layers with a diagonal identity matrix, as described in the "Integrated Mean Flow" research [src/chatterbox/models/s3gen/utils/intmeanflow.py:5-16]().
- **Integration**: In `CausalConditionalCFM.solve_euler`, if `meanflow` is active, the `r` parameter (next timestep) is passed to the estimator [src/chatterbox/models/s3gen/flow_matching.py:136]().

```mermaid
graph TD
    subgraph "Turbo Inference Path"
        Input[mu, mask, spks] --> BasicEuler["CausalConditionalCFM.basic_euler()"]
        BasicEuler --> Est["estimator.forward(..., r=next_t)"]
        Est --> Output[Generated Mel]
    end
    
    subgraph "Initialization"
        Linear[nn.Linear] --> DiagInit["get_intmeanflow_time_mixer()"]
        DiagInit --> Mixer[Diagonal Weight Matrix]
    end
```

**Diagram: Turbo MeanFlow Components**

Sources: [src/chatterbox/models/s3gen/flow_matching.py:227-246](), [src/chatterbox/models/s3gen/utils/intmeanflow.py:5-16]()

## Masking Utilities

Flow matching requires precise masking to handle variable-length sequences. These are provided in `src/chatterbox/models/s3gen/utils/mask.py`.

| Function | Purpose |
| :--- | :--- |
| `make_pad_mask` | Creates a boolean mask where `True` indicates a padded position [src/chatterbox/models/s3gen/utils/mask.py:167-180](). |
| `subsequent_chunk_mask` | Creates a mask for streaming/chunk-based attention in the encoder/decoder [src/chatterbox/models/s3gen/utils/mask.py:54-86](). |
| `add_optional_chunk_mask` | Applies dynamic or static chunk masks to input tensors [src/chatterbox/models/s3gen/utils/mask.py:89-164](). |

Sources: [src/chatterbox/models/s3gen/utils/mask.py:54-180]()

---

# Page: CausalMaskedDiffWithXvec Decoder

# CausalMaskedDiffWithXvec Decoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chatterbox/models/s3gen/decoder.py](src/chatterbox/models/s3gen/decoder.py)
- [src/chatterbox/models/s3gen/f0_predictor.py](src/chatterbox/models/s3gen/f0_predictor.py)
- [src/chatterbox/models/s3gen/flow.py](src/chatterbox/models/s3gen/flow.py)
- [src/chatterbox/models/s3gen/matcha/decoder.py](src/chatterbox/models/s3gen/matcha/decoder.py)
- [src/chatterbox/models/s3gen/matcha/transformer.py](src/chatterbox/models/s3gen/matcha/transformer.py)
- [src/chatterbox/models/s3gen/transformer/__init__.py](src/chatterbox/models/s3gen/transformer/__init__.py)
- [src/chatterbox/models/s3gen/transformer/attention.py](src/chatterbox/models/s3gen/transformer/attention.py)
- [src/chatterbox/models/s3gen/transformer/upsample_encoder.py](src/chatterbox/models/s3gen/transformer/upsample_encoder.py)

</details>



## Purpose and Scope

The `CausalMaskedDiffWithXvec` decoder is the core architecture of S3Gen's token-to-mel pipeline, responsible for converting discrete speech tokens into continuous mel-spectrograms. This module combines an encoder that upsamples speech token embeddings with a conditional flow matching decoder that generates mel-spectrograms conditioned on speaker embeddings (x-vectors) and reference audio features.

This page covers the internal architecture, training procedures, and inference behavior of the `CausalMaskedDiffWithXvec` class. It specifically details the integration of the **Matcha**-style transformer blocks and the **CAMPPlus** speaker embedding conditioning.

**Sources:** [src/chatterbox/models/s3gen/flow.py:43-199]()

---

## Architecture Overview

The `CausalMaskedDiffWithXvec` decoder consists of four primary components that transform speech tokens into mel-spectrograms:

| Component | Input | Output | Purpose |
|-----------|-------|--------|---------|
| `input_embedding` | Speech tokens (vocab 6561) | 512-dim embeddings | Convert discrete tokens to continuous representations [src/chatterbox/models/s3gen/flow.py:76]() |
| `encoder` (UpsampleConformerEncoder) | Token embeddings (25Hz) | Encoded features (50Hz) | Upsample by 2× to match mel frame rate [src/chatterbox/models/s3gen/flow.py:78-79]() |
| `spk_embed_affine_layer` | Speaker embeddings (192-dim) | Projected embeddings (80-dim) | Adapt speaker vectors for decoder conditioning [src/chatterbox/models/s3gen/flow.py:77]() |
| `decoder` (ConditionalDecoder) | Encoded features + conditions | Mel-spectrograms (80 bins) | Generate mels via conditional flow matching [src/chatterbox/models/s3gen/flow.py:80]() |

```mermaid
graph TB
    subgraph "Input Processing"
        SpeechTokens["Speech Tokens<br/>(B, T)<br/>vocab_size=6561"]
        SpeakerEmbed["Speaker Embedding<br/>(B, 192)<br/>from CAMPPlus"]
        PromptTokens["Prompt Tokens<br/>(B, P)<br/>reference audio"]
        PromptMels["Prompt Mels<br/>(B, 2P, 80)<br/>reference features"]
    end
    
    subgraph "CausalMaskedDiffWithXvec Module"
        InputEmbed["input_embedding<br/>nn.Embedding(6561, 512)"]
        SpeakerAffine["spk_embed_affine_layer<br/>nn.Linear(192, 80)"]
        
        subgraph "Encoder Stage"
            Encoder["encoder<br/>UpsampleConformerEncoder<br/>512 → 512<br/>Upsample 2×"]
            EncoderProj["encoder_proj<br/>nn.Linear(512, 80)"]
        end
        
        subgraph "Decoder Stage"
            Decoder["decoder<br/>ConditionalDecoder<br/>Flow Matching"]
        end
    end
    
    subgraph "Output"
        OutputMels["Output Mel-Spectrograms<br/>(B, 80, 2T)<br/>50Hz frame rate"]
    end
    
    SpeechTokens --> InputEmbed
    PromptTokens --> InputEmbed
    InputEmbed --> Encoder
    Encoder --> EncoderProj
    EncoderProj --> Decoder
    
    SpeakerEmbed --> SpeakerAffine
    SpeakerAffine --> Decoder
    
    PromptMels --> Decoder
    
    Decoder --> OutputMels
```

**Sources:** [src/chatterbox/models/s3gen/flow.py:43-84](), [src/chatterbox/models/s3gen/decoder.py:99-113]()

---

## Component Details

### Input Embedding Layer

The `input_embedding` converts discrete speech tokens into continuous 512-dimensional vectors. During inference, tokens are clamped to valid range before embedding: `torch.clamp(token, min=0)` to handle potential out-of-range indices safely.

**Sources:** [src/chatterbox/models/s3gen/flow.py:76](), [src/chatterbox/models/s3gen/flow.py:106](), [src/chatterbox/models/s3gen/flow.py:166]()

### Speaker Embedding Processing

Speaker embeddings (x-vectors) are normalized and projected before being passed to the decoder. This normalization ensures the conditioning signal is stable across different speakers.

**Processing Pipeline:**
1. **Normalization:** `F.normalize(embedding, dim=1)` - L2 normalization across feature dimension [src/chatterbox/models/s3gen/flow.py:101]().
2. **Projection:** `spk_embed_affine_layer` maps from 192-dim (CAMPPlus output) to 80-dim (mel feature dimension) [src/chatterbox/models/s3gen/flow.py:102]().

### Encoder Module

The encoder is an `UpsampleConformerEncoder` that performs semantic encoding and temporal upsampling. It utilizes `Upsample1D` layers to double the frame rate from 25Hz to 50Hz.

```mermaid
graph LR
    TokenEmbed["Token Embeddings<br/>(B, T, 512)<br/>25Hz"]
    ConfBlocks["Conformer Blocks<br/>(num_blocks=6)"]
    Upsample["Upsample1D<br/>Interpolation + Conv"]
    Projection["encoder_proj<br/>Linear(512, 80)"]
    Output["Encoded Features<br/>(B, 2T, 80)<br/>50Hz"]
    
    TokenEmbed --> ConfBlocks
    ConfBlocks --> Upsample
    Upsample --> Projection
    Projection --> Output
```

**Sources:** [src/chatterbox/models/s3gen/transformer/upsample_encoder.py:99-128](), [src/chatterbox/models/s3gen/transformer/upsample_encoder.py:37-64]()

---

## ConditionalDecoder and Matcha Components

The `ConditionalDecoder` serves as the vector field estimator for the Flow Matching process. It is built using specialized 1D causal blocks and transformer modules.

### Decoder Sub-modules

| Class | Purpose | Source |
|-------|---------|--------|
| `CausalConv1d` | Implements 1D convolution with manual padding to ensure causality. | [src/chatterbox/models/s3gen/decoder.py:72-98]() |
| `CausalResnetBlock1D` | Residual block using `CausalBlock1D` and `TimestepEmbedding` for flow time conditioning. | [src/chatterbox/models/s3gen/decoder.py:65-71]() |
| `BasicTransformerBlock` | A standard transformer block featuring Multi-Head Attention and FeedForward layers with `SnakeBeta` or `GELU` activations. | [src/chatterbox/models/s3gen/matcha/transformer.py:138-180]() |
| `SinusoidalPosEmb` | Generates sinusoidal embeddings for the flow timestep $t$. | [src/chatterbox/models/s3gen/matcha/decoder.py:14-29]() |

### Estimator Architecture

The `ConditionalDecoder` follows a U-Net inspired structure with `down_blocks`, `mid_blocks`, and `up_blocks`, but modified for 1D audio sequences.

1. **Timestep Processing:** The scalar time $t$ is embedded via `SinusoidalPosEmb` and processed through a `TimestepEmbedding` MLP [src/chatterbox/models/s3gen/decoder.py:124-130]().
2. **Feature Fusion:** The encoder output (`mu`), speaker embedding (`spks`), and prompt features (`cond`) are concatenated or added to form the conditioning context [src/chatterbox/models/s3gen/decoder.py:228-240]().
3. **Causal Processing:** Every convolution layer in the decoder uses `CausalConv1d` to ensure that generated mel frame $i$ only depends on frames $j \leq i$.

**Sources:** [src/chatterbox/models/s3gen/decoder.py:99-183]()

---

## Data Flow Through Inference

The inference process supports both standard flow matching and `meanflow` (deterministic) modes.

```mermaid
flowchart TB
    subgraph "Inputs"
        Token["token (B, T)"]
        PromptFeat["prompt_feat (B, 2P, 80)"]
        Embedding["embedding (B, 192)"]
    end
    
    subgraph "Preprocessing"
        Concat["Concatenate prompt + target tokens"]
        Normalize["F.normalize Speaker Embedding"]
        Affine["spk_embed_affine_layer Projection"]
    end
    
    subgraph "Encoding"
        EncForward["encoder.forward + Upsampling"]
        EncProj["encoder_proj to 80-dim"]
    end
    
    subgraph "Decoder (ConditionalDecoder)"
        DecFlow["decoder.inference<br/>ODE Solver (Euler)"]
        MeanFlow["Optional: intmeanflow<br/>Time Mixer"]
    end
    
    subgraph "Output"
        OutMel["Output Mel-Spectrograms (B, 80, 2T)"]
    end
    
    Token --> Concat
    Concat --> EncForward
    Embedding --> Normalize --> Affine
    EncForward --> EncProj --> DecFlow
    PromptFeat --> DecFlow
    Affine --> DecFlow
    DecFlow --> OutMel
```

**Sources:** [src/chatterbox/models/s3gen/flow.py:132-198](), [src/chatterbox/models/s3gen/decoder.py:255-270]()

---

## Training and Loss

### Loss Computation

The model is trained using the Conditional Flow Matching (CFM) objective.

1. **Ground Truth:** The `speech_feat` (mel-spectrogram) serves as the target $x_1$.
2. **Noise:** Gaussian noise $x_0$ is sampled.
3. **Vector Field:** The `ConditionalDecoder` predicts the vector field $v_t(x_t)$ that transforms $x_0$ to $x_1$ [src/chatterbox/models/s3gen/flow.py:121-128]().

### Random Conditioning Dropout

To support zero-shot generation without prompts, the training process randomly drops the conditioning features:
- With 50% probability, a random prefix (up to 30% of length) of the target mel is used as `cond`.
- Otherwise, `cond` is set to zeros.

**Sources:** [src/chatterbox/models/s3gen/flow.py:113-119]()

---

## Streaming Support

The `CausalMaskedDiffWithXvec` decoder implements a lookahead mechanism for streaming. 

- **Lookahead:** The `PreLookaheadLayer` in the encoder uses small kernel convolutions to capture future context [src/chatterbox/models/s3gen/transformer/upsample_encoder.py:66-96]().
- **Chunking:** During inference, if `finalize=False`, the model trims the last few frames (`pre_lookahead_len * token_mel_ratio`) to avoid boundary artifacts in the next chunk [src/chatterbox/models/s3gen/flow.py:170-171]().

**Sources:** [src/chatterbox/models/s3gen/flow.py:83](), [src/chatterbox/models/s3gen/flow.py:170-171]()

---

# Page: Text Processing and Tokenization

# Text Processing and Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chatterbox/models/s3gen/utils/mel.py](src/chatterbox/models/s3gen/utils/mel.py)
- [src/chatterbox/models/tokenizers/__init__.py](src/chatterbox/models/tokenizers/__init__.py)
- [src/chatterbox/models/tokenizers/tokenizer.py](src/chatterbox/models/tokenizers/tokenizer.py)

</details>



This document covers the text processing and tokenization components used throughout the Chatterbox TTS family. Text processing transforms raw input text into normalized strings suitable for tokenization, while tokenization converts these strings into integer token sequences that the T3 model can process. The system includes two tokenizer implementations: `EnTokenizer` for English-only models and `MTLTokenizer` for multilingual models with support for 23+ languages.

The text processing pipeline includes:
- Punctuation normalization (`punc_norm`)
- Language-agnostic tokenization (`EnTokenizer`) [src/chatterbox/models/tokenizers/tokenizer.py:20-53]()
- Language-specific text preprocessing (`MTLTokenizer`) [src/chatterbox/models/tokenizers/tokenizer.py:245-314]()
- Special character encoding (Chinese Cangjie, Japanese Hiragana, Korean Jamo, Hebrew diacritics, Russian stress marks)

For information about how these tokenizers integrate with the T3 model architecture, see page 4. For details about supported languages in the multilingual model, see page 3.2.

Sources: [src/chatterbox/models/tokenizers/tokenizer.py:1-314](), [src/chatterbox/models/tokenizers/__init__.py:1-1]()

## Tokenization Strategies

Chatterbox uses a combination of byte-level BPE (via the `tokenizers` library) and custom normalization functions. The system defines several special tokens for sequence control and handling unknown characters.

**Special Tokens and Constants**
| Token | Constant | Purpose |
|-------|----------|---------|
| `[START]` | `SOT` | Start of text sequence |
| `[STOP]` | `EOT` | End of text sequence |
| `[UNK]` | `UNK` | Unknown character fallback |
| `[SPACE]` | `SPACE` | Explicit space representation |

Sources: [src/chatterbox/models/tokenizers/tokenizer.py:11-16]()

### English Tokenization

The `EnTokenizer` class handles English text by replacing standard spaces with the `[SPACE]` token and utilizing a pre-trained `tokenizer.json` vocabulary.

**EnTokenizer Logic Flow**
```mermaid
graph TD
    input["Raw English Text"] --> replace["replace(' ', SPACE)"]
    replace --> encode["self.tokenizer.encode()"]
    encode --> ids["ids (Token IDs)"]
    ids --> tensor["torch.IntTensor().unsqueeze(0)"]
    tensor --> output["text_tokens"]
```

For details, see [English Tokenization](#6.1).

Sources: [src/chatterbox/models/tokenizers/tokenizer.py:20-42]()

## Multilingual Text Processing

The `MTLTokenizer` extends basic tokenization with complex language-specific normalization routines. This is necessary because many languages (like Chinese or Japanese) require decomposition or phonetic conversion before they can be effectively mapped to a shared vocabulary.

### Language-Specific Normalization

The system implements several specialized converters:
- **Japanese**: `hiragana_normalize` uses `pykakasi` to convert Kanji to Hiragana and decomposes characters using NFKD normalization [src/chatterbox/models/tokenizers/tokenizer.py:75-114]().
- **Chinese**: `ChineseCangjieConverter` converts characters into Cangjie codes, which represent the graphical decomposition of glyphs [src/chatterbox/models/tokenizers/tokenizer.py:157-242]().
- **Korean**: `korean_normalize` decomposes Hangul syllables into individual Jamo components (initial, medial, final) [src/chatterbox/models/tokenizers/tokenizer.py:136-154]().
- **Hebrew**: `add_hebrew_diacritics` adds vowel marks (niqqud) using the `dicta-onnx` library [src/chatterbox/models/tokenizers/tokenizer.py:117-133]().

**Multilingual Pipeline Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        ZH["Chinese Text"]
        JA["Japanese Text"]
        KO["Korean Text"]
    end

    subgraph "Code Entity Space"
        ZH --> CJ["ChineseCangjieConverter.__call__"]
        JA --> HN["hiragana_normalize"]
        KO --> KN["korean_normalize"]
        
        CJ --> MTLT["MTLTokenizer.encode"]
        HN --> MTLT
        KN --> MTLT
    end
```

For details, see [Multilingual Text Processing](#6.2).

Sources: [src/chatterbox/models/tokenizers/tokenizer.py:75-242]()

## Audio Tokenization

While text processing handles the input side, the system also utilizes an `S3Tokenizer` for the speech side of the pipeline. This tokenizer is responsible for converting raw audio waveforms into discrete speech tokens that the T3 model learns to predict.

The audio processing involves:
- **Mel-Spectrogram Extraction**: Converting audio to frequency domain representations using `mel_spectrogram` [src/chatterbox/models/s3gen/utils/mel.py:36-85]().
- **Token Quantization**: Mapping features to discrete indices in the speech vocabulary.

For details on how audio tokens are generated and decoded back to sound, see [Multilingual Text Processing](#6.2) and the S3Gen documentation in page 5.

Sources: [src/chatterbox/models/s3gen/utils/mel.py:36-85]()

---

# Page: English Tokenization

# English Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chatterbox/models/s3gen/utils/mel.py](src/chatterbox/models/s3gen/utils/mel.py)
- [src/chatterbox/models/tokenizers/__init__.py](src/chatterbox/models/tokenizers/__init__.py)
- [src/chatterbox/models/tokenizers/tokenizer.py](src/chatterbox/models/tokenizers/tokenizer.py)

</details>



This page documents the English tokenization system used by the original `ChatterboxTTS` model. The system consists of the `EnTokenizer` class, text normalization utilities, and a vocabulary of 704 tokens that converts English text into discrete token IDs for the T3 model.

For multilingual text processing including language-specific preprocessing for 23 languages, see [Multilingual Text Processing](#6.2). For details on how the T3 model consumes these tokens, see [T3 Model Overview and Components](#4.1).

## Overview

The English tokenization pipeline transforms raw text input into sequences of integer token IDs that the T3 model can process. The pipeline consists of three main stages:

**Pipeline Flow: Text → Normalization → Encoding → Token IDs**

```mermaid
flowchart LR
    RawText["Raw Text Input"]
    PuncNorm["punc_norm()<br/>Text Normalization"]
    SpaceReplace["Space Token<br/>Replacement"]
    TokenizerEncode["tokenizers.Tokenizer<br/>encode()"]
    TokenIDs["Token IDs<br/>(IntTensor)"]
    
    RawText --> PuncNorm
    PuncNorm --> SpaceReplace
    SpaceReplace --> TokenizerEncode
    TokenizerEncode --> TokenIDs
    
    PuncNorm -.implements.- PuncNormFn["punc_norm() function<br/>src/chatterbox/tts.py:22-61"]
    SpaceReplace -.implements.- EncoderMethod["EnTokenizer.encode()<br/>src/chatterbox/models/tokenizers/tokenizer.py:35-42"]
    TokenizerEncode -.uses.- VocabFile["tokenizer.json<br/>704 vocab size"]
```

**Sources:** [src/chatterbox/tts.py:22-61](), [src/chatterbox/models/tokenizers/tokenizer.py:20-53]()

## Special Tokens

The English tokenizer uses eight special tokens defined in the vocabulary. These tokens serve specific roles during encoding, decoding, and model processing.

| Token | Symbol | Purpose | Usage |
|-------|--------|---------|-------|
| Start of Text | `[START]` | Marks sequence beginning | Added before text tokens in T3 input |
| End of Text | `[STOP]` | Marks sequence ending | Added after text tokens in T3 input |
| Unknown | `[UNK]` | Replaces out-of-vocabulary chars | Handled during encoding |
| Space | `[SPACE]` | Represents whitespace | Replaces all spaces before encoding |
| Padding | `[PAD]` | Batch padding | Not used in inference |
| Separator | `[SEP]` | Sequence separation | Reserved |
| Classifier | `[CLS]` | Classification tasks | Reserved |
| Mask | `[MASK]` | Masked language modeling | Reserved |

The `SOT` and `EOT` tokens are explicitly verified during tokenizer initialization via `check_vocabset_sot_eot()` [src/chatterbox/models/tokenizers/tokenizer.py:25-28](). The tokenizer will raise an assertion error if these critical tokens are missing from the vocabulary.

**Sources:** [src/chatterbox/models/tokenizers/tokenizer.py:11-16](), [src/chatterbox/models/tokenizers/tokenizer.py:25-28]()

## EnTokenizer Class

The `EnTokenizer` class provides the core tokenization functionality using the HuggingFace `tokenizers` library. It wraps a pre-trained tokenizer loaded from a JSON vocabulary file.

```mermaid
classDiagram
    class EnTokenizer {
        +Tokenizer tokenizer
        +__init__(vocab_file_path)
        +check_vocabset_sot_eot()
        +text_to_tokens(text: str) torch.IntTensor
        +encode(txt: str) list~int~
        +decode(seq) str
    }
    
    class Tokenizer {
        <<from tokenizers library>>
        +from_file(path)
        +get_vocab()
        +encode(text)
        +decode(ids)
    }
    
    class ChatterboxTTS {
        +EnTokenizer tokenizer
        +generate(text, ...)
    }
    
    EnTokenizer --> Tokenizer : "wraps"
    ChatterboxTTS --> EnTokenizer : "uses"
    
    note for EnTokenizer "Vocabulary: 704 tokens\nFile: tokenizer.json\nFormat: HuggingFace tokenizers JSON"
```

### Initialization

The tokenizer is initialized with a path to a `tokenizer.json` file [src/chatterbox/models/tokenizers/tokenizer.py:21-23]():

```python
tokenizer = EnTokenizer("/path/to/tokenizer.json")
```

In the `ChatterboxTTS` class, this occurs during model loading [src/chatterbox/tts.py:157-159]():
- From local: `EnTokenizer(str(ckpt_dir / "tokenizer.json"))`
- From pretrained: Downloaded from HuggingFace Hub `ResembleAI/chatterbox`

### Key Methods

**`text_to_tokens(text: str) -> torch.IntTensor`**

The main entry point that converts text to a 2D tensor of token IDs [src/chatterbox/models/tokenizers/tokenizer.py:30-33]():
- Input: Raw text string
- Output: `torch.IntTensor` of shape `(1, num_tokens)`
- Internally calls `encode()` and wraps result in a tensor

**`encode(txt: str) -> list[int]`**

Performs the actual encoding [src/chatterbox/models/tokenizers/tokenizer.py:35-42]():
1. Replaces all space characters with `[SPACE]` token
2. Calls the underlying `tokenizers.Tokenizer.encode()`
3. Returns list of integer token IDs

**`decode(seq) -> str`**

Converts token IDs back to text [src/chatterbox/models/tokenizers/tokenizer.py:44-53]():
1. Accepts `torch.Tensor` or numpy array
2. Calls `tokenizers.Tokenizer.decode()`
3. Removes internal spaces
4. Replaces `[SPACE]` tokens with spaces
5. Removes `[STOP]` and `[UNK]` tokens
6. Returns cleaned text string

**Sources:** [src/chatterbox/models/tokenizers/tokenizer.py:20-53](), [src/chatterbox/tts.py:157-159]()

## Text Normalization with punc_norm

The `punc_norm()` function preprocesses text before tokenization to ensure consistent formatting and handle common issues from LLM-generated text [src/chatterbox/tts.py:22-61]().

```mermaid
flowchart TD
    Input["Raw Text"]
    EmptyCheck{"Text Length == 0?"}
    DefaultText["Return default:<br/>'You need to add<br/>some text for me<br/>to talk.'"]
    
    Capitalize["Capitalize first<br/>letter if lowercase"]
    CollapseSpace["Collapse multiple<br/>spaces to single"]
    ReplacePunc["Replace uncommon<br/>punctuation"]
    TrimSpace["Trim trailing spaces"]
    CheckEnding{"Has sentence<br/>ending punctuation?"}
    AddPeriod["Add period '.'"]
    Output["Normalized Text"]
    
    Input --> EmptyCheck
    EmptyCheck -->|Yes| DefaultText
    EmptyCheck -->|No| Capitalize
    Capitalize --> CollapseSpace
    CollapseSpace --> ReplacePunc
    ReplacePunc --> TrimSpace
    TrimSpace --> CheckEnding
    CheckEnding -->|No| AddPeriod
    CheckEnding -->|Yes| Output
    AddPeriod --> Output
    DefaultText --> Output
```

### Normalization Rules

The function applies the following transformations [src/chatterbox/tts.py:22-61]():

**1. Empty Text Handling**
- Returns default message: `"You need to add some text for me to talk."`

**2. Capitalization**
- Capitalizes the first letter if lowercase

**3. Whitespace Normalization**
- Collapses multiple consecutive spaces to single space
- Removes trailing spaces

**4. Punctuation Replacement**

| Original | Replacement | Reason |
|----------|-------------|--------|
| `...` | `, ` | Ellipsis to comma |
| `…` | `, ` | Unicode ellipsis |
| `:` | `,` | Colon to comma |
| ` - ` | `, ` | Spaced dash to comma |
| `;` | `, ` | Semicolon to comma |
| `—` | `-` | Em dash to hyphen |
| `–` | `-` | En dash to hyphen |
| ` ,` | `,` | Remove space before comma |
| `"` or `"` | `"` | Normalize quotes |
| `'` or `'` | `'` | Normalize apostrophes |

**5. Sentence Ending**
- Checks if text ends with: `.`, `!`, `?`, `-`, or `,`
- Appends `.` if no ending punctuation present

### Usage in ChatterboxTTS

The normalization is applied automatically before tokenization in the `generate()` method [src/chatterbox/tts.py:234]():

```python
text = punc_norm(text)
text_tokens = self.tokenizer.text_to_tokens(text).to(self.device)
```

**Sources:** [src/chatterbox/tts.py:22-61](), [src/chatterbox/tts.py:234]()

## Encoding and Decoding Process

The encoding and decoding processes handle the bidirectional transformation between text and token IDs, with special handling for the `[SPACE]` token.

```mermaid
flowchart TB
    subgraph Encoding["Encoding Process"]
        E1["Input Text:<br/>'Hello world'"]
        E2["Replace spaces<br/>with [SPACE]"]
        E3["Text:<br/>'Hello[SPACE]world'"]
        E4["tokenizer.encode()"]
        E5["Token IDs:<br/>[234, 45, 678]"]
    end
    
    subgraph Decoding["Decoding Process"]
        D1["Token IDs:<br/>[234, 45, 678]"]
        D2["tokenizer.decode()"]
        D3["Text with artifacts:<br/>'Hello [SPACE] world'"]
        D4["Remove internal spaces"]
        D5["Replace [SPACE]<br/>with actual space"]
        D6["Remove special tokens<br/>([STOP], [UNK])"]
        D7["Clean Text:<br/>'Hello world'"]
    end
    
    E1 --> E2 --> E3 --> E4 --> E5
    D1 --> D2 --> D3 --> D4 --> D5 --> D6 --> D7
```

### Space Token Handling

The tokenizer uses `[SPACE]` as a special token to represent whitespace because:
1. Spaces are common and need consistent representation
2. The underlying vocabulary treats spaces as token delimiters
3. This approach ensures deterministic encoding/decoding

The transformation sequence [src/chatterbox/models/tokenizers/tokenizer.py:39-50]():

**Encoding:**
```
"Hello world" → "Hello[SPACE]world" → encode() → [id1, id2, id3]
```

**Decoding:**
```
[id1, id2, id3] → decode() → "Hello [SPACE] world" → remove spaces → 
"Hello[SPACE]world" → replace [SPACE] → "Hello world"
```

**Sources:** [src/chatterbox/models/tokenizers/tokenizer.py:35-53]()

## Integration with ChatterboxTTS

The `EnTokenizer` integrates into the `ChatterboxTTS` pipeline at the text-to-token conversion stage, between text normalization and T3 model inference.

```mermaid
flowchart LR
    subgraph Input
        Text["Text Input"]
        Audio["Reference Audio"]
    end
    
    subgraph TextProcessing["Text Processing (EnTokenizer)"]
        PuncNorm["punc_norm()<br/>Normalization"]
        TextToTokens["tokenizer.text_to_tokens()<br/>Encoding"]
        AddSOT["Add [START] token<br/>F.pad(..., value=sot)"]
        AddEOT["Add [STOP] token<br/>F.pad(..., value=eot)"]
    end
    
    subgraph T3Processing["T3 Model"]
        T3Inference["t3.inference()<br/>Text Tokens → Speech Tokens"]
    end
    
    subgraph AudioProcessing
        VE["VoiceEncoder<br/>Speaker Embedding"]
        S3Tok["S3Tokenizer<br/>Speech Tokens"]
    end
    
    Text --> PuncNorm
    PuncNorm --> TextToTokens
    TextToTokens --> AddSOT
    AddSOT --> AddEOT
    AddEOT --> T3Inference
    
    Audio --> VE
    Audio --> S3Tok
    VE --> T3Inference
    S3Tok --> T3Inference
```

### Token Sequence Format

The T3 model expects text tokens in the following format [src/chatterbox/tts.py:240-243]():

```
[START] <token_1> <token_2> ... <token_n> [STOP]
```

This is constructed using PyTorch's `F.pad()`:
1. Start token: `F.pad(text_tokens, (1, 0), value=sot)` - Prepend
2. Stop token: `F.pad(text_tokens, (0, 1), value=eot)` - Append

The `sot` and `eot` values come from `T3Config` [src/chatterbox/tts.py:240-241]():
- `sot = self.t3.hp.start_text_token`
- `eot = self.t3.hp.stop_text_token`

### Classifier-Free Guidance (CFG)

When CFG is enabled (`cfg_weight > 0.0`), the text tokens are duplicated [src/chatterbox/tts.py:237-238]():

```python
if cfg_weight > 0.0:
    text_tokens = torch.cat([text_tokens, text_tokens], dim=0)
```

This creates two identical sequences for conditional and unconditional generation, which are later combined during inference. See [T3 Inference and Generation](#4.3) for details on CFG implementation.

**Sources:** [src/chatterbox/tts.py:233-255](), [src/chatterbox/tts.py:240-243]()

## Vocabulary Structure

The English tokenizer uses a vocabulary file (`tokenizer.json`) with 704 total tokens. This vocabulary is loaded using the HuggingFace `tokenizers` library format.

### Vocabulary Composition

```mermaid
graph TB
    Vocab["tokenizer.json<br/>704 Total Tokens"]
    
    Special["Special Tokens<br/>8 tokens"]
    Characters["Character Tokens<br/>~50 tokens"]
    Subwords["Subword Units<br/>~646 tokens"]
    
    Vocab --> Special
    Vocab --> Characters
    Vocab --> Subwords
    
    Special --> SOT["[START]"]
    Special --> EOT["[STOP]"]
    Special --> UNK["[UNK]"]
    Special --> SPACE["[SPACE]"]
    Special --> Others["[PAD], [SEP],<br/>[CLS], [MASK]"]
    
    Characters --> Letters["a-z, A-Z"]
    Characters --> Digits["0-9"]
    Characters --> Punc["Punctuation"]
    
    Subwords --> Common["Common bigrams<br/>and trigrams"]
    Subwords --> Frequent["Frequent word<br/>fragments"]
```

### Vocabulary Loading

The vocabulary is loaded during tokenizer initialization [src/chatterbox/models/tokenizers/tokenizer.py:22]():

```python
self.tokenizer: Tokenizer = Tokenizer.from_file(vocab_file_path)
```

The `Tokenizer.from_file()` method expects a JSON file following the HuggingFace tokenizers format, which includes:
- Token to ID mappings
- Tokenization algorithm (likely BPE or WordPiece)
- Special token configurations
- Normalization and pre-tokenization rules

### Vocabulary Access

The vocabulary dictionary can be accessed via `get_vocab()` [src/chatterbox/models/tokenizers/tokenizer.py:26]():

```python
voc = self.tokenizer.get_vocab()  # Returns dict[str, int]
```

This returns a dictionary mapping token strings to their integer IDs, used internally for special token validation.

**Sources:** [src/chatterbox/models/tokenizers/tokenizer.py:21-28]()

## Comparison with Multilingual Tokenizer

The English tokenizer differs significantly from `MTLTokenizer` used in the multilingual model:

| Feature | EnTokenizer | MTLTokenizer |
|---------|-------------|--------------|
| Vocabulary Size | 704 tokens | 2454 tokens |
| Language Support | English only | 23 languages |
| Language-Specific Processing | None | Chinese Cangjie, Japanese Hiragana, Hebrew diacritics, Korean Jamo, Russian stress marks |
| Language Tokens | None | Prepends `[language_id]` token |
| Text Preprocessing | Simple space replacement | NFKD normalization, lowercase, language-specific transforms |
| Usage | `ChatterboxTTS` (original) | `ChatterboxMultilingualTTS` |

Both tokenizers share the same special tokens (`[START]`, `[STOP]`, `[UNK]`, `[SPACE]`) and implement similar `encode()`/`decode()` interfaces, but `MTLTokenizer` adds extensive language-specific preprocessing logic not present in `EnTokenizer`.

For detailed information on multilingual tokenization, see [Multilingual Text Processing](#6.2).

**Sources:** [src/chatterbox/models/tokenizers/tokenizer.py:20-53](), [src/chatterbox/models/tokenizers/tokenizer.py:256-313]()

---

# Page: Multilingual Text Processing

# Multilingual Text Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chatterbox/models/s3tokenizer/__init__.py](src/chatterbox/models/s3tokenizer/__init__.py)
- [src/chatterbox/models/s3tokenizer/s3tokenizer.py](src/chatterbox/models/s3tokenizer/s3tokenizer.py)
- [src/chatterbox/models/tokenizers/tokenizer.py](src/chatterbox/models/tokenizers/tokenizer.py)

</details>



## Purpose and Scope

This page documents the multilingual text processing subsystem that handles tokenization and language-specific preprocessing for the ChatterboxMultilingualTTS model. It covers the `MTLTokenizer` class, language-specific normalization functions (Cangjie, Hiragana, Jamo, etc.), and the `S3Tokenizer` used for audio-to-speech tokenization.

For English-only tokenization, see Section 6.1. For T3 model architecture that consumes these tokens, see Section 4.

## Overview

The multilingual text processing system transforms raw text input in any of 23 supported languages into token sequences. Unlike the English-only pipeline, the multilingual system uses an expanded vocabulary of 2454 tokens and applies sophisticated linguistic transformations (like phonetic decomposition) before encoding.

The system consists of:
- **MTLTokenizer**: Main class orchestrating preprocessing and tokenization [src/chatterbox/models/tokenizers/tokenizer.py:256-256]().
- **Language-specific preprocessors**: Specialized converters for Chinese, Japanese, Hebrew, Korean, and Russian [src/chatterbox/models/tokenizers/tokenizer.py:65-253]().
- **S3Tokenizer**: A speech tokenizer that converts 16kHz audio into discrete speech tokens at 25Hz [src/chatterbox/models/s3tokenizer/s3tokenizer.py:22-22]().

Sources: [src/chatterbox/models/tokenizers/tokenizer.py:256-314](), [src/chatterbox/models/s3tokenizer/s3tokenizer.py:15-126]()

## Text Processing Pipeline

The pipeline follows a structured flow from raw text to tensorized IDs.

```mermaid
flowchart TB
    Input["Raw Text Input"]
    LangID["Language ID (e.g., 'zh')"]
    
    Preprocess["MTLTokenizer.preprocess_text()<br/>• lowercase (optional)<br/>• NFKD normalize (optional)"]
    
    LangSwitch{"language_id?"}
    
    Chinese["ChineseCangjieConverter<br/>• Character → Cangjie codes<br/>• Format: [cj_X] tokens"]
    
    Japanese["hiragana_normalize()<br/>• Kanji → Hiragana<br/>• Katakana preserved"]
    
    Hebrew["add_hebrew_diacritics()<br/>• Add nikud marks"]
    
    Korean["korean_normalize()<br/>• Syllable → Jamo decomposition"]
    
    Russian["add_russian_stress()<br/>• Add stress marks (́)"]
    
    Other["Pass through"]
    
    LangToken["Prepend language token<br/>[{language_id}]"]
    
    SpaceReplace["Replace ' ' with [SPACE]"]
    
    HFTokenizer["Tokenizer.from_file()<br/>Vocab size: 2454"]
    
    TokenIDs["torch.IntTensor"]
    
    Input --> Preprocess
    LangID --> LangSwitch
    Preprocess --> LangSwitch
    
    LangSwitch -->|"zh"| Chinese
    LangSwitch -->|"ja"| Japanese
    LangSwitch -->|"he"| Hebrew
    LangSwitch -->|"ko"| Korean
    LangSwitch -->|"ru"| Russian
    LangSwitch -->|"other"| Other
    
    Chinese --> LangToken
    Japanese --> LangToken
    Hebrew --> LangToken
    Korean --> LangToken
    Russian --> LangToken
    Other --> LangToken
    
    LangToken --> SpaceReplace
    SpaceReplace --> HFTokenizer
    HFTokenizer --> TokenIDs
```

Sources: [src/chatterbox/models/tokenizers/tokenizer.py:285-305](), [src/chatterbox/models/tokenizers/tokenizer.py:307-314]()

## Language-Specific Preprocessing

### Chinese: Cangjie Encoding
The `ChineseCangjieConverter` transforms Chinese characters into Cangjie codes, which represent characters by their visual components. It uses `spacy_pkuseg` for segmentation [src/chatterbox/models/tokenizers/tokenizer.py:191-197]().
- **Mapping**: Loaded from `Cangjie5_TC.json` via HuggingFace [src/chatterbox/models/tokenizers/tokenizer.py:167-189]().
- **Encoding**: Converts characters (category "Lo") into sequences like `[cj_j][cj_k]` followed by a separator `[cj_.]` [src/chatterbox/models/tokenizers/tokenizer.py:199-235]().

### Japanese: Hiragana Normalization
The `hiragana_normalize` function converts Kanji to Hiragana using `pykakasi` while preserving Katakana [src/chatterbox/models/tokenizers/tokenizer.py:75-110](). It identifies Kanji in the range `19968-40959` and Katakana in `12449-12538` [src/chatterbox/models/tokenizers/tokenizer.py:65-72]().

### Korean: Jamo Decomposition
`korean_normalize` decomposes Hangul syllables into constituent Jamo characters (initial, medial, and final consonants/vowels) [src/chatterbox/models/tokenizers/tokenizer.py:136-154]().
- **Range**: `0xAC00` to `0xD7AF`.
- **Logic**: Uses the Hangul decomposition formula to calculate Jamo offsets [src/chatterbox/models/tokenizers/tokenizer.py:144-150]().

### Hebrew and Russian
- **Hebrew**: `add_hebrew_diacritics` uses `dicta_onnx` to add phonetic nikud marks [src/chatterbox/models/tokenizers/tokenizer.py:117-133]().
- **Russian**: `add_russian_stress` uses `russian_text_stresser` to insert acute accents (U+0301) for correct pronunciation [src/chatterbox/models/tokenizers/tokenizer.py:237-253]().

Sources: [src/chatterbox/models/tokenizers/tokenizer.py:65-253]()

## Audio Tokenization: S3Tokenizer

The `S3Tokenizer` class is responsible for converting raw audio into discrete speech tokens. This is used to create the "Speech Space" targets that the T3 model learns to predict.

### Technical Specifications
- **Input Sample Rate**: 16,000 Hz (`S3_SR`) [src/chatterbox/models/s3tokenizer/s3tokenizer.py:15-15]().
- **Token Rate**: 25 tokens per second (`S3_TOKEN_RATE`) [src/chatterbox/models/s3tokenizer/s3tokenizer.py:18-18]().
- **Vocabulary Size**: 6561 (`SPEECH_VOCAB_SIZE`) [src/chatterbox/models/s3tokenizer/s3tokenizer.py:19-19]().
- **Special Tokens**: `SOS` (Start of Speech) is index 6561, `EOS` (End of Speech) is index 6562 [src/chatterbox/models/s3tokenizer/__init__.py:11-12]().

### Processing Logic
1. **Mel Spectrogram**: Computes log-Mel features using a 400-point FFT and 160-point hop [src/chatterbox/models/s3tokenizer/s3tokenizer.py:38-52]().
2. **Padding**: Audios are padded to multiples of 40ms to ensure integer token counts [src/chatterbox/models/s3tokenizer/s3tokenizer.py:54-76]().
3. **Quantization**: The `quantize` method (inherited from `S3TokenizerV2`) converts Mel frames into discrete token IDs [src/chatterbox/models/s3tokenizer/s3tokenizer.py:122-122]().

Sources: [src/chatterbox/models/s3tokenizer/s3tokenizer.py:1-126](), [src/chatterbox/models/s3tokenizer/__init__.py:1-31]()

## Code Entity Reference

The following diagram maps the high-level processing concepts to the specific classes and functions in the codebase.

```mermaid
graph TD
    subgraph "Text Domain"
        MTL["MTLTokenizer<br/>(tokenizer.py)"]
        Cangjie["ChineseCangjieConverter<br/>(tokenizer.py)"]
        Hira["hiragana_normalize<br/>(tokenizer.py)"]
        Jamo["korean_normalize<br/>(tokenizer.py)"]
    end

    subgraph "Audio Domain"
        S3T["S3Tokenizer<br/>(s3tokenizer.py)"]
        DropInv["drop_invalid_tokens<br/>(s3tokenizer/__init__.py)"]
    end

    subgraph "Integration"
        MTL_TTS["ChatterboxMultilingualTTS<br/>(mtl_tts.py)"]
        Punc["punc_norm<br/>(mtl_tts.py)"]
    end

    MTL_TTS -- calls --> Punc
    MTL_TTS -- calls --> MTL
    MTL -- uses --> Cangjie
    MTL -- uses --> Hira
    MTL -- uses --> Jamo
    S3T -- produces --> SpeechTokens["Speech Tokens<br/>(6561 vocab)"]
    DropInv -- filters --> SpeechTokens
```

Sources: [src/chatterbox/models/tokenizers/tokenizer.py:157-314](), [src/chatterbox/models/s3tokenizer/s3tokenizer.py:22-126](), [src/chatterbox/mtl_tts.py:1-302]()

### Key Token Constants
The following special tokens are used to structure the input and output sequences:

| Token | File Path | Usage |
|-------|-----------|-------|
| `SOT` | `tokenizer.py:12` | Start of Text [START] |
| `EOT` | `tokenizer.py:13` | End of Text [STOP] |
| `SPACE`| `tokenizer.py:15` | Explicit space [SPACE] |
| `SOS` | `s3tokenizer/__init__.py:11` | Start of Speech (6561) |
| `EOS` | `s3tokenizer/__init__.py:12` | End of Speech (6562) |

Sources: [src/chatterbox/models/tokenizers/tokenizer.py:11-16](), [src/chatterbox/models/s3tokenizer/__init__.py:11-12]()

---

# Page: Voice Encoder

# Voice Encoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chatterbox/models/voice_encoder/__init__.py](src/chatterbox/models/voice_encoder/__init__.py)
- [src/chatterbox/models/voice_encoder/config.py](src/chatterbox/models/voice_encoder/config.py)
- [src/chatterbox/models/voice_encoder/melspec.py](src/chatterbox/models/voice_encoder/melspec.py)
- [src/chatterbox/models/voice_encoder/voice_encoder.py](src/chatterbox/models/voice_encoder/voice_encoder.py)

</details>



The Voice Encoder is a critical subsystem in the Chatterbox pipeline responsible for extracting speaker-specific characteristics from reference audio. It produces a fixed-length vector, known as a speaker embedding (or d-vector), which enables zero-shot voice cloning across all TTS model variants. By encoding the unique vocal identity of a speaker, the system can synthesize new speech that matches the target voice without requiring model fine-tuning.

### Overview of Speaker Embedding Extraction

The process begins by converting raw audio into a mel-spectrogram. This spectrogram is then processed by a multi-layer LSTM network that captures temporal patterns in the voice. Because reference audio can vary in length, the encoder uses a "sliding window" approach, breaking the audio into partial utterances, computing embeddings for each, and then aggregating them into a single robust speaker representation.

The following diagram illustrates the flow from raw audio to the final embedding used by the T3 and S3Gen models.

**Voice Encoder Data Flow**
```mermaid
graph TD
    subgraph "Audio Processing"
        A["Raw Audio (Wav)"] --> B["preemphasis()"]
        B --> C["melspectrogram()"]
    end

    subgraph "Embedding Extraction [VoiceEncoder]"
        C --> D["stride_as_partials()"]
        D --> E["VoiceEncoder.forward()"]
        E --> F["LSTM Layers (3-layer)"]
        F --> G["Linear Projection (proj)"]
        G --> H["L2 Normalization"]
    end

    subgraph "System Integration"
        H --> I["speaker_emb (256-dim)"]
        I --> J["T3Cond / S3Gen"]
    end
```
Sources: [src/chatterbox/models/voice_encoder/voice_encoder.py:119-160](), [src/chatterbox/models/voice_encoder/melspec.py:26-51]()

---

## 7.1 VoiceEncoder Architecture

The `VoiceEncoder` class implements a deep LSTM-based architecture designed to extract discriminative speaker features. It typically operates on 40-channel mel-spectrograms and outputs a 256-dimensional embedding. The architecture is optimized for "partial utterances," allowing it to handle variable-length input by processing overlapping windows of audio frames.

### Key Components:
*   **Feature Extraction**: Uses `melspectrogram` to transform waveforms into frequency-domain representations [src/chatterbox/models/voice_encoder/melspec.py:26-51]().
*   **LSTM Backbone**: A 3-layer LSTM that processes the sequence of mel frames [src/chatterbox/models/voice_encoder/voice_encoder.py:126-128]().
*   **Temporal Aggregation**: Functions like `get_num_wins` and `stride_as_partials` manage how long audio sequences are sliced into segments compatible with the LSTM [src/chatterbox/models/voice_encoder/voice_encoder.py:54-116]().
*   **Normalization**: The final output is L2-normalized to ensure embeddings lie on a hypersphere, which is standard for cosine-similarity based speaker verification systems [src/chatterbox/models/voice_encoder/voice_encoder.py:160-160]().

For details, see [VoiceEncoder Architecture](#7.1).

**Sources:** [src/chatterbox/models/voice_encoder/voice_encoder.py:119-134](), [src/chatterbox/models/voice_encoder/config.py:1-18]()

---

## 7.2 VoiceEncoder Configuration and Integration

The behavior of the voice encoder is governed by the `VoiceEncConfig` class, which defines audio preprocessing parameters (sample rate, hop size) and model hyperparameters (hidden dimensions, embedding size). These embeddings are integrated into the broader TTS pipeline as a conditioning signal.

### Integration Points:
*   **T3 Integration**: The speaker embedding is passed into the `T3Cond` object, which provides the necessary context for the Transformer to generate speech tokens matching the target voice.
*   **Reference Audio Constraints**: The system often utilizes a reference length (e.g., `ENC_COND_LEN`) to ensure sufficient vocal data is present for a high-quality clone.
*   **Pipeline Flow**: In both standard TTS and Voice Conversion (VC) tasks, the `VoiceEncoder` acts as the initial "Identity" extractor before any synthesis occurs.

The following diagram maps the configuration entities to their functional roles in the codebase.

**Configuration to Code Entity Mapping**
```mermaid
classDiagram
    class VoiceEncConfig {
        +int num_mels
        +int speaker_embed_size
        +int ve_partial_frames
        +int sample_rate
    }
    class VoiceEncoder {
        +nn.LSTM lstm
        +nn.Linear proj
        +forward(mels)
        +inference(mels, mel_lens)
    }
    class MelspecUtils {
        +melspectrogram(wav, hp)
        +preemphasis(wav, hp)
    }
    
    VoiceEncoder --> VoiceEncConfig : uses
    MelspecUtils --> VoiceEncConfig : uses
    VoiceEncoder ..> MelspecUtils : calls
```
Sources: [src/chatterbox/models/voice_encoder/config.py:1-18](), [src/chatterbox/models/voice_encoder/voice_encoder.py:12-13]()

For details, see [VoiceEncoder Configuration and Integration](#7.2).

**Sources:** [src/chatterbox/models/voice_encoder/config.py:1-18](), [src/chatterbox/models/voice_encoder/voice_encoder.py:162-185]()

---

# Page: VoiceEncoder Architecture

# VoiceEncoder Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chatterbox/models/voice_encoder/melspec.py](src/chatterbox/models/voice_encoder/melspec.py)
- [src/chatterbox/models/voice_encoder/voice_encoder.py](src/chatterbox/models/voice_encoder/voice_encoder.py)

</details>



The `VoiceEncoder` is a specialized subsystem in Chatterbox designed to extract fixed-length speaker embeddings from variable-length reference audio. These embeddings, often referred to as d-vectors, represent the unique vocal characteristics of a speaker and are used for zero-shot voice cloning across all model variants, including `ChatterboxTurboTTS` and `ChatterboxVC`.

The architecture is based on a multi-layer LSTM network that processes mel-spectrogram features and produces a normalized embedding vector.

## Feature Extraction: Mel-Spectrogram

Before being processed by the LSTM, raw audio is converted into mel-spectrograms. This transformation is handled by utility functions that perform pre-emphasis, Short-Time Fourier Transform (STFT), and mel-scaling.

### Processing Pipeline
1.  **Pre-emphasis**: High-frequency components are boosted using a first-order FIR filter to improve the signal-to-noise ratio during processing [src/chatterbox/models/voice_encoder/melspec.py:19-23]().
2.  **STFT**: The audio is transformed into the frequency domain using `librosa.stft` with a specific window and hop size [src/chatterbox/models/voice_encoder/melspec.py:54-64]().
3.  **Mel Scaling**: The linear frequency scale is converted to the mel scale using a basis matrix [src/chatterbox/models/voice_encoder/melspec.py:8-16]().
4.  **Normalization**: Magnitudes are converted to decibels and optionally normalized to a $[0, 1]$ range [src/chatterbox/models/voice_encoder/melspec.py:43-49]().

**Sources:**
- [src/chatterbox/models/voice_encoder/melspec.py:8-64]()

## LSTM-Based Architecture

The `VoiceEncoder` class implements the core neural network. It is designed to take a batch of "partial utterances" (short segments of mel-spectrograms) and output a single L2-normalized embedding for each.

### Network Components
- **LSTM Backbone**: A 3-layer LSTM with a hidden size defined by `hp.ve_hidden_size` [src/chatterbox/models/voice_encoder/voice_encoder.py:126]().
- **Linear Projection**: A final linear layer projects the last hidden state of the LSTM to the target speaker embedding dimension (`hp.speaker_embed_size`) [src/chatterbox/models/voice_encoder/voice_encoder.py:129]().
- **Normalization**: The output is L2-normalized to ensure the embeddings lie on a hypersphere, which facilitates similarity comparisons [src/chatterbox/models/voice_encoder/voice_encoder.py:160]().

### Data Flow Diagram
The following diagram illustrates the flow from a mel-spectrogram input to the final speaker embedding.

Title: VoiceEncoder Internal Data Flow
```mermaid
graph TD
    subgraph "Input Processing"
        A["mels (B, T, M)"] --> B["nn.LSTM (3 Layers)"]
    end

    subgraph "Feature Extraction"
        B --> C["hidden_state[-1]"]
        C --> D["nn.Linear (Projection)"]
    end

    subgraph "Output Normalization"
        D --> E{"ve_final_relu?"}
        E -- "Yes" --> F["F.relu"]
        E -- "No" --> G["raw_embeds"]
        F --> G
        G --> H["L2 Normalization"]
        H --> I["speaker_emb (B, E)"]
    end

    style I stroke-width:4px
```

**Sources:**
- [src/chatterbox/models/voice_encoder/voice_encoder.py:119-161]()

## Partial Utterance Handling

Since reference audio can be of any length, the `VoiceEncoder` utilizes a windowing strategy. It breaks down long utterances into "partials" of fixed duration (defined by `ve_partial_frames`) and then aggregates the results.

### Key Utility Functions
- **`get_num_wins`**: Calculates how many sliding windows (partials) are needed to cover the audio based on the frame step and minimum coverage requirements [src/chatterbox/models/voice_encoder/voice_encoder.py:54-66]().
- **`stride_as_partials`**: A memory-efficient utility that uses `numpy.lib.stride_tricks.as_strided` to create overlapping views of the mel-spectrogram without copying the underlying data [src/chatterbox/models/voice_encoder/voice_encoder.py:84-116]().
- **`pack`**: A utility to take a list of variable-length arrays and pad them into a single contiguous tensor for batch processing [src/chatterbox/models/voice_encoder/voice_encoder.py:16-51]().

### Inference Strategy
During the `inference` call, the model:
1.  Splits the input `mels` into partials [src/chatterbox/models/voice_encoder/voice_encoder.py:172-185]().
2.  Batches these partials and passes them through the `forward` pass [src/chatterbox/models/voice_encoder/voice_encoder.py:191-193]().
3.  Calculates the centroid (mean) of all partial embeddings belonging to the same utterance to produce the final speaker embedding.

**Sources:**
- [src/chatterbox/models/voice_encoder/voice_encoder.py:16-116]()
- [src/chatterbox/models/voice_encoder/voice_encoder.py:162-193]()

## System Mapping: Code to Logic

This section bridges the high-level voice encoding concepts to specific code entities within the `voice_encoder` module.

Title: VoiceEncoder Logic Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        S1["Audio Preprocessing"]
        S2["Sliding Window Logic"]
        S3["Embedding Generation"]
        S4["Batch Padding"]
    end

    subgraph "Code Entity Space"
        S1 --> E1["melspectrogram()"]
        S2 --> E2["stride_as_partials()"]
        S2 --> E3["get_num_wins()"]
        S3 --> E4["VoiceEncoder.forward()"]
        S4 --> E5["pack()"]
    end

    subgraph "File Location"
        E1 --- F1["melspec.py"]
        E2 --- F2["voice_encoder.py"]
        E3 --- F2
        E4 --- F2
        E5 --- F2
    end
```

**Sources:**
- [src/chatterbox/models/voice_encoder/melspec.py:26]()
- [src/chatterbox/models/voice_encoder/voice_encoder.py:16]()
- [src/chatterbox/models/voice_encoder/voice_encoder.py:54]()
- [src/chatterbox/models/voice_encoder/voice_encoder.py:84]()
- [src/chatterbox/models/voice_encoder/voice_encoder.py:139]()

## Configuration Parameters

The `VoiceEncoder` behavior is governed by the `VoiceEncConfig`. Key parameters include:

| Parameter | Description |
| :--- | :--- |
| `num_mels` | Number of mel bins (default input dimension for LSTM). |
| `ve_hidden_size` | Number of units in each LSTM layer. |
| `speaker_embed_size` | Final dimension of the output speaker embedding (e.g., 256). |
| `ve_partial_frames` | The length (in frames) of the sliding window used during inference. |

**Sources:**
- [src/chatterbox/models/voice_encoder/voice_encoder.py:120-130]()
- [src/chatterbox/models/voice_encoder/config.py]() (referenced via `VoiceEncConfig`)

---

# Page: VoiceEncoder Configuration and Integration

# VoiceEncoder Configuration and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chatterbox/models/voice_encoder/__init__.py](src/chatterbox/models/voice_encoder/__init__.py)
- [src/chatterbox/models/voice_encoder/config.py](src/chatterbox/models/voice_encoder/config.py)
- [src/chatterbox/tts.py](src/chatterbox/tts.py)

</details>



The `VoiceEncoder` is a critical component in the Chatterbox pipeline responsible for extracting high-dimensional speaker embeddings (speaker_emb) from reference audio. These embeddings enable zero-shot voice cloning by conditioning the T3 (Token-to-Token) and S3Gen models on the unique vocal characteristics of a target speaker.

## VoiceEncConfig Parameters

The configuration for the `VoiceEncoder` is defined in the `VoiceEncConfig` class. It specifies the audio preprocessing parameters and the internal architecture of the LSTM-based encoder.

| Parameter | Value | Description |
| :--- | :--- | :--- |
| `num_mels` | 40 | Number of Mel-frequency bins for the spectrogram. |
| `sample_rate` | 16000 | The required sample rate for input audio. |
| `speaker_embed_size` | 256 | The final dimensionality of the speaker embedding. |
| `ve_hidden_size` | 256 | The hidden layer size of the internal LSTM. |
| `n_fft` / `hop_size` / `win_size` | 400 / 160 / 400 | STFT parameters for feature extraction. |
| `ve_partial_frames` | 160 | Number of frames used for partial utterance processing. |
| `fmax` / `fmin` | 8000 / 0 | Frequency range for Mel filterbanks. |

Sources: [src/chatterbox/models/voice_encoder/config.py:1-19]()

## Speaker Embedding Integration

The `VoiceEncoder` produces a `speaker_emb` which is integrated into the synthesis pipeline through the `T3Cond` dataclass. This embedding acts as a global conditioning signal for the T3 transformer, ensuring the generated speech tokens maintain the target speaker's identity.

### Data Flow: Reference Audio to Conditionals

The following diagram illustrates how raw audio is transformed into the conditioning signals required by the T3 and S3Gen models.

**Conditioning Extraction Pipeline**
```mermaid
graph TD
    subgraph "Input Space"
        A["Reference Wav (wav_fpath)"]
    end

    subgraph "VoiceEncoder Space"
        B["librosa.resample (16k)"]
        C["VoiceEncoder.embeds_from_wavs"]
        D["ve_embed (speaker_emb)"]
    end

    subgraph "T3 Architecture"
        E["T3Cond Class"]
        F["T3 Transformer"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```
Sources: [src/chatterbox/tts.py:182-205](), [src/chatterbox/tts.py:64-81]()

## Audio Length Constraints

The Chatterbox pipeline enforces specific length constraints on reference audio to ensure stability and memory efficiency during the conditioning phase. These constants are defined within the `ChatterboxTTS` class.

*   **ENC_COND_LEN**: Set to `6 * S3_SR` (6 seconds at 16kHz). This is the maximum duration of audio processed to generate speech prompt tokens for the T3 model [src/chatterbox/tts.py:107-107](), [src/chatterbox/tts.py:194-194]().
*   **DEC_COND_LEN**: Set to `10 * S3GEN_SR` (10 seconds at 24kHz). This is the maximum duration used for the S3Gen (decoder) reference embedding [src/chatterbox/tts.py:108-108](), [src/chatterbox/tts.py:188-189]().

## Integration with TTS and VC Pipelines

The `VoiceEncoder` is integrated via the `prepare_conditionals` method, which is called during inference in both Text-to-Speech (TTS) and Voice Conversion (VC) tasks.

### Implementation in `prepare_conditionals`

1.  **Resampling**: The input audio is resampled to 16kHz (`S3_SR`) for the `VoiceEncoder` and T3 prompt extraction [src/chatterbox/tts.py:186-186]().
2.  **Embedding Extraction**: `ve.embeds_from_wavs` is called to generate the raw embedding, which is then averaged across the batch dimension to produce a single `ve_embed` [src/chatterbox/tts.py:198-199]().
3.  **T3Cond Initialization**: The `ve_embed` is packaged into a `T3Cond` object alongside `cond_prompt_speech_tokens` and `emotion_adv` [src/chatterbox/tts.py:201-205]().
4.  **Pipeline Storage**: These are stored in a `Conditionals` object, which contains both T3 and S3Gen specific conditioning data [src/chatterbox/tts.py:206-206]().

**Code Entity Mapping: TTS Pipeline Integration**
```mermaid
graph LR
    subgraph "chatterbox/tts.py"
        TTS["ChatterboxTTS"]
        PC["prepare_conditionals"]
        GEN["generate"]
    end

    subgraph "chatterbox/models/voice_encoder/voice_encoder.py"
        VE["VoiceEncoder"]
        EFV["embeds_from_wavs"]
    end

    subgraph "chatterbox/models/t3/modules/cond_enc.py"
        T3C["T3Cond"]
    end

    TTS -- "calls" --> PC
    PC -- "invokes" --> EFV
    EFV -- "returns" --> T3C
    GEN -- "uses" --> T3C
```
Sources: [src/chatterbox/tts.py:106-125](), [src/chatterbox/tts.py:182-207](), [src/chatterbox/tts.py:219-221]()

---

# Page: Configuration and Dependencies

# Configuration and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [src/chatterbox/models/__init__.py](src/chatterbox/models/__init__.py)
- [src/chatterbox/models/s3gen/configs.py](src/chatterbox/models/s3gen/configs.py)
- [src/chatterbox/models/utils.py](src/chatterbox/models/utils.py)

</details>



## Purpose and Scope

This document covers the configuration system and dependency management for the Chatterbox TTS codebase. It includes project-level dependencies defined in `pyproject.toml`, flow matching hyperparameters in `CFM_PARAMS`, and the overall configuration architecture. For model-specific configurations such as T3 hyperparameters and vocabulary settings, see [T3 Configuration and Hyperparameters](). For runtime generation parameters (temperature, top_p, CFG weight), refer to the inference documentation in the model variant sections.

---

## Project Dependencies

The Chatterbox TTS project defines its dependencies in `pyproject.toml`. The project utilizes a dynamic dependency structure to support multiple Python versions and provides specific version pinning for core components to ensure reproducibility.

### Dependency Overview

```mermaid
graph TB
    subgraph "Core Framework"
        PyTorch["torch (2.6.0 or 2.9.0+)"]
        Torchaudio["torchaudio (2.6.0 or 2.9.0+)"]
        HF["transformers==5.2.0<br/>diffusers==0.29.0"]
    end
    
    subgraph "Audio Processing"
        Librosa["librosa==0.11.0"]
        NumPy["numpy (1.x or 2.x)"]
        S3Tok["s3tokenizer"]
        Loudnorm["pyloudnorm"]
    end
    
    subgraph "Multilingual Support"
        PKUSeg["spacy-pkuseg"]
        Kakasi["pykakasi==2.3.0"]
    end
    
    subgraph "Model Infrastructure"
        Conformer["conformer==0.3.2"]
        SafeTensors["safetensors==0.5.3"]
        OmegaConf["omegaconf"]
    end
    
    subgraph "Watermarking & UI"
        Perth["resemble-perth @ git"]
        Gradio["gradio==6.8.0"]
    end
    
    PyTorch --> Conformer
    PyTorch --> HF
    Librosa --> NumPy
    S3Tok --> PyTorch
```

**Sources:** [pyproject.toml:11-32]()

### Dependency Categories

| Category | Package | Version | Purpose |
|----------|---------|---------|---------|
| **Deep Learning Framework** | `torch` | 2.6.0 / 2.9.0+ | Core tensor operations; version depends on Python version |
| | `torchaudio` | 2.6.0 / 2.9.0+ | Audio I/O and feature extraction |
| | `transformers` | 5.2.0 | Backbone model implementations |
| | `diffusers` | 0.29.0 | Flow matching and diffusion components |
| **Audio Processing** | `librosa` | 0.11.0 | Audio loading and processing |
| | `numpy` | 1.24.0+ / 2.0.0+ | Numerical array operations; version depends on Python version |
| | `s3tokenizer` | (latest) | Speech token quantization |
| | `pyloudnorm` | (latest) | Audio loudness normalization |
| **Model Components** | `conformer` | 0.3.2 | Conformer architecture for S3Gen |
| | `safetensors` | 0.5.3 | Efficient weight serialization |
| | `omegaconf` | (latest) | Configuration management |
| **Multilingual Text** | `spacy-pkuseg` | (latest) | Chinese text segmentation |
| | `pykakasi` | 2.3.0 | Japanese text normalization |
| **Watermarking** | `resemble-perth` | master | Neural watermarking via Perth |
| **User Interface** | `gradio` | 6.8.0 | Web-based demo applications |

**Sources:** [pyproject.toml:11-32]()

### Python and Environment Requirements

The project requires Python 3.10 or higher. Dependency versions for `numpy`, `torch`, and `torchaudio` are conditionally selected based on the Python runtime version to ensure compatibility with newer releases like Python 3.13 and 3.14.

```toml
requires-python = ">=3.10"

# Example conditional logic in pyproject.toml
"numpy>=1.24.0,<2.0.0; python_version < '3.13'"
"numpy>=2.0.0; python_version >= '3.13'"
```

**Sources:** [pyproject.toml:6](), [pyproject.toml:12-21]()

---

## Flow Matching Configuration (CFM_PARAMS)

The `CFM_PARAMS` configuration dictionary defines hyperparameters for the Conditional Flow Matching (CFM) model used in the S3Gen pipeline.

### CFM_PARAMS Structure

```mermaid
graph LR
    subgraph "CFM_PARAMS (AttrDict)"
        SigmaMin["sigma_min: 1e-06"]
        Solver["solver: 'euler'"]
        TScheduler["t_scheduler: 'cosine'"]
        TrainCFG["training_cfg_rate: 0.2"]
        InfCFG["inference_cfg_rate: 0.7"]
        RegLoss["reg_loss_type: 'l1'"]
    end
    
    subgraph "S3Gen Implementation"
        Training["Training Logic:<br/>20% CFG dropout"]
        Inference["Inference Logic:<br/>0.7 guidance rate"]
        Integration["Flow Integration:<br/>Euler solver"]
    end
    
    TrainCFG --> Training
    InfCFG --> Inference
    Solver --> Integration
    SigmaMin --> Integration
```

**Sources:** [src/chatterbox/models/s3gen/configs.py:3-10]()

### Parameter Definitions

| Parameter | Value | Description |
|-----------|-------|-------------|
| `sigma_min` | `1e-06` | Minimum noise level for numerical stability in flow matching |
| `solver` | `"euler"` | ODE solver type for integration |
| `t_scheduler` | `"cosine"` | Time step distribution scheduler |
| `training_cfg_rate` | `0.2` | Dropout rate for classifier-free guidance during training |
| `inference_cfg_rate` | `0.7` | Default guidance scale for inference |
| `reg_loss_type` | `"l1"` | Type of regression loss used for flow matching |

**Sources:** [src/chatterbox/models/s3gen/configs.py:3-10]()

### AttrDict Utility Class

The `AttrDict` class is a utility that allows dictionary keys to be accessed as attributes, providing a cleaner syntax for configuration management.

```python
class AttrDict(dict):
    def __init__(self, *args, **kwargs):
        super(AttrDict, self).__init__(*args, **kwargs)
        self.__dict__ = self
```

**Sources:** [src/chatterbox/models/utils.py:1-5]()

---

## Configuration Architecture

The Chatterbox configuration architecture bridges static project definitions with dynamic runtime parameters.

```mermaid
graph TB
    subgraph "Project Definition"
        PyProj["pyproject.toml<br/>Build system: setuptools<br/>Dependencies: torch, transformers"]
    end
    
    subgraph "Model Hyperparameters"
        CFM["CFM_PARAMS (AttrDict)<br/>sigma_min, solver, cfg_rates"]
        T3Config["T3Config<br/>vocab_size, hidden_size"]
    end
    
    subgraph "Code Components"
        S3Gen["S3Gen / S3Token2Mel"]
        T3["T3 Transformer"]
        ChatterboxAPI["ChatterboxTurboTTS<br/>ChatterboxMultilingualTTS"]
    end
    
    PyProj -->|"installs"| ChatterboxAPI
    CFM -->|"configures"| S3Gen
    T3Config -->|"configures"| T3
    ChatterboxAPI -->|"manages"| S3Gen
    ChatterboxAPI -->|"manages"| T3
```

**Sources:** [pyproject.toml:1-44](), [src/chatterbox/models/s3gen/configs.py:3-10]()

### Configuration Tiers

1.  **Installation Tier**: Defined in `pyproject.toml`. Handles environment setup, package discovery via `setuptools`, and external library requirements. [pyproject.toml:1-44]()
2.  **Model Tier**: Defined in files like `src/chatterbox/models/s3gen/configs.py`. These parameters (like `CFM_PARAMS`) govern the architectural behavior of the flow matching and diffusion processes. [src/chatterbox/models/s3gen/configs.py:3-10]()
3.  **Runtime Tier**: Parameters passed to the `.generate()` methods of the top-level TTS classes. These include `temperature`, `top_p`, and `cfg_weight`.

---

## Installation and Build System

Chatterbox uses `setuptools` with a `src` layout. The build backend is configured to find packages within the `src` directory.

```toml
[build-system]
requires = ["setuptools>=61.0"]
build-backend = "setuptools.build_meta"

[tool.setuptools.packages.find]
where = ["src"]
```

**Sources:** [pyproject.toml:38-44]()

The project metadata includes links to the repository and homepage, and defines the license and authorship information. [pyproject.toml:1-10](), [pyproject.toml:34-36]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/install_check.yml](.github/workflows/install_check.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)

</details>



This page provides guidance for developers who want to contribute to the Chatterbox TTS system, including development environment setup, project structure understanding, and contribution workflows. This covers the technical aspects of working with the codebase and submitting improvements.

For information about using the system as an end user, see the **Getting Started** page.

## Purpose and Scope

This document covers the development environment setup, project architecture from a contributor perspective, code organization, and guidelines for making contributions to the Chatterbox TTS repository. It includes information about the build system, testing procedures, and the overall development workflow.

## License and Legal

The Chatterbox TTS system is released under the MIT License, providing broad permissions for use, modification, and distribution.

**License Details**
- **License Type**: MIT License
- **Copyright**: (c) 2025 Resemble AI
- **Permissions**: Commercial use, modification, distribution, private use
- **Limitations**: No warranty, no liability
- **Requirements**: Include license and copyright notice

All contributions to the project will be licensed under the same MIT License terms.

**Sources**: [LICENSE:1-21]()

## Development Environment Setup

### Prerequisites and System Requirements

Chatterbox TTS is developed and tested on Python 3.10 or higher. The project supports Linux, macOS (including Apple Silicon via MPS), and Windows.

**Sources**: [pyproject.toml:6](), [.github/workflows/install_check.yml:16-19]()

### Installation from Source

For development, install from source to enable code modifications:

```bash
# Clone the repository
git clone https://github.com/resemble-ai/chatterbox.git
cd chatterbox

# Install in editable mode
pip install -e .
```

The `-e` flag installs the package in editable mode, allowing you to modify code without reinstalling. The CI environment uses this method to verify the installation process.

**Sources**: [.github/workflows/install_check.yml:21-23]()

### Dependency Management

All dependencies are defined in `pyproject.toml`. The project uses version pinning for core deep learning libraries to ensure stability.

**Core Dependencies**

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | 2.6.0 | Deep learning framework (2.9.0+ for Python 3.14+) |
| `torchaudio` | 2.6.0 | Audio processing utilities |
| `transformers` | 5.2.0 | Model backbone architectures |
| `diffusers` | 0.29.0 | Flow matching and diffusion utilities |
| `librosa` | 0.11.0 | Audio loading and analysis |
| `resemble-perth` | master | Neural watermarking |
| `s3tokenizer` | - | Speech token extraction |
| `conformer` | 0.3.2 | S3Gen encoder architecture |
| `safetensors` | 0.5.3 | Model weight serialization |

**Sources**: [pyproject.toml:11-32]()

## Project Structure

### Directory Layout

The repository follows a standard Python package structure with source code in `src/`.

```
chatterbox/
├── src/chatterbox/          # Main package source
│   ├── tts.py               # ChatterboxTTS implementation
│   ├── tts_turbo.py         # ChatterboxTurboTTS implementation
│   ├── mtl_tts.py           # ChatterboxMultilingualTTS implementation
│   ├── vc.py                # ChatterboxVC implementation
│   ├── models/              # Model architectures
│   │   ├── t3/              # T3 (Token-to-Token) logic
│   │   ├── s3gen/           # S3Gen (Token-to-Waveform) logic
│   │   └── voice_encoder/   # Speaker embedding logic
│   ├── tokenizers/          # Text processing
│   └── utils/               # Shared utilities
├── gradio_tts_app.py        # Gradio UI for standard TTS
├── gradio_tts_turbo_app.py  # Gradio UI for Turbo TTS
├── multilingual_app.py      # Gradio UI for Multilingual TTS
├── voice_conversion_app.py  # Gradio UI for Voice Conversion
├── pyproject.toml           # Package metadata
└── LICENSE                  # MIT License file
```

**Sources**: [pyproject.toml:42-43](), [LICENSE:1-21]()

## Core System Architecture for Contributors

### Code-Level Architecture Map

Contributors should understand how the high-level API classes interact with the underlying model implementations.

**Diagram: API to Implementation Mapping**

```mermaid
graph TB
    subgraph "Public API Layer (src/chatterbox/)"
        ChatterboxTTS["ChatterboxTTS (tts.py)"]
        ChatterboxTurboTTS["ChatterboxTurboTTS (tts_turbo.py)"]
        ChatterboxMultilingualTTS["ChatterboxMultilingualTTS (mtl_tts.py)"]
        ChatterboxVC["ChatterboxVC (vc.py)"]
    end
    
    subgraph "Model Components (src/chatterbox/models/)"
        T3["T3 Model (t3/model.py)"]
        S3Gen["S3Gen Model (s3gen/model.py)"]
        VoiceEncoder["VoiceEncoder (voice_encoder/model.py)"]
    end
    
    subgraph "Logic & Config"
        T3Config["T3Config (t3/config.py)"]
        S3Token2Mel["S3Token2Mel (s3gen/model.py)"]
        HiFTGenerator["HiFTGenerator (s3gen/hift_generator.py)"]
    end
    
    ChatterboxTTS --> T3
    ChatterboxTTS --> S3Gen
    ChatterboxTTS --> VoiceEncoder
    
    ChatterboxTurboTTS --> T3
    ChatterboxTurboTTS --> S3Gen
    
    ChatterboxMultilingualTTS --> T3
    
    ChatterboxVC --> S3Gen
    ChatterboxVC --> VoiceEncoder
    
    T3 --> T3Config
    S3Gen --> S3Token2Mel
    S3Gen --> HiFTGenerator
```

**Sources**: [src/chatterbox/tts.py:1-20](), [src/chatterbox/models/t3/model.py:1-15](), [src/chatterbox/models/s3gen/model.py:1-10]()

### Data Flow Architecture

The following diagram illustrates the data flow from input text to output audio, mapping the stages to specific code entities.

**Diagram: Pipeline Data Flow**

```mermaid
graph LR
    subgraph "Input Processing"
        Text["Input Text"]
        Ref["Reference Audio"]
    end

    subgraph "Tokenization & Encoding"
        Tokenizer["EnTokenizer / MTLTokenizer"]
        VEnc["VoiceEncoder.encode()"]
    end

    subgraph "Generation Pipeline"
        T3Gen["T3.generate_ar()"]
        S3GenProc["S3Gen.token2wav()"]
    end

    Text --> Tokenizer
    Ref --> VEnc
    Tokenizer --> T3Gen
    VEnc --> T3Gen
    T3Gen --> S3GenProc
    S3GenProc --> Out["Final Waveform"]
```

**Sources**: [src/chatterbox/tts.py:80-120](), [src/chatterbox/models/t3/model.py:280-320](), [src/chatterbox/models/s3gen/model.py:400-450]()

## Testing and Validation

### Automated Installation Check
The project uses GitHub Actions to verify that the package can be installed on a clean environment.

**Sources**: [.github/workflows/install_check.yml:1-24]()

### Development Testing Procedures
When modifying the codebase, developers should verify functionality across the following areas:

1.  **Inference Integrity**: Run `example_tts.py` or `example_vc.py` to ensure the core pipeline produces audible speech without errors.
2.  **UI Verification**: Launch the Gradio apps (e.g., `gradio_tts_app.py`) to verify that parameter changes (CFG weight, exaggeration) behave as expected.
3.  **Device Support**: Verify that the code runs on the target device (CPU, CUDA, or MPS) by passing the `device` argument to `from_pretrained`.

## Contribution Guidelines

### Code Standards
- Use type hints for all function signatures.
- Follow the existing directory structure for new models or utilities.
- Ensure all new dependencies are added to `pyproject.toml` with appropriate version constraints.

### Submitting Changes
1.  **Fork the Repository**: Create a personal fork of `resemble-ai/chatterbox`.
2.  **Create a Feature Branch**: Use descriptive names for branches (e.g., `feat/add-new-tokenizer`).
3.  **Verify CI**: Ensure the `Test Installation` workflow passes on your branch.
4.  **Submit a Pull Request**: Provide a detailed description of the changes and any performance or quality impacts.

**Sources**: [.github/workflows/install_check.yml:1-10](), [pyproject.toml:1-10]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chatterbox-Turbo.jpg](Chatterbox-Turbo.jpg)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/chatterbox/models/s3gen/flow.py](src/chatterbox/models/s3gen/flow.py)
- [src/chatterbox/models/t3/modules/t3_config.py](src/chatterbox/models/t3/modules/t3_config.py)
- [src/chatterbox/models/t3/t3.py](src/chatterbox/models/t3/t3.py)
- [src/chatterbox/mtl_tts.py](src/chatterbox/mtl_tts.py)
- [src/chatterbox/tts.py](src/chatterbox/tts.py)

</details>



This glossary defines technical terms, architectural components, and domain-specific jargon used within the Chatterbox codebase. It serves as a reference for engineers to understand the mapping between high-level TTS concepts and their specific implementations.

## Core Architectural Components

The Chatterbox pipeline is divided into three primary stages: Text-to-Tokens (T3), Speech-to-Mel (S3Gen Flow), and Mel-to-Waveform (S3Gen Vocoder).

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **T3** | Token-to-Token model. A transformer-based backbone that predicts discrete speech tokens from text tokens. | [src/chatterbox/models/t3/t3.py:40-48]() |
| **S3Gen** | The generation suite that converts speech tokens into audio. It includes a flow-matching decoder and a vocoder. | [src/chatterbox/models/s3gen/s3gen.py:28-35]() |
| **VoiceEncoder** | An LSTM-based model used to extract speaker embeddings (d-vectors) from reference audio for zero-shot cloning. | [src/chatterbox/models/voice_encoder.py:113-120]() |
| **HiFTGenerator** | The neural vocoder component within S3Gen that synthesizes the final waveform from mel-spectrograms. | [src/chatterbox/models/s3gen/s3gen.py:13-13]() |

### System Flow: Natural Language to Code Entities
The following diagram illustrates how a user request flows through the system's primary classes.

**Pipeline Execution Flow**
```mermaid
graph TD
    User["User Text/Audio"] -->|ChatterboxTTS.generate| TTS["ChatterboxTTS Class"]
    TTS -->|EnTokenizer.encode| Tok["EnTokenizer"]
    TTS -->|VoiceEncoder.embeds_from_wavs| VE["VoiceEncoder"]
    Tok -->|text_tokens| T3["T3 Model (Transformer)"]
    VE -->|speaker_emb| T3
    T3 -->|speech_tokens| S3["S3Gen Class"]
    S3 -->|CausalMaskedDiffWithXvec| Flow["Flow Matching Decoder"]
    Flow -->|mel_spectrogram| Vocoder["HiFTGenerator"]
    Vocoder -->|Waveform| Output["Final Audio Output"]
```
*Sources: [src/chatterbox/tts.py:106-128](), [src/chatterbox/models/t3/t3.py:40-88](), [src/chatterbox/models/s3gen/s3gen.py:100-115]()*

## TTS Domain Terms

### Tokenization & Text Processing
*   **Speech Tokens**: Discrete representations of audio, specifically the indices produced by the `S3Tokenizer`. The T3 model predicts these tokens [src/chatterbox/models/t3/modules/t3_config.py:11-13]().
*   **Grapheme-to-Phoneme (G2P)**: While the base model uses character/grapheme tokens, the `MTLTokenizer` handles complex mappings for languages like Chinese (Cangjie) and Japanese (Hiragana) [src/chatterbox/mtl_tts.py:191-194]().
*   **Paralinguistic Tags**: Special tokens in the `ChatterboxTurboTTS` model that represent non-speech sounds like `[laugh]`, `[cough]`, or `[chuckle]` [README.md:17-17]().

### Model Conditioning
*   **CFG (Classifier-Free Guidance)**: A technique used during inference to balance adherence to the prompt vs. creativity. Controlled via `cfg_weight` [src/chatterbox/tts.py:216-216]().
*   **Exaggeration**: A conditioning parameter (mapped to `emotion_adv` in `T3Cond`) that scales the prosodic variance of the output [src/chatterbox/tts.py:204-204]().
*   **Zero-Shot Cloning**: The ability to mimic a voice from a previously unseen reference clip (typically 6-10 seconds) [src/chatterbox/tts.py:182-207]().

## Configuration and Hyperparameters

### T3 Model Constants
The `T3Config` class defines the structural constraints for the transformer backbone.

| Key | Description | Default (English) |
| :--- | :--- | :--- |
| `text_tokens_dict_size` | Vocabulary size for input text. | 704 [src/chatterbox/models/t3/modules/t3_config.py:5-5]() |
| `speech_tokens_dict_size`| Vocabulary size for output speech tokens. | 8194 [src/chatterbox/models/t3/modules/t3_config.py:13-13]() |
| `max_speech_tokens` | Maximum sequence length for audio generation. | 4096 [src/chatterbox/models/t3/modules/t3_config.py:14-14]() |
| `speaker_embed_size` | Dimension of the d-vector from `VoiceEncoder`. | 256 [src/chatterbox/models/t3/modules/t3_config.py:21-21]() |

### Audio Processing Constants
*   **S3_SR**: 16,000 Hz. The sample rate used for the `VoiceEncoder` and the `S3Tokenizer` [src/chatterbox/tts.py:186-186]().
*   **S3GEN_SR**: 22,050 Hz. The final output sample rate of the synthesized audio [src/chatterbox/tts.py:119-119]().
*   **ENC_COND_LEN**: The amount of reference audio (6 seconds) used for the `T3` prompt [src/chatterbox/tts.py:107-107]().
*   **DEC_COND_LEN**: The amount of reference audio (10 seconds) used for the `S3Gen` flow-matching prompt [src/chatterbox/tts.py:108-108]().

## Implementation Logic

**T3 Conditioning Structure**
The `T3Cond` class is the central data structure for providing context to the transformer.

```mermaid
classDiagram
    class T3Cond {
        +Tensor speaker_emb
        +Tensor clap_emb
        +Tensor cond_prompt_speech_tokens
        +Tensor cond_prompt_speech_emb
        +Tensor emotion_adv
    }
    T3CondEnc --|> T3Cond : Processes
    T3 --|> T3CondEnc : Uses for Forward Pass
```
*Sources: [src/chatterbox/models/t3/modules/cond_enc.py:1-20](), [src/chatterbox/models/t3/t3.py:93-101]()*

### Flow Matching Concepts
*   **Euler Solver**: The numerical integration method used to solve the Ordinary Differential Equation (ODE) during inference in the flow-matching decoder [src/chatterbox/models/s3gen/flow.py:58-58]().
*   **MeanFlow**: A specific inference variant used in the **Turbo** model to reduce the number of sampling steps (distillation) [src/chatterbox/models/s3gen/flow.py:143-143]().
*   **CausalMaskedDiffWithXvec**: The core decoder class that implements the conditional flow matching (CFM) logic, incorporating speaker x-vectors [src/chatterbox/models/s3gen/flow.py:43-43]().

## Code Pointer Reference Table

| Code Entity | File Path | Role |
| :--- | :--- | :--- |
| `ChatterboxTTS` | `src/chatterbox/tts.py` | Top-level English TTS API. |
| `ChatterboxMultilingualTTS` | `src/chatterbox/mtl_tts.py` | Top-level Multilingual API (23+ languages). |
| `ChatterboxTurboTTS` | `src/chatterbox/tts_turbo.py` | Low-latency API for the 350M model. |
| `T3` | `src/chatterbox/models/t3/t3.py` | Main transformer model implementation. |
| `S3Gen` | `src/chatterbox/models/s3gen/s3gen.py` | Waveform generation orchestrator. |
| `punc_norm` | `src/chatterbox/tts.py` | Text normalization for punctuation and casing. |

*Sources: [src/chatterbox/tts.py:106-110](), [src/chatterbox/mtl_tts.py:135-140](), [src/chatterbox/models/t3/t3.py:40-45](), [src/chatterbox/models/s3gen/s3gen.py:28-30]()*