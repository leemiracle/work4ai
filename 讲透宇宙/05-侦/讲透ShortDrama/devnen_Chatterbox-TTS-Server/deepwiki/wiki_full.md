# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- documentation.md

</details>



## Purpose and Scope

This document provides a technical overview of the Chatterbox TTS Server, a self-hosted FastAPI application that delivers high-quality text-to-speech synthesis using the Chatterbox TTS model from Resemble AI. This page covers the system's architecture, core components, and data flow patterns.

For detailed installation procedures, see [Installation and Dependencies](#2.1). For API reference documentation, see [API Reference](#5.2). For voice management details, see [Voice Management](#6).

## System Architecture

The Chatterbox TTS Server implements a layered architecture with clear separation between client interfaces, server logic, core processing, and infrastructure components.

```mermaid
graph TB
    subgraph "Client Interfaces"
        WebBrowser["Web Browser"]
        APIClients["API Clients"]
        ColabNotebook["Google Colab"]
    end
    
    subgraph "FastAPI Application Layer"
        ServerPy["server.py<br/>FastAPI endpoints"]
        IndexHTML["ui/index.html<br/>Web interface"]
        ScriptJS["ui/script.js<br/>Frontend logic"]
    end
    
    subgraph "Core Processing Layer"
        EnginePy["engine.py<br/>ChatterboxTTS.from_pretrained()"]
        ConfigPy["config.py<br/>YamlConfigManager"]
        UtilsPy["utils.py<br/>Audio/text processing"]
        ModelsPy["models.py<br/>Pydantic schemas"]
    end
    
    subgraph "Data Storage"
        ConfigYaml["config.yaml<br/>Runtime configuration"]
        VoicesDir["voices/<br/>Predefined audio files"]
        RefAudioDir["reference_audio/<br/>Voice cloning samples"]
        OutputsDir["outputs/<br/>Generated audio"]
        PresetsYaml["ui/presets.yaml<br/>Demo configurations"]
    end
    
    subgraph "External Dependencies"
        HuggingFaceHub["Hugging Face Hub<br/>Model downloads"]
        ChatterboxModel["ChatterboxTTS model<br/>ResembleAI/chatterbox"]
        PyTorchCUDA["PyTorch + CUDA<br/>GPU acceleration"]
    end
    
    WebBrowser --> ServerPy
    APIClients --> ServerPy
    ColabNotebook --> ServerPy
    
    ServerPy --> IndexHTML
    ServerPy --> ScriptJS
    ServerPy --> EnginePy
    ServerPy --> ConfigPy
    ServerPy --> UtilsPy
    ServerPy --> ModelsPy
    
    ConfigPy <--> ConfigYaml
    EnginePy --> VoicesDir
    EnginePy --> RefAudioDir
    ServerPy --> OutputsDir
    ScriptJS --> PresetsYaml
    
    EnginePy --> HuggingFaceHub
    EnginePy --> ChatterboxModel
    EnginePy --> PyTorchCUDA
```

**System Architecture Overview**

The system consists of multiple client interfaces accessing a FastAPI server that orchestrates TTS generation through core processing components. The `server.py` module serves as the central coordinator, handling HTTP requests and delegating to specialized modules for model operations, configuration management, and audio processing.

Sources: [README.md:1-130](), [documentation.md:89-156]()

## Core Components

### FastAPI Server (`server.py`)

The main application entry point implements REST API endpoints and serves the web interface. Key endpoints include:

- `/tts` - Primary TTS generation endpoint with full parameter control
- `/v1/audio/speech` - OpenAI-compatible endpoint for broader integration
- `/api/ui/initial-data` - Configuration and file listing for UI initialization
- `/save_settings`, `/reset_settings` - Configuration management endpoints

The server handles request validation using Pydantic models from `models.py` and orchestrates the complete TTS pipeline.

Sources: [documentation.md:717-724](), [README.md:71-74]()

### TTS Engine (`engine.py`)

Manages the core ChatterboxTTS model lifecycle and synthesis operations:

- `load_model()` - Initializes `ChatterboxTTS.from_pretrained()` with device selection
- `synthesize()` - Performs text-to-speech conversion with generation parameters
- Handles both predefined voices and voice cloning via audio prompts

The engine integrates with PyTorch for GPU acceleration and downloads models from Hugging Face Hub.

Sources: [documentation.md:725-727](), [README.md:83]()

### Configuration System (`config.py`)

Implements centralized configuration management through the `YamlConfigManager` class:

```mermaid
graph LR
    subgraph "Configuration Sources"
        DefaultConfig["DEFAULT_CONFIG<br/>Hardcoded defaults"]
        ConfigYaml["config.yaml<br/>User settings"]
        EnvVars["Environment variables<br/>Runtime overrides"]
    end
    
    subgraph "YamlConfigManager"
        LoadConfig["load_config()"]
        SaveConfig["save_config()"] 
        GetMethods["get_host(), get_port()<br/>get_model_repo_id()"]
        UpdateMethods["update_and_save()"]
    end
    
    subgraph "Configuration Sections"
        ServerConfig["server: host, port, logging"]
        ModelConfig["model: repo_id, device"]
        TTSConfig["tts_engine: voice paths, defaults"]
        UIState["ui_state: session persistence"]
        GenDefaults["generation_defaults: parameters"]
    end
    
    DefaultConfig --> LoadConfig
    ConfigYaml --> LoadConfig
    EnvVars --> LoadConfig
    
    LoadConfig --> GetMethods
    UpdateMethods --> SaveConfig
    SaveConfig --> ConfigYaml
    
    GetMethods --> ServerConfig
    GetMethods --> ModelConfig
    GetMethods --> TTSConfig
    GetMethods --> UIState
    GetMethods --> GenDefaults
```

**Configuration Management Flow**

The configuration system provides hierarchical settings with defaults, user customization, and runtime persistence. The `YamlConfigManager` handles type-safe access and automatic file generation.

Sources: [documentation.md:728-732](), [README.md:75]()

### Utilities Module (`utils.py`)

Provides comprehensive text and audio processing capabilities:

**Text Processing Functions:**
- `split_into_sentences()` - Sentence boundary detection
- `chunk_text_by_sentences()` - Intelligent text chunking for large inputs

**Audio Processing Functions:**
- `encode_audio()` - Format conversion (WAV/Opus)
- `apply_speed_factor()` - Playback speed adjustment
- `trim_lead_trail_silence()` - Silence removal
- `save_audio_to_file()` - File output operations

**File System Utilities:**
- `get_valid_reference_files()` - Reference audio validation
- `get_predefined_voices()` - Voice asset enumeration
- `validate_reference_audio()` - Audio file validation

Sources: [documentation.md:733-738](), [README.md:76-77]()

## TTS Generation Data Flow

The following diagram illustrates the complete request processing pipeline from client request to audio response:

```mermaid
sequenceDiagram
    participant Client
    participant ServerPy as "server.py<br/>FastAPI endpoints"
    participant ConfigPy as "config.py<br/>YamlConfigManager"
    participant UtilsPy as "utils.py<br/>Text processing"
    participant EnginePy as "engine.py<br/>TTS synthesis"
    participant ChatterboxModel as "ChatterboxTTS<br/>Model instance"
    participant AudioUtils as "utils.py<br/>Audio processing"
    
    Client->>ServerPy: "POST /tts with CustomTTSRequest"
    ServerPy->>ConfigPy: "get_predefined_voices_path()"
    ConfigPy-->>ServerPy: "Voice directory path"
    
    alt "split_text enabled"
        ServerPy->>UtilsPy: "chunk_text_by_sentences(text, chunk_size)"
        UtilsPy-->>ServerPy: "Text chunks array"
    end
    
    loop "For each text chunk"
        ServerPy->>EnginePy: "synthesize(text, audio_prompt_path, params)"
        EnginePy->>ChatterboxModel: "generate(text, audio_prompt, temperature, etc.)"
        ChatterboxModel-->>EnginePy: "Audio tensor"
        EnginePy-->>ServerPy: "Raw audio data"
    end
    
    ServerPy->>AudioUtils: "apply_speed_factor(audio, speed_factor)"
    AudioUtils-->>ServerPy: "Speed-adjusted audio"
    
    ServerPy->>AudioUtils: "encode_audio(audio, output_format)"
    AudioUtils-->>ServerPy: "Encoded audio bytes"
    
    ServerPy-->>Client: "StreamingResponse with audio data"
```

**TTS Generation Request Flow**

The data flow demonstrates how requests traverse through validation, text processing, model synthesis, and audio post-processing before returning to the client. The system supports both single-chunk and multi-chunk processing for large text inputs.

Sources: [documentation.md:747-773](), [README.md:58-62]()

## Voice Management System

The server supports two primary voice modes through a unified interface:

```mermaid
graph TD
    subgraph "Voice Input Sources"
        PredefinedVoices["voices/<br/>Predefined voice files"]
        ReferenceAudio["reference_audio/<br/>User uploads"]
    end
    
    subgraph "Voice Processing Pipeline"
        VoiceValidation["validate_reference_audio()<br/>Format and duration checks"]
        VoiceSelection["Voice mode selection<br/>predefined vs clone"]
        AudioPromptPath["audio_prompt_path<br/>Resolution"]
    end
    
    subgraph "TTS Engine Integration"
        ChatterboxGenerate["chatterbox_model.generate()<br/>audio_prompt parameter"]
        VoiceCloning["Voice cloning synthesis"]
        PredefinedSynthesis["Predefined voice synthesis"]
    end
    
    PredefinedVoices --> VoiceValidation
    ReferenceAudio --> VoiceValidation
    VoiceValidation --> VoiceSelection
    VoiceSelection --> AudioPromptPath
    AudioPromptPath --> ChatterboxGenerate
    ChatterboxGenerate --> VoiceCloning
    ChatterboxGenerate --> PredefinedSynthesis
```

**Voice Management Architecture**

The voice system provides consistent interfaces for both predefined and cloned voices, with validation, file management, and seamless integration into the TTS generation pipeline.

Sources: [documentation.md:509-518](), [README.md:63-70]()

## API Endpoints and Request Models

The server exposes multiple API interfaces with different levels of compatibility and functionality:

| Endpoint | Purpose | Request Model | Key Parameters |
|----------|---------|---------------|----------------|
| `/tts` | Full-featured TTS with custom parameters | `CustomTTSRequest` | `text`, `voice_mode`, `temperature`, `chunk_size` |
| `/v1/audio/speech` | OpenAI-compatible interface | `OpenAITTSRequest` | `input`, `voice`, `speed`, `response_format` |
| `/api/ui/initial-data` | UI configuration and asset lists | None | Returns configuration and file lists |
| `/save_settings` | Configuration persistence | Partial config JSON | Updates `config.yaml` |
| `/upload_reference` | Reference audio upload | Multipart form data | File validation and storage |

The system uses Pydantic models in `models.py` for request validation and response structuring, ensuring type safety and API documentation generation.

Sources: [documentation.md:634-682](), [README.md:436-461]()

## Infrastructure and Deployment

The system supports multiple deployment strategies with hardware acceleration options:

- **Local Development**: Direct Python execution with virtual environment
- **Docker NVIDIA**: GPU acceleration via NVIDIA Container Toolkit
- **Docker ROCm**: AMD GPU support for Linux systems
- **Google Colab**: Cloud-based demo environment with T4 GPU

All deployment methods converge on the same `server.py` FastAPI application with shared configuration and persistent data volumes.

Sources: [README.md:131-145](), [README.md:462-655]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Chatterbox_TTS_Colab_Demo.ipynb
- README.md

</details>



This document provides step-by-step guidance for initial setup and first use of the Chatterbox TTS Server. It covers installation methods, prerequisites, and basic configuration to get you generating speech quickly.

For detailed deployment strategies including Docker containerization, see [Deployment](#3). For comprehensive API usage and endpoint documentation, see [API Reference](#5.2). For advanced configuration options, see [Configuration System](#4.3).

## Overview and Quick Start Options

The Chatterbox TTS Server offers multiple pathways to get started, depending on your environment and needs. The system is built around a `FastAPI` server that interfaces with the ChatterboxTTS model from Hugging Face.

### Getting Started Flow

```mermaid
graph TD
    Start["Getting Started"] --> Choice{"Choose Method"}
    
    Choice --> Colab["Google Colab Demo<br/>(Immediate)"]
    Choice --> Local["Local Installation<br/>(Development)"] 
    Choice --> Docker["Docker Deployment<br/>(Production)"]
    
    Colab --> ColabSteps["1. Open notebook<br/>2. Run setup cell<br/>3. Launch server"]
    Local --> LocalSteps["1. Clone repo<br/>2. Setup venv<br/>3. Install deps<br/>4. Run server.py"]
    Docker --> DockerSteps["1. Clone repo<br/>2. docker compose up<br/>3. Access UI"]
    
    ColabSteps --> UI["Web UI at localhost:8004"]
    LocalSteps --> UI
    DockerSteps --> UI
    
    UI --> FirstUse["First TTS Generation"]
    FirstUse --> NextSteps["Explore Features"]
```

**Sources:** [README.md:1-50](), [README.md:246-276](), [Chatterbox_TTS_Colab_Demo.ipynb:1-129]()

## System Prerequisites

Before installation, ensure your system meets these requirements:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| **Operating System** | Windows 10/11 (64-bit) or Linux | Host environment |
| **Python** | Version 3.10+ | Runtime for FastAPI server and TTS engine |
| **Git** | Latest version | Repository cloning |
| **Internet** | Stable connection | Model downloads from Hugging Face Hub |
| **GPU (Optional)** | NVIDIA CUDA or AMD ROCm compatible | Accelerated inference |
| **Memory** | 8GB+ RAM recommended | Model loading and processing |

### Hardware Acceleration Support

```mermaid
graph LR
    subgraph "Supported Hardware"
        CPU["CPU Only<br/>requirements.txt"]
        NVIDIA["NVIDIA GPU<br/>requirements-nvidia.txt<br/>CUDA 12.1"]
        AMD["AMD GPU<br/>requirements-rocm.txt<br/>ROCm 5.7"]
    end
    
    subgraph "TTS Engine Components"
        Engine["engine.py<br/>ChatterboxTTS.from_pretrained()"]
        Device["Device Selection<br/>config.yaml:tts_engine.device"]
    end
    
    CPU --> Engine
    NVIDIA --> Engine
    AMD --> Engine
    Engine --> Device
```

**Sources:** [README.md:131-145](), [requirements.txt:1-20](), [requirements-nvidia.txt:1-25](), [requirements-rocm.txt:1-25]()

## Quick Start: Google Colab Demo

The fastest way to try Chatterbox TTS Server is through the Google Colab demo, which requires no local installation.

### Colab Demo Process

```mermaid
sequenceDiagram
    participant User
    participant Colab as "Google Colab"
    participant Notebook as "Chatterbox_TTS_Colab_Demo.ipynb"
    participant Server as "FastAPI Server"
    participant UI as "Web Interface"
    
    User->>Colab: Open demo notebook
    User->>Notebook: Run Cell 1 (Setup)
    Notebook->>Colab: Install dependencies
    Note over Notebook: pip install torch, chatterbox-tts, fastapi
    
    User->>Notebook: Run Cell 2 (Launch)
    Notebook->>Server: Start uvicorn server
    Server->>Server: Load ChatterboxTTS model
    Server->>UI: Serve web interface
    
    Notebook->>User: Display localhost:8004 link
    User->>UI: Click link to access Web UI
    UI-->>User: TTS generation interface
```

### Colab Setup Steps

1. **Open the demo**: Navigate to the Colab notebook via the badge in the repository
2. **Select GPU runtime**: Runtime → Change runtime type → T4 GPU → Save
3. **Run setup cell**: Execute the first cell to install dependencies
4. **Launch server**: Run the second cell to start the `FastAPI` application
5. **Access interface**: Click the generated `localhost:8004` link

**Sources:** [Chatterbox_TTS_Colab_Demo.ipynb:32-61](), [Chatterbox_TTS_Colab_Demo.ipynb:72-121](), [README.md:246-273]()

## Local Installation Overview

For development or persistent usage, install the server locally using Python virtual environments.

### Installation Architecture

```mermaid
graph TD
    subgraph "Repository Setup"
        Clone["git clone devnen/Chatterbox-TTS-Server"]
        Dir["cd Chatterbox-TTS-Server"]
    end
    
    subgraph "Environment Setup"
        Venv["python -m venv venv"]
        Activate["source venv/bin/activate"]
    end
    
    subgraph "Dependency Installation"
        CPU["pip install -r requirements.txt"]
        NVIDIA["pip install -r requirements-nvidia.txt"] 
        ROCM["pip install -r requirements-rocm.txt"]
    end
    
    subgraph "Core Components"
        ServerPy["server.py<br/>FastAPI application"]
        EnginePy["engine.py<br/>TTS model interface"]
        ConfigYaml["config.yaml<br/>Configuration file"]
    end
    
    Clone --> Dir
    Dir --> Venv
    Venv --> Activate
    Activate --> CPU
    Activate --> NVIDIA
    Activate --> ROCM
    CPU --> ServerPy
    NVIDIA --> ServerPy
    ROCM --> ServerPy
    ServerPy --> EnginePy
    ServerPy --> ConfigYaml
```

### Basic Installation Commands

```bash
# 1. Clone repository
git clone https://github.com/devnen/Chatterbox-TTS-Server.git
cd Chatterbox-TTS-Server

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
# .\venv\Scripts\activate  # Windows

# 3. Install dependencies (choose one)
pip install -r requirements.txt        # CPU only
pip install -r requirements-nvidia.txt # NVIDIA GPU
pip install -r requirements-rocm.txt   # AMD GPU
```

**Sources:** [README.md:150-243](), [README.md:179-187](), [README.md:195-217](), [README.md:220-242]()

## First Server Launch

After installation, launch the server using the `server.py` script. The first run involves automatic model downloading from Hugging Face Hub.

### Server Startup Flow

```mermaid
graph TD
    subgraph "Server Initialization"
        StartCmd["python server.py"]
        ConfigLoad["YamlConfigManager.load_config()"]
        ServerInit["FastAPI app initialization"]
    end
    
    subgraph "Model Loading"
        ModelCheck["Check HF cache"]
        Download["Download ChatterboxTTS model<br/>(first run only)"]
        Load["ChatterboxTTS.from_pretrained()"]
    end
    
    subgraph "Service Startup"
        Routes["Register API routes<br/>/tts, /docs, /api/ui/*"]
        StaticFiles["Mount static files<br/>ui/ directory"]
        UvicornStart["uvicorn.run() on configured port"]
    end
    
    subgraph "Access Points"
        WebUI["Web UI: http://localhost:8004"]
        APIDocs["API Docs: http://localhost:8004/docs"]
    end
    
    StartCmd --> ConfigLoad
    ConfigLoad --> ServerInit
    ServerInit --> ModelCheck
    ModelCheck --> Download
    Download --> Load
    Load --> Routes
    Routes --> StaticFiles
    StaticFiles --> UvicornStart
    UvicornStart --> WebUI
    UvicornStart --> APIDocs
```

### Launch Commands and Expected Behavior

```bash
# Activate virtual environment
source venv/bin/activate

# Start server
python server.py
```

**First run expectations:**
- Model download progress indicators in terminal
- Initial startup may take 5-10 minutes depending on internet speed
- Server automatically opens web browser to `http://localhost:8004`
- Subsequent startups are much faster using cached models

**Sources:** [README.md:299-322](), [README.md:301-308](), [server.py:1-50]()

## Configuration and Initial Setup

The server uses `config.yaml` for all runtime configuration. On first launch, this file is automatically created with default values.

### Configuration System Components

```mermaid
graph LR
    subgraph "Configuration Sources"
        DefaultConfig["DEFAULT_CONFIG<br/>config.py hardcoded values"]
        ConfigYaml["config.yaml<br/>User configuration file"]
        EnvVars["Environment Variables<br/>Runtime overrides"]
    end
    
    subgraph "Configuration Manager"
        YamlManager["YamlConfigManager<br/>config.py:YamlConfigManager"]
        LoadConfig["load_config()<br/>Merge hierarchy"]
        SaveConfig["update_and_save()<br/>Persist changes"]
    end
    
    subgraph "Server Components"
        ServerPy["server.py<br/>FastAPI server setup"]
        EnginePy["engine.py<br/>TTS model configuration"]
        UISettings["Web UI<br/>Settings persistence"]
    end
    
    DefaultConfig --> LoadConfig
    ConfigYaml --> LoadConfig
    EnvVars --> LoadConfig
    LoadConfig --> YamlManager
    YamlManager --> ServerPy
    YamlManager --> EnginePy
    YamlManager --> UISettings
    UISettings --> SaveConfig
```

### Key Configuration Sections

| Section | Purpose | Example Settings |
|---------|---------|------------------|
| `server` | FastAPI server settings | `host: "0.0.0.0"`, `port: 8004` |
| `model` | Model repository | `repo_id: "ResembleAI/chatterbox"` |
| `tts_engine` | TTS engine settings | `device: "auto"`, `predefined_voices_path` |
| `generation_defaults` | Default TTS parameters | `temperature: 0.7`, `seed: -1` |
| `ui_state` | Web UI persistence | Last used settings and inputs |

**Sources:** [README.md:278-298](), [config.py:1-100](), [config.yaml:1-50]()

## Next Steps

After successful installation and first launch:

1. **Explore the Web UI**: Use the interface at `http://localhost:8004` to generate your first TTS audio
2. **Try different voices**: Upload reference audio for cloning or use predefined voices
3. **Test chunking**: Try long text inputs to see automatic text splitting in action
4. **Review API documentation**: Visit `/docs` endpoint for programmatic usage
5. **Customize configuration**: Edit `config.yaml` or use the Web UI settings panel

For detailed usage instructions, see [Web Interface](#5.1). For API integration, see [API Reference](#5.2). For production deployment, see [Docker Deployment](#3.1).

**Sources:** [README.md:415-461](), [README.md:432-435]()

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- requirements-nvidia.txt
- requirements-rocm.txt
- requirements.txt

</details>



This document covers the installation requirements and dependency management for the Chatterbox TTS Server. The system supports three distinct hardware configurations: CPU-only operation, NVIDIA GPU acceleration with CUDA, and AMD GPU acceleration with ROCm. Each configuration has its own optimized dependency set to ensure compatibility and performance.

For deployment configuration and containerization options, see [Docker Deployment](#3.1). For setting up a local development environment, see [Local Development Setup](#3.2).

## Deployment Hardware Options

The Chatterbox TTS Server provides three separate requirements files tailored for different hardware configurations. Each file contains carefully pinned versions to ensure stable operation and avoid dependency conflicts.

### Dependencies Architecture Overview

```mermaid
graph TB
    subgraph "Hardware Configurations"
        CPU["CPU Only<br/>requirements.txt"]
        NVIDIA["NVIDIA GPU<br/>requirements-nvidia.txt"]
        ROCM["AMD ROCm<br/>requirements-rocm.txt"]
    end
    
    subgraph "PyTorch Ecosystem"
        PyTorchCPU["torch==2.6.0<br/>CPU Index"]
        PyTorchCUDA["torch==2.5.1<br/>CUDA 12.1 Index"]
        PyTorchROCM["torch==2.6.0<br/>ROCm 6.4.1 Wheels"]
    end
    
    subgraph "Chatterbox TTS Engine"
        ChatterboxOriginal["resemble-ai/chatterbox.git"]
        ChatterboxFork["devnen/chatterbox.git"]
        ChatterboxPyPI["chatterbox-tts"]
    end
    
    subgraph "Core Dependencies"
        WebFramework["fastapi<br/>uvicorn[standard]"]
        AudioLibs["librosa<br/>soundfile<br/>pydub<br/>praat-parselmouth"]
        MLLibs["numpy<br/>safetensors<br/>descript-audio-codec"]
        ConfigUtils["PyYAML<br/>python-multipart<br/>Jinja2"]
    end
    
    CPU --> PyTorchCPU
    NVIDIA --> PyTorchCUDA
    ROCM --> PyTorchROCM
    
    CPU --> ChatterboxOriginal
    NVIDIA --> ChatterboxFork
    ROCM --> ChatterboxPyPI
    
    CPU --> WebFramework
    NVIDIA --> WebFramework
    ROCM --> WebFramework
    
    CPU --> AudioLibs
    NVIDIA --> AudioLibs
    ROCM --> AudioLibs
    
    CPU --> MLLibs
    NVIDIA --> MLLibs
    ROCM --> MLLibs
    
    CPU --> ConfigUtils
    NVIDIA --> ConfigUtils
    ROCM --> ConfigUtils
```

**Sources:** [requirements.txt:1-66](), [requirements-nvidia.txt:1-45](), [requirements-rocm.txt:1-33]()

## CPU-Only Installation

The CPU-only configuration provides a stable baseline installation suitable for development, testing, or deployment on systems without dedicated GPU hardware.

### CPU Dependencies Overview

| Category | Package | Version | Purpose |
|----------|---------|---------|---------|
| **Deep Learning** | `torch` | 2.6.0 | PyTorch framework (CPU) |
| | `torchvision` | 0.21.0 | Computer vision utilities |
| | `torchaudio` | 2.6.0 | Audio processing utilities |
| **TTS Engine** | `chatterbox` | Git HEAD | Core TTS model from Resemble AI |
| **Web Framework** | `fastapi` | Latest | Async web framework |
| | `uvicorn[standard]` | Latest | ASGI server with performance extras |
| **Audio Processing** | `librosa` | Latest | Audio analysis and manipulation |
| | `soundfile` | Latest | Audio file I/O |
| | `pydub` | Latest | Simple audio manipulation |
| | `praat-parselmouth` | Latest | Speech analysis interface |

### CPU Installation Steps

1. **Prepare Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install --upgrade pip
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify Installation**
   ```bash
   python -c "import torch; print(f'PyTorch: {torch.__version__}')"
   python -c "import chatterbox; print('Chatterbox TTS installed successfully')"
   ```

### CPU-Specific Configuration

The CPU installation uses the PyTorch CPU-only index to avoid accidentally installing CUDA packages:

```
--extra-index-url https://download.pytorch.org/whl/cpu
```

**Sources:** [requirements.txt:7-15](), [requirements.txt:55-65]()

## NVIDIA GPU Installation

The NVIDIA configuration provides CUDA 12.1 acceleration for significantly improved synthesis performance on compatible hardware.

### NVIDIA Dependencies Architecture

```mermaid
graph LR
    subgraph "CUDA Ecosystem"
        CUDAIndex["download.pytorch.org<br/>whl/cu121"]
        TorchCUDA["torch==2.5.1+cu121"]
        TorchVisionCUDA["torchvision==0.20.1+cu121"]
        TorchAudioCUDA["torchaudio==2.5.1+cu121"]
    end
    
    subgraph "Chatterbox Fork"
        DevnenFork["devnen/chatterbox.git<br/>Colab-compatible"]
    end
    
    subgraph "requirements-nvidia.txt"
        RequirementsNvidia["NVIDIA Requirements File"]
    end
    
    RequirementsNvidia --> CUDAIndex
    CUDAIndex --> TorchCUDA
    CUDAIndex --> TorchVisionCUDA
    CUDAIndex --> TorchAudioCUDA
    RequirementsNvidia --> DevnenFork
```

### NVIDIA Installation Steps

1. **Prerequisites**
   - NVIDIA GPU with CUDA Compute Capability 3.5+
   - NVIDIA Driver 450.80.02+
   - CUDA Toolkit 12.1 (recommended)

2. **Install Dependencies**
   ```bash
   pip install -r requirements-nvidia.txt
   ```

3. **Verify CUDA Installation**
   ```bash
   python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
   python -c "import torch; print(f'CUDA device count: {torch.cuda.device_count()}')"
   ```

### Key Differences from CPU Version

- Uses CUDA 12.1 PyTorch index: `--extra-index-url https://download.pytorch.org/whl/cu121`
- PyTorch version pinned to 2.5.1 for Colab compatibility
- Installs from `devnen/chatterbox.git` fork instead of `resemble-ai/chatterbox.git`
- More flexible numpy version specification: `numpy>=1.26.0,<3.0.0`

**Sources:** [requirements-nvidia.txt:4-11](), [requirements-nvidia.txt:15-16](), [requirements-nvidia.txt:23]()

## AMD ROCm Installation

The ROCm configuration enables GPU acceleration on AMD hardware using AMD's ROCm platform.

### ROCm Dependencies Architecture

```mermaid
graph TB
    subgraph "AMD ROCm Repository"
        ROCMRepo["repo.radeon.com<br/>rocm/manylinux/rocm-rel-6.4.1"]
        TorchROCM["torch-2.6.0+rocm6.4.1"]
        TorchAudioROCM["torchaudio-2.6.0+rocm6.4.1"]
        TritonROCM["pytorch-triton-rocm-3.2.0+rocm6.4.1"]
    end
    
    subgraph "PyPI Package"
        ChatterboxPyPI["chatterbox-tts<br/>PyPI Release"]
    end
    
    subgraph "requirements-rocm.txt"
        RequirementsROCM["AMD ROCm Requirements File"]
    end
    
    RequirementsROCM --> ROCMRepo
    ROCMRepo --> TorchROCM
    ROCMRepo --> TorchAudioROCM
    ROCMRepo --> TritonROCM
    RequirementsROCM --> ChatterboxPyPI
```

### ROCm Installation Steps

1. **Prerequisites**
   - AMD GPU with ROCm support
   - ROCm 6.4.1 drivers installed
   - Linux x86_64 system (Python 3.10)

2. **Install Dependencies**
   ```bash
   pip install -r requirements-rocm.txt
   ```

3. **Verify ROCm Installation**
   ```bash
   python -c "import torch; print(f'ROCm available: {torch.cuda.is_available()}')"
   python -c "import torch; print(f'GPU device: {torch.cuda.get_device_name()}')"
   ```

### ROCm-Specific Packages

The ROCm installation uses direct wheel URLs from AMD's repository:

- `torch @ https://repo.radeon.com/rocm/manylinux/rocm-rel-6.4.1/torch-2.6.0%2Brocm6.4.1.git1ded221d-cp310-cp310-linux_x86_64.whl`
- `torchaudio @ https://repo.radeon.com/rocm/manylinux/rocm-rel-6.4.1/torchaudio-2.6.0%2Brocm6.4.1.gitd8831425-cp310-cp310-linux_x86_64.whl`
- `pytorch-triton-rocm @ https://repo.radeon.com/rocm/manylinux/rocm-rel-6.4.1/pytorch_triton_rocm-3.2.0%2Brocm6.4.1.git6da9e660-cp310-cp310-linux_x86_64.whl`

**Sources:** [requirements-rocm.txt:10-12](), [requirements-rocm.txt:3]()

## System Dependencies

Beyond Python packages, the Chatterbox TTS Server requires several system-level libraries for audio processing and performance optimization.

### Required System Libraries

| Library | Purpose | Installation |
|---------|---------|--------------|
| **libsndfile** | Audio file I/O for `soundfile` package | `sudo apt-get install libsndfile1` (Ubuntu/Debian) |
| **FFmpeg** | Advanced audio processing features | `sudo apt-get install ffmpeg` (Ubuntu/Debian) |
| **CUDA Runtime** | NVIDIA GPU acceleration (NVIDIA config only) | NVIDIA CUDA Toolkit 12.1+ |
| **ROCm Runtime** | AMD GPU acceleration (ROCm config only) | AMD ROCm 6.4.1+ |

### Audio Processing Dependencies

The server relies on several audio processing libraries that require system-level support:

- **soundfile**: Requires `libsndfile` system library for reading/writing audio files
- **pydub**: Benefits from FFmpeg for advanced audio format support
- **praat-parselmouth**: Provides speech analysis capabilities for unvoiced segment removal

**Sources:** [requirements.txt:32](), [requirements.txt:62-64](), [requirements-nvidia.txt:24]()

## Installation Validation

After installing dependencies, verify that all critical components are functional:

### Core Functionality Test

```python
# Test PyTorch installation
import torch
print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")

# Test audio libraries
import soundfile as sf
import librosa
import pydub
print("Audio libraries imported successfully")

# Test web framework
import fastapi
import uvicorn
print("Web framework components available")

# Test TTS engine
import chatterbox
print("Chatterbox TTS engine available")
```

### Server Startup Test

```bash
python server.py --help
```

This command should display the server's command-line options without errors, confirming that all dependencies are properly installed and accessible.

**Sources:** [requirements.txt:55-65]()

## Troubleshooting Common Issues

### Package Installation Failures

1. **parselmouth/praat-parselmouth confusion**: Use `praat-parselmouth` package name for installation, import as `parselmouth`
2. **soundfile system dependency**: Install `libsndfile1` system package before installing Python requirements
3. **CUDA version mismatches**: Ensure PyTorch CUDA version matches installed CUDA toolkit
4. **ROCm compatibility**: Verify AMD GPU is supported by ROCm 6.4.1

### Dependency Conflicts

The requirements files use pinned versions to prevent conflicts. If you encounter version conflicts:

1. Use a fresh virtual environment
2. Install requirements files in the exact order specified
3. Avoid mixing requirements files (e.g., don't install both CPU and CUDA versions)

**Sources:** [requirements.txt:36-37](), [requirements.txt:60-61]()

---

# Page: Quick Start with Google Colab

# Quick Start with Google Colab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Chatterbox_TTS_Colab_Demo.ipynb
- README.md

</details>



This document provides a comprehensive guide to using the Google Colab demonstration notebook for immediate hands-on experience with the Chatterbox TTS Server. The Colab environment eliminates the need for local installation and provides free GPU acceleration for testing the full server capabilities.

For local installation options, see [Installation and Dependencies](#2.1). For production deployment strategies, see [Docker Deployment](#3.1).

## Overview

The Google Colab demo provides a zero-setup way to experience the complete Chatterbox TTS Server functionality, including the web interface, voice cloning, and audiobook generation capabilities. The notebook automatically handles dependency installation, model downloading, and server deployment in a cloud environment with GPU acceleration.

**Sources:** [README.md:246-276](), [Chatterbox_TTS_Colab_Demo.ipynb:1-129]()

## Colab Deployment Architecture

The following diagram illustrates how the Google Colab environment integrates with the core server components:

```mermaid
flowchart TD
    subgraph "Google Colab Environment"
        ColabNotebook["Chatterbox_TTS_Colab_Demo.ipynb"]
        ColabRuntime["Colab Runtime<br/>(T4 GPU)"]
        ColabKernel["Python Kernel"]
    end
    
    subgraph "Setup Cell (Cell 1)"
        GitClone["git clone devnen/Chatterbox-TTS-Server"]
        PipInstall["pip install torch+cu121<br/>pip install chatterbox fork<br/>pip install server deps"]
        DepResolution["Dependency Resolution<br/>fastapi, uvicorn, pyyaml"]
    end
    
    subgraph "Launch Cell (Cell 2)"
        ThreadManager["threading.Thread"]
        UvicornServer["uvicorn.run()"]
        ServerApp["server.app (FastAPI)"]
        PortExpose["serve_kernel_port_as_window(8004)"]
    end
    
    subgraph "Core Server Components"
        FastAPIApp["FastAPI Application<br/>server.py"]
        TTSEngine["TTS Engine<br/>engine.py"]
        ConfigManager["YamlConfigManager<br/>config.py"]
        WebUI["Web Interface<br/>ui/index.html"]
    end
    
    ColabNotebook --> GitClone
    GitClone --> PipInstall
    PipInstall --> DepResolution
    
    ColabNotebook --> ThreadManager
    ThreadManager --> UvicornServer
    UvicornServer --> ServerApp
    ServerApp --> PortExpose
    
    ServerApp --> FastAPIApp
    FastAPIApp --> TTSEngine
    FastAPIApp --> ConfigManager
    FastAPIApp --> WebUI
    
    ColabRuntime -.-> TTSEngine
    ColabKernel --> ColabNotebook
```

**Sources:** [Chatterbox_TTS_Colab_Demo.ipynb:31-61](), [Chatterbox_TTS_Colab_Demo.ipynb:92-103]()

## Notebook Structure and Execution Flow

The Colab demo consists of two primary execution cells that handle setup and server launch:

### Cell 1: Setup and Installation

The first cell performs comprehensive environment preparation:

```mermaid
sequenceDiagram
    participant User
    participant ColabCell as "Setup Cell"
    participant FileSystem as "Colab File System"
    participant PyPI as "PyPI/GitHub"
    participant HuggingFace as "Hugging Face Hub"
    
    User->>ColabCell: Execute Cell 1
    ColabCell->>FileSystem: rm -rf Chatterbox-TTS-Server
    ColabCell->>FileSystem: pip cache purge
    ColabCell->>PyPI: git clone devnen/Chatterbox-TTS-Server
    FileSystem-->>ColabCell: Repository cloned
    
    ColabCell->>PyPI: pip install torch==2.5.1+cu121
    ColabCell->>PyPI: pip install git+https://github.com/devnen/chatterbox.git
    ColabCell->>PyPI: pip install fastapi uvicorn pyyaml
    ColabCell->>PyPI: pip install soundfile librosa safetensors
    ColabCell->>PyPI: pip install parselmouth (optional)
    
    PyPI-->>ColabCell: Dependencies installed
    ColabCell-->>User: Setup complete
```

The installation process handles dependency resolution for the Colab environment, including CUDA-enabled PyTorch and the custom `chatterbox` fork optimized for the platform.

**Sources:** [Chatterbox_TTS_Colab_Demo.ipynb:35-61]()

### Cell 2: Server Launch and Exposure

The second cell initializes the server infrastructure and exposes it through Colab's port forwarding:

```mermaid
flowchart LR
    subgraph "Server Launch Process"
        StopExisting["fuser -k 8004/tcp<br/>pkill uvicorn"]
        ClearMemory["gc.collect()"]
        DefineServer["def run_server()"]
        ImportApp["from server import app"]
        StartUvicorn["uvicorn.run(app, port=8004)"]
        CreateThread["threading.Thread(target=run_server)"]
        ExposePort["serve_kernel_port_as_window(8004)"]
    end
    
    StopExisting --> ClearMemory
    ClearMemory --> DefineServer
    DefineServer --> ImportApp
    ImportApp --> StartUvicorn
    StartUvicorn --> CreateThread
    CreateThread --> ExposePort
```

The `run_server()` function imports the FastAPI application from [server.py]() and launches it using `uvicorn.run()` with optimized settings for the Colab environment.

**Sources:** [Chatterbox_TTS_Colab_Demo.ipynb:92-103](), [Chatterbox_TTS_Colab_Demo.ipynb:107-115]()

## Integration with Core Server Components

The Colab deployment maintains full compatibility with the standard server architecture:

| Component | Colab Implementation | Standard Implementation |
|-----------|---------------------|------------------------|
| Application Entry | `uvicorn.run(app, host="0.0.0.0", port=8004)` | `python server.py` |
| Configuration | Auto-generated `config.yaml` | User-managed `config.yaml` |
| Model Cache | Colab ephemeral storage | Local HuggingFace cache |
| GPU Access | T4 GPU via CUDA | Local NVIDIA/AMD GPU |
| Port Exposure | `serve_kernel_port_as_window()` | Direct localhost access |

The server initialization follows the same pattern as local deployment, importing the FastAPI app from [server.py]() and utilizing the same configuration system through [config.py]().

**Sources:** [Chatterbox_TTS_Colab_Demo.ipynb:94-103](), [README.md:315-321]()

## Memory and Performance Optimizations

The Colab notebook implements several optimizations for the constrained cloud environment:

### Resource Management
- **Memory Clearing**: `gc.collect()` before server start to free Python memory
- **Log Level Reduction**: `log_level="warning"` and `access_log=False` to reduce memory overhead
- **Process Cleanup**: `fuser -k` and `pkill` commands to terminate existing server processes

### Dependency Optimization
- **Selective Installation**: Core dependencies only, with optional packages handled gracefully
- **CUDA Optimization**: Specific PyTorch version (`2.5.1+cu121`) for T4 GPU compatibility
- **Fork Usage**: Custom `chatterbox` fork from `devnen/chatterbox.git` for improved Colab compatibility

**Sources:** [Chatterbox_TTS_Colab_Demo.ipynb:84-88](), [Chatterbox_TTS_Colab_Demo.ipynb:96-103](), [Chatterbox_TTS_Colab_Demo.ipynb:48-49]()

## Error Handling and Recovery

The notebook implements robust error handling for common Colab environment issues:

```mermaid
flowchart TD
    subgraph "Error Recovery Mechanisms"
        PipFail["pip install failure"]
        ParseImport["parselmouth import error"]
        ServerCrash["uvicorn server crash"]
        MemoryError["CUDA OOM error"]
    end
    
    subgraph "Recovery Actions"
        SkipOptional["Skip optional packages"]
        ContinueWithoutParse["Continue without parselmouth"]
        RestartCell["Re-run Cell 2"]
        ReduceText["Use shorter text inputs"]
    end
    
    PipFail --> SkipOptional
    ParseImport --> ContinueWithoutParse
    ServerCrash --> RestartCell
    MemoryError --> ReduceText
```

The installation process includes fallback handling for optional dependencies like `parselmouth`, allowing the server to function even if some packages fail to install.

**Sources:** [Chatterbox_TTS_Colab_Demo.ipynb:59-60](), [Chatterbox_TTS_Colab_Demo.ipynb:117-120]()

## Usage Guidelines and Limitations

### Recommended Usage Patterns
- **Text Length**: Keep inputs under 500 characters to prevent memory issues
- **Sequential Processing**: Wait for each generation to complete before starting another
- **Session Management**: Re-run Cell 2 if the server becomes unresponsive

### Colab Environment Constraints
- **Session Timeout**: Free tier sessions may timeout after inactivity
- **Resource Limits**: T4 GPU memory limitations affect maximum text length
- **Ephemeral Storage**: Models are re-downloaded when the runtime restarts

**Sources:** [Chatterbox_TTS_Colab_Demo.ipynb:117-120](), [README.md:270-272]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dockerfile
- Dockerfile.rocm
- docker-compose-rocm.yml
- docker-compose.yml

</details>



This document covers the various deployment strategies and containerization options available for the Chatterbox TTS Server. It provides an overview of the different environments supported (NVIDIA GPU, AMD ROCm, local development) and the key configuration considerations for each deployment method.

For detailed Docker-specific instructions, see [Docker Deployment](#3.1). For setting up a local development environment, see [Local Development Setup](#3.2). For cloud-based deployment using Google Colab, see [Quick Start with Google Colab](#2.2).

## Deployment Strategy Overview

The Chatterbox TTS Server supports multiple deployment strategies to accommodate different hardware configurations and use cases:

| Deployment Type | Use Case | GPU Support | Container Base |
|-----------------|----------|-------------|----------------|
| NVIDIA Docker | Production with NVIDIA GPUs | CUDA 12.8.1 | `nvidia/cuda:12.8.1-runtime-ubuntu22.04` |
| ROCm Docker | Production with AMD GPUs | ROCm Platform | `rocm/dev-ubuntu-22.04:latest` |
| Local Development | Development and testing | CPU/Optional GPU | Native Python environment |
| Google Colab | Quick demos and testing | T4/V100 GPUs | Colab runtime environment |

## Deployment Architecture

```mermaid
graph TB
    subgraph "Deployment Options"
        NvidiaDocker["NVIDIA Docker<br/>docker-compose.yml"]
        ROCmDocker["ROCm Docker<br/>docker-compose-rocm.yml"]
        LocalDev["Local Development<br/>python server.py"]
        ColabDemo["Google Colab<br/>Chatterbox_TTS_Colab_Demo.ipynb"]
    end
    
    subgraph "Container Images"
        NvidiaImage["Dockerfile<br/>nvidia/cuda:12.8.1-runtime"]
        ROCmImage["Dockerfile.rocm<br/>rocm/dev-ubuntu-22.04"]
    end
    
    subgraph "Dependency Sets"
        BaseReqs["requirements.txt<br/>Core dependencies"]
        NvidiaReqs["requirements-nvidia.txt<br/>CUDA dependencies"]
        ROCmReqs["requirements-rocm.txt<br/>ROCm dependencies"]
    end
    
    subgraph "Application Core"
        ServerPy["server.py<br/>FastAPI Application"]
        ConfigYaml["config.yaml<br/>Configuration File"]
    end
    
    subgraph "Persistent Data"
        VoicesVol["./voices<br/>Predefined voices"]
        RefAudioVol["./reference_audio<br/>Cloning samples"]
        OutputsVol["./outputs<br/>Generated audio"]
        LogsVol["./logs<br/>Application logs"]
        HfCacheVol["hf_cache<br/>Model cache volume"]
    end
    
    NvidiaDocker --> NvidiaImage
    ROCmDocker --> ROCmImage
    LocalDev --> BaseReqs
    
    NvidiaImage --> BaseReqs
    NvidiaImage --> NvidiaReqs
    ROCmImage --> ROCmReqs
    
    NvidiaDocker --> ServerPy
    ROCmDocker --> ServerPy
    LocalDev --> ServerPy
    ColabDemo --> ServerPy
    
    ServerPy --> ConfigYaml
    
    NvidiaDocker -.-> VoicesVol
    NvidiaDocker -.-> RefAudioVol
    NvidiaDocker -.-> OutputsVol
    NvidiaDocker -.-> LogsVol
    NvidiaDocker -.-> HfCacheVol
    
    ROCmDocker -.-> VoicesVol
    ROCmDocker -.-> RefAudioVol
    ROCmDocker -.-> OutputsVol
    ROCmDocker -.-> LogsVol
    ROCmDocker -.-> HfCacheVol
```

Sources: [docker-compose.yml:1-52](), [docker-compose-rocm.yml:1-50](), [Dockerfile:1-53](), [Dockerfile.rocm:1-46]()

## Container Configuration Comparison

The deployment system uses different container configurations optimized for specific GPU architectures:

### NVIDIA GPU Configuration

The NVIDIA deployment uses a multi-method GPU access approach with fallback options:

```mermaid
graph LR
    subgraph "NVIDIA GPU Access Methods"
        ModernGPU["deploy.resources.reservations<br/>Modern Docker Compose"]
        LegacyGPU["runtime: nvidia<br/>Legacy Docker Compose"]
    end
    
    subgraph "Environment Variables"
        NvidiaVisible["NVIDIA_VISIBLE_DEVICES=all"]
        NvidiaCapabilities["NVIDIA_DRIVER_CAPABILITIES=compute,utility"]
        HfTransfer["HF_HUB_ENABLE_HF_TRANSFER=1"]
    end
    
    subgraph "GPU Resources"
        GPUCount["count: 1"]
        GPUDriver["driver: nvidia"]
        GPUCapabilities["capabilities: [gpu]"]
    end
    
    ModernGPU --> GPUCount
    ModernGPU --> GPUDriver
    ModernGPU --> GPUCapabilities
    
    ModernGPU -.->|"CDI issues"| LegacyGPU
    
    NvidiaVisible --> GPUAccess["GPU Access"]
    NvidiaCapabilities --> GPUAccess
    HfTransfer --> ModelDownload["Faster Downloads"]
```

Sources: [docker-compose.yml:24-47]()

### ROCm GPU Configuration

The ROCm deployment provides comprehensive AMD GPU access with device-level permissions:

```mermaid
graph LR
    subgraph "ROCm Device Access"
        KfdDevice["/dev/kfd<br/>Kernel Fusion Driver"]
        DriDevice["/dev/dri<br/>Direct Rendering Infrastructure"]
    end
    
    subgraph "System Permissions"
        VideoGroup["group_add: video"]
        RenderGroup["group_add: render"]
        IpcHost["ipc: host"]
        ShmSize["shm_size: 8g"]
        SeccompOff["seccomp=unconfined"]
    end
    
    subgraph "Optional Enhanced Access"
        PrivilegedMode["privileged: true"]
        SysPtrace["SYS_PTRACE capability"]
        DevMem["/dev/mem access"]
    end
    
    KfdDevice --> AMDGPUAccess["AMD GPU Access"]
    DriDevice --> AMDGPUAccess
    
    VideoGroup --> SystemPerms["System Permissions"]
    RenderGroup --> SystemPerms
    IpcHost --> SystemPerms
    ShmSize --> SystemPerms
    SeccompOff --> SystemPerms
    
    PrivilegedMode -.->|"Troubleshooting"| EnhancedAccess["Enhanced Access"]
    SysPtrace -.->|"Troubleshooting"| EnhancedAccess
    DevMem -.->|"Troubleshooting"| EnhancedAccess
```

Sources: [docker-compose-rocm.yml:20-47]()

## Volume Mount Strategy

Both container deployments use a consistent volume mounting strategy for data persistence:

| Local Path | Container Path | Purpose | Volume Type |
|------------|----------------|---------|-------------|
| `./config.yaml` | `/app/config.yaml` | Configuration persistence | Bind mount |
| `./voices` | `/app/voices` | Predefined voice assets | Bind mount |
| `./reference_audio` | `/app/reference_audio` | Voice cloning samples | Bind mount |
| `./outputs` | `/app/outputs` | Generated audio files | Bind mount |
| `./logs` | `/app/logs` | Application logs | Bind mount |
| `hf_cache` | `/app/hf_cache` | Hugging Face model cache | Named volume |

The named volume `hf_cache` persists across container rebuilds, preventing model re-downloads and improving startup performance.

Sources: [docker-compose.yml:14-22](), [docker-compose-rocm.yml:11-18]()

## Environment Configuration

### Runtime Build Arguments

The Dockerfile supports conditional dependency installation through build arguments:

```mermaid
graph TD
    subgraph "Build Process"
        BuildArg["ARG RUNTIME=nvidia"]
        BaseInstall["pip install requirements.txt"]
        ConditionalCheck["if RUNTIME == nvidia"]
        NvidiaInstall["pip install requirements-nvidia.txt"]
    end
    
    subgraph "Environment Setup"
        PythonEnv["PYTHONDONTWRITEBYTECODE=1<br/>PYTHONUNBUFFERED=1"]
        HfHome["HF_HOME=/app/hf_cache"]
        DebianFE["DEBIAN_FRONTEND=noninteractive"]
    end
    
    BuildArg --> ConditionalCheck
    BaseInstall --> ConditionalCheck
    ConditionalCheck -->|"Yes"| NvidiaInstall
    ConditionalCheck -->|"No"| SkipNvidia["Skip NVIDIA deps"]
    
    PythonEnv --> OptimizedRuntime["Optimized Runtime"]
    HfHome --> CacheLocation["Cache Location"]
    DebianFE --> SilentInstall["Silent Install"]
```

Sources: [Dockerfile:3-42]()

### Port and Service Configuration

The deployment configuration uses environment variable substitution for flexible port assignment:

- Default port: `8004`
- Environment override: `PORT` variable
- Docker Compose syntax: `"${PORT:-8004}:8004"`

The application exposes the FastAPI server on the configured port and automatically starts via the CMD instruction `python3 server.py`.

Sources: [docker-compose.yml:12](), [docker-compose-rocm.yml:9](), [Dockerfile:50-53](), [Dockerfile.rocm:43-46]()

## GPU Version Compatibility

### ROCm GPU Override

For unsupported AMD GPUs, the ROCm deployment supports manual GPU architecture specification:

| GPU Series | HSA Override Value | Example Command |
|------------|-------------------|-----------------|
| RX 5000/6000 | `10.3.0` | `HSA_OVERRIDE_GFX_VERSION=10.3.0 docker compose -f docker-compose-rocm.yml up` |
| RX 7000 | `11.0.0` | `HSA_OVERRIDE_GFX_VERSION=11.0.0 docker compose -f docker-compose-rocm.yml up` |
| Vega | `9.0.6` | `HSA_OVERRIDE_GFX_VERSION=9.0.6 docker compose -f docker-compose-rocm.yml up` |

Sources: [docker-compose-rocm.yml:45-47]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dockerfile
- Dockerfile.rocm
- docker-compose-rocm.yml
- docker-compose.yml

</details>



This document covers Docker-based deployment of the Chatterbox TTS Server, including containerization options for NVIDIA GPU and AMD ROCm acceleration. It details the Docker Compose configurations, Dockerfile implementations, volume management, and environment setup required for production deployments.

For local development setup without Docker, see [Local Development Setup](#3.2). For installation dependencies and requirements, see [Installation and Dependencies](#2.1).

## Deployment Architecture Overview

The Chatterbox TTS Server supports three primary Docker deployment configurations, each optimized for different hardware acceleration platforms:

```mermaid
graph TB
    subgraph "Docker Deployment Options"
        NvidiaPath["NVIDIA GPU Path"]
        RocmPath["AMD ROCm Path"] 
        CpuPath["CPU-Only Path"]
    end
    
    subgraph "NVIDIA Configuration"
        DockerComposeNV["docker-compose.yml"]
        DockerfileNV["Dockerfile"]
        ReqNvidia["requirements-nvidia.txt"]
    end
    
    subgraph "ROCm Configuration"  
        DockerComposeROCm["docker-compose-rocm.yml"]
        DockerfileROCm["Dockerfile.rocm"]
        ReqROCm["requirements-rocm.txt"]
    end
    
    subgraph "Common Components"
        BaseRequirements["requirements.txt"]
        ConfigYaml["config.yaml"]
        VolumeData["Persistent Volumes"]
        ServerPy["server.py"]
    end
    
    NvidiaPath --> DockerComposeNV
    NvidiaPath --> DockerfileNV
    NvidiaPath --> ReqNvidia
    
    RocmPath --> DockerComposeROCm  
    RocmPath --> DockerfileROCm
    RocmPath --> ReqROCm
    
    CpuPath --> DockerComposeNV
    CpuPath --> DockerfileNV
    
    DockerComposeNV --> ConfigYaml
    DockerComposeROCm --> ConfigYaml
    DockerfileNV --> BaseRequirements
    DockerfileROCm --> BaseRequirements
    
    ConfigYaml --> VolumeData
    VolumeData --> ServerPy
```

**Sources:** [docker-compose.yml:1-52](), [docker-compose-rocm.yml:1-50](), [Dockerfile:1-53](), [Dockerfile.rocm:1-46]()

## NVIDIA GPU Deployment

### Docker Compose Configuration

The primary deployment method uses `docker-compose.yml` with NVIDIA GPU support through two alternative GPU access methods:

```mermaid
graph LR
    subgraph "GPU Access Methods"
        ModernDeploy["deploy.resources.reservations"]
        LegacyRuntime["runtime: nvidia"]
    end
    
    subgraph "Service Configuration"
        ChatterboxService["chatterbox-tts-server"]
        BuildArgs["build.args.RUNTIME=nvidia"]
        PortMapping["ports: 8004:8004"]
    end
    
    subgraph "Volume Mounts"
        ConfigMount["./config.yaml:/app/config.yaml"]
        VoicesMount["./voices:/app/voices"] 
        RefAudioMount["./reference_audio:/app/reference_audio"]
        OutputsMount["./outputs:/app/outputs"]
        LogsMount["./logs:/app/logs"]
        HfCacheVolume["hf_cache:/app/hf_cache"]
    end
    
    subgraph "Environment Variables"
        HfTransfer["HF_HUB_ENABLE_HF_TRANSFER=1"]
        NvidiaDevices["NVIDIA_VISIBLE_DEVICES=all"]
        NvidiaCapabilities["NVIDIA_DRIVER_CAPABILITIES=compute,utility"]
    end
    
    ChatterboxService --> BuildArgs
    ChatterboxService --> PortMapping
    ChatterboxService --> ModernDeploy
    ChatterboxService --> ConfigMount
    ChatterboxService --> VoicesMount
    ChatterboxService --> RefAudioMount
    ChatterboxService --> OutputsMount
    ChatterboxService --> LogsMount
    ChatterboxService --> HfCacheVolume
    ChatterboxService --> HfTransfer
    ChatterboxService --> NvidiaDevices
    ChatterboxService --> NvidiaCapabilities
```

The modern GPU access method uses the `deploy` section with device reservations [docker-compose.yml:30-36](), while the legacy method uses `runtime: nvidia` [docker-compose.yml:39](). The build argument `RUNTIME=nvidia` [docker-compose.yml:8]() controls conditional installation of NVIDIA-specific dependencies.

**Sources:** [docker-compose.yml:4-48]()

### NVIDIA Dockerfile Implementation

The `Dockerfile` supports both NVIDIA and CPU-only deployments through the `RUNTIME` build argument:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| Base Image | `nvidia/cuda:12.8.1-runtime-ubuntu22.04` | CUDA 12.8.1 runtime environment |
| Build Arg | `ARG RUNTIME=nvidia` | Controls conditional dependency installation |
| System Deps | `libsndfile1`, `ffmpeg`, `python3-dev` | Audio processing and Python development |
| Python Deps | `requirements.txt` + conditional `requirements-nvidia.txt` | Base and GPU-specific packages |
| Working Dir | `/app` | Application root directory |
| Exposed Port | `8004` | FastAPI server port |

The conditional installation logic [Dockerfile:40-42]() installs NVIDIA-specific dependencies only when `RUNTIME=nvidia` is specified during build.

**Sources:** [Dockerfile:1-53]()

## AMD ROCm Deployment

### ROCm Docker Compose Configuration

The `docker-compose-rocm.yml` provides AMD GPU acceleration through ROCm platform integration:

```mermaid
graph TB
    subgraph "ROCm Service Definition"
        RocmService["chatterbox-tts-server"]
        RocmDockerfile["dockerfile: Dockerfile.rocm"]
        RocmPorts["ports: 8004:8004"]
    end
    
    subgraph "ROCm Device Access"
        DeviceKfd["/dev/kfd"]
        DeviceDri["/dev/dri"]
        GroupVideo["group_add: video"]
        GroupRender["group_add: render"] 
        IpcHost["ipc: host"]
        ShmSize["shm_size: 8g"]
        SeccompOpt["seccomp=unconfined"]
    end
    
    subgraph "Optional Enhanced Access"
        PrivilegedMode["privileged: true"]
        SysPtrace["SYS_PTRACE"]
        DevMem["/dev/mem"]
    end
    
    subgraph "ROCm Environment"
        HsaOverride["HSA_OVERRIDE_GFX_VERSION"]
        HfEnable["HF_HUB_ENABLE_HF_TRANSFER=1"]
    end
    
    RocmService --> RocmDockerfile
    RocmService --> RocmPorts
    RocmService --> DeviceKfd
    RocmService --> DeviceDri
    RocmService --> GroupVideo
    RocmService --> GroupRender
    RocmService --> IpcHost
    RocmService --> ShmSize
    RocmService --> SeccompOpt
    RocmService --> HfEnable
    
    DeviceKfd -.-> PrivilegedMode
    DeviceDri -.-> SysPtrace  
    ShmSize -.-> DevMem
    HfEnable -.-> HsaOverride
```

The standard ROCm access configuration [docker-compose-rocm.yml:22-31]() provides device access through `/dev/kfd` and `/dev/dri` with appropriate group memberships. Enhanced access options [docker-compose-rocm.yml:35-39]() are available for troubleshooting GPU access issues.

**Sources:** [docker-compose-rocm.yml:20-47]()

### ROCm Dockerfile Implementation

The `Dockerfile.rocm` uses the ROCm development base image with streamlined dependency management:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| Base Image | `rocm/dev-ubuntu-22.04:latest` | Complete ROCm development environment |
| Requirements | `requirements-rocm.txt` | ROCm-specific PyTorch and dependencies |
| System Deps | Same as NVIDIA Dockerfile | Audio processing libraries |
| HF_HOME | `/app/hf_cache` | Hugging Face model cache location |

The ROCm Dockerfile [Dockerfile.rocm:30]() directly copies `requirements-rocm.txt` as the primary requirements file, eliminating conditional installation logic.

**Sources:** [Dockerfile.rocm:1-46]()

## Volume Management and Persistence

### Persistent Data Strategy

Both deployment configurations implement identical volume mounting strategies for data persistence:

```mermaid
graph LR
    subgraph "Host Filesystem"
        HostConfig["./config.yaml"]
        HostVoices["./voices/"]
        HostRefAudio["./reference_audio/"]
        HostOutputs["./outputs/"]
        HostLogs["./logs/"]
    end
    
    subgraph "Container Filesystem"
        ContainerConfig["/app/config.yaml"]
        ContainerVoices["/app/voices"]
        ContainerRefAudio["/app/reference_audio"] 
        ContainerOutputs["/app/outputs"]
        ContainerLogs["/app/logs"]
        ContainerHfCache["/app/hf_cache"]
    end
    
    subgraph "Named Volumes"
        HfCacheVolume["hf_cache"]
    end
    
    HostConfig --> ContainerConfig
    HostVoices --> ContainerVoices
    HostRefAudio --> ContainerRefAudio
    HostOutputs --> ContainerOutputs
    HostLogs --> ContainerLogs
    HfCacheVolume --> ContainerHfCache
```

| Volume Type | Host Path | Container Path | Purpose |
|-------------|-----------|----------------|---------|
| Bind Mount | `./config.yaml` | `/app/config.yaml` | Configuration persistence |
| Bind Mount | `./voices` | `/app/voices` | Predefined voice assets |
| Bind Mount | `./reference_audio` | `/app/reference_audio` | Voice cloning samples |
| Bind Mount | `./outputs` | `/app/outputs` | Generated audio files |
| Bind Mount | `./logs` | `/app/logs` | Application logs |
| Named Volume | `hf_cache` | `/app/hf_cache` | Hugging Face model cache |

The named volume `hf_cache` [docker-compose.yml:22]() persists across container rebuilds while bind mounts provide direct host filesystem access for user data.

**Sources:** [docker-compose.yml:14-22](), [docker-compose-rocm.yml:11-18]()

## Environment Configuration

### Runtime Environment Variables

The deployment configurations define environment variables for optimal performance and functionality:

| Variable | NVIDIA Value | ROCm Value | Purpose |
|----------|--------------|------------|---------|
| `HF_HUB_ENABLE_HF_TRANSFER` | `1` | `1` | Accelerated Hugging Face downloads |
| `NVIDIA_VISIBLE_DEVICES` | `all` | N/A | GPU device visibility |
| `NVIDIA_DRIVER_CAPABILITIES` | `compute,utility` | N/A | NVIDIA driver access |
| `HSA_OVERRIDE_GFX_VERSION` | N/A | User-defined | ROCm GPU compatibility override |

The `HSA_OVERRIDE_GFX_VERSION` variable [docker-compose-rocm.yml:45-47]() enables compatibility with unsupported AMD GPUs by overriding the graphics version detection.

**Sources:** [docker-compose.yml:42-47](), [docker-compose-rocm.yml:42-47]()

### Port Configuration

Both deployments expose port `8004` with environment variable override support:

```yaml
ports:
  - "${PORT:-8004}:8004"
```

The `PORT` environment variable allows runtime port customization while defaulting to `8004` [docker-compose.yml:12]().

**Sources:** [docker-compose.yml:11-12](), [docker-compose-rocm.yml:8-9]()

## Deployment Commands

### NVIDIA GPU Deployment

```bash
# Standard deployment
docker compose up -d

# Custom port
PORT=8080 docker compose up -d

# CPU-only mode (modify build args)
docker compose build --build-arg RUNTIME=cpu
docker compose up -d
```

### AMD ROCm Deployment

```bash
# Standard ROCm deployment
docker compose -f docker-compose-rocm.yml up -d

# With GPU compatibility override
HSA_OVERRIDE_GFX_VERSION=10.3.0 docker compose -f docker-compose-rocm.yml up -d
```

### Troubleshooting GPU Access

For NVIDIA GPU access issues, the configuration provides fallback options [docker-compose.yml:26-39](). For ROCm access issues, enhanced privileges can be enabled [docker-compose-rocm.yml:33-39]().

**Sources:** [docker-compose.yml:26-39](), [docker-compose-rocm.yml:33-47]()

---

# Page: Local Development Setup

# Local Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config.py
- config.yaml
- requirements.txt
- server.py

</details>



This document covers setting up the Chatterbox TTS Server for local development on your machine. It focuses on CPU-only deployment for development and testing purposes. For production Docker deployments, see [Docker Deployment](#3.1). For cloud-based setup, see [Quick Start with Google Colab](#2.2).

## Prerequisites

Before setting up the local development environment, ensure you have the following installed:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | 3.8+ | Core runtime environment |
| pip | Latest | Package management |
| Git | Any recent version | Repository cloning |
| FFmpeg | Any recent version | Audio processing support |
| libsndfile | System library | Required by `soundfile` package |

### System Dependencies

The TTS server requires several system-level audio libraries:

```bash
# Ubuntu/Debian
sudo apt-get install ffmpeg libsndfile1

# macOS (with Homebrew)
brew install ffmpeg libsndfile

# Windows
# Download FFmpeg from https://ffmpeg.org/
# libsndfile is typically included with Python audio packages
```

Sources: [requirements.txt:62-64]()

## Environment Setup

### Virtual Environment Creation

Create an isolated Python environment to avoid dependency conflicts:

```bash
# Create virtual environment
python -m venv chatterbox-dev

# Activate virtual environment
# Linux/macOS:
source chatterbox-dev/bin/activate
# Windows:
chatterbox-dev\Scripts\activate

# Upgrade pip
pip install --upgrade pip
```

### Repository Setup

Clone the repository and navigate to the project directory:

```bash
git clone https://github.com/devnen/Chatterbox-TTS-Server.git
cd Chatterbox-TTS-Server
```

## Dependencies Installation

The local development setup uses CPU-only PyTorch installation for broader compatibility:

### Local Development Dependencies Flow

```mermaid
flowchart TD
    A["requirements.txt"] --> B["pip install -r requirements.txt"]
    B --> C["torch==2.6.0<br/>(CPU-only)"]
    B --> D["fastapi + uvicorn<br/>(Web Framework)"]
    B --> E["chatterbox-tts<br/>(from GitHub)"]
    B --> F["Audio Libraries<br/>(librosa, soundfile, pydub)"]
    B --> G["Configuration<br/>(PyYAML, watchdog)"]
    
    C --> H["PyTorch CPU Index<br/>--extra-index-url"]
    E --> I["ResembleAI/chatterbox<br/>git+https://github.com/..."]
    F --> J["System Dependencies<br/>(libsndfile, FFmpeg)"]
    
    style A fill:#f9f9f9
    style H fill:#e1f5fe
    style I fill:#f3e5f5
```

### Installation Command

```bash
pip install -r requirements.txt
```

This installs all necessary dependencies including:
- **PyTorch CPU-only**: Deep learning framework without GPU dependencies
- **Chatterbox TTS**: Core TTS engine from ResembleAI repository
- **FastAPI + Uvicorn**: Web framework and ASGI server
- **Audio Processing**: `librosa`, `soundfile`, `pydub`, `audiotsm`
- **Configuration**: `PyYAML`, `watchdog` for file monitoring

Sources: [requirements.txt:7-65]()

## Configuration Setup

The configuration system uses a YAML-based approach with the `YamlConfigManager` class:

### Configuration Management Architecture

```mermaid
flowchart LR
    A["DEFAULT_CONFIG<br/>(Hardcoded)"] --> D["YamlConfigManager"]
    B["config.yaml<br/>(File-based)"] --> D
    C["Environment Variables<br/>(Runtime)"] --> D
    
    D --> E["get_host()"]
    D --> F["get_port()"]
    D --> G["get_tts_device()"]
    D --> H["get_predefined_voices_path()"]
    
    D --> I["update_and_save()"]
    D --> J["reset_and_save()"]
    
    E --> K["server.py<br/>uvicorn.run()"]
    F --> K
    G --> L["engine.py<br/>TTS Processing"]
    H --> M["utils.py<br/>Voice Management"]
    
    style D fill:#f9f9f9
    style K fill:#e1f5fe
    style L fill:#f3e5f5
```

### Initial Configuration

On first run, the system automatically creates `config.yaml` with default values:

| Configuration Section | Key Settings | Default Values |
|----------------------|--------------|----------------|
| `server` | `host`, `port` | `0.0.0.0:8000` |
| `tts_engine` | `device`, `predefined_voices_path` | `auto`, `voices/` |
| `paths` | `model_cache`, `output` | `model_cache/`, `outputs/` |
| `generation_defaults` | `temperature`, `exaggeration` | `0.8`, `0.5` |

The `YamlConfigManager` automatically resolves device settings from `"auto"` to `"cpu"` for local development.

Sources: [config.py:37-106](), [config.py:682-684]()

## Directory Structure Setup

The application automatically creates necessary directories on startup through the `lifespan` function:

### Development Directory Layout

```mermaid
graph TD
    A["Project Root"] --> B["server.py<br/>(Main Application)"]
    A --> C["config.yaml<br/>(Generated)"]
    A --> D["requirements.txt"]
    
    A --> E["ui/<br/>(Web Interface)"]
    E --> E1["index.html"]
    E --> E2["script.js"]
    E --> E3["presets.yaml"]
    
    A --> F["voices/<br/>(Predefined Voices)"]
    A --> G["reference_audio/<br/>(Voice Cloning)"]
    A --> H["outputs/<br/>(Generated Audio)"]
    A --> I["logs/<br/>(Server Logs)"]
    A --> J["model_cache/<br/>(Hugging Face Cache)"]
    
    B --> K["FastAPI App<br/>lifespan()"]
    K --> L["Path Creation<br/>paths_to_ensure"]
    L --> F
    L --> G
    L --> H
    L --> I
    L --> J
    
    style K fill:#f9f9f9
    style L fill:#e1f5fe
```

The directory creation happens in the `lifespan` function at server startup:

```python
paths_to_ensure = [
    get_output_path(),
    get_reference_audio_path(), 
    get_predefined_voices_path(),
    Path("ui"),
    config_manager.get_path("paths.model_cache", "./model_cache", ensure_absolute=True)
]
```

Sources: [server.py:140-151](), [config.py:109-128]()

## Running the Server Locally

### Direct Python Execution

The simplest way to run the server for development:

```bash
python server.py
```

This executes the `__main__` block which starts `uvicorn` with development-friendly settings:

### Local Server Startup Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Main as "server.py __main__"
    participant Config as "config_manager"
    participant Uvicorn as "uvicorn.run()"
    participant FastAPI as "FastAPI App"
    participant Engine as "TTS Engine"
    
    Dev->>Main: "python server.py"
    Main->>Config: "get_host(), get_port()"
    Config-->>Main: "0.0.0.0:8000"
    Main->>Uvicorn: "uvicorn.run('server:app')"
    
    Uvicorn->>FastAPI: "Initialize lifespan"
    FastAPI->>Config: "Create directories"
    FastAPI->>Engine: "load_model()"
    Engine-->>FastAPI: "Model loaded"
    FastAPI->>Dev: "Server ready at http://localhost:8000"
    
    Note over Dev,Engine: "Browser opens automatically"
```

### Server Configuration

The development server runs with these settings:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `host` | From `config.yaml` (default: `0.0.0.0`) | Listen address |
| `port` | From `config.yaml` (default: `8000`) | Listen port |
| `workers` | `1` | Single worker for development |
| `reload` | `False` | Disable auto-reload |
| `log_level` | `"info"` | Logging verbosity |

Sources: [server.py:953-972]()

## Development Workflow

### Model Loading and Caching

On first startup, the system downloads the ChatterboxTTS model from Hugging Face:

1. **Model Resolution**: `get_model_repo_id()` returns `"ResembleAI/chatterbox"`
2. **Cache Location**: Models stored in `model_cache/` directory
3. **Device Selection**: Automatic CPU device detection via `_detect_best_device()`

### Configuration Hot-Reloading

The configuration system supports runtime updates through API endpoints:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/save_settings` | POST | Update configuration values |
| `/reset_settings` | POST | Reset to defaults |
| `/restart_server` | POST | Trigger server restart |

### Development Features

1. **Automatic Browser Opening**: Server opens web UI automatically via `_delayed_browser_open()`
2. **File Monitoring**: `watchdog` library monitors configuration changes
3. **Logging**: Rotating log files in `logs/tts_server.log`
4. **Hot Configuration**: Changes saved to `config.yaml` without restart

### Voice Asset Management

For development testing, place voice files in:
- **Predefined voices**: `voices/` directory (`.wav`, `.mp3`)
- **Reference audio**: `reference_audio/` directory (for voice cloning)

The `utils.get_predefined_voices()` and `utils.get_valid_reference_files()` functions automatically scan these directories.

Sources: [server.py:107-131](), [server.py:240-288](), [config.py:229-255]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config.py
- config.yaml
- engine.py
- server.py
- utils.py

</details>



This document provides an architectural overview of the four primary components that form the Chatterbox TTS Server's foundation: the FastAPI server, TTS engine, configuration system, and utilities module. These components work together to provide text-to-speech generation through both web interface and API endpoints.

For detailed implementation specifics of each component, see [FastAPI Server](#4.1), [TTS Engine](#4.2), [Configuration System](#4.3), and [Utilities and Processing](#4.4). For information about deployment and setup, see [Deployment](#3).

## System Architecture Overview

**Core Component Module Structure**
```mermaid
graph TB
    subgraph "Core Application Layer"
        serverPy["server.py<br/>FastAPI Application"]
        enginePy["engine.py<br/>TTS Model Interface"]
        configPy["config.py<br/>Configuration Manager"]
        utilsPy["utils.py<br/>Processing Utilities"]
    end
    
    subgraph "External Dependencies"
        ChatterboxTTS["ChatterboxTTS<br/>from chatterbox.tts"]
        FastAPI["FastAPI Framework"]
        PyTorch["PyTorch<br/>torch"]
        ConfigYAML["config.yaml<br/>Settings File"]
    end
    
    subgraph "Data Directories"
        voicesDir["voices/<br/>Predefined Voices"]
        refAudioDir["reference_audio/<br/>Voice Cloning"]
        outputsDir["outputs/<br/>Generated Audio"]
        modelCache["model_cache/<br/>HF Model Storage"]
    end
    
    serverPy --> enginePy
    serverPy --> configPy
    serverPy --> utilsPy
    enginePy --> ChatterboxTTS
    enginePy --> configPy
    configPy --> ConfigYAML
    utilsPy --> configPy
    serverPy --> FastAPI
    enginePy --> PyTorch
    
    configPy -.-> voicesDir
    configPy -.-> refAudioDir
    configPy -.-> outputsDir
    configPy -.-> modelCache
```

Sources: [server.py:1-973](), [engine.py:1-231](), [config.py:1-887](), [utils.py:1-1296]()

## Component Interaction Flow

**Request Processing and Component Coordination**
```mermaid
sequenceDiagram
    participant Client
    participant app as "FastAPI app"
    participant config_manager as "config_manager<br/>YamlConfigManager"
    participant engine as "engine module"
    participant chatterbox_model as "chatterbox_model<br/>ChatterboxTTS"
    participant utils as "utils module"
    
    Note over Client,utils: TTS Generation Request Flow
    
    Client->>app: "POST /tts"
    app->>config_manager: "get_predefined_voices_path()"
    config_manager-->>app: "Path object"
    
    app->>engine: "MODEL_LOADED check"
    engine-->>app: "boolean status"
    
    alt Model Not Loaded
        app->>engine: "load_model()"
        engine->>config_manager: "get_string('tts_engine.device')"
        engine->>chatterbox_model: "ChatterboxTTS.from_pretrained()"
        engine-->>app: "load success"
    end
    
    app->>utils: "chunk_text_by_sentences()"
    utils-->>app: "List[str] chunks"
    
    loop For each chunk
        app->>engine: "synthesize(text, audio_prompt_path, params)"
        engine->>chatterbox_model: "generate()"
        chatterbox_model-->>engine: "torch.Tensor, sample_rate"
        engine-->>app: "audio_tensor, sr"
        
        app->>utils: "apply_speed_factor()"
        utils-->>app: "modified tensor"
    end
    
    app->>utils: "encode_audio()"
    utils-->>app: "bytes"
    app-->>Client: "StreamingResponse"
```

Sources: [server.py:603-871](), [engine.py:63-166](), [engine.py:168-228](), [utils.py:476-573]()

## FastAPI Server Component

The `server.py` module serves as the application's main orchestrator, implementing the FastAPI application instance and coordinating between all other components. Key responsibilities include:

| Functionality | Implementation | Key Endpoints |
|---------------|----------------|---------------|
| HTTP Server | `app = FastAPI()` | `/`, `/docs` |
| TTS Generation | `custom_tts_endpoint()` | `/tts`, `/v1/audio/speech` |
| Configuration | `save_settings_endpoint()` | `/save_settings`, `/reset_settings` |
| File Management | `upload_reference_audio_endpoint()` | `/upload_reference`, `/upload_predefined_voice` |
| UI Data | `get_ui_initial_data()` | `/api/ui/initial-data` |

The server manages application lifecycle through the `lifespan()` context manager and coordinates model loading via the engine module during startup.

For complete server implementation details, see [FastAPI Server](#4.1).

Sources: [server.py:180-186](), [server.py:603-871](), [server.py:133-178]()

## TTS Engine Component

The `engine.py` module encapsulates all text-to-speech model operations and maintains the global model state:

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| `chatterbox_model` | Global ChatterboxTTS instance | Singleton model object |
| `MODEL_LOADED` | Load status flag | Boolean state tracking |
| `load_model()` | Model initialization | Device detection and loading |
| `synthesize()` | Audio generation | Core TTS processing |

The engine handles device detection (`cuda`/`cpu`), model loading from Hugging Face, and audio synthesis with configurable parameters like temperature, exaggeration, and CFG weight.

For detailed TTS engine implementation, see [TTS Engine](#4.2).

Sources: [engine.py:22-27](), [engine.py:63-166](), [engine.py:168-228]()

## Configuration System Component

The `config.py` module implements a robust YAML-based configuration system with the `YamlConfigManager` class:

| Feature | Implementation | Key Methods |
|---------|----------------|-------------|
| Config Loading | `load_config()` | File parsing and defaults |
| Thread Safety | `threading.Lock` | Concurrent access protection |
| Type-Safe Access | `get_string()`, `get_int()`, `get_bool()` | Typed getters |
| Updates | `update_and_save()` | Partial configuration updates |
| Path Resolution | `get_path()` | Path object handling |

The system provides a singleton `config_manager` instance accessible throughout the application and supports automatic device detection and path resolution.

For comprehensive configuration system details, see [Configuration System](#4.3).

Sources: [config.py:168-681](), [config.py:684](), [config.py:697-884]()

## Utilities and Processing Component

The `utils.py` module provides essential processing capabilities across audio, text, and file operations:

| Domain | Key Functions | Purpose |
|--------|---------------|---------|
| Audio Processing | `encode_audio()`, `apply_speed_factor()` | Format conversion, speed adjustment |
| Text Processing | `chunk_text_by_sentences()`, `split_into_sentences()` | Intelligent text segmentation |
| File Operations | `get_valid_reference_files()`, `sanitize_filename()` | File system utilities |
| Performance | `PerformanceMonitor` | Timing and profiling |

The module handles optional dependencies (`librosa`, `parselmouth`) gracefully and provides fallback implementations when advanced features are unavailable.

For complete utilities implementation coverage, see [Utilities and Processing](#4.4).

Sources: [utils.py:214-369](), [utils.py:1021-1091](), [utils.py:1094-1242](), [utils.py:1245-1296]()

## Configuration Data Flow

**Configuration Access Patterns**
```mermaid
flowchart LR
    subgraph "Configuration Sources"
        DEFAULT_CONFIG["DEFAULT_CONFIG<br/>dict"]
        configYaml["config.yaml<br/>file"]
        envVars["Environment Variables"]
    end
    
    subgraph "YamlConfigManager"
        loadConfig["load_config()"]
        getters["get_string()<br/>get_int()<br/>get_path()"]
        updateSave["update_and_save()"]
    end
    
    subgraph "Application Components"
        serverModule["server.py<br/>get_host(), get_port()"]
        engineModule["engine.py<br/>get_tts_device()"]
        utilsModule["utils.py<br/>get_reference_audio_path()"]
    end
    
    DEFAULT_CONFIG --> loadConfig
    configYaml --> loadConfig
    envVars --> loadConfig
    
    loadConfig --> getters
    getters --> serverModule
    getters --> engineModule
    getters --> utilsModule
    
    serverModule --> updateSave
    updateSave --> configYaml
```

Sources: [config.py:37-106](), [config.py:283-352](), [config.py:697-884]()

## Inter-Component Dependencies

The components maintain clear separation of concerns while enabling necessary integration:

- **Server → Engine**: Model status checking (`MODEL_LOADED`), synthesis requests (`synthesize()`)
- **Server → Config**: Path resolution, settings persistence, application configuration
- **Server → Utils**: Audio processing, file validation, text chunking
- **Engine → Config**: Device settings, model repository configuration
- **Utils → Config**: Path access for file operations

This architecture enables independent testing and modification of each component while maintaining system cohesion through well-defined interfaces.

Sources: [server.py:42-68](), [engine.py:17](), [utils.py:23]()

---

# Page: FastAPI Server

# FastAPI Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- models.py
- server.py

</details>



The FastAPI Server serves as the central HTTP interface and orchestrator for the Chatterbox TTS Server, handling all incoming requests, coordinating with the TTS engine, managing configuration, and serving the web UI. This document covers the server implementation, API endpoints, request handling, and integration patterns.

For information about the underlying TTS synthesis functionality, see [TTS Engine](#4.2). For configuration management details, see [Configuration System](#4.3). For client-side web interface functionality, see [Web Interface](#5.1).

## Application Structure

The FastAPI application is implemented in `server.py` as a single-file server with a modular design that integrates with other system components.

### Core Application Setup

```mermaid
graph TB
    subgraph "Application Lifecycle"
        lifespan["lifespan() async context manager"]
        startup["Startup: Model loading & path creation"]
        runtime["Runtime: Request handling"]
        shutdown["Shutdown: Cleanup"]
    end
    
    subgraph "FastAPI Application Components"
        app["app = FastAPI()"]
        middleware["CORSMiddleware"]
        static["StaticFiles mounting"]
        templates["Jinja2Templates"]
    end
    
    subgraph "External Integrations"
        engine_mod["engine module"]
        config_mod["config module"] 
        utils_mod["utils module"]
        models_mod["models module"]
    end
    
    lifespan --> startup
    startup --> runtime
    runtime --> shutdown
    
    app --> middleware
    app --> static
    app --> templates
    
    startup --> engine_mod
    runtime --> config_mod
    runtime --> utils_mod
    runtime --> models_mod
    
    static --> ui_path["/ui static files"]
    static --> outputs_path["/outputs generated audio"]
```

Sources: [server.py:133-178](), [server.py:181-219]()

The application uses an async context manager for lifecycle management, ensuring proper initialization of the TTS model and required directories during startup. The server automatically opens a browser window after successful initialization when running locally.

### Logging Configuration

The server implements structured logging with file rotation and multi-level output:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| `RotatingFileHandler` | Max size from config, backup count | Persistent log storage |
| `StreamHandler` | Console output | Development and debugging |
| Log levels | INFO for main, WARNING for uvicorn/watchfiles | Noise reduction |

Sources: [server.py:82-105]()

## API Endpoints

The FastAPI server exposes multiple endpoint categories, each serving specific functionality within the TTS system.

### Endpoint Categories

```mermaid
graph LR
    subgraph "TTS Generation"
        tts_custom["/tts CustomTTSRequest"]
        tts_openai["/v1/audio/speech OpenAI Compatible"]
    end
    
    subgraph "Configuration Management"
        save_settings["/save_settings"]
        reset_settings["/reset_settings"] 
        restart_server["/restart_server"]
    end
    
    subgraph "File Management"
        upload_ref["/upload_reference"]
        upload_voice["/upload_predefined_voice"]
    end
    
    subgraph "UI Support"
        root_ui["/"]
        initial_data["/api/ui/initial-data"]
        get_ref_files["/get_reference_files"]
        get_voices["/get_predefined_voices"]
    end
    
    subgraph "Static Resources"
        ui_static["/ui/*"]
        outputs_static["/outputs/*"]
    end
```

Sources: [server.py:225-572](), [server.py:576-950]()

### TTS Generation Endpoints

#### POST /tts

The primary TTS generation endpoint accepts `CustomTTSRequest` objects and returns audio streams:

**Request Processing Flow:**
```mermaid
sequenceDiagram
    participant Client
    participant FastAPI as "FastAPI /tts endpoint"
    participant Config as "config module"
    participant Utils as "utils module" 
    participant Engine as "engine module"
    
    Client->>FastAPI: "POST /tts CustomTTSRequest"
    FastAPI->>Config: "Validate voice paths & get defaults"
    Config-->>FastAPI: "Configuration values"
    
    alt "voice_mode == predefined"
        FastAPI->>Utils: "Validate predefined voice file"
    else "voice_mode == clone"
        FastAPI->>Utils: "Validate reference audio file"
    end
    
    alt "split_text == true"
        FastAPI->>Utils: "chunk_text_by_sentences()"
        Utils-->>FastAPI: "List of text chunks"
    end
    
    loop "For each text chunk"
        FastAPI->>Engine: "synthesize(text, audio_prompt_path, params)"
        Engine-->>FastAPI: "Audio tensor + sample_rate"
        FastAPI->>Utils: "apply_speed_factor() if needed"
    end
    
    FastAPI->>Utils: "Audio processing & concatenation"
    FastAPI->>Utils: "encode_audio() to output format"
    Utils-->>FastAPI: "Encoded audio bytes"
    FastAPI-->>Client: "StreamingResponse with audio"
```

Sources: [server.py:603-871]()

**Key Processing Steps:**
1. **Parameter Validation**: Voice mode validation and file path resolution
2. **Text Chunking**: Optional splitting using `utils.chunk_text_by_sentences()`
3. **Synthesis Loop**: Per-chunk audio generation via `engine.synthesize()`
4. **Audio Processing**: Speed adjustment, silence trimming, concatenation
5. **Format Encoding**: Output format conversion via `utils.encode_audio()`

#### POST /v1/audio/speech

OpenAI-compatible endpoint using `OpenAISpeechRequest` model for API compatibility:

Sources: [server.py:73-80](), [server.py:874-949]()

### Configuration Management Endpoints

| Endpoint | Purpose | Request Body | Response Model |
|----------|---------|--------------|----------------|
| `/save_settings` | Partial config updates | JSON object | `UpdateStatusResponse` |
| `/reset_settings` | Reset to defaults | None | `UpdateStatusResponse` |
| `/restart_server` | Trigger restart | None | `UpdateStatusResponse` |

Sources: [server.py:292-371]()

### File Upload Endpoints

Both upload endpoints follow similar patterns with validation and error handling:

**Upload Processing Pattern:**
```mermaid
flowchart TD
    upload_start["Upload request received"]
    validate_filename["Validate filename & sanitize"]
    check_format["Check file format (.wav/.mp3)"]
    check_exists["Check if file exists"]
    save_file["Save file to target directory"]
    validate_audio["Audio validation via utils"]
    cleanup_invalid["Delete invalid files"]
    return_response["Return upload status + file lists"]
    
    upload_start --> validate_filename
    validate_filename --> check_format
    check_format --> check_exists
    check_exists --> save_file
    save_file --> validate_audio
    validate_audio --> cleanup_invalid
    cleanup_invalid --> return_response
```

Sources: [server.py:404-570]()

## Request and Response Models

The server uses Pydantic models from `models.py` for type safety and validation:

### Core Models

| Model | Purpose | Key Fields |
|-------|---------|------------|
| `CustomTTSRequest` | TTS generation parameters | `text`, `voice_mode`, `output_format` |
| `OpenAISpeechRequest` | OpenAI compatibility | `model`, `input_`, `voice`, `response_format` |
| `UpdateStatusResponse` | Configuration update results | `message`, `restart_needed` |
| `ErrorResponse` | Standardized error format | `detail` |

Sources: [models.py:46-114]()

### Parameter Validation

The `CustomTTSRequest` model includes embedded generation parameters with validation:

- **Temperature**: Range 0.0-1.5 for randomness control
- **Exaggeration**: Range 0.25-2.0 for expressiveness  
- **CFG Weight**: Range 0.2-1.0 for guidance strength
- **Speed Factor**: Range 0.25-4.0 for playback speed
- **Chunk Size**: Range 50-500 characters for text splitting

Sources: [models.py:8-96]()

## Integration with Core Components

The FastAPI server acts as the integration hub for all system components:

### Component Integration Pattern

```mermaid
graph TB
    subgraph "FastAPI Server (server.py)"
        endpoints["API Endpoints"]
        validation["Request Validation"]
        orchestration["Request Orchestration"]
        response["Response Generation"]
    end
    
    subgraph "Core Components"
        engine["engine.load_model() / synthesize()"]
        config["config_manager.get_*() / update_and_save()"]
        utils["utils.chunk_text_by_sentences() / encode_audio()"]
        models["Pydantic request/response models"]
    end
    
    subgraph "External Resources"
        filesystem["Voice files & outputs"]
        browser["Browser auto-opening"]
        logging["Rotating log files"]
    end
    
    endpoints --> validation
    validation --> orchestration
    orchestration --> response
    
    validation --> models
    orchestration --> engine
    orchestration --> config
    orchestration --> utils
    
    orchestration --> filesystem
    response --> browser
    endpoints --> logging
```

Sources: [server.py:41-68](), [server.py:152-157]()

### Configuration Access Patterns

The server imports specific configuration getters rather than accessing the config manager directly:

```python
# Direct imports from config module
from config import (
    get_host, get_port, get_output_path,
    get_predefined_voices_path, get_reference_audio_path,
    get_gen_default_temperature, get_audio_sample_rate
)
```

Sources: [server.py:42-60]()

## Performance Monitoring and Error Handling

### Performance Monitoring

The server includes optional performance monitoring via `utils.PerformanceMonitor`:

```mermaid
flowchart LR
    request["TTS Request"] 
    monitor_start["PerformanceMonitor.record('TTS request received')"]
    param_resolve["record('Parameters and voice path resolved')"]
    text_split["record('Text split into N chunks')"] 
    engine_synth["record('Engine synthesized chunk N')"]
    processing["record('Speed factor applied', 'Audio processing')"]
    encoding["record('Final audio encoded')"]
    response["Response with performance report"]
    
    request --> monitor_start
    monitor_start --> param_resolve
    param_resolve --> text_split
    text_split --> engine_synth
    engine_synth --> processing
    processing --> encoding
    encoding --> response
```

Sources: [server.py:611-867]()

### Error Handling Patterns

The server implements comprehensive error handling with proper HTTP status codes:

| Error Type | Status Code | Handling Pattern |
|------------|-------------|------------------|
| Model not loaded | 503 | Check `engine.MODEL_LOADED` |
| Missing voice files | 404 | File existence validation |
| Invalid parameters | 400 | Pydantic validation + custom checks |
| Processing failures | 500 | Try-catch with detailed logging |

Sources: [server.py:616-621](), [server.py:633-675]()

## Static File Serving and Web UI

### Static File Mounting

The server mounts two static file directories:

| Mount Point | Directory | Purpose |
|-------------|-----------|---------|
| `/ui` | `./ui/` | Web interface assets (HTML, JS, CSS) |
| `/outputs` | Configured output path | Generated audio files |

Sources: [server.py:198-217]()

### Template Rendering

The main UI route uses Jinja2 templates for server-side rendering:

```python
@app.get("/", response_class=HTMLResponse)
async def get_web_ui(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})
```

Sources: [server.py:225-237]()

The `/api/ui/initial-data` endpoint provides all necessary data for client-side initialization, including configuration, file lists, and presets.

Sources: [server.py:241-288]()

---

# Page: TTS Engine

# TTS Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- download_model.py
- engine.py

</details>



This document covers the core TTS (Text-to-Speech) Engine component that handles model loading, device selection, and audio synthesis within the Chatterbox TTS Server. The TTS Engine serves as the primary interface between the FastAPI server and the underlying ChatterboxTTS model from Hugging Face.

For information about the FastAPI server endpoints that consume this engine, see [FastAPI Server](#4.1). For details about audio processing and post-synthesis utilities, see [Utilities and Processing](#4.4). For model configuration and cache management, see [Configuration System](#4.3).

## Component Architecture

The TTS Engine operates as a stateful singleton that manages the lifecycle of the ChatterboxTTS model and provides synthesis capabilities to the server layer.

**TTS Engine Core Components**

```mermaid
graph TD
    subgraph "engine.py Module"
        GlobalVars["chatterbox_model: ChatterboxTTS<br/>MODEL_LOADED: bool<br/>model_device: str"]
        LoadModel["load_model()"]
        Synthesize["synthesize()"]
        CudaTest["_test_cuda_functionality()"]
        SetSeed["set_seed()"]
    end
    
    subgraph "External Dependencies"
        ChatterboxTTS["ChatterboxTTS.from_pretrained()"]
        ConfigManager["config_manager"]
        TorchCuda["torch.cuda"]
        HuggingFace["Hugging Face Hub"]
    end
    
    subgraph "Model Assets"
        ModelFiles["ve.pt<br/>t3_cfg.pt<br/>s3gen.pt<br/>tokenizer.json<br/>conds.pt"]
    end
    
    LoadModel --> CudaTest
    LoadModel --> ChatterboxTTS
    LoadModel --> ConfigManager
    LoadModel --> GlobalVars
    Synthesize --> GlobalVars
    Synthesize --> SetSeed
    CudaTest --> TorchCuda
    ChatterboxTTS --> HuggingFace
    ChatterboxTTS --> ModelFiles
    
    style GlobalVars fill:#f9f9f9
    style LoadModel fill:#e8f4fd
    style Synthesize fill:#e8f4fd
```

**Sources:** [engine.py:1-231]()

## Model Loading and Device Selection

The TTS Engine implements intelligent device selection with automatic fallback capabilities. The `load_model()` function manages the entire model loading lifecycle including device detection, model instantiation, and state management.

### Device Selection Logic

```mermaid
flowchart TD
    Start["load_model() called"]
    CheckLoaded{"MODEL_LOADED == True?"}
    GetDeviceSetting["device_setting = config_manager.get_string('tts_engine.device', 'auto')"]
    
    CheckAuto{"device_setting == 'auto'?"}
    CheckCuda{"device_setting == 'cuda'?"}
    CheckCpu{"device_setting == 'cpu'?"}
    
    TestCudaAuto["_test_cuda_functionality()"]
    TestCudaCuda["_test_cuda_functionality()"]
    
    SetCudaAuto["resolved_device_str = 'cuda'"]
    SetCpuAuto["resolved_device_str = 'cpu'"]
    SetCudaCuda["resolved_device_str = 'cuda'"]
    SetCpuCuda["resolved_device_str = 'cpu'<br/>Log warning"]
    SetCpuExplicit["resolved_device_str = 'cpu'"]
    
    LoadFromPretrained["ChatterboxTTS.from_pretrained(device=model_device)"]
    UpdateGlobals["MODEL_LOADED = True<br/>chatterbox_model = loaded_model<br/>model_device = resolved_device_str"]
    
    Start --> CheckLoaded
    CheckLoaded -->|Yes| End["Return True"]
    CheckLoaded -->|No| GetDeviceSetting
    GetDeviceSetting --> CheckAuto
    
    CheckAuto -->|Yes| TestCudaAuto
    TestCudaAuto -->|Pass| SetCudaAuto
    TestCudaAuto -->|Fail| SetCpuAuto
    
    CheckAuto -->|No| CheckCuda
    CheckCuda -->|Yes| TestCudaCuda
    TestCudaCuda -->|Pass| SetCudaCuda
    TestCudaCuda -->|Fail| SetCpuCuda
    
    CheckCuda -->|No| CheckCpu
    CheckCpu -->|Yes| SetCpuExplicit
    CheckCpu -->|No| TestCudaAuto
    
    SetCudaAuto --> LoadFromPretrained
    SetCpuAuto --> LoadFromPretrained
    SetCudaCuda --> LoadFromPretrained
    SetCpuCuda --> LoadFromPretrained
    SetCpuExplicit --> LoadFromPretrained
    
    LoadFromPretrained --> UpdateGlobals
    UpdateGlobals --> End
```

The device selection process implements these key behaviors:

| Device Setting | CUDA Test Result | Final Device | Notes |
|----------------|------------------|--------------|-------|
| `auto` | Pass | `cuda` | Optimal path for GPU acceleration |
| `auto` | Fail | `cpu` | Graceful fallback |
| `cuda` | Pass | `cuda` | Explicit GPU request honored |
| `cuda` | Fail | `cpu` | Forced fallback with warning |
| `cpu` | N/A | `cpu` | Explicit CPU request |

**Sources:** [engine.py:63-166](), [engine.py:43-61](), [engine.py:81-116]()

### CUDA Functionality Testing

The `_test_cuda_functionality()` function performs actual tensor operations to verify CUDA availability beyond PyTorch's basic detection:

```python
# Test sequence from engine.py:54-56
test_tensor = torch.tensor([1.0])
test_tensor = test_tensor.cuda()  # GPU allocation
test_tensor = test_tensor.cpu()   # GPU→CPU transfer
```

This approach catches common deployment issues where `torch.cuda.is_available()` returns `True` but actual CUDA operations fail due to driver mismatches or container configuration problems.

**Sources:** [engine.py:43-61]()

## Speech Synthesis Process

The `synthesize()` function orchestrates the complete text-to-audio conversion pipeline with configurable generation parameters and optional reproducibility controls.

### Synthesis Parameters

| Parameter | Type | Purpose | Default Behavior |
|-----------|------|---------|------------------|
| `text` | `str` | Input text for synthesis | Required |
| `audio_prompt_path` | `Optional[str]` | Voice cloning reference | Uses model default voice |
| `temperature` | `float` | Generation randomness control | 0.8 |
| `exaggeration` | `float` | Expressiveness control | 0.5 |
| `cfg_weight` | `float` | Classifier-Free Guidance weight | 0.5 |
| `seed` | `int` | Reproducibility seed | 0 (random) |

### Synthesis Execution Flow

```mermaid
sequenceDiagram
    participant Caller
    participant synthesize as "synthesize()"
    participant set_seed as "set_seed()"
    participant chatterbox_model as "chatterbox_model.generate()"
    participant torch as "torch/random/numpy"
    
    Caller->>synthesize: "text, audio_prompt_path, parameters"
    
    alt seed != 0
        synthesize->>set_seed: "seed_value"
        set_seed->>torch: "torch.manual_seed(seed)"
        set_seed->>torch: "torch.cuda.manual_seed_all(seed)"
        Note over set_seed: "Global reproducibility setup"
    end
    
    synthesize->>chatterbox_model: "text, audio_prompt_path, temperature, exaggeration, cfg_weight"
    chatterbox_model-->>synthesize: "wav_tensor (CPU)"
    synthesize-->>Caller: "wav_tensor, sample_rate"
```

The synthesis process ensures that:
- Global model state is validated before generation
- Seed application affects all random number generators when reproducibility is requested
- Generated audio tensors are returned on CPU for consistent downstream processing
- The model's native sample rate is preserved and returned alongside the audio data

**Sources:** [engine.py:168-228](), [engine.py:29-41]()

## Model Management and Downloads

The TTS Engine relies on the ChatterboxTTS model from Hugging Face, which consists of multiple specialized components that can be pre-downloaded using the `download_model.py` utility script.

### Core Model Components

The ChatterboxTTS model architecture requires these essential files:

| File | Purpose | Description |
|------|---------|-------------|
| `ve.pt` | Voice Encoder | Converts audio prompts to voice embeddings |
| `t3_cfg.pt` | Text-to-Token Transformer | Processes input text to intermediate tokens |
| `s3gen.pt` | Token-to-Waveform Generator | Synthesizes final audio from tokens |
| `tokenizer.json` | Text Tokenizer | Handles text preprocessing and encoding |
| `conds.pt` | Default Conditioning | Provides baseline voice characteristics |

**Sources:** [download_model.py:30-36]()

### Model Loading Strategy

The engine uses `ChatterboxTTS.from_pretrained()` which automatically handles:
- Hugging Face Hub authentication and downloads
- Model caching in the standard HF cache directory
- Device-specific model loading and optimization

```python
# Core loading call from engine.py:130
chatterbox_model = ChatterboxTTS.from_pretrained(device=model_device)
```

The `download_model.py` script provides an optional pre-download mechanism that can be useful for deployment scenarios where internet access is limited during runtime.

**Sources:** [engine.py:128-135](), [download_model.py:39-95]()

## Configuration Integration

The TTS Engine integrates with the configuration system to control device selection, model repository settings, and caching behavior.

### Key Configuration Paths

| Configuration Key | Default Value | Purpose |
|-------------------|---------------|---------|
| `tts_engine.device` | `"auto"` | Device selection strategy |
| `model.repo_id` | `"ResembleAI/chatterbox"` | Hugging Face repository |
| `paths.model_cache` | `"./model_cache"` | Local model storage |

The engine accesses configuration through the singleton `config_manager` instance imported from the `config` module, enabling runtime configuration updates and environment variable overrides.

**Sources:** [engine.py:17](), [engine.py:81](), [engine.py:120-122](), [download_model.py:46-51]()

## Global State Management

The TTS Engine maintains three critical global variables that track model state across the application lifecycle:

```python
# Global state variables from engine.py:22-26
chatterbox_model: Optional[ChatterboxTTS] = None
MODEL_LOADED: bool = False  
model_device: Optional[str] = None
```

This singleton pattern ensures:
- Model loading occurs only once per application instance
- Device information remains accessible for logging and debugging
- State validation prevents synthesis attempts on unloaded models
- Memory efficiency by avoiding duplicate model instances

**Sources:** [engine.py:22-26](), [engine.py:194-196]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config.py
- config.yaml
- server.py

</details>



This document covers the configuration management system that provides centralized settings storage and access for the Chatterbox TTS Server. The system handles loading, saving, updating, and type-safe access to configuration values stored in YAML format.

For information about the TTS engine settings and voice management, see [Voice Management](#6). For details about the server startup and API endpoints, see [FastAPI Server](#4.1).

## Configuration File Structure

The configuration system uses a hierarchical YAML structure defined in `config.yaml` with eight main sections:

| Section | Purpose | Key Settings |
|---------|---------|--------------|
| `server` | Server runtime settings | host, port, logging configuration |
| `model` | Model source configuration | Hugging Face repository ID |
| `tts_engine` | TTS processing settings | device, voice paths, defaults |
| `paths` | File system paths | model cache, output directories |
| `generation_defaults` | Default TTS parameters | temperature, exaggeration, speed |
| `audio_output` | Audio format settings | format, sample rate, duration limits |
| `ui_state` | UI persistence data | last user inputs, theme, warnings |
| `ui` | UI display settings | title, language options, limits |
| `debug` | Development options | intermediate file saving |

**Configuration Hierarchy and Data Flow**
```mermaid
graph TD
    HardcodedDefaults["DEFAULT_CONFIG<br/>(Hardcoded)"] --> ConfigMerge["Configuration Merger"]
    ConfigFile["config.yaml<br/>(File System)"] --> ConfigMerge
    EnvVars["Environment Variables<br/>(Runtime)"] --> ConfigMerge
    
    ConfigMerge --> DeviceResolver["Device Resolution<br/>(_detect_best_device)"]
    ConfigMerge --> PathResolver["Path Resolution<br/>(_resolve_paths_and_device)"]
    
    DeviceResolver --> InMemoryConfig["self.config<br/>(In-Memory)"]
    PathResolver --> InMemoryConfig
    
    InMemoryConfig --> TypeSafeAccessors["Type-Safe Getters<br/>(get_string, get_int, etc.)"]
    InMemoryConfig --> SaveOperations["Save Operations<br/>(update_and_save, reset_and_save)"]
    
    SaveOperations --> ConfigFile
    TypeSafeAccessors --> ApplicationComponents["Application Components<br/>(server.py, engine.py, etc.)"]
```

Sources: [config.py:37-106](), [config.py:168-425](), [config.yaml:1-54]()

## YamlConfigManager Class

The `YamlConfigManager` class provides thread-safe configuration management with automatic device detection, path resolution, and atomic file operations:

**YamlConfigManager Architecture**
```mermaid
graph TB
    subgraph "YamlConfigManager Class"
        Constructor["__init__()<br/>self._lock = Lock()"] --> LoadConfig["load_config()"]
        
        LoadConfig --> LoadDefaults["_load_defaults()<br/>_ensure_default_paths_exist()"]
        LoadConfig --> ResolveSettings["_resolve_paths_and_device()<br/>_detect_best_device()"]
        
        subgraph "Core Operations"
            UpdateAndSave["update_and_save()<br/>_deep_merge_dicts()"]
            ResetAndSave["reset_and_save()"]
            SaveConfigYaml["save_config_yaml()<br/>_save_config_yaml_internal()"]
        end
        
        subgraph "Access Methods"
            Get["get(key_path, default)"]
            GetString["get_string()"]
            GetInt["get_int()"]
            GetFloat["get_float()"]
            GetBool["get_bool()"]
            GetPath["get_path()"]
            GetAll["get_all()"]
        end
        
        subgraph "Internal Utilities"
            PrepareForSaving["_prepare_config_for_saving()<br/>(Path → str conversion)"]
            DeepMerge["_deep_merge_dicts()"]
            DetectDevice["_detect_best_device()<br/>(CUDA functionality test)"]
        end
    end
    
    LoadConfig --> Get
    UpdateAndSave --> SaveConfigYaml
    ResetAndSave --> SaveConfigYaml
    SaveConfigYaml --> PrepareForSaving
```

Sources: [config.py:168-680](), [config.py:109-166]()

## Configuration Loading and Precedence

The system implements a three-tier configuration hierarchy with intelligent merging:

1. **Hardcoded Defaults** (`DEFAULT_CONFIG`) - Base configuration structure
2. **File Configuration** (`config.yaml`) - User-specified overrides
3. **Runtime Resolution** - Device detection and path conversion

**Configuration Loading Process**
```mermaid
sequenceDiagram
    participant App as "Application Startup"
    participant Manager as "YamlConfigManager"
    participant FileSystem as "config.yaml"
    participant PyTorch as "torch.cuda"
    
    App->>Manager: "__init__()"
    Manager->>Manager: "load_config()"
    Manager->>Manager: "_load_defaults()<br/>_ensure_default_paths_exist()"
    
    alt config.yaml exists
        Manager->>FileSystem: "yaml.safe_load()"
        FileSystem-->>Manager: "YAML data"
        Manager->>Manager: "_deep_merge_dicts(yaml_data, defaults)"
    else config.yaml missing
        Manager->>Manager: "Use defaults only"
        Manager->>FileSystem: "_save_config_yaml_internal()"
    end
    
    Manager->>Manager: "_resolve_paths_and_device()"
    Manager->>PyTorch: "torch.cuda.is_available()"
    PyTorch-->>Manager: "CUDA availability"
    Manager->>PyTorch: "test_tensor.cuda()"
    PyTorch-->>Manager: "Functionality test result"
    Manager->>Manager: "Convert str paths to Path objects"
    
    Manager-->>App: "Configuration ready"
```

Sources: [config.py:283-352](), [config.py:189-256](), [config.py:229-255]()

## Configuration Updates and Persistence

The system supports partial updates with atomic file operations and backup/restore functionality:

**Update and Save Process**
```mermaid
graph LR
    PartialUpdate["Partial Update Dict<br/>(from API request)"] --> DeepCopy["deepcopy(self.config)"]
    DeepCopy --> DeepMerge["_deep_merge_dicts()<br/>(partial → copy)"]
    DeepMerge --> ReResolve["_resolve_paths_and_device()<br/>(updated config)"]
    
    ReResolve --> SaveInternal["_save_config_yaml_internal()"]
    SaveInternal --> PrepareConfig["_prepare_config_for_saving()<br/>(Path → str)"]
    
    PrepareConfig --> TempFile["Write to config.yaml.tmp"]
    TempFile --> BackupFile["Move config.yaml → config.yaml.bak"]
    BackupFile --> AtomicMove["Move config.yaml.tmp → config.yaml"]
    AtomicMove --> UpdateMemory["self.config = updated_config"]
    AtomicMove --> CleanupBackup["Remove config.yaml.bak"]
```

Sources: [config.py:497-536](), [config.py:354-440](), [config.py:257-281]()

## Type-Safe Access Methods

The configuration manager provides type-safe accessor methods with fallback defaults:

| Method | Return Type | Features |
|--------|-------------|----------|
| `get(key_path, default)` | `Any` | Basic dot-notation access |
| `get_string(key_path, default)` | `str` | String conversion with Path support |
| `get_int(key_path, default)` | `int` | Integer parsing with validation |
| `get_float(key_path, default)` | `float` | Float parsing with validation |
| `get_bool(key_path, default)` | `bool` | Boolean parsing (multiple formats) |
| `get_path(key_path, default, ensure_absolute)` | `Path` | Path object with resolution options |

**Convenience Accessor Functions**
```mermaid
graph TB
    subgraph "Module-Level Accessors"
        GetHost["get_host()<br/>→ server.host"]
        GetPort["get_port()<br/>→ server.port"] 
        GetModelRepoId["get_model_repo_id()<br/>→ model.repo_id"]
        GetTtsDevice["get_tts_device()<br/>→ tts_engine.device"]
        GetVoicesPath["get_predefined_voices_path()<br/>→ tts_engine.predefined_voices_path"]
        GetRefAudioPath["get_reference_audio_path()<br/>→ tts_engine.reference_audio_path"]
        GetGenDefaults["get_gen_default_*()<br/>→ generation_defaults.*"]
        GetAudioSettings["get_audio_*()<br/>→ audio_output.*"]
        GetUiSettings["get_ui_*()<br/>→ ui.*"]
    end
    
    subgraph "YamlConfigManager Instance"
        ConfigManager["config_manager<br/>(singleton)"]
        TypedGetters["get_string(), get_int()<br/>get_float(), get_bool()<br/>get_path()"]
    end
    
    GetHost --> ConfigManager
    GetPort --> ConfigManager
    GetModelRepoId --> ConfigManager
    GetTtsDevice --> ConfigManager
    GetVoicesPath --> ConfigManager
    GetRefAudioPath --> ConfigManager
    GetGenDefaults --> ConfigManager
    GetAudioSettings --> ConfigManager
    GetUiSettings --> ConfigManager
    
    ConfigManager --> TypedGetters
```

Sources: [config.py:687-884](), [config.py:449-680]()

## API Endpoints for Configuration Management

The FastAPI server provides REST endpoints for configuration management:

| Endpoint | Method | Purpose | Request Body |
|----------|--------|---------|--------------|
| `/save_settings` | POST | Update partial configuration | JSON object with config updates |
| `/reset_settings` | POST | Reset to defaults | None |
| `/restart_server` | POST | Signal server restart | None |

**Configuration API Flow**
```mermaid
sequenceDiagram
    participant Client as "Web UI / API Client"
    participant FastAPI as "FastAPI Server"
    participant ConfigManager as "config_manager"
    participant FileSystem as "config.yaml"
    
    Client->>FastAPI: "POST /save_settings<br/>{partial_update}"
    FastAPI->>FastAPI: "await request.json()"
    FastAPI->>ConfigManager: "update_and_save(partial_update)"
    ConfigManager->>ConfigManager: "_deep_merge_dicts()"
    ConfigManager->>FileSystem: "_save_config_yaml_internal()"
    FileSystem-->>ConfigManager: "Save success"
    ConfigManager-->>FastAPI: "Boolean result"
    FastAPI-->>Client: "UpdateStatusResponse<br/>{message, restart_needed}"
    
    Note over Client,FileSystem: Reset Settings Flow
    Client->>FastAPI: "POST /reset_settings"
    FastAPI->>ConfigManager: "reset_and_save()"
    ConfigManager->>ConfigManager: "_load_defaults()"
    ConfigManager->>FileSystem: "_save_config_yaml_internal()"
    ConfigManager-->>FastAPI: "Reset success"
    FastAPI-->>Client: "UpdateStatusResponse"
```

Sources: [server.py:292-356](), [server.py:358-372](), [models.py]()

## Thread Safety and Concurrency

The configuration system implements thread-safe operations using a threading lock for all file operations:

**Thread Safety Implementation**
```mermaid
graph TB
    subgraph "Thread-Safe Operations"
        Lock["self._lock<br/>(threading.Lock)"]
        
        subgraph "Protected Methods"
            LoadConfig["load_config()<br/>with self._lock:"]
            SaveConfig["save_config_yaml()<br/>with self._lock:"]
            UpdateAndSave["update_and_save()<br/>with self._lock:"]
            ResetAndSave["reset_and_save()<br/>with self._lock:"]
            GetAll["get_all()<br/>with self._lock:"]
        end
        
        subgraph "Read Operations"
            Get["get(key_path)<br/>with self._lock: (for mutable types)"]
            TypedGetters["get_string(), get_int(), etc.<br/>(atomic reads)"]
        end
    end
    
    Lock --> LoadConfig
    Lock --> SaveConfig
    Lock --> UpdateAndSave
    Lock --> ResetAndSave
    Lock --> GetAll
    Lock --> Get
```

The system protects against:
- Concurrent file writes corrupting the configuration
- Race conditions during configuration updates
- Inconsistent reads during multi-step operations

Sources: [config.py:178](), [config.py:290](), [config.py:446](), [config.py:494](), [config.py:543]()

---

# Page: Utilities and Processing

# Utilities and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- engine.py
- utils.py

</details>



This document covers the utility functions and processing modules that support the core TTS functionality of the Chatterbox TTS Server. These utilities handle audio manipulation, text preprocessing, file system operations, and performance monitoring that enable the main TTS pipeline to function effectively.

For information about the core TTS engine that uses these utilities, see [TTS Engine](#4.2). For details about configuration management, see [Configuration System](#4.3).

## Audio Processing Pipeline

The audio processing pipeline provides comprehensive functionality for encoding, manipulating, and saving audio data throughout the TTS generation process. The system supports multiple audio formats and implements advanced processing techniques.

### Audio Encoding and Format Support

The `encode_audio` function serves as the primary interface for converting audio arrays into various output formats:

```mermaid
graph TD
    subgraph "Audio Processing Flow"
        InputArray["audio_array: np.ndarray<br/>sample_rate: int"]
        FormatCheck["Format Selection<br/>opus | wav | mp3"]
        ResampleCheck["Resample Check<br/>librosa.resample()"]
        
        OpusPath["Opus Encoding<br/>sf.write(format='ogg', subtype='opus')"]
        WavPath["WAV Encoding<br/>sf.write(format='wav', subtype='pcm_16')"]
        Mp3Path["MP3 Encoding<br/>AudioSegment.export()"]
        
        OutputBuffer["io.BytesIO<br/>encoded_bytes"]
    end
    
    InputArray --> FormatCheck
    FormatCheck --> ResampleCheck
    ResampleCheck --> OpusPath
    ResampleCheck --> WavPath  
    ResampleCheck --> Mp3Path
    OpusPath --> OutputBuffer
    WavPath --> OutputBuffer
    Mp3Path --> OutputBuffer
```

Sources: [utils.py:214-369]()

### Audio Manipulation Functions

The system provides several audio manipulation capabilities that can be applied during post-processing:

| Function | Purpose | Dependencies | Key Parameters |
|----------|---------|--------------|----------------|
| `apply_speed_factor` | Pitch-preserving speed adjustment | librosa (preferred), torchaudio (fallback) | `speed_factor: float` |
| `trim_lead_trail_silence` | Remove leading/trailing silence | librosa.effects.trim | `silence_threshold_db: float` |
| `fix_internal_silence` | Reduce long internal silences | librosa.effects.split | `min_silence_to_fix_ms: int` |
| `remove_long_unvoiced_segments` | Remove unvoiced speech segments | parselmouth | `min_unvoiced_duration_ms: int` |

```mermaid
graph LR
    subgraph "Audio Manipulation Pipeline"
        RawAudio["Raw Generated Audio<br/>torch.Tensor"]
        SpeedAdjust["apply_speed_factor()<br/>librosa.effects.time_stretch"]
        SilenceTrim["trim_lead_trail_silence()<br/>librosa.effects.trim"]
        InternalSilence["fix_internal_silence()<br/>librosa.effects.split"]
        UnvoicedRemoval["remove_long_unvoiced_segments()<br/>parselmouth.Sound"]
        ProcessedAudio["Processed Audio<br/>np.ndarray"]
    end
    
    RawAudio --> SpeedAdjust
    SpeedAdjust --> SilenceTrim
    SilenceTrim --> InternalSilence
    InternalSilence --> UnvoicedRemoval
    UnvoicedRemoval --> ProcessedAudio
```

Sources: [utils.py:475-838]()

### Audio Saving Operations

The system provides multiple methods for persisting audio data:

- `save_audio_to_file`: Saves NumPy arrays as WAV files using soundfile
- `save_audio_tensor_to_file`: Saves PyTorch tensors using torchaudio with format flexibility
- Automatic directory creation and file path sanitization

Sources: [utils.py:371-472]()

## Text Processing and Chunking

The text processing system handles the segmentation and preparation of input text for TTS synthesis, including intelligent sentence splitting and chunk management for long texts.

### Text Segmentation Architecture

```mermaid
graph TD
    subgraph "Text Processing Flow"
        InputText["Input Text<br/>full_text: str"]
        PreprocessSegment["_preprocess_and_segment_text()<br/>NON_VERBAL_CUE_PATTERN.split()"]
        SentenceSplit["split_into_sentences()<br/>_split_text_by_punctuation()"]
        BulletDetection["BULLET_POINT_PATTERN<br/>bullet point handling"]
        PunctuationSplit["POTENTIAL_END_PATTERN<br/>sentence boundary detection"]
        ChunkBySentences["chunk_text_by_sentences()<br/>chunk_size management"]
        OutputChunks["List[str]<br/>text chunks"]
    end
    
    InputText --> PreprocessSegment
    PreprocessSegment --> SentenceSplit
    SentenceSplit --> BulletDetection
    SentenceSplit --> PunctuationSplit
    BulletDetection --> ChunkBySentences
    PunctuationSplit --> ChunkBySentences
    ChunkBySentences --> OutputChunks
```

Sources: [utils.py:927-1091]()

### Intelligent Sentence Boundary Detection

The system uses sophisticated logic to avoid incorrect sentence splits:

- `ABBREVIATIONS`: Set of common abbreviations to preserve
- `_is_valid_sentence_end`: Validates potential sentence terminators
- `NUMBER_DOT_NUMBER_PATTERN`: Protects decimal numbers and version strings
- `VERSION_PATTERN`: Handles version number patterns

Key patterns and constants:

```mermaid
graph LR
    subgraph "Sentence Detection Logic"
        TextInput["Text Input"]
        AbbreviationCheck["ABBREVIATIONS check<br/>mr., dr., etc."]
        NumberPattern["NUMBER_DOT_NUMBER_PATTERN<br/>3.14, .5, 123.456"]
        VersionPattern["VERSION_PATTERN<br/>v1.0.2, 2.3.4"]
        ValidEnd["_is_valid_sentence_end()<br/>boolean result"]
        SentenceSplit["Valid Sentence Split"]
    end
    
    TextInput --> AbbreviationCheck
    TextInput --> NumberPattern
    TextInput --> VersionPattern
    AbbreviationCheck --> ValidEnd
    NumberPattern --> ValidEnd
    VersionPattern --> ValidEnd
    ValidEnd --> SentenceSplit
```

Sources: [utils.py:126-179](), [utils.py:198-211](), [utils.py:842-875]()

## File System Operations

The utilities provide comprehensive file system management for voice assets and generated outputs.

### Voice Asset Management

```mermaid
graph TD
    subgraph "Voice File System Operations"
        ConfigPaths["config_manager<br/>get_predefined_voices_path()<br/>get_reference_audio_path()"]
        ScanVoices["get_predefined_voices()<br/>scan voices/ directory"]
        ScanReference["get_valid_reference_files()<br/>scan reference_audio/ directory"]
        ValidateAudio["validate_reference_audio()<br/>duration & format checks"]
        FormatNames["Display name formatting<br/>sanitize_filename()"]
        VoiceList["List[Dict[str, str]]<br/>voice metadata"]
    end
    
    ConfigPaths --> ScanVoices
    ConfigPaths --> ScanReference
    ScanVoices --> FormatNames
    ScanReference --> ValidateAudio
    FormatNames --> VoiceList
    ValidateAudio --> VoiceList
```

Sources: [utils.py:1094-1242]()

### Filename Sanitization

The `sanitize_filename` function ensures safe file paths by:
- Removing unsafe characters and path separators
- Replacing spaces with underscores
- Preventing directory traversal attacks
- Handling empty or invalid names with UUID fallbacks
- Enforcing reasonable length limits

Sources: [utils.py:60-122]()

## Performance Monitoring

The `PerformanceMonitor` class provides timing analysis for TTS operations:

```mermaid
graph LR
    subgraph "Performance Monitoring"
        Monitor["PerformanceMonitor<br/>__init__(enabled=True)"]
        StartTime["start_time: float<br/>time.monotonic()"]
        RecordEvent["record(event_name)<br/>append to events"]
        GenerateReport["report(log_level)<br/>duration calculations"]
        LogOutput["Logger output<br/>event timing details"]
    end
    
    Monitor --> StartTime
    StartTime --> RecordEvent
    RecordEvent --> GenerateReport
    GenerateReport --> LogOutput
```

The monitor tracks individual events and calculates:
- Duration between consecutive events
- Total elapsed time from start
- Detailed timing breakdown for debugging

Sources: [utils.py:1245-1296]()

## Integration with TTS Engine

The utilities integrate closely with the main TTS engine through several key interfaces:

### Engine Support Functions

From `engine.py`, several utility functions support the core TTS process:

- `set_seed`: Ensures reproducible generation when `seed != 0`
- `_test_cuda_functionality`: Validates CUDA availability beyond `torch.cuda.is_available()`
- Device resolution logic for automatic CPU/CUDA fallback

```mermaid
graph TD
    subgraph "Engine Utility Integration"
        SeedInput["seed: int parameter"]
        SeedCheck["seed != 0 check"]
        SetSeed["set_seed()<br/>torch.manual_seed()<br/>np.random.seed()"]
        CudaTest["_test_cuda_functionality()<br/>test_tensor.cuda()"]
        DeviceResolution["model_device selection<br/>auto/cuda/cpu"]
        ModelLoad["ChatterboxTTS.from_pretrained()<br/>device=model_device"]
    end
    
    SeedInput --> SeedCheck
    SeedCheck --> SetSeed
    CudaTest --> DeviceResolution
    DeviceResolution --> ModelLoad
```

Sources: [engine.py:29-41](), [engine.py:43-61](), [engine.py:63-166]()

### Audio Processing Integration

The utilities support the complete audio pipeline from synthesis to output:

1. **Synthesis Output**: `synthesize` returns `torch.Tensor` and sample rate
2. **Post-processing**: Optional speed adjustment, silence trimming, and enhancement
3. **Encoding**: Format conversion for web delivery or file storage
4. **Persistence**: Saving to outputs directory with sanitized filenames

Sources: [engine.py:168-227](), [utils.py:214-472]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- server.py
- ui/index.html
- ui/script.js

</details>



This document covers the user interface systems in the Chatterbox TTS Server, including both the web-based graphical interface and the REST API interface. It details the client-server interaction patterns, UI state management, and the various interface components that allow users to generate speech, manage voice assets, and configure the system.

For information about the core TTS generation logic, see [TTS Engine](#4.2). For details about voice asset management, see [Voice Management](#6).

## Web Interface Architecture

The Chatterbox TTS Server provides a comprehensive web-based interface built with HTML, CSS (Tailwind), and JavaScript. The interface is served by the FastAPI server and communicates with the backend through REST API calls.

```mermaid
graph TB
    subgraph "Client Browser"
        HTML["index.html<br/>Main Template"]
        JS["script.js<br/>Client Logic"]
        CSS["Tailwind CSS<br/>Styling"]
    end
    
    subgraph "FastAPI Server"
        MainRoute["GET /<br/>get_web_ui()"]
        InitialData["GET /api/ui/initial-data<br/>get_ui_initial_data()"]
        TTSEndpoint["POST /tts<br/>custom_tts_endpoint()"]
        ConfigAPI["POST /save_settings<br/>save_settings_endpoint()"]
    end
    
    subgraph "Static Assets"
        UIDir["ui/<br/>Static Files"]
        Templates["Jinja2Templates"]
    end
    
    HTML --> MainRoute
    JS --> InitialData
    JS --> TTSEndpoint
    JS --> ConfigAPI
    MainRoute --> Templates
    Templates --> UIDir
    
    InitialData --> |"config, presets,<br/>voices, files"| JS
    TTSEndpoint --> |"StreamingResponse<br/>audio data"| JS
```

**Web Interface Data Flow**

Sources: [server.py:225-237](), [server.py:241-288](), [ui/index.html:1-628](), [ui/script.js:1-884]()

The web interface follows a single-page application pattern where the main HTML template is served once, and all subsequent interactions happen through API calls managed by the client-side JavaScript.

## Core UI Components

The web interface consists of several major functional areas implemented across the HTML template and JavaScript modules:

### Form Controls and Input Management

```mermaid
graph LR
    subgraph "Text Input"
        TextArea["#text<br/>textarea"]
        CharCount["#char-count<br/>Character Counter"]
        ChunkToggle["#split-text-toggle<br/>Text Chunking"]
    end
    
    subgraph "Voice Selection"
        VoiceMode["input[name='voice_mode']<br/>Radio Buttons"]
        PredefinedSelect["#predefined-voice-select<br/>Voice Dropdown"]
        CloneSelect["#clone-reference-select<br/>Reference File Dropdown"]
    end
    
    subgraph "Generation Parameters"
        TempSlider["#temperature<br/>Slider Control"]
        ExagSlider["#exaggeration<br/>Slider Control"]
        CFGSlider["#cfg-weight<br/>Slider Control"]
        SpeedSlider["#speed-factor<br/>Slider Control"]
        SeedInput["#seed<br/>Number Input"]
    end
    
    TextArea --> |"debouncedSaveState()"| SaveState["State Persistence"]
    VoiceMode --> |"toggleVoiceOptionsDisplay()"| UI["UI Updates"]
    TempSlider --> |"slider event handlers"| ValueDisplay["Real-time Updates"]
```

**UI Component Organization**

Sources: [ui/index.html:200-415](), [ui/script.js:284-307](), [ui/script.js:408-425]()

### Audio Player Integration

The interface includes an integrated audio player using WaveSurfer.js for waveform visualization and playback controls:

```mermaid
graph TB
    subgraph "Audio Player System"
        WaveSurfer["wavesurfer<br/>WaveSurfer.create()"]
        PlayerContainer["#audio-player-container<br/>Dynamic Container"]
        WaveformDiv["#waveform<br/>Visualization"]
        PlayButton["#play-btn<br/>Play/Pause Control"]
        DownloadLink["#download-link<br/>File Download"]
    end
    
    subgraph "Audio Generation Flow"
        TTSResponse["TTS Generation Response"]
        AudioBlob["Response Blob"]
        BlobURL["URL.createObjectURL()"]
    end
    
    TTSResponse --> AudioBlob
    AudioBlob --> BlobURL
    BlobURL --> |"initializeWaveSurfer()"| WaveSurfer
    WaveSurfer --> WaveformDiv
    WaveSurfer --> |"event handlers"| PlayButton
    BlobURL --> DownloadLink
```

**Audio Player Architecture**

Sources: [ui/script.js:427-527](), [ui/script.js:496-526](), [ui/index.html:39-40]()

## API Interface Structure

The server exposes a comprehensive REST API that handles TTS generation, file management, and configuration updates:

### Primary API Endpoints

| Endpoint | Method | Handler Function | Purpose |
|----------|--------|------------------|---------|
| `/` | GET | `get_web_ui()` | Serves main web interface |
| `/api/ui/initial-data` | GET | `get_ui_initial_data()` | Provides initial UI configuration |
| `/tts` | POST | `custom_tts_endpoint()` | Primary TTS generation |
| `/v1/audio/speech` | POST | `openai_speech_endpoint()` | OpenAI-compatible TTS API |
| `/upload_reference` | POST | `upload_reference_audio_endpoint()` | Reference audio upload |
| `/upload_predefined_voice` | POST | `upload_predefined_voice_endpoint()` | Predefined voice upload |
| `/save_settings` | POST | `save_settings_endpoint()` | Configuration updates |
| `/reset_settings` | POST | `reset_settings_endpoint()` | Reset to defaults |

Sources: [server.py:224-237](), [server.py:241-288](), [server.py:576-871](), [server.py:874-949]()

### TTS Generation Request Flow

```mermaid
sequenceDiagram
    participant JS as "script.js"
    participant Form as "getTTSFormData()"
    participant API as "POST /tts"
    participant Engine as "engine.synthesize()"
    participant Response as "StreamingResponse"
    
    JS->>Form: "Collect form parameters"
    Form->>API: "JSON request body"
    
    alt Voice Mode: Predefined
        API->>API: "Load from predefined_voices_path"
    else Voice Mode: Clone
        API->>API: "Load from reference_audio_path"
    end
    
    API->>Engine: "synthesize(text, audio_prompt_path, params)"
    Engine->>API: "audio_tensor, sample_rate"
    API->>API: "utils.encode_audio()"
    API->>Response: "StreamingResponse with audio bytes"
    Response->>JS: "Audio blob + metadata headers"
    JS->>JS: "initializeWaveSurfer(blob_url)"
```

**TTS Generation API Flow**

Sources: [ui/script.js:531-586](), [server.py:603-871](), [ui/script.js:553-586]()

## State Management and Persistence

The interface implements comprehensive state persistence to maintain user preferences and form data across sessions:

### UI State Persistence System

```mermaid
graph LR
    subgraph "Client State"
        FormInputs["Form Input Values"]
        UISettings["UI Preferences"]
        ThemeState["Theme Selection"]
        WarningFlags["Modal Warning Flags"]
    end
    
    subgraph "Persistence Layer"
        LocalStorage["localStorage<br/>Theme Only"]
        DebounceFunc["debouncedSaveState()<br/>750ms delay"]
        SaveAPI["POST /save_settings<br/>ui_state object"]
    end
    
    subgraph "Server Storage"
        ConfigFile["config.yaml<br/>ui_state section"]
        ConfigManager["YamlConfigManager<br/>update_and_save()"]
    end
    
    FormInputs --> DebounceFunc
    UISettings --> DebounceFunc
    ThemeState --> LocalStorage
    WarningFlags --> DebounceFunc
    
    DebounceFunc --> SaveAPI
    SaveAPI --> ConfigManager
    ConfigManager --> ConfigFile
```

**State Persistence Architecture**

Sources: [ui/script.js:148-180](), [ui/script.js:176-180](), [server.py:292-330]()

### Configuration Management

The system provides both UI-based and programmatic configuration management:

```mermaid
graph TB
    subgraph "Configuration Sources"
        DefaultConfig["DEFAULT_CONFIG<br/>Hard-coded defaults"]
        ConfigYAML["config.yaml<br/>Persistent settings"]
        UIUpdates["UI Form Changes"]
    end
    
    subgraph "Server Configuration Handlers"
        SaveSettings["save_settings_endpoint()"]
        ResetSettings["reset_settings_endpoint()"]
        ConfigManager["config_manager<br/>YamlConfigManager"]
    end
    
    subgraph "UI Configuration Interface"
        ServerConfigForm["#server-config-form"]
        SaveConfigBtn["#save-config-btn"]
        ResetBtn["#reset-settings-btn"]
        GenDefaultsBtn["#save-gen-defaults-btn"]
    end
    
    UIUpdates --> SaveConfigBtn
    SaveConfigBtn --> |"displayServerConfiguration()"| SaveSettings
    ResetBtn --> ResetSettings
    GenDefaultsBtn --> |"generation_defaults object"| SaveSettings
    
    SaveSettings --> ConfigManager
    ResetSettings --> ConfigManager
    ConfigManager --> ConfigYAML
```

**Configuration Management System**

Sources: [ui/script.js:649-770](), [server.py:292-371](), [ui/index.html:433-501]()

## File Upload and Management

The interface provides comprehensive file management capabilities for voice assets:

### File Upload System Architecture

```mermaid
graph LR
    subgraph "File Upload UI"
        CloneImport["#clone-import-button"]
        PredefinedImport["#predefined-voice-import-button"]
        FileInputs["Hidden file inputs"]
        RefreshButtons["Refresh list buttons"]
    end
    
    subgraph "Upload Processing"
        HandleUpload["handleFileUpload()"]
        FormData["FormData with files"]
        UploadEndpoints["Upload API endpoints"]
    end
    
    subgraph "Server Processing"
        UploadReference["upload_reference_audio_endpoint()"]
        UploadPredefined["upload_predefined_voice_endpoint()"]
        FileValidation["utils.validate_reference_audio()"]
        FileSanitization["utils.sanitize_filename()"]
    end
    
    CloneImport --> FileInputs
    PredefinedImport --> FileInputs
    FileInputs --> HandleUpload
    HandleUpload --> FormData
    FormData --> UploadEndpoints
    
    UploadEndpoints --> UploadReference
    UploadEndpoints --> UploadPredefined
    UploadReference --> FileValidation
    UploadPredefined --> FileSanitization
```

**File Upload Processing Flow**

Sources: [ui/script.js:772-881](), [server.py:404-485](), [server.py:488-570]()

## Modal and Notification Systems

The interface includes sophisticated user feedback systems with modals and notifications:

### Notification and Modal Management

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `showNotification()` | Toast-style messages | Dynamic DOM creation with auto-dismiss |
| `chunkWarningModal` | Voice consistency warnings | Modal overlay with checkbox persistence |
| `generationWarningModal` | Quality disclaimers | Acknowledgment modal |
| `loadingOverlay` | Generation progress feedback | Spinner with cancel option |

Sources: [ui/script.js:84-112](), [ui/script.js:616-647](), [ui/index.html:574-623]()

### Theme Management

The interface supports light/dark theme switching with persistence:

```mermaid
graph LR
    subgraph "Theme System"
        ThemeToggle["#theme-toggle-btn"]
        ApplyTheme["applyTheme()"]
        LocalStorageTheme["localStorage.uiTheme"]
        CSSClasses["document.documentElement.classList"]
    end
    
    subgraph "Dynamic Updates"
        WaveSurferTheme["WaveSurfer color updates"]
        TailwindClasses["Dark mode CSS classes"]
    end
    
    ThemeToggle --> ApplyTheme
    ApplyTheme --> LocalStorageTheme
    ApplyTheme --> CSSClasses
    ApplyTheme --> WaveSurferTheme
    CSSClasses --> TailwindClasses
```

**Theme Management System**

Sources: [ui/script.js:120-145](), [ui/index.html:103-142](), [ui/index.html:17-37]()

## Preset System Integration

The interface includes a preset system for quick configuration loading:

The preset system loads configurations from `/ui/presets.yaml` and populates preset buttons dynamically. Each preset can contain text content, generation parameters, and voice selection settings.

Sources: [ui/script.js:353-406](), [server.py:252-266](), [ui/index.html:335-341]()

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ui/index.html
- ui/presets.yaml
- ui/script.js

</details>



The Web Interface provides a browser-based frontend for interacting with the Chatterbox TTS Server. It enables users to configure text-to-speech parameters, manage voice assets, upload reference audio files, and generate speech through a responsive web application. The interface handles both predefined voices and voice cloning workflows while providing real-time audio playback and waveform visualization.

For information about the underlying API endpoints that power this interface, see [API Reference](#5.2). For details about voice asset management, see [Voice Management](#6).

## Architecture Overview

The web interface follows a single-page application architecture built with vanilla JavaScript and styled using Tailwind CSS. It communicates with the FastAPI backend through REST endpoints and manages client-side state persistence.

### UI Component Structure

```mermaid
graph TB
    subgraph "HTML Structure"
        IndexHTML["index.html"]
        TailwindCSS["Tailwind CSS Framework"]
        WaveSurferJS["WaveSurfer.js Audio Visualization"]
    end
    
    subgraph "JavaScript Application"
        ScriptJS["script.js Main Application"]
        StateManager["UI State Management"]
        APIClient["API Communication Layer"]
        AudioPlayer["Audio Playback Controller"]
        FileUploader["File Upload Handler"]
        ThemeManager["Dark/Light Theme Manager"]
    end
    
    subgraph "Configuration Assets"
        PresetsYAML["presets.yaml Demo Examples"]
        ConfigData["Server Configuration Display"]
    end
    
    subgraph "Backend Integration"
        FastAPIEndpoints["/tts, /upload_*, /save_settings"]
        InitialDataAPI["/api/ui/initial-data"]
        FileManagementAPI["/get_*_files, /upload_*"]
    end
    
    IndexHTML --> ScriptJS
    TailwindCSS --> IndexHTML
    WaveSurferJS --> AudioPlayer
    ScriptJS --> StateManager
    ScriptJS --> APIClient
    ScriptJS --> AudioPlayer
    ScriptJS --> FileUploader
    ScriptJS --> ThemeManager
    PresetsYAML --> ConfigData
    APIClient --> FastAPIEndpoints
    APIClient --> InitialDataAPI
    FileUploader --> FileManagementAPI
```

Sources: [ui/index.html:1-628](), [ui/script.js:1-884](), [ui/presets.yaml:1-86]()

### Client-Server Communication Flow

```mermaid
sequenceDiagram
    participant Browser
    participant ScriptJS as "script.js"
    participant FastAPI as "FastAPI Server"
    participant ConfigManager as "Configuration System"
    participant TTSEngine as "TTS Engine"
    
    Browser->>ScriptJS: DOMContentLoaded
    ScriptJS->>FastAPI: GET /api/ui/initial-data
    FastAPI->>ConfigManager: Load config + UI state
    FastAPI->>ScriptJS: {config, presets, voices, reference_files}
    ScriptJS->>ScriptJS: initializeApplication()
    ScriptJS->>ScriptJS: populatePredefinedVoices(), populateReferenceFiles()
    
    Browser->>ScriptJS: User submits TTS form
    ScriptJS->>ScriptJS: getTTSFormData()
    ScriptJS->>FastAPI: POST /tts {text, voice_mode, params}
    FastAPI->>TTSEngine: Generate speech
    TTSEngine->>FastAPI: Audio blob
    FastAPI->>ScriptJS: Audio response + headers
    ScriptJS->>ScriptJS: initializeWaveSurfer(audioUrl, resultDetails)
    ScriptJS->>Browser: Display audio player + waveform
```

Sources: [ui/script.js:220-246](), [ui/script.js:553-586](), [ui/script.js:428-527]()

## Core UI Components

### Form Controls and Input Management

The main interface centers around the `tts-form` element which contains all text input and parameter controls:

```mermaid
graph LR
    subgraph "Primary Form Controls"
        TextArea["textarea#text (maxlength: 8192)"]
        VoiceModeRadios["input[name='voice_mode'] (predefined|clone)"]
        GenerateBtn["button#generate-btn"]
    end
    
    subgraph "Voice Selection"
        PredefinedSelect["select#predefined-voice-select"]
        CloneReferenceSelect["select#clone-reference-select"]
        ImportButtons["Import/Refresh Buttons"]
    end
    
    subgraph "Generation Parameters"
        TemperatureSlider["input#temperature (0.0-1.5)"]
        ExaggerationSlider["input#exaggeration (0.0-2.0)"]
        CFGWeightSlider["input#cfg-weight (0.0-2.0)"]
        SpeedFactorSlider["input#speed-factor (0.25-4.0)"]
        SeedInput["input#seed (integer)"]
    end
    
    subgraph "Text Processing"
        SplitTextToggle["input#split-text-toggle"]
        ChunkSizeSlider["input#chunk-size-slider (50-1000)"]
    end
    
    TextArea --> VoiceModeRadios
    VoiceModeRadios --> PredefinedSelect
    VoiceModeRadios --> CloneReferenceSelect
    GenerateBtn --> TemperatureSlider
    SplitTextToggle --> ChunkSizeSlider
```

The form validation and submission logic is handled by event listeners attached in `attachStateSavingListeners()` and the form submit handler.

Sources: [ui/index.html:196-513](), [ui/script.js:284-307](), [ui/script.js:599-614]()

### Voice Mode Toggle System

The interface supports two voice modes controlled by radio buttons with dynamic visibility:

```mermaid
stateDiagram-v2
    [*] --> PredefinedMode
    
    state PredefinedMode {
        [*] --> ShowPredefinedOptions
        ShowPredefinedOptions: predefined-voice-options visible
        ShowPredefinedOptions: clone-options hidden
        ShowPredefinedOptions: predefined-voice-select required
    }
    
    state CloneMode {
        [*] --> ShowCloneOptions
        ShowCloneOptions: clone-options visible
        ShowCloneOptions: predefined-voice-options hidden
        ShowCloneOptions: clone-reference-select required
    }
    
    PredefinedMode --> CloneMode: radio[value="clone"] selected
    CloneMode --> PredefinedMode: radio[value="predefined"] selected
```

The `toggleVoiceOptionsDisplay()` function manages this state transition and updates the `currentVoiceMode` variable.

Sources: [ui/index.html:247-333](), [ui/script.js:408-418]()

### Preset System Integration

The interface loads demo examples from `presets.yaml` and renders them as clickable buttons:

```mermaid
graph TD
    subgraph "Preset Data Flow"
        PresetsYAML["presets.yaml"]
        AppPresets["appPresets array"]
        PresetsContainer["div#presets-container"]
        PresetButtons["button.preset-button elements"]
    end
    
    subgraph "Preset Application"
        ApplyPresetFunc["applyPreset(presetData)"]
        FormUpdates["Update form controls"]
        StateSync["debouncedSaveState()"]
    end
    
    PresetsYAML --> AppPresets
    AppPresets --> PresetsContainer
    PresetsContainer --> PresetButtons
    PresetButtons --> ApplyPresetFunc
    ApplyPresetFunc --> FormUpdates
    FormUpdates --> StateSync
```

Each preset contains `name`, `text`, and `params` properties that map directly to form control values.

Sources: [ui/presets.yaml:7-85](), [ui/script.js:353-371](), [ui/script.js:373-406]()

## State Management and Persistence

### UI State Persistence

The interface implements automatic state persistence through a debounced save mechanism:

```mermaid
graph LR
    subgraph "State Triggers"
        UserInput["User Input Events"]
        FormChanges["Form Control Changes"]
        VoiceSelection["Voice Mode Selection"]
    end
    
    subgraph "Debounce System"
        DebouncedSaveState["debouncedSaveState()"]
        SaveStateTimeout["saveStateTimeout (750ms)"]
        SaveCurrentUiState["saveCurrentUiState()"]
    end
    
    subgraph "API Persistence"
        SaveSettingsEndpoint["POST /save_settings"]
        UiStatePayload["{ui_state: {...}}"]
    end
    
    UserInput --> DebouncedSaveState
    FormChanges --> DebouncedSaveState
    VoiceSelection --> DebouncedSaveState
    DebouncedSaveState --> SaveStateTimeout
    SaveStateTimeout --> SaveCurrentUiState
    SaveCurrentUiState --> SaveSettingsEndpoint
    SaveSettingsEndpoint --> UiStatePayload
```

The state object includes `last_text`, `last_voice_mode`, `last_predefined_voice`, `last_reference_file`, `last_seed`, `theme`, and warning preferences.

Sources: [ui/script.js:148-180](), [ui/script.js:22](), [ui/script.js:177-180]()

### Theme Management

The interface supports dark/light mode switching with localStorage persistence:

```mermaid
stateDiagram-v2
    [*] --> InitialTheme
    InitialTheme --> LightMode: localStorage || uiState.theme == 'light'
    InitialTheme --> DarkMode: localStorage || uiState.theme == 'dark' || default
    
    state LightMode {
        [*] --> RemoveDarkClass
        RemoveDarkClass: document.documentElement.classList.remove('dark')
        RemoveDarkClass: Update WaveSurfer colors
        RemoveDarkClass: Position theme toggle thumb
    }
    
    state DarkMode {
        [*] --> AddDarkClass
        AddDarkClass: document.documentElement.classList.add('dark')
        AddDarkClass: Update WaveSurfer colors
        AddDarkClass: Position theme toggle thumb
    }
    
    LightMode --> DarkMode: themeToggleButton click
    DarkMode --> LightMode: themeToggleButton click
```

The `applyTheme()` function handles DOM class updates and WaveSurfer color synchronization.

Sources: [ui/script.js:121-137](), [ui/script.js:139-145](), [ui/index.html:165-183]()

## File Upload and Management

### File Upload Handler System

The interface provides upload functionality for both predefined voices and reference audio files:

```mermaid
graph TB
    subgraph "Upload Triggers"
        PredefinedImportBtn["button#predefined-voice-import-button"]
        CloneImportBtn["button#clone-import-button"]
        FileInputs["input[type='file'][accept='.wav,.mp3']"]
    end
    
    subgraph "Upload Processing"
        HandleFileUpload["handleFileUpload(fileInput, endpoint, callback)"]
        FormDataBuilder["FormData.append('files', file)"]
        UploadNotification["showNotification('Uploading...')"]
    end
    
    subgraph "Server Endpoints"
        UploadPredefinedEndpoint["POST /upload_predefined_voice"]
        UploadReferenceEndpoint["POST /upload_reference"]
    end
    
    subgraph "Response Handling"
        PopulateVoices["populatePredefinedVoices()"]
        PopulateReferences["populateReferenceFiles()"]
        UpdateSelects["Update select elements"]
    end
    
    PredefinedImportBtn --> FileInputs
    CloneImportBtn --> FileInputs
    FileInputs --> HandleFileUpload
    HandleFileUpload --> FormDataBuilder
    HandleFileUpload --> UploadNotification
    FormDataBuilder --> UploadPredefinedEndpoint
    FormDataBuilder --> UploadReferenceEndpoint
    UploadPredefinedEndpoint --> PopulateVoices
    UploadReferenceEndpoint --> PopulateReferences
    PopulateVoices --> UpdateSelects
    PopulateReferences --> UpdateSelects
```

The upload system includes error handling, progress indication, and automatic list refresh upon successful upload.

Sources: [ui/script.js:773-811](), [ui/script.js:813-835](), [ui/script.js:825-835]()

### Refresh Mechanisms

Both voice and reference file lists can be refreshed to sync with server-side changes:

```mermaid
sequenceDiagram
    participant User
    participant RefreshBtn as "Refresh Button"
    participant ScriptJS as "script.js"
    participant FastAPI as "FastAPI Server"
    participant FileSystem as "File System"
    
    User->>RefreshBtn: Click refresh
    RefreshBtn->>ScriptJS: Trigger refresh handler
    ScriptJS->>RefreshBtn: Set loading animation
    ScriptJS->>FastAPI: GET /get_predefined_voices or /get_reference_files
    FastAPI->>FileSystem: Scan directory
    FileSystem->>FastAPI: Return file list
    FastAPI->>ScriptJS: JSON file list
    ScriptJS->>ScriptJS: Update initialPredefinedVoices or initialReferenceFiles
    ScriptJS->>ScriptJS: populatePredefinedVoices() or populateReferenceFiles()
    ScriptJS->>RefreshBtn: Restore original icon
    ScriptJS->>User: Show success notification
```

Sources: [ui/script.js:837-881](), [ui/script.js:860-881]()

## Audio Playback and Visualization

### WaveSurfer Integration

The interface uses WaveSurfer.js for audio visualization and playback control:

```mermaid
graph TB
    subgraph "Audio Player Components"
        WaveformContainer["div#waveform.waveform-container"]
        PlayButton["button#play-btn"]
        DownloadLink["a#download-link"]
        AudioPlayerControls["div.audio-player-controls"]
    end
    
    subgraph "WaveSurfer Instance"
        WaveSurferCreate["WaveSurfer.create()"]
        WaveformOptions["waveColor, progressColor, cursorColor"]
        EventHandlers["ready, play, pause, finish, error"]
    end
    
    subgraph "Audio Metadata"
        PlayerVoiceMode["span#player-voice-mode"]
        PlayerGenTime["span#player-gen-time"]
        AudioDuration["span#audio-duration"]
        PlayerFileDetails["span#player-voice-file-details"]
    end
    
    WaveformContainer --> WaveSurferCreate
    WaveSurferCreate --> WaveformOptions
    WaveSurferCreate --> EventHandlers
    PlayButton --> WaveSurferCreate
    DownloadLink --> AudioPlayerControls
    EventHandlers --> AudioDuration
    EventHandlers --> PlayerVoiceMode
```

The `initializeWaveSurfer()` function creates the audio player interface dynamically and handles theme-synchronized color updates.

Sources: [ui/script.js:428-527](), [ui/script.js:494-500](), [ui/index.html:39-40]()

### Audio Player State Management

```mermaid
stateDiagram-v2
    [*] --> Initializing
    Initializing --> Loading: wavesurfer.create(audioUrl)
    Loading --> Ready: WaveSurfer 'ready' event
    Loading --> Error: WaveSurfer 'error' event
    
    state Ready {
        [*] --> Paused
        Paused --> Playing: playBtn click
        Playing --> Paused: playBtn click
        Playing --> Finished: Audio ends
        Finished --> Paused: Auto-reset to start
    }
    
    Error --> [*]: Error notification shown
```

The player state affects button icons, duration display, and download link availability.

Sources: [ui/script.js:502-516](), [ui/script.js:518-525]()

## Configuration Management

### Server Configuration Interface

The interface provides a configuration panel for runtime server settings:

```mermaid
graph LR
    subgraph "Configuration Fields"
        ServerHost["input#config-server-host"]
        ServerPort["input#config-server-port"]
        TTSDevice["input#config-tts-engine-device"]
        DefaultVoiceId["input#config-tts-engine-default_voice_id"]
        ModelCachePath["input#config-paths-model_cache"]
        AudioFormat["input#config-audio_output-format"]
    end
    
    subgraph "Configuration Actions"
        SaveConfigBtn["button#save-config-btn"]
        RestartServerBtn["button#restart-server-btn"]
        ResetSettingsBtn["button#reset-settings-btn"]
    end
    
    subgraph "API Operations"
        SaveSettingsAPI["POST /save_settings"]
        RestartServerAPI["POST /restart_server"]
        ResetSettingsAPI["POST /reset_settings"]
    end
    
    ServerHost --> SaveConfigBtn
    ServerPort --> SaveConfigBtn
    TTSDevice --> SaveConfigBtn
    SaveConfigBtn --> SaveSettingsAPI
    RestartServerBtn --> RestartServerAPI
    ResetSettingsBtn --> ResetSettingsAPI
```

The `displayServerConfiguration()` function populates form fields from the loaded configuration, with certain fields marked as read-only.

Sources: [ui/index.html:433-501](), [ui/script.js:650-680](), [ui/script.js:682-712]()

### Generation Defaults Management

Users can save generation parameter defaults separately from server configuration:

```mermaid
sequenceDiagram
    participant User
    participant SaveBtn as "Save Generation Defaults Button"
    participant ScriptJS as "script.js"
    participant ConfigAPI as "Configuration API"
    
    User->>SaveBtn: Click save defaults
    SaveBtn->>ScriptJS: Trigger save handler
    ScriptJS->>ScriptJS: Collect slider values (temperature, exaggeration, etc.)
    ScriptJS->>ConfigAPI: POST /save_settings {generation_defaults: {...}}
    ConfigAPI->>ScriptJS: Success response
    ScriptJS->>ScriptJS: Update currentConfig.generation_defaults
    ScriptJS->>User: Show success notification
```

The saved defaults are applied during initial application setup and preset loading.

Sources: [ui/script.js:714-733](), [ui/script.js:266-275]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- models.py
- server.py

</details>



This document provides a comprehensive reference for the REST API endpoints exposed by the Chatterbox TTS Server. It covers request/response formats, parameters, error handling, and usage examples for programmatic text-to-speech generation and server management.

For information about the web interface that consumes these APIs, see [Web Interface](#5.1). For details about voice file management and configuration, see [Voice Management](#6).

## API Endpoint Overview

The server exposes multiple categories of endpoints serving different purposes:

```mermaid
graph TB
    subgraph "TTS Generation APIs"
        tts["/tts<br/>POST"]
        openai["/v1/audio/speech<br/>POST"]
    end
    
    subgraph "Configuration Management"
        save_settings["/save_settings<br/>POST"]
        reset_settings["/reset_settings<br/>POST"]
        restart_server["/restart_server<br/>POST"]
    end
    
    subgraph "File Management"
        upload_ref["/upload_reference<br/>POST"]
        upload_voice["/upload_predefined_voice<br/>POST"]
    end
    
    subgraph "UI Support APIs"
        initial_data["/api/ui/initial-data<br/>GET"]
        get_ref_files["/get_reference_files<br/>GET"]
        get_voices["/get_predefined_voices<br/>GET"]
    end
    
    subgraph "Web Interface"
        main_ui["/<br/>GET"]
    end
    
    tts --> CustomTTSRequest
    openai --> OpenAISpeechRequest
    save_settings --> config_yaml[config.yaml updates]
    upload_ref --> reference_audio[reference_audio/ directory]
    upload_voice --> voices[voices/ directory]
    
    style tts fill:#e1f5fe
    style openai fill:#e1f5fe
    style main_ui fill:#f3e5f5
```

**API Endpoint Categories**
*Sources: [server.py:221-950]()*

## Primary TTS Generation Endpoints

### POST /tts - Custom TTS Generation

The main endpoint for text-to-speech synthesis with full parameter control.

**Request Model: `CustomTTSRequest`**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `text` | string | Yes | - | Text to synthesize (min 1 character) |
| `voice_mode` | `"predefined"` \| `"clone"` | No | `"predefined"` | Voice source type |
| `predefined_voice_id` | string | Conditional | - | Voice filename (required if voice_mode="predefined") |
| `reference_audio_filename` | string | Conditional | - | Reference audio filename (required if voice_mode="clone") |
| `output_format` | `"wav"` \| `"opus"` | No | `"wav"` | Audio output format |
| `split_text` | boolean | No | `true` | Enable automatic text chunking |
| `chunk_size` | integer | No | `120` | Target characters per chunk (50-500) |
| `temperature` | float | No | config default | Generation randomness (0.0-1.5) |
| `exaggeration` | float | No | config default | Voice expressiveness (0.25-2.0) |
| `cfg_weight` | float | No | config default | Guidance strength (0.2-1.0) |
| `seed` | integer | No | config default | Generation seed (≥0) |
| `speed_factor` | float | No | config default | Playback speed (0.25-4.0) |
| `language` | string | No | config default | Text language hint |

**Response**
- **Success (200)**: `StreamingResponse` with audio data
  - Content-Type: `audio/wav` or `audio/opus`
  - Content-Disposition header with suggested filename
- **Error (400)**: Missing or invalid parameters
- **Error (404)**: Voice file not found
- **Error (500)**: Generation failure
- **Error (503)**: TTS model not loaded

**Example Request**
```json
{
  "text": "Hello world, this is a test of the text-to-speech system.",
  "voice_mode": "predefined",
  "predefined_voice_id": "sample_voice.wav",
  "output_format": "wav",
  "temperature": 0.7,
  "seed": 42
}
```

*Sources: [server.py:576-871](), [models.py:46-96]()*

### POST /v1/audio/speech - OpenAI Compatible Endpoint

OpenAI-compatible speech synthesis endpoint for drop-in replacement scenarios.

**Request Model: `OpenAISpeechRequest`**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `model` | string | Yes | - | Model identifier (ignored, uses chatterbox) |
| `input` | string | Yes | - | Text to synthesize |
| `voice` | string | Yes | - | Voice filename from predefined or reference directories |
| `response_format` | `"wav"` \| `"opus"` \| `"mp3"` | No | `"wav"` | Audio format |
| `speed` | float | No | `1.0` | Playback speed multiplier |
| `seed` | integer | No | config default | Generation seed |

**Voice Resolution Logic**
1. Check predefined voices directory (`voices/`) for exact filename match
2. Check reference audio directory (`reference_audio/`) for exact filename match  
3. Return 404 if file not found in either location

**Response**
- **Success (200)**: `StreamingResponse` with audio data
- **Error (404)**: Voice file not found
- **Error (503)**: TTS model not loaded

*Sources: [server.py:874-949](), [server.py:73-80]()*

## TTS Generation Request Flow

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI as "FastAPI Server"
    participant Validation as "Pydantic Validation"
    participant Engine as "engine.synthesize()"
    participant Utils as "utils module"
    participant FileSystem as "File System"
    
    Client->>FastAPI: "POST /tts with CustomTTSRequest"
    FastAPI->>Validation: "Validate request against models.py"
    Validation-->>FastAPI: "Validated CustomTTSRequest object"
    
    alt "voice_mode == 'predefined'"
        FastAPI->>FileSystem: "Check voices/{predefined_voice_id}"
    else "voice_mode == 'clone'"
        FastAPI->>FileSystem: "Check reference_audio/{reference_audio_filename}"
    end
    
    FileSystem-->>FastAPI: "Audio prompt path or 404 error"
    
    FastAPI->>Utils: "chunk_text_by_sentences() if split_text=true"
    Utils-->>FastAPI: "Text chunks array"
    
    loop "For each text chunk"
        FastAPI->>Engine: "synthesize(text, audio_prompt_path, params)"
        Engine-->>FastAPI: "Audio tensor + sample rate"
        FastAPI->>Utils: "apply_speed_factor() if speed_factor != 1.0"
        Utils-->>FastAPI: "Speed-adjusted audio tensor"
    end
    
    FastAPI->>Utils: "concatenate all audio segments"
    FastAPI->>Utils: "apply audio processing (trim, fix silence)"
    FastAPI->>Utils: "encode_audio() to target format"
    Utils-->>FastAPI: "Encoded audio bytes"
    
    FastAPI-->>Client: "StreamingResponse with audio data"
```

*Sources: [server.py:603-871](), [models.py:46-96]()*

## Configuration Management Endpoints

### POST /save_settings

Updates configuration values in `config.yaml` with partial data.

**Request Body**: JSON object with configuration updates
**Response Model**: `UpdateStatusResponse`

```json
{
  "message": "Settings saved successfully.",
  "restart_needed": true
}
```

**Restart Required For**: Changes to `server`, `tts_engine`, `paths`, or `model` sections.

*Sources: [server.py:292-330]()*

### POST /reset_settings

Resets all configuration to hardcoded defaults from `DEFAULT_CONFIG`.

**Response Model**: `UpdateStatusResponse` with `restart_needed: true`

*Sources: [server.py:333-356]()*

### POST /restart_server

Triggers server restart signal for managed environments.

**Response Model**: `UpdateStatusResponse` with advisory message about manual restart for local development.

*Sources: [server.py:359-371]()*

## File Management Endpoints

### POST /upload_reference

Uploads reference audio files for voice cloning to `reference_audio/` directory.

**Request**: `multipart/form-data` with file array
**Validation**: `.wav` and `.mp3` files only, duration limits from config
**Response**: JSON with uploaded filenames, errors, and updated file list

```json
{
  "message": "Processed 2 file(s).",
  "uploaded_files": ["voice_sample.wav"],
  "all_reference_files": ["voice_sample.wav", "existing_file.mp3"],
  "errors": [{"filename": "invalid.txt", "error": "Invalid file type"}]
}
```

*Sources: [server.py:404-485]()*

### POST /upload_predefined_voice

Uploads predefined voice files to `voices/` directory with similar validation.

*Sources: [server.py:488-570]()*

## UI Helper Endpoints

### GET /api/ui/initial-data

Provides comprehensive initialization data for the web interface.

**Response Structure**:
```json
{
  "config": "Full configuration from get_full_config_for_template()",
  "reference_files": "Array from utils.get_valid_reference_files()",
  "predefined_voices": "Array from utils.get_predefined_voices()",
  "presets": "Array loaded from ui/presets.yaml",
  "initial_gen_result": "Placeholder object for UI state"
}
```

*Sources: [server.py:241-288]()*

### GET /get_reference_files

Returns array of valid reference audio filenames from `reference_audio/` directory.

*Sources: [server.py:375-385]()*

### GET /get_predefined_voices  

Returns formatted array of predefined voices with display names and filenames.

**Response Format**:
```json
[
  {"display_name": "Voice Name", "filename": "voice_file.wav"},
  ...
]
```

*Sources: [server.py:388-400]()*

## Data Models and Validation

The API uses Pydantic models for request validation and response formatting:

```mermaid
classDiagram
    class CustomTTSRequest {
        +text: str
        +voice_mode: Literal["predefined", "clone"]
        +predefined_voice_id: Optional[str]
        +reference_audio_filename: Optional[str]
        +output_format: Optional[Literal["wav", "opus"]]
        +split_text: Optional[bool]
        +chunk_size: Optional[int]
        +temperature: Optional[float]
        +exaggeration: Optional[float]
        +cfg_weight: Optional[float]
        +seed: Optional[int]
        +speed_factor: Optional[float]
        +language: Optional[str]
    }
    
    class OpenAISpeechRequest {
        +model: str
        +input_: str
        +voice: str
        +response_format: Literal["wav", "opus", "mp3"]
        +speed: float
        +seed: Optional[int]
    }
    
    class UpdateStatusResponse {
        +message: str
        +restart_needed: Optional[bool]
    }
    
    class ErrorResponse {
        +detail: str
    }
    
    CustomTTSRequest --|> "validates against" : GenerationParams
    FastAPI --> CustomTTSRequest : "/tts endpoint"
    FastAPI --> OpenAISpeechRequest : "/v1/audio/speech endpoint"
    FastAPI --> UpdateStatusResponse : "config endpoints"
    FastAPI --> ErrorResponse : "error responses"
```

*Sources: [models.py:1-114]()*

## Error Handling and Status Codes

**Common HTTP Status Codes**:

| Code | Condition | Response Type |
|------|-----------|---------------|
| 200 | Successful operation | StreamingResponse or JSON |
| 400 | Invalid request parameters | ErrorResponse |
| 404 | Required resource not found | ErrorResponse |
| 500 | Internal server error | ErrorResponse |
| 503 | TTS model not loaded | ErrorResponse |

**Error Response Format**:
```json
{
  "detail": "Human-readable error description"
}
```

**Model Loading Check**: All TTS endpoints verify `engine.MODEL_LOADED` before processing requests.

*Sources: [server.py:616-621](), [models.py:98-102]()*

---

# Page: Voice Management

# Voice Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- reference_audio/Gianna.wav
- reference_audio/Robert.wav
- utils.py
- voices/Abigail.wav
- voices/Adrian.wav

</details>



This document covers the voice asset management system in Chatterbox TTS Server, including predefined voices, voice cloning capabilities, audio file handling, and the integration between voice assets and the TTS generation pipeline. For information about the TTS engine implementation, see [TTS Engine](#4.2). For details about the web interface voice selection, see [Web Interface](#5.1). For UI preset configurations, see [UI Presets and Examples](#6.3).

## Voice Asset Architecture

The Chatterbox TTS Server supports two primary voice modes: predefined voices and voice cloning using reference audio. Voice assets are organized in a structured directory layout that separates these two approaches.

### Voice Directory Structure

```mermaid
graph TD
    subgraph VoiceAssets["Voice Asset Storage"]
        VoicesDir["voices/"]
        RefAudioDir["reference_audio/"]
        OutputsDir["outputs/"]
    end
    
    subgraph ConfigMgr["Configuration Manager"]
        GetPredefinedPath["get_predefined_voices_path()"]
        GetRefAudioPath["get_reference_audio_path()"]
    end
    
    subgraph VoiceFiles["Voice Files"]
        PredefinedVoices["Predefined Voice Files<br/>.wav, .mp3, etc."]
        ReferenceFiles["Reference Audio Files<br/>Gianna.wav, Robert.wav"]
        GeneratedOutput["Generated Audio Output<br/>timestamped files"]
    end
    
    VoicesDir --> PredefinedVoices
    RefAudioDir --> ReferenceFiles
    OutputsDir --> GeneratedOutput
    
    GetPredefinedPath --> VoicesDir
    GetRefAudioPath --> RefAudioDir
    
    style VoiceAssets fill:#f9f9f9
    style ConfigMgr fill:#e1f5fe
```

**Voice Asset Directory Structure**

Sources: [utils.py:23](), [reference_audio/Gianna.wav:1](), [reference_audio/Robert.wav:1]()

## Voice Processing Pipeline

The voice management system integrates with the TTS generation pipeline through a sophisticated audio processing workflow that handles both predefined voices and reference audio for voice cloning.

### Voice Mode Selection and Processing

```mermaid
sequenceDiagram
    participant UI as "Web Interface"
    participant Server as "FastAPI Server"
    participant Config as "Configuration Manager"
    participant Utils as "Audio Utils"
    participant Engine as "TTS Engine"
    participant FS as "File System"
    
    UI->>Server: POST /tts with voice parameters
    Server->>Config: get_predefined_voices_path()
    Server->>Config: get_reference_audio_path()
    
    alt Predefined Voice Mode
        Server->>FS: Load from voices/ directory
        FS-->>Server: Voice audio data
    else Voice Cloning Mode
        Server->>FS: Load from reference_audio/
        FS-->>Server: Reference audio data
        Server->>Utils: validate_reference_audio()
    end
    
    Server->>Utils: Audio preprocessing
    Utils->>Utils: encode_audio()
    Utils->>Utils: apply_speed_factor()
    Utils->>Utils: trim_lead_trail_silence()
    Utils-->>Server: Processed audio
    
    Server->>Engine: synthesize() with voice data
    Engine-->>Server: Generated TTS audio
    
    Server->>Utils: Post-process output
    Utils->>Utils: fix_internal_silence()
    Utils->>FS: save_audio_to_file() to outputs/
```

**Voice Processing Sequence**

Sources: [utils.py:214-369](), [utils.py:575-750]()

## Audio Processing Functions

The voice management system relies heavily on audio processing utilities that handle various aspects of voice audio preparation and post-processing.

### Core Audio Processing Functions

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `encode_audio()` | Encodes audio arrays to various formats | `output_format` (opus, wav, mp3), `target_sample_rate` |
| `save_audio_to_file()` | Saves NumPy audio arrays to WAV files | `audio_array`, `sample_rate`, `file_path_str` |
| `save_audio_tensor_to_file()` | Saves PyTorch tensors using torchaudio | `audio_tensor`, `sample_rate`, `output_format` |
| `apply_speed_factor()` | Adjusts audio playback speed | `speed_factor`, preserves pitch with librosa |
| `trim_lead_trail_silence()` | Removes leading/trailing silence | `silence_threshold_db`, `min_silence_duration_ms` |
| `fix_internal_silence()` | Reduces long internal silences | `min_silence_to_fix_ms`, `max_allowed_silence_ms` |

Sources: [utils.py:214-472](), [utils.py:476-750]()

### Audio Format Support and Encoding

The system supports multiple audio formats with intelligent resampling and format-specific optimizations:

```mermaid
graph LR
    subgraph AudioInput["Audio Input"]
        NumpyArray["NumPy Array<br/>float32, [-1,1]"]
        TorchTensor["PyTorch Tensor<br/>CPU/GPU"]
    end
    
    subgraph Processing["Audio Processing"]
        Validation["Input Validation<br/>dtype conversion"]
        Resampling["Resampling<br/>librosa/torchaudio"]
        Effects["Audio Effects<br/>speed, silence trim"]
    end
    
    subgraph OutputFormats["Output Formats"]
        OpusFormat["Opus/OGG<br/>48kHz optimized"]
        WavFormat["WAV<br/>PCM 16-bit"]
        Mp3Format["MP3<br/>pydub encoding"]
    end
    
    NumpyArray --> Validation
    TorchTensor --> Validation
    Validation --> Resampling
    Resampling --> Effects
    Effects --> OpusFormat
    Effects --> WavFormat
    Effects --> Mp3Format
    
    style Processing fill:#f3e5f5
    style OutputFormats fill:#e8f5e8
```

**Audio Format Processing Pipeline**

Sources: [utils.py:214-369](), [utils.py:25-42]()

## Configuration Integration

Voice management integrates with the configuration system to provide flexible path management and runtime settings for voice assets.

### Configuration Functions for Voice Management

```mermaid
graph TD
    subgraph ConfigSystem["Configuration System"]
        ConfigManager["config_manager"]
        GetPredefinedPath["get_predefined_voices_path()"]
        GetRefAudioPath["get_reference_audio_path()"]
    end
    
    subgraph VoicePaths["Voice Asset Paths"]
        VoicesPath["voices/ directory path"]
        RefAudioPath["reference_audio/ path"]
        OutputsPath["outputs/ directory path"]
    end
    
    subgraph Utils["Utils Module"]
        AudioProcessing["Audio Processing Functions"]
        FileOperations["File System Operations"]
        PathValidation["Path Validation"]
    end
    
    ConfigManager --> GetPredefinedPath
    ConfigManager --> GetRefAudioPath
    GetPredefinedPath --> VoicesPath
    GetRefAudioPath --> RefAudioPath
    
    VoicesPath --> Utils
    RefAudioPath --> Utils
    OutputsPath --> Utils
    
    Utils --> AudioProcessing
    Utils --> FileOperations
    Utils --> PathValidation
    
    style ConfigSystem fill:#e8f5e8
    style Utils fill:#fff3e0
```

**Configuration Integration Architecture**

Sources: [utils.py:23]()

## File System Operations and Safety

The voice management system implements robust file handling with filename sanitization and safe file operations to prevent security issues and ensure reliable operation across different platforms.

### Filename Sanitization and Safety

The `sanitize_filename()` function provides comprehensive filename cleaning for voice asset management:

```mermaid
graph TD
    subgraph InputValidation["Input Validation"]
        EmptyCheck["Check for empty filename"]
        BaseNameExtract["Extract base filename"]
        WhitespaceStrip["Strip whitespace"]
    end
    
    subgraph CharacterSanitization["Character Sanitization"]
        SafeChars["Allow: a-z, A-Z, 0-9, ., _, -, space"]
        ReplaceUnsafe["Replace unsafe chars with _"]
        CollapseUnderscores["Collapse multiple underscores"]
    end
    
    subgraph LengthManagement["Length Management"]
        MaxLength["Max 100 characters"]
        PreserveExtension["Preserve file extension"]
        TruncateName["Truncate name portion"]
    end
    
    subgraph FallbackHandling["Fallback Handling"]
        GenerateUUID["Generate UUID if needed"]
        FinalValidation["Final validation check"]
    end
    
    EmptyCheck --> BaseNameExtract
    BaseNameExtract --> WhitespaceStrip
    WhitespaceStrip --> SafeChars
    SafeChars --> ReplaceUnsafe
    ReplaceUnsafe --> CollapseUnderscores
    CollapseUnderscores --> MaxLength
    MaxLength --> PreserveExtension
    PreserveExtension --> TruncateName
    TruncateName --> GenerateUUID
    GenerateUUID --> FinalValidation
    
    style InputValidation fill:#e1f5fe
    style CharacterSanitization fill:#f3e5f5
    style LengthManagement fill:#e8f5e8
    style FallbackHandling fill:#fff3e0
```

**Filename Sanitization Process**

Sources: [utils.py:60-121]()

## Advanced Audio Processing Features

The voice management system includes sophisticated audio processing capabilities that enhance voice quality and provide advanced manipulation options.

### Optional Library Integration

The system gracefully handles optional audio processing libraries:

| Library | Purpose | Fallback Behavior |
|---------|---------|------------------|
| `librosa` | Pitch-preserving speed adjustment, advanced resampling | Basic resampling, warning logged |
| `parselmouth` | Unvoiced segment detection and removal | Feature disabled, warning logged |
| `soundfile` | Primary audio I/O operations | Critical error, operation fails |
| `pydub` | MP3 encoding support | MP3 format unavailable |

### Audio Enhancement Functions

```mermaid
graph LR
    subgraph SilenceProcessing["Silence Processing"]
        TrimSilence["trim_lead_trail_silence()<br/>Remove start/end silence"]
        FixInternal["fix_internal_silence()<br/>Reduce long pauses"]
    end
    
    subgraph VoiceEnhancement["Voice Enhancement"]
        RemoveUnvoiced["remove_long_unvoiced_segments()<br/>Parselmouth-based"]
        SpeedAdjust["apply_speed_factor()<br/>Pitch-preserving"]
    end
    
    subgraph QualityControl["Quality Control"]
        ValidateAudio["Audio validation checks"]
        FormatNormalization["Format normalization"]
        ErrorHandling["Graceful error handling"]
    end
    
    TrimSilence --> ValidateAudio
    FixInternal --> ValidateAudio
    RemoveUnvoiced --> FormatNormalization
    SpeedAdjust --> FormatNormalization
    ValidateAudio --> ErrorHandling
    FormatNormalization --> ErrorHandling
    
    style SilenceProcessing fill:#e1f5fe
    style VoiceEnhancement fill:#f3e5f5
    style QualityControl fill:#e8f5e8
```

**Advanced Audio Processing Features**

Sources: [utils.py:575-838](), [utils.py:25-56](), [utils.py:476-573]()

## Reference Audio Examples

The system includes sample reference audio files that demonstrate the voice cloning capabilities and serve as examples for users setting up their own voice cloning assets.

### Included Reference Audio Files

| File | Purpose | Format |
|------|---------|--------|
| `Gianna.wav` | Female voice reference sample | WAV, 22050Hz |
| `Robert.wav` | Male voice reference sample | WAV, 22050Hz |

These files are stored in the `reference_audio/` directory and can be accessed through the configuration system's `get_reference_audio_path()` function.

Sources: [reference_audio/Gianna.wav:1-3](), [reference_audio/Robert.wav:1-3]()

---

# Page: Predefined Voices

# Predefined Voices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config.py
- config.yaml
- voices/Abigail.wav
- voices/Adrian.wav

</details>



This document covers the predefined voice system in the Chatterbox TTS Server, including voice asset management, configuration, and file organization. Predefined voices are audio samples stored in the server that can be immediately selected for text-to-speech generation without requiring user-uploaded reference audio.

For information about voice cloning using user-uploaded reference audio, see [Voice Cloning and Reference Audio](#6.2). For UI preset configurations that include predefined voice selections, see [UI Presets and Examples](#6.3). For the underlying configuration system, see [Configuration System](#4.3).

## Overview

The predefined voice system provides a collection of pre-loaded voice samples that users can select for immediate TTS generation. These voices are stored as audio files in a designated directory and managed through the configuration system. Unlike voice cloning, predefined voices require no additional audio upload from users.

### Predefined Voice Configuration Flow

```mermaid
graph TD
    ConfigYAML["config.yaml"] --> ConfigManager["YamlConfigManager"]
    ConfigManager --> PredefinedPath["get_predefined_voices_path()"]
    ConfigManager --> DefaultVoice["get_default_voice_id()"]
    ConfigManager --> UILimit["max_predefined_voices_in_dropdown"]
    
    PredefinedPath --> VoicesDir["voices/ directory"]
    DefaultVoice --> DefaultFile["Emily.wav"]
    UILimit --> WebUI["Web Interface Dropdown"]
    
    VoicesDir --> AudioFiles["*.wav audio files"]
    FastAPI["FastAPI /tts endpoint"] --> TTS["TTS Generation"]
    WebUI --> FastAPI
    AudioFiles --> TTS
    DefaultFile --> TTS
```

**Sources:** [config.yaml:15-16](), [config.py:745-754](), [config.py:769-774]()

## Configuration Management

The predefined voice system is configured through several key settings in the configuration system:

| Configuration Key | Purpose | Default Value |
|-------------------|---------|---------------|
| `tts_engine.predefined_voices_path` | Directory containing voice files | `voices` |
| `tts_engine.default_voice_id` | Default voice filename | `Emily.wav` |
| `ui.max_predefined_voices_in_dropdown` | UI dropdown limit | `50` |

### Configuration Access Functions

The configuration system provides type-safe accessors for predefined voice settings:

- `get_predefined_voices_path()` - Returns the `Path` object for the voices directory
- `get_default_voice_id()` - Returns the string filename of the default voice
- Configuration values can be modified through `YamlConfigManager.update_and_save()`

**Sources:** [config.py:745-754](), [config.py:769-774](), [config.yaml:15-17](), [config.yaml:51]()

## Directory Structure and File Organization

### Voice File Storage Architecture

```mermaid
graph LR
    Root["/"] --> VoicesDir["voices/"]
    VoicesDir --> Emily["Emily.wav"]
    VoicesDir --> OtherVoices["Other *.wav files"]
    
    ConfigPath["tts_engine.predefined_voices_path"] --> VoicesDir
    DefaultID["tts_engine.default_voice_id"] --> Emily
    
    EnsureAbsolute["get_predefined_voices_path(ensure_absolute=True)"] --> AbsolutePath["Absolute Path Resolution"]
    VoicesDir --> EnsureAbsolute
```

**Sources:** [config.py:745-754](), [config.yaml:15-16]()

The predefined voices are organized in a single directory structure:

- **Base Directory**: Configured via `tts_engine.predefined_voices_path` (default: `voices/`)
- **File Format**: Audio files, typically WAV format
- **Naming**: Filenames serve as voice identifiers in the UI and API
- **Path Resolution**: The configuration system can return absolute or relative paths

### Directory Creation

When the configuration system initializes, it automatically creates the predefined voices directory if it doesn't exist through the `_ensure_default_paths_exist()` function. This ensures the voice storage location is always available.

**Sources:** [config.py:109-127](), [config.py:118]()

## Default Voice Selection

The system designates one predefined voice as the default through the `default_voice_id` configuration:

### Default Voice Resolution

```mermaid
sequenceDiagram
    participant API as "FastAPI Request"
    participant Config as "YamlConfigManager"
    participant Default as "get_default_voice_id()"
    participant VoicesPath as "get_predefined_voices_path()"
    participant FileSystem as "voices/ directory"
    
    API->>Config: "Request TTS without voice specified"
    Config->>Default: "get_default_voice_id()"
    Default-->>Config: "Emily.wav"
    Config->>VoicesPath: "get_predefined_voices_path()"
    VoicesPath-->>Config: "voices/ path"
    Config->>FileSystem: "Load voices/Emily.wav"
    FileSystem-->>API: "Audio data for synthesis"
```

**Sources:** [config.py:769-774](), [config.yaml:17]()

The default voice (`Emily.wav`) is used when:
- No specific voice is selected in the web UI
- API requests omit voice specification
- Voice cloning mode is disabled

## UI Integration

The predefined voice system integrates with the web interface through several mechanisms:

### Voice Dropdown Population

The UI limits the number of predefined voices displayed in dropdown menus through `max_predefined_voices_in_dropdown`. This prevents UI performance issues when large numbers of voice files are present.

### UI State Persistence

The configuration system maintains UI state for predefined voice selections:

- `ui_state.last_voice_mode` - Tracks whether predefined or cloning mode was last used
- `ui_state.last_predefined_voice` - Remembers the last selected predefined voice

**Sources:** [config.yaml:39-40](), [config.yaml:51]()

## Adding New Predefined Voices

To add new predefined voices to the system:

1. **Place Audio Files**: Copy voice audio files to the directory specified by `tts_engine.predefined_voices_path`
2. **File Format**: Use WAV format for best compatibility (other formats may work depending on audio processing libraries)
3. **Naming**: Choose descriptive filenames as they appear as identifiers in the UI
4. **No Configuration Changes**: New files are automatically discovered by the system
5. **Default Voice**: Optionally update `tts_engine.default_voice_id` to specify a new default

### Voice File Requirements

- **Duration**: No specific duration requirements, but shorter samples (5-30 seconds) are typically more effective
- **Quality**: Higher quality audio produces better TTS results
- **Content**: Should contain clear speech examples of the desired voice characteristics

**Sources:** [config.yaml:15-17](), [config.py:745-754]()

The predefined voice system provides a straightforward way to offer immediate voice options without requiring users to upload reference audio, making it ideal for quick testing and common use cases.

---

# Page: Voice Cloning and Reference Audio

# Voice Cloning and Reference Audio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- reference_audio/Gianna.wav
- reference_audio/Robert.wav
- server.py
- utils.py

</details>



This document covers the voice cloning capabilities and reference audio management in the Chatterbox TTS Server. It explains how users can upload reference audio files to clone voices, how the system validates and processes these files, and the technical implementation details for voice cloning functionality. For information about predefined voices that come built-in with the system, see [Predefined Voices](#6.1). For the overall voice management system architecture, see [Voice Management](#6).

## Overview

The Chatterbox TTS Server supports two distinct voice modes: predefined voices and voice cloning using reference audio. Voice cloning allows users to upload their own audio samples and generate speech that mimics the characteristics of the uploaded voice. This functionality is implemented through a combination of file upload endpoints, validation utilities, and integration with the core TTS engine.

The system maintains separate directories for predefined voices (`voices/`) and reference audio files (`reference_audio/`), with distinct handling and validation processes for each type.

**Voice Cloning Data Flow**
```mermaid
graph TD
    User[User] --> UploadUI["Web UI Upload"]
    User --> UploadAPI["/upload_reference API"]
    
    UploadUI --> UploadAPI
    UploadAPI --> sanitize_filename["utils.sanitize_filename()"]
    sanitize_filename --> validate_reference_audio["utils.validate_reference_audio()"]
    
    validate_reference_audio --> CheckDuration["Check max_reference_duration_sec"]
    validate_reference_audio --> CheckFormat["Validate .wav/.mp3 format"]
    validate_reference_audio --> CheckFile["sf.info() file validation"]
    
    CheckDuration --> SaveFile["Save to reference_audio/"]
    CheckFormat --> SaveFile
    CheckFile --> SaveFile
    
    SaveFile --> get_valid_reference_files["utils.get_valid_reference_files()"]
    get_valid_reference_files --> TTSRequest["/tts voice_mode=clone"]
    
    TTSRequest --> VoiceResolution["Resolve reference_audio_filename"]
    VoiceResolution --> EngineCall["engine.synthesize()"]
    EngineCall --> AudioOutput["Generated Audio"]
```

Sources: [server.py:404-486](), [utils.py:1094-1123](), [utils.py:1202-1242]()

## Reference Audio Management

Reference audio files are stored in the `reference_audio/` directory and are used specifically for voice cloning operations. The system provides comprehensive management capabilities including upload, validation, and retrieval.

### File Upload Process

The reference audio upload process is handled by the `/upload_reference` endpoint, which accepts multiple files and performs validation on each:

| Step | Function/Component | Purpose |
|------|-------------------|---------|
| 1 | `sanitize_filename()` | Clean and secure uploaded filenames |
| 2 | Format validation | Ensure files are `.wav` or `.mp3` |
| 3 | `validate_reference_audio()` | Check file integrity and duration |
| 4 | Duration check | Enforce `max_reference_duration_sec` limit |
| 5 | File save | Store validated files in `reference_audio/` |

The upload endpoint returns a comprehensive response including successfully uploaded files, any errors encountered, and the complete list of available reference files.

Sources: [server.py:404-486](), [utils.py:60-122](), [utils.py:1202-1242]()

### Validation Requirements

Reference audio files must meet specific criteria to be accepted by the system:

- **Format**: Only `.wav` and `.mp3` files are supported
- **Duration**: Configurable maximum duration via `audio_output.max_reference_duration_sec` (default: 30 seconds)
- **File integrity**: Must be readable by the `soundfile` library
- **Filename safety**: Automatically sanitized to prevent directory traversal attacks

The `validate_reference_audio()` function performs comprehensive checks and returns detailed error messages for failed validation attempts.

Sources: [utils.py:1202-1242](), [server.py:447-462]()

## Voice Cloning Process

Voice cloning is activated when a TTS request specifies `voice_mode: "clone"` and provides a `reference_audio_filename`. The process integrates seamlessly with the main TTS generation pipeline.

**Voice Cloning Implementation Flow**
```mermaid
graph LR
    TTSRequest["CustomTTSRequest"] --> VoiceModeCheck{"voice_mode == 'clone'?"}
    VoiceModeCheck -->|Yes| ValidateFilename["Check reference_audio_filename"]
    VoiceModeCheck -->|No| PredefinedPath["Handle predefined voice"]
    
    ValidateFilename --> ResolveFile["get_reference_audio_path() / filename"]
    ResolveFile --> FileExists{"File exists?"}
    FileExists -->|No| HTTPException404["HTTPException 404"]
    FileExists -->|Yes| ValidateAudio["validate_reference_audio()"]
    
    ValidateAudio --> ValidationPass{"Valid?"}
    ValidationPass -->|No| HTTPException400["HTTPException 400"]
    ValidationPass -->|Yes| SetPromptPath["audio_prompt_path_for_engine = file_path"]
    
    SetPromptPath --> EngineSynthesize["engine.synthesize(audio_prompt_path=str(path))"]
    EngineSynthesize --> AudioGeneration["Generated Audio Output"]
```

Sources: [server.py:649-675](), [server.py:665-670](), [engine.py]()

### Integration with TTS Engine

When performing voice cloning, the system passes the validated reference audio file path to the `engine.synthesize()` function as the `audio_prompt_path` parameter. The TTS engine uses this audio to learn voice characteristics and apply them to the generated speech.

The voice cloning process supports all standard TTS parameters including temperature, exaggeration, cfg_weight, and seed, allowing fine-tuning of the cloned voice output.

Sources: [server.py:709-734](), [engine.py]()

## File System Organization

The voice management system uses a well-defined directory structure to organize different types of voice assets:

```
project_root/
├── reference_audio/          # Voice cloning source files
│   ├── user_sample_1.wav
│   ├── custom_voice.mp3
│   └── ...
├── voices/                   # Predefined voice files
│   ├── default_voice.wav
│   ├── narrator.mp3
│   └── ...
└── outputs/                  # Generated audio files
    ├── tts_output_20240101_120000.wav
    └── ...
```

### Directory Management

The system automatically creates required directories during startup and provides utility functions to interact with them:

- `get_reference_audio_path()` - Returns configured reference audio directory
- `get_predefined_voices_path()` - Returns configured predefined voices directory  
- `get_valid_reference_files()` - Scans and returns available reference files
- `get_predefined_voices()` - Scans and formats predefined voice list

Sources: [server.py:140-151](), [utils.py:1094-1123](), [utils.py:1125-1200](), [config.py]()

## API Endpoints

The system provides multiple API endpoints for managing reference audio and voice cloning functionality:

### Reference Audio Management

| Endpoint | Method | Purpose | Key Functions |
|----------|--------|---------|---------------|
| `/upload_reference` | POST | Upload reference audio files | `sanitize_filename()`, `validate_reference_audio()` |
| `/get_reference_files` | GET | List available reference files | `get_valid_reference_files()` |
| `/api/ui/initial-data` | GET | UI initialization data including reference files | `get_valid_reference_files()` |

### TTS Generation with Voice Cloning

| Endpoint | Method | Voice Mode Support | Key Parameters |
|----------|--------|--------------------|----------------|
| `/tts` | POST | `voice_mode: "clone"` | `reference_audio_filename` |
| `/v1/audio/speech` | POST | OpenAI-compatible voice cloning | `voice` (filename in either directory) |

**API Request Flow for Voice Cloning**
```mermaid
sequenceDiagram
    participant Client
    participant FastAPI as "FastAPI (/tts)"
    participant ConfigManager as "config_manager"
    participant Utils as "utils module"
    participant Engine as "TTS Engine"
    participant FileSystem as "reference_audio/"
    
    Client->>FastAPI: "POST /tts {voice_mode: 'clone', reference_audio_filename: 'voice.wav'}"
    FastAPI->>ConfigManager: "get_reference_audio_path()"
    ConfigManager-->>FastAPI: "Path object"
    
    FastAPI->>FileSystem: "Check file exists: reference_audio/voice.wav"
    FileSystem-->>FastAPI: "File found"
    
    FastAPI->>Utils: "validate_reference_audio(path, max_duration)"
    Utils->>FileSystem: "sf.info(file_path)"
    FileSystem-->>Utils: "Audio metadata"
    Utils-->>FastAPI: "(True, 'Valid')"
    
    FastAPI->>Engine: "synthesize(text, audio_prompt_path=str(path), ...)"
    Engine-->>FastAPI: "(audio_tensor, sample_rate)"
    
    FastAPI-->>Client: "StreamingResponse (generated audio)"
```

Sources: [server.py:404-486](), [server.py:375-385](), [server.py:603-872](), [server.py:874-949]()

### OpenAI Compatibility

The `/v1/audio/speech` endpoint provides OpenAI-compatible voice cloning by checking both the predefined voices and reference audio directories for the specified voice file. This allows seamless integration with applications expecting OpenAI's speech API format.

Sources: [server.py:874-949](), [server.py:877-889]()

## Configuration Options

Voice cloning behavior can be customized through configuration settings:

| Setting | Location | Default | Purpose |
|---------|----------|---------|---------|
| `audio_output.max_reference_duration_sec` | `config.yaml` | 30 | Maximum duration for reference audio files |
| `paths.reference_audio` | `config.yaml` | `./reference_audio` | Directory for reference audio files |
| `paths.predefined_voices` | `config.yaml` | `./voices` | Directory for predefined voices |

These settings can be modified through the web UI settings panel or by directly editing the configuration file.

Sources: [server.py:447-452](), [config.py](), [server.py:292-331]()

---

# Page: UI Presets and Examples

# UI Presets and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ui/presets.yaml
- ui/script.js

</details>



This document covers the preset system that provides predefined text samples and generation parameters for quick testing and demonstration of the TTS server capabilities. The preset system enables users to rapidly explore different voice generation scenarios without manually configuring parameters.

For information about voice configuration and management, see [Predefined Voices](#6.1) and [Voice Cloning and Reference Audio](#6.2). For details about the web interface implementation, see [Web Interface](#5.1).

## Purpose and Structure

The preset system consists of predefined combinations of text content and generation parameters stored in [ui/presets.yaml:1-86](). These presets serve multiple purposes:

- **Quality Testing**: Demonstrate TTS output across different content types
- **Parameter Exploration**: Show optimal settings for various scenarios  
- **Feature Validation**: Test specific functionality like text chunking and punctuation handling
- **User Onboarding**: Provide immediate examples for new users

## Preset File Format

Each preset in [ui/presets.yaml:7-86]() follows a consistent YAML structure:

| Field | Type | Description |
|-------|------|-------------|
| `name` | String | Display name shown in the UI |
| `text` | String | Multi-line text content to synthesize |
| `params` | Object | Generation parameters and voice settings |

### Parameter Schema

The `params` object contains TTS generation settings:

| Parameter | Type | Range | Purpose |
|-----------|------|-------|---------|
| `temperature` | Float | 0.0-1.0 | Controls randomness in generation |
| `exaggeration` | Float | 0.0-2.0 | Adjusts expressiveness level |
| `cfg_weight` | Float | 0.0-1.0 | Classifier-free guidance strength |
| `speed_factor` | Float | 0.5-2.0 | Audio playback speed multiplier |
| `seed` | Integer | Any | Reproducibility seed |
| `language` | String | "en", etc. | Target language code |

**Sources:** [ui/presets.yaml:11-17](), [ui/presets.yaml:22-28]()

## Available Preset Categories

### Content Type Presets

```mermaid
graph TB
    subgraph "Content Categories"
        StandardNarration["Standard Narration<br/>Educational content"]
        ExpressiveMonologue["Expressive Monologue<br/>Dramatic literature"]
        TechnicalExplanation["Technical Explanation<br/>Scientific content"]
        UpbeatAdvertisement["Upbeat Advertisement<br/>Marketing copy"]
    end
    
    subgraph "Testing Presets"
        PunctuationTest["Simple Punctuation Test<br/>Basic speech patterns"]
        ChunkingTest["Thoughtful Reflection<br/>Long text chunking"]
        StoryExcerpt["Long Story Excerpt<br/>Extended narrative"]
    end
    
    subgraph "Parameter Variations"
        LowExaggeration["exaggeration: 0.4<br/>Neutral delivery"]
        HighExaggeration["exaggeration: 1.3<br/>Energetic delivery"]
        DramaticExaggeration["exaggeration: 1.1<br/>Dramatic effect"]
    end
    
    StandardNarration --> LowExaggeration
    ExpressiveMonologue --> DramaticExaggeration
    UpbeatAdvertisement --> HighExaggeration
```

**Sources:** [ui/presets.yaml:7-18](), [ui/presets.yaml:19-29](), [ui/presets.yaml:41-51]()

### Specialized Testing Presets

Two presets specifically target chunking functionality for long text processing:

1. **Thoughtful Reflection** [ui/presets.yaml:52-62]() - Tests philosophical content with moderate length
2. **Long Story Excerpt** [ui/presets.yaml:74-86]() - Classic literature excerpt testing extended narrative

Both use longer text content to validate the text chunking system's ability to maintain voice consistency across segments.

## UI Integration and Data Flow

```mermaid
sequenceDiagram
    participant YAMLFile as "presets.yaml"
    participant ServerAPI as "/api/ui/initial-data"
    participant ScriptJS as "script.js"
    participant PresetContainer as "preset-button elements"
    participant TTSForm as "TTS Form Fields"
    
    YAMLFile->>ServerAPI: "Loaded at server startup"
    ScriptJS->>ServerAPI: "fetchInitialData()"
    ServerAPI->>ScriptJS: "appPresets array"
    ScriptJS->>ScriptJS: "populatePresets()"
    ScriptJS->>PresetContainer: "Create preset buttons"
    
    Note over PresetContainer: User clicks preset button
    PresetContainer->>ScriptJS: "applyPreset(presetData)"
    ScriptJS->>TTSForm: "Update text and parameters"
    ScriptJS->>ScriptJS: "debouncedSaveState()"
```

**Sources:** [ui/script.js:220-246](), [ui/script.js:352-371](), [ui/script.js:373-406]()

## Implementation Details

### Preset Button Generation

The client-side code dynamically creates preset buttons in [ui/script.js:353-371]():

```javascript
appPresets.forEach((preset, index) => {
    const button = document.createElement('button');
    button.id = `preset-btn-${index}`;
    button.className = 'preset-button';
    button.addEventListener('click', () => applyPreset(preset));
});
```

### Parameter Application Logic

When a preset is applied via [ui/script.js:373-406](), the system:

1. **Updates Text Content**: Sets `textArea.value` and character count
2. **Applies Generation Parameters**: Updates sliders for temperature, exaggeration, etc.
3. **Handles Voice Selection**: Switches between predefined voice and clone modes if specified
4. **Persists State**: Triggers debounced save to maintain UI state

### Default Preset Loading

If no text is present on initial load, the system automatically applies the "Standard Narration" preset or falls back to the first available preset [ui/script.js:278-282]().

## Preset Parameter Optimization

### Voice Expression Tuning

| Preset Type | Temperature | Exaggeration | Purpose |
|-------------|-------------|--------------|---------|
| Standard Narration | 0.8 | 0.4 | Balanced, clear delivery |
| Technical Content | 0.85 | 0.4 | Precise, authoritative |
| Advertisement | 0.8 | 1.3 | High energy, engaging |
| Dramatic | 0.75 | 1.1 | Emotional depth |

### Chunking Test Configuration

Long-form presets use specific settings to validate chunking behavior:

- **Chunk Size Dependency**: Effectiveness depends on `chunk_size` slider setting
- **Seed Consistency**: Fixed seeds ensure reproducible chunking results
- **Voice Mode**: Works with both predefined and cloned voices

**Sources:** [ui/presets.yaml:55-61](), [ui/presets.yaml:79-85]()

## Adding Custom Presets

To add new presets:

1. **Edit Preset File**: Modify [ui/presets.yaml:1-86]() following the established schema
2. **Restart Server**: Presets are loaded at startup time
3. **Validate Structure**: Ensure YAML syntax and required fields are correct
4. **Test Parameters**: Verify parameter values are within valid ranges

### Example Custom Preset

```yaml
- name: "Custom Example"
  text: |
    Your custom text content here.
  params:
    temperature: 0.8
    exaggeration: 0.5
    cfg_weight: 0.5
    seed: 12345
    speed_factor: 1.0
    language: "en"
```

**Sources:** [ui/presets.yaml:7-17]()

---

# Page: Development and Maintenance

# Development and Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitattributes
- .gitignore
- LICENSE
- download_model.py

</details>



This section covers development workflows, project structure organization, and maintenance tasks for the Chatterbox TTS Server. It provides guidance for developers working on the codebase, setting up development environments, and managing system dependencies.

For information about the specific directory layout and file organization, see [Project Structure](#7.1). For details about model downloading and caching mechanisms, see [Model Management](#7.2).

## Development Workflow Overview

The Chatterbox TTS Server follows a standard Python development workflow with containerized deployment options. The development cycle involves local testing, dependency management, and model preparation before deployment.

### Development Environment Types

```mermaid
graph TD
    subgraph "Development Environments"
        LocalDev["Local Development<br/>python server.py"]
        ContainerDev["Containerized Development<br/>docker-compose.yml"]
        ColabDev["Cloud Development<br/>Chatterbox_TTS_Colab_Demo.ipynb"]
    end
    
    subgraph "Core Dependencies"
        PythonDeps["Python Dependencies<br/>requirements.txt"]
        NvidiaDeps["NVIDIA Dependencies<br/>requirements-nvidia.txt"]
        ROCmDeps["AMD ROCm Dependencies<br/>requirements-rocm.txt"]
    end
    
    subgraph "Model Management"
        ModelDownload["download_model.py<br/>download_engine_files()"]
        ModelCache["model_cache/<br/>Local Model Storage"]
        HfHub["huggingface_hub<br/>hf_hub_download()"]
    end
    
    subgraph "Development Tools"
        GitIgnore[".gitignore<br/>Exclusion Rules"]
        GitAttribs[".gitattributes<br/>Text Normalization"]
        License["LICENSE<br/>MIT License"]
    end
    
    LocalDev --> PythonDeps
    ContainerDev --> NvidiaDeps
    ContainerDev --> ROCmDeps
    ColabDev --> PythonDeps
    
    LocalDev --> ModelDownload
    ContainerDev --> ModelDownload
    ModelDownload --> HfHub
    HfHub --> ModelCache
    
    LocalDev --> GitIgnore
    ContainerDev --> GitIgnore
    
    style ModelDownload fill:#e1f5fe
    style ModelCache fill:#f3e5f5
```

**Development Environment Architecture**

Sources: [.gitignore:1-49](), [download_model.py:1-107](), [LICENSE:1-22](), [.gitattributes:1-3]()

## Project Structure and File Organization

The project follows a flat structure with clear separation between core functionality, configuration, user interface, and data assets.

### Repository File Organization

```mermaid
graph LR
    subgraph "Version Control"
        GitIgnore[".gitignore<br/>Exclusion Patterns"]
        GitAttribs[".gitattributes<br/>Line Ending Rules"]
        License["LICENSE<br/>MIT License Terms"]
    end
    
    subgraph "Ignored Directories"
        OutputsDir["outputs/<br/>Generated Audio Files"]
        VoicesDir["voices/<br/>Predefined Voice Assets"]
        RefAudioDir["reference_audio/<br/>Voice Clone Samples"]
        ModelCacheDir["model_cache/<br/>Downloaded Model Files"]
        TempAudioDir["temp_audio_outputs/<br/>Temporary Audio Storage"]
    end
    
    subgraph "Python Artifacts"
        PycacheDir["__pycache__/<br/>Compiled Python Cache"]
        IpynbCheckpoints[".ipynb_checkpoints/<br/>Jupyter Notebook Cache"]
        VenvDir["venv/<br/>Virtual Environment"]
        EggInfo["*.egg-info/<br/>Package Metadata"]
    end
    
    subgraph "IDE and OS Files"
        IdeaDir[".idea/<br/>JetBrains IDE Settings"]
        VscodeDir[".vscode/<br/>VS Code Settings"]
        DsStore[".DS_Store<br/>macOS Finder Info"]
        EnvFile[".env<br/>Environment Variables"]
    end
    
    GitIgnore --> OutputsDir
    GitIgnore --> VoicesDir
    GitIgnore --> RefAudioDir
    GitIgnore --> ModelCacheDir
    GitIgnore --> TempAudioDir
    
    GitIgnore --> PycacheDir
    GitIgnore --> IpynbCheckpoints
    GitIgnore --> VenvDir
    GitIgnore --> EggInfo
    
    GitIgnore --> IdeaDir
    GitIgnore --> VscodeDir
    GitIgnore --> DsStore
    GitIgnore --> EnvFile
    
    style GitIgnore fill:#e1f5fe
    style ModelCacheDir fill:#f3e5f5
```

**File Organization and Version Control Exclusions**

The `.gitignore` file defines comprehensive exclusion patterns for various categories of files that should not be tracked in version control.

| Category | Pattern Examples | Purpose |
|----------|------------------|---------|
| Python Cache | `*.pyc`, `__pycache__/` | Compiled Python bytecode |
| Build Artifacts | `dist/`, `*.egg-info/` | Package distribution files |
| Development Tools | `.idea/`, `.vscode/` | IDE configuration files |
| Virtual Environments | `venv/`, `.venv/` | Python virtual environments |
| User Data | `outputs/`, `voices/` | Generated and user-provided content |
| Model Cache | `model_cache/` | Downloaded ML model files |
| System Files | `.DS_Store`, `Thumbs.db` | OS-generated metadata |

Sources: [.gitignore:1-49]()

## Model Management and Dependencies

The system includes automated model downloading and caching functionality to manage the ChatterboxTTS model components.

### Model Download System

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant DownloadScript as "download_model.py<br/>download_engine_files()"
    participant ConfigMgr as "config_manager<br/>YamlConfigManager"
    participant HfHub as "huggingface_hub<br/>hf_hub_download()"
    participant LocalCache as "model_cache/<br/>Local Storage"
    
    Dev->>DownloadScript: "python download_model.py"
    DownloadScript->>ConfigMgr: "get_string('paths.model_cache')"
    ConfigMgr-->>DownloadScript: "./model_cache"
    DownloadScript->>ConfigMgr: "get_string('model.repo_id')"
    ConfigMgr-->>DownloadScript: "ResembleAI/chatterbox"
    
    loop "For each CHATTERBOX_MODEL_FILES"
        DownloadScript->>HfHub: "hf_hub_download(repo_id, filename)"
        HfHub-->>LocalCache: "Download model file"
        LocalCache-->>DownloadScript: "File path"
    end
    
    DownloadScript-->>Dev: "All files downloaded successfully"
```

**Model Download Process Flow**

The `download_model.py` script manages the automatic downloading of required model components from Hugging Face Hub.

### Required Model Files

The system requires specific model files defined in the `CHATTERBOX_MODEL_FILES` constant:

| File | Purpose | Description |
|------|---------|-------------|
| `ve.pt` | Voice Encoder | Voice embedding model |
| `t3_cfg.pt` | T3 Model | Transformer Text-to-Token model |
| `s3gen.pt` | S3Gen Model | Token-to-Waveform generation model |
| `tokenizer.json` | Text Tokenizer | Text preprocessing configuration |
| `conds.pt` | Default Conditioning | Default voice conditioning data |

Sources: [download_model.py:30-36]()

### Download Function Implementation

The `download_engine_files()` function handles the complete model download process:

- Retrieves configuration from `config_manager` for cache path and repository ID
- Creates the local cache directory if it doesn't exist
- Downloads each required file using `hf_hub_download()`
- Provides comprehensive logging for download progress and errors
- Returns success/failure status for the overall operation

Key configuration parameters:
- Cache directory: `config_manager.get_string("paths.model_cache", "./model_cache")`
- Repository ID: `config_manager.get_string("model.repo_id", "ResembleAI/chatterbox")`

Sources: [download_model.py:39-96]()

## Development Environment Setup

### Dependency Management

The project supports multiple dependency configurations for different hardware accelerations:

| File | Target Environment | GPU Support |
|------|-------------------|-------------|
| `requirements.txt` | CPU-only development | None |
| `requirements-nvidia.txt` | NVIDIA GPU development | CUDA 12.1 |
| `requirements-rocm.txt` | AMD GPU development | ROCm platform |

### Version Control Configuration

The repository includes standard version control configuration:

- **Line Ending Normalization**: [.gitattributes:1-2]() ensures consistent line endings across platforms with `* text=auto`
- **License**: [LICENSE:1-22]() provides MIT license terms for open source distribution
- **File Exclusions**: [.gitignore:1-49]() prevents tracking of generated files, caches, and user data

Sources: [.gitattributes:1-3](), [LICENSE:1-22](), [.gitignore:1-49]()

## Maintenance Tasks

### Model Cache Management

The model cache directory (`model_cache/`) stores downloaded model files locally. Key maintenance considerations:

- Cache directory location is configurable through `config.yaml`
- Model files are downloaded on-demand when not present locally
- The cache directory is excluded from version control to prevent large file commits
- Manual cache clearing may be needed if model files become corrupted

### Log File Management

The system generates log files that require periodic cleanup:

- Log files are excluded from version control via `*.log` pattern
- Logging configuration is handled in the download script and main application
- Log levels and output formats can be adjusted for debugging

Sources: [.gitignore:47-48](), [download_model.py:12-17]()

### Development Data Cleanup

Several directories contain generated or user-provided data that may need periodic maintenance:

- `outputs/` - Generated audio files from TTS synthesis
- `reference_audio/` - User-provided voice cloning samples  
- `temp_audio_outputs/` - Temporary audio processing files
- `voices/` - Predefined voice asset files

These directories are excluded from version control but may accumulate files during development and testing.

Sources: [.gitignore:35-41]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitattributes
- .gitignore
- LICENSE
- static/screenshot-d.png

</details>



This document explains the organization and structure of the Chatterbox TTS Server repository, including the purpose of each directory, key files, and their relationships. For information about specific deployment configurations, see [Docker Deployment](#3.1). For details about the configuration system itself, see [Configuration System](#4.3).

## Repository Layout Overview

The Chatterbox TTS Server follows a flat project structure with clear separation between application code, configuration, deployment files, and data directories:

```mermaid
graph TD
    subgraph "Repository Root"
        ServerPy["server.py"]
        EnginePy["engine.py"] 
        ConfigPy["config.py"]
        UtilsPy["utils.py"]
        ModelsPy["models.py"]
        ConfigYaml["config.yaml"]
        PresetsYaml["presets.yaml"]
    end
    
    subgraph "Web Interface"
        UIDir["ui/"]
        IndexHTML["ui/index.html"]
        ScriptJS["ui/script.js"]
    end
    
    subgraph "Deployment Files"
        DockerCompose["docker-compose.yml"]
        DockerComposeROCm["docker-compose-rocm.yml"]
        Dockerfile["Dockerfile"]
        DockerfileROCm["Dockerfile.rocm"]
        RequirementsTxt["requirements.txt"]
        RequirementsNvidia["requirements-nvidia.txt"]
        RequirementsROCm["requirements-rocm.txt"]
    end
    
    subgraph "Data Directories"
        VoicesDir["voices/"]
        RefAudioDir["reference_audio/"]
        OutputsDir["outputs/"]
        ModelCacheDir["model_cache/"]
        TempAudioDir["temp_audio_outputs/"]
    end
    
    subgraph "Development Files"
        Gitignore[".gitignore"]
        License["LICENSE"]
        Gitattributes[".gitattributes"]
        ColabNotebook["Chatterbox_TTS_Colab_Demo.ipynb"]
    end
    
    ServerPy --> ConfigPy
    ServerPy --> EnginePy
    ServerPy --> UtilsPy
    ServerPy --> ModelsPy
    ConfigPy --> ConfigYaml
    ServerPy --> UIDir
    UIDir --> IndexHTML
    UIDir --> ScriptJS
    IndexHTML --> PresetsYaml
    
    DockerCompose --> ServerPy
    DockerComposeROCm --> ServerPy
    Dockerfile --> RequirementsNvidia
    DockerfileROCm --> RequirementsROCm
    
    EnginePy --> ModelCacheDir
    UtilsPy --> OutputsDir
    UtilsPy --> TempAudioDir
    EnginePy --> VoicesDir
    EnginePy --> RefAudioDir
```

**Purpose**: Repository Structure and File Relationships

Sources: [.gitignore:1-49]()

## Core Application Structure

The application follows a modular Python architecture with clear separation of concerns:

```mermaid
graph TB
    subgraph "FastAPI Application Layer"
        ServerPy["server.py<br/>FastAPI app, routes, middleware"]
        ModelsPy["models.py<br/>Pydantic request/response schemas"]
    end
    
    subgraph "Business Logic Layer" 
        EnginePy["engine.py<br/>TTSEngine class, model interface"]
        UtilsPy["utils.py<br/>audio processing, text chunking"]
        ConfigPy["config.py<br/>YamlConfigManager class"]
    end
    
    subgraph "Configuration Layer"
        ConfigYaml["config.yaml<br/>runtime settings, paths"]
        PresetsYaml["presets.yaml<br/>UI demo configurations"]
    end
    
    subgraph "Client Interface Layer"
        IndexHTML["ui/index.html<br/>web interface template"]
        ScriptJS["ui/script.js<br/>client-side logic, API calls"]
    end
    
    ServerPy --> ModelsPy
    ServerPy --> EnginePy
    ServerPy --> UtilsPy
    ServerPy --> ConfigPy
    ServerPy --> IndexHTML
    
    EnginePy --> ConfigPy
    UtilsPy --> ConfigPy
    
    ConfigPy --> ConfigYaml
    IndexHTML --> ScriptJS
    ScriptJS --> PresetsYaml
    
    IndexHTML -.->|"HTTP requests"| ServerPy
    ScriptJS -.->|"API calls"| ServerPy
```

**Purpose**: Core Module Dependencies and Data Flow

Sources: [.gitignore:1-49]()

## Key Directories

### Application Code
| Directory/File | Purpose | Key Components |
|---------------|---------|----------------|
| `server.py` | FastAPI application entry point | Route handlers, middleware, startup logic |
| `engine.py` | TTS synthesis engine | `TTSEngine` class, model loading |
| `config.py` | Configuration management | `YamlConfigManager` class |
| `utils.py` | Audio and text utilities | Processing functions, file operations |
| `models.py` | API data models | Pydantic schemas for requests/responses |

### User Interface
| Directory/File | Purpose | Key Components |
|---------------|---------|----------------|
| `ui/` | Web interface assets | HTML templates, JavaScript client |
| `ui/index.html` | Main web interface | Jinja2 template, form controls |
| `ui/script.js` | Client-side logic | API integration, audio playback |

### Configuration Files
| File | Purpose | Key Settings |
|------|---------|-------------|
| `config.yaml` | Runtime configuration | Server settings, model paths, TTS parameters |
| `presets.yaml` | UI demonstration presets | Sample voices, texts, settings combinations |

Sources: [.gitignore:35-40]()

## Data Directories

The application uses several directories for storing various types of data, which are typically excluded from version control:

### Audio Asset Directories
| Directory | Purpose | Contents |
|-----------|---------|----------|
| `voices/` | Predefined voice assets | Pre-configured voice files for TTS |
| `reference_audio/` | Voice cloning samples | User-uploaded reference audio files |
| `outputs/` | Generated audio files | TTS synthesis results |
| `temp_audio_outputs/` | Temporary processing files | Intermediate audio processing artifacts |

### Model and Cache Directories  
| Directory | Purpose | Contents |
|-----------|---------|----------|
| `model_cache/` | Hugging Face model cache | Downloaded TTS models and tokenizers |

Sources: [.gitignore:35-40]()

## Deployment Configuration

The project supports multiple deployment strategies through various configuration files:

### Docker Deployment Files
| File | Purpose | Target Environment |
|------|---------|-------------------|
| `docker-compose.yml` | NVIDIA GPU deployment | CUDA-enabled containers |
| `docker-compose-rocm.yml` | AMD ROCm deployment | ROCm-enabled containers |
| `Dockerfile` | NVIDIA container build | CUDA base image, NVIDIA dependencies |
| `Dockerfile.rocm` | ROCm container build | ROCm base image, AMD dependencies |

### Python Dependencies
| File | Purpose | Target Environment |
|------|---------|-------------------|
| `requirements.txt` | Base CPU dependencies | Local development, CPU-only |
| `requirements-nvidia.txt` | NVIDIA GPU dependencies | CUDA acceleration support |
| `requirements-rocm.txt` | AMD ROCm dependencies | ROCm acceleration support |

### Cloud Deployment
| File | Purpose | Platform |
|------|---------|----------|
| `Chatterbox_TTS_Colab_Demo.ipynb` | Interactive demo notebook | Google Colab |

Sources: [.gitignore:1-49]()

## Development and Maintenance Files

### Version Control Configuration
| File | Purpose | Function |
|------|---------|----------|
| `.gitignore` | Exclude files from tracking | Prevents cache files, outputs, secrets from commit |
| `.gitattributes` | Line ending normalization | Ensures consistent text file handling |
| `LICENSE` | MIT license terms | Open source usage permissions |

### Ignored File Categories
The `.gitignore` configuration excludes several categories of files from version control:

- **Python artifacts**: `*.pyc`, `__pycache__/`, `.ipynb_checkpoints/`
- **Build artifacts**: `dist/`, `build/`, `*.egg-info/`
- **IDE files**: `.idea/`, `.vscode/`, `*.swp`
- **Environment files**: `.venv/`, `venv/`, `.env`
- **Generated data**: `outputs/`, `model_cache/`, `temp_audio_outputs/`
- **User assets**: `reference_audio/`, `voices/`

Sources: [.gitignore:1-49](), [.gitattributes:1-3](), [LICENSE:1-22]()

## Development Conventions

### File Organization Principles
1. **Flat structure**: Core application files remain in the repository root for simplicity
2. **Clear separation**: UI assets isolated in `ui/` subdirectory  
3. **Configuration externalization**: Settings files separate from code
4. **Data isolation**: User and generated data in dedicated directories excluded from version control

### Module Responsibilities
- **`server.py`**: HTTP interface and routing
- **`engine.py`**: Core TTS functionality
- **`config.py`**: Configuration management abstraction
- **`utils.py`**: Shared utility functions
- **`models.py`**: API contract definitions

This structure enables easy navigation, clear module boundaries, and flexible deployment across different environments while maintaining separation between code, configuration, and data.

Sources: [.gitignore:1-49]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config.py
- config.yaml
- download_model.py
- engine.py

</details>



This document covers the model downloading, caching, loading, and device management systems within the Chatterbox TTS Server. It explains how the server obtains TTS models from Hugging Face repositories, caches them locally, and loads them for inference.

For information about TTS generation and synthesis parameters, see [TTS Engine](#4.2). For voice assets and audio file management, see [Voice Management](#6).

## Model Repository Configuration

The system uses Hugging Face repositories as the primary source for TTS models. The model repository is configured through the `model.repo_id` setting in `config.yaml`.

| Configuration Key | Default Value | Description |
|-------------------|---------------|-------------|
| `model.repo_id` | `ResembleAI/chatterbox` | Hugging Face repository identifier |
| `paths.model_cache` | `model_cache` | Local directory for cached model files |
| `tts_engine.device` | `auto` | Compute device (`auto`, `cuda`, or `cpu`) |

### Model Repository Flow

```mermaid
flowchart TD
    ConfigYaml["config.yaml"] --> YamlConfigManager["YamlConfigManager"]
    YamlConfigManager --> get_model_repo_id["get_model_repo_id()"]
    YamlConfigManager --> get_model_cache_path["get_model_cache_path()"]
    
    get_model_repo_id --> EngineLoadModel["engine.load_model()"]
    get_model_cache_path --> DownloadScript["download_model.py"]
    
    EngineLoadModel --> ChatterboxTTS["ChatterboxTTS.from_pretrained()"]
    DownloadScript --> hf_hub_download["hf_hub_download()"]
    
    HuggingFaceHub["Hugging Face Hub"] --> ChatterboxTTS
    HuggingFaceHub --> hf_hub_download
```

**Sources:** [config.yaml:11-12](), [config.py:51-53](), [config.py:729-734](), [engine.py:120-122]()

## Model Files and Components

The TTS engine requires specific model files that are downloaded from the Hugging Face repository. These files are defined in the `CHATTERBOX_MODEL_FILES` list.

| File Name | Purpose |
|-----------|---------|
| `ve.pt` | Voice Encoder model |
| `t3_cfg.pt` | T3 model (Transformer Text-to-Token) |
| `s3gen.pt` | S3Gen model (Token-to-Waveform) |
| `tokenizer.json` | Text tokenizer configuration |
| `conds.pt` | Default conditioning data |

### Model File Management Process

```mermaid
flowchart LR
    CHATTERBOX_MODEL_FILES["CHATTERBOX_MODEL_FILES[]"] --> download_engine_files["download_engine_files()"]
    
    config_manager["config_manager"] --> model_repo_id["model.repo_id"]
    config_manager --> model_cache_path["paths.model_cache"]
    
    model_repo_id --> hf_hub_download["hf_hub_download()"]
    model_cache_path --> hf_hub_download
    download_engine_files --> hf_hub_download
    
    hf_hub_download --> LocalCache["Local Cache Directory"]
    LocalCache --> ChatterboxFromPretrained["ChatterboxTTS.from_pretrained()"]
```

**Sources:** [download_model.py:30-36](), [download_model.py:39-95](), [download_model.py:71-79]()

## Model Loading and Initialization

The model loading process is handled by the `load_model()` function in `engine.py`, which manages device selection, model instantiation, and global state tracking.

### Model Loading State Management

```mermaid
stateDiagram-v2
    [*] --> ModelNotLoaded: "MODEL_LOADED = False"
    
    ModelNotLoaded --> DeviceDetection: "load_model() called"
    DeviceDetection --> TestCuda: "_test_cuda_functionality()"
    TestCuda --> DeviceResolved: "model_device set"
    
    DeviceResolved --> LoadFromPretrained: "ChatterboxTTS.from_pretrained()"
    LoadFromPretrained --> ModelLoaded: "chatterbox_model assigned"
    LoadFromPretrained --> LoadError: "Exception caught"
    
    ModelLoaded --> ModelNotLoaded: "Reload requested"
    LoadError --> ModelNotLoaded: "Retry"
    
    ModelLoaded: "MODEL_LOADED = True\nchatterbox_model != None"
    LoadError: "MODEL_LOADED = False\nchatterbox_model = None"
```

**Sources:** [engine.py:63-166](), [engine.py:21-26]()

## Device Selection and Management

The system implements intelligent device selection with CUDA functionality testing to ensure reliable operation across different hardware configurations.

### Device Resolution Process

```mermaid
flowchart TD
    ConfigDevice["config: tts_engine.device"] --> DeviceCheck{"Device Setting"}
    
    DeviceCheck -->|"auto"| TestCudaAuto["_test_cuda_functionality()"]
    DeviceCheck -->|"cuda"| TestCudaExplicit["_test_cuda_functionality()"]
    DeviceCheck -->|"cpu"| UseCPU["resolved_device_str = 'cpu'"]
    DeviceCheck -->|"invalid"| TestCudaFallback["_test_cuda_functionality()"]
    
    TestCudaAuto -->|"True"| UseCUDA["resolved_device_str = 'cuda'"]
    TestCudaAuto -->|"False"| UseCPU
    
    TestCudaExplicit -->|"True"| UseCUDA
    TestCudaExplicit -->|"False"| FallbackCPU["resolved_device_str = 'cpu'\n(with warning)"]
    
    TestCudaFallback -->|"True"| UseCUDA
    TestCudaFallback -->|"False"| UseCPU
    
    UseCUDA --> SetGlobalDevice["model_device = resolved_device_str"]
    UseCPU --> SetGlobalDevice
    FallbackCPU --> SetGlobalDevice
    
    SetGlobalDevice --> LoadModel["ChatterboxTTS.from_pretrained(device=model_device)"]
```

**Sources:** [engine.py:80-116](), [engine.py:43-61](), [config.py:195-255]()

## Configuration Integration

Model management integrates with the configuration system through type-safe accessor functions that provide default values and error handling.

| Accessor Function | Configuration Path | Return Type |
|------------------|-------------------|-------------|
| `get_model_repo_id()` | `model.repo_id` | `str` |
| `get_model_cache_path()` | `paths.model_cache` | `Path` |
| `get_tts_device()` | `tts_engine.device` | `str` |

### Configuration Access Pattern

```mermaid
sequenceDiagram
    participant Engine as "engine.py"
    participant ConfigMgr as "config_manager"
    participant YamlFile as "config.yaml"
    
    Engine->>ConfigMgr: get_string("model.repo_id")
    ConfigMgr->>YamlFile: Read configuration
    YamlFile-->>ConfigMgr: "ResembleAI/chatterbox"
    ConfigMgr-->>Engine: Return string value
    
    Engine->>ConfigMgr: get_string("tts_engine.device")
    ConfigMgr->>YamlFile: Read configuration
    YamlFile-->>ConfigMgr: "auto"
    ConfigMgr-->>Engine: Return string value
    
    Engine->>Engine: _test_cuda_functionality()
    Engine->>Engine: Resolve device to "cuda" or "cpu"
```

**Sources:** [config.py:728-733](), [config.py:736-742](), [config.py:777-783](), [engine.py:81](), [engine.py:120-122]()

## Download Utilities

The `download_model.py` script provides standalone model downloading functionality for pre-populating the local cache or troubleshooting model availability issues.

### Download Process Flow

```mermaid
flowchart TD
    Script["download_model.py"] --> ConfigImport["Import config_manager"]
    ConfigImport --> GetSettings["Get repo_id and cache_path"]
    GetSettings --> EnsureDir["Create cache directory"]
    EnsureDir --> IterateFiles["Loop through CHATTERBOX_MODEL_FILES"]
    
    IterateFiles --> DownloadFile["hf_hub_download()"]
    DownloadFile --> CheckSuccess{"Download successful?"}
    CheckSuccess -->|"Yes"| NextFile["Continue to next file"]
    CheckSuccess -->|"No"| LogError["Log error, continue"]
    
    NextFile --> MoreFiles{"More files?"}
    LogError --> MoreFiles
    MoreFiles -->|"Yes"| IterateFiles
    MoreFiles -->|"No"| ReportResults["Report overall success/failure"]
```

**Sources:** [download_model.py:39-95](), [download_model.py:68-86](), [download_model.py:98-105]()