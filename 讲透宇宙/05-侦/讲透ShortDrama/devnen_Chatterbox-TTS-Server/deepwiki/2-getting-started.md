<!-- source: DeepWiki mcp.deepwiki.com · repo devnen/Chatterbox-TTS-Server · page 2 Getting Started · fetched 2026-11-12 -->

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

