<!-- source: DeepWiki mcp.deepwiki.com · repo mozilla/TTS · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [TTS/.models.json](TTS/.models.json)
- [TTS/bin/__init__.py](TTS/bin/__init__.py)
- [TTS/bin/synthesize.py](TTS/bin/synthesize.py)
- [TTS/server/README.md](TTS/server/README.md)
- [TTS/server/conf.json](TTS/server/conf.json)
- [TTS/server/server.py](TTS/server/server.py)
- [TTS/server/static/TTS_circle.png](TTS/server/static/TTS_circle.png)
- [TTS/server/templates/details.html](TTS/server/templates/details.html)
- [TTS/server/templates/index.html](TTS/server/templates/index.html)

</details>



This document provides a high-level overview of Mozilla TTS, a text-to-speech synthesis library designed to produce high-quality, natural-sounding speech from text input. For more specific information about individual components, please refer to the relevant sections in this wiki.

## What is Mozilla TTS?

Mozilla TTS is a comprehensive open-source library for text-to-speech synthesis. It implements state-of-the-art deep learning models for converting text to speech, with a focus on achieving an optimal balance between ease of use, training efficiency, and output quality.

The system consists of two primary model types working in sequence:
1. **Text-to-Spectrogram Models**: Convert text into acoustic representations (mel spectrograms)
2. **Vocoder Models**: Transform these spectrograms into audible waveforms

This modular architecture allows for flexibility in model selection and optimization for specific use cases.

Sources: [README.md:4-7]()

## System Architecture

The Mozilla TTS system follows a two-stage architecture for converting text to speech:

```mermaid
flowchart TD
    subgraph "Core TTS Pipeline"
        Text["Text Input"] --> TextProcessing["Text Processing"]
        TextProcessing --> TTSModel["TTS Model"]
        TTSModel --> MelSpec["Mel Spectrogram"]
        MelSpec --> VocoderModel["Vocoder Model"]
        VocoderModel --> Audio["Audio Output"]
    end

    subgraph "Interfaces"
        CLI["Command Line Interface<br>(tts)"] --> Synthesizer["Synthesizer"]
        API["Python API"] --> Synthesizer
        Server["Web Server<br>(tts-server)"] --> Synthesizer
        Synthesizer --> TTSModel
        Synthesizer --> VocoderModel
    end

    subgraph "Model Management"
        Synthesizer --> ModelManager["ModelManager"]
        ModelManager --> LocalModels["Local Models"]
        ModelManager --> RemoteModels["Remote<br>Hosted Models"]
    end

    style Synthesizer fill:#f9f,stroke:#333,stroke-width:2px
    style ModelManager fill:#f9f,stroke:#333,stroke-width:2px
```

The system provides three main interfaces:
- Command Line Interface (CLI) - For single text-to-speech generation
- Web Server - For hosting TTS as a service
- Python API - For integration into other applications

The `Synthesizer` class serves as the central orchestration component, connecting the user interfaces with the underlying models and handling the text-to-speech conversion process.

Sources: [TTS/utils/synthesizer.py](), [TTS/bin/synthesize.py:146-177](), [TTS/server/server.py:77-78]()

## Key Components

### 1. Text-to-Spectrogram Models

These models convert text input into mel spectrograms, which are acoustic representations of speech. Mozilla TTS implements several state-of-the-art architectures:

```mermaid
flowchart LR
    subgraph "Text-to-Spectrogram Models"
        Tacotron["Tacotron"] --> MelSpec1["Mel Spectrograms"]
        Tacotron2["Tacotron2"] --> MelSpec2["Mel Spectrograms"]
        GlowTTS["Glow-TTS"] --> MelSpec3["Mel Spectrograms"]
        SpeedySpeech["SpeedySpeech"] --> MelSpec4["Mel Spectrograms"]
    end
```

Each model offers different trade-offs in terms of speech quality, inference speed, and training stability.

Sources: [README.md:54-57](), [README.md:70-74]()

### 2. Vocoder Models

Vocoder models transform the mel spectrograms produced by TTS models into actual audio waveforms:

```mermaid
flowchart LR
    subgraph "Vocoder Models"
        MelSpec["Mel Spectrograms"] --> MelGAN["MelGAN"]
        MelSpec --> MBMG["MultiBand-MelGAN"]
        MelSpec --> PWGAN["ParallelWaveGAN"]
        MelSpec --> WaveRNN["WaveRNN"]
        MelSpec --> WaveGrad["WaveGrad"]
    end

    MelGAN & MBMG & PWGAN & WaveRNN & WaveGrad --> Audio["Audio Output"]
```

These models vary in audio quality, generation speed, and computational requirements.

Sources: [README.md:86-92]()

### 3. Model Management

The `ModelManager` class handles the loading of both local and pre-trained remote models:

```mermaid
flowchart TD
    User["User Request"] --> ModelManager["ModelManager"]
    ModelManager --> CheckLocal["Check Local Models"]
    CheckLocal -->|Found| LoadLocal["Load Local Model"]
    CheckLocal -->|Not Found| CheckRemote["Check Remote Models"]
    CheckRemote -->|Found| DownloadModel["Download Model"]
    DownloadModel --> LoadModel["Load Model"]
    CheckRemote -->|Not Found| Error["Error: Model Not Found"]
    LoadLocal --> ReturnModel["Return Loaded Model"]
    LoadModel --> ReturnModel
```

The system maintains a catalog of pre-trained models that can be downloaded and used immediately.

Sources: [TTS/utils/manage.py](), [TTS/.models.json:1-76]()

### 4. Synthesizer

The `Synthesizer` class coordinates the TTS process:

```mermaid
flowchart LR
    Text["Text Input"] --> Synthesizer["Synthesizer"]
    Synthesizer --> TextProcessing["Text Processing"]
    TextProcessing --> TTSModel["TTS Model"]
    TTSModel --> MelSpec["Mel Spectrogram"]
    MelSpec --> VocoderModel["Vocoder Model"]
    VocoderModel --> Audio["Audio Output"]
    Audio --> Synthesizer
    Synthesizer --> AudioOut["Audio Output to User"]
```

It loads the TTS and vocoder models, processes input text, and manages the full conversion pipeline.

Sources: [TTS/utils/synthesizer.py](), [TTS/bin/synthesize.py:177](), [TTS/server/server.py:77-78]()

## Usage Methods

Mozilla TTS can be used in several ways, depending on your requirements:

### Command Line Interface

```bash
# Using pre-trained models
tts --text "Text for synthesis" --model_name "tts_models/en/ljspeech/tacotron2-DCA" --vocoder_name "vocoder_models/en/ljspeech/mulitband-melgan"

# Using custom models
tts --text "Text for synthesis" --model_path path/to/model.pth.tar --config_path path/to/config.json --vocoder_path path/to/vocoder.pth.tar --vocoder_config_path path/to/vocoder_config.json
```

Sources: [TTS/bin/synthesize.py:25-43](), [README.md:156-189]()

### Web Server

The TTS server provides a web interface and REST API for speech synthesis:

```bash
# Start server with pre-trained models
tts-server --model_name "tts_models/en/ljspeech/tacotron2-DCA" --vocoder_name "vocoder_models/en/ljspeech/mulitband-melgan"

# API usage
curl "http://localhost:5002/api/tts?text=Hello+world"
```

Sources: [TTS/server/server.py:1-116](), [TTS/server/README.md:1-66]()

### Python API

```python
from TTS.utils.synthesizer import Synthesizer

# Load models
synthesizer = Synthesizer(
    tts_checkpoint="path/to/model.pth.tar",
    tts_config_path="path/to/config.json",
    vocoder_checkpoint="path/to/vocoder.pth.tar",
    vocoder_config="path/to/vocoder_config.json"
)

# Generate speech
wav = synthesizer.tts("Text to be synthesized")
```

Sources: [TTS/utils/synthesizer.py]()

## Supported Models

Mozilla TTS implements various state-of-the-art models:

| Category | Models |
| --- | --- |
| **Text-to-Spectrogram** | Tacotron, Tacotron2, Glow-TTS, SpeedySpeech |
| **Attention Methods** | Guided Attention, Forward Backward Decoding, Graves Attention, Double Decoder Consistency |
| **Speaker Encoder** | GE2E, Angular Loss |
| **Vocoders** | MelGAN, MultiBandMelGAN, ParallelWaveGAN, GAN-TTS discriminators, WaveRNN, WaveGrad |

Sources: [README.md:70-92]()

## Code Organization

The Mozilla TTS codebase is organized into multiple modules:

```mermaid
flowchart TD
    TTS["TTS (Root Package)"] --> Bin["bin/<br>Training & Inference Scripts"]
    TTS --> TTSModels["tts/<br>Text-to-Spectrogram Models"]
    TTS --> Vocoder["vocoder/<br>Vocoder Models"]
    TTS --> SpeakerEncoder["speaker_encoder/<br>Speaker Embedding Models"]
    TTS --> Server["server/<br>Web Server"]
    TTS --> Utils["utils/<br>Shared Utilities"]
    
    Bin --> TrainScripts["train_*.py<br>Model Training"]
    Bin --> Synthesize["synthesize.py<br>Speech Generation"]
    Bin --> Compute["compute_statistics.py<br>Dataset Statistics"]
    Bin --> Convert["convert_*.py<br>Model Conversion"]
    
    TTSModels --> ModelsDir["models/<br>Model Definitions"]
    TTSModels --> LayersDir["layers/<br>Model Layers"]
    TTSModels --> UtilsDir["utils/<br>Model Utilities"]
    
    Vocoder --> VModelsDir["models/<br>Vocoder Definitions"]
    Vocoder --> VLayersDir["layers/<br>Vocoder Layers"]
    Vocoder --> VUtilsDir["utils/<br>Vocoder Utilities"]
```

Each component maintains a similar structure with model definitions, layers, and utilities organized in separate directories.

Sources: [README.md:112-131]()

## Installation

To install Mozilla TTS:

```bash
# Basic installation from PyPI
pip install TTS

# For development or training
git clone https://github.com/mozilla/TTS
pip install -e .
```

Sources: [README.md:96-110]()

## Conclusion

Mozilla TTS provides a comprehensive framework for text-to-speech synthesis, with support for state-of-the-art models, efficient training, and multiple deployment options. This overview has introduced the core components and architecture of the system.

For more detailed information on specific aspects of the system, please refer to the relevant sections in this wiki:
- For text processing details, see [Text Processing Pipeline](#2.1)
- For audio processing details, see [Audio Processing Pipeline](#2.2)
- For information about specific models, see [Models](#3)
- For training instructions, see [Training](#5)

---

