# Page: Overview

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

# Page: Key Terminology

# Key Terminology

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
- [TTS/tts/utils/generic_utils.py](TTS/tts/utils/generic_utils.py)
- [TTS/utils/io.py](TTS/utils/io.py)

</details>



This page defines the core terminology used throughout the Mozilla TTS system. Understanding these terms is essential for working with the codebase, configuring models, and interpreting the system's behavior. For information about installation and setup, see [Installation and Setup](#4).

## TTS System Overview

Text-to-Speech (TTS) is a technology that converts written text into spoken voice. The Mozilla TTS system uses a two-stage architecture:

1. **Text-to-Spectrogram**: Models that convert text into mel spectrograms
2. **Spectrogram-to-Audio**: Vocoder models that convert mel spectrograms into audio waveforms

```mermaid
flowchart LR
    subgraph "TTS Pipeline"
        direction LR
        A["Text Input"] --> B["Text-to-Spectrogram Model"]
        B --> C["Mel Spectrogram"]
        C --> D["Vocoder Model"]
        D --> E["Audio Output"]
    end
```

Sources: [TTS/README.md:53-63](), [TTS/bin/synthesize.py:176-214]()

## Audio Processing Terminology

### Mel Spectrogram
A representation of sound that mimics how human hearing perceives frequencies. In Mozilla TTS, mel spectrograms are the intermediate representation between text and audio.

### Audio Parameters

| Parameter | Description | Config Key |
|-----------|-------------|------------|
| **Sample Rate** | Number of audio samples per second, typically 22050Hz | `sample_rate` |
| **FFT Size** | Size of the Fast Fourier Transform window | `fft_size` |
| **Mel Bands** | Number of mel frequency bins | `num_mels` |
| **Frame Length** | Duration of each analysis frame in milliseconds | `frame_length_ms` |
| **Frame Shift** | Time between consecutive frames in milliseconds | `frame_shift_ms` |
| **Preemphasis** | Factor for high-frequency emphasis | `preemphasis` |
| **Min/Max Level dB** | Minimum/reference decibel thresholds | `min_level_db`, `ref_level_db` |

```mermaid
flowchart LR
    subgraph "AudioProcessor"
        direction TB
        Raw["Raw Audio"] --> FFT["Fast Fourier Transform"]
        FFT --> Mel["Mel Scaling"]
        Mel --> Norm["Normalization"]
        Norm --> Spec["Mel Spectrogram"]
    end
```

Sources: [TTS/tts/utils/generic_utils.py:146-178]()

## Model Types

### Text-to-Spectrogram Models

| Model | Description |
|-------|-------------|
| **Tacotron** | Original sequence-to-sequence model with attention |
| **Tacotron2** | Improved version with location-sensitive attention |
| **Glow-TTS** | Flow-based model with faster inference |
| **SpeedySpeech** | Non-autoregressive model emphasizing inference speed |

```mermaid
flowchart TD
    subgraph "Text-to-Spectrogram Models" 
        Text["Text Input"] --> E["Encoder"]
        E --> A["Attention"]
        A --> D["Decoder"]
        D --> P["Postnet"]
        P --> MS["Mel Spectrogram"]
    end
```

Sources: [TTS/README.md:70-74](), [TTS/tts/utils/generic_utils.py:47-77]()

### Vocoder Models

| Model | Description |
|-------|-------------|
| **MelGAN** | GAN-based vocoder with efficient inference |
| **MultiBand-MelGAN** | Multi-band version with improved quality |
| **ParallelWaveGAN** | Parallel generation using GANs |
| **WaveRNN** | Recurrent neural network for waveform generation |
| **WaveGrad** | Gradient-based waveform generation |

```mermaid
flowchart TD
    subgraph "Vocoder Models"
        MS["Mel Spectrogram"] --> V["Vocoder"]
        V --> W["Waveform"]
    end
```

Sources: [TTS/README.md:86-92](), [TTS/utils/synthesizer.py]()

## Model Components

### Attention Mechanisms
Methods that align the encoder and decoder states, determining which parts of the input text should be focused on when generating each audio frame.

| Attention Type | Description |
|----------------|-------------|
| **Graves Attention** | Location-based attention |
| **Original Attention** | Content-based attention |
| **Forward Attention** | Monotonic attention with forward direction |
| **Dynamic Convolution** | Attention using dynamic convolution filters |

```mermaid
flowchart TD
    subgraph "Attention Mechanism"
        E["Encoder States"] --> A["Attention Module"]
        D["Decoder States"] --> A
        A --> C["Context Vector"]
        C --> O["Output"]
    end
```

Sources: [TTS/README.md:76-80](), [TTS/tts/utils/generic_utils.py:221-234]()

### Network Components

| Component | Description |
|-----------|-------------|
| **Prenet** | Preprocessing network before main layers |
| **Postnet** | Network after decoder to refine outputs |
| **Stopnet** | Network predicting the end of sequence |
| **Global Style Tokens (GST)** | Embeddings controlling speaking style |
| **Double Decoder Consistency (DDC)** | Technique to improve attention stability |

Sources: [TTS/tts/utils/generic_utils.py:217-220](), [TTS/tts/utils/generic_utils.py:236-240]()

## Multi-Speaker Features

### Speaker Encoder
A model that creates speaker embeddings to enable multi-speaker TTS systems.

| Term | Description |
|------|-------------|
| **GE2E Loss** | "Generalized End-to-End" loss for training speaker verification models |
| **Angular Loss** | Alternative to GE2E, using angular prototypical loss |
| **Speaker Embedding** | Vector representation of a speaker's voice characteristics |

```mermaid
flowchart LR
    subgraph "Multi-Speaker System"
        T["Text"] --> TTS["TTS Model"]
        SE["Speaker Encoder"] --> SID["Speaker Embedding"]
        SID --> TTS
        TTS --> MS["Mel Spectrogram"]
        MS --> V["Vocoder"]
        V --> A["Audio"]
    end
```

Sources: [TTS/README.md:82-84](), [TTS/tts/utils/generic_utils.py:274-285]()

## System Interface Components

### Synthesizer
The core component that orchestrates the TTS pipeline, loading models and generating speech from text.

```mermaid
flowchart TD
    subgraph "Synthesizer"
        direction LR
        T["Text Input"] --> P["Text Processing"]
        P --> TM["TTS Model"]
        TM --> M["Mel Spectrogram"]
        M --> VM["Vocoder Model"]
        VM --> A["Audio Output"]
    end
```

Sources: [TTS/utils/synthesizer.py](), [TTS/bin/synthesize.py:177-214]()

### Model Manager
Component responsible for loading and managing models, including downloading pre-trained models.

```mermaid
flowchart TD
    subgraph "ModelManager"
        LC["List Models"] --> MM["Model Manager"]
        DM["Download Model"] --> MM
        LP["Load Pretrained"] --> MM
        MM --> LM["Local Models"]
        MM --> RM["Remote Models"]
    end
```

Sources: [TTS/bin/synthesize.py:145-174](), [TTS/utils/manage.py]()

### Deployment Interfaces

| Interface | Description |
|-----------|-------------|
| **Command Line Interface (CLI)** | `tts` command for synthesizing speech from the terminal |
| **Server API** | Web server exposing TTS functionality via HTTP |
| **Python API** | Direct Python interface for integration into applications |

```mermaid
flowchart TD
    subgraph "User Interfaces"
        CLI["CLI (tts)"] --> S["Synthesizer"]
        WS["Web Server (tts-server)"] --> S
        PA["Python API"] --> S
        S --> TTS["TTS Model"]
        S --> VM["Vocoder Model"]
        TTS --> MS["Mel Spectrogram"]
        MS --> VM
        VM --> A["Audio Output"]
    end
```

Sources: [TTS/bin/synthesize.py](), [TTS/server/server.py]()

## Configuration Terminology

### Config File
A JSON or YAML file specifying model architecture, training parameters, and audio settings.

```mermaid
flowchart TD
    subgraph "Configuration Flow"
        CF["config.json"] --> CP["Config Parser"]
        CP --> MC["Model Config"]
        CP --> TC["Training Config"]
        CP --> AC["Audio Config"]
        MC --> M["Model Initialization"]
        TC --> TR["Training Process"]
        AC --> AP["Audio Processing"]
    end
```

Sources: [TTS/utils/io.py:33-48](), [TTS/tts/utils/generic_utils.py:140-293]()

### Audio Configuration
Settings controlling audio preprocessing and feature extraction.

| Parameter | Description |
|-----------|-------------|
| `signal_norm` | Whether to normalize audio signal |
| `symmetric_norm` | Whether to use symmetric normalization |
| `max_norm` | Maximum normalization value |
| `clip_norm` | Whether to clip normalized values |
| `mel_fmin` | Minimum mel frequency |
| `mel_fmax` | Maximum mel frequency |
| `spec_gain` | Gain applied to spectrograms |

Sources: [TTS/tts/utils/generic_utils.py:169-178]()

### Model Configuration
Settings defining model architecture and behavior.

| Model Parameter | Description |
|-----------|-------------|
| `hidden_channels_encoder` | Encoder hidden dimension size |
| `hidden_channels_decoder` | Decoder hidden dimension size |
| `use_gst` | Whether to use Global Style Tokens |
| `gst_style_tokens` | Number of style tokens |
| `attention_type` | Type of attention mechanism |
| `r` | Reduction factor (frames predicted per step) |

Sources: [TTS/tts/utils/generic_utils.py:104-135](), [TTS/tts/utils/generic_utils.py:242-265]()

---

# Page: System Architecture

# System Architecture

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
- [TTS/tts/utils/generic_utils.py](TTS/tts/utils/generic_utils.py)
- [TTS/utils/io.py](TTS/utils/io.py)

</details>



This document provides an overview of the Mozilla TTS system architecture, focusing on the major components and their interactions. It explains how text is processed, converted to audio, and how the system can be deployed for use. For information about the specific model implementations, see [Models](#3), and for details on training the various models, see [Training](#5).

## Core System Overview

Mozilla TTS is designed as a modular system with a clear separation of responsibilities. The core process follows a pipeline that converts text input to audio output through several distinct stages.

```mermaid
graph TD
    subgraph "Core TTS Pipeline"
        TextInput["Text Input"] --> TextProcessing["Text Processing"]
        TextProcessing --> TTSModel["TTS Model"]
        TTSModel --> MelSpecs["Mel Spectrograms"]
        MelSpecs --> VocoderModel["Vocoder Model"]
        VocoderModel --> AudioOutput["Audio Output"]
    end

    subgraph "Interface Layer"
        CLI["Command Line Interface<br>tts"] --> Synthesizer
        Server["Web Server<br>tts-server"] --> Synthesizer
        PythonAPI["Python API"] --> Synthesizer
        Synthesizer --> TTSModel
        Synthesizer --> VocoderModel
    end

    subgraph "Model Management"
        Synthesizer --> ModelManager["ModelManager"]
        ModelManager --> LocalModels["Local Models"]
        ModelManager --> RemoteModels["Remote Models"]
    end

    style TextProcessing fill:#f5f5f5,stroke:#333,stroke-width:1px
    style TTSModel fill:#f5f5f5,stroke:#333,stroke-width:1px
    style VocoderModel fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Synthesizer fill:#f5f5f5,stroke:#333,stroke-width:1px
    style ModelManager fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources:
- [TTS/bin/synthesize.py:144-177]()
- [TTS/server/server.py:51-77]()
- [README.md:54-67]()

The system consists of three main layers:

1. **Core TTS Pipeline**: Processes text input and generates audio output through a sequence of steps involving text processing, TTS models to generate spectrograms, and vocoder models to produce audio.

2. **Interface Layer**: Provides multiple ways to access the TTS functionality through a command-line interface, web server, or direct Python API. All interfaces use the `Synthesizer` class as the central orchestration component.

3. **Model Management**: Handles the loading of models (either local or remote) through the `ModelManager` class.

## Component Architecture

This section details the main components of the system and their interactions.

### Model Ecosystem

Mozilla TTS supports multiple model types for both TTS (text-to-spectrogram) and vocoder (spectrogram-to-audio) stages.

```mermaid
graph TD
    subgraph "TTS Models"
        Tacotron["Tacotron"] --> |"Generates"| MelSpec1["Mel Spectrograms"]
        Tacotron2["Tacotron2"] --> |"Generates"| MelSpec2["Mel Spectrograms"]
        GlowTTS["Glow-TTS"] --> |"Generates"| MelSpec3["Mel Spectrograms"]
        SpeedySpeech["SpeedySpeech"] --> |"Generates"| MelSpec4["Mel Spectrograms"]
    end
    
    subgraph "Vocoder Models"
        MelSpec1 & MelSpec2 & MelSpec3 & MelSpec4 --> WaveRNN["WaveRNN"]
        MelSpec1 & MelSpec2 & MelSpec3 & MelSpec4 --> WaveGrad["WaveGrad"]
        MelSpec1 & MelSpec2 & MelSpec3 & MelSpec4 --> MelGAN["MelGAN"]
        MelSpec1 & MelSpec2 & MelSpec3 & MelSpec4 --> PWGAN["ParallelWaveGAN"]
    end
    
    WaveRNN & WaveGrad & MelGAN & PWGAN --> Audio["Audio Output"]
    
    subgraph "Extensions"
        SpeakerEnc["Speaker Encoder"] --> MultiSpeaker["Multi-speaker TTS"]
        GST["Global Style Tokens"] --> StyleControl["Style Control"]
    end
    
    style Tacotron fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Tacotron2 fill:#f5f5f5,stroke:#333,stroke-width:1px
    style GlowTTS fill:#f5f5f5,stroke:#333,stroke-width:1px
    style SpeedySpeech fill:#f5f5f5,stroke:#333,stroke-width:1px
    style WaveRNN fill:#f5f5f5,stroke:#333,stroke-width:1px
    style WaveGrad fill:#f5f5f5,stroke:#333,stroke-width:1px
    style MelGAN fill:#f5f5f5,stroke:#333,stroke-width:1px
    style PWGAN fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources:
- [README.md:70-93]()
- [TTS/tts/utils/generic_utils.py:47-135]()

The model ecosystem consists of:

1. **TTS Models**: These convert text to mel spectrograms
   - Tacotron: The original Tacotron model
   - Tacotron2: An improved version of Tacotron
   - Glow-TTS: A flow-based generative model
   - SpeedySpeech: A faster non-autoregressive model

2. **Vocoder Models**: These convert mel spectrograms to audio waveforms
   - WaveRNN: An autoregressive model
   - WaveGrad: A diffusion-based model
   - MelGAN: A GAN-based model
   - ParallelWaveGAN: An improved parallel GAN model

3. **Extensions**: Additional capabilities
   - Speaker Encoder: For multi-speaker TTS
   - Global Style Tokens (GST): For controlling speech style

Each model type is implemented in its own module within the codebase directory structure:

```
TTS/
├── tts/             (text to speech models)
│   ├── layers/      (model layer definitions)
│   ├── models/      (model definitions)
│   └── utils/       (model specific utilities)
├── speaker_encoder/ (Speaker Encoder models)
└── vocoder/         (Vocoder models)
```

### Model Setup and Configuration

Models are dynamically loaded based on configuration parameters. The `setup_model` function in `generic_utils.py` creates an instance of the appropriate model class based on the configuration provided.

```mermaid
graph TD
    ConfigJson["config.json"] --> ModelConfig["Model Configuration"]
    ModelConfig --> ModelSetup["setup_model()"]
    ModelSetup --> |"Imports"| ModelModule["TTS.tts.models.[model_name]"]
    ModelSetup --> |"Creates"| ModelInstance["Model Instance"]
    ModelSetup --> |"Validates"| CheckConfig["check_config_tts()"]
    
    subgraph "Model Parameters"
        NumChars["num_chars"]
        NumSpeakers["num_speakers"]
        SpeakerEmbeddingDim["speaker_embedding_dim"]
        AudioParams["audio parameters"]
        ModelSpecificParams["model-specific parameters"]
    end
    
    NumChars & NumSpeakers & SpeakerEmbeddingDim & AudioParams & ModelSpecificParams --> ModelSetup
    
    style ModelSetup fill:#f5f5f5,stroke:#333,stroke-width:1px
    style CheckConfig fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources:
- [TTS/tts/utils/generic_utils.py:47-135]()
- [TTS/tts/utils/generic_utils.py:140-257]()
- [TTS/utils/io.py:33-48]()

The configuration system is central to the architecture, with all models parameterized through `config.json` files. The `load_config` function in `io.py` loads these files, supporting both JSON and YAML formats. The configuration validation function `check_config_tts` ensures all required parameters are present and valid.

### User Interface Architecture

Mozilla TTS offers three primary interfaces for using the system:

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interface<br>tts"] --> |"Uses"| Synthesizer["Synthesizer Class"]
        Server["Web Server<br>tts-server"] --> |"Uses"| Synthesizer
        PythonAPI["Python API"] --> |"Uses"| Synthesizer
    end
    
    subgraph "Synthesizer Implementation"
        Synthesizer --> |"Loads"| TTSModel["TTS Model"]
        Synthesizer --> |"Loads"| VocoderModel["Vocoder Model"]
        Synthesizer --> |"Calls"| TTSFunction["tts() method"]
        Synthesizer --> |"Calls"| SaveWavFunction["save_wav() method"]
    end
    
    subgraph "Model Management"
        Synthesizer --> |"Uses"| ModelManager["ModelManager Class"]
        ModelManager --> |"Loads"| LocalModels["Local Models"]
        ModelManager --> |"Downloads"| RemoteModels["Remote Models"]
        RemoteModels --> |"Listed in"| ModelsJSON[".models.json"]
    end
    
    TTSFunction --> |"Generates"| AudioOutput["Audio Output"]
    
    style Synthesizer fill:#f5f5f5,stroke:#333,stroke-width:1px
    style ModelManager fill:#f5f5f5,stroke:#333,stroke-width:1px
    style TTSFunction fill:#f5f5f5,stroke:#333,stroke-width:1px
    style SaveWavFunction fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources:
- [TTS/bin/synthesize.py:144-214]()
- [TTS/server/server.py:77-108]()
- [TTS/.models.json:1-77]()

The user interface architecture centers around:

1. **Command Line Interface (CLI)** - The `tts` command in [TTS/bin/synthesize.py]() provides a command-line tool for synthesizing speech.

2. **Web Server** - The `tts-server` in [TTS/server/server.py]() offers a web interface and REST API.

3. **Python API** - Direct usage of the Synthesizer class from Python.

All interfaces use the `Synthesizer` class which:
- Loads the TTS and vocoder models
- Provides the `tts()` method to generate speech from text
- Provides the `save_wav()` method to save audio output

The `ModelManager` class handles model discovery and loading:
- Manages local models specified by file paths
- Downloads pre-trained models listed in `.models.json`
- Supports model listing via `list_models()`

## Deployment Flows

This section details the typical flows when using the system through its different interfaces.

### Command Line Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface (tts)"
    participant ModelManager
    participant Synthesizer
    participant TTS as "TTS Model"
    participant Vocoder as "Vocoder Model"
    
    User->>CLI: Run with text and model params
    CLI->>ModelManager: Get model paths
    alt Using pretrained model
        ModelManager->>ModelManager: Download model
    end
    CLI->>Synthesizer: Initialize
    Synthesizer->>TTS: Load model
    Synthesizer->>Vocoder: Load model (optional)
    CLI->>Synthesizer: Call tts() with text
    Synthesizer->>TTS: Generate spectrogram
    Synthesizer->>Vocoder: Generate audio
    Synthesizer-->>CLI: Return audio
    CLI->>CLI: Save audio file
    CLI-->>User: Output file path
```

Sources:
- [TTS/bin/synthesize.py:26-217]()

The command line interface flow:
1. User provides text and model parameters
2. The CLI loads or downloads appropriate models
3. A Synthesizer is created with the models
4. The text is processed into audio
5. The audio is saved to a file

### Web Server Flow

```mermaid
sequenceDiagram
    participant User as "Web User"
    participant Server as "Web Server (tts-server)"
    participant API as "API Endpoint (/api/tts)"
    participant Synthesizer
    participant TTS as "TTS Model"
    participant Vocoder as "Vocoder Model"
    
    User->>Server: Visit webpage
    Server-->>User: Return HTML interface
    User->>API: Send text via AJAX
    API->>Synthesizer: Call tts() with text
    Synthesizer->>TTS: Generate spectrogram
    Synthesizer->>Vocoder: Generate audio
    Synthesizer-->>API: Return audio
    API-->>User: Return audio data
```

Sources:
- [TTS/server/server.py:77-116]()
- [TTS/server/templates/index.html:75-109]()

The web server flow:
1. The server loads models at startup
2. User accesses the web interface
3. Text is sent via AJAX to the `/api/tts` endpoint
4. The server processes the text using the Synthesizer
5. Audio is returned to the browser

## Configuration System

The configuration system is a central part of the TTS architecture, controlling the behavior of all components:

```mermaid
graph TD
    subgraph "Configuration Files"
        ConfigJSON["config.json"] --> LoadConfig["load_config()"]
        ConfigYAML["config.yaml"] --> LoadConfig
    end
    
    LoadConfig --> |"Creates"| ConfigObject["AttrDict Configuration"]
    
    subgraph "Configuration Validation"
        ConfigObject --> CheckConfigTTS["check_config_tts()"]
        CheckConfigTTS --> |"Validates"| ModelParams["Model Parameters"]
        CheckConfigTTS --> |"Validates"| AudioParams["Audio Parameters"]
        CheckConfigTTS --> |"Validates"| TrainingParams["Training Parameters"]
    end
    
    ConfigObject --> ModelSetup["setup_model()"]
    ConfigObject --> AudioProcessor["Audio Processor"]
    ConfigObject --> TrainingSetup["Training Setup"]
    
    style LoadConfig fill:#f5f5f5,stroke:#333,stroke-width:1px
    style CheckConfigTTS fill:#f5f5f5,stroke:#333,stroke-width:1px
    style ModelSetup fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources:
- [TTS/utils/io.py:33-48]()
- [TTS/tts/utils/generic_utils.py:140-293]()

Configuration components:

1. **Configuration Loading**:
   - `load_config()` function in `io.py` loads configuration from JSON or YAML files
   - Creates an `AttrDict` object that allows dict keys to be accessed as attributes

2. **Configuration Validation**:
   - `check_config_tts()` function in `generic_utils.py` validates all configuration parameters
   - Different validations are applied based on the model type

3. **Configuration Categories**:
   - Model parameters: model type, architecture details, dimensions
   - Audio parameters: sample rate, mel bands, normalization
   - Training parameters: batch size, learning rate, etc.
   - Data parameters: text cleaning, dataset paths

## Directory Structure and Module Organization

Mozilla TTS is organized into a hierarchical structure that separates the different functionalities:

```mermaid
graph TD
    Root["TTS/"] --> Bin["bin/ (Executables)"]
    Root --> TTSDir["tts/ (TTS Models)"]
    Root --> SpeakerEncoder["speaker_encoder/"]
    Root --> Vocoder["vocoder/"]
    Root --> Utils["utils/ (Common Utilities)"]
    Root --> Server["server/ (Web Server)"]
    
    Bin --> TrainScripts["train_*.py"]
    Bin --> SynthesizeScript["synthesize.py"]
    Bin --> DistributeScript["distribute.py"]
    
    TTSDir --> Layers["layers/"]
    TTSDir --> Models["models/"]
    TTSDir --> TTSUtils["utils/"]
    TTSDir --> TSTF["tf/ (TensorFlow)"]
    
    SpeakerEncoder --> SELayers["layers/"]
    SpeakerEncoder --> SEModels["models/"]
    SpeakerEncoder --> SEUtils["utils/"]
    
    Vocoder --> VLayers["layers/"]
    Vocoder --> VModels["models/"]
    Vocoder --> VUtils["utils/"]
    
    style Root fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources:
- [README.md:112-131]()

Key directory structure:

1. **bin/**: Contains executable scripts for training, synthesis, and distributed training
2. **tts/**: Contains TTS model implementations
   - **layers/**: Model layer definitions
   - **models/**: Model implementations (Tacotron, Glow-TTS, etc.)
   - **utils/**: Utilities for TTS models
   - **tf/**: TensorFlow implementations
3. **speaker_encoder/**: Speaker encoder models for multi-speaker synthesis
4. **vocoder/**: Vocoder models for converting spectrograms to audio
5. **utils/**: Common utilities
6. **server/**: Web server implementation

## Summary

The Mozilla TTS architecture is designed around:

1. A pipeline that processes text through TTS models and vocoders to produce audio
2. Multiple interfaces (CLI, server, API) that share a common synthesizer implementation
3. A flexible model ecosystem supporting various TTS and vocoder types
4. A configuration system that allows customization of all components
5. A modular codebase structure that separates different functionalities

This architecture enables users to both use pre-trained models and train their own models for different languages and datasets, supporting a wide range of use cases from research to production applications.

---

# Page: Text Processing Pipeline

# Text Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/tts/utils/text/__init__.py](TTS/tts/utils/text/__init__.py)
- [TTS/tts/utils/text/abbreviations.py](TTS/tts/utils/text/abbreviations.py)
- [TTS/tts/utils/text/cleaners.py](TTS/tts/utils/text/cleaners.py)
- [TTS/tts/utils/text/number_norm.py](TTS/tts/utils/text/number_norm.py)
- [TTS/tts/utils/text/time.py](TTS/tts/utils/text/time.py)
- [tests/symbols_tests.py](tests/symbols_tests.py)
- [tests/test_demo_server.py](tests/test_demo_server.py)
- [tests/test_loader.py](tests/test_loader.py)
- [tests/test_text_cleaners.py](tests/test_text_cleaners.py)
- [tests/test_text_processing.py](tests/test_text_processing.py)

</details>



The Text Processing Pipeline in Mozilla TTS is responsible for converting raw text input into a structured format suitable for speech synthesis. This pipeline handles text normalization, cleaning, and phoneme conversion before feeding text to the TTS models. It is a crucial preprocessing step that directly affects the quality and naturalness of the synthesized speech.

## Overview

The text processing pipeline transforms raw text through several stages before it can be used by TTS models. The pipeline ensures that text is standardized, numbers and abbreviations are expanded correctly, and optionally converts text to phonetic representations.

### Text Processing Flow

```mermaid
graph TD
    A["Raw Text Input"] --> B["Text Cleaning"]
    B --> C["Text Normalization"]
    C --> D["Phoneme Conversion (Optional)"]
    D --> E["Sequence Generation"]
    E --> F["Model Input (IDs)"]
    
    subgraph "Text Cleaning"
        B1["Remove Symbols"] 
        B2["Convert to ASCII"]
        B3["Handle Whitespace"]
        B4["Lowercase"]
    end
    
    subgraph "Text Normalization"
        C1["Expand Numbers"]
        C2["Expand Abbreviations"]
        C3["Format Time Expressions"]
        C4["Replace Symbols"]
    end
    
    subgraph "Sequence Generation"
        E1["Text to Sequence"] 
        E2["Phoneme to Sequence"]
        E3["Add Special Tokens"]
    end
```

Sources: [TTS/tts/utils/text/__init__.py:1-204](), [TTS/tts/utils/text/cleaners.py:1-134]()

## Text Cleaners

The text cleaning process is handled by various cleaner functions that process text differently based on language or requirements. 

```mermaid
graph LR
    A["text_input"] --> B["_clean_text()"]
    B --> C{"cleaner_names"}
    
    C -->|"basic_cleaners"| D["lowercase() + collapse_whitespace()"]
    C -->|"english_cleaners"| E["convert_to_ascii() + lowercase() + expand_time_english() + expand_numbers() + expand_abbreviations() + replace_symbols() + remove_aux_symbols() + collapse_whitespace()"]
    C -->|"transliteration_cleaners"| F["convert_to_ascii() + lowercase() + collapse_whitespace()"]
    C -->|"phoneme_cleaners"| G["expand_numbers() + convert_to_ascii() + expand_abbreviations() + replace_symbols() + remove_aux_symbols() + collapse_whitespace()"]
    C -->|"Other language cleaners"| H["Language-specific processing"]
```

### Main Cleaner Types

| Cleaner Name | Purpose | Usage |
|--------------|---------|-------|
| `basic_cleaners` | Simple lowercasing and whitespace normalization | For already clean text |
| `english_cleaners` | Full English text normalization | For natural English text |
| `phoneme_cleaners` | Prepares text for phoneme conversion | For phoneme-based models |
| `transliteration_cleaners` | Converts non-ASCII to ASCII | For non-English text |
| Language-specific cleaners | Custom processing for other languages | For specific languages (French, German, Turkish, etc.) |

Sources: [TTS/tts/utils/text/cleaners.py:65-133]()

## Text Normalization

Text normalization converts text into a standardized form by handling numbers, abbreviations, and other special text forms.

### Number Normalization

The `normalize_numbers` function converts numerical forms to their spoken word equivalents:

```python
"It's $10.50" → "It's ten dollars fifty cents"
"-1" → "minus one"
"12:30" → "twelve thirty"
```

Number normalization handles:
- Commas in numbers (e.g., "1,000" → "1000")
- Currency symbols ($, £, ¥, €)
- Decimal points
- Ordinals (1st, 2nd, 3rd, etc.)
- Cardinal numbers

Sources: [TTS/tts/utils/text/number_norm.py:1-99](), [tests/test_text_cleaners.py:1-22]()

### Abbreviation Expansion

Abbreviations are expanded to their full forms to ensure proper pronunciation:

```python
"Dr. Smith" → "doctor Smith"
"Mrs. Jones" → "misess Jones"
"St. Paul" → "saint Paul"
```

The system includes predefined abbreviation lists for:
- English abbreviations (Mr., Dr., St., etc.)
- French abbreviations (M., Mme, etc.)

Sources: [TTS/tts/utils/text/abbreviations.py:1-61](), [TTS/tts/utils/text/cleaners.py:23-30]()

### Time Expression Processing

Time expressions are converted to spoken form:

```python
"It's 11:00" → "it's eleven a m"
"It's 16:00" → "it's four p m"
"It's 9:01" → "it's nine oh one a m"
```

Sources: [TTS/tts/utils/text/time.py:1-44](), [tests/test_text_cleaners.py:6-10]()

## Phoneme Conversion

For phoneme-based TTS models, the pipeline can convert normalized text into phoneme sequences using the phonemizer library.

```mermaid
graph TD
    A["Normalized Text"] --> B["text2phone()"]
    B --> C["phonemize()"]
    C --> D["Post-processing"]
    D --> E["Phoneme Sequence"]
    
    subgraph "phonemizer library"
        C1["espeak backend"]
        C2["separator configuration"]
    end
    
    C --> C1
    C --> C2
```

### Example Phoneme Conversion

```
"Be a voice" → "biː ɐ vɔɪs"
"Recent research" → "ɹiːsənt ɹɪsɜːtʃ"
```

The `text2phone` function handles:
1. Setting up the phonemizer with appropriate separators
2. Handling punctuation correctly
3. Phonemizing the text with the espeak backend
4. Post-processing the phoneme output

Sources: [TTS/tts/utils/text/__init__.py:28-60](), [tests/test_text_processing.py:13-89]()

## Sequence Generation

The final step in the pipeline converts normalized text or phonemes into numerical sequences that TTS models can process.

```mermaid
graph TD
    A["Input Text"] --> B{"Use Phonemes?"}
    B -->|"Yes"| C["phoneme_to_sequence()"]
    B -->|"No"| D["text_to_sequence()"]
    
    C --> E["_phoneme_to_sequence()"]
    D --> F["_symbols_to_sequence()"]
    
    E --> G["Add Special Tokens (Optional)"]
    F --> G
    
    G --> H["Numerical Sequence"]
    
    subgraph "Symbol Mapping"
        I["_phonemes_to_id (dict)"]
        J["_symbol_to_id (dict)"]
    end
    
    E --> I
    F --> J
```

### Key Sequence Generation Functions

| Function | Purpose | Output |
|----------|---------|--------|
| `text_to_sequence` | Converts normalized text to ID sequences | List of integers |
| `phoneme_to_sequence` | Converts phoneme text to ID sequences | List of integers |
| `pad_with_eos_bos` | Adds beginning/end tokens to sequences | Extended sequence |
| `intersperse` | Adds blank tokens for certain models | Modified sequence |

Sources: [TTS/tts/utils/text/__init__.py:78-204](), [tests/test_text_processing.py:91-167]()

## Processing Pipeline Integration

The text processing pipeline is integrated into the TTS system's data loading and synthesis processes:

```mermaid
graph TD
    A["Text Input"] --> B["Text Processing Pipeline"]
    B --> C["TTS Model"]
    C --> D["Mel Spectrogram"]
    D --> E["Vocoder"]
    E --> F["Audio Output"]
    
    subgraph "Data Loading"
        G["TTSDataset"]
        H["Preprocessing"]
    end
    
    G -->|"Uses"| B
    H -->|"Uses"| B
    
    subgraph "Server/CLI"
        I["Synthesizer"]
    end
    
    I -->|"Uses"| B
```

The text processing pipeline is used in:
1. Data preprocessing for training
2. Real-time text processing for synthesis
3. Sentence segmentation for longer text

Sources: [tests/test_loader.py:35-45](), [tests/test_demo_server.py:32-58]()

## Usage Examples

### Basic Usage

```python
# Using english_cleaners
from TTS.tts.utils.text.cleaners import english_cleaners
from TTS.tts.utils.text import text_to_sequence

text = "Dr. Smith will arrive at 9:30 P.M."
cleaned_text = english_cleaners(text)
# Result: "doctor smith will arrive at nine thirty p m"

sequence = text_to_sequence(cleaned_text, ["english_cleaners"])
# Result: [numerical IDs for each character/token]
```

### Phoneme Usage

```python
# Using phoneme conversion
from TTS.tts.utils.text import phoneme_to_sequence, text2phone

text = "Recent research at Harvard"
phonemes = text2phone(text, "en-us")
# Result: "ɹiːsənt ɹɪsɜːtʃ æt hɑːɹvɚd"

sequence = phoneme_to_sequence(text, ["phoneme_cleaners"], "en-us")
# Result: [numerical IDs for each phoneme]
```

Sources: [tests/test_text_processing.py:13-26](), [tests/test_loader.py:58-83]()

---

# Page: Audio Processing Pipeline

# Audio Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/utils/audio.py](TTS/utils/audio.py)
- [notebooks/DDC_TTS_and_MultiBand_MelGAN_Example.ipynb](notebooks/DDC_TTS_and_MultiBand_MelGAN_Example.ipynb)
- [notebooks/DDC_TTS_and_ParallelWaveGAN_Example.ipynb](notebooks/DDC_TTS_and_ParallelWaveGAN_Example.ipynb)
- [notebooks/dataset_analysis/CheckSpectrograms.ipynb](notebooks/dataset_analysis/CheckSpectrograms.ipynb)
- [tests/test_audio.py](tests/test_audio.py)
- [tests/test_tacotron2_tf_model.py](tests/test_tacotron2_tf_model.py)

</details>



The Audio Processing Pipeline in Mozilla TTS handles all audio-related operations, from loading audio files to generating spectrograms and converting spectrograms back to audio. This document explains the key components and functionality of this critical system that bridges between raw audio data and the spectral representations used by TTS models.

For information about text preprocessing, see the [Text Processing Pipeline](#2.1).

## Overview

The audio processing pipeline is essential in both the training and inference phases of the TTS system. During training, it converts audio files to spectrograms used as targets for TTS models. During inference, it helps convert generated spectrograms back to audio waveforms.

Here's an overview of the audio processing pipeline:

```mermaid
graph TD
    A["Audio File"] --> B["load_wav"]
    B --> C["Audio Waveform"]
    C --> D["Preprocessing"]
    D --> E1["spectrogram"]
    D --> E2["melspectrogram"]
    E1 --> F1["Linear Spectrogram"]
    E2 --> F2["Mel Spectrogram"]
    F1 --> G1["normalize"]
    F2 --> G2["normalize"]
    G1 --> H1["Normalized Spectrogram"]
    G2 --> H2["Normalized Mel Spectrogram"]
    H1 --> I1["inv_spectrogram"]
    H2 --> I2["inv_melspectrogram"]
    I1 --> J["Reconstructed Audio"]
    I2 --> J
    J --> K["save_wav"]
    K --> L["Output Audio File"]
```

Sources: [TTS/utils/audio.py:10-376]()

## AudioProcessor Class

The `AudioProcessor` class is the core of the audio processing pipeline, providing methods for all audio-related operations.

The class takes numerous parameters that control how audio is processed:

| Parameter | Description |
|-----------|-------------|
| `sample_rate` | The sampling rate of audio files |
| `num_mels` | Number of mel frequency bins |
| `min_level_db`, `ref_level_db` | dB parameters for handling audio levels |
| `frame_shift_ms`, `frame_length_ms` | Parameters for frame-based processing |
| `fft_size` | Size of the FFT window |
| `hop_length`, `win_length` | STFT parameters |
| `preemphasis` | Coefficient for preemphasis filter |
| `signal_norm`, `symmetric_norm`, `max_norm`, `clip_norm` | Normalization parameters |
| `mel_fmin`, `mel_fmax` | Frequency range for mel filters |
| `griffin_lim_iters` | Number of iterations for Griffin-Lim algorithm |
| `do_trim_silence` | Whether to trim silence from audio |
| `do_sound_norm` | Whether to normalize audio amplitude |
| `stats_path` | Path to mean/std stats for normalization |

Sources: [TTS/utils/audio.py:11-89]()

## Audio Loading and Preprocessing

The pipeline starts with loading audio files using the `load_wav` method:

```python
def load_wav(self, filename, sr=None):
    if self.resample:
        x, sr = librosa.load(filename, sr=self.sample_rate)
    elif sr is None:
        x, sr = sf.read(filename)
        assert self.sample_rate == sr, "%s vs %s"%(self.sample_rate, sr)
    else:
        x, sr = librosa.load(filename, sr=sr)
    if self.do_trim_silence:
        try:
            x = self.trim_silence(x)
        except ValueError:
            print(f' [!] File cannot be trimmed for silence - {filename}')
    if self.do_sound_norm:
        x = self.sound_norm(x)
    return x
```

This method:
1. Loads the audio file using either `librosa` or `soundfile`
2. Optionally resamples the audio to the desired sample rate
3. Optionally trims silence from the audio
4. Optionally normalizes the audio amplitude

Sources: [TTS/utils/audio.py:327-342]()

### Preprocessing Operations

Several preprocessing operations can be applied to the audio:

1. **Silence Trimming**: Removing silence from the beginning and end of audio
2. **Sound Normalization**: Normalizing audio amplitude to a standard range
3. **Preemphasis**: Applying a high-pass filter to emphasize higher frequencies

Sources: [TTS/utils/audio.py:306-324](), [TTS/utils/audio.py:203-211]()

## Spectrogram Generation

The pipeline can generate two types of spectrograms:

### Standard Spectrogram

Created using the `spectrogram` method:

```python
def spectrogram(self, y):
    if self.preemphasis != 0:
        D = self._stft(self.apply_preemphasis(y))
    else:
        D = self._stft(y)
    S = self._amp_to_db(np.abs(D))
    return self.normalize(S)
```

This method:
1. Optionally applies preemphasis
2. Computes the Short-time Fourier Transform (STFT)
3. Converts amplitude to dB scale
4. Normalizes the spectrogram

Sources: [TTS/utils/audio.py:220-226]()

### Mel Spectrogram

Created using the `melspectrogram` method:

```python
def melspectrogram(self, y):
    if self.preemphasis != 0:
        D = self._stft(self.apply_preemphasis(y))
    else:
        D = self._stft(y)
    S = self._amp_to_db(self._linear_to_mel(np.abs(D)))
    return self.normalize(S)
```

This method:
1. Optionally applies preemphasis
2. Computes the STFT
3. Converts the linear spectrogram to mel scale using mel filter banks
4. Converts amplitude to dB scale
5. Normalizes the mel spectrogram

The mel filter banks are created during initialization using the `_build_mel_basis` method.

Sources: [TTS/utils/audio.py:228-234](), [TTS/utils/audio.py:93-101]()

Here's a diagram of the spectrogram generation process:

```mermaid
graph TD
    A["Audio Waveform"] --> B{"preemphasis != 0"}
    B -->|"Yes"| C1["apply_preemphasis"]
    B -->|"No"| D["_stft"]
    C1 --> D
    D --> E["abs(D)"]
    E --> F1["Linear Spectrogram"]
    E --> F2["_linear_to_mel"]
    F1 --> G1["_amp_to_db"]
    F2 --> G2["_amp_to_db"]
    G1 --> H1["normalize"]
    G2 --> H2["normalize"]
    H1 --> I1["Normalized Linear Spectrogram"]
    H2 --> I2["Normalized Mel Spectrogram"]
```

Sources: [TTS/utils/audio.py:214-234]()

## Normalization Process

Spectrograms are normalized using the `normalize` method. This method supports two types of normalization:

1. **Mean-variance scaling**: Using a scaler object that applies z-normalization
2. **Range normalization**: Scaling values to a specific range
   - If `symmetric_norm` is `True`, values are scaled to `[-max_norm, max_norm]`
   - If `symmetric_norm` is `False`, values are scaled to `[0, max_norm]`
   - If `clip_norm` is `True`, values are clipped to the target range

The `denormalize` method reverses this process.

Sources: [TTS/utils/audio.py:112-139](), [TTS/utils/audio.py:141-166]()

Here's a diagram of the normalization process:

```mermaid
graph TD
    A["Spectrogram"] --> B{"signal_norm?"}
    B -->|"No"| C["Return Original"]
    B -->|"Yes"| D{"Has scaler?"}
    D -->|"Yes"| E["Apply mean-var scaling"]
    D -->|"No"| F["S -= ref_level_db"]
    F --> G["S_norm = (S - min_level_db) / (-min_level_db)"]
    G --> H{"symmetric_norm?"}
    H -->|"Yes"| I["S_norm = (2 * max_norm) * S_norm - max_norm"]
    H -->|"No"| J["S_norm = max_norm * S_norm"]
    I --> K1{"clip_norm?"}
    J --> K2{"clip_norm?"}
    K1 -->|"Yes"| L1["Clip to [-max_norm, max_norm]"]
    K2 -->|"Yes"| L2["Clip to [0, max_norm]"]
    K1 -->|"No"| M1["Return S_norm"]
    K2 -->|"No"| M2["Return S_norm"]
    L1 --> M1
    L2 --> M2
    E --> N["Return Scaled"]
```

Sources: [TTS/utils/audio.py:112-139]()

## Audio Reconstruction

### Griffin-Lim Algorithm

The pipeline converts spectrograms back to audio using the Griffin-Lim algorithm, an iterative phase reconstruction method:

```python
def _griffin_lim(self, S):
    angles = np.exp(2j * np.pi * np.random.rand(*S.shape))
    S_complex = np.abs(S).astype(np.complex)
    y = self._istft(S_complex * angles)
    for _ in range(self.griffin_lim_iters):
        angles = np.exp(1j * np.angle(self._stft(y)))
        y = self._istft(S_complex * angles)
    return y
```

The algorithm works by:
1. Initializing random phases
2. Converting the spectrogram to complex-valued STFT
3. Performing inverse STFT to get audio
4. Iteratively refining the phases to minimize the error

Sources: [TTS/utils/audio.py:276-283]()

### Inverse Mel Spectrogram

The `inv_melspectrogram` method converts a mel spectrogram back to audio:

```python
def inv_melspectrogram(self, mel_spectrogram):
    '''Converts melspectrogram to waveform using librosa'''
    D = self.denormalize(mel_spectrogram)
    S = self._db_to_amp(D)
    S = self._mel_to_linear(S)  # Convert back to linear
    if self.preemphasis != 0:
        return self.apply_inv_preemphasis(self._griffin_lim(S**self.power))
    return self._griffin_lim(S**self.power)
```

This process involves:
1. Denormalizing the mel spectrogram
2. Converting from dB scale to amplitude
3. Converting from mel scale to linear scale
4. Applying Griffin-Lim algorithm for phase reconstruction
5. Optionally applying inverse preemphasis

Sources: [TTS/utils/audio.py:245-252]()

Here's a diagram of the audio reconstruction process:

```mermaid
graph TD
    A1["Normalized Linear Spectrogram"] --> B1["denormalize"]
    A2["Normalized Mel Spectrogram"] --> B2["denormalize"]
    B1 --> C1["_db_to_amp"]
    B2 --> C2["_db_to_amp"]
    C2 --> D["_mel_to_linear"]
    C1 --> E1{"preemphasis != 0"}
    D --> E2{"preemphasis != 0"}
    E1 -->|"Yes"| F1["_griffin_lim(S**power)"]
    E2 -->|"Yes"| F2["_griffin_lim(S**power)"]
    E1 -->|"No"| G1["_griffin_lim(S**power)"]
    E2 -->|"No"| G2["_griffin_lim(S**power)"]
    F1 --> H1["apply_inv_preemphasis"]
    F2 --> H2["apply_inv_preemphasis"]
    H1 --> I["Reconstructed Audio"]
    H2 --> I
    G1 --> I
    G2 --> I
```

Sources: [TTS/utils/audio.py:236-252]()

## Audio Saving

Finally, the pipeline can save audio using the `save_wav` method:

```python
def save_wav(self, wav, path):
    wav_norm = wav * (32767 / max(0.01, np.max(np.abs(wav))))
    scipy.io.wavfile.write(path, self.sample_rate, wav_norm.astype(np.int16))
```

This method:
1. Normalizes the audio to fit within the int16 range
2. Saves the audio to disk using `scipy.io.wavfile.write`

Sources: [TTS/utils/audio.py:344-346]()

## Integration with TTS System

The audio processing pipeline is integrated with the larger TTS system, serving both the training and inference phases:

```mermaid
graph TD
    A["Text Input"] --> B["Text Processing Pipeline"]
    B --> C["TTS Model"]
    C --> D["Mel Spectrogram"]
    D --> E["Vocoder Model"]
    E --> F["Audio Output"]
    
    subgraph "Audio Processing Pipeline"
        AA["Audio Training Files"] --> BB["AudioProcessor.load_wav"]
        BB --> CC["Audio Waveform"]
        CC --> DD["Preprocessing"]
        DD --> EE["AudioProcessor.melspectrogram"]
        EE --> FF["Mel Spectrogram"]
        FF --> GG["TTS Model Training Target"]
        
        HH["Generated Mel Spectrogram"] --> II["AudioProcessor.inv_melspectrogram"]
        II --> JJ["Reconstructed Audio"]
        JJ --> KK["AudioProcessor.save_wav"]
    end
    
    AA --> LL["Vocoder Training"]
    D --> HH
    GG --> C
```

Sources: [TTS/utils/audio.py:10-376]()

## Usage Examples

Here's a simple example of using the `AudioProcessor` to process audio:

```python
# Initialize the audio processor
ap = AudioProcessor(
    sample_rate=22050,
    num_mels=80,
    min_level_db=-100,
    ref_level_db=20,
    fft_size=1024,
    hop_length=256,
    win_length=1024,
    preemphasis=0.0,
    signal_norm=True,
    symmetric_norm=True,
    max_norm=4.0,
    clip_norm=True,
    mel_fmin=0,
    mel_fmax=8000.0,
    griffin_lim_iters=60,
    do_trim_silence=True,
    trim_db=60,
    do_sound_norm=True
)

# Load audio
wav = ap.load_wav("example.wav")

# Generate mel spectrogram
mel_spec = ap.melspectrogram(wav)

# Reconstruct audio from mel spectrogram
reconstructed_wav = ap.inv_melspectrogram(mel_spec)

# Save the reconstructed audio
ap.save_wav(reconstructed_wav, "reconstructed.wav")
```

Sources: [tests/test_audio.py:17-141](), [notebooks/DDC_TTS_and_ParallelWaveGAN_Example.ipynb:226-227]()

The audio processing pipeline is a versatile tool for speech synthesis tasks including:
- Preparing training data for TTS models
- Converting model outputs to audio
- Analyzing audio characteristics
- Experimenting with different spectral representations

Sources: [tests/test_audio.py:23-155]()

---

# Page: Models

# Models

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
- [TTS/tts/utils/generic_utils.py](TTS/tts/utils/generic_utils.py)
- [TTS/utils/io.py](TTS/utils/io.py)

</details>



This page provides an overview of the various model architectures implemented in Mozilla TTS. It covers the core model types used in the Text-to-Speech pipeline, their relationships, and key characteristics. For detailed information about training specific models, see [Training](#5); for usage in deployment scenarios, see [Deployment](#6).

## Purpose and Components

Mozilla TTS implements a two-stage approach to speech synthesis:

1. **Text-to-Spectrogram (TTS) Models**: Convert text input to mel spectrograms
2. **Vocoder Models**: Transform mel spectrograms into audible waveforms
3. **Speaker Encoder Models**: Generate speaker embeddings for multi-speaker synthesis

Together, these models form a complete pipeline for generating natural-sounding speech from text input.

## Model Architecture Overview

### TTS Pipeline Architecture

```mermaid
graph TD
    TextInput["Text Input"] --> TTS["TTS Models"]
    TTS --> |"Mel Spectrogram"| Vocoder["Vocoder Models"]
    Vocoder --> |"Waveform"| Audio["Audio Output"]
    
    SpeakerEncoder["Speaker Encoder"] -.->|"Speaker Embedding"| TTS
    
    subgraph "TTS Models"
        Tacotron["Tacotron"]
        Tacotron2["Tacotron2"]
        GlowTTS["Glow-TTS"]
        SpeedySpeech["SpeedySpeech"]
    end
    
    subgraph "Vocoder Models"
        MelGAN["MelGAN"]
        MBMG["MultiBand-MelGAN"]
        PWGAN["ParallelWaveGAN"]
        WaveRNN["WaveRNN"]
        WaveGrad["WaveGrad"]
    end
```

Sources: [README.md:54-92](), [TTS/bin/synthesize.py:176-214]()

### Model Implementation and Initialization

```mermaid
graph LR
    ConfigJson["config.json"] --> |"load_config()"| ModelConfig["Model Config"]
    ModelConfig --> |"setup_model()"| ModelInit["Model Initialization"]
    
    ModelInit --> TTSModel["TTS Model"]
    ModelInit --> VocoderModel["Vocoder Model"]
    
    TTSModel --> |"tts()"| Synthesizer["Synthesizer"]
    VocoderModel --> |"vocoder_infer()"| Synthesizer
    
    Synthesizer --> CLI["Command Line Interface"]
    Synthesizer --> Server["Web Server API"]
    
    SpeakerEmbedding["Speaker Embedding"] -.-> TTSModel
```

Sources: [TTS/tts/utils/generic_utils.py:47-135](), [TTS/bin/synthesize.py:176-214](), [TTS/server/server.py:77-108]()

## Text-to-Spectrogram (TTS) Models

Mozilla TTS implements several text-to-spectrogram models that convert text into mel spectrograms:

### Model Comparison

| Model | Type | Inference Speed | Training Difficulty | Key Features |
|-------|------|----------------|---------------------|--------------|
| Tacotron | Autoregressive | Slow | Moderate | Original sequence-to-sequence with attention |
| Tacotron2 | Autoregressive | Slow | Moderate | Improved attention and audio quality |
| Glow-TTS | Non-autoregressive | Fast | High | Parallel generation with flow-based architecture |
| SpeedySpeech | Non-autoregressive | Fast | Moderate | Lightweight model optimized for speed |

Sources: [README.md:69-74](), [TTS/tts/utils/generic_utils.py:47-135]()

### Tacotron and Tacotron2

Tacotron and Tacotron2 are sequence-to-sequence models with attention mechanisms that generate mel spectrograms frame by frame.

```mermaid
graph TD
    Text["Text Input"] --> Encoder["Encoder"]
    Encoder --> Attention["Attention Mechanism"]
    
    Attention --> Decoder["Decoder"]
    Decoder --> PostNet["PostNet"]
    PostNet --> MelSpec["Mel Spectrogram"]
    
    StopNet["StopNet"] --> |"End Detection"| Decoder
    
    SpeakerEmbed["Speaker Embedding"] -.-> Encoder
    GST["Global Style Tokens"] -.-> Attention
```

Key configurations:
- `r`: Reduction factor (frames predicted per decoder step)
- `attention_type`: Options include 'graves', 'original', 'dynamic_convolution' 
- `forward_attn`: Enable forward attention for better alignment
- `double_decoder_consistency`: Improves attention tracking consistency
- `separate_stopnet`: Separate network for end-of-sequence detection

Sources: [TTS/tts/utils/generic_utils.py:51-103](), [README.md:76-80]()

### Glow-TTS

Glow-TTS is a flow-based non-autoregressive model that enables faster inference through parallel generation.

```mermaid
graph TD
    Text["Text Input"] --> TextEncoder["Text Encoder"]
    TextEncoder --> DurationPredictor["Duration Predictor"]
    DurationPredictor --> LengthRegulator["Length Regulator"]
    LengthRegulator --> FlowDecoder["Flow Decoder"]
    FlowDecoder --> MelSpec["Mel Spectrogram"]
    
    SpeakerEmbed["Speaker Embedding"] -.-> TextEncoder
```

Key configurations:
- `hidden_channels_enc`: Encoder hidden channels
- `hidden_channels_dec`: Decoder hidden channels
- `hidden_channels_dp`: Duration predictor hidden channels
- `encoder_type`: Type of encoder architecture
- `num_flow_blocks_dec`: Number of flow blocks in decoder

Sources: [TTS/tts/utils/generic_utils.py:104-124](), [README.md:73]()

### SpeedySpeech

SpeedySpeech is a non-autoregressive model designed for fast, efficient inference.

```mermaid
graph TD
    Text["Text Input"] --> Encoder["Encoder"]
    Encoder --> DurationPredictor["Duration Predictor"]
    DurationPredictor --> LengthRegulator["Length Regulator"]
    LengthRegulator --> Decoder["Decoder"]
    Decoder --> MelSpec["Mel Spectrogram"]
```

Key configurations:
- `hidden_channels`: Number of hidden channels
- `positional_encoding`: Positional encoding method
- `encoder_type` and `encoder_params`: Encoder architecture
- `decoder_type` and `decoder_params`: Decoder architecture

Sources: [TTS/tts/utils/generic_utils.py:125-134](), [README.md:74]()

## Vocoder Models

Vocoder models convert mel spectrograms into audio waveforms. Mozilla TTS supports both autoregressive and non-autoregressive vocoder architectures.

### Vocoder Comparison

| Model | Type | Inference Speed | Audio Quality | Key Features |
|-------|------|----------------|---------------|--------------|
| MelGAN | GAN-based, non-autoregressive | Fast | Good | Fully convolutional |
| MultiBandMelGAN | GAN-based, non-autoregressive | Very Fast | Good | Multi-band processing |
| ParallelWaveGAN | GAN-based, non-autoregressive | Fast | Very Good | Multi-resolution STFT loss |
| WaveRNN | Autoregressive | Moderate | Excellent | High-quality synthesis |
| WaveGrad | Diffusion-based | Adjustable | Excellent | Quality/speed trade-off |

Sources: [README.md:86-92]()

### GAN-based Vocoders

MelGAN, MultiBandMelGAN, and ParallelWaveGAN use generative adversarial networks for non-autoregressive waveform generation.

```mermaid
graph TD
    MelSpec["Mel Spectrogram"] --> Upsampling["Upsampling Network"]
    Upsampling --> ResBlocks["Residual Blocks"]
    ResBlocks --> WaveformGen["Waveform Generator"]
    WaveformGen --> Audio["Audio Waveform"]
    
    Audio --> Discriminator["Discriminator"]
    Discriminator --> |"Adversarial Loss"| WaveformGen
```

Sources: [README.md:87-89]()

### WaveRNN

WaveRNN is an autoregressive neural vocoder that generates high-quality audio waveforms.

```mermaid
graph TD
    MelSpec["Mel Spectrogram"] --> UpsampleNet["Upsample Network"]
    UpsampleNet --> CondStack["Conditioning Stack"]
    
    CondStack --> RNN["RNN Layer"]
    RNN --> SplitOutputs["Split Outputs"]
    
    SplitOutputs --> CoarseLogits["Coarse Logits"]
    SplitOutputs --> FineLogits["Fine Logits"]
    
    CoarseLogits --> Sampling["Sampling"]
    FineLogits --> Sampling
    
    Sampling --> Audio["Audio Waveform"]
```

Sources: [README.md:91]()

### WaveGrad

WaveGrad is a diffusion-based model that generates waveforms through an iterative denoising process.

```mermaid
graph TD
    MelSpec["Mel Spectrogram"] --> Conditioning["Conditioning Network"]
    Noise["Random Noise"] --> DiffusionProcess["Diffusion Process"]
    Conditioning --> DiffusionProcess
    DiffusionProcess --> |"Iterative Denoising"| Audio["Audio Waveform"]
```

Sources: [README.md:92]()

## Speaker Encoder Models

Speaker encoder models generate fixed-dimension embeddings that represent speaker characteristics, enabling multi-speaker synthesis and voice cloning capabilities.

```mermaid
graph TD
    RefAudio["Reference Audio"] --> MFCC["MFCC Features"]
    MFCC --> Encoder["Speaker Encoder"]
    Encoder --> Embedding["Speaker Embedding"]
    
    Embedding --> |"Conditions"| TTSModel["TTS Model"]
```

Mozilla TTS implements two main speaker encoder approaches:
- **GE2E (Generalized End-to-End)**: Uses generalized end-to-end loss for speaker verification
- **Angular Loss**: Uses angular prototypical loss for improved speaker discrimination

Speaker embeddings can be integrated with all TTS models to enable multi-speaker synthesis.

Sources: [README.md:82-84]()

## Model Configuration and Initialization

Models are configured through JSON configuration files that define architecture parameters, training settings, and audio processing options. The initialization process loads these configurations and constructs the appropriate model architecture.

Key steps in model initialization:
1. Load configuration file with `load_config()`
2. Initialize model with `setup_model()`
3. Load model weights from checkpoints
4. Create a Synthesizer that combines TTS and vocoder models

Sources: [TTS/utils/io.py:33-48](), [TTS/tts/utils/generic_utils.py:47-135](), [TTS/bin/synthesize.py:146-177]()

## Model Usage and Interfaces

Mozilla TTS provides multiple interfaces for using the trained models:

### Command Line Interface

The CLI provides easy access to TTS functionality for generating speech with pre-trained or custom models:

```bash
tts --text "Text for TTS" \
    --model_name "<type>/<language>/<dataset>/<model_name>" \
    --vocoder_name "<type>/<language>/<dataset>/<model_name>" \
    --out_path output/speech.wav
```

Sources: [TTS/bin/synthesize.py:16-214](), [README.md:156-189]()

### Web Server API

The server component provides a web interface for TTS services:

```bash
python TTS/server/server.py \
    --model_name "tts_models/en/ljspeech/tacotron2-DCA" \
    --vocoder_name "vocoder_models/en/ljspeech/multiband-melgan"
```

This exposes an API endpoint at `/api/tts` for text-to-speech conversion.

Sources: [TTS/server/server.py:1-116](), [TTS/server/README.md:1-66]()

### Python API

For programmatic access, the Synthesizer class provides a Python API:

```python
from TTS.utils.synthesizer import Synthesizer

synthesizer = Synthesizer(
    tts_checkpoint="path/to/model.pth.tar",
    tts_config="path/to/config.json",
    vocoder_checkpoint="path/to/vocoder.pth.tar",
    vocoder_config="path/to/vocoder_config.json"
)

wav = synthesizer.tts("Text to be synthesized")
```

Sources: [TTS/bin/synthesize.py:176-214](), [TTS/server/server.py:77-108]()

## Pre-trained Models

Mozilla TTS provides numerous pre-trained models for different languages and datasets. These are stored in a model registry defined in the `.models.json` file and can be accessed by name. Available models can be listed with:

```bash
tts --list_models
```

Sources: [TTS/bin/synthesize.py:146-164](), [TTS/.models.json:1-77]()

---

# Page: TTS Models

# TTS Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/bin/train_glow_tts.py](TTS/bin/train_glow_tts.py)
- [TTS/bin/train_speedy_speech.py](TTS/bin/train_speedy_speech.py)
- [TTS/bin/train_tacotron.py](TTS/bin/train_tacotron.py)
- [TTS/bin/train_vocoder_gan.py](TTS/bin/train_vocoder_gan.py)
- [TTS/bin/train_vocoder_wavegrad.py](TTS/bin/train_vocoder_wavegrad.py)
- [TTS/bin/train_vocoder_wavernn.py](TTS/bin/train_vocoder_wavernn.py)
- [TTS/tts/configs/glow_tts_gated_conv.json](TTS/tts/configs/glow_tts_gated_conv.json)
- [TTS/tts/datasets/TTSDataset.py](TTS/tts/datasets/TTSDataset.py)
- [TTS/tts/layers/generic/wavenet.py](TTS/tts/layers/generic/wavenet.py)
- [TTS/tts/layers/glow_tts/decoder.py](TTS/tts/layers/glow_tts/decoder.py)
- [TTS/tts/layers/glow_tts/duration_predictor.py](TTS/tts/layers/glow_tts/duration_predictor.py)
- [TTS/tts/layers/glow_tts/encoder.py](TTS/tts/layers/glow_tts/encoder.py)
- [TTS/tts/layers/glow_tts/glow.py](TTS/tts/layers/glow_tts/glow.py)
- [TTS/tts/layers/glow_tts/transformer.py](TTS/tts/layers/glow_tts/transformer.py)
- [TTS/tts/layers/speedy_speech/decoder.py](TTS/tts/layers/speedy_speech/decoder.py)
- [TTS/tts/layers/speedy_speech/duration_predictor.py](TTS/tts/layers/speedy_speech/duration_predictor.py)
- [TTS/tts/layers/speedy_speech/encoder.py](TTS/tts/layers/speedy_speech/encoder.py)
- [TTS/tts/layers/tacotron.py](TTS/tts/layers/tacotron.py)
- [TTS/tts/layers/tacotron2.py](TTS/tts/layers/tacotron2.py)
- [TTS/tts/models/glow_tts.py](TTS/tts/models/glow_tts.py)
- [TTS/tts/models/speedy_speech.py](TTS/tts/models/speedy_speech.py)
- [TTS/tts/tf/layers/tacotron2.py](TTS/tts/tf/layers/tacotron2.py)
- [TTS/tts/utils/synthesis.py](TTS/tts/utils/synthesis.py)
- [TTS/vocoder/configs/universal_fullband_melgan.json](TTS/vocoder/configs/universal_fullband_melgan.json)
- [tests/inputs/test_config.json](tests/inputs/test_config.json)
- [tests/inputs/test_glow_tts.json](tests/inputs/test_glow_tts.json)
- [tests/inputs/test_speedy_speech.json](tests/inputs/test_speedy_speech.json)
- [tests/outputs/dummy_model_config.json](tests/outputs/dummy_model_config.json)
- [tests/test_glow_tts.py](tests/test_glow_tts.py)
- [tests/test_layers.py](tests/test_layers.py)
- [tests/test_speedy_speech_layers.py](tests/test_speedy_speech_layers.py)
- [tests/test_speedy_speech_train.sh](tests/test_speedy_speech_train.sh)
- [tests/test_tacotron2_model.py](tests/test_tacotron2_model.py)
- [tests/test_tacotron_model.py](tests/test_tacotron_model.py)

</details>



This page documents the text-to-spectrogram models available in Mozilla TTS. These models represent the first stage of the two-stage TTS synthesis process, converting text input into intermediate spectrogram representations, which are then converted to audio by vocoder models (see [Vocoder Models](#3.2)).

## Overview of TTS Models

Text-to-Speech (TTS) models in Mozilla TTS convert input text (either characters or phonemes) into spectrograms. The framework supports several model architectures, each offering different trade-offs between synthesis quality, speed, and resource requirements.

```mermaid
graph TD
    subgraph "TTS Process"
        Text["Text Input"] --> TextProc["Text Processing"]
        TextProc --> |"Phonemes/Characters"| TTSModel["TTS Model"]
        TTSModel --> |"Mel Spectrogram"| Vocoder["Vocoder Model"]
        Vocoder --> Audio["Audio Output"]
    end
    
    subgraph "Available TTS Models"
        Tacotron["Tacotron"]
        Tacotron2["Tacotron2"]
        GlowTTS["Glow-TTS"]
        SpeedySpeech["SpeedySpeech"]
    end
    
    TTSModel --- Available
```

Sources: [TTS/tts/utils/synthesis.py:166-179](), [TTS/bin/train_tacotron.py](), [TTS/bin/train_glow_tts.py](), [TTS/bin/train_speedy_speech.py]()

## Model Architectures

### Tacotron/Tacotron2

Tacotron and Tacotron2 are autoregressive sequence-to-sequence models with attention mechanisms. They generate spectrograms frame by frame, which provides high-quality synthesis but at the cost of slower inference speed.

```mermaid
graph TD
    subgraph "Tacotron/Tacotron2"
        Text["Text Input"] --> Embed["Character Embedding"]
        Embed --> Encoder["Encoder"]
        Encoder --> Attention["Attention Mechanism"]
        
        Attention --> Decoder["Decoder"]
        Decoder --> PostNet["PostNet"]
        PostNet --> MelSpec["Mel Spectrogram"]
        
        Decoder --> |"Controls"| Attention
        Decoder --> StopNet["Stop Token Prediction"]
        
        SpeakerEmbed["Speaker Embedding (optional)"] -.- Encoder
        GST["Global Style Tokens (optional)"] -.- Attention
    end
```

Key features:
- **Encoder**: Processes input text embeddings
- **Attention**: Aligns encoder and decoder states
- **Decoder**: Generates spectrogram frames autoregressively
- **PostNet**: Refines the generated spectrograms
- **Stop Token Prediction**: Determines when to stop generation

Tacotron2 improvements:
- Location-sensitive attention
- Forward attention for faster convergence
- Double decoder consistency option for better alignment
- GST (Global Style Tokens) for style control

Sources: [TTS/tts/layers/tacotron.py](), [tests/test_tacotron_model.py:31-90](), [tests/test_tacotron2_model.py:26-77](), [TTS/tts/layers/tacotron2.py]()

### Glow-TTS

Glow-TTS is a flow-based generative model that enables fast, parallel synthesis. It uses normalizing flows and explicit duration prediction.

```mermaid
graph TD
    subgraph "Glow-TTS"
        Text["Text Input"] --> Embed["Character Embedding"]
        Embed --> Encoder["Encoder"]
        
        Encoder --> Mean["Mean (μ)"]
        Encoder --> LogScale["Log Scale (log σ)"]
        Encoder --> DurPredictor["Duration Predictor"]
        
        DurPredictor --> Expand["Length Regulator"]
        Mean & LogScale --> Expand
        
        Expand --> Decoder["Flow-based Decoder"]
        Decoder --> MelSpec["Mel Spectrogram"]
        
        SpeakerEmbed["Speaker Embedding (optional)"] -.- Encoder
    end
```

Key features:
- **Flow-based Architecture**: Uses normalizing flows for transformation
- **Parallel Synthesis**: Non-autoregressive generation for faster inference
- **Duration Predictor**: Explicitly predicts phoneme durations
- **Multiple Encoder Options**: Supports transformer or convolutional encoders

Sources: [TTS/tts/models/glow_tts.py:12-213](), [TTS/tts/layers/glow_tts/encoder.py:14-186](), [TTS/tts/layers/glow_tts/decoder.py:54-175](), [TTS/bin/train_glow_tts.py:83-176]()

### SpeedySpeech

SpeedySpeech is a feed-forward CNN-based model designed for fast synthesis. It uses a convolutional architecture with explicit duration prediction similar to Glow-TTS, but with a simpler decoder structure.

```mermaid
graph TD
    subgraph "SpeedySpeech"
        Text["Text Input"] --> Embed["Character Embedding"]
        Embed --> Encoder["Convolutional Encoder"]
        
        Encoder --> EncoderOut["Encoder Output"]
        EncoderOut --> DurPredictor["Duration Predictor"]
        
        DurPredictor --> Expand["Length Regulator"]
        EncoderOut --> Expand
        
        Expand --> |"Expanded Encodings"| Decoder["Convolutional Decoder"]
        Decoder --> MelSpec["Mel Spectrogram"]
        
        PosEnc["Positional Encoding"] -.- Expand
        SpeakerEmbed["Speaker Embedding (optional)"] -.- Encoder
    end
```

Key features:
- **Convolutional Architecture**: Uses residual convolutions for encoder and decoder
- **Explicit Duration Prediction**: Like Glow-TTS, predicts phoneme durations
- **Non-autoregressive**: Parallel synthesis for faster inference
- **Positional Encoding**: Optional positional encoding for expanded encodings
- **Lightweight Design**: ~3M parameters, making it efficient for deployment

Sources: [TTS/tts/models/speedy_speech.py:10-199](), [TTS/tts/layers/speedy_speech/encoder.py:130-209](), [TTS/tts/layers/speedy_speech/decoder.py:134-192]()

## Common Components and Features

### Duration Prediction

Non-autoregressive models (Glow-TTS and SpeedySpeech) use duration predictors that learn to predict how many acoustic frames should be generated for each input phoneme/character.

```mermaid
graph LR
    subgraph "Duration Prediction"
        EncoderOutput["Encoder Output"] --> DurPredictor["Duration Predictor"]
        DurPredictor --> |"Log Durations"| LengthRegulator["Length Regulator"]
        EncoderOutput --> LengthRegulator
        LengthRegulator --> |"Expanded Features"| Decoder["Decoder"]
    end
```

Sources: [TTS/tts/layers/glow_tts/duration_predictor.py:7-57](), [TTS/tts/layers/speedy_speech/duration_predictor.py:6-39]()

### Speaker Embedding

For multi-speaker models, Mozilla TTS supports two approaches to speaker conditioning:

1. **Internal Speaker Embeddings**: Learned embeddings from speaker IDs
2. **External Speaker Embeddings**: Pre-computed speaker vectors from a speaker encoder

```mermaid
graph TD
    subgraph "Speaker Embedding Integration"
        direction LR
        InputText["Input Text"] --> Encoder["TTS Encoder"]
        
        subgraph "Internal Embeddings"
            SpeakerID["Speaker ID"] --> EmbeddingLayer["Speaker Embedding Layer"]
            EmbeddingLayer --> NormalizedEmbed["Normalized Embedding"]
        end
        
        subgraph "External Embeddings"
            PrecomputedEmbed["Precomputed Speaker Embedding"] --> Normalize["Normalize Vector"]
        end
        
        NormalizedEmbed --> Concat["Concatenate/Sum with Features"]
        Normalize --> Concat
        
        Encoder --> EncoderOutput["Encoder Output"]
        Concat --> EncoderOutput
        EncoderOutput --> Decoder["TTS Decoder"]
    end
```

Sources: [TTS/tts/models/glow_tts.py:114-117](), [TTS/tts/models/speedy_speech.py:74-81](), [TTS/bin/train_tacotron.py:95-108]()

### Global Style Tokens (GST)

Global Style Tokens enable style control in Tacotron models by learning a set of embedding vectors that capture different speech styles.

Sources: [tests/test_tacotron_model.py:155-240](), [tests/test_tacotron2_model.py:132-186]()

## Training Process

The training process for TTS models follows a similar pattern across architectures:

```mermaid
graph TD
    subgraph "TTS Model Training"
        DataLoad["Load Text/Audio Data"] --> Preprocess["Preprocess Text/Audio"]
        Preprocess --> ForwardPass["Forward Pass"]
        ForwardPass --> ComputeLoss["Compute Loss"]
        ComputeLoss --> Backprop["Backpropagation"]
        Backprop --> UpdateParams["Update Parameters"]
        UpdateParams --> NextBatch["Next Batch"]
        NextBatch --> ForwardPass
    end
    
    subgraph "Loss Components"
        SpecLoss["Spectrogram Loss"]
        DurLoss["Duration Loss (Glow-TTS/SpeedySpeech)"]
        StopLoss["Stop Token Loss (Tacotron)"]
        AttentionLoss["Attention Loss"]
    end
    
    ComputeLoss --- Loss
```

Key differences in training:
- **Tacotron/Tacotron2**: Trains with teacher forcing and learns alignments implicitly through attention
- **Glow-TTS**: Uses maximum likelihood training with normalizing flows and monotonic alignment search
- **SpeedySpeech**: Requires pre-computed phoneme durations from another model

Sources: [TTS/bin/train_tacotron.py:132-328](), [TTS/bin/train_glow_tts.py:161-320](), [TTS/bin/train_speedy_speech.py:142-317]()

## Inference Process

During inference, the models generate spectrograms from input text:

```mermaid
graph LR
    subgraph "Inference Pipeline"
        Text["Text Input"] --> Phonemize["Phonemize (optional)"]
        Phonemize --> Embed["Embed Text"]
        Embed --> TTS["TTS Model Inference"]
        TTS --> Spec["Mel Spectrogram"]
        Spec --> Vocoder["Vocoder"]
        Vocoder --> Audio["Audio Output"]
    end
```

Key differences in inference:
- **Tacotron/Tacotron2**: Generate frames autoregressively (one at a time)
- **Glow-TTS/SpeedySpeech**: Generate all frames in parallel after predicting durations

Sources: [TTS/tts/utils/synthesis.py:197-280]()

## Model Configuration and Parameters

Each model has specific configuration parameters defined in JSON configuration files. Here are some key parameters for each model:

### Tacotron/Tacotron2
- `r`: Reduction factor (frames generated per step)
- `attention_type`: Type of attention mechanism
- `use_forward_attn`: Enable/disable forward attention
- `bidirectional_decoder`: Enable/disable bidirectional decoder
- `stopnet`: Enable/disable stop token prediction

### Glow-TTS
- `hidden_channels_enc`: Encoder hidden channels
- `hidden_channels_dec`: Decoder hidden channels
- `use_encoder_prenet`: Enable/disable encoder prenet
- `encoder_type`: "transformer" or "gated_conv"
- `num_flow_blocks_dec`: Number of flow blocks in decoder

### SpeedySpeech
- `hidden_channels`: Hidden channel dimensions
- `positional_encoding`: Enable/disable positional encoding
- `encoder_type`: "transformer" or "residual_conv_bn"
- `decoder_type`: "transformer", "residual_conv_bn", or "wavenet"

Sources: [tests/inputs/test_glow_tts.json](), [tests/inputs/test_speedy_speech.json](), [tests/inputs/test_config.json]()

---

# Page: Vocoder Models

# Vocoder Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/bin/compute_statistics.py](TTS/bin/compute_statistics.py)
- [TTS/bin/tune_wavegrad.py](TTS/bin/tune_wavegrad.py)
- [TTS/speaker_encoder/model.py](TTS/speaker_encoder/model.py)
- [TTS/tts/models/tacotron_abstract.py](TTS/tts/models/tacotron_abstract.py)
- [TTS/tts/utils/visual.py](TTS/tts/utils/visual.py)
- [TTS/utils/synthesizer.py](TTS/utils/synthesizer.py)
- [TTS/vocoder/configs/multiband_melgan_config_mozilla.json](TTS/vocoder/configs/multiband_melgan_config_mozilla.json)
- [TTS/vocoder/configs/wavegrad_libritts.json](TTS/vocoder/configs/wavegrad_libritts.json)
- [TTS/vocoder/configs/wavernn_config.json](TTS/vocoder/configs/wavernn_config.json)
- [TTS/vocoder/datasets/preprocess.py](TTS/vocoder/datasets/preprocess.py)
- [TTS/vocoder/datasets/wavegrad_dataset.py](TTS/vocoder/datasets/wavegrad_dataset.py)
- [TTS/vocoder/datasets/wavernn_dataset.py](TTS/vocoder/datasets/wavernn_dataset.py)
- [TTS/vocoder/layers/wavegrad.py](TTS/vocoder/layers/wavegrad.py)
- [TTS/vocoder/models/melgan_generator.py](TTS/vocoder/models/melgan_generator.py)
- [TTS/vocoder/models/parallel_wavegan_generator.py](TTS/vocoder/models/parallel_wavegan_generator.py)
- [TTS/vocoder/models/wavegrad.py](TTS/vocoder/models/wavegrad.py)
- [TTS/vocoder/models/wavernn.py](TTS/vocoder/models/wavernn.py)
- [TTS/vocoder/utils/distribution.py](TTS/vocoder/utils/distribution.py)
- [TTS/vocoder/utils/generic_utils.py](TTS/vocoder/utils/generic_utils.py)
- [tests/test_encoder.py](tests/test_encoder.py)
- [tests/test_wavegrad_layers.py](tests/test_wavegrad_layers.py)
- [tests/test_wavegrad_train.py](tests/test_wavegrad_train.py)

</details>



This page documents the vocoder models available in the Mozilla TTS system. Vocoder models convert mel spectrograms (generated by TTS models) into audio waveforms. They represent the second stage in the text-to-speech pipeline, after the text-to-spectrogram conversion handled by the [TTS Models](#3.1).

## Overview of Vocoder Models

Vocoders play a crucial role in the TTS pipeline by converting the compact frequency-domain representation (mel spectrograms) into time-domain waveforms that can be played as audio. Mozilla TTS implements several state-of-the-art vocoder architectures with different characteristics in terms of audio quality, inference speed, and training complexity.

```mermaid
graph LR
    subgraph "TTS Pipeline"
        Text["Text Input"] --> TTSModel["TTS Model"]
        TTSModel --> MelSpec["Mel Spectrogram"]
        MelSpec --> Vocoder["Vocoder Model"]
        Vocoder --> Audio["Audio Waveform"]
    end
```

Sources: [TTS/vocoder/utils/generic_utils.py:10-152](), [TTS/utils/synthesizer.py:19-169]()

## Types of Vocoder Models

Mozilla TTS supports multiple vocoder architectures that can be categorized into three main types:

```mermaid
graph TD
    MelSpec["Mel Spectrogram"] --> Auto["Autoregressive Models<br>(WaveRNN)"]
    MelSpec --> Diff["Diffusion Models<br>(WaveGrad)"]
    MelSpec --> GAN["GAN-based Models<br>(MelGAN, ParallelWaveGAN)"]
    
    Auto --> Audio1["Audio Waveform"]
    Diff --> Audio2["Audio Waveform"]
    GAN --> Audio3["Audio Waveform"]
```

Sources: [TTS/vocoder/utils/generic_utils.py:64-152]()

### Model Selection Considerations

| Model | Type | Generation Speed | Quality | Training Complexity |
|-------|------|------------------|---------|---------------------|
| WaveRNN | Autoregressive | Slow | High | Medium |
| WaveGrad | Diffusion | Medium | High | High |
| MelGAN | GAN | Fast | Medium | Medium |
| ParallelWaveGAN | GAN | Fast | Medium-High | Medium-High |

## Detailed Model Architectures

### WaveRNN

WaveRNN is an autoregressive model that generates audio samples one at a time, conditioned on previously generated samples and mel spectrograms.

```mermaid
graph TD
    Mel["Mel Spectrogram"] --> Upsample["UpsampleNetwork"]
    Upsample --> AuxNet["Auxiliary Network<br>(if use_aux_net=True)"]
    AuxNet --> RNN1["RNN1 (GRU)"]
    Upsample --> RNN1
    PrevSample["Previous Sample"] --> I["Input Layer"]
    I --> RNN1
    RNN1 --> RNN2["RNN2 (GRU)"]
    AuxNet --> RNN2
    RNN2 --> FC1["FC1"]
    AuxNet --> FC1
    FC1 --> FC2["FC2"]
    AuxNet --> FC2
    FC2 --> FC3["FC3 (Output)"]
    FC3 --> Sample["Generated Sample"]
```

Key components:
- **UpsampleNetwork/Upsample**: Upsamples mel spectrograms to match audio sampling rate
- **Auxiliary Network**: Optional conditioning network that processes mel specs
- **Dual RNN**: Two GRU layers for capturing temporal dependencies
- **Mode**: Supports different sample generation modes (bits, mold, gauss)

Sources: [TTS/vocoder/models/wavernn.py:150-169](), [TTS/vocoder/models/wavernn.py:226-262]()

Sample configuration:
```json
{
  "mode": "mold",
  "mulaw": true,
  "wavernn_model_params": {
    "rnn_dims": 512,
    "fc_dims": 512,
    "compute_dims": 128,
    "res_out_dims": 128,
    "num_res_blocks": 10,
    "use_aux_net": true,
    "use_upsample_net": true,
    "upsample_factors": [4, 8, 8]
  }
}
```

Sources: [TTS/vocoder/configs/wavernn_config.json:44-57]()

### WaveGrad

WaveGrad is a diffusion-based model that generates audio by gradually denoising a Gaussian noise signal, conditioned on mel spectrograms.

```mermaid
graph TD
    Noise["Gaussian Noise"] --> YConv["y_conv (Initial Conv)"]
    YConv --> DBlocks["DBlocks (Downsampling)"]
    DBlocks --> FILM["FiLM Layers<br>(Feature-wise Linear Modulation)"]
    MelSpec["Mel Spectrogram"] --> XConv["x_conv (Mel Processing)"]
    XConv --> UBlocks["UBlocks (Upsampling)"]
    FILM --> UBlocks
    UBlocks --> OutConv["out_conv"]
    OutConv --> Audio["Audio Waveform"]
    NoiseScale["Noise Level"] --> FILM
```

Key components:
- **DBlocks**: Downsampling blocks that process the noise signal
- **UBlocks**: Upsampling blocks that generate the audio
- **FiLM**: Feature-wise Linear Modulation for conditioning on mel specs and noise level
- **Noise Schedule**: Controls the diffusion process during training and inference

Sources: [TTS/vocoder/models/wavegrad.py:9-39](), [TTS/vocoder/models/wavegrad.py:64-79](), [TTS/vocoder/layers/wavegrad.py:7-175]()

Sample configuration:
```json
{
  "model_params": {
    "use_weight_norm": true,
    "y_conv_channels": 32,
    "x_conv_channels": 768,
    "ublock_out_channels": [512, 512, 256, 128, 128],
    "dblock_out_channels": [128, 128, 256, 512],
    "upsample_factors": [4, 4, 4, 2, 2],
    "upsample_dilations": [
      [1, 2, 1, 2],
      [1, 2, 1, 2],
      [1, 2, 4, 8],
      [1, 2, 4, 8],
      [1, 2, 4, 8]
    ]
  }
}
```

Sources: [TTS/vocoder/configs/wavegrad_libritts.json:46-60]()

### ParallelWaveGAN

ParallelWaveGAN is a non-autoregressive GAN-based model, allowing for fast parallel generation of audio waveforms.

```mermaid
graph TD
    MelSpec["Mel Spectrogram"] --> Upsample["ConvUpsample"]
    Noise["Random Noise"] --> FirstConv["First Conv (1x1)"]
    FirstConv --> ResBlocks["Residual Blocks<br>(30 blocks in 3 stacks)"]
    Upsample --> ResBlocks
    ResBlocks --> LastConv["Last Conv Layers"]
    LastConv --> Audio["Audio Waveform"]
```

Key components:
- **Conditional Input**: Takes mel spectrograms as conditional input
- **Residual Blocks**: Stacked in multiple layers with increasing dilation
- **Non-autoregressive**: Generates all samples in parallel for faster inference
- **Adversarial Training**: Uses a discriminator during training (not shown in diagram)

Sources: [TTS/vocoder/models/parallel_wavegan_generator.py:9-169]()

Sample implementation snippet:
```python
class ParallelWaveganGenerator(torch.nn.Module):
    def __init__(self,
                 in_channels=1,
                 out_channels=1,
                 kernel_size=3,
                 num_res_blocks=30,
                 stacks=3,
                 res_channels=64,
                 gate_channels=128,
                 skip_channels=64,
                 aux_channels=80,
                 dropout=0.0,
                 bias=True,
                 use_weight_norm=True,
                 upsample_factors=[4, 4, 4, 4],
                 inference_padding=2):
```

Sources: [TTS/vocoder/models/parallel_wavegan_generator.py:16-31]()

### MelGAN and Variants

MelGAN is another GAN-based vocoder with a focus on efficient generation. Mozilla TTS includes several variants:

```mermaid
graph TD
    MelSpec["Mel Spectrogram"] --> FirstConv["Initial Convolution"]
    FirstConv --> Upsample1["Upsample Block 1"]
    Upsample1 --> ResStack1["Residual Stack 1"]
    ResStack1 --> Upsample2["Upsample Block 2"]
    Upsample2 --> ResStack2["Residual Stack 2"]
    ResStack2 --> Upsample3["Upsample Block 3"]
    Upsample3 --> ResStack3["Residual Stack 3"]
    ResStack3 --> LastConv["Output Convolution"]
    LastConv --> Audio["Audio Waveform"]
```

Mozilla TTS implements these variants:
- **MelGAN**: Base implementation for single-band audio generation
- **MultiLand MelGAN**: Splits generation across multiple frequency bands
- **FullBand MelGAN**: Optimized version for full-band audio generation

Sources: [TTS/vocoder/models/melgan_generator.py:8-106](), [TTS/vocoder/utils/generic_utils.py:97-125]()

## Implementation Details

### Model Configuration

Vocoder models in Mozilla TTS are configured through JSON configuration files. These specify:
- Audio parameters (sample rate, mel spectrogram settings)
- Model architecture details
- Training parameters

Here's a common pattern for loading vocoder models:

```python
# Load model configuration
config = load_config(model_config_path)

# Create the model
model = setup_generator(config)

# Load weights
model.load_checkpoint(config, checkpoint_path, eval=True)
```

Sources: [TTS/vocoder/utils/generic_utils.py:92-152](), [TTS/utils/synthesizer.py:97-103]()

### Data Processing

Vocoders require paired audio and mel spectrogram data for training. Mozilla TTS provides dataset classes for each model type:

- **WaveRNNDataset**: For training WaveRNN models
- **WaveGradDataset**: For training WaveGrad models

These classes handle loading and preprocessing of audio files, computing mel spectrograms, and preparing batches for training.

Sources: [TTS/vocoder/datasets/wavernn_dataset.py:6-118](), [TTS/vocoder/datasets/wavegrad_dataset.py:10-131]()

### Training

Training vocoder models typically involves:
1. Loading paired audio and mel spectrogram data
2. Computing model predictions
3. Calculating loss against ground truth
4. Optimizing model parameters

For GAN-based models, this includes adversarial training with a discriminator.

Sources: [tests/test_wavegrad_train.py:15-63]()

### Inference

During inference, vocoder models take mel spectrograms and generate audio waveforms. The process varies by model type:

```mermaid
graph TD
    subgraph "Inference Pipeline"
        MelSpec["Mel Spectrogram"] --> Normalize["Normalize Mel Spec"]
        Normalize --> Interpolate["Interpolate (if needed)<br>for sample rate mismatch"]
        Interpolate --> Vocoder["Vocoder Model Inference"]
        Vocoder --> PostProcess["Post-processing<br>(trimming, etc.)"]
        PostProcess --> Audio["Audio Waveform"]
    end
```

Sources: [TTS/utils/synthesizer.py:112-169](), [TTS/vocoder/utils/generic_utils.py:10-31]()

Example inference code for WaveGrad:
```python
# Load noise schedule
betas = np.linspace(config['test_noise_schedule']['min_val'],
                   config['test_noise_schedule']['max_val'],
                   config['test_noise_schedule']['num_steps'])
model.compute_noise_level(betas)

# Run inference
audio = model.inference(mel_spectrogram)
```

Sources: [TTS/vocoder/models/wavegrad.py:85-101](), [TTS/vocoder/models/wavegrad.py:183-196]()

## Integration with TTS Pipeline

The vocoder models are integrated into the TTS pipeline through the `Synthesizer` class, which coordinates the text-to-speech process:

```mermaid
graph TD
    subgraph "Synthesizer"
        Text["Text Input"] --> SplitSentences["Split Into Sentences"]
        SplitSentences --> TTSModel["TTS Model"]
        TTSModel --> MelSpec["Mel Spectrogram"]
        MelSpec --> Denormalize["Denormalize"]
        Denormalize --> Normalize["Normalize for Vocoder"]
        Normalize --> ScaleFactor["Apply Scale Factor<br>if Sample Rate Mismatch"]
        ScaleFactor --> VocoderModel["Vocoder Model"]
        VocoderModel --> TrimSilence["Trim Silence"]
        TrimSilence --> Audio["Audio Waveform"]
    end
```

Sources: [TTS/utils/synthesizer.py:112-169]()

## Comparison and Selection

When selecting a vocoder model for your application, consider these trade-offs:

1. **Audio Quality vs. Speed**:
   - WaveRNN: Highest quality but slowest (autoregressive)
   - WaveGrad: High quality with medium speed
   - MelGAN/ParallelWaveGAN: Fastest but potentially lower quality

2. **Training Complexity**:
   - WaveGrad: More complex training with noise scheduling
   - GAN-based models: Require adversarial training
   - WaveRNN: Relatively straightforward training process

3. **Memory Requirements**:
   - WaveRNN: Lower memory during inference (sequential generation)
   - ParallelWaveGAN/MelGAN: Higher memory (parallel generation)

For most applications, MelGAN or ParallelWaveGAN offer a good balance of quality and speed. WaveRNN may be preferred for highest quality offline generation, while WaveGrad provides a good middle ground.

Sources: [TTS/vocoder/utils/generic_utils.py:64-152]()

---

# Page: Speaker Encoder

# Speaker Encoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/bin/train_encoder.py](TTS/bin/train_encoder.py)
- [TTS/speaker_encoder/config.json](TTS/speaker_encoder/config.json)
- [TTS/speaker_encoder/dataset.py](TTS/speaker_encoder/dataset.py)
- [TTS/tts/datasets/preprocess.py](TTS/tts/datasets/preprocess.py)
- [TTS/vocoder/configs/multiband_melgan_config.json](TTS/vocoder/configs/multiband_melgan_config.json)
- [notebooks/AngleProto-Speaker_Encoder- ExtractSpeakerEmbeddings-by-sample.ipynb](notebooks/AngleProto-Speaker_Encoder- ExtractSpeakerEmbeddings-by-sample.ipynb)
- [notebooks/GE2E-CorentinJ-ExtractSpeakerEmbeddings-by-sample.ipynb](notebooks/GE2E-CorentinJ-ExtractSpeakerEmbeddings-by-sample.ipynb)
- [notebooks/GE2E-Speaker_Encoder- ExtractSpeakerEmbeddings-by-sample.ipynb](notebooks/GE2E-Speaker_Encoder- ExtractSpeakerEmbeddings-by-sample.ipynb)

</details>



## Purpose and Scope

The Speaker Encoder is a neural network component in the Mozilla TTS system that enables multi-speaker synthesis by creating fixed-dimensional embeddings that capture speaker voice characteristics. These embeddings serve as conditioning inputs to TTS models, allowing voice cloning and speaker adaptation capabilities.

This document covers the architecture, training process, and usage of the Speaker Encoder module. For information about integrating speaker embeddings with TTS models, see [TTS Models](#3.1). For detailed training instructions, see [Training Speaker Encoder](#5.4).

## Speaker Encoder Overview

The Speaker Encoder transforms variable-length utterances into fixed-dimension speaker embeddings. These embeddings capture the unique voice characteristics of a speaker while being independent of linguistic content, enabling voice cloning with just a few seconds of reference audio.

```mermaid
graph TD
    subgraph "Speaker Encoder System"
        Audio["Audio Sample"] --> AP["Audio Processor"]
        AP --> Mel["Mel Spectrogram"]
        Mel --> SE["SpeakerEncoder Model"]
        SE --> Embedding["Speaker Embedding Vector"]
        Embedding --> MultiSpeakerTTS["Multi-Speaker TTS System"]
    end
```

Sources: `TTS/bin/train_encoder.py`, `notebooks/AngleProto-Speaker_Encoder- ExtractSpeakerEmbeddings-by-sample.ipynb`

## Architecture

The Speaker Encoder uses a recurrent neural network architecture to process spectral features of speech and produce discriminative speaker embeddings.

```mermaid
graph LR
    subgraph "Speaker Encoder Architecture"
        input["Mel Spectrogram\ninput_dim=40"] --> lstm1["LSTM Layer 1\nlstm_dim=768"]
        lstm1 --> lstm2["LSTM Layer 2\nlstm_dim=768"]
        lstm2 --> lstm3["LSTM Layer 3\nlstm_dim=768"]
        lstm3 --> stats["Statistics Pooling"]
        stats --> proj["Projection Layer\nproj_dim=256"]
        proj --> norm["L2 Normalization"]
        norm --> embedding["Speaker Embedding\ndim=256"]
    end
```

Sources: `TTS/bin/train_encoder.py:146-149`, `TTS/speaker_encoder/config.json:46-52`

### Key Components

| Component | Description |
|-----------|-------------|
| Mel Spectrogram Input | Input features with typically 40 mel bands |
| LSTM Layers | Three stacked LSTM layers with 768 units each |
| Statistics Pooling | Aggregates frame-level features to utterance-level representation |
| Projection Layer | Projects to final embedding dimension (256) |
| L2 Normalization | Normalizes embedding vectors to unit length |

Sources: `TTS/speaker_encoder/config.json:46-52`

## Training Methodology

The Speaker Encoder is trained on a large corpus of different speakers to learn discriminative speaker representations. Training utilizes either Generalized End-to-End (GE2E) loss or Angular Prototypical loss.

```mermaid
graph TD
    subgraph "Speaker Encoder Training Pipeline"
        Dataset["Multi-Speaker Datasets"] --> Loader["DataLoader"]
        Loader --> Batch["Batch of Utterances\nN speakers × M utterances per speaker"]
        Batch --> MelExtraction["Mel Spectrogram Extraction"]
        MelExtraction --> Model["Speaker Encoder Model"]
        Model --> Embeddings["Speaker Embeddings"]
        Embeddings --> Loss["Loss Function\nGE2E or AngleProto"]
        Loss --> Optimizer["RAdam Optimizer"]
        Optimizer --> Update["Model Update"]
    end
```

Sources: `TTS/bin/train_encoder.py:60-137`, `TTS/speaker_encoder/dataset.py`

### Loss Functions

Two types of loss functions are supported:

1. **Generalized End-to-End (GE2E) Loss**: Creates clusters of embeddings from the same speaker while separating embeddings from different speakers.

2. **Angular Prototypical Loss**: An improved version of the prototypical loss that uses cosine similarity and generally achieves better performance.

The training process selects between these loss functions based on the configuration:

```python
if c.loss == "ge2e":
    criterion = GE2ELoss(loss_method='softmax')
elif c.loss == "angleproto":
    criterion = AngleProtoLoss()
```

Sources: `TTS/bin/train_encoder.py:152-157`, `TTS/speaker_encoder/config.json:30`

## Dataset Management

The Speaker Encoder uses a specialized dataset class that handles:

1. Loading audio files from multiple datasets
2. Creating mel spectrograms
3. Organizing utterances by speaker
4. Sampling batches with multiple utterances per speaker

```mermaid
graph TD
    subgraph "Dataset Organization"
        LoadMeta["Load Metadata from Multiple Datasets"] --> OrganizeSpeakers["Organize Utterances by Speaker"]
        OrganizeSpeakers --> SpeakerUtterMap["Speaker-to-Utterances Map"]
        SpeakerUtterMap --> BatchSampling["Sample N Speakers with M Utterances Each"]
        BatchSampling --> Storage["In-Memory Storage Queue"]
        Storage --> MelExtract["Extract Mel Spectrograms"]
        MelExtract --> DataBatch["Data Batch for Training"]
    end
```

Sources: `TTS/speaker_encoder/dataset.py:10-169`, `TTS/tts/datasets/preprocess.py:15-46`

### Batch Generation Strategy

The dataset implements a specialized sampling strategy:

- Samples N speakers per batch
- For each speaker, samples M utterances
- Maintains an in-memory storage for efficient reuse
- Applies small random noise for data augmentation

Configuration parameters include:

```json
"num_speakers_in_batch": 64,
"num_utters_per_speaker": 10,
"storage": {
    "sample_from_storage_p": 0.66,
    "storage_size": 15,
    "additive_noise": 1e-5
}
```

Sources: `TTS/speaker_encoder/dataset.py:99-169`, `TTS/speaker_encoder/config.json:38-57`

## Supported Datasets

The Speaker Encoder can be trained on various datasets including:

- VoxCeleb (1 and 2)
- LibriTTS
- VCTK
- Common Voice

Each dataset has a specific preprocessor function to handle its format:

```python
preprocessor = get_preprocessor_by_name(name)
meta_data_train = preprocessor(root_path, meta_file_train)
```

Sources: `TTS/tts/datasets/preprocess.py:61-64`, `TTS/speaker_encoder/config.json:58-102`

## Using a Trained Speaker Encoder

### Extracting Speaker Embeddings

To extract speaker embeddings from audio:

```mermaid
graph LR
    subgraph "Speaker Embedding Extraction"
        AudioFile["Audio File"] --> LoadAudio["Load Audio"]
        LoadAudio --> ComputeMel["Compute Mel Spectrogram"]
        ComputeMel --> ModelInput["Model Input Tensor"]
        ModelInput --> SpeakerEncoder["Speaker Encoder"]
        SpeakerEncoder --> ComputeEmbedding["compute_embedding()"]
        ComputeEmbedding --> Embedding["Speaker Embedding Vector"]
        Embedding --> Storage["Save to speakers.json"]
    end
```

Sources: `notebooks/AngleProto-Speaker_Encoder- ExtractSpeakerEmbeddings-by-sample.ipynb:95-115`, `notebooks/GE2E-Speaker_Encoder- ExtractSpeakerEmbeddings-by-sample.ipynb:95-115`

### Integration with Multi-Speaker TTS

The extracted embeddings are stored in a speaker mapping file that maps speaker identifiers to their corresponding embeddings:

```mermaid
graph TD
    subgraph "Multi-Speaker TTS Integration"
        AudioSamples["Speaker Audio Samples"] --> Encoder["Speaker Encoder"]
        Encoder --> Embeddings["Speaker Embeddings"]
        Embeddings --> SpeakerMapping["speakers.json Mapping File"]
        SpeakerMapping --> TTSModel["Multi-Speaker TTS Model"]
        Text["Input Text"] --> TTSModel
        TTSModel --> Vocoder["Vocoder"]
        Vocoder --> Output["Audio Output with Target Voice"]
    end
```

Sources: `notebooks/AngleProto-Speaker_Encoder- ExtractSpeakerEmbeddings-by-sample.ipynb:124-126`, `notebooks/GE2E-Speaker_Encoder- ExtractSpeakerEmbeddings-by-sample.ipynb:124-126`

## Configuration

The Speaker Encoder configuration includes parameters for the model architecture, training process, audio processing, and datasets:

### Key Configuration Parameters

| Parameter Category | Important Parameters |
|-------------------|----------------------|
| Model Architecture | `input_dim`, `proj_dim`, `lstm_dim`, `num_lstm_layers` |
| Audio Processing | `num_mels`, `sample_rate`, `fft_size`, `win_length`, `hop_length` |
| Training | `loss`, `lr`, `batch_size`, `grad_clip`, `epochs` |
| Dataset | `num_speakers_in_batch`, `num_utters_per_speaker`, `datasets` |

A typical configuration specifies:

- Audio features (usually 40-dimensional mel spectrograms)
- Model dimensions (typically 256-dimensional embeddings)
- Loss function (either "ge2e" or "angleproto")
- Dataset paths and preprocessing methods

Sources: `TTS/speaker_encoder/config.json`

## Training a Speaker Encoder

The training script (`train_encoder.py`) handles:

1. Loading datasets and preparing audio processors
2. Creating the model and optimizer
3. Setting up the loss function
4. Running the training loop
5. Saving checkpoints and visualizing embeddings

```bash
python TTS/bin/train_encoder.py --config_path path/to/config.json
```

The training process focuses on discriminating between different speakers in each batch, gradually learning to capture speaker characteristics in the embedding space.

Sources: `TTS/bin/train_encoder.py:140-202`

## Summary

The Speaker Encoder is a critical component for enabling multi-speaker and voice cloning capabilities in the Mozilla TTS system. It transforms audio samples into fixed-length embeddings that capture speaker identity, allowing TTS models to generate speech with the voice characteristics of a target speaker from just a few seconds of reference audio.

By training on diverse multi-speaker datasets and using specialized contrastive loss functions, the Speaker Encoder learns to create a discriminative embedding space where different speakers are well-separated, enabling high-quality voice cloning.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.compute](.compute)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [requirements_tests.txt](requirements_tests.txt)
- [setup.py](setup.py)
- [tests/inputs/server_config.json](tests/inputs/server_config.json)
- [tests/test_server_package.sh](tests/test_server_package.sh)

</details>



This page provides detailed instructions for installing and setting up Mozilla TTS. It covers the various installation methods, prerequisites, and configuration steps needed to get both the command-line interface and server components working properly. For information about using the command-line interface after installation, see [Command-Line Interface](#4.1). For details about the server API, see [Server API](#4.2).

## Prerequisites

Before installing Mozilla TTS, ensure your system meets the following requirements:

### System Requirements

- **Operating System**: Linux (primary support), macOS, or Windows
- **Python Version**: 3.6.0 to 3.8.x (Python 3.9+ is not currently supported)
- **System Dependencies**: Some features require external tools:
  - `espeak`: Required for phonemizer
  - `sox`: Used for audio processing
  - `ffmpeg`: Used for audio file conversion

### Hardware Requirements

- **CPU**: Any modern multi-core CPU
- **RAM**: Minimum 4GB (8GB+ recommended for training)
- **GPU**: Optional but recommended for training and faster inference
  - CUDA-compatible GPU with at least 4GB VRAM for training
  - Inference can run on CPU at acceptable speeds

Sources: [.compute:2-6](), [setup.py:124]()

## Installation Methods

Mozilla TTS can be installed using multiple methods depending on your needs.

### Installing with pip

The simplest way to install Mozilla TTS is directly from PyPI:

```bash
pip install TTS
```

### Installing from Source

For the latest development version or if you need to modify the code:

```bash
# Clone the repository
git clone https://github.com/mozilla/TTS
cd TTS

# Install the package
pip install -e .
```

This will install TTS in development mode, allowing you to modify the code while still using it as an installed package.

### Installing with Additional Dependencies

If you plan to run the tests or need additional development tools:

```bash
pip install -e ".[dev,test]"
```

Sources: [setup.py:95-150](), [requirements.txt:1-25]()

## Installation Workflow

```mermaid
flowchart TD
    Start["Start Installation"] --> CheckPrereq["Check Prerequisites"]
    CheckPrereq --> InstallSystem["Install System Dependencies"]
    InstallSystem --> CheckPython["Verify Python Version"]
    CheckPython --> ChooseMethod["Choose Installation Method"]
    
    ChooseMethod --> PipInstall["Install via pip"]
    ChooseMethod --> SourceInstall["Install from Source"]
    
    PipInstall --> Pip["pip install TTS"]
    SourceInstall --> Clone["git clone repository"]
    Clone --> Setup["pip install -e ."]
    
    Pip --> VerifyInstall["Verify Installation"]
    Setup --> VerifyInstall
    
    VerifyInstall --> CLITest["Test CLI\ntts --list_models"]
    VerifyInstall --> DownloadModels["Download Models"]
    
    CLITest --> End["Installation Complete"]
    DownloadModels --> End
```

Sources: [setup.py:95-150](), [requirements.txt:1-25]()

## Post-Installation Setup

After installing Mozilla TTS, you'll need to set up models to use the system.

### Verifying Installation

Verify that the installation was successful by checking the available command-line tools:

```bash
# Should display TTS command help
tts --help

# List available pre-trained models
tts --list_models
```

### Downloading Models

Mozilla TTS requires both a text-to-spectrogram model and a vocoder model to generate speech. You can download pre-trained models using the CLI:

```bash
# Download a TTS model
tts --download_model tts_models/en/ljspeech/tacotron2-DDC

# Download a vocoder model
tts --download_model vocoder_models/en/ljspeech/multiband-melgan
```

These will be stored in a platform-specific directory:
- Linux: `~/.local/share/tts`
- macOS: `~/Library/Application Support/tts`
- Windows: `C:\Users\<USERNAME>\AppData\Local\tts`

Sources: [setup.py:125-129]()

## System Components

```mermaid
flowchart TB
    subgraph "Installation Components"
        Package["TTS Python Package"] --> CLI["Command-Line Interface\n(tts)"]
        Package --> ServerAPI["Server API\n(tts-server)"]
        Package --> PythonAPI["Python API"]
    end
    
    subgraph "Model Files"
        ModelsDir["Models Directory"] --> TTSModels["TTS Models\n(.pth.tar files)"]
        ModelsDir --> VocoderModels["Vocoder Models\n(.pth.tar files)"]
        ModelsDir --> Configs["Model Configs\n(.json files)"]
    end
    
    CLI --> Synthesizer["TTS.synthesizer.Synthesizer"]
    ServerAPI --> Synthesizer
    PythonAPI --> Synthesizer
    
    Synthesizer --> TTSModels
    Synthesizer --> VocoderModels
    Synthesizer --> Configs
    
    style Package fill:white,stroke:black
    style Synthesizer fill:white,stroke:black
```

Sources: [setup.py:95-150](), [setup.py:125-129]()

## Server Setup

Mozilla TTS includes a web server that provides a REST API and a simple web interface for synthesizing speech.

### Server Configuration

Create a server configuration file (e.g., `server_config.json`):

```json
{
    "tts_checkpoint": "path/to/tts/model.pth.tar",
    "tts_config": "path/to/tts/config.json",
    "tts_speakers": null,
    "vocoder_checkpoint": "path/to/vocoder/model.pth.tar",
    "vocoder_config": "path/to/vocoder/config.json",
    "port": 5002,
    "use_cuda": false,
    "debug": false
}
```

Alternatively, you can use pretrained models without specifying paths:

```json
{
    "model_name": "tts_models/en/ljspeech/tacotron2-DDC",
    "vocoder_name": "vocoder_models/en/ljspeech/multiband-melgan",
    "port": 5002,
    "use_cuda": false,
    "debug": false
}
```

### Running the Server

Start the server using the following command:

```bash
# With config file
tts-server --config_path server_config.json

# Or directly specifying models
tts-server --model_name tts_models/en/ljspeech/tacotron2-DDC --vocoder_name vocoder_models/en/ljspeech/multiband-melgan
```

By default, the server runs on port 5002 and can be accessed at `http://localhost:5002`.

Sources: [tests/inputs/server_config.json:1-14](), [setup.py:128](), [tests/test_server_package.sh:20-22]()

## Server Architecture

```mermaid
flowchart LR
    subgraph "Client Side"
        WebBrowser["Web Browser"] --> RESTClient["REST Client"]
        RESTClient --> ServerAPI["Server API\nhttp://localhost:5002"]
    end
    
    subgraph "Server Side"
        ServerAPI --> Flask["Flask Application\n(tts-server)"]
        Flask --> APIRoutes["API Routes\n/api/tts"]
        Flask --> WebInterface["Web Interface\n/"]
        
        APIRoutes --> SynthController["Synthesizer Controller"]
        WebInterface --> SynthController
        
        SynthController --> TTSInstance["TTS.synthesizer.Synthesizer"]
        TTSInstance --> TTSModel["TTS Model\n(Tacotron2, Glow-TTS, etc.)"]
        TTSInstance --> VocInstance["Vocoder Model\n(MelGAN, WaveRNN, etc.)"]
    end
    
    TTSModel --> Mel["Mel Spectrograms"]
    Mel --> VocInstance
    VocInstance --> Audio["Audio Output"]
    Audio --> ServerAPI
    
    style Flask fill:white,stroke:black
    style TTSInstance fill:white,stroke:black
```

Sources: [tests/inputs/server_config.json:1-14](), [tests/test_server_package.sh:20-32]()

## Creating a Self-Contained Package

For deployment, you can create a wheel package that includes embedded models:

```bash
python setup.py bdist_wheel --checkpoint path/to/model.pth.tar --model_config path/to/config.json
```

This will create a wheel file in the `dist/` directory that includes the specified model and config files, making it simple to deploy the TTS service in new environments.

Sources: [setup.py:71-82](), [tests/test_server_package.sh:9-10]()

## Troubleshooting

### Common Issues

1. **Missing system dependencies**:
   - Error: `ImportError: No module named 'soundfile._soundfile'`
   - Solution: Install libsndfile using your system's package manager

2. **CUDA compatibility issues**:
   - Error: `RuntimeError: CUDA error: no kernel image is available for execution on the device`
   - Solution: Ensure you have the correct CUDA version matching your PyTorch installation

3. **Phonemizer errors**:
   - Error: `RuntimeError: Phonemizer backend 'espeak' is not installed on your system`
   - Solution: Install espeak using your system's package manager

4. **Version conflicts**:
   - Error: Various dependency conflicts
   - Solution: Consider using a virtual environment to isolate the TTS installation

### Platform-Specific Notes

#### Windows

- You may need to install Visual C++ Build Tools for some dependencies
- CUDA support requires matching NVIDIA drivers and CUDA toolkit

#### macOS

- Use Homebrew to install system dependencies: `brew install espeak ffmpeg sox`
- Apple Silicon (M1/M2) users may experience compatibility issues with some dependencies

#### Linux

- Use your distribution's package manager to install dependencies:
  ```bash
  # Ubuntu/Debian
  sudo apt-get install -y espeak ffmpeg sox libsndfile1
  ```

Sources: [.compute:2-6](), [requirements.txt:1-25]()

---

# Page: Command-Line Interface

# Command-Line Interface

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
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [requirements_tests.txt](requirements_tests.txt)
- [setup.py](setup.py)
- [tests/inputs/server_config.json](tests/inputs/server_config.json)
- [tests/test_server_package.sh](tests/test_server_package.sh)

</details>



The Mozilla TTS Command-Line Interface (CLI) provides a simple way to interact with TTS models directly from your terminal. This document covers how to use the CLI to synthesize speech, list available models, and configure text-to-speech parameters. For information about the web server API, see [Server API](#4.2).

## Overview

The CLI tool allows you to:
- List available pre-trained models
- Synthesize speech using pre-trained or custom models
- Configure model parameters and vocoders
- Process text input and save audio output

```mermaid
graph TD
    subgraph "CLI Architecture"
        CLI["tts command"]
        Args["Command Arguments"]
        ModelManager["ModelManager"]
        Synthesizer["Synthesizer"]
        Models["Model Repository"]
        Output["Audio Output"]

        CLI -->|"parses"| Args
        Args -->|"configures"| Synthesizer
        ModelManager -->|"downloads/manages"| Models
        Synthesizer -->|"uses"| Models
        Synthesizer -->|"generates"| Output
        Args -->|"requests models"| ModelManager
    end

    style CLI stroke-width:2px
    style Synthesizer stroke-width:2px
```

Sources: [setup.py:126-129](), [TTS/bin/synthesize.py:26-217]()

## Installation

The CLI is automatically installed when you install the TTS package. You can install TTS using pip:

```bash
pip install TTS
```

After installation, the `tts` command becomes available in your terminal.

Sources: [README.md:101-103](), [setup.py:126-129]()

## Basic Usage

### Listing Available Models

To see all pre-trained models available for use:

```bash
tts --list_models
```

This command displays all TTS and vocoder models available in the model repository, organized by language and dataset.

### Synthesizing Speech with Pre-trained Models

To generate speech using pre-trained models:

```bash
tts --text "Text for TTS" \
    --model_name "<type>/<language>/<dataset>/<model_name>" \
    --vocoder_name "<type>/<language>/<dataset>/<model_name>" \
    --out_path output/path/
```

### Using Custom Models

To use your own trained TTS model:

```bash
tts --text "Text for TTS" \
    --model_path path/to/model.pth.tar \
    --config_path path/to/config.json \
    --out_path output/path/speech.wav
```

Sources: [README.md:156-189](), [TTS/bin/synthesize.py:26-51]()

## Command Workflow

The following diagram illustrates the workflow of a typical CLI command:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "tts command"
    participant MM as "ModelManager"
    participant Synth as "Synthesizer"
    participant Model as "TTS Model"
    participant Vocoder as "Vocoder Model"
    participant FS as "File System"

    User->>CLI: tts --text "Hello" --model_name "..."
    CLI->>MM: Request model
    MM-->>CLI: Return model paths
    CLI->>Synth: Initialize with models
    Synth->>Model: Load TTS model
    Synth->>Vocoder: Load vocoder model
    CLI->>Synth: tts("Hello")
    Synth->>Model: Process text
    Model-->>Synth: Return mel spectrogram
    Synth->>Vocoder: Convert to audio
    Vocoder-->>Synth: Return audio waveform
    Synth-->>CLI: Return audio
    CLI->>FS: Save audio file
    CLI-->>User: Display output path
```

Sources: [TTS/bin/synthesize.py:143-214]()

## Command Options

The CLI offers many configuration options:

| Option | Description | Default |
| ------ | ----------- | ------- |
| `--text` | Text to generate speech for | None |
| `--list_models` | List available pre-trained models | False |
| `--model_name` | Name of pre-trained TTS model | None |
| `--vocoder_name` | Name of pre-trained vocoder model | None |
| `--config_path` | Path to model config file | None |
| `--model_path` | Path to model checkpoint file | None |
| `--out_path` | Path to save output wav file | Current directory |
| `--use_cuda` | Run model on CUDA | False |
| `--vocoder_path` | Path to vocoder model file | None |
| `--vocoder_config_path` | Path to vocoder config file | None |
| `--speakers_json` | JSON file for multi-speaker model | None |
| `--speaker_idx` | Speaker ID for multi-speaker models | None |
| `--gst_style` | Wav path for GST style reference | None |
| `--save_spectogram` | Save raw spectrogram for processing | False |

Sources: [TTS/bin/synthesize.py:51-141]()

## CLI Internal Architecture

The following diagram shows how the CLI components interact with the rest of the TTS system:

```mermaid
graph TD
    subgraph "Command Line Interface"
        CLI["tts command (bin/synthesize.py:main)"]
        ArgParser["ArgumentParser"]
        MM["ModelManager"]
        Synth["Synthesizer"]
    end

    subgraph "Model & Configuration"
        TTSModel["TTS Model"]
        VocoderModel["Vocoder Model"]
        Config["Configuration"]
        Remote["Remote Repository"]
    end

    subgraph "Input/Output"
        Text["Text Input"]
        WAV["WAV Output"]
        Spec["Spectrogram"]
    end

    CLI -->|"creates"| ArgParser
    CLI -->|"initializes"| MM
    CLI -->|"initializes"| Synth
    MM -->|"downloads/loads"| TTSModel
    MM -->|"downloads/loads"| VocoderModel
    MM -->|"checks"| Remote
    Synth -->|"uses"| TTSModel
    Synth -->|"uses"| VocoderModel
    Synth -->|"loads"| Config
    Text -->|"input to"| Synth
    Synth -->|"generates"| Spec
    Spec -->|"converted to"| WAV
    Synth -->|"saves"| WAV

    style CLI stroke-width:2px
    style Synth stroke-width:2px
    style MM stroke-width:2px
```

Sources: [TTS/bin/synthesize.py:26-217](), [setup.py:126-129]()

## Model Management

The CLI uses a `ModelManager` class to handle downloading and loading models. The model repository information is stored in `.models.json` file, which contains metadata about available pre-trained models.

When you request a pre-trained model using the `--model_name` or `--vocoder_name` parameters, the CLI:

1. Checks if the model is already downloaded
2. Downloads the model if necessary
3. Returns the paths to the model and configuration files

Pre-trained models follow a naming pattern:
```
<type>/<language>/<dataset>/<model_name>
```

For example:
```
tts_models/en/ljspeech/tacotron2-DDC
```

Sources: [TTS/bin/synthesize.py:145-164](), [TTS/.models.json:1-77]()

## Examples

### Using a Pre-trained Model with Default Settings

```bash
tts --text "Hello, world!" --model_name "tts_models/en/ljspeech/tacotron2-DCA" --vocoder_name "vocoder_models/en/ljspeech/mulitband-melgan"
```

### Using a Custom Model with Custom Vocoder

```bash
tts --text "Hello, world!" \
    --model_path /path/to/model.pth.tar \
    --config_path /path/to/config.json \
    --vocoder_path /path/to/vocoder.pth.tar \
    --vocoder_config_path /path/to/vocoder_config.json \
    --out_path ./output/hello.wav
```

### Running on GPU (CUDA)

```bash
tts --text "Hello, world!" --model_name "tts_models/en/ljspeech/tacotron2-DCA" --use_cuda True
```

Sources: [README.md:156-189](), [TTS/bin/synthesize.py:51-141]()

## Multi-speaker Synthesis

For multi-speaker models, you can specify a speaker ID:

```bash
tts --text "Hello, world!" \
    --model_name "tts_models/en/vctk/sc-glow-tts" \
    --vocoder_name "vocoder_models/universal/libri-tts/fullband-melgan" \
    --speaker_idx <speaker_id>
```

The `--speakers_json` parameter can be used to specify a JSON file containing speaker mappings when needed.

Sources: [TTS/bin/synthesize.py:121-134]()

## Troubleshooting

### Common Issues

1. **Model not found**: Ensure you're using the correct model name format. Use `--list_models` to see available models.

2. **CUDA errors**: If using `--use_cuda True` causes errors, ensure CUDA is properly installed and compatible with your PyTorch version.

3. **Audio quality issues**: Try different vocoder models. Some vocoders provide better quality but might be slower.

4. **Memory errors**: Large models may require significant RAM or VRAM. Try using smaller models or disable CUDA.

## Relationship to Other Components

The CLI is part of a larger ecosystem in the TTS repository:

```mermaid
graph LR
    subgraph "User Interfaces"
        CLI["CLI (tts command)"]
        Server["Web Server (tts-server)"]
        API["Python API"]
    end
    
    subgraph "Core Components"
        Models["TTS Models"]
        Vocoders["Vocoder Models"]
        Processors["Audio/Text Processors"]
        Utils["Utilities"]
    end
    
    CLI -->|"uses"| Models
    CLI -->|"uses"| Vocoders
    CLI -->|"uses"| Processors
    CLI -->|"uses"| Utils
    Server -->|"uses"| Models
    Server -->|"uses"| Vocoders
    API -->|"uses"| Models
    API -->|"uses"| Vocoders
    
    style CLI stroke-width:2px
```

Sources: [README.md:39-46](), [setup.py:126-129]()

The CLI provides command-line access to the same core TTS functionality that's available through the Python API and web server. Each interface is optimized for different use cases, with the CLI being particularly useful for scripting, batch processing, and quick testing.

---

# Page: Server API

# Server API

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
- [setup.cfg](setup.cfg)

</details>



The TTS Server API provides a web-based interface and HTTP endpoints for accessing Mozilla TTS functionality over the network. This page documents how to configure, run, and use the server component to generate speech from text through either a browser-based UI or programmatic API calls. For information about the command-line interface, see [Command-Line Interface](#4.1).

## 1. Overview

The TTS Server provides two main interfaces:
1. A browser-based web interface for interactive text-to-speech generation
2. A REST API endpoint for programmatic text-to-speech integration

The server is implemented using Flask and can be deployed locally or in production environments. It supports both pre-trained models from the Mozilla TTS model repository and custom TTS/vocoder model combinations.

### Functionality Diagram

```mermaid
graph TD
    subgraph "TTS Server"
        WebUI["Web Interface<br>(HTML/JS)"]
        API["REST API<br>(/api/tts)"]
        SynthEngine["Synthesizer Engine"]
        ModelMgr["ModelManager"]
    end
    
    User1["Browser User"] -->|"HTTP Request"| WebUI
    User2["API Client"] -->|"GET /api/tts?text=..."| API
    
    WebUI -->|"Internal API Call"| API
    API -->|"synthesize.tts()"| SynthEngine
    SynthEngine -->|"load models"| ModelMgr
    ModelMgr -->|"fetch"| PretrainedModels["Remote/Local Models"]
    
    SynthEngine -->|"generate audio"| AudioOut["WAV Audio"]
    AudioOut -->|"HTTP Response"| User1
    AudioOut -->|"HTTP Response"| User2
```

Sources: [TTS/server/server.py](), [TTS/server/templates/index.html]()

## 2. Server Architecture

The server is built on Flask and uses the core TTS components to generate speech. Here's a detailed view of its architecture:

```mermaid
classDiagram
    class Flask_App {
        +route("/")
        +route("/details")
        +route("/api/tts")
    }
    
    class ModelManager {
        +download_model()
        +list_models()
    }
    
    class Synthesizer {
        +tts(text)
        +save_wav(wav, path)
    }
    
    class TTSModel {
        +inference()
    }
    
    class VocoderModel {
        +inference()
    }
    
    Flask_App --> Synthesizer: uses
    Flask_App --> ModelManager: uses
    Synthesizer --> TTSModel: loads
    Synthesizer --> VocoderModel: loads
    ModelManager --> TTSModel: manages
    ModelManager --> VocoderModel: manages
```

Sources: [TTS/server/server.py](), [TTS/utils/synthesizer.py](), [TTS/utils/manage.py]()

## 3. Installation and Setup

### Prerequisites

- Python 3.6 or newer (but less than 3.9)
- TTS package installed (`pip install TTS`)
- TTS models (either pre-trained or custom)

### Basic Installation

```bash
pip install TTS
```

This will install the TTS package including the server component. The server can be run using the `tts-server` command or by directly executing the server.py script.

Sources: [README.md:96-103](), [TTS/server/README.md:8-13]()

## 4. Server Configuration

The server can be configured in several ways:

1. Command-line arguments
2. Configuration file
3. Environment variables (for some deployment options)

### Command-line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--list_models` | List available pre-trained models | False |
| `--model_name` | Name of pre-trained TTS model | None |
| `--vocoder_name` | Name of pre-trained vocoder model | None |
| `--tts_checkpoint` | Path to custom TTS checkpoint | None |
| `--tts_config` | Path to custom TTS config | None |
| `--tts_speakers` | Path to speakers JSON file | None |
| `--vocoder_checkpoint` | Path to vocoder checkpoint | None |
| `--vocoder_config` | Path to vocoder config | None |
| `--port` | Port to listen on | 5002 |
| `--use_cuda` | Whether to use CUDA for inference | False |
| `--debug` | Enable Flask debug mode | False |
| `--show_details` | Generate model detail page | False |

Sources: [TTS/server/server.py:14-31]()

### Example Configuration File (conf.json)

```json
{
    "tts_path": "/path/to/model/folder/",
    "tts_file": "best_model.pth.tar",
    "tts_config": "config.json",
    "tts_speakers": null,
    "vocoder_config": null,
    "vocoder_file": null,
    "is_wavernn_batched": true,
    "port": 5002,
    "use_cuda": true,
    "debug": true
}
```

Sources: [TTS/server/conf.json]()

## 5. Running the Server

### Using Pre-trained Models

List available pre-trained models:

```bash
tts-server --list_models
```

Run the server with pre-trained models:

```bash
tts-server --model_name tts_models/en/ljspeech/tacotron2-DCA --vocoder_name vocoder_models/en/ljspeech/multiband-melgan
```

### Using Custom Models

Run the server with custom models:

```bash
tts-server --tts_checkpoint /path/to/model.pth.tar --tts_config /path/to/config.json --vocoder_checkpoint /path/to/vocoder.pth.tar --vocoder_config /path/to/vocoder_config.json
```

### Running with GPU Acceleration

```bash
tts-server --model_name tts_models/en/ljspeech/tacotron2-DCA --vocoder_name vocoder_models/en/ljspeech/multiband-melgan --use_cuda True
```

Sources: [TTS/server/README.md:16-26](), [TTS/server/server.py:50-77]()

## 6. API Reference

The server provides a REST API for programmatic access to the TTS functionality.

### Endpoints

#### GET /api/tts

Synthesizes speech from text.

**Parameters:**
- `text` (required): The text to synthesize

**Response:**
- Content-Type: `audio/wav`
- Body: WAV audio file of the synthesized speech

**Example Request:**
```
GET /api/tts?text=Hello%20world
```

**Example Usage with curl:**
```bash
curl "http://localhost:5002/api/tts?text=Hello%20world" --output speech.wav
```

**Example Usage with JavaScript:**
```javascript
fetch('/api/tts?text=' + encodeURIComponent('Hello world'))
    .then(response => response.blob())
    .then(blob => {
        const url = URL.createObjectURL(blob);
        const audio = new Audio(url);
        audio.play();
    });
```

Sources: [TTS/server/server.py:101-108](), [TTS/server/templates/index.html:95-109]()

## 7. Web Interface

The server includes a browser-based interface for interactive text-to-speech generation.

### Main Interface

When you navigate to the server's root URL (e.g., `http://localhost:5002/`), you'll see a web interface with the following features:

- Text input field for entering text to synthesize
- "Speak" button to trigger synthesis
- Audio player to play the synthesized speech
- Optional "Model Details" button (if `--show_details=true`)

### Model Details Page

If the server is started with the `--show_details=true` flag, a "Model Details" button will be available that leads to a page showing:

- Command-line arguments used to start the server
- TTS model configuration parameters
- Vocoder model configuration parameters (if used)

This information can be useful for debugging and understanding the models being used.

Sources: [TTS/server/templates/index.html](), [TTS/server/templates/details.html](), [TTS/server/server.py:82-99]()

## 8. Production Deployment

For production environments, it's recommended to deploy the server with a production-grade web server like Nginx and a WSGI server like uWSGI.

### Example Deployment with nginx/uwsgi

1. Install the required packages:
```bash
apt-get install -y uwsgi uwsgi-plugin-python3 nginx espeak libsndfile1 python3-venv
```

2. Create and configure a Python virtual environment:
```bash
python3 -m venv /path/to/venv
source /path/to/venv/bin/activate
pip install -U pip setuptools wheel
pip install -U TTS
```

3. Configure Nginx and uWSGI (example configuration files provided with the package)

4. Start the services:
```bash
service nginx restart
uwsgi --ini uwsgi.ini
```

### Docker Deployment

There is also a community-maintained Docker image for Mozilla TTS, which can be used for container-based deployments.

Sources: [TTS/server/README.md:38-54](), [README.md:41-44]()

## 9. Example Applications

### Integrating with Web Applications

You can integrate the TTS Server API with web applications by making HTTP requests to the `/api/tts` endpoint. This is ideal for applications that need to generate speech dynamically, such as:

- Educational applications that read text aloud
- Accessibility tools for visually impaired users
- Voice-enabled chatbots or virtual assistants
- Language learning applications

### Integrating with Mobile Applications

Mobile applications can make HTTP requests to the server API to generate speech. This approach offloads the computational work to the server, which is beneficial for mobile devices with limited resources.

### Batch Processing

For applications that need to process large amounts of text into speech, you can create scripts that make sequential or parallel API requests to the server.

Sources: [TTS/server/server.py](), [TTS/server/templates/index.html:75-109]()

## 10. Troubleshooting

### Common Issues

1. **Model loading errors**: Ensure that the model paths are correct and that the models are compatible with your TTS version.

2. **Port conflicts**: If the server cannot bind to the specified port, check if another process is using it or try a different port with the `--port` argument.

3. **CUDA errors**: If using GPU acceleration, ensure that CUDA is properly installed and that your GPU has enough memory for the models.

4. **Slow performance**: Consider using GPU acceleration with the `--use_cuda True` flag or using a lighter model.

### Debugging

Run the server with the `--debug True` flag to enable Flask's debug mode, which provides more detailed error messages and automatic reloading when the code changes.

Sources: [TTS/server/server.py:29](), [TTS/server/conf.json:11]()

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/bin/compute_attention_masks.py](TTS/bin/compute_attention_masks.py)
- [TTS/bin/train_glow_tts.py](TTS/bin/train_glow_tts.py)
- [TTS/bin/train_speedy_speech.py](TTS/bin/train_speedy_speech.py)
- [TTS/bin/train_tacotron.py](TTS/bin/train_tacotron.py)
- [TTS/bin/train_vocoder_gan.py](TTS/bin/train_vocoder_gan.py)
- [TTS/bin/train_vocoder_wavegrad.py](TTS/bin/train_vocoder_wavegrad.py)
- [TTS/bin/train_vocoder_wavernn.py](TTS/bin/train_vocoder_wavernn.py)
- [TTS/tts/configs/config.json](TTS/tts/configs/config.json)
- [TTS/tts/configs/glow_tts_gated_conv.json](TTS/tts/configs/glow_tts_gated_conv.json)
- [TTS/tts/datasets/TTSDataset.py](TTS/tts/datasets/TTSDataset.py)
- [TTS/tts/layers/common_layers.py](TTS/tts/layers/common_layers.py)
- [TTS/tts/layers/generic/res_conv_bn.py](TTS/tts/layers/generic/res_conv_bn.py)
- [TTS/tts/layers/losses.py](TTS/tts/layers/losses.py)
- [TTS/tts/utils/speakers.py](TTS/tts/utils/speakers.py)
- [TTS/tts/utils/ssim.py](TTS/tts/utils/ssim.py)
- [TTS/tts/utils/synthesis.py](TTS/tts/utils/synthesis.py)
- [TTS/utils/training.py](TTS/utils/training.py)
- [TTS/vocoder/configs/universal_fullband_melgan.json](TTS/vocoder/configs/universal_fullband_melgan.json)

</details>



This page provides a comprehensive overview of the training process in Mozilla TTS. It covers how to train both text-to-speech (TTS) models and vocoder models. For information about data preparation specifically, see [Data Preparation](#5.1), and for deployment of trained models, see [Deployment](#6).

## Training Pipeline Overview

Mozilla TTS provides a modular training framework that supports various TTS and vocoder models. The training process generally follows these steps:

```mermaid
flowchart TD
    Config["Configuration Loading"] --> DataPrep["Data Preparation"]
    DataPrep --> ModelSetup["Model Setup"]
    ModelSetup --> Training["Training Loop"]
    Training --> Evaluation["Evaluation"]
    Training --> Checkpoint["Checkpointing"]
    
    subgraph Components
        LossFunc["Loss Functions"]
        Optimizer["Optimizers"]
        Scheduler["LR Schedulers"]
        AudioProc["Audio Processor"]
    end
    
    LossFunc --> Training
    Optimizer --> Training
    Scheduler --> Training
    AudioProc --> DataPrep
    AudioProc --> Evaluation
```

Sources: `TTS/bin/train_tacotron.py`, `TTS/bin/train_glow_tts.py`, `TTS/bin/train_speedy_speech.py`

## Training Configuration

Training configurations are specified in JSON files that define model architecture, training parameters, audio processing settings, optimization strategies, and more.

Key configuration components include:

| Configuration Section | Description | Example Parameters |
|-----------------------|-------------|-------------------|
| Audio | Audio processing parameters | `sample_rate`, `num_mels`, `fft_size`, etc. |
| Model | Model architecture details | `model` (e.g., "Tacotron2", "glow_tts"), architecture-specific params |
| Training | Training settings | `batch_size`, `epochs`, `seq_len_norm`, `mixed_precision` |
| Optimizer | Optimization algorithm config | `lr`, `wd` (weight decay), `grad_clip`, `warmup_steps` |
| Loss | Loss function parameters | Various loss weights and configurations |
| Validation | Evaluation settings | `run_eval`, `test_delay_epochs` |

Example configuration (abbreviated):

```json
{
  "model": "Tacotron2",
  "batch_size": 32,
  "epochs": 1000,
  "lr": 0.0001,
  "optimizer": "RAdam",
  "mixed_precision": true,
  "audio": {
    "sample_rate": 22050,
    "num_mels": 80,
    "fft_size": 1024
  }
}
```

Sources: `TTS/tts/configs/config.json`, `TTS/tts/configs/glow_tts_gated_conv.json`, `TTS/vocoder/configs/universal_fullband_melgan.json`

## Data Loading and Processing

The training pipeline uses specialized dataset classes to load and preprocess audio and text data. The data flow is organized as follows:

```mermaid
flowchart LR
    MetaData["Metadata Files"] --> Loader["Data Loader"]
    AudioFiles["Audio Files"] --> Loader
    Loader --> Dataset["Dataset Class"]
    Dataset --> Collate["Collate Function"]
    Collate --> BatchedData["Batched Data"]
    
    subgraph DataProcessing
        AP["AudioProcessor"] --> MelSpec["Mel Spectrograms"]
        TextCleaner["Text Cleaner"] --> Phonemes["Phonemes"]
        Phonemes --> TextSeq["Text Sequences"]
    end
    
    AP --> Dataset
    TextCleaner --> Dataset
```

The `MyDataset` class in `TTSDataset.py` handles:
- Loading and processing text data
- Converting text to phonemes (if enabled)
- Loading audio files
- Computing spectrograms
- Handling alignments

For multi-speaker models, the dataset also manages speaker mappings and embeddings.

Sources: `TTS/tts/datasets/TTSDataset.py`, `TTS/bin/train_tacotron.py:42-82`, `TTS/bin/train_glow_tts.py:40-80`

## Loss Functions

Mozilla TTS implements various loss functions for different model architectures:

### TTS Model Losses

```mermaid
graph TD
    subgraph "Tacotron Losses"
        TacotronLoss["TacotronLoss"] --> |contains| L1Loss["L1 Loss Masked"]
        TacotronLoss --> |contains| MSELoss["MSE Loss Masked"]
        TacotronLoss --> |contains| GALoss["Guided Attention Loss"]
        TacotronLoss --> |contains| BCELoss["BCE Loss (StopNet)"]
        TacotronLoss --> |contains| DSLoss["Differential Spectral Loss"]
        TacotronLoss --> |contains| SSIMLoss["SSIM Loss"]
    end
    
    subgraph "Glow-TTS Losses"
        GlowTTSLoss["GlowTTSLoss"] --> |contains| NLLLoss["Negative Log-Likelihood"]
        GlowTTSLoss --> |contains| DurLoss["Duration Loss"]
    end
    
    subgraph "SpeedySpeech Losses"
        SSLoss["SpeedySpeechLoss"] --> |contains| SSL1["L1 Loss"]
        SSLoss --> |contains| SSSSIM["SSIM Loss"]
        SSLoss --> |contains| SSHuber["Huber Loss"]
    end
```

### Vocoder Model Losses

Various vocoder models use different loss functions including:
- L1/MSE reconstruction loss
- Adversarial losses (for GAN-based models)
- Feature matching losses
- Multi-resolution STFT loss

Most loss functions are implemented with masking to handle variable-length sequences properly.

Sources: `TTS/tts/layers/losses.py`, `TTS/vocoder/layers/losses.py`

## Training Loop

The training process consists of training and evaluation loops. Let's examine the core training loop structure:

```mermaid
flowchart TD
    Start["Start Training"] --> LoadData["Load Data Batch"]
    LoadData --> FormatData["Format Data"]
    FormatData --> Forward["Forward Pass"]
    Forward --> Loss["Calculate Loss"]
    Loss --> Backward["Backward Pass"]
    Backward --> Optimize["Optimizer Step"]
    Optimize --> UpdateLR["Update Learning Rate"]
    UpdateLR --> Log["Log Metrics"]
    Log --> Visualize["Visualize (if step interval)"]
    Visualize --> Checkpoint["Save Checkpoint (if step interval)"]
    Checkpoint --> NextStep{"Next Step?"}
    NextStep -->|Yes| LoadData
    NextStep -->|No| NextEpoch{"Next Epoch?"}
    NextEpoch -->|Yes| Start
    NextEpoch -->|No| End["End Training"]
```

Key components of the training loop:

1. **Data loading**: Batches are loaded using DataLoader
2. **Forward pass**: Model generates predictions
3. **Loss calculation**: Using appropriate loss functions
4. **Optimization**: Backward pass and parameter updates
5. **Logging**: Record metrics, visualize spectrograms and alignments
6. **Checkpointing**: Save model weights periodically

The training loop is implemented with support for:
- Mixed precision training (using PyTorch AMP)
- Distributed training across multiple GPUs
- Gradient clipping to prevent exploding gradients
- Learning rate scheduling (including NoamLR scheduler)
- TensorBoard logging for visualization

Sources: `TTS/bin/train_tacotron.py:133-328`, `TTS/bin/train_glow_tts.py:161-320`, `TTS/utils/training.py`

## Model-Specific Training

Mozilla TTS supports training various model architectures, each with specific considerations:

### Tacotron/Tacotron2 Training

Tacotron models convert text to mel spectrograms using attention mechanisms:

```mermaid
flowchart LR
    Text["Text Input"] --> Encoder["Encoder"]
    Encoder --> Attention["Attention Mechanism"]
    Attention --> Decoder["Decoder"]
    Decoder --> PostNet["PostNet"]
    PostNet --> MelSpec["Mel Spectrogram"]
    
    StopNet["StopNet"] --> EndFlag["End-of-sequence Flag"]
    Decoder --> StopNet
```

Tacotron training includes:
- Separate optimization for StopNet (optional)
- Guided attention loss (optional)
- Teacher forcing during training
- Gradual reduction of reduction factor and increased batch size during training

Sources: `TTS/bin/train_tacotron.py`

### Glow-TTS Training

Glow-TTS uses a flow-based approach for faster and more robust training:

```mermaid
flowchart LR
    Text["Text Input"] --> TextEnc["Text Encoder"]
    TextEnc --> Duration["Duration Predictor"]
    TextEnc --> Flow["Flow Blocks"]
    Duration --> Alignment["Duration-based Alignment"]
    Alignment --> Flow
    Flow --> MelSpec["Mel Spectrogram"]
```

Glow-TTS training includes:
- Data-dependent initialization for flow layers
- Monotonic alignment search (optional)
- Negative log-likelihood and duration loss optimization

Sources: `TTS/bin/train_glow_tts.py`

### SpeedySpeech Training

SpeedySpeech is a non-autoregressive model focused on fast inference:

```mermaid
flowchart LR
    Text["Text Input"] --> TextEnc["Text Encoder"]
    TextEnc --> Duration["Duration Predictor"]
    TextEnc --> UpSample["Upsampling"]
    Duration --> UpSample
    UpSample --> MelDec["Mel Decoder"]
    MelDec --> MelSpec["Mel Spectrogram"]
```

SpeedySpeech training includes:
- Duration prediction training
- L1, SSIM, and Huber loss components
- Feed-forward architecture for parallel computation

Sources: `TTS/bin/train_speedy_speech.py`

### Vocoder Training

Vocoder models convert mel spectrograms to audio waveforms:

```mermaid
flowchart LR
    MelSpec["Mel Spectrogram"] --> Vocoder["Vocoder Model"]
    Vocoder --> Audio["Audio Waveform"]
    
    subgraph "Vocoder Types"
        WaveRNN["WaveRNN"]
        WaveGrad["WaveGrad"]
        MelGAN["MelGAN"]
        HifiGAN["HifiGAN"]
    end
```

Vocoder training specifics:
- **WaveRNN**: Autoregressive model with discretized mixture of logistics loss
- **WaveGrad**: Noise-to-signal model with diffusion-based generation
- **GAN-based vocoders**: Adversarial training with generator and discriminator networks

Sources: `TTS/bin/train_vocoder_wavernn.py`, `TTS/bin/train_vocoder_wavegrad.py`, `TTS/bin/train_vocoder_gan.py`

## Evaluation and Checkpointing

During training, models are periodically evaluated on a validation set:

```mermaid
flowchart TD
    Start["Start Evaluation"] --> LoadData["Load Validation Data"]
    LoadData --> NoGrad["Disable Gradient Calculation"]
    NoGrad --> Forward["Forward Pass"]
    Forward --> Loss["Calculate Validation Loss"]
    Loss --> Synth["Synthesize Test Samples"]
    Synth --> Log["Log Metrics"]
    Log --> Visual["Generate Visualizations"]
    Visual --> Audio["Generate Audio Samples"]
    Audio --> End["End Evaluation"]
```

The evaluation process:
1. Computes validation losses
2. Generates spectrograms and alignments for visualization
3. Synthesizes audio from predefined test sentences
4. Logs metrics to TensorBoard
5. Saves model checkpoints based on best validation loss

Models are saved in checkpoint files that contain:
- Model weights
- Optimizer state
- Learning rate scheduler state
- Current step/epoch information
- Loss values
- AMP scaler state (if using mixed precision)

Sources: `TTS/bin/train_tacotron.py:331-491`, `TTS/bin/train_glow_tts.py:323-468`, `TTS/tts/utils/io.py`

## Mixed Precision Training

Mozilla TTS supports mixed precision training using PyTorch's AMP (Automatic Mixed Precision) to speed up training and reduce memory usage:

```mermaid
flowchart LR
    Input["Input Data"] --> AMP["torch.cuda.amp.autocast"]
    AMP --> Forward["Forward Pass (FP16)"]
    Forward --> Loss["Loss Calculation"]
    Loss --> Scaler["GradScaler.scale(loss)"]
    Scaler --> Backward["Backward Pass"]
    Backward --> Unscale["GradScaler.unscale_(optimizer)"]
    Unscale --> Clip["Gradient Clipping"]
    Clip --> Step["GradScaler.step(optimizer)"]
    Step --> Update["GradScaler.update()"]
```

When mixed precision is enabled (`mixed_precision: true` in config):
1. Model computations are performed in FP16 where possible
2. Loss scaling prevents underflow in gradients
3. Optimizer updates use FP32 for accuracy

Sources: `TTS/bin/train_tacotron.py:162-207`, `TTS/bin/train_glow_tts.py:186-208`

## Multi-GPU Training

Mozilla TTS supports distributed training across multiple GPUs using either:
- PyTorch's DistributedDataParallel (DDP) for Glow-TTS
- Gradient allreduce for Tacotron models

This enables efficient scaling of training to multiple GPUs with appropriate synchronization of gradients and model updates.

Sources: `TTS/bin/train_tacotron.py:504-575`, `TTS/bin/train_glow_tts.py:531-534`, `TTS/utils/distribute.py`

## Monitoring Training Progress

Training progress is monitored through various mechanisms:

1. **Console logging**: Regular updates on training metrics
2. **TensorBoard logging**: Loss curves, spectrograms, alignments, and audio samples
3. **Model checkpoints**: Saved periodically and on best validation loss
4. **Test synthesis**: Generation of audio from test sentences

TensorBoard visualizations include:
- Training and validation loss curves
- Model parameter statistics
- Generated and ground truth spectrograms
- Attention alignments
- Audio samples

Sources: `TTS/utils/console_logger.py`, `TTS/utils/tensorboard_logger.py`

## Command-Line Usage

Training is initiated via command-line scripts with options for configuration, restoration from checkpoints, and distributed training:

```bash
python TTS/bin/train_tacotron.py --config_path config.json
```

Common command-line options:
- `--config_path`: Path to configuration JSON file
- `--continue_path`: Path to folder with existing training to continue
- `--restore_path`: Path to specific checkpoint to restore from
- `--debug`: Run without verifying commit integrity
- Distributed training options: `--rank`, `--group_id`

Sources: `TTS/bin/train_tacotron.py:643-676`, `TTS/bin/train_glow_tts.py:569-601`

## Tips for Successful Training

1. **Dataset quality**: Clean, consistent datasets yield better results
2. **Model selection**: Choose appropriate model for your use case
3. **Hyperparameter tuning**: Adjust batch size, learning rate and loss weights
4. **Gradual training**: For Tacotron, gradually reduce the reduction factor and increase batch size
5. **Mixed precision**: Enable for faster training on modern GPUs
6. **Phoneme inputs**: Use phonemes instead of raw characters for better pronunciation
7. **Monitoring alignments**: For attention-based models, check alignment quality regularly

Sources: `TTS/tts/configs/config.json:67`, `TTS/bin/train_tacotron.py:600-616`

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.compute](.compute)
- [TTS/tts/utils/text/__init__.py](TTS/tts/utils/text/__init__.py)
- [tests/symbols_tests.py](tests/symbols_tests.py)
- [tests/test_demo_server.py](tests/test_demo_server.py)
- [tests/test_loader.py](tests/test_loader.py)
- [tests/test_text_processing.py](tests/test_text_processing.py)

</details>



This document describes the process of preparing text and audio data for training TTS models in the Mozilla TTS system. Proper data preparation is critical for achieving high-quality voice synthesis results.

For information about using this prepared data in the actual training process, see [Training TTS Models](#5.2) and [Training Vocoder Models](#5.3).

## Overview of the Data Preparation Pipeline

The data preparation pipeline in Mozilla TTS transforms raw text and audio files into a format suitable for training neural network models. This involves processing both text and audio components of the training data.

```mermaid
graph TD
    subgraph "Data Preparation Pipeline"
        RawText["Raw Text"] --> TextProcessing["Text Processing"]
        RawAudio["Audio Files"] --> AudioProcessing["Audio Processing"]
        
        TextProcessing --> TextSequence["Text/Phoneme Sequences"]
        AudioProcessing --> MelSpectrograms["Mel Spectrograms"]
        AudioProcessing --> LinearSpectrograms["Linear Spectrograms (optional)"]
        
        TextSequence --> TTSDataset["TTSDataset.MyDataset"]
        MelSpectrograms --> TTSDataset
        LinearSpectrograms --> TTSDataset
        
        TTSDataset --> DataLoader["DataLoader"]
        DataLoader --> TrainingModel["Model Training"]
    end
```

Sources: [tests/test_loader.py:35-55](), [TTS/tts/utils/text/__init__.py:28-203]()

## Text Data Preparation

### Text Processing Steps

Text processing converts raw text into numerical sequences that the models can understand. This involves several key steps:

```mermaid
graph LR
    subgraph "Text Processing Flow"
        Input["Input Text"] --> Cleaning["Text Cleaning"]
        Cleaning --> PhonemeConversion["Phoneme Conversion (optional)"]
        PhonemeConversion --> Tokenization["Tokenization"]
        Tokenization --> Sequencing["Sequence Creation"]
        Sequencing --> SpecialTokens["Add Special Tokens (BOS/EOS)"]
    end
```

Sources: [TTS/tts/utils/text/__init__.py:78-96]()

### Text Cleaning

Text cleaning removes inconsistencies and normalizes the text. The system supports multiple cleaning methods through the `cleaners` module. The cleaner to use is specified in the configuration file.

```
Raw Text → "Hello, world! (example 123)" 
Cleaned Text → "hello world example one hundred twenty three"
```

Sources: [TTS/tts/utils/text/__init__.py:177-183]()

### Phoneme Conversion

Converting text to phonemes improves pronunciation modeling by representing how words should sound rather than how they're spelled. This is especially important for languages with complex pronunciation rules.

The `text2phone` function uses the external `phonemizer` library with the `espeak` backend to convert text to phonetic representations:

```
Cleaned Text → "hello world"
Phonetic Text → "həloʊ wɜːld"
```

Sources: [TTS/tts/utils/text/__init__.py:28-60]()

### Sequence Creation

The final step is to convert the text or phonemes into numerical sequences by mapping each character or phoneme to a unique ID:

```
Phonetic Text → "həloʊ wɜːld"
Numerical Sequence → [45, 18, 67, 89, 32, 90, 24, 76, 39]
```

When using phonemes, the function `phoneme_to_sequence` handles this conversion.

Sources: [TTS/tts/utils/text/__init__.py:78-98](), [TTS/tts/utils/text/__init__.py:190-191]()

## Audio Data Preparation

### Audio Processing Steps

Audio processing converts raw audio files into spectral features used for training. The main steps include:

```mermaid
graph LR
    subgraph "Audio Processing Flow"
        AudioFile["Audio File (.wav)"] --> LoadAudio["Load Audio"]
        LoadAudio --> Normalize["Normalize Audio"]
        Normalize --> ComputeSpectrograms["Compute Spectrograms"]
        ComputeSpectrograms --> MelSpec["Mel Spectrogram"]
        ComputeSpectrograms --> LinearSpec["Linear Spectrogram (optional)"]
    end
```

Sources: [tests/test_loader.py:125-156]()

### Mel and Linear Spectrogram Generation

The `AudioProcessor` class handles the conversion of audio files to spectrograms:

1. **Mel Spectrograms**: These are perceptually-weighted spectral features that serve as the primary training target for most TTS models.
2. **Linear Spectrograms**: These are linear-scale spectral features that might be used by some models or for vocoder training.

The system supports various configurations for spectrogram generation, including FFT size, window size, hop length, and normalization methods.

Sources: [tests/test_loader.py:33-34](), [tests/test_loader.py:136-148]()

## Dataset Organization and Processing

### Supported Dataset Formats

Mozilla TTS supports various dataset formats, with LJSpeech being a commonly used example:

```
LJSpeech-style directory structure:
|- wavs/
|  |- file1.wav
|  |- file2.wav
|  |- ...
|- metadata.csv (format: "file_id|text|normalized_text")
```

The metadata file provides a mapping between audio files and their corresponding text transcriptions.

Sources: [tests/test_loader.py:36]()

### Dataset Class

The `TTSDataset.MyDataset` class handles the loading and processing of datasets:

```mermaid
graph TD
    subgraph "Dataset Processing"
        MetadataFile["Metadata File"] --> ParseItems["Parse Items"]
        ParseItems --> ItemsList["Items List"]
        ItemsList --> BatchGrouping["Batch Grouping (Optional)"]
        
        AudioFiles["Audio Files"] --> AudioProcessor["AudioProcessor"]
        AudioProcessor --> ProcessedFeatures["Processed Features"]
        
        ItemsList --> TTSDataset["TTSDataset.MyDataset"]
        ProcessedFeatures --> TTSDataset
        BatchGrouping --> TTSDataset
        
        TTSDataset --> Collate["collate_fn"]
        Collate --> Batches["Data Batches"]
    end
```

Sources: [tests/test_loader.py:37-54]()

### Batch Processing and Optimization

The dataset class offers several optimizations for efficient training:

1. **Batch Group Size**: Groups samples of similar lengths together to minimize padding, improving training efficiency.
2. **Sequence Length Filtering**: Filters out sequences that are too short or too long, focusing training on appropriate samples.
3. **Sorting**: Sorts samples by length to optimize memory usage during training.

Sources: [tests/test_loader.py:92-117]()

## The Data Loader

The PyTorch `DataLoader` class handles batch creation and iteration through the dataset:

```python
dataloader = DataLoader(
    dataset,
    batch_size=batch_size,
    shuffle=False,
    collate_fn=dataset.collate_fn,
    drop_last=True,
    num_workers=num_loader_workers
)
```

Each batch from the dataloader contains:
- Text input (numerical sequences)
- Text lengths
- Speaker identifiers (for multi-speaker models)
- Linear spectrograms (if enabled)
- Mel spectrograms
- Spectrogram lengths
- Stop tokens
- Item indices (original file paths)

Sources: [tests/test_loader.py:48-54](), [tests/test_loader.py:61-72]()

## Data Verification and Quality Checks

The data preparation pipeline includes several verification steps to ensure high-quality training data:

1. **Text Sequence Validation**: Ensures no negative values in text inputs
2. **Spectrogram Range Checking**: Verifies spectrogram values fall within expected normalization ranges
3. **Alignment Verification**: Confirms that text and audio lengths are properly aligned
4. **Padding Verification**: Ensures proper padding of sequences to create uniform batch sizes

These checks are critical for detecting issues in the data preparation process that could lead to training problems.

Sources: [tests/test_loader.py:73-90](), [tests/test_loader.py:158-168]()

## Dependencies and Prerequisites

The data preparation pipeline requires several external dependencies:

- **sox**: For audio file manipulation
- **ffmpeg**: For audio conversion
- **espeak**: For phoneme conversion
- **phonemizer**: Python library for converting text to phonemes

These dependencies should be installed before attempting to prepare data for training.

Sources: [.compute:1-7]()

## Summary

The data preparation process in Mozilla TTS involves coordinated processing of text and audio data to create paired samples for model training. This process ensures that the model receives consistent, normalized inputs and targets, which is essential for successful TTS model training.

---

# Page: Training TTS Models

# Training TTS Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/bin/compute_attention_masks.py](TTS/bin/compute_attention_masks.py)
- [TTS/bin/train_glow_tts.py](TTS/bin/train_glow_tts.py)
- [TTS/bin/train_speedy_speech.py](TTS/bin/train_speedy_speech.py)
- [TTS/bin/train_tacotron.py](TTS/bin/train_tacotron.py)
- [TTS/bin/train_vocoder_gan.py](TTS/bin/train_vocoder_gan.py)
- [TTS/bin/train_vocoder_wavegrad.py](TTS/bin/train_vocoder_wavegrad.py)
- [TTS/bin/train_vocoder_wavernn.py](TTS/bin/train_vocoder_wavernn.py)
- [TTS/tts/configs/config.json](TTS/tts/configs/config.json)
- [TTS/tts/configs/glow_tts_gated_conv.json](TTS/tts/configs/glow_tts_gated_conv.json)
- [TTS/tts/datasets/TTSDataset.py](TTS/tts/datasets/TTSDataset.py)
- [TTS/tts/layers/common_layers.py](TTS/tts/layers/common_layers.py)
- [TTS/tts/layers/generic/res_conv_bn.py](TTS/tts/layers/generic/res_conv_bn.py)
- [TTS/tts/layers/generic/wavenet.py](TTS/tts/layers/generic/wavenet.py)
- [TTS/tts/layers/glow_tts/decoder.py](TTS/tts/layers/glow_tts/decoder.py)
- [TTS/tts/layers/glow_tts/duration_predictor.py](TTS/tts/layers/glow_tts/duration_predictor.py)
- [TTS/tts/layers/glow_tts/encoder.py](TTS/tts/layers/glow_tts/encoder.py)
- [TTS/tts/layers/glow_tts/glow.py](TTS/tts/layers/glow_tts/glow.py)
- [TTS/tts/layers/glow_tts/transformer.py](TTS/tts/layers/glow_tts/transformer.py)
- [TTS/tts/layers/losses.py](TTS/tts/layers/losses.py)
- [TTS/tts/models/glow_tts.py](TTS/tts/models/glow_tts.py)
- [TTS/tts/utils/speakers.py](TTS/tts/utils/speakers.py)
- [TTS/tts/utils/ssim.py](TTS/tts/utils/ssim.py)
- [TTS/tts/utils/synthesis.py](TTS/tts/utils/synthesis.py)
- [TTS/utils/training.py](TTS/utils/training.py)
- [TTS/vocoder/configs/universal_fullband_melgan.json](TTS/vocoder/configs/universal_fullband_melgan.json)
- [tests/test_speedy_speech_train.sh](tests/test_speedy_speech_train.sh)

</details>



This document explains how to train Text-to-Speech (TTS) models using the Mozilla TTS framework. It covers the training process, supported architectures, configuration options, and best practices. For information about data preparation, see [Data Preparation](#5.1), and for training vocoder models specifically, see [Training Vocoder Models](#5.3).

## Training Process Overview

Training a TTS model in Mozilla TTS follows a standard machine learning workflow, with specific components designed for speech synthesis.

```mermaid
graph TD
    subgraph "Training Pipeline"
        TextData["Text Data"] --> DataLoader["DataLoader"]
        AudioData["Audio Data"] --> |"Processed by AudioProcessor"| MelSpecs["Mel Spectrograms"]
        MelSpecs --> DataLoader
        DataLoader --> |"Batched Data"| Model["TTS Model"]
        Model --> |"Predictions"| LossFunc["Loss Function"]
        MelSpecs --> |"Ground Truth"| LossFunc
        LossFunc --> |"Gradients"| Optimizer
        Optimizer --> |"Update Weights"| Model
        Model --> |"Checkpoints"| SaveModel["Save Model"]
        LossFunc --> |"Metrics"| TensorBoard["TensorBoard Logging"]
        Model --> |"Sample Audio"| TensorBoard
    end
```

Sources: [TTS/bin/train_tacotron.py](TTS/bin/train_tacotron.py), [TTS/bin/train_glow_tts.py](TTS/bin/train_glow_tts.py), [TTS/bin/train_speedy_speech.py](TTS/bin/train_speedy_speech.py)

## Supported Model Architectures

Mozilla TTS supports training several TTS model architectures, each with different characteristics and trade-offs.

```mermaid
graph LR
    subgraph "Model Architectures"
        direction LR
        Tacotron["Tacotron/Tacotron2"] -->|"Autoregressive"| Attention["Attention-based"]
        GlowTTS -->|"Non-autoregressive"| Flow["Flow-based"]
        SpeedySpeech -->|"Non-autoregressive"| Duration["Duration-based"]
    end
    
    Attention --> Features1["- Sequence-to-sequence model
                     - High quality but slow inference
                     - Attention alignment learning"]
                     
    Flow --> Features2["- Fast inference
               - Parallel generation
               - Probabilistic model
               - Explicit duration modeling"]
               
    Duration --> Features3["- Fast inference
                   - Parallel generation
                   - Explicit duration modeling"]
```

Sources: [TTS/tts/models/glow_tts.py](TTS/tts/models/glow_tts.py), [TTS/bin/train_tacotron.py](TTS/bin/train_tacotron.py), [TTS/bin/train_speedy_speech.py](TTS/bin/train_speedy_speech.py)

### Tacotron and Tacotron2

Tacotron models are autoregressive sequence-to-sequence models with attention. They generate mel spectrograms one frame at a time, conditioning each new frame on previously generated ones.

Key components:
- Encoder: Processes text embeddings
- Attention: Aligns text and audio (supports various attention types)
- Decoder: Generates mel spectrograms autoregressively
- Postnet: Refines the output spectrograms
- Stopnet: Predicts when to stop generation

Training a Tacotron model in Mozilla TTS offers several enhancements:
- Various attention mechanisms (forward attention, guided attention)
- Double decoder consistency for improved attention learning
- Differential spectral loss and SSIM loss

Sources: [TTS/bin/train_tacotron.py](TTS/bin/train_tacotron.py), [TTS/tts/layers/losses.py:261-399](TTS/tts/layers/losses.py)

### GlowTTS

GlowTTS is a non-autoregressive model that uses normalizing flows. It enables faster synthesis by generating all spectrogram frames in parallel.

Key components:
- Encoder: Converts text to latent distributions and duration predictions
- Decoder: Transforms latent variables to mel spectrograms using flow-based architecture
- Duration Predictor: Explicitly models phoneme durations

The GlowTTS training process has two significant stages:
1. Maximum Likelihood learning of the flow model
2. Duration modeling for proper alignment

Sources: [TTS/tts/models/glow_tts.py](TTS/tts/models/glow_tts.py), [TTS/bin/train_glow_tts.py](TTS/bin/train_glow_tts.py), [TTS/tts/layers/losses.py:402-428](TTS/tts/layers/losses.py)

### Speedy Speech

Speedy Speech is a non-autoregressive model focused on fast inference. It uses explicit duration prediction and convolutional architecture.

Key components:
- Encoder: Processes text embeddings
- Duration Predictor: Predicts phoneme durations
- Length Regulator: Expands features according to predicted durations
- Decoder: Converts expanded features to mel spectrograms

Sources: [TTS/bin/train_speedy_speech.py](TTS/bin/train_speedy_speech.py), [TTS/tts/layers/losses.py:431-447](TTS/tts/layers/losses.py)

## Model Architecture Details

### GlowTTS Architecture

```mermaid
graph TD
    subgraph "GlowTTS Model"
        TextInput["Text Input"] --> Embedding["Embedding Layer"]
        Embedding --> Encoder["Encoder
        - Transformer/Conv layers
        - Projects to distribution"]
        
        Encoder --> MeanProj["Mean Projection"]
        Encoder --> LogVarProj["Log Variance Projection"]
        Encoder --> DurPredictor["Duration Predictor"]
        
        MeanProj --> LatentDist["Latent Distribution"]
        LogVarProj --> LatentDist
        
        LatentDist --> |"Flow-based transformation"| Decoder["Decoder
        - ActNorm
        - Invertible 1x1 Conv
        - Affine Coupling"]
        
        Decoder --> MelSpec["Mel Spectrograms"]
        
        DurPredictor --> |"During inference"| Expand["Length Regulation"]
        Expand --> |"Controls generation length"| Decoder
    end
```

Sources: [TTS/tts/models/glow_tts.py](TTS/tts/models/glow_tts.py), [TTS/tts/layers/glow_tts/encoder.py](TTS/tts/layers/glow_tts/encoder.py), [TTS/tts/layers/glow_tts/decoder.py](TTS/tts/layers/glow_tts/decoder.py)

## Training Configuration

The configuration file is central to training a TTS model in Mozilla TTS. It specifies all parameters related to the model architecture, training process, audio processing, and optimization.

### Core Configuration Categories

| Category | Description | Example Parameters |
|----------|-------------|-------------------|
| Audio | Audio processing parameters | `sample_rate`, `num_mels`, `hop_length` |
| Model | Model architecture and features | `model: "tacotron2"`, `use_gst`, `hidden_channels` |
| Training | General training settings | `batch_size`, `epochs`, `grad_clip` |
| Loss | Loss function weights and components | `loss_masking`, `guided_attention`, `ssim_loss` |
| Optimizer | Optimizer settings | `lr`, `weight_decay`, `warmup_steps` |
| Validation | Evaluation and testing | `run_eval`, `test_delay_epochs` |

Sources: [TTS/tts/configs/config.json](TTS/tts/configs/config.json)

### Key Configuration Parameters

```javascript
{
    // General model settings
    "model": "Tacotron2",  // Model type: "Tacotron", "Tacotron2", "glow_tts", "speedy_speech"
    
    // Data processing
    "text_cleaner": "phoneme_cleaners",  // Text normalization method
    "use_phonemes": true,  // Whether to use phoneme inputs
    "batch_size": 32,  // Training batch size
    
    // Training parameters
    "epochs": 1000,
    "lr": 0.0001,
    "grad_clip": 1.0,
    "mixed_precision": true,  // Enable mixed precision training
    
    // Loss components
    "loss_masking": true,  // Enable loss masking for variable-length sequences
    "decoder_loss_alpha": 0.5,  // Weight for decoder loss
    "postnet_loss_alpha": 0.25,  // Weight for postnet loss
    "ga_alpha": 5.0,  // Weight for guided attention loss
    
    // Advanced features
    "bidirectional_decoder": false,  // Enable bidirectional decoder
    "double_decoder_consistency": true,  // Use double decoder consistency technique
}
```

Sources: [TTS/tts/configs/config.json](TTS/tts/configs/config.json), [TTS/tts/configs/glow_tts_gated_conv.json](TTS/tts/configs/glow_tts_gated_conv.json)

## Loss Functions

Mozilla TTS implements specialized loss functions for each model architecture, combining multiple components to promote high-quality speech synthesis.

```mermaid
graph TD
    subgraph "Model-Specific Loss Functions"
        TacotronLoss --> TacComponents["Components:
        - Decoder loss (L1/MSE)
        - Postnet loss (L1/MSE)
        - Stop token loss (BCE)
        - Guided attention loss
        - Differential spectral loss
        - SSIM loss"]
        
        GlowTTSLoss --> GlowComponents["Components:
        - Negative log-likelihood
        - Duration prediction loss"]
        
        SpeedySpeechLoss --> SpeedyComponents["Components:
        - L1 loss
        - SSIM loss
        - Duration (Huber) loss"]
    end
```

Sources: [TTS/tts/layers/losses.py](TTS/tts/layers/losses.py)

### Tacotron Loss

The Tacotron loss is a weighted combination of multiple loss components:

```python
loss = decoder_alpha * decoder_loss + postnet_alpha * postnet_loss
```

Additional optional components include:
- Stop token loss for end-of-sequence prediction
- Guided attention loss (encourages diagonal attention alignment)
- Differential spectral loss (encourages temporal consistency)
- SSIM loss (measures structural similarity in spectrograms)

Sources: [TTS/tts/layers/losses.py:261-399](TTS/tts/layers/losses.py)

### GlowTTS Loss

GlowTTS combines two main loss components:

1. Negative log-likelihood (NLL) for the flow model:
   ```python
   log_mle = self.constant_factor + (pz - torch.sum(log_det)) / (torch.sum(y_lengths) * z.shape[1])
   ```

2. Duration prediction loss (using Huber loss):
   ```python
   loss_dur = torch.nn.functional.smooth_l1_loss(o_dur_log, o_attn_dur, reduction='sum') / torch.sum(x_lengths)
   ```

The total loss is the sum of these components:
```python
loss = log_mle + loss_dur
```

Sources: [TTS/tts/layers/losses.py:402-428](TTS/tts/layers/losses.py)

### Speedy Speech Loss

Speedy Speech combines three loss components:

1. L1 loss on spectrogram prediction
2. SSIM loss for structural similarity
3. Huber loss for duration prediction

```python
loss = l1_loss + ssim_loss + huber_loss
```

Each component can be weighted according to the configuration.

Sources: [TTS/tts/layers/losses.py:431-447](TTS/tts/layers/losses.py)

## Training Commands

### Basic Training Command

To start training a TTS model, use the appropriate training script with a configuration file:

```bash
python TTS/bin/train_glow_tts.py --config_path path/to/config.json
```

Replace `train_glow_tts.py` with the script for your chosen model:
- `train_tacotron.py` for Tacotron/Tacotron2
- `train_glow_tts.py` for GlowTTS
- `train_speedy_speech.py` for Speedy Speech

### Important Command Line Arguments

| Argument | Description |
|----------|-------------|
| `--config_path` | Path to the JSON configuration file |
| `--restore_path` | Path to a checkpoint to continue training |
| `--continue_path` | Path to a training output folder to continue training |
| `--debug` | Run in debug mode without checking git commits |
| `--rank` | Process rank for distributed training |
| `--group_id` | Process group ID for distributed training |

Sources: [TTS/bin/train_glow_tts.py:568-601](TTS/bin/train_glow_tts.py), [TTS/bin/train_tacotron.py:643-663](TTS/bin/train_tacotron.py)

### Continuing Training

To continue training from a previous run:

```bash
python TTS/bin/train_glow_tts.py --continue_path path/to/previous/output/folder
```

This will automatically find the latest checkpoint and continue training.

Sources: [TTS/bin/train_glow_tts.py:604-610](TTS/bin/train_glow_tts.py)

### Fine-tuning a Pre-trained Model

To fine-tune an existing model on new data:

```bash
python TTS/bin/train_glow_tts.py --config_path path/to/config.json --restore_path path/to/model_checkpoint.pth.tar
```

Sources: [TTS/bin/train_glow_tts.py:503-525](TTS/bin/train_glow_tts.py)

## Training Process Details

### Tacotron/Tacotron2 Training

The Tacotron training process includes several key components:

1. Text and audio data are loaded and processed
2. The model processes text to produce mel spectrograms
3. Multiple loss components are calculated
4. Optional techniques like double decoder consistency are applied
5. Gradual training can be used to improve stability (reducing outputs per step)

Key features of the Tacotron training process:
- Guided attention to help the model learn proper alignments
- Forward attention option for faster convergence
- Double decoder consistency for better attention
- Support for multi-speaker models

Sources: [TTS/bin/train_tacotron.py:133-317](TTS/bin/train_tacotron.py)

### GlowTTS Training

The GlowTTS training process has unique aspects due to its flow-based architecture:

1. Data-dependent initialization of flow layers
2. Forward pass computes latent variables and transformations
3. Maximum likelihood optimization of the flow model
4. Explicit duration modeling using attention-derived alignments

Training includes computing alignments using a maximum path algorithm, which are then used to train the duration predictor.

Sources: [TTS/bin/train_glow_tts.py:122-158](TTS/bin/train_glow_tts.py), [TTS/bin/train_glow_tts.py:161-221](TTS/bin/train_glow_tts.py)

### Speedy Speech Training

Speedy Speech training focuses on the duration predictor and spectrogram quality:

1. Durations are extracted from attention matrices
2. The model is trained with a combination of spectral losses and duration loss
3. Non-autoregressive generation enables parallel training

Sources: [TTS/bin/train_speedy_speech.py:138-212](TTS/bin/train_speedy_speech.py)

## Distributed Training

Mozilla TTS supports distributed training across multiple GPUs to accelerate the training process.

```mermaid
graph TD
    subgraph "Distributed Training"
        Init["Initialize Distributed Training"] --> SetupDataParallel["Setup Data Parallel Model"]
        SetupDataParallel --> SetupSampler["Setup Distributed Sampler"]
        SetupSampler --> TrainLoop["Train with Synchronized Gradients"]
        TrainLoop --> AggregateMetrics["Aggregate Metrics Across GPUs"]
    end
```

### Setting Up Distributed Training

To use distributed training:

1. Set up the distributed environment in the configuration:
   ```json
   "distributed": {
       "backend": "nccl",
       "url": "tcp://localhost:54321"
   }
   ```

2. Launch training with the distributed launcher:
   ```bash
   python -m torch.distributed.launch --nproc_per_node=NUM_GPUS TTS/bin/train_glow_tts.py --config_path config.json --rank 0 --group_id "group_name"
   ```

3. The training script will automatically:
   - Initialize the distributed backend
   - Wrap the model in DistributedDataParallel
   - Use a DistributedSampler for the data loader
   - Aggregate losses and metrics across GPUs

Sources: [TTS/bin/train_glow_tts.py:480-483](TTS/bin/train_glow_tts.py), [TTS/bin/train_glow_tts.py:532-533](TTS/bin/train_glow_tts.py)

## Training Monitoring and Visualization

Mozilla TTS provides extensive logging and visualization capabilities to monitor training progress.

### TensorBoard Logging

Training metrics and visualizations are logged to TensorBoard, including:

- Loss values for all components
- Learning rate and gradient norms
- Generated spectrograms
- Attention alignments
- Sample audio generated during training

To view these logs, run:
```bash
tensorboard --logdir=/path/to/output/folder
```

Sources: [TTS/bin/train_glow_tts.py:260-307](TTS/bin/train_glow_tts.py), [TTS/bin/train_tacotron.py:269-315](TTS/bin/train_tacotron.py)

### Model Checkpoints

Models are saved at regular intervals specified by the `save_step` parameter in the configuration:

```json
"save_step": 10000,      // Save checkpoint every 10,000 steps
"checkpoint": true       // Enable checkpoint saving
```

The best model based on validation loss is also saved separately.

Sources: [TTS/bin/train_glow_tts.py:272-275](TTS/bin/train_glow_tts.py), [TTS/tts/utils/io.py:save_best_model](TTS/tts/utils/io.py)

## Practical Tips and Best Practices

### General Recommendations

1. **Start with smaller datasets**: Begin with a small, high-quality dataset to ensure your setup works.
2. **Use phonemes**: Enable `use_phonemes: true` for better pronunciation.
3. **Use mixed precision**: Enable `mixed_precision: true` to speed up training and reduce memory usage.
4. **Gradually reduce outputs_per_step**: For Tacotron, start with higher values (5-7) and gradually decrease to 1.
5. **Monitor attention alignments**: Good alignments are crucial for quality; use guided attention if needed.

### Model-Specific Tips

**Tacotron/Tacotron2**:
- Enable double decoder consistency to improve attention alignment
- Use guided attention for difficult datasets
- Use gradual training to improve stability

**GlowTTS**:
- Ensure proper data-dependent initialization
- Tune the noise and length scale parameters for synthesis
- Use a higher batch size if possible

**Speedy Speech**:
- Start with pre-computed attention alignments
- Balance the weights between spectral and duration losses

### Troubleshooting Common Issues

| Issue | Possible Solution |
|-------|-------------------|
| Attention failures | Enable guided attention or double decoder consistency |
| Training instability | Reduce learning rate, increase batch size, try gradient clipping |
| Poor audio quality | Check mel spectrogram parameters, ensure proper normalization |
| Slow training | Enable mixed precision, increase batch size, try distributed training |
| Out of memory | Reduce batch size, truncate long sequences, use mixed precision |

Sources: Various training scripts and model implementations

## Conclusion

Training TTS models in Mozilla TTS offers a flexible framework with support for multiple architectures, from traditional autoregressive models like Tacotron to efficient non-autoregressive models like GlowTTS and Speedy Speech. The modular design allows for customizing various components of the training process while providing sensible defaults.

By following the guidelines in this document and experimenting with different configurations, you can train high-quality TTS models for your specific use case. Remember to carefully prepare your data (see [Data Preparation](#5.1)) and consider training a vocoder (see [Training Vocoder Models](#5.3)) for the best end-to-end speech synthesis quality.

---

# Page: Training Vocoder Models

# Training Vocoder Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/bin/compute_statistics.py](TTS/bin/compute_statistics.py)
- [TTS/bin/tune_wavegrad.py](TTS/bin/tune_wavegrad.py)
- [TTS/speaker_encoder/model.py](TTS/speaker_encoder/model.py)
- [TTS/vocoder/configs/multiband_melgan_config_mozilla.json](TTS/vocoder/configs/multiband_melgan_config_mozilla.json)
- [TTS/vocoder/configs/wavegrad_libritts.json](TTS/vocoder/configs/wavegrad_libritts.json)
- [TTS/vocoder/configs/wavernn_config.json](TTS/vocoder/configs/wavernn_config.json)
- [TTS/vocoder/datasets/preprocess.py](TTS/vocoder/datasets/preprocess.py)
- [TTS/vocoder/datasets/wavegrad_dataset.py](TTS/vocoder/datasets/wavegrad_dataset.py)
- [TTS/vocoder/datasets/wavernn_dataset.py](TTS/vocoder/datasets/wavernn_dataset.py)
- [TTS/vocoder/layers/wavegrad.py](TTS/vocoder/layers/wavegrad.py)
- [TTS/vocoder/models/wavernn.py](TTS/vocoder/models/wavernn.py)
- [TTS/vocoder/utils/distribution.py](TTS/vocoder/utils/distribution.py)
- [tests/test_encoder.py](tests/test_encoder.py)
- [tests/test_wavegrad_layers.py](tests/test_wavegrad_layers.py)
- [tests/test_wavegrad_train.py](tests/test_wavegrad_train.py)

</details>



This document provides a comprehensive guide to training vocoder models in the Mozilla TTS framework. Vocoders are neural networks that convert acoustic features (typically mel spectrograms) into raw audio waveforms. Training a high-quality vocoder is essential for producing natural-sounding speech in a text-to-speech (TTS) system.

For details on training the main TTS models that produce mel spectrograms, see [Training TTS Models](#5.2).

## 1. Supported Vocoder Models

Mozilla TTS supports several vocoder architectures, each with different characteristics:

```mermaid
graph TD
    subgraph "Vocoder Models"
        WaveRNN["WaveRNN"]
        WaveGrad["WaveGrad"]
        MelGAN["MelGAN"]
        MultiBandMelGAN["MultiBand-MelGAN"]
        ParallelWaveGAN["Parallel WaveGAN"]
    end

    subgraph "Characteristics"
        WaveRNN --- RNNBased["Autoregressive RNN-based<br>High quality but slow inference"]
        WaveGrad --- GradBased["Diffusion-based<br>Non-autoregressive"]
        MelGAN & MultiBandMelGAN & ParallelWaveGAN --- GANBased["GAN-based<br>Fast inference"]
    end

    subgraph "Input Features"
        MelSpec["Mel Spectrogram"]
    end

    MelSpec --> WaveRNN & WaveGrad & MelGAN & MultiBandMelGAN & ParallelWaveGAN
```

Sources: [TTS/vocoder/models/wavernn.py](), [TTS/vocoder/configs/wavegrad_libritts.json](), [TTS/vocoder/configs/multiband_melgan_config_mozilla.json]()

## 2. Data Preparation

### 2.1 Dataset Requirements

For training vocoder models, you need:

1. High-quality audio files (WAV format)
2. Matching mel spectrograms (or they can be generated during training)

The audio quality, sampling rate, and processing must match what you intend to use in production.

### 2.2 Audio Processing Configuration

Audio processing parameters must be consistent between TTS model and vocoder:

```json
{
    "audio": {
        "sample_rate": 24000,
        "hop_length": 256,
        "win_length": 1024,
        "fft_size": 1024,
        "num_mels": 80,
        "mel_fmin": 40.0,
        "mel_fmax": 8000.0
    }
}
```

These parameters control how audio is converted to and from mel spectrograms.

Sources: [TTS/vocoder/configs/wavernn_config.json:6-31](), [TTS/vocoder/configs/wavegrad_libritts.json:5-34]()

### 2.3 Creating Training Datasets

Mozilla TTS provides dataset classes for different vocoder models:

```mermaid
classDiagram
    class WaveRNNDataset {
        +__init__(ap, items, seq_len, hop_len, pad, mode, mulaw)
        +__getitem__(index)
        +load_item(index)
        +collate(batch)
    }
    
    class WaveGradDataset {
        +__init__(ap, items, seq_len, hop_len, pad_short, conv_pad)
        +__getitem__(idx)
        +load_item(idx)
        +collate_full_clips(batch)
    }
    
    class AudioProcessor {
        +melspectrogram(audio)
        +load_wav(path)
        +mulaw_encode()
        +quantize()
    }
    
    WaveRNNDataset --> AudioProcessor: uses
    WaveGradDataset --> AudioProcessor: uses
```

The dataset classes handle loading audio files, computing features, and preparing batches for training.

Sources: [TTS/vocoder/datasets/wavernn_dataset.py](), [TTS/vocoder/datasets/wavegrad_dataset.py]()

### 2.4 Feature Statistics for Normalization

For better model performance, you can compute audio statistics that will be used for feature normalization:

```bash
python TTS/bin/compute_statistics.py \
    --config_path config.json \
    --out_path scale_stats.npy
```

This creates a statistics file used for mean-variance normalization of mel spectrograms.

Sources: [TTS/bin/compute_statistics.py]()

## 3. Training WaveRNN Models

### 3.1 WaveRNN Architecture

WaveRNN is an autoregressive vocoder that generates audio samples one by one:

```mermaid
graph TD
    subgraph "WaveRNN Model Components"
        Input["Input Waveform + Mel Spectrogram"]
        Upsample["Upsample Network<br>(Scales mel-spec to audio resolution)"]
        RNN1["RNN Layer 1"]
        RNN2["RNN Layer 2"]
        FC["Fully Connected Layers"]
        Output["Quantized/Gaussian Audio Output"]
    end
    
    Input --> Upsample
    Upsample --> |"Upsampled Mel + Aux Features"| RNN1
    RNN1 --> RNN2
    RNN2 --> FC
    FC --> Output
```

Sources: [TTS/vocoder/models/wavernn.py:150-262]()

### 3.2 WaveRNN Configuration

Key configuration parameters for WaveRNN training:

| Parameter | Description |
|-----------|-------------|
| `mode` | Output distribution type: `"mold"`, `"gauss"`, or bit depth as integer |
| `mulaw` | Whether to use μ-law encoding for quantized audio |
| `seq_len` | Audio segment length used for training (samples) |
| `hop_length` | Hop length for mel spectrogram computation |
| `batch_size` | Batch size for training |
| `wavernn_model_params` | Model architecture parameters |

The `wavernn_model_params` section includes:

```json
{
    "rnn_dims": 512,
    "fc_dims": 512,
    "compute_dims": 128,
    "res_out_dims": 128,
    "num_res_blocks": 10,
    "use_aux_net": true,
    "use_upsample_net": true,
    "upsample_factors": [4, 8, 8]
}
```

Sources: [TTS/vocoder/configs/wavernn_config.json:44-57](), [TTS/vocoder/models/wavernn.py:150-171]()

## 4. Training WaveGrad Models

### 4.1 WaveGrad Architecture

WaveGrad is a non-autoregressive diffusion-based vocoder that iteratively refines noise into speech:

```mermaid
graph TD
    subgraph "WaveGrad Components"
        Input["Input Noise + Mel Spectrogram"]
        UBlocks["Upsampling Blocks<br>(Refine noise with mel conditioning)"]
        DBlocks["Downsampling Blocks<br>(Feature extraction)"]
        NoiseSchedule["Noise Schedule<br>(Controls diffusion process)"]
        Output["Refined Waveform"]
    end
    
    Input --> DBlocks
    DBlocks --> UBlocks
    NoiseSchedule --> UBlocks
    UBlocks --> Output
    
    subgraph "Layer Components"
        FiLM["FiLM Layer<br>(Feature-wise Linear Modulation)"]
        PositionalEncoding["Positional Encoding<br>(Noise level conditioning)"]
    end
```

Sources: [TTS/vocoder/layers/wavegrad.py]()

### 4.2 WaveGrad Configuration

Key configuration parameters for WaveGrad:

| Parameter | Description |
|-----------|-------------|
| `model_params` | Neural network architecture parameters |
| `train_noise_schedule` | Parameters for noise schedule during training |
| `test_noise_schedule` | Parameters for noise schedule during inference |
| `seq_len` | Audio segment length for training |
| `hop_length` | Hop length for mel spectrogram |

Example noise schedule configuration:

```json
{
    "train_noise_schedule": {
        "min_val": 1e-6,
        "max_val": 1e-2,
        "num_steps": 1000
    },
    "test_noise_schedule": {
        "min_val": 1e-6,
        "max_val": 1e-2,
        "num_steps": 50
    }
}
```

Sources: [TTS/vocoder/configs/wavegrad_libritts.json:47-86]()

### 4.3 Tuning WaveGrad Noise Schedule

WaveGrad requires a carefully tuned noise schedule for optimal performance. Mozilla TTS provides a script for finding optimal noise schedules:

```bash
python TTS/bin/tune_wavegrad.py \
    --model_path checkpoints/wavegrad/best_model.pth \
    --config_path config.json \
    --data_path train_data/ \
    --output_path best_schedule.npy \
    --num_iter 50 \
    --use_cuda true
```

This script tests different noise schedules and selects the one that produces the best quality with the specified number of inference iterations.

Sources: [TTS/bin/tune_wavegrad.py]()

## 5. Training Process

### 5.1 Training Workflow

The general workflow for training a vocoder model:

```mermaid
flowchart TD
    A["1. Prepare Dataset"] --> B["2. Configure Model & Training Parameters"]
    B --> C["3. Initialize Model & Optimizers"]
    C --> D["4. Training Loop"]
    D --> E["5. Evaluate & Save Checkpoints"]
    E -->|"Repeat until convergence"| D
    E --> F["6. Fine-tune Inference Parameters"]
    
    subgraph "Training Loop Details"
        D1["Load Batch<br>(Audio + Mel)"]
        D2["Forward Pass"]
        D3["Calculate Loss"]
        D4["Backpropagation"]
        D5["Update Model Parameters"]
        
        D1 --> D2 --> D3 --> D4 --> D5
    end
```

### 5.2 Loss Functions

Different vocoder models use different loss functions:

1. **WaveRNN**:
   - Gaussian loss for continuous output
   - Discretized mixture of logistics loss for quantized output
   - Cross-entropy loss for categorical output

2. **WaveGrad**:
   - Signal reconstruction loss (L1/L2)

3. **GAN-based models**:
   - Adversarial loss
   - Feature matching loss
   - Multi-resolution STFT loss

Sources: [TTS/vocoder/utils/distribution.py](), [TTS/vocoder/configs/multiband_melgan_config_mozilla.json:47-58]()

### 5.3 Optimizer Configuration

Examples of optimizer configurations:

```json
{
    "grad_clip": 4,
    "lr_scheduler": "MultiStepLR",
    "lr_scheduler_params": {
        "gamma": 0.5,
        "milestones": [200000, 400000, 600000]
    },
    "lr": 1e-4
}
```

Training typically uses Adam optimizer with a learning rate scheduler to gradually reduce the learning rate.

Sources: [TTS/vocoder/configs/wavernn_config.json:76-82](), [TTS/vocoder/configs/wavegrad_libritts.json:92-99]()

## 6. Best Practices

### 6.1 Model Selection Guidelines

Choose your vocoder model based on these factors:

| Model | Advantages | Disadvantages |
|-------|------------|--------------|
| WaveRNN | High quality | Slow inference, sequential generation |
| WaveGrad | High quality, non-autoregressive | Multiple inference iterations |
| GAN-based | Fast inference, parallel generation | Can be less stable during training |

### 6.2 Hardware Requirements

Vocoder training is computationally intensive:

- **Memory requirements**:
  - WaveRNN: Moderate (8-16GB GPU memory)
  - WaveGrad: High (16GB+ GPU memory)
  - GAN-based: High (16GB+ GPU memory)

- **Training time**:
  - WaveRNN: 1-2 weeks on a single GPU
  - WaveGrad: 3-7 days on a single GPU
  - GAN-based: 3-5 days on a single GPU

### 6.3 Common Issues and Solutions

1. **Checkerboard artifacts**:
   - Adjust upsampling parameters
   - Use proper anti-aliasing in upsampling layers

2. **Audio quality issues**:
   - Ensure audio preprocessing matches between training and inference
   - Verify mel spectrogram parameters are consistent with the TTS model

3. **Training instability**:
   - Reduce learning rate
   - Implement gradient clipping
   - For GAN models, balance generator and discriminator training

## 7. Evaluation

Evaluation of vocoder models involves:

1. **Objective metrics**:
   - Mel-cepstral distortion (MCD)
   - Signal-to-noise ratio (SNR)
   - STFT-based reconstruction error

2. **Subjective evaluation**:
   - Mean Opinion Score (MOS) tests
   - AB preference tests comparing synthetic audio with ground truth

Regularly generate samples during training to monitor progress by ear.

## 8. Inference Optimization

After training, optimize your model for inference:

1. **For WaveRNN**:
   - Implement faster inference techniques like batched inference
   - Tune overlap and target parameters for quality/speed tradeoff

2. **For WaveGrad**:
   - Optimize noise schedule for fewer inference steps 
   - Balance quality and generation speed

3. **For all models**:
   - Consider quantization for model deployment
   - Export to optimized formats (ONNX, TorchScript, etc.)

Sources: [TTS/vocoder/models/wavernn.py:263-372]()

---

# Page: Training Speaker Encoder

# Training Speaker Encoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/bin/train_encoder.py](TTS/bin/train_encoder.py)
- [TTS/speaker_encoder/config.json](TTS/speaker_encoder/config.json)
- [TTS/speaker_encoder/dataset.py](TTS/speaker_encoder/dataset.py)
- [TTS/tts/datasets/preprocess.py](TTS/tts/datasets/preprocess.py)
- [TTS/vocoder/configs/multiband_melgan_config.json](TTS/vocoder/configs/multiband_melgan_config.json)

</details>



This document provides a detailed guide on training the Speaker Encoder model in Mozilla TTS. The Speaker Encoder is responsible for transforming speech audio into fixed-length speaker embeddings that capture unique voice characteristics. These embeddings enable multi-speaker synthesis capabilities in TTS models.

For information about using a trained Speaker Encoder in synthesis, see [Speaker Encoder](#3.3).

## Overview of Speaker Encoder

The Speaker Encoder is a neural network that processes mel spectrograms of speech audio to produce fixed-dimensional speaker embeddings. These embeddings represent the unique characteristics of a speaker's voice in a compact vector form. When integrated with TTS models, these embeddings allow the model to generate speech in different voices by conditioning the synthesis on a specific speaker embedding.

```mermaid
flowchart LR
    subgraph "Speaker Encoder Training"
        Input["Audio from Speaker"] --> MelSpec["Mel Spectrogram"]
        MelSpec --> SpeakerEncoder["SpeakerEncoder Model"]
        SpeakerEncoder --> Embedding["Speaker Embedding"]
        
        OtherSpeakers["Audio from Other Speakers"] --> OtherEmbeddings["Other Speaker Embeddings"]
        
        Embedding & OtherEmbeddings --> LossFunction["Loss Function\n(GE2E or AngleProto)"]
        LossFunction --> Backprop["Backpropagation"]
        Backprop --> SpeakerEncoder
    end

    subgraph "Usage in TTS"
        ReferenceAudio["Reference Audio"] --> TrainedEncoder["Trained Speaker Encoder"]
        TrainedEncoder --> SpeakerVector["Speaker Vector"]
        InputText["Input Text"] --> TTSModel["TTS Model"]
        SpeakerVector --> TTSModel
        TTSModel --> VoiceOutput["Voice Output in Target Speaker's Voice"]
    end
```

Sources: [TTS/bin/train_encoder.py:1-275]()

## Model Architecture

The Speaker Encoder is built with an LSTM-based architecture designed to extract distinctive vocal characteristics from speech.

```mermaid
flowchart TD
    subgraph "SpeakerEncoder"
        Input["Input Mel Spectrogram\n(input_dim=40)"] --> LSTM1["LSTM Layer 1\n(lstm_dim=768)"]
        LSTM1 --> LSTM2["LSTM Layer 2\n(lstm_dim=768)"]
        LSTM2 --> LSTM3["LSTM Layer 3\n(lstm_dim=768)"]
        LSTM3 --> LastOutput["Last Timestep Output"]
        LastOutput --> Linear["Linear Projection\n(proj_dim=256)"]
        Linear --> L2Norm["L2 Normalization"]
        L2Norm --> Output["Speaker Embedding\n(256-dimensional)"]
    end
```

The model consists of:
- A stack of LSTM layers processing mel spectrograms
- A linear projection layer to reduce dimensionality
- L2 normalization to ensure the embeddings lie on a unit hypersphere

The architecture parameters (specified in the config file) include:
- `input_dim`: Dimension of the input mel spectrograms (typically 40)
- `proj_dim`: Dimension of the final speaker embedding (typically 256)
- `lstm_dim`: Dimension of the LSTM hidden states (typically 768)
- `num_lstm_layers`: Number of LSTM layers (typically 3)

Sources: [TTS/bin/train_encoder.py:146-149](), [TTS/speaker_encoder/config.json:46-51]()

## Required Datasets

The Speaker Encoder requires a large and diverse set of speakers for effective training. The model learns by contrasting different speakers, so having many speakers with multiple utterances per speaker is essential.

Typical datasets used for training include:

| Dataset | Description | Purpose in Training |
|---------|-------------|---------------------|
| VoxCeleb1 | ~1,000+ speakers, ~150,000 utterances | Provides large speaker variety |
| VoxCeleb2 | ~6,000+ speakers, ~1,000,000 utterances | Provides massive speaker diversity |
| LibriTTS | Clean audiobook recordings | Provides high-quality speech samples |
| VCTK | ~100+ speakers with different accents | Adds accent diversity |
| Common Voice | Crowdsourced multi-speaker dataset | Increases speaker diversity |

The configuration file specifies which datasets to use through the `datasets` parameter, with each dataset having:
- `name`: Dataset identifier for preprocessing
- `path`: File path to dataset location
- `meta_file_train`: Path to training metadata (if applicable)
- `meta_file_val`: Path to validation metadata (if applicable)

Sources: [TTS/speaker_encoder/config.json:58-102](), [TTS/tts/datasets/preprocess.py:1-341]()

## Data Processing Pipeline

The Speaker Encoder training utilizes a specialized dataset class that processes audio samples and organizes them by speaker.

```mermaid
flowchart TD
    MetaData["Load Metadata\nload_meta_data()"] --> SpeakerMapping["Map Speakers to Utterances\n__parse_items()"]
    SpeakerMapping --> TrainingLoop["Training Loop\ntrain()"]
    
    subgraph "Batch Construction"
        SpeakerSampling["Sample Speakers\n__sample_speaker()"] --> UtteranceSampling["Sample Utterances\n__sample_speaker_utterances()"]
        UtteranceSampling --> AudioProcessing["Process Audio\nload_wav()"]
        AudioProcessing --> MelExtraction["Extract Mel Spectrograms\nap.melspectrogram()"]
        MelExtraction --> BatchFormation["Form Training Batch\ncollate_fn()"]
    end
    
    TrainingLoop --> SpeakerSampling
    BatchFormation --> ForwardPass["Forward Pass through Model"]
```

Key components of the data pipeline:
1. **Metadata Loading**: Reads metadata from various dataset formats
2. **Speaker Organization**: Maps speakers to their utterances
3. **Batch Construction**:
   - Samples N speakers for each batch
   - For each speaker, samples M utterances
   - Extracts mel spectrograms from sampled utterances
   - Forms batches with shape [N×M, mel_length, input_dim]

The dataset also implements:
- In-memory storage to optimize loading performance
- Random segment selection from longer utterances
- Optional additive noise for robustness

Sources: [TTS/speaker_encoder/dataset.py:1-169](), [TTS/bin/train_encoder.py:37-57]()

## Loss Functions

The Speaker Encoder can be trained with two different loss functions, each designed to create discriminative speaker embeddings:

### Generalized End-to-End Loss (GE2E)

GE2E optimizes embeddings such that:
- Embeddings from the same speaker cluster together
- Embeddings from different speakers remain distinct
- It uses a similarity matrix between all utterances in a batch

### Angular Prototypical Loss

A more recent approach that:
- Measures angular distance between embeddings
- Creates speaker prototypes by averaging embeddings
- Pushes embeddings closer to their speaker prototype and away from others
- Often achieves better performance than GE2E

The loss function is specified in the configuration file with the `loss` parameter:
```
"loss": "angleproto"  // Options: "ge2e" or "angleproto"
```

Sources: [TTS/bin/train_encoder.py:152-157](), [TTS/speaker_encoder/config.json:30]()

## Training Configuration

The training configuration is specified in a JSON file with parameters for:

| Category | Parameters | Description |
|----------|------------|-------------|
| Audio Processing | `num_mels`, `fft_size`, etc. | Mel spectrogram extraction parameters |
| Model Architecture | `input_dim`, `proj_dim`, etc. | Speaker encoder model structure |
| Training | `epochs`, `lr`, `num_speakers_in_batch`, etc. | Training hyperparameters |
| Data | `datasets` | Dataset specifications for training |
| Storage | `storage_size`, `sample_from_storage_p` | In-memory storage parameters |

Key hyperparameters that significantly impact training:
- `num_speakers_in_batch`: Number of speakers per batch (typically 64-128)
- `num_utters_per_speaker`: Number of utterances per speaker (typically 5-10)
- `lr`: Learning rate (typically 0.0001)
- `grad_clip`: Gradient clipping threshold to prevent exploding gradients

Sources: [TTS/speaker_encoder/config.json:1-103]()

## Training Process

The training process runs for multiple epochs, with each epoch processing randomly sampled batches of speakers and their utterances.

```mermaid
flowchart TD
    ConfigLoad["Load Configuration\nload_config()"] --> ModelInit["Initialize Model\nSpeakerEncoder()"]
    ModelInit --> OptimizerInit["Initialize Optimizer\nRAdam()"]
    OptimizerInit --> LossInit["Initialize Loss\nGE2ELoss() or AngleProtoLoss()"]
    LossInit --> DataLoad["Load Dataset Metadata\nload_meta_data()"]
    DataLoad --> TrainingLoop["Enter Training Loop\ntrain()"]
    
    subgraph "Training Loop"
        DataLoader["Setup Data Loader\nsetup_loader()"] --> ForwardPass["Forward Pass\nmodel(inputs)"]
        ForwardPass --> LossCalc["Calculate Loss\ncriterion()"]
        LossCalc --> Backward["Backward Pass\nloss.backward()"]
        Backward --> GradCheck["Check Gradients\ncheck_update()"]
        GradCheck --> OptimizerStep["Optimizer Step\noptimizer.step()"]
        OptimizerStep --> LogStats["Log Statistics\ntb_logger.tb_train_epoch_stats()"]
        LogStats --> PlotUMAP["Plot Embeddings\nplot_embeddings()"]
        PlotUMAP --> SaveModel["Save Best Model\nsave_best_model()"]
    end
```

The training script performs several key steps:
1. **Model Setup**:
   - Initializes the SpeakerEncoder model
   - Sets up optimizer (RAdam) and loss function
   - Loads pre-trained model if restoration is requested
   
2. **Training Loop**:
   - Samples batches of speakers and utterances
   - Performs forward and backward passes
   - Updates model weights
   - Tracks loss and gradient statistics
   - Periodically visualizes embeddings with UMAP
   - Saves checkpoints of the best model

3. **Visualization and Monitoring**:
   - Loss values are logged to TensorBoard
   - UMAP visualizations of embeddings show cluster formation
   - Model checkpoints are saved based on best average loss

Sources: [TTS/bin/train_encoder.py:60-137](), [TTS/bin/train_encoder.py:140-201]()

## Running the Training

To train a Speaker Encoder, use the `train_encoder.py` script with a configuration file:

```bash
python TTS/bin/train_encoder.py --config_path TTS/speaker_encoder/config.json
```

Optional parameters include:
- `--restore_path`: Path to a pre-trained model for fine-tuning
- `--data_path`: Override data path from config file
- `--output_path`: Directory to save training outputs
- `--output_folder`: Specific folder name for training outputs

The script will:
1. Create an experiment folder for outputs
2. Save a copy of the configuration
3. Initialize TensorBoard logging
4. Begin training the model
5. Save checkpoints at regular intervals

Sources: [TTS/bin/train_encoder.py:204-274]()

## Monitoring and Evaluation

During training, you can monitor progress through:

1. **Console Output**: Shows step-wise progress with:
   - Current loss
   - Average loss
   - Gradient norm
   - Step time
   - Learning rate

2. **TensorBoard**: Visualizes:
   - Loss curves
   - Learning rate schedule
   - UMAP plots of embeddings
   - Gradient norms

The embedding visualization is particularly useful for evaluating model performance. In a well-trained model, you should see clear clusters forming for different speakers, indicating that the model has learned to differentiate between speakers effectively.

Sources: [TTS/bin/train_encoder.py:107-130]()

## Common Issues and Troubleshooting

When training a Speaker Encoder, you might encounter these common issues:

| Issue | Potential Solution |
|-------|-------------------|
| Slow convergence | Increase learning rate or adjust batch composition |
| Overfitting | Add more speakers or use additive noise |
| Out-of-memory errors | Reduce batch size or number of utterances per speaker |
| Poor embedding separation | Try Angular Prototypical loss instead of GE2E |
| Mode collapse | Check dataset diversity and increase number of speakers |

The key metrics to monitor for a healthy training process:
- Decreasing loss over time
- Clear separation of speakers in UMAP visualizations
- Consistent gradient norms without large spikes

Sources: [TTS/bin/train_encoder.py:60-137]()

## Conclusion

Training a Speaker Encoder is a critical step toward enabling multi-speaker TTS synthesis. The trained model can be used to extract speaker embeddings from reference audio, which can then condition TTS models to generate speech in the voice of the reference speaker.

The quality of the Speaker Encoder directly impacts the voice similarity in multi-speaker synthesis, making proper training with diverse datasets essential for effective results.

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [requirements_tests.txt](requirements_tests.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [tests/inputs/server_config.json](tests/inputs/server_config.json)
- [tests/test_server_package.sh](tests/test_server_package.sh)

</details>



This page provides an overview of deploying Mozilla TTS models in various environments. It covers the different deployment options, model management, and practical deployment configurations. For specific details about packaging TTS as a Python package or standalone application, see [Packaging and Distribution](#6.1). For detailed guidelines on deploying the TTS server in production environments, see [Server Deployment](#6.2).

## Deployment Options

Mozilla TTS offers three primary deployment interfaces that cater to different use cases:

```mermaid
graph TD
    subgraph "Deployment Interfaces"
        CLI["Command Line Interface<br>(tts)"] --> Synth["Synthesizer"]
        API["Python API"] --> Synth
        Server["Web Server<br>(tts-server)"] --> Synth
    end
    
    subgraph "Core Components"
        Synth --> ModelM["ModelManager"]
        ModelM --> Models["Models"]
        Synth --> Text["Text Processing"]
        Synth --> TTSModel["TTS Model"]
        Synth --> VocoderModel["Vocoder Model"]
    end
    
    Text --> TTSModel
    TTSModel --> |"Mel Spectrogram"| VocoderModel
    VocoderModel --> |"Audio"| Output["Audio Output"]
```

**Diagram: Mozilla TTS Deployment Interfaces and Core Components**

Sources: [setup.py:126-129]()

### Command Line Interface (CLI)

The CLI provides a straightforward way to synthesize speech from the command line. It's suitable for batch processing, offline applications, and integration with shell scripts.

### Web Server

The TTS server exposes a REST API that allows remote applications to request speech synthesis. This is ideal for networked applications, services requiring TTS capabilities, and scenarios where multiple clients need access to TTS functionality.

### Python API

The Python API allows direct integration of TTS capabilities into Python applications. This option offers the most flexibility and control over the synthesis process.

## Model Management

Mozilla TTS implements a model management system that handles loading, caching, and accessing TTS and vocoder models.

```mermaid
graph TD
    subgraph "Model Management"
        ModelManager["ModelManager"] --> LoadModel["Load Models"]
        LoadModel --> LocalM["Local Model"]
        LoadModel --> EmbeddedM["Embedded Model"]
        LoadModel --> RemoteM["Remote/Downloadable Model"]
    end
    
    subgraph "Model Types"
        TTS["TTS Models"] --> Tacotron["Tacotron"]
        TTS --> Tacotron2["Tacotron2"]
        TTS --> GlowTTS["Glow-TTS"]
        TTS --> SpeedySpeech["SpeedySpeech"]
        
        Vocoder["Vocoder Models"] --> WaveRNN["WaveRNN"]
        Vocoder --> MelGAN["MelGAN"] 
        Vocoder --> PWGAN["ParallelWaveGAN"]
        Vocoder --> WaveGrad["WaveGrad"]
    end
    
    ModelManager --> TTS
    ModelManager --> Vocoder
```

**Diagram: Model Management System**

Sources: [setup.py:73-82]()

### Local Models

Local models are pre-trained models stored on the local filesystem. They consist of:
- Model checkpoint file (`.pth.tar`)
- Model configuration file (`.json`)
- Optional speaker mapping file for multi-speaker models

### Embedded Models

Mozilla TTS supports embedding models directly into wheel packages, allowing for simplified distribution of applications with bundled models. This is achieved through special parameters in the `setup.py` build process.

### Remote/Downloadable Models

The system can automatically download pre-trained models from remote repositories when needed.

## Command-line Deployment

The command-line interface is installed as the `tts` command when the package is installed.

### Installation

```bash
pip install TTS
```

### Basic Usage

```bash
tts --text "Hello world" --out_path output.wav
```

Sources: [setup.py:127]()

## Server Deployment

The TTS server provides a REST API for speech synthesis through HTTP requests.

### Installation

```bash
pip install TTS
```

### Configuration

The server uses a JSON configuration file that specifies:
- Model paths
- Server port
- Hardware acceleration settings

Example configuration:

```json
{
    "tts_checkpoint": "path/to/tts/model.pth.tar",
    "tts_config": "path/to/tts/config.json",
    "vocoder_checkpoint": "path/to/vocoder/model.pth.tar",
    "vocoder_config": "path/to/vocoder/config.json",
    "port": 5002,
    "use_cuda": false
}
```

### Running the Server

```bash
tts-server --config_path server_config.json
```

Or using Python:

```bash
python -m TTS.server.server
```

The latter automatically uses embedded models if available.

### Server Request Flow

```mermaid
sequenceDiagram
    participant Client
    participant Server as "TTS Server"
    participant Synthesizer as "Synthesizer"
    participant TTS as "TTS Model"
    participant Vocoder as "Vocoder Model"
    
    Client->>Server: HTTP Request to /api/tts
    Note over Client,Server: Parameters: text, speaker_id, etc.
    
    Server->>Synthesizer: synthesize(text, speaker_id)
    Synthesizer->>TTS: forward(text, speaker_id)
    TTS-->>Synthesizer: mel_spectrogram
    
    Synthesizer->>Vocoder: forward(mel_spectrogram)
    Vocoder-->>Synthesizer: audio_waveform
    
    Synthesizer-->>Server: audio_data
    Server-->>Client: HTTP Response with audio file
```

**Diagram: Server Request Processing Flow**

Sources: [tests/inputs/server_config.json:1-14](), [setup.py:128]()

## Python API Deployment

### Installation

```bash
pip install TTS
```

### Basic Usage

```python
from TTS.utils.synthesizer import Synthesizer

synthesizer = Synthesizer(
    tts_checkpoint="path/to/tts/model.pth.tar",
    tts_config_path="path/to/tts/config.json",
    vocoder_checkpoint="path/to/vocoder/model.pth.tar",
    vocoder_config="path/to/vocoder/config.json"
)

wavs = synthesizer.tts("Hello world")
```

## Embedded Model Deployment

Mozilla TTS offers a unique feature to embed trained models directly in wheel packages for simplified distribution.

### Creating a Wheel with Embedded Models

```bash
python setup.py bdist_wheel --checkpoint path/to/model.pth.tar --model_config path/to/config.json
```

This creates a wheel package that includes the specified model files, which will be automatically used when running the server without explicit model configuration.

```mermaid
graph TD
    subgraph "Wheel Packaging with Embedded Models"
        Setup["setup.py"] -->|"bdist_wheel"| EmbedModel["Embed Models in Package"]
        EmbedModel --> CopyFiles["Copy model files to package directory"]
        CopyFiles --> BuildWheel["Build wheel package"]
    end
    
    subgraph "Using Embedded Models"
        Install["pip install TTS-wheel.whl"] --> Server["Run tts-server"]
        Server --> AutoDetect["Automatic model detection"]
        AutoDetect --> UseEmbedded["Use embedded models"]
    end
```

**Diagram: Embedded Model Packaging and Usage**

Sources: [setup.py:71-82](), [tests/test_server_package.sh:9-11]()

## Deployment Dependencies

Mozilla TTS requires several dependencies for deployment:

| Dependency Category | Key Packages |
|---------------------|-------------|
| Core ML Frameworks | torch, tensorflow |
| Audio Processing | librosa, scipy, soundfile, pyworld |
| Text Processing | phonemizer, unidecode, pysbd |
| Web Server | flask |
| Utilities | numpy, tqdm, matplotlib, Pillow |

For production deployment, you may need to carefully manage these dependencies, especially if targeting resource-constrained environments.

Sources: [requirements.txt:1-25](), [pyproject.toml:1-2]()

## Performance Considerations

When deploying Mozilla TTS, consider the following performance factors:

1. **Hardware Acceleration**: GPU acceleration significantly improves synthesis speed. Configure via the `use_cuda` parameter.

2. **Model Selection**: Different models offer different quality-speed tradeoffs:
   - For faster inference: SpeedySpeech + MelGAN
   - For higher quality: Tacotron 2 + WaveRNN

3. **Batch Processing**: When possible, process multiple texts in batch mode for improved throughput.

4. **Model Quantization**: Consider quantized models for reduced memory footprint and faster CPU inference.

## Compatibility

Mozilla TTS is compatible with:

- Python 3.6, 3.7, 3.8 (Python 3.9+ not officially supported)
- Linux (primary platform)
- macOS and Windows (with some limitations)

Sources: [setup.py:124](), [setup.py:130-148]()

## Docker Deployment

For containerized deployment, you can create a Docker image with Mozilla TTS and its dependencies, then expose the server port.

Basic Dockerfile example:

```dockerfile
FROM python:3.8-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt
RUN pip install TTS

EXPOSE 5002

CMD ["tts-server"]
```

This approach provides isolation and portability across different environments.

---

# Page: Packaging and Distribution

# Packaging and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [requirements_tests.txt](requirements_tests.txt)
- [setup.py](setup.py)
- [tests/inputs/example_1.wav](tests/inputs/example_1.wav)
- [tests/inputs/server_config.json](tests/inputs/server_config.json)
- [tests/test_server_package.sh](tests/test_server_package.sh)

</details>



This document explains how to package Mozilla TTS for distribution and deployment. It covers the Python package structure, building various distribution packages, embedding models, and preparing the system for deployment to end users. For information about deploying the TTS server in production environments, see [Server Deployment](#6.2).

## Package Structure

Mozilla TTS is distributed as a Python package that can be installed via pip. The package includes two main entry points:

- `tts` - Command-line interface for speech synthesis
- `tts-server` - Web server API for TTS services

```mermaid
graph TD
    subgraph "Mozilla TTS Package Structure"
        Root["TTS Package"]
        Bin["TTS.bin<br>(CLI tools)"]
        Server["TTS.server<br>(Web Server)"]
        Models["TTS.tts/TTS.vocoder<br>(Model Implementations)"]
        Utils["TTS.utils<br>(Utilities)"]

        Root --> Bin
        Root --> Server
        Root --> Models
        Root --> Utils

        Bin --> CLI["tts command<br>(synthesize.py)"]
        Server --> ServerAPI["tts-server command<br>(server.py)"]
    end
```

Sources: [setup.py:125-129]()

## Installation Requirements

Mozilla TTS requires Python 3.6-3.8 and depends on several libraries for its operation.

### Core Dependencies

The key dependencies include:

| Category | Key Dependencies |
|----------|------------------|
| Deep Learning | torch, tensorflow |
| Audio Processing | librosa, pyworld, soundfile |
| Text Processing | phonemizer, unidecode, pysbd |
| Visualization | matplotlib, tensorboardX, bokeh |
| Web Server | flask |
| Build Requirements | cython, numpy |

For a complete list of dependencies, refer to the requirements.txt file.

Sources: [requirements.txt:1-25](), [setup.py:124]()

## Installation Methods

### Standard Installation from PyPI

```bash
pip install TTS
```

### Installation from Source

```bash
git clone https://github.com/mozilla/TTS
cd TTS
pip install -e .
```

### Installation for Development

```bash
git clone https://github.com/mozilla/TTS
cd TTS
pip install -e ".[dev]"  # Installs development dependencies
```

Sources: [setup.py:89-91](), [setup.py:123]()

## Building Distribution Packages

### Building Python Wheels

Mozilla TTS can be packaged as a Python wheel for distribution. The build process compiles necessary Cython extensions and packages all required files.

```mermaid
graph TD
    subgraph "Wheel Building Process"
        Setup["setup.py"]
        Cython["Cython Files<br>.pyx"]
        Package["Python Package<br>TTS/*"]
        Templates["Server Templates"]
        
        Setup --> |"Compiles"| Cython
        Setup --> |"Packages"| Package
        Setup --> |"Includes"| Templates
        
        Cython --> CompiledExt["Compiled Extensions<br>.so/.pyd"]
        
        CompiledExt & Package & Templates --> Wheel["TTS-x.x.x-py3-none-any.whl"]
    end
```

To build a standard wheel package:

```bash
python setup.py bdist_wheel
```

This will create a `.whl` file in the `dist/` directory that can be installed with pip.

Sources: [setup.py:93-108](), [pyproject.toml:1-2]()

### Embedding Models in Wheels

Mozilla TTS provides a unique feature that allows embedding pre-trained models directly in the wheel file. This creates a self-contained package that includes both the code and the models, eliminating the need for separate model downloads.

```mermaid
graph TD
    subgraph "Model-Embedded Wheel Building"
        Setup["setup.py"]
        Checkpoint["TTS Model Checkpoint<br>.pth.tar"]
        Config["Model Config<br>.json"]
        
        Setup --> |"--checkpoint"| EmbedCP["Embed Checkpoint"]
        Setup --> |"--model_config"| EmbedCfg["Embed Config"]
        
        Checkpoint --> EmbedCP
        Config --> EmbedCfg
        
        EmbedCP & EmbedCfg --> ModelDir["Model Directory<br>TTS/server/model/tts/"]
        
        ModelDir --> Wheel["TTS-x.x.x-py3-none-any.whl<br>(with embedded model)"]
    end
```

To build a wheel with embedded models:

```bash
python setup.py bdist_wheel --checkpoint path/to/checkpoint.pth.tar --model_config path/to/config.json
```

The embedded model will be automatically available to the `tts-server` command when the package is installed, making deployment simpler.

Sources: [setup.py:17-28](), [setup.py:70-82](), [tests/test_server_package.sh:9-11]()

## Deployment Considerations

### Package Entry Points

When installed, Mozilla TTS provides two main command-line entry points:

1. `tts` - For text-to-speech synthesis from the command line
2. `tts-server` - For running a web server that provides TTS functionality via API

These entry points are defined in setup.py and make the tools directly available in the user's PATH after installation.

Sources: [setup.py:125-129]()

### Server Configuration

When deploying the server, especially with an embedded model, a configuration file is typically used to specify model locations and server settings.

Example server configuration:

```json
{
    "tts_checkpoint": "path/to/checkpoint.pth.tar",
    "tts_config": "path/to/config.json",
    "tts_speakers": null,
    "vocoder_config": null,
    "vocoder_checkpoint": null,
    "port": 5002,
    "use_cuda": false,
    "debug": true
}
```

For embedded models, the server automatically finds the models in the package if no explicit paths are provided.

Sources: [tests/inputs/server_config.json:1-14]()

### Testing Deployment

To verify a successful package distribution with embedded models, you can run a simple test similar to the one used in the project's test suite:

1. Install the wheel file
2. Start the server
3. Make a test request to the API endpoint

Example test request:

```bash
curl "http://localhost:5002/api/tts?text=hello%20world" -o output.wav
```

This should produce a WAV file containing the synthesized speech.

Sources: [tests/test_server_package.sh:20-27]()

## Distribution Best Practices

### Version Management

Mozilla TTS creates a version file during the build process based on the version specified in setup.py.

```python
def create_version_file():
    print('-- Building version ' + version)
    version_path = os.path.join(cwd, 'version.py')
    with open(version_path, 'w') as f:
        f.write("__version__ = '{}'\n".format(version))
```

Always update the version number in setup.py when making significant changes to ensure proper versioning.

Sources: [setup.py:30](), [setup.py:56-61]()

### Python Compatibility

Mozilla TTS is compatible with Python 3.6 to 3.8. This compatibility range is enforced in the package metadata to prevent installation on unsupported Python versions.

Sources: [setup.py:124]()

### Dependency Management

When distributing Mozilla TTS, be aware of its dependencies, especially those that may have version conflicts or installation issues:

- Numba and librosa versions can be sensitive to compatibility issues
- CUDA compatibility may be important for GPU acceleration
- Some dependencies may require system libraries on certain platforms

Consider using virtual environments or container-based deployment to isolate dependencies.

Sources: [requirements.txt:1-25](), [tests/test_server_package.sh:17-18]()

## Containerization

While not explicitly covered in the provided files, containerizing Mozilla TTS with Docker is a common distribution method for production deployment. This approach packages the TTS system with all its dependencies and optional models into a self-contained container.

A typical Dockerfile would:

1. Start from a Python base image
2. Install system dependencies
3. Copy and install the TTS wheel (potentially with embedded models)
4. Expose the server port
5. Set the entry point to the TTS server

This provides an isolated, reproducible environment for running the TTS system across different platforms.

---

# Page: Server Deployment

# Server Deployment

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
- [setup.cfg](setup.cfg)

</details>



This page provides comprehensive guidance for deploying the Mozilla TTS server in production environments. It covers deployment options, configuration, performance considerations, and maintenance of the TTS server. For details about the server API and its usage, see [Server API](#4.2).

## 1. Server Architecture Overview

Before discussing deployment, let's understand the basic architecture of the TTS server.

**Server Architecture Diagram**
```mermaid
graph TD
    Client["HTTP Client"] --> |"GET /api/tts?text=..."| Server["Flask Server (server.py)"]
    Server --> |"tts(text)"| Synthesizer["Synthesizer Class"]
    Synthesizer --> |"Uses"| TTSModel["TTS Model"]
    Synthesizer --> |"Uses"| VocoderModel["Vocoder Model (Optional)"]
    Synthesizer --> |"Returns WAV"| Server
    Server --> |"HTTP Response (audio/wav)"| Client
    
    ModelManager["ModelManager Class"] --> |"Downloads/Loads"| TTSModel
    ModelManager --> |"Downloads/Loads"| VocoderModel
```

The TTS server is built on Flask and provides a web interface and REST API for text-to-speech synthesis. The server loads the TTS and vocoder models (either from local files or downloaded from pre-trained model repositories) using the ModelManager, then uses the Synthesizer class to handle incoming text requests and return synthesized audio.

Sources: [TTS/server/server.py](), [TTS/utils/synthesizer.py]()

## 2. Deployment Options

Mozilla TTS provides several deployment options to suit different needs, from development to production environments.

**Deployment Methods Diagram**
```mermaid
graph TD
    subgraph "Development"
        Dev["python server.py"] --> DevServer["Flask Built-in Server"]
    end
    
    subgraph "Package Installation"
        Pkg["tts-server Command"] --> PkgServer["Flask Built-in Server"]
    end
    
    subgraph "Production"
        Nginx["Nginx"] --> |"Reverse Proxy"| uWSGI["uWSGI"]
        uWSGI --> |"WSGI Protocol"| ProdServer["Flask App (WSGI)"]
    end
    
    subgraph "Docker"
        Docker["Docker Container"] --> DockerServer["tts-server"]
    end
```

### 2.1. Development Server

The development server is the simplest way to run the TTS server for testing or personal use.

```bash
python TTS/server/server.py --model_name tts_models/en/ljspeech/tacotron2-DCA --vocoder_name vocoder_models/en/ljspeech/mulitband-melgan
```

For GPU acceleration:

```bash
CUDA_VISIBLE_DEVICES="0" python TTS/server/server.py --model_name tts_models/en/ljspeech/tacotron2-DCA --vocoder_name vocoder_models/en/ljspeech/mulitband-melgan --use_cuda True
```

The development server is suitable for:
- Local development and testing
- Personal use cases with limited traffic
- Quick setup for demonstrations

Sources: [TTS/server/README.md:9-26]()

### 2.2. Package Installation

Once TTS is installed as a Python package, you can use the `tts-server` command to run the server.

```bash
# Install TTS
pip install TTS

# Run the server
tts-server --model_name tts_models/en/ljspeech/tacotron2-DCA --vocoder_name vocoder_models/en/ljspeech/mulitband-melgan
```

This method is appropriate for:
- Simplified deployment in Python environments
- Integration into existing Python applications
- Slightly more robust setups than the development server

Sources: [TTS/server/README.md:28-36]()

### 2.3. Production Deployment with Nginx and uWSGI

For production environments, it's recommended to use Nginx as a reverse proxy with uWSGI to handle the Python application.

1. Install required packages:
```bash
apt-get install -y uwsgi uwsgi-plugin-python3 nginx espeak libsndfile1 python3-venv
```

2. Set up a Python virtual environment:
```bash
python3 -m venv /path/to/venv
source /path/to/venv/bin/activate
pip install -U pip setuptools wheel
pip install -U TTS
```

3. Configure Nginx:
Create a configuration file in `/etc/nginx/sites-enabled/` with appropriate proxy settings to your uWSGI server.

4. Configure uWSGI:
Create a `uwsgi.ini` file with the appropriate settings:
```ini
[uwsgi]
module = TTS.server.server:app
processes = 4  # Number of worker processes
threads = 2    # Threads per process
socket = 127.0.0.1:5002  # Internal socket for Nginx
```

5. Start services:
```bash
service nginx restart
uwsgi --ini uwsgi.ini
```

This production setup provides:
- Better performance and stability for production loads
- Proper resource management and scaling
- Security improvements through the proxy layer

Sources: [TTS/server/README.md:38-54]()

### 2.4. Docker Deployment

While not directly documented in the provided files, Docker deployment is another viable option for containerizing the TTS server. A Docker image is available from a community repository:

```bash
docker pull synesthesiam/mozillatts
docker run -it -p 5002:5002 synesthesiam/mozillatts
```

Docker deployment offers:
- Consistent environment across different platforms
- Isolation from the host system
- Easy scaling and management in container orchestration systems

Sources: [README.md:42]()

## 3. Server Configuration

The TTS server can be configured through command-line arguments, environment variables, or configuration files.

### 3.1. Command-line Arguments

The server supports several command-line arguments to customize its behavior:

| Argument | Description |
|----------|-------------|
| `--list_models` | List available pre-trained TTS and vocoder models |
| `--model_name` | Name of the pre-trained TTS model to use |
| `--vocoder_name` | Name of the pre-trained vocoder model to use |
| `--tts_checkpoint` | Path to custom TTS checkpoint file |
| `--tts_config` | Path to custom TTS config file |
| `--tts_speakers` | Path to JSON file with speaker IDs |
| `--vocoder_checkpoint` | Path to vocoder checkpoint file |
| `--vocoder_config` | Path to vocoder config file |
| `--port` | Port to listen on (default: 5002) |
| `--use_cuda` | Enable CUDA acceleration |
| `--debug` | Enable Flask debug mode |
| `--show_details` | Generate model detail page |

Example:
```bash
tts-server --model_name tts_models/en/ljspeech/tacotron2-DCA --vocoder_name vocoder_models/en/ljspeech/mulitband-melgan --port 8080 --use_cuda True
```

Sources: [TTS/server/server.py:14-31]()

### 3.2. Configuration File

Alternatively, you can use a JSON configuration file (example: `conf.json`):

```json
{
    "tts_path": "/path/to/models/tts/",
    "tts_file": "best_model.pth.tar",
    "tts_config": "config.json",
    "tts_speakers": null,
    "vocoder_config": null,
    "vocoder_file": null,
    "port": 5002,
    "use_cuda": true,
    "debug": true
}
```

Sources: [TTS/server/conf.json]()

### 3.3. Model Management

The TTS server uses the ModelManager class to manage model loading and downloading. Pre-trained models are defined in `.models.json` and can be listed with `--list_models`.

**Request Processing Flow**
```mermaid
sequenceDiagram
    participant Client
    participant Server as "Flask Server"
    participant ModelMgr as "ModelManager"
    participant Synth as "Synthesizer"
    participant TTS as "TTS Model"
    participant Voc as "Vocoder Model"
    
    Note over Client,Server: Server Startup
    Server->>ModelMgr: Create ModelManager
    alt Using Model Names
        Server->>ModelMgr: download_model(model_name)
        ModelMgr-->>Server: model_path, config_path
    else Using Custom Models
        Server->>Server: Use provided paths
    end
    Server->>Synth: Create Synthesizer(model_path, config_path, vocoder_path, vocoder_config)
    
    Note over Client,Server: Request Processing
    Client->>Server: GET /api/tts?text=Hello
    Server->>Synth: synthesizer.tts(text)
    Synth->>TTS: Process Text to Mel
    TTS-->>Synth: Mel Spectrogram
    Synth->>Voc: Convert Mel to Audio
    Voc-->>Synth: Audio Waveform
    Synth-->>Server: WAV Audio
    Server-->>Client: HTTP Response with Audio
```

Models can be:
1. Downloaded automatically using model names
2. Loaded from local files via paths
3. Embedded in the package during distribution

Sources: [TTS/server/server.py:49-77](), [TTS/.models.json]()

## 4. Performance Optimization

For production deployments, consider these performance optimization strategies:

### 4.1. Hardware Acceleration

Enable GPU acceleration when possible:
```bash
tts-server --use_cuda True
```

In production environments with Nvidia GPUs, ensure CUDA libraries are properly installed and configured.

### 4.2. Worker Process Management

When using uWSGI, configure an appropriate number of worker processes based on your server's capabilities:

```ini
[uwsgi]
processes = 4  # Adjust based on CPU cores
threads = 2    # Threads per process
```

Balancing the number of processes is crucial - too few won't utilize available resources, while too many may cause memory issues due to the size of loaded models.

### 4.3. Model Loading Optimization

Each worker process loads its own copy of the model, which can be memory-intensive. Consider:

1. Using lighter models for high-traffic deployments
2. Implementing a caching strategy for frequently used utterances
3. For multi-server deployments, consider specialized servers for different models

Sources: [TTS/server/README.md:53-54]()

## 5. Monitoring and Maintenance

### 5.1. Logging

The TTS server outputs logs to standard output. In production environments, configure your web server and uWSGI to capture and rotate these logs.

### 5.2. Health Checks

Implement health check endpoints to monitor server status. While not provided by default, you can extend the Flask application with a simple health check:

```python
@app.route('/health')
def health():
    return {'status': 'ok'}
```

### 5.3. Model Updates

To update models in a running server:

1. Stop the server
2. Replace model files or update model name parameters
3. Restart the server

For zero-downtime updates in production, implement a blue-green deployment strategy with a load balancer.

## 6. Security Considerations

### 6.1. Network Security

1. Restrict server access using firewall rules
2. Use HTTPS via Nginx for all production deployments
3. Consider rate limiting to prevent abuse

### 6.2. API Access Control

The default server does not include authentication. For public-facing deployments, you should add authentication:

1. Implement API keys or tokens using Flask middleware
2. Use OAuth or another authentication system for user-specific access
3. Consider using an API gateway for more complex security requirements

### 6.3. Resource Usage Protection

1. Implement request size limits to prevent large text inputs
2. Add timeouts to prevent long-running requests
3. Monitor CPU and memory usage to detect abuse patterns

## 7. Example Deployment Scenarios

### 7.1. Small-Scale Internal Service

```bash
# Install TTS in virtual environment
python3 -m venv venv
source venv/bin/activate
pip install TTS

# Run server with systemd service
cat > /etc/systemd/system/tts-server.service << EOF
[Unit]
Description=TTS Server
After=network.target

[Service]
User=tts
WorkingDirectory=/opt/tts
ExecStart=/opt/tts/venv/bin/tts-server --model_name tts_models/en/ljspeech/tacotron2-DCA --vocoder_name vocoder_models/en/ljspeech/mulitband-melgan
Restart=on-failure

[Install]
WantedBy=multi-user.target
EOF

systemctl enable tts-server
systemctl start tts-server
```

### 7.2. High-Performance Production Service

For a production service handling many requests:

1. Deploy behind Nginx with SSL termination
2. Use uWSGI with multiple worker processes
3. Implement load balancing across multiple servers
4. Consider containerization with Docker and orchestration with Kubernetes

This setup provides scalability, security, and reliability for production deployments.

Sources: [TTS/server/README.md:38-54]()

## 8. Troubleshooting

Common issues and their solutions:

| Issue | Possible Solutions |
|-------|-------------------|
| High memory usage | Reduce model size, decrease number of workers, use CPU mode for larger servers |
| Slow synthesis | Enable CUDA, use lighter models, implement caching |
| Model loading errors | Verify model paths, check disk space, ensure compatible TTS version |
| API timeout errors | Increase timeout settings in Nginx, implement request queuing |

Sources: [TTS/server/server.py](), [TTS/server/README.md]()

---

# Page: Evaluation and Benchmarking

# Evaluation and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [notebooks/ExtractTTSpectrogram.ipynb](notebooks/ExtractTTSpectrogram.ipynb)
- [notebooks/TestAttention.ipynb](notebooks/TestAttention.ipynb)
- [run_tests.sh](run_tests.sh)
- [tests/inputs/test_train_config.json](tests/inputs/test_train_config.json)
- [tests/inputs/test_vocoder_wavegrad.json](tests/inputs/test_vocoder_wavegrad.json)
- [tests/test_glow-tts_train.sh](tests/test_glow-tts_train.sh)
- [tests/test_tacotron_train.sh](tests/test_tacotron_train.sh)
- [tests/test_vocoder_wavegrad_train.sh](tests/test_vocoder_wavegrad_train.sh)

</details>



This page documents the methods, tools, and metrics used for evaluating and benchmarking Text-to-Speech (TTS) models within the Mozilla TTS framework. It covers both objective and subjective evaluation approaches, along with practical guidance on implementing evaluation workflows for TTS and vocoder models.

## 1. Overview of Evaluation in TTS Systems

Evaluating TTS systems requires both objective metrics and subjective human assessment to determine synthesis quality, naturalness, and intelligibility. Mozilla TTS provides several mechanisms for model evaluation across different components of the synthesis pipeline.

```mermaid
flowchart TD
    subgraph "Evaluation Methods"
        ObjectiveM["Objective Metrics"] --> LossM["Loss Functions"]
        ObjectiveM --> AlignmentM["Alignment Scores"]
        ObjectiveM --> SpecCompM["Spectrogram Comparison"]
        
        SubjectiveM["Subjective Metrics"] --> MOSM["Mean Opinion Score (MOS)"]
        SubjectiveM --> ABM["A/B Testing"]
        SubjectiveM --> IntelligibilityM["Intelligibility Tests"]
    end
    
    subgraph "Evaluation Points"
        TTS["TTS Model"] --> MelSpec["Mel Spectrograms"]
        MelSpec --> Vocoder["Vocoder Model"]
        Vocoder --> Audio["Audio Output"]
        
        LossM --> TTS
        AlignmentM --> TTS
        SpecCompM --> MelSpec
        
        MOSM & ABM & IntelligibilityM --> Audio
    end
```

Sources: [notebooks/TestAttention.ipynb:9-13](), [.circleci/config.yml:33-34]()

## 2. Objective Evaluation Metrics

Objective metrics provide quantitative measures of model performance that can be automatically computed without human intervention.

### 2.1 Alignment Scores

For attention-based models like Tacotron, alignment quality is a crucial indicator of model convergence and synthesis quality. Mozilla TTS implements alignment evaluation through:

```mermaid
sequenceDiagram
    participant Model as "TTS Model"
    participant Evaluator as "Alignment Evaluator"
    participant Visualizer as "Alignment Visualizer"
    
    Model->>Evaluator: Generate alignment matrix
    Evaluator->>Evaluator: Calculate diagonal score
    Evaluator->>Visualizer: Plot alignment
    Note over Evaluator,Visualizer: Higher diagonal score indicates better alignment
```

The `alignment_diagonal_score` function quantifies how well the attention mechanism follows the ideal diagonal path, with higher scores indicating better alignment.

Sources: [notebooks/TestAttention.ipynb:46](), [notebooks/TestAttention.ipynb:60]()

### 2.2 Loss Functions

Various loss functions are used to evaluate different aspects of model performance:

| Loss Type | Description | Applied To |
|-----------|-------------|------------|
| L1LossMasked | Masked L1 loss accounting for padding | Spectrogram prediction |
| Decoder Loss | Original decoder output evaluation | TTS models |
| Postnet Loss | Post-network refinement evaluation | TTS models |
| Differential Spectral Loss | Frequency-domain differences | Spectrograms |
| SSIM Loss | Structural similarity | Spectrograms |
| StopNet Loss | Stop token prediction accuracy | TTS models |

Loss values are tracked during both training and evaluation to monitor model convergence and performance.

Sources: [notebooks/ExtractTTSpectrogram.ipynb:26](), [tests/inputs/test_train_config.json:77-86]()

### 2.3 Spectrogram Comparison

Comparing generated mel-spectrograms with ground truth spectrograms provides insights into model accuracy:

```mermaid
flowchart LR
    subgraph "Spectrogram Evaluation"
        GT["Ground Truth\nSpectrogram"] --> DiffCalc["Difference\nCalculation"]
        Pred["Predicted\nSpectrogram"] --> DiffCalc
        DiffCalc --> VisualComp["Visual Comparison"]
        DiffCalc --> MetricCalc["Metric Calculation"]
        MetricCalc --> L1["L1 Distance"]
        MetricCalc --> L2["L2 Distance"]
        MetricCalc --> SSIM["Structural Similarity"]
    end
```

The ExtractTTSpectrogram notebook provides utilities for visualizing these comparisons and computing the differences between predicted and ground truth spectrograms.

Sources: [notebooks/ExtractTTSpectrogram.ipynb:259-262](), [notebooks/ExtractTTSpectrogram.ipynb:307-313]()

## 3. Subjective Evaluation Methods

While objective metrics provide quantifiable measures, human perception remains the gold standard for TTS evaluation. Mozilla TTS supports subjective evaluation through:

### 3.1 Mean Opinion Score (MOS) Testing

MOS tests involve human listeners rating synthesized speech on a scale (typically 1-5) based on naturalness and quality.

### 3.2 A/B Testing

A/B tests compare two systems directly by asking listeners which one sounds better, helping evaluate incremental improvements.

### 3.3 Testing with Standard Sentence Sets

Mozilla TTS facilitates testing with standard sentence sets to evaluate model performance across different linguistic contexts:

```mermaid
flowchart TD
    subgraph "Standardized Testing Workflow"
        SentenceSet["Standard\nSentence Set"] --> ModelA["Model A"]
        SentenceSet --> ModelB["Model B"]
        ModelA --> ScoreA["Scores for Model A"]
        ModelB --> ScoreB["Scores for Model B"]
        ScoreA & ScoreB --> Compare["Compare Results"]
    end
```

The TestAttention notebook demonstrates this approach by evaluating models on a set of sentences from the DeepVoice paper, calculating attention scores for each, and computing an overall performance metric.

Sources: [notebooks/TestAttention.ipynb:148-153](), [notebooks/TestAttention.ipynb:164]()

## 4. Evaluation Workflow

Mozilla TTS provides a structured workflow for model evaluation:

```mermaid
flowchart TD
    subgraph "Evaluation Workflow"
        Train["Train Model"] --> Checkpoint["Save Checkpoint"]
        Checkpoint --> EvalObj["Objective Evaluation"]
        EvalObj --> SelectBest["Select Best Model"]
        SelectBest --> EvalSubj["Subjective Evaluation"]
        EvalSubj --> Deploy["Deploy Model"]
    end
    
    subgraph "Automated Testing"
        CI["CI Pipeline"] --> UnitTests["Unit Tests"]
        CI --> IntTests["Integration Tests"]
        IntTests --> TTTest["TTS Model Tests"]
        IntTests --> VocTest["Vocoder Tests"]
    end
```

### 4.1 Automated Testing

The project includes automated testing through a CI pipeline that validates model training and functionality:

1. Unit tests for core components
2. Integration tests for model training
3. End-to-end tests for synthesis

These tests ensure that changes to the codebase don't break existing functionality and maintain baseline performance.

Sources: [.circleci/config.yml:33-43](), [run_tests.sh:5-14]()

### 4.2 Model Selection

During training, models are evaluated at regular intervals, and checkpoints are saved based on optimization targets:

- For TTS models: typically alignment quality and loss values
- For vocoders: reconstruction quality and loss values

The `target_loss` parameter in configuration files specifies which metric should be used for model selection.

Sources: [tests/inputs/test_vocoder_wavegrad.json:43](), [tests/inputs/test_train_config.json:121-125]()

## 5. Benchmarking Tools

Mozilla TTS includes several tools for benchmarking models:

### 5.1 TestAttention Notebook

The TestAttention notebook provides a comprehensive environment for evaluating attention-based TTS models:

- Visual inspection of attention alignments
- Quantitative scoring of alignment quality
- Audio synthesis for qualitative assessment
- Batch processing of test sentences with aggregate scoring

This tool is particularly useful for diagnosing issues with attention mechanisms and comparing different model configurations.

Sources: [notebooks/TestAttention.ipynb:25-70]()

### 5.2 ExtractTTSpectrogram Notebook

The ExtractTTSpectrogram notebook enables:

- Extraction of mel-spectrograms from trained TTS models
- Comparison with ground truth spectrograms
- Visualization of differences
- Loss calculation between predicted and ground truth spectrograms

This tool is useful for evaluating TTS model accuracy and generating training data for vocoder models.

Sources: [notebooks/ExtractTTSpectrogram.ipynb:6-7](), [notebooks/ExtractTTSpectrogram.ipynb:130-207]()

### 5.3 Test Scripts

The repository includes test scripts that automate training and evaluation of different model types:

```mermaid
flowchart LR
    subgraph "Test Scripts"
        TTTest["test_tacotron_train.sh"] --> TacotronEval["Tacotron\nEvaluation"]
        GlowTest["test_glow-tts_train.sh"] --> GlowEval["Glow-TTS\nEvaluation"]
        WaveTest["test_vocoder_wavegrad_train.sh"] --> WaveEval["WaveGrad\nEvaluation"]
    end
    
    subgraph "Test Process"
        Config["Test Configuration"] --> Train["Train for\nMinimal Epochs"]
        Train --> Continue["Test Continue\nTraining"]
        Continue --> Validate["Validate\nCheckpoints"]
    end
```

These scripts provide a standardized way to verify model training and ensure consistent evaluation across different model architectures.

Sources: [tests/test_tacotron_train.sh:6-11](), [tests/test_vocoder_wavegrad_train.sh:8-13](), [tests/test_glow-tts_train.sh:6-11]()

## 6. Visualizing Evaluation Results

Visualization is a key component of TTS evaluation, helping to identify issues and compare models:

### 6.1 Alignment Visualization

For attention-based models, visualizing the attention alignment allows for quick assessment of model convergence:

```mermaid
flowchart TD
    subgraph "Alignment Visualization"
        Model["TTS Model"] --> AlignMatrix["Attention\nMatrix"]
        AlignMatrix --> Plot["plot_alignment()"]
        Plot --> Visual["Visual\nInspection"]
        AlignMatrix --> DiagScore["alignment_diagonal_score()"]
        DiagScore --> NumScore["Numerical\nScore"]
    end
```

The `plot_alignment` function generates visual representations of attention matrices, while `alignment_diagonal_score` provides a quantitative measure of alignment quality.

Sources: [notebooks/TestAttention.ipynb:46](), [notebooks/TestAttention.ipynb:63-64]()

### 6.2 Spectrogram Visualization

Comparing generated and ground truth spectrograms helps evaluate spectral accuracy:

```mermaid
flowchart TD
    subgraph "Spectrogram Visualization"
        GTSpec["Ground Truth\nSpectrogram"] --> SpecPlot["plot_spectrogram()"]
        PredSpec["Predicted\nSpectrogram"] --> SpecPlot
        SpecPlot --> Visual["Visual\nComparison"]
        GTSpec & PredSpec --> DiffPlot["Plot Difference"]
        DiffPlot --> DiffAnalysis["Difference\nAnalysis"]
    end
```

The `plot_spectrogram` function visualizes spectrogram data, while additional tools enable comparison between different spectrograms.

Sources: [notebooks/ExtractTTSpectrogram.ipynb:260](), [notebooks/ExtractTTSpectrogram.ipynb:283]()

## 7. Common Benchmarking Scenarios

### 7.1 Model Comparison

When comparing different model architectures or hyperparameter configurations:

1. Train models with consistent datasets and preprocessing
2. Evaluate using objective metrics (loss values, alignment scores)
3. Generate audio samples from a standard test set
4. Conduct subjective evaluation with human listeners
5. Compare results to determine the superior approach

### 7.2 Regression Testing

When modifying existing models or implementations:

1. Establish baseline performance with the original model
2. Apply modifications and train the new model
3. Compare objective metrics to ensure no performance degradation
4. Verify synthesis quality on challenging test cases
5. If metrics show regression, diagnose and address issues before proceeding

## Summary

Evaluation and benchmarking are critical aspects of TTS development, requiring both objective metrics and subjective assessment. Mozilla TTS provides a comprehensive suite of tools for evaluating models at different stages of the synthesis pipeline, from attention alignment to final audio quality. By combining automated testing with specialized evaluation notebooks, developers can ensure consistent quality and track improvements across different model architectures and configurations.

Sources: [notebooks/TestAttention.ipynb](), [notebooks/ExtractTTSpectrogram.ipynb](), [.circleci/config.yml](), [run_tests.sh]()