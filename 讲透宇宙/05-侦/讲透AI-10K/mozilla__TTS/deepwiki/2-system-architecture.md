<!-- source: DeepWiki mcp.deepwiki.com · repo mozilla/TTS · page 2 System Architecture · fetched 2026-11-19 -->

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

