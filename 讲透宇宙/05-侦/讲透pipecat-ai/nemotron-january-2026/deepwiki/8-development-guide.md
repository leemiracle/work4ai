<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/nemotron-january-2026 · page 8 Development Guide · fetched 2026-11-25 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [scripts/setup_environment.sh](scripts/setup_environment.sh)

</details>



This guide is for developers who want to contribute to, modify, or extend the Nemotron Voice Agent codebase. It covers project structure, local development setup, testing procedures, and Docker image building.

For deploying the system to production environments, see [Quick Start - Local Deployment](#2.2) and [Quick Start - Cloud Deployment](#2.3). For understanding the overall architecture, see [Architecture Overview](#3).

---

## Project Organization

The repository follows a modular structure separating core services, bot implementations, deployment configurations, and utilities.

### Directory Layout

The following diagram maps the high-level project components to their specific locations in the codebase.

**Code Entity Mapping: Repository Structure**

```mermaid
graph TB
    subgraph "Repository Root [/]"
        Root["/"]
    end
    
    subgraph "Source Code [src/nemotron_speech/]"
        Src["src/nemotron_speech/"]
        SrcServer["server.py<br/>(ASR WebSocket Server)"]
        SrcTTS["tts/<br/>(TTS implementations)"]
        SrcModal["modal/<br/>(Modal deployment definitions)"]
        
        Src --> SrcServer
        Src --> SrcTTS
        Src --> SrcModal
    end
    
    subgraph "Bot Implementations [pipecat_bots/]"
        Bots["pipecat_bots/"]
        BotInterleaved["bot_interleaved_streaming.py<br/>(Buffered LLM + SmartTurn)"]
        BotVLLM["bot_vllm.py<br/>(Production vLLM + Aggregator)"]
        BotModal["modal/bot_modal.py<br/>(Modal-deployed services)"]
        BotServices["llama_cpp_buffered_llm.py<br/>magpie_websocket_tts.py<br/>nvidia_stt.py<br/>sentence_buffer.py<br/>v2v_metrics.py"]
        
        Bots --> BotInterleaved
        Bots --> BotVLLM
        Bots --> BotModal
        Bots --> BotServices
    end
    
    subgraph "Scripts & Configuration"
        Scripts["scripts/"]
        NemotronSh["nemotron.sh<br/>(Container management)"]
        SetupEnv["setup_environment.sh<br/>(Local uv setup)"]
        
        Config["Configuration Files"]
        PyProject["pyproject.toml<br/>(Dependencies & build)"]
        DockerUnified["Dockerfile.unified<br/>(Local container)"]
        DockerBot["Dockerfile.bot<br/>(Pipecat Cloud)"]
        
        Scripts --> NemotronSh
        Scripts --> SetupEnv
        Config --> PyProject
        Config --> DockerUnified
        Config --> DockerBot
    end
    
    Root --> Src
    Root --> Bots
    Root --> Scripts
    Root --> Config
```
**Sources:** [pyproject.toml:1-104](), [scripts/setup_environment.sh:1-73]()

### Key Directories

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `src/nemotron_speech/` | Core service implementations (ASR, TTS) | `server.py`, `tts/`, `modal/` |
| `pipecat_bots/` | Bot pipeline implementations and custom Pipecat services | `bot_*.py`, service implementations |
| `scripts/` | Container management and environment setup scripts | `nemotron.sh`, `setup_environment.sh` |
| Configuration root | Build and deployment configurations | `pyproject.toml`, `Dockerfile.*` |

For a deep dive into the repository layout, see [Project Structure](#8.1).

---

## Development Environment Setup

### Prerequisites

The development environment requires Python 3.10-3.12 and the `uv` package manager. For GPU-accelerated local testing, NVIDIA GPUs with CUDA support are required.

**System Requirements:**
- **Python:** 3.10, 3.11, or 3.12 [pyproject.toml:6-6]()
- **Package manager:** `uv` (installed via `scripts/setup_environment.sh` [scripts/setup_environment.sh:10-14]())
- **Optional:** NVIDIA GPU with CUDA 13.1+ for local service testing
- **Optional:** Docker for building containers

### Initial Setup

The `scripts/setup_environment.sh` script automates the creation of a virtual environment and dependency installation.

```bash
# Clone the repository
git clone https://github.com/pipecat-ai/nemotron-january-2026
cd nemotron-january-2026

# Run the automated setup script
./scripts/setup_environment.sh
```

The setup script performs the following:
1. Installs `uv` if missing [scripts/setup_environment.sh:10-14]()
2. Creates a virtual environment in `.venv` [scripts/setup_environment.sh:23-27]()
3. Installs core dependencies including `nemo_toolkit[asr]` and `pipecat-ai` [scripts/setup_environment.sh:33-35]()
4. Downloads the Nemotron-Speech-ASR model from Google Drive [scripts/setup_environment.sh:48-60]()

For manual configuration and advanced options, see [Development Setup](#8.2).

### Dependency Groups

Dependencies are managed via `pyproject.toml` and categorized into optional groups for specific development tasks.

**Code Entity Mapping: Dependency Groups**

```mermaid
graph TB
    subgraph "Core Dependencies [project.dependencies]"
        Core["Base Package"]
        CoreDeps["pipecat-ai[silero,openai,cartesia,...]==0.0.98<br/>websockets>=12.0<br/>aiohttp>=3.9.0<br/>numpy>=1.26.0<br/>loguru>=0.7.0<br/>nvidia-riva-client>=2.16.0"]
        
        Core --> CoreDeps
    end
    
    subgraph "Optional: Development [project.optional-dependencies.dev]"
        Dev["--extra dev"]
        DevDeps["pytest>=8.0.0<br/>pytest-asyncio>=0.23.0<br/>ruff>=0.1.0<br/>mypy>=1.8.0"]
        
        Dev --> DevDeps
    end
    
    subgraph "Optional: Cloud [project.optional-dependencies.modal/bot]"
        Modal["--extra modal"]
        ModalDeps["modal>=1.3.0.post1"]
        
        Bot["--extra bot"]
        BotDeps["pipecat-ai-cli>=0.1.8"]
        
        Modal --> ModalDeps
        Bot --> BotDeps
    end
    
    subgraph "Optional: NeMo [project.optional-dependencies.nemo]"
        Nemo["--extra nemo"]
        NemoDeps["nemo_toolkit[asr]>=2.6.0"]
        
        Nemo --> NemoDeps
    end
```
**Sources:** [pyproject.toml:22-50](), [pyproject.toml:67-74]()

---

## Local Development Workflow

### Testing Services Locally

The development workflow separates service testing from bot testing. Services can be tested individually or collectively within the unified Docker container. For details on local testing procedures, see [Testing Locally](#8.3).

**Service Testing Options:**
1. **Docker Unified Container:** Run ASR, TTS, and LLM together using `scripts/nemotron.sh`.
2. **Modal Local Serving:** Use `python -m modal serve` for cloud-native services.
3. **Manual Execution:** Run services directly via `uv run` if hardware requirements are met.

### Configuration and Linting

The project uses `pyproject.toml` for Python packaging and quality control.

- **Build Backend:** `hatchling` [pyproject.toml:60-62]()
- **Linting:** `ruff` with specific rule selections [pyproject.toml:76-93]()
- **Type Checking:** `mypy` with strict typing for function definitions [pyproject.toml:95-99]()
- **Testing:** `pytest` with `asyncio` support [pyproject.toml:101-104]()

---

## Building Docker Images

The repository provides two primary Dockerfiles for different deployment scenarios. For detailed build instructions and optimization flags, see [Building Docker Images](#8.4).

| Target | File | Purpose |
|--------|------|---------|
| **Unified Container** | `Dockerfile.unified` | Local development; includes all services (ASR, TTS, LLM) compiled for CUDA 13.1/Blackwell. |
| **Bot Container** | `Dockerfile.bot` | Production deployment to Pipecat Cloud; lightweight container for the bot logic only. |

**Sources:** [pyproject.toml:1-104](), [scripts/setup_environment.sh:1-73]()

---

