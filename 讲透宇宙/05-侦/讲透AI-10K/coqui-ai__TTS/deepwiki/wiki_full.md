# Page: Introduction

# Introduction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TTS/.models.json](TTS/.models.json)
- [TTS/VERSION](TTS/VERSION)
- [TTS/__init__.py](TTS/__init__.py)
- [TTS/api.py](TTS/api.py)
- [TTS/bin/synthesize.py](TTS/bin/synthesize.py)
- [TTS/tts/utils/synthesis.py](TTS/tts/utils/synthesis.py)
- [TTS/utils/manage.py](TTS/utils/manage.py)
- [TTS/utils/synthesizer.py](TTS/utils/synthesizer.py)
- [docs/source/inference.md](docs/source/inference.md)
- [docs/source/tts_datasets.md](docs/source/tts_datasets.md)

</details>



Coqui TTS is a comprehensive text-to-speech (TTS) library that enables the conversion of text to natural-sounding speech using deep learning models. It provides both pre-trained models covering 1100+ languages and tools for training and fine-tuning custom models. This document provides an overview of the system architecture, core components, and usage patterns.

For installation instructions, see [Installation and Setup](#2).
For details on using the synthesized models for inference, see [Inference](#6).

## System Architecture

Coqui TTS is structured around several key components that work together to provide a flexible and powerful TTS framework:

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interface (bin/synthesize.py)"]
        PythonAPI["Python API (api.py)"]
        Server["Web Server (tts-server)"]
    end
    
    subgraph "Core Components"
        TTS_API["TTS class (api.py)"]
        ModelManager["ModelManager (utils/manage.py)"]
        Synthesizer["Synthesizer (utils/synthesizer.py)"]
        Synthesis["synthesis() (tts/utils/synthesis.py)"]
    end
    
    subgraph "Models and Processing"
        TTSModels["TTS Models (BaseTTS)"]
        TextProc["Text Processing"]
        Vocoder["Vocoder Models"]
        AudioProc["Audio Processing"]
    end
    
    CLI --> Synthesizer
    PythonAPI --> TTS_API
    Server --> TTS_API
    
    TTS_API --> ModelManager
    TTS_API --> Synthesizer
    
    ModelManager --> |"Downloads & Loads"| TTSModels
    ModelManager --> |"Downloads & Loads"| Vocoder
    
    Synthesizer --> TextProc
    Synthesizer --> |"Uses"| Synthesis
    Synthesis --> |"Runs"| TTSModels
    TTSModels --> |"May use"| Vocoder
    Vocoder --> AudioProc
```

Sources: [README.md](README.md), [TTS/api.py](TTS/api.py), [TTS/utils/manage.py](TTS/utils/manage.py), [TTS/utils/synthesizer.py](TTS/utils/synthesizer.py), [TTS/bin/synthesize.py](TTS/bin/synthesize.py)

## Core Components

### TTS API (`TTS` class)

The `TTS` class in [TTS/api.py](TTS/api.py) provides a high-level interface for using Coqui TTS:

```python
# Initialize with a model name
tts = TTS("tts_models/en/ljspeech/tacotron2-DDC")

# Convert text to speech
wav = tts.tts("Hello world!")

# Save to file
tts.tts_to_file(text="Hello world!", file_path="output.wav")
```

The API handles model loading, text processing, and inference, making it easy for users to generate speech without dealing with the underlying complexity.

### Model Manager

The `ModelManager` class in [TTS/utils/manage.py](TTS/utils/manage.py) is responsible for:
- Listing available pre-trained models
- Downloading models from remote sources 
- Loading model files and configurations
- Managing model metadata stored in `.models.json`

```python
manager = ModelManager()
manager.list_models()  # Lists all available models
model_path, config_path, vocoder_path, vocoder_config_path, _ = manager.download_model("tts_models/en/ljspeech/tacotron2-DDC")
```

The Model Manager maintains a catalog of available models in `.models.json`, which contains details about each model, including its architecture, language, dataset, and download URL.

### Synthesizer

The `Synthesizer` class in [TTS/utils/synthesizer.py](TTS/utils/synthesizer.py) orchestrates the text-to-speech process:

```python
synthesizer = Synthesizer(
    tts_checkpoint=model_path,
    tts_config_path=config_path,
    vocoder_checkpoint=vocoder_path,
    vocoder_config=vocoder_config_path,
    use_cuda=use_cuda
)
wav = synthesizer.tts(text="Hello world!")
```

Key responsibilities include:
- Loading and managing TTS models and vocoders
- Processing input text (including sentence segmentation)
- Running inference with the models to generate speech
- Post-processing audio outputs

Sources: [TTS/utils/synthesizer.py](TTS/utils/synthesizer.py), [TTS/tts/utils/synthesis.py](TTS/tts/utils/synthesis.py)

## Model Hierarchy

Coqui TTS supports a wide range of model architectures that all inherit from a common base class:

```mermaid
classDiagram
    BaseTTS <|-- BaseTacotron
    BaseTTS <|-- GlowTTS
    BaseTTS <|-- VITS
    BaseTTS <|-- AlignTTS
    BaseTTS <|-- Xtts
    BaseTacotron <|-- Tacotron
    BaseTacotron <|-- Tacotron2
    
    class BaseTTS {
        +forward()
        +inference()
        +train_step()
        +eval_step()
        +load_checkpoint()
    }
    
    class VITS {
        +text_encoder
        +posterior_encoder
        +flow
        +duration_predictor
        +waveform_decoder
    }
    
    class Xtts {
        +gpt
        +hifigan_decoder
        +get_conditioning_latents()
        +inference()
        +inference_stream()
    }
    
    class GlowTTS {
        +encoder
        +decoder
        +duration_predictor
    }
    
    class BaseTacotron {
        +encoder
        +decoder
        +postnet
    }
```

These models can be categorized into two main groups:
1. **Spectrogram models** (Tacotron, GlowTTS, etc.) - Generate mel-spectrograms and require a separate vocoder
2. **End-to-end models** (VITS, XTTS, etc.) - Generate audio directly without a separate vocoder

Sources: [README.md:86-118](README.md:86-118)

## Inference Pipeline

The data flow during text-to-speech synthesis:

```mermaid
graph LR
    subgraph "Text Processing"
        Text["Text Input"] --> TextProcessor["Text Processor"]
        TextProcessor --> |"Token IDs"| TokenIDs["Token IDs"]
        
        Speaker["Speaker Input"] --> SpeakerProcessor["Speaker Processing"]
        SpeakerProcessor --> |"Speaker Embedding"| SpeakerEmbedding["Speaker Embedding"]
        
        TokenIDs --> ModelForward["Model Forward Pass"]
        SpeakerEmbedding --> ModelForward
        
        ModelForward --> MelSpectrogram["Mel-Spectrogram"]
        MelSpectrogram --> Vocoder["Vocoder"]
        Vocoder --> Audio["Audio Output"]
    end
```

The process involves:
1. Processing text input into token IDs
2. For multi-speaker models, processing speaker information (ID or embedding)
3. Running the TTS model to generate mel-spectrograms or direct audio
4. If needed, using a vocoder to convert spectrograms to audio
5. Post-processing the audio (e.g., removing silence)

Sources: [TTS/utils/synthesizer.py:257-505](TTS/utils/synthesizer.py:257-505), [TTS/tts/utils/synthesis.py:116-252](TTS/tts/utils/synthesis.py:116-252)

## Usage Interfaces

Coqui TTS provides three main interfaces for using the models:

### Command Line Interface

The CLI provides a simple way to synthesize speech from the terminal:

```bash
tts --text "Hello world!" --model_name "tts_models/en/ljspeech/tacotron2-DDC" --out_path output.wav
```

Key parameters:
- `--text` - Input text to synthesize
- `--model_name` - Name of the pre-trained model
- `--vocoder_name` - Optional vocoder model name
- `--speaker_idx` - Speaker ID for multi-speaker models
- `--speaker_wav` - Reference audio for voice cloning

Sources: [TTS/bin/synthesize.py](TTS/bin/synthesize.py)

### Python API

The Python API allows programmatic access to TTS functionality:

```python
from TTS.api import TTS

# Initialize with a model name
tts = TTS("tts_models/en/ljspeech/tacotron2-DDC")

# Synthesize speech
wav = tts.tts("Hello world!")

# Save to file
tts.tts_to_file(text="Hello world!", file_path="output.wav")

# Multi-speaker synthesis
tts = TTS("tts_models/en/vctk/vits")
wav = tts.tts("Hello world!", speaker=tts.speakers[0])

# Voice cloning
tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")
wav = tts.tts("Hello world!", speaker_wav="path/to/speaker.wav", language="en")
```

Sources: [TTS/api.py](TTS/api.py), [docs/source/inference.md:112-192](docs/source/inference.md:112-192)

### Web Server

The `tts-server` command launches a web interface for interactive experimentation:

```bash
tts-server --model_name "tts_models/en/ljspeech/tacotron2-DDC"
```

This provides a web interface at http://localhost:5002 where users can:
- Select different models
- Enter text to synthesize
- Choose speakers for multi-speaker models
- Upload reference audio for voice cloning
- Listen to generated speech

Sources: [docs/source/inference.md:82-110](docs/source/inference.md:82-110)

## Supported Models and Languages

Coqui TTS includes a wide range of pre-trained models:

| Model Type | Description | Examples |
|------------|-------------|----------|
| Spectrogram Models | Generate mel-spectrograms | Tacotron2, GlowTTS, FastPitch |
| End-to-End Models | Generate audio directly | VITS, XTTS, YourTTS |
| Voice Conversion | Transform voice characteristics | FreeVC |
| Vocoders | Convert spectrograms to audio | HiFiGAN, MelGAN, WaveRNN |

The system supports over 1100 languages through various models, with particularly strong support for:
- English (multiple datasets including LJSpeech, VCTK)
- German, French, Spanish, Italian, Dutch, etc.
- Multilingual models like XTTS and YourTTS

Sources: [README.md:97-140](README.md:97-140), [TTS/.models.json](TTS/.models.json)

## Next Steps

For more detailed information about Coqui TTS, please refer to the following pages:
- [Installation and Setup](#2)
- [Core Architecture](#3)
- [Model Architectures](#4)
- [Training System](#5)
- [Inference](#6)

Sources: [README.md](README.md), [TTS/api.py](TTS/api.py), [TTS/utils/synthesizer.py](TTS/utils/synthesizer.py)

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pypi-release.yml](.github/workflows/pypi-release.yml)
- [README.md](README.md)
- [TTS/.models.json](TTS/.models.json)
- [TTS/api.py](TTS/api.py)
- [TTS/bin/synthesize.py](TTS/bin/synthesize.py)
- [TTS/tts/utils/synthesis.py](TTS/tts/utils/synthesis.py)
- [TTS/utils/manage.py](TTS/utils/manage.py)
- [TTS/utils/synthesizer.py](TTS/utils/synthesizer.py)
- [docs/source/inference.md](docs/source/inference.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides comprehensive instructions for installing and setting up the Coqui TTS (Text-to-Speech) system. It covers system requirements, installation methods, dependency management, and initial setup steps to get the system ready for use. For information about using the system after installation, see [Core Architecture](#3) and [Inference](#6).

## System Requirements

Before installing Coqui TTS, ensure your system meets the following requirements:

### Python Version

Coqui TTS requires Python 3.9 or newer, but less than Python 3.12:

```mermaid
graph LR
    A["Python Version Support"] --> B["Python 3.9"]
    A --> C["Python 3.10"]
    A --> D["Python 3.11"]
    A -.- E["Python 3.12+"] 
    style E fill:#f9f9f9,stroke:#999,stroke-dasharray: 5 5
```

Sources: [setup.py:35-36](), [README.md:147]()

### Operating System

Coqui TTS is officially tested on Ubuntu 18.04, but works on most Linux distributions, macOS, and Windows:

| Operating System | Support Level | Notes |
|------------------|---------------|-------|
| Ubuntu (Debian-based) | Fully supported | Primary development platform |
| Other Linux | Supported | May require manual dependency installation |
| macOS | Supported | May require additional setup for some features |
| Windows | Supported | See special installation instructions below |

Sources: [README.md:147-169]()

### Hardware Requirements

While Coqui TTS can run on CPU-only machines, GPU acceleration is recommended for:
- Training models
- Running large inference models like XTTS
- Faster synthesis with complex models

## Installation Methods

Coqui TTS can be installed using several methods, depending on your needs and environment.

```mermaid
flowchart TD
    subgraph "Installation Methods"
        A["Choose Installation Method"]
        A --> B["PyPI Installation\n(End users)"]
        A --> C["Development Installation\n(Contributors)"]
        A --> D["System-level Installation\n(Debian/Ubuntu)"]
        A --> E["Docker Installation\n(Containerized)"]
    end
    
    B --> F["pip install TTS"]
    C --> G["git clone\npip install -e .[all,dev,notebooks]"]
    D --> H["make system-deps\nmake install"]
    E --> I["docker run\nghcr.io/coqui-ai/tts-cpu"]
    
    F --> J["Ready to use\n🐸TTS"]
    G --> J
    H --> J
    I --> J
```

Sources: [README.md:145-182](), [setup.py:113-119]()

### PyPI Installation (Recommended for End Users)

The simplest installation method is through PyPI, which is recommended if you only need to use pre-trained models for speech synthesis:

```bash
pip install TTS
```

This installs all core dependencies and provides access to the command-line tools and Python API.

Sources: [README.md:151-153]()

### Development Installation (Contributors)

If you plan to develop or customize Coqui TTS, install it from source:

```bash
git clone https://github.com/coqui-ai/TTS
pip install -e .[all,dev,notebooks]  # Install with all extras
```

The `-e` flag installs the package in "editable" mode, allowing you to modify the source code and see changes immediately. The optional extras (`all`, `dev`, `notebooks`) install additional dependencies for different use cases.

Sources: [README.md:155-159](), [setup.py:113-119]()

### System-level Installation (Debian/Ubuntu)

For Ubuntu or other Debian-based systems, you can use the provided Makefile:

```bash
make system-deps  # Installs system dependencies
make install      # Installs the Python package
```

This method handles both system-level and Python dependencies automatically.

Sources: [README.md:162-166]()

### Docker Installation

To try Coqui TTS without installing it directly on your system, use the Docker image:

```bash
docker run --rm -it -p 5002:5002 --entrypoint /bin/bash ghcr.io/coqui-ai/tts-cpu
```

Inside the Docker container, you can run:

```bash
python3 TTS/server/server.py --list_models  # List available models
python3 TTS/server/server.py --model_name tts_models/en/vctk/vits  # Start server
```

The TTS server will be available at http://localhost:5002/.

Sources: [README.md:172-183]()

### Windows Installation

For Windows users, additional steps may be required due to dependencies that assume a Unix-like environment. Follow these general steps:

1. Install Python 3.9-3.11 from the official Python website
2. Install Visual C++ Build Tools for compiling dependencies
3. Install Git for Windows to clone the repository
4. Use `pip install TTS` or follow the development installation steps above

Sources: [README.md:169]()

## Dependency Management

Coqui TTS has several categories of dependencies:

### Core Dependencies

These dependencies are always installed and are required for basic functionality:

| Dependency | Purpose |
|------------|---------|
| numpy | Numerical computing |
| torch | Deep learning framework |
| torchaudio | Audio processing in PyTorch |
| soundfile | Audio file loading/saving |
| librosa | Audio processing |
| scikit-learn | Machine learning utilities |
| inflect | Text normalization |
| pyyaml | Configuration parsing |
| aiohttp | Async HTTP client/server |
| coqpit | Configuration management |

Sources: [requirements.txt:1-33]()

### Optional Dependencies

Coqui TTS uses optional dependencies for specific features:

| Category | Key Dependencies | Purpose |
|----------|------------------|---------|
| Server | flask | Web server for demos |
| Notebooks | umap-learn, pandas | Visualization and analysis |
| Training | matplotlib | Plotting training progress |
| Language support | gruut, jieba, pypinyin | Multi-language text processing |
| Special models | transformers, encodec | For specific models like XTTS |

These are installed with the appropriate extras when using pip:
```bash
pip install TTS[all]       # All dependencies
pip install TTS[dev]       # Development dependencies
pip install TTS[notebooks] # Jupyter notebook dependencies
pip install TTS[ja]        # Japanese language support
```

Sources: [requirements.txt:21-57](), [setup.py:113-119]()

## Package Structure after Installation

After installation, the Coqui TTS package has the following structure:

```mermaid
graph TD
    subgraph "TTS Package Structure"
        TTS["TTS Package"]
        TTS --> A["bin - CLI Tools"]
        TTS --> B["tts - Core Models"]
        TTS --> C["utils - Utilities"]
        TTS --> D["vocoder - Vocoder Models"]
        TTS --> E["speaker_encoder - Speaker Models"]
        TTS --> F["api.py - High-level API"]
        TTS --> G[".models.json - Model Registry"]
    end
    
    A --> A1["synthesize.py - TTS CLI"]
    A --> A2["other executables"]
    
    B --> B1["models - Model Definitions"]
    B --> B2["layers - Neural Network Layers"]
    B --> B3["utils - Model Utilities"]
    
    C --> C1["manage.py - Model Manager"]
    C --> C2["synthesizer.py - Synthesis Engine"]
    C --> C3["audio.py - Audio Processing"]
```

Sources: [README.md:391-407]()

## Model Management System

A key component of Coqui TTS is the model management system that handles downloading, storing, and loading pre-trained models.

```mermaid
flowchart TD
    subgraph "Model Management System"
        A["ModelManager\nTTS/utils/manage.py"]
        B[".models.json\nModel Registry"]
        C["User Data Directory\n~/.local/share/tts/"]
        D["Model Download APIs"]
        
        A --> B
        A --> C
        A --> D
        
        B --> E["TTS Models"]
        B --> F["Vocoder Models"]
        B --> G["Voice Conversion Models"]
        
        A --> H["download_model()"]
        A --> I["list_models()"]
        A --> J["model_info_by_name()"]
    end
    
    H --> K["Downloaded Model\nCheckpoint + Config"]
    
    subgraph "API Interface"
        L["TTS.api.TTS"]
        L --> A
    end
    
    subgraph "CLI Interface"
        M["bin/synthesize.py"]
        M --> A
    end
```

Sources: [TTS/utils/manage.py:30-503](), [TTS/api.py:64-127](), [TTS/bin/synthesize.py:342-373]()

### Model Storage Location

Downloaded models are stored in the user's data directory:
- Linux: `~/.local/share/tts/`
- macOS: `~/Library/Application Support/tts/`
- Windows: `C:\Users\<username>\AppData\Local\tts\`

Each model is stored in its own directory with a structure like:
```
tts_models--<language>--<dataset>--<model_name>/
├── config.json           # Model configuration
├── model_file.pth        # Model weights
├── scale_stats.npy       # Preprocessing statistics (if applicable)
├── speakers.json         # Speaker mappings (for multi-speaker models)
└── vocab.json            # Vocabulary mapping (if applicable)
```

Sources: [TTS/utils/manage.py:48-60](), [TTS/utils/manage.py:387-422]()

## Verifying Installation

After installing Coqui TTS, you can verify the installation by running:

### Command Line Interface

```bash
tts --list_models  # List available pre-trained models
```

This should display a list of available models. If this works, the installation is successful.

Sources: [TTS/bin/synthesize.py:145-151]()

### Python API

```python
from TTS.api import TTS
# List available models
tts = TTS()
models = tts.list_models()
print(models)
```

If this executes without errors, the Python API is correctly installed.

Sources: [TTS/api.py:123-126]()

## Initial Setup for First Use

After installation, follow these steps for initial setup:

1. **Download a model**: The first time you use a model, it will be automatically downloaded.
   ```bash
   tts --text "Hello world" --model_name "tts_models/en/ljspeech/tacotron2-DDC" --out_path output.wav
   ```

2. **Run the demo server** to test the web interface:
   ```bash
   tts-server --model_name "tts_models/en/ljspeech/tacotron2-DDC"
   ```
   Then navigate to http://localhost:5002/ in your web browser.

Sources: [TTS/bin/synthesize.py:367-397](), [README.md:186-225]()

## Troubleshooting Common Installation Issues

### CUDA/GPU Setup

If you want to use GPU acceleration, ensure you have:
1. A compatible NVIDIA GPU
2. CUDA toolkit installed (compatible with your PyTorch version)
3. Installed PyTorch with CUDA support

You can verify GPU support with:
```python
import torch
print("CUDA available:", torch.cuda.is_available())
```

### Python Version Errors

If you encounter errors about Python version compatibility, ensure you're using Python 3.9, 3.10, or 3.11.

Sources: [setup.py:35-36]()

### Missing Dependencies

If you encounter missing dependency errors, try installing with all extras:
```bash
pip install TTS[all]
```

For development-specific dependencies:
```bash
pip install TTS[dev]
```

Sources: [setup.py:113-119]()

### Windows-Specific Issues

On Windows, you might encounter issues with:
1. C++ compiler missing for building extensions
2. Path length limitations when downloading models

Solutions:
- Install Visual C++ Build Tools
- Enable long path support in Windows 10/11
- Use a shorter path for downloading models

Sources: [README.md:169]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TTS/.models.json](TTS/.models.json)
- [TTS/api.py](TTS/api.py)
- [TTS/bin/synthesize.py](TTS/bin/synthesize.py)
- [TTS/tts/configs/align_tts_config.py](TTS/tts/configs/align_tts_config.py)
- [TTS/tts/configs/fast_pitch_config.py](TTS/tts/configs/fast_pitch_config.py)
- [TTS/tts/configs/fast_speech_config.py](TTS/tts/configs/fast_speech_config.py)
- [TTS/tts/configs/glow_tts_config.py](TTS/tts/configs/glow_tts_config.py)
- [TTS/tts/configs/shared_configs.py](TTS/tts/configs/shared_configs.py)
- [TTS/tts/configs/speedy_speech_config.py](TTS/tts/configs/speedy_speech_config.py)
- [TTS/tts/configs/tacotron2_config.py](TTS/tts/configs/tacotron2_config.py)
- [TTS/tts/configs/tacotron_config.py](TTS/tts/configs/tacotron_config.py)
- [TTS/tts/layers/__init__.py](TTS/tts/layers/__init__.py)
- [TTS/tts/models/forward_tts.py](TTS/tts/models/forward_tts.py)
- [TTS/tts/utils/synthesis.py](TTS/tts/utils/synthesis.py)
- [TTS/tts/utils/visual.py](TTS/tts/utils/visual.py)
- [TTS/utils/io.py](TTS/utils/io.py)
- [TTS/utils/manage.py](TTS/utils/manage.py)
- [TTS/utils/synthesizer.py](TTS/utils/synthesizer.py)
- [docs/source/inference.md](docs/source/inference.md)
- [tests/data_tests/test_samplers.py](tests/data_tests/test_samplers.py)

</details>



This document explains the core components and architecture of the Coqui TTS system, detailing how different parts interact to convert text into speech. For information about specific model architectures, see [Model Architectures](#4), and for the training system, see [Training System](#5).

## High-Level Overview

Coqui TTS is built around a modular architecture that separates text processing, model management, speech synthesis, and audio generation. This modular design allows for flexibility in replacing or extending components.

```mermaid
flowchart TD
    subgraph Components["Core Architecture Components"]
        API["TTS API Layer"]
        MM["Model Manager"]
        Synth["Synthesizer"]
        Models["TTS Models"]
        Vocoders["Vocoder Models"]
        TP["Text Processing"]
        AP["Audio Processing"]
    end

    User["User Interface\n(CLI/Python/Server)"] --> API
    API --> MM
    API --> Synth
    MM --> Models
    MM --> Vocoders
    Synth --> Models
    Synth --> Vocoders
    Synth --> TP
    Models --> AP
    Vocoders --> AP
```

Sources:
- [TTS/api.py:15-86](TTS/api.py:15-86)
- [TTS/utils/synthesizer.py:25-66](TTS/utils/synthesizer.py:25-66)
- [TTS/utils/manage.py:30-61](TTS/utils/manage.py:30-61)

## Core Components

### TTS API Layer

The API layer provides a unified interface for accessing TTS functionality through various entry points:

1. **Command Line Interface (CLI)** - The `tts` command for terminal use
2. **Python API** - The `TTS.api.TTS` class for programmatic use
3. **Web Server** - The `tts-server` for browser-based interaction

The API layer serves as the entry point for all user interactions, handling initialization of the model management and synthesis components.

```mermaid
classDiagram
    class TTS {
        +models
        +speakers
        +languages
        +is_multi_speaker
        +is_multi_lingual
        +list_models()
        +tts(text, speaker_name, language_name, etc)
        +tts_to_file(text, file_path, etc)
        +voice_conversion(source_wav, target_wav)
    }

    class ModelManager {
        +list_models()
        +model_info_by_idx(model_query)
        +model_info_by_full_name(model_query_name)
        +download_model(model_name)
    }

    class Synthesizer {
        +tts_model
        +vocoder_model
        +speaker_manager
        +language_manager
        +tts(text, speaker_name, etc)
        +voice_conversion(source_wav, target_wav)
        +save_wav(wav, path)
    }

    TTS --> ModelManager : uses
    TTS --> Synthesizer : uses
```

Sources:
- [TTS/api.py:15-344](TTS/api.py:15-344)
- [TTS/bin/synthesize.py:145-490](TTS/bin/synthesize.py:145-490)

### Model Manager

The ModelManager handles all aspects of model discovery, downloading, and loading:

1. **Model Discovery**: Lists available pre-trained models from a catalog
2. **Model Download**: Fetches models from remote repositories
3. **Model Loading**: Loads model configurations and weights
4. **Path Management**: Updates file paths in configuration files

```mermaid
flowchart TD
    subgraph ModelManager["ModelManager"]
        List["List Models"]
        Download["Download Model"]
        LoadConfig["Load Config"]
        UpdatePaths["Update Paths"]
    end

    UserRequest["User Model Request"] --> CheckLocal{"Model in\nLocal Cache?"}
    CheckLocal -->|Yes| LoadModel["Load Model"]
    CheckLocal -->|No| Download
    Download --> Extract["Extract Files"]
    Extract --> UpdatePaths
    UpdatePaths --> LoadModel
    LoadModel --> ReturnModel["Return Model"]
```

Sources:
- [TTS/utils/manage.py:30-528](TTS/utils/manage.py:30-528)
- [TTS/utils/io.py:10-70](TTS/utils/io.py:10-70)

### Synthesizer

The Synthesizer orchestrates the text-to-speech process:

1. **Text Processing**: Splits text into sentences and normalizes
2. **Speaker/Language Handling**: Manages speaker and language inputs
3. **TTS Model Execution**: Runs the TTS model to generate spectrograms
4. **Vocoder Execution**: Converts spectrograms to audio waveforms
5. **Audio Post-processing**: Applies optional processing like silence trimming

```mermaid
flowchart LR
    Text["Text Input"] --> Split["Split into Sentences"]
    Split --> Process["Text Processing"]
    Process --> TTSModel["TTS Model"]

    Speaker["Speaker Input"] -->|if multi-speaker| Embedding["Speaker Embedding"]
    Embedding --> TTSModel

    Language["Language Input"] -->|if multi-lingual| LangID["Language ID"]
    LangID --> TTSModel

    TTSModel --> MelSpec["Mel Spectrogram"]
    MelSpec --> Vocoder["Vocoder Model"]
    Vocoder --> PostProcess["Audio Post-Processing"]
    PostProcess --> Audio["Audio Output"]
```

Sources:
- [TTS/utils/synthesizer.py:25-505](TTS/utils/synthesizer.py:25-505)
- [TTS/tts/utils/synthesis.py:1-343](TTS/tts/utils/synthesis.py:1-343)

## Model Hierarchy

The TTS models share a common base class (`BaseTTS`) that defines the core interface. The system supports various model architectures that can be grouped into these main families:

```mermaid
classDiagram
    BaseTTS <|-- BaseTacotron
    BaseTTS <|-- GlowTTS
    BaseTTS <|-- AlignTTS
    BaseTTS <|-- VITS
    BaseTTS <|-- ForwardTTS
    BaseTTS <|-- XTTS
    BaseTacotron <|-- Tacotron
    BaseTacotron <|-- Tacotron2
    ForwardTTS <|-- FastPitch
    ForwardTTS <|-- SpeedySpeech
    ForwardTTS <|-- FastSpeech
    
    class BaseTTS {
        +forward()
        +inference()
        +train_step()
        +eval_step()
        +load_checkpoint()
    }
    
    class BaseTacotron {
        +encoder
        +decoder
        +postnet
    }
    
    class GlowTTS {
        +encoder
        +decoder
        +duration_predictor
    }
    
    class VITS {
        +text_encoder
        +posterior_encoder
        +flow
        +duration_predictor
        +waveform_decoder
    }
    
    class ForwardTTS {
        +encoder
        +decoder
        +duration_predictor
        +aligner
    }
    
    class XTTS {
        +gpt
        +hifigan_decoder
    }
```

Sources:
- Various model configuration files such as:
  - [TTS/tts/configs/shared_configs.py:156-329](TTS/tts/configs/shared_configs.py:156-329)
  - [TTS/tts/configs/tacotron_config.py:8-229](TTS/tts/configs/tacotron_config.py:8-229)
  - [TTS/tts/configs/glow_tts_config.py:8-123](TTS/tts/configs/glow_tts_config.py:8-123)
  - [TTS/tts/models/forward_tts.py:172-534](TTS/tts/models/forward_tts.py:172-534)

## Inference Pipeline

The inference pipeline shows how text is converted to speech through the different components:

```mermaid
flowchart TB
    %% Text processing path
    Text["Text Input"] --> TextPrep["Text Preprocessing"]
    TextPrep --> Tokenizer["Tokenizer"] 
    Tokenizer --> TokenIDs["Token IDs"]
    
    %% Speaker processing (if applicable)
    SpeakerWav["Speaker Wav\n(optional)"] -->|if voice cloning| SpeakerEncoder["Speaker Encoder"]
    SpeakerEncoder --> SpeakerEmbedding["Speaker Embedding"]
    
    %% Main TTS process
    TokenIDs --> ModelInference["TTS Model Inference"]
    SpeakerEmbedding -->|if specified| ModelInference
    LanguageID["Language ID\n(optional)"] -->|if multilingual| ModelInference
    
    ModelInference --> ModelOutput["Model Output\n(Mel Spectrogram)"]
    
    %% Vocoder path
    ModelOutput --> UseVocoder{"Vocoder\nAvailable?"}
    UseVocoder -->|Yes| Vocoder["Vocoder"]
    UseVocoder -->|No| Griffin["Griffin-Lim\nAlgorithm"]
    
    Vocoder --> AudioWave["Audio Waveform"]
    Griffin --> AudioWave
    
    %% Post-processing
    AudioWave --> TrimSilence["Trim Silence\n(optional)"]
    TrimSilence --> AudioOutput["Audio Output"]
```

Sources:
- [TTS/utils/synthesizer.py:257-442](TTS/utils/synthesizer.py:257-442)
- [TTS/tts/utils/synthesis.py:116-252](TTS/tts/utils/synthesis.py:116-252)

## Configuration System

TTS models are configured through a hierarchical configuration system based on the Coqpit library:

```mermaid
classDiagram
    BaseConfig <|-- BaseTTSConfig
    BaseTTSConfig <|-- TacotronConfig
    BaseTTSConfig <|-- GlowTTSConfig
    BaseTTSConfig <|-- AlignTTSConfig
    BaseTTSConfig <|-- FastPitchConfig
    BaseTTSConfig <|-- SpeedySpeechConfig
    TacotronConfig <|-- Tacotron2Config
    
    class BaseConfig {
        +save_json()
        +load_json()
        +from_dict()
        +to_dict()
    }
    
    class BaseTTSConfig {
        +audio: BaseAudioConfig
        +use_phonemes: bool
        +phonemizer: str
        +text_cleaner: str
        +characters: CharactersConfig
        +batch_group_size: int
        +datasets: List[BaseDatasetConfig]
    }
    
    class CharactersConfig {
        +vocab_dict: Dict
        +characters: str
        +punctuations: str
        +phonemes: str
    }
```

Sources:
- [TTS/tts/configs/shared_configs.py:9-329](TTS/tts/configs/shared_configs.py:9-329)
- [TTS/tts/configs/tacotron_config.py:8-229](TTS/tts/configs/tacotron_config.py:8-229)
- [TTS/tts/configs/tacotron2_config.py:7-22](TTS/tts/configs/tacotron2_config.py:7-22)

## Usage Flow

The typical usage flow through the Coqui TTS system:

```mermaid
sequenceDiagram
    participant User as User
    participant API as TTS API
    participant MM as ModelManager
    participant Synth as Synthesizer
    participant Model as TTS Model
    participant Voc as Vocoder

    User->>API: tts(text, speaker, language)
    API->>MM: Check/Download Models
    MM-->>API: Return Model References
    API->>Synth: tts(text, speaker, language)
    Synth->>Synth: Split Text into Sentences
    
    loop For each Sentence
        Synth->>Model: synthesize(text)
        Model-->>Synth: Return Mel Spectrogram
        
        alt Vocoder Available
            Synth->>Voc: inference(mel_spectrogram)
            Voc-->>Synth: Return Waveform
        else No Vocoder
            Synth->>Synth: Use Griffin-Lim Algorithm
        end
    end
    
    Synth->>Synth: Concatenate & Post-process Audio
    Synth-->>API: Return Audio Waveform
    API-->>User: Return Audio or Save to File
```

Sources:
- [TTS/api.py:237-343](TTS/api.py:237-343)
- [docs/source/inference.md:112-176](docs/source/inference.md:112-176)

## Model Management Implementation

The ModelManager handles the lifecycle of models, from discovery to loading:

| Function | Description |
|----------|-------------|
| `list_models()` | Lists all available pre-trained models |
| `download_model(model_name)` | Downloads a model from remote repositories |
| `model_info_by_name(model_name)` | Gets information about a specific model |
| `model_info_by_idx(model_idx)` | Gets information using a model index |
| `_update_paths(output_path, config_path)` | Updates paths in the model configuration |
| `_download_github_model(model_item, output_path)` | Downloads models from GitHub releases |
| `_download_hf_model(model_item, output_path)` | Downloads models from Hugging Face |

Sources:
- [TTS/utils/manage.py:69-100](TTS/utils/manage.py:69-100)
- [TTS/utils/manage.py:227-443](TTS/utils/manage.py:227-443)

## Synthesizer Implementation

The Synthesizer coordinates the TTS process:

| Method | Description |
|--------|-------------|
| `tts(text, speaker_name, language_name, etc)` | Generates speech for the given text |
| `voice_conversion(source_wav, target_wav)` | Converts voice from source to target |
| `split_into_sentences(text)` | Splits text into sentences for processing |
| `save_wav(wav, path, pipe_out)` | Saves generated audio to a file |
| `_load_tts(tts_checkpoint, tts_config_path, use_cuda)` | Loads a TTS model |
| `_load_vocoder(model_file, model_config, use_cuda)` | Loads a vocoder model |

Sources:
- [TTS/utils/synthesizer.py:257-505](TTS/utils/synthesizer.py:257-505)
- [TTS/tts/utils/synthesis.py:67-112](TTS/tts/utils/synthesis.py:67-112)

## Conclusion

The Coqui TTS core architecture provides a modular and extensible framework for text-to-speech synthesis. It separates concerns between model management, synthesis orchestration, and model implementation, allowing for flexibility in how models are developed, trained, and deployed.

The system's design supports a wide range of TTS models from traditional encoder-attention-decoder models like Tacotron to modern end-to-end approaches like VITS and XTTS. The common interfaces and abstractions make it easy to extend with new model architectures while maintaining compatibility with the existing ecosystem.

---

# Page: API Overview

# API Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TTS/.models.json](TTS/.models.json)
- [TTS/api.py](TTS/api.py)
- [TTS/bin/synthesize.py](TTS/bin/synthesize.py)
- [TTS/tts/utils/synthesis.py](TTS/tts/utils/synthesis.py)
- [TTS/utils/manage.py](TTS/utils/manage.py)
- [TTS/utils/synthesizer.py](TTS/utils/synthesizer.py)
- [docs/source/inference.md](docs/source/inference.md)

</details>



This document provides an overview of the Coqui TTS API, explaining its main components, interfaces, and usage patterns. The API offers multiple ways to interact with the TTS system, including a Python API, command-line interface, and server interface. For information on training models, see [Training System](#5).

## Key Components and Architecture

The Coqui TTS API consists of several key components that work together to provide text-to-speech synthesis:

```mermaid
graph TD
    subgraph "User Interfaces"
        PythonAPI["Python API (TTS class)"]
        CLI["Command Line Interface (tts)"]
        Server["TTS Server"]
    end

    subgraph "Core Components"
        Synth["Synthesizer"]
        MM["ModelManager"]
    end

    subgraph "Models"
        TTSM["TTS Models"]
        VM["Vocoder Models"]
        VCM["Voice Conversion Models"]
    end

    PythonAPI --> Synth
    PythonAPI --> MM
    CLI --> Synth
    CLI --> MM
    Server --> Synth
    Server --> MM
    
    Synth --> TTSM
    Synth --> VM
    Synth --> VCM
    MM --> TTSM
    MM --> VM
    MM --> VCM
```

Sources: [TTS/api.py:15-459](), [TTS/utils/synthesizer.py:25-506](), [TTS/utils/manage.py:30-528]()

### Main API Components

1. **TTS Class** (`TTS.api.TTS`): The main entry point for programmatic access
2. **Synthesizer** (`TTS.utils.synthesizer.Synthesizer`): Coordinates the synthesis process
3. **ModelManager** (`TTS.utils.manage.ModelManager`): Handles model downloading and loading

## Python API Interface

The Python API is provided through the `TTS` class, which is designed to be a high-level interface for text-to-speech synthesis.

```mermaid
classDiagram
    class TTS {
        +models: list
        +speakers: list
        +languages: list
        +is_multi_speaker: bool
        +is_multi_lingual: bool
        +load_model_by_name(model_name)
        +tts(text, speaker, language, speaker_wav)
        +tts_to_file(text, file_path)
        +voice_conversion(source_wav, target_wav)
        +tts_with_vc(text, speaker_wav)
    }
```

Sources: [TTS/api.py:15-459]()

### Basic Usage

```python
from TTS.api import TTS

# Get device
device = "cuda" if torch.cuda.is_available() else "cpu"

# List available models
print(TTS().list_models())

# Initialize TTS with a specific model
tts = TTS("tts_models/en/ljspeech/tacotron2-DDC").to(device)

# Synthesize speech
wav = tts.tts("Hello, world!")

# Save to file
tts.tts_to_file("Hello, world!", file_path="output.wav")
```

### Multi-speaker and Multi-lingual Models

```python
# Initialize multi-lingual, voice-cloning model
tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to(device)

# Voice cloning in different languages
tts.tts_to_file(text="Hello world!", speaker_wav="my/cloning/audio.wav", language="en", file_path="output_en.wav")
tts.tts_to_file(text="Bonjour le monde!", speaker_wav="my/cloning/audio.wav", language="fr", file_path="output_fr.wav")
```

### Voice Conversion

```python
# Initialize voice conversion model
tts = TTS("voice_conversion_models/multilingual/vctk/freevc24").to(device)

# Convert voice from source to target
tts.voice_conversion_to_file(source_wav="source.wav", target_wav="target.wav", file_path="output.wav")
```

Sources: [TTS/api.py:237-289](), [TTS/api.py:290-343](), [TTS/api.py:345-379](), [README.md:189-236]()

## Command Line Interface

The CLI is provided through the `tts` command, which is implemented in `TTS/bin/synthesize.py`.

```mermaid
graph LR
    subgraph "Command Line Arguments"
        text["--text"]
        model["--model_name"]
        output["--out_path"]
        voice["--speaker_idx/--speaker_wav"]
        lang["--language_idx"]
        vocoder["--vocoder_name"]
        vc["--source_wav/--target_wav"]
    end

    subgraph "Operations"
        basic["Basic Synthesis"]
        multi["Multi-speaker Synthesis"]
        multi_lang["Multi-lingual Synthesis"]
        voice_clone["Voice Cloning"]
        voice_conversion["Voice Conversion"]
    end

    text --> basic
    model --> basic
    output --> basic
    
    voice --> multi
    voice --> voice_clone
    lang --> multi_lang
    
    vc --> voice_conversion
```

Sources: [TTS/bin/synthesize.py:1-495]()

### Basic CLI Usage

```bash
# List available models
tts --list_models

# Get model info
tts --model_info_by_name "tts_models/en/ljspeech/tacotron2-DDC"

# Synthesize speech
tts --text "Hello, world!" --model_name "tts_models/en/ljspeech/tacotron2-DDC" --out_path "output.wav"

# Multi-speaker synthesis
tts --text "Hello, world!" --model_name "tts_models/en/vctk/vits" --speaker_idx "p225" --out_path "output.wav"

# Voice cloning
tts --text "Hello, world!" --model_name "tts_models/multilingual/multi-dataset/xtts_v2" \
    --speaker_wav "my/cloning/audio.wav" --language_idx "en" --out_path "output.wav"

# Voice conversion
tts --model_name "voice_conversion_models/multilingual/vctk/freevc24" \
    --source_wav "source.wav" --target_wav "target.wav" --out_path "output.wav"
```

Sources: [TTS/bin/synthesize.py:144-494](), [README.md:266-386]()

## Model Management

The `ModelManager` class handles downloading, loading, and organization of models.

```mermaid
classDiagram
    class ModelManager {
        +models_dict
        +output_prefix
        +list_models()
        +download_model(model_name)
        +model_info_by_idx(idx)
        +model_info_by_full_name(name)
    }
```

### Model Organization

Models in Coqui TTS are organized hierarchically following this pattern:

```
<model_type>/<language>/<dataset>/<model_name>
```

For example: `tts_models/en/ljspeech/tacotron2-DDC`

1. **Model Type**: 
   - `tts_models`: Text-to-speech models
   - `vocoder_models`: Vocoder models
   - `voice_conversion_models`: Voice conversion models

2. **Language**: Language code (e.g., `en`, `fr`, `multilingual`)

3. **Dataset**: Dataset used for training (e.g., `ljspeech`, `vctk`)

4. **Model Name**: Specific model architecture (e.g., `tacotron2-DDC`, `vits`, `xtts_v2`)

Sources: [TTS/utils/manage.py:30-528](), [TTS/.models.json:1-732]()

### Model Download Process

```mermaid
graph TD
    request["Request Model"] --> check["Check Local Cache"]
    check -->|Not Found| download["Download Model Files"]
    download --> extract["Extract Files"]
    extract --> update["Update Config Paths"]
    update --> ready["Model Ready"]
    check -->|Found| ready
```

Sources: [TTS/utils/manage.py:383-422]()

## Synthesis Process

The `Synthesizer` class coordinates the synthesis process:

```mermaid
graph LR
    subgraph "Input Processing"
        text["Text Input"] --> split["Split Sentences"]
        split --> tokenize["Tokenize Text"]
    end
    
    subgraph "Speaker Processing"
        speaker_id["Speaker ID"] --> embed["Get Speaker Embedding"]
        speaker_wav["Speaker WAV"] --> compute["Compute Speaker Embedding"]
    end
    
    subgraph "Synthesis"
        tokenize --> tts_model["TTS Model"]
        embed --> tts_model
        compute --> tts_model
        tts_model --> spec["Mel Spectrogram"]
        spec --> vocoder["Vocoder"]
        vocoder --> audio["Audio Output"]
    end
```

Sources: [TTS/utils/synthesizer.py:257-505](), [TTS/tts/utils/synthesis.py:116-252]()

### Synthesis Steps

1. **Text Processing**:
   - Split text into sentences (optionally)
   - Convert text to token IDs using the model's tokenizer

2. **Speaker/Language Processing**:
   - For multi-speaker models: Get speaker embedding from ID or compute from WAV
   - For multi-lingual models: Get language ID

3. **TTS Model Forward Pass**:
   - Feed tokens and speaker/language info to TTS model
   - Generate mel spectrograms

4. **Vocoder Processing**:
   - Convert mel spectrograms to audio waveforms
   - Some models (like VITS, XTTS) have integrated vocoders

5. **Post-processing**:
   - Trim silence
   - Normalize audio

Sources: [TTS/utils/synthesizer.py:257-505](), [TTS/tts/utils/synthesis.py:116-252]()

## API Call Flow

The following diagram shows the flow of a typical API call:

```mermaid
sequenceDiagram
    participant User
    participant TTS
    participant ModelManager
    participant Synthesizer
    participant TTSModel
    participant Vocoder
    
    User->>TTS: tts("Hello world!", speaker_wav="audio.wav")
    TTS->>ModelManager: download_model(model_name)
    ModelManager-->>TTS: model_path, config_path
    TTS->>Synthesizer: tts(text, speaker_wav)
    Synthesizer->>Synthesizer: split_into_sentences(text)
    loop For each sentence
        Synthesizer->>TTSModel: synthesize(sentence, speaker_wav)
        TTSModel-->>Synthesizer: spectrogram
        Synthesizer->>Vocoder: inference(spectrogram)
        Vocoder-->>Synthesizer: waveform
    end
    Synthesizer-->>TTS: wav
    TTS-->>User: wav
```

Sources: [TTS/api.py:237-289](), [TTS/utils/synthesizer.py:257-505]()

## Using the API with Different Model Types

### Basic Single-speaker TTS

```python
tts = TTS("tts_models/en/ljspeech/tacotron2-DDC")
wav = tts.tts("Hello world!")
```

### Multi-speaker TTS

```python
tts = TTS("tts_models/en/vctk/vits")
# List available speakers
print(tts.speakers)
# Use specific speaker
wav = tts.tts("Hello world!", speaker=tts.speakers[0])
```

### Voice Cloning with Speaker Reference

```python
tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")
wav = tts.tts("Hello world!", speaker_wav="my/cloning/audio.wav", language="en")
```

### Voice Conversion

```python
tts = TTS("voice_conversion_models/multilingual/vctk/freevc24")
wav = tts.voice_conversion(source_wav="source.wav", target_wav="target.wav")
```

### TTS with Voice Conversion

```python
# Use any TTS model with voice conversion
tts = TTS("tts_models/en/ljspeech/tacotron2-DDC")
wav = tts.tts_with_vc("Hello world!", speaker_wav="target.wav")
```

Sources: [TTS/api.py:237-459](), [README.md:189-236]()

## Summary

The Coqui TTS API provides flexible interfaces for text-to-speech synthesis through:

1. **Python API**: For programmatic access and integration
2. **Command Line Interface**: For quick testing and batch processing
3. **TTS Server**: For interactive web-based usage

These interfaces support a wide range of use cases:
- Basic text-to-speech synthesis
- Multi-speaker synthesis
- Multi-lingual synthesis
- Voice cloning
- Voice conversion

The API is built around a modular architecture that separates concerns:
- The `TTS` class provides a high-level interface
- The `Synthesizer` handles the synthesis process
- The `ModelManager` manages model downloading and loading
- TTS models convert text to spectrograms
- Vocoders convert spectrograms to audio

This design allows for flexibility in how the TTS system is used, whether for simple text-to-speech tasks or more complex voice cloning and conversion scenarios.

Sources: [TTS/api.py:15-459](), [TTS/utils/synthesizer.py:25-506](), [TTS/utils/manage.py:30-528](), [README.md:189-386]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TTS/.models.json](TTS/.models.json)
- [TTS/api.py](TTS/api.py)
- [TTS/bin/synthesize.py](TTS/bin/synthesize.py)
- [TTS/tts/utils/synthesis.py](TTS/tts/utils/synthesis.py)
- [TTS/utils/io.py](TTS/utils/io.py)
- [TTS/utils/manage.py](TTS/utils/manage.py)
- [TTS/utils/synthesizer.py](TTS/utils/synthesizer.py)
- [docs/source/inference.md](docs/source/inference.md)

</details>



The Model Management system in Coqui TTS is responsible for discovering, downloading, loading, and managing TTS models, vocoder models, and voice conversion models. This page documents how the model management system works and how to interact with it.

For information about using these models for speech synthesis, see [Inference](#6).

## Overview

The Model Management system provides a unified interface for accessing pre-trained models, whether they are:
- Downloaded from the internet
- Loaded from local files
- Bundled with the TTS library

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interface"]
        PyAPI["Python API"]
        Server["Web Server"]
    end
    
    subgraph "Model Management System"
        MM["ModelManager"]
        Cache["Local Model Cache"]
        ModelList["Models Catalog<br/>(.models.json)"]
    end
    
    subgraph "Target Models"
        TTSModels["TTS Models"]
        Vocoders["Vocoder Models"]
        VCModels["Voice Conversion Models"]
    end
    
    CLI --> MM
    PyAPI --> MM
    Server --> MM
    
    MM --> ModelList
    MM --> Cache
    MM --> TTSModels
    MM --> Vocoders
    MM --> VCModels
```

Sources: 
- [TTS/utils/manage.py:30-74](TTS/utils/manage.py:30-74)
- [README.md:136-198](README.md:136-198)

## Core Components

The model management system consists of two main components:

1. **ModelManager Class**: Implements the core functionality for managing models
2. **Models Catalog**: A JSON file (`.models.json`) that contains information about available pre-trained models

### ModelManager Class

The `ModelManager` class is the central component of the model management system. It handles:

- Reading and parsing the models catalog
- Listing available models
- Providing model information
- Downloading models from remote sources
- Loading models for use

```mermaid
classDiagram
    class ModelManager {
        +models_dict: Dict
        +output_prefix: str
        +progress_bar: bool
        +verbose: bool
        +read_models_file(file_path)
        +list_models()
        +list_tts_models()
        +list_vocoder_models()
        +list_vc_models()
        +model_info_by_idx(model_query)
        +model_info_by_full_name(model_query_name)
        +download_model(model_name)
        +_download_github_model(model_item, output_path)
        +_download_hf_model(model_item, output_path)
        +_download_tar_file(model_download_uri, output_path)
        +_download_zip_file(file_url, output_folder)
        +_update_paths(output_path, config_path)
    }
```

Sources:
- [TTS/utils/manage.py:30-74](TTS/utils/manage.py:30-74)
- [TTS/utils/manage.py:74-176](TTS/utils/manage.py:74-176)
- [TTS/utils/manage.py:177-212](TTS/utils/manage.py:177-212)

### Models Catalog

The models catalog (`.models.json`) is a structured JSON file that contains detailed information about available pre-trained models. The catalog is organized by:

1. Model type (TTS, vocoder, voice conversion)
2. Language
3. Dataset
4. Model name

Each model entry contains metadata such as:
- Download URL(s)
- Default vocoder (for TTS models)
- License information
- Author information
- Model hash for version checking

```mermaid
graph TD
    subgraph "Models Catalog Structure"
        Root["root"]
        ModelTypes["Model Types<br/>(tts_models, vocoder_models, voice_conversion_models)"]
        Languages["Languages<br/>(en, fr, de, multilingual, etc.)"]
        Datasets["Datasets<br/>(ljspeech, vctk, etc.)"]
        Models["Models<br/>(tacotron2, vits, etc.)"]
        Metadata["Metadata<br/>(url, license, author, etc.)"]
        
        Root --> ModelTypes
        ModelTypes --> Languages
        Languages --> Datasets
        Datasets --> Models
        Models --> Metadata
    end
```

Sources:
- [TTS/.models.json:1-100](TTS/.models.json:1-100)
- [TTS/utils/manage.py:62-68](TTS/utils/manage.py:62-68)

## Model Organization

### Model Types

The model management system organizes models into three main categories:

1. **TTS Models**: Text-to-speech models that convert text to spectrograms or directly to audio
2. **Vocoder Models**: Models that convert spectrograms to audio waveforms
3. **Voice Conversion Models**: Models that transform voice characteristics of audio

### Model Naming Convention

Models follow a standardized naming convention that reflects their organization in the catalog:

`<model_type>/<language>/<dataset>/<model_name>`

For example:
- `tts_models/en/ljspeech/tacotron2-DDC`
- `vocoder_models/en/ljspeech/hifigan_v2`
- `voice_conversion_models/multilingual/vctk/freevc24`

This naming convention is used throughout the system to identify and refer to models.

### Special Model Types

The system also supports special model types with custom handling:

1. **Fairseq Models**: Pre-trained models from the Fairseq project, supporting 1100+ languages
2. **XTTS Models**: Cross-lingual TTS models that may have special versioning requirements

Sources:
- [TTS/utils/manage.py:177-212](TTS/utils/manage.py:177-212)
- [TTS/utils/manage.py:241-258](TTS/utils/manage.py:241-258)
- [TTS/utils/manage.py:259-307](TTS/utils/manage.py:259-307)

## Model Storage and Caching

### Local Storage Directory

Downloaded models are stored in a user-specific data directory:

- Default location: `~/.coqui/tts`
- Each model is stored in its own subdirectory using the format: `<model_type>--<language>--<dataset>--<model_name>`

### Model Files

Each downloaded model typically includes:
- Model checkpoint file(s) (`.pth`)
- Configuration file (`config.json`)
- Additional files if applicable (speaker encodings, scale statistics, etc.)

### Caching Mechanism

The system implements caching mechanisms to avoid redundant downloads:
- Models are only downloaded if they don't exist locally
- Model hashes are checked to ensure consistency and trigger updates when needed
- Downloaded files are cached to improve performance for repeated access

Sources:
- [TTS/utils/manage.py:45-59](TTS/utils/manage.py:45-59)
- [TTS/utils/manage.py:425-446](TTS/utils/manage.py:425-446)
- [TTS/utils/io.py:27-54](TTS/utils/io.py:27-54)

## Discovering and Listing Models

### Listing Available Models

The model management system provides methods to list available models:

```python
# Initialize the model manager
from TTS.utils.manage import ModelManager
manager = ModelManager()

# List all available models
manager.list_models()

# List only TTS models
manager.list_tts_models()

# List only vocoder models
manager.list_vocoder_models()

# List only voice conversion models
manager.list_vc_models()

# List available languages
manager.list_langs()

# List available datasets
manager.list_datasets()
```

These methods are also available through the command-line interface:

```bash
tts --list_models
```

### Getting Model Information

The system provides methods to get detailed information about a specific model:

```python
# Get information by model index
manager.model_info_by_idx("tts_models/3")

# Get information by full model name
manager.model_info_by_full_name("tts_models/en/ljspeech/tacotron2-DDC")
```

These methods are also available through the command-line interface:

```bash
tts --model_info_by_idx "tts_models/3"
tts --model_info_by_name "tts_models/en/ljspeech/tacotron2-DDC"
```

Sources:
- [TTS/utils/manage.py:70-100](TTS/utils/manage.py:70-100)
- [TTS/utils/manage.py:102-175](TTS/utils/manage.py:102-175)
- [TTS/bin/synthesize.py:144-334](TTS/bin/synthesize.py:144-334)

## Model Download and Loading Process

### Download Process

The model download process follows these steps:

1. Parse the model name to determine model type, language, dataset, and model name
2. Retrieve model metadata from the models catalog
3. Create the output directory if it doesn't exist
4. Download the model files (checkpoint, config, etc.) from the specified URL
5. Update the paths in the config file to match the local environment
6. Return the paths to the model files for loading

```mermaid
flowchart TD
    Start("Download Request") --> ParseName["Parse Model Name<br/>(type/language/dataset/model)"]
    ParseName --> GetMetadata["Get Model Metadata<br/>from Catalog"]
    GetMetadata --> CheckExists{"Model Already<br/>Downloaded?"}
    
    CheckExists -->|Yes| CheckHash{"Hash Match?"}
    CheckExists -->|No| CreateDir["Create Output Directory"]
    
    CheckHash -->|Yes| Return["Return Existing Model Paths"]
    CheckHash -->|No| CreateDir
    
    CreateDir --> CheckTOS{"Terms of Service<br/>Required?"}
    CheckTOS -->|Yes| PromptTOS["Prompt User to<br/>Accept ToS"]
    CheckTOS -->|No| DownloadFiles["Download Model Files"]
    
    PromptTOS --> AcceptTOS{"ToS Accepted?"}
    AcceptTOS -->|Yes| DownloadFiles
    AcceptTOS -->|No| Abort["Abort Download"]
    
    DownloadFiles --> UpdatePaths["Update Paths in Config"]
    UpdatePaths --> FindFiles["Find Model and Config Files"]
    FindFiles --> Return
```

Sources:
- [TTS/utils/manage.py:372-422](TTS/utils/manage.py:372-422)
- [TTS/utils/manage.py:229-258](TTS/utils/manage.py:229-258)
- [TTS/utils/manage.py:309-348](TTS/utils/manage.py:309-348)

### Path Updates

After downloading, the system updates paths in the model configuration to match the local environment:

- Audio statistics path
- Speaker embedding file paths
- Speaker IDs file paths
- Speaker encoder file paths

This ensures that the model can find all necessary files when loaded.

Sources:
- [TTS/utils/manage.py:463-526](TTS/utils/manage.py:463-526)

### Loading Process in the API

The TTS API provides a high-level interface for loading models:

```python
from TTS.api import TTS

# Load a model by name
tts = TTS(model_name="tts_models/en/ljspeech/tacotron2-DDC")

# Load a model from local files
tts = TTS(model_path="/path/to/model.pth", config_path="/path/to/config.json")
```

Behind the scenes, this performs these steps:

1. Downloads the model if not already available
2. For TTS models, also downloads the default vocoder if specified
3. Initializes the Synthesizer with the downloaded model and vocoder
4. Sets up additional components like speaker encoders if applicable

Sources:
- [TTS/api.py:138-189](TTS/api.py:138-189)
- [TTS/api.py:190-213](TTS/api.py:190-213)

## Integration with the Synthesizer

The model management system integrates closely with the Synthesizer class, which uses the loaded models for speech synthesis.

```mermaid
sequenceDiagram
    participant User
    participant TTS_API as "TTS API"
    participant ModelManager
    participant Synthesizer
    
    User->>TTS_API: Load model by name
    TTS_API->>ModelManager: download_model(model_name)
    ModelManager-->>TTS_API: model_path, config_path, etc.
    
    TTS_API->>Synthesizer: Initialize with model paths
    Synthesizer->>Synthesizer: Load model from paths
    
    User->>TTS_API: tts(text, ...)
    TTS_API->>Synthesizer: tts(text, ...)
    Synthesizer-->>TTS_API: Generated audio
    TTS_API-->>User: Return audio
```

The Synthesizer class:
- Loads the TTS model using the paths provided by the model manager
- Loads the vocoder model if applicable
- Performs text-to-speech synthesis using the loaded models
- Handles auxiliary functions like speaker encoders and voice conversion

Sources:
- [TTS/utils/synthesizer.py:25-112](TTS/utils/synthesizer.py:25-112)
- [TTS/utils/synthesizer.py:168-226](TTS/utils/synthesizer.py:168-226)
- [TTS/tts/utils/synthesis.py:116-252](TTS/tts/utils/synthesis.py:116-252)

## Usage Examples

### Command-Line Interface

```bash
# List available models
tts --list_models

# Get information about a specific model
tts --model_info_by_name "tts_models/en/ljspeech/tacotron2-DDC"

# Run TTS with a pre-trained model
tts --text "Hello, world!" --model_name "tts_models/en/ljspeech/tacotron2-DDC" --out_path output.wav

# Run TTS with a pre-trained model and a specific vocoder
tts --text "Hello, world!" --model_name "tts_models/en/ljspeech/tacotron2-DDC" \
    --vocoder_name "vocoder_models/en/ljspeech/hifigan_v2" --out_path output.wav
```

### Python API

```python
import torch
from TTS.api import TTS

# Get device
device = "cuda" if torch.cuda.is_available() else "cpu"

# List available models
print(TTS().list_models())

# Load a model
tts = TTS("tts_models/en/ljspeech/tacotron2-DDC").to(device)

# Generate speech
wav = tts.tts("Hello, world!")
tts.tts_to_file("Hello, world!", file_path="output.wav")

# Load a multi-speaker model
tts = TTS("tts_models/en/vctk/vits").to(device)
print(tts.speakers)  # List available speakers
wav = tts.tts("Hello, world!", speaker=tts.speakers[0])

# Load a multi-lingual model
tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to(device)
print(tts.languages)  # List available languages
wav = tts.tts("Hello, world!", speaker_wav="my/speaker/sample.wav", language="en")
```

Sources:
- [TTS/bin/synthesize.py:144-490](TTS/bin/synthesize.py:144-490)
- [TTS/api.py:192-458](TTS/api.py:192-458)
- [docs/source/inference.md:112-192](docs/source/inference.md:112-192)

## Advanced Features

### Terms of Service Handling

Some models (particularly commercial ones) require accepting terms of service:

- The model manager checks if ToS acceptance is required for a model
- If required, it prompts the user to accept the terms
- The acceptance is stored in a file to avoid prompting on every use
- ToS acceptance can be bypassed by setting the `COQUI_TOS_AGREED` environment variable

```python
# Check if ToS is required and accepted
if not manager.tos_agreed(model_item, model_path):
    if not manager.ask_tos(model_path):
        raise Exception("You must agree to the terms of service to use this model.")
```

Sources:
- [TTS/utils/manage.py:309-332](TTS/utils/manage.py:309-332)

### Model Versioning and Updates

The model manager supports versioning and updates of models:

- Each model can have a hash or version identifier
- When downloading a model, the manager checks if the local version matches the catalog version
- If the versions don't match, the model is automatically re-downloaded
- This ensures that users always have the latest version of a model

Sources:
- [TTS/utils/manage.py:385-410](TTS/utils/manage.py:385-410)

### Custom Model Paths

The model manager supports loading models from custom paths:

- Models can be loaded directly from local files
- This is useful for using custom or fine-tuned models
- The model manager will update paths in the config to ensure proper loading

```python
# Load a model from a custom path
tts = TTS(model_path="/path/to/model.pth", config_path="/path/to/config.json")
```

Sources:
- [TTS/api.py:190-213](TTS/api.py:190-213)
- [TTS/bin/synthesize.py:375-417](TTS/bin/synthesize.py:375-417)

## Integration with Inference Pipeline

The model management system is a critical component of the inference pipeline:

```mermaid
flowchart LR
    subgraph "User Interface"
        CLI["Command Line Interface"]
        API["Python API"]
        Server["Web Server"]
    end
    
    subgraph "Model Management"
        ModelManager["ModelManager"]
        DownloadCache["Download Cache"]
    end
    
    subgraph "Inference Pipeline"
        TextProcessing["Text Processing"]
        TTS_Model["TTS Model"]
        Vocoder["Vocoder Model"]
        PostProcessing["Post-Processing"]
    end
    
    CLI --> ModelManager
    API --> ModelManager
    Server --> ModelManager
    
    ModelManager --> DownloadCache
    ModelManager --> TTS_Model
    ModelManager --> Vocoder
    
    TextProcessing --> TTS_Model
    TTS_Model --> Vocoder
    Vocoder --> PostProcessing
    
    PostProcessing --> Output["Audio Output"]
```

When a user requests TTS synthesis, the flow is:

1. User selects a model via CLI, Python API, or web server
2. Model manager downloads the model if not already available
3. Model manager loads the model and passes it to the Synthesizer
4. Synthesizer processes the text and generates audio using the loaded model
5. Audio is returned to the user

Sources:
- [TTS/utils/synthesizer.py:257-505](TTS/utils/synthesizer.py:257-505)
- [TTS/api.py:237-289](TTS/api.py:237-289)
- [TTS/bin/synthesize.py:422-490](TTS/bin/synthesize.py:422-490)

## Summary

The Model Management system in Coqui TTS provides a comprehensive solution for discovering, downloading, and loading TTS models. The system features:

- A structured catalog of pre-trained models
- Methods for listing and selecting models
- Automatic downloading and caching of models
- Path management for local model files
- Integration with the Synthesizer for seamless text-to-speech conversion
- Support for special model types like Fairseq and XTTS
- Terms of Service handling for commercial models

This system enables users to easily access and use a wide variety of TTS models, from simple single-speaker models to complex multi-lingual, multi-speaker models, without having to manually manage model files or dependencies.

---

# Page: Model Architectures

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/tts/layers/generic/wavenet.py](TTS/tts/layers/generic/wavenet.py)
- [TTS/tts/layers/glow_tts/decoder.py](TTS/tts/layers/glow_tts/decoder.py)
- [TTS/tts/layers/glow_tts/duration_predictor.py](TTS/tts/layers/glow_tts/duration_predictor.py)
- [TTS/tts/layers/glow_tts/encoder.py](TTS/tts/layers/glow_tts/encoder.py)
- [TTS/tts/layers/glow_tts/glow.py](TTS/tts/layers/glow_tts/glow.py)
- [TTS/tts/layers/glow_tts/transformer.py](TTS/tts/layers/glow_tts/transformer.py)
- [TTS/tts/layers/vits/networks.py](TTS/tts/layers/vits/networks.py)
- [TTS/tts/layers/vits/stochastic_duration_predictor.py](TTS/tts/layers/vits/stochastic_duration_predictor.py)
- [TTS/tts/models/align_tts.py](TTS/tts/models/align_tts.py)
- [TTS/tts/models/base_tacotron.py](TTS/tts/models/base_tacotron.py)
- [TTS/tts/models/glow_tts.py](TTS/tts/models/glow_tts.py)
- [TTS/tts/models/tacotron.py](TTS/tts/models/tacotron.py)
- [TTS/tts/models/tacotron2.py](TTS/tts/models/tacotron2.py)
- [TTS/vocoder/layers/melgan.py](TTS/vocoder/layers/melgan.py)

</details>



This wiki page provides a detailed overview of the text-to-speech model architectures implemented in the Coqui TTS framework. It covers the design, components, and relationships between different model types, helping developers understand how these architectures function and how they're implemented in the codebase.

For information about training these models, see [Training System](#5), and for inference, see [Inference](#6).

## Model Hierarchy

Coqui TTS implements several major TTS model architectures that share common base classes but employ different approaches to speech synthesis. The following diagram shows the inheritance hierarchy of the main model types:

```mermaid
classDiagram
    BaseTTS <|-- BaseTacotron
    BaseTTS <|-- GlowTTS
    BaseTTS <|-- AlignTTS
    BaseTTS <|-- VITS
    BaseTTS <|-- XTTS
    BaseTacotron <|-- Tacotron
    BaseTacotron <|-- Tacotron2
    
    class BaseTTS {
        +forward()
        +inference()
        +train_step()
        +eval_step()
        +load_checkpoint()
    }
    
    class BaseTacotron {
        +encoder
        +decoder
        +postnet
        +embedding
        +compute_masks()
        +compute_gst()
    }
    
    class GlowTTS {
        +encoder
        +decoder
        +duration_predictor
        +inference()
        +inference_with_MAS()
    }
    
    class AlignTTS {
        +encoder
        +decoder
        +duration_predictor
        +mdn_block
        +compute_align_path()
    }
    
    class Tacotron {
        +encoder: Encoder
        +decoder: Decoder
        +postnet: PostCBHG
    }
    
    class Tacotron2 {
        +encoder: Encoder
        +decoder: Decoder
        +postnet: Postnet
    }
```

Sources: 
- [TTS/tts/models/base_tts.py]()
- [TTS/tts/models/base_tacotron.py]()
- [TTS/tts/models/glow_tts.py]()
- [TTS/tts/models/align_tts.py]()
- [TTS/tts/models/tacotron.py]()
- [TTS/tts/models/tacotron2.py]()

## Base Model Structure

All TTS models inherit from the `BaseTTS` class, which provides common functionality:

```mermaid
flowchart TD
    subgraph BaseTTS["BaseTTS Common Flow"]
        Input["Text Input"] --> Tokenizer["Tokenizer"]
        Tokenizer --> Forward["forward()"]
        Forward --> Model["Model-specific processing"]
        Model --> Output["Spectrogram Output"]
        
        Input2["Text Input"] --> Inference["inference()"]
        Inference --> ModelInf["Model-specific inference"]
        ModelInf --> Output2["Spectrogram Output"]
        
        Train["train_step()"] --> Forward
        Eval["eval_step()"] --> Forward
    end
```

The `BaseTTS` class defines the interface that all TTS models must implement:

- `forward()`: Main computation path during training
- `inference()`: Generation path during inference (typically without teacher forcing)
- `train_step()`: Training loop function
- `eval_step()`: Evaluation function
- `load_checkpoint()`: Model loading function

Models differ in how they process inputs (text) to produce outputs (spectrograms), their internal architectures, and how they address key challenges in TTS such as alignment between text and speech.

Sources:
- [TTS/tts/models/base_tts.py]()

## GlowTTS Model Architecture

GlowTTS is a flow-based generative model that enables fast, parallel text-to-speech synthesis.

### Key Characteristics:
- **Flow-based generative model** - uses normalizing flows for invertible transformations
- **Non-autoregressive** - generates all spectrogram frames in parallel
- **Monotonic alignment search** - learns alignments without attention mechanisms

### Architecture Diagram:

```mermaid
flowchart TD
    Input["Text Input"] --> Embed["Character Embedding"]
    Embed --> Encoder["Encoder"]
    Encoder --> Mean["Mean μ"]
    Encoder --> LogVar["Log Variance σ"]
    Encoder --> DurPredictor["Duration Predictor"]
    
    subgraph Training["Training Path"]
        Mean --> MAS["Monotonic Alignment Search"]
        LogVar --> MAS
        Target["Target Mel-Spectrogram"] --> DecoderBack["Backward Decoder"]
        DecoderBack --> Z["Latent Z"]
        Z --> MAS
        MAS --> AlignDur["Aligned Durations"]
    end
    
    subgraph Inference["Inference Path"]
        DurPredictor --> Durations["Predicted Durations"]
        Durations --> LengthReg["Length Regulator"]
        Mean --> LengthReg
        LogVar --> LengthReg
        LengthReg --> Flow["Flow-based Decoder"]
        NoiseGen["Noise Generator"] --> Flow
    end
    
    Flow --> MelSpec["Mel-Spectrogram"]
```

### Key Components:

1. **Encoder**: Transforms text embeddings into a latent distribution (mean and log variance)
   ```python
   self.encoder = Encoder(
       self.num_chars,
       out_channels=self.out_channels,
       hidden_channels=self.hidden_channels_enc,
       hidden_channels_dp=self.hidden_channels_dp,
       encoder_type=self.encoder_type,
       encoder_params=self.encoder_params,
       mean_only=self.mean_only,
       use_prenet=self.use_encoder_prenet,
       dropout_p_dp=self.dropout_p_dp,
       c_in_channels=self.c_in_channels,
   )
   ```

2. **Duration Predictor**: Predicts the duration of each input token
   ```python
   # In Encoder class:
   self.duration_predictor = DurationPredictor(
       hidden_channels + c_in_channels, hidden_channels_dp, 3, dropout_p_dp
   )
   ```

3. **Decoder**: Flow-based decoder to transform latent variables to mel-spectrograms
   ```python
   self.decoder = Decoder(
       self.out_channels,
       self.hidden_channels_dec,
       self.kernel_size_dec,
       self.dilation_rate,
       self.num_flow_blocks_dec,
       self.num_block_layers,
       dropout_p=self.dropout_p_dec,
       num_splits=self.num_splits,
       num_squeeze=self.num_squeeze,
       sigmoid_scale=self.sigmoid_scale,
       c_in_channels=self.c_in_channels,
   )
   ```

4. **Flow Layers**: Series of invertible transformations in the decoder
   ```python
   # In Decoder class:
   self.flows.append(ActNorm(channels=in_channels * num_squeeze))
   self.flows.append(InvConvNear(channels=in_channels * num_squeeze, num_splits=num_splits))
   self.flows.append(CouplingBlock(...))
   ```

5. **Monotonic Alignment Search**: Algorithm to learn the alignment between text and speech during training
   ```python
   # Finding the alignment path:
   with torch.no_grad():
       o_scale = torch.exp(-2 * o_log_scale)
       logp1 = torch.sum(-0.5 * math.log(2 * math.pi) - o_log_scale, [1]).unsqueeze(-1)
       logp2 = torch.matmul(o_scale.transpose(1, 2), -0.5 * (z**2))
       logp3 = torch.matmul((o_mean * o_scale).transpose(1, 2), z)
       logp4 = torch.sum(-0.5 * (o_mean**2) * o_scale, [1]).unsqueeze(-1)
       logp = logp1 + logp2 + logp3 + logp4
       attn = maximum_path(logp, attn_mask.squeeze(1)).unsqueeze(1).detach()
   ```

Sources:
- [TTS/tts/models/glow_tts.py:59-162]()
- [TTS/tts/models/glow_tts.py:241-259]()
- [TTS/tts/layers/glow_tts/encoder.py:15-179]()
- [TTS/tts/layers/glow_tts/decoder.py:50-142]()
- [TTS/tts/layers/glow_tts/glow.py:70-142]()
- [TTS/tts/layers/glow_tts/glow.py:144-233]()

## Tacotron Models

Tacotron and Tacotron2 are autoregressive encoder-attention-decoder architectures. These models generate speech sequentially, one frame at a time, using attention to align text and speech.

### Key Characteristics:
- **Autoregressive** - generates spectrogram frames sequentially
- **Attention-based** - uses attention mechanisms to align text and speech
- **Encoder-decoder architecture** - transforms text embeddings to acoustic features

### Architecture Diagram:

```mermaid
flowchart TD
    Input["Text Input"] --> Embed["Character Embedding"]
    Embed --> Encoder["Encoder"]
    
    subgraph Optional["Optional Components"]
        GST["Global Style Tokens"] -.-> EncoderOutput
        SpeakerEmb["Speaker Embedding"] -.-> EncoderOutput
        CapacitronVAE["Capacitron VAE"] -.-> EncoderOutput
    end
    
    Encoder --> EncoderOutput["Encoder Output"]
    EncoderOutput --> Attention["Attention Mechanism"]
    Attention --> Decoder["Decoder (RNN)"]
    PrevOutput["Previous Output"] --> Decoder
    
    Decoder --> DecoderOutput["Decoder Output"]
    DecoderOutput --> Postnet["Postnet"]
    DecoderOutput --> Stop["Stop Token Prediction"]
    
    Postnet --> MelSpec["Mel-Spectrogram"]
```

### Tacotron vs Tacotron2 Differences:

| Feature | Tacotron | Tacotron2 |
|---------|----------|-----------|
| Encoder | CBHG Encoder | Bi-directional LSTM |
| Decoder | GRU with content-based attention | LSTM with location-sensitive attention |
| Postnet | CBHG Network | 5-layer CNN |
| Output  | Linear spectrograms | Mel-spectrograms |

### Key Components:

1. **Embedding Layer**: Converts character/phoneme IDs to embeddings
   ```python
   # Tacotron:
   self.embedding = nn.Embedding(self.num_chars, 256, padding_idx=0)
   
   # Tacotron2:
   self.embedding = nn.Embedding(self.num_chars, 512, padding_idx=0)
   ```

2. **Encoder**: Processes input embeddings
   ```python
   # Tacotron:
   self.encoder = Encoder(self.encoder_in_features)
   
   # Tacotron2:
   self.encoder = Encoder(self.encoder_in_features)
   ```

3. **Decoder**: Generates mel frames using attention
   ```python
   # Tacotron:
   self.decoder = Decoder(
       self.decoder_in_features,
       self.decoder_output_dim,
       self.r,
       self.memory_size,
       self.attention_type,
       # ... other parameters
   )
   
   # Tacotron2:
   self.decoder = Decoder(
       self.decoder_in_features,
       self.decoder_output_dim,
       self.r,
       self.attention_type,
       # ... other parameters
   )
   ```

4. **Postnet**: Enhances the quality of generated spectrograms
   ```python
   # Tacotron:
   self.postnet = PostCBHG(self.decoder_output_dim)
   self.last_linear = nn.Linear(self.postnet.cbhg.gru_features * 2, self.out_channels)
   
   # Tacotron2:
   self.postnet = Postnet(self.out_channels)
   ```

5. **Optional Components** (for both models):
   - Global Style Tokens (GST)
   - Speaker embeddings for multi-speaker models
   - Capacitron VAE for enhanced expressiveness

Sources:
- [TTS/tts/models/tacotron.py:21-116]()
- [TTS/tts/models/tacotron2.py:21-145]()
- [TTS/tts/models/base_tacotron.py:21-77]()

## AlignTTS Model Architecture

AlignTTS is a feed-forward, non-autoregressive TTS model that uses a mixture density network (MDN) to learn the alignment between text and speech.

### Key Characteristics:
- **Non-autoregressive** - generates all spectrogram frames in parallel
- **Feed-Forward Transformer** - uses transformer blocks instead of recurrent networks
- **MDN-based alignment** - uses mixture density networks to model text-speech alignment

### Architecture Diagram:

```mermaid
flowchart TD
    Input["Text Input"] --> Embed["Character Embedding"]
    Embed --> Encoder["Encoder (Transformer)"]
    
    subgraph Training["Training Path"]
        Encoder --> MDN["Mixture Density Network"]
        TargetMel["Target Mel-Spectrogram"] --> MDN
        MDN --> AlignPath["Alignment Path"]
        AlignPath --> DurMAS["Durations (MAS)"]
        Encoder --> Expander["Output Expander"]
        DurMAS --> Expander
        Expander --> Decoder["Decoder (Transformer)"]
    end
    
    subgraph Inference["Inference Path"]
        Encoder --> DurPredictor["Duration Predictor"]
        DurPredictor --> Durations["Predicted Durations"]
        Durations --> LengthReg["Length Regulator"]
        Encoder --> LengthReg
        LengthReg --> DecoderInf["Decoder (Transformer)"]
    end
    
    Decoder --> MelSpec["Mel-Spectrogram"]
    DecoderInf --> MelSpecInf["Mel-Spectrogram"]
```

### Key Components:

1. **Embedding Layer**: Converts character/phoneme IDs to embeddings
   ```python
   self.emb = nn.Embedding(self.config.model_args.num_chars, self.config.model_args.hidden_channels)
   ```

2. **Encoder**: Processes embeddings using transformers or other architectures
   ```python
   self.encoder = Encoder(
       config.model_args.hidden_channels,
       config.model_args.hidden_channels,
       config.model_args.encoder_type,
       config.model_args.encoder_params,
       self.embedded_speaker_dim,
   )
   ```

3. **Decoder**: Transforms encoder outputs to mel-spectrograms
   ```python
   self.decoder = Decoder(
       config.model_args.out_channels,
       config.model_args.hidden_channels,
       config.model_args.decoder_type,
       config.model_args.decoder_params,
   )
   ```

4. **Duration Predictor**: Predicts the duration of each input token
   ```python
   self.duration_predictor = DurationPredictor(config.model_args.hidden_channels_dp)
   ```

5. **MDN Block**: Mixture Density Network for alignment modeling
   ```python
   self.mdn_block = MDNBlock(config.model_args.hidden_channels, 2 * config.model_args.out_channels)
   ```

6. **Training Phases**: AlignTTS uses a phased training approach
   ```python
   # Different training phases:
   if phase == 0:
       # train encoder and MDN
       # ...
   elif phase == 1:
       # train decoder
       # ...
   elif phase == 2:
       # train the whole except duration predictor
       # ...
   elif phase == 3:
       # train duration predictor
       # ...
   ```

Sources:
- [TTS/tts/models/align_tts.py:70-448]()
- [TTS/tts/models/align_tts.py:162-264]()
- [TTS/tts/models/align_tts.py:320-307]()

## Other Architecture Components

Several key components are shared across different model architectures:

### Duration Predictors

Duration predictors estimate how long each input token (character/phoneme) should be pronounced:

```mermaid
flowchart LR
    Input["Input Features"] --> Conv1["Conv1D Layer"]
    Conv1 --> Activation1["Activation (ReLU)"]
    Activation1 --> Norm1["Normalization"]
    Norm1 --> Dropout1["Dropout"]
    Dropout1 --> Conv2["Conv1D Layer"]
    Conv2 --> Activation2["Activation (ReLU)"]
    Activation2 --> Norm2["Normalization"]
    Norm2 --> Dropout2["Dropout"]
    Dropout2 --> ProjectionLayer["Projection Layer"]
    ProjectionLayer --> Durations["Duration Predictions"]
```

Implemented as:

```python
# GlowTTS Duration Predictor
class DurationPredictor(nn.Module):
    def __init__(self, in_channels, hidden_channels, kernel_size, dropout_p, cond_channels=None, language_emb_dim=None):
        # ...
        self.conv_1 = nn.Conv1d(in_channels, hidden_channels, kernel_size, padding=kernel_size // 2)
        self.norm_1 = LayerNorm(hidden_channels)
        self.conv_2 = nn.Conv1d(hidden_channels, hidden_channels, kernel_size, padding=kernel_size // 2)
        self.norm_2 = LayerNorm(hidden_channels)
        self.proj = nn.Conv1d(hidden_channels, 1, 1)
        # ...
```

For more advanced models like VITS, a stochastic duration predictor is used instead, based on normalizing flows:

```python
# VITS Stochastic Duration Predictor
class StochasticDurationPredictor(nn.Module):
    def __init__(self, in_channels, hidden_channels, kernel_size, dropout_p, num_flows=4, cond_channels=0, language_emb_dim=0):
        # ...
        self.flows = nn.ModuleList()
        self.flows.append(ElementwiseAffine(2))
        self.flows += [ConvFlow(2, hidden_channels, kernel_size, num_layers=3) for _ in range(num_flows)]
        # ...
```

Sources:
- [TTS/tts/layers/glow_tts/duration_predictor.py:7-69]()
- [TTS/tts/layers/vits/stochastic_duration_predictor.py:150-294]()

### Flow Blocks

Flow blocks are the core component of flow-based models like GlowTTS:

```mermaid
flowchart TD
    Input["Input"] --> ActNorm["Activation Normalization"]
    ActNorm --> InvConv["Invertible 1x1 Convolution"]
    InvConv --> Coupling["Affine Coupling Layer"]
    Coupling --> Output["Output"]

    subgraph AffineCoupling["Affine Coupling Block"]
        Split["Split Input"] --> Transform["Transform Half"]
        Transform --> Scale["Scale & Shift"]
        Split --> Unchanged["Unchanged Half"]
        Scale --> Concat["Concatenate"]
        Unchanged --> Concat
    end
```

The coupling block is particularly important for maintaining invertibility:

```python
class CouplingBlock(nn.Module):
    def __init__(self, in_channels, hidden_channels, kernel_size, dilation_rate, num_layers,
                c_in_channels=0, dropout_p=0, sigmoid_scale=False):
        # ...
        self.start = torch.nn.utils.parametrizations.weight_norm(nn.Conv1d(in_channels // 2, hidden_channels, 1))
        self.end = nn.Conv1d(hidden_channels, in_channels, 1)
        self.wn = WN(hidden_channels, hidden_channels, kernel_size, dilation_rate, num_layers, 
                     c_in_channels, dropout_p)
        # ...
```

Sources:
- [TTS/tts/layers/glow_tts/glow.py:144-233]()
- [TTS/tts/layers/glow_tts/glow.py:70-142]()
- [TTS/tts/layers/glow_tts/decoder.py:50-142]()

### Speaker Conditioning

Models with multi-speaker capabilities can condition the synthesis on speaker information in various ways:

```mermaid
flowchart LR
    subgraph SpeakerEmbedding["Speaker Embedding Methods"]
        ID["Speaker ID"] --> Embedding["Lookup Embedding"]
        DVector["D-Vector"] --> Normalize["Normalization"]
    end
    
    subgraph ConditioningMethods["Conditioning Methods"]
        Add["Addition"]
        Concat["Concatenation"]
    end
    
    SpeakerEmbedding --> ConditioningMethods
    ConditioningMethods --> ModelFeatures["Model Feature Maps"]
```

Implemented as:

```python
# Initialize speaker embedding layer
def init_multispeaker(self, config: Coqpit):
    # ...
    if config.use_speaker_embedding and not config.use_d_vector_file:
        self.embedded_speaker_dim = self.hidden_channels_enc
        self.emb_g = nn.Embedding(self.num_speakers, self.hidden_channels_enc)
    # ...

# Adding speaker embedding to features
def _sum_speaker_embedding(self, x, g):
    if hasattr(self, "proj_g"):
        g = self.proj_g(g)
    return x + g

# Concatenating speaker embedding
def _concat_speaker_embedding(self, x, g):
    g_exp = g.expand(-1, -1, x.size(-1))
    x = torch.cat([x, g_exp], 1)
    return x
```

Sources:
- [TTS/tts/models/align_tts.py:210-217]()
- [TTS/tts/models/glow_tts.py:107-135]()
- [TTS/tts/models/base_tacotron.py:276-287]()

## Model Implementation Patterns

Across the different model architectures, several common implementation patterns are used:

### Forward and Inference Methods

All models implement two key methods:
- `forward()`: Used during training, often with teacher forcing
- `inference()`: Used during inference, without teacher forcing

```python
# GlowTTS example
def forward(self, x, x_lengths, y, y_lengths=None, aux_input={"d_vectors": None, "speaker_ids": None}):
    # Training forward pass with access to ground truth
    # ...

@torch.no_grad()
def inference(self, x, aux_input={"x_lengths": None, "d_vectors": None, "speaker_ids": None}):
    # Inference without ground truth
    # ...
```

### Training and Evaluation Steps

Models also implement training and evaluation steps:

```python
def train_step(self, batch: dict, criterion: nn.Module):
    # Extract inputs from batch
    text_input = batch["text_input"]
    text_lengths = batch["text_lengths"]
    mel_input = batch["mel_input"]
    # ...
    
    # Forward pass
    outputs = self.forward(text_input, text_lengths, mel_input, mel_lengths, aux_input)
    
    # Compute loss
    loss_dict = criterion(...)
    
    return outputs, loss_dict
```

### Initialization from Config

Models can be initialized from a configuration object:

```python
@staticmethod
def init_from_config(config: "ModelConfig", samples: Union[List[List], List[Dict]] = None):
    # Initialize audio processor
    ap = AudioProcessor.init_from_config(config)
    
    # Initialize tokenizer
    tokenizer, new_config = TTSTokenizer.init_from_config(config)
    
    # Initialize speaker manager
    speaker_manager = SpeakerManager.init_from_config(config, samples)
    
    # Return initialized model
    return ModelClass(new_config, ap, tokenizer, speaker_manager)
```

Sources:
- [TTS/tts/models/glow_tts.py:193-374]()
- [TTS/tts/models/glow_tts.py:376-426]()
- [TTS/tts/models/glow_tts.py:543-557]()
- [TTS/tts/models/tacotron.py:280-330]()
- [TTS/tts/models/align_tts.py:342-363]()

## Model Selection Guidelines

When choosing a model architecture for a TTS application, consider these factors:

| Model | Parallel? | Quality | Training Speed | Inference Speed | Use Case |
|-------|-----------|---------|---------------|----------------|----------|
| Tacotron/Tacotron2 | No | High | Slow | Medium | High-quality with medium-sized datasets |
| GlowTTS | Yes | Good | Medium | Fast | Applications requiring fast inference |
| AlignTTS | Yes | Good | Medium | Fast | Balance between quality and speed |

For more detailed information on specific model variants, see:
- [VITS Model](#4.1)
- [XTTS Model](#4.2)
- [Tacotron Models](#4.3)
- [GlowTTS and AlignTTS](#4.4)
- [Vocoder Models](#4.5)

---

# Page: VITS Model

# VITS Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/bin/find_unique_phonemes.py](TTS/bin/find_unique_phonemes.py)
- [TTS/config/shared_configs.py](TTS/config/shared_configs.py)
- [TTS/tts/configs/vits_config.py](TTS/tts/configs/vits_config.py)
- [TTS/tts/datasets/__init__.py](TTS/tts/datasets/__init__.py)
- [TTS/tts/datasets/dataset.py](TTS/tts/datasets/dataset.py)
- [TTS/tts/datasets/formatters.py](TTS/tts/datasets/formatters.py)
- [TTS/tts/layers/generic/transformer.py](TTS/tts/layers/generic/transformer.py)
- [TTS/tts/layers/losses.py](TTS/tts/layers/losses.py)
- [TTS/tts/models/base_tts.py](TTS/tts/models/base_tts.py)
- [TTS/tts/models/vits.py](TTS/tts/models/vits.py)
- [TTS/tts/utils/data.py](TTS/tts/utils/data.py)
- [TTS/tts/utils/languages.py](TTS/tts/utils/languages.py)
- [TTS/tts/utils/speakers.py](TTS/tts/utils/speakers.py)
- [tests/aux_tests/test_find_unique_phonemes.py](tests/aux_tests/test_find_unique_phonemes.py)

</details>



This page provides a technical overview of the VITS (Variational Inference with adversarial learning for end-to-end Text-to-Speech) model implemented in the Coqui TTS repository. VITS is an end-to-end TTS system that combines variational inference with adversarial training to produce high-quality speech.

## Model Overview

VITS is a state-of-the-art TTS model introduced in the paper "Conditional Variational Autoencoder with Adversarial Learning for End-to-End Text-to-Speech" (2021). It integrates components from variational autoencoders, normalizing flows, and generative adversarial networks to achieve high-quality speech synthesis with a single end-to-end model.

VITS Architecture Diagram:

```mermaid
graph TD
    subgraph "Input"
        text["Text Input"] 
        speaker_id["Speaker ID (optional)"]
        language_id["Language ID (optional)"]
    end
    
    subgraph "VITS Model"
        text_encoder["TextEncoder"]
        posterior_encoder["PosteriorEncoder"]
        flow["ResidualCouplingBlocks"]
        duration_predictor["DurationPredictor/StochasticDurationPredictor"]
        waveform_decoder["HifiganGenerator"]
        disc["VitsDiscriminator"]
        
        text --> text_encoder
        text_encoder --> duration_predictor
        text_encoder --> flow
        audio_input["Audio (Training only)"] --> posterior_encoder
        posterior_encoder --> flow
        flow --> waveform_decoder
        duration_predictor --> flow
        waveform_decoder --> disc
        speaker_id --> emb_g["Speaker Embedding"]
        language_id --> emb_l["Language Embedding"]
        
        emb_g --> text_encoder
        emb_g --> posterior_encoder
        emb_g --> flow
        emb_g --> duration_predictor
        emb_g --> waveform_decoder
        
        emb_l --> text_encoder
        emb_l --> duration_predictor
    end
    
    waveform_decoder --> audio_output["Audio Output"]
```

Sources: [TTS/tts/models/vits.py:603-728]()

## Key Components

### 1. Text Encoder

The text encoder converts input text (represented as token IDs) into hidden representations. It uses a transformer-based architecture with self-attention layers.

```python
self.text_encoder = TextEncoder(
    self.args.num_chars,
    self.args.hidden_channels,
    self.args.hidden_channels,
    self.args.hidden_channels_ffn_text_encoder,
    self.args.num_heads_text_encoder,
    self.args.num_layers_text_encoder,
    self.args.kernel_size_text_encoder,
    self.args.dropout_p_text_encoder,
    language_emb_dim=self.embedded_language_dim,
)
```

Sources: [TTS/tts/models/vits.py:653-663](), [TTS/tts/layers/vits/networks.py]()

### 2. Posterior Encoder

The posterior encoder processes audio features to produce a posterior distribution. It is only used during training to establish the target distribution that the model needs to approximate.

```python
self.posterior_encoder = PosteriorEncoder(
    self.args.out_channels,
    self.args.hidden_channels,
    self.args.hidden_channels,
    kernel_size=self.args.kernel_size_posterior_encoder,
    dilation_rate=self.args.dilation_rate_posterior_encoder,
    num_layers=self.args.num_layers_posterior_encoder,
    cond_channels=self.embedded_speaker_dim,
)
```

Sources: [TTS/tts/models/vits.py:665-673](), [TTS/tts/layers/vits/networks.py]()

### 3. Flow Network (Residual Coupling Blocks)

The flow network transforms between the prior and posterior distributions using normalizing flows. It consists of a series of residual coupling blocks that enable invertible transformations.

```python
self.flow = ResidualCouplingBlocks(
    self.args.hidden_channels,
    self.args.hidden_channels,
    kernel_size=self.args.kernel_size_flow,
    dilation_rate=self.args.dilation_rate_flow,
    num_layers=self.args.num_layers_flow,
    cond_channels=self.embedded_speaker_dim,
)
```

Sources: [TTS/tts/models/vits.py:675-682](), [TTS/tts/layers/vits/networks.py]()

### 4. Duration Predictor

VITS supports two types of duration predictors:

1. **Stochastic Duration Predictor** (default): Models the duration distribution probabilistically, allowing for more natural rhythm variations.
2. **Standard Duration Predictor**: Predicts deterministic durations for each input token.

```python
if self.args.use_sdp:
    self.duration_predictor = StochasticDurationPredictor(
        self.args.hidden_channels,
        192,
        3,
        self.args.dropout_p_duration_predictor,
        4,
        cond_channels=self.embedded_speaker_dim if self.args.condition_dp_on_speaker else 0,
        language_emb_dim=self.embedded_language_dim,
    )
else:
    self.duration_predictor = DurationPredictor(
        self.args.hidden_channels,
        256,
        3,
        self.args.dropout_p_duration_predictor,
        cond_channels=self.embedded_speaker_dim,
        language_emb_dim=self.embedded_language_dim,
    )
```

Sources: [TTS/tts/models/vits.py:684-702](), [TTS/tts/layers/vits/stochastic_duration_predictor.py](), [TTS/tts/layers/glow_tts/duration_predictor.py]()

### 5. Waveform Decoder

The waveform decoder generates audio directly from the latent representations. It's based on the HiFiGAN architecture, which uses transposed convolutions to upsample the hidden representations into audio waveforms.

```python
self.waveform_decoder = HifiganGenerator(
    self.args.hidden_channels,
    1,
    self.args.resblock_type_decoder,
    self.args.resblock_dilation_sizes_decoder,
    self.args.resblock_kernel_sizes_decoder,
    self.args.upsample_kernel_sizes_decoder,
    self.args.upsample_initial_channel_decoder,
    self.args.upsample_rates_decoder,
    inference_padding=0,
    cond_channels=self.embedded_speaker_dim,
    conv_pre_weight_norm=False,
    conv_post_weight_norm=False,
    conv_post_bias=False,
)
```

Sources: [TTS/tts/models/vits.py:704-718](), [TTS/vocoder/models/hifigan_generator.py]()

### 6. Discriminator

The discriminator is used during training for adversarial feedback. It helps generate more realistic audio by distinguishing between real and synthesized samples.

```python
self.disc = VitsDiscriminator(
    periods=self.args.periods_multi_period_discriminator,
    use_spectral_norm=self.args.use_spectral_norm_disriminator,
)
```

Sources: [TTS/tts/models/vits.py:720-724](), [TTS/tts/layers/vits/discriminator.py]()

## Inference Process

During inference, VITS follows these steps to generate speech from text:

```mermaid
sequenceDiagram
    participant Text as "Text Input"
    participant TE as "TextEncoder"
    participant DP as "DurationPredictor"
    participant F as "Flow"
    participant WD as "WaveformDecoder"
    
    Text->>TE: Text tokens
    TE->>DP: Hidden representations
    DP-->>F: Duration predictions
    Note over F: Sample from prior distribution
    TE-->>F: Prior latent
    F->>WD: Transformed latent
    WD->>Audio: Generate waveform
```

The inference process in VITS is straightforward and efficient:

1. Text is encoded through the text encoder to produce hidden representations
2. The duration predictor estimates how long each token should be
3. A noise vector is sampled from a normal distribution
4. The flow transforms this noise to match the expected distribution
5. The waveform decoder generates the audio directly

Sources: [TTS/tts/models/vits.py:1243-1322]()

## Training Process

VITS employs a complex training process that combines multiple loss components:

```mermaid
sequenceDiagram
    participant Text as "Text"
    participant Audio as "Audio"
    participant TE as "TextEncoder"
    participant PE as "PosteriorEncoder"
    participant F as "Flow"
    participant DP as "DurationPredictor"
    participant WD as "WaveformDecoder"
    participant D as "Discriminator"
    
    Text->>TE: Encode text
    Audio->>PE: Extract features
    PE->>F: Posterior distribution (z)
    TE->>F: Prior distribution
    Note over F: Compute KL divergence
    TE-->>DP: Alignment for duration training
    F->>WD: Generate audio
    Audio-->>WD: Target mel-spectrogram
    Note over WD: Compute mel loss
    WD->>D: Generated audio
    Audio-->>D: Real audio
    Note over D: Compute adversarial loss
    D-->>WD: Adversarial feedback
```

Key training aspects:
1. **Maximum Likelihood Path**: VITS uses a technique called "monotonic alignment search" to find the alignment between text and audio for training the duration predictor
2. **Multiple Loss Components**:
   - KL divergence loss: Aligns the prior and posterior distributions
   - Adversarial loss: Improves the realism of generated audio
   - Feature matching loss: Helps the generator match the statistics of real data
   - Mel-spectrogram loss: Ensures acoustic similarity
   - Duration loss: Trains the duration predictor

Sources: [TTS/tts/models/vits.py:909-1193](), [TTS/tts/layers/losses.py:619-741]()

## Multi-Speaker and Multi-Lingual Support

VITS supports both multi-speaker and multi-lingual synthesis through embedding layers:

### Multi-Speaker Support

VITS can handle multiple speakers in two ways:
1. **Speaker Embeddings**: Learned embeddings for each speaker ID
2. **D-Vectors**: Pre-computed speaker embeddings from an external speaker encoder

```python
def _init_speaker_embedding(self):
    # pylint: disable=attribute-defined-outside-init
    if self.num_speakers > 0:
        print(" > initialization of speaker-embedding layers.")
        self.embedded_speaker_dim = self.args.speaker_embedding_channels
        self.emb_g = nn.Embedding(self.num_speakers, self.embedded_speaker_dim)
```

Sources: [TTS/tts/models/vits.py:730-784](), [TTS/tts/utils/speakers.py:14-182]()

### Multi-Lingual Support

For multi-lingual support, VITS uses language embeddings that condition the model on different languages:

```python
def init_multilingual(self, config: Coqpit):
    """Initialize multilingual modules of a model."""
    if self.args.language_ids_file is not None:
        self.language_manager = LanguageManager(language_ids_file_path=config.language_ids_file)

    if self.args.use_language_embedding and self.language_manager:
        print(" > initialization of language-embedding layers.")
        self.num_languages = self.language_manager.num_languages
        self.embedded_language_dim = self.args.embedded_language_dim
        self.emb_l = nn.Embedding(self.num_languages, self.embedded_language_dim)
        torch.nn.init.xavier_uniform_(self.emb_l.weight)
    else:
        self.embedded_language_dim = 0
```

Sources: [TTS/tts/models/vits.py:787-803](), [TTS/tts/utils/languages.py:13-125]()

## Configuration Options

VITS has many configurable parameters defined in the `VitsArgs` and `VitsConfig` classes:

```python
@dataclass
class VitsArgs(Coqpit):
    """VITS model arguments."""
    # Parameters for model architecture
    num_chars: int = 100
    out_channels: int = 513
    spec_segment_size: int = 32
    hidden_channels: int = 192
    hidden_channels_ffn_text_encoder: int = 768
    num_heads_text_encoder: int = 2
    num_layers_text_encoder: int = 6
    kernel_size_text_encoder: int = 3
    dropout_p_text_encoder: float = 0.1
    dropout_p_duration_predictor: float = 0.5
    
    # Many more parameters...
```

Key configuration parameters include:
- Model architecture parameters (hidden sizes, layer counts, etc.)
- Duration predictor type (stochastic or standard)
- Multi-speaker and multi-lingual settings
- Audio processing parameters
- Training parameters (loss weights, optimizer settings)

Sources: [TTS/tts/models/vits.py:366-598](), [TTS/tts/configs/vits_config.py:8-176]()

## Dataset and Training Setup

VITS uses a custom dataset implementation that handles the preprocessing of text and audio data:

```mermaid
graph TD
    subgraph "Dataset Preparation"
        data["Raw Data"]
        formatter["Dataset Formatter"]
        dataset["VitsDataset"]
        collator["Collate Function"]
        dataloader["DataLoader"]
        
        data --> formatter
        formatter --> dataset
        dataset --> dataloader
        collator --> dataloader
    end
    
    subgraph "DataItem Processing"
        text_processing["Text Processing"]
        audio_processing["Audio Processing"]
        tokenization["Tokenization"]
        mel_spec["Mel-Spectrogram Extraction"]
        
        text_processing --> tokenization
        audio_processing --> mel_spec
    end
    
    dataloader --> Trainer
    Trainer --> VITS_MODEL["VITS Model"]
```

The `VitsDataset` class handles:
- Tokenization of text inputs
- Audio loading and processing
- Speaker and language ID mapping
- Batch preparation and collation

Sources: [TTS/tts/models/vits.py:256-357](), [TTS/tts/datasets/dataset.py:56-539](), [TTS/tts/datasets/__init__.py:13-181]()

## Inherited Architecture

VITS inherits from the `BaseTTS` class, which provides common functionality for all TTS models in the codebase:

```mermaid
classDiagram
    BaseTrainerModel <|-- BaseTTS
    BaseTTS <|-- Vits
    
    class BaseTrainerModel{
        +init()
        +load_checkpoint()
        +save_checkpoint()
    }
    
    class BaseTTS{
        +init_multispeaker()
        +init_multilingual()
        +get_aux_input()
        +format_batch()
        +train_step()
        +eval_step()
    }
    
    class Vits{
        +text_encoder
        +posterior_encoder
        +flow
        +duration_predictor
        +waveform_decoder
        +disc
        +forward()
        +inference()
    }
```

The inheritance hierarchy provides VITS with functionality for:
- Checkpoint loading/saving
- Multi-speaker and multi-lingual setup
- Data formatting and batch preparation
- Training and evaluation step implementations

Sources: [TTS/tts/models/vits.py:603-615](), [TTS/tts/models/base_tts.py:24-459]()

## Loss Functions

VITS uses specialized loss functions implemented in `VitsGeneratorLoss` and `VitsDiscriminatorLoss`:

| Loss Component | Description | Weight Parameter |
|----------------|-------------|------------------|
| KL Loss | Kullback-Leibler divergence between prior and posterior | `kl_loss_alpha` |
| Generator Loss | Adversarial loss for the generator | `gen_loss_alpha` |
| Feature Matching Loss | Matches feature statistics between real and generated samples | `feat_loss_alpha` |
| Mel Loss | L1 loss between real and generated mel-spectrograms | `mel_loss_alpha` |
| Duration Loss | Trains the duration predictor | `dur_loss_alpha` |
| Discriminator Loss | Adversarial loss for the discriminator | `disc_loss_alpha` |
| Speaker Encoder Loss | Consistency loss for speaker characteristics (optional) | `speaker_encoder_loss_alpha` |

Sources: [TTS/tts/layers/losses.py:619-776]()

## Conclusion

VITS is a powerful end-to-end TTS model that combines the best aspects of variational autoencoders, normalizing flows, and GANs. Its key innovations include:

1. Direct waveform generation without a separate vocoder
2. Stochastic duration prediction for more natural speech rhythm
3. Flow-based transformation between distributions
4. Strong support for multi-speaker and multi-lingual synthesis

The model architecture and implementation in Coqui TTS provide a highly flexible framework for high-quality speech synthesis.

Sources: [TTS/tts/models/vits.py:603-4200]()

---

# Page: XTTS Model

# XTTS Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/demos/xtts_ft_demo/requirements.txt](TTS/demos/xtts_ft_demo/requirements.txt)
- [TTS/demos/xtts_ft_demo/utils/formatter.py](TTS/demos/xtts_ft_demo/utils/formatter.py)
- [TTS/demos/xtts_ft_demo/utils/gpt_train.py](TTS/demos/xtts_ft_demo/utils/gpt_train.py)
- [TTS/demos/xtts_ft_demo/xtts_demo.py](TTS/demos/xtts_ft_demo/xtts_demo.py)
- [TTS/tts/configs/xtts_config.py](TTS/tts/configs/xtts_config.py)
- [TTS/tts/layers/tortoise/diffusion.py](TTS/tts/layers/tortoise/diffusion.py)
- [TTS/tts/layers/xtts/gpt.py](TTS/tts/layers/xtts/gpt.py)
- [TTS/tts/layers/xtts/hifigan_decoder.py](TTS/tts/layers/xtts/hifigan_decoder.py)
- [TTS/tts/layers/xtts/perceiver_encoder.py](TTS/tts/layers/xtts/perceiver_encoder.py)
- [TTS/tts/layers/xtts/stream_generator.py](TTS/tts/layers/xtts/stream_generator.py)
- [TTS/tts/layers/xtts/tokenizer.py](TTS/tts/layers/xtts/tokenizer.py)
- [TTS/tts/layers/xtts/trainer/dataset.py](TTS/tts/layers/xtts/trainer/dataset.py)
- [TTS/tts/layers/xtts/trainer/gpt_trainer.py](TTS/tts/layers/xtts/trainer/gpt_trainer.py)
- [TTS/tts/layers/xtts/zh_num2words.py](TTS/tts/layers/xtts/zh_num2words.py)
- [TTS/tts/models/xtts.py](TTS/tts/models/xtts.py)
- [docs/source/models/xtts.md](docs/source/models/xtts.md)
- [tests/zoo_tests/test_models.py](tests/zoo_tests/test_models.py)

</details>



This document provides a technical overview of the XTTS (Extended Text-to-Speech) model in the Coqui TTS library. XTTS is a voice cloning model that enables high-quality speech synthesis with the ability to mimic specific voices from reference audio samples. It supports cross-language voice cloning and multilingual speech generation. For information about other models in the Coqui TTS system, see [Model Architectures](#4).

## Architecture Overview

XTTS follows an end-to-end architecture that combines a GPT-based autoregressive model with a HiFiGAN decoder. The model processes text input and reference audio to generate speech that matches the voice in the reference audio.

```mermaid
graph TD
    subgraph "XTTS Model Architecture"
        Text["Text Input"] --> Tokenizer["VoiceBpeTokenizer"]
        Tokenizer --> GPT["GPT Encoder"]
        RefAudio["Reference Audio"] --> CondEnc["Conditioning Encoder"]
        RefAudio --> SpeakerEnc["Speaker Encoder"]
        CondEnc --> CondLatent["Conditioning Latents"]
        SpeakerEnc --> SpkEmb["Speaker Embedding"]
        CondLatent --> GPT
        GPT --> AudioCodes["GPT Latents"]
        AudioCodes --> HiFi["HiFiGAN Decoder"]
        SpkEmb --> HiFi
        HiFi --> Audio["Audio Output"]
    end
```

The main components of XTTS are:

1. **VoiceBpeTokenizer**: Processes and tokenizes text input for multiple languages
2. **GPT Encoder**: Generates audio representations from tokenized text
3. **Conditioning System**: Extracts style and speaker embeddings from reference audio
4. **HiFiGAN Decoder**: Converts generated audio codes to waveform output

Sources: `TTS/tts/models/xtts.py`, `TTS/tts/layers/xtts/gpt.py`, `TTS/tts/layers/xtts/tokenizer.py`, `TTS/tts/layers/xtts/hifigan_decoder.py`

## Model Components

### GPT Encoder

The GPT encoder is based on the GPT-2 architecture, modified for speech synthesis. It processes tokenized text and conditioning embeddings to generate audio representations.

```mermaid
graph TD
    subgraph "GPT Encoder"
        TextInput["Text Tokens"] --> TextEmb["Text Embedding Layer"]
        TextEmb --> TransformerStack["Transformer Stack"]
        CondLatent["Conditioning Latents"] --> TransformerStack
        TransformerStack --> MelHead["Mel Code Prediction Head"]
        TransformerStack --> TextHead["Text Prediction Head"]
        MelHead --> AudioCodes["Audio Codes"]
    end
```

Key features of the GPT encoder include:
- Transformer-based architecture with multi-head attention (configurable number of layers and heads)
- Support for speaker style conditioning using reference audio
- Perceiver resampler option for improved conditioning (in XTTS v2)
- Autoregressive generation of audio codes

Sources: `TTS/tts/layers/xtts/gpt.py:88-305`

### HiFiGAN Decoder

The HiFiGAN decoder converts the latent representations from the GPT encoder to audio waveforms. It's based on the HiFiGAN architecture but adapted for the XTTS model.

```mermaid
graph TD
    subgraph "HiFiGAN Decoder"
        Input["GPT Latents"] --> Conv["Initial Conv"]
        Conv --> Upsample1["Upsample Block 1"]
        Upsample1 --> Upsample2["Upsample Block 2"]
        Upsample2 --> Upsample3["Upsample Block 3"]
        Upsample3 --> Upsample4["Upsample Block 4"]
        SpkEmb["Speaker Embedding"] -->|"Conditioning"| Upsample1
        SpkEmb -->|"Conditioning"| Upsample2
        SpkEmb -->|"Conditioning"| Upsample3
        SpkEmb -->|"Conditioning"| Upsample4
        Upsample4 --> OutConv["Output Conv"]
        OutConv --> Waveform["Audio Waveform"]
    end
```

The HiFiGAN decoder features:
- Multi-scale architecture for high-fidelity audio generation
- Speaker conditioning in each upsampling layer
- Resampling capability to output at different sample rates (24kHz by default)

Sources: `TTS/tts/layers/xtts/hifigan_decoder.py`, `TTS/tts/models/xtts.py:243-251`

### Tokenizer

The `VoiceBpeTokenizer` handles text processing for different languages, ensuring proper tokenization for the model.

```mermaid
graph TD
    subgraph "VoiceBpeTokenizer"
        Text["Raw Text"] --> Clean["Text Cleaning"]
        Clean --> NumExp["Number Expansion"]
        NumExp --> AbbExp["Abbreviation Expansion"]
        AbbExp --> SymExp["Symbol Expansion"]
        SymExp --> Lang["Language Tagging"]
        Lang --> Tokenize["BPE Tokenization"]
        Tokenize --> TokenIDs["Token IDs"]
    end
```

The tokenizer provides:
- Language-specific text preprocessing
- Number and abbreviation expansion
- Multilingual support for 16 languages
- Byte-pair encoding (BPE) tokenization

Sources: `TTS/tts/layers/xtts/tokenizer.py:592-669`

## Inference Pipeline

The inference process in XTTS involves several steps as shown in the diagram below:

```mermaid
sequenceDiagram
    participant User
    participant XTTS as XTTS Model
    participant TokenProcessor as Text Processor
    participant CondSystem as Conditioning System
    participant GPTGen as GPT Generator
    participant HiFiDec as HiFiGAN Decoder
    
    User->>XTTS: Text, Language, Reference Audio
    XTTS->>TokenProcessor: Process Text
    TokenProcessor->>XTTS: Token IDs
    XTTS->>CondSystem: Extract Conditioning Latents
    CondSystem->>XTTS: GPT Conditioning Latent
    CondSystem->>XTTS: Speaker Embedding
    XTTS->>GPTGen: Generate GPT Latents
    GPTGen->>XTTS: GPT Latents
    XTTS->>HiFiDec: Convert to Audio
    HiFiDec->>XTTS: Audio Waveform
    XTTS->>User: Generated Speech
```

### Standard Inference

The standard inference pipeline processes the entire text and generates the complete audio output:

1. **Text Processing**: The input text is tokenized based on the language
2. **Conditioning**: Reference audio is processed to extract style and speaker embeddings
3. **GPT Generation**: The GPT model generates audio representations conditioned on the text and style
4. **Audio Synthesis**: The HiFiGAN decoder converts these representations to an audio waveform

The key methods involved in this process are:
- `get_conditioning_latents()`: Extracts style and speaker embeddings from reference audio
- `inference()`: Generates speech from text and conditioning latents

Sources: `TTS/tts/models/xtts.py:326-380`, `TTS/tts/models/xtts.py:502-583`

### Streaming Inference

XTTS also supports streaming inference for real-time applications, generating audio chunks progressively:

```mermaid
graph TD
    subgraph "Streaming Inference"
        Text["Text Input"] --> Split["Split Text if Needed"]
        Split --> TokenGen["Token Generation"]
        TokenGen --> ChunkProc["Process Chunk by Chunk"]
        ChunkProc --> Decode["Decode Audio Chunks"]
        Decode --> Smooth["Cross-fade Overlaps"]
        Smooth --> Stream["Stream Audio Chunks"]
    end
```

The streaming inference process:
1. Processes text and conditioning as in standard inference
2. Generates audio representations chunk by chunk
3. Decodes each chunk and streams it while processing the next chunk
4. Applies cross-fading at chunk boundaries for smooth transitions

This functionality is implemented in the `inference_stream()` method and provides a way to generate audio with low latency.

Sources: `TTS/tts/models/xtts.py:610-693`

## Voice Cloning

Voice cloning is a key feature of XTTS, allowing it to mimic voices from reference audio samples.

```mermaid
graph TD
    subgraph "Voice Cloning Process"
        Audio["Reference Audio"] --> Resample["Resample to 22050Hz"]
        Resample --> MelExtract["Extract Mel Spectrogram"]
        MelExtract --> StyleExtract["Extract Style Embedding"]
        Resample --> SpkExtract["Extract Speaker Embedding"]
        StyleExtract --> GPTCond["GPT Conditioning"]
        SpkExtract --> HiFiCond["HiFiGAN Conditioning"]
    end
```

The voice cloning process involves:
1. Processing reference audio to extract mel spectrograms
2. Using the conditioning encoder to extract style information for the GPT model
3. Using the speaker encoder to extract identity information for the HiFiGAN decoder
4. Applying these embeddings during the generation process

The XTTS v2 model improves on the original by allowing multiple reference files to be used for better voice cloning quality.

Key methods:
- `get_gpt_cond_latents()`: Extracts style embedding for GPT conditioning
- `get_speaker_embedding()`: Extracts speaker embedding for HiFiGAN conditioning
- `get_conditioning_latents()`: Combines both processes

Sources: `TTS/tts/models/xtts.py:258-380`

## Training Process

XTTS training primarily involves training the GPT encoder, as the HiFiGAN decoder is typically pre-trained.

```mermaid
graph TD
    subgraph "GPT Training Process"
        Data["Training Data"] --> AudioProc["Audio Processing"]
        AudioProc --> DVAEEnc["DVAE Encoding"]
        AudioProc --> CondMel["Conditioning Mel Extraction"]
        DVAEEnc --> AudioCodes["Audio Codes"]
        Text["Text"] --> TextProc["Text Processing"]
        TextProc --> TextTokens["Text Tokens"]
        TextTokens --> GPT["GPT Training"]
        AudioCodes --> GPT
        CondMel --> GPT
    end
```

The training process:
1. Processes audio data to extract mel spectrograms
2. Uses a Discrete VAE (DVAE) to convert mel spectrograms to discrete codes
3. Extracts conditioning latents from the audio
4. Trains the GPT model to predict audio codes from text tokens and conditioning

The training system is implemented in the `GPTTrainer` class, which handles dataset preparation, model training, and evaluation.

Sources: `TTS/tts/layers/xtts/trainer/gpt_trainer.py:69-505`, `TTS/tts/layers/xtts/trainer/dataset.py:51-240`

## Configuration

XTTS is configured using the `XttsConfig` class, which defines parameters for the model architecture, audio processing, and inference settings.

```mermaid
graph TD
    subgraph "XTTS Configuration"
        XttsConfig["XttsConfig"] --> ModelArgs["XttsArgs"]
        XttsConfig --> AudioConfig["XttsAudioConfig"]
        XttsConfig --> InferenceParams["Inference Parameters"]
        ModelArgs --> GPTParams["GPT Parameters"]
        ModelArgs --> DecoderParams["Decoder Parameters"]
        AudioConfig --> SampleRates["Sample Rates"]
    end
```

The key configuration components include:
- `XttsArgs`: Model architecture parameters like GPT layers, dimensions, etc.
- `XttsAudioConfig`: Audio processing parameters like sample rates
- Inference parameters: Settings like temperature, top_k, and repetition_penalty

Sources: `TTS/tts/configs/xtts_config.py:8-108`, `TTS/tts/models/xtts.py:110-189`

## Usage Examples

XTTS can be used through various interfaces:

### Command-line Interface

```
tts --model_name tts_models/multilingual/multi-dataset/xtts_v2 \
    --text "It took me quite a long time to develop a voice, and now that I have it I'm not going to be silent." \
    --speaker_wav /path/to/target/speaker.wav \
    --language en \
    --use_cuda true
```

### Python API

```python
from TTS.api import TTS

# Load the model
tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2", gpu=True)

# Generate speech with voice cloning
tts.tts_to_file(
    text="It took me quite a long time to develop a voice, and now that I have it I'm not going to be silent.",
    file_path="output.wav",
    speaker_wav=["reference.wav"],
    language="en"
)
```

### Model API (Advanced Usage)

```python
import torch
import torchaudio
from TTS.tts.configs.xtts_config import XttsConfig
from TTS.tts.models.xtts import Xtts

# Load the model
config = XttsConfig()
config.load_json("/path/to/xtts/config.json")
model = Xtts.init_from_config(config)
model.load_checkpoint(config, checkpoint_dir="/path/to/xtts/", use_deepspeed=False)
model.cuda()

# Extract speaker conditioning
gpt_cond_latent, speaker_embedding = model.get_conditioning_latents(audio_path=["reference.wav"])

# Generate speech
output = model.inference(
    "It took me quite a long time to develop a voice and now that I have it I am not going to be silent.",
    "en",
    gpt_cond_latent,
    speaker_embedding
)

# Save the audio
torchaudio.save("output.wav", torch.tensor(output["wav"]).unsqueeze(0), 24000)
```

For streaming inference:

```python
# After loading the model and extracting conditioning as above
chunks = model.inference_stream(
    "It took me quite a long time to develop a voice and now that I have it I am not going to be silent.",
    "en",
    gpt_cond_latent,
    speaker_embedding,
    stream_chunk_size=20,  # Generate chunks of this size
    overlap_wav_len=1024   # Overlap for crossfading
)

# Process the chunks as they're generated
for chunk in chunks:
    # Process each audio chunk (e.g., play or save)
    pass
```

Sources: `TTS/tts/models/xtts.py:382-693`, `tests/zoo_tests/test_models.py:77-210`

## Fine-tuning

XTTS supports fine-tuning for adapting to specific voices or datasets. The process typically involves:

1. Data preparation: Formatting audio data with transcriptions
2. GPT encoder fine-tuning: Using a pre-trained XTTS model as a starting point
3. Inference with the fine-tuned model

The Coqui TTS repository includes tools for fine-tuning, like the XTTS fine-tuning demo (`TTS/demos/xtts_ft_demo/`).

Sources: `TTS/demos/xtts_ft_demo/xtts_demo.py`, `TTS/demos/xtts_ft_demo/utils/gpt_train.py`

## Supported Languages

XTTS v2 supports 16 languages:
- English (en)
- Spanish (es)
- French (fr)
- German (de)
- Italian (it)
- Portuguese (pt)
- Polish (pl)
- Turkish (tr)
- Russian (ru)
- Dutch (nl)
- Czech (cs)
- Arabic (ar)
- Chinese (zh-cn)
- Japanese (ja)
- Hungarian (hu)
- Korean (ko)

Source: `TTS/tts/configs/xtts_config.py:73-93`

## Performance and Features

Key features and performance aspects of XTTS:

- **Voice Cloning**: High-quality voice cloning from short audio samples (3+ seconds)
- **Cross-Language Support**: Clone voices across different languages
- **Audio Quality**: 24kHz sample rate output
- **Streaming Capability**: Real-time inference with low latency
- **Customization**: Speed control and various generation parameters
- **Fine-tunability**: Can be fine-tuned on custom data

XTTS v2 improves upon the original with better voice cloning, support for multiple reference audio files, and additional languages.

Sources: `TTS/tts/models/xtts.py`, `docs/source/models/xtts.md:10-36`

---

# Page: Tacotron Models

# Tacotron Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/tts/models/align_tts.py](TTS/tts/models/align_tts.py)
- [TTS/tts/models/base_tacotron.py](TTS/tts/models/base_tacotron.py)
- [TTS/tts/models/glow_tts.py](TTS/tts/models/glow_tts.py)
- [TTS/tts/models/tacotron.py](TTS/tts/models/tacotron.py)
- [TTS/tts/models/tacotron2.py](TTS/tts/models/tacotron2.py)

</details>



This page documents the Tacotron family of models implemented in Coqui-TTS, which provide autoregressive encoder-attention-decoder architectures for text-to-speech synthesis. These models convert text sequences into mel-spectrograms that can later be converted into audio waveforms using a vocoder. For information about vocoders that transform mel-spectrograms to audio, see [Vocoder Models](#4.5).

## Overview

Tacotron models represent sequence-to-sequence approaches to speech synthesis. They take text input and generate corresponding mel-spectrograms in an autoregressive manner, with each output frame conditioned on previously generated frames. Coqui-TTS implements both the original Tacotron and the improved Tacotron2 architectures, along with several extensions.

### Model Architecture

```mermaid
graph TD
    subgraph "Tacotron_Architecture"
        Text["Text Input"] --> Embedding["Character Embedding"]
        Embedding --> Encoder["Encoder"]
        
        subgraph "Attention_Mechanism"
            Encoder --> Attention["Attention Mechanism"]
            PrevOutput["Previous Decoder Output"] --> Attention
        end
        
        Attention --> Decoder["Decoder"]
        Decoder --> PostNet["PostNet"]
        PostNet --> MelSpec["Mel-Spectrogram"]
        
        Decoder ---> StopToken["Stop Token Predictor"]
    end
    
    subgraph "Optional_Components"
        GST["Global Style Tokens"] -.-> Encoder
        SpeakerEmb["Speaker Embedding"] -.-> Encoder
        CapacitronVAE["Capacitron VAE"] -.-> Encoder
    end
```

Sources: [TTS/tts/models/tacotron.py:61-84](TTS/tts/models/tacotron.py:61-84), [TTS/tts/models/tacotron2.py:74-96](TTS/tts/models/tacotron2.py:74-96)

## Class Hierarchy

The Tacotron models follow an inheritance structure to maximize code reuse:

```mermaid
classDiagram
    BaseTTS <|-- BaseTacotron
    BaseTacotron <|-- Tacotron
    BaseTacotron <|-- Tacotron2
    
    class BaseTTS {
        +forward()
        +inference()
        +train_step()
        +eval_step()
        +load_checkpoint()
    }
    
    class BaseTacotron {
        +embedding
        +encoder
        +decoder
        +postnet
        +compute_masks()
        +compute_gst()
        +_backward_pass()
        +_coarse_decoder_pass()
    }
    
    class Tacotron {
        +encoder: "Encoder"
        +decoder: "Decoder"
        +postnet: "PostCBHG"
        +last_linear
        +forward()
        +inference()
    }
    
    class Tacotron2 {
        +encoder: "Encoder"
        +decoder: "Decoder"
        +postnet: "Postnet"
        +forward()
        +inference()
        +shape_outputs()
    }
```

Sources: [TTS/tts/models/base_tacotron.py:21-43](TTS/tts/models/base_tacotron.py:21-43), [TTS/tts/models/tacotron.py:21-39](TTS/tts/models/tacotron.py:21-39), [TTS/tts/models/tacotron2.py:21-46](TTS/tts/models/tacotron2.py:21-46)

## Tacotron vs Tacotron2

Both models follow the same general paradigm but differ in their internal architectures:

| Feature | Tacotron | Tacotron2 |
|---------|----------|-----------|
| Encoder | CBHG (Convolution Bank + Highway + GRU) | Convolution layers + Bidirectional LSTM |
| Decoder | RNN with attention | RNN with location-sensitive attention |
| Postnet | CBHG network | 5-layer CNN |
| Output Layer | Linear layer after postnet | Output from postnet added to decoder output |
| Reference Paper | "Tacotron: Towards End-to-End Speech Synthesis" | "Natural TTS Synthesis by Conditioning WaveNet on Mel Spectrogram Predictions" |

Sources: [TTS/tts/models/tacotron.py:61-84](TTS/tts/models/tacotron.py:61-84), [TTS/tts/models/tacotron2.py:74-96](TTS/tts/models/tacotron2.py:74-96)

## Core Components

### Encoder

The encoder converts input character embeddings into a sequence of hidden representations:

- **Tacotron Encoder**: Uses a CBHG architecture (Convolution Bank + Highway network + bidirectional GRU)
- **Tacotron2 Encoder**: Uses a stack of convolutional layers followed by a bidirectional LSTM

```mermaid
graph TD
    subgraph "Tacotron_Encoder"
        TInput["Text Embeddings"] --> CBHG["CBHG Module"]
        CBHG --> TEncoded["Encoder Outputs"]
    end
    
    subgraph "Tacotron2_Encoder"
        T2Input["Text Embeddings"] --> ConvLayers["Conv Layers"]
        ConvLayers --> BiLSTM["Bidirectional LSTM"]
        BiLSTM --> T2Encoded["Encoder Outputs"]
    end
```

Sources: [TTS/tts/models/tacotron.py:64](TTS/tts/models/tacotron.py:64), [TTS/tts/models/tacotron2.py:77](TTS/tts/models/tacotron2.py:77)

### Attention Mechanism

The attention mechanism aligns encoder outputs with decoder time steps, determining which parts of the input text to focus on at each output step.

- **Tacotron**: Uses basic attention mechanisms
- **Tacotron2**: Uses location-sensitive attention

Both implementations support various attention types configured through parameters:
- Forward attention
- Windowed attention
- Location-sensitive attention

Sources: [TTS/tts/models/base_tacotron.py:187-198](TTS/tts/models/base_tacotron.py:187-198), [TTS/tts/models/tacotron.py:65-82](TTS/tts/models/tacotron.py:65-82), [TTS/tts/models/tacotron2.py:79-95](TTS/tts/models/tacotron2.py:79-95)

### Decoder

The decoder generates mel-spectrogram frames step by step:

- **Tacotron Decoder**: Implements the original Tacotron architecture
- **Tacotron2 Decoder**: Uses a more sophisticated two-layer architecture with attention and decoder RNNs

Both decoders include a "reduction factor" (`r`) that allows generating multiple frames at each step to speed up training and inference.

Sources: [TTS/tts/models/tacotron.py:65-82](TTS/tts/models/tacotron.py:65-82), [TTS/tts/models/tacotron2.py:79-95](TTS/tts/models/tacotron2.py:79-95)

### Postnet

The postnet refines the mel-spectrogram outputs from the decoder:

- **Tacotron Postnet**: Uses a CBHG network followed by a linear layer
- **Tacotron2 Postnet**: Uses a 5-layer convolutional network and adds its output to the decoder output

Sources: [TTS/tts/models/tacotron.py:83-84](TTS/tts/models/tacotron.py:83-84), [TTS/tts/models/tacotron2.py:96](TTS/tts/models/tacotron2.py:96)

## Inference Process

The inference process follows these steps:

```mermaid
sequenceDiagram
    participant Text as "Text Input"
    participant Embedding as "Character Embedding"
    participant Encoder as "Encoder"
    participant Decoder as "Decoder with Attention"
    participant Postnet as "Postnet"
    participant MelSpec as "Mel-Spectrogram"

    Text->>Embedding: Character IDs
    Embedding->>Encoder: Embedded Features
    Encoder->>Decoder: Encoder Outputs
    
    loop Autoregressive Generation
        Decoder->>Decoder: Generate next frame(s)
        Decoder->>Decoder: Check stop token
    end
    
    Decoder->>Postnet: Decoder Outputs
    Postnet->>MelSpec: Refined Mel-Spectrogram
```

Sources: [TTS/tts/models/tacotron.py:219-271](TTS/tts/models/tacotron.py:219-271), [TTS/tts/models/tacotron2.py:238-300](TTS/tts/models/tacotron2.py:238-300)

## Extended Features

Coqui-TTS's Tacotron implementations include several extended features:

### 1. Multi-Speaker Support

Both Tacotron models support multi-speaker training through either:
- Speaker embeddings: Learned embeddings for each speaker ID
- D-vectors: Pre-computed speaker embeddings (from an external speaker encoder)

```python
# Speaker embedding code example
if not self.use_d_vector_file:
    # B x 1 x speaker_embed_dim
    embedded_speakers = self.speaker_embedding(aux_input["speaker_ids"])[:, None]
else:
    # B x 1 x speaker_embed_dim
    embedded_speakers = torch.unsqueeze(aux_input["d_vectors"], 1)
encoder_outputs = self._concat_speaker_embedding(encoder_outputs, embedded_speakers)
```

Sources: [TTS/tts/models/tacotron.py:159-167](TTS/tts/models/tacotron.py:159-167), [TTS/tts/models/tacotron2.py:179-186](TTS/tts/models/tacotron2.py:179-186)

### 2. Global Style Tokens (GST)

GST enables style control by learning a set of tokens that capture different speaking styles:

- During training: GST module extracts style information from the reference mel-spectrogram
- During inference: Style can be controlled by either reference audio or token weights

Sources: [TTS/tts/models/base_tacotron.py:230-251](TTS/tts/models/base_tacotron.py:230-251), [TTS/tts/models/tacotron.py:90-96](TTS/tts/models/tacotron.py:90-96), [TTS/tts/models/tacotron2.py:102-108](TTS/tts/models/tacotron2.py:102-108)

### 3. Capacitron VAE

Capacitron VAE enables modeling prosody variations using a variational autoencoder:

- Captures prosody information in a latent space
- Allows control over speech attributes beyond just text and speaker identity

Sources: [TTS/tts/models/base_tacotron.py:253-275](TTS/tts/models/base_tacotron.py:253-275), [TTS/tts/models/tacotron.py:98-110](TTS/tts/models/tacotron.py:98-110), [TTS/tts/models/tacotron2.py:110-122](TTS/tts/models/tacotron2.py:110-122)

### 4. Double Decoder Consistency (DDC)

DDC uses a second decoder with a different reduction factor to improve convergence and alignment stability:

- Main decoder: Uses reduction factor r
- Coarse decoder: Uses a higher reduction factor (e.g., r=2 for main, r=8 for coarse)
- The alignment from both decoders is made consistent during training

Sources: [TTS/tts/models/base_tacotron.py:76-81, 207-224](TTS/tts/models/base_tacotron.py:76-81, 207-224), [TTS/tts/models/tacotron.py:127-134](TTS/tts/models/tacotron.py:127-134), [TTS/tts/models/tacotron2.py:129-145](TTS/tts/models/tacotron2.py:129-145)

### 5. Bidirectional Decoder

The bidirectional decoder runs an additional backward pass to improve training stability:

- Forward decoder: Generates mel-spectrogram from left to right
- Backward decoder: Generates mel-spectrogram from right to left
- Training enforces consistency between both outputs

Sources: [TTS/tts/models/base_tacotron.py:72-74, 199-205](TTS/tts/models/base_tacotron.py:72-74, 199-205), [TTS/tts/models/tacotron.py:113-114](TTS/tts/models/tacotron.py:113-114), [TTS/tts/models/tacotron2.py:125-126](TTS/tts/models/tacotron2.py:125-126)

## Training 

The training process for Tacotron models involves several key components:

```mermaid
graph TD
    Input["Text + Mel Pairs"] --> DataLoader["DataLoader"]
    DataLoader --> BatchProcess["Process Batch"]
    BatchProcess --> ForwardPass["Model Forward Pass"]
    ForwardPass --> LossComp["Loss Computation"]
    LossComp --> Backward["Backward Pass"]
    Backward --> Optimize["Optimizer Step"]
    
    subgraph "Loss_Components"
        MelLoss["Mel Reconstruction Loss"]
        AlignLoss["Alignment Loss"]
        StopLoss["Stop Token Loss"]
        DDCLoss["DDC Loss (if enabled)"]
        BDLoss["Bidirectional Loss (if enabled)"]
    end
```

Key training aspects include:

1. **Reduction Factor**: Controls how many frames are predicted at each decoder step
2. **Gradual Training**: Optionally reduces the reduction factor over time for better detail
3. **Teacher Forcing**: Uses ground truth as input to the decoder during training
4. **Alignment Analysis**: Monitors the diagonal alignment score to track model convergence

Sources: [TTS/tts/models/tacotron.py:280-330](TTS/tts/models/tacotron.py:280-330), [TTS/tts/models/tacotron2.py:309-357](TTS/tts/models/tacotron2.py:309-357), [TTS/tts/models/base_tacotron.py:293-306](TTS/tts/models/base_tacotron.py:293-306)

## Using Tacotron Models

### Model Initialization

Models can be initialized directly or from a configuration:

```python
# From config
from TTS.tts.configs.tacotron2_config import Tacotron2Config
from TTS.tts.models.tacotron2 import Tacotron2

config = Tacotron2Config()
model = Tacotron2.init_from_config(config)
```

Sources: [TTS/tts/models/tacotron.py:396-404](TTS/tts/models/tacotron.py:396-404), [TTS/tts/models/tacotron2.py:419-432](TTS/tts/models/tacotron2.py:419-432)

### Inference

```python
# Text input and optional auxiliary inputs
text = torch.LongTensor([[1, 2, 3, 4, 0]])  # Text with padding
aux_input = {
    "speaker_ids": torch.LongTensor([1]),
    "style_mel": reference_mel,  # Optional for style control
    "d_vectors": speaker_embedding,  # Optional for speaker control
}

# Run inference
outputs = model.inference(text, aux_input)

# Output contains:
# - model_outputs: Final mel-spectrogram output
# - decoder_outputs: Raw decoder output before postnet
# - alignments: Attention alignments
# - stop_tokens: Predicted stop tokens
```

Sources: [TTS/tts/models/tacotron.py:219-271](TTS/tts/models/tacotron.py:219-271), [TTS/tts/models/tacotron2.py:238-300](TTS/tts/models/tacotron2.py:238-300)

## Visualizing Model Outputs

Tacotron models provide built-in visualization methods for:

1. **Mel-spectrograms**: Visualizing the predicted and ground truth mel-spectrograms
2. **Alignments**: Visualizing the attention alignments to analyze the model behavior

```python
# Example visualization code from models
figures = {
    "pred_mel_spec": plot_spectrogram(pred_mel_spec, ap, output_fig=False),
    "real_mel_spec": plot_spectrogram(gt_mel_spec, ap, output_fig=False),
    "alignment": plot_alignment(align_img, output_fig=False),
}
```

Sources: [TTS/tts/models/tacotron.py:351-375](TTS/tts/models/tacotron.py:351-375), [TTS/tts/models/tacotron2.py:379-397](TTS/tts/models/tacotron2.py:379-397)

## Limitations and Considerations

1. **Autoregressive Nature**: Generation is sequential, making inference slower than non-autoregressive models like [GlowTTS and AlignTTS](#4.4)
2. **Attention Issues**: Might suffer from attention failures (skipping, repeating, or premature stopping)
3. **Training Data Requirements**: Generally requires clean, well-aligned data for good results
4. **Inference Speed**: The reduction factor (`r`) parameter trades quality for speed

## Summary

Tacotron models provide a powerful framework for high-quality speech synthesis in Coqui-TTS with several beneficial extensions. While more recent non-autoregressive approaches may offer faster inference times, Tacotron models (particularly Tacotron2) still deliver excellent quality and flexibility, especially when combined with extensions like GST, multi-speaker support, and Capacitron VAE.

---

# Page: GlowTTS and AlignTTS

# GlowTTS and AlignTTS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/tts/layers/generic/wavenet.py](TTS/tts/layers/generic/wavenet.py)
- [TTS/tts/layers/glow_tts/decoder.py](TTS/tts/layers/glow_tts/decoder.py)
- [TTS/tts/layers/glow_tts/duration_predictor.py](TTS/tts/layers/glow_tts/duration_predictor.py)
- [TTS/tts/layers/glow_tts/encoder.py](TTS/tts/layers/glow_tts/encoder.py)
- [TTS/tts/layers/glow_tts/glow.py](TTS/tts/layers/glow_tts/glow.py)
- [TTS/tts/layers/glow_tts/transformer.py](TTS/tts/layers/glow_tts/transformer.py)
- [TTS/tts/layers/vits/networks.py](TTS/tts/layers/vits/networks.py)
- [TTS/tts/layers/vits/stochastic_duration_predictor.py](TTS/tts/layers/vits/stochastic_duration_predictor.py)
- [TTS/tts/models/align_tts.py](TTS/tts/models/align_tts.py)
- [TTS/tts/models/base_tacotron.py](TTS/tts/models/base_tacotron.py)
- [TTS/tts/models/glow_tts.py](TTS/tts/models/glow_tts.py)
- [TTS/tts/models/tacotron.py](TTS/tts/models/tacotron.py)
- [TTS/tts/models/tacotron2.py](TTS/tts/models/tacotron2.py)
- [TTS/vocoder/layers/melgan.py](TTS/vocoder/layers/melgan.py)

</details>



This document provides a comprehensive overview of GlowTTS and AlignTTS, two non-autoregressive text-to-speech (TTS) models implemented in the Coqui TTS repository. Both models enable fast and efficient speech synthesis by generating mel-spectrograms in parallel rather than sequentially. For more general information about TTS models, see the [Model Architectures](#4) page.

## Overview

GlowTTS and AlignTTS represent two different approaches to solving the alignment problem in TTS systems:

- **GlowTTS**: A flow-based generative model that uses normalizing flows and monotonic alignment search to enable parallel synthesis.
- **AlignTTS**: A feed-forward Transformer model that uses a mixture density network (MDN) for alignment prediction and follows a multi-phase training approach.

Both models overcome the speed limitations of autoregressive models like Tacotron by adopting parallel generation strategies, making them significantly faster at inference time.

Sources:
- [TTS/tts/models/glow_tts.py:22-58]()
- [TTS/tts/models/align_tts.py:70-95]()

## Model Architectures

### GlowTTS Architecture

```mermaid
graph TD
    subgraph "GlowTTS Model Architecture"
        Text["Text Input"] --> Emb["Embedding Layer<br>(GlowTTS.emb)"]
        Emb --> Enc["Encoder<br>(GlowTTS.encoder)"]
        Enc --> OMean["Mean<br>(o_mean)"]
        Enc --> OLogScale["Log Scale<br>(o_log_scale)"]
        Enc --> ODurLog["Log Duration<br>(o_dur_log)"]
        
        OMean --> Align["Alignment<br>(maximum_path)"]
        OLogScale --> Align
        
        ODurLog --> DurForm["Format Durations<br>(format_durations)"]
        DurForm --> Expand["Expand Outputs<br>(generate_path)"]
        
        OMean --> Expand
        OLogScale --> Expand
        
        Expand --> Dec["Decoder<br>(GlowTTS.decoder)"]
        Dec --> MelSpec["Mel-Spectrogram"]
        
        SpeakerEmb["Speaker Embedding<br>(optional)"] -.-> Enc
    end
```

### AlignTTS Architecture

```mermaid
graph TD
    subgraph "AlignTTS Model Architecture"
        Text["Text Input"] --> Emb["Embedding Layer<br>(AlignTTS.emb)"]
        Emb --> Enc["Encoder<br>(AlignTTS.encoder)"]
        Enc --> MDN["MDN Block<br>(AlignTTS.mdn_block)"]
        Enc --> DP["Duration Predictor<br>(AlignTTS.duration_predictor)"]
        
        MDN --> Mu["μ (mu)"]
        MDN --> LogSigma["log σ (log_sigma)"]
        Mu --> Align["Alignment<br>(compute_align_path)"]
        LogSigma --> Align
        
        Align --> DurMAS["Duration MAS<br>(dr_mas)"]
        DurMAS --> Expand["Expand Encoder Outputs<br>(expand_encoder_outputs)"]
        
        DP --> ODurLog["Log Duration<br>(o_dr_log)"]
        ODurLog --> DurForm["Format Durations<br>(format_durations)"]
        DurForm --> Expand
        
        Enc --> Expand
        Expand --> Dec["Decoder<br>(AlignTTS.decoder)"]
        Dec --> MelSpec["Mel-Spectrogram"]
        
        SpeakerEmb["Speaker Embedding<br>(optional)"] -.-> Enc
    end
```

Sources:
- [TTS/tts/models/glow_tts.py:137-179]()
- [TTS/tts/models/glow_tts.py:341-374]()
- [TTS/tts/models/align_tts.py:133-181]()
- [TTS/tts/models/align_tts.py:319-340]()

## GlowTTS In Detail

GlowTTS is a flow-based generative model for text-to-speech synthesis, introduced in the paper "Glow-TTS: A Generative Flow for Text-to-Speech via Monotonic Alignment Search" (https://arxiv.org/abs/2005.11129).

### Core Components

#### Encoder

The encoder transforms input text embeddings into latent representations and produces three outputs:
- Mean vectors (`o_mean`)
- Log-scale vectors (`o_log_scale`) 
- Log-duration predictions (`o_dur_log`)

The encoder supports multiple architectures via the `encoder_type` parameter:
- `rel_pos_transformer`: Relative Position Transformer (default)
- `gated_conv`: Gated Convolutional Network
- `residual_conv_bn`: Residual Convolutional Network
- `time_depth_separable`: Time-Depth Separable Convolutional Network

```python
# Encoder initialization
self.encoder = Encoder(
    self.num_chars,
    out_channels=self.out_channels,
    hidden_channels=self.hidden_channels_enc,
    hidden_channels_dp=self.hidden_channels_dp,
    encoder_type=self.encoder_type,
    encoder_params=self.encoder_params,
    mean_only=self.mean_only,
    use_prenet=self.use_encoder_prenet,
    dropout_p_dp=self.dropout_p_dp,
    c_in_channels=self.c_in_channels,
)
```

#### Duration Predictor

The duration predictor is built into the encoder and estimates the number of acoustic frames for each text token. It consists of:
- 2 convolutional layers with kernel size 3
- Layer normalization
- ReLU activations
- Dropout for regularization

#### Flow-based Decoder

The decoder uses a series of invertible transformations to convert latent representations into mel-spectrograms. Each flow block consists of:
- **ActNorm**: Activation normalization layer
- **InvConvNear**: Invertible 1x1 convolution with input splitting
- **CouplingBlock**: Affine coupling layer with WaveNet-based transformation

```python
# Decoder initialization
self.decoder = Decoder(
    self.out_channels,
    self.hidden_channels_dec,
    self.kernel_size_dec,
    self.dilation_rate,
    self.num_flow_blocks_dec,
    self.num_block_layers,
    dropout_p=self.dropout_p_dec,
    num_splits=self.num_splits,
    num_squeeze=self.num_squeeze,
    sigmoid_scale=self.sigmoid_scale,
    c_in_channels=self.c_in_channels,
)
```

### Alignment Mechanism

During training, GlowTTS uses Monotonic Alignment Search (MAS) to find the most likely alignment between text tokens and mel-spectrogram frames:

1. The encoder outputs parameters of a Gaussian distribution for each text token
2. The decoder converts mel-spectrograms to a latent space
3. MAS finds the alignment path that maximizes the likelihood of the latent representation given the encoder distributions
4. This alignment provides the ground truth for the duration predictor

The key alignment code is found in the `forward` method:

```python
# Calculate log probability tensor
logp1 = torch.sum(-0.5 * math.log(2 * math.pi) - o_log_scale, [1]).unsqueeze(-1)
logp2 = torch.matmul(o_scale.transpose(1, 2), -0.5 * (z**2))
logp3 = torch.matmul((o_mean * o_scale).transpose(1, 2), z)
logp4 = torch.sum(-0.5 * (o_mean**2) * o_scale, [1]).unsqueeze(-1)
logp = logp1 + logp2 + logp3 + logp4

# Find the alignment path
attn = maximum_path(logp, attn_mask.squeeze(1)).unsqueeze(1).detach()
```

### Inference Process

During inference:
1. The encoder converts text to latent representations
2. The duration predictor estimates the duration of each text token
3. These durations are used to expand the encoder outputs
4. The decoder transforms the expanded representations into a mel-spectrogram

```python
# Get durations from duration predictor and expand
w = (torch.exp(o_dur_log) - 1) * x_mask * self.length_scale
w_ceil = torch.clamp_min(torch.ceil(w), 1)
y_lengths = torch.clamp_min(torch.sum(w_ceil, [1, 2]), 1).long()

# Generate path from durations
attn = generate_path(w_ceil.squeeze(1), attn_mask.squeeze(1)).unsqueeze(1)

# Create expanded features
y_mean, y_log_scale, o_attn_dur = self.compute_outputs(attn, o_mean, o_log_scale, x_mask)

# Apply decoder
z = (y_mean + torch.exp(y_log_scale) * torch.randn_like(y_mean) * self.inference_noise_scale) * y_mask
y, logdet = self.decoder(z, y_mask, g=g, reverse=True)
```

Sources:
- [TTS/tts/models/glow_tts.py:59-105]()
- [TTS/tts/layers/glow_tts/encoder.py:15-179]()
- [TTS/tts/layers/glow_tts/decoder.py:50-142]()
- [TTS/tts/models/glow_tts.py:341-374]()
- [TTS/tts/models/glow_tts.py:193-260]()

## AlignTTS In Detail

AlignTTS is a feed-forward Transformer-based model introduced in the paper "AlignTTS: Efficient Feed-Forward Text-to-Speech System without Explicit Alignment" (https://arxiv.org/pdf/2003.01950.pdf).

### Core Components

#### Encoder

The encoder transforms the input text embeddings into latent representations. AlignTTS supports different encoder architectures through the `encoder_type` parameter, with the default being a feed-forward Transformer.

```python
self.encoder = Encoder(
    config.model_args.hidden_channels,
    config.model_args.hidden_channels,
    config.model_args.encoder_type,
    config.model_args.encoder_params,
    self.embedded_speaker_dim,
)
```

#### Mixture Density Network (MDN)

The MDN Block predicts Gaussian mixture parameters (mu, log_sigma) for each text-speech position pair:

```python
self.mdn_block = MDNBlock(config.model_args.hidden_channels, 2 * config.model_args.out_channels)
```

These parameters define a probability distribution over possible alignments. During training, the model computes:

```python
# Compute log probabilities
log_p = self.compute_log_probs(mu, log_sigma, y)
# Find the max alignment path
attn = maximum_path(log_p, attn_mask.squeeze(1)).unsqueeze(1)
dr_mas = torch.sum(attn, -1)
```

#### Duration Predictor

The duration predictor is implemented as a separate module:

```python
self.duration_predictor = DurationPredictor(config.model_args.hidden_channels_dp)
```

#### Decoder

The decoder is another neural network that converts the expanded encoder outputs into mel-spectrograms:

```python
self.decoder = Decoder(
    config.model_args.out_channels,
    config.model_args.hidden_channels,
    config.model_args.decoder_type,
    config.model_args.decoder_params,
)
```

### Training Phases

AlignTTS training happens in multiple phases, each focusing on different components:

```python
# Phase 0: Train encoder and MDN
if phase == 0:
    o_en, o_en_dp, x_mask, g = self._forward_encoder(x, x_lengths, g)
    dr_mas, mu, log_sigma, logp = self._forward_mdn(o_en, y, y_lengths, x_mask)
    y_mask = torch.unsqueeze(sequence_mask(y_lengths, None), 1).to(o_en_dp.dtype)
    attn = self.generate_attn(dr_mas, x_mask, y_mask)

# Phase 1: Train decoder
elif phase == 1:
    o_en, o_en_dp, x_mask, g = self._forward_encoder(x, x_lengths, g)
    dr_mas, _, _, _ = self._forward_mdn(o_en, y, y_lengths, x_mask)
    o_de, attn = self._forward_decoder(o_en.detach(), o_en_dp.detach(), dr_mas.detach(), x_mask, y_lengths, g=g)

# Phase 2: Train the whole except duration predictor
elif phase == 2:
    o_en, o_en_dp, x_mask, g = self._forward_encoder(x, x_lengths, g)
    dr_mas, mu, log_sigma, logp = self._forward_mdn(o_en, y, y_lengths, x_mask)
    o_de, attn = self._forward_decoder(o_en, o_en_dp, dr_mas, x_mask, y_lengths, g=g)

# Phase 3: Train duration predictor
elif phase == 3:
    o_en, o_en_dp, x_mask, g = self._forward_encoder(x, x_lengths, g)
    o_dr_log = self.duration_predictor(x, x_mask)
    dr_mas, mu, log_sigma, logp = self._forward_mdn(o_en, y, y_lengths, x_mask)
    o_de, attn = self._forward_decoder(o_en, o_en_dp, dr_mas, x_mask, y_lengths, g=g)
    o_dr_log = o_dr_log.squeeze(1)
```

The training phase is determined dynamically during training:

```python
def on_epoch_start(self, trainer):
    """Set AlignTTS training phase on epoch start."""
    self.phase = self._set_phase(trainer.config, trainer.total_steps_done)
```

### Inference Process

During inference:
1. The encoder converts text to latent representations
2. The duration predictor estimates duration of each text token
3. The encoder outputs are expanded according to these durations
4. The decoder transforms these expanded representations into a mel-spectrogram

```python
o_en, o_en_dp, x_mask, g = self._forward_encoder(x, x_lengths, g)
o_dr_log = self.duration_predictor(o_en_dp, x_mask)
o_dr = self.format_durations(o_dr_log, x_mask).squeeze(1)
y_lengths = o_dr.sum(1)
o_de, attn = self._forward_decoder(o_en, o_en_dp, o_dr, x_mask, y_lengths, g=g)
```

Sources:
- [TTS/tts/models/align_tts.py:105-135]()
- [TTS/tts/models/align_tts.py:149-169]()
- [TTS/tts/models/align_tts.py:270-318]()
- [TTS/tts/models/align_tts.py:320-340]()
- [TTS/tts/models/align_tts.py:414-435]()

## Multi-Speaker Support

Both GlowTTS and AlignTTS support multi-speaker synthesis through:

1. **Speaker Embeddings**: Learned embeddings for each speaker ID
2. **D-Vectors**: Pre-trained speaker embeddings for voice cloning

```mermaid
graph TD
    subgraph "Multi-Speaker Integration"
        Text["Text Input"] --> Emb["Embedding Layer"]
        Emb --> Enc["Encoder"]
        
        SpeakerID["Speaker ID"] --> SpeakerEmb["Speaker Embedding<br>(GlowTTS.emb_g / AlignTTS.speaker_embedding)"]
        DVectors["D-Vectors"] --> EmbProj["Normalization Layer<br>(F.normalize)"]
        
        SpeakerEmb --> SpeakerCond["Speaker Conditioning"]
        EmbProj --> SpeakerCond
        
        SpeakerCond --> Enc
        Enc --> Rest["Remaining Model Components"]
    end
```

The speaker integration is done via:

```python
# In GlowTTS
def _speaker_embedding(self, aux_input: Dict) -> Union[torch.tensor, None]:
    g = self._set_speaker_input(aux_input)
    if g is not None:
        if hasattr(self, "emb_g"):
            # use speaker embedding layer
            if not g.size():  # if is a scalar
                g = g.unsqueeze(0)  # unsqueeze
            g = F.normalize(self.emb_g(g)).unsqueeze(-1)  # [b, h, 1]
        else:
            # use d-vector
            g = F.normalize(g).unsqueeze(-1)  # [b, h, 1]
    return g
```

```python
# In AlignTTS
def _concat_speaker_embedding(o_en, g):
    g_exp = g.expand(-1, -1, o_en.size(-1))  # [B, C, T_en]
    o_en = torch.cat([o_en, g_exp], 1)
    return o_en
```

Sources:
- [TTS/tts/models/glow_tts.py:107-136]()
- [TTS/tts/models/glow_tts.py:161-191]()
- [TTS/tts/models/align_tts.py:123-135]()
- [TTS/tts/models/align_tts.py:206-217]()

## Model Comparison

| Feature | GlowTTS | AlignTTS |
|---------|---------|----------|
| Core mechanism | Flow-based generative model | Feed-Forward Transformer |
| Alignment method | Monotonic Alignment Search | Mixture Density Network |
| Training approach | Single phase | Multi-phase (4 phases) |
| Encoder options | Multiple architectures | Multiple architectures |
| Decoder | Invertible flow-based | Transformer/conv-based |
| Latent representation | Probabilistic (mean, log-scale) | Deterministic |
| Base class | BaseTTS | BaseTTS |
| Implementation | `TTS/tts/models/glow_tts.py` | `TTS/tts/models/align_tts.py` |
| Paper | arxiv:2005.11129 | arxiv:2003.01950 |

## Integration with TTS Pipeline

Both models follow the base TTS model API design:

```mermaid
flowchart TD
    subgraph "TTS Pipeline Integration"
        Text["Text Input"] --> Tokenizer["Tokenizer<br>(TTSTokenizer)"]
        Tokenizer --> Model["TTS Model<br>(GlowTTS/AlignTTS)"]
        
        Speaker["Speaker Information"] --> Model
        
        Model --> MelSpec["Mel-Spectrogram"]
        MelSpec --> Vocoder["Vocoder<br>(HiFiGAN/WaveRNN/etc.)"]
        Vocoder --> Audio["Audio Output"]
    end
```

Key integration points include:

1. Both inherit from `BaseTTS`, implementing:
   - `forward()`: Forward pass during training
   - `inference()`: Generation during inference
   - `train_step()`: Standard training step
   - `eval_step()`: Standard evaluation step

2. Both support initialization from config:
   ```python
   @staticmethod
   def init_from_config(config: "GlowTTSConfig", samples: Union[List[List], List[Dict]] = None, verbose=True):
       ap = AudioProcessor.init_from_config(config, verbose)
       tokenizer, new_config = TTSTokenizer.init_from_config(config)
       speaker_manager = SpeakerManager.init_from_config(config, samples)
       return GlowTTS(new_config, ap, tokenizer, speaker_manager)
   ```

3. Both generate mel-spectrograms that are later converted to waveforms by a vocoder

4. Both implement common logging and checkpointing features

Sources:
- [TTS/tts/models/glow_tts.py:457-508]()
- [TTS/tts/models/glow_tts.py:542-557]()
- [TTS/tts/models/align_tts.py:341-362]()
- [TTS/tts/models/align_tts.py:434-448]()

## Conclusion

GlowTTS and AlignTTS represent two different approaches to non-autoregressive text-to-speech synthesis:

- **GlowTTS** leverages normalizing flows and adopts a probabilistic approach to the alignment problem, using maximum likelihood training and monotonic alignment search.

- **AlignTTS** uses a feed-forward Transformer architecture with a mixture density network for alignment prediction, training the model in multiple phases for stability.

Both models achieve fast and high-quality speech synthesis by generating mel-spectrograms in parallel rather than sequentially, overcoming the speed limitations of autoregressive models like Tacotron.

---

# Page: Vocoder Models

# Vocoder Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/bin/compute_statistics.py](TTS/bin/compute_statistics.py)
- [TTS/bin/tune_wavegrad.py](TTS/bin/tune_wavegrad.py)
- [TTS/vocoder/datasets/__init__.py](TTS/vocoder/datasets/__init__.py)
- [TTS/vocoder/datasets/gan_dataset.py](TTS/vocoder/datasets/gan_dataset.py)
- [TTS/vocoder/datasets/preprocess.py](TTS/vocoder/datasets/preprocess.py)
- [TTS/vocoder/datasets/wavegrad_dataset.py](TTS/vocoder/datasets/wavegrad_dataset.py)
- [TTS/vocoder/datasets/wavernn_dataset.py](TTS/vocoder/datasets/wavernn_dataset.py)
- [TTS/vocoder/layers/hifigan.py](TTS/vocoder/layers/hifigan.py)
- [TTS/vocoder/layers/losses.py](TTS/vocoder/layers/losses.py)
- [TTS/vocoder/models/gan.py](TTS/vocoder/models/gan.py)
- [TTS/vocoder/models/hifigan_discriminator.py](TTS/vocoder/models/hifigan_discriminator.py)
- [TTS/vocoder/models/hifigan_generator.py](TTS/vocoder/models/hifigan_generator.py)
- [TTS/vocoder/models/melgan_discriminator.py](TTS/vocoder/models/melgan_discriminator.py)
- [TTS/vocoder/models/melgan_multiscale_discriminator.py](TTS/vocoder/models/melgan_multiscale_discriminator.py)
- [TTS/vocoder/models/wavegrad.py](TTS/vocoder/models/wavegrad.py)
- [TTS/vocoder/models/wavernn.py](TTS/vocoder/models/wavernn.py)
- [TTS/vocoder/utils/distribution.py](TTS/vocoder/utils/distribution.py)
- [TTS/vocoder/utils/generic_utils.py](TTS/vocoder/utils/generic_utils.py)

</details>



Vocoder models are a critical component in the TTS pipeline, responsible for converting spectral representations (typically mel-spectrograms) into waveforms. While TTS models generate the mel-spectrograms from text, vocoders transform these spectrograms into high-quality audio signals. This document provides an overview of the vocoder models implemented in the Coqui TTS framework, their architectures, and how they integrate with the TTS pipeline.

For information about training vocoder models, see [Training Vocoders](#5.2).

## 1. Role in the TTS Pipeline

Vocoders serve as the final stage in the TTS synthesis process, taking frequency-domain representations and generating time-domain audio signals.

```mermaid
flowchart LR
    subgraph "TTS Pipeline"
        direction LR
        Text["Text Input"] --> TextProcessor["Text Processing"]
        TextProcessor --> TTSModel["TTS Model"]
        TTSModel --> MelSpectrogram["Mel-Spectrogram"]
        MelSpectrogram --> Vocoder["Vocoder Model"]
        Vocoder --> Audio["Audio Output"]
    end

    style Vocoder stroke-width:3px
```

Sources: [TTS/vocoder/utils/generic_utils.py:11-29](TTS/vocoder/utils/generic_utils.py:11-29)

## 2. Vocoder Model Architecture Overview

All vocoders in the Coqui TTS framework inherit from a common base class, providing a consistent interface for training and inference.

```mermaid
classDiagram
    direction TB
    BaseVocoder <|-- Wavernn
    BaseVocoder <|-- Wavegrad
    BaseVocoder <|-- GAN
    GAN <|-- HifiganGenerator
    
    class BaseVocoder {
        +forward()
        +inference()
        +train_step()
        +eval_step()
        +load_checkpoint()
    }
    
    class Wavernn {
        +mode: str|int
        +upsample: UpsampleNetwork
        +inference()
    }
    
    class Wavegrad {
        +dblocks: nn.ModuleList
        +ublocks: nn.ModuleList
        +compute_noise_level()
        +inference()
    }
    
    class GAN {
        +model_g: Generator
        +model_d: Discriminator
        +train_disc: bool
        +inference()
    }
    
    class HifiganGenerator {
        +ups: nn.ModuleList
        +resblocks: nn.ModuleList
        +remove_weight_norm()
    }
```

Sources: 
- [TTS/vocoder/models/wavernn.py:193-645](TTS/vocoder/models/wavernn.py:193-645)
- [TTS/vocoder/models/wavegrad.py:36-345](TTS/vocoder/models/wavegrad.py:36-345)
- [TTS/vocoder/models/gan.py:21-374](TTS/vocoder/models/gan.py:21-374)
- [TTS/vocoder/models/hifigan_generator.py:162-302](TTS/vocoder/models/hifigan_generator.py:162-302)

## 3. Vocoder Model Types

### 3.1 WaveRNN

WaveRNN is an autoregressive vocoder that generates audio samples one by one. It uses recurrent neural networks (specifically GRUs) to model dependencies between audio samples.

```mermaid
flowchart TB
    subgraph "WaveRNN Architecture"
        direction TB
        Input["Input Mel-Spectrogram"] --> Upsample["Upsample Network"]
        Upsample --> RNN1["RNN Layer 1"]
        Upsample --> AuxNet["Auxiliary Network (optional)"]
        RNN1 --> RNN2["RNN Layer 2"]
        AuxNet --> RNN2
        RNN2 --> FC["Fully Connected Layers"]
        AuxNet --> FC
        FC --> Output["Output Distribution"]
    end
```

WaveRNN features:
- Supports various output distributions:
  - Mixture of Logistic Distributions ("mold")
  - Gaussian distribution ("gauss") 
  - Quantized bits (integer value, e.g., 10 for 10-bit audio)
- Uses an upsampling network to match mel-spectrogram timesteps to audio sample rate
- Optional auxiliary network for conditioning
- Efficient sample-by-sample generation

Sources: 
- [TTS/vocoder/models/wavernn.py:193-645](TTS/vocoder/models/wavernn.py:193-645)
- [TTS/vocoder/datasets/wavernn_dataset.py:8-118](TTS/vocoder/datasets/wavernn_dataset.py:8-118)

### 3.2 WaveGrad

WaveGrad is a diffusion-based vocoder that starts with Gaussian noise and iteratively refines it into a waveform through a series of denoising steps.

```mermaid
flowchart TB
    subgraph "WaveGrad Architecture"
        direction TB
        MelSpec["Mel-Spectrogram"] --> XConv["x_conv"]
        Noise["Gaussian Noise"] --> YConv["y_conv"]
        YConv --> DBlocks["Downsampling Blocks (DBlocks)"]
        DBlocks --> FiLM["FiLM Layers"]
        XConv --> UBlocks["Upsampling Blocks (UBlocks)"]
        FiLM --> UBlocks
        UBlocks --> OutConv["out_conv"]
        OutConv --> Output["Audio Output"]
    end
```

WaveGrad features:
- Based on diffusion probabilistic models
- Uses a noise schedule that controls the denoising process
- Can balance inference speed and quality by adjusting the number of refinement steps
- Has a U-net-like architecture with downsampling and upsampling paths
- Conditioning mechanism through FiLM (Feature-wise Linear Modulation)

Sources: 
- [TTS/vocoder/models/wavegrad.py:36-345](TTS/vocoder/models/wavegrad.py:36-345)
- [TTS/vocoder/datasets/wavegrad_dataset.py:12-151](TTS/vocoder/datasets/wavegrad_dataset.py:12-151)
- [TTS/bin/tune_wavegrad.py:1-104](TTS/bin/tune_wavegrad.py:1-104)

### 3.3 HiFiGAN

HiFiGAN is a GAN-based vocoder that uses generative adversarial networks to produce high-fidelity audio efficiently.

```mermaid
flowchart TB
    subgraph "HiFiGAN Architecture"
        direction TB
        subgraph "Generator"
            MelSpec["Mel-Spectrogram"] --> ConvPre["Conv Pre-processing"]
            ConvPre --> Upsample["Upsampling Blocks"]
            Upsample --> MRF["Multi-Receptive Field Fusion"]
            MRF --> ConvPost["Conv Post-processing"]
            ConvPost --> Tanh["Tanh Activation"]
            Tanh --> GenOutput["Generated Waveform"]
        end
        
        subgraph "Discriminator"
            GenOutput --> MPD["Multi-Period Discriminator"]
            GenOutput --> MSD["Multi-Scale Discriminator"]
            MPD --> CombinedScore["Combined Discriminator Score"]
            MSD --> CombinedScore
        end
    end
```

HiFiGAN features:
- Non-autoregressive, fully convolutional architecture for fast inference
- Multi-Receptive Field Fusion (MRF) to capture various contexts
- Multi-Period and Multi-Scale Discriminators for high audio quality
- Uses transposed convolutions for upsampling
- Residual blocks for improved gradient flow

Sources: 
- [TTS/vocoder/models/hifigan_generator.py:162-302](TTS/vocoder/models/hifigan_generator.py:162-302)
- [TTS/vocoder/models/hifigan_discriminator.py:9-218](TTS/vocoder/models/hifigan_discriminator.py:9-218)
- [TTS/vocoder/layers/hifigan.py:5-57](TTS/vocoder/layers/hifigan.py:5-57)

### 3.4 MelGAN

MelGAN is another GAN-based vocoder similar to HiFiGAN but with a different architecture.

```mermaid
flowchart TB
    subgraph "MelGAN Architecture"
        direction LR
        subgraph "Generator"
            MelSpec["Mel-Spectrogram"] --> UpConv["Upsampling Convolutions"]
            UpConv --> ResBlocks["Residual Blocks"]
            ResBlocks --> OutConv["Output Convolution"]
            OutConv --> GenOutput["Generated Waveform"]
        end
        
        subgraph "Discriminator"
            GenOutput --> MultiScaleDisc["Multi-Scale Discriminator"]
            MultiScaleDisc --> DiscOutput["Discriminator Output"]
        end
    end
```

MelGAN features:
- Fully convolutional architecture
- Multi-scale discriminator approach
- Optimized for fast inference
- Residual connections for better gradient flow

Sources: 
- [TTS/vocoder/models/melgan_discriminator.py:6-84](TTS/vocoder/models/melgan_discriminator.py:6-84)
- [TTS/vocoder/models/melgan_multiscale_discriminator.py:6-50](TTS/vocoder/models/melgan_multiscale_discriminator.py:6-50)

## 4. Training and Loss Functions

Vocoder training involves specialized loss functions and data processing techniques tailored to each model type.

```mermaid
flowchart LR
    subgraph "Vocoder Training Pipeline"
        direction LR
        Audio["Audio Files"] --> DataProcessing["Data Processing"]
        DataProcessing --> Mel["Mel-Spectrogram Extraction"]
        DataProcessing --> Waveform["Waveform Processing"]
        Mel --> Dataset["Dataset Creation"]
        Waveform --> Dataset
        Dataset --> DataLoader["Data Loader"]
        DataLoader --> ModelTraining["Model Training"]
        ModelTraining --> Loss["Loss Computation"]
        Loss --> Backward["Backward Pass"]
        Backward --> ModelTraining
    end
```

### 4.1 Loss Functions

The TTS framework provides various loss functions for training vocoders:

| Vocoder Type | Primary Loss Functions |
|--------------|------------------------|
| WaveRNN | Discretized Mix Logistic Loss, Gaussian Loss, Cross-Entropy Loss |
| WaveGrad | L1 Loss (between predicted and target noise) |
| HiFiGAN | Adversarial Loss, Feature Matching Loss, Mel-Spectrogram Loss |
| MelGAN | Adversarial Loss, Feature Matching Loss, STFT Loss |

Multi-resolution STFT (Short-Time Fourier Transform) loss is commonly used to improve the spectral characteristics of the generated audio.

Sources: 
- [TTS/vocoder/layers/losses.py:15-368](TTS/vocoder/layers/losses.py:15-368)
- [TTS/vocoder/utils/distribution.py:9-154](TTS/vocoder/utils/distribution.py:9-154)

### 4.2 Data Processing

Training vocoders requires preprocessing audio data with these techniques:

- Mel-spectrogram extraction with configurable parameters
- Audio normalization and quantization
- Mu-law encoding for WaveRNN in bits mode
- Segment extraction for fixed-length training samples
- Optional noise augmentation

```mermaid
flowchart TB
    subgraph "Audio Processing Pipeline"
        direction TB
        Audio["Raw Audio"] --> LoadAudio["Load Audio"]
        LoadAudio --> Preprocess["Preprocess Audio \n(Normalization, Padding)"]
        Preprocess --> ExtractMel["Extract Mel-Spectrogram"]
        Preprocess --> QuantizeMulaw["Quantize/Mu-law (optional)"]
        ExtractMel --> Cache["Feature Cache (optional)"]
        QuantizeMulaw --> Segment["Extract Segments"]
        Cache --> Dataset["Dataset Creation"]
        Segment --> Dataset
    end
```

Sources: 
- [TTS/vocoder/datasets/preprocess.py:13-75](TTS/vocoder/datasets/preprocess.py:13-75)
- [TTS/vocoder/datasets/gan_dataset.py:11-153](TTS/vocoder/datasets/gan_dataset.py:11-153)
- [TTS/vocoder/datasets/wavegrad_dataset.py:12-151](TTS/vocoder/datasets/wavegrad_dataset.py:12-151)
- [TTS/vocoder/datasets/wavernn_dataset.py:8-118](TTS/vocoder/datasets/wavernn_dataset.py:8-118)
- [TTS/bin/compute_statistics.py:1-96](TTS/bin/compute_statistics.py:1-96)

## 5. Inference Pipeline

The vocoder inference process transforms mel-spectrograms into audio waveforms with model-specific techniques.

```mermaid
flowchart LR
    subgraph "Vocoder Inference"
        direction LR
        MelSpec["Mel-Spectrogram"] --> |"Pre-processing"| ModelInput["Model Input"]
        
        subgraph "Model-Specific Inference"
            ModelInput --> |"WaveRNN"| Autoregressive["Autoregressive Sampling"]
            ModelInput --> |"WaveGrad"| Diffusion["Diffusion Sampling"]
            ModelInput --> |"HiFiGAN/MelGAN"| SinglePass["Single Forward Pass"]
        end
        
        Autoregressive --> PostProcess["Post-processing"]
        Diffusion --> PostProcess
        SinglePass --> PostProcess
        
        PostProcess --> Audio["Audio Output"]
    end
```

Inference methods vary by model type:

| Vocoder Type | Inference Method | Characteristics |
|--------------|------------------|-----------------|
| WaveRNN | Autoregressive | Sample-by-sample generation, can be optimized with batched inference |
| WaveGrad | Iterative diffusion | Multi-step refinement from noise to audio, adjustable speed-quality tradeoff |
| HiFiGAN | Single-pass | Fast, non-autoregressive generation with a single forward pass |
| MelGAN | Single-pass | Fast, non-autoregressive generation with a single forward pass |

Sources: 
- [TTS/vocoder/models/wavernn.py:315-413](TTS/vocoder/models/wavernn.py:315-413)
- [TTS/vocoder/models/wavegrad.py:126-145](TTS/vocoder/models/wavegrad.py:126-145)
- [TTS/vocoder/models/hifigan_generator.py:267-282](TTS/vocoder/models/hifigan_generator.py:267-282)
- [TTS/vocoder/utils/generic_utils.py:32-72](TTS/vocoder/utils/generic_utils.py:32-72)

## 6. Selecting a Vocoder Model

Each vocoder model has different characteristics that make them suitable for different use cases:

| Vocoder | Pros | Cons | Best Use Case |
|---------|------|------|---------------|
| WaveRNN | High-quality audio, flexible output distributions | Slower inference (autoregressive) | Applications with strict quality requirements |
| WaveGrad | Adjustable quality-speed tradeoff, good quality | Iterative process adds latency | Applications that need balance between quality and speed |
| HiFiGAN | Very fast inference, high-quality | More complex training | Real-time applications requiring high quality |
| MelGAN | Very fast inference | Lower quality than HiFiGAN | Applications prioritizing speed over quality |

## 7. Integration with TTS Pipeline

Vocoders integrate with TTS models to form a complete text-to-speech pipeline:

```mermaid
flowchart LR
    subgraph "Complete TTS System"
        direction LR
        Text["Text Input"] --> TextProc["Text Processor"]
        TextProc --> TTSModel["TTS Model (e.g., Tacotron, VITS)"]
        TTSModel --> MelSpec["Mel-Spectrogram"]
        
        subgraph "Vocoder"
            MelSpec --> VocoderModel["Vocoder Model"]
            VocoderModel --> Wave["Waveform"]
        end
        
        Wave --> Audio["Audio Output"]
    end
```

In some TTS models like VITS, the vocoder is integrated directly into the model, eliminating the need for a separate vocoder. Other models like Tacotron2 require a separate vocoder to generate audio from the predicted mel-spectrograms.

Sources: 
- [TTS/vocoder/utils/generic_utils.py:11-29](TTS/vocoder/utils/generic_utils.py:11-29)
- [TTS/vocoder/datasets/__init__.py:13-58](TTS/vocoder/datasets/__init__.py:13-58)

## Summary

Vocoder models are a critical component in the TTS pipeline, converting spectral representations into waveforms. The Coqui TTS framework supports various vocoder architectures, each with different characteristics suitable for different use cases. Understanding these models and their properties helps in selecting the appropriate vocoder for specific requirements and constraints.

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/bin/compute_attention_masks.py](TTS/bin/compute_attention_masks.py)
- [TTS/bin/extract_tts_spectrograms.py](TTS/bin/extract_tts_spectrograms.py)
- [TTS/bin/train_tts.py](TTS/bin/train_tts.py)
- [notebooks/ExtractTTSpectrogram.ipynb](notebooks/ExtractTTSpectrogram.ipynb)
- [tests/data_tests/test_loader.py](tests/data_tests/test_loader.py)
- [tests/vocoder_tests/test_melgan_train.py](tests/vocoder_tests/test_melgan_train.py)

</details>



The Coqui TTS Training System provides a comprehensive framework for training various text-to-speech models. This document describes the architecture, components, and workflow of the training system. For specific guides on training different model types, see [Training TTS Models](#5.1), [Training Vocoders](#5.2), or [Speaker Encoder Training](#5.3).

## Architecture Overview

The training system is designed with modularity in mind, allowing for flexible configuration and support for multiple model architectures.

### Training System Architecture

```mermaid
flowchart TD
    subgraph "Training Flow"
        Config["Configuration Loading"] --> DataLoading["Data Loading"]
        DataLoading --> ModelSetup["Model Setup"]
        ModelSetup --> Training["Training Loop"]
        Training --> Evaluation["Evaluation"]
        Training --> Checkpointing["Model Checkpointing"]
    end

    subgraph "Components"
        ConfigFiles["Config Files (.json)"] --> Config
        Datasets["Dataset Files"] --> DataLoading
        TTSTokenizer["Text Tokenizer"] --> DataLoading
        AudioProcessor["Audio Processor"] --> DataLoading
        ModelClass["TTS Model Class"] --> ModelSetup
    end

    subgraph "CLI Interface"
        TrainTTS["train_tts.py"] --> Config
        TrainVocoder["train_vocoder.py"] --> Config
        TrainSpeakerEncoder["train_speaker_encoder.py"] --> Config
    end
```

Sources: [TTS/bin/train_tts.py:1-71](), [tests/data_tests/test_loader.py:1-23]()

### Core Classes and Components

```mermaid
classDiagram
    class TrainerArgs {
        +continue_path: str
        +restore_path: str
        +parse_args()
    }
    
    class TrainTTSArgs {
        +config_path: str
    }
    
    class Trainer {
        +model
        +config
        +train_samples
        +eval_samples
        +fit()
        +train_epoch()
        +eval_epoch()
        +save_checkpoint()
    }
    
    class TTSDataset {
        +outputs_per_step
        +tokenizer
        +ap
        +samples
        +collate_fn()
        +preprocess_samples()
    }
    
    class BaseTTS {
        +forward()
        +train_step()
        +eval_step()
        +load_checkpoint()
    }
    
    TrainTTSArgs --|> TrainerArgs
    Trainer --> BaseTTS: trains
    Trainer --> TTSDataset: uses
    TTSDataset --> AudioProcessor: uses
    TTSDataset --> TTSTokenizer: uses
```

Sources: [TTS/bin/train_tts.py:4-14](), [tests/data_tests/test_loader.py:57-95]()

## Configuration System

The training process begins with loading configuration files that define model architecture, dataset parameters, and training settings.

### Configuration Loading

The training system loads configurations from JSON files using the `load_config` function. Configurations can be:

1. Loaded from a specified path (`--config_path`)
2. Continued from a previous experiment (`--continue_path`)
3. Overridden with command-line arguments

```mermaid
flowchart TD
    Start["Start Training"] --> CheckConfig{"Config Source?"}
    CheckConfig -->|"--config_path"| LoadFile["Load from file"]
    CheckConfig -->|"--continue_path"| LoadPrev["Load from previous experiment"]
    CheckConfig -->|"CLI args only"| CreateNew["Create new config"]
    
    LoadFile --> ParseOverrides["Parse command-line overrides"]
    LoadPrev --> ParseOverrides
    CreateNew --> Register["Register model config"]
    
    ParseOverrides --> ConfigObj["Final Config Object"]
    Register --> ConfigObj
    
    ConfigObj --> SetupData["Load & setup data"]
    ConfigObj --> SetupModel["Setup model"]
```

Sources: [TTS/bin/train_tts.py:26-45]()

## Dataset Preparation

The training system uses the `TTSDataset` class to load, process, and batch data for training and evaluation.

### Data Loading Process

```mermaid
flowchart LR
    Config["Dataset Config"] --> LoadSamples["load_tts_samples()"]
    LoadSamples --> TrainSamples["Training Samples"]
    LoadSamples --> EvalSamples["Evaluation Samples"]
    
    TrainSamples --> Dataset["TTSDataset"]
    EvalSamples --> Dataset
    
    subgraph "TTSDataset Processing"
        TextProc["Text Processing"]
        AudioProc["Audio Processing"]
        Cache["Phoneme Cache"]
        Batch["Batch Creation"]
    end
    
    Dataset --> TextProc
    Dataset --> AudioProc
    TextProc --> Cache
    TextProc --> Batch
    AudioProc --> Batch
    
    Batch --> DataLoader["DataLoader"]
    DataLoader --> Training["Training Loop"]
```

Sources: [TTS/bin/train_tts.py:46-52](), [tests/data_tests/test_loader.py:62-94]()

Key dataset processing steps include:

1. **Sample Loading**: The `load_tts_samples` function loads data from the configured datasets and optionally splits them into training and evaluation sets
2. **Text Processing**: Tokenization of input text (characters or phonemes)
3. **Audio Processing**: Processing of audio files into mel spectrograms and other features
4. **Batch Creation**: Creating batches with appropriate padding and sequence masks

## Training Workflow

The training workflow coordinates the model setup, data loading, and training loop.

### Training Process

```mermaid
sequenceDiagram
    participant CLI as "CLI (train_tts.py)"
    participant Config as "Configuration"
    participant DataLoader as "Data Loading"
    participant Model as "Model Setup"
    participant Trainer as "Trainer"
    
    CLI->>Config: Load config
    Config-->>CLI: Config object
    
    CLI->>DataLoader: load_tts_samples()
    DataLoader-->>CLI: train_samples, eval_samples
    
    CLI->>Model: setup_model()
    Model-->>CLI: initialized model
    
    CLI->>Trainer: Initialize(model, config, samples)
    Trainer->>Trainer: fit()
    
    loop For each epoch
        Trainer->>Trainer: train_epoch()
        Trainer->>Trainer: eval_epoch()
        Trainer->>Trainer: save_checkpoint()
    end
    
    Trainer-->>CLI: Training complete
```

Sources: [TTS/bin/train_tts.py:54-67]()

## Training Command-Line Interface

The training system provides several command-line scripts for different training scenarios.

### Main Training Scripts

1. **`train_tts.py`**: Main script for training TTS models
   - Loads configuration and sets up the model
   - Prepares datasets and initializes the trainer
   - Starts the training process

2. **`extract_tts_spectrograms.py`**: Extracts mel spectrograms using teacher forcing
   - Used to generate mel spectrograms for vocoder training
   - Applies ground truth alignment for high-quality spectrogram extraction

3. **`compute_attention_masks.py`**: Extracts attention alignment maps from trained models
   - Useful for training duration predictors or other alignment-based components

Sources: [TTS/bin/train_tts.py:16-71](), [TTS/bin/extract_tts_spectrograms.py:1-287](), [TTS/bin/compute_attention_masks.py:1-166]()

### Training Script Usage

To train a TTS model:

```bash
python TTS/bin/train_tts.py --config_path path/to/config.json
```

To continue from a previous training run:

```bash
python TTS/bin/train_tts.py --continue_path path/to/previous/experiment
```

## Training Data Processing

The training system includes sophisticated data processing pipelines for both text and audio.

### Audio Processing Pipeline

```mermaid
flowchart TD
    WavFiles["WAV Files"] --> LoadAudio["Load Audio"]
    LoadAudio --> Normalization["Audio Normalization"]
    Normalization --> MelSpec["Mel-Spectrogram Extraction"]
    MelSpec --> LinearSpec["Linear Spectrogram (Optional)"]
    MelSpec --> Padding["Padding & Masking"]
    LinearSpec --> Padding
    Padding --> BatchCreation["Batch Creation"]
```

Sources: [tests/data_tests/test_loader.py:123-140](), [notebooks/ExtractTTSpectrogram.ipynb:90-128]()

### Text Processing Pipeline

```mermaid
flowchart TD
    TextInput["Text Input"] --> TextCleaning["Text Cleaning"]
    TextCleaning --> Tokenization["Tokenization"]
    Tokenization -->|"If phonemes enabled"| Phonemization["Phonemization"]
    Phonemization --> PhonemeCache["Phoneme Cache"]
    Tokenization -->|"Otherwise"| CharTokens["Character Tokens"]
    PhonemeCache --> TokenIDs["Token IDs"]
    CharTokens --> TokenIDs
    TokenIDs --> Padding["Padding & Masking"]
```

Sources: [tests/data_tests/test_loader.py:66-79]()

## Advanced Training Features

The training system includes several advanced features for specialized training scenarios.

### Teacher Forcing for Spectrogram Extraction

The system provides functionality to extract high-quality mel spectrograms from trained models using teacher forcing. This is particularly useful for training vocoders.

```mermaid
flowchart TD
    TrainedModel["Trained TTS Model"] --> LoadCheckpoint["Load Model Checkpoint"]
    LoadCheckpoint --> TeacherForcing["Teacher Forcing Inference"]
    
    Dataset["Dataset"] --> AudioProcessor["Audio Processor"]
    AudioProcessor --> ActualMel["Original Mel Specs"]
    
    TeacherForcing --> PredictedMel["TTS-Generated Mel Specs"]
    
    PredictedMel --> SaveMel["Save Mel Spectrograms"]
    ActualMel --> Comparison["Quality Verification"]
    PredictedMel --> Comparison
    
    SaveMel --> VocoderTraining["Vocoder Training"]
```

Sources: [TTS/bin/extract_tts_spectrograms.py:162-218](), [notebooks/ExtractTTSpectrogram.ipynb:150-224]()

### Attention Mask Computation

For models like Tacotron that use attention mechanisms, the system can extract attention alignments. These are useful for training alignment-based models like AlignTTS or models with duration predictors.

```mermaid
flowchart TD
    InputText["Input Text"] --> EncoderModel["Encoder"]
    EncoderModel --> AttentionMechanism["Attention Mechanism"]
    
    MelGT["Ground Truth Mel"] --> AttentionMechanism
    AttentionMechanism --> Alignments["Attention Alignments"]
    
    Alignments --> SaveAlignments["Save Alignment Masks"]
    SaveAlignments --> DurationTraining["Duration Predictor Training"]
```

Sources: [TTS/bin/compute_attention_masks.py:109-165]()

## Training Monitoring and Evaluation

The training system includes mechanisms for monitoring progress and evaluating model quality.

### Evaluation Process

During training, the system periodically evaluates the model on a held-out validation set. Key metrics include:

1. **Loss values**: Reconstruction loss for spectrograms
2. **Alignment quality**: For attention-based models
3. **Duration accuracy**: For duration-based models

The evaluation results are logged for visualization with tools like TensorBoard.

Sources: [TTS/bin/train_tts.py:57-65](), [notebooks/ExtractTTSpectrogram.ipynb:263-330]()

## Conclusion

The Coqui TTS Training System provides a comprehensive framework for training various types of text-to-speech models. Its modular design allows for flexibility in model architecture, dataset configuration, and training parameters. The system includes specialized tools for data preparation, model evaluation, and advanced training scenarios like teacher forcing and attention mask extraction.

---

# Page: Training TTS Models

# Training TTS Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/bin/compute_attention_masks.py](TTS/bin/compute_attention_masks.py)
- [TTS/bin/extract_tts_spectrograms.py](TTS/bin/extract_tts_spectrograms.py)
- [TTS/bin/train_tts.py](TTS/bin/train_tts.py)
- [TTS/tts/utils/managers.py](TTS/tts/utils/managers.py)
- [notebooks/ExtractTTSpectrogram.ipynb](notebooks/ExtractTTSpectrogram.ipynb)
- [tests/data_tests/test_loader.py](tests/data_tests/test_loader.py)
- [tests/tts_tests/test_speedy_speech_train.py](tests/tts_tests/test_speedy_speech_train.py)
- [tests/tts_tests/test_tacotron2_d-vectors_train.py](tests/tts_tests/test_tacotron2_d-vectors_train.py)
- [tests/tts_tests/test_tacotron2_speaker_emb_train.py](tests/tts_tests/test_tacotron2_speaker_emb_train.py)
- [tests/tts_tests/test_tacotron2_train.py](tests/tts_tests/test_tacotron2_train.py)
- [tests/tts_tests/test_tacotron_train.py](tests/tts_tests/test_tacotron_train.py)
- [tests/tts_tests/test_vits_d-vectors_train.py](tests/tts_tests/test_vits_d-vectors_train.py)
- [tests/tts_tests/test_vits_multilingual_speaker_emb_train.py](tests/tts_tests/test_vits_multilingual_speaker_emb_train.py)
- [tests/tts_tests/test_vits_speaker_emb_train.py](tests/tts_tests/test_vits_speaker_emb_train.py)
- [tests/tts_tests/test_vits_train.py](tests/tts_tests/test_vits_train.py)
- [tests/vocoder_tests/test_melgan_train.py](tests/vocoder_tests/test_melgan_train.py)

</details>



This guide provides a comprehensive overview of how to train text-to-speech (TTS) models using the Coqui TTS framework. We'll cover the entire process from configuration setup to training, evaluation, and post-training steps. For information about training vocoder models, see [Training Vocoders](#5.2).

## Training Process Overview

Training a TTS model in Coqui TTS follows a structured process:

1. Configure model and training parameters
2. Load and preprocess the dataset
3. Initialize the model
4. Train the model with the Trainer
5. Evaluate and validate during training
6. Generate spectrograms (for vocoder training)

The following diagram illustrates the overall training workflow:

```mermaid
flowchart TD
    config["Configuration File"] --> load_config["load_config()"]
    args["Command Line Arguments"] --> train_args["TrainTTSArgs"]
    load_config --> merge["Merge Config & Args"]
    train_args --> merge
    merge --> load_samples["load_tts_samples()"]
    load_samples --> train_samples["train_samples"]
    load_samples --> eval_samples["eval_samples"]
    train_samples -- "Model Init" --> setup_model["setup_model()"]
    setup_model --> model["TTS Model\n(Tacotron, VITS, etc.)"]
    model --> trainer["Trainer"]
    train_samples --> trainer
    eval_samples --> trainer
    trainer --> fit["trainer.fit()"]
    fit --> checkpoints["Model Checkpoints"]
```

Sources: [TTS/bin/train_tts.py:16-67]()

## Configuration Setup

Every TTS model training requires a configuration that defines the model architecture, training parameters, and dataset settings. Each model type has its own configuration class (e.g., `Tacotron2Config`, `VitsConfig`).

### Basic Configuration

Here's how to create a basic configuration for training:

```python
from TTS.tts.configs.tacotron2_config import Tacotron2Config

config = Tacotron2Config(
    # Model parameters
    r=5,  # Reduction factor
    
    # Training parameters
    batch_size=32,
    eval_batch_size=16,
    num_loader_workers=4,
    epochs=1000,
    
    # Text processing
    text_cleaner="english_cleaners",
    use_phonemes=True,
    phoneme_language="en-us",
    
    # Evaluation
    run_eval=True,
    test_delay_epochs=5,
    test_sentences=["This is a test sentence."],
)

# Save configuration to JSON
config.save_json("config.json")
```

Sources: [tests/tts_tests/test_tacotron2_train.py:14-36](), [tests/tts_tests/test_vits_train.py:15-35]()

### Dataset Configuration

Dataset configuration specifies how the training data should be loaded and processed:

```python
from TTS.tts.configs.shared_configs import BaseDatasetConfig

# Single dataset
dataset_config = BaseDatasetConfig(
    formatter="ljspeech",     # Dataset formatter
    meta_file_train="metadata.csv",  # Training metadata
    meta_file_val="metadata.csv",    # Validation metadata
    path="path/to/dataset",          # Dataset path
    language="en"                    # Language code
)

config.datasets = [dataset_config]
```

For multi-language training, multiple datasets can be specified:

```python
dataset_config_en = BaseDatasetConfig(
    formatter="ljspeech", 
    meta_file_train="metadata.csv",
    path="path/to/english_dataset",
    language="en"
)

dataset_config_fr = BaseDatasetConfig(
    formatter="ljspeech", 
    meta_file_train="metadata.csv",
    path="path/to/french_dataset",
    language="fr"
)

config.datasets = [dataset_config_en, dataset_config_fr]
```

Sources: [tests/data_tests/test_loader.py:25-45](), [tests/tts_tests/test_vits_multilingual_speaker_emb_train.py:16-30]()

## Running Training

Once you've set up your configuration, you can start training using the `train_tts.py` script:

```bash
python TTS/bin/train_tts.py --config_path config.json
```

You can override configuration parameters with command-line arguments:

```bash
python TTS/bin/train_tts.py --config_path config.json \
    --coqpit.output_path ./output \
    --coqpit.batch_size 64
```

To continue training from a checkpoint:

```bash
python TTS/bin/train_tts.py --continue_path ./output/previous_run
```

Sources: [TTS/bin/train_tts.py:16-67](), [tests/tts_tests/test_tacotron2_train.py:38-48](), [tests/tts_tests/test_tacotron2_train.py:70-71]()

## Dataset Handling

The training system loads and processes data through a pipeline of components:

```mermaid
flowchart LR
    meta["Dataset Metadata Files"] --> load_samples["load_tts_samples()"]
    load_samples --> dataset["TTSDataset"]
    dataset --> dataloader["DataLoader"]
    dataloader --> batch["Batch Data"]
    batch --> tokenizer["TTSTokenizer"]
    tokenizer --> model["TTS Model"]
    
    subgraph AudioProcessing
        audio["Audio Files"] --> ap["AudioProcessor"]
        ap --> melspec["Mel Spectrograms"]
    end
    
    audio --> dataset
    melspec --> batch
```

The data flow starts with loading metadata files, creating a `TTSDataset` instance, and using a `DataLoader` to batch the data for training. The `AudioProcessor` handles all audio-related preprocessing.

Sources: [tests/data_tests/test_loader.py:62-94](), [TTS/bin/train_tts.py:46-52]()

## Model Initialization

Models are initialized based on the configuration using the `setup_model()` function. The model hierarchy in Coqui TTS is structured as follows:

```mermaid
classDiagram
    BaseTTS <|-- BaseTacotron
    BaseTTS <|-- GlowTTS
    BaseTTS <|-- VITS
    BaseTTS <|-- SpeedySpeech
    BaseTTS <|-- AlignTTS
    BaseTacotron <|-- Tacotron
    BaseTacotron <|-- Tacotron2
    
    class BaseTTS {
        +forward()
        +inference()
        +train_step()
        +eval_step()
        +load_checkpoint()
    }
    
    class BaseTacotron {
        +encoder
        +decoder
        +postnet
    }
    
    class VITS {
        +text_encoder
        +posterior_encoder
        +flow
        +decoder
    }
    
    class GlowTTS {
        +encoder
        +decoder
        +duration_predictor
    }
```

The `setup_model()` function creates the appropriate model class and initializes it with the parameters specified in your configuration.

Sources: [TTS/bin/train_tts.py:55](), [tests/tts_tests/test_tacotron2_train.py:14-36](), [tests/tts_tests/test_vits_train.py:15-35]()

## Training Loop

The training process is managed by the `Trainer` class. Here's what happens during training:

```mermaid
sequenceDiagram
    participant T as Trainer
    participant D as DataLoader
    participant M as Model
    participant O as Optimizer
    
    loop For each epoch
        T->>T: Start epoch
        loop For each batch
            T->>D: Get next batch
            D->>T: Return batch data
            T->>M: Forward pass (train_step)
            M->>T: Return outputs and losses
            T->>O: Backward pass and optimizer update
        end
        
        alt If evaluation epoch
            T->>M: Run evaluation
            T->>T: Log results
        end
        
        alt If checkpoint epoch
            T->>T: Save checkpoint
        end
    end
```

The `Trainer` handles all aspects of training including:
- Batch processing
- Loss calculation
- Gradient backpropagation
- Model evaluation
- Checkpoint saving
- Logging metrics

Sources: [TTS/bin/train_tts.py:57-67]()

## Advanced Training Scenarios

### Multi-Speaker Models

Coqui TTS supports two methods for multi-speaker training:

1. **Speaker Embeddings**: Learn speaker representations during training

```python
# Enable speaker embeddings
config.model_args.use_speaker_embedding = True
config.model_args.use_d_vector_file = False
config.model_args.d_vector_dim = 256
```

2. **D-Vectors**: Use pre-computed speaker embeddings from a speaker encoder

```python
# Enable d-vector usage
config.model_args.use_d_vector_file = True
config.model_args.d_vector_file = "speakers.json"
config.model_args.d_vector_dim = 256
```

Sources: [tests/tts_tests/test_vits_speaker_emb_train.py:38-42](), [tests/tts_tests/test_vits_d-vectors_train.py:35-37](), [tests/tts_tests/test_tacotron2_d-vectors_train.py:29-36]()

### Multilingual Models

For multilingual models, language embeddings must be enabled:

```python
# Enable language embeddings
config.model_args.use_language_embedding = True
config.use_language_embedding = True

# Configure test sentences for different languages
config.test_sentences = [
    ["This is an English sentence.", "speaker_id", None, "en"],
    ["Ceci est une phrase française.", "speaker_id", None, "fr"]
]
```

Sources: [tests/tts_tests/test_vits_multilingual_speaker_emb_train.py:57-59](), [tests/tts_tests/test_vits_multilingual_speaker_emb_train.py:46-51]()

### Using Attention Masks

Some models benefit from using attention masks during training:

```python
# In dataset config
dataset_config.meta_file_attn_mask = "metadata_attn_mask.txt"
```

To generate these attention masks, use the `compute_attention_masks.py` script:

```bash
python TTS/bin/compute_attention_masks.py \
    --model_path model.pth \
    --config_path config.json \
    --dataset_metafile metadata.csv \
    --data_path path/to/dataset
```

Sources: [TTS/bin/compute_attention_masks.py:20-165](), [tests/tts_tests/test_speedy_speech_train.py:45]()

## Evaluation and Testing

During training, the model is periodically evaluated using:

1. **Validation dataset**: To calculate validation loss
2. **Test sentences**: To generate speech samples

Test sentences are specified in the configuration:

```python
# Simple test sentences
config.test_sentences = [
    "This is a test sentence.",
    "Another test sentence."
]

# For multi-speaker models
config.test_sentences = [
    ["This is a test sentence.", "speaker1"],
    ["Another test sentence.", "speaker2"]
]

# For multilingual models
config.test_sentences = [
    ["This is a test sentence.", "speaker1", None, "en"],
    ["C'est une phrase de test.", "speaker1", None, "fr"]
]
```

The `test_delay_epochs` parameter controls when evaluation starts, and `eval_step` controls how frequently evaluation runs.

Sources: [tests/tts_tests/test_vits_train.py:29-31](), [tests/tts_tests/test_vits_multilingual_speaker_emb_train.py:46-51]()

## Post-Training: Spectrogram Extraction

After training a TTS model, you might want to extract spectrograms for training a vocoder. The `extract_tts_spectrograms.py` script facilitates this:

```mermaid
flowchart TD
    config["TTS Model Config"] --> load_config["load_config()"]
    checkpoint["TTS Model Checkpoint"] --> load_model["Load Model"]
    metadata["Dataset Metadata"] --> load_data["Load Dataset"]
    
    load_config --> ap["AudioProcessor"]
    load_model --> model["TTS Model"]
    load_data --> dataset["TTSDataset"]
    
    ap --> dataset
    dataset --> dataloader["DataLoader"]
    
    dataloader --> extract["extract_spectrograms()"]
    model --> extract
    ap --> extract
    
    extract --> mel_specs["Mel Spectrograms (.npy)"]
    extract --> audio_files["Audio Files (Optional)"]
    extract --> metadata_output["Metadata File"]
    
    mel_specs --> vocoder_training["Vocoder Training"]
```

To extract spectrograms:

```bash
python TTS/bin/extract_tts_spectrograms.py \
    --config_path path/to/config.json \
    --checkpoint_path path/to/model.pth \
    --output_path path/to/output \
    --save_audio True
```

This creates:
- Mel-spectrograms in `output/mel/`
- A metadata file linking original audio to extracted spectrograms

Sources: [TTS/bin/extract_tts_spectrograms.py:162-221](), [notebooks/ExtractTTSpectrogram.ipynb:1-357]()

## Troubleshooting Common Issues

### Out of Memory Errors

If you encounter GPU memory issues:
- Reduce `batch_size` and `eval_batch_size`
- Reduce `max_audio_len` to trim longer utterances
- Reduce model size through configuration parameters

### Slow Training

To speed up training:
- Increase `num_loader_workers` (if CPU allows)
- Use `batch_group_size` for more efficient batching
- Enable mixed precision training if your hardware supports it

### Poor Convergence

If the model isn't learning well:
- Check your learning rate and consider a learning rate scheduler
- Verify data preprocessing (normalization, cleaning)
- For attention-based models, consider using guided attention

## Conclusion

This guide covered the process of training TTS models with the Coqui TTS framework. For specific model architectures, see:
- [VITS Model](#4.1)
- [XTTS Model](#4.2)
- [Tacotron Models](#4.3)
- [GlowTTS and AlignTTS](#4.4)

For training vocoders to convert the generated spectrograms to audio, see [Training Vocoders](#5.2).

---

# Page: Training Vocoders

# Training Vocoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/vocoder/datasets/gan_dataset.py](TTS/vocoder/datasets/gan_dataset.py)
- [TTS/vocoder/layers/hifigan.py](TTS/vocoder/layers/hifigan.py)
- [TTS/vocoder/layers/losses.py](TTS/vocoder/layers/losses.py)
- [TTS/vocoder/models/hifigan_discriminator.py](TTS/vocoder/models/hifigan_discriminator.py)
- [TTS/vocoder/models/hifigan_generator.py](TTS/vocoder/models/hifigan_generator.py)
- [TTS/vocoder/models/melgan_discriminator.py](TTS/vocoder/models/melgan_discriminator.py)
- [TTS/vocoder/models/melgan_multiscale_discriminator.py](TTS/vocoder/models/melgan_multiscale_discriminator.py)
- [tests/vocoder_tests/test_melgan_train.py](tests/vocoder_tests/test_melgan_train.py)

</details>



This document provides a comprehensive guide on training vocoder models within the Coqui TTS framework. Vocoders are responsible for converting acoustic features (typically mel spectrograms) into raw audio waveforms, forming a critical component in the TTS pipeline. For information about training the main TTS models that produce mel spectrograms, see [Training TTS Models](#5.1).

## What are Vocoders?

Vocoders in the TTS pipeline are neural networks that convert intermediate acoustic representations (typically mel spectrograms) into time-domain waveforms. While acoustic models predict what to say (the content and prosody encoded in spectrograms), vocoders determine how it should sound (the actual audio waveform).

```mermaid
flowchart LR
    Text["Text Input"] --> AcousticModel["Acoustic Model"]
    AcousticModel --> MelSpec["Mel Spectrogram"]
    MelSpec --> Vocoder["Vocoder"]
    Vocoder --> Audio["Audio Waveform"]
```

Sources: 
- [TTS/vocoder/models/hifigan_generator.py]()
- [TTS/vocoder/models/hifigan_discriminator.py]()

## Supported Vocoder Architectures

Coqui TTS supports several state-of-the-art vocoder architectures:

| Vocoder | Type | Characteristics |
|---------|------|-----------------|
| HiFi-GAN | GAN-based | High quality, fast inference, multi-period and multi-scale discriminators |
| MelGAN | GAN-based | Lightweight, good balance of quality and speed |
| Multiband-MelGAN | GAN-based | Generates subbands separately for improved quality |
| WaveRNN | Autoregressive | High quality, slower inference, mixture of logistics or Gaussian outputs |

Sources:
- [TTS/vocoder/models/hifigan_generator.py]()
- [TTS/vocoder/models/melgan_generator.py]()
- [TTS/vocoder/models/melgan_discriminator.py]()
- [TTS/vocoder/models/melgan_multiscale_discriminator.py]()

## Vocoder Training Pipeline

The training pipeline for vocoders follows these key steps:

```mermaid
flowchart TD
    subgraph "Data Preparation"
        AudioFiles["Audio Files"] --> AudioProcessor["Audio Processor"]
        AudioProcessor --> MelSpecs["Mel Spectrograms"]
        AudioProcessor --> Waveforms["Waveforms"]
    end
    
    subgraph "Model Components"
        Generator["Generator Network"]
        Discriminator["Discriminator Network"]
        LossFunctions["Loss Functions"]
    end
    
    subgraph "Training Loop"
        MelSpecs --> Generator
        Generator --> SyntheticAudio["Synthetic Audio"]
        SyntheticAudio --> Discriminator
        Waveforms --> Discriminator
        
        Discriminator --> DScores["Discriminator Scores"]
        DScores --> DLoss["Discriminator Loss"]
        DLoss --> DUpdate["Discriminator Update"]
        
        DScores --> GLoss["Generator Loss"]
        SyntheticAudio --> SpectralLoss["Spectral Loss"]
        Waveforms --> SpectralLoss
        SpectralLoss --> GLoss
        GLoss --> GUpdate["Generator Update"]
    end
    
    subgraph "Evaluation"
        GUpdate --> Checkpoint["Model Checkpoint"]
        DUpdate --> Checkpoint
        Checkpoint --> Evaluation["Evaluation"]
    end
```

Sources:
- [tests/vocoder_tests/test_melgan_train.py]()
- [TTS/vocoder/datasets/gan_dataset.py]()
- [TTS/vocoder/layers/losses.py]()

## Dataset Preparation

Training a vocoder requires a dataset of audio files from which mel spectrograms and corresponding waveforms are extracted. The `GANDataset` class handles this process:

```mermaid
classDiagram
    class GANDataset {
        +ap: AudioProcessor
        +item_list: List
        +seq_len: int
        +hop_len: int
        +pad_short: bool
        +return_segments: bool
        +use_noise_augment: bool
        +__getitem__(idx) Tuple
        +load_item(idx) Tuple
        +_pad_short_samples(audio, mel) Tuple
    }
    
    GANDataset --> AudioProcessor: uses
    AudioProcessor --> Waveform: processes
    AudioProcessor --> MelSpectrogram: generates
```

The dataset loads audio files, computes mel spectrograms on-the-fly, and returns random segments of audio and their corresponding spectrograms during training.

Sources:
- [TTS/vocoder/datasets/gan_dataset.py:11-152]()

## GAN-Based Vocoder Architecture

Most modern vocoders in Coqui TTS use a GAN (Generative Adversarial Network) framework. Let's look at the HiFi-GAN architecture as an example:

```mermaid
flowchart TD
    subgraph "HiFi-GAN Generator"
        MelSpec["Mel Spectrogram"] --> ConvPre["Conv Pre\n7x1 Conv"]
        ConvPre --> Upsampling["Upsampling Layers\nTransposed Convolutions"]
        Upsampling --> MRF["Multi-Receptive Field Fusion"]
        MRF --> ConvPost["Conv Post\n7x1 Conv"]
        ConvPost --> Tanh["Tanh"]
        Tanh --> Waveform["Output Waveform"]
    end
    
    subgraph "HiFi-GAN Discriminator"
        Audio["Input Audio"] --> MPD["Multi-Period Discriminator"]
        Audio --> MSD["Multi-Scale Discriminator"]
        
        MPD --> Scores1["Scores"]
        MSD --> Scores2["Scores"]
        MPD --> Features1["Features"]
        MSD --> Features2["Features"]
    end
```

### Generator Architecture
The HiFi-GAN generator converts mel spectrograms to waveforms through:
1. Initial convolutional layer
2. Upsampling layers using transposed convolutions
3. Multi-Receptive Field Fusion (MRF) blocks
4. Final convolutional layer with tanh activation

### Discriminator Architecture
HiFi-GAN uses two discriminator types:
1. **Multi-Period Discriminator (MPD)**: Analyzes the signal at different periods (2, 3, 5, 7, 11)
2. **Multi-Scale Discriminator (MSD)**: Analyzes the signal at different resolutions

Sources:
- [TTS/vocoder/models/hifigan_generator.py:162-302]()
- [TTS/vocoder/models/hifigan_discriminator.py:9-217]()
- [TTS/vocoder/layers/hifigan.py:6-56]()

## Loss Functions

Vocoder training typically involves multiple loss components:

### Spectral Losses
- **STFT Loss**: Compares the spectrograms of generated and real audio
- **Multi-Scale STFT Loss**: STFT loss applied at multiple resolutions
- **L1 Spectrogram Loss**: Direct L1 distance between spectrograms

### Adversarial Losses
- **MSE Loss**: Mean squared error between discriminator outputs and targets
- **Hinge Loss**: Alternative to MSE with potentially better stability
- **Feature Matching Loss**: Matches intermediate features from discriminator layers

```mermaid
flowchart TD
    subgraph "Generator Loss Components"
        STFTLoss["STFT Loss"] --> GenLoss["Total Generator Loss"]
        SubbandSTFTLoss["Subband STFT Loss"] --> GenLoss
        MSEGANLoss["MSE GAN Loss"] --> GenLoss
        HingeGANLoss["Hinge GAN Loss"] --> GenLoss
        FeatureMatchLoss["Feature Match Loss"] --> GenLoss
        L1SpecLoss["L1 Spectrogram Loss"] --> GenLoss
    end
    
    subgraph "Discriminator Loss Components"
        MSEDLoss["MSE Discriminator Loss"] --> DiscLoss["Total Discriminator Loss"]
        HingeDLoss["Hinge Discriminator Loss"] --> DiscLoss
    end
```

Sources:
- [TTS/vocoder/layers/losses.py:15-369]()

## Training Configuration

Setting up a vocoder training requires configuring several components:

### Basic Configuration
```python
config = VocoderConfig(
    batch_size=32,
    eval_batch_size=16,
    num_loader_workers=4,
    run_eval=True,
    epochs=1000,
    seq_len=8192,
    data_path="dataset_directory",
    output_path="output_directory"
)
```

### Audio Parameters
```python
config.audio = {
    "sample_rate": 22050,
    "n_fft": 1024,
    "hop_length": 256,
    "win_length": 1024,
    "mel_fmin": 0,
    "mel_fmax": 8000,
    "num_mels": 80
}
```

### Model-Specific Parameters
For HiFi-GAN:
```python
config.model_params = {
    "upsample_factors": [8, 8, 2, 2],
    "upsample_kernel_sizes": [16, 16, 4, 4],
    "upsample_initial_channel": 512,
    "resblock_kernel_sizes": [3, 7, 11],
    "resblock_dilation_sizes": [[1, 3, 5], [1, 3, 5], [1, 3, 5]]
}
```

### Loss Configuration
```python
config.use_stft_loss = True
config.use_subband_stft_loss = False
config.use_mse_gan_loss = True
config.use_hinge_gan_loss = False
config.use_feat_match_loss = True
config.stft_loss_weight = 0.5
config.mse_G_loss_weight = 2.5
config.feat_match_loss_weight = 10.0
```

Sources:
- [tests/vocoder_tests/test_melgan_train.py:11-29]()

## Training Process

### Starting a Training Run

To train a vocoder model, use the `train_vocoder.py` script:

```bash
python TTS/bin/train_vocoder.py --config_path path/to/config.json
```

### Continuing from a Checkpoint

To resume training from a checkpoint:

```bash
python TTS/bin/train_vocoder.py --continue_path path/to/checkpoint
```

Sources:
- [tests/vocoder_tests/test_melgan_train.py:31-42]()

## Training Loop Details

During each training iteration:

1. **Generator Forward Pass**: 
   - Mel spectrograms are fed into the generator
   - Generator produces synthetic audio waveforms

2. **Discriminator Forward Pass**:
   - Both real and synthetic audio are fed to the discriminator
   - Discriminator outputs scores and features for both

3. **Loss Calculation**:
   - Discriminator loss: How well it distinguishes real from synthetic
   - Generator loss: Combination of adversarial and spectral losses

4. **Optimization**:
   - Discriminator and generator parameters are updated separately

Sources:
- [TTS/vocoder/layers/losses.py:218-351]()

## Monitoring and Evaluation

During training, various metrics are logged:

- Generator and discriminator loss values
- Individual loss components (STFT, adversarial, etc.)
- Audio samples for subjective evaluation

These metrics help assess the convergence and quality of the model.

## Best Practices

1. **Data Quality**: Use high-quality audio recordings with minimal noise
2. **Sequence Length**: For GAN-based vocoders, longer sequence lengths (e.g., 8192 samples) generally improve quality
3. **Batch Size**: Use the largest batch size your GPU memory allows
4. **Loss Weights**: Experiment with different weights for loss components
5. **Augmentation**: Consider using noise augmentation for improved robustness
6. **Evaluation**: Regularly listen to generated samples to catch issues early

## Troubleshooting Common Issues

1. **Mode Collapse**: If the generator produces similar outputs regardless of input, try:
   - Adjusting discriminator/generator learning rates
   - Using different loss functions or weights
   - Adding more regularization

2. **Training Instability**:
   - Reduce learning rates
   - Try gradient clipping
   - Consider using hinge loss instead of MSE

3. **Poor Audio Quality**:
   - Ensure your mel spectrogram parameters match those used during inference
   - Check for clipping in your training data
   - Verify STFT loss parameters are appropriate for your sample rate

## Conclusion

Training a high-quality vocoder is a critical step in building a complete TTS system. By understanding the architecture, loss functions, and training process, you can customize and optimize vocoder training for your specific use case. The modular approach in Coqui TTS allows for easy experimentation with different vocoder architectures while maintaining compatibility with the acoustic models.

---

# Page: Speaker Encoder Training

# Speaker Encoder Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/bin/compute_embeddings.py](TTS/bin/compute_embeddings.py)
- [TTS/bin/find_unique_chars.py](TTS/bin/find_unique_chars.py)
- [TTS/bin/train_encoder.py](TTS/bin/train_encoder.py)
- [TTS/bin/train_vocoder.py](TTS/bin/train_vocoder.py)
- [TTS/model.py](TTS/model.py)
- [notebooks/dataset_analysis/AnalyzeDataset.ipynb](notebooks/dataset_analysis/AnalyzeDataset.ipynb)
- [notebooks/dataset_analysis/PhonemeCoverage.ipynb](notebooks/dataset_analysis/PhonemeCoverage.ipynb)
- [tests/data_tests/test_dataset_formatters.py](tests/data_tests/test_dataset_formatters.py)

</details>



## Purpose and Overview

This page describes the speaker encoder training system in Coqui TTS. Speaker encoders extract speaker identity characteristics from audio samples and create speaker embeddings (d-vectors) that capture a speaker's unique voice properties. These embeddings enable voice cloning and multi-speaker text-to-speech capabilities.

For information about using pre-trained speaker encoders in inference, see the [Inference](#6) page.

```mermaid
flowchart TD
    subgraph "Speaker Encoder System"
        AudioFile["Audio Files"] --> Training["Training Process"]
        Training --> EncoderModel["Speaker Encoder Model"]
        EncoderModel --> EmbeddingGen["Embedding Generation"]
        EmbeddingGen --> SpeakerEmbeddings["Speaker Embeddings/d-vectors"]
        SpeakerEmbeddings --> TTSModels["TTS Models (for voice cloning)"]
    end
```

Sources: [TTS/bin/train_encoder.py:1-333](), [TTS/bin/compute_embeddings.py:1-198]()

## Speaker Encoder Architecture

The speaker encoder system is designed to create vector representations (embeddings) of speaker voices that can be used for voice cloning and speaker adaptation in TTS models. The architecture varies based on the specific model configuration but generally follows these principles:

1. Audio input is processed into features like mel-spectrograms
2. Features are passed through a neural network that extracts speaker characteristics
3. The network outputs a fixed-dimension embedding vector that represents the speaker's voice

The speaker encoder is trained using a specialized loss function that encourages embeddings from the same speaker to be similar while pushing embeddings from different speakers apart.

```mermaid
flowchart LR
    subgraph "Speaker Encoder Architecture"
        AudioIn["Audio Input"] --> FeatureExtraction["Feature Extraction"]
        FeatureExtraction --> NeuralNetwork["Neural Network"]
        NeuralNetwork --> EmbeddingVector["Speaker Embedding"]
    end
    
    subgraph "Training Objective"
        SameSpkr["Same Speaker\nUtterances"] --> Similar["Similar Embeddings"]
        DiffSpkr["Different Speaker\nUtterances"] --> Distant["Distant Embeddings"]
    end
```

Sources: [TTS/bin/train_encoder.py:34-82](), [TTS/bin/train_encoder.py:105-123]()

## Training Process

### Dataset Preparation

The training process requires a dataset with multiple speakers, each with multiple utterances. The `EncoderDataset` class handles the data loading and preprocessing:

```mermaid
flowchart TD
    subgraph "Dataset Preparation"
        Config["Configuration"] --> DatasetLoader["EncoderDataset"]
        DatasetLoader --> ProcessAudio["Process Audio"]
        ProcessAudio --> ClassBatches["Create Speaker Batches"]
        ClassBatches --> Augmentation["Apply Augmentation"]
        Augmentation --> Model["To Model"]
    end
```

The dataset preparation involves:
1. Loading audio samples from metadata
2. Creating batches with samples from multiple speakers
3. Using the `PerfectBatchSampler` to create balanced batches with multiple utterances per speaker
4. Applying audio augmentation during training (optional)

Sources: [TTS/bin/train_encoder.py:34-82]()

### Training Loop

The training loop processes batches of speaker utterances to learn discriminative speaker embeddings:

```mermaid
flowchart TD
    subgraph "Training Loop"
        LoadBatch["Load Batch"] --> Organize["Organize by Speaker"]
        Organize --> ForwardPass["Model Forward Pass"]
        ForwardPass --> LossComputation["Loss Computation"]
        LossComputation --> Backprop["Backpropagation"]
        Backprop --> Update["Update Model"]
        Update --> Checkpoint["Save Checkpoint"]
    end
```

Key components:
- **Batch Organization**: Samples from the same speaker are grouped together
- **Loss Computation**: Specialized criterion that usually involves contrasting same-speaker and different-speaker embeddings
- **Visualization**: UMAP plots are generated during training to visualize embedding clustering
- **Evaluation**: Periodic evaluation on a separate validation set

Sources: [TTS/bin/train_encoder.py:126-264]()

## Using Trained Speaker Encoders

After training, the encoder model can be used to generate speaker embeddings for new audio files using the `compute_embeddings.py` script.

```mermaid
flowchart LR
    subgraph "Embedding Generation"
        LoadModel["Load Speaker Encoder"] --> LoadSamples["Load Audio Samples"]
        LoadSamples --> GenerateEmbeddings["Compute Embeddings"]
        GenerateEmbeddings --> SaveMapping["Save Speaker Mapping"]
    end
    
    subgraph "Embedding Applications"
        SaveMapping --> VoiceCloning["Voice Cloning"]
        SaveMapping --> MultiSpeakerTTS["Multi-Speaker TTS"]
        SaveMapping --> SpeakerAdaptation["Speaker Adaptation"]
    end
```

The embedding generation process:
1. Load a trained speaker encoder model
2. Process audio files to extract embeddings
3. Save the embeddings with speaker identity mapping
4. Use the embeddings for downstream TTS applications

Sources: [TTS/bin/compute_embeddings.py:15-99](), [TTS/bin/compute_embeddings.py:102-197]()

## Configuration Parameters

Training a speaker encoder requires specific configuration parameters:

| Parameter | Description |
|-----------|-------------|
| `num_classes_in_batch` | Number of different speakers in a training batch |
| `num_utter_per_class` | Number of utterances per speaker in a batch |
| `eval_num_classes_in_batch` | Number of speakers in an evaluation batch |
| `eval_num_utter_per_class` | Number of utterances per speaker in evaluation |
| `voice_len` | Voice segment length for training |
| `loss` | Loss function type (e.g., "softmaxproto") |
| `audio_augmentation` | Configuration for audio augmentation |
| `lr` | Learning rate |
| `grad_clip` | Gradient clipping threshold |
| `epochs` | Number of training epochs |

These parameters affect the training dynamics and the quality of the resulting embeddings.

Sources: [TTS/bin/train_encoder.py:35-46](), [TTS/bin/train_encoder.py:292-297]()

## Command Line Usage

The speaker encoder can be trained using the `train_encoder.py` script. After training, embeddings can be computed using the `compute_embeddings.py` script.

### Training Example

```
python TTS/bin/train_encoder.py --config_path config.json
```

### Computing Embeddings Example

```
python TTS/bin/compute_embeddings.py \
  --model_path speaker_encoder_model.pth \
  --config_path speaker_encoder_config.json \
  --config_dataset_path dataset_config.json \
  --output_path speakers.pth
```

Sources: [TTS/bin/train_encoder.py:317-332](), [TTS/bin/compute_embeddings.py:102-197]()

## Training Architecture in Detail

The training system uses a specialized batch processing approach designed to help the model learn to distinguish between different speakers:

```mermaid
flowchart TB
    subgraph "Speaker Encoder Training Architecture"
        Config["Configuration"] --> |"Load"| DataLoader["Data Loader"]
        DataLoader --> |"Batch Samples"| BatchSampler["PerfectBatchSampler"]
        BatchSampler --> |"Group by Speaker"| Model["Speaker Encoder Model"]
        Model --> |"Forward Pass"| Embeddings["Speaker Embeddings"]
        Embeddings --> |"Compare"| Loss["Criterion/Loss"]
        Loss --> |"Backpropagate"| Optimizer["Optimizer"]
        Optimizer --> |"Update"| Model
        
        subgraph "Batch Structure"
            direction TB
            Spk1["Speaker 1"] --> |"Contains"| Utt1["Utterances"]
            Spk2["Speaker 2"] --> |"Contains"| Utt2["Utterances"]
            Spk3["Speaker 3"] --> |"Contains"| Utt3["Utterances"]
        end
    end
```

The training architecture includes:
1. **PerfectBatchSampler**: Creates batches with balanced speaker representation
2. **Batch Reorganization**: Groups utterances by speaker for efficient contrast learning
3. **Loss Function**: Specialized criteria that optimize embedding space
4. **Visualization**: UMAP plots show how embeddings cluster by speaker

Sources: [TTS/bin/train_encoder.py:34-82](), [TTS/bin/train_encoder.py:126-264]()

## Evaluation Process

The speaker encoder is evaluated during training to monitor its performance:

```mermaid
flowchart LR
    subgraph "Evaluation Process"
        EvalData["Evaluation Dataset"] --> LoadBatch["Load Batch"]
        LoadBatch --> ModelInference["Model Inference"]
        ModelInference --> EmbeddingGeneration["Generate Embeddings"]
        EmbeddingGeneration --> LossComputation["Compute Loss"]
        LossComputation --> VisualizeClusters["Visualize Clusters"]
        VisualizeClusters --> BestModel["Save Best Model"]
    end
```

The evaluation process:
1. Runs the model on a separate evaluation dataset
2. Computes evaluation loss to measure model performance
3. Visualizes embedding clusters to assess separation between speakers
4. Saves the model checkpoint if it's the best performing model so far

Sources: [TTS/bin/train_encoder.py:85-123](), [TTS/bin/train_encoder.py:240-262]()

## Integration with TTS System

The speaker encoder integrates with the larger TTS system to enable voice cloning and multi-speaker synthesis:

```mermaid
flowchart TD
    subgraph "TTS System Integration"
        SpeakerEncoder["Speaker Encoder"] --> |"Generates"| SpeakerEmbeddings["Speaker Embeddings"]
        SpeakerEmbeddings --> |"Input to"| TTSModel["TTS Model"]
        Text["Text Input"] --> TTSModel
        TTSModel --> |"Output"| Speech["Generated Speech"]
    end
```

The trained speaker encoder enables:
1. Creating a database of speaker embeddings
2. Using those embeddings in TTS models for speaker conditioning
3. Cloning voices from small audio samples
4. Adapting TTS models to new speakers

Sources: [TTS/bin/compute_embeddings.py:15-99]()

## Conclusion

The speaker encoder training system in Coqui TTS provides a powerful tool for extracting speaker characteristics from audio. When properly trained, it enables voice cloning capabilities in TTS models. The system is designed to learn discriminative speaker representations that can be used by TTS models to reproduce a speaker's voice characteristics from just a few seconds of reference audio.

---

# Page: Inference

# Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TTS/.models.json](TTS/.models.json)
- [TTS/api.py](TTS/api.py)
- [TTS/bin/synthesize.py](TTS/bin/synthesize.py)
- [TTS/tts/utils/synthesis.py](TTS/tts/utils/synthesis.py)
- [TTS/utils/manage.py](TTS/utils/manage.py)
- [TTS/utils/synthesizer.py](TTS/utils/synthesizer.py)
- [docs/source/inference.md](docs/source/inference.md)

</details>



The Inference system within Coqui TTS enables converting text into speech using trained models. This page explains the architecture, components, and usage of the inference system for generating audio from text inputs. For information about training models, see [Training System](#5).

## Overview of the Inference Architecture

The inference pipeline in Coqui TTS connects multiple components to transform text into speech. The system supports both API-based and command-line usage, with different model architectures including end-to-end models (like VITS and XTTS) and two-stage models (TTS model + separate vocoder).

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interface (tts)"]
        API["Python API (TTS)"]
        Server["TTS Server (tts-server)"]
    end
    
    subgraph "Core Components"
        Synth["Synthesizer"]
        MM["ModelManager"]
    end
    
    subgraph "TTS Models"
        TTSModel["TTS Model (Tacotron2/VITS/XTTS/etc.)"]
        Vocoder["Vocoder (optional)"]
        VCModel["Voice Conversion Model (optional)"]
    end
    
    subgraph "Processing"
        TextProc["Text Processing"]
        AudioProc["Audio Processing"]
    end
    
    CLI --> Synth
    API --> Synth
    Server --> Synth
    
    API --> MM
    Synth --> MM
    
    MM --> TTSModel
    MM --> Vocoder
    MM --> VCModel
    
    Synth --> TextProc
    Synth --> TTSModel
    Synth --> Vocoder
    Synth --> VCModel
    Synth --> AudioProc
```

Sources: [TTS/utils/synthesizer.py](). [TTS/utils/manage.py](), [TTS/api.py](), [TTS/bin/synthesize.py]()

## Key Components of the Inference System

### Synthesizer

The Synthesizer class is the core component that orchestrates the inference process. It coordinates loading models, processing text, generating spectrograms, and converting them to audio.

```mermaid
classDiagram
    class Synthesizer {
        +tts_model
        +vocoder_model
        +vc_model
        +output_sample_rate
        +_load_tts(checkpoint, config_path, use_cuda)
        +_load_vocoder(model_file, config, use_cuda)
        +_load_vc(checkpoint, config_path, use_cuda)
        +split_into_sentences(text)
        +tts(text, speaker_name, language_name, ...)
        +save_wav(wav, path, pipe_out)
        +voice_conversion(source_wav, target_wav)
    }
```

Sources: [TTS/utils/synthesizer.py:25-505]()

### ModelManager

The ModelManager class handles downloading, managing, and loading pre-trained models. It maintains a catalog of available models in a JSON file and can download models on demand.

```mermaid
classDiagram
    class ModelManager {
        +models_dict
        +output_prefix
        +read_models_file(file_path)
        +list_models()
        +list_tts_models()
        +list_vocoder_models()
        +list_vc_models()
        +download_model(model_name)
        +model_info_by_name(model_query_name)
        +model_info_by_idx(model_query)
    }
```

Sources: [TTS/utils/manage.py:30-626]()

### TTS API

The TTS class provides a high-level interface for using the TTS models. It abstracts away the details of model loading and inference.

```mermaid
classDiagram
    class TTS {
        +synthesizer
        +manager
        +model_name
        +models
        +is_multi_speaker
        +is_multi_lingual
        +speakers
        +languages
        +load_tts_model_by_name(model_name, gpu)
        +load_vc_model_by_name(model_name, gpu)
        +tts(text, speaker, language, ...)
        +tts_to_file(text, speaker, language, ..., file_path)
        +voice_conversion(source_wav, target_wav)
        +tts_with_vc(text, language, speaker_wav, ...)
    }
```

Sources: [TTS/api.py:15-459]()

## Inference Process

The inference process consists of several steps that transform text into audio. The exact steps depend on the model architecture being used.

```mermaid
sequenceDiagram
    participant User
    participant API as TTS API
    participant Synth as Synthesizer
    participant TTS as TTS Model
    participant Voc as Vocoder
    
    User->>API: tts(text, speaker, language)
    API->>Synth: tts(text, speaker_name, language_name)
    
    Note over Synth: Split text into sentences
    Synth->>Synth: split_into_sentences(text)
    
    loop For each sentence
        alt Using synthesize method
            Synth->>TTS: synthesize(text, config, ...)
        else Using synthesis helper
            Synth->>TTS: synthesis(model, text, CONFIG, ...)
        end
        TTS-->>Synth: outputs (model_outputs)
        
        alt Vocoder Available
            Note over Synth: Process spectrogram for vocoder
            Synth->>Synth: denormalize(mel_postnet_spec)
            Synth->>Synth: normalize(mel_postnet_spec)
            Synth->>Voc: inference(vocoder_input)
            Voc-->>Synth: waveform
        else Griffin-Lim
            Note over Synth: Use Griffin-Lim algorithm
            Synth->>Synth: inv_spectrogram(model_outputs)
        end
        
        alt Trim Silence Enabled
            Synth->>Synth: trim_silence(waveform)
        end
    end
    
    Synth-->>API: wav
    API-->>User: wav
```

Sources: [TTS/utils/synthesizer.py:257-505](), [TTS/tts/utils/synthesis.py:116-252]()

## Data Flow in Inference

This diagram shows how data flows through the inference system, from text input to audio output:

```mermaid
graph TD
    Text["Text Input"] --> TextProcessing["Text Processing"]
    TextProcessing --> TokenIDs["Token IDs"]
    
    subgraph "Speaker Input (optional)"
        SpeakerID["Speaker ID"] --> SpeakerInfo["Speaker Information"]
        SpeakerWav["Speaker WAV"] --> SpeakerEncoder["Speaker Encoder"]
        SpeakerEncoder --> SpeakerEmbedding["Speaker Embedding"]
        SpeakerEmbedding --> SpeakerInfo
    end
    
    subgraph "Language Input (optional)"
        LanguageID["Language ID"] --> LanguageInfo["Language Information"]
    end
    
    TokenIDs --> TTSModel["TTS Model"]
    SpeakerInfo --> TTSModel
    LanguageInfo --> TTSModel
    
    TTSModel --> ModelOutputs["Model Outputs"]
    ModelOutputs --> MelSpectrogram["Mel Spectrogram"]
    
    MelSpectrogram --> VocoderPrep["Vocoder Preparation"]
    VocoderPrep --> NormalizedSpec["Normalized Spectrogram"]
    NormalizedSpec --> Vocoder["Vocoder"]
    Vocoder --> Waveform["Audio Waveform"]
    
    Waveform --> PostProcessing["Post-processing"]
    PostProcessing --> FinalAudio["Final Audio"]
```

Sources: [TTS/utils/synthesizer.py:257-442](), [TTS/tts/utils/synthesis.py:116-252]()

## Using the Inference System

### Python API

The Python API provides a flexible way to use the inference system programmatically:

```python
import torch
from TTS.api import TTS

# Get device
device = "cuda" if torch.cuda.is_available() else "cpu"

# List available models
print(TTS().list_models())

# Initialize TTS with a specific model
tts = TTS("tts_models/en/ljspeech/tacotron2-DDC").to(device)

# Simple inference
wav = tts.tts("Hello, world!")

# Save to file
tts.tts_to_file("Hello, world!", file_path="output.wav")

# Multi-speaker model with speaker selection
tts = TTS("tts_models/en/vctk/vits").to(device)
tts.tts_to_file("Hello world!", speaker="p225", file_path="output.wav")

# Voice cloning with XTTS
tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to(device)
tts.tts_to_file("Hello world!", speaker_wav="reference.wav", language="en", file_path="output.wav")
```

Sources: [TTS/api.py:234-343](), [README.md:182-236]()

### Command Line Interface

The CLI provides a convenient way to use the inference system from the command line:

```bash
# List available models
tts --list_models

# Get model info
tts --model_info_by_name "tts_models/en/ljspeech/tacotron2-DDC"

# Simple inference
tts --text "Hello, world!" --out_path output.wav

# Use a specific model
tts --text "Hello, world!" --model_name "tts_models/en/ljspeech/tacotron2-DDC" --out_path output.wav

# Use a specific model and vocoder
tts --text "Hello, world!" \
    --model_name "tts_models/en/ljspeech/glow-tts" \
    --vocoder_name "vocoder_models/en/ljspeech/univnet" \
    --out_path output.wav

# Multi-speaker model
tts --model_name "tts_models/en/vctk/vits" --list_speaker_idxs  # list speakers
tts --text "Hello, world!" --model_name "tts_models/en/vctk/vits" --speaker_idx "p225" --out_path output.wav

# Voice cloning with speaker reference
tts --text "Hello, world!" \
    --model_name "tts_models/multilingual/multi-dataset/xtts_v2" \
    --speaker_wav "reference.wav" \
    --language "en" \
    --out_path output.wav
```

Sources: [TTS/bin/synthesize.py:144-492](), [README.md:266-387]()

### Server

The TTS server provides a web interface for inference:

```bash
# Start server with default model
tts-server

# Start server with a specific model
tts-server --model_name "tts_models/en/ljspeech/tacotron2-DDC"

# Start server with a specific model and vocoder
tts-server --model_name "tts_models/en/ljspeech/glow-tts" --vocoder_name "vocoder_models/en/ljspeech/univnet"
```

Sources: [README.md:82-110]()

## Advanced Features

### Voice Conversion

Voice conversion allows you to transform the voice in a source audio file to sound like the voice in a target audio file:

```mermaid
graph TD
    subgraph "Input Files"
        SourceWav["Source WAV"] --> SourceProc["Load Source Audio"]
        TargetWav["Target WAV"] --> TargetProc["Load Target Audio"]
    end
    
    SourceProc --> VCModel["Voice Conversion Model"]
    TargetProc --> VCModel
    
    VCModel --> ConvertedAudio["Converted Audio"]
    ConvertedAudio --> SaveWav["Save Output WAV"]
```

Example usage:

```python
# Python API
tts = TTS("voice_conversion_models/multilingual/vctk/freevc24").to(device)
tts.voice_conversion_to_file(source_wav="source.wav", target_wav="target.wav", file_path="output.wav")

# Command Line
tts --model_name "voice_conversion_models/multilingual/vctk/freevc24" \
    --source_wav source.wav \
    --target_wav target.wav \
    --out_path output.wav
```

Sources: [TTS/api.py:345-379](), [TTS/utils/synthesizer.py:253-255]()

### TTS with Voice Conversion

You can combine TTS with voice conversion to clone voices even with models that don't natively support voice cloning:

```mermaid
graph TD
    subgraph "Input"
        Text["Text Input"] --> TTSModel["TTS Model"]
        TargetWav["Target Speaker WAV"] --> VCModel["Voice Conversion Model"]
    end
    
    TTSModel --> TempWav["Temporary WAV"]
    TempWav --> VCModel
    
    VCModel --> ConvertedWav["Converted WAV (Cloned Voice)"]
```

Example usage:

```python
# Python API
tts = TTS("tts_models/en/ljspeech/tacotron2-DDC")
tts.tts_with_vc_to_file("Hello, world!", speaker_wav="target.wav", file_path="output.wav")

# Command Line (with Fairseq models)
tts --model_name "tts_models/deu/fairseq/vits" \
    --text "Wie sage ich auf Italienisch, dass ich dich liebe?" \
    --speaker_wav target.wav \
    --out_path output.wav
```

Sources: [TTS/api.py:381-459](), [README.md:241-264]()

## Model Loading and Management

The ModelManager class handles the downloading, caching, and loading of models:

```mermaid
graph TD
    ModelName["Model Name"] --> MM["ModelManager"]
    
    subgraph "Model Loading Process"
        MM --> CheckCache["Check Local Cache"]
        CheckCache -->|Not Found| Download["Download Model Files"]
        CheckCache -->|Found| LoadModel["Load Model Files"]
        
        Download --> SaveCache["Save to Cache Directory"]
        SaveCache --> UpdatePaths["Update Paths in Config"]
        UpdatePaths --> LoadModel
        
        LoadModel --> LoadTTS["Load TTS Model"]
        LoadModel --> LoadVocoder["Load Vocoder (if needed)"]
    end
    
    LoadTTS --> InitSynthesizer["Initialize Synthesizer"]
    LoadVocoder --> InitSynthesizer
    
    InitSynthesizer --> Ready["Ready for Inference"]
```

The model cache directory is typically located at `~/.coqui/tts` and contains the model files organized by model type, language, dataset, and model name.

Sources: [TTS/utils/manage.py:30-626](), [TTS/utils/synthesizer.py:42-110](), [TTS/api.py:147-189]()

## Multi-Speaker and Multi-Lingual Models

For multi-speaker models, you can specify the speaker in several ways:

1. Using a speaker ID:
   ```python
   tts.tts_to_file("Hello world!", speaker="p225", file_path="output.wav")
   ```

2. Using a reference audio for voice cloning:
   ```python
   tts.tts_to_file("Hello world!", speaker_wav="reference.wav", file_path="output.wav")
   ```

For multi-lingual models, you specify the language:
```python
tts.tts_to_file("Hello world!", language="en", file_path="output.wav")
```

Some models like XTTS support both speaker reference and language selection:
```python
tts.tts_to_file("Hello world!", speaker_wav="reference.wav", language="en", file_path="output.wav")
```

Sources: [TTS/utils/synthesizer.py:293-365](), [TTS/api.py:237-288]()

## Conclusion

The Inference system in Coqui TTS provides a flexible and powerful way to generate speech from text using various models and interfaces. The system can handle single-speaker, multi-speaker, and multi-lingual models, as well as voice conversion and voice cloning. Whether using the Python API, command-line interface, or web server, the system makes it easy to produce high-quality synthesized speech.

---

# Page: TTS Server

# TTS Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/server/server.py](TTS/server/server.py)
- [TTS/server/templates/details.html](TTS/server/templates/details.html)
- [TTS/server/templates/index.html](TTS/server/templates/index.html)
- [TTS/utils/generic_utils.py](TTS/utils/generic_utils.py)
- [setup.cfg](setup.cfg)

</details>



## Purpose and Overview

The TTS Server provides a web interface and REST API for deploying and interacting with TTS (Text-to-Speech) models. It allows users to synthesize speech from text through a browser or programmatic API calls. The server supports various features including multi-speaker synthesis, multi-language synthesis, and style transfer (using Global Style Tokens) when available in the underlying model.

This page explains how to set up and use the TTS Server. For information about using the command-line interface for synthesis, see [Command Line Interface](#6.2).

Sources: [TTS/server/server.py:18-114]()

## Architecture

The TTS Server is built using Flask and integrates with the core TTS components to provide speech synthesis services over HTTP.

```mermaid
graph TD
    subgraph "TTS Server Components"
        FlaskApp["Flask Application"]
        WebInterface["Web Interface</br>(Browser UI)"]
        RESTAPI["REST API</br>(/api/tts)"]
        MaryTTSLayer["MaryTTS Compatibility</br>(/process, /voices, /locales)"]
        
        FlaskApp --> WebInterface
        FlaskApp --> RESTAPI
        FlaskApp --> MaryTTSLayer
    end
    
    subgraph "Core TTS Components"
        Synthesizer["Synthesizer</br>(Speech Generation)"]
        ModelManager["ModelManager</br>(Model Loading)"]
        TTSModel["TTS Model</br>(Mel Generation)"]
        Vocoder["Vocoder</br>(Audio Generation)"]
        
        ModelManager --> TTSModel
        ModelManager --> Vocoder
        Synthesizer --> TTSModel
        Synthesizer --> Vocoder
    end
    
    WebInterface --> Synthesizer
    RESTAPI --> Synthesizer
    MaryTTSLayer --> Synthesizer
    
    User["User"] --> WebInterface
    Client["Client Application"] --> RESTAPI
    MaryTTSClient["MaryTTS Client"] --> MaryTTSLayer
```

Sources: [TTS/server/server.py:104-114](), [TTS/server/server.py:191-206](), [TTS/server/server.py:212-250]()

## Request Flow

This diagram shows the sequence of operations when a user requests speech synthesis:

```mermaid
sequenceDiagram
    participant User as User/Client
    participant Server as TTS Server
    participant Synth as Synthesizer
    participant TTS as TTS Model
    participant Voc as Vocoder
    
    User->>Server: Request synthesis (text, speaker_id, etc.)
    Note over Server: Parse request parameters
    Server->>Synth: tts(text, speaker_name, language_name, style_wav)
    Synth->>TTS: Generate mel-spectrogram
    TTS-->>Synth: Return mel-spectrogram
    Synth->>Voc: Convert to audio waveform
    Voc-->>Synth: Return audio waveform
    Synth-->>Server: Return audio
    Server->>Server: Convert to BytesIO object
    Server-->>User: Return audio file
```

Sources: [TTS/server/server.py:191-206]()

## Installation and Setup

To use the TTS Server, you need to have the TTS library installed. You can install it via pip:

```bash
pip install TTS
```

After installation, you can start the server using the `tts-server` command or by running the server module directly:

```bash
# Using the command-line tool
tts-server --model_name tts_models/en/ljspeech/tacotron2-DDC

# Or running the module directly
python -m TTS.server.server --model_name tts_models/en/ljspeech/tacotron2-DDC
```

Sources: [TTS/server/server.py:19-60]()

## Usage

### Web Interface

The TTS Server provides a web interface that can be accessed at `http://localhost:5002` (or the port you configured). The interface allows you to:

- Enter text to synthesize
- Choose a speaker (for multi-speaker models)
- Choose a language (for multi-language models)
- Specify style parameters (for models with GST support)
- Play the generated audio directly in the browser

![Web Interface Screenshot]

Sources: [TTS/server/templates/index.html:1-154](), [TTS/server/server.py:150-161]()

### REST API

The TTS Server provides a REST API that can be used to synthesize speech programmatically:

#### Endpoint: `/api/tts`

**Method:** GET or POST

**Parameters:**
- `text`: The text to synthesize (required)
- `speaker_id`: The speaker ID for multi-speaker models (optional)
- `language_id`: The language ID for multi-language models (optional)
- `style_wav`: Style parameters or path to a WAV file for style transfer (optional)

**Response:** Audio file (WAV format)

**Example curl request:**
```bash
curl -X POST "http://localhost:5002/api/tts" \
     -H "text: Hello, world!" \
     -o output.wav
```

**Example Python request:**
```python
import requests

response = requests.get(
    "http://localhost:5002/api/tts",
    params={"text": "Hello, world!"}
)

with open("output.wav", "wb") as f:
    f.write(response.content)
```

Sources: [TTS/server/server.py:191-206]()

### MaryTTS Compatibility Layer

The TTS Server includes a compatibility layer for applications that use the MaryTTS API:

#### Endpoint: `/locales`

Returns the locale of the current model.

#### Endpoint: `/voices`

Returns information about the available voices.

#### Endpoint: `/process`

Synthesizes speech using MaryTTS-compatible parameters.

**Parameters:**
- `INPUT_TEXT`: The text to synthesize

**Response:** Audio file (WAV format)

Sources: [TTS/server/server.py:212-250]()

## Configuration Options

The TTS Server accepts the following command-line arguments:

| Option | Description | Default |
|--------|-------------|---------|
| `--list_models` | List available pre-trained models | `False` |
| `--model_name` | Name of the pre-trained TTS model | `tts_models/en/ljspeech/tacotron2-DDC` |
| `--vocoder_name` | Name of the pre-trained vocoder model | `None` (uses default vocoder for the model) |
| `--config_path` | Path to model config file | `None` |
| `--model_path` | Path to model file | `None` |
| `--vocoder_path` | Path to vocoder model file | `None` |
| `--vocoder_config_path` | Path to vocoder config file | `None` |
| `--speakers_file_path` | JSON file for multi-speaker model | `None` |
| `--port` | Port to listen on | `5002` |
| `--use_cuda` | Use CUDA for inference | `False` |
| `--debug` | Enable Flask debug mode | `False` |
| `--show_details` | Generate model detail page | `False` |

The server can be started with pre-trained models using `--model_name` or with custom models using `--model_path` and `--config_path`.

Sources: [TTS/server/server.py:19-60](), [TTS/server/server.py:63-101]()

## Model Loading Logic

The server uses the following logic to load models:

```mermaid
flowchart TD
    Start["Start Server"] --> ListModels{"--list_models?"}
    ListModels -->|Yes| DisplayModels["Display Available Models</br>and Exit"]
    ListModels -->|No| PretrainedModel{"--model_name specified?"}
    
    PretrainedModel -->|Yes| DownloadModel["Download Pre-trained</br>TTS Model"]
    PretrainedModel -->|No| CustomModel{"--model_path specified?"}
    
    CustomModel -->|Yes| LoadCustomModel["Load Custom</br>TTS Model"]
    CustomModel -->|No| Error["Error: No Model Specified"]
    
    DownloadModel --> VocoderName{"--vocoder_name specified?"}
    LoadCustomModel --> VocoderPath{"--vocoder_path specified?"}
    
    VocoderName -->|Yes| DownloadVocoder["Download Pre-trained</br>Vocoder"]
    VocoderName -->|No| DefaultVocoder["Use Default Vocoder</br>for the Model"]
    
    VocoderPath -->|Yes| LoadCustomVocoder["Load Custom</br>Vocoder"]
    VocoderPath -->|No| NoVocoder["No Vocoder</br>(Use Griffin-Lim)"]
    
    DownloadVocoder --> InitSynthesizer["Initialize Synthesizer"]
    DefaultVocoder --> InitSynthesizer
    LoadCustomVocoder --> InitSynthesizer
    NoVocoder --> InitSynthesizer
    
    InitSynthesizer --> StartServer["Start Flask Server"]
```

Sources: [TTS/server/server.py:63-114]()

## Example Use Cases

### Deploying a Pre-trained Model

```bash
tts-server --model_name tts_models/en/ljspeech/tacotron2-DDC
```

### Deploying a Custom Model

```bash
tts-server --model_path path/to/model.pth --config_path path/to/config.json --vocoder_path path/to/vocoder.pth --vocoder_config_path path/to/vocoder_config.json
```

### Enabling GPU Acceleration

```bash
tts-server --model_name tts_models/en/ljspeech/tacotron2-DDC --use_cuda true
```

### Deploying a Multi-Speaker Model

```bash
tts-server --model_name tts_models/en/vctk/vits
```

### Accessing the Server Programmatically

```python
import requests
import io
from pydub import AudioSegment
from pydub.playback import play

# Send text to TTS server
response = requests.get(
    "http://localhost:5002/api/tts",
    params={"text": "Hello, this is a test of the TTS server."}
)

# Convert response to audio and play
audio = AudioSegment.from_file(io.BytesIO(response.content), format="wav")
play(audio)
```

Sources: [TTS/server/server.py:191-206]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TTS/.models.json](TTS/.models.json)
- [TTS/api.py](TTS/api.py)
- [TTS/bin/synthesize.py](TTS/bin/synthesize.py)
- [TTS/tts/utils/synthesis.py](TTS/tts/utils/synthesis.py)
- [TTS/utils/manage.py](TTS/utils/manage.py)
- [TTS/utils/synthesizer.py](TTS/utils/synthesizer.py)
- [docs/source/inference.md](docs/source/inference.md)

</details>



The Coqui TTS Command Line Interface (CLI) provides a convenient way to synthesize speech directly from the terminal without writing Python code. This document covers the usage of the `tts` command - how to list available models, select models, generate speech with various options, and perform voice conversion.

For information about running a web-based TTS server, see [TTS Server](#6.1).

## Overview

The command line interface allows users to:
- List available pre-trained models
- Get information about specific models
- Generate speech from text using default or specific models
- Use custom TTS and vocoder models
- Work with multi-speaker models and select specific speakers
- Run voice conversion between speakers

```mermaid
flowchart TD
    CLI["tts Command"]
    API["TTS API"]
    MM["ModelManager"]
    S["Synthesizer"]
    TM["TTS Models"]
    VM["Vocoder Models"]
    VCM["Voice Conversion Models"]
    WAV["Output WAV File"]

    CLI --> MM
    CLI --> S
    MM --> TM
    MM --> VM
    MM --> VCM
    S --> TM
    S --> VM
    S --> VCM
    S --> WAV
```

Sources: [TTS/bin/synthesize.py:1-494](), [TTS/utils/manage.py:30-69](), [TTS/utils/synthesizer.py:25-69]()

## CLI Architecture

The CLI is implemented as a Python script that processes command-line arguments and interacts with the core components of the TTS system:

```mermaid
flowchart LR
    subgraph "CLI Entry Point"
        CMD["tts command"]
        ARGS["Parse Arguments"]
    end

    subgraph "Core Components"
        MM["ModelManager\nManages model downloads\nand metadata"]
        SYNTH["Synthesizer\nPerforms TTS conversion"]
        MODELS["Pre-trained or Custom Models"]
    end

    subgraph "Output"
        SAVE["Save WAV File"]
        PIPE["Pipe to stdout"]
    end

    CMD --> ARGS
    ARGS --> MM
    MM --> MODELS
    MODELS --> SYNTH
    ARGS --> SYNTH
    SYNTH --> SAVE
    SYNTH --> PIPE
```

Sources: [TTS/bin/synthesize.py:144-492](), [TTS/utils/synthesizer.py:25-52](), [TTS/utils/manage.py:30-69]()

## Basic Usage

The `tts` command follows this general pattern:

```
tts --text "Text to synthesize" --model_name "model_identifier" --out_path "output.wav"
```

Where:
- `--text` is the text you want to convert to speech
- `--model_name` specifies which TTS model to use
- `--out_path` is the file where the audio will be saved

Sources: [README.md:267-271](), [TTS/bin/synthesize.py:173-201]()

## Model Management

### Listing Available Models

To see all available pre-trained models:

```
tts --list_models
```

This command displays a list of models in the format `type/language/dataset/model`, for example:
- `tts_models/en/ljspeech/tacotron2-DDC`
- `vocoder_models/en/ljspeech/hifigan_v2`

Models are organized hierarchically:
1. Model type (tts_models, vocoder_models, or voice_conversion_models)
2. Language code (en, fr, de, etc.)
3. Dataset name (ljspeech, vctk, etc.)
4. Model architecture name (tacotron2, vits, glow-tts, etc.)

Sources: [TTS/bin/synthesize.py:358-362](), [TTS/utils/manage.py:95-100]()

### Getting Model Information

To get detailed information about a specific model:

```
tts --model_info_by_name "tts_models/en/ljspeech/tacotron2-DDC"
```

Or by model index:

```
tts --model_info_by_idx "tts_models/3"
```

Sources: [TTS/bin/synthesize.py:365-373](), [TTS/utils/manage.py:102-142](), [TTS/utils/manage.py:143-175]()

## Model Selection Workflow

```mermaid
stateDiagram-v2
    [*] --> ListModels: List available models
    ListModels --> ModelInfo: Get model info
    ModelInfo --> SelectModel: Choose desired model
    ListModels --> SelectModel: Direct selection
    SelectModel --> SynthesizeSpeech: Run TTS
    SynthesizeSpeech --> SaveToFile: Save output
    SynthesizeSpeech --> PipeOutput: Stream to stdout
    SaveToFile --> [*]
    PipeOutput --> [*]
```

Sources: [TTS/bin/synthesize.py:315-332](), [TTS/bin/synthesize.py:358-490]()

## Command Line Options

The CLI offers numerous options to customize the TTS process:

| Option | Description | Example |
|--------|-------------|---------|
| `--text` | Input text to synthesize | `--text "Hello world"` |
| `--model_name` | Pre-trained model identifier | `--model_name "tts_models/en/ljspeech/tacotron2-DDC"` |
| `--vocoder_name` | Pre-trained vocoder model identifier | `--vocoder_name "vocoder_models/en/ljspeech/hifigan_v2"` |
| `--out_path` | Output file path | `--out_path "output.wav"` |
| `--model_path` | Path to custom model file | `--model_path "path/to/model.pth"` |
| `--config_path` | Path to custom config file | `--config_path "path/to/config.json"` |
| `--vocoder_path` | Path to custom vocoder model | `--vocoder_path "path/to/vocoder.pth"` |
| `--vocoder_config_path` | Path to custom vocoder config | `--vocoder_config_path "path/to/vocoder_config.json"` |
| `--speaker_idx` | Speaker ID for multi-speaker models | `--speaker_idx "ljspeech"` |
| `--language_idx` | Language ID for multi-lingual models | `--language_idx "en"` |
| `--speaker_wav` | Reference audio for voice cloning | `--speaker_wav "reference.wav"` |
| `--list_speaker_idxs` | List available speakers | `--list_speaker_idxs` |
| `--source_wav` | Source WAV for voice conversion | `--source_wav "source.wav"` |
| `--target_wav` | Target WAV for voice conversion | `--target_wav "target.wav"` |
| `--pipe_out` | Stream audio to stdout | `--pipe_out` |

Sources: [TTS/bin/synthesize.py:150-315]()

## Running the Synthesizer

The CLI uses the Synthesizer class to perform the actual text-to-speech conversion. The synthesis process follows this workflow:

```mermaid
flowchart TD
    TEXT["Input Text"] --> SPLIT["Split into sentences"]
    SPLIT --> TOKEN["Convert to tokens"]
    TOKEN --> MODEL["Run TTS model"]
    SPEAKER["Speaker ID/embedding"] --> MODEL
    LANGUAGE["Language ID"] --> MODEL
    MODEL --> SPEC["Generate spectrograms"]
    SPEC --> VOCODER["Run vocoder"]
    VOCODER --> WAV["Generate waveform"]
    WAV --> TRIM["Trim silence"]
    TRIM --> SAVE["Save audio file"]
```

Sources: [TTS/utils/synthesizer.py:237-252](), [TTS/utils/synthesizer.py:257-505](), [TTS/tts/utils/synthesis.py:116-253]()

## Usage Examples

### Basic Text-to-Speech

Generate speech with the default English model:

```bash
tts --text "This is a test." --out_path output.wav
```

### Using a Specific TTS Model

Choose a specific model from the available list:

```bash
tts --text "This is a test." --model_name "tts_models/en/ljspeech/glow-tts" --out_path output.wav
```

### Using a Specific TTS and Vocoder Model

Specify both the TTS model and the vocoder:

```bash
tts --text "This is a test." \
    --model_name "tts_models/en/ljspeech/glow-tts" \
    --vocoder_name "vocoder_models/en/ljspeech/univnet" \
    --out_path output.wav
```

### Using Custom Models

Use your own trained models:

```bash
tts --text "This is a test." \
    --model_path path/to/model.pth \
    --config_path path/to/config.json \
    --out_path output.wav \
    --vocoder_path path/to/vocoder.pth \
    --vocoder_config_path path/to/vocoder_config.json
```

Sources: [README.md:276-361](), [TTS/bin/synthesize.py:464-490]()

## Multi-Speaker Synthesis

For multi-speaker models, you need to specify a speaker ID:

First, list available speakers:

```bash
tts --model_name "tts_models/en/vctk/tacotron2-DDC" --list_speaker_idxs
```

Then generate speech with a specific speaker:

```bash
tts --text "This is a test." \
    --model_name "tts_models/en/vctk/tacotron2-DDC" \
    --speaker_idx "p225" \
    --out_path output.wav
```

For voice cloning models that support reference audio:

```bash
tts --text "This is a test." \
    --model_name "tts_models/multilingual/multi-dataset/your_tts" \
    --speaker_wav path/to/speaker_audio.wav \
    --language_idx "en" \
    --out_path output.wav
```

Sources: [README.md:365-377](), [TTS/bin/synthesize.py:228-242](), [TTS/bin/synthesize.py:454-460]()

## Voice Conversion

Voice conversion models convert audio from one speaker's voice to another:

```bash
tts --model_name "voice_conversion_models/multilingual/vctk/freevc24" \
    --source_wav path/to/source.wav \
    --target_wav path/to/target.wav \
    --out_path output.wav
```

Sources: [README.md:383-387](), [TTS/bin/synthesize.py:297-307](), [TTS/bin/synthesize.py:478-482]()

## Piping Output

You can pipe the generated audio directly to another program:

```bash
tts --text "This is a test." --pipe_out | aplay
```

This is useful for integrating with shell scripts or other audio processing tools.

Sources: [README.md:320-324](), [TTS/bin/synthesize.py:218-226](), [TTS/bin/synthesize.py:334-336]()

## Internal Architecture

When you run the `tts` command, it follows this process:

```mermaid
sequenceDiagram
    participant User
    participant CLI as tts command
    participant MM as ModelManager
    participant Synth as Synthesizer
    participant Models as TTS/Vocoder Models

    User->>CLI: tts --text "..." --model_name "..."
    CLI->>MM: download_model(model_name)
    MM-->>CLI: model_path, config_path
    CLI->>Synth: init Synthesizer
    Synth->>Models: load model(s)
    CLI->>Synth: tts(text, speaker, etc.)
    Synth->>Models: run inference
    Models-->>Synth: audio waveform
    Synth-->>CLI: processed audio
    CLI->>User: save to file or pipe
```

Sources: [TTS/bin/synthesize.py:338-490](), [TTS/utils/synthesizer.py:257-505](), [TTS/utils/manage.py:72-142]()

## Model Download and Management

The ModelManager handles downloading models and managing their configurations:

```mermaid
flowchart LR
    subgraph "ModelManager"
        MM_LIST["list_models()"]
        MM_INFO["model_info_by_name()"]
        MM_DL["download_model()"]
    end

    subgraph "Model Discovery"
        JSON[".models.json"]
        MODELS["Pre-trained Models Repository"]
    end

    subgraph "Local Storage"
        USER_DIR["User Data Directory"]
        MODEL_FILES["Model Checkpoints"]
        CONFIG_FILES["Config Files"]
    end

    MM_LIST --> JSON
    MM_INFO --> JSON
    MM_DL --> JSON
    MM_DL --> MODELS
    MODELS --> MODEL_FILES
    MODELS --> CONFIG_FILES
    MODEL_FILES --> USER_DIR
    CONFIG_FILES --> USER_DIR
```

Sources: [TTS/utils/manage.py:30-528]()

## Summary

The Coqui TTS Command Line Interface provides a powerful and flexible way to generate speech from text using both pre-trained and custom models. The interface supports various model architectures, multi-speaker synthesis, and voice conversion, all accessible through simple command-line arguments.

The CLI is built on top of the core TTS components, including the ModelManager for handling model files and the Synthesizer for performing the actual text-to-speech conversion. This integration allows users to leverage the full capabilities of the TTS library without writing Python code.

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/bin/compute_embeddings.py](TTS/bin/compute_embeddings.py)
- [TTS/bin/find_unique_chars.py](TTS/bin/find_unique_chars.py)
- [TTS/tts/utils/text/__init__.py](TTS/tts/utils/text/__init__.py)
- [notebooks/dataset_analysis/AnalyzeDataset.ipynb](notebooks/dataset_analysis/AnalyzeDataset.ipynb)
- [notebooks/dataset_analysis/PhonemeCoverage.ipynb](notebooks/dataset_analysis/PhonemeCoverage.ipynb)
- [tests/data_tests/test_dataset_formatters.py](tests/data_tests/test_dataset_formatters.py)
- [tests/inputs/test_config.json](tests/inputs/test_config.json)

</details>



## Purpose

This document provides an overview of the data processing system in Coqui TTS, which handles the preparation of text and audio data for both training and inference. Data processing is a critical component that bridges raw input data and the models that generate speech. For specific details about text normalization, cleaning, and tokenization, see [Text Processing](#7.1). For details about audio preprocessing and feature extraction, see [Audio Processing](#7.2).

## Data Processing Overview

```mermaid
graph TD
    subgraph "Input Data"
        TextData["Raw Text Data"]
        AudioData["Raw Audio Files"]
    end
    
    subgraph "Data Processing"
        TextProcessing["Text Processing Pipeline"]
        AudioProcessing["Audio Processing Pipeline"]
        DatasetLoading["Dataset Loading & Formatting"]
    end
    
    subgraph "Output"
        ProcessedData["Processed Training Data"]
        TrainingReady["Training-Ready Features"]
    end
    
    TextData --> TextProcessing
    AudioData --> AudioProcessing
    TextProcessing --> DatasetLoading
    AudioProcessing --> DatasetLoading
    DatasetLoading --> ProcessedData
    ProcessedData --> TrainingReady
```

Sources: [TTS/bin/find_unique_chars.py:9-45](), [notebooks/dataset_analysis/PhonemeCoverage.ipynb]()

## Processing Pipeline

The complete data processing pipeline transforms raw text and audio into formats suitable for model training or inference:

```mermaid
graph LR
    subgraph "Text Processing"
        RawText["Raw Text"] --> TextCleaning["Text Cleaning"]
        TextCleaning --> TextNormalization["Text Normalization"]
        TextNormalization --> Tokenization["Tokenization (TTSTokenizer)"]
        Tokenization --> Phonemization["Phonemization (optional)"]
    end
    
    subgraph "Audio Processing"
        RawAudio["Raw Audio"] --> AudioLoading["Audio Loading"]
        AudioLoading --> FeatureExtraction["Spectrogram/Mel Extraction"]
        FeatureExtraction --> FeatureNormalization["Feature Normalization"]
    end
    
    subgraph "Dataset Processing"
        MetaFiles["Metadata Files"] --> Formatters["Dataset Formatters"]
        Formatters --> SampleLoading["load_tts_samples()"]
        Phonemization --> SampleLoading
        FeatureNormalization --> SampleLoading
        SampleLoading --> DatasetItems["Dataset Items"]
    end
```

Sources: [TTS/tts/utils/text/__init__.py:1-2](), [TTS/bin/compute_embeddings.py:15-99]()

## Dataset Loading and Formatting

Coqui TTS uses a flexible dataset loading system that supports multiple dataset formats and configurations:

```mermaid
classDiagram
    class BaseDatasetConfig {
        +formatter: str
        +path: str
        +meta_file_train: str
        +meta_file_val: str
    }
    
    class load_tts_samples {
        +loads training and eval samples
    }
    
    class DatasetFormatter {
        +parses dataset-specific metadata
        +returns list of items
    }
    
    class DatasetItem {
        +text: str
        +audio_file: str
        +speaker_name: str
    }
    
    BaseDatasetConfig --> load_tts_samples: configures
    load_tts_samples --> DatasetFormatter: uses
    DatasetFormatter --> DatasetItem: produces
```

Sources: [TTS/bin/find_unique_chars.py:23-28](), [tests/data_tests/test_dataset_formatters.py:1-17]()

### Dataset Items

Each dataset item typically contains:

| Field | Description |
|-------|-------------|
| `text` | The raw or normalized text |
| `audio_file` | Path to the corresponding audio file |
| `speaker_name` | Speaker identifier (for multi-speaker datasets) |
| `audio_unique_name` | Unique identifier for the audio clip |
| `root_path` | Root directory of the dataset |

Sources: [TTS/bin/compute_embeddings.py:58-74](), [notebooks/dataset_analysis/AnalyzeDataset.ipynb:58-68]()

### Dataset Formatters

Formatters are responsible for parsing dataset-specific metadata files and creating standardized items. Examples include:

- `ljspeech`: For the LJSpeech dataset format
- `common_voice`: For the Mozilla Common Voice dataset
- `vctk`: For the VCTK multi-speaker dataset

Sources: [tests/data_tests/test_dataset_formatters.py:9-17](), [notebooks/dataset_analysis/AnalyzeDataset.ipynb:46-68]()

## Data Analysis Tools

Coqui TTS provides several tools for analyzing datasets before training:

### Phoneme Coverage Analysis

```mermaid
graph TD
    Config["Configuration"] --> LoadDataset["Load Dataset"]
    LoadDataset --> TextProcessing["Process Text"]
    TextProcessing --> PhonemizeTexts["Phonemize Texts"]
    PhonemizeTexts --> CollectStats["Collect Statistics"]
    CollectStats --> Visualization["Visualize Distribution"]
```

The phoneme coverage tool analyzes the distribution of phonemes in a dataset to ensure balanced coverage, which is important for high-quality synthesis.

Sources: [notebooks/dataset_analysis/PhonemeCoverage.ipynb:36-222]()

### Dataset Statistics Analysis

```mermaid
graph TD
    LoadDataset["Load Dataset"] --> ExtractFeatures["Extract Features"]
    ExtractFeatures --> AnalyzeStats["Analyze Statistics"]
    AnalyzeStats --> WordFrequency["Word Frequency"]
    AnalyzeStats --> TextLengthDistribution["Text Length Distribution"]
    AnalyzeStats --> AudioDurationDistribution["Audio Duration Distribution"]
    AnalyzeStats --> TextVsAudioCorrelation["Text vs Audio Duration Correlation"]
```

This tool analyzes various statistics to identify potential issues:
- Outliers in audio duration
- Correlation between text length and audio duration
- Word frequency distribution

Sources: [notebooks/dataset_analysis/AnalyzeDataset.ipynb:136-396]()

## Speaker Embeddings Processing

For multi-speaker TTS models, speaker embeddings are computed from audio samples:

```mermaid
graph LR
    AudioFiles["Audio Files"] --> SpeakerEncoder["Speaker Encoder Model"]
    SpeakerEncoder --> Embeddings["Speaker Embeddings"]
    Embeddings --> SpeakerManager["SpeakerManager"]
    SpeakerManager --> TTSModel["TTS Model"]
```

The `compute_embeddings.py` script processes audio files to extract speaker embeddings, which are then stored in a mapping file for use during training and inference.

Sources: [TTS/bin/compute_embeddings.py:15-99]()

## Configuration

Data processing components are configured through JSON configuration files:

### Audio Configuration

```json
{
    "audio": {
        "num_mels": 80,
        "fft_size": 1024,
        "sample_rate": 22050,
        "hop_length": 256,
        "win_length": 1024,
        "preemphasis": 0.97,
        "min_level_db": -100,
        "ref_level_db": 20,
        "signal_norm": true,
        "symmetric_norm": true,
        "clip_norm": true
    }
}
```

This configures spectral analysis parameters, normalization options, and feature extraction settings.

Sources: [tests/inputs/test_config.json:2-24]()

### Text Processing Configuration

```json
{
    "characters": {
        "pad": "_",
        "eos": "~",
        "bos": "^",
        "characters": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!'(),-.:;? ",
        "punctuations": "!'(),-.:;? ",
        "phonemes": "iyɨʉɯuɪʏʊeøɘəɵɤoɛœɜɞʌɔæɐaɶɑɒᵻʘɓǀɗǃʄǂɠǁʛpbtdʈɖcɟkɡqɢʔɴŋɲɳnɱmʙrʀⱱɾɽɸβfvθðszʃʒʂʐçʝxɣχʁħʕhɦɬɮʋɹɻjɰlɭʎʟˈˌːˑʍwɥʜʢʡɕʑɺɧɚ˞ɫʲ"
    },
    "text_cleaner": "english_cleaners"
}
```

This configures the character set, special tokens, phoneme set, and text cleaning approach.

Sources: [tests/inputs/test_config.json:26-38]()

## Integration with Training and Inference

The data processing pipeline integrates with both training and inference workflows:

### Training Workflow

```mermaid
graph TD
    Config["Configuration"] --> DatasetLoading["Dataset Loading"]
    DatasetLoading --> TextProcessing["Text Processing"]
    DatasetLoading --> AudioProcessing["Audio Processing"]
    TextProcessing --> Batching["Batch Formation"]
    AudioProcessing --> Batching
    Batching --> ModelTraining["Model Training"]
```

During training, the processed text and audio features are batched and fed to the model. The text processing pipeline handles normalization, cleaning, and tokenization, while the audio processing pipeline extracts spectral features from raw audio.

### Inference Workflow

```mermaid
graph TD
    InputText["Input Text"] --> TextProcessing["Text Processing"]
    TextProcessing --> ModelInference["Model Inference"]
    SpeakerEmbedding["Speaker Embedding (optional)"] --> ModelInference
    ModelInference --> AudioFeatures["Generated Audio Features"]
    AudioFeatures --> AudioPostprocessing["Audio Post-processing"]
    AudioPostprocessing --> OutputAudio["Output Audio"]
```

During inference, only the text processing pipeline is used initially to prepare the input, while audio processing is applied to the generated output.

## Summary

The Coqui TTS data processing system provides a comprehensive framework for preparing text and audio data for both training and inference. It handles text normalization, cleaning, and tokenization, as well as audio feature extraction and normalization. The system is highly configurable and supports various dataset formats through a flexible loading mechanism.

For more detailed information about specific components, refer to:
- [Text Processing](#7.1)
- [Audio Processing](#7.2)
- [Datasets](#9)

---

# Page: Text Processing

# Text Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/bin/resample.py](TTS/bin/resample.py)
- [TTS/tts/utils/text/characters.py](TTS/tts/utils/text/characters.py)
- [TTS/tts/utils/text/cleaners.py](TTS/tts/utils/text/cleaners.py)
- [TTS/tts/utils/text/phonemizers/espeak_wrapper.py](TTS/tts/utils/text/phonemizers/espeak_wrapper.py)
- [TTS/tts/utils/text/phonemizers/gruut_wrapper.py](TTS/tts/utils/text/phonemizers/gruut_wrapper.py)
- [TTS/tts/utils/text/phonemizers/zh_cn_phonemizer.py](TTS/tts/utils/text/phonemizers/zh_cn_phonemizer.py)
- [TTS/tts/utils/text/punctuation.py](TTS/tts/utils/text/punctuation.py)
- [TTS/tts/utils/text/tokenizer.py](TTS/tts/utils/text/tokenizer.py)
- [tests/inference_tests/test_synthesize.py](tests/inference_tests/test_synthesize.py)
- [tests/text_tests/test_characters.py](tests/text_tests/test_characters.py)
- [tests/text_tests/test_phonemizer.py](tests/text_tests/test_phonemizer.py)
- [tests/text_tests/test_punctuation.py](tests/text_tests/test_punctuation.py)
- [tests/text_tests/test_tokenizer.py](tests/text_tests/test_tokenizer.py)

</details>



This document explains the text processing system in Coqui TTS, which transforms raw text input into a format suitable for TTS models. The text processing pipeline is a critical component that normalizes text, converts it to phonemes (optional), and tokenizes it into model inputs. For information about audio processing, see [Audio Processing](#7.2).

## 1. Text Processing Pipeline Overview

The text processing pipeline in Coqui TTS transforms raw text into numerical representations (token IDs) that can be used by TTS models. This process typically follows these steps:

```mermaid
flowchart LR
    subgraph "Text Processing Pipeline"
        direction LR
        A["Raw Text"] --> B["Text Cleaning"]
        B --> C["Text Normalization"]
        C --> D["Phonemization (optional)"]
        D --> E["Tokenization"]
        E --> F["Token IDs"]
    end
```

Sources: [TTS/tts/utils/text/tokenizer.py:87-116]()

## 2. Text Cleaner Functions

Text cleaners are responsible for normalizing text before it's processed by the TTS models. They handle tasks such as:

- Converting to lowercase
- Expanding abbreviations
- Normalizing numbers and times
- Collapsing whitespace
- Replacing symbols
- Language-specific processing

Coqui TTS includes dedicated cleaner functions for different languages:

```mermaid
classDiagram
    class CleanerFunctions {
        +basic_cleaners()
        +english_cleaners()
        +french_cleaners()
        +portuguese_cleaners()
        +multilingual_cleaners()
        +chinese_mandarin_cleaners()
        +basic_german_cleaners()
        +basic_turkish_cleaners()
        +no_cleaners()
    }
    
    class UtilityFunctions {
        +lowercase()
        +collapse_whitespace()
        +expand_abbreviations()
        +expand_time_english()
        +normalize_numbers()
        +replace_symbols()
        +remove_aux_symbols()
        +convert_to_ascii()
    }
    
    CleanerFunctions --> UtilityFunctions : uses
```

Example of English text cleaning:

```python
# Applies several cleaning steps to English text
def english_cleaners(text):
    text = lowercase(text)
    text = expand_time_english(text)
    text = en_normalize_numbers(text)
    text = expand_abbreviations(text)
    text = replace_symbols(text)
    text = remove_aux_symbols(text)
    text = collapse_whitespace(text)
    return text
```

Sources: [TTS/tts/utils/text/cleaners.py:1-172]()

## 3. Character Sets and Vocabulary

Coqui TTS provides two main types of character sets:

1. **Graphemes** - Regular text characters
2. **Phonemes** - Phonetic symbols (IPA - International Phonetic Alphabet)

The character classes manage the mapping between characters and token IDs:

```mermaid
classDiagram
    BaseCharacters <|-- Graphemes
    BaseCharacters <|-- IPAPhonemes
    BaseVocabulary <|-- BaseCharacters
    
    class BaseVocabulary {
        +vocab: Dict
        +pad: str
        +blank: str
        +bos: str
        +eos: str
        +char_to_id(char)
        +id_to_char(id)
    }
    
    class BaseCharacters {
        +characters: str
        +punctuations: str
        +is_unique: bool
        +is_sorted: bool
        +_create_vocab()
    }
    
    class Graphemes {
        +characters: "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
        +punctuations: "!'(),-.:;? "
    }
    
    class IPAPhonemes {
        +characters: "iyɨʉɯuɪʏʊeøɘəɵɤoɛœɜɞʌɔæɐaɶɑɒᵻ..."
        +punctuations: "!'(),-.:;? "
    }
```

Sources: [TTS/tts/utils/text/characters.py:1-502]()

## 4. Tokenization

The `TTSTokenizer` class handles the conversion between text and token IDs:

```mermaid
flowchart TD
    subgraph "Tokenization Process"
        A["Input Text"] --> B["Text Cleaner"]
        B --> C{"Use Phonemes?"}
        C -->|"Yes"| D["Phonemizer"]
        C -->|"No"| E["Character Encoder"]
        D --> F["Add Blank (optional)"]
        E --> F
        F --> G["Add BOS/EOS (optional)"]
        G --> H["Token IDs"]
    end
```

The tokenizer supports:
- Text cleaning with configurable cleaners
- Phonemization (converting text to phonetic representations)
- Adding blank tokens between characters (for some models)
- Adding beginning-of-sequence and end-of-sequence tokens

```python
# Example tokenization process:
# 1. Clean text using selected cleaner
# 2. Convert to phonemes if use_phonemes is True
# 3. Encode characters to token IDs
# 4. Add blank tokens if needed
# 5. Add BOS/EOS tokens if enabled
```

Sources: [TTS/tts/utils/text/tokenizer.py:10-216](), [tests/text_tests/test_tokenizer.py:1-102]()

## 5. Phonemization

Phonemization converts text into phonetic representations, which can improve pronunciation accuracy. Coqui TTS supports multiple phonemization backends:

```mermaid
classDiagram
    BasePhonemizer <|-- ESpeak
    BasePhonemizer <|-- Gruut
    BasePhonemizer <|-- ZH_CN_Phonemizer
    BasePhonemizer <|-- JA_JP_Phonemizer
    BasePhonemizer <|-- BN_Phonemizer
    BasePhonemizer <|-- MultiPhonemizer
    
    class BasePhonemizer {
        +language: str
        +punctuations: str
        +keep_puncs: bool
        +phonemize(text, separator)
        +_phonemize(text, separator)*
    }
    
    class ESpeak {
        +backend: str
        +backend_version: str
        +phonemize_espeak(text, separator, tie)
        +supported_languages()
    }
    
    class MultiPhonemizer {
        +lang_to_phonemizer: Dict
        +phonemize(text, separator, language)
    }
```

The `MultiPhonemizer` can use different phonemizers for different languages, making it suitable for multilingual models.

Sources: [TTS/tts/utils/text/phonemizers/espeak_wrapper.py:1-266](), [TTS/tts/utils/text/phonemizers/gruut_wrapper.py:1-152](), [tests/text_tests/test_phonemizer.py:1-296]()

## 6. Punctuation Handling

The `Punctuation` class provides utilities to handle punctuation in the text:

```mermaid
flowchart TD
    subgraph "Punctuation Processing"
        A["Input Text with Punctuation"] --> B["Strip Punctuation"]
        A --> C["Strip to Restore"]
        C --> D["Processed Text"]
        C --> E["Punctuation Map"]
        D --> F["Further Processing"]
        F --> G["Processed Text"]
        G --> H["Restore Punctuation"]
        E --> H
        H --> I["Final Text with Punctuation"]
    end
```

This allows for:
- Removing punctuation from text
- Preserving punctuation information
- Restoring punctuation after processing

Sources: [TTS/tts/utils/text/punctuation.py:1-172](), [tests/text_tests/test_punctuation.py:1-39]()

## 7. Integration with TTS Models

The text processing components are integrated with the TTS model pipeline:

```mermaid
flowchart LR
    subgraph "TTS System"
        A["User Input"] --> B["Text Processing"]
        B --> C["TTS Model"]
        C --> D["Vocoder"]
        D --> E["Audio Output"]
    end
    
    subgraph "Text Processing Detail"
        B1["Text Cleaner"] --> B2["Phonemizer"]
        B2 --> B3["Tokenizer"]
    end
    
    B --- B1
```

The processed text is passed to the TTS model, which generates a mel-spectrogram that is then converted to audio by a vocoder.

Sources: [TTS/tts/utils/text/tokenizer.py:87-116]()

## 8. Language Support

Coqui TTS supports multiple languages through language-specific components:

| Language | Cleaners | Phonemizers |
|----------|----------|-------------|
| English | english_cleaners | ESpeak, Gruut |
| French | french_cleaners | ESpeak, Gruut |
| German | basic_german_cleaners | ESpeak, Gruut |
| Chinese | chinese_mandarin_cleaners | ZH_CN_Phonemizer |
| Japanese | - | JA_JP_Phonemizer |
| Turkish | basic_turkish_cleaners | ESpeak |
| Portuguese | portuguese_cleaners | ESpeak |
| Bangla | - | BN_Phonemizer |
| Multiple languages | multilingual_cleaners | MultiPhonemizer |

The `MultiPhonemizer` allows using different phonemizers for different languages:

```python
# Example configuration for multilingual phonemization:
lang_to_phonemizer_name = {
    "en": "espeak",
    "fr": "espeak",
    "de": "gruut",
    "zh-cn": "zh_cn_phonemizer"
}
phonemizer = MultiPhonemizer(lang_to_phonemizer_name)
```

Sources: [TTS/tts/utils/text/phonemizers/espeak_wrapper.py:211-233](), [TTS/tts/utils/text/cleaners.py:79-171](), [TTS/tts/utils/text/tokenizer.py:183-196]()

## 9. Customization

Text processing can be customized in several ways:

1. **Custom Character Sets**: Create a custom character class by inheriting from `BaseCharacters`
2. **Custom Cleaners**: Define new cleaner functions for specific needs
3. **Custom Phonemizers**: Implement a new phonemizer by inheriting from `BasePhonemizer`

These customizations can be applied through the configuration system:

```python
# Example configuration for a custom text processing setup
config.text_cleaner = "custom_cleaner_function"
config.use_phonemes = True
config.phonemizer = "espeak"
config.phoneme_language = "en-us"
```

Sources: [TTS/tts/utils/text/tokenizer.py:150-216]()

## 10. Common Usage Patterns

Here are typical usage patterns for the text processing components:

### Basic Text Cleaning:

```python
from TTS.tts.utils.text.cleaners import english_cleaners
cleaned_text = english_cleaners("This is an example: 123!")
# Result: "this is an example one hundred twenty three"
```

### Text to Phonemes:

```python
from TTS.tts.utils.text.phonemizers import ESpeak
phonemizer = ESpeak(language="en-us")
phonemes = phonemizer.phonemize("Hello world!", separator="|")
# Result: "h|ə|l|ˈoʊ| |w|ˈɜː|l|d!"
```

### Full Tokenization:

```python
from TTS.tts.utils.text.tokenizer import TTSTokenizer
from TTS.tts.utils.text.characters import Graphemes
tokenizer = TTSTokenizer(use_phonemes=False, characters=Graphemes())
token_ids = tokenizer.text_to_ids("Hello world!")
text_back = tokenizer.ids_to_text(token_ids)
# text_back should equal "Hello world!"
```

Sources: [tests/text_tests/test_tokenizer.py:18-24](), [tests/text_tests/test_phonemizer.py:59-69]()

## 11. Implementation Details

The text processing system is designed with flexibility and extensibility in mind:

- **Base Classes**: `BasePhonemizer`, `BaseCharacters`, and `BaseVocabulary` provide common interfaces
- **Factory Pattern**: `TTSTokenizer.init_from_config()` creates appropriate tokenizers based on configuration
- **Strategy Pattern**: Different cleaning and phonemization strategies can be selected at runtime
- **Composition**: The system composes multiple processing steps rather than having monolithic processing

This design allows for easy adaptation to new languages and requirements.

Sources: [TTS/tts/utils/text/tokenizer.py:150-216](), [TTS/tts/utils/text/characters.py:321-334]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/tts/configs/align_tts_config.py](TTS/tts/configs/align_tts_config.py)
- [TTS/tts/configs/fast_pitch_config.py](TTS/tts/configs/fast_pitch_config.py)
- [TTS/tts/configs/fast_speech_config.py](TTS/tts/configs/fast_speech_config.py)
- [TTS/tts/configs/glow_tts_config.py](TTS/tts/configs/glow_tts_config.py)
- [TTS/tts/configs/shared_configs.py](TTS/tts/configs/shared_configs.py)
- [TTS/tts/configs/speedy_speech_config.py](TTS/tts/configs/speedy_speech_config.py)
- [TTS/tts/configs/tacotron2_config.py](TTS/tts/configs/tacotron2_config.py)
- [TTS/tts/configs/tacotron_config.py](TTS/tts/configs/tacotron_config.py)
- [TTS/tts/layers/__init__.py](TTS/tts/layers/__init__.py)
- [TTS/tts/models/forward_tts.py](TTS/tts/models/forward_tts.py)
- [TTS/tts/utils/visual.py](TTS/tts/utils/visual.py)
- [tests/data_tests/test_samplers.py](tests/data_tests/test_samplers.py)

</details>



The Coqui TTS configuration system provides a structured way to define, validate, and manage parameters for TTS models, training processes, and inference. It uses a hierarchy of configuration classes built on Python's dataclasses and the Coqpit library to ensure type safety and parameter validation. This document describes the structure and usage of the configuration system.

For information about model-specific configurations, see [Model Architectures](#4).

## Configuration Structure and Hierarchy

The configuration system in Coqui TTS follows a hierarchical structure, with base configuration classes providing common parameters and model-specific configuration classes extending them with specialized parameters.

```mermaid
classDiagram
    class Coqpit {
        +check_values()
    }
    
    class BaseDatasetConfig {
        +formatter: str
        +path: str
        +meta_file_train: str
        +language: str
    }
    
    class BaseAudioConfig {
        +sample_rate: int
        +fft_size: int
        +win_length: int
        +hop_length: int
        +num_mels: int
    }
    
    class BaseTrainingConfig {
        +batch_size: int
        +eval_batch_size: int
        +num_epochs: int
        +run_eval: bool
    }
    
    class BaseTTSConfig {
        +audio: BaseAudioConfig
        +datasets: List[BaseDatasetConfig]
        +optimizer: str
        +characters: CharactersConfig
        +batch_group_size: int
        +use_phonemes: bool
    }
    
    class ModelSpecificConfig {
        +model: str
        +model_args: object
        +model_params: dict
    }
    
    Coqpit <|-- BaseDatasetConfig
    Coqpit <|-- BaseAudioConfig
    Coqpit <|-- BaseTrainingConfig
    BaseTrainingConfig <|-- BaseTTSConfig
    BaseTTSConfig <|-- ModelSpecificConfig
```

Sources: [TTS/tts/configs/shared_configs.py:155-345]()

The configuration hierarchy follows this pattern:
1. **Coqpit** - Base validation class from the Coqpit library
2. **Base configs** - Foundational configuration classes with common parameters
3. **TTS-specific configs** - Configurations for TTS functionality
4. **Model-specific configs** - Parameters unique to specific model architectures

### Key Configuration Components

Coqui TTS configuration system includes several specialized configuration components:

```mermaid
graph TD
    subgraph "Configuration Components"
        BaseTTSConfig["BaseTTSConfig"]
        
        BaseTTSConfig --> AudioConfig["AudioConfig<br>- Sample rate<br>- FFT parameters<br>- Mel parameters"]
        BaseTTSConfig --> DatasetConfig["DatasetConfig<br>- Dataset path<br>- Meta files<br>- Text cleaner"]
        BaseTTSConfig --> CharactersConfig["CharactersConfig<br>- Character set<br>- Phonemes<br>- Special tokens"]
        BaseTTSConfig --> TrainingConfig["TrainingConfig<br>- Optimizer<br>- Learning rate<br>- Batch size"]
        
        ModelConfig["Model-Specific Config<br>(TacotronConfig, GlowTTSConfig, etc.)"] --> BaseTTSConfig
        ModelConfig --> ModelArgs["Model Arguments<br>(ForwardTTSArgs, AlignTTSArgs, etc.)"]
    end
```

Sources: 
- [TTS/tts/configs/shared_configs.py:95-152]()
- [TTS/tts/configs/shared_configs.py:155-345]()
- [TTS/tts/configs/tacotron_config.py:7-214]()

## Model-Specific Configurations

Each model type in Coqui TTS has its own configuration class that extends the base classes with parameters specific to that model architecture. 

```mermaid
classDiagram
    class BaseTTSConfig {
        +audio: BaseAudioConfig
        +datasets: List[BaseDatasetConfig]
        +optimizer: str
        +characters: CharactersConfig
    }
    
    class TacotronConfig {
        +model: str = "tacotron"
        +r: int
        +attention_type: str
        +stopnet: bool
    }
    
    class GlowTTSConfig {
        +model: str = "glow_tts"
        +encoder_type: str
        +num_flow_blocks_dec: int
        +inference_noise_scale: float
    }
    
    class FastPitchConfig {
        +model: str = "fast_pitch"
        +base_model: str = "forward_tts"
        +model_args: ForwardTTSArgs
    }
    
    class SpeedySpeechConfig {
        +model: str = "speedy_speech"
        +base_model: str = "forward_tts"
        +model_args: ForwardTTSArgs
    }
    
    class FastSpeechConfig {
        +model: str = "fast_speech"
        +base_model: str = "forward_tts"
        +model_args: ForwardTTSArgs
    }
    
    class AlignTTSConfig {
        +model: str = "align_tts"
        +model_args: AlignTTSArgs
        +phase_start_steps: List[int]
    }
    
    BaseTTSConfig <|-- TacotronConfig
    BaseTTSConfig <|-- GlowTTSConfig
    BaseTTSConfig <|-- FastPitchConfig
    BaseTTSConfig <|-- SpeedySpeechConfig
    BaseTTSConfig <|-- FastSpeechConfig
    BaseTTSConfig <|-- AlignTTSConfig
```

Sources:
- [TTS/tts/configs/tacotron_config.py:7-235]()
- [TTS/tts/configs/tacotron2_config.py:1-22]()
- [TTS/tts/configs/glow_tts_config.py:7-182]()
- [TTS/tts/configs/fast_pitch_config.py:8-183]()
- [TTS/tts/configs/speedy_speech_config.py:8-194]()
- [TTS/tts/configs/fast_speech_config.py:8-177]()
- [TTS/tts/configs/align_tts_config.py:8-107]()

### Model Arguments

Some model architectures have additional argument classes that define model structure parameters. For example, the Forward TTS models (like FastPitch, SpeedySpeech, and FastSpeech) use `ForwardTTSArgs` to define common architectural parameters.

```mermaid
classDiagram
    class Coqpit {
        +check_values()
    }
    
    class ForwardTTSArgs {
        +hidden_channels: int
        +encoder_type: str
        +encoder_params: dict
        +decoder_type: str
        +decoder_params: dict
        +use_pitch: bool
        +use_energy: bool
    }
    
    class AlignTTSArgs {
        +hidden_channels: int
        +encoder_type: str
        +encoder_params: dict
        +decoder_type: str
        +decoder_params: dict
    }
    
    Coqpit <|-- ForwardTTSArgs
    Coqpit <|-- AlignTTSArgs
```

Sources:
- [TTS/tts/models/forward_tts.py:22-169]()

## Using the Configuration System

The configuration system is used to define all parameters needed to initialize, train, and run TTS models. Here's how configuration objects are typically used:

### Configuration Flow

```mermaid
flowchart LR
    subgraph "Configuration Creation and Usage"
        direction TB
        Config["Create Config Object"] --> Customize["Customize Parameters"]
        Customize --> Validate["Validate Configuration"]
        Validate --> Initialize["Initialize Model"]
        Initialize --> Train["Train Model"]
        Initialize --> Inference["Run Inference"]
    end
```

### Example Configuration Workflow

1. **Create a configuration object** for the desired model type
2. **Customize parameters** specific to your use case
3. **Initialize the model** using the configuration
4. **Train or run inference** with the configured model

## Configuration Parameters

Configuration parameters can be categorized into several groups:

### Audio Processing Parameters

Audio processing parameters define how audio data is preprocessed, analyzed, and generated.

| Parameter | Description | Default |
|-----------|-------------|---------|
| sample_rate | Audio sampling rate in Hz | 22050 |
| fft_size | Size of FFT window | 1024 |
| win_length | Window length for STFT | 1024 |
| hop_length | Hop length for STFT | 256 |
| num_mels | Number of mel spectrogram channels | 80 |
| mel_fmin | Minimum frequency for mel filter | 0 |
| mel_fmax | Maximum frequency for mel filter | 8000 |

Sources: [TTS/tts/configs/shared_configs.py:155-345]()

### Text Processing Parameters

Text processing parameters control how text is preprocessed and converted into model inputs.

| Parameter | Description | Default |
|-----------|-------------|---------|
| use_phonemes | Enable phoneme-based processing | False |
| phonemizer | Phonemizer to use | None |
| phoneme_language | Language for phonemization | None |
| text_cleaner | Text cleaning method | None |
| enable_eos_bos_chars | Add beginning/end of sentence tokens | False |
| characters | Characters configuration | None |

Sources: [TTS/tts/configs/shared_configs.py:155-345]()

### Training Parameters

Training parameters control the optimization process and training procedure.

| Parameter | Description | Default |
|-----------|-------------|---------|
| batch_size | Batch size for training | Varies |
| grad_clip | Gradient clipping threshold | Varies |
| lr | Learning rate | Varies |
| optimizer | Optimizer name | "radam" |
| optimizer_params | Optimizer parameters | {"betas": [0.9, 0.998]} |
| lr_scheduler | Learning rate scheduler | Varies |
| lr_scheduler_params | Scheduler parameters | Varies |
| num_epochs | Number of training epochs | Varies |

Sources: 
- [TTS/tts/configs/shared_configs.py:155-345]()
- [TTS/tts/configs/tacotron_config.py:195-202]()
- [TTS/tts/configs/glow_tts_config.py:161-166]()

### Loss Function Parameters

Different models use different loss functions, and the configuration system allows setting their weights.

| Model | Loss Parameters |
|-------|----------------|
| Tacotron | decoder_loss_alpha, postnet_loss_alpha, postnet_diff_spec_alpha, decoder_diff_spec_alpha, decoder_ssim_alpha, postnet_ssim_alpha, ga_alpha |
| FastPitch | spec_loss_alpha, ssim_loss_alpha, pitch_loss_alpha, dur_loss_alpha |
| GlowTTS | None (uses negative log-likelihood) |
| AlignTTS | ssim_alpha, spec_loss_alpha, dur_loss_alpha, mdn_alpha |

Sources:
- [TTS/tts/configs/tacotron_config.py:205-212]()
- [TTS/tts/configs/fast_pitch_config.py:134-144]()
- [TTS/tts/configs/align_tts_config.py:75-78]()

## Parameter Validation

The configuration system includes validation mechanisms to ensure that parameters are within acceptable ranges and constraints. Validation is performed using the `check_values()` method defined in each configuration class.

For example, the `GSTConfig` validation checks:

```python
def check_values(self):
    """Check config fields"""
    c = asdict(self)
    super().check_values()
    check_argument("gst_style_input_weights", c, restricted=False)
    check_argument("gst_style_input_wav", c, restricted=False)
    check_argument("gst_embedding_dim", c, restricted=True, min_val=0, max_val=1000)
    check_argument("gst_use_speaker_embedding", c, restricted=False)
    check_argument("gst_num_heads", c, restricted=True, min_val=2, max_val=10)
    check_argument("gst_num_style_tokens", c, restricted=True, min_val=1, max_val=1000)
```

Sources: [TTS/tts/configs/shared_configs.py:37-48]()

## Multi-Speaker Configuration

For multi-speaker models, additional configuration parameters are provided:

| Parameter | Description | Default |
|-----------|-------------|---------|
| num_speakers | Number of speakers in the dataset | 0 |
| use_speaker_embedding | Enable speaker embeddings | False |
| speakers_file | Path to speakers mapping file | None |
| use_d_vector_file | Use external speaker embeddings | False |
| d_vector_file | Path to d-vectors file | None |
| d_vector_dim | Dimension of d-vectors | 0 |

Sources:
- [TTS/tts/configs/tacotron_config.py:187-193]()
- [TTS/tts/configs/fast_pitch_config.py:118-124]()
- [TTS/tts/configs/glow_tts_config.py:154-158]()

## Advanced Configuration: Weighted Samplers

The configuration system allows for customized data sampling strategies to improve training stability and performance:

```mermaid
flowchart TD
    subgraph "Weighted Sampling Configuration"
        DatasetConfig["Dataset Configuration"] --> SamplerConfig["Sampler Configuration"]
        
        SamplerConfig --> SpeakerSampler["Speaker-Weighted Sampler<br>use_speaker_weighted_sampler: bool<br>speaker_weighted_sampler_alpha: float"]
        SamplerConfig --> LanguageSampler["Language-Weighted Sampler<br>use_language_weighted_sampler: bool<br>language_weighted_sampler_alpha: float"]
        SamplerConfig --> LengthSampler["Length-Weighted Sampler<br>use_length_weighted_sampler: bool<br>length_weighted_sampler_alpha: float"]
    end
```

Sources:
- [TTS/tts/configs/shared_configs.py:328-343]()
- [tests/data_tests/test_samplers.py:10-164]()

## Model-Specific Configuration Examples

### Tacotron Configuration

```python
from TTS.tts.configs.tacotron_config import TacotronConfig

config = TacotronConfig()
config.use_gst = True  # Enable Global Style Tokens
config.gst = GSTConfig(gst_embedding_dim=256, gst_num_heads=4)
config.r = 2  # Reduction factor for faster inference
config.attention_type = "forward"  # Use forward attention for better alignment
```

Sources: [TTS/tts/configs/tacotron_config.py:7-235]()

### GlowTTS Configuration

```python
from TTS.tts.configs.glow_tts_config import GlowTTSConfig

config = GlowTTSConfig()
config.encoder_type = "rel_pos_transformer"
config.num_flow_blocks_dec = 12
config.inference_noise_scale = 0.33  # Controls randomness in output
```

Sources: [TTS/tts/configs/glow_tts_config.py:7-182]()

### FastPitch Configuration

```python
from TTS.tts.configs.fast_pitch_config import FastPitchConfig

config = FastPitchConfig()
config.model_args.use_pitch = True  # Enable pitch prediction
config.model_args.hidden_channels = 384  # Set hidden dimensions
config.use_ssim_loss = True  # Enable structural similarity loss
```

Sources: [TTS/tts/configs/fast_pitch_config.py:8-183]()

## Visualization-Related Parameters

The configuration system also includes parameters for visualizing model outputs during training and inference:

| Parameter | Description | Default |
|-----------|-------------|---------|
| test_sentences | Sample sentences for testing | List of 5 test sentences |
| test_sentences_file | Path to file with test sentences | "" |
| plot_attn | Plot attention weights | False (varies by model) |
| plot_spec | Plot spectrograms | False (varies by model) |

These parameters control the generation of visualizations like spectrograms, alignments, and pitch/energy plots.

Sources:
- [TTS/tts/configs/shared_configs.py:334-335]()
- [TTS/tts/utils/visual.py:11-239]()

## Conclusion

The Coqui TTS configuration system provides a comprehensive framework for defining, validating, and managing parameters for TTS models and their training. By using a hierarchical structure of dataclasses and the Coqpit library, it ensures type safety and parameter validation while providing flexibility for customization.

When developing with Coqui TTS, understanding the configuration system is essential for properly setting up models, configuring training processes, and running inference with appropriate parameters.

---

# Page: Datasets

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/VERSION](TTS/VERSION)
- [TTS/__init__.py](TTS/__init__.py)
- [TTS/bin/compute_embeddings.py](TTS/bin/compute_embeddings.py)
- [TTS/bin/find_unique_chars.py](TTS/bin/find_unique_chars.py)
- [docs/source/tts_datasets.md](docs/source/tts_datasets.md)
- [notebooks/dataset_analysis/AnalyzeDataset.ipynb](notebooks/dataset_analysis/AnalyzeDataset.ipynb)
- [notebooks/dataset_analysis/PhonemeCoverage.ipynb](notebooks/dataset_analysis/PhonemeCoverage.ipynb)
- [tests/data_tests/test_dataset_formatters.py](tests/data_tests/test_dataset_formatters.py)

</details>



## Introduction

This document provides comprehensive information about datasets in the Coqui TTS system - how they are configured, loaded, formatted, and processed for training and evaluating text-to-speech models. Datasets are a critical component of the TTS system, providing the speech data necessary for training models to generate natural-sounding speech.

For information about training on these datasets, see [Training System](#5).

## Dataset Architecture

Datasets in Coqui TTS are organized through a flexible formatting system that standardizes different dataset structures into a common format for model training and evaluation. The dataset system interfaces with the training pipeline to provide batched data for model training.

```mermaid
graph TD
    subgraph "Dataset System"
        DC["BaseDatasetConfig"] --> DF["Dataset Formatters"]
        DF --> DL["load_tts_samples()"]
        DL --> DS["Dataset Classes"]
        TP["Text Processing"] --> DS
        AP["Audio Processing"] --> DS
    end
    
    subgraph "External Data"
        RAW["Audio Files"] --> DF
        META["Metadata Files"] --> DF
    end
    
    subgraph "Training System"
        DS --> TR["Training Loop"]
    end
```

Sources: `TTS/bin/compute_embeddings.py`, `notebooks/dataset_analysis/AnalyzeDataset.ipynb`

## Dataset Loading Process

The dataset loading process in Coqui TTS follows a pipeline that converts raw dataset files into training-ready samples:

```mermaid
flowchart TD
    subgraph "Dataset Loading Process"
        CONFIG["Dataset Configuration"] --> LOAD["load_tts_samples()"]
        LOAD --> FORMATTER["Apply Dataset Formatter"]
        FORMATTER --> SAMPLES["Raw Samples"]
        SAMPLES --> SPLIT["Train/Eval Split"]
        SPLIT --> TRAIN["Training Samples"]
        SPLIT --> EVAL["Evaluation Samples"]
    end
    
    subgraph "Sample Format"
        ITEM["Sample Dictionary"] 
        TEXT["text: transcription"] --> ITEM
        AUDIO["audio_file: path to wav"] --> ITEM
        SPEAKER["speaker_name: speaker id"] --> ITEM
        UNIQUE["audio_unique_name: unique identifier"] --> ITEM
    end
```

Sources: `TTS/bin/compute_embeddings.py:33-49`, `TTS/bin/find_unique_chars.py:26-28`

## Dataset Configuration

Datasets are configured using the `BaseDatasetConfig` class, which specifies all the information needed to load and process a dataset:

```mermaid
classDiagram
    class BaseDatasetConfig {
        +formatter: str
        +dataset_name: str
        +path: str
        +meta_file_train: str
        +meta_file_val: str
        +language: str
    }
```

An example configuration:

```python
dataset_config = BaseDatasetConfig(
    formatter="ljspeech",
    dataset_name="LJSpeech-1.1",
    path="/path/to/LJSpeech-1.1/",
    meta_file_train="metadata.csv"
)
```

To load samples from this configuration:

```python
train_samples, eval_samples = load_tts_samples(dataset_config, eval_split=True)
```

Sources: `TTS/bin/compute_embeddings.py:32-44`, `notebooks/dataset_analysis/AnalyzeDataset.ipynb:46-49`

## Supported Dataset Formatters

Coqui TTS provides formatters for various dataset layouts. Each formatter converts a specific dataset structure into a standardized format used by the training pipeline. The formatter system makes it easy to integrate new datasets with minimal code.

Each formatter creates a list of dictionaries with at least:
- `text`: The text transcription
- `audio_file`: Path to the audio file
- `speaker_name`: Speaker identifier (for multi-speaker datasets)
- `audio_unique_name`: Unique identifier for each audio sample

Custom formatters can be created by following this pattern:

```python
def custom_formatter(root_path, meta_file, **kwargs):
    items = []
    # Process dataset-specific files
    # Create standardized items
    items.append({
        "text": text,
        "audio_file": audio_path,
        "speaker_name": speaker,
        "audio_unique_name": f"{dataset_name}#{audio_path}"
    })
    return items
```

Sources: `tests/data_tests/test_dataset_formatters.py:8-17`, `notebooks/dataset_analysis/AnalyzeDataset.ipynb:58-68`

## Dataset Analysis Tools

Coqui TTS includes utilities for analyzing datasets to ensure they have good characteristics for training TTS models:

### Text and Audio Statistics

The `AnalyzeDataset.ipynb` notebook provides tools to analyze:
- Text length distribution
- Audio duration statistics
- Text-duration correlation
- Word frequencies
- Outlier detection

This analysis helps identify potential issues in the dataset, such as incorrect alignments or unusual durations.

### Phoneme Coverage Analysis

The `PhonemeCoverage.ipynb` notebook analyzes phoneme distribution in a dataset, which is important for ensuring good coverage of all sounds in a language:

```python
# Example from the notebook
s = ""
phonemeString = s.join(phonemes)
d = {}
collections._count_elements(d, phonemeString)
sorted_d = dict(sorted(d.items(), key=operator.itemgetter(1), reverse=True))
```

The notebook generates visualizations showing the distribution of phonemes in your dataset, allowing you to identify potentially under-represented phonemes.

Sources: `notebooks/dataset_analysis/AnalyzeDataset.ipynb:135-190`, `notebooks/dataset_analysis/PhonemeCoverage.ipynb:158-172`

## Computing Speaker Embeddings

For multi-speaker TTS models, Coqui TTS provides a utility to compute speaker embeddings from a dataset:

```bash
python TTS/bin/compute_embeddings.py \
    --model_path speaker_encoder_model.pth \
    --config_path speaker_encoder_config.json \
    --config_dataset_path dataset_config.json \
    --output_path speakers.pth
```

This utility processes all audio files in a dataset and generates embeddings that represent the voice characteristics of each speaker, which can be used for voice cloning or speaker adaptation.

The embeddings are saved as a dictionary mapping unique audio identifiers to their speaker embeddings:

```python
speaker_mapping[embedding_key] = {}
speaker_mapping[embedding_key]["name"] = class_name
speaker_mapping[embedding_key]["embedding"] = embedd
```

Sources: `TTS/bin/compute_embeddings.py:15-97`

## Compatible Public Datasets

The following public datasets are known to work well with Coqui TTS:

| Dataset | Language | Description |
|---------|----------|-------------|
| [LJ Speech](https://keithito.com/LJ-Speech-Dataset/) | English | Single female speaker, ~24 hours |
| [Nancy](http://www.cstr.ed.ac.uk/projects/blizzard/2011/lessac_blizzard2011/) | English | Single speaker, high quality |
| [TWEB](https://www.kaggle.com/bryanpark/the-world-english-bible-speech-dataset) | English | Single speaker, audio book | 
| [LibriTTS](https://openslr.org/60/) | English | Multi-speaker, cleaned subset of LibriSpeech |
| [VCTK](https://datashare.ed.ac.uk/handle/10283/2950) | English | ~110 speakers with various accents |
| [M-AI-Labs](http://www.caito.de/2019/01/the-m-ailabs-speech-dataset/) | Multilingual | Various speakers and languages |
| [Thorsten OGVD](https://github.com/thorstenMueller/deep-learning-german-tts) | German | Single male speaker |
| [Kokoro](https://www.kaggle.com/kaiida/kokoro-speech-dataset-v11-small/version/1) | Japanese | Female speaker |
| [LADA](https://github.com/egorsmkv/ukrainian-tts-datasets/tree/main/lada) | Ukrainian | Female speaker |

Sources: `docs/source/tts_datasets.md:1-17`

## Creating Custom Datasets

To create a custom dataset for Coqui TTS:

1. Organize your audio files (preferably WAV format with 22050Hz sampling rate)
2. Create a metadata file that maps audio files to their transcriptions
3. Implement a custom formatter if needed, or use one of the existing formatters
4. Configure the dataset using `BaseDatasetConfig`

Example metadata format (LJSpeech style):
```
file1|The transcription for file one.
file2|Another transcription example.
```

Sources: `notebooks/dataset_analysis/AnalyzeDataset.ipynb:58-68`

## Finding Unique Characters in a Dataset

The `find_unique_chars.py` script allows you to analyze the character distribution in your dataset:

```bash
python TTS/bin/find_unique_chars.py --config_path config.json
```

This script:
1. Loads all text from the dataset
2. Finds all unique characters
3. Reports on character distributions (all characters, lowercase, etc.)

The output helps ensure your dataset covers all necessary characters for the target language.

Sources: `TTS/bin/find_unique_chars.py:9-45`

## What Makes a Good Dataset

For training high-quality TTS models, a dataset should have:

1. **Consistent audio quality**: Professional recording setup, minimal background noise
2. **Professional voice talent**: Clear pronunciation and consistent speaking style
3. **Good phoneme coverage**: All phonemes in the target language should be well-represented
4. **Appropriate length**: Typically 10+ hours for single-speaker models
5. **Accurate transcriptions**: Text should exactly match the audio content
6. **Balanced sentence lengths**: Mix of short, medium, and long sentences
7. **Varied prosody**: Natural variation in intonation, stress, and rhythm

The analysis tools mentioned above can help determine if your dataset meets these criteria.

Sources: `notebooks/dataset_analysis/PhonemeCoverage.ipynb:9-26`

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pypi-release.yml](.github/workflows/pypi-release.yml)
- [TTS/tts/utils/managers.py](TTS/tts/utils/managers.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tests/tts_tests/test_speedy_speech_train.py](tests/tts_tests/test_speedy_speech_train.py)
- [tests/tts_tests/test_tacotron2_d-vectors_train.py](tests/tts_tests/test_tacotron2_d-vectors_train.py)
- [tests/tts_tests/test_tacotron2_speaker_emb_train.py](tests/tts_tests/test_tacotron2_speaker_emb_train.py)
- [tests/tts_tests/test_tacotron2_train.py](tests/tts_tests/test_tacotron2_train.py)
- [tests/tts_tests/test_tacotron_train.py](tests/tts_tests/test_tacotron_train.py)
- [tests/tts_tests/test_vits_d-vectors_train.py](tests/tts_tests/test_vits_d-vectors_train.py)
- [tests/tts_tests/test_vits_multilingual_speaker_emb_train.py](tests/tts_tests/test_vits_multilingual_speaker_emb_train.py)
- [tests/tts_tests/test_vits_speaker_emb_train.py](tests/tts_tests/test_vits_speaker_emb_train.py)
- [tests/tts_tests/test_vits_train.py](tests/tts_tests/test_vits_train.py)

</details>



This guide is intended for developers who want to contribute to the Coqui TTS repository. It covers setting up a development environment, understanding the codebase structure, testing your changes, and contributing to the project. For information on using TTS models or APIs, please refer to the [Introduction](#1) or [API Overview](#3.1).

## Setting Up Development Environment

### Prerequisites

- Python 3.9, 3.10, or 3.11 (Python 3.12 is not supported yet)
- Git
- C compiler for Cython extensions

### Installation for Development

```bash
# Clone the repository
git clone https://github.com/coqui-ai/TTS.git
cd TTS

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows, use venv\Scripts\activate

# Install in development mode with dev dependencies
pip install -e ".[dev]"
```

This installs the package in "editable" mode with all development dependencies, allowing you to modify the code without reinstalling.

Sources: [setup.py:35-36](), [requirements.txt:1-57]()

## Repository Structure

### Code Organization

```mermaid
graph TD
    subgraph "Repository Structure"
        Main["TTS Repository"]
        Main --> Code["TTS Package"]
        Main --> Tests["tests/"]
        Main --> Docs["docs/"]
        Main --> Examples["examples/"]
        
        Code --> Bin["bin/ (CLI tools)"]
        Code --> TTSCore["tts/ (Core TTS models)"]
        Code --> Vocoder["vocoder/ (Audio generators)"]
        Code --> Encoder["encoder/ (Speaker encoders)"]
        Code --> Utils["utils/ (Common utilities)"]
        Code --> Server["server/ (Web server)"]
        
        TTSCore --> Models["models/ (Model implementations)"]
        TTSCore --> Layers["layers/ (Neural network layers)"]
        TTSCore --> TTSUtils["utils/ (TTS utilities)"]
        TTSCore --> Datasets["datasets/ (Data loaders)"]
        
        Tests --> TTSTests["tts_tests/ (TTS model tests)"]
        Tests --> VocoderTests["vocoder_tests/ (Vocoder tests)"]
        Tests --> EncoderTests["encoder_tests/ (Encoder tests)"]
    end
```

The repository follows a modular structure where different components are organized into separate packages. The core TTS functionality is in the `TTS/tts/` directory, with supporting components like vocoders and encoders in their respective directories.

Key files:
- `setup.py`: Package metadata and build configuration
- `pyproject.toml`: Build system requirements and tool configurations
- `TTS/VERSION`: Current version number
- `requirements.txt`: Core dependencies
- `requirements.dev.txt`: Development dependencies

Sources: [setup.py:80-141]()

## Build System

### Package Configuration

The package uses setuptools with Cython extensions for performance-critical components:

```mermaid
graph LR
    subgraph "Build System Components"
        Setup["setup.py"]
        PyProject["pyproject.toml"]
        Version["TTS/VERSION"]
        Requirements["requirements.txt"]
        
        Setup --> Version["Reads version"]
        Setup --> Requirements["Includes dependencies"]
        Setup --> Cython["Builds Cython extensions"]
        Setup --> EntryPoints["Defines CLI entry points"]
        
        PyProject --> BuildReqs["Build requirements"]
        PyProject --> ToolConfig["Tool configurations"]
    end
```

The build system compiles Cython extensions for performance-critical algorithms and defines entry points for command-line tools like `tts` and `tts-server`.

Sources: [setup.py:74-79](), [setup.py:120-121](), [pyproject.toml:1-20]()

## Testing Framework

### Running Tests

To run tests:

```bash
# Run all tests
python -m unittest discover tests

# Run specific test file
python -m unittest tests/tts_tests/test_tacotron2_train.py
```

### Test Structure

```mermaid
graph TD
    subgraph "Testing Workflow"
        Config["1. Create Model Configuration"] --> 
        Train["2. Train for One Epoch"] -->
        Checkpoint["3. Save Checkpoint"] -->
        Inference["4. Run Inference"] -->
        Continue["5. Test Continued Training"]
    end
```

Tests for TTS models typically:
1. Create a model configuration
2. Train the model for one epoch
3. Save and load checkpoints
4. Run inference with the trained model
5. Continue training from the checkpoint

Example test files demonstrate this pattern for different models (Tacotron2, VITS, etc.).

Sources: [tests/tts_tests/test_tacotron2_train.py:38-72](), [tests/tts_tests/test_vits_train.py:37-71]()

## Contribution Workflow

```mermaid
graph LR
    subgraph "Contribution Process"
        Fork["Fork Repository"] --> Clone["Clone Locally"]
        Clone --> Branch["Create Branch"]
        Branch --> Code["Write Code & Tests"]
        Code --> Test["Run Tests"]
        Test --> Format["Format Code"]
        Format --> PR["Create Pull Request"]
        PR --> Review["Code Review"]
        Review --> Merge["Merge to Main"]
    end
```

### Code Style

The project uses:
- Black for code formatting (line length: 120)
- isort for import sorting
- flake8 for linting

Run these before submitting code:

```bash
black TTS tests
isort TTS tests
flake8 TTS tests
```

Sources: [pyproject.toml:10-20]()

## Release Process

Coqui TTS uses GitHub Actions for automated releases to PyPI:

```mermaid
graph TD
    subgraph "Release Workflow"
        Version["1. Update Version in TTS/VERSION"] --> 
        Tag["2. Create Git Tag (v{version})"] -->
        Push["3. Push Tag to GitHub"] -->
        Actions["4. GitHub Actions Workflow"] -->
        Build["5. Build Package Distributions"] -->
        Upload["6. Upload to PyPI"]
    end
```

The release process:
1. Update version in `TTS/VERSION`
2. Create and push a tag with format `v{version}`
3. GitHub Actions workflow:
   - Verifies the tag matches the version
   - Builds source and wheel distributions for Python 3.9, 3.10, and 3.11
   - Uploads distributions to PyPI

Sources: [.github/workflows/pypi-release.yml:1-94]()

## Embedding Manager Development

If you're working on the embedding system (for speaker or language embeddings):

The `EmbeddingManager` class handles loading, saving, and computing embeddings:

```mermaid
graph TD
    subgraph "EmbeddingManager Structure"
        EmbedManager["EmbeddingManager"]
        EmbedManager --> LoadFile["load_embeddings_from_file"]
        EmbedManager --> SaveFile["save_embeddings_to_file"]
        EmbedManager --> Compute["compute_embedding_from_clip"]
        EmbedManager --> GetEmbed["get_embedding_by_clip"]
        EmbedManager --> GetMean["get_mean_embedding"]
        
        LoadFile --> Embeddings["self.embeddings (by clip)"]
        LoadFile --> EmbedByName["self.embeddings_by_names (by speaker)"]
        
        Compute --> Encoder["self.encoder.compute_embedding()"]
    end
```

The embedding system supports:
- Loading embeddings from single or multiple files
- Computing embeddings from audio clips
- Getting embeddings by clip ID or speaker name
- Computing mean embeddings for a speaker

Sources: [TTS/tts/utils/managers.py:109-383]()

## Model Testing Patterns

When writing tests for a new model:

```python
# 1. Create a model configuration
config = ModelConfig(
    batch_size=8,
    text_cleaner="english_cleaners",
    use_phonemes=True,
    phoneme_language="en-us",
    epochs=1,
    run_eval=True
)

# 2. Save the configuration
config.save_json(config_path)

# 3. Train the model
command_train = f"python TTS/bin/train_tts.py --config_path {config_path}"
run_cli(command_train)

# 4. Find the checkpoint
continue_path = max(glob.glob(os.path.join(output_path, "*/")), key=os.path.getmtime)
continue_config_path = os.path.join(continue_path, "config.json")
continue_restore_path, _ = get_last_checkpoint(continue_path)

# 5. Run inference
inference_command = f"tts --text 'This is a test.' --config_path {continue_config_path} --model_path {continue_restore_path}"
run_cli(inference_command)

# 6. Continue training
command_train = f"python TTS/bin/train_tts.py --continue_path {continue_path}"
run_cli(command_train)
```

This pattern ensures your model can be trained, saved, loaded, and used for inference.

Sources: [tests/tts_tests/test_vits_train.py:15-72](), [tests/tts_tests/test_tacotron2_train.py:14-72]()

## Best Practices

1. **Documentation**: Add docstrings to classes and functions, with type hints for parameters.

2. **Testing**: Write tests for new features, covering both happy paths and edge cases.

3. **Compatibility**: Maintain backward compatibility with existing model checkpoints.

4. **Performance**: Use Cython for performance-critical code; profile before and after changes.

5. **Code Style**: Follow the established style with Black, isort, and flake8.

6. **Versioning**: Follow semantic versioning (MAJOR.MINOR.PATCH) when updating version numbers.

Sources: [setup.py:25-37](), [setup.py:122-139]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pypi-release.yml](.github/workflows/pypi-release.yml)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document details the build system for Coqui TTS, explaining how the codebase is packaged, built, installed, and distributed. This page focuses on the technical aspects of the build pipeline and package management. For information about training TTS models, see [Training System](#5).

## 1. Overview

The Coqui TTS build system is based on Python's setuptools with additional tooling for handling Cython extensions, dependency management, and automated releases to PyPI. The system is designed to ensure compatibility across multiple Python versions (3.9-3.11) while maintaining a consistent package structure.

```mermaid
flowchart TD
    subgraph "Build Input Files"
        setup["setup.py"]
        pyproject["pyproject.toml"]
        reqs["requirements.txt"]
        version["TTS/VERSION"]
        code["Source Code"]
        cython["Cython Extensions"]
    end

    subgraph "Build Process"
        deps["Install Build Dependencies"]
        compile["Compile Cython Extensions"]
        pkgbuild["Build Package"]
        wheel["Generate Wheels"]
        sdist["Generate Source Distribution"]
    end

    subgraph "Outputs"
        pkg["Installable Package"]
        pypi["PyPI Release"]
        cli["CLI Tools (tts, tts-server)"]
    end

    setup --> deps
    pyproject --> deps
    reqs --> deps
    
    deps --> compile
    cython --> compile
    
    compile --> pkgbuild
    code --> pkgbuild
    version --> pkgbuild
    
    pkgbuild --> wheel
    pkgbuild --> sdist
    
    wheel --> pkg
    sdist --> pkg
    
    pkg --> cli
    pkg --> pypi
```

Sources: [setup.py](), [pyproject.toml](), [.github/workflows/pypi-release.yml]()

## 2. Package Structure

The TTS package follows a standard Python package structure with additional components to handle specialized requirements like Cython extensions and versioning.

```mermaid
graph TD
    subgraph "TTS Package Structure"
        root["Root Directory"]
        setup_py["setup.py"]
        reqs["requirements.txt"]
        reqs_dev["requirements.dev.txt"]
        reqs_nb["requirements.notebooks.txt"]
        reqs_ja["requirements.ja.txt"]
        pyproject["pyproject.toml"]
        tts_dir["TTS/"]
        version["TTS/VERSION"]
        bin_dir["TTS/bin/"]
        server_dir["TTS/server/"]
        templates["TTS/server/templates/"]
        cython_ext["TTS/tts/utils/monotonic_align/core.pyx"]
    end

    root --> setup_py
    root --> reqs
    root --> reqs_dev
    root --> reqs_nb
    root --> reqs_ja
    root --> pyproject
    root --> tts_dir
    
    tts_dir --> version
    tts_dir --> bin_dir
    tts_dir --> server_dir
    tts_dir --> cython_ext
    
    server_dir --> templates
    
    bin_dir --> entry_points["CLI Entry Points"]
```

Sources: [setup.py:94-101]()

The key components of the package structure that affect the build system are:

1. **Version File**: The package version is stored in `TTS/VERSION` and read during setup
2. **Cython Extensions**: Located in `TTS/tts/utils/monotonic_align/core.pyx`
3. **Package Data**: Server templates and other non-Python files
4. **Entry Points**: Command-line tools defined in `TTS/bin` and `TTS/server`

## 3. Build Dependencies

The build system relies on several dependencies specified in different files:

### 3.1 Core Build Requirements

The core build system dependencies are specified in `pyproject.toml`:

| Dependency | Purpose |
|------------|---------|
| setuptools | Package building and installation |
| wheel | Building wheel packages |
| cython | Compiling Cython extensions |
| numpy | Required for Cython compilation |
| packaging | Version handling |

Sources: [pyproject.toml:1-8]()

### 3.2 Runtime Dependencies

The runtime dependencies are specified in `requirements.txt` and categorized into several groups:

| Category | Files | Example Dependencies |
|----------|-------|---------------------|
| Core | requirements.txt | numpy, torch, torchaudio, soundfile |
| Development | requirements.dev.txt | Development tools and testing dependencies |
| Notebooks | requirements.notebooks.txt | Dependencies for example notebooks |
| Japanese Support | requirements.ja.txt | Dependencies for Japanese language support |

The package can be installed with different dependency sets using extras:

```
pip install TTS                # Core dependencies only
pip install TTS[dev]           # With development dependencies
pip install TTS[notebooks]     # With notebook dependencies
pip install TTS[ja]            # With Japanese language support
pip install TTS[all]           # All dependencies
```

Sources: [setup.py:114-119](), [requirements.txt]()

## 4. Build Process

The build process for TTS involves several key steps:

### 4.1 Setup Configuration

The `setup.py` file defines the package metadata and build configuration:

```mermaid
flowchart TD
    setup["setup.py"]
    version["Read Version from TTS/VERSION"]
    meta["Define Package Metadata"]
    ext["Define Cython Extensions"]
    deps["Specify Dependencies"]
    entry["Define Entry Points"]
    
    setup --> version
    setup --> meta
    setup --> ext
    setup --> deps
    setup --> entry
    
    ext --> cythonize["Cythonize Extensions"]
    
    subgraph "Package Configuration"
        find["find_packages()"]
        pkg_data["Package Data Configuration"]
        classifiers["Package Classifiers"]
    end
    
    setup --> find
    setup --> pkg_data
    setup --> classifiers
```

Sources: [setup.py:39-141]()

### 4.2 Custom Build Commands

The build system includes custom build commands that extend the standard setuptools commands:

1. `build_py`: Extends setuptools' `build_py` command
2. `develop`: Extends setuptools' `develop` command

These commands are defined in `setup.py` and registered in the `cmdclass` parameter of the setup function.

Sources: [setup.py:44-51](), [setup.py:108-112]()

### 4.3 Cython Extensions

The build process includes compiling Cython extensions, particularly the monotonic alignment core module:

```python
exts = [
    Extension(
        name="TTS.tts.utils.monotonic_align.core",
        sources=["TTS/tts/utils/monotonic_align/core.pyx"],
    )
]
```

This extension is compiled during the build process using Cython's `cythonize` function.

Sources: [setup.py:74-79](), [setup.py:91-92]()

## 5. Release Process

The release process is automated through GitHub Actions and follows these steps:

```mermaid
flowchart TD
    release["GitHub Release Published"]
    verify["Verify Tag Matches Version"]
    
    subgraph "Build Source Distribution"
        setup_sdist["Set Up Python 3.9"]
        build_sdist["Build Source Distribution"]
        test_sdist["Test Installation"]
    end
    
    subgraph "Build Wheels"
        setup_wheels["Set Up Python (3.9, 3.10, 3.11)"]
        build_wheels["Build Manylinux Wheels"]
        test_wheels["Test Installation"]
    end
    
    subgraph "Publish"
        collect["Collect Artifacts"]
        setup_pypi["Set Up PyPI Configuration"]
        upload["Upload to PyPI with Twine"]
    end
    
    release --> verify
    verify --> setup_sdist
    verify --> setup_wheels
    
    setup_sdist --> build_sdist
    build_sdist --> test_sdist
    
    setup_wheels --> build_wheels
    build_wheels --> test_wheels
    
    test_sdist --> collect
    test_wheels --> collect
    
    collect --> setup_pypi
    setup_pypi --> upload
```

Sources: [.github/workflows/pypi-release.yml]()

### 5.1 Version Management

The version is stored in `TTS/VERSION` and is used throughout the build and release process:

1. `setup.py` reads the version from this file during package building
2. The GitHub Actions workflow verifies that the tag matches the version in this file
3. The published package includes this file as package data

Sources: [setup.py:39-41](), [.github/workflows/pypi-release.yml:14-21]()

### 5.2 PyPI Publication

The release workflow builds and publishes packages for multiple Python versions:

1. Source distribution (sdist)
2. Wheels for Python 3.9, 3.10, and 3.11 using the manylinux1_x86_64 platform

The artifacts are collected and uploaded to PyPI using twine.

Sources: [.github/workflows/pypi-release.yml:57-94]()

## 6. Installation

The package can be installed in different ways:

### 6.1 From PyPI

```
pip install TTS
```

### 6.2 From Source

```
git clone https://github.com/coqui-ai/TTS
cd TTS
pip install -e .
```

### 6.3 Python Version Compatibility

The package requires Python ≥ 3.9 and < 3.12, which is enforced both in `setup.py` and during the build process.

Sources: [setup.py:34-36](), [setup.py:120]()

## 7. Entry Points

The build system defines two command-line entry points:

| Command | Function | Description |
|---------|----------|-------------|
| tts | TTS.bin.synthesize:main | Text-to-speech synthesis command-line tool |
| tts-server | TTS.server.server:main | Web server for TTS functionality |

These entry points are created during installation and make the commands available system-wide.

Sources: [setup.py:121]()

## 8. Extending the Build System

To extend the build system, you can:

1. Add new Cython extensions to the `exts` list in `setup.py`
2. Add new dependencies to the appropriate requirements files
3. Define new entry points for additional command-line tools
4. Add new package data by updating the `package_data` dictionary

Any modifications to the build system should be tested by installing the package in development mode (`pip install -e .`) before committing changes.

Sources: [setup.py]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/tts/utils/managers.py](TTS/tts/utils/managers.py)
- [tests/tts_tests/test_speedy_speech_train.py](tests/tts_tests/test_speedy_speech_train.py)
- [tests/tts_tests/test_tacotron2_d-vectors_train.py](tests/tts_tests/test_tacotron2_d-vectors_train.py)
- [tests/tts_tests/test_tacotron2_speaker_emb_train.py](tests/tts_tests/test_tacotron2_speaker_emb_train.py)
- [tests/tts_tests/test_tacotron2_train.py](tests/tts_tests/test_tacotron2_train.py)
- [tests/tts_tests/test_tacotron_train.py](tests/tts_tests/test_tacotron_train.py)
- [tests/tts_tests/test_vits_d-vectors_train.py](tests/tts_tests/test_vits_d-vectors_train.py)
- [tests/tts_tests/test_vits_multilingual_speaker_emb_train.py](tests/tts_tests/test_vits_multilingual_speaker_emb_train.py)
- [tests/tts_tests/test_vits_speaker_emb_train.py](tests/tts_tests/test_vits_speaker_emb_train.py)
- [tests/tts_tests/test_vits_train.py](tests/tts_tests/test_vits_train.py)

</details>



This document provides a comprehensive overview of the testing framework used in the Coqui TTS project. The testing framework is designed to ensure the reliability and functionality of various TTS models and components through automated tests. This page focuses on the structure, organization, and usage of the testing system specifically for TTS model validation.

## 1. Overview

The Coqui TTS testing framework follows a systematic approach to validate different TTS models and configurations. Tests are organized to verify model training, inference capabilities, and configuration persistence across the entire TTS pipeline.

```mermaid
flowchart TB
    subgraph "Testing Framework"
        TestUtils["Test Utilities"]
        ModelTests["Model-specific Tests"]
        CommonPatterns["Common Test Patterns"]
    end
    
    subgraph "Test Types"
        TrainingTests["Training Tests"]
        InferenceTests["Inference Tests"]
        ConfigTests["Configuration Tests"]
    end
    
    subgraph "Model Coverage"
        Tacotron["Tacotron Tests"]
        Tacotron2["Tacotron2 Tests"]
        VITS["VITS Tests"]
        SpeedySpeech["SpeedySpeech Tests"]
        MultiSpeaker["Multi-speaker Tests"]
    end
    
    TestUtils --> TrainingTests
    TestUtils --> InferenceTests
    CommonPatterns --> ModelTests
    ModelTests --> Tacotron
    ModelTests --> Tacotron2
    ModelTests --> VITS
    ModelTests --> SpeedySpeech
    ModelTests --> MultiSpeaker
```

Sources: [tests/tts_tests/test_tacotron_train.py](), [tests/tts_tests/test_tacotron2_train.py](), [tests/tts_tests/test_vits_train.py](), [tests/tts_tests/test_speedy_speech_train.py]()

## 2. Test Structure and Organization

### 2.1 Common Test Pattern

Most TTS model tests follow a consistent pattern to ensure thorough validation:

```mermaid
flowchart TD
    A["Configure model"] --> B["Save config to file"]
    B --> C["Train model for one epoch"]
    C --> D["Find latest checkpoint"]
    D --> E["Run inference using trained model"]
    E --> F["Validate config integrity"]
    F --> G["Continue training for one more epoch"]
    G --> H["Clean up output directory"]
```

Sources: [tests/tts_tests/test_tacotron2_train.py:14-72](), [tests/tts_tests/test_vits_train.py:15-72]()

### 2.2 Test Components

Each test consists of several key components:

| Component | Description | Example |
|-----------|-------------|---------|
| Configuration | Sets up model parameters for testing | `Tacotron2Config`, `VitsConfig` |
| Training Command | CLI command to train the model | `python TTS/bin/train_tts.py --config_path...` |
| Checkpoint Management | Locates the latest model checkpoint | `get_last_checkpoint(continue_path)` |
| Inference Verification | Tests the model's ability to generate speech | `tts --text 'This is an example.'...` |
| Config Validation | Ensures configuration is properly saved and loaded | `assert config_loaded["characters"] is not None` |

Sources: [tests/tts_tests/test_tacotron2_train.py:14-72](), [tests/tts_tests/test_vits_train.py:15-72]()

## 3. Testing Utilities

### 3.1 Helper Functions

The testing framework relies on several utility functions to facilitate test execution:

```mermaid
classDiagram
    class TestUtilities {
        +get_device_id()
        +get_tests_output_path()
        +run_cli(command)
    }
    
    class CheckpointUtilities {
        +get_last_checkpoint(path)
    }
    
    TestUtilities -- CheckpointUtilities: uses
```

Sources: [tests/tts_tests/test_tacotron_train.py:7-8](), [tests/tts_tests/test_tacotron2_train.py:7-8]()

### 3.2 Configuration Management

Each test creates a specific model configuration with parameters suitable for testing:

- Small batch sizes (typically 2-8)
- Limited epochs (usually 1)
- Frequent evaluation (print_step=1)
- Test sentences for inference validation
- Various model-specific parameters

Example configuration from VITS test:

```
VitsConfig(
    batch_size=2,
    eval_batch_size=2,
    num_loader_workers=0,
    num_eval_loader_workers=0,
    text_cleaner="english_cleaners",
    use_phonemes=True,
    phoneme_language="en-us",
    phoneme_cache_path="tests/data/ljspeech/phoneme_cache/",
    run_eval=True,
    test_delay_epochs=-1,
    epochs=1,
    print_step=1,
    print_eval=True,
    test_sentences=[["Be a voice, not an echo."]],
)
```

Sources: [tests/tts_tests/test_vits_train.py:15-32](), [tests/tts_tests/test_tacotron2_train.py:14-33]()

## 4. Model-Specific Tests

### 4.1 Base Model Tests

The framework includes tests for all core TTS models:

- Tacotron ([tests/tts_tests/test_tacotron_train.py]())
- Tacotron2 ([tests/tts_tests/test_tacotron2_train.py]())
- VITS ([tests/tts_tests/test_vits_train.py]())
- SpeedySpeech ([tests/tts_tests/test_speedy_speech_train.py]())

These tests validate the basic functionality of each model with standard configurations.

### 4.2 Multi-speaker Model Tests

Special tests are dedicated to multi-speaker capabilities using two approaches:

```mermaid
flowchart LR
    subgraph "Multi-speaker Testing"
        direction TB
        SpeakerEmbedding["Speaker Embedding Tests"]
        DVectorTests["D-Vector Tests"]
    end
    
    subgraph "Model Types"
        direction TB
        Tacotron2["Tacotron2 Multi-speaker"]
        VITS["VITS Multi-speaker"]
    end
    
    SpeakerEmbedding --> Tacotron2
    SpeakerEmbedding --> VITS
    DVectorTests --> Tacotron2
    DVectorTests --> VITS
```

1. **Speaker Embedding Tests**: Test models with learned speaker embeddings
   - Set `use_speaker_embedding = True`
   - Specify number of speakers
   - Define speaker IDs during inference

2. **D-Vector Tests**: Test models with pre-computed speaker embeddings
   - Set `use_d_vector_file = True`
   - Provide a path to speaker embeddings file
   - Use speaker IDs from the embedding file during inference

Sources: [tests/tts_tests/test_tacotron2_speaker_emb_train.py](), [tests/tts_tests/test_vits_speaker_emb_train.py](), [tests/tts_tests/test_tacotron2_d-vectors_train.py](), [tests/tts_tests/test_vits_d-vectors_train.py]()

### 4.3 Multilingual Model Tests

For multilingual models, tests validate the ability to handle multiple languages:

- Set `use_language_embedding = True`
- Configure multiple datasets with different languages
- Test inference with specific language IDs

Sources: [tests/tts_tests/test_vits_multilingual_speaker_emb_train.py]()

## 5. Test Execution Workflow

The standard workflow for model tests follows a common pattern:

```mermaid
sequenceDiagram
    participant Config as "Config Creation"
    participant Train as "Training Process"
    participant Checkpoint as "Checkpoint Management"
    participant Inference as "Inference Process"
    participant Validation as "Config Validation"
    
    Config->>Config: Create model config
    Config->>Config: Save config to JSON
    Config->>Train: Run training for one epoch
    Train->>Checkpoint: Generate checkpoint files
    Checkpoint->>Checkpoint: Find latest checkpoint
    Checkpoint->>Inference: Pass checkpoint path
    Inference->>Inference: Run inference command
    Inference->>Validation: Validate config integrity
    Validation->>Train: Continue training
    Train->>Train: Cleanup output directory
```

Sources: [tests/tts_tests/test_tacotron2_train.py:38-72](), [tests/tts_tests/test_vits_train.py:38-72]()

## 6. Testing ID and Embedding Management

The testing framework includes tools for managing speaker IDs and embeddings through utility classes:

```mermaid
classDiagram
    class BaseIDManager {
        +name_to_id
        +set_ids_from_data()
        +load_ids_from_file()
        +save_ids_to_file()
        +get_random_id()
    }
    
    class EmbeddingManager {
        +embeddings
        +embeddings_by_names
        +clip_ids
        +encoder
        +encoder_ap
        +load_embeddings_from_file()
        +get_embedding_by_clip()
        +get_embeddings_by_name()
        +compute_embedding_from_clip()
    }
    
    BaseIDManager <|-- EmbeddingManager
```

Sources: [TTS/tts/utils/managers.py:36-107](), [TTS/tts/utils/managers.py:109-383]()

## 7. Best Practices for Writing Tests

When contributing new tests to the Coqui TTS repository, follow these best practices:

1. **Use the common test pattern** - Follow the established pattern of configuration, training, inference, and validation
2. **Minimize resource usage** - Keep batch sizes small and limit to 1-2 epochs
3. **Test all modes** - Include tests for all relevant operating modes (single speaker, multi-speaker, multilingual)
4. **Validate configuration** - Always check that configurations are correctly saved and loaded
5. **Clean up after tests** - Remove temporary files and directories

## 8. Running Tests

To run specific model tests, you can use:

```bash
python tests/tts_tests/test_MODEL_NAME_train.py
```

Replace `MODEL_NAME` with the specific model you want to test (e.g., `tacotron2`, `vits`).

To run all TTS tests:

```bash
pytest tests/tts_tests/
```